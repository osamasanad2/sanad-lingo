#!/usr/bin/env python3
"""C# mastery bank. Output snippets are statement blocks (top-level style,
System and common namespaces assumed). No dotnet runtime is available, so
answers are computed by simulating well-established C# semantics in Python
(integer truncation, interpolation, LINQ, nullable operators, records)."""

COURSE_ID = "csharp"
PREFIX = "cs"

_PAT = [[1, 2, 1, 2, 1, 2, 2, 2], [1, 2, 3, 2, 1, 3, 2, 3],
        [2, 3, 2, 3, 3, 2, 3, 3], [3, 2, 3, 3, 3, 2, 3, 3]]


def _tier(i):
    return 0 if i < 3 else 1 if i < 7 else 2 if i < 10 else 3


def nd(v, *alts):
    """Three numeric distractors, preferring the supplied misconceptions."""
    out = []
    for a in list(alts) + [v + 1, v - 1, v * 2, v + 10, 0, -v]:
        if a != v and a not in out:
            out.append(a)
    return out[:3]


def sd(correct, *alts):
    out = []
    for a in alts:
        a = str(a) or "Nothing is printed"
        if a != str(correct) and a not in out:
            out.append(a)
    return out[:3]


class Les:
    """Buffers one lesson's questions by family, then flushes in an
    interleaved order so round-robin selection keeps the type mix."""

    def __init__(s, bank, lid, idx, hints):
        s.bank, s.lid, s.idx, s.hints = bank, lid, idx, hints
        s.fams, s.order = {}, []

    def _add(s, fam, kind, args):
        if fam not in s.fams:
            s.fams[fam] = []
            s.order.append(fam)
        s.fams[fam].append((kind, args))

    def out(s, fam, code, correct, distr, expl, hint=None):
        s._add(fam, "out", (code, str(correct), [str(d) for d in distr],
                            expl, hint))

    def mc(s, fam, text, correct, distr, expl, hint=None):
        s._add(fam, "mc", (text, str(correct), [str(d) for d in distr],
                           expl, hint))

    def bug(s, fam, text, code, correct, distr, expl, hint=None):
        s._add(fam, "bug", (text, code, str(correct),
                            [str(d) for d in distr], expl, hint))

    def tf(s, fam, stmt, is_true, expl, hint=None):
        s._add(fam, "tf", (stmt, is_true, expl, hint))

    def facts(s, fam, rows):
        for r in rows:
            s.mc(fam, *r)

    scenarios = facts

    def truths(s, rows):
        for r in rows:
            s.tf("truths", *r)

    def bugs(s, rows):
        for r in rows:
            s.bug("bugs", *r)

    def flush(s):
        outs = [f for f in s.order if f.startswith("out-")]
        mcs = [f for f in s.order if f.startswith("mc-")]
        facts = [f for f in s.order if f.startswith("facts-")]

        def take(lst, i):
            return lst[i] if i < len(lst) else None

        plan = [take(outs, 0), take(mcs, 0), take(outs, 1), take(facts, 0),
                take(outs, 2), "truths" if "truths" in s.fams else None,
                take(outs, 3), "bugs" if "bugs" in s.fams else None,
                take(outs, 4),
                "scenarios" if "scenarios" in s.fams else None,
                take(outs, 5), take(facts, 1)]
        seq = [x for x in plan if x]
        seq += [f for f in s.order if f not in seq]
        for fam in seq:
            for v, (kind, args) in enumerate(s.fams[fam]):
                d = _PAT[_tier(s.idx)][v % 8]
                hint = args[-1] or s.hints[v % len(s.hints)]
                if kind == "out":
                    s.bank.output(s.lid, fam, args[0], args[1], args[2],
                                  args[3], hint, d)
                elif kind == "mc":
                    s.bank.mc(s.lid, fam, args[0], args[1], args[2],
                              args[3], hint, d)
                elif kind == "bug":
                    s.bank.bug(s.lid, fam, args[0], args[1], args[2],
                               args[3], args[4], hint, d)
                else:
                    s.bank.tf(s.lid, fam, args[0], args[1], args[2], hint, d)


# ---------------------------------------------------------------- L1 output
def l1(bank, lid, idx):
    s = Les(bank, lid, idx, ["WriteLine adds a newline; Write does not.",
                             "Trace arguments left to right.",
                             "Booleans print as True/False in C#."])
    for a, b in [("Build", "Apps"), ("Code", "Daily"), ("Ship", "It"),
                 ("Learn", "C#"), ("Stay", "Curious"), ("Write", "Tests"),
                 ("Read", "Docs"), ("Fix", "Bugs")]:
        s.out("out-writeline", f'Console.WriteLine("{a} {b}");', f"{a} {b}",
              sd(f"{a} {b}", f"{a}{b}", f'"{a} {b}"', f"{a}\n{b}"),
              "WriteLine prints the string exactly, then a newline (not shown in the answer).")
    for a, b in [("Ready", "Set"), ("One", "Two"), ("Start", "Stop"),
                 ("Open", "Close"), ("Push", "Pull"), ("Save", "Load"),
                 ("Build", "Run"), ("Test", "Ship")]:
        s.out("out-write-chain", f'Console.Write("{a}");\nConsole.Write("{b}");',
              f"{a}{b}", sd(f"{a}{b}", f"{a} {b}", f"{a}\n{b}", f"{b}{a}"),
              "Write adds no newline or space, so the two fragments run together.")
    for a, b, op in [(6, 7, "*"), (15, 4, "+"), (20, 6, "-"), (9, 3, "*"),
                     (100, 58, "-"), (12, 5, "+"), (8, 8, "*"), (45, 9, "-")]:
        v = eval(f"{a}{op}{b}")
        s.out("out-expr", f"Console.WriteLine({a} {op} {b});", v, nd(v, a, b),
              f"The expression {a} {op} {b} evaluates to {v} before printing.")
    for expr, v in [("true", "True"), ("false", "False"), ("3 > 2", "True"),
                    ("2 > 3", "False"), ("5 == 5", "True"), ("5 != 5", "False"),
                    ("!false", "True"), ("!true", "False")]:
        s.out("out-bool", f"Console.WriteLine({expr});", v,
              sd(v, v.lower(), "1" if v == "True" else "0", "bool"),
              "C# prints bool values capitalized: True or False.")
    for w, prec in [(2.5, 2), (3.14159, 2), (1.5, 3), (9.876, 1),
                    (0.125, 2), (7.0, 2), (12.345, 2), (4.5678, 3)]:
        txt = f"{w:.{prec}f}"
        s.out("out-format",
              f'Console.WriteLine(string.Format("{{0:F{prec}}}", {w}));',
              txt, sd(txt, str(w), f"{w:.{prec + 1}f}", f"{w:.0f}"),
              f"The F{prec} format specifier prints {prec} digits after the decimal point.")
    for a, b in [("Score", 95), ("Level", 3), ("Coins", 120), ("Lives", 2),
                 ("Stars", 5), ("Gems", 40), ("Keys", 1), ("Tokens", 77)]:
        s.out("out-concat", f'Console.WriteLine("{a}: " + {b});', f"{a}: {b}",
              sd(f"{a}: {b}", f"{a}:{b}", f"{a}: {b + 1}", str(b)),
              "String + int converts the int to text and concatenates.")
    for a, b, c in [(2, 3, 4), (5, 5, 5), (10, 1, 2), (7, 8, 9),
                    (3, 3, 3), (6, 2, 1), (4, 9, 2), (8, 1, 6)]:
        s.mc("mc-expr", f"What value does the expression {a} + {b} * {c} have in C#?",
             a + b * c, nd(a + b * c, (a + b) * c, a * b + c),
             f"Multiplication binds tighter than addition: {b} * {c} first, then add {a}.")
    s.facts("facts-a", [
        ("Which method prints text followed by a newline?", "Console.WriteLine",
         ["Console.Write", "Console.PrintLine", "System.out.println"],
         "WriteLine appends the line terminator; Write does not."),
        ("What namespace contains Console?", "System",
         ["System.IO only", "Microsoft", "Console is a keyword"],
         "Console lives in the System namespace."),
        ("What does Console.ReadLine return?", "The line typed, as a string (or null at end of input)",
         ["An int", "A char", "Nothing"],
         "ReadLine returns string?; parse it for numbers."),
        ("How do you print an empty line?", "Console.WriteLine();",
         ["Console.WriteLine(\"\"); is the only way", "Console.NewLine();", "Console.WriteLine(null, null);"],
         "The parameterless overload prints just the newline."),
        ("What does the escape sequence \\n mean in a string?", "A newline character",
         ["The letter n", "A tab", "End of string"],
         "\\n is newline, \\t is tab, \\\\ is a backslash."),
    ])
    s.facts("facts-b", [
        ("Which format item prints the first argument with 2 decimals?",
         "{0:F2}", ["{F2}", "%0.2f", "{0.2f}"],
         "Composite formatting uses {index:format}."),
        ("What does Console.WriteLine(42) print?", "42",
         ["\"42\" with quotes", "System.Int32", "Nothing without a string"],
         "Overloads accept numbers and convert them to text."),
        ("What is the difference between Write and WriteLine?",
         "WriteLine appends a newline after the value",
         ["Write is faster always", "WriteLine only prints strings", "Write adds spaces"],
         "That newline is the only difference."),
        ("Which statement reads a single key press?", "Console.ReadKey()",
         ["Console.ReadLine()", "Console.Key()", "Console.Press()"],
         "ReadKey waits for one key and returns ConsoleKeyInfo."),
        ("What does string.Format(\"{0} + {1}\", 2, 3) return?", "\"2 + 3\"",
         ["\"5\"", "\"{0} + {1}\"", "\"2+3\""],
         "Placeholders are replaced by the arguments in order."),
    ])
    s.scenarios("scenarios", [
        ("A prompt should stay on the same line as the user's typing. Use?",
         "Console.Write(\"Name: \") before ReadLine",
         ["WriteLine for the prompt", "ReadKey for the prompt", "Clear the console"],
         "Write leaves the cursor after the prompt."),
        ("Printing a table where columns must align. Best tool?",
         "Format specifiers with alignment, e.g. {0,-10} {1,6:F2}",
         ["Manual spaces per row", "Tabs everywhere", "WriteLine per cell"],
         "Alignment components pad values to fixed widths."),
        ("A long-running tool reports progress on one line. Approach?",
         "Console.Write with \\r to return to line start, or update in place",
         ["WriteLine thousands of lines", "Restart the console", "Use ReadKey"],
         "Carriage return rewrites the current line."),
        ("User input must become an int without crashing on bad text. Use?",
         "int.TryParse(input, out var n) and check the bool",
         ["int.Parse and hope", "Convert.ToInt32 on any text", "Cast the string"],
         "TryParse reports failure instead of throwing."),
        ("Debug output should not mix with program output in a pipeline. Write it to…",
         "Console.Error", ["Console.Out with a prefix", "A comment", "The window title"],
         "stderr is separate from stdout for redirection."),
    ])
    s.truths([
        ("Console.WriteLine adds a newline after its argument.", True,
         "That is its defining difference from Write."),
        ("C# prints true/false in lowercase.", False,
         "bool.ToString gives True/False capitalized."),
        ("Console.WriteLine can print an int directly.", True,
         "Overloads accept many types."),
        ("\"A\" + 1 + 2 prints A3.", False,
         "Left-to-right concatenation gives A12."),
        ("ReadLine returns an int when the user types digits.", False,
         "It always returns a string; parse it yourself."),
        ("Composite format indexes start at 0.", True,
         "{0} is the first argument."),
    ])
    s.bugs([
        ("Why does this not compile?", 'Console.Writeline("Hi");',
         "C# is case-sensitive; the method is WriteLine with a capital L",
         ["Hi needs single quotes", "Console needs a using for methods", "Semicolon is wrong"],
         "Method names must match exactly, including capitalization."),
        ("What is wrong here?", "Console.WriteLine('Hello');",
         "Single quotes denote a char literal; text needs double quotes",
         ["Hello is reserved", "WriteLine cannot print text", "A semicolon is missing"],
         "'H' is a char; \"Hello\" is a string."),
        ("Why does everything print on one line?",
         'Console.Write("Ready");\nConsole.Write("Set");',
         "Write adds no newline; use WriteLine or add \\n",
         ["The strings need spaces added by Write", "Console buffers merge lines", "Write is deprecated"],
         "Choose WriteLine when each item needs its own line."),
        ("Why does this throw at runtime?",
         'int n = int.Parse(Console.ReadLine());\n// user types: abc',
         "int.Parse throws FormatException on non-numeric input",
         ["ReadLine returns int", "Parse needs a culture argument always", "n must be var"],
         "Use int.TryParse for untrusted input."),
        ("What is the bug?", 'Console.WriteLine("{1}", "only");',
         "Format index 1 has no matching argument; indexes start at 0",
         ["Braces need escaping always", "\"only\" is too short", "WriteLine cannot format"],
         "This throws FormatException at runtime."),
        ("Why does the sum print as text glued together?",
         'Console.WriteLine("Total: " + 2 + 3);',
         "String concatenation happens left to right: \"Total: 2\" + 3",
         ["+ cannot add ints after strings", "2 + 3 needs a cast", "WriteLine prints arguments separately"],
         "Parenthesize: \"Total: \" + (2 + 3)."),
    ])
    s.flush()


# ---------------------------------------------------------------- L2 ints
def l2(bank, lid, idx):
    s = Les(bank, lid, idx, ["Track the variable after each statement.",
                             "Integer division truncates toward zero.",
                             "Watch pre- vs post-increment."])
    for name, a, b in [("score", 8, 5), ("coins", 20, 7), ("lives", 3, 2),
                       ("points", 45, 15), ("gems", 12, 9), ("stars", 6, 6),
                       ("keys", 9, 4), ("tokens", 30, 12)]:
        s.out("out-arith", f"int {name} = {a};\nConsole.WriteLine({name} + {b});",
              a + b, nd(a + b, a, b, a - b),
              f"{name} holds {a}; the printed sum is {a + b} and {name} itself is unchanged.")
    for a, op, b in [(10, "+=", 5), (20, "-=", 6), (4, "*=", 3), (30, "/=", 4),
                     (17, "%=", 5), (7, "+=", 8), (50, "-=", 19), (6, "*=", 7)]:
        v = {"+=": a + b, "-=": a - b, "*=": a * b, "/=": a // b, "%=": a % b}[op]
        s.out("out-compound", f"int n = {a};\nn {op} {b};\nConsole.WriteLine(n);",
              v, nd(v, a, b), f"n {op} {b} updates n in place to {v}.")
    for a in [5, 9, 12, 3, 20, 7, 15, 1]:
        s.out("out-postinc", f"int n = {a};\nConsole.WriteLine(n++);\nConsole.WriteLine(n);",
              f"{a}\n{a + 1}", sd(f"{a}\n{a + 1}", f"{a + 1}\n{a + 1}",
                                  f"{a}\n{a}", f"{a} {a + 1}"),
              "Post-increment prints the old value, then increments.")
    for a in [5, 9, 12, 3, 20, 7, 15, 1]:
        s.out("out-preinc", f"int n = {a};\nConsole.WriteLine(++n);\nConsole.WriteLine(n);",
              f"{a + 1}\n{a + 1}", sd(f"{a + 1}\n{a + 1}", f"{a}\n{a + 1}",
                                      f"{a}\n{a}", f"{a + 1} {a + 1}"),
              "Pre-increment increments first, so both lines show the new value.")
    for a, b in [(17, 5), (20, 6), (7, 2), (100, 9), (13, 4), (50, 8),
                 (9, 9), (31, 7)]:
        s.out("out-divmod", f"Console.WriteLine({a} / {b});\nConsole.WriteLine({a} % {b});",
              f"{a // b}\n{a % b}", sd(f"{a // b}\n{a % b}", f"{a / b}\n{a % b}",
                                      f"{a % b}\n{a // b}", f"{a // b} {a % b}"),
              f"Integer division truncates: {a} / {b} is {a // b}, remainder {a % b}.")
    for a, b in [(-7, 2), (-17, 5), (7, -2), (-9, 4), (-20, 6), (13, -4),
                 (-1, 3), (-100, 9)]:
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        r = a - q * b
        s.out("out-negdiv", f"Console.WriteLine({a} / {b});\nConsole.WriteLine({a} % {b});",
              f"{q}\n{r}", sd(f"{q}\n{r}", f"{q - 1}\n{r + b}", f"{q}\n{-r}", f"{-q}\n{r}"),
              "C# truncates toward zero; the remainder takes the dividend's sign.")
    for a in [1, 2, 5, 10, 100, 1000, 12345, 7]:
        v = -2147483648 + (a - 1)
        s.out("out-overflow", f"int n = int.MaxValue;\nConsole.WriteLine(n + {a});",
              v, nd(v, 2147483647, a),
              "In an unchecked context (the default for non-constants), int overflow wraps around.")
    for a, b in [(200, 100), (255, 1), (100, 100), (250, 10), (128, 128),
                 (90, 90), (255, 255), (1, 254)]:
        v = (a + b) % 256
        s.mc("mc-byte", f"byte x = {a}; byte y = (byte)(x + {b}); What is y?",
             v, nd(v, a + b, 255),
             f"x + {b} is computed as int {a + b}; casting to byte wraps modulo 256 to {v}.")
    s.facts("facts-a", [
        ("What is the range of int in C#?", "-2,147,483,648 to 2,147,483,647",
         ["0 to 4,294,967,295", "-32,768 to 32,767", "Unlimited"],
         "int is a signed 32-bit integer."),
        ("What does var count = 5; infer?", "int",
         ["var is a dynamic type", "long", "object"],
         "var is compile-time type inference; count is strongly typed int."),
        ("Which literal is a long?", "42L", ["42", "42.0", "'42'"],
         "The L suffix makes a long literal."),
        ("What happens on integer division by zero?", "DivideByZeroException is thrown",
         ["It returns 0", "It returns infinity", "Undefined behavior"],
         "Unlike floating point, integer /0 throws."),
        ("What does const int Max = 100; mean?",
         "A compile-time constant that cannot be reassigned",
         ["A readonly field set in constructor", "A variable that is usually 100", "A static variable"],
         "const values are baked into callers at compile time."),
    ])
    s.facts("facts-b", [
        ("Difference between const and readonly?",
         "const is compile-time; readonly is set at declaration or in the constructor",
         ["They are identical", "readonly is compile-time", "const works only on fields"],
         "readonly allows runtime-determined immutable values."),
        ("What does checked { } do?",
         "Makes integer overflow throw OverflowException",
         ["Checks types at runtime", "Enables null checks", "Rounds results"],
         "checked turns silent wrap into an exception."),
        ("Which type holds 64-bit signed integers?", "long",
         ["int", "double", "decimal"], "long is System.Int64."),
        ("What is 5 / 2 in C#?", "2", ["2.5", "3", "2.0"],
         "Both operands are int, so division truncates."),
        ("What does the ?? operator have to do with ints? Nothing directly; which operator increments by 1?",
         "++", ["+=", "== ", "=>"], "++ increments; += 1 also works."),
    ])
    s.scenarios("scenarios", [
        ("Counting page views beyond two billion. Type?", "long",
         ["int", "short", "float"], "64-bit long avoids overflow for realistic counts."),
        ("Money in cents must be exact. Representation?",
         "long cents or decimal", ["double dollars", "float dollars", "string"],
         "Integers/decimal are exact for money; binary floats are not."),
        ("A loop counter must never wrap silently in a safety check. Use?",
         "checked arithmetic or a wider type with range validation",
         ["unchecked int", "byte", "var"],
         "checked surfaces overflow as an exception."),
        ("Parsing a user-entered quantity. Safe approach?",
         "int.TryParse with a range check", ["int.Parse directly", "Cast the string", "Convert.ToInt32 on anything"],
         "TryParse plus validation handles bad input gracefully."),
        ("A value is set once in the constructor from configuration. Declare?",
         "private readonly int _limit;", ["const int _limit;", "static int _limit;", "public int Limit;"],
         "readonly fits constructor-assigned immutability."),
    ])
    s.truths([
        ("int overflow wraps silently by default in C#.", True,
         "Non-constant arithmetic is unchecked unless you opt into checked."),
        ("var makes a variable dynamically typed.", False,
         "The type is inferred at compile time and fixed."),
        ("7 % 3 is 1.", True, "7 = 2*3 + 1."),
        ("byte can hold 256.", False, "byte ranges 0..255."),
        ("Integer division by zero throws an exception.", True,
         "DivideByZeroException."),
        ("n++ and ++n differ in the value they produce.", True,
         "Post yields old, pre yields new."),
    ])
    s.bugs([
        ("Why is the average wrong?",
         "int total = 7;\nint count = 2;\ndouble avg = total / count;",
         "total / count is integer division (3) before assignment to double",
         ["double cannot hold 3.5", "avg needs var", "total should be const"],
         "Cast first: (double)total / count."),
        ("What is wrong here?", "const int limit = 10;\nlimit = 20;",
         "Assigning to a const is a compile error",
         ["20 exceeds int", "limit must be static", "const needs readonly"],
         "Remove const or keep the original value."),
        ("Why does this throw?",
         "int n = 0;\nConsole.WriteLine(10 / n);",
         "Integer division by zero throws DivideByZeroException",
         ["10 / n is double math", "n must be const", "WriteLine cannot print quotients"],
         "Guard against zero before dividing."),
        ("What is the bug?", "byte b = 200;\nb += 100;\nConsole.WriteLine(b);",
         "The addition wraps in byte arithmetic: 300 mod 256 = 44",
         ["b becomes 300", "It throws OverflowException by default", "byte cannot use +="],
         "Use int for intermediate math or checked to catch overflow."),
        ("Why does the counter skip values?",
         "int i = 0;\nConsole.WriteLine(i++ + i++);",
         "It prints 0 + 1 = 1, but the intent is unreadable; separate the increments",
         ["It is undefined behavior in C#", "i++ cannot be added", "It prints 0"],
         "C# defines left-to-right evaluation, but clarity demands separate statements."),
        ("What goes wrong with this comparison?",
         "double avg = 3.5;\nif (avg == 7 / 2) Console.WriteLine(\"match\");",
         "7 / 2 is integer division = 3, so the comparison is false",
         ["avg must be float", "== cannot compare doubles at all", "3.5 is not a double"],
         "Write 7.0 / 2 for floating-point division."),
    ])
    s.flush()


# ---------------------------------------------------------------- L3 strings
def l3(bank, lid, idx):
    s = Les(bank, lid, idx, ["Interpolation evaluates expressions inside { }.",
                             "Strings are immutable; methods return new strings.",
                             "Indexes and Length count characters."])
    for name, city in [("Mina", "Cairo"), ("Ali", "Riyadh"), ("Sara", "Dubai"),
                       ("Omar", "Amman"), ("Lina", "Beirut"), ("Karim", "Tunis"),
                       ("Nour", "Doha"), ("Hana", "Kuwait")]:
        s.out("out-interp", f'string name = "{name}";\nConsole.WriteLine($"Hi, {{name}} from {city}");',
              f"Hi, {name} from {city}",
              sd(f"Hi, {name} from {city}", "Hi, {name} from " + city,
                 f"Hi {name} {city}", ""),
              "The $ prefix enables interpolation; {name} is replaced by its value.")
    for a, b in [(3, 4), (10, 5), (7, 8), (1, 1), (12, 3), (9, 9), (6, 7), (20, 2)]:
        s.out("out-interp-expr", f'Console.WriteLine($"Sum: {{{a} + {b}}}");',
              f"Sum: {a + b}", sd(f"Sum: {a + b}", f"Sum: {a}{b}",
                                   f"Sum: {{{a} + {b}}}", str(a + b)),
              "Any expression can go inside the braces; it is evaluated and formatted.")
    for price in [2.5, 9.99, 100.0, 3.14159, 0.5, 19.95, 7.0, 12.345]:
        txt = f"{price:.2f}"
        s.out("out-interp-format", f'double price = {price};\nConsole.WriteLine($"Price: {{price:F2}}");',
              f"Price: {txt}", sd(f"Price: {txt}", f"Price: {price}",
                                   f"Price: {price:.1f}", "Price: F2"),
              "The :F2 format inside interpolation prints two decimal places.")
    for word in ["hello", "CSharp", "banana", "Program", "string", "dotnet", "code", "learn"]:
        s.out("out-string-methods", f'string w = "{word}";\nConsole.WriteLine(w.ToUpper() + " " + w.Length);',
              f"{word.upper()} {len(word)}",
              sd(f"{word.upper()} {len(word)}", f"{word} {len(word)}",
                 f"{word.upper()} {len(word) + 1}", ""),
              "ToUpper returns a new string; Length counts characters.")
    for a, b in [(1, 2), (3, 4), (10, 20), (5, 5), (7, 8), (9, 1), (2, 2), (6, 3)]:
        s.out("out-concat-order", f'Console.WriteLine("x" + {a} + {b});',
              f"x{a}{b}", sd(f"x{a}{b}", f"x{a + b}", f"{a + b}x", f"{a}{b}x"),
              "Concatenation is left-to-right: \"x\" + a makes a string, then b is appended as text.")
    for path in [r"C:\temp\file.txt", r"D:\data\save.json", r"C:\Users\docs",
                 r"E:\backup\db.sql", r"C:\logs\app.log", r"F:\media\song.mp3",
                 r"C:\src\Program.cs", r"G:\photos\img.png"]:
        s.out("out-verbatim", f'Console.WriteLine(@"{path}");', path,
              sd(path, path.replace("\\", "\\\\"), path.replace("\\t", "\t"), ""),
              "Verbatim strings (@) treat backslashes literally, ideal for paths.")
    for word, start, length in [("hello", 1, 3), ("programming", 0, 4),
                                ("csharp", 2, 3), ("dotnet", 3, 3),
                                ("banana", 2, 3), ("string", 1, 4),
                                ("compiler", 0, 3), ("learning", 4, 4)]:
        v = word[start:start + length]
        s.mc("mc-substring", f'What does "{word}".Substring({start}, {length}) return?',
             v, sd(v, word[start:], word[:length], word[start + 1:start + 1 + length]),
             f"Substring starts at index {start} and takes {length} characters.")
    s.facts("facts-a", [
        ("What does the $ before a string enable?", "String interpolation with { } expressions",
         ["Verbatim mode", "Regex matching", "Localization"],
         "$\"...{expr}...\" embeds evaluated expressions."),
        ("How do you include a literal brace in an interpolated string?",
         "Double it: {{ or }}", ["Escape with \\{", "Use single quotes", "It is impossible"],
         "Doubled braces escape to one literal brace."),
        ("What does string.IsNullOrWhiteSpace(s) check?",
         "True when s is null, empty, or only whitespace",
         ["Only null", "Only empty", "Whether s contains spaces anywhere"],
         "It covers all three 'blank' cases."),
        ("Strings in C# are…", "Immutable; modifying methods return new strings",
         ["Mutable char arrays", "Value types", "Always interned"],
         "s.ToUpper() does not change s."),
        ("What does \"abc\".Contains(\"b\") return?", "True",
         ["1", "\"b\"", "False"], "Contains tests substring presence."),
    ])
    s.facts("facts-b", [
        ("Which class efficiently builds strings in a loop?", "StringBuilder",
         ["StringBuffer", "List<char> only", "string.Join always"],
         "StringBuilder avoids O(n^2) concatenation copies."),
        ("What does string.Join(\", \", items) do?",
         "Joins items with the separator between them",
         ["Splits a string", "Sorts items", "Removes duplicates"],
         "Join is the inverse of Split."),
        ("What does \"a,b,c\".Split(',') return?",
         "A string array [\"a\", \"b\", \"c\"]", ["A list of chars", "\"abc\"", "3"],
         "Split breaks on the separator into substrings."),
        ("How do you compare strings ignoring case?",
         "string.Equals(a, b, StringComparison.OrdinalIgnoreCase)",
         ["a == b.ToLower() always best", "a.Equals(b) ignores case", "Compare with >"],
         "Explicit StringComparison states the intended rules."),
        ("What does Trim() do?", "Removes leading and trailing whitespace",
         ["Removes all spaces", "Shortens to a length", "Lowercases"],
         "Trim only affects the ends."),
    ])
    s.scenarios("scenarios", [
        ("Building a report with thousands of appends in a loop. Use?",
         "StringBuilder", ["+= on a string in the loop", "Interpolation per line into one string", "char arrays manually"],
         "Repeated += copies the whole string each time."),
        ("A log message embeds user name and count. Clearest form?",
         "$\"User {name} made {count} requests\"",
         ["\"User \" + name + \" made \" + count + \" requests\"", "string.Format with numbered holes only", "Console.Write pieces"],
         "Interpolation reads in final-output order."),
        ("Checking a filename ends with .json regardless of case. Use?",
         "name.EndsWith(\".json\", StringComparison.OrdinalIgnoreCase)",
         ["name.Contains(\".json\")", "name == \".json\"", "name.Length > 5"],
         "EndsWith with explicit comparison is precise."),
        ("Splitting a CSV line with quoted commas correctly requires…",
         "A real CSV parser, not Split(',')",
         ["Split with more separators", "Trim first", "Replace commas"],
         "Quoted fields break naive splitting."),
        ("Comparing user input to \"yes\" from any culture. Safer?",
         "OrdinalIgnoreCase comparison", ["ToLower with current culture", "== only", "Length check"],
         "Culture-sensitive casing (e.g. Turkish i) surprises; ordinal is predictable."),
    ])
    s.truths([
        ("\"abc\".Length is 3.", True, "Length counts characters."),
        ("s.ToUpper() modifies s in place.", False,
         "Strings are immutable; it returns a new string."),
        ("Interpolation can contain method calls inside braces.", True,
         "Any expression is allowed."),
        ("Verbatim strings process \\n as newline.", False,
         "Backslashes are literal in @\"...\" strings."),
        ("\"a\" + \"b\" == \"ab\" is True.", True,
         "== on strings compares values."),
        ("Substring throws if the range exceeds the string.", True,
         "ArgumentOutOfRangeException."),
    ])
    s.bugs([
        ("Why does this print {name} literally?",
         'string name = "Mina";\nConsole.WriteLine("Hi, {name}");',
         "The $ prefix is missing, so no interpolation happens",
         ["name must be var", "Braces need escaping", "WriteLine cannot interpolate"],
         "Write $\"Hi, {name}\"."),
        ("What is wrong here?", 'string s = "hello";\ns[0] = \'H\';',
         "Strings are immutable and the indexer is read-only",
         ["Index 0 is invalid", "H needs double quotes", "s must be var"],
         "Build a new string, e.g. \"H\" + s.Substring(1)."),
        ("Why is this loop slow?",
         'string result = "";\nfor (int i = 0; i < 10000; i++) result += i;',
         "Each += copies the entire string; use StringBuilder",
         ["i must be long", "result should be const", "Loops cannot append"],
         "StringBuilder appends in amortized constant time."),
        ("What exception lurks here?",
         'string s = "hi";\nConsole.WriteLine(s.Substring(5));',
         "Start index 5 is beyond the string length; ArgumentOutOfRangeException",
         ["Substring returns empty", "s is too short to print", "Index must be var"],
         "Check Length before slicing."),
        ("Why does the path string fail to compile?",
         'string path = "C:\\temp\\file.txt";',
         "\\t and \\f are escape sequences; use @\"C:\\temp\\file.txt\" verbatim or double the backslashes",
         ["Paths need single quotes", "C: is invalid", "string cannot hold backslashes"],
         "Verbatim strings are made for Windows paths."),
        ("What is the comparison bug?",
         'string a = Console.ReadLine();\nif (a == "yes ") Console.WriteLine("ok");',
         "Trailing space in the literal rarely matches input; Trim and compare deliberately",
         ["== cannot compare strings", "ReadLine adds spaces", "yes must be const"],
         "Normalize input with Trim and ignore case as intended."),
    ])
    s.flush()


# ---------------------------------------------------------------- L4 branches
def l4(bank, lid, idx):
    s = Les(bank, lid, idx, ["Evaluate the condition first.",
                             "Switch expressions return a value.",
                             "&& and || short-circuit."])
    for score, cut in [(82, 80), (45, 60), (90, 90), (59, 60), (100, 75),
                       (0, 1), (73, 70), (64, 65)]:
        v = "Pass" if score >= cut else "Retry"
        s.out("out-ifelse", f'int score = {score};\nif (score >= {cut}) Console.WriteLine("Pass");\nelse Console.WriteLine("Retry");',
              v, sd(v, "Retry" if v == "Pass" else "Pass", "PassRetry", ""),
              f"score >= {cut} is {'true' if v == 'Pass' else 'false'} for score {score}.")
    for n in [4, 7, 10, 13, 0, -3, 22, 9]:
        v = "even" if n % 2 == 0 else "odd"
        s.out("out-ternary", f'int n = {n};\nConsole.WriteLine(n % 2 == 0 ? "even" : "odd");',
              v, sd(v, "odd" if v == "even" else "even", "True", "False"),
              f"{n} % 2 is {n % 2}, so the conditional picks \"{v}\".")
    for day in [1, 2, 3, 4, 5, 6, 7, 9]:
        names = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri"}
        v = names.get(day, "Weekend")
        s.out("out-switch-stmt", f'int day = {day};\nswitch (day) {{\n  case 1: Console.WriteLine("Mon"); break;\n  case 2: Console.WriteLine("Tue"); break;\n  case 3: Console.WriteLine("Wed"); break;\n  case 4: Console.WriteLine("Thu"); break;\n  case 5: Console.WriteLine("Fri"); break;\n  default: Console.WriteLine("Weekend"); break;\n}}',
              v, sd(v, "Weekend" if v != "Weekend" else "Mon", "MonTue", ""),
              f"day is {day}; the matching case runs and break exits the switch.")
    for score in [95, 85, 75, 65, 50, 100, 90, 59]:
        v = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"
        s.out("out-switch-expr", f'int score = {score};\nstring grade = score switch {{\n  >= 90 => "A",\n  >= 80 => "B",\n  >= 70 => "C",\n  >= 60 => "D",\n  _ => "F"\n}};\nConsole.WriteLine(grade);',
              v, sd(v, "A" if v != "A" else "F", "grade", ""),
              "Switch expression arms are tried in order; the first matching pattern wins.")
    for age in [5, 12, 17, 18, 30, 65, 70, 21]:
        v = "child" if age < 13 else "teen" if age < 18 else "adult" if age < 65 else "senior"
        s.out("out-elseif", f'int age = {age};\nif (age < 13) Console.WriteLine("child");\nelse if (age < 18) Console.WriteLine("teen");\nelse if (age < 65) Console.WriteLine("adult");\nelse Console.WriteLine("senior");',
              v, sd(v, "adult" if v != "adult" else "teen", "child", ""),
              f"age {age} falls in the \"{v}\" range; earlier conditions are false.")
    for a, b, var in [(True, True, "ready"), (True, False, "valid"),
                      (False, True, "open"), (False, False, "active"),
                      (True, True, "enabled"), (False, False, "visible"),
                      (True, False, "loaded"), (False, True, "saved")]:
        code = (f"int calls = 0;\nbool Check() {{ calls++; return {str(b).lower()}; }}\n"
                f"bool {var} = {str(a).lower()} && Check();\nConsole.WriteLine($\"{{{var}}} {{calls}}\");")
        v = f"{a and b} {1 if a else 0}"
        s.out("out-shortcircuit", code, v,
              sd(v, f"{a and b} 1", f"{a and b} 0", f"{not (a and b)} {1 if a else 0}"),
              "&& short-circuits: Check runs only when the left side is true.")
    for age, member in [(20, True), (16, True), (30, False), (18, False),
                        (17, False), (65, True), (12, True), (21, True)]:
        v = "yes" if age >= 18 and member else "no"
        s.mc("mc-logic", f"With age = {age} and member = {str(member).lower()}, what does (age >= 18 && member) ? \"yes\" : \"no\" evaluate to?",
             v, sd(v, "no" if v == "yes" else "yes", "True", "error"),
             "Both conditions must hold for &&.")
    s.facts("facts-a", [
        ("What type must an if condition be in C#?", "bool (no implicit int conversion)",
         ["int is fine", "Any non-null", "string"],
         "C# requires an actual bool; if (1) does not compile."),
        ("What does the _ arm mean in a switch expression?", "Discard pattern: matches anything",
         ["Null only", "Error case", "Default variable"],
         "_ is the catch-all arm."),
        ("Can switch work on strings in C#?", "Yes, switch supports string patterns",
         ["No, only int", "Only char", "Only enums"],
         "C# switch handles strings, types, and patterns."),
        ("What does !ready mean?", "Logical NOT", ["Factorial", "Not equal", "Bitwise complement"],
         "! negates a bool."),
        ("When does else run?", "When the if condition is false",
         ["Always", "When true", "Only with break"], "else is the false path."),
    ])
    s.facts("facts-b", [
        ("What is a when guard in a switch arm?",
         "An extra condition: case int n when n > 0",
         ["A loop condition", "A comment", "A type constraint"],
         "Guards refine pattern matches."),
        ("Difference between & and && on bools?",
         "& always evaluates both sides; && short-circuits",
         ["They are identical", "& is for strings", "&& is bitwise"],
         "Prefer && unless you need both sides evaluated."),
        ("How do you test x between 1 and 10 inclusive?",
         "x >= 1 && x <= 10 (or x is >= 1 and <= 10)",
         ["1 <= x <= 10", "x between 1 and 10", "x >= 1 || x <= 10"],
         "Chained comparisons do not compile as range checks."),
        ("What happens if a switch expression has no matching arm and no _?",
         "It throws SwitchExpressionException at runtime (with a compiler warning)",
         ["It returns null always", "It does nothing", "Compile error always"],
         "Exhaustiveness is warned about, not always enforced."),
        ("What does pattern `is null` test?", "Whether the value is null",
         ["Whether it is empty", "Its type name", "Whether it is zero"],
         "is null / is not null are the idiomatic null checks."),
    ])
    s.scenarios("scenarios", [
        ("Mapping status codes to messages, returning a string. Best form?",
         "A switch expression", ["Nested ternaries", "if with assignments", "A dictionary built per call"],
         "Switch expressions map values to values clearly."),
        ("Checking a reference before using it in one condition. Order?",
         "user != null && user.IsActive", ["user.IsActive && user != null", "user.IsActive || user == null", "user!.IsActive"],
         "Short-circuiting protects the dereference."),
        ("Discount if total > 100 or member. Condition?",
         "total > 100 || member", ["total > 100 && member", "total > 100 == member", "!total > 100"],
         "Either qualifies, so OR."),
        ("Grade ranges with early returns. Structure?",
         "if (score >= 90) return \"A\"; if (score >= 80) return \"B\"; ...",
         ["One giant ternary", "switch on double", "goto"],
         "Ordered range checks read top-down."),
        ("A condition accidentally uses = instead of ==. In C#…",
         "It usually fails to compile because the result is not bool (unless assigning bool)",
         ["It always runs the branch", "It compares correctly", "It is a warning only"],
         "C#'s bool requirement catches most such typos."),
    ])
    s.truths([
        ("if (1) compiles in C#.", False, "Conditions must be bool."),
        ("Switch expressions can use relational patterns like >= 90.", True,
         "C# 9+ supports relational patterns."),
        ("a || b evaluates b when a is true.", False, "|| short-circuits."),
        ("else if is a single keyword.", False, "It is else + nested if."),
        ("The ternary operator produces a value.", True,
         "Unlike if statements, ?: is an expression."),
        ("switch on a string compares by value.", True,
         "String cases match by equality."),
    ])
    s.bugs([
        ("Why does this not compile?",
         "int score = 80;\nif (score) Console.WriteLine(\"pass\");",
         "C# if conditions must be bool; write score > 0 or similar",
         ["score must be var", "WriteLine needs braces", "80 is too large"],
         "No implicit int-to-bool conversion exists."),
        ("What is unreachable here?",
         "if (score > 60) grade = \"Pass\";\nelse if (score > 90) grade = \"Excellent\";",
         "score > 90 implies > 60, so the second branch never runs",
         ["else if is invalid", "grade must be var", "90 is out of range"],
         "Order checks from most to least specific."),
        ("Why might this throw NullReferenceException?",
         "string name = GetName();\nif (name.Length > 0 && name != null) Use(name);",
         "name.Length is evaluated before the null check",
         ["Length needs parentheses", "GetName must be static", "&& is wrong operator"],
         "Put name != null first so short-circuiting guards it."),
        ("What is wrong with this switch?",
         "switch (day) {\n  case 1: Console.WriteLine(\"Mon\");\n  case 2: Console.WriteLine(\"Tue\"); break;\n}",
         "C# forbids fallthrough between non-empty cases; case 1 needs break (or goto case)",
         ["day must be string", "case needs parentheses", "break is optional everywhere"],
         "Each non-empty case must end with break/return/goto."),
        ("Why is the range check wrong?",
         "if (1 <= x && x <= 10) { } else if (x > 10 || x < 1) { }",
         "It is actually correct but redundant; the else alone suffices",
         ["It never runs", "x must be double", "&& binds wrong"],
         "Simplify: the else covers everything outside the range."),
        ("What does this assignment-in-condition do?",
         "bool ready = false;\nif (ready = true) Console.WriteLine(\"go\");",
         "It assigns true and always enters; == was intended (or just if (ready))",
         ["It compares ready to true", "It fails to compile", "ready becomes false"],
         "Bool assignment compiles, making this typo dangerous."),
    ])
    s.flush()


# ---------------------------------------------------------------- L5 loops
def l5(bank, lid, idx):
    s = Les(bank, lid, idx, ["Check start, condition, and step.",
                             "break exits; continue skips ahead.",
                             "foreach visits each element once."])
    for n in [5, 10, 4, 100, 7, 20, 3, 50]:
        v = n * (n + 1) // 2
        s.out("out-sum", f"int total = 0;\nfor (int i = 1; i <= {n}; i++) total += i;\nConsole.WriteLine(total);",
              v, nd(v, n * n, v - n), f"Adding 1..{n} gives {v}.")
    for n in [3, 4, 5, 6, 2, 7, 8, 1]:
        import math
        v = math.factorial(n)
        s.out("out-factorial", f"int result = 1;\nfor (int i = 2; i <= {n}; i++) result *= i;\nConsole.WriteLine(result);",
              v, nd(v, n * n, v * (n + 1)), f"Multiplying 2..{n} gives {n}! = {v}.")
    for limit, stop in [(10, 4), (20, 7), (5, 5), (100, 3), (8, 8), (15, 6), (9, 2), (30, 11)]:
        v = sum(range(1, stop))
        s.out("out-break", f"int total = 0;\nfor (int i = 1; i <= {limit}; i++) {{\n  if (i == {stop}) break;\n  total += i;\n}}\nConsole.WriteLine(total);",
              v, nd(v, sum(range(1, stop + 1)), sum(range(1, limit + 1))),
              f"break exits at i == {stop}, so only 1..{stop - 1} are added.")
    for n in [10, 9, 20, 7, 12, 15, 6, 25]:
        v = sum(i for i in range(1, n + 1) if i % 2 == 0)
        s.out("out-continue", f"int total = 0;\nfor (int i = 1; i <= {n}; i++) {{\n  if (i % 2 != 0) continue;\n  total += i;\n}}\nConsole.WriteLine(total);",
              v, nd(v, sum(range(1, n + 1)), v - 2),
              f"continue skips odd values; evens up to {n} sum to {v}.")
    for word in ["hello", "csharp", "code", "loop", "dotnet", "array", "learn", "test"]:
        s.out("out-foreach", f'string word = "{word}";\nint vowels = 0;\nforeach (char c in word)\n  if ("aeiou".Contains(c)) vowels++;\nConsole.WriteLine(vowels);',
              sum(1 for c in word if c in "aeiou"),
              nd(sum(1 for c in word if c in "aeiou"), len(word), 0),
              f"foreach visits each character of \"{word}\" once, counting vowels.")
    for a, b in [(3, 4), (5, 5), (2, 7), (10, 3), (4, 4), (6, 2), (1, 9), (8, 8)]:
        s.out("out-nested", f"int count = 0;\nfor (int i = 0; i < {a}; i++)\n  for (int j = 0; j < {b}; j++) count++;\nConsole.WriteLine(count);",
              a * b, nd(a * b, a + b, a * b - 1),
              f"Inner loop runs {b} times per outer iteration: {a} * {b}.")
    for n, step in [(10, 2), (9, 3), (20, 5), (7, 2), (12, 4), (15, 3), (8, 8), (30, 7)]:
        v = len(range(0, n, step))
        s.mc("mc-count", f"How many times does the body run? for (int i = 0; i < {n}; i += {step}) {{ }}",
             v, nd(v, n // step + 1, n),
             f"i takes {', '.join(map(str, range(0, n, step)))}: {v} iterations.")
    s.facts("facts-a", [
        ("What are the parts of a for header?", "Initializer, condition, iterator",
         ["Start, stop, print", "Type, name, value", "Condition, body, return"],
         "for (init; condition; iterator)."),
        ("Which loop guarantees one iteration?", "do-while",
         ["for", "while", "foreach"], "do-while checks after the body."),
        ("Can you add or remove items in a List<T> inside foreach over it?",
         "No; it throws InvalidOperationException",
         ["Yes, freely", "Only adding", "Only removing"],
         "Structural modification invalidates the enumerator. (Overwriting Dictionary values for existing keys is the .NET 5+ exception.)"),
        ("What does break do in nested loops?", "Exits only the innermost loop",
         ["Exits all loops", "Exits the method", "Restarts the outer loop"],
         "Use a flag or return to leave more levels."),
        ("foreach over a string yields…", "char values",
         ["string words", "Indexes", "Bytes"], "Strings enumerate as chars."),
    ])
    s.facts("facts-b", [
        ("What is the scope of the foreach variable?",
         "The loop body; it is read-only there",
         ["The whole method", "It can be reassigned freely", "The class"],
         "foreach variables cannot be assigned to."),
        ("When is a while loop preferable to for?",
         "When the iteration count is not known in advance",
         ["Always", "Never", "For arrays"],
         "while suits condition-driven repetition."),
        ("What does continue do in a for loop?",
         "Jumps to the iterator expression, then rechecks the condition",
         ["Exits the loop", "Skips the iterator", "Restarts from init"],
         "The iterator still runs, avoiding infinite loops."),
        ("How do you loop with an index over a List<T>?",
         "for (int i = 0; i < list.Count; i++)",
         ["foreach with index built in", "while (list.Next())", "for (i in list)"],
         "Lists expose Count and an indexer."),
        ("What is an infinite loop written as?", "while (true) { ... } with a break inside",
         ["for (int i = 0;;)", "loop { }", "repeat { }"],
         "while(true) plus break is the idiom."),
    ])
    s.scenarios("scenarios", [
        ("Processing every item without indexes. Best loop?", "foreach",
         ["for with <= Count", "while(true)", "do-while with index"],
         "foreach cannot go out of bounds."),
        ("Removing items from a list while iterating. Safe approach?",
         "Iterate backwards by index, or collect then remove",
         ["Remove inside foreach", "Remove inside forward for without adjusting", "Clear the list"],
         "Backward index removal does not disturb unvisited items."),
        ("Retry until success, at least once. Best fit?", "do-while with attempt counter",
         ["while(false)", "foreach", "Recursion without base case"],
         "do-while models attempt-then-check."),
        ("Searching and stopping at first match. Control?", "break",
         ["continue", "return from Main", "goto end"],
         "break leaves the search immediately."),
        ("Summing a huge array beyond int range. Accumulator?",
         "long", ["int", "float", "byte"], "64-bit accumulation avoids overflow."),
    ])
    s.truths([
        ("for (int i = 0; i < 5; i++) runs 5 times.", True, "i = 0..4."),
        ("foreach can add or remove items in the List<T> it iterates.", False,
         "Structural modification throws InvalidOperationException."),
        ("continue skips the rest of the current iteration.", True,
         "It moves to the next iteration."),
        ("A while loop body always runs once.", False,
         "Condition is checked first."),
        ("break exits a switch as well as loops.", True,
         "It leaves the innermost loop or switch."),
        ("The for iterator runs after each iteration, including after continue.", True,
         "That is why continue is safe in for loops."),
    ])
    s.bugs([
        ("Why one iteration too many?",
         "for (int i = 0; i <= 10; i++) Process(i);",
         "<= includes 10, giving 11 iterations; use i < 10 for ten",
         ["i++ should be ++i", "Process needs return", "i must start at 1"],
         "Off-by-one: < n from 0 gives n iterations."),
        ("Why does this throw?",
         "foreach (var item in list) {\n  if (item.Bad) list.Remove(item);\n}",
         "Modifying a collection during foreach invalidates the enumerator",
         ["item is read-only", "Remove needs an index", "list must be array"],
         "Collect removals first or loop backwards by index."),
        ("Why infinite?",
         "int n = 10;\nwhile (n > 0) { Console.WriteLine(n); }",
         "n never changes, so the condition stays true",
         ["WriteLine blocks", "while needs braces removed", "n should be const"],
         "Loops must progress toward exit."),
        ("What is wrong indexing here?",
         "for (int i = 0; i <= items.Count; i++) Use(items[i]);",
         "i == Count is out of range; use i < items.Count",
         ["Count is a method", "items[i] needs Get", "i++ skips last"],
         "Valid indexes are 0..Count-1."),
        ("Why is total garbage/wrong?",
         "int total;\nfor (int i = 1; i <= 5; i++) total += i;",
         "total is uninitialized; C# definite-assignment rules reject using it",
         ["Loop should start at 0", "total must be double", "+= invalid"],
         "Initialize accumulators to 0."),
        ("Why does continue hang this loop?",
         "int i = 0;\nwhile (i < 10) {\n  if (i == 5) continue;\n  i++;\n}",
         "At i == 5, continue skips i++, so i stays 5 forever",
         ["continue exits while", "i == 5 never true", "while needs for header"],
         "Increment before continue or use a for loop."),
    ])
    s.flush()


# ---------------------------------------------------------------- L6 methods
def l6(bank, lid, idx):
    s = Les(bank, lid, idx, ["Follow arguments into parameters and the return value out.",
                             "ref/out pass by reference; normal parameters copy.",
                             "Optional parameters need defaults at the end."])
    for a, b in [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8), (15, 2)]:
        s.out("out-local-func", f"int Add(int x, int y) => x + y;\nConsole.WriteLine(Add({a}, {b}));",
              a + b, nd(a + b, a * b, a - b),
              f"The local function returns x + y, so Add({a}, {b}) is {a + b}.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.out("out-byvalue", f"void Bump(int x) {{ x += 10; }}\nint n = {a};\nBump(n);\nConsole.WriteLine(n);",
              a, nd(a, a + 10, 10),
              "The parameter is a copy; the caller's n is unchanged.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.out("out-ref", f"void Bump(ref int x) {{ x += 10; }}\nint n = {a};\nBump(ref n);\nConsole.WriteLine(n);",
              a + 10, nd(a + 10, a, 10),
              "ref passes the variable itself, so += 10 affects the caller.")
    for text in ["42", "abc", "7", "12x", "100", "-5", "3.5", "0"]:
        ok = text.lstrip("-").isdigit()
        v = int(text) if ok else 0
        s.out("out-tryparse", f'bool ok = int.TryParse("{text}", out int n);\nConsole.WriteLine($"{{ok}} {{n}}");',
              f"{ok} {v}", sd(f"{ok} {v}", f"{not ok} {v}", f"{ok} 0", ""),
              "TryParse returns success and sets the out parameter (0 on failure) instead of throwing.")
    for vals in [[1, 2, 3], [5], [10, 20, 30, 40], [7, 8], [2, 2, 2],
                 [100], [3, 1, 4], [9, 9]]:
        s.out("out-params", "int Sum(params int[] nums) {\n  int t = 0;\n  foreach (int n in nums) t += n;\n  return t;\n}\n"
              f"Console.WriteLine(Sum({', '.join(map(str, vals))}));",
              sum(vals), nd(sum(vals), len(vals), vals[-1]),
              "params collects the arguments into an array the method sums.")
    for name, punct in [("Ada", None), ("Alan", "!"), ("Grace", None),
                        ("Edsger", "."), ("Barbara", None), ("Donald", "?"),
                        ("Margaret", None), ("Dennis", "!")]:
        call = f'Greet("{name}")' if punct is None else f'Greet("{name}", "{punct}")'
        v = f"Hello, {name}{punct or '.'}"
        s.out("out-default-arg", 'string Greet(string name, string punct = ".") => $"Hello, {name}{punct}";\n'
              f"Console.WriteLine({call});",
              v, sd(v, f"Hello, {name}", f"Hello {name}{punct or '.'}", ""),
              "Omitted optional arguments use their declared defaults.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-recursion", f"int Fact(int n) => n <= 1 ? 1 : n * Fact(n - 1); What is Fact({a}) / Fact({b}) using integer division?" if a >= b else
             f"int Double(int n) => n * 2; What is Double(Double({a})) + {b}?",
             (lambda: __import__("math").factorial(a) // __import__("math").factorial(b))() if a >= b else 4 * a + b,
             nd((__import__("math").factorial(a) // __import__("math").factorial(b)) if a >= b else 4 * a + b, a + b, a * b),
             "Evaluate the inner call first, then work outward." if a < b else
             "Fact(a)/Fact(b) cancels the shared lower factors.")
    s.facts("facts-a", [
        ("What does void return type mean?", "The method returns no value",
         ["It returns null", "It returns 0", "It never returns"],
         "void methods act through side effects or out parameters."),
        ("What is method overloading?",
         "Same name, different parameter types/count",
         ["Same name and parameters, different return", "A method calling itself", "Renaming methods"],
         "The compiler picks by argument types."),
        ("What does the out keyword require?",
         "The method must assign the parameter before returning",
         ["The caller must initialize it", "It is read-only", "It must be a string"],
         "out parameters are definite-assignment outputs."),
        ("Where must optional parameters appear?", "After all required parameters",
         ["First", "Anywhere", "Only in interfaces"],
         "Defaults trail required parameters."),
        ("What is an expression-bodied method?",
         "int Add(int a, int b) => a + b; using => instead of a block",
         ["A lambda stored in a field", "A method without parameters", "An abstract method"],
         "=> defines the body as a single expression."),
    ])
    s.facts("facts-b", [
        ("Can overloads differ only by return type?", "No",
         ["Yes", "Only with var", "Only for static methods"],
         "Call sites could not disambiguate."),
        ("What does params allow?", "Passing a variable number of arguments as an array",
         ["Named arguments", "Optional returns", "Generic methods"],
         "params int[] accepts any count of ints."),
        ("What are named arguments for?",
         "Specifying arguments by parameter name, e.g. Greet(name: \"Ada\")",
         ["Renaming methods", "Declaring variables", "Skipping parameters without defaults"],
         "They improve readability at call sites."),
        ("What does static mean on a method?",
         "It belongs to the type, not an instance; no this",
         ["It cannot return values", "It runs once", "It is private"],
         "Call it via the class name."),
        ("What must a recursive method have?", "A base case that stops the recursion",
         ["A loop", "static modifier", "params array"],
         "Without a base case it overflows the stack."),
    ])
    s.scenarios("scenarios", [
        ("A method must return both a value and success. Idiomatic?",
         "bool TryX(..., out result) pattern, or return a tuple/record",
         ["Global variables", "Print the result", "Throw for normal failure"],
         "The Try pattern is the BCL convention."),
        ("Many callers pass the same separator. Design?",
         "Give the parameter a default value",
         ["Overload for every caller", "Make it a field", "Use a global"],
         "Optional parameters reduce call-site noise."),
        ("A helper is used only inside one method. Declare it as…",
         "A local function", ["A public static method", "A lambda field", "A separate class"],
         "Local functions keep scope tight and can capture locals."),
        ("Swapping two caller variables in a method requires…",
         "ref parameters (or returning a tuple)",
         ["Value parameters", "out only", "params"],
         "ref aliases the caller's variables."),
        ("A pure calculation method with no state should be…",
         "static, signaling no instance dependency",
         ["virtual", "async", "abstract"],
         "static documents purity of dependencies."),
    ])
    s.truths([
        ("Local functions can capture local variables.", True,
         "They close over enclosing locals like lambdas."),
        ("out arguments must be initialized before the call.", False,
         "The method assigns them; ref arguments must be initialized."),
        ("Optional parameter defaults must be compile-time constants.", True,
         "Defaults are baked into call sites."),
        ("A method can return a tuple of several values.", True,
         "(int, string) returns are built in."),
        ("Overload resolution happens at runtime.", False,
         "It is compile-time, based on static types."),
        ("Expression-bodied members can be properties too.", True,
         "int Count => _items.Count; is valid."),
    ])
    s.bugs([
        ("Why does the caller's variable not change?",
         "void Reset(int score) { score = 0; }\nint s = 50;\nReset(s);",
         "score is passed by value; use ref int to modify the caller",
         ["Reset needs a return", "s must be var", "50 is too large"],
         "Value parameters are copies."),
        ("What is wrong with this method?",
         "int Add(int a, int b) {\n  int sum = a + b;\n}",
         "It never returns the promised int; not all paths return a value",
         ["sum should be field", "Add needs three parameters", "int cannot hold sum"],
         "Add return sum;."),
        ("Why does this not compile?",
         "void Greet(string punct = \".\", string name) { }",
         "Optional parameters must come after required ones",
         ["punct needs var", "Greet must return string", "Defaults need const"],
         "Reorder: Greet(string name, string punct = \".\")."),
        ("What is the recursion bug?",
         "int Fact(int n) => n * Fact(n - 1);",
         "No base case; it recurses until stack overflow",
         ["Fact must be static", "n - 1 needs cast", "Recursion is banned"],
         "Add n <= 1 ? 1 : ..."),
        ("Why is this out usage wrong?",
         "bool ok = int.TryParse(\"5\", out int n);\nConsole.WriteLine(ok + n);",
         "bool + int does not compile; print them separately or interpolate",
         ["TryParse returns int", "n is unassigned", "ok must be var"],
         "Use $\"{ok} {n}\"."),
        ("What is ambiguous here?",
         "void Show(int x) { }\nvoid Show(long x) { }\nShow(5);",
         "Nothing: int literal 5 picks Show(int) exactly",
         ["It is ambiguous", "It picks long", "It fails to compile"],
         "Exact-type overloads win over conversions."),
    ])
    s.flush()


# ---------------------------------------------------------------- L7 arrays
def l7(bank, lid, idx):
    s = Les(bank, lid, idx, ["Indexes start at 0; Length is the element count.",
                             "Arrays are reference types: assignment aliases.",
                             "Array.Sort sorts in place."])
    for vals, i in [([4, 7, 9], 1), ([10, 20, 30, 40], 2), ([5], 0),
                    ([8, 6, 4, 2], 3), ([1, 2, 3], 0), ([9, 9, 9, 9], 2),
                    ([3, 1, 4, 1, 5], 4), ([7, 14, 21], 2)]:
        s.out("out-index", f"int[] scores = {{ {', '.join(map(str, vals))} }};\nConsole.WriteLine(scores[{i}]);",
              vals[i], nd(vals[i], vals[0], len(vals)),
              f"Index {i} holds {vals[i]} (zero-based).")
    for vals in [[1, 2, 3], [10, 20], [5, 5, 5, 5], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-length-sum", f"int[] v = {{ {', '.join(map(str, vals))} }};\nint total = 0;\nforeach (int x in v) total += x;\nConsole.WriteLine($\"{{v.Length}} {{total}}\");",
              f"{len(vals)} {sum(vals)}", sd(f"{len(vals)} {sum(vals)}",
                                              f"{sum(vals)} {len(vals)}",
                                              f"{len(vals)} {vals[-1]}", ""),
              "Length is the count; the loop accumulates the sum.")
    for vals in [[3, 1, 4], [9, 2, 7, 1], [5, 5, 1], [10, 3, 8],
                 [6, 6, 6], [2, 1], [7, 0, 7, 0], [4, 9, 2, 8, 5]]:
        sv = sorted(vals)
        s.out("out-sort", f"int[] v = {{ {', '.join(map(str, vals))} }};\nArray.Sort(v);\nConsole.WriteLine($\"{{v[0]}} {{v[^1]}}\");",
              f"{sv[0]} {sv[-1]}", sd(f"{sv[0]} {sv[-1]}", f"{sv[-1]} {sv[0]}",
                                      f"{vals[0]} {vals[-1]}", ""),
              "Array.Sort orders ascending in place; v[^1] is the last element.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 10, 10], 10),
                    ([2, 4, 6], 4), ([8, 1, 8], 8), ([3, 3, 3, 3], 3),
                    ([9, 7, 5], 5), ([1, 1, 2], 1)]:
        v = vals.index(x) if x in vals else -1
        s.out("out-indexof", f"int[] v = {{ {', '.join(map(str, vals))} }};\nConsole.WriteLine(Array.IndexOf(v, {x}));",
              v, nd(v, vals.count(x), len(vals)),
              f"IndexOf returns the first index of {x}, or -1 when absent.")
    for rows in [[[1, 2], [3, 4, 5]], [[7], [8, 9]], [[1], [2], [3]],
                 [[5, 5], [6]], [[10, 20], [30]], [[1, 2, 3], [4]],
                 [[9], [9, 9, 9]], [[2, 4], [6, 8, 10]]]:
        total = sum(sum(r) for r in rows)
        init = ", ".join("new[] { " + ", ".join(map(str, r)) + " }" for r in rows)
        s.out("out-jagged", f"int[][] grid = {{ {init} }};\nint total = 0;\nforeach (var row in grid)\n  foreach (int x in row) total += x;\nConsole.WriteLine(total);",
              total, nd(total, len(rows), rows[0][0]),
              "A jagged array is an array of arrays; nested loops visit every element.")
    for vals, newv in [([1, 2, 3], 99), ([5, 6], 0), ([10, 20, 30], 7),
                       ([4, 4], 4), ([9, 8, 7], 1), ([2], 3),
                       ([6, 6, 6], 60), ([3, 1], 30)]:
        s.out("out-alias", f"int[] a = {{ {', '.join(map(str, vals))} }};\nint[] b = a;\nb[0] = {newv};\nConsole.WriteLine(a[0]);",
              newv, nd(newv, vals[0], len(vals)),
              "Arrays are reference types: b aliases the same array, so a sees the change.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 20], 10),
                    ([2, 4, 6, 8], 5), ([9, 9, 9], 9), ([1, 3, 5], 4),
                    ([7, 14, 21], 14), ([100], 100)]:
        v = str(x in vals)
        s.mc("mc-exists", f"int[] v = {{ {', '.join(map(str, vals))} }}; What does Array.Exists(v, n => n == {x}) return?",
             v, sd(v, str(x not in vals), str(vals.count(x)), "-1"),
             f"Exists reports whether any element equals {x}.")
    s.facts("facts-a", [
        ("What is the default value of elements in new int[5]?", "0",
         ["null", "Random", "Undefined"], "Array elements are default-initialized."),
        ("What does v.Length return for int[,] grid?", "Total element count across dimensions",
         ["Rows only", "Columns only", "Bytes"], "Use GetLength(dimension) per dimension."),
        ("What is an index-from-end expression?", "v[^1] is the last element",
         ["v[-1]", "v[end]", "v.Last() only"], "^1 counts one from the end."),
        ("What does Array.Resize do?",
         "Allocates a new array of the new size and copies elements",
         ["Grows in place always", "Sorts the array", "Clears elements"],
         "Arrays are fixed-size; Resize replaces the reference."),
        ("Printing an int[] directly with WriteLine shows…",
         "System.Int32[] (the type name)", ["The elements", "The length", "Nothing"],
         "Arrays do not override ToString; use string.Join."),
    ])
    s.facts("facts-b", [
        ("How do you copy an array's elements to a new array?",
         "Clone, CopyTo, or [.. v] spread (C# 12)",
         ["Assignment copies elements", "v.Copy() always", "new int[](v)"],
         "Assignment only copies the reference."),
        ("What exception does v[v.Length] throw?", "IndexOutOfRangeException",
         ["ArgumentException", "NullReferenceException", "OverflowException"],
         "Out-of-bounds array access throws IndexOutOfRangeException."),
        ("What is a multidimensional array declaration?", "int[,] grid = new int[2, 3];",
         ["int[][] grid is multidimensional", "int[2,3] grid;", "array<int> grid;"],
         "[,] is rectangular; [][] is jagged."),
        ("What does string.Join(\",\", v) produce for int[] v?",
         "Elements converted and joined with commas",
         ["A char array", "The type name", "A sum"],
         "Join formats each element."),
        ("Which is preferred for a growable sequence?", "List<T>",
         ["Array with Resize in a loop", "LinkedList always", "string"],
         "List<T> amortizes growth."),
    ])
    s.scenarios("scenarios", [
        ("Fixed set of weekday names never changing size. Use?",
         "A string array (or IReadOnlyList)", ["List with Add", "Dictionary", "Queue"],
         "Arrays suit fixed-size data."),
        ("You need the last element safely. Idiom?",
         "v[^1] after checking Length > 0", ["v[v.Length]", "v[-1]", "v[Length]"],
         "Index-from-end avoids arithmetic mistakes."),
        ("Copying scores so edits do not affect the original. Do?",
         "var copy = (int[])scores.Clone();", ["var copy = scores;", "var copy = scores.ToString();", "Share and be careful"],
         "Clone duplicates the elements."),
        ("A grid of pixels with fixed rows/columns. Type?",
         "Color[,] rectangular array", ["Jagged with varying rows", "List of strings", "Dictionary"],
         "Rectangular arrays model grids."),
        ("Searching a sorted array repeatedly. Use?",
         "Array.BinarySearch for O(log n) lookup", ["IndexOf linear scan", "Sort each time", "foreach always"],
         "Binary search exploits sorted order."),
    ])
    s.truths([
        ("Arrays in C# are reference types.", True,
         "Assignment aliases the same array."),
        ("new string[3] elements start as empty strings.", False,
         "They start as null (default)."),
        ("v[^1] is the last element.", True, "^1 means one from the end."),
        ("Array.Sort returns a new sorted array.", False,
         "It sorts in place and returns void."),
        ("Jagged arrays can have rows of different lengths.", True,
         "Each row is its own array."),
        ("Array length can change after creation.", False,
         "Resize creates a new array."),
    ])
    s.bugs([
        ("Why does this throw?",
         "int[] v = { 1, 2, 3 };\nConsole.WriteLine(v[3]);",
         "Index 3 is out of range; valid indexes are 0..2",
         ["v needs Length 4 declared", "WriteLine cannot index", "3 is not an int"],
         "IndexOutOfRangeException at runtime."),
        ("Why did the original change too?",
         "int[] a = { 1, 2 };\nint[] b = a;\nb[0] = 99;",
         "b references the same array as a; assignment does not copy elements",
         ["Arrays copy on assignment", "99 overflows", "b must be var"],
         "Clone the array for an independent copy."),
        ("What is wrong with this loop?",
         "for (int i = 0; i <= v.Length; i++) Use(v[i]);",
         "i reaches Length, one past the last index",
         ["Length is a method", "Use needs ref", "i++ skips"],
         "Use i < v.Length."),
        ("Why does this print System.Int32[]?",
         "int[] v = { 1, 2, 3 };\nConsole.WriteLine(v);",
         "Arrays use Object.ToString; join elements explicitly",
         ["v is empty", "WriteLine is broken", "int[] needs ToString override in code"],
         "Console.WriteLine(string.Join(\", \", v));"),
        ("What is the null bug?",
         "string[] names = new string[3];\nConsole.WriteLine(names[0].Length);",
         "Elements default to null; .Length throws NullReferenceException",
         ["Length is a method", "names[0] is empty string", "string[] cannot be created"],
         "Initialize elements before use."),
        ("Why is this search wrong after sorting?",
         "Array.Sort(v);\nint i = Array.IndexOf(v, target);",
         "It works but is O(n); BinarySearch is O(log n) on sorted data",
         ["IndexOf fails on sorted arrays", "Sort returns new array", "target must be index"],
         "Prefer BinarySearch when data stays sorted."),
    ])
    s.flush()


# ---------------------------------------------------------------- L8 dict/LINQ
def l8(bank, lid, idx):
    s = Les(bank, lid, idx, ["Dictionary lookup by key is average O(1).",
                             "LINQ queries are lazy until enumerated.",
                             "HashSet stores unique elements."])
    for pairs, key in [([("Ali", 95), ("Sara", 98)], "Ali"),
                       ([("Mina", 80), ("Omar", 70), ("Lina", 90)], "Lina"),
                       ([("A", 1), ("B", 2)], "B"),
                       ([("cat", 3), ("dog", 4)], "cat"),
                       ([("red", 10), ("blue", 20), ("green", 30)], "green"),
                       ([("x", 7)], "x"),
                       ([("pen", 2), ("book", 5)], "book"),
                       ([("north", 1), ("south", 2)], "north")]:
        init = ", ".join(f'["{k}"] = {v}' for k, v in pairs)
        ans = dict(pairs)[key]
        s.out("out-dict-lookup", f'var scores = new Dictionary<string, int> {{ {init} }};\nConsole.WriteLine(scores["{key}"]);',
              ans, nd(ans, len(pairs), 0), f"The key \"{key}\" maps to {ans}.")
    for pairs, key in [([("Ali", 95), ("Sara", 98)], "Omar"),
                       ([("A", 1)], "B"), ([("cat", 3), ("dog", 4)], "fish"),
                       ([("x", 7), ("y", 8)], "z"), ([("red", 1)], "blue"),
                       ([("pen", 2)], "pencil"), ([("m", 5), ("n", 6)], "o"),
                       ([("sun", 1)], "moon")]:
        init = ", ".join(f'["{k}"] = {v}' for k, v in pairs)
        s.out("out-tryget", f'var m = new Dictionary<string, int> {{ {init} }};\nbool found = m.TryGetValue("{key}", out int v);\nConsole.WriteLine($"{{found}} {{v}}");',
              "False 0", sd("False 0", "True 0", "False null", "error"),
              f"\"{key}\" is absent, so TryGetValue returns False and v is default 0, without throwing.")
    for vals in [[3, 1, 3, 2, 1], [5, 5, 5], [1, 2, 3, 4], [9, 7, 9, 7, 9],
                 [2, 2], [8, 3, 8, 3, 8, 3], [4, 1, 4, 1, 4], [6, 6, 7, 7]]:
        s.out("out-hashset", f"var set = new HashSet<int> {{ {', '.join(map(str, vals))} }};\nConsole.WriteLine(set.Count);",
              len(set(vals)), nd(len(set(vals)), len(vals), 1),
              f"HashSet keeps unique values: {sorted(set(vals))} has {len(set(vals))} elements.")
    for vals, cut in [([10, 20, 30, 40], 25), ([5, 15, 25], 15), ([1, 2, 3], 0),
                      ([100, 200], 150), ([7, 14, 21], 20), ([3, 6, 9], 9),
                      ([50, 60, 70], 55), ([2, 4, 8, 16], 5)]:
        v = sum(1 for x in vals if x >= cut)
        s.out("out-linq-where", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\nConsole.WriteLine(nums.Count(n => n >= {cut}));",
              v, nd(v, len(vals), 0),
              f"Count with a predicate tallies elements >= {cut}: {v}.")
    for vals in [[3, 1, 4], [9, 2, 7], [5, 5, 1], [10, 3, 8],
                 [6, 6, 6], [2, 1], [7, 0, 7], [4, 9, 2]]:
        sq = sorted(x * x for x in vals)
        s.out("out-linq-select-order", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              "var result = nums.Select(n => n * n).OrderBy(n => n);\n"
              "Console.WriteLine(string.Join(\",\", result));",
              ",".join(map(str, sq)), sd(",".join(map(str, sq)),
                                         ",".join(map(str, [x * x for x in vals])),
                                         ",".join(map(str, sorted(vals))), ""),
              "Select squares each element; OrderBy sorts ascending; Join formats them.")
    for vals in [[1, 2, 3, 4], [10, 20, 30], [5, 5], [2, 4, 6, 8],
                 [100, 1], [7, 7, 7], [3, 6, 9], [50, 50]]:
        s.out("out-linq-aggregate", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              "Console.WriteLine($\"{nums.Sum()} {nums.Max()} {nums.Min()}\");",
              f"{sum(vals)} {max(vals)} {min(vals)}",
              sd(f"{sum(vals)} {max(vals)} {min(vals)}",
                 f"{sum(vals)} {min(vals)} {max(vals)}", str(sum(vals)), ""),
              "Sum, Max, and Min aggregate the sequence in one expression each.")
    for vals, cut in [([1, 2, 3, 4], 2), ([5, 6, 7], 6), ([10, 20], 15),
                      ([2, 4, 6, 8], 4), ([9, 9, 9], 9), ([1, 3, 5], 3),
                      ([7, 14, 21], 14), ([100], 50)]:
        v = sum(x for x in vals if x > cut)
        s.mc("mc-linq", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }}; What does nums.Where(n => n > {cut}).Sum() return?",
             v, nd(v, sum(vals), len(vals)),
             f"Where keeps elements > {cut}; Sum adds them: {v}.")
    s.facts("facts-a", [
        ("What does dict[key] do for a missing key?", "Throws KeyNotFoundException",
         ["Returns default", "Inserts default", "Returns null"],
         "Use TryGetValue or ContainsKey to avoid the throw."),
        ("What is LINQ deferred execution?",
         "The query runs when enumerated, not when defined",
         ["Queries run on a background thread", "Results are cached forever", "Queries compile later"],
         "Materialize with ToList() to snapshot results."),
        ("Difference between First and FirstOrDefault?",
         "First throws on empty; FirstOrDefault returns default",
         ["They are identical", "FirstOrDefault throws", "First returns null"],
         "Choose based on whether emptiness is an error."),
        ("What does GroupBy produce?", "Groups of elements sharing a key",
         ["Sorted elements", "Unique elements", "Pairs"],
         "Each group has a Key and its elements."),
        ("Which namespace enables LINQ extension methods?", "System.Linq",
         ["System.Collections", "System.Query", "Microsoft.Linq"],
         "using System.Linq; brings Where/Select/etc."),
    ])
    s.facts("facts-b", [
        ("What does Distinct do?", "Removes duplicate elements",
         ["Sorts", "Counts", "Reverses"], "Distinct yields each value once."),
        ("Average on List<int> returns…", "double",
         ["int", "decimal", "long"], "Average always returns double (or decimal for decimal)."),
        ("What does Any(predicate) return?", "True if at least one element matches",
         ["The first match", "Count of matches", "All matches"],
         "Any short-circuits at the first match."),
        ("Dictionary keys must be…", "Unique; adding a duplicate key with Add throws",
         ["Sorted", "Strings only", "Mutable"],
         "The indexer overwrites; Add throws on duplicates."),
        ("What does OrderByDescending do?", "Sorts from largest to smallest",
         ["Reverses in place", "Groups descending", "Filters"],
         "It returns a new ordered sequence; source is unchanged."),
    ])
    s.scenarios("scenarios", [
        ("Counting word frequencies. Best structure?",
         "Dictionary<string, int> with TryGetValue/increment",
         ["List searched linearly", "HashSet of words", "Sorted array rebuilt each time"],
         "Hash-map counting is O(1) per word."),
        ("Top 3 scores from a list. LINQ?",
         "scores.OrderByDescending(s => s).Take(3)",
         ["scores.Sort then print all", "scores.Max three times", "scores.Where(s => s > 90)"],
         "Order + Take expresses top-N directly."),
        ("Checking membership in a large ID set. Use?",
         "HashSet<int> Contains", ["List.Contains linear scan", "Dictionary with dummy values", "Array.IndexOf"],
         "HashSet membership is average O(1)."),
        ("A query is enumerated three times over a changing list. Fix?",
         "Materialize once with ToList()",
         ["Add more Where clauses", "Use foreach", "Sort first"],
         "Deferred execution re-runs and sees changes."),
        ("Grouping orders by customer for a report. LINQ?",
         "orders.GroupBy(o => o.CustomerId)",
         ["orders.Distinct()", "orders.OrderBy(o => o.CustomerId) only", "orders.Select(o => o.CustomerId)"],
         "GroupBy buckets by key with counts/sums per group."),
    ])
    s.truths([
        ("Dictionary lookup is average O(1).", True, "Hashing by key."),
        ("LINQ Where modifies the source list.", False,
         "It returns a new sequence; the source is unchanged."),
        ("HashSet iteration order is sorted.", False,
         "Order is unspecified; use SortedSet for order."),
        ("TryGetValue avoids exceptions for missing keys.", True,
         "It returns bool plus out value."),
        ("Select transforms each element.", True,
         "Select is projection/map."),
        ("Count() with a predicate counts matches.", True,
         "Count(predicate) filters then counts."),
    ])
    s.bugs([
        ("Why does this throw?",
         "var scores = new Dictionary<string, int>();\nConsole.WriteLine(scores[\"Ali\"]);",
         "The key is absent; the indexer throws KeyNotFoundException",
         ["Dictionary needs sorting", "\"Ali\" is invalid key", "WriteLine cannot print dict values"],
         "Use TryGetValue for possibly-missing keys."),
        ("What is the deferred-execution surprise?",
         "var q = nums.Where(n => n > 10);\nnums.Add(99);\nConsole.WriteLine(q.Count());",
         "The query runs at Count(), so it includes the later-added 99",
         ["Where copies nums", "Add fails during query", "Count is cached"],
         "Call ToList() to snapshot when defining the query."),
        ("Why is this slow?",
         "foreach (var id in ids)\n  if (list.Contains(id)) found++;",
         "List.Contains is O(n) per check; use a HashSet for membership",
         ["foreach is slow", "found must be long", "ids must be sorted"],
         "HashSet.Contains is average O(1)."),
        ("What goes wrong here?",
         "var first = nums.Where(n => n > 1000).First();",
         "First throws InvalidOperationException when nothing matches",
         ["Where returns null", "First returns 0", "nums must be sorted"],
         "Use FirstOrDefault when empty is possible."),
        ("A reviewer says this throws InvalidOperationException. Who is right (targeting .NET 5+)?",
         "foreach (var kv in dict) dict[kv.Key] = 0;",
         "The reviewer is wrong: overwriting values for existing keys during enumeration is allowed since .NET 5; adding or removing keys still throws",
         ["The reviewer is right: any change during foreach throws",
          "It throws only when the dictionary is empty",
          "It silently skips the remaining entries"],
         "Dictionary enumerators tolerate value overwrites (.NET 5+); structural changes (add/remove keys) still invalidate them."),
        ("What is wrong with this average?",
         "int avg = nums.Sum() / nums.Count;",
         "Integer division truncates; use nums.Average() or cast to double",
         ["Sum returns double", "Count is a method here", "avg must be var"],
         "Average() returns double."),
    ])
    s.flush()


# ---------------------------------------------------------------- L9 generics
def l9(bank, lid, idx):
    s = Les(bank, lid, idx, ["Generics are type-safe without boxing.",
                             "Constraints promise capabilities of T.",
                             "default(T) is 0/null/false depending on T."])
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-list", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\nnums.Add({vals[0]});\nConsole.WriteLine($\"{{nums.Count}} {{nums[^1]}}\");",
              f"{len(vals) + 1} {vals[0]}",
              sd(f"{len(vals) + 1} {vals[0]}", f"{len(vals)} {vals[-1]}",
                 f"{len(vals) + 1} {vals[-1]}", ""),
              "List<T> grows with Add; Count and index-from-end reflect the new element.")
    for a, b in [(3, 9), (10, 2), (5, 5), (7, 1), (100, 99), (8, 8), (4, 12), (6, 3)]:
        s.out("out-generic-method", "T Max<T>(T a, T b) where T : IComparable<T> => a.CompareTo(b) >= 0 ? a : b;\n"
              f"Console.WriteLine(Max({a}, {b}));",
              max(a, b), nd(max(a, b), min(a, b), a + b),
              "The constraint guarantees CompareTo exists; Max returns the larger argument.")
    for vals in [[1, 2, 3], [5, 6], [10, 20, 30], [7, 8], [2, 4, 6],
                 [9], [3, 1, 4], [8, 8, 8]]:
        s.out("out-stack", "var stack = new Stack<int>();\n"
              + "\n".join(f"stack.Push({v});" for v in vals)
              + "\nConsole.WriteLine($\"{stack.Pop()} {stack.Count}\");",
              f"{vals[-1]} {len(vals) - 1}",
              sd(f"{vals[-1]} {len(vals) - 1}", f"{vals[0]} {len(vals) - 1}",
                 f"{vals[-1]} {len(vals)}", ""),
              "Stack is LIFO: Pop returns the most recently pushed value.")
    for vals in [[1, 2, 3], [5, 6], [10, 20, 30], [7, 8], [2, 4, 6],
                 [9], [3, 1, 4], [8, 8, 8]]:
        s.out("out-queue", "var queue = new Queue<int>();\n"
              + "\n".join(f"queue.Enqueue({v});" for v in vals)
              + "\nConsole.WriteLine($\"{queue.Dequeue()} {queue.Count}\");",
              f"{vals[0]} {len(vals) - 1}",
              sd(f"{vals[0]} {len(vals) - 1}", f"{vals[-1]} {len(vals) - 1}",
                 f"{vals[0]} {len(vals)}", ""),
              "Queue is FIFO: Dequeue returns the oldest enqueued value.")
    for typ, disp in [("int", "0"), ("bool", "False"), ("double", "0"),
                      ("string", "null"), ("long", "0"), ("char", "\\0"),
                      ("decimal", "0"), ("object", "null")]:
        expr = f"default({typ})?.ToString() ?? \"null\"" if typ in ("string", "object") else f"default({typ})"
        shown = "null" if disp == "null" else ("0" if typ == "char" else disp)
        code = (f"Console.WriteLine({expr});" if typ != "char"
                else "Console.WriteLine((int)default(char));")
        s.out("out-default", code, shown,
              sd(shown, "null" if shown != "null" else "0", "default", ""),
              f"default({typ}) is the zero/null value for the type" +
              ("; (int)default(char) shows its code 0." if typ == "char" else "."))
    for pairs, key in [([("a", 1), ("b", 2)], "b"), ([("x", 10)], "x"),
                       ([("cat", 3), ("dog", 4)], "cat"), ([("m", 5), ("n", 6)], "n"),
                       ([("red", 1), ("blue", 2)], "red"), ([("k", 9)], "k"),
                       ([("sun", 1), ("moon", 2)], "moon"), ([("p", 7), ("q", 8)], "p")]:
        init = ", ".join(f'["{k}"] = {v}' for k, v in pairs)
        s.out("out-dict-generic", f'var map = new Dictionary<string, int> {{ {init} }};\nConsole.WriteLine(map["{key}"] + map.Count);',
              dict(pairs)[key] + len(pairs),
              nd(dict(pairs)[key] + len(pairs), dict(pairs)[key], len(pairs)),
              "Dictionary<string, int> is strongly typed: values come back as int, no cast needed.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-type-infer", f"var list = new List<int> {{ {a}, {b} }}; What is the type of list[0] + list[1]?",
             "int", sd("int", "object", "var", "long"),
             "List<int> elements are int, so the sum is int without unboxing.")
    s.facts("facts-a", [
        ("What does where T : class constrain?", "T must be a reference type",
         ["T must have a class keyword", "T is a class name", "T cannot be null ever"],
         "class constraint allows null comparisons and reference semantics."),
        ("What does where T : new() require?", "A public parameterless constructor",
         ["T is newly created", "T has a factory", "T is a struct"],
         "new() lets generic code write new T()."),
        ("Why prefer List<int> over ArrayList?",
         "Type safety and no boxing of value types",
         ["ArrayList is faster", "List is sorted", "ArrayList is obsolete syntax"],
         "Generics avoid casts and boxing overhead."),
        ("What is covariance in IEnumerable<out T>?",
         "IEnumerable<string> can be used where IEnumerable<object> is expected",
         ["Lists convert freely", "T can change at runtime", "Arrays are covariant safely for writes"],
         "out marks T as only produced, enabling safe covariance."),
        ("What does Repository<T> where T : class from the lesson imply?",
         "Only reference types can be stored",
         ["T must be a repository", "T is always a class named T", "Items cannot be null-checked"],
         "The constraint restricts type arguments."),
    ])
    s.facts("facts-b", [
        ("What is boxing?", "Wrapping a value type in an object on the heap",
         ["Packing a list", "Casting to string", "Generic instantiation"],
         "Boxing costs allocation; generics avoid it."),
        ("Can a generic method infer T from arguments?", "Yes, usually without explicit <T>",
         ["Never", "Only for strings", "Only with var"],
         "Max(3, 9) infers T = int."),
        ("What does IComparable<T> provide?", "CompareTo for ordering values of T",
         ["Equality only", "Hashing", "Serialization"],
         "Constraints expose the interface members to generic code."),
        ("What is a tuple type (int, string)?",
         "A lightweight value type grouping an int and a string",
         ["A class with two fields always", "An array", "A dictionary"],
         "ValueTuple underlies tuple syntax."),
        ("Nullable<int> is written as…", "int?",
         ["int!", "Nullable int", "int~"], "int? is shorthand for Nullable<int>."),
    ])
    s.scenarios("scenarios", [
        ("A repository should work for any entity type with an Id. Design?",
         "Repository<T> where T : IEntity (constraint on the interface)",
         ["Repository of object with casts", "Copy the class per entity", "Use dynamic"],
         "Constraints give type-safe access to Id."),
        ("Storing mixed types in one collection for a report. Options?",
         "A common interface/base type, or object with pattern matching",
         ["List<int> with casts", "ArrayList always best", "Separate lists merged by index"],
         "Polymorphism beats untyped collections."),
        ("A generic cache must create missing values. Constraint?",
         "where T : new() or pass a Func<T> factory",
         ["where T : class only", "No constraint needed for new T()", "where T : struct"],
         "new() guarantees a parameterless constructor."),
        ("Performance-sensitive code stores millions of ints. Collection?",
         "List<int> (no boxing)", ["ArrayList", "List<object>", "Hashtable"],
         "Generic value-type storage avoids per-item allocation."),
        ("API returns a read-only sequence of strings; callers want IEnumerable<object>. Works because…",
         "IEnumerable<out T> is covariant",
         ["Lists are covariant", "object converts to string", "var inference"],
         "Producer-only interfaces can be covariant."),
    ])
    s.truths([
        ("Generics are checked at compile time.", True,
         "Type errors surface before runtime."),
        ("List<string> can hold an int via implicit conversion.", False,
         "The element type is fixed to string."),
        ("default(int) is 0.", True, "Value types default to zeroed memory."),
        ("where T : struct allows int and DateTime.", True,
         "Both are value types."),
        ("Generic code can call any method on T without constraints.", False,
         "Only object methods, unless constrained."),
        ("Stack<T> and Queue<T> are generic collections.", True,
         "Both are in System.Collections.Generic."),
    ])
    s.bugs([
        ("Why does this not compile?",
         "var list = new List<int>();\nlist.Add(\"hello\");",
         "List<int> only accepts int; the string argument is a type error",
         ["Add needs an index", "list must be var[]", "hello needs cast to object"],
         "That compile-time safety is the point of generics."),
        ("What is wrong here?",
         "T Create<T>() { return new T(); }",
         "Without where T : new(), the compiler cannot guarantee a parameterless constructor",
         ["T must be class", "return needs cast", "Create must be static"],
         "Add the new() constraint."),
        ("Why the runtime cast failure?",
         "ArrayList list = new ArrayList { 1, \"two\" };\nint n = (int)list[1];",
         "ArrayList stores objects; element 1 is a string, so the cast throws",
         ["list[1] is int", "ArrayList sorts types", "Cast needs var"],
         "Use List<int> for compile-time safety."),
        ("What does this constraint prevent?",
         "class Repo<T> where T : class { }\nvar r = new Repo<int>();",
         "int is a value type, violating the class constraint",
         ["Repo needs a constructor", "int is not a type", "var cannot infer"],
         "Use a reference type or relax the constraint."),
        ("Why is this comparison problematic?",
         "bool Same<T>(T a, T b) { return a == b; }",
         "Unconstrained T has no == operator; use EqualityComparer<T>.Default.Equals(a, b)",
         ["T must be int", "== needs parentheses", "Same must return object"],
         "Constraints or comparers provide equality."),
        ("What is the boxing cost here?",
         "object o = 42;\nint n = (int)o;",
         "The int is boxed to heap object, then unboxed; generics avoid this",
         ["42 becomes string", "o is null", "Cast fails"],
         "Prefer generic storage for value types."),
    ])
    s.flush()


# ---------------------------------------------------------------- L10 nullable
def l10(bank, lid, idx):
    s = Les(bank, lid, idx, ["?? supplies a fallback for null.",
                             "?. short-circuits to null instead of throwing.",
                             "Nullable value types track HasValue."])
    for name, fallback in [(None, "Guest"), ("Mina", "Guest"), (None, "Anonymous"),
                           ("Ali", "Guest"), ("Sara", "Visitor"), (None, "Stranger"),
                           ("Omar", "Guest"), ("Lina", "Member")]:
        decl = "string? nickname = null;" if name is None else f'string? nickname = "{name}";'
        v = name or fallback
        s.out("out-coalesce", f'{decl}\nstring display = nickname ?? "{fallback}";\nConsole.WriteLine(display);',
              v, sd(v, fallback if name else "null", "nickname", ""),
              "?? yields the left value when non-null, otherwise the fallback.")
    for name, fallback in [(None, "Guest"), ("  Mina  ", "Guest"), ("Ali", "Guest"),
                           (None, "Anonymous"), ("  Sara", "Guest"), ("Omar  ", "Guest"),
                           (None, "Visitor"), ("Lina", "Guest")]:
        decl = "string? nickname = null;" if name is None else f'string? nickname = "{name}";'
        v = name.strip() if name else fallback
        s.out("out-null-conditional", f'{decl}\nConsole.WriteLine(nickname?.Trim() ?? "{fallback}");',
              v, sd(v, fallback if name else "null", name or "", ""),
              "?. returns null instead of throwing when nickname is null; ?? then supplies Guest.")
    for val, var in [(None, "score"), (5, "score"), (0, "points"), (None, "points"),
                     (42, "score"), (7, "level"), (None, "level"), (100, "score")]:
        decl = f"int? {var} = null;" if val is None else f"int? {var} = {val};"
        v = f"{val is not None} {val if val is not None else 0}"
        s.out("out-hasvalue", f'{decl}\nConsole.WriteLine($"{{{var}.HasValue}} {{{var}.GetValueOrDefault()}}");',
              v, sd(v, f"{val is None} {val or 0}", "True 0" if val is None else "False 0", ""),
              "HasValue reports presence; GetValueOrDefault returns the value or 0.")
    for a, b in [(None, 1), (5, 1), (None, 10), (3, 4), (0, 5), (None, 0), (7, 7), (100, 1)]:
        decl = "int? n = null;" if a is None else f"int? n = {a};"
        v = "null" if a is None else str(a + b)
        s.out("out-nullable-arith", f'{decl}\nint? result = n + {b};\nConsole.WriteLine(result?.ToString() ?? "null");',
              v, sd(v, str(b) if a is None else "null", "0", ""),
              "Arithmetic with a null nullable yields null (lifted operators).")
    for val, fallback in [(None, 10), (5, 10), (None, 0), (42, 1),
                          (None, 99), (7, 7), (None, -1), (3, 3)]:
        decl = "int? n = null;" if val is None else f"int? n = {val};"
        v = val if val is not None else fallback
        s.out("out-getvalueordefault", f"{decl}\nConsole.WriteLine(n.GetValueOrDefault({fallback}));",
              v, nd(v, fallback if val is not None else 0, 0),
              "GetValueOrDefault(x) returns the value if present, else x.")
    for name, fallback in [(None, "Anonymous"), ("Mina", "Anonymous"), (None, "Guest"),
                           ("Ali", "Anonymous"), (None, "Visitor"), ("Sara", "Anonymous"),
                           ("Omar", "Guest"), (None, "Member")]:
        decl = "string? name = null;" if name is None else f'string? name = "{name}";'
        v = name or fallback
        s.out("out-coalesce-assign", f'{decl}\nname ??= "{fallback}";\nConsole.WriteLine(name);',
              v, sd(v, fallback if name else "null", "name", ""),
              "??= assigns only when the left side is null.")
    for a, b in [(None, None), (5, None), (None, 7), (3, 4),
                 (None, 0), (9, None), (1, 2), (None, 42)]:
        da = "int? a = null;" if a is None else f"int? a = {a};"
        db = "int? b = null;" if b is None else f"int? b = {b};"
        v = a if a is not None else (b if b is not None else -1)
        s.mc("mc-coalesce-chain", f"{da} {db} What does a ?? b ?? -1 evaluate to?",
             v, nd(v, -1 if v != -1 else 0, 0),
             "?? chains left to right, taking the first non-null value.")
    s.facts("facts-a", [
        ("What does string? mean with nullable reference types enabled?",
         "The variable may hold null; the compiler warns on possible null dereference",
         ["A Nullable<string> struct", "An optional parameter", "A string that is always null"],
         "Annotations guide flow analysis; runtime type is still string."),
        ("What does the null-forgiving operator ! do?",
         "Suppresses the compiler's null warning: name!.Length",
         ["Throws if null at runtime", "Converts null to empty", "Makes the variable const"],
         "It is a compile-time assertion only."),
        ("int? is shorthand for…", "Nullable<int>",
         ["Optional<int>", "int with default", "object"],
         "Nullable<T> wraps value types."),
        ("What does n.Value do when n is null?", "Throws InvalidOperationException",
         ["Returns 0", "Returns null", "Returns default"],
         "Check HasValue or use GetValueOrDefault."),
        ("Which operator chains safely through nulls?", "?. (null-conditional)",
         ["?? only", "!. ", "=>"],
         "a?.b?.c yields null if any link is null."),
    ])
    s.facts("facts-b", [
        ("What does ??= do?", "Assigns the right side only if the left is null",
         ["Always assigns", "Compares for null", "Throws if null"],
         "Null-coalescing assignment."),
        ("Comparing int? values with == when both null gives…", "True",
         ["False", "null", "Exception"], "Nullable equality treats null == null as true."),
        ("What does `is not null` pattern do?",
         "Tests non-null and enables flow analysis narrowing",
         ["Assigns a value", "Throws if null", "Converts to bool field"],
         "Preferred over != null in pattern contexts."),
        ("Why enable nullable reference types?",
         "Compiler warnings catch likely NullReferenceExceptions early",
         ["Runtime becomes faster", "Null disappears", "Strings become value types"],
         "It is a static-analysis feature."),
        ("What does ArgumentNullException.ThrowIfNull(x) do?",
         "Throws ArgumentNullException when x is null, naming the parameter",
         ["Returns x or default", "Logs a warning", "Sets x to new"],
         "A concise guard for public APIs."),
    ])
    s.scenarios("scenarios", [
        ("Optional nickname with a display fallback. Idiom?",
         "nickname ?? \"Guest\"", ["nickname.ToString()", "nickname! ", "nickname == null ? null : nickname"],
         "?? expresses fallback directly."),
        ("Deep property chain that may be null in the middle. Safe access?",
         "order?.Customer?.Address?.City ?? \"Unknown\"",
         ["order.Customer.Address.City with try/catch", "order!.Customer!.City", "Nested ifs only"],
         "?. short-circuits the whole chain."),
        ("A database column may be NULL for an int. Model as?",
         "int? so absence is explicit", ["int with -1 sentinel", "string", "double"],
         "Nullable types model missing values honestly."),
        ("Public API must reject null arguments. Guard?",
         "ArgumentNullException.ThrowIfNull(arg) at entry",
         ["Assume non-null", "Return null silently", "Catch NullReferenceException"],
         "Fail fast with a clear exception."),
        ("Compiler warns possible null dereference after a check. Fix properly?",
         "Restructure so flow analysis sees the check, or use ?. / ??",
         ["Sprinkle ! everywhere", "Disable warnings globally", "Wrap in try/catch"],
         "Suppress only when you truly know better than the analysis."),
    ])
    s.truths([
        ("null + 1 for int? yields null.", True, "Lifted operators propagate null."),
        ("?. throws when the left side is null.", False,
         "It yields null instead of throwing."),
        ("string? and string are different runtime types.", False,
         "Annotations differ; runtime type is the same."),
        ("?? evaluates its right side only when needed.", True,
         "It short-circuits like ||."),
        ("int? can hold every int value plus null.", True,
         "That is Nullable<int>."),
        ("The ! operator checks null at runtime.", False,
         "It only silences the compiler."),
    ])
    s.bugs([
        ("Why the NullReferenceException?",
         "string? name = GetName();\nConsole.WriteLine(name.Length);",
         "name may be null; use name?.Length ?? 0 or check first",
         ["Length is a method", "GetName must return var", "name needs ! always"],
         "Nullable annotations warn about exactly this."),
        ("What is wrong here?",
         "int? score = null;\nConsole.WriteLine(score.Value);",
         ".Value on null throws InvalidOperationException",
         ["Value returns 0", "score must be int", "WriteLine cannot print Value"],
         "Use GetValueOrDefault or check HasValue."),
        ("Why does the fallback never apply?",
         "string display = nickname ?? \"Guest\";\n// nickname is \"\" (empty)",
         "?? only reacts to null, not empty string; check IsNullOrWhiteSpace",
         ["Guest needs interpolation", "nickname must be var", "?? is for ints"],
         "Empty and null are different states."),
        ("What is the bug in this chain?",
         "var city = order.Customer?.Address.City;",
         "If Address is null, .City still throws; every link needs ?.",
         ["order must be var", "City is a method", "?. cannot chain"],
         "Write order?.Customer?.Address?.City."),
        ("Why is this suppression risky?",
         "string name = GetName()!;\nConsole.WriteLine(name.Length);",
         "! silences the warning without any runtime check; if GetName returns null it still crashes",
         ["! throws on null", "name becomes const", "Length is wrong"],
         "Handle null explicitly instead of asserting it away."),
        ("What goes wrong with this default?",
         "int? count = null;\nint total = count ?? 0 + 5;",
         "Precedence: ?? binds looser than +, so it is count ?? (0 + 5) = 5, not (count ?? 0) + 5",
         ["count must be int", "?? cannot mix with +", "total is null"],
         "Parenthesize to make intent explicit."),
    ])
    s.flush()


# ---------------------------------------------------------------- L11 records/patterns
def l11(bank, lid, idx):
    s = Les(bank, lid, idx, ["Records have value equality.",
                             "with creates a modified copy.",
                             "Patterns match shape, type, and values."])
    for name, age, age2 in [("Ali", 25, 25), ("Sara", 30, 31), ("Mina", 22, 22),
                            ("Omar", 40, 41), ("Lina", 28, 28), ("Karim", 35, 36),
                            ("Nour", 19, 19), ("Hana", 33, 34)]:
        v = str(age == age2)
        s.out("out-record-equality", "public record User(string Name, int Age);\n"
              f'var u1 = new User("{name}", {age});\nvar u2 = new User("{name}", {age2});\nConsole.WriteLine(u1 == u2);',
              v, sd(v, str(age != age2), "null", ""),
              "Records compare by value: equal when all properties are equal.")
    for name, age, newage in [("Ali", 25, 26), ("Sara", 30, 31), ("Mina", 22, 23),
                              ("Omar", 40, 50), ("Lina", 28, 29), ("Karim", 35, 35),
                              ("Nour", 19, 20), ("Hana", 33, 44)]:
        s.out("out-with", "public record User(string Name, int Age);\n"
              f'var u1 = new User("{name}", {age});\nvar u2 = u1 with {{ Age = {newage} }};\nConsole.WriteLine($"{{u1.Age}} {{u2.Age}}");',
              f"{age} {newage}", sd(f"{age} {newage}", f"{newage} {newage}",
                                    f"{newage} {age}", ""),
              "with copies the record and changes listed properties; the original is untouched.")
    for name, age in [("Ali", 25), ("Sara", 30), ("Mina", 22), ("Omar", 40),
                      ("Lina", 28), ("Karim", 35), ("Nour", 19), ("Hana", 33)]:
        v = f"User {{ Name = {name}, Age = {age} }}"
        s.out("out-record-tostring", "public record User(string Name, int Age);\n"
              f'var u = new User("{name}", {age});\nConsole.WriteLine(u);',
              v, sd(v, "User", f"{name} {age}", ""),
              "Records generate a ToString showing type and property values.")
    for age in [10, 17, 18, 25, 65, 70, 13, 45]:
        v = "Child" if age < 13 else "Teen" if age < 18 else "Adult" if age < 65 else "Senior"
        s.out("out-switch-pattern", f'int age = {age};\nstring tier = age switch {{\n  < 13 => "Child",\n  < 18 => "Teen",\n  < 65 => "Adult",\n  _ => "Senior"\n}};\nConsole.WriteLine(tier);',
              v, sd(v, "Adult" if v != "Adult" else "Teen", "tier", ""),
              "Relational patterns are tried in order; first match wins.")
    for name, age in [("Ali", 25), ("Sara", 17), ("Mina", 30), ("Omar", 12),
                      ("Lina", 44), ("Karim", 18), ("Nour", 9), ("Hana", 61)]:
        v = "adult" if age >= 18 else "minor"
        s.out("out-property-pattern", "public record User(string Name, int Age);\n"
              f'var u = new User("{name}", {age});\nConsole.WriteLine(u is {{ Age: >= 18 }} ? "adult" : "minor");',
              v, sd(v, "minor" if v == "adult" else "adult", "True", ""),
              "Property patterns test member values inside is expressions.")
    for kind, msg in [("Email", "hi"), ("Sms", "yo"), ("Email", "report"),
                      ("Sms", "code"), ("Email", "invoice"), ("Sms", "reminder"),
                      ("Email", "alert"), ("Sms", "update")]:
        s.out("out-interface", "public interface INotifier { void Send(string msg); }\n"
              "public class EmailNotifier : INotifier {\n  public void Send(string msg) => Console.WriteLine($\"Email: {msg}\");\n}\n"
              "public class SmsNotifier : INotifier {\n  public void Send(string msg) => Console.WriteLine($\"Sms: {msg}\");\n}\n"
              f'INotifier notifier = new {kind}Notifier();\nnotifier.Send("{msg}");',
              f"{kind}: {msg}", sd(f"{kind}: {msg}", f"INotifier: {msg}", msg, ""),
              "Calls through the interface dispatch to the implementing class.")
    for score in [95, 85, 75, 65, 50, 100, 90, 59]:
        v = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"
        s.mc("mc-pattern", f"What does {score} switch {{ >= 90 => \"A\", >= 80 => \"B\", >= 70 => \"C\", >= 60 => \"D\", _ => \"F\" }} evaluate to?",
             v, sd(v, "A" if v != "A" else "F", "error", ""),
             "Arms match in order with relational patterns.")
    s.facts("facts-a", [
        ("Positional record properties are…", "Init-only by default (immutable)",
         ["Settable freely", "Private", "Static"],
         "record User(string Name) creates init-only properties."),
        ("What does record struct differ in?", "It is a value type with value equality",
         ["It cannot have properties", "It is always mutable", "It has no ToString"],
         "record struct gives value semantics plus record features."),
        ("What is a positional pattern?",
         "Matching deconstructed values, e.g. (0, 0) or Point(1, 2)",
         ["Indexing an array", "A regex", "A switch label"],
         "Positional patterns use Deconstruct."),
        ("Interfaces can contain… (C# 8+)",
         "Default method implementations",
         ["Instance fields", "Constructors with state", "Private data"],
         "Default interface methods provide shared behavior."),
        ("What does `is string s` do?",
         "Tests type and assigns s when it matches",
         ["Converts to string", "Declares a field", "Compares strings"],
         "Type patterns combine test and cast."),
    ])
    s.facts("facts-b", [
        ("Records generate which members automatically?",
         "Equals, GetHashCode, ToString, Deconstruct, and copy support for with",
         ["Only a constructor", "Serialization", "Comparison operators always"],
         "The compiler synthesizes value-semantics members."),
        ("What is a list pattern (C# 11)?",
         "Matching sequence shape, e.g. [1, 2, ..] ",
         ["A LINQ query", "An array initializer", "A switch on Length only"],
         "List patterns match elements and slices."),
        ("Can a class implement multiple interfaces?", "Yes",
         ["No, only one", "Only two", "Only if abstract"],
         "Multiple interface implementation is standard."),
        ("What does sealed do on a class?", "Prevents inheritance",
         ["Makes it static", "Makes members private", "Prevents instantiation"],
         "sealed classes cannot be base classes."),
        ("Abstract class vs interface?",
         "Abstract class can hold state/constructors; interface defines a contract (with defaults)",
         ["They are identical", "Interfaces hold fields", "Abstract classes cannot have methods"],
         "Choose interface for capability, abstract class for shared base implementation."),
    ])
    s.scenarios("scenarios", [
        ("Immutable DTO with value equality for an API. Use?",
         "A positional record", ["A class with public setters", "A tuple everywhere", "A dictionary"],
         "Records give immutability, equality, and ToString for free."),
        ("Classifying shapes by type and size in one expression. Use?",
         "Switch expression with type/property patterns",
         ["Nested ifs with casts", "String type names", "Reflection"],
         "Patterns combine tests and extraction safely."),
        ("Swappable notification channels. Design?",
         "INotifier interface with Email/Sms implementations",
         ["A switch on channel string everywhere", "Static methods per channel", "Inheritance from a Notifier class with state"],
         "Interface polymorphism localizes channel behavior."),
        ("Updating one field of an immutable config. Use?",
         "config with { Timeout = 30 }", ["Mutate the property", "Clone via serialization", "New object copying every field manually"],
         "with expresses copy-and-modify concisely."),
        ("Two value objects with same data must be equal in a HashSet. Use?",
         "Record (value equality + hash) or override Equals/GetHashCode",
         ["Plain class default equality", "Compare references", "Sort the set"],
         "HashSet relies on Equals/GetHashCode consistency."),
    ])
    s.truths([
        ("Records compare by value with ==.", True,
         "Equality is synthesized from properties."),
        ("with mutates the original record.", False,
         "It creates a copy."),
        ("A class can implement several interfaces.", True,
         "Multiple interface implementation is allowed."),
        ("Property patterns can nest relational patterns.", True,
         "{ Age: >= 18 } combines both."),
        ("Interfaces can be instantiated directly.", False,
         "Only implementing classes can."),
        ("Record ToString shows property values.", True,
         "Synthesized ToString prints members."),
    ])
    s.bugs([
        ("Why are these not equal?",
         "public class User { public string Name; }\nvar a = new User { Name = \"Ali\" };\nvar b = new User { Name = \"Ali\" };\nConsole.WriteLine(a == b);",
         "Classes compare by reference by default; use a record for value equality",
         ["Name must be property", "== needs Equals call", "User must be static"],
         "Records synthesize value equality."),
        ("What is wrong here?",
         "public record User(string Name, int Age);\nvar u = new User(\"Ali\", 25);\nu.Age = 26;",
         "Positional record properties are init-only; use with to copy-and-change",
         ["Age is private", "Records cannot hold ints", "u must be var"],
         "var u2 = u with { Age = 26 };"),
        ("Why does this pattern never match?",
         "object o = \"text\";\nif (o is int n) Use(n);\nelse if (o is string s) Use(s);",
         "It does match the string arm; the int arm simply fails first, which is fine",
         ["o is always int", "Patterns need switch", "s is unassigned"],
         "Type patterns test in order without throwing."),
        ("What is the interface mistake?",
         "public interface INotifier { void Send(string msg); }\npublic class Email : INotifier {\n  void Send(string msg) { }\n}",
         "Interface implementations must be public (unless explicit)",
         ["Send needs return value", "Email must be record", "msg must be var"],
         "Add public, or implement explicitly as INotifier.Send."),
        ("Why does the switch warn?",
         "string tier = age switch { < 13 => \"Child\", < 18 => \"Teen\" };",
         "Not exhaustive: ages >= 18 match no arm; add _ arm",
         ["Relational patterns need parentheses", "age must be var", "Switch needs break"],
         "Add _ => \"Adult\" for completeness."),
        ("What is wrong with this equality override?",
         "public override bool Equals(object obj) => obj is User u && Name == u.Name;\n// GetHashCode not overridden",
         "Equals without matching GetHashCode breaks HashSet/Dictionary behavior",
         ["Equals must be static", "obj must be var", "Name comparison is wrong"],
         "Override both consistently, or use a record."),
    ])
    s.flush()


# ---------------------------------------------------------------- L12 delegates
def l12(bank, lid, idx):
    s = Les(bank, lid, idx, ["Func returns a value; Action returns void.",
                             "Lambdas capture variables, not values.",
                             "Events restrict who can invoke."])
    for a, b in [(3, 4), (10, 5), (7, 8), (1, 1), (12, 3), (9, 9), (6, 7), (20, 2)]:
        s.out("out-func", f"Func<int, int, int> add = (x, y) => x + y;\nConsole.WriteLine(add({a}, {b}));",
              a + b, nd(a + b, a * b, a - b),
              "Func<int, int, int> takes two ints and returns an int.")
    for name, level in [("Ada", 5), ("Alan", 3), ("Grace", 9), ("Edsger", 1),
                        ("Barbara", 7), ("Donald", 4), ("Margaret", 10), ("Dennis", 2)]:
        s.out("out-action", f'Action<string> log = msg => Console.WriteLine($"[INFO] {{msg}}");\nlog("{name} level {level}");',
              f"[INFO] {name} level {level}",
              sd(f"[INFO] {name} level {level}", f"{name} level {level}", "[INFO]", ""),
              "Action<string> is a delegate for void methods taking a string.")
    for a, b in [(1, 2), (10, 20), (5, 5), (7, 3), (100, 1), (8, 8), (4, 9), (6, 6)]:
        s.out("out-multicast", "Action<int> handlers = x => Console.Write($\"A{x} \");\n"
              "handlers += x => Console.Write($\"B{x}\");\n"
              f"handlers({a});",
              f"A{a} B{a}", sd(f"A{a} B{a}", f"B{a} A{a}", f"A{a}", f"A{a}B{a}"),
              "Multicast delegates invoke subscribers in subscription order.")
    for vals, cut in [([1, 2, 3, 4], 2), ([5, 6, 7], 6), ([10, 20], 15),
                      ([2, 4, 6, 8], 4), ([9, 9, 9], 9), ([1, 3, 5], 3),
                      ([7, 14, 21], 14), ([100], 50)]:
        v = next((x for x in vals if x > cut), 0)
        s.out("out-predicate-find", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              f"Console.WriteLine(nums.Find(n => n > {cut}));",
              v, nd(v, vals[0], len(vals)),
              f"Find returns the first element matching the predicate, or default 0.")
    for start, step in [(0, 1), (10, 5), (5, 2), (100, 10), (1, 1), (7, 3), (20, 4), (3, 3)]:
        s.out("out-closure", f"int count = {start};\nAction inc = () => count += {step};\ninc();\ninc();\nConsole.WriteLine(count);",
              start + 2 * step, nd(start + 2 * step, start + step, start),
              "The lambda captures the variable count itself, so both calls accumulate.")
    for n in [1, 2, 3, 4, 5, 6, 7, 8]:
        subs = "\n".join(f"handlers += () => {{ }};" for _ in range(n - 1))
        code = "Action handlers = () => { };\n" + (subs + "\n" if subs else "") + \
               "Console.WriteLine(handlers.GetInvocationList().Length);"
        s.out("out-invocation-list", code, n, nd(n, n - 1, 1),
              f"Each += adds a subscriber; the invocation list has {n} entries.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-lambda", f"Func<int, int> f = x => x * {a} + {b}; What is f({b})?",
             a * b + b, nd(a * b + b, a + b, a * b),
             f"Substitute x = {b}: {b} * {a} + {b}.")
    s.facts("facts-a", [
        ("Func<int, string> means…", "Takes an int, returns a string",
         ["Takes a string, returns int", "Returns both", "Void with two parameters"],
         "The last type argument is the return type."),
        ("What is Predicate<T>?", "A delegate returning bool for a T",
         ["A LINQ query", "An event", "A generic class"],
         "Predicate<T> is Func<T, bool> by another name."),
        ("Events differ from public delegate fields because…",
         "Only the declaring class can invoke or clear an event",
         ["Events are faster", "Events cannot have subscribers", "Events return values"],
         "Events encapsulate the invocation list."),
        ("What does -= do on a delegate?", "Removes a subscriber from the invocation list",
         ["Subtracts return values", "Deletes the delegate type", "Unsubscribes all"],
         "Multicast delegates support add/remove."),
        ("A lambda with no parameters is written…", "() => expression",
         ["=> expression", "x => expression always", "void => expression"],
         "Empty parentheses denote zero parameters."),
    ])
    s.facts("facts-b", [
        ("Captured variables in lambdas are…",
         "Shared with the enclosing scope; changes are visible both ways",
         ["Copied at capture time", "Frozen const", "Static"],
         "Closures capture variables, not snapshots."),
        ("foreach loop variable capture (C# 5+)…",
         "Each iteration gets its own variable, so closures capture per-item values",
         ["All closures share the final value", "Capture is forbidden", "Only first iteration captures"],
         "This fixed the classic pre-C#5 gotcha; for loops still share."),
        ("What is a method group conversion?",
         "Using a method name where a delegate is expected, e.g. list.ForEach(Console.WriteLine)",
         ["Grouping methods in a class", "Overload resolution", "A lambda with braces"],
         "The compiler wraps the method as a delegate."),
        ("Event handler signature convention is…",
         "void Handler(object sender, EventArgs e)",
         ["bool Handler()", "void Handler(string)", "int Handler(object)"],
         "Sender plus event args is the .NET pattern."),
        ("What does Invoke do on a delegate?", "Calls the subscribed methods",
         ["Subscribes", "Clears subscribers", "Returns the count"],
         "d.Invoke(args) equals d(args)."),
    ])
    s.scenarios("scenarios", [
        ("A button click should notify subscribers without exposing invocation. Use?",
         "An event", ["A public delegate field", "A public list of Actions", "A static method"],
         "Events let outsiders subscribe but not invoke/clear."),
        ("Sorting with caller-supplied comparison. Parameter type?",
         "Comparison<T> or IComparer<T>", ["Func<bool>", "Action<T>", "object"],
         "Comparison delegates plug ordering logic in."),
        ("Long-lived publisher, short-lived subscriber: leak risk. Mitigation?",
         "Unsubscribe (-=) when done, or weak event patterns",
         ["Subscribe twice", "Make subscriber static", "Ignore it"],
         "Event subscriptions keep subscribers alive."),
        ("Transforming each element with caller logic. Accept…",
         "Func<T, TResult>", ["Action<T>", "Predicate<T>", "EventHandler"],
         "Func models input-to-output transformation."),
        ("Filtering with caller criteria. Accept…",
         "Predicate<T> / Func<T, bool>", ["Action<T>", "Func<T>", "Comparison<T>"],
         "Predicates decide keep/drop per element."),
    ])
    s.truths([
        ("Action<int> returns void.", True, "Action delegates have no return value."),
        ("Delegates can hold multiple subscribers.", True,
         "Multicast invocation lists."),
        ("Lambdas capture variable values as snapshots.", False,
         "They capture the variables themselves."),
        ("Events can be invoked from outside the declaring class.", False,
         "Only subscribe/unsubscribe is public."),
        ("Func<int> takes no parameters and returns int.", True,
         "Single type argument is the return type."),
        ("Unsubscribing requires the same delegate instance/method.", True,
         "-= removes a matching entry."),
    ])
    s.bugs([
        ("Why do all closures print the same final value?",
         "var actions = new List<Action>();\nfor (int i = 0; i < 3; i++)\n  actions.Add(() => Console.WriteLine(i));",
         "The for variable i is shared; all closures see its final value 3",
         ["Lambdas copy i", "List cannot hold Action", "i is const"],
         "Copy i to a local inside the loop, or use foreach."),
        ("What is the leak?",
         "publisher.Changed += OnChanged;\n// subscriber never unsubscribes",
         "The publisher keeps the subscriber alive via the event reference",
         ["Events copy subscribers", "OnChanged must be static", "Changed is a field"],
         "Unsubscribe in Dispose or use weak events."),
        ("Why does this not compile?",
         "Func<int, int> f = x => Console.WriteLine(x);",
         "The lambda body returns void but Func requires an int return",
         ["x needs a type", "Func cannot take int", "WriteLine needs braces"],
         "Use Action<int> or return a value."),
        ("What happens invoking this?",
         "Action handlers = null;\nhandlers();",
         "NullReferenceException; check handlers?.Invoke()",
         ["Nothing", "It subscribes", "Compile error"],
         "Events/delegates start null until subscribed."),
        ("Why does -= fail to remove the handler?",
         "button.Click += (s, e) => Save();\nbutton.Click -= (s, e) => Save();",
         "Each lambda is a different delegate instance; keep a named method or stored delegate",
         ["-= is invalid on events", "Save must be static", "Click is a field"],
         "Unsubscribe with the same method group."),
        ("What is wrong with this event declaration?",
         "public Action Changed;\n// other classes invoke obj.Changed() and set obj.Changed = null",
         "A public delegate field lets anyone invoke/clear; declare an event",
         ["Action needs parameters", "Changed must be static", "Fields cannot be delegates"],
         "public event Action Changed; restricts access."),
    ])
    s.flush()


# ---------------------------------------------------------------- L13 async
def l13(bank, lid, idx):
    s = Les(bank, lid, idx, ["await yields without blocking the thread.",
                             "Async methods run synchronously until the first incomplete await.",
                             "Never block on .Result/.Wait in UI or ASP.NET contexts."])
    for val in ["Done", "Ready", "Loaded", "OK", "Result", "Data", "Value", "Complete"]:
        s.out("out-await-fromresult", f'async Task<string> FetchAsync() {{\n  await Task.Delay(1);\n  return "{val}";\n}}\nConsole.WriteLine(await FetchAsync());',
              val, sd(val, "Task<string>", "", "System.Threading.Tasks.Task"),
              "await unwraps the Task<string> to its string result.")
    for a, b in [(1, 2), (10, 20), (5, 5), (7, 8), (100, 1), (3, 4), (9, 9), (6, 7)]:
        s.out("out-whenall", f"var t1 = Task.FromResult({a});\nvar t2 = Task.FromResult({b});\nint[] results = await Task.WhenAll(t1, t2);\nConsole.WriteLine($\"{{results[0]}} {{results[1]}}\");",
              f"{a} {b}", sd(f"{a} {b}", f"{b} {a}", str(a + b), ""),
              "WhenAll preserves input order in the results array.")
    for a, b in [(3, 4), (10, 5), (7, 8), (1, 1), (12, 3), (9, 9), (6, 7), (20, 2)]:
        s.out("out-async-local", f"async Task<int> AddAsync(int x, int y) {{\n  await Task.Yield();\n  return x + y;\n}}\nConsole.WriteLine(await AddAsync({a}, {b}));",
              a + b, nd(a + b, a * b, a - b),
              "The async method returns Task<int>; await gives the sum.")
    for cancelled, var in [(True, "cts"), (False, "cts"), (True, "source"),
                           (False, "source"), (False, "tokenSource"), (True, "tokenSource"),
                           (False, "cancelSource"), (True, "cancelSource")]:
        action = f"{var}.Cancel();" if cancelled else "// not cancelled"
        v = str(cancelled)
        s.out("out-cancellation", f"using var {var} = new CancellationTokenSource();\n{action}\nConsole.WriteLine({var}.Token.IsCancellationRequested);",
              v, sd(v, str(not cancelled), "null", ""),
              "Cancel() flips IsCancellationRequested to True for the token.")
    for msg in ["Timeout", "Not found", "Denied", "Offline", "Bad input",
                "Missing", "Conflict", "Expired"]:
        s.out("out-await-throws", f'async Task<string> FailAsync() {{\n  await Task.Yield();\n  throw new InvalidOperationException("{msg}");\n}}\ntry {{\n  await FailAsync();\n}} catch (InvalidOperationException ex) {{\n  Console.WriteLine(ex.Message);\n}}',
              msg, sd(msg, "AggregateException", "InvalidOperationException", ""),
              "await rethrows the original exception, not an AggregateException wrapper.")
    for a, b in [(1, 2), (10, 20), (5, 5), (7, 8), (100, 1), (3, 4), (9, 9), (6, 7)]:
        s.out("out-sequential", f"async Task<int> GetAsync(int n) {{\n  await Task.Delay(1);\n  return n;\n}}\nint total = await GetAsync({a}) + await GetAsync({b});\nConsole.WriteLine(total);",
              a + b, nd(a + b, a * b, a),
              "Sequential awaits add both results; starting tasks before awaiting would parallelize.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-sync-part", f"async Task<int> WorkAsync() {{ Console.Write(\"A\"); await Task.Delay({a}); Console.Write(\"B\"); return {b}; }} var t = WorkAsync(); Console.Write(\"C\"); What prints first, in order, before B?",
             "AC", sd("AC", "CA", "ABC", "CAB"),
             "Async methods run synchronously until the first incomplete await, so A prints, then the caller continues with C.")
    s.facts("facts-a", [
        ("What does await do to the current thread?",
         "It suspends the method and frees the thread until the task completes",
         ["It blocks the thread", "It spawns a new thread always", "It sleeps"],
         "await is non-blocking suspension, unlike Wait/Result."),
        ("Async method naming convention?", "Suffix Async, e.g. FetchAsync",
         ["Prefix Async", "No convention", "Suffix Task"],
         "The Async suffix signals awaitability."),
        ("What does Task.WhenAll do?",
         "Returns a task completing when all given tasks complete, with results in order",
         ["Runs tasks sequentially", "Cancels all tasks", "Returns the first result"],
         "WhenAll is for concurrent fan-out."),
        ("What is async void appropriate for?",
         "Event handlers only",
         ["All async methods", "Library APIs", "Main methods"],
         "async void exceptions cannot be caught by callers."),
        ("What does ConfigureAwait(false) do?",
         "Avoids capturing the synchronization context for the continuation",
         ["Makes it synchronous", "Cancels on failure", "Runs on UI thread"],
         "Library code uses it to avoid deadlocks and context overhead."),
    ])
    s.facts("facts-b", [
        ("How do you cancel an async operation cooperatively?",
         "Pass a CancellationToken and check/throw when cancelled",
         ["Abort the thread", "Dispose the task", "Set a global flag only"],
         "Cancellation is cooperative via tokens."),
        ("Task.Run is for…", "Offloading CPU-bound work to the thread pool",
         ["Wrapping I/O to make it async", "Delaying", "UI updates"],
         "I/O-bound work should use true async APIs, not Task.Run."),
        ("What does ValueTask<T> optimize?",
         "Avoiding allocation when the result is often already available",
         ["Parallelism", "Cancellation", "Exception handling"],
         "ValueTask suits hot paths with synchronous completion."),
        ("Deadlock classic cause?",
         "Blocking on .Result while the continuation needs the blocked context",
         ["Too many awaits", "Using WhenAll", "Cancellation tokens"],
         "Async all the way avoids sync-over-async deadlocks."),
        ("What does Task.Delay do?", "Returns a task completing after the interval, without blocking a thread",
         ["Sleeps the thread", "Pauses the process", "Schedules a timer callback only"],
         "Delay is the async counterpart of Thread.Sleep."),
    ])
    s.scenarios("scenarios", [
        ("Fetching three URLs independently. Best pattern?",
         "Start all tasks, then await Task.WhenAll",
         ["Await each in sequence", "Task.Run each fetch", "Block with .Result"],
         "Concurrency without extra threads for I/O."),
        ("A library method awaits I/O. Add…",
         "ConfigureAwait(false) on awaits",
         ["async void", ".Wait()", "Thread.Sleep"],
         "Avoids capturing callers' contexts."),
        ("User cancels a long download. Design?",
         "CancellationToken passed through; observe and stop gracefully",
         ["Kill the thread", "Ignore cancellation", "Restart the app"],
         "Cooperative cancellation is the model."),
        ("CPU-heavy image processing in a UI app. Approach?",
         "Task.Run for the computation, await the result",
         ["Run on UI thread", "async void", "Thread.Sleep loops"],
         "Offload CPU work; keep UI responsive."),
        ("An async event handler throws. Consequence of async void?",
         "Exception goes to the synchronization context and may crash the app",
         ["Caller catches it", "It is logged automatically", "Task faults silently"],
         "Handle exceptions inside async void handlers."),
    ])
    s.truths([
        ("await blocks the current thread until completion.", False,
         "It suspends the method and releases the thread."),
        ("Async methods run synchronously until the first incomplete await.", True,
         "The synchronous prologue executes on the caller's thread."),
        ("Task.WhenAll results are in input order.", True,
         "Order is preserved regardless of completion order."),
        ("async void is fine for library APIs.", False,
         "Reserve it for event handlers."),
        ("Cancellation tokens force-stop running code.", False,
         "Code must observe the token cooperatively."),
        ("await unwraps Task<T> to T.", True,
         "That is its core job."),
    ])
    s.bugs([
        ("Why might this deadlock?",
         "var data = FetchAsync().Result; // in UI/ASP.NET sync context",
         "Blocking on Result while the continuation needs the blocked context",
         ["Result is always null", "FetchAsync must be void", "UI threads cannot await"],
         "Await instead of blocking: async all the way."),
        ("What is wrong with this signature?",
         "public async void SaveAsync() { await WriteAsync(); }",
         "async void hides exceptions and completion; return Task",
         ["void methods cannot await", "SaveAsync needs parameters", "async needs static"],
         "Only event handlers should be async void."),
        ("Why is this slower than necessary?",
         "var a = await FetchAAsync();\nvar b = await FetchBAsync(); // independent",
         "Sequential awaits serialize independent work; start both, then WhenAll",
         ["await is slow", "FetchB must be first", "Tasks cannot overlap"],
         "Fan out, then join."),
        ("What is the fire-and-forget risk?",
         "SaveAsync(); // not awaited",
         "Exceptions are unobserved and completion is unknown; the app may exit first",
         ["It blocks", "It throws immediately", "It runs twice"],
         "Await it, or explicitly handle the task."),
        ("Why does cancellation not stop this?",
         "async Task LoopAsync(CancellationToken ct) {\n  while (true) { await Task.Delay(100); }\n}",
         "The token is never checked; pass it to Delay or call ThrowIfCancellationRequested",
         ["Delay ignores tokens always", "ct must be static", "while(true) cannot cancel"],
         "Cooperative cancellation requires observation."),
        ("What is wrong with wrapping I/O in Task.Run?",
         "var text = await Task.Run(() => File.ReadAllText(path));",
         "It ties up a thread-pool thread for I/O; use File.ReadAllTextAsync",
         ["Task.Run cannot return string", "Files cannot be read async", "await needs ConfigureAwait"],
         "True async I/O frees threads entirely."),
    ])
    s.flush()


# ---------------------------------------------------------------- L14 xUnit
def l14(bank, lid, idx):
    s = Les(bank, lid, idx, ["Tests should be fast, isolated, deterministic.",
                             "Theory + InlineData runs one case per row.",
                             "Assert.Throws verifies exception behavior."])
    for a, b, expected in [(2, 3, 5), (4, 4, 9), (10, 1, 11), (7, 7, 14),
                           (5, 5, 10), (3, 9, 13), (8, 2, 10), (6, 6, 12)]:
        v = "pass" if a + b == expected else "fail"
        s.out("out-assert-equal", "void Check(int actual, int expected) =>\n"
              "  Console.WriteLine(actual == expected ? \"pass\" : \"fail\");\n"
              f"Check({a} + {b}, {expected});",
              v, sd(v, "fail" if v == "pass" else "pass", str(a + b), ""),
              f"Assert.Equal(expected, actual) passes when both are {expected}; here actual is {a + b}.")
    for a, b in [(0.1 + 0.2, 0.3), (1.0, 1.0), (2.5, 2.5000001), (3.14, 3.15),
                 (0.5, 0.5), (1.1, 1.1000001), (9.99, 9.98), (4.0, 4.0000001)]:
        v = "near" if abs(a - b) < 1e-6 else "far"
        s.out("out-assert-near", f"double a = {a!r}, b = {b!r};\n"
              "Console.WriteLine(Math.Abs(a - b) < 1e-6 ? \"near\" : \"far\");",
              v, sd(v, "far" if v == "near" else "near", "equal", ""),
              "Assert.Equal with precision/tolerance handles floating-point comparison.")
    for n in [0, 1, 5, 10, 3, 7, 100, 42]:
        s.out("out-assert-throws", "int Divide(int a, int b) => b == 0\n"
              "  ? throw new DivideByZeroException()\n  : a / b;\n"
              f"try {{ Console.WriteLine(Divide({n}, 0)); }}\ncatch (DivideByZeroException) {{ Console.WriteLine(\"threw\"); }}",
              "threw", sd("threw", "0", str(n), "crash"),
              "Assert.Throws<DivideByZeroException> verifies this behavior in a test.")
    for vals in [[3, 1, 2], [5, 4, 3], [1], [2, 2, 1], [9, 7, 8],
                 [4, 4, 4], [10, 1, 10], [6, 5]]:
        sv = sorted(vals)
        s.out("out-collection-equal", f"var v = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              "v.Sort();\nConsole.WriteLine(string.Join(\",\", v));",
              ",".join(map(str, sv)), sd(",".join(map(str, sv)),
                                         ",".join(map(str, vals)), str(sv[0]), ""),
              "Assert.Equal on collections compares element-by-element in order.")
    for text, sub in [("hello world", "world"), ("csharp", "sharp"),
                      ("testing", "test"), ("dotnet", "net"),
                      ("banana", "na"), ("program", "gram"),
                      ("learning", "earn"), ("quality", "lit")]:
        v = str(sub in text)
        s.out("out-assert-contains", f'Console.WriteLine("{text}".Contains("{sub}"));',
              v, sd(v, str(sub not in text), sub, ""),
              f"Assert.Contains(\"{sub}\", \"{text}\") passes because the substring is present.")
    for vals, cut in [([80, 90, 100], 80), ([50, 60, 70], 60), ([10, 20], 5),
                      ([95, 85, 75, 65], 70), ([100, 100], 100), ([30, 40, 50], 45),
                      ([7, 8, 9], 8), ([60, 60, 60], 60)]:
        passing = sum(1 for v in vals if v >= cut)
        s.out("out-assert-all",
              f"var scores = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              f"bool allPass = scores.All(s => s >= {cut});\n"
              f"Console.WriteLine($\"{{allPass}} {{scores.Count(s => s >= {cut})}}/{{scores.Count}}\");",
              f"{passing == len(vals)} {passing}/{len(vals)}",
              sd(f"{passing == len(vals)} {passing}/{len(vals)}",
                 f"{passing != len(vals)} {passing}/{len(vals)}",
                 f"True {len(vals)}/{len(vals)}", ""),
              f"Assert.All(scores, s => Assert.True(s >= {cut})) passes only if every element satisfies the check; here {passing} of {len(vals)} do.")
    for goal, correct, wrong in [
            ("verify two ints are equal", "Assert.Equal(expected, actual)",
             ["Assert.Same(expected, actual)", "Assert.True(expected = actual)", "Assert.Contains(expected, actual)"]),
            ("verify that parsing invalid input throws FormatException",
             "Assert.Throws<FormatException>(() => int.Parse(\"x\"))",
             ["Assert.Equal(0, int.Parse(\"x\"))", "Assert.Null(int.Parse(\"x\"))", "Assert.True(int.Parse(\"x\") == 0)"]),
            ("check every score in a list is at least 60",
             "Assert.All(scores, s => Assert.True(s >= 60))",
             ["Assert.Contains(60, scores)", "Assert.Equal(60, scores)", "Assert.Single(scores)"]),
            ("verify a value falls within a range",
             "Assert.InRange(value, 1, 100)",
             ["Assert.Equal(50, value)", "Assert.Contains(value, range)", "Assert.Same(1, value)"]),
            ("verify two references point to the same object",
             "Assert.Same(expected, actual)",
             ["Assert.Equal(expected, actual) checks identity", "Assert.True(expected.Equals(actual)) checks identity", "Assert.Contains(expected, actual)"]),
            ("verify a result is null",
             "Assert.Null(result)",
             ["Assert.Equal(null, result) is the only option", "Assert.Empty(result)", "Assert.False(result)"]),
            ("run the same test logic over several input/output pairs",
             "[Theory] with [InlineData] rows",
             ["Copy-pasted [Fact] methods", "A loop hiding which row failed", "One [Fact] with Console output"]),
            ("verify a collection has exactly one element",
             "Assert.Single(items)",
             ["Assert.Equal(1, items)", "Assert.Contains(items)", "Assert.All(items, i => Assert.True(true))"])]:
        s.mc("mc-assert-choice",
             f"In xUnit, you want to {goal}. Best approach?",
             correct, wrong,
             "Choose the assertion that expresses the intent; failures then describe exactly what broke.")
    s.facts("facts-a", [
        ("What attribute marks a parameterless test?", "[Fact]",
         ["[Test]", "[Theory] always", "[TestMethod]"],
         "xUnit uses [Fact] for single cases, [Theory] for data-driven."),
        ("Assert.Equal argument order is…", "Assert.Equal(expected, actual)",
         ["(actual, expected)", "Order does not matter for messages", "(value, tolerance)"],
         "Expected first gives correct failure messages."),
        ("What is a test fixture in xUnit?",
         "Shared setup via constructor/IDisposable or IClassFixture<T>",
         ["A mock", "A data file", "The runner"],
         "Constructor runs before each test; Dispose after."),
        ("How do you test async code?", "async Task test method with await",
         ["async void test", "Block with .Result", "Thread.Sleep"],
         "xUnit supports async Task tests natively."),
        ("What does Assert.Throws<T> return?", "The caught exception, for further assertions",
         ["bool", "void", "The test context"],
         "You can assert on the exception message too."),
    ])
    s.facts("facts-b", [
        ("What is a mock (e.g. Moq)?",
         "A test double verifying interactions with dependencies",
         ["A copy of the database", "A slow test", "A fixture"],
         "Mocks verify calls; stubs return canned data."),
        ("Arrange-Act-Assert means…",
         "Set up, execute, verify — in that order",
         ["Sort tests", "Assert first", "A build pattern"],
         "AAA structures readable tests."),
        ("Why avoid DateTime.Now in code under test?",
         "It makes tests time-dependent and flaky; inject a clock",
         ["Now is slow", "Tests run at night", "DateTime is obsolete"],
         "Inject TimeProvider or a clock abstraction."),
        ("Code coverage measures…",
         "Executed lines/branches, not assertion quality",
         ["Bug absence", "Test speed", "Design quality"],
         "Coverage is a guide, not a goal."),
        ("A regression test is…",
         "A test pinning a past bug so it cannot return",
         ["A benchmark", "Deleting old tests", "A UI test"],
         "Write it from the bug report, keep it forever."),
    ])
    s.scenarios("scenarios", [
        ("Bug report with exact crashing inputs. First step?",
         "Write a failing test reproducing it, then fix",
         ["Fix by guessing", "Add logging only", "Close as cannot reproduce"],
         "The test proves the fix."),
        ("Tests pass alone, fail together. Cause?",
         "Shared mutable state; isolate tests",
         ["Runner bug", "Too many asserts", "Need sleeps"],
         "Order dependence means non-isolation."),
        ("Testing a service depending on a repository. Approach?",
         "Inject a fake/mock repository via the constructor",
         ["Hit the real database in unit tests", "Static repository", "Skip testing"],
         "Dependency injection enables test doubles."),
        ("Flaky test using real time and delays. Fix?",
         "Inject a fake clock/TimeProvider; remove sleeps",
         ["Increase delays", "Retry until pass", "Delete the test"],
         "Deterministic tests are trustworthy."),
        ("Many input/output pairs for one function. xUnit feature?",
         "[Theory] with [InlineData] rows",
         ["Copy-pasted [Fact] methods", "A loop in one test hiding which row failed", "Console output"],
         "Theory rows report independently."),
    ])
    s.truths([
        ("[Fact] tests take no parameters.", True,
         "Use [Theory] for parameterized cases."),
        ("xUnit creates a new test class instance per test.", True,
         "That provides isolation by default."),
        ("Assert.Equal on doubles needs precision handling.", True,
         "Use the precision/tolerance overload."),
        ("Mocks and stubs are identical.", False,
         "Stubs answer; mocks verify interactions."),
        ("Tests should depend on execution order.", False,
         "Independence prevents flakiness."),
        ("async Task test methods are supported.", True,
         "xUnit awaits them."),
    ])
    s.bugs([
        ("Why is this test useless?",
         "[Fact]\npublic void Adds() => Assert.Equal(Add(2, 3), Add(2, 3));",
         "It compares the function to itself; any wrong result passes",
         ["Assert.Equal needs strings", "Add must be static", "[Fact] needs parameters"],
         "Compare against the known expected value 5."),
        ("What is the flakiness source?",
         "[Fact]\npublic async Task Expires() {\n  cache.Put(\"k\", 1);\n  await Task.Delay(2000);\n  Assert.False(cache.Has(\"k\"));\n}",
         "Real time delays are slow and timing-sensitive; inject a fake clock",
         ["Task.Delay needs cancellation", "cache cannot expire", "Assert.False is wrong"],
         "Control time instead of waiting."),
        ("Why does this assert never fail?",
         "Assert.True(true);",
         "It asserts a tautology, testing nothing",
         ["Assert.True needs a message", "true is not bool", "It needs [Theory]"],
         "Assert on actual behavior."),
        ("What is wrong with this double comparison?",
         "Assert.Equal(0.1 + 0.2, 0.3);",
         "Binary floating point makes exact equality fail; use precision overload",
         ["0.3 is not double", "Assert.Equal cannot take doubles", "Addition banned in tests"],
         "Assert.Equal(expected, actual, precision)."),
        ("Why do these tests interfere?",
         "private static int _counter;\n[Fact] public void A() => Assert.Equal(1, ++_counter);\n[Fact] public void B() => Assert.Equal(1, ++_counter);",
         "Static shared state makes results order-dependent",
         ["_counter must be const", "Test names clash", "++ invalid in tests"],
         "Use instance state; xUnit isolates instances, not statics."),
        ("What is missing in this exception test?",
         "try { Divide(1, 0); } catch (DivideByZeroException) { }",
         "If no exception is thrown, the test passes silently; use Assert.Throws",
         ["catch needs a variable", "Divide must be async", "try is banned in tests"],
         "Assert.Throws fails when nothing is thrown."),
    ])
    s.flush()


# ---------------------------------------------------------------- L15 DI
def l15(bank, lid, idx):
    s = Les(bank, lid, idx, ["Singleton: one instance. Scoped: one per scope. Transient: new each time.",
                             "Constructor injection makes dependencies explicit.",
                             "Register interfaces, resolve abstractions."])
    for n in [1, 2, 3, 4, 5, 6, 7, 8]:
        s.out("out-singleton-sim", "int created = 0;\nobject? instance = null;\n"
              "object GetSingleton() => instance ??= new object();\n"
              + "\n".join("GetSingleton();" for _ in range(n - 1))
              + ("\n" if n > 1 else "") +
              "Console.WriteLine(ReferenceEquals(GetSingleton(), GetSingleton()));",
              "True", sd("True", "False", str(n), ""),
              "A singleton factory returns the same instance every time.")
    for n in [2, 3, 4, 5, 6, 7, 8, 10]:
        s.out("out-transient-sim", "int created = 0;\nobject Create() { created++; return new object(); }\n"
              + "\n".join("Create();" for _ in range(n))
              + "\nConsole.WriteLine(created);",
              n, nd(n, 1, n - 1),
              "Transient lifetime creates a new instance per resolution.")
    for scopes, per in [(2, 3), (3, 2), (1, 5), (4, 4), (2, 2), (5, 1), (3, 3), (2, 4)]:
        s.out("out-scoped-sim", "int created = 0;\n"
              f"for (int scope = 0; scope < {scopes}; scope++) {{\n  object? instance = null;\n"
              f"  for (int i = 0; i < {per}; i++) instance ??= new object();\n  created++;\n}}\n"
              "Console.WriteLine(created);",
              scopes, nd(scopes, scopes * per, per),
              f"Scoped services are created once per scope: {scopes} scopes, {scopes} instances.")
    for name, level in [("Ada", 5), ("Alan", 3), ("Grace", 9), ("Edsger", 1),
                        ("Barbara", 7), ("Donald", 4), ("Margaret", 10), ("Dennis", 2)]:
        s.out("out-ctor-injection", "public interface IGreeter { string Greet(string name); }\n"
              "public class Greeter : IGreeter {\n  public string Greet(string name) => $\"Hello, {name}\";\n}\n"
              "public class App {\n  private readonly IGreeter _greeter;\n"
              "  public App(IGreeter greeter) => _greeter = greeter;\n"
              "  public string Run(string name) => _greeter.Greet(name);\n}\n"
              f'var app = new App(new Greeter());\nConsole.WriteLine(app.Run("{name}"));',
              f"Hello, {name}", sd(f"Hello, {name}", name, "Greeter", ""),
              "Constructor injection supplies the dependency; App depends on the interface.")
    for kind, var in [("email", "channel"), ("sms", "channel"), ("push", "channel"),
                      ("email", "medium"), ("sms", "medium"), ("fax", "channel"),
                      ("push", "medium"), ("email", "route")]:
        label = {"email": "EmailSender", "sms": "SmsSender",
                 "push": "PushSender"}.get(kind, "UnknownSender")
        s.out("out-factory-service",
              "Func<string, string> senderFactory = kind => kind switch {\n"
              "  \"email\" => \"EmailSender\",\n"
              "  \"sms\" => \"SmsSender\",\n"
              "  \"push\" => \"PushSender\",\n"
              "  _ => \"UnknownSender\"\n};\n"
              f"string {var} = \"{kind}\";\nConsole.WriteLine(senderFactory({var}));",
              label, sd(label, "UnknownSender" if label != "UnknownSender" else "EmailSender",
                        kind, ""),
              "A factory delegate (registered in DI) creates the right implementation for a runtime choice.")
    for tag in ["db", "file", "cache", "conn", "log", "queue", "store", "client"]:
        s.out("out-dispose-scope", "public class Resource : IDisposable {\n"
              f"  public void Dispose() => Console.WriteLine(\"closed {tag}\");\n}}\n"
              "using (var r = new Resource()) {\n  Console.WriteLine(\"using\");\n}",
              f"using\nclosed {tag}", sd(f"using\nclosed {tag}", f"closed {tag}\nusing", "using", ""),
              "The DI container disposes scoped/transient IDisposable services at scope end, like using.")
    for scopes, resolves in [(2, 3), (3, 2), (1, 5), (4, 4), (2, 2), (5, 1), (3, 3), (2, 4)]:
        s.mc("mc-lifetime", f"A scoped service is resolved {resolves} times in each of {scopes} scopes. How many instances are created?",
             scopes, nd(scopes, scopes * resolves, resolves),
             "One instance per scope, reused within it.")
    s.facts("facts-a", [
        ("AddSingleton registers…", "One instance for the whole application",
         ["One per request", "One per resolution", "A static class"],
         "Singleton lifetime spans the app."),
        ("AddScoped registers…", "One instance per scope (e.g. per HTTP request)",
         ["One ever", "One per resolution", "One per thread"],
         "Scoped fits per-request state like DbContext."),
        ("AddTransient registers…", "A new instance every resolution",
         ["One per scope", "One ever", "A cached instance"],
         "Transient is for lightweight, stateless services."),
        ("What is a captive dependency?",
         "A longer-lived service holding a shorter-lived one, e.g. singleton capturing scoped",
         ["A circular reference only", "A missing registration", "A disposed service"],
         "Captured scoped services live too long and may be disposed."),
        ("Constructor injection means…",
         "Dependencies arrive as constructor parameters, stored in readonly fields",
         ["The class creates its dependencies", "Static service locator calls", "Property setters after creation"],
         "It makes dependencies explicit and testable."),
    ])
    s.facts("facts-b", [
        ("What does IServiceCollection collect?", "Service registrations (descriptors)",
         ["Instances only", "Configuration values", "Middleware"],
         "BuildServiceProvider turns registrations into a container."),
        ("Why register interfaces rather than concrete classes?",
         "Consumers depend on abstractions; implementations can swap/mock",
         ["Interfaces are faster", "Concrete classes cannot register", "It reduces code always"],
         "Dependency inversion principle."),
        ("What happens resolving an unregistered service with GetRequiredService?",
         "InvalidOperationException",
         ["Returns null", "Creates it anyway", "Returns default"],
         "GetService returns null; GetRequiredService throws."),
        ("Options pattern (IOptions<T>) provides…",
         "Strongly-typed configuration bound from settings",
         ["Service lifetimes", "Logging", "Routing"],
         "Configure<T> binds configuration sections."),
        ("Who disposes IDisposable services created by the container?",
         "The container, at scope/provider disposal",
         ["The garbage collector immediately", "Nobody", "The consumer always"],
         "Do not dispose container-owned services yourself."),
    ])
    s.scenarios("scenarios", [
        ("DbContext per HTTP request. Lifetime?", "Scoped",
         ["Singleton (thread-safety issues)", "Transient per query", "Static"],
         "Scoped matches request boundaries."),
        ("Stateless email formatter used everywhere. Lifetime?",
         "Singleton or transient; singleton if thread-safe and stateless",
         ["Scoped only", "New per call manually", "Static class required"],
         "Stateless services can be singletons."),
        ("Singleton service needs per-request user info. Problem?",
         "Captive dependency; inject a scoped accessor or pass data per call",
         ["Make user info static", "Register singleton twice", "Ignore scoping"],
         "Long-lived must not capture short-lived."),
        ("Testing a controller without a database. DI benefit?",
         "Register a fake repository implementation in tests",
         ["Mock the container", "Use the real DB", "Disable DI"],
         "Interface registration enables substitution."),
        ("Service needs configuration values. Idiomatic?",
         "Inject IOptions<MySettings>",
         ["Read files in the constructor", "Static config class", "Environment variables scattered"],
         "Options pattern centralizes typed config."),
    ])
    s.truths([
        ("Singleton services must be thread-safe.", True,
         "One instance serves all threads."),
        ("Scoped services are created once per application.", False,
         "Once per scope."),
        ("Transient IDisposable services are tracked for disposal by the container.", True,
         "Resolved from a scope, they are disposed with it."),
        ("Constructor injection aids unit testing.", True,
         "Fakes can be passed directly."),
        ("Service locator (GetService everywhere) is preferred over injection.", False,
         "It hides dependencies; injection declares them."),
        ("Registering the same interface twice: single resolution returns the last registration.", True,
         "Enumerable resolution returns all."),
    ])
    s.bugs([
        ("What is the captive-dependency bug?",
         "builder.Services.AddSingleton<ReportService>();\nbuilder.Services.AddScoped<IRepository, SqlRepository>();\n// ReportService ctor takes IRepository",
         "The singleton captures one scoped repository forever (and may use it after disposal)",
         ["Registration order is wrong", "Repository must be transient", "Singleton cannot have dependencies"],
         "Make ReportService scoped, or inject IServiceScopeFactory."),
        ("Why does this throw at runtime?",
         "var svc = provider.GetRequiredService<IEmailSender>();\n// IEmailSender never registered",
         "GetRequiredService throws for unregistered services",
         ["Interfaces cannot resolve", "Provider needs disposal", "EmailSender must be singleton"],
         "Register it: AddScoped<IEmailSender, SmtpEmailSender>()."),
        ("What is wrong with disposing here?",
         "using var repo = scope.ServiceProvider.GetRequiredService<IRepository>();",
         "The container owns it and will dispose again at scope end; do not dispose resolved services",
         ["using needs braces", "IRepository is not IDisposable always", "GetRequiredService returns copy"],
         "Let the scope manage lifetimes."),
        ("Why is this constructor a smell?",
         "public OrderService() { _repo = new SqlRepository(); }",
         "Hard-coded dependency prevents testing/substitution; inject IRepository",
         ["Constructors cannot assign fields", "SqlRepository needs parameters", "OrderService must be static"],
         "Depend on abstractions via injection."),
        ("What lifetime bug is this?",
         "builder.Services.AddSingleton<DbContext>();",
         "DbContext is not thread-safe and accumulates tracked entities; use scoped",
         ["DbContext cannot register", "Singleton needs interface", "DbContext is static"],
         "AddDbContext registers scoped by default."),
        ("Why might this resolve the wrong implementation?",
         "services.AddScoped<INotifier, EmailNotifier>();\nservices.AddScoped<INotifier, SmsNotifier>();\nvar n = provider.GetRequiredService<INotifier>();",
         "Single resolution returns the last registration (Sms); use IEnumerable<INotifier> for all",
         ["First registration wins", "It throws", "It merges both"],
         "Be deliberate about duplicate registrations."),
    ])
    s.flush()


# ---------------------------------------------------------------- L16 production
def l16(bank, lid, idx):
    s = Les(bank, lid, idx, ["Dispose resources deterministically with using.",
                             "Structured logging uses message templates, not interpolation.",
                             "Fail fast with clear exceptions; log with context."])
    for tag in ["file", "stream", "db", "socket", "cache", "log", "conn", "reader"]:
        s.out("out-using-dispose", "public class Handle : IDisposable {\n"
              f"  public void Dispose() => Console.WriteLine(\"closed {tag}\");\n}}\n"
              "using var h = new Handle();\nConsole.WriteLine(\"working\");",
              f"working\nclosed {tag}", sd(f"working\nclosed {tag}",
                                           f"closed {tag}\nworking", "working", ""),
              "using var disposes at the end of the enclosing scope, after the work.")
    for parts in [["a", "b", "c"], ["hello", " ", "world"], ["1", "2", "3"],
                  ["x"], ["foo", "bar"], ["data", "-", "2024"],
                  ["one", "two", "three", "four"], ["end"]]:
        s.out("out-stringbuilder", "var sb = new StringBuilder();\n"
              + "\n".join(f'sb.Append("{p}");' for p in parts)
              + "\nConsole.WriteLine(sb.ToString());",
              "".join(parts), sd("".join(parts), " ".join(parts), parts[0], ""),
              "StringBuilder accumulates appends efficiently; ToString materializes the result.")
    for tag in ["cleanup", "flush", "close", "release", "save", "unlock", "reset", "done"]:
        s.out("out-finally", "try {\n  Console.WriteLine(\"work\");\n"
              f"}} finally {{\n  Console.WriteLine(\"{tag}\");\n}}",
              f"work\n{tag}", sd(f"work\n{tag}", f"{tag}\nwork", "work", ""),
              "finally runs whether the try block succeeds, returns, or throws.")
    for code, tag in [(404, 'a'), (500, 'b'), (200, 'c'), (403, 'd'), (404, 'e'), (500, 'f'), (201, 'g'), (404, 'h')]:
        v = "not-found" if code == 404 else "other"
        s.out("out-exception-filter", "try {\n"
              f"  throw new HttpRequestException(\"error {tag}\", null, (System.Net.HttpStatusCode){code});\n"
              "} catch (HttpRequestException ex) when (ex.StatusCode == System.Net.HttpStatusCode.NotFound) {\n"
              "  Console.WriteLine(\"not-found\");\n} catch (HttpRequestException) {\n"
              "  Console.WriteLine(\"other\");\n}",
              v, sd(v, "other" if v == "not-found" else "not-found", str(code), ""),
              "Exception filters (when) select handlers by condition without unwinding first.")
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-join", f"var nums = new List<int> {{ {', '.join(map(str, vals))} }};\n"
              "Console.WriteLine(string.Join(\"-\", nums));",
              "-".join(map(str, vals)), sd("-".join(map(str, vals)),
                                           ",".join(map(str, vals)), str(vals[0]), ""),
              "string.Join formats each element with the separator between.")
    for msg in ["config missing", "invalid port", "no connection", "bad format",
                "timeout", "unauthorized", "disk full", "not ready"]:
        s.out("out-rethrow", "void Load() {\n  try { throw new InvalidOperationException(\""
              + msg + "\"); }\n  catch (Exception ex) {\n    Console.WriteLine($\"log: {ex.Message}\");\n    throw;\n  }\n}\n"
              "try { Load(); } catch (InvalidOperationException) { Console.WriteLine(\"handled\"); }",
              f"log: {msg}\nhandled", sd(f"log: {msg}\nhandled", "handled",
                                         f"log: {msg}", msg),
              "throw; rethrows preserving the original stack trace after logging.")
    for situation, correct, wrong in [
            ("a database password must reach the deployed app",
             "Inject it from a secret manager / environment, never commit it",
             ["Put it in appsettings.json in git", "Hard-code it in Program.cs", "Log it at startup to verify"]),
            ("an orchestrator must know whether the app can serve traffic",
             "Expose a health/readiness endpoint checking key dependencies",
             ["Return 200 from every route", "Write a log line hourly", "Check process CPU only"]),
            ("a downstream API fails transiently under load",
             "Bounded retries with exponential backoff, jitter, and a circuit breaker",
             ["Retry immediately in a tight loop forever", "Fail the whole app on first error", "Sleep the request thread for a minute"]),
            ("configuration differs between dev, staging, and production",
             "Externalize config per environment with typed options and validation",
             ["Recompile with different constants", "Edit code before each deploy", "Use one config for all environments"]),
            ("a file stream is opened in a request handler",
             "using var stream = ...; so it disposes on every path",
             ["Close it manually at the end", "Leave it to the garbage collector", "Make it a static field"]),
            ("you log that a file loaded, with its name and size, for later queries",
             "Structured template: LogInformation(\"Loaded {FileName} ({Bytes} bytes)\", name, bytes)",
             ["Interpolated string baked into the message", "Console.WriteLine", "Log only on errors"]),
            ("a long operation should stop when the client disconnects",
             "Flow a CancellationToken through and observe it cooperatively",
             ["Abort the thread", "Ignore disconnects", "Restart the app"]),
            ("a payment POST may be retried by the client after a timeout",
             "Require an idempotency key so repeats do not double-charge",
             ["Charge again; refunds fix it", "Disable retries at the proxy only", "Use GET for payments"])]:
        s.mc("mc-production-choice",
             f"Production scenario: {situation}. Best practice?",
             correct, wrong,
             "Production code favors explicit resource management, structured observability, and safe failure handling.")
    s.facts("facts-a", [
        ("Structured logging template example?",
         "logger.LogInformation(\"Loaded {FileName} ({Bytes} bytes)\", name, size)",
         ["logger.LogInformation($\"Loaded {name}\") always best", "Console.WriteLine with concatenation", "Log only exceptions"],
         "Templates keep properties queryable in log systems."),
        ("What does using var do?",
         "Disposes the variable at the end of the enclosing scope",
         ["Disposes immediately", "Makes it static", "Prevents exceptions"],
         "Deterministic cleanup without nested braces."),
        ("Health checks in ASP.NET Core are for…",
         "Reporting app/dependency health to orchestrators and load balancers",
         ["Unit tests", "Logging", "Authentication"],
         "/health endpoints gate traffic and restarts."),
        ("What is the options pattern benefit?",
         "Typed, validated configuration injected as IOptions<T>",
         ["Faster startup", "No config files", "Global statics"],
         "Configuration becomes explicit dependencies."),
        ("Why use ILogger<T> category?",
         "Log source is the type name, enabling per-area filtering",
         ["It is faster", "It formats dates", "It is required syntax"],
         "Categories structure log queries."),
    ])
    s.facts("facts-b", [
        ("What does ConfigureAwait(false) protect against in libraries?",
         "Deadlocks and context capture overhead",
         ["Exceptions", "Cancellation", "Slow I/O"],
         "Library code should not capture callers' contexts."),
        ("Idempotency means…",
         "Repeating an operation has the same effect as doing it once",
         ["Operations are fast", "No errors occur", "Results are cached forever"],
         "Safe retries require idempotent operations."),
        ("What is a circuit breaker?",
         "Stops calling a failing dependency for a cooldown period",
         ["A fuse in hardware", "A retry loop", "A load balancer"],
         "It prevents cascading failure (e.g. Polly)."),
        ("Secrets should be stored…",
         "In a secret manager/environment, never in source control",
         ["In appsettings.json committed to git", "In comments", "In the database plain text"],
         "Use Key Vault / environment / user-secrets in dev."),
        ("What does IAsyncDisposable enable?",
         "await using for resources needing async cleanup",
         ["Faster disposal", "No disposal", "Sync disposal only"],
         "DisposeAsync returns ValueTask."),
    ])
    s.scenarios("scenarios", [
        ("A file stream must close even on exceptions. Pattern?",
         "using var stream = File.OpenRead(path);",
         ["Manual Close at the end", "Finalizer reliance", "Static stream"],
         "using guarantees disposal on every path."),
        ("Logging a loaded file with size for later queries. Write?",
         "LogInformation(\"Loaded {FileName} ({Bytes} bytes)\", name, bytes)",
         ["Interpolated string message", "Console.WriteLine", "Log only on error"],
         "Structured properties stay searchable."),
        ("Transient network failures calling an API. Strategy?",
         "Retry with exponential backoff + jitter, respecting idempotency",
         ["Retry immediately forever", "Fail on first error always", "Sleep the thread"],
         "Backoff avoids hammering a struggling service."),
        ("Configuration differs per environment. Approach?",
         "appsettings per environment + environment variables/secrets override",
         ["Hard-code per build", "Edit code per deploy", "One config for all"],
         "Externalized config enables same-artifact promotion."),
        ("An exception is caught, logged, and must propagate with its stack. Use?",
         "throw; (bare rethrow)", ["throw ex; (resets stack)", "return null", "Wrap without inner exception"],
         "Bare throw preserves the original stack trace."),
    ])
    s.truths([
        ("using guarantees Dispose even when an exception is thrown.", True,
         "It compiles to try/finally."),
        ("Structured logging templates should use interpolation for properties.", False,
         "Templates with named holes keep properties separate."),
        ("throw ex; preserves the original stack trace.", False,
         "It resets it; use throw;."),
        ("Secrets belong in source control if the repo is private.", False,
         "Use secret managers; history leaks."),
        ("Retries should use backoff to avoid overwhelming dependencies.", True,
         "Exponential backoff plus jitter."),
        ("Health checks can include dependency checks like database connectivity.", True,
         "Readiness reflects real ability to serve."),
    ])
    s.bugs([
        ("What is the resource bug?",
         "var stream = File.OpenRead(\"data.json\");\nProcess(stream);\nstream.Close();",
         "If Process throws, Close is skipped; wrap in using",
         ["OpenRead needs await", "stream must be static", "Close needs argument"],
         "using var stream = ...; disposes on all paths."),
        ("Why is this log line less useful?",
         "logger.LogInformation($\"Loaded {fileName} ({bytes} bytes)\");",
         "Interpolation bakes values into text; structured templates keep them queryable",
         ["LogInformation cannot take strings", "bytes must be string", "Interpolation is slow always"],
         "Use \"Loaded {FileName} ({Bytes} bytes)\" with arguments."),
        ("What does throw ex; lose?",
         "catch (Exception ex) {\n  Log(ex);\n  throw ex;\n}",
         "The original stack trace; bare throw; preserves it",
         ["The exception type", "The message", "The inner exception only"],
         "Use throw; when rethrowing."),
        ("Why is catching Exception and continuing dangerous?",
         "try { Save(); } catch (Exception) { }",
         "It silently swallows all failures, hiding bugs and data loss",
         ["catch(Exception) is invalid", "Save cannot throw", "It retries automatically"],
         "Catch specific exceptions you can handle; log and rethrow others."),
        ("What is the sync-over-async bug?",
         "var data = FetchAsync().GetAwaiter().GetResult();",
         "Blocking on async work risks deadlocks and thread starvation; await it",
         ["GetResult returns void", "FetchAsync must be void", "It runs twice"],
         "Async all the way."),
        ("Why is this retry harmful?",
         "while (true) {\n  try { return CallApi(); } catch { }\n}",
         "Infinite tight retry hammers the failing service; add backoff, limits, and circuit breaking",
         ["catch needs a variable", "return in try is invalid", "CallApi must be async"],
         "Bounded retries with exponential backoff and jitter."),
    ])
    s.flush()


_BUILDERS = [l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l11, l12, l13, l14, l15, l16]


def build(bank, lessons):
    for idx, (lid, _name) in enumerate(lessons):
        _BUILDERS[idx](bank, lid, idx)
