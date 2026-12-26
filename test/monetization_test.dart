import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:sanad_lingo/core/constants/app_constants.dart';
import 'package:sanad_lingo/models/enums.dart';
import 'package:sanad_lingo/models/question_model.dart';
import 'package:sanad_lingo/models/subscription_model.dart';
import 'package:sanad_lingo/services/entitlement_gate.dart';
import 'package:sanad_lingo/services/subscription_service.dart';

QuestionModel _question(int index) {
  return QuestionModel(
    id: 'q$index',
    type: QuestionType.multipleChoice,
    questionText: 'Question $index?',
    options: const ['a', 'b'],
    correctAnswer: 'a',
    explanation: 'Because.',
    difficulty: 1 + (index % 3),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('entitlement state mapping', () {
    final future = DateTime.now().add(const Duration(days: 10));
    final past = DateTime.now().subtract(const Duration(days: 1));

    test('no entitlement is free and grants nothing', () {
      final sub = subscriptionFromEntitlement(null);
      expect(sub.status, SubscriptionStatus.free);
      expect(sub.isPro, isFalse);
    });

    test('active renewing yearly entitlement is Pro', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: true,
          productId: 'sanad_pro_yearly',
          expirationDate: future,
          periodType: 'normal',
          willRenew: true,
        ),
      );
      expect(sub.status, SubscriptionStatus.active);
      expect(sub.tier, SubscriptionTier.proYearly);
      expect(sub.isPro, isTrue);
      expect(sub.isTrial, isFalse);
    });

    test('trial period maps to trial and grants Pro', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: true,
          productId: 'sanad_pro_yearly',
          expirationDate: future,
          periodType: 'trial',
          willRenew: true,
        ),
      );
      expect(sub.status, SubscriptionStatus.trial);
      expect(sub.isTrial, isTrue);
      expect(sub.isPro, isTrue);
    });

    test('cancelled but not yet expired still grants Pro', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: true,
          productId: 'sanad_pro_monthly',
          expirationDate: future,
          periodType: 'normal',
          willRenew: false,
          unsubscribeDetectedAt: past,
        ),
      );
      expect(sub.status, SubscriptionStatus.cancelledButValid);
      expect(sub.isPro, isTrue);
      expect(sub.needsAttention, isTrue);
    });

    test('billing issue while active is grace period with access', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: true,
          productId: 'sanad_pro_monthly',
          expirationDate: future,
          periodType: 'normal',
          willRenew: true,
          billingIssueDetectedAt: past,
        ),
      );
      expect(sub.status, SubscriptionStatus.gracePeriod);
      expect(sub.isPro, isTrue);
      expect(sub.needsAttention, isTrue);
    });

    test('inactive entitlement is expired and grants nothing', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: false,
          productId: 'sanad_pro_monthly',
          expirationDate: past,
          periodType: 'normal',
          willRenew: false,
          billingIssueDetectedAt: past,
        ),
      );
      expect(sub.status, SubscriptionStatus.expired);
      expect(sub.isPro, isFalse);
    });

    test('active flag with past expiry does not grant Pro', () {
      final sub = subscriptionFromEntitlement(
        EntitlementSnapshot(
          isActive: true,
          productId: 'sanad_pro_monthly',
          expirationDate: past,
          periodType: 'normal',
          willRenew: true,
        ),
      );
      expect(sub.isPro, isFalse);
    });
  });

  group('pricing', () {
    test('fallback plans are 6.99 monthly and 39.99 yearly', () {
      const plans = SubscriptionService.fallbackPlans;
      final monthly = plans.firstWhere(
        (p) => p.tier == SubscriptionTier.proMonthly,
      );
      final yearly = plans.firstWhere(
        (p) => p.tier == SubscriptionTier.proYearly,
      );
      expect(monthly.id, 'sanad_pro_monthly');
      expect(monthly.priceUsd, 6.99);
      expect(monthly.formattedPrice, '\$6.99/mo');
      expect(yearly.id, 'sanad_pro_yearly');
      expect(yearly.priceUsd, 39.99);
      expect(yearly.formattedPrice, '\$39.99/yr');
      expect(yearly.hasSavings, isTrue);
      // No trial is promised before the store confirms one.
      expect(monthly.hasFreeTrial, isFalse);
      expect(yearly.hasFreeTrial, isFalse);
    });

    test('store-localized price overrides fallback display', () {
      final plan = SubscriptionService.fallbackPlans
          .firstWhere((p) => p.tier == SubscriptionTier.proYearly)
          .copyWith(
            storePriceString: 'EGP 899.00',
            currencyCode: 'EGP',
            hasFreeTrial: true,
            trialLengthLabel: '7 days',
          );
      expect(plan.formattedPrice, 'EGP 899.00/yr');
      expect(plan.hasStorePrice, isTrue);
      expect(plan.hasFreeTrial, isTrue);
    });

    test('trial length labels', () {
      expect(SubscriptionService.trialLengthLabel(7, 'day'), '7 days');
      expect(SubscriptionService.trialLengthLabel(1, 'week'), '1 week');
      expect(SubscriptionService.trialLengthLabel(2, 'week'), '2 weeks');
    });

    test('pro features only claim implemented benefits', () {
      final features = SubscriptionService.proFeatures.join(' ').toLowerCase();
      expect(features, isNot(contains('offline')));
      expect(features, isNot(contains('certificate')));
      expect(features, isNot(contains('ad-free')));
      expect(features, contains('unlimited hearts'));
    });
  });

  group('entitlement gates (monetization enabled)', () {
    test('free gets early units and first lesson of later units', () {
      expect(
        EntitlementGate.canAccessLesson(
          isPro: false,
          unitIndex: 0,
          lessonIndexInUnit: 2,
          monetizationEnabled: true,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.canAccessLesson(
          isPro: false,
          unitIndex: 1,
          lessonIndexInUnit: 1,
          monetizationEnabled: true,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.canAccessLesson(
          isPro: false,
          unitIndex: 2,
          lessonIndexInUnit: 0,
          monetizationEnabled: true,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.canAccessLesson(
          isPro: false,
          unitIndex: 2,
          lessonIndexInUnit: 1,
          monetizationEnabled: true,
        ),
        isFalse,
      );
      expect(
        EntitlementGate.canAccessLesson(
          isPro: true,
          unitIndex: 5,
          lessonIndexInUnit: 2,
          monetizationEnabled: true,
        ),
        isTrue,
      );
    });

    test('free question pool is a subset, pro pool is complete', () {
      final pool = [for (var i = 0; i < 80; i++) _question(i)];
      final freePool = EntitlementGate.accessibleQuestions(
        pool,
        isPro: false,
        monetizationEnabled: true,
      );
      final proPool = EntitlementGate.accessibleQuestions(
        pool,
        isPro: true,
        monetizationEnabled: true,
      );
      expect(proPool, hasLength(80));
      expect(freePool.length, lessThan(80));
      expect(
        freePool.length,
        greaterThanOrEqualTo(AppConstants.masterySessionSize),
      );
      expect(freePool.map((q) => q.id).toSet(), hasLength(freePool.length));
    });

    test('daily session cap applies to free only', () {
      const cap = AppConstants.freeDailyMasterySessions;
      expect(
        EntitlementGate.canStartMasterySession(
          isPro: false,
          sessionsUsedToday: cap - 1,
          monetizationEnabled: true,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.canStartMasterySession(
          isPro: false,
          sessionsUsedToday: cap,
          monetizationEnabled: true,
        ),
        isFalse,
      );
      expect(
        EntitlementGate.canStartMasterySession(
          isPro: true,
          sessionsUsedToday: cap + 100,
          monetizationEnabled: true,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.remainingFreeSessions(
          isPro: false,
          sessionsUsedToday: cap + 5,
          monetizationEnabled: true,
        ),
        0,
      );
      expect(
        EntitlementGate.remainingFreeSessions(
          isPro: true,
          sessionsUsedToday: 0,
          monetizationEnabled: true,
        ),
        isNull,
      );
    });

    test('session tracker counts per day and resets next day', () async {
      SharedPreferences.setMockInitialValues({});
      final tracker = MasterySessionTracker();
      final day1 = DateTime(2026, 12, 26, 10);
      final day2 = DateTime(2026, 12, 27, 10);
      expect(await tracker.sessionsUsedToday(now: day1), 0);
      await tracker.recordSessionStarted(now: day1);
      await tracker.recordSessionStarted(now: day1);
      expect(await tracker.sessionsUsedToday(now: day1), 2);
      expect(await tracker.sessionsUsedToday(now: day2), 0);
    });
  });

  group('unavailable billing (monetized, no API keys)', () {
    late SubscriptionService service;

    setUp(() async {
      SharedPreferences.setMockInitialValues({});
      service = SubscriptionService.forTesting(
        androidApiKey: '',
        iosApiKey: '',
        platformOverride: TargetPlatform.android,
        monetizationEnabled: true,
      );
      await service.init();
    });

    test('reports unavailable and stays free', () {
      expect(service.isBillingAvailable, isFalse);
      expect(
        service.billingAvailabilityNotifier.value,
        BillingAvailability.unavailable,
      );
      expect(service.isPro, isFalse);
      expect(service.hasUnlimitedHearts, isFalse);
    });

    test('purchase fails and never grants Pro', () async {
      final outcome = await service.purchasePlan(SubscriptionTier.proYearly);
      expect(outcome.success, isFalse);
      expect(outcome.cancelled, isFalse);
      expect(outcome.errorMessage, isNotNull);
      expect(service.isPro, isFalse);
    });

    test('restore fails cleanly', () async {
      final outcome = await service.restorePurchases();
      expect(outcome.success, isFalse);
      expect(service.isPro, isFalse);
    });

    test('gem packs grant nothing without server verification', () async {
      final outcome = await service.purchaseGemPack(
        packId: 'gems_500',
        gemAmount: 500,
      );
      expect(outcome.success, isFalse);
      expect(outcome.gemsGranted, 0);
      expect(outcome.errorMessage, isNotNull);
    });

    test('fallback plans still display for the paywall', () {
      expect(service.availablePlans, hasLength(2));
      expect(service.availablePlans.first.hasStorePrice, isFalse);
    });
  });

  group('free v1 (monetization disabled, the default)', () {
    test('flag defaults to false', () {
      expect(AppConstants.monetizationEnabled, isFalse);
    });

    test('every gate is open for a non-Pro user', () {
      expect(
        EntitlementGate.canAccessLesson(
          isPro: false,
          unitIndex: 5,
          lessonIndexInUnit: 2,
        ),
        isTrue,
      );
      final pool = [for (var i = 0; i < 80; i++) _question(i)];
      expect(
        EntitlementGate.accessibleQuestions(pool, isPro: false),
        hasLength(80),
      );
      expect(
        EntitlementGate.canStartMasterySession(
          isPro: false,
          sessionsUsedToday: 1000,
        ),
        isTrue,
      );
      expect(
        EntitlementGate.remainingFreeSessions(
          isPro: false,
          sessionsUsedToday: 1000,
        ),
        isNull,
      );
      expect(EntitlementGate.hasUnlimitedHearts(isPro: false), isTrue);
      expect(EntitlementGate.canAccessReview(isPro: false), isTrue);
    });

    test('RevenueCat stays dormant and nothing can be purchased', () async {
      SharedPreferences.setMockInitialValues({});
      final service = SubscriptionService.forTesting(
        androidApiKey: 'goog_test_key',
        iosApiKey: 'appl_test_key',
        platformOverride: TargetPlatform.android,
      );
      expect(service.monetizationEnabled, isFalse);
      await service.init(appUserId: 'user1');
      expect(service.isBillingAvailable, isFalse);
      expect(service.isPro, isFalse);
      expect(service.hasUnlimitedHearts, isTrue);
      expect(service.heartRefillCost(350), 0);
      expect(
        await service.canRefillHearts(currentGems: 0, standardGemCost: 350),
        isTrue,
      );
      final purchase = await service.purchasePlan(SubscriptionTier.proYearly);
      expect(purchase.success, isFalse);
      expect(purchase.errorMessage, contains('fully free'));
      final restore = await service.restorePurchases();
      expect(restore.success, isFalse);
      expect(restore.errorMessage, contains('fully free'));
      expect(service.isPro, isFalse);
    });
  });
}
