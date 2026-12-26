import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:sanad_lingo/core/router/app_routes.dart';
import 'package:sanad_lingo/core/theme/app_localizations.dart';
import 'package:sanad_lingo/data/course_glossaries.dart';
import 'package:sanad_lingo/features/glossary/screens/glossary_screen.dart';
import 'package:sanad_lingo/models/glossary_term_model.dart';

const _courseIds = [
  'cpp',
  'csharp',
  'css',
  'dart',
  'go',
  'html',
  'java',
  'javascript',
  'kotlin',
  'php',
  'python',
  'ruby',
  'rust',
  'sql',
  'swift',
  'typescript',
];

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('glossary catalog completeness', () {
    test('all 16 course ids present exactly, in catalog order', () {
      expect(CourseGlossaries.byCourse.keys.toList(), _courseIds);
      for (final courseId in _courseIds) {
        expect(
          CourseGlossaries.forCourse(courseId),
          isNotEmpty,
          reason: courseId,
        );
      }
      expect(CourseGlossaries.forCourse('cobol'), isEmpty);
      expect(CourseGlossaries.forCourse(''), isEmpty);
    });

    test('15-20 terms per track, complete, unique, real Arabic', () {
      final arabicScript = RegExp(r'[\u0600-\u06FF]');
      for (final entry in CourseGlossaries.byCourse.entries) {
        final courseId = entry.key;
        final terms = entry.value;
        expect(
          terms.length,
          inInclusiveRange(15, 20),
          reason: '$courseId has ${terms.length} terms',
        );
        expect(
          terms.map((t) => t.term.toLowerCase()).toSet(),
          hasLength(terms.length),
          reason: '$courseId terms must be unique within the track',
        );
        for (final term in terms) {
          final reason = '$courseId/${term.term}';
          expect(term.term.trim(), isNotEmpty, reason: reason);
          expect(term.definitionEn.trim(), isNotEmpty, reason: reason);
          expect(term.explanationAr.trim(), isNotEmpty, reason: reason);
          // Arabic explanation must be a real Arabic explanation,
          // not the English definition pasted into both fields and
          // not a transliteration of the term.
          expect(term.explanationAr, isNot(term.definitionEn), reason: reason);
          expect(
            arabicScript.hasMatch(term.explanationAr),
            isTrue,
            reason: '$reason: explanation has no Arabic script',
          );
        }
      }
    });

    test('ar uses Arabic explanation, es/fr fall back to English', () {
      const term = GlossaryTerm(
        'goroutine',
        'A lightweight thread.',
        'خيط خفيف.',
      );
      expect(term.explanationForLanguage('ar'), 'خيط خفيف.');
      expect(term.explanationForLanguage('en'), 'A lightweight thread.');
      expect(term.explanationForLanguage('es'), 'A lightweight thread.');
      expect(term.explanationForLanguage('fr'), 'A lightweight thread.');
      expect(term.explanationForLanguage('de'), 'A lightweight thread.');
    });

    test('glossary route pattern and path builder', () {
      expect(AppRoutes.glossary, '/glossary/:courseId');
      expect(AppRoutes.glossaryPath('go'), '/glossary/go');
      expect(AppRoutes.glossaryPath('cpp'), '/glossary/cpp');
    });

    test('glossary UI strings exist in all four locales', () async {
      for (final language in ['en', 'ar', 'es', 'fr']) {
        final raw = await rootBundle.loadString(
          'assets/l10n/app_$language.json',
        );
        final translations = jsonDecode(raw) as Map<String, dynamic>;
        for (final key in ['glossary', 'glossary_intro']) {
          expect(translations[key], isA<String>(), reason: '$language/$key');
          expect(
            (translations[key] as String).trim(),
            isNotEmpty,
            reason: '$language/$key',
          );
        }
      }
    });
  });

  group('GlossaryScreen', () {
    // The real AppLocalizations delegate loads JSON from the asset
    // bundle, which does not complete inside the fake-async widget
    // test zone. Load the real strings once here (real async) and
    // serve them through a synchronous delegate; the asset files
    // themselves are covered by the l10n test above.
    late Map<String, Map<String, String>> translationsByLanguage;

    setUpAll(() async {
      translationsByLanguage = {};
      for (final language in ['en', 'ar', 'es', 'fr']) {
        final raw = await rootBundle.loadString(
          'assets/l10n/app_$language.json',
        );
        translationsByLanguage[language] =
            (jsonDecode(raw) as Map<String, dynamic>).map(
              (key, value) => MapEntry(key, value.toString()),
            );
      }
    });

    setUp(() {
      GoogleFonts.config.allowRuntimeFetching = false;
    });

    Widget app(String courseId, String languageCode) => MaterialApp(
      locale: Locale(languageCode),
      supportedLocales: const [
        Locale('en'),
        Locale('ar'),
        Locale('es'),
        Locale('fr'),
      ],
      localizationsDelegates: [
        _SyncLocalizationsDelegate(translationsByLanguage),
        ...GlobalMaterialLocalizations.delegates,
      ],
      home: GlossaryScreen(courseId: courseId),
    );

    Future<void> settleFonts(WidgetTester tester) async {
      // Let any pending system-font platform message arrive, then
      // run the frame it schedules, so no transient callback is
      // left when the tree is disposed.
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 100)),
      );
      await tester.pump();
      await tester.pumpAndSettle();
    }

    testWidgets('English UI lists terms with English definitions', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(1200, 6000);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(app('go', 'en'));
      await tester.pumpAndSettle();

      expect(find.text('Key Terms Glossary'), findsWidgets);
      expect(
        find.text(translationsByLanguage['en']!['glossary_intro']!),
        findsOneWidget,
      );
      for (final term in CourseGlossaries.forCourse('go')) {
        expect(find.text(term.term), findsOneWidget, reason: term.term);
        expect(find.text(term.definitionEn), findsOneWidget, reason: term.term);
        expect(find.text(term.explanationAr), findsNothing, reason: term.term);
      }
      await settleFonts(tester);
    });

    testWidgets('Arabic UI keeps English terms, Arabic explanations', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(1200, 6000);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(app('sql', 'ar'));
      await tester.pumpAndSettle();

      expect(
        find.text(translationsByLanguage['ar']!['glossary']!),
        findsWidgets,
      );
      for (final term in CourseGlossaries.forCourse('sql')) {
        expect(find.text(term.term), findsOneWidget, reason: term.term);
        expect(
          find.text(term.explanationAr),
          findsOneWidget,
          reason: term.term,
        );
        expect(find.text(term.definitionEn), findsNothing, reason: term.term);
      }
      await settleFonts(tester);
    });

    testWidgets('Spanish UI falls back to English definitions', (tester) async {
      tester.view.physicalSize = const Size(1200, 6000);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(app('python', 'es'));
      await tester.pumpAndSettle();

      expect(
        find.text(translationsByLanguage['es']!['glossary_intro']!),
        findsOneWidget,
      );
      final first = CourseGlossaries.forCourse('python').first;
      expect(find.text(first.term), findsOneWidget);
      expect(find.text(first.definitionEn), findsOneWidget);
      expect(find.text(first.explanationAr), findsNothing);
      await settleFonts(tester);
    });

    testWidgets('search filters terms and unknown track is graceful', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(1200, 6000);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(app('go', 'en'));
      await tester.pumpAndSettle();
      expect(find.text('goroutine'), findsOneWidget);
      expect(find.text('channel'), findsOneWidget);

      // Search also matches the Arabic explanation, so an Arabic
      // query finds the English term. (Searching the term itself
      // would also match the text field's own EditableText.)
      await tester.enterText(find.byType(TextField), 'خيط خفيف');
      await tester.pumpAndSettle();
      expect(find.text('goroutine'), findsOneWidget);
      expect(find.text('channel'), findsNothing);

      await tester.enterText(find.byType(TextField), 'zzzz-no-match');
      await tester.pumpAndSettle();
      expect(find.text('goroutine'), findsNothing);
      await settleFonts(tester);

      await tester.pumpWidget(app('cobol', 'en'));
      await tester.pumpAndSettle();
      // Intro in the header card plus the empty-state message; no
      // terms and no crash for an unknown course id.
      expect(
        find.text(translationsByLanguage['en']!['glossary_intro']!),
        findsNWidgets(2),
      );
      expect(find.text('goroutine'), findsNothing);
      await settleFonts(tester);
    });
  });
}

/// Synchronous [AppLocalizations] backed by already-loaded strings,
/// for widget tests (see the group comment above).
class _SyncLocalizations extends AppLocalizations {
  final Map<String, String> _strings;

  _SyncLocalizations(super.locale, this._strings);

  @override
  String translate(String key, {Map<String, String>? params}) {
    var translation = _strings[key] ?? key;
    if (params != null) {
      for (final entry in params.entries) {
        translation = translation.replaceAll('{${entry.key}}', entry.value);
      }
    }
    return translation;
  }
}

class _SyncLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  final Map<String, Map<String, String>> _byLanguage;

  const _SyncLocalizationsDelegate(this._byLanguage);

  @override
  bool isSupported(Locale locale) =>
      _byLanguage.containsKey(locale.languageCode);

  @override
  Future<AppLocalizations> load(Locale locale) async =>
      _SyncLocalizations(locale, _byLanguage[locale.languageCode]!);

  @override
  bool shouldReload(_SyncLocalizationsDelegate old) => false;
}
