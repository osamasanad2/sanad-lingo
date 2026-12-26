import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../data/course_glossaries.dart';
import '../../../models/glossary_term_model.dart';

/// Glossary screen for one course track: its key English terms
/// with a short definition.
///
/// The term itself is always shown in English, left-to-right,
/// because lesson questions are written in English. The
/// explanation follows the UI locale: Arabic learners get the
/// Arabic explanation, everyone else the English definition.
/// Spanish and French deliberately fall back to the English
/// definition (see [GlossaryTerm]); only the surrounding chrome
/// (title, intro) is translated in all four locales via the
/// `glossary` / `glossary_intro` l10n keys.
///
/// Free in v1 and never locked, like the capstone brief: it is a
/// reference a learner may open at any time. An unknown
/// [courseId] shows the intro with no terms instead of crashing.
class GlossaryScreen extends StatefulWidget {
  final String courseId;

  const GlossaryScreen({super.key, required this.courseId});

  @override
  State<GlossaryScreen> createState() => _GlossaryScreenState();
}

class _GlossaryScreenState extends State<GlossaryScreen> {
  String _query = '';

  List<GlossaryTerm> get _terms {
    final all = CourseGlossaries.forCourse(widget.courseId);
    final query = _query.trim().toLowerCase();
    if (query.isEmpty) return all;
    return all
        .where(
          (term) =>
              term.term.toLowerCase().contains(query) ||
              term.definitionEn.toLowerCase().contains(query) ||
              term.explanationAr.contains(_query.trim()),
        )
        .toList();
  }

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final languageCode = Localizations.localeOf(context).languageCode;
    final terms = _terms;

    return Scaffold(
      backgroundColor: AppColors.surfaceLight,
      appBar: AppBar(
        title: Text(
          localizations.translate('glossary'),
          style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(AppConstants.defaultPadding),
        children: [
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(AppConstants.defaultPadding),
            decoration: BoxDecoration(
              color: AppColors.primary.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(
                AppConstants.defaultBorderRadius,
              ),
            ),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: AppColors.primary,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.menu_book_rounded,
                    color: Colors.white,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    localizations.translate('glossary_intro'),
                    style: GoogleFonts.nunito(
                      fontSize: 15,
                      color: AppColors.textPrimaryLight,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          // Search matches the English term, the English
          // definition and the Arabic explanation. The hint reuses
          // the localized glossary title: there is no dedicated
          // search l10n key, and the magnifier icon carries the
          // meaning in every locale.
          TextField(
            onChanged: (value) => setState(() => _query = value),
            textInputAction: TextInputAction.search,
            decoration: InputDecoration(
              hintText: localizations.translate('glossary'),
              prefixIcon: const Icon(Icons.search_rounded),
              filled: true,
              fillColor: AppColors.cardLight,
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(
                  AppConstants.defaultBorderRadius,
                ),
                borderSide: BorderSide.none,
              ),
            ),
          ),
          const SizedBox(height: 16),
          if (terms.isEmpty)
            Padding(
              padding: const EdgeInsets.symmetric(
                vertical: AppConstants.largePadding,
              ),
              child: Text(
                localizations.translate('glossary_intro'),
                style: GoogleFonts.nunito(
                  fontSize: 16,
                  color: AppColors.textSecondaryLight,
                ),
                textAlign: TextAlign.center,
              ),
            )
          else
            Card(
              color: AppColors.cardLight,
              elevation: AppConstants.cardElevation,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(
                  AppConstants.cardBorderRadius,
                ),
              ),
              child: Column(
                children: [
                  for (var i = 0; i < terms.length; i++) ...[
                    if (i > 0) const Divider(height: 1),
                    _GlossaryTermTile(
                      term: terms[i],
                      languageCode: languageCode,
                    ),
                  ],
                ],
              ),
            ),
          const SizedBox(height: 32),
        ],
      ),
    );
  }
}

class _GlossaryTermTile extends StatelessWidget {
  final GlossaryTerm term;
  final String languageCode;

  const _GlossaryTermTile({required this.term, required this.languageCode});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // The term stays English and left-to-right even in the
          // Arabic (RTL) UI, matching how it appears in questions
          // and code.
          Directionality(
            textDirection: TextDirection.ltr,
            child: Align(
              alignment: Alignment.centerLeft,
              child: Text(
                term.term,
                style: GoogleFonts.nunito(
                  fontSize: 16,
                  fontWeight: FontWeight.w800,
                  color: AppColors.primaryDark,
                ),
              ),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            term.explanationForLanguage(languageCode),
            style: GoogleFonts.nunito(
              fontSize: 15,
              color: AppColors.textPrimaryLight,
            ),
          ),
        ],
      ),
    );
  }
}
