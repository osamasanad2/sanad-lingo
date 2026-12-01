// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'user_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
    'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models');

PowerUps _$PowerUpsFromJson(Map<String, dynamic> json) {
  return _PowerUps.fromJson(json);
}

/// @nodoc
mixin _$PowerUps {
  int get streakFreeze => throw _privateConstructorUsedError;
  int get doubleXP => throw _privateConstructorUsedError;
  int get hints => throw _privateConstructorUsedError;
  int get timeFreeze => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $PowerUpsCopyWith<PowerUps> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $PowerUpsCopyWith<$Res> {
  factory $PowerUpsCopyWith(PowerUps value, $Res Function(PowerUps) then) =
      _$PowerUpsCopyWithImpl<$Res, PowerUps>;
  @useResult
  $Res call({int streakFreeze, int doubleXP, int hints, int timeFreeze});
}

/// @nodoc
class _$PowerUpsCopyWithImpl<$Res, $Val extends PowerUps>
    implements $PowerUpsCopyWith<$Res> {
  _$PowerUpsCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? streakFreeze = null,
    Object? doubleXP = null,
    Object? hints = null,
    Object? timeFreeze = null,
  }) {
    return _then(_value.copyWith(
      streakFreeze: null == streakFreeze
          ? _value.streakFreeze
          : streakFreeze // ignore: cast_nullable_to_non_nullable
              as int,
      doubleXP: null == doubleXP
          ? _value.doubleXP
          : doubleXP // ignore: cast_nullable_to_non_nullable
              as int,
      hints: null == hints
          ? _value.hints
          : hints // ignore: cast_nullable_to_non_nullable
              as int,
      timeFreeze: null == timeFreeze
          ? _value.timeFreeze
          : timeFreeze // ignore: cast_nullable_to_non_nullable
              as int,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$PowerUpsImplCopyWith<$Res>
    implements $PowerUpsCopyWith<$Res> {
  factory _$$PowerUpsImplCopyWith(
          _$PowerUpsImpl value, $Res Function(_$PowerUpsImpl) then) =
      __$$PowerUpsImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call({int streakFreeze, int doubleXP, int hints, int timeFreeze});
}

/// @nodoc
class __$$PowerUpsImplCopyWithImpl<$Res>
    extends _$PowerUpsCopyWithImpl<$Res, _$PowerUpsImpl>
    implements _$$PowerUpsImplCopyWith<$Res> {
  __$$PowerUpsImplCopyWithImpl(
      _$PowerUpsImpl _value, $Res Function(_$PowerUpsImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? streakFreeze = null,
    Object? doubleXP = null,
    Object? hints = null,
    Object? timeFreeze = null,
  }) {
    return _then(_$PowerUpsImpl(
      streakFreeze: null == streakFreeze
          ? _value.streakFreeze
          : streakFreeze // ignore: cast_nullable_to_non_nullable
              as int,
      doubleXP: null == doubleXP
          ? _value.doubleXP
          : doubleXP // ignore: cast_nullable_to_non_nullable
              as int,
      hints: null == hints
          ? _value.hints
          : hints // ignore: cast_nullable_to_non_nullable
              as int,
      timeFreeze: null == timeFreeze
          ? _value.timeFreeze
          : timeFreeze // ignore: cast_nullable_to_non_nullable
              as int,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$PowerUpsImpl implements _PowerUps {
  const _$PowerUpsImpl(
      {this.streakFreeze = 0,
      this.doubleXP = 0,
      this.hints = 0,
      this.timeFreeze = 0});

  factory _$PowerUpsImpl.fromJson(Map<String, dynamic> json) =>
      _$$PowerUpsImplFromJson(json);

  @override
  @JsonKey()
  final int streakFreeze;
  @override
  @JsonKey()
  final int doubleXP;
  @override
  @JsonKey()
  final int hints;
  @override
  @JsonKey()
  final int timeFreeze;

  @override
  String toString() {
    return 'PowerUps(streakFreeze: $streakFreeze, doubleXP: $doubleXP, hints: $hints, timeFreeze: $timeFreeze)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$PowerUpsImpl &&
            (identical(other.streakFreeze, streakFreeze) ||
                other.streakFreeze == streakFreeze) &&
            (identical(other.doubleXP, doubleXP) ||
                other.doubleXP == doubleXP) &&
            (identical(other.hints, hints) || other.hints == hints) &&
            (identical(other.timeFreeze, timeFreeze) ||
                other.timeFreeze == timeFreeze));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode =>
      Object.hash(runtimeType, streakFreeze, doubleXP, hints, timeFreeze);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$PowerUpsImplCopyWith<_$PowerUpsImpl> get copyWith =>
      __$$PowerUpsImplCopyWithImpl<_$PowerUpsImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$PowerUpsImplToJson(
      this,
    );
  }
}

abstract class _PowerUps implements PowerUps {
  const factory _PowerUps(
      {final int streakFreeze,
      final int doubleXP,
      final int hints,
      final int timeFreeze}) = _$PowerUpsImpl;

  factory _PowerUps.fromJson(Map<String, dynamic> json) =
      _$PowerUpsImpl.fromJson;

  @override
  int get streakFreeze;
  @override
  int get doubleXP;
  @override
  int get hints;
  @override
  int get timeFreeze;
  @override
  @JsonKey(ignore: true)
  _$$PowerUpsImplCopyWith<_$PowerUpsImpl> get copyWith =>
      throw _privateConstructorUsedError;
}

LeagueInfo _$LeagueInfoFromJson(Map<String, dynamic> json) {
  return _LeagueInfo.fromJson(json);
}

/// @nodoc
mixin _$LeagueInfo {
  League get league => throw _privateConstructorUsedError;
  int get leagueRank => throw _privateConstructorUsedError;
  int get leagueXP => throw _privateConstructorUsedError;
  DateTime get promotionDate => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $LeagueInfoCopyWith<LeagueInfo> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $LeagueInfoCopyWith<$Res> {
  factory $LeagueInfoCopyWith(
          LeagueInfo value, $Res Function(LeagueInfo) then) =
      _$LeagueInfoCopyWithImpl<$Res, LeagueInfo>;
  @useResult
  $Res call(
      {League league, int leagueRank, int leagueXP, DateTime promotionDate});
}

/// @nodoc
class _$LeagueInfoCopyWithImpl<$Res, $Val extends LeagueInfo>
    implements $LeagueInfoCopyWith<$Res> {
  _$LeagueInfoCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? league = null,
    Object? leagueRank = null,
    Object? leagueXP = null,
    Object? promotionDate = null,
  }) {
    return _then(_value.copyWith(
      league: null == league
          ? _value.league
          : league // ignore: cast_nullable_to_non_nullable
              as League,
      leagueRank: null == leagueRank
          ? _value.leagueRank
          : leagueRank // ignore: cast_nullable_to_non_nullable
              as int,
      leagueXP: null == leagueXP
          ? _value.leagueXP
          : leagueXP // ignore: cast_nullable_to_non_nullable
              as int,
      promotionDate: null == promotionDate
          ? _value.promotionDate
          : promotionDate // ignore: cast_nullable_to_non_nullable
              as DateTime,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$LeagueInfoImplCopyWith<$Res>
    implements $LeagueInfoCopyWith<$Res> {
  factory _$$LeagueInfoImplCopyWith(
          _$LeagueInfoImpl value, $Res Function(_$LeagueInfoImpl) then) =
      __$$LeagueInfoImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {League league, int leagueRank, int leagueXP, DateTime promotionDate});
}

/// @nodoc
class __$$LeagueInfoImplCopyWithImpl<$Res>
    extends _$LeagueInfoCopyWithImpl<$Res, _$LeagueInfoImpl>
    implements _$$LeagueInfoImplCopyWith<$Res> {
  __$$LeagueInfoImplCopyWithImpl(
      _$LeagueInfoImpl _value, $Res Function(_$LeagueInfoImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? league = null,
    Object? leagueRank = null,
    Object? leagueXP = null,
    Object? promotionDate = null,
  }) {
    return _then(_$LeagueInfoImpl(
      league: null == league
          ? _value.league
          : league // ignore: cast_nullable_to_non_nullable
              as League,
      leagueRank: null == leagueRank
          ? _value.leagueRank
          : leagueRank // ignore: cast_nullable_to_non_nullable
              as int,
      leagueXP: null == leagueXP
          ? _value.leagueXP
          : leagueXP // ignore: cast_nullable_to_non_nullable
              as int,
      promotionDate: null == promotionDate
          ? _value.promotionDate
          : promotionDate // ignore: cast_nullable_to_non_nullable
              as DateTime,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$LeagueInfoImpl implements _LeagueInfo {
  const _$LeagueInfoImpl(
      {required this.league,
      required this.leagueRank,
      required this.leagueXP,
      required this.promotionDate});

  factory _$LeagueInfoImpl.fromJson(Map<String, dynamic> json) =>
      _$$LeagueInfoImplFromJson(json);

  @override
  final League league;
  @override
  final int leagueRank;
  @override
  final int leagueXP;
  @override
  final DateTime promotionDate;

  @override
  String toString() {
    return 'LeagueInfo(league: $league, leagueRank: $leagueRank, leagueXP: $leagueXP, promotionDate: $promotionDate)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$LeagueInfoImpl &&
            (identical(other.league, league) || other.league == league) &&
            (identical(other.leagueRank, leagueRank) ||
                other.leagueRank == leagueRank) &&
            (identical(other.leagueXP, leagueXP) ||
                other.leagueXP == leagueXP) &&
            (identical(other.promotionDate, promotionDate) ||
                other.promotionDate == promotionDate));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode =>
      Object.hash(runtimeType, league, leagueRank, leagueXP, promotionDate);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$LeagueInfoImplCopyWith<_$LeagueInfoImpl> get copyWith =>
      __$$LeagueInfoImplCopyWithImpl<_$LeagueInfoImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$LeagueInfoImplToJson(
      this,
    );
  }
}

abstract class _LeagueInfo implements LeagueInfo {
  const factory _LeagueInfo(
      {required final League league,
      required final int leagueRank,
      required final int leagueXP,
      required final DateTime promotionDate}) = _$LeagueInfoImpl;

  factory _LeagueInfo.fromJson(Map<String, dynamic> json) =
      _$LeagueInfoImpl.fromJson;

  @override
  League get league;
  @override
  int get leagueRank;
  @override
  int get leagueXP;
  @override
  DateTime get promotionDate;
  @override
  @JsonKey(ignore: true)
  _$$LeagueInfoImplCopyWith<_$LeagueInfoImpl> get copyWith =>
      throw _privateConstructorUsedError;
}

UserModel _$UserModelFromJson(Map<String, dynamic> json) {
  return _UserModel.fromJson(json);
}

/// @nodoc
mixin _$UserModel {
  String get id => throw _privateConstructorUsedError;
  String get displayName => throw _privateConstructorUsedError;
  String get email => throw _privateConstructorUsedError;
  String? get photoURL => throw _privateConstructorUsedError;
  DateTime get createdAt => throw _privateConstructorUsedError;
  DateTime get lastLogin => throw _privateConstructorUsedError;
  NativeLanguage get nativeLanguage => throw _privateConstructorUsedError;
  int get totalXP => throw _privateConstructorUsedError;
  int get currentStreak => throw _privateConstructorUsedError;
  int get longestStreak => throw _privateConstructorUsedError;
  int get gems => throw _privateConstructorUsedError;
  int get hearts => throw _privateConstructorUsedError;
  DateTime? get lastLessonDate => throw _privateConstructorUsedError;
  Map<String, CourseProgress> get enrolledCourses =>
      throw _privateConstructorUsedError;
  List<AchievementModel> get achievements => throw _privateConstructorUsedError;
  List<String> get friends => throw _privateConstructorUsedError;
  PowerUps get inventory => throw _privateConstructorUsedError;
  LeagueInfo? get leagueInfo => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $UserModelCopyWith<UserModel> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $UserModelCopyWith<$Res> {
  factory $UserModelCopyWith(UserModel value, $Res Function(UserModel) then) =
      _$UserModelCopyWithImpl<$Res, UserModel>;
  @useResult
  $Res call(
      {String id,
      String displayName,
      String email,
      String? photoURL,
      DateTime createdAt,
      DateTime lastLogin,
      NativeLanguage nativeLanguage,
      int totalXP,
      int currentStreak,
      int longestStreak,
      int gems,
      int hearts,
      DateTime? lastLessonDate,
      Map<String, CourseProgress> enrolledCourses,
      List<AchievementModel> achievements,
      List<String> friends,
      PowerUps inventory,
      LeagueInfo? leagueInfo});

  $PowerUpsCopyWith<$Res> get inventory;
  $LeagueInfoCopyWith<$Res>? get leagueInfo;
}

/// @nodoc
class _$UserModelCopyWithImpl<$Res, $Val extends UserModel>
    implements $UserModelCopyWith<$Res> {
  _$UserModelCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? displayName = null,
    Object? email = null,
    Object? photoURL = freezed,
    Object? createdAt = null,
    Object? lastLogin = null,
    Object? nativeLanguage = null,
    Object? totalXP = null,
    Object? currentStreak = null,
    Object? longestStreak = null,
    Object? gems = null,
    Object? hearts = null,
    Object? lastLessonDate = freezed,
    Object? enrolledCourses = null,
    Object? achievements = null,
    Object? friends = null,
    Object? inventory = null,
    Object? leagueInfo = freezed,
  }) {
    return _then(_value.copyWith(
      id: null == id
          ? _value.id
          : id // ignore: cast_nullable_to_non_nullable
              as String,
      displayName: null == displayName
          ? _value.displayName
          : displayName // ignore: cast_nullable_to_non_nullable
              as String,
      email: null == email
          ? _value.email
          : email // ignore: cast_nullable_to_non_nullable
              as String,
      photoURL: freezed == photoURL
          ? _value.photoURL
          : photoURL // ignore: cast_nullable_to_non_nullable
              as String?,
      createdAt: null == createdAt
          ? _value.createdAt
          : createdAt // ignore: cast_nullable_to_non_nullable
              as DateTime,
      lastLogin: null == lastLogin
          ? _value.lastLogin
          : lastLogin // ignore: cast_nullable_to_non_nullable
              as DateTime,
      nativeLanguage: null == nativeLanguage
          ? _value.nativeLanguage
          : nativeLanguage // ignore: cast_nullable_to_non_nullable
              as NativeLanguage,
      totalXP: null == totalXP
          ? _value.totalXP
          : totalXP // ignore: cast_nullable_to_non_nullable
              as int,
      currentStreak: null == currentStreak
          ? _value.currentStreak
          : currentStreak // ignore: cast_nullable_to_non_nullable
              as int,
      longestStreak: null == longestStreak
          ? _value.longestStreak
          : longestStreak // ignore: cast_nullable_to_non_nullable
              as int,
      gems: null == gems
          ? _value.gems
          : gems // ignore: cast_nullable_to_non_nullable
              as int,
      hearts: null == hearts
          ? _value.hearts
          : hearts // ignore: cast_nullable_to_non_nullable
              as int,
      lastLessonDate: freezed == lastLessonDate
          ? _value.lastLessonDate
          : lastLessonDate // ignore: cast_nullable_to_non_nullable
              as DateTime?,
      enrolledCourses: null == enrolledCourses
          ? _value.enrolledCourses
          : enrolledCourses // ignore: cast_nullable_to_non_nullable
              as Map<String, CourseProgress>,
      achievements: null == achievements
          ? _value.achievements
          : achievements // ignore: cast_nullable_to_non_nullable
              as List<AchievementModel>,
      friends: null == friends
          ? _value.friends
          : friends // ignore: cast_nullable_to_non_nullable
              as List<String>,
      inventory: null == inventory
          ? _value.inventory
          : inventory // ignore: cast_nullable_to_non_nullable
              as PowerUps,
      leagueInfo: freezed == leagueInfo
          ? _value.leagueInfo
          : leagueInfo // ignore: cast_nullable_to_non_nullable
              as LeagueInfo?,
    ) as $Val);
  }

  @override
  @pragma('vm:prefer-inline')
  $PowerUpsCopyWith<$Res> get inventory {
    return $PowerUpsCopyWith<$Res>(_value.inventory, (value) {
      return _then(_value.copyWith(inventory: value) as $Val);
    });
  }

  @override
  @pragma('vm:prefer-inline')
  $LeagueInfoCopyWith<$Res>? get leagueInfo {
    if (_value.leagueInfo == null) {
      return null;
    }

    return $LeagueInfoCopyWith<$Res>(_value.leagueInfo!, (value) {
      return _then(_value.copyWith(leagueInfo: value) as $Val);
    });
  }
}

/// @nodoc
abstract class _$$UserModelImplCopyWith<$Res>
    implements $UserModelCopyWith<$Res> {
  factory _$$UserModelImplCopyWith(
          _$UserModelImpl value, $Res Function(_$UserModelImpl) then) =
      __$$UserModelImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {String id,
      String displayName,
      String email,
      String? photoURL,
      DateTime createdAt,
      DateTime lastLogin,
      NativeLanguage nativeLanguage,
      int totalXP,
      int currentStreak,
      int longestStreak,
      int gems,
      int hearts,
      DateTime? lastLessonDate,
      Map<String, CourseProgress> enrolledCourses,
      List<AchievementModel> achievements,
      List<String> friends,
      PowerUps inventory,
      LeagueInfo? leagueInfo});

  @override
  $PowerUpsCopyWith<$Res> get inventory;
  @override
  $LeagueInfoCopyWith<$Res>? get leagueInfo;
}

/// @nodoc
class __$$UserModelImplCopyWithImpl<$Res>
    extends _$UserModelCopyWithImpl<$Res, _$UserModelImpl>
    implements _$$UserModelImplCopyWith<$Res> {
  __$$UserModelImplCopyWithImpl(
      _$UserModelImpl _value, $Res Function(_$UserModelImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? displayName = null,
    Object? email = null,
    Object? photoURL = freezed,
    Object? createdAt = null,
    Object? lastLogin = null,
    Object? nativeLanguage = null,
    Object? totalXP = null,
    Object? currentStreak = null,
    Object? longestStreak = null,
    Object? gems = null,
    Object? hearts = null,
    Object? lastLessonDate = freezed,
    Object? enrolledCourses = null,
    Object? achievements = null,
    Object? friends = null,
    Object? inventory = null,
    Object? leagueInfo = freezed,
  }) {
    return _then(_$UserModelImpl(
      id: null == id
          ? _value.id
          : id // ignore: cast_nullable_to_non_nullable
              as String,
      displayName: null == displayName
          ? _value.displayName
          : displayName // ignore: cast_nullable_to_non_nullable
              as String,
      email: null == email
          ? _value.email
          : email // ignore: cast_nullable_to_non_nullable
              as String,
      photoURL: freezed == photoURL
          ? _value.photoURL
          : photoURL // ignore: cast_nullable_to_non_nullable
              as String?,
      createdAt: null == createdAt
          ? _value.createdAt
          : createdAt // ignore: cast_nullable_to_non_nullable
              as DateTime,
      lastLogin: null == lastLogin
          ? _value.lastLogin
          : lastLogin // ignore: cast_nullable_to_non_nullable
              as DateTime,
      nativeLanguage: null == nativeLanguage
          ? _value.nativeLanguage
          : nativeLanguage // ignore: cast_nullable_to_non_nullable
              as NativeLanguage,
      totalXP: null == totalXP
          ? _value.totalXP
          : totalXP // ignore: cast_nullable_to_non_nullable
              as int,
      currentStreak: null == currentStreak
          ? _value.currentStreak
          : currentStreak // ignore: cast_nullable_to_non_nullable
              as int,
      longestStreak: null == longestStreak
          ? _value.longestStreak
          : longestStreak // ignore: cast_nullable_to_non_nullable
              as int,
      gems: null == gems
          ? _value.gems
          : gems // ignore: cast_nullable_to_non_nullable
              as int,
      hearts: null == hearts
          ? _value.hearts
          : hearts // ignore: cast_nullable_to_non_nullable
              as int,
      lastLessonDate: freezed == lastLessonDate
          ? _value.lastLessonDate
          : lastLessonDate // ignore: cast_nullable_to_non_nullable
              as DateTime?,
      enrolledCourses: null == enrolledCourses
          ? _value._enrolledCourses
          : enrolledCourses // ignore: cast_nullable_to_non_nullable
              as Map<String, CourseProgress>,
      achievements: null == achievements
          ? _value._achievements
          : achievements // ignore: cast_nullable_to_non_nullable
              as List<AchievementModel>,
      friends: null == friends
          ? _value._friends
          : friends // ignore: cast_nullable_to_non_nullable
              as List<String>,
      inventory: null == inventory
          ? _value.inventory
          : inventory // ignore: cast_nullable_to_non_nullable
              as PowerUps,
      leagueInfo: freezed == leagueInfo
          ? _value.leagueInfo
          : leagueInfo // ignore: cast_nullable_to_non_nullable
              as LeagueInfo?,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$UserModelImpl implements _UserModel {
  const _$UserModelImpl(
      {required this.id,
      required this.displayName,
      required this.email,
      this.photoURL,
      required this.createdAt,
      required this.lastLogin,
      required this.nativeLanguage,
      this.totalXP = 0,
      this.currentStreak = 0,
      this.longestStreak = 0,
      this.gems = 0,
      this.hearts = 5,
      this.lastLessonDate,
      final Map<String, CourseProgress> enrolledCourses = const {},
      final List<AchievementModel> achievements = const [],
      final List<String> friends = const [],
      required this.inventory,
      this.leagueInfo})
      : _enrolledCourses = enrolledCourses,
        _achievements = achievements,
        _friends = friends;

  factory _$UserModelImpl.fromJson(Map<String, dynamic> json) =>
      _$$UserModelImplFromJson(json);

  @override
  final String id;
  @override
  final String displayName;
  @override
  final String email;
  @override
  final String? photoURL;
  @override
  final DateTime createdAt;
  @override
  final DateTime lastLogin;
  @override
  final NativeLanguage nativeLanguage;
  @override
  @JsonKey()
  final int totalXP;
  @override
  @JsonKey()
  final int currentStreak;
  @override
  @JsonKey()
  final int longestStreak;
  @override
  @JsonKey()
  final int gems;
  @override
  @JsonKey()
  final int hearts;
  @override
  final DateTime? lastLessonDate;
  final Map<String, CourseProgress> _enrolledCourses;
  @override
  @JsonKey()
  Map<String, CourseProgress> get enrolledCourses {
    if (_enrolledCourses is EqualUnmodifiableMapView) return _enrolledCourses;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableMapView(_enrolledCourses);
  }

  final List<AchievementModel> _achievements;
  @override
  @JsonKey()
  List<AchievementModel> get achievements {
    if (_achievements is EqualUnmodifiableListView) return _achievements;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_achievements);
  }

  final List<String> _friends;
  @override
  @JsonKey()
  List<String> get friends {
    if (_friends is EqualUnmodifiableListView) return _friends;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_friends);
  }

  @override
  final PowerUps inventory;
  @override
  final LeagueInfo? leagueInfo;

  @override
  String toString() {
    return 'UserModel(id: $id, displayName: $displayName, email: $email, photoURL: $photoURL, createdAt: $createdAt, lastLogin: $lastLogin, nativeLanguage: $nativeLanguage, totalXP: $totalXP, currentStreak: $currentStreak, longestStreak: $longestStreak, gems: $gems, hearts: $hearts, lastLessonDate: $lastLessonDate, enrolledCourses: $enrolledCourses, achievements: $achievements, friends: $friends, inventory: $inventory, leagueInfo: $leagueInfo)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$UserModelImpl &&
            (identical(other.id, id) || other.id == id) &&
            (identical(other.displayName, displayName) ||
                other.displayName == displayName) &&
            (identical(other.email, email) || other.email == email) &&
            (identical(other.photoURL, photoURL) ||
                other.photoURL == photoURL) &&
            (identical(other.createdAt, createdAt) ||
                other.createdAt == createdAt) &&
            (identical(other.lastLogin, lastLogin) ||
                other.lastLogin == lastLogin) &&
            (identical(other.nativeLanguage, nativeLanguage) ||
                other.nativeLanguage == nativeLanguage) &&
            (identical(other.totalXP, totalXP) || other.totalXP == totalXP) &&
            (identical(other.currentStreak, currentStreak) ||
                other.currentStreak == currentStreak) &&
            (identical(other.longestStreak, longestStreak) ||
                other.longestStreak == longestStreak) &&
            (identical(other.gems, gems) || other.gems == gems) &&
            (identical(other.hearts, hearts) || other.hearts == hearts) &&
            (identical(other.lastLessonDate, lastLessonDate) ||
                other.lastLessonDate == lastLessonDate) &&
            const DeepCollectionEquality()
                .equals(other._enrolledCourses, _enrolledCourses) &&
            const DeepCollectionEquality()
                .equals(other._achievements, _achievements) &&
            const DeepCollectionEquality().equals(other._friends, _friends) &&
            (identical(other.inventory, inventory) ||
                other.inventory == inventory) &&
            (identical(other.leagueInfo, leagueInfo) ||
                other.leagueInfo == leagueInfo));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(
      runtimeType,
      id,
      displayName,
      email,
      photoURL,
      createdAt,
      lastLogin,
      nativeLanguage,
      totalXP,
      currentStreak,
      longestStreak,
      gems,
      hearts,
      lastLessonDate,
      const DeepCollectionEquality().hash(_enrolledCourses),
      const DeepCollectionEquality().hash(_achievements),
      const DeepCollectionEquality().hash(_friends),
      inventory,
      leagueInfo);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$UserModelImplCopyWith<_$UserModelImpl> get copyWith =>
      __$$UserModelImplCopyWithImpl<_$UserModelImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$UserModelImplToJson(
      this,
    );
  }
}

abstract class _UserModel implements UserModel {
  const factory _UserModel(
      {required final String id,
      required final String displayName,
      required final String email,
      final String? photoURL,
      required final DateTime createdAt,
      required final DateTime lastLogin,
      required final NativeLanguage nativeLanguage,
      final int totalXP,
      final int currentStreak,
      final int longestStreak,
      final int gems,
      final int hearts,
      final DateTime? lastLessonDate,
      final Map<String, CourseProgress> enrolledCourses,
      final List<AchievementModel> achievements,
      final List<String> friends,
      required final PowerUps inventory,
      final LeagueInfo? leagueInfo}) = _$UserModelImpl;

  factory _UserModel.fromJson(Map<String, dynamic> json) =
      _$UserModelImpl.fromJson;

  @override
  String get id;
  @override
  String get displayName;
  @override
  String get email;
  @override
  String? get photoURL;
  @override
  DateTime get createdAt;
  @override
  DateTime get lastLogin;
  @override
  NativeLanguage get nativeLanguage;
  @override
  int get totalXP;
  @override
  int get currentStreak;
  @override
  int get longestStreak;
  @override
  int get gems;
  @override
  int get hearts;
  @override
  DateTime? get lastLessonDate;
  @override
  Map<String, CourseProgress> get enrolledCourses;
  @override
  List<AchievementModel> get achievements;
  @override
  List<String> get friends;
  @override
  PowerUps get inventory;
  @override
  LeagueInfo? get leagueInfo;
  @override
  @JsonKey(ignore: true)
  _$$UserModelImplCopyWith<_$UserModelImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
