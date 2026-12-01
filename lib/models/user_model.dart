import 'package:freezed_annotation/freezed_annotation.dart';

import 'achievement_model.dart';
import 'course_progress_model.dart';
import 'enums.dart';
import 'leaderboard_model.dart';

part 'user_model.freezed.dart';
part 'user_model.g.dart';

@freezed
class PowerUps with _$PowerUps {
  const factory PowerUps({
    @Default(0) int streakFreeze,
    @Default(0) int doubleXP,
    @Default(0) int hints,
    @Default(0) int timeFreeze,
  }) = _PowerUps;

  factory PowerUps.fromJson(Map<String, dynamic> json) =>
      _$PowerUpsFromJson(json);
}

@freezed
class LeagueInfo with _$LeagueInfo {
  const factory LeagueInfo({
    required League league,
    required int leagueRank,
    required int leagueXP,
    required DateTime promotionDate,
  }) = _LeagueInfo;

  factory LeagueInfo.fromJson(Map<String, dynamic> json) =>
      _$LeagueInfoFromJson(json);
}

@freezed
class UserModel with _$UserModel {
  const factory UserModel({
    required String id,
    required String displayName,
    required String email,
    String? photoURL,
    required DateTime createdAt,
    required DateTime lastLogin,
    required NativeLanguage nativeLanguage,
    @Default(0) int totalXP,
    @Default(0) int currentStreak,
    @Default(0) int longestStreak,
    @Default(0) int gems,
    @Default(5) int hearts,
    DateTime? lastLessonDate,
    @Default({}) Map<String, CourseProgress> enrolledCourses,
    @Default([]) List<AchievementModel> achievements,
    @Default([]) List<String> friends,
    required PowerUps inventory,
    LeagueInfo? leagueInfo,
  }) = _UserModel;

  factory UserModel.fromJson(Map<String, dynamic> json) =>
      _$UserModelFromJson(json);
}

enum NativeLanguage {
  @JsonValue('ar')
  ar,
  @JsonValue('en')
  en,
}
