import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';

class QuestionHeaderWidget extends StatelessWidget {
  final int currentQuestion;
  final int totalQuestions;
  final int hearts;
  final VoidCallback? onHeartTap;

  const QuestionHeaderWidget({
    super.key,
    required this.currentQuestion,
    required this.totalQuestions,
    required this.hearts,
    this.onHeartTap,
  });

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final progress =
        totalQuestions > 0 ? currentQuestion / totalQuestions : 0.0;

    return Container(
      padding: const EdgeInsets.symmetric(
        horizontal: AppConstants.defaultPadding,
        vertical: AppConstants.smallPadding,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              GestureDetector(
                onTap: () => _showQuitDialog(context),
                child: const Icon(
                  Icons.close,
                  color: Colors.grey,
                  size: AppConstants.largeIconSize,
                ),
              ),
              const SizedBox(width: AppConstants.smallPadding),
              Expanded(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: LinearProgressIndicator(
                    value: progress,
                    backgroundColor: Colors.grey.shade200,
                    valueColor: const AlwaysStoppedAnimation<Color>(
                      Color(0xFF58CC02),
                    ),
                    minHeight: 12,
                  ),
                ),
              ),
              const SizedBox(width: AppConstants.mediumPadding),
              GestureDetector(
                onTap: onHeartTap,
                child: Row(
                  children: [
                    Icon(
                      hearts > 0 ? Icons.favorite : Icons.favorite_border,
                      color: const Color(0xFFFF4B4B),
                      size: AppConstants.largeIconSize,
                    ),
                    const SizedBox(width: 4),
                    Text(
                      '$hearts',
                      style: GoogleFonts.nunito(
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                        color: const Color(0xFFFF4B4B),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: AppConstants.smallPadding),
          Text(
            localizations.translate(
              'question_progress',
              params: {
                'current': currentQuestion.toString(),
                'total': totalQuestions.toString(),
              },
            ),
            style: GoogleFonts.nunito(
              fontSize: 14,
              fontWeight: FontWeight.w600,
              color: Colors.grey.shade600,
            ),
          ),
        ],
      ),
    );
  }

  void _showQuitDialog(BuildContext context) {
    final localizations = AppLocalizations.of(context);

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppConstants.dialogBorderRadius),
        ),
        title: Text(
          localizations.translate('confirm_quit_title'),
          style: GoogleFonts.nunito(
            fontWeight: FontWeight.w700,
          ),
        ),
        content: Text(
          localizations.translate('quit_progress_warning'),
          style: GoogleFonts.nunito(),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: Text(
              'Cancel',
              style: GoogleFonts.nunito(
                fontWeight: FontWeight.w600,
                color: Colors.grey,
              ),
            ),
          ),
          TextButton(
            onPressed: () {
              Navigator.of(context).pop();
              Navigator.of(context).pop();
            },
            child: Text(
              localizations.translate('quit'),
              style: GoogleFonts.nunito(
                fontWeight: FontWeight.w700,
                color: const Color(0xFFFF4B4B),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
