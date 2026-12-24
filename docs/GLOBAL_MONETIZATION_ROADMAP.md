# خارطة طريق الإطلاق والربح العالمي — Sanad Lingo
> **Global Launch & Monetization Playbook**

هذا الدليل العملي يغطي الخطوات التنفيذية لإطلاق تطبيق **Sanad Lingo** عالمياً على متجري **Google Play** و **App Store**، وتفعيل الاشتراكات عبر **RevenueCat**، وتأمين بيئة **Firebase Production**، وبناء استراتيجية تسعير ونمو فعّالة.

---

## 1. قائمة التحقق للنشر على المتاجر (App Store & Google Play Publishing Checklist)

### أ. متطلبات Google Play Console (Android)
1. **توقيع التطبيق (App Signing):**
   - إنشاء `upload-keystore.jks` وتكوين `android/key.properties` (تأكد من إضافته إلى `.gitignore`).
   - تفعيل **Play App Signing** في Google Play Console.
   - بناء الحزمة بصيغة AAB:
     ```bash
     flutter build appbundle --release
     ```
2. **إعدادات الهوية (Application ID & Versioning):**
   - التأكد من أن `applicationId` فريد في `android/app/build.gradle` (مثل `com.sanadlingo.app`).
   - تحديث `version: 1.0.0+1` في `pubspec.yaml` قبل كل إصدار.
3. **سياسة البيانات والأمان (Data Safety & Privacy Policy):**
   - نشر صفحة **Privacy Policy** و **Terms of Service** على رابط عام (HTTPS).
   - تعبئة نموذج **Data Safety** (الإفصاح عن Firebase Auth، Firestore، التحليلات، وعمليات الشراء).
   - توفير رابط/خيار **Delete Account** داخل التطبيق (إلزامي في Google Play و App Store).
4. **أصول المتجر (Store Listing & ASO):**
   - أيقونة التطبيق (512×512 PNG)، صورة الغلاف Feature Graphic (1024×500).
   - لقطات شاشة (Screenshots) باللغتين العربية والإنجليزية تُظهر: خريطة المسار، التحديات البرمجية، نظام الـ Streak، ووضع Pro.
   - اختبار مغلق (Closed Testing) مع 12–20 مختبراً لمدة 14 يوماً للحسابات الفردية الجديدة.

### ب. متطلبات Apple App Store Connect (iOS)
1. **الحساب والشهادات (Certificates & Provisioning):**
   - الاشتراك في **Apple Developer Program** (\$99/سنة).
   - إعداد `Bundle Identifier` وتفعيل Capabilities: **Sign in with Apple**، **In-App Purchase**، و **Push Notifications**.
2. **قواعد مراجعة Apple (App Review Guidelines):**
   - **إلزامية Sign in with Apple:** إذا وفّر التطبيق تسجيل الدخول عبر Google، يجب توفير Sign in with Apple.
   - **استعادة المشتريات (Restore Purchases):** وجود زر واضح لاستعادة الاشتراكات داخل شاشة الـ Paywall والإعدادات.
   - **حذف الحساب (Account Deletion):** خيار مباشر لحذف الحساب وبياناته من داخل التطبيق.
3. **البناء والرفع:**
   ```bash
   flutter build ipa --release
   ```
   ثم الرفع عبر **Xcode Organizer** أو **Transporter** وإجراء اختبار عبر **TestFlight** قبل الإرسال للمراجعة.

---

## 2. دليل دمج الاشتراكات (RevenueCat + Google Play Billing / StoreKit)

استخدام **RevenueCat** يوحّد إدارة الاشتراكات بين **Google Play Billing (Android)** و **StoreKit 2 (iOS)** مع Webhooks جاهزة وتقارير MRR/Churn دقيقة.

### الخطوة 1: إعداد المنتجات في المتاجر
أنشئ نفس الباقات في كل من Google Play Console و App Store Connect:
- `sanad_pro_monthly` — اشتراك شهري (مع فترة تجريبية 7 أيام Free Trial).
- `sanad_pro_annual` — اشتراك سنوي (خصم 40%–50% عن الشهري، وهو الخيار الأعلى تحويلاً).
- `sanad_pro_lifetime` *(اختياري)* — شراء لمرة واحدة (Non-Consumable).

### الخطوة 2: الربط مع RevenueCat
1. أنشئ مشروعاً في لوحة تحكم RevenueCat وأضف تطبيقي Android و iOS.
2. اربط **Google Play Service Account JSON** (مع صلاحيات Financial Data & Orders) و **App Store Connect Shared Secret / API Key**.
3. أنشئ **Entitlement** باسم `pro` واربط به المنتجات الثلاثة، ثم أنشئ **Offering** باسم `default`.

### الخطوة 3: الدمج في Flutter
1. أضف الحزمة إلى `pubspec.yaml`:
   ```yaml
   dependencies:
     purchases_flutter: ^8.0.0
   ```
2. التهيئة عند تشغيل التطبيق:
   ```dart
   await Purchases.configure(
     PurchasesConfiguration(Platform.isIOS ? iosApiKey : androidApiKey)
       ..appUserID = firebaseUid,
   );
   ```
3. التحقق من صلاحية المستخدم وتحديث `CloudSyncService` و `AnalyticsService`:
   - عند فتح شاشة الاشتراك: استدعِ `AnalyticsService().logPaywallViewed(source: 'home_banner')`.
   - عند نجاح الشراء: استدعِ `AnalyticsService().logPurchaseCompleted(...)` وقم بمزامنة `subscriptionTier: 'pro'` عبر `CloudSyncService`.
4. **Webhooks إلى Firestore:** فعّل RevenueCat Webhook نحو Cloud Function لتحديث حقل `subscriptionTier` في Firestore تلقائياً عند التجديد أو الإلغاء.

---

## 3. إعداد بيئة الإنتاج في Firebase (Firebase Production Setup)

### أ. Authentication (المصادقة)
- تفعيل **Email/Password**، **Google Sign-In**، و **Apple Sign-In**.
- تفعيل **Email Verification** للحسابات الجديدة.
- إضافة بصمات **SHA-1** و **SHA-256** الخاصة بمفتاح الإصدار (Release & Play App Signing) في إعدادات مشروع Firebase.

### ب. قواعد أمان Firestore (Firestore Security Rules)
استخدم قواعد صارمة تمنع تعديل بيانات المستخدمين الآخرين أو تزوير حالة الاشتراك من جهة العميل:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{userId} {
      allow read: if request.auth != null && request.auth.uid == userId;
      allow create: if request.auth != null && request.auth.uid == userId;
      // منع العميل من تعديل subscriptionTier مباشرة (يُحدَّث عبر Webhook/Admin SDK)
      allow update: if request.auth != null
        && request.auth.uid == userId
        && !request.resource.data.diff(resource.data).affectedKeys().hasAny(['subscriptionTier']);
    }

    match /courses/{courseId} {
      allow read: if true;
      allow write: if false; // إدارة المحتوى عبر Admin SDK فقط
    }

    match /leaderboard/{entryId} {
      allow read: if request.auth != null;
      allow write: if request.auth != null && request.auth.uid == entryId;
    }
  }
}
```

### ج. المراقبة والأخطاء (Crashlytics & Performance)
- إضافة `firebase_crashlytics` و `firebase_analytics` في مرحلة الإطلاق.
- ربط `FlutterError.onError` و `PlatformDispatcher.instance.onError` بـ Crashlytics.
- ربط `AnalyticsService().setBackend(...)` بـ Firebase Analytics أو PostHog لمتابعة قمع التحويل (Funnel):
  `lesson_started` → `lesson_completed` → `paywall_viewed` → `purchase_completed`.

---

## 4. استراتيجية التسعير والنمو (Pricing & Growth Strategy)

### أ. نموذج Freemium المتوازن
| الميزة | الخطة المجانية (Free) | خطة Pro |
| :--- | :--- | :--- |
| الدروس الأساسية | متاحة مع نظام القلوب (5 Hearts) | قلوب غير محدودة (Unlimited Hearts) |
| تحديات الكود (Code Lab) | محدود يومياً | غير محدود + تلميحات ذكية |
| الإعلانات | بدون إعلانات مزعجة (أو خفيفة) | خالٍ تماماً من الإعلانات |
| التعلّم بدون إنترنت | مزامنة أساسية | تنزيل المسارات بالكامل Offline |
| حماية السلسلة (Streak Freeze) | 1 شهرياً | 3 شهرياً تلقائياً |

### ب. التسعير المحلي حسب القوة الشرائية (Localized Pricing — PPP)
لتعظيم معدل التحويل عالمياً، لا تعتمد سعراً واحداً بالدولار للجميع؛ استخدم تسعيراً مخصصاً حسب المنطقة عبر Google Play و App Store:
- **الأسواق العالمية (US / EU / UK / Gulf Tier-1):**
  - شهري: \$9.99 | سنوي: \$59.99 (توفير 50%).
- **الشرق الأوسط وشمال أفريقيا (MENA — مصر، الأردن، المغرب، اليمن، إلخ):**
  - شهري: \$2.99 – \$4.99 | سنوي: \$19.99 – \$29.99.
- **أمريكا اللاتينية وجنوب آسيا (LATAM / India / SEA):**
  - شهري: \$3.49 – \$4.99 | سنوي: \$24.99 – \$29.99.

### ج. محركات النمو والاحتفاظ (Growth & Retention Loops)
1. **سلاسل الإحالة (Referral Streaks):**
   - "ادعُ صديقاً واحصل كل منكما على **7 أيام Pro مجاناً** + **Streak Freeze** عند إكماله أول درس."
2. **توقيت عرض الـ Paywall الذكي (Contextual Paywall):**
   - اعرض الـ Paywall في لحظات القيمة العالية (High-Intent Moments): بعد إكمال أول 3 دروس بنجاح، أو عند نفاد القلوب أثناء الحماس، وليس عند فتح التطبيق لأول مرة.
3. **إشعارات ذكية غير مزعجة (Smart Push Notifications):**
   - تذكير قبل انتهاء الـ Streak بساعتين، وملخص أسبوعي لتقدم المستخدم في لغات البرمجة.
4. **اختبارات A/B مستمرة:**
   - اختبر عبر RevenueCat Experiments: طول الفترة التجريبية (7 أيام مقابل 14 يوماً)، وتصميم شاشة الاشتراك، ونسبة الخصم على الباقة السنوية.
