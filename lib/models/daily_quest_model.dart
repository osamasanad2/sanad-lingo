import 'package:equatable/equatable.dart';

/// Immutable representation of a daily quest in SanadLingo.
class DailyQuest extends Equatable {
  final String id;
  final String title;
  final String description;
  final int targetCount;
  final int currentCount;
  final int rewardGems;
  final bool isClaimed;

  const DailyQuest({
    required this.id,
    required this.title,
    required this.description,
    required this.targetCount,
    this.currentCount = 0,
    required this.rewardGems,
    this.isClaimed = false,
  });

  /// Whether the quest target has been reached.
  bool get isCompleted => currentCount >= targetCount;

  /// Normalized progress in the range `[0.0, 1.0]`.
  double get progress {
    if (targetCount <= 0) return 1.0;
    return (currentCount / targetCount).clamp(0.0, 1.0);
  }

  DailyQuest copyWith({
    String? id,
    String? title,
    String? description,
    int? targetCount,
    int? currentCount,
    int? rewardGems,
    bool? isClaimed,
  }) {
    return DailyQuest(
      id: id ?? this.id,
      title: title ?? this.title,
      description: description ?? this.description,
      targetCount: targetCount ?? this.targetCount,
      currentCount: currentCount ?? this.currentCount,
      rewardGems: rewardGems ?? this.rewardGems,
      isClaimed: isClaimed ?? this.isClaimed,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'targetCount': targetCount,
      'currentCount': currentCount,
      'rewardGems': rewardGems,
      'isClaimed': isClaimed,
    };
  }

  factory DailyQuest.fromJson(Map<String, dynamic> json) {
    return DailyQuest(
      id: json['id'] as String? ?? '',
      title: json['title'] as String? ?? '',
      description: json['description'] as String? ?? '',
      targetCount: (json['targetCount'] as num?)?.toInt() ?? 1,
      currentCount: (json['currentCount'] as num?)?.toInt() ?? 0,
      rewardGems: (json['rewardGems'] as num?)?.toInt() ?? 0,
      isClaimed: json['isClaimed'] as bool? ?? false,
    );
  }

  @override
  List<Object?> get props => [
        id,
        title,
        description,
        targetCount,
        currentCount,
        rewardGems,
        isClaimed,
      ];
}
