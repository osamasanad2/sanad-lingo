import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/course_model.dart';

class CourseSelectionGrid extends StatelessWidget {
  const CourseSelectionGrid({
    super.key,
    required this.availableCourses,
    required this.onCourseSelected,
  });

  final List<CourseModel> availableCourses;
  final Function(String courseId) onCourseSelected;

  static const Map<String, _LanguageInfo> _languageInfo = {
    'python': _LanguageInfo(color: AppColors.python, emoji: '🐍'),
    'javascript': _LanguageInfo(color: AppColors.javascript, emoji: '📜'),
    'java': _LanguageInfo(color: AppColors.java, emoji: '☕'),
    'cpp': _LanguageInfo(color: AppColors.cpp, emoji: '⚡'),
    'csharp': _LanguageInfo(color: Color(0xFF68217A), emoji: '🎯'),
    'dart': _LanguageInfo(color: Color(0xFF00B4AB), emoji: '🎯'),
    'typescript': _LanguageInfo(color: AppColors.typescript, emoji: '📘'),
    'php': _LanguageInfo(color: Color(0xFF777BB4), emoji: '🐘'),
    'ruby': _LanguageInfo(color: Color(0xFFCC342D), emoji: '💎'),
    'go': _LanguageInfo(color: AppColors.go, emoji: '🐹'),
    'rust': _LanguageInfo(color: AppColors.rust, emoji: '🦀'),
    'swift': _LanguageInfo(color: AppColors.swift, emoji: '🍎'),
    'kotlin': _LanguageInfo(color: Color(0xFF7F52FF), emoji: '🇰'),
    'html': _LanguageInfo(color: Color(0xFFE34F26), emoji: '🌐'),
    'css': _LanguageInfo(color: Color(0xFF1572B6), emoji: '🎨'),
    'sql': _LanguageInfo(color: Color(0xFF4479A1), emoji: '🗃'),
  };

  @override
  Widget build(BuildContext context) {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        mainAxisSpacing: 12,
        crossAxisSpacing: 12,
        childAspectRatio: 1.2,
      ),
      itemCount: availableCourses.length,
      itemBuilder: (context, index) {
        final course = availableCourses[index];
        final info = _languageInfo[course.id] ??
            const _LanguageInfo(color: AppColors.primary, emoji: '💻');
        final courseColor = _parseCourseColor(course.color) ?? info.color;

        return _buildLanguageCard(context, course, courseColor);
      },
    );
  }

  Widget _buildLanguageCard(
    BuildContext context,
    CourseModel course,
    Color courseColor,
  ) {
    return GestureDetector(
      onTap: () => onCourseSelected(course.id),
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: AppColors.cardLight,
          borderRadius: BorderRadius.circular(AppConstants.cardBorderRadius),
          border: Border.all(color: AppColors.borderLight),
          boxShadow: [
            BoxShadow(
              color: courseColor.withValues(alpha: 0.08),
              blurRadius: 12,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                SvgPicture.asset(
                  'assets/images/icons/${course.id}.svg',
                  width: 28,
                  height: 28,
                ),
                const Spacer(),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 8,
                    vertical: 3,
                  ),
                  decoration: BoxDecoration(
                    color: courseColor.withValues(alpha: 0.12),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(
                    _getCategoryBadge(course.category),
                    style: GoogleFonts.nunito(
                      fontSize: 9,
                      fontWeight: FontWeight.w800,
                      color: courseColor,
                    ),
                  ),
                ),
              ],
            ),
            const Spacer(),
            Text(
              course.name,
              style: GoogleFonts.nunito(
                fontSize: 15,
                fontWeight: FontWeight.w800,
                color: AppColors.textPrimaryLight,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              _getDifficultyLabel(course.difficulty),
              style: GoogleFonts.nunito(
                fontSize: 11,
                fontWeight: FontWeight.w600,
                color: AppColors.textSecondaryLight,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              AppLocalizations.of(context).translate(
                'course_lessons',
                params: {'count': course.totalLessons.toString()},
              ),
              style: GoogleFonts.nunito(
                fontSize: 10,
                fontWeight: FontWeight.w700,
                color: courseColor,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Color? _parseCourseColor(String hexColor) {
    final normalizedColor =
        hexColor.startsWith('#') ? hexColor.substring(1) : hexColor;
    if (normalizedColor.length != 6) return null;
    final value = int.tryParse(normalizedColor, radix: 16);
    return value == null ? null : Color(0xFF000000 | value);
  }

  String _getCategoryBadge(dynamic category) {
    return category.toString().split('.').last.toUpperCase();
  }

  String _getDifficultyLabel(dynamic difficulty) {
    final label = difficulty.toString().split('.').last;
    return label[0].toUpperCase() + label.substring(1);
  }
}

class _LanguageInfo {
  final Color color;
  final String emoji;

  const _LanguageInfo({required this.color, required this.emoji});
}
