import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/course_model.dart';
import '../../../models/course_progress_model.dart';
import '../../../models/unit_model.dart';
import '../../../services/auth_service.dart';
import '../../../services/course_data_service.dart';
import '../../../services/entitlement_gate.dart';
import '../../../services/spaced_repetition_service.dart';
import '../../../services/subscription_service.dart';
import '../../../services/unit_mastery.dart';
import '../bloc/home_bloc.dart';
import '../bloc/home_event.dart';
import '../bloc/home_state.dart';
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
                  const Icon(
                    Icons.error_outline,
                    size: 48,
                    color: AppColors.error,
                  ),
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
                          AppConstants.buttonBorderRadius,
                        ),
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
      floatingActionButton: hasEnrolledCourses
          ? _buildPracticeFab(context)
          : null,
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
                context,
                state.courses.firstWhere((c) => c.id == courseId),
              );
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
          padding: const EdgeInsets.symmetric(
            horizontal: AppConstants.largePadding,
          ),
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
        _buildReviewExamAndCapstoneCards(
          context,
          state,
          selectedCourse,
          progress,
        ),
        Expanded(
          child: CustomScrollView(
            slivers: [
              SliverPadding(
                padding: const EdgeInsets.symmetric(
                  horizontal: AppConstants.defaultPadding,
                ),
                sliver: SliverList(
                  delegate: SliverChildBuilderDelegate((context, index) {
                    if (index >= selectedCourse.units.length) return null;
                    final unit = selectedCourse.units[index];
                    final isFirst = index == 0;

                    return _buildUnitSection(
                      context: context,
                      course: selectedCourse,
                      unit: unit,
                      unitIndex: index,
                      progress: progress,
                      courseId: selectedCourse.id,
                      completedLessons: completedLessons,
                      isUnlocked:
                          isFirst ||
                          UnitMastery.isUnitUnlocked(
                            course: selectedCourse,
                            unitIndex: index,
                            progress: progress,
                          ),
                      isArabic:
                          Localizations.localeOf(context).languageCode == 'ar',
                    );
                  }, childCount: selectedCourse.units.length),
                ),
              ),
              const SliverToBoxAdapter(child: SizedBox(height: 100)),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildReviewExamAndCapstoneCards(
    BuildContext context,
    HomeLoaded state,
    CourseModel course,
    CourseProgress? progress,
  ) {
    final localizations = AppLocalizations.of(context);
    final courseCompleted = UnitMastery.isCourseCompleted(course, progress);
    final examPassed = progress?.finalExamPassedAt != null;
    return Padding(
      padding: const EdgeInsets.fromLTRB(
        AppConstants.defaultPadding,
        12,
        AppConstants.defaultPadding,
        0,
      ),
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: _ReviewDueCard(
                  courseId: course.id,
                  userId: state.user.id,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: courseCompleted
                      ? () => context.push(AppRoutes.finalExamPath(course.id))
                      : null,
                  icon: Icon(
                    examPassed
                        ? Icons.workspace_premium_rounded
                        : Icons.school_rounded,
                  ),
                  label: Text(
                    localizations.translate(
                      examPassed ? 'final_exam_passed' : 'final_exam',
                    ),
                    style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          // Capstone brief: free in v1 and deliberately not
          // hard-locked. It is recommended after the final exam
          // (the brief itself says so), but any learner may open
          // it at any time, unlike the final exam above.
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: () => context.push(AppRoutes.capstonePath(course.id)),
              icon: const Icon(Icons.rocket_launch_rounded),
              label: Text(
                localizations.translate('capstone_project'),
                style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
              ),
            ),
          ),
          const SizedBox(height: 8),
          // Key-terms glossary: a free reference, like the
          // capstone above, open at any time so learners can look
          // up the English terms used in this track's questions.
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: () => context.push(AppRoutes.glossaryPath(course.id)),
              icon: const Icon(Icons.menu_book_rounded),
              label: Text(
                localizations.translate('glossary'),
                style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCourseTabs(BuildContext context, HomeLoaded state) {
    return Container(
      height: 60,
      decoration: BoxDecoration(
        color: AppColors.backgroundLight,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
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
                  context.read<HomeBloc>().add(
                    HomeCourseSelectedEvent(course.id),
                  );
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
                      ? AppColors.primary.withValues(alpha: 0.1)
                      : AppColors.surfaceLight,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(
                    color: isSelected
                        ? AppColors.primary
                        : isEnrolled
                        ? AppColors.primary.withValues(alpha: 0.3)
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
    required CourseModel course,
    required UnitModel unit,
    required int unitIndex,
    required CourseProgress? progress,
    required String courseId,
    required List<String> completedLessons,
    required bool isUnlocked,
    required bool isArabic,
  }) {
    final localizations = AppLocalizations.of(context);
    final previousUnit = unitIndex > 0 ? course.units[unitIndex - 1] : null;
    final remaining = previousUnit == null
        ? 0
        : UnitMastery.lessonsRemainingInUnit(previousUnit, progress);
    final accuracy = previousUnit == null
        ? 0
        : (UnitMastery.unitAccuracy(previousUnit, progress) * 100).round();
    final lockMessage = remaining > 0
        ? localizations.translate(
            'unit_locked_lessons',
            params: {'count': remaining.toString()},
          )
        : localizations.translate(
            'unit_locked_mastery',
            params: {'accuracy': accuracy.toString()},
          );
    final checkpointPassed =
        progress?.checkpointPassedUnits.contains(unit.id) ?? false;
    final unitCompleted = UnitMastery.isUnitCompleted(unit, progress);

    return Column(
      children: [
        _buildUnitHeader(unit, isArabic: isArabic),
        const SizedBox(height: 16),
        if (isUnlocked) ...[
          ..._buildLessonNodes(
            context: context,
            unit: unit,
            courseId: courseId,
            completedLessons: completedLessons,
          ),
          const SizedBox(height: 8),
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: unitCompleted || checkpointPassed
                  ? () => context.push(
                      AppRoutes.checkpointPath(courseId, unit.id),
                    )
                  : null,
              icon: Icon(
                checkpointPassed
                    ? Icons.check_circle_rounded
                    : Icons.flag_rounded,
              ),
              label: Text(
                localizations.translate(
                  checkpointPassed ? 'checkpoint_passed' : 'take_checkpoint',
                ),
                style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
              ),
            ),
          ),
          const SizedBox(height: 24),
        ] else
          Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 24),
            padding: const EdgeInsets.all(AppConstants.defaultPadding),
            decoration: BoxDecoration(
              color: AppColors.surfaceLight,
              borderRadius: BorderRadius.circular(
                AppConstants.defaultBorderRadius,
              ),
              border: Border.all(color: AppColors.borderLight),
            ),
            child: Row(
              children: [
                const Icon(
                  Icons.lock_outline_rounded,
                  color: AppColors.textSecondaryLight,
                ),
                const SizedBox(width: AppConstants.mediumPadding),
                Expanded(
                  child: Text(
                    lockMessage,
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
        color: AppColors.primary.withValues(alpha: 0.1),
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
      final isCurrent =
          !isCompleted &&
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
          CustomPaint(size: const Size(4, 32), painter: _DashedLinePainter()),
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

        final completedLessons =
            state
                .user
                .enrolledCourses[state.selectedLanguage]
                ?.completedLessons ??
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
                borderRadius: BorderRadius.circular(
                  AppConstants.buttonBorderRadius,
                ),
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

/// Spaced-repetition entry point showing how many questions are due
/// for the selected course. Review is free in v1; only in a later
/// monetized build are non-Pro users routed to the paywall.
class _ReviewDueCard extends StatefulWidget {
  final String courseId;
  final String userId;

  const _ReviewDueCard({required this.courseId, required this.userId});

  @override
  State<_ReviewDueCard> createState() => _ReviewDueCardState();
}

class _ReviewDueCardState extends State<_ReviewDueCard> {
  int? _dueCount;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void didUpdateWidget(_ReviewDueCard oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.courseId != widget.courseId ||
        oldWidget.userId != widget.userId) {
      _load();
    }
  }

  Future<void> _load() async {
    try {
      final count = await SpacedRepetitionService().dueCount(
        widget.courseId,
        userId: widget.userId,
      );
      if (mounted) setState(() => _dueCount = count);
    } catch (_) {
      if (mounted) setState(() => _dueCount = 0);
    }
  }

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final isPro = context.read<SubscriptionService>().isPro;
    final due = _dueCount ?? 0;
    return OutlinedButton.icon(
      onPressed: () async {
        if (!EntitlementGate.canAccessReview(isPro: isPro)) {
          await context.push(AppRoutes.paywall);
        } else {
          await context.push(AppRoutes.reviewPath(widget.courseId));
        }
        await _load();
      },
      icon: Badge(
        isLabelVisible: due > 0,
        label: Text('$due'),
        child: const Icon(Icons.replay_rounded),
      ),
      label: Text(
        localizations.translate(
          due > 0 ? 'review_due' : 'review',
          params: {'count': due.toString()},
        ),
        style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
      ),
    );
  }
}
