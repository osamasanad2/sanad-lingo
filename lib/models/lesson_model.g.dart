// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'lesson_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$LessonModelImpl _$$LessonModelImplFromJson(Map<String, dynamic> json) =>
    _$LessonModelImpl(
      id: json['id'] as String,
      name: json['name'] as String,
      xpReward: (json['xpReward'] as num).toInt(),
      questions: (json['questions'] as List<dynamic>)
          .map((e) => QuestionModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      nameAr: json['nameAr'] as String?,
      introduction: json['introduction'] as String?,
      introductionAr: json['introductionAr'] as String?,
      exampleCode: json['exampleCode'] as String?,
      keyTakeaway: json['keyTakeaway'] as String?,
      keyTakeawayAr: json['keyTakeawayAr'] as String?,
      isCompleted: json['isCompleted'] as bool? ?? false,
      crownsEarned: (json['crownsEarned'] as num?)?.toInt() ?? 0,
    );

Map<String, dynamic> _$$LessonModelImplToJson(_$LessonModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'xpReward': instance.xpReward,
      'questions': instance.questions,
      'nameAr': instance.nameAr,
      'introduction': instance.introduction,
      'introductionAr': instance.introductionAr,
      'exampleCode': instance.exampleCode,
      'keyTakeaway': instance.keyTakeaway,
      'keyTakeawayAr': instance.keyTakeawayAr,
      'isCompleted': instance.isCompleted,
      'crownsEarned': instance.crownsEarned,
    };
