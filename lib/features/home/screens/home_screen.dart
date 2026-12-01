import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../core/utils/helpers.dart';
import '../../../models/course_model.dart';
import '../../../models/enums.dart';
import '../../../services/auth_service.dart';
import '../../../services/course_data_service.dart';
import '../bloc/home_bloc.dart';
import '../bloc/home_event.dart';
import '../bloc/home_state.dart';
import '../widgets/course_card_widget.dart';
import '../widgets/course_selection_grid.dart';
import '../widgets/lesson_node_widget.dart';
import '../widgets/top_bar_widget.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (context) => HomeBloc(
        courseDataService: context.read<CourseDataService>(),
        authService: context.read<AuthService>(),
      )..add(HomeLoadRequested()),
      child: const HomeView(),
    );
  }
}

class HomeView extends StatelessWidget {
  const HomeView({super.key});

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    return BlocBuilder<HomeBloc, HomeState>(
      builder: (context, state) {
        if (state is HomeLoading) {
          return const Scaffold(
            backgroundColor: AppColors.backgroundLight,
            body: Center(
              child: CircularProgressIndicator(color: AppColors.primary),
            ),
          );
        }

        if (state is HomeError) {
          return Scaffold(
            backgroundColor: AppColors.backgroundLight,
            body: Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error_outline,
                      size: 48, color: AppColors.error),
                  const SizedBox(height: 16),
                  Text(
                    state.message,
                    style: GoogleFonts.nunito(
                      fontSize: 16,
                      color: AppColors.textSecondaryLight,
                    ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () =>
                        context.read<HomeBloc>().add(HomeLoadRequested()),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: AppColors.primary,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(
                            AppConstants.buttonBorderRadius),
                      ),
                    ),
                    child: Text(
                      localizations.translate('retry'),
                      style: GoogleFonts.nunito(
                        color: Colors.white,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          );
        }

        if (state is HomeLoaded) {
          return _buildLoadedHome(context, state);
        }

        return const SizedBox.shrink();
      },
    );
  }

  Widget _buildLoadedHome(BuildContext context, HomeLoaded state) {
    final enrolledCourses = state.user.enrolledCourses;
    final hasEnrolledCourses = enrolledCourses.isNotEmpty;

    return Scaffold(
      backgroundColor: AppColors.surfaceLight,
      body: Column(
        children: [
          TopBarWidget(
            avatarUrl: state.user.photoURL ?? '',
            xpToday: state.user.totalXP,
            gems: state.user.gems,
            hearts: state.user.hearts,
            streak: state.user.currentStreak,
          ),
          Expanded(
            child: hasEnrolledCourses
                ? _buildLearningPath(context, state)
                : _buildCourseSelection(context, state),
          ),
        ],
      ),
      floatingActionButton:
          hasEnrolledCourses ? _buildPracticeFab(context) : null,
    );
  }

  Widget _buildCourseSelection(BuildContext context, HomeLoaded state) {
    final localizations = AppLocalizations.of(context);

    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const SizedBox(height: 16),
          Text(
            localizations.translate('choose_language'),
            style: GoogleFonts.nunito(
              fontSize: 28,
              fontWeight: FontWeight.w800,
              color: AppColors.textPrimaryLight,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            localizations.translate('home_subtitle'),
            style: GoogleFonts.nunito(
              fontSize: 16,
              color: AppColors.textSecondaryLight,
            ),
          ),
          const SizedBox(height: 24),
          CourseSelectionGrid(
            availableCourses: state.courses,
            onCourseSelected: (courseId) {
              _showEnrollDialog(
                  context, state.courses.firstWhere((c) => c.id == courseId));
            },
          ),
        ],
      ),
    );
  }

  Widget _buildLearningPath(BuildContext context, HomeLoaded state) {
    final selectedCourse = state.courses.firstWhere(
      (c) => c.id == state.selectedLanguage,
      orElse: () => state.courses.first,
    );

    final progress = state.user.enrolledCourses[state.selectedLanguage];
    final completedLessons = progress?.completedLessons ?? [];

    if (selectedCourse.units.isEmpty) {
      return Center(
        child: Padding(
          padding:
              const EdgeInsets.symmetric(horizontal: AppConstants.largePadding),
          child: Text(
            'This course is not available yet. Please choose another language or check back later.',
            style: GoogleFonts.nunito(
              fontSize: 16,
              color: AppColors.textSecondaryLight,
            ),
            textAlign: TextAlign.center,
          ),
        ),
      );
    }

    return Column(
      children: [
        _buildCourseTabs(context, state),
        Expanded(
          child: CustomScrollView(
            slivers: [
              SliverPadding(
                padding: const EdgeInsets.symmetric(
                  horizontal: AppConstants.defaultPadding,
                ),
                sliver: SliverList(
                  delegate: SliverChildBuilderDelegate(
                    (context, index) {
                      if (index >= selectedCourse.units.length) return null;
                      final unit = selectedCourse.units[index];
                      final isFirst = index == 0;
                      final isLast = index == selectedCourse.units.length - 1;

                      return _buildUnitSection(
                        context: context,
                        unit: unit,
                        courseId: selectedCourse.id,
                        completedLessons: completedLessons,
                        isUnlocked: isFirst ||
                            (progress?.crowns ?? 0) >= unit.requiredCrowns,
                        earnedCrowns: progress?.crowns ?? 0,
                        isArabic:
                            Localizations.localeOf(context).languageCode ==
                                'ar',
                      );
                    },
                    childCount: selectedCourse.units.length,
                  ),
                ),
              ),
              const SliverToBoxAdapter(
                child: SizedBox(height: 100),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildCourseTabs(BuildContext context, HomeLoaded state) {
    return Container(
      height: 60,
      decoration: BoxDecoration(
        color: AppColors.backgroundLight,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: ListView.builder(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        itemCount: state.courses.length,
        itemBuilder: (context, index) {
          final course = state.courses[index];
          final isSelected = course.id == state.selectedLanguage;
          final isEnrolled = state.user.enrolledCourses.containsKey(course.id);

          return Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: GestureDetector(
              onTap: () {
                if (isEnrolled) {
                  context
                      .read<HomeBloc>()
                      .add(HomeCourseSelectedEvent(course.id));
                } else {
                  _showEnrollDialog(context, course);
                }
              },
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 16),
                decoration: BoxDecoration(
                  color: isSelected
                      ? AppColors.primary
                      : isEnrolled
                          ? AppColors.primary.withOpacity(0.1)
                          : AppColors.surfaceLight,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(
                    color: isSelected
                        ? AppColors.primary
                        : isEnrolled
                            ? AppColors.primary.withOpacity(0.3)
                            : AppColors.dividerLight,
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    SvgPicture.asset(
                      'assets/images/icons/${course.id}.svg',
                      width: 18,
                      height: 18,
                    ),
                    const SizedBox(width: 6),
                    Text(
                      course.name,
                      style: GoogleFonts.nunito(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        color: isSelected
                            ? Colors.white
                            : isEnrolled
                                ? AppColors.primary
                                : AppColors.textSecondaryLight,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildUnitSection({
    required BuildContext context,
    required dynamic unit,
    required String courseId,
    required List<String> completedLessons,
    required bool isUnlocked,
    required int earnedCrowns,
    required bool isArabic,
  }) {
    return Column(
      children: [
        _buildUnitHeader(unit, isArabic: isArabic),
        const SizedBox(height: 16),
        if (isUnlocked)
          ..._buildLessonNodes(
            context: context,
            unit: unit,
            courseId: courseId,
            completedLessons: completedLessons,
          )
        else
          Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 24),
            padding: const EdgeInsets.all(AppConstants.defaultPadding),
            decoration: BoxDecoration(
              color: AppColors.surfaceLight,
              borderRadius:
                  BorderRadius.circular(AppConstants.defaultBorderRadius),
              border: Border.all(color: AppColors.borderLight),
            ),
            child: Row(
              children: [
                const Icon(Icons.lock_outline_rounded,
                    color: AppColors.textSecondaryLight),
                const SizedBox(width: AppConstants.mediumPadding),
                Expanded(
                  child: Text(
                    AppLocalizations.of(context).translate(
                      'more_crowns_to_unlock',
                      params: {
                        'count': (unit.requiredCrowns - earnedCrowns)
                            .clamp(0, unit.requiredCrowns)
                            .toString(),
                      },
                    ),
                    style: GoogleFonts.nunito(
                      fontWeight: FontWeight.w700,
                      color: AppColors.textSecondaryLight,
                    ),
                  ),
                ),
                const Icon(Icons.emoji_events_rounded, color: AppColors.crown),
              ],
            ),
          ),
      ],
    );
  }

  Widget _buildUnitHeader(dynamic unit, {required bool isArabic}) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(
        horizontal: AppConstants.defaultPadding,
        vertical: 12,
      ),
      decoration: BoxDecoration(
        color: AppColors.primary.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              color: AppColors.primary,
              borderRadius: BorderRadius.circular(10),
            ),
            child: const Icon(
              Icons.star_rounded,
              color: Colors.white,
              size: 20,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  isArabic ? unit.nameAr ?? unit.name : unit.name,
                  style: GoogleFonts.nunito(
                    fontSize: 16,
                    fontWeight: FontWeight.w800,
                    color: AppColors.textPrimaryLight,
                  ),
                ),
                Text(
                  isArabic
                      ? unit.descriptionAr ?? unit.description
                      : unit.description,
                  style: GoogleFonts.nunito(
                    fontSize: 12,
                    color: AppColors.textSecondaryLight,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  List<Widget> _buildLessonNodes({
    required BuildContext context,
    required dynamic unit,
    required String courseId,
    required List<String> completedLessons,
  }) {
    final nodes = <Widget>[];
    final lessons = unit.lessons;
    final isArabic = Localizations.localeOf(context).languageCode == 'ar';

    for (int i = 0; i < lessons.length; i++) {
      final lesson = lessons[i];
      final isCompleted = completedLessons.contains(lesson.id);
      final isCurrent = !isCompleted &&
          _isLessonAvailable(
            lessons: lessons,
            index: i,
            completedLessons: completedLessons,
          );
      final isLocked = !isCompleted && !isCurrent;

      nodes.add(
        LessonNodeWidget(
          lessonName: isArabic ? lesson.nameAr ?? lesson.name : lesson.name,
          isCompleted: isCompleted,
          isCurrent: isCurrent,
          isLocked: isLocked,
          onTap: () {
            if (isCompleted || isCurrent) {
              context.push(AppRoutes.lessonPath(courseId, lesson.id));
            }
          },
        ),
      );

      if (i < lessons.length - 1) {
        nodes.add(
          CustomPaint(
            size: const Size(4, 32),
            painter: _DashedLinePainter(),
          ),
        );
      }
    }

    return nodes;
  }

  bool _isLessonAvailable({
    required List lessons,
    required int index,
    required List<String> completedLessons,
  }) {
    if (index == 0) return true;
    return completedLessons.contains(lessons[index - 1].id);
  }

  Widget _buildPracticeFab(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    return FloatingActionButton.extended(
      onPressed: () {
        final state = context.read<HomeBloc>().state;
        if (state is! HomeLoaded || state.courses.isEmpty) return;

        final course = state.courses.firstWhere(
          (item) => item.id == state.selectedLanguage,
          orElse: () => state.courses.first,
        );
        final lessons = course.units.expand((unit) => unit.lessons).toList();
        if (lessons.isEmpty) return;

        final completedLessons = state.user
                .enrolledCourses[state.selectedLanguage]?.completedLessons ??
            [];
        final lesson = lessons.firstWhere(
          (item) => !completedLessons.contains(item.id),
          orElse: () => lessons.first,
        );
        context.push(AppRoutes.lessonPath(course.id, lesson.id));
      },
      backgroundColor: AppColors.secondary,
      icon: const Icon(Icons.replay_rounded, color: Colors.white),
      label: Text(
        localizations.translate('practice'),
        style: GoogleFonts.nunito(
          fontSize: 16,
          fontWeight: FontWeight.w800,
          color: Colors.white,
        ),
      ),
    );
  }

  void _showEnrollDialog(BuildContext context, CourseModel course) {
    final homeBloc = context.read<HomeBloc>();

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppConstants.dialogBorderRadius),
        ),
        title: Row(
          children: [
            SvgPicture.asset(
              'assets/images/icons/${course.id}.svg',
              width: 32,
              height: 32,
            ),
            const SizedBox(width: 12),
            Text(
              course.name,
              style: GoogleFonts.nunito(
                fontSize: 20,
                fontWeight: FontWeight.w800,
              ),
            ),
          ],
        ),
        content: Text(
          'Start learning ${course.name}?',
          style: GoogleFonts.nunito(
            fontSize: 16,
            color: AppColors.textSecondaryLight,
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(
              'Cancel',
              style: GoogleFonts.nunito(
                fontWeight: FontWeight.w700,
                color: AppColors.textSecondaryLight,
              ),
            ),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              homeBloc.add(HomeCourseEnrolled(course.id));
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.primary,
              shape: RoundedRectangleBorder(
                borderRadius:
                    BorderRadius.circular(AppConstants.buttonBorderRadius),
              ),
            ),
            child: Text(
              'Start',
              style: GoogleFonts.nunito(
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _DashedLinePainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = AppColors.dividerLight
      ..strokeWidth = 2
      ..style = PaintingStyle.stroke;

    const dashHeight = 4.0;
    const gapHeight = 4.0;
    double startY = 0;

    while (startY < size.height) {
      canvas.drawLine(
        Offset(size.width / 2, startY),
        Offset(size.width / 2, startY + dashHeight),
        paint,
      );
      startY += dashHeight + gapHeight;
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
