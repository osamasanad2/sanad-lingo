// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'shop_item_model.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$ShopItemModelImpl _$$ShopItemModelImplFromJson(Map<String, dynamic> json) =>
    _$ShopItemModelImpl(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
      type: $enumDecode(_$PowerUpTypeEnumMap, json['type']),
      price: (json['price'] as num).toInt(),
      icon: json['icon'] as String,
      effect: json['effect'] as String,
    );

Map<String, dynamic> _$$ShopItemModelImplToJson(_$ShopItemModelImpl instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'description': instance.description,
      'type': _$PowerUpTypeEnumMap[instance.type]!,
      'price': instance.price,
      'icon': instance.icon,
      'effect': instance.effect,
    };

const _$PowerUpTypeEnumMap = {
  PowerUpType.streakFreeze: 'streakFreeze',
  PowerUpType.doubleXP: 'doubleXP',
  PowerUpType.hint: 'hint',
  PowerUpType.timeFreeze: 'timeFreeze',
  PowerUpType.healAll: 'healAll',
};
