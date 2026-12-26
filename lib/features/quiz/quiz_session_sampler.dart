import 'dart:math';

import '../../models/question_model.dart';

/// Builds a manageable mastery session from a lesson's full question pool.
///
/// Lessons may hold dozens of mastery questions, but one sitting presents
/// about [defaultSessionSize] of them: sampled across difficulties (roughly
/// a third each, redistributing when a difficulty is scarce), mixed across
/// question types, and ordered from easier to harder so the session ramps
/// up. Pools no larger than the session size are returned unchanged, which
/// preserves the original behaviour for tracks without a mastery bank.
class QuizSessionSampler {
  QuizSessionSampler._();

  static const int defaultSessionSize = 12;

  static List<QuestionModel> buildSession(
    List<QuestionModel> pool, {
    int size = defaultSessionSize,
    Random? random,
  }) {
    final uniquePool = <String, QuestionModel>{};
    for (final question in pool) {
      uniquePool.putIfAbsent(question.id, () => question);
    }
    final questions = uniquePool.values.toList();
    if (questions.length <= size) return questions;

    final rng = random ?? Random();
    final byDifficulty = <int, List<QuestionModel>>{
      for (final difficulty in [1, 2, 3])
        difficulty: _mixTypes(
          questions.where((q) => q.difficulty == difficulty).toList(),
          rng,
        ),
    };
    // Difficulties outside 1..3 (should not happen) join the hardest bucket.
    byDifficulty[3]!.addAll(
      _mixTypes(
        questions.where((q) => q.difficulty < 1 || q.difficulty > 3).toList(),
        rng,
      ),
    );

    final quotas = <int, int>{
      1: size ~/ 3,
      2: size ~/ 3,
      3: size - 2 * (size ~/ 3),
    };
    final selected = <int, List<QuestionModel>>{1: [], 2: [], 3: []};
    var shortfall = 0;
    for (final difficulty in [1, 2, 3]) {
      final available = byDifficulty[difficulty]!;
      final take = min(quotas[difficulty]!, available.length);
      selected[difficulty]!.addAll(available.take(take));
      byDifficulty[difficulty] = available.skip(take).toList();
      shortfall += quotas[difficulty]! - take;
    }
    // Redistribute any shortfall, preferring mid then hard then easy.
    for (final difficulty in [2, 3, 1]) {
      if (shortfall == 0) break;
      final available = byDifficulty[difficulty]!;
      final take = min(shortfall, available.length);
      selected[difficulty]!.addAll(available.take(take));
      shortfall -= take;
    }

    return [...selected[1]!, ...selected[2]!, ...selected[3]!];
  }

  /// Shuffles [questions] while interleaving question types round-robin so
  /// a session does not present one type in a long block.
  static List<QuestionModel> _mixTypes(
    List<QuestionModel> questions,
    Random rng,
  ) {
    if (questions.length <= 1) return List.of(questions);
    final byType = <String, List<QuestionModel>>{};
    for (final question in questions) {
      byType.putIfAbsent(question.type.name, () => []).add(question);
    }
    final queues = byType.values.map((queue) => queue..shuffle(rng)).toList()
      ..shuffle(rng);
    final mixed = <QuestionModel>[];
    var remaining = questions.length;
    while (remaining > 0) {
      for (final queue in queues) {
        if (queue.isNotEmpty) {
          mixed.add(queue.removeAt(0));
          remaining--;
        }
      }
    }
    return mixed;
  }
}
