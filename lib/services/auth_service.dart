import 'dart:async';
import 'dart:convert';
import 'package:firebase_auth/firebase_auth.dart' as fb;
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../core/utils/demo_mode.dart';
import '../models/public_profile_model.dart';
import '../models/user_model.dart';

/// Failure to delete the current account.
///
/// [code] is a stable, machine-readable value the UI can branch on (in
/// particular `'requires-password'`, which means the UI should prompt for
/// the account password and retry). [message] is safe to show to the user
/// as-is; it never contains raw Firebase error text.
class AccountDeletionException implements Exception {
  const AccountDeletionException(this.code, this.message);

  final String code;
  final String message;

  @override
  String toString() => message;
}

class AuthService {
  static const _localUserKey = 'sanad_lingo.local_user';
  static const _localSessionKey = 'sanad_lingo.local_session_active';

  // Local keys owned by other services that hold per-account data and so
  // must be removed on account deletion. Keep these in sync with
  // CloudSyncService.queueStorageKey and DailyQuestService's storage keys.
  // Device preferences (theme, language, sound, notifications) are not
  // account data and are intentionally kept.
  static const _cloudSyncQueueKey = 'cloud_sync_pending_queue';
  static const _dailyQuestsKey = 'sanad_lingo_daily_quests';
  static const _dailyQuestsDateKey = 'sanad_lingo_daily_quests_utc_date';

  bool _firebaseAvailable = false;

  fb.FirebaseAuth get _auth => fb.FirebaseAuth.instance;
  FirebaseFirestore get _firestore => FirebaseFirestore.instance;

  UserModel? _cachedUser;
  StreamSubscription<fb.User?>? _authSubscription;
  final StreamController<UserModel?> _userController =
      StreamController<UserModel?>.broadcast();

  UserModel? get currentUser => _cachedUser;
  bool get isFirebaseAvailable => _firebaseAvailable;

  /// True only in debug/profile builds without Firebase. In release
  /// builds local demo sign-in is unreachable (see DemoMode).
  bool get isLocalDemoAllowed =>
      DemoMode.allowed(firebaseAvailable: _firebaseAvailable);

  /// True when a release build has no Firebase backend: the UI must
  /// show a service-unavailable state instead of demo behaviour.
  bool get isServiceUnavailable =>
      DemoMode.serviceUnavailable(firebaseAvailable: _firebaseAvailable);

  void _throwIfServiceUnavailable() {
    if (isServiceUnavailable) {
      throw StateError(
        'SanadLingo could not connect to its servers. '
        'Please check your connection and try again later.',
      );
    }
  }

  Stream<UserModel?> get userStream => _userController.stream;

  AuthService() {
    try {
      _firebaseAvailable = fb.FirebaseAuth.instance.app.name.isNotEmpty;
    } catch (_) {
      _firebaseAvailable = false;
    }

    if (_firebaseAvailable) {
      try {
        _authSubscription = _auth.authStateChanges().listen(
          _onAuthStateChanged,
        );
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
      // Backfill/refresh the public profile for accounts created
      // before publicProfiles existed.
      await _saveUserToFirestore(userModel);
    }
  }

  Future<UserModel?> loadCurrentUser() async {
    if (!_firebaseAvailable) {
      // Never restore a local demo session in a release build.
      if (isServiceUnavailable) {
        _cachedUser = null;
        return null;
      }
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
      // Merge instead of a plain set(): the user document also carries
      // server-only fields (e.g. the `subscription` map written by the
      // RevenueCat webhook via the Admin SDK). A plain set() would delete
      // those fields, and firestore.rules rightly rejects client writes
      // that add, change or delete server-only fields.
      await _firestore
          .collection('users')
          .doc(user.id)
          .set(user.toJson(), SetOptions(merge: true));
      // Mirror the minimal public fields other users may read
      // (friend search, friends list, leaderboard). No email or
      // progress data goes into publicProfiles; firestore.rules
      // enforces the same allow-list.
      await _firestore
          .collection('publicProfiles')
          .doc(user.id)
          .set(PublicProfile.fromUser(user).toJson());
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
      _throwIfServiceUnavailable();
      final prefs = await SharedPreferences.getInstance();
      final savedUser = prefs.getString(_localUserKey);
      final existingUser = savedUser == null
          ? null
          : UserModel.fromJson(jsonDecode(savedUser) as Map<String, dynamic>);
      final normalizedEmail = email.trim();
      final now = DateTime.now();

      _cachedUser =
          existingUser != null &&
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
      _throwIfServiceUnavailable();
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

  /// Permanently deletes the current account and its data.
  ///
  /// Firebase mode: if [password] is provided, the user is first
  /// reauthenticated with it (Firebase requires a recent sign-in for
  /// account deletion). If no password is provided and the last sign-in
  /// is too old, this throws an [AccountDeletionException] with code
  /// `'requires-password'` *before* deleting anything, so the UI can
  /// prompt for the password and retry with it. The Firestore user
  /// document (including the `progress` subcollection, which Firestore
  /// does not cascade-delete) is deleted first, then the Firebase Auth
  /// user. If the Auth deletion still reports `requires-recent-login`
  /// (e.g. the last-sign-in time was unavailable), retrying with a
  /// password is safe: the Firestore deletes are idempotent.
  ///
  /// Local (no Firebase) mode: the locally stored user, session and
  /// per-account local data are removed.
  ///
  /// Note: this does not cancel any App Store / Google Play subscription;
  /// the UI must tell the user to manage that in the store. Server-side
  /// copies the client cannot delete (leaderboard entries, the uid in
  /// other users' friends lists, webhook records) need a backend cleanup
  /// function.
  ///
  /// Throws [AccountDeletionException] with a user-safe message on any
  /// failure; errors are never silently swallowed.
  Future<void> deleteAccount({String? password}) async {
    if (!_firebaseAvailable) {
      try {
        await _clearLocalAccountData();
      } catch (e) {
        debugPrint('Error deleting local account data: $e');
        throw const AccountDeletionException(
          'local-delete-failed',
          'Could not delete your local account data. Please try again.',
        );
      }
      _cachedUser = null;
      _userController.add(null);
      return;
    }

    final firebaseUser = _auth.currentUser;
    if (firebaseUser == null) {
      throw const AccountDeletionException(
        'no-current-user',
        'No signed-in account was found. '
            'Please sign in again and retry account deletion.',
      );
    }

    final providedPassword = (password != null && password.isNotEmpty)
        ? password
        : null;
    if (providedPassword != null) {
      final email = firebaseUser.email;
      if (email == null || email.isEmpty) {
        throw const AccountDeletionException(
          'missing-email',
          'This account has no email address for password confirmation. '
              'Please sign out, sign in again, then retry account deletion.',
        );
      }
      try {
        await firebaseUser.reauthenticateWithCredential(
          fb.EmailAuthProvider.credential(
            email: email,
            password: providedPassword,
          ),
        );
      } on fb.FirebaseAuthException catch (e) {
        throw _mapDeletionAuthException(e, passwordProvided: true);
      } catch (e) {
        debugPrint('Error reauthenticating for account deletion: $e');
        throw const AccountDeletionException(
          'reauthentication-failed',
          'Could not confirm your password. Please try again.',
        );
      }
    } else {
      // Firebase requires a recent sign-in for deletion (typically within
      // the last 5 minutes). Check up front so we can ask for the
      // password before any data is deleted.
      final lastSignInTime = firebaseUser.metadata.lastSignInTime;
      if (lastSignInTime != null &&
          DateTime.now().difference(lastSignInTime) >
              const Duration(minutes: 5)) {
        throw const AccountDeletionException(
          'requires-password',
          'Please enter your password to confirm account deletion.',
        );
      }
    }

    // Delete Firestore data first; if this fails the Auth account still
    // exists and the user can retry.
    try {
      await _deleteFirestoreUserData(firebaseUser.uid);
    } on FirebaseException catch (e) {
      debugPrint('Error deleting Firestore user data: $e');
      throw AccountDeletionException(
        'firestore-delete-failed',
        'Could not delete your account data (${e.code}). '
            'Your account was not deleted; please check your connection '
            'and try again.',
      );
    } catch (e) {
      debugPrint('Error deleting Firestore user data: $e');
      throw const AccountDeletionException(
        'firestore-delete-failed',
        'Could not delete your account data. Your account was not '
            'deleted; please check your connection and try again.',
      );
    }

    try {
      await firebaseUser.delete();
    } on fb.FirebaseAuthException catch (e) {
      throw _mapDeletionAuthException(
        e,
        passwordProvided: providedPassword != null,
      );
    } catch (e) {
      debugPrint('Error deleting Firebase Auth user: $e');
      throw const AccountDeletionException(
        'delete-failed',
        'Account deletion did not finish. Please try again or contact '
            'support.',
      );
    }

    // The account is gone at this point. Local cleanup is best-effort: a
    // failure here must not report the deletion itself as failed (a retry
    // would find no signed-in user), but it is logged, not swallowed.
    try {
      await _clearLocalAccountData();
    } catch (e) {
      debugPrint('Account deleted, but clearing local account data failed: $e');
    }
    _cachedUser = null;
    if (!_userController.isClosed) {
      _userController.add(null);
    }
  }

  /// Deletes `users/{uid}` and its `progress` subcollection.
  Future<void> _deleteFirestoreUserData(String uid) async {
    final userRef = _firestore.collection('users').doc(uid);
    final progressSnapshot = await userRef.collection('progress').get();

    // Firestore batches are limited to 500 writes; chunk well below that.
    const batchSize = 400;
    for (var i = 0; i < progressSnapshot.docs.length; i += batchSize) {
      final batch = _firestore.batch();
      for (final doc in progressSnapshot.docs.skip(i).take(batchSize)) {
        batch.delete(doc.reference);
      }
      await batch.commit();
    }

    await userRef.delete();
    await _firestore.collection('publicProfiles').doc(uid).delete();
  }

  /// Removes the locally stored user, session and per-account local data.
  Future<void> _clearLocalAccountData() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_localUserKey);
    await prefs.remove(_localSessionKey);
    await prefs.remove(_cloudSyncQueueKey);
    await prefs.remove(_dailyQuestsKey);
    await prefs.remove(_dailyQuestsDateKey);
  }

  AccountDeletionException _mapDeletionAuthException(
    fb.FirebaseAuthException e, {
    required bool passwordProvided,
  }) {
    switch (e.code) {
      case 'requires-recent-login':
        return passwordProvided
            ? const AccountDeletionException(
                'requires-recent-login',
                'For security, please sign out, sign in again, then retry '
                    'account deletion.',
              )
            : const AccountDeletionException(
                'requires-password',
                'Please enter your password to confirm account deletion.',
              );
      case 'wrong-password':
      case 'invalid-credential':
      case 'invalid-login-credentials':
        return const AccountDeletionException(
          'wrong-password',
          'That password is incorrect. Please try again.',
        );
      case 'user-mismatch':
        return const AccountDeletionException(
          'user-mismatch',
          'That password does not belong to the signed-in account.',
        );
      case 'user-not-found':
        return const AccountDeletionException(
          'user-not-found',
          'This account no longer exists. Please sign in again.',
        );
      case 'network-request-failed':
        return const AccountDeletionException(
          'network-request-failed',
          'Network error. Please check your connection and try again.',
        );
      case 'too-many-requests':
        return const AccountDeletionException(
          'too-many-requests',
          'Too many attempts. Please wait a while and try again.',
        );
      default:
        debugPrint('Account deletion failed with code ${e.code}: ${e.message}');
        return AccountDeletionException(
          e.code,
          'Account deletion failed (${e.code}). Please try again or '
          'contact support.',
        );
    }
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
