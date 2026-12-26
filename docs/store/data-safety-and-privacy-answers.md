# Data Safety (Google Play) + App Privacy (Apple) — answer drafts


> **v1 FREE NOTE (2026-12-26):** with monetization disabled there is
> no purchase, no RevenueCat configuration and no purchase-history
> collection in v1. For the v1 Play submission answer purchase
> history / financial info as **not collected** and do not declare
> RevenueCat as a processor; the purchase rows below apply only to a
> later monetized build. Learning/analytics rows still apply when
> Firebase is configured.
> Draft based on the code as of 2026-12-26 (`lib/`, `firestore.rules`,
> `docs/MONETIZATION_SETUP.md`). Re-check against the final release
> build before submitting; the forms, the privacy policy and the real
> app must agree. Items marked **[OWNER CONFIRM]** need a decision or
> a console check only the owner can do.

## What the app actually collects (source of truth)

| Data | Where / why | Shared with |
|---|---|---|
| Email address + password (hashed by Firebase Auth) | Account creation/sign-in (email/password only) | Google (Firebase Auth) as processor |
| Display name, avatar/photo URL (if set) | Profile; shown to other signed-in users via `publicProfiles` | Other signed-in users (name, avatar, XP, streak only); Google (Firestore) |
| Learning progress: XP, crowns, streaks, hearts, gems, enrolled courses, lesson completion, friends list | Core app function, saved in Firestore `users/{uid}` | Google (Firestore) |
| Public profile: display name (+lowercase copy), photo URL, total XP, current streak | Friend search, friends list, leaderboard (`publicProfiles/{uid}`) | Other signed-in users; Google (Firestore) |
| Firebase UID | Account identifier; also set as Firebase Analytics user ID and RevenueCat app user ID | Google (Firebase), RevenueCat |
| App activity / analytics events: lesson started/completed, code challenge, language changed, paywall viewed, purchase started/completed/cancelled/failed, trial started, restore, billing unavailable, free-gate hit (+ course/lesson/product ids, XP, accuracy, duration) | Firebase Analytics, only when Firebase is configured; no backend in demo/local mode | Google (Firebase Analytics) |
| Purchase/subscription history: product id, trial/active/expired state, expiry, store transaction identifiers | RevenueCat entitlement check (`pro`); stores process payment | RevenueCat, Google Play / Apple |
| Device/app identifiers collected automatically by Firebase Analytics / RevenueCat SDKs (e.g. app instance ID, device model, OS, app version, IP-derived coarse region) | SDK operation, analytics, fraud prevention | Google, RevenueCat |

**Not collected:** location, contacts, photos/files from device,
microphone/camera, health data, financial/card data (stores handle
payment; the app never sees card numbers), messages/chat content,
advertising ID for ads. **No ads. No data sold. No tracking for
advertising.**

Notes / discrepancies to resolve before submitting:

- `firebase_messaging` and `firebase_storage` are in `pubspec.yaml`
  but unused in `lib/` (no FCM token, no uploads found 2026-12-26).
  **[OWNER CONFIRM]** remove the unused dependencies, or if push
  notifications ship, add the FCM token to both forms + policy.
- Avatar is a `photoURL` string; there is no in-app photo upload in
  the current code. If upload is added, declare Photos.
- Leaderboard "league" is in the private user document; the public
  profile exposes only name/avatar/XP/streak (verified in
  `lib/models/public_profile_model.dart` + `firestore.rules`).
- Crash reporting: no Crashlytics in the code. If added, declare
  crash logs/diagnostics on both forms.

---

## Google Play — Data Safety form (draft answers)

**Does your app collect or share any of the required user data types?**
Yes.

**Is all user data encrypted in transit?** Yes (HTTPS/TLS to
Firebase, RevenueCat and the stores).

**Do you provide a way for users to request that their data is
deleted?** Yes — in-app account deletion (Profile → Settings →
Delete Account) deletes the Auth account and Firestore data
(`users/{uid}` + `publicProfiles/{uid}`); also by email request to
[OWNER: support email]. Note: store/RevenueCat transaction records
are retained by Google/RevenueCat under their policies.

**Data types — for each: Collected = Yes, Shared = as noted,
Processed ephemerally = No, Required = Yes (account is required to
use the app), purposes as noted.**

| Play data type | Collected | Shared* | Purposes |
|---|---|---|---|
| Personal info → Email address | Yes | No | Account management, App functionality |
| Personal info → Name (display name) | Yes | Yes — visible to other signed-in users (friends/leaderboard) | App functionality, Account management |
| Personal info → User IDs (Firebase UID / RevenueCat app user ID) | Yes | No | Account management, App functionality, Analytics |
| App activity → App interactions (lessons, sessions, quests, gates) | Yes | No | Analytics, App functionality |
| App activity → In-app search history | No (friend search by name is a query, not stored search history) **[OWNER CONFIRM no search logging is added]** | — | — |
| Financial info → Purchase history | Yes (via RevenueCat/store) | No | App functionality (entitlement), Account management |
| Financial info → Payment info | **No** — Play Billing handles payment | — | — |
| Device or other IDs | Yes (Firebase app instance ID, RevenueCat identifiers) | No | Analytics, App functionality, Fraud prevention/security |
| Location (precise/approximate) | No | — | — |
| Contacts, Photos/videos, Files, Audio, Calendar, Health, Messages, Web browsing | No | — | — |
| App info & performance → Crash logs / Diagnostics | No (no Crashlytics) **[OWNER CONFIRM final build]** | — | — |

\* "Shared" in Play's definition means transferred to a third party
for their own use; processors (Google Firebase, RevenueCat) acting
on our behalf are generally declared as collection, not sharing.
Display name/avatar/XP/streak are visible to other users, so declare
Name as shared/visible accordingly and be consistent with the
privacy policy. **[OWNER CONFIRM]** final interpretation in the
console help text at submission time.

**Ads declaration:** App contains no ads.
**Target audience:** adults / general audience, **not** designed for
children (see age-rating answers). Do not enrol in Designed for
Families.

---

## Apple — App Privacy ("privacy label") draft answers

**Data used to track you:** None. (No advertising, no cross-app/site
tracking, no data brokers. Do not add an ATT prompt.)

**Data linked to the user** (all linked via account/Firebase UID):

| Apple category | Data | Purposes |
|---|---|---|
| Contact Info | Email address; Name (display name) | App Functionality, Account management |
| Identifiers | User ID (Firebase UID, RevenueCat app user ID); Device ID (Firebase app instance ID) **[OWNER CONFIRM exact SDK identifiers in final build]** | App Functionality, Analytics |
| Usage Data | Product interaction (lesson/paywall/purchase-funnel events) | Analytics, App Functionality |
| Purchases | Purchase history (subscription state via RevenueCat/StoreKit) | App Functionality |
| User Content | Other user content: learning progress, XP/streak/crowns, friends list, public profile (name/avatar/XP/streak) | App Functionality |
| Diagnostics | None currently **[OWNER CONFIRM no crash SDK added]** | — |

**Data not linked to the user:** None declared (analytics events are
associated with the Firebase UID via `setUserId`, so they are linked
— do not declare them as unlinked).

**Not collected:** location, contacts, photos, audio, health,
financial/payment info (Apple processes payment), browsing history,
search history, sensitive info.

**Privacy policy URL:** [OWNER: hosted privacy-policy URL] — must be
live before submission, same URL as in-app and in Play.

---

## Owner confirmations checklist

- [ ] Final release build SDK list matches this file (messaging/
      storage removed or declared; no new analytics/crash/ad SDKs).
- [ ] Firebase project configured with the same data flows; Analytics
      data-retention setting chosen in the Firebase console.
- [ ] RevenueCat project: app user ID = Firebase UID (as designed);
      no extra user attributes (email/name) sent to RevenueCat unless
      declared here and in the policy. **[OWNER CONFIRM]**
- [ ] Account-deletion path works end-to-end in the release build,
      including `publicProfiles`; support email monitored for deletion
      requests.
- [ ] Privacy policy hosted at a stable public HTTPS URL; URLs in
      both stores + in-app `--dart-define` values match.
- [ ] If anything above changes (push, photo upload, crash reports,
      ads, gem packs), update this file, both forms and the policy
      **before** shipping that build.
