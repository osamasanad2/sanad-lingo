import 'package:flutter_test/flutter_test.dart';
import 'package:sanad_lingo/services/cloud_sync_service.dart';
import 'package:sanad_lingo/services/firestore_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _FakeFirestoreService extends FirestoreService {
  bool available;
  bool shouldThrow;
  final Map<String, Map<String, dynamic>> updatedUsers = {};

  _FakeFirestoreService({this.available = true, this.shouldThrow = false});

  @override
  bool get isAvailable => available;

  @override
  Future<void> updateUser(String userId, Map<String, dynamic> data) async {
    if (shouldThrow) {
      throw Exception('Simulated network error');
    }
    updatedUsers[userId] = data;
  }
}

void main() {
  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  group('CloudSyncService', () {
    test('starts in idle status with an empty queue', () async {
      final firestore = _FakeFirestoreService(available: false);
      final syncService = CloudSyncService(firestoreService: firestore);

      expect(syncService.status, SyncStatus.idle);
      expect(await syncService.getPendingCount(), 0);

      syncService.dispose();
    });

    test(
      'queues updates locally and transitions to offline when unavailable',
      () async {
        final firestore = _FakeFirestoreService(available: false);
        final syncService = CloudSyncService(firestoreService: firestore);

        await syncService.queueProgressUpdate(
          userId: 'user_1',
          xpDelta: 50,
          completedLessonId: 'python_1',
          streakCount: 3,
        );

        expect(syncService.status, SyncStatus.offline);
        expect(await syncService.getPendingCount(), 1);
        expect(firestore.updatedUsers, isEmpty);

        // Verify persistence across a fresh CloudSyncService instance.
        final reloadedService = CloudSyncService(firestoreService: firestore);
        final pending = await reloadedService.getPendingUpdates();
        expect(pending.length, 1);
        expect(pending.first.userId, 'user_1');
        expect(pending.first.xpDelta, 50);
        expect(pending.first.completedLessonId, 'python_1');
        expect(pending.first.streakCount, 3);

        syncService.dispose();
        reloadedService.dispose();
      },
    );

    test(
      'flushes queued updates and transitions syncing -> synced when online',
      () async {
        final firestore = _FakeFirestoreService(available: false);
        final syncService = CloudSyncService(firestoreService: firestore);

        final observedStatuses = <SyncStatus>[];
        syncService.statusNotifier.addListener(() {
          observedStatuses.add(syncService.statusNotifier.value);
        });

        // Queue two updates while offline.
        await syncService.queueProgressUpdate(
          userId: 'user_42',
          xpDelta: 25,
          completedLessonId: 'dart_1',
          streakCount: 4,
        );
        await syncService.queueProgressUpdate(
          userId: 'user_42',
          xpDelta: 35,
          completedLessonId: 'dart_2',
          streakCount: 5,
          subscriptionTier: 'pro',
        );

        expect(syncService.status, SyncStatus.offline);
        expect(await syncService.getPendingCount(), 2);

        // Come back online and flush.
        firestore.available = true;
        final flushed = await syncService.flushPendingUpdates();

        expect(flushed, isTrue);
        expect(syncService.status, SyncStatus.synced);
        expect(await syncService.getPendingCount(), 0);
        expect(
          observedStatuses,
          containsAllInOrder([
            SyncStatus.offline,
            SyncStatus.syncing,
            SyncStatus.synced,
          ]),
        );

        final syncedPayload = firestore.updatedUsers['user_42'];
        expect(syncedPayload, isNotNull);
        expect(syncedPayload!['pendingXpDelta'], 60);
        expect(
          syncedPayload['completedLessons'],
          containsAll(['dart_1', 'dart_2']),
        );
        expect(syncedPayload['streak'], 5);
        // Entitlement is server-only; clients never write tier.
        expect(syncedPayload.containsKey('subscriptionTier'), isFalse);

        syncService.dispose();
      },
    );

    test(
      'retains queued updates and sets offline status when sync throws',
      () async {
        final firestore = _FakeFirestoreService(
          available: true,
          shouldThrow: true,
        );
        final syncService = CloudSyncService(firestoreService: firestore);

        await syncService.queueProgressUpdate(userId: 'user_err', xpDelta: 100);

        expect(syncService.status, SyncStatus.offline);
        expect(await syncService.getPendingCount(), 1);

        syncService.dispose();
      },
    );
  });
}
