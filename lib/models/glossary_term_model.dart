/// One key term in a course track's glossary.
///
/// The [term] itself always stays in English: lesson questions are
/// written in English, so the point of the glossary is to recognize
/// the English word when it appears in a question. The definition
/// is authored in English and Arabic only, mirroring
/// `LocalizedText` in `capstone_project_model.dart`: Spanish and
/// French learners deliberately fall back to the English definition
/// (the surrounding UI chrome is translated in all four locales via
/// `assets/l10n/`), which is more honest than machine-guessing a
/// translation of 16 glossaries.
class GlossaryTerm {
  /// The English term as it appears in questions and code, e.g.
  /// `goroutine` or `GROUP BY`. Always shown left-to-right.
  final String term;

  /// Short, accurate English definition of [term].
  final String definitionEn;

  /// Arabic explanation of [term]: real Arabic prose, not a
  /// transliteration of the English term.
  final String explanationAr;

  const GlossaryTerm(this.term, this.definitionEn, this.explanationAr);

  /// The Arabic explanation for `ar`, the English definition for
  /// every other language code (including the es/fr fallback
  /// described above).
  String explanationForLanguage(String languageCode) =>
      languageCode == 'ar' ? explanationAr : definitionEn;
}
