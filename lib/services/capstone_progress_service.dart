import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

/// Persists capstone checklist progress locally, following the same
/// [SharedPreferences] pattern as FinalExamService and
/// SpacedRepetitionService (injectable prefs provider for tests,
/// corrupt data treated as empty rather than crashing).
///
/// Storage shape: one JSON object mapping project id to the sorted
/// list of checked item ids, e.g.
/// `{"python_capstone": ["milestones-0", "requirements-0"]}`.
/// Progress is self-reported and device-local in v1; it is not
/// synced and grants no XP, certificate, or entitlement.
class CapstoneProgressService {
  static const String storageKey = 'sanad_lingo.capstone_checklist.v1';

  final Future<SharedPreferences> Function() _prefsProvider;

  CapstoneProgressService({Future<SharedPreferences> Function()? prefsProvider})
    : _prefsProvider = prefsProvider ?? SharedPreferences.getInstance;

  Future<Map<String, Set<String>>> _loadAll() async {
    try {
      final prefs = await _prefsProvider();
      final raw = prefs.getString(storageKey);
      if (raw == null || raw.isEmpty) return {};
      final decoded = jsonDecode(raw);
      if (decoded is! Map<String, dynamic>) return {};
      final all = <String, Set<String>>{};
      for (final entry in decoded.entries) {
        final value = entry.value;
        if (value is List) {
          all[entry.key] = {
            for (final item in value)
              if (item is String) item,
          };
        }
      }
      return all;
    } catch (_) {
      return {};
    }
  }

  Future<void> _saveAll(Map<String, Set<String>> all) async {
    final prefs = await _prefsProvider();
    await prefs.setString(
      storageKey,
      jsonEncode({
        for (final entry in all.entries)
          if (entry.value.isNotEmpty) entry.key: entry.value.toList()..sort(),
      }),
    );
  }

  /// Checked item ids for [projectId]; empty if none are saved.
  Future<Set<String>> loadChecked(String projectId) async =>
      (await _loadAll())[projectId] ?? {};

  /// Checks or unchecks one item, preserving every other project's
  /// saved progress.
  Future<void> setItemChecked({
    required String projectId,
    required String itemId,
    required bool checked,
  }) async {
    final all = await _loadAll();
    final items = all.putIfAbsent(projectId, () => {});
    if (checked) {
      items.add(itemId);
    } else {
      items.remove(itemId);
    }
    await _saveAll(all);
  }

  /// Clears all saved checkmarks for [projectId] only.
  Future<void> clearProject(String projectId) async {
    final all = await _loadAll()
      ..remove(projectId);
    await _saveAll(all);
  }
}
