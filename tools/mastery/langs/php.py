"""PHP mastery bank: parametric, hand-simulated snippets (no PHP runtime).

Semantics used are well-established PHP 8 behaviour. Loose comparisons are
restricted to stable cases (0=="0", 1=="1", null==false, ""==false); no
version-sensitive string/int comparisons. echo true -> "1", false/null -> "".
"""

COURSE_ID = "php"
PREFIX = "php"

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


def build(bank, lessons):
    L = [lid for lid, _ in lessons]
    for pos, lesson in enumerate(L):
        _LESSONS[pos](bank, lesson, pos)
        if pos >= 13:
            _late_diversity(bank, lesson, pos)


# ---------------------------------------------------------------- L1 echo
def l1(bank, lesson, pos):
    greetings = ["Welcome", "Hello", "Good morning", "Hi there", "Greetings",
                 "Welcome back", "Hey", "Good evening", "Salutations"]
    for i, g in enumerate(greetings):
        name, city = NAMES[i], CITIES[i]
        bank.output(lesson, "echo-text",
                    f'<?php echo "{g}, {name} from {city}!";',
                    f"{g}, {name} from {city}!",
                    sd(f"{g}, {name} from {city}!",
                       f"{g} {name} from {city}", f'"{g}, {name} from {city}!"',
                       f"{g}, {city} from {name}!"),
                    "echo writes the string exactly as given, without quotes.",
                    "Read the quoted text literally.", diff(pos, i))
    arith = [(7, 5, "+"), (12, 4, "-"), (6, 3, "*"), (20, 4, "/"),
             (17, 5, "%"), (9, 8, "+"), (15, 6, "-"), (4, 7, "*"),
             (18, 3, "/")]
    for i, (a, b, op) in enumerate(arith):
        val = {"+" : a + b, "-": a - b, "*": a * b,
               "/": a // b, "%": a % b}[op]
        bank.output(lesson, "echo-arithmetic",
                    f"<?php echo {a} {op} {b};", val, nd(val),
                    f"PHP evaluates {a} {op} {b} = {val} and echo prints it.",
                    "Compute the expression before printing.", diff(pos, i))
    pairs = [("Score", 42), ("Level", 7), ("Coins", 130), ("Lives", 3),
             ("Streak", 12), ("Points", 980), ("Badges", 5), ("Rank", 2),
             ("XP", 450)]
    for i, (label, n) in enumerate(pairs):
        bank.output(lesson, "echo-multiple-args",
                    f'<?php echo "{label}: ", {n}, "!";',
                    f"{label}: {n}!",
                    sd(f"{label}: {n}!", f"{label}: {n}", f"{label}{n}!",
                       f"{n}: {label}!"),
                    "echo accepts comma-separated arguments and prints each "
                    "in order with nothing added between them.",
                    "Join the three arguments directly.", diff(pos, i))
    words = [("Sanad", "Lingo"), ("web", "site"), ("data", "base"),
             ("back", "end"), ("user", "name"), ("pass", "word"),
             ("news", "letter"), ("check", "out"), ("home", "page")]
    for i, (a, b) in enumerate(words):
        bank.output(lesson, "echo-concat",
                    f'<?php echo "{a}" . "-" . "{b}";', f"{a}-{b}",
                    sd(f"{a}-{b}", f"{a}{b}", f"{a} - {b}", f"{b}-{a}"),
                    "The . operator concatenates strings; here a hyphen is "
                    "joined between the two words.",
                    "Dots join strings end to end.", diff(pos, i))
    bool_cases = [("true", "1"), ("false", ""), ("null", ""), ("1 > 0", "1"),
                  ("2 < 1", ""), ("3 === 3", "1"), ("'a' === 'b'", ""),
                  ("!false", "1"), ("!true", "")]
    for i, (expr, out) in enumerate(bool_cases):
        bank.output(lesson, "echo-bool-null",
                    f'<?php echo "[{expr}]"; echo {expr}; echo "]";'
                    if False else f'<?php echo "["; echo {expr}; echo "]";',
                    f"[{out}]",
                    sd(f"[{out}]", "[true]" if out == "1" else "[false]",
                       "[] " if out else "[0]", "[null]"),
                    "echo converts true to \"1\" and false/null to an empty "
                    "string, so only the brackets (and maybe 1) appear.",
                    "Remember echo's conversion of booleans and null.",
                    diff(pos, i))
    esc = [(r'echo "Line1\nLine2";', "Line1\nLine2"),
           (r'echo "Tab\there";', "Tab\there"),
           (r"echo 'It\'s ready';", "It's ready"),
           (r'echo "She said \"hi\"";', 'She said "hi"'),
           (r'echo "Path: C:\\tmp";', r"Path: C:\tmp"),
           (r"echo 'Cost: \$5';", r"Cost: \$5"),
           (r'echo "A\nB\nC";', "A\nB\nC"),
           (r'echo "100%";', "100%"),
           (r"echo 'a\\b';", r"a\b")]
    for i, (code, out) in enumerate(esc):
        bank.output(lesson, "echo-escapes", f"<?php {code}", out,
                    sd(out, out.replace("\n", "\\n"), out + "\n", "Error"),
                    "Escape sequences are interpreted in double quotes; in "
                    "single quotes only \\\\ and \\' are special.",
                    "Check which quote style is used.", diff(pos, i))
    mc_rows = [
        ("Which statement correctly prints Hello in PHP?",
         'echo "Hello";', ['print_line "Hello";', 'console.log("Hello");',
                           'System.out.println("Hello");'],
         "echo is PHP's output language construct.", "It is not a function call from another language."),
        ("Which is true about echo versus print in PHP?",
         "echo can take multiple comma-separated arguments; print takes one and returns 1",
         ["print can take multiple arguments; echo returns 1",
          "echo and print are identical in every way",
          "print is a function that returns the printed string"],
         "echo accepts multiple arguments and has no return value; print "
         "takes one argument and returns 1.", "Think about arguments and return value."),
        ("What does echo output for the boolean true?",
         "1", ["true", "TRUE", "yes"],
         "echo converts true to the string \"1\".", "Booleans are converted when echoed."),
        ("What does echo output for false or null?",
         "An empty string (nothing)", ["0", "false", "null"],
         "false and null both convert to an empty string when echoed.",
         "Neither prints its name."),
        ("Which tag starts a PHP code block?",
         "<?php", ["<php>", "<?", "<script php>"],
         "PHP code begins with <?php. The short <? tag is discouraged and "
         "may be disabled.", "Look for the full opening tag."),
        ("In a file containing only PHP code, what is the recommended practice for the closing ?> tag?",
         "Omit it to avoid accidental whitespace output",
         ["Always include it twice", "Replace it with </php>",
          "Put it before the opening tag"],
         "Omitting ?> in pure-PHP files prevents stray whitespace being sent "
         "to the browser.", "Trailing whitespace can break headers."),
        ("Which echo statement is valid?",
         'echo "a", "b";', ['echo("a", "b");', 'echo "a" "b";',
                            'echo -> "ab";'],
         "Multiple arguments need commas and no parentheses around the list.",
         "Parentheses only wrap a single expression."),
        ("What separates PHP statements?",
         "A semicolon", ["A comma", "A colon", "A newline only"],
         "Statements end with semicolons; newlines are just whitespace.",
         "Think of the end of an echo line."),
        ("Which function dumps a value with its type for debugging?",
         "var_dump()", ["echo_type()", "print_type()", "show()"],
         "var_dump shows type and value, unlike echo which converts to string.",
         "It is the classic PHP debug helper."),
    ]
    bank.facts(lesson, "echo-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    syntax_rows = []
    for i, name in enumerate(NAMES[:9]):
        syntax_rows.append((
            f"Which code prints exactly: Welcome, {name}",
            f'echo "Welcome, {name}";',
            [f'echo Welcome, {name};', f'print_line("Welcome, {name}")',
             f'echo "Welcome, {name}"'],
            "The text must be a quoted string and the statement needs a "
            "semicolon.", "Check quotes and the semicolon.", diff(pos, i)))
    bank.facts(lesson, "echo-syntax-choice", syntax_rows)
    scenario_rows = [
        ("You need to output a label, a number, and a unit in one statement with no extra spaces. Best choice?",
         'echo "Total: ", $total, " USD";',
         ['echo "Total: " $total " USD";', 'echo("Total: ", $total, " USD");',
          'print "Total: ", $total, " USD";'],
         "echo with comma arguments prints each piece in order.",
         "Only echo accepts the comma list.", 2),
        ("A page shows 'headers already sent' after you added a closing ?> followed by a blank line in a pure-PHP file. Best fix?",
         "Remove the closing ?> tag",
         ["Add more blank lines", "Wrap output in quotes",
          "Rename the file to .html"],
         "Whitespace after ?> is output, which can break header() calls.",
         "The stray output comes after the closing tag.", 2),
        ("You want to inspect whether a value is the string \"5\" or the integer 5 while debugging. Best tool?",
         "var_dump($value)",
         ["echo $value", "print $value", "echo (string) $value"],
         "var_dump reveals type; echo converts both to \"5\".",
         "You need type information.", 1),
        ("Which approach prints a multi-line banner most readably?",
         "A heredoc or echo with \\n inside double quotes",
         ["echo with \\n inside single quotes expecting newlines",
          "One echo per character", "print_r on a string"],
         "Double-quoted \\n becomes a newline; single-quoted \\n stays literal.",
         "Quote style decides escape handling.", 2),
        ("A template mixes HTML and PHP. How do you print a variable inside HTML cleanly?",
         "<?= $name ?>",
         ["<?php $name ?>", "<echo $name>", "{{ $name }} in plain PHP"],
         "The short echo tag <?= ... ?> prints an expression.",
         "It is echo's short form.", 1),
        ("You echo user-supplied text into an HTML page. What must you do first?",
         "Escape it with htmlspecialchars()",
         ["Nothing; echo escapes automatically", "Convert it to uppercase",
          "Wrap it in single quotes"],
         "echo does not escape HTML; htmlspecialchars prevents XSS.",
         "Think about script injection.", 2),
        ("Which prints nothing visible?",
         "echo false;", ["echo true;", 'echo "0";', "echo 0;"],
         "false converts to an empty string; \"0\" and 0 print as 0.",
         "Only one converts to empty.", 1),
        ("You need output with no trailing newline added. Which is correct?",
         "echo adds no newline unless you include one",
         ["echo always adds a newline", "Only print avoids newlines",
          "You must call trim() after echo"],
         "Neither echo nor print adds a newline automatically.",
         "Newlines come from your string.", 1),
        ("Which is a language construct rather than a function?",
         "echo", ["strlen()", "count()", "array_map()"],
         "echo is a language construct, so parentheses are optional.",
         "It does not need call syntax.", 2),
    ]
    bank.scenarios(lesson, "echo-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenario_rows)])
    truths = [
        ("echo can output multiple comma-separated arguments.", True,
         "echo \"a\", \"b\"; prints ab.", "Recall the comma form."),
        ("echo adds a newline after its output automatically.", False,
         "echo prints exactly what it is given.", "Newlines must be in the string."),
        ("echo true; prints 1.", True,
         "true converts to \"1\".", "Boolean conversion."),
        ("echo false; prints the word false.", False,
         "false converts to an empty string.", "Nothing visible is printed."),
        ("Parentheses are required around echo's argument.", False,
         "echo is a construct; echo \"hi\"; is normal.", "It is not a function."),
        ("In single quotes, \\n is printed as two characters: backslash and n.", True,
         "Single quotes only escape \\\\ and \\'.", "Check quote style."),
        ("print returns the value 1.", True,
         "print always returns 1.", "Unlike echo, it has a return value."),
        ("A semicolon is optional between two echo statements on separate lines.", False,
         "Statements must be separated by semicolons.", "Newlines do not separate statements."),
        ("<?= $x ?> is equivalent to <?php echo $x; ?>.", True,
         "The short echo tag prints an expression.", "It is built for templates."),
    ]
    bank.truths(lesson, "echo-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ('echo "Hello"', "Add a semicolon after the string",
         ["Remove the quotes", "Replace echo with print_line", "Add a comma"],
         "The statement is missing its terminating semicolon.",
         "Look at the end of the line."),
        ("echo Hello;", 'Quote the text: echo "Hello";',
         ["Add a dollar sign before Hello only", "Use echo -> Hello;",
          "Capitalise Echo and keep the rest"],
         "Bare words are treated as constants, not strings; text needs quotes.",
         "Strings need quotes."),
        ('echo("a", "b");', 'Remove parentheses: echo "a", "b";',
         ["Add a third argument", "Replace commas with dots inside parentheses",
          "Rename echo to print"],
         "echo with multiple arguments cannot be wrapped in parentheses.",
         "The comma list conflicts with parentheses."),
        (r"echo 'Line1\nLine2';", 'Use double quotes so \\n becomes a newline',
         ["Add more backslashes in single quotes", "Replace echo with var_dump",
          "Remove the semicolon"],
         "Single quotes do not interpret \\n.",
         "Escape handling depends on quotes."),
        ('echo "It\'s fine";', "No bug: the escaped quote is valid, but plain It's inside double quotes also works",
         ["Remove echo", "The semicolon must be inside the string",
          "Single quotes are required around the whole string"],
         "Actually this code runs; the apostrophe needs no escaping inside "
         "double quotes.", "Check whether anything is truly broken."),
        ("<?php echo \"Hi\"; ?>\n\n// config file, headers fail later",
         "Remove the closing tag and trailing blank lines",
         ["Add another closing tag", "Echo the headers instead",
          "Rename echo to print"],
         "Whitespace after ?> is sent as output and can break headers.",
         "Output before headers is the problem."),
        ('echo $name', "Add a semicolon: echo $name;",
         ["Remove the dollar sign", "Wrap $name in quotes to print its value",
          "Replace echo with return"],
         "The statement lacks a semicolon; quoting would print the literal text.",
         "Check statement termination."),
        ('echo "Total: " $total;', 'Join with . or a comma: echo "Total: " . $total;',
         ["Remove $total", "Put $total before echo", "Add parentheses only"],
         "Two expressions side by side need concatenation or echo's comma form.",
         "Something must join the pieces."),
        ('Echo "Hi";', "No bug: PHP keywords are case-insensitive, though lowercase echo is convention",
         ["Echo must be ECHO", "Keywords must match the file name",
          "Add parentheses to fix case"],
         "PHP keywords and function names are case-insensitive.",
         "Case is style here, not correctness."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "echo-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}" if not code.startswith("<?php") else code,
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------------------- L2 variables
def l2(bank, lesson, pos):
    data = [(8, 5), (12, 7), (20, 6), (9, 9), (15, 4), (30, 11), (7, 13),
            (25, 10), (18, 8)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-assign-arith",
                    f"<?php $score = {a}; $bonus = {b}; "
                    f"echo $score + $bonus;", a + b, nd(a + b),
                    f"$score holds {a} and $bonus holds {b}; their sum is {a+b}.",
                    "Substitute each variable's value.", diff(pos, i))
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "var-reassign",
                    f"<?php $level = {a}; $level = $level + {b}; echo $level;",
                    a + b, nd(a + b, (b, -b, 1)),
                    "Reassignment replaces the old value using its previous "
                    f"value: {a} + {b} = {a+b}.",
                    "The right side uses the old value first.", diff(pos, i))
    ops = [("+=", 5), ("-=", 3), ("*=", 2), ("/=", 2), ("%=", 4),
           ("+=", 10), ("-=", 7), ("*=", 3), (".=", None)]
    starts = [10, 20, 6, 24, 17, 5, 30, 4, None]
    for i, ((op, n), s) in enumerate(zip(ops, starts)):
        if op == ".=":
            code = f'<?php $msg = "Hi"; $msg .= ", {NAMES[i]}"; echo $msg;'
            out = f"Hi, {NAMES[i]}"
            distr = sd(out, "Hi", f"Hi{NAMES[i]}", f"{NAMES[i]}, Hi")
            expl = ".= appends the right string to the variable."
        else:
            val = {"+=": s + n, "-=": s - n, "*=": s * n,
                   "/=": s // n, "%=": s % n}[op]
            code = f"<?php $x = {s}; $x {op} {n}; echo $x;"
            out, distr = val, nd(val)
            expl = f"$x {op} {n} is shorthand for $x = $x {op[0]} {n}, giving {val}."
        bank.output(lesson, "var-compound", code, out, distr, expl,
                    "Expand the compound operator.", diff(pos, i))
    inc = [(5, "++$x"), (5, "$x++"), (9, "--$x"), (9, "$x--"), (0, "++$x"),
           (12, "$x++"), (3, "--$x"), (7, "$x--"), (20, "++$x")]
    for i, (s, expr) in enumerate(inc):
        delta = 1 if "++" in expr else -1
        shown = s + delta if expr[0] in "+-" else s
        bank.output(lesson, "var-inc-dec",
                    f"<?php $x = {s}; echo {expr}; echo \"|\"; echo $x;",
                    f"{shown}|{s + delta}",
                    sd(f"{shown}|{s+delta}", f"{s+delta}|{s+delta}",
                       f"{s}|{s}", f"{shown}|{s}"),
                    "Prefix ++/-- changes then yields the new value; postfix "
                    "yields the old value then changes it.",
                    "Note whether the operator comes before or after $x.",
                    diff(pos, i))
    types = [("42", "integer"), ("4.5", "double"), ('"hello"', "string"),
             ("true", "boolean"), ("[1, 2]", "array"), ("null", "NULL"),
             ("0", "integer"), ("'7'", "string"), ("3.0", "double")]
    for i, (lit, typ) in enumerate(types):
        bank.output(lesson, "var-gettype",
                    f"<?php $value = {lit}; echo gettype($value);", typ,
                    sd(typ, "int" if typ == "integer" else "integer",
                       "float" if typ == "double" else "double",
                       "bool" if typ == "boolean" else "boolean"),
                    f"gettype reports {typ} for {lit} (note PHP's legacy names "
                    "integer/double/boolean).",
                    "Recall gettype's exact return strings.", diff(pos, i))
    swap = [(3, 9), (10, 2), (7, 7), (1, 100), (45, 12), (8, 8), (6, 14),
            (99, 1), (20, 30)]
    for i, (a, b) in enumerate(swap):
        bank.output(lesson, "var-swap-temp",
                    f"<?php $a = {a}; $b = {b}; $tmp = $a; $a = $b; $b = $tmp; "
                    f'echo "$a,$b";', f"{b},{a}",
                    sd(f"{b},{a}", f"{a},{b}", f"{b},{b}", f"{a},{a}"),
                    "The temporary variable preserves $a's original value so "
                    "the two values swap.",
                    "Track each assignment in order.", diff(pos, i))
    mc_rows = [
        ("Which is a valid PHP variable name?", "$user_name",
         ["user_name", "$2user", "$user-name"],
         "Variables start with $ followed by a letter or underscore; hyphens "
         "are minus signs.", "Check the first character after $."),
        ("Are PHP variable names case-sensitive?",
         "Yes: $score and $Score are different variables",
         ["No: PHP folds variable names to lowercase",
          "Only inside functions", "Only for strings"],
         "Variable names are case-sensitive, unlike keywords/function names.",
         "Contrast with echo/Echo."),
        ("What does isset($x) return when $x = null?",
         "false", ["true", "null", "An error"],
         "isset returns false for null or undefined variables.",
         "isset means set and not null."),
        ("What does empty($x) return when $x = \"0\"?",
         "true", ["false", "null", "An error"],
         "The string \"0\" is considered empty in PHP, a famous gotcha.",
         "Recall PHP's empty values: \"\", \"0\", 0, null, false, []."),
        ("How do you declare a constant in PHP?",
         "const MAX = 10; or define('MAX', 10);",
         ["$MAX = const 10;", "let MAX = 10;", "final $MAX = 10;"],
         "const and define() create constants, referenced without $.",
         "Constants have no dollar sign."),
        ("What is $$name in PHP?",
         "A variable variable: the variable whose name is stored in $name",
         ["A reference to $name", "An escaped dollar sign",
          "A syntax error always"],
         "$$name dereferences the name held in $name.",
         "Two dollars mean indirect naming."),
        ("Which assignment copies a value so later changes to the source do not affect it (for scalars)?",
         "$b = $a;", ["$b = &$a;", "$b := $a;", "$b == $a;"],
         "Plain assignment copies scalars; =& creates a reference alias.",
         "The ampersand changes the meaning."),
        ("What happens when you echo an undefined variable (with warnings shown)?",
         "A warning is raised and nothing is printed for it",
         ["It prints the variable name", "It prints 0 silently always",
          "The script always stops with a fatal error"],
         "Undefined variables raise a warning and evaluate to null.",
         "null echoes as empty."),
        ("Which operator creates a reference alias between variables?",
         "=&", ["==", "=>", "::"],
         "$b = &$a makes both names refer to the same value.",
         "Look for the ampersand."),
    ]
    bank.facts(lesson, "var-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which code stores {name}'s city, {CITIES[i]}, in a variable and prints it?",
            f'$city = "{CITIES[i]}"; echo $city;',
            [f'city = "{CITIES[i]}"; echo city;',
             f'$city == "{CITIES[i]}"; echo $city;',
             f'echo $city = "{CITIES[i]}" without semicolon'],
            "Assignment uses single = and variables carry a $ prefix.",
            "Check $ and = versus ==.", diff(pos, i)))
    bank.facts(lesson, "var-syntax-choice", choice)
    scenarios = [
        ("A counter must increase by one each visit and be printed after increasing. Best code?",
         "echo ++$visits;", ["echo $visits++;", "echo $visits + 0;",
                             "echo --$visits;"],
         "Prefix ++ increments first, then yields the new value.",
         "Order of increment versus use matters.", 2),
        ("You must check a form field exists and is not null before using it. Best check?",
         "isset($_POST['email'])",
         ["empty($_POST) only", "$_POST['email'] == true always",
          "gettype($_POST) === 'array' only"],
         "isset guards against undefined index warnings and null.",
         "Guard the specific key.", 2),
        ("A value like tax rate never changes during the request. Best representation?",
         "A constant: const TAX_RATE = 0.2;",
         ["A variable reassigned in each function",
          "A global variable anyone can overwrite",
          "A string \"0.2\" echoed everywhere"],
         "Constants communicate immutability and avoid magic numbers.",
         "Fixed values belong in constants.", 1),
        ("Two variables must always stay in sync when either changes. What do you use?",
         "A reference: $b = &$a;",
         ["Copy assignment $b = $a;", "Comparing with ==",
          "Concatenating them"],
         "References alias the same storage.",
         "Copies diverge; aliases do not.", 2),
        ("empty($quantity) rejects a legitimate quantity of \"0\" from a form. Better check?",
         "Check $quantity === '' or use isset plus explicit validation",
         ["Keep empty() and reject zero orders", "Use echo to test it",
          "Cast everything to boolean"],
         "empty treats \"0\" as empty, so validate explicitly.",
         "Know empty's special cases.", 2),
        ("Which name follows PHP convention for a variable?",
         "$totalPrice or $total_price",
         ["$Total-Price", "$2total", "totalPrice"],
         "Names start with $ then a letter/underscore; camelCase and "
         "snake_case are both common.", "Check valid characters.", 1),
        ("You need a default when $nickname is null or undefined, without a warning. Best expression?",
         "$nickname ?? 'Guest'",
         ["$nickname || 'Guest' always without warning",
          "empty($nickname) ? $nickname : 'Guest'",
          "$nickname . 'Guest'"],
         "The null coalescing operator suppresses undefined warnings.",
         "?? is built for this.", 2),
        ("A variable holds user input that should be treated as a number. Safest first step?",
         "Validate/cast explicitly, e.g. (int) after checking format",
         ["Trust it because PHP is loosely typed",
          "Echo it into SQL", "Store it in a constant"],
         "Explicit validation avoids surprising type juggling.",
         "Loose typing is not validation.", 2),
        ("Which statement about $this is correct?",
         "$this refers to the current object inside a class method",
         ["$this is a global variable", "$this can be reassigned freely",
          "$this works in plain functions"],
         "$this is only available inside object methods.",
         "It belongs to OOP context.", 1),
    ]
    bank.scenarios(lesson, "var-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("$Score and $score are the same variable.", False,
         "Variable names are case-sensitive.", "Case matters for variables."),
        ("isset($x) is false when $x is null.", True,
         "isset requires a non-null value.", "Set and not null."),
        ("empty('0') is true in PHP.", True,
         "\"0\" is one of PHP's empty values.", "A classic gotcha."),
        ("Constants are referenced with a dollar sign, like $MAX.", False,
         "Constants are used bare: MAX.", "No $ for constants."),
        ("$x++ yields the value before incrementing.", True,
         "Postfix returns the old value, then increments.", "Position matters."),
        ("Assignment $b = $a for an integer copies the value.", True,
         "Scalars are copied unless a reference is used.", "Only =& aliases."),
        ("A variable name may start with a digit after the $.", False,
         "It must start with a letter or underscore.", "$2x is invalid."),
        ("gettype(4.5) returns \"double\".", True,
         "PHP's legacy name for float in gettype is double.", "Legacy type names."),
        ("Variables must be declared with a type before assignment in PHP.", False,
         "PHP infers the type from the assigned value.", "Dynamic typing."),
    ]
    bank.truths(lesson, "var-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$score == 10; echo $score;",
         "Use assignment: $score = 10;",
         ["Use === instead", "Remove echo", "Add quotes around 10 only"],
         "== compares; it does not assign, so $score stays undefined.",
         "= assigns, == compares."),
        ("score = 10; echo score;",
         "Add dollar signs: $score = 10; echo $score;",
         ["Capitalise Score", "Wrap in quotes", "Replace echo with print_r only"],
         "PHP variables require the $ prefix.",
         "Missing sigils."),
        ("$2ndPlace = 'silver';",
         "Rename to $secondPlace (names cannot start with a digit)",
         ["Add quotes around the name", "Use $$2ndPlace", "Remove the semicolon"],
         "Variable names cannot begin with a digit.",
         "Check the first character."),
        ("$x = 5; echo $X;",
         "Match case: echo $x;",
         ["PHP will fold case automatically", "Add a reference",
          "Declare $X as a constant"],
         "$X is a different, undefined variable.",
         "Case sensitivity."),
        ("const MAX = 10; MAX = 20;",
         "Constants cannot be reassigned; use a variable if it must change",
         ["Add a dollar sign to MAX", "Use == to reassign",
          "Redeclare const MAX = 20;"],
         "Constants are immutable once defined.",
         "Const means constant."),
        ("$a = 1; $b = &$a; $b = 2; echo $a; // expected 1",
         "Remove & for a copy: $b = $a;",
         ["Add another &", "Compare with ==", "Echo $b instead and keep &"],
         "The reference makes $a and $b aliases, so $a becomes 2.",
         "The ampersand aliases."),
        ("if (empty($qty)) { echo 'missing'; } // qty is '0', a valid value",
         "Validate explicitly instead of empty(), which treats '0' as empty",
         ["Cast qty to boolean", "Use echo to check", "Rename qty"],
         "empty('0') is true, rejecting a legitimate zero.",
         "Know empty's cases."),
        ("$name = 'Mina'; echo $name . $undefined;",
         "Guard with ?? : echo $name . ($undefined ?? '');",
         ["Remove the dot", "Quote $undefined to print its value",
          "Use == instead of ."],
         "Undefined variables warn; ?? supplies a safe default.",
         "Guard possibly-undefined values."),
        ("$total = 10; $total =+ 5; echo $total; // expected 15",
         "Write += not =+ : $total += 5;",
         ["Write =++", "Remove the semicolon", "Use .= for numbers"],
         "=+ assigns positive 5, replacing 10; += adds.",
         "Operator order matters."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "var-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------- L3 interpolated strings
def l3(bank, lesson, pos):
    for i, name in enumerate(NAMES[:9]):
        city = CITIES[i]
        bank.output(lesson, "interp-double",
                    f'<?php $name = "{name}"; $city = "{city}"; '
                    f'echo "Hi $name from $city";',
                    f"Hi {name} from {city}",
                    sd(f"Hi {name} from {city}", "Hi $name from $city",
                       f"Hi {city} from {name}", f"Hi{name}from{city}"),
                    "Double-quoted strings interpolate $variables with their values.",
                    "Substitute each variable.", diff(pos, i))
    for i, name in enumerate(NAMES[:9]):
        bank.output(lesson, "interp-single",
                    f"<?php $name = '{name}'; echo 'Hi $name';",
                    "Hi $name",
                    sd("Hi $name", f"Hi {name}", "Hi ", "Error"),
                    "Single-quoted strings do not interpolate; $name is literal text.",
                    "Single quotes are literal.", diff(pos, i))
    exprs = [(6, 7), (12, 5), (9, 4), (20, 3), (15, 15), (8, 2), (11, 6),
             (4, 9), (30, 7)]
    for i, (a, b) in enumerate(exprs):
        bank.output(lesson, "interp-curly-expr",
                    f'<?php $a = {a}; $b = {b}; echo "Sum: {{$a}} + {{$b}} = " '
                    f'. ($a + $b);', f"Sum: {a} + {b} = {a+b}",
                    sd(f"Sum: {a} + {b} = {a+b}", f"Sum: {a+b}",
                       f"Sum: $a + $b = {a+b}", f"Sum: {a} + {b} = {a}{b}"),
                    "Curly syntax {$a} interpolates cleanly; the arithmetic "
                    "result is concatenated.",
                    "Interpolate values, then add.", diff(pos, i))
    words = ["php", "Sanad", "learning", "code", "server", "browser",
             "function", "variable", "database"]
    for i, w in enumerate(words):
        fn, out = [("strtoupper", w.upper()), ("strtolower", w.lower()),
                   ("ucfirst", w[0].upper() + w[1:])][i % 3]
        bank.output(lesson, "string-case-fns",
                    f'<?php echo {fn}("{w}");', out,
                    sd(out, w, w.swapcase(), out + "s"),
                    f"{fn} transforms the string to \"{out}\".",
                    "Apply the named case function.", diff(pos, i))
    for i, w in enumerate(words):
        bank.output(lesson, "string-length",
                    f'<?php echo strlen("{w}");', len(w), nd(len(w)),
                    f"strlen counts bytes; \"{w}\" has {len(w)} characters.",
                    "Count the letters.", diff(pos, i))
    subs = [("programming", 0, 4), ("SanadLingo", 5, 5), ("developer", 3, 4),
            ("javascript", 4, 6), ("database", 4, 4), ("framework", 5, 4),
            ("computer", 0, 3), ("language", 4, 4), ("security", 2, 5)]
    for i, (w, start, length) in enumerate(subs):
        out = w[start:start + length]
        bank.output(lesson, "string-substr",
                    f'<?php echo substr("{w}", {start}, {length});', out,
                    sd(out, w[:length], w[start:], w[start + 1:start + 1 + length]),
                    f"substr takes {length} characters starting at index {start} "
                    f"(0-based), giving \"{out}\".",
                    "Indexes start at 0.", diff(pos, i))
    reps = [("I love Java", "Java", "PHP"), ("red car red", "red", "blue"),
            ("hello world", "world", "PHP"), ("aaa", "a", "b"),
            ("cat and cat", "cat", "dog"), ("2024 report", "2024", "2025"),
            ("foo bar foo", "foo", "baz"), ("one two one", "one", "three"),
            ("test test", "test", "quiz")]
    for i, (s, old, new) in enumerate(reps):
        out = s.replace(old, new)
        bank.output(lesson, "string-replace",
                    f'<?php echo str_replace("{old}", "{new}", "{s}");', out,
                    sd(out, s.replace(old, new, 1), s, out.upper()),
                    "str_replace replaces every occurrence, not just the first.",
                    "All matches are replaced.", diff(pos, i))
    mc_rows = [
        ("Which string interpolates $name?",
         '"Hi $name"', ["'Hi $name'", "'Hi ' . $name in single quotes only",
                        '"Hi \\$name"'],
         "Double quotes interpolate; single quotes and escaped \\$ do not.",
         "Quote style decides."),
        ("What does strpos('hello', 'l') return?",
         "2", ["3", "true", "'l'"],
         "strpos returns the 0-based position of the first match.",
         "Count from zero."),
        ("Why compare strpos result with !== false?",
         "Because a match at position 0 is falsy but valid",
         ["Because strpos returns a string", "Because false equals 0 with ===",
          "Because strpos throws on no match"],
         "Position 0 == false loosely, so strict comparison is required.",
         "Zero is a valid position."),
        ("Which joins array elements into a string?",
         "implode(', ', $parts)", ["explode(', ', $parts)",
                                   "join_parts($parts)", "concat($parts)"],
         "implode joins; explode splits a string into an array.",
         "Implode builds, explode breaks."),
        ("What does trim('  hi  ') return?",
         "'hi'", ["'  hi'", "'hi  '", "' hi '"],
         "trim removes whitespace from both ends.",
         "Both ends, not the middle."),
        ("Which formats a number to two decimal places in a string?",
         "sprintf('%.2f', $price)", ["strtoupper($price)",
                                     "strlen($price)", "trim($price)"],
         "sprintf with %.2f formats fixed-point decimals.",
         "Look for the format specifier."),
        ("What does explode(',', 'a,b,c') return?",
         "An array ['a', 'b', 'c']", ["The string 'abc'", "3",
                                      "An associative array"],
         "explode splits on the delimiter into an indexed array.",
         "Split produces parts."),
        ("In \"{$user->name}\", why are curly braces used?",
         "To interpolate a property access unambiguously",
         ["To make it a comment", "To escape the dollar sign",
          "Curly braces are required around every variable"],
         "Complex expressions need {$...} syntax inside strings.",
         "Simple $var works; properties need braces."),
        ("Which is true about strlen and multibyte text?",
         "strlen counts bytes; mb_strlen counts characters",
         ["strlen counts characters in all encodings",
          "mb_strlen counts bytes", "Both always agree"],
         "UTF-8 characters can be multiple bytes.",
         "Bytes versus characters."),
    ]
    bank.facts(lesson, "string-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"Which code prints: Hello, {name}! (with $name = '{name}')",
            'echo "Hello, $name!";',
            ["echo 'Hello, $name!';", 'echo "Hello, \\$name!";',
             'echo Hello, $name!;'],
            "Only the double-quoted, unescaped form interpolates.",
            "Check quotes and escaping.", diff(pos, i)))
    bank.facts(lesson, "string-syntax-choice", choice)
    scenarios = [
        ("A greeting must include a user's name and city. Cleanest approach?",
         'echo "Hi $name from $city";',
         ["echo 'Hi $name from $city';", 'echo "Hi " $name " from " $city;',
          "echo Hi . $name;"],
         "Double-quoted interpolation is readable for simple variables.",
         "Simple variables interpolate directly.", 1),
        ("You must print a literal price like $5 without interpolation. Best?",
         "echo 'Price: $5'; or escape \\$ in double quotes",
         ['echo "Price: $5"; expecting literal output',
          "echo Price: $5;", "Use var_dump"],
         "Single quotes or \\$ keep the dollar literal. Note \"$5\" is not a "
         "valid variable name so it stays literal too, but relying on that "
         "is fragile.", "Prevent interpolation explicitly.", 2),
        ("Checking whether a string contains 'php' at the very start. Correct test?",
         "strpos($s, 'php') === 0",
         ["strpos($s, 'php') == true", "strpos($s, 'php')",
          "strpos($s, 'php') !== 0"],
         "A match at index 0 must be compared strictly.",
         "Zero is falsy.", 2),
        ("Building a CSV line from an array of fields. Best function?",
         "implode(',', $fields)", ["explode(',', $fields)",
                                   "str_replace(',', '', $fields)",
                                   "trim($fields)"],
         "implode joins elements with a separator.",
         "Join, do not split.", 1),
        ("User input has surrounding spaces that break comparisons. Fix?",
         "trim() the input before comparing",
         ["strtoupper() it", "echo it", "Add more spaces"],
         "trim removes leading/trailing whitespace.",
         "Whitespace at the ends.", 1),
        ("Displaying a price with exactly two decimals. Best?",
         "number_format($price, 2) or sprintf('%.2f', $price)",
         ["echo $price and hope", "strlen($price)", "round() alone keeps trailing zeros"],
         "Formatting functions guarantee trailing zeros; round(1.5,2) prints 1.5.",
         "Trailing zeros need formatting.", 2),
        ("A string contains HTML from a user and will be echoed. Required step?",
         "htmlspecialchars($s, ENT_QUOTES, 'UTF-8')",
         ["strtolower($s)", "trim($s) only", "Interpolation escapes it"],
         "Escaping prevents XSS; interpolation does not escape.",
         "Output encoding is your job.", 2),
        ("You need the character count of an Arabic name in UTF-8. Best?",
         "mb_strlen($name)", ["strlen($name)", "count($name)",
                              "substr_count($name, '')"],
         "mb_strlen counts characters, strlen counts bytes.",
         "Multibyte text needs mb_ functions.", 2),
        ("Concatenating many pieces in a loop for a large report. Better approach?",
         "Collect parts in an array and implode at the end",
         ["Echo each piece into a variable", "Use single quotes",
          "Call strlen each iteration"],
         "Array-plus-implode avoids repeated string copying.",
         "Build once, join once.", 2),
    ]
    bank.scenarios(lesson, "string-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Single-quoted strings interpolate variables.", False,
         "Only double quotes and heredocs interpolate.", "Quote style."),
        ("strpos returns false when the needle is not found.", True,
         "No match yields false, hence !== false checks.", "Strict comparison."),
        ("substr indexes start at 0.", True,
         "The first character is index 0.", "Zero-based."),
        ("str_replace replaces only the first occurrence.", False,
         "It replaces all occurrences.", "Every match."),
        ("\"Hi {$name}\" and \"Hi $name\" both interpolate a simple variable.", True,
         "Curly syntax is optional for simple variables.", "Braces disambiguate."),
        ("strlen('héllo') in UTF-8 returns 6 because é is two bytes.", True,
         "strlen counts bytes.", "Bytes, not characters."),
        ("explode and implode are inverse operations.", True,
         "One splits, the other joins.", "Opposite directions."),
        ("The . operator adds numbers if both sides look numeric.", False,
         ". always concatenates as strings; + adds.", "Dot joins, plus adds."),
        ("trim removes spaces inside a string between words.", False,
         "trim only affects the ends.", "Ends only."),
    ]
    bank.truths(lesson, "string-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$name = 'Mina'; echo 'Hi $name';",
         'Use double quotes: echo "Hi $name";',
         ["Add a dollar sign before echo", "Remove $name",
          "Use .= instead of echo"],
         "Single quotes prevent interpolation.",
         "Literal versus interpolated."),
        ("if (strpos($s, 'php')) { echo 'found'; } // fails when match is at start",
         "Compare strictly: strpos($s, 'php') !== false",
         ["Use == true", "Add quotes around php", "Replace strpos with strlen"],
         "Position 0 is falsy, so the bare check misses start matches.",
         "Zero position trap."),
        ('echo "Total: $totalUSD"; // variable is $total, suffix USD intended',
         'Use curly braces: echo "Total: {$total}USD";',
         ["Rename echo", "Use single quotes", "Remove USD"],
         "PHP reads $totalUSD as one variable name; braces delimit it.",
         "Ambiguous variable name."),
        ('$csv = explode(",", $fields); // $fields is an array, want a string',
         "Use implode(',', $fields) to join",
         ["Use strtoupper on the array", "Echo the array",
          "Use trim on the array"],
         "explode splits strings; implode joins arrays.",
         "Direction matters."),
        ('echo "Price: " + $price;',
         'Concatenate with .: echo "Price: " . $price;',
         ["Keep + for strings", "Remove $price", "Quote the plus sign"],
         "+ is arithmetic; string joining uses .",
         "Dot joins strings."),
        ("echo substr('hello', 1, 3); // expected 'hel'",
         "Start at 0: substr('hello', 0, 3)",
         ["Use length 4 from index 1", "Reverse the string first",
          "Use strtoupper"],
         "Index 1 starts at 'e', giving 'ell'.",
         "Zero-based start."),
        ('$s = "  hi  "; if ($s === "hi") { echo "match"; }',
         "trim first: if (trim($s) === 'hi')",
         ["Compare with ==", "Echo $s to fix it", "Use strlen"],
         "Surrounding whitespace makes the strict comparison fail.",
         "Clean input before comparing."),
        ('echo "User: $user->name"; // actually valid; a teammate claims it errors',
         "No bug: property interpolation in double quotes is valid (braces also work)",
         ["It must use single quotes", "Properties cannot be interpolated",
          "Remove the arrow"],
         "Simple property access interpolates; {$user->name} is the explicit form.",
         "Check before 'fixing'."),
        ('echo strlen("héllo"); // expected character count 5',
         "Use mb_strlen for character count in UTF-8",
         ["Use count()", "Remove the accent in code only",
          "Use substr with length 5"],
         "strlen counts bytes; é occupies two bytes in UTF-8.",
         "Bytes versus characters."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "string-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------------------ L4 if / else
def l4(bank, lesson, pos):
    cases = [(85, 80), (60, 80), (80, 80), (45, 50), (100, 90), (73, 75),
             (50, 50), (30, 40), (92, 85)]
    for i, (score, bar) in enumerate(cases):
        out = "Pass" if score >= bar else "Retry"
        bank.output(lesson, "if-else-basic",
                    f'<?php $score = {score}; if ($score >= {bar}) '
                    f'{{ echo "Pass"; }} else {{ echo "Retry"; }}', out,
                    sd(out, "Retry" if out == "Pass" else "Pass", "Error",
                       "Nothing is printed"),
                    f"{score} >= {bar} is {'true' if score>=bar else 'false'}, "
                    f"so the {'if' if score>=bar else 'else'} branch runs.",
                    "Evaluate the comparison first.", diff(pos, i))
    grades = [95, 82, 71, 55, 88, 64, 90, 77, 40]
    for i, g in enumerate(grades):
        out = "A" if g >= 90 else "B" if g >= 80 else "C" if g >= 70 else "F"
        bank.output(lesson, "if-elseif-chain",
                    f'<?php $g = {g}; if ($g >= 90) {{ echo "A"; }} '
                    f'elseif ($g >= 80) {{ echo "B"; }} '
                    f'elseif ($g >= 70) {{ echo "C"; }} else {{ echo "F"; }}',
                    out, sd(out, *[x for x in "ABCF" if x != out]),
                    f"Conditions are tested top-down; {g} first matches the "
                    f"\"{out}\" band.", "First true branch wins.", diff(pos, i))
    tern = [(17, 18), (21, 18), (18, 18), (12, 16), (65, 65), (40, 50),
            (9, 10), (100, 99), (0, 1)]
    for i, (age, limit) in enumerate(tern):
        out = "adult" if age >= limit else "minor"
        bank.output(lesson, "ternary",
                    f'<?php $age = {age}; echo $age >= {limit} ? "adult" : "minor";',
                    out, sd(out, "minor" if out == "adult" else "adult",
                            "true", "Error"),
                    f"The ternary picks the first value when {age} >= {limit} "
                    "is true, otherwise the second.",
                    "condition ? yes : no.", diff(pos, i))
    logic = [(True, True, "&&"), (True, False, "&&"), (False, True, "||"),
             (False, False, "||"), (True, False, "||"), (False, False, "&&"),
             (True, True, "||"), (False, True, "&&"), (True, False, "||")]
    var_pairs = [("a", "b"), ("isMember", "hasCoupon"), ("isAdmin", "isOwner"),
                 ("hasStock", "hasCoupon"), ("loggedIn", "verified"),
                 ("isOpen", "isHoliday"), ("paid", "shipped"),
                 ("active", "trial"), ("ready", "approved")]
    for i, (a, b, op) in enumerate(logic):
        va, vb = var_pairs[i]
        res = (a and b) if op == "&&" else (a or b)
        out = "yes" if res else "no"
        bank.output(lesson, "logical-ops",
                    f'<?php ${va} = {str(a).lower()}; ${vb} = {str(b).lower()}; '
                    f'echo (${va} {op} ${vb}) ? "yes" : "no";', out,
                    sd(out, "no" if out == "yes" else "yes", "1", "Error"),
                    f"{op} requires {'both' if op=='&&' else 'at least one'} "
                    f"side true; here the result is {str(res).lower()}.",
                    "Truth-table the operator.", diff(pos, i))
    loose = [("0 == '0'", True), ("0 === '0'", False), ("1 == '1'", True),
             ("1 === '1'", False), ("null == false", True),
             ("null === false", False), ("'' == false", True),
             ("'' === false", False), ("2 == 2.0", True)]
    for i, (expr, res) in enumerate(loose):
        out = "equal" if res else "different"
        bank.output(lesson, "loose-vs-strict",
                    f'<?php echo ({expr}) ? "equal" : "different";', out,
                    sd(out, "different" if res else "equal", "Error", "1"),
                    "== compares after type juggling; === also requires the "
                    f"same type. {expr} is {str(res).lower()}.",
                    "Strict checks type too.", diff(pos, i))
    switch_cases = [(1, "Mon"), (3, "Wed"), (5, "Fri"), (7, "Sun"),
                    (2, "Tue"), (9, "Invalid"), (4, "Thu"), (6, "Sat"),
                    (0, "Invalid")]
    for i, (day, out) in enumerate(switch_cases):
        bank.output(lesson, "switch-statement",
                    f'<?php $day = {day}; switch ($day) {{ case 1: echo "Mon"; break; '
                    f'case 2: echo "Tue"; break; case 3: echo "Wed"; break; '
                    f'case 4: echo "Thu"; break; case 5: echo "Fri"; break; '
                    f'case 6: echo "Sat"; break; case 7: echo "Sun"; break; '
                    f'default: echo "Invalid"; }}', out,
                    sd(out, "Invalid" if out != "Invalid" else "Mon",
                       "MonTueWed", "Nothing is printed"),
                    "switch jumps to the matching case; break stops fall-through.",
                    "Find the matching case.", diff(pos, i))
    mc_rows = [
        ("Which operator checks value AND type in PHP?", "===",
         ["==", "=", "!=="], "=== is strict identity; == juggles types.",
         "Three equals signs."),
        ("What is the null coalescing operator?", "??",
         ["?:", "||", "=>"], "$a ?? $b yields $a if set and not null, else $b.",
         "Double question marks."),
        ("Which values are falsy in PHP?",
         "false, 0, 0.0, '', '0', [], null",
         ["Only false and null", "'false' and 'no'", "Empty objects"],
         "PHP's falsy set includes '0' and the empty array.",
         "Recall the full list."),
        ("What does match (PHP 8) do differently from switch?",
         "Uses strict === comparison and returns a value; no fall-through",
         ["Uses loose == and falls through", "Only works on strings",
          "Requires break statements"],
         "match is strict, exhaustive-checked, and an expression.",
         "Stricter and returns a value."),
        ("In switch, what happens without break?",
         "Execution falls through into the next case",
         ["The switch ends automatically", "A fatal error occurs",
          "It repeats the same case"],
         "Fall-through continues into subsequent cases.",
         "break is what stops it."),
        ("What does the spaceship operator <=> return?",
         "-1, 0, or 1 depending on ordering",
         ["true or false", "The larger value", "null on equality"],
         "<=> compares for sorting: less, equal, greater.",
         "Three-way comparison."),
        ("Which condition is true for $x = '0'?",
         "empty($x) is true but isset($x) is also true",
         ["isset($x) is false", "$x === false", "$x === 0"],
         "'0' is set and non-null, yet considered empty.",
         "isset and empty differ."),
        ("What does ! do in a condition?",
         "Negates the boolean value",
         ["Checks type strictly", "Suppresses errors everywhere",
          "Concatenates strings"],
         "! flips true to false and vice versa. (Error suppression is @.)",
         "Logical NOT."),
        ("Short-circuit: in $a && expensive(), when is expensive() called?",
         "Only if $a is truthy",
         ["Always", "Only if $a is falsy", "Never"],
         "&& stops when the left side is falsy.",
         "Left side decides."),
    ]
    bank.facts(lesson, "condition-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (score, bar) in enumerate(cases):
        choice.append((
            f"Which condition is true exactly when a score of {score} reaches a bar of {bar} (inclusive)?",
            f"$score >= {bar}",
            [f"$score > {bar}", f"$score == {bar}", f"$score <= {bar}"],
            ">= includes the boundary value itself.",
            "Inclusive means >=.", diff(pos, i)))
    bank.facts(lesson, "condition-choice", choice)
    scenarios = [
        ("A login check compares a submitted token with the stored one. Safest comparison?",
         "hash_equals($stored, $submitted)",
         ["$stored == $submitted", "$stored === $submitted is always timing-safe",
          "strcmp(...) == 0 is timing-safe"],
         "hash_equals is timing-attack resistant for secrets.",
         "Secrets need constant-time comparison.", 3),
        ("A status code maps to labels with strict types. Best construct in PHP 8?",
         "match expression with strict comparison",
         ["switch with loose comparison and no breaks",
          "Nested ternaries five deep", "echo with == chains"],
         "match is strict, returns a value, and cannot fall through.",
         "Modern strict mapping.", 2),
        ("Optional nickname may be undefined; display 'Guest' otherwise without warnings. Best?",
         "echo $nickname ?? 'Guest';",
         ["echo $nickname ?: 'Guest'; without isset guard",
          "echo $nickname == null ? 'Guest' : $nickname; without guard",
          "echo empty($nickname);"],
         "?? suppresses undefined-variable warnings. ?: would warn if undefined.",
         "Null coalescing guards existence.", 2),
        ("A discount applies only for members who also have a coupon. Condition?",
         "if ($isMember && $hasCoupon)",
         ["if ($isMember || $hasCoupon)", "if ($isMember = $hasCoupon)",
          "if (!$isMember && $hasCoupon)"],
         "Both requirements need &&.",
         "Both must hold.", 1),
        ("Guard clause style: reject invalid input early. Best structure?",
         "if (!$valid) { return; } then main logic unindented",
         ["Wrap everything in five nested ifs", "Use goto for each check",
          "Duplicate the main logic in else"],
         "Early returns keep the happy path flat and readable.",
         "Fail fast, then proceed.", 2),
        ("Comparing a form value '1' (string) with integer 1 for an admin flag. Safest?",
         "Cast/validate explicitly, then compare strictly with ===",
         ["Rely on == type juggling", "Compare with > only",
          "Echo both and eyeball"],
         "Explicit conversion plus === avoids juggling surprises.",
         "Make types explicit.", 2),
        ("Ranges: grade A for 90+, B for 80+, else C. Correct ordering?",
         "Check >= 90 first, then >= 80",
         ["Check >= 80 first, then >= 90", "Check == 90 only",
          "Order never matters"],
         "Broader condition first would swallow the A band.",
         "Most specific first.", 2),
        ("A boolean flag from JSON might be string 'false'. Correct handling?",
         "Validate the actual type/value explicitly; 'false' is truthy in PHP",
         ["Treat any non-empty string as false", "empty('false') is true",
          "Cast with (bool) to get false"],
         "Non-empty strings except '0' are truthy, including 'false'.",
         "'false' the string is truthy.", 3),
        ("Choosing between two labels based on one condition inline. Best?",
         "Ternary: echo $ok ? 'Yes' : 'No';",
         ["A switch with fall-through", "Nested ifs inside echo",
          "match with no arms"],
         "The ternary is made for two-way inline choice.",
         "Two options, one condition.", 1),
    ]
    bank.scenarios(lesson, "condition-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("0 == '0' is true in PHP.", True,
         "Loose comparison juggles the string to a number.", "Type juggling."),
        ("0 === '0' is true in PHP.", False,
         "Strict comparison requires the same type.", "int versus string."),
        ("The string 'false' is falsy in PHP.", False,
         "Only '' and '0' are falsy strings.", "Non-empty strings are truthy."),
        ("switch uses loose comparison.", True,
         "switch compares with ==, unlike match's ===.", "Loose versus strict."),
        ("match arms do not fall through.", True,
         "Each match arm is separate; no break needed.", "No fall-through."),
        ("$a ?? $b warns if $a is undefined.", False,
         "?? suppresses undefined warnings.", "Built-in guard."),
        ("An empty array [] is falsy.", True,
         "[] is in PHP's falsy set.", "Recall the list."),
        ("elseif and else if are both usable in PHP brace syntax.", True,
         "Both forms work with braces; elseif is required with colon syntax.",
         "Syntax variants."),
        ("The ternary operator can replace any if/else, including statements with side effects, readably.", False,
         "Ternaries suit value choice; complex side effects belong in if blocks.",
         "Readability limits."),
    ]
    bank.truths(lesson, "condition-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("if ($score = 100) { echo 'perfect'; }",
         "Use comparison: if ($score === 100)",
         ["Use .= instead", "Remove the parentheses", "Add a semicolon inside"],
         "= assigns 100 (truthy), so the branch always runs and $score changes.",
         "Assignment versus comparison."),
        ("switch ($day) { case 1: echo 'Mon'; case 2: echo 'Tue'; break; }",
         "Add break after case 1 to stop fall-through",
         ["Remove case 2", "Replace switch with echo", "Add default before case 1"],
         "Without break, day 1 prints MonTue.",
         "Fall-through."),
        ("if ($age > 18) { echo 'adult'; } // 18-year-olds should count",
         "Use >= 18 to include the boundary",
         ["Use < 18", "Use == 18 only", "Remove the condition"],
         "Off-by-one: > excludes exactly 18.",
         "Boundary check."),
        ("if ($x == 'admin') { grant(); } // $x comes from user input, type juggling risk",
         "Use strict === 'admin' after validating input",
         ["Use = 'admin'", "Compare with > ", "Echo $x first"],
         "Loose comparison invites juggling surprises; strict is safer.",
         "Strict for security checks."),
        ("echo $nickname ?: 'Guest'; // $nickname may be undefined",
         "Use ?? which guards undefined variables",
         ["Use || instead", "Remove the fallback", "Quote $nickname"],
         "?: still warns on undefined variables; ?? does not.",
         "Undefined guard."),
        ("if (!$a && !$b) { echo 'both'; } // intended: both true",
         "Remove negations: if ($a && $b)",
         ["Change && to || and keep negations for 'both'",
          "Add more ! operators", "Replace if with switch"],
         "The negations invert the intended condition.",
         "Logic inversion."),
        ("$label = $ok ? 'Yes'; // missing else part",
         "Complete the ternary: $ok ? 'Yes' : 'No'",
         ["Remove the question mark", "Add a second ?",
          "Replace ? with ?? and keep one value"],
         "A ternary needs both branches separated by :.",
         "Incomplete ternary."),
        ("if ($g >= 80) { echo 'B'; } elseif ($g >= 90) { echo 'A'; }",
         "Check >= 90 before >= 80",
         ["Swap echo labels only", "Use == for both", "Remove elseif"],
         "Scores 90+ match the first, broader condition and never reach A.",
         "Ordering of bands."),
        ("if (strpos($s, 'x') == false) { echo 'missing'; }",
         "Use === false so position 0 is not treated as missing",
         ["Use == true", "Remove strpos", "Compare with 0 using =="],
         "Loose == confuses position 0 with false.",
         "Strict false check."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "condition-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# --------------------------------------------------------------- L5 loops
def l5(bank, lesson, pos):
    ranges = [(1, 3), (0, 4), (2, 6), (1, 5), (5, 8), (0, 3), (3, 7),
              (1, 4), (6, 9)]
    for i, (a, b) in enumerate(ranges):
        out = "".join(str(x) for x in range(a, b + 1))
        bank.output(lesson, "for-loop-basic",
                    f"<?php for ($i = {a}; $i <= {b}; $i++) {{ echo $i; }}",
                    out, sd(out, out[:-1], "".join(str(x) for x in range(a, b)),
                            out[::-1]),
                    f"The loop runs while $i <= {b}, printing {a} through {b}.",
                    "Inclusive upper bound.", diff(pos, i))
    for i, (a, b) in enumerate(ranges):
        total = sum(range(a, b + 1))
        bank.output(lesson, "loop-accumulator",
                    f"<?php $sum = 0; for ($i = {a}; $i <= {b}; $i++) "
                    f"{{ $sum += $i; }} echo $sum;", total, nd(total),
                    f"The accumulator adds {a}..{b}, totalling {total}.",
                    "Add each iteration's value.", diff(pos, i))
    downs = [(5, 1), (4, 0), (7, 3), (3, 1), (6, 2), (9, 5), (2, 0),
             (8, 4), (10, 7)]
    for i, (a, b) in enumerate(downs):
        out = "".join(str(x) for x in range(a, b - 1, -1))
        bank.output(lesson, "for-countdown",
                    f"<?php for ($i = {a}; $i >= {b}; $i--) {{ echo $i; }}",
                    out, sd(out, out[::-1], out[:-1], out + str(b - 1)),
                    f"Decrementing from {a} down to {b} inclusive prints {out}.",
                    "Count downwards.", diff(pos, i))
    whiles = [(1, 3), (0, 4), (2, 5), (5, 5), (1, 1), (3, 6), (0, 2),
              (4, 7), (2, 2)]
    for i, (a, b) in enumerate(whiles):
        out = "".join(str(x) for x in range(a, b + 1))
        bank.output(lesson, "while-loop",
                    f"<?php $i = {a}; while ($i <= {b}) {{ echo $i; $i++; }}",
                    out, sd(out, out + str(b + 1), out[1:], "Nothing is printed"),
                    "while checks before each iteration; $i++ moves toward exit.",
                    "Track $i each pass.", diff(pos, i))
    each_data = [["red", "green", "blue"], ["php", "sql", "html"],
                 ["cat", "dog"], ["one", "two", "three", "four"],
                 ["Amina", "Omar"], ["x", "y", "z"], ["mon", "tue", "wed"],
                 ["small", "large"], ["north", "south", "east", "west"]]
    for i, items in enumerate(each_data):
        lst = ", ".join(f"'{x}'" for x in items)
        out = "-".join(items)
        bank.output(lesson, "foreach-values",
                    f"<?php $items = [{lst}]; foreach ($items as $item) "
                    f"{{ echo $item . '-'; }}", out + "-",
                    sd(out + "-", out, "-".join(reversed(items)),
                       "".join(items)),
                    "foreach visits each element in order, appending a hyphen "
                    "after every item including the last.",
                    "Note the trailing hyphen.", diff(pos, i))
    bc = [(10, 3), (8, 5), (6, 2), (12, 4), (9, 9), (7, 1), (15, 6),
          (5, 3), (11, 7)]
    for i, (limit, skip) in enumerate(bc):
        vals = [x for x in range(1, limit + 1) if x % skip != 0]
        out = ",".join(map(str, vals))
        shown = (out + ",") if vals else "(empty)"
        bank.output(lesson, "loop-continue",
                    f"<?php for ($i = 1; $i <= {limit}; $i++) "
                    f"{{ if ($i % {skip} === 0) {{ continue; }} echo $i . ','; }}",
                    shown, sd(shown, ",", ",".join(map(str, range(1, limit + 1))) + ",",
                                  ",".join(str(x) for x in range(1, limit + 1) if x % skip == 0) + ","),
                    f"continue skips multiples of {skip}; the rest print with commas."
                    + (" Every value is skipped, so nothing prints." if not vals else ""),
                    "Skip, do not stop.", diff(pos, i))
    mc_rows = [
        ("Which loop is best for iterating every element of an array?",
         "foreach", ["for with manual count only", "do-while always",
                     "goto loop"],
         "foreach visits keys/values without index bookkeeping.",
         "Built for arrays."),
        ("How does do-while differ from while?",
         "Its body runs at least once before the condition is checked",
         ["It never checks a condition", "It runs only if condition starts false",
          "It is for arrays only"],
         "do-while checks after the first iteration.",
         "Body first, test after."),
        ("What does break do inside a loop?",
         "Exits the loop immediately",
         ["Skips to the next iteration", "Restarts the loop",
          "Exits the whole script always"],
         "break leaves the innermost loop (break 2 leaves two levels).",
         "Exit versus skip."),
        ("What does continue do?",
         "Skips the rest of this iteration and moves to the next",
         ["Exits the loop", "Repeats the same iteration forever",
          "Pauses execution"],
         "continue jumps to the next iteration's update/condition.",
         "Skip this pass."),
        ("In foreach ($a as $k => $v), what are $k and $v?",
         "The key and the value of each element",
         ["Two values", "The index and the array", "Key twice"],
         "The => form exposes both key and value.",
         "Key arrow value."),
        ("What creates an infinite for loop?",
         "A condition that never becomes false, e.g. forgetting $i++",
         ["Using <= instead of <", "Starting at 0", "Echoing inside"],
         "If the counter never advances toward the bound, it never ends.",
         "Progress toward exit."),
        ("Which loop header counts 0,2,4,6,8?",
         "for ($i = 0; $i < 10; $i += 2)",
         ["for ($i = 0; $i < 10; $i++)", "for ($i = 10; $i > 0; $i -= 2)",
          "foreach (10 as $i)"],
         "Step += 2 with bound < 10 gives even numbers below 10.",
         "Step and bound."),
        ("Modifying an array by reference in foreach requires what?",
         "foreach ($a as &$v) and unset($v) afterwards",
         ["foreach ($a as $v) modifies the original automatically",
          "Using == in the header", "Calling break first"],
         "Without &, $v is a copy; unset avoids later aliasing bugs.",
         "Reference plus cleanup."),
        ("When is while preferable to for?",
         "When the number of iterations depends on a condition, not a counter",
         ["Never", "Only for arrays", "When counting down"],
         "while suits condition-driven repetition like reading until EOF.",
         "Unknown iteration count."),
    ]
    bank.facts(lesson, "loop-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(ranges):
        choice.append((
            f"Which loop prints every integer from {a} to {b} inclusive, in order?",
            f"for ($i = {a}; $i <= {b}; $i++) {{ echo $i; }}",
            [f"for ($i = {a}; $i < {b}; $i++) {{ echo $i; }}",
             f"for ($i = {b}; $i >= {a}; $i--) {{ echo $i; }}",
             f"for ($i = {a}; $i <= {b}; $i--) {{ echo $i; }}"],
            "<= includes the final value and ++ moves upward.",
            "Inclusive bound, upward step.", diff(pos, i)))
    bank.facts(lesson, "loop-choice", choice)
    scenarios = [
        ("Printing each product name from a list of products. Best loop?",
         "foreach over the array",
         ["while(true) with manual break only", "do-while with a counter guessed",
          "Recursion for its own sake"],
         "foreach expresses 'for each element' directly.",
         "Elements, not indexes.", 1),
        ("Reading lines until end-of-file, count unknown. Best loop?",
         "while (($line = fgets($fh)) !== false)",
         ["for ($i = 0; $i < 100; $i++)", "foreach over the file handle as array",
          "do-while without a condition"],
         "Condition-driven while handles unknown counts.",
         "Unknown count means while.", 2),
        ("A menu must show at least once, then repeat while user chooses continue. Best?",
         "do-while", ["for with fixed count", "foreach", "switch alone"],
         "do-while guarantees one execution.",
         "At least once.", 1),
        ("Searching a list and stopping at the first match. Best tool inside the loop?",
         "break when found",
         ["continue when found", "Restart the loop", "Echo and keep scanning always"],
         "break exits as soon as the match is found.",
         "Stop early.", 1),
        ("Skipping inactive users while processing the rest. Best tool?",
         "continue for inactive users",
         ["break on first inactive user", "Exit the script",
          "Sort the users"],
         "continue skips only that iteration.",
         "Skip, not stop.", 1),
        ("A nested loop must exit both levels on a fatal condition. Best?",
         "break 2", ["break only", "continue 2", "return from the file"],
         "break with a level count exits multiple structures.",
         "Count the levels.", 2),
        ("Building a total price from cart items. Pattern?",
         "Initialise $total = 0, then += each price in foreach",
         ["Echo each price and add mentally", "Use .= on numbers",
          "Start $total at the first price twice"],
         "Accumulator pattern: start at identity, add each item.",
         "Accumulate.", 1),
        ("Looping 1..100 but only processing multiples of 5 efficiently. Best header?",
         "for ($i = 5; $i <= 100; $i += 5)",
         ["for ($i = 1; $i <= 100; $i++) with no check",
          "while (true)", "foreach (100 as $i)"],
         "Stepping by 5 visits only multiples.",
         "Step matches the stride.", 2),
        ("A loop over a huge result set runs out of memory when loaded as array. Better?",
         "Iterate a generator/cursor row by row instead of loading all",
         ["Increase echo speed", "Use do-while", "Copy the array in the loop"],
         "Streaming avoids holding everything in memory.",
         "Stream, do not load all.", 3),
    ]
    bank.scenarios(lesson, "loop-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("foreach can iterate associative arrays with key => value.", True,
         "The => form exposes keys.", "Keys and values."),
        ("A while loop body always runs at least once.", False,
         "while may run zero times; do-while runs at least once.",
         "Check timing."),
        ("break exits only the innermost loop by default.", True,
         "Use break 2 for two levels.", "Innermost by default."),
        ("continue exits the loop entirely.", False,
         "continue skips to the next iteration.", "Skip versus exit."),
        ("for ($i = 0; $i < 3; $i++) runs three times.", True,
         "i takes 0, 1, 2.", "Count the values."),
        ("Modifying $v in foreach without & changes the original array.", False,
         "$v is a copy without reference.", "Copy by default."),
        ("An infinite loop can result from forgetting to update the counter.", True,
         "The condition never becomes false.", "No progress, no exit."),
        ("range(1, 3) produces [1, 2, 3].", True,
         "range includes both endpoints.", "Inclusive range."),
        ("Nested loops multiply iteration counts.", True,
         "Inner runs fully for each outer iteration.", "Multiplication."),
    ]
    bank.truths(lesson, "loop-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("for ($i = 1; $i <= 3; $i--) { echo $i; }",
         "Increment instead: $i++",
         ["Change <= to >=", "Remove echo", "Start at 3"],
         "Decrementing from 1 never reaches the exit condition upward; it loops forever (until overflow).",
         "Direction toward exit."),
        ("$i = 0; while ($i < 3) { echo $i; }",
         "Add $i++ inside the loop",
         ["Change < to <=", "Echo $i twice", "Remove the condition"],
         "Without updating $i, the condition stays true forever.",
         "Missing update."),
        ("for ($i = 0; $i <= 3; $i++) { echo $i; } // expected 0,1,2",
         "Use $i < 3 for three values starting at 0",
         ["Use $i <= 4", "Start at 1 and keep <=", "Use $i--"],
         "<= 3 gives four iterations: 0..3. Off-by-one.",
         "Count iterations."),
        ("foreach ($items as $item) { $item = strtoupper($item); } // original unchanged",
         "Use reference &$item (then unset) or build a new array with array_map",
         ["Echo $item louder", "Use == in foreach", "Add break"],
         "$item is a copy; changes do not write back.",
         "Copy versus reference."),
        ("for ($i = 1; $i <= 10; $i++) { if ($i % 2 === 0) { break; } echo $i; } // wanted to skip evens",
         "Use continue instead of break",
         ["Use return", "Remove the if", "Change % to /"],
         "break stops at 2 entirely; continue skips evens.",
         "Skip versus stop."),
        ("while ($row = fetch()) { process($row); } // stops early when a row is falsy-but-valid",
         "Compare strictly: while (($row = fetch()) !== false)",
         ["Use == true", "Remove process()", "Use do-while without check"],
         "Falsy valid values end the loop early without strict comparison.",
         "Strict sentinel check."),
        ("for ($i = 0; $i < count($a); $i++) { $a[] = $i; } // grows forever",
         "Cache the count or iterate a copy; appending extends the loop",
         ["Echo count each time", "Use $i--", "Remove $a"],
         "count($a) grows as items are appended, so the bound keeps moving.",
         "Moving bound."),
        ("do { echo $i; $i++; } while ($i < 0); // $i undefined, prints once unexpectedly",
         "Initialise $i and use while if zero runs should be possible",
         ["Remove echo", "Add break before echo always", "Use foreach"],
         "do-while runs once regardless; $i was never initialised.",
         "At-least-once semantics."),
        ("foreach ($users as $user) { echo $user['name']; } // some users lack 'name'",
         "Guard with $user['name'] ?? 'Unknown'",
         ["Echo the whole array", "Use break", "Rename $user"],
         "Missing keys warn; ?? supplies a default.",
         "Guard array access."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "loop-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------------------------ L6 functions
def l6(bank, lesson, pos):
    data = [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8),
            (15, 2), (8, 7)]
    for i, (a, b) in enumerate(data):
        bank.output(lesson, "func-return",
                    f"<?php function add($x, $y) {{ return $x + $y; }} "
                    f"echo add({a}, {b});", a + b, nd(a + b),
                    f"add returns {a} + {b} = {a+b}, which echo prints.",
                    "Return value flows to echo.", diff(pos, i))
    defaults = [("Mina", None), ("Omar", "Dr"), ("Sara", None), ("Liam", "Mr"),
                ("Nour", None), ("Emma", "Ms"), ("Karim", None),
                ("Layla", "Prof"), ("Noah", None)]
    for i, (name, title) in enumerate(defaults):
        call = f"greet('{name}')" if title is None else f"greet('{name}', '{title}')"
        out = f"{title or 'Hello'}, {name}"
        bank.output(lesson, "func-default-params",
                    f"<?php function greet($name, $title = 'Hello') "
                    f"{{ return \"$title, $name\"; }} echo {call};", out,
                    sd(out, f"Hello, {name}" if title else f"Hi, {name}",
                       f"{name}, {title or 'Hello'}", "Error"),
                    "Omitted arguments take their default value; supplied ones override it.",
                    "Default versus supplied.", diff(pos, i))
    typed = [(6, 7), (9, 3), (12, 12), (5, 8), (20, 4), (11, 2), (7, 7),
             (14, 3), (9, 9)]
    for i, (a, b) in enumerate(typed):
        bank.output(lesson, "func-type-declarations",
                    f"<?php function area(int $w, int $h): int "
                    f"{{ return $w * $h; }} echo area({a}, {b});", a * b,
                    nd(a * b),
                    f"Typed parameters accept ints; {a} * {b} = {a*b} matches the int return type.",
                    "Multiply width by height.", diff(pos, i))
    arrows = [(3, 2), (5, 4), (10, 1), (7, 7), (2, 9), (6, 3), (8, 5),
              (4, 4), (11, 6)]
    for i, (a, b) in enumerate(arrows):
        bank.output(lesson, "arrow-functions",
                    f"<?php $f = fn($x) => $x * {b} + {a}; echo $f({a});",
                    a * b + a, nd(a * b + a),
                    f"The arrow function returns $x * {b} + {a}; with $x={a} that is {a*b+a}. Arrow functions capture outer variables by value automatically.",
                    "Substitute $x.", diff(pos, i))
    variadic = [[1, 2, 3], [10, 20], [5, 5, 5, 5], [100], [7, 8, 9, 10],
                [3, 3], [50, 25, 25], [1, 1, 1, 1, 1], [40, 2]]
    for i, nums in enumerate(variadic):
        args = ", ".join(map(str, nums))
        bank.output(lesson, "variadic-params",
                    f"<?php function total(...$nums) {{ return array_sum($nums); }} "
                    f"echo total({args});", sum(nums), nd(sum(nums)),
                    "...$nums collects all arguments into an array; array_sum totals them.",
                    "Collect then sum.", diff(pos, i))
    facts_n = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    import math
    for i, n in enumerate(facts_n):
        bank.output(lesson, "recursion-factorial",
                    f"<?php function fact($n) {{ return $n <= 1 ? 1 : $n * fact($n - 1); }} "
                    f"echo fact({n});", math.factorial(n), nd(math.factorial(n)),
                    f"Recursion multiplies down to the base case: {n}! = {math.factorial(n)}.",
                    "Unwind the recursive calls.", diff(pos, i))
    mc_rows = [
        ("What does a function return if it has no return statement?",
         "null", ["0", "false", "An empty string"],
         "Functions without return yield null.",
         "Implicit null."),
        ("How do named arguments work in PHP 8?",
         "f(height: 5, width: 3) passes by parameter name, any order",
         ["Arguments are sorted alphabetically", "Names must match variable names at call site",
          "Only the first argument can be named"],
         "Named arguments bind by parameter name, skipping defaults as needed.",
         "Name-based binding."),
        ("What does declare(strict_types=1) change?",
         "Scalar type declarations reject coercive conversions for calls from that file",
         ["It makes all variables typed", "It disables functions",
          "It forces return values to strings"],
         "Strict types prevent e.g. passing '5' to an int parameter from that file.",
         "No silent coercion."),
        ("How does an anonymous function capture outer variables?",
         "With use ($x) for by-value or use (&$x) for by-reference",
         ["Automatically, always by reference", "It cannot access outer variables",
          "Via global keyword only"],
         "Closures capture explicitly with use; arrow functions capture by value automatically.",
         "use clause."),
        ("What is a union type like int|string?",
         "The parameter/return may be either type",
         ["It concatenates int and string", "It is an array of types",
          "It only accepts numeric strings"],
         "Union types (PHP 8) allow multiple acceptable types.",
         "Either type accepted."),
        ("What does ?string mean as a return type?",
         "string or null",
         ["Optional parameter", "Nullable array", "String that may throw"],
         "?T is shorthand for T|null.",
         "Nullable type."),
        ("Variables defined inside a function are...",
         "Local to that function unless returned or referenced",
         ["Global automatically", "Shared with all functions",
          "Stored in $_GLOBALS always"],
         "Function scope is local; globals need explicit access.",
         "Local scope."),
        ("What does the void return type promise?",
         "The function returns nothing (no value)",
         ["It returns null explicitly usable as value", "It never ends",
          "It returns an empty array"],
         "void functions must not return a value.",
         "No return value."),
        ("Passing an array to a function and modifying the parameter...",
         "Does not modify the caller's array (copy-on-write value semantics)",
         ["Always modifies the caller's array", "Throws an error",
          "Converts it to an object"],
         "Arrays are value types in PHP; objects are handle-like.",
         "Arrays copy, objects share handle."),
    ]
    bank.facts(lesson, "func-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(data):
        choice.append((
            f"Which function definition correctly returns the product of two numbers (so product({a}, {b}) is {a*b})?",
            "function product($x, $y) { return $x * $y; }",
            ["function product($x, $y) { echo $x * $y; }",
             "function product($x, $y) { $x * $y; }",
             "def product($x, $y) { return $x * $y; }"],
            "Only the version with return gives the caller the value; echo "
            "prints but returns null.", "Return versus echo.", diff(pos, i)))
    bank.facts(lesson, "func-choice", choice)
    scenarios = [
        ("A helper computes a discount used in three places. Best design?",
         "One function returning the discounted price, called in all three places",
         ["Copy-paste the formula three times", "Echo the price inside the helper",
          "Store it in a global variable"],
         "Single definition, return value, reuse everywhere.",
         "DRY with return values.", 1),
        ("A function needs an optional currency defaulting to USD. Best signature?",
         "function price($amount, $currency = 'USD')",
         ["function price($currency = 'USD', $amount)",
          "function price($amount, $currency) with no default and null checks everywhere",
          "Use a global $currency"],
         "Optional parameters with defaults come last.",
         "Defaults last.", 1),
        ("Callers pass arguments in confusing order for a report function. PHP 8 remedy?",
         "Named arguments at call sites",
         ["More positional parameters", "Global variables",
          "Echoing parameter names"],
         "Named arguments make call sites self-documenting.",
         "Name the arguments.", 2),
        ("A callback transforms each price. Concise PHP 8 form?",
         "fn($p) => $p * 1.2",
         ["function with use and return for a one-liner is required",
          "A string 'multiply'", "A global function only"],
         "Arrow functions are concise and capture by value.",
         "Arrow function.", 2),
        ("A function must modify the caller's counter variable. Options?",
         "Pass by reference &$counter, or better return the new value",
         ["Pass normally and hope", "Use echo", "Rename the variable"],
         "References alias; returning values is usually cleaner.",
         "Reference or return.", 2),
        ("Input validation fails inside a helper. Best signalling?",
         "Throw an InvalidArgumentException with a clear message",
         ["Echo 'error' and continue", "Return a magic -999 silently",
          "Exit the script"],
         "Exceptions let callers decide handling; echo corrupts output.",
         "Throw, do not echo.", 2),
        ("A pure calculation function is hard to test because it reads $_POST directly. Fix?",
         "Pass values as parameters; read superglobals at the edge",
         ["Mock $_POST in every test forever", "Echo inputs for debugging",
          "Make it global"],
         "Parameterised pure functions are trivially testable.",
         "Inject inputs.", 3),
        ("Two functions differ only by a multiplier constant. Best refactor?",
         "One function taking the multiplier as a parameter",
         ["Keep duplicating with new names", "Use eval", "Use variable variables"],
         "Parameterise the varying part.",
         "Extract the difference.", 2),
        ("A recursive tree walk risks deep call stacks on huge input. Consideration?",
         "PHP has no tail-call optimisation; consider an explicit stack/iteration for very deep data",
         ["PHP optimises tail calls automatically", "Recursion is always faster",
          "Increase echo buffer"],
         "Deep recursion can exhaust memory/stack in PHP.",
         "No tail-call optimisation.", 3),
    ]
    bank.scenarios(lesson, "func-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("A function without return returns null.", True,
         "Implicit null return.", "No return, null."),
        ("Arrow functions capture outer variables by value automatically.", True,
         "fn captures used variables by value.", "Automatic capture."),
        ("Default parameter values must come after required parameters.", True,
         "Required-after-optional is effectively required (deprecated pattern).",
         "Defaults last."),
        ("Named arguments can skip optional parameters.", True,
         "You can name only the ones you set.", "Skip defaults."),
        ("Passing an object to a function copies the whole object.", False,
         "The handle is copied; both refer to the same object.",
         "Handle semantics."),
        ("strict_types affects calls made from the file where it is declared.", True,
         "It applies per-file at the call site.", "Call-site file."),
        ("A void function may return null explicitly with return null;.", False,
         "void forbids returning a value; bare return; is allowed.",
         "No value allowed."),
        ("Variadic ...$args collects extra arguments into an array.", True,
         "That is exactly its purpose.", "Collect extras."),
        ("Function names in PHP are case-insensitive.", True,
         "add() and ADD() call the same function.", "Case-insensitive names."),
    ]
    bank.truths(lesson, "func-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("function add($a, $b) { $a + $b; } echo add(2, 3);",
         "Add return: return $a + $b;",
         ["Echo inside and keep no return for reuse", "Rename add",
          "Add a semicolon after the function"],
         "Without return the function yields null; echo prints nothing.",
         "Missing return."),
        ("function greet($title = 'Hi', $name) { return \"$title $name\"; }",
         "Put required $name first, optional $title last",
         ["Remove the default only in calls", "Swap echo labels",
          "Make $name global"],
         "Optional parameters must follow required ones.",
         "Parameter order."),
        ("$tax = 0.2; $f = function($p) { return $p * (1 + $tax); };",
         "Capture with use ($tax) or use an arrow function",
         ["Rename $tax inside", "Echo $tax first", "Declare $tax twice"],
         "Anonymous functions do not auto-capture; $tax is undefined inside.",
         "Missing use clause."),
        ("function fact($n) { return $n * fact($n - 1); } echo fact(3);",
         "Add a base case: if ($n <= 1) return 1;",
         ["Call fact(0) instead", "Echo inside", "Remove return"],
         "Without a base case recursion never stops.",
         "Missing base case."),
        ("function setName($user, $name) { $user['name'] = $name; } // caller array unchanged",
         "Return the modified array or pass by reference &$user",
         ["Echo $user", "Use global $user", "Rename the function"],
         "Arrays are copied on pass; modifications stay local.",
         "Array copy semantics."),
        ("declare(strict_types=1); function f(int $x) {} f('5');",
         "Pass an int f(5) or cast explicitly; strict types reject '5'",
         ["Remove the type to keep coercion everywhere",
          "Quote 5 differently", "Call F('5') in uppercase"],
         "Strict types throw TypeError for string-to-int coercion.",
         "Strict scalar types."),
        ("function price(): string { return 42; } // with strict_types=1",
         "Return a string '42' or change return type to int",
         ["Echo 42 instead", "Remove the function name",
          "Add parentheses"],
         "Return type must match under strict types.",
         "Return type mismatch."),
        ("$result = add(2, 3); function add($a, $b) { return $a + $b; } // teammate says order errors",
         "No bug for top-level function declarations: PHP registers them before execution",
         ["Functions must always be defined before any call in the file",
          "Move echo before the call", "Rename add to Add"],
         "Unconditionally declared functions are available throughout the file.",
         "Hoisting of declarations."),
        ("function counter() { static $n = 0; return ++$n; } // resets expected each call",
         "Static locals persist between calls; use a plain local if reset is wanted",
         ["Add global $n", "Echo $n", "Remove return"],
         "static variables retain value across calls: 1, 2, 3...",
         "Static persistence."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "func-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# --------------------------------------------------------------- L7 arrays
def l7(bank, lesson, pos):
    arrays = [[4, 7, 9], [10, 20, 30, 40], [5, 3, 8], [100, 200],
              [1, 2, 3, 4, 5], [9, 9, 9], [7, 14, 21, 28], [3, 6, 9, 12],
              [50, 40, 30]]
    for i, arr in enumerate(arrays):
        idx = i % len(arr)
        bank.output(lesson, "array-index",
                    f"<?php $scores = [{', '.join(map(str, arr))}]; "
                    f"echo $scores[{idx}];", arr[idx], nd(arr[idx]),
                    f"Indexes start at 0, so index {idx} holds {arr[idx]}.",
                    "Zero-based indexing.", diff(pos, i))
    for i, arr in enumerate(arrays):
        bank.output(lesson, "array-count-sum",
                    f"<?php $a = [{', '.join(map(str, arr))}]; "
                    f"echo count($a) . ':' . array_sum($a);",
                    f"{len(arr)}:{sum(arr)}",
                    sd(f"{len(arr)}:{sum(arr)}", f"{sum(arr)}:{len(arr)}",
                       f"{len(arr)}:{sum(arr)+1}", f"{len(arr)-1}:{sum(arr)}"),
                    f"count gives {len(arr)} elements; array_sum totals {sum(arr)}.",
                    "Count and sum separately.", diff(pos, i))
    appends = [( [1, 2], 3), ([5], 9), ([], 7), ([10, 20, 30], 40),
               ([3, 3], 3), ([8, 6], 4), ([1], 2), ([9, 8, 7], 6),
               ([2, 4, 6], 8)]
    for i, (arr, extra) in enumerate(appends):
        new = arr + [extra]
        bank.output(lesson, "array-append",
                    f"<?php $a = [{', '.join(map(str, arr))}]; $a[] = {extra}; "
                    f"echo implode(',', $a);", ",".join(map(str, new)),
                    sd(",".join(map(str, new)), ",".join(map(str, arr)),
                       ",".join(map(str, [extra] + arr)),
                       ",".join(map(str, new[::-1]))),
                    "$a[] appends at the next integer index.",
                    "Append goes last.", diff(pos, i))
    for i, arr in enumerate(arrays):
        s = sorted(arr)
        bank.output(lesson, "array-sort",
                    f"<?php $a = [{', '.join(map(str, arr))}]; sort($a); "
                    f"echo implode(',', $a);", ",".join(map(str, s)),
                    sd(",".join(map(str, s)), ",".join(map(str, arr)),
                       ",".join(map(str, s[::-1])),
                       ",".join(map(str, sorted(arr, key=str)))),
                    "sort orders values ascending and reindexes from 0.",
                    "Ascending numeric order.", diff(pos, i))
    searches = [([1, 2, 3], 2), ([5, 10, 15], 7), (["a", "b"], "b"),
                ([0, 1], "0"), ([1, 2], "1"), (["x", "y"], "z"),
                ([3, 6, 9], 9), ([True, False], 1), ([2, 4], 4)]
    # last-but-one uses loose in_array: 1 == true is true in PHP
    for i, (arr, needle) in enumerate(searches):
        strict = i % 2 == 0
        def php_repr(v):
            return f"'{v}'" if isinstance(v, str) else str(v).lower() if isinstance(v, bool) else str(v)
        if strict:
            found = any(type(x) is type(needle) and x == needle for x in arr)
        else:
            # loose: numeric string equals int; 1 == true
            def loose_eq(x, y):
                if isinstance(x, bool) or isinstance(y, bool):
                    return bool(x) == bool(y)
                return str(x) == str(y)
            found = any(loose_eq(x, needle) for x in arr)
        out = "found" if found else "missing"
        bank.output(lesson, "array-in-array",
                    f"<?php $a = [{', '.join(php_repr(x) for x in arr)}]; "
                    f"echo in_array({php_repr(needle)}, $a{', true' if strict else ''}) "
                    f"? 'found' : 'missing';", out,
                    sd(out, "missing" if found else "found", "Error", "1"),
                    ("Strict in_array (third argument true) also checks types."
                     if strict else
                     "Loose in_array juggles types when comparing."),
                    "Strict versus loose search.", diff(pos, i))
    stacks = [([1, 2, 3], "pop"), ([5, 6], "shift"), ([9, 8, 7], "pop"),
              ([1, 2], "unshift0"), ([4, 5, 6], "shift"), ([10, 20], "pop"),
              ([3, 1, 4], "unshift0"), ([7], "pop"), ([2, 4, 6, 8], "shift")]
    for i, (arr, op) in enumerate(stacks):
        a = list(arr)
        if op == "pop":
            val = a.pop(); code_op = "$v = array_pop($a);"
        elif op == "shift":
            val = a.pop(0); code_op = "$v = array_shift($a);"
        else:
            val = 0; a = [0] + a; code_op = "array_unshift($a, 0); $v = $a[0];"
        out = f"{val}|{','.join(map(str, a))}"
        bank.output(lesson, "array-stack-queue",
                    f"<?php $a = [{', '.join(map(str, arr))}]; {code_op} "
                    f"echo $v . '|' . implode(',', $a);", out,
                    sd(out, f"{val}|{','.join(map(str, arr))}",
                       out[::-1], f"{','.join(map(str, a))}|{val}"),
                    "array_pop removes from the end, array_shift from the "
                    "start (reindexing), array_unshift prepends.",
                    "Which end is affected?", diff(pos, i))
    mc_rows = [
        ("What is the first index of a PHP list array?", "0",
         ["1", "-1", "It has no indexes"],
         "PHP arrays are ordered maps; list indexes start at 0.",
         "Zero-based."),
        ("What does $a[] = $x do?",
         "Appends $x at the next integer index",
         ["Replaces the first element", "Creates a nested array always",
          "Errors if $a exists"],
         "Empty brackets append.",
         "Append syntax."),
        ("Difference between sort() and asort()?",
         "sort reindexes; asort preserves keys",
         ["asort sorts descending", "sort preserves keys",
          "They are identical"],
         "asort keeps key association, vital for associative arrays.",
         "Key preservation."),
        ("What does array_push return?",
         "The new count of the array",
         ["The pushed value", "true always", "The array itself"],
         "array_push returns the new element count.",
         "Count, not value."),
        ("How do you check a key exists even if its value is null?",
         "array_key_exists($k, $a)",
         ["isset($a[$k])", "empty($a[$k])", "in_array($k, $a)"],
         "isset returns false for null values; array_key_exists does not.",
         "Null value distinction."),
        ("What does implode do with a nested array element?",
         "Raises a warning / converts to 'Array' string in older style; nested arrays need handling",
         ["Flattens automatically", "JSON-encodes it", "Skips it silently always"],
         "implode expects scalar elements; arrays cause 'Array to string conversion' warnings.",
         "Scalars only."),
        ("Which creates an array of 1..5?",
         "range(1, 5)", ["array(1..5)", "[1..5]", "list(1, 5)"],
         "range generates sequences inclusively.",
         "range function."),
        ("What does unset($a[1]) do to indexes?",
         "Removes that element, leaving a gap (no reindexing)",
         ["Reindexes the rest", "Removes the whole array",
          "Sets it to null but keeps count same"],
         "unset leaves other keys untouched; use array_values to reindex.",
         "Gap remains."),
        ("PHP arrays are best described as...",
         "Ordered maps (key-value pairs preserving insertion order)",
         ["Fixed-size typed lists", "Sets with unique values",
          "Linked lists only"],
         "One array type serves lists and dictionaries.",
         "Ordered map."),
    ]
    bank.facts(lesson, "array-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, arr in enumerate(arrays):
        choice.append((
            f"Given $a = [{', '.join(map(str, arr))}], which expression gives the last element ({arr[-1]})?",
            "$a[count($a) - 1]",
            ["$a[count($a)]", "$a[-1] in all PHP versions as last element",
             "$a[last]"],
            "Last index is count-1. (PHP arrays do not support Python-style -1 indexing.)",
            "Count minus one.", diff(pos, i)))
    bank.facts(lesson, "array-choice", choice)
    scenarios = [
        ("You need the highest score from a list. Best?",
         "max($scores)", ["sort then echo the array", "count($scores)",
                           "array_sum($scores)"],
         "max returns the largest value directly.",
         "Built-in maximum.", 1),
        ("Removing duplicate tags while keeping first occurrences. Best?",
         "array_unique($tags) then array_values if reindexing needed",
         ["sort($tags) only", "unset duplicates manually by guessing indexes",
          "implode then explode"],
         "array_unique keeps first occurrence and preserves keys.",
         "Unique plus reindex.", 2),
        ("Checking membership where '1' must not match 1. Best?",
         "in_array($x, $a, true) with strict flag",
         ["in_array($x, $a) loose", "array_search without strict",
          "== comparisons in a loop"],
         "Strict flag prevents type juggling matches.",
         "Strict search.", 2),
        ("A queue processes oldest first. Which operations fit?",
         "Append with $q[] and remove with array_shift (or use SplQueue for scale)",
         ["array_pop for oldest", "sort before each removal",
          "unset random indexes"],
         "FIFO: add at end, take from front. array_shift reindexes, so large queues prefer SplQueue.",
         "First in, first out.", 3),
        ("Displaying a list as 'a, b, c' in a page. Best?",
         "implode(', ', $items) with escaping per item",
         ["echo $items", "print_r for end users", "var_dump"],
         "implode formats; escape values for HTML safety.",
         "Join and escape.", 2),
        ("An index might not exist. Safe access with default?",
         "$a[$i] ?? 'default'",
         ["$a[$i] directly", "empty($a) check only", "@$a[$i] suppression as habit"],
         "?? avoids undefined-index warnings cleanly.",
         "Null coalescing guard.", 1),
        ("Sorting products by price while keeping their IDs as keys. Best?",
         "asort on price map, or usort with a comparator on records",
         ["sort() which discards IDs", "shuffle", "ksort by ID"],
         "Key-preserving sort keeps the ID association.",
         "Preserve keys.", 2),
        ("Merging two lists where later values should append, not overwrite. Best?",
         "array_merge($a, $b) for lists (numeric keys reindex/append)",
         ["$a + $b which keeps left values for duplicate numeric keys",
          "implode both", "sort both"],
         "array_merge appends numeric-keyed values; + keeps left operand's.",
         "Merge versus union.", 3),
        ("Counting occurrences of each status. Best?",
         "array_count_values($statuses)",
         ["Manual echo counting", "array_sum", "sort and guess"],
         "array_count_values tallies frequencies.",
         "Frequency map.", 2),
    ]
    bank.scenarios(lesson, "array-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("PHP list indexes start at 0.", True, "First element is index 0.",
         "Zero-based."),
        ("$a[-1] returns the last element in PHP.", False,
         "Negative keys are just keys; no Python-style indexing.",
         "No negative indexing."),
        ("sort() reindexes numeric keys from 0.", True,
         "sort discards original keys.", "Reindexing sort."),
        ("array_merge renumbers integer keys.", True,
         "Integer keys are appended/renumbered; string keys overwrite.",
         "Merge rules."),
        ("The + union operator keeps values from the left array for duplicate keys.", True,
         "Left operand wins in union.", "Left wins."),
        ("count([]) is 0.", True, "Empty array has zero elements.", "Count."),
        ("isset($a['k']) is true when the value is null.", False,
         "isset is false for null; use array_key_exists.", "Null check."),
        ("foreach preserves insertion order.", True,
         "PHP arrays are ordered maps.", "Insertion order."),
        ("echo on an array prints its elements comma-separated.", False,
         "It triggers 'Array to string conversion' warning and prints Array.",
         "Use implode/print_r."),
    ]
    bank.truths(lesson, "array-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$a = [10, 20, 30]; echo $a[3];",
         "Use $a[2] for the last element (indexes 0..2)",
         ["Add a fourth element silently", "Use $a[-1]",
          "Echo count($a)"],
         "Index 3 is out of bounds; last index is count-1.",
         "Off-by-one index."),
        ("echo $items; // $items is an array",
         "Use implode(', ', $items) or print_r for debugging",
         ["Add quotes around $items", "Use .= ", "Rename to $item"],
         "Echoing an array warns and prints 'Array'.",
         "Array to string."),
        ("sort($pricesById); // IDs as keys were lost",
         "Use asort() to preserve keys",
         ["Use shuffle", "Use ksort on values", "Echo keys first only"],
         "sort reindexes, destroying ID association.",
         "Key preservation."),
        ("if (in_array('1', [1, 2])) { grant(); } // strictness required",
         "Add strict flag: in_array('1', [1, 2], true)",
         ["Use == in_array", "Quote the array", "Remove grant"],
         "Loose in_array matches '1' with 1.",
         "Strict membership."),
        ("unset($a[0]); echo $a[0]; // expected reindexed first element",
         "Reindex with $a = array_values($a) after unset",
         ["Use $a[-1]", "Sort with asort", "Echo count"],
         "unset leaves a gap; index 0 no longer exists.",
         "Gap after unset."),
        ("$merged = $a + $b; // expected appended lists, got left values kept",
         "Use array_merge($a, $b) to append numeric-keyed values",
         ["Use implode", "Swap operands only", "Use sort"],
         "Union + keeps left values for duplicate numeric keys.",
         "Union versus merge."),
        ("for ($i = 0; $i <= count($a); $i++) { echo $a[$i]; }",
         "Use $i < count($a)",
         ["Use $i <= count($a) + 1", "Start at 1 with <=",
          "Remove echo"],
         "<= count runs one past the last index.",
         "Loop bound."),
        ("$a = [1,2,3]; $b = $a; $b[] = 4; echo count($a); // expected 4",
         "Arrays copy on assignment; modify $a directly or use reference",
         ["Echo count($b) and keep expecting $a changed",
          "Use == assignment", "Sort $a"],
         "$b is a copy; appending does not affect $a (count stays 3).",
         "Array value semantics."),
        ("if (isset($config['debug'])) { } // debug set to null intentionally, check fails",
         "Use array_key_exists('debug', $config)",
         ["Use empty()", "Remove the key", "Cast to bool"],
         "isset is false for null values even when key exists.",
         "Existence versus null."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "array-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------- L8 classes & promotion
def l8(bank, lesson, pos):
    people = [(NAMES[i], 1 + i) for i in range(9)]
    for i, (name, level) in enumerate(people):
        bank.output(lesson, "class-promotion",
                    "<?php class User { public function __construct("
                    "public readonly string $name, public int $level = 1) {} }\n"
                    f"$u = new User('{name}', {level}); echo $u->name . ':' . $u->level;",
                    f"{name}:{level}",
                    sd(f"{name}:{level}", f"{level}:{name}", name,
                       f"{name}:1"),
                    "Constructor promotion declares and initialises the typed "
                    "properties from the arguments.",
                    "Promoted params become properties.", diff(pos, i))
    products = [(ITEMS[i], 10 + 5 * i, 2 + (i % 4)) for i in range(9)]
    for i, (item, price, qty) in enumerate(products):
        bank.output(lesson, "class-method",
                    "<?php class CartItem { public function __construct("
                    "public string $item, public int $price, public int $qty) {}\n"
                    "public function total(): int { return $this->price * $this->qty; } }\n"
                    f"$c = new CartItem('{item}', {price}, {qty}); echo $c->total();",
                    price * qty, nd(price * qty),
                    f"$this refers to the object; total multiplies {price} by {qty}.",
                    "Use $this->property.", diff(pos, i))
    counters = [1, 5, 10, 0, 3, 7, 12, 2, 9]
    for i, start in enumerate(counters):
        bank.output(lesson, "class-encapsulation",
                    "<?php class Counter { private int $n; "
                    f"public function __construct() {{ $this->n = {start}; }}\n"
                    "public function inc(): void { $this->n++; }\n"
                    "public function value(): int { return $this->n; } }\n"
                    "$c = new Counter(); $c->inc(); $c->inc(); echo $c->value();",
                    start + 2, nd(start + 2),
                    "Private state changes only through methods; two inc() calls add 2.",
                    "Track private state via methods.", diff(pos, i))
    animals = [("Dog", "Woof"), ("Cat", "Meow"), ("Cow", "Moo"),
               ("Duck", "Quack"), ("Lion", "Roar"), ("Frog", "Ribbit"),
               ("Bee", "Buzz"), ("Owl", "Hoot"), ("Pig", "Oink")]
    for i, (animal, sound) in enumerate(animals):
        bank.output(lesson, "class-inheritance",
                    "<?php class Animal { public function speak(): string "
                    "{ return '...'; } }\n"
                    f"class {animal} extends Animal {{ public function speak(): string "
                    f"{{ return '{sound}'; }} }}\n"
                    f"$a = new {animal}(); echo $a->speak();", sound,
                    sd(sound, "...", animal, "Error"),
                    f"{animal} overrides speak(), so the subclass version runs.",
                    "Override wins.", diff(pos, i))
    statics = [(3, 4), (5, 5), (10, 2), (7, 8), (6, 6), (9, 1), (12, 3),
               (4, 11), (8, 8)]
    for i, (a, b) in enumerate(statics):
        bank.output(lesson, "class-static",
                    "<?php class MathUtil { public static function add(int $x, int $y): int "
                    "{ return $x + $y; } }\n"
                    f"echo MathUtil::add({a}, {b});", a + b, nd(a + b),
                    "Static methods are called on the class with ::, no instance needed.",
                    "ClassName::method().", diff(pos, i))
    consts = [("MAX_USERS", 100), ("TAX_RATE", 20), ("PAGE_SIZE", 25),
              ("TIMEOUT", 30), ("VERSION", 3), ("LIMIT", 50),
              ("RETRIES", 3), ("PORT", 8080), ("DAYS", 7)]
    for i, (cname, val) in enumerate(consts):
        bank.output(lesson, "class-constants",
                    f"<?php class Config {{ public const {cname} = {val}; }}\n"
                    f"echo Config::{cname};", val, nd(val),
                    "Class constants are accessed with ClassName::CONSTANT.",
                    "Double-colon access.", diff(pos, i))
    mc_rows = [
        ("What does constructor property promotion do?",
         "Declares a property and assigns the constructor argument to it in one place",
         ["Promotes the class to a higher namespace", "Makes properties static",
          "Copies the object"],
         "public function __construct(public string $name) creates and fills $this->name.",
         "Declare plus assign."),
        ("What does readonly mean for a promoted property?",
         "It can be initialised once (in constructor) and not modified afterwards",
         ["It is private automatically", "It can never be read outside",
          "It is a constant shared by all instances"],
         "readonly properties are write-once after initialisation.",
         "Write once."),
        ("Difference between private and protected?",
         "private: only this class; protected: this class and subclasses",
         ["protected: only this class", "They are identical",
          "private members are inherited and accessible in subclasses directly"],
         "protected widens access to subclasses.",
         "Subclass access."),
        ("What does final class mean?",
         "It cannot be extended",
         ["It cannot be instantiated", "Its methods are all static",
          "It is deleted after use"],
         "final prevents inheritance; final method prevents overriding.",
         "No extension."),
        ("What is an abstract class?",
         "A class that cannot be instantiated directly and may declare abstract methods subclasses must implement",
         ["A class with no methods", "An interface with properties",
          "A class that is always static"],
         "Abstract classes provide partial implementation plus contracts.",
         "Partial blueprint."),
        ("How do you call the parent constructor from a subclass?",
         "parent::__construct(...)",
         ["super::__construct(...)", "$this->parent()", "ClassName->construct()"],
         "PHP uses parent:: for the superclass.",
         "parent:: syntax."),
        ("Assigning $b = $a where $a is an object, then modifying $b->x...",
         "Also changes $a->x, because both handles refer to the same object",
         ["Leaves $a unchanged (deep copy)", "Throws an error",
          "Converts $a to an array"],
         "Objects are handled by reference-like handles; clone for a copy.",
         "Shared object."),
        ("What does clone do?",
         "Creates a shallow copy of the object",
         ["Deep-copies nested objects automatically", "Aliases the object",
          "Serialises the object"],
         "clone copies properties; nested objects remain shared unless __clone handles them.",
         "Shallow copy."),
        ("Typed property public int $level; accessed before initialisation...",
         "Throws an Error (must not be accessed before initialisation)",
         ["Returns 0", "Returns null", "Returns empty string"],
         "Uninitialised typed properties error on read; give a default or initialise in constructor.",
         "Uninitialised typed property."),
    ]
    bank.facts(lesson, "oop-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, name in enumerate(NAMES[:9]):
        choice.append((
            f"For a {name} user record, which class correctly uses promotion for a readonly name and an int level defaulting to 1?",
            "class User { public function __construct(public readonly string $name, public int $level = 1) {} }",
            ["class User { public function __construct(readonly $name, $level) {} }",
             "class User { public readonly $name = $name; }",
             "class User extends Promotion { public string $name; }"],
            "Promoted parameters need visibility (and type) in the constructor signature.",
            "Visibility in constructor.", diff(pos, i)))
    bank.facts(lesson, "oop-choice", choice)
    scenarios = [
        ("A User's email must never change after creation but be readable. Best?",
         "public readonly string $email promoted in constructor",
         ["public string $email anyone can set", "private with a setter",
          "A global constant per user"],
         "readonly enforces write-once at language level.",
         "Immutable property.", 2),
        ("Bank account balance must not be set arbitrarily. Best design?",
         "Private property with deposit/withdraw methods validating amounts",
         ["Public property with a comment 'be careful'",
          "Static public property", "Global variable"],
         "Encapsulation protects invariants.",
         "Guard the invariant.", 2),
        ("Several classes share a greet() implementation but are unrelated. Later lesson tool?",
         "A trait (or a shared service via composition)",
         ["Multiple inheritance", "Copy-paste forever", "Global function with echo"],
         "PHP has single inheritance; traits/composition share behaviour.",
         "Traits or composition.", 2),
        ("Creating objects with many optional settings is unwieldy. Pattern?",
         "Named arguments or a builder / static factory method",
         ["Ten positional booleans", "Global config array mutated everywhere",
          "Echo the settings"],
         "Named arguments and factories clarify construction.",
         "Readable construction.", 3),
        ("A subclass must run parent setup plus its own. Correct approach?",
         "Override __construct and call parent::__construct(...)",
         ["Skip parent constructor silently", "Call $this->__construct() recursively",
          "Make parent properties public and set them manually always"],
         "Explicit parent call preserves base invariants.",
         "Chain constructors.", 2),
        ("Two variables must hold independent copies of an object. Best?",
         "clone the object (and deep-copy nested objects in __clone if needed)",
         ["Assign $b = $a", "Serialise to string for display",
          "Use == comparison"],
         "Assignment shares the handle; clone copies.",
         "Clone for independence.", 2),
        ("A value object like Money should be immutable. Design?",
         "Readonly properties; operations return new Money instances",
         ["Public mutable amount", "Static amount shared by all",
          "Setter that echoes warnings"],
         "Immutable value objects are predictable and safe to share.",
         "New instance per change.", 3),
        ("Checking an object is an instance of a class or subclass. Operator?",
         "$obj instanceof User",
         ["$obj is User", "typeof $obj == User", "$obj === User"],
         "instanceof tests class/interface membership including subclasses.",
         "instanceof operator.", 1),
        ("A method should only be callable by subclasses, not the public. Visibility?",
         "protected", ["private", "public", "static public"],
         "protected = class + subclasses.",
         "Subclass-only access.", 1),
    ]
    bank.scenarios(lesson, "oop-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Constructor promotion requires a visibility modifier on the parameter.", True,
         "Without visibility it is a plain parameter, not a property.",
         "Visibility promotes."),
        ("readonly properties can be reassigned inside any method.", False,
         "Only initialisation (typically constructor) may write them.",
         "Write once."),
        ("PHP supports multiple class inheritance with extends A, B.", False,
         "Single inheritance; use interfaces/traits for more.",
         "One parent class."),
        ("$this is available inside static methods.", False,
         "Static methods have no instance, so no $this.",
         "No instance, no $this."),
        ("A final method cannot be overridden by subclasses.", True,
         "final locks the implementation.",
         "Locked method."),
        ("Abstract classes can be instantiated with new.", False,
         "Only concrete subclasses can be instantiated.",
         "Blueprint only."),
        ("Object assignment copies the handle, not the object.", True,
         "Both variables refer to the same object.",
         "Shared handle."),
        ("Typed properties default to null automatically.", False,
         "They are uninitialised until assigned (unless nullable with default).",
         "Uninitialised state."),
        ("Class constants are accessed with :: and no dollar sign.", True,
         "Config::MAX style.", "Double colon."),
    ]
    bank.truths(lesson, "oop-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("class User { public function __construct(public readonly string $name) {} } $u = new User('Sara'); $u->name = 'Mina';",
         "readonly cannot be reassigned; create a new User or drop readonly if mutation is intended",
         ["Add a setter that writes readonly anyway", "Make name static",
          "Echo the name first"],
         "Writing a readonly property after initialisation throws an Error.",
         "Readonly write."),
        ("class Counter { private int $n = 0; } $c = new Counter(); echo $c->n;",
         "Add a public getter method; private properties are not accessible outside",
         ["Make echo a friend", "Use $c->n with parentheses",
          "Rename n to $n"],
         "Private access from outside throws an Error.",
         "Visibility violation."),
        ("class A { public function hi() { echo $this->name; } } A::hi();",
         "Instantiate first: (new A())->hi(); or make hi static without $this",
         ["Add global $this", "Call hi() as plain function",
          "Make name static and keep $this"],
         "Non-static methods need an instance; $this is unavailable statically.",
         "Instance required."),
        ("class Child extends Parent { public function __construct() { /* parent setup skipped */ } }",
         "Call parent::__construct() to initialise base state",
         ["Call $this->parent()", "Remove extends", "Make Parent final"],
         "Overriding constructor replaces parent's; chain explicitly.",
         "Constructor chaining."),
        ("class User { public int $level; } $u = new User(); echo $u->level;",
         "Initialise via constructor/default: public int $level = 1;",
         ["Echo with quotes", "Use isset to print it",
          "Make level static"],
         "Uninitialised typed property access throws an Error.",
         "Initialise typed props."),
        ("final class Service {} class MyService extends Service {}",
         "Remove final if extension is intended, or use composition instead",
         ["Add abstract to Service", "Rename MyService",
          "Make Service an interface with properties"],
         "Final classes cannot be extended.",
         "Final means no subclass."),
        ("$a = new User('Sara'); $b = $a; $b->level = 9; echo $a->level; // expected 1",
         "Use clone for an independent copy: $b = clone $a;",
         ["Use == assignment", "Echo $b only", "Make level readonly and keep sharing"],
         "Assignment shares the object handle, so $a->level is 9.",
         "Shared handle."),
        ("class MathUtil { public static function add($x,$y){ return $x+$y; } } $m = new MathUtil(); echo $m->add(1,2); // teammate claims error",
         "No fatal error: static methods can be called via instance, but MathUtil::add() is the clear convention",
         ["Static methods require two instances", "Remove return",
          "Rename add"],
         "Instance call of static method works but is discouraged style.",
         "Works, poor style."),
        ("abstract class Shape { abstract public function area(): float; } $s = new Shape();",
         "Instantiate a concrete subclass implementing area()",
         ["Add parentheses to Shape", "Make area static",
          "Echo Shape"],
         "Abstract classes cannot be instantiated.",
         "Concrete subclass needed."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "oop-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------- L9 associative arrays & pipelines
def l9(bank, lesson, pos):
    users = [(NAMES[i], ROLES[i], 20 + i) for i in range(9)]
    for i, (name, role, age) in enumerate(users):
        bank.output(lesson, "assoc-access",
                    f"<?php $user = ['name' => '{name}', 'role' => '{role}', "
                    f"'age' => {age}]; echo $user['name'] . ' (' . $user['role'] . ')';",
                    f"{name} ({role})",
                    sd(f"{name} ({role})", f"{role} ({name})", name,
                       f"{name} ({age})"),
                    "Associative arrays map string keys to values; access by key.",
                    "Key lookup.", diff(pos, i))
    maps = [([1, 2, 3], 2), ([5, 10], 3), ([2, 4, 6], 10), ([1, 1, 1], 5),
            ([3, 7], 4), ([10, 20, 30], 2), ([4, 9], 1), ([6, 6, 6], 6),
            ([2, 3, 5, 7], 3)]
    for i, (arr, mult) in enumerate(maps):
        out = ",".join(str(x * mult) for x in arr)
        bank.output(lesson, "array-map-pipeline",
                    f"<?php $nums = [{', '.join(map(str, arr))}]; "
                    f"$out = array_map(fn($n) => $n * {mult}, $nums); "
                    f"echo implode(',', $out);", out,
                    sd(out, ",".join(map(str, arr)),
                       ",".join(str(x + mult) for x in arr), out[::-1]),
                    f"array_map applies the arrow function to each element, multiplying by {mult}.",
                    "Transform each element.", diff(pos, i))
    filters = [[1, 2, 3, 4, 5, 6], [10, 15, 20, 25], [3, 6, 9, 12],
               [1, 3, 5, 7], [8, 9, 10, 11, 12], [100, 50, 25],
               [2, 4, 6, 8], [13, 14, 15, 16], [5, 10, 15, 20, 25]]
    for i, arr in enumerate(filters):
        evens = [x for x in arr if x % 2 == 0]
        shown = ",".join(map(str, evens)) if evens else "(empty)"
        bank.output(lesson, "array-filter-reindex",
                    f"<?php $nums = [{', '.join(map(str, arr))}]; "
                    "$evens = array_values(array_filter($nums, fn($n) => $n % 2 === 0)); "
                    "echo implode(',', $evens);",
                    shown,
                    sd(shown,
                       ",".join(str(x) for x in arr if x % 2 == 1),
                       ",".join(map(str, arr)), str(len(evens))),
                    "array_filter keeps evens (preserving keys); array_values reindexes. No evens means implode prints an empty string.",
                    "Keep matching, reindex.", diff(pos, i))
    reduces = [([1, 2, 3, 4], 0), ([10, 20, 30], 5), ([5, 5, 5], 0),
               ([100, 200], 50), ([2, 3, 4], 1), ([7, 8, 9], 0),
               ([1, 1, 1, 1], 10), ([40, 2], 8), ([6, 7], 100)]
    for i, (arr, init) in enumerate(reduces):
        total = init + sum(arr)
        bank.output(lesson, "array-reduce",
                    f"<?php $nums = [{', '.join(map(str, arr))}]; "
                    f"echo array_reduce($nums, fn($carry, $n) => $carry + $n, {init});",
                    total, nd(total),
                    f"array_reduce folds elements into the carry starting at {init}, totalling {total}.",
                    "Fold with initial value.", diff(pos, i))
    columns = [[(NAMES[0], 90), (NAMES[1], 80)], [(NAMES[2], 70), (NAMES[3], 60)],
               [(NAMES[4], 95), (NAMES[5], 85), (NAMES[6], 75)],
               [(NAMES[7], 50), (NAMES[8], 55)], [(NAMES[9], 88), (NAMES[10], 92)],
               [(NAMES[11], 66), (NAMES[0], 77)], [(NAMES[1], 81), (NAMES[2], 82)],
               [(NAMES[3], 73), (NAMES[4], 74), (NAMES[5], 75)],
               [(NAMES[6], 99), (NAMES[7], 98)]]
    for i, rows in enumerate(columns):
        php_rows = ", ".join(f"['name' => '{n}', 'score' => {s}]" for n, s in rows)
        out = ",".join(n for n, _ in rows)
        bank.output(lesson, "array-column",
                    f"<?php $rows = [{php_rows}]; "
                    "echo implode(',', array_column($rows, 'name'));", out,
                    sd(out, ",".join(str(s) for _, s in rows),
                       ",".join(n for n, _ in reversed(rows)), rows[0][0]),
                    "array_column extracts one key's values from a list of rows.",
                    "Extract the name column.", diff(pos, i))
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
        def php_assoc(d):
            return "[" + ", ".join(f"'{k}' => {v}" for k, v in d.items()) + "]"
        out = ",".join(f"{k}={v}" for k, v in merged.items())
        bank.output(lesson, "assoc-merge",
                    f"<?php $a = {php_assoc(a)}; $b = {php_assoc(b)}; "
                    "$m = array_merge($a, $b); "
                    "foreach ($m as $k => $v) { echo \"$k=$v,\"; }",
                    out + ",",
                    sd(out + ",", ",".join(f"{k}={v}" for k, v in {**b, **a}.items()) + ",",
                       out, ",".join(f"{k}={v}" for k, v in a.items()) + ","),
                    "array_merge: later string keys overwrite earlier ones; new keys append.",
                    "Later wins for string keys.", diff(pos, i))
    mc_rows = [
        ("What does array_filter preserve that often surprises people?",
         "Original keys, so results may have gaps until array_values reindexes",
         ["Values are sorted", "Keys become strings", "Duplicates are removed"],
         "Filtering [1,2,3,4] for evens yields keys 1 and 3.",
         "Key preservation."),
        ("Arrow function fn($n) => $n * $factor captures $factor how?",
         "Automatically by value from the enclosing scope",
         ["By reference always", "It cannot; use global", "Only via use clause"],
         "Arrow functions auto-capture by value; closures need use.",
         "Auto capture by value."),
        ("What does array_map with a single array preserve?",
         "Keys of the input array",
         ["Nothing; always reindexes", "Only string keys",
          "It sorts by value"],
         "Single-array array_map preserves keys.",
         "Keys preserved."),
        ("usort comparator must return what?",
         "Negative if $a < $b, zero if equal, positive if $a > $b (e.g. $a <=> $b)",
         ["true/false", "The larger element", "A sorted array"],
         "The spaceship operator fits comparator contracts.",
         "Three-way return."),
        ("List destructuring: ['a'=>1,'b'=>2] into variables?",
         "['a' => $a, 'b' => $b] = $arr;",
         ["list($a, $b) = $arr works by key name", "$a, $b = $arr;",
          "extract is the only way and always safe"],
         "Keyed destructuring syntax mirrors array shape.",
         "Mirror the shape."),
        ("Spread in array literals: [...$a, 99] does what?",
         "Unpacks $a's elements then appends 99 (string keys supported in PHP 8.1)",
         ["Nests $a as one element", "Sorts $a", "Converts to string"],
         "Spread unpacks elements into the new array.",
         "Unpacking."),
        ("array_reduce initial value purpose?",
         "Starting carry, also returned for empty arrays",
         ["It is ignored", "It limits iterations", "It must be 0"],
         "The initial value seeds the fold.",
         "Seed the fold."),
        ("Difference: array_merge vs + for string keys?",
         "merge: later overwrites; union +: left wins",
         ["Both later wins", "Both left wins", "merge removes duplicates by value"],
         "Opposite precedence for duplicate string keys.",
         "Precedence direction."),
        ("What does array_walk do differently from array_map?",
         "It modifies in place via callback (often by reference) and returns bool",
         ["It returns a new transformed array", "It filters elements",
          "It sorts keys"],
         "array_map returns new array; array_walk acts in place.",
         "In place versus new."),
    ]
    bank.facts(lesson, "pipeline-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, arr in enumerate(filters):
        evens = [x for x in arr if x % 2 == 0]
        choice.append((
            f"Which pipeline returns the even numbers from [{', '.join(map(str, arr))}] as a clean list [{', '.join(map(str, evens))}]?",
            "array_values(array_filter($nums, fn($n) => $n % 2 === 0))",
            ["array_map(fn($n) => $n % 2 === 0, $nums)",
             "array_filter($nums, fn($n) => $n % 2 === 1)",
             "sort(array_filter($nums, fn($n) => true))"],
            "Filter keeps evens; array_values closes key gaps. array_map would return booleans.",
            "Filter then reindex.", diff(pos, i)))
    bank.facts(lesson, "pipeline-choice", choice)
    scenarios = [
        ("Transforming product prices to include tax for display. Best?",
         "array_map with an arrow function returning taxed price",
         ["foreach echoing and mutating originals unintentionally",
          "array_filter", "sort"],
         "map expresses element-wise transformation.",
         "Transform each.", 2),
        ("Keeping only active users from a list. Best?",
         "array_filter on the active flag, reindex if needed",
         ["array_map to booleans", "array_sum", "shuffle"],
         "filter selects matching elements.",
         "Select matching.", 1),
        ("Total revenue from order amounts. Best?",
         "array_sum or array_reduce for weighted totals",
         ["count", "implode", "array_unique"],
         "Sum/reduce aggregates to one value.",
         "Aggregate.", 1),
        ("Sorting users by score descending. Best?",
         "usort with fn($a,$b) => $b['score'] <=> $a['score']",
         ["sort on whole rows hoping", "ksort by name",
          "array_reverse without sorting"],
         "Comparator defines ordering; reversed operands for descending.",
         "Comparator direction.", 2),
        ("Extracting all email addresses from user rows. Best?",
         "array_column($users, 'email')",
         ["implode users", "array_keys on rows", "foreach echo only"],
         "array_column pulls one field from each row.",
         "Column extraction.", 1),
        ("Defaults plus user overrides for config. Best merge order?",
         "array_merge($defaults, $overrides) so overrides win",
         ["array_merge($overrides, $defaults)", "$defaults + $overrides with defaults left",
          "Concatenate arrays as strings"],
         "Later string keys overwrite in array_merge.",
         "Overrides last.", 2),
        ("Grouping orders by status. Approach?",
         "foreach building $groups[$status][] = $order (or array_reduce)",
         ["sort and echo", "array_unique on orders", "implode statuses"],
         "Accumulate into keyed buckets.",
         "Bucket by key.", 3),
        ("A pipeline filters then maps; result keys look odd in JSON (object instead of array). Cause/fix?",
         "array_filter preserved keys; wrap with array_values before json_encode",
         ["JSON is broken", "Use echo instead", "Sort keys alphabetically"],
         "Non-sequential keys encode as JSON object.",
         "Reindex before encoding.", 3),
        ("Chaining many transformations on huge data repeatedly copies arrays. Consideration?",
         "Generators/lazy iteration or a single foreach pass may use less memory",
         ["More array_map calls always faster", "Echo intermediate arrays",
          "Convert to string"],
         "Each pipeline stage materialises a new array.",
         "Memory trade-off.", 3),
    ]
    bank.scenarios(lesson, "pipeline-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("array_filter preserves original keys.", True,
         "Reindex with array_values when needed.", "Key gaps."),
        ("array_map returns a new array without modifying the input.", True,
         "Input is unchanged.", "Pure transformation."),
        ("Arrow functions capture variables by reference.", False,
         "They capture by value.", "By value."),
        ("array_merge with string keys: later values overwrite earlier.", True,
         "Overrides win when placed last.", "Later wins."),
        ("The + operator on arrays appends duplicate numeric keys.", False,
         "Union keeps left values; merge appends numeric keys.",
         "Union versus merge."),
        ("usort modifies the array in place and returns bool.", True,
         "Sorting functions act in place.", "In-place sort."),
        ("array_column can index rows by another column.", True,
         "Third argument provides index key.", "Indexed column."),
        ("Destructuring can skip elements with empty slots: [, $second] = $a.", True,
         "Empty slots skip positions.", "Skip syntax."),
        ("json_encode of [1=> 'a', 3=>'b'] produces a JSON array.", False,
         "Non-sequential keys produce a JSON object.", "Key sequence matters."),
    ]
    bank.truths(lesson, "pipeline-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$evens = array_filter([1,2,3,4], fn($n) => $n % 2 === 0); echo json_encode($evens); // expected [2,4]",
         "Wrap with array_values(...) to reindex before encoding",
         ["Use json_encode with echo", "Sort evens", "Use array_map instead"],
         "Preserved keys 1,3 encode as a JSON object {\"1\":2,\"3\":4}.",
         "Reindex for JSON."),
        ("$doubled = array_map(fn($n) => $n * 2, $nums); // $nums unchanged, teammate expected mutation",
         "Assign result back: $nums = array_map(...); map does not mutate",
         ["Add & to fn", "Echo $nums louder", "Use sort"],
         "array_map returns a new array.",
         "Return value ignored."),
        ("usort($users, fn($a, $b) => $a['score'] > $b['score']);",
         "Return three-way comparison: $a['score'] <=> $b['score']",
         ["Return true always", "Return the larger user", "Echo scores"],
         "Boolean comparator breaks ordering contract.",
         "Comparator contract."),
        ("$config = array_merge($overrides, $defaults); // defaults win unexpectedly",
         "Swap order: array_merge($defaults, $overrides)",
         ["Use + with defaults left", "Remove overrides", "Sort config"],
         "Later string keys overwrite; defaults must come first.",
         "Merge order."),
        ("$factor = 2; $f = function($n) { return $n * $factor; };",
         "Add use ($factor) or switch to fn($n) => $n * $factor",
         ["Make $factor global inside echo", "Rename $n", "Remove return"],
         "Closures need explicit capture; arrow functions auto-capture.",
         "Capture rule."),
        ("$total = array_reduce($nums, fn($c, $n) => $c + $n); // empty array gives null, expected 0",
         "Provide initial value: array_reduce($nums, ..., 0)",
         ["Echo total", "Use count", "Sort nums"],
         "Without initial, empty input returns null.",
         "Seed the fold."),
        ("foreach ($rows as $row) { $names[] = $row['name']; } // some rows lack name",
         "Guard: $row['name'] ?? null, or filter rows first",
         ["Echo row", "Use break", "Rename name key everywhere blindly"],
         "Missing keys warn; guard access.",
         "Guard keys."),
        ("$sorted = sort($nums); echo implode(',', $sorted);",
         "sort() returns bool and sorts in place; use $nums after sort($nums)",
         ["Echo sort result as array", "Use asort return value as array",
          "Remove implode"],
         "Sorting functions return bool, not the array.",
         "In-place return."),
        ("['a' => $a, 'b' => $b] = ['a' => 1]; echo $b;",
         "Guard missing key or provide default before destructuring; $b warns/null",
         ["Echo $a twice", "Rename $b", "Use list() by name"],
         "Destructuring a missing key raises warning and assigns null.",
         "Missing key."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "pipeline-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# ---------------------------------------- L10 interfaces, traits, enums
def l10(bank, lesson, pos):
    statuses = [("Pending", "pending"), ("Paid", "paid"),
                ("Shipped", "shipped"), ("Cancelled", "cancelled"),
                ("Refunded", "refunded"), ("Draft", "draft"),
                ("Published", "published"), ("Archived", "archived"),
                ("Failed", "failed")]
    for i, (case, val) in enumerate(statuses):
        bank.output(lesson, "enum-backed-value",
                    f"<?php enum Status: string {{ case {case} = '{val}'; "
                    f"case Other = 'other'; }}\necho Status::{case}->value;",
                    val, sd(val, case, "Other", "Status"),
                    "Backed enum cases expose their scalar via ->value; ->name gives the case name.",
                    "value versus name.", diff(pos, i))
    for i, (case, val) in enumerate(statuses):
        bank.output(lesson, "enum-from-tryfrom",
                    f"<?php enum Status: string {{ case {case} = '{val}'; "
                    f"case Other = 'other'; }}\n"
                    f"$s = Status::tryFrom('{val}'); echo $s->name;",
                    case, sd(case, val, "Other", "null"),
                    "tryFrom returns the matching case or null; ->name is the case identifier.",
                    "Lookup by backing value.", diff(pos, i))
    shapes = [("Square", 5), ("Square", 3), ("Square", 10), ("Square", 7),
              ("Square", 2), ("Square", 12), ("Square", 4), ("Square", 9),
              ("Square", 6)]
    for i, (_shape, side) in enumerate(shapes):
        bank.output(lesson, "interface-implementation",
                    "<?php interface Shape { public function area(): int; }\n"
                    "class Square implements Shape { public function __construct("
                    "private int $side) {}\n"
                    "public function area(): int { return $this->side * $this->side; } }\n"
                    f"$s = new Square({side}); echo $s->area();",
                    side * side, nd(side * side),
                    "The class fulfils the interface contract; area squares the side.",
                    "Contract plus implementation.", diff(pos, i))
    loggers = [NAMES[i] for i in range(9)]
    for i, name in enumerate(loggers):
        bank.output(lesson, "trait-use",
                    "<?php trait Greeter { public function greet(string $n): string "
                    "{ return 'Hello, ' . $n; } }\n"
                    "class Service { use Greeter; }\n"
                    f"$s = new Service(); echo $s->greet('{name}');",
                    f"Hello, {name}",
                    sd(f"Hello, {name}", f"Hello {name}", name, "Error"),
                    "use inserts the trait's methods into the class as if defined there.",
                    "Trait method reuse.", diff(pos, i))
    priorities = [(1, "Low"), (2, "Medium"), (3, "High"), (1, "Low"),
                  (3, "High"), (2, "Medium"), (3, "High"), (1, "Low"),
                  (2, "Medium")]
    enum_names = ["Priority", "Urgency", "Severity", "Importance", "Criticality",
                  "Impact", "Level", "Rank", "Tier"]
    for i, (num, label) in enumerate(priorities):
        en = enum_names[i]
        bank.output(lesson, "enum-method-match",
                    f"<?php enum {en}: int {{ case Low = 1; case Medium = 2; "
                    "case High = 3;\n"
                    "public function label(): string { return match($this) { "
                    "self::Low => 'Low', self::Medium => 'Medium', "
                    "self::High => 'High' }; } }\n"
                    f"echo {en}::from({num})->label();", label,
                    sd(label, *[x for x in ["Low", "Medium", "High"] if x != label]),
                    "Enums can have methods; match on $this selects the label.",
                    "Enum method plus match.", diff(pos, i))
    instanceof_cases = [("Dog", True), ("Cat", True), ("Rock", False),
                        ("Bird", True), ("Table", False), ("Fish", True),
                        ("Horse", True), ("Chair", False), ("Snake", True)]
    for i, (cls, is_animal) in enumerate(instanceof_cases):
        out = "animal" if is_animal else "not animal"
        impl = " implements Animal" if is_animal else ""
        bank.output(lesson, "instanceof-interface",
                    "<?php interface Animal {}\n"
                    f"class {cls}{impl} {{}}\n"
                    f"$x = new {cls}(); echo $x instanceof Animal ? 'animal' : 'not animal';",
                    out, sd(out, "not animal" if is_animal else "animal",
                            "Error", cls),
                    "instanceof checks interface implementation as well as class ancestry.",
                    "Interface membership.", diff(pos, i))
    mc_rows = [
        ("An interface in PHP can contain...",
         "Method signatures and constants (no implemented instance methods/properties)",
         ["Implemented methods with bodies", "Private properties",
          "Constructors with logic"],
         "Interfaces define contracts; traits/classes provide implementation.",
         "Contract only."),
        ("A class can implement how many interfaces?",
         "Multiple, comma-separated",
         ["Exactly one", "At most two", "None if it extends a class"],
         "implements A, B, C is allowed alongside one extends.",
         "Multiple contracts."),
        ("Trait method conflict between two used traits is resolved by...",
         "insteadof to pick one, optionally as to alias the other",
         ["PHP picks the first silently", "Renaming the class",
          "Making both static"],
         "use A, B { A::m insteadof B; B::m as mB; } resolves collisions.",
         "insteadof / as."),
        ("Backed enum versus pure enum?",
         "Backed cases have scalar values (string/int) and from()/tryFrom(); pure cases have only names",
         ["Pure enums have values", "Backed enums can be extended",
          "They are identical"],
         "Backing type enables serialisation/lookup by value.",
         "Scalar backing."),
        ("Status::from('nope') on a backed enum...",
         "Throws ValueError; tryFrom returns null instead",
         ["Returns null", "Returns first case", "Creates a new case"],
         "from is strict, tryFrom is nullable.",
         "Strict versus nullable lookup."),
        ("Enums in PHP can...",
         "Have methods, constants, and implement interfaces; cannot be extended or instantiated with new",
         ["Be extended by subclasses", "Hold mutable properties per case",
          "Be created with new Status()"],
         "Cases are singleton instances managed by the engine.",
         "Singleton cases."),
        ("Interface segregation principle suggests...",
         "Many small focused interfaces over one fat interface",
         ["One interface for everything", "No interfaces",
          "Interfaces with implementations"],
         "Clients should not depend on methods they do not use.",
         "Small contracts."),
        ("A trait's method visibility/conflict with class's own method?",
         "The class's own method overrides the trait method",
         ["Trait always wins", "Fatal error always", "Both run"],
         "Current class methods take precedence over trait methods.",
         "Class wins."),
        ("Type-hinting a parameter with an interface means...",
         "Any implementing class is accepted (polymorphism)",
         ["Only the interface itself can be passed",
          "Only one specific class works", "Arrays are accepted"],
         "Program to the contract, not the concrete class.",
         "Polymorphic parameter."),
    ]
    bank.facts(lesson, "contract-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (case, val) in enumerate(statuses):
        choice.append((
            f"Which declaration creates a backed enum with case {case} = '{val}'?",
            f"enum Status: string {{ case {case} = '{val}'; }}",
            [f"enum Status {{ case {case} = '{val}'; }}",
             f"class Status {{ const {case} = '{val}'; }} as enum",
             f"interface Status {{ case {case}; }}"],
            "Backed enums declare the scalar type after the name.",
            "enum Name: string.", diff(pos, i)))
    bank.facts(lesson, "contract-choice", choice)
    scenarios = [
        ("Order status stored in DB as 'paid' etc. Best model in PHP 8.1+?",
         "Backed string enum with tryFrom when reading DB values",
         ["Magic strings everywhere", "Integer constants with comments",
          "Boolean flags per status"],
         "Backed enums give type safety plus storage values.",
         "Typed status.", 2),
        ("Payment gateways (Stripe, PayPal) interchangeable. Design?",
         "PaymentGateway interface; depend on the interface, inject implementation",
         ["if/else on gateway name everywhere", "Extend one gateway for the other",
          "Global functions per gateway"],
         "Interface plus DI enables swapping and testing.",
         "Contract plus injection.", 2),
        ("Two traits both define log(). Resolution?",
         "insteadof to choose, as to alias the other if needed",
         ["Hope PHP merges them", "Rename the class method",
          "Remove both traits"],
         "Explicit conflict resolution is required.",
         "insteadof/as.", 3),
        ("Shared timestamp behaviour across unrelated models. Tool?",
         "A trait (HasTimestamps) or composition with a clock service",
         ["Multiple inheritance", "Copy-paste into each model",
          "Global variables"],
         "Traits share horizontal behaviour.",
         "Horizontal reuse.", 2),
        ("A class implements an interface but misses a method. Result?",
         "Fatal error: class must implement the method or be declared abstract",
         ["PHP adds an empty method", "Warning only",
          "Method becomes optional"],
         "Contracts are enforced at class declaration.",
         "Enforced contract.", 1),
        ("External API returns an unknown status string. Safe handling?",
         "Status::tryFrom($value) and handle null explicitly",
         ["Status::from and let it crash the request",
          "Cast to enum", "Ignore validation"],
         "tryFrom avoids ValueError on unknown input.",
         "Nullable lookup.", 2),
        ("Comparing enum cases for equality. Correct?",
         "$status === Status::Paid (cases are singletons)",
         ["$status == 'paid' always", "$status->value === Status::Paid",
          "strcmp on cases"],
         "Identity comparison works because cases are singletons.",
         "Singleton identity.", 2),
        ("An interface keeps growing forcing empty implementations. Refactor?",
         "Split into smaller focused interfaces (ISP)",
         ["Add default empty methods via trait everywhere",
          "Remove type hints", "Make it a final class"],
         "Segregation keeps contracts honest.",
         "Split the contract.", 3),
        ("Testing code depending on a mailer interface. Benefit?",
         "Inject a fake implementation recording sent mail",
         ["Send real email in tests", "Mock the whole framework",
          "Disable mail code"],
         "Interfaces make test doubles trivial.",
         "Fake the contract.", 2),
    ]
    bank.scenarios(lesson, "contract-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("A class may implement multiple interfaces.", True,
         "Comma-separated implements list.", "Many contracts."),
        ("Traits can be instantiated with new.", False,
         "Traits are used by classes, not instantiated.", "Use, not new."),
        ("Backed enum cases expose ->value and ->name.", True,
         "Both properties exist on backed cases.", "value and name."),
        ("tryFrom returns null for unknown backing values.", True,
         "Nullable lookup.", "Null on miss."),
        ("Enum cases can be compared with ===.", True,
         "Singleton identity.", "Identity comparison."),
        ("Interfaces can declare implemented instance methods.", False,
         "Only signatures and constants.", "Contract only."),
        ("Class methods override trait methods of the same name.", True,
         "Current class wins.", "Precedence rule."),
        ("Enums may implement interfaces.", True,
         "enum Status implements HasLabel is allowed.", "Enum contracts."),
        ("A pure enum case has a ->value property.", False,
         "Only backed enums have values; pure cases have ->name.",
         "Backed only."),
    ]
    bank.truths(lesson, "contract-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("class Dog implements Animal { } // Animal requires speak()",
         "Implement speak() or declare Dog abstract",
         ["Add a trait named Animal", "Remove implements and keep type hints",
          "Make speak static in interface"],
         "Missing interface method is a fatal error.",
         "Unfulfilled contract."),
        ("enum Status: string { case Paid = 'paid'; } $s = new Status();",
         "Use a case: $s = Status::Paid; enums cannot be instantiated",
         ["Add constructor to enum", "Use clone Status", "Cast string to enum"],
         "Enum cases are pre-made singletons.",
         "No new for enums."),
        ("$s = Status::from($_GET['status']); // unknown input crashes",
         "Use tryFrom and handle null (400 response)",
         ["Wrap echo around it", "Cast input to int", "Remove validation"],
         "from throws ValueError on unknown values.",
         "Validate external input."),
        ("class S { use A, B; } // both traits define log()",
         "Resolve with insteadof/as in the use block",
         ["Rename class S", "Make log private in both",
          "PHP merges automatically if identical"],
         "Trait collisions must be resolved explicitly.",
         "Trait conflict."),
        ("if ($status == 'paid') { } // $status is Status enum",
         "Compare identity: $status === Status::Paid (or ->value === 'paid')",
         ["Compare with > ", "Echo status", "Cast enum to string directly"],
         "Enum case is an object; compare with the case or its value.",
         "Enum comparison."),
        ("interface Repo { public function find() { return null; } }",
         "Remove the body: public function find(); implementation belongs in classes/traits",
         ["Make find private", "Add properties to interface",
          "Rename Repo"],
         "Interface methods have no implementation.",
         "Signature only."),
        ("enum Level: int { case Low = 'low'; }",
         "Backing values must match declared type: case Low = 1;",
         ["Quote the enum name", "Remove case keyword", "Use string backing with int values"],
         "Int-backed enum requires int values.",
         "Backing type match."),
        ("class Child extends Parent implements Extra { } // Parent is final",
         "Use composition/delegation instead of extending a final class",
         ["Add abstract to Child", "Remove implements only",
          "Rename Parent"],
         "Final classes cannot be extended.",
         "Final barrier."),
        ("trait T { public function hi() { return 'trait'; } } class C { use T; public function hi() { return 'class'; } } echo (new C())->hi(); // expected trait",
         "No bug: class method overrides trait method, prints 'class'",
         ["Trait should win; remove class method to get 'trait' is a fix for expectation, but code is valid",
          "Fatal error occurs", "Both run and concatenate"],
         "Precedence: current class > trait > parent.",
         "Precedence rules."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "contract-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------- L11 exceptions & Throwable
def l11(bank, lesson, pos):
    msgs = ["Bad ID", "Invalid email", "Amount too small", "Missing name",
            "Bad date", "Unknown role", "Empty cart", "Invalid token",
            "Out of range"]
    for i, msg in enumerate(msgs):
        bank.output(lesson, "exception-catch-message",
                    f"<?php try {{ throw new InvalidArgumentException('{msg}'); }} "
                    "catch (InvalidArgumentException $e) { echo $e->getMessage(); }",
                    msg, sd(msg, "InvalidArgumentException", "Error",
                            "Nothing is printed"),
                    "The catch block receives the exception; getMessage returns its message.",
                    "Catch and read message.", diff(pos, i))
    flows = [("try", "cleanup"), ("catch", "cleanup"), ("try", "done"),
             ("catch", "done"), ("try", "closed"), ("catch", "released"),
             ("try", "finished"), ("catch", "logged"), ("try", "saved")]
    for i, (branch, fin) in enumerate(flows):
        throw = branch == "catch"
        body = "throw new RuntimeException('x');" if throw else "echo 'try';"
        # output: try-branch prints try then finally; catch prints catch then finally
        out = ("catch" if throw else "try") + fin
        bank.output(lesson, "exception-finally",
                    f"<?php try {{ {body} }} catch (RuntimeException $e) "
                    f"{{ echo 'catch'; }} finally {{ echo '{fin}'; }}", out,
                    sd(out, fin + ("catch" if throw else "try"),
                       "trycatch" + fin, fin),
                    "finally always runs after try/catch, for cleanup.",
                    "finally runs last.", diff(pos, i))
    codes = [(404, "Not found"), (500, "Server error"), (403, "Forbidden"),
             (401, "Unauthorized"), (422, "Unprocessable"), (409, "Conflict"),
             (400, "Bad request"), (503, "Unavailable"), (429, "Too many")]
    for i, (code, msg) in enumerate(codes):
        bank.output(lesson, "exception-code",
                    f"<?php try {{ throw new RuntimeException('{msg}', {code}); }} "
                    "catch (RuntimeException $e) { echo $e->getCode() . ':' . $e->getMessage(); }",
                    f"{code}:{msg}",
                    sd(f"{code}:{msg}", f"{msg}:{code}", str(code), msg),
                    "Exception constructor takes message then code; getters retrieve them.",
                    "Message, code order.", diff(pos, i))
    customs = [("PaymentError", "Card declined"), ("StockError", "Out of stock"),
               ("AuthError", "Login failed"), ("UploadError", "File too large"),
               ("QuotaError", "Limit reached"), ("ParseError2", "Bad format"),
               ("SyncError", "Sync failed"), ("MailError", "SMTP down"),
               ("CacheError", "Cache miss")]
    for i, (cls, msg) in enumerate(customs):
        bank.output(lesson, "custom-exception",
                    f"<?php class {cls} extends RuntimeException {{}}\n"
                    f"try {{ throw new {cls}('{msg}'); }} "
                    f"catch ({cls} $e) {{ echo 'Handled: ' . $e->getMessage(); }}",
                    f"Handled: {msg}",
                    sd(f"Handled: {msg}", msg, cls, "Error"),
                    "Custom exceptions extend a built-in class so they can be caught specifically.",
                    "Extend and catch specifically.", diff(pos, i))
    order_cases = [("InvalidArgumentException", "specific"),
                   ("RuntimeException", "runtime"),
                   ("LogicException", "logic"),
                   ("LengthException", "logic"),
                   ("OverflowException", "runtime"),
                   ("DomainException", "logic"),
                   ("OutOfRangeException", "logic"),
                   ("UnexpectedValueException", "runtime"),
                   ("BadMethodCallException", "logic")]
    for i, (cls, out) in enumerate(order_cases):
        bank.output(lesson, "catch-ordering",
                    f"<?php try {{ throw new {cls}('x'); }} "
                    "catch (InvalidArgumentException $e) { echo 'specific'; } "
                    "catch (LogicException $e) { echo 'logic'; } "
                    "catch (RuntimeException $e) { echo 'runtime'; }", out,
                    sd(out, *[x for x in ["specific", "logic", "runtime"] if x != out]),
                    "Catch blocks are tested in order; InvalidArgumentException "
                    "extends LogicException, so the specific catch must come first.",
                    "Specific before general.", diff(pos, i))
    rethrows = [NAMES[i] for i in range(9)]
    for i, name in enumerate(rethrows):
        bank.output(lesson, "exception-rethrow-wrap",
                    "<?php try { try { throw new RuntimeException('db down'); } "
                    "catch (RuntimeException $e) { "
                    f"throw new RuntimeException('Failed for {name}', 0, $e); }} }} "
                    "catch (RuntimeException $e) { echo $e->getMessage() . ' / ' "
                    ". $e->getPrevious()->getMessage(); }",
                    f"Failed for {name} / db down",
                    sd(f"Failed for {name} / db down", "db down",
                       f"Failed for {name}", "Error"),
                    "Wrapping with previous exception preserves the root cause chain.",
                    "Previous exception chain.", diff(pos, i))
    mc_rows = [
        ("What is Throwable in PHP?",
         "The interface implemented by both Exception and Error hierarchies",
         ["A class you extend for custom exceptions only",
          "A function that throws", "Only for fatal errors"],
         "catch (Throwable) catches exceptions and engine errors like TypeError.",
         "Common interface."),
        ("Difference between Exception and Error?",
         "Exception: application-level problems; Error: engine errors like TypeError",
         ["They are identical", "Error is for warnings only",
          "Exception cannot be caught"],
         "Both implement Throwable but signal different origins.",
         "App versus engine."),
        ("Multi-catch syntax for two exception types?",
         "catch (InvalidArgumentException | DomainException $e)",
         ["catch (InvalidArgumentException, DomainException $e)",
          "catch (InvalidArgumentException && DomainException $e)",
          "catch both $e"],
         "Union catch uses the pipe operator.",
         "Pipe union."),
        ("What does finally guarantee?",
         "Its block runs whether try succeeded, threw, or returned (cleanup)",
         ["It runs only on success", "It suppresses exceptions",
          "It retries the try block"],
         "finally is for releasing resources.",
         "Always runs."),
        ("Catching Exception will NOT catch which?",
         "TypeError (an Error, not an Exception)",
         ["RuntimeException", "InvalidArgumentException",
          "Custom exception extending Exception"],
         "TypeError implements Throwable via Error hierarchy.",
         "Error hierarchy."),
        ("Best practice for exception messages shown to users?",
         "Log detailed message server-side; show a generic safe message to users",
         ["Echo stack trace to users", "Show SQL in message",
          "Hide all errors including logs"],
         "Details aid attackers; logs aid developers.",
         "Log detail, show generic."),
        ("What does $e->getPrevious() return?",
         "The wrapped/chained previous exception or null",
         ["The previous line of code", "The parent class",
          "The last caught exception globally"],
         "Exception chaining preserves root causes.",
         "Chained cause."),
        ("When should you throw InvalidArgumentException?",
         "When a caller passes an argument violating the function's contract",
         ["For database outages", "For missing files at runtime",
          "Never; use echo"],
         "Logic exceptions signal programming/contract errors.",
         "Contract violation."),
        ("An uncaught exception results in...",
         "Fatal error output / 500 response unless a global handler is set",
         ["Silent continuation", "Automatic retry",
          "Return null from main"],
         "set_exception_handler can centralise handling.",
         "Uncaught means crash."),
    ]
    bank.facts(lesson, "exception-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, msg in enumerate(msgs):
        choice.append((
            f"Which code throws an InvalidArgumentException with message '{msg}'?",
            f"throw new InvalidArgumentException('{msg}');",
            [f"echo new InvalidArgumentException('{msg}');",
             f"return throw '{msg}';",
             f"raise InvalidArgumentException('{msg}');"],
            "throw new ExceptionClass(message) raises the exception.",
            "throw new ...", diff(pos, i)))
    bank.facts(lesson, "exception-choice", choice)
    scenarios = [
        ("A file handle must close even when parsing throws. Structure?",
         "try { parse } finally { fclose($fh) }",
         ["Close after parse without try", "Catch and swallow then close sometimes",
          "Use echo to close"],
         "finally guarantees cleanup.",
         "Guaranteed cleanup.", 2),
        ("Catching Throwable around everything and continuing silently. Problem?",
         "Hides bugs and leaves state inconsistent; catch specifically and log/rethrow",
         ["It is best practice", "Throwable cannot be caught",
          "It speeds up code"],
         "Blanket swallowing masks failures.",
         "Specific handling.", 3),
        ("Domain rule violated: withdrawing more than balance. Best signal?",
         "Throw a domain exception (InsufficientFunds) caught at the boundary",
         ["Return -1 magic number", "Echo error and continue",
          "Set balance negative silently"],
         "Domain exceptions communicate rule violations clearly.",
         "Domain exception.", 2),
        ("Library code encounters invalid config at startup. Best?",
         "Throw immediately (fail fast) with a clear message",
         ["Continue with defaults silently", "Echo warning each request",
          "Return null everywhere"],
         "Fail fast surfaces misconfiguration early.",
         "Fail fast.", 2),
        ("API layer must map exceptions to HTTP codes. Design?",
         "Catch domain exceptions at the boundary and map to status codes; log unexpected ones as 500",
         ["Echo exception messages as 200", "Let stack traces reach clients",
          "Catch and ignore all"],
         "Boundary translation keeps internals private.",
         "Boundary mapping.", 3),
        ("Retrying a transient network failure. Correct pattern?",
         "Catch the specific transient exception, retry with backoff and a limit",
         ["Retry all exceptions forever", "Catch Throwable and loop",
          "Echo and exit"],
         "Bounded retry with backoff for transient faults only.",
         "Bounded retry.", 3),
        ("A catch block only rethrows without logging or adding context. Verdict?",
         "Remove the pointless catch; or add context/logging before rethrow",
         ["Required by PHP", "Improves performance",
          "Converts exception type"],
         "Empty catch-rethrow adds noise.",
         "Add value or remove.", 2),
        ("Validation of user input fails in a controller. Best flow?",
         "Collect validation errors and return 422 with field messages, not an exception trace",
         ["Throw uncaught exception to user", "Echo SQL error",
          "Silently accept input"],
         "Expected validation failures are responses, not crashes.",
         "422 validation response.", 2),
        ("Custom exception hierarchy design. Best?",
         "Base domain exception extending RuntimeException; specific subclasses per failure",
         ["Extend Throwable directly everywhere", "One exception class for all with magic codes only",
          "Use strings as exceptions"],
         "Hierarchy enables granular catching.",
         "Typed hierarchy.", 3),
    ]
    bank.scenarios(lesson, "exception-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("catch (Throwable) catches TypeError.", True,
         "Errors implement Throwable.", "Throwable umbrella."),
        ("finally runs even when try returns a value.", True,
         "finally executes before the return completes.", "Cleanup guarantee."),
        ("A general catch before a specific catch makes the specific one unreachable for that type.", True,
         "First matching catch wins.", "Order matters."),
        ("Exceptions should be used for normal control flow like loop exit.", False,
         "Use conditions/break; exceptions signal exceptional failures.",
         "Not control flow."),
        ("Custom exceptions typically extend Exception or RuntimeException.", True,
         "Inheriting gives message/code/trace machinery.", "Extend built-ins."),
        ("getTraceAsString is safe to show end users.", False,
         "Traces leak paths/internals; log instead.", "Keep traces private."),
        ("Multi-catch uses | between exception types.", True,
         "Union catch syntax.", "Pipe operator."),
        ("Throwing an exception unwinds the call stack until caught.", True,
         "Frames unwind, running finally blocks.", "Stack unwinding."),
        ("catch blocks can catch exceptions thrown in finally of same try.", False,
         "Exceptions in finally propagate outward (and can mask the original).",
         "Finally exceptions escape."),
    ]
    bank.truths(lesson, "exception-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("try { risky(); } catch (Exception $e) { } // silent swallow",
         "Log and handle or rethrow; never swallow silently",
         ["Add echo inside catch for users", "Catch Throwable too and swallow",
          "Remove try"],
         "Empty catch hides failures and corrupts state silently.",
         "Silent swallow."),
        ("try { throw new InvalidArgumentException('x'); } catch (LogicException $e) { echo 'logic'; } catch (InvalidArgumentException $e) { echo 'specific'; }",
         "Order specific catch before general LogicException",
         ["Remove LogicException catch", "Swap echo labels",
          "Add finally to fix order"],
         "InvalidArgumentException is a LogicException, so first catch wins.",
         "Catch ordering."),
        ("throw 'Something failed';",
         "Throw an exception object: throw new RuntimeException('Something failed');",
         ["Echo the string instead in library code", "Return throw",
          "Quote differently"],
         "Only Throwable objects can be thrown.",
         "Throw objects."),
        ("try { $fh = fopen('f','r'); parse($fh); fclose($fh); } catch (Exception $e) { echo 'err'; }",
         "Move fclose into finally so it runs on exception too",
         ["Close before parse", "Remove catch", "Echo handle"],
         "Exception skips the fclose after parse.",
         "Cleanup in finally."),
        ("catch (Exception $e) { echo $e->getTraceAsString(); } // shown to users",
         "Log trace server-side; show generic error message",
         ["Echo message plus SQL", "Remove logging", "Add var_dump($_SERVER)"],
         "Stack traces leak internals to attackers.",
         "Information disclosure."),
        ("function withdraw($amt) { if ($amt > $balance) { return -1; } } // callers forget to check",
         "Throw InsufficientFunds exception so failure cannot be ignored",
         ["Return -2", "Echo warning and continue", "Set balance to 0"],
         "Magic return codes are easily ignored.",
         "Unignorable failure."),
        ("try { risky(); } catch (TypeError $e) { } catch (Throwable $e) { } // teammate: second is dead",
         "No: Throwable also catches other Errors/Exceptions not matching TypeError",
         ["Remove Throwable catch always", "Swap order so Throwable first",
          "TypeError is not Throwable"],
         "Specific first, general second is correct layering.",
         "Layered catches."),
        ("finally { throw new RuntimeException('cleanup failed'); } // masks original exception",
         "Avoid throwing in finally; log cleanup failures instead",
         ["Throw earlier", "Remove try", "Echo in finally"],
         "Finally exception replaces the original, losing root cause.",
         "Masking exception."),
        ("catch (RuntimeException $e) { throw $e; } // no logging/context",
         "Remove redundant catch or add context: throw new ...($msg, 0, $e)",
         ["Add echo before rethrow for users", "Catch Throwable as well redundantly",
          "Return $e"],
         "Pointless catch-rethrow adds noise without value.",
         "Redundant catch."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "exception-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------- L12 namespaces & Composer PSR-4
def l12(bank, lesson, pos):
    classmap = [("App\\Models\\User", "app/Models/User.php"),
                ("App\\Services\\AuthService", "app/Services/AuthService.php"),
                ("App\\Http\\Controllers\\HomeController",
                 "app/Http/Controllers/HomeController.php"),
                ("App\\Repositories\\OrderRepository",
                 "app/Repositories/OrderRepository.php"),
                ("App\\Domain\\Money", "app/Domain/Money.php"),
                ("App\\Support\\Str", "app/Support/Str.php"),
                ("App\\Mail\\WelcomeMail", "app/Mail/WelcomeMail.php"),
                ("App\\Jobs\\SendInvoice", "app/Jobs/SendInvoice.php"),
                ("App\\Policies\\PostPolicy", "app/Policies/PostPolicy.php")]
    for i, (fqcn, path) in enumerate(classmap):
        bank.output(lesson, "psr4-path-mapping",
                    f"<?php // composer.json: \"App\\\\\": \"app/\"\n"
                    f"// Where does the autoloader look for {fqcn}?\n"
                    f"echo '{path}';", path,
                    sd(path, path.lower(), path.replace("app/", "src/"),
                       path.replace(".php", ".class.php")),
                    "PSR-4 maps the App\\ prefix to app/, remaining namespace "
                    "segments to directories, class name to file name.",
                    "Prefix to directory mapping.", diff(pos, i))
    for i, name in enumerate(NAMES[:9]):
        bank.output(lesson, "namespace-use-alias",
                    "<?php namespace App\\Services;\n"
                    "use App\\Models\\User;\n"
                    "class AuthService { public function greet(User $u): string "
                    "{ return 'Hi ' . $u->name; } }\n"
                    f"// User object with name '{name}' is passed\n"
                    f"echo (new AuthService())->greet(new User('{name}'));",
                    f"Hi {name}",
                    sd(f"Hi {name}", f"Hi User", name, "Error"),
                    "use imports User into the current namespace so the short name resolves.",
                    "Imported short name.", diff(pos, i))
    fq = [("DateTime", "2025-01-15"), ("Exception", "oops"),
          ("ArrayObject", "x"), ("stdClass", "y"), ("RuntimeException", "z"),
          ("DateTimeImmutable", "2025-06-01"), ("InvalidArgumentException", "bad"),
          ("LogicException", "logic"), ("DomainException", "domain")]
    for i, (cls, arg) in enumerate(fq):
        bank.output(lesson, "fully-qualified-names",
                    f"<?php namespace App;\n"
                    f"echo \\{cls}::class;", cls,
                    sd(cls, f"App\\{cls}", f"\\{cls}", "Error"),
                    "::class resolves to the fully qualified name without "
                    "instantiating; leading \\ means global namespace.",
                    "Leading backslash = global.", diff(pos, i))
    class_const = ["App\\Models\\User", "App\\Services\\Mailer",
                   "App\\Domain\\Order", "App\\Http\\Request",
                   "App\\Support\\Cache", "App\\Jobs\\Cleanup",
                   "App\\Mail\\Receipt", "App\\Policies\\Gate",
                   "App\\Repositories\\UserRepo"]
    for i, fqcn in enumerate(class_const):
        short = fqcn.split("\\")[-1]
        ns = "\\".join(fqcn.split("\\")[:-1])
        bank.output(lesson, "class-name-constant",
                    f"<?php namespace {ns};\nclass {short} {{}}\n"
                    f"echo {short}::class;", fqcn,
                    sd(fqcn, short, f"\\{fqcn}", fqcn.lower()),
                    "::class yields the fully qualified class name string.",
                    "FQCN string.", diff(pos, i))
    group_use = [("Models", "User"), ("Services", "Mailer"),
                 ("Domain", "Order"), ("Support", "Str"),
                 ("Http", "Request"), ("Jobs", "Cleanup"),
                 ("Mail", "Receipt"), ("Policies", "Gate"),
                 ("Repositories", "Repo")]
    for i, (segment, cls) in enumerate(group_use):
        bank.output(lesson, "group-use-import",
                    f"<?php namespace App\\Web;\n"
                    f"use App\\{segment}\\{{{cls}}};\n"
                    f"echo {cls}::class;", f"App\\{segment}\\{cls}",
                    sd(f"App\\{segment}\\{cls}", cls, f"App\\Web\\{cls}",
                       "Error"),
                    "Group use imports classes from a shared namespace prefix.",
                    "Grouped imports.", diff(pos, i))
    autoload_steps = [
        ("require 'vendor/autoload.php';", "Autoloader registered"),
        ("composer dump-autoload", "Autoload files regenerated"),
        ("composer install", "Dependencies installed from lock file"),
        ("composer update", "Dependencies updated within constraints"),
        ("composer require monolog/monolog", "Package added to composer.json"),
        ("composer install --no-dev", "Dev packages skipped"),
        ("composer dump-autoload -o", "Optimised classmap generated"),
        ("composer validate", "composer.json checked"),
        ("composer show", "Installed packages listed"),
    ]
    for i, (cmd, effect) in enumerate(autoload_steps):
        bank.mc(lesson, "composer-commands",
                f"What is the primary effect of running: {cmd} ?",
                effect,
                sd(effect, "All files deleted", "PHP version upgraded",
                   "Server restarted"),
                f"`{cmd}` — {effect.lower()}.",
                "Composer command purpose.", diff(pos, i))
    mc_rows = [
        ("PSR-4 autoloading maps what to what?",
         "Namespace prefix to a base directory; sub-namespaces to subdirectories; class to file",
         ["Class names to database tables", "URLs to controllers",
          "Functions to files only"],
         "App\\Models\\User -> app/Models/User.php with App\\ => app/.",
         "Namespace to path."),
        ("What does use App\\Models\\User; do?",
         "Imports the class so User refers to App\\Models\\User in this file",
         ["Loads the file immediately", "Creates a User object",
          "Copies the class into current namespace permanently"],
         "use is a compile-time alias; autoloading loads on demand.",
         "Alias, not load."),
        ("Inside namespace App, calling strlen() resolves how?",
         "Falls back to global strlen() if App\\strlen is not defined",
         ["Fatal error always", "Requires \\strlen always",
          "Calls App\\strlen from vendor"],
         "Functions/constants fall back to global; classes do not.",
         "Function fallback."),
        ("Inside namespace App, new DateTime() without import...",
         "Looks for App\\DateTime and fails; use \\DateTime or import it",
         ["Finds global DateTime automatically", "Creates stdClass",
          "Warns but works"],
         "Class names do not fall back to global namespace.",
         "No class fallback."),
        ("composer.json vs composer.lock?",
         "json declares constraints; lock pins exact resolved versions for reproducible installs",
         ["lock is edited by hand", "json is generated by install",
          "They are duplicates"],
         "Commit both; deploy with install from lock.",
         "Constraints versus pinned."),
        ("What registers Composer's autoloader in your app?",
         "require __DIR__ . '/vendor/autoload.php';",
         ["include 'composer.json'", "use Composer\\Autoload;",
          "namespace vendor;"],
         "One require bootstraps all autoloading.",
         "Single bootstrap require."),
        ("Aliasing an imported class to avoid a name clash?",
         "use App\\Models\\User as AppUser;",
         ["use User = App\\Models\\User;", "alias User AppUser;",
          "rename User to AppUser;"],
         "as creates an import alias.",
         "as alias."),
        ("Where must namespace declaration appear?",
         "At the top of the file, before other code (except declare)",
         ["Anywhere", "After class definitions", "Inside the class"],
         "Namespace must be the first statement.",
         "Top of file."),
        ("Version constraint ^1.2.3 allows...",
         ">=1.2.3 and <2.0.0",
         ["Only exactly 1.2.3", "Any version including 3.0",
          "<1.2.3"],
         "Caret allows compatible updates below next major.",
         "Caret range."),
    ]
    bank.facts(lesson, "namespace-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (fqcn, path) in enumerate(classmap):
        choice.append((
            f"With PSR-4 mapping \"App\\\\\": \"app/\", which file should declare {fqcn}?",
            path,
            [path.lower(), path.replace("app/", "src/"),
             path.replace(".php", "s.php")],
            "Namespace segments become directories (case-sensitive), class name becomes file name.",
            "Map segments to directories.", diff(pos, i)))
    bank.facts(lesson, "psr4-choice", choice)
    scenarios = [
        ("Class not found after adding a new file in app/Services. First checks?",
         "Namespace matches directory, file/class names match case, run composer dump-autoload if classmap authoritative",
         ["Rename vendor folder", "Add manual require everywhere permanently",
          "Restart PHP and hope"],
         "PSR-4 mismatches (case/path) are the usual cause.",
         "Check mapping and case.", 2),
        ("Two libraries both provide a Logger class. Solution?",
         "Import with aliases: use LibA\\Logger as ALogger; use LibB\\Logger as BLogger;",
         ["Rename vendor files", "Use global Logger",
          "Copy one class into your namespace"],
         "Aliases resolve import collisions.",
         "Alias imports.", 2),
        ("Deploying to production reproducibly. Command?",
         "composer install --no-dev --optimize-autoloader (using committed lock file)",
         ["composer update on the server", "Delete composer.lock first",
          "composer require everything again"],
         "Install from lock pins exact versions; no-dev/optimised for prod.",
         "Reproducible deploy.", 3),
        ("Organising a growing codebase without namespaces. Risk?",
         "Class name collisions and manual require spaghetti; adopt PSR-4 namespaces",
         ["Faster execution", "Smaller files", "No risk"],
         "Namespaces plus autoloading scale cleanly.",
         "Scale with namespaces.", 1),
        ("A helper function in your namespace shadows global trim(). Intentional?",
         "Calls to trim() inside namespace use yours; use \\trim() for global explicitly",
         ["PHP always uses global", "Rename file", "Use use function trim; only"],
         "Function fallback only applies when no namespaced version exists.",
         "Shadowing rule.", 3),
        ("Adding a package for HTTP requests. Steps?",
         "composer require guzzlehttp/guzzle, then use its classes via autoloader",
         ["Download zip and require each file", "Copy code into app/",
          "Edit vendor/autoload.php by hand"],
         "Composer manages dependencies and autoloading.",
         "Require via Composer.", 1),
        ("composer.json autoload changed but classes still not found. Fix?",
         "Run composer dump-autoload to regenerate autoload files",
         ["Delete composer.json", "Rename classes", "Clear browser cache"],
         "Autoload metadata must be regenerated after config changes.",
         "Regenerate autoload.", 1),
        ("Naming a class file user.php for class User on Linux. Risk?",
         "PSR-4 autoloader looks for User.php; case-sensitive filesystem fails",
         ["No risk anywhere", "PHP lowercases paths", "Composer fixes case"],
         "File name must match class name case.",
         "Case-sensitive paths.", 2),
        ("Internal classes should not be part of public API. Convention?",
         "Place under Internal namespace and document; PHP has no package-private visibility",
         ["Make them final only", "Hide with echo", "Use private namespace keyword"],
         "Convention plus docs signal internal use.",
         "Internal namespace.", 3),
    ]
    bank.scenarios(lesson, "namespace-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("use statements load class files immediately.", False,
         "They alias names; autoloading loads on first use.", "Alias only."),
        ("Class names inside a namespace do not fall back to global.", True,
         "Unlike functions/constants.", "No class fallback."),
        ("Functions inside a namespace fall back to global if not defined locally.", True,
         "strlen() works inside namespaces.", "Function fallback."),
        ("PSR-4 file names must match class names including case.", True,
         "Case-sensitive mapping.", "Exact case."),
        ("composer.lock should be committed for applications.", True,
         "It pins reproducible installs.", "Commit the lock."),
        ("::class does not trigger autoloading.", True,
         "It is a compile-time string resolution.", "No loading."),
        ("A file can declare multiple namespaces with bracketed syntax.", True,
         "namespace A { } namespace B { } is allowed though discouraged.",
         "Bracketed namespaces."),
        ("Vendor directory should be edited to fix library bugs.", False,
         "Changes are overwritten; fork/patch via Composer instead.",
         "Never edit vendor."),
        ("^2.0 constraint allows version 3.0.", False,
         "Caret stops before next major.", "Major boundary."),
    ]
    bank.truths(lesson, "namespace-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("namespace App; $d = new DateTime();",
         "Use \\DateTime or add use DateTime; classes do not fall back to global",
         ["Rename namespace to DateTime", "Add echo", "Make DateTime static"],
         "Resolves to App\\DateTime which does not exist.",
         "Global class prefix."),
        ("// app/Services/mailer.php declares class Mailer in App\\Services",
         "Rename file to Mailer.php to match PSR-4 case",
         ["Lowercase class name everywhere", "Move to vendor",
          "Add manual require as permanent fix"],
         "Autoloader expects Mailer.php on case-sensitive filesystems.",
         "File/class case."),
        ("use App\\Models\\User; use App\\Admin\\User;",
         "Alias one: use App\\Admin\\User as AdminUser;",
         ["Remove both imports", "Rename namespace",
          "Use fully qualified names nowhere"],
         "Import name collision must be aliased.",
         "Import collision."),
        ("echo 'hi'; namespace App;",
         "Move namespace declaration to the top before other code",
         ["Add semicolon after namespace", "Remove echo permanently",
          "Wrap in class"],
         "Namespace must be first statement.",
         "Declaration order."),
        ("// Edited vendor/monolog/monolog/src/Logger.php to fix a bug",
         "Do not edit vendor; update/fork the package or patch via Composer",
         ["Commit vendor changes", "Rename vendor", "Delete composer.lock"],
         "Vendor edits vanish on next install/update.",
         "Vendor is generated."),
        ("composer update run directly on production server",
         "Deploy with composer install from committed lock file",
         ["Delete lock then update", "Require dev packages in prod",
          "Skip autoload dump always"],
         "Update can change versions unpredictably in production.",
         "Install, not update."),
        ("$u = new User(); // no use import, class is App\\Models\\User, current namespace App\\Web",
         "Add use App\\Models\\User; or use fully qualified name",
         ["PHP searches all namespaces", "Rename User", "Echo class name first"],
         "Unqualified names resolve in current namespace only.",
         "Import required."),
        ("\"autoload\": {\"psr-4\": {\"App\\\\\": \"app/\"}} but classes live in src/",
         "Fix mapping to \"src/\" or move classes to app/, then dump-autoload",
         ["Rename composer.json", "Add more requires",
          "Lowercase App"],
         "Mapping must match actual directory.",
         "Mapping mismatch."),
        ("namespace App; echo strlen('abc'); // teammate claims fatal error",
         "No bug: functions fall back to global namespace, prints 3",
         ["Must write \\strlen always", "strlen needs use import",
          "Echo causes error"],
         "Function fallback makes this valid.",
         "Fallback rule."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "namespace-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------- L13 generators & fibers
def l13(bank, lesson, pos):
    ranges = [3, 5, 4, 6, 2, 7, 8, 9, 10]
    for i, n in enumerate(ranges):
        out = "".join(str(x) for x in range(1, n + 1))
        bank.output(lesson, "generator-yield-basic",
                    f"<?php function gen() {{ for ($i = 1; $i <= {n}; $i++) "
                    f"{{ yield $i; }} }}\nforeach (gen() as $v) {{ echo $v; }}",
                    out, sd(out, out[::-1], out[:-1], "Generator"),
                    "yield produces values lazily one at a time; foreach consumes them in order.",
                    "Lazy sequence.", diff(pos, i))
    evens_n = [10, 8, 12, 6, 14, 9, 11, 7, 13]
    for i, n in enumerate(evens_n):
        evens = [x for x in range(1, n + 1) if x % 2 == 0]
        bank.output(lesson, "generator-filter-stream",
                    f"<?php function evens($max) {{ for ($i = 1; $i <= $max; $i++) "
                    f"{{ if ($i % 2 === 0) yield $i; }} }}\n"
                    f"foreach (evens({n}) as $v) {{ echo $v . ','; }}",
                    ",".join(map(str, evens)) + ",",
                    sd(",".join(map(str, evens)) + ",",
                       ",".join(str(x) for x in range(1, n + 1) if x % 2) + ",",
                       ",".join(map(str, evens)), str(len(evens))),
                    "The generator yields only even values, streaming without building an array.",
                    "Yield matching values.", diff(pos, i))
    kv = [[("a", 1), ("b", 2)], [("x", 10), ("y", 20), ("z", 30)],
          [("name", 5)], [("p", 3), ("q", 4)], [("m", 7), ("n", 8)],
          [("k1", 1), ("k2", 2), ("k3", 3)], [("s", 9)], [("u", 6), ("v", 7)],
          [("id", 42), ("lvl", 2)]]
    for i, pairs in enumerate(kv):
        yields = " ".join(f"yield '{k}' => {v};" for k, v in pairs)
        out = ",".join(f"{k}={v}" for k, v in pairs) + ","
        bank.output(lesson, "generator-keys",
                    f"<?php function gen() {{ {yields} }}\n"
                    "foreach (gen() as $k => $v) { echo \"$k=$v,\"; }",
                    out, sd(out, out.rstrip(","),
                            ",".join(f"{v}={k}" for k, v in pairs) + ",",
                            str(len(pairs))),
                    "yield key => value produces keyed pairs like an associative array, lazily.",
                    "Keyed yields.", diff(pos, i))
    sends = [5, 10, 3, 7, 100, 2, 9, 4, 6]
    for i, sent in enumerate(sends):
        bank.output(lesson, "generator-send",
                    "<?php function gen() { $received = yield 'ready'; "
                    "yield $received * 2; }\n"
                    f"$g = gen(); echo $g->current() . ':'; $g->send({sent}); "
                    "echo $g->current();",
                    f"ready:{sent * 2}",
                    sd(f"ready:{sent*2}", f"ready:{sent}", str(sent * 2),
                       "ready:"),
                    "send() passes a value into the paused yield expression; execution resumes to next yield.",
                    "Two-way communication.", diff(pos, i))
    rets = [(n, n * (n + 1) // 2) for n in [3, 4, 5, 2, 6, 1, 7, 8, 9]]
    for i, (n, total) in enumerate(rets):
        bank.output(lesson, "generator-return-value",
                    f"<?php function gen() {{ $sum = 0; for ($i = 1; $i <= {n}; $i++) "
                    f"{{ $sum += $i; yield $i; }} return $sum; }}\n"
                    "$g = gen(); foreach ($g as $v) {} echo $g->getReturn();",
                    total, nd(total),
                    "A generator's return value is available via getReturn() after exhaustion; foreach ignores it.",
                    "Return after yields.", diff(pos, i))
    deleg = [(2, 2), (3, 1), (1, 4), (2, 3), (4, 2), (3, 3), (5, 1),
             (1, 1), (2, 5)]
    for i, (a, b) in enumerate(deleg):
        out = "".join(str(x) for x in range(1, a + 1)) + \
              "".join(str(x) for x in range(1, b + 1))
        bank.output(lesson, "generator-yield-from",
                    f"<?php function inner($n) {{ for ($i = 1; $i <= $n; $i++) yield $i; }}\n"
                    f"function outer() {{ yield from inner({a}); yield from inner({b}); }}\n"
                    "foreach (outer() as $v) { echo $v; }", out,
                    sd(out, out[::-1], str(a + b), out[:-1]),
                    "yield from delegates to another generator/iterable, flattening its values.",
                    "Delegation flattens.", diff(pos, i))
    mc_rows = [
        ("A function containing yield returns what when called?",
         "A Generator object; body does not run until iterated",
         ["An array of all values", "The first yielded value",
          "null until return"],
         "Calling a generator function creates the Generator lazily.",
         "Lazy creation."),
        ("Memory advantage of generators?",
         "Values produced one at a time; constant memory for huge sequences",
         ["They compress arrays", "They cache everything",
          "They use disk automatically"],
         "Streaming avoids materialising the whole dataset.",
         "Constant memory."),
        ("Can a generator be rewound and iterated twice?",
         "No; once exhausted (or started) it cannot be rewound — create a new one",
         ["Yes, foreach resets it", "Yes with rewind() always",
          "Only string generators"],
         "Generators are single-pass iterators.",
         "Single pass."),
        ("What are Fibers (PHP 8.1)?",
         "Cooperative concurrency primitives: a fiber can suspend and resume, enabling async-style code",
         ["OS threads running in parallel", "A type of array",
          "Database connections"],
         "Fibers suspend/resume manually; they are not parallel threads.",
         "Cooperative, not parallel."),
        ("Fiber::suspend() does what?",
         "Pauses the current fiber and returns control (and a value) to the resumer",
         ["Kills the fiber", "Sleeps the whole process",
          "Yields from a generator"],
         "Suspend/resume is the core fiber mechanism.",
         "Pause and hand back."),
        ("Generator versus array for reading a 1GB CSV?",
         "Generator yielding rows keeps memory flat; array loads everything",
         ["Array is always better", "Generator loads all rows first",
          "No difference"],
         "Streaming rows avoids memory blow-up.",
         "Stream large data."),
        ("What does iterator_to_array do to a generator?",
         "Materialises all yielded values into an array (losing laziness)",
         ["Rewinds it", "Pauses it", "Converts keys to strings only"],
         "Useful for small sets; defeats streaming for large ones.",
         "Materialise values."),
        ("yield inside try/finally in a generator?",
         "finally runs when generator finishes or is destroyed/closed",
         ["finally never runs", "finally runs at creation",
          "Syntax error"],
         "Cleanup in finally is supported for generators.",
         "Cleanup on close."),
        ("Which interface do generators implement?",
         "Iterator (via Generator class)",
         ["ArrayAccess only", "Countable", "JsonSerializable"],
         "Generator implements Iterator, so foreach works.",
         "Iterator interface."),
    ]
    bank.facts(lesson, "generator-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, n in enumerate(ranges):
        choice.append((
            f"Which function lazily yields integers 1..{n}?",
            f"function gen() {{ for ($i = 1; $i <= {n}; $i++) {{ yield $i; }} }}",
            [f"function gen() {{ $a = []; for ($i = 1; $i <= {n}; $i++) {{ $a[] = $i; }} return $a; }} (eager array)",
             f"function gen() {{ return range(1, {n}); }} (eager array)",
             "function gen() { echo 1; }"],
            "Only yield makes it a lazy generator; returning arrays materialises values.",
            "Look for yield.", diff(pos, i)))
    bank.facts(lesson, "generator-choice", choice)
    scenarios = [
        ("Exporting 500k DB rows to CSV without memory blow-up. Approach?",
         "Yield rows from a generator/cursor and write each as it arrives",
         ["fetchAll into array then write", "Load all then implode",
          "Echo rows into a string variable"],
         "Streaming keeps memory constant.",
         "Stream rows.", 2),
        ("Paginating an API where each page fetch is expensive. Pattern?",
         "Generator yielding items, fetching next page only when needed",
         ["Fetch all pages upfront always", "Recursive echo",
          "Store pages in globals"],
         "Lazy pagination fetches on demand.",
         "On-demand pages.", 3),
        ("You need count plus iteration over a generator. Problem/solution?",
         "Generators are single-pass and not Countable; materialise small sets or count during iteration",
         ["Call count() on generator", "Rewind after counting",
          "foreach twice"],
         "Plan for single-pass consumption.",
         "Single-pass limits.", 3),
        ("Async HTTP client built on Fibers: benefit?",
         "Code reads sequentially while suspending during I/O waits, without callbacks",
         ["True CPU parallelism", "No need for error handling",
          "Automatic retries"],
         "Fibers enable cooperative async readability.",
         "Sequential-looking async.", 3),
        ("Infinite sequence of IDs needed, take first 5. Tool?",
         "Generator with while(true) yield, break after 5",
         ["Array of infinite size", "range(1, PHP_INT_MAX) materialised",
          "Recursive function returning array"],
         "Laziness makes infinite sequences representable.",
         "Infinite but lazy.", 2),
        ("Transforming a stream: filter then map without intermediate arrays. Approach?",
         "Compose generators: each yields transformed values from the previous",
         ["array_filter then array_map on huge array",
          "Echo intermediates", "Sort the stream"],
         "Generator composition pipelines lazily.",
         "Lazy pipeline.", 3),
        ("A generator throws midway through foreach. Handling?",
         "Wrap iteration in try/catch; finally in generator cleans up resources",
         ["Exceptions cannot occur in generators", "Restart same generator",
          "Ignore and continue same generator"],
         "Exceptions propagate to the consumer.",
         "Catch around iteration.", 2),
        ("Choosing between array and generator for 10 config values. Best?",
         "Plain array: simpler, countable, reusable",
         ["Generator always", "Fiber", "Recursive generator"],
         "Laziness adds complexity; use it when scale demands.",
         "Simplicity for small data.", 1),
        ("Fiber-based code blocks on CPU-heavy work. Effect?",
         "Cooperative scheduling stalls; other fibers wait until it suspends",
         ["Other fibers run in parallel on other cores automatically",
          "PHP preempts fibers", "Work is discarded"],
         "No preemption: long CPU work blocks the process.",
         "Cooperative limits.", 3),
    ]
    bank.scenarios(lesson, "generator-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Calling a generator function executes its body immediately.", False,
         "Body runs lazily on first iteration.", "Lazy start."),
        ("Generators can yield key => value pairs.", True,
         "Keyed yields are supported.", "Keys allowed."),
        ("A generator can be iterated multiple times with foreach.", False,
         "Single-pass; recreate for another pass.", "One pass only."),
        ("Fibers provide true parallel execution on multiple cores.", False,
         "Cooperative concurrency in one process/thread.", "Not parallel."),
        ("yield from can delegate to arrays and Traversable objects.", True,
         "Delegation works with iterables.", "Delegate to iterable."),
        ("getReturn() before generator finishes throws an exception.", True,
         "Return value only available after completion.", "Finish first."),
        ("Generators implement Iterator.", True,
         "Generator class implements Iterator.", "Iterator."),
        ("send() can pass values into a paused generator.", True,
         "Yield expression receives sent value.", "Two-way."),
        ("iterator_to_array preserves laziness.", False,
         "It materialises everything.", "Eager conversion."),
    ]
    bank.truths(lesson, "generator-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$g = gen(); foreach ($g as $v) { echo $v; } foreach ($g as $v) { echo $v; } // second prints nothing/errors",
         "Create a fresh generator for the second pass: foreach (gen() as $v)",
         ["Call $g->rewind() after exhaustion", "Echo $g",
          "Convert to string"],
         "Generators are single-pass and cannot rewind once started/exhausted.",
         "Single-pass."),
        ("function rows() { $all = fetchAll(); foreach ($all as $r) { yield $r; } } // still OOM",
         "Fetch row-by-row from cursor and yield each; loading all defeats streaming",
         ["Add more yields", "Echo rows", "Use array_map"],
         "Materialising first negates generator memory benefit.",
         "Stream the source."),
        ("echo count(gen());",
         "Count during iteration or materialise small results; generators are not Countable",
         ["Add Countable to function", "Echo gen()",
          "Use strlen"],
         "count() on Generator throws TypeError.",
         "Not countable."),
        ("function gen() { yield 1; return 2; } foreach (gen() as $v) { echo $v; } // expected 12",
         "foreach ignores return value; use getReturn() after iteration for 2",
         ["Yield return value as well if it should be iterated",
          "Echo gen()", "Remove yield"],
         "Only yields are iterated; return is separate.",
         "Return versus yield."),
        ("$fiber->start(); $fiber->resume(); // resume before suspend completes logic errors",
         "Check $fiber->isSuspended() before resume; manage lifecycle explicitly",
         ["Call start twice", "Echo fiber", "Use yield instead everywhere"],
         "Resuming a non-suspended fiber throws FiberError.",
         "Fiber lifecycle."),
        ("function infinite() { while (true) { yield rand(); } } $a = iterator_to_array(infinite());",
         "Take a bounded number with break/limit; materialising infinite stream never ends",
         ["Increase memory limit", "Echo faster", "Sort infinite"],
         "Infinite generators must be consumed with a limit.",
         "Bound consumption."),
        ("$g = gen(); $g->send(5); // first value lost/confusing",
         "Call current() first to reach first yield, then send()",
         ["Send twice", "Echo send result only", "Remove yield"],
         "send before starting advances past first yield, discarding it.",
         "Prime the generator."),
        ("function gen() { yield from [1,2]; yield 3; } // teammate claims syntax error",
         "No bug: yield from delegates to array, then yields 3; output 123",
         ["yield from only works with generators, arrays error",
          "Remove yield 3", "Wrap in echo"],
         "yield from accepts arrays/Traversable.",
         "Delegation targets."),
        ("try { foreach (gen() as $v) { process($v); } } catch (Exception $e) { foreach (gen2...) } // retry reuses exhausted $g variable",
         "Recreate generator for retry; exhausted generator cannot restart",
         ["Rewind $g", "Echo $e and continue same $g",
          "Remove catch"],
         "Retry needs a fresh generator instance.",
         "Fresh instance."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "generator-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------- L14 secure PDO & architecture
def l14(bank, lesson, pos):
    queries = [
        ("SELECT * FROM users WHERE email = :email", "email"),
        ("SELECT * FROM orders WHERE id = :id", "id"),
        ("SELECT name FROM products WHERE sku = :sku", "sku"),
        ("DELETE FROM sessions WHERE token = :token", "token"),
        ("UPDATE users SET name = :name WHERE id = :id", ["name", "id"]),
        ("SELECT * FROM posts WHERE slug = :slug", "slug"),
        ("INSERT INTO logs (message) VALUES (:message)", "message"),
        ("SELECT * FROM carts WHERE user_id = :user_id", "user_id"),
        ("SELECT COUNT(*) FROM comments WHERE post_id = :post_id", "post_id"),
    ]
    for i, (sql, param) in enumerate(queries):
        params = param if isinstance(param, list) else [param]
        bindings = ", ".join(f"'{name}' => $value" for name in params)
        bank.output(lesson, "pdo-prepared-placeholder",
                    f"<?php $stmt = $pdo->prepare('{sql}');\n"
                    f"$stmt->execute([{bindings}]);\n"
                    "echo 'ok'; // every placeholder bound; no HY093 error",
                    "ok", sd("ok", "fail", sql, "PDOException (HY093)"),
                    "Prepared statement separates SQL structure from data, "
                    "preventing injection. Every placeholder must be bound: "
                    "a missing binding throws PDOException HY093 under "
                    "ERRMODE_EXCEPTION.",
                    "Bind every placeholder; never interpolate.", diff(pos, i))
    rows = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(rows):
        bank.output(lesson, "pdo-fetch-assoc",
                    "<?php // $stmt executed; fetch returns one row:\n"
                    f"$user = ['name' => '{name}', 'role' => '{role}']; "
                    "// PDO::FETCH_ASSOC shape\n"
                    "echo $user['name'] . '/' . $user['role'];",
                    f"{name}/{role}",
                    sd(f"{name}/{role}", f"{role}/{name}", name, "Array"),
                    "FETCH_ASSOC returns column names as keys.",
                    "Associative row.", diff(pos, i))
    tx = [("commit", "saved"), ("rollBack", "undone"), ("commit", "saved"),
          ("rollBack", "undone"), ("commit", "saved"), ("commit", "saved"),
          ("rollBack", "undone"), ("commit", "saved"), ("rollBack", "undone")]
    tx_ops = ["transfer funds", "create order + items", "update inventory",
              "register user + profile", "apply coupon + charge",
              "import batch rows", "move stock between warehouses",
              "book seat + payment", "merge accounts"]
    for i, (action, out) in enumerate(tx):
        bank.output(lesson, "pdo-transactions",
                    "<?php $pdo->beginTransaction();\n"
                    f"try {{ /* {tx_ops[i]} */ "
                    f"$pdo->{action}(); echo '{out}'; }} "
                    "catch (Throwable $e) { $pdo->rollBack(); echo 'undone'; }",
                    out, sd(out, "saved" if out == "undone" else "undone",
                            "Error", "Nothing is printed"),
                    "Transactions commit all changes or roll back all, preserving atomicity.",
                    "All or nothing.", diff(pos, i))
    hashes = [NAMES[i].lower() + "123" for i in range(9)]
    for i, pw in enumerate(hashes):
        bank.output(lesson, "password-hash-verify",
                    f"<?php $hash = password_hash('{pw}', PASSWORD_DEFAULT);\n"
                    f"echo password_verify('{pw}', $hash) ? 'match' : 'no';",
                    "match", sd("match", "no", pw, "Error"),
                    "password_hash salts and stretches; password_verify checks "
                    "without ever storing plaintext.",
                    "Hash and verify.", diff(pos, i))
    escapes = ["<script>alert(1)</script>", "<b>bold</b>", "a & b",
               '"quoted"', "<img src=x>", "5 > 3 & 2 < 4", "<a href='#'>x</a>",
               "O'Brien", "<div>hi</div>"]
    import html as _html
    for i, raw in enumerate(escapes):
        out = _html.escape(raw, quote=True).replace("&#x27;", "&#039;")
        bank.output(lesson, "htmlspecialchars-escape",
                    f"<?php echo htmlspecialchars({raw!r}, ENT_QUOTES, 'UTF-8');",
                    out, sd(out, raw, _html.escape(raw, quote=False), "Error"),
                    "htmlspecialchars encodes <, >, &, and quotes (ENT_QUOTES) "
                    "so user text cannot break out as HTML/JS.",
                    "Escape for HTML context.", diff(pos, i))
    di = [(NAMES[i], ROLES[i]) for i in range(9)]
    for i, (name, role) in enumerate(di):
        bank.output(lesson, "dependency-injection",
                    "<?php class UserRepository {\n"
                    "    public function findRole(string $name): string {\n"
                    f"        return '{role}'; // row fetched via PDO prepared statement\n"
                    "    }\n}\n"
                    "class UserService {\n"
                    "    public function __construct(private UserRepository $repo) {}\n"
                    "    public function describe(string $name): string {\n"
                    "        return $name . ' is ' . $this->repo->findRole($name);\n"
                    "    }\n}\n"
                    f"$service = new UserService(new UserRepository());\n"
                    f"echo $service->describe('{name}');",
                    f"{name} is {role}",
                    sd(f"{name} is {role}", f"{role} is {name}", name, "Error"),
                    "Constructor injection: service depends on repository "
                    "abstraction, so tests can substitute a fake instead of "
                    "a real PDO connection.",
                    "Inject the repository.", diff(pos, i))
    mc_rows = [
        ("Why do prepared statements prevent SQL injection?",
         "SQL structure is parsed separately; bound values are treated as data, never SQL",
         ["They escape quotes by doubling", "They hide the query",
          "They encrypt input"],
         "Separation of code and data is the protection.",
         "Code/data separation."),
        ("bindValue versus bindParam?",
         "bindValue copies the value now; bindParam binds by reference, evaluated at execute",
         ["They are identical", "bindParam copies now",
          "bindValue only for strings"],
         "Reference binding matters in loops reusing a variable.",
         "Copy versus reference."),
        ("PDO error mode best practice?",
         "PDO::ERRMODE_EXCEPTION so failures throw PDOException",
         ["Silent mode and check every return manually everywhere",
          "Warning mode in production shown to users",
          "No error handling"],
         "Exceptions prevent silently ignored DB failures.",
         "Throw on error."),
        ("fetch() versus fetchAll()?",
         "fetch returns next row (or false); fetchAll returns all remaining rows as array",
         ["fetchAll returns one row", "fetch returns all rows",
          "Both return counts"],
         "Use fetch in loops for large results to save memory.",
         "One versus all."),
        ("Emulated prepares (PDO::ATTR_EMULATE_PREPARES)?",
         "Disable emulation to use real server-side prepares where supported",
         ["Emulation is more secure", "It disables placeholders",
          "It encrypts queries"],
         "Real prepares give stronger separation, especially with charsets.",
         "Real prepares."),
        ("Storing passwords correctly?",
         "password_hash() with PASSWORD_DEFAULT/Argon2id; verify with password_verify()",
         ["MD5 hash", "Plaintext with encryption key in code",
          "SHA256 unsalted"],
         "Slow salted hashing resists brute force.",
         "Slow salted hash."),
        ("CSRF protection for state-changing forms?",
         "Per-session token validated on POST, plus SameSite cookies",
         ["Prepared statements", "htmlspecialchars",
          "Hiding the form"],
         "Tokens prove the request originated from your form.",
         "Token validation."),
        ("What is SQL injection via ORDER BY column name risk?",
         "Placeholders cannot bind identifiers; whitelist allowed column names",
         ["Bind column as parameter works", "Escape with quotes",
          "Use echo"],
         "Identifiers need an allowlist mapping.",
         "Whitelist identifiers."),
        ("Least-privilege DB user means...",
         "App DB account has only needed permissions (no DROP/GRANT in prod)",
         ["Root account for convenience", "Shared admin across apps",
          "No password"],
         "Limit blast radius if compromised.",
         "Minimal permissions."),
    ]
    bank.facts(lesson, "pdo-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (sql, param) in enumerate(queries):
        params = param if isinstance(param, list) else [param]
        bindings = ", ".join(f"'{name}' => $input" for name in params)
        choice.append((
            f"Which is the safe way to run: {sql} with user input?",
            f"$stmt = $pdo->prepare('{sql}'); $stmt->execute([{bindings}]);",
            [f"$pdo->query(str_replace(':{params[0]}', $input, '{sql}'));",
             f"$pdo->exec(\"{sql}\" . $input);",
             f"$stmt = $pdo->prepare('{sql}'); $stmt->execute(); // bind nothing"],
            "Prepare and bind every placeholder; never interpolate input "
            "into SQL. Missing bindings throw HY093 under ERRMODE_EXCEPTION.",
            "Bind every placeholder.", diff(pos, i)))
    bank.facts(lesson, "pdo-safe-choice", choice)
    scenarios = [
        ("Login query built as \"... WHERE email = '$email'\" with user input. Fix?",
         "Prepared statement with :email placeholder and bound value",
         ["Addslashes on email", "strtolower email", "Hide login form"],
         "Interpolation enables injection (' OR '1'='1).",
         "Parameterise.", 2),
        ("Transferring money between accounts: debit then credit. Requirement?",
         "Wrap both updates in a transaction; roll back on any failure",
         ["Two separate autocommit updates", "Echo balances between",
          "Use prepared statements only, no transaction"],
         "Atomicity prevents money vanishing between steps.",
         "Transaction atomicity.", 2),
        ("Displaying a user comment containing <script>. Defence?",
         "htmlspecialchars on output (context-appropriate escaping)",
         ["Prepared statements", "password_hash", "Trim the comment"],
         "XSS defence is output encoding.",
         "Escape output.", 2),
        ("Sorting by user-chosen column. Safe approach?",
         "Map input through a whitelist of allowed columns/directions",
         ["Bind column name as placeholder", "Interpolate raw input",
          "Escape quotes only"],
         "Identifiers cannot be bound; whitelist them.",
         "Allowlist identifiers.", 3),
        ("Service class creates its own PDO connection internally with hard-coded credentials. Refactor?",
         "Inject PDO/config via constructor; credentials from environment",
         ["Global $pdo everywhere", "Hard-code in more places",
          "Echo credentials for debugging"],
         "DI plus env config improves testability and security.",
         "Inject dependencies.", 2),
        ("LIKE search with user term containing % and _. Handling?",
         "Bind parameter and escape LIKE wildcards if literal match intended",
         ["Interpolate term", "Remove prepared statement",
          "Use == comparison"],
         "Binding stops injection; wildcard escaping stops pattern abuse.",
         "Escape wildcards.", 3),
        ("Error page shows PDOException message with SQL and table names. Fix?",
         "Log details server-side; show generic error to users",
         ["Show more detail", "Disable logging", "Echo DSN"],
         "Information disclosure aids attackers.",
         "Generic user errors.", 2),
        ("Mass assignment: updating user row from $_POST directly. Risk/fix?",
         "Whitelist updatable fields explicitly; never bind arbitrary keys",
         ["Prepared statements alone fix it", "Echo POST first",
          "Use GET instead"],
         "Attackers could set is_admin; allowlist fields.",
         "Field allowlist.", 3),
        ("Session cookie security flags. Best set?",
         "HttpOnly, Secure (HTTPS), SameSite=Lax/Strict",
         ["No flags for compatibility", "JavaScript-readable always",
          "Domain-wide wildcard"],
         "Flags mitigate XSS theft, interception, and CSRF.",
         "Cookie hardening.", 2),
    ]
    bank.scenarios(lesson, "security-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("Prepared statements with bound parameters prevent SQL injection for values.", True,
         "Data never parsed as SQL.", "Separation."),
        ("Escaping input with addslashes is equivalent to prepared statements.", False,
         "Escaping is fragile; parameterise.", "Parameterise."),
        ("Placeholders can bind table/column names.", False,
         "Only values; identifiers need whitelists.", "Values only."),
        ("password_hash output includes the salt.", True,
         "Salt and algorithm encoded in hash string.", "Self-contained hash."),
        ("htmlspecialchars prevents SQL injection.", False,
         "It prevents XSS; prepared statements prevent SQLi.", "Right defence."),
        ("Transactions guarantee all-or-nothing updates.", True,
         "Atomicity property.", "Atomicity."),
        ("ERRMODE_EXCEPTION is recommended for PDO.", True,
         "Failures throw instead of silent false.", "Throw on error."),
        ("Storing passwords with MD5 is acceptable if salted once globally.", False,
         "Fast hashes are brute-forceable; use password_hash.", "Slow hashing."),
        ("fetchAll on a huge result set can exhaust memory.", True,
         "Fetch row-by-row for large sets.", "Memory."),
    ]
    bank.truths(lesson, "security-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("$sql = \"SELECT * FROM users WHERE email = '$email'\"; $pdo->query($sql);",
         "Use prepare with :email placeholder and bind the value",
         ["addslashes($email) and keep interpolation",
          "strtolower($email)", "Echo $sql for debugging in prod"],
         "Direct interpolation is classic SQL injection.",
         "Injection hole."),
        ("echo $_GET['name']; // reflected in page",
         "Escape: echo htmlspecialchars($_GET['name'] ?? '', ENT_QUOTES, 'UTF-8');",
         ["Use prepared statement", "Trim only", "strtoupper"],
         "Unescaped reflection enables XSS.",
         "Reflected XSS."),
        ("$user->password = md5($_POST['password']);",
         "Use password_hash($_POST['password'], PASSWORD_DEFAULT)",
         ["Use sha1", "Salt MD5 with username", "Encrypt with base64"],
         "MD5 is fast and broken for passwords.",
         "Weak hashing."),
        ("$pdo->beginTransaction(); debit(); creditThrows(); $pdo->commit(); // no catch",
         "Wrap in try/catch and rollBack on Throwable",
         ["Commit anyway", "Echo error and commit", "Remove transaction"],
         "Without rollback, partial transfer persists.",
         "Missing rollback."),
        ("$order = $_GET['sort']; $sql = \"SELECT * FROM t ORDER BY $order\";",
         "Whitelist allowed sort columns/directions before interpolating identifier",
         ["Bind :sort placeholder for column", "addslashes($order)",
          "Echo $order"],
         "Identifier injection; placeholders cannot bind columns.",
         "Identifier whitelist."),
        ("$stmt->bindParam(':id', $id); $id = 5; $stmt->execute(); // expected original id 1",
         "bindParam is by reference; use bindValue to capture value at bind time",
         ["Execute twice", "Rename placeholder", "Echo $id"],
         "Reference binding sees later assignment.",
         "Reference binding."),
        ("new PDO($dsn, $user, $pass); // errors silent, queries fail unnoticed",
         "Set PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION",
         ["Echo DSN", "Use query() everywhere", "Disable errors"],
         "Silent mode hides DB failures.",
         "Error mode."),
        ("foreach ($_POST as $k => $v) { updateUserField($k, $v); }",
         "Whitelist allowed fields; ignore others like is_admin",
         ["Prepared statements make any field safe",
          "Echo POST keys", "Use GET"],
         "Mass assignment vulnerability.",
         "Field allowlist."),
        ("if ($_POST) { transferMoney(); } // no CSRF token check",
         "Validate per-session CSRF token before state-changing POST",
         ["Check referer only as sole defence", "Use prepared statement",
          "Hide form button"],
         "Missing CSRF protection allows forged requests.",
         "CSRF token."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "security-bugs",
                 "What is the best fix for this code?", f"<?php {code}",
                 correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------- L15 PHPUnit testing
def l15(bank, lesson, pos):
    adds = [(2, 3), (10, 5), (7, 8), (0, 0), (100, 23), (6, 6), (15, 4),
            (9, 1), (50, 50)]
    for i, (a, b) in enumerate(adds):
        bank.output(lesson, "phpunit-assert-same",
                    "<?php final class CalculatorTest extends TestCase {\n"
                    "public function testAdds(): void {\n"
                    f"$this->assertSame({a+b}, Calculator::add({a}, {b})); }} }}\n"
                    f"// Calculator::add returns {a} + {b}. Test result?",
                    "Pass", sd("Pass", "Fail", "Error", "Skipped"),
                    f"assertSame checks value and type; {a}+{b}={a+b} as int passes.",
                    "Same value and type.", diff(pos, i))
    assert_cases = [
        ("assertSame(5, '5')", "Fail"), ("assertEquals(5, '5')", "Pass"),
        ("assertTrue(1 === 1)", "Pass"), ("assertFalse(2 < 1)", "Pass"),
        ("assertCount(3, [1,2,3])", "Pass"),
        ("assertContains('b', ['a','b'])", "Pass"),
        ("assertSame([1,2], [2,1])", "Fail"),
        ("assertNull(null)", "Pass"), ("assertNotEmpty('x')", "Pass"),
    ]
    for i, (assertion, out) in enumerate(assert_cases):
        bank.output(lesson, "phpunit-assertion-kinds",
                    f"<?php // In a PHPUnit test:\n$this->{assertion};\n"
                    "// Test result?", out,
                    sd(out, "Fail" if out == "Pass" else "Pass", "Error",
                       "Skipped"),
                    "assertSame is strict (type+value/order for arrays); "
                    "assertEquals is loose comparison.",
                    "Strict versus loose assertions.", diff(pos, i))
    providers = [([2, 3, 5], "Pass"), ([2, 3, 6], "Fail"),
                 ([10, 10, 20], "Pass"), ([1, 1, 3], "Fail"),
                 ([5, 5, 10], "Pass"), ([7, 8, 15], "Pass"),
                 ([7, 8, 14], "Fail"), ([0, 5, 5], "Pass"),
                 ([3, 4, 8], "Fail")]
    for i, ((a, b, expected), out) in enumerate(providers):
        bank.output(lesson, "phpunit-data-provider",
                    "<?php #[DataProvider('cases')]\n"
                    f"public function testAdd(int $a, int $b, int $exp): void {{\n"
                    "$this->assertSame($exp, Calculator::add($a, $b)); }\n"
                    f"// One case: a={a}, b={b}, expected={expected}. Result?",
                    out, sd(out, "Fail" if out == "Pass" else "Pass",
                            "Error", "Skipped"),
                    f"Data provider feeds cases; {a}+{b}={a+b} versus expected {expected}.",
                    "Check the case arithmetic.", diff(pos, i))
    mocks = [NAMES[i] for i in range(9)]
    for i, name in enumerate(mocks):
        bank.output(lesson, "phpunit-mock-double",
                    "<?php class Notifier { public function __construct(private $mailer) {} "
                    "public function notify($n) { return $this->mailer->send($n); } }\n"
                    "$mailer = $this->createMock(Mailer::class);\n"
                    f"$mailer->method('send')->willReturn(true);\n"
                    f"$service = new Notifier($mailer);\n"
                    f"echo $service->notify('{name}') ? 'sent' : 'failed';",
                    "sent", sd("sent", "failed", "Error", name),
                    "Mock returns configured true, so notifier reports sent without real email.",
                    "Stubbed return value.", diff(pos, i))
    exceptions = ["InvalidArgumentException", "DomainException",
                  "RuntimeException", "LogicException", "OutOfRangeException",
                  "LengthException", "OverflowException",
                  "UnexpectedValueException", "BadMethodCallException"]
    for i, exc in enumerate(exceptions):
        bank.output(lesson, "phpunit-expect-exception",
                    f"<?php public function testRejects(): void {{\n"
                    f"$this->expectException({exc}::class);\n"
                    f"throw new {exc}('bad'); }}\n// Test result?",
                    "Pass", sd("Pass", "Fail", "Error", "Skipped"),
                    "expectException declares the expected throw; matching exception passes.",
                    "Expected exception.", diff(pos, i))
    setups = [1, 2, 3, 5, 8, 10, 0, 4, 6]
    for i, n in enumerate(setups):
        bank.output(lesson, "phpunit-setup-fixture",
                    "<?php class CounterTest extends TestCase {\n"
                    "private Counter $c;\n"
                    f"protected function setUp(): void {{ $this->c = new Counter({n}); }}\n"
                    "public function testInc(): void { $this->c->inc();\n"
                    f"$this->assertSame({n+1}, $this->c->value()); }} }}\n// Result?",
                    "Pass", sd("Pass", "Fail", "Error", "Skipped"),
                    "setUp runs before each test, creating a fresh fixture.",
                    "Fresh fixture per test.", diff(pos, i))
    mc_rows = [
        ("PHPUnit test class convention?",
         "Extends PHPUnit\\Framework\\TestCase; test methods start with test or use #[Test]",
         ["Any class with echo", "Methods named check* only",
          "Extends Exception"],
         "Discovery relies on TestCase plus test prefix/attribute.",
         "TestCase plus test prefix."),
        ("assertSame versus assertEquals?",
         "Same: identical value+type (===); Equals: loose equality (==)",
         ["Same is loose", "Equals checks type",
          "Identical behaviour"],
         "Prefer assertSame for precision.",
         "Strict versus loose."),
        ("What is a test double / mock?",
         "A fake collaborator with configured behaviour to isolate the unit under test",
         ["A copy of production database", "A second test run",
          "A duplicated assertion"],
         "Mocks/stubs replace slow or external dependencies.",
         "Isolate the unit."),
        ("Arrange-Act-Assert pattern?",
         "Set up inputs, execute the code, verify the outcome",
         ["Assert first, then arrange", "Only assert",
          "Arrange production data"],
         "AAA structures readable tests.",
         "Setup, execute, verify."),
        ("Data providers in PHPUnit 10+ use...?",
         "#[DataProvider('methodName')] attribute returning iterable of cases",
         ["@dataProvider only in all versions", "Global arrays",
          "CSV files only"],
         "Attributes replace doc-block annotations in modern PHPUnit.",
         "Attribute syntax."),
        ("setUp() versus setUpBeforeClass()?",
         "setUp runs before each test; setUpBeforeClass once per class",
         ["Both once per class", "setUp runs after tests",
          "Identical"],
         "Per-test fixtures ensure isolation.",
         "Per test versus per class."),
        ("Code coverage measures...?",
         "Which lines/branches tests execute; high coverage does not guarantee good assertions",
         ["Test quality directly", "Performance",
          "Number of bugs"],
         "Coverage finds untested code, not correctness.",
         "Execution, not quality."),
        ("A flaky test is...",
         "One that passes/fails non-deterministically (time, order, network)",
         ["A slow test", "A test with mocks", "A skipped test"],
         "Flakiness destroys trust; fix root cause or quarantine.",
         "Non-deterministic."),
        ("Integration test versus unit test?",
         "Integration exercises multiple components (e.g. real DB); unit isolates one class with doubles",
         ["Unit tests use real DB always", "Integration tests are faster",
          "No difference"],
         "Pyramid: many unit, fewer integration, few end-to-end.",
         "Scope difference."),
    ]
    bank.facts(lesson, "phpunit-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    for i, (a, b) in enumerate(adds):
        choice.append((
            f"Which assertion strictly verifies Calculator::add({a}, {b}) returns int {a+b}?",
            f"$this->assertSame({a+b}, Calculator::add({a}, {b}));",
            [f"$this->assertEquals('{a+b}', Calculator::add({a}, {b}));",
             f"echo Calculator::add({a}, {b}) === {a+b};",
             f"$this->assertTrue(Calculator::add({a}, {b}));"],
            "assertSame with int expected checks type and value.",
            "Strict assertion.", diff(pos, i)))
    bank.facts(lesson, "phpunit-choice", choice)
    scenarios = [
        ("A bug fix needs regression protection. Best first step?",
         "Write a failing test reproducing the bug, fix, watch it pass",
         ["Fix and hope", "Add echo debugging permanently",
          "Skip test because fix is small"],
         "Regression tests lock in fixes.",
         "Red, green, refactor.", 2),
        ("Testing a service that sends email. Approach?",
         "Inject mailer interface; use mock/fake asserting send called",
         ["Send real emails in CI", "Disable service",
          "Test only by manual clicking"],
         "Doubles isolate and verify interactions.",
         "Fake the mailer.", 2),
        ("Tests pass alone but fail together. Likely cause?",
         "Shared mutable state / test order dependence; isolate fixtures",
         ["PHPUnit bug always", "Too many assertions",
          "Coverage too high"],
         "Isolation failures cause order dependence.",
         "Shared state.", 3),
        ("Many input/output combos for a parser. Best structure?",
         "Data provider with named cases",
         ["Copy-paste 30 test methods", "One giant test with loops and no case names",
          "Echo outputs"],
         "Providers keep cases declarative.",
         "Data provider.", 2),
        ("Testing time-dependent expiry logic. Best?",
         "Inject a clock abstraction and control time in tests",
         ["sleep() in tests", "Use real time and hope",
          "Skip expiry tests"],
         "Clock injection makes time deterministic.",
         "Control time.", 3),
        ("A test asserts implementation details (private method called). Better?",
         "Assert observable behaviour/output through public API",
         ["Make privates public for tests", "Mock the class under test",
          "Remove assertions"],
         "Behaviour tests survive refactoring.",
         "Test behaviour.", 3),
        ("CI test suite takes 40 minutes. Strategy?",
         "Parallelise, split unit/integration, remove sleeps/network, profile slowest tests",
         ["Delete tests", "Run only on release day",
          "Add retries everywhere"],
         "Fast feedback keeps tests useful.",
         "Speed up feedback.", 3),
        ("Expecting an exception but code also echoes output. Assertion help?",
         "expectException plus expectOutputString if output matters; ideally remove echo from domain code",
         ["Ignore output always", "Catch and swallow",
          "Assert true"],
         "Output assertions catch stray echoes.",
         "Output expectations.", 2),
        ("Legacy code with no tests needs change. Approach?",
         "Characterisation tests around current behaviour first, then refactor",
         ["Rewrite everything blind", "Add tests after shipping",
          "Only manual test"],
         "Characterisation tests create a safety net.",
         "Safety net first.", 3),
    ]
    bank.scenarios(lesson, "phpunit-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("assertSame(1, '1') fails.", True,
         "Strict type check.", "Type matters."),
        ("setUp runs before every test method.", True,
         "Fresh fixture per test.", "Per-test setup."),
        ("Mocks can verify a method was called with specific arguments.", True,
         "expects/with constraints.", "Interaction verification."),
        ("100% coverage guarantees no bugs.", False,
         "Assertions may be weak; logic errors remain.", "Coverage limits."),
        ("Test methods must return void in modern PHPUnit.", True,
         "public function testX(): void convention.", "Void tests."),
        ("expectException must be set before the throwing code runs.", True,
         "Declare expectation first.", "Order matters."),
        ("Data providers can supply named cases for clearer failures.", True,
         "String keys name datasets.", "Named cases."),
        ("Unit tests should hit the real network for realism.", False,
         "Network makes tests slow/flaky; use doubles.", "Isolate units."),
        ("A test with no assertions is risky (PHPUnit may warn).", True,
         "Risky tests assert nothing.", "Assert something."),
    ]
    bank.truths(lesson, "phpunit-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("public function addsNumbers(): void { $this->assertSame(5, add(2,3)); } // never runs",
         "Name it testAddsNumbers or add #[Test] attribute for discovery",
         ["Make it static", "Echo result", "Remove assert"],
         "PHPUnit discovers test-prefixed or attributed methods.",
         "Discovery naming."),
        ("$this->assertEquals(5, '5'); // type bug slips through",
         "Use assertSame(5, ...) to enforce int type",
         ["Use assertTrue", "Quote expected", "Remove assertion"],
         "Loose equality hides type regressions.",
         "Strict assertion."),
        ("$this->expectException(InvalidArgumentException::class); // placed after throwing call",
         "Move expectException before the code that throws",
         ["Add echo", "Catch exception manually and assert true",
          "Remove expectation"],
         "Expectation must be registered before the throw.",
         "Expectation order."),
        ("private static $shared; // tests mutate shared state, order-dependent failures",
         "Create fresh fixture in setUp; avoid shared mutable statics",
         ["Run tests in fixed order forever", "Add retries",
          "Delete failing test"],
         "Shared state breaks isolation.",
         "Test isolation."),
        ("$mailer->expects($this->once())->method('send'); // service sends twice in new feature, test updated blindly",
         "Verify intended behaviour: update expectation only if two sends are correct",
         ["Change to any() to silence", "Remove mock", "Echo sends"],
         "Expectations encode behaviour; investigate before loosening.",
         "Behaviour change."),
        ("public function testSleep(): void { sleep(5); $this->assertTrue(true); }",
         "Inject clock/fake time instead of real sleeping; assert real behaviour",
         ["Increase sleep", "Mark risky", "Echo time"],
         "Sleeps slow suites and assert nothing meaningful.",
         "Fake time."),
        ("$this->assertTrue($result == 5); // poor failure message",
         "Use assertSame(5, $result) for clear diff output",
         ["Add echo $result", "Assert false", "Remove test"],
         "Specific assertions give diagnostic failures.",
         "Assertion clarity."),
        ("class FooTest extends TestCase { public function testX() { $this->assertSame(1,1); } } // missing void, teammate claims fatal",
         "Works in many versions but add : void to match modern PHPUnit signature expectations",
         ["Remove TestCase", "Make test static", "Rename class"],
         "Modern PHPUnit expects void return; older may tolerate.",
         "Signature convention."),
        ("// Integration test uses production database credentials",
         "Use isolated test database/fixtures; never production data in tests",
         ["Read-only is fine always", "Echo credentials", "Skip cleanup"],
         "Tests must not touch production data.",
         "Test environment isolation."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "phpunit-bugs",
                 "What is the best fix (or verdict) for this code?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


# ------------------------------------------- L16 OPcache & performance
def l16(bank, lesson, pos):
    loops = [(100, 3), (50, 2), (200, 5), (10, 10), (1000, 1), (25, 4),
             (80, 3), (60, 6), (40, 2)]
    for i, (users, per) in enumerate(loops):
        # N+1: 1 query for users + 1 per user
        bank.output(lesson, "perf-n-plus-one-count",
                    f"<?php // 1 query loads {users} users; loop runs 1 query per user\n"
                    f"$queries = 1 + {users}; echo $queries;",
                    users + 1, nd(users + 1),
                    f"N+1 pattern: 1 + {users} = {users+1} queries. Eager loading collapses to ~2.",
                    "Count queries.", diff(pos, i))
    memo = [(10, 55), (5, 15), (20, 210), (3, 6), (7, 28), (15, 120),
            (1, 1), (12, 78), (8, 36)]
    for i, (n, total) in enumerate(memo):
        bank.output(lesson, "perf-memoization",
                    f"<?php // Memoised sum 1..{n} computed once, cached\n"
                    f"$cache = []; function sumTo($n) {{ global $cache; "
                    f"return $cache[$n] ??= $n * ($n + 1) / 2; }}\n"
                    f"echo sumTo({n}) . ':' . sumTo({n});",
                    f"{total}:{total}",
                    sd(f"{total}:{total}", str(total), f"{total}:0",
                       f"{n}:{n}"),
                    "Memoisation caches results; second call returns cached value. Formula gives triangular number.",
                    "Cache hit second time.", diff(pos, i))
    opcache_rows = [(True, 128, 96), (True, 256, 180), (True, 64, 40),
                    (False, 128, 0), (True, 512, 300), (True, 128, 120),
                    (True, 256, 64), (False, 64, 0), (True, 1024, 700)]
    for i, (enabled, total_mb, used_mb) in enumerate(opcache_rows):
        free_mb = total_mb - used_mb
        out = f"{'on' if enabled else 'off'}:{free_mb}MB free"
        bank.output(lesson, "opcache-status",
                    "<?php $status = opcache_get_status();\n"
                    f"// opcache_enable={1 if enabled else 0}, memory {total_mb}MB, used {used_mb}MB\n"
                    "$enabled = $status['opcache_enabled'] ?? false;\n"
                    "$free = $status['memory_usage']['free_memory'] ?? 0;\n"
                    "echo ($enabled ? 'on' : 'off') . ':' . intdiv($free, 1048576) . 'MB free';",
                    out, sd(out, f"{'off' if enabled else 'on'}:{free_mb}MB free",
                            f"{'on' if enabled else 'off'}:{used_mb}MB free",
                            "Error"),
                    "opcache_get_status reports whether OPcache is enabled "
                    "and its memory usage; free = total - used. Disabled "
                    "OPcache recompiles every file on every request.",
                    "Enabled flag plus free memory.", diff(pos, i))
    pages = [(100, 10), (57, 10), (200, 25), (9, 10),
             (1000, 50), (33, 10), (80, 20), (45, 15),
             (120, 30)]
    for i, (total, per) in enumerate(pages):
        page_count = -(-total // per)  # ceil(total / per)
        bank.output(lesson, "perf-pagination",
                    f"<?php $total = {total}; $perPage = {per}; "
                    "echo (int) ceil($total / $perPage);",
                    page_count, nd(page_count),
                    f"Pagination limits rows per request; ceil({total}/{per}) = {page_count} pages.",
                    "Ceiling division.", diff(pos, i))
    cache_hits = [(90, 100), (45, 50), (8, 10), (180, 200), (27, 30),
                  (64, 80), (99, 100), (15, 20), (72, 90)]
    for i, (hits, total) in enumerate(cache_hits):
        pct = hits * 100 // total
        bank.output(lesson, "perf-cache-hit-rate",
                    f"<?php $hits = {hits}; $total = {total}; "
                    "echo intdiv($hits * 100, $total) . '%';",
                    f"{pct}%", sd(f"{pct}%", f"{100-pct}%", f"{hits}%",
                                   f"{pct}"),
                    "Cache hit rate shows effectiveness; high hit rate means fewer expensive recomputations/queries.",
                    "Hits over total.", diff(pos, i))
    opcache_ini = [(1, 128, 10000), (1, 256, 20000), (0, 128, 10000),
                   (1, 64, 5000), (1, 512, 50000), (1, 128, 4000),
                   (0, 64, 2000), (1, 1024, 100000), (1, 192, 15000)]
    for i, (enable, memory_mb, max_files) in enumerate(opcache_ini):
        out = f"{'enabled' if enable else 'disabled'}:{memory_mb}MB:{max_files} files"
        bank.output(lesson, "opcache-ini-config",
                    "; php.ini production settings:\n"
                    f"; opcache.enable={enable}\n"
                    f"; opcache.memory_consumption={memory_mb}\n"
                    f"; opcache.max_accelerated_files={max_files}\n"
                    "<?php echo (ini_get('opcache.enable') ? 'enabled' : 'disabled')\n"
                    "    . ':' . ini_get('opcache.memory_consumption') . 'MB:'\n"
                    "    . ini_get('opcache.max_accelerated_files') . ' files';",
                    out, sd(out, f"{'disabled' if enable else 'enabled'}:{memory_mb}MB:{max_files} files",
                            f"{'enabled' if enable else 'disabled'}:{max_files}MB:{memory_mb} files",
                            "Error"),
                    "Production OPcache tuning: enable it, size shared "
                    "memory for the codebase, and allow enough accelerated "
                    "files so scripts are not evicted/recompiled.",
                    "Enable, memory, max files.", diff(pos, i))
    mc_rows = [
        ("OPcache does what?",
         "Caches compiled PHP bytecode in shared memory, avoiding re-parsing files each request",
         ["Caches HTML output", "Caches database rows",
          "Minifies JavaScript"],
         "Opcode caching removes compile overhead per request.",
         "Bytecode cache."),
        ("OPcache preloading (PHP 7.4+)?",
         "Loads specified files/classes into memory at server start, permanently available",
         ["Preloads database", "Downloads packages",
          "Warms browser cache"],
         "Preloaded code avoids per-request loading/linking.",
         "Startup loading."),
        ("PHP JIT (8.0+) benefits most...?",
         "CPU-heavy long-running computations; typical web I/O-bound apps gain less",
         ["Database queries", "Network latency", "HTML rendering in browser"],
         "JIT compiles hot code to machine code; I/O waits dominate web apps.",
         "CPU-bound gains."),
        ("composer install --optimize-autoloader does what?",
         "Generates authoritative classmap for faster class lookup",
         ["Deletes vendor", "Updates packages",
          "Enables OPcache"],
         "Classmap avoids filesystem probing per class.",
         "Classmap lookup."),
        ("N+1 query problem is...",
         "One query for a list plus one per item for related data; fix with eager loading/JOIN",
         ["Too many indexes", "One slow query",
          "Missing OPcache"],
         "Query count grows with list size.",
         "Per-item queries."),
        ("APCu is used for...",
         "In-memory user cache on a single server (shared across requests)",
         ["Distributed cache across servers", "Session storage only",
          "Opcode caching"],
         "APCu is local; Redis/Memcached for distributed.",
         "Local shared cache."),
        ("Profiling before optimising means...",
         "Measure with tools (Xdebug profiler, Blackfire, Tideways) to find real hotspots",
         ["Guess and rewrite everything", "Add caches everywhere blindly",
          "Upgrade PHP only"],
         "Optimise measured bottlenecks, not hunches.",
         "Measure first."),
        ("Database index helps when...?",
         "Queries filter/join/order by indexed columns, avoiding full table scans",
         ["Always for every column", "Only for inserts",
          "It replaces prepared statements"],
         "Indexes trade write cost/storage for read speed.",
         "Read speed trade-off."),
        ("opcache.validate_timestamps=0 in production means...",
         "PHP never checks file changes; deploy must reset OPcache/restart FPM",
         ["Files reload every request", "OPcache disabled",
          "Timestamps validated twice"],
         "Maximum performance, but deploys must invalidate.",
         "Deploy invalidation."),
    ]
    bank.facts(lesson, "perf-concepts",
               [(q, c, d, e, h, diff(pos, i))
                for i, (q, c, d, e, h) in enumerate(mc_rows)])
    choice = []
    prod_cmds = [
        "composer install --no-dev --optimize-autoloader",
        "composer install --no-dev --classmap-authoritative",
        "composer install --no-dev -o",
    ]
    contexts = ["a fresh production server", "a CI deploy step", "a Docker image build",
                "a staging mirror of prod", "an autoscaled instance boot",
                "a release pipeline", "a blue-green deployment",
                "a container rebuild", "a production hotfix deploy"]
    for i in range(9):
        correct = prod_cmds[i % 3]
        choice.append((
            f"For {contexts[i]}, which command installs production dependencies with optimised autoloading?",
            correct,
            ["composer update --dev", "composer require --optimize",
             "php -d opcache.enable=0 composer install"],
            "Production installs skip dev packages and optimise the autoloader; update would change versions.",
            "Install, no-dev, optimise.", diff(pos, i)))
    bank.facts(lesson, "perf-choice", choice)
    scenarios = [
        ("Page loads 100 posts, each triggering an author query. Fix?",
         "Eager load authors with JOIN/IN query (2 queries total)",
         ["Increase memory limit", "Cache HTML forever",
          "Remove author names"],
         "Classic N+1; batch related data.",
         "Batch loading.", 2),
        ("Production PHP re-parses files every request. Enable?",
         "OPcache with adequate memory and validate_timestamps tuned for deploys",
         ["display_errors", "allow_url_fopen", "short_open_tag"],
         "OPcache eliminates repeated compilation.",
         "Opcode cache.", 1),
        ("Expensive report computed identically every minute. Strategy?",
         "Cache result (APCu/Redis) with TTL and invalidation on data change",
         ["Recompute per request", "Echo progress", "Add indexes only"],
         "Caching trades freshness for speed with controlled TTL.",
         "Cache with TTL.", 2),
        ("Slow query filtering by email on million-row table. Check?",
         "EXPLAIN plan; add index on email if full scan",
         ["Add OPcache", "Increase page size", "Use fetchAll"],
         "Index avoids scanning all rows.",
         "Index the filter.", 2),
        ("Deploy updated code but old behaviour persists. Cause?",
         "OPcache validate_timestamps=0 or stale cache; reset OPcache/restart FPM on deploy",
         ["Browser only", "Composer lock", "DNS"],
         "Opcode cache must be invalidated on deploy.",
         "Cache invalidation.", 3),
        ("API returns 10k records in one response, slow and heavy. Fix?",
         "Paginate with LIMIT/OFFSET or cursor pagination",
         ["Compress with echo", "Remove JSON encoding",
          "Increase timeout only"],
         "Pagination bounds payload and query cost.",
         "Paginate results.", 2),
        ("Premature micro-optimisation of string quotes while DB dominates. Lesson?",
         "Profile first; optimise measured hotspots (usually I/O and queries)",
         ["Single quotes always matter most", "Rewrite in C",
          "Remove functions"],
         "Amdahl: fix the dominant cost.",
         "Profile first.", 2),
        ("Session data stored in files on multi-server setup causes logouts. Fix?",
         "Centralised session storage (Redis/DB) or sticky sessions",
         ["OPcache sessions", "Longer cookies only", "Echo session id"],
         "Shared state needs shared storage.",
         "Shared sessions.", 3),
        ("Image processing blocks web requests for seconds. Architecture?",
         "Queue background job; return quickly and notify on completion",
         ["Increase max_execution_time and block", "Echo progress dots",
          "Process in browser"],
         "Async jobs keep requests responsive.",
         "Background queue.", 3),
    ]
    bank.scenarios(lesson, "perf-scenarios",
                   [(q, c, d, e, h, diff(pos, i))
                    for i, (q, c, d, e, h, _d) in enumerate(scenarios)])
    truths = [
        ("OPcache caches compiled bytecode, not application data.", True,
         "Opcode cache versus data cache.", "Bytecode only."),
        ("JIT makes database queries faster directly.", False,
         "JIT speeds CPU code, not I/O waits.", "CPU versus I/O."),
        ("Eager loading fixes N+1 query patterns.", True,
         "Batch related records.", "Batch loading."),
        ("--optimize-autoloader generates a classmap for faster lookup.", True,
         "Authoritative classmap option goes further.", "Classmap."),
        ("Caching without invalidation strategy causes stale data bugs.", True,
         "TTL/invalidation design is essential.", "Stale data risk."),
        ("Indexes speed reads but slow writes somewhat.", True,
         "Trade-off of index maintenance.", "Write cost."),
        ("fetchAll is always faster than fetching row by row.", False,
         "Memory pressure can hurt; stream large results.", "Memory trade-off."),
        ("Profiling should precede optimisation.", True,
         "Measure hotspots first.", "Measure first."),
        ("validate_timestamps=0 requires cache reset on deploy.", True,
         "Otherwise old code keeps running.", "Deploy reset."),
    ]
    bank.truths(lesson, "perf-truths",
                [(s, t, e, h, diff(pos, i))
                 for i, (s, t, e, h) in enumerate(truths)])
    bugs = [
        ("foreach ($posts as $post) { $author = queryAuthor($post->author_id); } // 101 queries",
         "Eager load authors in one IN/JOIN query before the loop",
         ["Add index only and keep loop queries", "Cache each author forever",
          "Remove authors"],
         "N+1 query pattern.",
         "Batch related data."),
        ("// Production php.ini: opcache.enable=0",
         "Enable OPcache in production with sufficient memory",
         ["Enable display_errors instead", "Disable JIT only",
          "Increase upload size"],
         "Without OPcache every request recompiles files.",
         "Enable opcode cache."),
        ("composer update --dev run on production server",
         "Use composer install --no-dev --optimize-autoloader from lock file",
         ["Delete lock file", "Require dev tools in prod",
          "Skip autoload generation"],
         "Update changes versions; dev packages bloat prod.",
         "Prod install command."),
        ("$rows = $stmt->fetchAll(); // 2 million rows, OOM",
         "Fetch row-by-row / stream with generator and process incrementally",
         ["Increase memory limit indefinitely", "Echo rows faster",
          "Sort rows"],
         "Materialising huge results exhausts memory.",
         "Stream results."),
        ("// Deployed fix, users still see old behaviour; validate_timestamps=0",
         "Reset OPcache / restart PHP-FPM as part of deployment",
         ["Clear browser caches of users", "Rename files each deploy only",
          "Disable OPcache permanently"],
         "Stale bytecode keeps running.",
         "Invalidate OPcache."),
        ("SELECT * FROM users; // returns all columns/rows for a dropdown of names",
         "Select only needed columns and paginate/limit results",
         ["Add index on *", "Use fetchAll", "Echo query"],
         "Over-fetching wastes DB, network, and memory.",
         "Select narrowly."),
        ("$cache->set('report', $data); // never expires, data changes daily",
         "Set TTL and invalidate on underlying data changes",
         ["Cache forever for speed", "Echo cached data", "Remove cache key"],
         "Stale cache without invalidation.",
         "TTL/invalidation."),
        ("for ($i=0;$i<10000;$i++) { $s .= $i; } // repeated copying concern at huge scale",
         "Collect parts in array and implode once for large builds",
         ["Echo each number into variable", "Use single quotes",
          "Remove loop"],
         "Repeated concatenation copies growing string.",
         "Implode pattern."),
        ("// Optimised quote style everywhere; profiling shows 95% time in DB queries",
         "Focus on queries/indexes/eager loading; micro-optimisations are negligible here",
         ["More quote changes", "Rewrite loops only", "Disable OPcache"],
         "Optimise the measured bottleneck.",
         "Bottleneck first."),
    ]
    for i, (code, correct, distr, expl, hint) in enumerate(bugs):
        bank.bug(lesson, "perf-bugs",
                 "What is the best fix for this code/situation?",
                 f"<?php {code}", correct, distr, expl, hint, diff(pos, i))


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

    if pos == 13:  # L14 secure PDO / backend architecture
        out("input-validation-output", [
            ("An email is validated before it is trusted. What is echoed?",
             "<?php $email = 'mina@example.com';\n"
             "echo filter_var($email, FILTER_VALIDATE_EMAIL) !== false\n"
             "    ? 'valid' : 'invalid';",
             "valid", ["invalid", "mina@example.com", "Error"],
             "filter_var with FILTER_VALIDATE_EMAIL returns the address "
             "when valid and false otherwise; validation precedes use.",
             "Validate, then trust."),
            ("User input is normalised before a lookup. What is echoed?",
             "<?php $name = '  Mina  ';\n"
             "echo strtolower(trim($name));",
             "mina", ["  Mina  ", "MINA", "Mina"],
             "trim removes surrounding whitespace and strtolower folds "
             "case, so lookups match regardless of typing style.",
             "Trim, then fold case."),
            ("A PIN must contain digits only. What is echoed?",
             "<?php $pin = '4820';\n"
             "echo ctype_digit($pin) ? 'digits' : 'mixed';",
             "digits", ["mixed", "4820", "Error"],
             "ctype_digit checks every character is a decimal digit, a "
             "cheap allow-list validation for numeric strings.",
             "Allow-list the character set."),
            ("Byte length and character length differ for accented text. "
             "What is echoed?",
             "<?php $word = 'café';\n"
             "echo strlen($word) . '/' . mb_strlen($word, 'UTF-8');",
             "5/4", ["4/4", "4/5", "5/5"],
             "strlen counts bytes (é is two UTF-8 bytes) while "
             "mb_strlen counts characters, which matters for limits.",
             "Bytes versus characters."),
        ])
        out("session-state-output", [
            ("A login flag is stored in the session. What is echoed?",
             "<?php $_SESSION['user'] = 'Mina';\n"
             "echo isset($_SESSION['user']) ? $_SESSION['user'] "
             ": 'guest';",
             "Mina", ["guest", "user", "Error"],
             "isset guards the read; the stored username is echoed for "
             "the logged-in visitor.",
             "isset before reading session data."),
            ("Logout removes the user from the session. What is echoed?",
             "<?php $_SESSION['user'] = 'Mina';\n"
             "unset($_SESSION['user']);\n"
             "echo $_SESSION['user'] ?? 'guest';",
             "guest", ["Mina", "(empty)", "Error"],
             "unset deletes the key, so the null-coalescing fallback "
             "'guest' is used instead of a notice.",
             "unset plus ?? fallback."),
            ("Cart items accumulate in the session. What is echoed?",
             "<?php $_SESSION['cart'] = ['book'];\n"
             "$_SESSION['cart'][] = 'pen';\n"
             "echo count($_SESSION['cart']);",
             "2", ["1", "3", "book"],
             "Appending with [] grows the session array; count reports "
             "both items.",
             "Session arrays append like normal arrays."),
            ("A flash message is read once and cleared. What is echoed?",
             "<?php $_SESSION['flash'] = 'Saved';\n"
             "$msg = $_SESSION['flash'];\n"
             "unset($_SESSION['flash']);\n"
             "echo $msg . ':' . ($_SESSION['flash'] ?? 'none');",
             "Saved:none", ["Saved:Saved", "none:Saved", "Saved:"],
             "Flash data pattern: copy the message out, delete it, so "
             "it shows exactly once after the redirect.",
             "Read, then clear the flash."),
        ])
        out("token-compare-output", [
            ("A CSRF token is compared in constant time. What is echoed?",
             "<?php $stored = 'a1b2c3';\n"
             "echo hash_equals($stored, 'a1b2c3') ? 'ok' : 'reject';",
             "ok", ["reject", "a1b2c3", "Error"],
             "hash_equals compares without leaking how many leading "
             "characters matched, unlike ==.",
             "hash_equals for secrets."),
            ("A random token is generated for a form. How long is the "
             "hex string echoed?",
             "<?php $token = bin2hex(random_bytes(16));\n"
             "echo strlen($token);",
             "32", ["16", "64", "8"],
             "16 random bytes become 32 hexadecimal characters (two per "
             "byte) — the length is fixed even though the value is not.",
             "Hex doubles the byte count."),
            ("A digest length is checked before storage. What is echoed?",
             "<?php echo strlen(hash('sha256', 'secret'));",
             "64", ["32", "256", "16"],
             "SHA-256 produces 256 bits, rendered as 64 hex characters "
             "regardless of input length.",
             "256 bits = 64 hex chars."),
            ("A tampered token fails the comparison. What is echoed?",
             "<?php echo hash_equals('expected-token', 'attacker-token')\n"
             "    ? 'ok' : 'reject';",
             "reject", ["ok", "expected-token", "Error"],
             "Mismatched tokens are rejected; the state-changing "
             "request must not proceed.",
             "Mismatch means reject."),
        ])
        bug("fix-security-bugs2", [
            ("The uploaded file's type is trusted from the request. Best "
             "fix?",
             "<?php // $_FILES['doc']['type'] comes from the client\n"
             "if ($_FILES['doc']['type'] === 'application/pdf') {\n"
             "    move_uploaded_file($_FILES['doc']['tmp_name'],\n"
             "        'uploads/' . $_FILES['doc']['name']);\n}",
             "Verify the real MIME type server-side (finfo), whitelist "
             "extensions and store under a random generated name",
             ["Trust the extension in the file name instead",
              "Rename the upload folder to something obscure",
              "Check the file size only"],
             "Client-supplied type and name are attacker-controlled; "
             "server-side MIME checks plus random names prevent web-shell "
             "uploads.",
             "Never trust client file metadata."),
            ("Any website can call this credentialed API. What is wrong?",
             "<?php header('Access-Control-Allow-Origin: *');\n"
             "header('Access-Control-Allow-Credentials: true');",
             "Wildcard origin with credentials is unsafe (and rejected "
             "by browsers); echo back an allow-listed origin instead",
             ["Nothing; CORS headers are cosmetic",
              "Add more wildcard headers",
              "Remove the credentials header and keep * for private data"],
             "Credentialed CORS must name specific trusted origins, or "
             "any site could read authenticated responses.",
             "Allow-list origins for credentials."),
            ("Login attempts are unlimited. The missing defence is…",
             "<?php if (password_verify($pw, $user['hash'])) {\n"
             "    login($user);\n} // no attempt tracking at all",
             "Rate-limit / lock out after repeated failures (plus "
             "logging), so online guessing is throttled",
             ["Longer session cookies",
              "Hashing the password twice",
              "Hiding the login URL"],
             "Strong hashing slows offline attacks; throttling is what "
             "stops online credential guessing.",
             "Throttle repeated failures."),
            ("Secrets live in the repository. Best fix?",
             "<?php // config.php committed to git\n"
             "$dbPass = 'correct-horse-battery';\n"
             "$apiKey = 'sk-live-123456';",
             "Move secrets to environment variables / a secrets manager "
             "and rotate the leaked ones",
             ["Rename the variables so they look innocent",
              "Base64-encode the secrets in the file",
              "Make the repository private and forget it"],
             "Committed secrets must be treated as compromised: rotate "
             "them and inject new ones at deploy time.",
             "Env vars, and rotate leaks."),
        ])
        mc("security-choices2", [
            ("State-changing forms need CSRF protection. The standard "
             "approach is…",
             "A per-session random token in a hidden field, verified "
             "with hash_equals on submit",
             ["Checking the Referer header only",
              "Using GET for all actions",
              "Hiding the form URL"],
             "An unpredictable token the attacker cannot read proves "
             "the request came from your own form.",
             "Unpredictable token per session."),
            ("The database account used by the web app should have…",
             "Least privilege: only the tables and operations the app "
             "needs, no DROP/GRANT",
             ["Root access for convenience",
              "Access to every database on the server",
              "No password on localhost"],
             "Least privilege limits the blast radius if the app is "
             "compromised.",
             "Least privilege for the app user."),
            ("Session cookies for a logged-in area should be set with…",
             "HttpOnly, Secure and SameSite attributes",
             ["No attributes so JavaScript can read them",
              "A ten-year expiry",
              "The password stored inside for convenience"],
             "HttpOnly blocks script access, Secure requires HTTPS and "
             "SameSite blunts CSRF.",
             "HttpOnly + Secure + SameSite."),
            ("After login succeeds, the session handling should…",
             "Regenerate the session ID to prevent session fixation",
             ["Keep the pre-login ID forever",
              "Email the session ID to the user",
              "Store the password in the session"],
             "A fresh ID after privilege change stops an attacker "
             "fixating a known ID before login.",
             "New ID after login."),
        ])
        tf("security-truths2", [
            ("htmlspecialchars on output also prevents SQL injection.",
             False,
             "Escaping is context-specific: HTML escaping for pages, "
             "prepared statements for SQL.",
             "Different contexts, different defences."),
            ("An HttpOnly cookie cannot be read by JavaScript via "
             "document.cookie.", True,
             "HttpOnly hides the cookie from scripts, limiting XSS "
             "session theft.",
             "HttpOnly hides from scripts."),
            ("password_verify compares hashes in a timing-safe way.",
             True,
             "It is designed for password verification, unlike a plain "
             "== comparison.",
             "Built for safe comparison."),
            ("Putting the session ID in the URL is as safe as a cookie.",
             False,
             "URLs leak via logs, history and Referer headers; cookies "
             "with proper flags are the safe carrier.",
             "URLs leak; use cookies."),
        ])
    elif pos == 14:  # L15 PHPUnit testing
        out("assertion-logic-output", [
            ("A strict assertion compares int with string. What is "
             "echoed?",
             "<?php $actual = '5';\n"
             "echo (5 === $actual) ? 'pass' : 'fail'; "
             "// assertSame(5, $actual)",
             "fail", ["pass", "5", "Error"],
             "assertSame uses ===, so int 5 and string '5' differ; the "
             "type bug is caught.",
             "Same means same type too."),
            ("A loose assertion compares int with string. What is echoed?",
             "<?php $actual = '5';\n"
             "echo (5 == $actual) ? 'pass' : 'fail'; "
             "// assertEquals(5, $actual)",
             "pass", ["fail", "5", "Error"],
             "assertEquals uses loose comparison, so '5' equals 5; use "
             "it only when type truly does not matter.",
             "Equals is loose."),
            ("A collection size is asserted. What is echoed?",
             "<?php $items = ['a', 'b', 'c'];\n"
             "echo count($items) === 3 ? 'pass' : 'fail'; "
             "// assertCount(3, $items)",
             "pass", ["fail", "3", "Error"],
             "assertCount checks countable size directly, clearer than "
             "asserting count() equality by hand.",
             "assertCount for sizes."),
            ("A substring assertion checks an error message. What is "
             "echoed?",
             "<?php $msg = 'User not found';\n"
             "echo str_contains($msg, 'not found') ? 'pass' : 'fail';",
             "pass", ["fail", "not found", "Error"],
             "assertStringContainsString (modelled by str_contains) "
             "verifies the key phrase without brittle full-string "
             "matching.",
             "Contains, not exact match."),
        ])
        out("data-provider-output", [
            ("A provider feeds rows into one test; passes are counted. "
             "What is echoed?",
             "<?php $rows = [[2, 3, 5], [4, 4, 9], [1, 1, 2]];\n"
             "$pass = 0;\n"
             "foreach ($rows as [$a, $b, $want]) {\n"
             "    if ($a + $b === $want) { $pass++; }\n}\n"
             "echo $pass;",
             "2", ["1", "3", "0"],
             "Each dataset runs the test separately: 2+3 and 1+1 pass, "
             "4+4=8 fails against 9.",
             "One run per dataset."),
            ("Named datasets make failures readable. What is echoed?",
             "<?php $cases = ['empty' => '', 'space' => ' '];\n"
             "echo implode(',', array_keys($cases));",
             "empty,space", ["empty", "space,empty", "2"],
             "String keys name each dataset, so PHPUnit reports "
             "'empty' instead of an anonymous index.",
             "Name your datasets."),
            ("A provider is a generator yielding rows lazily. What is "
             "echoed?",
             "<?php function rows() { yield 1; yield 2; yield 3; }\n"
             "$sum = 0;\nforeach (rows() as $n) { $sum += $n; }\n"
             "echo $sum;",
             "6", ["3", "123", "Error"],
             "Generators can back data providers, yielding datasets "
             "one at a time without building a big array.",
             "Yield datasets lazily."),
            ("The provider size decides how many test runs happen. What "
             "is echoed?",
             "<?php $provider = [[1], [2], [3], [4]];\n"
             "echo count($provider) . ' runs';",
             "4 runs", ["1 runs", "4", "Error"],
             "PHPUnit invokes the test method once per dataset, so "
             "four rows mean four runs.",
             "Rows equal runs."),
        ])
        out("test-double-output", [
            ("A fake mailer records messages instead of sending. What "
             "is echoed?",
             "<?php class FakeMailer {\n"
             "    public array $sent = [];\n"
             "    public function send(string $to): void {\n"
             "        $this->sent[] = $to;\n    }\n}\n"
             "$m = new FakeMailer();\n$m->send('a@x.io');\n"
             "$m->send('b@x.io');\necho count($m->sent);",
             "2", ["0", "1", "Error"],
             "The fake captures interactions so the test asserts two "
             "messages without touching a mail server.",
             "Fakes record, never send."),
            ("A stub gateway returns a canned failure. What is echoed?",
             "<?php class StubGateway {\n"
             "    public function charge(): string {\n"
             "        return 'declined';\n    }\n}\n"
             "echo (new StubGateway())->charge();",
             "declined", ["approved", "(empty)", "Error"],
             "Stubs return preset answers to drive the code down the "
             "failure path deterministically.",
             "Stubs preset the answer."),
            ("A spy remembers the last argument. What is echoed?",
             "<?php class Spy {\n"
             "    public string $last = '';\n"
             "    public function notify(string $m): void {\n"
             "        $this->last = $m;\n    }\n}\n"
             "$spy = new Spy();\n$spy->notify('hi');\n"
             "$spy->notify('bye');\necho $spy->last;",
             "bye", ["hi", "hibye", "Error"],
             "Each call overwrites the recorded argument, so the spy "
             "reports the most recent notification.",
             "Spy keeps the latest call."),
            ("An in-memory repository stands in for the database. What "
             "is echoed?",
             "<?php class InMemoryRepo {\n"
             "    private array $data = [];\n"
             "    public function save(int $id, string $n): void {\n"
             "        $this->data[$id] = $n;\n    }\n"
             "    public function find(int $id): ?string {\n"
             "        return $this->data[$id] ?? null;\n    }\n}\n"
             "$repo = new InMemoryRepo();\n$repo->save(7, 'Mina');\n"
             "echo $repo->find(7);",
             "Mina", ["7", "(empty)", "Error"],
             "A working in-memory fake exercises save/find logic "
             "without database setup or cleanup.",
             "In-memory fake, real behaviour."),
        ])
        bug("fix-phpunit-bugs2", [
            ("The expected/actual order is swapped, garbling failure "
             "messages. Fix?",
             "<?php $this->assertSame($result, 42); "
             "// failure reads 'expected result...'",
             "Put expected first: assertSame(42, $result)",
             ["Use assertTrue($result === 42) and lose the diff",
              "Swap the variable name instead",
              "Order never matters in assertions"],
             "PHPUnit assertions take expected first; correct order "
             "makes failure diffs read sensibly.",
             "Expected first, actual second."),
            ("This data provider breaks on modern PHPUnit. Why?",
             "<?php #[DataProvider('cases')]\n"
             "public function testAdd(int $a, int $b): void { /*...*/ }\n"
             "public function cases(): array { return [[1, 2]]; }",
             "Providers must be public static in PHPUnit 10+: "
             "public static function cases(): array",
             ["Providers must return void",
              "The attribute needs the class name too",
              "Datasets must be objects"],
             "Static providers let PHPUnit enumerate datasets without "
             "instantiating the test class first.",
             "Providers are static now."),
            ("The test mocks the very class it should verify. Problem?",
             "<?php $calc = $this->createMock(Calculator::class);\n"
             "$calc->method('add')->willReturn(5);\n"
             "$this->assertSame(5, $calc->add(2, 3));",
             "It only tests the mock; instantiate the real Calculator "
             "and mock its dependencies instead",
             ["Nothing; mocks verify themselves",
              "Add more willReturn calls",
              "Make Calculator final"],
             "Mocking the subject under test proves nothing about the "
             "real implementation.",
             "Never mock the subject."),
            ("A test depends on another test having run first. Best "
             "fix?",
             "<?php public function testCreate(): void {\n"
             "    self::$id = $this->repo->create();\n}\n"
             "public function testFetch(): void {\n"
             "    // fails unless testCreate ran before\n}",
             "Make each test arrange its own fixture in setUp so it "
             "passes alone and in any order",
             ["Rename tests so alphabetical order saves you",
              "Merge everything into one giant test",
              "Disable random order forever"],
             "Independent tests can run filtered, shuffled or in "
             "parallel; hidden coupling makes suites brittle.",
             "Each test stands alone."),
        ])
        mc("phpunit-toolbox-choices", [
            ("Running only the tests whose name matches 'Invoice' is "
             "done with…",
             "vendor/bin/phpunit --filter Invoice",
             ["vendor/bin/phpunit --only Invoice",
              "Deleting the other test files",
              "phpunit --grep Invoice"],
             "--filter matches test names, handy while iterating on one "
             "feature.",
             "--filter selects by name."),
            ("Code coverage reports need a driver such as…",
             "Xdebug or PCOV enabled for the test run",
             ["OPcache alone",
              "The built-in web server",
              "Composer's autoloader"],
             "Coverage instrumentation comes from Xdebug/PCOV; without "
             "one PHPUnit cannot measure lines hit.",
             "Xdebug/PCOV for coverage."),
            ("A test double that only returns canned values, with no "
             "expectations, is best created as…",
             "A stub (createStub), reserving mocks for verified "
             "interactions",
             ["A mock with expects($this->any()) everywhere",
              "A real production service",
              "A subclass overriding everything"],
             "Stubs express 'given this answer'; mocks additionally "
             "verify calls, which not every test needs.",
             "Stub for answers, mock for verification."),
            ("Slow integration tests should be separable from unit "
             "tests by…",
             "Grouping them (#[Group('integration')]) and excluding "
             "the group in quick runs",
             ["Naming files with a z prefix",
              "Commenting them out locally",
              "Running the suite twice"],
             "Groups let CI run everything while developers run the "
             "fast subset by default.",
             "Group the slow tests."),
        ])
        tf("phpunit-truths2", [
            ("setUpBeforeClass runs once per test class and must be "
             "static.", True,
             "Class-level fixtures are shared setup; per-test state "
             "belongs in setUp.",
             "Once per class, static."),
            ("Unit tests should call the real payment API to be "
             "realistic.", False,
             "Real external calls make tests slow, flaky and costly; "
             "doubles stand in at the boundary.",
             "Fake the boundary."),
            ("assertSame checks both value and type.", True,
             "It uses === identity, catching int/string mix-ups that "
             "assertEquals misses.",
             "Same value, same type."),
            ("A data provider with five datasets runs the test method "
             "five times.", True,
             "Each dataset is an independent invocation with its own "
             "pass/fail.",
             "One run per dataset."),
        ])
    else:  # L16 OPcache & performance
        out("cache-behaviour-output", [
            ("A memoised function computes each input once. What is "
             "echoed?",
             "<?php $cache = [];\n$calls = 0;\n"
             "$square = function (int $n) use (&$cache, &$calls): int {\n"
             "    if (!isset($cache[$n])) {\n"
             "        $calls++;\n        $cache[$n] = $n * $n;\n    }\n"
             "    return $cache[$n];\n};\n"
             "$square(4); $square(4); $square(5);\necho $calls;",
             "2", ["3", "1", "41"],
             "The second square(4) hits the cache, so only two real "
             "computations happen.",
             "Cache hits skip recomputation."),
            ("A cache entry expires after its TTL. What is echoed?",
             "<?php $storedAt = 1000; $ttl = 60; $now = 1075;\n"
             "echo ($now - $storedAt > $ttl) ? 'expired' : 'fresh';",
             "expired", ["fresh", "75", "Error"],
             "75 seconds elapsed exceeds the 60-second TTL, so the "
             "entry must be recomputed.",
             "Age versus TTL."),
            ("A cache key is built from request parts. What is echoed?",
             "<?php $key = implode(':', ['user', 42, 'profile']);\n"
             "echo $key;",
             "user:42:profile", ["user42profile", "profile:42:user",
              "Error"],
             "Namespaced keys like user:42:profile avoid collisions "
             "between different cached things.",
             "Namespace your cache keys."),
            ("A falsy cached value must still count as a hit. What is "
             "echoed?",
             "<?php $cache = ['flag' => false];\n"
             "echo array_key_exists('flag', $cache) ? 'hit' : 'miss';",
             "hit", ["miss", "false", "Error"],
             "isset returns false for stored false/null, so "
             "array_key_exists is the correct hit test.",
             "array_key_exists sees falsy values."),
        ])
        out("query-math-output", [
            ("Fifty posts each lazy-load their author. How many queries "
             "run in total?",
             "<?php $queries = 1; // fetch posts\n"
             "for ($i = 0; $i < 50; $i++) { $queries++; } // authors\n"
             "echo $queries;",
             "51", ["50", "2", "1"],
             "The N+1 pattern: one query for the list plus one per "
             "row — eager loading collapses it to two.",
             "One plus N."),
            ("Page three of twenty-per-page starts at which offset?",
             "<?php $page = 3; $perPage = 20;\n"
             "echo ($page - 1) * $perPage;",
             "40", ["60", "20", "3"],
             "Offset = (page - 1) * perPage skips the first two full "
             "pages: 40 rows.",
             "Skip full pages first."),
            ("Ninety-five items at twenty per page need how many pages?",
             "<?php echo (int) ceil(95 / 20);",
             "5", ["4", "95", "20"],
             "ceil rounds the partial last page up: 4.75 becomes 5 "
             "pages.",
             "Ceil for page counts."),
            ("Only the current page slice is rendered. What is echoed?",
             "<?php $items = range(1, 100);\n"
             "$page = array_slice($items, 40, 3);\n"
             "echo implode(',', $page);",
             "41,42,43", ["40,41,42", "1,2,3", "98,99,100"],
             "array_slice with offset 40 starts at the 41st element; "
             "in SQL, LIMIT/OFFSET does this in the database instead.",
             "Offset is zero-based."),
        ])
        out("string-array-perf-output", [
            ("Parts are joined in one pass instead of concatenated. "
             "What is echoed?",
             "<?php $parts = ['a', 'b', 'c'];\n"
             "echo implode('-', $parts);",
             "a-b-c", ["abc", "c-b-a", "a-b-c-"],
             "implode builds the string once; repeated concatenation "
             "in a loop copies the prefix each time.",
             "implode joins in one pass."),
            ("A transformation maps over a list. What is echoed?",
             "<?php $nums = [1, 2, 3];\n"
             "$doubled = array_map(fn($n) => $n * 2, $nums);\n"
             "echo array_sum($doubled);",
             "12", ["6", "2,4,6", "Error"],
             "array_map doubles each element (2+4+6) and array_sum "
             "totals 12 without manual loop bookkeeping.",
             "Map, then sum."),
            ("A repeated separator is built efficiently. How long is "
             "it?",
             "<?php echo strlen(str_repeat('-', 40));",
             "40", ["1", "80", "Error"],
             "str_repeat allocates the final string directly instead "
             "of forty concatenations.",
             "Repeat beats loop-concat."),
            ("A small payload is JSON-encoded for an API. What is "
             "echoed?",
             "<?php echo json_encode(['a' => 1]);",
             '{"a":1}', ["{'a':1}", "a=1", "Error"],
             "json_encode produces compact JSON with double quotes; "
             "encoding once and caching beats re-encoding per request.",
             "Compact JSON, double quotes."),
        ])
        bug("fix-perf-bugs2", [
            ("Counting rows loads every record into memory. Best fix?",
             "<?php $rows = $pdo->query('SELECT * FROM orders')\n"
             "    ->fetchAll();\n$count = count($rows);",
             "Ask the database: SELECT COUNT(*) FROM orders",
             ["Fetch with FETCH_OBJ instead",
              "Increase memory_limit and keep counting in PHP",
              "Cache the full table in a session"],
             "Aggregates belong in SQL; transferring a table just to "
             "count it wastes memory and bandwidth.",
             "COUNT in SQL, not in PHP."),
            ("A hot cache key expires and hundreds of requests "
             "recompute at once. This is…",
             "<?php // popular key expires; every request misses\n"
             "$data = $cache->get('homepage');\n"
             "if ($data === null) { $data = expensiveQuery(); }",
             "A cache stampede; mitigate with a lock, early refresh or "
             "stale-while-revalidate",
             ["A memory leak",
              "OPcache warming up",
              "Normal behaviour needing no fix"],
             "Simultaneous misses hammer the backend; one worker "
             "should recompute while others serve stale data.",
             "Stampede: lock or serve stale."),
            ("The autoloader rescans the filesystem in production. Fix?",
             "<?php // composer.json autoload uses classmap scanning\n"
             "// every request stats many files",
             "Deploy with composer dump-autoload --classmap-authoritative "
             "so lookups use the generated map only",
             ["Disable the autoloader",
              "Move all classes into one file",
              "Enable display_errors to see the scans"],
             "An authoritative classmap removes filesystem checks from "
             "the request path.",
             "Authoritative classmap in prod."),
            ("A report query filters on an unindexed column over "
             "millions of rows. First fix?",
             "<?php // SELECT * FROM events WHERE user_id = ?\n"
             "// full table scan every dashboard load",
             "Add an index on user_id (verified with EXPLAIN), then "
             "re-measure",
             ["Cache the whole table in APCu",
              "Rewrite the query in a loop",
              "Raise max_execution_time"],
             "An index turns the scan into a lookup; EXPLAIN confirms "
             "the plan actually uses it.",
             "Index the filter column."),
        ])
        mc("perf-choices2", [
            ("OPcache is enabled but hit rate is low because…",
             "opcache.memory_consumption is too small, evicting scripts",
             ["PHP files are too well formatted",
              "The database is slow",
              "Sessions are stored in files"],
             "Undersized OPcache memory thrashes; sizing it to the "
             "codebase restores near-100% hits.",
             "Size OPcache to the codebase."),
            ("APCu is the right tool for…",
             "Caching shared data in memory on a single server",
             ["Caching across a fleet of servers",
              "Storing user passwords",
              "Replacing the database"],
             "APCu is per-machine shared memory; multi-server caches "
             "need Redis/Memcached.",
             "APCu is single-server."),
            ("Preloading (opcache.preload) helps by…",
             "Loading framework classes into shared memory at startup",
             ["Compiling SQL queries ahead of time",
              "Warming the browser cache",
              "Pre-rendering every page"],
             "Preloaded classes skip per-request loading entirely, "
             "cutting startup cost per request.",
             "Preload at FPM start."),
            ("Before optimising a slow endpoint, the professional "
             "first step is…",
             "Profile it (e.g. Xdebug/Blackfire/SPX) to find the real "
             "hotspot",
             ["Rewrite it in a faster language",
              "Add caching at every layer blindly",
              "Increase server RAM and hope"],
             "Profiling targets effort where time actually goes "
             "instead of guessing.",
             "Measure before optimising."),
        ])
        tf("perf-truths2", [
            ("OPcache caches compiled bytecode, not query results.",
             True,
             "It removes parsing/compilation per request; data caching "
             "is APCu/Redis territory.",
             "Bytecode, not data."),
            ("Adding an index speeds up writes as much as reads.",
             False,
             "Indexes accelerate lookups but add maintenance cost to "
             "inserts and updates.",
             "Indexes tax writes."),
            ("fetchAll on a huge result set can exhaust memory.", True,
             "It materialises every row at once; iterating row by row "
             "streams instead.",
             "Stream big results."),
            ("The JIT makes database queries themselves faster.", False,
             "JIT speeds CPU-bound PHP code; query time is spent in "
             "the database and network.",
             "JIT helps CPU, not I/O."),
        ])
