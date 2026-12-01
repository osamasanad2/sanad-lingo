import 'dart:math';

import 'package:intl/intl.dart';

String formatXP(int xp) {
  if (xp >= 1000000) {
    return '${(xp / 1000000).toStringAsFixed(1)}M';
  }
  if (xp >= 1000) {
    return '${(xp / 1000).toStringAsFixed(1)}K';
  }
  return xp.toString();
}

String formatNumber(int number) {
  final formatter = NumberFormat.compact();
  return formatter.format(number);
}

String formatDuration(Duration duration) {
  final hours = duration.inHours;
  final minutes = duration.inMinutes.remainder(60);
  final seconds = duration.inSeconds.remainder(60);

  if (hours > 0) {
    return '${hours}h ${minutes}m';
  }
  if (minutes > 0) {
    return '${minutes}m ${seconds}s';
  }
  return '${seconds}s';
}

String formatTimeAgo(DateTime dateTime) {
  final now = DateTime.now();
  final difference = now.difference(dateTime);

  if (difference.inDays > 365) {
    return '${(difference.inDays / 365).floor()}y ago';
  }
  if (difference.inDays > 30) {
    return '${(difference.inDays / 30).floor()}mo ago';
  }
  if (difference.inDays > 0) {
    return '${difference.inDays}d ago';
  }
  if (difference.inHours > 0) {
    return '${difference.inHours}h ago';
  }
  if (difference.inMinutes > 0) {
    return '${difference.inMinutes}m ago';
  }
  return 'just now';
}

String formatStreak(int days) {
  if (days == 0) return 'No streak';
  if (days == 1) return '1 day streak';
  return '$days day streak';
}

String formatPercentage(double value) {
  return '${(value * 100).toStringAsFixed(0)}%';
}

int generateRandomId() {
  return Random().nextInt(999999999);
}

String generateIdempotencyKey() {
  final timestamp = DateTime.now().millisecondsSinceEpoch;
  final random = Random().nextInt(99999);
  return '${timestamp}_$random';
}

bool isValidEmail(String email) {
  final emailRegex = RegExp(
    r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
  );
  return emailRegex.hasMatch(email);
}

bool isValidUsername(String username) {
  final usernameRegex = RegExp(r'^[a-zA-Z0-9_]{3,20}$');
  return usernameRegex.hasMatch(username);
}

String maskEmail(String email) {
  final parts = email.split('@');
  if (parts.length != 2) return email;
  final name = parts[0];
  final domain = parts[1];
  if (name.length <= 2) return '${name[0]}***@$domain';
  return '${name.substring(0, 2)}***@$domain';
}

double calculateAccuracy(int correct, int total) {
  if (total == 0) return 0.0;
  return correct / total;
}

int calculateLevel(int xp) {
  return (xp / 100).floor() + 1;
}

int xpForNextLevel(int currentLevel) {
  return currentLevel * 100;
}

int xpProgressInLevel(int totalXP) {
  return totalXP % 100;
}

String getRankTitle(int level) {
  if (level >= 100) return 'Grandmaster';
  if (level >= 50) return 'Master';
  if (level >= 30) return 'Expert';
  if (level >= 20) return 'Advanced';
  if (level >= 10) return 'Intermediate';
  if (level >= 5) return 'Beginner';
  return 'Novice';
}

DateTime nextHeartRegeneration(DateTime lastHeartLost) {
  return lastHeartLost.add(const Duration(minutes: 30));
}

int heartsRegeneratedSince(DateTime lastHeartLost, {int maxHearts = 5}) {
  final elapsed = DateTime.now().difference(lastHeartLost);
  final regenerated = (elapsed.inMinutes / 30).floor();
  return min(regenerated, maxHearts);
}
