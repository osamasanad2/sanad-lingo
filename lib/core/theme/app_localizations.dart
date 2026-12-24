import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class AppLocalizations {
  final Locale locale;
  late Map<String, String> _translations;

  AppLocalizations(this.locale);

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  static AppLocalizations of(BuildContext context) {
    final localizations = Localizations.of<AppLocalizations>(context, AppLocalizations);
    if (localizations == null) {
      throw FlutterError('AppLocalizations not found in context');
    }
    return localizations;
  }

  static const List<String> supportedLanguageCodes = ['en', 'ar', 'es', 'fr'];

  static Future<AppLocalizations> load(Locale locale) async {
    final languageCode = supportedLanguageCodes.contains(locale.languageCode)
        ? locale.languageCode
        : 'en';
    final localizations = AppLocalizations(Locale(languageCode));
    final jsonString = await rootBundle.loadString(
      'assets/l10n/app_$languageCode.json',
    );
    final Map<String, dynamic> jsonMap = json.decode(jsonString) as Map<String, dynamic>;
    localizations._translations =
        jsonMap.map((key, value) => MapEntry(key, value.toString()));
    return localizations;
  }

  String translate(String key, {Map<String, String>? params}) {
    var translation = _translations[key] ?? key;
    if (params != null && params.isNotEmpty) {
      for (final entry in params.entries) {
        translation = translation.replaceAll('{${entry.key}}', entry.value);
      }
    }
    return translation;
  }
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  bool isSupported(Locale locale) {
    return AppLocalizations.supportedLanguageCodes.contains(locale.languageCode);
  }

  @override
  Future<AppLocalizations> load(Locale locale) async {
    return AppLocalizations.load(locale);
  }

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}
