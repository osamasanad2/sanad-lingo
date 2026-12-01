import 'package:freezed_annotation/freezed_annotation.dart';

import 'checkpoint_model.dart';
import 'lesson_model.dart';

part 'unit_model.freezed.dart';
part 'unit_model.g.dart';

@freezed
class UnitModel with _$UnitModel {
  const factory UnitModel({
    required String id,
    required String name,
    required String description,
    required List<LessonModel> lessons,
    required CheckpointModel checkpoint,
    String? nameAr,
    String? descriptionAr,
    @Default(0) int requiredCrowns,
  }) = _UnitModel;

  factory UnitModel.fromJson(Map<String, dynamic> json) =>
      _$UnitModelFromJson(json);
}
