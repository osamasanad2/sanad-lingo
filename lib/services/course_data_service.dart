import 'dart:convert';
import 'package:flutter/services.dart';

import '../models/course_model.dart';
import '../models/enums.dart';

class CourseDataService {
  static final CourseDataService _instance = CourseDataService._internal();
  factory CourseDataService() => _instance;
  CourseDataService._internal();

  final Map<String, CourseModel> _courseCache = {};

  Future<CourseModel> loadCourse(String languageCode) async {
    if (_courseCache.containsKey(languageCode)) {
      return _courseCache[languageCode]!;
    }

    try {
      final jsonString =
          await rootBundle.loadString('assets/courses/$languageCode/course.json');
      final jsonMap = json.decode(jsonString) as Map<String, dynamic>;
      final course = CourseModel.fromJson(jsonMap);
      _courseCache[languageCode] = course;
      return course;
    } catch (e) {
      return _getFallbackCourse(languageCode);
    }
  }

  Future<List<String>> getAvailableCourses() async {
    try {
      final manifestContent = await rootBundle.loadString('AssetManifest.json');
      final manifestMap = json.decode(manifestContent) as Map<String, dynamic>;
      final coursePaths = manifestMap.keys.where(
        (key) => key.startsWith('assets/courses/') && key.endsWith('/course.json'),
      );
      final courseIds = coursePaths
          .map((path) {
            final segments = path.split('/');
            return segments.length >= 3 ? segments[2] : '';
          })
          .where((id) => id.isNotEmpty)
          .toSet();
      courseIds.addAll(_fallbackCourses.keys);
      final sortedCourseIds = courseIds.toList()..sort();
      return sortedCourseIds;
    } catch (_) {
      return _fallbackCourses.keys.toList();
    }
  }

  CourseModel _getFallbackCourse(String languageCode) {
    final fallbackData = _fallbackCourses[languageCode];
    if (fallbackData != null) {
      return CourseModel.fromJson(fallbackData);
    }
    return CourseModel(
      id: languageCode,
      name: languageCode.toUpperCase(),
      description: 'Learn $languageCode programming',
      icon: 'code',
      color: '#58CC02',
      category: Category.desktop,
      difficulty: Difficulty.beginner,
      totalLessons: 0,
      totalXP: 0,
      units: [],
      skills: [],
    );
  }

  static const Map<String, Map<String, dynamic>> _fallbackCourses = {
    'python': {
      'id': 'python',
      'name': 'Python',
      'description': 'Learn Python programming from scratch',
      'icon': 'python',
      'color': '#3776AB',
      'category': 'scripting',
      'difficulty': 'beginner',
      'totalLessons': 30,
      'totalXP': 300,
      'units': [
        {
          'id': 'python_unit1',
          'name': 'Basics',
          'description': 'Python fundamentals',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'python_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'What is the correct way to print "Hello, World!" in Python?',
                  'code': null,
                  'options': [
                    'print("Hello, World!")',
                    'echo "Hello, World!"',
                    'Console.WriteLine("Hello, World!")',
                    'printf("Hello, World!")',
                  ],
                  'correctAnswer': 'print("Hello, World!")',
                  'explanation': 'Python uses the print() function to output text.',
                  'hint': 'Think about the simplest output function.',
                  'difficulty': 1,
                },
                {
                  'id': 'q2',
                  'type': 'fillInBlank',
                  'questionText': 'Complete the code to print "Hello":',
                  'code': '____("Hello")',
                  'options': [],
                  'correctAnswer': 'print',
                  'explanation': 'The print() function outputs text to the console.',
                  'hint': 'It starts with "p".',
                  'difficulty': 1,
                },
                {
                  'id': 'q3',
                  'type': 'trueFalse',
                  'questionText': 'Python requires a semicolon at the end of each statement.',
                  'code': null,
                  'options': ['True', 'False'],
                  'correctAnswer': 'False',
                  'explanation': 'Python does not require semicolons. They are optional.',
                  'hint': 'Unlike C or Java...',
                  'difficulty': 1,
                },
              ],
            },
            {
              'id': 'python_l2',
              'name': 'Variables',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q4',
                  'type': 'multipleChoice',
                  'questionText': 'Which of the following is a valid variable name in Python?',
                  'code': null,
                  'options': ['my_var', '2var', 'my-var', 'my var'],
                  'correctAnswer': 'my_var',
                  'explanation': 'Variable names can contain letters, numbers, and underscores. They cannot start with a number or contain spaces/hyphens.',
                  'hint': 'Underscores are allowed.',
                  'difficulty': 1,
                },
                {
                  'id': 'q5',
                  'type': 'outputPrediction',
                  'questionText': 'What is the output of this code?',
                  'code': 'x = 5\ny = 3\nprint(x + y)',
                  'options': ['53', '8', '15', 'Error'],
                  'correctAnswer': '8',
                  'explanation': 'Python adds the numeric values: 5 + 3 = 8.',
                  'hint': 'Think about numeric addition.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'python_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['print', 'variables', 'data types', 'operators'],
    },
    'javascript': {
      'id': 'javascript',
      'name': 'JavaScript',
      'description': 'Learn JavaScript programming',
      'icon': 'javascript',
      'color': '#F7DF1E',
      'category': 'web',
      'difficulty': 'beginner',
      'totalLessons': 30,
      'totalXP': 300,
      'units': [
        {
          'id': 'js_unit1',
          'name': 'Basics',
          'description': 'JavaScript fundamentals',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'js_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'How do you print "Hello, World!" in JavaScript?',
                  'code': null,
                  'options': [
                    'console.log("Hello, World!")',
                    'print("Hello, World!")',
                    'echo("Hello, World!")',
                    'System.out.println("Hello, World!")',
                  ],
                  'correctAnswer': 'console.log("Hello, World!")',
                  'explanation': 'JavaScript uses console.log() to print to the console.',
                  'hint': 'Think about the browser console.',
                  'difficulty': 1,
                },
                {
                  'id': 'q2',
                  'type': 'trueFalse',
                  'questionText': 'JavaScript is a statically typed language.',
                  'code': null,
                  'options': ['True', 'False'],
                  'correctAnswer': 'False',
                  'explanation': 'JavaScript is dynamically typed. You don\'t need to declare variable types.',
                  'hint': 'Think about how variables work in JS.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'js_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['console.log', 'variables', 'functions', 'DOM'],
    },
    'java': {
      'id': 'java',
      'name': 'Java',
      'description': 'Learn Java programming',
      'icon': 'java',
      'color': '#ED8B00',
      'category': 'desktop',
      'difficulty': 'beginner',
      'totalLessons': 35,
      'totalXP': 350,
      'units': [],
      'skills': ['classes', 'OOP', 'collections', 'generics'],
    },
    'cpp': {
      'id': 'cpp',
      'name': 'C++',
      'description': 'Learn C++ programming',
      'icon': 'cpp',
      'color': '#00599C',
      'category': 'systems',
      'difficulty': 'intermediate',
      'totalLessons': 35,
      'totalXP': 350,
      'units': [],
      'skills': ['pointers', 'memory', 'templates', 'STL'],
    },
    'csharp': {
      'id': 'csharp',
      'name': 'C#',
      'description': 'Learn C# programming with a modern syntax',
      'icon': 'csharp',
      'color': '#239120',
      'category': 'desktop',
      'difficulty': 'beginner',
      'totalLessons': 25,
      'totalXP': 250,
      'units': [
        {
          'id': 'cs_unit1',
          'name': 'Basics',
          'description': 'Start with C# fundamentals',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'cs_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'How do you print "Hello, World!" in C#?',
                  'code': null,
                  'options': [
                    'Console.WriteLine("Hello, World!");',
                    'print("Hello, World!");',
                    'System.out.println("Hello, World!");',
                    'echo("Hello, World!");',
                  ],
                  'correctAnswer': 'Console.WriteLine("Hello, World!");',
                  'explanation': 'C# uses Console.WriteLine to print text to the console.',
                  'hint': 'It starts with Console.',
                  'difficulty': 1,
                },
              ],
            },
            {
              'id': 'cs_l2',
              'name': 'Variables',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q2',
                  'type': 'trueFalse',
                  'questionText': 'In C#, variable names can start with a number.',
                  'code': null,
                  'options': ['True', 'False'],
                  'correctAnswer': 'False',
                  'explanation': 'Variable names cannot begin with a number in C#.',
                  'hint': 'Think about valid identifier rules.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'cs_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['variables', 'Console.WriteLine', 'types', 'syntax'],
    },
    'dart': {
      'id': 'dart',
      'name': 'Dart',
      'description': 'Learn Dart language for Flutter development',
      'icon': 'dart',
      'color': '#0175C2',
      'category': 'mobile',
      'difficulty': 'beginner',
      'totalLessons': 25,
      'totalXP': 240,
      'units': [
        {
          'id': 'dart_unit1',
          'name': 'Getting Started',
          'description': 'Learn Dart syntax and basics',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'dart_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'What function prints text in Dart?',
                  'code': null,
                  'options': [
                    'print()',
                    'echo()',
                    'Console.WriteLine()',
                    'println()',
                  ],
                  'correctAnswer': 'print()',
                  'explanation': 'Dart uses print() to output text to the console.',
                  'hint': 'It is the simplest print command.',
                  'difficulty': 1,
                },
              ],
            },
            {
              'id': 'dart_l2',
              'name': 'Variables',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q2',
                  'type': 'fillInBlank',
                  'questionText': 'Declare a variable named name with the value "Dart".',
                  'code': 'String name = "____";',
                  'options': [],
                  'correctAnswer': 'Dart',
                  'explanation': 'Use a string literal inside quotes.',
                  'hint': 'Use the exact language name.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'dart_cp1',
            'name': 'Getting Started Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['print', 'strings', 'variables', 'syntax'],
    },
    'kotlin': {
      'id': 'kotlin',
      'name': 'Kotlin',
      'description': 'Learn Kotlin for Android and modern JVM development',
      'icon': 'kotlin',
      'color': '#7F52FF',
      'category': 'mobile',
      'difficulty': 'beginner',
      'totalLessons': 20,
      'totalXP': 200,
      'units': [
        {
          'id': 'kt_unit1',
          'name': 'Kotlin Basics',
          'description': 'Start writing Kotlin code quickly',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'kt_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'outputPrediction',
                  'questionText': 'What does this code print?',
                  'code': 'fun main() {\n  println("Hello, Kotlin!")\n}',
                  'options': ['Hello, Kotlin!', 'Hello, World!', 'Kotlin', 'Error'],
                  'correctAnswer': 'Hello, Kotlin!',
                  'explanation': 'println prints the string to the console.',
                  'hint': 'Read the text inside quotes.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'kt_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['functions', 'println', 'syntax', 'variables'],
    },
    'rust': {
      'id': 'rust',
      'name': 'Rust',
      'description': 'Learn Rust system programming and ownership concepts',
      'icon': 'rust',
      'color': '#CE422B',
      'category': 'systems',
      'difficulty': 'beginner',
      'totalLessons': 20,
      'totalXP': 220,
      'units': [
        {
          'id': 'rust_unit1',
          'name': 'Rust Basics',
          'description': 'Understand Rust syntax and ownership',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'rust_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'Which macro prints text to the console in Rust?',
                  'code': null,
                  'options': ['println!', 'print!', 'echo!', 'Console.WriteLine'],
                  'correctAnswer': 'println!',
                  'explanation': 'Rust uses the println! macro for output with a newline.',
                  'hint': 'It ends with an exclamation mark.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'rust_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['ownership', 'macros', 'syntax'],
    },
    'go': {
      'id': 'go',
      'name': 'Go',
      'description': 'Learn Go language for fast backend development',
      'icon': 'go',
      'color': '#00ADD8',
      'category': 'desktop',
      'difficulty': 'beginner',
      'totalLessons': 22,
      'totalXP': 220,
      'units': [
        {
          'id': 'go_unit1',
          'name': 'Go Fundamentals',
          'description': 'Simple Go programs and syntax',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'go_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'What package is required for printing in Go?',
                  'code': null,
                  'options': ['fmt', 'io', 'os', 'print'],
                  'correctAnswer': 'fmt',
                  'explanation': 'The fmt package provides formatted I/O, including println.',
                  'hint': 'Common package for formatting.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'go_cp1',
            'name': 'Fundamentals Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['fmt', 'packages', 'syntax'],
    },
    'typescript': {
      'id': 'typescript',
      'name': 'TypeScript',
      'description': 'Learn TypeScript for typed JavaScript development',
      'icon': 'typescript',
      'color': '#3178C6',
      'category': 'web',
      'difficulty': 'beginner',
      'totalLessons': 24,
      'totalXP': 240,
      'units': [
        {
          'id': 'ts_unit1',
          'name': 'TypeScript Basics',
          'description': 'Learn typed JavaScript with TypeScript',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'ts_l1',
              'name': 'Types',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'Which keyword declares a typed variable in TypeScript?',
                  'code': null,
                  'options': ['let', 'var', 'const', 'all of the above'],
                  'correctAnswer': 'all of the above',
                  'explanation': 'TypeScript supports let, var, and const with optional types.',
                  'hint': 'Any standard JS variable keyword works.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'ts_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['typing', 'interfaces', 'syntax'],
    },
    'php': {
      'id': 'php',
      'name': 'PHP',
      'description': 'Learn PHP for web backend development',
      'icon': 'php',
      'color': '#777BB4',
      'category': 'web',
      'difficulty': 'beginner',
      'totalLessons': 22,
      'totalXP': 220,
      'units': [
        {
          'id': 'php_unit1',
          'name': 'PHP Basics',
          'description': 'Write PHP scripts and output HTML',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'php_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'How do you start a PHP code block?',
                  'code': null,
                  'options': ['<?php', '<script>', '<%', '<php>'],
                  'correctAnswer': '<?php',
                  'explanation': 'PHP code begins with <?php in files.',
                  'hint': 'It looks like an XML tag.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'php_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['syntax', 'echo', 'variables'],
    },
    'ruby': {
      'id': 'ruby',
      'name': 'Ruby',
      'description': 'Learn Ruby for elegant scripting and web development',
      'icon': 'ruby',
      'color': '#CC342D',
      'category': 'scripting',
      'difficulty': 'beginner',
      'totalLessons': 20,
      'totalXP': 200,
      'units': [
        {
          'id': 'rb_unit1',
          'name': 'Ruby Essentials',
          'description': 'Learn Ruby syntax and core features',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'rb_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'outputPrediction',
                  'questionText': 'What is the output of this Ruby code?',
                  'code': 'puts "Hello, Ruby!"',
                  'options': ['Hello, Ruby!', 'Hello Ruby', 'puts "Hello, Ruby!"', 'Error'],
                  'correctAnswer': 'Hello, Ruby!',
                  'explanation': 'puts prints the string to the console with a newline.',
                  'hint': 'The string is inside quotes.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'rb_cp1',
            'name': 'Essentials Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['puts', 'strings', 'syntax'],
    },
    'html': {
      'id': 'html',
      'name': 'HTML',
      'description': 'Learn HTML for building web page structure',
      'icon': 'html',
      'color': '#E34F26',
      'category': 'web',
      'difficulty': 'beginner',
      'totalLessons': 18,
      'totalXP': 180,
      'units': [
        {
          'id': 'html_unit1',
          'name': 'HTML Basics',
          'description': 'Learn tags, elements, and page structure',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'html_l1',
              'name': 'Page Structure',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'Which tag creates the main title of a page?',
                  'code': null,
                  'options': ['<h1>', '<title>', '<head>', '<header>'],
                  'correctAnswer': '<h1>',
                  'explanation': 'The <h1> tag represents the main heading.',
                  'hint': 'It is the largest heading level.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'html_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['tags', 'headings', 'document structure'],
    },
    'css': {
      'id': 'css',
      'name': 'CSS',
      'description': 'Learn CSS for styling web pages',
      'icon': 'css',
      'color': '#1572B6',
      'category': 'web',
      'difficulty': 'beginner',
      'totalLessons': 18,
      'totalXP': 180,
      'units': [
        {
          'id': 'css_unit1',
          'name': 'CSS Basics',
          'description': 'Learn selectors, colors, and layout styles',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'css_l1',
              'name': 'Selectors',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'How do you select an element with id "title" in CSS?',
                  'code': null,
                  'options': ['#title', '.title', 'title', '*title'],
                  'correctAnswer': '#title',
                  'explanation': 'The # symbol selects an element by id.',
                  'hint': 'Think of CSS id selectors.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'css_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['selectors', 'styles', 'layout'],
    },
    'sql': {
      'id': 'sql',
      'name': 'SQL',
      'description': 'Learn SQL for querying and managing databases',
      'icon': 'sql',
      'color': '#4479A1',
      'category': 'data',
      'difficulty': 'beginner',
      'totalLessons': 22,
      'totalXP': 220,
      'units': [
        {
          'id': 'sql_unit1',
          'name': 'SQL Queries',
          'description': 'Learn SELECT statements and basic filters',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'sql_l1',
              'name': 'SELECT Queries',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'multipleChoice',
                  'questionText': 'Which SQL keyword retrieves data from a table?',
                  'code': null,
                  'options': ['SELECT', 'UPDATE', 'DELETE', 'INSERT'],
                  'correctAnswer': 'SELECT',
                  'explanation': 'SELECT is used to query data from tables.',
                  'hint': 'It starts with S.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'sql_cp1',
            'name': 'Queries Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['queries', 'SELECT', 'filters'],
    },
    'swift': {
      'id': 'swift',
      'name': 'Swift',
      'description': 'Learn Swift for iOS and macOS development',
      'icon': 'swift',
      'color': '#FA7343',
      'category': 'mobile',
      'difficulty': 'beginner',
      'totalLessons': 24,
      'totalXP': 240,
      'units': [
        {
          'id': 'swift_unit1',
          'name': 'Swift Basics',
          'description': 'Get started with Swift syntax and output',
          'requiredCrowns': 0,
          'lessons': [
            {
              'id': 'swift_l1',
              'name': 'Hello World',
              'xpReward': 10,
              'isCompleted': false,
              'crownsEarned': 0,
              'questions': [
                {
                  'id': 'q1',
                  'type': 'outputPrediction',
                  'questionText': 'What is printed by this Swift code?',
                  'code': 'print("Hello, Swift!")',
                  'options': ['Hello, Swift!', 'Hello Swift', 'print("Hello, Swift!")', 'Error'],
                  'correctAnswer': 'Hello, Swift!',
                  'explanation': 'The print() function outputs the string to the console.',
                  'hint': 'Use the exact string from the code.',
                  'difficulty': 1,
                },
              ],
            },
          ],
          'checkpoint': {
            'id': 'swift_cp1',
            'name': 'Basics Checkpoint',
            'xpReward': 20,
            'isCompleted': false,
            'questions': [],
          },
        },
      ],
      'skills': ['print', 'syntax', 'variables'],
    },
  };
}
