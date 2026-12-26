import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';
import '../../../config/theme/app_colors.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../core/utils/demo_mode.dart';
import '../../../models/enums.dart';
import '../../../models/public_profile_model.dart';
import '../../../models/user_model.dart';
import '../../../services/auth_service.dart';
import '../../../services/firestore_service.dart';
import '../widgets/leaderboard_entry_widget.dart';

class LeaderboardScreen extends StatefulWidget {
  const LeaderboardScreen({super.key});

  @override
  State<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends State<LeaderboardScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  late Timer _timer;
  Duration _leagueTimeRemaining = const Duration(
    days: 3,
    hours: 12,
    minutes: 45,
  );
  final League _currentLeague = League.bronze;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    _startTimer();
    _loadLeaderboardData();
  }

  void _startTimer() {
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (_leagueTimeRemaining.inSeconds > 0) {
        setState(() {
          _leagueTimeRemaining -= const Duration(seconds: 1);
        });
      } else {
        timer.cancel();
      }
    });
  }

  void _loadLeaderboardData() {
    // Load leaderboard data from Firestore
  }

  Color _getLeagueColor(League league) {
    switch (league) {
      case League.bronze:
        return AppColors.bronze;
      case League.silver:
        return AppColors.silver;
      case League.gold:
        return AppColors.gold;
      case League.platinum:
        return AppColors.platinum;
      case League.diamond:
        return AppColors.diamond;
      case League.obsidian:
        return AppColors.obsidian;
    }
  }

  String _getLeagueName(League league) {
    switch (league) {
      case League.bronze:
        return 'Bronze';
      case League.silver:
        return 'Silver';
      case League.gold:
        return 'Gold';
      case League.platinum:
        return 'Platinum';
      case League.diamond:
        return 'Diamond';
      case League.obsidian:
        return 'Obsidian';
    }
  }

  String _formatTimeRemaining(Duration duration) {
    final days = duration.inDays;
    final hours = duration.inHours % 24;
    final minutes = duration.inMinutes % 60;
    return '${days}d ${hours}h ${minutes}m';
  }

  @override
  void dispose() {
    _timer.cancel();
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final leagueColor = _getLeagueColor(_currentLeague);
    final leagueName = _getLeagueName(_currentLeague);
    final currentUser = context.read<AuthService>().currentUser;
    final firestoreService = context.read<FirestoreService>();
    // Fake sample rankings exist only in debug/profile builds
    // without Firebase. Release + Firebase shows real publicProfiles
    // data; release without Firebase shows service-unavailable.
    final isDemo = DemoMode.allowed(
      firebaseAvailable: firestoreService.isAvailable,
    );
    final isServiceUnavailable = DemoMode.serviceUnavailable(
      firebaseAvailable: firestoreService.isAvailable,
    );

    return Scaffold(
      backgroundColor: AppColors.backgroundColor,
      appBar: AppBar(
        backgroundColor: leagueColor.withValues(alpha: 0.1),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_ios, color: AppColors.textColor),
          onPressed: () => context.pop(),
        ),
        title: Text(
          'Leaderboard',
          style: GoogleFonts.poppins(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: AppColors.textColor,
          ),
        ),
        centerTitle: true,
        bottom: TabBar(
          controller: _tabController,
          labelColor: leagueColor,
          unselectedLabelColor: AppColors.textSecondary,
          indicatorColor: leagueColor,
          tabs: const [
            Tab(text: 'Global'),
            Tab(text: 'Friends'),
          ],
        ),
      ),
      body: Column(
        children: [
          if (isDemo)
            Container(
              width: double.infinity,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              color: AppColors.secondary.withValues(alpha: 0.08),
              child: Text(
                AppLocalizations.of(context).translate('demo_ranking'),
                textAlign: TextAlign.center,
                style: GoogleFonts.poppins(
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                  color: AppColors.textSecondary,
                ),
              ),
            ),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [
                  leagueColor.withValues(alpha: 0.3),
                  leagueColor.withValues(alpha: 0.1),
                ],
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
              ),
            ),
            child: Column(
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.emoji_events, color: leagueColor, size: 28),
                    const SizedBox(width: 8),
                    Text(
                      '$leagueName League',
                      style: GoogleFonts.poppins(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                        color: leagueColor,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(
                      Icons.timer_outlined,
                      color: AppColors.textSecondary,
                      size: 18,
                    ),
                    const SizedBox(width: 4),
                    Text(
                      'League ends in: ${_formatTimeRemaining(_leagueTimeRemaining)}',
                      style: GoogleFonts.poppins(
                        fontSize: 14,
                        color: AppColors.textSecondary,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          Expanded(
            child: isServiceUnavailable
                ? _buildUnavailable(context)
                : isDemo
                ? TabBarView(
                    controller: _tabController,
                    children: [
                      _buildLeaderboardList(currentUser),
                      _buildLeaderboardList(currentUser),
                    ],
                  )
                : _buildRealLeaderboard(context, currentUser),
          ),
        ],
      ),
    );
  }

  Widget _buildUnavailable(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(
              Icons.cloud_off_rounded,
              size: 48,
              color: AppColors.textSecondary,
            ),
            const SizedBox(height: 16),
            Text(
              localizations.translate('service_unavailable_title'),
              style: GoogleFonts.poppins(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: AppColors.textColor,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              localizations.translate('service_unavailable_body'),
              style: GoogleFonts.poppins(
                fontSize: 14,
                color: AppColors.textSecondary,
              ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  /// Real rankings from publicProfiles (top by XP). Friends tab
  /// filters the same stream to the user's friends plus themselves.
  Widget _buildRealLeaderboard(BuildContext context, UserModel? currentUser) {
    final firestoreService = context.read<FirestoreService>();
    return StreamBuilder<List<PublicProfile>>(
      stream: firestoreService.leaderboardStream(),
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(child: CircularProgressIndicator());
        }
        final profiles = snapshot.data ?? const <PublicProfile>[];
        if (profiles.isEmpty) {
          return Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Text(
                AppLocalizations.of(context).translate('leaderboard_empty'),
                style: GoogleFonts.poppins(
                  fontSize: 14,
                  color: AppColors.textSecondary,
                ),
                textAlign: TextAlign.center,
              ),
            ),
          );
        }
        final friendIds = <String>{
          ...?currentUser?.friends,
          if (currentUser != null) currentUser.id,
        };
        final friendsOnly = profiles
            .where((profile) => friendIds.contains(profile.id))
            .toList();
        return TabBarView(
          controller: _tabController,
          children: [
            _buildRealList(profiles, currentUser),
            _buildRealList(friendsOnly, currentUser),
          ],
        );
      },
    );
  }

  Widget _buildRealList(List<PublicProfile> profiles, UserModel? currentUser) {
    if (profiles.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            AppLocalizations.of(context).translate('leaderboard_empty'),
            style: GoogleFonts.poppins(
              fontSize: 14,
              color: AppColors.textSecondary,
            ),
            textAlign: TextAlign.center,
          ),
        ),
      );
    }
    return ListView.builder(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      itemCount: profiles.length,
      itemBuilder: (context, index) {
        final profile = profiles[index];
        return LeaderboardEntryWidget(
          rank: index + 1,
          name: profile.displayName,
          xp: profile.totalXP,
          isCurrentUser: profile.id == currentUser?.id,
        );
      },
    );
  }

  Widget _buildLeaderboardList(UserModel? currentUser) {
    return SingleChildScrollView(
      child: Column(
        children: [
          _buildTopThreeUsers(),
          _buildRemainingUsers(currentUser),
          _buildPromotionDemotionInfo(),
        ],
      ),
    );
  }

  Widget _buildTopThreeUsers() {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          Expanded(
            child: _buildTopUser(
              rank: 2,
              name: 'Sarah M.',
              xp: 12500,
              medal: '🥈',
            ),
          ),
          Expanded(
            flex: 2,
            child: _buildTopUser(
              rank: 1,
              name: 'Ahmed K.',
              xp: 15000,
              medal: '🥇',
              isCenter: true,
            ),
          ),
          Expanded(
            child: _buildTopUser(
              rank: 3,
              name: 'Fatima H.',
              xp: 10000,
              medal: '🥉',
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTopUser({
    required int rank,
    required String name,
    required int xp,
    required String medal,
    bool isCenter = false,
  }) {
    final size = isCenter ? 80.0 : 60.0;
    final textSize = isCenter ? 16.0 : 14.0;

    return Column(
      children: [
        Text(medal, style: TextStyle(fontSize: isCenter ? 32 : 24)),
        const SizedBox(height: 8),
        Stack(
          alignment: Alignment.center,
          children: [
            Container(
              width: size,
              height: size,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(
                  color: AppColors.gold,
                  width: isCenter ? 3 : 2,
                ),
              ),
              child: CircleAvatar(
                radius: size / 2 - 2,
                backgroundColor: AppColors.primaryColor.withValues(alpha: 0.12),
                child: Text(
                  name.trim().isEmpty ? '?' : name.trim()[0].toUpperCase(),
                  style: GoogleFonts.poppins(
                    fontSize: textSize,
                    fontWeight: FontWeight.w700,
                    color: AppColors.primaryColor,
                  ),
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          name,
          style: GoogleFonts.poppins(
            fontSize: textSize,
            fontWeight: FontWeight.w600,
            color: AppColors.textColor,
          ),
          textAlign: TextAlign.center,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
        ),
        const SizedBox(height: 4),
        Text(
          '$xp XP',
          style: GoogleFonts.poppins(
            fontSize: 12,
            color: AppColors.textSecondary,
          ),
        ),
      ],
    );
  }

  Widget _buildRemainingUsers(UserModel? currentUser) {
    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      padding: const EdgeInsets.symmetric(horizontal: 16),
      itemCount: 10,
      itemBuilder: (context, index) {
        final rank = index + 4;
        final isCurrentUser = rank == 7;
        return LeaderboardEntryWidget(
          rank: rank,
          name: isCurrentUser
              ? currentUser?.displayName ??
                    AppLocalizations.of(context).translate('you')
              : 'Coder $rank',
          xp: isCurrentUser ? currentUser?.totalXP ?? 0 : 8000 - (index * 500),
          isCurrentUser: isCurrentUser,
        );
      },
    );
  }

  Widget _buildPromotionDemotionInfo() {
    return Container(
      margin: const EdgeInsets.all(16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.cardColor,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppColors.borderColor),
      ),
      child: Column(
        children: [
          Row(
            children: [
              const Icon(Icons.trending_up, color: Colors.green, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Top 10 advance to the next league',
                  style: GoogleFonts.poppins(
                    fontSize: 13,
                    color: AppColors.textColor,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              const Icon(Icons.trending_down, color: Colors.red, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Bottom 10 drop to the previous league',
                  style: GoogleFonts.poppins(
                    fontSize: 13,
                    color: AppColors.textColor,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          LinearProgressIndicator(
            value: 0.5,
            backgroundColor: AppColors.borderColor,
            valueColor: AlwaysStoppedAnimation<Color>(
              _getLeagueColor(_currentLeague),
            ),
            minHeight: 8,
            borderRadius: BorderRadius.circular(4),
          ),
          const SizedBox(height: 8),
          Text(
            'You need 2,000 more XP to advance',
            style: GoogleFonts.poppins(
              fontSize: 12,
              color: AppColors.textSecondary,
            ),
          ),
        ],
      ),
    );
  }
}
