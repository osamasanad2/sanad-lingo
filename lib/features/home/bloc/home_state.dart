import '../../../models/course_model.dart';
import '../../../models/user_model.dart';

abstract class HomeState {}

class HomeInitial extends HomeState {}

class HomeLoading extends HomeState {}

class HomeLoaded extends HomeState {
  final List<CourseModel> courses;
  final UserModel user;
  final String selectedLanguage;

  HomeLoaded({
    required this.courses,
    required this.user,
    required this.selectedLanguage,
  });
}

class HomeError extends HomeState {
  final String message;

  HomeError(this.message);
}

class HomeCourseSelected extends HomeState {
  final CourseModel course;

  HomeCourseSelected(this.course);
}
