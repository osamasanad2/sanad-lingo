import 'package:equatable/equatable.dart';

import '../../../models/question_model.dart';

abstract class QuizState extends Equatable {
  const QuizState();

  @override
  List<Object?> get props => [];
}

class QuizInitial extends QuizState {
  const QuizInitial();
}

class QuizLoading extends QuizState {
  const QuizLoading();
}

class QuizInProgress extends QuizState {
  final QuestionModel question;
  final int currentIndex;
  final int totalQuestions;
  final int hearts;
  final int xpEarned;
  final List<String> answers;
  final String? selectedAnswer;
  final bool isAnswerChecked;
  final bool? isCorrect;
  final bool showExplanation;

  const QuizInProgress({
    required this.question,
    required this.currentIndex,
    required this.totalQuestions,
    required this.hearts,
    required this.xpEarned,
    required this.answers,
    this.selectedAnswer,
    required this.isAnswerChecked,
    this.isCorrect,
    required this.showExplanation,
  });

  QuizInProgress copyWith({
    QuestionModel? question,
    int? currentIndex,
    int? totalQuestions,
    int? hearts,
    int? xpEarned,
    List<String>? answers,
    String? selectedAnswer,
    bool? clearSelectedAnswer,
    bool? isAnswerChecked,
    bool? isCorrect,
    bool? showExplanation,
  }) {
    return QuizInProgress(
      question: question ?? this.question,
      currentIndex: currentIndex ?? this.currentIndex,
      totalQuestions: totalQuestions ?? this.totalQuestions,
      hearts: hearts ?? this.hearts,
      xpEarned: xpEarned ?? this.xpEarned,
      answers: answers ?? this.answers,
      selectedAnswer: clearSelectedAnswer == true ? null : (selectedAnswer ?? this.selectedAnswer),
      isAnswerChecked: isAnswerChecked ?? this.isAnswerChecked,
      isCorrect: isCorrect ?? this.isCorrect,
      showExplanation: showExplanation ?? this.showExplanation,
    );
  }

  @override
  List<Object?> get props => [
        question,
        currentIndex,
        totalQuestions,
        hearts,
        xpEarned,
        answers,
        selectedAnswer,
        isAnswerChecked,
        isCorrect,
        showExplanation,
      ];
}

class QuizCompleted extends QuizState {
  final int xpEarned;
  final int crownsEarned;
  final int correctAnswers;
  final int totalQuestions;

  const QuizCompleted({
    required this.xpEarned,
    required this.crownsEarned,
    required this.correctAnswers,
    required this.totalQuestions,
  });

  @override
  List<Object?> get props => [xpEarned, crownsEarned, correctAnswers, totalQuestions];
}

class QuizFailed extends QuizState {
  final int heartsRemaining;

  const QuizFailed({required this.heartsRemaining});

  @override
  List<Object?> get props => [heartsRemaining];
}

class QuizError extends QuizState {
  final String message;

  const QuizError(this.message);

  @override
  List<Object?> get props => [message];
}
