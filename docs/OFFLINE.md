# Offline behaviour — what actually works without network

Verified in code on 2026-12-26 (Phase 5). Do not advertise beyond
this document.

## Works fully offline (after first sign-in)

- **All learning content.** Every course (`course.json`) and mastery
  question bank (`mastery_questions.json`, 1,060 questions/track)
  ships as a bundled asset and is loaded via `rootBundle`
  (`CourseDataService`). No download step exists or is needed.
- **Lessons, mastery sessions, checkpoints, final exam, and
  spaced-repetition review.** Session sampling, gating, scoring and
  scheduling are local computation.
- **Progress.** Completed lessons, crowns, best accuracy, checkpoint
  passes, final-exam results and review state persist locally
  (SharedPreferences / local user record). Cloud sync queues progress
  updates offline and flushes them when connectivity returns
  (`CloudSyncService`); a failed sync never blocks a lesson.
- **Fonts, icons, sounds, localization.** Nunito and IBM Plex Mono
  are bundled assets; `GoogleFonts.config.allowRuntimeFetching` is
  disabled in `main.dart` so the app never fetches fonts at runtime.
  Language icons are bundled SVGs; UI strings are bundled JSON.

## Needs network

- **First sign-in / account creation** and password reset
  (Firebase Auth). An existing session persists locally.
- **Friends, friend search, leaderboard** (Firestore
  `publicProfiles`).
- **Purchases and restore** (store billing via RevenueCat). An
  already-active Pro entitlement is cached by the RevenueCat SDK and
  degrades gracefully offline; new purchases need the store.
- **Analytics dispatch** (events are only sent when Firebase is
  available; nothing blocks on them).
- **Profile photos** (`NetworkImage` for `photoURL`); a missing photo
  falls back to initials. This is cosmetic, not in the learning path.

## Honest marketing line

"Lessons and practice work offline after sign-in" is accurate.
"Full offline mode / download tracks" is not a separate feature —
there is nothing to download, and social/billing features still need
a connection. Store copy should use the first phrasing only.
