import 'package:flutter/material.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../models/code_challenge_model.dart';

export '../../../models/code_challenge_model.dart';

class CodeChallengeWidget extends StatefulWidget {
  final CodeChallenge challenge;
  final VoidCallback? onCompleted;
  final ValueChanged<CodeValidationResult>? onValidated;

  const CodeChallengeWidget({
    super.key,
    required this.challenge,
    this.onCompleted,
    this.onValidated,
  });

  @override
  State<CodeChallengeWidget> createState() => _CodeChallengeWidgetState();
}

class _CodeChallengeWidgetState extends State<CodeChallengeWidget> {
  static const Color _editorBg = Color(0xFF1E1E2E);
  static const Color _editorHeaderBg = Color(0xFF181825);
  static const Color _editorTagBg = Color(0xFF313244);
  static const Color _editorLineNumberColor = Color(0xFF6C7086);
  static const Color _editorTextColor = Color(0xFFCDD6F4);
  static const Color _consoleBg = Color(0xFF11111B);
  static const String _codeFontFamily = 'IBM Plex Mono';

  late TextEditingController _controller;
  CodeValidationResult? _result;
  bool _showHint = false;
  bool _hasCompleted = false;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.challenge.starterCode);
    _controller.addListener(_onCodeChanged);
  }

  @override
  void didUpdateWidget(covariant CodeChallengeWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.challenge.id != widget.challenge.id) {
      _controller.removeListener(_onCodeChanged);
      _controller.text = widget.challenge.starterCode;
      _controller.addListener(_onCodeChanged);
      setState(() {
        _result = null;
        _showHint = false;
        _hasCompleted = false;
      });
    }
  }

  @override
  void dispose() {
    _controller.removeListener(_onCodeChanged);
    _controller.dispose();
    super.dispose();
  }

  void _onCodeChanged() {
    setState(() {});
  }

  void _runAndCheck() {
    final validation = CodeChallengeValidator.validate(
      widget.challenge,
      _controller.text,
    );

    setState(() {
      _result = validation;
      if (!validation.passed) {
        _showHint = true;
      }
    });

    widget.onValidated?.call(validation);

    if (validation.passed && !_hasCompleted) {
      _hasCompleted = true;
      widget.onCompleted?.call();
    }
  }

  void _resetCode() {
    _controller.text = widget.challenge.starterCode;
    setState(() {
      _result = null;
      _showHint = false;
    });
  }

  void _toggleHint() {
    setState(() {
      _showHint = !_showHint;
    });
  }

  Color _languageColor(String language) {
    final normalized = language.toLowerCase();
    if (normalized == 'html/css') {
      return AppColors.html;
    }
    return AppColors.forLanguage(language);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final langColor = _languageColor(widget.challenge.language);
    final lineCount = '\n'.allMatches(_controller.text).length + 1;
    final visibleLines = lineCount < 6 ? 6 : lineCount;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _buildChallengeHeader(isDark, langColor),
        const SizedBox(height: AppConstants.mediumPadding),
        _buildCodeEditor(langColor, visibleLines),
        const SizedBox(height: AppConstants.mediumPadding),
        _buildActionButtons(),
        if (_showHint) ...[
          const SizedBox(height: AppConstants.mediumPadding),
          _buildHintCard(isDark),
        ],
        if (_result != null) ...[
          const SizedBox(height: AppConstants.mediumPadding),
          _buildFeedbackPanel(_result!, isDark),
        ],
      ],
    );
  }

  Widget _buildChallengeHeader(bool isDark, Color langColor) {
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
            children: [
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 4,
                ),
                decoration: BoxDecoration(
                  color: langColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(
                    color: langColor.withValues(alpha: 0.4),
                  ),
                ),
                child: Text(
                  widget.challenge.language,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                    color: langColor,
                  ),
                ),
              ),
              const SizedBox(width: AppConstants.smallPadding),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 8,
                  vertical: 4,
                ),
                decoration: BoxDecoration(
                  color: isDark
                      ? AppColors.surfaceDark
                      : AppColors.surfaceLight,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  widget.challenge.difficulty,
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w600,
                    color: isDark
                        ? AppColors.textSecondaryDark
                        : AppColors.textSecondaryLight,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            widget.challenge.title,
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.w800,
              color: isDark
                  ? AppColors.textPrimaryDark
                  : AppColors.textPrimaryLight,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            widget.challenge.prompt,
            style: TextStyle(
              fontSize: 14,
              height: 1.5,
              color: isDark
                  ? AppColors.textSecondaryDark
                  : AppColors.textSecondaryLight,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCodeEditor(Color langColor, int visibleLines) {
    return Container(
      decoration: BoxDecoration(
        color: _editorBg,
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.18),
            blurRadius: 10,
            offset: const Offset(0, 3),
          ),
        ],
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            color: _editorHeaderBg,
            child: Row(
              children: [
                _buildWindowDot(const Color(0xFFF38BA8)),
                const SizedBox(width: 6),
                _buildWindowDot(const Color(0xFFF9E2AF)),
                const SizedBox(width: 6),
                _buildWindowDot(const Color(0xFFA6E3A1)),
                const Spacer(),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 3,
                  ),
                  decoration: BoxDecoration(
                    color: _editorTagBg,
                    borderRadius: BorderRadius.circular(6),
                  ),
                  child: Text(
                    widget.challenge.language.toLowerCase(),
                    style: const TextStyle(
                      fontFamily: _codeFontFamily,
                      fontSize: 11,
                      fontWeight: FontWeight.w500,
                      color: Color(0xFFBAC2DE),
                    ),
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Padding(
                  padding: const EdgeInsets.only(right: 14, top: 2),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: List.generate(
                      visibleLines,
                      (index) => Text(
                        '${index + 1}'.padLeft(2),
                        style: const TextStyle(
                          fontFamily: _codeFontFamily,
                          fontSize: 13,
                          height: 1.6,
                          color: _editorLineNumberColor,
                        ),
                      ),
                    ),
                  ),
                ),
                Expanded(
                  child: TextField(
                    key: const Key('code_challenge_editor'),
                    controller: _controller,
                    maxLines: null,
                    minLines: 6,
                    keyboardType: TextInputType.multiline,
                    autocorrect: false,
                    enableSuggestions: false,
                    cursorColor: langColor,
                    style: const TextStyle(
                      fontFamily: _codeFontFamily,
                      fontSize: 14,
                      height: 1.6,
                      color: _editorTextColor,
                    ),
                    decoration: const InputDecoration(
                      isDense: true,
                      contentPadding: EdgeInsets.zero,
                      border: InputBorder.none,
                      hintText: '// Write your code here...',
                      hintStyle: TextStyle(
                        fontFamily: _codeFontFamily,
                        fontSize: 14,
                        color: _editorLineNumberColor,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildWindowDot(Color color) {
    return Container(
      width: 10,
      height: 10,
      decoration: BoxDecoration(
        color: color,
        shape: BoxShape.circle,
      ),
    );
  }

  Widget _buildActionButtons() {
    return Wrap(
      spacing: 10,
      runSpacing: 10,
      children: [
        ElevatedButton.icon(
          key: const Key('code_challenge_run_button'),
          onPressed: _runAndCheck,
          icon: const Icon(Icons.play_arrow_rounded, size: 20),
          label: const Text('Run & Check'),
          style: ElevatedButton.styleFrom(
            backgroundColor: AppColors.primary,
            foregroundColor: Colors.white,
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
            textStyle: const TextStyle(
              fontWeight: FontWeight.w700,
              fontSize: 14,
            ),
          ),
        ),
        OutlinedButton.icon(
          key: const Key('code_challenge_hint_button'),
          onPressed: _toggleHint,
          icon: Icon(
            _showHint
                ? Icons.lightbulb_rounded
                : Icons.lightbulb_outline_rounded,
            size: 18,
          ),
          label: Text(_showHint ? 'Hide Hint' : 'Show Hint'),
          style: OutlinedButton.styleFrom(
            foregroundColor: AppColors.secondary,
            side: const BorderSide(color: AppColors.secondary, width: 1.5),
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
            textStyle: const TextStyle(
              fontWeight: FontWeight.w700,
              fontSize: 14,
            ),
          ),
        ),
        TextButton.icon(
          key: const Key('code_challenge_reset_button'),
          onPressed: _resetCode,
          icon: const Icon(Icons.refresh_rounded, size: 18),
          label: const Text('Reset Code'),
          style: TextButton.styleFrom(
            foregroundColor: AppColors.textSecondary,
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
            textStyle: const TextStyle(
              fontWeight: FontWeight.w600,
              fontSize: 14,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildHintCard(bool isDark) {
    return Container(
      key: const Key('code_challenge_hint_card'),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.accent.withValues(alpha: isDark ? 0.14 : 0.16),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          color: AppColors.accentDark.withValues(alpha: 0.45),
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(
            Icons.tips_and_updates_rounded,
            color: AppColors.warning,
            size: 20,
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Hint',
                  style: TextStyle(
                    fontWeight: FontWeight.w800,
                    fontSize: 13,
                    color: isDark
                        ? AppColors.accentLight
                        : AppColors.textPrimaryLight,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  widget.challenge.hint,
                  style: TextStyle(
                    fontSize: 13,
                    height: 1.45,
                    color: isDark
                        ? AppColors.textPrimaryDark
                        : AppColors.textPrimaryLight,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFeedbackPanel(CodeValidationResult result, bool isDark) {
    final statusColor = result.passed ? AppColors.success : AppColors.error;

    return Container(
      key: const Key('code_challenge_feedback_panel'),
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: statusColor.withValues(alpha: isDark ? 0.12 : 0.08),
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        border: Border.all(color: statusColor, width: 1.5),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                result.passed
                    ? Icons.check_circle_rounded
                    : Icons.error_outline_rounded,
                color: statusColor,
                size: 22,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  result.passed ? 'Challenge Passed!' : 'Not Quite Yet',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w800,
                    color: statusColor,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            result.message,
            style: TextStyle(
              fontSize: 14,
              height: 1.4,
              color: isDark
                  ? AppColors.textPrimaryDark
                  : AppColors.textPrimaryLight,
            ),
          ),
          const SizedBox(height: 12),
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: _consoleBg,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'CONSOLE OUTPUT',
                  style: TextStyle(
                    fontFamily: _codeFontFamily,
                    fontSize: 10,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 1.0,
                    color: _editorLineNumberColor,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  '> ${result.output}',
                  style: TextStyle(
                    fontFamily: _codeFontFamily,
                    fontSize: 13,
                    height: 1.5,
                    color: result.passed
                        ? const Color(0xFFA6E3A1)
                        : const Color(0xFFF38BA8),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
