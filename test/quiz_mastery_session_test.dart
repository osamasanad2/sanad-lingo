import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:sanad_lingo/features/quiz/bloc/quiz_bloc.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_event.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_state.dart';
import 'package:sanad_lingo/features/quiz/quiz_session_sampler.dart';
import 'package:sanad_lingo/models/checkpoint_model.dart';
import 'package:sanad_lingo/models/course_model.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/models/lesson_model.dart';
import 'package:sanad_lingo/models/question_model.dart';
import 'package:sanad_lingo/models/subscription_model.dart';
import 'package:sanad_lingo/models/unit_model.dart';
import 'package:sanad_lingo/models/user_model.dart';
import 'package:sanad_lingo/services/auth_service.dart';
import 'package:sanad_lingo/services/cloud_sync_service.dart';
import 'package:sanad_lingo/services/course_data_service.dart';
import 'package:sanad_lingo/services/firestore_service.dart';
import 'package:sanad_lingo/services/subscription_service.dart';

QuestionModel _question(int index, {int? difficulty}) {
  const types = [
    QuestionType.multipleChoice,
    QuestionType.outputPrediction,
    QuestionType.trueFalse,
    QuestionType.bugFixing,
  ];
  final type = types[index % types.length];
  return QuestionModel(
    id: 'q$index',
    type: type,
    questionText: 'Question $index?',
    code:
        type == QuestionType.outputPrediction || type == QuestionType.bugFixing
        ? 'print($index)'
        : null,
    options: type == QuestionType.trueFalse
        ? const ['True', 'False']
        : const ['a', 'b', 'c', 'd'],
    correctAnswer: type == QuestionType.trueFalse ? 'True' : 'a',
    explanation: 'Because $index.',
    hint: 'Hint $index.',
    difficulty: difficulty ?? (index % 3) + 1,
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
  @override
  UserModel? get currentUser => null;
}

CourseModel _courseWithPool(int poolSize) {
  final lesson = LessonModel(
    id: 'lesson_1',
    name: 'Mastery Lesson',
    xpReward: 15,
    questions: [for (var i = 0; i < poolSize; i++) _question(i)],
  );
  const checkpoint = CheckpointModel(
    id: 'cp_1',
    name: 'Checkpoint',
    questions: [],
    xpReward: 20,
  );
  final unit = UnitModel(
    id: 'unit_1',
    name: 'Unit 1',
    description: 'Basics',
    lessons: [lesson],
    checkpoint: checkpoint,
  );
  return CourseModel(
    id: 'python',
    name: 'Python',
    description: 'Learn Python',
    icon: 'python',
    color: '#3776AB',
    category: Category.scripting,
    difficulty: Difficulty.beginner,
    totalLessons: 1,
    totalXP: 15,
    units: [unit],
    skills: const ['basics'],
  );
}

Future<void> _waitFor(bool Function() condition) async {
  for (var i = 0; i < 200; i++) {
    if (condition()) return;
    await Future<void>.delayed(const Duration(milliseconds: 5));
  }
  fail('Condition was not met in time.');
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('QuizSessionSampler', () {
    test('samples 12 difficulty-ordered, type-mixed questions', () {
      final pool = [for (var i = 0; i < 90; i++) _question(i)];
      final session = QuizSessionSampler.buildSession(pool, random: Random(42));

      expect(session, hasLength(12));
      expect(session.map((q) => q.id).toSet(), hasLength(12));
      for (final difficulty in [1, 2, 3]) {
        expect(
          session.where((q) => q.difficulty == difficulty),
          hasLength(4),
          reason: 'difficulty $difficulty quota',
        );
      }
      final difficulties = session.map((q) => q.difficulty).toList();
      expect(difficulties, orderedEquals([...difficulties]..sort()));
      expect(session.map((q) => q.type).toSet().length, greaterThan(1));
    });

    test('returns small pools unchanged', () {
      final pool = [for (var i = 0; i < 5; i++) _question(i)];
      final session = QuizSessionSampler.buildSession(pool, random: Random(1));
      expect(session.map((q) => q.id), pool.map((q) => q.id));
    });

    test('redistributes when a difficulty is scarce', () {
      final pool = [
        for (var i = 0; i < 30; i++) _question(i, difficulty: 3),
        _question(100, difficulty: 2),
      ];
      final session = QuizSessionSampler.buildSession(pool, random: Random(7));
      expect(session, hasLength(12));
      expect(session.where((q) => q.difficulty == 2), hasLength(1));
      expect(session.where((q) => q.difficulty == 3), hasLength(11));
    });
  });

  test('wrong answers are re-queued once and count toward the total', () async {
    SharedPreferences.setMockInitialValues({});
    final subscriptionService = SubscriptionService();
    subscriptionService.subscriptionNotifier.value =
        const UserSubscription.free();
    final firestore = _FakeFirestoreService();
    final bloc = QuizBloc(
      courseDataService: _FakeCourseDataService(_courseWithPool(60)),
      firestoreService: firestore,
      authService: _FakeAuthService(),
      subscriptionService: subscriptionService,
      cloudSyncService: CloudSyncService(firestoreService: firestore),
      sessionRandom: Random(3),
    );
    addTearDown(bloc.close);

    bloc.add(const QuizLoadRequested(courseId: 'python', lessonId: 'lesson_1'));
    await _waitFor(() => bloc.state is QuizInProgress);
    var state = bloc.state as QuizInProgress;
    expect(state.totalQuestions, 12);

    final missedId = state.question.id;
    bloc.add(const QuizAnswerSubmitted('__wrong__'));
    await _waitFor(
      () =>
          bloc.state is QuizInProgress &&
          (bloc.state as QuizInProgress).isAnswerChecked,
    );
    state = bloc.state as QuizInProgress;
    expect(state.isCorrect, isFalse);
    // The missed question returns later, growing the presented total.
    expect(state.totalQuestions, 13);

    var missedSeenAgain = 0;
    for (var guard = 0; guard < 40; guard++) {
      if (bloc.state is QuizCompleted) break;
      state = bloc.state as QuizInProgress;
      if (!state.isAnswerChecked) {
        if (state.question.id == missedId && state.currentIndex > 0) {
          missedSeenAgain++;
        }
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

    expect(bloc.state, isA<QuizCompleted>());
    final completed = bloc.state as QuizCompleted;
    expect(missedSeenAgain, 1);
    expect(completed.totalQuestions, 13);
    expect(completed.correctAnswers, 12);
    expect(completed.crownsEarned, 2);
  });
}
