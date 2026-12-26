"""Swift mastery bank: parametric, hand-simulated snippets (no Swift runtime).

Well-established Swift semantics: let/var, optionals, value vs reference
types, integer division truncates toward zero, dictionary iteration order
is unspecified (never relied on; sorted keys used), async examples are
sequential/deterministic only.
"""

COURSE_ID = "swift"
PREFIX = "swift"

NAMES = ["Mina", "Omar", "Sara", "Liam", "Nour", "Yusuf", "Emma", "Karim",
         "Layla", "Noah", "Hana", "Adam"]
CITIES = ["Cairo", "Amman", "Dubai", "London", "Riyadh", "Toronto", "Berlin",
          "Doha", "Paris", "Oslo", "Madrid", "Tunis"]
ITEMS = ["notebook", "keyboard", "backpack", "mug", "lamp", "chair",
         "headphones", "planner", "bottle", "wallet", "tablet", "jacket"]
ROLES = ["admin", "editor", "viewer", "member", "guest", "owner",
         "reviewer", "author", "support", "analyst", "manager", "auditor"]


def diff(pos, i):
    if pos < 3:
        pat = [1, 1, 2, 1, 2, 2, 1, 2, 2]
    elif pos < 7:
        pat = [1, 2, 2, 3, 2, 3, 1, 3, 2]
    elif pos < 10:
        pat = [2, 2, 3, 2, 3, 3, 2, 3, 3]
    else:
        pat = [3, 3, 2, 3, 3, 3, 2, 3, 3]
    return pat[i % len(pat)]


def nd(v, deltas=(1, -1, 10)):
    return [str(v + d) for d in deltas]


def sd(correct, *alts):
    out = []
    for a in alts:
        a = str(a) if str(a) != "" else "(empty)"
        if a != str(correct) and a not in out:
            out.append(a)
    for pad in ["Error", "Nothing is printed", str(correct) + "!"]:
        if len(out) >= 3:
            break
        if pad != str(correct) and pad not in out:
            out.append(pad)
    return out[:3]


def insp(arr):
    parts = []
    for x in arr:
        if isinstance(x, str):
            parts.append(f'"{x}"')
        elif isinstance(x, bool):
            parts.append(str(x).lower())
        elif x is None:
            parts.append("nil")
        else:
            parts.append(str(x))
    return "[" + ", ".join(parts) + "]"


def build(bank, lessons):
    L = [lid for lid, _ in lessons]
    for pos, lesson in enumerate(L):
        _LESSONS[pos](bank, lesson, pos)


# ------------------------------------------------- L1 printing & strings
def l1(bank, lesson, pos):
    greetings = ["Welcome", "Hello", "Good morning", "Hi there", "Greetings",
                 "Welcome back", "Hey", "Good evening", "Salutations"]
    for i, g in enumerate(greetings):
        bank.output(lesson, "print-interpolation",
                    f'let name = "{NAMES[i]}"\nlet city = "{CITIES[i]}"\n'
                    f'print("{g}, \\(name) from \\(city)!")',
                    f"{g}, {NAMES[i]} from {CITIES[i]}!",
                    sd(f"{g}, {NAMES[i]} from {CITIES[i]}!",
                       f"{g}, \\(name) from \\(city)!",
                       f"{g}, {CITIES[i]} from {NAMES[i]}!", g),
                    "String interpolation \\(name) inserts the value into the string.",
                    "Substitute interpolated values.", diff(pos, i))
    arith = [(7, 5, "+"), (12, 4, "-"), (6, 3, "*"), (20, 4, "/"),
             (17, 5, "%"), (9, 8, "+"), (15, 6, "-"), (4, 7, "*"),
             (9, 2, "/")]
    for i, (a, b, op) in enumerate(arith):
        val = {"+" : a + b, "-": a - b, "*": a * b,
               "/": int(a / b), "%": a % b}[op]
        bank.output(lesson, "print-arithmetic",
                    f"print({a} {op} {b})", val, nd(val),
                    f"Swift evaluates {a} {op} {b} = {val}"
                    + (" (integer division truncates)." if op == "/" else "."),
                    "Compute before printing.", diff(pos, i))
    pairs = [("Score", 42), ("Level", 7), ("Coins", 130), ("Lives", 3),
             ("Streak", 12), ("Points", 980), ("Badges", 5), ("Rank", 2),
             ("XP", 450)]
    for i, (label, n) in enumerate(pairs):
        bank.output(lesson, "print-separator",
                    f'print("{label}:", {n}, separator: " ")',
                    f"{label}: {n}",
                    sd(f"{label}: {n}", f"{label}:{n}", f"{label}: {n} ",
                       f"{n} {label}:"),
                    "print joins items with separator (default is a single space).",
                    "Separator between items.", diff(pos, i))
    words = ["swift", "Sanad", "learning", "code", "mobile", "browser",
             "function", "variable", "database"]
    for i, w in enumerate(words):
        fn, out = [("uppercased()", w.upper()), ("lowercased()", w.lower()),
                   ("capitalized", w.capitalize())][i % 3]
        bank.output(lesson, "string-case",
                    f'print("{w}".{fn})', out,
                    sd(out, w, w.swapcase(), out + "s"),
                    f"String method returns \"{out}\" as a new string.",
                    "Apply the method.", diff(pos, i))
    for i, w in enumerate(words):
        bank.output(lesson, "string-count",
                    f'print("{w}".count)', len(w), nd(len(w)),
                    f"count is number of Characters; \"{w}\" has {len(w)}.",
                    "Count characters.", diff(pos, i))
    checks = [("hello world", "world", True), ("swiftui", "ui", True),
              ("database", "base", True), ("mobile", "web", False),
              ("learning", "learn", True), ("function", "fun", True),
              ("variable", "const", False), ("browser", "row", True),
              ("keyboard", "board", True)]
    for i, (text, sub, res) in enumerate(checks):
        bank.output(lesson, "string-contains",
                    f'print("{text}".contains("{sub}"))',
                    str(res).lower(),
                    sd(str(res).lower(), str(not res).lower(), "nil", "Error"),
                    f"contains checks substring presence; \"{sub}\" "
                    f"{'is' if res else 'is not'} in \"{text}\".",
                    "Substring search.", diff(pos, i))
    concats = [("Sanad", "Lingo"), ("web", "site"), ("data", "base"),
               ("back", "end"), ("user", "name"), ("pass", "word"),
               ("news", "letter"), ("check", "out"), ("home", "page")]
    for i, (a, b) in enumerate(concats):
        bank.output(lesson, "string-concat",
                    f'print("{a}" + "-" + "{b}")', f"{a}-{b}",
                    sd(f"{a}-{b}", f"{a}{b}", f"{a} - {b}", f"{b}-{a}"),
                    "+ concatenates strings in Swift.",
                    "Join with plus.", diff(pos, i))
    mc_rows = [
        ("Swift string interpolation syntax?",
         "\\(value) inside a string",
         ["${value}", "#{value}", "%value%"],
         "Backslash-parentheses interpolates.", "Interpolation syntax."),
        ("print adds what by default?",
         "A newline (terminator) after output",
         ["Quotes", "Nothing", "A space before"],
         "print terminator defaults to newline; customise with terminator:.",
         "Newline terminator."),
        ("Printing without newline?",
         'print("x", terminator: "")',
         ["println without newline", "print!(\"x\")", "echo \"x\""],
         "terminator parameter controls ending.", "Terminator param."),
        ("Multiline string literal syntax?",
         '""" ... """ triple quotes',
         ["''' ... '''", "<<<TEXT", "`...`"],
         "Triple-quoted strings span lines.", "Triple quotes."),
        ("String count versus utf8 count?",
         "count is Characters (grapheme clusters); utf8.count is bytes",
         ["Identical always", "count is bytes", "utf8.count is characters"],
         "Emoji/accents differ between counts.", "Characters versus bytes."),
        ("hasPrefix / hasSuffix check?",
         "Whether string starts/ends with given substring",
         ["Contains anywhere", "Equals", "Sort order"],
         "Prefix/suffix predicates.", "Start/end check."),
        ("String is a value type in Swift?",
         "Yes — assignment copies (copy-on-write optimisation)",
         ["Reference type", "Class", "Pointer"],
         "Strings copy on assignment semantically.", "Value semantics."),
        ("Escaping a quote inside string?",
         '\\" inside double-quoted string',
         ["'' doubling", "\\' only", "No escape needed"],
         "Backslash escapes quotes/newlines.", "Escape sequences."),
        ("debugPrint versus print?",
         "debugPrint shows debug representation (quotes for strings)",
         ["Identical", "debugPrint is faster", "print shows quotes"],
         "debugPrint uses debugDescription.", "Debug representation."),
    ]
    bank.facts(lesson, "string-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f'Which code prints: Hello, {name}! (with let name = "{name}")',
            'print("Hello, \\(name)!")',
            ["print('Hello, \\(name)!')", 'print("Hello, ${name}!")',
             'echo "Hello, \\(name)!"'],
            "Double-quoted interpolation with \\().",
            "Interpolation syntax.", diff(pos, i)))
    bank.facts(lesson, "string-choice", choice)
    scenarios = [
        ("Greeting with name and city. Cleanest?",
         'print("Hi \\(name) from \\(city)")',
         ['print("Hi " + name + " from " + city) always preferred',
          "print(Hi, name)", "debugPrint greeting"],
         "Interpolation is readable.", "Interpolate.", 1),
        ("Progress dots on same line. Approach?",
         'print(".", terminator: "") in loop',
         ["print(\".\") each on new line", "debugPrint dots",
          "String repetition only"],
         "Empty terminator keeps same line.", "Terminator.", 1),
        ("Checking file extension .png. Idiomatic?",
         'filename.hasSuffix(".png")',
         ['filename.contains(".png") anywhere', 'filename.count > 4',
          'filename.uppercased()'],
         "hasSuffix checks ending.", "Suffix check.", 1),
        ("Formatting price to two decimals. Approach?",
         'String(format: "%.2f", price) via Foundation',
         ["Interpolation of Double hoping", "price.description",
          "round only keeps trailing zeros"],
         "Format specifier guarantees decimals.", "Format string.", 2),
        ("User text displayed in UI; trimming whitespace. Method?",
         "trimmingCharacters(in: .whitespacesAndNewlines) (Foundation)",
         ["uppercased()", "count", "reversed()"],
         "Trim ends before display/compare.", "Trim whitespace.", 2),
        ("Case-insensitive compare. Approach?",
         "lowercased() both sides or localizedCaseInsensitiveCompare",
         ["== directly", "uppercased one side", "count compare"],
         "Normalise case.", "Normalise.", 2),
        ("Building large string in loop. Efficient?",
         "Collect parts in array and joined(), or append to var string",
         ["+ concatenation creating intermediates always optimal",
          "Interpolation in loop only", "debugPrint"],
         "joined builds once; append mutates buffer.", "Efficient building.", 2),
        ("Localised user-facing strings. Best practice?",
         "Use String(localized:) / Localizable resources, not hard-coded concatenation",
         ["Concatenate fragments in English order", "Hard-code all",
          "Interpolation of grammar"],
         "Localisation needs whole sentences.", "Localise properly.", 3),
        ("Debugging string with whitespace/quotes. Tool?",
         "debugPrint(value) shows quotes/escapes",
         ["print value", "count", "uppercased"],
         "Debug representation reveals hidden characters.", "Debug print.", 1),
    ]
    bank.scenarios(lesson, "string-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Interpolation uses \\(value).", True, "Backslash parens.", "Syntax."),
        ("print adds newline by default.", True, "Terminator newline.", "Print."),
        ("Single-quoted strings exist in Swift.", False,
         "Only double-quoted strings.", "Quotes."),
        ("String count counts Characters.", True, "Grapheme clusters.", "Count."),
        ("+ concatenates strings.", True, "Plus operator.", "Concat."),
        ("debugPrint shows quotes around strings.", True,
         "Debug representation.", "Debug."),
        ("Strings are reference types.", False, "Value types.", "Semantics."),
        ("Multiline strings use triple quotes.", True, '""" syntax.', "Multiline."),
        ("hasPrefix checks substring anywhere.", False,
         "Only at start; contains checks anywhere.", "Prefix."),
    ]
    bank.truths(lesson, "string-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ('let name = "Mina"\nprint("Hi ${name}")',
         'Use interpolation: print("Hi \\(name)")',
         ["Add $ before name", "Single quotes", "echo"],
         "${} is not Swift interpolation.",
         "Interpolation syntax."),
        ("print('Hello')",
         'Use double quotes: print("Hello")',
         ["Add semicolon", "Capitalise print", "Use echo"],
         "Single quotes are not strings in Swift.",
         "Quote style."),
        ('let s = "hello"\ns.uppercased()\nprint(s) // expected HELLO',
         "Assign result: let upper = s.uppercased(); strings are values, method returns new",
         ["Freeze s", "Use var and expect mutation from uppercased()",
          "debugPrint"],
         "uppercased returns new string.",
         "Ignored return."),
        ('print("Total: " + 42)',
         'Interpolate: print("Total: \\(42)") or String(42)',
         ["Use <<", "Remove quotes", "debugPrint"],
         "String + Int does not compile.",
         "Type conversion."),
        ('print("Line1\\nLine2") // teammate claims literal backslash-n',
         "No bug: \\n is newline escape in Swift strings",
         ["Use single quotes", "Add another backslash for newline",
          "Use terminator"],
         "Escape sequences interpreted.",
         "Escapes."),
        ('let greeting = "Hi" + name + "!" in localised app',
         "Use localised format string with placeholder for word order",
         ["More concatenation", "Hard-code English", "uppercased"],
         "Concatenation breaks localisation grammar.",
         "Localisation."),
        ('if filename.contains(".png") { /* treat as image */ }',
         'Use hasSuffix(".png") so a.png.txt is not misclassified',
         ["Use count", "Freeze filename", "uppercased"],
         "Contains matches anywhere.",
         "Suffix check."),
        ('print(price) // 9.9 expected 9.90 in UI',
         'Format with String(format: "%.2f", price)',
         ["round price", "debugPrint", "Interpolation"],
         "Double description drops trailing zero.",
         "Formatting."),
        ('var s = "a"\nfor i in 0..<10000 { s = s + String(i) } // slow',
         "Append with s += ... or collect parts and joined()",
         ["Freeze s", "Single quotes", "debugPrint"],
         "Repeated + copies growing string.",
         "Efficient building."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "string-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L2 constants & variables
def l2(bank, lesson, pos):
    data = [(8, 5), (12, 7), (20, 6), (9, 9), (15, 4), (30, 11), (7, 13),
            (25, 10), (18, 8)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-assign-arith",
                    f"let score = {a}\nvar bonus = {b}\nprint(score + bonus)",
                    a + b, nd(a + b),
                    "let constant and var variable; sum computed.",
                    "Substitute values.", diff(pos, i))
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-reassign",
                    f"var level = {a}\nlevel += {b}\nprint(level)",
                    a + b, nd(a + b, (b, -b, 1)),
                    "var can be reassigned; += adds in place.",
                    "Compound assignment.", diff(pos, i))
    ops = [("+=", 5, 10), ("-=", 3, 20), ("*=", 2, 6), ("/=", 2, 24),
           ("%=", 4, 17), ("+=", 10, 5), ("-=", 7, 30), ("*=", 3, 4),
           ("/=", 3, 20)]
    for i, (op, n, s) in enumerate(ops):
        val = {"+=": s + n, "-=": s - n, "*=": s * n,
               "/=": int(s / n), "%=": s % n}[op]
        bank.output(lesson, "var-compound-ops",
                    f"var x = {s}\nx {op} {n}\nprint(x)", val, nd(val),
                    f"x {op} {n} updates x to {val}.",
                    "Expand compound operator.", diff(pos, i))
    divs = [(7, 2), (-7, 2), (7, -2), (20, 3), (-20, 3), (9, 4), (-9, 4),
            (100, 7), (-100, 7)]
    for i, (a, b) in enumerate(divs):
        val = int(a / b)  # truncates toward zero
        bank.output(lesson, "integer-division-truncate",
                    f"print({a} / {b})", val, nd(val, (1, -1, 2)),
                    f"Integer division truncates toward zero: {a}/{b} = {val} in Swift.",
                    "Truncate, not floor.", diff(pos, i))
    mods = [(7, 3), (-7, 3), (7, -3), (20, 6), (-20, 6), (9, 4), (-9, 4),
            (100, 7), (-100, 7)]
    for i, (a, b) in enumerate(mods):
        # Swift % sign follows dividend
        val = abs(a) % abs(b)
        if a < 0:
            val = -val
        bank.output(lesson, "remainder-sign",
                    f"print({a} % {b})", val, nd(val, (1, -1, 2)),
                    "Remainder sign follows dividend in Swift.",
                    "Sign of left operand.", diff(pos, i))
    inference = [("42", "Int"), ("4.5", "Double"), ('"hello"', "String"),
                 ("true", "Bool"), ("[1, 2]", "Array<Int>"),
                 ("3.0", "Double"), ("'a' as Character", "Character"),
                 ("[\"a\": 1]", "Dictionary<String, Int>"),
                 ("(1, \"x\")", "(Int, String)")]
    for i, (lit, typ) in enumerate(inference):
        bank.output(lesson, "type-inference",
                    f"let value = {lit}\nprint(type(of: value))", typ,
                    sd(typ, "Object", "Any", typ.lower()),
                    f"Type inferred as {typ} from initial value.",
                    "Inferred type.", diff(pos, i))
    mc_rows = [
        ("let versus var?",
         "let is constant (immutable binding); var is mutable variable",
         ["Identical", "let is variable", "var is constant"],
         "Prefer let by default.", "Immutability."),
        ("Reassigning a let constant?",
         "Compile-time error",
         ["Runtime warning", "Allowed once", "Allowed in functions"],
         "Compiler enforces immutability.", "Compile error."),
        ("Type inference means...",
         "Compiler deduces type from initial value; annotation optional",
         ["No types exist", "Types change at runtime",
          "Annotation always required"],
         "let x = 5 infers Int.", "Inference."),
        ("Explicit type annotation syntax?",
         "let score: Int = 10",
         ["let Int score = 10", "Int let score", "let score = Int(10) only"],
         "Colon after name annotates type.", "Annotation syntax."),
        ("CamelCase naming convention?",
         "Variables/functions lowerCamelCase; types UpperCamelCase",
         ["snake_case everywhere", "SCREAMING constants required",
          "No convention"],
         "Swift API guidelines naming.", "Naming."),
        ("Integer division 7 / 2 equals?",
         "3 (truncates toward zero)",
         ["3.5", "4", "Error"],
         "Int/Int is Int.", "Truncation."),
        ("Double division 7.0 / 2 equals?",
         "3.5", ["3", "4", "Error"],
         "Floating division yields Double.", "Float division."),
        ("What does _ = value do?",
         "Discards value explicitly, silencing unused warnings",
         ["Deletes variable", "Makes constant", "Prints value"],
         "Wildcard pattern discards.", "Discard."),
        ("Tuple destructuring let (x, y) = (1, 2) does?",
         "Binds x=1, y=2",
         ["Creates array", "Error", "Binds tuple only"],
         "Tuple patterns destructure.", "Destructuring."),
    ]
    bank.facts(lesson, "var-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which declaration stores {name}'s city {CITIES[i]} as a constant that never changes?",
            f'let city = "{CITIES[i]}"',
            [f'var city = "{CITIES[i]}" as constant',
             f'const city = "{CITIES[i]}"',
             f'city := "{CITIES[i]}"'],
            "let declares immutable binding.", "let constant.", diff(pos, i)))
    bank.facts(lesson, "var-choice", choice)
    scenarios = [
        ("Value never changes after setup. Declaration?",
         "let", ["var", "static var always", "global var"],
         "Prefer let for immutability.", "Constant.", 1),
        ("Counter increments. Declaration?",
         "var counter = 0; counter += 1 (no ++ in Swift)",
         ["let counter; counter++", "counter++ exists", "const counter"],
         "Swift removed ++/-- operators.", "No increment operator.", 1),
        ("Type unclear from literal, e.g. empty array. Fix?",
         "Annotate: var scores: [Int] = []",
         ["Leave untyped", "Use Any", "String array"],
         "Annotation guides inference.", "Annotate type.", 2),
        ("Swapping two variables. Idiomatic?",
         "(a, b) = (b, a) tuple swap or swap(&a, &b)",
         ["Temp required always", "a = b; b = a", "Exchange operator"],
         "Tuple assignment swaps.", "Swap idiom.", 2),
        ("Numeric literal readability for million. Syntax?",
         "1_000_000 underscores in literals",
         ["1,000,000", "1 000 000", "1m"],
         "Underscores ignored in literals.", "Literal underscores.", 1),
        ("Bool naming convention?",
         "isActive / hasAccess readable as assertion",
         ["activeFlagBool", "bActive", "active?"],
         "Boolean names read as statements.", "Bool naming.", 1),
        ("Global mutable state everywhere. Problem?",
         "Hidden coupling, concurrency risks; prefer injected dependencies / actors",
         ["Idiomatic", "Faster", "Required"],
         "Globals harm testability/safety.", "Avoid globals.", 2),
        ("Shadowing variable in inner scope. Guidance?",
         "Allowed but use clear names; if let x = x shorthand unwraps optional",
         ["Forbidden always", "Required", "Changes outer"],
         "Shadowing is scoped.", "Shadowing.", 2),
        ("Computed property versus stored variable?",
         "Computed derives value each access; stored holds state",
         ["Identical", "Computed stores", "Stored derives"],
         "Choose based on derivation cost/state.", "Computed versus stored.", 2),
    ]
    bank.scenarios(lesson, "var-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("let declares a constant.", True, "Immutable binding.", "Let."),
        ("var values can be reassigned if type matches.", True,
         "Mutable variable, fixed type.", "Var."),
        ("Swift has ++ increment operator.", False,
         "Removed; use += 1.", "No ++."),
        ("Type of a variable can change after declaration.", False,
         "Static typing.", "Fixed type."),
        ("-7 / 2 equals -3 in Swift.", True,
         "Truncation toward zero.", "Division."),
        ("Underscores allowed in numeric literals.", True,
         "1_000_000.", "Literals."),
        ("let array constant prevents mutating its elements via append.", True,
         "Value type immutability propagates.", "Constant collection."),
        ("Type inference requires annotation always.", False,
         "Inferred from value.", "Inference."),
        ("Tuple swap (a, b) = (b, a) works.", True,
         "Simultaneous assignment.", "Swap."),
    ]
    bank.truths(lesson, "var-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("let score = 10\nscore = 20",
         "Use var if score changes, or keep let and create new value",
         ["Add mut keyword", "Freeze score", "Use const"],
         "Cannot reassign let constant.",
         "Constant reassignment."),
        ("var count = 0\ncount++",
         "Use count += 1; Swift has no ++",
         ["Use ++count", "Add semicolon", "Capitalise"],
         "Increment operator removed.",
         "No ++."),
        ("var name = \"Mina\"\nname = 42",
         "Type is fixed as String; use separate Int variable or convert",
         ["Freeze name", "Use Any always", "Rename name"],
         "Static type mismatch.",
         "Type safety."),
        ("let scores = [1, 2]\nscores.append(3)",
         "Declare var scores if mutating array",
         ["Freeze scores", "Use let append", "debugPrint"],
         "Constant array cannot mutate.",
         "Constant collection."),
        ("print(-7 / 2) // expected -4 like Ruby floor",
         "Swift truncates toward zero: -3; implement floor division explicitly if needed",
         ["Add parentheses", "Use %", "Freeze"],
         "Truncation semantics.",
         "Division semantics."),
        ("var total = 10\ntotal =+ 5 // expected 15",
         "Write total += 5; =+ assigns positive 5",
         ["Write total =++ 5", "Remove total", "Use .="],
         "Operator order.",
         "Compound assignment."),
        ("let user_name = \"Mina\" // style",
         "Swift convention is lowerCamelCase: userName",
         ["SCREAMING_SNAKE", "UserName for variable", "user-name"],
         "Naming convention.",
         "CamelCase."),
        ("var x: Int = \"5\"",
         "Convert: var x: Int = Int(\"5\") ?? 0 or use Int literal 5",
         ["Freeze x", "Use Any", "Remove annotation and keep string as Int"],
         "String is not Int.",
         "Type conversion."),
        ("let a = 1\nlet a = 2 // redeclaration in same scope",
         "Rename second or use var and reassign; same-scope redeclaration errors",
         ["Freeze a", "Add semicolon", "Use global"],
         "Invalid redeclaration.",
         "Redeclaration."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "var-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L3 types & optionals
def l3(bank, lesson, pos):
    conversions = [("42", "42"), ("7", "7"), ("abc", "nil"), ("100", "100"),
                   ("3.5", "nil"), ("0", "0"), ("-5", "-5"), ("", "nil"),
                   ("2025", "2025")]
    for i, (text, out) in enumerate(conversions):
        bank.output(lesson, "optional-int-conversion",
                    f'let value = Int("{text}")\nprint(value ?? -1)',
                    out if out != "nil" else "-1",
                    sd(out if out != "nil" else "-1",
                       "nil" if out != "nil" else "0", "Error", text or "empty"),
                    "Int(String) returns Optional; ?? supplies default when nil.",
                    "Failable conversion.", diff(pos, i))
    optionals = [(5, "Optional(5)"), (None, "nil"), (0, "Optional(0)"),
                 (42, "Optional(42)"), (None, "nil"), (7, "Optional(7)"),
                 (100, "Optional(100)"), (None, "nil"), (3, "Optional(3)")]
    contexts = ["score", "bonus", "lives", "coins", "streak", "level",
                "points", "rank", "xp"]
    for i, (val, out) in enumerate(optionals):
        lit = "nil" if val is None else str(val)
        bank.output(lesson, "optional-print",
                    f"let {contexts[i]}: Int? = {lit}\nprint({contexts[i]})",
                    out, sd(out, str(val) if val is not None else "Optional(nil)",
                            "Error", "0"),
                    "Printing optional shows Optional(value) or nil.",
                    "Optional display.", diff(pos, i))
    coalesce = [(NAMES[i], None) if i % 2 else (NAMES[i], NAMES[i]) for i in range(9)]
    nick_vars = ["nickname", "displayName", "alias", "handle", "username",
                 "screenName", "profileName", "chatName", "accountName"]
    for i, (name, nick) in enumerate(coalesce):
        lit = "nil" if nick is None else f'"{nick}"'
        out = nick or "Guest"
        bank.output(lesson, "nil-coalescing",
                    f"let {nick_vars[i]}: String? = {lit}\n"
                    f'print({nick_vars[i]} ?? "Guest")', out,
                    sd(out, "Guest" if nick else name, "nil", "Error"),
                    "?? unwraps optional or uses default when nil.",
                    "Default value.", diff(pos, i))
    doubles = [(3, "3.0"), (7, "7.0"), (0, "0.0"), (12, "12.0"), (5, "5.0"),
               (100, "100.0"), (2, "2.0"), (9, "9.0"), (20, "20.0")]
    for i, (n, out) in enumerate(doubles):
        bank.output(lesson, "int-to-double",
                    f"let x = Double({n})\nprint(x)", out,
                    sd(out, str(n), f"{n}.5", "Error"),
                    "Double(Int) converts; printing Double shows decimal point.",
                    "Conversion display.", diff(pos, i))
    bools = [(True, True, "&&"), (True, False, "&&"), (False, True, "||"),
             (False, False, "||"), (True, False, "||"), (False, False, "&&"),
             (True, True, "||"), (False, True, "&&"), (True, True, "&&")]
    var_pairs = [("isMember", "hasCoupon"), ("isAdmin", "isOwner"),
                 ("hasStock", "hasCoupon"), ("loggedIn", "verified"),
                 ("isOpen", "isHoliday"), ("paid", "shipped"),
                 ("active", "trial"), ("ready", "approved"),
                 ("isPremium", "isTrial")]
    for i, (a, b, op) in enumerate(bools):
        va, vb = var_pairs[i]
        res = (a and b) if op == "&&" else (a or b)
        bank.output(lesson, "bool-logic",
                    f"let {va} = {str(a).lower()}\nlet {vb} = {str(b).lower()}\n"
                    f"print({va} {op} {vb})", str(res).lower(),
                    sd(str(res).lower(), str(not res).lower(), "1", "Error"),
                    f"{op} logic: result is {str(res).lower()}.",
                    "Truth table.", diff(pos, i))
    tuples = [(NAMES[i], 20 + i, CITIES[i]) for i in range(9)]
    for i, (name, age, city) in enumerate(tuples):
        bank.output(lesson, "tuple-labels",
                    f'let person = (name: "{name}", age: {age}, city: "{city}")\n'
                    'print("\\(person.name), \\(person.age)")',
                    f"{name}, {age}",
                    sd(f"{name}, {age}", f"{age}, {name}", name, city),
                    "Tuple elements accessed by label or index.",
                    "Tuple labels.", diff(pos, i))
    mc_rows = [
        ("Optional type syntax String? means...",
         "Either a String value or nil",
         ["String that may be empty", "Array of strings", "Weak string"],
         "Optionals model absence.", "Optional meaning."),
        ("nil can be assigned to which types?",
         "Only optional types",
         ["Any type", "Int only", "String only"],
         "Non-optional cannot be nil.", "Nil assignment."),
        ("Force unwrap value! does what if nil?",
         "Runtime crash",
         ["Returns default", "Returns nil", "Compile error"],
         "Force unwrap traps on nil.", "Force unwrap danger."),
        ("Int(\"abc\") returns?",
         "nil (Optional Int)",
         ["0", "Crash", "Error thrown"],
         "Failable initializer returns optional.", "Failable init."),
        ("Bool values in Swift?",
         "true and false only; integers are not booleans",
         ["1/0 as Bool", "yes/no", "Truthy numbers"],
         "No implicit truthiness.", "Strict Bool."),
        ("Character versus String?",
         "Character is single grapheme; String is collection of Characters",
         ["Identical", "Character is byte", "String is class"],
         "Distinct types.", "Character type."),
        ("Type alias syntax?",
         "typealias UserID = Int",
         ["alias UserID Int", "typedef Int UserID", "type UserID = Int"],
         "typealias creates alternate name.", "Alias syntax."),
        ("Any versus AnyObject?",
         "Any can hold any type including value types; AnyObject only class instances",
         ["Identical", "AnyObject holds structs", "Any holds only classes"],
         "Existential containers.", "Any types."),
        ("Optional chaining a?.b returns?",
         "Optional result; nil if a is nil",
         ["Crash if nil", "Non-optional always", "Bool"],
         "Chaining flattens optionals.", "Optional chain."),
    ]
    bank.facts(lesson, "type-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which declaration allows nickname for {name} to be absent (nil)?",
            "var nickname: String? = nil",
            ["var nickname: String = nil", "let nickname = nil as String",
             "var nickname: String! = missing"],
            "Optional String? can hold nil.", "Optional declaration.",
            diff(pos, i)))
    bank.facts(lesson, "type-choice", choice)
    scenarios = [
        ("User may not have middle name. Type?",
         "String? optional",
         ["String empty sentinel always", "String! force unwrap",
          "Any"],
         "Optional models absence honestly.", "Optional field.", 1),
        ("Parsing Int from text field. Safe approach?",
         "guard let value = Int(text) else { show error; return }",
         ["Int(text)! force unwrap", "Int(text) ?? crash", "Assume valid"],
         "Failable conversion guarded.", "Guard conversion.", 2),
        ("Default display name when nickname nil. Idiom?",
         'nickname ?? "Guest"',
         ["nickname! ", "nickname as String", "String(nickname)"],
         "Nil coalescing default.", "Default value.", 1),
        ("API field sometimes missing in JSON. Model?",
         "Optional property in Codable struct",
         ["Non-optional with force unwrap", "Any dictionary",
          "String empty"],
         "Optional decoding handles missing/null.", "Optional Codable.", 2),
        ("Bool condition from Int flag 1/0. Conversion?",
         "flag == 1 explicit comparison",
         ["if flag (Int as Bool)", "Bool(flag) from Int",
          "flag!"],
         "No implicit Int-to-Bool.", "Explicit compare.", 2),
        ("Money amount type choice?",
         "Decimal for precise currency, not Double",
         ["Double always", "Int cents only never", "String"],
         "Decimal avoids binary float errors.", "Decimal money.", 3),
        ("Identifier type safety (UserID vs OrderID). Technique?",
         "Wrapper struct / typealias at minimum; struct prevents mixing",
         ["Int everywhere", "String everywhere", "Any"],
         "Distinct types prevent mixups.", "Type safety.", 3),
        ("Optional Bool three-state logic caution?",
         "Bool? has true/false/nil; handle all cases explicitly",
         ["Treat nil as false silently always", "Force unwrap",
          "Compare with 1"],
         "Three states need handling.", "Optional Bool.", 3),
        ("Force unwrap in production code. Guidance?",
         "Avoid; use guard let / ?? / optional chaining unless invariant proven",
         ["Use everywhere", "Faster always", "Required for optionals"],
         "Force unwrap crashes on nil.", "Avoid force unwrap.", 2),
    ]
    bank.scenarios(lesson, "type-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("String? can hold nil.", True, "Optional type.", "Optional."),
        ("Non-optional Int can be nil.", False, "Only optionals.", "Nil rule."),
        ("Force unwrapping nil crashes.", True, "Runtime trap.", "Force unwrap."),
        ("Int(\"42\") returns Optional(42).", True, "Failable init.", "Conversion."),
        ("1 can be used as Bool condition.", False, "Strict Bool.", "Bool."),
        ("?? provides default for nil optional.", True, "Nil coalescing.", "Default."),
        ("Printing Optional(5) shows Optional(5).", True,
         "Optional display.", "Print optional."),
        ("Double(3) prints 3.0.", True, "Decimal point shown.", "Double print."),
        ("Tuples can have labels.", True, "Named elements.", "Tuples."),
    ]
    bank.truths(lesson, "type-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("let nickname: String = nil",
         "Declare optional: let nickname: String? = nil",
         ["Freeze nickname", "Use empty string as nil type", "debugPrint"],
         "Non-optional cannot hold nil.",
         "Optional declaration."),
        ("let value = Int(text)!\nprint(value) // crashes on invalid text",
         "Guard let with else handling invalid input",
         ["Add ?? crash", "Freeze text", "Use Double"],
         "Force unwrap failable conversion.",
         "Force unwrap."),
        ("if score { print(\"pass\") } // score is Int",
         "Compare explicitly: if score > 0",
         ["Freeze score", "Use Bool(score)", "debugPrint"],
         "Int is not Bool condition.",
         "Strict Bool."),
        ("let price: Double = 9.99 // money rounding issues",
         "Use Decimal for currency calculations",
         ["Freeze price", "String price", "Int price truncating cents"],
         "Binary floating point inexact for money.",
         "Decimal money."),
        ("var name: String? = \"Mina\"\nprint(name) // Optional(\"Mina\") in UI",
         "Unwrap with ?? or if let before display",
         ["debugPrint name", "Freeze name", "Force unwrap everywhere"],
         "Optional display leaks into UI.",
         "Unwrap for display."),
        ("let x = 5\nlet y: Double = x // type mismatch",
         "Convert explicitly: let y = Double(x)",
         ["Freeze x", "Use Any", "Remove annotation and keep Int as Double"],
         "No implicit numeric conversion.",
         "Explicit conversion."),
        ("nickname!.uppercased() // nickname may be nil",
         "Use optional chaining nickname?.uppercased() or guard let",
         ["Freeze nickname", "debugPrint", "Add ?? crash"],
         "Force unwrap crash risk.",
         "Optional chaining."),
        ("let flag: Bool? = nil\nif flag == true { } else { /* assumed false */ }",
         "Handle nil case explicitly; Bool? has three states",
         ["Force unwrap flag", "Freeze flag", "Compare with 1"],
         "Nil is neither true nor false.",
         "Three-state logic."),
        ("let id: Int = \"42\"",
         "Use Int literal 42 or Int(\"42\") ?? 0 conversion",
         ["Freeze id", "Any type", "String id as Int"],
         "String literal is not Int.",
         "Type mismatch."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "type-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L4 conditions & switch
def l4(bank, lesson, pos):
    cases = [(85, 80), (60, 80), (80, 80), (45, 50), (100, 90), (73, 75),
             (50, 50), (30, 40), (92, 85)]
    for i, (score, bar) in enumerate(cases):
        out = "Pass" if score >= bar else "Retry"
        bank.output(lesson, "if-else-basic",
                    f'let score = {score}\nif score >= {bar} {{\n'
                    '    print("Pass")\n} else {\n    print("Retry")\n}',
                    out, sd(out, "Retry" if out == "Pass" else "Pass",
                            "Error", "Nothing is printed"),
                    f"{score} >= {bar} is {str(score>=bar).lower()}.",
                    "Evaluate comparison.", diff(pos, i))
    grades = [95, 82, 71, 55, 88, 64, 90, 77, 40]
    for i, g in enumerate(grades):
        out = "A" if g >= 90 else "B" if g >= 80 else "C" if g >= 70 else "F"
        bank.output(lesson, "else-if-chain",
                    f'let grade = {g}\nif grade >= 90 {{\n    print("A")\n'
                    '} else if grade >= 80 {\n    print("B")\n'
                    '} else if grade >= 70 {\n    print("C")\n'
                    '} else {\n    print("F")\n}', out,
                    sd(out, *[x for x in "ABCF" if x != out]),
                    "Else-if chain tests top-down; first true wins.",
                    "First true branch.", diff(pos, i))
    days = [(1, "Mon"), (3, "Wed"), (5, "Fri"), (7, "Sun"), (2, "Tue"),
            (9, "Invalid"), (4, "Thu"), (6, "Sat"), (0, "Invalid")]
    for i, (day, out) in enumerate(days):
        bank.output(lesson, "switch-cases",
                    f"let day = {day}\nswitch day {{\n"
                    'case 1: print("Mon")\ncase 2: print("Tue")\n'
                    'case 3: print("Wed")\ncase 4: print("Thu")\n'
                    'case 5: print("Fri")\ncase 6: print("Sat")\n'
                    'case 7: print("Sun")\ndefault: print("Invalid")\n}',
                    out, sd(out, "Invalid" if out != "Invalid" else "Mon",
                            "MonTueWed", "Nothing is printed"),
                    "Switch matches case; no implicit fallthrough in Swift.",
                    "Matching case.", diff(pos, i))
    ranges_case = [5, 15, 25, 0, 10, 20, 30, 7, 99]
    for i, n in enumerate(ranges_case):
        out = "small" if 1 <= n <= 10 else "medium" if 11 <= n <= 20 else "large"
        bank.output(lesson, "switch-range",
                    f"let n = {n}\nswitch n {{\n"
                    'case 1...10: print("small")\n'
                    'case 11...20: print("medium")\n'
                    'default: print("large")\n}', out,
                    sd(out, *[x for x in ["small", "medium", "large"] if x != out]),
                    "Switch cases can be ranges; first matching range wins.",
                    "Range matching.", diff(pos, i))
    tern = [(17, 18), (21, 18), (18, 18), (12, 16), (65, 65), (40, 50),
            (9, 10), (100, 99), (0, 1)]
    for i, (age, limit) in enumerate(tern):
        out = "adult" if age >= limit else "minor"
        bank.output(lesson, "ternary-operator",
                    f'let age = {age}\nprint(age >= {limit} ? "adult" : "minor")',
                    out, sd(out, "minor" if out == "adult" else "adult",
                            "true", "Error"),
                    "Ternary picks first value if condition true, else second.",
                    "Condition ? yes : no.", diff(pos, i))
    wheres = [(10, True), (7, False), (20, True), (3, False), (100, True),
              (15, False), (50, True), (9, False), (30, True)]
    # where clause: even and > 5
    for i, (n, _flag) in enumerate(wheres):
        out = "big even" if n % 2 == 0 and n > 5 else "other"
        bank.output(lesson, "switch-where",
                    f"let n = {n}\nswitch n {{\n"
                    'case let x where x % 2 == 0 && x > 5: print("big even")\n'
                    'default: print("other")\n}', out,
                    sd(out, "other" if out == "big even" else "big even",
                       "Error", str(n)),
                    "Where clause adds condition to case pattern binding.",
                    "Pattern plus condition.", diff(pos, i))
    mc_rows = [
        ("Swift switch fallthrough behaviour?",
         "No implicit fallthrough; each case ends automatically (fallthrough keyword opts in)",
         ["Falls through like C", "Requires break always", "Repeats case"],
         "Cases do not fall through by default.", "No fallthrough."),
        ("Switch exhaustiveness requirement?",
         "Must cover all possibilities or have default",
         ["Default optional always", "Only enum switches exhaustive",
          "Compiler ignores"],
         "Exhaustive switch enforced.", "Exhaustiveness."),
        ("Multiple values in one case?",
         "case 1, 2, 3: comma-separated patterns",
         ["case 1 || 2:", "case 1...3 only", "Not allowed"],
         "Compound cases list patterns.", "Compound case."),
        ("Where clause in switch does what?",
         "Adds boolean condition to pattern match",
         ["Loops", "Defines variable", "Breaks"],
         "case let x where x > 0.", "Where condition."),
        ("if condition parentheses in Swift?",
         "Optional; braces required",
         ["Required parentheses, braces optional", "Both required",
          "Neither"],
         "if condition { } idiomatic.", "Syntax."),
        ("Guard statement purpose?",
         "Early exit if condition fails; unwrapped values available after",
         ["Loop", "Switch case", "Optional chaining"],
         "guard else must exit scope.", "Early exit."),
        ("Ternary operator syntax?",
         "condition ? valueIfTrue : valueIfFalse",
         ["condition ? value", "if condition value else", "condition => value"],
         "Three-part conditional.", "Ternary."),
        ("Logical operators in Swift?",
         "&&, ||, ! with short-circuit",
         ["and/or/not keywords", "& | only", "AND OR"],
         "Symbolic operators.", "Logic operators."),
        ("Pattern matching tuple in switch?",
         "case (0, 0): origin; case (_, 0): on x-axis etc.",
         ["Tuples cannot switch", "Only Int switch", "Default required per tuple"],
         "Tuple patterns match components.", "Tuple patterns."),
    ]
    bank.facts(lesson, "condition-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (score, bar) in enumerate(cases):
        choice.append((
            f"Which condition is true exactly when score {score} reaches bar {bar} inclusive?",
            f"score >= {bar}",
            [f"score > {bar}", f"score == {bar}", f"score <= {bar}"],
            ">= includes boundary.", "Inclusive bound.", diff(pos, i)))
    bank.facts(lesson, "condition-choice", choice)
    scenarios = [
        ("Mapping enum status to label. Best?",
         "Switch over enum, exhaustive without default so new cases flagged",
         ["If-else chain with default hiding new cases", "String compare",
          "Ternary nest"],
         "Exhaustive enum switch is safe.", "Enum switch.", 2),
        ("Guard clause validating input early. Style?",
         "guard isValid else { return } then main logic",
         ["Deep nested ifs", "Force unwrap", "Switch default"],
         "Guard flattens happy path.", "Early exit.", 2),
        ("Range-based grade bands. Best?",
         "Switch with range cases 90...100 etc.",
         ["Exact case per score", "Ternary nest", "Hash lookup"],
         "Range patterns clear.", "Range switch.", 2),
        ("Two-way label choice inline. Best?",
         "Ternary operator",
         ["Switch with default", "Guard", "Nested if assignment"],
         "Ternary for two options.", "Two-way choice.", 1),
        ("Discount for members with coupon. Condition?",
         "if isMember && hasCoupon",
         ["if isMember || hasCoupon", "if isMember = hasCoupon",
          "switch member"],
         "Both required &&.", "Both must hold.", 1),
        ("Optional binding in condition. Idiom?",
         "if let name = nickname { use name }",
         ["if nickname != nil { print(nickname!) } preferred",
          "Force unwrap", "Switch nil"],
         "If-let safely unwraps.", "Optional binding.", 2),
        ("Float equality check. Caution?",
         "Compare with tolerance: abs(a-b) < epsilon",
         ["== exact always", "=== fixes", "String compare"],
         "Floating point inexactness.", "Tolerance.", 3),
        ("Complex pattern with condition. Tool?",
         "Switch case with where clause",
         ["Nested ternary", "Guard only", "Hash"],
         "Where adds condition.", "Where clause.", 2),
        ("Boolean flag naming in condition readability?",
         "if isEnabled reads as assertion",
         ["if enabledFlag == true", "if flag1", "if bEnabled"],
         "Readable predicate names.", "Bool naming.", 1),
    ]
    bank.scenarios(lesson, "condition-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Swift switch cases fall through by default.", False,
         "No implicit fallthrough.", "Fallthrough."),
        ("Switch must be exhaustive.", True, "Default or all cases.", "Exhaustive."),
        ("Guard else block must exit scope.", True, "Return/throw/break.", "Guard."),
        ("Ternary has three parts.", True, "Condition ? a : b.", "Ternary."),
        ("if braces are required in Swift.", True, "Even single statement.", "Braces."),
        ("Where clause adds condition to case.", True, "Pattern guard.", "Where."),
        ("Range cases allowed in switch.", True, "1...10 pattern.", "Ranges."),
        ("&& short-circuits.", True, "Right side skipped if left false.", "Short-circuit."),
        ("Enum switch without default flags new cases at compile time.", True,
         "Exhaustiveness benefit.", "Enum safety."),
    ]
    bank.truths(lesson, "condition-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("switch day {\ncase 1: print(\"Mon\")\ncase 2: print(\"Tue\")\n} // missing default, day is Int",
         "Add default case for exhaustiveness",
         ["Add break", "Remove cases", "Freeze day"],
         "Int switch needs default.",
         "Exhaustiveness."),
        ("if score >= 80\n    print(\"Pass\")",
         "Add braces: if score >= 80 { print(\"Pass\") }",
         ["Add parentheses only", "Add semicolon", "Use switch"],
         "Braces required.",
         "Brace requirement."),
        ("if age > 18 { print(\"adult\") } // 18 should count",
         "Use >= 18 inclusive boundary",
         ["Use < 18", "Use == 18 only", "Remove condition"],
         "Off-by-one boundary.",
         "Boundary."),
        ("if grade >= 80 { print(\"B\") } else if grade >= 90 { print(\"A\") }",
         "Check >= 90 before >= 80",
         ["Swap labels", "Use == both", "Remove else"],
         "Broader condition swallows A.",
         "Band ordering."),
        ("guard isValid else { print(\"invalid\") } // continues after guard",
         "Guard else must exit: return/throw/break/continue",
         ["Add semicolon", "Freeze", "Use if"],
         "Guard else must transfer control out.",
         "Guard exit."),
        ("switch status {\ncase .paid: print(\"Paid\")\ndefault: print(\"Other\")\n} // new enum case hidden",
         "Remove default and handle all enum cases for compile-time safety",
         ["Add more defaults", "Freeze status", "String compare"],
         "Default hides new cases.",
         "Enum exhaustiveness."),
        ("if isMember = true { grant() }",
         "Use comparison isMember == true or just if isMember; = assigns",
         ["Use === assignment", "Remove if", "Freeze"],
         "Assignment in condition error / wrong logic.",
         "Assignment versus comparison."),
        ("let label = isActive ? \"Active\" // missing else",
         "Complete ternary: isActive ? \"Active\" : \"Inactive\"",
         ["Remove ?", "Add second ?", "Use ??"],
         "Ternary needs both branches.",
         "Incomplete ternary."),
        ("switch n {\ncase 1...10: print(\"small\")\ncase 5...15: print(\"medium\")\ndefault: print(\"large\")\n} // overlap confusion",
         "First matching case wins; make ranges non-overlapping for clarity",
         ["Add break", "Freeze n", "Remove default"],
         "Overlapping ranges: order matters.",
         "Range overlap."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "condition-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L5 loops & ranges
def l5(bank, lesson, pos):
    ranges = [(1, 3, "..."), (1, 3, "..<"), (0, 4, "..."), (2, 6, "..<"),
              (5, 8, "..."), (0, 3, "..<"), (3, 7, "..."), (1, 5, "..<"),
              (6, 9, "...")]
    for i, (a, b, dots) in enumerate(ranges):
        vals = list(range(a, b + 1)) if dots == "..." else list(range(a, b))
        out = "".join(map(str, vals))
        bank.output(lesson, "for-in-range",
                    f"for i in {a}{dots}{b} {{\n    print(i, terminator: \"\")\n}}",
                    out, sd(out, out[:-1], out[::-1],
                            "".join(str(x) for x in range(a, b + 1))),
                    "... includes upper bound; ..< excludes it.",
                    "Range bounds.", diff(pos, i))
    accum = [(1, 5), (1, 10), (2, 6), (0, 4), (3, 7), (1, 100), (5, 10),
             (1, 3), (10, 20)]
    for i, (a, b) in enumerate(accum):
        total = sum(range(a, b + 1))
        bank.output(lesson, "loop-accumulator",
                    f"var sum = 0\nfor i in {a}...{b} {{\n    sum += i\n}}\nprint(sum)",
                    total, nd(total),
                    f"Accumulator sums {a}...{b} = {total}.",
                    "Add each iteration.", diff(pos, i))
    strides = [(0, 10, 2), (1, 10, 3), (0, 9, 3), (5, 20, 5), (10, 0, -2),
               (0, 100, 25), (2, 12, 2), (1, 7, 2), (20, 5, -5)]
    for i, (a, b, step) in enumerate(strides):
        vals = []
        v = a
        if step > 0:
            while v < b:
                vals.append(v); v += step
        else:
            while v > b:
                vals.append(v); v += step
        out = ",".join(map(str, vals))
        bank.output(lesson, "stride-loop",
                    f"for i in stride(from: {a}, to: {b}, by: {step}) {{\n"
                    "    print(i, terminator: \",\")\n}",
                    out + ",", sd(out + ",", out,
                                  ",".join(map(str, vals + [b])) + ",",
                                  str(len(vals))),
                    "stride to: excludes endpoint; through: includes if landed.",
                    "Stride endpoint.", diff(pos, i))
    whiles = [(1, 3), (0, 4), (2, 5), (5, 5), (1, 1), (3, 6), (0, 2),
              (4, 7), (2, 2)]
    for i, (a, b) in enumerate(whiles):
        out = "".join(str(x) for x in range(a, b + 1))
        bank.output(lesson, "while-loop",
                    f"var i = {a}\nwhile i <= {b} {{\n"
                    "    print(i, terminator: \"\")\n    i += 1\n}",
                    out, sd(out, out + str(b + 1), out[1:],
                            "Nothing is printed"),
                    "While checks before each iteration; i increments toward exit.",
                    "Track counter.", diff(pos, i))
    each_data = [["red", "green", "blue"], ["swift", "sql", "html"],
                 ["cat", "dog"], ["one", "two", "three"],
                 ["Amina", "Omar"], ["x", "y", "z"], ["mon", "tue", "wed"],
                 ["small", "large"], ["north", "south", "east"]]
    for i, items in enumerate(each_data):
        lit = "[" + ", ".join(f'"{x}"' for x in items) + "]"
        out = "-".join(items) + "-"
        bank.output(lesson, "for-in-array",
                    f"for item in {lit} {{\n    print(item, terminator: \"-\")\n}}",
                    out, sd(out, out.rstrip("-"),
                            "-".join(reversed(items)) + "-", "".join(items)),
                    "For-in visits each element in order.",
                    "Element order.", diff(pos, i))
    enumerated = [[10, 20, 30], [5, 6], [100, 200, 300, 400], [7, 8, 9],
                  [1, 2], [50, 60, 70], [3, 3, 3], [9, 9], [4, 5, 6, 7]]
    for i, arr in enumerate(enumerated):
        out = ",".join(f"{idx}:{v}" for idx, v in enumerate(arr))
        bank.output(lesson, "enumerated-loop",
                    f"for (index, value) in {arr}.enumerated() {{\n"
                    "    print(\"\\(index):\\(value)\", terminator: \",\")\n}",
                    out + ",", sd(out + ",", out,
                                  ",".join(f"{v}:{idx}" for idx, v in enumerate(arr)) + ",",
                                  str(len(arr))),
                    "enumerated() yields (offset, element) pairs starting at 0.",
                    "Index plus value.", diff(pos, i))
    mc_rows = [
        ("Closed range 1...5 includes?",
         "1, 2, 3, 4, 5", ["1..4", "0..5", "5 only"],
         "... includes both ends.", "Closed range."),
        ("Half-open range 1..<5 includes?",
         "1, 2, 3, 4", ["1..5", "0..4", "5"],
         "..< excludes upper bound.", "Half-open."),
        ("repeat-while versus while?",
         "repeat-while body runs at least once before condition check",
         ["Identical", "while runs once always", "repeat-while for arrays"],
         "Body first, test after.", "Repeat while."),
        ("break in loop does what?",
         "Exits loop immediately",
         ["Skips iteration", "Restarts loop", "Exits function always"],
         "Break leaves loop; return leaves function.", "Exit loop."),
        ("continue in loop does what?",
         "Skips to next iteration",
         ["Exits loop", "Repeats same iteration", "Pauses"],
         "Continue skips remainder.", "Skip iteration."),
        ("Labeled break purpose?",
         "Break outer loop from inner loop using label: break outer",
         ["Name variable", "Comment", "Faster loop"],
         "Labels disambiguate nested loops.", "Labeled break."),
        ("for-in where clause example?",
         "for n in numbers where n % 2 == 0 { } filters iterations",
         ["Where defines variable", "Where breaks", "Invalid syntax"],
         "Where filters loop elements.", "Where filter."),
        ("stride through versus to?",
         "through includes endpoint if landed; to excludes endpoint",
         ["Identical", "to includes", "through excludes always"],
         "Endpoint inclusion differs.", "Stride endpoint."),
        ("Infinite loop risk in while?",
         "Condition never becomes false if counter not updated",
         ["While always terminates", "Break automatic", "Compiler prevents"],
         "Ensure progress toward exit.", "Progress."),
    ]
    bank.facts(lesson, "loop-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b, dots) in enumerate(ranges):
        vals = list(range(a, b + 1)) if dots == "..." else list(range(a, b))
        choice.append((
            f"Which loop prints {''.join(map(str, vals))} with no separators?",
            f"for i in {a}{dots}{b} {{ print(i, terminator: \"\") }}",
            [f"for i in {a}...{b} {{ print(i) }} with newlines",
             f"for i in {b}{dots}{a} {{ print(i, terminator: \"\") }}",
             f"while true {{ print({a}) }}"],
            "Range bounds and terminator control output.",
            "Bounds plus terminator.", diff(pos, i)))
    bank.facts(lesson, "loop-choice", choice)
    scenarios = [
        ("Iterating array elements. Idiomatic?",
         "for item in items { process(item) }",
         ["Manual index while loop always", "repeat-while index",
          "Stride over count"],
         "For-in expresses element iteration.", "For-in.", 1),
        ("Need index and element. Idiomatic?",
         "for (index, item) in items.enumerated()",
         ["Manual counter only", "items.indices always with subscript",
          "While index"],
         "enumerated provides both.", "Enumerated.", 1),
        ("Menu shows at least once, repeats while user continues. Loop?",
         "repeat { showMenu() } while userWantsContinue",
         ["for-in range", "while false", "stride"],
         "Repeat-while guarantees one run.", "At least once.", 2),
        ("Searching and stopping at first match. Tool?",
         "break when found, or first(where:) ",
         ["continue when found", "Return from program", "Scan all always"],
         "first(where:) expresses search.", "Early exit.", 1),
        ("Skipping invalid records. Tool?",
         "continue if invalid, or filter first",
         ["break on invalid", "return", "redo"],
         "Continue skips iteration.", "Skip record.", 1),
        ("Countdown 10 to 1. Idiomatic?",
         "for n in (1...10).reversed() or stride(from: 10, through: 1, by: -1)",
         ["for n in 10...1 (invalid range crash)", "while true",
          "1..<10"],
         "Reversed range / negative stride.", "Countdown.", 2),
        ("Processing huge sequence lazily. Approach?",
         "Lazy sequence / iterator, avoid materialising array",
         ["Array(sequence) all", "Sort first", "debugPrint"],
         "Lazy avoids memory blow-up.", "Lazy sequence.", 3),
        ("Nested grid coordinates. Idiomatic?",
         "for row in 0..<rows { for col in 0..<cols { } }",
         ["While true nested", "Goto", "Recursion only"],
         "Nested for-in ranges.", "Grid loops.", 2),
        ("Accumulating total. Idiomatic alternative?",
         "numbers.reduce(0, +)",
         ["Global total", "for-in with puts", "sort then add"],
         "Reduce aggregates.", "Aggregate.", 2),
    ]
    bank.scenarios(lesson, "loop-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("1...3 includes 3.", True, "Closed range.", "Closed."),
        ("1..<3 includes 3.", False, "Half-open excludes.", "Half-open."),
        ("repeat-while runs at least once.", True, "Body first.", "Repeat."),
        ("continue exits loop.", False, "Skips iteration.", "Continue."),
        ("break exits innermost loop.", True, "Label for outer.", "Break."),
        ("enumerated offsets start at 0.", True, "Zero-based.", "Enumerated."),
        ("10...1 is a valid countdown range.", False,
         "Closed range lower must be <= upper; crash/empty semantics — use reversed/stride.",
         "Countdown range."),
        ("for-in where clause filters elements.", True, "Where condition.", "Where."),
        ("stride to excludes endpoint.", True, "Through includes.", "Stride."),
    ]
    bank.truths(lesson, "loop-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("for i in 1..<5 { print(i) } // expected 5 included",
         "Use closed range 1...5",
         ["Use 1..<6 also works but closed clearer", "Add print(5)",
          "Freeze i"],
         "Half-open excludes endpoint.",
         "Range bounds."),
        ("var i = 0\nwhile i < 3 {\n    print(i)\n} // infinite",
         "Increment i inside loop",
         ["Change < to <=", "Add break after print runs once", "Use repeat"],
         "Counter never advances.",
         "Missing update."),
        ("for n in 10...1 { print(n) } // crash",
         "Use (1...10).reversed() or stride(from: 10, through: 1, by: -1)",
         ["Use 10..<1", "Freeze n", "Add break"],
         "Invalid closed range order.",
         "Countdown range."),
        ("for item in items {\n    if item.isInvalid { break }\n    process(item)\n} // wanted skip",
         "Use continue to skip invalid, break stops all",
         ["Use return", "Remove check", "Freeze items"],
         "Break versus continue.",
         "Skip versus stop."),
        ("for i in 0...items.count { print(items[i]) } // out of bounds",
         "Use 0..<items.count or for item in items",
         ["Use 0...count-1 is fix but half-open clearer", "Freeze items",
          "Add break"],
         "Closed range includes count index.",
         "Off-by-one."),
        ("while line = readLine() { process(line) } // line optional handling",
         "while let line = readLine() unwraps each iteration",
         ["Force unwrap line!", "Freeze line", "Use repeat"],
         "Optional binding in while-let.",
         "While-let."),
        ("for (index, item) in items.enumerated() { print(item, index) } // order confusion",
         "enumerated yields (offset, element); name accordingly",
         ["Freeze items", "Use stride", "Remove index"],
         "Tuple order offset first.",
         "Enumerated order."),
        ("outer: for row in rows {\n    for col in cols {\n        break\n    }\n} // only breaks inner",
         "Use break outer to exit labeled outer loop",
         ["Add second break", "Return always", "Freeze"],
         "Labeled break needed.",
         "Nested break."),
        ("for i in stride(from: 0, to: 10, by: 2) { print(i) } // expected 10 included",
         "Use through: 10 to include endpoint",
         ["Use to: 11 also works", "Add print(10)", "Freeze i"],
         "Stride to excludes endpoint.",
         "Stride endpoint."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "loop-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L7 functions (pos 5)
def l7(bank, lesson, pos):
    data = [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8),
            (15, 2), (8, 7)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "func-return",
                    f"func add(_ x: Int, _ y: Int) -> Int {{\n"
                    f"    return x + y\n}}\nprint(add({a}, {b}))",
                    a + b, nd(a + b),
                    "Function returns sum; underscore omits argument labels.",
                    "Return value.", diff(pos, i))
    labels = [(NAMES[i], CITIES[i]) for i in range(9)]
    for i, (name, city) in enumerate(labels):
        bank.output(lesson, "func-argument-labels",
                    "func greet(name: String, from city: String) -> String {\n"
                    '    return "Hi \\(name) from \\(city)"\n}\n'
                    f'print(greet(name: "{name}", from: "{city}"))',
                    f"Hi {name} from {city}",
                    sd(f"Hi {name} from {city}", f"Hi {city} from {name}",
                       name, "Error"),
                    "External label 'from' differs from internal parameter 'city'.",
                    "Argument labels.", diff(pos, i))
    defaults = [(NAMES[i], None if i % 2 == 0 else "Dr") for i in range(9)]
    for i, (name, title) in enumerate(defaults):
        call = f'greet(name: "{name}")' if title is None else \
            f'greet(name: "{name}", title: "{title}")'
        out = f"{title or 'Hello'}, {name}"
        bank.output(lesson, "func-default-params",
                    'func greet(name: String, title: String = "Hello") -> String {\n'
                    '    return "\\(title), \\(name)"\n}\n'
                    f"print({call})", out,
                    sd(out, f"Hello, {name}" if title else f"Hi, {name}",
                       f"{name}, {title or 'Hello'}", "Error"),
                    "Default parameter used when argument omitted.",
                    "Default value.", diff(pos, i))
    variadic = [[1, 2, 3], [10, 20], [5, 5, 5, 5], [100], [7, 8, 9, 10],
                [3, 3], [50, 25, 25], [1, 1, 1, 1, 1], [40, 2]]
    for i, nums in enumerate(variadic):
        bank.output(lesson, "func-variadic",
                    "func total(_ numbers: Int...) -> Int {\n"
                    "    return numbers.reduce(0, +)\n}\n"
                    f"print(total({', '.join(map(str, nums))}))",
                    sum(nums), nd(sum(nums)),
                    "Variadic parameter collects arguments as array.",
                    "Variadic array.", diff(pos, i))
    inouts = [(5, 10), (1, 99), (7, 7), (0, 1), (42, 3), (9, 9), (12, 8),
              (100, 1), (6, 14)]
    for i, (a, b) in enumerate(inouts):
        bank.output(lesson, "func-inout-swap",
                    "func swapValues(_ a: inout Int, _ b: inout Int) {\n"
                    "    let temp = a\n    a = b\n    b = temp\n}\n"
                    f"var x = {a}\nvar y = {b}\nswapValues(&x, &y)\n"
                    'print("\\(x),\\(y)")',
                    f"{b},{a}",
                    sd(f"{b},{a}", f"{a},{b}", f"{b},{b}", f"{a},{a}"),
                    "inout parameters modify caller variables; & marks inout argument.",
                    "Inout mutation.", diff(pos, i))
    closures = [(3, 2), (5, 4), (10, 1), (7, 7), (2, 9), (6, 3), (8, 5),
                (4, 4), (11, 6)]
    for i, (a, b) in enumerate(closures):
        bank.output(lesson, "closure-expression",
                    f"let multiply: (Int, Int) -> Int = {{ x, y in x * y }}\n"
                    f"print(multiply({a}, {b}))",
                    a * b, nd(a * b),
                    "Closure assigned to constant with function type.",
                    "Closure call.", diff(pos, i))
    mc_rows = [
        ("Argument label versus parameter name?",
         "External label used at call site; internal name used in body",
         ["Identical always", "Label is type", "Parameter is label"],
         "func greet(from city: String) — from is label, city internal.",
         "Labels."),
        ("Underscore _ before parameter means?",
         "No argument label at call site",
         ["Private parameter", "Optional parameter", "Variadic"],
         "add(_ x: Int) called as add(1).", "No label."),
        ("Implicit return in function?",
         "Single-expression function can omit return",
         ["All functions omit return", "Return forbidden",
          "First expression returned"],
         "func double(_ x: Int) -> Int { x * 2 }.", "Implicit return."),
        ("inout parameter purpose?",
         "Modify caller variable; argument passed with &",
         ["Optional parameter", "Variadic", "Escaping closure"],
         "Copy-in copy-out semantics.", "Inout."),
        ("Variadic parameter syntax?",
         "numbers: Int... collects as [Int]",
         ["numbers: [Int]... ", "...numbers", "numbers: Int*"],
         "Three dots after type.", "Variadic."),
        ("Function type (Int, Int) -> Int means?",
         "Function taking two Ints returning Int; functions are first-class values",
         ["Tuple", "Array", "Protocol"],
         "Functions can be stored/passed.", "Function type."),
        ("Escaping closure @escaping means?",
         "Closure may outlive function call (stored/async)",
         ["Closure throws", "Closure is optional", "Closure captures weakly"],
         "Stored closures need @escaping.", "Escaping."),
        ("Overloading functions by argument labels?",
         "Allowed: same base name different labels/types distinguishes",
         ["Forbidden", "Only return type differs", "Labels ignored"],
         "Full name includes labels.", "Overloading."),
        ("Default parameter placement?",
         "Defaults allow omission; typically after required parameters",
         ["Defaults first always", "No defaults in Swift", "Defaults are inout"],
         "Omittable arguments.", "Defaults."),
    ]
    bank.facts(lesson, "func-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(data):
        choice.append((
            f"Which function correctly returns product so product({a}, {b}) == {a*b}?",
            "func product(_ x: Int, _ y: Int) -> Int { x * y }",
            ["func product(_ x: Int, _ y: Int) { print(x * y) }",
             "def product(x, y) -> Int { x * y }",
             "func product(x, y) -> Int { return x * y } without types"],
            "Typed parameters, implicit return, no labels.",
            "Function signature.", diff(pos, i)))
    bank.facts(lesson, "func-choice", choice)
    scenarios = [
        ("Helper computes discount used in three places. Design?",
         "One function returning discounted price",
         ["Copy-paste formula", "Function that prints price",
          "Global variable"],
         "Single definition returning value.", "DRY function.", 1),
        ("API readability at call site. Design?",
         "Argument labels forming phrase: move(from:to:)",
         ["Underscore all labels", "Positional booleans",
          "Abbreviated names"],
         "Swift labels read like sentence.", "Readable labels.", 2),
        ("Callback stored for later async completion. Annotation?",
         "@escaping closure parameter",
         ["@inout closure", "Variadic closure", "No annotation needed always"],
         "Stored closures escape.", "Escaping closure.", 3),
        ("Function modifies caller counter. Options?",
         "Return new value preferred; inout when mutation intended",
         ["Global counter", "Force unwrap", "Static variable"],
         "Return values clearer than inout.", "Return versus inout.", 2),
        ("Many optional settings. Design?",
         "Default parameters or configuration struct",
         ["Ten positional booleans", "Global config", "Any dictionary"],
         "Defaults/config clarify.", "Configuration.", 2),
        ("Pure calculation hard to test due to Date() inside. Fix?",
         "Pass date/clock as parameter with default",
         ["Mock Date globally", "Sleep", "Skip tests"],
         "Inject time dependency.", "Inject clock.", 3),
        ("Closure capturing self in class causing retain cycle. Fix?",
         "[weak self] capture list with guard let self",
         ["Force unwrap self", "Static self", "Remove closure"],
         "Weak capture breaks cycle.", "Weak self.", 3),
        ("Overloaded functions confusion. Guidance?",
         "Distinct labels/types; avoid differing only by return type",
         ["Same signature different return only", "Rename randomly",
          "Global functions"],
         "Return-only overload ambiguous.", "Overload clarity.", 3),
        ("Recursive tree walk deep data. Caution?",
         "Stack overflow risk; consider iteration for very deep structures",
         ["Tail call optimised guaranteed", "Recursion unlimited",
          "Use print"],
         "No guaranteed TCO in Swift.", "Stack limits.", 3),
    ]
    bank.scenarios(lesson, "func-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Argument labels are part of function name.", True,
         "move(from:to:) full name.", "Labels."),
        ("Underscore omits argument label.", True, "No label call.", "Underscore."),
        ("Single-expression functions can omit return.", True,
         "Implicit return.", "Implicit."),
        ("inout arguments use & at call site.", True, "Ampersand marker.", "Inout."),
        ("Closures capture variables from enclosing scope.", True,
         "Capture semantics.", "Capture."),
        ("Functions are first-class values.", True, "Store/pass functions.", "First-class."),
        ("Default parameters can be omitted at call.", True, "Defaults.", "Omission."),
        ("@escaping needed for stored closures.", True, "Outlives call.", "Escaping."),
        ("Variadic parameter is array inside function.", True,
         "Collected as array.", "Variadic."),
    ]
    bank.truths(lesson, "func-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("func add(_ x: Int, _ y: Int) -> Int {\n    print(x + y)\n}\nlet result = add(2, 3)",
         "Return value: return x + y; print does not satisfy return type",
         ["Remove return type and keep result", "Freeze result", "debugPrint"],
         "Missing return / type mismatch.",
         "Return value."),
        ("func greet(name: String) { print(name) }\ngreet(\"Mina\")",
         "Call with label: greet(name: \"Mina\") or declare _ name",
         ["Add semicolon", "Capitalise greet", "Freeze"],
         "Missing argument label.",
         "Argument label."),
        ("func increment(_ x: inout Int) { x += 1 }\nvar n = 5\nincrement(n)",
         "Pass inout with &: increment(&n)",
         ["Freeze n", "Use let n", "debugPrint"],
         "Inout marker required.",
         "Inout ampersand."),
        ("func total(_ numbers: Int...) -> Int { numbers.reduce(0, +) }\nprint(total([1, 2, 3]))",
         "Call total(1, 2, 3) variadic, or change parameter to [Int]",
         ["Freeze numbers", "Add label", "debugPrint"],
         "Variadic expects separate arguments.",
         "Variadic call."),
        ("class Loader {\n    var onComplete: (() -> Void)?\n    func load(completion: () -> Void) {\n        onComplete = completion\n    }\n}",
         "Mark completion @escaping since stored",
         ["Freeze completion", "Remove storage", "Use inout"],
         "Escaping closure annotation required.",
         "Escaping."),
        ("func fact(_ n: Int) -> Int { n * fact(n - 1) }\nprint(fact(3))",
         "Add base case: if n <= 1 { return 1 }",
         ["Call fact(0)", "Add print", "Freeze"],
         "Infinite recursion.",
         "Base case."),
        ("let closure = { print(self.name) } inside class stored property // retain cycle risk",
         "Use [weak self] capture and guard let self",
         ["Force unwrap self", "Static self", "Remove closure"],
         "Strong capture cycle.",
         "Weak capture."),
        ("func price(amount: Double, currency: String = \"USD\") {}\nprice(currency: \"EUR\", amount: 10) // order",
         "Arguments must be in declaration order: price(amount: 10, currency: \"EUR\")",
         ["Labels allow any order in Swift", "Freeze", "Remove labels"],
         "Swift argument order matters unlike some languages.",
         "Argument order."),
        ("func double(_ x: Int) -> Int { x * 2 }\nprint(double) // expected result",
         "Call function: print(double(21)) — bare name is function value",
         ["Freeze double", "debugPrint", "Add label"],
         "Function value versus call.",
         "Call syntax."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "func-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L8 arrays & dictionaries
def l8(bank, lesson, pos):
    arrays = [[4, 7, 9], [10, 20, 30, 40], [5, 3, 8], [100, 200],
              [1, 2, 3, 4, 5], [9, 9, 9], [7, 14, 21, 28], [3, 6, 9, 12],
              [50, 40, 30]]
    for i, arr in enumerate(arrays):
        idx = i % len(arr)
        bank.output(lesson, "array-index",
                    f"let scores = {arr}\nprint(scores[{idx}])", arr[idx],
                    nd(arr[idx]),
                    f"Indexes start at 0; index {idx} holds {arr[idx]}.",
                    "Zero-based index.", diff(pos, i))
    appends = [([1, 2], 3), ([5], 9), ([], 7), ([10, 20, 30], 40),
               ([3, 3], 3), ([8, 6], 4), ([1], 2), ([9, 8, 7], 6),
               ([2, 4, 6], 8)]
    for i, (arr, extra) in enumerate(appends):
        out = insp(arr + [extra])
        bank.output(lesson, "array-append",
                    f"var a = {arr}\na.append({extra})\nprint(a)", out,
                    sd(out, insp(arr), insp([extra] + arr),
                       insp((arr + [extra])[::-1])),
                    "append adds element at end; print shows array literal form.",
                    "Append at end.", diff(pos, i))
    maps = [([1, 2, 3], 2), ([5, 10], 3), ([2, 4, 6], 10), ([1, 1, 1], 5),
            ([3, 7], 4), ([10, 20, 30], 2), ([4, 9], 1), ([6, 6, 6], 6),
            ([2, 3, 5, 7], 3)]
    for i, (arr, mult) in enumerate(maps):
        out = insp([x * mult for x in arr])
        bank.output(lesson, "array-map",
                    f"let result = {arr}.map {{ $0 * {mult} }}\nprint(result)",
                    out, sd(out, insp(arr), insp([x + mult for x in arr]),
                            str(sum(arr) * mult)),
                    "map transforms each element; $0 is shorthand argument.",
                    "Transform each.", diff(pos, i))
    filters = [[1, 2, 3, 4, 5, 6], [10, 15, 20, 25], [3, 6, 9, 12],
               [1, 3, 5, 7], [8, 9, 10, 11, 12], [100, 50, 25],
               [2, 4, 6, 8], [13, 14, 15, 16], [5, 10, 15, 20, 25]]
    for i, arr in enumerate(filters):
        evens = [x for x in arr if x % 2 == 0]
        bank.output(lesson, "array-filter",
                    f"let result = {arr}.filter {{ $0 % 2 == 0 }}\nprint(result)",
                    insp(evens),
                    sd(insp(evens), insp([x for x in arr if x % 2]),
                       insp(arr), str(len(evens))),
                    "filter keeps elements where closure returns true.",
                    "Keep matching.", diff(pos, i))
    reduces = [([1, 2, 3, 4], 0), ([10, 20, 30], 5), ([5, 5, 5], 0),
               ([100, 200], 50), ([2, 3, 4], 1), ([7, 8, 9], 0),
               ([1, 1, 1, 1], 10), ([40, 2], 8), ([6, 7], 100)]
    for i, (arr, init) in enumerate(reduces):
        total = init + sum(arr)
        bank.output(lesson, "array-reduce",
                    f"print({arr}.reduce({init}, +))", total, nd(total),
                    f"reduce folds with initial {init}, totalling {total}.",
                    "Fold accumulator.", diff(pos, i))
    dicts = [(NAMES[i], 90 - i) for i in range(9)]
    for i, (name, score) in enumerate(dicts):
        bank.output(lesson, "dict-access-default",
                    f'let scores = ["{name}": {score}]\n'
                    f'print(scores["{name}"] ?? 0)', score, nd(score),
                    "Dictionary subscript returns optional; ?? supplies default.",
                    "Optional lookup.", diff(pos, i))
    mc_rows = [
        ("Array type syntax [Int] means?",
         "Array of Int elements",
         ["Dictionary", "Set", "Tuple"],
         "Shorthand for Array<Int>.", "Array type."),
        ("Dictionary subscript returns?",
         "Optional value (nil if key missing)",
         ["Value or crash", "Default 0", "Bool"],
         "Missing key gives nil.", "Optional lookup."),
        ("append versus insert(at:)?",
         "append adds at end; insert places at index shifting others",
         ["Identical", "insert appends", "append inserts at 0"],
         "Insertion position differs.", "Append versus insert."),
        ("first / last properties return?",
         "Optional element (nil if empty)",
         ["Element or crash", "Index", "Count"],
         "Safe access to ends.", "Optional ends."),
        ("sorted() versus sort()?",
         "sorted returns new array; sort mutates var array in place",
         ["Identical", "sort returns new", "sorted mutates"],
         "Naming: -ed returns copy.", "Copy versus mutate."),
        ("Array value semantics?",
         "Assignment copies array (copy-on-write); mutating copy does not affect original",
         ["Reference sharing", "Class semantics", "Pointer"],
         "Value type collection.", "Value semantics."),
        ("contains(where:) versus contains(element)?",
         "Predicate version for conditions; element version needs Equatable",
         ["Identical", "Element version for closures", "Neither exists"],
         "Membership testing variants.", "Contains."),
        ("removeAll / remove(at:) behaviour?",
         "remove(at:) removes and returns element, shifting; index must be valid",
         ["Returns nil if invalid", "Keeps capacity always visible",
          "Sorts array"],
         "Removal shifts elements.", "Removal."),
        ("Empty array literal type inference?",
         "Needs annotation/context: var scores: [Int] = []",
         ["Infers [Any] always", "Error always", "String array"],
         "Empty literal ambiguous.", "Annotate empty."),
    ]
    bank.facts(lesson, "collection-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, arr in enumerate(arrays):
        choice.append((
            f"Given let a = {arr}, which expression safely gives first element or 0 if empty?",
            "a.first ?? 0",
            ["a[0] always safe", "a.first! ", "a.last ?? 0 gives first"],
            "first is optional; ?? defaults.", "Safe first.", diff(pos, i)))
    bank.facts(lesson, "collection-choice", choice)
    scenarios = [
        ("Highest score in list. Idiomatic?",
         "scores.max() ?? 0",
         ["scores.sorted().last! force unwrap", "scores.count",
          "scores.reduce"],
         "max returns optional.", "Maximum.", 1),
        ("Transforming prices with tax. Best?",
         "prices.map { $0 * 1.2 }",
         ["for loop append only", "filter", "sorted"],
         "Map transforms.", "Transform.", 1),
        ("Keeping active users. Best?",
         "users.filter { $0.isActive }",
         ["users.map { $0.isActive }", "users.sorted", "users.count"],
         "Filter selects.", "Filter.", 1),
        ("Total of amounts. Best?",
         "amounts.reduce(0, +)",
         ["amounts.map(+)", "amounts.count", "amounts.joined()"],
         "Reduce aggregates.", "Aggregate.", 1),
        ("Checking membership. Idiomatic?",
         "items.contains(target)",
         ["items.firstIndex(of: target) != nil only way", "items == target",
          "items.count(target)"],
         "Contains membership.", "Membership.", 1),
        ("Safe index access avoiding crash. Approach?",
         "Check indices.contains(i) or use first(where:) / optional subscript extension",
         ["Force subscript", "Try catch subscript", "Sort first"],
         "Array subscript crashes out of bounds.", "Safe access.", 2),
        ("Sorting strings case-insensitively. Approach?",
         "sorted { $0.lowercased() < $1.lowercased() }",
         ["sorted() ASCII order", "reversed sorted", "shuffle"],
         "Custom comparator.", "Case-insensitive sort.", 2),
        ("Removing duplicates preserving order. Approach?",
         "Seen-set filter or NSOrderedSet; Set alone loses order",
         ["Set(array) preserves order", "sorted uniq", "compactMap"],
         "Order-preserving dedup needs seen set.", "Dedup order.", 3),
        ("Dictionary value update with default. Idiom?",
         "counts[word, default: 0] += 1",
         ["counts[word]! += 1", "counts[word] = counts[word] + 1 crash",
          "Global counter"],
         "Default subscript for counters.", "Counter idiom.", 2),
    ]
    bank.scenarios(lesson, "collection-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Array indexes start at 0.", True, "Zero-based.", "Indexing."),
        ("Dictionary subscript returns optional.", True, "Nil if missing.", "Lookup."),
        ("append mutates var array.", True, "In-place append.", "Append."),
        ("sorted() mutates original.", False, "Returns new; sort mutates.", "Sorted."),
        ("first returns optional.", True, "Nil if empty.", "First."),
        ("Arrays are value types.", True, "Copy semantics.", "Value type."),
        ("Out-of-bounds subscript returns nil.", False,
         "It crashes; dictionary returns nil.", "Crash."),
        ("map transforms elements.", True, "New array.", "Map."),
        ("filter keeps matching elements.", True, "Predicate filter.", "Filter."),
    ]
    bank.truths(lesson, "collection-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("let a = [10, 20, 30]\nprint(a[3]) // crash",
         "Use a[2] or a.last; index 3 out of bounds crashes",
         ["Add element silently", "Use a[-1]", "Freeze a"],
         "Array subscript traps out of bounds.",
         "Off-by-one crash."),
        ("let scores = [1, 2]\nscores.append(3)",
         "Declare var scores for mutation",
         ["Freeze scores", "Use let append", "debugPrint"],
         "Constant array immutable.",
         "Constant collection."),
        ("var a = [3, 1, 2]\na.sorted()\nprint(a.first ?? 0) // expected 1",
         "Assign a = a.sorted() or use a.sort() in place",
         ["Freeze a", "Use reversed", "debugPrint"],
         "sorted returns new array.",
         "Ignored return."),
        ("let dict = [\"a\": 1]\nprint(dict[\"b\"]!) // crash",
         "Use dict[\"b\"] ?? default or if let binding",
         ["Freeze dict", "Add key silently", "debugPrint"],
         "Force unwrap missing key nil.",
         "Force unwrap."),
        ("var a = [1, 2, 3]\nvar b = a\nb.append(4)\nprint(a.count) // teammate expects 4",
         "No bug: arrays are values, a.count stays 3",
         ["Arrays share reference", "Count is 4", "Crash"],
         "Value semantics copy.",
         "Value copy."),
        ("names.sorted() // capitalised sort before lowercase unexpectedly",
         "Sort with lowercased comparator for case-insensitive order",
         ["Reverse sort", "Shuffle", "Freeze names"],
         "Lexicographic ASCII ordering.",
         "Case-sensitive sort."),
        ("let index = items.firstIndex(of: target)!\nprint(items[index + 1]) // crash if missing/last",
         "Guard index existence and bounds before subscript",
         ["Freeze items", "Use contains only", "debugPrint"],
         "Force unwrap plus bounds.",
         "Safe index."),
        ("var counts: [String: Int] = [:]\ncounts[word]! += 1 // crash first time",
         "Use counts[word, default: 0] += 1",
         ["Freeze counts", "Initialise every word", "debugPrint"],
         "Missing key optional force unwrap.",
         "Counter default."),
        ("print(scores[\"Ali\"]) // Optional(95) in UI",
         "Unwrap with ?? 0 or if let before display",
         ["debugPrint", "Freeze scores", "Force unwrap everywhere"],
         "Optional display leak.",
         "Unwrap display."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "collection-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L9 dictionaries & sets
def l9(bank, lesson, pos):
    dicts = [({"Ali": 95, "Sara": 98}, "Ali"), ({"Mina": 80, "Omar": 85}, "Omar"),
             ({"Liam": 70, "Emma": 75}, "Liam"), ({"Nour": 88, "Yusuf": 92}, "Yusuf"),
             ({"Karim": 60, "Layla": 65}, "Karim"), ({"Noah": 99, "Hana": 97}, "Hana"),
             ({"Adam": 55, "Sara": 58}, "Adam"), ({"Omar": 77, "Mina": 79}, "Mina"),
             ({"Emma": 84, "Liam": 86}, "Emma")]
    for i, (d, key) in enumerate(dicts):
        lit = "[" + ", ".join(f'"{k}": {v}' for k, v in d.items()) + "]"
        bank.output(lesson, "dict-lookup-default",
                    f'let scores = {lit}\nprint(scores["{key}"] ?? 0)',
                    d[key], nd(d[key]),
                    "Dictionary lookup returns optional; ?? defaults.",
                    "Lookup value.", diff(pos, i))
    sets_data = [["ios", "swift", "ios"], ["a", "b", "a", "c"],
                 ["red", "red", "blue"], ["x", "y", "z", "x"],
                 ["one", "one", "one"], ["cat", "dog", "cat", "bird"],
                 ["m", "n", "m", "n"], ["p", "q", "r", "s", "p"],
                 ["swift", "kotlin", "swift"]]
    for i, items in enumerate(sets_data):
        uniq = sorted(set(items))
        lit = "[" + ", ".join(f'"{x}"' for x in items) + "]"
        bank.output(lesson, "set-dedup-count",
                    f"let tags: Set<String> = {lit}\nprint(tags.count)",
                    len(uniq), nd(len(uniq)),
                    "Sets store unique values; duplicates removed.",
                    "Unique count.", diff(pos, i))
    set_ops = [({1, 2, 3}, {3, 4}, "union"), ({1, 2, 3}, {2, 3, 4}, "intersection"),
               ({1, 2, 3, 4}, {2, 4}, "subtracting"), ({1, 2}, {2, 3}, "symmetricDifference"),
               ({5, 6}, {6, 7, 8}, "union"), ({10, 20, 30}, {20, 40}, "intersection"),
               ({1, 3, 5}, {3}, "subtracting"), ({7, 8}, {8, 9}, "symmetricDifference"),
               ({2, 4, 6}, {4, 8}, "union")]
    for i, (a, b, op) in enumerate(set_ops):
        result = {"union": a | b, "intersection": a & b,
                  "subtracting": a - b,
                  "symmetricDifference": a ^ b}[op]
        out = insp(sorted(result))
        bank.output(lesson, "set-operations",
                    f"let a: Set<Int> = {insp(sorted(a))}\n"
                    f"let b: Set<Int> = {insp(sorted(b))}\n"
                    f"print(a.{op}(b).sorted())", out,
                    sd(out, insp(sorted(a)), insp(sorted(b)),
                       insp(sorted(result, reverse=True))),
                    f"Set {op} operation; sorted for deterministic output.",
                    "Set algebra.", diff(pos, i))
    sorted_keys = [{"banana": 2, "apple": 1, "cherry": 3},
                   {"zebra": 1, "yak": 2}, {"m": 3, "a": 1, "z": 26},
                   {"dog": 4, "cat": 3, "bird": 2}, {"x": 1, "w": 2, "v": 3},
                   {"red": 1, "green": 2, "blue": 3}, {"one": 1, "two": 2},
                   {"kiwi": 5, "apple": 5, "mango": 5},
                   {"b": 2, "a": 1, "c": 3}]
    for i, d in enumerate(sorted_keys):
        lit = "[" + ", ".join(f'"{k}": {v}' for k, v in d.items()) + "]"
        out = insp(sorted(d.keys()))
        bank.output(lesson, "dict-sorted-keys",
                    f"let dict = {lit}\nprint(dict.keys.sorted())", out,
                    sd(out, insp(list(d.keys())), insp(sorted(d.values())),
                       insp(sorted(d.keys(), reverse=True))),
                    "Dictionary order unspecified; sorted keys give deterministic order.",
                    "Sort keys.", diff(pos, i))
    merges = [({"a": 1, "b": 2}, {"b": 9, "c": 3}),
              ({"x": 10}, {"x": 20, "y": 30}),
              ({"role": 1}, {"role": 2, "level": 5}),
              ({"a": 5, "b": 6}, {"a": 7}),
              ({"k": 1, "m": 2}, {"m": 3, "n": 4}),
              ({"p": 8}, {"q": 9}),
              ({"a": 1}, {"a": 1, "b": 2, "c": 3}),
              ({"s": 4, "t": 5}, {"t": 6, "u": 7}),
              ({"id": 1, "v": 2}, {"v": 3})]
    for i, (a, b) in enumerate(merges):
        merged = {**a, **b}
        def swift_dict(d):
            return "[" + ", ".join(f'"{k}": {v}' for k, v in d.items()) + "]"
        out = ",".join(f"{k}={merged[k]}" for k in sorted(merged))
        bank.output(lesson, "dict-merging",
                    f"let a = {swift_dict(a)}\nlet b = {swift_dict(b)}\n"
                    "let merged = a.merging(b) { _, new in new }\n"
                    "print(merged.keys.sorted().map { \"\\($0)=\\(merged[$0]!)\" }.joined(separator: \",\"))",
                    out, sd(out, ",".join(f"{k}={ {**b, **a}[k]}" for k in sorted(merged)),
                            ",".join(f"{k}={a[k]}" for k in sorted(a)),
                            str(len(merged))),
                    "merging with { _, new in new } keeps new values on conflict.",
                    "Merge conflict rule.", diff(pos, i))
    groupings = [[1, 2, 3, 4, 5, 6], [10, 15, 20, 25], [3, 6, 9, 12],
                 [1, 3, 5, 7], [8, 9, 10, 11], [100, 50, 25],
                 [2, 4, 6, 8], [13, 14, 15, 16], [5, 10, 15, 20]]
    for i, arr in enumerate(groupings):
        evens = [x for x in arr if x % 2 == 0]
        bank.output(lesson, "dict-grouping",
                    f"let groups = Dictionary(grouping: {arr}) {{ $0 % 2 }}\n"
                    "print(groups[0]?.sorted() ?? [])",
                    insp(sorted(evens)),
                    sd(insp(sorted(evens)), insp(sorted([x for x in arr if x % 2])),
                       insp(arr), "[]"),
                    "Dictionary(grouping:by:) buckets elements by key closure.",
                    "Group by remainder.", diff(pos, i))
    mc_rows = [
        ("Set element requirement?",
         "Hashable conformance",
         ["Equatable only", "Comparable", "Codable"],
         "Sets hash elements for lookup.", "Hashable."),
        ("Dictionary key requirement?",
         "Hashable",
         ["Comparable", "String only", "Codable"],
         "Keys must be Hashable.", "Hashable keys."),
        ("Set contains complexity?",
         "Average O(1) hash lookup",
         ["O(n) scan", "O(log n) always", "O(n^2)"],
         "Hash-based membership.", "Fast lookup."),
        ("Dictionary iteration order?",
         "Unspecified; sort keys for deterministic order",
         ["Insertion order guaranteed", "Alphabetical", "Reverse insertion"],
         "Never rely on dict order.", "Unspecified order."),
        ("updateValue returns?",
         "Previous value as optional, or nil if new key",
         ["New value", "Bool", "Dictionary"],
         "Old value returned.", "Previous value."),
        ("removeValue(forKey:) returns?",
         "Removed value optional, nil if absent",
         ["Bool", "Dictionary", "Crash if absent"],
         "Safe removal.", "Removed value."),
        ("Set algebra: intersection / union / subtracting?",
         "Common / all / difference elements",
         ["Sort / reverse / count", "Identical", "Array operations"],
         "Mathematical set operations.", "Set algebra."),
        ("isSubset / isSuperset checks?",
         "Whether all elements contained in / contain other set",
         ["Equality only", "Count compare", "Sort order"],
         "Subset relations.", "Subset."),
        ("Dictionary merging conflict closure?",
         "Decides which value wins on duplicate keys",
         ["Sorts keys", "Removes duplicates randomly", "Throws"],
         "merging(_:uniquingKeysWith:).", "Conflict rule."),
    ]
    bank.facts(lesson, "dict-set-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, items in enumerate(sets_data):
        uniq = sorted(set(items))
        choice.append((
            f"Which type stores unique tags from {items} with fast membership?",
            "Set<String>",
            ["[String] array with duplicates", "Dictionary<String, String> as set hack",
             "String joined"],
            "Set deduplicates and hashes.", "Set type.", diff(pos, i)))
    bank.facts(lesson, "dict-set-choice", choice)
    scenarios = [
        ("Fast membership test for visited IDs. Structure?",
         "Set<Int> contains O(1) average",
         ["Array contains O(n) scan", "Dictionary values scan",
          "Sorted array binary search manual"],
         "Hash set membership.", "Set lookup.", 2),
        ("Counting word frequencies. Idiom?",
         "counts[word, default: 0] += 1",
         ["Set of words", "Array append", "Force unwrap counts"],
         "Dictionary counter.", "Frequency dict.", 2),
        ("Deterministic display of dictionary. Approach?",
         "Iterate keys.sorted()",
         ["Iterate dict directly hoping order", "Print dict",
          "Shuffle keys"],
         "Sorted keys deterministic.", "Sort keys.", 2),
        ("Common tags between two users. Operation?",
         "Set intersection",
         ["Union", "Subtracting", "Array filter manual only"],
         "Intersection is common elements.", "Common elements.", 1),
        ("Grouping orders by status. Tool?",
         "Dictionary(grouping:by:) with status key",
         ["Set of orders", "Sorted array only", "Nested loops only"],
         "Grouping initializer.", "Group by.", 2),
        ("Config defaults plus overrides. Merge rule?",
         "merging(overrides) { _, new in new }",
         ["merging { current, _ in current } defaults win",
          "Force unwrap", "Set union"],
         "New values win.", "Override merge.", 2),
        ("Deduplicating while preserving order for UI list. Approach?",
         "Seen-set filter preserving first occurrence order",
         ["Set(array) loses order", "Sorted set", "Dictionary keys"],
         "Order-preserving dedup.", "Preserve order.", 3),
        ("Custom struct as dictionary key. Requirement?",
         "Conform to Hashable (synthesised if members Hashable)",
         ["Comparable", "Codable only", "Class only"],
         "Hashable synthesis.", "Hashable struct.", 2),
        ("Checking subset of permissions. Tool?",
         "requiredPermissions.isSubset(of: granted)",
         ["Array contains loop only", "Count compare", "Intersection count hack"],
         "Subset relation.", "Subset check.", 2),
    ]
    bank.scenarios(lesson, "dict-set-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Sets store unique elements.", True, "Deduplication.", "Unique."),
        ("Dictionary order is guaranteed insertion order.", False,
         "Unspecified order.", "Order."),
        ("Set elements must be Hashable.", True, "Hash lookup.", "Hashable."),
        ("Accessing a missing dictionary key returns nil.", True, "Nil if missing.", "Lookup."),
        ("Intersection gives common elements.", True, "Set algebra.", "Intersection."),
        ("updateValue returns previous value.", True, "Optional old value.", "Update."),
        ("Set contains is average O(1).", True, "Hashing.", "Complexity."),
        ("Merging conflict closure decides winner.", True, "Uniquing keys.", "Merging."),
        ("Arrays deduplicate automatically.", False, "Sets deduplicate.", "Dedup."),
    ]
    bank.truths(lesson, "dict-set-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("for (key, value) in dict { print(key) } // order changes between runs, UI flickers",
         "Iterate dict.keys.sorted() for deterministic order",
         ["Freeze dict", "Use Set", "debugPrint"],
         "Dictionary order unspecified.",
         "Deterministic order."),
        ("let tags: Set<String> = [\"a\", \"b\"]\ntags.insert(\"c\")",
         "Declare var tags for mutation",
         ["Freeze tags", "Use let insert", "debugPrint"],
         "Constant set immutable.",
         "Constant set."),
        ("struct Point { var x: Int; var y: Int }\nlet set: Set<Point> = [] // compile error",
         "Conform Point to Hashable: struct Point: Hashable",
         ["Make Point class only", "Freeze Point", "Use array"],
         "Set elements Hashable.",
         "Hashable conformance."),
        ("counts[word]! += 1 // crash first occurrence",
         "Use counts[word, default: 0] += 1",
         ["Freeze counts", "Initialise all words", "debugPrint"],
         "Missing key force unwrap.",
         "Counter default."),
        ("let merged = defaults.merging(overrides) { current, _ in current } // overrides ignored",
         "Keep new value: { _, new in new }",
         ["Freeze merged", "Swap dictionaries and keep current also works but clarity",
          "Use union"],
         "Conflict closure keeps wrong side.",
         "Merge rule."),
        ("unique = Array(Set(items)) // UI order scrambled",
         "Order-preserving dedup with seen set filter",
         ["Sort unique if alphabetical acceptable", "Freeze items",
          "debugPrint"],
         "Set loses order.",
         "Order preservation."),
        ("dict[\"key\"] = nil // intended remove, teammate claims crash",
         "No crash: assigning nil via subscript removes key in Swift dictionaries",
         ["Assigning nil stores nil value", "Crash", "Syntax error"],
         "Nil assignment removes entry.",
         "Removal by nil."),
        ("if set.contains(item) == true { } // style",
         "Simplify to if set.contains(item)",
         ["Freeze set", "Use count", "debugPrint"],
         "Redundant Bool comparison.",
         "Bool style."),
        ("let a: Set<Int> = [1, 2]\nlet b: Set<Int> = [2, 3]\nprint(a.union(b)) // order unpredictable in test",
         "Compare sets directly or print sorted() for deterministic output",
         ["Freeze sets", "Use array", "debugPrint"],
         "Set print order unspecified.",
         "Deterministic output."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "dict-set-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L10 generics
def l10(bank, lesson, pos):
    identities = [("42", "Int"), ('"hello"', "String"), ("3.5", "Double"),
                  ("true", "Bool"), ("[1, 2]", "Array"), ("7", "Int"),
                  ('"swift"', "String"), ("0", "Int"), ("9.9", "Double")]
    for i, (lit, _typ) in enumerate(identities):
        out = lit.strip('"')
        if lit.startswith("["):
            out = "[1, 2]"
        bank.output(lesson, "generic-identity",
                    "func identity<T>(_ value: T) -> T { value }\n"
                    f"print(identity({lit}))", out,
                    sd(out, "nil", "Error", out + "!" if not out.startswith("[") else "[]"),
                    "Generic function works for any type T inferred from argument.",
                    "Type inference.", diff(pos, i))
    swaps = [(1, 2), ("a", "b"), (10, 99), ("x", "y"), (5, 5), (100, 1),
             ("hello", "world"), (7, 8), (0, 1)]
    for i, (a, b) in enumerate(swaps):
        def lit(v):
            return f'"{v}"' if isinstance(v, str) else str(v)
        bank.output(lesson, "generic-swap",
                    "func swapValues<T>(_ a: inout T, _ b: inout T) {\n"
                    "    let temp = a\n    a = b\n    b = temp\n}\n"
                    f"var x = {lit(a)}\nvar y = {lit(b)}\n"
                    "swapValues(&x, &y)\nprint(\"\\(x),\\(y)\")",
                    f"{b},{a}",
                    sd(f"{b},{a}", f"{a},{b}", f"{b},{b}", "Error"),
                    "Generic swap works for any type.",
                    "Generic inout.", diff(pos, i))
    stacks = [[1, 2, 3], ["a", "b"], [10, 20, 30, 40], [5], ["x", "y", "z"],
              [100, 200], [7, 8], ["hello"], [3, 6, 9]]
    for i, items in enumerate(stacks):
        lit_items = ", ".join(f'"{x}"' if isinstance(x, str) else str(x)
                              for x in items)
        elem_type = "String" if isinstance(items[0], str) else "Int"
        out = str(items[-1])
        bank.output(lesson, "generic-stack",
                    "struct Stack<Element> {\n    private var items: [Element] = []\n"
                    "    mutating func push(_ item: Element) { items.append(item) }\n"
                    "    mutating func pop() -> Element? { items.popLast() }\n}\n"
                    f"var stack = Stack<{elem_type}>()\n"
                    + "".join(f"stack.push({f'\"{x}\"' if isinstance(x, str) else x})\n"
                              for x in items)
                    + "print(stack.pop() ?? \"empty\")" if elem_type == "String"
                    else "struct Stack<Element> {\n    private var items: [Element] = []\n"
                    "    mutating func push(_ item: Element) { items.append(item) }\n"
                    "    mutating func pop() -> Element? { items.popLast() }\n}\n"
                    f"var stack = Stack<{elem_type}>()\n"
                    + "".join(f"stack.push({x})\n" for x in items)
                    + "print(stack.pop() ?? -1)",
                    out, sd(out, str(items[0]), "nil", "Error"),
                    "Generic Stack<Element> works for Int/String; pop returns last pushed (LIFO).",
                    "Last in first out.", diff(pos, i))
    maxes = [(3, 7), (10, 2), (5, 5), (100, 99), (0, -1), (42, 42),
             (8, 15), (20, 3), (6, 6)]
    for i, (a, b) in enumerate(maxes):
        bank.output(lesson, "generic-constraint-comparable",
                    "func larger<T: Comparable>(_ a: T, _ b: T) -> T {\n"
                    "    return a > b ? a : b\n}\n"
                    f"print(larger({a}, {b}))", max(a, b), nd(max(a, b)),
                    "Comparable constraint enables > operator on generic T.",
                    "Constraint enables operation.", diff(pos, i))
    contains_cases = [([1, 2, 3], 2), (["a", "b"], "c"), ([10, 20], 20),
                      (["swift", "kotlin"], "swift"), ([5, 6, 7], 9),
                      (["x"], "x"), ([100, 200], 50), (["red", "blue"], "blue"),
                      ([3, 3, 3], 3)]
    for i, (arr, target) in enumerate(contains_cases):
        res = target in arr
        lit_arr = insp(arr)
        lit_target = f'"{target}"' if isinstance(target, str) else str(target)
        bank.output(lesson, "generic-constraint-equatable",
                    "func containsItem<T: Equatable>(_ items: [T], _ target: T) -> Bool {\n"
                    "    items.contains(target)\n}\n"
                    f"print(containsItem({lit_arr}, {lit_target}))",
                    str(res).lower(),
                    sd(str(res).lower(), str(not res).lower(), "nil", "Error"),
                    "Equatable constraint enables equality comparison.",
                    "Equality constraint.", diff(pos, i))
    pairs = [(NAMES[i], i + 1) for i in range(9)]
    for i, (name, num) in enumerate(pairs):
        bank.output(lesson, "generic-pair-struct",
                    "struct Pair<First, Second> {\n    let first: First\n"
                    "    let second: Second\n}\n"
                    f'let pair = Pair(first: "{name}", second: {num})\n'
                    'print("\\(pair.first):\\(pair.second)")',
                    f"{name}:{num}",
                    sd(f"{name}:{num}", f"{num}:{name}", name, "Error"),
                    "Generic struct with two type parameters.",
                    "Two type params.", diff(pos, i))
    mc_rows = [
        ("Generic type parameter syntax?",
         "func f<T>(_ value: T) -> T",
         ["func f<T>(value) ", "func f(value: Any)", "generic func f"],
         "Angle brackets declare type parameters.", "Generic syntax."),
        ("Type constraint syntax T: Comparable means?",
         "T must conform to Comparable protocol",
         ["T is Comparable class", "T equals Comparable", "Optional T"],
         "Constraints limit generic types.", "Constraint."),
        ("Where clause in generics?",
         "Additional constraints: func f<T>(_ x: T) where T: Equatable",
         ["Loop condition", "Switch case", "Guard"],
         "Where adds requirements.", "Where clause."),
        ("Associated type in protocol?",
         "Placeholder type conforming types specify (associatedtype Item)",
         ["Type alias only", "Generic function", "Enum case"],
         "Protocol generic placeholder.", "Associated type."),
        ("Opaque return type some Protocol means?",
         "Specific underlying type hidden, compiler knows it; all returns same type",
         ["Any type each call", "Optional", "Existential any"],
         "some hides concrete type.", "Opaque type."),
        ("Existential any Protocol versus some?",
         "any is boxed existential allowing heterogeneous; some is opaque single type",
         ["Identical", "any is faster always", "some allows heterogeneous"],
         "Existential versus opaque.", "Any versus some."),
        ("Generic specialisation performance?",
         "Compiler can specialise generics for concrete types, avoiding boxing",
         ["Generics always slow", "Runtime reflection", "Any boxing always"],
         "Monomorphisation optimisation.", "Specialisation."),
        ("Conditional conformance example?",
         "Array conforms to Equatable when Element is Equatable",
         ["All arrays Equatable always", "No conditional", "Runtime check"],
         "extension Array: Equatable where Element: Equatable.", "Conditional conformance."),
        ("Type erasure AnyHashable / AnyView purpose?",
         "Hide concrete type behind uniform wrapper for heterogeneous storage",
         ["Faster code", "Optional", "Protocol extension"],
         "Erasure trades type info for uniformity.", "Type erasure."),
    ]
    bank.facts(lesson, "generic-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(maxes):
        choice.append((
            f"Which generic function returns larger of {a} and {b} for any Comparable type?",
            "func larger<T: Comparable>(_ a: T, _ b: T) -> T { a > b ? a : b }",
            ["func larger(_ a: Any, _ b: Any) -> Any { a }",
             "func larger<T>(_ a: T, _ b: T) -> T { a > b ? a : b } without constraint",
             "func larger(_ a: Int, _ b: Int) -> Int { a } only Int"],
            "Comparable constraint enables >.", "Constraint needed.",
            diff(pos, i)))
    bank.facts(lesson, "generic-choice", choice)
    scenarios = [
        ("Reusable container for any element type. Design?",
         "Generic struct Stack<Element>",
         ["Any array with casts", "Duplicate per type", "String storage"],
         "Generics preserve type safety.", "Generic container.", 2),
        ("Function works only for numeric types. Constraint?",
         "T: Numeric (or BinaryInteger/FloatingPoint as needed)",
         ["T: Any", "No constraint with +", "T: String"],
         "Numeric protocol enables arithmetic.", "Numeric constraint.", 3),
        ("Heterogeneous list of shapes with protocol. Type?",
         "[any Shape] existential array",
         ["[some Shape] heterogeneous", "[Shape] protocol as type pre-Swift5.7 style",
          "[Any] casts"],
         "Existential allows mixed conformers.", "Existential list.", 3),
        ("SwiftUI view return type hiding concrete view. Keyword?",
         "some View opaque return",
         ["any View always", "View protocol return", "AnyView everywhere"],
         "Opaque some View idiomatic.", "Opaque view.", 2),
        ("Avoiding Any casts in collection. Approach?",
         "Generic collection with concrete Element type",
         ["[Any] with force casts", "NSDictionary", "String encoding"],
         "Generics keep type info.", "Type safety.", 2),
        ("Protocol with associated type used as variable type. Challenge?",
         "Use generic constraint or type erasure / opaque some",
         ["Direct variable always", "Force cast", "Any"],
         "Associated types need generics/erasure.", "Associated type use.", 3),
        ("Sorting generic collection. Constraint?",
         "Element: Comparable for sorted() without comparator",
         ["Equatable only", "Hashable only", "No constraint"],
         "Comparable enables ordering.", "Sort constraint.", 2),
        ("Caching values by key generic. Design?",
         "Generic Cache<Key: Hashable, Value>",
         ["Dictionary<Any, Any>", "String keys only", "Global cache"],
         "Hashable key constraint.", "Generic cache.", 3),
        ("Over-genericising simple Int function. Guidance?",
         "Keep concrete until reuse across types proven; generics add complexity",
         ["Generic everything", "Any everywhere", "Protocol everything"],
         "Simplicity first.", "Avoid over-abstraction.", 2),
    ]
    bank.scenarios(lesson, "generic-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Generic type parameters inferred from arguments.", True,
         "Inference at call site.", "Inference."),
        ("Constraints limit generic types to protocol conformers.", True,
         "T: Comparable.", "Constraints."),
        ("some and any are identical.", False, "Opaque versus existential.", "Some/any."),
        ("Associated types are protocol placeholders.", True,
         "Conformer specifies.", "Associated type."),
        ("Generics preserve type safety versus Any.", True,
         "Compile-time checks.", "Type safety."),
        ("Where clause adds generic constraints.", True, "Additional requirements.", "Where."),
        ("Array Equatable only when Element Equatable.", True,
         "Conditional conformance.", "Conditional."),
        ("Generic functions can have multiple type parameters.", True,
         "<T, U>.", "Multiple params."),
        ("Type erasure hides concrete type.", True, "Uniform wrapper.", "Erasure."),
    ]
    bank.truths(lesson, "generic-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("func larger<T>(_ a: T, _ b: T) -> T { a > b ? a : b } // compile error",
         "Add Comparable constraint: <T: Comparable>",
         ["Use Any", "Freeze T", "Remove return"],
         "Operator > requires Comparable.",
         "Missing constraint."),
        ("struct Stack<Element> { var items: [Element] = [] }\nlet s = Stack() // cannot infer Element",
         "Specify type: Stack<Int>() or provide initial items",
         ["Freeze s", "Use Any", "debugPrint"],
         "Type parameter inference needs context.",
         "Inference context."),
        ("func process<T>(_ items: [T]) { print(items.first + 1) } // error",
         "Constrain T: Numeric AND unwrap: guard let first = items.first else { return }; print(first + 1)",
         ["Constrain T: Numeric only, keep items.first + 1",
          "Force unwrap items.first! with no constraint", "Use Any"],
         "Two problems: + needs a Numeric constraint, and items.first "
         "is T? (nil when empty), so it must also be unwrapped safely.",
         "Constraint plus unwrap."),
        ("let shapes: [some Shape] = [Circle(), Square()] // heterogeneous opaque error",
         "Use [any Shape] existential for heterogeneous collection",
         ["Freeze shapes", "Use Any casts", "Remove protocol"],
         "some is single opaque type.",
         "Some versus any."),
        ("protocol Container { associatedtype Item }\nlet c: Container // error as variable type",
         "Use generic parameter constrained to Container or type erasure",
         ["Force cast", "Freeze c", "Use Any"],
         "Associated type protocol needs generics/erasure (any Container with primary associated types in newer Swift).",
         "Associated type use."),
        ("func identity<T>(_ value: T) -> T { value }\nlet x: Int = identity(\"hello\")",
         "Type mismatch: identity returns String here; assign to String",
         ["Freeze x", "Force cast", "debugPrint"],
         "Generic inference from argument.",
         "Type mismatch."),
        ("extension Array: Equatable { } // unconditional, Element may not be Equatable",
         "Conditional conformance: extension Array: Equatable where Element: Equatable (already in stdlib)",
         ["Freeze Array", "Use Any", "Remove extension"],
         "Conditional conformance requirement.",
         "Conditional conformance."),
        ("class Cache<Key, Value> { var store: [Key: Value] = [:] } // Key not Hashable error",
         "Constrain Key: Hashable",
         ["Use String keys only", "Freeze cache", "Any keys"],
         "Dictionary keys Hashable.",
         "Hashable constraint."),
        ("func first<T>(_ items: [T]) -> T { items[0] } // crash empty",
         "Return T? optional: items.first",
         ["Force unwrap", "Freeze items", "debugPrint"],
         "Empty collection safety.",
         "Optional first."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "generic-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L11 optional safety
def l11(bank, lesson, pos):
    greet_cases = [(NAMES[i], True) if i % 2 == 0 else (NAMES[i], False)
                   for i in range(9)]
    for i, (name, present) in enumerate(greet_cases):
        lit = f'"{name}"' if present else "nil"
        out = f"Hello, {name}" if present else "Hello, Guest"
        bank.output(lesson, "guard-let-unwrap",
                    "func greet(_ name: String?) {\n"
                    "    guard let validName = name else {\n"
                    "        print(\"Hello, Guest\")\n        return\n    }\n"
                    "    print(\"Hello, \\(validName)\")\n}\n"
                    f"let input{i}: String? = {lit}\ngreet(input{i})", out,
                    sd(out, "Hello, Guest" if present else f"Hello, {name}",
                       "nil", "Error"),
                    "guard let unwraps or exits early; validName available after guard.",
                    "Guard unwrap.", diff(pos, i))
    iflet_cases = [(5, True), (None, False), (0, True), (42, True),
                   (None, False), (7, True), (100, True), (None, False),
                   (3, True)]
    contexts = ["score", "bonus", "lives", "coins", "streak", "level",
                "points", "rank", "xp"]
    for i, (val, present) in enumerate(iflet_cases):
        lit = "nil" if val is None else str(val)
        out = f"value {val}" if present else "missing"
        bank.output(lesson, "if-let-binding",
                    f"let {contexts[i]}: Int? = {lit}\n"
                    f"if let value = {contexts[i]} {{\n"
                    "    print(\"value \\(value)\")\n} else {\n"
                    "    print(\"missing\")\n}", out,
                    sd(out, "missing" if present else f"value {val}",
                       "nil", "Error"),
                    "if let binds unwrapped value inside branch only.",
                    "Optional binding.", diff(pos, i))
    chains = [(NAMES[i], True) if i % 3 != 2 else (NAMES[i], False)
              for i in range(9)]
    chain_vars = ["name", "title", "label", "caption", "heading",
                  "subtitle", "banner", "header", "footer"]
    for i, (name, present) in enumerate(chains):
        lit = f'"{name}"' if present else "nil"
        out = str(len(name)) if present else "-1"
        bank.output(lesson, "optional-chaining-count",
                    f"let {chain_vars[i]}: String? = {lit}\n"
                    f"print({chain_vars[i]}?.count ?? -1)", out,
                    sd(out, "-1" if present else str(len(name)), "nil",
                       "Error"),
                    "Optional chaining ?. returns optional count; ?? defaults.",
                    "Chain plus default.", diff(pos, i))
    maps = [("42", True), ("abc", False), ("7", True), ("", False),
            ("100", True), ("3.5", False), ("0", True), ("x", False),
            ("2025", True)]
    for i, (text, ok) in enumerate(maps):
        # Int(text).map { $0 * 2 } ?? -1
        out = str(int(text) * 2) if ok else "-1"
        bank.output(lesson, "optional-map",
                    f'let doubled = Int("{text}").map {{ $0 * 2 }} ?? -1\n'
                    "print(doubled)", out,
                    sd(out, "-1" if ok else "0", "nil", "Error"),
                    "Optional map transforms wrapped value if present, else stays nil.",
                    "Map optional.", diff(pos, i))
    flatmaps = [("5", True), ("abc", False), ("10", True), ("", False),
                ("3", True), ("x", False), ("7", True), ("no", False),
                ("12", True)]
    for i, (text, ok) in enumerate(flatmaps):
        out = str(int(text) + 1) if ok else "-1"
        bank.output(lesson, "optional-flatmap",
                    f'let result = Int("{text}").flatMap {{ value in\n'
                    "    value > 0 ? value + 1 : nil\n} ?? -1\n"
                    "print(result)", out,
                    sd(out, "-1" if ok else "0", "nil", "Error"),
                    "flatMap transforms to new optional, flattening nested optional.",
                    "FlatMap optional.", diff(pos, i))
    shorthand = [(NAMES[i], i % 2 == 0) for i in range(9)]
    short_vars = ["name", "title", "label", "caption", "heading",
                  "subtitle", "banner", "header", "footer"]
    for i, (name, present) in enumerate(shorthand):
        lit = f'"{name}"' if present else "nil"
        out = name if present else "Guest"
        v = short_vars[i]
        bank.output(lesson, "if-let-shorthand",
                    f"let {v}: String? = {lit}\n"
                    f"if let {v} {{\n    print({v})\n}} else {{\n"
                    "    print(\"Guest\")\n}", out,
                    sd(out, "Guest" if present else name, "nil", "Error"),
                    "if let name shorthand unwraps same-named optional (Swift 5.7+).",
                    "Shorthand binding.", diff(pos, i))
    mc_rows = [
        ("guard let versus if let scope?",
         "guard unwrapped value available after guard in enclosing scope; if let only inside branch",
         ["Identical scope", "if let available after", "guard only inside else"],
         "Guard promotes unwrapped to outer scope.", "Scope difference."),
        ("Optional chaining result type?",
         "Optional; nil if any link nil, flattened",
         ["Non-optional", "Bool", "Crash"],
         "Chain yields optional.", "Chain result."),
        ("Force unwrap ! danger?",
         "Crash if nil; avoid unless invariant proven",
         ["Safe always", "Returns default", "Compile error"],
         "Runtime trap.", "Force unwrap."),
        ("Implicitly unwrapped optional String! use?",
         "Legacy/IBOutlet style; crashes if nil when accessed — prefer regular optional",
         ["Safe optional", "Non-optional", "Weak reference"],
         "IUO auto-unwraps with crash risk.", "IUO risk."),
        ("Nil coalescing ?? associativity/default?",
         "optional ?? default unwraps or uses default; chains right-associatively",
         ["Force unwrap", "Boolean or", "Ternary only"],
         "Default value operator.", "Nil coalescing."),
        ("Optional map versus flatMap?",
         "map transforms wrapped value; flatMap transforms to optional and flattens",
         ["Identical", "flatMap for arrays only", "map returns nil always"],
         "Avoid nested optionals with flatMap.", "Map/flatMap."),
        ("What does try? produce when the throwing call fails?",
         "Optional result; nil if error thrown",
         ["Throws", "Bool", "Force unwrap"],
         "try? converts throw to nil.", "Try optional."),
        ("Multiple optional bindings if let a = x, let b = y?",
         "All must unwrap for branch to execute",
         ["Any one suffices", "Syntax error", "Second ignored"],
         "Comma bindings are AND.", "Multiple bindings."),
        ("Optional Bool comparison if flag == true?",
         "True only if flag is .some(true); nil and false both fail",
         ["Nil counts true", "Crash", "Bool required"],
         "Three-state handling.", "Optional Bool."),
    ]
    bank.facts(lesson, "optional-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, present) in enumerate(greet_cases):
        choice.append((
            f"Which code safely greets optional name (example {name}) or Guest if nil?",
            'if let name { print("Hello, \\(name)") } else { print("Hello, Guest") }',
            ['print("Hello, \\(name!)") force unwrap',
             'print("Hello, \\(name)") showing Optional',
             'guard name != nil else { print(name!) }'],
            "Optional binding safely unwraps.", "Safe unwrap.", diff(pos, i)))
    bank.facts(lesson, "optional-choice", choice)
    scenarios = [
        ("Function requires valid user else exit early. Style?",
         "guard let user = currentUser else { return }",
         ["Nested if let pyramid", "Force unwrap user!", "Global user"],
         "Guard early exit.", "Guard clause.", 2),
        ("Display nickname or Guest. Idiom?",
         'nickname ?? "Guest"',
         ["nickname! ", "String(describing: nickname)", "debugPrint"],
         "Nil coalescing.", "Default display.", 1),
        ("Chained optional properties user?.profile?.name. Result handling?",
         "Optional String; provide ?? default or if let",
         ["Force unwrap chain", "Assume non-nil", "Crash"],
         "Chain returns optional.", "Chain handling.", 2),
        ("Parsing optional text to Int then doubling. Functional style?",
         "Int(text).map { $0 * 2 }",
         ["Force unwrap Int(text)! * 2", "Int(text) ?? crash", "String math"],
         "Optional map transforms.", "Map optional.", 3),
        ("Storyboard IBOutlet implicitly unwrapped. Guidance?",
         "Accept IUO for outlets set before use; prefer programmatic optional where possible",
         ["Force unwrap all", "Global outlets", "Remove outlets"],
         "IUO lifecycle assumption.", "IBOutlet IUO.", 3),
        ("Multiple prerequisites before proceeding. Style?",
         "guard let a = x, let b = y, condition else { return }",
         ["Nested guards pyramid", "Force unwrap all", "Switch nil"],
         "Combined guard bindings.", "Multiple guards.", 2),
        ("Optional delegate method call. Syntax?",
         "delegate?.didFinish() optional chaining",
         ["delegate!.didFinish()", "delegate.didFinish() crash if nil",
          "Global delegate"],
         "Weak optional delegate chaining.", "Delegate call.", 2),
        ("Avoiding pyramid of doom with nested optionals. Techniques?",
         "Guard let early exits, ?? defaults, optional chaining, flatMap",
         ["Force unwrap", "Nested ifs deeper", "Global state"],
         "Flatten optional handling.", "Flatten pyramid.", 3),
        ("try? discarding error details. When appropriate?",
         "When nil outcome sufficient and error details unneeded; otherwise do-catch",
         ["Always", "Never", "For critical errors silently"],
         "Error detail trade-off.", "Try optional.", 3),
    ]
    bank.scenarios(lesson, "optional-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("guard let unwrapped value usable after guard.", True,
         "Outer scope availability.", "Guard scope."),
        ("Force unwrapping a nil optional traps at runtime.", True, "Runtime trap.", "Force unwrap."),
        ("Optional chaining returns optional.", True, "Flattened optional.", "Chaining."),
        ("?? provides default for nil.", True, "Nil coalescing.", "Default."),
        ("if let shorthand if let name works Swift 5.7+.", True,
         "Same-name shorthand.", "Shorthand."),
        ("Implicitly unwrapped optional never crashes.", False,
         "Crashes if nil accessed.", "IUO."),
        ("Optional map transforms wrapped value.", True, "Map optional.", "Map."),
        ("try? returns nil on throw.", True, "Error to nil.", "Try?."),
        ("Multiple if let bindings require all to succeed.", True,
         "AND semantics.", "Multiple bindings."),
    ]
    bank.truths(lesson, "optional-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("let name: String? = nil\nprint(name!) // crash",
         "Use if let / guard let / ?? default instead of force unwrap",
         ["Freeze name", "debugPrint", "Add ?? crash"],
         "Force unwrap nil trap.",
         "Force unwrap."),
        ("func greet(_ name: String?) {\n    if let validName = name {\n        print(validName)\n    }\n    print(validName) // out of scope\n}",
         "Use guard let for outer scope, or move print inside if let",
         ["Freeze validName", "Global validName", "Force unwrap"],
         "If-let scope limited to branch.",
         "Binding scope."),
        ("guard let user = currentUser else { print(\"no user\") }\nprint(user.name) // guard else must exit",
         "Add return/throw in guard else block",
         ["Freeze user", "Remove guard", "debugPrint"],
         "Guard else must exit scope.",
         "Guard exit."),
        ("let count = name?.count\nprint(count + 1) // optional arithmetic error",
         "Default first: (name?.count ?? 0) + 1",
         ["Force unwrap count!", "Freeze count", "debugPrint"],
         "Optional Int cannot add directly.",
         "Optional arithmetic."),
        ("var delegate: Delegate! // strong implicitly unwrapped, retain cycle + crash risk",
         "Use weak var delegate: Delegate? and optional chaining",
         ["Freeze delegate", "Global delegate", "Force unwrap"],
         "Delegate should be weak optional.",
         "Weak delegate."),
        ("let value = Int(text).map { Int($0) } // nested optional Int??",
         "Use flatMap to flatten nested optional",
         ["Force unwrap twice", "Freeze value", "debugPrint"],
         "Map creating optional nests; flatMap flattens.",
         "Nested optional."),
        ("if nickname != nil {\n    print(nickname!)\n} // force unwrap style",
         "Use if let nickname { print(nickname) } binding",
         ["Freeze nickname", "Add ?? crash", "debugPrint"],
         "Binding safer and cleaner.",
         "Optional binding."),
        ("let result = try? parse(data)\nprint(result!) // crash on parse failure",
         "Handle nil with if let / ?? / do-catch for error details",
         ["Freeze result", "Remove try?", "debugPrint"],
         "try? nil force unwrap.",
         "Try optional handling."),
        ("guard let a = x else { return }\nguard let b = y else { return }\n// pyramid alternative fine",
         "No bug: sequential guards are idiomatic early exits",
         ["Must nest guards", "Force unwrap x/y", "Global a/b"],
         "Guard sequence flattens flow.",
         "Guard idiom."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "optional-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L12 protocols & extensions
def l12(bank, lesson, pos):
    shapes = [("Square", 5), ("Square", 3), ("Square", 10), ("Square", 7),
              ("Square", 2), ("Square", 12), ("Square", 4), ("Square", 9),
              ("Square", 6)]
    for i, (_shape, side) in enumerate(shapes):
        bank.output(lesson, "protocol-conformance",
                    "protocol Shape {\n    var area: Int { get }\n}\n"
                    "struct Square: Shape {\n    let side: Int\n"
                    "    var area: Int { side * side }\n}\n"
                    f"print(Square(side: {side}).area)",
                    side * side, nd(side * side),
                    "Struct conforms to protocol by providing area property.",
                    "Protocol requirement.", diff(pos, i))
    labels = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(labels):
        bank.output(lesson, "protocol-extension-default",
                    "protocol Describable {\n    var label: String { get }\n}\n"
                    "extension Describable {\n"
                    "    func printLabel() { print(label) }\n}\n"
                    "struct User: Describable {\n"
                    f"    var label: String {{ \"{name} ({role})\" }}\n}}\n"
                    "User().printLabel()",
                    f"{name} ({role})",
                    sd(f"{name} ({role})", f"{role} ({name})", name, "Error"),
                    "Protocol extension provides default printLabel implementation.",
                    "Default implementation.", diff(pos, i))
    extensions = [5, 10, 3, 7, 100, 2, 9, 4, 6]
    for i, n in enumerate(extensions):
        bank.output(lesson, "extension-computed-property",
                    "extension Int {\n    var squared: Int { self * self }\n}\n"
                    f"print({n}.squared)", n * n, nd(n * n),
                    "Extension adds computed property to Int.",
                    "Extension property.", diff(pos, i))
    value_ref = [(10, 20), (5, 99), (1, 2), (50, 60), (7, 7), (100, 1),
                 (3, 4), (8, 15), (20, 30)]
    for i, (a, b) in enumerate(value_ref):
        bank.output(lesson, "struct-value-semantics",
                    "struct Counter {\n    var value: Int\n}\n"
                    f"var first = Counter(value: {a})\n"
                    "var second = first\n"
                    f"second.value = {b}\n"
                    "print(first.value)", a, nd(a, (b - a, 1, -1)),
                    "Structs are value types: copy is independent.",
                    "Value copy.", diff(pos, i))
    for i, (a, b) in enumerate(value_ref):
        bank.output(lesson, "class-reference-semantics",
                    "class Counter {\n    var value: Int\n"
                    "    init(value: Int) { self.value = value }\n}\n"
                    f"let first = Counter(value: {a})\n"
                    "let second = first\n"
                    f"second.value = {b}\n"
                    "print(first.value)", b, nd(b, (a - b, 1, -1)),
                    "Classes are reference types: both variables share instance.",
                    "Reference sharing.", diff(pos, i))
    enum_cases = [("success", NAMES[i]) for i in range(4)] + \
                 [("failure", "network")] + \
                 [("success", NAMES[i]) for i in range(4, 8)]
    for i, (kind, payload) in enumerate(enum_cases):
        if kind == "success":
            code = ("enum LoadResult {\n    case success(String)\n"
                    "    case failure(String)\n}\n"
                    f'let result = LoadResult.success("{payload}")\n'
                    "switch result {\n"
                    "case .success(let name): print(\"loaded \\(name)\")\n"
                    "case .failure(let message): print(\"error \\(message)\")\n}")
            out = f"loaded {payload}"
        else:
            code = ("enum LoadResult {\n    case success(String)\n"
                    "    case failure(String)\n}\n"
                    f'let result = LoadResult.failure("{payload}")\n'
                    "switch result {\n"
                    "case .success(let name): print(\"loaded \\(name)\")\n"
                    "case .failure(let message): print(\"error \\(message)\")\n}")
            out = f"error {payload}"
        bank.output(lesson, "enum-associated-values", code, out,
                    sd(out, payload, "success", "Error"),
                    "Enum associated values carry payload; switch binds them.",
                    "Associated value binding.", diff(pos, i))
    mc_rows = [
        ("Protocol defines...",
         "Blueprint of requirements (methods/properties) conforming types implement",
         ["Concrete class", "Global functions", "Enum cases"],
         "Protocol is contract.", "Protocol contract."),
        ("Protocol extension provides...",
         "Default implementations conformers inherit",
         ["Stored properties", "Initializers always", "Class inheritance"],
         "Default behaviour via extension.", "Default implementation."),
        ("Extensions cannot add...",
         "Stored properties (only computed properties/methods)",
         ["Methods", "Computed properties", "Protocol conformance"],
         "No stored properties in extensions.", "Extension limits."),
        ("Struct versus class semantics?",
         "Struct value type copy; class reference type shared identity",
         ["Identical", "Struct reference", "Class value"],
         "Value versus reference.", "Semantics."),
        ("Equatable/Hashable synthesis?",
         "Compiler synthesises if all members conform",
         ["Manual always", "Runtime", "Never"],
         "Synthesised conformance.", "Synthesis."),
        ("Delegate protocol typically class-constrained why?",
         "To allow weak reference and avoid retain cycles: protocol Delegate: AnyObject",
         ["For speed", "Struct delegates", "Optional methods"],
         "AnyObject constraint enables weak.", "Weak delegate."),
        ("Enum with associated values models...",
         "States with payloads, exhaustive switch handling",
         ["Constants only", "Classes", "Protocols"],
         "Algebraic data type.", "Enum payloads."),
        ("Raw value enum String: enum Status: String { case paid } rawValue?",
         "\"paid\" by default from case name",
         ["0", "nil", "Status"],
         "String raw values default to case name.", "Raw value."),
        ("Final class means?",
         "Cannot be subclassed; enables devirtualisation optimisation",
         ["Cannot instantiate", "All methods static", "Frozen"],
         "Final prevents inheritance.", "Final class."),
    ]
    bank.facts(lesson, "protocol-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, role) in enumerate(labels):
        choice.append((
            f"Which protocol requires a readable label property (for {name})?",
            "protocol Describable {\n    var label: String { get }\n}",
            ["protocol Describable {\n    var label: String = \"x\"\n}",
             "class Describable { var label: String } as protocol",
             "enum Describable { case label }"],
            "Protocol property requirement with { get }.",
            "Property requirement.", diff(pos, i)))
    bank.facts(lesson, "protocol-choice", choice)
    scenarios = [
        ("Interchangeable payment gateways. Design?",
         "PaymentGateway protocol; inject conforming implementation",
         ["Subclass one gateway", "Global functions", "Enum of gateways with switch everywhere"],
         "Protocol-oriented DI.", "Protocol DI.", 2),
        ("Shared default behaviour for describable types. Tool?",
         "Protocol extension default implementation",
         ["Base class inheritance", "Copy-paste", "Global function only"],
         "Default via extension.", "Protocol extension.", 2),
        ("Model data with identity/shared mutation. Type choice?",
         "Class reference type",
         ["Struct copy", "Enum", "Tuple"],
         "Identity suggests class.", "Reference model.", 2),
        ("Simple data container copied safely. Type choice?",
         "Struct value type",
         ["Class shared", "Global", "AnyObject"],
         "Value semantics safety.", "Value model.", 1),
        ("Delegate callback avoiding retain cycle. Design?",
         "Weak delegate property, AnyObject-constrained protocol",
         ["Strong delegate", "Global callback", "Closure capturing self strongly"],
         "Weak delegate.", "Weak reference.", 3),
        ("States loading/loaded(data)/failed(error). Model?",
         "Enum with associated values, exhaustive switch",
         ["Boolean flags", "Optional data plus optional error ambiguous",
          "String status"],
         "Enum states precise.", "Enum state.", 2),
        ("Adding helper to String everywhere. Tool/caution?",
         "Extension on String; namespace carefully to avoid collisions",
         ["Subclass String impossible", "Monkey patch global function",
          "Global variable"],
         "Extensions add functionality.", "String extension.", 2),
        ("Testing code depending on network protocol. Benefit?",
         "Inject fake conformer returning canned data",
         ["Real network in tests", "Mock whole app", "Disable code"],
         "Protocol fakes.", "Fake conformer.", 2),
        ("Protocol growing fat forcing empty implementations. Refactor?",
         "Split into smaller focused protocols (interface segregation)",
         ["Add default empty everything", "Remove protocol", "Class inheritance"],
         "Segregate interfaces.", "Split protocol.", 3),
    ]
    bank.scenarios(lesson, "protocol-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Protocol extensions provide default implementations.", True,
         "Default behaviour.", "Extension."),
        ("Extensions can add stored properties.", False,
         "Only computed/methods.", "Extension limits."),
        ("Structs are value types.", True, "Copy semantics.", "Struct."),
        ("Classes are reference types.", True, "Shared identity.", "Class."),
        ("Enum associated values carry payloads.", True, "State data.", "Enum."),
        ("Weak delegate avoids retain cycle.", True, "Weak reference.", "Delegate."),
        ("Equatable can be synthesised.", True, "Memberwise synthesis.", "Synthesis."),
        ("Final class cannot be subclassed.", True, "Inheritance blocked.", "Final."),
        ("Protocol conformance can be added via extension.", True,
         "Retroactive conformance.", "Conformance."),
    ]
    bank.truths(lesson, "protocol-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("protocol Describable {\n    var label: String = \"default\"\n}",
         "Protocol declares requirement var label: String { get }; default via extension computed property",
         ["Add stored property in extension", "Make class", "Freeze label"],
         "Protocols cannot have stored property defaults like that.",
         "Protocol requirement."),
        ("extension Int {\n    var cached: Int = 0\n}",
         "Extensions cannot add stored properties; use computed property",
         ["Freeze Int", "Use class", "Global cache"],
         "Stored property in extension error.",
         "Extension limits."),
        ("struct Counter { var value: Int }\nlet c = Counter(value: 1)\nc.value = 2",
         "Declare var c for mutation, or make value let if immutable",
         ["Freeze c", "Use class always", "debugPrint"],
         "Constant struct cannot mutate properties.",
         "Constant value type."),
        ("class ViewController {\n    var delegate: Delegate?\n} // strong delegate cycle risk",
         "Make delegate weak and protocol AnyObject-constrained",
         ["Freeze delegate", "Global delegate", "Force unwrap"],
         "Strong delegate retain cycle.",
         "Weak delegate."),
        ("enum Status { case paid, pending }\nlet s: Status = .paid\nprint(s.rawValue) // no raw type",
         "Declare enum Status: String for rawValue, or switch on case",
         ["Freeze s", "Use String(s)", "debugPrint"],
         "Raw value requires raw type.",
         "Raw value enum."),
        ("protocol Service { func load() }\nstruct RealService: Service { } // missing load",
         "Implement load() or provide default in protocol extension",
         ["Freeze struct", "Remove protocol silently", "debugPrint"],
         "Unfulfilled protocol requirement.",
         "Conformance."),
        ("final class Base {}\nclass Child: Base {}",
         "Remove final if subclassing intended, or use composition/protocol",
         ["Freeze Child", "Make Base struct", "debugPrint"],
         "Final class cannot subclass.",
         "Final barrier."),
        ("struct Point: Equatable { var x: Int; var y: Int }\n// manual == with bug comparing x only",
         "Remove manual == and let compiler synthesise memberwise equality",
         ["Freeze Point", "Use Hashable only", "debugPrint"],
         "Synthesised Equatable safer.",
         "Synthesis."),
        ("extension String {\n    func shout() -> String { uppercased() + \"!\" }\n}\nprint(\"hi\".shout()) // teammate claims invalid",
         "No bug: extension method works, prints HI!",
         ["Extensions cannot add methods", "String is final class", "Crash"],
         "Extension methods valid.",
         "Extension method."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "protocol-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L13 throws & Result
def l13(bank, lesson, pos):
    parse_cases = [("42", True), ("abc", False), ("7", True), ("", False),
                   ("100", True), ("3.5", False), ("0", True), ("x", False),
                   ("2025", True)]
    for i, (text, ok) in enumerate(parse_cases):
        out = f"parsed {text}" if ok else "invalid"
        bank.output(lesson, "throws-do-catch",
                    "enum ParseError: Error { case invalid }\n"
                    "func parse(_ text: String) throws -> Int {\n"
                    "    guard let value = Int(text) else { throw ParseError.invalid }\n"
                    "    return value\n}\n"
                    "do {\n"
                    f"    let value = try parse(\"{text}\")\n"
                    "    print(\"parsed \\(value)\")\n"
                    "} catch {\n    print(\"invalid\")\n}", out,
                    sd(out, "invalid" if ok else f"parsed {text}", "nil",
                       "Error"),
                    "Throws function called with try in do-catch; error jumps to catch.",
                    "Throw/catch flow.", diff(pos, i))
    try_opt = [("5", "10"), ("abc", "-1"), ("10", "20"), ("", "-1"),
               ("3", "6"), ("x", "-1"), ("7", "14"), ("no", "-1"),
               ("12", "24")]
    for i, (text, out) in enumerate(try_opt):
        bank.output(lesson, "try-optional",
                    "enum ParseError: Error { case invalid }\n"
                    "func parse(_ text: String) throws -> Int {\n"
                    "    guard let value = Int(text) else { throw ParseError.invalid }\n"
                    "    return value\n}\n"
                    f"let doubled = (try? parse(\"{text}\")).map {{ $0 * 2 }} ?? -1\n"
                    "print(doubled)", out,
                    sd(out, "-1" if out != "-1" else "0", "nil", "Error"),
                    "try? converts throw to nil optional.",
                    "Try optional.", diff(pos, i))
    results = [(True, NAMES[i]) for i in range(4)] + [(False, "network")] + \
              [(True, NAMES[i]) for i in range(4, 8)]
    for i, (ok, payload) in enumerate(results):
        if ok:
            code = ("enum LoadError: Error { case network }\n"
                    f"let result: Result<String, LoadError> = .success(\"{payload}\")\n"
                    "switch result {\n"
                    "case .success(let name): print(\"loaded \\(name)\")\n"
                    "case .failure: print(\"failed\")\n}")
            out = f"loaded {payload}"
        else:
            code = ("enum LoadError: Error { case network }\n"
                    "let result: Result<String, LoadError> = .failure(.network)\n"
                    "switch result {\n"
                    "case .success(let name): print(\"loaded \\(name)\")\n"
                    "case .failure: print(\"failed\")\n}")
            out = "failed"
        bank.output(lesson, "result-switch", code, out,
                    sd(out, payload, "success", "Error"),
                    "Result success/failure handled exhaustively by switch.",
                    "Result cases.", diff(pos, i))
    defers = [("first", "second"), ("open", "close"), ("start", "end"),
              ("lock", "unlock"), ("begin", "cleanup"), ("enter", "exit"),
              ("setup", "teardown"), ("acquire", "release"), ("init", "deinit")]
    for i, (first, second) in enumerate(defers):
        bank.output(lesson, "defer-cleanup",
                    "func process() {\n"
                    f"    defer {{ print(\"{second}\") }}\n"
                    f"    print(\"{first}\")\n}}\nprocess()",
                    f"{first}\n{second}",
                    sd(f"{first}\n{second}", f"{second}\n{first}", first,
                       second),
                    "defer runs at scope exit, after main body.",
                    "Defer at exit.", diff(pos, i))
    defer_stack = [("a", "b", "c"), ("1", "2", "3"), ("x", "y", "z"),
                   ("open", "read", "close"), ("start", "mid", "end"),
                   ("p", "q", "r"), ("one", "two", "three"),
                   ("alpha", "beta", "gamma"), ("red", "green", "blue")]
    for i, (a, b, c) in enumerate(defer_stack):
        bank.output(lesson, "defer-lifo-order",
                    "func process() {\n"
                    f"    defer {{ print(\"{a}\") }}\n"
                    f"    defer {{ print(\"{b}\") }}\n"
                    f"    print(\"{c}\")\n}}\nprocess()",
                    f"{c}\n{b}\n{a}",
                    sd(f"{c}\n{b}\n{a}", f"{a}\n{b}\n{c}", f"{c}\n{a}\n{b}",
                       c),
                    "Multiple defers run LIFO (reverse order) at scope exit.",
                    "Defer stack order.", diff(pos, i))
    rethrows = [(5, True), (-1, False), (10, True), (0, False), (3, True),
                (-5, False), (7, True), (0, False), (12, True)]
    val_fields = ["Quantity", "Amount", "Count", "Balance", "Seats",
                  "Price", "Stock", "Level", "Score"]
    for i, (value, ok) in enumerate(rethrows):
        out = f"valid {value}" if ok else "invalid"
        bank.output(lesson, "throws-validation",
                    "enum ValidationError: Error { case nonPositive }\n"
                    f"func validate{val_fields[i]}(_ value: Int) throws -> Int {{\n"
                    "    guard value > 0 else { throw ValidationError.nonPositive }\n"
                    "    return value\n}\n"
                    "do {\n"
                    f"    print(\"valid \\(try validate{val_fields[i]}({value}))\")\n"
                    "} catch {\n    print(\"invalid\")\n}", out,
                    sd(out, "invalid" if ok else f"valid {value}", "nil",
                       "Error"),
                    "Guard throws on invalid; catch handles.",
                    "Validation throw.", diff(pos, i))
    mc_rows = [
        ("throws in function signature means?",
         "Function can throw error; callers must try / handle",
         ["Function always throws", "Optional return", "Async function"],
         "Throwing function declaration.", "Throws."),
        ("try! does what on throw?",
         "Crashes runtime (force try)",
         ["Returns nil", "Returns default", "Compile error"],
         "Force try traps.", "Force try."),
        ("try? returns?",
         "Optional; nil if error thrown",
         ["Throws", "Bool", "Result"],
         "Error converted to nil.", "Try optional."),
        ("Result<Success, Failure> Failure constraint?",
         "Failure must conform to Error",
         ["Any type", "String only", "Int only"],
         "Result failure is Error type.", "Result constraint."),
        ("defer execution order multiple defers?",
         "LIFO reverse order at scope exit",
         ["FIFO", "Alphabetical", "Parallel"],
         "Stack of defers.", "Defer order."),
        ("Error protocol conformance for custom errors?",
         "Enum/struct conforming to Error, often with associated values",
         ["Class only", "String only", "NSError required"],
         "Custom error types.", "Error types."),
        ("rethrows function means?",
         "Throws only if closure argument throws",
         ["Throws twice", "Never throws", "Async throw"],
         "Higher-order throwing.", "Rethrows."),
        ("Do-catch pattern matching catch let error as MyError?",
         "Catches specific error type binding it",
         ["Catches all", "Syntax error", "Optional binding"],
         "Typed catch patterns.", "Typed catch."),
        ("Typed throws throws(MyError) Swift 6?",
         "Declares specific error type thrown, enabling exhaustive catch",
         ["Throws string", "Optional throw", "Async"],
         "Typed throws feature.", "Typed throws."),
    ]
    bank.facts(lesson, "error-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (text, ok) in enumerate(parse_cases):
        choice.append((
            f"Which code safely parses \"{text}\" with throwing parse function?",
            "do { let value = try parse(text); print(value) } catch { print(\"invalid\") }",
            ["let value = try! parse(text) always safe",
             "let value = parse(text) without try",
             "let value = try? parse(text)! force unwrap"],
            "Do-catch handles throw safely.", "Safe try.", diff(pos, i)))
    bank.facts(lesson, "error-choice", choice)
    scenarios = [
        ("File handle cleanup on all paths. Tool?",
         "defer { handle.close() } after opening",
         ["Close at end only", "Force unwrap", "Global handle"],
         "Defer guarantees cleanup.", "Defer cleanup.", 2),
        ("Expected validation failure versus exceptional IO error?",
         "Result/validation errors for expected; throws for exceptional",
         ["Always crash", "Always nil", "Print error"],
         "Model expected failures.", "Error modelling.", 3),
        ("API layer mapping errors to user messages. Design?",
         "Catch domain errors, map to friendly messages; log details",
         ["Show raw error", "Force try", "Ignore errors"],
         "Boundary translation.", "Error mapping.", 3),
        ("Callback-based API returning Result. Handling?",
         "Switch result success/failure exhaustively",
         ["Force unwrap success", "Ignore failure", "Print result"],
         "Exhaustive Result handling.", "Result switch.", 2),
        ("try? discarding error in critical payment. Guidance?",
         "Use do-catch to log/handle specific error; try? hides cause",
         ["try? always", "try! payment", "Ignore"],
         "Critical errors need details.", "Error details.", 3),
        ("Custom error with context (field name). Design?",
         "Enum case with associated values: case invalid(field: String)",
         ["String error", "Int code only", "Bool"],
         "Associated context.", "Error context.", 2),
        ("Propagating error up call stack. Approach?",
         "Mark functions throws and try at boundary handler",
         ["Catch and swallow each level", "Print each level", "Force try"],
         "Propagate to handler.", "Propagation.", 2),
        ("Resource lock release guarantee. Tool?",
         "defer { lock.unlock() } after lock()",
         ["Unlock at end only", "Global lock", "Force unwrap"],
         "Defer unlock.", "Lock defer.", 2),
        ("Converting Result to throwing. Method?",
         "try result.get() returns success or throws failure",
         ["result! ", "result.success!", "Print result"],
         "Result.get bridges to throws.", "Result get.", 3),
    ]
    bank.scenarios(lesson, "error-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Throwing functions marked throws.", True, "Signature marker.", "Throws."),
        ("try! crashes on throw.", True, "Force try trap.", "Force try."),
        ("try? returns optional nil on throw.", True, "Error to nil.", "Try?."),
        ("defer runs at scope exit.", True, "Cleanup guarantee.", "Defer."),
        ("Multiple defers run FIFO.", False, "LIFO order.", "Defer order."),
        ("Result failure must conform Error.", True, "Constraint.", "Result."),
        ("Catch can match specific error types.", True, "Pattern catch.", "Typed catch."),
        ("Errors propagate until caught.", True, "Stack unwinding.", "Propagation."),
        ("rethrows throws only if closure throws.", True, "Higher-order.", "Rethrows."),
    ]
    bank.truths(lesson, "error-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("let value = try! parse(text) // crashes invalid input",
         "Use do-catch or try? with nil handling",
         ["Freeze value", "Remove try", "debugPrint"],
         "Force try trap.",
         "Force try."),
        ("func load() throws -> Data { ... }\nlet data = load() // missing try",
         "Call with try inside do-catch or propagate throws",
         ["Freeze data", "Force unwrap", "debugPrint"],
         "Throwing call needs try.",
         "Missing try."),
        ("do { try risky() } catch { } // silent swallow",
         "Log/handle specific error or rethrow; never swallow silently",
         ["Add print for users with details", "Force try", "Freeze"],
         "Empty catch hides failure.",
         "Silent swallow."),
        ("func process() {\n    let handle = open()\n    try parse(handle)\n    handle.close()\n} // close skipped on throw",
         "defer { handle.close() } immediately after open",
         ["Close before parse", "Global handle", "Force try"],
         "Cleanup skipped on throw.",
         "Defer cleanup."),
        ("let result: Result<Int, Error> = .success(5) // Error existential issue",
         "Use concrete error type Result<Int, MyError>",
         ["Freeze result", "Use Any", "debugPrint"],
         "Failure type must be concrete Error conformer (any Error in newer Swift with care).",
         "Result type."),
        ("catch { print(error) } // shown to users with internals",
         "Log details, show friendly generic message",
         ["Show more", "Disable logging", "Force try"],
         "Information disclosure.",
         "Error display."),
        ("func validate() throws { throw \"invalid\" } // String not Error",
         "Throw custom Error enum case",
         ["Freeze", "Print string", "Return string"],
         "Only Error types throwable.",
         "Error type."),
        ("defer { print(\"cleanup\") }\nreturn value // teammate claims defer skipped on return",
         "No bug: defer runs on return exit too",
         ["Defer only on throw", "Defer never runs", "Crash"],
         "Defer scope exit guarantee.",
         "Defer return."),
        ("let value = try? parse(text)\nprint(value!) // crash invalid",
         "Handle nil optional safely with if let / ??",
         ["Freeze value", "Remove try?", "debugPrint"],
         "Force unwrap try? nil.",
         "Force unwrap."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "error-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L14 async/await & actors
def l14(bank, lesson, pos):
    seq = [(NAMES[i], CITIES[i]) for i in range(9)]
    for i, (name, city) in enumerate(seq):
        bank.output(lesson, "async-sequential-await",
                    "func fetchName() async -> String {\n"
                    f"    return \"{name}\"\n}}\n"
                    "func fetchCity() async -> String {\n"
                    f"    return \"{city}\"\n}}\n"
                    "func load() async {\n"
                    "    let name = await fetchName()\n"
                    "    let city = await fetchCity()\n"
                    "    print(\"\\(name) from \\(city)\")\n}\nawait load()",
                    f"{name} from {city}",
                    sd(f"{name} from {city}", f"{city} from {name}", name,
                       "Error"),
                    "Sequential awaits run in order; deterministic result.",
                    "Sequential await.", diff(pos, i))
    counters = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    for i, start in enumerate(counters):
        bank.output(lesson, "actor-isolated-state",
                    "actor Counter {\n    private var value = 0\n"
                    "    func increment() { value += 1 }\n"
                    "    func current() -> Int { value }\n}\n"
                    "func run() async {\n"
                    "    let counter = Counter()\n"
                    + "".join("    await counter.increment()\n"
                              for _ in range(start))
                    + "    print(await counter.current())\n}\nawait run()",
                    start, nd(start),
                    "Actor serialises access to isolated state; external calls await.",
                    "Actor isolation.", diff(pos, i))
    async_lets = [(3, 4), (10, 20), (5, 5), (100, 23), (7, 8), (1, 1),
                  (50, 50), (9, 1), (12, 12)]
    for i, (a, b) in enumerate(async_lets):
        bank.output(lesson, "async-let-parallel",
                    f"func fetchA() async -> Int {{ {a} }}\n"
                    f"func fetchB() async -> Int {{ {b} }}\n"
                    "func load() async {\n"
                    "    async let first = fetchA()\n"
                    "    async let second = fetchB()\n"
                    "    print(await first + second)\n}\nawait load()",
                    a + b, nd(a + b),
                    "async let starts child tasks concurrently; await collects results, sum deterministic.",
                    "Concurrent child tasks.", diff(pos, i))
    task_results = [NAMES[i] for i in range(9)]
    for i, name in enumerate(task_results):
        bank.output(lesson, "task-value",
                    "func load() async {\n"
                    f"    let task = Task {{ \"{name}\" }}\n"
                    "    print(await task.value)\n}\nawait load()",
                    name, sd(name, "nil", "Error", name.upper()),
                    "Task value awaited gives result.",
                    "Task result.", diff(pos, i))
    cancellations = ["download", "upload", "sync", "export", "import",
                     "backup", "fetch", "process", "render"]
    for i, op in enumerate(cancellations):
        bank.output(lesson, "task-cancellation-check",
                    "func work() async {\n"
                    "    let task = Task {\n"
                    "        do {\n"
                    "            try await Task.sleep(nanoseconds: 1_000_000_000)\n"
                    f"            print(\"{op} done\")\n"
                    "        } catch {\n"
                    f"            print(\"{op} cancelled\")\n"
                    "        }\n    }\n"
                    "    task.cancel()\n"
                    "    _ = await task.value\n}\nawait work()",
                    f"{op} cancelled",
                    sd(f"{op} cancelled", f"{op} done", "Error", "nil"),
                    "Cancelling makes Task.sleep throw CancellationError, "
                    "caught deterministically whether sleep started or not.",
                    "Cooperative cancellation.", diff(pos, i))
    main_actor = [NAMES[i] for i in range(9)]
    for i, name in enumerate(main_actor):
        bank.output(lesson, "main-actor-isolation",
                    "@MainActor\nfinal class ViewModel {\n"
                    f"    var title = \"{name}\"\n}}\n"
                    "func show() async {\n"
                    "    let vm = await ViewModel()\n"
                    "    print(await vm.title)\n}\nawait show()",
                    name, sd(name, "nil", "Error", name.upper()),
                    "@MainActor isolates state to main actor; external access awaited.",
                    "Main actor.", diff(pos, i))
    mc_rows = [
        ("async function call requires...?",
         "await at call site in async context",
         ["try only", "No marker", "Dispatch queue"],
         "Await marks suspension point.", "Await."),
        ("Actor purpose?",
         "Protect mutable state from data races via serialised isolation",
         ["Parallel execution", "UI rendering", "Database"],
         "Actor isolation serialises access.", "Actor isolation."),
        ("@MainActor purpose?",
         "Isolate code/state to main thread for UI safety",
         ["Background thread", "Parallel CPU", "Networking"],
         "UI updates on main actor.", "Main actor."),
        ("Sendable protocol means?",
         "Type safe to share across concurrency domains",
         ["Can be emailed", "Codable", "Equatable"],
         "Sendable checks data race safety.", "Sendable."),
        ("Structured concurrency async let?",
         "Child tasks scoped to parent; awaited before scope exit, cancellation propagates",
         ["Detached forever", "Threads", "Global tasks"],
         "Structured task hierarchy.", "Structured concurrency."),
        ("Task cancellation is...?",
         "Cooperative: code must check isCancelled / throw CancellationError",
         ["Preemptive kill", "Automatic rollback", "Ignored"],
         "Cooperative cancellation.", "Cancellation."),
        ("Continuation bridges...?",
         "Callback-based APIs to async/await via withCheckedContinuation",
         ["Threads to actors", "Sync to sync", "Errors to nil"],
         "Resume continuation exactly once.", "Continuation."),
        ("Data race definition?",
         "Concurrent unsynchronised access to mutable state with at least one write",
         ["Slow data", "Network race", "UI lag"],
         "Actors/Sendable prevent races.", "Data race."),
        ("Detached task Task.detached difference?",
         "Does not inherit actor context/priority from parent",
         ["Identical", "Faster always", "Synchronous"],
         "Detached loses context inheritance.", "Detached task."),
    ]
    bank.facts(lesson, "async-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, city) in enumerate(seq):
        choice.append((
            f"Which code correctly awaits async fetchName() returning {name}?",
            "let name = await fetchName()",
            ["let name = fetchName() without await in async context",
             "let name = try fetchName() only",
             "let name = fetchName().value synchronous"],
            "Await marks suspension.", "Await syntax.", diff(pos, i)))
    bank.facts(lesson, "async-choice", choice)
    scenarios = [
        ("Two independent network fetches. Concurrency approach?",
         "async let both, await together for parallelism",
         ["Sequential awaits always", "Detached tasks ignoring errors",
          "Threads with locks"],
         "Independent work concurrent.", "Parallel fetch.", 3),
        ("UI state updates from async callback. Safety?",
         "@MainActor view model / await MainActor.run",
         ["Update UI from background", "Global state", "Force unwrap"],
         "Main actor UI safety.", "UI isolation.", 3),
        ("Shared mutable cache accessed concurrently. Design?",
         "Actor encapsulating cache state",
         ["Global dictionary with races", "Class with locks everywhere manual",
          "Static var"],
         "Actor isolation protects state.", "Actor cache.", 3),
        ("Long task user navigates away. Handling?",
         "Cancel task; cooperative checks stop work",
         ["Let run forever", "Kill thread", "Ignore"],
         "Cancellation propagation.", "Cancel work.", 3),
        ("Callback API modernisation. Bridge?",
         "withCheckedThrowingContinuation wrapping callback, resume once",
         ["Semaphore blocking", "Global result", "Sleep polling"],
         "Continuation bridge.", "Continuation.", 3),
        ("Blocking main thread with semaphore wait. Problem?",
         "Deadlock / frozen UI; use async/await instead",
         ["Idiomatic", "Faster", "Required"],
         "Never block main actor.", "Blocking danger.", 3),
        ("Sendable warning passing class across tasks. Fix?",
         "Make type Sendable (immutable/final) or actor-isolate / use value type",
         ["@unchecked Sendable blindly", "Global class", "Force cast"],
         "Address race safety honestly.", "Sendable fix.", 3),
        ("Task group for dynamic number of fetches. Tool?",
         "withTaskGroup adding child tasks, collect results",
         ["async let fixed count only", "Threads", "Detached each"],
         "Dynamic structured concurrency.", "Task group.", 3),
        ("Error handling in async function. Syntax?",
         "async throws function; try await at call site",
         ["await try order reversed always", "try only", "Result only"],
         "try await combined.", "Async throws.", 2),
    ]
    bank.scenarios(lesson, "async-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("await marks possible suspension point.", True, "Suspension.", "Await."),
        ("Actors serialise isolated state access.", True, "Isolation.", "Actor."),
        ("@MainActor isolates to main thread.", True, "UI safety.", "MainActor."),
        ("Cancellation is cooperative.", True, "Check isCancelled.", "Cancellation."),
        ("async let creates child task.", True, "Structured concurrency.", "Async let."),
        ("Sendable types safe across domains.", True, "Race safety.", "Sendable."),
        ("Detached tasks inherit actor context.", False, "No inheritance.", "Detached."),
        ("Continuations must resume exactly once.", True, "Checked continuation.", "Continuation."),
        ("Data races prevented by actor isolation.", True, "Serialised access.", "Races."),
    ]
    bank.truths(lesson, "async-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("func load() async {\n    let name = fetchName() // missing await\n}",
         "Add await: let name = await fetchName()",
         ["Add try only", "Freeze name", "debugPrint"],
         "Async call needs await.",
         "Missing await."),
        ("class Cache {\n    var store: [String: Int] = [:]\n} // accessed from many tasks, races",
         "Make Cache an actor to isolate store",
         ["Global cache", "Freeze store", "Force unwrap"],
         "Unsynchronised mutable state race.",
         "Actor isolation."),
        ("@MainActor class ViewModel { var title = \"\" }\nfunc update() {\n    vm.title = \"x\" // from nonisolated context without await\n}",
         "Await main-actor access or mark update @MainActor",
         ["Force unwrap", "Global vm", "debugPrint"],
         "Actor isolation violation.",
         "MainActor access."),
        ("let task = Task { await longWork() }\n// never cancelled on disappear",
         "Store task and cancel on disappear; work checks cancellation",
         ["Detached task", "Freeze task", "Sleep"],
         "Lifecycle cancellation.",
         "Task lifecycle."),
        ("withCheckedContinuation { continuation in\n    fetch { result in\n        continuation.resume(returning: result)\n        continuation.resume(returning: result)\n    }\n}",
         "Resume continuation exactly once; guard double callback",
         ["Resume thrice", "Freeze", "debugPrint"],
         "Double resume crashes.",
         "Continuation once."),
        ("DispatchSemaphore(value: 0).wait() on main thread waiting async result // deadlock",
         "Use async/await instead of blocking semaphore",
         ["Increase semaphore", "Freeze", "Global"],
         "Blocking main actor deadlock.",
         "Blocking danger."),
        ("final class Box: @unchecked Sendable { var value: Int } // mutable shared, unchecked lie",
         "Make immutable Sendable, actor-isolate, or synchronise honestly",
         ["Add more unchecked", "Global box", "Force cast"],
         "Unchecked Sendable hides race.",
         "Sendable honesty."),
        ("async let a = fetchA()\nasync let b = fetchB()\nprint(a + b) // missing await",
         "Await both: print(await a + b) — await applies to expression",
         ["Freeze a", "Try only", "debugPrint"],
         "Async let values need await.",
         "Async let await."),
        ("actor Counter { var value = 0 }\nlet c = Counter()\nprint(c.value) // isolated access without await",
         "Await actor property: print(await c.value) or make nonisolated immutable",
         ["Force unwrap", "Global counter", "debugPrint"],
         "Actor-isolated access requires await.",
         "Actor access."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "async-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L15 testing
def l15(bank, lesson, pos):
    discounts = [(100, 20, 80), (50, 10, 45), (200, 25, 150), (80, 50, 40),
                 (60, 0, 60), (120, 10, 108), (90, 33, 60), (40, 25, 30),
                 (150, 20, 120)]
    # note 90 with 33% -> 60.3; use integer percent formula (100-p)/100 trunc? define applyDiscount integer math
    discounts = [(100, 20), (50, 10), (200, 25), (80, 50), (60, 0),
                 (120, 10), (90, 10), (40, 25), (150, 20)]
    for i, (total, percent) in enumerate(discounts):
        expected = total * (100 - percent) // 100
        bank.output(lesson, "swift-testing-expect",
                    "import Testing\n\n"
                    "@Test func calculatesDiscount() {\n"
                    f"    let total = applyDiscount({total}, percent: {percent})\n"
                    f"    #expect(total == {expected})\n}}\n"
                    "// applyDiscount returns total reduced by percent. Result?",
                    "Pass", sd("Pass", "Fail", "Error", "Skipped"),
                    f"{total} reduced by {percent}% is {expected}; #expect passes.",
                    "Discount arithmetic.", diff(pos, i))
    xct_cases = [
        ("XCTAssertEqual(5, 2 + 3)", "Pass"),
        ("XCTAssertEqual(5, 6)", "Fail"),
        ("XCTAssertTrue(1 == 1)", "Pass"),
        ("XCTAssertFalse(2 < 1)", "Pass"),
        ("XCTAssertNil(nil as Int?)", "Pass"),
        ("XCTAssertEqual([1, 2], [2, 1])", "Fail"),
        ("XCTAssertThrowsError(try parse(\"abc\"))", "Pass"),
        ("XCTAssertGreaterThan(10, 5)", "Pass"),
        ("XCTAssertEqual(\"a\", \"b\")", "Fail"),
    ]
    for i, (assertion, out) in enumerate(xct_cases):
        bank.output(lesson, "xctest-assertions",
                    f"// XCTest case\n{assertion}\n// Test result?", out,
                    sd(out, "Fail" if out == "Pass" else "Pass", "Error",
                       "Skipped"),
                    "XCTAssert family checks conditions; failure records test failure.",
                    "Assertion semantics.", diff(pos, i))
    doubles = [NAMES[i] for i in range(9)]
    for i, name in enumerate(doubles):
        bank.output(lesson, "test-fake-service",
                    "protocol AuthService {\n"
                    "    func login() async throws -> Bool\n}\n"
                    "struct FakeAuthService: AuthService {\n"
                    "    func login() async throws -> Bool { true }\n}\n"
                    "@MainActor final class LoginViewModel {\n"
                    "    private let auth: AuthService\n"
                    "    init(auth: AuthService) { self.auth = auth }\n"
                    "    func login() async -> String {\n"
                    "        (try? await auth.login()) == true ? \"welcome\" : \"denied\"\n"
                    "    }\n}\n"
                    f"// Fake used in test for {name}:\n"
                    "let vm = await LoginViewModel(auth: FakeAuthService())\n"
                    "print(await vm.login())",
                    "welcome", sd("welcome", "denied", "Error", name),
                    "Fake auth returns true; view model reports welcome without network.",
                    "Fake dependency.", diff(pos, i))
    params = [(2, 3, 5), (2, 3, 6), (10, 10, 20), (1, 1, 3), (5, 5, 10),
              (7, 8, 15), (7, 8, 14), (0, 5, 5), (3, 4, 8)]
    for i, (a, b, expected) in enumerate(params):
        out = "Pass" if a + b == expected else "Fail"
        bank.output(lesson, "swift-testing-parameterized",
                    "import Testing\n\n"
                    f"@Test(arguments: [({a}, {b}, {expected})])\n"
                    "func adds(a: Int, b: Int, expected: Int) {\n"
                    "    #expect(a + b == expected)\n}\n// Result for this case?",
                    out, sd(out, "Fail" if out == "Pass" else "Pass",
                            "Error", "Skipped"),
                    f"Parameterized case {a}+{b} versus expected {expected}.",
                    "Case arithmetic.", diff(pos, i))
    setups = [1, 2, 3, 5, 8, 10, 0, 4, 6]
    for i, n in enumerate(setups):
        bank.output(lesson, "xctest-setup",
                    "final class CounterTests: XCTestCase {\n"
                    "    var counter: Counter!\n"
                    "    override func setUp() {\n"
                    f"        counter = Counter(value: {n})\n    }}\n"
                    "    func testIncrement() {\n"
                    "        counter.increment()\n"
                    f"        XCTAssertEqual(counter.value, {n+1})\n    }}\n}}\n"
                    "// Result?", "Pass",
                    sd("Pass", "Fail", "Error", "Skipped"),
                    "setUp runs before each test creating fresh fixture.",
                    "Fresh fixture.", diff(pos, i))
    async_tests = [NAMES[i] for i in range(9)]
    for i, name in enumerate(async_tests):
        bank.output(lesson, "async-test",
                    "import Testing\n\n"
                    "@Test func loadsName() async throws {\n"
                    f"    let name = await fetchName() // returns \"{name}\"\n"
                    f"    #expect(name == \"{name}\")\n}}\n// Result?",
                    "Pass", sd("Pass", "Fail", "Error", "Skipped"),
                    "Async test awaits fetch; expectation matches.",
                    "Async test.", diff(pos, i))
    mc_rows = [
        ("XCTest test discovery?",
         "XCTestCase subclass, methods starting with test",
         ["Any function", "@Test only in XCTest", "Main function"],
         "Test prefix discovery.", "Discovery."),
        ("Swift Testing framework markers?",
         "@Test functions and #expect / #require macros",
         ["XCTAssert only", "describe/it", "assert() only"],
         "Modern Swift Testing.", "Swift Testing."),
        ("#expect versus #require?",
         "#expect records failure and continues; #require throws/stops if fails (unwraps optional)",
         ["Identical", "#require continues", "#expect crashes"],
         "Require for prerequisites.", "Expect versus require."),
        ("setUp / tearDown in XCTest?",
         "Run before/after each test for fixture isolation",
         ["Once per suite only", "Never", "After all tests only"],
         "Per-test fixtures.", "Setup teardown."),
        ("Test double fake versus mock/stub?",
         "Fake is working lightweight implementation; stub canned answers; mock verifies interactions",
         ["Identical", "Fake is real service", "Mock is database"],
         "Double taxonomy.", "Test doubles."),
        ("Code coverage measures?",
         "Lines executed by tests; not assertion quality",
         ["Bug absence", "Performance", "Test count"],
         "Coverage finds untested code.", "Coverage."),
        ("Flaky test definition?",
         "Non-deterministic pass/fail from time/network/order/randomness",
         ["Slow test", "Skipped test", "UI test"],
         "Flakiness destroys trust.", "Flaky."),
        ("Parameterized tests benefit?",
         "Same logic verified across many input cases declaratively",
         ["Faster always", "No assertions", "Coverage only"],
         "Case tables.", "Parameterized."),
        ("UI tests versus unit tests?",
         "UI tests drive app interface (slow, brittle); unit tests isolate logic fast",
         ["Identical", "Unit tests drive UI", "UI tests faster"],
         "Test pyramid.", "Test levels."),
    ]
    bank.facts(lesson, "testing-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (total, percent) in enumerate(discounts):
        expected = total * (100 - percent) // 100
        choice.append((
            f"Which Swift Testing expectation verifies discount {total} at {percent}% equals {expected}?",
            f"#expect(applyDiscount({total}, percent: {percent}) == {expected})",
            [f"#expect(applyDiscount({total}, percent: {percent}) == {expected + 1})",
             f"XCTAssertTrue(true) as Swift Testing",
             f"print(applyDiscount({total}, percent: {percent}))"],
            "#expect with correct expected value.", "Expectation.", diff(pos, i)))
    bank.facts(lesson, "testing-choice", choice)
    scenarios = [
        ("Bug fix regression protection. First step?",
         "Write failing test reproducing bug, fix, watch pass",
         ["Fix and hope", "Print debugging", "Skip test"],
         "Red-green-refactor.", "Regression test.", 2),
        ("Testing view model with network service. Approach?",
         "Inject fake service via protocol; assert state changes",
         ["Real network in tests", "Disable view model", "Mock view model itself"],
         "Fake dependency.", "Fake service.", 2),
        ("Tests pass alone fail together. Cause?",
         "Shared state/order dependence; isolate fixtures",
         ["XCTest bug", "Too many assertions", "Coverage"],
         "Isolation failure.", "Shared state.", 3),
        ("Many input/output combos. Structure?",
         "Parameterized @Test(arguments:) cases",
         ["Copy-paste tests", "One giant test", "Print outputs"],
         "Data-driven tests.", "Parameterized.", 2),
        ("Time-dependent logic flaky. Fix?",
         "Inject clock/date provider; control time in tests",
         ["Sleep", "Retry until pass", "Delete tests"],
         "Control time.", "Fake clock.", 3),
        ("Async code testing. Approach?",
         "Async test function with await; expectations after completion",
         ["Sleep and assert", "Force unwrap task", "Ignore async"],
         "Async tests await.", "Async testing.", 2),
        ("CI suite slow. Strategy?",
         "Parallelise, profile slowest, split unit/UI, remove sleeps/network",
         ["Delete tests", "Run weekly", "Retries everywhere"],
         "Fast feedback.", "Speed suite.", 3),
        ("Optional prerequisite in test. Macro?",
         "#require(optional) unwraps or fails test early",
         ["Force unwrap optional!", "#expect(optional != nil) then force unwrap",
          "Ignore nil"],
         "Require unwraps safely.", "Require macro.", 2),
        ("Legacy code change safety. Approach?",
         "Characterisation tests around current behaviour first",
         ["Rewrite blind", "Manual only", "Tests after ship"],
         "Safety net.", "Characterisation.", 3),
    ]
    bank.scenarios(lesson, "testing-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("XCTest methods start with test.", True, "Discovery prefix.", "XCTest."),
        ("@Test marks Swift Testing tests.", True, "Modern framework.", "Swift Testing."),
        ("#require stops test on failure.", True, "Prerequisite macro.", "Require."),
        ("setUp runs before each test.", True, "Fresh fixture.", "Setup."),
        ("Coverage guarantees no bugs.", False, "Assertion quality matters.", "Coverage."),
        ("Fakes replace external services.", True, "Test doubles.", "Fakes."),
        ("Async tests can await.", True, "Async test functions.", "Async tests."),
        ("Parameterized tests run multiple cases.", True, "Arguments.", "Parameterized."),
        ("UI tests are faster than unit tests.", False, "UI slower/brittle.", "Test levels."),
    ]
    bank.truths(lesson, "testing-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("func addsNumbers() {\n    XCTAssertEqual(add(2, 3), 5)\n} // XCTest never runs",
         "Name testAddsNumbers for XCTest discovery, or @Test in Swift Testing",
         ["Make static", "Print result", "Remove assert"],
         "Discovery naming.",
         "Test naming."),
        ("#expect(result == \"5\") // result is Int 5",
         "Compare with Int: #expect(result == 5)",
         ["Use truthy", "Print result", "Remove expectation"],
         "Type-sensitive expectation.",
         "Strict equality."),
        ("let user = try! #require(optionalUser) // misuse / crash risk confusion",
         "Use let user = try #require(optionalUser) in throwing test",
         ["Force unwrap everywhere", "Freeze user", "Print user"],
         "Require throws on nil, handled by test framework.",
         "Require usage."),
        ("Shared global state mutated across tests; order-dependent failures",
         "Isolate state in setUp/tearDown; inject dependencies",
         ["Fix order forever", "Retries", "Delete failing test"],
         "Test isolation.",
         "Shared state."),
        ("sleep(5) in test waiting async job",
         "Await async work / expectation with timeout deterministically",
         ["Sleep longer", "Retry test", "Delete assertion"],
         "Sleeps slow/flake.",
         "Deterministic async."),
        ("XCTAssertTrue(result == 5) // poor failure message",
         "XCTAssertEqual(result, 5) for clear diff",
         ["Print result", "Assert false", "Remove test"],
         "Specific assertions diagnose.",
         "Assertion clarity."),
        ("Real network call in unit test; flaky offline CI",
         "Inject fake service; reserve network for integration tests",
         ["Retry network", "Freeze network", "Print response"],
         "Network flakiness.",
         "Fake dependency."),
        ("@Test func works() { #expect(true) } // tautology",
         "Assert real behaviour of code under test",
         ["More tautologies", "Print", "Freeze"],
         "False confidence.",
         "Meaningful assertions."),
        ("func testAsync() {\n    Task { await load(); XCTAssertTrue(loaded) }\n} // test ends before task",
         "Make test async and await load directly",
         ["Sleep", "Force unwrap", "Global loaded"],
         "Unawaited task race.",
         "Async test."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "testing-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L16 MVVM & DI
def l16(bank, lesson, pos):
    logins = [(True, NAMES[i]) for i in range(4)] + [(False, NAMES[4])] + \
             [(True, NAMES[i]) for i in range(5, 9)]
    for i, (ok, name) in enumerate(logins):
        out = f"welcome {name}" if ok else "denied"
        bank.output(lesson, "mvvm-login-flow",
                    "protocol AuthService {\n    func login() async throws -> Bool\n}\n"
                    "struct FakeAuth: AuthService {\n"
                    f"    func login() async throws -> Bool {{ {str(ok).lower()} }}\n}}\n"
                    "@MainActor final class LoginViewModel {\n"
                    "    private let auth: AuthService\n"
                    "    var message = \"\"\n"
                    "    init(auth: AuthService) { self.auth = auth }\n"
                    "    func login(name: String) async {\n"
                    "        let success = (try? await auth.login()) ?? false\n"
                    "        message = success ? \"welcome \\(name)\" : \"denied\"\n"
                    "    }\n}\n"
                    "let vm = await LoginViewModel(auth: FakeAuth())\n"
                    f"await vm.login(name: \"{name}\")\n"
                    "print(await vm.message)",
                    out, sd(out, "denied" if ok else f"welcome {name}",
                            "Error", name),
                    "ViewModel uses injected auth service; state message updates.",
                    "MVVM flow.", diff(pos, i))
    states = [("loading", "Loading..."), ("loaded", "Content"),
              ("failed", "Error"), ("idle", "Ready"), ("loading", "Loading..."),
              ("loaded", "Content"), ("idle", "Ready"), ("failed", "Error"),
              ("loaded", "Content")]
    contexts = ["profile", "feed", "search", "home", "cart", "orders",
                "settings", "inbox", "detail"]
    for i, (state, out) in enumerate(states):
        bank.output(lesson, "mvvm-state-enum",
                    "enum ViewState {\n    case idle, loading, loaded, failed\n}\n"
                    f"let state: ViewState = .{state} // {contexts[i]} screen\n"
                    "switch state {\n"
                    "case .idle: print(\"Ready\")\n"
                    "case .loading: print(\"Loading...\")\n"
                    "case .loaded: print(\"Content\")\n"
                    "case .failed: print(\"Error\")\n}", out,
                    sd(out, *[x for x in ["Ready", "Loading...", "Content", "Error"] if x != out]),
                    "Enum view state handled exhaustively.",
                    "State switch.", diff(pos, i))
    repos = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(repos):
        bank.output(lesson, "repository-injection",
                    "protocol UserRepository {\n    func fetchName() -> String\n}\n"
                    "struct FakeRepo: UserRepository {\n"
                    f"    func fetchName() -> String {{ \"{name}\" }}\n}}\n"
                    "@MainActor final class ProfileViewModel {\n"
                    "    private let repo: UserRepository\n"
                    "    init(repo: UserRepository) { self.repo = repo }\n"
                    "    var title: String { repo.fetchName() }\n}\n"
                    "let vm = await ProfileViewModel(repo: FakeRepo())\n"
                    "print(await vm.title)",
                    name, sd(name, role, "nil", "Error"),
                    "Repository injected; fake returns canned name.",
                    "Injected repository.", diff(pos, i))
    transforms = [(10, 12), (100, 120), (5, 6), (50, 60), (20, 24),
                  (200, 240), (15, 18), (80, 96), (25, 30)]
    for i, (amount, taxed) in enumerate(transforms):
        bank.output(lesson, "viewmodel-transformation",
                    "@MainActor final class PriceViewModel {\n"
                    "    func total(amount: Int) -> Int {\n"
                    "        amount * 120 / 100\n    }\n}\n"
                    f"let vm = await PriceViewModel()\n"
                    f"print(await vm.total(amount: {amount}))",
                    taxed, nd(taxed),
                    "ViewModel transforms model data for display (tax included).",
                    "Display transformation.", diff(pos, i))
    bindings = [(NAMES[i], CITIES[i]) for i in range(9)]
    for i, (name, city) in enumerate(bindings):
        bank.output(lesson, "observable-state-update",
                    "@MainActor final class SearchViewModel {\n"
                    "    var query = \"\"\n"
                    "    var resultCount = 0\n"
                    "    func search(_ text: String) {\n"
                    "        query = text\n"
                    "        resultCount = text.count\n    }\n}\n"
                    f"let vm = await SearchViewModel()\n"
                    f"await vm.search(\"{city}\")\n"
                    "print(await vm.resultCount)",
                    len(city), nd(len(city)),
                    "ViewModel state updates from user action; view observes changes.",
                    "State update.", diff(pos, i))
    coordinators = ["home", "profile", "settings", "cart", "search",
                    "detail", "login", "checkout", "inbox"]
    for i, route in enumerate(coordinators):
        bank.output(lesson, "coordinator-navigation",
                    "enum Route {\n    case home, profile, settings, cart, search, detail, login, checkout, inbox\n}\n"
                    f"let route: Route = .{route}\n"
                    "print(\"navigate to \\(route)\")",
                    f"navigate to {route}",
                    sd(f"navigate to {route}", route, "home", "Error"),
                    "Coordinator route enum describes navigation destination.",
                    "Route value.", diff(pos, i))
    mc_rows = [
        ("MVVM roles?",
         "Model data, View displays, ViewModel transforms/handles presentation logic",
         ["Model view controller", "View owns networking", "ViewModel renders pixels"],
         "Separation of concerns.", "MVVM roles."),
        ("Dependency injection via initializer benefit?",
         "Dependencies explicit, replaceable with fakes in tests/previews",
         ["Hidden globals", "Faster always", "No protocols needed"],
         "Explicit dependencies.", "DI benefit."),
        ("@Observable macro (iOS 17+) purpose?",
         "Observation framework: views update when observed properties change",
         ["Database", "Networking", "Codable"],
         "Modern observation.", "Observable."),
        ("ObservableObject + @Published (Combine) role?",
         "ViewModel publishes changes; SwiftUI view observes via @StateObject/@ObservedObject",
         ["Model persistence", "Routing", "Testing"],
         "Combine observation.", "Published."),
        ("@State versus @Binding?",
         "@State owns local view state; @Binding references parent's state",
         ["Identical", "Binding owns", "State is global"],
         "State ownership.", "State/Binding."),
        ("@StateObject versus @ObservedObject?",
         "StateObject owns lifecycle creation; ObservedObject receives existing",
         ["Identical", "Observed creates", "StateObject is binding"],
         "Ownership lifecycle.", "Object ownership."),
        ("Repository pattern in app architecture?",
         "Abstracts data source (network/cache/DB) behind protocol",
         ["UI layout", "Navigation", "Testing only"],
         "Data abstraction.", "Repository."),
        ("Coordinator pattern handles?",
         "Navigation flow separate from view controllers/views",
         ["Data fetching", "Layout", "Persistence"],
         "Navigation coordination.", "Coordinator."),
        ("ViewModel should avoid importing?",
         "UIKit/SwiftUI view specifics where possible for testability (platform-independent logic)",
         ["Foundation always", "Protocols", "Models"],
         "Keep VM testable.", "VM independence."),
    ]
    bank.facts(lesson, "mvvm-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, role) in enumerate(repos):
        choice.append((
            f"Which ViewModel design allows testing profile for {name} without network?",
            "init(repo: UserRepository) injected protocol; fake in tests",
            ["Hard-coded URLSession inside ViewModel", "Global singleton repo",
             "View fetches directly"],
            "Protocol injection enables fakes.", "Inject repository.",
            diff(pos, i)))
    bank.facts(lesson, "mvvm-choice", choice)
    scenarios = [
        ("View contains networking + formatting + navigation. Refactor?",
         "Extract ViewModel for logic, service/repository for data, coordinator for navigation",
         ["Add more view code", "Global state", "Force unwrap"],
         "Separate concerns.", "MVVM refactor.", 3),
        ("SwiftUI preview needs sample data without network. Approach?",
         "Inject fake repository / preview ViewModel with stub data",
         ["Real network in preview", "Disable preview", "Global mock flag"],
         "Preview injection.", "Preview fakes.", 2),
        ("State ownership confusion causing view resets. Guidance?",
         "Owner uses @State/@StateObject; child receives @Binding/@ObservedObject",
         ["Every view @StateObject same model", "Global state", "Force unwrap"],
         "Single source of truth ownership.", "State ownership.", 3),
        ("Navigation logic scattered in views. Pattern?",
         "Coordinator / router enum handling destinations",
         ["Global navigation flag", "View pushes itself everywhere",
          "Notification center only"],
         "Centralised navigation.", "Coordinator.", 3),
        ("ViewModel growing huge (god object). Refactor?",
         "Split by feature/responsibility; extract services/use cases",
         ["Add extensions only", "Global VM", "Freeze"],
         "Decompose VM.", "Split ViewModel.", 3),
        ("Business logic in SwiftUI view body. Problem?",
         "Hard to test/reuse; move to ViewModel/model",
         ["Idiomatic", "Faster", "Required"],
         "Views declarative display.", "Logic placement.", 2),
        ("Dependency graph construction. Approach?",
         "Composition root / factory assembling dependencies at app start",
         ["Service locator globals everywhere", "Each view creates services",
          "Singletons all"],
         "Composition root.", "DI graph.", 3),
        ("Loading/error/empty states in UI. Model?",
         "Enum view state exhaustive switch in view",
         ["Boolean flags combination", "Optional data only ambiguous",
          "String status"],
         "Enum state precise.", "View state enum.", 2),
        ("Testing ViewModel async load. Approach?",
         "Fake repository, await load(), assert state transitions",
         ["Real network", "Sleep", "UI test only"],
         "Deterministic fake.", "VM testing.", 2),
    ]
    bank.scenarios(lesson, "mvvm-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("ViewModel transforms model for view.", True, "Presentation logic.", "MVVM."),
        ("DI via initializer enables fakes.", True, "Replaceable deps.", "DI."),
        ("@State owns local view state.", True, "Ownership.", "State."),
        ("@Binding owns state.", False, "References parent state.", "Binding."),
        ("Repository abstracts data source.", True, "Persistence abstraction.", "Repository."),
        ("Coordinator handles navigation.", True, "Flow coordination.", "Coordinator."),
        ("Views should contain networking logic.", False, "Extract services/VM.", "Separation."),
        ("@MainActor ViewModel protects UI state.", True, "Main isolation.", "MainActor VM."),
        ("Enum view state exhaustive.", True, "State switch.", "View state."),
    ]
    bank.truths(lesson, "mvvm-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("struct ContentView: View {\n    var body: some View {\n        Text(fetchFromNetwork()) // side effect in body\n    }\n}",
         "Move fetching to ViewModel task/onAppear async load; body should be pure",
         ["Freeze view", "Global fetch", "Force unwrap"],
         "View body side effects / repeated calls.",
         "Pure view body."),
        ("@ObservedObject var viewModel = LoginViewModel() // recreated on view redraw",
         "Use @StateObject for owned ViewModel lifecycle",
         ["Global VM", "Freeze VM", "debugPrint"],
         "Ownership lifecycle bug.",
         "StateObject ownership."),
        ("class ViewModel {\n    let service = RealNetworkService() // hard-coded\n}",
         "Inject service protocol via initializer with default",
         ["Global service", "Freeze VM", "Force unwrap"],
         "Untestable hard-coded dependency.",
         "Inject dependency."),
        ("var isLoading = false\nvar hasError = false\nvar data: [Item]? // ambiguous state combos",
         "Model enum ViewState loading/loaded/failed/idle",
         ["More booleans", "Global state", "Freeze"],
         "Boolean flag state explosion.",
         "Enum state."),
        ("Singleton.shared.currentUser accessed everywhere in ViewModels",
         "Inject session/user provider dependency explicitly",
         ["More singletons", "Freeze singleton", "Global state"],
         "Hidden global coupling.",
         "Explicit dependencies."),
        ("ViewModel imports UIKit and presents alerts directly",
         "Expose state/events; view/coordinator presents UI",
         ["Freeze VM", "Global alert", "Force unwrap"],
         "VM UI coupling harms testability.",
         "Separation."),
        ("@State var viewModel: ViewModel // wrong wrapper for ObservableObject",
         "Use @StateObject for ObservableObject ownership, or @State with @Observable",
         ["Freeze VM", "Global VM", "debugPrint"],
         "Property wrapper mismatch.",
         "Wrapper choice."),
        ("Navigation via NotificationCenter posts scattered in views",
         "Coordinator/router with typed routes",
         ["More notifications", "Global flag", "Force unwrap"],
         "Untyped navigation spaghetti.",
         "Coordinator."),
        ("Preview crashes due to real network dependency in ViewModel init",
         "Inject fake repository for previews/tests",
         ["Disable preview", "Global mock", "Force unwrap"],
         "Preview dependency injection.",
         "Preview fakes."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "mvvm-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L17 production practices
def l17(bank, lesson, pos):
    defers = [("open", "close"), ("lock", "unlock"), ("start", "end"),
              ("begin", "cleanup"), ("enter", "exit"), ("setup", "teardown"),
              ("acquire", "release"), ("connect", "disconnect"),
              ("register", "unregister")]
    for i, (first, second) in enumerate(defers):
        bank.output(lesson, "defer-resource-cleanup",
                    "func process() {\n"
                    f"    print(\"{first}\")\n"
                    f"    defer {{ print(\"{second}\") }}\n"
                    "    print(\"work\")\n}\nprocess()",
                    f"{first}\nwork\n{second}",
                    sd(f"{first}\nwork\n{second}", f"{first}\n{second}\nwork",
                       f"work\n{second}", first),
                    "defer cleanup runs at scope exit after work.",
                    "Defer cleanup.", diff(pos, i))
    codable = [(NAMES[i], 20 + i) for i in range(9)]
    for i, (name, age) in enumerate(codable):
        bank.output(lesson, "codable-decode",
                    "import Foundation\n"
                    "struct User: Codable {\n    let name: String\n"
                    "    let age: Int\n}\n"
                    f"let json = \"{{\\\"name\\\": \\\"{name}\\\", \\\"age\\\": {age}}}\"\n"
                    "let user = try! JSONDecoder().decode(User.self, from: Data(json.utf8))\n"
                    "print(\"\\(user.name):\\(user.age)\")",
                    f"{name}:{age}",
                    sd(f"{name}:{age}", f"{age}:{name}", name, "Error"),
                    "Codable struct decodes JSON matching property names/types.",
                    "JSON decoding.", diff(pos, i))
    coding_keys = [(NAMES[i], f"{NAMES[i].lower()}@example.com") for i in range(9)]
    for i, (name, email) in enumerate(coding_keys):
        bank.output(lesson, "codable-coding-keys",
                    "import Foundation\n"
                    "struct User: Codable {\n    let name: String\n"
                    "    let emailAddress: String\n"
                    "    enum CodingKeys: String, CodingKey {\n"
                    "        case name\n"
                    "        case emailAddress = \"email_address\"\n    }\n}\n"
                    f"let json = \"{{\\\"name\\\": \\\"{name}\\\", \\\"email_address\\\": \\\"{email}\\\"}}\"\n"
                    "let user = try! JSONDecoder().decode(User.self, from: Data(json.utf8))\n"
                    "print(user.emailAddress)", email,
                    sd(email, name, "nil", "Error"),
                    "CodingKeys maps snake_case JSON to camelCase property.",
                    "Key mapping.", diff(pos, i))
    weak_cases = [NAMES[i] for i in range(9)]
    for i, name in enumerate(weak_cases):
        bank.output(lesson, "weak-self-closure",
                    "final class Loader {\n"
                    f"    var name = \"{name}\"\n"
                    "    func load(completion: @escaping () -> Void) {\n"
                    "        completion()\n    }\n"
                    "    func start() {\n"
                    "        load { [weak self] in\n"
                    "            guard let self else { return }\n"
                    "            print(self.name)\n        }\n    }\n}\n"
                    "Loader().start()",
                    name, sd(name, "nil", "Error", name.upper()),
                    "[weak self] avoids retain cycle; guard let self unwraps if alive.",
                    "Weak capture.", diff(pos, i))
    access = ["private", "fileprivate", "internal", "public", "open",
              "private", "internal", "public", "fileprivate"]
    contexts = ["helper", "cache", "service", "api", "baseClass", "state",
                "config", "client", "validator"]
    for i, level in enumerate(access):
        decl = "class" if level == "open" else "struct"
        bank.output(lesson, "access-control-levels",
                    f"{decl} Settings {{\n"
                    f"    {level} var {contexts[i]} = \"{contexts[i]}-value\"\n"
                    f"    func reveal() -> String {{ {contexts[i]} }}\n}}\n"
                    "print(Settings().reveal())",
                    f"{contexts[i]}-value",
                    sd(f"{contexts[i]}-value", level, contexts[i], "Error"),
                    f"{level} restricts direct access to {contexts[i]}; "
                    "the type's own method can still read it.",
                    "Access level scope.", diff(pos, i))
    json_rows = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(json_rows):
        out = '{\"name\":\"' + name + '\",\"role\":\"' + role + '\"}'
        bank.output(lesson, "production-json-encoding",
                    "import Foundation\n"
                    "struct User: Codable { let name: String; let role: String }\n"
                    "let encoder = JSONEncoder()\n"
                    "encoder.outputFormatting = [.sortedKeys]\n"
                    f"let user = User(name: \"{name}\", role: \"{role}\")\n"
                    "let data = try! encoder.encode(user)\n"
                    "print(String(data: data, encoding: .utf8)!)",
                    out, sd(out, '{\"role\":\"' + role + '\",\"name\":\"' + name + '\"}',
                            name, "Error"),
                    "Codable + JSONEncoder with .sortedKeys gives stable, "
                    "deterministic output for logging, caching and tests.",
                    "Sorted keys, alphabetical.", diff(pos, i))
    mc_rows = [
        ("OSLog privacy for user data?",
         "Mark sensitive interpolations private: logger.info(\"\\(email, privacy: .private)\")",
         ["Log passwords plain", "Print all", "Disable logging"],
         "Unified logging privacy redaction.", "Log privacy."),
        ("defer purpose in production code?",
         "Guaranteed cleanup (close/unlock) on all exit paths",
         ["Delay execution", "Async task", "Optional handling"],
         "Scope-exit cleanup.", "Defer cleanup."),
        ("weak versus unowned reference?",
         "weak becomes nil on dealloc (optional); unowned assumes lifetime, crashes if dangling",
         ["Identical", "unowned optional", "weak crashes"],
         "Weak safer default.", "Weak/unowned."),
        ("Access control default level?",
         "internal (module-wide)",
         ["private", "public", "open"],
         "Internal default.", "Default access."),
        ("public versus open?",
         "public usable outside module; open also subclassable/overridable outside",
         ["Identical", "open is private", "public subclassable everywhere"],
         "Open widest access.", "Public/open."),
        ("Codable synthesis requirement?",
         "All properties Codable; CodingKeys for name mapping",
         ["Class only", "Manual always", "String only"],
         "Synthesised Codable.", "Codable synthesis."),
        ("Force unwrap in production guidance?",
         "Avoid; guard/optional handling, crash only for programmer invariants with justification",
         ["Use everywhere", "Faster", "Required"],
         "Crash avoidance.", "Force unwrap."),
        ("ARC retain cycle cause?",
         "Strong reference cycle prevents deallocation (closure capturing self, delegate strong)",
         ["Weak references", "Value types", "Defer"],
         "Break cycle with weak.", "Retain cycle."),
        ("SwiftLint / SwiftFormat purpose?",
         "Enforce style consistency automatically in CI",
         ["Compile code", "Test logic", "Deploy app"],
         "Style automation.", "Lint/format."),
    ]
    bank.facts(lesson, "production-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, age) in enumerate(codable):
        choice.append((
            f"Which struct decodes JSON {{\"name\": \"{name}\", \"age\": {age}}}?",
            "struct User: Codable {\n    let name: String\n    let age: Int\n}",
            ["struct User {\n    let name: String\n    let age: String\n}",
             "class User: Codable without properties",
             "enum User: Codable { case name, age }"],
            "Codable properties match JSON keys/types.", "Codable struct.",
            diff(pos, i)))
    bank.facts(lesson, "production-choice", choice)
    scenarios = [
        ("Logging user email in production. Safe?",
         "OSLog with privacy: .private redaction; never log secrets",
         ["print email/password", "Log token plain", "Disable all logs"],
         "Privacy-aware logging.", "Log privacy.", 3),
        ("Closure stored property capturing self strongly. Fix?",
         "[weak self] capture list with guard let self",
         ["Force unwrap self", "Static self", "Global closure"],
         "Break retain cycle.", "Weak self.", 3),
        ("API JSON snake_case keys to camelCase model. Tool?",
         "CodingKeys mapping or decoder keyDecodingStrategy .convertFromSnakeCase",
         ["Rename JSON manually", "Force unwrap", "Dictionary casts"],
         "Key strategy mapping.", "Coding keys.", 2),
        ("Resource cleanup on throw paths. Tool?",
         "defer cleanup immediately after acquiring resource",
         ["Cleanup at end only", "Global cleanup", "Force try"],
         "Defer guarantee.", "Defer.", 2),
        ("Internal helper should not be public API. Access?",
         "private/fileprivate/internal as narrow as possible",
         ["public/open", "Global", "Force unwrap"],
         "Narrow access control.", "Access control.", 2),
        ("Crash reports from force unwraps. Prevention?",
         "Audit force unwraps, replace with guard/optional handling, lint rule",
         ["More force unwraps", "Disable crash reporting", "Print"],
         "Eliminate crash paths.", "Force unwrap audit.", 3),
        ("Date decoding from ISO8601 API. Setup?",
         "JSONDecoder dateDecodingStrategy = .iso8601",
         ["String dates everywhere", "Force unwrap dates", "Manual split"],
         "Decoder strategy.", "Date strategy.", 2),
        ("Memory leak from delegate cycle. Diagnosis/fix?",
         "Weak delegate, AnyObject protocol; check Memory Graph",
         ["Strong delegate", "Global delegate", "Freeze"],
         "Weak delegate breaks cycle.", "Delegate cycle.", 3),
        ("Release build optimisation / safety checks?",
         "Release configuration optimised; avoid debug-only assumptions, test release",
         ["Ship debug build", "Disable optimisation", "Print logs"],
         "Release testing.", "Release build.", 3),
    ]
    bank.scenarios(lesson, "production-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("defer runs on all scope exits.", True, "Cleanup guarantee.", "Defer."),
        ("weak references become nil on dealloc.", True, "Optional weak.", "Weak."),
        ("unowned crashes if dangling.", True, "Lifetime assumption.", "Unowned."),
        ("Internal is default access.", True, "Module-wide.", "Access."),
        ("Codable can be synthesised.", True, "Memberwise synthesis.", "Codable."),
        ("OSLog can redact private data.", True, "Privacy annotation.", "OSLog."),
        ("Force unwrap nil crashes.", True, "Runtime trap.", "Force unwrap."),
        ("Retain cycles prevent deallocation.", True, "ARC cycle.", "ARC."),
        ("open allows subclassing outside module.", True, "Widest access.", "Open."),
    ]
    bank.truths(lesson, "production-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("logger.info(\"password: \\(password)\") // secret in logs",
         "Never log secrets; redact with privacy: .private or omit",
         ["Print password", "Log token too", "Disable logger"],
         "Secret logging vulnerability.",
         "Log privacy."),
        ("class Loader {\n    var onComplete: (() -> Void)?\n    func start() {\n        onComplete = { self.finish() }\n    }\n} // retain cycle",
         "Capture [weak self] in stored closure",
         ["Force unwrap self", "Static self", "Global closure"],
         "Strong self capture cycle.",
         "Weak self."),
        ("let user = try! JSONDecoder().decode(User.self, from: data) // crash on API change",
         "Do-catch decoding errors, handle gracefully / log",
         ["Force try more", "Freeze data", "Print data"],
         "Force try crash on invalid JSON.",
         "Decoding errors."),
        ("func process() {\n    let handle = open()\n    try parse(handle)\n    handle.close()\n} // close skipped on throw",
         "defer { handle.close() } after open",
         ["Close before parse", "Global handle", "Force try"],
         "Cleanup on throw path.",
         "Defer cleanup."),
        ("public var internalCache: [String: Int] = [:] // exposed mutable API",
         "Make private/internal with controlled access methods",
         ["Make open", "Global cache", "Freeze"],
         "Overexposed mutable state.",
         "Access control."),
        ("var delegate: Delegate? // strong, cycle with view controller",
         "weak var delegate with AnyObject protocol",
         ["Freeze delegate", "Global delegate", "Force unwrap"],
         "Delegate retain cycle.",
         "Weak delegate."),
        ("struct User: Codable { let emailAddress: String } // JSON has email_address, decode fails",
         "Add CodingKeys mapping or convertFromSnakeCase strategy",
         ["Force try decode", "Rename JSON", "Print data"],
         "Key mismatch decoding.",
         "CodingKeys."),
        ("let value = optionalValue! // production crash reports",
         "Guard let / ?? default with meaningful fallback",
         ["More force unwraps", "Disable crash reports", "Print"],
         "Force unwrap crash.",
         "Optional safety."),
        ("unowned var parent: Parent // parent deallocates first, crash",
         "Use weak var parent optional unless lifetime guaranteed",
         ["Force unwrap parent", "Global parent", "Freeze"],
         "Dangling unowned crash.",
         "Weak versus unowned."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "production-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


_LESSONS = [l1, l2, l3, l4, l5, l7, l8, l9, l10, l11, l12, l13, l14, l15,
            l16, l17]
