import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../config/theme/app_colors.dart';

class XpCounterWidget extends StatelessWidget {
  final int count;

  const XpCounterWidget({
    super.key,
    required this.count,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        const Icon(
      Icons.bolt_rounded,
      size: 20,
      color: AppColors.crown,
    ),
        const SizedBox(width: 4),
        Text(
          '$count XP',
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w700,
            color: AppColors.crown,
          ),
        ),
      ],
    );
  }
}
