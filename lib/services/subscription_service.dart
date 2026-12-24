import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/subscription_model.dart';

/// Manages SanadLingo Pro subscriptions and in-app purchase helpers.
///
/// Persists subscription state locally via [SharedPreferences] for offline/demo
/// mode, while keeping the public API cleanly structured so RevenueCat or
/// `in_app_purchase` can be plugged in later without changing UI callers.
class SubscriptionService {
  static final SubscriptionService _instance = SubscriptionService._internal();

  factory SubscriptionService() => _instance;

  SubscriptionService._internal();

  static const String _storageKey = 'sanad_lingo_user_subscription';
  static const String _lastPurchasedTierKey = 'sanad_lingo_last_purchased_tier';

  bool _initialized = false;

  /// Reactive subscription state for UI widgets.
  final ValueNotifier<UserSubscription> subscriptionNotifier =
      ValueNotifier<UserSubscription>(const UserSubscription.free());

  /// Convenience getter for checking whether the user currently has Pro access.
  bool get isPro => subscriptionNotifier.value.isPro;

  /// Whether the user has unlimited hearts (granted by Pro).
  bool get hasUnlimitedHearts => isPro;

  /// Standard Pro benefits shared across plans.
  static const List<String> proFeatures = [
    'Unlimited Hearts',
    'Ad-Free Learning',
    'Intermediate & Advanced Tracks',
    'Verified Certificates',
    'Offline Mode',
  ];

  /// Available subscription plans displayed on the paywall.
  List<SubscriptionPlan> get availablePlans => const [
        SubscriptionPlan(
          id: 'sanad_pro_yearly',
          tier: SubscriptionTier.proYearly,
          priceUsd: 59.99,
          billingPeriod: 'yr',
          savingsPercent: 50,
          features: proFeatures,
        ),
        SubscriptionPlan(
          id: 'sanad_pro_monthly',
          tier: SubscriptionTier.proMonthly,
          priceUsd: 9.99,
          billingPeriod: 'mo',
          savingsPercent: 0,
          features: proFeatures,
        ),
      ];

  /// Loads persisted subscription state from local storage.
  Future<void> init() async {
    if (_initialized) return;
    final prefs = await SharedPreferences.getInstance();
    final rawJson = prefs.getString(_storageKey);

    if (rawJson != null && rawJson.isNotEmpty) {
      try {
        final decoded = jsonDecode(rawJson) as Map<String, dynamic>;
        final subscription = UserSubscription.fromJson(decoded);
        if (subscription.isPro) {
          subscriptionNotifier.value = subscription;
        } else {
          subscriptionNotifier.value = const UserSubscription.free();
        }
      } catch (_) {
        subscriptionNotifier.value = const UserSubscription.free();
      }
    }
    _initialized = true;
  }

  /// Purchases (or starts a 7-day trial for) the given [tier].
  ///
  /// Returns `true` if the purchase succeeded.
  Future<bool> purchasePlan(SubscriptionTier tier) async {
    if (tier == SubscriptionTier.free) {
      await cancelForDemo();
      return true;
    }

    // Simulate store latency; replace with RevenueCat / in_app_purchase call.
    await Future<void>.delayed(const Duration(milliseconds: 500));

    final now = DateTime.now();
    final Duration duration = tier == SubscriptionTier.proYearly
        ? const Duration(days: 365)
        : const Duration(days: 30);

    final updated = UserSubscription(
      tier: tier,
      isActive: true,
      expiresAt: now.add(duration),
      isTrial: true,
    );

    await _persistSubscription(updated);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_lastPurchasedTierKey, tier.name);
    subscriptionNotifier.value = updated;
    return true;
  }

  /// Restores a previously purchased subscription if one exists.
  ///
  /// Returns `true` if an active subscription was restored.
  Future<bool> restorePurchases() async {
    await Future<void>.delayed(const Duration(milliseconds: 500));

    final prefs = await SharedPreferences.getInstance();
    final rawJson = prefs.getString(_storageKey);
    if (rawJson != null && rawJson.isNotEmpty) {
      try {
        final decoded = jsonDecode(rawJson) as Map<String, dynamic>;
        final existing = UserSubscription.fromJson(decoded);
        if (existing.isPro) {
          subscriptionNotifier.value = existing;
          return true;
        }
      } catch (_) {
        // Fall through to check last purchased tier.
      }
    }

    final lastTierName = prefs.getString(_lastPurchasedTierKey);
    if (lastTierName != null) {
      final restoredTier = SubscriptionTier.values.firstWhere(
        (t) => t.name == lastTierName,
        orElse: () => SubscriptionTier.free,
      );
      if (restoredTier != SubscriptionTier.free) {
        final duration = restoredTier == SubscriptionTier.proYearly
            ? const Duration(days: 365)
            : const Duration(days: 30);
        final restored = UserSubscription(
          tier: restoredTier,
          isActive: true,
          expiresAt: DateTime.now().add(duration),
          isTrial: false,
        );
        await _persistSubscription(restored);
        subscriptionNotifier.value = restored;
        return true;
      }
    }

    return false;
  }

  /// Cancels the active subscription for local demo/testing purposes.
  Future<void> cancelForDemo() async {
    const freeSub = UserSubscription.free();
    await _persistSubscription(freeSub);
    subscriptionNotifier.value = freeSub;
  }

  /// Returns the effective gem cost to refill hearts (0 when Pro).
  int heartRefillCost(int standardGemCost) => isPro ? 0 : standardGemCost;

  /// Helper to process a heart refill request.
  ///
  /// Always succeeds immediately when [isPro] is true; otherwise verifies
  /// the user has enough [currentGems] to cover [standardGemCost].
  Future<bool> canRefillHearts({
    required int currentGems,
    required int standardGemCost,
  }) async {
    if (isPro) return true;
    return currentGems >= standardGemCost;
  }

  /// Helper to purchase a real-money gem pack (demo/offline implementation).
  ///
  /// Replace with store billing verification when integrating RevenueCat or
  /// `in_app_purchase`. Returns the number of gems granted (0 on failure).
  Future<int> purchaseGemPack({
    required String packId,
    required int gemAmount,
  }) async {
    if (packId.isEmpty || gemAmount <= 0) return 0;
    await Future<void>.delayed(const Duration(milliseconds: 400));
    return gemAmount;
  }

  Future<void> _persistSubscription(UserSubscription subscription) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_storageKey, jsonEncode(subscription.toJson()));
  }
}
