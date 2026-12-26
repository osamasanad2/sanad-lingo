# النشر على Amazon Appstore

> المصادر الرسمية أدناه، تم الاطلاع عليها 2026-12-26. أعد التحقق عند التسجيل.

## الخلاصة لنا — لا يناسب هدفنا الحالي

- التسجيل **مجاني رسمياً** والفرد مقبول، لكن:
- **Amazon أوقفت Appstore لهواتف Android في 20 أغسطس 2025** (إعلان رسمي)، ولم يعد بالإمكان إرسال أو تحديث تطبيقات لأجهزة Android المحمولة. المتجر مستمر فقط على **Fire TV وFire tablets وأجهزة Fire TV المدمجة**.
- لذلك: **لا تنشر هنا الآن** إن كان هدفك متعلمين على هواتف Android في مصر. هذا الملف للتوثيق وإعادة النظر لاحقاً (مثلاً نسخة Fire tablet).

## إن قررت النشر لاحقاً (Fire OS)

1. أنشئ حساب مطوّر مجانياً على https://developer.amazon.com — إن كان لديك حساب Amazon.com، تسجيل الدخول به في Developer Console ينشئ حساب المطوّر ويربطهما.
2. اختر نوع الحساب: **Sole Proprietorship** للفرد، أو Business للشركة. أكمل الملف (الاسم القانوني، العنوان البريدي الصالح للتحقق والضرائب والمدفوعات).
3. فعّل التحقق بخطوتين (two-step verification) — مطلوب لحماية بيانات الدفع والحساب.
4. من لوحة التحكم: Amazon Appstore ثم Add a New App، وأكمل App Setup (المعلومات العامة، صفحة المتجر، التسعير والتوفر **Free**، السياسات والتصنيف العمري).
5. ارفع الحزمة على مسار Fire OS: **APK أو Android App Bundle (AAB)** مقبولان رسمياً. (Vega OS نظام مختلف ويتطلب VPKG — خارج نطاقنا.)
6. أرسل للمراجعة. مدة ثابتة: لم نجدها رسمياً — **verify at registration**.
7. ملاحظة DRM: Appstore SDK يوفر DRM/التحقق من الترخيص، وهو موجه أساساً للتطبيقات المدفوعة؛ لتطبيق مجاني لا حاجة له — **verify at registration** أي إعداد افتراضي في الكونسول.

## الدفع والضرائب (تطبيق مجاني)

- رسمياً: البرنامج مجاني (لا تدفع شيئاً لإنشاء الحساب أو استخدام APIs أو إرسال التطبيقات)، والتطبيقات المجانية مرحّب بها.
- بيانات الدفع والمقابلة الضريبية (tax interview) لازمة عند التربّح/عرض إعلانات واستلام مدفوعات، لا لمجرد نشر تطبيق مجاني — أكّد ذلك في الكونسول عند التسجيل.

## تنبيهات مصر/فرد

- حتى لو سجّلت مجاناً، جمهور Fire في مصر محدود مقارنة بهواتف Android — العائد على الجهد ضعيف الآن.
- أجهزة Fire بلا Google services أيضاً؛ نفس تحذير اختبار الاعتماديات كما في Huawei.

## المصادر الرسمية (تم الاطلاع 2026-12-26)

- إيقاف Appstore لهواتف Android واستمراره على Fire: https://developer.amazon.com/apps-and-games/blogs/2025/02/upcoming-changes-to-amazon-appstore-for-android-devices-and-coins-program
- إرسال التطبيق (حساب مجاني، APK/AAB لـ Fire OS): https://developer.amazon.com/docs/app-submission/submitting-apps-to-amazon-appstore
- المدفوعات (البرنامج مجاني، التطبيقات المجانية، الضرائب): https://developer.amazon.com/docs/reports-promo/payments-understand
- إدارة الحساب (Sole Proprietorship مقابل Business، التحقق بخطوتين): https://developer.amazon.com/docs/app-submission/manage-account-and-permissions
- نظرة عامة على SDK وDRM: https://developer.amazon.com/docs/appstore-sdk/appstore-sdk-overview
