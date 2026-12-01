import 'package:flutter_test/flutter_test.dart';
import 'package:sanad_lingo/services/auth_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('local demo session persists and sign-out clears it', () async {
    SharedPreferences.setMockInitialValues({});
    final authService = AuthService();

    final signedInUser = await authService.signIn(
      email: 'demo@sanadlingo.app',
      password: 'local-demo',
    );

    expect(authService.isFirebaseAvailable, isFalse);
    expect(signedInUser?.email, 'demo@sanadlingo.app');

    final restoredAuthService = AuthService();
    expect((await restoredAuthService.loadCurrentUser())?.id, signedInUser?.id);

    await restoredAuthService.signOut();
    expect(await restoredAuthService.loadCurrentUser(), isNull);

    authService.dispose();
    restoredAuthService.dispose();
  });
}
