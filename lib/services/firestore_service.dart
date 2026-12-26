import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/foundation.dart';

import '../models/course_model.dart';
import '../models/leaderboard_model.dart';
import '../models/public_profile_model.dart';
import '../models/user_model.dart';

class FirestoreService {
  FirebaseFirestore get _firestore => FirebaseFirestore.instance;
  bool get isAvailable => Firebase.apps.isNotEmpty;

  // ─── User Operations ────────────────────────────────────────────

  Future<UserModel?> getUser(String userId) async {
    if (!isAvailable) return null;

    try {
      final doc = await _firestore.collection('users').doc(userId).get();
      if (!doc.exists) return null;
      return UserModel.fromJson(doc.data()!);
    } catch (e) {
      debugPrint('Error getting user: $e');
      return null;
    }
  }

  Stream<DocumentSnapshot<Map<String, dynamic>>> userStream(String userId) {
    if (!isAvailable) return const Stream.empty();
    return _firestore.collection('users').doc(userId).snapshots();
  }

  Future<void> updateUser(String userId, Map<String, dynamic> data) async {
    if (!isAvailable) return;

    try {
      await _firestore.collection('users').doc(userId).update(data);
    } catch (e) {
      debugPrint('Error updating user: $e');
    }
  }

  // ─── Public profiles & friends ──────────────────────────────────
  // Friend search/list and the leaderboard read `publicProfiles`
  // (minimal public fields only). The private `users` collection is
  // owner-only under firestore.rules and must never be listed.

  /// Creates/updates the caller's own public profile. Called on
  /// sign-in/sign-up and whenever the user document is saved, so XP
  /// and streak shown to friends/leaderboard stay current.
  Future<void> syncPublicProfile(UserModel user) async {
    if (!isAvailable) return;
    try {
      await _firestore
          .collection('publicProfiles')
          .doc(user.id)
          .set(PublicProfile.fromUser(user).toJson());
    } catch (e) {
      debugPrint('Error syncing public profile: $e');
    }
  }

  Future<List<PublicProfile>> searchUsers(String query) async {
    if (!isAvailable) return [];

    final normalized = query.trim().toLowerCase();
    if (normalized.isEmpty) return [];

    try {
      final snapshot = await _firestore
          .collection('publicProfiles')
          .where('displayNameLower', isGreaterThanOrEqualTo: normalized)
          .where('displayNameLower', isLessThanOrEqualTo: '$normalized\uf8ff')
          .limit(20)
          .get();

      return snapshot.docs
          .map((doc) => PublicProfile.fromJson(doc.data()))
          .toList();
    } catch (e) {
      debugPrint('Error searching users: $e');
      return [];
    }
  }

  Future<List<PublicProfile>> getFriends(List<String> friendIds) async {
    if (friendIds.isEmpty || !isAvailable) return [];

    try {
      final friends = <PublicProfile>[];
      // Firestore 'in' query supports max 30 items
      final chunks = _chunkList(friendIds, 30);

      for (final chunk in chunks) {
        final snapshot = await _firestore
            .collection('publicProfiles')
            .where(FieldPath.documentId, whereIn: chunk)
            .get();

        friends.addAll(
          snapshot.docs.map((doc) => PublicProfile.fromJson(doc.data())),
        );
      }

      return friends;
    } catch (e) {
      debugPrint('Error getting friends: $e');
      return [];
    }
  }

  Stream<List<PublicProfile>> friendsStream(List<String> friendIds) {
    if (friendIds.isEmpty || !isAvailable) return Stream.value([]);

    return _firestore
        .collection('publicProfiles')
        .where(FieldPath.documentId, whereIn: friendIds.take(30).toList())
        .snapshots()
        .map(
          (snapshot) => snapshot.docs
              .map((doc) => PublicProfile.fromJson(doc.data()))
              .toList(),
        );
  }

  /// Top public profiles by XP for the leaderboard. Single-field
  /// ordering, so no composite index is required.
  Stream<List<PublicProfile>> leaderboardStream({int limit = 50}) {
    if (!isAvailable) return Stream.value([]);

    return _firestore
        .collection('publicProfiles')
        .orderBy('totalXP', descending: true)
        .limit(limit)
        .snapshots()
        .map(
          (snapshot) => snapshot.docs
              .map((doc) => PublicProfile.fromJson(doc.data()))
              .toList(),
        );
  }

  // Friend writes touch ONLY the caller's own `users/{uid}.friends`
  // list, which is all firestore.rules allows a client to write. The
  // reciprocal entry in the other user's list cannot be written by
  // this client; mirroring it requires a callable Cloud Function
  // (Admin SDK) — tracked in AGENT.md Phase 2. Until then friendship
  // is one-directional from the adder's perspective, which is safe
  // and matches how the UI reads it (own list -> publicProfiles).
  Future<void> addFriend(String userId, String friendId) async {
    if (!isAvailable || userId == friendId) return;

    try {
      final userRef = _firestore.collection('users').doc(userId);
      await _firestore.runTransaction((transaction) async {
        final userDoc = await transaction.get(userRef);
        if (!userDoc.exists) return;

        final currentFriends = List<String>.from(
          userDoc.data()!['friends'] ?? [],
        );
        if (!currentFriends.contains(friendId)) {
          currentFriends.add(friendId);
          transaction.update(userRef, {'friends': currentFriends});
        }
      });
    } catch (e) {
      debugPrint('Error adding friend: $e');
    }
  }

  Future<void> removeFriend(String userId, String friendId) async {
    if (!isAvailable) return;

    try {
      final userRef = _firestore.collection('users').doc(userId);
      await _firestore.runTransaction((transaction) async {
        final userDoc = await transaction.get(userRef);
        if (!userDoc.exists) return;

        final currentFriends = List<String>.from(
          userDoc.data()!['friends'] ?? [],
        );
        if (currentFriends.remove(friendId)) {
          transaction.update(userRef, {'friends': currentFriends});
        }
      });
    } catch (e) {
      debugPrint('Error removing friend: $e');
    }
  }

  Future<bool> isFriend(String userId, String friendId) async {
    if (!isAvailable) return false;

    try {
      final doc = await _firestore.collection('users').doc(userId).get();
      if (!doc.exists) return false;
      final friends = List<String>.from(doc.data()!['friends'] ?? []);
      return friends.contains(friendId);
    } catch (e) {
      return false;
    }
  }

  List<List<T>> _chunkList<T>(List<T> list, int chunkSize) {
    final chunks = <List<T>>[];
    for (var i = 0; i < list.length; i += chunkSize) {
      chunks.add(
        list.sublist(
          i,
          i + chunkSize > list.length ? list.length : i + chunkSize,
        ),
      );
    }
    return chunks;
  }

  // ─── Course Operations ──────────────────────────────────────────

  Future<CourseModel?> getCourse(String courseId) async {
    if (!isAvailable) return null;

    try {
      final doc = await _firestore.collection('courses').doc(courseId).get();
      if (!doc.exists) return null;
      return CourseModel.fromJson(doc.data()!);
    } catch (e) {
      return null;
    }
  }

  Future<List<CourseModel>> getAllCourses() async {
    if (!isAvailable) return [];

    try {
      final snapshot = await _firestore.collection('courses').get();
      return snapshot.docs
          .map((doc) => CourseModel.fromJson(doc.data()))
          .toList();
    } catch (e) {
      return [];
    }
  }

  Future<List<CourseModel>> getCoursesByCategory(String category) async {
    if (!isAvailable) return [];

    try {
      final snapshot = await _firestore
          .collection('courses')
          .where('category', isEqualTo: category)
          .get();
      return snapshot.docs
          .map((doc) => CourseModel.fromJson(doc.data()))
          .toList();
    } catch (e) {
      return [];
    }
  }

  // ─── Progress Operations ────────────────────────────────────────

  Future<void> updateUserProgress({
    required String userId,
    required String courseId,
    required String lessonId,
    required int xpEarned,
    required int crownsEarned,
  }) async {
    if (!isAvailable) return;

    try {
      final userRef = _firestore.collection('users').doc(userId);
      final progressRef = userRef.collection('progress').doc(courseId);

      await _firestore.runTransaction((transaction) async {
        final userDoc = await transaction.get(userRef);
        final progressDoc = await transaction.get(progressRef);

        final currentXP = (userDoc.data()?['totalXP'] ?? 0) as int;
        transaction.update(userRef, {'totalXP': currentXP + xpEarned});

        if (progressDoc.exists) {
          final data = progressDoc.data()!;
          final completedLessons = List<String>.from(
            data['completedLessons'] ?? [],
          );
          if (!completedLessons.contains(lessonId)) {
            completedLessons.add(lessonId);
          }
          final crowns = (data['crowns'] ?? 0) as int;
          transaction.update(progressRef, {
            'completedLessons': completedLessons,
            'crowns': crowns + crownsEarned,
            'lastAccessed': FieldValue.serverTimestamp(),
          });
        } else {
          transaction.set(progressRef, {
            'completedLessons': [lessonId],
            'crowns': crownsEarned,
            'startedAt': FieldValue.serverTimestamp(),
            'lastAccessed': FieldValue.serverTimestamp(),
          });
        }
      });
    } catch (e) {
      debugPrint('Error updating progress: $e');
    }
  }

  // ─── Leaderboard Operations ─────────────────────────────────────

  Future<LeaderboardModel?> getCurrentLeaderboard(String leagueId) async {
    if (!isAvailable) return null;

    try {
      final doc = await _firestore
          .collection('leaderboards')
          .doc(leagueId)
          .get();
      if (!doc.exists) return null;
      return LeaderboardModel.fromJson(doc.data()!);
    } catch (e) {
      return null;
    }
  }

  Future<void> updateLeaderboardXP({
    required String leagueId,
    required String userId,
    required String displayName,
    required String photoURL,
    required int xp,
  }) async {
    if (!isAvailable) return;

    try {
      final docRef = _firestore.collection('leaderboards').doc(leagueId);

      await _firestore.runTransaction((transaction) async {
        final doc = await transaction.get(docRef);
        if (!doc.exists) return;

        final data = doc.data()!;
        final entries = List<Map<String, dynamic>>.from(data['entries'] ?? []);
        final userIndex = entries.indexWhere((e) => e['userId'] == userId);

        if (userIndex >= 0) {
          entries[userIndex]['xp'] = xp;
        } else {
          entries.add({
            'userId': userId,
            'displayName': displayName,
            'photoURL': photoURL,
            'xp': xp,
          });
        }

        entries.sort((a, b) => (b['xp'] as int).compareTo(a['xp'] as int));

        transaction.update(docRef, {'entries': entries});
      });
    } catch (e) {
      debugPrint('Error updating leaderboard: $e');
    }
  }
}
