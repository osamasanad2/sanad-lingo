import 'package:flutter/material.dart';

class AchievementData {
  final String id;
  final String name;
  final String description;
  final IconData icon;
  final bool isUnlocked;

  const AchievementData({
    required this.id,
    required this.name,
    required this.description,
    required this.icon,
    required this.isUnlocked,
  });
}
