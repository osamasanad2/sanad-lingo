import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../data/capstone_projects.dart';
import '../../../models/capstone_project_model.dart';
import '../../../models/enums.dart';
import '../../../services/capstone_progress_service.dart';

/// Detail screen for one track's capstone project brief.
///
/// The brief is free in v1 and never hard-locked: it is recommended
/// after the final exam, but any learner may open it at any time.
/// Checklist state is self-reported and persisted locally via
/// [CapstoneProgressService]; completing it grants no XP or
/// certificate.
class CapstoneProjectScreen extends StatefulWidget {
  final String courseId;
  final CapstoneProgressService? progressService;

  const CapstoneProjectScreen({
    super.key,
    required this.courseId,
    this.progressService,
  });

  @override
  State<CapstoneProjectScreen> createState() => _CapstoneProjectScreenState();
}

class _CapstoneProjectScreenState extends State<CapstoneProjectScreen> {
  late final CapstoneProgressService _progressService =
      widget.progressService ?? CapstoneProgressService();
  Set<String> _checked = {};
  bool _loading = true;

  CapstoneProject? get _project => CapstoneProjects.forCourse(widget.courseId);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final project = _project;
    if (project == null) {
      setState(() => _loading = false);
      return;
    }
    final checked = await _progressService.loadChecked(project.id);
    if (!mounted) return;
    setState(() {
      _checked = checked;
      _loading = false;
    });
  }

  Future<void> _toggle(
    CapstoneProject project,
    String itemId,
    bool checked,
  ) async {
    setState(() {
      _checked = {..._checked};
      if (checked) {
        _checked.add(itemId);
      } else {
        _checked.remove(itemId);
      }
    });
    try {
      await _progressService.setItemChecked(
        projectId: project.id,
        itemId: itemId,
        checked: checked,
      );
    } catch (_) {
      // Persistence failed: revert so the UI never claims progress
      // that was not saved.
      if (!mounted) return;
      setState(() {
        _checked = {..._checked};
        if (checked) {
          _checked.remove(itemId);
        } else {
          _checked.add(itemId);
        }
      });
    }
  }

  Future<void> _reset(CapstoneProject project) async {
    final localizations = AppLocalizations.of(context);
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppConstants.dialogBorderRadius),
        ),
        content: Text(
          localizations.translate('capstone_reset_confirm'),
          style: GoogleFonts.nunito(fontSize: 16),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(localizations.translate('cancel')),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            child: Text(localizations.translate('capstone_reset')),
          ),
        ],
      ),
    );
    if (confirmed != true || !mounted) return;
    await _progressService.clearProject(project.id);
    if (!mounted) return;
    setState(() => _checked = {});
  }

  String _difficultyKey(Difficulty difficulty) => switch (difficulty) {
    Difficulty.beginner => 'capstone_difficulty_beginner',
    Difficulty.intermediate => 'capstone_difficulty_intermediate',
    Difficulty.advanced => 'capstone_difficulty_advanced',
  };

  String _sectionKey(CapstoneSection section) => switch (section) {
    CapstoneSection.requirements => 'capstone_requirements',
    CapstoneSection.milestones => 'capstone_milestones',
    CapstoneSection.selfCheck => 'capstone_self_check',
  };

  @override
  Widget build(BuildContext context) {
    final localizations = AppLocalizations.of(context);
    final languageCode = Localizations.localeOf(context).languageCode;
    final project = _project;

    return Scaffold(
      backgroundColor: AppColors.surfaceLight,
      appBar: AppBar(
        title: Text(
          localizations.translate('capstone_project'),
          style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
        ),
      ),
      body: project == null
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(AppConstants.largePadding),
                child: Text(
                  localizations.translate('capstone_not_found'),
                  style: GoogleFonts.nunito(
                    fontSize: 16,
                    color: AppColors.textSecondaryLight,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
            )
          : _loading
          ? const Center(
              child: CircularProgressIndicator(color: AppColors.primary),
            )
          : _buildBrief(context, project, languageCode),
    );
  }

  Widget _buildBrief(
    BuildContext context,
    CapstoneProject project,
    String languageCode,
  ) {
    final localizations = AppLocalizations.of(context);
    final done = project.checkedCount(_checked);
    final total = project.checklistItemCount;
    final complete = project.isComplete(_checked);

    return ListView(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      children: [
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(AppConstants.defaultPadding),
          decoration: BoxDecoration(
            color: AppColors.primary.withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(
              AppConstants.defaultBorderRadius,
            ),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 44,
                    height: 44,
                    decoration: BoxDecoration(
                      color: AppColors.primary,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(
                      Icons.rocket_launch_rounded,
                      color: Colors.white,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      project.title.forLanguage(languageCode),
                      style: GoogleFonts.nunito(
                        fontSize: 20,
                        fontWeight: FontWeight.w800,
                        color: AppColors.textPrimaryLight,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Text(
                localizations.translate('capstone_goal'),
                style: GoogleFonts.nunito(
                  fontSize: 13,
                  fontWeight: FontWeight.w800,
                  color: AppColors.primaryDark,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                project.goal.forLanguage(languageCode),
                style: GoogleFonts.nunito(
                  fontSize: 15,
                  color: AppColors.textPrimaryLight,
                ),
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  Chip(
                    avatar: const Icon(Icons.signal_cellular_alt_rounded),
                    label: Text(
                      localizations.translate(
                        _difficultyKey(project.difficulty),
                      ),
                    ),
                  ),
                  Chip(
                    avatar: const Icon(Icons.schedule_rounded),
                    label: Text(
                      localizations.translate(
                        'capstone_estimated_hours',
                        params: {'hours': project.estimatedHours.toString()},
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(
                    Icons.school_rounded,
                    size: 18,
                    color: AppColors.textSecondaryLight,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      localizations.translate('capstone_recommended'),
                      style: GoogleFonts.nunito(
                        fontSize: 13,
                        color: AppColors.textSecondaryLight,
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Text(
          localizations.translate(
            'capstone_progress',
            params: {'done': done.toString(), 'total': total.toString()},
          ),
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w800,
            color: AppColors.textPrimaryLight,
          ),
        ),
        const SizedBox(height: 8),
        LinearProgressIndicator(
          value: project.progressFraction(_checked),
          color: AppColors.primary,
          backgroundColor: AppColors.dividerLight,
          minHeight: 10,
          borderRadius: BorderRadius.circular(5),
        ),
        if (complete) ...[
          const SizedBox(height: 16),
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(AppConstants.defaultPadding),
            decoration: BoxDecoration(
              color: AppColors.accent.withValues(alpha: 0.2),
              borderRadius: BorderRadius.circular(
                AppConstants.defaultBorderRadius,
              ),
            ),
            child: Row(
              children: [
                const Icon(
                  Icons.emoji_events_rounded,
                  color: AppColors.warning,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    localizations.translate('capstone_complete'),
                    style: GoogleFonts.nunito(
                      fontSize: 15,
                      fontWeight: FontWeight.w800,
                      color: AppColors.textPrimaryLight,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
        for (final section in CapstoneSection.values) ...[
          const SizedBox(height: 24),
          Text(
            localizations.translate(_sectionKey(section)),
            style: GoogleFonts.nunito(
              fontSize: 18,
              fontWeight: FontWeight.w800,
              color: AppColors.textPrimaryLight,
            ),
          ),
          const SizedBox(height: 8),
          Card(
            color: AppColors.cardLight,
            elevation: AppConstants.cardElevation,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(
                AppConstants.cardBorderRadius,
              ),
            ),
            child: Column(
              children: [
                for (var i = 0; i < project.itemsFor(section).length; i++) ...[
                  if (i > 0) const Divider(height: 1),
                  CheckboxListTile(
                    value: _checked.contains(
                      CapstoneProject.itemId(section, i),
                    ),
                    onChanged: (value) => _toggle(
                      project,
                      CapstoneProject.itemId(section, i),
                      value ?? false,
                    ),
                    controlAffinity: ListTileControlAffinity.leading,
                    activeColor: AppColors.primary,
                    title: Text(
                      project.itemsFor(section)[i].forLanguage(languageCode),
                      style: GoogleFonts.nunito(
                        fontSize: 15,
                        color: AppColors.textPrimaryLight,
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
        if (done > 0) ...[
          const SizedBox(height: 24),
          TextButton.icon(
            onPressed: () => _reset(project),
            icon: const Icon(Icons.restart_alt_rounded),
            label: Text(
              localizations.translate('capstone_reset'),
              style: GoogleFonts.nunito(fontWeight: FontWeight.w800),
            ),
          ),
        ],
        const SizedBox(height: 32),
      ],
    );
  }
}
