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

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('every course track has a complete, internally consistent curriculum',
      () async {
    final service = CourseDataService();
    final availableCourses = await service.getAvailableCourses();

    expect(availableCourses.toSet(), _courseIds.toSet());

    for (final courseId in _courseIds) {
      final asset =
          await rootBundle.loadString('assets/courses/$courseId/course.json');
      final rawCourse = jsonDecode(asset) as Map<String, dynamic>;
      final course = await service.loadCourse(courseId);
      final lessonIds = <String>{};

      expect(course.id, courseId);
      expect(course.units, hasLength(6));
      expect(course.totalLessons, 16);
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
        expect(unit.descriptionAr, isNotEmpty, reason: '$courseId/${unit.id}');
        expect(unit.checkpoint.questions, hasLength(3),
            reason: '$courseId/${unit.checkpoint.id}');
        expect(lessonIds.add(unit.id), isTrue);
        expect(lessonIds.add(unit.checkpoint.id), isTrue);

        for (final lesson in unit.lessons) {
          expect(lesson.questions, hasLength(5),
              reason: '$courseId/${lesson.id}');
          expect(lesson.nameAr, isNotEmpty, reason: '$courseId/${lesson.id}');
          expect(lesson.introductionAr, isNotEmpty,
              reason: '$courseId/${lesson.id}');
          expect(lesson.exampleCode, isNotEmpty,
              reason: '$courseId/${lesson.id}');
          expect(lesson.keyTakeawayAr, isNotEmpty,
              reason: '$courseId/${lesson.id}');
          expect(lessonIds.add(lesson.id), isTrue);

          for (final question in lesson.questions) {
            expect(lessonIds.add(question.id), isTrue);
            expect(question.questionText, isNotEmpty,
                reason: '$courseId/${question.id}');
            expect(question.explanation, isNotEmpty,
                reason: '$courseId/${question.id}');
            expect(question.correctAnswer, isNotEmpty,
                reason: '$courseId/${question.id}');
            if (question.type == QuestionType.multipleChoice ||
                question.type == QuestionType.outputPrediction ||
                question.type == QuestionType.trueFalse) {
              expect(question.options, contains(question.correctAnswer),
                  reason: '$courseId/${question.id}');
            }
          }
        }

        for (final question in unit.checkpoint.questions) {
          expect(lessonIds.add(question.id), isTrue);
          expect(question.questionText, isNotEmpty,
              reason: '$courseId/${question.id}');
          expect(question.explanation, isNotEmpty,
              reason: '$courseId/${question.id}');
          expect(question.correctAnswer, isNotEmpty,
              reason: '$courseId/${question.id}');
          if (question.options.isNotEmpty) {
            expect(question.options, contains(question.correctAnswer),
                reason: '$courseId/${question.id}');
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
    }
  });
}
