// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'question_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$QuestionModelImpl _$$QuestionModelImplFromJson(Map<String, dynamic> json) =>
    _$QuestionModelImpl(
      id: json['id'] as String,
      type: $enumDecode(_$QuestionTypeEnumMap, json['type']),
      questionText: json['questionText'] as String,
      code: json['code'] as String?,
      options:
          (json['options'] as List<dynamic>).map((e) => e as String).toList(),
      correctAnswer: json['correctAnswer'] as String,
      explanation: json['explanation'] as String,
      hint: json['hint'] as String?,
      difficulty: (json['difficulty'] as num).toInt(),
    );

Map<String, dynamic> _$$QuestionModelImplToJson(_$QuestionModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'type': _$QuestionTypeEnumMap[instance.type]!,
      'questionText': instance.questionText,
      'code': instance.code,
      'options': instance.options,
      'correctAnswer': instance.correctAnswer,
      'explanation': instance.explanation,
      'hint': instance.hint,
      'difficulty': instance.difficulty,
    };

const _$QuestionTypeEnumMap = {
  QuestionType.multipleChoice: 'multipleChoice',
  QuestionType.fillInBlank: 'fillInBlank',
  QuestionType.codeOrdering: 'codeOrdering',
  QuestionType.bugFixing: 'bugFixing',
  QuestionType.outputPrediction: 'outputPrediction',
  QuestionType.matching: 'matching',
  QuestionType.trueFalse: 'trueFalse',
  QuestionType.codeWriting: 'codeWriting',
};
