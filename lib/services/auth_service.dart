import 'dart:async';
import 'dart:convert';
import 'package:firebase_auth/firebase_auth.dart' as fb;
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/user_model.dart';

class AuthService {
  static const _localUserKey = 'sanad_lingo.local_user';
  static const _localSessionKey = 'sanad_lingo.local_session_active';

  bool _firebaseAvailable = false;

  fb.FirebaseAuth get _auth => fb.FirebaseAuth.instance;
  FirebaseFirestore get _firestore => FirebaseFirestore.instance;

  UserModel? _cachedUser;
  StreamSubscription<fb.User?>? _authSubscription;
  final StreamController<UserModel?> _userController =
      StreamController<UserModel?>.broadcast();

  UserModel? get currentUser => _cachedUser;
  bool get isFirebaseAvailable => _firebaseAvailable;
  Stream<UserModel?> get userStream => _userController.stream;

  AuthService() {
    try {
      _firebaseAvailable = fb.FirebaseAuth.instance.app.name.isNotEmpty;
    } catch (_) {
      _firebaseAvailable = false;
    }

    if (_firebaseAvailable) {
      try {
        _authSubscription =
            _auth.authStateChanges().listen(_onAuthStateChanged);
      } catch (_) {
        _firebaseAvailable = false;
      }
    }
  }

  void _onAuthStateChanged(fb.User? firebaseUser) async {
    if (firebaseUser == null) {
      _cachedUser = null;
      _userController.add(null);
      return;
    }

    final userModel = await _getUserFromFirestore(firebaseUser.uid);
    if (userModel != null) {
      _cachedUser = userModel;
      _userController.add(userModel);
    }
  }

  Future<UserModel?> loadCurrentUser() async {
    if (!_firebaseAvailable) {
      final prefs = await SharedPreferences.getInstance();
      if (!(prefs.getBool(_localSessionKey) ?? false)) {
        _cachedUser = null;
        return null;
      }

      final savedUser = prefs.getString(_localUserKey);
      if (savedUser == null) {
        _cachedUser = null;
        return null;
      }

      _cachedUser = UserModel.fromJson(
        jsonDecode(savedUser) as Map<String, dynamic>,
      );
      _userController.add(_cachedUser);
      return _cachedUser;
    }

    try {
      final firebaseUser = _auth.currentUser;
      if (firebaseUser == null) return _cachedUser;

      final userModel = await _getUserFromFirestore(firebaseUser.uid);
      _cachedUser = userModel ?? _cachedUser;
      if (_cachedUser != null) {
        _userController.add(_cachedUser);
      }
      return _cachedUser;
    } catch (_) {
      return _cachedUser;
    }
  }

  Future<UserModel?> _getUserFromFirestore(String uid) async {
    try {
      final doc = await _firestore.collection('users').doc(uid).get();
      if (!doc.exists) return null;
      return UserModel.fromJson(doc.data()!);
    } catch (e) {
      debugPrint('Error loading user from Firestore: $e');
      return null;
    }
  }

  Future<void> _saveUserToFirestore(UserModel user) async {
    if (!_firebaseAvailable) return;
    try {
      await _firestore.collection('users').doc(user.id).set(user.toJson());
    } catch (e) {
      debugPrint('Error saving user to Firestore: $e');
    }
  }

  Future<void> _saveLocalUser(UserModel user) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_localUserKey, jsonEncode(user.toJson()));
    await prefs.setBool(_localSessionKey, true);
  }

  Future<UserModel?> signIn({
    required String email,
    required String password,
  }) async {
    if (!_firebaseAvailable) {
      final prefs = await SharedPreferences.getInstance();
      final savedUser = prefs.getString(_localUserKey);
      final existingUser = savedUser == null
          ? null
          : UserModel.fromJson(
              jsonDecode(savedUser) as Map<String, dynamic>,
            );
      final normalizedEmail = email.trim();
      final now = DateTime.now();

      _cachedUser = existingUser != null &&
              existingUser.email.toLowerCase() == normalizedEmail.toLowerCase()
          ? existingUser.copyWith(lastLogin: now)
          : UserModel(
              id: 'local_${now.microsecondsSinceEpoch}',
              displayName: normalizedEmail.split('@').first,
              email: normalizedEmail,
              createdAt: now,
              lastLogin: now,
              nativeLanguage: NativeLanguage.en,
              inventory: const PowerUps(),
              gems: 500,
              hearts: 5,
            );
      await _saveLocalUser(_cachedUser!);
      _userController.add(_cachedUser);
      return _cachedUser;
    }

    final credential = await _auth.signInWithEmailAndPassword(
      email: email,
      password: password,
    );

    if (credential.user == null) return null;

    final userModel = await _getUserFromFirestore(credential.user!.uid);
    if (userModel == null) return null;

    final updatedUser = userModel.copyWith(lastLogin: DateTime.now());
    await _saveUserToFirestore(updatedUser);

    _cachedUser = updatedUser;
    _userController.add(updatedUser);
    return updatedUser;
  }

  Future<UserModel> signUp({
    required String email,
    required String password,
    required String displayName,
  }) async {
    if (!_firebaseAvailable) {
      _cachedUser = UserModel(
        id: 'mock_user_${DateTime.now().millisecondsSinceEpoch}',
        displayName: displayName,
        email: email,
        createdAt: DateTime.now(),
        lastLogin: DateTime.now(),
        nativeLanguage: NativeLanguage.en,
        inventory: const PowerUps(),
        gems: 500,
        hearts: 5,
      );
      await _saveLocalUser(_cachedUser!);
      _userController.add(_cachedUser);
      return _cachedUser!;
    }

    final credential = await _auth.createUserWithEmailAndPassword(
      email: email,
      password: password,
    );

    await credential.user!.updateDisplayName(displayName);

    final userModel = UserModel(
      id: credential.user!.uid,
      displayName: displayName,
      email: email,
      createdAt: DateTime.now(),
      lastLogin: DateTime.now(),
      nativeLanguage: NativeLanguage.en,
      inventory: const PowerUps(),
      gems: 500,
      hearts: 5,
    );

    await _saveUserToFirestore(userModel);

    _cachedUser = userModel;
    _userController.add(userModel);
    return userModel;
  }

  Future<void> signOut() async {
    if (_firebaseAvailable) {
      await _auth.signOut();
    } else {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool(_localSessionKey, false);
    }
    _cachedUser = null;
    _userController.add(null);
  }

  Future<void> saveCurrentUser(UserModel user) async {
    _cachedUser = user;
    _userController.add(user);
    if (!_firebaseAvailable) {
      await _saveLocalUser(user);
    }
    await _saveUserToFirestore(user);
  }

  Future<void> resetPassword(String email) async {
    if (!_firebaseAvailable) {
      throw UnsupportedError(
        'Password reset is unavailable in local demo mode.',
      );
    }
    await _auth.sendPasswordResetEmail(email: email);
  }

  void dispose() {
    _authSubscription?.cancel();
    _userController.close();
  }
}
