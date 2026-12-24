import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sanad_lingo/features/quiz/widgets/code_challenge_widget.dart';

void main() {
  const pythonChallenge = CodeChallenge(
    id: 'py_test_greet',
    language: 'Python',
    title: 'Greet Function',
    prompt: 'Define greet(name), return a greeting, and print it.',
    starterCode: 'def greet(name):\n    pass\n',
    hint: 'Use return and print(greet("Sanad")).',
    expectedPatterns: [
      r'def\s+greet\s*\(\s*\w+\s*\)\s*:',
      r'return\s+',
      r'print\s*\(',
    ],
    sampleOutput: 'Hello, Sanad!',
  );

  const sqlChallenge = CodeChallenge(
    id: 'sql_test_select',
    language: 'SQL',
    title: 'Select Learners',
    prompt: 'Select name from learners where xp > 100.',
    starterCode: '-- SQL query',
    hint: 'Use SELECT name FROM learners WHERE xp > 100;',
    expectedPatterns: [
      r'select\s+name',
      r'from\s+learners',
      r'where\s+xp\s*>\s*100',
    ],
    sampleOutput: 'Amina',
  );

  group('CodeChallengeValidator', () {
    test('passes when all expected patterns match', () {
      const solution = '''
def greet(name):
    return f"Hello, {name}!"

print(greet("Sanad"))
''';
      final result = CodeChallengeValidator.validate(pythonChallenge, solution);

      expect(result.passed, isTrue);
      expect(result.failedPatterns, isEmpty);
      expect(result.output, 'Hello, Sanad!');
      expect(result.hint, isNull);
    });

    test('fails with helpful message when editor is empty', () {
      final result = CodeChallengeValidator.validate(pythonChallenge, '   \n ');

      expect(result.passed, isFalse);
      expect(result.message, contains('empty'));
      expect(result.hint, pythonChallenge.hint);
      expect(result.failedPatterns.length, 3);
    });

    test('fails when starter code is unmodified', () {
      final result = CodeChallengeValidator.validate(
        pythonChallenge,
        pythonChallenge.starterCode,
      );

      expect(result.passed, isFalse);
      expect(result.message, contains('starter code'));
      expect(result.hint, pythonChallenge.hint);
      expect(result.failedPatterns.length, 2);
    });

    test('fails with partial progress when some patterns are missing', () {
      const partialSolution = '''
def greet(name):
    return "Hi " + name
''';
      final result = CodeChallengeValidator.validate(
        pythonChallenge,
        partialSolution,
      );

      expect(result.passed, isFalse);
      expect(result.message, contains('2 of 3'));
      expect(result.failedPatterns, hasLength(1));
      expect(result.hint, pythonChallenge.hint);
    });

    test('validates SQL case-insensitively', () {
      const solution = 'SELECT name FROM learners WHERE xp > 100;';
      final result = CodeChallengeValidator.validate(sqlChallenge, solution);

      expect(result.passed, isTrue);
      expect(result.output, 'Amina');
    });

    test('falls back safely to substring match for invalid regex patterns', () {
      const challengeWithInvalidRegex = CodeChallenge(
        id: 'invalid_regex',
        language: 'Dart',
        title: 'Bracket Check',
        prompt: 'Include [1, 2',
        starterCode: '',
        hint: 'Add [1, 2',
        expectedPatterns: ['[1, 2'],
        sampleOutput: 'ok',
      );

      final passResult = CodeChallengeValidator.validate(
        challengeWithInvalidRegex,
        'final list = [1, 2];',
      );
      expect(passResult.passed, isTrue);

      final failResult = CodeChallengeValidator.validate(
        challengeWithInvalidRegex,
        'final list = [];',
      );
      expect(failResult.passed, isFalse);
    });
  });

  group('CodeChallengeWidget', () {
    testWidgets('runs check, toggles hint, and resets code', (tester) async {
      bool completedCalled = false;

      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SingleChildScrollView(
              child: CodeChallengeWidget(
                challenge: pythonChallenge,
                onCompleted: () => completedCalled = true,
              ),
            ),
          ),
        ),
      );

      expect(find.text('Greet Function'), findsOneWidget);
      expect(find.byKey(const Key('code_challenge_hint_card')), findsNothing);

      // Toggle hint
      await tester.tap(find.byKey(const Key('code_challenge_hint_button')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('code_challenge_hint_card')), findsOneWidget);

      // Enter valid solution and run check
      await tester.enterText(
        find.byKey(const Key('code_challenge_editor')),
        'def greet(name):\n    return "Hi"\nprint(greet("Sanad"))',
      );
      await tester.tap(find.byKey(const Key('code_challenge_run_button')));
      await tester.pumpAndSettle();

      expect(completedCalled, isTrue);
      expect(find.text('Challenge Passed!'), findsOneWidget);
      expect(find.text('> Hello, Sanad!'), findsOneWidget);

      // Reset code clears feedback
      await tester.tap(find.byKey(const Key('code_challenge_reset_button')));
      await tester.pumpAndSettle();
      expect(
        find.byKey(const Key('code_challenge_feedback_panel')),
        findsNothing,
      );
    });
  });
}
