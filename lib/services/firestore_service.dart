import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/foundation.dart';

import '../models/course_model.dart';
import '../models/leaderboard_model.dart';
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

  // ─── Friends Operations ─────────────────────────────────────────

  Future<List<UserModel>> searchUsers(String query) async {
    if (!isAvailable) return [];

    try {
      final snapshot = await _firestore
          .collection('users')
          .where('displayName', isGreaterThanOrEqualTo: query)
          .where('displayName', isLessThanOrEqualTo: '$query\uf8ff')
          .limit(20)
          .get();

      return snapshot.docs
          .map((doc) => UserModel.fromJson(doc.data()))
          .toList();
    } catch (e) {
      debugPrint('Error searching users: $e');
      return [];
    }
  }

  Future<List<UserModel>> getFriends(List<String> friendIds) async {
    if (friendIds.isEmpty || !isAvailable) return [];

    try {
      final friends = <UserModel>[];
      // Firestore 'in' query supports max 30 items
      final chunks = _chunkList(friendIds, 30);

      for (final chunk in chunks) {
        final snapshot = await _firestore
            .collection('users')
            .where(FieldPath.documentId, whereIn: chunk)
            .get();

        friends.addAll(
          snapshot.docs.map((doc) => UserModel.fromJson(doc.data())),
        );
      }

      return friends;
    } catch (e) {
      debugPrint('Error getting friends: $e');
      return [];
    }
  }

  Stream<List<UserModel>> friendsStream(List<String> friendIds) {
    if (friendIds.isEmpty || !isAvailable) return Stream.value([]);

    return _firestore
        .collection('users')
        .where(FieldPath.documentId, whereIn: friendIds.take(30).toList())
        .snapshots()
        .map((snapshot) => snapshot.docs
            .map((doc) => UserModel.fromJson(doc.data()))
            .toList());
  }

  Future<void> addFriend(String userId, String friendId) async {
    if (!isAvailable) return;

    try {
      final userRef = _firestore.collection('users').doc(userId);
      final friendRef = _firestore.collection('users').doc(friendId);

      await _firestore.runTransaction((transaction) async {
        final userDoc = await transaction.get(userRef);
        final friendDoc = await transaction.get(friendRef);

        if (!userDoc.exists || !friendDoc.exists) return;

        final currentFriends =
            List<String>.from(userDoc.data()!['friends'] ?? []);
        if (!currentFriends.contains(friendId)) {
          currentFriends.add(friendId);
          transaction.update(userRef, {'friends': currentFriends});
        }

        final friendFriends =
            List<String>.from(friendDoc.data()!['friends'] ?? []);
        if (!friendFriends.contains(userId)) {
          friendFriends.add(userId);
          transaction.update(friendRef, {'friends': friendFriends});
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
      final friendRef = _firestore.collection('users').doc(friendId);

      await _firestore.runTransaction((transaction) async {
        final userDoc = await transaction.get(userRef);
        final friendDoc = await transaction.get(friendRef);

        if (userDoc.exists) {
          final currentFriends =
              List<String>.from(userDoc.data()!['friends'] ?? []);
          currentFriends.remove(friendId);
          transaction.update(userRef, {'friends': currentFriends});
        }

        if (friendDoc.exists) {
          final friendFriends =
              List<String>.from(friendDoc.data()!['friends'] ?? []);
          friendFriends.remove(userId);
          transaction.update(friendRef, {'friends': friendFriends});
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
      chunks.add(list.sublist(
        i,
        i + chunkSize > list.length ? list.length : i + chunkSize,
      ));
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
          final completedLessons =
              List<String>.from(data['completedLessons'] ?? []);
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
      final doc =
          await _firestore.collection('leaderboards').doc(leagueId).get();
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
