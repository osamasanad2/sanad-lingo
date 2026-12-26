import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../models/subscription_model.dart';
import '../../../models/user_model.dart';
import '../../../services/auth_service.dart';
import '../../../services/subscription_service.dart';
import '../../auth/bloc/auth_bloc.dart';
import '../widgets/shop_item_widget.dart';
import 'paywall_screen.dart';

class ShopScreen extends StatefulWidget {
  const ShopScreen({super.key});

  @override
  State<ShopScreen> createState() => _ShopScreenState();
}

class _ShopScreenState extends State<ShopScreen> {
  final SubscriptionService _subscriptionService = SubscriptionService();
  String _selectedCategory = 'Power-ups';
  // Gem packs are hidden entirely in release builds until
  // server-side granting of verified store transactions exists
  // (RevenueCat webhook). Showing purchasable-looking "Coming soon"
  // packs in a store build risks review rejection and user
  // complaints; debug builds keep the category for development.
  // Free v1 sells nothing for real money: no Pro banner, no gem
  // packs, and no heart refills (hearts are unlimited). The shop
  // remains only for power-ups/themes bought with earned gems.
  List<String> get _categories => [
    'Power-ups',
    if (AppConstants.monetizationEnabled) 'Hearts',
    if (AppConstants.monetizationEnabled && !kReleaseMode) 'Gems',
    'Themes',
  ];

  final List<Map<String, dynamic>> _powerUps = [
    {
      'id': 'streakFreeze',
      'name': 'Streak Freeze',
      'description': 'Protect your streak for 1 day',
      'price': 200,
      'icon': Icons.ac_unit,
      'iconColor': AppColors.secondary,
    },
    {
      'id': 'doubleXP',
      'name': 'Double XP',
      'description': 'Earn double XP for 15 minutes',
      'price': 150,
      'icon': Icons.flash_on,
      'iconColor': AppColors.accentDark,
    },
    {
      'id': 'hints',
      'name': 'Hint',
      'description': 'Get a hint for the current question',
      'price': 50,
      'icon': Icons.lightbulb_outline,
      'iconColor': AppColors.warning,
    },
    {
      'id': 'timeFreeze',
      'name': 'Time Freeze',
      'description': 'Pause the timer for 30 seconds',
      'price': 100,
      'icon': Icons.timer,
      'iconColor': AppColors.kotlin,
    },
  ];

  final List<Map<String, dynamic>> _hearts = [
    {
      'id': 'refillHearts',
      'name': 'Refill All Hearts',
      'description': 'Refill all your hearts to full',
      'price': 350,
      'icon': Icons.favorite,
      'iconColor': AppColors.heart,
      'isFreeForPro': true,
    },
  ];

  final List<Map<String, dynamic>> _gemPacks = [
    {
      'id': 'gems_500',
      'name': '500 Gems',
      'description': 'Starter gem pouch for power-ups',
      'price': 1.99,
      'priceLabel': 'Coming soon',
      'gemAmount': 500,
      'icon': Icons.diamond_outlined,
      'iconColor': AppColors.gem,
      'isRealMoney': true,
    },
    {
      'id': 'gems_1200',
      'name': '1,200 Gems',
      'description': 'Popular pack with 20% bonus gems',
      'price': 4.99,
      'priceLabel': 'Coming soon',
      'gemAmount': 1200,
      'icon': Icons.diamond,
      'iconColor': AppColors.secondary,
      'isRealMoney': true,
      'badge': '+20% BONUS',
    },
    {
      'id': 'gems_3000',
      'name': '3,000 Gems',
      'description': 'Best value chest for power learners',
      'price': 9.99,
      'priceLabel': 'Coming soon',
      'gemAmount': 3000,
      'icon': Icons.auto_awesome,
      'iconColor': AppColors.kotlin,
      'isRealMoney': true,
      'badge': 'BEST VALUE',
    },
  ];

  final List<Map<String, dynamic>> _themes = [
    {
      'id': 'theme_dark',
      'name': 'Dark Mode Theme',
      'description': 'Beautiful dark interface',
      'price': 300,
      'icon': Icons.dark_mode,
      'iconColor': AppColors.backgroundDark,
    },
    {
      'id': 'theme_nature',
      'name': 'Nature Theme',
      'description': 'Calming nature backgrounds',
      'price': 250,
      'icon': Icons.nature,
      'iconColor': AppColors.primary,
    },
    {
      'id': 'theme_ocean',
      'name': 'Ocean Theme',
      'description': 'Deep blue ocean vibes',
      'price': 250,
      'icon': Icons.water,
      'iconColor': AppColors.secondary,
    },
  ];

  @override
  void initState() {
    super.initState();
    _subscriptionService.init();
  }

  List<Map<String, dynamic>> get _currentItems {
    switch (_selectedCategory) {
      case 'Power-ups':
        return _powerUps;
      case 'Hearts':
        return _hearts;
      case 'Gems':
        return _gemPacks;
      case 'Themes':
        return _themes;
      default:
        return _powerUps;
    }
  }

  int? _getOwnedCount(String itemId, UserModel? user) {
    if (user == null) return null;
    switch (itemId) {
      case 'streakFreeze':
        return user.inventory.streakFreeze;
      case 'doubleXP':
        return user.inventory.doubleXP;
      case 'hints':
        return user.inventory.hints;
      case 'timeFreeze':
        return user.inventory.timeFreeze;
      default:
        return null;
    }
  }

  void _openPaywall() {
    Navigator.of(context).push(
      MaterialPageRoute<bool>(
        builder: (_) => const PaywallScreen(source: 'shop'),
      ),
    );
  }

  /// Real-money gem packs are disabled until server-side granting of
  /// verified store transactions exists (see SubscriptionService).
  /// This must never grant gems locally.
  Future<void> _buyGemPack(Map<String, dynamic> item, UserModel user) async {
    final outcome = await _subscriptionService.purchaseGemPack(
      packId: item['id'] as String,
      gemAmount: item['gemAmount'] as int,
    );
    if (!mounted) return;
    if (outcome.success) {
      final updatedUser = user.copyWith(gems: user.gems + outcome.gemsGranted);
      context.read<AuthBloc>().add(AuthUpdateUserRequested(user: updatedUser));
    }
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          outcome.success
              ? '+${outcome.gemsGranted} gems added to your balance!'
              : outcome.errorMessage ?? 'Gem packs are not available yet.',
          style: GoogleFonts.poppins(),
        ),
        backgroundColor: outcome.success ? AppColors.success : AppColors.info,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }

  Future<void> _buyItem(Map<String, dynamic> item, UserModel user) async {
    if (item['isRealMoney'] as bool? ?? false) {
      await _buyGemPack(item, user);
      return;
    }

    final bool isHeartRefill = item['id'] == 'refillHearts';
    final int standardPrice = item['price'] as int;
    final int effectivePrice = isHeartRefill
        ? _subscriptionService.heartRefillCost(standardPrice)
        : standardPrice;

    if (effectivePrice == 0 && isHeartRefill) {
      _processPurchase(item, user, effectivePrice: 0);
      return;
    }

    if (user.gems < effectivePrice) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            'Insufficient gems! You need ${effectivePrice - user.gems} more gems.',
            style: GoogleFonts.poppins(),
          ),
          backgroundColor: AppColors.error,
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(10),
          ),
        ),
      );
      return;
    }

    showDialog(
      context: context,
      builder: (dialogContext) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Text(
          'Confirm Purchase',
          style: GoogleFonts.poppins(fontWeight: FontWeight.bold),
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              item['icon'] as IconData,
              size: 48,
              color: (item['iconColor'] as Color?) ?? AppColors.primaryColor,
            ),
            const SizedBox(height: 16),
            Text(
              item['name'] as String,
              style: GoogleFonts.poppins(
                fontSize: 18,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              item['description'] as String,
              textAlign: TextAlign.center,
              style: GoogleFonts.poppins(
                fontSize: 14,
                color: AppColors.textSecondary,
              ),
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Icon(Icons.diamond, color: AppColors.gem, size: 20),
                const SizedBox(width: 4),
                Text(
                  '$effectivePrice gems',
                  style: GoogleFonts.poppins(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                    color: AppColors.primaryColor,
                  ),
                ),
              ],
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: Text(
              'Cancel',
              style: GoogleFonts.poppins(color: AppColors.textSecondary),
            ),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(dialogContext);
              _processPurchase(item, user, effectivePrice: effectivePrice);
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.primaryColor,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(10),
              ),
            ),
            child: Text(
              'Buy',
              style: GoogleFonts.poppins(
                color: Colors.white,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _processPurchase(
    Map<String, dynamic> item,
    UserModel user, {
    required int effectivePrice,
  }) {
    final int newGems = user.gems - effectivePrice;
    UserModel updatedUser = user.copyWith(gems: newGems);

    if (item['id'] == 'refillHearts') {
      updatedUser = updatedUser.copyWith(hearts: AppConstants.maxHearts);
    } else {
      PowerUps inventory = user.inventory;
      switch (item['id']) {
        case 'streakFreeze':
          inventory = inventory.copyWith(
            streakFreeze: inventory.streakFreeze + 1,
          );
          break;
        case 'doubleXP':
          inventory = inventory.copyWith(doubleXP: inventory.doubleXP + 1);
          break;
        case 'hints':
          inventory = inventory.copyWith(hints: inventory.hints + 1);
          break;
        case 'timeFreeze':
          inventory = inventory.copyWith(timeFreeze: inventory.timeFreeze + 1);
          break;
      }
      updatedUser = updatedUser.copyWith(inventory: inventory);
    }

    context.read<AuthBloc>().add(AuthUpdateUserRequested(user: updatedUser));

    final String message = effectivePrice == 0 && item['id'] == 'refillHearts'
        ? 'Hearts refilled for free with SanadLingo Pro!'
        : '${item['name']} purchased successfully!';

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message, style: GoogleFonts.poppins()),
        backgroundColor: AppColors.success,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }

  Widget _buildProBanner(bool isPro) {
    return GestureDetector(
      onTap: _openPaywall,
      child: Container(
        margin: const EdgeInsets.fromLTRB(16, 8, 16, 4),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: isPro
                ? [AppColors.primaryDark, AppColors.secondaryDark]
                : [const Color(0xFF1CB0F6), const Color(0xFF7F52FF)],
          ),
          borderRadius: BorderRadius.circular(18),
          boxShadow: [
            BoxShadow(
              color: (isPro ? AppColors.primary : AppColors.kotlin).withValues(
                alpha: 0.28,
              ),
              blurRadius: 14,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Icon(
                isPro
                    ? Icons.verified_rounded
                    : Icons.workspace_premium_rounded,
                color: AppColors.accent,
                size: 30,
              ),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Text(
                        isPro ? 'SanadLingo Pro Active' : 'Upgrade to Pro',
                        style: GoogleFonts.poppins(
                          fontSize: 16,
                          fontWeight: FontWeight.w800,
                          color: Colors.white,
                        ),
                      ),
                      if (!isPro) ...[
                        const SizedBox(width: 8),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 7,
                            vertical: 2,
                          ),
                          decoration: BoxDecoration(
                            color: AppColors.accent,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            '7-DAY FREE',
                            style: GoogleFonts.poppins(
                              fontSize: 9,
                              fontWeight: FontWeight.w800,
                              color: AppColors.backgroundDark,
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                  const SizedBox(height: 2),
                  Text(
                    isPro
                        ? 'Unlimited hearts & full question bank unlocked'
                        : 'Unlimited hearts, full question bank & all units',
                    style: GoogleFonts.poppins(
                      fontSize: 12,
                      color: Colors.white.withValues(alpha: 0.9),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 8),
            const Icon(
              Icons.arrow_forward_ios_rounded,
              color: Colors.white,
              size: 16,
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<UserSubscription>(
      valueListenable: _subscriptionService.subscriptionNotifier,
      builder: (context, subscription, _) {
        final isPro = subscription.isPro;

        return BlocBuilder<AuthBloc, AuthState>(
          builder: (context, state) {
            final currentUser =
                context.read<AuthService>().currentUser ??
                (state is AuthAuthenticated ? state.user : null);

            return Scaffold(
              backgroundColor: AppColors.backgroundColor,
              appBar: AppBar(
                backgroundColor: Colors.transparent,
                leading: IconButton(
                  icon: const Icon(
                    Icons.arrow_back_ios,
                    color: AppColors.textColor,
                  ),
                  onPressed: () => context.pop(),
                ),
                title: Text(
                  'Shop',
                  style: GoogleFonts.poppins(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: AppColors.textColor,
                  ),
                ),
                centerTitle: true,
                actions: [
                  Container(
                    margin: const EdgeInsets.only(right: 16),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      color: AppColors.gem.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(
                          Icons.diamond,
                          color: AppColors.gem,
                          size: 18,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          '${currentUser?.gems ?? 0}',
                          style: GoogleFonts.poppins(
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                            color: AppColors.gem,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              body: Column(
                children: [
                  if (AppConstants.monetizationEnabled) _buildProBanner(isPro),
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 12,
                    ),
                    child: Row(
                      children: _categories.map((category) {
                        final isSelected = _selectedCategory == category;
                        return Expanded(
                          child: GestureDetector(
                            onTap: () {
                              setState(() {
                                _selectedCategory = category;
                              });
                            },
                            child: Container(
                              margin: const EdgeInsets.symmetric(horizontal: 3),
                              padding: const EdgeInsets.symmetric(vertical: 10),
                              decoration: BoxDecoration(
                                color: isSelected
                                    ? AppColors.primaryColor
                                    : AppColors.cardColor,
                                borderRadius: BorderRadius.circular(12),
                                border: Border.all(
                                  color: isSelected
                                      ? AppColors.primaryColor
                                      : AppColors.borderColor,
                                ),
                              ),
                              child: Text(
                                category,
                                textAlign: TextAlign.center,
                                style: GoogleFonts.poppins(
                                  fontSize: 12.5,
                                  fontWeight: FontWeight.w600,
                                  color: isSelected
                                      ? Colors.white
                                      : AppColors.textColor,
                                ),
                              ),
                            ),
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                  Expanded(
                    child: GridView.builder(
                      padding: const EdgeInsets.fromLTRB(16, 4, 16, 16),
                      gridDelegate:
                          const SliverGridDelegateWithFixedCrossAxisCount(
                            crossAxisCount: 2,
                            crossAxisSpacing: 12,
                            mainAxisSpacing: 12,
                            childAspectRatio: 0.78,
                          ),
                      itemCount: _currentItems.length,
                      itemBuilder: (context, index) {
                        final item = _currentItems[index];
                        return ShopItemWidget(
                          item: item,
                          isPro: !AppConstants.monetizationEnabled || isPro,
                          ownedCount: _getOwnedCount(
                            item['id'] as String,
                            currentUser,
                          ),
                          onBuy: () {
                            if (currentUser != null) {
                              _buyItem(item, currentUser);
                            }
                          },
                        );
                      },
                    ),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }
}
