import 'package:freezed_annotation/freezed_annotation.dart';

import 'enums.dart';

part 'shop_item_model.freezed.dart';
part 'shop_item_model.g.dart';

@freezed
class ShopItemModel with _$ShopItemModel {
  const factory ShopItemModel({
    required String id,
    required String name,
    required String description,
    required PowerUpType type,
    required int price,
    required String icon,
    required String effect,
  }) = _ShopItemModel;

  factory ShopItemModel.fromJson(Map<String, dynamic> json) =>
      _$ShopItemModelFromJson(json);
}
