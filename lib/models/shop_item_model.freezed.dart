// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'shop_item_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
    'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models');

ShopItemModel _$ShopItemModelFromJson(Map<String, dynamic> json) {
  return _ShopItemModel.fromJson(json);
}

/// @nodoc
mixin _$ShopItemModel {
  String get id => throw _privateConstructorUsedError;
  String get name => throw _privateConstructorUsedError;
  String get description => throw _privateConstructorUsedError;
  PowerUpType get type => throw _privateConstructorUsedError;
  int get price => throw _privateConstructorUsedError;
  String get icon => throw _privateConstructorUsedError;
  String get effect => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $ShopItemModelCopyWith<ShopItemModel> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $ShopItemModelCopyWith<$Res> {
  factory $ShopItemModelCopyWith(
          ShopItemModel value, $Res Function(ShopItemModel) then) =
      _$ShopItemModelCopyWithImpl<$Res, ShopItemModel>;
  @useResult
  $Res call(
      {String id,
      String name,
      String description,
      PowerUpType type,
      int price,
      String icon,
      String effect});
}

/// @nodoc
class _$ShopItemModelCopyWithImpl<$Res, $Val extends ShopItemModel>
    implements $ShopItemModelCopyWith<$Res> {
  _$ShopItemModelCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? description = null,
    Object? type = null,
    Object? price = null,
    Object? icon = null,
    Object? effect = null,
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
      description: null == description
          ? _value.description
          : description // ignore: cast_nullable_to_non_nullable
              as String,
      type: null == type
          ? _value.type
          : type // ignore: cast_nullable_to_non_nullable
              as PowerUpType,
      price: null == price
          ? _value.price
          : price // ignore: cast_nullable_to_non_nullable
              as int,
      icon: null == icon
          ? _value.icon
          : icon // ignore: cast_nullable_to_non_nullable
              as String,
      effect: null == effect
          ? _value.effect
          : effect // ignore: cast_nullable_to_non_nullable
              as String,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$ShopItemModelImplCopyWith<$Res>
    implements $ShopItemModelCopyWith<$Res> {
  factory _$$ShopItemModelImplCopyWith(
          _$ShopItemModelImpl value, $Res Function(_$ShopItemModelImpl) then) =
      __$$ShopItemModelImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {String id,
      String name,
      String description,
      PowerUpType type,
      int price,
      String icon,
      String effect});
}

/// @nodoc
class __$$ShopItemModelImplCopyWithImpl<$Res>
    extends _$ShopItemModelCopyWithImpl<$Res, _$ShopItemModelImpl>
    implements _$$ShopItemModelImplCopyWith<$Res> {
  __$$ShopItemModelImplCopyWithImpl(
      _$ShopItemModelImpl _value, $Res Function(_$ShopItemModelImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? description = null,
    Object? type = null,
    Object? price = null,
    Object? icon = null,
    Object? effect = null,
  }) {
    return _then(_$ShopItemModelImpl(
      id: null == id
          ? _value.id
          : id // ignore: cast_nullable_to_non_nullable
              as String,
      name: null == name
          ? _value.name
          : name // ignore: cast_nullable_to_non_nullable
              as String,
      description: null == description
          ? _value.description
          : description // ignore: cast_nullable_to_non_nullable
              as String,
      type: null == type
          ? _value.type
          : type // ignore: cast_nullable_to_non_nullable
              as PowerUpType,
      price: null == price
          ? _value.price
          : price // ignore: cast_nullable_to_non_nullable
              as int,
      icon: null == icon
          ? _value.icon
          : icon // ignore: cast_nullable_to_non_nullable
              as String,
      effect: null == effect
          ? _value.effect
          : effect // ignore: cast_nullable_to_non_nullable
              as String,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$ShopItemModelImpl implements _ShopItemModel {
  const _$ShopItemModelImpl(
      {required this.id,
      required this.name,
      required this.description,
      required this.type,
      required this.price,
      required this.icon,
      required this.effect});

  factory _$ShopItemModelImpl.fromJson(Map<String, dynamic> json) =>
      _$$ShopItemModelImplFromJson(json);

  @override
  final String id;
  @override
  final String name;
  @override
  final String description;
  @override
  final PowerUpType type;
  @override
  final int price;
  @override
  final String icon;
  @override
  final String effect;

  @override
  String toString() {
    return 'ShopItemModel(id: $id, name: $name, description: $description, type: $type, price: $price, icon: $icon, effect: $effect)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$ShopItemModelImpl &&
            (identical(other.id, id) || other.id == id) &&
            (identical(other.name, name) || other.name == name) &&
            (identical(other.description, description) ||
                other.description == description) &&
            (identical(other.type, type) || other.type == type) &&
            (identical(other.price, price) || other.price == price) &&
            (identical(other.icon, icon) || other.icon == icon) &&
            (identical(other.effect, effect) || other.effect == effect));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(
      runtimeType, id, name, description, type, price, icon, effect);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$ShopItemModelImplCopyWith<_$ShopItemModelImpl> get copyWith =>
      __$$ShopItemModelImplCopyWithImpl<_$ShopItemModelImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$ShopItemModelImplToJson(
      this,
    );
  }
}

abstract class _ShopItemModel implements ShopItemModel {
  const factory _ShopItemModel(
      {required final String id,
      required final String name,
      required final String description,
      required final PowerUpType type,
      required final int price,
      required final String icon,
      required final String effect}) = _$ShopItemModelImpl;

  factory _ShopItemModel.fromJson(Map<String, dynamic> json) =
      _$ShopItemModelImpl.fromJson;

  @override
  String get id;
  @override
  String get name;
  @override
  String get description;
  @override
  PowerUpType get type;
  @override
  int get price;
  @override
  String get icon;
  @override
  String get effect;
  @override
  @JsonKey(ignore: true)
  _$$ShopItemModelImplCopyWith<_$ShopItemModelImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
