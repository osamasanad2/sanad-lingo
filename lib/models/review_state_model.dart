/// Persisted spaced-repetition state for one question.
///
/// This is a plain, sync-friendly model (JSON in/out, no Hive/Freezed):
/// it is stored locally today and can be mirrored to Firestore later
/// without a schema change. [userId] scopes the state to an account so
/// two learners sharing a device never see each other's review queue.
class ReviewState {
  final String questionId;
  final String courseId;
  final String lessonId;
  final String userId;
  final DateTime lastSeenAt;
  final DateTime nextDueAt;

  /// Consecutive correct answers since the last lapse.
  final int correctStreak;

  /// Total times the learner got this question wrong (or skipped it).
  final int lapses;

  /// Total times the question has been presented and answered/skipped.
  final int attempts;

  const ReviewState({
    required this.questionId,
    required this.courseId,
    required this.lessonId,
    required this.userId,
    required this.lastSeenAt,
    required this.nextDueAt,
    this.correctStreak = 0,
    this.lapses = 0,
    this.attempts = 0,
  });

  bool isDue(DateTime now) => !nextDueAt.isAfter(now);

  ReviewState copyWith({
    DateTime? lastSeenAt,
    DateTime? nextDueAt,
    int? correctStreak,
    int? lapses,
    int? attempts,
  }) {
    return ReviewState(
      questionId: questionId,
      courseId: courseId,
      lessonId: lessonId,
      userId: userId,
      lastSeenAt: lastSeenAt ?? this.lastSeenAt,
      nextDueAt: nextDueAt ?? this.nextDueAt,
      correctStreak: correctStreak ?? this.correctStreak,
      lapses: lapses ?? this.lapses,
      attempts: attempts ?? this.attempts,
    );
  }

  Map<String, dynamic> toJson() => {
    'questionId': questionId,
    'courseId': courseId,
    'lessonId': lessonId,
    'userId': userId,
    'lastSeenAt': lastSeenAt.toIso8601String(),
    'nextDueAt': nextDueAt.toIso8601String(),
    'correctStreak': correctStreak,
    'lapses': lapses,
    'attempts': attempts,
  };

  factory ReviewState.fromJson(Map<String, dynamic> json) {
    return ReviewState(
      questionId: json['questionId'] as String,
      courseId: json['courseId'] as String,
      lessonId: json['lessonId'] as String,
      userId: json['userId'] as String? ?? 'local',
      lastSeenAt: DateTime.parse(json['lastSeenAt'] as String),
      nextDueAt: DateTime.parse(json['nextDueAt'] as String),
      correctStreak: (json['correctStreak'] as num?)?.toInt() ?? 0,
      lapses: (json['lapses'] as num?)?.toInt() ?? 0,
      attempts: (json['attempts'] as num?)?.toInt() ?? 0,
    );
  }

  @override
  bool operator ==(Object other) =>
      other is ReviewState &&
      other.questionId == questionId &&
      other.courseId == courseId &&
      other.lessonId == lessonId &&
      other.userId == userId &&
      other.lastSeenAt == lastSeenAt &&
      other.nextDueAt == nextDueAt &&
      other.correctStreak == correctStreak &&
      other.lapses == lapses &&
      other.attempts == attempts;

  @override
  int get hashCode => Object.hash(
    questionId,
    courseId,
    lessonId,
    userId,
    lastSeenAt,
    nextDueAt,
    correctStreak,
    lapses,
    attempts,
  );
}
