import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';
import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/utils/helpers.dart';
import '../../../models/enums.dart';
import '../../../models/user_model.dart';
import '../../../services/auth_service.dart';
import '../../../services/firestore_service.dart';
import '../../auth/bloc/auth_bloc.dart';
import '../widgets/shop_item_widget.dart';

class ShopScreen extends StatefulWidget {
  const ShopScreen({super.key});

  @override
  State<ShopScreen> createState() => _ShopScreenState();
}

class _ShopScreenState extends State<ShopScreen> {
  String _selectedCategory = 'Power-ups';
  int _currentGems = 500;
  final List<String> _categories = ['Power-ups', 'Hearts', 'Themes'];

  final List<Map<String, dynamic>> _powerUps = [
    {
      'id': 'streakFreeze',
      'name': 'Streak Freeze',
      'description': 'Protect your streak for 1 day',
      'price': 200,
      'icon': Icons.ac_unit,
    },
    {
      'id': 'doubleXP',
      'name': 'Double XP',
      'description': 'Earn double XP for 15 minutes',
      'price': 150,
      'icon': Icons.flash_on,
    },
    {
      'id': 'hints',
      'name': 'Hint',
      'description': 'Get a hint for the current question',
      'price': 50,
      'icon': Icons.lightbulb_outline,
    },
    {
      'id': 'timeFreeze',
      'name': 'Time Freeze',
      'description': 'Pause the timer for 30 seconds',
      'price': 100,
      'icon': Icons.timer,
    },
  ];

  final List<Map<String, dynamic>> _hearts = [
    {
      'id': 'refillHearts',
      'name': 'Refill All Hearts',
      'description': 'Refill all your hearts to full',
      'price': 350,
      'icon': Icons.favorite,
    },
  ];
  final List<Map<String, dynamic>> _themes = [
    {
      'id': 'theme_dark',
      'name': 'Dark Mode Theme',
      'description': 'Beautiful dark interface',
      'price': 300,
      'icon': Icons.dark_mode,
    },
    {
      'id': 'theme_nature',
      'name': 'Nature Theme',
      'description': 'Calming nature backgrounds',
      'price': 250,
      'icon': Icons.nature,
    },
    {
      'id': 'theme_ocean',
      'name': 'Ocean Theme',
      'description': 'Deep blue ocean vibes',
      'price': 250,
      'icon': Icons.water,
    },
  ];

  List<Map<String, dynamic>> get _currentItems {
    switch (_selectedCategory) {
      case 'Power-ups':
        return _powerUps;
      case 'Hearts':
        return _hearts;
      case 'Themes':
        return _themes;
      default:
        return _powerUps;
    }
  }

  void _buyItem(Map<String, dynamic> item, UserModel user) {
    if (user.gems < item['price']) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            'Insufficient gems! You need ${item['price'] - user.gems} more gems.',
            style: GoogleFonts.poppins(),
          ),
          backgroundColor: Colors.red,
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
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
        ),
        title: Text(
          'Confirm Purchase',
          style: GoogleFonts.poppins(
            fontWeight: FontWeight.bold,
          ),
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              item['icon'] as IconData,
              size: 48,
              color: AppColors.primaryColor,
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
                const Icon(Icons.diamond, color: Colors.blue, size: 20),
                const SizedBox(width: 4),
                Text(
                  '${item['price']} gems',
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
            onPressed: () => Navigator.pop(context),
            child: Text(
              'Cancel',
              style: GoogleFonts.poppins(
                color: AppColors.textSecondary,
              ),
            ),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              _processPurchase(item, user);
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

  void _processPurchase(Map<String, dynamic> item, UserModel user) {
    final int newGems = user.gems - (item['price'] as int);
    UserModel updatedUser = user.copyWith(gems: newGems);

    if (item['id'] == 'refillHearts') {
      updatedUser = updatedUser.copyWith(hearts: AppConstants.maxHearts);
    } else {
      PowerUps inventory = user.inventory;
      switch (item['id']) {
        case 'streakFreeze':
          inventory =
              inventory.copyWith(streakFreeze: inventory.streakFreeze + 1);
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

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          '${item['name']} purchased successfully!',
          style: GoogleFonts.poppins(),
        ),
        backgroundColor: Colors.green,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(10),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<AuthBloc, AuthState>(builder: (context, state) {
      final currentUser = context.read<AuthService>().currentUser ??
          (state is AuthAuthenticated ? state.user : null);

      return Scaffold(
        backgroundColor: AppColors.backgroundColor,
        appBar: AppBar(
          backgroundColor: Colors.transparent,
          leading: IconButton(
            icon: const Icon(Icons.arrow_back_ios, color: AppColors.textColor),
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
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(
                color: Colors.blue.withOpacity(0.1),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.diamond, color: Colors.blue, size: 18),
                  const SizedBox(width: 4),
                  Text(
                    '${currentUser?.gems ?? 0}',
                    style: GoogleFonts.poppins(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                      color: Colors.blue,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        body: Column(
          children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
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
                        margin: const EdgeInsets.symmetric(horizontal: 4),
                        padding: const EdgeInsets.symmetric(vertical: 12),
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
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            color:
                                isSelected ? Colors.white : AppColors.textColor,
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
                padding: const EdgeInsets.all(16),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 2,
                  crossAxisSpacing: 12,
                  mainAxisSpacing: 12,
                  childAspectRatio: 0.8,
                ),
                itemCount: _currentItems.length,
                itemBuilder: (context, index) {
                  return ShopItemWidget(
                    item: _currentItems[index],
                    onBuy: () {
                      if (currentUser != null) {
                        _buyItem(_currentItems[index], currentUser);
                      }
                    },
                  );
                },
              ),
            ),
          ],
        ),
      );
    });
  }
}
