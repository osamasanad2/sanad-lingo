import 'package:freezed_annotation/freezed_annotation.dart';

import 'enums.dart';

part 'leaderboard_model.freezed.dart';
part 'leaderboard_model.g.dart';

@freezed
class LeaderboardEntry with _$LeaderboardEntry {
  const factory LeaderboardEntry({
    required String userId,
    required String displayName,
    required String photoURL,
    required int xp,
    required int rank,
  }) = _LeaderboardEntry;

  factory LeaderboardEntry.fromJson(Map<String, dynamic> json) =>
      _$LeaderboardEntryFromJson(json);
}

@freezed
class LeaderboardModel with _$LeaderboardModel {
  const factory LeaderboardModel({
    required String leagueId,
    required League leagueName,
    required DateTime startDate,
    required DateTime endDate,
    required List<LeaderboardEntry> entries,
    required List<LeaderboardEntry> top3,
  }) = _LeaderboardModel;

  factory LeaderboardModel.fromJson(Map<String, dynamic> json) =>
      _$LeaderboardModelFromJson(json);
}
