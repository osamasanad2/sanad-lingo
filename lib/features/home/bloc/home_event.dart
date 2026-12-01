abstract class HomeEvent {}

class HomeLoadRequested extends HomeEvent {}

class HomeCourseEnrolled extends HomeEvent {
  final String courseId;

  HomeCourseEnrolled(this.courseId);
}

class HomeCourseSelectedEvent extends HomeEvent {
  final String courseId;

  HomeCourseSelectedEvent(this.courseId);
}

class HomeLanguageChanged extends HomeEvent {
  final String languageCode;

  HomeLanguageChanged(this.languageCode);
}

class HomeRefreshRequested extends HomeEvent {}
