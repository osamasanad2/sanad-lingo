import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/screens/login_screen.dart';
import '../../features/capstone/screens/capstone_project_screen.dart';
import '../../features/glossary/screens/glossary_screen.dart';
import '../../features/auth/screens/register_screen.dart';
import '../../features/home/screens/home_screen.dart';
import '../../features/leaderboard/screens/leaderboard_screen.dart';
import '../../features/onboarding/screens/onboarding_screen.dart';
import '../../features/playground/screens/code_playground_screen.dart';
import '../../features/profile/screens/certificate_screen.dart';
import '../../features/profile/screens/profile_screen.dart';
import '../../features/quiz/bloc/quiz_bloc.dart';
import '../../features/quiz/bloc/quiz_state.dart';
import '../../features/quiz/screens/lesson_screen.dart';
import '../../features/quiz/screens/quiz_screen.dart';
import '../../features/shop/screens/paywall_screen.dart';
import '../../features/shop/screens/shop_screen.dart';
import '../../features/splash/screens/splash_screen.dart';
import '../constants/app_constants.dart';
import '../theme/app_localizations.dart';
import '../../services/auth_service.dart';
import '../../services/course_data_service.dart';
import '../../services/firestore_service.dart';
import 'app_routes.dart';

final _rootNavigatorKey = GlobalKey<NavigatorState>();
final _shellNavigatorKey = GlobalKey<NavigatorState>();

final appRouter = GoRouter(
  navigatorKey: _rootNavigatorKey,
  initialLocation: AppRoutes.splash,
  routes: [
    GoRoute(
      path: AppRoutes.splash,
      builder: (context, state) => const SplashScreen(),
    ),
    GoRoute(
      path: AppRoutes.onboarding,
      builder: (context, state) => const OnboardingScreen(),
    ),
    GoRoute(
      path: AppRoutes.login,
      builder: (context, state) => const LoginScreen(),
    ),
    GoRoute(
      path: AppRoutes.register,
      builder: (context, state) => const RegisterScreen(),
    ),
    ShellRoute(
      navigatorKey: _shellNavigatorKey,
      builder: (context, state, child) => ScaffoldWithNavBar(child: child),
      routes: [
        GoRoute(
          path: AppRoutes.home,
          pageBuilder: (context, state) =>
              const NoTransitionPage(child: HomeScreen()),
        ),
        GoRoute(
          path: AppRoutes.playground,
          pageBuilder: (context, state) =>
              const NoTransitionPage(child: CodePlaygroundScreen()),
        ),
        GoRoute(
          path: AppRoutes.leaderboard,
          pageBuilder: (context, state) =>
              const NoTransitionPage(child: LeaderboardScreen()),
        ),
        GoRoute(
          path: AppRoutes.shop,
          pageBuilder: (context, state) =>
              const NoTransitionPage(child: ShopScreen()),
        ),
        GoRoute(
          path: AppRoutes.profile,
          pageBuilder: (context, state) =>
              const NoTransitionPage(child: ProfileScreen()),
        ),
      ],
    ),
    GoRoute(
      path: AppRoutes.paywall,
      // Free v1 never shows a paywall, even via a stale deep link.
      builder: (context, state) => AppConstants.monetizationEnabled
          ? const PaywallScreen()
          : const _FreeVersionScreen(),
    ),
    GoRoute(
      path: AppRoutes.certificate,
      builder: (context, state) {
        final extra = state.extra as Map<String, String>?;
        return CertificateScreen(
          learnerName: extra?['learnerName'] ?? 'SanadLingo Learner',
          courseName: extra?['courseName'] ?? '',
          completionDate: extra?['completionDate'] ?? '',
          certificateId: extra?['certificateId'] ?? '',
          scoreLabel: extra?['scoreLabel'],
        );
      },
    ),
    GoRoute(
      path: AppRoutes.lesson,
      pageBuilder: (context, state) {
        final lessonId = state.pathParameters['lessonId'] ?? '';
        final courseId = state.pathParameters['courseId'] ?? '';
        return _gameTransitionPage(
          state,
          LessonScreen(lessonId: lessonId, courseId: courseId),
        );
      },
    ),
    GoRoute(
      path: AppRoutes.quiz,
      pageBuilder: (context, state) {
        final lessonId = state.pathParameters['lessonId'] ?? '';
        final courseId = state.pathParameters['courseId'] ?? '';
        final authService = context.read<AuthService>();
        final firestoreService = context.read<FirestoreService>();
        final courseDataService = context.read<CourseDataService>();
        return _gameTransitionPage(
          state,
          BlocProvider(
            create: (_) => QuizBloc(
              courseDataService: courseDataService,
              firestoreService: firestoreService,
              authService: authService,
            ),
            child: QuizScreen(lessonId: lessonId, courseId: courseId),
          ),
        );
      },
    ),
    GoRoute(
      path: AppRoutes.review,
      builder: (context, state) {
        final courseId = state.pathParameters['courseId'] ?? '';
        return BlocProvider(
          create: (_) => QuizBloc(
            courseDataService: context.read<CourseDataService>(),
            firestoreService: context.read<FirestoreService>(),
            authService: context.read<AuthService>(),
          ),
          child: QuizScreen(
            courseId: courseId,
            lessonId: '',
            mode: QuizMode.review,
          ),
        );
      },
    ),
    GoRoute(
      path: AppRoutes.checkpoint,
      pageBuilder: (context, state) {
        final courseId = state.pathParameters['courseId'] ?? '';
        final unitId = state.pathParameters['unitId'] ?? '';
        return _gameTransitionPage(
          state,
          BlocProvider(
            create: (_) => QuizBloc(
              courseDataService: context.read<CourseDataService>(),
              firestoreService: context.read<FirestoreService>(),
              authService: context.read<AuthService>(),
            ),
            child: QuizScreen(
              courseId: courseId,
              lessonId: '',
              unitId: unitId,
              mode: QuizMode.checkpoint,
            ),
          ),
        );
      },
    ),
    GoRoute(
      path: AppRoutes.finalExam,
      pageBuilder: (context, state) {
        final courseId = state.pathParameters['courseId'] ?? '';
        return _gameTransitionPage(
          state,
          BlocProvider(
            create: (_) => QuizBloc(
              courseDataService: context.read<CourseDataService>(),
              firestoreService: context.read<FirestoreService>(),
              authService: context.read<AuthService>(),
            ),
            child: QuizScreen(
              courseId: courseId,
              lessonId: '',
              mode: QuizMode.finalExam,
            ),
          ),
        );
      },
    ),
    GoRoute(
      path: AppRoutes.capstone,
      // Free and never hard-locked in v1: recommended after the
      // final exam, open to every learner at any time.
      builder: (context, state) => CapstoneProjectScreen(
        courseId: state.pathParameters['courseId'] ?? '',
      ),
    ),
    GoRoute(
      path: AppRoutes.glossary,
      // Free reference in v1, never locked: key terms for the
      // track, open to every learner at any time.
      builder: (context, state) =>
          GlossaryScreen(courseId: state.pathParameters['courseId'] ?? ''),
    ),
  ],
);

CustomTransitionPage<void> _gameTransitionPage(
  GoRouterState state,
  Widget child,
) {
  return CustomTransitionPage<void>(
    key: state.pageKey,
    transitionDuration: const Duration(milliseconds: 420),
    reverseTransitionDuration: const Duration(milliseconds: 260),
    child: child,
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final curved = CurvedAnimation(
        parent: animation,
        curve: Curves.easeOutCubic,
        reverseCurve: Curves.easeInCubic,
      );
      return FadeTransition(
        opacity: curved,
        child: SlideTransition(
          position: Tween<Offset>(
            begin: const Offset(0, 0.035),
            end: Offset.zero,
          ).animate(curved),
          child: child,
        ),
      );
    },
  );
}

class ScaffoldWithNavBar extends StatelessWidget {
  final Widget child;
  const ScaffoldWithNavBar({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    return Scaffold(
      body: child,
      bottomNavigationBar: BottomNavigationBar(
        type: BottomNavigationBarType.fixed,
        currentIndex: _calculateSelectedIndex(context),
        onTap: (index) => _onItemTapped(index, context),
        items: [
          BottomNavigationBarItem(
            icon: const Icon(Icons.school_rounded),
            label: localizations.translate('learn'),
          ),
          BottomNavigationBarItem(
            icon: const Icon(Icons.code_rounded),
            label: localizations.translate('code_playground'),
          ),
          BottomNavigationBarItem(
            icon: const Icon(Icons.leaderboard_rounded),
            label: localizations.translate('leaderboard'),
          ),
          BottomNavigationBarItem(
            icon: const Icon(Icons.store_rounded),
            label: localizations.translate('shop'),
          ),
          BottomNavigationBarItem(
            icon: const Icon(Icons.person_rounded),
            label: localizations.translate('profile'),
          ),
        ],
      ),
    );
  }

  int _calculateSelectedIndex(BuildContext context) {
    final location = GoRouterState.of(context).uri.path;
    if (location.startsWith(AppRoutes.home)) return 0;
    if (location.startsWith(AppRoutes.playground)) return 1;
    if (location.startsWith(AppRoutes.leaderboard)) return 2;
    if (location.startsWith(AppRoutes.shop)) return 3;
    if (location.startsWith(AppRoutes.profile)) return 4;
    return 0;
  }

  void _onItemTapped(int index, BuildContext context) {
    switch (index) {
      case 0:
        context.go(AppRoutes.home);
        break;
      case 1:
        context.go(AppRoutes.playground);
        break;
      case 2:
        context.go(AppRoutes.leaderboard);
        break;
      case 3:
        context.go(AppRoutes.shop);
        break;
      case 4:
        context.go(AppRoutes.profile);
        break;
      default:
        context.go(AppRoutes.home);
        break;
    }
  }
}

/// Shown instead of the paywall while monetization is disabled
/// (free v1): everything is already unlocked, nothing to buy.
class _FreeVersionScreen extends StatelessWidget {
  const _FreeVersionScreen();

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.verified_rounded, size: 56),
              const SizedBox(height: 16),
              Text(
                localizations.translate('free_v1_title'),
                style: Theme.of(context).textTheme.headlineSmall,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(
                localizations.translate('free_v1_subtitle'),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
