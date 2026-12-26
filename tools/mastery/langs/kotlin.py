"""Kotlin mastery bank. Snippets are fragments (statements, or a
declaration followed by its use), matching the course examples.
Answers computed in Python from well-established Kotlin semantics;
no kotlinc is used. Coroutine ordering questions use only
deterministic runBlocking/sequential cases."""

COURSE_ID = "kotlin"
PREFIX = "kt"

NAMES = ["Mina", "Sara", "Ali", "Lina", "Omar", "Nora", "Karim", "Hana",
         "Yusuf", "Dana", "Rami", "Tara"]
WORDS = ["kotlin", "coroutine", "sealed", "generic", "nullable", "lambda",
         "collection", "extension", "data", "flow", "scope", "inline"]
PAIRS = [(3, 4), (7, 2), (10, 3), (5, 6), (12, 4), (9, 5),
         (15, 6), (8, 3), (20, 7), (6, 11), (14, 9), (25, 4)]
TRIPLES = [(2, 3, 4), (5, 1, 6), (4, 4, 2), (7, 3, 1), (1, 9, 5),
           (6, 2, 8), (3, 7, 3), (9, 4, 6), (8, 5, 2), (12, 3, 7),
           (4, 6, 9), (10, 2, 5)]


def diff(li, i):
    if li < 3:
        return [1, 1, 2, 1, 2, 1, 1, 2][i % 8]
    if li < 7:
        return [1, 2, 2, 3, 2, 1, 3, 2][i % 8]
    if li < 10:
        return [2, 2, 3, 2, 3, 3, 2, 3][i % 8]
    return [3, 2, 3, 3, 2, 3, 3, 3][i % 8]


def nd(v):
    return [str(v + 1), str(v - 1), str(v + 10)]


def build(bank, lessons):
    L = [lid for lid, _ in lessons]
    O, M, B, T = bank.output, bank.mc, bank.bug, bank.tf

    # ---------------- L1 Printing with println ----------------
    li, l = 0, L[0]
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "println-forms", 'fun main() { println("Hello, %s!") }' % n,
          "Hello, %s!" % n,
          ['"Hello, %s!"' % n, "Hello,%s!" % n, "Hello, %s" % n],
          "println writes the string contents plus a newline.",
          "Quotes are not printed.", diff(li, i))
        O(l, "println-forms",
          'print("%s")\nprintln(%d)' % (n, a), "%s%d" % (n, a),
          ["%s %d" % (n, a), "%s\n%d" % (n, a), "%d%s" % (a, n)],
          "print adds no newline, so output continues on the same line.",
          "Only println ends the line.", diff(li, i))
        O(l, "println-values", "println(%d + %d * %d)" % (a, a, 2),
          str(a + a * 2), nd(a + a * 2),
          "The expression evaluates first: %d + %d = %d." % (a, a * 2, a + a * 2),
          "* before +.", diff(li, i))
        O(l, "println-values", 'println("%s" + "!")' % n, n + "!",
          [n + " !", n, "!" + n],
          "String + concatenates exactly, no automatic space.",
          "Join the pieces.", diff(li, i))
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "println-collections",
          "println(listOf(%d, %d, %d))" % (a, b, c),
          "[%d, %d, %d]" % (a, b, c),
          ["[%d %d %d]" % (a, b, c), "(%d, %d, %d)" % (a, b, c),
           "%d, %d, %d" % (a, b, c)],
          "Lists print bracketed with comma-space separators.",
          "Kotlin list toString format.", diff(li, i))
        O(l, "println-collections",
          "println(%s)\nprintln(%d / %d)" % ("true" if a > b else "false",
                                            a + b, b),
          "%s\n%d" % ("true" if a > b else "false", (a + b) // b),
          ["%s\n%d" % ("false" if a > b else "true", (a + b) // b),
           "%s %d" % ("true" if a > b else "false", (a + b) // b),
           "true\n%s" % round((a + b) / b, 2)],
          "Booleans print lowercase; Int division truncates.",
          "Two lines, truncating division.", diff(li, i))
    for i, n in enumerate(NAMES):
        M(l, "print-design",
          "%s must print a value and move to a new line. Use?" % n,
          "println(value)", ["print(value)", "println value",
                             "System.out.print(value) only"],
          "println appends the newline.", "ln means line.", diff(li, i))
    bank.facts(l, "print-facts", [
        ("println in Kotlin is…",
         "A standard library function (kotlin.io)",
         ["A keyword", "A Java method you must import always",
          "A macro"],
         "kotlin.io.println is auto-imported.", "Auto-imported function.", 1),
        ("print vs println difference?",
         "println adds a newline; print does not",
         ["print adds spaces", "println prints to stderr",
          "Identical"],
         "The ln suffix is the newline.", "ln = line.", 1),
        ("println() with no argument prints…",
         "An empty line", ["Nothing", "null", "Unit"],
         "Just the newline.", "Empty line.", 1),
        ("println(null) prints…",
         "null", ["Nothing", "Unit", "It crashes"],
         "Nullable values print as the text null.", "null as text.", 2),
        ("Semicolons in Kotlin are…",
         "Optional; usually omitted",
         ["Required per statement", "Forbidden", "Only after println"],
         "Newlines separate statements.", "Optional semicolons.", 1),
        ("println(3.5) prints…",
         "3.5", ["3.500000", "3", "3,5"],
         "Double toString gives shortest form.", "Shortest float form.", 1),
        ("String literals use which quotes?",
         "Double quotes; single quotes are Char",
         ["Single quotes", "Backticks", "Either interchangeably"],
         "'a' is a Char, \"a\" is a String.", "Double for strings.", 1),
        ("println('A') prints…",
         "A", ["'A'", "65", "\"A\""],
         "Char prints as the character.", "Char as itself.", 2),
        ("Entry point of a Kotlin program?",
         "fun main() { ... }",
         ["static void main", "fun start()", "class Main only"],
         "Top-level main function.", "fun main().", 1),
        ("Comments in Kotlin use…",
         "// line and /* block */ (nestable)",
         ["# only", "-- only", "<!-- -->"],
         "Block comments can nest in Kotlin.", "C-style comments.", 2),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-println", "This code fails to compile. Which change fixes it?",
          'fun main() {\n    println("Hello, %s!)\n}' % n,
          'Add the closing quote: println("Hello, %s!")' % n,
          ["Remove println", "Add a semicolon inside the string",
           "Rename main"],
          "The string literal is unterminated.", "Count the quotes.",
          diff(li, i))
    bank.truths(l, "print-truths", [
        ("println adds a newline after the value.", True,
         "That is the ln part.", "ln = line.", 1),
        ("print and println are identical.", False,
         "print omits the newline.", "No newline in print.", 1),
        ("Kotlin requires semicolons.", False,
         "They are optional and usually omitted.", "Optional semicolons.", 1),
        ("println(listOf(1, 2)) prints [1, 2].", True,
         "List toString uses brackets and commas.", "Bracketed list.", 2),
        ("Booleans print as true/false lowercase.", True,
         "Boolean toString is lowercase.", "Lowercase bools.", 1),
        ("'a' and \"a\" are the same type.", False,
         "Char vs String.", "Char vs String.", 1),
        ("String concatenation with + adds spaces automatically.", False,
         "It joins exactly.", "Exact join.", 1),
        ("println can print any type via toString.", True,
         "It accepts Any?.", "Any value prints.", 2),
        ("fun main() needs a class around it.", False,
         "Top-level functions are allowed.", "Top-level main.", 2),
        ("println(null) crashes.", False,
         "It prints the text null.", "null prints safely.", 2),
    ])

    # ---------------- L2 Read-only variables ----------------
    li, l = 1, L[1]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "val-arith",
          "val x = %d\nval y = %d\nprintln(x + y)" % (a, b),
          str(a + b), nd(a + b),
          "x + y = %d + %d = %d." % (a, b, a + b),
          "Substitute both values.", diff(li, i))
        O(l, "val-arith",
          "var x = %d\nx += %d\nprintln(x)" % (a, b),
          str(a + b), nd(a + b),
          "var allows reassignment; x becomes %d." % (a + b),
          "var can change.", diff(li, i))
        O(l, "val-types",
          "val score: Int = %d\nprintln(score * 2)" % a,
          str(a * 2), nd(a * 2),
          "Explicit type annotation after the name with a colon.",
          "Name colon type.", diff(li, i))
        O(l, "val-types",
          "println(%d / %d)\nprintln(%d %% %d)" % (a + b, b, a + b, b),
          "%d\n%d" % ((a + b) // b, (a + b) % b),
          ["%s\n%d" % (round((a + b) / b, 2), (a + b) % b),
           "%d\n%d" % ((a + b) % b, (a + b) // b),
           "%d %d" % ((a + b) // b, (a + b) % b)],
          "Int division truncates; % is the remainder.",
          "Truncate, then remainder.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [4, 9, 15, 3, 8, 20, 6, 11, 2, 13, 7, 5])):
        O(l, "val-inference",
          'val name = "%s"\nval len = name.length\nprintln(len)' % n,
          str(len(n)), [n, str(len(n) + 1), "0"],
          "Type inference: name is String, len is Int %d." % len(n),
          "Inferred types.", diff(li, i))
        O(l, "val-inference",
          "var count = %d\ncount++\ncount++\nprintln(count)" % a,
          str(a + 2), nd(a + 2),
          "++ increments a var by one each time.",
          "Two increments.", diff(li, i))
        M(l, "val-design",
          "%s's user id never changes after login. Declare it as…?" % n,
          "val userId", ["var userId", "const val inside a function",
                         "lateinit var userId"],
          "Prefer val for read-only values; const val is top-level/object only.",
          "val for read-only.", diff(li, i))
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        O(l, "val-destructure",
          "val (x, y) = Pair(%d, %d)\nprintln(\"$y $x\")" % (a, a + 5),
          "%d %d" % (a + 5, a),
          ["%d %d" % (a, a + 5), str(a), str(a + 5)],
          "Destructuring binds components in order.",
          "Pair components in order.", diff(li, i))
        O(l, "val-destructure",
          "val price = %d.5\nprintln(price * 2)" % a,
          "%d.0" % (a * 2 + 1), ["%d.5" % (a * 2), str(a * 2), "%d.0" % a],
          "Double arithmetic: %d.5 * 2 = %d.0." % (a, a * 2 + 1),
          "Double keeps .0.", diff(li, i))
    bank.facts(l, "val-facts", [
        ("val vs var?",
         "val is read-only (assign once); var is reassignable",
         ["val is mutable", "Identical", "var is constant"],
         "Prefer val; use var when reassignment is needed.",
         "val read-only.", 1),
        ("Type inference means…",
         "The compiler deduces the type from the initializer",
         ["Types are dynamic at runtime", "No types exist",
          "All values are Any"],
         "val x = 5 infers Int statically.", "Static inference.", 1),
        ("val x = 5 infers which type?",
         "Int", ["Long", "Double", "Number"],
         "Integer literals default to Int.", "Default Int.", 1),
        ("val x = 5.0 infers…",
         "Double", ["Float", "Int", "Decimal"],
         "Floating literals default to Double.", "Default Double.", 1),
        ("const val can be declared…",
         "At top level or in objects, for compile-time constants",
         ["Inside any function", "As a local val alias",
          "Only in classes"],
         "const val requires a constant initializer.", "Top-level const.", 2),
        ("lateinit var is for…",
         "Non-null vars initialized later (before use)",
         ["Read-only values", "Primitive types",
          "Nullable vars"],
         "lateinit promises initialization before access.",
         "Initialize later.", 3),
        ("Can a val's referenced list still mutate?",
         "Yes if it is a MutableList; val fixes the reference, not contents",
         ["No, val deep-freezes", "Only with var", "Lists are immutable"],
         "val is like final: reference fixed, contents may change.",
         "Reference fixed only.", 3),
        ("Naming convention for variables?",
         "camelCase", ["snake_case", "PascalCase", "SCREAMING_SNAKE"],
         "Properties/functions use camelCase; constants SCREAMING_SNAKE.",
         "camelCase variables.", 1),
        ("val without initializer in a class…",
         "Must be initialized in init/constructor or be abstract",
         ["Defaults to null", "Defaults to 0", "Is illegal everywhere"],
         "Kotlin requires definite initialization.", "Initialize definitely.", 3),
        ("What does x++ do as a statement?",
         "Increments x by 1 (x must be var)",
         ["Returns x + 1 without changing x", "Works on val",
          "Adds 2"],
         "Increment requires a mutable variable.", "var increments.", 2),
    ])
    for i, a in enumerate([2, 5, 9, 14, 7, 11, 3, 18, 6, 10, 4, 8]):
        B(l, "fix-val-reassign",
          "This code fails to compile. Which change fixes it?",
          "val score = %d\nscore = %d\nprintln(score)" % (a, a + 1),
          "Declare it with var instead of val",
          ["Add a semicolon", "Make score a String", "Remove println"],
          "val cannot be reassigned; var can.", "val is read-only.",
          diff(li, i))
    bank.truths(l, "val-truths", [
        ("val variables cannot be reassigned.", True,
         "Assign once only.", "Read-only val.", 1),
        ("var variables can change type when reassigned.", False,
         "Type is fixed at declaration.", "Fixed type.", 2),
        ("Type inference happens at compile time.", True,
         "Kotlin is statically typed.", "Static types.", 1),
        ("val list = mutableListOf(1); list.add(2) is allowed.", True,
         "Contents mutate; reference doesn't.", "Contents can mutate.", 3),
        ("const val works inside functions.", False,
         "Only top-level/object/companion.", "Top-level const.", 2),
        ("Int division 7 / 2 equals 3.", True,
         "Truncation toward zero.", "Truncating division.", 1),
        ("7 % 2 equals 1.", True,
         "Remainder operator.", "Remainder.", 1),
        ("lateinit works with Int.", False,
         "Not for primitive types.", "No lateinit primitives.", 3),
        ("val x: Int = 5 is valid syntax.", True,
         "Name colon type.", "Annotation syntax.", 1),
        ("Preferring val over var is idiomatic Kotlin.", True,
         "Immutability by default.", "val first.", 2),
    ])

    # ---------------- L3 String templates ----------------
    li, l = 2, L[2]
    for i, (n, a) in enumerate(zip(NAMES, [5, 12, 3, 9, 17, 6, 21, 4, 10, 8, 15, 2])):
        O(l, "template-basic",
          'val name = "%s"\nprintln("Hi, $name")' % n,
          "Hi, %s" % n, ["Hi, $name", "Hi %s" % n, n],
          "$name inserts the variable's value into the string.",
          "Dollar inserts value.", diff(li, i))
        O(l, "template-basic",
          'val score = %d\nprintln("Score: ${score * 2}")' % a,
          "Score: %d" % (a * 2),
          ["Score: %d" % a, "Score: ${score * 2}", "Score:%d" % (a * 2)],
          "${...} evaluates an arbitrary expression in the template.",
          "Braces for expressions.", diff(li, i))
        O(l, "template-props",
          'val name = "%s"\nprintln("${name.length} ${name.uppercase()}")' % n,
          "%d %s" % (len(n), n.upper()),
          ["%s %d" % (n.upper(), len(n)), "%d %s" % (len(n), n),
           n.upper()],
          "Templates can call properties and methods inside ${}.",
          "Evaluate inside braces.", diff(li, i))
        O(l, "template-props",
          'println("%s".repeat(%d))' % (n[0], a % 4 + 2),
          n[0] * (a % 4 + 2),
          [n[0] * (a % 4 + 1), n, n[0]],
          "repeat(n) builds a string of n copies.",
          "Copies of the string.", diff(li, i))
    for i, w in enumerate(WORDS):
        O(l, "string-methods",
          'val s = "%s"\nprintln(s.replace("%s", "X"))' % (w, w[0]),
          w.replace(w[0], "X"),
          [w, w.upper(), "X" + w[1:] if w.count(w[0]) > 1 else w],
          "replace substitutes every occurrence.", "Replace all matches.",
          diff(li, i))
        O(l, "string-methods",
          'val s = "  %s  "\nprintln("[${s.trim()}]")' % w,
          "[%s]" % w, ["[  %s  ]" % w, w, "[%s ]" % w],
          "trim removes surrounding whitespace, returning a new string.",
          "Trim both ends.", diff(li, i))
        O(l, "string-split",
          'val parts = "%s-%s-%s".split("-")\nprintln(parts.size)'
          % (w, w, w),
          "3", ["1", "2", "compile error"],
          "split returns a List of substrings.", "Split into parts.",
          diff(li, i))
        O(l, "string-split",
          'println("%s".substring(0, 2))' % w,
          w[:2], [w, w[1:3], w[:3]],
          "substring(start, end) is half-open.", "End exclusive.",
          diff(li, i))
    for i, n in enumerate(NAMES):
        M(l, "template-design",
          "%s builds a greeting with a name and count. Idiomatic?" % n,
          'println("Hi $name, you have $count messages")',
          ['println("Hi " + name + ", you have " + count + " messages") only way',
           'println("Hi %s", name)', 'printf("Hi $name")'],
          "Templates are clearer than concatenation.", "Templates over +.",
          diff(li, i))
    bank.facts(l, "template-facts", [
        ("$name in a string template inserts…",
         "The value of variable name",
         ["A literal dollar and name", "The type name", "Nothing"],
         "Simple templates reference variables directly.",
         "Dollar inserts.", 1),
        ("${expr} is needed when…",
         "Inserting an expression, property, or method call",
         ["Always", "Never", "Only for numbers"],
         "Braces delimit arbitrary expressions.", "Braces for expressions.", 1),
        ("How do you print a literal $ in a template?",
         "Use ${'$'} escape expression",
         ["\\$", "$$", "It is impossible"],
         "${'$'} inserts a dollar sign.", "Escape via expression.", 3),
        ("Raw strings use…",
         "Triple quotes \"\"\"...\"\"\" without escapes",
         ["Single quotes", "Backticks", "r\"...\" prefix"],
         "Raw strings keep newlines and quotes literally.",
         "Triple-quoted raw.", 2),
        ("trimIndent() on a raw string…",
         "Removes common leading indentation",
         ["Trims each word", "Uppercases", "Splits lines"],
         "For readable multi-line literals in code.", "Dedent raw strings.", 2),
        ("Strings in Kotlin are…",
         "Immutable; operations return new strings",
         ["Mutable buffers", "Char arrays you can edit",
          "Reference types with +="],
         "Like Java, Kotlin strings never change in place.",
         "Immutable strings.", 2),
        ("s.length is…",
         "A property, not a method call",
         ["s.length() method", "s.size", "s.count() only"],
         "length is a property in Kotlin.", "Property, no parens.", 2),
        ("Comparing strings with == compares…",
         "Contents (structural equality)",
         ["References", "Hashes only", "Lengths"],
         "== calls equals; === compares identity.", "Content equality.", 2),
        ("StringBuilder is used to…",
         "Build strings efficiently in loops",
         ["Replace templates always", "Make strings mutable type",
          "Parse strings"],
         "Avoids quadratic concatenation.", "Efficient building.", 3),
        ("\"abc\".uppercase() returns…",
         "\"ABC\" as a new string",
         ["Mutates in place", "A CharArray", "Unit"],
         "Case methods return new strings.", "New string result.", 1),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-template",
          "This prints the literal text instead of the value. Fix it:",
          'val name = "%s"\nprintln("Hi, name")' % n,
          'Use a template: println("Hi, $name")',
          ["Add a semicolon", "Rename name to Name",
           "Use print instead of println"],
          "Without $, name is just literal text.", "Dollar inserts value.",
          diff(li, i))
    bank.truths(l, "template-truths", [
        ("$name inserts a variable's value.", True,
         "Simple template syntax.", "Dollar inserts.", 1),
        ("${name.length} evaluates the expression.", True,
         "Braced templates take expressions.", "Braces evaluate.", 1),
        ("Kotlin strings are mutable.", False,
         "Operations return new strings.", "Immutable strings.", 2),
        ("== on strings compares contents.", True,
         "Structural equality via equals.", "Content equality.", 2),
        ("=== compares referential identity.", True,
         "Same object check.", "Identity check.", 3),
        ("Raw strings need escape sequences for quotes.", False,
         "Triple quotes allow literal quotes.", "Raw means literal.", 2),
        ("s.length() with parentheses is correct Kotlin.", False,
         "length is a property: s.length.", "Property access.", 2),
        ("Templates work in raw strings too.", True,
         "$ inserts values in triple-quoted strings.", "Templates everywhere.", 3),
        ("\"a\" + 1 gives \"a1\".", True,
         "String plus any value concatenates its toString.",
         "String plus value.", 2),
        ("1 + \"a\" compiles as string concat.", False,
         "Plus with String on the right is not defined for Int.",
         "String must be left.", 3),
    ])

    # ---------------- L4 If expressions ----------------
    li, l = 3, L[3]
    for i, a in enumerate([3, 10, 7, 15, 9, 20, 4, 12, 8, 25, 6, 11]):
        grade = "A" if a >= 15 else ("B" if a >= 10 else "C")
        O(l, "if-branches",
          "val score = %d\nif (score >= 15) println(\"A\")\n"
          "else if (score >= 10) println(\"B\")\nelse println(\"C\")" % a,
          grade, [g for g in "ABC" if g != grade] + ["AB"],
          "Branches test top to bottom; score=%d gives %s." % (a, grade),
          "First true branch.", diff(li, i))
        O(l, "if-expression",
          "val n = %d\nval label = if (n %% 2 == 0) \"even\" else \"odd\"\n"
          "println(label)" % a,
          "even" if a % 2 == 0 else "odd",
          ["odd" if a % 2 == 0 else "even", "even odd", "compile error"],
          "if is an expression returning a value.", "if returns value.",
          diff(li, i))
        O(l, "when-basic",
          "val n = %d\nprintln(when (n) {\n    0 -> \"zero\"\n"
          "    in 1..9 -> \"single\"\n    else -> \"many\"\n})" % a,
          "zero" if a == 0 else ("single" if a <= 9 else "many"),
          [x for x in ["zero", "single", "many"]
           if x != ("zero" if a == 0 else ("single" if a <= 9 else "many"))],
          "when matches values and ranges top to bottom.",
          "when branches in order.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        res = "both" if (a > 5 and b > 3) else "no"
        O(l, "bool-logic",
          "val a = %d\nval b = %d\n"
          "println(if (a > 5 && b > 3) \"both\" else \"no\")" % (a, b),
          res, ["no" if res == "both" else "both", "both no", "error"],
          "&& needs both comparisons true.", "Evaluate both.", diff(li, i))
        res2 = "yes" if (a < 5 or b > 8) else "no"
        O(l, "bool-logic",
          "val a = %d\nval b = %d\n"
          "println(if (!(a >= 5) || b > 8) \"yes\" else \"no\")" % (a, b),
          res2, ["no" if res2 == "yes" else "yes", "yes no", "error"],
          "!(a>=5) means a<5; || needs one true side.", "Negate then OR.",
          diff(li, i))
        O(l, "when-ranges",
          "val n = %d\nprintln(when {\n    n < 0 -> \"neg\"\n"
          "    n == 0 -> \"zero\"\n    else -> \"pos\"\n})" % (a - b),
          "neg" if a < b else ("zero" if a == b else "pos"),
          [x for x in ["neg", "zero", "pos"]
           if x != ("neg" if a < b else ("zero" if a == b else "pos"))],
          "when without argument tests boolean conditions.",
          "Boolean when branches.", diff(li, i))
    for i, a in enumerate([0, 1, 5, 8, 13, 21, 3, 7, 10, 17, 4, 9]):
        O(l, "nested-if",
          "val n = %d\nprintln(\n    if (n > 0) {\n"
          "        if (n > 10) \"big\" else \"small\"\n"
          "    } else \"zero\"\n)" % a,
          "big" if a > 10 else ("small" if a > 0 else "zero"),
          [x for x in ["big", "small", "zero"]
           if x != ("big" if a > 10 else ("small" if a > 0 else "zero"))],
          "Outer condition first, then inner.", "Trace outer, inner.",
          diff(li, i))
        M(l, "when-design",
          "Mapping status codes (%d and others) to labels: best construct?" % a,
          "when (code) { ... } expression",
          ["Nested ifs five deep", "Ternary chains", "goto labels"],
          "when is Kotlin's multi-branch expression.", "when for many branches.",
          diff(li, i))
    bank.facts(l, "if-facts", [
        ("if in Kotlin is…",
         "An expression that returns a value",
         ["Only a statement", "A macro", "Ternary only"],
         "val x = if (c) a else b replaces ternary.", "if returns value.", 2),
        ("Does Kotlin have a ternary ?: operator?",
         "No; if expressions serve that role",
         ["Yes", "Only for booleans", "Behind a flag"],
         "No ?: ternary (?: is Elvis for null).", "if is the ternary.", 2),
        ("when as an expression must be…",
         "Exhaustive (else or all cases covered)",
         ["At most 3 branches", "Only for enums", "Sorted"],
         "Expression when needs else unless provably exhaustive.",
         "Cover all cases.", 3),
        ("Conditions in Kotlin must be…",
         "Boolean (no truthiness)",
         ["Any number", "Non-null", "0 or 1"],
         "if (1) does not compile.", "Boolean only.", 1),
        ("in operator in when branch checks…",
         "Membership in a range/collection",
         ["Type", "Import", "Iteration"],
         "in 1..9 matches range membership.", "Membership test.", 2),
        ("is operator checks…",
         "Type, with smart cast after",
         ["Equality", "Identity", "Null"],
         "if (x is String) smart-casts x.", "Type check + cast.", 3),
        ("Smart casts work when…",
         "The variable cannot change between check and use (val)",
         ["Always for var", "Only for Any", "Never"],
         "val + is check enables smart cast.", "val enables smart cast.", 3),
        ("&& and || in Kotlin…",
         "Short-circuit like most languages",
         ["Evaluate both always", "Are bitwise", "Don't exist"],
         "Right side may not run.", "Short-circuit logic.", 2),
        ("when branches use which arrow?",
         "->", ["=>", ":", "then"],
         "condition -> result.", "Arrow branches.", 1),
        ("Multiple when conditions combine with…",
         "Commas: 1, 2 -> \"small\"",
         ["||", "and", "Semicolons"],
         "Comma lists values for one branch.", "Comma combines.", 2),
    ])
    for i, a in enumerate([1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34]):
        B(l, "fix-if-cond", "This code fails to compile. Which change fixes it?",
          "val score = %d\nif (score) println(\"yes\")" % a,
          "Compare explicitly: if (score > 0)",
          ["Remove parentheses", "Make score a String", "Add else"],
          "Conditions must be Boolean; no truthiness.", "Boolean condition.",
          diff(li, i))
    bank.truths(l, "if-truths", [
        ("if can return a value in Kotlin.", True,
         "Expression if with else.", "if returns value.", 2),
        ("Kotlin has a ternary ?: operator.", False,
         "?: is Elvis; if is the conditional expression.", "No ternary.", 2),
        ("when replaces switch with more power.", True,
         "Ranges, types, conditions.", "when over switch.", 2),
        ("Conditions accept integers as truthy.", False,
         "Boolean only.", "Boolean conditions.", 1),
        ("Expression when requires exhaustiveness.", True,
         "Else or full coverage.", "Cover all cases.", 3),
        ("is checks type and smart-casts vals.", True,
         "Smart cast after is.", "Type check casts.", 3),
        ("Braces are required for single-statement if bodies.", False,
         "Single expression bodies need no braces.", "Braces optional.", 2),
        ("&& short-circuits.", True,
         "Right side may skip.", "Short-circuit.", 2),
        ("when without argument tests booleans.", True,
         "Branch conditions are Boolean expressions.", "Boolean when.", 3),
        ("else is required for statement if.", False,
         "Statement if may omit else.", "Else optional.", 1),
    ])

    # ---------------- L5 Ranges and for loops ----------------
    li, l = 4, L[4]
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        O(l, "ranges",
          "for (i in 1..%d) print(i)" % a,
          "".join(str(x) for x in range(1, a + 1)),
          ["".join(str(x) for x in range(1, a)),
           "".join(str(x) for x in range(0, a + 1)),
           " ".join(str(x) for x in range(1, a + 1))],
          "1..%d includes both ends." % a, ".. includes end.", diff(li, i))
        O(l, "ranges",
          "for (i in 0 until %d) print(i)" % a,
          "".join(str(x) for x in range(0, a)),
          ["".join(str(x) for x in range(0, a + 1)),
           "".join(str(x) for x in range(1, a)),
           "".join(str(x) for x in range(1, a + 1))],
          "until excludes the end value.", "until excludes end.",
          diff(li, i))
        O(l, "range-ops",
          "for (i in %d downTo 1) print(i)" % a,
          "".join(str(x) for x in range(a, 0, -1)),
          ["".join(str(x) for x in range(1, a + 1)),
           "".join(str(x) for x in range(a, 1, -1)),
           "".join(str(x) for x in range(a - 1, 0, -1))],
          "downTo counts downward inclusively.", "Down to 1 inclusive.",
          diff(li, i))
        O(l, "range-ops",
          "for (i in 0..%d step 2) print(i)" % (a * 2),
          "".join(str(x) for x in range(0, a * 2 + 1, 2)),
          ["".join(str(x) for x in range(0, a * 2, 2)),
           "".join(str(x) for x in range(1, a * 2 + 1, 2)),
           "".join(str(x) for x in range(0, a * 2 + 1))],
          "step 2 takes every second value.", "Stride of 2.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        vals = [a, b, a + b]
        O(l, "for-collection",
          "for (n in listOf(%d, %d, %d)) print(\"$n \")" % tuple(vals),
          "".join("%d " % v for v in vals),
          [" ".join(str(v) for v in vals),
           "".join("%d " % v for v in reversed(vals)),
           "".join(str(v) for v in vals)],
          "for iterates collection elements in order.", "Order preserved.",
          diff(li, i))
        O(l, "for-collection",
          "for ((i, n) in listOf(%d, %d).withIndex()) print(\"$i:$n;\")"
          % (a, b),
          "0:%d;1:%d;" % (a, b),
          ["1:%d;2:%d;" % (a, b), "%d:0;%d:1;" % (a, b),
           "0:%d;1:%d" % (a, b)],
          "withIndex pairs 0-based index with each element.",
          "Index from 0.", diff(li, i))
        O(l, "while-repeat",
          "var n = %d\nvar steps = 0\nwhile (n > 1) {\n"
          "    n /= 2\n    steps++\n}\nprintln(steps)" % (a + b),
          str((a + b).bit_length() - 1), nd((a + b).bit_length() - 1),
          "Halving reaches 1 in %d steps." % ((a + b).bit_length() - 1),
          "Count halvings.", diff(li, i))
        O(l, "while-repeat",
          "repeat(%d) { print(it) }" % (a % 5 + 2),
          "".join(str(x) for x in range(a % 5 + 2)),
          ["".join(str(x) for x in range(1, a % 5 + 3)),
           "".join(str(x) for x in range(a % 5 + 1)), ""],
          "repeat(n) runs the lambda n times with it = 0..n-1.",
          "it counts from 0.", diff(li, i))
    for i, a in enumerate([10, 7, 12, 5, 9, 15, 6, 11, 8, 14, 4, 13]):
        O(l, "break-continue",
          "for (i in 1..%d) {\n    if (i %% 2 == 1) continue\n"
          "    print(i)\n}" % a,
          "".join(str(x) for x in range(1, a + 1) if x % 2 == 0),
          ["".join(str(x) for x in range(1, a + 1) if x % 2 == 1),
           "".join(str(x) for x in range(1, a + 1)), ""],
          "continue skips odd values.", "Skip odds.", diff(li, i))
        M(l, "loop-design",
          "Iterating indexes 0..size-1 of a list (%d items). Idiomatic?" % a,
          "for (i in list.indices) or withIndex()",
          ["for (i in 0..list.size)", "while (true) with break only",
           "for (i in 1..list.size)"],
          "indices gives the valid index range.", "Use indices.", diff(li, i))
    bank.facts(l, "range-facts", [
        ("1..5 includes…", "1, 2, 3, 4, 5",
         ["1, 2, 3, 4", "0 to 5", "5 only"],
         ".. is inclusive in Kotlin.", "Inclusive range.", 1),
        ("1 until 5 includes…", "1, 2, 3, 4",
         ["1 to 5", "0 to 4", "5 only"],
         "until excludes the end.", "until excludes.", 1),
        ("5 downTo 1 gives…", "5, 4, 3, 2, 1",
         ["1 to 5", "5, 4, 3, 2", "Empty"],
         "downTo descends inclusively.", "Descending inclusive.", 1),
        ("step in a range…",
         "Sets the stride: 0..10 step 2",
         ["Skips first elements", "Reverses", "Limits count"],
         "step is an infix function on progressions.", "Stride with step.", 2),
        ("x in 1..10 checks…",
         "Whether x is between 1 and 10 inclusive",
         ["Iteration", "Type", "Import"],
         "in tests range membership.", "Membership test.", 2),
        ("for (c in \"abc\") iterates…",
         "Characters 'a', 'b', 'c'",
         ["Bytes", "Indexes", "Substrings"],
         "Strings iterate as Char.", "Chars of string.", 2),
        ("Labeled break loop@ allows…",
         "Breaking an outer loop from an inner one",
         ["Goto anywhere", "Naming functions", "Faster loops"],
         "break@loop targets the labeled loop.", "Label outer loop.", 3),
        ("do-while differs from while by…",
         "Body runs at least once before checking",
         ["Checking twice", "No condition", "Returning a value"],
         "do { } while (cond) checks after.", "Runs once minimum.", 2),
        ("repeat(3) { } runs the block…",
         "3 times with it = 0, 1, 2",
         ["Forever", "Once", "With it = 1, 2, 3"],
         "repeat passes the iteration index.", "it from 0.", 2),
        ("(1..5).reversed() gives…",
         "5, 4, 3, 2, 1 as a progression",
         ["1 to 5", "Empty", "A sorted list only"],
         "reversed flips progression direction.", "Reversed progression.", 3),
    ])
    for i, a in enumerate([3, 5, 7, 9, 11, 4, 6, 8, 10, 12, 14, 16]):
        B(l, "fix-range-offbyone",
          "The loop should print 1 through %d but stops early. Fix it:" % a,
          "for (i in 1 until %d) print(i)" % a,
          "Use 1..%d (inclusive) or 1 until %d" % (a, a + 1),
          ["Use 0..%d" % a, "Add break", "Use while (true)"],
          "until excludes the end; .. includes it.", "Inclusive needs ..",
          diff(li, i))
    bank.truths(l, "range-truths", [
        ("1..5 includes 5.", True, "Inclusive range.", "End included.", 1),
        ("1 until 5 includes 5.", False, "until excludes end.", "End excluded.", 1),
        ("Ranges can be used with in checks.", True,
         "Membership testing.", "in checks range.", 2),
        ("for loops need an index variable.", False,
         "They iterate values directly.", "Values directly.", 1),
        ("continue skips to next iteration.", True,
         "Rest of body skipped.", "Skip ahead.", 1),
        ("step must be positive.", True,
         "Negative step throws; use downTo.", "Positive step.", 3),
        ("downTo with step works: 10 downTo 0 step 2.", True,
         "Descending progression with stride.", "Down with step.", 3),
        ("Char ranges work: 'a'..'z'.", True,
         "Char progressions exist.", "Char ranges.", 2),
        ("while conditions must be Boolean.", True,
         "No truthiness.", "Boolean only.", 1),
        ("repeat is a loop keyword.", False,
         "It is a standard library inline function.", "Function, not keyword.", 3),
    ])

    # ---------------- L6 Functions ----------------
    li, l = 5, L[5]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "fn-basic",
          "fun add(a: Int, b: Int): Int {\n    return a + b\n}\n"
          "println(add(%d, %d))" % (a, b),
          str(a + b), nd(a + b),
          "Block body with explicit return.", "Add the arguments.",
          diff(li, i))
        O(l, "fn-basic",
          "fun double(x: Int): Int = x * 2\nprintln(double(%d))" % a,
          str(a * 2), nd(a * 2),
          "Expression body with = returns the expression.", "Expression body.",
          diff(li, i))
        O(l, "fn-defaults-named",
          "fun greet(name: String, punct: String = \"!\"): String =\n"
          "    \"Hi $name$punct\"\nprintln(greet(\"%s\"))" % NAMES[i],
          "Hi %s!" % NAMES[i],
          ["Hi %s" % NAMES[i], "Hi, %s!" % NAMES[i], "compile error"],
          "Default parameter values fill omitted arguments.",
          "Default fills in.", diff(li, i))
        O(l, "fn-defaults-named",
          "fun area(w: Int, h: Int): Int = w * h\n"
          "println(area(h = %d, w = %d))" % (b, a),
          str(a * b), nd(a * b),
          "Named arguments can be passed in any order.", "Names match params.",
          diff(li, i))
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        import math as _m
        O(l, "fn-recursion-vararg",
          "fun fact(n: Int): Int = if (n <= 1) 1 else n * fact(n - 1)\n"
          "println(fact(%d))" % a,
          str(_m.factorial(a)), nd(_m.factorial(a)),
          "Recursive expression-body function: %d! = %d."
          % (a, _m.factorial(a)), "Unroll recursion.", diff(li, i))
        O(l, "fn-recursion-vararg",
          "fun sum(vararg nums: Int): Int = nums.sum()\n"
          "println(sum(%d, %d, %d))" % (a, a + 1, a + 2),
          str(3 * a + 3), nd(3 * a + 3),
          "vararg collects arguments into an array.", "Sum varargs.",
          diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [2, 5, 8, 3, 11, 6, 9, 4, 13, 7, 10, 12])):
        O(l, "fn-lambda",
          "val scale = { x: Int -> x * %d }\nprintln(scale(%d))" % (a, a),
          str(a * a), nd(a * a),
          "Lambdas are values; call them like functions.", "Call the lambda.",
          diff(li, i))
        O(l, "fn-lambda",
          "fun apply(x: Int, f: (Int) -> Int): Int = f(x)\n"
          "println(apply(%d) { it + 1 })" % a,
          str(a + 1), nd(a + 1),
          "Trailing lambda syntax with implicit it parameter.",
          "Trailing lambda, it param.", diff(li, i))
        M(l, "fn-design",
          "%s's function has many optional settings. Kotlin idiom?" % n,
          "Default parameter values (and named arguments at call sites)",
          ["Overloads for every combination", "A global config var",
           "Nullable parameters without defaults"],
          "Defaults + named args replace overload explosion.",
          "Defaults and names.", diff(li, i))
    bank.facts(l, "fn-facts", [
        ("Function return type Unit means…",
         "No meaningful return value (like void)",
         ["Null", "Empty list", "Error"],
         "Unit is a real type with one value.", "Unit = no value.", 2),
        ("Expression body functions use…",
         "= followed by a single expression",
         ["return always", "Braces only", "-> arrow"],
         "fun f(x: Int): Int = x * 2.", "Equals expression body.", 2),
        ("Default parameter values allow…",
         "Omitting arguments at call sites",
         ["Changing types", "Overloading automatically",
          "Nullable returns"],
         "Defaults fill omitted args.", "Omit with defaults.", 2),
        ("Named arguments help by…",
         "Clarifying which value goes to which parameter",
         ["Speeding calls", "Skipping types", "Reordering always required"],
         "area(w = 3, h = 4) is self-documenting.", "Names clarify.", 2),
        ("vararg parameter inside the function is…",
         "An array of the element type",
         ["A List", "A single value", "A lambda"],
         "vararg nums: Int gives IntArray.", "Array inside.", 3),
        ("Spread operator * passes…",
         "An array's elements as vararg arguments",
         ["A pointer", "A copy", "Named args"],
         "sum(*intArrayOf(1, 2)).", "Spread the array.", 3),
        ("Local functions are…",
         "Functions declared inside other functions, capturing locals",
         ["Illegal", "Only lambdas", "Static methods"],
         "Nested fun can access enclosing variables.", "Nested captures.", 3),
        ("Infix functions allow…",
         "Calls like 1 to \"one\" without dot/parens",
         ["Operator overloading all", "Macros", "Async calls"],
         "infix fun enables readable DSLs.", "Infix calls.", 3),
        ("Tail recursion optimization needs…",
         "tailrec modifier and recursive call as last operation",
         ["Nothing; always optimized", "inline", "suspend"],
         "tailrec compiles recursion to a loop.", "tailrec loops.", 3),
        ("Single-expression lambda parameter it is…",
         "The implicit name for a one-parameter lambda",
         ["A keyword for loops", "The receiver", "A global"],
         "{ it * 2 } uses implicit it.", "Implicit it.", 2),
    ])
    for i, a in enumerate([2, 4, 6, 8, 10, 3, 5, 7, 9, 11, 12, 14]):
        B(l, "fix-fn-return",
          "This fails: a return value is required. Fix it:",
          "fun double(x: Int): Int {\n    x * 2\n}\nprintln(double(%d))" % a,
          "Add return, or use expression body: = x * 2",
          ["Remove the Int return type and keep printing result",
           "Rename double", "Add semicolon"],
          "Block bodies need explicit return for non-Unit results.",
          "Return explicitly.", diff(li, i))
    bank.truths(l, "fn-truths", [
        ("Functions can have default parameter values.", True,
         "Defaults fill omitted args.", "Defaults allowed.", 2),
        ("Named arguments can reorder parameters.", True,
         "Names bind values to parameters.", "Reorder by name.", 2),
        ("Lambdas are first-class values.", True,
         "Store and pass them.", "Functions as values.", 2),
        ("Kotlin functions support overloading.", True,
         "Same name, different parameters.", "Overloads exist.", 2),
        ("Expression body needs return keyword.", False,
         "= expression returns it.", "No return needed.", 2),
        ("vararg must be the last parameter (usually).", True,
         "Or use named args after it.", "Vararg last.", 3),
        ("Unit functions return a value of type Unit.", True,
         "Unit is a singleton type.", "Unit value.", 3),
        ("Trailing lambda works when last parameter is a function.", True,
         "Lambda outside parentheses.", "Trailing lambda.", 3),
        ("Recursion always stack-overflows in Kotlin.", False,
         "Depth matters; tailrec helps.", "Depth dependent.", 3),
        ("Parameter types are inferred in fun declarations.", False,
         "Parameters need explicit types.", "Annotate params.", 2),
    ])

    # ---------------- L7 Lists and indexes ----------------
    li, l = 6, L[6]
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "list-access",
          "val scores = listOf(%d, %d, %d)\nprintln(scores[1])" % (a, b, c),
          str(b), [str(a), str(c), str(a + b + c)],
          "Indexes are 0-based; scores[1] is %d." % b, "Second element.",
          diff(li, i))
        O(l, "list-access",
          "val scores = listOf(%d, %d, %d)\n"
          "println(scores.getOrNull(5))" % (a, b, c),
          "null", ["0", "IndexOutOfBoundsException", str(c)],
          "getOrNull returns null instead of throwing.", "Safe access null.",
          diff(li, i))
        O(l, "list-mutate",
          "val items = mutableListOf(%d, %d)\nitems.add(%d)\n"
          "println(items)" % (a, b, c),
          "[%d, %d, %d]" % (a, b, c),
          ["[%d, %d]" % (a, b), "[%d, %d, %d]" % (c, a, b), str(c)],
          "MutableList add appends to the end.", "Add appends.", diff(li, i))
        O(l, "list-mutate",
          "val items = mutableListOf(%d, %d, %d)\nitems.removeAt(0)\n"
          "println(items)" % (a, b, c),
          "[%d, %d]" % (b, c),
          ["[%d, %d, %d]" % (a, b, c), "[%d, %d]" % (a, b), "[]"],
          "removeAt shifts remaining elements left.", "Remove by index.",
          diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "list-props",
          "val v = listOf(%d, %d, %d)\nprintln(\"${v.size} ${v.first()} "
          "${v.last()}\")" % (a, b, a + b),
          "3 %d %d" % (a, a + b),
          ["3 %d %d" % (a + b, a), "%d %d" % (a, a + b), "2 %d %d" % (a, b)],
          "size, first(), and last() describe the list.", "Size and ends.",
          diff(li, i))
        O(l, "list-props",
          "val v = listOf(%d, %d)\nprintln(%d in v)" % (a, b, b),
          "true", ["false", "compile error", "null"],
          "in checks membership via contains.", "Membership with in.",
          diff(li, i))
        O(l, "list-transform",
          "val v = listOf(%d, %d, %d)\nprintln(v.sorted())" % (b, a, a + b),
          str(sorted([b, a, a + b])),
          [str([b, a, a + b]), str(sorted([b, a, a + b], reverse=True)),
           "[]"],
          "sorted returns a new ascending list.", "Sorted copy.", diff(li, i))
        O(l, "list-transform",
          "val v = listOf(%d, %d, %d)\nprintln(v.sum())" % (a, b, b),
          str(a + 2 * b), nd(a + 2 * b),
          "sum adds numeric elements.", "Sum elements.", diff(li, i))
    for i, n in enumerate(NAMES):
        M(l, "list-design",
          "%s exposes a list that callers must not modify. Return type?" % n,
          "List<T> (read-only interface) backed by a MutableList internally",
          ["MutableList<T> for everyone", "Array<T> always",
           "var list"],
          "Read-only List interface hides mutation.", "Expose read-only.",
          diff(li, i))
    bank.facts(l, "list-facts", [
        ("listOf creates…",
         "A read-only List (no add/remove in the interface)",
         ["A MutableList", "An array", "A Set"],
         "listOf returns List; mutableListOf returns MutableList.",
         "Read-only list.", 2),
        ("List vs MutableList?",
         "MutableList adds mutation operations; List is read-only view",
         ["Identical", "List is mutable", "MutableList is sorted"],
         "Interface segregation for collections.", "Read vs write.", 2),
        ("Indexing out of bounds…",
         "Throws IndexOutOfBoundsException",
         ["Returns null", "Returns 0", "Wraps around"],
         "Use getOrNull for safe access.", "Throws on bad index.", 2),
        ("emptyList<String>() creates…",
         "An empty read-only list with known element type",
         ["A null list", "A mutable list", "An array"],
         "Type must be inferable or explicit.", "Typed empty list.", 2),
        ("Lists preserve…",
         "Insertion order and duplicates",
         ["Sorted order", "Uniqueness", "Hash order"],
         "Unlike sets, lists keep order and duplicates.", "Order + duplicates.", 2),
        ("first() on an empty list…",
         "Throws NoSuchElementException; firstOrNull returns null",
         ["Returns null", "Returns 0", "Compiles to Unit"],
         "OrNull variants are the safe forms.", "Safe OrNull forms.", 3),
        ("subList(from, to) is…",
         "A view of elements from..to-1",
         ["A copy always", "Inclusive of to", "Reversed"],
         "Half-open range view.", "Half-open view.", 3),
        ("indexOf returns…",
         "First matching index or -1",
         ["Boolean", "Last index", "Null if absent"],
         "-1 signals absence.", "-1 for absent.", 2),
        ("Arrays in Kotlin (arrayOf) differ from lists by…",
         "Fixed size, mutable elements, invariant type",
         ["Growable", "Read-only", "Sorted"],
         "Prefer lists unless arrays are required (vararg/Java).",
         "Fixed-size arrays.", 3),
        ("listOf(1, 2) == listOf(1, 2) is…",
         "true (structural equality)",
         ["false (identity)", "Compile error", "Undefined"],
         "List equals compares elements.", "Element equality.", 2),
    ])
    for i, a in enumerate([4, 6, 8, 10, 12, 5, 7, 9, 11, 13, 15, 17]):
        B(l, "fix-list-index", "This code throws at runtime. Which change fixes it?",
          "val v = listOf(%d, %d, %d)\nprintln(v[3])" % (a, a + 1, a + 2),
          "Use v[2] for the last element, or v.getOrNull(3)",
          ["Use v[4]", "Make v a var", "Use mutableListOf"],
          "A 3-element list has indexes 0..2.", "Last index len-1.",
          diff(li, i))
    bank.truths(l, "list-truths", [
        ("listOf returns a read-only List.", True,
         "No mutation methods in interface.", "Read-only interface.", 2),
        ("MutableList can be passed where List is expected.", True,
         "MutableList extends List.", "Subtype relationship.", 3),
        ("Lists allow duplicate elements.", True,
         "Unlike sets.", "Duplicates OK.", 2),
        ("v[0] is the first element.", True,
         "0-based indexing.", "Zero-based.", 1),
        ("getOrNull returns null out of bounds.", True,
         "Safe access.", "Null when absent.", 2),
        ("sorted() mutates the original list.", False,
         "It returns a new list; sort() mutates MutableList.",
         "sorted copies.", 3),
        ("List equality compares elements.", True,
         "Structural equality.", "Element-wise equals.", 2),
        ("emptyList() needs no type anywhere.", False,
         "Element type must be inferable.", "Type from context.", 3),
        ("in operator works for list membership.", True,
         "contains via in.", "Membership in.", 2),
        ("Arrays and lists are interchangeable types.", False,
         "Different types; convert with toList().", "Convert explicitly.", 3),
    ])

    # ---------------- L8 Collections & functional ops ----------------
    li, l = 7, L[7]
    for i, (a, b, c) in enumerate(TRIPLES):
        vals = [a, b, c]
        O(l, "map-filter",
          "val v = listOf(%d, %d, %d)\nprintln(v.map { it * 2 })"
          % tuple(vals),
          str([x * 2 for x in vals]),
          [str(vals), str([x + 2 for x in vals]),
           str([x * 2 for x in reversed(vals)])],
          "map transforms each element into a new list.", "Map transforms.",
          diff(li, i))
        O(l, "map-filter",
          "val v = listOf(%d, %d, %d)\nprintln(v.filter { it %% 2 == 0 })"
          % tuple(vals),
          str([x for x in vals if x % 2 == 0]),
          [str([x for x in vals if x % 2 == 1]), str(vals), "[]"],
          "filter keeps elements matching the predicate.", "Keep matches.",
          diff(li, i))
        O(l, "fold-reduce",
          "val v = listOf(%d, %d, %d)\n"
          "println(v.fold(0) { acc, x -> acc + x })" % tuple(vals),
          str(sum(vals)), nd(sum(vals)),
          "fold accumulates from the initial value.", "Accumulate sum.",
          diff(li, i))
        O(l, "fold-reduce",
          "val v = listOf(%d, %d, %d)\nprintln(v.count { it > %d })"
          % (a, b, c, b),
          str(sum(1 for x in vals if x > b)),
          nd(sum(1 for x in vals if x > b)),
          "count with predicate counts matches.", "Count matches.",
          diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "group-associate",
          "val words = listOf(\"a%d\", \"b%d\", \"a%d\")\n"
          "println(words.groupBy { it.first() }.keys)" % (a, b, b),
          "[a, b]", ["[b, a]", "{a, b}", "[a, b, a]"],
          "groupBy keys appear in first-encounter order (LinkedHashMap).",
          "Keys in encounter order.", diff(li, i))
        O(l, "group-associate",
          "val pairs = listOf(%d to \"x\", %d to \"y\")\n"
          "println(pairs.toMap()[%d])" % (a, b, b),
          "y", ["x", "null", "compile error"],
          "toMap builds a Map from pairs; lookup by key.", "Map lookup.",
          diff(li, i))
        O(l, "any-all-find",
          "val v = listOf(%d, %d, %d)\n"
          "println(\"${v.any { it > %d }} ${v.all { it > 0 }}\")"
          % (a, b, a + b, a),
          "%s true" % str(b > a or a + b > a).lower(),
          ["false true", "true false", "compile error"],
          "any tests existence; all tests every element.", "Any and all.",
          diff(li, i))
        O(l, "any-all-find",
          "val v = listOf(%d, %d, %d)\nprintln(v.find { it %% 2 == 0 })"
          % (a, b, a + b),
          str(next((x for x in [a, b, a + b] if x % 2 == 0), "null")),
          ["null" if any(x % 2 == 0 for x in [a, b, a + b]) else "0",
           str(a), "compile error"],
          "find returns the first match or null.", "First match or null.",
          diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "map-entries",
          "val scores = mapOf(\"%s\" to %d, \"%s\" to %d)\n"
          "println(scores[\"%s\"])" % (n, i + 80, NAMES[(i + 1) % 12],
                                      i + 85, n),
          str(i + 80), [str(i + 85), "null", "compile error"],
          "Map lookup by key returns the value or null if absent.",
          "Lookup by key.", diff(li, i))
        M(l, "collection-design",
          "%s needs unique tags with fast membership checks. Use?" % n,
          "Set<String> (setOf / mutableSetOf)",
          ["List<String> with contains scans", "Map<String, String>",
           "Array<String>"],
          "Sets enforce uniqueness and fast contains.", "Set for uniqueness.",
          diff(li, i))
    bank.facts(l, "collection-facts", [
        ("map vs flatMap?",
         "map transforms 1-to-1; flatMap transforms to collections and flattens",
         ["Identical", "flatMap filters", "map is lazy always"],
         "flatMap: one element becomes many, merged.", "Flatten after map.", 3),
        ("Sequences (asSequence) are…",
         "Lazy collection pipelines evaluated on demand",
         ["Sorted lists", "Parallel streams", "Mutable lists"],
         "Sequences avoid intermediate collections for big chains.",
         "Lazy pipelines.", 3),
        ("reduce vs fold?",
         "reduce starts from first element (throws if empty); fold takes initial",
         ["Identical", "fold throws if empty", "reduce takes initial"],
         "fold is safe on empty collections.", "fold has initial.", 3),
        ("partition splits a collection into…",
         "Pair of lists: matching and non-matching",
         ["Sorted halves", "Keys and values", "Even/odd indexes"],
         "partition(predicate) returns Pair<List, List>.", "Two lists out.", 3),
        ("distinct() returns…",
         "List with duplicates removed, order preserved",
         ["A Set", "Sorted list", "Reversed list"],
         "First occurrences kept.", "Dedupe preserving order.", 3),
        ("zip combines…",
         "Two collections into pairs, stopping at the shorter",
         ["All combinations", "Sorted merge", "Keys only"],
         "zip pairs positionally.", "Positional pairs.", 3),
        ("Map keys must be…",
         "Unique; later duplicates overwrite earlier values",
         ["Sorted", "Strings only", "Nullable"],
         "toMap keeps the last value per key.", "Unique keys.", 3),
        ("sumOf { } computes…",
         "Sum of a selector applied to each element",
         ["Count", "Average", "Product"],
         "sumOf { it.price } totals a property.", "Sum of selector.", 3),
        ("maxByOrNull { } returns…",
         "Element with maximum selector value, or null if empty",
         ["The maximum selector value", "Index", "Boolean"],
         "Returns the element, not the key.", "Element, not key.", 3),
        ("Collection operations like map return…",
         "New collections; originals unchanged",
         ["Mutated originals", "Views always", "Unit"],
         "Functional ops are non-mutating.", "New collections.", 2),
    ])
    for i, a in enumerate([2, 4, 6, 8, 10, 12, 3, 5, 7, 9, 11, 13]):
        B(l, "fix-reduce-empty",
          "This can throw on an empty list. Safer fix?",
          "val v = listOf<Int>()\nprintln(v.reduce { acc, x -> acc + x })"
          " // case %d" % a,
          "Use fold(0) { acc, x -> acc + x } or sum()",
          ["Catch and ignore", "Make v a var", "Add a dummy element"],
          "reduce has no initial value and throws when empty; fold is safe.",
          "fold handles empty.", diff(li, i))
    bank.truths(l, "collection-truths", [
        ("map returns a new list.", True,
         "Original unchanged.", "New list out.", 2),
        ("filter keeps matching elements.", True,
         "Predicate decides.", "Keep matches.", 2),
        ("Sequences evaluate lazily.", True,
         "On-demand pipeline.", "Lazy sequences.", 3),
        ("fold requires an initial value.", True,
         "Accumulator seed.", "Initial accumulator.", 3),
        ("groupBy returns a Map of lists.", True,
         "Key to group list.", "Map of groups.", 3),
        ("Sets allow duplicates.", False,
         "Sets enforce uniqueness.", "Unique elements.", 2),
        ("zip stops at the shorter collection.", True,
         "Pairs need both sides.", "Shorter wins.", 3),
        ("find returns null when nothing matches.", True,
         "Nullable result.", "Null if none.", 3),
        ("any returns true if at least one matches.", True,
         "Existence test.", "At least one.", 2),
        ("Collection ops mutate the receiver by default.", False,
         "They return new collections.", "Non-mutating ops.", 2),
    ])

    # ---------------- L9 Generics & reified types ----------------
    li, l = 8, L[8]
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "generic-class",
          "class Box<T>(val value: T)\nval box = Box(%d)\n"
          "println(box.value * 2)" % a,
          str(a * 2), nd(a * 2),
          "Box<Int> is inferred; value is Int.", "Inferred type argument.",
          diff(li, i))
        O(l, "generic-class",
          'class Box<T>(val value: T)\nval box = Box("%s")\n'
          "println(box.value.length)" % n,
          str(len(n)), [n, str(len(n) + 1), "compile error"],
          "Box<String> value has String methods like length.",
          "Typed value access.", diff(li, i))
        O(l, "generic-fn",
          "fun <T> firstOf(list: List<T>): T = list[0]\n"
          "println(firstOf(listOf(%d, %d)))" % (a, a + 1),
          str(a), [str(a + 1), "compile error", "null"],
          "Generic functions declare <T> before the name.", "Type param first.",
          diff(li, i))
        O(l, "generic-fn",
          "fun <T : Comparable<T>> maxOf2(a: T, b: T): T =\n"
          "    if (a > b) a else b\nprintln(maxOf2(%d, %d))" % (a, a + 5),
          str(a + 5), [str(a), "compile error", str(a + 10)],
          "Upper bound Comparable<T> enables > comparison.", "Bound enables ops.",
          diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "variance-out",
          "class Producer<out T>(val value: T)\n"
          "val p: Producer<Number> = Producer<Int>(%d)\n"
          "println(p.value)" % a,
          str(a), nd(a),
          "out T is covariant: Producer<Int> is a Producer<Number>.",
          "out = producer, covariant.", diff(li, i))
        O(l, "variance-out",
          "val ints: List<Int> = listOf(%d, %d)\n"
          "val nums: List<Number> = ints\nprintln(nums.sumOf { it.toInt() })"
          % (a, b),
          str(a + b), nd(a + b),
          "List<out E> is covariant, so List<Int> fits List<Number>.",
          "Covariant List.", diff(li, i))
        O(l, "reified-is",
          "inline fun <reified T> isType(x: Any): Boolean = x is T\n"
          "println(isType<String>(\"%s\"))" % NAMES[i],
          "true", ["false", "compile error", "null"],
          "reified type parameters are available at runtime in inline fns.",
          "Reified = runtime type.", diff(li, i))
        O(l, "reified-is",
          "inline fun <reified T> isType(x: Any): Boolean = x is T\n"
          "println(isType<Int>(\"%d\"))" % a,
          "false", ["true", "compile error", "null"],
          "A String is not an Int, even though it looks numeric.",
          "Runtime type check.", diff(li, i))
    for i, n in enumerate(NAMES):
        M(l, "generic-design",
          "%s's repository returns items of a caller-chosen type. Design?" % n,
          "interface Repository<T> { fun find(id: Int): T? }",
          ["Repository returning Any with casts",
           "One repository class per type copy-pasted",
           "Repository<String> for everything"],
          "Generics give type-safe reuse.", "Generic interface.", diff(li, i))
    bank.facts(l, "generic-facts", [
        ("Type erasure means…",
         "Generic type arguments are not available at runtime (JVM)",
         ["Types are checked at runtime", "Generics are macros",
          "No type checking"],
         "List<Int> and List<String> share runtime class; reified helps.",
         "Erased at runtime.", 3),
        ("out T (covariance) means the type is…",
         "Only produced (returned), never consumed as parameter",
         ["Only consumed", "Mutable", "Nullable"],
         "Producer<out T>: subtyping follows T.", "out = produce.", 3),
        ("in T (contravariance) means the type is…",
         "Only consumed (parameter), never produced",
         ["Only produced", "Invariant", "Copyable"],
         "Consumer<in T>: subtyping reverses.", "in = consume.", 3),
        ("MutableList<T> is invariant because…",
         "It both produces and consumes T, so variance would be unsafe",
         ["It is mutable only", "Lists are special", "T is erased"],
         "Mutable collections must be invariant.", "Invariant mutable.", 3),
        ("Star projection List<*> means…",
         "List of some unknown type; reading gives Any?",
         ["List of Any exactly", "Empty list", "Mutable list"],
         "Unknown type argument, safe reading.", "Unknown type.", 3),
        ("reified requires the function to be…",
         "inline, so the type is substituted at call sites",
         ["suspend", "open", "tailrec"],
         "Inlining makes the type argument concrete.", "Inline + reified.", 3),
        ("Upper bound <T : Number> restricts T to…",
         "Number or its subtypes",
         ["Exactly Number", "Any type", "Nullable types"],
         "Bounds constrain type arguments.", "Subtype bound.", 3),
        ("where clause in generics is for…",
         "Multiple/complex bounds written after the signature",
         ["Filtering", "Loops", "Null checks"],
         "fun <T> f(x: T) where T : A, T : B.", "Complex bounds.", 3),
        ("Generic type inference uses…",
         "Argument types and expected return type",
         ["Runtime values", "Variable names", "Nothing; always explicit"],
         "Box(5) infers Box<Int>.", "Inferred from args.", 3),
        ("Unchecked cast warning appears when…",
         "Casting to a generic type erased at runtime, e.g. as List<Int>",
         ["Casting Int to Long", "Using is checks", "Smart casts"],
         "Erasure makes the cast unverifiable.", "Erased cast.", 3),
    ])
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        B(l, "fix-variance",
          "This fails: type mismatch. Which change fixes it?",
          "val ints: MutableList<Int> = mutableListOf(%d)\n"
          "val nums: MutableList<Number> = ints" % a,
          "Use List<Number> (covariant) or keep MutableList<Int>",
          ["Cast with as", "Make ints a var", "Add out to MutableList"],
          "MutableList is invariant; read-only List is covariant.",
          "Invariant mutable list.", diff(li, i))
    bank.truths(l, "generic-truths", [
        ("List<Int> is a subtype of List<Number>.", True,
         "List is covariant (out E).", "Covariant List.", 3),
        ("MutableList<Int> is a subtype of MutableList<Number>.", False,
         "MutableList is invariant.", "Invariant MutableList.", 3),
        ("reified types work in non-inline functions.", False,
         "Inline is required.", "Inline required.", 3),
        ("Generic bounds restrict type arguments.", True,
         "Upper bounds constrain T.", "Bounds constrain.", 3),
        ("Type erasure removes generic info at runtime.", True,
         "JVM limitation.", "Erased generics.", 3),
        ("out T can appear as a function parameter type in the class.",
         False, "out types cannot be consumed (in position).",
         "out cannot consume.", 3),
        ("Star projection allows safe reading as Any?.", True,
         "Unknown type reads as Any?.", "Safe reading.", 3),
        ("Generic functions infer T from arguments.", True,
         "Usually no explicit type argument.", "Inferred T.", 3),
        ("Comparable<T> bound enables > operator.", True,
         "compareTo powers comparisons.", "Bound enables compare.", 3),
        ("Box<Int> and Box<String> are different types at compile time.",
         True, "Static type checking distinguishes them.", "Distinct statically.", 3),
    ])

    # ---------------- L10 Null safety mastery ----------------
    li, l = 9, L[9]
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "safe-call-elvis",
          'val input: String? = null\nval len = input?.length ?: %d\n'
          "println(len)" % a,
          str(a), ["null", "0", "NullPointerException"],
          "Safe call gives null; Elvis ?: supplies the default %d." % a,
          "Elvis default.", diff(li, i))
        O(l, "safe-call-elvis",
          'val input: String? = "%s"\nprintln(input?.uppercase())' % n,
          n.upper(), ["null", n, "compile error"],
          "Safe call executes when non-null.", "Non-null safe call.",
          diff(li, i))
        O(l, "let-null-check",
          'val input: String? = %s\n'
          "input?.let { println(it.uppercase()) }\nprintln(\"done\")"
          % ('"%s"' % n if i % 2 else "null"),
          "%s\ndone" % n.upper() if i % 2 else "done",
          ["done" if i % 2 else "%s\ndone" % n.upper(),
           n.upper(), "null\ndone"],
          "?.let runs the block only when input is non-null.",
          "Let guards null.", diff(li, i))
        O(l, "let-null-check",
          "val v: Int? = %s\nprintln(v?.plus(%d) ?: -1)"
          % (str(a) if i % 3 else "null", a),
          str(a * 2) if i % 3 else "-1",
          ["-1" if i % 3 else str(a * 2), "null", str(a)],
          "Safe-call chain with Elvis fallback.", "Chain or fallback.",
          diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "elvis-return",
          "fun lenOrZero(s: String?): Int {\n"
          "    val text = s ?: return 0\n    return text.length\n}\n"
          "println(lenOrZero(%s))" % ("null" if i % 2 else '"%s"' % WORDS[i]),
          "0" if i % 2 else str(len(WORDS[i])),
          [str(len(WORDS[i])) if i % 2 else "0", "null", "compile error"],
          "Elvis with return exits early on null.", "Elvis early return.",
          diff(li, i))
        O(l, "safe-cast",
          "val x: Any = %d\nval s = x as? String\nprintln(s)" % a,
          "null", [str(a), "ClassCastException", "compile error"],
          "Safe cast as? returns null instead of throwing.", "Safe cast null.",
          diff(li, i))
        O(l, "not-null-assert",
          'val s: String? = "%s"\nprintln(s!!.length)' % NAMES[i],
          str(len(NAMES[i])), ["null", "NullPointerException", NAMES[i]],
          "!! asserts non-null; here it succeeds.", "Assert non-null.",
          diff(li, i))
        M(l, "null-design",
          "A config value may be absent; default %d applies. Idiom?" % a,
          "val v = config?.value ?: %d" % a,
          ["val v = config!!.value", "val v = config.value",
           "try/catch NullPointerException"],
          "Safe call plus Elvis is the null-safe default pattern.",
          "Safe call + Elvis.", diff(li, i))
    bank.facts(l, "null-facts", [
        ("String vs String? difference?",
         "String? can hold null; String cannot",
         ["Identical", "String? is mutable", "String is nullable"],
         "Nullability is part of the type.", "Nullable type.", 3),
        ("Safe call ?. does what on null?",
         "Returns null without calling",
         ["Throws", "Returns default", "Skips the statement"],
         "The whole chain short-circuits to null.", "Null short-circuit.", 3),
        ("Elvis operator ?: provides…",
         "A fallback when the left side is null",
         ["A ternary", "Type cast", "Loop"],
         "a ?: b means a if non-null else b.", "Fallback value.", 3),
        ("!! operator…",
         "Asserts non-null, throwing NPE if null",
         ["Double negation", "Safe call", "Elvis"],
         "Use sparingly; prefer safe handling.", "Assert or crash.", 3),
        ("Smart cast after null check works when…",
         "Variable is val and checked with != null",
         ["Always for var", "Never", "Only for Any"],
         "if (x != null) x.length smart-casts val x.", "Val smart cast.", 3),
        ("Platform types (String! from Java) mean…",
         "Nullability unknown; Kotlin trusts you, NPE possible",
         ["Definitely non-null", "Definitely null", "Kotlin-only type"],
         "Java interop types have flexible nullability.", "Unknown nullability.", 3),
        ("requireNotNull(x) { msg } …",
         "Returns x as non-null or throws IllegalArgumentException",
         ["Returns null", "Logs only", "Casts unsafely"],
         "Explicit precondition check.", "Require non-null.", 3),
        ("List<String?> vs List<String>? difference?",
         "Nullable elements vs nullable list itself",
         ["Identical", "Both nullable elements", "Syntax error"],
         "Position of ? matters.", "? placement matters.", 3),
        ("filterNotNull() on List<T?> returns…",
         "List<T> with nulls removed",
         ["List<T?> unchanged", "Set<T>", "Boolean"],
         "Type narrows after filtering nulls.", "Nulls filtered, type narrows.", 3),
        ("Kotlin's null safety eliminates…",
         "Most NullPointerExceptions at compile time",
         ["All runtime errors", "Need for testing", "Exceptions entirely"],
         "NPEs become compile errors in pure Kotlin code.", "Compile-time null safety.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-null-deref",
          "This fails to compile: nullable receiver. Fix it safely:",
          'val name: String? = "%s"\nprintln(name.length)' % n,
          "Use safe call with fallback: println(name?.length ?: 0)",
          ["Use name!!.length everywhere", "Make name Any",
           "Add a semicolon"],
          "Nullable types need ?. or a null check before member access.",
          "Safe call for nullable.", diff(li, i))
    bank.truths(l, "null-truths", [
        ("String? can hold null; String cannot.", True,
         "Nullability in the type.", "Nullable type.", 3),
        ("?. returns null when receiver is null.", True,
         "Safe call short-circuits.", "Null propagation.", 3),
        ("?: is the Elvis operator for null fallback.", True,
         "Left if non-null else right.", "Elvis fallback.", 3),
        ("!! is always safe.", False,
         "It throws NPE on null.", "Assert can crash.", 3),
        ("Smart casts apply to var after null check reliably.", False,
         "Var may change; smart cast limited.", "Val smart casts.", 3),
        ("as? returns null on failed cast.", True,
         "Safe cast.", "Null on failure.", 3),
        ("filterNotNull narrows element type.", True,
         "List<T?> becomes List<T>.", "Type narrows.", 3),
        ("Platform types come from Java interop.", True,
         "Unknown nullability.", "Java platform types.", 3),
        ("let with ?. runs only for non-null.", True,
         "input?.let { } guard.", "Guarded let.", 3),
        ("Kotlin has no null values at all.", False,
         "Nullable types hold null explicitly.", "Explicit nulls.", 3),
    ])

    # ---------------- L11 Data & sealed classes ----------------
    li, l = 10, L[10]
    for i, (n, a) in enumerate(zip(NAMES, [28, 34, 22, 41, 30, 26, 38, 24, 33, 29, 45, 31])):
        O(l, "data-class-eq",
          'data class User(val name: String, val age: Int)\n'
          'val a = User("%s", %d)\nval b = User("%s", %d)\n'
          "println(a == b)" % (n, a, n, a),
          "true", ["false", "compile error", "null"],
          "Data classes generate equals from constructor properties.",
          "Structural equality.", diff(li, i))
        O(l, "data-class-eq",
          'data class User(val name: String, val age: Int)\n'
          'println(User("%s", %d))' % (n, a),
          "User(name=%s, age=%d)" % (n, a),
          ["User(%s, %d)" % (n, a), n, "compile error"],
          "Generated toString shows property names and values.",
          "Generated toString.", diff(li, i))
        O(l, "data-copy",
          'data class User(val name: String, val age: Int)\n'
          'val a = User("%s", %d)\nval b = a.copy(age = %d)\n'
          'println("${b.name} ${b.age}")' % (n, a, a + 1),
          "%s %d" % (n, a + 1),
          ["%s %d" % (n, a), "%s %d" % (NAMES[(i + 1) % 12], a + 1),
           "compile error"],
          "copy creates a modified clone, original unchanged.",
          "Copy with changes.", diff(li, i))
        O(l, "data-copy",
          'data class Point(val x: Int, val y: Int)\n'
          "val (x, y) = Point(%d, %d)\nprintln(\"$y $x\")" % (a, a + 2),
          "%d %d" % (a + 2, a),
          ["%d %d" % (a, a + 2), str(a), "compile error"],
          "componentN functions enable destructuring.", "Destructure data.",
          diff(li, i))
    states = ["Loading", "Success", "Error"]
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        st = states[i % 3]
        ctor = {"Loading": "UiState.Loading",
                "Success": 'UiState.Success("data%d")' % a,
                "Error": 'UiState.Error("fail%d")' % a}[st]
        label = {"Loading": "loading", "Success": "data%d" % a,
                 "Error": "fail%d" % a}[st]
        O(l, "sealed-when",
          "sealed interface UiState {\n"
          "    data object Loading : UiState\n"
          "    data class Success(val data: String) : UiState\n"
          "    data class Error(val msg: String) : UiState\n}\n"
          "fun render(s: UiState): String = when (s) {\n"
          "    UiState.Loading -> \"loading\"\n"
          "    is UiState.Success -> s.data\n"
          "    is UiState.Error -> s.msg\n}\n"
          "println(render(%s))" % ctor,
          label, [x for x in ["loading", "data%d" % a, "fail%d" % a]
                  if x != label],
          "Sealed when is exhaustive without else; smart casts apply.",
          "Exhaustive sealed when.", diff(li, i))
        O(l, "enum-class",
          "enum class Dir { NORTH, SOUTH, EAST, WEST }\n"
          "println(Dir.%s.ordinal)" % ["NORTH", "SOUTH", "EAST", "WEST"][i % 4],
          str(i % 4), nd(i % 4),
          "Enum ordinal is the declaration position, 0-based.",
          "Ordinal position.", diff(li, i))
        M(l, "sealed-design",
          "UI state %d can be loading, success(data), or error(msg). Model?" % a,
          "Sealed class/interface with data subclasses per state",
          ["Enum with nullable fields", "Three booleans",
           "String constants"],
          "Sealed hierarchies model restricted states type-safely.",
          "Sealed state model.", diff(li, i))
    bank.facts(l, "data-sealed-facts", [
        ("Data classes automatically generate…",
         "equals, hashCode, toString, copy, componentN",
         ["Constructors only", "Serialization", "Parcelable"],
         "Based on primary constructor properties.", "Generated members.", 3),
        ("Data class requirements include…",
         "At least one primary constructor parameter (val/var)",
         ["No parameters", "Open class", "Abstract members"],
         "data class needs constructor properties.", "Constructor props.", 3),
        ("Sealed classes restrict subclasses to…",
         "The same module/package (known set)",
         ["Anywhere", "Same file only always", "Subclasses forbidden"],
         "Compiler knows all subclasses for exhaustive when.",
         "Known subclass set.", 3),
        ("when over sealed type needs else?",
         "No, if all subclasses are covered",
         ["Always", "Only with data classes", "Only in expressions"],
         "Exhaustiveness is provable for sealed types.", "No else needed.", 3),
        ("object declaration creates…",
         "A singleton instance",
         ["A class", "An interface", "A copy"],
         "object Foo { } is a single instance.", "Singleton object.", 3),
        ("data object is for…",
         "Singleton states with nice toString/equals in sealed hierarchies",
         ["Mutable singletons", "Database objects", "Anonymous classes"],
         "Kotlin 1.9+ data object for sealed states.", "Singleton state.", 3),
        ("companion object holds…",
         "Members tied to the class, like static in Java",
         ["Instance fields", "Constructors only", "Tests"],
         "Factory methods and constants live there.", "Class-level members.", 3),
        ("Enum vs sealed class?",
         "Enum: fixed instances; sealed: subclasses can carry different data",
         ["Identical", "Sealed cannot have data", "Enum is open"],
         "Choose sealed when states carry varying payloads.",
         "Payload decides.", 3),
        ("copy() on data class is…",
         "Shallow: nested objects are shared",
         ["Deep copy always", "Serialization", "Clone via reflection"],
         "Properties are copied by reference.", "Shallow copy.", 3),
        ("Destructuring uses…",
         "component1(), component2(), ... in declaration order",
         ["Field names", "Reflection", "Getters"],
         "val (a, b) = point calls component functions.", "Component functions.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-sealed-when",
          "Adding a new state broke this when (non-exhaustive). Fix it:",
          "sealed interface UiState\n"
          "data object Loading : UiState\n"
          "data class Success(val data: String) : UiState\n"
          "data class Error(val msg: String) : UiState\n"
          "fun render(s: UiState): String = when (s) {\n"
          "    UiState.Loading -> \"loading %s\"\n"
          "    is UiState.Success -> s.data\n}" % n,
          "Add the missing Error branch",
          ["Add else -> \"\" and hide future states",
           "Make UiState open", "Remove when"],
          "Sealed when must cover every subclass; handling Error "
          "explicitly keeps exhaustiveness meaningful.",
          "Cover every state.", diff(li, i))
    bank.truths(l, "data-sealed-truths", [
        ("Data class equals compares constructor properties.", True,
         "Generated structural equality.", "Property equality.", 3),
        ("copy() creates a modified clone.", True,
         "Original unchanged.", "Copy with changes.", 3),
        ("Sealed subclasses are known at compile time.", True,
         "Restricted hierarchy.", "Known subclasses.", 3),
        ("when over sealed type can omit else if exhaustive.", True,
         "Compiler verifies coverage.", "Exhaustive when.", 3),
        ("object declarations are singletons.", True,
         "One instance.", "Singleton.", 3),
        ("Data classes can be open for inheritance freely.", False,
         "Data classes cannot be open/abstract/sealed.",
         "Final data classes.", 3),
        ("Enum entries can have properties and methods.", True,
         "Enums are classes with instances.", "Rich enums.", 3),
        ("componentN enables destructuring.", True,
         "Generated for data classes.", "Destructuring support.", 3),
        ("Sealed interface subclasses can be data objects.", True,
         "Singleton states.", "Data object states.", 3),
        ("hashCode is generated consistently with equals.", True,
         "Same properties feed both.", "Consistent hash.", 3),
    ])

    # ---------------- L12 Extensions & scope functions ----------------
    li, l = 11, L[11]
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "extension-fn",
          'fun String.shout(): String = uppercase() + "!"\n'
          'println("%s".shout())' % n,
          n.upper() + "!", [n + "!", n.upper(), "compile error"],
          "Extension functions add methods without inheriting.",
          "Extension adds behavior.", diff(li, i))
        O(l, "extension-fn",
          "fun Int.isEven(): Boolean = this %% 2 == 0\n"
          "println(%d.isEven())" % a,
          str(a % 2 == 0).lower(),
          [str(a % 2 == 1).lower(), "compile error", str(a)],
          "Extensions work on any type, even Int.", "Extend Int.", diff(li, i))
        O(l, "scope-let-run",
          'val name = "%s"\nval len = name.let { it.length }\n'
          "println(len)" % n,
          str(len(n)), [n, str(len(n) + 1), "Unit"],
          "let takes it as parameter and returns the lambda result.",
          "let returns result.", diff(li, i))
        O(l, "scope-let-run",
          "val result = \"%s\".run { length * 2 }\nprintln(result)" % n,
          str(len(n) * 2), nd(len(n) * 2),
          "run uses this as receiver and returns the lambda result.",
          "run returns result.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "scope-apply-also",
          "val sb = StringBuilder().apply {\n"
          "    append(\"go\")\n    append(%d)\n}\nprintln(sb.toString())" % a,
          "go%d" % a, ["go", str(a), "Unit"],
          "apply configures the receiver (this) and returns it.",
          "apply returns receiver.", diff(li, i))
        O(l, "scope-apply-also",
          "val v = mutableListOf(%d)\n"
          "val same = v.also { it.add(%d) }\nprintln(same)" % (a, b),
          "[%d, %d]" % (a, b),
          ["[%d]" % a, "Unit", "[%d, %d]" % (b, a)],
          "also takes it, runs side effects, returns the receiver.",
          "also returns receiver.", diff(li, i))
        O(l, "scope-with",
          "val text = with(StringBuilder()) {\n"
          "    append(\"a%d\")\n    append(\"b\")\n    toString()\n}\n"
          "println(text)" % a,
          "a%db" % a, ["a%d" % a, "b", "Unit"],
          "with(receiver) { } returns the lambda result, this is receiver.",
          "with returns result.", diff(li, i))
        M(l, "scope-design",
          "Configuring an object with %d property assignments inline. Use?" % a,
          "apply { ... } returning the configured object",
          ["let returning Unit", "also with this", "run returning receiver always"],
          "apply is the configuration scope function.", "apply configures.",
          diff(li, i))
    bank.facts(l, "extension-scope-facts", [
        ("Extension functions are resolved…",
         "Statically, based on the declared receiver type",
         ["Dynamically like overrides", "At runtime via reflection",
          "Only for open classes"],
         "No virtual dispatch for extensions.", "Static resolution.", 3),
        ("Can extensions access private members?",
         "No, only public API of the receiver",
         ["Yes", "Only in same file", "With internal"],
         "Extensions are outside the class.", "Public API only.", 3),
        ("let: receiver as it, returns…",
         "Lambda result",
         ["Receiver", "Unit always", "Boolean"],
         "let transforms values.", "let returns result.", 3),
        ("apply: receiver as this, returns…",
         "The receiver itself",
         ["Lambda result", "Unit", "Copy"],
         "apply configures and returns object.", "apply returns receiver.", 3),
        ("also: receiver as it, returns…",
         "The receiver itself (for side effects/logging)",
         ["Lambda result", "Unit", "Boolean"],
         "also for additional actions.", "also returns receiver.", 3),
        ("run: receiver as this, returns…",
         "Lambda result",
         ["Receiver", "Unit", "Copy"],
         "run computes with receiver context.", "run returns result.", 3),
        ("with(obj) { } differs from run by…",
         "Taking receiver as argument, not extension",
         ["Returning receiver", "Using it", "Being a keyword"],
         "with is a regular function.", "with takes argument.", 3),
        ("Extension properties can…",
         "Have getters (no backing field)",
         ["Store state", "Be lateinit", "Override members"],
         "No backing field for extensions.", "Computed only.", 3),
        ("Nullable receiver extension fun String?.isNullOrEmpty()…",
         "Can be called on null safely",
         ["Crashes on null", "Is illegal", "Needs !!"],
         "Receiver nullability enables safe extensions.", "Nullable receiver.", 3),
        ("Member function vs extension with same signature?",
         "Member always wins",
         ["Extension wins", "Compile error", "Runtime choice"],
         "Members take precedence over extensions.", "Member wins.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-extension-private",
          "This extension fails to compile. Why, and fix?",
          "class Account(private val balance: Int)\n"
          "fun Account.show(): String = \"Balance $balance\" // %s" % n,
          "Extensions cannot access private members; add a public "
          "property/method to Account",
          ["Make show a member via extension", "Add internal to balance only",
           "Rename show"],
          "Extensions see only the public API.", "Private stays private.",
          diff(li, i))
    bank.truths(l, "extension-scope-truths", [
        ("Extensions don't modify the original class.", True,
         "Static helper functions in disguise.", "No class change.", 3),
        ("apply returns the receiver.", True,
         "Configuration pattern.", "apply returns object.", 3),
        ("let returns the lambda result.", True,
         "Transformation pattern.", "let returns result.", 3),
        ("also uses this as receiver reference.", False,
         "also uses it; apply/run/with use this.", "also uses it.", 3),
        ("Extension functions are dynamically dispatched.", False,
         "Static resolution by declared type.", "Static dispatch.", 3),
        ("Scope functions are inline.", True,
         "No lambda allocation overhead.", "Inline scope fns.", 3),
        ("with returns the lambda result.", True,
         "Like run with argument receiver.", "with returns result.", 3),
        ("Extensions can be defined for nullable types.", True,
         "String?.ext() callable on null.", "Nullable extensions.", 3),
        ("Member functions beat extensions on conflict.", True,
         "Member precedence.", "Member wins.", 3),
        ("apply is ideal for object configuration.", True,
         "Set properties, get object back.", "Configure with apply.", 3),
    ])

    # ---------------- L13 Coroutines & structured concurrency ----------------
    li, l = 12, L[12]
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        O(l, "runblocking-order",
          "fun main() = runBlocking {\n"
          "    launch { println(\"A%d\") }\n"
          "    println(\"B\")\n}" % a,
          "B\nA%d" % a,
          ["A%d\nB" % a, "A%d" % a, "B"],
          "launch schedules a coroutine; in runBlocking's single thread "
          "the current code continues first, then the launched block runs "
          "before runBlocking returns.",
          "Launch defers; parent waits.", diff(li, i))
        O(l, "async-await",
          "fun main() = runBlocking {\n"
          "    val deferred = async { %d * 2 }\n"
          "    println(deferred.await())\n}" % a,
          str(a * 2), nd(a * 2),
          "async returns Deferred<T>; await suspends until the value "
          "is ready.", "Await the deferred.", diff(li, i))
        O(l, "sequential-suspend",
          "suspend fun fetch(n: Int): Int {\n    delay(10)\n"
          "    return n + 1\n}\n"
          "fun main() = runBlocking {\n"
          "    val x = fetch(%d)\n    val y = fetch(x)\n"
          "    println(y)\n}" % a,
          str(a + 2), nd(a + 2),
          "Sequential suspend calls run one after another in order.",
          "Sequential awaits.", diff(li, i))
        O(l, "flow-collect",
          "fun main() = runBlocking {\n"
          "    flow {\n        emit(%d)\n        emit(%d)\n    }"
          ".collect { print(it) }\n}" % (a, a + 1),
          "%d%d" % (a, a + 1),
          ["%d%d" % (a + 1, a), str(a), "compile error"],
          "Cold Flow emits values when collected, in order.",
          "Collect emits in order.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "coroutine-scope-join",
          "fun main() = runBlocking {\n"
          "    val job = launch {\n        delay(50)\n"
          "        println(\"done %d\")\n    }\n"
          "    job.join()\n    println(\"after\")\n}" % a,
          "done %d\nafter" % a,
          ["after\ndone %d" % a, "after", "done %d" % a],
          "join suspends until the launched coroutine completes.",
          "Join waits.", diff(li, i))
        M(l, "dispatcher-design",
          "Blocking file/network IO for %d requests should run on…?" % a,
          "Dispatchers.IO (or withContext(Dispatchers.IO))",
          ["Dispatchers.Main", "Dispatchers.Unconfined always",
           "GlobalScope default"],
          "IO dispatcher is sized for blocking work.", "IO for blocking.",
          diff(li, i))
        M(l, "launch-vs-async",
          "You need a computed value from concurrent work. Use…?",
          "async { } and await() the Deferred",
          ["launch { } and read a global", "Thread.sleep",
           "runBlocking inside"],
          "async returns a value; launch returns a Job.", "async for values.",
          diff(li, i))
    bank.facts(l, "coroutine-facts", [
        ("suspend functions can…",
         "Pause without blocking the thread, resuming later",
         ["Only run on Main", "Block threads efficiently",
          "Be called from anywhere"],
         "Suspension frees the thread for other work.", "Pause, don't block.", 3),
        ("Structured concurrency means…",
         "Child coroutines are tied to a scope; parent waits/cancels them",
         ["GlobalScope everywhere", "Threads are pooled",
          "No cancellation"],
         "Scopes form a hierarchy with lifecycle guarantees.",
         "Scope hierarchy.", 3),
        ("launch returns…",
         "A Job (no result value)",
         ["Deferred<T>", "Thread", "Unit always"],
         "Fire-and-forget with a Job handle.", "Job handle.", 3),
        ("async returns…",
         "Deferred<T>, awaited for the value",
         ["Job only", "T directly", "Flow<T>"],
         "Deferred is a Job with a result.", "Deferred value.", 3),
        ("delay() vs Thread.sleep()?",
         "delay suspends the coroutine; sleep blocks the thread",
         ["Identical", "delay blocks", "sleep suspends"],
         "Never sleep in coroutines.", "Delay suspends.", 3),
        ("Cancellation is…",
         "Cooperative: code must check isActive or call suspending fns",
         ["Forced thread kill", "Automatic everywhere",
          "Impossible"],
         "CPU loops need ensureActive()/yield() checks.", "Cooperative cancel.", 3),
        ("Dispatchers.Main is for…",
         "UI thread work (Android/desktop UI)",
         ["Blocking IO", "CPU computation", "Tests only"],
         "Main confines to the UI thread.", "UI dispatcher.", 3),
        ("Dispatchers.Default is for…",
         "CPU-intensive computation",
         ["Blocking IO", "UI updates", "Network calls"],
         "Sized to CPU cores.", "CPU dispatcher.", 3),
        ("Flow is…",
         "A cold asynchronous stream; collection triggers emission",
         ["A hot channel always", "A list", "A thread"],
         "Cold: nothing happens until collect.", "Cold stream.", 3),
        ("StateFlow is…",
         "A hot flow holding a current value, conflating updates",
         ["Cold flow", "Channel", "Suspend function"],
         "StateFlow always has a value for collectors.", "Hot state holder.", 3),
    ])
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        B(l, "fix-suspend-call",
          "This fails: suspend function called outside a coroutine. Fix it:",
          "suspend fun fetch(): Int = %d\n"
          "fun main() {\n    println(fetch())\n}" % a,
          "Wrap in runBlocking { println(fetch()) } or call from a "
          "suspend context",
          ["Add delay(0)", "Make fetch inline", "Remove suspend and keep delay inside"],
          "Suspend functions need a coroutine context.", "Need coroutine scope.",
          diff(li, i))
    bank.truths(l, "coroutine-truths", [
        ("launch returns a Job; async returns Deferred.", True,
         "Value vs no value.", "Job vs Deferred.", 3),
        ("delay blocks the thread.", False,
         "delay suspends the coroutine.", "Suspend, not block.", 3),
        ("Structured concurrency ties children to a scope.", True,
         "Parent waits and cancels children.", "Scope hierarchy.", 3),
        ("GlobalScope is recommended for app code.", False,
         "It breaks structured concurrency; use proper scopes.",
         "Avoid GlobalScope.", 3),
        ("Cancellation is cooperative.", True,
         "Code must respond to cancellation.", "Cooperative cancel.", 3),
        ("Flow is cold by default.", True,
         "Emission starts on collect.", "Cold flow.", 3),
        ("withContext switches dispatcher and returns a value.", True,
         "Suspending context switch.", "Switch and return.", 3),
        ("runBlocking blocks the current thread.", True,
         "Bridge between blocking and suspending code.", "Blocking bridge.", 3),
        ("SupervisorJob isolates child failures.", True,
         "One child failing doesn't cancel siblings.", "Isolated failures.", 3),
        ("Coroutine exceptions in launch propagate to parent scope.", True,
         "Uncaught exceptions cancel the scope (unless supervisor).",
         "Exceptions propagate.", 3),
    ])

    # ---------------- L14 Testing Kotlin & coroutines ----------------
    li, l = 13, L[13]
    for i, (a, b) in enumerate(PAIRS):
        M(l, "test-design",
          "Verifying add(%d, %d) == %d. Idiomatic test?" % (a, b, a + b),
          "@Test fun adds() { assertEquals(%d, add(%d, %d)) }" % (a + b, a, b),
          ["fun main() { println(add) }",
           "@Test fun adds() { add(%d, %d) }" % (a, b),
           "assert in production code"],
          "assertEquals(expected, actual) reports both on failure.",
          "assertEquals checks.", diff(li, i))
        O(l, "assert-logic",
          "val expected = %d\nval actual = add(%d, %d)\n"
          "println(if (expected == actual) \"pass\" else \"fail\")"
          % (a + b, a, b),
          "pass", ["fail", "AssertionError", "Unit"],
          "assertEquals(expected, actual) checks exactly this equality "
          "and reports both values on failure.",
          "Expected equals actual.", diff(li, i))
        M(l, "runtest-design",
          "Testing a suspend function with delay(%d) without real waiting?" % (a * 100),
          "runTest { } — virtual time skips delays",
          ["runBlocking with real delay", "Thread.sleep in test",
           "Ignore the test"],
          "runTest uses a test scheduler with virtual time.", "Virtual time.",
          diff(li, i))
    bank.facts(l, "testing-facts", [
        ("runTest does what with delay()?",
         "Skips it via virtual time on the test scheduler",
         ["Waits in real time", "Throws", "Cancels"],
         "Delays are fast-forwarded deterministically.", "Virtual time skips.", 3),
        ("Fake vs mock?",
         "Fake is a working lightweight implementation; mock verifies interactions",
         ["Identical", "Mock is always better", "Fake needs a library"],
         "Fakes often give sturdier tests than mocks.", "Fake vs mock.", 3),
        ("assertEquals argument order in kotlin.test/JUnit?",
         "assertEquals(expected, actual)",
         ["assertEquals(actual, expected)", "Order doesn't matter for messages",
          "Only one argument"],
         "Order affects failure messages.", "Expected first.", 3),
        ("StandardTestDispatcher vs UnconfinedTestDispatcher?",
         "Standard queues coroutines for manual advance; Unconfined runs eagerly",
         ["Identical", "Unconfined is slower", "Standard is for production"],
         "Choose based on timing control needed.", "Queued vs eager.", 3),
        ("advanceTimeBy in runTest…",
         "Moves virtual clock forward, running scheduled coroutines",
         ["Sleeps the thread", "Cancels jobs", "Restarts test"],
         "Deterministic time control.", "Advance virtual time.", 3),
        ("Testing Flow emissions can use…",
         "toList() in runTest, or Turbine's test { }",
         ["println only", "Thread.sleep", "runBlocking always"],
         "Collect emissions and assert the sequence.", "Collect and assert.", 3),
        ("AAA test structure means…",
         "Arrange, Act, Assert",
         ["Always Assert Anything", "Arrange Assert Act",
          "Act Arrange Assert"],
         "Readable test phases.", "Arrange Act Assert.", 3),
        ("A flaky test usually indicates…",
         "Nondeterminism: time, order, shared state, or real IO",
         ["Too many assertions", "Slow CI only", "Bad naming"],
         "Fix determinism at the source.", "Nondeterminism source.", 3),
        ("Dependency injection helps testing by…",
         "Allowing fakes to replace real dependencies via constructors",
         ["Removing interfaces", "Speeding compile", "Hiding code"],
         "Constructor injection enables substitution.", "Inject fakes.", 3),
        ("Parameterized tests help when…",
         "Many input/output cases share the same assertion logic",
         ["One case only", "Testing UI", "Avoiding assertions"],
         "Cases as data, like table-driven tests.", "Cases as data.", 3),
    ])
    for i, (a, b) in enumerate(PAIRS):
        B(l, "fix-test-assert",
          "This test passes even when add is wrong. Fix it:",
          "@Test\nfun adds() {\n    val result = add(%d, %d)\n"
          "    println(result)\n}" % (a, b),
          "Assert: assertEquals(%d, result)" % (a + b),
          ["Print with assertTrue(true)", "Add @Ignore",
           "Rename the test"],
          "Printing doesn't fail tests; assertions do.", "Assert, don't print.",
          diff(li, i))
        M(l, "test-scenario",
          "A coroutine test hangs waiting for a never-ending Flow. Fix?",
          "Take a finite prefix (take(n).toList()) or cancel collection",
          ["Longer timeout", "Thread.sleep", "Remove assertions"],
          "Infinite streams need bounded collection in tests.",
          "Bound the collection.", diff(li, i))
    bank.truths(l, "testing-truths", [
        ("runTest skips delays with virtual time.", True,
         "Test scheduler fast-forwards.", "Virtual time.", 3),
        ("Fakes implement real behavior simply.", True,
         "Working lightweight doubles.", "Fake behavior.", 3),
        ("assertEquals(expected, actual) is the order.", True,
         "Expected first for messages.", "Expected first.", 3),
        ("Tests should depend on real network.", False,
         "Use fakes for determinism and speed.", "Fake dependencies.", 3),
        ("UnconfinedTestDispatcher runs coroutines eagerly.", True,
         "Immediate execution in tests.", "Eager dispatcher.", 3),
        ("Turbine helps test Flow emissions.", True,
         "awaitItem assertions.", "Flow testing lib.", 3),
        ("A test with no assertions can pass vacuously.", True,
         "Always assert outcomes.", "Assert outcomes.", 3),
        ("Constructor injection aids testability.", True,
         "Substitute fakes easily.", "Inject dependencies.", 3),
        ("advanceUntilIdle runs all scheduled coroutines.", True,
         "Drains the test scheduler.", "Drain scheduler.", 3),
        ("Mocking everything is always best.", False,
         "Over-mocking makes brittle tests.", "Balance doubles.", 3),
    ])
    for i, a in enumerate([60, 65, 70, 75, 80, 85, 90, 55, 50, 95, 72, 88]):
        M(l, "coverage-scenario",
          "Coverage is %d%% but an error path is untested. Best step?" % a,
          "Add a test forcing that error and asserting handling",
          ["Chase 100%% with trivial tests", "Delete the path",
           "Lower the gate"],
          "Risk-based testing beats percentage chasing.", "Test risky path.",
          diff(li, i))

    # ---------------- L15 Clean Architecture & DI ----------------
    li, l = 14, L[14]
    for i, n in enumerate(NAMES):
        O(l, "usecase-invoke",
          "interface UserRepository {\n"
          "    suspend fun findById(id: Int): String?\n}\n"
          "class FakeRepo : UserRepository {\n"
          "    override suspend fun findById(id: Int): String? = \"%s\"\n}\n"
          "class GetUser(private val repo: UserRepository) {\n"
          "    suspend operator fun invoke(id: Int): String? =\n"
          "        repo.findById(id)\n}\n"
          "fun main() = runBlocking {\n"
          "    println(GetUser(FakeRepo())(%d))\n}" % (n, i + 1),
          n, ["null", "compile error", "FakeRepo"],
          "Use case delegates to the repository interface; fake supplies data.",
          "Delegate to interface.", diff(li, i))
        M(l, "layer-design",
          "%s's domain layer should depend on…?" % n,
          "Nothing framework-specific; pure Kotlin models and interfaces",
          ["Android SDK classes", "Database entities directly",
           "UI composables"],
          "Domain is the stable core; dependencies point inward.",
          "Domain independent.", diff(li, i))
        M(l, "di-design",
          "Providing %s's repository to a use case: best pattern?" % n,
          "Constructor injection of the interface",
          ["Global singleton object access", "Service locator lookups everywhere",
           "new inside the use case"],
          "Constructor injection makes dependencies explicit and testable.",
          "Inject via constructor.", diff(li, i))
    bank.facts(l, "architecture-facts", [
        ("Clean Architecture dependency rule?",
         "Dependencies point inward; inner layers know nothing of outer",
         ["UI depends on database directly", "Everything depends on framework",
          "Circular dependencies allowed"],
         "Domain at the center, frameworks at the edge.", "Inward dependencies.", 3),
        ("Repository pattern abstracts…",
         "Data sources behind a domain-facing interface",
         ["UI rendering", "Threading", "Serialization only"],
         "Use cases depend on the abstraction, not storage details.",
         "Abstract data source.", 3),
        ("DTO vs domain model?",
         "DTO mirrors wire/storage format; domain model expresses business rules",
         ["Identical always", "DTO is for UI", "Domain model is JSON"],
         "Mapping at boundaries keeps domain clean.", "Map at boundaries.", 3),
        ("Use case (interactor) encapsulates…",
         "One application action with its business logic",
         ["A screen", "A database table", "All features"],
         "Single-responsibility application operations.", "One action each.", 3),
        ("Constructor injection benefits…",
         "Explicit dependencies, easy fakes in tests, immutability",
         ["Less code always", "Runtime flexibility only", "No interfaces needed"],
         "Dependencies visible in the signature.", "Explicit dependencies.", 3),
        ("DI frameworks (Hilt/Koin) provide…",
         "Automated wiring of the object graph",
         ["Business logic", "Database", "UI"],
         "They construct and inject dependencies per configuration.",
         "Automated wiring.", 3),
        ("Single source of truth means…",
         "One authoritative owner of each piece of state/data",
         ["Global variables", "Copying data everywhere",
          "Caching everything"],
         "Avoids inconsistent duplicated state.", "One owner of truth.", 3),
        ("Unidirectional data flow (UDF)?",
         "State flows down, events flow up",
         ["Two-way binding everywhere", "Shared mutable state",
          "Event bus globals"],
         "Predictable state management for UI.", "State down, events up.", 3),
        ("Mapping between layers belongs in…",
         "The outer layer / mapper functions at boundaries",
         ["Domain models importing DTOs", "UI only", "Nowhere; share models"],
         "Keep domain free of outer formats.", "Boundary mapping.", 3),
        ("Over-abstracting every class risks…",
         "Indirection without benefit; abstract at real boundaries",
         ["Faster code", "Better tests always", "Smaller APK"],
         "Pragmatic architecture over dogma.", "Abstract with purpose.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-layer-violation",
          "This domain use case is hard to test and coupled. Fix it:",
          "class GetUser {\n"
          "    suspend fun execute(id: Int): String? =\n"
          "        RetrofitClient.api.getUser(id).name // %s\n}" % n,
          "Depend on a UserRepository interface injected via constructor",
          ["Make RetrofitClient a singleton", "Add try/catch",
           "Move it to the UI layer unchanged"],
          "Domain should depend on abstractions, not network clients.",
          "Depend on abstraction.", diff(li, i))
    bank.truths(l, "architecture-truths", [
        ("Domain layer should be framework-independent.", True,
         "Pure business logic core.", "Independent domain.", 3),
        ("Repositories hide data source details.", True,
         "Interface over storage/network.", "Hide data sources.", 3),
        ("Constructor injection aids testing.", True,
         "Fakes substitute easily.", "Inject for tests.", 3),
        ("DTOs and domain models must be the same class.", False,
         "Separate and map at boundaries.", "Separate models.", 3),
        ("Use cases encapsulate single actions.", True,
         "One responsibility each.", "Single action.", 3),
        ("Global singletons are ideal dependency management.", False,
         "Hidden dependencies hurt testability.", "Explicit dependencies.", 3),
        ("UDF: state down, events up.", True,
         "Predictable UI state flow.", "State down events up.", 3),
        ("DI frameworks replace architecture design.", False,
         "They only wire objects; design still matters.", "Wiring, not design.", 3),
        ("Interfaces at boundaries enable fakes.", True,
         "Substitute implementations.", "Fake boundaries.", 3),
        ("Every class needs an interface.", False,
         "Abstract where variation/testing needs it.", "Pragmatic abstraction.", 3),
    ])
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        M(l, "module-design",
          "Feature module %d must not depend on another feature's internals. "
          "Share via…?" % a,
          "A shared core/domain module with public interfaces",
          ["Direct imports of internals", "Copy-paste code",
           "Global mutable state"],
          "Shared abstractions in core keep features decoupled.",
          "Shared core interfaces.", diff(li, i))

    # ---------------- L16 Production best practices ----------------
    li, l = 15, L[15]
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        O(l, "use-closeable",
          "val text = StringBuilder().apply { append(\"data%d\") }\n"
          "    .toString().reader().use { it.readText() }\n"
          "println(text)" % a,
          "data%d" % a, ["", "compile error", "Unit"],
          "use {} closes the Closeable after the block, even on exception.",
          "use closes resource.", diff(li, i))
        O(l, "runcatching",
          "val result = runCatching { \"%d\".toInt() }\n"
          "println(result.getOrNull())" % a,
          str(a), ["null", "NumberFormatException", "Result"],
          "runCatching wraps success in Result; getOrNull extracts it.",
          "Result success value.", diff(li, i))
        O(l, "runcatching",
          "val result = runCatching { \"x%d\".toInt() }\n"
          "println(result.getOrElse { -1 })" % a,
          "-1", ["null", str(a), "NumberFormatException"],
          "Failure path: getOrElse supplies the fallback.", "Fallback on failure.",
          diff(li, i))
        M(l, "cancellation-design",
          "Catching Exception in a coroutine (%d cases) must…?" % a,
          "Rethrow CancellationException to preserve structured cancellation",
          ["Swallow all exceptions", "Log and continue always",
           "Convert to null"],
          "Swallowing CancellationException breaks cancellation.",
          "Rethrow cancellation.", diff(li, i))
    bank.facts(l, "production-facts", [
        ("use {} on a Closeable guarantees…",
         "close() is called even if the block throws",
         ["Faster IO", "Thread safety", "Caching"],
         "Kotlin's try-with-resources equivalent.", "Guaranteed close.", 3),
        ("Catching CancellationException and swallowing it…",
         "Breaks structured concurrency; always rethrow",
         ["Is recommended", "Speeds cancellation", "Has no effect"],
         "Cancellation must propagate.", "Rethrow cancellation.", 3),
        ("Result<T> from runCatching is for…",
         "Wrapping computations that may throw into a value",
         ["Async streams", "Null safety", "Serialization"],
         "Success/failure as a value; mind CancellationException.",
         "Failure as value.", 3),
        ("Immutability in production code helps by…",
         "Reducing shared-state bugs and easing reasoning/threading",
         ["Speeding compile", "Removing tests", "Shrinking APK"],
         "val and read-only collections by default.", "Immutable by default.", 3),
        ("Secrets in code/logs are…",
         "Never hardcode or log credentials/tokens",
         ["Fine if obfuscated", "OK in debug builds shipped",
          "Required for debugging"],
         "Use secure storage and redacted logging.", "No secrets in logs.", 3),
        ("repeatOnLifecycle (Android) ensures…",
         "Flow collection only while UI is in the given lifecycle state",
         ["Faster collection", "Background collection always",
          "No cancellation"],
         "Lifecycle-aware collection prevents waste/leaks.", "Lifecycle-aware collect.", 3),
        ("Sequences vs collections for large chains?",
         "Sequences avoid intermediate allocations via lazy evaluation",
         ["Collections always faster", "Sequences are parallel",
          "Identical"],
         "Lazy pipelines for big data chains.", "Lazy for large chains.", 3),
        ("Defensive copying of mutable inputs…",
         "Prevents callers mutating your internal state",
         ["Is never needed", "Slows everything always",
          "Only for primitives"],
         "Copy or expose read-only views at boundaries.", "Protect internals.", 3),
        ("Logging levels in production should…",
         "Avoid sensitive data and excessive verbose logs",
         ["Log everything at debug", "Include tokens for tracing",
          "Disable all logging"],
         "Balanced, safe observability.", "Safe logging.", 3),
        ("Fail-fast with require/check…",
         "Validates preconditions/invariants with clear messages",
         ["Hides bugs", "Replaces tests", "Catches exceptions"],
         "require for arguments, check for state.", "Validate early.", 3),
    ])
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]):
        B(l, "fix-cancellation-swallow",
          "This breaks coroutine cancellation. Fix it:",
          "suspend fun load(): String {\n    try {\n"
          "        return fetchData(%d)\n"
          "    } catch (e: Exception) {\n"
          "        return \"fallback\"\n    }\n}" % a,
          "Rethrow CancellationException before handling other exceptions",
          ["Catch Throwable instead", "Remove try/catch and crash",
           "Add delay in catch"],
          "CancellationException must propagate for structured "
          "concurrency to work.", "Rethrow cancellation.", diff(li, i))
        M(l, "resource-design",
          "Reading a %d KB config file safely in production?" % a,
          "File(...).bufferedReader().use { it.readText() }",
          ["Open reader and never close", "Read in GlobalScope",
           "Catch and ignore all errors silently"],
          "use {} guarantees closing.", "use closes.", diff(li, i))
    bank.truths(l, "production-truths", [
        ("use {} closes resources even on exception.", True,
         "Finally-style guarantee.", "Guaranteed close.", 3),
        ("Swallowing CancellationException is safe.", False,
         "It breaks cancellation.", "Rethrow cancellation.", 3),
        ("runCatching returns Result<T>.", True,
         "Success/failure value.", "Result value.", 3),
        ("Immutability reduces concurrency bugs.", True,
         "Shared immutable state is safe.", "Immutable is safe.", 3),
        ("Hardcoding API keys in source is acceptable.", False,
         "Secrets belong in secure storage.", "No hardcoded secrets.", 3),
        ("require validates arguments.", True,
         "Throws IllegalArgumentException.", "Argument checks.", 3),
        ("Sequences are lazy.", True,
         "Evaluated on demand.", "Lazy sequences.", 3),
        ("Logging tokens helps production debugging safely.", False,
         "Never log secrets.", "Redact secrets.", 3),
        ("Defensive copies protect internal state.", True,
         "Boundary protection.", "Copy at boundaries.", 3),
        ("GlobalScope is fine for production coroutines.", False,
         "Use structured scopes with lifecycle.", "Structured scopes.", 3),
    ])
    for i, a in enumerate([4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]):
        O(l, "sequence-lazy",
          "val seq = (1..%d).asSequence().map { it * 2 }\n"
          "println(seq.first())" % a,
          "2", [str(a * 2), "1", "compile error"],
          "Lazy sequence: first() computes only the first element.",
          "Lazy first element.", diff(li, i))

    # Late-lesson topic depth: hand-written API-focused families.
    li, l = 13, L[13]
    for i, (code, correct, distractors, expl) in enumerate([
        ("@Test\nfun loads() = runTest {\n"
         "    val job = launch {\n        delay(1000)\n"
         "        println(\"loaded\")\n    }\n"
         "    advanceTimeBy(1000)\n    job.join()\n"
         "    println(\"done\")\n}",
         "loaded\ndone", ["done\nloaded", "done", "loaded"],
         "runTest virtual time: advancing 1000ms runs the delayed "
         "coroutine without real waiting."),
        ("@Test\nfun order() = runTest {\n"
         "    launch { println(\"child\") }\n"
         "    println(\"parent\")\n}",
         "parent\nchild", ["child\nparent", "parent", "child"],
         "StandardTestDispatcher queues launched coroutines until "
         "the scheduler advances (runTest drains at the end)."),
        ("fun main() = runBlocking {\n"
         "    val flow = flowOf(1, 2, 3)\n"
         "    println(flow.first())\n}",
         "1", ["[1, 2, 3]", "3", "compile error"],
         "Flow.first() collects only the first emission and cancels."),
        ("@Test\nfun states() = runTest {\n"
         "    val state = MutableStateFlow(\"idle\")\n"
         "    state.value = \"loading\"\n"
         "    assertEquals(\"loading\", state.value)\n"
         "    println(\"state ok\")\n}",
         "state ok", ["idle", "AssertionError", "compile error"],
         "StateFlow always exposes its current value synchronously."),
    ]):
        O(l, "runtest-api", code, correct, distractors, expl,
          "Trace virtual time.", diff(li, i))
    bank.facts(l, "testing-facts2", [
        ("Turbine's flow.test { } provides…",
         "awaitItem()/awaitComplete() assertions on emissions",
         ["Mocking", "Coverage", "Screenshot tests"],
         "Structured Flow testing without manual collection jobs.",
         "awaitItem assertions.", 3),
        ("Dispatchers.setMain(testDispatcher) in tests…",
         "Replaces Main dispatcher; resetMain() restores it after",
         ["Changes production code", "Disables coroutines",
          "Runs UI"],
         "kotlinx-coroutines-test Main replacement pattern.",
         "Replace Main in tests.", 3),
        ("StandardTestDispatcher queues coroutines until…",
         "The test scheduler advances (advanceTimeBy/runCurrent)",
         ["Real time passes", "Thread wakes", "GC runs"],
         "Deterministic control over coroutine execution order.",
         "Queued until advanced.", 3),
        ("UnconfinedTestDispatcher runs coroutines…",
         "Eagerly, immediately on launch until first suspension",
         ["Never", "On a background thread", "After test ends"],
         "Useful when ordering control is not needed.", "Eager execution.", 3),
        ("Screenshot/snapshot UI tests catch…",
         "Visual regressions by comparing rendered images",
         ["Logic bugs", "Network errors", "Memory leaks"],
         "Complement unit tests for UI surfaces.", "Visual regression.", 3),
        ("Testing a ViewModel typically asserts…",
         "StateFlow state transitions after events/intents",
         ["Private fields", "Composable internals", "Thread names"],
         "UDF: send event, assert new state.", "State transitions.", 3),
        ("runCurrent() in runTest…",
         "Runs coroutines scheduled at the current virtual time",
         ["Advances 1 second", "Cancels all", "Restarts scheduler"],
         "Fine-grained scheduler control.", "Run due tasks.", 3),
        ("Fake repositories in tests should…",
         "Behave like the real one for tested paths, deterministically",
         ["Return random data", "Hit the network", "Sleep"],
         "Deterministic fakes beat brittle mocks.", "Deterministic fakes.", 3),
    ])
    li, l = 14, L[14]
    for i, (code, correct, distractors, expl) in enumerate([
        ("sealed interface Result<out T> {\n"
         "    data class Success<T>(val data: T) : Result<T>\n"
         "    data class Error(val msg: String) : Result<Nothing>\n}\n"
         "fun render(r: Result<String>): String = when (r) {\n"
         "    is Result.Success -> r.data\n"
         "    is Result.Error -> \"error: ${r.msg}\"\n}\n"
         "println(render(Result.Error(\"offline\")))",
         "error: offline", ["offline", "compile error", "Error"],
         "Sealed Result mapping is exhaustive in the presentation layer."),
        ("interface Clock { fun now(): Long }\n"
         "class FixedClock : Clock {\n"
         "    override fun now(): Long = 42L\n}\n"
         "class Stamp(private val clock: Clock) {\n"
         "    fun label(): String = \"t=${clock.now()}\"\n}\n"
         "println(Stamp(FixedClock()).label())",
         "t=42", ["t=0", "compile error", "42"],
         "Injecting a Clock interface makes time-dependent code testable."),
        ("data class UserDto(val id: Int, val name: String)\n"
         "data class User(val id: Int, val displayName: String)\n"
         "fun UserDto.toDomain(): User = User(id, name.uppercase())\n"
         "println(UserDto(1, \"mina\").toDomain().displayName)",
         "MINA", ["mina", "compile error", "User"],
         "DTO-to-domain mapping happens at the data boundary."),
    ]):
        O(l, "architecture-api", code, correct, distractors, expl,
          "Trace the layers.", diff(li, i))
    bank.facts(l, "architecture-facts2", [
        ("API/impl module split (feature:api, feature:impl) ensures…",
         "Other features depend only on public API, not implementation",
         ["Faster compile always", "No DI needed", "Shared internals"],
         "Compile-time enforcement of module boundaries.",
         "API boundary modules.", 3),
        ("Hilt/Koin scopes control…",
         "Object lifetime: singleton vs per-screen/activity instances",
         ["Threading", "Serialization", "Navigation"],
         "Scope matches dependency lifetime to its owner.", "Lifetime scopes.", 3),
        ("A mapper between DTO and domain belongs in…",
         "Data layer, keeping domain free of wire formats",
         ["Domain model importing DTO", "UI composable", "Nowhere"],
         "Boundary translation protects the domain.", "Data-layer mapping.", 3),
        ("Feature modules should communicate via…",
         "Shared core interfaces/events, not each other's internals",
         ["Direct internal imports", "Global mutable state",
          "Copy-pasted models"],
         "Decoupled features scale independently.", "Core interfaces.", 3),
        ("Single source of truth for user session means…",
         "One repository/state holder owns it; others observe",
         ["Each screen caches its own copy", "Globals everywhere",
          "Database plus memory unsynced"],
         "Avoid divergent copies of the same state.", "One owner.", 3),
        ("Use case returning Result/sealed state helps UI by…",
         "Making success/error/loading explicit and exhaustive",
         ["Hiding errors", "Removing state", "Speeding network"],
         "Exhaustive when over outcomes.", "Explicit outcomes.", 3),
        ("Constructor injection vs field injection?",
         "Constructor: explicit, immutable, testable; field hides deps",
         ["Field is always better", "Identical", "Constructor needs framework"],
         "Prefer constructor injection.", "Explicit constructors.", 3),
        ("Over-modularizing early risks…",
         "Build complexity and indirection without team/scale benefit",
         ["Better architecture always", "Faster builds", "No downside"],
         "Modularize at real boundaries as the app grows.",
         "Pragmatic modules.", 3),
    ])
    li, l = 15, L[15]
    for i, (code, correct, distractors, expl) in enumerate([
        ("val state = MutableStateFlow(0)\n"
         "state.update { it + 1 }\nstate.update { it + 1 }\n"
         "println(state.value)",
         "2", ["0", "1", "compile error"],
         "StateFlow.update atomically transforms the current value."),
        ("fun main() = runBlocking {\n"
         "    val shared = MutableSharedFlow<Int>(replay = 1)\n"
         "    shared.emit(7)\n"
         "    println(shared.first())\n}",
         "7", ["compile error", "null", "0"],
         "SharedFlow with replay=1 delivers the last value to new collectors."),
        ("val config = mapOf(\"retries\" to \"3\")\n"
         "val retries = config[\"retries\"]?.toIntOrNull() ?: 0\n"
         "println(retries)",
         "3", ["0", "null", "NumberFormatException"],
         "Safe parsing with fallback avoids production crashes on bad config."),
        ("sealed interface LoadState {\n"
         "    data object Loading : LoadState\n"
         "    data class Failed(val retryable: Boolean) : LoadState\n}\n"
         "fun message(s: LoadState): String = when (s) {\n"
         "    LoadState.Loading -> \"loading\"\n"
         "    is LoadState.Failed ->\n"
         "        if (s.retryable) \"retry\" else \"fatal\"\n}\n"
         "println(message(LoadState.Failed(true)))",
         "retry", ["fatal", "loading", "compile error"],
         "Retryable vs fatal errors drive different production UX."),
    ]):
        O(l, "production-api", code, correct, distractors, expl,
          "Trace production behavior.", diff(li, i))
    bank.facts(l, "production-facts2", [
        ("Feature flags in production enable…",
         "Gradual rollout and instant rollback without redeploy",
         ["Faster code", "No testing", "Secret storage"],
         "Decouple deployment from release.", "Gradual rollout.", 3),
        ("Idempotent operations are safe to…",
         "Retry without duplicating side effects",
         ["Run in parallel always", "Skip validation", "Cache forever"],
         "Design retries around idempotency keys where needed.",
         "Safe retries.", 3),
        ("Graceful degradation means…",
         "Core features keep working when a dependency fails",
         ["Crashing with a nice message", "Hiding all errors",
          "Retrying forever"],
         "Fallbacks and cached data over hard failure.", "Degrade, don't die.", 3),
        ("Structured logging helps by…",
         "Machine-parseable fields for search/alerting, no secrets",
         ["More verbose text", "Logging tokens", "Replacing metrics"],
         "Key-value context without sensitive data.", "Parseable logs.", 3),
        ("Exponential backoff with jitter prevents…",
         "Retry storms thundering-herding a recovering service",
         ["All failures", "Cancellation", "Caching"],
         "Spread retries over time.", "Backoff plus jitter.", 3),
        ("repeatOnLifecycle(STARTED) collection…",
         "Pauses Flow collection when UI is stopped, resumes on start",
         ["Collects forever", "Cancels the flow permanently",
          "Runs on IO"],
         "Lifecycle-aware collection saves resources.", "Lifecycle-aware.", 3),
        ("Defensive timeouts on network calls prevent…",
         "Hung coroutines/threads waiting forever on dead services",
         ["All errors", "Retries", "Caching"],
         "withTimeout bounds waiting.", "Bound the wait.", 3),
        ("Crash reporting should include…",
         "Stack trace, app version, breadcrumbs — never secrets/PII",
         ["User passwords for repro", "Full request bodies always",
          "Nothing"],
         "Diagnosable but privacy-safe telemetry.", "Safe telemetry.", 3),
    ])

    # Scenario MC families (2 per lesson) for type balance.
    MC = [
      [("{name} prints a list for debugging. Output form?",
        "[1, 2, 3] bracketed with commas", ["1 2 3", "(1, 2, 3)", "{1, 2, 3}"],
        "List toString format.", "Bracketed commas."),
       ("Printing without a newline?",
        "print(value)", ["println(value)", "println()", "System.out.println"],
        "print omits newline.", "No ln, no newline."),
       ("Entry point declaration?",
        "fun main() { }", ["class Main", "static main", "fun start()"],
        "Top-level main.", "fun main()."),
       ("Character literal syntax?",
        "'A' single quotes", ["\"A\" is Char", "`A`", "A without quotes"],
        "Single quotes are Char.", "Char single quotes.")],
      [("{name}'s constant that never changes?",
        "val (or const val at top level)", ["var", "lateinit var", "Any"],
        "Read-only by default.", "val read-only."),
       ("Reassignable counter?",
        "var count = 0", ["val count = 0", "const val count", "final count"],
        "var allows reassignment.", "var changes."),
       ("Type inferred from 5.0?",
        "Double", ["Float", "Int", "Long"],
        "Default floating type.", "Double default."),
       ("Late-initialized non-null property?",
        "lateinit var", ["val by lazy only", "nullable var always", "const val"],
        "lateinit promises init before use.", "lateinit var.")],
      [("Greeting with name and count idiomatically?",
        "\"Hi $name, $count messages\"", ["\"Hi \" + name only way", "printf style", "StringBuilder required"],
        "Templates are idiomatic.", "Templates over +."),
       ("Expression inside a template?",
        "${expr} with braces", ["$expr always", "#expr", "%expr"],
        "Braces delimit expressions.", "Braced expression."),
       ("Multi-line literal without escapes?",
        "Triple-quoted raw string", ["Single quotes", "Backticks", "r\"...\""],
        "Raw strings use triple quotes.", "Triple quotes."),
       ("String equality check?",
        "== compares contents", ["=== compares contents", "equals only", "compareTo == 1"],
        "== is structural.", "Content equality.")],
      [("Choosing between two labels as a value?",
        "val x = if (c) a else b", ["Ternary c ? a : b", "when only", "if without else value"],
        "if expression returns value.", "if is ternary."),
       ("Many branches on one value?",
        "when (value) { ... }", ["Nested ifs", "goto", "Ternary chain"],
        "when for multi-branch.", "when branches."),
       ("Type check with smart cast?",
        "if (x is String) x.length", ["if (x == String)", "cast always", "typeof"],
        "is + smart cast.", "is checks type."),
       ("Range membership in when?",
        "in 1..9 -> ...", ["1..9 == x", "contains only", "between"],
        "in tests membership.", "in range.")],
      [("Counting 1 through {n} inclusive?",
        "for (i in 1..{n})", ["for (i in 1 until {n})", "for i in range", "while only"],
        ".. inclusive.", "Inclusive range."),
       ("Descending loop?",
        "for (i in {n} downTo 1)", ["for (i in {n}..1)", "reversed only", "step -1"],
        "downTo descends.", "downTo loop."),
       ("Index and value together?",
        "withIndex() destructuring", ["indices only", "zip with range only", "Manual counter required"],
        "withIndex pairs both.", "withIndex pairs."),
       ("Repeat a block {n} times?",
        "repeat({n}) {{ ... }}", ["for ever", "while true", "loop keyword"],
        "repeat runs n times.", "repeat function.")],
      [("Optional parameter with fallback?",
        "Default parameter value", ["Overload per case", "Nullable always", "Global var"],
        "Defaults fill omitted args.", "Default values."),
       ("Clarifying argument meaning at call site?",
        "Named arguments", ["Comments only", "Positional always", "Tuples"],
        "Names document calls.", "Named arguments."),
       ("Variable number of arguments?",
        "vararg parameter", ["Array always required", "List only", "Overloads"],
        "vararg collects args.", "vararg collects."),
       ("Lambda as last argument syntax?",
        "Trailing lambda outside parentheses", ["Lambda first", "No lambdas", "Macro"],
        "Trailing lambda idiom.", "Trailing lambda.")],
      [("Read-only list exposure?",
        "List<T> interface", ["MutableList<T>", "Array<T>", "var list"],
        "Hide mutation behind List.", "Read-only List."),
       ("Safe element access?",
        "getOrNull(index)", ["list[index] always", "first() always", "index -1"],
        "getOrNull returns null.", "Safe access."),
       ("Growable list?",
        "mutableListOf with add", ["listOf with add", "arrayOf grow", "setOf"],
        "MutableList grows.", "Mutable grows."),
       ("Membership test?",
        "item in list", ["list.contains only way", "item == list", "indexOf > 0 only"],
        "in checks membership.", "in membership.")],
      [("Transform each element?",
        "map { ... }", ["filter { ... }", "fold only", "forEach returns list"],
        "map transforms.", "map transforms."),
       ("Keep matching elements?",
        "filter { ... }", ["map { ... }", "distinct", "sorted"],
        "filter selects.", "filter keeps."),
       ("Unique elements?",
        "distinct() or Set", ["sorted()", "reversed()", "zip()"],
        "distinct dedupes.", "distinct uniques."),
       ("Lazy pipeline for large data?",
        "asSequence() chains", ["Lists always", "Parallel streams", "Arrays"],
        "Sequences are lazy.", "Lazy sequence.")],
      [("Type-safe container for any element type?",
        "class Box<T>(val value: T)", ["Box with Any + casts", "Box<String> only", "Array<Any>"],
        "Generics give type safety.", "Generic class."),
       ("Producer-only type parameter?",
        "out T covariance", ["in T", "Invariant", "reified"],
        "out produces.", "out covariant."),
       ("Runtime type check with generics?",
        "inline + reified T", ["is T normally", "Reflection always", "Unchecked cast"],
        "Reified enables is checks.", "Reified runtime type."),
       ("Restricting T to comparable types?",
        "<T : Comparable<T>>", ["<T> no bound", "<T : Any?> only", "where false"],
        "Upper bound restricts.", "Comparable bound.")],
      [("Nullable value with default?",
        "value ?: default", ["value!!", "value as T", "try/catch"],
        "Elvis supplies default.", "Elvis fallback."),
       ("Call method only if non-null?",
        "value?.method()", ["value.method()", "value!!.method() always", "if true"],
        "Safe call guards null.", "Safe call."),
       ("Run block only when non-null?",
        "value?.let {{ ... }}", ["value.let always", "!! .let", "runBlocking"],
        "?.let guards block.", "Guarded let."),
       ("Safe cast that may fail?",
        "x as? String", ["x as String", "x!!", "x is String cast"],
        "as? returns null on failure.", "Safe cast.")],
      [("Value object with equality and copy?",
        "data class", ["Regular class only", "object", "Enum"],
        "Data class generates members.", "Data class."),
       ("Restricted state hierarchy?",
        "Sealed class/interface", ["Open class", "Enum with nulls", "Booleans"],
        "Sealed restricts subclasses.", "Sealed hierarchy."),
       ("Singleton instance?",
        "object declaration", ["class with private constructor only", "companion only", "Enum always"],
        "object is singleton.", "Object singleton."),
       ("Exhaustive when without else?",
        "Sealed type with all branches", ["Open class", "Any type", "Enum with else required"],
        "Sealed enables exhaustiveness.", "Exhaustive sealed.")],
      [("Adding behavior to String without inheritance?",
        "Extension function fun String.ext()", ["Subclass String", "Monkey patch", "Macro"],
        "Extensions add behavior.", "Extension function."),
       ("Configure object inline and return it?",
        "apply {{ ... }}", ["let {{ }} returns result", "also uses this", "with returns receiver"],
        "apply configures.", "apply returns receiver."),
       ("Transform value with it parameter?",
        "let {{ ... }}", ["apply", "also returns result", "run uses it"],
        "let transforms.", "let returns result."),
       ("Side-effect logging keeping receiver?",
        "also {{ log(it) }}", ["let returns receiver", "apply uses it", "run returns receiver"],
        "also for side effects.", "also side effects.")],
      [("Concurrent value computation?",
        "async + await", ["launch + global", "Thread", "runBlocking nested"],
        "async returns Deferred.", "async value."),
       ("Blocking IO dispatcher?",
        "Dispatchers.IO", ["Dispatchers.Main", "Unconfined", "GlobalScope"],
        "IO for blocking work.", "IO dispatcher."),
       ("Cold stream of values?",
        "Flow with collect", ["List", "Channel always hot", "Deferred"],
        "Flow is cold stream.", "Cold Flow."),
       ("State holder for UI?",
        "StateFlow", ["SharedFlow no value", "LiveData only", "Global var"],
        "StateFlow holds value.", "State holder.")],
      [("Testing suspend code without real delays?",
        "runTest virtual time", ["runBlocking real delay", "Sleep", "Ignore"],
        "Virtual time in tests.", "runTest time."),
       ("Lightweight working test double?",
        "Fake implementation", ["Mock everything", "Real network", "Reflection"],
        "Fakes behave simply.", "Fake double."),
       ("Asserting equality with diagnostics?",
        "assertEquals(expected, actual)", ["assertTrue(a == b) only", "println", "check()"],
        "assertEquals reports values.", "assertEquals."),
       ("Deterministic coroutine timing in tests?",
        "Test dispatcher + advanceTimeBy", ["Real delays", "Retries", "Longer timeouts"],
        "Control virtual time.", "Advance time.")],
      [("Domain layer dependencies?",
        "Pure Kotlin, no framework", ["Android SDK", "Retrofit", "Room entities"],
        "Domain independent.", "Pure domain."),
       ("Data source abstraction?",
        "Repository interface", ["Direct DB calls in UI", "Global client", "Static methods"],
        "Repository abstracts data.", "Repository interface."),
       ("Dependency provision for testability?",
        "Constructor injection", ["Service locator", "Singletons", "new inside"],
        "Inject via constructor.", "Constructor injection."),
       ("Single action business logic?",
        "Use case class", ["ViewModel everything", "Repository", "DTO"],
        "Use case per action.", "Use case action.")],
      [("Closing a file reader reliably?",
        "use {{ }} block", ["Manual close in try only", "Never close", "Finalizer"],
        "use guarantees close.", "use closes."),
       ("CancellationException handling?",
        "Rethrow it", ["Swallow it", "Log and continue", "Convert to null"],
        "Preserve cancellation.", "Rethrow cancellation."),
       ("Secrets management?",
        "Secure storage, never log", ["Hardcode obfuscated", "Log for debug", "Commit to repo"],
        "Protect secrets.", "No secret logs."),
       ("Validating arguments early?",
        "require(...) checks", ["Comments", "Try/catch all", "Assertions in prod only"],
        "Fail fast with require.", "require validates.")],
    ]
    for li2, stems in enumerate(MC):
        l2 = L[li2]
        for fam_i in range(2):
            for i in range(12):
                stem, correct, distractors, expl, hint = stems[(i + fam_i) % 4]
                text = stem.format(name=NAMES[(i * 5 + li2 + fam_i * 3) % 12],
                                   n=(i + 2) * (li2 + 3) + fam_i)
                M(l2, "scenario-mc-%d" % fam_i, text, correct, distractors,
                  expl, hint, diff(li2, i))

    _late_diversity(bank, L)

    # Drop exact duplicates arising from repeated parameter values.
    seen, uniq = set(), []
    for q in bank.pool:
        key = (q["lessonId"], q["questionText"], q["code"])
        if key not in seen:
            seen.add(key)
            uniq.append(q)
    bank.pool[:] = uniq


# ---------------------------------------------------------------------------
# Late-lesson diversity families (L14-L16): four variants per family with
# different code shapes / phrasings / explanations, not just renamed values.
# Code-heavy mix (4 output + 1 bug + 1 MC) because late code diversity was
# the weakest metric for this track.
# ---------------------------------------------------------------------------
def _late_diversity(bank, L):
    O, M, B = bank.output, bank.mc, bank.bug

    def out(li, fam, rows):
        for i, (text, code, correct, distr, expl, hint) in enumerate(rows):
            O(L[li], fam, code, correct, distr, expl, hint, diff(li, i),
              text=text)

    def bug(li, fam, rows):
        for i, (text, code, correct, distr, expl, hint) in enumerate(rows):
            B(L[li], fam, text, code, correct, distr, expl, hint,
              diff(li, i))

    def mc(li, fam, rows):
        for i, (text, correct, distr, expl, hint) in enumerate(rows):
            M(L[li], fam, text, correct, distr, expl, hint, diff(li, i))

    # ---- L14 testing Kotlin & coroutines ----
    out(13, "flow-test-output", [
        ("A cold flow is collected into a list inside runTest. What "
         "is printed?",
         "@Test fun collects() = runTest {\n"
         "    val values = flowOf(1, 2, 3).toList()\n"
         "    println(values)\n}",
         "[1, 2, 3]", ["1", "[3, 2, 1]", "Error"],
         "toList collects every emission; the list prints in "
         "emission order.",
         "Collect all emissions."),
        ("Flow operators transform emissions before collection. What "
         "is printed?",
         "fun main() = runBlocking {\n"
         "    val result = flowOf(1, 2, 3, 4)\n"
         "        .filter { it % 2 == 0 }\n"
         "        .map { it * 10 }\n        .toList()\n"
         "    println(result)\n}",
         "[20, 40]", ["[10, 20, 30, 40]", "[2, 4]", "Error"],
         "filter keeps evens, map scales them: 2 and 4 become 20 "
         "and 40.",
         "Filter, then map."),
        ("A StateFlow always exposes its latest value. What is "
         "printed?",
         "val state = MutableStateFlow(\"idle\")\n"
         "state.value = \"loading\"\nstate.value = \"done\"\n"
         "println(state.value)",
         "done", ["idle", "loading", "Error"],
         "StateFlow conflates to the newest value, which is what "
         "UI state holders rely on.",
         "Latest value wins."),
        ("A flow builder emits computed values. What is printed?",
         "fun main() = runBlocking {\n"
         "    val squares = flow {\n"
         "        for (n in 1..3) emit(n * n)\n    }\n"
         "    println(squares.toList())\n}",
         "[1, 4, 9]", ["[1, 2, 3]", "[9]", "Error"],
         "The builder emits 1, 4 and 9; nothing runs until a "
         "collector arrives (cold flow).",
         "emit inside flow builder."),
    ])
    out(13, "coroutine-order-output", [
        ("Two async children are awaited and summed. What is "
         "printed?",
         "fun main() = runBlocking {\n"
         "    val a = async { 20 }\n    val b = async { 22 }\n"
         "    println(a.await() + b.await())\n}",
         "42", ["20", "22", "Error"],
         "async returns Deferreds; await suspends until each result "
         "is ready, then they add up.",
         "await collects async results."),
        ("join waits for the child before continuing. In what order "
         "do lines print?",
         "fun main() = runBlocking {\n"
         "    val job = launch { println(\"child\") }\n"
         "    job.join()\n    println(\"parent\")\n}",
         "child\nparent", ["parent\nchild", "child", "parent"],
         "join suspends the parent until the launched child "
         "finishes, making the order deterministic.",
         "join waits for completion."),
        ("withContext returns the block's value. What is printed?",
         "fun main() = runBlocking {\n"
         "    val name = withContext(Dispatchers.Default) {\n"
         "        \"computed\"\n    }\n    println(name)\n}",
         "computed", ["Default", "Error", "null"],
         "withContext switches dispatcher for the block and returns "
         "its last expression to the caller.",
         "withContext returns a value."),
        ("A cancelled job reports its state. What is printed?",
         "fun main() = runBlocking {\n"
         "    val job = launch { delay(10_000) }\n"
         "    job.cancel()\n    job.join()\n"
         "    println(job.isCancelled)\n}",
         "true", ["false", "Error", "null"],
         "After cancel and join, the job is completed as cancelled; "
         "delay is a cancellable suspension point.",
         "cancel plus join settles state."),
    ])
    out(13, "fake-double-output", [
        ("A fake repository serves a canned user. What is printed?",
         "interface UserRepo { fun find(id: Int): String? }\n"
         "class FakeRepo : UserRepo {\n"
         "    override fun find(id: Int) = if (id == 7) \"Mina\" "
         "else null\n}\nprintln(FakeRepo().find(7))",
         "Mina", ["null", "7", "Error"],
         "The fake implements the same interface with in-memory "
         "behaviour, no database needed.",
         "Fake implements the interface."),
        ("A spy records how often it was called. What is printed?",
         "class SpyNotifier {\n    var calls = 0\n"
         "    fun notify() { calls++ }\n}\n"
         "val spy = SpyNotifier()\nspy.notify()\nspy.notify()\n"
         "println(spy.calls)",
         "2", ["0", "1", "Error"],
         "Spies record interactions so tests assert the service "
         "notified exactly twice.",
         "Spy counts calls."),
        ("A stub clock freezes time for the test. What is printed?",
         "interface Clock { fun now(): Long }\n"
         "class FixedClock(private val t: Long) : Clock {\n"
         "    override fun now() = t\n}\n"
         "println(FixedClock(1_000).now() + 60)",
         "1060", ["1000", "60", "Error"],
         "Injecting a fixed clock makes expiry logic deterministic "
         "instead of depending on wall time.",
         "Freeze time by injection."),
        ("An in-memory DAO round-trips a value. What is printed?",
         "class InMemoryDao {\n"
         "    private val data = mutableMapOf<Int, String>()\n"
         "    fun save(id: Int, name: String) { data[id] = name }\n"
         "    fun load(id: Int) = data[id]\n}\n"
         "val dao = InMemoryDao()\ndao.save(3, \"Sara\")\n"
         "println(dao.load(3))",
         "Sara", ["null", "3", "Error"],
         "The fake DAO exercises save/load logic without Android "
         "Room or disk I/O.",
         "In-memory round trip."),
    ])
    out(13, "assertion-output", [
        ("List equality is structural in assertions. What is "
         "printed?",
         "val expected = listOf(1, 2, 3)\n"
         "val actual = listOf(1, 2) + 3\n"
         "println(expected == actual)",
         "true", ["false", "Error", "null"],
         "Lists compare element by element, so assertEquals on "
         "lists checks contents and order.",
         "Structural list equality."),
        ("An expected exception type is verified. What is printed?",
         "val result = runCatching { require(false) { \"bad\" } }\n"
         "println(result.exceptionOrNull() is "
         "IllegalArgumentException)",
         "true", ["false", "bad", "Error"],
         "require throws IllegalArgumentException; assertFailsWith "
         "checks exactly this in tests.",
         "require throws IAE."),
        ("A containment assertion checks membership. What is "
         "printed?",
         "val roles = setOf(\"admin\", \"editor\")\n"
         "println(\"editor\" in roles)",
         "true", ["false", "editor", "Error"],
         "assertTrue(\"editor\" in roles) verifies membership "
         "without demanding the whole set match.",
         "in checks membership."),
        ("A nullable result is asserted null via Elvis. What is "
         "printed?",
         "val found: String? = null\n"
         "println(found ?: \"missing\")",
         "missing", ["null", "Error", "found"],
         "assertNull(found) would pass here; Elvis shows the "
         "fallback the UI would display.",
         "Elvis supplies the fallback."),
    ])
    bug(13, "fix-test-bugs2", [
        ("The coroutine test waits in real time. Best fix?",
         "@Test fun loads() = runBlocking {\n"
         "    delay(5_000) // five real seconds per run\n"
         "    assertEquals(\"done\", state.value)\n}",
         "Use runTest so delay is skipped in virtual time",
         ["Reduce the delay to 4 seconds",
          "Add Thread.sleep to be safe",
          "Run the test less often"],
         "runTest's virtual clock auto-advances delays, making "
         "coroutine tests fast and deterministic.",
         "runTest skips delays."),
        ("Expected and actual are swapped, garbling the failure "
         "message. Fix?",
         "@Test fun adds() {\n"
         "    assertEquals(add(2, 3), 5)\n}",
         "assertEquals(5, add(2, 3)) — expected first",
         ["Use assertTrue(add(2, 3) == 5) and lose the diff",
          "Rename add to expected",
          "Order never matters"],
         "kotlin.test/JUnit assertEquals takes expected first; "
         "correct order makes diffs readable.",
         "Expected first."),
        ("The test sleeps to wait for async work. Better approach?",
         "@Test fun saves() {\n    viewModel.save()\n"
         "    Thread.sleep(2_000)\n"
         "    assertEquals(\"saved\", viewModel.state.value)\n}",
         "Inject a test dispatcher and advance virtual time / await "
         "the state emission",
         ["Sleep 5 seconds to be safer",
          "Retry the assertion in a loop forever",
          "Remove the assertion"],
         "Sleeps are slow and flaky; test dispatchers make async "
         "completion deterministic.",
         "Virtual time, not sleep."),
        ("A data class is mocked to return canned fields. Problem?",
         "val user = mockk<User>()\n"
         "every { user.name } returns \"Mina\"\n"
         "assertEquals(\"Mina\", user.name)",
         "It tests the mock; just construct User(name = \"Mina\") "
         "directly",
         ["Nothing; data classes need mocks",
          "Add more every blocks",
          "Make User open"],
         "Value objects are cheap to construct; mocking them "
         "verifies nothing real.",
         "Construct values, mock behaviour."),
    ])
    mc(13, "testing-toolbox-choices", [
        ("Stubbing a suspend function with MockK uses…",
         "coEvery { repo.load() } returns user",
         ["every { repo.load() } returns user",
          "whenever(repo.load()).thenReturn(user) in a non-coroutine "
          "test",
          "Thread.sleep until it returns"],
         "coEvery/coVerify handle suspending calls inside a "
         "coroutine test scope.",
         "coEvery for suspend functions."),
        ("Asserting a sequence of Flow emissions is eased by…",
         "Turbine's flow.test { awaitItem() } assertions",
         ["Collecting into a global list with GlobalScope",
          "Printing emissions and eyeballing",
          "delay() between assertions"],
         "Turbine awaits items in order and fails on unexpected "
         "emissions or completion.",
         "Turbine awaits items."),
        ("The same test logic over many input rows is best "
         "expressed as…",
         "A parameterized test (@ParameterizedTest with a method/"
         "value source)",
         ["Copy-pasting the test twenty times",
          "One test with twenty unrelated assertions and no labels",
          "A loop that swallows failures"],
         "Parameterized tests report each row separately, so the "
         "failing input is named.",
         "Parameterize the rows."),
        ("Testing a ViewModel that uses viewModelScope requires…",
         "Dispatchers.setMain(testDispatcher) so Main is controlled "
         "in tests",
         ["A real Android device for every unit test",
          "Removing viewModelScope",
          "GlobalScope in production code"],
         "setMain swaps the Main dispatcher for a test one, making "
         "viewModelScope deterministic on the JVM.",
         "setMain for viewModelScope."),
    ])

    # ---- L15 clean architecture & DI ----
    out(14, "usecase-result-output", [
        ("A sealed result is handled exhaustively. What is printed?",
         "sealed interface Outcome {\n"
         "    data class Ok(val total: Int) : Outcome\n"
         "    data object Empty : Outcome\n}\n"
         "val outcome: Outcome = Outcome.Ok(120)\n"
         "println(when (outcome) {\n"
         "    is Outcome.Ok -> outcome.total\n"
         "    Outcome.Empty -> 0\n})",
         "120", ["0", "Ok", "Error"],
         "Sealed types make when exhaustive: every outcome is "
         "handled or the code does not compile.",
         "Sealed when is exhaustive."),
        ("A use case is invoked like a function. What is printed?",
         "class DoublePrice {\n"
         "    operator fun invoke(amount: Int) = amount * 2\n}\n"
         "println(DoublePrice()(21))",
         "42", ["21", "Error", "null"],
         "operator invoke lets a single-purpose use case be called "
         "as if it were a function.",
         "invoke makes it callable."),
        ("A DTO is mapped to a domain model at the boundary. What "
         "is printed?",
         "data class UserDto(val name: String, val age: Int)\n"
         "data class User(val displayName: String)\n"
         "val dto = UserDto(\"Mina\", 30)\n"
         "println(User(dto.name).displayName)",
         "Mina", ["30", "UserDto", "Error"],
         "Mapping at the data layer keeps API shapes from leaking "
         "into domain and UI code.",
         "Map DTOs at the boundary."),
        ("Domain validation rejects bad input early. What is "
         "printed?",
         "fun createAge(age: Int): Int {\n"
         "    require(age >= 0) { \"age negative\" }\n"
         "    return age\n}\n"
         "println(runCatching { createAge(-1) }.isFailure)",
         "true", ["false", "-1", "Error"],
         "require guards invariants in the domain layer, failing "
         "fast with a clear message.",
         "require guards invariants."),
    ])
    out(14, "di-graph-output", [
        ("Constructor injection receives a fake in tests. What is "
         "printed?",
         "interface Greeter { fun greet(): String }\n"
         "class FakeGreeter : Greeter {\n"
         "    override fun greet() = \"fake hello\"\n}\n"
         "class Screen(private val greeter: Greeter) {\n"
         "    fun show() = greeter.greet()\n}\n"
         "println(Screen(FakeGreeter()).show())",
         "fake hello", ["hello", "Error", "null"],
         "Depending on the Greeter interface lets tests inject a "
         "fake without any framework.",
         "Inject the interface."),
        ("A lazy dependency initialises on first use only. What is "
         "printed?",
         "var created = 0\nval service by lazy {\n"
         "    created++\n    \"ready\"\n}\n"
         "println(created)\nprintln(service)\nprintln(created)",
         "0\nready\n1", ["1\nready\n1", "0\nready\n0", "ready"],
         "by lazy defers creation until first access and caches "
         "the value afterwards.",
         "Lazy creates once, on demand."),
        ("A singleton object shares one counter. What is printed?",
         "object Session {\n    var logins = 0\n}\n"
         "Session.logins++\nSession.logins++\n"
         "println(Session.logins)",
         "2", ["0", "1", "Error"],
         "object declares a single instance; DI scopes (Hilt "
         "@Singleton) formalise this per graph.",
         "object is one instance."),
        ("A factory creates a fresh instance per call. What is "
         "printed?",
         "class Token(val id: Int)\nvar next = 0\n"
         "fun newToken() = Token(++next)\n"
         "println(newToken().id)\nprintln(newToken().id)",
         "1\n2", ["1\n1", "2\n2", "Error"],
         "Unscoped/factory bindings create new instances, unlike "
         "singletons that are shared.",
         "Factory means fresh each time."),
    ])
    out(14, "layer-model-output", [
        ("A data class copy changes one field immutably. What is "
         "printed?",
         "data class User(val name: String, val age: Int)\n"
         "val mina = User(\"Mina\", 30)\n"
         "println(mina.copy(age = 31))",
         "User(name=Mina, age=31)",
         ["User(name=Mina, age=30)", "Mina", "Error"],
         "copy produces a new value with named overrides; the "
         "original stays unchanged, ideal for UI state.",
         "copy for immutable updates."),
        ("An enum drives exhaustive UI text. What is printed?",
         "enum class Status { IDLE, LOADING, DONE }\n"
         "println(when (Status.LOADING) {\n"
         "    Status.IDLE -> \"wait\"\n"
         "    Status.LOADING -> \"working\"\n"
         "    Status.DONE -> \"finished\"\n})",
         "working", ["wait", "finished", "LOADING"],
         "when over an enum must cover every entry, so new states "
         "force handling at compile time.",
         "Enum when is exhaustive."),
        ("A value class wraps an ID without runtime overhead. What "
         "is printed?",
         "@JvmInline\nvalue class UserId(val raw: Int)\n"
         "println(UserId(7).raw)",
         "7", ["UserId(7)", "Error", "null"],
         "Value classes give type safety (UserId vs OrderId) while "
         "erasing to the underlying Int at runtime.",
         "Type safety, no wrapper cost."),
        ("Sealed UI state renders each case. What is printed?",
         "sealed interface UiState {\n"
         "    data object Loading : UiState\n"
         "    data class Content(val text: String) : UiState\n}\n"
         "val state: UiState = UiState.Content(\"hi\")\n"
         "println(when (state) {\n"
         "    UiState.Loading -> \"spinner\"\n"
         "    is UiState.Content -> state.text\n})",
         "hi", ["spinner", "Content", "Error"],
         "Modelling UI state as a sealed type makes impossible "
         "combinations unrepresentable.",
         "Sealed state, exhaustive UI."),
    ])
    out(14, "repository-flow-output", [
        ("A repository maps domain values from a flow. What is "
         "printed?",
         "fun main() = runBlocking {\n"
         "    val names = flowOf(\"mina\", \"sara\")\n"
         "        .map { it.replaceFirstChar(Char::uppercase) }\n"
         "        .toList()\n    println(names)\n}",
         "[Mina, Sara]", ["[mina, sara]", "[Mina]", "Error"],
         "Repositories expose transformed streams so collectors "
         "receive presentation-ready domain data.",
         "Map inside the repository."),
        ("A cache miss falls back to a default. What is printed?",
         "val cache = mapOf(1 to \"one\")\n"
         "println(cache[2] ?: \"unknown\")",
         "unknown", ["one", "null", "Error"],
         "Elvis fallback models cache-miss handling without "
         "exceptions for a normal case.",
         "Elvis for cache misses."),
        ("Duplicate emissions are suppressed. What is printed?",
         "fun main() = runBlocking {\n"
         "    val values = flowOf(1, 1, 2, 2, 3)\n"
         "        .distinctUntilChanged()\n        .toList()\n"
         "    println(values)\n}",
         "[1, 2, 3]", ["[1, 1, 2, 2, 3]", "[3]", "Error"],
         "distinctUntilChanged drops consecutive duplicates, "
         "avoiding redundant UI updates.",
         "Drop consecutive duplicates."),
        ("Two flows combine their latest values. What is printed?",
         "fun main() = runBlocking {\n"
         "    val combined = combine(flowOf(1), flowOf(\"a\")) "
         "{ n, s -> \"$n$s\" }\n"
         "    println(combined.first())\n}",
         "1a", ["a1", "1", "Error"],
         "combine emits whenever either source updates, pairing "
         "the latest values — common for form validation state.",
         "combine pairs latest values."),
    ])
    bug(14, "fix-arch-bugs2", [
        ("The domain layer imports Android types. Why is that a "
         "problem, and the fix?",
         "// domain/GetUser.kt\nimport android.content.Context\n"
         "class GetUser(private val context: Context)",
         "Domain must stay framework-free; pass plain data or an "
         "interface the data layer implements",
         ["Nothing; Context is harmless everywhere",
          "Move the import to the bottom of the file",
          "Make GetUser an Activity"],
         "Framework imports in domain break unit tests on the JVM "
         "and couple business rules to Android.",
         "Domain stays framework-free."),
        ("The ViewModel exposes its mutable state publicly. Fix?",
         "class ProfileViewModel : ViewModel() {\n"
         "    val state = MutableStateFlow(\"idle\")\n}",
         "Expose StateFlow read-only: private _state plus "
         "val state = _state.asStateFlow()",
         ["Make state a var so UI can reset it",
          "Expose the MutableStateFlow but document 'do not touch'",
          "Use a global singleton instead"],
         "Only the ViewModel should mutate state; the UI observes "
         "an immutable stream (unidirectional data flow).",
         "Mutable inside, read-only outside."),
        ("The UI receives raw network DTOs from the repository. "
         "Better design?",
         "class UserRepository(private val api: Api) {\n"
         "    suspend fun user(): UserDto = api.fetchUser()\n}",
         "Map UserDto to the domain User inside the repository so "
         "API changes stay in the data layer",
         ["Rename UserDto to User and keep the fields",
          "Let each screen map it differently",
          "Cache the DTO in the Activity"],
         "DTO leakage couples UI to wire format; mapping at the "
         "boundary localises change.",
         "Map at the data boundary."),
        ("A singleton holds an Activity reference. The risk and fix?",
         "object Navigator {\n"
         "    lateinit var activity: Activity\n}",
         "It leaks the Activity (and its views) for the process "
         "lifetime; hold applicationContext or pass Activity per call",
         ["No risk; singletons are garbage collected with Activities",
          "Make activity nullable and keep it",
          "Store two Activities as backup"],
         "Static/singleton references outlive Activities, leaking "
         "whole view hierarchies.",
         "Never retain an Activity."),
    ])
    mc(14, "arch-choices2", [
        ("Offline-first data should treat as the single source of "
         "truth…",
         "The local database, with network refreshing it",
         ["Whichever of cache/network answered last",
          "The UI's in-memory list",
          "SharedPreferences for everything"],
         "A single source of truth (local DB) gives consistent UI "
         "and offline behaviour.",
         "Local DB is the truth."),
        ("Unidirectional data flow means…",
         "State flows down to UI, events flow up to the ViewModel",
         ["UI mutates ViewModel fields directly",
          "Data flows in circles between screens",
          "Repositories observe Activities"],
         "One-way flow makes state changes traceable to events.",
         "State down, events up."),
        ("Hilt @Binds versus @Provides: @Binds is used to…",
         "Bind an interface to its implementation class",
         ["Create objects needing builder calls",
          "Bind a view to data",
          "Provide primitive constants only"],
         "@Binds maps interface to impl; @Provides constructs "
         "instances with custom logic.",
         "Binds: interface to impl."),
        ("Packaging by feature rather than by layer helps because…",
         "Everything for one feature lives together and modules can "
         "be extracted per feature",
         ["Layers disappear entirely",
          "Tests become unnecessary",
          "Packages compile faster by magic"],
         "Feature packages keep related code cohesive and support "
         "modularisation along feature lines.",
         "Cohesion by feature."),
    ])

    # ---- L16 production best practices ----
    out(15, "result-runcatching-output", [
        ("A successful runCatching unwraps with getOrElse. What is "
         "printed?",
         "val parsed = runCatching { \"42\".toInt() }\n"
         "println(parsed.getOrElse { -1 })",
         "42", ["-1", "Error", "null"],
         "runCatching captures success as Result; getOrElse only "
         "runs its fallback on failure.",
         "Fallback only on failure."),
        ("A failed parse falls back instead of crashing. What is "
         "printed?",
         "val parsed = runCatching { \"abc\".toInt() }\n"
         "println(parsed.getOrElse { -1 })",
         "-1", ["0", "abc", "Error"],
         "NumberFormatException is captured as Result.failure, so "
         "the fallback -1 is used.",
         "Failure becomes a value."),
        ("Result.map transforms only successes. What is printed?",
         "val result = runCatching { 20 }.map { it + 2 }\n"
         "println(result.getOrNull())",
         "22", ["20", "null", "Error"],
         "map applies to the success value and passes failures "
         "through untouched.",
         "map touches successes only."),
        ("fold handles both branches in one expression. What is "
         "printed?",
         "val result = runCatching { error(\"boom\") }\n"
         "println(result.fold(\n"
         "    onSuccess = { \"ok\" },\n"
         "    onFailure = { \"failed: ${it.message}\" }))",
         "failed: boom", ["ok", "boom", "Error"],
         "fold forces handling success and failure, a tidy "
         "alternative to try/catch at call sites.",
         "fold covers both branches."),
    ])
    out(15, "resource-use-output", [
        ("use closes the reader even after reading. What is "
         "printed?",
         "val text = \"line1\\nline2\".reader().use {\n"
         "    it.readLines().size\n}\nprintln(text)",
         "2", ["1", "line1", "Error"],
         "use guarantees close() in a finally block, so files and "
         "streams never leak on exceptions.",
         "use closes reliably."),
        ("A custom Closeable is closed by use. In what order do "
         "lines print?",
         "class Conn : Closeable {\n"
         "    override fun close() = println(\"closed\")\n}\n"
         "Conn().use { println(\"working\") }",
         "working\nclosed", ["closed\nworking", "working", "closed"],
         "The block runs first, then use closes the resource — "
         "deterministic cleanup without try/finally boilerplate.",
         "Block, then close."),
        ("Buffered reading counts lines from a string. What is "
         "printed?",
         "val count = \"a\\nb\\nc\".bufferedReader().useLines {\n"
         "    it.count()\n}\nprintln(count)",
         "3", ["2", "abc", "Error"],
         "useLines streams lines lazily and closes the reader, "
         "safe for large files.",
         "useLines streams and closes."),
        ("StringBuilder builds a report in one pass. What is "
         "printed?",
         "val report = buildString {\n"
         "    append(\"total=\")\n    append(42)\n}\n"
         "println(report)",
         "total=42", ["total=", "42", "Error"],
         "buildString avoids repeated concatenation copies when "
         "assembling text in loops.",
         "buildString appends efficiently."),
    ])
    out(15, "sequence-lazy-output", [
        ("A generated sequence is truncated lazily. What is "
         "printed?",
         "val powers = generateSequence(1) { it * 2 }\n"
         "println(powers.take(4).toList())",
         "[1, 2, 4, 8]", ["[2, 4, 8, 16]", "[1, 2, 3, 4]", "Error"],
         "generateSequence is infinite but lazy; take(4) computes "
         "only four values.",
         "Lazy sequence, take what you need."),
        ("Filtering a sequence stops at the first match. What is "
         "printed?",
         "val first = (1..100).asSequence()\n"
         "    .filter { it % 7 == 0 }\n    .first()\n"
         "println(first)",
         "7", ["14", "Error", "null"],
         "Sequences evaluate element by element, so first() stops "
         "scanning at 7 instead of filtering all hundred.",
         "Element-wise, early exit."),
        ("Chunking batches work for bulk operations. What is "
         "printed?",
         "println((1..5).chunked(2))",
         "[[1, 2], [3, 4], [5]]", ["[[1, 2, 3], [4, 5]]",
          "[1, 2, 3, 4, 5]", "Error"],
         "chunked splits into fixed-size batches (last may be "
         "smaller), handy for batched DB inserts.",
         "Fixed-size batches."),
        ("Windowed views support rolling calculations. What is "
         "printed?",
         "println(listOf(1, 2, 3, 4).windowed(2) { it.sum() })",
         "[3, 5, 7]", ["[3, 7]", "[1, 2, 3, 4]", "Error"],
         "windowed slides a size-2 window, summing each adjacent "
         "pair.",
         "Sliding window sums."),
    ])
    out(15, "retry-timeout-output", [
        ("A retry loop stops at the first success. What is "
         "printed?",
         "var attempts = 0\nvar result = \"fail\"\n"
         "while (result == \"fail\" && attempts < 3) {\n"
         "    attempts++\n"
         "    if (attempts == 2) result = \"ok\"\n}\n"
         "println(\"$result after $attempts\")",
         "ok after 2", ["ok after 3", "fail after 3", "Error"],
         "Bounded retries with a success exit avoid infinite loops "
         "against a failing dependency.",
         "Bounded retries, early success."),
        ("Exponential backoff doubles each delay. What is printed?",
         "val delays = (0..3).map { 100 * (1 shl it) }\n"
         "println(delays)",
         "[100, 200, 400, 800]", ["[100, 200, 300, 400]",
          "[0, 100, 200, 400]", "Error"],
         "Backoff spreads retries out so a struggling server is "
         "not hammered; jitter is added in practice.",
         "Double the wait each time."),
        ("A timeout returns null instead of hanging. What is "
         "printed?",
         "fun main() = runBlocking {\n"
         "    val value = withTimeoutOrNull(50) {\n"
         "        delay(500)\n        \"late\"\n    }\n"
         "    println(value)\n}",
         "null", ["late", "Error", "50"],
         "withTimeoutOrNull cancels the block after 50 ms and "
         "yields null for graceful degradation.",
         "Timeout yields null."),
        ("Idempotent inserts ignore duplicates. What is printed?",
         "val processed = mutableSetOf<String>()\n"
         "processed.add(\"order-1\")\nprocessed.add(\"order-1\")\n"
         "println(processed.size)",
         "1", ["2", "0", "Error"],
         "Tracking processed IDs in a set makes redelivered events "
         "safe to handle twice.",
         "Sets dedupe redeliveries."),
    ])
    bug(15, "fix-prod-bugs2", [
        ("Work is launched in GlobalScope from a screen. Problem "
         "and fix?",
         "class ProfileActivity : AppCompatActivity() {\n"
         "    fun load() {\n"
         "        GlobalScope.launch { fetchAndShow() }\n"
         "    }\n}",
         "GlobalScope outlives the screen and leaks; use "
         "lifecycleScope/viewModelScope so work cancels with the UI",
         ["GlobalScope is fine if the work is fast",
          "Add a second GlobalScope for symmetry",
          "Make fetchAndShow blocking"],
         "Structured concurrency ties work to a lifecycle; "
         "GlobalScope breaks cancellation and error handling.",
         "Scope work to the lifecycle."),
        ("A nullable network field is force-unwrapped. Safer form?",
         "val name = response.user!!.name",
         "Handle null explicitly: response.user?.name ?: \"unknown\" "
         "(and log the malformed payload)",
         ["Wrap in try/catch and ignore",
          "Use !! twice for emphasis",
          "Make the DTO field lateinit"],
         "!! turns missing data into a crash; production payloads "
         "must be treated as untrusted.",
         "Never !! untrusted data."),
        ("The main thread sleeps waiting for a result. Fix?",
         "fun onClick() {\n    Thread.sleep(3_000)\n"
         "    showResult()\n}",
         "Do the wait asynchronously (coroutine delay / callback) "
         "so the UI thread stays responsive",
         ["Sleep in smaller chunks on the main thread",
          "Increase the sleep to avoid flicker",
          "Disable the button forever"],
         "Blocking the main thread freezes UI and risks ANRs; "
         "suspend instead of sleeping.",
         "Suspend, never sleep the UI."),
        ("A collector runs forever after the screen closes. Fix?",
         "lifecycleScope.launch {\n"
         "    viewModel.state.collect { render(it) }\n"
         "} // keeps collecting while stopped",
         "Collect with repeatOnLifecycle(STARTED) so collection "
         "pauses when the UI is not visible",
         ["Collect faster to finish sooner",
          "Move collection into the Application class",
          "Ignore it; collectors are free"],
         "Lifecycle-aware collection saves resources and avoids "
         "rendering into dead views.",
         "repeatOnLifecycle for UI flows."),
    ])
    mc(15, "prod-choices2", [
        ("R8/ProGuard shrinking breaks reflection-based parsing. "
         "The fix is…",
         "Keep rules for the model classes (or @Keep) verified in "
         "release builds",
         ["Disabling shrinking for the whole app forever",
          "Renaming all fields to single letters manually",
          "Shipping the debug build"],
         "Keep rules preserve names reflection needs while the "
         "rest of the app still shrinks.",
         "Keep rules for reflected models."),
        ("A risky feature ships behind a flag so it can be…",
         "Disabled remotely (kill switch) without an app update",
         ["Hidden from code review",
          "Enabled only on the developer's phone",
          "Tested exclusively in production"],
         "Feature flags decouple deploy from release and give an "
         "emergency off switch.",
         "Flags decouple deploy/release."),
        ("Baseline Profiles improve production performance by…",
         "Pre-compiling critical startup paths ahead of time",
         ["Compressing images",
          "Caching network responses",
          "Removing unused permissions"],
         "Profiles guide ART to compile hot startup code during "
         "install, cutting cold-start jank.",
         "Pre-compile startup paths."),
        ("Structured logging in production means…",
         "Key-value fields (event, userId, durationMs) instead of "
         "free-text strings",
         ["Logging every variable at debug level",
          "Printing stack traces to the UI",
          "One giant log line per day"],
         "Structured fields are queryable in log systems, unlike "
         "prose messages.",
         "Fields, not prose."),
    ])
