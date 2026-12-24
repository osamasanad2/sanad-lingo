import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../models/subscription_model.dart';
import '../../../services/subscription_service.dart';

class PaywallScreen extends StatefulWidget {
  const PaywallScreen({super.key});

  @override
  State<PaywallScreen> createState() => _PaywallScreenState();
}

class _PaywallScreenState extends State<PaywallScreen> {
  final SubscriptionService _subscriptionService = SubscriptionService();
  SubscriptionTier _selectedTier = SubscriptionTier.proYearly;
  bool _isLoading = false;

  static const List<_ProBenefit> _benefits = [
    _ProBenefit(
      icon: Icons.favorite_rounded,
      color: AppColors.heart,
      title: 'Unlimited Hearts',
      subtitle: 'Make mistakes without ever running out of lives',
    ),
    _ProBenefit(
      icon: Icons.block_rounded,
      color: AppColors.secondary,
      title: 'Ad-Free Learning',
      subtitle: 'Stay focused with zero interruptions between lessons',
    ),
    _ProBenefit(
      icon: Icons.code_rounded,
      color: AppColors.kotlin,
      title: 'Intermediate & Advanced Tracks',
      subtitle: 'Unlock deep-dive modules, algorithms, and real projects',
    ),
    _ProBenefit(
      icon: Icons.verified_rounded,
      color: AppColors.accent,
      title: 'Verified Certificates',
      subtitle: 'Earn shareable certificates for completed courses',
    ),
    _ProBenefit(
      icon: Icons.cloud_download_rounded,
      color: AppColors.primary,
      title: 'Offline Mode',
      subtitle: 'Download lessons and practice coding anywhere',
    ),
  ];

  @override
  void initState() {
    super.initState();
    _subscriptionService.init();
  }

  Future<void> _handlePurchase() async {
    if (_isLoading) return;
    setState(() => _isLoading = true);

    try {
      final success = await _subscriptionService.purchasePlan(_selectedTier);
      if (!mounted) return;
      if (success) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Welcome to SanadLingo Pro! Your 7-day free trial is active.',
              style: GoogleFonts.poppins(fontWeight: FontWeight.w500),
            ),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
            ),
          ),
        );
        Navigator.of(context).pop(true);
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  Future<void> _handleRestore() async {
    if (_isLoading) return;
    setState(() => _isLoading = true);

    try {
      final restored = await _subscriptionService.restorePurchases();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            restored
                ? 'Your SanadLingo Pro subscription has been restored!'
                : 'No previous active purchases were found.',
            style: GoogleFonts.poppins(),
          ),
          backgroundColor: restored ? AppColors.success : AppColors.info,
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
      );
      if (restored) {
        Navigator.of(context).pop(true);
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  Future<void> _handleCancelDemo() async {
    if (_isLoading) return;
    setState(() => _isLoading = true);
    try {
      await _subscriptionService.cancelForDemo();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            'Demo Pro subscription cancelled.',
            style: GoogleFonts.poppins(),
          ),
          backgroundColor: AppColors.warning,
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
      );
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final plans = _subscriptionService.availablePlans;

    return ValueListenableBuilder<UserSubscription>(
      valueListenable: _subscriptionService.subscriptionNotifier,
      builder: (context, subscription, _) {
        final isPro = subscription.isPro;

        return Scaffold(
          backgroundColor: AppColors.backgroundDark,
          body: SafeArea(
            child: Column(
              children: [
                // Top bar with close button
                Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 16,
                    vertical: 8,
                  ),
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

                // Scrollable content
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
                        _buildBenefitsCard(),
                        const SizedBox(height: 24),
                        if (!isPro) ...[
                          Text(
                            'Choose Your Plan',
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

                // Sticky bottom CTA & legal section
                Container(
                  padding: const EdgeInsets.fromLTRB(20, 14, 20, 16),
                  decoration: const BoxDecoration(
                    color: AppColors.surfaceDark,
                    border: Border(
                      top: BorderSide(color: AppColors.dividerDark),
                    ),
                  ),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (!isPro)
                        SizedBox(
                          height: 54,
                          child: ElevatedButton(
                            onPressed: _isLoading ? null : _handlePurchase,
                            style: ElevatedButton.styleFrom(
                              backgroundColor: AppColors.primary,
                              disabledBackgroundColor:
                                  AppColors.primary.withOpacity(0.5),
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
                                    _selectedTier == SubscriptionTier.proYearly
                                        ? 'Start 7-Day Free Trial'
                                        : 'Upgrade to Pro',
                                    style: GoogleFonts.poppins(
                                      fontSize: 16,
                                      fontWeight: FontWeight.bold,
                                      color: Colors.white,
                                    ),
                                  ),
                          ),
                        )
                      else
                        SizedBox(
                          height: 48,
                          child: OutlinedButton(
                            onPressed: _isLoading ? null : _handleCancelDemo,
                            style: OutlinedButton.styleFrom(
                              side: const BorderSide(color: AppColors.error),
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(14),
                              ),
                            ),
                            child: Text(
                              'Cancel Subscription (Demo)',
                              style: GoogleFonts.poppins(
                                fontSize: 14,
                                fontWeight: FontWeight.w600,
                                color: AppColors.errorLight,
                              ),
                            ),
                          ),
                        ),
                      const SizedBox(height: 8),
                      TextButton(
                        onPressed: _isLoading ? null : _handleRestore,
                        child: Text(
                          'Restore Purchases',
                          style: GoogleFonts.poppins(
                            fontSize: 13,
                            fontWeight: FontWeight.w600,
                            color: AppColors.secondaryLight,
                          ),
                        ),
                      ),
                      Text(
                        'Cancel anytime. Subscription renews automatically unless cancelled at least 24 hours before the end of the current period. By continuing, you agree to our Terms of Service & Privacy Policy.',
                        textAlign: TextAlign.center,
                        style: GoogleFonts.poppins(
                          fontSize: 10,
                          color: AppColors.textSecondaryDark,
                          height: 1.4,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildHeroHeader(bool isPro) {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            Color(0xFF1CB0F6),
            Color(0xFF7F52FF),
          ],
        ),
        borderRadius: BorderRadius.circular(24),
        boxShadow: [
          BoxShadow(
            color: AppColors.kotlin.withOpacity(0.35),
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
              color: Colors.white.withOpacity(0.2),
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
            'SanadLingo Pro',
            textAlign: TextAlign.center,
            style: GoogleFonts.poppins(
              fontSize: 26,
              fontWeight: FontWeight.w800,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            isPro
                ? 'You have full access to every Pro feature!'
                : 'Supercharge your coding journey and master languages 2x faster.',
            textAlign: TextAlign.center,
            style: GoogleFonts.poppins(
              fontSize: 13,
              color: Colors.white.withOpacity(0.9),
              height: 1.4,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildActiveProCard(UserSubscription subscription) {
    final planName = subscription.tier == SubscriptionTier.proYearly
        ? 'Yearly Pro Plan'
        : 'Monthly Pro Plan';
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.primary.withOpacity(0.15),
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
                  '$planName Active',
                  style: GoogleFonts.poppins(
                    fontSize: 15,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                Text(
                  subscription.isTrial
                      ? '7-day free trial in progress'
                      : 'Active subscription',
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
          Text(
            'Everything Included in Pro',
            style: GoogleFonts.poppins(
              fontSize: 15,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 14),
          ..._benefits.map((benefit) {
            return Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: benefit.color.withOpacity(0.15),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(
                      benefit.icon,
                      color: benefit.color,
                      size: 20,
                    ),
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
    final monthlyEquivalent =
        isYearly ? '\$${(plan.priceUsd / 12).toStringAsFixed(2)}/mo' : null;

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
                  ? AppColors.secondary.withOpacity(0.14)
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
                      isYearly ? 'Yearly' : 'Monthly',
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
                  monthlyEquivalent != null
                      ? '$monthlyEquivalent billed yearly'
                      : 'Billed monthly',
                  style: GoogleFonts.poppins(
                    fontSize: 11,
                    color: AppColors.textSecondaryDark,
                  ),
                ),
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
                  'SAVE ${plan.savingsPercent}%',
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
