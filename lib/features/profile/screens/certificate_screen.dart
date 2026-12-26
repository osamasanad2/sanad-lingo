import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../core/theme/app_localizations.dart';

class CertificateScreen extends StatelessWidget {
  final String learnerName;
  final String courseName;
  final String completionDate;

  /// Locally generated completion record code (see
  /// generateCompletionCode). This is not an accredited or
  /// server-verified certificate; the UI labels it as such.
  final String certificateId;
  final String? scoreLabel;

  const CertificateScreen({
    super.key,
    this.learnerName = 'SanadLingo Learner',
    this.courseName = '',
    this.completionDate = '',
    this.certificateId = '',
    this.scoreLabel,
  });

  String _tr(BuildContext context, String key, String fallback) {
    final localizations = Localizations.of<AppLocalizations>(
      context,
      AppLocalizations,
    );
    if (localizations == null) {
      return fallback;
    }
    final translated = localizations.translate(key);
    return translated == key ? fallback : translated;
  }

  Future<void> _shareCertificate(BuildContext context) async {
    final shareText =
        'I completed the $courseName track on SanadLingo and passed '
        'its final exam!\n'
        'Learner: $learnerName\n'
        'Completed: $completionDate\n'
        '${scoreLabel == null ? '' : 'Final exam score: $scoreLabel\n'}'
        'Completion code: $certificateId';

    await Clipboard.setData(ClipboardData(text: shareText));
    if (!context.mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          '${_tr(context, 'share_certificate', 'Share Certificate')} — ID $certificateId copied!',
        ),
        behavior: SnackBarBehavior.floating,
        backgroundColor: const Color(0xFF58CC02),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final title = _tr(
      context,
      'course_certificate',
      'Course Completion Certificate',
    );
    final earnedLabel = _tr(
      context,
      'certificate_earned',
      'Certificate Earned!',
    );
    final shareLabel = _tr(context, 'share_certificate', 'Share Certificate');

    return Scaffold(
      backgroundColor: isDark
          ? const Color(0xFF0F172A)
          : const Color(0xFFF4F7FB),
      appBar: AppBar(
        title: Text(_tr(context, 'certificates', 'Certificates')),
        centerTitle: true,
        elevation: 0,
        backgroundColor: Colors.transparent,
        actions: [
          IconButton(
            tooltip: shareLabel,
            onPressed: () => _shareCertificate(context),
            icon: const Icon(Icons.share_rounded),
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
          child: Column(
            children: [
              // Celebration pill
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 8,
                ),
                decoration: BoxDecoration(
                  color: const Color(0xFF58CC02).withValues(alpha: 0.14),
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(
                    color: const Color(0xFF58CC02).withValues(alpha: 0.35),
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(
                      Icons.workspace_premium_rounded,
                      color: Color(0xFF58CC02),
                      size: 20,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      earnedLabel,
                      style: theme.textTheme.labelLarge?.copyWith(
                        color: const Color(0xFF58CC02),
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 20),

              // Main Certificate Card
              _CertificateCard(
                title: title,
                learnerName: learnerName,
                courseName: courseName,
                completionDate: completionDate,
                certificateId: certificateId,
                scoreLabel: scoreLabel,
                isDark: isDark,
              ),
              const SizedBox(height: 12),
              Text(
                _tr(
                  context,
                  'certificate_not_verified',
                  'In-app completion record. This is not an accredited '
                      'or server-verified certificate.',
                ),
                textAlign: TextAlign.center,
                style: theme.textTheme.bodySmall?.copyWith(
                  color: theme.colorScheme.onSurface.withValues(alpha: 0.6),
                ),
              ),
              const SizedBox(height: 24),

              // Action Buttons
              SizedBox(
                width: double.infinity,
                height: 54,
                child: ElevatedButton.icon(
                  onPressed: () => _shareCertificate(context),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF58CC02),
                    foregroundColor: Colors.white,
                    elevation: 2,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                  ),
                  icon: const Icon(Icons.ios_share_rounded),
                  label: Text(
                    shareLabel,
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              TextButton.icon(
                onPressed: () async {
                  await Clipboard.setData(ClipboardData(text: certificateId));
                  if (!context.mounted) return;
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('Certificate ID copied: $certificateId'),
                      behavior: SnackBarBehavior.floating,
                    ),
                  );
                },
                icon: const Icon(Icons.copy_rounded, size: 18),
                label: Text(
                  'ID: $certificateId',
                  style: const TextStyle(
                    fontFamily: 'IBM Plex Mono',
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _CertificateCard extends StatelessWidget {
  final String title;
  final String learnerName;
  final String courseName;
  final String completionDate;
  final String certificateId;
  final String? scoreLabel;
  final bool isDark;

  const _CertificateCard({
    required this.title,
    required this.learnerName,
    required this.courseName,
    required this.completionDate,
    required this.certificateId,
    this.scoreLabel,
    required this.isDark,
  });

  @override
  Widget build(BuildContext context) {
    final surfaceColor = isDark ? const Color(0xFF1E293B) : Colors.white;
    final primaryText = isDark ? Colors.white : const Color(0xFF0F172A);
    final secondaryText = isDark
        ? const Color(0xFF94A3B8)
        : const Color(0xFF475569);

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(24),
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFF58CC02), Color(0xFF1CB0F6), Color(0xFFFFC800)],
        ),
        boxShadow: [
          BoxShadow(
            color: const Color(
              0xFF58CC02,
            ).withValues(alpha: isDark ? 0.2 : 0.18),
            blurRadius: 24,
            offset: const Offset(0, 12),
          ),
        ],
      ),
      child: Container(
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(
          color: surfaceColor,
          borderRadius: BorderRadius.circular(20),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            // Top SanadLingo Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    Container(
                      width: 36,
                      height: 36,
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          colors: [Color(0xFF58CC02), Color(0xFF3FA300)],
                        ),
                        borderRadius: BorderRadius.circular(10),
                      ),
                      child: const Icon(
                        Icons.code_rounded,
                        color: Colors.white,
                        size: 20,
                      ),
                    ),
                    const SizedBox(width: 10),
                    Text(
                      'SanadLingo',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.w800,
                        color: primaryText,
                        letterSpacing: 0.3,
                      ),
                    ),
                  ],
                ),
                const _VerifiedBadge(),
              ],
            ),
            const SizedBox(height: 24),

            // Decorative divider
            Container(
              height: 1.5,
              width: double.infinity,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [
                    Colors.transparent,
                    const Color(0xFFFFC800).withValues(alpha: 0.7),
                    Colors.transparent,
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),

            Text(
              title.toUpperCase(),
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w800,
                letterSpacing: 2.0,
                color: Color(0xFF1CB0F6),
              ),
            ),
            const SizedBox(height: 16),

            Text(
              'THIS CERTIFIES THAT',
              style: TextStyle(
                fontSize: 11,
                fontWeight: FontWeight.w600,
                letterSpacing: 1.4,
                color: secondaryText,
              ),
            ),
            const SizedBox(height: 10),

            // Learner Name
            Text(
              learnerName,
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 28,
                fontWeight: FontWeight.w800,
                color: primaryText,
                height: 1.2,
              ),
            ),
            const SizedBox(height: 12),

            Text(
              'has successfully completed the coding track',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 13, color: secondaryText),
            ),
            const SizedBox(height: 14),

            // Course Name Pill
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 10),
              decoration: BoxDecoration(
                color: const Color(0xFF1CB0F6).withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: const Color(0xFF1CB0F6).withValues(alpha: 0.35),
                ),
              ),
              child: Text(
                courseName,
                textAlign: TextAlign.center,
                style: const TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.w800,
                  color: Color(0xFF1CB0F6),
                ),
              ),
            ),
            const SizedBox(height: 28),

            // Footer Metadata Row (Date + Certificate ID)
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: isDark
                    ? Colors.white.withValues(alpha: 0.04)
                    : const Color(0xFFF8FAFC),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: isDark
                      ? Colors.white.withValues(alpha: 0.08)
                      : const Color(0xFFE2E8F0),
                ),
              ),
              child: Row(
                children: [
                  Expanded(
                    child: _MetaItem(
                      label: 'COMPLETED',
                      value: completionDate,
                      primaryText: primaryText,
                      secondaryText: secondaryText,
                    ),
                  ),
                  Container(
                    width: 1,
                    height: 34,
                    color: isDark
                        ? Colors.white.withValues(alpha: 0.1)
                        : const Color(0xFFE2E8F0),
                  ),
                  if (scoreLabel != null) ...[
                    Expanded(
                      child: _MetaItem(
                        label: 'FINAL EXAM',
                        value: scoreLabel!,
                        primaryText: primaryText,
                        secondaryText: secondaryText,
                      ),
                    ),
                    Container(
                      width: 1,
                      height: 34,
                      color: isDark
                          ? Colors.white.withValues(alpha: 0.1)
                          : const Color(0xFFE2E8F0),
                    ),
                  ],
                  Expanded(
                    child: _MetaItem(
                      label: 'COMPLETION CODE',
                      value: certificateId,
                      primaryText: primaryText,
                      secondaryText: secondaryText,
                      isMonospace: true,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _VerifiedBadge extends StatelessWidget {
  const _VerifiedBadge();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [Color(0xFFFFC800), Color(0xFFFF9600)],
        ),
        borderRadius: BorderRadius.circular(999),
        boxShadow: [
          BoxShadow(
            color: const Color(0xFFFFC800).withValues(alpha: 0.35),
            blurRadius: 8,
            offset: const Offset(0, 3),
          ),
        ],
      ),
      child: const Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.verified_rounded, color: Colors.white, size: 16),
          SizedBox(width: 4),
          Text(
            'COMPLETION',
            style: TextStyle(
              color: Colors.white,
              fontSize: 11,
              fontWeight: FontWeight.w800,
              letterSpacing: 0.8,
            ),
          ),
        ],
      ),
    );
  }
}

class _MetaItem extends StatelessWidget {
  final String label;
  final String value;
  final Color primaryText;
  final Color secondaryText;
  final bool isMonospace;

  const _MetaItem({
    required this.label,
    required this.value,
    required this.primaryText,
    required this.secondaryText,
    this.isMonospace = false,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          Text(
            label,
            style: TextStyle(
              fontSize: 10,
              fontWeight: FontWeight.w700,
              letterSpacing: 1.0,
              color: secondaryText,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            value,
            textAlign: TextAlign.center,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w700,
              color: primaryText,
              fontFamily: isMonospace ? 'IBM Plex Mono' : null,
            ),
          ),
        ],
      ),
    );
  }
}
