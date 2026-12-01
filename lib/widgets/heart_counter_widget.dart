import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../config/theme/app_colors.dart';
import '../core/constants/app_constants.dart';

class HeartCounterWidget extends StatelessWidget {
  final int count;

  const HeartCounterWidget({
    super.key,
    required this.count,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        const Icon(
          Icons.favorite_rounded,
          size: 20,
          color: AppColors.heart,
        ),
        const SizedBox(width: 4),
        Text(
          '$count / ${AppConstants.maxHearts}',
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w700,
            color: AppColors.heart,
          ),
        ),
      ],
    );
  }
}
