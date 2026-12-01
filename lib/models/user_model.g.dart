// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'user_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$PowerUpsImpl _$$PowerUpsImplFromJson(Map<String, dynamic> json) =>
    _$PowerUpsImpl(
      streakFreeze: (json['streakFreeze'] as num?)?.toInt() ?? 0,
      doubleXP: (json['doubleXP'] as num?)?.toInt() ?? 0,
      hints: (json['hints'] as num?)?.toInt() ?? 0,
      timeFreeze: (json['timeFreeze'] as num?)?.toInt() ?? 0,
    );

Map<String, dynamic> _$$PowerUpsImplToJson(_$PowerUpsImpl instance) =>
    <String, dynamic>{
      'streakFreeze': instance.streakFreeze,
      'doubleXP': instance.doubleXP,
      'hints': instance.hints,
      'timeFreeze': instance.timeFreeze,
    };

_$LeagueInfoImpl _$$LeagueInfoImplFromJson(Map<String, dynamic> json) =>
    _$LeagueInfoImpl(
      league: $enumDecode(_$LeagueEnumMap, json['league']),
      leagueRank: (json['leagueRank'] as num).toInt(),
      leagueXP: (json['leagueXP'] as num).toInt(),
      promotionDate: DateTime.parse(json['promotionDate'] as String),
    );

Map<String, dynamic> _$$LeagueInfoImplToJson(_$LeagueInfoImpl instance) =>
    <String, dynamic>{
      'league': _$LeagueEnumMap[instance.league]!,
      'leagueRank': instance.leagueRank,
      'leagueXP': instance.leagueXP,
      'promotionDate': instance.promotionDate.toIso8601String(),
    };

const _$LeagueEnumMap = {
  League.bronze: 'bronze',
  League.silver: 'silver',
  League.gold: 'gold',
  League.platinum: 'platinum',
  League.diamond: 'diamond',
  League.obsidian: 'obsidian',
};

_$UserModelImpl _$$UserModelImplFromJson(Map<String, dynamic> json) =>
    _$UserModelImpl(
      id: json['id'] as String,
      displayName: json['displayName'] as String,
      email: json['email'] as String,
      photoURL: json['photoURL'] as String?,
      createdAt: DateTime.parse(json['createdAt'] as String),
      lastLogin: DateTime.parse(json['lastLogin'] as String),
      nativeLanguage:
          $enumDecode(_$NativeLanguageEnumMap, json['nativeLanguage']),
      totalXP: (json['totalXP'] as num?)?.toInt() ?? 0,
      currentStreak: (json['currentStreak'] as num?)?.toInt() ?? 0,
      longestStreak: (json['longestStreak'] as num?)?.toInt() ?? 0,
      gems: (json['gems'] as num?)?.toInt() ?? 0,
      hearts: (json['hearts'] as num?)?.toInt() ?? 5,
      lastLessonDate: json['lastLessonDate'] == null
          ? null
          : DateTime.parse(json['lastLessonDate'] as String),
      enrolledCourses: (json['enrolledCourses'] as Map<String, dynamic>?)?.map(
            (k, e) =>
                MapEntry(k, CourseProgress.fromJson(e as Map<String, dynamic>)),
          ) ??
          const {},
      achievements: (json['achievements'] as List<dynamic>?)
              ?.map((e) => AchievementModel.fromJson(e as Map<String, dynamic>))
              .toList() ??
          const [],
      friends: (json['friends'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          const [],
      inventory: PowerUps.fromJson(json['inventory'] as Map<String, dynamic>),
      leagueInfo: json['leagueInfo'] == null
          ? null
          : LeagueInfo.fromJson(json['leagueInfo'] as Map<String, dynamic>),
    );

Map<String, dynamic> _$$UserModelImplToJson(_$UserModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'displayName': instance.displayName,
      'email': instance.email,
      'photoURL': instance.photoURL,
      'createdAt': instance.createdAt.toIso8601String(),
      'lastLogin': instance.lastLogin.toIso8601String(),
      'nativeLanguage': _$NativeLanguageEnumMap[instance.nativeLanguage]!,
      'totalXP': instance.totalXP,
      'currentStreak': instance.currentStreak,
      'longestStreak': instance.longestStreak,
      'gems': instance.gems,
      'hearts': instance.hearts,
      'lastLessonDate': instance.lastLessonDate?.toIso8601String(),
      'enrolledCourses': instance.enrolledCourses,
      'achievements': instance.achievements,
      'friends': instance.friends,
      'inventory': instance.inventory,
      'leagueInfo': instance.leagueInfo,
    };

const _$NativeLanguageEnumMap = {
  NativeLanguage.ar: 'ar',
  NativeLanguage.en: 'en',
};
