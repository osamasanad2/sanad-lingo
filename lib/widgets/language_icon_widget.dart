import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../config/theme/app_colors.dart';
import '../core/constants/app_constants.dart';

class LanguageIconWidget extends StatelessWidget {
  final String language;
  final double size;

  const LanguageIconWidget({
    super.key,
    required this.language,
    this.size = 40,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: _getLanguageColor(language),
        shape: BoxShape.circle,
      ),
      alignment: Alignment.center,
      child: Text(
        _getLanguageDisplay(language),
        style: GoogleFonts.nunito(
          fontSize: size * 0.4,
          fontWeight: FontWeight.w700,
          color: _getTextColor(language),
        ),
      ),
    );
  }

  Color _getLanguageColor(String lang) {
    switch (lang.toLowerCase()) {
      case 'python':
        return AppColors.python;
      case 'javascript':
        return AppColors.javascript;
      case 'java':
        return AppColors.java;
      case 'c++':
      case 'cpp':
        return AppColors.cpp;
      case 'rust':
        return AppColors.rust;
      case 'swift':
        return AppColors.swift;
      case 'go':
        return AppColors.go;
      case 'typescript':
        return AppColors.typescript;
      default:
        return AppColors.secondary;
    }
  }

  Color _getTextColor(String lang) {
    switch (lang.toLowerCase()) {
      case 'javascript':
      case 'java':
        return Colors.black;
      default:
        return Colors.white;
    }
  }

  String _getLanguageDisplay(String lang) {
    switch (lang.toLowerCase()) {
      case 'python':
        return 'Py';
      case 'javascript':
        return 'JS';
      case 'java':
        return 'Ja';
      case 'c++':
      case 'cpp':
        return 'C+';
      case 'rust':
        return 'Rs';
      case 'swift':
        return 'Sw';
      case 'go':
        return 'Go';
      case 'typescript':
        return 'TS';
      default:
        return lang.isNotEmpty ? lang[0].toUpperCase() : '?';
    }
  }
}
