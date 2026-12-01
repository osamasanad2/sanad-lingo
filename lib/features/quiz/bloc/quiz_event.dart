import 'package:equatable/equatable.dart';

abstract class QuizEvent extends Equatable {
  const QuizEvent();

  @override
  List<Object?> get props => [];
}

class QuizLoadRequested extends QuizEvent {
  final String courseId;
  final String lessonId;

  const QuizLoadRequested({
    required this.courseId,
    required this.lessonId,
  });

  @override
  List<Object?> get props => [courseId, lessonId];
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
