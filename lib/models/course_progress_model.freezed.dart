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
      required this.startedAt,
      required this.lastAccessed})
      : _unlockedUnits = unlockedUnits,
        _completedLessons = completedLessons,
        _crownsByLesson = crownsByLesson;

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

  @override
  final DateTime startedAt;
  @override
  final DateTime lastAccessed;

  @override
  String toString() {
    return 'CourseProgress(progress: $progress, unlockedUnits: $unlockedUnits, completedLessons: $completedLessons, crowns: $crowns, crownsByLesson: $crownsByLesson, startedAt: $startedAt, lastAccessed: $lastAccessed)';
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
  DateTime get startedAt;
  @override
  DateTime get lastAccessed;
  @override
  @JsonKey(ignore: true)
  _$$CourseProgressImplCopyWith<_$CourseProgressImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
