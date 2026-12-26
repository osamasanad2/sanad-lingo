import 'user_model.dart';

/// Minimal public view of a user, stored in `publicProfiles/{uid}`.
///
/// This is the only user data other signed-in users may list/read: it
/// deliberately contains no email, gems, hearts, progress or entitlement
/// fields. `firestore.rules` enforces the same field allow-list, so keep
/// [toJson] and the rules in sync.
class PublicProfile {
  const PublicProfile({
    required this.id,
    required this.displayName,
    this.photoURL,
    this.totalXP = 0,
    this.currentStreak = 0,
  });

  final String id;
  final String displayName;
  final String? photoURL;
  final int totalXP;
  final int currentStreak;

  factory PublicProfile.fromUser(UserModel user) {
    return PublicProfile(
      id: user.id,
      displayName: user.displayName,
      photoURL: user.photoURL,
      totalXP: user.totalXP,
      currentStreak: user.currentStreak,
    );
  }

  factory PublicProfile.fromJson(Map<String, dynamic> json) {
    return PublicProfile(
      id: json['id'] as String? ?? '',
      displayName: json['displayName'] as String? ?? '',
      photoURL: json['photoURL'] as String?,
      totalXP: (json['totalXP'] as num?)?.toInt() ?? 0,
      currentStreak: (json['currentStreak'] as num?)?.toInt() ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'displayName': displayName,
      // Lower-cased copy so friend search can do a case-insensitive
      // prefix range query on a single field.
      'displayNameLower': displayName.toLowerCase(),
      'photoURL': photoURL,
      'totalXP': totalXP,
      'currentStreak': currentStreak,
    };
  }
}
