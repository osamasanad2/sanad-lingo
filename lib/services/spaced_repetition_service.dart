import 'dart:convert';
import 'dart:math';

import 'package:shared_preferences/shared_preferences.dart';

import '../models/review_state_model.dart';

/// Pure scheduling rules for spaced repetition.
///
/// A wrong (or skipped) answer is a lapse: the streak resets and the
/// question comes back within hours, the same or next day. Correct
/// answers extend the interval through 1 / 3 / 7 / 14 / 30 days based
/// on the consecutive-correct streak, so a question the learner keeps
/// nailing is seen rarely, and one they keep missing returns often.
class ReviewScheduler {
  ReviewScheduler._();

  /// Interval in days after the 1st, 2nd, 3rd, 4th, 5th+ consecutive
  /// correct answer.
  static const List<int> correctIntervalDays = [1, 3, 7, 14, 30];

  /// How soon a lapsed question returns.
  static const Duration lapseDelay = Duration(hours: 12);

  static ReviewState schedule({
    required ReviewState? previous,
    required String questionId,
    required String courseId,
    required String lessonId,
    required String userId,
    required bool correct,
    required DateTime now,
  }) {
    if (!correct) {
      return ReviewState(
        questionId: questionId,
        courseId: courseId,
        lessonId: lessonId,
        userId: userId,
        lastSeenAt: now,
        nextDueAt: now.add(lapseDelay),
        correctStreak: 0,
        lapses: (previous?.lapses ?? 0) + 1,
        attempts: (previous?.attempts ?? 0) + 1,
      );
    }
    final streak = (previous?.correctStreak ?? 0) + 1;
    final intervalDays =
        correctIntervalDays[min(streak - 1, correctIntervalDays.length - 1)];
    return ReviewState(
      questionId: questionId,
      courseId: courseId,
      lessonId: lessonId,
      userId: userId,
      lastSeenAt: now,
      nextDueAt: now.add(Duration(days: intervalDays)),
      correctStreak: streak,
      lapses: previous?.lapses ?? 0,
      attempts: (previous?.attempts ?? 0) + 1,
    );
  }
}

/// Local persistence for [ReviewState]s, following the existing
/// SharedPreferences patterns in this codebase (see
/// MasterySessionTracker / DailyQuestService).
///
/// Storage is a single JSON list under one key, capped at
/// [maxStoredStates] entries (oldest-due pruned first). The model is
/// sync-friendly: a future Firestore mirror can upload [exportJson]
/// verbatim. Recording failures must never break a lesson, so callers
/// treat this as best-effort.
class SpacedRepetitionService {
  static const String storageKey = 'sanad_lingo.review_states.v1';
  static const int maxStoredStates = 5000;

  /// Questions presented in one review session.
  static const int reviewSessionSize = 20;

  final Future<SharedPreferences> Function() _prefsProvider;
  Map<String, ReviewState>? _cache;

  SpacedRepetitionService({Future<SharedPreferences> Function()? prefsProvider})
    : _prefsProvider = prefsProvider ?? SharedPreferences.getInstance;

  String _key(String userId, String courseId, String questionId) =>
      '$userId|$courseId|$questionId';

  Future<Map<String, ReviewState>> _load() async {
    final cached = _cache;
    if (cached != null) return cached;
    final states = <String, ReviewState>{};
    try {
      final prefs = await _prefsProvider();
      final raw = prefs.getString(storageKey);
      if (raw != null && raw.isNotEmpty) {
        final decoded = jsonDecode(raw);
        if (decoded is List) {
          for (final entry in decoded) {
            if (entry is Map<String, dynamic>) {
              try {
                final state = ReviewState.fromJson(entry);
                states[_key(state.userId, state.courseId, state.questionId)] =
                    state;
              } catch (_) {
                // Skip corrupt entries; never lose the whole queue.
              }
            }
          }
        }
      }
    } catch (_) {
      // Storage unavailable: behave as an empty queue.
    }
    _cache = states;
    return states;
  }

  Future<void> _persist() async {
    final states = await _load();
    var values = states.values.toList()
      ..sort((a, b) => a.nextDueAt.compareTo(b.nextDueAt));
    if (values.length > maxStoredStates) {
      values = values.sublist(values.length - maxStoredStates);
      _cache = {
        for (final state in values)
          _key(state.userId, state.courseId, state.questionId): state,
      };
    }
    final prefs = await _prefsProvider();
    await prefs.setString(
      storageKey,
      jsonEncode([for (final state in values) state.toJson()]),
    );
  }

  /// Records one answered/skipped question and returns its new state.
  Future<ReviewState> recordOutcome({
    required String questionId,
    required String courseId,
    required String lessonId,
    required bool correct,
    String userId = 'local',
    DateTime? now,
  }) async {
    final states = await _load();
    final key = _key(userId, courseId, questionId);
    final updated = ReviewScheduler.schedule(
      previous: states[key],
      questionId: questionId,
      courseId: courseId,
      lessonId: lessonId,
      userId: userId,
      correct: correct,
      now: now ?? DateTime.now(),
    );
    states[key] = updated;
    await _persist();
    return updated;
  }

  /// Due states for one course, most overdue first.
  Future<List<ReviewState>> dueForCourse(
    String courseId, {
    String userId = 'local',
    DateTime? now,
    int limit = reviewSessionSize,
  }) async {
    final states = await _load();
    final at = now ?? DateTime.now();
    final due =
        states.values
            .where(
              (s) =>
                  s.userId == userId && s.courseId == courseId && s.isDue(at),
            )
            .toList()
          ..sort((a, b) => a.nextDueAt.compareTo(b.nextDueAt));
    return due.take(limit).toList();
  }

  Future<int> dueCount(
    String courseId, {
    String userId = 'local',
    DateTime? now,
  }) async {
    final states = await _load();
    final at = now ?? DateTime.now();
    return states.values
        .where(
          (s) => s.userId == userId && s.courseId == courseId && s.isDue(at),
        )
        .length;
  }

  /// All states for a user/course (sync export / debugging).
  Future<List<Map<String, dynamic>>> exportJson({
    String userId = 'local',
    String? courseId,
  }) async {
    final states = await _load();
    return [
      for (final state in states.values)
        if (state.userId == userId &&
            (courseId == null || state.courseId == courseId))
          state.toJson(),
    ];
  }
}
