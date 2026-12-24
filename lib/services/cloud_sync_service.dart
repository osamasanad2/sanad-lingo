import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'firestore_service.dart';

/// Represents the current synchronization state of [CloudSyncService].
enum SyncStatus {
  idle,
  syncing,
  synced,
  offline,
}

/// A single queued progress update waiting to be flushed to Firestore.
@immutable
class PendingSyncUpdate {
  final String userId;
  final int? xpDelta;
  final String? completedLessonId;
  final int? streakCount;
  final String? subscriptionTier;
  final Map<String, dynamic>? extra;
  final DateTime queuedAt;

  const PendingSyncUpdate({
    required this.userId,
    this.xpDelta,
    this.completedLessonId,
    this.streakCount,
    this.subscriptionTier,
    this.extra,
    required this.queuedAt,
  });

  Map<String, dynamic> toJson() => {
        'userId': userId,
        if (xpDelta != null) 'xpDelta': xpDelta,
        if (completedLessonId != null) 'completedLessonId': completedLessonId,
        if (streakCount != null) 'streakCount': streakCount,
        if (subscriptionTier != null) 'subscriptionTier': subscriptionTier,
        if (extra != null) 'extra': extra,
        'queuedAt': queuedAt.toUtc().toIso8601String(),
      };

  factory PendingSyncUpdate.fromJson(Map<String, dynamic> json) {
    return PendingSyncUpdate(
      userId: json['userId'] as String,
      xpDelta: json['xpDelta'] as int?,
      completedLessonId: json['completedLessonId'] as String?,
      streakCount: json['streakCount'] as int?,
      subscriptionTier: json['subscriptionTier'] as String?,
      extra: json['extra'] != null
          ? Map<String, dynamic>.from(json['extra'] as Map)
          : null,
      queuedAt: DateTime.parse(json['queuedAt'] as String),
    );
  }
}

/// Offline-first synchronization manager that queues user progress updates
/// (XP, completed lessons, streaks, subscription tier) in [SharedPreferences]
/// and flushes them to [FirestoreService] whenever Firebase is available and
/// the device is online.
class CloudSyncService {
  static const String queueStorageKey = 'cloud_sync_pending_queue';

  final FirestoreService _firestoreService;
  final Future<bool> Function()? _connectivityChecker;

  final ValueNotifier<SyncStatus> statusNotifier =
      ValueNotifier<SyncStatus>(SyncStatus.idle);

  CloudSyncService({
    FirestoreService? firestoreService,
    Future<bool> Function()? connectivityChecker,
  })  : _firestoreService = firestoreService ?? FirestoreService(),
        _connectivityChecker = connectivityChecker;

  SyncStatus get status => statusNotifier.value;

  Future<bool> _canSync() async {
    if (!_firestoreService.isAvailable) return false;
    if (_connectivityChecker != null) {
      return await _connectivityChecker();
    }
    return true;
  }

  /// Reads all currently queued updates from [SharedPreferences].
  Future<List<PendingSyncUpdate>> getPendingUpdates() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(queueStorageKey);
    if (raw == null || raw.isEmpty) return [];

    try {
      final decoded = jsonDecode(raw) as List<dynamic>;
      return decoded
          .map((item) =>
              PendingSyncUpdate.fromJson(Map<String, dynamic>.from(item as Map)))
          .toList();
    } catch (e) {
      debugPrint('[CloudSyncService] Failed to decode pending queue: $e');
      return [];
    }
  }

  /// Returns the number of updates currently waiting in the offline queue.
  Future<int> getPendingCount() async {
    final updates = await getPendingUpdates();
    return updates.length;
  }

  Future<void> _saveQueue(List<PendingSyncUpdate> updates) async {
    final prefs = await SharedPreferences.getInstance();
    if (updates.isEmpty) {
      await prefs.remove(queueStorageKey);
    } else {
      final encoded = jsonEncode(updates.map((u) => u.toJson()).toList());
      await prefs.setString(queueStorageKey, encoded);
    }
  }

  /// Queues a progress update locally and immediately attempts to flush if
  /// Firebase is available and online.
  Future<void> queueProgressUpdate({
    required String userId,
    int? xpDelta,
    String? completedLessonId,
    int? streakCount,
    String? subscriptionTier,
    Map<String, dynamic>? extra,
  }) async {
    final update = PendingSyncUpdate(
      userId: userId,
      xpDelta: xpDelta,
      completedLessonId: completedLessonId,
      streakCount: streakCount,
      subscriptionTier: subscriptionTier,
      extra: extra,
      queuedAt: DateTime.now().toUtc(),
    );

    final queue = await getPendingUpdates();
    queue.add(update);
    await _saveQueue(queue);

    await flushPendingUpdates();
  }

  /// Flushes all queued updates to [FirestoreService].
  ///
  /// Returns `true` if the queue is empty or all updates were successfully
  /// flushed, and `false` if offline or if any update failed to sync.
  Future<bool> flushPendingUpdates() async {
    final queue = await getPendingUpdates();
    if (queue.isEmpty) {
      if (statusNotifier.value != SyncStatus.synced) {
        statusNotifier.value = SyncStatus.idle;
      }
      return true;
    }

    final online = await _canSync();
    if (!online) {
      statusNotifier.value = SyncStatus.offline;
      return false;
    }

    statusNotifier.value = SyncStatus.syncing;

    // Group updates by userId so we issue one merged write per user.
    final groupedByUser = <String, List<PendingSyncUpdate>>{};
    for (final update in queue) {
      groupedByUser.putIfAbsent(update.userId, () => []).add(update);
    }

    final failedUpdates = <PendingSyncUpdate>[];

    for (final entry in groupedByUser.entries) {
      final userId = entry.key;
      final userUpdates = entry.value;
      final payload = _buildMergedPayload(userUpdates);

      try {
        await _firestoreService.updateUser(userId, payload);
      } catch (e) {
        debugPrint('[CloudSyncService] Failed to sync user $userId: $e');
        failedUpdates.addAll(userUpdates);
      }
    }

    await _saveQueue(failedUpdates);

    if (failedUpdates.isEmpty) {
      statusNotifier.value = SyncStatus.synced;
      return true;
    } else {
      statusNotifier.value = SyncStatus.offline;
      return false;
    }
  }

  Map<String, dynamic> _buildMergedPayload(List<PendingSyncUpdate> updates) {
    var totalXpDelta = 0;
    var hasXpDelta = false;
    final completedLessons = <String>{};
    int? latestStreak;
    String? latestTier;
    final mergedExtra = <String, dynamic>{};

    for (final update in updates) {
      if (update.xpDelta != null) {
        totalXpDelta += update.xpDelta!;
        hasXpDelta = true;
      }
      if (update.completedLessonId != null) {
        completedLessons.add(update.completedLessonId!);
      }
      if (update.streakCount != null) {
        latestStreak = update.streakCount;
      }
      if (update.subscriptionTier != null) {
        latestTier = update.subscriptionTier;
      }
      if (update.extra != null) {
        mergedExtra.addAll(update.extra!);
      }
    }

    return <String, dynamic>{
      if (hasXpDelta) 'pendingXpDelta': totalXpDelta,
      if (completedLessons.isNotEmpty)
        'completedLessons': completedLessons.toList(),
      if (latestStreak != null) 'streak': latestStreak,
      if (latestTier != null) 'subscriptionTier': latestTier,
      ...mergedExtra,
      'lastSyncedAt': DateTime.now().toUtc().toIso8601String(),
    };
  }

  /// Clears all queued updates without syncing (e.g. on user sign-out).
  Future<void> clearQueue() async {
    await _saveQueue([]);
    statusNotifier.value = SyncStatus.idle;
  }

  void dispose() {
    statusNotifier.dispose();
  }
}
