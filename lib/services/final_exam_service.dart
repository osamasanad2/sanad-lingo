import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

/// One final-exam attempt result, persisted locally per user/course.
///
/// The completion code is a locally generated record code. It is NOT
/// an accredited or server-verified certificate: there is no public
/// verification page yet, and the UI must say so honestly. Per the
/// owner decision, the final exam and basic in-app completion
/// certificate are free in v1; a verified certificate (server record
/// + public verification page) is a possible future feature and must
/// not be claimed before it exists.
class FinalExamResult {
  final String courseId;
  final String userId;
  final int correctAnswers;
  final int totalQuestions;
  final bool passed;
  final DateTime takenAt;
  final String completionCode;

  const FinalExamResult({
    required this.courseId,
    required this.userId,
    required this.correctAnswers,
    required this.totalQuestions,
    required this.passed,
    required this.takenAt,
    required this.completionCode,
  });

  double get score => totalQuestions == 0 ? 0 : correctAnswers / totalQuestions;

  Map<String, dynamic> toJson() => {
    'courseId': courseId,
    'userId': userId,
    'correctAnswers': correctAnswers,
    'totalQuestions': totalQuestions,
    'passed': passed,
    'takenAt': takenAt.toIso8601String(),
    'completionCode': completionCode,
  };

  factory FinalExamResult.fromJson(Map<String, dynamic> json) {
    return FinalExamResult(
      courseId: json['courseId'] as String,
      userId: json['userId'] as String? ?? 'local',
      correctAnswers: (json['correctAnswers'] as num).toInt(),
      totalQuestions: (json['totalQuestions'] as num).toInt(),
      passed: json['passed'] as bool? ?? false,
      takenAt: DateTime.parse(json['takenAt'] as String),
      completionCode: json['completionCode'] as String? ?? '',
    );
  }
}

/// Generates a human-readable local completion code from real data:
/// `SL-<COURSE>-<YYYYMMDD>-<6 hex chars of a stable hash>`. The hash
/// covers learner/course/date/score so different completions get
/// different codes; it is a record label, not a security signature.
String generateCompletionCode({
  required String courseId,
  required String learnerName,
  required DateTime completionDate,
  required int correctAnswers,
  required int totalQuestions,
}) {
  final seed =
      '$courseId|${learnerName.trim().toLowerCase()}|'
      '${completionDate.toIso8601String()}|$correctAnswers/$totalQuestions';
  // FNV-1a 32-bit: stable across runs and platforms.
  var hash = 0x811c9dc5;
  for (final unit in seed.codeUnits) {
    hash ^= unit;
    hash = (hash * 0x01000193) & 0xffffffff;
  }
  final date =
      '${completionDate.year}'
      '${completionDate.month.toString().padLeft(2, '0')}'
      '${completionDate.day.toString().padLeft(2, '0')}';
  final coursePart = courseId.toUpperCase().replaceAll(
    RegExp(r'[^A-Z0-9]'),
    '',
  );
  final hashPart = hash.toRadixString(16).toUpperCase().padLeft(8, '0');
  return 'SL-$coursePart-$date-${hashPart.substring(0, 6)}';
}

class FinalExamService {
  static const String storageKey = 'sanad_lingo.final_exam_results.v1';

  final Future<SharedPreferences> Function() _prefsProvider;

  FinalExamService({Future<SharedPreferences> Function()? prefsProvider})
    : _prefsProvider = prefsProvider ?? SharedPreferences.getInstance;

  Future<List<FinalExamResult>> _loadAll() async {
    try {
      final prefs = await _prefsProvider();
      final raw = prefs.getString(storageKey);
      if (raw == null || raw.isEmpty) return [];
      final decoded = jsonDecode(raw);
      if (decoded is! List) return [];
      final results = <FinalExamResult>[];
      for (final entry in decoded) {
        if (entry is Map<String, dynamic>) {
          try {
            results.add(FinalExamResult.fromJson(entry));
          } catch (_) {
            // Skip corrupt entries.
          }
        }
      }
      return results;
    } catch (_) {
      return [];
    }
  }

  Future<void> recordResult(FinalExamResult result) async {
    final results = await _loadAll()
      ..add(result);
    final prefs = await _prefsProvider();
    await prefs.setString(
      storageKey,
      jsonEncode([for (final r in results) r.toJson()]),
    );
  }

  /// Best passing result for a course, or the best attempt overall.
  Future<FinalExamResult?> bestResult(
    String courseId, {
    String userId = 'local',
  }) async {
    final mine = (await _loadAll())
        .where((r) => r.courseId == courseId && r.userId == userId)
        .toList();
    if (mine.isEmpty) return null;
    mine.sort((a, b) {
      if (a.passed != b.passed) return a.passed ? -1 : 1;
      return b.score.compareTo(a.score);
    });
    return mine.first;
  }
}
