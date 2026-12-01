import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/question_model.dart';

class FillInBlankWidget extends StatefulWidget {
  final QuestionModel question;
  final ValueChanged<String> onAnswerSubmitted;
  final bool isEnabled;

  const FillInBlankWidget({
    super.key,
    required this.question,
    required this.onAnswerSubmitted,
    required this.isEnabled,
  });

  @override
  State<FillInBlankWidget> createState() => _FillInBlankWidgetState();
}

class _FillInBlankWidgetState extends State<FillInBlankWidget> {
  late TextEditingController _controller;
  bool _hasSubmitted = false;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final code = widget.question.code ?? '';
    final parts = code.split('____');

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(AppConstants.defaultPadding),
          decoration: BoxDecoration(
            color: const Color(0xFF1E1E2E),
            borderRadius:
                BorderRadius.circular(AppConstants.defaultBorderRadius),
          ),
          child: Wrap(
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              for (int i = 0; i < parts.length; i++) ...[
                Text(
                  parts[i],
                  style: GoogleFonts.ibmPlexMono(
                    fontSize: 16,
                    color: const Color(0xFFCDD6F4),
                  ),
                ),
                if (i < parts.length - 1)
                  Container(
                    constraints: const BoxConstraints(minWidth: 100),
                    margin: const EdgeInsets.symmetric(horizontal: 4),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      color: const Color(0xFF313244),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: _controller.text.isNotEmpty
                            ? AppColors.secondary
                            : const Color(0xFF45475A),
                        width: 1.5,
                      ),
                    ),
                    child: IntrinsicWidth(
                      child: TextField(
                        controller: _controller,
                        enabled: widget.isEnabled && !_hasSubmitted,
                        style: GoogleFonts.ibmPlexMono(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                          color: AppColors.secondary,
                        ),
                        decoration: const InputDecoration(
                          border: InputBorder.none,
                          isDense: true,
                          contentPadding: EdgeInsets.zero,
                          hintText: '?',
                          hintStyle: TextStyle(color: Colors.grey),
                        ),
                        textAlign: TextAlign.center,
                        onChanged: (value) {
                          setState(() {});
                          if (value.isNotEmpty && !_hasSubmitted) {
                            _hasSubmitted = true;
                            widget.onAnswerSubmitted(value.trim());
                          }
                        },
                      ),
                    ),
                  ),
              ],
            ],
          ),
        ),
        const SizedBox(height: AppConstants.defaultPadding),
        Text(
          AppLocalizations.of(context).translate('fill_in_blank_hint'),
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w500,
            color: AppColors.textSecondaryLight,
          ),
        ),
      ],
    );
  }
}
