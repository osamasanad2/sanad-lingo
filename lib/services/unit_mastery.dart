import '../models/course_model.dart';
import '../models/course_progress_model.dart';
import '../models/unit_model.dart';

/// Unit mastery gating: the next unit unlocks when the previous unit
/// is genuinely mastered, not merely visited.
///
/// A unit is mastered when either:
///  * its checkpoint was passed (>= 2 of 3 checkpoint questions), or
///  * every lesson is completed AND the average best-session accuracy
///    across its lessons is at least [masteryAccuracyThreshold] (80%).
///    Best accuracy is recorded per lesson in
///    [CourseProgress.bestAccuracyByLesson]; for progress recorded
///    before that field existed, crowns are the fallback proxy
///    (3 crowns = 100%, 2 = >=70%, 1 = below), so a legacy learner
///    needs near-perfect crowns to count as mastered without replaying.
///
/// Grandfathering: existing progress is never wiped or re-locked. A
/// unit stays unlocked if the learner already completed any lesson in
/// it (or a later unit). The legacy `requiredCrowns` thresholds no
/// longer govern unlocking: completing a unit always earned enough
/// crowns to meet them, so they never actually required mastery.
///
/// Free/Pro interplay: this gate is about learning order and applies
/// equally to everyone, including free v1 where monetization is off
/// and every unit is open. In a later monetized build the
/// EntitlementGate additionally decides which units free users may
/// open at all; mastery still decides the sequence, and Pro never
/// skips mastery.
class UnitMastery {
  UnitMastery._();

  static const double masteryAccuracyThreshold = 0.8;

  /// Checkpoint pass mark: at least 2 of its 3 questions.
  static const double checkpointPassFraction = 2 / 3;

  static bool checkpointPassed({
    required int correctAnswers,
    required int totalQuestions,
  }) {
    if (totalQuestions <= 0) return false;
    return correctAnswers / totalQuestions >= checkpointPassFraction;
  }

  /// Average best accuracy across [unit]'s lessons, or null when no
  /// lesson has a recorded accuracy yet. Lessons without a recorded
  /// accuracy fall back to their crown proxy; uncompleted lessons
  /// count as 0 so a partially finished unit cannot average out.
  static double unitAccuracy(UnitModel unit, CourseProgress? progress) {
    if (unit.lessons.isEmpty || progress == null) return 0;
    var total = 0.0;
    for (final lesson in unit.lessons) {
      final recorded = progress.bestAccuracyByLesson[lesson.id];
      if (recorded != null) {
        total += recorded.clamp(0.0, 1.0);
      } else if (progress.completedLessons.contains(lesson.id)) {
        total += _crownProxy(progress.crownsByLesson[lesson.id] ?? 1);
      }
    }
    return total / unit.lessons.length;
  }

  static double _crownProxy(int crowns) {
    switch (crowns) {
      case 3:
        return 1.0;
      case 2:
        return 0.75;
      default:
        return 0.5;
    }
  }

  static bool isUnitCompleted(UnitModel unit, CourseProgress? progress) {
    if (progress == null || unit.lessons.isEmpty) return false;
    return unit.lessons.every(
      (lesson) => progress.completedLessons.contains(lesson.id),
    );
  }

  static bool isUnitMastered(UnitModel unit, CourseProgress? progress) {
    if (progress == null) return false;
    if (progress.checkpointPassedUnits.contains(unit.id)) return true;
    if (!isUnitCompleted(unit, progress)) return false;
    return unitAccuracy(unit, progress) >= masteryAccuracyThreshold;
  }

  /// Whether [unitIndex] may be entered.
  static bool isUnitUnlocked({
    required CourseModel course,
    required int unitIndex,
    required CourseProgress? progress,
  }) {
    if (unitIndex <= 0) return true;
    if (unitIndex >= course.units.length) return false;
    if (progress == null) return false;

    // Grandfathering: never re-lock what a learner already reached.
    final reachedThisOrLater = course.units
        .skip(unitIndex)
        .expand((u) => u.lessons)
        .any((lesson) => progress.completedLessons.contains(lesson.id));
    if (reachedThisOrLater) return true;

    return isUnitMastered(course.units[unitIndex - 1], progress);
  }

  /// How many lessons of the previous unit remain, for lock messaging.
  static int lessonsRemainingInUnit(UnitModel unit, CourseProgress? progress) {
    if (progress == null) return unit.lessons.length;
    return unit.lessons
        .where((lesson) => !progress.completedLessons.contains(lesson.id))
        .length;
  }

  /// All units mastered/completed: the final-exam entry condition.
  static bool isCourseCompleted(CourseModel course, CourseProgress? progress) {
    if (progress == null) return false;
    return course.units.every((unit) => isUnitCompleted(unit, progress));
  }
}
