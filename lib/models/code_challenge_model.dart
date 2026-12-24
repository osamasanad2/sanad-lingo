/// Model and validation engine for interactive code challenges.
class CodeChallenge {
  final String id;
  final String language;
  final String title;
  final String prompt;
  final String starterCode;
  final String hint;
  final List<String> expectedPatterns;
  final String sampleOutput;
  final String difficulty;

  const CodeChallenge({
    required this.id,
    required this.language,
    required this.title,
    required this.prompt,
    required this.starterCode,
    required this.hint,
    required this.expectedPatterns,
    required this.sampleOutput,
    this.difficulty = 'Beginner',
  });
}

class CodeValidationResult {
  final bool passed;
  final String message;
  final String output;
  final List<String> failedPatterns;
  final String? hint;

  const CodeValidationResult({
    required this.passed,
    required this.message,
    required this.output,
    this.failedPatterns = const [],
    this.hint,
  });
}

class CodeChallengeValidator {
  CodeChallengeValidator._();

  /// Validates [userCode] against [challenge.expectedPatterns].
  ///
  /// Each pattern in [CodeChallenge.expectedPatterns] is evaluated as a regular
  /// expression (with multi-line support). If a pattern is not a valid regex,
  /// validation safely falls back to a substring check.
  static CodeValidationResult validate(
    CodeChallenge challenge,
    String userCode,
  ) {
    final trimmedCode = userCode.trim();
    if (trimmedCode.isEmpty) {
      return CodeValidationResult(
        passed: false,
        message: 'Your editor is empty. Write some code and try again!',
        output: 'No output — nothing to run yet.',
        failedPatterns: List<String>.from(challenge.expectedPatterns),
        hint: challenge.hint,
      );
    }

    final caseSensitive = !_isCaseInsensitiveLanguage(challenge.language);
    final failedPatterns = <String>[];

    for (final pattern in challenge.expectedPatterns) {
      if (!_matchesPattern(
        trimmedCode,
        pattern,
        caseSensitive: caseSensitive,
      )) {
        failedPatterns.add(pattern);
      }
    }

    if (failedPatterns.isEmpty) {
      return CodeValidationResult(
        passed: true,
        message: 'Awesome job! Your solution passed all checks.',
        output: challenge.sampleOutput,
      );
    }

    if (trimmedCode == challenge.starterCode.trim()) {
      return CodeValidationResult(
        passed: false,
        message:
            'It looks like you haven\'t modified the starter code yet. Give it a try!',
        output: 'Check failed — starter code is incomplete.',
        failedPatterns: failedPatterns,
        hint: challenge.hint,
      );
    }

    final passedCount = challenge.expectedPatterns.length - failedPatterns.length;
    final totalCount = challenge.expectedPatterns.length;

    return CodeValidationResult(
      passed: false,
      message:
          'Almost there! Passed $passedCount of $totalCount checks. Review the hint and try again.',
      output:
          'Check failed ($passedCount/$totalCount checks passed). Keep going!',
      failedPatterns: failedPatterns,
      hint: challenge.hint,
    );
  }

  static bool _isCaseInsensitiveLanguage(String language) {
    final normalized = language.toLowerCase();
    return normalized == 'sql' ||
        normalized == 'html' ||
        normalized == 'html/css';
  }

  static bool _matchesPattern(
    String code,
    String pattern, {
    required bool caseSensitive,
  }) {
    try {
      final regex = RegExp(
        pattern,
        multiLine: true,
        caseSensitive: caseSensitive,
      );
      return regex.hasMatch(code);
    } on FormatException {
      if (caseSensitive) {
        return code.contains(pattern);
      }
      return code.toLowerCase().contains(pattern.toLowerCase());
    }
  }
}
