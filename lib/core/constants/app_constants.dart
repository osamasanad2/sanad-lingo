import 'package:flutter/material.dart';

class AppConstants {
  AppConstants._();

  /// Owner decision (2026-12-26): v1 launches fully free on Google
  /// Play to validate retention. While this is false, every unit,
  /// question bank, spaced-repetition review, checkpoint, final exam
  /// and certificate record is free; hearts/session caps do not act
  /// as paywalls; paywall/shop purchase UI is hidden; and RevenueCat
  /// stays dormant (never configured). Learning-based unit-mastery
  /// gating still applies. Enable only in a post-v1 monetization
  /// build with `--dart-define=MONETIZATION_ENABLED=true` after store
  /// products, RevenueCat, bank/tax setup and sandbox testing exist.
  static const bool monetizationEnabled = bool.fromEnvironment(
    'MONETIZATION_ENABLED',
    defaultValue: false,
  );

  static const int maxHearts = 5;
  static const int heartRegenerationMinutes = 30;
  static const int xpPerQuestion = 10;
  static const int xpBonusStreak = 5;
  static const int xpPerfectScore = 50;
  static const int xpDailyChallenge = 100;
  static const int xpPerLevel = 100;
  static const int startingGems = 500;
  static const int heartRefillCost = 350;
  static const int streakFreezeCost = 200;
  static const int maxDailyLessons = 10;
  static const int questionsPerLesson = 10;

  /// Questions presented in one mastery session sampled from a lesson pool.
  static const int masterySessionSize = 12;

  /// Mastery sessions a free user may start per day. Pro is unlimited.
  static const int freeDailyMasterySessions = 3;
  static const int timePerQuestionSeconds = 30;
  static const int leaderboardTopCount = 50;
  static const int leaderboardRefreshSeconds = 60;
  static const int maxUsernameLength = 20;
  static const int minPasswordLength = 6;
  static const int otpLength = 6;
  static const Duration animationDuration = Duration(milliseconds: 300);
  static const Duration shortAnimationDuration = Duration(milliseconds: 150);
  static const Duration longAnimationDuration = Duration(milliseconds: 500);
  static const Duration splashDuration = Duration(seconds: 2);
  static const Duration debounceDuration = Duration(milliseconds: 500);
  static const int maxRetryAttempts = 3;
  static const Duration cacheExpiry = Duration(hours: 24);
  static const int maxImageWidth = 1024;
  static const int maxImageHeight = 1024;
  static const double defaultBorderRadius = 16.0;
  static const double buttonBorderRadius = 16.0;
  static const double cardBorderRadius = 16.0;
  static const double dialogBorderRadius = 24.0;
  static const double defaultPadding = 16.0;
  static const double smallPadding = 8.0;
  static const double mediumPadding = 12.0;
  static const double largePadding = 24.0;
  static const double defaultElevation = 0.0;
  static const double cardElevation = 2.0;
  static const double buttonHeight = 54.0;
  static const double buttonWidth = double.infinity;
  static const double iconSize = 24.0;
  static const double smallIconSize = 16.0;
  static const double largeIconSize = 32.0;
  static const double avatarSize = 80.0;

  static const String appName = 'SanadLingo';
  static const String appTagline = 'Learn to code, the fun way!';
  static const String defaultLanguage = 'en';
  static const String supportedLanguageAr = 'ar';
  static const String supportedLanguageEn = 'en';

  static const List<String> supportedLocales = ['en', 'ar', 'es', 'fr'];
  static const List<Locale> supportedLocaleObjects = [
    Locale('en', ''),
    Locale('ar', ''),
    Locale('es', ''),
    Locale('fr', ''),
  ];

  static const String fontFamilyPrimary = 'Nunito';
  static const String fontFamilyCode = 'IBMPlexMono';

  static const String hiveBoxName = 'sanad_lingo_box';
  static const String settingsBoxName = 'settings_box';
  static const String cacheBoxName = 'cache_box';
  static const String userBoxName = 'user_box';

  static const String tokenKey = 'auth_token';
  static const String userIdKey = 'user_id';
  static const String languageKey = 'language';
  static const String themeKey = 'theme_mode';
  static const String onboardingKey = 'onboarding_completed';
  static const String notificationsKey = 'notifications_enabled';
  static const String soundKey = 'sound_enabled';
  static const String musicKey = 'music_enabled';

  static const String courseTableName = 'courses';
  static const String lessonTableName = 'lessons';
  static const String questionTableName = 'questions';
  static const String progressTableName = 'progress';
  static const String userProgressTableName = 'user_progress';
}
