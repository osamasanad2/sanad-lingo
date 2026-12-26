import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:purchases_flutter/purchases_flutter.dart';

import '../core/constants/app_constants.dart';
import '../models/subscription_model.dart';
import 'analytics_service.dart';

/// Real store billing for SanadLingo Pro, via RevenueCat
/// (`purchases_flutter`) on top of Google Play Billing / Apple IAP.
///
/// Owner decision (2026-12-26): v1 launches fully free, so
/// [AppConstants.monetizationEnabled] is false by default and this
/// service stays dormant — RevenueCat is never configured, no
/// purchase is offered, and everyone gets the full learning product.
/// The code below is kept for the post-v1 monetization phase and only
/// activates in a build with
/// `--dart-define=MONETIZATION_ENABLED=true`.
///
/// When monetization is enabled, the source of truth is the store
/// entitlement `pro` as reported by RevenueCat. Nothing is persisted
/// locally as entitlement, and Pro is never granted by client-side
/// simulation. When no RevenueCat API key
/// is provided at build time the service reports
/// [BillingAvailability.unavailable] and every purchase attempt fails
/// cleanly — see docs/MONETIZATION_SETUP.md for owner setup.
///
/// Build with public SDK keys only (never secret keys):
/// ```
/// flutter build appbundle \
///   --dart-define=REVENUECAT_ANDROID_API_KEY=goog_... \
///   --dart-define=REVENUECAT_IOS_API_KEY=appl_...
/// ```
class SubscriptionService {
  static final SubscriptionService _instance = SubscriptionService._internal();

  factory SubscriptionService() => _instance;

  SubscriptionService._internal()
    : _androidApiKey = const String.fromEnvironment(
        'REVENUECAT_ANDROID_API_KEY',
      ),
      _iosApiKey = const String.fromEnvironment('REVENUECAT_IOS_API_KEY'),
      _platformOverride = null,
      monetizationEnabled = AppConstants.monetizationEnabled;

  /// Test constructor with explicit keys/platform. Empty keys must yield
  /// unavailable billing and never grant Pro.
  @visibleForTesting
  SubscriptionService.forTesting({
    required String androidApiKey,
    required String iosApiKey,
    TargetPlatform? platformOverride,
    this.monetizationEnabled = AppConstants.monetizationEnabled,
  }) : _androidApiKey = androidApiKey,
       _iosApiKey = iosApiKey,
       _platformOverride = platformOverride;

  /// RevenueCat entitlement identifier granting Pro access.
  static const String proEntitlementId = 'pro';

  static const String monthlyProductId = 'sanad_pro_monthly';
  static const String yearlyProductId = 'sanad_pro_yearly';

  /// Whether this build sells Pro at all. False in free v1.
  final bool monetizationEnabled;

  final String _androidApiKey;
  final String _iosApiKey;
  final TargetPlatform? _platformOverride;
  final AnalyticsService _analytics = AnalyticsService();

  bool _initialized = false;
  bool _configured = false;
  String? _appUserId;

  /// Packages from the current RevenueCat offering, by product id.
  final Map<String, Package> _packagesByProductId = {};

  /// Reactive subscription state for UI widgets. Mirrors the store
  /// entitlement; starts free and only changes from RevenueCat data.
  final ValueNotifier<UserSubscription> subscriptionNotifier =
      ValueNotifier<UserSubscription>(const UserSubscription.free());

  /// Whether real billing can be used in this build.
  final ValueNotifier<BillingAvailability> billingAvailabilityNotifier =
      ValueNotifier<BillingAvailability>(BillingAvailability.unknown);

  /// Plans with store-localized prices once offerings load; fallback
  /// USD display prices before that.
  final ValueNotifier<List<SubscriptionPlan>> plansNotifier =
      ValueNotifier<List<SubscriptionPlan>>(fallbackPlans);

  bool get isPro => subscriptionNotifier.value.isPro;

  /// Whether hearts are unlimited: always in free v1, otherwise Pro.
  bool get hasUnlimitedHearts => !monetizationEnabled || isPro;

  bool get isBillingAvailable =>
      billingAvailabilityNotifier.value == BillingAvailability.available;

  /// Store subscription-management URL for the current user, if known.
  /// Cancellation happens in the store, never inside the app.
  String? get managementUrl => subscriptionNotifier.value.managementUrl;

  /// Honest Pro benefits: only features implemented and gated today.
  /// Do not advertise offline mode, verified certificates or ad removal
  /// until they exist.
  static const List<String> proFeatures = [
    'Unlimited Hearts',
    'Full Question Bank (1,140 questions per language)',
    'Unlimited Mastery Sessions',
    'All Units & Advanced Lessons',
  ];

  /// Fallback plans shown before store offerings load. Prices are the
  /// global USD list prices; the store overrides them with localized,
  /// regional prices (e.g. EGP in Egypt) once offerings are fetched.
  static const List<SubscriptionPlan> fallbackPlans = [
    SubscriptionPlan(
      id: yearlyProductId,
      tier: SubscriptionTier.proYearly,
      priceUsd: 39.99,
      billingPeriod: 'yr',
      // $39.99/yr vs 12 x $6.99 = $83.88.
      savingsPercent: 52,
      features: proFeatures,
    ),
    SubscriptionPlan(
      id: monthlyProductId,
      tier: SubscriptionTier.proMonthly,
      priceUsd: 6.99,
      billingPeriod: 'mo',
      savingsPercent: 0,
      features: proFeatures,
    ),
  ];

  /// Plans for the paywall: store-priced once loaded, fallback before.
  List<SubscriptionPlan> get availablePlans => plansNotifier.value;

  String get _apiKeyForPlatform {
    final platform = _platformOverride ?? defaultTargetPlatform;
    switch (platform) {
      case TargetPlatform.android:
        return _androidApiKey;
      case TargetPlatform.iOS:
      case TargetPlatform.macOS:
        return _iosApiKey;
      default:
        return '';
    }
  }

  /// Configures RevenueCat once. Safe to call repeatedly and safe when
  /// no API key is configured (billing becomes unavailable, user stays
  /// free). [appUserId] should be the Firebase UID when signed in so the
  /// entitlement follows the account across devices.
  Future<void> init({String? appUserId}) async {
    if (!monetizationEnabled) {
      // Free v1: RevenueCat stays dormant. Never configure the SDK,
      // never prompt a purchase, and never grant a fake entitlement;
      // EntitlementGate opens everything because monetization is off.
      _initialized = true;
      _configured = false;
      billingAvailabilityNotifier.value = BillingAvailability.unavailable;
      subscriptionNotifier.value = const UserSubscription.free();
      return;
    }
    if (appUserId != null && appUserId.isNotEmpty) {
      _appUserId = appUserId;
    }
    if (_initialized) {
      if (_configured && _appUserId != null) {
        await logIn(_appUserId!);
      }
      return;
    }
    _initialized = true;

    final apiKey = _apiKeyForPlatform.trim();
    if (apiKey.isEmpty) {
      billingAvailabilityNotifier.value = BillingAvailability.unavailable;
      subscriptionNotifier.value = const UserSubscription.free();
      debugPrint(
        '[SubscriptionService] No RevenueCat API key for this platform; '
        'billing unavailable, Pro cannot be granted.',
      );
      return;
    }

    try {
      await Purchases.setLogLevel(kDebugMode ? LogLevel.debug : LogLevel.info);
      final configuration = PurchasesConfiguration(apiKey);
      if (_appUserId != null) {
        configuration.appUserID = _appUserId;
      }
      await Purchases.configure(configuration);
      _configured = true;
      billingAvailabilityNotifier.value = BillingAvailability.available;
      Purchases.addCustomerInfoUpdateListener(_applyCustomerInfo);
      _applyCustomerInfo(await Purchases.getCustomerInfo());
      await loadOfferings();
    } catch (e) {
      _configured = false;
      billingAvailabilityNotifier.value = BillingAvailability.unavailable;
      subscriptionNotifier.value = const UserSubscription.free();
      debugPrint('[SubscriptionService] RevenueCat configure failed: $e');
    }
  }

  /// Links the RevenueCat customer to the signed-in account (Firebase
  /// UID). Call after sign-in; purchases then follow the account.
  Future<void> logIn(String appUserId) async {
    if (!monetizationEnabled || appUserId.isEmpty) return;
    _appUserId = appUserId;
    if (!_configured) {
      await init(appUserId: appUserId);
      return;
    }
    try {
      final result = await Purchases.logIn(appUserId);
      _applyCustomerInfo(result.customerInfo);
    } catch (e) {
      debugPrint('[SubscriptionService] RevenueCat logIn failed: $e');
    }
  }

  /// Returns RevenueCat to an anonymous customer after sign-out. The
  /// entitlement stays attached to the account/store receipt and can be
  /// restored by signing in again or via Restore Purchases.
  Future<void> logOut() async {
    if (!monetizationEnabled) {
      _appUserId = null;
      subscriptionNotifier.value = const UserSubscription.free();
      return;
    }
    _appUserId = null;
    if (!_configured) {
      subscriptionNotifier.value = const UserSubscription.free();
      return;
    }
    try {
      _applyCustomerInfo(await Purchases.logOut());
    } catch (e) {
      // logOut throws when already anonymous; state is free either way.
      debugPrint('[SubscriptionService] RevenueCat logOut: $e');
      subscriptionNotifier.value = const UserSubscription.free();
    }
  }

  /// Fetches the current offering and refreshes plan prices/trial info
  /// from the store. No-op (fallback prices stay) when billing is
  /// unavailable or the offering is not configured yet.
  Future<void> loadOfferings() async {
    if (!_configured) return;
    try {
      final offerings = await Purchases.getOfferings();
      final packages = offerings.current?.availablePackages ?? const [];
      _packagesByProductId
        ..clear()
        ..addEntries(
          packages.map((p) => MapEntry(p.storeProduct.identifier, p)),
        );

      plansNotifier.value = fallbackPlans.map((plan) {
        final package = _packageForPlan(plan, packages);
        if (package == null) return plan;
        final product = package.storeProduct;
        final intro = product.introductoryPrice;
        final hasFreeTrial = intro != null && intro.price == 0;
        return plan.copyWith(
          storePriceString: product.priceString,
          storePricePerMonthString: product.pricePerMonthString,
          currencyCode: product.currencyCode,
          hasFreeTrial: hasFreeTrial,
          trialLengthLabel: hasFreeTrial
              ? trialLengthLabel(
                  intro.periodNumberOfUnits,
                  intro.periodUnit.name,
                )
              : null,
        );
      }).toList();
    } catch (e) {
      debugPrint('[SubscriptionService] Loading offerings failed: $e');
    }
  }

  Package? _packageForPlan(SubscriptionPlan plan, List<Package> packages) {
    final byProductId = _packagesByProductId[plan.id];
    if (byProductId != null) return byProductId;
    final wantedType = plan.tier == SubscriptionTier.proYearly
        ? PackageType.annual
        : PackageType.monthly;
    for (final package in packages) {
      if (package.packageType == wantedType) return package;
    }
    return null;
  }

  /// Human label for a store trial length, e.g. `7 days`, `1 week`.
  static String trialLengthLabel(int units, String unitName) {
    final unit = unitName.toLowerCase();
    if (units == 1) return '1 $unit';
    return '$units ${unit}s';
  }

  /// Purchases [tier] through the store. Never grants Pro locally:
  /// success means RevenueCat reported the `pro` entitlement active.
  Future<PurchaseOutcome> purchasePlan(
    SubscriptionTier tier, {
    String source = 'paywall',
  }) async {
    if (!monetizationEnabled) {
      return const PurchaseOutcome.failure(
        'SanadLingo is fully free in this version. '
        'All lessons, review and exams are already unlocked.',
      );
    }
    if (tier == SubscriptionTier.free) {
      return const PurchaseOutcome.failure('Free is not a purchasable plan.');
    }
    final plan = availablePlans.firstWhere(
      (p) => p.tier == tier,
      orElse: () => fallbackPlans.firstWhere((p) => p.tier == tier),
    );

    await init();
    if (!isBillingAvailable) {
      await _analytics.logBillingUnavailable(source: source);
      return const PurchaseOutcome.failure(
        'Subscriptions are not available in this build yet. '
        'Please update the app or try again later.',
      );
    }

    var package = _packagesByProductId[plan.id];
    if (package == null) {
      await loadOfferings();
      package =
          _packagesByProductId[plan.id] ??
          _packageForPlan(plan, _packagesByProductId.values.toList());
    }
    if (package == null) {
      return const PurchaseOutcome.failure(
        'This plan is not available from the store right now. '
        'Please try again later.',
      );
    }

    await _analytics.logPurchaseStarted(
      productId: plan.id,
      tier: tier.name,
      source: source,
    );
    try {
      final result = await Purchases.purchase(PurchaseParams.package(package));
      _applyCustomerInfo(result.customerInfo);
      final subscription = subscriptionNotifier.value;
      if (!subscription.isPro) {
        await _analytics.logPurchaseFailed(
          productId: plan.id,
          tier: tier.name,
          reason: 'entitlement_not_active',
        );
        return const PurchaseOutcome.failure(
          'The purchase finished but Pro is not active yet. '
          'Tap Restore Purchases, or contact support if it persists.',
        );
      }
      if (subscription.isTrial) {
        await _analytics.logTrialStarted(productId: plan.id, tier: tier.name);
      }
      await _analytics.logPurchaseCompleted(
        productId: plan.id,
        tier: tier.name,
        price: package.storeProduct.price,
        currency: package.storeProduct.currencyCode,
      );
      return PurchaseOutcome.success(subscription);
    } on PlatformException catch (e) {
      final outcome = _outcomeForPlatformException(e);
      if (outcome.cancelled) {
        await _analytics.logPurchaseCancelled(
          productId: plan.id,
          tier: tier.name,
        );
      } else {
        await _analytics.logPurchaseFailed(
          productId: plan.id,
          tier: tier.name,
          reason: e.code,
        );
      }
      return outcome;
    } catch (e) {
      await _analytics.logPurchaseFailed(
        productId: plan.id,
        tier: tier.name,
        reason: 'unknown',
      );
      return const PurchaseOutcome.failure(
        'Something went wrong with the purchase. You were not charged '
        'for Pro unless the store confirmed it; please try again.',
      );
    }
  }

  /// Restores previous store purchases for this account/device.
  Future<PurchaseOutcome> restorePurchases() async {
    if (!monetizationEnabled) {
      return const PurchaseOutcome.failure(
        'SanadLingo is fully free in this version, '
        'so there is nothing to restore.',
      );
    }
    await init();
    if (!isBillingAvailable) {
      await _analytics.logBillingUnavailable(source: 'restore');
      return const PurchaseOutcome.failure(
        'Subscriptions are not available in this build yet, so there '
        'is nothing to restore here.',
      );
    }
    try {
      _applyCustomerInfo(await Purchases.restorePurchases());
      final subscription = subscriptionNotifier.value;
      await _analytics.logRestoreCompleted(restoredPro: subscription.isPro);
      if (subscription.isPro) {
        return PurchaseOutcome.success(subscription);
      }
      return const PurchaseOutcome.failure(
        'No previous active Pro purchase was found for this account.',
      );
    } on PlatformException catch (e) {
      await _analytics.logRestoreCompleted(restoredPro: false);
      return _outcomeForPlatformException(e);
    } catch (_) {
      await _analytics.logRestoreCompleted(restoredPro: false);
      return const PurchaseOutcome.failure(
        'Restore failed. Check your connection and try again.',
      );
    }
  }

  PurchaseOutcome _outcomeForPlatformException(PlatformException e) {
    PurchasesErrorCode? code;
    try {
      code = PurchasesErrorHelper.getErrorCode(e);
    } catch (_) {
      code = null;
    }
    switch (code) {
      case PurchasesErrorCode.purchaseCancelledError:
        return const PurchaseOutcome.cancelled();
      case PurchasesErrorCode.networkError:
        return const PurchaseOutcome.failure(
          'Network error. Check your connection and try again.',
        );
      case PurchasesErrorCode.purchaseNotAllowedError:
        return const PurchaseOutcome.failure(
          'Purchases are not allowed on this device or account.',
        );
      case PurchasesErrorCode.paymentPendingError:
        return const PurchaseOutcome.failure(
          'Your payment is pending approval from the store. Pro will '
          'activate automatically once it completes.',
        );
      case PurchasesErrorCode.productAlreadyPurchasedError:
        return const PurchaseOutcome.failure(
          'You already own this plan. Tap Restore Purchases to activate it.',
        );
      case PurchasesErrorCode.storeProblemError:
        return const PurchaseOutcome.failure(
          'The store reported a problem. Please try again later.',
        );
      default:
        return const PurchaseOutcome.failure(
          'The purchase could not be completed. Please try again.',
        );
    }
  }

  void _applyCustomerInfo(CustomerInfo customerInfo) {
    final entitlement = customerInfo.entitlements.all[proEntitlementId];
    subscriptionNotifier.value = subscriptionFromEntitlement(
      entitlement == null
          ? null
          : EntitlementSnapshot(
              isActive: entitlement.isActive,
              productId: entitlement.productIdentifier,
              expirationDate: entitlement.expirationDate == null
                  ? null
                  : DateTime.tryParse(entitlement.expirationDate!),
              periodType: entitlement.periodType.name,
              willRenew: entitlement.willRenew,
              unsubscribeDetectedAt: entitlement.unsubscribeDetectedAt == null
                  ? null
                  : DateTime.tryParse(entitlement.unsubscribeDetectedAt!),
              billingIssueDetectedAt: entitlement.billingIssueDetectedAt == null
                  ? null
                  : DateTime.tryParse(entitlement.billingIssueDetectedAt!),
            ),
      managementUrl: customerInfo.managementURL,
    );
  }

  /// Returns the effective gem cost to refill hearts (0 when Pro).
  int heartRefillCost(int standardGemCost) =>
      hasUnlimitedHearts ? 0 : standardGemCost;

  /// Whether a heart refill can proceed: free for Pro, otherwise the
  /// user must hold enough earned gems.
  Future<bool> canRefillHearts({
    required int currentGems,
    required int standardGemCost,
  }) async {
    if (hasUnlimitedHearts) return true;
    return currentGems >= standardGemCost;
  }

  /// Real-money gem packs are intentionally disabled.
  ///
  /// Gems are a balance, so granting must happen server-side after a
  /// verified store transaction, deduplicated by transaction id (see
  /// docs/MONETIZATION_SETUP.md, webhook design). Until that backend
  /// exists, this never grants gems — the previous demo behaviour of
  /// granting gems for free is removed.
  Future<GemPurchaseOutcome> purchaseGemPack({
    required String packId,
    required int gemAmount,
  }) async {
    await _analytics.logBillingUnavailable(source: 'gem_pack:$packId');
    return const GemPurchaseOutcome(
      gemsGranted: 0,
      errorMessage:
          'Gem packs are not available yet. You can still earn gems by '
          'completing lessons and daily quests.',
    );
  }
}

/// Result of a gem-pack attempt. [gemsGranted] is only ever non-zero
/// after server-side verification of a store transaction.
class GemPurchaseOutcome {
  final int gemsGranted;
  final String? errorMessage;

  const GemPurchaseOutcome({required this.gemsGranted, this.errorMessage});

  bool get success => gemsGranted > 0;
}
