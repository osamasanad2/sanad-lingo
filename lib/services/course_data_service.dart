import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/course_model.dart';

class CourseDataService {
  static const List<String> _courseIds = [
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

  static final CourseDataService _instance = CourseDataService._internal();

  factory CourseDataService() => _instance;

  CourseDataService._internal();

  final Map<String, CourseModel> _courseCache = {};

  Future<CourseModel> loadCourse(String languageCode) async {
    final cachedCourse = _courseCache[languageCode];
    if (cachedCourse != null) return cachedCourse;

    final assetPath = 'assets/courses/$languageCode/course.json';
    final jsonString = await rootBundle.loadString(assetPath);
    final jsonMap = json.decode(jsonString) as Map<String, dynamic>;
    final course = CourseModel.fromJson(jsonMap);
    if (course.id != languageCode) {
      throw FormatException(
        'Course id "${course.id}" does not match "$languageCode".',
        assetPath,
      );
    }

    _courseCache[languageCode] = course;
    return course;
  }

  Future<List<String>> getAvailableCourses() async {
    return List<String>.of(_courseIds);
  }
}
