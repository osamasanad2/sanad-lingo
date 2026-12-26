import 'package:flutter/foundation.dart';

/// Release-mode gating for the local demo experience.
///
/// Local demo mode (sign-in without Firebase, sample leaderboard data)
/// exists only so the app can be developed and previewed before the
/// owner's Firebase project exists. It must never be reachable in a
/// release build: a release build without Firebase shows a clear
/// "service unavailable" state instead of silently accepting any
/// password or showing fake rankings.
abstract final class DemoMode {
  /// Whether local demo behaviour may be used at all.
  static bool allowed({
    bool isRelease = kReleaseMode,
    required bool firebaseAvailable,
  }) {
    return !isRelease && !firebaseAvailable;
  }

  /// Whether the backend is required but missing (release, no Firebase).
  static bool serviceUnavailable({
    bool isRelease = kReleaseMode,
    required bool firebaseAvailable,
  }) {
    return isRelease && !firebaseAvailable;
  }
}
