import 'enums.dart';

/// A piece of capstone-project copy in the two languages the project
/// briefs are authored in.
///
/// Project briefs are localized in English and Arabic only. Spanish
/// and French learners deliberately fall back to the English brief
/// (the surrounding UI chrome is translated in all four locales via
/// `assets/l10n/`); translating 16 full briefs into es/fr is a
/// follow-up content task, and showing the English brief is more
/// honest than machine-guessing a translation.
class LocalizedText {
  final String en;
  final String ar;

  const LocalizedText(this.en, this.ar);

  /// Returns the Arabic text for `ar`, English for every other
  /// language code (including the es/fr fallback described above).
  String forLanguage(String languageCode) => languageCode == 'ar' ? ar : en;
}

/// The three checkable sections of a capstone brief, in display order.
enum CapstoneSection { requirements, milestones, selfCheck }

/// One practical capstone project brief for a course track.
///
/// Capstones are built by the learner outside the app (in their own
/// editor/toolchain); the app only presents the brief and tracks a
/// self-reported checklist. They are free in v1 and recommended
/// after the final exam, but never hard-locked: a learner who wants
/// to peek early, or who already knows the language, may open the
/// brief at any time. No brief requires a backend, a paid service,
/// or publishing anything.
class CapstoneProject {
  final String id;
  final String courseId;
  final LocalizedText title;
  final LocalizedText goal;
  final List<LocalizedText> requirements;
  final List<LocalizedText> milestones;
  final List<LocalizedText> selfCheck;
  final int estimatedHours;
  final Difficulty difficulty;

  const CapstoneProject({
    required this.id,
    required this.courseId,
    required this.title,
    required this.goal,
    required this.requirements,
    required this.milestones,
    required this.selfCheck,
    required this.estimatedHours,
    required this.difficulty,
  });

  /// The items of [section], in brief order.
  List<LocalizedText> itemsFor(CapstoneSection section) => switch (section) {
    CapstoneSection.requirements => requirements,
    CapstoneSection.milestones => milestones,
    CapstoneSection.selfCheck => selfCheck,
  };

  /// Stable checklist id for one item, e.g. `requirements-0`.
  ///
  /// Ids are positional, so brief items must only ever be appended
  /// to, never reordered or removed, or saved checkmarks would point
  /// at different items.
  static String itemId(CapstoneSection section, int index) =>
      '${section.name}-$index';

  /// Every checklist item id in this brief.
  List<String> get checklistItemIds => [
    for (final section in CapstoneSection.values)
      for (var i = 0; i < itemsFor(section).length; i++) itemId(section, i),
  ];

  int get checklistItemCount => checklistItemIds.length;

  /// How many of this brief's items are in [checkedItemIds]. Unknown
  /// ids (e.g. from an older brief) are ignored, so progress can
  /// never exceed the brief's item count.
  int checkedCount(Set<String> checkedItemIds) =>
      checklistItemIds.where(checkedItemIds.contains).length;

  double progressFraction(Set<String> checkedItemIds) => checklistItemCount == 0
      ? 0
      : checkedCount(checkedItemIds) / checklistItemCount;

  bool isComplete(Set<String> checkedItemIds) =>
      checklistItemCount > 0 &&
      checkedCount(checkedItemIds) == checklistItemCount;
}
