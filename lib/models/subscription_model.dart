import 'package:equatable/equatable.dart';

/// Represents the available subscription tiers in SanadLingo.
enum SubscriptionTier { free, proMonthly, proYearly }

/// Lifecycle state of the `pro` entitlement, as reported by the store via
/// RevenueCat. Access is granted for [trial], [active],
/// [cancelledButValid] and [gracePeriod]; never for [free] or [expired].
enum SubscriptionStatus {
  /// No entitlement has ever been purchased (or billing is unavailable).
  free,

  /// In a free-trial period; converts to paid unless cancelled.
  trial,

  /// Paid and set to renew.
  active,

  /// Cancelled by the user but still valid until [UserSubscription.expiresAt].
  cancelledButValid,

  /// Renewal payment failed but the store still grants access while it
  /// retries (grace period / billing retry). The user should be prompted
  /// to fix their payment method.
  gracePeriod,

  /// Entitlement existed but has ended (expired, refunded, or billing
  /// issue unresolved past the grace period).
  expired,
}

/// Whether real store billing can be used in this build.
///
/// Billing is [unavailable] when no RevenueCat API key was provided via
/// `--dart-define` (see docs/MONETIZATION_SETUP.md). In that state the app
/// must never grant Pro locally; the paywall shows an unavailable message.
enum BillingAvailability {
  /// Not yet initialised.
  unknown,

  /// RevenueCat configured; offerings may still be loading.
  available,

  /// No API key / unsupported platform / configuration failed.
  unavailable,
}

/// Immutable representation of a purchasable subscription plan.
///
/// [priceUsd] is the fallback display price used before store offerings
/// load. Once offerings are fetched, [storePriceString] carries the
/// store-localized price (currency, tax and regional pricing applied by
/// Google Play / App Store) and always wins for display.
class SubscriptionPlan extends Equatable {
  /// Store product identifier, e.g. `sanad_pro_monthly`.
  final String id;
  final SubscriptionTier tier;

  /// Fallback USD price, only for display before offerings load.
  final double priceUsd;

  /// 'mo' or 'yr'.
  final String billingPeriod;
  final int savingsPercent;
  final List<String> features;

  /// Store-localized formatted price, e.g. `EGP 149.00`. Null until the
  /// offering for this plan has loaded from the store.
  final String? storePriceString;

  /// Store-localized price per month for the yearly plan, when the store
  /// provides it.
  final String? storePricePerMonthString;

  /// ISO currency code of [storePriceString], when known.
  final String? currencyCode;

  /// True only when the store product actually carries a free-trial
  /// introductory offer. The paywall must not promise a trial otherwise.
  final bool hasFreeTrial;

  /// Human label for the trial length as configured in the store,
  /// e.g. `7 days`. Null when [hasFreeTrial] is false.
  final String? trialLengthLabel;

  const SubscriptionPlan({
    required this.id,
    required this.tier,
    required this.priceUsd,
    required this.billingPeriod,
    this.savingsPercent = 0,
    required this.features,
    this.storePriceString,
    this.storePricePerMonthString,
    this.currencyCode,
    this.hasFreeTrial = false,
    this.trialLengthLabel,
  });

  /// Price shown to the user: store-localized when available, otherwise
  /// the USD fallback.
  String get formattedPrice {
    final storePrice = storePriceString;
    if (storePrice != null && storePrice.isNotEmpty) {
      return '$storePrice/$billingPeriod';
    }
    return '\$${priceUsd.toStringAsFixed(2)}/$billingPeriod';
  }

  bool get hasSavings => savingsPercent > 0;

  /// True once this plan's price came from the store rather than fallback.
  bool get hasStorePrice =>
      storePriceString != null && storePriceString!.isNotEmpty;

  SubscriptionPlan copyWith({
    String? storePriceString,
    String? storePricePerMonthString,
    String? currencyCode,
    bool? hasFreeTrial,
    String? trialLengthLabel,
  }) {
    return SubscriptionPlan(
      id: id,
      tier: tier,
      priceUsd: priceUsd,
      billingPeriod: billingPeriod,
      savingsPercent: savingsPercent,
      features: features,
      storePriceString: storePriceString ?? this.storePriceString,
      storePricePerMonthString:
          storePricePerMonthString ?? this.storePricePerMonthString,
      currencyCode: currencyCode ?? this.currencyCode,
      hasFreeTrial: hasFreeTrial ?? this.hasFreeTrial,
      trialLengthLabel: trialLengthLabel ?? this.trialLengthLabel,
    );
  }

  @override
  List<Object?> get props => [
    id,
    tier,
    priceUsd,
    billingPeriod,
    savingsPercent,
    features,
    storePriceString,
    storePricePerMonthString,
    currencyCode,
    hasFreeTrial,
    trialLengthLabel,
  ];
}

/// Immutable representation of the current user's subscription state.
///
/// This is a *mirror* of the store entitlement reported by RevenueCat; it
/// is never persisted locally as a source of truth and never created by
/// client-side purchase simulation.
class UserSubscription extends Equatable {
  final SubscriptionTier tier;
  final bool isActive;
  final DateTime? expiresAt;
  final bool isTrial;
  final SubscriptionStatus status;

  /// Whether the underlying subscription will renew at period end.
  final bool willRenew;

  /// Store product that granted the entitlement, when known.
  final String? productId;

  /// Store subscription-management URL, when RevenueCat provides one.
  final String? managementUrl;

  const UserSubscription({
    required this.tier,
    required this.isActive,
    this.expiresAt,
    this.isTrial = false,
    this.status = SubscriptionStatus.free,
    this.willRenew = false,
    this.productId,
    this.managementUrl,
  });

  /// Default free-tier subscription state.
  const UserSubscription.free()
    : tier = SubscriptionTier.free,
      isActive = false,
      expiresAt = null,
      isTrial = false,
      status = SubscriptionStatus.free,
      willRenew = false,
      productId = null,
      managementUrl = null;

  /// Returns true when the user currently has Pro access.
  ///
  /// Access requires an active entitlement that has not expired. A
  /// cancelled-but-valid or grace-period entitlement is still active
  /// until [expiresAt]; an expired one never grants access.
  bool get isPro {
    if (!isActive || tier == SubscriptionTier.free) return false;
    if (status == SubscriptionStatus.expired) return false;
    if (expiresAt != null && !expiresAt!.isAfter(DateTime.now())) {
      return false;
    }
    return true;
  }

  /// True when access continues but the user should be nudged: cancelled
  /// (ends at [expiresAt]) or in a billing grace period.
  bool get needsAttention =>
      status == SubscriptionStatus.cancelledButValid ||
      status == SubscriptionStatus.gracePeriod;

  UserSubscription copyWith({
    SubscriptionTier? tier,
    bool? isActive,
    DateTime? expiresAt,
    bool clearExpiresAt = false,
    bool? isTrial,
    SubscriptionStatus? status,
    bool? willRenew,
    String? productId,
    String? managementUrl,
  }) {
    return UserSubscription(
      tier: tier ?? this.tier,
      isActive: isActive ?? this.isActive,
      expiresAt: clearExpiresAt ? null : (expiresAt ?? this.expiresAt),
      isTrial: isTrial ?? this.isTrial,
      status: status ?? this.status,
      willRenew: willRenew ?? this.willRenew,
      productId: productId ?? this.productId,
      managementUrl: managementUrl ?? this.managementUrl,
    );
  }

  @override
  List<Object?> get props => [
    tier,
    isActive,
    expiresAt,
    isTrial,
    status,
    willRenew,
    productId,
    managementUrl,
  ];
}

/// Plain-data snapshot of a store entitlement, decoupled from the
/// RevenueCat SDK types so the state mapping can be unit-tested without
/// the plugin. [SubscriptionService] builds this from `EntitlementInfo`.
class EntitlementSnapshot extends Equatable {
  final bool isActive;
  final String? productId;
  final DateTime? expirationDate;

  /// RevenueCat period type name: `trial`, `intro`, `normal`, `prepaid`
  /// or `unknown`.
  final String periodType;
  final bool willRenew;
  final DateTime? unsubscribeDetectedAt;
  final DateTime? billingIssueDetectedAt;

  const EntitlementSnapshot({
    required this.isActive,
    this.productId,
    this.expirationDate,
    this.periodType = 'unknown',
    this.willRenew = false,
    this.unsubscribeDetectedAt,
    this.billingIssueDetectedAt,
  });

  @override
  List<Object?> get props => [
    isActive,
    productId,
    expirationDate,
    periodType,
    willRenew,
    unsubscribeDetectedAt,
    billingIssueDetectedAt,
  ];
}

/// Maps a store [EntitlementSnapshot] to app subscription state.
///
/// Rules (mirroring RevenueCat semantics, where `isActive` is the single
/// source of truth for access):
/// - No snapshot -> free.
/// - Inactive snapshot -> expired (never grants access), even if a
///   billing issue is present (account hold).
/// - Active + billing issue -> grace period (access continues).
/// - Active + trial period -> trial.
/// - Active + unsubscribe detected or not renewing -> cancelled but
///   valid until expiry.
/// - Otherwise -> active.
UserSubscription subscriptionFromEntitlement(
  EntitlementSnapshot? snapshot, {
  String? managementUrl,
}) {
  if (snapshot == null) return const UserSubscription.free();

  final tier = tierForProductId(snapshot.productId);
  final expiresAt = snapshot.expirationDate;
  final isTrialPeriod = snapshot.periodType == 'trial';

  if (!snapshot.isActive) {
    return UserSubscription(
      tier: tier,
      isActive: false,
      expiresAt: expiresAt,
      isTrial: false,
      status: SubscriptionStatus.expired,
      willRenew: false,
      productId: snapshot.productId,
      managementUrl: managementUrl,
    );
  }

  final SubscriptionStatus status;
  if (snapshot.billingIssueDetectedAt != null) {
    status = SubscriptionStatus.gracePeriod;
  } else if (isTrialPeriod) {
    status = SubscriptionStatus.trial;
  } else if (snapshot.unsubscribeDetectedAt != null || !snapshot.willRenew) {
    status = SubscriptionStatus.cancelledButValid;
  } else {
    status = SubscriptionStatus.active;
  }

  return UserSubscription(
    tier: tier == SubscriptionTier.free ? SubscriptionTier.proMonthly : tier,
    isActive: true,
    expiresAt: expiresAt,
    isTrial: status == SubscriptionStatus.trial,
    status: status,
    willRenew: snapshot.willRenew,
    productId: snapshot.productId,
    managementUrl: managementUrl,
  );
}

/// Resolves the app tier for a store product identifier. Unknown Pro
/// products (e.g. a future lifetime plan) map to [SubscriptionTier.free]
/// here; entitlement access itself never depends on this mapping.
SubscriptionTier tierForProductId(String? productId) {
  switch (productId) {
    case 'sanad_pro_monthly':
      return SubscriptionTier.proMonthly;
    case 'sanad_pro_yearly':
      return SubscriptionTier.proYearly;
    default:
      return SubscriptionTier.free;
  }
}

/// Outcome of a purchase or restore attempt, with a user-safe message.
/// [cancelled] distinguishes "user backed out of the store sheet" from
/// a real failure so the UI stays quiet for cancellations.
class PurchaseOutcome extends Equatable {
  final bool success;
  final bool cancelled;
  final String? errorMessage;
  final UserSubscription? subscription;

  const PurchaseOutcome._({
    required this.success,
    this.cancelled = false,
    this.errorMessage,
    this.subscription,
  });

  const PurchaseOutcome.success(UserSubscription subscription)
    : this._(success: true, subscription: subscription);

  const PurchaseOutcome.cancelled() : this._(success: false, cancelled: true);

  const PurchaseOutcome.failure(String message)
    : this._(success: false, errorMessage: message);

  @override
  List<Object?> get props => [success, cancelled, errorMessage, subscription];
}
