import 'package:audioplayers/audioplayers.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../core/constants/app_constants.dart';

class AudioService {
  static final AudioService _instance = AudioService._internal();
  factory AudioService() => _instance;
  AudioService._internal();

  final AudioPlayer _player = AudioPlayer();
  bool _isSoundEnabled = true;

  Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();
    _isSoundEnabled = prefs.getBool(AppConstants.soundKey) ?? true;
  }

  void toggleSound(bool enabled) async {
    _isSoundEnabled = enabled;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(AppConstants.soundKey, enabled);
  }

  bool get isSoundEnabled => _isSoundEnabled;

  Future<void> playCorrect() async {
    if (!_isSoundEnabled) return;
    try {
      await _player.play(AssetSource('sounds/correct.wav'));
    } catch (e) {
      // Ignore audio errors silently
    }
  }

  Future<void> playWrong() async {
    if (!_isSoundEnabled) return;
    try {
      await _player.play(AssetSource('sounds/wrong.wav'));
    } catch (e) {
      // Ignore
    }
  }

  Future<void> playComplete() async {
    if (!_isSoundEnabled) return;
    try {
      await _player.play(AssetSource('sounds/complete.wav'));
    } catch (e) {
      // Ignore
    }
  }
}
