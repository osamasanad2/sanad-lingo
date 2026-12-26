/// Legal and support links shown in the app (paywall, settings, store
/// listings).
///
/// The real values are injected at build time with `--dart-define`, e.g.:
///
/// ```sh
/// flutter build appbundle --release \
///   --dart-define=PRIVACY_POLICY_URL=https://example.com/privacy \
///   --dart-define=TERMS_URL=https://example.com/terms \
///   --dart-define=SUPPORT_EMAIL=support@example.com
/// ```
///
/// IMPORTANT (owner action before store submission): the defaults below are
/// placeholders, not live pages. The owner must publish a real privacy
/// policy and terms of use at stable public HTTPS URLs (and monitor the
/// support mailbox), then pass those values via the dart-defines above.
/// The same URLs must be used in the App Store / Google Play listings and
/// in the App Privacy / Data Safety forms. Shipping with placeholder or
/// dead legal links is a common store-review rejection reason, so release
/// builds should assert [isConfigured] (or check it in CI) before upload.
class LegalConfig {
  LegalConfig._();

  static const String _placeholderPrivacyPolicyUrl =
      'https://sanadlingo.app/privacy';
  static const String _placeholderTermsUrl = 'https://sanadlingo.app/terms';
  static const String _placeholderSupportEmail = 'support@sanadlingo.app';

  /// Public privacy policy URL (`PRIVACY_POLICY_URL` dart-define).
  static const String privacyPolicyUrl = String.fromEnvironment(
    'PRIVACY_POLICY_URL',
    defaultValue: _placeholderPrivacyPolicyUrl,
  );

  /// Public terms of use URL (`TERMS_URL` dart-define).
  static const String termsUrl = String.fromEnvironment(
    'TERMS_URL',
    defaultValue: _placeholderTermsUrl,
  );

  /// Monitored support email address (`SUPPORT_EMAIL` dart-define).
  static const String supportEmail = String.fromEnvironment(
    'SUPPORT_EMAIL',
    defaultValue: _placeholderSupportEmail,
  );

  /// Whether real legal values were provided at build time.
  ///
  /// True only when all three dart-defines were supplied with non-empty
  /// values that differ from the built-in placeholders. A partially
  /// configured build (e.g. only the privacy URL set) reports `false` so
  /// the release checklist cannot pass by accident.
  static bool get isConfigured =>
      privacyPolicyUrl.isNotEmpty &&
      privacyPolicyUrl != _placeholderPrivacyPolicyUrl &&
      termsUrl.isNotEmpty &&
      termsUrl != _placeholderTermsUrl &&
      supportEmail.isNotEmpty &&
      supportEmail != _placeholderSupportEmail;
}
