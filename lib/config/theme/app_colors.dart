import 'package:flutter/material.dart';

class AppColors {
  AppColors._();

  static const Color primary = Color(0xFF58CC02);
  static const Color primaryDark = Color(0xFF46A302);
  static const Color primaryLight = Color(0xFF7ED321);
  static const Color primaryColor = Color(0xFF58CC02);

  static const Color secondary = Color(0xFF1CB0F6);
  static const Color secondaryDark = Color(0xFF1899D6);
  static const Color secondaryLight = Color(0xFF49C0F8);

  static const Color accent = Color(0xFFFFC800);
  static const Color accentDark = Color(0xFFE6B400);
  static const Color accentLight = Color(0xFFFFD740);

  static const Color error = Color(0xFFFF4B4B);
  static const Color errorDark = Color(0xFFE04040);
  static const Color errorLight = Color(0xFFFF6E6E);

  static const Color success = Color(0xFF58CC02);
  static const Color warning = Color(0xFFFF9600);
  static const Color info = Color(0xFF1CB0F6);

  static const Color backgroundLight = Color(0xFFFFFFFF);
  static const Color backgroundDark = Color(0xFF131F24);
  static const Color surfaceLight = Color(0xFFF7F7F7);
  static const Color surfaceDark = Color(0xFF1A2C32);
  static const Color backgroundColor = Color(0xFFF7F7F7);

  static const Color cardLight = Color(0xFFFFFFFF);
  static const Color cardDark = Color(0xFF1E3339);
  static const Color cardColor = Color(0xFFFFFFFF);

  static const Color textPrimaryLight = Color(0xFF3C3C3C);
  static const Color textSecondaryLight = Color(0xFF777777);
  static const Color textPrimaryDark = Color(0xFFFFFFFF);
  static const Color textSecondaryDark = Color(0xFFAFAFAF);
  static const Color textColor = Color(0xFF3C3C3C);
  static const Color textSecondary = Color(0xFF777777);

  static const Color dividerLight = Color(0xFFE5E5E5);
  static const Color dividerDark = Color(0xFF2C3E44);

  static const Color borderLight = Color(0xFFE5E5E5);
  static const Color borderDark = Color(0xFF37464F);
  static const Color borderColor = Color(0xFFE5E5E5);

  static const Color heart = Color(0xFFFF4B4B);
  static const Color gem = Color(0xFF1CB0F6);
  static const Color streak = Color(0xFFFF9600);
  static const Color crown = Color(0xFFFFC800);

  static const Color bronze = Color(0xFFCD7F32);
  static const Color silver = Color(0xFFC0C0C0);
  static const Color gold = Color(0xFFFFD700);
  static const Color platinum = Color(0xFFE5E4E2);
  static const Color diamond = Color(0xFFB9F2FF);
  static const Color obsidian = Color(0xFF2C0E37);

  static const Color python = Color(0xFF3776AB);
  static const Color javascript = Color(0xFFF7DF1E);
  static const Color java = Color(0xFFED8B00);
  static const Color cpp = Color(0xFF00599C);
  static const Color rust = Color(0xFFCE422B);
  static const Color swift = Color(0xFFFA7343);
  static const Color go = Color(0xFF00ADD8);
  static const Color typescript = Color(0xFF3178C6);
  static const Color csharp = Color(0xFF239120);
  static const Color php = Color(0xFF777BB4);
  static const Color ruby = Color(0xFFCC342D);
  static const Color kotlin = Color(0xFF7F52FF);
  static const Color dart = Color(0xFF0175C2);
  static const Color html = Color(0xFFE34F26);
  static const Color css = Color(0xFF1572B6);
  static const Color sql = Color(0xFF4479A1);
  static const Color swift2 = Color(0xFFFA7343);

  static Color forLanguage(String lang) {
    switch (lang.toLowerCase()) {
      case 'python': return python;
      case 'javascript': return javascript;
      case 'java': return java;
      case 'c++': case 'cpp': return cpp;
      case 'c#': case 'csharp': return csharp;
      case 'rust': return rust;
      case 'swift': return swift;
      case 'go': return go;
      case 'typescript': return typescript;
      case 'php': return php;
      case 'ruby': return ruby;
      case 'kotlin': return kotlin;
      case 'dart': return dart;
      case 'html': return html;
      case 'css': return css;
      case 'sql': return sql;
      default: return primary;
    }
  }
}
