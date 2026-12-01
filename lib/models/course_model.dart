import 'package:freezed_annotation/freezed_annotation.dart';

import 'enums.dart';
import 'unit_model.dart';

part 'course_model.freezed.dart';
part 'course_model.g.dart';

@freezed
class CourseModel with _$CourseModel {
  const factory CourseModel({
    required String id,
    required String name,
    required String description,
    required String icon,
    required String color,
    required Category category,
    required Difficulty difficulty,
    required int totalLessons,
    required int totalXP,
    required List<UnitModel> units,
    required List<String> skills,
  }) = _CourseModel;

  factory CourseModel.fromJson(Map<String, dynamic> json) =>
      _$CourseModelFromJson(json);
}
