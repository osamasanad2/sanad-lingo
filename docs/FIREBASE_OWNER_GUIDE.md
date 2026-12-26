# دليل المالك لإعداد Firebase — Firebase Owner Guide

> **لمن هذا الدليل؟** لمالك SanadLingo (غير المتخصص تقنيًا). اتبع الخطوات
> بالترتيب، خطوة خطوة، ولا تقفز أي خطوة. الوقت المتوقع: ٢٠–٤٠ دقيقة.
> كل ما هنا على الخطة المجانية **Spark** — لا بطاقة دفع، ولا ترقية إلى
> **Blaze** الآن.
>
> **قرار الإصدار الأول (v1):** Android أولًا ومجاني بالكامل. إعداد iOS
> وCloud Functions وتحقيق الدخل مؤجلة لما بعد v1 (انظر `docs/RELEASE.md`
> و`docs/MONETIZATION_SETUP.md`).
>
> أسماء القوائم في Firebase Console قد تختلف قليلًا مع تحديثات Google
> (مثلًا **Build** مقابل **Security** لقسم Authentication) — ابحث عن
> الاسم نفسه تقريبًا. تم التحقق من حقائق المشروع أدناه من الكود بتاريخ
> 2026-12-26.

## حقائق ثابتة عن المشروع — انسخها كما هي

| العنصر | القيمة |
|---|---|
| Android package name (`applicationId`) | `com.sanadlingo.sanad_lingo` |
| iOS Bundle ID (لاحقًا فقط) | `com.sanadlingo.sanad_lingo` |
| مكان ملف إعداد Android | `android/app/google-services.json` |
| مكان ملف إعداد iOS (لاحقًا فقط) | `ios/Runner/GoogleService-Info.plist` |
| طريقة تسجيل الدخول في الكود | البريد وكلمة المرور فقط (Email/Password) |
| قواعد Firestore الجاهزة في المشروع | `firestore.rules` في جذر المشروع |
| فهارس Firestore | `firestore.indexes.json` (فارغة حاليًا — هذا طبيعي) |
| ملف ربط Firebase CLI | `firebase.json` في جذر المشروع (موجود، لا تنشئه من جديد) |

ملاحظات مهمة قبل أن تبدأ:

- 🔐 **أنت وحدك** تنفّذ خطوات هذا الدليل بحساب Google الخاص بك. لا ترسل
  كلمة مرور حساب Google أو أي رمز تحقق لأي شخص أو وكيل (agent) أبدًا.
- استخدم حساب Google الذي تنوي الاحتفاظ به على المدى الطويل لإدارة
  التطبيق (يُفضّل نفس حساب Google Play Console إن أمكن)، لأن مشروع
  Firebase وبيانات المستخدمين سيعيشان تحت هذا الحساب.
- التطبيق مهيأ أصلًا في الكود: `lib/main.dart` يستدعي
  `Firebase.initializeApp()`، وحزم `firebase_core` و`firebase_auth`
  و`cloud_firestore` و`firebase_analytics` موجودة في `pubspec.yaml`.
  مهمتك أنت: إنشاء المشروع في Console، ووضع ملف الإعداد، وتفعيل
  الخدمتين، ونشر القواعد. لا تعدّل أي كود.

---

## ١. إنشاء مشروع Firebase على خطة Spark المجانية

- [ ] افتح <https://console.firebase.google.com> وسجّل الدخول بحساب
      Google الخاص بك.
- [ ] اضغط زر إنشاء مشروع جديد (**Create a project** / **Add project** —
      الصياغة قد تختلف).
- [ ] في خانة اسم المشروع اكتب: `SanadLingo`
      - هذا اسم عرض فقط. أسفله سيظهر **Project ID** مولّد تلقائيًا
        (مثل `sanadlingo-xxxxx`) وهو معرّف فريد عالميًا لا يمكن تغييره
        بعد الإنشاء. يمكنك قبوله كما هو، أو تعديله قبل الإنشاء إلى شيء
        مثل `sanadlingo-prod` إن كان متاحًا. لا تُطل التفكير هنا —
        المهم أن **تنسخ الـ Project ID النهائي** لأنك سترسله للوكيل في
        النهاية (القسم ٥).
- [ ] اضغط **Continue**، ووافق على شروط Firebase إن ظهرت، ثم **Continue**.
- [ ] إن ظهر خيار **AI assistance** فهو اختياري تمامًا ولا يؤثر على
      التطبيق؛ فعّله أو عطّله كما تريد.
- [ ] **Google Analytics — التوصية: فعّله (Enable).**
      - لماذا؟ الكود يستخدم `firebase_analytics` أصلًا لقياس رحلة
        المستخدم (إكمال الدروس، نقاط التوقف، إلخ). بدون تفعيل Analytics
        في المشروع لن تصلك هذه التقارير. الخدمة مجانية.
      - إن عطّلته: تسجيل الدخول وFirestore سيعملان بشكل طبيعي، لكن بلا
        تقارير Analytics. يمكن تفعيله لاحقًا من إعدادات المشروع، لكن
        بيانات الفترة السابقة لن تُجمع بأثر رجعي.
      - إن فعّلته: اختر إنشاء حساب Google Analytics جديدًا (أو حسابك
        الحالي إن وجد)، واختر موقع التقارير **Egypt (مصر)** والمنطقة
        الزمنية والعملة المناسبة، ثم وافق على شروط Google Analytics
        واترك إعدادات مشاركة البيانات كما هي أو راجعها حسب رغبتك.
      - تنبيه للخصوصية: ما دامت Analytics مفعّلة، يجب أن تذكرها سياسة
        الخصوصية ونموذج أمان البيانات (Data safety) في Google Play —
        الوكيل يساعدك في صياغتها قبل الإطلاق.
- [ ] اضغط **Create project** وانتظر حتى ينتهي الإنشاء، ثم **Continue**.
- [ ] تأكد أنك على الخطة المجانية: أسفل القائمة الجانبية يجب أن ترى
      **Spark**. لا تضغط **Upgrade** ولا تربط أي حساب فوترة (Billing)
      الآن — Spark لا يحتاج بطاقة دفع أصلًا، وإذا طلب منك Console
      بطاقة في أي خطوة فأنت في المكان الخطأ: توقف واسأل الوكيل.

## ٢. إضافة تطبيق Android وتنزيل ملف الإعداد

- [ ] من صفحة **Project overview** اضغط **Add app** ثم أيقونة
      **Android** (أو: أيقونة الترس ⚙️ ← **Project settings** ← قسم
      **Your apps** ← **Add app** ← **Android**).
- [ ] في خانة **Android package name** الصق القيمة التالية حرفيًا،
      وانتبه للشرطة السفلية `_` في آخرها:

      ```
      com.sanadlingo.sanad_lingo
      ```

      خطأ حرف واحد هنا يعني أن التطبيق لن يتصل بالمشروع. لا تخترع اسمًا
      آخر ولا تستخدم اسمًا من أي شرح على الإنترنت.
- [ ] خانة **App nickname** اختيارية: اكتب `SanadLingo Android`.
- [ ] خانة **Debug signing certificate SHA-1** اختيارية: **اتركها فارغة
      الآن**. تسجيل الدخول بالبريد وكلمة المرور لا يحتاجها. ستُضاف
      بصمات SHA-1/SHA-256 لاحقًا عند الحاجة (مثل تسجيل دخول Google أو
      بعد أول رفع على Google Play — انظر `docs/RELEASE.md`).
- [ ] اضغط **Register app**.
- [ ] اضغط **Download google-services.json** لتنزيل ملف الإعداد.
      تأكد أن اسم الملف المنزّل هو بالضبط `google-services.json` —
      بدون أي إضافات مثل `google-services (1).json` أو
      `google-services (2).json`. إن وُجدت إضافة، أعد تسميته أو احذف
      النسخ القديمة ونزّله من جديد.
- [ ] ضع الملف في هذا المكان بالضبط داخل مجلد المشروع:

      ```
      android/app/google-services.json
      ```

      أي داخل مجلد `android/app/` بجانب ملف `build.gradle.kts`.
      **ليس** في جذر المشروع، و**ليس** في `android/` مباشرة، و**ليس**
      في `android/app/src/main/`.
- [ ] بقية خطوات Console (إضافة Firebase SDK وتعديل ملفات Gradle)
      **تخطَّها**: اضغط **Next** ثم **Continue to console**. الحزم موجودة
      أصلًا في المشروع، ولا تنفّذ أي مقتطفات كود يعرضها Console بنفسك.
      - ⚠️ ملاحظة للوكيل (ليست مهمتك): عند فحص المشروع بتاريخ
        2026-12-26 لم تكن إضافة `com.google.gms.google-services` في
        Gradle مفعّلة بعد في `android/settings.gradle.kts` /
        `android/app/build.gradle.kts`، وهي اللازمة لقراءة
        `google-services.json` وقت البناء. الوكيل يضيفها ويتحقق منها
        قبل أول بناء Release — وضعك الملف في مكانه هو خطوتك أنت،
        والباقي على الوكيل.
- [ ] **لا ترفع الملف إلى GitHub أبدًا (Never commit).** تم التحقق:
      ملف `.gitignore` في المشروع يحتوي أصلًا على السطرين
      `**/google-services.json` و`**/GoogleService-Info.plist`، أي أن
      Git يتجاهلهما تلقائيًا أينما وُضعا. مع ذلك، قبل أي commit نفّذ
      `git status` وتأكد أن `google-services.json` **لا يظهر** في
      القائمة؛ إن ظهر، توقف ولا ترفع شيئًا وأخبر الوكيل.
- [ ] إن احتجت الملف مرة أخرى لاحقًا: ⚙️ **Project settings** ←
      **Your apps** ← تطبيق Android ← زر التنزيل بجانب
      `google-services.json`.

### iOS — اختياري، لاحقًا فقط

إصدار v1 على Android فقط، فتخطَّ هذا الجزء الآن. عندما يحين وقت iOS:

- [ ] **Add app** ← **iOS**، وفي خانة **iOS bundle ID** الصق:
      `com.sanadlingo.sanad_lingo` (خانة App Store ID اتركها فارغة).
- [ ] نزّل `GoogleService-Info.plist` وضعه في `ios/Runner/`.
- [ ] على جهاز Mac، افتح المشروع في Xcode واسحب الملف إلى مجلد
      **Runner** مع تفعيل **Copy items if needed** وإضافة الملف إلى
      هدف **Runner** (Target Membership) — وجود الملف على القرص وحده
      لا يكفي (انظر `docs/RELEASE.md`). الملف محجوب في `.gitignore`
      ولا يُرفع إلى GitHub.

## ٣. تفعيل تسجيل الدخول بالبريد وكلمة المرور (Authentication)

- [ ] من القائمة الجانبية: **Build** (أو **Security** في الواجهة
      الأحدث) ← **Authentication** ← **Get started**.
- [ ] افتح تبويب **Sign-in method**.
- [ ] اضغط **Email/Password** (قد تحتاج أولًا **Add new provider** ثم
      اختيار **Email/Password**).
- [ ] فعّل مفتاح **Enable** في الأعلى.
- [ ] اترك خيار **Email link (passwordless sign-in)** معطّلًا — الكود
      لا يستخدمه.
- [ ] اضغط **Save**. يجب أن تظهر Email/Password في القائمة بحالة
      مفعّلة (Enabled).

**ماذا عن تسجيل الدخول بـGoogle؟** لا تفعّله الآن. تم فحص الكود: لا
توجد حزمة `google_sign_in` ولا أي كود لتسجيل دخول Google في التطبيق —
الموجود فقط هو البريد وكلمة المرور (إنشاء حساب، تسجيل دخول، إعادة
تعيين كلمة المرور، حذف الحساب). تفعيل Google في Console وحده لن يضيف
أي زر في التطبيق؛ إضافته لاحقًا تحتاج كودًا جديدًا وبصمات SHA،
وسيخبرك الوكيل وقتها.

لا تنشئ مستخدمين يدويًا من Console — حسابات المستخدمين تُنشأ من داخل
التطبيق، وستراها لاحقًا في تبويب **Users** داخل Authentication.

## ٤. إنشاء قاعدة بيانات Firestore ونشر القواعد

### ٤-أ. إنشاء القاعدة في Console

- [ ] من القائمة الجانبية: **Build** (أو **Databases & Storage**) ←
      **Firestore Database** ← **Create database**.
- [ ] إن سُئلت عن الإصدار (Edition) اختر **Standard** — وليس
      Enterprise. التطبيق مصمم للإصدار القياسي صاحب الحصة المجانية.
- [ ] **الموقع (Location):** اختر منطقة أوروبية قريبة من مصر:
      التوصية **`europe-west3` (Frankfurt / فرانكفورت)** — زمن استجابة
      جيد لمستخدمين في مصر والمنطقة، وتكلفة أقل لاحقًا إن انتقلت إلى
      Blaze. بديل مقبول: `eur3` (أوروبا متعددة المناطق — بلجيكا
      وهولندا) لتوافر أعلى. تجنّب الافتراضي الأمريكي `us-central`
      لبُعده عن مستخدميك.
      - ⚠️ موقع قاعدة البيانات **لا يمكن تغييره بعد الإنشاء**. إن لم
        تجد `europe-west3` في القائمة أو شككت في اختيارك، توقف واسأل
        الوكيل **قبل** الضغط على إنشاء.
      - اترك معرّف القاعدة الافتراضي `(default)` كما هو إن ظهر.
- [ ] **وضع قواعد الأمان (Security rules): اختر Production mode.**
      - ❌ **لا تختر Test mode أبدًا**: وضع الاختبار يسمح لأي شخص على
        الإنترنت بقراءة وكتابة كل بياناتك لمدة ٣٠ يومًا. حتى «لتجربة
        سريعة» — لا.
      - Production mode يرفض كل القراءات والكتابات من التطبيق مؤقتًا،
        حتى تنشر قواعد المشروع الجاهزة في الخطوة التالية. أي أن
        التطبيق لن يزامن البيانات بين إنشاء القاعدة ونشر القواعد —
        هذا متوقع وآمن، فأكمل النشر في نفس الجلسة.
- [ ] اضغط **Create** وانتظر حتى تجهز القاعدة.

### ٤-ب. نشر قواعد وفهارس المشروع (Firebase CLI)

القواعد الجاهزة موجودة في المشروع (`firestore.rules`): كل مستخدم
يقرأ ويكتب مستنده الخاص فقط، والملفات العامة (`publicProfiles`)
مرئية للمسجلين فقط بحدود صارمة، وحقول الاشتراك/Pro لا يكتبها إلا
الخادم، وكل ما عدا ذلك مرفوض افتراضيًا. مهمتك نشرها كما هي دون تعديل.

نفّذ الأوامر التالية في الطرفية (Terminal) على جهازك، من **جذر مجلد
المشروع** (المجلد الذي يحتوي `firebase.json` و`firestore.rules`):

- [ ] تأكد أن Node.js وnpm مثبتان (إن ظهر خطأ «command not found»
      ثبّت Node.js من موقعه الرسمي أولًا، أو اسأل الوكيل):

      ```bash
      node --version
      npm --version
      ```

- [ ] ثبّت Firebase CLI مرة واحدة:

      ```bash
      npm install -g firebase-tools
      firebase --version
      ```

- [ ] انتقل إلى جذر المشروع ثم سجّل الدخول (سيفتح المتصفح — اختر حساب
      Google نفسه صاحب مشروع Firebase واضغط **Allow**؛ سؤال جمع بيانات
      الاستخدام Y/N اختياري):

      ```bash
      cd /path/to/sanad-lingo-all-languages
      firebase login
      ```

- [ ] اربط مجلد المشروع بمشروع Firebase الذي أنشأته (اختر مشروعك من
      القائمة، وعند سؤال الاسم المستعار Alias اكتب `default` أو
      `prod`):

      ```bash
      firebase use --add
      ```

- [ ] انشر القواعد والفهارس:

      ```bash
      firebase deploy --only firestore:rules,firestore:indexes
      ```

      - لا تشغّل `firebase init` — ملف `firebase.json` موجود أصلًا
        ويشير إلى `firestore.rules` و`firestore.indexes.json`،
        وإعادة التهيئة قد تستبدلهما.
      - ملف الفهارس فارغ حاليًا لأن استعلامات التطبيق لا تحتاج فهارس
        مركّبة بعد؛ نشره مع ذلك صحيح ومتوقع.
      - النجاح يعني ظهور رسائل مثل `firestore: released rules` وفي
        النهاية `Deploy complete!`.
      - أمر `firebase use --add` ينشئ ملف `.firebaserc` يحتوي فقط على
        Project ID والاسم المستعار — ليس سرًا. الوكيل يقرر رفعه إلى
        Git من عدمه.

- [ ] تحقق في Console: **Firestore Database** ← تبويب **Rules** —
      يجب أن ترى قواعد المشروع (فيها `publicProfiles` و`users`)،
      وليس قاعدة مفتوحة مثل `allow read, write: if true`. تبويب
      **Indexes** فارغ حاليًا وهذا طبيعي.
- [ ] لا تعدّل القواعد من Console يدويًا أبدًا بعد اليوم: المصدر
      الرسمي هو ملف `firestore.rules` في المشروع، وأي تعديل مستقبلي
      يتم فيه ثم يُعاد نشره بنفس أمر `firebase deploy` أعلاه.

إن فشل أي أمر: انسخ **نص رسالة الخطأ فقط** وأرسله للوكيل (رسائل
الخطأ لا تحتوي أسرارًا). لا تحاول إصلاح الخطأ باختيار Test mode أو
فتح القواعد.

## ٥. ماذا ترسل للوكيل بعد الانتهاء؟

أرسل رسالة واحدة فيها التأكيدات التالية و**Project ID فقط**:

```text
تم إعداد Firebase:
- Project ID: <الصق الـ Project ID هنا>
- Analytics: مفعّلة / معطّلة
- تطبيق Android مسجل بالحزمة com.sanadlingo.sanad_lingo: نعم
- وضعت google-services.json في android/app/: نعم
- فعّلت Email/Password في Authentication: نعم
- أنشأت Firestore بوضع Production في موقع: europe-west3
- نشرت القواعد والفهارس وظهر Deploy complete: نعم
```

**لا ترسل أبدًا** — لا في المحادثة ولا بأي وسيلة:

- كلمة مرور حساب Google أو أي رمز تحقق (OTP).
- ملف `google-services.json` نفسه أو محتواه.
- أي **Service account key** (ملف JSON بمفتاح خاص) — لا تنشئه أصلًا؛
  هذا الإعداد لا يحتاجه، ومن يطلبه منك لا تثق به.
- مفاتيح API منسوخة من Console، أو ملف التوقيع (keystore) وكلمات
  مروره.

توضيح مطمئن: ملف `google-services.json` في الحقيقة **ملف إعداد
(config) وليس سرًا** — تقول وثائق Firebase الرسمية إن محتواه معرّفات
غير سرية، وحماية بياناتك تأتي من قواعد الأمان (القسم ٤) لا من إخفاء
الملف. مع ذلك، سياسة هذا المشروع (كما في `docs/RELEASE.md`) هي عدم
رفعه إلى GitHub وعدم تداوله في المحادثات: يبقى محليًا عندك محجوبًا في
`.gitignore`، ويكفي أن تؤكد للوكيل أنه في مكانه مع إرسال Project ID.

## ٦. حدود الخطة المجانية (Spark) — بصدق، بلا تخويف

خطة Spark مجانية بالكامل وبلا بطاقة دفع، وتكفي لإطلاق v1 والتحقق من
اهتمام المستخدمين. الحدود ذات الصلة بتطبيقك (تحقق دائمًا من صفحة
الأسعار الرسمية قبل أي قرار، فالأرقام قد تتغير):

| الخدمة | الحصة المجانية في Spark |
|---|---|
| Firestore — قراءة مستندات | 50,000 قراءة / يوم |
| Firestore — كتابة مستندات | 20,000 كتابة / يوم |
| Firestore — حذف مستندات | 20,000 حذف / يوم |
| Firestore — تخزين البيانات | 1 GiB |
| Firestore — بيانات صادرة (egress) | 10 GiB / شهر |
| Authentication (بريد/كلمة مرور) | مجاني حتى 50,000 مستخدم نشط شهريًا |
| Google Analytics | مجانية |

- حصص Firestore اليومية تُصفَّر يوميًا (حوالي منتصف الليل بتوقيت
  المحيط الهادئ). إن تجاوزت حدًّا في Spark تتوقف تلك الخدمة حتى
  التصفير التالي — **ولن تصلك فاتورة مفاجئة** لأنه لا يوجد حساب فوترة
  مرتبط أصلًا. هذا هو الفرق الجوهري عن Blaze.
- كم مستخدمًا يكفي هذا؟ يعتمد على عدد القراءات/الكتابات لكل جلسة
  (المزامنة، الأصدقاء، لوحة الصدارة)، لكن بترتيب الحجم: آلاف
  المستخدمين النشطين يوميًا في البداية ضمن الحصة عادة. راقب
  الاستهلاك من Console ← **Usage** كل فترة بعد الإطلاق.
- **متى تحتاج Blaze (الدفع حسب الاستخدام)؟** فقط عندما تريد شيئًا لا
  يوجد في Spark أصلًا، وأهمها لاحقًا **Cloud Functions** — وهي لازمة
  مستقبلًا لأمور مثل: مرآة الصداقة المتبادلة (إضافة صديق تنعكس في
  قائمته هو أيضًا)، مهام تنظيف مجدولة، واستقبال Webhook من RevenueCat
  عند تفعيل الاشتراكات بعد v1. كذلك تسجيل الدخول برقم الهاتف (SMS)
  وCloud Storage وتجاوز الحصص دون توقف. Blaze يتطلب ربط حساب فوترة
  وبطاقة، ويحتفظ بنفس الحصص المجانية أولًا ثم تدفع فقط عما فوقها —
  وعندها يفعّل الوكيل معك تنبيهات ميزانية (Budget alerts) قبل أي
  استخدام. **لا ترقِّ الآن** لمجرد أن Console يقترح ذلك.

## ٧. حل المشاكل الشائعة — Troubleshooting

**التطبيق يعرض «الخدمة غير متاحة» / "Service unavailable"**
هذا سلوك مقصود في نسخة Release عندما لا يجد التطبيق إعداد Firebase
صالحًا عند الإقلاع (فشل `Firebase.initializeApp()`). تحقق بالترتيب:
الملف موجود في `android/app/google-services.json` بالاسم الدقيق دون
`(1)`/`(2)`؛ الحزمة المسجلة في Console هي
`com.sanadlingo.sanad_lingo` حرفيًا؛ وأخبر الوكيل — فقد يكون السبب أن
خطوة ربط إضافة Gradle (ملاحظة القسم ٢) لم تُنفذ بعد في البناء الذي
تجرّبه. بعد وضع الملف أو تغييره يجب **إعادة بناء التطبيق بالكامل**،
فإعادة التحميل السريع (Hot reload) لا تكفي.

**أرى وضع «Demo» / إشعار التجربة المحلية**
وضع Demo المحلي يعمل فقط في نسخ Debug/Profile وبدون Firebase،
ليتمكن الوكيل من التطوير قبل وجود مشروعك. في نسخة Release لا يظهر
أبدًا — بدلًا منه تظهر «الخدمة غير متاحة» كما أعلاه. رؤية Demo في
نسخة تطوير تعني ببساطة أن تلك النسخة بُنيت دون ملف الإعداد.

**خطأ عند إنشاء حساب: `operation-not-allowed` أو
`CONFIGURATION_NOT_FOUND`**
طريقة Email/Password غير مفعّلة في المشروع الصحيح. أعد خطوات القسم ٣
وتأكد أنك داخل مشروع SanadLingo نفسه لا مشروعًا آخر.

**إنشاء الحساب ينجح لكن حفظ الملف الشخصي يفشل بـ
`permission-denied`**
غالبًا القواعد لم تُنشر بعد، أو نُشرت على مشروع مختلف. تأكد من
`firebase use --add` أنه يشير لمشروعك، وأعد أمر النشر في القسم ٤-ب،
وتحقق من تبويب **Rules** في Console. لا «تصلح» هذا بفتح القواعد أو
Test mode.

**خطأ نشر: `Failed to get Firebase project` أو صلاحيات مرفوضة**
أنت مسجل في CLI بحساب Google مختلف عن صاحب المشروع، أو اخترت مشروعًا
خاطئًا. جرّب `firebase login` من جديد بالحساب الصحيح ثم
`firebase use --add`. لا تشارك بيانات دخولك مع أحد لحل هذا.

**خطأ `No matching client found for package name` وقت البناء**
ملف `google-services.json` منزّل من تطبيق Android مسجل بحزمة مختلفة.
نزّله من جديد من ⚙️ **Project settings** ← **Your apps** ← التطبيق
ذي الحزمة `com.sanadlingo.sanad_lingo` واستبدل الملف.

**ظهر `google-services.json` في `git status`**
لا ترفعه. هذا يعني أن الملف وُضع في مكان لا يغطيه `.gitignore` أو
عُدّل `.gitignore`. توقف وأخبر الوكيل قبل أي commit.

---

## مصادر رسمية — Official sources

- Firebase Console: <https://console.firebase.google.com>
- إضافة Firebase إلى Android وملف `google-services.json`:
  <https://firebase.google.com/docs/android/setup>
- إضافة Gradle وملف الإعداد:
  <https://firebase.google.com/docs/android/google-services-plugin-and-file>
- فهم مشاريع Firebase وملفات الإعداد (ليست أسرارًا):
  <https://firebase.google.com/docs/projects/learn-more>
- تفعيل Email/Password في Authentication:
  <https://firebase.google.com/docs/auth/android/password-auth>
- إدارة قواعد بيانات Firestore (وضعا Production/Test والموقع):
  <https://firebase.google.com/docs/firestore/manage-databases>
- مرجع Firebase CLI (التثبيت، `login`، `use`، `deploy`):
  <https://firebase.google.com/docs/cli>
- الأسعار وخطتا Spark/Blaze: <https://firebase.google.com/pricing>
- أسعار وحصص Firestore: <https://cloud.google.com/firestore/pricing>
