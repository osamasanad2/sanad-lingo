import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../config/theme/app_colors.dart';
import '../../../models/achievement_data.dart';

class AchievementBadgeWidget extends StatelessWidget {
  final AchievementData achievement;

  const AchievementBadgeWidget({super.key, required this.achievement});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Container(
          width: 60,
          height: 60,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: achievement.isUnlocked
                ? AppColors.primaryColor.withValues(alpha: 0.1)
                : AppColors.borderColor.withValues(alpha: 0.3),
            border: Border.all(
              color: achievement.isUnlocked
                  ? AppColors.primaryColor
                  : AppColors.borderColor,
              width: 2,
            ),
          ),
          child: Icon(
            achievement.icon,
            color: achievement.isUnlocked
                ? AppColors.primaryColor
                : AppColors.textSecondary.withValues(alpha: 0.5),
            size: 28,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          achievement.name,
          textAlign: TextAlign.center,
          style: GoogleFonts.poppins(
            fontSize: 10,
            color: achievement.isUnlocked
                ? AppColors.textColor
                : AppColors.textSecondary.withValues(alpha: 0.5),
          ),
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
        ),
      ],
    );
  }
}
