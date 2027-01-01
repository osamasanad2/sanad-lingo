import 'package:flutter/material.dart';
import 'package:confetti/confetti.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../services/audio_service.dart';
import '../../../services/course_data_service.dart';
import '../bloc/quiz_state.dart';

class QuizCompleteScreen extends StatefulWidget {
  final int xpEarned;
  final int crownsEarned;
  final int correctAnswers;
  final int totalQuestions;
  final QuizMode mode;
  final bool? passed;
  final String? courseId;
  final String? lessonId;
  final String? unitId;
  final String? courseName;
  final String? learnerName;
  final String? completionCode;
  final DateTime? completedAt;

  const QuizCompleteScreen({
    super.key,
    required this.xpEarned,
    required this.crownsEarned,
    required this.correctAnswers,
    required this.totalQuestions,
    this.mode = QuizMode.lesson,
    this.passed,
    this.courseId,
    this.lessonId,
    this.unitId,
    this.courseName,
    this.learnerName,
    this.completionCode,
    this.completedAt,
  });

  @override
  State<QuizCompleteScreen> createState() => _QuizCompleteScreenState();
}

class _QuizCompleteScreenState extends State<QuizCompleteScreen>
    with SingleTickerProviderStateMixin {
  late ConfettiController _confettiController;
  late AnimationController _animationController;
  late Animation<double> _scaleAnimation;
  late Animation<double> _fadeAnimation;
  late final Future<_StageTransition?> _nextStageFuture;

  @override
  void initState() {
    super.initState();
    _nextStageFuture = _resolveNextStage();
    _confettiController = ConfettiController(
      duration: const Duration(seconds: 3),
    );
    _animationController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 800),
    );
    _scaleAnimation = Tween<double>(begin: 0.5, end: 1.0).animate(
      CurvedAnimation(parent: _animationController, curve: Curves.elasticOut),
    );
    _fadeAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _animationController, curve: Curves.easeIn),
    );

    _animationController.forward();
    Future.delayed(const Duration(milliseconds: 300), () {
      if (mounted) {
        _confettiController.play();
        AudioService().playComplete();
      }
    });
  }

  @override
  void dispose() {
    _confettiController.dispose();
    _animationController.dispose();
    super.dispose();
  }

  Future<_StageTransition?> _resolveNextStage() async {
    final courseId = widget.courseId;
    if (courseId == null ||
        widget.mode == QuizMode.review ||
        widget.mode == QuizMode.finalExam) {
      return null;
    }

    try {
      final course = await CourseDataService().loadCourse(courseId);
      if (widget.mode == QuizMode.lesson && widget.lessonId != null) {
        for (final unit in course.units) {
          final lessonIndex = unit.lessons.indexWhere(
            (lesson) => lesson.id == widget.lessonId,
          );
          if (lessonIndex < 0) continue;

          if (lessonIndex + 1 < unit.lessons.length) {
            final nextLesson = unit.lessons[lessonIndex + 1];
            return _StageTransition(
              route: AppRoutes.lessonPath(courseId, nextLesson.id),
              title: nextLesson.name,
              titleAr: nextLesson.nameAr,
              actionLabelKey: 'continue_text',
              icon: Icons.arrow_forward_rounded,
              color: AppColors.secondary,
            );
          }

          return _StageTransition(
            route: AppRoutes.checkpointPath(courseId, unit.id),
            title: unit.name,
            titleAr: unit.nameAr,
            actionLabelKey: 'take_checkpoint',
            icon: Icons.flag_rounded,
            color: AppColors.accentDark,
          );
        }
      }

      if (widget.mode == QuizMode.checkpoint && widget.unitId != null) {
        final unitIndex = course.units.indexWhere(
          (unit) => unit.id == widget.unitId,
        );
        if (unitIndex < 0) return null;
        final unit = course.units[unitIndex];

        if (widget.passed != true) {
          return _StageTransition(
            route: AppRoutes.checkpointPath(courseId, unit.id),
            title: unit.name,
            titleAr: unit.nameAr,
            actionLabelKey: 'retry',
            icon: Icons.replay_rounded,
            color: AppColors.accentDark,
          );
        }

        if (unitIndex + 1 < course.units.length) {
          final nextUnit = course.units[unitIndex + 1];
          if (nextUnit.lessons.isNotEmpty) {
            final nextLesson = nextUnit.lessons.first;
            return _StageTransition(
              route: AppRoutes.lessonPath(courseId, nextLesson.id),
              title: nextLesson.name,
              titleAr: nextLesson.nameAr,
              actionLabelKey: 'continue_text',
              icon: Icons.arrow_forward_rounded,
              color: AppColors.secondary,
            );
          }
        }

        return _StageTransition(
          route: AppRoutes.finalExamPath(courseId),
          title: course.name,
          actionLabelKey: 'final_exam',
          icon: Icons.workspace_premium_rounded,
          color: AppColors.accentDark,
        );
      }
    } catch (_) {
      return null;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final accuracy = widget.totalQuestions > 0
        ? (widget.correctAnswers / widget.totalQuestions * 100).round()
        : 0;

    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      body: Stack(
        children: [
          Align(
            alignment: Alignment.topCenter,
            child: ConfettiWidget(
              confettiController: _confettiController,
              blastDirectionality: BlastDirectionality.explosive,
              shouldLoop: false,
              colors: const [
                AppColors.primary,
                AppColors.secondary,
                AppColors.accent,
                AppColors.crown,
                AppColors.error,
              ],
              numberOfParticles: 30,
              gravity: 0.1,
              emissionFrequency: 0.05,
            ),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(AppConstants.largePadding),
              child: Column(
                children: [
                  const Spacer(),
                  FadeTransition(
                    opacity: _fadeAnimation,
                    child: ScaleTransition(
                      scale: _scaleAnimation,
                      child: Column(
                        children: [
                          Container(
                            width: 100,
                            height: 100,
                            decoration: BoxDecoration(
                              color: AppColors.success.withValues(alpha: 0.1),
                              shape: BoxShape.circle,
                            ),
                            child: const Icon(
                              Icons.check_rounded,
                              size: 56,
                              color: AppColors.success,
                            ),
                          ),
                          const SizedBox(height: AppConstants.largePadding),
                          Text(
                            localizations.translate(_titleKey),
                            style: GoogleFonts.nunito(
                              fontSize: 32,
                              fontWeight: FontWeight.w800,
                              color: AppColors.textPrimaryLight,
                            ),
                            textAlign: TextAlign.center,
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: AppConstants.largePadding),
                  _buildCrownRating(),
                  const SizedBox(height: AppConstants.largePadding),
                  _buildStats(accuracy),
                  const Spacer(flex: 2),
                  _buildButtons(context),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  String get _titleKey {
    switch (widget.mode) {
      case QuizMode.lesson:
        return 'lesson_complete';
      case QuizMode.review:
        return 'review_complete';
      case QuizMode.checkpoint:
        return widget.passed == true
            ? 'checkpoint_passed'
            : 'checkpoint_failed';
      case QuizMode.finalExam:
        return widget.passed == true
            ? 'final_exam_passed'
            : 'final_exam_failed';
    }
  }

  Future<void> _shareResult(BuildContext context) async {
    final localizations = AppLocalizations.of(context);
    final accuracy = widget.totalQuestions > 0
        ? (widget.correctAnswers / widget.totalQuestions * 100).round()
        : 0;
    final text = localizations.translate(
      'share_result_text',
      params: {
        'accuracy': accuracy.toString(),
        'correct': widget.correctAnswers.toString(),
        'total': widget.totalQuestions.toString(),
        'xp': widget.xpEarned.toString(),
      },
    );
    try {
      await SharePlus.instance.share(
        ShareParams(
          text: text,
          subject: localizations.translate('share_result_subject'),
        ),
      );
    } catch (_) {
      if (!context.mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            localizations.translate('share_coming_soon'),
            style: GoogleFonts.nunito(fontWeight: FontWeight.w600),
          ),
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(
              AppConstants.defaultBorderRadius,
            ),
          ),
        ),
      );
    }
  }

  Widget _buildCrownRating() {
    return AnimatedBuilder(
      animation: _animationController,
      builder: (context, child) {
        return Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: List.generate(3, (index) {
            final delay = index * 0.2;
            final opacity = (_animationController.value - delay).clamp(
              0.0,
              1.0,
            );
            final isEarned = index < widget.crownsEarned;

            return Padding(
              padding: const EdgeInsets.symmetric(horizontal: 6),
              child: Opacity(
                opacity: opacity,
                child: Transform.scale(
                  scale: opacity,
                  child: Icon(
                    Icons.star_rounded,
                    size: 48,
                    color: isEarned ? AppColors.crown : Colors.grey.shade300,
                    shadows: isEarned
                        ? [
                            Shadow(
                              color: AppColors.crown.withValues(alpha: 0.4),
                              blurRadius: 8,
                            ),
                          ]
                        : null,
                  ),
                ),
              ),
            );
          }),
        );
      },
    );
  }

  Widget _buildStats(int accuracy) {
    final localizations = AppLocalizations.of(context);

    return Container(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        children: [
          _buildStatRow(
            icon: Icons.star_rounded,
            iconColor: AppColors.accent,
            label: localizations.translate('xp_earned_label'),
            value: '+${widget.xpEarned}',
            valueColor: AppColors.accent,
          ),
          const Divider(height: 24),
          _buildStatRow(
            icon: Icons.check_circle_outline,
            iconColor: AppColors.primary,
            label: localizations.translate('accuracy_label'),
            value: '$accuracy%',
            valueColor: AppColors.primary,
          ),
          const Divider(height: 24),
          _buildStatRow(
            icon: Icons.quiz_outlined,
            iconColor: AppColors.secondary,
            label: localizations.translate('questions_label'),
            value: localizations.translate(
              'questions_correct',
              params: {
                'correct': widget.correctAnswers.toString(),
                'total': widget.totalQuestions.toString(),
              },
            ),
            valueColor: AppColors.secondary,
          ),
        ],
      ),
    );
  }

  Widget _buildStatRow({
    required IconData icon,
    required Color iconColor,
    required String label,
    required String value,
    required Color valueColor,
  }) {
    return Row(
      children: [
        Icon(icon, color: iconColor, size: 24),
        const SizedBox(width: AppConstants.mediumPadding),
        Expanded(
          child: Text(
            label,
            style: GoogleFonts.nunito(
              fontSize: 16,
              fontWeight: FontWeight.w600,
              color: AppColors.textSecondaryLight,
            ),
          ),
        ),
        Text(
          value,
          style: GoogleFonts.nunito(
            fontSize: 18,
            fontWeight: FontWeight.w800,
            color: valueColor,
          ),
        ),
      ],
    );
  }

  Widget _buildButtons(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    return FutureBuilder<_StageTransition?>(
      future: _nextStageFuture,
      builder: (context, snapshot) {
        final stage = snapshot.data;
        final ready = snapshot.connectionState == ConnectionState.done;

        return Column(
          children: [
            if (stage != null) _buildStagePreview(stage),
            if (stage != null) const SizedBox(height: AppConstants.mediumPadding),
            SizedBox(
              width: double.infinity,
              height: AppConstants.buttonHeight,
              child: ElevatedButton.icon(
                onPressed: ready
                    ? () => context.go(stage?.route ?? AppRoutes.home)
                    : null,
                style: ElevatedButton.styleFrom(
                  backgroundColor: stage?.color ?? AppColors.primary,
                  foregroundColor: Colors.white,
                  disabledBackgroundColor: AppColors.primaryLight,
                  disabledForegroundColor: Colors.white,
                  elevation: 0,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(
                      AppConstants.buttonBorderRadius,
                    ),
                  ),
                ),
                icon: ready
                    ? Icon(stage?.icon ?? Icons.home_rounded)
                    : const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.white,
                        ),
                      ),
                label: Text(
                  localizations.translate(
                    stage?.actionLabelKey ?? 'continue_text',
                  ),
                  style: GoogleFonts.nunito(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ),
            if (widget.mode == QuizMode.finalExam &&
                widget.passed == true &&
                widget.courseId != null) ...[
              const SizedBox(height: AppConstants.mediumPadding),
              SizedBox(
                width: double.infinity,
                height: AppConstants.buttonHeight,
                child: ElevatedButton.icon(
                  onPressed: () {
                    final date = widget.completedAt ?? DateTime.now();
                    context.push(
                      AppRoutes.certificate,
                      extra: {
                        'learnerName':
                            widget.learnerName ?? 'SanadLingo Learner',
                        'courseName': widget.courseName ?? '',
                        'completionDate':
                            '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}',
                        'certificateId': widget.completionCode ?? '',
                        'scoreLabel':
                            '${widget.correctAnswers}/${widget.totalQuestions}',
                      },
                    );
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.accent,
                    foregroundColor: Colors.white,
                    elevation: 0,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(
                        AppConstants.buttonBorderRadius,
                      ),
                    ),
                  ),
                  icon: const Icon(Icons.workspace_premium_rounded),
                  label: Text(
                    localizations.translate('view_certificate'),
                    style: GoogleFonts.nunito(
                      fontSize: 16,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ),
            ],
            const SizedBox(height: AppConstants.mediumPadding),
            SizedBox(
              width: double.infinity,
              height: AppConstants.buttonHeight,
              child: OutlinedButton.icon(
                onPressed: () => _shareResult(context),
                icon: const Icon(Icons.share_outlined, size: 20),
                label: Text(
                  localizations.translate('share'),
                  style: GoogleFonts.nunito(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                style: OutlinedButton.styleFrom(
                  foregroundColor: AppColors.secondary,
                  side: const BorderSide(color: AppColors.secondary),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(
                      AppConstants.buttonBorderRadius,
                    ),
                  ),
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildStagePreview(_StageTransition stage) {
    final isArabic = Localizations.localeOf(context).languageCode == 'ar';
    final title = isArabic && stage.titleAr != null
        ? stage.titleAr!
        : stage.title;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: stage.color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: stage.color.withValues(alpha: 0.18)),
      ),
      child: Row(
        children: [
          Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(
              color: stage.color.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(stage.icon, color: stage.color, size: 21),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  AppLocalizations.of(context).translate('next_up'),
                  style: GoogleFonts.nunito(
                    fontSize: 11,
                    fontWeight: FontWeight.w800,
                    color: stage.color,
                  ),
                ),
                Text(
                  title,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: GoogleFonts.nunito(
                    fontSize: 14,
                    fontWeight: FontWeight.w900,
                    color: AppColors.textPrimaryLight,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _StageTransition {
  final String route;
  final String title;
  final String? titleAr;
  final String actionLabelKey;
  final IconData icon;
  final Color color;

  const _StageTransition({
    required this.route,
    required this.title,
    this.titleAr,
    required this.actionLabelKey,
    required this.icon,
    required this.color,
  });
}
