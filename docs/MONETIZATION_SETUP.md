# Monetization Setup — إعداد تحقيق الدخل

> **OWNER DECISION 2026-12-26 — POST-V1 ONLY.** v1 launches fully
> free on Google Play (`AppConstants.monetizationEnabled=false`;
> RevenueCat code dormant, never configured). Everything in this
> file — store products, RevenueCat, bank payout, tax forms, Apple
> enrolment — is deferred until after Android traction/retention is
> proven. The only store item still needed for v1 is the Google Play
> Console account ($25 one-time + identity + closed testing).
### Sanad Lingo: step-by-step owner checklist (Google Play + Apple + RevenueCat)

> **Who this is for:** Dam, the solo owner. Follow the checkboxes in order.
> **Source of truth for pricing/IDs:** this file + `ANALYSIS.md` (26 Dec 2026).
> Where `docs/GLOBAL_MONETIZATION_ROADMAP.md` differs (it lists `$9.99/$59.99`
> and a product id `sanad_pro_annual`), **this file wins**: the implemented code
> contract is `$6.99/$39.99`, product ids `sanad_pro_monthly` / `sanad_pro_yearly`,
> and a 7-day trial on the **annual plan only**.
>
> ⚠️ Store fees, thresholds and forms change. Re-confirm every number on the
> official Google/Apple page at the moment you register. No income is guaranteed.

---

## 0. Who does what — مين يعمل إيه؟

| Tag | Meaning |
|---|---|
| 🔐 **OWNER-ONLY** | Only you can do it: identity, bank account, tax forms, accepting store agreements, paying fees, holding signing keys/passwords. Never share these with an agent or anyone else. |
| ✅ **AGENT-DONE** | Already implemented in code (see contract below). You only verify it. |
| 🤝 **OWNER + AGENT** | You click in the console; the agent prepares values/text and checks the result. |

### ✅ AGENT-DONE — the code contract (already implemented, do not rename)

- [ ] Billing via **RevenueCat** (`purchases_flutter`). Entitlement id: **`pro`**
- [ ] Product ids (exact, case-sensitive): **`sanad_pro_monthly`**, **`sanad_pro_yearly`**
- [ ] Gem consumables **`gems_500` / `gems_1200` / `gems_3000`** exist in code but are
      **disabled** until server-side granting exists (§5). Do not enable/sell them yet.
- [ ] API keys are injected at build time only:
      `--dart-define=REVENUECAT_ANDROID_API_KEY=...` and
      `--dart-define=REVENUECAT_IOS_API_KEY=...`
      These are RevenueCat **public SDK keys** (`goog_…` / `appl_…`) — safe in the app.
      **Never** put a RevenueCat *secret* key, a service-account JSON, or an Apple `.p8`
      key in the app, in git, or in a chat.
- [ ] **Without keys, billing shows "unavailable" and never grants Pro.** That is the
      safe default for dev builds — not a bug.
- [ ] Legal links are injected at build time:
      `--dart-define=PRIVACY_POLICY_URL=...`, `--dart-define=TERMS_URL=...`,
      `--dart-define=SUPPORT_EMAIL=...`
- [ ] **`firestore.rules`** in the repo root must be deployed to Firebase (§7) —
      the client must not be able to write its own subscription/gem fields.
- [ ] **Account deletion** is implemented in the app (required by both stores).

### The one rule about money — القاعدة الأساسية

You **cannot** put your own card-payment form inside the app for Pro or gems.
Digital goods sold in-app must go through Google Play Billing / Apple IAP
(Apple Guideline 3.1.1, Play Payments policy). Your bank account is only for
**receiving payouts** from Google/Apple after their commission (§8). You never
see or store users' card numbers.

---

## 1. Google Play Console — حساب جوجل بلاي

🔐 OWNER-ONLY unless marked otherwise.

- [ ] Create the Play Console developer account at play.google.com/console —
      **$25 one-time** registration fee, paid with your own card.
- [ ] Choose account type deliberately:
  - **Personal (individual):** simpler, but new personal accounts must pass a
    **closed-testing requirement before production** (currently: a closed test
    with at least **12 testers opted in for 14 continuous days** — confirm the
    exact current numbers in the console; the roadmap says 12–20 testers).
    Plan those ~2+ weeks into your launch date; recruit testers early.
  - **Organization:** needs a registered business (D-U-N-S etc.) but avoids the
    personal-account closed-testing gate. Only choose this if you really have
    the business registration.
- [ ] Complete **identity verification** (government ID + address, exactly as on
      your bank/tax documents). Mismatched names are the #1 cause of payout delays.
- [ ] Create the app entry (name, default language, app/game, free) and note the
      `applicationId` used by the build — it can never change after first upload.
- [ ] **Payments profile** (Settings → Payments profile): legal name, address,
      and the **bank payout account**:
  - Egypt is supported for developer/merchant registration. Payouts to Egypt
    are by **international wire in USD (or EUR)** — open/confirm a USD-capable
    account at your Egyptian bank and ask the bank for the exact SWIFT/IBAN
    details and any incoming-wire fees.
  - The bank account must be in the same country as the merchant registration.
  - **Payout threshold: $100** of payable balance. Payouts are normally
    initiated around the **15th of the month after** the month of sale, then
    take a few business days to land. Below $100, the balance rolls over.
- [ ] **Tax forms:** complete the tax interview in the payments profile.
      As a non-US individual you will normally file **W-8BEN** (for US-source
      income). Skipping it can trigger high backup withholding — do not skip.
      Google collects/remits VAT on sales to customers in Egypt; if you are not
      VAT-registered it may apply VAT to its own service fee.
- [ ] **Commission:** subscriptions are charged **15%** (auto-renewing
      subscriptions rate; in some 2026 markets shown as 10% + 5% billing fee =
      15% total). Confirm the rate shown for your account and enrol in the
      reduced-fee tier if the console asks you to opt in.
- [ ] 🤝 **Data Safety form** (App content): declare what the app collects —
      account info (Firebase Auth), app activity/analytics, purchase history via
      the store/RevenueCat, device identifiers — and that data is encrypted in
      transit, users can request deletion, etc. Answer to match the real app and
      the privacy policy (§7); a mismatch is a common rejection.
- [ ] 🤝 Complete the other App content declarations: content rating
      questionnaire, target audience (adults/young learners — do **not** target
      children), ads declaration (none, unless that changes), privacy policy URL.
- [ ] 🔐 **App signing / upload key custody:**
  - Enrol in **Play App Signing** (Google holds the final signing key).
  - The **upload keystore** (`.jks`) + its passwords are yours alone: back them
    up in two safe places (e.g. password manager + encrypted offline copy).
    `android/key.properties` and the `.jks` must stay out of git.
  - Losing the upload key means a reset process with Google support; leaking
    it means someone can upload as you. Treat it like a bank password.
  - Add the SHA-1/SHA-256 of both the upload key and the Play App Signing key
    to the Firebase project (needed for Google Sign-In etc.).

---

## 2. Apple Developer — حساب آبل

🔐 OWNER-ONLY unless marked otherwise. Android-first is fine: you can launch on
Play and do this section later — but products cannot sell on iOS until every
item here is done.

- [ ] Enrol in the **Apple Developer Program — $99/year** (developer.apple.com)
      with your own Apple ID and identity. It renews yearly; if it lapses, the
      app is removed from sale.
- [ ] In App Store Connect → Agreements, Tax, and Banking:
  - [ ] Accept the **Paid Apps Agreement** (the free-apps agreement is not enough).
  - [ ] Add the **bank account** for payouts.
  - [ ] Complete the **tax forms** Apple asks for (non-US developers are
        normally directed to a **W-8BEN**-type form). Banking is not processed
        until tax forms are in — **no agreement + banking + tax = no sales**,
        even if the app is approved.
  - [ ] **Egypt payout threshold: confirm in App Store Connect.** Egypt is not
        in Apple's published country/currency threshold table, so the threshold
        is expected to be **more than $40** — verify the exact amount and the
        payout currency / whether an Egyptian (EGP) account is accepted when you
        add the bank. Apple pays within ~45 days after the end of the fiscal
        month of sale, once the threshold is passed.
- [ ] Enrol in the **App Store Small Business Program** (proceeds ≤ $1M/year)
      to get **15% commission instead of 30%**. It is not automatic — apply in
      App Store Connect and wait for confirmation before assuming 15%.
      (Subscriptions also drop to 15% after a subscriber's first year, but the
      Small Business Program gets you 15% from day one.)
- [ ] 🤝 Create the app record; enable capabilities on the App ID:
      **In-App Purchase** (required), plus Push Notifications and
      **Sign in with Apple** if the app offers Google/third-party sign-in
      (Apple requires Sign in with Apple in that case).
- [ ] 🤝 Fill App Privacy ("privacy label") to match the Data Safety answers
      and the privacy policy; add privacy policy + support URLs.
- [ ] **Sandbox testers:** App Store Connect → Users and Access → Sandbox →
      create tester accounts (use email addresses you control that are *not*
      your real Apple ID). You will need them for §6. Never test purchases
      with your real account/card.
- [ ] Provide App Review a demo account + notes explaining Pro, the trial, and
      where Restore Purchases / Delete Account live (§7).

---

## 3. Store products — المنتجات والأسعار

🤝 OWNER + AGENT. Create the **same product ids in both stores**. IDs can never
be edited or reused after creation — copy them character-for-character.

| Product id | Type | Global (US) price | Egypt price | Trial |
|---|---|---|---|---|
| `sanad_pro_monthly` | Auto-renewing subscription, 1 month | **$6.99/mo** | **EGP 149/mo** | none |
| `sanad_pro_yearly` | Auto-renewing subscription, 1 year | **$39.99/yr** | **EGP 899/yr** | **7-day free trial** |
| `gems_500` / `gems_1200` / `gems_3000` | Consumable | — | — | **Do not create/enable yet** — disabled until server-side granting (§5) |

Regional pricing: use each store's price templates / per-country overrides so
MENA (and similar low-purchasing-power markets) land at roughly **0.3–0.5× the
US price**; set Egypt explicitly to EGP 149 / EGP 899 above, then review other
countries one by one. Never let the store just convert $6.99 at the exchange
rate for Egypt — that prices you out of your home market. Re-check regional
prices quarterly against exchange rates.

### Google Play (Monetize → Products → Subscriptions)

- [ ] Create subscription `sanad_pro_monthly` with a **base plan** (auto-renewing,
      1 month) priced per the table (set US price, then override Egypt + MENA).
      **No trial offer on monthly.**
- [ ] Create subscription `sanad_pro_yearly` with a **base plan** (auto-renewing,
      1 year), then add an **offer** on that base plan: **7-day free trial**
      (free-trial phase, then the yearly price), eligibility = new subscribers.
- [ ] Activate both base plans/offers (a draft product cannot be purchased).
- [ ] Enable **grace period / account hold** options for billing retry — failed
      renewals are common in the region; grace keeps paying users Pro while the
      store retries their payment method.

### Apple (App Store Connect → Subscriptions)

- [ ] Create **one subscription group** (e.g. `Sanad Pro`). Both products go in
      the **same group** so users can upgrade/downgrade between monthly and
      yearly instead of holding two subscriptions.
- [ ] Add `sanad_pro_monthly` (1 month) and `sanad_pro_yearly` (1 year) to the
      group; set the yearly as the higher service level (upgrade = immediate,
      downgrade = at next renewal).
- [ ] On `sanad_pro_yearly` only, add an **introductory offer: 7-day free trial**
      for new subscribers. No introductory offer on monthly.
- [ ] Set prices per territory (US $6.99/$39.99; Egypt EGP 149/EGP 899; MENA
      ≈0.3–0.5× US), add localized display names/descriptions (Arabic + English),
      and a review screenshot for each product.
- [ ] Submit the products for review **with the first app version** — first-time
      IAPs are reviewed together with the binary.

### Price-change rules — قواعد تغيير السعر

- [ ] Raising a price later: existing subscribers generally keep their old
      price (Apple: only with your consent settings / user consent above certain
      thresholds; Play: existing subscribers keep the old price for a period or
      until they resubscribe, depending on the options you pick). Read the
      console's summary screen before confirming — never assume.
- [ ] New prices apply to new subscribers immediately once approved/active.
- [ ] Don't change prices during a review or a launch week; change one variable
      at a time and watch trial→paid conversion.

---

## 4. RevenueCat — ربط RevenueCat

🤝 OWNER + AGENT. RevenueCat sits between the stores and the app: it verifies
receipts server-side, tracks renewals/cancels/refunds, and answers one
question for the app — "does this user have entitlement `pro`?"

- [ ] 🔐 Create the RevenueCat account/project (your email; enable 2FA).
      Free until $2,500/month tracked revenue, then 1% — confirm current pricing.
- [ ] Add the **Google Play app** (package name = `applicationId`) and the
      **App Store app** (bundle id) to the project.
- [ ] 🔐 Give RevenueCat store credentials (these are secrets — upload them only
      into RevenueCat's dashboard, never into the app/git/chat):
  - **Play:** a Google Cloud **service account** with Play Console permissions
    (view financial data / manage orders as RevenueCat's guide specifies);
    upload its JSON key to RevenueCat. Also set up Play **Real-time Developer
    Notifications** (Pub/Sub topic) pointing to RevenueCat, per its guide, so
    renewals/refunds arrive instantly.
  - **Apple:** an **In-App Purchase key** (`.p8` + Key ID + Issuer ID) from
    App Store Connect → Users and Access → Integrations; upload to RevenueCat.
    (The legacy app-specific shared secret is only needed if RevenueCat asks
    for it for older receipts.)
- [ ] **Import/create the products** in RevenueCat so both stores' products map
      to the same place: `sanad_pro_monthly`, `sanad_pro_yearly`.
- [ ] Create entitlement **`pro`** and attach **both** products to it.
- [ ] Create the **default offering** with two packages:
      **Monthly** (`$rc_monthly`) → `sanad_pro_monthly`,
      **Annual** (`$rc_annual`) → `sanad_pro_yearly`.
      The paywall reads prices/trial from this offering — if a package is
      missing, that plan simply won't sell.
- [ ] Copy the **public SDK API keys** (Project → API keys): Android key
      (`goog_…`) and iOS key (`appl_…`). These are the only RevenueCat keys
      that go into builds.
- [ ] **Test Store first:** before store products are approved, use RevenueCat's
      **Test Store** (its own test products/keys) to verify the paywall,
      purchase, restore and entitlement flow end-to-end in a debug build.
      Switch to the real store keys for store sandbox testing (§6) and release.
      Never ship a release build with Test Store keys.

### Build commands — أوامر البناء

Replace the `<...>` values. Keep the real values in your password manager /
CI secrets, not in git.

```bash
# Android release (AAB for Play)
flutter build appbundle --release \
  --dart-define=REVENUECAT_ANDROID_API_KEY=<goog_...public SDK key> \
  --dart-define=PRIVACY_POLICY_URL=https://<your-domain>/privacy \
  --dart-define=TERMS_URL=https://<your-domain>/terms \
  --dart-define=SUPPORT_EMAIL=<support@your-domain>

# iOS release (IPA for App Store / TestFlight)
flutter build ipa --release \
  --dart-define=REVENUECAT_IOS_API_KEY=<appl_...public SDK key> \
  --dart-define=PRIVACY_POLICY_URL=https://<your-domain>/privacy \
  --dart-define=TERMS_URL=https://<your-domain>/terms \
  --dart-define=SUPPORT_EMAIL=<support@your-domain>
```

- [ ] Verify: a build **without** the RevenueCat defines shows billing as
      unavailable and does **not** grant Pro (§6, last row).
- [ ] Bump `version:` in `pubspec.yaml` (`1.0.0+1` → next build number) for
      every store upload; stores reject reused build numbers.

---

## 5. Webhook → Firestore sync — مزامنة الاشتراك (الخطوة التالية)

> 🚧 **NOT yet implemented.** This Cloud Function is the next backend step.
> Until it exists, the app trusts RevenueCat's entitlement check at runtime
> (which is correct for granting Pro in-app), but Firestore has no server-side
> copy of subscription state, and **gems must stay disabled**.

Design to implement (🤝 agent builds, 🔐 owner owns the Firebase project/secrets):

- [ ] HTTPS Cloud Function (e.g. `revenueCatWebhook`) registered in RevenueCat
      → Project → Integrations → Webhooks.
- [ ] **Auth:** RevenueCat sends a shared secret in the `Authorization` header
      (configured in the dashboard). The function rejects any request whose
      header doesn't match the secret stored in Secret Manager / function
      config. The secret never goes in the app or git.
- [ ] **Identity:** the app sets RevenueCat `appUserID` = Firebase Auth UID, so
      `event.app_user_id` in the webhook *is* the Firestore user id. Events with
      an anonymous id (`$RCAnonymousID:…`) are logged and ignored for granting.
- [ ] **Write (Admin SDK only):** merge into `users/{uid}` a `subscription` map,
      e.g. `status` (`trial|active|cancelled_but_valid|grace|expired|refunded`),
      `productId`, `store`, `expiresAt`, `willRenew`, `originalTransactionId`,
      `updatedAt`. `firestore.rules` must make these fields **server-only**
      (client writes to them are rejected).
- [ ] **Events to handle:** `INITIAL_PURCHASE`, `RENEWAL`, `PRODUCT_CHANGE`,
      `CANCELLATION` (auto-renew off — access continues until `expiresAt`),
      `UNCANCELLATION`, `BILLING_ISSUE` (grace/retry), `EXPIRATION`,
      `REFUND`/`REVOCATION` (revoke immediately), `NON_RENEWING_PURCHASE`
      (future gems). Unknown event types: log and return 200.
- [ ] **Idempotency:** RevenueCat retries webhooks. Store each processed
      `event.id` (e.g. in `processedWebhookEvents/{eventId}`) and skip
      duplicates; make every write a merge of absolute state (not increments),
      so replays are harmless. Always return 200 quickly after a successful
      write; return 5xx only for transient failures you want retried.
- [ ] **Gem granting (only when enabling `gems_*`):** on a verified
      `NON_RENEWING_PURCHASE`, grant gems in a Firestore **transaction** keyed
      by the store **transaction id** (`processedTransactions/{transactionId}`):
      if the id already exists, grant nothing. The client never grants gems,
      and a refund event claws back / flags the balance per your policy.
- [ ] **Logging:** structured log per event — `event.id`, type, uid, product,
      store, `expiresAt`, outcome (applied/duplicate/ignored/error). No secrets,
      no full receipts in logs. Alert on repeated 5xx / auth failures.
- [ ] Test with RevenueCat's "send test event", then real sandbox purchases (§6),
      and confirm Firestore state matches the RevenueCat customer page.

---

## 6. Sandbox testing checklist — قائمة اختبار الشراء

🤝 OWNER + AGENT. Use Play **license testers** (internal/closed track) and
Apple **sandbox testers** (§2) — never real cards. Sandbox renewals run on an
accelerated clock (e.g. a month renews in minutes; a 7-day trial in minutes),
so expiry/renewal are testable the same day. Tick each row on **both** stores.

- [ ] **Trial start:** buy yearly → 7-day free trial shown before confirming,
      Pro unlocks, no charge; RevenueCat customer shows trial + entitlement `pro`.
- [ ] **Trial → paid:** let the trial convert → charge occurs, Pro continues,
      expiry extends by a year.
- [ ] **Monthly purchase:** buy monthly → charged immediately (no trial), Pro on.
- [ ] **Renewal:** let a subscription renew in sandbox → Pro uninterrupted,
      new expiry date.
- [ ] **Cancel but still valid:** cancel auto-renew → Pro **stays on** until the
      period ends; app shows expiry date, not instant lockout.
- [ ] **Grace / billing retry:** use the store's test payment-failure method →
      Pro stays on during grace, recovers when payment succeeds; if it never
      succeeds, Pro turns off at grace end.
- [ ] **Expiry:** let a cancelled subscription pass its expiry → Pro off,
      free tier intact, paywall offers resubscribe.
- [ ] **Refund:** refund the purchase in the store console → Pro revoked
      (RevenueCat reflects it; after §5, Firestore too).
- [ ] **Restore on second device:** install on another device, sign in with the
      same account/store account, tap **Restore Purchases** → Pro returns
      without paying again.
- [ ] **Upgrade/downgrade:** monthly → yearly (upgrade, takes effect per store
      rules) and yearly → monthly (downgrade at renewal); never double-charged
      for overlapping time, never two active subscriptions.
- [ ] **Prices shown correctly:** Egypt test account sees EGP 149 / EGP 899 and
      the trial terms; US account sees $6.99 / $39.99. Paywall shows total
      price, period, trial end and "cancel anytime in store settings".
- [ ] **Unavailable-billing build:** build **without** the RevenueCat
      `--dart-define` keys → paywall shows billing unavailable, no crash, and
      Pro is **never** granted.
- [ ] **Offline / airplane mode:** Pro state degrades gracefully (cached
      entitlement or free tier), no crash, no accidental grant.

---

## 7. Launch checklist — قائمة الإطلاق

🤝 OWNER + AGENT. All boxes before submitting for review / production.

- [ ] **Privacy policy + Terms pages published** at stable public HTTPS URLs
      (Arabic + English), and the same URLs are in: both store listings, the
      app (via `PRIVACY_POLICY_URL` / `TERMS_URL` defines), and Data Safety /
      App Privacy forms. No placeholder/dead links.
- [ ] **Support email** live and monitored (`SUPPORT_EMAIL` define + store
      listings). Expect refund/"how do I cancel" mail in week one; answer fast.
- [ ] **`firestore.rules` deployed** to the production Firebase project
      (`firebase deploy --only firestore:rules`) and verified: a signed-in
      client cannot write `subscription`/gem fields or another user's document.
- [ ] **Firebase config files** in place for production: `google-services.json`
      (Android) and `GoogleService-Info.plist` (iOS) from the production
      project; Auth providers enabled; release SHA fingerprints registered (§1).
- [ ] **Release signing:** Android AAB signed with the real upload key (not
      debug), Play App Signing enrolled, keystore backed up (§1); iOS build
      signed with the distribution certificate/profile.
- [ ] **Store listings in Arabic and English:** title, short/full description,
      screenshots showing real app screens (path map, quiz, streak, Pro),
      feature graphic (Play), icon. **Only advertise Pro features that actually
      work** in this build — unimplemented claims are a rejection and refund risk.
- [ ] **Account deletion** tested end-to-end in the release build (deletes Auth
      user + Firestore data; note in the flow that deleting the account does
      not cancel a store subscription — link to store subscription settings).
- [ ] Restore Purchases button visible on paywall + settings; "Manage
      subscription" opens store settings (no fake in-app cancel button).
- [ ] Sandbox checklist (§6) fully ticked on both stores with the **release**
      build configuration (real RevenueCat keys, not Test Store).
- [ ] Play: closed-testing requirement satisfied (personal accounts, §1),
      production rollout staged (e.g. 10% → 50% → 100%) with crash monitoring.
- [ ] Apple: TestFlight build tested; review notes + demo account provided;
      IAP products submitted with the binary (§3).
- [ ] RevenueCat dashboard sanity: offering is current/default, entitlement
      `pro` attached to both products, webhook (when §5 lands) receiving events.

---

## 8. Money flow summary — الفلوس بتمشي إزاي؟

```
User taps Subscribe
  → Google Play / Apple charges the user's own payment method
  → Store keeps its commission (plan on 15%: Play subscriptions;
    Apple Small Business Program — §1, §2) and handles VAT/sales tax
    on the sale, refunds, and chargebacks
  → Store accumulates your payable balance
  → Payout to YOUR bank account once the threshold is passed
    (Play: $100, ~15th of following month, USD wire to Egypt;
     Apple: >$40 — confirm, ~45 days after fiscal month end)
  → You reconcile payouts vs. RevenueCat/store reports monthly
```

- [ ] There is **no in-app card form** for digital goods and you never touch
      users' card data (§0). A future web/B2B offering outside the app is a
      separate decision under separate store rules — not part of this setup.
- [ ] Budget the fixed costs: Play **$25 once**, Apple **$99/year**,
      RevenueCat free → 1% after $2,500/mo tracked revenue. Everything else
      is commission on sales you actually make.
- [ ] **Egypt tax disclaimer:** store payouts are income. Egyptian income tax,
      possible VAT registration, e-invoicing, and commercial-registration
      obligations depend on your personal situation and are **not** covered by
      Google/Apple or by this document. Get a **local Egyptian accountant**
      before/at the first payout, keep payout statements and store reports,
      and file the stores' tax forms (W-8BEN etc.) correctly to avoid foreign
      withholding (§1, §2). This document is an operations checklist, not tax
      or legal advice.

---

### Quick reference — مرجع سريع

| Item | Value |
|---|---|
| Entitlement | `pro` |
| Products | `sanad_pro_monthly` ($6.99 / EGP 149, no trial) · `sanad_pro_yearly` ($39.99 / EGP 899, 7-day trial) |
| Gems (disabled) | `gems_500` · `gems_1200` · `gems_3000` — enable only after §5 |
| Build defines | `REVENUECAT_ANDROID_API_KEY` · `REVENUECAT_IOS_API_KEY` · `PRIVACY_POLICY_URL` · `TERMS_URL` · `SUPPORT_EMAIL` |
| Play | $25 once · 15% subs · $100 payout threshold · ~15th of next month |
| Apple | $99/yr · 15% with Small Business Program · >$40 threshold (confirm) |
| Next backend step | RevenueCat webhook → Cloud Function → Firestore (§5) |
