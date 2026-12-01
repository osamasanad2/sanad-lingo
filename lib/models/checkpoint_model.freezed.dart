// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'checkpoint_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
    'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models');

CheckpointModel _$CheckpointModelFromJson(Map<String, dynamic> json) {
  return _CheckpointModel.fromJson(json);
}

/// @nodoc
mixin _$CheckpointModel {
  String get id => throw _privateConstructorUsedError;
  String get name => throw _privateConstructorUsedError;
  List<QuestionModel> get questions => throw _privateConstructorUsedError;
  int get xpReward => throw _privateConstructorUsedError;
  bool get isCompleted => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $CheckpointModelCopyWith<CheckpointModel> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $CheckpointModelCopyWith<$Res> {
  factory $CheckpointModelCopyWith(
          CheckpointModel value, $Res Function(CheckpointModel) then) =
      _$CheckpointModelCopyWithImpl<$Res, CheckpointModel>;
  @useResult
  $Res call(
      {String id,
      String name,
      List<QuestionModel> questions,
      int xpReward,
      bool isCompleted});
}

/// @nodoc
class _$CheckpointModelCopyWithImpl<$Res, $Val extends CheckpointModel>
    implements $CheckpointModelCopyWith<$Res> {
  _$CheckpointModelCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? questions = null,
    Object? xpReward = null,
    Object? isCompleted = null,
  }) {
    return _then(_value.copyWith(
      id: null == id
          ? _value.id
          : id // ignore: cast_nullable_to_non_nullable
              as String,
      name: null == name
          ? _value.name
          : name // ignore: cast_nullable_to_non_nullable
              as String,
      questions: null == questions
          ? _value.questions
          : questions // ignore: cast_nullable_to_non_nullable
              as List<QuestionModel>,
      xpReward: null == xpReward
          ? _value.xpReward
          : xpReward // ignore: cast_nullable_to_non_nullable
              as int,
      isCompleted: null == isCompleted
          ? _value.isCompleted
          : isCompleted // ignore: cast_nullable_to_non_nullable
              as bool,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$CheckpointModelImplCopyWith<$Res>
    implements $CheckpointModelCopyWith<$Res> {
  factory _$$CheckpointModelImplCopyWith(_$CheckpointModelImpl value,
          $Res Function(_$CheckpointModelImpl) then) =
      __$$CheckpointModelImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {String id,
      String name,
      List<QuestionModel> questions,
      int xpReward,
      bool isCompleted});
}

/// @nodoc
class __$$CheckpointModelImplCopyWithImpl<$Res>
    extends _$CheckpointModelCopyWithImpl<$Res, _$CheckpointModelImpl>
    implements _$$CheckpointModelImplCopyWith<$Res> {
  __$$CheckpointModelImplCopyWithImpl(
      _$CheckpointModelImpl _value, $Res Function(_$CheckpointModelImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? questions = null,
    Object? xpReward = null,
    Object? isCompleted = null,
  }) {
    return _then(_$CheckpointModelImpl(
      id: null == id
          ? _value.id
          : id // ignore: cast_nullable_to_non_nullable
              as String,
      name: null == name
          ? _value.name
          : name // ignore: cast_nullable_to_non_nullable
              as String,
      questions: null == questions
          ? _value._questions
          : questions // ignore: cast_nullable_to_non_nullable
              as List<QuestionModel>,
      xpReward: null == xpReward
          ? _value.xpReward
          : xpReward // ignore: cast_nullable_to_non_nullable
              as int,
      isCompleted: null == isCompleted
          ? _value.isCompleted
          : isCompleted // ignore: cast_nullable_to_non_nullable
              as bool,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$CheckpointModelImpl implements _CheckpointModel {
  const _$CheckpointModelImpl(
      {required this.id,
      required this.name,
      required final List<QuestionModel> questions,
      required this.xpReward,
      this.isCompleted = false})
      : _questions = questions;

  factory _$CheckpointModelImpl.fromJson(Map<String, dynamic> json) =>
      _$$CheckpointModelImplFromJson(json);

  @override
  final String id;
  @override
  final String name;
  final List<QuestionModel> _questions;
  @override
  List<QuestionModel> get questions {
    if (_questions is EqualUnmodifiableListView) return _questions;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_questions);
  }

  @override
  final int xpReward;
  @override
  @JsonKey()
  final bool isCompleted;

  @override
  String toString() {
    return 'CheckpointModel(id: $id, name: $name, questions: $questions, xpReward: $xpReward, isCompleted: $isCompleted)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$CheckpointModelImpl &&
            (identical(other.id, id) || other.id == id) &&
            (identical(other.name, name) || other.name == name) &&
            const DeepCollectionEquality()
                .equals(other._questions, _questions) &&
            (identical(other.xpReward, xpReward) ||
                other.xpReward == xpReward) &&
            (identical(other.isCompleted, isCompleted) ||
                other.isCompleted == isCompleted));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(runtimeType, id, name,
      const DeepCollectionEquality().hash(_questions), xpReward, isCompleted);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$CheckpointModelImplCopyWith<_$CheckpointModelImpl> get copyWith =>
      __$$CheckpointModelImplCopyWithImpl<_$CheckpointModelImpl>(
          this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$CheckpointModelImplToJson(
      this,
    );
  }
}

abstract class _CheckpointModel implements CheckpointModel {
  const factory _CheckpointModel(
      {required final String id,
      required final String name,
      required final List<QuestionModel> questions,
      required final int xpReward,
      final bool isCompleted}) = _$CheckpointModelImpl;

  factory _CheckpointModel.fromJson(Map<String, dynamic> json) =
      _$CheckpointModelImpl.fromJson;

  @override
  String get id;
  @override
  String get name;
  @override
  List<QuestionModel> get questions;
  @override
  int get xpReward;
  @override
  bool get isCompleted;
  @override
  @JsonKey(ignore: true)
  _$$CheckpointModelImplCopyWith<_$CheckpointModelImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
