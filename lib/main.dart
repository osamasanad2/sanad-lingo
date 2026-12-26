import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';

import 'config/theme/app_theme.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_localizations.dart';
import 'features/auth/bloc/auth_bloc.dart';
import 'services/analytics_service.dart';
import 'services/auth_service.dart';
import 'services/cloud_sync_service.dart';
import 'services/course_data_service.dart';
import 'services/firestore_service.dart';
import 'services/audio_service.dart';
import 'services/settings_service.dart';
import 'services/subscription_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // Fonts (Nunito, IBM Plex Mono) are bundled assets. Never fetch
  // fonts over the network: the learning path must work offline.
  GoogleFonts.config.allowRuntimeFetching = false;
  try {
    await Firebase.initializeApp();
  } catch (_) {
    debugPrint('Firebase is not configured; local demo is debug-only.');
  }
  await Hive.initFlutter();
  await AudioService().init();

  final settingsService = SettingsService();
  await settingsService.init();

  final analyticsService = AnalyticsService();
  if (FirebaseAnalyticsBackend.isAvailable) {
    // Real funnel measurement (paywall/purchase/gate/lesson events).
    // In local demo mode no backend is attached and events stay in
    // the in-memory debug buffer.
    analyticsService.setBackend(FirebaseAnalyticsBackend());
  }
  final authService = AuthService();
  if (authService.isFirebaseAvailable) {
    authService.userStream.listen((user) {
      analyticsService.setUserId(user?.id);
    });
  }

  // Free v1 (AppConstants.monetizationEnabled=false): RevenueCat
  // stays dormant and nothing is sold. In a later monetized build,
  // real store billing runs via RevenueCat; without --dart-define
  // API keys it resolves to billing-unavailable and Pro is never
  // granted locally (see docs/MONETIZATION_SETUP.md).
  final subscriptionService = SubscriptionService();
  await subscriptionService.init(
    appUserId: authService.isFirebaseAvailable
        ? authService.currentUser?.id
        : null,
  );
  if (authService.isFirebaseAvailable) {
    // Keep the RevenueCat customer linked to the Firebase account so
    // the entitlement follows the user across devices.
    authService.userStream.listen((user) {
      if (user != null) {
        subscriptionService.logIn(user.id);
      } else {
        subscriptionService.logOut();
      }
    });
  }
  final firestoreService = FirestoreService();
  final cloudSyncService = CloudSyncService(firestoreService: firestoreService);
  final courseDataService = CourseDataService();

  runApp(
    SanadLingoApp(
      settingsService: settingsService,
      authService: authService,
      firestoreService: firestoreService,
      courseDataService: courseDataService,
      subscriptionService: subscriptionService,
      analyticsService: analyticsService,
      cloudSyncService: cloudSyncService,
    ),
  );
}

class SanadLingoApp extends StatelessWidget {
  final SettingsService settingsService;
  final AuthService authService;
  final FirestoreService firestoreService;
  final CourseDataService courseDataService;
  final SubscriptionService subscriptionService;
  final AnalyticsService analyticsService;
  final CloudSyncService cloudSyncService;

  const SanadLingoApp({
    super.key,
    required this.settingsService,
    required this.authService,
    required this.firestoreService,
    required this.courseDataService,
    required this.subscriptionService,
    required this.analyticsService,
    required this.cloudSyncService,
  });

  @override
  Widget build(BuildContext context) {
    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider.value(value: authService),
        RepositoryProvider.value(value: firestoreService),
        RepositoryProvider.value(value: courseDataService),
        RepositoryProvider.value(value: settingsService),
        RepositoryProvider.value(value: subscriptionService),
        RepositoryProvider.value(value: analyticsService),
        RepositoryProvider.value(value: cloudSyncService),
      ],
      child: BlocProvider(
        create: (_) => AuthBloc(authService: authService)..add(AuthStarted()),
        child: ValueListenableBuilder<ThemeMode>(
          valueListenable: settingsService.themeMode,
          builder: (context, themeMode, _) {
            return ValueListenableBuilder<Locale>(
              valueListenable: settingsService.locale,
              builder: (context, locale, _) {
                return MaterialApp.router(
                  title: 'SanadLingo',
                  theme: AppTheme.lightTheme,
                  darkTheme: AppTheme.darkTheme,
                  themeMode: themeMode,
                  routerConfig: appRouter,
                  debugShowCheckedModeBanner: false,
                  supportedLocales: const [
                    Locale('en'),
                    Locale('ar'),
                    Locale('es'),
                    Locale('fr'),
                  ],
                  locale: locale,
                  localizationsDelegates: const [
                    AppLocalizations.delegate,
                    GlobalMaterialLocalizations.delegate,
                    GlobalWidgetsLocalizations.delegate,
                    GlobalCupertinoLocalizations.delegate,
                  ],
                );
              },
            );
          },
        ),
      ),
    );
  }
}
