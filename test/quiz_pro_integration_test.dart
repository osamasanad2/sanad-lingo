import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:sanad_lingo/core/constants/app_constants.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_bloc.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_event.dart';
import 'package:sanad_lingo/features/quiz/bloc/quiz_state.dart';
import 'package:sanad_lingo/models/checkpoint_model.dart';
import 'package:sanad_lingo/models/course_model.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/models/lesson_model.dart';
import 'package:sanad_lingo/models/question_model.dart';
import 'package:sanad_lingo/models/subscription_model.dart';
import 'package:sanad_lingo/models/unit_model.dart';
import 'package:sanad_lingo/models/user_model.dart';
import 'package:sanad_lingo/services/analytics_service.dart';
import 'package:sanad_lingo/services/auth_service.dart';
import 'package:sanad_lingo/services/cloud_sync_service.dart';
import 'package:sanad_lingo/services/course_data_service.dart';
import 'package:sanad_lingo/services/firestore_service.dart';
import 'package:sanad_lingo/services/subscription_service.dart';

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
  UserModel? _user;

  _FakeAuthService(this._user);

  @override
  UserModel? get currentUser => _user;

  @override
  Future<void> saveCurrentUser(UserModel user) async {
    _user = user;
  }
}

CourseModel _buildTestCourse() {
  const question = QuestionModel(
    id: 'q1',
    type: QuestionType.multipleChoice,
    questionText: 'What is 1 + 1?',
    options: ['1', '2', '3', '4'],
    correctAnswer: '2',
    explanation: '1 + 1 equals 2.',
    difficulty: 1,
  );

  const lesson = LessonModel(
    id: 'lesson_1',
    name: 'Intro Lesson',
    xpReward: 15,
    questions: [question],
  );

  const checkpoint = CheckpointModel(
    id: 'cp_1',
    name: 'Checkpoint 1',
    questions: [question],
    xpReward: 20,
  );

  const unit = UnitModel(
    id: 'unit_1',
    name: 'Unit 1',
    description: 'Basics',
    lessons: [lesson],
    checkpoint: checkpoint,
  );

  return const CourseModel(
    id: 'python',
    name: 'Python',
    description: 'Learn Python',
    icon: '🐍',
    color: '#3776AB',
    category: Category.scripting,
    difficulty: Difficulty.beginner,
    totalLessons: 1,
    totalXP: 15,
    units: [unit],
    skills: ['basics'],
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late CourseModel testCourse;
  late SubscriptionService subscriptionService;
  late AnalyticsService analyticsService;
  late CloudSyncService cloudSyncService;

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    testCourse = _buildTestCourse();
    subscriptionService = SubscriptionService();
    subscriptionService.subscriptionNotifier.value =
        const UserSubscription.free();
    analyticsService = AnalyticsService();
    analyticsService.clearRecentEvents();
    cloudSyncService = CloudSyncService(
      firestoreService: _FakeFirestoreService(),
    );
    await cloudSyncService.clearQueue();
  });

  tearDown(() async {
    subscriptionService.subscriptionNotifier.value =
        const UserSubscription.free();
    analyticsService.clearRecentEvents();
    await cloudSyncService.clearQueue();
  });

  test('monetized: Pro users keep unlimited hearts', () async {
    subscriptionService.subscriptionNotifier.value = UserSubscription(
      tier: SubscriptionTier.proMonthly,
      isActive: true,
      expiresAt: DateTime.now().add(const Duration(days: 30)),
    );
    expect(subscriptionService.hasUnlimitedHearts, isTrue);

    final bloc = QuizBloc(
      courseDataService: _FakeCourseDataService(testCourse),
      firestoreService: _FakeFirestoreService(),
      authService: _FakeAuthService(null),
      cloudSyncService: cloudSyncService,
      monetizationEnabled: true,
    );

    bloc.add(const QuizLoadRequested(courseId: 'python', lessonId: 'lesson_1'));
    await expectLater(bloc.stream, emitsThrough(isA<QuizInProgress>()));

    bloc.add(const QuizAnswerSubmitted('1'));
    await expectLater(
      bloc.stream,
      emits(
        isA<QuizInProgress>()
            .having((s) => s.isAnswerChecked, 'isAnswerChecked', isTrue)
            .having((s) => s.isCorrect, 'isCorrect', isFalse)
            .having((s) => s.hearts, 'hearts', AppConstants.maxHearts),
      ),
    );

    await bloc.close();
  });

  test('monetized: free users lose a heart', () async {
    // Free v1 default: hearts are unlimited for everyone; the
    // monetized behaviour is exercised via the bloc flag below.
    expect(subscriptionService.hasUnlimitedHearts, isTrue);

    final bloc = QuizBloc(
      courseDataService: _FakeCourseDataService(testCourse),
      firestoreService: _FakeFirestoreService(),
      authService: _FakeAuthService(null),
      cloudSyncService: cloudSyncService,
      monetizationEnabled: true,
    );

    bloc.add(const QuizLoadRequested(courseId: 'python', lessonId: 'lesson_1'));
    await expectLater(bloc.stream, emitsThrough(isA<QuizInProgress>()));

    bloc.add(const QuizAnswerSubmitted('1'));
    await expectLater(
      bloc.stream,
      emits(
        isA<QuizInProgress>()
            .having((s) => s.isCorrect, 'isCorrect', isFalse)
            .having((s) => s.hearts, 'hearts', AppConstants.maxHearts - 1),
      ),
    );

    await bloc.close();
  });

  test(
    'Logs lesson_started, lesson_completed, and queues CloudSync update',
    () async {
      final user = UserModel(
        id: 'user_123',
        displayName: 'learner',
        email: 'learner@example.com',
        createdAt: DateTime(2026, 1, 1),
        lastLogin: DateTime(2026, 1, 1),
        nativeLanguage: NativeLanguage.en,
        inventory: const PowerUps(),
      );

      final bloc = QuizBloc(
        courseDataService: _FakeCourseDataService(testCourse),
        firestoreService: _FakeFirestoreService(),
        authService: _FakeAuthService(user),
        cloudSyncService: cloudSyncService,
      );

      bloc.add(
        const QuizLoadRequested(courseId: 'python', lessonId: 'lesson_1'),
      );
      await expectLater(bloc.stream, emitsThrough(isA<QuizInProgress>()));

      expect(
        analyticsService.recentEvents.any(
          (e) =>
              e.name == 'lesson_started' &&
              e.parameters['course_id'] == 'python' &&
              e.parameters['lesson_id'] == 'lesson_1',
        ),
        isTrue,
      );

      bloc.add(const QuizAnswerSubmitted('2'));
      await expectLater(
        bloc.stream,
        emits(
          isA<QuizInProgress>().having((s) => s.isCorrect, 'isCorrect', true),
        ),
      );

      bloc.add(const QuizNextQuestion());
      await expectLater(bloc.stream, emits(isA<QuizCompleted>()));

      final completedEvents = analyticsService.recentEvents
          .where((e) => e.name == 'lesson_completed')
          .toList();
      expect(completedEvents, hasLength(1));
      expect(completedEvents.first.parameters['course_id'], 'python');
      expect(completedEvents.first.parameters['lesson_id'], 'lesson_1');
      expect(completedEvents.first.parameters['accuracy'], 1.0);

      final pending = await cloudSyncService.getPendingUpdates();
      expect(pending, hasLength(1));
      expect(pending.first.userId, 'user_123');
      expect(pending.first.completedLessonId, 'lesson_1');
      expect(pending.first.xpDelta, greaterThan(0));

      await bloc.close();
    },
  );
}
