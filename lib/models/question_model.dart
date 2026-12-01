import 'package:freezed_annotation/freezed_annotation.dart';

import 'enums.dart';

part 'question_model.freezed.dart';
part 'question_model.g.dart';

@freezed
class QuestionModel with _$QuestionModel {
  const factory QuestionModel({
    required String id,
    required QuestionType type,
    required String questionText,
    String? code,
    required List<String> options,
    required String correctAnswer,
    required String explanation,
    String? hint,
    required int difficulty,
  }) = _QuestionModel;

  factory QuestionModel.fromJson(Map<String, dynamic> json) =>
      _$QuestionModelFromJson(json);
}
