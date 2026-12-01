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
    required DateTime startedAt,
    required DateTime lastAccessed,
  }) = _CourseProgress;

  factory CourseProgress.fromJson(Map<String, dynamic> json) =>
      _$CourseProgressFromJson(json);
}
