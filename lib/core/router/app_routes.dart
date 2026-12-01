class AppRoutes {
  AppRoutes._();

  static const String splash = '/';
  static const String onboarding = '/onboarding';
  static const String login = '/login';
  static const String register = '/register';
  static const String home = '/home';
  static const String leaderboard = '/leaderboard';
  static const String shop = '/shop';
  static const String profile = '/profile';
  static const String lesson = '/lesson/:courseId/:lessonId';
  static const String quiz = '/quiz/:courseId/:lessonId';

  static String lessonPath(String courseId, String lessonId) =>
      '/lesson/$courseId/$lessonId';
  static String quizPath(String courseId, String lessonId) =>
      '/quiz/$courseId/$lessonId';
}
