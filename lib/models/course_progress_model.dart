import 'package:freezed_annotation/freezed_annotation.dart';

part 'course_progress_model.freezed.dart';
part 'course_progress_model.g.dart';

@freezed
class CourseProgress with _$CourseProgress {
  const factory CourseProgress({
    required double progress,
    required List<String> unlockedUnits,
    required List<String> completedLessons,
    @Default(0) int crowns,
    @Default({}) Map<String, int> crownsByLesson,

    /// Best session accuracy (0.0-1.0) per lesson id; drives unit
    /// mastery gating. Empty for progress recorded before Phase 5,
    /// where crowns are the fallback proxy (see UnitMastery).
    @Default({}) Map<String, double> bestAccuracyByLesson,

    /// Unit ids whose checkpoint quiz was passed (>= 2 of 3).
    @Default([]) List<String> checkpointPassedUnits,

    /// Best final-exam score (0.0-1.0) for this track, if attempted.
    double? finalExamBestScore,

    /// When the final exam was first passed, if ever.
    DateTime? finalExamPassedAt,
    required DateTime startedAt,
    required DateTime lastAccessed,
  }) = _CourseProgress;

  factory CourseProgress.fromJson(Map<String, dynamic> json) =>
      _$CourseProgressFromJson(json);
}
