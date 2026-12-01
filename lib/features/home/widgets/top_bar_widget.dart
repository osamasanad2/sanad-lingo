import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';

class TopBarWidget extends StatelessWidget {
  const TopBarWidget({
    super.key,
    required this.avatarUrl,
    required this.xpToday,
    required this.gems,
    required this.hearts,
    required this.streak,
  });

  final String avatarUrl;
  final int xpToday;
  final int gems;
  final int hearts;
  final int streak;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
      decoration: BoxDecoration(
        color: AppColors.backgroundLight,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: SafeArea(
        bottom: false,
        child: Row(
          children: [
            _buildAvatar(),
            const Spacer(),
            _buildStat(
              icon: Icons.bolt_rounded,
              iconColor: AppColors.accent,
              value: '$xpToday XP',
              bgColor: AppColors.accent.withOpacity(0.1),
            ),
            const SizedBox(width: 6),
            _buildStat(
              icon: Icons.diamond_rounded,
              iconColor: AppColors.gem,
              value: '$gems',
              bgColor: AppColors.gem.withOpacity(0.1),
            ),
            const SizedBox(width: 6),
            _buildStat(
              icon: Icons.favorite_rounded,
              iconColor: AppColors.heart,
              value: '$hearts',
              bgColor: AppColors.heart.withOpacity(0.1),
            ),
            const SizedBox(width: 6),
            _buildStat(
              icon: Icons.local_fire_department_rounded,
              iconColor: AppColors.streak,
              value: '$streak',
              bgColor: AppColors.streak.withOpacity(0.1),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAvatar() {
    return Container(
      width: 40,
      height: 40,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(
          color: AppColors.primary,
          width: 2.5,
        ),
        image: avatarUrl.isEmpty
            ? null
            : DecorationImage(
                image: NetworkImage(avatarUrl),
                fit: BoxFit.cover,
                onError: (_, __) {},
              ),
      ),
      child: avatarUrl.isEmpty
          ? const Icon(Icons.person_rounded, color: AppColors.primary, size: 22)
          : null,
    );
  }

  Widget _buildStat({
    required IconData icon,
    required Color iconColor,
    required String value,
    required Color bgColor,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: bgColor,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, color: iconColor, size: 16),
          const SizedBox(width: 3),
          Text(
            value,
            style: GoogleFonts.nunito(
              fontSize: 13,
              fontWeight: FontWeight.w800,
              color: iconColor,
            ),
          ),
        ],
      ),
    );
  }
}
