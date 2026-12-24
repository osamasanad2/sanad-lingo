import 'package:equatable/equatable.dart';

/// Represents the available subscription tiers in SanadLingo.
enum SubscriptionTier {
  free,
  proMonthly,
  proYearly,
}

/// Immutable representation of a purchasable subscription plan.
class SubscriptionPlan extends Equatable {
  final String id;
  final SubscriptionTier tier;
  final double priceUsd;
  final String billingPeriod;
  final int savingsPercent;
  final List<String> features;

  const SubscriptionPlan({
    required this.id,
    required this.tier,
    required this.priceUsd,
    required this.billingPeriod,
    this.savingsPercent = 0,
    required this.features,
  });

  String get formattedPrice => '\$${priceUsd.toStringAsFixed(2)}/$billingPeriod';

  bool get hasSavings => savingsPercent > 0;

  @override
  List<Object?> get props => [
        id,
        tier,
        priceUsd,
        billingPeriod,
        savingsPercent,
        features,
      ];
}

/// Immutable representation of the current user's subscription state.
class UserSubscription extends Equatable {
  final SubscriptionTier tier;
  final bool isActive;
  final DateTime? expiresAt;
  final bool isTrial;

  const UserSubscription({
    required this.tier,
    required this.isActive,
    this.expiresAt,
    this.isTrial = false,
  });

  /// Default free-tier subscription state.
  const UserSubscription.free()
      : tier = SubscriptionTier.free,
        isActive = false,
        expiresAt = null,
        isTrial = false;

  /// Returns true when the user has an active Pro subscription that has not expired.
  bool get isPro {
    if (!isActive || tier == SubscriptionTier.free) return false;
    if (expiresAt != null && expiresAt!.isBefore(DateTime.now())) {
      return false;
    }
    return true;
  }

  UserSubscription copyWith({
    SubscriptionTier? tier,
    bool? isActive,
    DateTime? expiresAt,
    bool clearExpiresAt = false,
    bool? isTrial,
  }) {
    return UserSubscription(
      tier: tier ?? this.tier,
      isActive: isActive ?? this.isActive,
      expiresAt: clearExpiresAt ? null : (expiresAt ?? this.expiresAt),
      isTrial: isTrial ?? this.isTrial,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'tier': tier.name,
      'isActive': isActive,
      'expiresAt': expiresAt?.toIso8601String(),
      'isTrial': isTrial,
    };
  }

  factory UserSubscription.fromJson(Map<String, dynamic> json) {
    final tierName = json['tier'] as String? ?? SubscriptionTier.free.name;
    final tier = SubscriptionTier.values.firstWhere(
      (t) => t.name == tierName,
      orElse: () => SubscriptionTier.free,
    );
    final expiresAtStr = json['expiresAt'] as String?;
    return UserSubscription(
      tier: tier,
      isActive: json['isActive'] as bool? ?? false,
      expiresAt: expiresAtStr != null ? DateTime.tryParse(expiresAtStr) : null,
      isTrial: json['isTrial'] as bool? ?? false,
    );
  }

  @override
  List<Object?> get props => [tier, isActive, expiresAt, isTrial];
}
