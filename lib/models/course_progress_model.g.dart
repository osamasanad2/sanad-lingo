// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'course_progress_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$CourseProgressImpl _$$CourseProgressImplFromJson(Map<String, dynamic> json) =>
    _$CourseProgressImpl(
      progress: (json['progress'] as num).toDouble(),
      unlockedUnits: (json['unlockedUnits'] as List<dynamic>)
          .map((e) => e as String)
          .toList(),
      completedLessons: (json['completedLessons'] as List<dynamic>)
          .map((e) => e as String)
          .toList(),
      crowns: (json['crowns'] as num?)?.toInt() ?? 0,
      crownsByLesson: (json['crownsByLesson'] as Map<String, dynamic>?)?.map(
            (k, e) => MapEntry(k, (e as num).toInt()),
          ) ??
          const {},
      bestAccuracyByLesson:
          (json['bestAccuracyByLesson'] as Map<String, dynamic>?)?.map(
                (k, e) => MapEntry(k, (e as num).toDouble()),
              ) ??
              const {},
      checkpointPassedUnits: (json['checkpointPassedUnits'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          const [],
      finalExamBestScore: (json['finalExamBestScore'] as num?)?.toDouble(),
      finalExamPassedAt: json['finalExamPassedAt'] == null
          ? null
          : DateTime.parse(json['finalExamPassedAt'] as String),
      startedAt: DateTime.parse(json['startedAt'] as String),
      lastAccessed: DateTime.parse(json['lastAccessed'] as String),
    );

Map<String, dynamic> _$$CourseProgressImplToJson(
        _$CourseProgressImpl instance) =>
    <String, dynamic>{
      'progress': instance.progress,
      'unlockedUnits': instance.unlockedUnits,
      'completedLessons': instance.completedLessons,
      'crowns': instance.crowns,
      'crownsByLesson': instance.crownsByLesson,
      'bestAccuracyByLesson': instance.bestAccuracyByLesson,
      'checkpointPassedUnits': instance.checkpointPassedUnits,
      'finalExamBestScore': instance.finalExamBestScore,
      'finalExamPassedAt': instance.finalExamPassedAt?.toIso8601String(),
      'startedAt': instance.startedAt.toIso8601String(),
      'lastAccessed': instance.lastAccessed.toIso8601String(),
    };
