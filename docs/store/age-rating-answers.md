# Age Rating / Content Rating — questionnaire answer drafts


> **v1 FREE NOTE (2026-12-26):** v1 has no real-money purchases or
> subscriptions. Answer digital-purchases questions **No** for v1;
> the subscription answers below are post-v1 drafts only.
> Draft based on the app as of 2026-12-26. Answer the live
> questionnaires truthfully; if a feature changes (chat, UGC, ads,
> gem sales), redo this file first. Expected outcome: Play
> **Everyone / PEGI 3-equivalent** range and Apple **4+** (possibly
> higher only if a store treats social features differently — accept
> the rating the questionnaire produces, do not argue it down).

## Content facts (why these answers)

- Educational quiz content about programming. No violence, weapons,
  horror, sexual content, nudity, profanity, drugs, alcohol, tobacco.
- **No gambling and no simulated gambling.** Gems/XP/hearts are
  earned by learning and spent on in-app conveniences (e.g. heart
  refill, streak freeze). There is no wagering, no chance-based
  prize, no cash-out, nothing of monetary value can be won. Gem
  packs are hidden/not sold in the release build.
- **Social features, honestly:** friends list (add by display-name
  search) and a leaderboard. Other signed-in users see only display
  name, avatar, XP and streak. **No chat, no messaging, no comments,
  no user-generated content posting, no photo upload, no location
  sharing, no contact access.**
- Display names are user-chosen text visible to others — that is the
  one mild UGC surface. **[OWNER CONFIRM]** a profanity filter /
  report-or-block path for display names, or accept store questions
  about it. Recommended before launch: basic name filter + a support
  email route for reporting, documented in the review notes.
- Purchases: auto-renewing subscriptions via the stores (real-money
  IAP). No loot boxes, no random-reward purchases.
- No ads, no external web browsing inside the app (only store
  subscription management / legal links open externally).
- Not directed at children; account (email/password) required.
  **[OWNER CONFIRM]** minimum age to state in Terms (draft uses 13,
  or higher where local law requires).

---

## Google Play — Content rating questionnaire (IARC) draft

Category: **Education / Reference** (not a game category), then:

| Question theme | Answer |
|---|---|
| Violence (realistic/cartoon/fantasy), blood, weapons | No / None |
| Sexual content, nudity | No / None |
| Profanity / crude humour | No / None |
| Drugs, alcohol, tobacco references | No |
| Gambling, simulated gambling, real-money gaming | No |
| Horror / scary content | No |
| User-generated content / user interaction | **Yes — limited:** users can see other users' display names, avatars, XP and streaks (friends/leaderboard). No chat, no content posting. Answer the follow-ups exactly that way; if asked "can users communicate?", answer **No** (no messaging), and "can users share content/location?" **No**. |
| Shares user location with others | No |
| Digital purchases | Yes — subscriptions (declare in store listing / IAP section) |
| Ads | No |
| Unrestricted internet access / web browsing | No |

**Target audience & content section:** target age groups 13+ /
adults (do **not** select under-13 groups, do not enrol in Designed
for Families / Teacher Approved). "Is your app designed for
children?" → **No.**

---

## Apple — Age rating questionnaire draft

| Question theme | Answer |
|---|---|
| Cartoon/fantasy violence, realistic violence | None |
| Sexual content/nudity, mature/suggestive themes | None |
| Profanity/crude humour | None |
| Alcohol/tobacco/drug use or references | None |
| Horror/fear themes | None |
| Gambling (simulated or real) | None — gems are earned currency, not gambling |
| Contests / sweepstakes | None |
| Unrestricted web access | No |
| User-generated content | Limited: display name + avatar shown to other signed-in users; no posting, chat or uploads. If the questionnaire offers a UGC toggle, answer **Yes** and describe the limitation in review notes; do not claim "no UGC" while names are visible. |
| Made for Kids | **No** — do not join the Kids Category |

Expected: **4+**. If Apple assigns higher because of the social/
name-visibility answers, ship with that rating rather than changing
answers.

---

## Owner confirmations

- [ ] Minimum age decided and consistent across Terms, privacy
      policy, Play target audience and Apple rating.
- [ ] Display-name moderation: filter and/or report route decided.
- [ ] No new social/UGC/ads/gambling-like mechanics added since this
      draft (loot boxes, prize draws, chat) — any of those changes
      the answers and possibly the rating.
- [ ] Gem packs still not sold; if they ever are, re-check
      "simulated gambling" (still No if fixed-price currency with no
      chance element, but re-confirm) and IAP declarations.
