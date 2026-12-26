import 'dart:math';

import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../core/constants/app_constants.dart';
import '../../../models/course_model.dart';
import '../../../models/course_progress_model.dart';
import '../../../models/lesson_model.dart';
import '../../../models/question_model.dart';
import '../../../models/unit_model.dart';
import '../../../services/analytics_service.dart';
import '../../../services/auth_service.dart';
import '../../../services/cloud_sync_service.dart';
import '../../../services/course_data_service.dart';
import '../../../services/entitlement_gate.dart';
import '../../../services/final_exam_service.dart';
import '../../../services/firestore_service.dart';
import '../../../services/spaced_repetition_service.dart';
import '../../../services/subscription_service.dart';
import '../../../services/unit_mastery.dart';
import '../final_exam_sampler.dart';
import '../quiz_session_sampler.dart';
import 'quiz_event.dart';
import 'quiz_state.dart';

/// Runs every question session in the app:
///
///  * lesson — a 12-question mastery session sampled from the lesson
///    pool, with wrong answers re-queued once in-session;
///  * review — due spaced-repetition questions across a course
///    (free in v1; Pro only in a monetized build);
///  * checkpoint — a unit's 3 checkpoint questions, pass at >= 2;
///  * finalExam — 30 questions across all lessons, pass at >= 80%.
///
/// Every answered/skipped question (first presentation only, so the
/// in-session re-queue cannot erase a lapse) is recorded into the
/// spaced-repetition queue. Recording is best-effort and never blocks
/// learning. Hearts only apply to lessons; review, checkpoint and
/// exam sessions always run to completion.
class QuizBloc extends Bloc<QuizEvent, QuizState> {
  final CourseDataService _courseDataService;
  final FirestoreService _firestoreService;
  final AuthService _authService;
  final SubscriptionService _subscriptionService;
  final AnalyticsService _analyticsService;
  final CloudSyncService _cloudSyncService;
  final MasterySessionTracker _sessionTracker;
  final SpacedRepetitionService _reviewService;
  final FinalExamService _finalExamService;
  final Random? _sessionRandom;
  final bool _monetizationEnabled;

  QuizMode _mode = QuizMode.lesson;
  CourseModel? _course;
  LessonModel? _lesson;
  UnitModel? _unit;

  /// Lesson id for each session question (review/exam span lessons).
  Map<String, String> _lessonIdByQuestionId = {};

  /// Questions actually presented in this attempt. In lesson mode a
  /// wrongly answered question is re-queued once later in the
  /// session, which grows this list (and the reported total) by one.
  List<QuestionModel> _sessionQuestions = [];
  final Set<String> _requeuedQuestionIds = {};

  /// Questions whose outcome was already recorded into spaced
  /// repetition this session (first presentation only).
  final Set<String> _recordedQuestionIds = {};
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
    MasterySessionTracker? sessionTracker,
    SpacedRepetitionService? reviewService,
    FinalExamService? finalExamService,
    Random? sessionRandom,
    bool monetizationEnabled = AppConstants.monetizationEnabled,
  }) : _monetizationEnabled = monetizationEnabled,
       _sessionRandom = sessionRandom,
       _sessionTracker = sessionTracker ?? MasterySessionTracker(),
       _reviewService = reviewService ?? SpacedRepetitionService(),
       _finalExamService = finalExamService ?? FinalExamService(),
       _courseDataService = courseDataService,
       _firestoreService = firestoreService,
       _authService = authService,
       _subscriptionService = subscriptionService ?? SubscriptionService(),
       _analyticsService = analyticsService ?? AnalyticsService(),
       _cloudSyncService =
           cloudSyncService ??
           CloudSyncService(firestoreService: firestoreService),
       super(const QuizInitial()) {
    on<QuizLoadRequested>(_onQuizLoadRequested);
    on<QuizReviewRequested>(_onReviewRequested);
    on<QuizCheckpointRequested>(_onCheckpointRequested);
    on<QuizFinalExamRequested>(_onFinalExamRequested);
    on<QuizAnswerSubmitted>(_onQuizAnswerSubmitted);
    on<QuizNextQuestion>(_onQuizNextQuestion);
    on<QuizSkipQuestion>(_onQuizSkipQuestion);
    on<QuizUseHint>(_onQuizUseHint);
    on<QuizQuitRequested>(_onQuizQuitRequested);
    on<QuizFinish>(_onQuizCompleted);
  }

  String get _userId => _authService.currentUser?.id ?? 'local';

  void _beginSession({
    required QuizMode mode,
    required CourseModel course,
    required List<QuestionModel> questions,
    required Map<String, String> lessonIdByQuestionId,
    LessonModel? lesson,
    UnitModel? unit,
  }) {
    _mode = mode;
    _course = course;
    _courseId = course.id;
    _lesson = lesson;
    _unit = unit;
    _sessionQuestions = questions;
    _lessonIdByQuestionId = lessonIdByQuestionId;
    _requeuedQuestionIds.clear();
    _recordedQuestionIds.clear();
    _totalCourseLessons = course.units.fold<int>(
      0,
      (total, u) => total + u.lessons.length,
    );
    _correctAnswers = 0;
    _totalXP = 0;
    // Hearts gate lessons only; review/checkpoint/exam always finish.
    _hearts = mode == QuizMode.lesson
        ? AppConstants.maxHearts
        : AppConstants.maxHearts * 100;
    _isCompleting = false;
    _answers = [];
    _startTime = DateTime.now();
  }

  QuizInProgress _firstState() {
    return QuizInProgress(
      mode: _mode,
      question: _sessionQuestions.first,
      currentIndex: 0,
      totalQuestions: _sessionQuestions.length,
      hearts: _hearts,
      xpEarned: 0,
      answers: _answers,
      selectedAnswer: null,
      isAnswerChecked: false,
      isCorrect: null,
      showExplanation: false,
    );
  }

  Map<String, String> _lessonMapFor(
    CourseModel course,
    Iterable<QuestionModel> questions,
  ) {
    final wanted = questions.map((q) => q.id).toSet();
    final map = <String, String>{};
    for (final unit in course.units) {
      for (final lesson in unit.lessons) {
        for (final question in lesson.questions) {
          if (wanted.contains(question.id)) map[question.id] = lesson.id;
        }
      }
      for (final question in unit.checkpoint.questions) {
        if (wanted.contains(question.id)) {
          map[question.id] = unit.lessons.isEmpty
              ? unit.id
              : unit.lessons.last.id;
        }
      }
    }
    return map;
  }

  Future<void> _onQuizLoadRequested(
    QuizLoadRequested event,
    Emitter<QuizState> emit,
  ) async {
    emit(const QuizLoading());

    try {
      final course = await _courseDataService.loadCourse(event.courseId);
      LessonModel? lesson;
      UnitModel? unit;
      var unitIndex = -1;
      var lessonIndexInUnit = -1;

      for (var u = 0; u < course.units.length && lesson == null; u++) {
        final lessons = course.units[u].lessons;
        for (var l = 0; l < lessons.length; l++) {
          if (lessons[l].id == event.lessonId) {
            lesson = lessons[l];
            unit = course.units[u];
            unitIndex = u;
            lessonIndexInUnit = l;
            break;
          }
        }
      }

      if (lesson == null || lesson.questions.isEmpty) {
        emit(const QuizError('Lesson not found or has no questions.'));
        return;
      }

      // Entitlement gates apply only in a monetized build. In free
      // v1 (monetizationEnabled=false) every unit and the full bank
      // are open; the learning-based unit-mastery gate below still
      // sequences progress. See EntitlementGate.
      final isPro = _subscriptionService.isPro;
      if (!EntitlementGate.canAccessLesson(
        isPro: isPro,
        unitIndex: unitIndex,
        lessonIndexInUnit: lessonIndexInUnit,
        monetizationEnabled: _monetizationEnabled,
      )) {
        await _analyticsService.logGateHit(
          gate: 'advanced_unit',
          courseId: event.courseId,
          lessonId: lesson.id,
        );
        emit(
          const QuizError(
            'This lesson is part of SanadLingo Pro. Upgrade to unlock '
            'all units and the full question bank.',
          ),
        );
        return;
      }

      // Unit mastery gate: sequence inside what the user may access.
      // Replaying an already-completed lesson is always allowed.
      final progress =
          _authService.currentUser?.enrolledCourses[event.courseId];
      final alreadyCompleted =
          progress?.completedLessons.contains(lesson.id) ?? false;
      if (!alreadyCompleted &&
          !UnitMastery.isUnitUnlocked(
            course: course,
            unitIndex: unitIndex,
            progress: progress,
          )) {
        await _analyticsService.logGateHit(
          gate: 'unit_mastery',
          courseId: event.courseId,
          lessonId: lesson.id,
        );
        emit(
          const QuizError(
            'Master the previous unit first: finish its lessons with '
            'at least 80% average accuracy, or pass its checkpoint.',
          ),
        );
        return;
      }

      var sessionsUsedToday = 0;
      try {
        sessionsUsedToday = await _sessionTracker.sessionsUsedToday();
      } catch (_) {
        // The daily cap is a soft gate; storage failure must not block
        // learning.
        sessionsUsedToday = 0;
      }
      if (!EntitlementGate.canStartMasterySession(
        isPro: isPro,
        sessionsUsedToday: sessionsUsedToday,
        monetizationEnabled: _monetizationEnabled,
      )) {
        await _analyticsService.logGateHit(
          gate: 'daily_session_cap',
          courseId: event.courseId,
          lessonId: lesson.id,
        );
        emit(
          const QuizError(
            'You have used today\'s free mastery sessions. Come back '
            'tomorrow, or upgrade to Pro for unlimited sessions.',
          ),
        );
        return;
      }
      if (_monetizationEnabled) {
        try {
          await _sessionTracker.recordSessionStarted();
        } catch (_) {
          // See above: never block a lesson on counter storage.
        }
      }

      final session = QuizSessionSampler.buildSession(
        EntitlementGate.accessibleQuestions(
          lesson.questions,
          isPro: isPro,
          monetizationEnabled: _monetizationEnabled,
        ),
        size: AppConstants.masterySessionSize,
        random: _sessionRandom,
      );
      _beginSession(
        mode: QuizMode.lesson,
        course: course,
        questions: session,
        lessonIdByQuestionId: {for (final q in session) q.id: lesson.id},
        lesson: lesson,
        unit: unit,
      );

      await _analyticsService.logLessonStarted(
        courseId: event.courseId,
        lessonId: lesson.id,
      );

      emit(_firstState());
    } catch (e) {
      emit(QuizError('Failed to load quiz: ${e.toString()}'));
    }
  }

  Future<void> _onReviewRequested(
    QuizReviewRequested event,
    Emitter<QuizState> emit,
  ) async {
    emit(const QuizLoading());
    try {
      if (!EntitlementGate.canAccessReview(
        isPro: _subscriptionService.isPro,
        monetizationEnabled: _monetizationEnabled,
      )) {
        await _analyticsService.logGateHit(
          gate: 'spaced_review',
          courseId: event.courseId,
        );
        emit(
          const QuizError(
            'Spaced-repetition review is part of SanadLingo Pro. '
            'Your due questions are saved and waiting.',
          ),
        );
        return;
      }

      final course = await _courseDataService.loadCourse(event.courseId);
      final due = await _reviewService.dueForCourse(
        event.courseId,
        userId: _userId,
      );
      if (due.isEmpty) {
        emit(
          const QuizError(
            'Nothing is due for review right now. Finish a lesson and '
            'your questions will come back here over time.',
          ),
        );
        return;
      }

      final byId = <String, QuestionModel>{
        for (final unit in course.units)
          for (final lesson in unit.lessons)
            for (final question in lesson.questions) question.id: question,
      };
      final questions = <QuestionModel>[];
      final lessonMap = <String, String>{};
      for (final state in due) {
        final question = byId[state.questionId];
        if (question != null) {
          questions.add(question);
          lessonMap[question.id] = state.lessonId;
        }
      }
      if (questions.isEmpty) {
        emit(const QuizError('Due questions could not be loaded.'));
        return;
      }

      _beginSession(
        mode: QuizMode.review,
        course: course,
        questions: questions,
        lessonIdByQuestionId: lessonMap,
      );
      emit(_firstState());
    } catch (e) {
      emit(QuizError('Failed to load review: ${e.toString()}'));
    }
  }

  Future<void> _onCheckpointRequested(
    QuizCheckpointRequested event,
    Emitter<QuizState> emit,
  ) async {
    emit(const QuizLoading());
    try {
      final course = await _courseDataService.loadCourse(event.courseId);
      UnitModel? unit;
      for (final candidate in course.units) {
        if (candidate.id == event.unitId) unit = candidate;
      }
      if (unit == null || unit.checkpoint.questions.isEmpty) {
        emit(const QuizError('Checkpoint not found.'));
        return;
      }

      // Checkpoints are free in v1. In a monetized build, free users
      // may checkpoint units they can access; later units'
      // checkpoints are Pro like their lessons.
      final unitIndex = course.units.indexOf(unit);
      if (!EntitlementGate.canAccessLesson(
        isPro: _subscriptionService.isPro,
        unitIndex: unitIndex,
        lessonIndexInUnit: 0,
        monetizationEnabled: _monetizationEnabled,
      )) {
        await _analyticsService.logGateHit(
          gate: 'advanced_unit',
          courseId: event.courseId,
          lessonId: unit.checkpoint.id,
        );
        emit(
          const QuizError(
            'This checkpoint is part of SanadLingo Pro. Upgrade to '
            'unlock all units.',
          ),
        );
        return;
      }

      _beginSession(
        mode: QuizMode.checkpoint,
        course: course,
        questions: List.of(unit.checkpoint.questions),
        lessonIdByQuestionId: _lessonMapFor(course, unit.checkpoint.questions),
        unit: unit,
      );
      emit(_firstState());
    } catch (e) {
      emit(QuizError('Failed to load checkpoint: ${e.toString()}'));
    }
  }

  Future<void> _onFinalExamRequested(
    QuizFinalExamRequested event,
    Emitter<QuizState> emit,
  ) async {
    emit(const QuizLoading());
    try {
      final course = await _courseDataService.loadCourse(event.courseId);
      final progress =
          _authService.currentUser?.enrolledCourses[event.courseId];
      if (!UnitMastery.isCourseCompleted(course, progress)) {
        emit(
          const QuizError(
            'Finish every unit first, then the final exam unlocks.',
          ),
        );
        return;
      }

      final exam = FinalExamSampler.buildExam(course, random: _sessionRandom);
      if (exam.isEmpty) {
        emit(const QuizError('Final exam could not be built.'));
        return;
      }

      _beginSession(
        mode: QuizMode.finalExam,
        course: course,
        questions: exam,
        lessonIdByQuestionId: _lessonMapFor(course, exam),
      );
      emit(_firstState());
    } catch (e) {
      emit(QuizError('Failed to load final exam: ${e.toString()}'));
    }
  }

  void _recordOutcome(QuestionModel question, {required bool correct}) {
    if (!_recordedQuestionIds.add(question.id)) return;
    final lessonId = _lessonIdByQuestionId[question.id] ?? _lesson?.id ?? '';
    // Best-effort: review scheduling must never break a session.
    _reviewService
        .recordOutcome(
          questionId: question.id,
          courseId: _courseId,
          lessonId: lessonId,
          correct: correct,
          userId: _userId,
        )
        .then((_) {}, onError: (_) {});
  }

  void _onQuizAnswerSubmitted(
    QuizAnswerSubmitted event,
    Emitter<QuizState> emit,
  ) {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    if (currentState.isAnswerChecked) return;

    final isCorrect = event.answer == currentState.question.correctAnswer;
    _recordOutcome(currentState.question, correct: isCorrect);

    int earnedXP = 0;
    if (isCorrect) {
      _correctAnswers++;
      earnedXP =
          AppConstants.xpPerQuestion + (currentState.question.difficulty * 5);
      if (_mode == QuizMode.review) earnedXP ~/= 2;
      _totalXP += earnedXP;
    } else if (_mode == QuizMode.lesson &&
        !EntitlementGate.hasUnlimitedHearts(
          isPro: _subscriptionService.isPro,
          monetizationEnabled: _monetizationEnabled,
        )) {
      _hearts = (_hearts - 1).clamp(0, AppConstants.maxHearts);
    }

    _answers.add(event.answer);

    if (_mode == QuizMode.lesson &&
        !isCorrect &&
        _requeuedQuestionIds.add(currentState.question.id)) {
      // Mastery repetition: present the missed question once more, a few
      // questions later (or at the end), so the learner must recall it
      // again before the lesson can complete.
      final insertIndex = min(
        currentState.currentIndex + 4,
        _sessionQuestions.length,
      );
      _sessionQuestions.insert(insertIndex, currentState.question);
    }

    emit(
      currentState.copyWith(
        selectedAnswer: event.answer,
        isAnswerChecked: true,
        isCorrect: isCorrect,
        hearts: _hearts,
        xpEarned: _totalXP,
        answers: _answers,
        totalQuestions: _sessionQuestions.length,
        showExplanation: true,
      ),
    );
  }

  Future<void> _onQuizNextQuestion(
    QuizNextQuestion event,
    Emitter<QuizState> emit,
  ) async {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    if (_mode == QuizMode.lesson && _hearts <= 0) {
      emit(QuizFailed(heartsRemaining: _hearts));
      return;
    }

    final nextIndex = currentState.currentIndex + 1;

    if (nextIndex >= currentState.totalQuestions) {
      await _completeQuiz(emit);
      return;
    }

    final nextQuestion = _sessionQuestions[nextIndex];

    emit(
      QuizInProgress(
        mode: _mode,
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
      ),
    );
  }

  Future<void> _onQuizSkipQuestion(
    QuizSkipQuestion event,
    Emitter<QuizState> emit,
  ) async {
    if (state is! QuizInProgress) return;
    final currentState = state as QuizInProgress;

    if (!currentState.isAnswerChecked) {
      // Skipping is a lapse for spaced repetition.
      _recordOutcome(currentState.question, correct: false);
    }
    _answers.add('');

    final nextIndex = currentState.currentIndex + 1;

    if (nextIndex >= currentState.totalQuestions) {
      await _completeQuiz(emit);
      return;
    }

    final nextQuestion = _sessionQuestions[nextIndex];

    emit(
      QuizInProgress(
        mode: _mode,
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
      ),
    );
  }

  void _onQuizUseHint(QuizUseHint event, Emitter<QuizState> emit) {
    // Hint is handled in the UI by reading question.hint
    // No state change needed; UI shows hint via snackbar
  }

  void _onQuizQuitRequested(QuizQuitRequested event, Emitter<QuizState> emit) {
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
    if (_course == null || _isCompleting) return;
    if (_mode == QuizMode.lesson && _lesson == null) return;
    _isCompleting = true;

    // Crowns/accuracy are based on the session actually presented,
    // including any re-queued mastery repetitions.
    final totalQuestions = _sessionQuestions.length;
    final accuracy = totalQuestions > 0
        ? _correctAnswers / totalQuestions
        : 0.0;
    final crownsEarned = _calculateCrowns(_correctAnswers, totalQuestions);
    final finalXP = _totalXP;
    final userId = _authService.currentUser?.id;
    final user = _authService.currentUser;
    final now = DateTime.now();

    bool? passed;
    String? completionCode;
    if (_mode == QuizMode.checkpoint) {
      passed = UnitMastery.checkpointPassed(
        correctAnswers: _correctAnswers,
        totalQuestions: totalQuestions,
      );
    } else if (_mode == QuizMode.finalExam) {
      passed = FinalExamSampler.isPass(
        correctAnswers: _correctAnswers,
        total: totalQuestions,
      );
      if (passed) {
        completionCode = generateCompletionCode(
          courseId: _courseId,
          learnerName: user?.displayName ?? 'SanadLingo Learner',
          completionDate: now,
          correctAnswers: _correctAnswers,
          totalQuestions: totalQuestions,
        );
      }
      try {
        await _finalExamService.recordResult(
          FinalExamResult(
            courseId: _courseId,
            userId: _userId,
            correctAnswers: _correctAnswers,
            totalQuestions: totalQuestions,
            passed: passed,
            takenAt: now,
            completionCode: completionCode ?? '',
          ),
        );
      } catch (_) {
        // Result persistence is best-effort; progress below still saves.
      }
    }

    try {
      if (user != null) {
        final previousProgress = user.enrolledCourses[_courseId];
        final completedLessons =
            previousProgress?.completedLessons.toSet() ?? <String>{};
        final crownsByLesson = Map<String, int>.from(
          previousProgress?.crownsByLesson ?? const {},
        );
        final bestAccuracyByLesson = Map<String, double>.from(
          previousProgress?.bestAccuracyByLesson ?? const {},
        );
        final checkpointPassedUnits = List<String>.from(
          previousProgress?.checkpointPassedUnits ?? const [],
        );
        var isNewLesson = false;
        var additionalCrowns = 0;

        if (_mode == QuizMode.lesson && _lesson != null) {
          isNewLesson = completedLessons.add(_lesson!.id);
          final previousLessonCrowns = crownsByLesson[_lesson!.id] ?? 0;
          final updatedLessonCrowns = crownsEarned > previousLessonCrowns
              ? crownsEarned
              : previousLessonCrowns;
          additionalCrowns = updatedLessonCrowns - previousLessonCrowns;
          crownsByLesson[_lesson!.id] = updatedLessonCrowns;
          final previousBest = bestAccuracyByLesson[_lesson!.id] ?? 0;
          if (accuracy > previousBest) {
            bestAccuracyByLesson[_lesson!.id] = accuracy;
          }
        }
        if (_mode == QuizMode.checkpoint &&
            passed == true &&
            _unit != null &&
            !checkpointPassedUnits.contains(_unit!.id)) {
          checkpointPassedUnits.add(_unit!.id);
        }

        final previousLessonDate = user.lastLessonDate?.toLocal();
        final today = DateTime(now.year, now.month, now.day);
        final daysSinceLastLesson = previousLessonDate == null
            ? null
            : today
                  .difference(
                    DateTime(
                      previousLessonDate.year,
                      previousLessonDate.month,
                      previousLessonDate.day,
                    ),
                  )
                  .inDays;
        final streak = daysSinceLastLesson == 0
            ? user.currentStreak
            : daysSinceLastLesson == 1
            ? user.currentStreak + 1
            : 1;
        final previousBestExam = previousProgress?.finalExamBestScore;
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
          bestAccuracyByLesson: bestAccuracyByLesson,
          checkpointPassedUnits: checkpointPassedUnits,
          finalExamBestScore: _mode == QuizMode.finalExam
              ? max(previousBestExam ?? 0, accuracy)
              : previousBestExam,
          finalExamPassedAt:
              previousProgress?.finalExamPassedAt ??
              (_mode == QuizMode.finalExam && passed == true ? now : null),
          startedAt: previousProgress?.startedAt ?? now,
          lastAccessed: now,
        );
        final updatedUser = user.copyWith(
          totalXP: user.totalXP + finalXP,
          currentStreak: streak,
          longestStreak: streak > user.longestStreak
              ? streak
              : user.longestStreak,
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
            lessonId: _lesson?.id ?? _mode.name,
            xpEarned: finalXP,
            crownsEarned: additionalCrowns,
          );
        }
        await _authService.saveCurrentUser(updatedUser);

        try {
          await _cloudSyncService.queueProgressUpdate(
            userId: user.id,
            xpDelta: finalXP,
            completedLessonId: _lesson?.id ?? _mode.name,
            streakCount: streak,
          );
        } catch (_) {
          // Keep offline/demo mode resilient if cloud sync queueing fails.
        }
      }

      final durationSeconds = _startTime != null
          ? DateTime.now().difference(_startTime!).inSeconds
          : null;

      await _analyticsService.logLessonCompleted(
        courseId: _courseId,
        lessonId: _lesson?.id ?? _mode.name,
        xpEarned: finalXP,
        durationSeconds: durationSeconds,
        accuracy: accuracy,
      );

      emit(
        QuizCompleted(
          xpEarned: finalXP,
          crownsEarned: crownsEarned,
          correctAnswers: _correctAnswers,
          totalQuestions: totalQuestions,
          mode: _mode,
          passed: passed,
          courseId: _courseId,
          courseName: _course?.name,
          learnerName: user?.displayName,
          completionCode: completionCode,
          completedAt: now,
        ),
      );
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
    _mode = QuizMode.lesson;
    _course = null;
    _lesson = null;
    _unit = null;
    _sessionQuestions = [];
    _lessonIdByQuestionId = {};
    _requeuedQuestionIds.clear();
    _recordedQuestionIds.clear();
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
