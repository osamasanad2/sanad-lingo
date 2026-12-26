import 'dart:math';

import '../../models/course_model.dart';
import '../../models/question_model.dart';

/// Builds a track's final exam: [examSize] questions sampled across
/// every lesson of the course, weighted toward difficulty 2-3.
///
/// Sampling is round-robin by lesson (each lesson contributes before
/// any lesson contributes twice) so the exam genuinely covers the
/// whole track, and within a lesson difficulty 3 is preferred, then
/// 2, then 1. The result is ordered easier-to-harder.
class FinalExamSampler {
  FinalExamSampler._();

  static const int examSize = 30;
  static const double passThreshold = 0.8;

  static bool isPass({required int correctAnswers, required int total}) {
    if (total <= 0) return false;
    return correctAnswers / total >= passThreshold;
  }

  static List<QuestionModel> buildExam(
    CourseModel course, {
    int size = examSize,
    Random? random,
  }) {
    final rng = random ?? Random();

    // Per-lesson queues, hardest first, shuffled within a difficulty.
    final queues = <List<QuestionModel>>[];
    for (final unit in course.units) {
      for (final lesson in unit.lessons) {
        final byDifficulty = <int, List<QuestionModel>>{
          for (final d in [3, 2, 1])
            d: lesson.questions.where((q) => q.difficulty == d).toList()
              ..shuffle(rng),
        };
        // Weighted draw order inside the lesson: 3,3,2,3,2,1 repeating,
        // so difficulty 2-3 dominates but easy questions still appear.
        final queue = <QuestionModel>[];
        const pattern = [3, 3, 2, 3, 2, 1];
        var step = 0;
        while (byDifficulty.values.any((list) => list.isNotEmpty)) {
          final wanted = pattern[step % pattern.length];
          step++;
          if (byDifficulty[wanted]!.isNotEmpty) {
            queue.add(byDifficulty[wanted]!.removeAt(0));
          } else {
            for (final d in [3, 2, 1]) {
              if (byDifficulty[d]!.isNotEmpty) {
                queue.add(byDifficulty[d]!.removeAt(0));
                break;
              }
            }
          }
        }
        if (queue.isNotEmpty) queues.add(queue);
      }
    }
    if (queues.isEmpty) return const [];

    final selected = <QuestionModel>[];
    final seenIds = <String>{};
    var round = 0;
    while (selected.length < size) {
      var progressed = false;
      for (final queue in queues) {
        if (selected.length >= size) break;
        if (round < queue.length) {
          progressed = true;
          final question = queue[round];
          if (seenIds.add(question.id)) selected.add(question);
        }
      }
      if (!progressed) break;
      round++;
    }

    selected.sort((a, b) => a.difficulty.compareTo(b.difficulty));
    return selected;
  }
}
