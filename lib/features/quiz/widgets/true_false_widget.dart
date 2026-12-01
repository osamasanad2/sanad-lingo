import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/question_model.dart';

class TrueFalseWidget extends StatelessWidget {
  final QuestionModel question;
  final String? selectedAnswer;
  final ValueChanged<String> onAnswerSelected;
  final bool isEnabled;

  const TrueFalseWidget({
    super.key,
    required this.question,
    this.selectedAnswer,
    required this.onAnswerSelected,
    required this.isEnabled,
  });

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    return Row(
      children: [
        Expanded(
          child: _buildButton(
            label: localizations.translate('true'),
            value: 'True',
            icon: Icons.check_circle_outline,
            color: AppColors.success,
            context: context,
          ),
        ),
        const SizedBox(width: AppConstants.defaultPadding),
        Expanded(
          child: _buildButton(
            label: localizations.translate('false'),
            value: 'False',
            icon: Icons.cancel_outlined,
            color: AppColors.error,
            context: context,
          ),
        ),
      ],
    );
  }

  Widget _buildButton({
    required String label,
    required String value,
    required IconData icon,
    required Color color,
    required BuildContext context,
  }) {
    final isSelected = selectedAnswer == value;

    return GestureDetector(
      onTap: isEnabled ? () => onAnswerSelected(value) : null,
      child: AnimatedContainer(
        duration: AppConstants.shortAnimationDuration,
        height: 120,
        decoration: BoxDecoration(
          color: isSelected ? color.withValues(alpha: 0.1) : Colors.white,
          borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
          border: Border.all(
            color: isSelected ? color : AppColors.borderLight,
            width: isSelected ? 2.5 : 1.5,
          ),
          boxShadow: isSelected
              ? [
                  BoxShadow(
                    color: color.withValues(alpha: 0.2),
                    blurRadius: 12,
                    offset: const Offset(0, 4),
                  ),
                ]
              : [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.04),
                    blurRadius: 6,
                    offset: const Offset(0, 2),
                  ),
                ],
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              icon,
              size: 40,
              color: isSelected ? color : Colors.grey.shade400,
            ),
            const SizedBox(height: AppConstants.smallPadding),
            Text(
              label,
              style: GoogleFonts.nunito(
                fontSize: 20,
                fontWeight: FontWeight.w800,
                color: isSelected ? color : AppColors.textPrimaryLight,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
