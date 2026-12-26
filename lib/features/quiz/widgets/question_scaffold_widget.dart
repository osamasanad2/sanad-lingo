import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/enums.dart';

/// Localized scaffolding shown above every quiz question when the app
/// locale is not English.
///
/// Question banks are authored in English (matching how programming
/// documentation and error messages work), so Arabic learners get a
/// localized instruction that says what the question is asking and
/// how to approach it, before they read the English question itself.
/// Spanish/French learners get the same help in their language; the
/// English locale already matches the question language, so nothing
/// is shown there.
///
/// This is deliberately a UI layer, not a bank regeneration: adding
/// Arabic fields to 18,240 generated questions would require
/// translating every parameterized template family in 16 generators
/// and re-auditing correctness of the Arabic rendering, while the
/// instruction/approach framing plus the per-course glossary covers
/// the comprehension gap that actually blocks beginners in v1.
/// Full Arabic question text remains a documented post-v1 task in
/// AGENT.md.
class QuestionScaffoldWidget extends StatelessWidget {
  final QuestionType type;

  const QuestionScaffoldWidget({super.key, required this.type});

  /// l10n key suffix for [type], e.g. `output_prediction` maps to
  /// `scaffold_output_prediction` and `scaffold_output_prediction_tip`.
  static String keySuffixFor(QuestionType type) => switch (type) {
    QuestionType.multipleChoice => 'multiple_choice',
    QuestionType.fillInBlank => 'fill_in_blank',
    QuestionType.codeOrdering => 'code_ordering',
    QuestionType.bugFixing => 'bug_fixing',
    QuestionType.outputPrediction => 'output_prediction',
    QuestionType.matching => 'matching',
    QuestionType.trueFalse => 'true_false',
    QuestionType.codeWriting => 'code_writing',
  };

  /// Whether scaffolding should render for [languageCode]. English
  /// questions need no translation layer for English learners.
  static bool isVisibleFor(String languageCode) => languageCode != 'en';

  @override
  Widget build(BuildContext context) {
    final languageCode = Localizations.localeOf(context).languageCode;
    if (!isVisibleFor(languageCode)) return const SizedBox.shrink();

    final localizations = AppLocalizations.of(context);
    final suffix = keySuffixFor(type);

    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: AppConstants.mediumPadding),
      padding: const EdgeInsets.all(AppConstants.mediumPadding),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        border: Border.all(color: AppColors.primary.withValues(alpha: 0.25)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(
                Icons.translate_rounded,
                color: AppColors.primary,
                size: 20,
              ),
              const SizedBox(width: AppConstants.smallPadding),
              Expanded(
                child: Text(
                  localizations.translate('scaffold_$suffix'),
                  style: GoogleFonts.nunito(
                    fontSize: 16,
                    fontWeight: FontWeight.w800,
                    color: AppColors.primary,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: AppConstants.smallPadding),
          Text(
            localizations.translate('scaffold_${suffix}_tip'),
            style: GoogleFonts.nunito(
              fontSize: 14,
              fontWeight: FontWeight.w500,
              color: AppColors.textPrimaryLight,
              height: 1.5,
            ),
          ),
        ],
      ),
    );
  }
}
