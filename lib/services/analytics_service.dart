import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/foundation.dart';

/// Represents a single tracked analytics event.
@immutable
class AnalyticsEvent {
  final String name;
  final Map<String, Object?> parameters;
  final DateTime timestamp;

  const AnalyticsEvent({
    required this.name,
    required this.parameters,
    required this.timestamp,
  });

  Map<String, Object?> toMap() => {
    'name': name,
    'parameters': parameters,
    'timestamp': timestamp.toIso8601String(),
  };

  @override
  String toString() =>
      'AnalyticsEvent(name: $name, parameters: $parameters, timestamp: ${timestamp.toIso8601String()})';
}

/// Pluggable backend interface for forwarding events to Firebase Analytics,
/// PostHog, Mixpanel, or any custom telemetry pipeline.
abstract class AnalyticsBackend {
  Future<void> logEvent(String name, Map<String, Object?> parameters);

  /// Associates events with a signed-in user (or clears it on sign-out).
  Future<void> setUserId(String? userId) async {}
}

/// Firebase Analytics backend. Only construct/attach this after
/// Firebase.initializeApp() succeeded; in local demo mode no backend
/// is attached and events stay in the in-memory buffer.
class FirebaseAnalyticsBackend implements AnalyticsBackend {
  FirebaseAnalyticsBackend([FirebaseAnalytics? analytics])
    : _analytics = analytics ?? FirebaseAnalytics.instance;

  final FirebaseAnalytics _analytics;

  /// True when a Firebase app exists, so main() can decide whether to
  /// attach this backend at all.
  static bool get isAvailable => Firebase.apps.isNotEmpty;

  @override
  Future<void> logEvent(String name, Map<String, Object?> parameters) {
    return _analytics.logEvent(
      name: name,
      parameters: sanitizeParameters(parameters),
    );
  }

  @override
  Future<void> setUserId(String? userId) {
    return _analytics.setUserId(id: userId);
  }

  /// Google Analytics accepts only String/num parameter values.
  /// Booleans become 1/0, nulls are dropped, everything else is
  /// stringified. Kept static and pure for unit tests.
  static Map<String, Object> sanitizeParameters(
    Map<String, Object?> parameters,
  ) {
    final sanitized = <String, Object>{};
    for (final entry in parameters.entries) {
      final value = entry.value;
      if (value == null) continue;
      if (value is String || value is num) {
        sanitized[entry.key] = value;
      } else if (value is bool) {
        sanitized[entry.key] = value ? 1 : 0;
      } else {
        sanitized[entry.key] = value.toString();
      }
    }
    return sanitized;
  }
}

/// Clean, backend-agnostic analytics service for tracking product engagement
/// and monetization funnels.
///
/// When no remote [AnalyticsBackend] is attached (e.g. local dev or before
/// Firebase Analytics / PostHog / Mixpanel is configured), events are stored in
/// an in-memory ring buffer and printed via [debugPrint].
class AnalyticsService {
  static final AnalyticsService _instance = AnalyticsService._internal();
  factory AnalyticsService() => _instance;

  AnalyticsService._internal();

  /// Maximum number of recent events retained in memory for debugging/QA.
  static const int maxRecentEvents = 100;

  final List<AnalyticsEvent> _recentEvents = <AnalyticsEvent>[];
  AnalyticsBackend? _backend;

  /// Read-only view of recently logged events in chronological order.
  List<AnalyticsEvent> get recentEvents => List.unmodifiable(_recentEvents);

  /// Whether a remote analytics backend is currently configured.
  bool get hasRemoteBackend => _backend != null;

  /// Attaches (or detaches when `null`) a remote [AnalyticsBackend].
  void setBackend(AnalyticsBackend? backend) {
    _backend = backend;
  }

  /// Forwards the signed-in user id to the backend (null on sign-out).
  Future<void> setUserId(String? userId) async {
    if (_backend == null) return;
    try {
      await _backend!.setUserId(userId);
    } catch (e) {
      debugPrint('[AnalyticsService] setUserId error: $e');
    }
  }

  /// Clears the in-memory event buffer (useful for tests and debug overlays).
  void clearRecentEvents() {
    _recentEvents.clear();
  }

  /// Logs a generic event to the in-memory buffer and the active backend.
  Future<void> logEvent(
    String name, [
    Map<String, Object?> parameters = const {},
  ]) async {
    final sanitized = Map<String, Object?>.unmodifiable(parameters);
    final event = AnalyticsEvent(
      name: name,
      parameters: sanitized,
      timestamp: DateTime.now().toUtc(),
    );

    _recentEvents.add(event);
    if (_recentEvents.length > maxRecentEvents) {
      _recentEvents.removeAt(0);
    }

    if (_backend != null) {
      try {
        await _backend!.logEvent(name, sanitized);
      } catch (e) {
        debugPrint('[AnalyticsService] Backend error for "$name": $e');
      }
    } else if (kDebugMode) {
      debugPrint('[Analytics] $name $sanitized');
    }
  }

  // ─── Product & Learning Events ──────────────────────────────────

  Future<void> logLessonStarted({
    required String courseId,
    required String lessonId,
    int? lessonIndex,
  }) {
    return logEvent('lesson_started', {
      'course_id': courseId,
      'lesson_id': lessonId,
      if (lessonIndex != null) 'lesson_index': lessonIndex,
    });
  }

  Future<void> logLessonCompleted({
    required String courseId,
    required String lessonId,
    required int xpEarned,
    int? durationSeconds,
    double? accuracy,
  }) {
    return logEvent('lesson_completed', {
      'course_id': courseId,
      'lesson_id': lessonId,
      'xp_earned': xpEarned,
      if (durationSeconds != null) 'duration_seconds': durationSeconds,
      if (accuracy != null) 'accuracy': accuracy,
    });
  }

  Future<void> logCodeChallengeSolved({
    required String language,
    required String challengeId,
    required bool passed,
    int? attempts,
  }) {
    return logEvent('code_challenge_solved', {
      'language': language,
      'challenge_id': challengeId,
      'passed': passed,
      if (attempts != null) 'attempts': attempts,
    });
  }

  Future<void> logLanguageChanged({
    required String previousLanguage,
    required String newLanguage,
  }) {
    return logEvent('language_changed', {
      'previous_language': previousLanguage,
      'new_language': newLanguage,
    });
  }

  // ─── Monetization Events ────────────────────────────────────────

  Future<void> logPaywallViewed({required String source, String? currentTier}) {
    return logEvent('paywall_viewed', {
      'source': source,
      if (currentTier != null) 'current_tier': currentTier,
    });
  }

  Future<void> logPurchaseCompleted({
    required String productId,
    required String tier,
    double? price,
    String? currency,
  }) {
    return logEvent('purchase_completed', {
      'product_id': productId,
      'tier': tier,
      if (price != null) 'price': price,
      if (currency != null) 'currency': currency,
    });
  }

  Future<void> logPurchaseStarted({
    required String productId,
    required String tier,
    String? source,
  }) {
    return logEvent('purchase_started', {
      'product_id': productId,
      'tier': tier,
      if (source != null) 'source': source,
    });
  }

  Future<void> logPurchaseCancelled({
    required String productId,
    required String tier,
  }) {
    return logEvent('purchase_cancelled', {
      'product_id': productId,
      'tier': tier,
    });
  }

  Future<void> logPurchaseFailed({
    required String productId,
    required String tier,
    String? reason,
  }) {
    return logEvent('purchase_failed', {
      'product_id': productId,
      'tier': tier,
      if (reason != null) 'reason': reason,
    });
  }

  Future<void> logTrialStarted({
    required String productId,
    required String tier,
  }) {
    return logEvent('trial_started', {'product_id': productId, 'tier': tier});
  }

  Future<void> logRestoreCompleted({required bool restoredPro}) {
    return logEvent('restore_completed', {'restored_pro': restoredPro});
  }

  Future<void> logBillingUnavailable({required String source}) {
    return logEvent('billing_unavailable', {'source': source});
  }

  /// A free-tier gate stopped the user (daily session cap, locked unit).
  /// This is the key paywall-placement signal: it measures where demand
  /// for Pro actually occurs.
  Future<void> logGateHit({
    required String gate,
    String? courseId,
    String? lessonId,
  }) {
    return logEvent('gate_hit', {
      'gate': gate,
      if (courseId != null) 'course_id': courseId,
      if (lessonId != null) 'lesson_id': lessonId,
    });
  }
}
