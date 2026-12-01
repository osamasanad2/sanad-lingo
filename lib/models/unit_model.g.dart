// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'unit_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$UnitModelImpl _$$UnitModelImplFromJson(Map<String, dynamic> json) =>
    _$UnitModelImpl(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
      lessons: (json['lessons'] as List<dynamic>)
          .map((e) => LessonModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      checkpoint:
          CheckpointModel.fromJson(json['checkpoint'] as Map<String, dynamic>),
      nameAr: json['nameAr'] as String?,
      descriptionAr: json['descriptionAr'] as String?,
      requiredCrowns: (json['requiredCrowns'] as num?)?.toInt() ?? 0,
    );

Map<String, dynamic> _$$UnitModelImplToJson(_$UnitModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'description': instance.description,
      'lessons': instance.lessons,
      'checkpoint': instance.checkpoint,
      'nameAr': instance.nameAr,
      'descriptionAr': instance.descriptionAr,
      'requiredCrowns': instance.requiredCrowns,
    };
