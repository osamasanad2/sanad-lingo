import 'package:flutter/material.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../quiz/widgets/code_challenge_widget.dart';

class CodePlaygroundScreen extends StatefulWidget {
  final String? initialLanguage;

  const CodePlaygroundScreen({
    super.key,
    this.initialLanguage,
  });

  @override
  State<CodePlaygroundScreen> createState() => _CodePlaygroundScreenState();
}

class _CodePlaygroundScreenState extends State<CodePlaygroundScreen> {
  static const List<String> _languages = [
    'Python',
    'JavaScript',
    'Dart',
    'SQL',
    'HTML/CSS',
  ];

  static const Map<String, List<CodeChallenge>> _challengesByLanguage = {
    'Python': [
      CodeChallenge(
        id: 'py_greet',
        language: 'Python',
        title: 'Greet the Learner',
        prompt:
            'Define a function named `greet(name)` that returns a greeting string, and print the result.',
        starterCode: 'def greet(name):\n    # return a greeting\n    pass\n',
        hint:
            'Use `return f"Hello, {name}!"` inside `def greet(name):` and call `print(greet("Sanad"))`.',
        expectedPatterns: [
          r'def\s+greet\s*\(\s*\w+\s*\)\s*:',
          r'return\s+',
          r'print\s*\(',
        ],
        sampleOutput: 'Hello, Sanad!',
      ),
      CodeChallenge(
        id: 'py_even_filter',
        language: 'Python',
        title: 'Filter Even Numbers',
        prompt:
            'Create a list of numbers and use a `for` loop or list comprehension with `% 2 == 0` to collect even numbers.',
        starterCode: 'numbers = [1, 2, 3, 4, 5, 6]\n# filter even numbers\n',
        hint:
            'Try `evens = [n for n in numbers if n % 2 == 0]` and then `print(evens)`.',
        expectedPatterns: [
          r'for\s+\w+\s+in\s+',
          r'%\s*2\s*==\s*0',
          r'print\s*\(',
        ],
        sampleOutput: '[2, 4, 6]',
        difficulty: 'Intermediate',
      ),
    ],
    'JavaScript': [
      CodeChallenge(
        id: 'js_double',
        language: 'JavaScript',
        title: 'Double a Number',
        prompt:
            'Write a `double` function (or arrow function) that multiplies its input by 2 and logs the result with `console.log`.',
        starterCode: '// Write a function to double a number\n',
        hint:
            'Use `const double = (n) => n * 2;` and call `console.log(double(7));`.',
        expectedPatterns: [
          r'(function\s+double|const\s+double|let\s+double)',
          r'\*\s*2',
          r'console\.log\s*\(',
        ],
        sampleOutput: '14',
      ),
      CodeChallenge(
        id: 'js_array_map',
        language: 'JavaScript',
        title: 'Transform an Array',
        prompt:
            'Use `.map()` on an array of prices to add a tax or transform each value, then log the new array.',
        starterCode: 'const prices = [10, 20, 30];\n// use map()\n',
        hint:
            'Try `const updated = prices.map(p => p * 2);` followed by `console.log(updated);`.',
        expectedPatterns: [
          r'\.map\s*\(',
          r'=>|function',
          r'console\.log\s*\(',
        ],
        sampleOutput: '[20, 40, 60]',
        difficulty: 'Intermediate',
      ),
    ],
    'Dart': [
      CodeChallenge(
        id: 'dart_main_sum',
        language: 'Dart',
        title: 'Sum Two Numbers',
        prompt:
            'Write a `main()` function that declares two `int` variables, adds them together, and prints the sum.',
        starterCode: 'void main() {\n  // declare ints and print their sum\n}\n',
        hint:
            'Inside `void main()`, write `final a = 5; final b = 7; print(a + b);` or use `int a = 5;`.',
        expectedPatterns: [
          r'void\s+main\s*\(\s*\)',
          r'\+',
          r'print\s*\(',
        ],
        sampleOutput: '12',
      ),
      CodeChallenge(
        id: 'dart_class',
        language: 'Dart',
        title: 'Create a Learner Class',
        prompt:
            'Define a `class Learner` with a `final String name;` field and a constructor.',
        starterCode: '// Define class Learner\n',
        hint:
            'Write `class Learner { final String name; Learner(this.name); }`.',
        expectedPatterns: [
          r'class\s+Learner',
          r'String\s+name',
          r'Learner\s*\(',
        ],
        sampleOutput: 'Learner("Sanad") initialized',
        difficulty: 'Intermediate',
      ),
    ],
    'SQL': [
      CodeChallenge(
        id: 'sql_select_where',
        language: 'SQL',
        title: 'Query Active Learners',
        prompt:
            'Write a `SELECT` query to fetch `name` and `xp` from the `learners` table where `xp > 100`.',
        starterCode: '-- Write your SQL query below\n',
        hint: 'Use `SELECT name, xp FROM learners WHERE xp > 100;`.',
        expectedPatterns: [
          r'select\s+',
          r'from\s+learners',
          r'where\s+xp\s*>\s*100',
        ],
        sampleOutput: 'name: "Amina", xp: 250 | name: "Omar", xp: 180',
      ),
      CodeChallenge(
        id: 'sql_order_limit',
        language: 'SQL',
        title: 'Top 3 Leaderboard',
        prompt:
            'Select all columns from `learners`, ordered by `xp DESC`, and limit the result to 3 rows.',
        starterCode: 'SELECT * FROM learners\n-- add ORDER BY and LIMIT\n',
        hint: 'Add `ORDER BY xp DESC LIMIT 3;` to your query.',
        expectedPatterns: [
          r'select\s+',
          r'order\s+by\s+xp\s+desc',
          r'limit\s+3',
        ],
        sampleOutput: '1. Amina (250 XP), 2. Omar (180 XP), 3. Lina (140 XP)',
        difficulty: 'Intermediate',
      ),
    ],
    'HTML/CSS': [
      CodeChallenge(
        id: 'html_card',
        language: 'HTML/CSS',
        title: 'Build a Heading & Button',
        prompt:
            'Create an `<h1>` heading and a `<button>` element inside a `<div>` container.',
        starterCode: '<div>\n  <!-- Add h1 and button -->\n</div>\n',
        hint:
            'Inside `<div>`, add `<h1>Welcome</h1>` and `<button>Start</button>`.',
        expectedPatterns: [
          r'<div[^>]*>',
          r'<h1[^>]*>.*</h1>',
          r'<button[^>]*>.*</button>',
        ],
        sampleOutput: 'Rendered <div> with <h1> heading and <button>',
      ),
      CodeChallenge(
        id: 'css_button_style',
        language: 'HTML/CSS',
        title: 'Style a Primary Button',
        prompt:
            'Write a `.btn` CSS rule that sets `background-color`, `color`, and `border-radius`.',
        starterCode: '.btn {\n  /* Add styles here */\n}\n',
        hint:
            'Add `background-color: #58CC02; color: white; border-radius: 12px;` inside `.btn { ... }`.',
        expectedPatterns: [
          r'\.btn\s*\{',
          r'background(-color)?\s*:',
          r'border-radius\s*:',
        ],
        sampleOutput: 'Applied .btn styles (rounded primary button)',
        difficulty: 'Intermediate',
      ),
    ],
  };

  late String _selectedLanguage;
  int _selectedChallengeIndex = 0;
  final Set<String> _completedChallengeIds = {};

  @override
  void initState() {
    super.initState();
    if (widget.initialLanguage != null &&
        _languages.contains(widget.initialLanguage)) {
      _selectedLanguage = widget.initialLanguage!;
    } else {
      _selectedLanguage = _languages.first;
    }
  }

  int get _totalChallenges => _challengesByLanguage.values.fold(
        0,
        (sum, list) => sum + list.length,
      );

  List<CodeChallenge> get _currentChallenges =>
      _challengesByLanguage[_selectedLanguage] ?? const [];

  CodeChallenge get _activeChallenge =>
      _currentChallenges[_selectedChallengeIndex];

  void _selectLanguage(String language) {
    if (_selectedLanguage == language) return;
    setState(() {
      _selectedLanguage = language;
      _selectedChallengeIndex = 0;
    });
  }

  void _markChallengeCompleted(String challengeId) {
    setState(() {
      _completedChallengeIds.add(challengeId);
    });
  }

  Color _languageColor(String language) {
    if (language.toLowerCase() == 'html/css') {
      return AppColors.html;
    }
    return AppColors.forLanguage(language);
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final completedCount = _completedChallengeIds.length;
    final progress =
        _totalChallenges == 0 ? 0.0 : completedCount / _totalChallenges;

    return Scaffold(
      appBar: AppBar(
        title: const Text(
          'Code Playground',
          style: TextStyle(fontWeight: FontWeight.w800),
        ),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: Center(
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color: AppColors.primary.withValues(alpha: 0.14),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(
                      Icons.emoji_events_rounded,
                      size: 16,
                      color: AppColors.primary,
                    ),
                    const SizedBox(width: 6),
                    Text(
                      '$completedCount / $_totalChallenges',
                      style: const TextStyle(
                        fontWeight: FontWeight.w800,
                        fontSize: 13,
                        color: AppColors.primary,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(AppConstants.defaultPadding),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _buildProgressBanner(isDark, completedCount, progress),
              const SizedBox(height: AppConstants.defaultPadding),
              _buildLanguageSelector(isDark),
              const SizedBox(height: AppConstants.mediumPadding),
              _buildChallengeSelector(isDark),
              const SizedBox(height: AppConstants.defaultPadding),
              CodeChallengeWidget(
                challenge: _activeChallenge,
                onCompleted: () => _markChallengeCompleted(_activeChallenge.id),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildProgressBanner(bool isDark, int completedCount, double progress) {
    return Container(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: isDark ? AppColors.cardDark : AppColors.cardLight,
        borderRadius: BorderRadius.circular(AppConstants.cardBorderRadius),
        border: Border.all(
          color: isDark ? AppColors.borderDark : AppColors.borderLight,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Practice Progress',
                style: TextStyle(
                  fontSize: 15,
                  fontWeight: FontWeight.w800,
                  color: isDark
                      ? AppColors.textPrimaryDark
                      : AppColors.textPrimaryLight,
                ),
              ),
              Text(
                '$completedCount of $_totalChallenges completed',
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w600,
                  color: isDark
                      ? AppColors.textSecondaryDark
                      : AppColors.textSecondaryLight,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 8,
              backgroundColor:
                  isDark ? AppColors.surfaceDark : AppColors.surfaceLight,
              valueColor: const AlwaysStoppedAnimation<Color>(AppColors.primary),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildLanguageSelector(bool isDark) {
    return SizedBox(
      height: 42,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        itemCount: _languages.length,
        separatorBuilder: (_, __) => const SizedBox(width: 8),
        itemBuilder: (context, index) {
          final lang = _languages[index];
          final isSelected = lang == _selectedLanguage;
          final color = _languageColor(lang);

          return ChoiceChip(
            label: Text(lang),
            selected: isSelected,
            onSelected: (_) => _selectLanguage(lang),
            selectedColor: color.withValues(alpha: 0.2),
            backgroundColor: isDark ? AppColors.cardDark : AppColors.cardLight,
            side: BorderSide(
              color: isSelected
                  ? color
                  : (isDark ? AppColors.borderDark : AppColors.borderLight),
              width: isSelected ? 1.5 : 1,
            ),
            labelStyle: TextStyle(
              fontWeight: FontWeight.w700,
              color: isSelected
                  ? color
                  : (isDark
                      ? AppColors.textPrimaryDark
                      : AppColors.textPrimaryLight),
            ),
          );
        },
      ),
    );
  }

  Widget _buildChallengeSelector(bool isDark) {
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: List.generate(_currentChallenges.length, (index) {
        final challenge = _currentChallenges[index];
        final isSelected = index == _selectedChallengeIndex;
        final isDone = _completedChallengeIds.contains(challenge.id);

        return InkWell(
          onTap: () {
            setState(() {
              _selectedChallengeIndex = index;
            });
          },
          borderRadius: BorderRadius.circular(12),
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              color: isSelected
                  ? AppColors.secondary.withValues(alpha: 0.14)
                  : (isDark ? AppColors.cardDark : AppColors.cardLight),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: isSelected
                    ? AppColors.secondary
                    : (isDark ? AppColors.borderDark : AppColors.borderLight),
                width: isSelected ? 1.5 : 1,
              ),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  isDone
                      ? Icons.check_circle_rounded
                      : Icons.code_rounded,
                  size: 16,
                  color: isDone
                      ? AppColors.success
                      : (isSelected
                          ? AppColors.secondary
                          : AppColors.textSecondary),
                ),
                const SizedBox(width: 6),
                Text(
                  '${index + 1}. ${challenge.title}',
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: isSelected ? FontWeight.w700 : FontWeight.w600,
                    color: isDark
                        ? AppColors.textPrimaryDark
                        : AppColors.textPrimaryLight,
                  ),
                ),
              ],
            ),
          ),
        );
      }),
    );
  }
}
