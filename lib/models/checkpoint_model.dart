import 'package:freezed_annotation/freezed_annotation.dart';

import 'question_model.dart';

part 'checkpoint_model.freezed.dart';
part 'checkpoint_model.g.dart';

@freezed
class CheckpointModel with _$CheckpointModel {
  const factory CheckpointModel({
    required String id,
    required String name,
    required List<QuestionModel> questions,
    required int xpReward,
    @Default(false) bool isCompleted,
  }) = _CheckpointModel;

  factory CheckpointModel.fromJson(Map<String, dynamic> json) =>
      _$CheckpointModelFromJson(json);
}
