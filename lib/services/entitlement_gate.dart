import 'package:shared_preferences/shared_preferences.dart';

import '../core/constants/app_constants.dart';
import '../models/question_model.dart';

/// Free vs Pro feature gates, in one place.
///
/// Principle from the monetization analysis: gate depth, speed and proof,
/// not core learning. When monetization is enabled, free keeps every
/// track's early units, a subset of each lesson's question bank and a
/// generous daily mastery-session cap; Pro unlocks the full bank,
/// unlimited sessions and unlimited hearts.
///
/// Owner decision (2026-12-26): v1 is fully free, so
/// [AppConstants.monetizationEnabled] defaults to false and every gate
/// below is open for everyone. The Pro rules only apply in a later
/// build compiled with `--dart-define=MONETIZATION_ENABLED=true`.
///
/// These are client-side UX gates. The question bank ships inside the
/// app bundle, so this does not (and cannot) prevent content extraction;
/// it controls the in-app experience, which is what subscribers pay for.
class EntitlementGate {
  EntitlementGate._();

  /// Units (0-based indices 0 and 1) fully available on the free tier.
  static const int freeFullUnits = 2;

  /// Fraction of each lesson's question pool available to free users.
  static const double freeQuestionBankFraction = 0.25;

  /// Whether a lesson may be started.
  ///
  /// Free: all lessons in the first [freeFullUnits] units, plus the
  /// first lesson of every later unit (a real taste of the depth).
  /// Pro: everything.
  static bool canAccessLesson({
    required bool isPro,
    required int unitIndex,
    required int lessonIndexInUnit,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) {
    if (!monetizationEnabled || isPro) return true;
    if (unitIndex < freeFullUnits) return true;
    return lessonIndexInUnit == 0;
  }

  /// The question pool a user may draw mastery sessions from.
  ///
  /// Pro gets the full pool. Free gets a deterministic, evenly-spread
  /// subset (every Nth question, so difficulties and types stay mixed)
  /// of about [freeQuestionBankFraction] of the pool, always including
  /// at least [AppConstants.masterySessionSize] questions when the pool
  /// has that many, so a free session is never starved.
  static List<QuestionModel> accessibleQuestions(
    List<QuestionModel> pool, {
    required bool isPro,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) {
    if (!monetizationEnabled || isPro || pool.isEmpty) {
      return List.of(pool);
    }

    var target = (pool.length * freeQuestionBankFraction).ceil();
    if (target < AppConstants.masterySessionSize) {
      target = AppConstants.masterySessionSize;
    }
    if (target >= pool.length) return List.of(pool);

    final step = pool.length / target;
    final subset = <QuestionModel>[];
    final seenIds = <String>{};
    for (var i = 0; i < target; i++) {
      final question = pool[(i * step).floor()];
      if (seenIds.add(question.id)) subset.add(question);
    }
    return subset;
  }

  /// Whether another mastery session may start today.
  static bool canStartMasterySession({
    required bool isPro,
    required int sessionsUsedToday,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) {
    if (!monetizationEnabled || isPro) return true;
    return sessionsUsedToday < AppConstants.freeDailyMasterySessions;
  }

  /// Free sessions left today; null means unlimited (Pro).
  static int? remainingFreeSessions({
    required bool isPro,
    required int sessionsUsedToday,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) {
    if (!monetizationEnabled || isPro) return null;
    final remaining = AppConstants.freeDailyMasterySessions - sessionsUsedToday;
    return remaining < 0 ? 0 : remaining;
  }

  /// Hearts are finite on free, unlimited on Pro.
  static bool hasUnlimitedHearts({
    required bool isPro,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) => !monetizationEnabled || isPro;

  /// Cross-session spaced-repetition review is free in v1. In a
  /// later monetized build it is a Pro feature (the core value of
  /// the full question bank, per the monetization analysis). The
  /// wrong-answer retry inside a lesson session stays free for
  /// everyone in every build: it is part of the lesson already
  /// started. Review state is recorded for everyone, so enabling
  /// monetization later surfaces the real due queue.
  static bool canAccessReview({
    required bool isPro,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) => !monetizationEnabled || isPro;
}

/// Counts mastery sessions started per calendar day, for the free-tier
/// daily cap.
///
/// This is a soft UX counter stored locally; it is NOT an entitlement
/// and grants nothing. Tampering with it only bypasses a daily cap, the
/// same class of limitation as the bundled question bank. Pro status
/// itself comes exclusively from the store via RevenueCat.
class MasterySessionTracker {
  static const String _dateKey = 'sanad_lingo.mastery_sessions_date';
  static const String _countKey = 'sanad_lingo.mastery_sessions_count';

  final Future<SharedPreferences> Function() _prefsProvider;

  MasterySessionTracker({Future<SharedPreferences> Function()? prefsProvider})
    : _prefsProvider = prefsProvider ?? SharedPreferences.getInstance;

  String _todayKey(DateTime now) =>
      '${now.year}-${now.month.toString().padLeft(2, '0')}-'
      '${now.day.toString().padLeft(2, '0')}';

  Future<int> sessionsUsedToday({DateTime? now}) async {
    final prefs = await _prefsProvider();
    if (prefs.getString(_dateKey) != _todayKey(now ?? DateTime.now())) {
      return 0;
    }
    return prefs.getInt(_countKey) ?? 0;
  }

  Future<int> recordSessionStarted({DateTime? now}) async {
    final prefs = await _prefsProvider();
    final today = _todayKey(now ?? DateTime.now());
    final current = prefs.getString(_dateKey) == today
        ? (prefs.getInt(_countKey) ?? 0)
        : 0;
    final updated = current + 1;
    await prefs.setString(_dateKey, today);
    await prefs.setInt(_countKey, updated);
    return updated;
  }
}
