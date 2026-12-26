#!/usr/bin/env python3
"""Java mastery bank. Output snippets are statement blocks / small class
fragments in the style of the course examples (java.util assumed imported).
No JDK is available, so answers are computed by simulating well-established
Java semantics in Python (integer truncation, String concat, collections,
Optional, streams, CompletableFuture basics)."""

COURSE_ID = "java"
PREFIX = "java"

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


# ---------------------------------------------------------------- L1 hello
def l1(bank, lid, idx):
    s = Les(bank, lid, idx, ["println adds a newline; print does not.",
                             "Trace arguments left to right.",
                             "Booleans print as true/false in Java."])
    for a, b in [("Build", "Apps"), ("Code", "Daily"), ("Ship", "It"),
                 ("Learn", "Java"), ("Stay", "Curious"), ("Write", "Tests"),
                 ("Read", "Docs"), ("Fix", "Bugs")]:
        s.out("out-println", f'System.out.println("{a} {b}");', f"{a} {b}",
              sd(f"{a} {b}", f"{a}{b}", f'"{a} {b}"', f"{a}\n{b}"),
              "println prints the string exactly, then a newline.")
    for a, b in [("Ready", "Set"), ("One", "Two"), ("Start", "Stop"),
                 ("Open", "Close"), ("Push", "Pull"), ("Save", "Load"),
                 ("Build", "Run"), ("Test", "Ship")]:
        s.out("out-print-chain", f'System.out.print("{a}");\nSystem.out.print("{b}");',
              f"{a}{b}", sd(f"{a}{b}", f"{a} {b}", f"{a}\n{b}", f"{b}{a}"),
              "print adds no newline or space, so fragments run together.")
    for a, b, op in [(6, 7, "*"), (15, 4, "+"), (20, 6, "-"), (9, 3, "*"),
                     (100, 58, "-"), (12, 5, "+"), (8, 8, "*"), (45, 9, "-")]:
        v = eval(f"{a}{op}{b}")
        s.out("out-expr", f"System.out.println({a} {op} {b});", v, nd(v, a, b),
              f"The expression {a} {op} {b} evaluates to {v} before printing.")
    for expr, v in [("true", "true"), ("false", "false"), ("3 > 2", "true"),
                    ("2 > 3", "false"), ("5 == 5", "true"), ("5 != 5", "false"),
                    ("!false", "true"), ("!true", "false")]:
        s.out("out-bool", f"System.out.println({expr});", v,
              sd(v, v.capitalize(), "1" if v == "true" else "0", "boolean"),
              "Java prints boolean values lowercase: true or false.")
    for name, score in [("Ali", 95), ("Sara", 98), ("Mina", 80), ("Omar", 70),
                        ("Lina", 90), ("Karim", 85), ("Nour", 100), ("Hana", 77)]:
        s.out("out-printf", f'System.out.printf("%s: %d%n", "{name}", {score});',
              f"{name}: {score}", sd(f"{name}: {score}", f"%s: %d", f"{score}: {name}", ""),
              "printf substitutes %s and %d in order; %n is the platform newline.")
    for a, b in [("Score", 95), ("Level", 3), ("Coins", 120), ("Lives", 2),
                 ("Stars", 5), ("Gems", 40), ("Keys", 1), ("Tokens", 77)]:
        s.out("out-concat", f'System.out.println("{a}: " + {b});', f"{a}: {b}",
              sd(f"{a}: {b}", f"{a}:{b}", f"{a}: {b + 1}", str(b)),
              "String + int converts the int to text and concatenates.")
    for a, b, c in [(2, 3, 4), (5, 5, 5), (10, 1, 2), (7, 8, 9),
                    (3, 3, 3), (6, 2, 1), (4, 9, 2), (8, 1, 6)]:
        s.mc("mc-expr", f"What value does the expression {a} + {b} * {c} have in Java?",
             a + b * c, nd(a + b * c, (a + b) * c, a * b + c),
             f"Multiplication binds tighter than addition.")
    s.facts("facts-a", [
        ("What is the entry point of a Java application?",
         "public static void main(String[] args)",
         ["void main()", "public void start()", "static int main()"],
         "The JVM looks for public static void main(String[])."),
        ("Java source files use which extension?", ".java",
         [".class", ".jav", ".jar"], "Compiled bytecode goes in .class files."),
        ("What does the JVM do?", "Executes Java bytecode on any platform with a JVM",
         ["Compiles .java to native code only", "Edits source code", "Manages databases"],
         "Write once, run anywhere via bytecode."),
        ("Which statement prints without a newline?", "System.out.print(...)",
         ["System.out.println(...)", "System.print(...)", "Console.Write(...)"],
         "print vs println is the newline difference."),
        ("What does System.err print to?", "The standard error stream",
         ["A file", "The same as out always", "Nowhere"],
         "stderr is separate for diagnostics."),
    ])
    s.facts("facts-b", [
        ("A public class Foo must live in a file named…", "Foo.java",
         ["foo.java", "Main.java", "Any name"], "Public class name and file name must match."),
        ("What does javac produce?", ".class bytecode files",
         ["An executable .exe", "A .jar only", "Native machine code"],
         "javac compiles source to bytecode."),
        ("Which format specifier prints an int in printf?", "%d",
         ["%i only", "%s", "{0}"],
         "%d decimal, %s string, %f floating, %n newline."),
        ("Comments in Java use…", "// for line and /* */ for block",
         ["# for line", "-- for line", "<!-- -->"],
         "Java inherited C-style comments."),
        ("What does import java.util.List; do?",
         "Lets you write List instead of java.util.List",
         ["Downloads the List library", "Creates a list", "Links native code"],
         "Imports are compile-time name shortcuts."),
    ])
    s.scenarios("scenarios", [
        ("A prompt should stay on the input line. Use?",
         "System.out.print(\"Name: \")", ["println for the prompt", "printf with %n first", "System.err"],
         "print leaves the cursor after the prompt."),
        ("Formatting a price with two decimals. Use?",
         "System.out.printf(\"%.2f%n\", price)", ["println(price) always", "String concat with zeros", "print(price + \"00\")"],
         "%.2f rounds and pads to two decimals."),
        ("Error messages should not pollute piped output. Write to…",
         "System.err", ["System.out with prefix", "A comment", "The file name"],
         "stderr separates diagnostics from data."),
        ("Reading a line of user input. Standard tool?",
         "Scanner over System.in, or BufferedReader",
         ["System.in.readLine()", "Console.ReadLine()", "input()"],
         "Scanner/BufferedReader wrap the input stream."),
        ("Aligning table columns. Tool?",
         "printf width specifiers like %-10s %6.2f",
         ["Manual spaces", "Tabs everywhere", "println per cell"],
         "Width specifiers pad to fixed columns."),
    ])
    s.truths([
        ("println adds a newline after its argument.", True, "That is its purpose."),
        ("Java prints True/False capitalized.", False, "Lowercase true/false."),
        ("Every Java application needs a main method to run.", True,
         "It is the entry point (libraries aside)."),
        ("\"A\" + 1 + 2 prints A3.", False, "Left-to-right concat gives A12."),
        ("Bytecode runs on any platform with a JVM.", True,
         "Platform independence via the JVM."),
        ("printf %n prints a platform newline.", True,
         "Prefer %n over \\n in printf."),
    ])
    s.bugs([
        ("Why does this not compile?", 'System.out.Println("Hi");',
         "Java is case-sensitive; the method is println lowercase",
         ["Hi needs single quotes", "System needs import", "Semicolon wrong"],
         "Method names must match exactly."),
        ("What is wrong here?", "System.out.println('Hello');",
         "Single quotes are char literals; text needs double quotes",
         ["Hello is reserved", "println cannot print text", "Missing semicolon"],
         "'H' is a char; \"Hello\" is a String."),
        ("Why one line instead of two?",
         'System.out.print("Ready");\nSystem.out.print("Set");',
         "print adds no newline; use println",
         ["Strings need spaces from print", "Buffer merges lines", "print is deprecated"],
         "Choose println for separate lines."),
        ("Why does main not run?",
         "public void main(String[] args) { }",
         "main must be public static void main(String[] args)",
         ["args must be var", "void must be int", "main needs throws"],
         "Missing static means no entry point."),
        ("What is the bug?", 'System.out.printf("%d", "text");',
         "%d expects a number; passing a String throws IllegalFormatConversionException",
         ["printf needs %n", "\"text\" is too long", "%d is for doubles"],
         "Match specifiers to argument types: %s for strings."),
        ("Why glued numbers?", 'System.out.println("Total: " + 2 + 3);',
         "Concatenation is left-to-right: \"Total: 2\" + 3",
         ["+ cannot add after string", "2 + 3 needs cast", "println separates args"],
         "Parenthesize: \"Total: \" + (2 + 3)."),
    ])
    s.flush()


# ---------------------------------------------------------------- L2 variables
def l2(bank, lid, idx):
    s = Les(bank, lid, idx, ["Java is statically typed; var infers at compile time.",
                             "Casting double to int truncates.",
                             "final means assign once."])
    for name, a, b in [("score", 8, 5), ("coins", 20, 7), ("lives", 3, 2),
                       ("points", 45, 15), ("gems", 12, 9), ("stars", 6, 6),
                       ("keys", 9, 4), ("tokens", 30, 12)]:
        s.out("out-int-arith", f"int {name} = {a};\nSystem.out.println({name} + {b});",
              a + b, nd(a + b, a, b, a - b),
              f"{name} holds {a}; the sum printed is {a + b}.")
    for a, b in [(2.5, 2), (1.5, 4), (3.25, 2), (0.5, 8), (4.2, 5),
                 (1.25, 4), (6.5, 2), (2.75, 4)]:
        v = a * b
        txt = str(int(v)) + ".0" if v == int(v) else repr(v)
        s.out("out-double-arith", f"double price = {a};\nSystem.out.println(price * {b});",
              txt, sd(txt, str(int(v)) if v == int(v) else str(v), f"{v:.2f}", str(a + b)),
              f"Double arithmetic: {a} * {b} prints as {txt} (doubles show .0 when whole).")
    for a in [2.9, -2.9, 7.5, 0.99, 12.34, -0.5, 100.7, 3.14159]:
        v = int(a)
        s.out("out-cast", f"double x = {a};\nSystem.out.println((int) x);",
              v, nd(v, round(a)),
              f"Casting {a} to int truncates toward zero: {v}.")
    for ch, n in [("A", 1), ("B", 2), ("x", 3), ("M", 5), ("a", 2),
                  ("Z", 0), ("k", 4), ("P", 7)]:
        v = ord(ch) + n
        s.out("out-char-arith", f"System.out.println('{ch}' + {n});", v,
              sd(v, chr(v) if 32 < v < 127 else "?", ord(ch), n),
              f"char promotes to int in arithmetic: '{ch}' is {ord(ch)}, plus {n} is {v}.")
    for a, b in [(1, 2), (3, 4), (10, 20), (5, 5), (7, 8), (9, 1), (2, 2), (6, 3)]:
        s.out("out-concat-order", f'System.out.println("x" + {a} + {b});',
              f"x{a}{b}", sd(f"x{a}{b}", f"x{a + b}", f"{a + b}x", f"{a}{b}x"),
              "String concatenation proceeds left to right once a String appears.")
    for a, op, b in [(10, "+=", 5), (20, "-=", 6), (4, "*=", 3), (30, "/=", 4),
                     (17, "%=", 5), (7, "+=", 8), (50, "-=", 19), (6, "*=", 7)]:
        v = {"+=": a + b, "-=": a - b, "*=": a * b, "/=": a // b, "%=": a % b}[op]
        s.out("out-compound", f"int n = {a};\nn {op} {b};\nSystem.out.println(n);",
              v, nd(v, a, b), f"n {op} {b} updates n in place to {v}.")
    for a, b in [(200, 100), (127, 1), (100, 100), (120, 10), (64, 64),
                 (90, 90), (127, 127), (1, 126)]:
        v = ((a + b + 128) % 256) - 128
        s.mc("mc-byte", f"byte x = {a if a <= 127 else 127}; byte y = (byte) ({a} + {b}); What is y?",
             v, nd(v, a + b, 127),
             f"{a} + {b} is int {a + b}; casting to byte wraps into -128..127 giving {v}.")
    s.facts("facts-a", [
        ("Which are primitive types in Java?", "int, double, boolean, char (among others)",
         ["String, Integer", "List, Map", "var, final"],
         "Eight primitives: byte short int long float double boolean char."),
        ("What does final int MAX = 100; mean?",
         "MAX can be assigned only once",
         ["MAX is static", "MAX is compile-time inlined always", "MAX is private"],
         "final variables are constants after assignment."),
        ("What does var name = \"Ada\"; infer?", "String",
         ["var is dynamic", "Object", "char[]"],
         "var is compile-time inference (Java 10+)."),
        ("Default value of an int field?", "0",
         ["null", "Undefined", "1"], "Fields get default values; locals do not."),
        ("Which literal is a long?", "42L", ["42", "42.0", "'42'"],
         "L suffix makes a long literal."),
    ])
    s.facts("facts-b", [
        ("String is…", "An immutable reference type",
         ["A primitive", "A char array you can edit", "A value type"],
         "String objects never change after creation."),
        ("What is Integer versus int?",
         "Integer is the wrapper class; int is primitive",
         ["They are identical", "Integer is primitive", "int is a class"],
         "Autoboxing converts between them."),
        ("Widening conversion example?", "int to long or double automatically",
         ["double to int automatically", "long to int automatically", "String to int"],
         "Widening is implicit; narrowing needs a cast."),
        ("What does boolean hold?", "true or false only",
         ["0 or 1", "Any int", "null"],
         "No numeric conversion to boolean in Java."),
        ("Local variables must be…", "Initialized before use (definite assignment)",
         ["Defaulted to 0", "Declared final", "Static"],
         "The compiler enforces definite assignment for locals."),
    ])
    s.scenarios("scenarios", [
        ("Counting beyond two billion. Type?", "long",
         ["int", "short", "float"], "64-bit long avoids overflow."),
        ("Money exact to cents. Representation?",
         "long cents or BigDecimal", ["double dollars", "float dollars", "String"],
         "Binary floating point cannot represent cents exactly."),
        ("A constant used across a class. Declare?",
         "private static final int MAX = 100;",
         ["public int max = 100;", "var MAX = 100;", "final without static per instance always"],
         "static final is the constant idiom."),
        ("Parsing user input to int safely. Use?",
         "Integer.parseInt in try/catch, validating input",
         ["Cast the String", "(int) input", "Assume digits"],
         "parseInt throws NumberFormatException on bad input."),
        ("A variable whose type is obvious from initializer. Style?",
         "var list = new ArrayList<String>(); is idiomatic",
         ["var everywhere including fields", "var for parameters", "Never use var"],
         "var is for locals with clear initializers."),
    ])
    s.truths([
        ("int overflow wraps silently in Java.", True,
         "Two's complement wrap, no exception."),
        ("var makes variables dynamically typed.", False,
         "Type is inferred and fixed at compile time."),
        ("String objects are immutable.", True,
         "Methods return new strings."),
        ("Local int variables default to 0.", False,
         "Only fields get defaults; locals must be assigned."),
        ("char is a 16-bit Unicode code unit.", True,
         "char holds UTF-16 code units."),
        ("final reference variables can still mutate the object.", True,
         "final fixes the reference, not the object's state."),
    ])
    s.bugs([
        ("Why does this not compile?",
         "int score;\nSystem.out.println(score);",
         "Local variable score may not have been initialized",
         ["score needs final", "println cannot print int", "int needs import"],
         "Initialize locals before use."),
        ("What is wrong here?", "final int limit = 10;\nlimit = 20;",
         "Cannot assign to a final variable",
         ["20 exceeds int", "limit must be static", "final needs var"],
         "Remove final or keep the value."),
        ("Why is the average truncated?",
         "int total = 7;\nint count = 2;\ndouble avg = total / count;",
         "Integer division happens before assignment to double",
         ["double cannot hold 3.5", "avg needs var", "total should be final"],
         "Cast: (double) total / count."),
        ("What is the type error?",
         "int n = 2.5;",
         "double cannot implicitly narrow to int; cast or use double",
         ["2.5 needs L suffix", "n must be var", "int cannot be assigned"],
         "Write double n = 2.5; or int n = (int) 2.5;."),
        ("Why does this print 66?",
         "System.out.println('A' + 1);",
         "char + int promotes to int arithmetic (65 + 1)",
         ["A is stored as 66", "println prints codes", "+ converts to String"],
         "Cast back: (char) ('A' + 1) prints B."),
        ("What goes wrong comparing strings?",
         "String a = readInput();\nif (a == \"yes\") ok();",
         "== compares references, not contents; use a.equals(\"yes\")",
         ["== works for all strings", "yes must be final", "a must be var"],
         "Use equals for String value comparison."),
    ])
    s.flush()


# ---------------------------------------------------------------- L3 operators
def l3(bank, lid, idx):
    s = Les(bank, lid, idx, ["Precedence: * / % before + -.",
                             "Integer division truncates toward zero.",
                             "Shifts mask the distance for int (mod 32)."])
    for a, b, c in [(2, 3, 4), (10, 2, 3), (5, 4, 2), (1, 2, 3),
                    (8, 3, 2), (4, 4, 4), (9, 1, 5), (6, 7, 2)]:
        s.out("out-precedence", f"System.out.println({a} + {b} * {c});",
              a + b * c, nd(a + b * c, (a + b) * c, a * b + c),
              f"Multiplication first: {b} * {c}, then add {a}.")
    for a, b in [(17, 5), (20, 6), (7, 2), (100, 9), (13, 4), (50, 8),
                 (9, 9), (31, 7)]:
        s.out("out-divmod", f"System.out.println({a} / {b});\nSystem.out.println({a} % {b});",
              f"{a // b}\n{a % b}", sd(f"{a // b}\n{a % b}", f"{a / b}\n{a % b}",
                                      f"{a % b}\n{a // b}", f"{a // b} {a % b}"),
              f"Integer division truncates: {a} / {b} is {a // b}, remainder {a % b}.")
    for a, b in [(-7, 2), (-17, 5), (7, -2), (-9, 4), (-20, 6), (13, -4),
                 (-1, 3), (-100, 9)]:
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        r = a - q * b
        s.out("out-negdiv", f"System.out.println({a} / {b});\nSystem.out.println({a} % {b});",
              f"{q}\n{r}", sd(f"{q}\n{r}", f"{q - 1}\n{r + b}", f"{q}\n{-r}", f"{-q}\n{r}"),
              "Java truncates toward zero; remainder takes the dividend's sign.")
    for a, b, op in [(12, 10, "&"), (12, 10, "|"), (12, 10, "^"), (5, 3, "&"),
                     (5, 3, "|"), (5, 3, "^"), (255, 15, "&"), (9, 6, "^")]:
        v = {"&": a & b, "|": a | b, "^": a ^ b}[op]
        s.out("out-bitwise", f"System.out.println({a} {op} {b});", v,
              nd(v, a + b, a - b),
              f"Bitwise {op} on {a} ({a:b}) and {b} ({b:b}) gives {v} ({v:b}).")
    for a, shift, op in [(1, 4, "<<"), (256, 4, ">>"), (-16, 2, ">>"),
                         (-1, 1, ">>>"), (3, 3, "<<"), (100, 2, ">>"),
                         (1, 33, "<<"), (-8, 1, ">>>")]:
        if op == "<<":
            v = ((a << (shift % 32)) + 2 ** 31) % 2 ** 32 - 2 ** 31
        elif op == ">>":
            v = a >> shift
        else:
            v = (a % 2 ** 32) >> shift
        s.out("out-shift", f"System.out.println({a} {op} {shift});", v,
              nd(v, a * 2, a // 2),
              {"<<": f"Left shift multiplies by 2^{shift} (distance masked mod 32 for int).",
               ">>": "Signed right shift preserves the sign bit.",
               ">>>": "Unsigned right shift fills with zeros."}[op])
    for a, b, var in [(True, True, "ready"), (True, False, "valid"),
                      (False, True, "open"), (False, False, "active"),
                      (True, True, "enabled"), (False, False, "visible"),
                      (True, False, "loaded"), (False, True, "saved")]:
        code = (f"int[] calls = {{0}};\njava.util.function.BooleanSupplier check = () -> {{ calls[0]++; return {str(b).lower()}; }};\n"
                f"boolean {var} = {str(a).lower()} && check.getAsBoolean();\nSystem.out.println({var} + \" \" + calls[0]);")
        v = f"{str(a and b).lower()} {1 if a else 0}"
        s.out("out-shortcircuit", code, v,
              sd(v, f"{str(a and b).lower()} 1", f"{str(a and b).lower()} 0",
                 f"{str(not (a and b)).lower()} {1 if a else 0}"),
              "&& short-circuits: the supplier runs only when the left side is true.")
    for a, b in [(5, 3), (10, 10), (7, 2), (1, 100), (8, 8), (9, 4), (6, 6), (12, 3)]:
        v = a if a > b else b
        s.mc("mc-ternary", f"What does {a} > {b} ? {a} : {b} evaluate to?",
             v, nd(v, min(a, b), a + b), "The ternary picks the larger value here (max).")
    s.facts("facts-a", [
        ("What does % do with negative operands?",
         "Result sign follows the dividend: -7 % 2 is -1",
         ["Always positive", "Sign follows divisor", "Throws"],
         "Java % is a remainder, not mathematical modulo."),
        ("Difference between & and && on booleans?",
         "& evaluates both sides; && short-circuits",
         ["Identical", "& is for strings", "&& is bitwise"],
         "Prefer && unless both sides must run."),
        ("What does instanceof test?", "Whether an object is an instance of a type",
         ["Equality", "Null only", "Class name string"],
         "obj instanceof String checks runtime type."),
        ("Precedence of == versus &&?", "== binds tighter than &&",
         ["&& first", "Same level left-to-right always", "Depends on values"],
         "a == b && c == d groups as (a==b) && (c==d)."),
        ("What does ~5 give?", "-6",
         ["5", "-5", "0"], "Bitwise complement: ~x equals -x - 1."),
    ])
    s.facts("facts-b", [
        ("Integer division by zero throws…", "ArithmeticException",
         ["It returns 0", "Infinity", "Undefined behavior"],
         "Unlike floating point, int /0 throws."),
        ("What is Math.floorMod(-7, 2)?", "1",
         ["-1", "0", "3"], "floorMod returns a non-negative result for positive divisor."),
        ("Compound assignment x += 1.5 where x is int…",
         "Compiles with an implicit cast to int",
         ["Compile error", "x becomes double", "Rounds to nearest"],
         "x += 1.5 is x = (int)(x + 1.5)."),
        ("What does 1 << 31 give?", "Integer.MIN_VALUE (overflow wraps)",
         ["2147483648", "0", "Exception"],
         "Shifting into the sign bit wraps."),
        ("Ternary operator types must…",
         "Be compatible; result type is determined from both branches",
         ["Both be int", "Both be String", "Match the condition"],
         "Mixed numeric branches promote."),
    ])
    s.scenarios("scenarios", [
        ("Checking evenness of n. Idiom?", "n % 2 == 0",
         ["n / 2 == 0", "n & 2 == 0 always clearer", "n % 2 == 1"],
         "Remainder zero means divisible."),
        ("Guarding against null before a method call in one condition?",
         "user != null && user.isActive()",
         ["user.isActive() && user != null", "user.isActive() || user == null", "user!.isActive()"],
         "Short-circuit order protects the dereference."),
        ("Extracting a flag bit from an int mask. Use?",
         "(flags & MASK) != 0", ["flags + MASK", "flags % MASK", "flags == MASK always"],
         "Bitwise AND isolates bits."),
        ("Average of two ints without overflow. Formula?",
         "a + (b - a) / 2 or ((long) a + b) / 2",
         ["(a + b) / 2 always", "(a / 2) + (b / 2) exactly", "a * b / 2"],
         "(a + b) can overflow for large values."),
        ("Comparing doubles for equality. Approach?",
         "Math.abs(a - b) < epsilon", ["a == b", "Cast to int", "Compare strings"],
         "Tolerance absorbs representation error."),
    ])
    s.truths([
        ("5 / 2 is 2 in Java.", True, "Integer division truncates."),
        ("-7 % 2 is 1 in Java.", False, "It is -1; sign follows dividend."),
        ("&& short-circuits.", True, "Right side runs only if needed."),
        ("1 << 33 equals 2 for int.", True, "Shift distance is masked mod 32."),
        ("Integer overflow throws an exception.", False, "It wraps silently."),
        ("== on objects compares references.", True,
         "Use equals for value comparison."),
    ])
    s.bugs([
        ("Why does this throw?",
         "int n = 0;\nSystem.out.println(10 / n);",
         "Integer division by zero throws ArithmeticException",
         ["10 / n is double math", "n must be final", "println cannot print quotients"],
         "Guard against zero."),
        ("What is the precedence bug?",
         "boolean ok = a == 1 | b == 2 && c == 3;",
         "Mixing | and && without parentheses is confusing and likely wrong; parenthesize intent",
         ["| cannot combine booleans", "== binds loosest", "It never compiles"],
         "Use || and explicit grouping."),
        ("Why is the range check wrong?",
         "if (1 <= x && x <= 10) { } else if (x > 10 || x < 1) { }",
         "It works but the else-if is redundant; plain else suffices",
         ["It never runs", "x must be double", "&& binds wrong"],
         "Simplify redundant conditions."),
        ("What goes wrong here?",
         "double avg = 3.5;\nif (avg == 7 / 2) ok();",
         "7 / 2 is integer division = 3, so comparison is false",
         ["avg must be float", "== cannot compare doubles", "3.5 is not double"],
         "Write 7.0 / 2."),
        ("Why might this comparison fail?",
         "Integer a = 1000;\nInteger b = 1000;\nSystem.out.println(a == b);",
         "== compares references; cached range is only -128..127, so this prints false",
         ["Integer cannot hold 1000", "== unboxes always", "a must be final"],
         "Use a.equals(b) or unbox to int."),
        ("What is the overflow bug?",
         "int total = Integer.MAX_VALUE;\ntotal += 1;",
         "It wraps to Integer.MIN_VALUE silently",
         ["It throws", "It saturates", "It becomes long"],
         "Use long or Math.addExact to detect overflow."),
    ])
    s.flush()


# ---------------------------------------------------------------- L4 branches
def l4(bank, lid, idx):
    s = Les(bank, lid, idx, ["Evaluate the condition first.",
                             "Arrow switch cases do not fall through.",
                             "&& and || short-circuit."])
    for score, cut in [(82, 80), (45, 60), (90, 90), (59, 60), (100, 75),
                       (0, 1), (73, 70), (64, 65)]:
        v = "Pass" if score >= cut else "Retry"
        s.out("out-ifelse", f'int score = {score};\nif (score >= {cut}) System.out.println("Pass");\nelse System.out.println("Retry");',
              v, sd(v, "Retry" if v == "Pass" else "Pass", "PassRetry", ""),
              f"score >= {cut} is {'true' if v == 'Pass' else 'false'} for score {score}.")
    for n in [4, 7, 10, 13, 0, -3, 22, 9]:
        v = "even" if n % 2 == 0 else "odd"
        s.out("out-ternary", f'int n = {n};\nSystem.out.println(n % 2 == 0 ? "even" : "odd");',
              v, sd(v, "odd" if v == "even" else "even", "true", "false"),
              f"{n} % 2 is {n % 2}, so the ternary picks \"{v}\".")
    for day in [1, 2, 3, 4, 5, 6, 7, 9]:
        names = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri"}
        v = names.get(day, "Weekend")
        s.out("out-switch-arrow", f'int day = {day};\nswitch (day) {{\n  case 1 -> System.out.println("Mon");\n  case 2 -> System.out.println("Tue");\n  case 3 -> System.out.println("Wed");\n  case 4 -> System.out.println("Thu");\n  case 5 -> System.out.println("Fri");\n  default -> System.out.println("Weekend");\n}}',
              v, sd(v, "Weekend" if v != "Weekend" else "Mon", "MonTue", ""),
              "Arrow cases execute only the matching branch; no fallthrough.")
    for score in [95, 85, 75, 65, 50, 100, 90, 59]:
        v = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"
        bucket = min(score // 10, 10)
        s.out("out-switch-expr", f'int score = {score};\nString grade = switch (score / 10) {{\n  case 10, 9 -> "A";\n  case 8 -> "B";\n  case 7 -> "C";\n  case 6 -> "D";\n  default -> "F";\n}};\nSystem.out.println(grade);',
              v, sd(v, "A" if v != "A" else "F", "grade", ""),
              f"score / 10 is {bucket}; the switch expression yields \"{v}\".")
    for age in [5, 12, 17, 18, 30, 65, 70, 21]:
        v = "child" if age < 13 else "teen" if age < 18 else "adult" if age < 65 else "senior"
        s.out("out-elseif", f'int age = {age};\nif (age < 13) System.out.println("child");\nelse if (age < 18) System.out.println("teen");\nelse if (age < 65) System.out.println("adult");\nelse System.out.println("senior");',
              v, sd(v, "adult" if v != "adult" else "teen", "child", ""),
              f"age {age} falls in the \"{v}\" range.")
    for n in [1, 2, 3, 4, 5, 0, 6, 9]:
        v = "".join({1: "A", 2: "B", 3: "C"}[k] for k in range(n, 4)) if n in (1, 2, 3) else "D"
        s.out("out-fallthrough", f'int n = {n};\nswitch (n) {{\n  case 1: System.out.print("A");\n  case 2: System.out.print("B");\n  case 3: System.out.print("C"); break;\n  default: System.out.print("D");\n}}',
              v, sd(v, "ABC", "D" if v != "D" else "C", v + "D"),
              "Colon cases fall through without break until a break or the end.")
    for age, member in [(20, True), (16, True), (30, False), (18, False),
                        (17, False), (65, True), (12, True), (21, True)]:
        v = "yes" if age >= 18 and member else "no"
        s.mc("mc-logic", f"With age = {age} and member = {str(member).lower()}, what does (age >= 18 && member) ? \"yes\" : \"no\" evaluate to?",
             v, sd(v, "no" if v == "yes" else "yes", "true", "error"),
             "Both conditions must hold for &&.")
    s.facts("facts-a", [
        ("What type must an if condition be?", "boolean",
         ["int", "Any non-null", "String"], "Java requires boolean conditions."),
        ("Switch can operate on which types?",
         "int-like, enum, String (and patterns in newer Java)",
         ["double", "boolean", "Any object always"],
         "Classic switch: integral, enum, String."),
        ("What does yield do in a switch expression?",
         "Produces the value from a block arm",
         ["Pauses a thread", "Returns from method", "Breaks a loop"],
         "yield is switch-expression return."),
        ("Arrow case syntax case 1 -> ... prevents…", "Fallthrough",
         ["Multiple labels", "Default", "String cases"],
         "Arrow cases execute only their arm."),
        ("What does !ready mean?", "Logical NOT", ["Factorial", "Not equal", "Bitwise complement"],
         "! negates a boolean."),
    ])
    s.facts("facts-b", [
        ("Dangling else binds to…", "The nearest unmatched if",
         ["The first if", "The outer if", "It is an error"],
         "Braces make intent explicit."),
        ("Switch expression must be…", "Exhaustive (cover all cases, often via default)",
         ["Sorted", "On int only", "Without default"],
         "The compiler checks exhaustiveness."),
        ("Pattern matching for switch (Java 21) allows…",
         "Type patterns with when guards",
         ["Double cases", "Boolean cases only", "Regex cases"],
         "case String s when s.length() > 3 -> ..."),
        ("How to test x between 1 and 10?", "x >= 1 && x <= 10",
         ["1 <= x <= 10", "x between 1 and 10", "x >= 1 || x <= 10"],
         "Combine two comparisons with &&."),
        ("What happens with no matching colon case and no default?",
         "Nothing in the switch executes", ["Exception", "First case runs", "Compile error"],
         "Control skips the switch body."),
    ])
    s.scenarios("scenarios", [
        ("Mapping status codes to messages returning a value. Best?",
         "Switch expression", ["Nested ternaries", "if with assignments", "Map rebuilt per call"],
         "Switch expressions map values to values."),
        ("Null check before use in one condition. Order?",
         "user != null && user.isActive()",
         ["user.isActive() && user != null", "user.isActive() || user == null", "Objects.requireNonNull always"],
         "Short-circuit protects the dereference."),
        ("Discount if total > 100 or member. Condition?",
         "total > 100 || member", ["total > 100 && member", "total > 100 == member", "!total > 100"],
         "Either qualifies: OR."),
        ("Grade ranges with early returns. Structure?",
         "if (score >= 90) return \"A\"; ... in descending order",
         ["One giant ternary", "switch on double", "goto"],
         "Ordered range checks read top-down."),
        ("Enum-based dispatch that must handle every value. Use?",
         "Switch expression over the enum (exhaustiveness checked)",
         ["if-else chain without else", "String names", "Ordinal arithmetic"],
         "Adding an enum constant then breaks compilation until handled."),
    ])
    s.truths([
        ("if (1) compiles in Java.", False, "Conditions must be boolean."),
        ("Arrow switch cases fall through.", False, "They do not."),
        ("Switch expressions produce a value.", True, "They are expressions."),
        ("a || b evaluates b when a is true.", False, "Short-circuit."),
        ("else if is a single keyword.", False, "Else plus nested if."),
        ("Switch on String compares by value.", True,
         "String cases use equals semantics."),
    ])
    s.bugs([
        ("Why does this not compile?",
         "int score = 80;\nif (score) System.out.println(\"pass\");",
         "if conditions must be boolean; write score > 0",
         ["score must be final", "println needs braces", "80 too large"],
         "No int-to-boolean conversion."),
        ("What is unreachable?",
         "if (score > 60) grade = \"Pass\";\nelse if (score > 90) grade = \"Excellent\";",
         "score > 90 implies > 60, so the second branch never runs",
         ["else if invalid", "grade must be var", "90 out of range"],
         "Order most specific first."),
        ("Why NullPointerException risk?",
         "String name = getName();\nif (name.length() > 0 && name != null) use(name);",
         "name.length() runs before the null check",
         ["length needs parentheses", "getName must be static", "&& wrong operator"],
         "Null check first."),
        ("Why do both lines print?",
         "switch (n) {\n  case 2: System.out.println(\"two\");\n  case 3: System.out.println(\"three\"); break;\n}",
         "Missing break after case 2 causes fallthrough",
         ["switch runs all cases", "n equals both", "Buffer merges"],
         "Add break or use arrow cases."),
        ("What is wrong with this assignment condition?",
         "boolean ready = false;\nif (ready = true) go();",
         "It assigns true and always enters; == or if (ready) intended",
         ["It compares", "It fails to compile", "ready becomes false"],
         "Boolean assignment compiles, making the typo dangerous."),
        ("Why does this switch on String throw?",
         "String cmd = getCommand(); // may return null\nswitch (cmd) { case \"run\" -> run(); default -> help(); }",
         "Switching on null throws NullPointerException",
         ["String switch is invalid", "default must be first", "run is reserved"],
         "Null-check before switching (or pattern case null in Java 21)."),
    ])
    s.flush()


# ---------------------------------------------------------------- L5 loops
def l5(bank, lid, idx):
    s = Les(bank, lid, idx, ["Check start, condition, and step.",
                             "break exits; continue skips ahead.",
                             "Enhanced for visits each element once."])
    for n in [5, 10, 4, 100, 7, 20, 3, 50]:
        v = n * (n + 1) // 2
        s.out("out-sum", f"int total = 0;\nfor (int i = 1; i <= {n}; i++) total += i;\nSystem.out.println(total);",
              v, nd(v, n * n, v - n), f"Adding 1..{n} gives {v}.")
    for n in [3, 4, 5, 6, 2, 7, 8, 1]:
        import math
        v = math.factorial(n)
        s.out("out-factorial", f"int result = 1;\nfor (int i = 2; i <= {n}; i++) result *= i;\nSystem.out.println(result);",
              v, nd(v, n * n, v * (n + 1)), f"Multiplying 2..{n} gives {n}! = {v}.")
    for limit, stop in [(10, 4), (20, 7), (5, 5), (100, 3), (8, 8), (15, 6), (9, 2), (30, 11)]:
        v = sum(range(1, stop))
        s.out("out-break", f"int total = 0;\nfor (int i = 1; i <= {limit}; i++) {{\n  if (i == {stop}) break;\n  total += i;\n}}\nSystem.out.println(total);",
              v, nd(v, sum(range(1, stop + 1)), sum(range(1, limit + 1))),
              f"break exits at i == {stop}; only 1..{stop - 1} are added.")
    for n in [10, 9, 20, 7, 12, 15, 6, 25]:
        v = sum(i for i in range(1, n + 1) if i % 2 == 0)
        s.out("out-continue", f"int total = 0;\nfor (int i = 1; i <= {n}; i++) {{\n  if (i % 2 != 0) continue;\n  total += i;\n}}\nSystem.out.println(total);",
              v, nd(v, sum(range(1, n + 1)), v - 2),
              f"continue skips odds; evens up to {n} sum to {v}.")
    for word in ["hello", "java", "code", "loop", "stream", "array", "learn", "test"]:
        v = sum(1 for c in word if c in "aeiou")
        s.out("out-enhanced-for", f'String word = "{word}";\nint vowels = 0;\nfor (char c : word.toCharArray())\n  if ("aeiou".indexOf(c) >= 0) vowels++;\nSystem.out.println(vowels);',
              v, nd(v, len(word), 0),
              f"Enhanced for visits each char of \"{word}\" once, counting vowels.")
    for n in [123, 1000, 55, 987, 100, 42, 2024, 7]:
        v = sum(int(d) for d in str(n))
        s.out("out-while-digits", f"int n = {n};\nint sum = 0;\nwhile (n > 0) {{\n  sum += n % 10;\n  n /= 10;\n}}\nSystem.out.println(sum);",
              v, nd(v, n, len(str(n))),
              "Each iteration peels the last digit with % 10 and drops it with / 10.")
    for n, step in [(10, 2), (9, 3), (20, 5), (7, 2), (12, 4), (15, 3), (8, 8), (30, 7)]:
        v = len(range(0, n, step))
        s.mc("mc-count", f"How many times does the body run? for (int i = 0; i < {n}; i += {step}) {{ }}",
             v, nd(v, n // step + 1, n),
             f"i takes {', '.join(map(str, range(0, n, step)))}: {v} iterations.")
    s.facts("facts-a", [
        ("Parts of a for header?", "Initializer, condition, update",
         ["Start, stop, print", "Type, name, value", "Condition, body, return"],
         "for (init; condition; update)."),
        ("Which loop guarantees one iteration?", "do-while",
         ["for", "while", "Enhanced for"], "do-while checks after the body."),
        ("Modifying a list during enhanced-for…",
         "Throws ConcurrentModificationException (fail-fast iterators)",
         ["Works fine", "Only adding works", "Only removing works"],
         "Iterators detect structural modification."),
        ("Labeled break does what?", "Breaks out of the labeled outer loop",
         ["Defines a goto target anywhere", "Restarts the loop", "Exits the method"],
         "Labels enable breaking nested loops."),
        ("Enhanced for works over…", "Arrays and Iterable types",
         ["Only arrays", "Only lists", "Maps directly as entries"],
         "for (var e : map.entrySet()) iterates entries."),
    ])
    s.facts("facts-b", [
        ("Scope of the for loop variable?", "The loop statement only",
         ["Whole method", "Whole class", "Until return"],
         "for (int i...) confines i."),
        ("continue in a for loop jumps to…", "The update expression",
         ["The condition only, skipping update", "The initializer", "Outside the loop"],
         "Update still runs, avoiding infinite loops."),
        ("Iterator.remove() is…",
         "The safe way to remove during iteration",
         ["Deprecated", "Same as list.remove in loop", "For arrays"],
         "Iterator removal keeps the iterator consistent."),
        ("while (true) with break is…", "An intentional infinite loop with an exit",
         ["A compile error", "Undefined behavior", "A do-while"],
         "Common for event/retry loops."),
        ("Stream forEach versus enhanced for?",
         "Enhanced for allows break/continue/return; forEach lambda does not",
         ["Identical", "forEach is always faster", "Enhanced for is deprecated"],
         "Control flow needs a real loop."),
    ])
    s.scenarios("scenarios", [
        ("Processing every element without indexes. Best?", "Enhanced for",
         ["for with <= size", "while(true)", "do-while index"],
         "Enhanced for cannot go out of bounds."),
        ("Removing items while iterating a list. Safe?",
         "Iterator.remove(), or removeIf",
         ["Remove inside enhanced for", "Forward index loop without adjusting", "Clear the list"],
         "removeIf is the clean modern idiom."),
        ("Retry at least once until success. Best fit?", "do-while with attempt counter",
         ["while(false)", "Enhanced for", "Recursion no base case"],
         "Attempt-then-check semantics."),
        ("Breaking out of nested loops on find. Use?",
         "Labeled break, a flag, or return from a helper method",
         ["break alone", "continue", "System.exit"],
         "Plain break exits only the inner loop."),
        ("Summing beyond int range. Accumulator?", "long",
         ["int", "float", "byte"], "64-bit accumulation."),
    ])
    s.truths([
        ("for (int i = 0; i < 5; i++) runs 5 times.", True, "i = 0..4."),
        ("Enhanced for can remove elements safely.", False,
         "Use Iterator.remove or removeIf."),
        ("continue skips the rest of the iteration.", True, "Moves to update/next."),
        ("while body always runs once.", False, "Condition checked first."),
        ("Labeled break can exit nested loops.", True, "That is its purpose."),
        ("Loop variables declared in for init are scoped to the loop.", True,
         "They do not leak out."),
    ])
    s.bugs([
        ("Why one iteration too many?",
         "for (int i = 0; i <= 10; i++) process(i);",
         "<= includes 10: 11 iterations; use i < 10 for ten",
         ["i++ should be ++i", "process needs return", "i must start 1"],
         "Off-by-one."),
        ("Why ConcurrentModificationException?",
         "for (String item : list) {\n  if (item.isEmpty()) list.remove(item);\n}",
         "Structural modification during iteration invalidates the iterator",
         ["item is final", "remove needs index", "list must be array"],
         "Use list.removeIf(String::isEmpty)."),
        ("Why infinite?",
         "int n = 10;\nwhile (n > 0) { System.out.println(n); }",
         "n never changes",
         ["println blocks", "while needs no braces", "n should be final"],
         "Loops must progress toward exit."),
        ("Index bug?",
         "for (int i = 0; i <= items.size(); i++) use(items.get(i));",
         "i == size() is out of range; use i < items.size()",
         ["size is a field", "get needs cast", "i++ skips last"],
         "Valid indexes 0..size()-1."),
        ("Why does continue hang?",
         "int i = 0;\nwhile (i < 10) {\n  if (i == 5) continue;\n  i++;\n}",
         "At i == 5, continue skips i++ forever",
         ["continue exits while", "i == 5 never true", "while needs for header"],
         "Increment before continue or use for."),
        ("What is wrong with this countdown?",
         "for (int i = 5; i >= 0; i--) System.out.println(i);",
         "Nothing: it prints 5 down to 0 and terminates",
         ["Infinite loop", "i-- invalid", "Prints 5 to 1 only"],
         "Signed counters can go below zero to exit."),
    ])
    s.flush()


# ---------------------------------------------------------------- L6 methods
def l6(bank, lid, idx):
    s = Les(bank, lid, idx, ["Java passes everything by value (references are copied).",
                             "Overloads differ by parameter types.",
                             "Varargs collect into an array."])
    for a, b in [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8), (15, 2)]:
        s.out("out-static-method", f"static int add(int x, int y) {{ return x + y; }}\nSystem.out.println(add({a}, {b}));",
              a + b, nd(a + b, a * b, a - b),
              f"add returns x + y, so add({a}, {b}) is {a + b}.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.out("out-pass-by-value", f"static void bump(int x) {{ x += 10; }}\nint n = {a};\nbump(n);\nSystem.out.println(n);",
              a, nd(a, a + 10, 10),
              "Primitives pass by value; the caller's n is unchanged.")
    for vals, newv in [([1, 2, 3], 99), ([5, 6], 0), ([10, 20], 7),
                       ([4, 4], 4), ([9, 8], 1), ([2], 3), ([6, 6], 60), ([3, 1], 30)]:
        s.out("out-reference-param", "static void setFirst(int[] arr, int v) { arr[0] = v; }\n"
              f"int[] a = {{ {', '.join(map(str, vals))} }};\nsetFirst(a, {newv});\nSystem.out.println(a[0]);",
              newv, nd(newv, vals[0], len(vals)),
              "The reference is copied, but it points at the same array, so element changes are visible.")
    for n in [5, 6, 4, 7, 3, 8, 10, 1]:
        import math
        v = math.factorial(n)
        s.out("out-recursion", "static int fact(int n) {\n  return n <= 1 ? 1 : n * fact(n - 1);\n}\n"
              f"System.out.println(fact({n}));", v, nd(v, n * n, v // max(n, 1)),
              f"Recursion down to the base case computes {n}! = {v}.")
    for vals in [[1, 2, 3], [5], [10, 20, 30, 40], [7, 8], [2, 2, 2],
                 [100], [3, 1, 4], [9, 9]]:
        s.out("out-varargs", "static int sum(int... nums) {\n  int t = 0;\n  for (int n : nums) t += n;\n  return t;\n}\n"
              f"System.out.println(sum({', '.join(map(str, vals))}));",
              sum(vals), nd(sum(vals), len(vals), vals[-1]),
              "Varargs collect arguments into an int array the method sums.")
    for a, b in [(3, 9), (10, 2), (5, 5), (7, 1), (100, 99), (8, 8), (4, 12), (6, 3)]:
        s.out("out-overload", "static int max(int a, int b) { return a > b ? a : b; }\n"
              "static double max(double a, double b) { return a > b ? a : b; }\n"
              f"System.out.println(max({a}, {b}));",
              max(a, b), nd(max(a, b), min(a, b), a + b),
              "Int arguments select the int overload at compile time.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-method-call", f"static int twice(int n) {{ return n * 2; }} What is twice(twice({a})) + {b}?",
             4 * a + b, nd(4 * a + b, 2 * a + b, a + b),
             "Inner call first, then the outer doubles again.")
    s.facts("facts-a", [
        ("What does void return type mean?", "No value is returned",
         ["Returns null", "Returns 0", "Never returns"],
         "void methods act via side effects."),
        ("Method overloading requires…", "Different parameter types/count",
         ["Different return only", "Different names", "static modifier"],
         "Return type alone cannot overload."),
        ("What does static on a method mean?",
         "Belongs to the class; no this reference",
         ["Runs once", "Cannot return", "Private"],
         "Call via ClassName.method()."),
        ("Varargs parameter position?", "Must be the last parameter",
         ["First", "Anywhere", "Only parameter"],
         "int... nums collects the tail arguments."),
        ("What must recursive methods have?", "A base case",
         ["A loop", "static", "Varargs"], "Otherwise stack overflow."),
    ])
    s.facts("facts-b", [
        ("Java argument passing is…", "Always pass-by-value (references copied)",
         ["Pass-by-reference for objects", "Pass-by-name", "Mixed by type"],
         "Reassigning a parameter never affects the caller's variable."),
        ("What does @Override guarantee?",
         "Compile error if the method does not override a supertype method",
         ["Faster dispatch", "The method is final", "Documentation only"],
         "It catches signature typos."),
        ("Access modifiers from widest to narrowest?",
         "public, protected, package-private, private",
         ["private, public, protected", "public, private, protected", "protected, public, private"],
         "No modifier means package-private."),
        ("What is a constructor?",
         "Special initialization code with the class name and no return type",
         ["A static method", "A factory only", "The main method"],
         "Constructors run on new."),
        ("Method references like String::length are…",
         "Shorthand for lambdas calling that method",
         ["Reflection", "Static imports", "Generics"],
         "Method references implement functional interfaces."),
    ])
    s.scenarios("scenarios", [
        ("A method must return value plus success. Options?",
         "Return Optional<T>, a result record, or throw for exceptional failure",
         ["Global variables", "Print the result", "Mutate an int parameter"],
         "Java has no out parameters; model results explicitly."),
        ("Utility functions with no state. Declare?",
         "static methods in a utility class with private constructor",
         ["Instance methods on a singleton always", "Interface defaults", "Main method"],
         "Stateless helpers are static."),
        ("Swapping two caller int variables via a method…",
         "Impossible directly; return values or use a holder/array",
         ["Pass by reference keyword", "Use final parameters", "Use varargs"],
         "Pass-by-value prevents caller variable swaps."),
        ("API with many optional settings. Pattern?",
         "Builder pattern or overloaded convenience methods",
         ["Ten-parameter method", "Static fields", "Varargs of objects"],
         "Builders make optional configuration readable."),
        ("Method should not be overridden. Mark?",
         "final", ["static", "private always", "abstract"],
         "final methods cannot be overridden."),
    ])
    s.truths([
        ("Java passes objects by reference.", False,
         "References are passed by value."),
        ("Overloads are resolved at compile time.", True,
         "Based on static argument types."),
        ("A method can return an array or collection of results.", True,
         "Return types are unrestricted."),
        ("Varargs are arrays inside the method.", True,
         "int... is int[] in the body."),
        ("Constructors can be overloaded.", True,
         "Multiple constructors with different parameters."),
        ("static methods can access instance fields directly.", False,
         "No this in static context."),
    ])
    s.bugs([
        ("Why does the caller's variable not change?",
         "static void reset(int score) { score = 0; }\nint s = 50;\nreset(s);",
         "Primitives pass by value; return the new value instead",
         ["reset needs return type int only", "s must be final", "50 too large"],
         "Assign the result: s = reset(s) with an int-returning method."),
        ("What is wrong with this method?",
         "static int add(int a, int b) {\n  int sum = a + b;\n}",
         "Missing return statement; not all paths return int",
         ["sum should be field", "add needs three params", "int cannot hold sum"],
         "Add return sum;."),
        ("Why does reassignment not stick?",
         "static void replace(List<String> list) { list = new ArrayList<>(); }",
         "The parameter reference is a copy; reassigning it does not affect the caller",
         ["List is immutable", "replace must be final", "ArrayList needs import in method"],
         "Mutate the list contents or return the new list."),
        ("Recursion bug?",
         "static int fact(int n) { return n * fact(n - 1); }",
         "No base case: StackOverflowError",
         ["fact must return long always", "n - 1 needs cast", "Recursion banned"],
         "Add if (n <= 1) return 1;."),
        ("Why ambiguous call?",
         "static void show(int x) { }\nstatic void show(long x) { }\nshow(5);",
         "Not ambiguous: int literal picks show(int) exactly",
         ["Ambiguous", "Picks long", "Compile error"],
         "Exact match beats widening."),
        ("What is wrong with this override?",
         "class Base { void draw() { } }\nclass Sub extends Base {\n  @Override void draw(int scale) { }\n}",
         "Different parameters means overload, not override; @Override correctly errors",
         ["draw must return int", "Sub must be final", "@Override is misspelled"],
         "Match the signature exactly."),
    ])
    s.flush()


# ---------------------------------------------------------------- L7 arrays/list
def l7(bank, lid, idx):
    s = Les(bank, lid, idx, ["Array length is a field; List size() is a method.",
                             "ArrayList.remove(int) removes by index.",
                             "Arrays are fixed-size; lists grow."])
    for vals, i in [([4, 7, 9], 1), ([10, 20, 30, 40], 2), ([5], 0),
                    ([8, 6, 4, 2], 3), ([1, 2, 3], 0), ([9, 9, 9, 9], 2),
                    ([3, 1, 4, 1, 5], 4), ([7, 14, 21], 2)]:
        s.out("out-array-index", f"int[] scores = {{ {', '.join(map(str, vals))} }};\nSystem.out.println(scores[{i}]);",
              vals[i], nd(vals[i], vals[0], len(vals)),
              f"Index {i} holds {vals[i]} (zero-based).")
    for vals, extra in [([4, 7], 9), ([1], 2), ([], 5), ([3, 3, 3], 3),
                        ([10, 20], 30), ([8], 8), ([2, 4, 6], 8), ([5, 5], 5)]:
        init = ", ".join(map(str, vals))
        s.out("out-arraylist-add", f"var list = new ArrayList<Integer>(List.of({init}));\nlist.add({extra});\nSystem.out.println(list.size() + \" \" + list.get(list.size() - 1));" if vals else
              f"var list = new ArrayList<Integer>();\nlist.add({extra});\nSystem.out.println(list.size() + \" \" + list.get(list.size() - 1));",
              f"{len(vals) + 1} {extra}",
              sd(f"{len(vals) + 1} {extra}", f"{len(vals)} {extra}",
                 f"{len(vals) + 1} {vals[-1] if vals else extra}", ""),
              "ArrayList grows with add; size and last element reflect the addition.")
    for vals in [[3, 1, 4], [9, 2, 7, 1], [5, 5, 1], [10, 3, 8],
                 [6, 6, 6], [2, 1], [7, 0, 7, 0], [4, 9, 2, 8, 5]]:
        sv = sorted(vals)
        s.out("out-arrays-sort", f"int[] v = {{ {', '.join(map(str, vals))} }};\nArrays.sort(v);\nSystem.out.println(Arrays.toString(v));",
              "[" + ", ".join(map(str, sv)) + "]",
              sd("[" + ", ".join(map(str, sv)) + "]",
                 "[" + ", ".join(map(str, vals)) + "]", str(sv), ""),
              "Arrays.sort sorts in place; Arrays.toString formats elements.")
    for vals, idx in [([10, 20, 30], 1), ([5, 6, 7, 8], 0), ([1, 2, 3], 2),
                      ([9, 9, 9], 1), ([4, 5], 0), ([7, 8, 9, 10], 3),
                      ([2, 4, 6], 1), ([100, 200], 1)]:
        rest = vals[:idx] + vals[idx + 1:]
        s.out("out-list-remove-index", f"var list = new ArrayList<>(List.of({', '.join(map(str, vals))}));\nlist.remove({idx});\nSystem.out.println(list);",
              "[" + ", ".join(map(str, rest)) + "]",
              sd("[" + ", ".join(map(str, rest)) + "]",
                 "[" + ", ".join(map(str, [x for x in vals if x != idx])) + "]",
                 "[" + ", ".join(map(str, vals)) + "]", ""),
              f"remove({idx}) on List<Integer> removes by index, not by value.")
    for vals, val in [([10, 20, 30], 20), ([5, 6, 7], 5), ([1, 2, 3], 3),
                      ([9, 9, 8], 9), ([4, 5], 4), ([7, 8, 9], 8),
                      ([2, 4, 6], 2), ([100, 200], 100)]:
        rest = list(vals); rest.remove(val)
        s.out("out-list-remove-value", f"var list = new ArrayList<>(List.of({', '.join(map(str, vals))}));\nlist.remove(Integer.valueOf({val}));\nSystem.out.println(list);",
              "[" + ", ".join(map(str, rest)) + "]",
              sd("[" + ", ".join(map(str, rest)) + "]",
                 "[" + ", ".join(map(str, vals[:val] + vals[val + 1:])) + "]" if val < len(vals) else "[]",
                 "[" + ", ".join(map(str, vals)) + "]", ""),
              "remove(Integer) removes the first occurrence of the value.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 10, 10], 10),
                    ([2, 4, 6], 4), ([8, 1, 8], 8), ([3, 3, 3, 3], 3),
                    ([9, 7, 5], 5), ([1, 1, 2], 1)]:
        v = vals.index(x) if x in vals else -1
        s.out("out-list-indexof", f"var list = List.of({', '.join(map(str, vals))});\nSystem.out.println(list.indexOf({x}));",
              v, nd(v, vals.count(x), len(vals)),
              f"indexOf returns the first index of {x}, or -1 when absent.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 20], 10),
                    ([2, 4, 6, 8], 5), ([9, 9, 9], 9), ([1, 3, 5], 4),
                    ([7, 14, 21], 14), ([100], 100)]:
        v = str(x in vals).lower()
        s.mc("mc-contains", f"var list = List.of({', '.join(map(str, vals))}); What does list.contains({x}) return?",
             v, sd(v, str(x not in vals).lower(), str(vals.count(x)), "-1"),
             f"contains reports whether {x} is present.")
    s.facts("facts-a", [
        ("Array length access?", "arr.length (field)",
         ["arr.length()", "arr.size()", "arr.count"],
         "Arrays have length field; collections have size() method."),
        ("List.of creates…", "An immutable list",
         ["A mutable ArrayList", "An array", "A set"],
         "Adding to List.of throws UnsupportedOperationException."),
        ("What does new int[5] contain?", "Zeros",
         ["Nulls", "Random values", "Undefined"],
         "Array elements are default-initialized."),
        ("ArrayList growth is…", "Amortized O(1) add with occasional resizing",
         ["O(n) every add", "Fixed capacity", "Linked nodes"],
         "Backing array doubles when full."),
        ("Printing an int[] directly shows…",
         "Something like [I@1a2b3c (type + hash)",
         ["Elements", "Length", "Nothing"],
         "Use Arrays.toString for contents."),
    ])
    s.facts("facts-b", [
        ("Arrays.asList returns…",
         "A fixed-size list backed by the array",
         ["A growable ArrayList", "An immutable list", "A copy"],
         "set works, add/remove throw."),
        ("What exception for arr[arr.length]?", "ArrayIndexOutOfBoundsException",
         ["IndexOutOfRange", "NullPointerException", "IllegalArgument"],
         "Out-of-bounds array access throws it."),
        ("LinkedList strengths?",
         "Efficient insert/remove at ends/iterator position; poor random access",
         ["Fast get(i)", "Small memory", "Sorted order"],
         "ArrayList usually wins in practice."),
        ("What does list.subList do?",
         "Returns a view of a range; changes reflect in the original",
         ["Copies the range", "Sorts the range", "Removes the range"],
         "subList is a backed view."),
        ("Collections.sort versus list.sort?",
         "list.sort(comparator) is the modern instance method",
         ["Only Collections.sort exists", "sort returns new list", "Sorting needs streams"],
         "Both sort in place."),
    ])
    s.scenarios("scenarios", [
        ("Fixed weekday names. Use?", "String array or immutable List.of",
         ["ArrayList with adds", "HashMap", "Queue"],
         "Fixed data suits arrays/immutable lists."),
        ("Growable sequence with random access. Use?", "ArrayList",
         ["LinkedList", "Array with manual resize", "HashSet"],
         "ArrayList is the default list."),
        ("Copying a list so edits do not affect original. Do?",
         "new ArrayList<>(original)", ["var copy = original;", "original.toString()", "Share and be careful"],
         "Copy constructor duplicates elements (shallow)."),
        ("Removing all matching items. Idiom?",
         "list.removeIf(predicate)", ["Remove in enhanced for", "Forward loop no adjust", "Clear list"],
         "removeIf handles iteration safely."),
        ("Exposing internal list from a class safely. Return?",
         "An unmodifiable view or a copy",
         ["The internal list directly", "The array backing", "null"],
         "Prevent external mutation of invariants."),
    ])
    s.truths([
        ("Arrays are fixed-size once created.", True, "Length never changes."),
        ("List.of lists are immutable.", True, "Add throws UnsupportedOperationException."),
        ("ArrayList.remove(1) removes value 1 from List<Integer>.", False,
         "It removes index 1; use Integer.valueOf(1) for value."),
        ("arr.length is a method.", False, "It is a field."),
        ("ArrayList allows null elements.", True, "Unlike List.of."),
        ("Arrays.sort sorts in place.", True, "It returns void."),
    ])
    s.bugs([
        ("Why does this throw?",
         "int[] v = { 1, 2, 3 };\nSystem.out.println(v[3]);",
         "Index 3 out of bounds; valid 0..2",
         ["v needs length 4 declared", "println cannot index", "3 not int"],
         "ArrayIndexOutOfBoundsException."),
        ("Why does add throw?",
         "var list = List.of(1, 2, 3);\nlist.add(4);",
         "List.of is immutable; wrap in new ArrayList<>(List.of(...)) to mutate",
         ["add needs index", "4 must be Integer", "list must be var[]"],
         "Immutable collections reject mutation."),
        ("What did remove actually do?",
         "var list = new ArrayList<>(List.of(10, 20, 30));\nlist.remove(20);",
         "It tried to remove index 20 and threw IndexOutOfBoundsException",
         ["Removed value 20", "Removed nothing", "Cleared list"],
         "Use remove(Integer.valueOf(20)) for value removal."),
        ("Why weird output?",
         "int[] v = { 1, 2, 3 };\nSystem.out.println(v);",
         "Arrays use Object.toString; use Arrays.toString(v)",
         ["v is empty", "println broken", "int[] needs override"],
         "Lists print contents; arrays do not."),
        ("Loop bug?",
         "for (int i = 0; i <= list.size(); i++) use(list.get(i));",
         "i == size() is out of range; use i < list.size()",
         ["size is field", "get needs cast", "i++ skips"],
         "Valid indexes 0..size()-1."),
        ("Why did original change?",
         "var a = new ArrayList<>(List.of(1, 2));\nvar b = a;\nb.add(3);",
         "b aliases the same list; assignment copies the reference",
         ["Lists copy on assignment", "add returns new list", "b must be final"],
         "Copy with new ArrayList<>(a)."),
    ])
    s.flush()


# ---------------------------------------------------------------- L8 map/set
def l8(bank, lid, idx):
    s = Les(bank, lid, idx, ["HashMap/HashSet iteration order is unspecified.",
                             "getOrDefault avoids null checks.",
                             "Sets store unique elements."])
    for pairs, key in [([("Alice", 95), ("Sara", 98)], "Alice"),
                       ([("Mina", 80), ("Omar", 70), ("Lina", 90)], "Lina"),
                       ([("A", 1), ("B", 2)], "B"),
                       ([("cat", 3), ("dog", 4)], "cat"),
                       ([("red", 10), ("blue", 20), ("green", 30)], "green"),
                       ([("x", 7)], "x"),
                       ([("pen", 2), ("book", 5)], "book"),
                       ([("north", 1), ("south", 2)], "north")]:
        puts = "\n".join(f'scores.put("{k}", {v});' for k, v in pairs)
        ans = dict(pairs)[key]
        s.out("out-map-get", f"var scores = new HashMap<String, Integer>();\n{puts}\nSystem.out.println(scores.get(\"{key}\"));",
              ans, nd(ans, len(pairs), 0), f"The key \"{key}\" maps to {ans}.")
    for pairs, key, fallback in [([("Alice", 95)], "Omar", 0), ([("A", 1)], "B", -1),
                                 ([("cat", 3)], "fish", 0), ([("x", 7), ("y", 8)], "z", 99),
                                 ([("red", 1)], "blue", 0), ([("pen", 2)], "pencil", -1),
                                 ([("m", 5)], "o", 0), ([("sun", 1)], "moon", 42)]:
        puts = "\n".join(f'm.put("{k}", {v});' for k, v in pairs)
        s.out("out-getordefault", f"var m = new HashMap<String, Integer>();\n{puts}\nSystem.out.println(m.getOrDefault(\"{key}\", {fallback}));",
              fallback, nd(fallback, 0 if fallback != 0 else -1, len(pairs)),
              f"\"{key}\" is absent, so getOrDefault returns {fallback} instead of null.")
    for vals in [[3, 1, 3, 2, 1], [5, 5, 5], [1, 2, 3, 4], [9, 7, 9, 7, 9],
                 [2, 2], [8, 3, 8, 3, 8, 3], [4, 1, 4, 1, 4], [6, 6, 7, 7]]:
        s.out("out-hashset", f"var set = new HashSet<>(List.of({', '.join(map(str, vals))}));\nSystem.out.println(set.size());",
              len(set(vals)), nd(len(set(vals)), len(vals), 1),
              f"HashSet keeps unique values: {len(set(vals))} distinct.")
    for words in [["a", "b", "a"], ["x", "x", "y", "x"], ["cat", "dog", "cat"],
                  ["red", "blue", "red", "green"], ["one", "two", "one"],
                  ["java", "java", "java"], ["a", "b", "c", "a", "b"], ["sun", "moon", "sun"]]:
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        key = words[0]
        s.out("out-merge-count", "var counts = new HashMap<String, Integer>();\n"
              + "\n".join(f'counts.merge("{w}", 1, Integer::sum);' for w in words)
              + f'\nSystem.out.println(counts.get("{key}"));',
              counts[key], nd(counts[key], len(words), 1),
              "merge inserts 1 for new keys and adds for existing ones: the frequency-count idiom.")
    for pairs, key, val in [([("a", 1)], "a", 99), ([("x", 10)], "y", 20),
                            ([("cat", 3)], "cat", 4), ([("m", 5)], "n", 6),
                            ([("red", 1)], "red", 2), ([("k", 9)], "j", 8),
                            ([("sun", 1)], "sun", 2), ([("p", 7)], "q", 8)]:
        puts = "\n".join(f'm.put("{k}", {v});' for k, v in pairs)
        existing = dict(pairs).get(key)
        result = existing if existing is not None else val
        s.out("out-putifabsent", f"var m = new HashMap<String, Integer>();\n{puts}\nm.putIfAbsent(\"{key}\", {val});\nSystem.out.println(m.get(\"{key}\"));",
              result, nd(result, val if existing is not None else existing or 0, 0),
              "putIfAbsent only inserts when the key is missing; existing values stay.")
    for pairs in [[("a", 1), ("b", 2)], [("x", 10), ("y", 20), ("z", 30)],
                  [("cat", 3), ("dog", 4)], [("m", 5)],
                  [("red", 1), ("blue", 2), ("green", 3)], [("k", 9), ("j", 8)],
                  [("sun", 1), ("moon", 2)], [("p", 7), ("q", 8), ("r", 9), ("s", 10)]]:
        puts = "\n".join(f'm.put("{k}", {v});' for k, v in pairs)
        total = sum(v for _, v in pairs)
        s.out("out-values-sum", f"var m = new HashMap<String, Integer>();\n{puts}\nint total = 0;\nfor (int v : m.values()) total += v;\nSystem.out.println(total);",
              total, nd(total, len(pairs), pairs[0][1]),
              "Summing values does not depend on iteration order.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 20], 10),
                    ([2, 4, 6, 8], 5), ([9, 9, 9], 9), ([1, 3, 5], 4),
                    ([7, 14, 21], 14), ([100], 100)]:
        v = str(x in set(vals)).lower()
        s.mc("mc-set-contains", f"var set = new HashSet<>(List.of({', '.join(map(str, vals))})); What does set.contains({x}) return?",
             v, sd(v, str(x not in set(vals)).lower(), str(vals.count(x)), "-1"),
             f"HashSet membership test for {x}.")
    s.facts("facts-a", [
        ("HashMap.get on missing key returns…", "null",
         ["0", "Throws", "Default value"],
         "Use getOrDefault or containsKey to distinguish."),
        ("What must keys implement well for HashMap?",
         "equals and hashCode consistently",
         ["Comparable always", "toString", "Cloneable"],
         "Hashing uses hashCode; equality resolves collisions."),
        ("LinkedHashMap preserves…", "Insertion order",
         ["Sorted order", "Hash order", "Reverse order"],
         "Use it when iteration order should match insertion."),
        ("TreeMap orders by…", "Natural key ordering or a Comparator",
         ["Insertion", "Hash", "Value"],
         "Sorted map with log-time operations."),
        ("HashSet is backed by…", "A HashMap with dummy values",
         ["A sorted tree", "An array list", "A linked list only"],
         "Set operations delegate to map keys."),
    ])
    s.facts("facts-b", [
        ("computeIfAbsent does what?",
         "Computes and inserts a value only if the key is absent",
         ["Always overwrites", "Removes the key", "Returns null"],
         "Great for lazy initialization of grouped lists."),
        ("Map.of creates…", "An immutable map (up to 10 entries via overloads)",
         ["A HashMap", "A sorted map", "A concurrent map"],
         "Map.ofEntries handles more."),
        ("ConcurrentHashMap is for…",
         "Thread-safe concurrent access without external locking",
         ["Sorted keys", "Immutable maps", "Weak keys"],
         "Use it for shared mutable maps."),
        ("What happens mutating a key after insertion?",
         "Lookup may fail because its hash bucket no longer matches",
         ["Map rehashes automatically", "Nothing", "Exception immediately"],
         "Keys should be effectively immutable."),
        ("entrySet iteration gives…", "Key-value pairs (Map.Entry)",
         ["Keys only", "Values only", "Indexes"],
         "Iterate entrySet when you need both."),
    ])
    s.scenarios("scenarios", [
        ("Counting word frequencies. Idiom?",
         "counts.merge(word, 1, Integer::sum)",
         ["List searched linearly", "HashSet of words", "Sorted array rebuilt"],
         "merge is the concise counting idiom."),
        ("Cache with iteration in insertion order for eviction. Use?",
         "LinkedHashMap with accessOrder or removeEldestEntry",
         ["HashMap hoping order", "TreeMap", "ArrayList of pairs"],
         "LinkedHashMap models LRU caches."),
        ("Membership tests on large ID set. Use?",
         "HashSet.contains", ["List.contains linear", "Map with dummy values manually", "Array search"],
         "Average O(1) membership."),
        ("Grouping items by category into lists. Idiom?",
         "map.computeIfAbsent(key, k -> new ArrayList<>()).add(item)",
         ["Check containsKey then put then get", "Sort then split manually", "Nested maps"],
         "computeIfAbsent initializes groups lazily."),
        ("Shared map updated by many threads. Use?",
         "ConcurrentHashMap", ["HashMap with hope", "TreeMap", "Collections.synchronizedMap always best"],
         "ConcurrentHashMap scales concurrent access."),
    ])
    s.truths([
        ("HashMap iteration order is unspecified.", True,
         "Do not rely on it; use LinkedHashMap/TreeMap for order."),
        ("HashMap allows one null key.", True, "HashSet allows one null element."),
        ("get returns null only for missing keys.", False,
         "A key can map to null value too; containsKey distinguishes."),
        ("Sets reject duplicates silently (add returns false).", True,
         "add reports whether the element was new."),
        ("TreeMap keys must be comparable or use a Comparator.", True,
         "Ordering requires comparison."),
        ("Map.of maps are immutable.", True, "Put throws UnsupportedOperationException."),
    ])
    s.bugs([
        ("Why NullPointerException?",
         "var scores = new HashMap<String, Integer>();\nint s = scores.get(\"Ali\");",
         "get returns null for missing key; unboxing null throws",
         ["scores needs sorting", "\"Ali\" invalid key", "int cannot hold score"],
         "Use getOrDefault(\"Ali\", 0)."),
        ("What is wrong relying on this order?",
         "var m = new HashMap<>(Map.of(\"b\", 2, \"a\", 1));\nfor (var k : m.keySet()) System.out.println(k);",
         "HashMap order is unspecified and may change",
         ["keySet cannot iterate", "Keys must be sorted first", "Map.of is sorted"],
         "Use TreeMap or sort keys explicitly."),
        ("Why does lookup fail after mutation?",
         "var key = new ArrayList<>(List.of(1));\nmap.put(key, \"v\");\nkey.add(2);\nmap.get(key);",
         "Mutating the key changed its hashCode, so the bucket lookup misses",
         ["ArrayList cannot be key", "get needs cast", "map is full"],
         "Use immutable keys."),
        ("What is the equals/hashCode bug?",
         "class Point { int x, y;\n  public boolean equals(Object o) { return o instanceof Point p && x == p.x && y == p.y; }\n  // no hashCode override\n}",
         "Equal objects may have different hashCodes, breaking HashMap/HashSet",
         ["equals must be static", "Point must be record", "instanceof wrong"],
         "Override hashCode consistently, or use a record."),
        ("Why ConcurrentModificationException?",
         "for (var e : map.entrySet()) {\n  if (e.getValue() < 0) map.remove(e.getKey());\n}",
         "Structural modification during iteration",
         ["entrySet is read-only", "remove needs value", "map must be TreeMap"],
         "Collect keys first or use iterator.remove / removeIf on entrySet."),
        ("What does put return confusion cause?",
         "var m = new HashMap<String, Integer>();\nint old = m.put(\"a\", 1);",
         "put returns previous value or null; unboxing null throws",
         ["put returns the new value", "put returns boolean", "put returns void"],
         "Handle the nullable Integer return."),
    ])
    s.flush()


# ---------------------------------------------------------------- L9 generics
def l9(bank, lid, idx):
    s = Les(bank, lid, idx, ["Generics are compile-time type safety; erasure at runtime.",
                             "PECS: producer extends, consumer super.",
                             "Diamond <> infers type arguments."])
    for name, level in [("Sara", 5), ("Ali", 3), ("Mina", 9), ("Omar", 1),
                        ("Lina", 7), ("Karim", 4), ("Nour", 10), ("Hana", 2)]:
        s.out("out-box", "class Box<T> {\n  private T value;\n  Box(T value) { this.value = value; }\n  T get() { return value; }\n}\n"
              f'Box<String> b = new Box<>("{name}");\nSystem.out.println(b.get() + " " + {level});',
              f"{name} {level}", sd(f"{name} {level}", f"{level} {name}", name, ""),
              "Box<String> stores a String; get returns String without a cast.")
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-list-generic", f"List<Integer> nums = new ArrayList<>(List.of({', '.join(map(str, vals))}));\nnums.add({vals[0]});\nSystem.out.println(nums.size() + \" \" + nums.get(nums.size() - 1));",
              f"{len(vals) + 1} {vals[0]}",
              sd(f"{len(vals) + 1} {vals[0]}", f"{len(vals)} {vals[-1]}",
                 f"{len(vals) + 1} {vals[-1]}", ""),
              "List<Integer> is strongly typed; elements unbox to int when needed.")
    for a, b in [(3, 9), (10, 2), (5, 5), (7, 1), (100, 99), (8, 8), (4, 12), (6, 3)]:
        s.out("out-generic-method", "static <T extends Comparable<T>> T max(T a, T b) {\n  return a.compareTo(b) >= 0 ? a : b;\n}\n"
              f"System.out.println(max({a}, {b}));",
              max(a, b), nd(max(a, b), min(a, b), a + b),
              "The bound T extends Comparable<T> guarantees compareTo; T infers as Integer.")
    for vals in [[1, 2.5, 3], [10, 20], [1.5, 2.5], [100, 1, 2],
                 [3, 4, 5], [7.5], [2, 4, 6], [9, 8.5]]:
        total = sum(vals)
        txt = str(int(total)) + ".0" if total == int(total) else repr(total)
        init = ", ".join(str(v) for v in vals)
        s.out("out-wildcard-extends", "static double sum(List<? extends Number> nums) {\n  double t = 0;\n  for (Number n : nums) t += n.doubleValue();\n  return t;\n}\n"
              f"System.out.println(sum(List.of({init})));",
              txt, sd(txt, str(int(total)) if total == int(total) else str(total),
                      str(len(vals)), ""),
              "? extends Number accepts List<Integer>, List<Double>, etc. for reading.")
    for pairs, key in [([("a", 1), ("b", 2)], "b"), ([("x", 10)], "x"),
                       ([("cat", 3), ("dog", 4)], "cat"), ([("m", 5), ("n", 6)], "n"),
                       ([("red", 1), ("blue", 2)], "red"), ([("k", 9)], "k"),
                       ([("sun", 1), ("moon", 2)], "moon"), ([("p", 7), ("q", 8)], "p")]:
        puts = "\n".join(f'map.put("{k}", {v});' for k, v in pairs)
        s.out("out-map-generic", f"Map<String, Integer> map = new HashMap<>();\n{puts}\nSystem.out.println(map.get(\"{key}\") + map.size());",
              dict(pairs)[key] + len(pairs),
              nd(dict(pairs)[key] + len(pairs), dict(pairs)[key], len(pairs)),
              "Map<String, Integer> returns Integer values; unboxing allows arithmetic.")
    for vals in [[1, 2, 3], [5, 6], [10, 20, 30], [7, 8], [2, 4, 6],
                 [9], [3, 1, 4], [8, 8, 8]]:
        s.out("out-stack-generic", "var stack = new ArrayDeque<Integer>();\n"
              + "\n".join(f"stack.push({v});" for v in vals)
              + "\nSystem.out.println(stack.pop() + \" \" + stack.size());",
              f"{vals[-1]} {len(vals) - 1}",
              sd(f"{vals[-1]} {len(vals) - 1}", f"{vals[0]} {len(vals) - 1}",
                 f"{vals[-1]} {len(vals)}", ""),
              "ArrayDeque as a stack is LIFO; pop returns the last pushed.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-type-infer", f"var list = List.of({a}, {b}); What is the type of list.get(0) + list.get(1)?",
             "int", sd("int", "Object", "var", "long"),
             "List.of infers List<Integer>; elements unbox to int for addition.")
    s.facts("facts-a", [
        ("What is type erasure?",
         "Generic type info is removed at compile time; runtime sees raw types",
         ["Types are erased from source", "Generics run slower", "Casts are inserted everywhere visibly"],
         "List<String> and List<Integer> share the List class at runtime."),
        ("PECS stands for…", "Producer Extends, Consumer Super",
         ["Public Extends Class Super", "Producer Equals Consumer Same", "Private Extends, Common Super"],
         "Use ? extends for reading, ? super for writing."),
        ("Why can't you create new T() in generic code?",
         "Erasure means T's constructor is unknown at runtime",
         ["T is always abstract", "new needs a class literal always", "Generics forbid allocation"],
         "Pass a Supplier<T> or Class<T> instead."),
        ("What does the diamond operator do?",
         "Infers type arguments: new ArrayList<>()",
         ["Creates a raw type", "Makes the list immutable", "Sorts elements"],
         "Compiler infers from the assignment context."),
        ("List<Object> versus List<?>?",
         "List<?> is unknown element type; you cannot add (except null)",
         ["Identical", "List<?> accepts any adds", "List<Object> is read-only"],
         "Wildcards restrict writes for safety."),
    ])
    s.facts("facts-b", [
        ("Why are generic arrays forbidden (new T[10])?",
         "Arrays are reified/covariant while generics are erased/invariant; mixing is unsafe",
         ["Arrays are deprecated", "T has no size", "Lists replace arrays"],
         "Use List<T> or (T[]) new Object[10] with care."),
        ("What is a bounded type parameter?",
         "<T extends Number> restricts T to Number subtypes",
         ["T has a maximum value", "T is final", "T is primitive"],
         "Bounds expose supertype methods."),
        ("Autoboxing is…", "Automatic conversion between primitives and wrappers",
         ["Packing lists", "Generic inference", "Casting objects"],
         "int <-> Integer conversions are inserted by the compiler."),
        ("What does @SuppressWarnings(\"unchecked\") do?",
         "Silences unchecked-cast warnings; use sparingly with justification",
         ["Makes casts safe", "Disables generics", "Removes erasure"],
         "It asserts you verified safety manually."),
        ("Comparable<T> versus Comparator<T>?",
         "Comparable is natural ordering in the class; Comparator is external ordering",
         ["Identical", "Comparator is in the class", "Comparable takes two args"],
         "compareTo versus compare(a, b)."),
    ])
    s.scenarios("scenarios", [
        ("A repository for any entity with getId(). Design?",
         "Repository<T extends Entity> or Repository<T> with bound on interface",
         ["Repository of Object with casts", "Copy per entity", "Raw types"],
         "Bounds give type-safe access to getId()."),
        ("Method reads numbers from any numeric list. Signature?",
         "double sum(List<? extends Number> nums)",
         ["sum(List<Number>) only", "sum(List<Object>)", "sum(ArrayList raw)"],
         "? extends accepts List<Integer> etc."),
        ("Method adds integers into a caller list. Signature?",
         "void fill(List<? super Integer> sink)",
         ["fill(List<? extends Integer>)", "fill(List<Number>) only", "fill(Object)"],
         "Consumer super: PECS."),
        ("Storing millions of ints efficiently. Consider?",
         "int[] or a primitive-specialized structure to avoid boxing",
         ["List<Integer> always fine", "List<Object>", "ArrayList raw"],
         "Boxing costs memory and time."),
        ("API returns a list callers must not modify. Return type?",
         "List<T> unmodifiable copy, or unmodifiableList view",
         ["ArrayList concrete always", "Raw List", "T[] internal array"],
         "Program to interfaces; protect invariants."),
    ])
    s.truths([
        ("Generics are checked at compile time.", True,
         "Type errors surface before runtime."),
        ("List<String> is a subtype of List<Object>.", False,
         "Generics are invariant."),
        ("new ArrayList<>() infers type arguments.", True, "Diamond operator."),
        ("You can instantiate T directly in generic code.", False,
         "Erasure prevents new T()."),
        ("? extends Number allows adding Integers.", False,
         "Producer extends is for reading; adds are forbidden."),
        ("Raw types bypass generic checks with warnings.", True,
         "Avoid raw types in new code."),
    ])
    s.bugs([
        ("Why does this not compile?",
         "List<Integer> nums = new ArrayList<>();\nnums.add(\"hello\");",
         "List<Integer> only accepts Integer; String is a type error",
         ["add needs index", "nums must be var", "hello needs cast"],
         "Compile-time type safety is the point."),
        ("What is the heap-pollution risk?",
         "List<String> names = new ArrayList<>();\nList raw = names;\nraw.add(42);\nString s = names.get(0);",
         "Raw type bypass lets an Integer in; the get cast then throws ClassCastException",
         ["raw copies the list", "42 becomes String", "get returns Object always"],
         "Never use raw types."),
        ("Why can't this compile?",
         "static <T> T create() { return new T(); }",
         "Erasure: T's constructor is unknown; pass Supplier<T>",
         ["T must extend Object explicitly", "create must be final", "new needs diamond"],
         "Use a factory parameter."),
        ("What is wrong with this signature?",
         "void addAll(List<? extends Number> list) { list.add(1); }",
         "? extends is producer-only; adds are forbidden (capture of unknown type)",
         ["Number cannot hold int", "add needs index", "list must be ArrayList"],
         "Use List<? super Integer> for consumers."),
        ("Why ClassCastException here?",
         "List<Integer> nums = List.of(1, 2);\nList raw = nums;\nString s = (String) raw.get(0);",
         "The element is Integer; casting to String fails at runtime",
         ["List.of is immutable", "get returns null", "raw is empty"],
         "Generics prevent this when raw types are avoided."),
        ("What is the boxing performance bug?",
         "Long sum = 0L;\nfor (long i = 0; i < 1_000_000; i++) sum += i;",
         "Each += unboxes and reboxes Long; use primitive long accumulator",
         ["sum overflows", "Loop never ends", "Long cannot add"],
         "Prefer primitives in hot loops."),
    ])
    s.flush()


# ---------------------------------------------------------------- L10 Optional
def l10(bank, lid, idx):
    s = Les(bank, lid, idx, ["Optional models absence explicitly; avoid Optional fields/parameters.",
                             "orElse evaluates eagerly; orElseGet lazily.",
                             "map/filter transform without unwrapping."])
    for name, fallback in [(None, "Guest"), ("Mina", "Guest"), (None, "Anonymous"),
                           ("Ali", "Guest"), ("Sara", "Visitor"), (None, "Stranger"),
                           ("Omar", "Guest"), ("Lina", "Member")]:
        decl = "String nickname = null;" if name is None else f'String nickname = "{name}";'
        v = name or fallback
        s.out("out-optional-orelse", f'{decl}\nString display = Optional.ofNullable(nickname).orElse("{fallback}");\nSystem.out.println(display);',
              v, sd(v, fallback if name else "null", "Optional.empty", ""),
              "ofNullable wraps null as empty; orElse supplies the fallback.")
    for name, fallback in [(None, "GUEST"), ("mina", "GUEST"), ("ali", "GUEST"),
                           (None, "ANONYMOUS"), ("sara", "GUEST"), ("omar", "VISITOR"),
                           (None, "STRANGER"), ("lina", "GUEST")]:
        decl = "String name = null;" if name is None else f'String name = "{name}";'
        v = name.upper() if name else fallback
        s.out("out-optional-map", f'{decl}\nString display = Optional.ofNullable(name).map(String::toUpperCase).orElse("{fallback}");\nSystem.out.println(display);',
              v, sd(v, fallback if name else "null", name or "", ""),
              "map transforms the value if present; empty stays empty until orElse.")
    for age in [10, 17, 18, 25, 65, 70, 13, 45]:
        v = str(age) if age >= 18 else "minor"
        s.out("out-optional-filter", f"Optional<Integer> age = Optional.of({age});\n"
              "System.out.println(age.filter(a -> a >= 18).map(Object::toString).orElse(\"minor\"));",
              v, sd(v, "minor" if age >= 18 else str(age), "Optional.empty", ""),
              "filter keeps the value only when the predicate holds.")
    for val, var in [(None, "score"), (5, "score"), (0, "points"), (None, "points"),
                     (42, "score"), (7, "level"), (None, "level"), (100, "score")]:
        decl = f"Integer {var} = null;" if val is None else f"Integer {var} = {val};"
        v = f"{str(val is not None).lower()} {val if val is not None else 0}"
        s.out("out-optional-ispresent", f"{decl}\nvar opt = Optional.ofNullable({var});\n"
              "System.out.println(opt.isPresent() + \" \" + opt.orElse(0));",
              v, sd(v, f"{str(val is None).lower()} {val or 0}", "true 0" if val is None else "false 0", ""),
              "isPresent reports presence; orElse(0) unwraps safely.")
    for name in ["Ada", "Alan", "Grace", "Edsger", "Barbara", "Donald", "Margaret", "Dennis"]:
        s.out("out-optional-tostring", f'System.out.println(Optional.of("{name}"));',
              f"Optional[{name}]", sd(f"Optional[{name}]", name, "Optional.empty", ""),
              "Optional.toString shows Optional[value] for present values.")
    for fallback in ["Guest", "Anonymous", "Visitor", "Stranger", "Member", "User", "Player", "Reader"]:
        s.out("out-orelseget", f'String display = Optional.<String>empty().orElseGet(() -> "{fallback}");\nSystem.out.println(display);',
              fallback, sd(fallback, "Optional.empty", "null", ""),
              "orElseGet computes the fallback lazily via the supplier.")
    for a, b in [(None, None), (5, None), (None, 7), (3, 4),
                 (None, 0), (9, None), (1, 2), (None, 42)]:
        da = "Integer a = null;" if a is None else f"Integer a = {a};"
        db = "Integer b = null;" if b is None else f"Integer b = {b};"
        v = a if a is not None else (b if b is not None else -1)
        s.mc("mc-optional-chain", f"{da} {db} What does Optional.ofNullable(a).or(() -> Optional.ofNullable(b)).orElse(-1) evaluate to?",
             v, nd(v, -1 if v != -1 else 0, 0),
             "or() supplies an alternative Optional when empty; orElse is the final fallback.")
    s.facts("facts-a", [
        ("Optional.of(null) does what?", "Throws NullPointerException",
         ["Returns empty", "Returns Optional[null]", "Returns null"],
         "Use ofNullable when null is possible."),
        ("orElse versus orElseGet?",
         "orElse argument always evaluates; orElseGet supplier runs only if empty",
         ["Identical", "orElseGet is eager", "orElse is lazy"],
         "Use orElseGet for expensive defaults."),
        ("What does Optional.map do on empty?", "Returns empty without calling the function",
         ["Throws", "Calls with null", "Returns null"],
         "Transformations skip absent values."),
        ("orElseThrow with no supplier throws…", "NoSuchElementException",
         ["NullPointerException", "IllegalStateException", "OptionalException"],
         "get() on empty also throws NoSuchElementException."),
        ("Objects.requireNonNull(x, \"msg\") does…",
         "Throws NullPointerException with message if x is null, else returns x",
         ["Returns default", "Logs warning", "Wraps in Optional"],
         "Fail-fast argument validation."),
    ])
    s.facts("facts-b", [
        ("Optional is intended mainly for…", "Return types signaling possible absence",
         ["Fields", "Method parameters", "Collections elements"],
         "Avoid Optional fields/params per JDK guidance."),
        ("What does flatMap do on Optional?",
         "Chains functions that themselves return Optional, avoiding nesting",
         ["Flattens lists", "Unwraps or throws", "Filters"],
         "map would give Optional<Optional<T>>; flatMap flattens."),
        ("NullPointerException messages in modern Java…",
         "Helpfully name the null variable/method (JEP 358)",
         ["Are always empty", "Show stack only", "Require flags"],
         "Helpful NPEs aid debugging."),
        ("What does @Nullable annotation do?",
         "Documents/checks nullability for static analysis tools",
         ["Changes runtime type", "Prevents null assignment", "Generates Optional"],
         "Annotations guide tools like NullAway/Checker."),
        ("OptionalInt is…", "A primitive specialization avoiding boxing",
         ["Optional<Integer> alias", "An int with null", "Deprecated"],
         "OptionalInt/Long/Double avoid wrapper overhead."),
    ])
    s.scenarios("scenarios", [
        ("Finder method may not find a user. Return type?",
         "Optional<User>", ["User or null undocumented", "User with sentinel", "Throw for normal absence"],
         "Optional makes absence explicit in the signature."),
        ("Expensive default computation for absent value. Use?",
         "orElseGet(this::computeDefault)", ["orElse(computeDefault())", "get() in try/catch", "isPresent checks everywhere"],
         "Lazy supplier avoids wasted work."),
        ("Transforming an optional name to uppercase with fallback. Idiom?",
         "opt.map(String::toUpperCase).orElse(\"GUEST\")",
         ["if (opt.isPresent()) ... else ... everywhere", "opt.get().toUpperCase()", "try/catch around get"],
         "map + orElse is declarative and safe."),
        ("Public API must reject null arguments. Guard?",
         "Objects.requireNonNull(arg, \"arg\") at entry",
         ["Assume non-null", "Return null silently", "Catch NPE later"],
         "Fail fast with a clear message."),
        ("Chaining two lookups that each return Optional. Use?",
         "flatMap to avoid nested Optionals",
         ["map then get", "orElse(null) between", "Nested ifs only"],
         "flatMap chains Optional-returning functions."),
    ])
    s.truths([
        ("Optional.ofNullable(null) is empty.", True, "That is its purpose."),
        ("opt.get() is safe without checking.", False,
         "It throws on empty; prefer orElse/map."),
        ("orElse evaluates its argument even when present.", True,
         "Arguments evaluate before the call."),
        ("Optional fields are recommended.", False,
         "Use nullable fields or empty collections instead."),
        ("map on empty Optional returns empty.", True, "Function not called."),
        ("requireNonNull returns the value when non-null.", True,
         "It can wrap assignments."),
    ])
    s.bugs([
        ("Why does this throw?",
         "Optional<String> name = Optional.of(getName()); // getName may return null",
         "Optional.of rejects null; use ofNullable",
         ["getName must return var", "Optional needs import in method", "String cannot wrap"],
         "ofNullable handles possible null."),
        ("What is the anti-pattern?",
         "if (opt.isPresent()) {\n  use(opt.get());\n}",
         "It works but map/ifPresent/orElse express intent without unsafe get",
         ["isPresent is deprecated", "get returns null", "opt must be final"],
         "Prefer opt.ifPresent(this::use)."),
        ("Why is the expensive default always computed?",
         "String s = opt.orElse(computeExpensive());",
         "orElse argument evaluates eagerly; use orElseGet(this::computeExpensive)",
         ["opt is empty always", "computeExpensive is static", "orElse is lazy"],
         "Suppliers defer computation."),
        ("What goes wrong here?",
         "String name = getName();\nSystem.out.println(name.length());",
         "name may be null: NullPointerException",
         ["length is a field", "getName must be static", "println cannot print length"],
         "Null-check or return Optional from getName."),
        ("Why nested Optional?",
         "Optional<Optional<User>> result = opt.map(id -> findUser(id));",
         "map wraps the Optional returned by findUser; use flatMap",
         ["findUser must return User", "map is wrong for ids", "opt must be final"],
         "flatMap flattens Optional-returning functions."),
        ("What is wrong with this parameter?",
         "void greet(Optional<String> name) { }",
         "Optional parameters force callers to wrap; overload or accept nullable with documentation",
         ["Optional cannot be parameter type at all", "greet must return Optional", "name must be final"],
         "Optional is for return types."),
    ])
    s.flush()


# ---------------------------------------------------------------- L11 interfaces
def l11(bank, lid, idx):
    s = Les(bank, lid, idx, ["Calls dispatch on the runtime type.",
                             "Default methods provide shared interface behavior.",
                             "instanceof patterns bind variables safely."])
    for kind, msg in [("Email", "hi"), ("Sms", "yo"), ("Email", "report"),
                      ("Sms", "code"), ("Email", "invoice"), ("Sms", "reminder"),
                      ("Email", "alert"), ("Sms", "update")]:
        s.out("out-dispatch", "interface Notifier { void send(String msg); }\n"
              "class EmailNotifier implements Notifier {\n  public void send(String msg) { System.out.println(\"Email: \" + msg); }\n}\n"
              "class SmsNotifier implements Notifier {\n  public void send(String msg) { System.out.println(\"Sms: \" + msg); }\n}\n"
              f'Notifier notifier = new {kind}Notifier();\nnotifier.send("{msg}");',
              f"{kind}: {msg}", sd(f"{kind}: {msg}", f"Notifier: {msg}", msg, ""),
              "The call dispatches to the implementing class at runtime.")
    for name in ["Ada", "Alan", "Grace", "Edsger", "Barbara", "Donald", "Margaret", "Dennis"]:
        s.out("out-default-method", "interface Greeter {\n  String name();\n"
              "  default String greet() { return \"Hello, \" + name(); }\n}\n"
              "class Person implements Greeter {\n  private final String n;\n"
              "  Person(String n) { this.n = n; }\n  public String name() { return n; }\n}\n"
              f'System.out.println(new Person("{name}").greet());',
              f"Hello, {name}", sd(f"Hello, {name}", name, "Hello, Greeter", ""),
              "The default method uses the abstract name() each class provides.")
    for r in [1, 2, 3, 4, 5, 6, 7, 10]:
        area = 3 * r * r
        s.out("out-abstract", "abstract class Shape {\n  abstract int area();\n}\n"
              "class Circle extends Shape {\n  private final int r;\n"
              "  Circle(int r) { this.r = r; }\n  int area() { return 3 * r * r; }\n}\n"
              f"Shape s = new Circle({r});\nSystem.out.println(s.area());",
              area, nd(area, r * r, 6 * r),
              f"Through the abstract type, Circle.area computes 3*{r}*{r}.")
    for val, is_str in [('"hello"', True), ("42", False), ('"java"', True),
                        ("3.5", False), ('"code"', True), ("true", False),
                        ('"stream"', True), ("100", False)]:
        v = val.strip('"').upper() if is_str else "not string"
        s.out("out-instanceof-pattern", f"Object o = {val};\n"
              "if (o instanceof String s) {\n  System.out.println(s.toUpperCase());\n} else {\n  System.out.println(\"not string\");\n}",
              v, sd(v, "not string" if is_str else val, val.strip('"'), ""),
              "Pattern matching for instanceof tests and binds s in one step.")
    for name, age in [("Ali", 25), ("Sara", 30), ("Mina", 22), ("Omar", 40),
                      ("Lina", 28), ("Karim", 35), ("Nour", 19), ("Hana", 33)]:
        v = f"User[name={name}, age={age}]"
        s.out("out-record", f"record User(String name, int age) {{}}\n"
              f'var u = new User("{name}", {age});\nSystem.out.println(u);',
              v, sd(v, f"User({name}, {age})", name, ""),
              "Records generate toString as Type[component=value, ...].")
    for vals in [[3, 1, 2], [5, 4, 3], [1], [2, 2, 1], [9, 7, 8],
                 [4, 4, 4], [10, 1, 10], [6, 5]]:
        sv = sorted(vals)
        s.out("out-comparable", "record Score(int value) implements Comparable<Score> {\n"
              "  public int compareTo(Score other) { return Integer.compare(value, other.value); }\n}\n"
              f"var scores = new ArrayList<>(List.of({', '.join(f'new Score({v})' for v in vals)}));\n"
              "Collections.sort(scores);\nSystem.out.println(scores.get(0).value() + \" \" + scores.get(scores.size() - 1).value());",
              f"{sv[0]} {sv[-1]}", sd(f"{sv[0]} {sv[-1]}", f"{sv[-1]} {sv[0]}",
                                      f"{vals[0]} {vals[-1]}", ""),
              "Comparable defines natural ordering used by Collections.sort.")
    for a, b in [(2, 3), (5, 1), (10, 10), (7, 2), (4, 9), (6, 6), (1, 8), (12, 3)]:
        s.mc("mc-override", f"class B {{ int f() {{ return {a}; }} }} class D extends B {{ @Override int f() {{ return {b}; }} }} B r = new D(); What is r.f()?",
             b, nd(b, a, a + b), "Dynamic dispatch selects D.f through the base reference.")
    s.facts("facts-a", [
        ("A class can implement…", "Multiple interfaces",
         ["Only one interface", "Two interfaces max", "Interfaces only if abstract"],
         "Multiple interface implementation is standard."),
        ("Abstract classes can contain…",
         "Fields, constructors, and concrete methods",
         ["Only abstract methods", "No fields", "Only static methods"],
         "Unlike interfaces, abstract classes hold state."),
        ("What does sealed class restrict?",
         "Which classes may extend it (permits list)",
         ["Instantiation", "Method overriding only", "Package access"],
         "Sealed hierarchies enable exhaustive switch."),
        ("Records are…",
         "Immutable data carriers with generated equals/hashCode/toString",
         ["Mutable beans", "Interfaces", "Enums"],
         "Record components are final fields with accessors."),
        ("Functional interface has…", "Exactly one abstract method",
         ["No methods", "Only default methods", "Two abstract methods"],
         "Lambdas can implement functional interfaces."),
    ])
    s.facts("facts-b", [
        ("Interface fields are implicitly…", "public static final constants",
         ["private", "Mutable", "Instance fields"],
         "Interfaces cannot hold instance state."),
        ("Override versus overload?",
         "Override: same signature in subclass. Overload: same name, different parameters",
         ["Identical", "Overload is runtime", "Override is compile-time choice"],
         "Dispatch is dynamic for overrides, static for overloads."),
        ("What does super.method() do?",
         "Calls the superclass implementation",
         ["Creates superclass", "Skips override checks", "Calls static method"],
         "Useful to extend rather than replace behavior."),
        ("Enum types are…",
         "Classes with a fixed set of constant instances",
         ["Integers", "Strings", "Interfaces"],
         "Enums can have fields, methods, and constructors."),
        ("What is covariance of return types?",
         "Overrides may return a subtype of the original return type",
         ["Parameters may narrow", "Return type must match exactly always", "Generics only"],
         "Java allows covariant returns."),
    ])
    s.scenarios("scenarios", [
        ("Swappable notification channels. Design?",
         "Notifier interface with Email/Sms implementations",
         ["Switch on channel string everywhere", "Static methods per channel", "Inheritance with shared mutable state"],
         "Interface polymorphism localizes behavior."),
        ("Immutable DTO with value equality. Use?",
         "A record", ["Class with public setters", "Map everywhere", "Array of objects"],
         "Records give immutability and equality."),
        ("Shared base state plus abstract operation. Use?",
         "Abstract class", ["Interface with fields (impossible)", "Static class", "Enum"],
         "Abstract classes hold state and template methods."),
        ("Closed set of shape types with exhaustive handling. Use?",
         "Sealed interface + records + pattern switch",
         ["String type tags", "Open inheritance with default branch", "Reflection"],
         "Sealed hierarchies make exhaustiveness checkable."),
        ("Sorting objects by a field without modifying the class. Use?",
         "Comparator.comparing(...) passed to sort",
         ["Implement Comparable in caller", "Sort strings of fields", "Manual bubble sort"],
         "Comparators provide external ordering."),
    ])
    s.truths([
        ("Interfaces can have default methods.", True, "Since Java 8."),
        ("A class can extend multiple classes.", False,
         "Single class inheritance; multiple interfaces."),
        ("Records are implicitly final.", True, "Records cannot be extended."),
        ("instanceof pattern variable is in scope where the test is true.", True,
         "Flow scoping applies."),
        ("Abstract classes cannot be instantiated.", True,
         "Only concrete subclasses."),
        ("Enum constants are instances of the enum type.", True,
         "Enums are full classes."),
    ])
    s.bugs([
        ("Why does this print the base version?",
         "class B { static String who() { return \"B\"; } }\nclass D extends B { static String who() { return \"D\"; } }\nB r = new D();\nSystem.out.println(r.who());",
         "Static methods are hidden, not overridden; the reference type decides",
         ["r must be D", "who needs @Override", "Static methods dispatch dynamically"],
         "Use instance methods for polymorphism."),
        ("What is wrong here?",
         "interface Notifier { void send(String msg); }\nclass Email implements Notifier {\n  void send(String msg) { }\n}",
         "Interface implementations must be public; package-private is weaker access",
         ["send needs return value", "Email must be record", "msg must be final"],
         "Add public to the implementation."),
        ("Why does equality fail?",
         "class User { String name; }\nvar a = new User(); a.name = \"Ali\";\nvar b = new User(); b.name = \"Ali\";\nSystem.out.println(a.equals(b));",
         "Default equals is reference equality; override equals/hashCode or use a record",
         ["name must be final", "equals needs == ", "User must be static"],
         "Records generate value equality."),
        ("What is the instanceof cast bug?",
         "Object o = \"text\";\nInteger n = (Integer) o;",
         "Casting String to Integer throws ClassCastException; check instanceof first",
         ["o must be var", "Integer cannot hold text length", "Cast needs parentheses"],
         "Use instanceof pattern matching."),
        ("Why does this not compile?",
         "abstract class Shape { abstract int area(); }\nShape s = new Shape();",
         "Abstract classes cannot be instantiated",
         ["area must return double", "Shape needs constructor", "abstract needs final"],
         "Instantiate a concrete subclass."),
        ("What is wrong with this record mutation?",
         "record User(String name, int age) {}\nvar u = new User(\"Ali\", 25);\nu.age = 26;",
         "Record components are final; create a new record with updated values",
         ["age is private only", "Records cannot hold int", "u must be final"],
         "Immutability is the point of records."),
    ])
    s.flush()


# ---------------------------------------------------------------- L12 streams
def l12(bank, lid, idx):
    s = Les(bank, lid, idx, ["Streams are lazy pipelines ending in a terminal operation.",
                             "filter/map/sorted are intermediate; collect/count/reduce terminal.",
                             "Lambdas capture effectively final variables."])
    for vals, cut in [([10, 20, 30, 40], 25), ([5, 15, 25], 15), ([1, 2, 3], 0),
                      ([100, 200], 150), ([7, 14, 21], 20), ([3, 6, 9], 9),
                      ([50, 60, 70], 55), ([2, 4, 8, 16], 5)]:
        v = sum(1 for x in vals if x >= cut)
        s.out("out-filter-count", f"var nums = List.of({', '.join(map(str, vals))});\n"
              f"System.out.println(nums.stream().filter(n -> n >= {cut}).count());",
              v, nd(v, len(vals), 0),
              f"filter keeps elements >= {cut}; count tallies them.")
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        sq = [x * x for x in vals]
        s.out("out-map-join", f"var nums = List.of({', '.join(map(str, vals))});\n"
              "System.out.println(nums.stream().map(n -> String.valueOf(n * n)).collect(Collectors.joining(\",\")));",
              ",".join(map(str, sq)), sd(",".join(map(str, sq)),
                                         ",".join(map(str, vals)), str(sum(sq)), ""),
              "map squares and stringifies; joining concatenates with commas.")
    for vals in [[1, 2, 3, 4], [10, 20, 30], [5, 5], [2, 4, 6, 8],
                 [100, 1], [7, 7, 7], [3, 6, 9], [50, 50]]:
        s.out("out-reduce", f"var nums = List.of({', '.join(map(str, vals))});\n"
              "System.out.println(nums.stream().mapToInt(Integer::intValue).sum());",
              sum(vals), nd(sum(vals), len(vals), vals[-1]),
              "mapToInt creates an IntStream; sum is its terminal reduction.")
    for vals in [[3, 1, 4], [9, 2, 7], [5, 5, 1], [10, 3, 8],
                 [6, 6, 6], [2, 1], [7, 0, 7], [4, 9, 2]]:
        sv = sorted(set(vals))
        s.out("out-distinct-sorted", f"var nums = List.of({', '.join(map(str, vals))});\n"
              "System.out.println(nums.stream().distinct().sorted().toList());",
              "[" + ", ".join(map(str, sv)) + "]",
              sd("[" + ", ".join(map(str, sv)) + "]",
                 "[" + ", ".join(map(str, sorted(vals))) + "]",
                 "[" + ", ".join(map(str, vals)) + "]", ""),
              "distinct removes duplicates; sorted orders; toList collects (Java 16+).")
    for words in [["a", "bb", "ccc"], ["java", "go", "rust"], ["x", "yy"],
                  ["one", "two", "three"], ["cat", "dog", "bird"],
                  ["hi", "hello"], ["a", "b", "c", "d"], ["stream", "lambda"]]:
        v = max(words, key=len)
        s.out("out-max-by", "var words = List.of(" + ", ".join(f'"{w}"' for w in words) + ");\n"
              "System.out.println(words.stream().max(Comparator.comparingInt(String::length)).orElse(\"\"));",
              v, sd(v, words[0], min(words, key=len), ""),
              "max with a length comparator returns the longest word as Optional.")
    for vals, cut in [([1, 2, 3, 4], 2), ([5, 6, 7], 6), ([10, 20], 15),
                      ([2, 4, 6, 8], 4), ([9, 9, 9], 9), ([1, 3, 5], 3),
                      ([7, 14, 21], 14), ([100], 50)]:
        v = str(any(x > cut for x in vals)).lower()
        w = str(all(x > cut for x in vals)).lower()
        s.out("out-anymatch", f"var nums = List.of({', '.join(map(str, vals))});\n"
              f"System.out.println(nums.stream().anyMatch(n -> n > {cut}) + \" \" + nums.stream().allMatch(n -> n > {cut}));",
              f"{v} {w}", sd(f"{v} {w}", f"{w} {v}", "true true", ""),
              "anyMatch needs one success; allMatch needs every element to pass.")
    for vals, cut in [([1, 2, 3, 4], 2), ([5, 6, 7], 6), ([10, 20], 15),
                      ([2, 4, 6, 8], 4), ([9, 9, 9], 9), ([1, 3, 5], 3),
                      ([7, 14, 21], 14), ([100], 50)]:
        v = sum(x for x in vals if x > cut)
        s.mc("mc-stream", f"var nums = List.of({', '.join(map(str, vals))}); What does nums.stream().filter(n -> n > {cut}).mapToInt(Integer::intValue).sum() return?",
             v, nd(v, sum(vals), len(vals)),
             f"filter keeps > {cut}; sum adds them.")
    s.facts("facts-a", [
        ("Intermediate versus terminal operations?",
         "Intermediate (filter/map) are lazy; terminal (collect/count) trigger execution",
         ["Both run immediately", "Terminal are lazy", "Intermediate consume the stream"],
         "Nothing happens until a terminal operation."),
        ("Can a stream be reused after a terminal operation?", "No; streams are single-use",
         ["Yes, always", "Only parallel streams", "After reset()"],
         "Create a new stream from the source."),
        ("What does Collectors.groupingBy produce?",
         "A Map from key to list of elements",
         ["Sorted list", "Unique elements", "Pairs"],
         "groupingBy buckets by classifier function."),
        ("Method reference Integer::intValue is…",
         "Shorthand for x -> x.intValue()",
         ["A static import", "Reflection", "A constructor"],
         "Method references implement functional interfaces."),
        ("What does peek do?", "Observes elements mid-pipeline, mainly for debugging",
         ["Terminates the stream", "Sorts", "Filters"],
         "Avoid peek for business logic side effects."),
    ])
    s.facts("facts-b", [
        ("Parallel streams are…",
         "Fork/join based; only worthwhile for large CPU-bound data with stateless operations",
         ["Always faster", "For I/O", "Required for correctness"],
         "Measure before parallelizing."),
        ("What does reduce(0, Integer::sum) do?",
         "Folds elements starting from identity 0",
         ["Filters zeros", "Counts elements", "Sorts"],
         "Reduction combines elements associatively."),
        ("flatMap on streams…",
         "Maps each element to a stream and flattens them into one",
         ["Sorts nested lists", "Removes duplicates", "Groups"],
         "Useful for nested collections."),
        ("Lambdas can capture…", "Effectively final local variables",
         ["Any mutable local", "Only fields", "Nothing"],
         "Captured locals must not be reassigned."),
        ("IntStream.range(1, 5) produces…", "1, 2, 3, 4",
         ["1..5 inclusive", "0..4", "5 only"],
         "End is exclusive; rangeClosed includes it."),
    ])
    s.scenarios("scenarios", [
        ("Top 3 scores from a list. Stream?",
         "scores.stream().sorted(Comparator.reverseOrder()).limit(3).toList()",
         ["Sort then print all", "max three times", "filter > 90"],
         "sorted + limit expresses top-N."),
        ("Grouping orders by customer. Collector?",
         "Collectors.groupingBy(Order::customerId)",
         ["distinct", "sorted only", "map to ids"],
         "groupingBy builds the map of lists."),
        ("Sum of prices as double without boxing. Use?",
         "mapToDouble(...).sum()", ["map(...).reduce with Double", "forEach into array", "count"],
         "Primitive streams avoid boxing."),
        ("Pipeline with side effects in map. Review?",
         "Avoid; keep stream operations pure, collect results",
         ["Fine always", "Required for parallel", "Faster"],
         "Side effects break parallel/lazy semantics."),
        ("First matching element or default. Idiom?",
         "stream.filter(p).findFirst().orElse(default)",
         ["filter then get(0) on list", "anyMatch then search again", "max"],
         "findFirst returns Optional."),
    ])
    s.truths([
        ("Streams modify their source collection.", False,
         "Pipelines produce new results; source unchanged."),
        ("Intermediate operations are lazy.", True,
         "Execution waits for a terminal operation."),
        ("A stream can be consumed twice.", False, "Single-use."),
        ("filter returns a stream of matching elements.", True, "Predicate-based."),
        ("Collectors.joining concatenates strings.", True,
         "With delimiter/prefix/suffix options."),
        ("Parallel streams guarantee order of side effects.", False,
         "Encounter order is not preserved for unordered operations."),
    ])
    s.bugs([
        ("Why does nothing print?",
         "nums.stream().filter(n -> n > 10).map(n -> n * 2);",
         "No terminal operation, so the lazy pipeline never runs",
         ["filter needs collect first", "map returns void", "nums must be array"],
         "Add .forEach(System.out::println) or collect."),
        ("What is the reuse bug?",
         "var stream = nums.stream();\nstream.count();\nstream.forEach(System.out::println);",
         "Streams are single-use; second terminal operation throws IllegalStateException",
         ["count consumes elements only", "forEach needs parallel", "stream must be final"],
         "Create a fresh stream per pipeline."),
        ("Why does this not compile?",
         "int total = 0;\nnums.forEach(n -> total += n);",
         "Lambdas cannot capture and mutate a local variable",
         ["forEach needs return", "total must be final", "nums must be stream"],
         "Use mapToInt(...).sum() or an AtomicInteger."),
        ("What is wrong with this parallel sum?",
         "var list = new ArrayList<Integer>();\nnums.parallelStream().forEach(list::add);",
         "ArrayList is not thread-safe; concurrent adds corrupt/lose data",
         ["parallelStream cannot forEach", "list must be final", "add returns boolean"],
         "Collect with Collectors.toList() instead."),
        ("Why is peek-based logic fragile?",
         "stream.peek(n -> save(n)).count();",
         "peek is for debugging; optimized pipelines may skip elements (e.g. count shortcut)",
         ["peek is deprecated", "save must return value", "count is intermediate"],
         "Use forEach for side effects."),
        ("What does this grouping miss?",
         "var byLength = words.stream().collect(Collectors.groupingBy(String::length));\nSystem.out.println(byLength.get(99).size());",
         "get(99) returns null for absent key; NPE on size()",
         ["groupingBy needs comparator", "length is field", "Map cannot key by int"],
         "Use getOrDefault(99, List.of())."),
    ])
    s.flush()


# ---------------------------------------------------------------- L13 concurrency
def l13(bank, lid, idx):
    s = Les(bank, lid, idx, ["CompletableFuture chains transform results asynchronously.",
                             "join/get block; prefer composing over blocking.",
                             "Shared mutable state needs synchronization or atomics."])
    for word in ["ready", "done", "loaded", "ok", "result", "value", "data", "answer"]:
        s.out("out-supply-thenapply", f'var task = CompletableFuture.supplyAsync(() -> "{word}");\n'
              "String res = task.thenApply(String::toUpperCase).join();\nSystem.out.println(res);",
              word.upper(), sd(word.upper(), word, "CompletableFuture", ""),
              "thenApply transforms the result; join waits and unwraps it.")
    for a, b in [(1, 2), (10, 20), (5, 5), (7, 8), (100, 1), (3, 4), (9, 9), (6, 7)]:
        s.out("out-completed-future", f"var f = CompletableFuture.completedFuture({a});\n"
              f"System.out.println(f.thenApply(n -> n + {b}).join());",
              a + b, nd(a + b, a, b),
              "completedFuture is already done; thenApply still transforms the value.")
    for a, b in [(3, 4), (10, 5), (7, 8), (1, 1), (12, 3), (9, 9), (6, 7), (20, 2)]:
        s.out("out-thencompose", f"var f = CompletableFuture.supplyAsync(() -> {a})\n"
              f"    .thenCompose(n -> CompletableFuture.supplyAsync(() -> n * {b}));\n"
              "System.out.println(f.join());",
              a * b, nd(a * b, a + b, a),
              "thenCompose chains async steps without nesting futures (flatMap).")
    for fallback in ["fallback", "default", "cached", "empty", "guest", "zero", "none", "retry"]:
        s.out("out-exceptionally", "var f = CompletableFuture.<String>supplyAsync(() -> {\n"
              "  throw new RuntimeException(\"fail\");\n"
              f"}}).exceptionally(ex -> \"{fallback}\");\nSystem.out.println(f.join());",
              fallback, sd(fallback, "fail", "RuntimeException", ""),
              "exceptionally recovers from failure with a fallback value.")
    for a, b in [(1, 2), (10, 20), (5, 5), (7, 8), (100, 1), (3, 4), (9, 9), (6, 7)]:
        s.out("out-allof", f"var f1 = CompletableFuture.supplyAsync(() -> {a});\n"
              f"var f2 = CompletableFuture.supplyAsync(() -> {b});\n"
              "CompletableFuture.allOf(f1, f2).join();\n"
              "System.out.println(f1.join() + \" \" + f2.join());",
              f"{a} {b}", sd(f"{a} {b}", f"{b} {a}", str(a + b), ""),
              "allOf completes when both finish; each join then returns its value.")
    for a, b in [(0, 10), (5, 3), (100, 1), (7, 7), (20, 30), (1, 99), (50, 50), (3, 4)]:
        s.out("out-atomic", f"var counter = new AtomicInteger({a});\n"
              f"counter.addAndGet({b});\nSystem.out.println(counter.get());",
              a + b, nd(a + b, a, b),
              "AtomicInteger updates are thread-safe without explicit locks.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-executor", f"An ExecutorService runs {a} independent tasks on a pool of {b} threads. At most how many run simultaneously?",
             min(a, b), nd(min(a, b), a + b, a * b),
             "Concurrency is capped by both task count and pool size.")
    s.facts("facts-a", [
        ("supplyAsync versus runAsync?",
         "supplyAsync returns a value (Supplier); runAsync returns Void (Runnable)",
         ["Identical", "runAsync returns value", "supplyAsync is synchronous"],
         "Choose by whether a result is produced."),
        ("thenApply versus thenCompose?",
         "thenApply: sync transform. thenCompose: async transform returning a future (flatMap)",
         ["Identical", "thenCompose is sync", "thenApply blocks"],
         "Compose avoids CompletableFuture<CompletableFuture<T>>."),
        ("join versus get?",
         "join throws unchecked CompletionException; get throws checked ExecutionException",
         ["Identical", "get is non-blocking", "join returns Optional"],
         "Both block waiting for completion."),
        ("What is a data race?",
         "Concurrent unsynchronized access with at least one write",
         ["Two threads reading", "Slow thread", "Using atomics"],
         "Races cause visibility/atomicity bugs."),
        ("synchronized ensures…",
         "Mutual exclusion plus memory visibility for the guarded block",
         ["Only speed", "Deadlock freedom", "Fairness always"],
         "Monitors provide both locking and happens-before."),
    ])
    s.facts("facts-b", [
        ("Virtual threads (Java 21) are…",
         "Lightweight threads managed by the JVM, ideal for blocking I/O at scale",
         ["OS threads", "Faster CPU computation", "Deprecated"],
         "Millions of virtual threads are feasible."),
        ("ExecutorService should be…",
         "Shut down when done (try-with-resources in Java 19+)",
         ["Left running forever", "Created per task", "Static always"],
         "Pools hold non-daemon threads that block JVM exit."),
        ("What does volatile guarantee?",
         "Visibility of writes across threads, not atomicity of compound actions",
         ["Atomic increment", "Locking", "Immutability"],
         "volatile int count++ is still racy."),
        ("Deadlock requires…",
         "Circular waiting on locks held by each other",
         ["Two threads only", "Atomics", "Virtual threads"],
         "Consistent lock ordering prevents it."),
        ("ConcurrentHashMap provides…",
         "Thread-safe map operations without external locking",
         ["Sorted keys", "Immutability", "Null keys"],
         "It rejects null keys/values."),
    ])
    s.scenarios("scenarios", [
        ("Fetching three URLs concurrently and combining. Pattern?",
         "supplyAsync each, then allOf / thenCombine",
         ["Sequential blocking gets", "Thread.sleep polling", "Shared mutable list"],
         "Compose futures instead of blocking."),
        ("Shared counter incremented by many threads. Use?",
         "AtomicInteger or LongAdder", ["volatile int ++", "Plain int with hope", "synchronized on Integer"],
         "Atomics make increments safe."),
        ("Blocking I/O for thousands of connections. Modern Java?",
         "Virtual threads per task",
         ["Platform thread per connection", "Single thread polling", "synchronized everything"],
         "Virtual threads scale blocking style."),
        ("Long task must be cancellable. Design?",
         "Check interruption / cancellation flag cooperatively; Future.cancel(true)",
         ["Thread.stop", "Kill the JVM", "Ignore requests"],
         "Cancellation is cooperative."),
        ("Protecting a compound invariant across fields. Use?",
         "A lock (synchronized/ReentrantLock) around all accesses",
         ["volatile per field", "Atomics per field only", "Final fields"],
         "Invariants spanning fields need mutual exclusion."),
    ])
    s.truths([
        ("CompletableFuture chains can recover with exceptionally.", True,
         "exceptionally/handle provide fallbacks."),
        ("volatile makes count++ atomic.", False,
         "Visibility only; increment is read-modify-write."),
        ("join() blocks the calling thread.", True,
         "It waits for completion."),
        ("Virtual threads make CPU-bound code faster.", False,
         "They help blocking I/O scale, not CPU throughput."),
        ("synchronized blocks are reentrant for the holding thread.", True,
         "Monitors can be re-acquired by the owner."),
        ("Immutable objects are inherently thread-safe.", True,
         "No state changes to race on (if safely published)."),
    ])
    s.bugs([
        ("Why is the total unreliable?",
         "int total = 0;\n// two threads each do total++ 1000 times",
         "total++ is read-modify-write; concurrent increments are lost",
         ["int overflows at 2000", "Threads cannot share ints", "++ is not atomic only for long"],
         "Use AtomicInteger or synchronization."),
        ("What is the deadlock pattern?",
         "// Thread 1: lock A, then B\n// Thread 2: lock B, then A",
         "Opposite lock ordering can circularly wait forever",
         ["Locks cannot nest", "Two locks need three threads", "synchronized is unfair"],
         "Use a global lock order."),
        ("Why might this never see the update?",
         "boolean running = true;\n// worker: while (running) { work(); }\n// main: running = false;",
         "Without volatile/synchronization, the worker may cache running forever",
         ["boolean cannot change", "while caches condition always", "main must join first"],
         "Mark running volatile or use AtomicBoolean."),
        ("What is wrong with blocking here?",
         "var result = CompletableFuture.supplyAsync(this::fetch).get();\n// inside an async pipeline thread",
         "Blocking pool threads on futures can starve/deadlock the pool; compose instead",
         ["get returns null", "supplyAsync is synchronous", "fetch must be static"],
         "Chain with thenApply/thenCompose."),
        ("Why does the program not exit?",
         "var pool = Executors.newFixedThreadPool(4);\npool.submit(task);\n// main ends",
         "Pool threads are non-daemon; shutdown the ExecutorService",
         ["Task is infinite", "Pool needs join", "Main must return int"],
         "Use try-with-resources or shutdown()."),
        ("What is the exception-handling gap?",
         "CompletableFuture.runAsync(() -> { throw new RuntimeException(); });\n// nobody joins or handles",
         "The failure is silently swallowed in the future",
         ["runAsync prints stack trace", "RuntimeException cannot throw in lambda", "Future retries"],
         "Attach exceptionally/handle or join."),
    ])
    s.flush()


# ---------------------------------------------------------------- L14 JUnit
def l14(bank, lid, idx):
    s = Les(bank, lid, idx, ["Tests should be fast, isolated, deterministic.",
                             "Parameterized tests run one case per argument set.",
                             "assertThrows verifies exception behavior."])
    for a, b, expected in [(2, 3, 5), (4, 4, 9), (10, 1, 11), (7, 7, 14),
                           (5, 5, 10), (3, 9, 13), (8, 2, 10), (6, 6, 12)]:
        v = "pass" if a + b == expected else "fail"
        s.out("out-assert-equals", "void check(int expected, int actual) {\n"
              "  System.out.println(expected == actual ? \"pass\" : \"fail\");\n}\n"
              f"check({expected}, {a} + {b});",
              v, sd(v, "fail" if v == "pass" else "pass", str(a + b), ""),
              f"assertEquals(expected, actual) passes when both equal {expected}; actual is {a + b}.")
    for a, b in [(0.1 + 0.2, 0.3), (1.0, 1.0), (2.5, 2.5000001), (3.14, 3.15),
                 (0.5, 0.5), (1.1, 1.1000001), (9.99, 9.98), (4.0, 4.0000001)]:
        v = "near" if abs(a - b) < 1e-6 else "far"
        s.out("out-assert-delta", f"double a = {a!r}, b = {b!r};\n"
              "System.out.println(Math.abs(a - b) < 1e-6 ? \"near\" : \"far\");",
              v, sd(v, "far" if v == "near" else "near", "equal", ""),
              "assertEquals(expected, actual, delta) compares doubles with tolerance.")
    for n in [0, 1, 5, 10, 3, 7, 100, 42]:
        s.out("out-assert-throws", "int divide(int a, int b) {\n"
              "  if (b == 0) throw new ArithmeticException(\"/ by zero\");\n  return a / b;\n}\n"
              f"try {{ System.out.println(divide({n}, 0)); }}\ncatch (ArithmeticException e) {{ System.out.println(\"threw\"); }}",
              "threw", sd("threw", "0", str(n), "crash"),
              "assertThrows(ArithmeticException.class, ...) verifies this behavior.")
    for vals in [[3, 1, 2], [5, 4, 3], [1], [2, 2, 1], [9, 7, 8],
                 [4, 4, 4], [10, 1, 10], [6, 5]]:
        sv = sorted(vals)
        s.out("out-assert-iterable", f"var v = new ArrayList<>(List.of({', '.join(map(str, vals))}));\n"
              "Collections.sort(v);\nSystem.out.println(v);",
              "[" + ", ".join(map(str, sv)) + "]",
              sd("[" + ", ".join(map(str, sv)) + "]",
                 "[" + ", ".join(map(str, vals)) + "]", str(sv[0]), ""),
              "assertIterableEquals compares element-by-element in order.")
    for text, sub in [("hello world", "world"), ("java", "av"),
                      ("testing", "test"), ("junit", "unit"),
                      ("banana", "na"), ("program", "gram"),
                      ("learning", "earn"), ("quality", "lit")]:
        v = str(sub in text).lower()
        s.out("out-assert-true", f'System.out.println("{text}".contains("{sub}"));',
              v, sd(v, str(sub not in text).lower(), sub, ""),
              f"assertTrue(text.contains(\"{sub}\")) passes because the substring is present.")
    for vals, cut in [([80, 90, 100], 80), ([50, 60, 70], 60), ([10, 20], 5),
                      ([95, 85, 75, 65], 70), ([100, 100], 100), ([30, 40, 50], 45),
                      ([7, 8, 9], 8), ([60, 60, 60], 60)]:
        passing = sum(1 for v in vals if v >= cut)
        s.out("out-assert-all",
              f"var scores = List.of({', '.join(map(str, vals))});\n"
              f"boolean allPass = scores.stream().allMatch(s -> s >= {cut});\n"
              f"System.out.println(allPass + \" \" + scores.stream().filter(s -> s >= {cut}).count() + \"/\" + scores.size());",
              f"{str(passing == len(vals)).lower()} {passing}/{len(vals)}",
              sd(f"{str(passing == len(vals)).lower()} {passing}/{len(vals)}",
                 f"{str(passing != len(vals)).lower()} {passing}/{len(vals)}",
                 f"true {len(vals)}/{len(vals)}", ""),
              f"assertAll with one executable per score reports every failure; here {passing} of {len(vals)} scores are >= {cut}.")
    for goal, correct, wrong in [
            ("verify two ints are equal", "assertEquals(expected, actual)",
             ["assertSame(expected, actual)", "assertTrue(expected = actual)", "assertArrayEquals(expected, actual)"]),
            ("verify that parsing invalid input throws NumberFormatException",
             "assertThrows(NumberFormatException.class, () -> Integer.parseInt(\"x\"))",
             ["assertEquals(0, Integer.parseInt(\"x\"))", "assertNull(Integer.parseInt(\"x\"))", "assertTrue(Integer.parseInt(\"x\") == 0)"]),
            ("check several related assertions and see all failures at once",
             "assertAll(\"user\", () -> assertEquals(...), () -> assertTrue(...))",
             ["Separate tests are the only option", "assertTrue with && combining everything", "System.out checks"]),
            ("verify a method completes within two seconds",
             "assertTimeout(Duration.ofSeconds(2), () -> work())",
             ["Thread.sleep then assert", "assertTrue(elapsed < 2000) with manual timing only", "@Timeout is for classes only"]),
            ("compare two lists element by element in order",
             "assertIterableEquals(expected, actual)",
             ["assertSame(expected, actual)", "assertTrue(expected == actual)", "assertEquals(expected.size(), actual.size()) alone"]),
            ("verify a result is null",
             "assertNull(result)",
             ["assertEquals(null, result) is the only option", "assertTrue(result.isEmpty())", "assertFalse(result)"]),
            ("run the same test logic over several input/output pairs",
             "@ParameterizedTest with @CsvSource rows",
             ["Copy-pasted @Test methods", "A loop hiding which row failed", "One @Test with printouts"]),
            ("verify two references point to the same object",
             "assertSame(expected, actual)",
             ["assertEquals checks identity", "assertTrue(expected.equals(actual)) checks identity", "assertIterableEquals(expected, actual)"])]:
        s.mc("mc-assert-choice",
             f"In JUnit 5, you want to {goal}. Best approach?",
             correct, wrong,
             "Choose the assertion expressing the intent; failure messages then pinpoint the problem.")
    s.facts("facts-a", [
        ("What annotation marks a test method?", "@Test",
         ["@Fact", "@TestMethod", "@Case"], "JUnit 5 uses @Test from org.junit.jupiter.api."),
        ("assertEquals argument order?", "assertEquals(expected, actual)",
         ["(actual, expected)", "Order irrelevant for messages", "(value, delta)"],
         "Expected first for correct failure messages."),
        ("@BeforeEach runs…", "Before every test method",
         ["Once per class", "After each test", "Only on failure"],
         "@BeforeAll is once per class (static)."),
        ("assertAll does what?",
         "Runs all assertions and reports every failure together",
         ["Stops at first failure", "Runs tests in parallel", "Asserts collections"],
         "Grouped assertions give complete feedback."),
        ("Mockito mocks are…",
         "Test doubles verifying interactions with dependencies",
         ["Database copies", "Slow tests", "Fixtures"],
         "Mocks verify; stubs answer."),
    ])
    s.facts("facts-b", [
        ("Arrange-Act-Assert means…", "Set up, execute, verify",
         ["Sort tests", "Assert first", "Build pattern"],
         "AAA structures readable tests."),
        ("@Disabled does what?", "Skips the test/class with optional reason",
         ["Deletes the test", "Runs it last", "Marks it flaky"],
         "Use sparingly with a reason."),
        ("Testcontainers provides…",
         "Real dependencies (DB etc.) in Docker containers for integration tests",
         ["Mocks", "Coverage", "Parallel running"],
         "Integration tests against real services."),
        ("Coverage measures…",
         "Executed lines/branches, not assertion quality",
         ["Bug absence", "Test speed", "Design quality"],
         "A guide, not a goal."),
        ("A regression test is…",
         "A test pinning a past bug so it cannot return",
         ["A benchmark", "Deleting old tests", "A UI test"],
         "Write from the bug report, keep forever."),
    ])
    s.scenarios("scenarios", [
        ("Bug report with exact crashing inputs. First step?",
         "Write a failing test reproducing it, then fix",
         ["Fix by guessing", "Add logging only", "Close cannot-reproduce"],
         "The test proves the fix."),
        ("Tests pass alone, fail together. Cause?",
         "Shared mutable/static state; isolate tests",
         ["Runner bug", "Too many asserts", "Need sleeps"],
         "Order dependence means non-isolation."),
        ("Service depends on a repository. Test approach?",
         "Inject a fake/mock repository via constructor",
         ["Hit real DB in unit tests", "Static repository", "Skip testing"],
         "DI enables test doubles."),
        ("Flaky time-based test. Fix?",
         "Inject a Clock; remove sleeps",
         ["Increase delays", "Retry until pass", "Delete test"],
         "Deterministic tests are trustworthy."),
        ("Many input/output pairs. JUnit feature?",
         "@ParameterizedTest with @CsvSource/@MethodSource",
         ["Copy-pasted @Test methods", "Loop hiding which row failed", "Console output"],
         "Parameterized cases report independently."),
    ])
    s.truths([
        ("JUnit 5 creates a new test instance per test method by default.", True,
         "PER_METHOD lifecycle provides isolation."),
        ("assertThrows fails if nothing is thrown.", True,
         "That is its purpose."),
        ("@BeforeAll methods must be static (default lifecycle).", True,
         "They run before any instance exists."),
        ("Mocks and stubs are identical.", False,
         "Stubs answer; mocks verify interactions."),
        ("Tests should depend on execution order.", False,
         "Independence prevents flakiness."),
        ("assertEquals on doubles needs a delta.", True,
         "Floating-point comparison requires tolerance."),
    ])
    s.bugs([
        ("Why is this test useless?",
         "@Test void adds() { assertEquals(add(2, 3), add(2, 3)); }",
         "Compares the function to itself; any wrong result passes",
         ["assertEquals needs strings", "add must be static", "@Test needs parameters"],
         "Compare against known expected 5."),
        ("Flakiness source?",
         "@Test void expires() throws Exception {\n  cache.put(\"k\", 1);\n  Thread.sleep(2000);\n  assertFalse(cache.has(\"k\"));\n}",
         "Real time sleeps are slow and timing-sensitive; inject a Clock",
         ["sleep needs interrupt handling only", "cache cannot expire", "assertFalse wrong"],
         "Control time instead of waiting."),
        ("Why never fails?",
         "assertTrue(true);",
         "Tautology; asserts nothing about behavior",
         ["assertTrue needs message", "true is not boolean", "Needs @ParameterizedTest"],
         "Assert on actual outcomes."),
        ("Double comparison bug?",
         "assertEquals(0.3, 0.1 + 0.2);",
         "Exact equality fails for binary floating point; add a delta",
         ["0.3 is not double", "assertEquals cannot take doubles", "Addition banned in tests"],
         "assertEquals(0.3, sum, 1e-9)."),
        ("Why do tests interfere?",
         "private static int counter;\n@Test void a() { assertEquals(1, ++counter); }\n@Test void b() { assertEquals(1, ++counter); }",
         "Static shared state makes results order-dependent",
         ["counter must be final", "Test names clash", "++ invalid in tests"],
         "Use instance state; JUnit isolates instances, not statics."),
        ("Missing in this exception test?",
         "try { divide(1, 0); } catch (ArithmeticException e) { }",
         "Passes silently if nothing throws; use assertThrows",
         ["catch needs variable use", "divide must be async", "try banned in tests"],
         "assertThrows fails when nothing is thrown."),
    ])
    s.flush()


# ---------------------------------------------------------------- L15 SOLID/DI
def l15(bank, lid, idx):
    s = Les(bank, lid, idx, ["Depend on abstractions, not concretions.",
                             "Constructor injection makes dependencies explicit.",
                             "Small interfaces beat fat ones."])
    for name in ["Ada", "Alan", "Grace", "Edsger", "Barbara", "Donald", "Margaret", "Dennis"]:
        s.out("out-ctor-injection", "interface Greeter { String greet(String name); }\n"
              "class FriendlyGreeter implements Greeter {\n"
              "  public String greet(String name) { return \"Hello, \" + name; }\n}\n"
              "class App {\n  private final Greeter greeter;\n"
              "  App(Greeter greeter) { this.greeter = greeter; }\n"
              "  String run(String name) { return greeter.greet(name); }\n}\n"
              f'var app = new App(new FriendlyGreeter());\nSystem.out.println(app.run("{name}"));',
              f"Hello, {name}", sd(f"Hello, {name}", name, "Greeter", ""),
              "Constructor injection supplies the dependency; App depends on the interface.")
    for amount in [100, 250, 50, 999, 10, 75, 300, 42]:
        s.out("out-strategy", "interface PaymentGateway { String pay(int amount); }\n"
              "class CardGateway implements PaymentGateway {\n"
              "  public String pay(int amount) { return \"card:\" + amount; }\n}\n"
              "class OrderService {\n  private final PaymentGateway gateway;\n"
              "  OrderService(PaymentGateway gateway) { this.gateway = gateway; }\n"
              "  String checkout(int amount) { return gateway.pay(amount); }\n}\n"
              f"var service = new OrderService(new CardGateway());\nSystem.out.println(service.checkout({amount}));",
              f"card:{amount}", sd(f"card:{amount}", str(amount), "PaymentGateway", ""),
              "Strategy/DI: OrderService works with any PaymentGateway implementation.")
    for n in [1, 2, 3, 4, 5, 6, 7, 8]:
        s.out("out-singleton-enum", "enum Config { INSTANCE;\n  int value = 42;\n}\n"
              + "\n".join("Config.INSTANCE.value++;" for _ in range(n))
              + "\nSystem.out.println(Config.INSTANCE.value);",
              42 + n, nd(42 + n, 42, n),
              "Enum singleton guarantees one instance; mutations accumulate on it.")
    for name, age in [("Ali", 25), ("Sara", 30), ("Mina", 22), ("Omar", 40),
                      ("Lina", 28), ("Karim", 35), ("Nour", 19), ("Hana", 33)]:
        s.out("out-builder", "class User {\n  private final String name;\n  private final int age;\n"
              "  private User(Builder b) { name = b.name; age = b.age; }\n"
              "  static class Builder {\n    private String name;\n    private int age;\n"
              "    Builder name(String n) { name = n; return this; }\n"
              "    Builder age(int a) { age = a; return this; }\n"
              "    User build() { return new User(this); }\n  }\n"
              "  public String toString() { return name + \":\" + age; }\n}\n"
              f'var u = new User.Builder().name("{name}").age({age}).build();\nSystem.out.println(u);',
              f"{name}:{age}", sd(f"{name}:{age}", f"{age}:{name}", name, ""),
              "Builder pattern constructs immutable objects with readable optional settings.")
    for kind, var in [("email", "channel"), ("sms", "channel"), ("push", "channel"),
                      ("email", "medium"), ("sms", "medium"), ("fax", "channel"),
                      ("push", "medium"), ("email", "route")]:
        label = {"email": "EmailSender", "sms": "SmsSender",
                 "push": "PushSender"}.get(kind, "UnknownSender")
        s.out("out-factory-service",
              "java.util.function.Function<String, String> senderFactory = kind -> switch (kind) {\n"
              "  case \"email\" -> \"EmailSender\";\n"
              "  case \"sms\" -> \"SmsSender\";\n"
              "  case \"push\" -> \"PushSender\";\n"
              "  default -> \"UnknownSender\";\n};\n"
              f"String {var} = \"{kind}\";\nSystem.out.println(senderFactory.apply({var}));",
              label, sd(label, "UnknownSender" if label != "UnknownSender" else "EmailSender",
                        kind, ""),
              "A factory (often wired by the DI container) creates the right implementation for a runtime choice.")
    for tag in ["db", "file", "cache", "conn", "log", "queue", "store", "client"]:
        s.out("out-dispose-scope", "class Resource implements AutoCloseable {\n"
              f"  public void close() {{ System.out.println(\"closed {tag}\"); }}\n}}\n"
              "try (var r = new Resource()) {\n  System.out.println(\"using\");\n}",
              f"using\nclosed {tag}", sd(f"using\nclosed {tag}", f"closed {tag}\nusing", "using", ""),
              "Try-with-resources closes AutoCloseable resources at block exit.")
    for impls, tests in [(2, 3), (3, 2), (1, 5), (4, 4), (2, 2), (5, 1), (3, 3), (2, 4)]:
        s.mc("mc-dip", f"A service depends on an interface with {impls} implementations and {tests} test fakes. How many production implementations must change if the interface gains a method?",
             impls, nd(impls, impls + tests, tests),
             "All implementations (including fakes) must implement the new method; default methods can ease this.")
    s.facts("facts-a", [
        ("S in SOLID?", "Single Responsibility: one reason to change",
         ["Static methods", "Singleton everywhere", "Small classes only"],
         "Cohesive classes change for one actor/reason."),
        ("O in SOLID?", "Open/Closed: open for extension, closed for modification",
         ["Open source", "Optional parameters", "Object-oriented"],
         "Add behavior via new implementations, not edits."),
        ("L in SOLID?", "Liskov Substitution: subtypes must honor base contracts",
         ["Loose coupling", "Lazy loading", "Layered architecture"],
         "Subtypes must be usable wherever the base is."),
        ("I in SOLID?", "Interface Segregation: small focused interfaces",
         ["Inheritance", "Immutability", "Injection"],
         "Clients should not depend on methods they do not use."),
        ("D in SOLID?", "Dependency Inversion: depend on abstractions",
         ["Database first", "Dynamic dispatch", "Delegation"],
         "High-level policy should not depend on low-level details."),
    ])
    s.facts("facts-b", [
        ("Constructor injection benefits?",
         "Explicit dependencies, immutability (final fields), easy testing",
         ["Fewer classes", "Runtime flexibility only", "No interfaces needed"],
         "Dependencies are visible in the signature."),
        ("Service locator anti-pattern?",
         "Pulling dependencies from a registry hides them from signatures",
         ["Using DI containers", "Constructor injection", "Factory methods"],
         "Hidden dependencies hurt testability."),
        ("What is composition over inheritance?",
         "Build behavior by combining objects rather than deep class hierarchies",
         ["Never inherit", "Inherit from many classes", "Use static methods"],
         "Has-a is more flexible than is-a."),
        ("A fat interface forces implementers to…",
         "Stub methods they do not need, violating ISP",
         ["Write faster code", "Use records", "Be abstract"],
         "Split into role interfaces."),
        ("Dependency injection containers (Spring etc.) do what?",
         "Wire object graphs from registrations/configuration",
         ["Compile code", "Replace interfaces", "Manage threads only"],
         "Manual DI is also valid; containers automate wiring."),
    ])
    s.scenarios("scenarios", [
        ("OrderService creates its own SqlRepository. Refactor?",
         "Inject a Repository interface via constructor",
         ["Make repository static", "Subclass OrderService per DB", "Use service locator"],
         "Inversion enables testing and swapping."),
        ("Adding a payment method edits five switch statements. Principle violated?",
         "Open/Closed; use polymorphism via PaymentGateway implementations",
         ["Single Responsibility only", "Liskov", "Interface Segregation"],
         "Extend by adding classes."),
        ("Square extends Rectangle but breaks width/height independence. Violation?",
         "Liskov Substitution",
         ["Open/Closed", "Dependency Inversion", "Interface Segregation"],
         "Subtype breaks base contract expectations."),
        ("One Worker interface with work(), eat(), sleep(); robots forced to stub eat. Fix?",
         "Split into Workable, Feedable interfaces (ISP)",
         ["Default methods throwing", "Abstract class", "Enum"],
         "Segregate by client needs."),
        ("Class handles parsing, business rules, and DB writes. Smell?",
         "Multiple responsibilities; split by reason to change",
         ["Too few methods", "Needs singleton", "Needs inheritance"],
         "SRP: separate parsing, domain, persistence."),
    ])
    s.truths([
        ("Constructor injection allows final dependency fields.", True,
         "Assigned once in the constructor."),
        ("Depending on interfaces aids unit testing.", True,
         "Fakes/mocks substitute implementations."),
        ("SOLID requires a DI framework.", False,
         "Manual wiring applies the same principles."),
        ("Subtypes may strengthen preconditions freely.", False,
         "That violates Liskov; preconditions may only weaken."),
        ("Small interfaces are easier to implement and mock.", True,
         "Interface segregation."),
        ("Composition is generally more flexible than inheritance.", True,
         "Behavior can swap at runtime."),
    ])
    s.bugs([
        ("What is the design bug?",
         "class OrderService {\n  private final SqlRepository repo = new SqlRepository();\n}",
         "Hard-coded concrete dependency; inject a Repository interface",
         ["repo must be static", "final is wrong", "SqlRepository needs parameters"],
         "Dependency inversion enables testing."),
        ("Why is this substitution broken?",
         "class ReadOnlyList extends ArrayList<String> {\n  @Override public boolean add(String s) { throw new UnsupportedOperationException(); }\n}",
         "Subtype breaks the base contract that add works (Liskov violation)",
         ["add must return void", "ArrayList cannot extend", "throw is invalid"],
         "Prefer an unmodifiable view/interface without add."),
        ("What smell is this constructor?",
         "public Service(A a, B b, C c, D d, E e, F f, G g) { }",
         "Too many dependencies suggests the class does too much; split responsibilities",
         ["Constructors cannot have 7 params", "Parameters must be final", "Service must be interface"],
         "Constructor bloat signals SRP violation."),
        ("Why is field injection weaker?",
         "@Autowired private Repository repo;",
         "Hidden dependency, cannot be final, harder to test without container/reflection",
         ["Field injection is faster", "repo must be static", "@Autowired is deprecated syntax"],
         "Prefer constructor injection."),
        ("What is wrong with this interface?",
         "interface Machine { void print(); void scan(); void fax(); void staple(); }",
         "Fat interface forces implementers to stub unused operations (ISP)",
         ["Interfaces cannot have 4 methods", "Methods must be default", "Machine must be class"],
         "Split into role interfaces."),
        ("Why does this change ripple everywhere?",
         "// Adding a report type edits ReportGenerator switch, Validator switch, Exporter switch",
         "Type-switch dispatch violates Open/Closed; use polymorphic implementations",
         ["Switches are slow", "Reports must be enums", "Classes need final"],
         "New type = new class, no edits to existing dispatch."),
    ])
    s.flush()


# ---------------------------------------------------------------- L16 production
def l16(bank, lid, idx):
    s = Les(bank, lid, idx, ["Close resources with try-with-resources.",
                             "Log with context; never swallow exceptions silently.",
                             "Immutable data and fail-fast validation prevent bugs."])
    for tag in ["file", "stream", "db", "socket", "cache", "log", "conn", "reader"]:
        s.out("out-try-with-resources", "class Handle implements AutoCloseable {\n"
              f"  public void close() {{ System.out.println(\"closed {tag}\"); }}\n}}\n"
              "try (var h = new Handle()) {\n  System.out.println(\"working\");\n}",
              f"working\nclosed {tag}", sd(f"working\nclosed {tag}",
                                           f"closed {tag}\nworking", "working", ""),
              "Try-with-resources closes the handle at block exit, even on exceptions.")
    for parts in [["a", "b", "c"], ["hello", " ", "world"], ["1", "2", "3"],
                  ["x"], ["foo", "bar"], ["data", "-", "2024"],
                  ["one", "two", "three", "four"], ["end"]]:
        s.out("out-stringbuilder", "var sb = new StringBuilder();\n"
              + "\n".join(f'sb.append("{p}");' for p in parts)
              + "\nSystem.out.println(sb.toString());",
              "".join(parts), sd("".join(parts), " ".join(parts), parts[0], ""),
              "StringBuilder accumulates appends efficiently.")
    for tag in ["cleanup", "flush", "close", "release", "save", "unlock", "reset", "done"]:
        s.out("out-finally", "try {\n  System.out.println(\"work\");\n"
              f"}} finally {{\n  System.out.println(\"{tag}\");\n}}",
              f"work\n{tag}", sd(f"work\n{tag}", f"{tag}\nwork", "work", ""),
              "finally runs on every exit path.")
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-immutable-list", f"var nums = List.of({', '.join(map(str, vals))});\n"
              "try {\n  nums.add(99);\n} catch (UnsupportedOperationException e) {\n"
              "  System.out.println(\"immutable \" + nums.size());\n}",
              f"immutable {len(vals)}", sd(f"immutable {len(vals)}",
                                           f"immutable {len(vals) + 1}", "99", ""),
              "List.of is immutable; add throws UnsupportedOperationException.")
    for name, city in [("Ada", "London"), ("Alan", "Manchester"), ("Grace", "NYC"),
                       ("Edsger", "Austin"), ("Barbara", "Boston"), ("Donald", "Stanford"),
                       ("Margaret", "Cambridge"), ("Dennis", "Murray Hill")]:
        s.out("out-text-block", 'String msg = """\n'
              f"        Hello, {name}\n        From {city}\n        \"\"\";\n"
              "System.out.print(msg);",
              f"Hello, {name}\nFrom {city}\n",
              sd(f"Hello, {name}\nFrom {city}\n", f"Hello, {name} From {city}",
                 f"        Hello, {name}\n        From {city}\n", ""),
              "Text blocks strip common indentation; the closing delimiter position sets it.")
    for msg in ["config missing", "invalid port", "no connection", "bad format",
                "timeout", "unauthorized", "disk full", "not ready"]:
        s.out("out-rethrow", "void load() {\n  try { throw new IllegalStateException(\""
              + msg + "\"); }\n  catch (RuntimeException e) {\n"
              "    System.out.println(\"log: \" + e.getMessage());\n    throw e;\n  }\n}\n"
              "try { load(); } catch (IllegalStateException e) { System.out.println(\"handled\"); }",
              f"log: {msg}\nhandled", sd(f"log: {msg}\nhandled", "handled",
                                         f"log: {msg}", msg),
              "Log-and-rethrow preserves the exception for the caller to handle.")
    for situation, correct, wrong in [
            ("a database password must reach the deployed app",
             "Inject it from a secret manager / environment, never commit it",
             ["Put it in application.properties in git", "Hard-code it in a constants class", "Log it at startup to verify"]),
            ("an orchestrator must know whether the app can serve traffic",
             "Expose a health/readiness endpoint checking key dependencies",
             ["Return 200 from every route", "Write a log line hourly", "Check process CPU only"]),
            ("a downstream API fails transiently under load",
             "Bounded retries with exponential backoff, jitter, and a circuit breaker",
             ["Retry immediately in a tight loop forever", "Fail the whole app on first error", "Thread.sleep in the request thread for a minute"]),
            ("configuration differs between dev, staging, and production",
             "Externalize config per environment with typed binding and validation",
             ["Recompile with different constants", "Edit code before each deploy", "Use one config for all environments"]),
            ("a file reader is opened in a request handler",
             "try-with-resources so it closes on every path",
             ["Close it manually at the end", "Leave it to the garbage collector", "Make it a static field"]),
            ("you log that a file loaded, with its name and size",
             "Parameterized SLF4J: log.info(\"Loaded {} ({} bytes)\", name, bytes)",
             ["String concatenation built even when disabled", "System.out.println", "Log only on errors"]),
            ("a long task should stop when its caller cancels it",
             "Cooperative cancellation: check interruption / a cancellation flag",
             ["Thread.stop()", "Ignore cancellation", "Restart the JVM"]),
            ("a payment POST may be retried after a timeout",
             "Require an idempotency key so repeats do not double-charge",
             ["Charge again; refunds fix it", "Disable retries at the proxy only", "Use GET for payments"])]:
        s.mc("mc-production-choice",
             f"Production scenario: {situation}. Best practice?",
             correct, wrong,
             "Production code favors explicit resource management, structured observability, and safe failure handling.")
    s.facts("facts-a", [
        ("Try-with-resources requires resources implement…", "AutoCloseable",
         ["Closeable only", "Serializable", "Runnable"],
         "close() is called automatically in reverse order."),
        ("SLF4J parameterized logging looks like…",
         "log.info(\"Loaded {} ({} bytes)\", name, size)",
         ["log.info(\"Loaded \" + name) always best", "System.out.println", "log only exceptions"],
         "Placeholders avoid string building when level is disabled."),
        ("Checked versus unchecked exceptions?",
         "Checked must be declared/caught; unchecked (RuntimeException) need not",
         ["Checked are faster", "Unchecked must be declared", "Identical"],
         "IOException is checked; NullPointerException unchecked."),
        ("What does Objects.requireNonNull do?",
         "Fail-fast null validation with a clear message",
         ["Returns default", "Logs warning", "Wraps Optional"],
         "Validate at API boundaries."),
        ("Records/sealed/text blocks arrived in…",
         "Modern Java (16/17/15 respectively, standardized)",
         ["Java 8", "Java 11 all", "Java 21 all"],
         "Records and sealed classes finalized in Java 17 LTS."),
    ])
    s.facts("facts-b", [
        ("Idempotency means…",
         "Repeating an operation has the same effect as once",
         ["Operations are fast", "No errors", "Results cached forever"],
         "Safe retries require idempotency."),
        ("Circuit breaker purpose?",
         "Stop calling a failing dependency for a cooldown",
         ["Retry forever", "Load balancing", "Thread pooling"],
         "Prevents cascading failures."),
        ("Secrets should live…",
         "In secret managers/environment, never in source control",
         ["In committed config", "In comments", "In plain DB columns"],
         "Rotate and audit secret access."),
        ("What is structured concurrency (preview)?",
         "Treating groups of concurrent tasks as a unit with scoped lifetimes",
         ["Synchronized blocks", "Thread pools", "Parallel streams"],
         "StructuredTaskScope bounds subtask lifetimes."),
        ("Health/readiness endpoints are for…",
         "Orchestrators to gate traffic and restarts",
         ["Unit tests", "Logging", "Authentication"],
         "Readiness reflects ability to serve."),
    ])
    s.scenarios("scenarios", [
        ("File stream must close on exceptions. Pattern?",
         "try (var in = Files.newBufferedReader(path)) { ... }",
         ["Manual close at end", "Finalizer", "Static stream"],
         "Try-with-resources guarantees closing."),
        ("Logging a loaded file with size. Write?",
         "log.info(\"Loaded {} ({} bytes)\", name, bytes)",
         ["String concatenation always", "System.out.println", "Log only errors"],
         "Parameterized logging is efficient and structured-ish."),
        ("Transient network failures. Strategy?",
         "Bounded retry with exponential backoff + jitter, idempotent operations",
         ["Retry immediately forever", "Fail first time always", "Thread.sleep in caller"],
         "Backoff protects the dependency."),
        ("Configuration per environment. Approach?",
         "Externalized config (env vars/files) with typed binding and validation",
         ["Hard-code per build", "Edit code per deploy", "One config for all"],
         "Same artifact promoted across environments."),
        ("Exception caught, logged, must propagate. Pattern?",
         "Log with context and rethrow (or wrap with cause)",
         ["Swallow silently", "Return null", "Wrap without cause"],
         "Preserve cause chain for diagnosis."),
    ])
    s.truths([
        ("Try-with-resources closes in reverse declaration order.", True,
         "Like stack unwinding."),
        ("Catching Exception and ignoring it is safe.", False,
         "It hides bugs and data loss."),
        ("Text blocks strip incidental indentation.", True,
         "Based on closing delimiter position."),
        ("List.of lists reject null elements.", True,
         "Immutable collections forbid nulls."),
        ("Retries should use backoff.", True, "Protects failing dependencies."),
        ("Secrets in private repos are safe.", False,
         "History and access leaks happen; use secret managers."),
    ])
    s.bugs([
        ("Resource bug?",
         "var reader = Files.newBufferedReader(path);\nprocess(reader);\nreader.close();",
         "If process throws, close is skipped; use try-with-resources",
         ["newBufferedReader needs await", "reader must be static", "close needs argument"],
         "try (var reader = ...) { ... }"),
        ("Why is this log line wasteful?",
         "log.debug(\"Loaded \" + fileName + \" (\" + bytes + \" bytes)\");",
         "String built even when debug disabled; use placeholders {}",
         ["log.debug cannot take strings", "bytes must be String", "Concatenation is illegal"],
         "log.debug(\"Loaded {} ({} bytes)\", fileName, bytes);"),
        ("What does wrapping without cause lose?",
         "catch (IOException e) {\n  throw new RuntimeException(\"load failed\");\n}",
         "The original exception and stack; pass e as cause",
         ["The message", "The type only", "Nothing"],
         "throw new RuntimeException(\"load failed\", e);"),
        ("Dangerous catch?",
         "try { save(); } catch (Exception e) { }",
         "Silently swallows all failures",
         ["catch(Exception) invalid", "save cannot throw", "It retries"],
         "Handle specific exceptions; log and rethrow others."),
        ("Sync-over-async style bug in Java?",
         "var result = future.get(); // blocking a scarce pool thread in a pipeline",
         "Blocking pool threads can starve/deadlock; compose futures instead",
         ["get returns null", "future must be static", "It runs twice"],
         "Chain with thenApply/thenCompose."),
        ("Harmful retry?",
         "while (true) {\n  try { return callApi(); } catch (Exception e) { }\n}",
         "Infinite tight retry hammers the service; bound attempts with backoff",
         ["catch needs variable use", "return in try invalid", "callApi must be async"],
         "Bounded retries, backoff, circuit breaker."),
    ])
    s.flush()


_BUILDERS = [l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l11, l12, l13, l14, l15, l16]


def build(bank, lessons):
    for idx, (lid, _name) in enumerate(lessons):
        _BUILDERS[idx](bank, lid, idx)
