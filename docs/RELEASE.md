# دليل إصدار SanadLingo — Release Guide


> **قرار المالك 2026-12-26 — v1 مجاني بالكامل:** الإطلاق الأول على
> Google Play فقط وبدون أي دفع/اشتراك/paywall
> (`monetizationEnabled=false` افتراضيًا). حساب Google Play Console
> ‏($25 مرة واحدة + تحقق هوية + اختبار مغلق) ما زال مطلوبًا لـv1.
> Apple ‏($99/سنة ويحتاج Mac) وRevenueCat والبنك/الضرائب مؤجلة لمرحلة
> ما بعد v1 بعد إثبات الاحتفاظ على Android. لا تبنِ v1 بـ
> `--dart-define=MONETIZATION_ENABLED=true`.
> الدليل العملي لبناء وتوقيع ونشر SanadLingo على Google Play وApp Store.
> الأسرار (keystore، كلمات المرور، شهادات Apple) عند **المالك فقط**، ولا تُرفع
> أبدًا إلى GitHub. ملفات الإعداد السرية محجوبة في `.gitignore` أصلًا، لكن
> التحقق قبل كل رفع مسؤوليتك: `git status` قبل أي commit.

## حقائق ثابتة عن المشروع — Project facts

| العنصر | القيمة |
|---|---|
| Android `applicationId` | `com.sanadlingo.sanad_lingo` |
| iOS Bundle ID | `com.sanadlingo.sanad_lingo` |
| اسم العرض iOS (`CFBundleDisplayName`) | `SanadLingo` |
| اسم العرض Android (`android:label`) | ما زال `sanad_lingo` — يُفضّل توحيده إلى `SanadLingo` قبل الإطلاق |
| iOS Deployment Target | iOS 15.5 (في `ios/Runner.xcodeproj/project.pbxproj`) |
| الإصدار الحالي | `version: 1.0.0+1` في `pubspec.yaml` |
| أيقونة iOS | مولّدة من `assets/images/app_icon.png` (1024×1024) بكل المقاسات القياسية |
| صورة الإطلاق iOS (`LaunchImage`) | ما زالت صورة Flutter الافتراضية — استبدلها قبل الإطلاق |

ملاحظات iOS مهمة:

- مشروع `ios/` مكتمل كهيكل (Runner، RunnerTests، workspace، storyboards،
  أيقونات)، لكن **بناء iOS مستحيل على Linux**: يحتاج Mac + Xcode. لم يُتحقق
  من بناء iOS فعليًا حتى الآن.
- قالب Flutter 3.50 يستخدم Swift Package Manager، فلا يوجد `Podfile` في
  المستودع. عند أول بناء على Mac قد يولّد Flutter ملف `ios/Podfile` إذا
  احتاجته إحدى الإضافات (Firebase/RevenueCat)؛ عندها راجع `Podfile` و
  `Podfile.lock` وارفعهما، بينما `ios/Pods/` محجوب في `.gitignore`.
- `GoogleService-Info.plist` غير موجود (ملف مالك). عند إنشاء مشروع Firebase:
  ضعه في `ios/Runner/` **وأضفه إلى هدف Runner داخل Xcode** (اسحبه إلى
  المشروع مع تفعيل Copy items وTarget Membership) — وجود الملف على القرص
  وحده لا يكفي. الملف محجوب في `.gitignore` ولا يُرفع.

## 1. رفع رقم الإصدار — Version bump

عدّل سطر `version` في `pubspec.yaml`:

```yaml
version: 1.0.0+1   # <versionName>+<versionCode / build number>
```

- الرقم قبل `+` هو اسم الإصدار الظاهر للمستخدم (`1.0.0` ثم `1.0.1`...).
- الرقم بعد `+` هو رقم البناء، ويجب أن **يزيد في كل رفع** للمتجرين ولا
  يتكرر أبدًا، حتى لو رُفض البناء السابق.
- حدّث أيضًا ملاحظات الإصدار (Release notes) في المتجرين.

## 2. Android: إنشاء مفتاح الرفع — Upload keystore

مرة واحدة فقط، على جهاز المالك، وخارج مجلد المستودع:

```bash
keytool -genkeypair -v \
  -keystore ~/sanadlingo-upload.jks \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -alias upload
```

- سيطلب `keytool` كلمة مرور للـkeystore وكلمة مرور للمفتاح وبيانات الاسم.
  احفظ كلمات المرور في مدير كلمات مرور (password manager)، لا في ملف نصي.
- صلاحية 10000 يوم (~27 سنة) مقصودة: يجب أن يعيش المفتاح طوال عمر التطبيق.

### ملف `android/key.properties`

أنشئ الملف محليًا (هو محجوب في `.gitignore` ولا يُرفع أبدًا):

```properties
storeFile=/absolute/path/to/sanadlingo-upload.jks
storePassword=<keystore password>
keyAlias=upload
keyPassword=<key password>
```

- يُفضّل مسار مطلق لـ`storeFile`؛ المسار النسبي يُحسب من `android/app/`.
- لا تضع كلمات مرور حقيقية في أي ملف آخر أو في هذا الدليل أو في سكربتات.

### سلوك التوقيع في هذا المشروع — Signing safety

- بناء Release **لا يرجع أبدًا إلى توقيع Debug**. إذا غاب
  `android/key.properties` أو نقصت حقوله أو لم يوجد ملف الـkeystore، يفشل
  بناء Release (`assembleRelease` / `bundleRelease` / أي مهمة تغليف Release)
  برسالة خطأ واضحة تشرح الإصلاح.
- بناء Debug/Profile و`flutter analyze` و`flutter test` تعمل بدون
  `key.properties` كالمعتاد.

### النسخ الاحتياطي — Backup (حرج)

- انسخ الـkeystore وكلمات المرور إلى مكانين آمنين على الأقل (مدير كلمات
  مرور + نسخة مشفرة خارج الجهاز). لا ترفعه إلى GitHub ولا ترسله بالبريد.
- **فقدان مفتاح توقيع التطبيق يعني عدم القدرة على تحديث التطبيق المنشور**
  واضطرارك لنشر تطبيق جديد بمعرّف مختلف وفقدان المستخدمين والتقييمات.
- مع Play App Signing (القسم التالي) يصبح ملفك «مفتاح رفع» (upload key)
  فقط، ويمكن طلب إعادة تعيينه من دعم Google Play عند فقانه، بينما يحتفظ
  Google بمفتاح توقيع التطبيق النهائي. هذا سبب إضافي للانضمام.

## 3. Google Play: الانضمام إلى Play App Signing

1. أنشئ التطبيق في Play Console بنفس `applicationId`:
   `com.sanadlingo.sanad_lingo`.
2. من **Release ← Setup ← App signing** فعّل Play App Signing (وهو
   الافتراضي للتطبيقات الجديدة): يولّد Google مفتاح توقيع التطبيق، وملف
   الـkeystore عندك يصبح مفتاح الرفع الذي توقّع به الـAAB المرفوع.
3. بعد أول رفع، انسخ بصمات الشهادة (SHA-1 وSHA-256) من صفحة App signing
   وأضفها إلى إعدادات تطبيق Android في Firebase (لازمة لخدمات مثل
   تسجيل الدخول بـGoogle وروابط التطبيق).
4. أكمل قبل الإطلاق: وصف المتجر (عربي/إنجليزي)، لقطات شاشة، أيقونة
   512×512، نموذج أمان البيانات (Data safety)، تصنيف المحتوى، سياسة
   الخصوصية، ثم اختبار مغلق (closed testing) قبل الإنتاج.

## 4. بناء Android للإصدار — Build commands

المفاتيح العامة لـRevenueCat وروابط القانون تُحقن وقت البناء بـ
`--dart-define` ولا توضع في الكود (التفاصيل في
`docs/MONETIZATION_SETUP.md`):

```bash
flutter pub get
flutter analyze
flutter test

# الحزمة التي تُرفع إلى Google Play
flutter build appbundle --release \
  --dart-define=REVENUECAT_ANDROID_API_KEY=<goog_... public SDK key> \
  --dart-define=PRIVACY_POLICY_URL=https://<your-domain>/privacy \
  --dart-define=TERMS_URL=https://<your-domain>/terms \
  --dart-define=SUPPORT_EMAIL=<support@your-domain>

# APK للتجربة على جهاز فقط (لا يُرفع إلى Play)
flutter build apk --release \
  --dart-define=REVENUECAT_ANDROID_API_KEY=<goog_... public SDK key> \
  --dart-define=PRIVACY_POLICY_URL=https://<your-domain>/privacy \
  --dart-define=TERMS_URL=https://<your-domain>/terms \
  --dart-define=SUPPORT_EMAIL=<support@your-domain>
```

تحقق من توقيع الـAAB قبل الرفع:

```bash
keytool -printcert -jarfile build/app/outputs/bundle/release/app-release.aab
```

يجب أن تظهر شهادة مفتاح الرفع الخاص بك، لا شهادة Debug
(`CN=Android Debug`).

## 5. iOS: التوقيع وTestFlight (على Mac فقط)

1. حساب Apple Developer مدفوع، ثم في App Store Connect أنشئ التطبيق
   بـBundle ID: `com.sanadlingo.sanad_lingo` والاسم `SanadLingo`.
2. سجّل الـApp ID نفسه في بوابة Apple Developer وفعّل القدرات اللازمة:
   In-App Purchase (للاشتراكات) وPush Notifications (لإشعارات Firebase
   Messaging، مع رفع مفتاح APNs إلى إعدادات Firebase).
3. ضع `GoogleService-Info.plist` في `ios/Runner/` وأضفه إلى هدف Runner
   في Xcode كما في الملاحظات أعلى الدليل.
4. افتح `ios/Runner.xcworkspace` (ليس `.xcodeproj`) في Xcode، وفي
   **Signing & Capabilities** فعّل Automatically manage signing واختر
   فريقك (Team). لا ترفع الشهادات أو ملفات provisioning إلى GitHub
   (محجوبة في `.gitignore`: `*.p12`، `*.mobileprovision`).
5. ابنِ وارفع إلى TestFlight:

```bash
flutter pub get
flutter build ipa --release \
  --dart-define=REVENUECAT_IOS_API_KEY=<appl_... public SDK key> \
  --dart-define=PRIVACY_POLICY_URL=https://<your-domain>/privacy \
  --dart-define=TERMS_URL=https://<your-domain>/terms \
  --dart-define=SUPPORT_EMAIL=<support@your-domain>
```

ثم ارفع `build/ios/ipa/*.ipa` بتطبيق Transporter أو من Xcode Organizer
(Product ← Archive ثم Distribute App ← App Store Connect).

6. في TestFlight جرّب مع مختبرين داخليين أولًا، واختبر دورة الاشتراك
   كاملة بحساب Sandbox: شراء، تجربة مجانية، إلغاء، استعادة مشتريات.
7. قبل الإرسال للمراجعة: نموذج خصوصية App Store، تصنيف العمر، لقطات
   شاشة لكل مقاس مطلوب، وصف عربي/إنجليزي، ورابط سياسة خصوصية يعمل.

## 6. قائمة تحقق قبل كل إصدار — Release checklist

- [ ] رقم الإصدار ورقم البناء محدّثان في `pubspec.yaml` ولا يتكرر رقم بناء
- [ ] `flutter analyze` بلا أخطاء و`flutter test` ناجحة
- [ ] `git status` نظيف من الأسرار: لا `key.properties` ولا keystore ولا
      `google-services.json` ولا `GoogleService-Info.plist`
- [ ] البناء بـ`--dart-define` الصحيحة لكل منصة (مفتاح RevenueCat الخاص بها)
- [ ] توقيع Android متحقق منه بشهادة مفتاح الرفع لا Debug
- [ ] تجربة فعلية على جهاز حقيقي: تسجيل، درس كامل، بوابة Pro، اشتراك،
      استعادة، حذف حساب
- [ ] ملاحظات إصدار مكتوبة، ومواد المتجر محدّثة عند الحاجة
- [ ] نسخة احتياطية حديثة من الـkeystore وكلمات المرور محفوظة عند المالك

## ما يحتفظ به المالك فقط — Owner-held secrets

| العنصر | أين يعيش |
|---|---|
| `sanadlingo-upload.jks` + كلمات مروره | جهاز المالك + نسخ احتياطية مشفرة |
| `android/key.properties` | محلي فقط، محجوب في `.gitignore` |
| `google-services.json` / `GoogleService-Info.plist` | محلي فقط، محجوبان في `.gitignore` |
| شهادات Apple وملفات provisioning | حساب Apple Developer / جهاز Mac المالك |
| مفاتيح RevenueCat العامة | تُحقن بـ`--dart-define` وقت البناء فقط |
