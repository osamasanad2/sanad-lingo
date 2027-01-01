import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/course_model.dart';

class LearningProgressCard extends StatelessWidget {
  const LearningProgressCard({
    super.key,
    required this.course,
    required this.completedCount,
    required this.nextLessonName,
    required this.onContinue,
  });

  final CourseModel course;
  final int completedCount;
  final String? nextLessonName;
  final VoidCallback? onContinue;

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final total = course.totalLessons;
    final completed = completedCount.clamp(0, total);
    final progress = total == 0 ? 0.0 : completed / total;
    final isComplete = total > 0 && completed >= total;
    final hasNextLesson = nextLessonName != null && onContinue != null;
    final sourceColor = AppColors.forLanguage(course.id);
    final color = Color.lerp(sourceColor, Colors.black, 0.3)!;
    final deepColor = Color.lerp(color, Colors.black, 0.2)!;
    final whiteTextContrast = 1.05 / (color.computeLuminance() + 0.05);
    final foregroundColor = whiteTextContrast >= 4.5 ? Colors.white : Colors.black;
    final progressLabel = localizations.translate(
      'lesson_progress',
      params: {
        'completed': completed.toString(),
        'total': total.toString(),
      },
    );

    return Semantics(
      container: true,
      label: '${localizations.translate('learning_path_title')}, ${course.name}',
      value: progressLabel,
      child: Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [color, deepColor],
          ),
          borderRadius: BorderRadius.circular(24),
          boxShadow: [
            BoxShadow(
              color: sourceColor.withValues(alpha: 0.24),
              blurRadius: 18,
              offset: const Offset(0, 9),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: foregroundColor.withValues(alpha: 0.18),
                    borderRadius: BorderRadius.circular(15),
                    border: Border.all(
                      color: foregroundColor.withValues(alpha: 0.22),
                    ),
                  ),
                  alignment: Alignment.center,
                  child: SvgPicture.asset(
                    'assets/images/icons/${course.id}.svg',
                    width: 25,
                    height: 25,
                    colorFilter: ColorFilter.mode(
                      foregroundColor,
                      BlendMode.srcIn,
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        localizations.translate('learning_path_title'),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: GoogleFonts.nunito(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: foregroundColor.withValues(alpha: 0.82),
                        ),
                      ),
                      Text(
                        course.name,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: GoogleFonts.nunito(
                          fontSize: 20,
                          fontWeight: FontWeight.w900,
                          color: foregroundColor,
                        ),
                      ),
                    ],
                  ),
                ),
                Icon(
                  Icons.auto_awesome_rounded,
                  color: foregroundColor,
                  size: 24,
                ),
              ],
            ),
            const SizedBox(height: 18),
            Row(
              children: [
                Expanded(
                  child: Text(
                    progressLabel,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: GoogleFonts.nunito(
                      fontSize: 13,
                      fontWeight: FontWeight.w800,
                      color: foregroundColor,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Text(
                  '${(progress * 100).round()}%',
                  style: GoogleFonts.nunito(
                    fontSize: 13,
                    fontWeight: FontWeight.w900,
                    color: foregroundColor,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            ClipRRect(
              borderRadius: BorderRadius.circular(99),
              child: Semantics(
                label: progressLabel,
                child: LinearProgressIndicator(
                  value: progress,
                  minHeight: 9,
                  backgroundColor: foregroundColor.withValues(alpha: 0.24),
                  valueColor: AlwaysStoppedAnimation<Color>(foregroundColor),
                ),
              ),
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        localizations.translate(
                          isComplete ? 'course_complete' : 'next_up',
                        ),
                        style: GoogleFonts.nunito(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: foregroundColor.withValues(alpha: 0.78),
                        ),
                      ),
                      if (hasNextLesson)
                        Text(
                          nextLessonName!,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: GoogleFonts.nunito(
                            fontSize: 14,
                            fontWeight: FontWeight.w900,
                            color: foregroundColor,
                          ),
                        ),
                    ],
                  ),
                ),
                if (hasNextLesson) ...[
                  const SizedBox(width: 10),
                  ElevatedButton.icon(
                    onPressed: onContinue,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.white,
                      foregroundColor: deepColor,
                      elevation: 0,
                      padding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 11,
                      ),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                      ),
                    ),
                    icon: const Icon(Icons.play_arrow_rounded, size: 20),
                    label: Text(
                      localizations.translate(
                        completed == 0 ? 'start_lesson' : 'continue_text',
                      ),
                      style: GoogleFonts.nunito(fontWeight: FontWeight.w900),
                    ),
                  ),
                ] else if (isComplete)
                  Icon(
                    Icons.check_circle_rounded,
                    color: foregroundColor,
                    size: 28,
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
