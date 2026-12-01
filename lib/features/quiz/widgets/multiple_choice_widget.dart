import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../models/question_model.dart';

class MultipleChoiceWidget extends StatelessWidget {
  final QuestionModel question;
  final String? selectedAnswer;
  final ValueChanged<String> onAnswerSelected;
  final bool isEnabled;

  const MultipleChoiceWidget({
    super.key,
    required this.question,
    this.selectedAnswer,
    required this.onAnswerSelected,
    required this.isEnabled,
  });

  @override
  Widget build(BuildContext context) {
    final options = question.options;
    final columns = options.length > 4 ? 2 : 1;

    return columns == 2
        ? _buildGrid(options)
        : _buildList(options, context);
  }

  Widget _buildGrid(List<String> options) {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        crossAxisSpacing: 10,
        mainAxisSpacing: 10,
        childAspectRatio: 2.0,
      ),
      itemCount: options.length,
      itemBuilder: (context, index) {
        return _buildOptionButton(options[index], context);
      },
    );
  }

  Widget _buildList(List<String> options, BuildContext context) {
    return Column(
      children: options.map((option) {
        return Padding(
          padding: const EdgeInsets.only(bottom: 10),
          child: _buildOptionButton(option, context),
        );
      }).toList(),
    );
  }

  Widget _buildOptionButton(String option, BuildContext context) {
    final isSelected = selectedAnswer == option;
    final isCorrect = option == question.correctAnswer;

    Color borderColor;
    Color backgroundColor;
    Color textColor;
    IconData? trailingIcon;

    if (isSelected) {
      borderColor = AppColors.secondary;
      backgroundColor = AppColors.secondary.withValues(alpha: 0.1);
      textColor = AppColors.secondary;
    } else {
      borderColor = AppColors.borderLight;
      backgroundColor = Colors.white;
      textColor = AppColors.textPrimaryLight;
    }

    return GestureDetector(
      onTap: isEnabled ? () => onAnswerSelected(option) : null,
      child: AnimatedContainer(
        duration: AppConstants.shortAnimationDuration,
        padding: const EdgeInsets.symmetric(
          horizontal: AppConstants.defaultPadding,
          vertical: AppConstants.mediumPadding,
        ),
        decoration: BoxDecoration(
          color: backgroundColor,
          borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
          border: Border.all(
            color: borderColor,
            width: isSelected ? 2.0 : 1.0,
          ),
          boxShadow: isSelected
              ? [
                  BoxShadow(
                    color: AppColors.secondary.withValues(alpha: 0.2),
                    blurRadius: 8,
                    offset: const Offset(0, 2),
                  ),
                ]
              : [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.03),
                    blurRadius: 4,
                    offset: const Offset(0, 1),
                  ),
                ],
        ),
        child: Row(
          children: [
            Container(
              width: 28,
              height: 28,
              decoration: BoxDecoration(
                color: isSelected
                    ? AppColors.secondary
                    : AppColors.surfaceLight,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Center(
                child: isSelected
                    ? const Icon(Icons.check, color: Colors.white, size: 16)
                    : Text(
                        String.fromCharCode(65 + question.options.indexOf(option)),
                        style: GoogleFonts.nunito(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: AppColors.textSecondaryLight,
                        ),
                      ),
              ),
            ),
            const SizedBox(width: AppConstants.mediumPadding),
            Expanded(
              child: Text(
                option,
                style: GoogleFonts.nunito(
                  fontSize: 15,
                  fontWeight: FontWeight.w600,
                  color: textColor,
                ),
                overflow: TextOverflow.ellipsis,
                maxLines: 2,
              ),
            ),
            if (trailingIcon != null) ...[
              const SizedBox(width: AppConstants.smallPadding),
              Icon(trailingIcon, color: borderColor, size: 20),
            ],
          ],
        ),
      ),
    );
  }
}
