import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:sanad_lingo/services/daily_quest_service.dart';

void main() {
  late DailyQuestService service;

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    service = DailyQuestService();
    service.resetForTesting();
  });

  group('DailyQuestService', () {
    test('init loads 3 default daily quests', () async {
      await service.init(now: DateTime.utc(2026, 12, 26, 10));

      final quests = service.questsNotifier.value;
      expect(quests.length, 3);
      expect(quests[0].id, DailyQuestService.questCompleteLesson);
      expect(quests[0].title, 'Complete 1 Lesson');
      expect(quests[0].rewardGems, 20);
      expect(quests[1].id, DailyQuestService.questEarnXp);
      expect(quests[1].title, 'Earn 50 XP');
      expect(quests[1].rewardGems, 30);
      expect(quests[2].id, DailyQuestService.questSolveCodeChallenge);
      expect(quests[2].title, 'Solve 1 Code Challenge');
      expect(quests[2].rewardGems, 25);
    });

    test('recordProgress updates progress and completion state', () async {
      final now = DateTime.utc(2026, 12, 26, 10);
      await service.init(now: now);

      await service.recordProgress(DailyQuestService.questEarnXp, 25, now: now);
      var xpQuest = service.questsNotifier.value
          .firstWhere((q) => q.id == DailyQuestService.questEarnXp);
      expect(xpQuest.currentCount, 25);
      expect(xpQuest.progress, 0.5);
      expect(xpQuest.isCompleted, isFalse);

      await service.recordProgress(DailyQuestService.questEarnXp, 40, now: now);
      xpQuest = service.questsNotifier.value
          .firstWhere((q) => q.id == DailyQuestService.questEarnXp);
      expect(xpQuest.currentCount, 50);
      expect(xpQuest.progress, 1.0);
      expect(xpQuest.isCompleted, isTrue);
    });

    test('claimReward awards gems only once after completion', () async {
      final now = DateTime.utc(2026, 12, 26, 10);
      await service.init(now: now);

      // Cannot claim before completion.
      final beforeComplete = await service.claimReward(
        DailyQuestService.questCompleteLesson,
        now: now,
      );
      expect(beforeComplete, 0);

      // Complete and claim.
      await service.recordProgress(
        DailyQuestService.questCompleteLesson,
        1,
        now: now,
      );
      final claimed = await service.claimReward(
        DailyQuestService.questCompleteLesson,
        now: now,
      );
      expect(claimed, 20);

      final quest = service.questsNotifier.value
          .firstWhere((q) => q.id == DailyQuestService.questCompleteLesson);
      expect(quest.isClaimed, isTrue);

      // Duplicate claim returns 0.
      final duplicate = await service.claimReward(
        DailyQuestService.questCompleteLesson,
        now: now,
      );
      expect(duplicate, 0);
    });

    test('resets quests on a new UTC date', () async {
      final day1 = DateTime.utc(2026, 12, 26, 23, 50);
      await service.init(now: day1);
      await service.recordProgress(
        DailyQuestService.questSolveCodeChallenge,
        1,
        now: day1,
      );
      expect(
        service.questsNotifier.value
            .firstWhere(
                (q) => q.id == DailyQuestService.questSolveCodeChallenge)
            .isCompleted,
        isTrue,
      );

      // Next UTC day resets progress.
      final day2 = DateTime.utc(2026, 12, 27, 0, 5);
      await service.init(now: day2);
      final resetQuest = service.questsNotifier.value.firstWhere(
        (q) => q.id == DailyQuestService.questSolveCodeChallenge,
      );
      expect(resetQuest.currentCount, 0);
      expect(resetQuest.isCompleted, isFalse);
      expect(resetQuest.isClaimed, isFalse);
    });

    test('getReferralCode is deterministic and formatted as SANAD-XXXX', () {
      final codeA1 = service.getReferralCode('user_123');
      final codeA2 = service.getReferralCode('user_123');
      final codeB = service.getReferralCode('user_456');

      expect(codeA1, matches(RegExp(r'^SANAD-[A-Z0-9]{4}$')));
      expect(codeA1, equals(codeA2));
      expect(codeA1, isNot(equals(codeB)));
    });
  });
}
