import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:sanad_lingo/core/theme/app_localizations.dart';
import 'package:sanad_lingo/data/capstone_projects.dart';
import 'package:sanad_lingo/features/capstone/screens/capstone_project_screen.dart';
import 'package:sanad_lingo/models/capstone_project_model.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/services/capstone_progress_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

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

  group('capstone catalog completeness', () {
    test('exactly one capstone per track, covering all 16 tracks', () {
      expect(CapstoneProjects.all, hasLength(16));
      expect(
        CapstoneProjects.all.map((p) => p.courseId).toSet(),
        _courseIds.toSet(),
      );
      expect(
        CapstoneProjects.all.map((p) => p.id).toSet(),
        hasLength(16),
        reason: 'project ids must be unique',
      );
      for (final courseId in _courseIds) {
        final project = CapstoneProjects.forCourse(courseId);
        expect(project, isNotNull, reason: courseId);
        expect(project!.courseId, courseId);
        expect(project.id, '${courseId}_capstone');
      }
      expect(CapstoneProjects.forCourse('cobol'), isNull);
      expect(CapstoneProjects.forCourse(''), isNull);
    });

    test('every brief is complete and localized in English and Arabic', () {
      for (final project in CapstoneProjects.all) {
        final reason = project.id;
        expect(
          project.requirements.length,
          greaterThanOrEqualTo(5),
          reason: reason,
        );
        expect(
          project.milestones.length,
          greaterThanOrEqualTo(3),
          reason: reason,
        );
        expect(
          project.selfCheck.length,
          greaterThanOrEqualTo(4),
          reason: reason,
        );
        expect(project.estimatedHours, inInclusiveRange(3, 20), reason: reason);
        // Beginner-to-intermediate scope only; nothing is pitched
        // as advanced, and no brief needs a backend or payment.
        expect(
          project.difficulty,
          isIn([Difficulty.beginner, Difficulty.intermediate]),
          reason: reason,
        );

        final texts = [
          project.title,
          project.goal,
          ...project.requirements,
          ...project.milestones,
          ...project.selfCheck,
        ];
        for (final text in texts) {
          expect(text.en.trim(), isNotEmpty, reason: reason);
          expect(text.ar.trim(), isNotEmpty, reason: reason);
          // Arabic copy must be a real translation, not the English
          // string pasted into both fields.
          expect(text.ar, isNot(text.en), reason: '$reason: ${text.en}');
        }
      }
    });

    test('es/fr fall back to English brief copy, ar uses Arabic', () {
      const text = LocalizedText('Goal', 'الهدف');
      expect(text.forLanguage('en'), 'Goal');
      expect(text.forLanguage('ar'), 'الهدف');
      expect(text.forLanguage('es'), 'Goal');
      expect(text.forLanguage('fr'), 'Goal');
      expect(text.forLanguage('de'), 'Goal');
    });

    test('capstone UI strings exist in all four locales', () async {
      const keys = [
        'capstone_project',
        'capstone_recommended',
        'capstone_goal',
        'capstone_requirements',
        'capstone_milestones',
        'capstone_self_check',
        'capstone_estimated_hours',
        'capstone_difficulty_beginner',
        'capstone_difficulty_intermediate',
        'capstone_difficulty_advanced',
        'capstone_progress',
        'capstone_complete',
        'capstone_reset',
        'capstone_reset_confirm',
        'capstone_not_found',
      ];
      for (final language in ['en', 'ar', 'es', 'fr']) {
        final raw = await rootBundle.loadString(
          'assets/l10n/app_$language.json',
        );
        final translations = jsonDecode(raw) as Map<String, dynamic>;
        for (final key in keys) {
          expect(translations[key], isA<String>(), reason: '$language/$key');
          expect(
            (translations[key] as String).trim(),
            isNotEmpty,
            reason: '$language/$key',
          );
        }
        expect(
          translations['capstone_estimated_hours'],
          contains('{hours}'),
          reason: language,
        );
        expect(
          translations['capstone_progress'],
          allOf(contains('{done}'), contains('{total}')),
          reason: language,
        );
      }
    });
  });

  group('checklist progress logic', () {
    final project = CapstoneProjects.forCourse('python')!;

    test('item ids are unique and cover every section', () {
      expect(
        project.checklistItemIds.toSet(),
        hasLength(project.checklistItemCount),
      );
      expect(
        project.checklistItemCount,
        project.requirements.length +
            project.milestones.length +
            project.selfCheck.length,
      );
      expect(
        project.checklistItemIds,
        contains(CapstoneProject.itemId(CapstoneSection.requirements, 0)),
      );
      expect(
        project.checklistItemIds,
        contains(CapstoneProject.itemId(CapstoneSection.selfCheck, 0)),
      );
    });

    test('checked count ignores unknown ids and completion is exact', () {
      expect(project.checkedCount({}), 0);
      expect(project.progressFraction({}), 0);
      expect(project.isComplete({}), isFalse);

      final one = {project.checklistItemIds.first, 'bogus-99'};
      expect(project.checkedCount(one), 1);
      expect(
        project.progressFraction(one),
        closeTo(1 / project.checklistItemCount, 0.0001),
      );
      expect(project.isComplete(one), isFalse);

      final all = {...project.checklistItemIds, 'bogus-99'};
      expect(project.checkedCount(all), project.checklistItemCount);
      expect(project.progressFraction(all), 1);
      expect(project.isComplete(all), isTrue);
    });
  });

  group('CapstoneProgressService persistence', () {
    setUp(() {
      SharedPreferences.setMockInitialValues({});
    });

    test('check, reload, uncheck, and per-project isolation', () async {
      final service = CapstoneProgressService();
      expect(await service.loadChecked('python_capstone'), isEmpty);

      await service.setItemChecked(
        projectId: 'python_capstone',
        itemId: 'requirements-0',
        checked: true,
      );
      await service.setItemChecked(
        projectId: 'python_capstone',
        itemId: 'milestones-0',
        checked: true,
      );
      await service.setItemChecked(
        projectId: 'sql_capstone',
        itemId: 'requirements-0',
        checked: true,
      );

      // A fresh service instance reads what was persisted.
      final reloaded = CapstoneProgressService();
      expect(await reloaded.loadChecked('python_capstone'), {
        'requirements-0',
        'milestones-0',
      });
      expect(await reloaded.loadChecked('sql_capstone'), {'requirements-0'});

      await reloaded.setItemChecked(
        projectId: 'python_capstone',
        itemId: 'requirements-0',
        checked: false,
      );
      expect(await reloaded.loadChecked('python_capstone'), {'milestones-0'});

      await reloaded.clearProject('python_capstone');
      expect(await reloaded.loadChecked('python_capstone'), isEmpty);
      // Clearing one project leaves the other untouched.
      expect(await reloaded.loadChecked('sql_capstone'), {'requirements-0'});
    });

    test('corrupt stored data reads as empty and is overwritten', () async {
      SharedPreferences.setMockInitialValues({
        CapstoneProgressService.storageKey: 'not json at all',
      });
      final service = CapstoneProgressService();
      expect(await service.loadChecked('python_capstone'), isEmpty);

      await service.setItemChecked(
        projectId: 'python_capstone',
        itemId: 'selfCheck-0',
        checked: true,
      );
      expect(await service.loadChecked('python_capstone'), {'selfCheck-0'});
    });
  });

  group('CapstoneProjectScreen', () {
    // The real AppLocalizations delegate loads JSON from the asset
    // bundle, which does not complete inside the fake-async widget
    // test zone. Load the real English strings once here (real
    // async) and serve them through a synchronous delegate; the
    // asset files themselves are covered by the l10n test above.
    late Map<String, String> enTranslations;

    setUpAll(() async {
      final raw = await rootBundle.loadString('assets/l10n/app_en.json');
      enTranslations = (jsonDecode(raw) as Map<String, dynamic>).map(
        (key, value) => MapEntry(key, value.toString()),
      );
    });

    setUp(() {
      SharedPreferences.setMockInitialValues({});
      GoogleFonts.config.allowRuntimeFetching = false;
    });

    Widget app(String courseId) => MaterialApp(
      locale: const Locale('en'),
      supportedLocales: const [Locale('en'), Locale('ar')],
      localizationsDelegates: [
        _SyncLocalizationsDelegate(enTranslations),
        ...GlobalMaterialLocalizations.delegates,
      ],
      home: CapstoneProjectScreen(courseId: courseId),
    );

    testWidgets('shows the brief and persists a checked item', (tester) async {
      tester.view.physicalSize = const Size(1200, 4000);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(app('python'));
      await tester.pumpAndSettle();

      final project = CapstoneProjects.forCourse('python')!;
      expect(find.text(project.title.en), findsOneWidget);
      expect(find.text(project.goal.en), findsOneWidget);
      expect(find.text('Requirements'), findsOneWidget);
      expect(find.text('Milestones'), findsOneWidget);
      expect(find.text('Self-Check'), findsOneWidget);
      expect(
        find.text('Progress: 0/${project.checklistItemCount} checked'),
        findsOneWidget,
      );
      expect(find.byType(Checkbox), findsNWidgets(project.checklistItemCount));

      await tester.tap(find.byType(Checkbox).first);
      await tester.pumpAndSettle();

      expect(
        find.text('Progress: 1/${project.checklistItemCount} checked'),
        findsOneWidget,
      );
      expect(await CapstoneProgressService().loadChecked(project.id), {
        CapstoneProject.itemId(CapstoneSection.requirements, 0),
      });
      // Let any pending system-font platform message arrive, then
      // run the frame it schedules, so no transient callback is
      // left when the tree is disposed.
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 100)),
      );
      await tester.pump();
      await tester.pumpAndSettle();
    });

    testWidgets('unknown track shows the not-found message', (tester) async {
      await tester.pumpWidget(app('cobol'));
      await tester.pumpAndSettle();
      expect(
        find.text('No capstone project is available for this track yet.'),
        findsOneWidget,
      );
      expect(find.byType(Checkbox), findsNothing);
    });
  });
}

/// Synchronous [AppLocalizations] backed by already-loaded strings,
/// for widget tests (see the group comment above).
class _SyncLocalizations extends AppLocalizations {
  final Map<String, String> _strings;

  _SyncLocalizations(this._strings) : super(const Locale('en'));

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
  final Map<String, String> _strings;

  const _SyncLocalizationsDelegate(this._strings);

  @override
  bool isSupported(Locale locale) => true;

  @override
  Future<AppLocalizations> load(Locale locale) async =>
      _SyncLocalizations(_strings);

  @override
  bool shouldReload(_SyncLocalizationsDelegate old) => false;
}
