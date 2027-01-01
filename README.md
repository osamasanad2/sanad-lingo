# SanadLingo

**Learn programming through short, interactive missions.**

SanadLingo is a Flutter learning app that turns programming fundamentals into bite-sized lessons, code challenges, and a visible learning path. The project is under active development, with a local demo mode for trying the app without Firebase.

## Current status

The catalog has 16 beginner programming tracks—C++, C#, CSS, Dart, Go, HTML, Java, JavaScript, Kotlin, PHP, Python, Ruby, Rust, SQL, Swift, and TypeScript. Each track has six units and 20 lessons, for 320 lessons overall. The standard lesson sets and unit checkpoints contain 1,888 questions total (five per lesson and three per checkpoint), alongside a separate 1,060-question mastery bank for each track. Lesson introductions and course structure include Arabic, while quiz prompts and explanations are currently in English. These are introductory paths, not complete language references.

## Learning experience

- Short lessons with a briefing, code example, and key takeaway.
- Interactive question formats, including multiple choice, fill-in-the-blank, true/false, output prediction, and bug fixing.
- A colorful learning-path card with course completion, the next lesson, and a continue action.
- Unit checkpoints and lesson progression, with code snippets shown in relevant quiz questions.
- XP and crown-based progress, saved locally in demo mode.
- English, Arabic, Spanish, and French application interface.

## Run on Linux

### Requirements

- Flutter SDK 3.41 or later
- A Linux desktop environment with Flutter desktop support enabled

### Start the app

```bash
flutter pub get
dart run build_runner build --delete-conflicting-outputs
flutter run -d linux
```

When Firebase is not configured, choose **Continue Demo** on the login screen. Demo authentication and progress are stored locally; this mode is for development and is not production authentication.

### Validate changes

```bash
flutter test
flutter analyze
```

## Firebase

Firebase is optional for local development. No Firebase credentials or platform configuration files are included in this repository. Add your own Firebase configuration locally if you are setting up backend authentication or cloud data, and do not commit private credentials.

The demo leaderboard is sample data. A real shared leaderboard, production authentication, and cloud progress sync require a configured backend.

## Development roadmap

1. Extend the introductory paths with intermediate and advanced units.
2. Translate quiz prompts and explanations and expand Arabic/RTL testing.
3. Add executable coding practice with safe validation and useful feedback.
4. Configure production authentication, cloud progress, privacy, payments, and store-readiness.

## Technology

- Flutter and Dart
- BLoC for feature state
- GoRouter for navigation
- Freezed and JSON serialization for course and progress models
- SharedPreferences for local demo data
- Firebase integrations are optional and require project configuration

## License

This project is proprietary. No open-source license is granted.
