"""Ruby mastery bank: parametric, hand-simulated snippets (no Ruby runtime).

Well-established Ruby 3 semantics: only nil/false are falsy, integer
division floors, puts adds newlines (arrays element-per-line), p shows
inspect form, symbols are immutable identifiers.
"""

COURSE_ID = "ruby"
PREFIX = "rb"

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
        if pos >= 13:
            _late_diversity(bank, lesson, pos)


# -------------------------------------------------------------- L1 puts
def l1(bank, lesson, pos):
    greetings = ["Welcome", "Hello", "Good morning", "Hi there", "Greetings",
                 "Welcome back", "Hey", "Good evening", "Salutations"]
    for i, g in enumerate(greetings):
        bank.output(lesson, "puts-text",
                    f'puts "{g}, {NAMES[i]} from {CITIES[i]}!"',
                    f"{g}, {NAMES[i]} from {CITIES[i]}!",
                    sd(f"{g}, {NAMES[i]} from {CITIES[i]}!",
                       f'"{g}, {NAMES[i]} from {CITIES[i]}!"',
                       f"{g}, {CITIES[i]} from {NAMES[i]}!",
                       f"{g} {NAMES[i]}"),
                    "puts writes the string followed by a newline (newline not "
                    "shown in the option).",
                    "Read the string literally.", diff(pos, i))
    arith = [(7, 5, "+"), (12, 4, "-"), (6, 3, "*"), (20, 4, "/"),
             (17, 5, "%"), (9, 8, "+"), (15, 6, "-"), (4, 7, "*"),
             (9, 2, "/")]
    for i, (a, b, op) in enumerate(arith):
        val = {"+" : a + b, "-": a - b, "*": a * b,
               "/": a // b, "%": a % b}[op]
        bank.output(lesson, "puts-arithmetic",
                    f"puts {a} {op} {b}", val, nd(val),
                    f"Ruby evaluates {a} {op} {b} = {val}"
                    + (" (integer division floors)." if op == "/" else "."),
                    "Compute before printing.", diff(pos, i))
    pairs = [("Score", 42), ("Level", 7), ("Coins", 130), ("Lives", 3),
             ("Streak", 12), ("Points", 980), ("Badges", 5), ("Rank", 2),
             ("XP", 450)]
    for i, (label, n) in enumerate(pairs):
        bank.output(lesson, "puts-multiple-args",
                    f'puts "{label}", {n}',
                    f"{label}\n{n}",
                    sd(f"{label}\n{n}", f"{label} {n}", f"{label}{n}",
                       f"{n}\n{label}"),
                    "puts with multiple arguments prints each on its own line.",
                    "One line per argument.", diff(pos, i))
    arrays = [["red", "green"], ["php", "ruby", "sql"], [1, 2, 3],
              ["cat", "dog"], [10, 20], ["a", "b", "c", "d"],
              ["north", "south"], [5, 6, 7], ["x", "y"]]
    for i, arr in enumerate(arrays):
        lit = "[" + ", ".join(f'"{x}"' if isinstance(x, str) else str(x)
                              for x in arr) + "]"
        out = "\n".join(map(str, arr))
        bank.output(lesson, "puts-array",
                    f"puts {lit}", out,
                    sd(out, insp(arr), ", ".join(map(str, arr)),
                       "\n".join(map(str, reversed(arr)))),
                    "puts prints each array element on its own line.",
                    "Arrays flatten line by line.", diff(pos, i))
    p_cases = [('"hello"', '"hello"'), ("nil", "nil"), ("42", "42"),
               ("[1, 2]", "[1, 2]"), (":admin", ":admin"), ("true", "true"),
               ('"a b"', '"a b"'), ("3.5", "3.5"), ("[]", "[]")]
    for i, (expr, out) in enumerate(p_cases):
        bank.output(lesson, "p-inspect",
                    f"p {expr}", out,
                    sd(out, out.strip('"'), "nil" if out != "nil" else "null",
                       "Error"),
                    "p prints the inspect representation, showing quotes for "
                    "strings and nil explicitly.",
                    "Inspect form, not display form.", diff(pos, i))
    prints = [(NAMES[i], CITIES[i]) for i in range(9)]
    for i, (name, city) in enumerate(prints):
        bank.output(lesson, "print-vs-puts",
                    f'print "Hi {name}"; print " from {city}"',
                    f"Hi {name} from {city}",
                    sd(f"Hi {name} from {city}", f"Hi {name}\nfrom {city}",
                       f"Hi {name}from {city}", f"from {city} Hi {name}"),
                    "print adds no newline, so consecutive prints run together.",
                    "No automatic newline.", diff(pos, i))
    mc_rows = [
        ("Which method prints a value followed by a newline?",
         "puts", ["print_line", "echo", "console.log"],
         "puts adds a newline; print does not.", "put string."),
        ("What does puts nil print?",
         "Just a newline (blank line)", ["nil", "null", "Nothing at all"],
         "puts converts nil to an empty string plus newline.",
         "Blank line."),
        ("What does p \"hi\" print?",
         '"hi" including quotes', ["hi without quotes", "nil", "String"],
         "p uses inspect, revealing the string quotes.",
         "Inspect form."),
        ("What does puts return?",
         "nil", ["The printed string", "true", "The number of characters"],
         "puts returns nil, unlike p which returns its argument.",
         "Return value nil."),
        ("What does p return?",
         "Its argument (so p can be used inline for debugging)",
         ["nil always", "true", "A string"],
         "p returns the object passed to it.",
         "Returns argument."),
        ("How do you print without a trailing newline?",
         "print", ["puts with no args", "p", "write_line"],
         "print writes exactly what it is given.",
         "No newline."),
        ("puts [1, 2] prints...",
         "1 and 2 on separate lines", ["[1, 2]", "1, 2", "12"],
         "puts flattens arrays element per line.",
         "Element per line."),
        ("Which prints a string's inspect form for debugging?",
         "p value", ["puts value.inspect is the only way", "print value",
                     "echo value"],
         "p is shorthand for puts value.inspect.",
         "Debug helper."),
        ("In Ruby, method call parentheses are...",
         "Often optional: puts \"hi\" and puts(\"hi\") both work",
         ["Always required", "Never allowed", "Required only for puts"],
         "Parentheses are optional in many call contexts.",
         "Optional parens."),
    ]
    bank.facts(lesson, "puts-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which code prints exactly: Welcome, {name} (followed by a newline)?",
            f'puts "Welcome, {name}"',
            [f'print "Welcome, {name}"', f'echo "Welcome, {name}"',
             f'p "Welcome, {name}"'],
            "puts adds the newline and no quotes; p would show quotes, "
            "print adds no newline.", "Newline, no quotes.", diff(pos, i)))
    bank.facts(lesson, "puts-choice", choice)
    scenarios = [
        ("Debugging why a value is nil versus empty string. Best tool?",
         "p value (inspect shows nil vs \"\")",
         ["puts value (both look blank)", "print value", "puts value.to_s"],
         "Inspect distinguishes nil, \"\", and other lookalikes.",
         "Inspect reveals type.", 1),
        ("Printing a prompt where the user types on the same line. Best?",
         "print \"Name: \"",
         ["puts \"Name: \"", "p \"Name: \"", "puts \"Name: \\n\""],
         "print leaves the cursor on the same line.",
         "Same-line prompt.", 1),
        ("Printing each item of a list on its own line, simplest?",
         "puts items (array prints element per line) or items.each { |i| puts i }",
         ["print items", "p items for end users", "puts items.join"],
         "puts on an array already does element-per-line.",
         "Array puts.", 1),
        ("A log line must end with newline. puts or print?",
         "puts message",
         ["print message (no newline)", "p message (quotes)",
          "print message.inspect"],
         "puts terminates the line.",
         "Line termination.", 1),
        ("Chaining: result = p compute() for debugging then using result. Why does it work?",
         "p returns its argument",
         ["puts returns argument", "p returns nil but result unused",
          "Ruby magic"],
         "p's return value enables inline debugging.",
         "Return value.", 2),
        ("Output shows quotes around text unexpectedly. Cause?",
         "p was used instead of puts",
         ["puts adds quotes", "String is frozen", "Interpolation"],
         "Inspect form includes quotes.",
         "p versus puts.", 1),
        ("Two puts calls produce blank line between. Cause?",
         "String already ended with \\n; puts does not add a second newline if present",
         ["puts always adds two newlines", "print was used",
          "Array printing"],
         "puts adds newline only if missing — actually puts ensures exactly "
         "one trailing newline.", "Newline handling.", 2),
        ("Printing a hash for a human report. Better than puts hash?",
         "Iterate pairs with each and format lines",
         ["puts hash shows inspect pairs readably always",
          "print hash", "p hash for end users"],
         "Formatted iteration beats raw inspect for reports.",
         "Format pairs.", 2),
        ("Which is idiomatic Ruby style?",
         "puts \"Hello\" (no parentheses for simple call)",
         ["puts(\"Hello\"); with semicolon required",
          "PUTS \"Hello\"", "puts->\"Hello\""],
         "Ruby style often omits parentheses and semicolons.",
         "Ruby idiom.", 1),
    ]
    bank.scenarios(lesson, "puts-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("puts adds a newline after its output.", True,
         "puts ensures a trailing newline.", "Newline."),
        ("print adds a newline automatically.", False,
         "print adds nothing extra.", "Exact output."),
        ("p \"hi\" prints hi without quotes.", False,
         "p shows inspect with quotes.", "Inspect."),
        ("puts nil prints a blank line.", True,
         "nil becomes empty string plus newline.", "Blank line."),
        ("puts returns the printed string.", False,
         "puts returns nil.", "Nil return."),
        ("Semicolons are required at the end of Ruby statements.", False,
         "Newlines separate statements; semicolons optional.", "Optional."),
        ("puts [1,2] prints [1, 2].", False,
         "It prints elements on separate lines; p prints [1, 2].",
         "Element per line."),
        ("Parentheses are optional for many method calls.", True,
         "puts \"hi\" is idiomatic.", "Optional parens."),
        ("p returns its argument.", True,
         "Enables inline debugging.", "Return argument."),
    ]
    bank.truths(lesson, "puts-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ('puts "Hello" puts "World"',
         "Separate statements with newline or semicolon",
         ["Add commas", "Use echo", "Capitalise puts"],
         "Two calls on one line need a separator.",
         "Statement separator."),
        ("print \"Score:\"; puts 42; print \"Done\"; puts \"Next\" # output runs together unexpectedly",
         "Use puts for each line if separate lines are wanted; print adds no newline",
         ["Add semicolons", "Use p everywhere", "Remove quotes"],
         "print leaves cursor on same line.",
         "Newline control."),
        ('p "Welcome" # users see quotes',
         "Use puts for user-facing text; p is for debugging inspect",
         ["Remove quotes from string", "Use print with inspect",
          "Freeze string"],
         "p shows inspect quotes.",
         "Debug versus display."),
        ("result = puts compute_total # result is nil",
         "Use p compute_total for debug-plus-value, or assign then puts",
         ["puts returns total if parenthesised", "Rename result",
          "Add semicolon"],
         "puts returns nil.",
         "Nil return."),
        ('puts("a", "b") # expected "ab" on one line',
         "puts prints each argument on its own line; use print or interpolation for one line",
         ["Add more arguments", "Use echo", "Remove parentheses to join"],
         "Multiple puts args are separate lines.",
         "Arg per line."),
        ("puts [1, 2, 3] # expected [1, 2, 3]",
         "Use p [1, 2, 3] for inspect form",
         ["Use print array", "Join with puts", "Freeze array"],
         "puts flattens arrays.",
         "Inspect array."),
        ('PUTS "Hello"',
         "Method names are lowercase: puts",
         ["Add parentheses", "Use Echo", "Quote puts"],
         "Ruby is case-sensitive; PUTS is a constant reference.",
         "Case sensitivity."),
        ('puts \'It\\\'s ready\' # works but messy',
         "Use double quotes: puts \"It's ready\"",
         ["Remove apostrophe", "Use p", "Escape puts"],
         "Double quotes avoid escaping apostrophes.",
         "Quote choice."),
        ('puts "Line1\\nLine2" # teammate claims literal backslash-n prints',
         "No bug: double quotes interpret \\n as newline",
         ["Use single quotes for newline", "Add another backslash",
          "Use print"],
         "Double-quoted escapes are interpreted.",
         "Escape handling."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "puts-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L2 variables
def l2(bank, lesson, pos):
    data = [(8, 5), (12, 7), (20, 6), (9, 9), (15, 4), (30, 11), (7, 13),
            (25, 10), (18, 8)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-assign-arith",
                    f"score = {a}\nbonus = {b}\nputs score + bonus",
                    a + b, nd(a + b),
                    f"score holds {a}, bonus holds {b}; sum is {a+b}.",
                    "Substitute values.", diff(pos, i))
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-reassign",
                    f"level = {a}\nlevel = level + {b}\nputs level",
                    a + b, nd(a + b, (b, -b, 1)),
                    "Right side uses old value before reassignment.",
                    "Old value first.", diff(pos, i))
    ops = [("+=", 5, 10), ("-=", 3, 20), ("*=", 2, 6), ("/=", 2, 24),
           ("%=", 4, 17), ("+=", 10, 5), ("-=", 7, 30), ("*=", 3, 4),
           ("**=", 2, 5)]
    for i, (op, n, s) in enumerate(ops):
        val = {"+=": s + n, "-=": s - n, "*=": s * n, "/=": s // n,
               "%=": s % n, "**=": s ** n}[op]
        bank.output(lesson, "var-compound",
                    f"x = {s}\nx {op} {n}\nputs x", val, nd(val),
                    f"x {op} {n} is shorthand for x = x {op[:-1]} {n}, giving {val}.",
                    "Expand compound operator.", diff(pos, i))
    swaps = [(3, 9), (10, 2), (7, 7), (1, 100), (45, 12), (8, 8), (6, 14),
             (99, 1), (20, 30)]
    for i, (a, b) in enumerate(swaps):
        bank.output(lesson, "var-parallel-assign",
                    f"a = {a}\nb = {b}\na, b = b, a\nputs \"#{{a}},#{{b}}\"",
                    f"{b},{a}",
                    sd(f"{b},{a}", f"{a},{b}", f"{b},{b}", f"{a},{a}"),
                    "Parallel assignment evaluates the right side first, swapping values.",
                    "Simultaneous swap.", diff(pos, i))
    types = [("42", "Integer"), ("4.5", "Float"), ('"hello"', "String"),
             ("true", "TrueClass"), ("[1, 2]", "Array"), ("nil", "NilClass"),
             (":admin", "Symbol"), ("{a: 1}", "Hash"), ("1..3", "Range")]
    for i, (lit, typ) in enumerate(types):
        bank.output(lesson, "var-class",
                    f"value = {lit}\nputs value.class", typ,
                    sd(typ, "Object", "Numeric" if typ in ("Integer", "Float") else "Integer",
                       typ.lower()),
                    f"{lit} is an instance of {typ}; everything in Ruby is an object.",
                    "Class of the literal.", diff(pos, i))
    divs = [(7, 2), (-7, 2), (7, -2), (20, 3), (-20, 3), (9, 4), (-9, 4),
            (100, 7), (-100, 7)]
    for i, (a, b) in enumerate(divs):
        val = a // b  # Python floors like Ruby
        bank.output(lesson, "integer-division-floor",
                    f"puts {a} / {b}", val, nd(val, (1, -1, 2)),
                    f"Integer division floors toward negative infinity: {a}/{b} = {val} in Ruby.",
                    "Floor, not truncate.", diff(pos, i))
    mc_rows = [
        ("Valid local variable name in Ruby?",
         "user_name", ["UserName (that's a constant)", "user-name",
                       "2user"],
         "Locals are snake_case starting lowercase/underscore; capitalised names are constants.",
         "Snake case locals."),
        ("What does a name starting with a capital letter denote?",
         "A constant (reassignment warns)",
         ["A local variable", "A method", "A global"],
         "Constants start uppercase; reassignment emits a warning.",
         "Capital = constant."),
        ("Instance variables start with...?",
         "@name", ["$name (global)", "@@name (class variable)",
                   "name (local)"],
         "@ is instance, @@ class, $ global.",
         "Sigil meanings."),
        ("What is nil in Ruby?",
         "The sole instance of NilClass representing absence of value",
         ["Zero", "Empty string", "false with another name"],
         "nil is an object; only nil and false are falsy.",
         "Absence object."),
        ("Multiple assignment a, b = 1, 2 does what?",
         "Assigns a=1 and b=2 simultaneously",
         ["Assigns a=[1,2]", "Syntax error", "Assigns b only"],
         "Parallel assignment destructures the right side.",
         "Parallel assign."),
        ("What does defined?(x) return if x is a local variable?",
         '"local-variable"', ["true", "nil always", '"variable"'],
         "defined? returns a description string or nil.",
         "Defined check."),
        ("Ruby variables are...",
         "References to objects; assignment copies the reference",
         ["Boxes containing values copied deeply", "Typed containers",
          "Immutable by default"],
         "Two variables can reference the same mutable object.",
         "Reference semantics."),
        ("What does x ||= 5 do?",
         "Assigns 5 only if x is nil or false (or undefined)",
         ["Always assigns 5", "Adds 5", "Compares x to 5"],
         "||= is conditional assignment for defaults.",
         "Default assignment."),
        ("Snake_case versus CamelCase in Ruby?",
         "Variables/methods snake_case; classes/modules CamelCase; constants SCREAMING or CamelCase",
         ["Everything CamelCase", "Everything snake_case",
          "No conventions"],
         "Naming conventions signal kind.",
         "Naming signals."),
    ]
    bank.facts(lesson, "var-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which code stores {name}'s city {CITIES[i]} in a local variable and prints it?",
            f'city = "{CITIES[i]}"\nputs city',
            [f'City = "{CITIES[i]}" as a local with no warning',
             f'$city == "{CITIES[i]}"\nputs $city',
             f'city := "{CITIES[i]}"\nputs city'],
            "Locals are lowercase snake_case assigned with single =.",
            "Local naming and assignment.", diff(pos, i)))
    bank.facts(lesson, "var-choice", choice)
    scenarios = [
        ("A counter increments each visit. Idiomatic?",
         "visits += 1", ["visits++ (no ++ in Ruby)", "visits =+ 1",
                         "++visits"],
         "Ruby has no ++ operator; use += 1.",
         "No increment operator.", 1),
        ("Default value when config may be nil. Idiomatic?",
         "timeout ||= 30 or timeout = config || 30",
         ["timeout = 30 always overwriting", "timeout == 30",
          "timeout ++"],
         "||= assigns only when nil/false.",
         "Conditional default.", 2),
        ("Swapping two variables. Idiomatic Ruby?",
         "a, b = b, a", ["temp variable required", "a = b; b = a",
                         "swap(a, b) built-in"],
         "Parallel assignment swaps without temp.",
         "Parallel swap.", 1),
        ("A value never changes, like MAX_SIZE. Representation?",
         "Constant MAX_SIZE = 100",
         ["Local max_size reassigned", "Global $max_size",
          "String '100'"],
         "Constants signal fixed values.",
         "Constant naming.", 1),
        ("Two variables reference same array; one appends. Effect?",
         "Both see the change; dup the array if independence needed",
         ["Copy-on-write isolates them", "Error", "Only first changes"],
         "Reference semantics share mutable objects.",
         "Shared object.", 2),
        ("Checking if a variable is nil. Idiomatic?",
         "value.nil?", ["value == nil is required style", "value.empty?",
                        "value == false"],
         "nil? is the idiomatic predicate.",
         "Predicate method.", 1),
        ("Integer division surprising for negatives. Remember?",
         "Ruby floors: -7 / 2 == -4; use fdiv for float division",
         ["Ruby truncates like C", "-7 / 2 == -3 in Ruby",
          "Division always float"],
         "Floor division differs from truncation.",
         "Floor semantics.", 2),
        ("Naming a boolean variable. Convention?",
         "active / is_active as local; predicate methods end with ?",
         ["Active?", "active!", "$active"],
         "Locals cannot end with ?; methods can.",
         "Naming rules.", 1),
        ("Global variables $config everywhere. Problem?",
         "Hidden coupling and thread/test interference; prefer injected config object",
         ["Globals are idiomatic", "Faster access",
          "Required for config"],
         "Globals make code hard to reason about.",
         "Avoid globals.", 2),
    ]
    bank.scenarios(lesson, "var-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Ruby has a ++ increment operator.", False,
         "Use += 1 instead.", "No ++."),
        ("Only nil and false are falsy in Ruby.", True,
         "0 and empty string are truthy.", "Falsy set."),
        ("-7 / 2 equals -4 in Ruby.", True,
         "Integer division floors.", "Floor division."),
        ("Constants start with an uppercase letter.", True,
         "Capitalised names are constants.", "Constant naming."),
        ("a, b = b, a swaps values.", True,
         "Parallel assignment.", "Swap idiom."),
        ("Assignment copies mutable objects deeply.", False,
         "It copies the reference.", "Reference copy."),
        ("x ||= 5 assigns when x is 0.", False,
         "0 is truthy, so no assignment.", "Truthiness."),
        ("Local variables must be declared with a type.", False,
         "Dynamic typing; assignment creates them.", "No declarations."),
        ("defined?(undefined_var) returns nil.", True,
         "defined? returns nil for undefined.", "Defined check."),
    ]
    bank.truths(lesson, "var-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("count++",
         "Ruby has no ++; write count += 1",
         ["Use ++count", "Add semicolon", "Capitalise count"],
         "Increment operator does not exist in Ruby.",
         "No ++ operator."),
        ("Score = 10\nScore = 20 # warning",
         "Use local score = 10 if it changes; capitalised names are constants",
         ["Add $ prefix", "Freeze Score", "Use == to reassign"],
         "Reassigning constants warns.",
         "Constant reassignment."),
        ("a = [1, 2]\nb = a\nb << 3\nputs a.inspect # expected [1, 2]",
         "Dup the array: b = a.dup for an independent copy",
         ["Use == assignment", "Freeze a only", "Rename b"],
         "b references same array; append affects both.",
         "Shared reference."),
        ("puts -7 / 2 # expected -3 like C",
         "Ruby floors to -4; use (-7).fdiv(2) or Rational for exact, or truncate explicitly if needed",
         ["Add parentheses to truncate", "Use % instead",
          "Ruby bug"],
         "Floor division semantics.",
         "Floor versus truncate."),
        ("x = 0\nx ||= 5\nputs x # expected 5",
         "0 is truthy in Ruby, so x stays 0; check x.zero? explicitly if zero means unset",
         ["Use x &&= 5", "Rename x", "Freeze x"],
         "||= only triggers on nil/false.",
         "Truthiness of zero."),
        ("user-name = 'Mina'",
         "Use snake_case: user_name = 'Mina' (hyphen is minus)",
         ["Quote the name", "Add $ prefix", "Capitalise"],
         "Hyphens are operators, not name characters.",
         "Valid identifiers."),
        ("total =+ 5 # expected add 5",
         "Write total += 5; =+ assigns positive 5",
         ["Write total =++ 5", "Remove total", "Use .="],
         "Operator order matters.",
         "Compound assignment."),
        ("puts undefined_variable",
         "Initialise the variable first or guard with defined?/nil checks; raises NameError",
         ["Ruby prints nil for undefined locals", "Add quotes",
          "Capitalise it to make constant"],
         "Undefined locals raise NameError (unlike instance variables which are nil).",
         "Undefined local."),
        ("@count = 0 outside a class # teammate claims syntax error",
         "No error: @count is an instance variable of main object, prints 0",
         ["Instance variables only in classes", "Must use $count",
          "Syntax error indeed"],
         "Top-level self is main; instance variables work there.",
         "Main object."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "var-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L3 interpolation
def l3(bank, lesson, pos):
    for i, name in enumerate(NAMES[:9]):
        bank.output(lesson, "interp-basic",
                    f'name = "{name}"\ncity = "{CITIES[i]}"\n'
                    'puts "Hi #{name} from #{city}"',
                    f"Hi {name} from {CITIES[i]}",
                    sd(f"Hi {name} from {CITIES[i]}",
                       "Hi #{name} from #{city}",
                       f"Hi {CITIES[i]} from {name}", f"Hi{name}from{CITIES[i]}"),
                    "Double-quoted strings interpolate #{expression}.",
                    "Substitute expressions.", diff(pos, i))
    for i, name in enumerate(NAMES[:9]):
        bank.output(lesson, "interp-single-quotes",
                    f"name = '{name}'\nputs 'Hi #{{name}}'",
                    "Hi #{name}",
                    sd("Hi #{name}", f"Hi {name}", "Hi ", "Error"),
                    "Single-quoted strings do not interpolate.",
                    "Literal single quotes.", diff(pos, i))
    exprs = [(6, 7), (12, 5), (9, 4), (20, 3), (15, 15), (8, 2), (11, 6),
             (4, 9), (30, 7)]
    for i, (a, b) in enumerate(exprs):
        bank.output(lesson, "interp-expression",
                    f'a = {a}\nb = {b}\nputs "Sum: #{{a + b}}"',
                    f"Sum: {a+b}",
                    sd(f"Sum: {a+b}", f"Sum: {a}{b}", "Sum: #{a + b}",
                       f"Sum: {a * b}"),
                    "Any expression inside #{} is evaluated and converted to string.",
                    "Evaluate inside braces.", diff(pos, i))
    words = ["ruby", "Sanad", "learning", "code", "server", "browser",
             "method", "variable", "database"]
    for i, w in enumerate(words):
        fn, out = [("upcase", w.upper()), ("downcase", w.lower()),
                   ("capitalize", w.capitalize()), ("reverse", w[::-1])][i % 4]
        bank.output(lesson, "string-transforms",
                    f'puts "{w}".{fn}', out,
                    sd(out, w, w.swapcase(), out + "s"),
                    f"String#{fn} returns \"{out}\" without modifying the original.",
                    "Apply the method.", diff(pos, i))
    for i, w in enumerate(words):
        bank.output(lesson, "string-length",
                    f'puts "{w}".length', len(w), nd(len(w)),
                    f"length counts characters; \"{w}\" has {len(w)}.",
                    "Count characters.", diff(pos, i))
    parts = [("a,b,c", ","), ("one two three", " "), ("x-y-z", "-"),
             ("ruby:sql:html", ":"), ("1|2|3|4", "|"), ("red green blue", " "),
             ("a/b/c", "/"), ("p.q.r", "."), ("m,n", ",")]
    for i, (s, sep) in enumerate(parts):
        pieces = s.split(sep)
        bank.output(lesson, "string-split-join",
                    f'puts "{s}".split("{sep}").join(" + ")',
                    " + ".join(pieces),
                    sd(" + ".join(pieces), s, sep.join(pieces),
                       " + ".join(reversed(pieces))),
                    "split breaks into array; join reassembles with new separator.",
                    "Split then join.", diff(pos, i))
    mc_rows = [
        ("Which string interpolates name?",
         '"Hi #{name}"', ["'Hi #{name}'", '"Hi #name"', '"Hi ${name}"'],
         "Interpolation needs double quotes and #{}.",
         "Double quotes plus #{}."), 
        ("What does \"hello\".upcase return versus upcase! ?",
         "upcase returns new string; upcase! modifies in place (nil if no change)",
         ["Identical", "upcase! returns new string",
          "upcase modifies original"],
         "Bang methods mutate; non-bang return copies.",
         "Bang mutation."),
        ("String concatenation operator in Ruby?",
         "+ (creates new string) or << (appends in place)",
         [". dot operator", "& ampersand", "concat keyword only"],
         "+ and << differ in mutation.",
         "Plus versus shovel."),
        ("What does \"abc\" * 3 return?",
         '"abcabcabc"', ["Error", '"abc3"', "9"],
         "String repetition with *.",
         "Repeat string."),
        ("Frozen string literal comment does what?",
         "# frozen_string_literal: true makes string literals immutable in that file",
         ["Freezes all variables", "Speeds up puts only",
          "Makes strings symbols"],
         "Mutation attempts raise FrozenError.",
         "Immutable literals."),
        ("Symbol versus string?",
         "Symbols are immutable identifiers, interned; strings are mutable text",
         ["Identical", "Symbols hold long text better",
          "Strings are interned always"],
         "Use symbols for identifiers/keys, strings for data.",
         "Identifier versus text."),
        ("What does strip do?",
         "Removes leading/trailing whitespace",
         ["Removes all spaces inside", "Strips HTML tags",
          "Removes first character"],
         "strip trims ends only.",
         "Trim ends."),
        ("gsub versus sub?",
         "gsub replaces all matches; sub replaces first only",
         ["sub replaces all", "Identical", "gsub is for symbols"],
         "Global substitution versus single.",
         "All versus first."),
        ("Heredoc syntax <<~TEXT does what?",
         "Multi-line string with common indentation stripped (squiggly heredoc)",
         ["Comment block", "Array literal", "Symbol"],
         "Squiggly heredoc dedents content.",
         "Multiline string."),
    ]
    bank.facts(lesson, "string-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f'Which code prints: Hello, {name}! (with name = "{name}")',
            'puts "Hello, #{name}!"',
            ["puts 'Hello, #{name}!'", 'puts "Hello, #name!"',
             'puts Hello, #{name}!'],
            "Double quotes with #{} interpolate.",
            "Interpolation syntax.", diff(pos, i)))
    bank.facts(lesson, "string-choice", choice)
    scenarios = [
        ("Building a greeting with name and city. Cleanest?",
         'puts "Hi #{name} from #{city}"',
         ["puts 'Hi #{name} from #{city}'", 'puts "Hi " + name + " from " + city always preferred',
          "puts Hi, name"],
         "Interpolation is readable and handles conversion.",
         "Interpolate.", 1),
        ("Appending many pieces in a loop efficiently. Best?",
         "Use << to append in place or collect parts and join",
         ["+ in loop creating many intermediate strings always optimal",
          "Interpolation in loop only", "Freeze each piece"],
         "<< mutates one buffer; join builds once.",
         "Avoid intermediate copies.", 2),
        ("User input has surrounding whitespace. Fix before compare?",
         "input.strip",
         ["input.upcase", "input.reverse", "input.freeze"],
         "strip trims ends.",
         "Trim input.", 1),
        ("Checking string starts with https. Idiomatic?",
         'url.start_with?("https")',
         ['url[0..4] == "https" only way', 'url.include?("https") anywhere',
          'url.match?(/https/) anywhere'],
         "start_with? expresses intent.",
         "Predicate method.", 1),
        ("Formatting price to two decimals. Best?",
         'format("%.2f", price) or sprintf',
         ["price.to_s hoping", "price.round(2).to_s keeps trailing zeros",
          "price.inspect"],
         "Format guarantees trailing zeros.",
         "Format specifier.", 2),
        ("Replacing all occurrences of a word. Method?",
         "gsub", ["sub", "replace_all (not Ruby)", "tr for words"],
         "gsub is global substitution.",
         "Global replace.", 1),
        ("Comparing strings case-insensitively. Approach?",
         "downcase both sides or casecmp? == 0",
         ["== directly", "upcase one side only", "freeze both"],
         "Normalise case before comparing.",
         "Normalise case.", 2),
        ("String literal mutation bug with frozen_string_literal. Fix?",
         "Dup the string before mutating, or build with interpolation/join",
         ["Remove frozen comment globally without thought",
          "Use symbols", "Freeze more"],
         "+\"\" or dup gives mutable copy.",
         "Mutable copy.", 2),
        ("Extracting digits from a string. Tool?",
         "scan(/\\d+/) or match with captures",
         ["split on digits", "upcase", "length"],
         "Regex scan finds all matches.",
         "Regex extraction.", 2),
    ]
    bank.scenarios(lesson, "string-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Single-quoted strings interpolate #{}.", False,
         "Only double quotes interpolate.", "Quote style."),
        ("\"abc\" * 2 equals \"abcabc\".", True,
         "String repetition.", "Repeat."),
        ("upcase modifies the original string.", False,
         "Non-bang returns a copy.", "Copy versus mutate."),
        ("<< appends to a string in place.", True,
         "Shovel mutates receiver.", "In-place append."),
        ("Symbols are immutable.", True,
         "Symbols cannot be modified.", "Immutable identifiers."),
        ("strip removes internal spaces.", False,
         "Only leading/trailing.", "Ends only."),
        ("Interpolation calls to_s on the expression.", True,
         "Values convert via to_s.", "Conversion."),
        ("Frozen strings raise FrozenError on mutation.", True,
         "Mutation of frozen object errors.", "Frozen error."),
        ("String length counts characters, not bytes, for UTF-8.", True,
         "length is character count; bytesize is bytes.", "Characters."),
    ]
    bank.truths(lesson, "string-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("name = 'Mina'\nputs 'Hi #{name}'",
         'Use double quotes: puts "Hi #{name}"',
         ["Add $ before name", "Remove braces", "Use p"],
         "Single quotes prevent interpolation.",
         "Literal quotes."),
        ('s = "hello"\ns.upcase\nputs s # expected HELLO',
         "Assign result s = s.upcase or use s.upcase!",
         ["Echo louder", "Freeze s", "Use capitalize"],
         "Non-bang methods return new strings.",
         "Ignored return value."),
        ('puts "Total: " + 42',
         'Interpolate: puts "Total: #{42}" or convert 42.to_s',
         ["Use << with integer", "Remove quotes", "Use p"],
         "String + Integer raises TypeError; interpolation converts.",
         "Type conversion."),
        ("# frozen_string_literal: true\ns = 'hi'\ns << ' there'",
         "Dup first: s = +'hi' or build via interpolation",
         ["Remove <<", "Use symbol", "Freeze more"],
         "Frozen literal cannot be mutated.",
         "Frozen mutation."),
        ('puts "hello".gsub("l", "L") # expected heLlo (first only)',
         "Use sub for first occurrence only; gsub replaces all",
         ["Use replace", "Quote differently", "Use tr"],
         "gsub is global.",
         "All versus first."),
        ('if input == "yes" # input has trailing newline from gets',
         "chomp/strip input first: input.strip == 'yes'",
         ["Compare with ==", "Upcase input", "Freeze input"],
         "gets includes newline; chomp removes it.",
         "Trailing newline."),
        ('s = "a" + "b" + "c" in a hot loop building huge string',
         "Use << appends or array join to avoid intermediate copies",
         ["Use single quotes", "Freeze result", "Use symbols"],
         "Repeated + copies growing string.",
         "Efficient building."),
        ('puts "Price: #{price}" # price is nil, prints blank unexpectedly',
         "Guard nil: #{price || 'N/A'} or validate earlier",
         ["Use single quotes", "Remove interpolation", "Freeze price"],
         "nil interpolates as empty string.",
         "Nil interpolation."),
        ('puts "It\'s fine" # teammate claims error',
         "No bug: apostrophe needs no escaping in double quotes",
         ["Must use single quotes", "Escape puts", "Remove apostrophe"],
         "Valid Ruby; escaping is unnecessary but harmless.",
         "Quote rules."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "string-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L4 if / else
def l4(bank, lesson, pos):
    cases = [(85, 80), (60, 80), (80, 80), (45, 50), (100, 90), (73, 75),
             (50, 50), (30, 40), (92, 85)]
    for i, (score, bar) in enumerate(cases):
        out = "Pass" if score >= bar else "Retry"
        bank.output(lesson, "if-else-basic",
                    f'score = {score}\nif score >= {bar}\n  puts "Pass"\n'
                    'else\n  puts "Retry"\nend', out,
                    sd(out, "Retry" if out == "Pass" else "Pass", "Error",
                       "Nothing is printed"),
                    f"{score} >= {bar} is {str(score>=bar).lower()}, so the "
                    f"{'if' if score>=bar else 'else'} branch runs.",
                    "Evaluate comparison.", diff(pos, i))
    grades = [95, 82, 71, 55, 88, 64, 90, 77, 40]
    for i, g in enumerate(grades):
        out = "A" if g >= 90 else "B" if g >= 80 else "C" if g >= 70 else "F"
        bank.output(lesson, "elsif-chain",
                    f'grade = {g}\nif grade >= 90\n  puts "A"\n'
                    'elsif grade >= 80\n  puts "B"\nelsif grade >= 70\n'
                    '  puts "C"\nelse\n  puts "F"\nend', out,
                    sd(out, *[x for x in "ABCF" if x != out]),
                    "elsif branches test top-down; first true wins. Note spelling: elsif.",
                    "First true branch.", diff(pos, i))
    truthy = [("0", True), ('""', True), ("nil", False), ("false", False),
              ("[]", True), ("1", True), ('"false"', True), ("{}", True),
              ("true", True)]
    for i, (expr, res) in enumerate(truthy):
        out = "truthy" if res else "falsy"
        bank.output(lesson, "truthiness",
                    f'puts {expr} ? "truthy" : "falsy"', out,
                    sd(out, "falsy" if res else "truthy", "Error", "nil"),
                    "Only nil and false are falsy in Ruby; 0, \"\", and [] are truthy.",
                    "Falsy set is tiny.", diff(pos, i))
    unless_cases = [(True, "blocked"), (False, "allowed"), (True, "blocked"),
                    (False, "allowed"), (False, "allowed"), (True, "blocked"),
                    (False, "allowed"), (True, "blocked"), (False, "allowed")]
    contexts = ["banned", "locked", "expired", "suspended", "disabled",
                "flagged", "restricted", "paused", "archived"]
    for i, (flag, out) in enumerate(unless_cases):
        bank.output(lesson, "unless-modifier",
                    f'{contexts[i]} = {str(flag).lower()}\n'
                    f'puts "allowed" unless {contexts[i]}\n'
                    f'puts "blocked" if {contexts[i]}', out,
                    sd(out, "allowed" if out == "blocked" else "blocked",
                       "allowed\nblocked", "Nothing is printed"),
                    "unless runs when condition is falsy; modifier if/unless follow the statement.",
                    "Unless means if not.", diff(pos, i))
    case_vals = [(1, "Mon"), (3, "Wed"), (5, "Fri"), (7, "Sun"), (2, "Tue"),
                 (9, "Invalid"), (4, "Thu"), (6, "Sat"), (0, "Invalid")]
    for i, (day, out) in enumerate(case_vals):
        bank.output(lesson, "case-when",
                    f'day = {day}\ncase day\nwhen 1 then puts "Mon"\n'
                    'when 2 then puts "Tue"\nwhen 3 then puts "Wed"\n'
                    'when 4 then puts "Thu"\nwhen 5 then puts "Fri"\n'
                    'when 6 then puts "Sat"\nwhen 7 then puts "Sun"\n'
                    'else puts "Invalid"\nend', out,
                    sd(out, "Invalid" if out != "Invalid" else "Mon",
                       "MonTueWed", "Nothing is printed"),
                    "case/when matches value; no fall-through in Ruby.",
                    "Matching when branch.", diff(pos, i))
    ranges_case = [5, 15, 25, 0, 10, 20, 30, 7, 99]
    for i, n in enumerate(ranges_case):
        out = "small" if 1 <= n <= 10 else "medium" if 11 <= n <= 20 else "large"
        bank.output(lesson, "case-range",
                    f'n = {n}\ncase n\nwhen 1..10 then puts "small"\n'
                    'when 11..20 then puts "medium"\nelse puts "large"\nend',
                    out, sd(out, *[x for x in ["small", "medium", "large"] if x != out]),
                    "case/when uses ===, so ranges match by inclusion.",
                    "Range inclusion.", diff(pos, i))
    mc_rows = [
        ("Correct spelling of Ruby's else-if keyword?",
         "elsif", ["elseif", "else if as one branch keyword", "elif"],
         "Ruby uses elsif (one word, no second e).",
         "elsif spelling."),
        ("Which values are falsy in Ruby?",
         "Only nil and false", ["0, '', [], nil, false", "Only false",
                                "'false' and 0"],
         "Everything else, including 0 and empty string, is truthy.",
         "Tiny falsy set."),
        ("unless condition means...",
         "Execute if condition is falsy (if not)",
         ["Execute if condition is truthy", "Loop until condition",
          "Raise unless condition"],
         "unless is negated if; avoid with else for clarity.",
         "If not."),
        ("case/when comparison uses which operator?",
         "=== (case equality), enabling ranges/classes to match",
         ["== only", "=", "<=>"],
         "Range === value checks inclusion; Class === obj checks instance.",
         "Case equality."),
        ("Ternary syntax in Ruby?",
         "condition ? value_if_true : value_if_false",
         ["condition ? value : other is PHP only", "if condition then value",
          "condition => value"],
         "Ruby supports the ternary operator.",
         "Question-colon."),
        ("&& versus and in Ruby?",
         "&& binds tighter; and has very low precedence (avoid for logic)",
         ["Identical precedence", "and binds tighter",
          "and is for symbols"],
         "Precedence surprises make && preferred for boolean logic.",
         "Precedence."),
        ("What does <=> return?",
         "-1, 0, or 1 for ordering comparisons",
         ["true/false", "Larger value", "nil on equal"],
         "Spaceship operator underpins sort.",
         "Three-way compare."),
        ("Modifier if example?",
         'puts "hi" if ready', ["if ready puts \"hi\"",
                                'puts "hi" when ready',
                                'ready ? puts "hi"'],
         "Statement modifier places condition after expression.",
         "Modifier form."),
        ("Short-circuit: a && expensive() calls expensive when?",
         "Only if a is truthy", ["Always", "Only if a falsy", "Never"],
         "&& short-circuits on falsy left side.",
         "Left decides."),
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
        ("Guard clause rejecting invalid input early. Style?",
         "return unless valid? then main logic",
         ["Deep nested ifs", "unless/else chains", "goto"],
         "Modifier guard keeps happy path flat.",
         "Early return.", 2),
        ("Checking a value is in a set of statuses. Idiomatic?",
         "%w[paid shipped].include?(status) or case/when",
         ["Long || chain always", "status == 'paid' || 'shipped'",
          "status === array"],
         "include?/case express membership clearly.",
         "Membership check.", 2),
        ("Boolean flag from JSON might be string 'false'. Handling?",
         "Validate actual type; 'false' string is truthy in Ruby",
         ["Treat non-empty as false", "empty check", "to_i conversion"],
         "Only nil/false are falsy.",
         "String truthiness.", 3),
        ("Discount for members with coupon. Condition?",
         "if member? && has_coupon?",
         ["if member? || has_coupon?", "if member? = has_coupon?",
          "unless member? && has_coupon?"],
         "Both required means &&.",
         "Both must hold.", 1),
        ("Mapping grade ranges to letters. Best construct?",
         "case grade when 90..100 then 'A' ... end",
         ["Nested ternaries", "Long elsif with repeated bounds only",
          "Hash lookup by exact grade"],
         "Range case is clear and uses ===.",
         "Range matching.", 2),
        ("unless with else branch readability?",
         "Rewrite as if/else; unless+else confuses readers",
         ["Preferred style", "Required", "Faster"],
         "Style guides discourage unless/else.",
         "Clarity.", 2),
        ("Comparing floats for equality. Caution?",
         "Use tolerance: (a - b).abs < epsilon",
         ["== always exact", "=== fixes float", "to_s compare"],
         "Floating point representation makes exact equality fragile.",
         "Tolerance.", 3),
        ("Nil-safe navigation to user.profile.name. Ruby idiom?",
         "user&.profile&.name (safe navigation)",
         ["user.profile.name rescue nil as habit",
          "user && user.profile && user.profile.name only way",
          "user!.profile"],
         "&. returns nil if receiver is nil.",
         "Safe navigation.", 2),
        ("Choosing label by boolean inline. Best?",
         "label = active? ? 'Active' : 'Inactive'",
         ["case with one when", "unless/else assignment",
          "Hash with boolean keys only"],
         "Ternary suits two-way choice.",
         "Two options.", 1),
    ]
    bank.scenarios(lesson, "condition-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("0 is truthy in Ruby.", True, "Only nil/false falsy.", "Falsy set."),
        ("Empty string is falsy in Ruby.", False,
         "\"\" is truthy.", "Truthiness."),
        ("elsif is the correct keyword spelling.", True,
         "Not elseif/elif.", "Spelling."),
        ("case/when falls through to next branch.", False,
         "No fall-through in Ruby.", "Single branch."),
        ("(1..10) === 5 is true.", True,
         "Range case equality checks inclusion.", "Inclusion."),
        ("unless executes when condition is truthy.", False,
         "unless is if-not.", "Negation."),
        ("a || b returns b if a is nil.", True,
         "|| returns first truthy or last value.", "Fallback."),
        ("Safe navigation &. returns nil for nil receiver.", True,
         "Avoids NoMethodError on nil.", "Nil-safe."),
        ("and has higher precedence than &&.", False,
         "and binds very loosely.", "Precedence."),
    ]
    bank.truths(lesson, "condition-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("if score >= 80\n  puts 'Pass'\nelseif score >= 60\n  puts 'Borderline'\nend",
         "Use elsif, not elseif",
         ["Use elif", "Add then after elseif", "Remove end"],
         "Ruby keyword is elsif.",
         "Keyword spelling."),
        ("if count\n  puts 'has items'\nend # count is 0, still prints",
         "0 is truthy; check count.positive? or !count.zero?",
         ["Check count == false", "Use unless count",
          "Freeze count"],
         "Zero does not mean falsy in Ruby.",
         "Truthiness trap."),
        ("unless banned\n  puts 'allowed'\nelse\n  puts 'blocked'\nend",
         "Rewrite as if banned ... else ... for clarity (unless/else is confusing)",
         ["Add elsif", "Remove end", "Use case"],
         "unless/else inverts reading order.",
         "Readability."),
        ("if age > 18\n  puts 'adult'\nend # 18 should count",
         "Use >= 18 for inclusive boundary",
         ["Use < 18", "Use == 18 only", "Remove condition"],
         "Off-by-one boundary.",
         "Boundary check."),
        ("x = a and b # precedence surprise in assignment",
         "Use x = a && b for boolean logic; and binds looser than =",
         ["Use x = a || b always", "Add semicolon", "Capitalise and"],
         "Low precedence of and causes x = a, then and b discarded.",
         "Precedence trap."),
        ("if status == 'paid' || 'shipped'",
         "Compare both: status == 'paid' || status == 'shipped', or include? check",
         ["Add parentheses only", "Use === array", "Remove quotes"],
         "'shipped' alone is truthy, condition always true.",
         "Always-true condition."),
        ("user.profile.name # user may be nil",
         "Use safe navigation user&.profile&.name or guard nil",
         ["Rescue all errors silently", "Freeze user", "Use puts"],
         "NoMethodError on nil without &.",
         "Nil safety."),
        ("if grade >= 80\n  puts 'B'\nelsif grade >= 90\n  puts 'A'\nend",
         "Check >= 90 before >= 80",
         ["Swap labels only", "Use == for both", "Remove elsif"],
         "Broader condition swallows A band.",
         "Band ordering."),
        ("puts 'hi' if ready = true",
         "Use comparison ready == true or just if ready; = assigns",
         ["Use === assignment", "Remove if", "Quote ready"],
         "Assignment in condition always truthy and mutates.",
         "Assignment versus comparison."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "condition-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L5 times loops
def l5(bank, lesson, pos):
    times_n = [3, 5, 4, 6, 2, 7, 3, 5, 4]
    # vary starting offset to avoid duplicate code for repeated n
    offsets = [1, 1, 1, 1, 1, 1, 10, 20, 100]
    for i, n in enumerate(times_n):
        off = offsets[i]
        out = "".join(str(off + x) for x in range(n))
        bank.output(lesson, "times-loop",
                    f"{n}.times {{ |i| print i + {off} }}", out,
                    sd(out, "".join(str(x) for x in range(n)), out[::-1],
                       out[:-1]),
                    f"times yields 0..{n-1}; adding {off} prints {out} with no spaces (print).",
                    "Zero-based counter.", diff(pos, i))
    uptos = [(1, 4), (3, 7), (0, 3), (5, 9), (2, 6), (10, 13), (1, 3),
             (7, 10), (4, 8)]
    for i, (a, b) in enumerate(uptos):
        out = ",".join(str(x) for x in range(a, b + 1))
        bank.output(lesson, "upto-downto",
                    f"{a}.upto({b}) {{ |i| print \"#{{i}},\" }}",
                    out + ",", sd(out + ",", out, out[::-1] + ",",
                                  ",".join(str(x) for x in range(a, b)) + ","),
                    "upto iterates inclusively from receiver to argument.",
                    "Inclusive iteration.", diff(pos, i))
    downs = [(5, 1), (4, 0), (7, 3), (3, 1), (6, 2), (9, 5), (2, 0),
             (8, 4), (10, 7)]
    for i, (a, b) in enumerate(downs):
        out = "".join(str(x) for x in range(a, b - 1, -1))
        bank.output(lesson, "downto-loop",
                    f"{a}.downto({b}) {{ |i| print i }}", out,
                    sd(out, out[::-1], out[:-1], out + str(b - 1)),
                    "downto iterates inclusively downward.",
                    "Count down.", diff(pos, i))
    ranges = [(1, 5, ".."), (1, 5, "..."), (0, 4, ".."), (2, 6, "..."),
              (3, 3, ".."), (5, 5, "..."), (0, 3, "..."), (4, 8, ".."),
              (1, 4, "...")]
    for i, (a, b, dots) in enumerate(ranges):
        vals = list(range(a, b + 1)) if dots == ".." else list(range(a, b))
        out = insp(vals)
        bank.output(lesson, "range-to-array",
                    f"p ({a}{dots}{b}).to_a", out,
                    sd(out, insp(list(range(a, b + 1))) if dots == "..." else insp(list(range(a, b))),
                       str(len(vals)), "Error"),
                    ".. includes the end; ... excludes the end.",
                    "Inclusive versus exclusive range.", diff(pos, i))
    each_data = [["red", "green", "blue"], ["ruby", "sql", "html"],
                 ["cat", "dog"], ["one", "two", "three"],
                 ["Amina", "Omar"], ["x", "y", "z"], ["mon", "tue", "wed"],
                 ["small", "large"], ["north", "south", "east"]]
    for i, items in enumerate(each_data):
        lit = "[" + ", ".join(f'"{x}"' for x in items) + "]"
        out = "-".join(items) + "-"
        bank.output(lesson, "each-iteration",
                    f"{lit}.each {{ |item| print \"#{{item}}-\" }}", out,
                    sd(out, out.rstrip("-"), "-".join(reversed(items)) + "-",
                       "".join(items)),
                    "each yields every element in order to the block.",
                    "Block per element.", diff(pos, i))
    steps = [(0, 10, 2), (1, 10, 3), (0, 9, 3), (5, 20, 5), (10, 0, -2),
             (0, 100, 25), (2, 12, 2), (1, 7, 2), (20, 5, -5)]
    for i, (a, b, step) in enumerate(steps):
        vals = list(range(a, b + (1 if step > 0 else -1), step)) \
            if (step > 0 and a <= b) or (step < 0 and a >= b) else []
        # Ruby step includes endpoint if landed exactly
        vals = []
        v = a
        while (step > 0 and v <= b) or (step < 0 and v >= b):
            vals.append(v); v += step  # Ruby step includes endpoint if landed on
        out = ",".join(map(str, vals))
        bank.output(lesson, "step-loop",
                    f"{a}.step({b}, {step}) {{ |i| print \"#{{i}},\" }}",
                    out + ",", sd(out + ",", out, ",".join(map(str, reversed(vals))) + ",",
                                  str(len(vals))),
                    f"step moves by {step} from {a} toward {b}, including endpoint if landed on.",
                    "Stride iteration.", diff(pos, i))
    mc_rows = [
        ("3.times yields which values?",
         "0, 1, 2", ["1, 2, 3", "0, 1, 2, 3", "3 only"],
         "times counter starts at 0.", "Zero-based."),
        ("Difference between 1..5 and 1...5?",
         ".. includes 5; ... excludes 5",
         ["... includes 5", "Identical", ".. excludes 1"],
         "Two dots inclusive, three exclusive end.", "Range dots."),
        ("while versus until?",
         "while loops while truthy; until loops while falsy (until truthy)",
         ["Identical", "until is for arrays", "while runs once always"],
         "until is negated while.", "Negated loop."),
        ("break inside a block passed to each does what?",
         "Exits the iteration (the each call) ",
         ["Skips one element", "Restarts iteration", "Exits program"],
         "break leaves the yielding method; next skips element.",
         "Exit iteration."),
        ("next inside a block does what?",
         "Skips to the next iteration",
         ["Exits loop", "Returns from enclosing method always",
          "Repeats same element"],
         "next is Ruby's continue.", "Skip element."),
        ("redo inside a block does what?",
         "Repeats current iteration without rechecking condition",
         ["Exits loop", "Skips element", "Restarts program"],
         "redo can infinite-loop if misused.", "Repeat iteration."),
        ("each returns what?",
         "The original collection",
         ["Array of block results", "nil", "Last element"],
         "each returns receiver; map returns transformed array.",
         "Receiver return."),
        ("loop do ... end without break?",
         "Infinite loop; break is required to exit",
         ["Runs once", "Runs until nil", "Syntax error"],
         "Kernel#loop repeats forever until break.", "Explicit break."),
        ("for i in 1..3 versus (1..3).each — scope difference?",
         "for leaks i into outer scope; each block variable is block-local",
         ["Identical scoping", "each leaks", "for is faster always"],
         "each is preferred idiomatically.", "Block scope."),
    ]
    bank.facts(lesson, "loop-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(uptos):
        choice.append((
            f"Which code prints integers {a} through {b} inclusive, each followed by a comma?",
            f'{a}.upto({b}) {{ |i| print "#{{i}}," }}',
            [f'{a}.upto({b - 1}) {{ |i| print "#{{i}}," }}',
             f'{b}.downto({a}) {{ |i| print "#{{i}}," }}',
             f'{a}.times {{ |i| print "#{{i}}," }}'],
            "upto is inclusive and ascending.", "Inclusive ascent.",
            diff(pos, i)))
    bank.facts(lesson, "loop-choice", choice)
    scenarios = [
        ("Repeating an action exactly 5 times. Idiomatic?",
         "5.times { do_something }",
         ["for i in 1..5 as first choice", "while true with counter only",
          "loop without break"],
         "times expresses fixed repetition.", "Fixed count.", 1),
        ("Iterating a collection for side effects. Idiomatic?",
         "collection.each { |item| process(item) }",
         ["for item in collection as preferred style",
          "while index < length manual",
          "collection.map for side effects"],
         "each is idiomatic; map is for transformation.", "each for effects.", 1),
        ("Reading until a sentinel value appears. Loop?",
         "while/until with condition, or loop with break on sentinel",
         ["times with guessed count", "each on infinite range materialised",
          "redo"],
         "Condition-driven loop fits unknown count.", "Unknown count.", 2),
        ("Skipping invalid records while processing rest. Tool?",
         "next if invalid?(record) inside each",
         ["break on first invalid", "return from program",
          "redo invalid record"],
         "next skips one iteration.", "Skip record.", 1),
        ("Stopping search at first match. Tool?",
         "break when found, or use find/detect",
         ["next when found", "redo", "Continue scanning always"],
         "find expresses search directly.", "Early exit.", 1),
        ("Counting down launch sequence 10..1. Idiomatic?",
         "10.downto(1) { |n| puts n }",
         ["1.upto(10) reversed print", "10.times print",
          "while true"],
         "downto counts inclusively downward.", "Countdown.", 1),
        ("Processing huge file line by line. Approach?",
         "File.foreach(path) { |line| ... } streaming",
         ["File.read then split all", "readlines into array always",
          "loop with redo"],
         "foreach streams without loading all.", "Stream lines.", 2),
        ("Nested loops over grid coordinates. Idiomatic?",
         "(0...rows).each { |r| (0...cols).each { |c| ... } }",
         ["Goto labels", "While true nested", "Recursion only"],
         "Nested each with ranges is clear.", "Grid iteration.", 2),
        ("Accumulating a total. Idiomatic alternative to manual loop?",
         "numbers.sum or reduce(:+)",
         ["each with global total only", "times with puts",
          "sort then add"],
         "Enumerable aggregation expresses intent.", "Aggregate.", 2),
    ]
    bank.scenarios(lesson, "loop-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("3.times yields 0, 1, 2.", True, "Zero-based counter.", "Times."),
        ("(1...5).to_a includes 5.", False, "Three dots exclude end.", "Exclusive range."),
        ("each returns the original collection.", True,
         "Receiver is returned.", "Each return."),
        ("next exits the loop entirely.", False,
         "next skips one iteration; break exits.", "Skip versus exit."),
        ("until loops while condition is falsy.", True,
         "Negated while.", "Until."),
        ("for loop variable leaks into outer scope.", True,
         "Unlike block variables.", "Scope leak."),
        ("loop do requires break to terminate.", True,
         "Otherwise infinite.", "Break required."),
        ("(1..3).each yields 1, 2, 3.", True, "Inclusive range.", "Range each."),
        ("break with a value returns that value from the yielding method.", True,
         "break value is method result.", "Break value."),
    ]
    bank.truths(lesson, "loop-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("3.times { |i| puts i + 1 } # expected 0,1,2",
         "times yields 0..2; puts i directly, or use 1.upto(3) for 1..3",
         ["Add break", "Use downto", "Freeze i"],
         "Counter is zero-based; +1 shifts to 1..3.",
         "Zero-based counter."),
        ("(1...5).each { |n| puts n } # expected 5 included",
         "Use 1..5 inclusive range",
         ["Use 1...6 is also fix but 1..5 clearer", "Add puts 5 after",
          "Use downto"],
         "Three dots exclude endpoint.",
         "Exclusive range."),
        ("i = 0\nwhile i < 3\n  puts i\nend # infinite",
         "Increment i inside loop: i += 1",
         ["Change < to <=", "Add break after puts always runs once",
          "Use until"],
         "Counter never advances.",
         "Missing update."),
        ("items.each do |item|\n  break if item.nil?\n  process(item)\nend # wanted to skip nils",
         "Use next if item.nil? to skip, break stops all processing",
         ["Use redo", "Remove nil check", "Use return"],
         "break versus next confusion.",
         "Skip versus stop."),
        ("for i in 1..3\nend\nputs i # teammate claims error",
         "No error: for leaks i, prints 3; prefer each for block scope",
         ["i is block-local in for", "Prints nil", "Syntax error"],
         "for variable persists after loop.",
         "Scope leak."),
        ("loop do\n  puts 'hi'\nend # never ends",
         "Add break condition inside loop",
         ["Add next", "Use redo", "Freeze loop"],
         "loop is infinite without break.",
         "Missing break."),
        ("numbers.each { |n| total += n } # total undefined",
         "Initialise total = 0 before loop, or use numbers.sum",
         ["Use global $total without init", "Rename n", "Add break"],
         "Accumulator must be initialised (undefined local raises).",
         "Initialise accumulator."),
        ("(5..1).each { |n| puts n } # prints nothing, expected countdown",
         "Use 5.downto(1) or (1..5).reverse_each; ascending range 5..1 is empty",
         ["Use 5...1", "Add step -1 to each", "Freeze range"],
         "Ranges iterate ascending only.",
         "Empty range."),
        ("while line = gets\n  process(line)\nend # stops on empty line '' unexpectedly?",
         "Empty string is truthy; loop ends at nil EOF — check chomp/strip for blank-line handling explicitly",
         ["while line == true", "Use until line", "Break on '' automatically"],
         "Only nil/false falsy; blank line is \"\\n\" truthy.",
         "Truthiness."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "loop-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L6 methods
def l6(bank, lesson, pos):
    data = [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8),
            (15, 2), (8, 7)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "method-implicit-return",
                    f"def add(x, y)\n  x + y\nend\nputs add({a}, {b})",
                    a + b, nd(a + b),
                    "Last evaluated expression is returned implicitly.",
                    "Implicit return.", diff(pos, i))
    defaults = [(NAMES[i], None if i % 2 == 0 else "Dr") for i in range(9)]
    for i, (name, title) in enumerate(defaults):
        call = f'greet("{name}")' if title is None else f'greet("{name}", "{title}")'
        out = f"{title or 'Hello'}, {name}"
        bank.output(lesson, "method-default-args",
                    'def greet(name, title = "Hello")\n  "#{title}, #{name}"\nend\n'
                    f"puts {call}", out,
                    sd(out, f"Hello, {name}" if title else f"Hi, {name}",
                       f"{name}, {title or 'Hello'}", "Error"),
                    "Omitted arguments take defaults; supplied override.",
                    "Default arguments.", diff(pos, i))
    kwargs = [(NAMES[i], CITIES[i], ROLES[i]) for i in range(9)]
    for i, (name, city, role) in enumerate(kwargs):
        bank.output(lesson, "method-keyword-args",
                    "def profile(name:, city:, role: 'member')\n"
                    '  "#{name}/#{city}/#{role}"\nend\n'
                    f'puts profile(city: "{city}", name: "{name}", role: "{role}")',
                    f"{name}/{city}/{role}",
                    sd(f"{name}/{city}/{role}", f"{city}/{name}/{role}",
                       f"{name}/{city}/member", "Error"),
                    "Keyword arguments bind by name, order does not matter.",
                    "Named binding.", diff(pos, i))
    splats = [[1, 2, 3], [10, 20], [5, 5, 5, 5], [100], [7, 8, 9, 10],
              [3, 3], [50, 25, 25], [1, 1, 1, 1, 1], [40, 2]]
    for i, nums in enumerate(splats):
        bank.output(lesson, "method-splat-args",
                    "def total(*nums)\n  nums.sum\nend\n"
                    f"puts total({', '.join(map(str, nums))})",
                    sum(nums), nd(sum(nums)),
                    "*nums collects arguments into an array.",
                    "Splat collects.", diff(pos, i))
    yields = [NAMES[i] for i in range(9)]
    for i, name in enumerate(yields):
        bank.output(lesson, "method-yield-block",
                    "def announce\n  yield\n  puts 'done'\nend\n"
                    f'announce {{ puts "Hi {name}" }}',
                    f"Hi {name}\ndone",
                    sd(f"Hi {name}\ndone", f"done\nHi {name}", f"Hi {name}",
                       "done"),
                    "yield runs the caller's block, then method continues.",
                    "Block execution point.", diff(pos, i))
    facts_n = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    import math
    for i, n in enumerate(facts_n):
        bank.output(lesson, "method-recursion",
                    "def fact(n)\n  return 1 if n <= 1\n  n * fact(n - 1)\nend\n"
                    f"puts fact({n})", math.factorial(n),
                    nd(math.factorial(n)),
                    f"Recursion to base case gives {n}! = {math.factorial(n)}.",
                    "Unwind recursion.", diff(pos, i))
    mc_rows = [
        ("Implicit return in Ruby means...",
         "Last evaluated expression is returned without return keyword",
         ["Methods return nil always", "First expression returned",
          "Return is forbidden"],
         "Explicit return also works, especially for early exit.",
         "Last expression."),
        ("Predicate methods conventionally end with...?",
         "? and return truthy/falsy (e.g. empty?)",
         ["! ", "?", "Both ? and ! mean predicate"],
         "? signals boolean query.", "Question mark."),
        ("Bang methods (sort!) conventionally...",
         "Mutate receiver in place (or are more dangerous variant)",
         ["Return boolean", "Are private", "Raise errors always"],
         "Bang warns of mutation/surprise.", "Bang mutation."),
        ("Keyword argument syntax in definition?",
         "def f(name:, age: 18) — required and optional keywords",
         ["def f(name=, age)", "def f(:name)", "def f(name => age)"],
         "Colon after name denotes keyword.", "Keyword colon."),
        ("What does block_given? check?",
         "Whether a block was passed to the method",
         ["Whether block returns true", "Whether method is defined",
          "Whether arguments given"],
         "Guard yield with block_given?.", "Block presence."),
        ("Splat *args collects...",
         "Remaining positional arguments into an array",
         ["Keyword arguments into hash", "Block into proc",
          "Return values"],
         "**kwargs collects keywords; &block captures block.",
         "Splat array."),
        ("Method visibility default in a class?",
         "Public (except initialize is private)",
         ["Private", "Protected", "Static"],
         "initialize is private by default.", "Public default."),
        ("What does return inside a method do?",
         "Exits method immediately with given value",
         ["Exits program", "Returns from block only always",
          "Continues method"],
         "Early return for guard clauses.", "Early exit."),
        ("Operator methods like + can be...",
         "Defined/overloaded in classes (def +(other))",
         ["Never redefined", "Only for Integer", "Defined with def plus"],
         "Operators are methods in Ruby.", "Operators are methods."),
    ]
    bank.facts(lesson, "method-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(data):
        choice.append((
            f"Which method correctly returns the product so product({a}, {b}) == {a*b}?",
            "def product(x, y)\n  x * y\nend",
            ["def product(x, y)\n  puts x * y\nend",
             "function product(x, y) { x * y }",
             "def product(x, y)\n  return puts x * y\nend"],
            "Last expression returned; puts version returns nil.",
            "Return versus print.", diff(pos, i)))
    bank.facts(lesson, "method-choice", choice)
    scenarios = [
        ("Helper computes discount used in three places. Design?",
         "One method returning discounted price, called in all places",
         ["Copy-paste formula", "Method that puts price",
          "Global variable"],
         "Single definition returning value.", "DRY method.", 1),
        ("Optional currency defaulting to USD. Signature?",
         'def price(amount, currency = "USD")',
         ['def price(currency = "USD", amount) with required after optional',
          "Global currency", "Keyword required always"],
         "Optional positional args come last.", "Defaults last.", 1),
        ("Many optional settings confusing positional order. Solution?",
         "Keyword arguments with defaults",
         ["More positional booleans", "Global hash mutated",
          "Array argument undocumented"],
         "Keywords self-document call sites.", "Keyword clarity.", 2),
        ("Method should accept a block for custom formatting. Design?",
         "yield value to block, guard with block_given? if optional",
         ["Pass string code and eval", "Global proc",
          "Subclass per format"],
         "Blocks are Ruby's callback idiom.", "Yield to block.", 2),
        ("Validation fails in a method. Signal?",
         "Raise ArgumentError with clear message",
         ["puts error and continue", "Return magic -1 silently",
          "Exit program"],
         "Exceptions cannot be ignored accidentally.", "Raise error.", 2),
        ("Method modifies argument array unexpectedly. Better?",
         "Return new array (map) instead of mutating caller's data, or document bang",
         ["Mutate silently", "Freeze caller array", "Global copy"],
         "Avoid surprising side effects.", "No surprise mutation.", 2),
        ("Long method doing five things. Refactor?",
         "Extract smaller methods with descriptive names",
         ["Add comments only", "Make it class method", "Duplicate it"],
         "Small methods are testable and readable.", "Extract method.", 2),
        ("Predicate naming for checking admin status?",
         "admin? returning boolean",
         ["is_admin! ", "check_admin returning string",
          "admin_status? returning role"],
         "? suffix signals boolean.", "Predicate naming.", 1),
        ("Recursive tree walk on very deep data. Caution?",
         "Ruby stack can overflow (SystemStackError); consider iteration for deep structures",
         ["Ruby optimises tail calls by default", "Recursion unlimited",
          "Use puts"],
         "No tail-call optimisation by default.", "Stack limits.", 3),
    ]
    bank.scenarios(lesson, "method-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Last expression in a method is returned implicitly.", True,
         "Implicit return.", "Last expression."),
        ("puts inside a method makes it return the printed value.", False,
         "puts returns nil.", "Nil return."),
        ("Keyword arguments can be passed in any order.", True,
         "Bound by name.", "Named binding."),
        ("Predicate methods end with ? by convention.", True,
         "Boolean query naming.", "Question suffix."),
        ("Ruby methods must declare return types.", False,
         "Dynamic typing.", "No declarations."),
        ("yield without a block raises LocalJumpError.", True,
         "Guard with block_given?.", "Block required."),
        ("Splat arguments collect into an array.", True,
         "*args is an array.", "Splat array."),
        ("initialize is private by default.", True,
         "Called via new.", "Private initialize."),
        ("Early return is idiomatic for guard clauses.", True,
         "return if invalid pattern.", "Guard clause."),
    ]
    bank.truths(lesson, "method-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("def add(x, y)\n  puts x + y\nend\nresult = add(2, 3) # result nil",
         "Return the value: x + y as last expression (puts only for display)",
         ["Add return before puts", "Rename add", "Freeze result"],
         "puts returns nil.",
         "Print versus return."),
        ("def greet(title = 'Hi', name)\n  \"#{title} #{name}\"\nend",
         "Required parameters before optional: def greet(name, title = 'Hi')",
         ["Remove default in calls", "Swap interpolation", "Use keywords incorrectly"],
         "Optional before required causes confusing binding (allowed in Ruby but poor style / surprising).",
         "Parameter order."),
        ("def fact(n)\n  n * fact(n - 1)\nend\nputs fact(3)",
         "Add base case: return 1 if n <= 1",
         ["Call fact(0)", "Add puts", "Remove return"],
         "Infinite recursion without base case.",
         "Missing base case."),
        ("def announce\n  yield\nend\nannounce # no block",
         "Guard with block_given? or pass a block; yield without block raises LocalJumpError",
         ["Add return", "Rename announce", "Freeze block"],
         "Yield requires a block.",
         "Block guard."),
        ("def total(*nums)\n  nums.sum\nend\nputs total([1, 2, 3]) # expected 6",
         "Splat wraps array as one element; call total(1,2,3) or total(*[1,2,3])",
         ["Remove splat and keep call", "Use puts", "Freeze nums"],
         "nums becomes [[1,2,3]], sum fails on array element.",
         "Splat wrapping."),
        ("def admin?(user)\n  user.role\nend # returns :admin symbol, truthy but not boolean",
         "Return boolean: user.role == :admin",
         ["Rename to admin!", "Add puts", "Freeze user"],
         "Predicate should return true/false.",
         "Boolean predicate."),
        ("def process(items)\n  items.sort!\nend # caller array mutated unexpectedly",
         "Use items.sort (non-bang) and return result, or document mutation",
         ["Freeze items in caller only", "Rename process!",
          "Add puts"],
         "Bang mutates caller's array.",
         "Surprise mutation."),
        ("def greet(name:)\n  \"Hi #{name}\"\nend\ngreet('Mina')",
         "Pass keyword: greet(name: 'Mina')",
         ["Remove colon in definition to make positional",
          "Add parentheses only", "Use symbol"],
         "Required keyword argument missing.",
         "Keyword call."),
        ("def double(x)\n  return x * 2\n  puts 'done'\nend",
         "Code after return is unreachable; move puts before return or remove it",
         ["Add second return", "Rename double", "Freeze x"],
         "Return exits immediately.",
         "Unreachable code."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "method-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L7 arrays
def l7(bank, lesson, pos):
    arrays = [[4, 7, 9], [10, 20, 30, 40], [5, 3, 8], [100, 200],
              [1, 2, 3, 4, 5], [9, 9, 9], [7, 14, 21, 28], [3, 6, 9, 12],
              [50, 40, 30]]
    for i, arr in enumerate(arrays):
        idx = i % len(arr)
        bank.output(lesson, "array-index",
                    f"scores = {arr}\nputs scores[{idx}]", arr[idx],
                    nd(arr[idx]),
                    f"Indexes start at 0; index {idx} holds {arr[idx]}.",
                    "Zero-based index.", diff(pos, i))
    for i, arr in enumerate(arrays):
        bank.output(lesson, "array-negative-index",
                    f"scores = {arr}\nputs scores[-1]", arr[-1],
                    nd(arr[-1]),
                    "Negative indexes count from the end; -1 is last.",
                    "From the end.", diff(pos, i))
    slices = [([1, 2, 3, 4, 5], 1, 3), ([10, 20, 30, 40], 0, 2),
              ([5, 6, 7, 8], 2, 2), ([9, 8, 7, 6, 5], 1, 4),
              ([1, 1, 2, 3, 5], 3, 2), ([100, 200, 300], 1, 1),
              ([4, 4, 4, 4], 0, 4), ([7, 14, 21, 28], 2, 5),
              ([3, 6, 9], 0, 10)]
    for i, (arr, start, length) in enumerate(slices):
        out = insp(arr[start:start + length])
        bank.output(lesson, "array-slice",
                    f"p {arr}[{start}, {length}]", out,
                    sd(out, insp(arr[start:]), insp(arr[:length]),
                       insp(arr[start + 1:start + 1 + length])),
                    "array[start, length] returns a subarray (empty/padded rules apply beyond bounds).",
                    "Start plus length.", diff(pos, i))
    for i, arr in enumerate(arrays):
        bank.output(lesson, "array-first-last-length",
                    f"a = {arr}\nputs \"#{{a.first}},#{{a.last}},#{{a.length}}\"",
                    f"{arr[0]},{arr[-1]},{len(arr)}",
                    sd(f"{arr[0]},{arr[-1]},{len(arr)}",
                       f"{arr[-1]},{arr[0]},{len(arr)}",
                       f"{arr[0]},{arr[-1]},{len(arr)-1}", str(len(arr))),
                    "first/last/length access ends and count.",
                    "Ends and count.", diff(pos, i))
    pushes = [([1, 2], 3), ([5], 9), ([], 7), ([10, 20, 30], 40),
              ([3, 3], 3), ([8, 6], 4), ([1], 2), ([9, 8, 7], 6),
              ([2, 4, 6], 8)]
    for i, (arr, extra) in enumerate(pushes):
        out = insp(arr + [extra])
        bank.output(lesson, "array-push-shovel",
                    f"a = {arr}\na << {extra}\np a", out,
                    sd(out, insp(arr), insp([extra] + arr),
                       insp((arr + [extra])[::-1])),
                    "<< appends to the end in place (push does the same).",
                    "Append at end.", diff(pos, i))
    pops = [([1, 2, 3], "pop"), ([5, 6], "shift"), ([9, 8, 7], "pop"),
            ([1, 2], "unshift(0)"), ([4, 5, 6], "shift"), ([10, 20], "pop"),
            ([3, 1, 4], "unshift(0)"), ([7], "pop"), ([2, 4, 6, 8], "shift")]
    for i, (arr, op) in enumerate(pops):
        a = list(arr)
        if op == "pop":
            val = a.pop(); code = f"a = {arr}\nv = a.pop\nputs \"#{{v}}|#{{a.join(',')}}\""
        elif op == "shift":
            val = a.pop(0); code = f"a = {arr}\nv = a.shift\nputs \"#{{v}}|#{{a.join(',')}}\""
        else:
            val = 0; a = [0] + a
            code = f"a = {arr}\na.unshift(0)\nv = a.first\nputs \"#{{v}}|#{{a.join(',')}}\""
        out = f"{val}|{','.join(map(str, a))}"
        bank.output(lesson, "array-stack-queue", code, out,
                    sd(out, f"{val}|{','.join(map(str, arr))}", out[::-1],
                       f"{','.join(map(str, a))}|{val}"),
                    "pop/shift remove from end/start; unshift prepends.",
                    "Which end?", diff(pos, i))
    mc_rows = [
        ("First index of a Ruby array?", "0", ["1", "-1", "None"],
         "Zero-based indexing.", "Zero-based."),
        ("What does array[-1] return?",
         "Last element", ["Error", "First element", "nil always"],
         "Negative indexes count from end.", "From end."),
        ("Out-of-bounds index array[100] returns?",
         "nil (no error)", ["Error", "0", "Last element"],
         "Missing indexes return nil; fetch raises instead.",
         "Nil on missing."),
        ("fetch versus [] for missing index?",
         "fetch raises IndexError (or returns default if given); [] returns nil",
         ["Identical", "fetch returns nil", "[] raises"],
         "fetch is strict access.", "Strict fetch."),
        ("sort versus sort! ?",
         "sort returns new array; sort! mutates in place",
         ["Identical", "sort! returns boolean", "sort mutates"],
         "Bang mutation convention.", "Bang sorts in place."),
        ("What does join do?",
         "Concatenates elements into string with separator",
         ["Splits string", "Adds numbers", "Removes duplicates"],
         "join is inverse of split.", "Array to string."),
        ("uniq does what?",
         "Returns array with duplicates removed (first occurrences kept)",
         ["Sorts array", "Counts elements", "Reverses array"],
         "uniq deduplicates.", "Remove duplicates."),
        ("include? checks...",
         "Whether array contains the value (using ==)",
         ["Whether index exists", "Whether array is sorted",
          "Whether element is symbol"],
         "Membership test.", "Contains value."),
        ("Flattening nested arrays?",
         "flatten returns one-level-deep flattened array (or specified depth)",
         ["join flattens", "sort flattens", "compact flattens"],
         "flatten removes nesting.", "Remove nesting."),
    ]
    bank.facts(lesson, "array-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, arr in enumerate(arrays):
        choice.append((
            f"Given a = {arr}, which expression gives the last element ({arr[-1]})?",
            "a[-1] or a.last",
            ["a[length]", "a[0]", "a[last]"],
            "Negative index -1 and last both give final element.",
            "Last element access.", diff(pos, i)))
    bank.facts(lesson, "array-choice", choice)
    scenarios = [
        ("Highest score in a list. Idiomatic?",
         "scores.max", ["scores.sort.last is only way", "scores.length",
                        "scores.sum"],
         "max expresses intent directly.", "Maximum.", 1),
        ("Removing duplicate tags. Best?",
         "tags.uniq", ["tags.sort only", "tags.compact",
                       "tags.flatten"],
         "uniq deduplicates.", "Deduplicate.", 1),
        ("Queue processing oldest first. Operations?",
         "push to enqueue, shift to dequeue (or Queue class for threads)",
         ["pop for oldest", "sort before each", "unshift/pop reversed queue semantics confusion"],
         "FIFO: add end, take front.", "First in first out.", 2),
        ("Displaying list as 'a, b, c'. Best?",
         "items.join(', ')", ["puts items", "p items for users",
                              "items.to_s in Ruby 3 gives inspect form"],
         "join formats cleanly.", "Join with separator.", 1),
        ("Checking membership. Idiomatic?",
         "items.include?(target)", ["items.index(target) != nil as only way",
                                    "items == target", "items.count(target) > 0 always preferred"],
         "include? is clear membership.", "Membership.", 1),
        ("Accessing index that must exist; fail loudly if not. Best?",
         "array.fetch(index)", ["array[index] returning nil silently",
                                "array.first", "array.compact"],
         "fetch raises on missing index.", "Strict access.", 2),
        ("Sorting strings case-insensitively. Approach?",
         "sort_by { |s| s.downcase }",
         ["sort (case-sensitive ASCII order)", "reverse.sort",
          "shuffle"],
         "sort_by with downcase key.", "Case-insensitive sort.", 2),
        ("Removing nils from array. Method?",
         "compact", ["uniq", "flatten", "reject! always returns array"],
         "compact removes nil elements.", "Remove nils.", 1),
        ("Taking first 3 elements safely. Method?",
         "array.first(3) or array.take(3)",
         ["array[0..2] only way", "array.pop(3)", "array.shift(3) mutates original"],
         "first(n)/take(n) do not mutate.", "Take prefix.", 2),
    ]
    bank.scenarios(lesson, "array-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Array indexes start at 0.", True, "Zero-based.", "Indexing."),
        ("array[-1] is the last element.", True, "Negative from end.", "Negative index."),
        ("Out-of-bounds [] access raises an error.", False,
         "Returns nil; fetch raises.", "Nil return."),
        ("<< appends in place.", True, "Shovel mutates.", "Append."),
        ("sort modifies the original array.", False,
         "sort returns new; sort! mutates.", "Bang mutation."),
        ("join converts array to string.", True, "With separator.", "Join."),
        ("uniq removes duplicates.", True, "First occurrences kept.", "Deduplicate."),
        ("compact removes false values.", False,
         "compact removes nil only, not false.", "Nil only."),
        ("Arrays can hold mixed types.", True,
         "Heterogeneous arrays allowed.", "Mixed types."),
    ]
    bank.truths(lesson, "array-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("a = [10, 20, 30]\nputs a[3] # expected 30, prints blank",
         "Use a[2] or a.last; index 3 is out of bounds returning nil",
         ["Add element", "Use a[-0]", "Freeze a"],
         "Last index is length-1.",
         "Off-by-one."),
        ("a = [3, 1, 2]\na.sort\nputs a.first # expected 1",
         "Assign a = a.sort or use a.sort!; sort returns new array",
         ["Echo louder", "Use reverse", "Freeze a"],
         "Non-bang sort does not mutate.",
         "Ignored return."),
        ("puts items # expected [\"a\", \"b\"] inspect form",
         "Use p items for inspect; puts prints element per line",
         ["Use print items", "Join items", "Freeze items"],
         "puts flattens arrays.",
         "Inspect versus puts."),
        ("a = [1, 2, 3]\nb = a\nb << 4\nputs a.length # expected 3",
         "Dup array: b = a.dup for independence",
         ["Use == assignment", "Freeze b", "Rename b"],
         "Shared reference mutation.",
         "Aliasing."),
        ("queue.shift # on empty array returns nil, then nil.process crashes",
         "Guard empty? or check nil before processing",
         ["Use pop instead", "Freeze queue", "Add puts"],
         "shift on empty returns nil.",
         "Empty queue."),
        ("names.sort # capitalised names sort before lowercase unexpectedly",
         "Use sort_by { |n| n.downcase } for case-insensitive order",
         ["Reverse sort", "Shuffle", "Upcase originals permanently"],
         "ASCII ordering puts uppercase first.",
         "Case-sensitive sort."),
        ("a = [1, nil, 2, false]\np a.compact # expected [1, 2]",
         "compact removes nil only, false remains: [1, 2, false]; reject false explicitly if needed",
         ["Use uniq", "Use flatten", "Freeze a"],
         "compact nil-only semantics.",
         "Compact semantics."),
        ("index = items.index(target)\nputs items[index + 1] # crashes when target missing",
         "Guard index.nil? before arithmetic; index returns nil when absent",
         ["Use include? only", "Freeze items", "Add puts"],
         "Nil arithmetic raises NoMethodError.",
         "Missing element."),
        ("a = [1, 2, 3]\nputs a.fetch(5) # teammate claims nil",
         "fetch raises IndexError for out-of-bounds; use a[5] for nil or fetch(5, default)",
         ["fetch returns nil always", "Remove fetch", "Freeze a"],
         "Strict fetch semantics.",
         "Fetch strictness."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "array-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L8 hashes & symbols
def l8(bank, lesson, pos):
    users = [(NAMES[i], ROLES[i], 20 + i) for i in range(9)]
    for i, (name, role, age) in enumerate(users):
        bank.output(lesson, "hash-symbol-access",
                    f'user = {{ name: "{name}", role: :{role}, age: {age} }}\n'
                    'puts "#{user[:name]} (#{user[:role]})"',
                    f"{name} ({role})",
                    sd(f"{name} ({role})", f"{role} ({name})", name,
                       f"{name} ({age})"),
                    "Symbol keys accessed with hash[:key]; name: syntax creates symbol keys.",
                    "Symbol key lookup.", diff(pos, i))
    for i, (name, role, age) in enumerate(users):
        bank.output(lesson, "hash-string-vs-symbol-key",
                    f'user = {{ "name" => "{name}", name: "{name}2" }}\n'
                    "puts user[:name]",
                    f"{name}2",
                    sd(f"{name}2", name, "nil", "Error"),
                    "String key \"name\" and symbol key :name are different keys.",
                    "Key type matters.", diff(pos, i))
    fetches = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(fetches):
        bank.output(lesson, "hash-fetch-default",
                    f'user = {{ name: "{name}" }}\n'
                    f'puts user.fetch(:role, :{role})', role,
                    sd(role, "nil", name, "Error"),
                    "fetch with default returns default when key missing, without raising.",
                    "Fetch default.", diff(pos, i))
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
        def ruby_hash(d):
            return "{" + ", ".join(f"{k}: {v}" for k, v in d.items()) + "}"
        out = ",".join(f"{k}={v}" for k, v in merged.items())
        bank.output(lesson, "hash-merge",
                    f"a = {ruby_hash(a)}\nb = {ruby_hash(b)}\n"
                    "merged = a.merge(b)\n"
                    'puts merged.map { |k, v| "#{k}=#{v}" }.join(",")',
                    out,
                    sd(out, ",".join(f"{k}={v}" for k, v in {**b, **a}.items()),
                       ",".join(f"{k}={v}" for k, v in a.items()), str(len(merged))),
                    "merge returns new hash; argument's values win on duplicate keys.",
                    "Later wins.", diff(pos, i))
    digs = [(NAMES[i], CITIES[i]) for i in range(9)]
    for i, (name, city) in enumerate(digs):
        bank.output(lesson, "hash-dig-nested",
                    f'data = {{ user: {{ name: "{name}", address: {{ city: "{city}" }} }} }}\n'
                    "puts data.dig(:user, :address, :city)", city,
                    sd(city, name, "nil", "Error"),
                    "dig traverses nested hashes/arrays safely, returning nil if a step is missing.",
                    "Nested dig.", diff(pos, i))
    transforms = [({"a": 1, "b": 2}, 10), ({"x": 5}, 3), ({"p": 2, "q": 4}, 100),
                  ({"m": 7}, 2), ({"a": 10, "b": 20, "c": 30}, 1),
                  ({"k": 3}, 9), ({"s": 6, "t": 6}, 5), ({"u": 1}, 1000),
                  ({"v": 8, "w": 9}, 2)]
    for i, (h, mult) in enumerate(transforms):
        out = ",".join(str(v * mult) for v in h.values())
        ruby_h = "{" + ", ".join(f"{k}: {v}" for k, v in h.items()) + "}"
        bank.output(lesson, "hash-transform-values",
                    f"h = {ruby_h}\n"
                    f"puts h.transform_values {{ |v| v * {mult} }}.values.join(',')",
                    out, sd(out, ",".join(str(v) for v in h.values()),
                            ",".join(str(v + mult) for v in h.values()),
                            str(sum(h.values()) * mult)),
                    "transform_values returns new hash with each value mapped.",
                    "Map values.", diff(pos, i))
    mc_rows = [
        ("Symbol syntax and nature?",
         ":name — immutable, interned identifier",
         ['"name" with colon', "Mutable string", "Variable"],
         "Symbols are identifiers, efficient as hash keys.",
         "Immutable identifier."),
        ("Hash syntax { name: 'Mina' } creates which key?",
         "Symbol :name", ["String 'name'", "Variable name", "Constant"],
         "Label syntax creates symbol keys.",
         "Symbol key."),
        ("Missing key access hash[:missing] returns?",
         "nil (fetch raises KeyError instead)",
         ["Error always", "0", "Empty string"],
         "[] is lenient; fetch is strict.",
         "Nil versus raise."),
        ("Hash default value Hash.new(0) does what?",
         "Missing keys return 0 without storing them",
         ["All values become 0", "Keys default to 0", "Hash is frozen"],
         "Useful for counters: counts[word] += 1.",
         "Default value."),
        ("Hash.new { |h, k| h[k] = [] } pattern?",
         "Default block creates and stores array per key (grouping)",
         ["Returns same array for all keys if using Hash.new([]) — shared object trap",
          "Syntax error", "Freezes hash"],
         "Block form avoids shared mutable default.",
         "Grouping default."),
        ("keys / values / to_a on hash return?",
         "Arrays of keys, values, or [key, value] pairs in insertion order",
         ["Sets", "Strings", "Hashes"],
         "Hashes preserve insertion order in Ruby.",
         "Insertion order."),
        ("Symbol to string and back?",
         ":admin.to_s == 'admin'; 'admin'.to_sym == :admin",
         ["Symbols cannot convert", "to_s adds colon",
          "to_sym creates variable"],
         "Conversion methods exist both ways.",
         "Convert."),
        ("Hash equality {a: 1} == {a: 1}?",
         "true — content equality regardless of order",
         ["false — different objects", "Only with equal?",
          "Error"],
         "== compares content; equal? compares identity.",
         "Content equality."),
        ("Keyword arguments versus options hash in Ruby 3?",
         "Keywords are separate from positional hashes; no auto-conversion",
         ["Identical always", "Hashes convert to keywords automatically in Ruby 3",
          "Keywords deprecated"],
         "Ruby 3 separated positional and keyword arguments.",
         "Ruby 3 separation."),
    ]
    bank.facts(lesson, "hash-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, role, age) in enumerate(users):
        choice.append((
            f'Which hash stores name "{name}" and role :{role} with symbol keys?',
            f'{{ name: "{name}", role: :{role} }}',
            [f'{{ "name" => "{name}", "role" => "{role}" }} (string keys)',
             f'[name: "{name}", role: :{role}]',
             f'{{ :name = "{name}", :role = :{role} }}'],
            "Label syntax name: creates symbol keys.",
            "Symbol key syntax.", diff(pos, i)))
    bank.facts(lesson, "hash-choice", choice)
    scenarios = [
        ("Counting word frequencies. Idiomatic?",
         "counts = Hash.new(0); words.each { |w| counts[w] += 1 } or words.tally",
         ["Hash.new([]) shared", "Array of pairs searched manually",
          "Global counter"],
         "Default 0 or tally counts frequencies.", "Frequency hash.", 2),
        ("Grouping orders by status. Idiomatic?",
         "orders.group_by(&:status) or Hash with default block",
         ["Sort only", "Hash.new([]) shared array trap",
          "Manual nested loops only"],
         "group_by builds hash of arrays.", "Group by key.", 2),
        ("Config defaults plus overrides. Best?",
         "defaults.merge(overrides) so overrides win",
         ["overrides.merge(defaults)", "Mutate defaults with merge! unintentionally",
          "Concatenate hashes as strings"],
         "Merge order decides precedence.", "Overrides last.", 2),
        ("Nested API response access that may miss keys. Safe?",
         "data.dig(:user, :address, :city)",
         ["data[:user][:address][:city] crashing on nil",
          "rescue all", "puts data"],
         "dig returns nil for missing steps.", "Safe dig.", 2),
        ("Required config key must exist; fail loudly. Best?",
         "config.fetch(:api_key)",
         ["config[:api_key] returning nil silently",
          "config.api_key", "config.values.first"],
         "fetch raises KeyError when missing.", "Strict fetch.", 2),
        ("Choosing symbol versus string keys for internal options?",
         "Symbols for identifier-like keys; strings for external/JSON data keys",
         ["Always strings", "Always symbols including JSON",
          "Integers"],
         "JSON parses to string keys unless symbolize_names.", "Key choice.", 2),
        ("Iterating hash pairs for a report. Idiomatic?",
         "hash.each { |key, value| puts \"#{key}: #{value}\" }",
         ["hash.each { |pair| puts pair } only",
          "for key in hash", "hash.map without block"],
         "Block destructures pair into key/value.", "Pair iteration.", 1),
        ("Inverting a hash (values become keys). Method/caution?",
         "hash.invert — duplicate values overwrite",
         ["hash.reverse", "hash.flip", "hash.to_a.reverse.to_h always safe"],
         "invert loses duplicates.", "Invert caution.", 2),
        ("Selecting subset of keys (Rails-style slice). Ruby core?",
         "hash.slice(:name, :role) (Ruby 2.5+)",
         ["hash.select_keys", "hash.only", "hash.compact"],
         "slice extracts given keys.", "Slice keys.", 2),
    ]
    bank.scenarios(lesson, "hash-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("{ name: 'Mina' } has symbol key :name.", True,
         "Label syntax.", "Symbol key."),
        ("hash[:missing] raises KeyError.", False,
         "Returns nil; fetch raises.", "Lenient access."),
        ("Hashes preserve insertion order.", True,
         "Ordered since Ruby 1.9.", "Insertion order."),
        ("Symbols are mutable like strings.", False,
         "Symbols immutable.", "Immutable."),
        ("merge modifies the receiver.", False,
         "merge returns new; merge! modifies.", "Bang mutation."),
        ("Hash.new(0) stores 0 for missing keys on access.", False,
         "Returns default without storing (unless block stores).",
         "Default not stored."),
        ("dig returns nil if intermediate key missing.", True,
         "Safe traversal.", "Dig safety."),
        ("'admin'.to_sym == :admin is true.", True,
         "Conversion equality.", "Symbol conversion."),
        ("Duplicate keys in hash literal: last wins.", True,
         "Later value overwrites.", "Last wins."),
    ]
    bank.truths(lesson, "hash-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("user = { 'name' => 'Mina' }\nputs user[:name] # blank",
         "Use matching key type: user['name'] or define with symbol key name:",
         ["Add to_s", "Freeze user", "Use fetch without default"],
         "String and symbol keys differ.",
         "Key type mismatch."),
        ("counts = Hash.new([])\ncounts[:a] << 1\np counts[:b] # [1] unexpected",
         "Use default block Hash.new { |h,k| h[k] = [] } so each key gets own array",
         ["Freeze counts", "Use symbols", "Add puts"],
         "Shared mutable default object.",
         "Shared default trap."),
        ("config = defaults.merge!(overrides) # defaults mutated for later use",
         "Use merge (non-bang) to keep defaults unchanged",
         ["Freeze overrides", "Rename config", "Add puts"],
         "merge! mutates receiver.",
         "Bang mutation."),
        ("data[:user][:address][:city] # crashes when user missing",
         "Use data.dig(:user, :address, :city)",
         ["Rescue all silently", "Freeze data", "Use fetch chain without defaults"],
         "Nil intermediate raises NoMethodError.",
         "Nested nil."),
        ("api_key = config[:api_key] # nil silently, fails later confusingly",
         "Use config.fetch(:api_key) to fail fast with KeyError",
         ["Add puts", "Freeze config", "Use symbol"],
         "Silent nil propagates.",
         "Fail fast."),
        ("h = { a: 1, a: 2 }\nputs h[:a] # expected 1",
         "Duplicate keys: last wins, prints 2; remove duplicate",
         ["Freeze h", "Use string key", "Add puts"],
         "Last duplicate overwrites.",
         "Duplicate key."),
        ("options = { verbose: true }\ndef run(verbose: false); end\nrun(options) # Ruby 3 error",
         "Pass keywords with double splat: run(**options)",
         ["Pass as string", "Remove keyword", "Freeze options"],
         "Ruby 3 keyword separation.",
         "Keyword splat."),
        ("hash.each { |key| puts key } # prints pairs, expected keys only",
         "Destructure: each { |key, value| puts key } or each_key",
         ["Use map", "Freeze hash", "Add break"],
         "Single block param receives [key, value] pair.",
         "Pair destructuring."),
        ("inverted = { a: 1, b: 1 }.invert\np inverted # one entry lost",
         "Duplicate values overwrite on invert; group instead if duplicates matter",
         ["Freeze hash", "Use string keys", "Add puts"],
         "Invert loses duplicates.",
         "Invert duplicates."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "hash-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L9 blocks, procs, enumerable
def l9(bank, lesson, pos):
    maps = [([1, 2, 3], 2), ([5, 10], 3), ([2, 4, 6], 10), ([1, 1, 1], 5),
            ([3, 7], 4), ([10, 20, 30], 2), ([4, 9], 1), ([6, 6, 6], 6),
            ([2, 3, 5, 7], 3)]
    for i, (arr, mult) in enumerate(maps):
        out = insp([x * mult for x in arr])
        bank.output(lesson, "enumerable-map",
                    f"p {arr}.map {{ |n| n * {mult} }}", out,
                    sd(out, insp(arr), insp([x + mult for x in arr]),
                       str(sum(arr) * mult)),
                    "map returns new array of block results.",
                    "Transform each.", diff(pos, i))
    filters = [[1, 2, 3, 4, 5, 6], [10, 15, 20, 25], [3, 6, 9, 12],
               [1, 3, 5, 7], [8, 9, 10, 11, 12], [100, 50, 25],
               [2, 4, 6, 8], [13, 14, 15, 16], [5, 10, 15, 20, 25]]
    for i, arr in enumerate(filters):
        evens = [x for x in arr if x % 2 == 0]
        bank.output(lesson, "enumerable-select",
                    f"p {arr}.select {{ |n| n.even? }}", insp(evens),
                    sd(insp(evens), insp([x for x in arr if x % 2]),
                       insp(arr), str(len(evens))),
                    "select keeps elements where block returns truthy.",
                    "Keep matching.", diff(pos, i))
    for i, arr in enumerate(filters):
        odds = [x for x in arr if x % 2 == 1]
        bank.output(lesson, "enumerable-reject",
                    f"p {arr}.reject {{ |n| n.even? }}", insp(odds),
                    sd(insp(odds), insp([x for x in arr if x % 2 == 0]),
                       insp(arr), "[]"),
                    "reject is inverse of select: drops matching elements.",
                    "Drop matching.", diff(pos, i))
    reduces = [([1, 2, 3, 4], 0), ([10, 20, 30], 5), ([5, 5, 5], 0),
               ([100, 200], 50), ([2, 3, 4], 1), ([7, 8, 9], 0),
               ([1, 1, 1, 1], 10), ([40, 2], 8), ([6, 7], 100)]
    for i, (arr, init) in enumerate(reduces):
        total = init + sum(arr)
        bank.output(lesson, "enumerable-reduce",
                    f"puts {arr}.reduce({init}) {{ |sum, n| sum + n }}",
                    total, nd(total),
                    f"reduce folds with initial {init}, totalling {total}.",
                    "Fold accumulator.", diff(pos, i))
    words_list = [["apple", "banana", "cherry"], ["ruby", "sql", "html"],
                  ["cat", "elephant", "dog"], ["one", "two", "three"],
                  ["a", "bb", "ccc"], ["north", "south", "east"],
                  ["red", "green", "blue"], ["small", "large", "medium"],
                  ["php", "ruby", "python"]]
    for i, words in enumerate(words_list):
        lit = "[" + ", ".join(f'"{w}"' for w in words) + "]"
        out = insp(sorted(words, key=lambda w: (len(w), w)))
        bank.output(lesson, "enumerable-sort-by",
                    f"p {lit}.sort_by {{ |w| [w.length, w] }}", out,
                    sd(out, insp(sorted(words)), insp(words),
                       insp(sorted(words, key=len, reverse=True))),
                    "sort_by orders by block's return value ([length, word] breaks ties alphabetically).",
                    "Sort key.", diff(pos, i))
    lambda_cases = [(5, 2), (10, 3), (7, 7), (3, 4), (12, 1), (9, 9),
                    (6, 5), (20, 2), (4, 8)]
    for i, (a, b) in enumerate(lambda_cases):
        bank.output(lesson, "lambda-call",
                    f"multiply = ->(x, y) {{ x * y }}\nputs multiply.call({a}, {b})",
                    a * b, nd(a * b),
                    "Lambda created with -> and invoked with call (or .()).",
                    "Lambda call.", diff(pos, i))
    mc_rows = [
        ("Block syntax forms?",
         "{ |x| ... } for single-line, do |x| ... end for multi-line",
         ["[ |x| ... ]", "( |x| ... )", "begin |x| end"],
         "Braces bind tighter than do/end.", "Block delimiters."),
        ("map versus each return?",
         "map returns transformed array; each returns original collection",
         ["Both return original", "each returns transformed",
          "map returns nil"],
         "Use map for transformation, each for side effects.",
         "Return values."),
        ("Symbol-to-proc &:upcase does what?",
         "Converts symbol to proc calling upcase on each element: map(&:upcase)",
         ["Creates symbol array", "Freezes strings", "Calls upcase once"],
         "&:method is shorthand for { |x| x.method }.",
         "Symbol to proc."),
        ("Lambda versus proc arity?",
         "Lambda checks argument count strictly; proc is lenient (missing = nil)",
         ["Proc strict, lambda lenient", "Both strict", "Both lenient"],
         "Lambda behaves like a method for arity.", "Arity strictness."),
        ("return inside lambda versus proc?",
         "Lambda return exits lambda only; proc return exits enclosing method",
         ["Both exit method", "Both exit block only",
          "Proc return is error"],
         "Classic proc/lambda difference.", "Return semantics."),
        ("any? / all? / none? do what?",
         "Test whether any/all/no elements satisfy block (short-circuit)",
         ["Return matching elements", "Count elements",
          "Sort elements"],
         "Predicate quantifiers over collection.", "Quantifiers."),
        ("find (detect) returns?",
         "First element matching block, or nil",
         ["All matching", "Index of match", "Boolean"],
         "find returns element; find_index returns position.",
         "First match."),
        ("each_with_index yields?",
         "Element and its index",
         ["Index only", "Key and value for arrays",
          "Element twice"],
         "Useful when position matters.", "Element plus index."),
        ("group_by returns?",
         "Hash mapping block result to arrays of elements",
         ["Sorted array", "Hash of counts", "Boolean"],
         "Grouping into buckets by key.", "Buckets hash."),
    ]
    bank.facts(lesson, "block-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, arr in enumerate(filters):
        evens = [x for x in arr if x % 2 == 0]
        choice.append((
            f"Which expression returns evens {insp(evens)} from {arr}?",
            f"{arr}.select {{ |n| n.even? }}",
            [f"{arr}.map {{ |n| n.even? }}",
             f"{arr}.reject {{ |n| n.even? }}",
             f"{arr}.each {{ |n| n.even? }}"],
            "select keeps matching; map would return booleans.",
            "Select matching.", diff(pos, i)))
    bank.facts(lesson, "enumerable-choice", choice)
    scenarios = [
        ("Transforming prices with tax. Best Enumerable?",
         "prices.map { |p| p * 1.2 }",
         ["prices.each { |p| p * 1.2 } discarding results",
          "prices.select { |p| p * 1.2 }", "prices.sort"],
         "map collects transformed values.", "Transform.", 1),
        ("Keeping active users. Best?",
         "users.select(&:active?)",
         ["users.map(&:active?)", "users.reject(&:active?)",
          "users.each(&:active?)"],
         "select filters by predicate.", "Filter.", 1),
        ("Total of order amounts. Best?",
         "amounts.sum or reduce(:+)",
         ["amounts.map(:+)", "amounts.count", "amounts.join"],
         "sum aggregates numbers.", "Aggregate.", 1),
        ("Checking if any order is overdue. Best?",
         "orders.any?(&:overdue?)",
         ["orders.select(&:overdue?).length > 0 as only way",
          "orders.all?(&:overdue?)", "orders.map(&:overdue?)"],
         "any? short-circuits.", "Any match.", 2),
        ("First user matching email. Best?",
         "users.find { |u| u.email == email }",
         ["users.select { ... }.first is only way",
          "users.map { ... }", "users.sort"],
         "find returns first match or nil.", "Find first.", 1),
        ("Chaining filter then transform. Idiomatic?",
         "users.select(&:active?).map(&:name)",
         ["Nested loops with temp arrays only", "users.each.map",
          "users.map.select without blocks"],
         "Enumerable chains compose clearly.", "Chain operations.", 2),
        ("Callback stored for later with strict arguments. Choose?",
         "Lambda (->) for method-like arity/return",
         ["Proc for strictness", "String code eval", "Symbol"],
         "Lambda semantics suit stored callbacks.", "Lambda choice.", 3),
        ("Counting matching elements. Best?",
         "items.count { |i| i.valid? }",
         ["items.select { ... } discarding", "items.map.count always",
          "items.length"],
         "count with block tallies matches.", "Count matches.", 2),
        ("Partitioning into pass/fail groups. Best?",
         "partition { |s| s >= 50 } returns [pass, fail]",
         ["Two selects is only way", "group_by boolean also works but partition clearer",
          "sort and split manually"],
         "partition splits by predicate.", "Partition.", 2),
    ]
    bank.scenarios(lesson, "enumerable-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("map returns a new array.", True, "Transformed copy.", "Map return."),
        ("select returns booleans.", False,
         "select returns matching elements; map with predicate returns booleans.",
         "Select elements."),
        ("Lambda checks arity strictly.", True,
         "Wrong arg count raises ArgumentError.", "Strict arity."),
        ("Proc return exits enclosing method.", True,
         "Unlike lambda.", "Return semantics."),
        ("&:upcase is symbol-to-proc shorthand.", True,
         "Calls upcase on each element.", "Symbol proc."),
        ("any? stops at first truthy block result.", True,
         "Short-circuit evaluation.", "Short-circuit."),
        ("reduce without initial on empty array returns nil.", True,
         "Provide initial for empty case.", "Empty reduce."),
        ("Blocks capture local variables from enclosing scope (closures).", True,
         "Blocks are closures.", "Closure capture."),
        ("do...end binds tighter than { } blocks.", False,
         "Braces bind tighter.", "Binding precedence."),
    ]
    bank.truths(lesson, "block-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("result = [1, 2, 3].each { |n| n * 2 }\np result # expected [2, 4, 6]",
         "Use map to collect transformed values; each returns original",
         ["Use select", "Freeze result", "Add puts"],
         "each discards block results.",
         "Each versus map."),
        ("evens = [1, 2, 3, 4].map { |n| n.even? }\np evens # expected [2, 4]",
         "Use select { |n| n.even? } to keep elements; map returns booleans",
         ["Use reject", "Freeze evens", "Add break"],
         "Map transforms to booleans.",
         "Select versus map."),
        ("fn = ->(x, y) { x + y }\nputs fn.call(1) # error",
         "Lambda arity is strict; pass two arguments or use proc for leniency",
         ["Add parentheses", "Freeze fn", "Use puts"],
         "Lambda raises ArgumentError on wrong count.",
         "Lambda arity."),
        ("def check\n  p = Proc.new { return 'from proc' }\n  p.call\n  'after'\nend\nputs check # expected 'after'",
         "Proc return exits enclosing method, prints 'from proc'; use lambda for local return",
         ["Rename check", "Freeze p", "Add break"],
         "Proc return semantics.",
         "Proc return."),
        ("total = [].reduce { |s, n| s + n }\nputs total + 1 # crash",
         "Provide initial value reduce(0) so empty gives 0, not nil",
         ["Use map", "Freeze total", "Add puts"],
         "Empty reduce without initial is nil.",
         "Reduce initial."),
        ("names.map(&:upcase) # names contains nil, crashes",
         "Compact nils first or use safe navigation in block: map { |n| n&.upcase }",
         ["Freeze names", "Use select", "Add break"],
         "Nil has no upcase method.",
         "Nil element."),
        ("users.select { |u| u.active? }.map { |u| u.name } # fine but slow on huge lazy data",
         "Consider lazy enumerator for huge/infinite collections: users.lazy.select...force",
         ["Remove select", "Freeze users", "Use each"],
         "Eager chains materialise intermediates.",
         "Lazy evaluation."),
        ("[1, 2, 3].map do |n|\n  n * 2\nend.sum # precedence confusion with puts",
         "Use braces for chained single-line or assign intermediate; do/end binds to last call",
         ["Remove sum", "Freeze array", "Add break"],
         "Block binding precedence trap.",
         "Block binding."),
        ("counter = 0\n[1, 2, 3].each { |n| counter += n }\nputs counter # teammate claims 0",
         "No bug: blocks capture locals, counter becomes 6",
         ["Blocks cannot modify locals", "Counter resets", "Syntax error"],
         "Closure capture by reference.",
         "Closure capture."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "block-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L10 classes, inheritance, modules
def l10(bank, lesson, pos):
    people = [(NAMES[i], 1 + i) for i in range(9)]
    for i, (name, level) in enumerate(people):
        bank.output(lesson, "class-initialize-attr",
                    "class User\n  attr_reader :name, :level\n"
                    "  def initialize(name, level = 1)\n"
                    "    @name = name\n    @level = level\n  end\nend\n"
                    f'user = User.new("{name}", {level})\n'
                    'puts "#{user.name}:#{user.level}"',
                    f"{name}:{level}",
                    sd(f"{name}:{level}", f"{level}:{name}", name,
                       f"{name}:1"),
                    "initialize sets instance variables; attr_reader defines getters.",
                    "Constructor plus readers.", diff(pos, i))
    counters = [1, 5, 10, 0, 3, 7, 12, 2, 9]
    for i, start in enumerate(counters):
        bank.output(lesson, "class-encapsulation",
                    "class Counter\n  attr_reader :value\n"
                    f"  def initialize\n    @value = {start}\n  end\n"
                    "  def increment\n    @value += 1\n  end\nend\n"
                    "c = Counter.new\nc.increment\nc.increment\nputs c.value",
                    start + 2, nd(start + 2),
                    "State changes through methods; reader exposes value.",
                    "Track state.", diff(pos, i))
    animals = [("Dog", "Woof"), ("Cat", "Meow"), ("Cow", "Moo"),
               ("Duck", "Quack"), ("Lion", "Roar"), ("Frog", "Ribbit"),
               ("Bee", "Buzz"), ("Owl", "Hoot"), ("Pig", "Oink")]
    for i, (animal, sound) in enumerate(animals):
        bank.output(lesson, "class-inheritance-override",
                    "class Animal\n  def speak\n    '...'\n  end\nend\n"
                    f"class {animal} < Animal\n  def speak\n    '{sound}'\n  end\nend\n"
                    f"puts {animal}.new.speak", sound,
                    sd(sound, "...", animal, "Error"),
                    f"{animal} overrides speak; subclass method wins.",
                    "Override wins.", diff(pos, i))
    loggers = [NAMES[i] for i in range(9)]
    for i, name in enumerate(loggers):
        bank.output(lesson, "module-include",
                    "module Greeter\n  def greet(name)\n"
                    '    "Hello, #{name}"\n  end\nend\n'
                    "class Service\n  include Greeter\nend\n"
                    f'puts Service.new.greet("{name}")',
                    f"Hello, {name}",
                    sd(f"Hello, {name}", f"Hello {name}", name, "Error"),
                    "include mixes module instance methods into the class.",
                    "Include instance methods.", diff(pos, i))
    extends = [CITIES[i] for i in range(9)]
    for i, city in enumerate(extends):
        bank.output(lesson, "module-extend",
                    "module Locatable\n  def location\n"
                    f'    "{city}"\n  end\nend\n'
                    "class Office\n  extend Locatable\nend\n"
                    "puts Office.location", city,
                    sd(city, "Error", "Office", "nil"),
                    "extend adds module methods as class (singleton) methods.",
                    "Extend class methods.", diff(pos, i))
    supers = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(supers):
        bank.output(lesson, "class-super",
                    "class Person\n  attr_reader :name\n"
                    "  def initialize(name)\n    @name = name\n  end\nend\n"
                    "class Employee < Person\n  attr_reader :role\n"
                    "  def initialize(name, role)\n    super(name)\n"
                    "    @role = role\n  end\nend\n"
                    f'e = Employee.new("{name}", :{role})\n'
                    'puts "#{e.name}/#{e.role}"',
                    f"{name}/{role}",
                    sd(f"{name}/{role}", f"{role}/{name}", name, "Error"),
                    "super calls parent initialize with given arguments.",
                    "Parent constructor.", diff(pos, i))
    mc_rows = [
        ("attr_accessor defines what?",
         "Getter and setter methods for instance variable",
         ["Only getter", "Only setter", "Class variable"],
         "reader=getter, writer=setter, accessor=both.", "Accessor pair."),
        ("include versus extend?",
         "include: instance methods; extend: class/singleton methods",
         ["Identical", "extend instance, include class",
          "include only for constants"],
         "Mixins differ by receiver level.", "Instance versus class."),
        ("Ruby inheritance model?",
         "Single class inheritance plus multiple module mixins",
         ["Multiple class inheritance", "No inheritance",
          "Interfaces only"],
         "One superclass, many modules.", "Single plus mixins."),
        ("What is self inside an instance method?",
         "The receiver object (the instance)",
         ["The class", "nil", "The caller"],
         "self is current receiver; in class body it is the class.",
         "Receiver."),
        ("Private methods in Ruby can be called...",
         "Without a receiver, or with explicit self receiver (since Ruby 2.7); other explicit receivers error",
         ["With any explicit receiver", "Only via send", "Never"],
         "Since Ruby 2.7 self.secret is allowed for private methods; "
         "obj.secret with another receiver still raises NoMethodError.",
         "Self receiver allowed since 2.7."),
        ("Class methods defined with def self.name are...",
         "Singleton methods on the class object",
         ["Instance methods", "Private always", "Module functions"],
         "Classes are objects; self. defines class-level method.",
         "Singleton method."),
        ("Module used as namespace example?",
         "module Admin; class User; end; end => Admin::User",
         ["Admin.User", "Admin->User", "Admin/User"],
         ":: accesses nested constants.", "Namespace access."),
        ("What does ancestors show?",
         "Method lookup chain: class, included modules, superclasses",
         ["Family tree of objects", "All subclasses",
          "Instance variables"],
         "Lookup follows ancestors order.", "Lookup chain."),
        ("initialize visibility?",
         "Private by default; called via new",
         ["Public", "Protected", "Static"],
         "new allocates then calls initialize.", "Private initialize."),
    ]
    bank.facts(lesson, "oop-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which class correctly stores a readable name for {name} via initialize?",
            "class User\n  attr_reader :name\n  def initialize(name)\n    @name = name\n  end\nend",
            ["class User\n  def initialize(name)\n    name = name\n  end\nend",
             "class User\n  attr_reader :name\n  def new(name)\n    @name = name\n  end\nend",
             "class User < User\n  @name = name\nend"],
            "Instance variable plus reader; initialize is constructor hook.",
            "Initialize plus attr_reader.", diff(pos, i)))
    bank.facts(lesson, "oop-choice", choice)
    scenarios = [
        ("Shared logging behaviour across unrelated classes. Tool?",
         "Module mixin via include (or injected logger composition)",
         ["Multiple inheritance", "Copy-paste methods",
          "Global functions"],
         "Modules share horizontal behaviour.", "Mixin.", 2),
        ("Class-level factory method User.from_email. Definition?",
         "def self.from_email(email) ... end",
         ["def from_email as instance method", "attr_accessor",
          "Module function only"],
         "self. defines class method.", "Class method.", 1),
        ("Subclass must run parent setup. Approach?",
         "Override initialize and call super with arguments",
         ["Skip parent setup", "Call initialize recursively",
          "Make parent vars global"],
         "super chains constructors.", "Constructor chain.", 2),
        ("Balance must not be set arbitrarily. Design?",
         "attr_reader only; deposit/withdraw methods validate",
         ["attr_accessor public setter", "Global balance",
          "Class variable"],
         "Encapsulation protects invariants.", "Guard invariant.", 2),
        ("Namespacing admin classes to avoid collisions. Approach?",
         "Wrap in module Admin; reference Admin::User",
         ["Prefix every class name manually only", "Global constants",
          "Rename files"],
         "Modules namespace constants.", "Namespace module.", 1),
        ("Checking object type in hierarchy. Idiomatic?",
         "obj.is_a?(Animal) includes subclasses/modules; instance_of? is exact class",
         ["obj.class == Animal always preferred", "obj === Animal reversed confusion",
          "typeof obj"],
         "is_a? respects hierarchy.", "Type check.", 2),
        ("Composition versus inheritance for has-a relationship?",
         "Compose: Car has Engine object injected, rather than Car < Engine",
         ["Inherit from Engine", "Module include Engine always",
          "Global engine"],
         "Has-a suggests composition.", "Composition.", 2),
        ("Method should be internal helper only. Visibility?",
         "private",
         ["public", "protected for all helpers", "Class method"],
         "Private hides implementation.", "Hide helper.", 1),
        ("Two modules define same method; lookup order?",
         "Last included module is searched first (ancestors order)",
         ["First included wins", "Alphabetical", "Error always"],
         "Ancestors chain decides.", "Lookup order.", 3),
    ]
    bank.scenarios(lesson, "oop-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Ruby supports multiple class inheritance.", False,
         "Single inheritance plus mixins.", "Inheritance model."),
        ("include adds instance methods.", True,
         "Mixin instance behaviour.", "Include."),
        ("extend adds class methods.", True,
         "Singleton methods on class.", "Extend."),
        ("attr_reader defines a setter.", False,
         "Reader is getter; writer is setter.", "Accessor kinds."),
        ("self in class body refers to the class.", True,
         "Receiver is class object.", "Self context."),
        ("Since Ruby 2.7, private methods can be called with explicit self receiver, but not other receivers.", True,
         "self.secret works since 2.7; obj.secret still errors (send bypasses).",
         "Private rule since 2.7."),
        ("Modules can be instantiated with new.", False,
         "Modules are mixins/namespaces, not instantiable.", "No module instances."),
        ("super without parentheses passes all original arguments.", True,
         "Bare super forwards args; super() passes none.", "Super args."),
        ("Classes are objects in Ruby.", True,
         "Class is instance of Class.", "Everything object."),
    ]
    bank.truths(lesson, "oop-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("class User\n  def initialize(name)\n    name = name\n  end\n  attr_reader :name\nend\nputs User.new('Mina').name",
         "Assign instance variable: @name = name",
         ["Rename parameter", "Add puts", "Freeze user"],
         "Local assignment does not set @name; reader returns nil.",
         "Instance variable."),
        ("module Greeter\n  def greet; 'hi'; end\nend\nclass S\n  extend Greeter\nend\nputs S.new.greet",
         "Use include for instance method, or call S.greet with extend",
         ["Rename greet", "Freeze S", "Add attr_reader"],
         "extend makes class method, not instance.",
         "Include versus extend."),
        ("class Child < Parent\n  def initialize(x)\n    @x = x\n  end\nend # parent state missing",
         "Call super(...) to run parent initialize",
         ["Remove inheritance", "Make Parent module",
          "Add attr_accessor"],
         "Overridden initialize replaces parent's.",
         "Super chain."),
        ("class Counter\n  attr_accessor :value\nend\nc.value = -100 # invariant broken",
         "Use attr_reader and validated increment/decrement methods",
         ["Freeze counter", "Rename value", "Add puts"],
         "Public setter breaks encapsulation.",
         "Encapsulation."),
        ("def self.helper; end inside instance context confusion: calling helper on instance fails",
         "Class methods are called on class: ClassName.helper, or define instance method",
         ["Add attr_reader", "Freeze class", "Use send always"],
         "Singleton method receiver mismatch.",
         "Class versus instance."),
        ("class Dog < Animal, Pet\nend",
         "Single inheritance only; include Pet module for shared behaviour",
         ["Add parentheses", "Rename Pet", "Use extend for inheritance"],
         "Multiple class inheritance not supported.",
         "Single inheritance."),
        ("private def secret; end\nobj.secret # other explicit receiver",
         "Call without receiver (or self.secret, allowed since Ruby 2.7) inside class, or make public if external API intended",
         ["Add parentheses", "Freeze obj", "Rename secret"],
         "Private methods reject other explicit receivers; explicit "
         "self receiver has been allowed since Ruby 2.7.",
         "Private call."),
        ("class Employee < Person\n  def initialize(name, role)\n    super\n    @role = role\n  end\nend # super passes both args to Person expecting one",
         "Use super(name) with explicit arguments; bare super forwards all",
         ["Remove super", "Use super() always", "Rename role"],
         "Bare super argument forwarding trap.",
         "Super arguments."),
        ("module M; def hi; 'm'; end; end\nclass C; include M; def hi; 'c'; end; end\nputs C.new.hi # expected m",
         "No bug: class method overrides included module, prints c",
         ["Module should win", "Fatal error", "Both run"],
         "Lookup: class before included modules.",
         "Lookup order."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "oop-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L11 exceptions
def l11(bank, lesson, pos):
    msgs = ["Card declined", "Out of stock", "Login failed", "File too large",
            "Limit reached", "Bad format", "Sync failed", "SMTP down",
            "Cache miss"]
    classes = ["PaymentError", "StockError", "AuthError", "UploadError",
               "QuotaError", "ParseFailure", "SyncError", "MailError",
               "CacheError"]
    for i, (cls, msg) in enumerate(zip(classes, msgs)):
        bank.output(lesson, "exception-custom-rescue",
                    f"class {cls} < StandardError; end\n"
                    "begin\n"
                    f"  raise {cls}, '{msg}'\n"
                    f"rescue {cls} => e\n"
                    "  puts e.message\n"
                    "end", msg,
                    sd(msg, cls, "Error", "Nothing is printed"),
                    "Custom error raised and rescued; e.message is the message.",
                    "Rescue and message.", diff(pos, i))
    flows = [("begin", "cleanup"), ("rescue", "cleanup"), ("begin", "done"),
             ("rescue", "done"), ("begin", "closed"), ("rescue", "released"),
             ("begin", "finished"), ("rescue", "logged"), ("begin", "saved")]
    for i, (branch, fin) in enumerate(flows):
        raise_it = branch == "rescue"
        body = "  raise 'boom'\n" if raise_it else "  puts 'begin'\n"
        out = ("rescue" if raise_it else "begin") + "\n" + fin
        bank.output(lesson, "exception-ensure",
                    "begin\n" + body +
                    "rescue => e\n  puts 'rescue'\n"
                    f"ensure\n  puts '{fin}'\nend", out,
                    sd(out, fin + "\n" + branch, "begin\nrescue\n" + fin, fin),
                    "ensure always runs after begin/rescue, for cleanup.",
                    "Ensure runs last.", diff(pos, i))
    order_cases = [("ArgumentError", "specific"), ("RuntimeError", "runtime"),
                   ("StandardError", "standard"), ("TypeError", "standard"),
                   ("KeyError", "standard"), ("IndexError", "standard"),
                   ("ZeroDivisionError", "standard"), ("NameError", "standard"),
                   ("IOError", "standard")]
    # ArgumentError/TypeError etc are StandardError subclasses; RuntimeError too
    for i, (cls, out) in enumerate(order_cases):
        bank.output(lesson, "rescue-ordering",
                    "begin\n"
                    f"  raise {cls}, 'x'\n"
                    "rescue ArgumentError\n  puts 'specific'\n"
                    "rescue RuntimeError\n  puts 'runtime'\n"
                    "rescue StandardError\n  puts 'standard'\nend", out,
                    sd(out, *[x for x in ["specific", "runtime", "standard"] if x != out]),
                    "Rescue clauses test in order; specific classes before StandardError.",
                    "Specific before general.", diff(pos, i))
    else_cases = [(True, "ok\nelse"), (False, "rescued"), (True, "ok\nelse"),
                  (False, "rescued"), (True, "ok\nelse"), (False, "rescued"),
                  (True, "ok\nelse"), (False, "rescued"), (True, "ok\nelse")]
    contexts = ["payment", "upload", "login", "sync", "export", "import",
                "backup", "notify", "report"]
    for i, (ok, out) in enumerate(else_cases):
        body = "  puts 'ok'\n" if ok else "  raise 'fail'\n"
        bank.output(lesson, "exception-else-clause",
                    f"# {contexts[i]} flow\nbegin\n" + body +
                    "rescue => e\n  puts 'rescued'\n"
                    "else\n  puts 'else'\nend", out,
                    sd(out, "ok", "rescued\nelse", "else"),
                    "else in begin/rescue runs only when no exception occurred.",
                    "Else means success.", diff(pos, i))
    retry_counts = [2, 3, 1, 4, 2, 5, 3, 2, 4]
    # simulate: attempts counter, raise until attempts reaches limit
    for i, limit in enumerate(retry_counts):
        bank.output(lesson, "exception-retry",
                    f"# retrying {contexts[i]} operation\n"
                    "attempts = 0\nbegin\n  attempts += 1\n"
                    f"  raise 'try again' if attempts < {limit}\n"
                    "  puts \"succeeded on #{attempts}\"\n"
                    "rescue\n  retry\nend",
                    f"succeeded on {limit}",
                    sd(f"succeeded on {limit}", "succeeded on 1",
                       f"succeeded on {limit+1}", "try again"),
                    "retry re-executes begin block; counter persists so it eventually succeeds.",
                    "Retry with counter.", diff(pos, i))
    cause_cases = [NAMES[i] for i in range(9)]
    for i, name in enumerate(cause_cases):
        bank.output(lesson, "exception-cause-chain",
                    "begin\n  begin\n    raise 'db down'\n"
                    "  rescue => e\n"
                    f"    raise \"Failed for {name}\"\n  end\n"
                    "rescue => e\n"
                    "  puts \"#{e.message} / #{e.cause.message}\"\nend",
                    f"Failed for {name} / db down",
                    sd(f"Failed for {name} / db down", "db down",
                       f"Failed for {name}", "Error"),
                    "Raising inside rescue automatically sets cause to original exception.",
                    "Cause chain.", diff(pos, i))
    mc_rows = [
        ("Bare rescue (rescue => e) catches which exceptions?",
         "StandardError and subclasses only",
         ["All Exception including SystemExit", "Only RuntimeError",
          "Syntax errors"],
         "Bare rescue does not catch fatal/system exceptions.",
         "StandardError scope."),
        ("Custom error classes should inherit from...?",
         "StandardError (so bare rescue catches them)",
         ["Exception directly", "Object", "RuntimeError always required"],
         "Inheriting Exception escapes bare rescue.", "StandardError base."),
        ("ensure block guarantee?",
         "Runs whether exception occurred or not (cleanup)",
         ["Runs only on success", "Runs only on error",
          "Retries block"],
         "Ensure is Ruby's finally.", "Always runs."),
        ("raise with no arguments inside rescue does what?",
         "Re-raises the current exception",
         ["Raises RuntimeError empty", "Clears exception",
          "Returns nil"],
         "Bare raise re-raises $!.", "Re-raise."),
        ("throw/catch in Ruby is...",
         "Non-local control flow for early exit, not exception handling",
         ["Same as raise/rescue", "For syntax errors",
          "Deprecated"],
         "throw/catch unwinds to matching catch label.", "Control flow."),
        ("What does e.class / e.message / e.backtrace provide?",
         "Exception type, message, and stack trace lines",
         ["Only message", "Class of rescue", "Nothing"],
         "Exception introspection methods.", "Introspection."),
        ("Rescuing Exception broadly is discouraged because...",
         "It catches SystemExit, NoMemoryError, signals etc. that should propagate",
         ["It is slower", "It cannot be written", "It hides syntax"],
         "Catch StandardError or specific classes.", "Too broad."),
        ("Method-level rescue syntax?",
         "def f; ...; rescue; ...; end without explicit begin",
         ["def f rescue end invalid", "Only begin blocks",
          "rescue before def"],
         "Method bodies act as begin blocks.", "Implicit begin."),
        ("retry keyword does what?",
         "Re-executes the begin block (use with counter to avoid infinite loop)",
         ["Retries rescue block", "Raises again", "Exits method"],
         "Retry restarts begin.", "Restart begin."),
    ]
    bank.facts(lesson, "exception-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (cls, msg) in enumerate(zip(classes, msgs)):
        choice.append((
            f"Which code raises {cls} with message '{msg}'?",
            f"raise {cls}, '{msg}'",
            [f"throw {cls}, '{msg}' as exception", f"puts {cls}, '{msg}'",
             f"return raise '{msg}'"],
            "raise Class, message creates and raises exception.",
            "Raise syntax.", diff(pos, i)))
    bank.facts(lesson, "exception-choice", choice)
    scenarios = [
        ("File must close even when parsing raises. Structure?",
         "File.open with block (auto-close) or begin/ensure close",
         ["Close after parse without ensure", "Rescue and swallow",
          "Global file handle"],
         "Block form guarantees closing.", "Guaranteed close.", 2),
        ("Catching all exceptions and continuing silently. Problem?",
         "Hides bugs, inconsistent state; rescue specifically, log/re-raise",
         ["Best practice", "Faster", "Required"],
         "Blanket swallow masks failures.", "Specific rescue.", 3),
        ("Domain rule violated: insufficient funds. Signal?",
         "Raise InsufficientFundsError < StandardError",
         ["Return -1", "puts error continue", "Set balance negative"],
         "Domain exception communicates failure.", "Domain error.", 2),
        ("Transient network failure retry. Pattern?",
         "Rescue specific error, retry with limit and backoff sleep",
         ["Retry forever", "Rescue Exception loop", "puts and exit"],
         "Bounded retry for transient faults.", "Bounded retry.", 3),
        ("API boundary mapping errors to HTTP codes. Design?",
         "Rescue domain errors at boundary, map to status; log unexpected as 500",
         ["Show backtrace to users", "Rescue and return 200",
          "Ignore errors"],
         "Boundary translation.", "Error mapping.", 3),
        ("Validation failure in controller. Best flow?",
         "Collect errors, return 422 with messages",
         ["Raise uncaught to user", "Show backtrace", "Accept input"],
         "Expected failures are responses.", "422 response.", 2),
        ("Rescue block only re-raises without logging. Verdict?",
         "Remove pointless rescue or add context/logging",
         ["Required", "Improves speed", "Converts type"],
         "Add value or remove.", "Redundant rescue.", 2),
        ("Library invalid argument. Exception type?",
         "ArgumentError with clear message",
         ["RuntimeError always", "puts warning", "SystemExit"],
         "ArgumentError signals contract violation.", "Argument error.", 2),
        ("Cleanup in ensure raises masking original. Avoid?",
         "Log cleanup failures in ensure instead of raising",
         ["Raise earlier", "Remove begin", "puts in ensure"],
         "Ensure exceptions replace original.", "Masking.", 3),
    ]
    bank.scenarios(lesson, "exception-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Bare rescue catches StandardError subclasses.", True,
         "Default rescue scope.", "StandardError."),
        ("Bare rescue catches SystemExit.", False,
         "SystemExit is not StandardError.", "System exceptions."),
        ("ensure runs even when method returns from begin.", True,
         "Cleanup guarantee.", "Ensure."),
        ("Custom errors should inherit StandardError.", True,
         "So bare rescue catches them.", "Base class."),
        ("throw/catch is for exceptions.", False,
         "Control flow mechanism.", "Throw catch."),
        ("retry re-executes begin block.", True,
         "With counter guard.", "Retry."),
        ("Raising in rescue sets cause automatically.", True,
         "Exception chaining.", "Cause."),
        ("Rescue order matters: specific before general.", True,
         "First match wins.", "Ordering."),
        ("else in begin/rescue runs on exception.", False,
         "Else runs on success only.", "Else clause."),
    ]
    bank.truths(lesson, "exception-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("begin\n  risky\nrescue\nend # silent swallow",
         "Log and handle or re-raise; never swallow silently",
         ["Add puts for users", "Rescue Exception too", "Remove begin"],
         "Empty rescue hides failures.", "Silent swallow."),
        ("begin\n  raise ArgumentError\nrescue StandardError\n  puts 'std'\nrescue ArgumentError\n  puts 'arg'\nend",
         "Order specific ArgumentError before StandardError",
         ["Remove StandardError", "Swap puts", "Add ensure"],
         "First matching rescue wins; specific unreachable.",
         "Rescue ordering."),
        ("class MyError < Exception; end\nbegin\n  raise MyError\nrescue\n  puts 'caught'\nend # not caught",
         "Inherit from StandardError so bare rescue catches it",
         ["Rescue Exception everywhere", "Rename error", "Add puts"],
         "Exception base escapes bare rescue.",
         "Base class."),
        ("begin\n  file = File.open('x')\n  parse(file)\n  file.close\nrescue\n  puts 'err'\nend",
         "Use File.open block form or ensure close",
         ["Close before parse", "Remove rescue", "Global file"],
         "Exception skips close.",
         "Cleanup ensure."),
        ("rescue => e\n  puts e.backtrace # shown to users",
         "Log backtrace server-side; show generic message",
         ["Show more detail", "Disable logging", "puts ENV"],
         "Information disclosure.",
         "Backtrace leak."),
        ("def withdraw(amount)\n  return -1 if amount > balance\nend # callers forget check",
         "Raise InsufficientFundsError so failure cannot be ignored",
         ["Return -2", "puts warning", "Set balance 0"],
         "Magic return codes ignored.",
         "Unignorable failure."),
        ("begin\n  fetch_data\nrescue\n  retry\nend # infinite on persistent failure",
         "Add attempt counter with limit and backoff",
         ["Retry faster", "Rescue Exception", "Remove begin"],
         "Unbounded retry loops forever.",
         "Bounded retry."),
        ("raise 'Something failed' in library code",
         "Raise specific error class: raise PaymentError, '...' for granular rescue",
         ["puts instead", "throw string", "Return string"],
         "String raise creates RuntimeError, hard to rescue specifically.",
         "Specific errors."),
        ("ensure\n  raise 'cleanup failed'\nend # masks original",
         "Log cleanup failure instead of raising in ensure",
         ["Raise earlier", "Remove begin", "puts only in rescue"],
         "Ensure exception replaces original.",
         "Masking."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "exception-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L12 metaprogramming
def l12(bank, lesson, pos):
    greetings = [("hello", NAMES[i]) for i in range(9)]
    words = ["hello", "hi", "welcome", "hey", "greetings", "salutations",
             "howdy", "aloha", "bonjour"]
    for i, word in enumerate(words):
        name = NAMES[i]
        bank.output(lesson, "define-method-dynamic",
                    "class Greeter\n"
                    f"  define_method(:{word}) do |name|\n"
                    f'    "{word.capitalize()}, #{{name}}!"\n  end\nend\n'
                    f'puts Greeter.new.{word}("{name}")',
                    f"{word.capitalize()}, {name}!",
                    sd(f"{word.capitalize()}, {name}!", f"{word}, {name}!",
                       name, "Error"),
                    "define_method creates instance method dynamically from symbol.",
                    "Dynamic definition.", diff(pos, i))
    sends = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(sends):
        bank.output(lesson, "send-dispatch",
                    "class User\n  def initialize(name)\n    @name = name\n  end\n"
                    "  def label(role)\n    \"#{@name}/#{role}\"\n  end\nend\n"
                    f'user = User.new("{name}")\n'
                    f'puts user.public_send(:label, :{role})',
                    f"{name}/{role}",
                    sd(f"{name}/{role}", f"{role}/{name}", name, "Error"),
                    "public_send invokes public method by name dynamically.",
                    "Dynamic dispatch.", diff(pos, i))
    missing = [("color", "red"), ("size", "large"), ("status", "active"),
               ("role", "admin"), ("city", "Cairo"), ("lang", "ruby"),
               ("theme", "dark"), ("level", "pro"), ("mode", "auto")]
    for i, (attr, val) in enumerate(missing):
        bank.output(lesson, "method-missing-attrs",
                    "class Config\n  def initialize\n"
                    f"    @data = {{ {attr}: '{val}' }}\n  end\n"
                    "  def method_missing(name, *args)\n"
                    "    return @data[name] if @data.key?(name)\n"
                    "    super\n  end\n"
                    "  def respond_to_missing?(name, include_private = false)\n"
                    "    @data.key?(name) || super\n  end\nend\n"
                    f"puts Config.new.{attr}", val,
                    sd(val, attr, "nil", "Error"),
                    "method_missing intercepts undefined calls; respond_to_missing? keeps respond_to? honest.",
                    "Intercept missing.", diff(pos, i))
    ivars = [(NAMES[i], 20 + i) for i in range(9)]
    for i, (name, age) in enumerate(ivars):
        bank.output(lesson, "instance-variable-get",
                    "class Person\n  def initialize(name, age)\n"
                    "    @name = name\n    @age = age\n  end\nend\n"
                    f'p = Person.new("{name}", {age})\n'
                    'puts "#{p.instance_variable_get(:@name)}:#{p.instance_variable_get(:@age)}"',
                    f"{name}:{age}",
                    sd(f"{name}:{age}", f"{age}:{name}", name, "Error"),
                    "instance_variable_get reads ivar dynamically (bypasses encapsulation; use sparingly).",
                    "Dynamic ivar access.", diff(pos, i))
    responds = [("upcase", '"hi"'), ("length", '"hello"'), ("push", "[1]"),
                ("keys", "{a: 1}"), ("even?", "4"), ("capitalize", '"ruby"'),
                ("sort", "[2, 1]"), ("strip", '" x "'), ("round", "3.7")]
    for i, (meth, recv) in enumerate(responds):
        bank.output(lesson, "respond-to-check",
                    f"puts {recv}.respond_to?(:{meth})", "true",
                    sd("true", "false", "nil", "Error"),
                    f"{recv} responds to {meth}; respond_to? checks method presence.",
                    "Method presence.", diff(pos, i))
    singleton = [NAMES[i] for i in range(9)]
    for i, name in enumerate(singleton):
        bank.output(lesson, "singleton-method",
                    f'user = Object.new\ndef user.greet\n  "Hi {name}"\nend\n'
                    "puts user.greet", f"Hi {name}",
                    sd(f"Hi {name}", name, "Error", "Hi Object"),
                    "Singleton method defined on one specific object only.",
                    "Per-object method.", diff(pos, i))
    mc_rows = [
        ("define_method creates...",
         "Instance method dynamically, body is a block (closure)",
         ["Class method always", "Variable", "Constant"],
         "Used to generate repetitive methods.", "Dynamic methods."),
        ("send versus public_send?",
         "send can call private methods; public_send respects visibility",
         ["Identical", "public_send calls private", "send is for symbols only"],
         "Prefer public_send for safety with dynamic names.", "Visibility."),
        ("method_missing must be paired with...?",
         "respond_to_missing? so respond_to? and method() work correctly",
         ["define_method", "freeze", "attr_accessor"],
         "Honest introspection.", "Respond to missing."),
        ("Open classes in Ruby mean...",
         "Existing classes can be reopened to add/modify methods (monkey patching)",
         ["Classes cannot change", "Only new classes", "Modules only"],
         "Powerful but risky globally.", "Monkey patching."),
        ("instance_eval changes...",
         "self inside block to receiver, accessing its private state",
         ["Class definition", "Global variables", "Frozen status"],
         "Used in DSLs.", "Self switch."),
        ("class_eval / module_eval used for...",
         "Defining methods in class context dynamically",
         ["Evaluating strings only", "Freezing class", "Creating instances"],
         "define_method inside class_eval.", "Class context."),
        ("const_get does what?",
         "Retrieves constant by name dynamically (e.g. 'User' -> User class)",
         ["Defines constant", "Deletes constant", "Lists variables"],
         "Dynamic constant lookup; validate input.", "Constant lookup."),
        ("Eigenclass / singleton class is...",
         "Hidden class holding object's singleton methods",
         ["Superclass", "Module", "Frozen copy"],
         "Per-object behaviour lives there.", "Singleton class."),
        ("Metaprogramming risk?",
         "Harder debugging, hidden behaviour, security if input controls dispatch",
         ["Always slower", "No risk", "Syntax errors"],
         "Use judiciously with tests.", "Trade-offs."),
    ]
    bank.facts(lesson, "meta-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, word in enumerate(words):
        choice.append((
            f"Which code dynamically defines an instance method {word} on Greeter?",
            f"class Greeter\n  define_method(:{word}) {{ |name| \"{word.capitalize()}, #{{name}}!\" }}\nend",
            [f"class Greeter\n  def {word}(name) as string code eval\nend",
             f"Greeter.{word} = proc {{ }}",
             f"module {word.capitalize()}; end"],
            "define_method with symbol and block defines instance method.",
            "define_method syntax.", diff(pos, i)))
    bank.facts(lesson, "meta-choice", choice)
    scenarios = [
        ("Generating finder methods find_by_email, find_by_name etc. Approach?",
         "define_method in loop over attributes, or method_missing with respond_to_missing?",
         ["Copy-paste each finder", "eval user input", "Global methods"],
         "Dynamic definition removes repetition.", "Generated methods.", 3),
        ("Dynamic dispatch from user input string. Safety?",
         "Whitelist allowed method names; use public_send",
         ["send(user_input) directly", "eval input", "const_get without validation"],
         "Unvalidated dispatch is security hole.", "Whitelist dispatch.", 3),
        ("DSL for configuration blocks. Technique?",
         "instance_eval block so bare calls configure receiver",
         ["Global variables", "String eval", "Monkey patch Object"],
         "instance_eval powers DSLs.", "DSL evaluation.", 3),
        ("Adding helper to String globally via monkey patch. Caution?",
         "Affects all code/libraries; prefer refinement or own utility module",
         ["Always safe", "Required idiom", "Faster"],
         "Refinements scope patches lexically.", "Scoped patching.", 3),
        ("Checking object capability before calling. Idiomatic?",
         "respond_to?(:method) duck-typing check",
         ["class == check always", "rescue NoMethodError as flow",
          "defined? method"],
         "Duck typing via respond_to?.", "Duck typing.", 2),
        ("Serialising object attributes generically. Technique?",
         "instance_variables + instance_variable_get in framework code",
         ["puts object", "eval attributes", "Global hash"],
         "Reflection enables generic serialisation.", "Reflection.", 3),
        ("Method missing proxy delegating to wrapped object. Requirements?",
         "method_missing forwarding + respond_to_missing? delegation",
         ["define every method manually only", "freeze proxy",
          "send without check"],
         "Transparent delegation needs both.", "Proxy delegation.", 3),
        ("Refinements versus monkey patching?",
         "Refinements activate only where using is declared; monkey patches global",
         ["Identical", "Refinements global", "Monkey patches scoped"],
         "Refinements are safer.", "Scoped refinement.", 3),
        ("When is metaprogramming justified?",
         "Removing genuine repetition / building DSLs, with tests and clear docs",
         ["Showing cleverness", "Avoiding classes", "Everywhere"],
         "Clarity first.", "Judicious use.", 2),
    ]
    bank.scenarios(lesson, "meta-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("define_method body is a closure capturing locals.", True,
         "Block semantics.", "Closure."),
        ("public_send can call private methods.", False,
         "send can; public_send respects visibility.", "Visibility."),
        ("method_missing without respond_to_missing? breaks respond_to?.", True,
         "Introspection dishonesty.", "Respond pairing."),
        ("Ruby classes can be reopened.", True,
         "Open classes.", "Monkey patch."),
        ("instance_eval changes self.", True,
         "Receiver becomes self.", "Self switch."),
        ("Singleton methods belong to one object.", True,
         "Eigenclass storage.", "Singleton."),
        ("const_get with user input needs validation.", True,
         "Arbitrary constant access risk.", "Validation."),
        ("Refinements affect code globally.", False,
         "Lexically scoped via using.", "Refinement scope."),
        ("Blocks capture local variables.", True,
         "Closures.", "Capture."),
    ]
    bank.truths(lesson, "meta-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("class Config\n  def method_missing(name, *args)\n    @data[name]\n  end\nend\nputs Config.new.respond_to?(:theme) # false despite working call",
         "Define respond_to_missing? returning true for handled names",
         ["Freeze config", "Use send", "Rename method_missing"],
         "respond_to? does not consult method_missing alone.",
         "Introspection pairing."),
        ("obj.send(params[:action]) # user-controlled dispatch",
         "Whitelist allowed actions and use public_send",
         ["Use eval instead", "Freeze obj", "Add puts"],
         "Arbitrary method invocation vulnerability.",
         "Dispatch whitelist."),
        ("class String\n  def shout\n    upcase + '!'\n  end\nend # global monkey patch in app code",
         "Prefer refinement or utility module to avoid global pollution/conflicts",
         ["Patch Object too", "Freeze String", "Rename shout"],
         "Global patches affect libraries.",
         "Monkey patch risk."),
        ("define_method(:greet) { |name| \"Hi #{name}\" } at top-level expecting Greeter method",
         "define_method defines on current class context; place inside class body or use class_eval",
         ["Add puts", "Freeze", "Use send"],
         "Definition context matters.",
         "Definition scope."),
        ("klass = Object.const_get(params[:type]) # unvalidated",
         "Whitelist allowed class names before const_get",
         ["Use eval", "Freeze params", "Add puts"],
         "Arbitrary constant instantiation risk.",
         "Constant whitelist."),
        ("def method_missing(name, *args)\n  puts \"called #{name}\"\nend # swallows typos silently",
         "Call super for unhandled names so NoMethodError surfaces",
         ["Return nil always", "Freeze", "Add break"],
         "Swallowing missing methods hides bugs.",
         "Super fallback."),
        ("user.instance_variable_set(:@admin, true) # bypassing encapsulation in app code",
         "Use proper public API / constructor; reflection bypass breaks invariants",
         ["Freeze user", "Rename ivar", "Add puts"],
         "Encapsulation bypass.",
         "Invariant bypass."),
        ("eval(user_code) # executing input",
         "Never eval untrusted input; parse/whitelist operations instead",
         ["Freeze input", "Use send", "Add rescue"],
         "Remote code execution.",
         "Eval danger."),
        ("class Greeter\n  [:hello, :hi].each do |word|\n    define_method(word) { |name| \"#{word}, #{name}\" }\n  end\nend\nputs Greeter.new.hi('Omar') # teammate claims word is last value for both",
         "No bug: block captures word per iteration in Ruby, prints 'hi, Omar'",
         ["Both print hi", "Both print hello", "Error"],
         "Block variable capture per iteration.",
         "Closure capture."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "meta-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L13 file, JSON, regex
def l13(bank, lesson, pos):
    jsons = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(jsons):
        bank.output(lesson, "json-parse-access",
                    "require 'json'\n"
                    f"data = JSON.parse('{{\"name\":\"{name}\",\"role\":\"{role}\"}}')\n"
                    "puts data['name']", name,
                    sd(name, role, "nil", "Error"),
                    "JSON.parse returns hash with string keys by default.",
                    "String keys.", diff(pos, i))
    for i, (name, role) in enumerate(jsons):
        bank.output(lesson, "json-symbolize",
                    "require 'json'\n"
                    f"data = JSON.parse('{{\"name\":\"{name}\",\"role\":\"{role}\"}}', symbolize_names: true)\n"
                    "puts data[:role]", role,
                    sd(role, name, "nil", "Error"),
                    "symbolize_names converts keys to symbols.",
                    "Symbol keys option.", diff(pos, i))
    generates = [(ITEMS[i], 10 + i) for i in range(9)]
    for i, (item, price) in enumerate(generates):
        out = f'{{"item":"{item}","price":{price}}}'
        bank.output(lesson, "json-generate",
                    "require 'json'\n"
                    f"puts JSON.generate({{ item: '{item}', price: {price} }})",
                    out, sd(out, f"{{item: '{item}', price: {price}}}",
                            item, "Error"),
                    "JSON.generate serialises hash to JSON string with quoted keys.",
                    "Serialise to JSON.", diff(pos, i))
    regex_matches = [("hello123", r"\d+", "123"), ("abc-def", r"[a-z]+", "abc"),
                     ("price: 42 USD", r"\d+", "42"),
                     ("user@mail.com", r"@(\w+)", "mail"),
                     ("2025-01-15", r"(\d{4})", "2025"),
                     ("ruby3.3", r"[\d.]+", "3.3"),
                     ("ORDER-987", r"\d+", "987"),
                     ("hello world", r"\w+$", "world"),
                     ("a1b2c3", r"\d", "1")]
    for i, (text, pattern, out) in enumerate(regex_matches):
        if "(" in pattern:
            code = f"m = '{text}'.match(/{pattern}/)\nputs m[1]"
            expl = "Capture group 1 is available via match[1]."
        else:
            code = f"puts '{text}'[/{pattern}/]"
            expl = "String[/regex/] returns first match or nil."
        bank.output(lesson, "regex-match-capture", code, out,
                    sd(out, text, "nil", "Error"), expl,
                    "Regex match.", diff(pos, i))
    scans = [("a1 b2 c3", r"\d"), ("one two three", r"\w+"),
             ("10,20,30", r"\d+"), ("x@y z@w", r"@\w"),
             ("2025-01-15", r"\d+"), ("aaa bbb", r"a+"),
             ("cat dog cat", r"cat"), ("1.5 2.5", r"[\d.]+"),
             ("AB12CD34", r"[A-Z]+")]
    import re as _re
    for i, (text, pattern) in enumerate(scans):
        found = _re.findall(pattern, text)
        out = insp(found)
        bank.output(lesson, "regex-scan",
                    f"p '{text}'.scan(/{pattern}/)", out,
                    sd(out, insp(found[:1]), text, "[]"),
                    "scan returns all non-overlapping matches as array.",
                    "All matches.", diff(pos, i))
    gsubs = [("hello world", "o", "0"), ("aaa", "a", "b"),
             ("2024 report", "2024", "2025"), ("cat and cat", "cat", "dog"),
             ("a1b2", r"\d", "#"), ("foo bar foo", "foo", "baz"),
             ("one two one", "one", "three"), ("test test", "test", "quiz"),
             ("red car red", "red", "blue")]
    for i, (text, old, new) in enumerate(gsubs):
        out = _re.sub(old, new, text)
        if old.startswith("\\"):
            code = f"puts '{text}'.gsub(/{old}/, '{new}')"
        else:
            code = f"puts '{text}'.gsub('{old}', '{new}')"
        bank.output(lesson, "regex-gsub", code, out,
                    sd(out, _re.sub(old, new, text, count=1), text, out.upper()),
                    "gsub replaces all matches (string pattern is literal, regex pattern is pattern).",
                    "Global replace.", diff(pos, i))
    mc_rows = [
        ("File.open with block guarantees what?",
         "File is closed automatically when block exits, even on exception",
         ["File is deleted", "Contents are parsed", "Encoding fixed"],
         "Block form manages resource lifecycle.", "Auto-close."),
        ("File.read versus File.foreach for large files?",
         "foreach streams line by line; read loads entire file into memory",
         ["Identical", "read streams", "foreach loads all"],
         "Streaming saves memory.", "Stream large files."),
        ("JSON.parse default key type?",
         "Strings; symbolize_names: true for symbols",
         ["Symbols always", "Integers", "Mixed"],
         "JSON object keys are strings.", "String keys."),
        ("Regex match operator =~ returns?",
         "Index of match or nil",
         ["Matched string", "Boolean", "MatchData"],
         "match returns MatchData; =~ returns position.", "Match index."),
        ("Anchors \\A and \\z versus ^ and $?",
         "\\A/\\z match string start/end; ^/$ match line boundaries",
         ["Identical", "^ is string start only", "\\z is line end"],
         "Use \\A/\\z for whole-string validation.", "Anchor scope."),
        ("What does Dir.glob('*.rb') return?",
         "Array of matching file paths",
         ["File contents", "Boolean", "Directory object"],
         "Glob expands patterns.", "Path matching."),
        ("Pathname library purpose?",
         "Object-oriented file path manipulation",
         ["JSON parsing", "Regex", "Networking"],
         "Pathname wraps path operations.", "Path objects."),
        ("CSV library handling?",
         "require 'csv'; CSV.parse with headers option for structured rows",
         ["Manual split on commas always safe", "JSON parse CSV",
          "File.read parses CSV"],
         "Quoted commas need real CSV parser.", "CSV parsing."),
        ("Encoding of strings read from file?",
         "External encoding (usually UTF-8); force_encoding if needed",
         ["Always ASCII", "Binary only", "Symbols"],
         "Encoding mismatches raise errors.", "Encoding awareness."),
    ]
    bank.facts(lesson, "io-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, role) in enumerate(jsons):
        choice.append((
            f"Which code parses JSON and prints name {name}?",
            f"data = JSON.parse('{{\"name\":\"{name}\"}}')\nputs data['name']",
            [f"data = JSON.parse('{{\"name\":\"{name}\"}}')\nputs data[:name] (without symbolize)",
             "data = eval(json_string)\nputs data['name']",
             "puts JSON.generate(name)"],
            "Default string keys; eval on JSON is unsafe.",
            "Parse with string keys.", diff(pos, i)))
    bank.facts(lesson, "io-choice", choice)
    scenarios = [
        ("Processing 1GB log file. Approach?",
         "File.foreach streaming line by line",
         ["File.read all", "readlines array", "JSON parse"],
         "Streaming bounds memory.", "Stream file.", 2),
        ("Validating email format roughly. Approach?",
         "Regex with \\A...\\z anchors plus confirmation email; avoid over-strict regex",
         ["include?('@') only", "Length check", "Freeze string"],
         "Anchors prevent partial matches.", "Anchored validation.", 3),
        ("Writing file safely without corrupting on crash. Technique?",
         "Write temp file then rename atomically",
         ["Append directly always", "Echo to file", "Delete first"],
         "Atomic rename prevents partial files.", "Atomic write.", 3),
        ("Parsing user-supplied JSON. Handling?",
         "Rescue JSON::ParserError and return 400",
         ["eval the JSON", "Ignore errors", "puts backtrace to user"],
         "Invalid JSON is client error.", "Parser error handling.", 2),
        ("Extracting all numbers from text. Tool?",
         "scan(/\\d+(?:\\.\\d+)?/) then map to numeric",
         ["split on spaces only", "gsub digits away", "length"],
         "Scan finds all matches.", "Extract numbers.", 2),
        ("Path traversal risk with user filename. Defence?",
         "Basename/sanitise and confine to allowed directory; reject ..",
         ["Join path directly", "Freeze filename", "Use regex only"],
         "Prevent directory escape.", "Path confinement.", 3),
        ("Reading config JSON with symbol keys desired. Option?",
         "JSON.parse(text, symbolize_names: true)",
         ["eval", "to_sym on whole string", "freeze"],
         "Symbolize option.", "Symbol keys.", 1),
        ("Replacing sensitive patterns in logs. Tool?",
         "gsub with regex masking tokens/passwords before logging",
         ["puts raw logs", "delete logs", "freeze strings"],
         "Redact secrets from logs.", "Log redaction.", 3),
        ("Checking file exists before reading. Better pattern?",
         "Rescue Errno::ENOENT (race-safe) rather than exist? check then read",
         ["File.exist? then read is race-proof", "Ignore missing",
          "Create file always"],
         "TOCTOU race between check and read.", "Race-safe handling.", 3),
    ]
    bank.scenarios(lesson, "io-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("File.open block form closes file automatically.", True,
         "Resource management.", "Auto-close."),
        ("JSON.parse returns symbol keys by default.", False,
         "String keys default.", "Key type."),
        ("scan returns all matches.", True, "Array of matches.", "Scan."),
        ("^ anchors to string start only in Ruby.", False,
         "^ is line start; \\A string start.", "Anchors."),
        ("gsub replaces all matches.", True, "Global substitution.", "Gsub."),
        ("File.foreach streams lines.", True, "Memory efficient.", "Streaming."),
        ("MatchData captures accessible by index and name.", True,
         "Named captures supported.", "Captures."),
        ("eval is safe for parsing JSON.", False,
         "Code execution risk; use JSON.parse.", "Eval danger."),
        ("Dir.glob returns matching paths.", True, "Pattern expansion.", "Glob."),
    ]
    bank.truths(lesson, "io-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("data = JSON.parse(json)\nputs data[:name] # blank",
         "Use string key data['name'] or symbolize_names: true",
         ["Freeze data", "Use eval", "Add puts"],
         "Default JSON keys are strings.",
         "Key type."),
        ("file = File.open('data.txt')\nprocess(file)\n# never closed",
         "Use block form File.open('data.txt') { |f| process(f) }",
         ["Global file", "Freeze file", "Add puts"],
         "Resource leak without close.",
         "Auto-close."),
        ("content = File.read('huge.log') # OOM",
         "Stream with File.foreach line by line",
         ["Increase memory only", "Freeze content", "Use JSON"],
         "Loading huge file exhausts memory.",
         "Streaming."),
        ("if email.match?(/@/) # accepts 'a@b@c' and partial junk",
         "Anchor pattern with \\A and \\z and validate structure",
         ["Remove regex", "Freeze email", "Use length"],
         "Unanchored partial match.",
         "Anchors."),
        ("path = \"uploads/#{params[:filename]}\" # ../../etc/passwd",
         "Sanitise with File.basename and confine to upload directory",
         ["Freeze path", "Use regex only", "Add puts"],
         "Path traversal vulnerability.",
         "Path confinement."),
        ("rows = File.read('data.csv').split(\"\\n\").map { |l| l.split(',') } # quoted commas break",
         "Use CSV library with headers parsing",
         ["Split on semicolon", "Freeze rows", "Use JSON"],
         "CSV quoting needs parser.",
         "CSV parsing."),
        ("data = eval(json_string) # parsing JSON",
         "Use JSON.parse; eval executes arbitrary code",
         ["Freeze string", "Rescue all", "Add puts"],
         "Code execution risk.",
         "Eval danger."),
        ("text.gsub(/\\d+/, '#') # expected first number only masked",
         "Use sub for first match; gsub replaces all",
         ["Use scan", "Freeze text", "Add break"],
         "Global versus single.",
         "Gsub scope."),
        ("if File.exist?(path)\n  File.read(path)\nend # race condition",
         "Rescue Errno::ENOENT around read instead of check-then-read",
         ["Freeze path", "Add puts", "Use glob"],
         "TOCTOU race.",
         "Race condition."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "io-bugs",
                 "What is the best fix for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L14 service objects & DI
def l14(bank, lesson, pos):
    invoices = [(NAMES[i], 100 + 10 * i) for i in range(9)]
    for i, (name, amount) in enumerate(invoices):
        bank.output(lesson, "service-object-call",
                    "class FakeMailer\n  def deliver(invoice)\n"
                    '    "sent #{invoice[:amount]} to #{invoice[:name]}"\n  end\nend\n'
                    "class SendInvoice\n  def initialize(mailer:)\n    @mailer = mailer\n  end\n"
                    "  def call(invoice)\n    @mailer.deliver(invoice)\n  end\nend\n"
                    f"service = SendInvoice.new(mailer: FakeMailer.new)\n"
                    f"puts service.call({{ name: '{name}', amount: {amount} }})",
                    f"sent {amount} to {name}",
                    sd(f"sent {amount} to {name}", f"sent {name} to {amount}",
                       name, "Error"),
                    "Service object encapsulates workflow; injected mailer is used in call.",
                    "Injected dependency.", diff(pos, i))
    results = [(True, "success"), (False, "failure"), (True, "success"),
               (False, "failure"), (True, "success"), (True, "success"),
               (False, "failure"), (True, "success"), (False, "failure")]
    contexts = ["payment", "signup", "upload", "import", "export", "login",
                "booking", "checkout", "sync"]
    for i, (ok, out) in enumerate(results):
        bank.output(lesson, "result-object",
                    "Result = Struct.new(:success, :error) do\n"
                    "  def success?\n    success\n  end\nend\n"
                    f"result = Result.new({str(ok).lower()}, nil) # {contexts[i]}\n"
                    "puts result.success? ? 'success' : 'failure'", out,
                    sd(out, "failure" if ok else "success", "Error", "nil"),
                    "Result objects communicate success/failure without exceptions for expected failures.",
                    "Result success flag.", diff(pos, i))
    loggers = [NAMES[i] for i in range(9)]
    for i, name in enumerate(loggers):
        bank.output(lesson, "di-logger-fake",
                    "class FakeLogger\n  attr_reader :messages\n"
                    "  def initialize\n    @messages = []\n  end\n"
                    "  def info(msg)\n    @messages << msg\n  end\nend\n"
                    "class Greeter\n  def initialize(logger:)\n    @logger = logger\n  end\n"
                    "  def greet(name)\n    @logger.info(\"greeted #{name}\")\n"
                    "    \"Hi #{name}\"\n  end\nend\n"
                    "logger = FakeLogger.new\n"
                    f"Greeter.new(logger: logger).greet('{name}')\n"
                    "puts logger.messages.first",
                    f"greeted {name}",
                    sd(f"greeted {name}", f"Hi {name}", name, "Error"),
                    "Injected fake logger records messages for assertion in tests.",
                    "Fake records calls.", diff(pos, i))
    repos = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(repos):
        bank.output(lesson, "repository-pattern",
                    "class InMemoryUserRepo\n  def initialize(users)\n    @users = users\n  end\n"
                    "  def find_by_name(name)\n    @users.find { |u| u[:name] == name }\n  end\nend\n"
                    f"repo = InMemoryUserRepo.new([{{ name: '{name}', role: :{role} }}])\n"
                    f"puts repo.find_by_name('{name}')[:role]", role,
                    sd(role, name, "nil", "Error"),
                    "Repository abstracts persistence; in-memory version enables fast tests.",
                    "Repository lookup.", diff(pos, i))
    validators = [(5, "valid"), (0, "invalid"), (10, "valid"), (-3, "invalid"),
                  (1, "valid"), (100, "valid"), (0, "invalid"), (7, "valid"),
                  (-1, "invalid")]
    fields = ["quantity", "amount", "count", "balance", "seats", "price",
              "stock", "level", "score"]
    for i, (value, out) in enumerate(validators):
        bank.output(lesson, "service-validation",
                    "class ValidatePositive\n  def call(value)\n"
                    "    value.positive? ? 'valid' : 'invalid'\n  end\nend\n"
                    f"puts ValidatePositive.new.call({value}) # {fields[i]}",
                    out, sd(out, "invalid" if out == "valid" else "valid",
                            "Error", "nil"),
                    "Single-responsibility validator service returns outcome.",
                    "Positive check.", diff(pos, i))
    pipelines = [(10, 12), (100, 120), (5, 6), (50, 60), (20, 24),
                 (200, 240), (15, 18), (80, 96), (25, 30)]
    for i, (amount, taxed) in enumerate(pipelines):
        bank.output(lesson, "service-composition",
                    "class AddTax\n  def call(amount)\n    (amount * 1.2).round\n  end\nend\n"
                    "class PriceCalculator\n  def initialize(tax: AddTax.new)\n    @tax = tax\n  end\n"
                    "  def total(amount)\n    @tax.call(amount)\n  end\nend\n"
                    f"puts PriceCalculator.new.total({amount})",
                    taxed, nd(taxed),
                    "Composition: calculator delegates tax logic to injected collaborator.",
                    "Delegated calculation.", diff(pos, i))
    mc_rows = [
        ("Service object pattern means...",
         "Class encapsulating one business operation, often with call method",
         ["Database table class", "Global functions", "Controller with all logic"],
         "Single-responsibility workflow objects.", "One operation."),
        ("Dependency injection means...",
         "Collaborators passed in (constructor) rather than created internally",
         ["Globals injected", "Dependencies hidden", "Inheritance for all"],
         "DI enables swapping implementations.", "Passed collaborators."),
        ("Why inject dependencies?",
         "Testability with fakes, decoupling, flexibility",
         ["Speed always", "Less code always", "No classes needed"],
         "Fakes replace external services in tests.", "Testability."),
        ("Result object versus exception for expected failures?",
         "Result for expected outcomes (validation); exception for exceptional",
         ["Always exception", "Always result", "Return nil"],
         "Expected failures are values.", "Expected versus exceptional."),
        ("Repository pattern abstracts...",
         "Persistence/query logic behind collection-like interface",
         ["HTML rendering", "Routing", "Authentication only"],
         "Domain code independent of storage.", "Persistence abstraction."),
        ("Keyword injection with default: def initialize(mailer: Mailer.new) benefit?",
         "Production default, test can inject fake",
         ["No injection possible", "Mailer frozen", "Global mailer"],
         "Default plus override.", "Default dependency."),
        ("Single Responsibility Principle?",
         "Class should have one reason to change",
         ["One method only", "One line", "One instance"],
         "Focused classes are maintainable.", "One responsibility."),
        ("Fat controller/model problem?",
         "Business logic scattered in controllers/models; extract services",
         ["Too many files", "Slow database", "CSS issue"],
         "Services organise workflows.", "Extract logic."),
        ("Value object characteristics?",
         "Immutable, equality by value (e.g. Money, Email)",
         ["Mutable identity", "Database row", "Global state"],
         "Value semantics.", "Immutable value."),
    ]
    bank.facts(lesson, "service-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (name, amount) in enumerate(invoices):
        choice.append((
            f"Which design lets SendInvoice be tested without sending real email to {name}?",
            "Inject mailer via constructor; pass fake in tests",
            ["Hard-code SMTP inside call", "Global $mailer",
             "Send real email in tests"],
            "Constructor injection enables fakes.", "Inject mailer.",
            diff(pos, i)))
    bank.facts(lesson, "service-choice", choice)
    scenarios = [
        ("Checkout workflow: charge, reserve stock, email receipt. Design?",
         "Checkout service orchestrating injected payment/stock/mailer collaborators",
         ["Fat controller with all logic", "Model callbacks chain hidden",
          "Global functions"],
         "Orchestration service coordinates steps.", "Orchestrator.", 3),
        ("Testing service that charges cards. Approach?",
         "Inject fake payment gateway recording charges, no real network",
         ["Charge real cards in test", "Disable service",
          "Mock everything including service"],
         "Fake external collaborator.", "Fake gateway.", 2),
        ("Validation failures expected from user input. Return?",
         "Result object with errors list",
         ["Raise uncaught exception to user", "Return nil silently",
          "puts errors"],
         "Expected failure as value.", "Result errors.", 2),
        ("Swapping email provider. Design benefit of DI?",
         "Change injected implementation without touching service code",
         ["Rewrite service", "Global provider flag everywhere",
          "Monkey patch"],
         "Decoupling enables swap.", "Swap implementation.", 2),
        ("Service growing to 500 lines doing many things. Refactor?",
         "Split into smaller services/validators with single responsibilities",
         ["Add comments", "Make class methods", "Freeze class"],
         "Decompose responsibilities.", "Split service.", 3),
        ("Time-dependent service (expiry). Testability?",
         "Inject clock object; fake time in tests",
         ["sleep in tests", "Use Time.now everywhere hard-coded",
          "Skip tests"],
         "Clock injection.", "Fake clock.", 3),
        ("Persistence details leaking into domain logic. Pattern?",
         "Repository interface injected into service",
         ["SQL in service everywhere", "Global DB connection",
          "ActiveRecord calls scattered"],
         "Repository abstracts storage.", "Repository.", 3),
        ("Configuration values hard-coded in service. Improvement?",
         "Inject config object / keyword arguments with defaults",
         ["Global constants mutated", "ENV reads scattered",
          "Magic numbers"],
         "Config injection.", "Inject config.", 2),
        ("Callback hell with nested service calls. Alternative?",
         "Result objects and early returns / railway style composition",
         ["Deeper nesting", "Exceptions for validation",
          "Global state flags"],
         "Linear flow with results.", "Result flow.", 3),
    ]
    bank.scenarios(lesson, "service-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Service objects encapsulate one operation.", True,
         "Single responsibility.", "Service object."),
        ("DI means creating dependencies inside class.", False,
         "DI passes them in.", "Injection."),
        ("Fakes replace external services in tests.", True,
         "Test doubles.", "Fakes."),
        ("Result objects suit expected failures.", True,
         "Validation outcomes.", "Results."),
        ("Repository abstracts persistence.", True,
         "Storage interface.", "Repository."),
        ("Keyword defaults allow production default plus test override.", True,
         "Default injection.", "Defaults."),
        ("Fat controllers are recommended architecture.", False,
         "Extract services.", "Fat controller."),
        ("Value objects are immutable with value equality.", True,
         "Money example.", "Value objects."),
        ("Composition often beats inheritance for has-a.", True,
         "Delegation.", "Composition."),
    ]
    bank.truths(lesson, "service-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("class SendInvoice\n  def call(invoice)\n    SmtpMailer.new.deliver(invoice)\n  end\nend # untestable",
         "Inject mailer via constructor with default; fake in tests",
         ["Global mailer", "Send real email in tests", "Freeze service"],
         "Hard-coded dependency prevents faking.",
         "Inject dependency."),
        ("class Checkout\n  def call\n    charge_card; reserve_stock; send_email; update_analytics; render_pdf\n  end\nend # 500 lines",
         "Split into focused collaborators/services orchestrated by Checkout",
         ["Add comments only", "Make methods class methods", "Freeze"],
         "God object violates SRP.",
         "Split responsibilities."),
        ("result = service.call\nputs result[:success] # result is nil on validation failure",
         "Return Result object consistently for success and failure paths",
         ["Rescue nil", "Freeze result", "Add puts"],
         "Inconsistent return types cause nil crashes.",
         "Consistent result."),
        ("def initialize(mailer = Mailer.new, logger = Logger.new, clock = Time)\nend # positional optional confusion",
         "Use keyword arguments: initialize(mailer: ..., logger: ..., clock: ...)",
         ["Add more positionals", "Global deps", "Freeze"],
         "Keywords clarify optional dependencies.",
         "Keyword injection."),
        ("class Report\n  def generate\n    rows = DB.execute('SELECT ...')\n    # formatting + email + file write\n  end\nend",
         "Inject repository, formatter, mailer; separate concerns",
         ["Add SQL indexes only", "Freeze report", "Global DB"],
         "Mixed persistence/presentation/delivery.",
         "Separate concerns."),
        ("service.call(user) mutates user hash passed in unexpectedly",
         "Dup input or return new data; avoid surprising mutation",
         ["Freeze caller hash only", "Rename service", "Add puts"],
         "Side-effect surprise.",
         "Mutation surprise."),
        ("Time.now used directly in expiry service; tests flaky at midnight",
         "Inject clock abstraction and fake in tests",
         ["Sleep in tests", "Freeze time globally always", "Skip tests"],
         "Hard-coded time untestable.",
         "Clock injection."),
        ("class GodService\n  def method_missing(name, *args)\n    # handles everything\n  end\nend",
         "Define explicit service methods/classes; method_missing hides API",
         ["Freeze", "Add respond_to_missing only and keep god object",
          "Use send"],
         "Hidden API, no SRP.",
         "Explicit API."),
        ("mailer = FakeMailer.new\nservice = SendInvoice.new(mailer: mailer)\nservice.call(invoice)\n# assert mailer.delivered? in test — teammate claims DI unnecessary",
         "No bug: fake injection enables assertion without real email; DI is doing its job",
         ["Remove fake", "Send real email", "Global mailer"],
         "Testability benefit demonstrated.",
         "DI benefit."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "service-bugs",
                 "What is the best fix (or verdict) for this code?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L15 testing, mocking, Bundler
def l15(bank, lesson, pos):
    adds = [(2, 3), (10, 5), (7, 8), (0, 0), (100, 23), (6, 6), (15, 4),
            (9, 1), (50, 50)]
    for i, (a, b) in enumerate(adds):
        bank.output(lesson, "rspec-expect-eq",
                    f"# RSpec example\nexpect({a} + {b}).to eq({a+b})\n"
                    "# Example result?", "Pass",
                    sd("Pass", "Fail", "Error", "Pending"),
                    f"eq checks equality; {a}+{b}={a+b} passes.",
                    "Equality matcher.", diff(pos, i))
    assert_cases = [
        ("assert_equal 5, 2 + 3", "Pass"), ("assert_equal 5, '5'", "Fail"),
        ("assert true", "Pass"), ("refute false", "Pass"),
        ("assert_includes [1, 2], 2", "Pass"),
        ("assert_nil nil", "Pass"), ("assert_equal [1, 2], [2, 1]", "Fail"),
        ("assert_raises(ArgumentError) { raise ArgumentError }", "Pass"),
        ("refute_includes [1, 2], 3", "Pass"),
    ]
    for i, (assertion, out) in enumerate(assert_cases):
        bank.output(lesson, "minitest-assertions",
                    f"# Minitest test\n{assertion}\n# Test result?", out,
                    sd(out, "Fail" if out == "Pass" else "Pass", "Error",
                       "Skipped"),
                    "Minitest assertions: assert_equal is strict about type/order; refute is negation.",
                    "Assertion semantics.", diff(pos, i))
    doubles = [NAMES[i] for i in range(9)]
    for i, name in enumerate(doubles):
        bank.output(lesson, "rspec-double-stub",
                    "class SendInvoice\n  def initialize(mailer:)\n    @mailer = mailer\n  end\n"
                    "  def call(invoice)\n    @mailer.deliver(invoice)\n  end\nend\n"
                    "mailer = instance_double('Mailer')\n"
                    "allow(mailer).to receive(:deliver).and_return(true)\n"
                    "service = SendInvoice.new(mailer: mailer)\n"
                    f"puts service.call({{ name: '{name}' }}) ? 'sent' : 'failed'",
                    "sent", sd("sent", "failed", "Error", name),
                    "Stubbed double returns true; service reports sent without real email. "
                    "(SendInvoice#call returns mailer result.)",
                    "Stubbed return.", diff(pos, i))
    gemfiles = [("rspec", "~> 3.13"), ("rake", "~> 13.0"),
                ("minitest", "~> 5.20"), ("json", "~> 2.7"),
                ("puma", "~> 6.4"), ("sidekiq", "~> 7.2"),
                ("devise", "~> 4.9"), ("pg", "~> 1.5"), ("redis", "~> 5.0")]
    for i, (gem_name, constraint) in enumerate(gemfiles):
        major_minor = constraint.replace("~> ", "")
        parts = major_minor.split(".")
        upper = f"{int(parts[0]) + 1}.0" if len(parts) == 2 else \
            f"{parts[0]}.{int(parts[1]) + 1}"
        # ~> 3.13 means >=3.13, <4.0 ; ~> 3.13.0 would mean <3.14
        bank.output(lesson, "bundler-pessimistic-constraint",
                    f"# Gemfile\ngem '{gem_name}', '{constraint}'\n"
                    f"# Allowed versions: >={major_minor} and < ?",
                    upper, sd(upper, major_minor, f"{int(parts[0]) + 2}.0",
                              "any"),
                    f"Pessimistic operator ~> {major_minor} allows >= {major_minor} and < {upper}.",
                    "Pessimistic upper bound.", diff(pos, i))
    setups = [1, 2, 3, 5, 8, 10, 0, 4, 6]
    for i, n in enumerate(setups):
        bank.output(lesson, "minitest-setup",
                    "class CounterTest < Minitest::Test\n"
                    "  def setup\n"
                    f"    @counter = Counter.new({n})\n  end\n"
                    "  def test_increment\n    @counter.increment\n"
                    f"    assert_equal {n+1}, @counter.value\n  end\nend\n"
                    "# Test result?", "Pass",
                    sd("Pass", "Fail", "Error", "Skipped"),
                    "setup runs before each test creating fresh fixture.",
                    "Fresh fixture.", diff(pos, i))
    factories = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(factories):
        bank.output(lesson, "factory-build",
                    "# FactoryBot-style factory (illustrative)\n"
                    f"user = build(:user, name: '{name}', role: :{role})\n"
                    "puts \"#{user.name}/#{user.role}\"",
                    f"{name}/{role}",
                    sd(f"{name}/{role}", f"{role}/{name}", name, "Error"),
                    "Factories build test objects with overrides; build avoids DB persistence.",
                    "Factory overrides.", diff(pos, i))
    mc_rows = [
        ("RSpec structure?",
         "describe/context blocks with it examples and expect(...).to matcher",
         ["def test_ only", "assert_equal only", "puts expectations"],
         "RSpec BDD-style DSL.", "Describe/it/expect."),
        ("Minitest structure?",
         "Class < Minitest::Test, test_ methods, assert_* assertions",
         ["describe only", "expect only", "No classes"],
         "Minitest is lightweight, in stdlib ecosystem.", "Test class."),
        ("Gemfile versus Gemfile.lock?",
         "Gemfile declares dependencies/constraints; lock pins exact resolved versions",
         ["Lock edited by hand", "Gemfile generated", "Duplicates"],
         "Commit both for apps.", "Declare versus pin."),
        ("bundle exec rspec does what?",
         "Runs rspec with gems from Gemfile.lock bundle context",
         ["Installs gems", "Updates gems", "Runs without Bundler"],
         "Ensures correct gem versions.", "Bundled execution."),
        ("Pessimistic constraint ~> 3.13 allows?",
         ">= 3.13 and < 4.0",
         ["Exactly 3.13", "< 3.14", "Any 3.x or 4.x"],
         "Last digit can increase: ~> x.y allows x.(y+..) up to next major.",
         "Pessimistic range."),
        ("Test double types: stub versus mock?",
         "Stub provides canned responses; mock also verifies message expectations",
         ["Identical", "Mock returns nil", "Stub verifies calls"],
         "Stubs state, mocks behaviour verification.", "Stub versus mock."),
        ("instance_double benefit?",
         "Verifying double checks stubbed methods exist on real class",
         ["Faster", "No class needed", "Freezes object"],
         "Catches interface drift.", "Verifying double."),
        ("Flaky test definition?",
         "Passes/fails non-deterministically due to time/order/network/randomness",
         ["Slow test", "Skipped test", "Test with mocks"],
         "Flakiness destroys trust.", "Non-deterministic."),
        ("bundle install versus bundle update?",
         "Install respects lock file; update re-resolves to newer allowed versions",
         ["Identical", "Install updates all", "Update respects lock exactly"],
         "Deploy with install.", "Install versus update."),
    ]
    bank.facts(lesson, "testing-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(adds):
        choice.append((
            f"Which RSpec expectation verifies {a} + {b} equals {a+b}?",
            f"expect({a} + {b}).to eq({a+b})",
            [f"expect({a} + {b}).to eq('{a+b}')",
             f"assert {a} + {b} == {a+b} as RSpec matcher",
             f"puts {a} + {b}"],
            "eq matcher checks equality with correct type.",
            "eq matcher.", diff(pos, i)))
    bank.facts(lesson, "testing-choice", choice)
    scenarios = [
        ("Bug fix regression protection. First step?",
         "Write failing test reproducing bug, fix, watch pass",
         ["Fix and hope", "puts debugging", "Skip test"],
         "Red-green-refactor.", "Regression test.", 2),
        ("Testing email-sending service. Approach?",
         "Inject fake/double mailer; assert deliver received",
         ["Send real email", "Disable service", "Mock service itself"],
         "Double isolates collaborator.", "Fake mailer.", 2),
        ("Tests pass alone, fail together. Cause?",
         "Shared state / order dependence; isolate fixtures and DB",
         ["RSpec bug", "Too many assertions", "Coverage"],
         "Isolation failure.", "Shared state.", 3),
        ("Many input/output combos. Structure?",
         "Table-driven examples / shared examples with cases",
         ["Copy-paste tests", "One giant test", "puts outputs"],
         "Data-driven tests.", "Case table.", 2),
        ("Time-dependent logic tests flaky. Fix?",
         "Inject clock or freeze time (travel helpers)",
         ["sleep", "Retry until pass", "Delete tests"],
         "Control time.", "Fake time.", 3),
        ("CI suite slow. Strategy?",
         "Parallelise, profile slowest, remove network/sleeps, split unit/integration",
         ["Delete tests", "Run weekly", "Retries everywhere"],
         "Fast feedback.", "Speed suite.", 3),
        ("Adding gem dependency. Steps?",
         "Add to Gemfile with constraint, bundle install, commit Gemfile+lock",
         ["gem install globally only", "Copy gem code", "Edit lock by hand"],
         "Bundler manages dependencies.", "Bundler workflow.", 1),
        ("Deploying app reproducibly. Command?",
         "bundle install (from lock), not bundle update on server",
         ["bundle update in prod", "Delete lock", "gem install latest"],
         "Pinned versions deploy.", "Reproducible deploy.", 2),
        ("Legacy code change safety. Approach?",
         "Characterisation tests around current behaviour first",
         ["Rewrite blind", "Manual test only", "Tests after ship"],
         "Safety net.", "Characterisation.", 3),
    ]
    bank.scenarios(lesson, "testing-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Gemfile.lock pins exact gem versions.", True,
         "Reproducible installs.", "Lock file."),
        ("~> 3.13 allows 4.0.", False,
         "Upper bound < 4.0.", "Pessimistic."),
        ("bundle exec runs in bundle context.", True,
         "Correct gem versions.", "Bundle exec."),
        ("instance_double verifies interface.", True,
         "Verifying double.", "Double verification."),
        ("Minitest setup runs before each test.", True,
         "Fresh fixture.", "Setup."),
        ("Flaky tests should be retried silently forever.", False,
         "Fix root cause.", "Flakiness."),
        ("expect(x).to eq(y) checks equality.", True,
         "eq matcher.", "Matcher."),
        ("Factories build test data with overrides.", True,
         "FactoryBot pattern.", "Factories."),
        ("bundle update respects lock exactly.", False,
         "Update re-resolves newer versions.", "Update semantics."),
    ]
    bank.truths(lesson, "testing-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("def adds_numbers\n  assert_equal 5, add(2, 3)\nend # Minitest never runs it",
         "Name test method test_adds_numbers for discovery",
         ["Make static", "puts result", "Remove assert"],
         "Discovery requires test_ prefix.",
         "Test naming."),
        ("expect(result).to eq('5') # result is integer 5, type bug hidden if loosened",
         "Use eq(5) to enforce type; eq is strict about type for numbers/strings",
         ["Use be_truthy", "puts result", "Remove expectation"],
         "Type-sensitive expectation.",
         "Strict equality."),
        ("allow(mailer).to receive(:deliver) # real Mailer has no deliver method, test passes falsely",
         "Use instance_double('Mailer') verifying double to catch interface drift",
         ["Freeze mailer", "Remove stub", "puts mailer"],
         "Plain double allows nonexistent methods.",
         "Verifying double."),
        ("# Gemfile edited, Gemfile.lock not committed; CI installs different versions",
         "Run bundle install and commit both Gemfile and Gemfile.lock",
         ["Delete Gemfile", "gem install manually", "Freeze gems"],
         "Lock pins reproducible versions.",
         "Commit lock."),
        ("bundle update run on production server",
         "Deploy with bundle install from committed lock",
         ["Delete lock then update", "Install dev gems", "Skip bundler"],
         "Update changes versions unpredictably.",
         "Prod install."),
        ("sleep 5 in test waiting for async job",
         "Inject/fake job execution or use deterministic synchronisation",
         ["Sleep longer", "Retry test", "Delete assertion"],
         "Sleeps slow and flake.",
         "Deterministic async."),
        ("Shared global state mutated across tests; order-dependent failures",
         "Isolate state in setup/teardown; avoid globals",
         ["Fix test order forever", "Add retries", "Delete failing test"],
         "Test isolation.",
         "Shared state."),
        ("gem 'rails' # no version constraint, surprise major upgrade",
         "Add pessimistic constraint gem 'rails', '~> 7.1' and lock",
         ["Freeze gem", "Remove Gemfile", "Use git main"],
         "Unconstrained dependencies drift.",
         "Version constraint."),
        ("it 'works' do\n  expect(true).to eq(true)\nend # meaningless test",
         "Assert real behaviour of code under test",
         ["Add more tautologies", "puts", "Freeze"],
         "Tautology tests give false confidence.",
         "Meaningful assertions."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "testing-bugs",
                 "What is the best fix for this code/situation?", code,
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------- L16 performance, frozen, concurrency
def l16(bank, lesson, pos):
    lazy_n = [3, 5, 4, 6, 2, 7, 3, 5, 4]
    offsets = [0, 0, 0, 0, 0, 0, 10, 20, 100]
    for i, n in enumerate(lazy_n):
        off = offsets[i]
        evens = []
        v = off + 1
        while len(evens) < n:
            if v % 2 == 0:
                evens.append(v)
            v += 1
        bank.output(lesson, "lazy-enumerator",
                    f"p ({off+1}..Float::INFINITY).lazy.select(&:even?).first({n})",
                    insp(evens),
                    sd(insp(evens), insp(evens[:-1]), str(n),
                       insp([x + 1 for x in evens])),
                    "Lazy enumerator over infinite range computes only demanded elements.",
                    "Lazy demand.", diff(pos, i))
    frozen = [NAMES[i] for i in range(9)]
    for i, name in enumerate(frozen):
        bank.output(lesson, "frozen-string-dup",
                    "# frozen_string_literal: true\n"
                    f"s = 'Hi'\ns = s + ', {name}'\nputs s",
                    f"Hi, {name}",
                    sd(f"Hi, {name}", "Hi", "FrozenError", name),
                    "+ creates new string, allowed with frozen literals; << would raise FrozenError.",
                    "New string versus mutate.", diff(pos, i))
    memo = [(10, 55), (5, 15), (20, 210), (3, 6), (7, 28), (15, 120),
            (1, 1), (12, 78), (8, 36)]
    for i, (n, total) in enumerate(memo):
        bank.output(lesson, "memoization-pattern",
                    "class Summer\n  def sum_to(n)\n    @cache ||= {}\n"
                    "    @cache[n] ||= n * (n + 1) / 2\n  end\nend\n"
                    f"s = Summer.new\nputs \"#{{s.sum_to({n})}}:#{{s.sum_to({n})}}\"",
                    f"{total}:{total}",
                    sd(f"{total}:{total}", str(total), f"{total}:0",
                       f"{n}:{n}"),
                    "Memoisation caches per-argument results; second call hits cache.",
                    "Cache hit.", diff(pos, i))
    joins = [[NAMES[i], CITIES[i], ROLES[i]] for i in range(9)]
    for i, parts in enumerate(joins):
        out = "-".join(parts)
        bank.output(lesson, "string-building-join",
                    f"parts = ['{parts[0]}', '{parts[1]}', '{parts[2]}']\n"
                    "puts parts.join('-')", out,
                    sd(out, "".join(parts), "-".join(reversed(parts)),
                       parts[0]),
                    "Array join builds string once, avoiding intermediate copies.",
                    "Join once.", diff(pos, i))
    fibers = [NAMES[i] for i in range(9)]
    for i, name in enumerate(fibers):
        bank.output(lesson, "fiber-suspend-resume",
                    "fiber = Fiber.new do\n"
                    f"  Fiber.yield 'paused {name}'\n"
                    f"  'resumed {name}'\nend\n"
                    "puts fiber.resume\nputs fiber.resume",
                    f"paused {name}\nresumed {name}",
                    sd(f"paused {name}\nresumed {name}",
                       f"resumed {name}\npaused {name}", f"paused {name}",
                       "Error"),
                    "Fiber.yield suspends returning value; next resume continues after yield.",
                    "Suspend/resume.", diff(pos, i))
    thread_rows = [[1, 2, 3], [5, 5], [10, 20, 30], [4], [2, 4, 6, 8],
                   [7, 7, 7], [100, 1], [3, 3, 3, 3], [9, 1, 9]]
    for i, values in enumerate(thread_rows):
        total = sum(v * 2 for v in values)
        bank.output(lesson, "concurrency-thread-join",
                    f"values = {values}\n"
                    "threads = values.map { |v| Thread.new { v * 2 } }\n"
                    "puts threads.map(&:value).sum",
                    total, nd(total),
                    "Thread#value joins each thread and returns its result; "
                    "joining all makes the sum deterministic. Under MRI's "
                    "GVL threads suit I/O-bound work.",
                    "Join with value.", diff(pos, i))
    mc_rows = [
        ("frozen_string_literal: true does what?",
         "String literals in file are frozen; mutation raises FrozenError, reducing allocations/dedup",
         ["Freezes all objects", "Speeds network", "Makes strings symbols"],
         "Immutable literals can be shared/deduplicated.", "Frozen literals."),
        ("GVL (Global VM Lock) in MRI Ruby means...",
         "Only one thread executes Ruby code at a time; threads help I/O-bound, not CPU-bound parallelism",
         ["Threads run Ruby in parallel on cores", "No threads allowed",
          "Fibers are threads"],
         "CPU parallelism needs processes/Ractors/native extensions releasing GVL.",
         "GVL limits."),
        ("Ractors provide...",
         "Isolated parallel execution with shareable objects / message passing (experimental maturity)",
         ["Shared mutable globals safely", "Faster single thread",
          "Database pooling"],
         "Ractor isolation avoids GVL for CPU work.", "Parallel isolation."),
        ("Fibers are...",
         "Lightweight cooperative concurrency: explicit yield/resume, basis for async schedulers",
         ["OS threads", "Processes", "Parallel CPU"],
         "Cooperative, not preemptive.", "Cooperative fibers."),
        ("Lazy enumerators benefit?",
         "Chain select/map over large/infinite collections computing only demanded elements",
         ["Sort faster", "Cache all", "Parallelise"],
         "Demand-driven evaluation.", "Lazy demand."),
        ("Memoisation pitfall with ||= ?",
         "Falsy results (nil/false) recompute every time; use key? check",
         ["Always caches", "Thread-safe always", "No memory cost"],
         "@cache[key] ||= fails for false/nil values.", "Falsy cache."),
        ("Profiling Ruby performance tools?",
         "ruby-prof, stackprof, Vernier, Benchmark/benchmark-ips for micro-benchmarks",
         ["puts timing only", "GC.disable", "Freeze everything"],
         "Measure before optimising.", "Profile first."),
        ("GC tuning / allocation reduction?",
         "Reuse objects, frozen strings, symbols; monitor GC.stat and allocations",
         ["Disable GC in prod always", "Allocate more", "Use globals"],
         "Fewer allocations, less GC pressure.", "Allocation reduction."),
        ("YJIT in modern Ruby?",
         "JIT compiler speeding many workloads; enable with --yjit where supported",
         ["Database index", "Thread model", "Frozen strings"],
         "YJIT compiles hot Ruby code.", "JIT compiler."),
    ]
    bank.facts(lesson, "perf-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    contexts = ["a CPU-heavy image resize", "parallel report generation",
                "data crunching across cores", "batch CSV transformation",
                "numerical simulation", "parallel file compression",
                "CPU-bound parsing", "batch thumbnail generation",
                "heavy aggregation"]
    for i, ctx in enumerate(contexts):
        choice.append((
            f"For {ctx} in MRI Ruby, which approach achieves true CPU parallelism?",
            "Multiple processes (or Ractors) — GVL blocks thread CPU parallelism",
            ["More threads alone", "Fibers alone", "Frozen strings"],
            "GVL serialises Ruby thread execution; processes/Ractors parallelise.",
            "GVL constraint.", diff(pos, i)))
    bank.facts(lesson, "perf-choice", choice)
    scenarios = [
        ("API calls to 10 services sequentially, I/O-bound. Speed up?",
         "Threads/fibers async concurrency helps I/O waits despite GVL",
         ["Processes required for I/O", "Frozen strings", "Sort calls"],
         "I/O releases GVL / async overlaps waits.", "I/O concurrency.", 3),
        ("CPU-heavy computation slow in threads. Fix?",
         "Processes/Ractors/native extension; threads blocked by GVL",
         ["More threads", "Fibers", "Memoise everything"],
         "CPU parallelism needs isolation.", "CPU parallelism.", 3),
        ("String mutation errors after enabling frozen_string_literal. Fix?",
         "Dup literals before <<, or build with interpolation/join/+",
         ["Disable frozen globally without thought", "Use symbols",
          "Freeze more"],
         "Mutable copy where needed.", "Frozen fix.", 2),
        ("Repeated expensive calculation same inputs. Pattern?",
         "Memoise with hash cache keyed by arguments (mind falsy/thread safety)",
         ["Recompute always", "Global variable single value",
          "puts result"],
         "Cache repeated work.", "Memoisation.", 2),
        ("Huge collection pipeline select/map intermediate arrays. Optimise?",
         "Lazy enumerator chain, force only needed results",
         ["More eager chains", "Sort first", "Freeze collection"],
         "Lazy avoids intermediates.", "Lazy pipeline.", 3),
        ("N+1 queries in ORM loop. Fix?",
         "Eager load associations (includes) / batch queries",
         ["Cache HTML", "More threads", "Frozen strings"],
         "Batch related data.", "Eager loading.", 2),
        ("Premature micro-optimisation while DB dominates. Lesson?",
         "Profile first; optimise measured bottleneck",
         ["Quote style matters most", "Rewrite in C immediately",
          "Disable GC"],
         "Amdahl's law.", "Profile first.", 2),
        ("Background jobs blocking web requests. Architecture?",
         "Job queue (Sidekiq etc.) with worker processes",
         ["Threads in request", "Sleep", "puts progress"],
         "Async jobs keep requests fast.", "Job queue.", 3),
        ("Memory bloat from many duplicate strings. Reduction?",
         "Frozen string literals, dedup (-string), symbols for identifiers",
         ["More interpolation", "Global strings", "Disable GC"],
         "Share immutable strings.", "String dedup.", 3),
    ]
    bank.scenarios(lesson, "perf-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("MRI threads execute Ruby code in parallel on multiple cores.", False,
         "GVL serialises Ruby execution.", "GVL."),
        ("Threads help I/O-bound Ruby workloads.", True,
         "GVL released during I/O waits.", "I/O threads."),
        ("Frozen string literals raise on mutation.", True,
         "FrozenError.", "Frozen."),
        ("Lazy enumerators can process infinite ranges with first(n).", True,
         "Demand-driven.", "Lazy infinite."),
        ("Fibers are preemptive OS threads.", False,
         "Cooperative lightweight.", "Fibers."),
        ("Memoisation with ||= caches false results.", False,
         "Falsy recomputes.", "Falsy cache."),
        ("Ractors isolate state for parallelism.", True,
         "Shareable objects only.", "Ractors."),
        ("YJIT can speed Ruby workloads.", True,
         "JIT compilation.", "YJIT."),
        ("Profiling should precede optimisation.", True,
         "Measure hotspots.", "Profile first."),
    ]
    bank.truths(lesson, "perf-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("# frozen_string_literal: true\ns = 'hi'\ns << ' there'",
         "Dup first s = +'hi' or use s + ' there' / interpolation",
         ["Freeze s more", "Use symbol", "Remove << and lose text"],
         "Frozen literal mutation raises FrozenError.",
         "Frozen mutation."),
        ("threads = 8.times.map { Thread.new { cpu_heavy_work } } # no speedup",
         "GVL blocks CPU parallelism; use processes/Ractors/native code",
         ["More threads", "Fibers for CPU", "Freeze work"],
         "Thread CPU parallelism myth in MRI.",
         "GVL limit."),
        ("@cache[key] ||= expensive_false_result # recomputes every call",
         "Check @cache.key?(key) to cache falsy results",
         ["Freeze cache", "Use global", "puts cache"],
         "||= falsy pitfall.",
         "Falsy memoisation."),
        ("result = (1..1_000_000).select(&:even?).map { |n| n * 2 }.first(3) # huge intermediates",
         "Use lazy chain: (1..).lazy.select...first(3)",
         ["Sort first", "Freeze range", "More eager"],
         "Eager pipeline materialises arrays.",
         "Lazy pipeline."),
        ("users.each { |u| puts u.posts.count } # N+1 queries",
         "Eager load posts / counter cache / aggregate query",
         ["Cache HTML", "Threads", "Frozen strings"],
         "Per-record queries.",
         "N+1."),
        ("GC.disable in production to 'speed up' # memory grows unbounded",
         "Profile allocations; tune GC, do not disable indefinitely",
         ["Disable more", "Freeze all", "Restart hourly as design"],
         "GC disabling leaks memory.",
         "GC misuse."),
        ("fiber.resume after fiber finished # FiberError",
         "Check fiber.alive? before resume; manage lifecycle",
         ["Resume twice", "Freeze fiber", "Use thread"],
         "Dead fiber cannot resume.",
         "Fiber lifecycle."),
        ("s = ''\n100_000.times { |i| s += i.to_s } # quadratic copying",
         "Use << appends or array join",
         ["Single quotes", "Freeze s", "Symbols"],
         "Repeated + copies growing string.",
         "String building."),
        ("# Optimised symbol vs string micro-details; profile shows 95% DB time",
         "Focus on queries/eager loading/indexes; micro-opts negligible",
         ["More micro-opts", "Disable GC", "Rewrite loops only"],
         "Bottleneck first.",
         "Profiling."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "perf-bugs",
                 "What is the best fix for this code/situation?", code,
                 correct, distr, expl, hint, diff(pos, i))


_LESSONS = [l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l11, l12, l13, l14,
            l15, l16]


# ---------------------------------------------------------------------------
# Late-lesson diversity families (L14-L16): four variants per family with
# different code shapes / phrasings / explanations, not just renamed values.
# ---------------------------------------------------------------------------
def _late_diversity(bank, lesson, pos):
    def out(fam, rows):
        for i, (text, code, correct, distr, expl, hint) in enumerate(rows):
            bank.output(lesson, fam, code, correct, distr, expl, hint,
                        diff(pos, i), text=text)

    def bug(fam, rows):
        for i, (text, code, correct, distr, expl, hint) in enumerate(rows):
            bank.bug(lesson, fam, text, code, correct, distr, expl, hint,
                     diff(pos, i))

    def mc(fam, rows):
        for i, (text, correct, distr, expl, hint) in enumerate(rows):
            bank.mc(lesson, fam, text, correct, distr, expl, hint,
                    diff(pos, i))

    def tf(fam, rows):
        for i, (text, is_true, expl, hint) in enumerate(rows):
            bank.tf(lesson, fam, text, is_true, expl, hint, diff(pos, i))

    if pos == 13:  # L14 service objects & dependency injection
        out("service-result-output", [
            ("A Result object reports success or failure. What is "
             "printed?",
             "Result = Struct.new(:success, :value)\n"
             "result = Result.new(true, 42)\n"
             "puts result.success ? result.value : 'failed'",
             "42", ["true", "failed", "Error"],
             "Callers branch on success and read value only when the "
             "operation worked — no exception for expected failures.",
             "Check success, then read value."),
            ("Validation errors are collected, not raised one by one. "
             "What is printed?",
             "errors = []\nerrors << 'name required'\n"
             "errors << 'email invalid'\nputs errors.join(', ')",
             "name required, email invalid",
             ["name required", "email invalid, name required", "2"],
             "Collecting all validation problems lets the form show "
             "every issue at once instead of failing fast.",
             "Join the collected errors."),
            ("A guard clause returns early from the service. What is "
             "printed?",
             "def charge(amount)\n  return 'invalid' if amount <= 0\n"
             "  'charged'\nend\nputs charge(0)",
             "invalid", ["charged", "0", "Error"],
             "Guard clauses handle the failure case first, keeping the "
             "happy path unindented and readable.",
             "Early return on bad input."),
            ("The service returns a hash the caller destructures. What "
             "is printed?",
             "outcome = { status: :ok, total: 120 }\n"
             "puts outcome.fetch(:total)",
             "120", [":ok", "total", "Error"],
             "fetch raises on a missing key, catching contract "
             "violations early instead of propagating nil.",
             "fetch is strict about keys."),
        ])
        out("di-collaborator-output", [
            ("An injected lambda acts as the pricing strategy. What is "
             "printed?",
             "class Checkout\n"
             "  def initialize(pricing:)\n    @pricing = pricing\n  end\n"
             "  def total(amount)\n    @pricing.call(amount)\n  end\n"
             "end\nvip = ->(amount) { amount * 0.9 }\n"
             "puts Checkout.new(pricing: vip).total(100).to_i",
             "90", ["100", "10", "Error"],
             "A callable dependency is the lightest injection: tests "
             "pass a lambda, production passes the real strategy.",
             "Inject behaviour as a lambda."),
            ("A null object replaces nil checks. What is printed?",
             "class NullLogger\n  def info(msg); end\nend\n"
             "logger = NullLogger.new\nlogger.info('boot')\n"
             "puts 'ran'",
             "ran", ["boot", "Error", "(empty)"],
             "NullLogger responds to info by doing nothing, so callers "
             "never branch on a missing logger.",
             "Null object absorbs calls."),
            ("Keyword injection falls back to a production default. "
             "What is printed?",
             "class Greeter\n"
             "  def initialize(name: 'guest')\n    @name = name\n  end\n"
             "  def hello\n    \"hi #{@name}\"\n  end\nend\n"
             "puts Greeter.new.hello",
             "hi guest", ["hi", "guest", "Error"],
             "Defaults keep production wiring terse while tests "
             "override the keyword with a fake.",
             "Default for prod, override in tests."),
            ("A fake repository serves records from memory. What is "
             "printed?",
             "class FakeRepo\n"
             "  def initialize\n    @data = { 7 => 'Mina' }\n  end\n"
             "  def find(id)\n    @data[id]\n  end\nend\n"
             "puts FakeRepo.new.find(7)",
             "Mina", ["7", "nil", "Error"],
             "The service depends on the find interface, so an "
             "in-memory fake replaces the database in tests.",
             "Fake the repository boundary."),
        ])
        out("composition-output", [
            ("Small steps compose into a pipeline. What is printed?",
             "steps = [->(x) { x + 1 }, ->(x) { x * 3 }]\n"
             "result = steps.reduce(4) { |acc, step| step.call(acc) }\n"
             "puts result",
             "15", ["13", "12", "7"],
             "reduce threads the value through each step: (4 + 1) * 3 "
             "= 15, each step independently testable.",
             "Thread the value through steps."),
            ("A decorator adds tax around a price object. What is "
             "printed?",
             "class Price\n  def total\n    100\n  end\nend\n"
             "class WithTax\n"
             "  def initialize(inner)\n    @inner = inner\n  end\n"
             "  def total\n    @inner.total + 20\n  end\nend\n"
             "puts WithTax.new(Price.new).total",
             "120", ["100", "20", "Error"],
             "The decorator wraps the same interface and adds "
             "behaviour without modifying Price.",
             "Wrap, delegate, add."),
            ("Queued commands execute in order. What is printed?",
             "log = []\nqueue = [-> { log << 'a' }, -> { log << 'b' }]\n"
             "queue.each(&:call)\nputs log.join",
             "ab", ["ba", "a", "2"],
             "Commands as callables can be queued, retried or logged "
             "before execution.",
             "Commands are just callables."),
            ("A policy object answers an authorisation question. What "
             "is printed?",
             "class PostPolicy\n"
             "  def initialize(user, post)\n"
             "    @user = user\n    @post = post\n  end\n"
             "  def edit?\n    @user == @post[:author]\n  end\nend\n"
             "puts PostPolicy.new('Mina', { author: 'Mina' }).edit?",
             "true", ["false", "Mina", "Error"],
             "Policies isolate permission rules from controllers and "
             "models, so they unit-test in isolation.",
             "Policy objects own the rules."),
        ])
        bug("fix-service-bugs2", [
            ("Every failure is silently swallowed. Best fix?",
             "class ImportUsers\n  def call(rows)\n"
             "    rows.each { |r| create_user(r) }\n"
             "  rescue StandardError\n    nil\n  end\nend",
             "Rescue specific expected errors, log/report them, and "
             "let unexpected ones propagate",
             ["Rescue Exception instead to catch even more",
              "Retry forever until it works",
              "Print the error and continue silently"],
             "Blanket rescue hides bugs and data loss; expected "
             "failures get handled, the rest must surface.",
             "Never swallow all errors."),
            ("Two writes must succeed or fail together, but no "
             "transaction wraps them. Fix?",
             "def transfer(from, to, amount)\n"
             "  debit(from, amount)\n  credit(to, amount) # may raise\n"
             "end",
             "Wrap both writes in a database transaction so a failure "
             "rolls the debit back",
             ["Rescue and ignore credit failures",
              "Credit first, then debit",
              "Add a sleep between the writes"],
             "Atomicity is the service's job: partial transfers "
             "corrupt balances.",
             "Transaction around both writes."),
            ("The service reaches for a global current user. Problem "
             "and fix?",
             "class PublishPost\n  def call(post)\n"
             "    post.author = $current_user\n    post.save\n  end\nend",
             "Hidden dependency; pass the user in explicitly: "
             "call(post, author: user)",
             ["Globals are faster; keep it",
              "Rename the global to a constant",
              "Set the global inside the service"],
             "Explicit inputs make the service testable and its "
             "contract honest; globals couple it to request state.",
             "Pass dependencies explicitly."),
            ("The service parses raw controller params itself. Better "
             "design?",
             "class CreateOrder\n  def call(params)\n"
             "    items = params[:order][:items_attributes]\n"
             "    # ... business logic on form-shaped data\n  end\nend",
             "Accept plain domain inputs (items:, customer:) and let "
             "the controller translate params",
             ["Pass the whole request object instead",
              "Move params parsing into the model",
              "Read params from a global"],
             "Services should speak domain language, not HTTP form "
             "shapes, so jobs and APIs can reuse them.",
             "Domain inputs, not params."),
        ])
        mc("service-choices2", [
            ("A payment service may be retried by the job system. It "
             "should accept…",
             "An idempotency key so retries do not double-charge",
             ["A longer timeout only",
              "The customer's password for re-auth",
              "No arguments, reading global state"],
             "Idempotency keys make at-least-once delivery safe for "
             "money-moving operations.",
             "Retries need idempotency."),
            ("Where should the transaction boundary usually live?",
             "In the service orchestrating the use case",
             ["In each model callback",
              "In the view template",
              "Nowhere; the database guesses"],
             "The use-case service knows which writes form one atomic "
             "unit.",
             "Service owns the transaction."),
            ("A service named ProcessData does five unrelated things. "
             "The smell is…",
             "Vague naming hiding low cohesion; split by use case "
             "(ImportUsers, SendDigest, ...)",
             ["The name is too short",
              "Services must be modules",
              "It needs more arguments"],
             "Verb-noun names per use case keep services focused and "
             "discoverable.",
             "One use case per service."),
            ("Dependencies should point from the service toward…",
             "Abstractions it is given (repositories, gateways), not "
             "concrete infrastructure it builds itself",
             ["Global singletons it mutates",
              "The controller that called it",
              "Environment variables read mid-method"],
             "Injected abstractions keep the domain testable and "
             "infrastructure replaceable.",
             "Depend on given abstractions."),
        ])
        tf("service-truths2", [
            ("Service objects are a built-in Rails feature with a "
             "generator.", False,
             "They are a plain Ruby pattern (POROs); Rails neither "
             "requires nor scaffolds them.",
             "Pattern, not framework feature."),
            ("Keyword-argument injection lets tests substitute fakes "
             "without stubbing constants.", True,
             "Passing mailer: FakeMailer.new in tests is explicit and "
             "local.",
             "Inject fakes via keywords."),
            ("Dependency injection requires a DI container framework.",
             False,
             "Constructor arguments are injection; containers are "
             "optional wiring helpers.",
             "Arguments are injection."),
            ("Expected validation failures are often modelled as "
             "result values rather than exceptions.", True,
             "Results keep control flow explicit for failures users "
             "routinely cause.",
             "Results for expected failures."),
        ])
    elif pos == 14:  # L15 testing, mocking & Bundler
        out("rspec-expectation-output", [
            ("An eq expectation checks exact equality. What is printed?",
             "actual = 2 + 3\nputs(actual == 5 ? 'pass' : 'fail') "
             "# expect(actual).to eq(5)",
             "pass", ["fail", "5", "Error"],
             "eq compares with ==, so type matters: 5 does not equal "
             "'5'.",
             "eq is exact."),
            ("An include matcher checks membership. What is printed?",
             "tags = %w[ruby rails]\n"
             "puts(tags.include?('rails') ? 'pass' : 'fail')",
             "pass", ["fail", "rails", "Error"],
             "include asserts membership without demanding the whole "
             "collection match.",
             "include checks membership."),
            ("A change matcher measures before and after. What is "
             "printed?",
             "count = 3\nbefore = count\ncount += 1\n"
             "puts count - before # expect { }.to change { count }.by(1)",
             "1", ["3", "4", "0"],
             "The change matcher evaluates the probe before and after "
             "the block and compares the delta.",
             "Change measures the delta."),
            ("A raise_error expectation captures the exception class. "
             "What is printed?",
             "begin\n  raise ArgumentError, 'bad'\n"
             "rescue ArgumentError => e\n  puts e.class\nend",
             "ArgumentError", ["bad", "StandardError", "Error"],
             "expect { }.to raise_error(ArgumentError) passes only "
             "when that class (or subclass) is raised.",
             "Match the exception class."),
        ])
        out("minitest-assertion-output", [
            ("assert_equal compares expected with actual. What is "
             "printed?",
             "expected = 'Mina'\nactual = 'Mi' + 'na'\n"
             "puts(expected == actual ? 'pass' : 'fail')",
             "pass", ["fail", "Mina", "Error"],
             "assert_equal(expected, actual) uses == and prints a "
             "diff on failure.",
             "Expected first in Minitest too."),
            ("assert_includes checks a collection. What is printed?",
             "roles = %i[admin editor]\n"
             "puts(roles.include?(:editor) ? 'pass' : 'fail')",
             "pass", ["fail", "editor", "Error"],
             "assert_includes(collection, item) reads better than "
             "assert collection.include?(item).",
             "assert_includes for membership."),
            ("assert_nil distinguishes nil from false. What is "
             "printed?",
             "value = nil\nputs(value.nil? ? 'pass' : 'fail') "
             "# assert_nil value",
             "pass", ["fail", "false", "Error"],
             "assert_nil fails for false, catching methods that return "
             "the wrong falsy value.",
             "nil is not false."),
            ("assert_raises verifies the exception type. What is "
             "printed?",
             "begin\n  Integer('abc')\nrescue ArgumentError\n"
             "  puts 'pass'\nend",
             "pass", ["fail", "0", "Error"],
             "Integer('abc') raises ArgumentError, which "
             "assert_raises(ArgumentError) expects.",
             "Strict conversion raises."),
        ])
        out("bundler-version-output", [
            ("Gem versions compare numerically, not as strings. What "
             "is printed?",
             "puts Gem::Version.new('1.10') > Gem::Version.new('1.9')",
             "true", ["false", "Error", "1.10"],
             "Version segments compare as integers, so 10 beats 9 — "
             "string comparison would get this wrong.",
             "Segments, not strings."),
            ("A pessimistic constraint allows patch-level updates. "
             "What is printed?",
             "req = Gem::Requirement.new('~> 2.3')\n"
             "puts req.satisfied_by?(Gem::Version.new('2.9'))",
             "true", ["false", "Error", "2.9"],
             "~> 2.3 means >= 2.3 and < 3.0, so 2.9 satisfies it.",
             "~> bumps the last segment."),
            ("The same constraint rejects the next major. What is "
             "printed?",
             "req = Gem::Requirement.new('~> 2.3')\n"
             "puts req.satisfied_by?(Gem::Version.new('3.0'))",
             "false", ["true", "Error", "3.0"],
             "3.0 crosses the pessimistic upper bound, protecting "
             "against breaking major releases.",
             "Major bump excluded."),
            ("The lockfile pins exact resolved versions. What is "
             "printed?",
             "lock = ['rails (7.1.3)', 'puma (6.4.2)']\n"
             "puts lock.size",
             "2", ["7", "Error", "rails"],
             "Gemfile.lock records the full resolved set so every "
             "machine installs identical gems.",
             "Lockfile pins everything."),
        ])
        bug("fix-testing-bugs2", [
            ("The spec stubs a private method of the subject. Better "
             "approach?",
             "allow(order).to receive(:calculate_tax).and_return(10)\n"
             "expect(order.total).to eq(110)",
             "Test through the public interface with real inputs (or "
             "inject the tax calculator) instead of stubbing internals",
             ["Make calculate_tax public just for the test",
              "Stub more private methods",
              "Delete the expectation"],
             "Stubbing internals couples tests to implementation and "
             "breaks on refactors that preserve behaviour.",
             "Test behaviour, not internals."),
            ("let is lazy, so the record never gets created. Fix?",
             "let(:user) { User.create!(name: 'Mina') }\n"
             "it 'lists users' do\n  get :index\n"
             "  expect(response.body).to include('Mina')\nend",
             "Use let! to create it before the example, or reference "
             "user explicitly in the example",
             ["Rename let to let_lazy",
              "Add sleep before the request",
              "Create the user in a comment"],
             "let only runs when referenced; let! forces creation in "
             "a before hook.",
             "let! forces creation."),
            ("A unit spec builds full database factories for a pure "
             "calculation. Faster approach?",
             "invoice = create(:invoice, :with_items, :with_customer)\n"
             "expect(invoice.tax).to eq(20) # tax is pure arithmetic",
             "Use build_stubbed or plain objects so the spec skips the "
             "database entirely",
             ["Add more factory traits",
              "Run the spec in parallel only",
              "Cache the factory in a global"],
             "Persisting associations to test arithmetic makes suites "
             "slow and brittle; stubbed builds stay in memory.",
             "build_stubbed skips the DB."),
            ("The change expectation uses the wrong syntax and never "
             "observes the block. Fix?",
             "expect(User.count).to change { User.count }.by(1)\n"
             "create_user",
             "Wrap the action: expect { create_user }.to "
             "change { User.count }.by(1)",
             ["Move create_user into a comment",
              "Use eq instead of change",
              "Count users twice manually"],
             "The change matcher needs a block to execute between its "
             "before/after probes.",
             "Action goes in the block."),
        ])
        mc("testing-toolbox-choices", [
            ("A failure appears only with a certain test order. You "
             "reproduce it with…",
             "The printed --seed value to replay the same order",
             ["Running the suite once more and hoping",
              "Deleting the failing spec",
              "Alphabetising file names"],
             "RSpec prints the seed; rerunning with it reproduces the "
             "exact ordering for debugging.",
             "Seed replays the order."),
            ("Finding which spec pollutes global state is automated "
             "by…",
             "rspec --bisect to minimise the failing set",
             ["Reading every spec file manually",
              "Disabling random order permanently",
              "Adding retries to all specs"],
             "--bisect narrows order-dependent failures to the "
             "smallest reproducing subset.",
             "--bisect minimises failures."),
            ("Recording real HTTP interactions for replay in tests is "
             "done with…",
             "VCR cassettes around the external call",
             ["Live calls in CI",
              "Copy-pasting JSON into every spec",
              "Disabling the network and skipping"],
             "VCR records once and replays deterministically, keeping "
             "suites fast and offline.",
             "VCR records and replays."),
            ("Line coverage of the Ruby suite is typically measured "
             "by…",
             "SimpleCov started before the app loads",
             ["The Ruby profiler alone",
              "Bundler's audit command",
              "Counting test files"],
             "SimpleCov uses Coverage stdlib; it must start before "
             "application code loads to count those lines.",
             "SimpleCov before app load."),
        ])
        tf("testing-truths2", [
            ("RSpec let is evaluated lazily on first reference in each "
             "example.", True,
             "And memoised within that example; let! forces it in a "
             "before hook.",
             "Lazy and memoised."),
            ("Factories and fixtures are the same thing.", False,
             "Fixtures are static YAML rows; factories build objects "
             "programmatically per test.",
             "Static rows versus builders."),
            ("bundle exec ensures gems come from the Gemfile.lock "
             "set.", True,
             "It restricts activation to the locked bundle, avoiding "
             "system-gem surprises.",
             "Locked set only."),
            ("A verifying double fails when stubbing a method the "
             "real class lacks.", True,
             "instance_double checks the interface, catching drift "
             "between fakes and reality.",
             "Verifying doubles check methods."),
        ])
    else:  # L16 performance, frozen strings & concurrency
        out("lazy-enumerator-output", [
            ("An infinite range is mapped lazily and truncated. What "
             "is printed?",
             "p (1..).lazy.map { |n| n * n }.first(3)",
             "[1, 4, 9]", ["[1, 2, 3]", "Error", "[4, 9, 16]"],
             "Lazy evaluation computes only the three squares "
             "requested from the endless range.",
             "Lazy computes on demand."),
            ("Filtering lazily stops as soon as enough matches exist. "
             "What is printed?",
             "p (1..100).lazy.select(&:even?).first(3)",
             "[2, 4, 6]", ["[1, 3, 5]", "[2, 4, 6, 8]", "Error"],
             "select stays lazy, so scanning stops after the third "
             "even number instead of building all fifty.",
             "Stop when satisfied."),
            ("Slices stream through a lazy chain. What is printed?",
             "p [1, 2, 3, 4, 5].lazy.each_slice(2).first(2)",
             "[[1, 2], [3, 4]]", ["[[1, 2, 3]]", "[1, 2]", "Error"],
             "each_slice yields chunks on demand; only two slices are "
             "materialised.",
             "Chunks on demand."),
            ("Indexes ride along without an intermediate array. What "
             "is printed?",
             "p %w[a b].lazy.with_index.map { |w, i| \"#{i}:#{w}\" }"
             ".force",
             '["0:a", "1:b"]', ['["a:0", "b:1"]', '["a", "b"]',
              "Error"],
             "with_index composes lazily; force materialises the "
             "final array.",
             "force materialises."),
        ])
        out("frozen-string-output", [
            ("A frozen literal reports its state. What is printed?",
             "s = 'hello'.freeze\nputs s.frozen?",
             "true", ["false", "hello", "Error"],
             "freeze makes the string immutable; mutation attempts "
             "raise FrozenError.",
             "Frozen means immutable."),
            ("Unary plus thaws a frozen literal for building. What is "
             "printed?",
             "# frozen_string_literal: true\ns = +'hi'\ns << ' there'\n"
             "puts s",
             "hi there", ["hi", "FrozenError", "Error"],
             "+'hi' returns a mutable copy, the idiom for buffers "
             "under frozen_string_literal.",
             "+@ thaws a copy."),
            ("Duplicating a frozen string gives a mutable copy. What "
             "is printed?",
             "s = 'abc'.freeze\nt = s.dup\nt << 'd'\nputs t",
             "abcd", ["abc", "FrozenError", "Error"],
             "dup copies without the frozen flag (clone keeps it), "
             "so appending works on the copy.",
             "dup thaws, clone keeps frozen."),
            ("Symbols are inherently immutable identifiers. What is "
             "printed?",
             "puts :status.frozen?",
             "true", ["false", "status", "Error"],
             "Symbols are always frozen; frozen_string_literal only "
             "affects string literals.",
             "Symbols are born frozen."),
        ])
        out("concurrency-output", [
            ("A thread's return value is collected with value. What "
             "is printed?",
             "t = Thread.new { 40 + 2 }\nputs t.value",
             "42", ["nil", "Error", "40"],
             "Thread#value joins the thread and returns its block's "
             "result, re-raising any exception.",
             "value joins and returns."),
            ("A Queue hands work between threads safely. What is "
             "printed?",
             "q = Queue.new\nq << 'job'\nputs q.pop",
             "job", ["nil", "Error", "1"],
             "Queue is a thread-safe FIFO; pop blocks until an item "
             "is available.",
             "Queue is thread-safe FIFO."),
            ("A Mutex serialises counter updates. What is printed?",
             "mutex = Mutex.new\ncount = 0\n"
             "3.times { mutex.synchronize { count += 1 } }\n"
             "puts count",
             "3", ["0", "1", "Error"],
             "synchronize holds the lock for the block, preventing "
             "lost updates between threads.",
             "synchronize guards the section."),
            ("A Fiber yields values one resume at a time. What is "
             "printed?",
             "fiber = Fiber.new do\n  Fiber.yield 'first'\n"
             "  'second'\nend\nputs fiber.resume\nputs fiber.resume",
             "first\nsecond", ["second\nfirst", "first", "Error"],
             "Each resume runs until the next yield or completion, "
             "giving cooperative, deterministic sequencing.",
             "Resume until yield."),
        ])
        bug("fix-perf-bugs2", [
            ("Membership checks inside a loop make this quadratic. "
             "Fix?",
             "seen = []\nitems.each do |item|\n"
             "  seen << item unless seen.include?(item)\nend",
             "Use a Set (or Hash) for O(1) membership instead of "
             "Array#include? scans",
             ["Sort seen after every insert",
              "Call uniq inside the loop",
              "Freeze the array"],
             "Array#include? is linear, so the loop is O(n^2); a Set "
             "keeps deduplication linear overall.",
             "Set for membership."),
            ("String building copies the prefix every iteration. "
             "Fix?",
             "out = ''\nrows.each { |row| out += row.to_s + \"\\n\" }",
             "Append with << into a mutable buffer (or collect parts "
             "and join)",
             ["Freeze out before the loop",
              "Use += with longer strings",
              "Interpolate the whole array"],
             "+= allocates a new string each time; << appends in "
             "place, and join builds once.",
             "<< appends, += copies."),
            ("All records load just to sum one column. Best fix?",
             "total = Order.all.map(&:amount).sum",
             "Aggregate in the database (Order.sum(:amount)) or pluck "
             "only the column",
             ["Cache Order.all in a global",
              "Use each instead of map",
              "Freeze the records"],
             "SQL aggregation avoids instantiating every model to "
             "add numbers.",
             "Sum in SQL."),
            ("A regex is recompiled for every line. Fix?",
             "lines.each do |line|\n"
             "  pattern = Regexp.new('^ERROR')\n"
             "  report(line) if line.match?(pattern)\nend",
             "Hoist the literal regex outside the loop so it compiles "
             "once",
             ["Use a longer pattern",
              "Match with include? on the pattern string",
              "Rescue RegexpError per line"],
             "Literal regexes are compiled once; building Regexp "
             "objects in a hot loop wastes allocations.",
             "Compile once, reuse."),
        ])
        mc("perf-choices2", [
            ("Enabling Ruby's YJIT primarily speeds up…",
             "CPU-bound Ruby code via just-in-time compilation",
             ["Database query execution",
              "Network latency",
              "Disk I/O throughput"],
             "YJIT compiles hot Ruby methods to machine code; I/O "
             "waits are unaffected.",
             "YJIT targets CPU-bound Ruby."),
            ("Finding which methods allocate the most objects is done "
             "with…",
             "Allocation profiling (memory_profiler / ObjectSpace "
             "tracing)",
             ["The test suite's coverage report",
              "bundle audit",
              "Counting lines of code"],
             "Allocation profiles attribute objects to call sites so "
             "GC pressure can be cut at the source.",
             "Profile allocations by site."),
            ("Comparing two implementations' speed reliably uses…",
             "benchmark-ips with warmup and iterations-per-second",
             ["One Time.now measurement each",
              "Whichever code is shorter",
              "Production vibes"],
             "IPS benchmarking warms up and repeats, reducing noise "
             "versus single timings.",
             "Warm up, repeat, compare IPS."),
            ("A background job processes a huge CSV. Memory-safe "
             "approach?",
             "Stream row by row (CSV.foreach) instead of CSV.read "
             "loading everything",
             ["Read the file twice to be sure",
              "Convert it to JSON first",
              "Raise the memory limit indefinitely"],
             "Streaming keeps memory flat regardless of file size.",
             "Stream, don't slurp."),
        ])
        tf("perf-truths2", [
            ("frozen_string_literal makes string literals immutable "
             "in that file.", True,
             "It deduplicates literals and raises FrozenError on "
             "mutation, cutting allocations.",
             "Magic comment freezes literals."),
            ("A lazy enumerator computes every element up front.",
             False,
             "It computes on demand, which is why infinite ranges "
             "work with first(n).",
             "Lazy means on demand."),
            ("Mutex#synchronize releases the lock even if the block "
             "raises.", True,
             "It uses ensure internally, so exceptions cannot leave "
             "the mutex locked forever.",
             "Lock released via ensure."),
            ("Ractors can freely share mutable objects between "
             "themselves.", False,
             "Only shareable (frozen) objects cross Ractor "
             "boundaries; mutable state stays isolated.",
             "Only shareables cross."),
        ])
