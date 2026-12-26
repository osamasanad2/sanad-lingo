import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../config/legal_config.dart';
import '../../../config/theme/app_colors.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/subscription_model.dart';
import '../../../services/analytics_service.dart';
import '../../../services/subscription_service.dart';

/// SanadLingo Pro paywall.
///
/// Prices and trial offers come from the store via RevenueCat; fallback
/// USD prices show only until offerings load. When billing is
/// unavailable in this build (no RevenueCat API key), the paywall says
/// so plainly and purchase is disabled — Pro is never granted locally.
/// Only implemented benefits are advertised.
class PaywallScreen extends StatefulWidget {
  /// Where the user came from, for funnel analytics
  /// (e.g. `shop`, `profile`, `gate_daily_session_cap`).
  final String source;

  const PaywallScreen({super.key, this.source = 'paywall'});

  @override
  State<PaywallScreen> createState() => _PaywallScreenState();
}

class _PaywallScreenState extends State<PaywallScreen> {
  final SubscriptionService _subscriptionService = SubscriptionService();
  final AnalyticsService _analytics = AnalyticsService();
  SubscriptionTier _selectedTier = SubscriptionTier.proYearly;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _subscriptionService.init().then((_) {
      _subscriptionService.loadOfferings();
    });
    _analytics.logPaywallViewed(
      source: widget.source,
      currentTier: _subscriptionService.subscriptionNotifier.value.tier.name,
    );
  }

  String _t(String key, {Map<String, String>? params}) =>
      AppLocalizations.of(context).translate(key, params: params);

  Future<void> _handlePurchase() async {
    if (_isLoading) return;
    setState(() => _isLoading = true);
    try {
      final outcome = await _subscriptionService.purchasePlan(
        _selectedTier,
        source: widget.source,
      );
      if (!mounted || outcome.cancelled) return;
      if (outcome.success) {
        _showSnackBar(_t('welcome_to_pro'), AppColors.success);
        Navigator.of(context).pop(true);
      } else {
        _showSnackBar(
          outcome.errorMessage ?? 'Purchase failed. Please try again.',
          AppColors.error,
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _handleRestore() async {
    if (_isLoading) return;
    setState(() => _isLoading = true);
    try {
      final outcome = await _subscriptionService.restorePurchases();
      if (!mounted || outcome.cancelled) return;
      if (outcome.success) {
        _showSnackBar(_t('pro_restored'), AppColors.success);
        Navigator.of(context).pop(true);
      } else {
        _showSnackBar(
          outcome.errorMessage ?? 'No previous active purchases were found.',
          AppColors.info,
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _openUrl(String url) async {
    final uri = Uri.tryParse(url);
    if (uri == null) return;
    final launched = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!launched && mounted) {
      _showSnackBar(url, AppColors.info);
    }
  }

  void _showSnackBar(String message, Color background) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          message,
          style: GoogleFonts.poppins(fontWeight: FontWeight.w500),
        ),
        backgroundColor: background,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<BillingAvailability>(
      valueListenable: _subscriptionService.billingAvailabilityNotifier,
      builder: (context, availability, _) {
        return ValueListenableBuilder<UserSubscription>(
          valueListenable: _subscriptionService.subscriptionNotifier,
          builder: (context, subscription, _) {
            return ValueListenableBuilder<List<SubscriptionPlan>>(
              valueListenable: _subscriptionService.plansNotifier,
              builder: (context, plans, _) {
                return _buildScaffold(
                  availability: availability,
                  subscription: subscription,
                  plans: plans,
                );
              },
            );
          },
        );
      },
    );
  }

  Widget _buildScaffold({
    required BillingAvailability availability,
    required UserSubscription subscription,
    required List<SubscriptionPlan> plans,
  }) {
    final isPro = subscription.isPro;
    final billingAvailable = availability == BillingAvailability.available;
    final selectedPlan = plans.firstWhere(
      (p) => p.tier == _selectedTier,
      orElse: () => plans.first,
    );

    return Scaffold(
      backgroundColor: AppColors.backgroundDark,
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      gradient: const LinearGradient(
                        colors: [AppColors.secondary, AppColors.kotlin],
                      ),
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(
                          Icons.auto_awesome,
                          color: Colors.white,
                          size: 16,
                        ),
                        const SizedBox(width: 6),
                        Text(
                          'PRO',
                          style: GoogleFonts.poppins(
                            fontSize: 12,
                            fontWeight: FontWeight.w800,
                            color: Colors.white,
                            letterSpacing: 1.2,
                          ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    onPressed: () => Navigator.of(context).pop(),
                    icon: const Icon(
                      Icons.close_rounded,
                      color: Colors.white70,
                      size: 28,
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildHeroHeader(isPro),
                    const SizedBox(height: 24),
                    if (isPro) ...[
                      _buildActiveProCard(subscription),
                      const SizedBox(height: 24),
                    ],
                    if (!billingAvailable && !isPro) ...[
                      _buildUnavailableCard(),
                      const SizedBox(height: 24),
                    ],
                    _buildBenefitsCard(),
                    const SizedBox(height: 24),
                    if (!isPro) ...[
                      Text(
                        _t('choose_your_plan'),
                        style: GoogleFonts.poppins(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Row(
                        children: plans.map((plan) {
                          final isSelected = _selectedTier == plan.tier;
                          return Expanded(
                            child: Padding(
                              padding: EdgeInsets.only(
                                right: plan == plans.first ? 6 : 0,
                                left: plan == plans.last ? 6 : 0,
                              ),
                              child: _buildPlanCard(plan, isSelected),
                            ),
                          );
                        }).toList(),
                      ),
                      const SizedBox(height: 20),
                    ],
                  ],
                ),
              ),
            ),
            Container(
              padding: const EdgeInsets.fromLTRB(20, 14, 20, 16),
              decoration: const BoxDecoration(
                color: AppColors.surfaceDark,
                border: Border(top: BorderSide(color: AppColors.dividerDark)),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (!isPro)
                    SizedBox(
                      height: 54,
                      child: ElevatedButton(
                        onPressed: (_isLoading || !billingAvailable)
                            ? null
                            : _handlePurchase,
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.primary,
                          disabledBackgroundColor: AppColors.primary.withValues(
                            alpha: 0.5,
                          ),
                          elevation: 0,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(16),
                          ),
                        ),
                        child: _isLoading
                            ? const SizedBox(
                                height: 22,
                                width: 22,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2.5,
                                  color: Colors.white,
                                ),
                              )
                            : Text(
                                // Promise a trial only when the store
                                // product actually carries one.
                                selectedPlan.hasFreeTrial
                                    ? _t(
                                        'start_trial',
                                        params: {
                                          'length':
                                              selectedPlan.trialLengthLabel ??
                                              '',
                                        },
                                      )
                                    : _t('upgrade_to_pro'),
                                style: GoogleFonts.poppins(
                                  fontSize: 16,
                                  fontWeight: FontWeight.bold,
                                  color: Colors.white,
                                ),
                              ),
                      ),
                    )
                  else if (subscription.managementUrl != null)
                    SizedBox(
                      height: 48,
                      child: OutlinedButton(
                        onPressed: _isLoading
                            ? null
                            : () => _openUrl(subscription.managementUrl!),
                        style: OutlinedButton.styleFrom(
                          side: const BorderSide(color: AppColors.secondary),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                        ),
                        child: Text(
                          _t('manage_subscription'),
                          style: GoogleFonts.poppins(
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            color: AppColors.secondaryLight,
                          ),
                        ),
                      ),
                    ),
                  const SizedBox(height: 8),
                  TextButton(
                    onPressed: (_isLoading || !billingAvailable)
                        ? null
                        : _handleRestore,
                    child: Text(
                      _t('restore_purchases'),
                      style: GoogleFonts.poppins(
                        fontSize: 13,
                        fontWeight: FontWeight.w600,
                        color: AppColors.secondaryLight,
                      ),
                    ),
                  ),
                  Text(
                    _t('subscription_legal'),
                    textAlign: TextAlign.center,
                    style: GoogleFonts.poppins(
                      fontSize: 10,
                      color: AppColors.textSecondaryDark,
                      height: 1.4,
                    ),
                  ),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      TextButton(
                        onPressed: () => _openUrl(LegalConfig.termsUrl),
                        child: Text(
                          _t('terms_of_service'),
                          style: GoogleFonts.poppins(fontSize: 11),
                        ),
                      ),
                      TextButton(
                        onPressed: () => _openUrl(LegalConfig.privacyPolicyUrl),
                        child: Text(
                          _t('privacy_policy'),
                          style: GoogleFonts.poppins(fontSize: 11),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildHeroHeader(bool isPro) {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFF1CB0F6), Color(0xFF7F52FF)],
        ),
        borderRadius: BorderRadius.circular(24),
        boxShadow: [
          BoxShadow(
            color: AppColors.kotlin.withValues(alpha: 0.35),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Column(
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.2),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.workspace_premium_rounded,
              size: 48,
              color: AppColors.accent,
            ),
          ),
          const SizedBox(height: 14),
          Text(
            _t('pro_title'),
            textAlign: TextAlign.center,
            style: GoogleFonts.poppins(
              fontSize: 26,
              fontWeight: FontWeight.w800,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            _t('pro_subtitle'),
            textAlign: TextAlign.center,
            style: GoogleFonts.poppins(
              fontSize: 13,
              color: Colors.white.withValues(alpha: 0.9),
              height: 1.4,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildActiveProCard(UserSubscription subscription) {
    final expiresAt = subscription.expiresAt;
    final dateLabel = expiresAt == null
        ? null
        : '${expiresAt.year}-${expiresAt.month.toString().padLeft(2, '0')}-'
              '${expiresAt.day.toString().padLeft(2, '0')}';
    final String subtitle;
    if (subscription.status == SubscriptionStatus.gracePeriod) {
      subtitle = _t('pro_grace_period');
    } else if (subscription.isTrial) {
      subtitle = _t('pro_trial_active');
    } else if (dateLabel != null && subscription.willRenew) {
      subtitle = _t('pro_renews_on', params: {'date': dateLabel});
    } else if (dateLabel != null) {
      subtitle = _t('pro_ends_on', params: {'date': dateLabel});
    } else {
      subtitle = _t('pro_active');
    }

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.primary.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.primary),
      ),
      child: Row(
        children: [
          const Icon(
            Icons.check_circle_rounded,
            color: AppColors.primary,
            size: 28,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  _t('pro_active'),
                  style: GoogleFonts.poppins(
                    fontSize: 15,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                Text(
                  subtitle,
                  style: GoogleFonts.poppins(
                    fontSize: 12,
                    color: AppColors.textSecondaryDark,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildUnavailableCard() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.warning.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.warning),
      ),
      child: Row(
        children: [
          const Icon(
            Icons.info_outline_rounded,
            color: AppColors.warning,
            size: 28,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  _t('billing_unavailable_title'),
                  style: GoogleFonts.poppins(
                    fontSize: 15,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                Text(
                  _t('billing_unavailable_body'),
                  style: GoogleFonts.poppins(
                    fontSize: 12,
                    color: AppColors.textSecondaryDark,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBenefitsCard() {
    final benefits = <_ProBenefit>[
      _ProBenefit(
        icon: Icons.favorite_rounded,
        color: AppColors.heart,
        title: _t('pro_benefit_hearts'),
        subtitle: _t('pro_benefit_hearts_sub'),
      ),
      _ProBenefit(
        icon: Icons.quiz_rounded,
        color: AppColors.secondary,
        title: _t('pro_benefit_bank'),
        subtitle: _t('pro_benefit_bank_sub'),
      ),
      _ProBenefit(
        icon: Icons.all_inclusive_rounded,
        color: AppColors.accent,
        title: _t('pro_benefit_sessions'),
        subtitle: _t('pro_benefit_sessions_sub'),
      ),
      _ProBenefit(
        icon: Icons.code_rounded,
        color: AppColors.kotlin,
        title: _t('pro_benefit_units'),
        subtitle: _t('pro_benefit_units_sub'),
      ),
    ];

    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: AppColors.cardDark,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.borderDark),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ...benefits.map((benefit) {
            return Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: benefit.color.withValues(alpha: 0.15),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(benefit.icon, color: benefit.color, size: 20),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          benefit.title,
                          style: GoogleFonts.poppins(
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            color: Colors.white,
                          ),
                        ),
                        Text(
                          benefit.subtitle,
                          style: GoogleFonts.poppins(
                            fontSize: 12,
                            color: AppColors.textSecondaryDark,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _buildPlanCard(SubscriptionPlan plan, bool isSelected) {
    final isYearly = plan.tier == SubscriptionTier.proYearly;
    final String subLabel;
    if (isYearly && plan.storePricePerMonthString != null) {
      subLabel = '${plan.storePricePerMonthString}/mo ${_t('billed_yearly')}';
    } else if (isYearly) {
      subLabel =
          '\$${(plan.priceUsd / 12).toStringAsFixed(2)}/mo ${_t('billed_yearly')}';
    } else {
      subLabel = _t('billed_monthly');
    }

    return GestureDetector(
      onTap: () => setState(() => _selectedTier = plan.tier),
      child: Stack(
        clipBehavior: Clip.none,
        children: [
          AnimatedContainer(
            duration: const Duration(milliseconds: 200),
            padding: const EdgeInsets.fromLTRB(14, 22, 14, 16),
            decoration: BoxDecoration(
              color: isSelected
                  ? AppColors.secondary.withValues(alpha: 0.14)
                  : AppColors.cardDark,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: isSelected ? AppColors.secondary : AppColors.borderDark,
                width: isSelected ? 2.2 : 1,
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      isYearly ? _t('yearly') : _t('monthly'),
                      style: GoogleFonts.poppins(
                        fontSize: 15,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                    ),
                    Icon(
                      isSelected
                          ? Icons.check_circle_rounded
                          : Icons.radio_button_unchecked_rounded,
                      color: isSelected
                          ? AppColors.secondary
                          : AppColors.textSecondaryDark,
                      size: 20,
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Text(
                  plan.formattedPrice,
                  style: GoogleFonts.poppins(
                    fontSize: 20,
                    fontWeight: FontWeight.w800,
                    color: Colors.white,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subLabel,
                  style: GoogleFonts.poppins(
                    fontSize: 11,
                    color: AppColors.textSecondaryDark,
                  ),
                ),
                if (plan.hasFreeTrial) ...[
                  const SizedBox(height: 6),
                  Text(
                    _t(
                      'start_trial',
                      params: {'length': plan.trialLengthLabel ?? ''},
                    ),
                    style: GoogleFonts.poppins(
                      fontSize: 11,
                      fontWeight: FontWeight.w700,
                      color: AppColors.primary,
                    ),
                  ),
                ],
              ],
            ),
          ),
          if (plan.hasSavings)
            Positioned(
              top: -11,
              left: 12,
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 3,
                ),
                decoration: BoxDecoration(
                  color: AppColors.accent,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  _t(
                    'save_percent',
                    params: {'percent': '${plan.savingsPercent}'},
                  ),
                  style: GoogleFonts.poppins(
                    fontSize: 10,
                    fontWeight: FontWeight.w800,
                    color: AppColors.backgroundDark,
                    letterSpacing: 0.5,
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _ProBenefit {
  final IconData icon;
  final Color color;
  final String title;
  final String subtitle;

  const _ProBenefit({
    required this.icon,
    required this.color,
    required this.title,
    required this.subtitle,
  });
}
