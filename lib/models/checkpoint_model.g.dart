// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'checkpoint_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$CheckpointModelImpl _$$CheckpointModelImplFromJson(
        Map<String, dynamic> json) =>
    _$CheckpointModelImpl(
      id: json['id'] as String,
      name: json['name'] as String,
      questions: (json['questions'] as List<dynamic>)
          .map((e) => QuestionModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      xpReward: (json['xpReward'] as num).toInt(),
      isCompleted: json['isCompleted'] as bool? ?? false,
    );

Map<String, dynamic> _$$CheckpointModelImplToJson(
        _$CheckpointModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'questions': instance.questions,
      'xpReward': instance.xpReward,
      'isCompleted': instance.isCompleted,
    };
