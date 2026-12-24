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

  Future<void> logPaywallViewed({
    required String source,
    String? currentTier,
  }) {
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
}
