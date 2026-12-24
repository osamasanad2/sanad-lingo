import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../config/theme/app_colors.dart';

class ShopItemWidget extends StatelessWidget {
  final Map<String, dynamic> item;
  final VoidCallback onBuy;
  final bool isPro;
  final int? ownedCount;

  const ShopItemWidget({
    super.key,
    required this.item,
    required this.onBuy,
    this.isPro = false,
    this.ownedCount,
  });

  @override
  Widget build(BuildContext context) {
    final bool isRealMoney = item['isRealMoney'] as bool? ?? false;
    final bool isFreeForPro = (item['isFreeForPro'] as bool? ?? false) && isPro;
    final Color iconColor =
        (item['iconColor'] as Color?) ?? AppColors.primaryColor;
    final String? badge = isFreeForPro
        ? 'PRO FREE'
        : item['badge'] as String?;

    return Stack(
      clipBehavior: Clip.none,
      children: [
        Container(
          decoration: BoxDecoration(
            color: AppColors.cardColor,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: isFreeForPro ? AppColors.secondary : AppColors.borderColor,
              width: isFreeForPro ? 1.5 : 1,
            ),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.03),
                blurRadius: 8,
                offset: const Offset(0, 2),
              ),
            ],
          ),
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: iconColor.withOpacity(0.12),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    item['icon'] as IconData,
                    size: 30,
                    color: iconColor,
                  ),
                ),
                const SizedBox(height: 10),
                Text(
                  item['name'] as String,
                  textAlign: TextAlign.center,
                  style: GoogleFonts.poppins(
                    fontSize: 13.5,
                    fontWeight: FontWeight.w600,
                    color: AppColors.textColor,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 4),
                Text(
                  item['description'] as String,
                  textAlign: TextAlign.center,
                  style: GoogleFonts.poppins(
                    fontSize: 11,
                    color: AppColors.textSecondary,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                const Spacer(),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: onBuy,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: isFreeForPro
                          ? AppColors.secondary
                          : isRealMoney
                              ? AppColors.kotlin
                              : AppColors.primaryColor,
                      elevation: 0,
                      padding: const EdgeInsets.symmetric(vertical: 8),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                    child: _buildPriceLabel(
                      isFreeForPro: isFreeForPro,
                      isRealMoney: isRealMoney,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
        if (badge != null)
          Positioned(
            top: 8,
            left: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
              decoration: BoxDecoration(
                color: isFreeForPro ? AppColors.secondary : AppColors.accent,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                badge,
                style: GoogleFonts.poppins(
                  fontSize: 9,
                  fontWeight: FontWeight.w800,
                  color: isFreeForPro ? Colors.white : AppColors.backgroundDark,
                ),
              ),
            ),
          ),
        if (ownedCount != null && ownedCount! > 0)
          Positioned(
            top: 8,
            right: 8,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
              decoration: BoxDecoration(
                color: AppColors.primaryColor.withOpacity(0.14),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                'x$ownedCount',
                style: GoogleFonts.poppins(
                  fontSize: 10,
                  fontWeight: FontWeight.w700,
                  color: AppColors.primaryDark,
                ),
              ),
            ),
          ),
      ],
    );
  }

  Widget _buildPriceLabel({
    required bool isFreeForPro,
    required bool isRealMoney,
  }) {
    if (isFreeForPro) {
      return Text(
        'FREE',
        style: GoogleFonts.poppins(
          fontSize: 13,
          fontWeight: FontWeight.bold,
          color: Colors.white,
        ),
      );
    }

    if (isRealMoney) {
      return Text(
        item['priceLabel'] as String? ?? '\$${item['price']}',
        style: GoogleFonts.poppins(
          fontSize: 13.5,
          fontWeight: FontWeight.bold,
          color: Colors.white,
        ),
      );
    }

    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        const Icon(Icons.diamond, color: Colors.white, size: 15),
        const SizedBox(width: 4),
        Text(
          '${item['price']}',
          style: GoogleFonts.poppins(
            fontSize: 13.5,
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
      ],
    );
  }
}
