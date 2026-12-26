import '../models/capstone_project_model.dart';
import '../models/enums.dart';

/// The capstone catalog: exactly one practical project brief per
/// course track (16), in the same order as
/// `CourseDataService`'s course id list.
///
/// Briefs live in Dart rather than an asset JSON file so they are
/// compile-time constants: no pubspec registration, no async load,
/// and a typo is a compile error instead of a runtime parse failure.
/// The trade-off is that editing a brief needs an app release, which
/// is acceptable for v1 content that ships with the app anyway.
///
/// Every brief is a beginner-to-intermediate build the learner makes
/// in their own editor/toolchain, using only the language's standard
/// library (or plain HTML/CSS) and local files: no backend, no paid
/// service, no publishing, no account. Copy is English + Arabic;
/// es/fr fall back to English (see [LocalizedText]).

class CapstoneProjects {
  CapstoneProjects._();

  static const List<CapstoneProject> all = [
    CapstoneProject(
      id: 'cpp_capstone',
      courseId: 'cpp',
      title: LocalizedText(
        'Console Task Manager with File Saving',
        'مدير مهام في وحدة التحكم مع الحفظ في ملف',
      ),
      goal: LocalizedText(
        'Build a menu-driven C++ console app that manages your tasks '
            'and remembers them between runs by saving to a local file.',
        'ابنِ تطبيق C++ يعمل بقائمة في وحدة التحكم لإدارة مهامك، '
            'ويتذكّرها بين مرات التشغيل بالحفظ في ملف محلي.',
      ),
      requirements: [
        LocalizedText(
          'A menu loop to add, list, complete, delete, and search '
              'tasks, plus exit; a wrong menu choice must not crash it.',
          'حلقة قائمة للإضافة والعرض والإكمال والحذف والبحث والخروج؛ '
              'واختيار خاطئ من القائمة يجب ألا يُسقط البرنامج.',
        ),
        LocalizedText(
          'A Task struct or class (title, done flag, priority) stored '
              'in a std::vector.',
          'بنية أو فئة Task (العنوان، حالة الإكمال، الأولوية) '
              'محفوظة في std::vector.',
        ),
        LocalizedText(
          'Save tasks to a plain-text file and load them on start; '
              'a missing file on the first run is handled gracefully.',
          'احفظ المهام في ملف نصي وحمّلها عند البدء؛ وتعامل بهدوء '
              'مع غياب الملف في أول تشغيل.',
        ),
        LocalizedText(
          'Filter the list (all / open / done) and search by part '
              'of the title.',
          'صفِّ القائمة (الكل / المفتوحة / المكتملة) وابحث بجزء '
              'من العنوان.',
        ),
        LocalizedText(
          'Separate functions for input, storage, and display; pass '
              'the task list by reference or const reference.',
          'دوال منفصلة للإدخال والتخزين والعرض؛ ومرّر قائمة المهام '
              'بالمرجع أو بالمرجع الثابت.',
        ),
        LocalizedText(
          'Reject empty titles and out-of-range task numbers with a '
              'clear message instead of undefined behaviour.',
          'ارفض العناوين الفارغة وأرقام المهام خارج النطاق برسالة '
              'واضحة بدل سلوك غير معرّف.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Menu plus in-memory add and list working end to end.',
          'القائمة مع الإضافة والعرض في الذاكرة تعمل من البداية للنهاية.',
        ),
        LocalizedText(
          'Complete, delete, search, and filters added.',
          'أضفت الإكمال والحذف والبحث والتصفية.',
        ),
        LocalizedText(
          'File save/load working, tested across a restart and '
              'with bad input.',
          'الحفظ والتحميل من الملف يعملان، واختبرتهما بعد إعادة '
              'التشغيل ومع إدخال خاطئ.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my tasks were still there.',
          'أعدت تشغيل التطبيق وكانت مهامي ما تزال موجودة.',
        ),
        LocalizedText(
          'Bad menu input and an empty title neither crash the app '
              'nor lose saved data.',
          'الإدخال الخاطئ في القائمة والعنوان الفارغ لا يُسقطان '
              'التطبيق ولا يفقدان البيانات المحفوظة.',
        ),
        LocalizedText(
          'It compiles with warnings enabled (for example -Wall) '
              'with no warning I cannot explain.',
          'يُترجم مع تفعيل التحذيرات (مثل -Wall) دون أي تحذير '
              'لا أستطيع تفسيره.',
        ),
        LocalizedText(
          'I can explain why I used a struct, a vector, and '
              'references where I did.',
          'أستطيع شرح سبب استخدامي البنية والـ vector والمراجع '
              'في مواضعها.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'csharp_capstone',
      courseId: 'csharp',
      title: LocalizedText(
        'Console Budget Tracker with Reports',
        'متتبّع ميزانية في وحدة التحكم مع تقارير',
      ),
      goal: LocalizedText(
        'Build a C# console app that records income and expenses, '
            'saves them locally, and reports totals by category and '
            'month using LINQ.',
        'ابنِ تطبيق C# في وحدة التحكم يسجّل الدخل والمصروفات، '
            'ويحفظها محليًا، ويعرض مجاميع حسب الفئة والشهر '
            'باستخدام LINQ.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add income, add an expense, list entries, '
              'delete an entry, and exit.',
          'قائمة لإضافة دخل وإضافة مصروف وعرض القيود وحذف قيد والخروج.',
        ),
        LocalizedText(
          'A Transaction class or record (amount, category, date, '
              'note) kept in a List, with money stored as decimal, '
              'never double.',
          'فئة أو سجل Transaction (المبلغ، الفئة، التاريخ، ملاحظة) '
              'في List، مع حفظ المال في decimal وليس double أبدًا.',
        ),
        LocalizedText(
          'Reports with LINQ: total per category and the balance '
              'for a chosen month.',
          'تقارير بـ LINQ: المجموع لكل فئة والرصيد لشهر تختاره.',
        ),
        LocalizedText(
          'Save and load with System.Text.Json to a local file; '
              'a missing or corrupt file starts empty with a message.',
          'احفظ وحمّل بـ System.Text.Json في ملف محلي؛ والملف '
              'المفقود أو التالف يبدأ فارغًا مع رسالة.',
        ),
        LocalizedText(
          'Validate amount, date, and category; invalid input is '
              'rejected and the app keeps running.',
          'تحقق من المبلغ والتاريخ والفئة؛ والإدخال غير الصالح '
              'يُرفض ويستمر التطبيق.',
        ),
        LocalizedText(
          'Group entries by category in a Dictionary for at least '
              'one report.',
          'جمّع القيود حسب الفئة في Dictionary لتقرير واحد على الأقل.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Model and menu working with entries in memory.',
          'النموذج والقائمة يعملان والقيود في الذاكرة.',
        ),
        LocalizedText(
          'Category and monthly reports working with LINQ.',
          'تقارير الفئات والشهر تعمل بـ LINQ.',
        ),
        LocalizedText(
          'JSON persistence and input validation finished.',
          'أنهيت الحفظ بـ JSON والتحقق من الإدخال.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my entries were still there.',
          'أعدت تشغيل التطبيق وكانت قيودي ما تزال موجودة.',
        ),
        LocalizedText(
          'Category totals match a small sample I added up by hand.',
          'مجاميع الفئات تطابق عيّنة صغيرة جمعتها يدويًا.',
        ),
        LocalizedText(
          'A negative amount and a nonsense date are rejected '
              'without crashing.',
          'المبلغ السالب والتاريخ غير المنطقي يُرفضان دون انهيار.',
        ),
        LocalizedText(
          'I can explain why money uses decimal and what my LINQ '
              'queries do step by step.',
          'أستطيع شرح سبب استخدام decimal للمال وماذا تفعل '
              'استعلامات LINQ خطوة بخطوة.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'css_capstone',
      courseId: 'css',
      title: LocalizedText(
        'Responsive Product Landing Page',
        'صفحة هبوط منتج متجاوبة',
      ),
      goal: LocalizedText(
        'Write a small HTML skeleton yourself, then make it a '
            'polished landing page with CSS only: no JavaScript and '
            'no framework.',
        'اكتب هيكل HTML صغيرًا بنفسك، ثم حوّله إلى صفحة هبوط '
            'مصقولة بـ CSS فقط: دون JavaScript ودون إطار عمل.',
      ),
      requirements: [
        LocalizedText(
          'Define colours and spacing as custom properties '
              '(--brand, --space, ...) and reuse them everywhere.',
          'عرّف الألوان والمسافات كخصائص مخصصة (--brand و --space...) '
              'وأعد استخدامها في كل مكان.',
        ),
        LocalizedText(
          'Flexbox for the navigation bar and CSS Grid for a '
              'features or pricing section.',
          'استخدم Flexbox لشريط التنقّل و CSS Grid لقسم المزايا '
              'أو الأسعار.',
        ),
        LocalizedText(
          'Responsive from a 360px phone to a desktop with at '
              'least one media-query breakpoint and no horizontal '
              'scrolling.',
          'تصميم متجاوب من هاتف 360px إلى سطح المكتب مع نقطة '
              'تحوّل واحدة على الأقل في media query ودون تمرير أفقي.',
        ),
        LocalizedText(
          'A reusable card component shown at least three times '
              'with a consistent type and spacing scale.',
          'مكوّن بطاقة قابل لإعادة الاستخدام يظهر ثلاث مرات على '
              'الأقل مع مقياس متناسق للخطوط والمسافات.',
        ),
        LocalizedText(
          'Visible hover and :focus-visible states, readable '
              'contrast, and a prefers-reduced-motion rule for any '
              'animation.',
          'حالات hover و :focus-visible واضحة، وتباين مقروء، '
              'وقاعدة prefers-reduced-motion لأي حركة.',
        ),
        LocalizedText(
          'A dark colour scheme via prefers-color-scheme that '
              'only changes custom-property values.',
          'مخطط ألوان داكن عبر prefers-color-scheme يغيّر قيم '
              'الخصائص المخصصة فقط.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Desktop layout complete: nav, hero, cards, footer.',
          'اكتمل تخطيط سطح المكتب: التنقّل والبطل والبطاقات والتذييل.',
        ),
        LocalizedText(
          'Mobile layout fixed at 360px with no overlap or '
              'horizontal scroll.',
          'أصلحت تخطيط الهاتف عند 360px دون تداخل أو تمرير أفقي.',
        ),
        LocalizedText(
          'Polish: focus states, dark scheme, reduced motion.',
          'اللمسات الأخيرة: حالات التركيز والمخطط الداكن وتقليل الحركة.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I resized from 360px to a wide desktop and nothing '
              'overlaps or scrolls sideways.',
          'غيّرت الحجم من 360px إلى سطح مكتب واسع ولم يتداخل '
              'شيء ولم يتمرّر أفقيًا.',
        ),
        LocalizedText(
          'Tabbing with the keyboard shows a clear focus outline '
              'on every link and button.',
          'التنقّل بمفتاح Tab يُظهر إطار تركيز واضحًا على كل '
              'رابط وزر.',
        ),
        LocalizedText(
          'Changing one custom property re-themes the whole page.',
          'تغيير خاصية مخصصة واحدة يغيّر سمة الصفحة كلها.',
        ),
        LocalizedText(
          'I can explain where I chose Flexbox, where Grid, and why.',
          'أستطيع شرح أين اخترت Flexbox وأين Grid ولماذا.',
        ),
      ],
      estimatedHours: 6,
      difficulty: Difficulty.beginner,
    ),
    CapstoneProject(
      id: 'dart_capstone',
      courseId: 'dart',
      title: LocalizedText(
        'Command-Line Habit Tracker',
        'متتبّع عادات في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Dart command-line app that tracks daily habits, '
            'calculates streaks, and stores everything in a local '
            'JSON file.',
        'ابنِ تطبيق Dart في سطر الأوامر يتتبّع العادات اليومية، '
            'ويحسب سلاسل الاستمرار، ويحفظ كل شيء في ملف JSON محلي.',
      ),
      requirements: [
        LocalizedText(
          'Commands or a menu to add a habit, check in for today, '
              'list habits, and delete one.',
          'أوامر أو قائمة لإضافة عادة وتسجيل اليوم وعرض العادات '
              'وحذف واحدة.',
        ),
        LocalizedText(
          'A Habit class (name, created date, check-in dates) with '
              'a current-streak calculation.',
          'فئة Habit (الاسم، تاريخ الإنشاء، تواريخ التسجيل) مع '
              'حساب سلسلة الاستمرار الحالية.',
        ),
        LocalizedText(
          'Persist with dart:io and dart:convert to a JSON file; '
              'a missing or corrupt file is handled with a message, '
              'not a stack trace.',
          'احفظ بـ dart:io و dart:convert في ملف JSON؛ والملف '
              'المفقود أو التالف يُعالج برسالة لا بتتبّع خطأ.',
        ),
        LocalizedText(
          'Sort or filter the list (by streak or name) using '
              'collection methods.',
          'رتّب القائمة أو صفّها (حسب السلسلة أو الاسم) '
              'باستخدام دوال المجموعات.',
        ),
        LocalizedText(
          'Sound null safety: no force-unwrapping (!) of user or '
              'file data.',
          'أمان قيم فارغة سليم: دون فكّ قسري (!) لبيانات '
              'المستخدم أو الملف.',
        ),
        LocalizedText(
          'Check the streak logic with a small test (dart test) '
              'or plain asserts covering today, yesterday, and a gap.',
          'اختبر منطق السلسلة باختبار صغير (dart test) أو '
              'تأكيدات بسيطة تغطي اليوم وأمس وفجوة.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Habit model and menu working in memory.',
          'نموذج العادة والقائمة يعملان في الذاكرة.',
        ),
        LocalizedText(
          'JSON save/load working across restarts.',
          'الحفظ والتحميل بـ JSON يعملان عبر مرات التشغيل.',
        ),
        LocalizedText(
          'Streak calculation plus its test finished.',
          'أنهيت حساب السلسلة واختباره.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my habits and check-ins '
              'were still there.',
          'أعدت تشغيل التطبيق وكانت عاداتي وتسجيلاتي ما تزال موجودة.',
        ),
        LocalizedText(
          'The streak is correct for check-ins today, yesterday, '
              'and after a missed day.',
          'السلسلة صحيحة لتسجيل اليوم وأمس وبعد يوم فائت.',
        ),
        LocalizedText(
          'A corrupt JSON file produces a clear message instead '
              'of a crash.',
          'ملف JSON التالف يعطي رسالة واضحة بدل الانهيار.',
        ),
        LocalizedText(
          'I can explain where my code is async (Future) and why.',
          'أستطيع شرح أين شيفرتي غير متزامنة (Future) ولماذا.',
        ),
      ],
      estimatedHours: 7,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'go_capstone',
      courseId: 'go',
      title: LocalizedText(
        'Command-Line Bookmark Manager',
        'مدير إشارات مرجعية في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Go command-line tool that saves, searches, and '
            'deletes web bookmarks in a local JSON file, with proper '
            'error handling throughout.',
        'ابنِ أداة Go في سطر الأوامر تحفظ الإشارات المرجعية '
            'وتبحث فيها وتحذفها في ملف JSON محلي، مع معالجة '
            'صحيحة للأخطاء في كل مكان.',
      ),
      requirements: [
        LocalizedText(
          'Commands or a menu to add, list, search, and delete '
              'bookmarks.',
          'أوامر أو قائمة لإضافة الإشارات وعرضها والبحث فيها وحذفها.',
        ),
        LocalizedText(
          'A Bookmark struct (title, URL, tags) in a slice, plus '
              'a map index by URL for duplicate detection.',
          'بنية Bookmark (العنوان، الرابط، الوسوم) في slice، '
              'مع فهرس map حسب الرابط لكشف التكرار.',
        ),
        LocalizedText(
          'Persist with encoding/json; a missing file on first '
              'run simply starts empty.',
          'احفظ بـ encoding/json؛ والملف المفقود في أول تشغيل '
              'يبدأ فارغًا ببساطة.',
        ),
        LocalizedText(
          'Every error return is checked and reported; the tool '
              'never panics on bad input.',
          'كل قيمة خطأ مُعادة تُفحص ويُبلَّغ عنها؛ والأداة لا '
              'تنهار أبدًا مع إدخال خاطئ.',
        ),
        LocalizedText(
          'Validate URLs (net/url) and reject duplicates with a '
              'clear message.',
          'تحقق من الروابط (net/url) وارفض المكرر برسالة واضحة.',
        ),
        LocalizedText(
          'Code is gofmt-clean and has at least one _test.go '
              'covering search or duplicate detection.',
          'الشيفرة نظيفة بـ gofmt وفيها ملف _test.go واحد على '
              'الأقل يغطي البحث أو كشف التكرار.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Add and list working, saved to JSON.',
          'الإضافة والعرض يعملان ويُحفظان في JSON.',
        ),
        LocalizedText(
          'Search, delete, validation, and duplicates handled.',
          'عالجت البحث والحذف والتحقق والتكرار.',
        ),
        LocalizedText(
          'Tests written and go vet / gofmt clean.',
          'كتبت الاختبارات وأصبح go vet و gofmt نظيفين.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the tool and my bookmarks were still there.',
          'أعدت تشغيل الأداة وكانت إشاراتي ما تزال موجودة.',
        ),
        LocalizedText(
          'An invalid URL and a duplicate URL are both rejected '
              'without a panic.',
          'الرابط غير الصالح والمكرر يُرفضان دون انهيار.',
        ),
        LocalizedText('go test ./... passes.', 'ينجح أمر go test ./...‎.'),
        LocalizedText(
          'I can explain my slice-versus-map choices and how '
              'errors flow through the program.',
          'أستطيع شرح اختياراتي بين slice و map وكيف تتدفق '
              'الأخطاء في البرنامج.',
        ),
      ],
      estimatedHours: 7,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'html_capstone',
      courseId: 'html',
      title: LocalizedText(
        'Accessible Personal Portfolio Site',
        'موقع معرض أعمال شخصي ميسّر الوصول',
      ),
      goal: LocalizedText(
        'Build a three-page portfolio site in plain HTML that is '
            'semantic, accessible, and fully readable with no CSS '
            'or JavaScript at all.',
        'ابنِ موقع معرض أعمال من ثلاث صفحات بـ HTML فقط، '
            'دلالي وميسّر الوصول ومقروء بالكامل دون أي CSS '
            'أو JavaScript.',
      ),
      requirements: [
        LocalizedText(
          'Three linked pages (home, projects, contact) sharing '
              'the same navigation.',
          'ثلاث صفحات مترابطة (الرئيسية، المشاريع، التواصل) '
              'تتشارك التنقّل نفسه.',
        ),
        LocalizedText(
          'Semantic landmarks (header, nav, main, section, '
              'footer), one h1 per page, and headings in order.',
          'معالم دلالية (header و nav و main و section و footer)، '
              'و h1 واحد لكل صفحة، وعناوين مرتبة.',
        ),
        LocalizedText(
          'Every image has useful alt text and every link says '
              'where it goes (no "click here").',
          'لكل صورة نص بديل مفيد ولكل رابط وصف لوجهته '
              '(دون "اضغط هنا").',
        ),
        LocalizedText(
          'A contact form with a label for every field, correct '
              'input types, and required where it matters. It does '
              'not need a server; note honestly that it cannot send '
              'yet.',
          'نموذج تواصل فيه تسمية لكل حقل وأنواع إدخال صحيحة '
              'و required حيث يهم. لا يحتاج خادمًا؛ واذكر بصدق '
              'أنه لا يستطيع الإرسال بعد.',
        ),
        LocalizedText(
          'A skills or projects table or list; if a table, it '
              'has a caption and th header cells.',
          'جدول أو قائمة للمهارات أو المشاريع؛ وإن كان جدولًا '
              'ففيه caption وخلايا رأس th.',
        ),
        LocalizedText(
          'Each page has lang, charset, viewport, a unique title, '
              'and a meta description, plus a skip-to-content link.',
          'لكل صفحة lang و charset و viewport وعنوان فريد ووصف '
              'meta، إضافة إلى رابط تخطٍّ إلى المحتوى.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Three pages created and linked with shared navigation.',
          'أنشأت ثلاث صفحات وربطتها بتنقّل مشترك.',
        ),
        LocalizedText(
          'Semantic content, images, and table/list finished.',
          'أنهيت المحتوى الدلالي والصور والجدول أو القائمة.',
        ),
        LocalizedText(
          'Form plus an accessibility pass (labels, alt, headings).',
          'النموذج مع مراجعة إمكانية وصول (التسميات والبدائل '
              'والعناوين).',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'Each page passes the W3C HTML validator with no errors.',
          'كل صفحة تنجح في مدقق W3C لـ HTML دون أخطاء.',
        ),
        LocalizedText(
          'I can Tab through every link and field in a sensible '
              'order.',
          'أستطيع التنقّل بـ Tab عبر كل رابط وحقل بترتيب منطقي.',
        ),
        LocalizedText(
          'With CSS and JavaScript disabled, all content is still '
              'readable and links still work.',
          'مع تعطيل CSS و JavaScript يبقى المحتوى مقروءًا '
              'والروابط تعمل.',
        ),
        LocalizedText(
          'Every internal link resolves to a real page or section.',
          'كل رابط داخلي يصل إلى صفحة أو قسم حقيقي.',
        ),
      ],
      estimatedHours: 5,
      difficulty: Difficulty.beginner,
    ),
    CapstoneProject(
      id: 'java_capstone',
      courseId: 'java',
      title: LocalizedText(
        'Console Library Book Manager',
        'مدير كتب مكتبة في وحدة التحكم',
      ),
      goal: LocalizedText(
        'Build a Java console app that catalogues library books, '
            'tracks borrowing, and saves the catalogue to a local file.',
        'ابنِ تطبيق Java في وحدة التحكم يفهرس كتب مكتبة، '
            'ويتتبّع الإعارة، ويحفظ الفهرس في ملف محلي.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, and search books, borrow and '
              'return a book, and exit.',
          'قائمة لإضافة الكتب وعرضها والبحث فيها وإعارة كتاب '
              'وإرجاعه والخروج.',
        ),
        LocalizedText(
          'A Book class and a Library class; books in an '
              'ArrayList with a HashMap index by id or ISBN.',
          'فئة Book وفئة Library؛ والكتب في ArrayList مع فهرس '
              'HashMap حسب المعرّف أو ISBN.',
        ),
        LocalizedText(
          'Borrowing records who has the book and refuses to '
              'borrow a book that is already out.',
          'الإعارة تسجّل من معه الكتاب وترفض إعارة كتاب مُعار '
              'بالفعل.',
        ),
        LocalizedText(
          'Save and load the catalogue from a text or CSV file; '
              'a missing file starts empty.',
          'احفظ الفهرس وحمّله من ملف نصي أو CSV؛ والملف '
              'المفقود يبدأ فارغًا.',
        ),
        LocalizedText(
          'Reject duplicate ids, empty titles, and non-numeric '
              'menu input without crashing.',
          'ارفض المعرّفات المكررة والعناوين الفارغة وإدخال '
              'القائمة غير الرقمي دون انهيار.',
        ),
        LocalizedText(
          'Logic lives in its own classes/files, not all inside '
              'main.',
          'المنطق في فئات وملفات خاصة به، لا كله داخل main.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Book/Library model and menu working in memory.',
          'نموذج Book و Library والقائمة يعملان في الذاكرة.',
        ),
        LocalizedText(
          'Borrow, return, and search working correctly.',
          'الإعارة والإرجاع والبحث تعمل بشكل صحيح.',
        ),
        LocalizedText(
          'File persistence and validation finished.',
          'أنهيت الحفظ في ملف والتحقق من الإدخال.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and the catalogue and loans were '
              'still there.',
          'أعدت تشغيل التطبيق وكان الفهرس والإعارات ما تزال موجودة.',
        ),
        LocalizedText(
          'Borrowing an already-borrowed book is refused with a '
              'clear message.',
          'إعارة كتاب مُعار بالفعل تُرفض برسالة واضحة.',
        ),
        LocalizedText(
          'A duplicate id and a letter typed at the menu do not '
              'crash the app.',
          'المعرّف المكرر وحرف يُكتب في القائمة لا يُسقطان التطبيق.',
        ),
        LocalizedText(
          'I can explain why I used both an ArrayList and a HashMap.',
          'أستطيع شرح سبب استخدامي ArrayList و HashMap معًا.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'javascript_capstone',
      courseId: 'javascript',
      title: LocalizedText('Browser Study Planner', 'مخطّط دراسة في المتصفح'),
      goal: LocalizedText(
        'Build a study-planner web app in plain HTML, CSS, and '
            'JavaScript that runs entirely in the browser and '
            'remembers tasks between visits.',
        'ابنِ تطبيق ويب لتخطيط الدراسة بـ HTML و CSS و '
            'JavaScript فقط، يعمل بالكامل في المتصفح ويتذكّر '
            'المهام بين الزيارات.',
      ),
      requirements: [
        LocalizedText(
          'Add, edit, complete, and delete study tasks with a '
              'title, due date, and priority.',
          'أضف مهام دراسة وعدّلها وأكملها واحذفها، مع عنوان '
              'وتاريخ استحقاق وأولوية.',
        ),
        LocalizedText(
          'Render the list from a state array; insert user text '
              'with textContent/createElement, never innerHTML.',
          'اعرض القائمة من مصفوفة حالة؛ وأدخل نص المستخدم بـ '
              'textContent أو createElement، لا innerHTML أبدًا.',
        ),
        LocalizedText(
          'Persist tasks in localStorage; corrupt stored data '
              'falls back to an empty list.',
          'احفظ المهام في localStorage؛ والبيانات التالفة تعود '
              'إلى قائمة فارغة.',
        ),
        LocalizedText(
          'Filter (all / due today / done) and sort by due date.',
          'صفِّ (الكل / مستحقة اليوم / منجزة) ورتّب حسب تاريخ '
              'الاستحقاق.',
        ),
        LocalizedText(
          'Form validation with a visible message, plus an '
              'empty-state message when there are no tasks.',
          'تحقق من النموذج مع رسالة ظاهرة، ورسالة حالة فارغة '
              'عند غياب المهام.',
        ),
        LocalizedText(
          'No framework and no backend: it works from a local '
              'file or a simple local server.',
          'دون إطار عمل ودون خادم: يعمل من ملف محلي أو خادم '
              'محلي بسيط.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Add/edit/complete/delete and rendering working.',
          'الإضافة والتعديل والإكمال والحذف والعرض تعمل.',
        ),
        LocalizedText(
          'localStorage persistence working across reloads.',
          'الحفظ في localStorage يعمل عبر إعادة التحميل.',
        ),
        LocalizedText(
          'Filters, sorting, validation, and empty state finished.',
          'أنهيت التصفية والترتيب والتحقق وحالة الفراغ.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I reloaded the page and my tasks were still there.',
          'أعدت تحميل الصفحة وكانت مهامي ما تزال موجودة.',
        ),
        LocalizedText(
          'A task titled with HTML like <b>hi</b> shows as plain '
              'text, not bold.',
          'مهمة عنوانها HTML مثل <b>hi</b> تظهر كنص عادي لا عريضًا.',
        ),
        LocalizedText(
          'Filter counts match a small sample I checked by hand.',
          'أعداد التصفية تطابق عيّنة صغيرة فحصتها يدويًا.',
        ),
        LocalizedText(
          'I can explain my state-to-render flow and how events '
              'update it.',
          'أستطيع شرح تدفق الحالة إلى العرض وكيف تحدّثه الأحداث.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'kotlin_capstone',
      courseId: 'kotlin',
      title: LocalizedText(
        'Console Flashcard Trainer',
        'مدرّب بطاقات تعليمية في وحدة التحكم',
      ),
      goal: LocalizedText(
        'Build a Kotlin console app that stores flashcards by '
            'deck, quizzes you in shuffled order, and saves your '
            'cards to a local file.',
        'ابنِ تطبيق Kotlin في وحدة التحكم يحفظ البطاقات حسب '
            'المجموعة، ويختبرك بترتيب مخلوط، ويحفظ بطاقاتك في '
            'ملف محلي.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, and delete cards (question, '
              'answer, deck) and to start a study session.',
          'قائمة لإضافة البطاقات وعرضها وحذفها (سؤال، جواب، '
              'مجموعة) وبدء جلسة دراسة.',
        ),
        LocalizedText(
          'A Card data class in a MutableList, grouped by deck '
              'with a Map for at least one view or statistic.',
          'فئة بيانات Card في MutableList، مجمّعة حسب المجموعة '
              'بـ Map لعرض أو إحصائية واحدة على الأقل.',
        ),
        LocalizedText(
          'Study mode shuffles the chosen deck, reveals each '
              'answer on request, records known/unknown, and '
              'prints a score summary.',
          'وضع الدراسة يخلط المجموعة المختارة، ويكشف كل جواب '
              'عند الطلب، ويسجّل معروف/غير معروف، ويطبع ملخص نتيجة.',
        ),
        LocalizedText(
          'Persist to a tab-separated text file using only the '
              'standard library; reject tabs inside card text and '
              'handle a missing file.',
          'احفظ في ملف نصي مفصول بـ Tab بالمكتبة القياسية فقط؛ '
              'وارفض Tab داخل نص البطاقة وتعامل مع غياب الملف.',
        ),
        LocalizedText(
          'Null-safe input handling (readlnOrNull and friends): '
              'end-of-input and empty answers never crash it.',
          'معالجة إدخال آمنة من الفراغ (readlnOrNull وما شابه): '
              'نهاية الإدخال والأجوبة الفارغة لا تُسقطه أبدًا.',
        ),
        LocalizedText(
          'Use a when expression for the menu and at least one '
              'extension function or higher-order collection call '
              '(filter/map/count).',
          'استخدم تعبير when للقائمة ودالة إضافية واحدة على '
              'الأقل أو استدعاء مجموعة عالي المستوى '
              '(filter/map/count).',
        ),
      ],
      milestones: [
        LocalizedText(
          'Card management working in memory.',
          'إدارة البطاقات تعمل في الذاكرة.',
        ),
        LocalizedText(
          'Study mode with shuffle and score summary working.',
          'وضع الدراسة مع الخلط وملخص النتيجة يعمل.',
        ),
        LocalizedText(
          'File persistence and deck statistics finished.',
          'أنهيت الحفظ في ملف وإحصائيات المجموعات.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my cards were still there.',
          'أعدت تشغيل التطبيق وكانت بطاقاتي ما تزال موجودة.',
        ),
        LocalizedText(
          'Studying an empty deck shows a friendly message, '
              'not a crash.',
          'دراسة مجموعة فارغة تعرض رسالة لطيفة لا انهيارًا.',
        ),
        LocalizedText(
          'The score summary matches the answers I marked.',
          'ملخص النتيجة يطابق الأجوبة التي علّمتها.',
        ),
        LocalizedText(
          'I can explain data classes and where null safety '
              'protected my input handling.',
          'أستطيع شرح فئات البيانات وأين حمى أمان الفراغ '
              'معالجتي للإدخال.',
        ),
      ],
      estimatedHours: 7,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'php_capstone',
      courseId: 'php',
      title: LocalizedText(
        'Local Guestbook with Safe Forms',
        'سجل زوار محلي بنماذج آمنة',
      ),
      goal: LocalizedText(
        'Build a small guestbook web app that runs on your own '
            'computer with PHP\'s built-in server (php -S localhost) '
            'and stores entries in a local JSON file. It is a '
            'learning build, not production hosting.',
        'ابنِ تطبيق ويب صغيرًا لسجل زوار يعمل على حاسوبك '
            'بخادم PHP المدمج (php -S localhost) ويحفظ القيود في '
            'ملف JSON محلي. إنه بناء تعليمي لا استضافة إنتاجية.',
      ),
      requirements: [
        LocalizedText(
          'A page listing entries newest-first and a form to add '
              'one (name, message, date added automatically).',
          'صفحة تعرض القيود من الأحدث أولًا ونموذج لإضافة قيد '
              '(الاسم، الرسالة، ويُضاف التاريخ تلقائيًا).',
        ),
        LocalizedText(
          'Server-side validation (required fields, sensible '
              'length limits) that redisplays the form with errors '
              'and the typed values kept.',
          'تحقق من جهة الخادم (حقول مطلوبة وحدود طول معقولة) '
              'يعيد عرض النموذج مع الأخطاء والقيم المكتوبة محفوظة.',
        ),
        LocalizedText(
          'Every value printed to the page is escaped with '
              'htmlspecialchars.',
          'كل قيمة تُطبع في الصفحة تُهرَّب بـ htmlspecialchars.',
        ),
        LocalizedText(
          'Entries stored in a JSON file written with LOCK_EX; '
              'a missing or corrupt file starts empty with a note.',
          'القيود محفوظة في ملف JSON يُكتب بـ LOCK_EX؛ والملف '
              'المفقود أو التالف يبدأ فارغًا مع ملاحظة.',
        ),
        LocalizedText(
          'Search entries by name or message text (GET form), '
              'separate from adding (POST form).',
          'ابحث في القيود بالاسم أو نص الرسالة (نموذج GET)، '
              'منفصلًا عن الإضافة (نموذج POST).',
        ),
        LocalizedText(
          'Typed functions for loading, saving, validating, and '
              'rendering; no database and no framework needed.',
          'دوال مكتوبة الأنواع للتحميل والحفظ والتحقق والعرض؛ '
              'دون قاعدة بيانات ودون إطار عمل.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Listing and adding entries working locally.',
          'عرض القيود وإضافتها يعملان محليًا.',
        ),
        LocalizedText(
          'Validation and output escaping finished.',
          'أنهيت التحقق وتهريب المخرجات.',
        ),
        LocalizedText(
          'Search plus missing/corrupt-file handling finished.',
          'أنهيت البحث ومعالجة الملف المفقود أو التالف.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the local server and entries were still '
              'there.',
          'أعدت تشغيل الخادم المحلي وكانت القيود ما تزال موجودة.',
        ),
        LocalizedText(
          'A message containing <script>alert(1)</script> shows '
              'as text and runs nothing.',
          'رسالة فيها <script>alert(1)</script> تظهر كنص ولا '
              'تشغّل شيئًا.',
        ),
        LocalizedText(
          'Empty and over-long submissions are rejected with '
              'the form values kept.',
          'الإرسال الفارغ والطويل جدًا يُرفضان مع بقاء قيم النموذج.',
        ),
        LocalizedText(
          'I can explain GET versus POST here and why escaping '
              'output matters.',
          'أستطيع شرح GET مقابل POST هنا ولماذا يهم تهريب '
              'المخرجات.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'python_capstone',
      courseId: 'python',
      title: LocalizedText(
        'Command-Line Expense Tracker',
        'متتبّع مصروفات في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Python command-line app that records expenses, '
            'saves them to a local file, and summarises spending '
            'by month and category.',
        'ابنِ تطبيق Python في سطر الأوامر يسجّل المصروفات، '
            'ويحفظها في ملف محلي، ويلخّص الإنفاق حسب الشهر والفئة.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, and delete expenses (amount, '
              'category, date, note) and to exit.',
          'قائمة لإضافة المصروفات وعرضها وحذفها (المبلغ، الفئة، '
              'التاريخ، ملاحظة) والخروج.',
        ),
        LocalizedText(
          'Expenses modelled as dicts or a dataclass, with one '
              'function per action.',
          'المصروفات ممثّلة بـ dict أو dataclass، مع دالة لكل إجراء.',
        ),
        LocalizedText(
          'Save and load a JSON or CSV file; a missing or '
              'corrupt file is handled with a message, not a '
              'traceback.',
          'احفظ وحمّل ملف JSON أو CSV؛ والملف المفقود أو '
              'التالف يُعالج برسالة لا بتتبّع خطأ.',
        ),
        LocalizedText(
          'Reports: total for a chosen month, total per '
              'category, and the single biggest expense.',
          'تقارير: مجموع شهر مختار، والمجموع لكل فئة، وأكبر '
              'مصروف منفرد.',
        ),
        LocalizedText(
          'Validate amount and date; typing letters where a '
              'number belongs does not crash the app.',
          'تحقق من المبلغ والتاريخ؛ وكتابة حروف مكان رقم لا '
              'تُسقط التطبيق.',
        ),
        LocalizedText(
          'A small check of the totals logic, for example a '
              'pytest test or asserts on sample data.',
          'فحص صغير لمنطق المجاميع، مثل اختبار pytest أو '
              'تأكيدات على بيانات عيّنة.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Add and list working in memory.',
          'الإضافة والعرض يعملان في الذاكرة.',
        ),
        LocalizedText(
          'File save/load working across restarts.',
          'الحفظ والتحميل من الملف يعملان عبر مرات التشغيل.',
        ),
        LocalizedText(
          'Reports, validation, and the totals check finished.',
          'أنهيت التقارير والتحقق وفحص المجاميع.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my expenses were still there.',
          'أعدت تشغيل التطبيق وكانت مصروفاتي ما تزال موجودة.',
        ),
        LocalizedText(
          'Monthly and category totals match a sample I added '
              'up by hand.',
          'مجاميع الشهر والفئات تطابق عيّنة جمعتها يدويًا.',
        ),
        LocalizedText(
          'A bad amount and a bad date are rejected without a '
              'traceback.',
          'المبلغ الخاطئ والتاريخ الخاطئ يُرفضان دون تتبّع خطأ.',
        ),
        LocalizedText(
          'I can explain my dict/dataclass choice and my file '
              'format choice.',
          'أستطيع شرح اختياري بين dict و dataclass واختياري '
              'لصيغة الملف.',
        ),
      ],
      estimatedHours: 6,
      difficulty: Difficulty.beginner,
    ),
    CapstoneProject(
      id: 'ruby_capstone',
      courseId: 'ruby',
      title: LocalizedText(
        'Command-Line Cookbook Manager',
        'مدير كتاب طبخ في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Ruby command-line app that manages recipes, '
            'searches them by ingredient, and saves them to a '
            'local JSON file.',
        'ابنِ تطبيق Ruby في سطر الأوامر يدير الوصفات، ويبحث '
            'فيها بالمكوّن، ويحفظها في ملف JSON محلي.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, search, and delete recipes '
              '(name, ingredients, minutes).',
          'قائمة لإضافة الوصفات وعرضها والبحث فيها وحذفها '
              '(الاسم، المكوّنات، الدقائق).',
        ),
        LocalizedText(
          'A Recipe class kept in an Array, with a Hash index '
              'by name for lookup and duplicate checks.',
          'فئة Recipe في Array، مع فهرس Hash حسب الاسم للبحث '
              'وفحص التكرار.',
        ),
        LocalizedText(
          'Persist with the standard-library JSON; a missing or '
              'corrupt file starts empty with a message.',
          'احفظ بـ JSON من المكتبة القياسية؛ والملف المفقود أو '
              'التالف يبدأ فارغًا مع رسالة.',
        ),
        LocalizedText(
          'Search by ingredient and filter by maximum cooking '
              'time.',
          'ابحث بالمكوّن وصفِّ حسب أقصى وقت طبخ.',
        ),
        LocalizedText(
          'Use blocks and Enumerable (map/select/sort_by) for '
              'listing and at least one report, such as the '
              'quickest recipes.',
          'استخدم الكتل و Enumerable (map/select/sort_by) للعرض '
              'وتقرير واحد على الأقل، مثل أسرع الوصفات.',
        ),
        LocalizedText(
          'Reject empty names, duplicate names, and non-numeric '
              'minutes without crashing.',
          'ارفض الأسماء الفارغة والمكررة والدقائق غير الرقمية '
              'دون انهيار.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Recipe management working in memory.',
          'إدارة الوصفات تعمل في الذاكرة.',
        ),
        LocalizedText(
          'JSON persistence working across restarts.',
          'الحفظ بـ JSON يعمل عبر مرات التشغيل.',
        ),
        LocalizedText(
          'Ingredient search, time filter, and report finished.',
          'أنهيت البحث بالمكوّن وتصفية الوقت والتقرير.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my recipes were still there.',
          'أعدت تشغيل التطبيق وكانت وصفاتي ما تزال موجودة.',
        ),
        LocalizedText(
          'Ingredient search returns exactly the recipes I '
              'expect from a sample set.',
          'البحث بالمكوّن يعيد بالضبط الوصفات المتوقعة من '
              'مجموعة عيّنة.',
        ),
        LocalizedText(
          'A duplicate name and letter-typed minutes are '
              'rejected calmly.',
          'الاسم المكرر والدقائق المكتوبة حروفًا يُرفضان بهدوء.',
        ),
        LocalizedText(
          'I can explain blocks and why I used symbols or '
              'string keys in my hashes.',
          'أستطيع شرح الكتل ولماذا استخدمت الرموز أو مفاتيح '
              'النصوص في الـ hashes.',
        ),
      ],
      estimatedHours: 6,
      difficulty: Difficulty.beginner,
    ),
    CapstoneProject(
      id: 'rust_capstone',
      courseId: 'rust',
      title: LocalizedText(
        'Command-Line Reading List Manager',
        'مدير قائمة قراءة في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Rust command-line app that tracks books and '
            'reading progress, using only the standard library and '
            'a local text file.',
        'ابنِ تطبيق Rust في سطر الأوامر يتتبّع الكتب وتقدّم '
            'القراءة، بالمكتبة القياسية فقط وملف نصي محلي.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, update progress on, finish, '
              'search, and remove books.',
          'قائمة لإضافة الكتب وعرضها وتحديث تقدّمها وإنهائها '
              'والبحث فيها وحذفها.',
        ),
        LocalizedText(
          'A Book struct and a Status enum (want to read / '
              'reading / finished) stored in a Vec.',
          'بنية Book وتعداد Status (أريد قراءته / أقرأه / '
              'أنهيته) محفوظة في Vec.',
        ),
        LocalizedText(
          'Reading progress as pages read of total pages, shown '
              'as a percentage.',
          'تقدّم القراءة كصفحات مقروءة من مجموع الصفحات، '
              'معروضًا كنسبة مئوية.',
        ),
        LocalizedText(
          'Result and Option for errors and lookups; no unwrap '
              'or panic on user or file input.',
          'استخدم Result و Option للأخطاء والبحث؛ دون unwrap '
              'أو panic مع إدخال المستخدم أو الملف.',
        ),
        LocalizedText(
          'Save and load a simple delimited text file with the '
              'standard library only (no external crates needed); '
              'a missing file starts empty.',
          'احفظ وحمّل ملفًا نصيًا بسيطًا مفصولًا بالمكتبة '
              'القياسية فقط (دون حزم خارجية)؛ والملف المفقود '
              'يبدأ فارغًا.',
        ),
        LocalizedText(
          'cargo fmt clean, and at least one unit test '
              '(cargo test) for progress or search logic.',
          'نظيف بـ cargo fmt، واختبار وحدة واحد على الأقل '
              '(cargo test) لمنطق التقدّم أو البحث.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Book model and menu working in memory.',
          'نموذج الكتاب والقائمة يعملان في الذاكرة.',
        ),
        LocalizedText(
          'File persistence with proper error handling.',
          'الحفظ في ملف مع معالجة صحيحة للأخطاء.',
        ),
        LocalizedText(
          'Progress percentage, search, and unit test finished.',
          'أنهيت نسبة التقدّم والبحث واختبار الوحدة.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my reading list was still '
              'there.',
          'أعدت تشغيل التطبيق وكانت قائمة قراءتي ما تزال موجودة.',
        ),
        LocalizedText(
          'Invalid page counts and menu choices never panic.',
          'أعداد الصفحات واختيارات القائمة غير الصالحة لا '
              'تسبّب panic أبدًا.',
        ),
        LocalizedText('cargo test passes.', 'ينجح أمر cargo test.'),
        LocalizedText(
          'I can explain ownership and borrowing in one of my '
              'functions, and where I avoided a needless clone.',
          'أستطيع شرح الملكية والاستعارة في إحدى دوالي، وأين '
              'تجنّبت نسخًا لا حاجة له.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'sql_capstone',
      courseId: 'sql',
      title: LocalizedText(
        'Library Database in SQLite',
        'قاعدة بيانات مكتبة في SQLite',
      ),
      goal: LocalizedText(
        'Design and build a small library database in a local '
            'SQLite file (sqlite3 command line or DB Browser): '
            'schema, sample data, and the queries a librarian '
            'actually needs. No server required.',
        'صمّم وابنِ قاعدة بيانات مكتبة صغيرة في ملف SQLite '
            'محلي (سطر أوامر sqlite3 أو DB Browser): مخطط وبيانات '
            'عيّنة والاستعلامات التي يحتاجها أمين المكتبة فعلًا. '
            'دون خادم.',
      ),
      requirements: [
        LocalizedText(
          'Tables for authors, books, members, and loans with '
              'primary keys, foreign keys, and NOT NULL / UNIQUE / '
              'CHECK constraints where they belong.',
          'جداول للمؤلفين والكتب والأعضاء والإعارات مع مفاتيح '
              'أساسية وخارجية وقيود NOT NULL و UNIQUE و CHECK '
              'حيث تنتمي.',
        ),
        LocalizedText(
          'Seed data: at least 10 books, 5 members, and loans '
              'that include returned, current, and overdue cases.',
          'بيانات أولية: 10 كتب و5 أعضاء على الأقل، وإعارات '
              'تشمل المُرجعة والحالية والمتأخرة.',
        ),
        LocalizedText(
          'Queries: available books, one member\'s loan history '
              '(JOIN), most-borrowed books (GROUP BY), and overdue '
              'loans with member names.',
          'استعلامات: الكتب المتاحة، وسجل إعارات عضو واحد '
              '(JOIN)، والأكثر إعارة (GROUP BY)، والإعارات '
              'المتأخرة مع أسماء الأعضاء.',
        ),
        LocalizedText(
          'A view such as current_loans that the overdue query '
              'or a report builds on.',
          'عرض (view) مثل current_loans يبني عليه استعلام '
              'المتأخرات أو تقرير.',
        ),
        LocalizedText(
          'Borrow and return written as transactions, plus an '
              'index on the loans table that a real query uses.',
          'الإعارة والإرجاع مكتوبان كمعاملتين (transactions)، '
              'مع فهرس على جدول الإعارات يستخدمه استعلام حقيقي.',
        ),
        LocalizedText(
          'Foreign keys actually enforced (PRAGMA foreign_keys '
              '= ON) and proven with a rejected insert.',
          'المفاتيح الخارجية مفعّلة فعلًا (PRAGMA foreign_keys '
              '= ON) ومُثبتة بإدخال مرفوض.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Schema created and seed data loaded without errors.',
          'أنشأت المخطط وحمّلت البيانات الأولية دون أخطاء.',
        ),
        LocalizedText(
          'JOIN and GROUP BY queries returning correct results.',
          'استعلامات JOIN و GROUP BY تعيد نتائج صحيحة.',
        ),
        LocalizedText(
          'View, index, and borrow/return transactions finished.',
          'أنهيت العرض والفهرس ومعاملتي الإعارة والإرجاع.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'Inserting a loan for a non-existent book or member '
              'is rejected.',
          'إدخال إعارة لكتاب أو عضو غير موجود يُرفض.',
        ),
        LocalizedText(
          'The overdue list matches what I expect from my seed '
              'data, checked by hand.',
          'قائمة المتأخرات تطابق ما أتوقعه من بياناتي الأولية، '
              'وفحصتها يدويًا.',
        ),
        LocalizedText(
          'Returning a book makes it show as available again.',
          'إرجاع كتاب يجعله يظهر متاحًا من جديد.',
        ),
        LocalizedText(
          'I can explain why authors are their own table '
              '(normalisation) instead of text on each book.',
          'أستطيع شرح لماذا المؤلفون جدول مستقل (التطبيع) بدل '
              'نص على كل كتاب.',
        ),
      ],
      estimatedHours: 6,
      difficulty: Difficulty.beginner,
    ),
    CapstoneProject(
      id: 'swift_capstone',
      courseId: 'swift',
      title: LocalizedText(
        'Command-Line Reading Tracker',
        'متتبّع قراءة في سطر الأوامر',
      ),
      goal: LocalizedText(
        'Build a Swift command-line package (swift run) that '
            'tracks books and reading progress and stores them as '
            'JSON with Codable. You need a Swift toolchain: Xcode '
            'on a Mac, or Swift from swift.org on Linux/Windows.',
        'ابنِ حزمة Swift في سطر الأوامر (swift run) تتتبّع '
            'الكتب وتقدّم القراءة وتحفظها JSON بـ Codable. تحتاج '
            'أدوات Swift: ‏Xcode على Mac، أو Swift من swift.org '
            'على Linux/Windows.',
      ),
      requirements: [
        LocalizedText(
          'A menu to add, list, update progress on, finish, and '
              'remove books.',
          'قائمة لإضافة الكتب وعرضها وتحديث تقدّمها وإنهائها '
              'وحذفها.',
        ),
        LocalizedText(
          'A Book struct and a Status enum, both Codable, saved '
              'to a local JSON file; a missing file starts empty.',
          'بنية Book وتعداد Status، كلاهما Codable، محفوظة في '
              'ملف JSON محلي؛ والملف المفقود يبدأ فارغًا.',
        ),
        LocalizedText(
          'Optionals handled with guard let / if let; no force '
              'unwrap (!) on user or file data.',
          'القيم الاختيارية تُعالج بـ guard let و if let؛ دون '
              'فكّ قسري (!) لبيانات المستخدم أو الملف.',
        ),
        LocalizedText(
          'Filter and sort (by status, title, or progress) plus '
              'statistics: finished count and total pages read.',
          'تصفية وترتيب (حسب الحالة أو العنوان أو التقدّم) مع '
              'إحصائيات: عدد المُنهى ومجموع الصفحات المقروءة.',
        ),
        LocalizedText(
          'At least one protocol or extension that earns its '
              'place, for example a summary line for each book.',
          'بروتوكول أو امتداد واحد على الأقل يستحق مكانه، مثل '
              'سطر ملخص لكل كتاب.',
        ),
        LocalizedText(
          'A test (swift test) or plain checks for the progress '
              'calculation.',
          'اختبار (swift test) أو فحوص بسيطة لحساب التقدّم.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Book model and menu working in memory.',
          'نموذج الكتاب والقائمة يعملان في الذاكرة.',
        ),
        LocalizedText(
          'Codable JSON persistence working across restarts.',
          'الحفظ بـ Codable JSON يعمل عبر مرات التشغيل.',
        ),
        LocalizedText(
          'Statistics, filtering, and the progress test finished.',
          'أنهيت الإحصائيات والتصفية واختبار التقدّم.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'I restarted the app and my books were still there.',
          'أعدت تشغيل التطبيق وكانت كتبي ما تزال موجودة.',
        ),
        LocalizedText(
          'Progress beyond the total pages is rejected or '
              'clamped with a clear message.',
          'التقدّم الذي يتجاوز مجموع الصفحات يُرفض أو يُحدّ برسالة '
              'واضحة.',
        ),
        LocalizedText(
          'swift test (or my plain checks) passes.',
          'ينجح swift test (أو فحوصي البسيطة).',
        ),
        LocalizedText(
          'I can explain struct versus class here and where '
              'optionals protected me.',
          'أستطيع شرح struct مقابل class هنا وأين حمتني القيم '
              'الاختيارية.',
        ),
      ],
      estimatedHours: 7,
      difficulty: Difficulty.intermediate,
    ),
    CapstoneProject(
      id: 'typescript_capstone',
      courseId: 'typescript',
      title: LocalizedText(
        'Typed Study Session Tracker',
        'متتبّع جلسات دراسة مكتوب الأنواع',
      ),
      goal: LocalizedText(
        'Build a browser app in TypeScript (compiled with tsc, '
            'plain HTML/CSS, no framework or backend) that logs '
            'study sessions and shows progress toward a weekly goal.',
        'ابنِ تطبيق متصفح بـ TypeScript (يُترجم بـ tsc، مع '
            'HTML/CSS بسيطين، دون إطار عمل أو خادم) يسجّل جلسات '
            'الدراسة ويعرض التقدّم نحو هدف أسبوعي.',
      ),
      requirements: [
        LocalizedText(
          'Interfaces/types for a session (subject, minutes, '
              'date) and a union type for its mode or status, '
              'compiled with strict mode on.',
          'واجهات وأنواع للجلسة (المادة، الدقائق، التاريخ) '
              'ونوع اتحادي لوضعها أو حالتها، مع تفعيل الوضع '
              'الصارم strict.',
        ),
        LocalizedText(
          'Add, list, and delete sessions; totals per subject '
              'and progress toward a weekly minutes goal.',
          'أضف الجلسات واعرضها واحذفها؛ مع مجاميع لكل مادة '
              'وتقدّم نحو هدف دقائق أسبوعي.',
        ),
        LocalizedText(
          'Persist in localStorage and validate the parsed JSON '
              'at runtime (it starts as unknown), with a safe '
              'fallback if it is corrupt.',
          'احفظ في localStorage وتحقق من JSON المحلّل وقت '
              'التشغيل (يبدأ unknown)، مع بديل آمن إن كان تالفًا.',
        ),
        LocalizedText(
          'No any in your own code (a justified exception must '
              'be commented); use a generic helper or a utility '
              'type such as Partial for editing.',
          'دون any في شيفرتك (والاستثناء المبرر يُعلَّق عليه)؛ '
              'واستخدم دالة عامة أو نوع أداة مثل Partial للتعديل.',
        ),
        LocalizedText(
          'Render user text with textContent, never innerHTML, '
              'and validate the form (positive minutes, subject '
              'required).',
          'اعرض نص المستخدم بـ textContent لا innerHTML أبدًا، '
              'وتحقق من النموذج (دقائق موجبة ومادة مطلوبة).',
        ),
        LocalizedText(
          'A tsconfig you can explain, and the compiled '
              'JavaScript runs from a local file or simple server.',
          'ملف tsconfig تستطيع شرحه، و JavaScript المُترجمة '
              'تعمل من ملف محلي أو خادم بسيط.',
        ),
      ],
      milestones: [
        LocalizedText(
          'Types plus add/list/delete and rendering working.',
          'الأنواع مع الإضافة والعرض والحذف والعرض المرئي تعمل.',
        ),
        LocalizedText(
          'localStorage persistence with runtime validation.',
          'الحفظ في localStorage مع التحقق وقت التشغيل.',
        ),
        LocalizedText(
          'Subject totals, weekly goal, and strict-mode polish.',
          'مجاميع المواد والهدف الأسبوعي ولمسات الوضع الصارم.',
        ),
      ],
      selfCheck: [
        LocalizedText(
          'tsc --noEmit passes with strict mode on.',
          'ينجح tsc --noEmit مع تفعيل الوضع الصارم.',
        ),
        LocalizedText(
          'I reloaded the page and sessions persisted; corrupt '
              'stored data falls back safely.',
          'أعدت تحميل الصفحة وبقيت الجلسات؛ والبيانات التالفة '
              'تعود لبديل آمن.',
        ),
        LocalizedText(
          'Subject totals and goal progress match a hand-checked '
              'sample.',
          'مجاميع المواد وتقدّم الهدف يطابقان عيّنة فحصتها يدويًا.',
        ),
        LocalizedText(
          'I can explain why runtime validation is still needed '
              'even with TypeScript types.',
          'أستطيع شرح لماذا ما يزال التحقق وقت التشغيل لازمًا '
              'رغم أنواع TypeScript.',
        ),
      ],
      estimatedHours: 8,
      difficulty: Difficulty.intermediate,
    ),
  ];

  /// The capstone for [courseId], or null if the track has none
  /// (unknown course id). Every shipped track has exactly one.
  static CapstoneProject? forCourse(String courseId) {
    for (final project in all) {
      if (project.courseId == courseId) return project;
    }
    return null;
  }
}
