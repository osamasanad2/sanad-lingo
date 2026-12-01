// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'course_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$CourseModelImpl _$$CourseModelImplFromJson(Map<String, dynamic> json) =>
    _$CourseModelImpl(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
      icon: json['icon'] as String,
      color: json['color'] as String,
      category: $enumDecode(_$CategoryEnumMap, json['category']),
      difficulty: $enumDecode(_$DifficultyEnumMap, json['difficulty']),
      totalLessons: (json['totalLessons'] as num).toInt(),
      totalXP: (json['totalXP'] as num).toInt(),
      units: (json['units'] as List<dynamic>)
          .map((e) => UnitModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      skills:
          (json['skills'] as List<dynamic>).map((e) => e as String).toList(),
    );

Map<String, dynamic> _$$CourseModelImplToJson(_$CourseModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'description': instance.description,
      'icon': instance.icon,
      'color': instance.color,
      'category': _$CategoryEnumMap[instance.category]!,
      'difficulty': _$DifficultyEnumMap[instance.difficulty]!,
      'totalLessons': instance.totalLessons,
      'totalXP': instance.totalXP,
      'units': instance.units,
      'skills': instance.skills,
    };

const _$CategoryEnumMap = {
  Category.web: 'web',
  Category.mobile: 'mobile',
  Category.desktop: 'desktop',
  Category.data: 'data',
  Category.systems: 'systems',
  Category.functional: 'functional',
  Category.scripting: 'scripting',
  Category.gaming: 'gaming',
  Category.blockchain: 'blockchain',
  Category.education: 'education',
};

const _$DifficultyEnumMap = {
  Difficulty.beginner: 'beginner',
  Difficulty.intermediate: 'intermediate',
  Difficulty.advanced: 'advanced',
};
