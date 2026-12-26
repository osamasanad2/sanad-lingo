import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../models/course_model.dart';
import '../../../models/course_progress_model.dart';
import '../../../services/auth_service.dart';
import '../../../services/course_data_service.dart';
import 'home_event.dart';
import 'home_state.dart';

class HomeBloc extends Bloc<HomeEvent, HomeState> {
  final CourseDataService _courseDataService;
  final AuthService _authService;

  String _selectedLanguage = 'python';
  List<CourseModel> _courses = [];

  HomeBloc({
    required CourseDataService courseDataService,
    required AuthService authService,
  }) : _courseDataService = courseDataService,
       _authService = authService,
       super(HomeInitial()) {
    on<HomeLoadRequested>(_onLoadRequested);
    on<HomeCourseEnrolled>(_onCourseEnrolled);
    on<HomeCourseSelectedEvent>(_onCourseSelected);
    on<HomeLanguageChanged>(_onLanguageChanged);
    on<HomeRefreshRequested>(_onRefreshRequested);
  }

  Future<void> _onLoadRequested(
    HomeLoadRequested event,
    Emitter<HomeState> emit,
  ) async {
    emit(HomeLoading());
    try {
      var user = _authService.currentUser;
      if (user == null) {
        emit(HomeError('User not authenticated'));
        return;
      }

      final availableCourseIds = await _courseDataService.getAvailableCourses();
      final courses = <CourseModel>[];
      for (final id in availableCourseIds) {
        final course = await _courseDataService.loadCourse(id);
        courses.add(course);
      }
      _courses = courses;

      if (user.enrolledCourses.isNotEmpty) {
        _selectedLanguage = user.enrolledCourses.keys.first;
      }

      emit(
        HomeLoaded(
          courses: _courses,
          user: user,
          selectedLanguage: _selectedLanguage,
        ),
      );
    } catch (e) {
      emit(HomeError(e.toString()));
    }
  }

  Future<void> _onCourseEnrolled(
    HomeCourseEnrolled event,
    Emitter<HomeState> emit,
  ) async {
    if (state is! HomeLoaded) return;
    final currentState = state as HomeLoaded;

    try {
      final user = _authService.currentUser;
      if (user == null) return;

      final newEnrolled = Map<String, CourseProgress>.from(
        user.enrolledCourses,
      );
      newEnrolled[event.courseId] = CourseProgress(
        progress: 0.0,
        unlockedUnits: [],
        completedLessons: [],
        crowns: 0,
        startedAt: DateTime.now(),
        lastAccessed: DateTime.now(),
      );

      final updatedUser = user.copyWith(enrolledCourses: newEnrolled);
      await _authService.saveCurrentUser(updatedUser);

      _selectedLanguage = event.courseId;

      emit(
        HomeLoaded(
          courses: currentState.courses,
          user: updatedUser,
          selectedLanguage: _selectedLanguage,
        ),
      );
    } catch (e) {
      emit(HomeError(e.toString()));
    }
  }

  Future<void> _onCourseSelected(
    HomeCourseSelectedEvent event,
    Emitter<HomeState> emit,
  ) async {
    _selectedLanguage = event.courseId;
    if (state is HomeLoaded) {
      final currentState = state as HomeLoaded;
      emit(
        HomeLoaded(
          courses: currentState.courses,
          user: currentState.user,
          selectedLanguage: _selectedLanguage,
        ),
      );
    }
  }

  Future<void> _onLanguageChanged(
    HomeLanguageChanged event,
    Emitter<HomeState> emit,
  ) async {
    _selectedLanguage = event.languageCode;
    if (state is HomeLoaded) {
      final currentState = state as HomeLoaded;
      emit(
        HomeLoaded(
          courses: currentState.courses,
          user: currentState.user,
          selectedLanguage: _selectedLanguage,
        ),
      );
    }
  }

  Future<void> _onRefreshRequested(
    HomeRefreshRequested event,
    Emitter<HomeState> emit,
  ) async {
    add(HomeLoadRequested());
  }
}
