import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/daily_quest_model.dart';

/// Manages daily quests and referral code generation for SanadLingo.
///
/// Quest progress is persisted locally in [SharedPreferences] and resets
/// automatically each day based on the current UTC date.
class DailyQuestService {
  static final DailyQuestService _instance = DailyQuestService._internal();

  factory DailyQuestService() => _instance;

  DailyQuestService._internal();

  static const String questCompleteLesson = 'complete_lesson';
  static const String questEarnXp = 'earn_xp';
  static const String questSolveCodeChallenge = 'solve_code_challenge';

  static const String _questsStorageKey = 'sanad_lingo_daily_quests';
  static const String _dateStorageKey = 'sanad_lingo_daily_quests_utc_date';

  static const String _referralAlphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

  /// Default set of 3 daily quests.
  static List<DailyQuest> defaultQuests() => const [
        DailyQuest(
          id: questCompleteLesson,
          title: 'Complete 1 Lesson',
          description: 'Finish any lesson today',
          targetCount: 1,
          rewardGems: 20,
        ),
        DailyQuest(
          id: questEarnXp,
          title: 'Earn 50 XP',
          description: 'Collect 50 XP from lessons or practice',
          targetCount: 50,
          rewardGems: 30,
        ),
        DailyQuest(
          id: questSolveCodeChallenge,
          title: 'Solve 1 Code Challenge',
          description: 'Pass a coding challenge',
          targetCount: 1,
          rewardGems: 25,
        ),
      ];

  /// Reactive list of today's daily quests for UI widgets.
  final ValueNotifier<List<DailyQuest>> questsNotifier =
      ValueNotifier<List<DailyQuest>>(defaultQuests());

  String? _loadedUtcDate;

  /// Loads persisted daily quests from [SharedPreferences], resetting them if
  /// the stored UTC date does not match today's UTC date.
  Future<void> init({DateTime? now}) async {
    final todayUtc = _formatUtcDate((now ?? DateTime.now()).toUtc());
    final prefs = await SharedPreferences.getInstance();
    final storedDate = prefs.getString(_dateStorageKey);
    final rawJson = prefs.getString(_questsStorageKey);

    if (storedDate == todayUtc && rawJson != null && rawJson.isNotEmpty) {
      try {
        final decoded = jsonDecode(rawJson) as List<dynamic>;
        final quests = decoded
            .map((e) => DailyQuest.fromJson(e as Map<String, dynamic>))
            .toList(growable: false);
        if (quests.isNotEmpty) {
          _loadedUtcDate = todayUtc;
          questsNotifier.value = quests;
          return;
        }
      } catch (_) {
        // Fall through to reset with defaults if stored JSON is corrupted.
      }
    }

    final fresh = defaultQuests();
    _loadedUtcDate = todayUtc;
    questsNotifier.value = fresh;
    await _persist(prefs, todayUtc, fresh);
  }

  /// Increments progress for the quest matching [questId] by [amount].
  Future<void> recordProgress(String questId, int amount, {DateTime? now}) async {
    if (amount <= 0) return;
    await _ensureCurrentDay(now: now);

    var changed = false;
    final updated = questsNotifier.value.map((quest) {
      if (quest.id != questId) return quest;
      final nextCount = (quest.currentCount + amount).clamp(0, quest.targetCount);
      if (nextCount == quest.currentCount) return quest;
      changed = true;
      return quest.copyWith(currentCount: nextCount);
    }).toList(growable: false);

    if (!changed) return;

    questsNotifier.value = updated;
    final prefs = await SharedPreferences.getInstance();
    final utcDate = _loadedUtcDate ?? _formatUtcDate((now ?? DateTime.now()).toUtc());
    await _persist(prefs, utcDate, updated);
  }

  /// Claims the gem reward for a completed, unclaimed quest.
  ///
  /// Returns the number of gems awarded, or `0` if the quest is not found,
  /// not yet completed, or already claimed.
  Future<int> claimReward(String questId, {DateTime? now}) async {
    await _ensureCurrentDay(now: now);

    var awardedGems = 0;
    final updated = questsNotifier.value.map((quest) {
      if (quest.id != questId) return quest;
      if (!quest.isCompleted || quest.isClaimed) return quest;
      awardedGems = quest.rewardGems;
      return quest.copyWith(isClaimed: true);
    }).toList(growable: false);

    if (awardedGems == 0) return 0;

    questsNotifier.value = updated;
    final prefs = await SharedPreferences.getInstance();
    final utcDate = _loadedUtcDate ?? _formatUtcDate((now ?? DateTime.now()).toUtc());
    await _persist(prefs, utcDate, updated);
    return awardedGems;
  }

  /// Generates a deterministic referral code in the format `SANAD-XXXX`
  /// for the given [userId].
  String getReferralCode(String userId) {
    final normalized = userId.trim().isEmpty ? 'guest' : userId.trim();
    // 32-bit FNV-1a hash for deterministic cross-platform code generation.
    var hash = 0x811c9dc5;
    for (final unit in normalized.codeUnits) {
      hash ^= unit;
      hash = (hash * 0x01000193) & 0xFFFFFFFF;
    }

    final buffer = StringBuffer('SANAD-');
    const base = _referralAlphabet.length;
    var value = hash;
    for (var i = 0; i < 4; i++) {
      buffer.write(_referralAlphabet[value % base]);
      value = (value ~/ base) ^ ((hash >> (i * 5)) & 0xFF);
      if (value < 0) value = -value;
    }
    return buffer.toString();
  }

  /// Resets in-memory state for unit tests.
  @visibleForTesting
  void resetForTesting() {
    _loadedUtcDate = null;
    questsNotifier.value = defaultQuests();
  }

  Future<void> _ensureCurrentDay({DateTime? now}) async {
    final todayUtc = _formatUtcDate((now ?? DateTime.now()).toUtc());
    if (_loadedUtcDate != todayUtc) {
      await init(now: now);
    }
  }

  Future<void> _persist(
    SharedPreferences prefs,
    String utcDate,
    List<DailyQuest> quests,
  ) async {
    await prefs.setString(_dateStorageKey, utcDate);
    await prefs.setString(
      _questsStorageKey,
      jsonEncode(quests.map((q) => q.toJson()).toList(growable: false)),
    );
  }

  String _formatUtcDate(DateTime utc) {
    final y = utc.year.toString().padLeft(4, '0');
    final m = utc.month.toString().padLeft(2, '0');
    final d = utc.day.toString().padLeft(2, '0');
    return '$y-$m-$d';
  }
}
