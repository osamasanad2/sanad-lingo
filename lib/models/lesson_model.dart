import 'package:freezed_annotation/freezed_annotation.dart';

import 'question_model.dart';

part 'lesson_model.freezed.dart';
part 'lesson_model.g.dart';

@freezed
class LessonModel with _$LessonModel {
  const factory LessonModel({
    required String id,
    required String name,
    required int xpReward,
    required List<QuestionModel> questions,
    String? nameAr,
    String? introduction,
    String? introductionAr,
    String? exampleCode,
    String? keyTakeaway,
    String? keyTakeawayAr,
    @Default(false) bool isCompleted,
    @Default(0) int crownsEarned,
  }) = _LessonModel;

  factory LessonModel.fromJson(Map<String, dynamic> json) =>
      _$LessonModelFromJson(json);
}
