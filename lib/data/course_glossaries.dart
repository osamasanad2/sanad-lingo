import '../models/glossary_term_model.dart';

/// The per-course glossary catalog: the key terms of every
/// course track (16), in the same order as
/// `CourseDataService`'s course id list.
///
/// Terms live in Dart rather than an asset JSON file so they
/// are compile-time constants: no pubspec registration, no
/// async load, and a typo is a compile error instead of a
/// runtime parse failure (the same trade-off as
/// `capstone_projects.dart`).
///
/// Each term stays in English because lesson questions are
/// written in English; the definition is English plus a real
/// Arabic explanation. Spanish and French learners fall back
/// to the English definition (see [GlossaryTerm]); the
/// surrounding UI chrome is translated in all four locales
/// via the `glossary` / `glossary_intro` l10n keys.

class CourseGlossaries {
  CourseGlossaries._();

  /// Glossary terms by course id, in catalog order.
  static const Map<String, List<GlossaryTerm>> byCourse = {
    'cpp': [
      GlossaryTerm(
        "pointer",
        "A variable that stores the memory address of another value, written with * in its type, e.g. int*.",
        "متغير يخزّن عنوان قيمة أخرى في الذاكرة، ويُكتب بنجمة في نوعه مثل int*.",
      ),
      GlossaryTerm(
        "reference",
        "An alias for an existing variable, declared with &; using it is using the original variable itself.",
        "اسم آخر لمتغير موجود يُعلن بعلامة &، واستخدامه يعني استخدام المتغير الأصلي نفسه.",
      ),
      GlossaryTerm(
        "RAII",
        "Resource Acquisition Is Initialization: a resource is acquired in a constructor and released automatically in the destructor when the object goes out of scope.",
        "مبدأ يعني أن المورد يُقتنى في المُنشئ ويُحرَّر تلقائيًا في المدمّر عند خروج الكائن من النطاق.",
      ),
      GlossaryTerm(
        "constructor",
        "A special member function, named like the class, that runs automatically when an object is created to initialize it.",
        "دالة عضو خاصة تحمل اسم الفئة نفسه وتعمل تلقائيًا عند إنشاء الكائن لتهيئته.",
      ),
      GlossaryTerm(
        "destructor",
        "A special member function (~ClassName) that runs automatically when an object is destroyed, used to release its resources.",
        "دالة عضو خاصة تعمل تلقائيًا عند تدمير الكائن، وتُستخدم لتحرير موارده.",
      ),
      GlossaryTerm(
        "template",
        "A blueprint for generating functions or classes for different types, e.g. template <typename T>, checked at compile time.",
        "قالب لتوليد دوال أو فئات لأنواع مختلفة، ويُفحص وقت الترجمة.",
      ),
      GlossaryTerm(
        "STL",
        "The Standard Template Library: the standard containers (vector, map), algorithms (sort, find) and iterators that ship with C++.",
        "المكتبة القياسية للقوالب: الحاويات والخوارزميات والمكرّرات الجاهزة التي تأتي مع اللغة.",
      ),
      GlossaryTerm(
        "std::vector",
        "A resizable array-like container from the standard library that manages its own memory and knows its size.",
        "حاوية تشبه المصفوفة قابلة لتغيير الحجم من المكتبة القياسية، تدير ذاكرتها بنفسها وتعرف حجمها.",
      ),
      GlossaryTerm(
        "iterator",
        "An object that points to an element in a container and can move to the next one, letting algorithms traverse any container uniformly.",
        "كائن يشير إلى عنصر داخل حاوية ويمكنه الانتقال إلى العنصر التالي، فيسمح بعبور أي حاوية بطريقة موحّدة.",
      ),
      GlossaryTerm(
        "namespace",
        "A named scope that groups declarations to avoid name collisions, e.g. std::cout uses the std namespace.",
        "نطاق مسمّى يجمع التصريحات لتجنّب تصادم الأسماء، مثل std في std::cout.",
      ),
      GlossaryTerm(
        "header file",
        "A file (.h/.hpp) containing declarations shared between source files, pulled in with #include.",
        "ملف يحتوي تصريحات مشتركة بين ملفات المصدر، ويُضمَّن بأمر #include.",
      ),
      GlossaryTerm(
        "smart pointer",
        "An object such as std::unique_ptr or std::shared_ptr that owns a heap object and deletes it automatically, preventing leaks.",
        "كائن مثل unique_ptr أو shared_ptr يمتلك كائنًا في الذاكرة الديناميكية ويحذفه تلقائيًا فيمنع تسرّب الذاكرة.",
      ),
      GlossaryTerm(
        "move semantics",
        "Transferring ownership of a resource from one object to another instead of copying it, using rvalue references (&&) and std::move.",
        "نقل ملكية مورد من كائن إلى آخر بدل نسخه، باستخدام مراجع القيم المؤقتة ودالة std::move.",
      ),
      GlossaryTerm(
        "lambda expression",
        "An anonymous function defined inline, e.g. [](int x) { return x * 2; }, often passed to algorithms.",
        "دالة مجهولة الاسم تُعرَّف في مكانها مباشرة، وتُمرَّر غالبًا إلى الخوارزميات.",
      ),
      GlossaryTerm(
        "virtual function",
        "A member function that derived classes can override; calls through a base pointer or reference dispatch to the actual object's version at runtime.",
        "دالة عضو تستطيع الفئات المشتقة تجاوزها، والاستدعاء عبر مؤشر الأساس يصل إلى نسخة الكائن الفعلي وقت التشغيل.",
      ),
      GlossaryTerm(
        "operator overloading",
        "Giving operators such as + or == a custom meaning for your own class types.",
        "إعطاء عوامل مثل + أو == معنى مخصصًا لأنواع الفئات التي تعرّفها بنفسك.",
      ),
      GlossaryTerm(
        "undefined behavior",
        "Code the standard gives no meaning to (e.g. reading past an array's end); the program may crash, corrupt data, or appear to work.",
        "كود لا يعطيه المعيار أي معنى، مثل القراءة بعد نهاية مصفوفة؛ فقد ينهار البرنامج أو يتلف البيانات أو يبدو سليمًا.",
      ),
      GlossaryTerm(
        "const",
        "A qualifier meaning a value cannot be modified after initialization; const references and const member functions promise not to change data.",
        "وصف يعني أن القيمة لا يمكن تعديلها بعد تهيئتها، والمرجع الثابت يعد بعدم تغيير البيانات.",
      ),
    ],
    'csharp': [
      GlossaryTerm(
        "namespace",
        "A named grouping of types that prevents name collisions; you import one with a using directive.",
        "تجميع مسمّى للأنواع يمنع تصادم الأسماء، ويُستورد بتوجيه using.",
      ),
      GlossaryTerm(
        "class",
        "A reference-type blueprint defining fields, properties and methods; objects are created from it with new.",
        "مخطط من نوع مرجعي يعرّف الحقول والخصائص والدوال، وتُنشأ الكائنات منه بكلمة new.",
      ),
      GlossaryTerm(
        "interface",
        "A contract listing members a class must implement, without providing their implementation (except default members).",
        "عقد يسرد الأعضاء التي يجب على الفئة تنفيذها دون تقديم تنفيذها.",
      ),
      GlossaryTerm(
        "property",
        "A member accessed like a field but backed by get/set accessors, so you can validate or compute the value.",
        "عضو يُستخدم كأنه حقل لكنه مدعوم بدالتي get وset، فيمكن التحقق من القيمة أو حسابها.",
      ),
      GlossaryTerm(
        "delegate",
        "A type that represents a reference to a method with a given signature, so methods can be passed as values.",
        "نوع يمثّل مرجعًا إلى دالة ذات توقيع محدد، فيمكن تمرير الدوال كقيم.",
      ),
      GlossaryTerm(
        "event",
        "A notification mechanism built on delegates: other code subscribes with += and is called when the event is raised.",
        "آلية إشعار مبنية على المفوّضات: تشترك فيها أجزاء أخرى بعلامة += وتُستدعى عند إطلاق الحدث.",
      ),
      GlossaryTerm(
        "LINQ",
        "Language Integrated Query: query syntax and extension methods (Where, Select, OrderBy) for filtering and transforming collections and data.",
        "استعلام مدمج في اللغة: صيغة ودوال لتصفية المجموعات والبيانات وتحويلها وترتيبها.",
      ),
      GlossaryTerm(
        "async / await",
        "Keywords for asynchronous code: an async method returns a Task, and await pauses it until the awaited operation finishes without blocking the thread.",
        "كلمتان للبرمجة غير المتزامنة: الدالة ترجع مهمة، وكلمة await توقفها حتى تنتهي العملية دون حظر الخيط.",
      ),
      GlossaryTerm(
        "Task",
        "An object representing an asynchronous operation that will complete later, possibly with a result (Task<T>).",
        "كائن يمثّل عملية غير متزامنة ستكتمل لاحقًا، وربما بنتيجة.",
      ),
      GlossaryTerm(
        "nullable type",
        "A value type that can also hold null, written with ?, e.g. int?; reference types are nullable by default unless annotated.",
        "نوع قيمي يمكنه أيضًا حمل قيمة فارغة null ويُكتب بعلامة استفهام.",
      ),
      GlossaryTerm(
        "generics",
        "Type parameters such as List<T> that let one class or method work with many types while keeping compile-time type safety.",
        "معاملات نوع تسمح لفئة أو دالة واحدة بالعمل مع أنواع كثيرة مع الحفاظ على سلامة الأنواع وقت الترجمة.",
      ),
      GlossaryTerm(
        "attribute",
        "Metadata attached to code in square brackets, e.g. [Obsolete], read by the compiler, runtime or tools.",
        "بيانات وصفية تُلصق بالكود بين قوسين مربعين ويقرؤها المترجم أو وقت التشغيل أو الأدوات.",
      ),
      GlossaryTerm(
        "assembly",
        "The compiled unit of .NET code (a .dll or .exe) containing types and metadata, loaded by the runtime.",
        "وحدة الكود المترجمة في بيئة .NET وتحتوي الأنواع والبيانات الوصفية ويحمّلها وقت التشغيل.",
      ),
      GlossaryTerm(
        "garbage collection",
        "Automatic memory management: the runtime reclaims objects that are no longer reachable, so you rarely free memory manually.",
        "إدارة تلقائية للذاكرة: يستعيد وقت التشغيل الكائنات التي لم تعد قابلة للوصول، فلا تحرّر الذاكرة يدويًا غالبًا.",
      ),
      GlossaryTerm(
        "value type",
        "A type (struct, int, bool) whose variable holds the data itself; assignment copies the value.",
        "نوع يحتفظ متغيره بالبيانات نفسها، والإسناد ينسخ القيمة.",
      ),
      GlossaryTerm(
        "reference type",
        "A type (class, string, array) whose variable holds a reference to an object on the heap; assignment copies the reference.",
        "نوع يحتفظ متغيره بمرجع إلى كائن في الذاكرة الديناميكية، والإسناد ينسخ المرجع لا الكائن.",
      ),
      GlossaryTerm(
        "extension method",
        "A static method that appears to be an instance method of another type, declared with this on its first parameter.",
        "دالة ثابتة تبدو كأنها دالة عضو في نوع آخر، وتُعلن بكلمة this على أول معامل.",
      ),
      GlossaryTerm(
        "pattern matching",
        "Testing a value's shape and extracting parts in one expression, e.g. if (obj is string s) or a switch expression.",
        "فحص شكل القيمة واستخراج أجزائها في تعبير واحد، مثل فحص النوع داخل شرط أو تعبير switch.",
      ),
    ],
    'css': [
      GlossaryTerm(
        "selector",
        "The part of a CSS rule that chooses which elements to style, e.g. .card, #title or p > a.",
        "جزء قاعدة CSS الذي يختار العناصر المراد تنسيقها، مثل اسم فئة أو معرّف.",
      ),
      GlossaryTerm(
        "specificity",
        "The weight that decides which rule wins when several selectors target the same element: inline styles beat IDs, IDs beat classes, classes beat element names.",
        "الوزن الذي يقرر أي قاعدة تفوز عند تعارضها على العنصر نفسه: المعرّف أقوى من الفئة، والفئة أقوى من اسم العنصر.",
      ),
      GlossaryTerm(
        "cascade",
        "The process that combines styles from all sources and resolves conflicts using origin, importance (!important), specificity and source order.",
        "العملية التي تجمع الأنماط من كل المصادر وتحسم التعارض بالأهمية والقوة وترتيب الظهور.",
      ),
      GlossaryTerm(
        "box model",
        "Every element is a box of content, padding, border and margin; width/height apply to the content unless box-sizing: border-box is set.",
        "كل عنصر صندوق مكوّن من المحتوى والحشوة والحد والهامش، والعرض يخص المحتوى ما لم يُضبط box-sizing.",
      ),
      GlossaryTerm(
        "Flexbox",
        "A one-dimensional layout system (display: flex) that arranges items in a row or column and distributes space between them.",
        "نظام تخطيط أحادي البعد يرتّب العناصر في صف أو عمود ويوزّع المساحة بينها.",
      ),
      GlossaryTerm(
        "Grid",
        "A two-dimensional layout system (display: grid) that places items in rows and columns you define.",
        "نظام تخطيط ثنائي الأبعاد يضع العناصر في صفوف وأعمدة تعرّفها بنفسك.",
      ),
      GlossaryTerm(
        "media query",
        "A conditional block (@media) that applies styles only when conditions such as screen width match, enabling responsive design.",
        "كتلة شرطية تطبّق الأنماط فقط عند تحقق شروط مثل عرض الشاشة، فتتيح التصميم المتجاوب.",
      ),
      GlossaryTerm(
        "pseudo-class",
        "A keyword after a colon selecting elements in a state or position, e.g. :hover, :first-child, :nth-child(2).",
        "كلمة بعد نقطتين تختار العناصر في حالة أو موضع معين، مثل عند تمرير المؤشر أو العنصر الأول.",
      ),
      GlossaryTerm(
        "pseudo-element",
        "A keyword with :: that styles a part of an element or inserts generated content, e.g. ::before, ::first-line.",
        "كلمة بنقطتين مزدوجتين تنسّق جزءًا من العنصر أو تُدخل محتوى مولّدًا قبله أو بعده.",
      ),
      GlossaryTerm(
        "custom property",
        "A CSS variable declared as --main-color: blue; and used with var(--main-color), inheriting through the tree.",
        "متغير في CSS يُعلن بشرطتين ويُستخدم بدالة var، ويرث قيمته عبر شجرة العناصر.",
      ),
      GlossaryTerm(
        "margin",
        "Transparent space outside an element's border, pushing neighboring elements away; vertical margins can collapse.",
        "مساحة شفافة خارج حد العنصر تدفع العناصر المجاورة بعيدًا، والهوامش العمودية قد تنهار وتندمج.",
      ),
      GlossaryTerm(
        "padding",
        "Space inside an element, between its content and its border; it takes the element's background color.",
        "مساحة داخل العنصر بين محتواه وحده، وتأخذ لون خلفية العنصر.",
      ),
      GlossaryTerm(
        "display",
        "The property controlling how an element generates boxes: block, inline, flex, grid, none (removed from layout), and more.",
        "الخاصية التي تتحكم في كيفية ظهور العنصر: كتلة أو سطري أو مرن أو شبكة أو مخفي تمامًا.",
      ),
      GlossaryTerm(
        "position",
        "The property controlling placement: static (normal flow), relative, absolute (against nearest positioned ancestor), fixed (against viewport) or sticky.",
        "الخاصية التي تتحكم في موضع العنصر: عادي أو نسبي أو مطلق أو ثابت بالنسبة لنافذة العرض.",
      ),
      GlossaryTerm(
        "z-index",
        "The stacking order of positioned elements along the z axis; higher values paint on top, within the same stacking context.",
        "ترتيب تراكب العناصر المموضعة فوق بعضها؛ القيمة الأعلى تظهر في الأعلى.",
      ),
      GlossaryTerm(
        "inheritance",
        "Some properties (color, font) pass automatically from parent to children unless overridden; others (margin, border) do not.",
        "بعض الخصائص مثل اللون والخط تنتقل تلقائيًا من الأب إلى الأبناء، وأخرى مثل الهامش لا تنتقل.",
      ),
      GlossaryTerm(
        "transition",
        "Smooth animation between two states of a property over a duration, e.g. transition: opacity .3s, triggered by a state change.",
        "حركة ناعمة بين حالتين لخاصية خلال مدة محددة، تُطلَق عند تغيّر الحالة.",
      ),
      GlossaryTerm(
        "animation",
        "Keyframe-based motion (@keyframes) that runs through defined steps, can repeat, and does not need a state change to start.",
        "حركة مبنية على إطارات مفتاحية تمر بخطوات معرّفة ويمكن تكرارها دون الحاجة لتغيّر حالة.",
      ),
    ],
    'dart': [
      GlossaryTerm(
        "null safety",
        "Dart's guarantee that a variable cannot hold null unless its type allows it (String?), so null errors are caught at compile time.",
        "ضمان في اللغة أن المتغير لا يحمل قيمة فارغة ما لم يسمح نوعه بذلك، فتُكتشف أخطاء الفراغ وقت الترجمة.",
      ),
      GlossaryTerm(
        "final",
        "A variable that can be assigned only once; its value is decided at runtime and then fixed.",
        "متغير يُسند مرة واحدة فقط؛ تُحدَّد قيمته وقت التشغيل ثم تثبت.",
      ),
      GlossaryTerm(
        "const",
        "A compile-time constant: the value must be known before the program runs, and identical const values are canonicalized to one instance.",
        "ثابت وقت الترجمة: يجب معرفة قيمته قبل التشغيل، والقيم المتماثلة منه تشترك في نسخة واحدة.",
      ),
      GlossaryTerm(
        "late",
        "A promise that a non-nullable variable will be initialized before first use, checked at runtime instead of compile time.",
        "وعد بأن متغيرًا غير قابل للفراغ سيُهيَّأ قبل أول استخدام، ويُفحص ذلك وقت التشغيل.",
      ),
      GlossaryTerm(
        "Future",
        "An object representing a value (or error) that will be available later, the result of an asynchronous operation.",
        "كائن يمثّل قيمة أو خطأ سيتوفر لاحقًا كنتيجة لعملية غير متزامنة.",
      ),
      GlossaryTerm(
        "Stream",
        "A sequence of asynchronous events over time, listened to with listen or await for.",
        "سلسلة أحداث غير متزامنة عبر الزمن، يُستمع إليها أو تُنتظر بحلقة خاصة.",
      ),
      GlossaryTerm(
        "async / await",
        "Marking a function async makes it return a Future; await pauses it until another Future completes, without blocking the isolate.",
        "تعليم الدالة بأنها غير متزامنة يجعلها ترجع قيمة مستقبلية، وكلمة await توقفها حتى تكتمل دون حظر التنفيذ.",
      ),
      GlossaryTerm(
        "mixin",
        "Reusable code added to a class with the with keyword, sharing methods without inheritance.",
        "كود قابل لإعادة الاستخدام يُضاف إلى فئة بكلمة with فيشارك الدوال دون وراثة.",
      ),
      GlossaryTerm(
        "extension",
        "A way to add methods to an existing type you do not own, e.g. extension on String, without subclassing it.",
        "طريقة لإضافة دوال إلى نوع موجود لا تملكه دون إنشاء فئة فرعية منه.",
      ),
      GlossaryTerm(
        "named parameter",
        "A parameter passed by name in braces, e.g. greet(name: 'Sara'), making call sites self-documenting; optional unless required.",
        "معامل يُمرَّر باسمه داخل قوسين معقوفين فيصبح الاستدعاء واضحًا، وهو اختياري ما لم يُشترط.",
      ),
      GlossaryTerm(
        "required",
        "A keyword making a named parameter mandatory, so omitting it is a compile-time error.",
        "كلمة تجعل المعامل المسمّى إلزاميًا، فحذفه خطأ وقت الترجمة.",
      ),
      GlossaryTerm(
        "enum",
        "A type with a fixed set of named values; Dart enums can also have fields, methods and constructors.",
        "نوع له مجموعة ثابتة من القيم المسماة، ويمكن أن يحمل حقولًا ودوال ومُنشئات.",
      ),
      GlossaryTerm(
        "typedef",
        "An alias for a type, most often a function signature, giving it a readable name.",
        "اسم بديل لنوع، غالبًا لتوقيع دالة، يمنحه اسمًا مقروءًا.",
      ),
      GlossaryTerm(
        "cascade notation",
        "The .. operator performs several operations on the same object in sequence without repeating its name.",
        "عامل النقطتين ينفّذ عمليات متعددة على الكائن نفسه بالتسلسل دون تكرار اسمه.",
      ),
      GlossaryTerm(
        "collection if",
        "An if inside a list, set or map literal that includes an element only when its condition is true.",
        "شرط داخل قائمة أو مجموعة أو خريطة يُدخل العنصر فقط عند تحقق الشرط.",
      ),
      GlossaryTerm(
        "spread operator",
        "The ... operator inserts all elements of a collection into another collection literal.",
        "عامل النقاط الثلاث يُدخل كل عناصر مجموعة داخل مجموعة أخرى.",
      ),
      GlossaryTerm(
        "getter",
        "A method-like member accessed like a property, computing a value on each read, declared with get.",
        "عضو يشبه الدالة لكنه يُستخدم كخاصية ويحسب قيمة عند كل قراءة.",
      ),
      GlossaryTerm(
        "setter",
        "A member that intercepts assignment to a property, declared with set, so you can validate the new value.",
        "عضو يعترض الإسناد إلى خاصية فيمكن التحقق من القيمة الجديدة قبل حفظها.",
      ),
    ],
    'go': [
      GlossaryTerm(
        "goroutine",
        "A lightweight thread managed by the Go runtime, started with the go keyword; thousands can run concurrently.",
        "خيط خفيف يديره وقت تشغيل Go ويبدأ بكلمة go، ويمكن تشغيل آلاف منه بالتزامن.",
      ),
      GlossaryTerm(
        "channel",
        "A typed conduit for sending values between goroutines with <-, used to communicate and synchronize instead of sharing memory.",
        "قناة مكتوبة النوع لإرسال القيم بين الروتينات، تُستخدم للتواصل والمزامنة بدل مشاركة الذاكرة.",
      ),
      GlossaryTerm(
        "defer",
        "Schedules a function call to run when the surrounding function returns, commonly to close files or unlock mutexes.",
        "يجدول استدعاء دالة ليعمل عند عودة الدالة المحيطة، ويُستخدم غالبًا لإغلاق الملفات أو فك الأقفال.",
      ),
      GlossaryTerm(
        "interface",
        "A set of method signatures; any type with those methods satisfies it implicitly, with no implements declaration.",
        "مجموعة توقيعات دوال؛ أي نوع يملكها يحقق الواجهة ضمنيًا دون تصريح صريح.",
      ),
      GlossaryTerm(
        "slice",
        "A dynamically sized view over an array, with length and capacity; append grows it, possibly reallocating.",
        "منظر ديناميكي الحجم فوق مصفوفة له طول وسعة، ودالة append تكبّره وقد تعيد تخصيصه.",
      ),
      GlossaryTerm(
        "map",
        "A built-in hash table of key/value pairs, e.g. map[string]int; reading a missing key returns the zero value.",
        "جدول تجزئة مدمج من أزواج مفتاح وقيمة، وقراءة مفتاح مفقود ترجع القيمة الصفرية.",
      ),
      GlossaryTerm(
        "pointer",
        "A value holding the address of a variable, written *T; &x takes an address and *p dereferences it. Go has no pointer arithmetic.",
        "قيمة تحمل عنوان متغير؛ علامة & تأخذ العنوان والنجمة تصل إلى القيمة، ولا توجد حسابات على المؤشرات.",
      ),
      GlossaryTerm(
        "struct embedding",
        "Including a type as an unnamed field in a struct, promoting its methods and fields to the outer struct as a form of composition.",
        "تضمين نوع كحقل بلا اسم داخل بنية فتُرفع دواله وحقوله إلى البنية الخارجية كنوع من التركيب.",
      ),
      GlossaryTerm(
        "error handling",
        "Go returns errors as ordinary values (the error interface); callers check if err != nil instead of catching exceptions.",
        "ترجع Go الأخطاء كقيم عادية ويفحصها المستدعي بدل التقاط الاستثناءات.",
      ),
      GlossaryTerm(
        "package",
        "A collection of Go files in one directory compiled together; exported names start with a capital letter.",
        "مجموعة ملفات في مجلد واحد تُترجم معًا، والأسماء المصدّرة تبدأ بحرف كبير.",
      ),
      GlossaryTerm(
        "module",
        "A versioned collection of packages defined by a go.mod file, which records dependencies and their versions.",
        "مجموعة حزم ذات إصدارات يعرّفها ملف go.mod الذي يسجّل التبعيات وإصداراتها.",
      ),
      GlossaryTerm(
        "gofmt",
        "The official formatter that rewrites Go source into the canonical style; go fmt runs it, ending style debates.",
        "المنسّق الرسمي الذي يعيد كتابة كود Go بالأسلوب الموحّد المعتمد.",
      ),
      GlossaryTerm(
        "select",
        "A statement that waits on multiple channel operations and runs the first one that becomes ready.",
        "عبارة تنتظر عمليات قنوات متعددة وتنفّذ أول عملية تصبح جاهزة.",
      ),
      GlossaryTerm(
        "mutex",
        "sync.Mutex: a lock ensuring only one goroutine accesses shared data at a time, via Lock and Unlock.",
        "قفل يضمن أن روتينًا واحدًا فقط يصل إلى البيانات المشتركة في كل لحظة.",
      ),
      GlossaryTerm(
        "context",
        "context.Context carries cancellation signals, deadlines and request-scoped values across API boundaries and goroutines.",
        "يحمل إشارات الإلغاء والمهل والقيم الخاصة بالطلب عبر حدود الواجهات والروتينات.",
      ),
      GlossaryTerm(
        "zero value",
        "The default value a variable gets when declared without initialization: 0, false, \"\" or nil depending on type.",
        "القيمة الافتراضية للمتغير عند إعلانه دون تهيئة: صفر أو خطأ أو نص فارغ أو لا شيء حسب النوع.",
      ),
      GlossaryTerm(
        "method",
        "A function with a receiver, e.g. func (u User) Name(), attaching behavior to a type; pointer receivers can mutate it.",
        "دالة لها مستقبِل يربط السلوك بنوع معين، والمستقبِل المؤشري يستطيع تعديله.",
      ),
      GlossaryTerm(
        "rune",
        "An alias for int32 representing a single Unicode code point; ranging over a string yields runes, not bytes.",
        "اسم بديل لعدد يمثّل حرفًا واحدًا من يونيكود، والعبور على النص يعطي حروفًا لا بايتات.",
      ),
    ],
    'html': [
      GlossaryTerm(
        "element",
        "A unit of an HTML document made of a start tag, content and usually an end tag, e.g. <p>Hello</p>.",
        "وحدة في مستند HTML تتكون من وسم بداية ومحتوى ووسم نهاية غالبًا.",
      ),
      GlossaryTerm(
        "tag",
        "The markup in angle brackets that opens or closes an element, e.g. <div> and </div>.",
        "العلامة بين القوسين الزاويين التي تفتح العنصر أو تغلقه.",
      ),
      GlossaryTerm(
        "attribute",
        "Extra information on a start tag as name=\"value\", e.g. href on a link or src on an image.",
        "معلومة إضافية على وسم البداية بصيغة اسم يساوي قيمة، مثل رابط الوجهة أو مصدر الصورة.",
      ),
      GlossaryTerm(
        "semantic element",
        "An element that describes its meaning, such as <header>, <nav>, <main> or <article>, helping browsers, search engines and screen readers.",
        "عنصر يصف معناه مثل الترويسة والتنقل والمحتوى الرئيسي، فيساعد المتصفحات ومحركات البحث وقارئات الشاشة.",
      ),
      GlossaryTerm(
        "DOCTYPE",
        "The <!DOCTYPE html> declaration on the first line that tells the browser to render in standards mode.",
        "تصريح في السطر الأول يخبر المتصفح أن يعرض الصفحة بوضع المعايير الحديثة.",
      ),
      GlossaryTerm(
        "anchor",
        "The <a> element that creates a hyperlink; its href attribute holds the destination URL.",
        "عنصر إنشاء الروابط التشعبية، وخاصيته تحمل عنوان الوجهة.",
      ),
      GlossaryTerm(
        "form",
        "The <form> element grouping input controls whose values are submitted to a server or handled by script.",
        "عنصر يجمع حقول الإدخال التي تُرسل قيمها إلى خادم أو يعالجها سكربت.",
      ),
      GlossaryTerm(
        "input",
        "A form control whose type attribute chooses its behavior: text, email, password, checkbox, number and more.",
        "حقل إدخال تختار خاصية نوعه سلوكه: نص أو بريد أو كلمة مرور أو مربع اختيار وغيرها.",
      ),
      GlossaryTerm(
        "label",
        "The <label> element naming a form control; clicking it focuses the control, and screen readers announce it.",
        "عنصر يسمّي حقل الإدخال؛ النقر عليه يركّز على الحقل وقارئات الشاشة تنطقه.",
      ),
      GlossaryTerm(
        "alt text",
        "The alt attribute describing an image for screen readers and when the image fails to load; decorative images use alt=\"\".",
        "نص بديل يصف الصورة لقارئات الشاشة وعند فشل تحميلها، والصور الزخرفية تتركه فارغًا.",
      ),
      GlossaryTerm(
        "meta viewport",
        "A <meta> tag telling mobile browsers the layout width, e.g. width=device-width, initial-scale=1, essential for responsive pages.",
        "وسم يخبر متصفحات الجوال بعرض التخطيط، وهو أساسي للصفحات المتجاوبة.",
      ),
      GlossaryTerm(
        "DOM",
        "The Document Object Model: the browser's live tree representation of the page that JavaScript reads and modifies.",
        "نموذج كائنات المستند: تمثيل المتصفح الحي للصفحة كشجرة تقرؤها جافاسكربت وتعدّلها.",
      ),
      GlossaryTerm(
        "block element",
        "An element that starts on a new line and stretches to the full available width, e.g. <div>, <p>, <h1>.",
        "عنصر يبدأ في سطر جديد ويمتد بعرض المساحة المتاحة كاملة.",
      ),
      GlossaryTerm(
        "inline element",
        "An element that flows within text without breaking the line, e.g. <span>, <a>, <strong>.",
        "عنصر يجري داخل النص دون كسر السطر، مثل الروابط والنص المؤكد.",
      ),
      GlossaryTerm(
        "HTML entity",
        "An escape sequence such as &amp; or &lt; used to write characters that have special meaning in markup.",
        "تسلسل هروب يُستخدم لكتابة حروف لها معنى خاص في الوسوم مثل علامة الأصغر من.",
      ),
      GlossaryTerm(
        "ARIA",
        "Accessible Rich Internet Applications: roles and aria-* attributes that add accessibility meaning when native HTML is not enough.",
        "سمات وأدوار تضيف معنى لإمكانية الوصول عندما لا تكفي عناصر HTML الأصلية.",
      ),
      GlossaryTerm(
        "void element",
        "An element that can never have content or an end tag, e.g. <img>, <br>, <input>, <meta>.",
        "عنصر لا يمكن أن يكون له محتوى أو وسم نهاية أبدًا، مثل الصورة وفاصل السطر.",
      ),
      GlossaryTerm(
        "heading hierarchy",
        "Using <h1> to <h6> in order to outline the document, one main topic first, rather than choosing them for font size.",
        "استخدام عناوين المستويات بالترتيب لتلخيص بنية المستند، لا لاختيار حجم الخط.",
      ),
    ],
    'java': [
      GlossaryTerm(
        "JVM",
        "The Java Virtual Machine: the runtime that executes compiled bytecode, giving Java its write-once-run-anywhere portability.",
        "الآلة الافتراضية التي تنفّذ الكود المترجم الوسيط وتمنح جافا قابلية التشغيل في أي مكان.",
      ),
      GlossaryTerm(
        "JDK",
        "The Java Development Kit: compiler (javac), tools and libraries needed to build Java programs; the JRE alone only runs them.",
        "حزمة تطوير جافا: المترجم والأدوات والمكتبات اللازمة لبناء البرامج.",
      ),
      GlossaryTerm(
        "class",
        "A blueprint defining fields and methods; objects (instances) are created from it with new.",
        "مخطط يعرّف الحقول والدوال، وتُنشأ الكائنات منه بكلمة new.",
      ),
      GlossaryTerm(
        "object",
        "An instance of a class living on the heap, with its own field values, referenced by variables.",
        "نسخة من فئة تعيش في الذاكرة الديناميكية ولها قيم حقولها الخاصة وتشير إليها المتغيرات.",
      ),
      GlossaryTerm(
        "interface",
        "A contract of abstract methods (and constants) a class implements; a class can implement many interfaces but extend one class.",
        "عقد من الدوال المجردة تنفّذه الفئة؛ ويمكنها تنفيذ واجهات كثيرة لكنها ترث فئة واحدة فقط.",
      ),
      GlossaryTerm(
        "inheritance",
        "A subclass (extends) reusing and specializing a superclass's fields and methods.",
        "أن ترث فئة فرعية حقول فئة أعلى ودوالها وتخصّصها.",
      ),
      GlossaryTerm(
        "polymorphism",
        "Calling a method through a superclass reference runs the actual object's overridden version at runtime.",
        "استدعاء دالة عبر مرجع الفئة الأعلى ينفّذ نسخة الكائن الفعلي المتجاوَزة وقت التشغيل.",
      ),
      GlossaryTerm(
        "encapsulation",
        "Hiding fields as private and exposing controlled access through public methods, protecting an object's invariants.",
        "إخفاء الحقول بجعلها خاصة وإتاحة وصول مضبوط عبر دوال عامة لحماية سلامة الكائن.",
      ),
      GlossaryTerm(
        "abstract class",
        "A class that cannot be instantiated and may declare abstract methods subclasses must implement, while sharing concrete code.",
        "فئة لا يمكن إنشاء كائنات منها وقد تعلن دوال مجردة يجب على الفئات الفرعية تنفيذها مع مشاركة كود جاهز.",
      ),
      GlossaryTerm(
        "exception",
        "An object thrown when something goes wrong; try/catch handles it and finally always runs.",
        "كائن يُرمى عند حدوث خطأ، وكتلة المحاولة والالتقاط تعالجه وكتلة أخيرًا تعمل دائمًا.",
      ),
      GlossaryTerm(
        "checked exception",
        "An exception the compiler forces you to catch or declare with throws, e.g. IOException; RuntimeException subclasses are unchecked.",
        "استثناء يجبرك المترجم على التقاطه أو التصريح به، بخلاف استثناءات وقت التشغيل غير المفحوصة.",
      ),
      GlossaryTerm(
        "generics",
        "Type parameters such as List<String> giving compile-time type safety and removing casts from collections.",
        "معاملات نوع تمنح سلامة الأنواع وقت الترجمة وتغني عن التحويلات الصريحة في المجموعات.",
      ),
      GlossaryTerm(
        "ArrayList",
        "A resizable list backed by an array: fast index access, slower insertion in the middle.",
        "قائمة قابلة لتغيير الحجم مدعومة بمصفوفة: وصول سريع بالفهرس وإدخال أبطأ في المنتصف.",
      ),
      GlossaryTerm(
        "HashMap",
        "A map from keys to values backed by hashing, with average constant-time lookup; keys need correct equals and hashCode.",
        "خريطة من مفاتيح إلى قيم تعتمد التجزئة وبحثها سريع في المتوسط، وتحتاج مفاتيحها مساواة وتجزئة صحيحتين.",
      ),
      GlossaryTerm(
        "Stream API",
        "A pipeline style for processing collections: filter, map and collect chained declaratively without manual loops.",
        "أسلوب أنبوبي لمعالجة المجموعات بتصفية وتحويل وتجميع متسلسل دون حلقات يدوية.",
      ),
      GlossaryTerm(
        "lambda expression",
        "A short anonymous function, e.g. (a, b) -> a + b, implementing a functional interface.",
        "دالة مجهولة قصيرة تنفّذ واجهة وظيفية ذات دالة مجردة واحدة.",
      ),
      GlossaryTerm(
        "annotation",
        "Metadata in the form @Name attached to code, e.g. @Override, read by the compiler or frameworks.",
        "بيانات وصفية تبدأ بعلامة @ تُلصق بالكود ويقرؤها المترجم أو أطر العمل.",
      ),
      GlossaryTerm(
        "static",
        "A member belonging to the class itself rather than to any instance, shared by all objects and accessed via the class name.",
        "عضو ينتمي إلى الفئة نفسها لا إلى أي كائن، تشترك فيه كل الكائنات ويُصل إليه باسم الفئة.",
      ),
    ],
    'javascript': [
      GlossaryTerm(
        "closure",
        "A function that remembers variables from the scope where it was created, even after that scope has finished executing.",
        "دالة تتذكّر متغيرات النطاق الذي أُنشئت فيه حتى بعد انتهاء تنفيذ ذلك النطاق.",
      ),
      GlossaryTerm(
        "callback",
        "A function passed to another function to be called later, e.g. when an event fires or an operation completes.",
        "دالة تُمرَّر إلى دالة أخرى لتُستدعى لاحقًا، مثلًا عند وقوع حدث أو اكتمال عملية.",
      ),
      GlossaryTerm(
        "Promise",
        "An object representing an asynchronous result that will be fulfilled with a value or rejected with a reason; handled with then/catch or await.",
        "كائن يمثّل نتيجة غير متزامنة ستتحقق بقيمة أو تُرفض بسبب، ويُعالج بالتسلسل أو الانتظار.",
      ),
      GlossaryTerm(
        "async / await",
        "Syntax over Promises: an async function returns a Promise, and await pauses it until a Promise settles, reading like synchronous code.",
        "صيغة فوق الوعود: الدالة غير المتزامنة ترجع وعدًا وكلمة await توقفها حتى يستقر الوعد فيبدو الكود متزامنًا.",
      ),
      GlossaryTerm(
        "event loop",
        "The mechanism that runs synchronous code first, then processes queued callbacks and microtasks, making single-threaded JavaScript non-blocking.",
        "الآلية التي تنفّذ الكود المتزامن أولًا ثم تعالج الاستدعاءات المنتظرة، فتجعل جافاسكربت أحادية الخيط غير حاجبة.",
      ),
      GlossaryTerm(
        "DOM",
        "The Document Object Model: the browser's tree of page elements that JavaScript selects and manipulates, e.g. document.querySelector.",
        "نموذج كائنات المستند: شجرة عناصر الصفحة في المتصفح التي تختارها جافاسكربت وتتلاعب بها.",
      ),
      GlossaryTerm(
        "arrow function",
        "A compact function syntax, e.g. x => x * 2, which does not bind its own this but inherits it from the surrounding scope.",
        "صيغة دالة مختصرة لا تربط قيمة this خاصة بها بل ترثها من النطاق المحيط.",
      ),
      GlossaryTerm(
        "destructuring",
        "Unpacking values from arrays or properties from objects into variables in one statement, e.g. const {name} = user.",
        "تفكيك قيم المصفوفات أو خصائص الكائنات إلى متغيرات في عبارة واحدة.",
      ),
      GlossaryTerm(
        "spread operator",
        "The ... syntax expanding an iterable or object into another array, object or call, e.g. [...a, 4] or {...user}.",
        "صيغة النقاط الثلاث التي توسّع عناصر مجموعة أو خصائص كائن داخل مصفوفة أو كائن أو استدعاء آخر.",
      ),
      GlossaryTerm(
        "prototype",
        "The object from which another object inherits properties; JavaScript inheritance is prototype-based, and class syntax builds on it.",
        "الكائن الذي يرث منه كائن آخر خصائصه؛ وراثة جافاسكربت مبنية على النماذج الأولية وصيغة الفئات فوقها.",
      ),
      GlossaryTerm(
        "this",
        "A keyword whose value depends on how a function is called: the object before the dot in method calls, undefined in strict-mode plain calls.",
        "كلمة تعتمد قيمتها على طريقة استدعاء الدالة: الكائن قبل النقطة في استدعاء الدوال، وغير معرّفة في الاستدعاء العادي الصارم.",
      ),
      GlossaryTerm(
        "strict equality (===)",
        "Comparison without type conversion: 1 === '1' is false, unlike == which coerces types before comparing.",
        "مقارنة دون تحويل الأنواع، فالعدد واحد لا يساوي النص واحد، بخلاف المساواة العادية التي تحوّل الأنواع.",
      ),
      GlossaryTerm(
        "undefined",
        "The value of a variable declared but not assigned, or of a missing object property; distinct from null, the intentional empty value.",
        "قيمة متغير أُعلن ولم يُسند أو خاصية مفقودة، وهي مختلفة عن القيمة الفارغة المقصودة null.",
      ),
      GlossaryTerm(
        "template literal",
        "A backtick string allowing embedded expressions and multiple lines, e.g. `Hi \${name}`.",
        "نص بين علامتين مائلتين يسمح بتضمين تعبيرات وأسطر متعددة داخله.",
      ),
      GlossaryTerm(
        "module",
        "A file with its own scope that shares code via export and import, loaded with type=\"module\" in browsers.",
        "ملف له نطاقه الخاص يشارك الكود بالتصدير والاستيراد.",
      ),
      GlossaryTerm(
        "JSON",
        "JavaScript Object Notation: a text format for data with objects, arrays, strings, numbers, booleans and null; JSON.parse and JSON.stringify convert to and from it.",
        "صيغة نصية للبيانات فيها كائنات ومصفوفات ونصوص وأعداد، وتحوّلها دوال التحليل والتحويل إلى نص.",
      ),
      GlossaryTerm(
        "hoisting",
        "Declarations being conceptually moved to the top of their scope: function declarations are fully hoisted, let/const are in a temporal dead zone until declared.",
        "رفع التصريحات مفهوميًا إلى أعلى النطاق: الدوال تُرفع كاملة، والمتغيرات الحديثة تبقى في منطقة ميتة حتى إعلانها.",
      ),
      GlossaryTerm(
        "scope",
        "The region where a variable is visible: global, function (var) or block (let/const) scope, with inner scopes seeing outer variables.",
        "المنطقة التي يظهر فيها المتغير: عامة أو داخل دالة أو داخل كتلة، والنطاقات الداخلية ترى متغيرات الخارجية.",
      ),
    ],
    'kotlin': [
      GlossaryTerm(
        "val",
        "A read-only variable assigned once, like a final reference; prefer val unless reassignment is needed.",
        "متغير للقراءة فقط يُسند مرة واحدة، ويُفضَّل ما لم تحتج إعادة الإسناد.",
      ),
      GlossaryTerm(
        "var",
        "A mutable variable that can be reassigned after initialization.",
        "متغير قابل للتغيير يمكن إعادة إسناده بعد التهيئة.",
      ),
      GlossaryTerm(
        "null safety",
        "Types are non-nullable by default; a String cannot hold null, only String? can, and the compiler enforces safe handling.",
        "الأنواع غير قابلة للفراغ افتراضيًا، والنوع وحده بعلامة استفهام يقبل الفراغ ويفرض المترجم معالجة آمنة.",
      ),
      GlossaryTerm(
        "data class",
        "A class whose equals, hashCode, toString and copy are generated from its primary-constructor properties, ideal for holding data.",
        "فئة تُولَّد دوال مساواتها ونسخها وتمثيلها النصي من خصائص مُنشئها، مثالية لحمل البيانات.",
      ),
      GlossaryTerm(
        "sealed class",
        "A class with a restricted set of subclasses known at compile time, so when over them can be exhaustive without else.",
        "فئة لها مجموعة مقيدة من الفئات الفرعية المعروفة وقت الترجمة، فيمكن أن يكون التفرع عليها شاملًا دون فرع أخير.",
      ),
      GlossaryTerm(
        "coroutine",
        "A lightweight, suspendable computation launched in a scope (launch/async) for asynchronous work without blocking threads.",
        "حساب خفيف قابل للتعليق يُطلَق داخل نطاق للعمل غير المتزامن دون حظر الخيوط.",
      ),
      GlossaryTerm(
        "suspend function",
        "A function marked suspend that can pause at suspension points and resume later; it can only be called from a coroutine or another suspend function.",
        "دالة معلّمة بأنها قابلة للتعليق تتوقف عند نقاط التعليق وتستأنف لاحقًا، ولا تُستدعى إلا من روتين مشترك أو دالة مثلها.",
      ),
      GlossaryTerm(
        "extension function",
        "A function that adds behavior to an existing type without inheriting it, e.g. fun String.shout().",
        "دالة تضيف سلوكًا إلى نوع موجود دون وراثته.",
      ),
      GlossaryTerm(
        "higher-order function",
        "A function that takes functions as parameters or returns one, e.g. list.filter { it > 0 }.",
        "دالة تأخذ دوال كمعاملات أو ترجع دالة، مثل تصفية قائمة بشرط.",
      ),
      GlossaryTerm(
        "smart cast",
        "After a type check with is, the compiler automatically treats the value as that type inside the branch, no explicit cast needed.",
        "بعد فحص النوع يعامل المترجم القيمة تلقائيًا كذلك النوع داخل الفرع دون تحويل صريح.",
      ),
      GlossaryTerm(
        "when expression",
        "Kotlin's powerful branch expression replacing switch: it matches values, types and conditions and can return a result.",
        "تعبير تفرع قوي يحل محل switch، يطابق القيم والأنواع والشروط ويمكنه إرجاع نتيجة.",
      ),
      GlossaryTerm(
        "companion object",
        "A singleton object tied to a class holding members accessed via the class name, like Java's static members.",
        "كائن وحيد مرتبط بفئة يحمل أعضاء يُصل إليها باسم الفئة، مثل الأعضاء الثابتة في جافا.",
      ),
      GlossaryTerm(
        "scope function",
        "Functions such as let, run, apply and also that execute a block in an object's context, differing in receiver and return value.",
        "دوال تنفّذ كتلة في سياق كائن وتختلف في المستقبِل والقيمة المرجعة.",
      ),
      GlossaryTerm(
        "nullable type",
        "A type written with ?, e.g. String?, that may hold null and must be handled with ?. (safe call), ?: (Elvis) or !!.",
        "نوع بعلامة استفهام قد يحمل قيمة فارغة ويجب التعامل معه باستدعاء آمن أو قيمة بديلة.",
      ),
      GlossaryTerm(
        "Flow",
        "A cold asynchronous stream from coroutines that emits values over time and is collected with collect.",
        "تيار غير متزامن بارد من الروتينات المشتركة يبث قيمًا عبر الزمن ويُجمع بدالة الجمع.",
      ),
      GlossaryTerm(
        "string template",
        "Embedding expressions in a string with \$name or \${expression} instead of concatenation.",
        "تضمين تعبيرات داخل النص بعلامة الدولار بدل دمج النصوص يدويًا.",
      ),
      GlossaryTerm(
        "lambda",
        "An anonymous function in braces, e.g. { x -> x * 2 }; a single parameter is implicitly named it.",
        "دالة مجهولة بين قوسين معقوفين، ومعاملها الوحيد اسمه الضمني it.",
      ),
      GlossaryTerm(
        "init block",
        "An initializer block in a class body that runs as part of construction, in order with property initializers.",
        "كتلة تهيئة في جسم الفئة تعمل ضمن عملية الإنشاء بالترتيب مع تهيئة الخصائص.",
      ),
    ],
    'php': [
      GlossaryTerm(
        "echo",
        "The language construct that outputs one or more strings to the response or terminal; it is not a function and returns nothing.",
        "تركيب لغوي يُخرج نصًا أو أكثر إلى الاستجابة أو الطرفية، وليس دالة ولا يرجع شيئًا.",
      ),
      GlossaryTerm(
        "associative array",
        "An array whose keys are strings (or integers) mapping to values, e.g. ['name' => 'Sara']; PHP arrays are ordered maps.",
        "مصفوفة مفاتيحها نصوص أو أعداد تقابل قيمًا، ومصفوفات PHP خرائط مرتّبة.",
      ),
      GlossaryTerm(
        "superglobal",
        "A built-in array available in every scope, such as \$_GET, \$_POST, \$_SESSION and \$_SERVER, carrying request and server data.",
        "مصفوفة مدمجة متاحة في كل النطاقات تحمل بيانات الطلب والخادم والجلسة.",
      ),
      GlossaryTerm(
        "PDO",
        "PHP Data Objects: the database access layer with a consistent API across databases and support for prepared statements.",
        "طبقة الوصول إلى قواعد البيانات بواجهة موحّدة عبر القواعد ودعم للعبارات المجهّزة.",
      ),
      GlossaryTerm(
        "prepared statement",
        "A query template with placeholders sent to the database separately from its values, preventing SQL injection.",
        "قالب استعلام بمواضع نائبة يُرسل إلى القاعدة منفصلًا عن قيمه فيمنع حقن SQL.",
      ),
      GlossaryTerm(
        "session",
        "Server-side storage tied to a visitor via a cookie id, started with session_start() and kept in \$_SESSION between requests.",
        "تخزين على الخادم مرتبط بالزائر بمعرّف في ملف تعريف، ويبقى بين الطلبات.",
      ),
      GlossaryTerm(
        "cookie",
        "A small name/value pair stored by the browser and sent with later requests, set from PHP with setcookie().",
        "زوج صغير من اسم وقيمة يخزّنه المتصفح ويرسله مع الطلبات اللاحقة.",
      ),
      GlossaryTerm(
        "namespace",
        "A named grouping for classes and functions preventing name collisions, declared with namespace and imported with use.",
        "تجميع مسمّى للفئات والدوال يمنع تصادم الأسماء ويُستورد بكلمة use.",
      ),
      GlossaryTerm(
        "Composer",
        "PHP's dependency manager: it installs packages from Packagist and generates the autoloader from composer.json.",
        "مدير تبعيات PHP: يثبّت الحزم ويولّد محمّل الفئات التلقائي من ملف الإعداد.",
      ),
      GlossaryTerm(
        "trait",
        "A reusable set of methods included in a class with use, sharing behavior without inheritance; a class can use several traits.",
        "مجموعة دوال قابلة لإعادة الاستخدام تُضمَّن في فئة لمشاركة السلوك دون وراثة، ويمكن استخدام عدة سمات.",
      ),
      GlossaryTerm(
        "magic method",
        "A method with a double-underscore name such as __construct, __get or __toString that PHP calls automatically in specific situations.",
        "دالة باسم يبدأ بشرطتين سفليتين تستدعيها PHP تلقائيًا في مواقف محددة مثل الإنشاء.",
      ),
      GlossaryTerm(
        "type juggling",
        "PHP's automatic conversion between types in loose comparisons and operations, e.g. '5' + 1 is 6 and 0 == 'foo' historically surprised; === avoids it.",
        "تحويل PHP التلقائي بين الأنواع في المقارنات والعمليات المتساهلة، والمقارنة الصارمة تتجنبه.",
      ),
      GlossaryTerm(
        "declare(strict_types=1)",
        "A per-file directive making scalar type declarations strict, so passing a string where int is declared raises a TypeError instead of coercing.",
        "توجيه في أعلى الملف يجعل تصريحات الأنواع صارمة، فتمرير نص مكان عدد يرفع خطأ بدل تحويله.",
      ),
      GlossaryTerm(
        "foreach",
        "The loop for iterating arrays and Traversable objects, optionally exposing each key: foreach (\$a as \$k => \$v).",
        "حلقة عبور المصفوفات والكائنات القابلة للعبور، مع إظهار كل مفتاح اختياريًا.",
      ),
      GlossaryTerm(
        "string interpolation",
        "Embedding variables inside a double-quoted string or heredoc, e.g. \"Hello \$name\"; single quotes do not interpolate.",
        "تضمين المتغيرات داخل نص بعلامتي اقتباس مزدوجتين، أما المفردة فلا تضمّن.",
      ),
      GlossaryTerm(
        "include / require",
        "Statements that execute another PHP file inline; require raises a fatal error if missing, include only a warning. The _once variants load it a single time.",
        "عبارتان تنفّذان ملف PHP آخر في المكان نفسه؛ إحداهما خطأ قاتل عند الغياب والأخرى تحذير فقط.",
      ),
      GlossaryTerm(
        "closure",
        "An anonymous function that can capture variables from the surrounding scope with use, e.g. function () use (\$x) { ... }.",
        "دالة مجهولة تستطيع التقاط متغيرات من النطاق المحيط بكلمة use.",
      ),
      GlossaryTerm(
        "autoloading",
        "Automatically loading a class file the first time the class is used, registered via spl_autoload_register or Composer's PSR-4 mapping.",
        "تحميل ملف الفئة تلقائيًا عند أول استخدام لها بدل تضمينه يدويًا.",
      ),
    ],
    'python': [
      GlossaryTerm(
        "indentation",
        "Leading whitespace that defines code blocks in Python instead of braces; inconsistent indentation is a syntax error.",
        "المسافات البادئة التي تعرّف كتل الكود في بايثون بدل الأقواس، وعدم اتساقها خطأ في الصياغة.",
      ),
      GlossaryTerm(
        "list",
        "A mutable, ordered sequence written with square brackets, e.g. [1, 2, 3], allowing duplicates and mixed types.",
        "تسلسل مرتّب قابل للتغيير بين قوسين مربعين يسمح بالتكرار واختلاط الأنواع.",
      ),
      GlossaryTerm(
        "tuple",
        "An immutable, ordered sequence written with parentheses, e.g. (1, 2), often used for fixed groups of values.",
        "تسلسل مرتّب غير قابل للتغيير بين قوسين، يُستخدم غالبًا لمجموعات قيم ثابتة.",
      ),
      GlossaryTerm(
        "dictionary",
        "A mapping of unique keys to values written with braces, e.g. {'name': 'Sara'}, with fast lookup by key.",
        "خريطة من مفاتيح فريدة إلى قيم بين قوسين معقوفين، وبحثها بالمفتاح سريع.",
      ),
      GlossaryTerm(
        "set",
        "An unordered collection of unique, hashable items, e.g. {1, 2, 3}, supporting union and intersection operations.",
        "مجموعة غير مرتّبة من عناصر فريدة قابلة للتجزئة تدعم عمليتي الاتحاد والتقاطع.",
      ),
      GlossaryTerm(
        "list comprehension",
        "A compact expression building a list from an iterable with optional filtering, e.g. [x*x for x in range(5) if x % 2].",
        "تعبير مختصر يبني قائمة من عناصر قابلة للعبور مع تصفية اختيارية.",
      ),
      GlossaryTerm(
        "decorator",
        "A callable that wraps a function or class to add behavior, applied with @name above its definition.",
        "قابل للاستدعاء يغلّف دالة أو فئة ليضيف سلوكًا، ويُطبَّق بعلامة @ فوق تعريفها.",
      ),
      GlossaryTerm(
        "generator",
        "A function using yield to produce values lazily one at a time, remembering its state between calls instead of building a whole list.",
        "دالة تستخدم yield لإنتاج القيم كسولًا واحدة تلو الأخرى متذكّرة حالتها بدل بناء قائمة كاملة.",
      ),
      GlossaryTerm(
        "iterator",
        "An object returned by iter() that produces items one by one via next() and raises StopIteration when exhausted; for loops use this protocol.",
        "كائن ينتج العناصر واحدًا تلو الآخر ويرفع إشارة التوقف عند نفاده، وحلقات for تستخدم هذا البروتوكول.",
      ),
      GlossaryTerm(
        "exception",
        "An error object raised with raise and handled with try/except, so failures can be dealt with instead of crashing.",
        "كائن خطأ يُرفع ويُعالج بكتلة المحاولة والاستثناء فلا ينهار البرنامج.",
      ),
      GlossaryTerm(
        "module",
        "A single .py file of reusable code imported with import; a package is a directory of modules.",
        "ملف واحد من كود قابل لإعادة الاستخدام يُستورد، والحزمة مجلد من الوحدات.",
      ),
      GlossaryTerm(
        "virtual environment",
        "An isolated folder with its own Python and installed packages (venv), so projects do not clash over dependency versions.",
        "مجلد معزول له نسخته الخاصة من بايثون وحزمه، فلا تتصادم المشاريع على إصدارات التبعيات.",
      ),
      GlossaryTerm(
        "pip",
        "Python's package installer, used as pip install name to fetch libraries from PyPI into the current environment.",
        "مثبّت حزم بايثون الذي يجلب المكتبات من المستودع إلى البيئة الحالية.",
      ),
      GlossaryTerm(
        "class",
        "A blueprint defining attributes and methods; calling it creates an instance, and __init__ initializes it.",
        "مخطط يعرّف السمات والدوال، واستدعاؤه ينشئ نسخة ودالة التهيئة تجهّزها.",
      ),
      GlossaryTerm(
        "self",
        "The conventional name of a method's first parameter: the instance itself, used to reach its attributes, e.g. self.name.",
        "الاسم المتعارف عليه لأول معامل في الدالة وهو النسخة نفسها، ويُستخدم للوصول إلى سماتها.",
      ),
      GlossaryTerm(
        "f-string",
        "A string prefixed with f that embeds expressions in braces, e.g. f'Hi {name}', evaluated at runtime.",
        "نص يبدأ بحرف f يضمّن تعبيرات بين قوسين معقوفين تُقيَّم وقت التشغيل.",
      ),
      GlossaryTerm(
        "slicing",
        "Extracting a subsequence with [start:stop:step], e.g. text[1:4] or items[::-1] to reverse; the stop index is excluded.",
        "استخراج تسلسل فرعي بفهارس البداية والنهاية والخطوة، وفهرس النهاية غير مشمول.",
      ),
      GlossaryTerm(
        "immutable",
        "Unable to be changed after creation, like int, str and tuple; operations produce new objects instead of modifying in place.",
        "غير قابل للتغيير بعد الإنشاء مثل الأعداد والنصوص، والعمليات تنتج كائنات جديدة بدل تعديله.",
      ),
    ],
    'ruby': [
      GlossaryTerm(
        "block",
        "A chunk of code passed to a method between do...end or braces, run with yield; the basis of iteration like each.",
        "قطعة كود تُمرَّر إلى دالة وتُنفَّذ بكلمة yield، وهي أساس العبور مثل each.",
      ),
      GlossaryTerm(
        "proc",
        "An object wrapping a block (Proc.new or proc) that can be stored and called later; return inside it returns from the enclosing method.",
        "كائن يغلّف كتلة كود فيمكن تخزينه واستدعاؤه لاحقًا، وكلمة return داخله تعود من الدالة المحيطة.",
      ),
      GlossaryTerm(
        "lambda",
        "A stricter proc created with -> or lambda: it checks argument count and return only exits the lambda itself.",
        "كتلة أشد صرامة تتحقق من عدد الوسائط وكلمة return تخرج منها هي فقط.",
      ),
      GlossaryTerm(
        "symbol",
        "An immutable, interned name written with a leading colon, e.g. :name, commonly used as hash keys and identifiers.",
        "اسم ثابت مخزّن مرة واحدة يبدأ بنقطتين، يُستخدم غالبًا مفاتيح للخرائط ومعرّفات.",
      ),
      GlossaryTerm(
        "hash",
        "A mapping of keys to values, e.g. {name: 'Sara'}; reading a missing key returns nil unless a default is set.",
        "خريطة من مفاتيح إلى قيم، وقراءة مفتاح مفقود ترجع قيمة فارغة ما لم يُضبط افتراضي.",
      ),
      GlossaryTerm(
        "array",
        "An ordered, mutable list of objects of any type, indexed from 0, with rich methods like map, select and push.",
        "قائمة مرتّبة قابلة للتغيير من كائنات أي نوع تبدأ فهارسها من الصفر ولها دوال غنية.",
      ),
      GlossaryTerm(
        "method",
        "A named behavior defined with def; the last evaluated expression is returned implicitly, and parentheses on calls are often optional.",
        "سلوك مسمّى يُعرَّف بكلمة def، وآخر تعبير يُرجع ضمنيًا وأقواس الاستدعاء اختيارية غالبًا.",
      ),
      GlossaryTerm(
        "class",
        "A blueprint for objects; everything in Ruby is an object, and classes themselves are objects of class Class.",
        "مخطط للكائنات؛ كل شيء في روبي كائن، والفئات نفسها كائنات.",
      ),
      GlossaryTerm(
        "module",
        "A namespace and bundle of methods that cannot be instantiated; include mixes its instance methods into a class.",
        "فضاء أسماء وحزمة دوال لا يمكن إنشاء كائنات منها، وتضمينها يخلط دوالها في فئة.",
      ),
      GlossaryTerm(
        "mixin",
        "Sharing behavior by including a module in a class instead of inheriting, e.g. include Enumerable.",
        "مشاركة السلوك بتضمين وحدة في فئة بدل الوراثة.",
      ),
      GlossaryTerm(
        "gem",
        "A packaged Ruby library distributed via RubyGems and installed with gem install or Bundler.",
        "مكتبة روبي معبّأة تُوزَّع وتُثبَّت عبر مدير الحزم.",
      ),
      GlossaryTerm(
        "Bundler",
        "The dependency manager that reads a Gemfile, resolves versions and records exact ones in Gemfile.lock.",
        "مدير التبعيات الذي يقرأ ملف الحزم ويحسم الإصدارات ويسجّل الدقيقة منها في ملف القفل.",
      ),
      GlossaryTerm(
        "each",
        "The fundamental iterator: it yields every element of a collection to a block, and most other iterators build on it.",
        "المكرّر الأساسي الذي يمرّر كل عنصر في مجموعة إلى كتلة، ومعظم المكرّرات الأخرى مبنية عليه.",
      ),
      GlossaryTerm(
        "string interpolation",
        "Embedding expressions in a double-quoted string with #{...}, e.g. \"Hi #{name}\"; single quotes do not interpolate.",
        "تضمين تعبيرات داخل نص بعلامتي اقتباس مزدوجتين، أما المفردة فلا تضمّن.",
      ),
      GlossaryTerm(
        "nil",
        "Ruby's single 'nothing' value, the only instance of NilClass; only nil and false are falsy.",
        "قيمة العدم الوحيدة في روبي، وهي مع القيمة الخاطئة فقط ما يُعد باطلًا في الشروط.",
      ),
      GlossaryTerm(
        "begin / rescue",
        "Ruby's exception handling: code in begin runs, rescue catches raised exceptions, ensure always runs.",
        "معالجة الاستثناءات في روبي: كتلة البدء تعمل وكتلة الإنقاذ تلتقط المرفوع وكتلة التأكد تعمل دائمًا.",
      ),
      GlossaryTerm(
        "duck typing",
        "Judging an object by the methods it responds to rather than its class: if it walks and quacks like a duck, treat it as one.",
        "الحكم على الكائن بالدوال التي يستجيب لها لا بفئته: إن تصرّف كبطة فعامله كبطة.",
      ),
      GlossaryTerm(
        "attr_accessor",
        "A class-level declaration generating getter and setter methods for an instance variable, e.g. attr_accessor :name.",
        "تصريح على مستوى الفئة يولّد دالتي قراءة وكتابة لمتغير نسخة.",
      ),
      GlossaryTerm(
        "Enumerable",
        "The module providing map, select, reduce and friends to any class that defines each.",
        "وحدة توفّر دوال التحويل والتصفية والاختزال لأي فئة تعرّف دالة العبور.",
      ),
    ],
    'rust': [
      GlossaryTerm(
        "ownership",
        "Rust's core rule: each value has one owner, and when the owner goes out of scope the value is dropped and its memory freed, with no garbage collector.",
        "قاعدة راست الأساسية: لكل قيمة مالك واحد، وعند خروج المالك من النطاق تُحرَّر القيمة وذاكرتها دون جامع قمامة.",
      ),
      GlossaryTerm(
        "borrowing",
        "Temporarily using a value through a reference without taking ownership; many shared borrows or one mutable borrow, never both at once.",
        "استخدام قيمة مؤقتًا عبر مرجع دون أخذ ملكيتها؛ إعارات مشتركة كثيرة أو إعارة قابلة للتغيير واحدة، لا كلاهما معًا.",
      ),
      GlossaryTerm(
        "lifetime",
        "The span during which a reference is valid; the borrow checker uses lifetimes to prove no reference outlives its data.",
        "المدى الذي يكون فيه المرجع صالحًا، ويستخدمه فاحص الإعارة ليثبت أن لا مرجع يعيش بعد بياناته.",
      ),
      GlossaryTerm(
        "reference",
        "A borrowed pointer written &T (shared) or &mut T (mutable); references are always valid and never null.",
        "مؤشر مستعار مشترك أو قابل للتغيير، والمراجع صالحة دائمًا ولا تكون فارغة أبدًا.",
      ),
      GlossaryTerm(
        "mut",
        "The keyword making a variable, reference or binding mutable; bindings are immutable by default.",
        "كلمة تجعل المتغير أو المرجع قابلًا للتغيير، والروابط ثابتة افتراضيًا.",
      ),
      GlossaryTerm(
        "struct",
        "A custom type grouping named fields (or tuple fields); behavior is added separately in impl blocks.",
        "نوع مخصص يجمع حقولًا مسماة، ويُضاف سلوكه منفصلًا في كتل التنفيذ.",
      ),
      GlossaryTerm(
        "enum",
        "A type that is one of several variants, and variants can carry data, e.g. enum Shape { Circle(f64), Square(f64) }.",
        "نوع يكون أحد بدائل عدة، ويمكن للبدائل أن تحمل بيانات.",
      ),
      GlossaryTerm(
        "match",
        "Exhaustive pattern matching over values and enums; the compiler requires every case to be handled, with _ as the catch-all.",
        "مطابقة أنماط شاملة على القيم والبدائل يفرض فيها المترجم معالجة كل حالة.",
      ),
      GlossaryTerm(
        "Option",
        "The enum Option<T> with Some(value) or None, Rust's replacement for null: absence must be handled explicitly.",
        "بديل يحمل قيمة أو لا شيء، وهو بديل راست عن الفراغ إذ يجب معالجة الغياب صراحة.",
      ),
      GlossaryTerm(
        "Result",
        "The enum Result<T, E> with Ok(value) or Err(error) for recoverable errors; the ? operator propagates errors early.",
        "بديل نجاح بقيمة أو خطأ للاخطاء القابلة للاسترداد، وعامل الاستفهام ينشر الخطأ مبكرًا.",
      ),
      GlossaryTerm(
        "trait",
        "A set of method signatures a type can implement, like an interface; traits enable shared behavior and generic bounds.",
        "مجموعة توقيعات دوال يمكن لنوع تنفيذها كواجهة، وتتيح سلوكًا مشتركًا وقيودًا على الأنواع العامة.",
      ),
      GlossaryTerm(
        "Cargo",
        "Rust's build tool and package manager: cargo build, cargo run and cargo test, configured by Cargo.toml.",
        "أداة بناء راست ومدير حزمها لبناء المشروع وتشغيله واختباره.",
      ),
      GlossaryTerm(
        "crate",
        "A compilation unit: a library crate or a binary crate; external dependencies are crates from crates.io.",
        "وحدة ترجمة: مكتبة أو برنامج تنفيذي، والتبعيات الخارجية حزم من المستودع.",
      ),
      GlossaryTerm(
        "macro",
        "Code that generates code, invoked with ! such as println! or vec!; declarative macros match patterns, procedural macros transform token streams.",
        "كود يولّد كودًا ويُستدعى بعلامة تعجب، مثل الطباعة وإنشاء المتجه.",
      ),
      GlossaryTerm(
        "iterator",
        "A lazy sequence produced by next() calls; adapters like map and filter chain, and consumers like collect drive them.",
        "تسلسل كسول تنتجه استدعاءات التالي، ومحوّلات مثل التحويل والتصفية تتسلسل ومستهلكات تدفعها.",
      ),
      GlossaryTerm(
        "closure",
        "An anonymous function capturing its environment, e.g. |x| x + 1; it may borrow, mutably borrow or take ownership (move).",
        "دالة مجهولة تلتقط بيئتها، وقد تستعير أو تستعير بتغيير أو تأخذ الملكية.",
      ),
      GlossaryTerm(
        "slice",
        "A borrowed view into a contiguous sequence, written &[T] or &str, with a pointer and length but no ownership.",
        "منظر مستعار إلى تسلسل متجاور له مؤشر وطول دون ملكية.",
      ),
      GlossaryTerm(
        "&str",
        "A borrowed string slice: a view into UTF-8 text owned elsewhere, while String is the owned, growable buffer.",
        "شريحة نص مستعارة هي منظر إلى نص يملكه غيرها، أما String فمخزن مملوك قابل للنمو.",
      ),
    ],
    'sql': [
      GlossaryTerm(
        "SELECT",
        "The statement that reads data: SELECT columns FROM table, with * meaning all columns.",
        "العبارة التي تقرأ البيانات وتختار الأعمدة من جدول، والنجمة تعني كل الأعمدة.",
      ),
      GlossaryTerm(
        "WHERE",
        "The clause filtering rows before grouping, keeping only rows where its condition is true.",
        "بند يصفّي الصفوف قبل التجميع فيبقي فقط ما يحقق شرطه.",
      ),
      GlossaryTerm(
        "JOIN",
        "Combining rows from two tables on a matching condition; INNER JOIN keeps matches only, LEFT JOIN also keeps unmatched left rows with NULLs.",
        "دمج صفوف جدولين بشرط تطابق؛ الداخلي يبقي المتطابق فقط والأيسر يبقي أيضًا صفوف اليسار غير المتطابقة بقيم فارغة.",
      ),
      GlossaryTerm(
        "GROUP BY",
        "Collapsing rows with equal values in the listed columns into one row per group, usually to compute aggregates per group.",
        "طيّ الصفوف المتساوية في الأعمدة المذكورة إلى صف واحد لكل مجموعة لحساب مجاميع لكل مجموعة غالبًا.",
      ),
      GlossaryTerm(
        "HAVING",
        "The clause filtering groups after GROUP BY and aggregation, unlike WHERE which filters individual rows first.",
        "بند يصفّي المجموعات بعد التجميع والحساب، بخلاف بند الشرط الذي يصفّي الصفوف أولًا.",
      ),
      GlossaryTerm(
        "ORDER BY",
        "Sorting the result rows by one or more columns, ascending by default or descending with DESC; without it, order is not guaranteed.",
        "ترتيب صفوف النتيجة بعمود أو أكثر تصاعديًا افتراضيًا أو تنازليًا، وبدونه لا يُضمن أي ترتيب.",
      ),
      GlossaryTerm(
        "index",
        "A data structure (usually a B-tree) letting the database find rows by a column's values without scanning the whole table, at the cost of write speed and space.",
        "بنية بيانات تتيح إيجاد الصفوف بقيم عمود دون مسح الجدول كله، مقابل بطء الكتابة ومساحة إضافية.",
      ),
      GlossaryTerm(
        "primary key",
        "A column (or set) that uniquely identifies each row, cannot be NULL, and is indexed automatically.",
        "عمود أو مجموعة تحدّد كل صف بشكل فريد ولا تقبل الفراغ وتُفهرس تلقائيًا.",
      ),
      GlossaryTerm(
        "foreign key",
        "A column referencing another table's primary key, enforcing that the referenced row exists (referential integrity).",
        "عمود يشير إلى المفتاح الأساسي لجدول آخر ويفرض وجود الصف المشار إليه.",
      ),
      GlossaryTerm(
        "transaction",
        "A group of statements executed atomically: COMMIT saves all changes, ROLLBACK undoes them, so the database never sees a half-finished update.",
        "مجموعة عبارات تُنفَّذ كوحدة واحدة: التثبيت يحفظ كل التغييرات والتراجع يلغيها فلا ترى القاعدة تحديثًا نصف منجز.",
      ),
      GlossaryTerm(
        "normalization",
        "Designing tables to avoid duplicated data and update anomalies, by splitting facts into related tables (normal forms such as 3NF).",
        "تصميم الجداول لتجنّب تكرار البيانات وشذوذ التحديث بتقسيم الحقائق إلى جداول مترابطة.",
      ),
      GlossaryTerm(
        "NULL",
        "The marker for a missing or unknown value; comparisons with it yield UNKNOWN, so test with IS NULL, never = NULL.",
        "علامة القيمة المفقودة أو المجهولة؛ المقارنة بها تعطي مجهولًا فيُختبر بعبارة خاصة لا بالمساواة.",
      ),
      GlossaryTerm(
        "aggregate function",
        "A function collapsing many rows into one value: COUNT, SUM, AVG, MIN, MAX, typically with GROUP BY.",
        "دالة تطوي صفوفًا كثيرة إلى قيمة واحدة مثل العد والمجموع والمتوسط، وتُستخدم مع التجميع غالبًا.",
      ),
      GlossaryTerm(
        "subquery",
        "A query nested inside another, e.g. in WHERE x IN (SELECT ...), whose result feeds the outer query.",
        "استعلام متداخل داخل آخر تغذّي نتيجته الاستعلام الخارجي.",
      ),
      GlossaryTerm(
        "view",
        "A named, stored SELECT query used like a read-only table, always reflecting current data.",
        "استعلام مخزّن مسمّى يُستخدم كجدول للقراءة ويعكس البيانات الحالية دائمًا.",
      ),
      GlossaryTerm(
        "constraint",
        "A rule the database enforces on data: NOT NULL, UNIQUE, CHECK, PRIMARY KEY and FOREIGN KEY are constraints.",
        "قاعدة تفرضها القاعدة على البيانات مثل منع الفراغ والتفرد والفحص والمفاتيح.",
      ),
      GlossaryTerm(
        "DISTINCT",
        "A keyword removing duplicate rows from a SELECT result, e.g. SELECT DISTINCT city.",
        "كلمة تزيل الصفوف المكررة من نتيجة الاستعلام.",
      ),
      GlossaryTerm(
        "INSERT / UPDATE / DELETE",
        "The statements that add rows, modify existing rows (usually with WHERE), and remove rows; omitting WHERE affects the whole table.",
        "العبارات التي تضيف الصفوف وتعدّل الموجود وتحذفه، وحذف شرط التصفية يؤثر في الجدول كله.",
      ),
    ],
    'swift': [
      GlossaryTerm(
        "optional",
        "A type that holds either a value or nil, written with ?, e.g. String?; Swift forces you to handle the nil case.",
        "نوع يحمل قيمة أو لا شيء ويُكتب بعلامة استفهام، وتجبرك اللغة على معالجة حالة العدم.",
      ),
      GlossaryTerm(
        "force unwrapping",
        "Using ! to extract an optional's value, crashing at runtime if it is nil; prefer if let or guard let.",
        "استخدام علامة التعجب لاستخراج قيمة اختيارية وينهار البرنامج إن كانت فارغة، فيُفضَّل الربط الآمن.",
      ),
      GlossaryTerm(
        "guard",
        "An early-exit check: guard condition else { return } keeps the happy path unindented and makes unwrapped values available after it.",
        "فحص خروج مبكر يبقي المسار السعيد دون تداخل ويجعل القيم المستخرجة متاحة بعده.",
      ),
      GlossaryTerm(
        "struct",
        "A value type copied on assignment, with memberwise initialization by default; Swift prefers structs for most models.",
        "نوع قيمي يُنسخ عند الإسناد وله تهيئة بالأعضاء افتراضيًا، وتفضّله سويفت لمعظم النماذج.",
      ),
      GlossaryTerm(
        "class",
        "A reference type shared on assignment, supporting inheritance and identity checks with ===.",
        "نوع مرجعي يُشارك عند الإسناد ويدعم الوراثة وفحص الهوية.",
      ),
      GlossaryTerm(
        "protocol",
        "A contract of requirements (methods, properties) a type adopts; protocol extensions can provide default implementations.",
        "عقد متطلبات من دوال وخصائص يتبناه نوع، وامتدادات البروتوكول تقدّم تنفيذات افتراضية.",
      ),
      GlossaryTerm(
        "extension",
        "Adding methods, computed properties or protocol conformance to an existing type, even one you do not own.",
        "إضافة دوال أو خصائص محسوبة أو مطابقة بروتوكول إلى نوع موجود ولو لم تملكه.",
      ),
      GlossaryTerm(
        "closure",
        "A self-contained block of code capturing surrounding values, e.g. { x in x * 2 }, often passed to map or sort.",
        "كتلة كود مكتفية تلتقط القيم المحيطة وتُمرَّر غالبًا إلى دوال التحويل والترتيب.",
      ),
      GlossaryTerm(
        "enum",
        "A type with a fixed set of cases; cases can carry associated values and enums can have methods and computed properties.",
        "نوع له مجموعة ثابتة من الحالات قد تحمل قيمًا مرتبطة ويمكنه امتلاك دوال وخصائص محسوبة.",
      ),
      GlossaryTerm(
        "associated value",
        "Data attached to a specific enum case, e.g. case success(String), extracted by pattern matching in switch.",
        "بيانات ملحقة بحالة معينة من تعداد وتُستخرج بمطابقة الأنماط في التفرع.",
      ),
      GlossaryTerm(
        "property wrapper",
        "A type that encapsulates storage logic behind a property, applied with @State, @Published and similar annotations.",
        "نوع يغلّف منطق التخزين خلف خاصية ويُطبَّق بعلامة @ قبلها.",
      ),
      GlossaryTerm(
        "computed property",
        "A property with a getter (and optional setter) that calculates its value on access instead of storing it.",
        "خاصية لها قارئ وكاتب اختياري تحسب قيمتها عند الوصول بدل تخزينها.",
      ),
      GlossaryTerm(
        "let",
        "Declares a constant that cannot be reassigned after initialization; prefer let over var.",
        "يعلن ثابتًا لا يمكن إعادة إسناده بعد التهيئة، ويُفضَّل على المتغير.",
      ),
      GlossaryTerm(
        "var",
        "Declares a mutable variable that can be reassigned; for computed properties it also marks them settable.",
        "يعلن متغيرًا قابلًا لإعادة الإسناد، وفي الخصائص المحسوبة يعني أنها قابلة للكتابة.",
      ),
      GlossaryTerm(
        "initializer",
        "The init method that sets up an instance so all stored properties have values before use; structs get a memberwise one free.",
        "دالة التهيئة التي تجهّز النسخة بحيث تملك كل الخصائص المخزنة قيمًا قبل الاستخدام.",
      ),
      GlossaryTerm(
        "Codable",
        "The protocol pair Encodable + Decodable for converting types to and from JSON and other formats, usually synthesized automatically.",
        "زوج بروتوكولات لتحويل الأنواع من JSON وإليه، ويُولَّد تنفيذه تلقائيًا غالبًا.",
      ),
      GlossaryTerm(
        "type inference",
        "The compiler deducing a variable's type from its initial value, so let count = 0 is an Int without annotation.",
        "استنتاج المترجم نوع المتغير من قيمته الابتدائية دون كتابة النوع صراحة.",
      ),
      GlossaryTerm(
        "delegate",
        "A pattern where an object hands events or decisions to another object conforming to a protocol, held weakly to avoid retain cycles.",
        "نمط يسلّم فيه كائن الأحداث أو القرارات إلى كائن آخر مطابق لبروتوكول ويُحتفظ به بمرجع ضعيف تجنبًا لدورات الاحتفاظ.",
      ),
    ],
    'typescript': [
      GlossaryTerm(
        "type annotation",
        "Explicitly writing a value's type after a colon, e.g. let count: number = 0, checked at compile time and erased in the emitted JavaScript.",
        "كتابة نوع القيمة صراحة بعد نقطتين، ويُفحص وقت الترجمة ويُمحى من جافاسكربت الناتجة.",
      ),
      GlossaryTerm(
        "interface",
        "A named description of an object's shape that classes can implement and other interfaces can extend; declaration merging can reopen it.",
        "وصف مسمّى لشكل كائن يمكن للفئات تنفيذه وللواجهات توسيعه.",
      ),
      GlossaryTerm(
        "type alias",
        "A name for any type via type Name = ..., including unions, tuples and function signatures, unlike interface which describes object shapes.",
        "اسم لأي نوع يشمل الاتحادات والصفوف وتواقيع الدوال، بخلاف الواجهة التي تصف أشكال الكائنات.",
      ),
      GlossaryTerm(
        "union type",
        "A type that is one of several options, written A | B, e.g. string | number; you must narrow it before using type-specific members.",
        "نوع يكون أحد خيارات عدة، ويجب تضييقه قبل استخدام أعضاء خاصة بنوع معين.",
      ),
      GlossaryTerm(
        "intersection type",
        "A type combining several types with A & B, having all their members at once.",
        "نوع يجمع أنواعًا عدة فيملك كل أعضائها دفعة واحدة.",
      ),
      GlossaryTerm(
        "generics",
        "Type parameters such as function identity<T>(x: T): T, preserving type relationships instead of falling back to any.",
        "معاملات نوع تحفظ علاقات الأنواع بدل السقوط إلى النوع العام غير المفحوص.",
      ),
      GlossaryTerm(
        "enum",
        "A named set of constants; numeric enums auto-increment and create a runtime object, while const enum is inlined and erased.",
        "مجموعة مسماة من الثوابت؛ العددية منها تتزايد تلقائيًا وتنشئ كائنًا وقت التشغيل.",
      ),
      GlossaryTerm(
        "tuple",
        "An array type with fixed length and a known type per position, e.g. [string, number].",
        "نوع مصفوفة ثابت الطول معروف نوع كل موضع فيه.",
      ),
      GlossaryTerm(
        "any",
        "The escape-hatch type that disables type checking for a value; convenient but it silently spreads unsafety, so prefer unknown.",
        "نوع مهرب يعطّل فحص الأنواع لقيمة، وهو مريح لكنه ينشر عدم الأمان بصمت فيُفضَّل المجهول.",
      ),
      GlossaryTerm(
        "unknown",
        "The type-safe counterpart of any: a value of unknown type must be narrowed with checks before use.",
        "المقابل الآمن للنوع العام: قيمة النوع المجهول يجب تضييقها بالفحوص قبل استخدامها.",
      ),
      GlossaryTerm(
        "never",
        "The type of values that never occur: functions that always throw or loop forever return never, and exhaustive checks narrow to it.",
        "نوع القيم التي لا تحدث أبدًا: الدوال التي ترمي دائمًا أو تدور للأبد ترجعه.",
      ),
      GlossaryTerm(
        "type narrowing",
        "Refining a union type inside a branch using typeof, instanceof, in or equality checks, so the compiler knows the exact type there.",
        "تضييق نوع اتحادي داخل فرع بفحوص النوع والمساواة فيعرف المترجم النوع الدقيق هناك.",
      ),
      GlossaryTerm(
        "type guard",
        "A function returning a type predicate (x is string) that narrows a value's type when it returns true.",
        "دالة ترجع مسند نوع يضيّق نوع القيمة عند إرجاعها صوابًا.",
      ),
      GlossaryTerm(
        "utility type",
        "A built-in generic transforming types, e.g. Partial<T> makes properties optional, Pick<T, K> selects some, Record<K, V> builds a map type.",
        "نوع عام مدمج يحوّل الأنواع، مثل جعل الخصائص اختيارية أو انتقاء بعضها أو بناء نوع خريطة.",
      ),
      GlossaryTerm(
        "readonly",
        "A modifier preventing reassignment of a property or mutation of an array (readonly string[]) at compile time.",
        "معدّل يمنع إعادة إسناد خاصية أو تعديل مصفوفة وقت الترجمة.",
      ),
      GlossaryTerm(
        "optional property",
        "A property marked with ? that may be absent, e.g. nickname?: string, so reading it yields string | undefined.",
        "خاصية بعلامة استفهام قد تغيب، فقراءتها تعطي نصًا أو قيمة غير معرّفة.",
      ),
      GlossaryTerm(
        "literal type",
        "A type consisting of one exact value, e.g. 'left' | 'right', often combined into unions for fixed option sets.",
        "نوع مكوّن من قيمة دقيقة واحدة، ويُجمع غالبًا في اتحادات لمجموعات خيارات ثابتة.",
      ),
      GlossaryTerm(
        "tsconfig.json",
        "The file configuring the TypeScript compiler for a project: target, strict mode, module system and included files.",
        "ملف إعداد مترجم TypeScript للمشروع: الهدف والوضع الصارم ونظام الوحدات والملفات المشمولة.",
      ),
    ],
  };

  /// The terms for [courseId], or an empty list if the track
  /// is unknown. Every shipped track has a glossary.
  static List<GlossaryTerm> forCourse(String courseId) =>
      byCourse[courseId] ?? const [];
}
