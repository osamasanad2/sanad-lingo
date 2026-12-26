# توزيع APK مباشر — GitHub Releases + موقع sanad-academy

> المصادر الرسمية أدناه، تم الاطلاع عليها 2026-12-26. هذه هي القناة الأولى والمضمونة الآن:
> بلا رسوم وبلا موافقة أي متجر.

## ⚠️ تحذير مفتاح التوقيع (اقرأ أولاً)

- وقّع **كل** نسخة منشورة (APK مباشر، Huawei، وأي متجر) بنفس الـ keystore ونفس المفتاح، دائماً.
- Android لا يقبل تحديثاً فوق تطبيق مثبت إلا بنفس شهادة التوقيع؛ مفتاح مختلف = "App not installed" واضطرار المستخدم لحذف التطبيق وبياناته.
- احتفظ بالـ keystore وكلمات مروره في مكانين آمنين على الأقل (مدير كلمات مرور + نسخة مشفرة احتياطية)، ولا ترفعه أبداً إلى Git.
- لا تستخدم مفتاح debug أبداً لنسخة منشورة.

## خطوات النشر على GitHub Releases

1. ابنِ APK الإصدار موقّعاً بمفتاح الإنتاج، واختبره على هاتف حقيقي (تثبيت نظيف + تحديث فوق النسخة السابقة).
2. سمِّ الملف بوضوح، مثال: `sanadlingo-v1.0.0.apk` (لا تترك اسماً عاماً مثل `app-release.apk`).
3. احسب بصمة SHA-256 وانشرها (القسم التالي).
4. في مستودع GitHub: **Releases ← Draft a new release**، أنشئ tag بنفس رقم الإصدار (مثال `v1.0.0`)، اكتب ملاحظات الإصدار، وأرفق الـ APK وملف البصمة، ثم **Publish release**.
   - ملاحظة: رابط التحميل العام يتطلب مستودعاً عاماً (public)؛ إصدارات المستودع الخاص تتطلب صلاحية وصول.
5. حدّث صفحة الهبوط على sanad-academy برابط أحدث إصدار ورقم النسخة والبصمة في نفس اليوم.

بديل سطر الأوامر (GitHub CLI):

```bash
gh release create v1.0.0 sanadlingo-v1.0.0.apk sanadlingo-v1.0.0.apk.sha256 \
  --title "SanadLingo v1.0.0" --notes "ملاحظات الإصدار هنا"
```

## نشر بصمة SHA-256 (checksum)

احسبها بعد البناء مباشرة، على الملف النهائي نفسه الذي سترفعه:

```bash
# Linux / macOS
sha256sum sanadlingo-v1.0.0.apk > sanadlingo-v1.0.0.apk.sha256
cat sanadlingo-v1.0.0.apk.sha256

# macOS بديل
shasum -a 256 sanadlingo-v1.0.0.apk

# Windows PowerShell
Get-FileHash .\sanadlingo-v1.0.0.apk -Algorithm SHA256
```

- انشر البصمة في ثلاثة أماكن: ملاحظات GitHub Release، وملف `.sha256` المرفق، وصفحة الهبوط.
- تعليمات التحقق للمستخدم المتقدم:

```bash
sha256sum -c sanadlingo-v1.0.0.apk.sha256
# يجب أن تكون النتيجة: sanadlingo-v1.0.0.apk: OK
```

## سياسة الإصدارات والتحديث

- ترقيم دلالي `vMAJOR.MINOR.PATCH`، و`versionCode` يزيد دائماً ولا يتكرر ولا ينقص.
- لا تستبدل ملف APK في إصدار منشور أبداً؛ أي إصلاح = إصدار جديد برقم جديد وبصمة جديدة.
- لا تحديث تلقائي في هذه القناة: أعلن كل إصدار على الموقع وقنواتك، واذكر ما تغيّر باختصار، واحتفظ بالإصدارات القديمة متاحة على GitHub.
- عند الانتقال لاحقاً إلى Google Play/المتاجر، حافظ على نفس `applicationId` ونفس مفتاح التوقيع قدر الإمكان حتى لا ينكسر مسار تحديث المستخدمين الحاليين — وانتبه أن Play App Signing قد يغيّر مفتاح التوقيع الفعلي؛ خطط لرسالة انتقال واضحة للمستخدمين وقتها.

## نص صفحة الهبوط على sanad-academy (جاهز للصق)

### عربي

> ## حمّل تطبيق SanadLingo للأندرويد
>
> SanadLingo تطبيق مجاني بالكامل لتعلم البرمجة باللعب، بالعربية والإنجليزية.
> الإصدار الحالي: v1.0.0 — [زر: تحميل APK]
>
> **طريقة التثبيت:**
> 1. اضغط زر التحميل وانتظر اكتمال تنزيل الملف.
> 2. افتح الملف المنزّل. إن ظهرت رسالة عن "تثبيت تطبيقات غير معروفة" (Install unknown apps)، اسمح للمتصفح بالتثبيت من الإعدادات، ثم عد وأكمل التثبيت. هذا طبيعي لأن التطبيق يُوزّع حالياً خارج Google Play.
> 3. بعد التثبيت، يمكنك إيقاف إذن "تثبيت تطبيقات غير معروفة" للمتصفح من الإعدادات.
>
> **للأمان:** حمّل التطبيق فقط من هذه الصفحة أو من صفحة الإصدارات الرسمية على GitHub.
> بصمة SHA-256 لهذا الإصدار: `ضع البصمة هنا`
> لا تثبّت أي نسخة تصلك من مصدر آخر، ولا تدفع مقابل التطبيق — فهو مجاني.

### English

> ## Download SanadLingo for Android
>
> SanadLingo is a completely free, gamified app for learning programming, in Arabic and English.
> Current version: v1.0.0 — [Button: Download APK]
>
> **How to install:**
> 1. Tap the download button and wait for the file to finish downloading.
> 2. Open the downloaded file. If Android asks about "Install unknown apps", allow your browser to install apps in Settings, then return and finish installing. This is expected while the app is distributed outside Google Play.
> 3. After installing, you can turn the "Install unknown apps" permission for your browser back off in Settings.
>
> **Stay safe:** Download the app only from this page or the official GitHub Releases page.
> SHA-256 checksum for this version: `paste checksum here`
> Do not install copies from any other source, and never pay for the app — it is free.

## أمان وصدق مع المستخدم

- قل بوضوح إن التوزيع خارج Google Play مؤقت وسببه، وإن التطبيق مجاني — الشفافية تبني الثقة وتقلل خوف تحذير التثبيت.
- لا تطلب من المستخدم تعطيل Play Protect أو أي حماية؛ إذن "مصادر غير معروفة" للمتصفح وحده يكفي، وينصح بإيقافه بعد التثبيت.
- أسماء القوائم تختلف حسب إصدار Android والشركة المصنعة؛ اكتب التعليمات بصيغة عامة كما في النص أعلاه.
- راقب تطور Android developer verification: جوجل توسّع التحقق من هوية المطوّر للتثبيت خارج Play (دول محددة في 2026 ثم توسع عالمي 2027 حسب وثائق Android). سجّل الحزمة والمفتاح في Android Developer Console متى أتيح — **verify at registration**.

## المصادر الرسمية (تم الاطلاع 2026-12-26)

- إدارة الإصدارات على GitHub: https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository
- التحقق من المطوّر والتوزيع خارج Play: https://developer.android.com/developer-verification/guides/android-developer-console
- أسئلة التحقق من المطوّر: https://developer.android.com/developer-verification/guides/faq
