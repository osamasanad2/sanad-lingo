import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:sanad_lingo/core/constants/app_constants.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_bloc.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_event.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_state.dart';
import 'package:sanad_lingo/features/quiz/final_exam_sampler.dart';
import 'package:sanad_lingo/models/checkpoint_model.dart';
import 'package:sanad_lingo/models/course_model.dart';
import 'package:sanad_lingo/models/course_progress_model.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/models/lesson_model.dart';
import 'package:sanad_lingo/models/question_model.dart';
import 'package:sanad_lingo/models/review_state_model.dart';
import 'package:sanad_lingo/models/subscription_model.dart';
import 'package:sanad_lingo/models/unit_model.dart';
import 'package:sanad_lingo/models/user_model.dart';
import 'package:sanad_lingo/services/auth_service.dart';
import 'package:sanad_lingo/services/cloud_sync_service.dart';
import 'package:sanad_lingo/services/course_data_service.dart';
import 'package:sanad_lingo/services/entitlement_gate.dart';
import 'package:sanad_lingo/services/final_exam_service.dart';
import 'package:sanad_lingo/services/firestore_service.dart';
import 'package:sanad_lingo/services/spaced_repetition_service.dart';
import 'package:sanad_lingo/services/subscription_service.dart';
import 'package:sanad_lingo/services/unit_mastery.dart';

QuestionModel _q(String id, {int difficulty = 2}) {
  return QuestionModel(
    id: id,
    type: QuestionType.multipleChoice,
    questionText: 'Question $id?',
    options: const ['a', 'b', 'c', 'd'],
    correctAnswer: 'a',
    explanation: 'Because.',
    difficulty: difficulty,
  );
}

LessonModel _lesson(String id, {int questions = 20}) {
  return LessonModel(
    id: id,
    name: id,
    xpReward: 10,
    questions: [
      for (var i = 0; i < questions; i++)
        _q('${id}_q$i', difficulty: (i % 3) + 1),
    ],
  );
}

UnitModel _unit(String id, List<LessonModel> lessons) {
  return UnitModel(
    id: id,
    name: id,
    description: id,
    lessons: lessons,
    checkpoint: CheckpointModel(
      id: '${id}_cp',
      name: 'Checkpoint',
      questions: [_q('${id}_cp_q1'), _q('${id}_cp_q2'), _q('${id}_cp_q3')],
      xpReward: 20,
    ),
  );
}

/// 6 units / 16 lessons, mirroring the real track shape.
CourseModel _course() {
  final units = <UnitModel>[];
  var lessonNumber = 0;
  for (var u = 1; u <= 6; u++) {
    final count = (u == 2 || u == 3) ? 2 : 3;
    units.add(
      _unit('unit$u', [
        for (var i = 0; i < count; i++) _lesson('lesson${++lessonNumber}'),
      ]),
    );
  }
  return CourseModel(
    id: 'python',
    name: 'Python',
    description: 'Learn Python',
    icon: 'python',
    color: '#3776AB',
    category: Category.scripting,
    difficulty: Difficulty.beginner,
    totalLessons: 16,
    totalXP: 160,
    units: units,
    skills: const ['basics'],
  );
}

CourseProgress _progress({
  List<String> completed = const [],
  Map<String, double> accuracy = const {},
  Map<String, int> crowns = const {},
  List<String> checkpoints = const [],
}) {
  return CourseProgress(
    progress: 0,
    unlockedUnits: const [],
    completedLessons: completed,
    crowns: crowns.values.fold(0, (a, b) => a + b),
    crownsByLesson: crowns,
    bestAccuracyByLesson: accuracy,
    checkpointPassedUnits: checkpoints,
    startedAt: DateTime(2026),
    lastAccessed: DateTime(2026),
  );
}

class _FakeCourseDataService implements CourseDataService {
  final CourseModel _course;
  _FakeCourseDataService(this._course);
  @override
  Future<CourseModel> loadCourse(String courseId) async => _course;
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _FakeFirestoreService extends FirestoreService {
  @override
  bool get isAvailable => false;
}

class _FakeAuthService extends AuthService {
  UserModel? user;
  _FakeAuthService(this.user);
  @override
  UserModel? get currentUser => user;
  @override
  Future<void> saveCurrentUser(UserModel updated) async {
    user = updated;
  }
}

UserModel _user(CourseProgress progress) {
  return UserModel(
    id: 'user1',
    displayName: 'Dam Learner',
    email: 'dam@example.com',
    createdAt: DateTime(2026),
    lastLogin: DateTime(2026),
    nativeLanguage: NativeLanguage.ar,
    enrolledCourses: {'python': progress},
    inventory: const PowerUps(),
  );
}

QuizBloc _bloc({
  required CourseModel course,
  required bool isPro,
  UserModel? user,
  SpacedRepetitionService? reviewService,
  bool monetizationEnabled = false,
}) {
  final subscription = SubscriptionService();
  subscription.subscriptionNotifier.value = isPro
      ? const UserSubscription(
          tier: SubscriptionTier.proMonthly,
          isActive: true,
          status: SubscriptionStatus.active,
        )
      : const UserSubscription.free();
  final firestore = _FakeFirestoreService();
  return QuizBloc(
    courseDataService: _FakeCourseDataService(course),
    firestoreService: firestore,
    authService: _FakeAuthService(user),
    subscriptionService: subscription,
    cloudSyncService: CloudSyncService(firestoreService: firestore),
    reviewService: reviewService,
    sessionRandom: Random(11),
    monetizationEnabled: monetizationEnabled,
  );
}

Future<void> _waitFor(bool Function() condition) async {
  for (var i = 0; i < 300; i++) {
    if (condition()) return;
    await Future<void>.delayed(const Duration(milliseconds: 5));
  }
  fail('Condition was not met in time.');
}

/// Answers every presented question correctly until completion.
Future<QuizCompleted> _answerAllCorrectly(QuizBloc bloc) async {
  for (var guard = 0; guard < 80; guard++) {
    if (bloc.state is QuizCompleted) return bloc.state as QuizCompleted;
    final state = bloc.state as QuizInProgress;
    if (!state.isAnswerChecked) {
      bloc.add(QuizAnswerSubmitted(state.question.correctAnswer));
      await _waitFor(
        () =>
            bloc.state is QuizCompleted ||
            (bloc.state as QuizInProgress).isAnswerChecked,
      );
    } else {
      bloc.add(const QuizNextQuestion());
      await _waitFor(
        () =>
            bloc.state is QuizCompleted ||
            !(bloc.state as QuizInProgress).isAnswerChecked,
      );
    }
  }
  fail('Session did not complete.');
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('ReviewScheduler', () {
    final now = DateTime(2026, 12, 26, 10);

    test('wrong answer lapses and returns within a day', () {
      final state = ReviewScheduler.schedule(
        previous: null,
        questionId: 'q1',
        courseId: 'python',
        lessonId: 'lesson1',
        userId: 'user1',
        correct: false,
        now: now,
      );
      expect(state.correctStreak, 0);
      expect(state.lapses, 1);
      expect(state.nextDueAt.difference(now), const Duration(hours: 12));
      expect(state.isDue(now.add(const Duration(hours: 13))), isTrue);
      expect(state.isDue(now), isFalse);
    });

    test('correct answers extend 1/3/7/14/30 day intervals', () {
      ReviewState? state;
      final expectedDays = [1, 3, 7, 14, 30, 30];
      var at = now;
      for (final days in expectedDays) {
        state = ReviewScheduler.schedule(
          previous: state,
          questionId: 'q1',
          courseId: 'python',
          lessonId: 'lesson1',
          userId: 'user1',
          correct: true,
          now: at,
        );
        expect(state.nextDueAt.difference(at), Duration(days: days));
        at = state.nextDueAt;
      }
      expect(state!.correctStreak, expectedDays.length);
      expect(state.lapses, 0);
    });

    test('a lapse after a streak resets the interval', () {
      var state = ReviewScheduler.schedule(
        previous: null,
        questionId: 'q1',
        courseId: 'python',
        lessonId: 'lesson1',
        userId: 'user1',
        correct: true,
        now: now,
      );
      state = ReviewScheduler.schedule(
        previous: state,
        questionId: 'q1',
        courseId: 'python',
        lessonId: 'lesson1',
        userId: 'user1',
        correct: false,
        now: now,
      );
      expect(state.correctStreak, 0);
      expect(state.lapses, 1);
    });
  });

  group('SpacedRepetitionService persistence', () {
    test('round-trips, orders by due date and scopes by user', () async {
      SharedPreferences.setMockInitialValues({});
      final service = SpacedRepetitionService();
      final now = DateTime(2026, 12, 26, 10);

      await service.recordOutcome(
        questionId: 'q1',
        courseId: 'python',
        lessonId: 'lesson1',
        correct: false,
        userId: 'user1',
        now: now.subtract(const Duration(days: 2)),
      );
      await service.recordOutcome(
        questionId: 'q2',
        courseId: 'python',
        lessonId: 'lesson1',
        correct: false,
        userId: 'user1',
        now: now.subtract(const Duration(days: 1)),
      );
      await service.recordOutcome(
        questionId: 'q3',
        courseId: 'python',
        lessonId: 'lesson2',
        correct: true,
        userId: 'user1',
        now: now,
      );
      await service.recordOutcome(
        questionId: 'q1',
        courseId: 'python',
        lessonId: 'lesson1',
        correct: false,
        userId: 'other',
        now: now.subtract(const Duration(days: 2)),
      );

      expect(await service.dueCount('python', userId: 'user1', now: now), 2);
      final due = await service.dueForCourse(
        'python',
        userId: 'user1',
        now: now,
      );
      expect(due.map((s) => s.questionId), ['q1', 'q2']);

      // A fresh service instance reads the same persisted queue.
      final reloaded = SpacedRepetitionService();
      expect(await reloaded.dueCount('python', userId: 'user1', now: now), 2);
      expect(await reloaded.dueCount('python', userId: 'other', now: now), 1);
      final exported = await reloaded.exportJson(userId: 'user1');
      expect(exported, hasLength(3));
      expect(ReviewState.fromJson(exported.first).questionId, isNotEmpty);
    });
  });

  group('UnitMastery', () {
    final course = _course();
    final unit1Lessons = course.units[0].lessons.map((l) => l.id).toList();

    test('next unit locked while previous unit incomplete', () {
      final progress = _progress(completed: [unit1Lessons.first]);
      expect(
        UnitMastery.isUnitUnlocked(
          course: course,
          unitIndex: 1,
          progress: progress,
        ),
        isFalse,
      );
    });

    test('completed but low accuracy stays locked', () {
      final progress = _progress(
        completed: unit1Lessons,
        accuracy: {for (final id in unit1Lessons) id: 0.6},
      );
      expect(UnitMastery.isUnitMastered(course.units[0], progress), isFalse);
      expect(
        UnitMastery.isUnitUnlocked(
          course: course,
          unitIndex: 1,
          progress: progress,
        ),
        isFalse,
      );
    });

    test('80% average best accuracy unlocks', () {
      final progress = _progress(
        completed: unit1Lessons,
        accuracy: {
          unit1Lessons[0]: 1.0,
          unit1Lessons[1]: 0.8,
          unit1Lessons[2]: 0.7,
        },
      );
      expect(
        UnitMastery.unitAccuracy(course.units[0], progress),
        closeTo(0.833, 0.001),
      );
      expect(
        UnitMastery.isUnitUnlocked(
          course: course,
          unitIndex: 1,
          progress: progress,
        ),
        isTrue,
      );
    });

    test('passed checkpoint unlocks regardless of accuracy', () {
      final progress = _progress(
        completed: unit1Lessons,
        accuracy: {for (final id in unit1Lessons) id: 0.5},
        checkpoints: ['unit1'],
      );
      expect(
        UnitMastery.isUnitUnlocked(
          course: course,
          unitIndex: 1,
          progress: progress,
        ),
        isTrue,
      );
      expect(
        UnitMastery.checkpointPassed(correctAnswers: 2, totalQuestions: 3),
        isTrue,
      );
      expect(
        UnitMastery.checkpointPassed(correctAnswers: 1, totalQuestions: 3),
        isFalse,
      );
    });

    test('existing progress is grandfathered, never re-locked', () {
      final unit2Lesson = course.units[1].lessons.first.id;
      final progress = _progress(completed: [unit2Lesson]);
      expect(
        UnitMastery.isUnitUnlocked(
          course: course,
          unitIndex: 1,
          progress: progress,
        ),
        isTrue,
      );
    });

    test('legacy crowns proxy: perfect crowns master, 2-crown does not', () {
      final perfect = _progress(
        completed: unit1Lessons,
        crowns: {for (final id in unit1Lessons) id: 3},
      );
      expect(UnitMastery.isUnitMastered(course.units[0], perfect), isTrue);
      final twoCrowns = _progress(
        completed: unit1Lessons,
        crowns: {for (final id in unit1Lessons) id: 2},
      );
      expect(UnitMastery.isUnitMastered(course.units[0], twoCrowns), isFalse);
    });
  });

  group('FinalExamSampler', () {
    test('30 questions covering all 16 lessons, weighted hard', () {
      final course = _course();
      final exam = FinalExamSampler.buildExam(course, random: Random(5));
      expect(exam, hasLength(30));
      expect(exam.map((q) => q.id).toSet(), hasLength(30));

      final lessonOf = <String, String>{
        for (final unit in course.units)
          for (final lesson in unit.lessons)
            for (final q in lesson.questions) q.id: lesson.id,
      };
      expect(exam.map((q) => lessonOf[q.id]).toSet(), hasLength(16));
      final hard = exam.where((q) => q.difficulty >= 2).length;
      expect(hard, greaterThanOrEqualTo(24));
      final difficulties = exam.map((q) => q.difficulty).toList();
      expect(difficulties, orderedEquals([...difficulties]..sort()));
    });

    test('pass threshold is 80%', () {
      expect(FinalExamSampler.isPass(correctAnswers: 24, total: 30), isTrue);
      expect(FinalExamSampler.isPass(correctAnswers: 23, total: 30), isFalse);
    });

    test('completion code is deterministic and data-derived', () {
      final a = generateCompletionCode(
        courseId: 'python',
        learnerName: 'Dam',
        completionDate: DateTime(2026, 12, 26),
        correctAnswers: 27,
        totalQuestions: 30,
      );
      final b = generateCompletionCode(
        courseId: 'python',
        learnerName: 'Dam',
        completionDate: DateTime(2026, 12, 26),
        correctAnswers: 27,
        totalQuestions: 30,
      );
      final c = generateCompletionCode(
        courseId: 'python',
        learnerName: 'Dam',
        completionDate: DateTime(2026, 12, 26),
        correctAnswers: 26,
        totalQuestions: 30,
      );
      expect(a, b);
      expect(a, isNot(c));
      expect(a, startsWith('SL-PYTHON-20261226-'));
    });
  });

  group('QuizBloc Phase 5 modes', () {
    test('monetized build: review is Pro-gated for free users', () async {
      SharedPreferences.setMockInitialValues({});
      final bloc = _bloc(
        course: _course(),
        isPro: false,
        monetizationEnabled: true,
      );
      addTearDown(bloc.close);
      bloc.add(const QuizReviewRequested(courseId: 'python'));
      await _waitFor(() => bloc.state is QuizError);
      expect((bloc.state as QuizError).message, contains('Pro'));
      expect(
        EntitlementGate.canAccessReview(
          isPro: false,
          monetizationEnabled: true,
        ),
        isFalse,
      );
      expect(
        EntitlementGate.canAccessReview(isPro: true, monetizationEnabled: true),
        isTrue,
      );
    });

    test('free v1: review serves due questions without Pro', () async {
      SharedPreferences.setMockInitialValues({});
      final review = SpacedRepetitionService();
      final past = DateTime.now().subtract(const Duration(days: 2));
      for (var i = 0; i < 3; i++) {
        await review.recordOutcome(
          questionId: 'lesson1_q$i',
          courseId: 'python',
          lessonId: 'lesson1',
          correct: false,
          userId: 'user1',
          now: past,
        );
      }
      final bloc = _bloc(
        course: _course(),
        isPro: false,
        user: _user(_progress()),
        reviewService: review,
      );
      addTearDown(bloc.close);
      bloc.add(const QuizReviewRequested(courseId: 'python'));
      await _waitFor(() => bloc.state is QuizInProgress);
      expect((bloc.state as QuizInProgress).totalQuestions, 3);
      final completed = await _answerAllCorrectly(bloc);
      expect(completed.mode, QuizMode.review);
      expect(completed.correctAnswers, 3);
    });

    test('pro review session serves due questions and completes', () async {
      SharedPreferences.setMockInitialValues({});
      final review = SpacedRepetitionService();
      final past = DateTime.now().subtract(const Duration(days: 2));
      for (var i = 0; i < 3; i++) {
        await review.recordOutcome(
          questionId: 'lesson1_q$i',
          courseId: 'python',
          lessonId: 'lesson1',
          correct: false,
          userId: 'user1',
          now: past,
        );
      }
      final bloc = _bloc(
        course: _course(),
        isPro: true,
        user: _user(_progress()),
        reviewService: review,
      );
      addTearDown(bloc.close);
      bloc.add(const QuizReviewRequested(courseId: 'python'));
      await _waitFor(() => bloc.state is QuizInProgress);
      expect((bloc.state as QuizInProgress).totalQuestions, 3);
      final completed = await _answerAllCorrectly(bloc);
      expect(completed.mode, QuizMode.review);
      expect(completed.correctAnswers, 3);
    });

    test('free v1: advanced lesson and checkpoint, hearts unlimited', () async {
      SharedPreferences.setMockInitialValues({});
      // Replaying the last lesson of the last unit: no Pro gate, no
      // daily cap, full bank, and a wrong answer costs no heart.
      final bloc = _bloc(
        course: _course(),
        isPro: false,
        user: _user(_progress(completed: ['lesson16'])),
      );
      addTearDown(bloc.close);
      bloc.add(
        const QuizLoadRequested(courseId: 'python', lessonId: 'lesson16'),
      );
      await _waitFor(() => bloc.state is QuizInProgress);
      expect((bloc.state as QuizInProgress).totalQuestions, 12);
      bloc.add(const QuizAnswerSubmitted('__wrong__'));
      await _waitFor(
        () =>
            bloc.state is QuizInProgress &&
            (bloc.state as QuizInProgress).isAnswerChecked,
      );
      expect((bloc.state as QuizInProgress).hearts, AppConstants.maxHearts);

      final checkpointBloc = _bloc(
        course: _course(),
        isPro: false,
        user: _user(_progress()),
      );
      addTearDown(checkpointBloc.close);
      checkpointBloc.add(
        const QuizCheckpointRequested(courseId: 'python', unitId: 'unit6'),
      );
      await _waitFor(() => checkpointBloc.state is QuizInProgress);
      expect((checkpointBloc.state as QuizInProgress).totalQuestions, 3);
    });

    test('checkpoint pass is recorded in progress', () async {
      SharedPreferences.setMockInitialValues({});
      final authUser = _user(
        _progress(
          completed: ['lesson1', 'lesson2', 'lesson3'],
          accuracy: {'lesson1': 0.5, 'lesson2': 0.5, 'lesson3': 0.5},
        ),
      );
      final firestore = _FakeFirestoreService();
      final subscription = SubscriptionService();
      final auth = _FakeAuthService(authUser);
      final bloc = QuizBloc(
        courseDataService: _FakeCourseDataService(_course()),
        firestoreService: firestore,
        authService: auth,
        subscriptionService: subscription,
        cloudSyncService: CloudSyncService(firestoreService: firestore),
      );
      addTearDown(bloc.close);
      bloc.add(
        const QuizCheckpointRequested(courseId: 'python', unitId: 'unit1'),
      );
      await _waitFor(() => bloc.state is QuizInProgress);
      expect((bloc.state as QuizInProgress).totalQuestions, 3);
      final completed = await _answerAllCorrectly(bloc);
      expect(completed.mode, QuizMode.checkpoint);
      expect(completed.passed, isTrue);
      expect(
        auth.user!.enrolledCourses['python']!.checkpointPassedUnits,
        contains('unit1'),
      );
    });

    test(
      'final exam requires completed course, then passes with code',
      () async {
        SharedPreferences.setMockInitialValues({});
        final course = _course();
        final allLessons = [
          for (final unit in course.units)
            for (final lesson in unit.lessons) lesson.id,
        ];

        final lockedBloc = _bloc(
          course: course,
          isPro: false,
          user: _user(_progress(completed: allLessons.take(5).toList())),
        );
        addTearDown(lockedBloc.close);
        lockedBloc.add(const QuizFinalExamRequested(courseId: 'python'));
        await _waitFor(() => lockedBloc.state is QuizError);

        final auth = _FakeAuthService(_user(_progress(completed: allLessons)));
        final firestore = _FakeFirestoreService();
        final bloc = QuizBloc(
          courseDataService: _FakeCourseDataService(course),
          firestoreService: firestore,
          authService: auth,
          subscriptionService: SubscriptionService(),
          cloudSyncService: CloudSyncService(firestoreService: firestore),
          sessionRandom: Random(9),
        );
        addTearDown(bloc.close);
        bloc.add(const QuizFinalExamRequested(courseId: 'python'));
        await _waitFor(() => bloc.state is QuizInProgress);
        expect((bloc.state as QuizInProgress).totalQuestions, 30);
        final completed = await _answerAllCorrectly(bloc);
        expect(completed.mode, QuizMode.finalExam);
        expect(completed.passed, isTrue);
        expect(completed.completionCode, startsWith('SL-PYTHON-'));
        expect(completed.courseName, 'Python');
        expect(completed.learnerName, 'Dam Learner');
        final progress = auth.user!.enrolledCourses['python']!;
        expect(progress.finalExamBestScore, 1.0);
        expect(progress.finalExamPassedAt, isNotNull);

        final stored = await FinalExamService().bestResult(
          'python',
          userId: 'user1',
        );
        expect(stored?.passed, isTrue);
        expect(stored?.completionCode, completed.completionCode);
      },
    );

    test('lesson answers are recorded into spaced repetition', () async {
      SharedPreferences.setMockInitialValues({});
      final review = SpacedRepetitionService();
      final bloc = _bloc(
        course: _course(),
        isPro: true,
        user: _user(_progress()),
        reviewService: review,
      );
      addTearDown(bloc.close);
      bloc.add(
        const QuizLoadRequested(courseId: 'python', lessonId: 'lesson1'),
      );
      await _waitFor(() => bloc.state is QuizInProgress);
      final firstId = (bloc.state as QuizInProgress).question.id;
      bloc.add(const QuizAnswerSubmitted('__wrong__'));
      await _waitFor(
        () =>
            bloc.state is QuizInProgress &&
            (bloc.state as QuizInProgress).isAnswerChecked,
      );
      // Recording is async best-effort; poll the store.
      for (var i = 0; i < 100; i++) {
        final exported = await review.exportJson(userId: 'user1');
        if (exported.any((e) => e['questionId'] == firstId)) {
          final entry = exported.firstWhere((e) => e['questionId'] == firstId);
          expect(entry['lapses'], 1);
          return;
        }
        await Future<void>.delayed(const Duration(milliseconds: 10));
      }
      fail('Review outcome was not recorded.');
    });
  });
}
