import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:sanad_lingo/core/utils/demo_mode.dart';
import 'package:sanad_lingo/models/public_profile_model.dart';
import 'package:sanad_lingo/models/user_model.dart';
import 'package:sanad_lingo/services/analytics_service.dart';

class _RecordingBackend implements AnalyticsBackend {
  final List<(String, Map<String, Object?>)> events = [];
  String? userId;

  @override
  Future<void> logEvent(String name, Map<String, Object?> parameters) async {
    events.add((name, parameters));
  }

  @override
  Future<void> setUserId(String? userId) async {
    this.userId = userId;
  }
}

void main() {
  group('DemoMode release gating', () {
    test('demo allowed only in non-release without Firebase', () {
      expect(
        DemoMode.allowed(isRelease: false, firebaseAvailable: false),
        isTrue,
      );
      expect(
        DemoMode.allowed(isRelease: true, firebaseAvailable: false),
        isFalse,
      );
      expect(
        DemoMode.allowed(isRelease: false, firebaseAvailable: true),
        isFalse,
      );
      expect(
        DemoMode.allowed(isRelease: true, firebaseAvailable: true),
        isFalse,
      );
    });

    test('service unavailable only in release without Firebase', () {
      expect(
        DemoMode.serviceUnavailable(isRelease: true, firebaseAvailable: false),
        isTrue,
      );
      expect(
        DemoMode.serviceUnavailable(isRelease: false, firebaseAvailable: false),
        isFalse,
      );
      expect(
        DemoMode.serviceUnavailable(isRelease: true, firebaseAvailable: true),
        isFalse,
      );
    });
  });

  group('PublicProfile', () {
    final user = UserModel(
      id: 'uid-1',
      displayName: 'Ahmed K.',
      email: 'ahmed@example.com',
      createdAt: DateTime(2026),
      lastLogin: DateTime(2026),
      nativeLanguage: NativeLanguage.ar,
      totalXP: 1234,
      currentStreak: 7,
      gems: 999,
      inventory: const PowerUps(),
    );

    test('contains only public fields, no email/gems/progress', () {
      final json = PublicProfile.fromUser(user).toJson();
      expect(json.keys.toSet(), {
        'id',
        'displayName',
        'displayNameLower',
        'photoURL',
        'totalXP',
        'currentStreak',
      });
      expect(json['displayNameLower'], 'ahmed k.');
      expect(json.containsKey('email'), isFalse);
      expect(json.containsKey('gems'), isFalse);
    });

    test('round-trips through JSON', () {
      final profile = PublicProfile.fromJson(
        PublicProfile.fromUser(user).toJson(),
      );
      expect(profile.id, 'uid-1');
      expect(profile.displayName, 'Ahmed K.');
      expect(profile.totalXP, 1234);
      expect(profile.currentStreak, 7);
    });
  });

  group('Analytics backend dispatch', () {
    test('funnel events reach the attached backend', () async {
      final service = AnalyticsService();
      final backend = _RecordingBackend();
      service.setBackend(backend);
      addTearDown(() {
        service.setBackend(null);
        service.clearRecentEvents();
      });

      await service.logPaywallViewed(source: 'shop');
      await service.logPurchaseCompleted(
        productId: 'sanad_pro_yearly',
        tier: 'proYearly',
        price: 39.99,
        currency: 'USD',
      );
      await service.logGateHit(gate: 'daily_session_cap', courseId: 'python');
      await service.logLessonCompleted(
        courseId: 'python',
        lessonId: 'python_l1',
        xpEarned: 20,
      );
      await service.setUserId('uid-1');

      expect(backend.events.map((event) => event.$1), [
        'paywall_viewed',
        'purchase_completed',
        'gate_hit',
        'lesson_completed',
      ]);
      expect(backend.userId, 'uid-1');
    });

    test('Firebase parameter sanitization drops nulls, converts bools', () {
      final sanitized = FirebaseAnalyticsBackend.sanitizeParameters({
        'source': 'shop',
        'price': 39.99,
        'restored_pro': true,
        'missing': null,
      });
      expect(sanitized, {'source': 'shop', 'price': 39.99, 'restored_pro': 1});
    });
  });

  group('Firebase config files', () {
    test('firebase.json points at rules and indexes, both valid', () {
      final firebaseJson =
          jsonDecode(File('firebase.json').readAsStringSync())
              as Map<String, dynamic>;
      final firestore = firebaseJson['firestore'] as Map<String, dynamic>;
      expect(firestore['rules'], 'firestore.rules');
      expect(firestore['indexes'], 'firestore.indexes.json');

      final indexes =
          jsonDecode(File('firestore.indexes.json').readAsStringSync())
              as Map<String, dynamic>;
      expect(indexes['indexes'], isList);
      expect(indexes['fieldOverrides'], isList);
    });

    test('rules expose publicProfiles and keep users private', () {
      final rules = File('firestore.rules').readAsStringSync();
      expect(rules, contains('match /publicProfiles/{userId}'));
      expect(rules, contains('allow get, list: if signedIn();'));
      expect(rules, contains('allow get, list: if isOwner(userId);'));
    });
  });

  group('Localization', () {
    test('new keys exist in all four languages', () {
      const keys = [
        'service_unavailable_title',
        'service_unavailable_body',
        'leaderboard_empty',
        'share_result_subject',
        'share_result_text',
        'free_v1_title',
        'free_v1_subtitle',
        'scaffold_output_prediction',
        'scaffold_output_prediction_tip',
        'scaffold_multiple_choice',
        'scaffold_multiple_choice_tip',
        'scaffold_true_false',
        'scaffold_true_false_tip',
        'scaffold_bug_fixing',
        'scaffold_bug_fixing_tip',
        'scaffold_fill_in_blank',
        'scaffold_fill_in_blank_tip',
        'scaffold_code_ordering',
        'scaffold_code_ordering_tip',
        'scaffold_matching',
        'scaffold_matching_tip',
        'scaffold_code_writing',
        'scaffold_code_writing_tip',
        'explanation_title',
        'glossary',
        'glossary_intro',
      ];
      for (final lang in ['en', 'ar', 'es', 'fr']) {
        final translations =
            jsonDecode(File('assets/l10n/app_$lang.json').readAsStringSync())
                as Map<String, dynamic>;
        for (final key in keys) {
          expect(translations[key], isNotEmpty, reason: '$lang/$key');
        }
        // 198 keys through the capstone project strings, plus 19
        // Arabic-scaffolding/glossary keys (2026-12-26).
        expect(translations, hasLength(217), reason: lang);
      }
    });
  });
}
