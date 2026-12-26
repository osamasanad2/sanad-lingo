class AppRoutes {
  AppRoutes._();

  static const String splash = '/';
  static const String onboarding = '/onboarding';
  static const String login = '/login';
  static const String register = '/register';
  static const String home = '/home';
  static const String playground = '/playground';
  static const String leaderboard = '/leaderboard';
  static const String shop = '/shop';
  static const String profile = '/profile';
  static const String paywall = '/paywall';
  static const String certificate = '/certificate';
  static const String lesson = '/lesson/:courseId/:lessonId';
  static const String quiz = '/quiz/:courseId/:lessonId';
  static const String review = '/review/:courseId';
  static const String checkpoint = '/checkpoint/:courseId/:unitId';
  static const String finalExam = '/final-exam/:courseId';
  static const String capstone = '/capstone/:courseId';
  static const String glossary = '/glossary/:courseId';

  static String lessonPath(String courseId, String lessonId) =>
      '/lesson/$courseId/$lessonId';
  static String quizPath(String courseId, String lessonId) =>
      '/quiz/$courseId/$lessonId';
  static String reviewPath(String courseId) => '/review/$courseId';
  static String checkpointPath(String courseId, String unitId) =>
      '/checkpoint/$courseId/$unitId';
  static String finalExamPath(String courseId) => '/final-exam/$courseId';
  static String capstonePath(String courseId) => '/capstone/$courseId';
  static String glossaryPath(String courseId) => '/glossary/$courseId';
}
