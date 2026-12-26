import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../core/constants/app_constants.dart';

class CodeBlockWidget extends StatelessWidget {
  final String code;
  final String language;
  final bool showLineNumbers;

  const CodeBlockWidget({
    super.key,
    required this.code,
    this.language = 'code',
    this.showLineNumbers = true,
  });

  @override
  Widget build(BuildContext context) {
    final lines = code.split('\n');

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: const Color(0xFF1E1E2E),
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.15),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildLanguageTag(),
          const SizedBox(height: AppConstants.smallPadding),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                for (int i = 0; i < lines.length; i++)
                  _buildCodeLine(lines[i], i + 1),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildLanguageTag() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: const Color(0xFF313244),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(
        language,
        style: GoogleFonts.ibmPlexMono(
          fontSize: 11,
          fontWeight: FontWeight.w500,
          color: const Color(0xFF6C7086),
        ),
      ),
    );
  }

  Widget _buildCodeLine(String line, int lineNumber) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (showLineNumbers)
            Padding(
              padding: const EdgeInsets.only(right: 16),
              child: Text(
                lineNumber.toString().padLeft(2),
                style: GoogleFonts.ibmPlexMono(
                  fontSize: 13,
                  color: const Color(0xFF45475A),
                ),
              ),
            ),
          Flexible(
            child: RichText(
              text: TextSpan(
                children: _highlightLine(line),
                style: GoogleFonts.ibmPlexMono(
                  fontSize: 14,
                  color: const Color(0xFFCDD6F4),
                  height: 1.6,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  List<TextSpan> _highlightLine(String line) {
    final spans = <TextSpan>[];
    final trimmed = line.trimLeft();
    final leadingSpaces = line.length - trimmed.length;

    if (leadingSpaces > 0) {
      spans.add(
        TextSpan(
          text: ' ' * leadingSpaces,
          style: GoogleFonts.ibmPlexMono(
            fontSize: 14,
            color: const Color(0xFFCDD6F4),
          ),
        ),
      );
    }

    final keywords = [
      'def',
      'class',
      'return',
      'if',
      'else',
      'elif',
      'for',
      'while',
      'import',
      'from',
      'print',
      'function',
      'const',
      'let',
      'var',
      'int',
      'String',
      'bool',
      'void',
      'public',
      'private',
      'static',
      'new',
      'this',
      'true',
      'false',
      'null',
      'None',
      'True',
      'False',
    ];

    final words = trimmed.split(RegExp(r'(\s+|[(),;:{}\[\]=+\-*/<>!&|])'));
    final delimiters = trimmed.split(RegExp(r'\w+'));

    int wordIndex = 0;
    for (int i = 0; i < delimiters.length; i++) {
      if (delimiters[i].isNotEmpty) {
        spans.add(
          TextSpan(
            text: delimiters[i],
            style: GoogleFonts.ibmPlexMono(
              fontSize: 14,
              color: const Color(0xFF6C7086),
            ),
          ),
        );
      }

      if (wordIndex < words.length) {
        final word = words[wordIndex];
        if (word.isNotEmpty) {
          final color = _getColorForWord(word, keywords);
          spans.add(
            TextSpan(
              text: word,
              style: GoogleFonts.ibmPlexMono(
                fontSize: 14,
                fontWeight:
                    color == const Color(0xFFF38BA8) ||
                        color == const Color(0xFFA6E3A1)
                    ? FontWeight.w600
                    : FontWeight.normal,
                color: color,
              ),
            ),
          );
        }
        wordIndex++;
      }
    }

    if (spans.isEmpty) {
      spans.add(TextSpan(text: trimmed));
    }

    return spans;
  }

  Color _getColorForWord(String word, List<String> keywords) {
    if (keywords.contains(word)) {
      return const Color(0xFFCBA6F7);
    }
    if (word.startsWith('"') || word.startsWith("'")) {
      return const Color(0xFFA6E3A1);
    }
    if (RegExp(r'^\d+\.?\d*$').hasMatch(word)) {
      return const Color(0xFFFAB387);
    }
    if (word.contains('(') || word.contains(')')) {
      return const Color(0xFF89B4FA);
    }
    return const Color(0xFFCDD6F4);
  }
}
