import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../core/constants/app_constants.dart';

class SettingsService {
  static final SettingsService _instance = SettingsService._internal();

  factory SettingsService() => _instance;

  SettingsService._internal();

  final ValueNotifier<ThemeMode> themeMode =
      ValueNotifier(ThemeMode.light);
  final ValueNotifier<Locale> locale =
      ValueNotifier(const Locale(AppConstants.defaultLanguage));
  final ValueNotifier<bool> notificationsEnabled =
      ValueNotifier(true);

  Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();

    final storedTheme = prefs.getString(AppConstants.themeKey);
    final storedLanguage = prefs.getString(AppConstants.languageKey);
    final storedNotifications = prefs.getBool(AppConstants.notificationsKey);

    themeMode.value = storedTheme == 'dark' ? ThemeMode.dark : ThemeMode.light;
    locale.value = Locale(storedLanguage ?? AppConstants.defaultLanguage);
    notificationsEnabled.value = storedNotifications ?? true;
  }

  Future<void> setThemeMode(ThemeMode mode) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(AppConstants.themeKey, mode == ThemeMode.dark ? 'dark' : 'light');
    themeMode.value = mode;
  }

  Future<void> toggleThemeMode() async {
    await setThemeMode(
      themeMode.value == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark,
    );
  }

  Future<void> setLocale(String languageCode) async {
    if (!AppConstants.supportedLocales.contains(languageCode)) return;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(AppConstants.languageKey, languageCode);
    locale.value = Locale(languageCode);
  }

  Future<void> setNotificationsEnabled(bool enabled) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(AppConstants.notificationsKey, enabled);
    notificationsEnabled.value = enabled;
  }
}
