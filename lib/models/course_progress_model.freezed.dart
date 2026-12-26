// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'course_progress_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
    'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models');

CourseProgress _$CourseProgressFromJson(Map<String, dynamic> json) {
  return _CourseProgress.fromJson(json);
}

/// @nodoc
mixin _$CourseProgress {
  double get progress => throw _privateConstructorUsedError;
  List<String> get unlockedUnits => throw _privateConstructorUsedError;
  List<String> get completedLessons => throw _privateConstructorUsedError;
  int get crowns => throw _privateConstructorUsedError;
  Map<String, int> get crownsByLesson => throw _privateConstructorUsedError;

  /// Best session accuracy (0.0-1.0) per lesson id; drives unit
  /// mastery gating. Empty for progress recorded before Phase 5,
  /// where crowns are the fallback proxy (see UnitMastery).
  Map<String, double> get bestAccuracyByLesson =>
      throw _privateConstructorUsedError;

  /// Unit ids whose checkpoint quiz was passed (>= 2 of 3).
  List<String> get checkpointPassedUnits => throw _privateConstructorUsedError;

  /// Best final-exam score (0.0-1.0) for this track, if attempted.
  double? get finalExamBestScore => throw _privateConstructorUsedError;

  /// When the final exam was first passed, if ever.
  DateTime? get finalExamPassedAt => throw _privateConstructorUsedError;
  DateTime get startedAt => throw _privateConstructorUsedError;
  DateTime get lastAccessed => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $CourseProgressCopyWith<CourseProgress> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $CourseProgressCopyWith<$Res> {
  factory $CourseProgressCopyWith(
          CourseProgress value, $Res Function(CourseProgress) then) =
      _$CourseProgressCopyWithImpl<$Res, CourseProgress>;
  @useResult
  $Res call(
      {double progress,
      List<String> unlockedUnits,
      List<String> completedLessons,
      int crowns,
      Map<String, int> crownsByLesson,
      Map<String, double> bestAccuracyByLesson,
      List<String> checkpointPassedUnits,
      double? finalExamBestScore,
      DateTime? finalExamPassedAt,
      DateTime startedAt,
      DateTime lastAccessed});
}

/// @nodoc
class _$CourseProgressCopyWithImpl<$Res, $Val extends CourseProgress>
    implements $CourseProgressCopyWith<$Res> {
  _$CourseProgressCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? progress = null,
    Object? unlockedUnits = null,
    Object? completedLessons = null,
    Object? crowns = null,
    Object? crownsByLesson = null,
    Object? bestAccuracyByLesson = null,
    Object? checkpointPassedUnits = null,
    Object? finalExamBestScore = freezed,
    Object? finalExamPassedAt = freezed,
    Object? startedAt = null,
    Object? lastAccessed = null,
  }) {
    return _then(_value.copyWith(
      progress: null == progress
          ? _value.progress
          : progress // ignore: cast_nullable_to_non_nullable
              as double,
      unlockedUnits: null == unlockedUnits
          ? _value.unlockedUnits
          : unlockedUnits // ignore: cast_nullable_to_non_nullable
              as List<String>,
      completedLessons: null == completedLessons
          ? _value.completedLessons
          : completedLessons // ignore: cast_nullable_to_non_nullable
              as List<String>,
      crowns: null == crowns
          ? _value.crowns
          : crowns // ignore: cast_nullable_to_non_nullable
              as int,
      crownsByLesson: null == crownsByLesson
          ? _value.crownsByLesson
          : crownsByLesson // ignore: cast_nullable_to_non_nullable
              as Map<String, int>,
      bestAccuracyByLesson: null == bestAccuracyByLesson
          ? _value.bestAccuracyByLesson
          : bestAccuracyByLesson // ignore: cast_nullable_to_non_nullable
              as Map<String, double>,
      checkpointPassedUnits: null == checkpointPassedUnits
          ? _value.checkpointPassedUnits
          : checkpointPassedUnits // ignore: cast_nullable_to_non_nullable
              as List<String>,
      finalExamBestScore: freezed == finalExamBestScore
          ? _value.finalExamBestScore
          : finalExamBestScore // ignore: cast_nullable_to_non_nullable
              as double?,
      finalExamPassedAt: freezed == finalExamPassedAt
          ? _value.finalExamPassedAt
          : finalExamPassedAt // ignore: cast_nullable_to_non_nullable
              as DateTime?,
      startedAt: null == startedAt
          ? _value.startedAt
          : startedAt // ignore: cast_nullable_to_non_nullable
              as DateTime,
      lastAccessed: null == lastAccessed
          ? _value.lastAccessed
          : lastAccessed // ignore: cast_nullable_to_non_nullable
              as DateTime,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$CourseProgressImplCopyWith<$Res>
    implements $CourseProgressCopyWith<$Res> {
  factory _$$CourseProgressImplCopyWith(_$CourseProgressImpl value,
          $Res Function(_$CourseProgressImpl) then) =
      __$$CourseProgressImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {double progress,
      List<String> unlockedUnits,
      List<String> completedLessons,
      int crowns,
      Map<String, int> crownsByLesson,
      Map<String, double> bestAccuracyByLesson,
      List<String> checkpointPassedUnits,
      double? finalExamBestScore,
      DateTime? finalExamPassedAt,
      DateTime startedAt,
      DateTime lastAccessed});
}

/// @nodoc
class __$$CourseProgressImplCopyWithImpl<$Res>
    extends _$CourseProgressCopyWithImpl<$Res, _$CourseProgressImpl>
    implements _$$CourseProgressImplCopyWith<$Res> {
  __$$CourseProgressImplCopyWithImpl(
      _$CourseProgressImpl _value, $Res Function(_$CourseProgressImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? progress = null,
    Object? unlockedUnits = null,
    Object? completedLessons = null,
    Object? crowns = null,
    Object? crownsByLesson = null,
    Object? bestAccuracyByLesson = null,
    Object? checkpointPassedUnits = null,
    Object? finalExamBestScore = freezed,
    Object? finalExamPassedAt = freezed,
    Object? startedAt = null,
    Object? lastAccessed = null,
  }) {
    return _then(_$CourseProgressImpl(
      progress: null == progress
          ? _value.progress
          : progress // ignore: cast_nullable_to_non_nullable
              as double,
      unlockedUnits: null == unlockedUnits
          ? _value._unlockedUnits
          : unlockedUnits // ignore: cast_nullable_to_non_nullable
              as List<String>,
      completedLessons: null == completedLessons
          ? _value._completedLessons
          : completedLessons // ignore: cast_nullable_to_non_nullable
              as List<String>,
      crowns: null == crowns
          ? _value.crowns
          : crowns // ignore: cast_nullable_to_non_nullable
              as int,
      crownsByLesson: null == crownsByLesson
          ? _value._crownsByLesson
          : crownsByLesson // ignore: cast_nullable_to_non_nullable
              as Map<String, int>,
      bestAccuracyByLesson: null == bestAccuracyByLesson
          ? _value._bestAccuracyByLesson
          : bestAccuracyByLesson // ignore: cast_nullable_to_non_nullable
              as Map<String, double>,
      checkpointPassedUnits: null == checkpointPassedUnits
          ? _value._checkpointPassedUnits
          : checkpointPassedUnits // ignore: cast_nullable_to_non_nullable
              as List<String>,
      finalExamBestScore: freezed == finalExamBestScore
          ? _value.finalExamBestScore
          : finalExamBestScore // ignore: cast_nullable_to_non_nullable
              as double?,
      finalExamPassedAt: freezed == finalExamPassedAt
          ? _value.finalExamPassedAt
          : finalExamPassedAt // ignore: cast_nullable_to_non_nullable
              as DateTime?,
      startedAt: null == startedAt
          ? _value.startedAt
          : startedAt // ignore: cast_nullable_to_non_nullable
              as DateTime,
      lastAccessed: null == lastAccessed
          ? _value.lastAccessed
          : lastAccessed // ignore: cast_nullable_to_non_nullable
              as DateTime,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$CourseProgressImpl implements _CourseProgress {
  const _$CourseProgressImpl(
      {required this.progress,
      required final List<String> unlockedUnits,
      required final List<String> completedLessons,
      this.crowns = 0,
      final Map<String, int> crownsByLesson = const {},
      final Map<String, double> bestAccuracyByLesson = const {},
      final List<String> checkpointPassedUnits = const [],
      this.finalExamBestScore,
      this.finalExamPassedAt,
      required this.startedAt,
      required this.lastAccessed})
      : _unlockedUnits = unlockedUnits,
        _completedLessons = completedLessons,
        _crownsByLesson = crownsByLesson,
        _bestAccuracyByLesson = bestAccuracyByLesson,
        _checkpointPassedUnits = checkpointPassedUnits;

  factory _$CourseProgressImpl.fromJson(Map<String, dynamic> json) =>
      _$$CourseProgressImplFromJson(json);

  @override
  final double progress;
  final List<String> _unlockedUnits;
  @override
  List<String> get unlockedUnits {
    if (_unlockedUnits is EqualUnmodifiableListView) return _unlockedUnits;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_unlockedUnits);
  }

  final List<String> _completedLessons;
  @override
  List<String> get completedLessons {
    if (_completedLessons is EqualUnmodifiableListView)
      return _completedLessons;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_completedLessons);
  }

  @override
  @JsonKey()
  final int crowns;
  final Map<String, int> _crownsByLesson;
  @override
  @JsonKey()
  Map<String, int> get crownsByLesson {
    if (_crownsByLesson is EqualUnmodifiableMapView) return _crownsByLesson;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableMapView(_crownsByLesson);
  }

  /// Best session accuracy (0.0-1.0) per lesson id; drives unit
  /// mastery gating. Empty for progress recorded before Phase 5,
  /// where crowns are the fallback proxy (see UnitMastery).
  final Map<String, double> _bestAccuracyByLesson;

  /// Best session accuracy (0.0-1.0) per lesson id; drives unit
  /// mastery gating. Empty for progress recorded before Phase 5,
  /// where crowns are the fallback proxy (see UnitMastery).
  @override
  @JsonKey()
  Map<String, double> get bestAccuracyByLesson {
    if (_bestAccuracyByLesson is EqualUnmodifiableMapView)
      return _bestAccuracyByLesson;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableMapView(_bestAccuracyByLesson);
  }

  /// Unit ids whose checkpoint quiz was passed (>= 2 of 3).
  final List<String> _checkpointPassedUnits;

  /// Unit ids whose checkpoint quiz was passed (>= 2 of 3).
  @override
  @JsonKey()
  List<String> get checkpointPassedUnits {
    if (_checkpointPassedUnits is EqualUnmodifiableListView)
      return _checkpointPassedUnits;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_checkpointPassedUnits);
  }

  /// Best final-exam score (0.0-1.0) for this track, if attempted.
  @override
  final double? finalExamBestScore;

  /// When the final exam was first passed, if ever.
  @override
  final DateTime? finalExamPassedAt;
  @override
  final DateTime startedAt;
  @override
  final DateTime lastAccessed;

  @override
  String toString() {
    return 'CourseProgress(progress: $progress, unlockedUnits: $unlockedUnits, completedLessons: $completedLessons, crowns: $crowns, crownsByLesson: $crownsByLesson, bestAccuracyByLesson: $bestAccuracyByLesson, checkpointPassedUnits: $checkpointPassedUnits, finalExamBestScore: $finalExamBestScore, finalExamPassedAt: $finalExamPassedAt, startedAt: $startedAt, lastAccessed: $lastAccessed)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$CourseProgressImpl &&
            (identical(other.progress, progress) ||
                other.progress == progress) &&
            const DeepCollectionEquality()
                .equals(other._unlockedUnits, _unlockedUnits) &&
            const DeepCollectionEquality()
                .equals(other._completedLessons, _completedLessons) &&
            (identical(other.crowns, crowns) || other.crowns == crowns) &&
            const DeepCollectionEquality()
                .equals(other._crownsByLesson, _crownsByLesson) &&
            const DeepCollectionEquality()
                .equals(other._bestAccuracyByLesson, _bestAccuracyByLesson) &&
            const DeepCollectionEquality()
                .equals(other._checkpointPassedUnits, _checkpointPassedUnits) &&
            (identical(other.finalExamBestScore, finalExamBestScore) ||
                other.finalExamBestScore == finalExamBestScore) &&
            (identical(other.finalExamPassedAt, finalExamPassedAt) ||
                other.finalExamPassedAt == finalExamPassedAt) &&
            (identical(other.startedAt, startedAt) ||
                other.startedAt == startedAt) &&
            (identical(other.lastAccessed, lastAccessed) ||
                other.lastAccessed == lastAccessed));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(
      runtimeType,
      progress,
      const DeepCollectionEquality().hash(_unlockedUnits),
      const DeepCollectionEquality().hash(_completedLessons),
      crowns,
      const DeepCollectionEquality().hash(_crownsByLesson),
      const DeepCollectionEquality().hash(_bestAccuracyByLesson),
      const DeepCollectionEquality().hash(_checkpointPassedUnits),
      finalExamBestScore,
      finalExamPassedAt,
      startedAt,
      lastAccessed);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$CourseProgressImplCopyWith<_$CourseProgressImpl> get copyWith =>
      __$$CourseProgressImplCopyWithImpl<_$CourseProgressImpl>(
          this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$CourseProgressImplToJson(
      this,
    );
  }
}

abstract class _CourseProgress implements CourseProgress {
  const factory _CourseProgress(
      {required final double progress,
      required final List<String> unlockedUnits,
      required final List<String> completedLessons,
      final int crowns,
      final Map<String, int> crownsByLesson,
      final Map<String, double> bestAccuracyByLesson,
      final List<String> checkpointPassedUnits,
      final double? finalExamBestScore,
      final DateTime? finalExamPassedAt,
      required final DateTime startedAt,
      required final DateTime lastAccessed}) = _$CourseProgressImpl;

  factory _CourseProgress.fromJson(Map<String, dynamic> json) =
      _$CourseProgressImpl.fromJson;

  @override
  double get progress;
  @override
  List<String> get unlockedUnits;
  @override
  List<String> get completedLessons;
  @override
  int get crowns;
  @override
  Map<String, int> get crownsByLesson;
  @override

  /// Best session accuracy (0.0-1.0) per lesson id; drives unit
  /// mastery gating. Empty for progress recorded before Phase 5,
  /// where crowns are the fallback proxy (see UnitMastery).
  Map<String, double> get bestAccuracyByLesson;
  @override

  /// Unit ids whose checkpoint quiz was passed (>= 2 of 3).
  List<String> get checkpointPassedUnits;
  @override

  /// Best final-exam score (0.0-1.0) for this track, if attempted.
  double? get finalExamBestScore;
  @override

  /// When the final exam was first passed, if ever.
  DateTime? get finalExamPassedAt;
  @override
  DateTime get startedAt;
  @override
  DateTime get lastAccessed;
  @override
  @JsonKey(ignore: true)
  _$$CourseProgressImplCopyWith<_$CourseProgressImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
