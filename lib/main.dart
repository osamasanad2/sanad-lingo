import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import 'config/theme/app_theme.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_localizations.dart';
import 'features/auth/bloc/auth_bloc.dart';
import 'services/auth_service.dart';
import 'services/course_data_service.dart';
import 'services/firestore_service.dart';
import 'services/audio_service.dart';
import 'services/settings_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  try {
    await Firebase.initializeApp();
  } catch (_) {
    debugPrint('Firebase is not configured; running in local demo mode.');
  }
  await Hive.initFlutter();
  await AudioService().init();

  final settingsService = SettingsService();
  await settingsService.init();

  final authService = AuthService();
  final firestoreService = FirestoreService();
  final courseDataService = CourseDataService();

  runApp(SanadLingoApp(
    settingsService: settingsService,
    authService: authService,
    firestoreService: firestoreService,
    courseDataService: courseDataService,
  ));
}

class SanadLingoApp extends StatelessWidget {
  final SettingsService settingsService;
  final AuthService authService;
  final FirestoreService firestoreService;
  final CourseDataService courseDataService;

  const SanadLingoApp({
    super.key,
    required this.settingsService,
    required this.authService,
    required this.firestoreService,
    required this.courseDataService,
  });

  @override
  Widget build(BuildContext context) {
    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider.value(value: authService),
        RepositoryProvider.value(value: firestoreService),
        RepositoryProvider.value(value: courseDataService),
        RepositoryProvider.value(value: settingsService),
      ],
      child: BlocProvider(
        create: (_) => AuthBloc(
          authService: authService,
        )..add(AuthStarted()),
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
                  supportedLocales: const [Locale('en'), Locale('ar')],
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
