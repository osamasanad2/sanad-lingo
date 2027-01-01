import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/services/course_data_service.dart';

const _courseIds = [
  'cpp',
  'csharp',
  'css',
  'dart',
  'go',
  'html',
  'java',
  'javascript',
  'kotlin',
  'php',
  'python',
  'ruby',
  'rust',
  'sql',
  'swift',
  'typescript',
];

bool _isAddedLesson(String courseId, String lessonId) {
  final firstNewNumber = courseId == 'swift' ? 18 : 17;
  final lastNewNumber = courseId == 'swift' ? 21 : 20;
  for (var number = firstNewNumber; number <= lastNewNumber; number++) {
    if (lessonId == '${courseId}_l$number') return true;
  }
  return false;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test(
    'every course track has a complete, internally consistent curriculum',
    () async {
      final service = CourseDataService();
      final availableCourses = await service.getAvailableCourses();

      expect(availableCourses.toSet(), _courseIds.toSet());

      for (final courseId in _courseIds) {
        final asset = await rootBundle.loadString(
          'assets/courses/$courseId/course.json',
        );
        final rawCourse = jsonDecode(asset) as Map<String, dynamic>;
        final course = await service.loadCourse(courseId);
        final lessonIds = <String>{};

        expect(course.id, courseId);
        expect(course.units, hasLength(6));
        expect(course.totalLessons, 20);
        expect(
          course.totalLessons,
          course.units.fold<int>(
            0,
            (total, unit) => total + unit.lessons.length,
          ),
        );

        for (final unit in course.units) {
          expect(unit.lessons, isNotEmpty, reason: '$courseId/${unit.id}');
          expect(unit.nameAr, isNotEmpty, reason: '$courseId/${unit.id}');
          expect(
            unit.descriptionAr,
            isNotEmpty,
            reason: '$courseId/${unit.id}',
          );
          expect(
            unit.checkpoint.questions,
            hasLength(3),
            reason: '$courseId/${unit.checkpoint.id}',
          );
          expect(lessonIds.add(unit.id), isTrue);
          expect(lessonIds.add(unit.checkpoint.id), isTrue);

          for (final lesson in unit.lessons) {
            if (_isAddedLesson(courseId, lesson.id)) {
              expect(
                lesson.questions,
                hasLength(5),
                reason: '$courseId/${lesson.id}',
              );
              expect(
                lesson.questions.any(
                  (question) =>
                      RegExp(r'^[a-z]+_m_l\d+_\d+$').hasMatch(question.id),
                ),
                isFalse,
                reason: '$courseId/${lesson.id}',
              );
            } else {
              // Existing lessons have a generated mastery bank.
              expect(
                lesson.questions.length,
                greaterThanOrEqualTo(61),
                reason: '$courseId/${lesson.id}',
              );
            }
            expect(lesson.nameAr, isNotEmpty, reason: '$courseId/${lesson.id}');
            expect(
              lesson.introductionAr,
              isNotEmpty,
              reason: '$courseId/${lesson.id}',
            );
            expect(
              lesson.exampleCode,
              isNotEmpty,
              reason: '$courseId/${lesson.id}',
            );
            expect(
              lesson.keyTakeawayAr,
              isNotEmpty,
              reason: '$courseId/${lesson.id}',
            );
            expect(lessonIds.add(lesson.id), isTrue);

            for (final question in lesson.questions) {
              expect(lessonIds.add(question.id), isTrue);
              expect(
                question.questionText,
                isNotEmpty,
                reason: '$courseId/${question.id}',
              );
              expect(
                question.explanation,
                isNotEmpty,
                reason: '$courseId/${question.id}',
              );
              expect(
                question.correctAnswer,
                isNotEmpty,
                reason: '$courseId/${question.id}',
              );
              if (question.type == QuestionType.multipleChoice ||
                  question.type == QuestionType.outputPrediction ||
                  question.type == QuestionType.trueFalse) {
                expect(
                  question.options,
                  contains(question.correctAnswer),
                  reason: '$courseId/${question.id}',
                );
              }
              if (RegExp(r'^[a-z]+_m_l\d+_\d+$').hasMatch(question.id)) {
                // Generated mastery questions must be UI-safe and complete.
                expect(
                  question.hint,
                  isNotEmpty,
                  reason: '$courseId/${question.id}',
                );
                expect(
                  question.difficulty,
                  inInclusiveRange(1, 3),
                  reason: '$courseId/${question.id}',
                );
                expect(
                  question.type,
                  isIn([
                    QuestionType.multipleChoice,
                    QuestionType.outputPrediction,
                    QuestionType.bugFixing,
                    QuestionType.trueFalse,
                  ]),
                  reason: '$courseId/${question.id}',
                );
                if (question.type == QuestionType.trueFalse) {
                  expect(question.options, [
                    'True',
                    'False',
                  ], reason: '$courseId/${question.id}');
                } else {
                  expect(
                    question.options,
                    hasLength(4),
                    reason: '$courseId/${question.id}',
                  );
                  expect(
                    question.options.toSet(),
                    hasLength(4),
                    reason: '$courseId/${question.id}',
                  );
                  expect(
                    question.options,
                    contains(question.correctAnswer),
                    reason: '$courseId/${question.id}',
                  );
                }
                if (question.type == QuestionType.multipleChoice) {
                  // Mastery choices do not use a separate code snippet.
                  expect(
                    question.code,
                    isNull,
                    reason: '$courseId/${question.id}',
                  );
                }
              }
            }
          }

          for (final question in unit.checkpoint.questions) {
            expect(lessonIds.add(question.id), isTrue);
            expect(
              question.questionText,
              isNotEmpty,
              reason: '$courseId/${question.id}',
            );
            expect(
              question.explanation,
              isNotEmpty,
              reason: '$courseId/${question.id}',
            );
            expect(
              question.correctAnswer,
              isNotEmpty,
              reason: '$courseId/${question.id}',
            );
            if (question.options.isNotEmpty) {
              expect(
                question.options,
                contains(question.correctAnswer),
                reason: '$courseId/${question.id}',
              );
            }
          }
        }

        final totalXp = course.units.fold<int>(
          0,
          (total, unit) =>
              total +
              unit.checkpoint.xpReward +
              unit.lessons.fold<int>(
                0,
                (lessonTotal, lesson) => lessonTotal + lesson.xpReward,
              ),
        );
        expect(course.totalXP, totalXp, reason: courseId);
        expect(rawCourse['id'], courseId);

        {
          final lessonQuestions = [
            for (final unit in course.units)
              for (final lesson in unit.lessons) ...lesson.questions,
          ];
          final masteryPattern = RegExp(r'^[a-z]+_m_l\d+_\d+$');
          final masteryQuestions = lessonQuestions
              .where((question) => masteryPattern.hasMatch(question.id))
              .toList();
          // Thousands-scale bank: >1,000 new questions, >1,080 in total,
          // spread across every lesson (checked per lesson above).
          expect(masteryQuestions.length, greaterThan(1000));
          expect(lessonQuestions.length, greaterThan(1080));
          expect(
            masteryQuestions.map((question) => question.id).toSet(),
            hasLength(masteryQuestions.length),
          );
          for (final unit in course.units) {
            for (final lesson in unit.lessons) {
              if (_isAddedLesson(courseId, lesson.id)) continue;
              expect(
                lesson.questions
                    .where((question) => masteryPattern.hasMatch(question.id))
                    .length,
                greaterThanOrEqualTo(50),
                reason: 'mastery distribution for ${lesson.id}',
              );
            }
          }
        }
      }
    },
  );
}
