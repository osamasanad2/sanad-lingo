import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../core/constants/app_constants.dart';
import '../../../models/course_progress_model.dart';
import '../../../models/lesson_model.dart';
import '../../../services/analytics_service.dart';
import '../../../services/auth_service.dart';
import '../../../services/cloud_sync_service.dart';
import '../../../services/course_data_service.dart';
import '../../../services/firestore_service.dart';
import '../../../services/subscription_service.dart';
import 'quiz_event.dart';
import 'quiz_state.dart';

class QuizBloc extends Bloc<QuizEvent, QuizState> {
  final CourseDataService _courseDataService;
  final FirestoreService _firestoreService;
  final AuthService _authService;
  final SubscriptionService _subscriptionService;
  final AnalyticsService _analyticsService;
  final CloudSyncService _cloudSyncService;

  LessonModel? _lesson;
  String _courseId = '';
  int _correctAnswers = 0;
  int _totalXP = 0;
  int _hearts = AppConstants.maxHearts;
  int _totalCourseLessons = 0;
  bool _isCompleting = false;
  List<String> _answers = [];
  DateTime? _startTime;

  QuizBloc({
    required CourseDataService courseDataService,
    required FirestoreService firestoreService,
    required AuthService authService,
    SubscriptionService? subscriptionService,
    AnalyticsService? analyticsService,
    CloudSyncService? cloudSyncService,
  })  : _courseDataService = courseDataService,
        _firestoreService = firestoreService,
        _authService = authService,
        _subscriptionService = subscriptionService ?? SubscriptionService(),
        _analyticsService = analyticsService ?? AnalyticsService(),
        _cloudSyncService =
            cloudSyncService ?? CloudSyncService(firestoreService: firestoreService),
        super(const QuizInitial()) {
    on<QuizLoadRequested>(_onQuizLoadRequested);
    on<QuizAnswerSubmitted>(_onQuizAnswerSubmitted);
    on<QuizNextQuestion>(_onQuizNextQuestion);
    on<QuizSkipQuestion>(_onQuizSkipQuestion);
    on<QuizUseHint>(_onQuizUseHint);
    on<QuizQuitRequested>(_onQuizQuitRequested);
    on<QuizFinish>(_onQuizCompleted);
  }

  Future<void> _onQuizLoadRequested(
    QuizLoadRequested event,
    Emitter<QuizState> emit,
  ) async {
    emit(const QuizLoading());

    try {
      final course = await _courseDataService.loadCourse(event.courseId);
      LessonModel? lesson;

      for (final unit in course.units) {
        for (final l in unit.lessons) {
          if (l.id == event.lessonId) {
            lesson = l;
            break;
          }
        }
        if (lesson != null) break;
      }

      if (lesson == null || lesson.questions.isEmpty) {
        emit(const QuizError('Lesson not found or has no questions.'));
        return;
      }

      _lesson = lesson;
      _courseId = event.courseId;
      _totalCourseLessons = course.units.fold<int>(
        0,
        (total, unit) => total + unit.lessons.length,
      );
      _correctAnswers = 0;
      _totalXP = 0;
      _hearts = AppConstants.maxHearts;
      _isCompleting = false;
      _answers = [];
      _startTime = DateTime.now();

      await _analyticsService.logLessonStarted(
        courseId: event.courseId,
        lessonId: lesson.id,
      );

      emit(QuizInProgress(
        question: lesson.questions.first,
        currentIndex: 0,
        totalQuestions: lesson.questions.length,
        hearts: _hearts,
        xpEarned: 0,
        answers: _answers,
        selectedAnswer: null,
        isAnswerChecked: false,
        isCorrect: null,
        showExplanation: false,
      ));
    } catch (e) {
      emit(QuizError('Failed to load quiz: ${e.toString()}'));
    }
  }

  void _onQuizAnswerSubmitted(
    QuizAnswerSubmitted event,
    Emitter<QuizState> emit,
  ) {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    if (currentState.isAnswerChecked) return;

    final isCorrect = event.answer == currentState.question.correctAnswer;

    int earnedXP = 0;
    if (isCorrect) {
      _correctAnswers++;
      earnedXP =
          AppConstants.xpPerQuestion + (currentState.question.difficulty * 5);
      _totalXP += earnedXP;
    } else if (!_subscriptionService.hasUnlimitedHearts) {
      _hearts = (_hearts - 1).clamp(0, AppConstants.maxHearts);
    }

    _answers.add(event.answer);

    emit(currentState.copyWith(
      selectedAnswer: event.answer,
      isAnswerChecked: true,
      isCorrect: isCorrect,
      hearts: _hearts,
      xpEarned: _totalXP,
      answers: _answers,
      showExplanation: true,
    ));
  }

  Future<void> _onQuizNextQuestion(
    QuizNextQuestion event,
    Emitter<QuizState> emit,
  ) async {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    if (_hearts <= 0) {
      emit(QuizFailed(heartsRemaining: _hearts));
      return;
    }

    final nextIndex = currentState.currentIndex + 1;

    if (nextIndex >= currentState.totalQuestions) {
      await _completeQuiz(emit);
      return;
    }

    final nextQuestion = _lesson!.questions[nextIndex];

    emit(QuizInProgress(
      question: nextQuestion,
      currentIndex: nextIndex,
      totalQuestions: currentState.totalQuestions,
      hearts: _hearts,
      xpEarned: _totalXP,
      answers: _answers,
      selectedAnswer: null,
      isAnswerChecked: false,
      isCorrect: null,
      showExplanation: false,
    ));
  }

  Future<void> _onQuizSkipQuestion(
    QuizSkipQuestion event,
    Emitter<QuizState> emit,
  ) async {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    _answers.add('');

    final nextIndex = currentState.currentIndex + 1;

    if (nextIndex >= currentState.totalQuestions) {
      await _completeQuiz(emit);
      return;
    }

    final nextQuestion = _lesson!.questions[nextIndex];

    emit(QuizInProgress(
      question: nextQuestion,
      currentIndex: nextIndex,
      totalQuestions: currentState.totalQuestions,
      hearts: _hearts,
      xpEarned: _totalXP,
      answers: _answers,
      selectedAnswer: null,
      isAnswerChecked: false,
      isCorrect: null,
      showExplanation: false,
    ));
  }

  void _onQuizUseHint(
    QuizUseHint event,
    Emitter<QuizState> emit,
  ) {
    // Hint is handled in the UI by reading question.hint
    // No state change needed; UI shows hint via snackbar
  }

  void _onQuizQuitRequested(
    QuizQuitRequested event,
    Emitter<QuizState> emit,
  ) {
    _resetQuiz();
    emit(const QuizInitial());
  }

  Future<void> _onQuizCompleted(
    QuizFinish event,
    Emitter<QuizState> emit,
  ) async {
    await _completeQuiz(emit);
  }

  Future<void> _completeQuiz(Emitter<QuizState> emit) async {
    if (_lesson == null || _isCompleting) return;
    _isCompleting = true;

    final totalQuestions = _lesson!.questions.length;
    final crownsEarned = _calculateCrowns(_correctAnswers, totalQuestions);
    final finalXP = _totalXP;
    final userId = _authService.currentUser?.id;
    final user = _authService.currentUser;

    try {
      if (user != null) {
        final now = DateTime.now();
        final previousProgress = user.enrolledCourses[_courseId];
        final completedLessons =
            previousProgress?.completedLessons.toSet() ?? <String>{};
        final isNewLesson = completedLessons.add(_lesson!.id);
        final crownsByLesson = Map<String, int>.from(
          previousProgress?.crownsByLesson ?? const {},
        );
        final previousLessonCrowns = crownsByLesson[_lesson!.id] ?? 0;
        final updatedLessonCrowns = crownsEarned > previousLessonCrowns
            ? crownsEarned
            : previousLessonCrowns;
        final additionalCrowns = updatedLessonCrowns - previousLessonCrowns;
        crownsByLesson[_lesson!.id] = updatedLessonCrowns;
        final previousLessonDate = user.lastLessonDate?.toLocal();
        final today = DateTime(now.year, now.month, now.day);
        final daysSinceLastLesson = previousLessonDate == null
            ? null
            : today
                .difference(DateTime(
                  previousLessonDate.year,
                  previousLessonDate.month,
                  previousLessonDate.day,
                ))
                .inDays;
        final streak = daysSinceLastLesson == 0
            ? user.currentStreak
            : daysSinceLastLesson == 1
                ? user.currentStreak + 1
                : 1;
        final updatedProgress = CourseProgress(
          progress: _totalCourseLessons == 0
              ? 0.0
              : (completedLessons.length / _totalCourseLessons)
                  .clamp(0.0, 1.0)
                  .toDouble(),
          unlockedUnits: previousProgress?.unlockedUnits ?? const [],
          completedLessons: completedLessons.toList(),
          crowns: (previousProgress?.crowns ?? 0) + additionalCrowns,
          crownsByLesson: crownsByLesson,
          startedAt: previousProgress?.startedAt ?? now,
          lastAccessed: now,
        );
        final updatedUser = user.copyWith(
          totalXP: user.totalXP + finalXP,
          currentStreak: streak,
          longestStreak:
              streak > user.longestStreak ? streak : user.longestStreak,
          gems: user.gems + (isNewLesson ? 5 : 0),
          lastLessonDate: now,
          enrolledCourses: {
            ...user.enrolledCourses,
            _courseId: updatedProgress,
          },
        );

        if (userId != null && _firestoreService.isAvailable) {
          await _firestoreService.updateUserProgress(
            userId: userId,
            courseId: _courseId,
            lessonId: _lesson!.id,
            xpEarned: finalXP,
            crownsEarned: additionalCrowns,
          );
        }
        await _authService.saveCurrentUser(updatedUser);

        try {
          await _cloudSyncService.queueProgressUpdate(
            userId: user.id,
            xpDelta: finalXP,
            completedLessonId: _lesson!.id,
            streakCount: streak,
          );
        } catch (_) {
          // Keep offline/demo mode resilient if cloud sync queueing fails.
        }
      }

      final durationSeconds = _startTime != null
          ? DateTime.now().difference(_startTime!).inSeconds
          : null;
      final accuracy =
          totalQuestions > 0 ? _correctAnswers / totalQuestions : 0.0;

      await _analyticsService.logLessonCompleted(
        courseId: _courseId,
        lessonId: _lesson!.id,
        xpEarned: finalXP,
        durationSeconds: durationSeconds,
        accuracy: accuracy,
      );

      emit(QuizCompleted(
        xpEarned: finalXP,
        crownsEarned: crownsEarned,
        correctAnswers: _correctAnswers,
        totalQuestions: totalQuestions,
      ));
    } catch (error) {
      _isCompleting = false;
      emit(QuizError('Could not save lesson progress: $error'));
    }
  }

  int _calculateCrowns(int correct, int total) {
    if (total == 0) return 1;
    final ratio = correct / total;
    if (ratio >= 1.0) return 3;
    if (ratio >= 0.7) return 2;
    return 1;
  }

  void _resetQuiz() {
    _lesson = null;
    _courseId = '';
    _correctAnswers = 0;
    _totalXP = 0;
    _hearts = AppConstants.maxHearts;
    _totalCourseLessons = 0;
    _isCompleting = false;
    _answers = [];
    _startTime = null;
  }

  DateTime? get startTime => _startTime;
}
