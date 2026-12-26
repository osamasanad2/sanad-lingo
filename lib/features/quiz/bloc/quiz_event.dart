import 'package:equatable/equatable.dart';

abstract class QuizEvent extends Equatable {
  const QuizEvent();

  @override
  List<Object?> get props => [];
}

class QuizLoadRequested extends QuizEvent {
  final String courseId;
  final String lessonId;

  const QuizLoadRequested({required this.courseId, required this.lessonId});

  @override
  List<Object?> get props => [courseId, lessonId];
}

/// Start a spaced-repetition review session of due questions for a
/// course (free in v1; Pro only in a monetized build — see
/// EntitlementGate.canAccessReview).
class QuizReviewRequested extends QuizEvent {
  final String courseId;

  const QuizReviewRequested({required this.courseId});

  @override
  List<Object?> get props => [courseId];
}

/// Start a unit checkpoint quiz (3 questions, pass at >= 2 correct).
class QuizCheckpointRequested extends QuizEvent {
  final String courseId;
  final String unitId;

  const QuizCheckpointRequested({required this.courseId, required this.unitId});

  @override
  List<Object?> get props => [courseId, unitId];
}

/// Start the track final exam (30 questions, pass at >= 80%). Only
/// available once every unit's lessons are completed.
class QuizFinalExamRequested extends QuizEvent {
  final String courseId;

  const QuizFinalExamRequested({required this.courseId});

  @override
  List<Object?> get props => [courseId];
}

class QuizAnswerSubmitted extends QuizEvent {
  final String answer;

  const QuizAnswerSubmitted(this.answer);

  @override
  List<Object?> get props => [answer];
}

class QuizNextQuestion extends QuizEvent {
  const QuizNextQuestion();
}

class QuizSkipQuestion extends QuizEvent {
  const QuizSkipQuestion();
}

class QuizUseHint extends QuizEvent {
  const QuizUseHint();
}

class QuizQuitRequested extends QuizEvent {
  const QuizQuitRequested();
}

class QuizFinish extends QuizEvent {
  const QuizFinish();
}
