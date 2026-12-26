import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../models/user_model.dart';
import '../../../models/achievement_data.dart';
import '../../../services/analytics_service.dart';
import '../../../services/auth_service.dart';
import '../../../services/audio_service.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../services/final_exam_service.dart';
import '../../../services/firestore_service.dart';
import '../../../services/settings_service.dart';
import '../../../services/subscription_service.dart';
import '../widgets/stats_card_widget.dart';
import '../widgets/achievement_badge_widget.dart';
import '../widgets/friends_section.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  late final SettingsService _settingsService;
  bool _isDarkMode = false;
  bool _isSoundOn = true;
  bool _isNotificationsOn = true;
  String _selectedLanguage = 'en';
  bool _isDeletingAccount = false;

  @override
  void initState() {
    super.initState();
    _settingsService = SettingsService();
    _isDarkMode = _settingsService.themeMode.value == ThemeMode.dark;
    _selectedLanguage = _settingsService.locale.value.languageCode;
    _isNotificationsOn = _settingsService.notificationsEnabled.value;
    _isSoundOn = AudioService().isSoundEnabled;
  }

  final List<AchievementData> _achievements = [
    const AchievementData(
      id: 'first_lesson',
      name: 'First Steps',
      description: 'Complete your first lesson',
      icon: Icons.school,
      isUnlocked: true,
    ),
    const AchievementData(
      id: 'streak_7',
      name: 'Week Warrior',
      description: 'Maintain a 7-day streak',
      icon: Icons.local_fire_department,
      isUnlocked: true,
    ),
    const AchievementData(
      id: 'xp_1000',
      name: 'XP Hunter',
      description: 'Earn 1,000 XP',
      icon: Icons.star,
      isUnlocked: true,
    ),
    const AchievementData(
      id: 'perfect_lesson',
      name: 'Perfect Score',
      description: 'Complete a lesson with 100% accuracy',
      icon: Icons.emoji_events,
      isUnlocked: false,
    ),
    const AchievementData(
      id: 'streak_30',
      name: 'Monthly Master',
      description: 'Maintain a 30-day streak',
      icon: Icons.diamond,
      isUnlocked: false,
    ),
    const AchievementData(
      id: 'xp_5000',
      name: 'XP Legend',
      description: 'Earn 5,000 XP',
      icon: Icons.military_tech,
      isUnlocked: false,
    ),
    const AchievementData(
      id: 'friend_5',
      name: 'Social Butterfly',
      description: 'Add 5 friends',
      icon: Icons.people,
      isUnlocked: false,
    ),
    const AchievementData(
      id: 'leaderboard_1',
      name: 'Top of the League',
      description: 'Reach #1 on the leaderboard',
      icon: Icons.emoji_events,
      isUnlocked: false,
    ),
  ];

  int _calculateLevel(int xp) {
    return (xp / AppConstants.xpPerLevel).floor() + 1;
  }

  @override
  Widget build(BuildContext context) {
    final authService = context.read<AuthService>();
    final firestoreService = context.read<FirestoreService>();

    return Scaffold(
      backgroundColor: AppColors.backgroundColor,
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_ios, color: AppColors.textColor),
          onPressed: () => context.pop(),
        ),
        title: Text(
          'Profile',
          style: GoogleFonts.poppins(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: AppColors.textColor,
          ),
        ),
        centerTitle: true,
        actions: [
          IconButton(
            icon: const Icon(Icons.edit, color: AppColors.primaryColor),
            onPressed: () {
              // Navigate to edit profile
            },
          ),
        ],
      ),
      body: StreamBuilder<DocumentSnapshot<Map<String, dynamic>>>(
        stream: firestoreService.isAvailable && authService.currentUser != null
            ? firestoreService.userStream(authService.currentUser!.id)
            : null,
        builder: (context, snapshot) {
          final userData = snapshot.data?.data();
          final user = userData != null
              ? UserModel.fromJson(userData)
              : authService.currentUser;

          if (user == null) {
            return const Center(child: CircularProgressIndicator());
          }

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                _buildAvatarSection(user),
                const SizedBox(height: 24),
                _buildStatsRow(user),
                const SizedBox(height: 16),
                _buildProAndCertificatesRow(user),
                const SizedBox(height: 24),
                _buildAchievementsSection(),
                const SizedBox(height: 24),
                FriendsSection(
                  currentUser: user,
                  authService: authService,
                  firestoreService: firestoreService,
                ),
                const SizedBox(height: 24),
                _buildSettingsSection(),
                const SizedBox(height: 24),
                _buildLogoutButton(authService),
                const SizedBox(height: 12),
                _buildDeleteAccountButton(authService),
                const SizedBox(height: 24),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildAvatarSection(UserModel user) {
    return Column(
      children: [
        Stack(
          children: [
            Container(
              width: 120,
              height: 120,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: AppColors.primaryColor, width: 4),
              ),
              child: CircleAvatar(
                radius: 56,
                backgroundImage: user.photoURL != null
                    ? NetworkImage(user.photoURL!)
                    : null,
                backgroundColor: AppColors.textSecondary,
                child: user.photoURL == null
                    ? Text(
                        user.displayName.isNotEmpty
                            ? user.displayName[0].toUpperCase()
                            : '?',
                        style: GoogleFonts.poppins(
                          fontSize: 40,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      )
                    : null,
              ),
            ),
            Positioned(
              bottom: 0,
              right: 0,
              child: Container(
                padding: const EdgeInsets.all(8),
                decoration: const BoxDecoration(
                  color: AppColors.primaryColor,
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.camera_alt,
                  color: Colors.white,
                  size: 20,
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        Text(
          user.displayName,
          style: GoogleFonts.poppins(
            fontSize: 24,
            fontWeight: FontWeight.bold,
            color: AppColors.textColor,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          user.email,
          style: GoogleFonts.poppins(
            fontSize: 14,
            color: AppColors.textSecondary,
          ),
        ),
        const SizedBox(height: 12),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          decoration: BoxDecoration(
            color: AppColors.primaryColor.withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(20),
            border: Border.all(
              color: AppColors.primaryColor.withValues(alpha: 0.3),
            ),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.star, color: AppColors.primaryColor, size: 20),
              const SizedBox(width: 8),
              Text(
                'Level ${_calculateLevel(user.totalXP)}',
                style: GoogleFonts.poppins(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                  color: AppColors.primaryColor,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildStatsRow(UserModel user) {
    return Row(
      children: [
        Expanded(
          child: StatsCardWidget(
            icon: Icons.star,
            value: user.totalXP.toString(),
            label: 'Total XP',
            color: AppColors.primaryColor,
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: StatsCardWidget(
            icon: Icons.local_fire_department,
            value: user.currentStreak.toString(),
            label: 'Current Streak',
            color: Colors.orange,
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: StatsCardWidget(
            icon: Icons.emoji_events,
            value: user.longestStreak.toString(),
            label: 'Longest Streak',
            color: Colors.green,
          ),
        ),
      ],
    );
  }

  Widget _buildAchievementsSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Achievements',
          style: GoogleFonts.poppins(
            fontSize: 18,
            fontWeight: FontWeight.bold,
            color: AppColors.textColor,
          ),
        ),
        const SizedBox(height: 12),
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 4,
            crossAxisSpacing: 12,
            mainAxisSpacing: 12,
          ),
          itemCount: _achievements.length,
          itemBuilder: (context, index) {
            return AchievementBadgeWidget(achievement: _achievements[index]);
          },
        ),
      ],
    );
  }

  Widget _buildSettingsSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Settings',
          style: GoogleFonts.poppins(
            fontSize: 18,
            fontWeight: FontWeight.bold,
            color: AppColors.textColor,
          ),
        ),
        const SizedBox(height: 12),
        _buildSettingItem(
          'Language',
          Row(
            children: [
              _buildLanguageToggle('EN', 'en'),
              const SizedBox(width: 6),
              _buildLanguageToggle('AR', 'ar'),
              const SizedBox(width: 6),
              _buildLanguageToggle('ES', 'es'),
              const SizedBox(width: 6),
              _buildLanguageToggle('FR', 'fr'),
            ],
          ),
        ),
        const SizedBox(height: 8),
        _buildSettingItem(
          'Dark Mode',
          Switch(
            value: _isDarkMode,
            onChanged: (value) {
              setState(() {
                _isDarkMode = value;
              });
              _settingsService.toggleThemeMode();
            },
            activeThumbColor: AppColors.primaryColor,
          ),
        ),
        const SizedBox(height: 8),
        _buildSettingItem(
          'Sound',
          Switch(
            value: _isSoundOn,
            onChanged: (value) {
              setState(() {
                _isSoundOn = value;
              });
              AudioService().toggleSound(value);
            },
            activeThumbColor: AppColors.primaryColor,
          ),
        ),
        const SizedBox(height: 8),
        _buildSettingItem(
          'Notifications',
          Switch(
            value: _isNotificationsOn,
            onChanged: (value) {
              setState(() {
                _isNotificationsOn = value;
              });
              _settingsService.setNotificationsEnabled(value);
            },
            activeThumbColor: AppColors.primaryColor,
          ),
        ),
      ],
    );
  }

  Future<void> _openCertificate(BuildContext context, UserModel user) async {
    // Only a real passed final exam earns a certificate; no fabricated
    // course/date/code. The code is a local completion record, not a
    // verified/accredited certificate.
    final service = FinalExamService();
    for (final entry in user.enrolledCourses.entries) {
      final result = await service.bestResult(entry.key, userId: user.id);
      if (result != null && result.passed) {
        if (!context.mounted) return;
        final date = result.takenAt;
        context.push(
          AppRoutes.certificate,
          extra: {
            'learnerName': user.displayName,
            'courseName': entry.key,
            'completionDate':
                '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}',
            'certificateId': result.completionCode,
            'scoreLabel': '${result.correctAnswers}/${result.totalQuestions}',
          },
        );
        return;
      }
    }
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          AppLocalizations.of(context).translate('certificate_locked'),
        ),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  Widget _buildProAndCertificatesRow(UserModel user) {
    // Free v1: never prompt a purchase. The card simply states that
    // everything is unlocked; Pro returns only in a monetized build.
    const monetizationEnabled = AppConstants.monetizationEnabled;
    final isPro = SubscriptionService().isPro;
    final localizations = AppLocalizations.of(context);
    return Row(
      children: [
        Expanded(
          child: InkWell(
            onTap: monetizationEnabled
                ? () => context.push(AppRoutes.paywall)
                : null,
            borderRadius: BorderRadius.circular(14),
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: !monetizationEnabled || isPro
                      ? [AppColors.primaryColor, AppColors.primaryDark]
                      : [const Color(0xFF6366F1), const Color(0xFF8B5CF6)],
                ),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Row(
                children: [
                  Icon(
                    !monetizationEnabled || isPro
                        ? Icons.verified_rounded
                        : Icons.workspace_premium,
                    color: Colors.white,
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          !monetizationEnabled
                              ? localizations.translate('free_v1_title')
                              : isPro
                              ? 'SanadLingo Pro'
                              : 'Upgrade to Pro',
                          style: GoogleFonts.poppins(
                            fontSize: 13,
                            fontWeight: FontWeight.bold,
                            color: Colors.white,
                          ),
                        ),
                        Text(
                          !monetizationEnabled
                              ? localizations.translate('free_v1_subtitle')
                              : isPro
                              ? 'Active'
                              : 'Unlimited Hearts',
                          style: GoogleFonts.poppins(
                            fontSize: 11,
                            color: Colors.white.withValues(alpha: 0.9),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: InkWell(
            onTap: () => _openCertificate(context, user),
            borderRadius: BorderRadius.circular(14),
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: AppColors.cardColor,
                borderRadius: BorderRadius.circular(14),
                border: Border.all(color: AppColors.borderColor),
              ),
              child: Row(
                children: [
                  const Icon(
                    Icons.card_membership_rounded,
                    color: AppColors.primaryColor,
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Certificates',
                          style: GoogleFonts.poppins(
                            fontSize: 13,
                            fontWeight: FontWeight.bold,
                            color: AppColors.textColor,
                          ),
                        ),
                        Text(
                          'View & Share',
                          style: GoogleFonts.poppins(
                            fontSize: 11,
                            color: AppColors.textSecondary,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildLanguageToggle(String label, String code) {
    final isSelected = _selectedLanguage == code;
    return GestureDetector(
      onTap: () {
        final previous = _selectedLanguage;
        setState(() {
          _selectedLanguage = code;
        });
        _settingsService.setLocale(code);
        AnalyticsService().logLanguageChanged(
          previousLanguage: previous,
          newLanguage: code,
        );
      },
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: isSelected ? AppColors.primaryColor : AppColors.cardColor,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(
            color: isSelected ? AppColors.primaryColor : AppColors.borderColor,
          ),
        ),
        child: Text(
          label,
          style: GoogleFonts.poppins(
            fontSize: 13,
            fontWeight: FontWeight.w600,
            color: isSelected ? Colors.white : AppColors.textColor,
          ),
        ),
      ),
    );
  }

  Widget _buildSettingItem(String title, Widget trailing) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.cardColor,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppColors.borderColor),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            title,
            style: GoogleFonts.poppins(
              fontSize: 16,
              color: AppColors.textColor,
            ),
          ),
          trailing,
        ],
      ),
    );
  }

  Widget _buildLogoutButton(AuthService authService) {
    return SizedBox(
      width: double.infinity,
      child: ElevatedButton(
        onPressed: () {
          showDialog(
            context: context,
            builder: (context) => AlertDialog(
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
              title: Text(
                'Logout',
                style: GoogleFonts.poppins(fontWeight: FontWeight.bold),
              ),
              content: Text(
                'Are you sure you want to logout?',
                style: GoogleFonts.poppins(),
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: Text(
                    'Cancel',
                    style: GoogleFonts.poppins(color: AppColors.textSecondary),
                  ),
                ),
                ElevatedButton(
                  onPressed: () async {
                    final router = GoRouter.of(context);
                    Navigator.pop(context);
                    await authService.signOut();
                    if (mounted) {
                      router.go(AppRoutes.login);
                    }
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.red,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                  child: Text(
                    'Logout',
                    style: GoogleFonts.poppins(
                      color: Colors.white,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ],
            ),
          );
        },
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.red,
          padding: const EdgeInsets.symmetric(vertical: 16),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
        child: Text(
          'Logout',
          style: GoogleFonts.poppins(
            fontSize: 16,
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
      ),
    );
  }

  Widget _buildDeleteAccountButton(AuthService authService) {
    return SizedBox(
      width: double.infinity,
      child: OutlinedButton.icon(
        onPressed: _isDeletingAccount
            ? null
            : () => _confirmDeleteAccount(authService),
        style: OutlinedButton.styleFrom(
          foregroundColor: Colors.red,
          side: const BorderSide(color: Colors.red),
          padding: const EdgeInsets.symmetric(vertical: 16),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
        icon: _isDeletingAccount
            ? const SizedBox(
                width: 20,
                height: 20,
                child: CircularProgressIndicator(
                  strokeWidth: 2,
                  color: Colors.red,
                ),
              )
            : const Icon(Icons.delete_forever),
        label: Text(
          _isDeletingAccount ? 'Deleting account...' : 'Delete Account',
          style: GoogleFonts.poppins(
            fontSize: 16,
            fontWeight: FontWeight.bold,
            color: Colors.red,
          ),
        ),
      ),
    );
  }

  Future<void> _confirmDeleteAccount(AuthService authService) async {
    if (_isDeletingAccount) return;

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Text(
          'Delete Account',
          style: GoogleFonts.poppins(fontWeight: FontWeight.bold),
        ),
        content: Text(
          AppConstants.monetizationEnabled
              ? 'This permanently deletes your account, learning '
                    'progress, gems, streaks and friends. This cannot '
                    'be undone.\n\n'
                    'Deleting your account does not cancel a '
                    'SanadLingo Pro subscription. If you subscribed '
                    'through the App Store or Google Play, cancel or '
                    'manage it in your store subscription settings to '
                    'stop future billing.'
              : 'This permanently deletes your account, learning '
                    'progress, gems, streaks and friends. This cannot '
                    'be undone.',
          style: GoogleFonts.poppins(),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, false),
            child: Text(
              'Cancel',
              style: GoogleFonts.poppins(color: AppColors.textSecondary),
            ),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(dialogContext, true),
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.red,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(10),
              ),
            ),
            child: Text(
              'Delete Account',
              style: GoogleFonts.poppins(
                color: Colors.white,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) return;
    await _performDeleteAccount(authService);
  }

  Future<void> _performDeleteAccount(
    AuthService authService, {
    String? password,
  }) async {
    setState(() {
      _isDeletingAccount = true;
    });

    try {
      await authService.deleteAccount(password: password);
      if (!mounted) return;
      context.go(AppRoutes.login);
    } on AccountDeletionException catch (e) {
      if (!mounted) return;
      if (e.code == 'requires-password' && password == null) {
        // First attempt had no password; ask for it and retry once.
        setState(() {
          _isDeletingAccount = false;
        });
        final enteredPassword = await _promptForPassword();
        if (enteredPassword == null || enteredPassword.isEmpty || !mounted) {
          return;
        }
        await _performDeleteAccount(authService, password: enteredPassword);
        return;
      }
      _showDeleteAccountError(e.message);
    } catch (_) {
      if (!mounted) return;
      _showDeleteAccountError(
        'Account deletion failed. Please try again or contact support.',
      );
    } finally {
      if (mounted && _isDeletingAccount) {
        setState(() {
          _isDeletingAccount = false;
        });
      }
    }
  }

  Future<String?> _promptForPassword() async {
    final passwordController = TextEditingController();
    try {
      return await showDialog<String>(
        context: context,
        builder: (dialogContext) => AlertDialog(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
          title: Text(
            'Confirm Your Password',
            style: GoogleFonts.poppins(fontWeight: FontWeight.bold),
          ),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'For security, enter your account password to permanently '
                'delete your account.',
                style: GoogleFonts.poppins(),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: passwordController,
                obscureText: true,
                autofocus: true,
                textInputAction: TextInputAction.done,
                onSubmitted: (value) {
                  if (value.isNotEmpty) {
                    Navigator.pop(dialogContext, value);
                  }
                },
                decoration: InputDecoration(
                  labelText: 'Password',
                  labelStyle: GoogleFonts.poppins(),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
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
                final value = passwordController.text;
                if (value.isNotEmpty) {
                  Navigator.pop(dialogContext, value);
                }
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.red,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(10),
                ),
              ),
              child: Text(
                'Delete Account',
                style: GoogleFonts.poppins(
                  color: Colors.white,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ],
        ),
      );
    } finally {
      passwordController.dispose();
    }
  }

  void _showDeleteAccountError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message, style: GoogleFonts.poppins()),
        backgroundColor: Colors.red,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }
}
