import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/lesson_model.dart';
import '../../../services/course_data_service.dart';

class LessonScreen extends StatefulWidget {
  final String courseId;
  final String lessonId;

  const LessonScreen({
    super.key,
    required this.courseId,
    required this.lessonId,
  });

  @override
  State<LessonScreen> createState() => _LessonScreenState();
}

class _LessonScreenState extends State<LessonScreen> {
  LessonModel? _lesson;
  bool _isLoading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadLesson();
  }

  Future<void> _loadLesson() async {
    try {
      final courseDataService = CourseDataService();
      final course = await courseDataService.loadCourse(widget.courseId);

      LessonModel? lesson;
      for (final unit in course.units) {
        for (final l in unit.lessons) {
          if (l.id == widget.lessonId) {
            lesson = l;
            break;
          }
        }
        if (lesson != null) break;
      }

      if (mounted) {
        setState(() {
          _lesson = lesson;
          _isLoading = false;
          if (lesson == null) {
            _error = 'Lesson not found.';
          }
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to load lesson.';
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      body: SafeArea(
        child: _isLoading
            ? const Center(
                child: CircularProgressIndicator(color: AppColors.primary),
              )
            : _error != null
            ? _buildError()
            : _buildContent(),
      ),
    );
  }

  Widget _buildError() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppConstants.largePadding),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: AppColors.error),
            const SizedBox(height: AppConstants.defaultPadding),
            Text(
              _error!,
              style: GoogleFonts.nunito(
                fontSize: 18,
                fontWeight: FontWeight.w600,
                color: AppColors.textPrimaryLight,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: AppConstants.largePadding),
            ElevatedButton(
              onPressed: () => context.pop(),
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(
                    AppConstants.buttonBorderRadius,
                  ),
                ),
                minimumSize: const Size(
                  double.infinity,
                  AppConstants.buttonHeight,
                ),
              ),
              child: Text(
                'Go Back',
                style: GoogleFonts.nunito(
                  fontSize: 16,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildContent() {
    final lesson = _lesson!;
    final localizations = AppLocalizations.of(context);
    final isArabic = Localizations.localeOf(context).languageCode == 'ar';
    final lessonName = isArabic ? lesson.nameAr ?? lesson.name : lesson.name;
    final introduction = isArabic
        ? lesson.introductionAr ?? lesson.introduction
        : lesson.introduction;
    final keyTakeaway = isArabic
        ? lesson.keyTakeawayAr ?? lesson.keyTakeaway
        : lesson.keyTakeaway;
    // The chip below shows the full practice pool; a single session
    // samples at most AppConstants.masterySessionSize of those questions.
    final sessionQuestions =
        lesson.questions.length < AppConstants.masterySessionSize
        ? lesson.questions.length
        : AppConstants.masterySessionSize;
    final estimatedMinutes = ((sessionQuestions + 2) ~/ 3).clamp(2, 8);

    return Padding(
      padding: const EdgeInsets.all(AppConstants.largePadding),
      child: Column(
        children: [
          Row(
            children: [
              IconButton(
                onPressed: () => context.pop(),
                icon: const Icon(Icons.close_rounded),
                tooltip: localizations.translate('close'),
              ),
              const Spacer(),
              Text(
                localizations.translate('learning_mission').toUpperCase(),
                style: GoogleFonts.nunito(
                  fontSize: 12,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.2,
                  color: AppColors.textSecondaryLight,
                ),
              ),
            ],
          ),
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.symmetric(
                horizontal: AppConstants.smallPadding,
              ),
              child: Column(
                children: [
                  const SizedBox(height: AppConstants.mediumPadding),
                  TweenAnimationBuilder<double>(
                    tween: Tween(begin: 0.75, end: 1),
                    duration: const Duration(milliseconds: 550),
                    curve: Curves.easeOutBack,
                    builder: (context, scale, child) =>
                        Transform.scale(scale: scale, child: child),
                    child: Container(
                      width: 92,
                      height: 92,
                      decoration: BoxDecoration(
                        color: AppColors.primary.withValues(alpha: 0.12),
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(
                        Icons.auto_awesome_rounded,
                        size: 46,
                        color: AppColors.primary,
                      ),
                    ),
                  ),
                  const SizedBox(height: AppConstants.defaultPadding),
                  Text(
                    lessonName,
                    style: GoogleFonts.nunito(
                      fontSize: 30,
                      fontWeight: FontWeight.w800,
                      color: AppColors.textPrimaryLight,
                    ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: AppConstants.defaultPadding),
                  if (introduction != null)
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(
                        AppConstants.defaultPadding,
                      ),
                      decoration: BoxDecoration(
                        color: AppColors.secondary.withValues(alpha: 0.08),
                        borderRadius: BorderRadius.circular(
                          AppConstants.defaultBorderRadius,
                        ),
                        border: Border.all(
                          color: AppColors.secondary.withValues(alpha: 0.18),
                        ),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            localizations.translate('learning_mission'),
                            style: GoogleFonts.nunito(
                              fontSize: 13,
                              fontWeight: FontWeight.w800,
                              color: AppColors.secondaryDark,
                            ),
                          ),
                          const SizedBox(height: AppConstants.smallPadding),
                          Text(
                            introduction,
                            style: GoogleFonts.nunito(
                              fontSize: 15,
                              height: 1.45,
                              color: AppColors.textPrimaryLight,
                            ),
                            textAlign: isArabic
                                ? TextAlign.right
                                : TextAlign.left,
                          ),
                        ],
                      ),
                    ),
                  if (lesson.exampleCode != null) ...[
                    const SizedBox(height: AppConstants.mediumPadding),
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(
                        AppConstants.defaultPadding,
                      ),
                      decoration: BoxDecoration(
                        color: const Color(0xFF131F24),
                        borderRadius: BorderRadius.circular(
                          AppConstants.defaultBorderRadius,
                        ),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            localizations.translate('sample_code'),
                            style: GoogleFonts.nunito(
                              fontSize: 12,
                              fontWeight: FontWeight.w700,
                              color: Colors.white70,
                            ),
                          ),
                          const SizedBox(height: AppConstants.smallPadding),
                          SelectableText(
                            lesson.exampleCode!,
                            style: const TextStyle(
                              fontFamily: AppConstants.fontFamilyCode,
                              fontSize: 14,
                              height: 1.5,
                              color: Color(0xFFA8E6A3),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                  if (keyTakeaway != null) ...[
                    const SizedBox(height: AppConstants.mediumPadding),
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(
                        AppConstants.defaultPadding,
                      ),
                      decoration: BoxDecoration(
                        color: AppColors.accent.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(
                          AppConstants.defaultBorderRadius,
                        ),
                      ),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Icon(
                            Icons.lightbulb_rounded,
                            color: AppColors.accentDark,
                          ),
                          const SizedBox(width: AppConstants.smallPadding),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  localizations.translate('key_takeaway'),
                                  style: GoogleFonts.nunito(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w800,
                                    color: AppColors.accentDark,
                                  ),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  keyTakeaway,
                                  style: GoogleFonts.nunito(
                                    fontSize: 14,
                                    height: 1.4,
                                    color: AppColors.textPrimaryLight,
                                  ),
                                  textAlign: isArabic
                                      ? TextAlign.right
                                      : TextAlign.left,
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                  const SizedBox(height: AppConstants.defaultPadding),
                  Wrap(
                    alignment: WrapAlignment.center,
                    spacing: AppConstants.smallPadding,
                    runSpacing: AppConstants.smallPadding,
                    children: [
                      _LessonInfoChip(
                        icon: Icons.quiz_outlined,
                        label: localizations.translate(
                          'lesson_questions',
                          params: {'count': lesson.questions.length.toString()},
                        ),
                      ),
                      _LessonInfoChip(
                        icon: Icons.schedule_rounded,
                        label: localizations.translate(
                          'minutes_short',
                          params: {'count': estimatedMinutes.toString()},
                        ),
                      ),
                      _LessonInfoChip(
                        icon: Icons.bolt_rounded,
                        label: '+${lesson.xpReward} XP',
                      ),
                    ],
                  ),
                  const SizedBox(height: AppConstants.defaultPadding),
                ],
              ),
            ),
          ),
          SizedBox(
            width: double.infinity,
            height: AppConstants.buttonHeight,
            child: ElevatedButton(
              onPressed: () {
                context.push(
                  AppRoutes.quizPath(widget.courseId, widget.lessonId),
                );
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
                elevation: 0,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(
                    AppConstants.buttonBorderRadius,
                  ),
                ),
              ),
              child: Text(
                localizations.translate('start_lesson'),
                style: GoogleFonts.nunito(
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
          const SizedBox(height: AppConstants.smallPadding),
        ],
      ),
    );
  }
}

class _LessonInfoChip extends StatelessWidget {
  const _LessonInfoChip({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: AppColors.surfaceLight,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.borderLight),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: AppColors.primary),
          const SizedBox(width: 6),
          Text(
            label,
            style: GoogleFonts.nunito(
              fontSize: 12,
              fontWeight: FontWeight.w700,
              color: AppColors.textPrimaryLight,
            ),
          ),
        ],
      ),
    );
  }
}
