#!/usr/bin/env python3
"""C++ mastery bank. Output snippets are statement blocks using std::cout
explicitly (common headers assumed, no using-directive assumed).
verify() compiles every outputPrediction snippet from the pool in one
g++ harness and compares captured stdout with the stored answer."""

COURSE_ID = "cpp"
PREFIX = "cpp"
_POOL = []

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
    s = Les(bank, lid, idx, ["Trace each << from left to right.",
                             "cout adds nothing you did not ask for.",
                             "Check exactly where spaces and newlines come from."])
    for a, b in [("Build", "Apps"), ("Code", "Daily"), ("Ship", "It"),
                 ("Learn", "C++"), ("Stay", "Curious"), ("Write", "Tests"),
                 ("Read", "Docs"), ("Fix", "Bugs")]:
        s.out("out-chain", f'std::cout << "{a}" << " " << "{b}";',
              f"{a} {b}", sd(f"{a} {b}", f"{a}{b}", f"{a}  {b}", f'"{a}" "{b}"'),
              "Chained << insertions print in order; the middle string supplies the single space.")
    for a, b, op in [(6, 7, "*"), (15, 4, "+"), (20, 6, "-"), (9, 3, "*"),
                     (100, 58, "-"), (12, 5, "+"), (8, 8, "*"), (45, 9, "-")]:
        v = eval(f"{a}{op}{b}")
        s.out("out-expr", f"std::cout << {a} {op} {b};", v, nd(v, a, b),
              f"cout prints the value of the expression {a} {op} {b}, which is {v}.")
    for a, b in [("Ready", "Set"), ("One", "Two"), ("Start", "Stop"),
                 ("Open", "Close"), ("Push", "Pull"), ("Save", "Load"),
                 ("Build", "Run"), ("Test", "Ship")]:
        s.out("out-newline", f'std::cout << "{a}" << std::endl << "{b}";',
              f"{a}\n{b}", sd(f"{a}\n{b}", f"{a} {b}", f"{a}{b}", f"{b}\n{a}"),
              "std::endl inserts a newline (and flushes), so the words land on separate lines.")
    for ch, n in [("A", 1), ("B", 2), ("x", 3), ("M", 5), ("a", 2),
                  ("Z", 0), ("k", 4), ("P", 7)]:
        v = ord(ch) + n
        s.out("out-char", f"std::cout << '{ch}' + {n};", v,
              sd(v, chr(v) if 32 < v < 127 else "?", ord(ch), n),
              f"'{ch}' is promoted to its character code {ord(ch)} in arithmetic, so the result is the integer {v}, printed as a number.")
    for expr, v in [("true", "1"), ("false", "0"), ("3 > 2", "1"),
                    ("2 > 3", "0"), ("5 == 5", "1"), ("5 != 5", "0"),
                    ("!false", "1"), ("!true", "0")]:
        s.out("out-bool", f"std::cout << ({expr});", v,
              sd(v, "true" if v == "1" else "false",
                 "false" if v == "1" else "true", "bool"),
              "Without std::boolalpha, cout prints a bool as 1 or 0.")
    for w, prec in [(2.5, 2), (3.14159, 2), (1.5, 3), (9.876, 1),
                    (0.125, 2), (7.0, 2), (12.345, 2), (4.5678, 3)]:
        txt = f"{w:.{prec}f}"
        s.out("out-format",
              f"std::cout << std::fixed << std::setprecision({prec}) << {w};",
              txt, sd(txt, str(w), f"{w:.{prec + 1}f}", f"{w:.0f}"),
              f"std::fixed with setprecision({prec}) prints exactly {prec} digits after the decimal point, rounding as needed.")
    for a, b, c in [(2, 3, 4), (5, 5, 5), (10, 1, 2), (7, 8, 9),
                    (3, 3, 3), (6, 2, 1), (4, 9, 2), (8, 1, 6)]:
        s.mc("mc-expr", f"What value does the expression {a} + {b} * {c} have in C++?",
             a + b * c, nd(a + b * c, (a + b) * c, a * b + c),
             f"Multiplication binds tighter than addition: {b} * {c} first, then add {a}.")
    s.facts("facts-a", [
        ("Which header declares std::cout?", "#include <iostream>",
         ["#include <stdio.h>", "#include <console>", "#include <stream>"],
         "std::cout is declared in <iostream>."),
        ("What does the << operator do with std::cout?", "Inserts a value into the output stream",
         ["Shifts bits left in cout", "Reads input from the keyboard", "Compares two values"],
         "For streams, << is the insertion operator."),
        ("Which statement prints a newline and flushes the stream?",
         "std::cout << std::endl;", ["std::cout << std::flushln;",
         "std::endl << std::cout;", "std::cout >> std::endl;"],
         "std::endl writes '\\n' and flushes; the stream stays on the left of <<."),
        ("How do you print the text Hi without a trailing newline?",
         'std::cout << "Hi";', ['std::cout << "Hi" << std::endl;',
         'std::print("Hi\\n");', 'std::cout >> "Hi";'],
         "Plain insertion prints exactly the characters given; nothing is added."),
        ("What is std::cout, technically?", "An object of type std::ostream",
         ["A function", "A keyword", "A macro"],
         "cout is a global std::ostream object connected to standard output."),
    ])
    s.facts("facts-b", [
        ("Which escape sequence inside a string prints a tab?", "\\t",
         ["\\tab", "/t", "\\s"], "\\t is the horizontal tab escape."),
        ("What does std::cerr differ from std::cout in?", "It writes to the standard error stream, unbuffered by default",
         ["It only prints errors automatically", "It cannot print numbers", "It writes to a file"],
         "cerr targets stderr and is unit-buffered, so messages appear promptly."),
        ("Which manipulator makes cout print true/false for bools?",
         "std::boolalpha", ["std::showbool", "std::truefalse", "std::alpha"],
         "std::boolalpha switches bool output to the words true and false."),
        ("What does std::setw(6) do?", "Pads the next printed item to a field width of 6",
         ["Sets width for all future output", "Prints 6 spaces", "Limits output to 6 characters"],
         "setw applies to the next item only and pads, it never truncates."),
        ("Which line reads a word into std::string name?", "std::cin >> name;",
         ["std::cin << name;", "std::cout >> name;", "std::read(name);"],
         "The extraction operator >> reads from std::cin into the variable."),
    ])
    s.scenarios("scenarios", [
        ("A progress bar updates one line many times per second. Which ending avoids the cost of flushing every update?",
         "Print '\\r' and flush only occasionally, not std::endl each time",
         ["Use std::endl after every update", "Use std::cerr for the bar", "Restart the program each frame"],
         "std::endl flushes, which is expensive in a tight loop; '\\n' or '\\r' plus rare flushes is faster."),
        ("Your program prints a table of prices and columns misalign when values grow. Best fix?",
         "Use std::setw and std::left/std::right to fix column widths",
         ["Add more spaces manually", "Print each price twice", "Use std::endl between columns"],
         "Field-width manipulators keep columns aligned regardless of value size."),
        ("A diagnostic message must appear even if the program then crashes. Where should it go?",
         "std::cerr, which is unbuffered by default",
         ["std::cout with no flush", "A string variable", "std::clog without flushing"],
         "Unbuffered stderr survives a crash that would lose buffered stdout."),
        ("Output looks right in a terminal but is delayed when piped to a file. Why?",
         "cout is fully buffered when not attached to a terminal",
         ["The file is locked", "endl stops working in pipes", "The compiler removed the prints"],
         "Buffering mode changes with the destination; flush when timing matters."),
        ("You need the literal text 100% followed by a newline, cheaply, in a hot loop. Best choice?",
         'std::cout << "100%\\n";', ['std::cout << "100%" << std::endl;',
         'printf with %s and a flush', 'std::cerr << "100%\\n";'],
         "'\\n' writes the newline without the flush std::endl forces."),
    ])
    s.truths([
        ("std::cout << \"Hi\"; automatically adds a newline.", False,
         "Insertion prints exactly what you pass; add '\\n' or std::endl yourself."),
        ("Chained insertions like cout << a << b evaluate left to right.", True,
         "<< is left-associative and each insertion returns the stream."),
        ("std::endl and '\\n' do exactly the same thing.", False,
         "std::endl also flushes the stream buffer."),
        ("cout can print an int without converting it to a string first.", True,
         "operator<< has overloads for arithmetic types."),
        ("Writing using namespace std; is required before using cout.", False,
         "You can always write std::cout; the using-directive is optional."),
        ("std::setw stays in effect for every following item.", False,
         "Field width resets after the next formatted item."),
    ])
    s.bugs([
        ("What is wrong with this line?", 'std::cout >> "Hello";',
         ">> is extraction (input); output needs <<",
         ["The string needs single quotes", "cout cannot print text", "A semicolon is missing"],
         "The operator direction is reversed: << inserts into cout."),
        ("This prints nothing visible. Why?", "std::cout << \"Hi\"",
         "The statement is missing its terminating semicolon, so it does not compile",
         ["Hi needs to be a variable", "cout needs std::endl to print", "The quotes should be single"],
         "Every expression statement ends with a semicolon; without it compilation fails."),
        ("Why does this fail to compile?", "std::cout << 'Hello';",
         "Multi-character text needs double quotes; single quotes are for one char",
         ["cout cannot print the word Hello", "Hello is a reserved word", "<< cannot take text"],
         "'Hello' is a multi-character literal, not a string."),
        ("The output is one long line instead of two. What is missing?",
         'std::cout << "Ready";\nstd::cout << "Set";',
         "A newline ('\\n' or std::endl) between the two insertions",
         ["A second semicolon", "std::flush at the start", "Parentheses around Ready"],
         "cout adds no separator or newline on its own."),
        ("Why does this print 72 instead of H?", "std::cout << 'H' + 0;",
         "Arithmetic promotes the char to its integer code before printing",
         ["H is stored as 72 in the source file", "cout always prints numbers", "+ converts text to a number string"],
         "'H' + 0 is int arithmetic, so the integer overload of << is chosen."),
        ("This line does not compile in a file with no using-directive. Fix?",
         'cout << "Hi";', "Qualify it as std::cout (or add a using declaration)",
         ["Rename cout to print", "Add parentheses: cout(\"Hi\")", "Include <stdio.h>"],
         "cout lives in namespace std; unqualified lookup fails without a using."),
    ])
    s.flush()


# ---------------------------------------------------------------- L2 ints
def l2(bank, lid, idx):
    s = Les(bank, lid, idx, ["Track the variable's value after each statement.",
                             "Integer division truncates toward zero.",
                             "Watch whether ++ runs before or after the value is used."])
    for name, a, b in [("score", 8, 5), ("coins", 20, 7), ("lives", 3, 2),
                       ("points", 45, 15), ("gems", 12, 9), ("stars", 6, 6),
                       ("keys", 9, 4), ("tokens", 30, 12)]:
        s.out("out-arith", f"int {name} = {a};\nstd::cout << {name} + {b};",
              a + b, nd(a + b, a, b, a - b),
              f"{name} holds {a}; printing {name} + {b} shows {a + b} and does not change {name}.")
    for a, op, b in [(10, "+=", 5), (20, "-=", 6), (4, "*=", 3), (30, "/=", 4),
                     (17, "%=", 5), (7, "+=", 8), (50, "-=", 19), (6, "*=", 7)]:
        v = {"+=": a + b, "-=": a - b, "*=": a * b, "/=": a // b, "%=": a % b}[op]
        s.out("out-compound", f"int n = {a};\nn {op} {b};\nstd::cout << n;",
              v, nd(v, a, b),
              f"n {op} {b} is shorthand for n = n {op[0]} {b}, giving {v} (integer arithmetic).")
    for a in [5, 9, 12, 3, 20, 7, 15, 1]:
        s.out("out-postinc", f"int n = {a};\nstd::cout << n++ << \" \" << n;",
              f"{a} {a + 1}", sd(f"{a} {a + 1}", f"{a + 1} {a + 1}",
                                  f"{a} {a}", f"{a + 1} {a}"),
              "Post-increment yields the old value for printing, then increments n.")
    for a in [5, 9, 12, 3, 20, 7, 15, 1]:
        s.out("out-preinc", f"int n = {a};\nstd::cout << ++n << \" \" << n;",
              f"{a + 1} {a + 1}", sd(f"{a + 1} {a + 1}", f"{a} {a + 1}",
                                      f"{a} {a}", f"{a + 1} {a}"),
              "Pre-increment increments first, so both printed values are the new one.")
    for a, b in [(17, 5), (20, 6), (7, 2), (100, 9), (13, 4), (50, 8),
                 (9, 9), (31, 7)]:
        s.out("out-divmod",
              f"std::cout << {a} / {b} << \" \" << {a} % {b};",
              f"{a // b} {a % b}",
              sd(f"{a // b} {a % b}", f"{a / b} {a % b}", f"{a % b} {a // b}",
                 f"{a // b + 1} {a % b}"),
              f"Integer division truncates: {a} / {b} is {a // b} with remainder {a % b}.")
    for a, b in [(-7, 2), (-17, 5), (7, -2), (-9, 4), (-20, 6), (13, -4),
                 (-1, 3), (-100, 9)]:
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        r = a - q * b
        s.out("out-negdiv", f"std::cout << {a} / {b} << \" \" << {a} % {b};",
              f"{q} {r}", sd(f"{q} {r}", f"{q - 1} {r + b}", f"{q} {-r}",
                             f"{-q} {r}"),
              "C++ integer division truncates toward zero, and the remainder takes the dividend's sign.")
    for a in [0, 1, 2, 5, 10, 100, 255, 1000]:
        v = (a - 1) % (2 ** 32)
        s.out("out-unsigned",
              f"unsigned int n = {a};\nstd::cout << n - 1;", v,
              nd(v, a - 1, 0),
              "Unsigned arithmetic wraps modulo 2^32, so subtracting 1 from "
              f"{a} gives {v}." if a == 0 else
              f"n - 1 is ordinary unsigned subtraction here: {v}.")
    for a, b, c in [(2, 3, 4), (10, 2, 3), (5, 4, 2), (1, 2, 3),
                    (8, 3, 2), (4, 4, 4), (9, 1, 5), (6, 7, 2)]:
        s.mc("mc-prec", f"In C++, what is the value of {a} + {b} << {c}?",
             (a + b) << c, nd((a + b) << c, a + (b << c), (a << c) + b),
             f"Addition binds tighter than shift, so ({a} + {b}) << {c} = {(a + b) << c}.")
    s.facts("facts-a", [
        ("Which declaration creates an int named age holding 30?",
         "int age = 30;", ["int age == 30;", "age int = 30;", "integer age = 30;"],
         "Type, name, then = and the initial value."),
        ("What does const int MAX = 100; guarantee?",
         "MAX cannot be assigned a new value after initialization",
         ["MAX is stored in ROM always", "MAX must be 100 in every program", "MAX is visible in all files"],
         "const makes the object read-only through that name."),
        ("Which type is guaranteed to hold at least 32 bits?",
         "long is at least 32 bits; int is at least 16",
         ["short is at least 32 bits", "char is at least 32 bits", "bool is at least 32 bits"],
         "The standard sets minimum widths: char 8, short 16, int 16, long 32, long long 64."),
        ("What is the value of 5 / 2 in C++?", "2",
         ["2.5", "3", "2.0"], "Both operands are int, so the result is truncated int division."),
        ("Which literal has type long long?", "42LL",
         ["42L", "42.0", "'42'"], "The LL suffix makes an integer literal long long."),
    ])
    s.facts("facts-b", [
        ("What happens on signed int overflow in C++?",
         "It is undefined behavior", ["It wraps to negative", "It throws an exception", "It saturates at INT_MAX"],
         "Signed overflow is UB; unsigned overflow is defined to wrap."),
        ("What does auto count = 5; deduce for count?", "int",
         ["long", "double", "unsigned int"], "The literal 5 has type int, so count is int."),
        ("Which initialization rejects narrowing, e.g. int x{2.5};?",
         "Braced (list) initialization", ["Copy initialization", "Assignment", "C-style cast"],
         "List initialization makes narrowing conversions ill-formed."),
        ("What is sizeof(char) in C++?", "1",
         ["It depends on the platform", "8", "2"],
         "sizeof measures in chars, so sizeof(char) is 1 by definition."),
        ("Which operator gives the remainder of integer division?", "%",
         ["/", "mod", "%%"], "% is the remainder operator for integers."),
    ])
    s.scenarios("scenarios", [
        ("A counter of website hits may exceed two billion. Best type?",
         "long long (or std::int64_t)", ["int", "short", "float"],
         "A 64-bit integer holds far more than any realistic hit count exactly."),
        ("You store a percentage that must never be negative and do subtraction that could go below zero. Safer choice?",
         "Use a signed type and check the range, avoiding unsigned wrap surprises",
         ["Use unsigned so negatives become huge positives", "Use char", "Use bool"],
         "Unsigned wrap turns small negatives into huge values, hiding bugs."),
        ("A loop index compares against vector.size(). Cleanest fix for sign-compare warnings?",
         "Use std::size_t for the index or a range-based for",
         ["Cast size() to int everywhere", "Make the vector smaller", "Disable all warnings"],
         "Matching the unsigned size type, or range-for, removes the mismatch."),
        ("Money amounts in cents must add up exactly. Best representation?",
         "Integer cents in a 64-bit int", ["double dollars", "float dollars", "A string"],
         "Integers are exact; binary floating point cannot represent most cent values."),
        ("A variable is set once from a config file and must not change later. Declare it?",
         "const, initialized from the config value",
         ["static with no initializer", "volatile", "A macro"],
         "const documents and enforces the set-once intent."),
    ])
    s.truths([
        ("In C++, 7 / 2 equals 3.", True, "Integer division truncates the .5 away."),
        ("n++ and ++n always produce the same printed value.", False,
         "Post-increment yields the old value; pre-increment yields the new one."),
        ("Unsigned int arithmetic wraps around instead of overflowing.", True,
         "Unsigned results are reduced modulo 2^N by definition."),
        ("int x; gives x the value 0 automatically inside a function.", False,
         "A local int without an initializer holds an indeterminate value."),
        ("5 % 2 is 1 in C++.", True, "5 = 2*2 + 1, so the remainder is 1."),
        ("Comparing int and unsigned int converts the int to unsigned.", True,
         "The usual arithmetic conversions make the comparison unsigned, which surprises with negatives."),
    ])
    s.bugs([
        ("Why is the average wrong for odd sums?",
         "int total = 7;\nint count = 2;\ndouble avg = total / count;",
         "total / count is integer division (3) before the assignment to double",
         ["double cannot hold 3.5", "avg needs a cast on the left", "total should be const"],
         "Convert an operand first: static_cast<double>(total) / count."),
        ("What is the bug?", "int score;\nstd::cout << score;",
         "score is uninitialized; reading it is undefined behavior",
         ["score needs to be double", "cout cannot print int", "A semicolon is missing"],
         "Local variables are not zero-initialized; give score a value first."),
        ("Why does this loop never end as intended?",
         "unsigned int n = 5;\nwhile (n >= 0) { --n; }",
         "Unsigned n wraps to a huge value instead of going negative, so n >= 0 is always true",
         ["while needs parentheses around --n", "n should be const", "--n is invalid syntax"],
         "An unsigned value is never below 0; use a signed counter or check n > 0."),
        ("What is wrong here?", "const int limit = 10;\nlimit = 20;",
         "Assigning to a const variable is a compile error",
         ["20 is too large for int", "limit must be static", "const needs a header"],
         "Remove const if the value must change, or keep the original value."),
        ("The printed result is not 2.5. Why?", "std::cout << 5 / 2;",
         "Both literals are int, so the division truncates to 2",
         ["cout rounds to whole numbers", "5 / 2 needs parentheses", "/ means remainder for literals"],
         "Write 5.0 / 2 to force floating-point division."),
        ("Why does the comparison print the wrong branch?",
         "int n = -1;\nunsigned int limit = 10;\nif (n < limit) std::cout << \"small\";",
         "n is converted to a huge unsigned value, so the comparison is false",
         ["-1 cannot be stored in int", "if needs braces", "limit should be const"],
         "Mixing signed and unsigned converts the signed operand; compare in a common signed type."),
    ])
    s.flush()


# ---------------------------------------------------------------- L3 doubles
def l3(bank, lid, idx):
    s = Les(bank, lid, idx, ["Default cout precision is 6 significant digits.",
                             "Check which operands are int and which are double.",
                             "Casting to int truncates toward zero."])
    for a, b in [(2.5, 2), (1.5, 4), (3.25, 2), (0.5, 8), (4.2, 5),
                 (1.25, 4), (6.5, 2), (2.75, 4)]:
        v = a * b
        txt = ("%g" % v)
        s.out("out-double-arith", f"double price = {a};\nstd::cout << price * {b};",
              txt, sd(txt, str(v), f"{v:.2f}", str(a + b)),
              f"{a} * {b} is {txt}; default formatting drops trailing zeros.")
    for a, b in [(5, 2), (7, 2), (9, 4), (1, 4), (10, 4), (3, 8),
                 (15, 6), (8, 5)]:
        txt = "%g" % (a / b)
        s.out("out-mixed-div", f"std::cout << {a}.0 / {b};", txt,
              sd(txt, str(a // b), f"{a / b:.2f}", str(a % b)),
              f"{a}.0 is a double, so the division is floating-point: {txt}.")
    for a in [2.9, -2.9, 7.5, 0.99, 12.34, -0.5, 100.7, 3.14159]:
        v = int(a)
        s.out("out-cast", f"double x = {a};\nstd::cout << static_cast<int>(x);",
              v, nd(v, round(a)),
              f"Converting {a} to int truncates toward zero, giving {v}.")
    for a, prec in [(2.71828, 2), (2.5, 1), (9.999, 2), (0.375, 2),
                    (123.456, 1), (7.0, 3), (1.005, 2), (5.555, 2)]:
        txt = f"{a:.{prec}f}"
        s.out("out-fixed",
              f"std::cout << std::fixed << std::setprecision({prec}) << {a};",
              txt, sd(txt, str(a), f"{a:.{prec + 1}f}", f"{a:.0f}"),
              f"fixed + setprecision({prec}) rounds {a} to {prec} decimal places: {txt}.")
    for fn, a in [("floor", 2.9), ("ceil", 2.1), ("round", 2.5),
                  ("floor", -1.5), ("ceil", -1.5), ("round", -2.5),
                  ("trunc", -2.9), ("abs", -4.5)]:
        import math
        v = {"floor": math.floor, "ceil": math.ceil, "trunc": math.trunc,
             "abs": abs}[fn](a) if fn != "round" else (math.floor(a + 0.5) if a >= 0 else -math.floor(-a + 0.5))
        txt = "%g" % v
        s.out("out-math", f"std::cout << std::{fn}({a});", txt,
              sd(txt, str(int(a)), str(-v) if v else "1", f"{a}"),
              f"std::{fn}({a}) is {txt}." +
              (" round goes halfway away from zero." if fn == "round" else ""))
    for a, b in [(0.1, 0.2), (1.5, 2.25), (0.3, 0.6), (2.2, 3.3),
                 (0.7, 0.1), (1.1, 2.2), (0.9, 0.9), (4.4, 5.5)]:
        txt = "%g" % (a + b)
        s.out("out-sum-print", f"std::cout << {a} + {b};", txt,
              sd(txt, f"{a + b:.17g}", f"{a + b:.2f}", str(a) + str(b)),
              f"The sum prints as {txt} with the default 6-significant-digit precision, hiding tiny binary representation error.")
    for a, b in [(5, 2.0), (9, 2.0), (7, 4.0), (1, 8.0), (13, 5.0),
                 (20, 8.0), (3, 6.0), (11, 4.0)]:
        txt = "%g" % (a / b)
        s.mc("mc-mixed", f"What is the value and type of {a} / {b} in C++?",
             f"{txt} (double)", sd(f"{txt} (double)", f"{a // int(b)} (int)",
                                    f"{txt} (int)", f"{a // int(b)} (double)"),
             "One double operand promotes the int, so the division is floating-point.")
    s.facts("facts-a", [
        ("Which type usually offers more precision, float or double?", "double",
         ["float", "They are identical", "It depends on the value"],
         "double is typically 64-bit with ~15 decimal digits; float is 32-bit with ~7."),
        ("What type is the literal 2.5 in C++?", "double",
         ["float", "long double", "int"], "Unsuffixed floating literals are double; 2.5f is float."),
        ("What does std::setprecision do without std::fixed?",
         "Sets the number of significant digits",
         ["Sets digits after the decimal point", "Rounds the stored value", "Sets field width"],
         "Default formatting counts significant digits; fixed switches to decimal places."),
        ("Which header declares std::sqrt and std::floor?", "<cmath>",
         ["<math>", "<numeric>", "<algorithm>"], "Math functions live in <cmath> under namespace std."),
        ("What is the result of 1.0 / 0.0 in IEEE arithmetic?", "Positive infinity",
         ["Undefined behavior", "An exception", "0"],
         "Floating-point division by zero yields infinity, unlike integer division."),
    ])
    s.facts("facts-b", [
        ("Why is 0.1 + 0.2 != 0.3 exactly in binary floating point?",
         "0.1 and 0.2 have no exact binary representation",
         ["C++ rounds sums to 6 digits", "Addition of doubles is approximate by design choice of cout", "0.3 is stored as an int"],
         "Most decimal fractions are repeating in binary, so they are stored approximately."),
        ("How should you compare computed doubles for equality?",
         "Check the absolute difference is below a small epsilon",
         ["Use == always", "Convert both to int", "Compare their string forms"],
         "An epsilon tolerance absorbs representation error."),
        ("What does the f suffix do in 1.5f?", "Makes the literal a float",
         ["Makes it a fraction", "Makes it const", "Makes it long double"],
         "1.5 is double; 1.5f is float; 1.5L is long double."),
        ("Which conversion from double to int is well-defined?",
         "Truncation toward zero when the value fits",
         ["Rounding to nearest", "Wrapping modulo 2^32", "Saturation"],
         "The fractional part is discarded; out-of-range conversion is undefined."),
        ("What does std::numeric_limits<double>::epsilon() represent?",
         "The gap between 1.0 and the next representable double",
         ["The smallest positive double", "The largest double", "Zero"],
         "Epsilon measures relative precision near 1.0."),
    ])
    s.scenarios("scenarios", [
        ("A physics simulation accumulates positions over millions of steps and drifts. Best first change?",
         "Use double instead of float for the state",
         ["Round every step to 2 decimals", "Store positions as strings", "Use int positions"],
         "double's extra mantissa bits slow error accumulation dramatically."),
        ("Invoice totals must match to the cent after many additions. Best approach?",
         "Keep money as integer cents; format only for display",
         ["Use float and round at the end", "Use double and == checks", "Store amounts as text"],
         "Integer arithmetic is exact; floating point is not, for decimal money."),
        ("A sensor reading prints as 23.4567000001. You want 23.46. Use?",
         "std::fixed << std::setprecision(2)",
         ["std::setw(2)", "A cast to int", "std::boolalpha"],
         "fixed formatting rounds the display to two decimal places."),
        ("Two computed lengths should be equal but == fails. Robust check?",
         "std::abs(a - b) < 1e-9", ["a == b with more precision", "Cast both to float", "Compare a - b == 0.0"],
         "Tolerance comparison is the standard approach for computed doubles."),
        ("A graphics API takes float coordinates; your math is double. What must you watch?",
         "Narrowing conversions lose precision and may warn; cast explicitly",
         ["Floats cannot be passed to functions", "Doubles become ints", "The GPU rejects doubles at compile time"],
         "Explicit static_cast<float> documents the intended narrowing."),
    ])
    s.truths([
        ("double can represent 0.1 exactly.", False,
         "0.1 is a repeating binary fraction, stored approximately."),
        ("5.0 / 2 equals 2.5 in C++.", True,
         "The double operand makes it floating-point division."),
        ("static_cast<int>(-2.9) is -3.", False,
         "Truncation toward zero gives -2."),
        ("std::fixed stays in effect for later output until changed.", True,
         "Format flags are sticky on the stream."),
        ("float and double have the same precision on typical platforms.", False,
         "float is 32-bit, double 64-bit, with different mantissa widths."),
        ("Printing a double with default formatting shows 6 significant digits.", True,
         "The default precision is 6 significant digits."),
    ])
    s.bugs([
        ("Why does avg print 3 instead of 3.5?",
         "int a = 3, b = 4;\ndouble avg = (a + b) / 2;",
         "(a + b) / 2 is integer division before assignment to double",
         ["avg should be float", "Parentheses force int math", "cout truncates doubles"],
         "Divide by 2.0 or cast an operand to double first."),
        ("What is wrong with this money check?",
         "double total = 0.1 + 0.2;\nif (total == 0.3) pay();",
         "Floating-point representation makes the equality unreliable",
         ["0.3 needs an f suffix", "total must be const", "pay() cannot follow if"],
         "Compare with an epsilon, or use integer cents."),
        ("Why does this print 2 instead of 2.9?",
         "double x = 2.9;\nint shown = x;\nstd::cout << shown;",
         "Assigning double to int truncates the fraction",
         ["x was rounded when declared", "cout prints int part only", "2.9 is stored as 2"],
         "Keep the value double, or round explicitly with std::round."),
        ("The output has far too many digits. Fix?",
         "std::cout << std::setprecision(15) << price;",
         "Use std::fixed with setprecision(2) for two decimal places",
         ["Add std::setw(2)", "Cast price to int", "Use std::endl"],
         "Without fixed, setprecision counts significant digits."),
        ("Why is this comparison almost always false?",
         "if (std::sqrt(2.0) * std::sqrt(2.0) == 2.0) ok();",
         "Rounding in sqrt and multiplication makes exact equality unlikely",
         ["sqrt returns int", "2.0 is not a double", "ok() needs an argument"],
         "Use an epsilon tolerance for computed doubles."),
        ("What happens here?", "int n = static_cast<int>(1e30);",
         "The value does not fit in int; the conversion is undefined behavior",
         ["n becomes INT_MAX", "n wraps modulo 2^32", "It throws std::overflow_error"],
         "Check range before converting floating point to integer."),
    ])
    s.flush()


# ---------------------------------------------------------------- L4 branches
def l4(bank, lid, idx):
    s = Les(bank, lid, idx, ["Evaluate the condition before choosing a branch.",
                             "&& and || short-circuit left to right.",
                             "A switch falls through without break."])
    for score, cut in [(82, 80), (45, 60), (90, 90), (59, 60), (100, 75),
                       (0, 1), (73, 70), (64, 65)]:
        v = "Pass" if score >= cut else "Retry"
        s.out("out-ifelse",
              f'int score = {score};\nif (score >= {cut}) std::cout << "Pass";\nelse std::cout << "Retry";',
              v, sd(v, "Retry" if v == "Pass" else "Pass", "PassRetry", ""),
              f"score is {score}, so score >= {cut} is {'true' if v == 'Pass' else 'false'} and the {v} branch runs.")
    for n in [4, 7, 10, 13, 0, -3, 22, 9]:
        v = "even" if n % 2 == 0 else "odd"
        s.out("out-ternary",
              f'int n = {n};\nstd::cout << (n % 2 == 0 ? "even" : "odd");',
              v, sd(v, "odd" if v == "even" else "even", "true", "false"),
              f"{n} % 2 is {n % 2}, so the conditional operator picks \"{v}\".")
    for day in [1, 2, 3, 4, 5, 6, 7, 9]:
        names = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri"}
        v = names.get(day, "Weekend")
        s.out("out-switch",
              f'int day = {day};\nswitch (day) {{\n  case 1: std::cout << "Mon"; break;\n  case 2: std::cout << "Tue"; break;\n  case 3: std::cout << "Wed"; break;\n  case 4: std::cout << "Thu"; break;\n  case 5: std::cout << "Fri"; break;\n  default: std::cout << "Weekend";\n}}',
              v, sd(v, "Weekend" if v != "Weekend" else "Mon", "MonTue", ""),
              f"day is {day}, so control jumps to the matching case and break stops fallthrough.")
    for n in [1, 2, 3, 4, 5, 0, 6, 9]:
        v = "".join({1: "A", 2: "B", 3: "C"}[k] for k in range(n, 4)) if n in (1, 2, 3) else "D"
        s.out("out-fallthrough",
              f'int n = {n};\nswitch (n) {{\n  case 1: std::cout << "A";\n  case 2: std::cout << "B";\n  case 3: std::cout << "C"; break;\n  default: std::cout << "D";\n}}',
              v, sd(v, "ABC", "D" if v != "D" else "C", v + "D"),
              "Without break, execution falls through into the following cases until a break or the end.")
    for a, b, var in [(True, True, "ready"), (True, False, "valid"),
                      (False, True, "open"), (False, False, "active"),
                      (True, True, "enabled"), (False, False, "visible"),
                      (True, False, "loaded"), (False, True, "saved")]:
        # side-effect counter shows short-circuiting
        code = (f"int calls = 0;\nauto check = [&]() {{ ++calls; return {str(b).lower()}; }};\n"
                f"bool {var} = {str(a).lower()} && check();\nstd::cout << {var} << \" \" << calls;")
        v = f"{1 if a and b else 0} {1 if a else 0}"
        s.out("out-shortcircuit", code, v,
              sd(v, f"{1 if a and b else 0} 1", f"{1 if a and b else 0} 0",
                 f"{0 if a and b else 1} {1 if a else 0}"),
              "&& short-circuits: check() runs only when the left side is true, so calls shows whether it ran.")
    for a, b, c in [(1, 2, 3), (3, 2, 1), (1, 5, 2), (0, 1, 0),
                    (2, 3, 2), (5, 6, 7), (1, 2, 1), (4, 3, 2)]:
        v = 1 if (1 if a < b else 0) < c else 0
        s.out("out-chained", f"std::cout << ({a} < {b} < {c});", v,
              sd(v, 1 - v, "true", "false"),
              f"Comparisons chain as ({a} < {b}) < {c}: the bool becomes 0 or 1 before comparing with {c}.")
    for age, member in [(20, True), (16, True), (30, False), (18, False),
                        (17, False), (65, True), (12, True), (21, True)]:
        v = "yes" if age >= 18 and member else "no"
        s.mc("mc-logic",
             f"With age = {age} and member = {str(member).lower()}, what does (age >= 18 && member) ? \"yes\" : \"no\" evaluate to?",
             v, sd(v, "no" if v == "yes" else "yes", "true", "error"),
             "Both conditions must hold for && to be true.")
    s.facts("facts-a", [
        ("Which operator tests equality in C++?", "==",
         ["=", "===", "equals"], "= assigns; == compares."),
        ("What type must an if condition convert to?", "bool",
         ["int only", "string", "void"], "Any contextual conversion to bool works, e.g. a pointer or number."),
        ("When does the else branch run?", "When the if condition is false",
         ["Always after the if branch", "When the condition is true", "Only with break"],
         "else is the alternative path for a false condition."),
        ("What does !ready mean?", "Logical NOT of ready",
         ["Factorial of ready", "ready is not declared", "Bitwise complement"],
         "! negates a bool; ~ is bitwise complement."),
        ("Which types can a switch control expression have?",
         "Integral or enumeration types", ["double", "std::string", "Any class type"],
         "switch works on integral/enum values, not floating point or strings."),
    ])
    s.facts("facts-b", [
        ("What is the dangling-else rule?", "else binds to the nearest unmatched if",
         ["else binds to the first if", "else needs braces always", "else binds to the outer if"],
         "Indentation does not matter; the nearest if wins."),
        ("What does a ? b : c evaluate when a is false?", "c, and b is not evaluated",
         ["b", "Both b and c", "Neither"], "Only the selected branch expression runs."),
        ("How do you test x is between 1 and 10 inclusive?",
         "x >= 1 && x <= 10", ["1 <= x <= 10", "x >= 1 || x <= 10", "between(x, 1, 10)"],
         "Chained comparisons do not mean range checks in C++."),
        ("What happens if a switch has no matching case and no default?",
         "Nothing in the switch executes", ["It throws", "The first case runs", "Undefined behavior"],
         "Control simply skips the switch body."),
        ("Which is the correct negation of (a && b)?", "!a || !b",
         ["!a && !b", "!(a || b)", "a || b"], "De Morgan's law flips && to || when negating."),
    ])
    s.scenarios("scenarios", [
        ("A discount applies when total > 100 OR the user is a member. Which condition?",
         "total > 100 || member", ["total > 100 && member", "total > 100 == member", "!total > 100"],
         "Either condition alone qualifies, so logical OR."),
        ("You must check a pointer before dereferencing it in one condition. Order?",
         "p != nullptr && p->ready()", ["p->ready() && p != nullptr", "p->ready() || p == nullptr", "p && p->ready() == true"],
         "Short-circuiting guarantees the null check runs first."),
        ("Mapping 20 fixed menu codes to actions, each ending cleanly. Idiomatic choice?",
         "switch with break in each case (or return)",
         ["Nested ternary 20 deep", "if with assignment in condition", "goto labels"],
         "switch expresses fixed-value dispatch clearly."),
        ("A grade function returns A/B/C/D by score ranges. Clearest structure?",
         "Early returns with if (score >= 90) return 'A'; ...",
         ["One giant nested ternary", "switch on the double score", "A loop over grades"],
         "Range checks with early returns read top-down."),
        ("Code: if (x = 5) always enters the branch. What went wrong?",
         "Assignment instead of comparison; x becomes 5, which is truthy",
         ["5 is not a valid int", "if needs == always in C++ grammar", "x was const"],
         "= assigns; the resulting value 5 converts to true."),
    ])
    s.truths([
        ("if (x) with x an int runs the branch when x is nonzero.", True,
         "Nonzero numbers convert to true."),
        ("A switch case automatically stops at the next case.", False,
         "Without break it falls through."),
        ("a || b evaluates b even when a is true.", False,
         "|| short-circuits once the result is known true."),
        ("else if is a separate keyword in C++.", False,
         "It is an else whose statement is another if."),
        ("1 < x < 10 tests whether x is between 1 and 10.", False,
         "It compares (1 < x), a bool, against 10."),
        ("The ternary operator can be used inside an expression.", True,
         "?: produces a value, unlike if statements."),
    ])
    s.bugs([
        ("Why does this always print Adult?",
         'int age = 12;\nif (age = 18) std::cout << "Adult";',
         "= assigns 18 to age; the nonzero result is true. Use ==",
         ["age should be double", "18 needs quotes", "if needs braces"],
         "Assignment in a condition is a classic typo for comparison."),
        ("Why do both lines print?",
         'int n = 2;\nswitch (n) {\n  case 2: std::cout << "two";\n  case 3: std::cout << "three"; break;\n}',
         "Missing break after case 2 causes fallthrough into case 3",
         ["switch runs all cases", "n equals both 2 and 3", "cout buffers merge lines"],
         "Add break at the end of each case that should not fall through."),
        ("What is the bug?",
         "int score = 95;\nif (score > 60) std::cout << \"Pass\";\nelse if (score > 90) std::cout << \"Excellent\";",
         "The > 90 branch is unreachable because > 60 matches first",
         ["else if is invalid syntax", "95 is too large", "score must be const"],
         "Order range checks from most to least specific."),
        ("Why might this crash?",
         "int* p = nullptr;\nif (p->value > 0) std::cout << \"pos\";",
         "It dereferences a null pointer without checking p first",
         ["value must be public", "nullptr needs a header", "if cannot take >"],
         "Guard with p != nullptr && ... so short-circuiting protects the dereference."),
        ("The else seems attached to the wrong if. Why?",
         "if (a)\n  if (b) f();\nelse g();",
         "else binds to the inner if (b), regardless of indentation",
         ["else binds to the outer if", "g() runs always", "Braces are required by the compiler"],
         "Use braces to make the intended pairing explicit."),
        ("Why is the range check wrong?",
         "if (1 <= x <= 10) std::cout << \"in range\";",
         "(1 <= x) becomes 0 or 1, which is always <= 10",
         ["x must be double", "<= cannot repeat", "10 should come first"],
         "Write x >= 1 && x <= 10."),
    ])
    s.flush()


# ---------------------------------------------------------------- L5 loops
def l5(bank, lid, idx):
    s = Les(bank, lid, idx, ["Count iterations: check start, condition, and step.",
                             "break leaves the loop; continue skips to the next iteration.",
                             "Nested loops multiply iteration counts."])
    for n in [5, 10, 4, 100, 7, 20, 3, 50]:
        v = n * (n + 1) // 2
        s.out("out-sum", f"int total = 0;\nfor (int i = 1; i <= {n}; ++i) total += i;\nstd::cout << total;",
              v, nd(v, n * n, v - n, v + n + 1),
              f"The loop adds 1..{n}, whose sum is {n}*{n + 1}/2 = {v}.")
    for n in [3, 4, 5, 6, 2, 7, 8, 1]:
        import math
        v = math.factorial(n)
        s.out("out-factorial", f"int result = 1;\nfor (int i = 2; i <= {n}; ++i) result *= i;\nstd::cout << result;",
              v, nd(v, n * n, v * (n + 1)),
              f"Multiplying 2..{n} gives {n}! = {v}.")
    for limit, stop in [(10, 4), (20, 7), (5, 5), (100, 3), (8, 8), (15, 6), (9, 2), (30, 11)]:
        v = sum(range(1, stop))
        s.out("out-break", f"int total = 0;\nfor (int i = 1; i <= {limit}; ++i) {{\n  if (i == {stop}) break;\n  total += i;\n}}\nstd::cout << total;",
              v, nd(v, sum(range(1, stop + 1)), sum(range(1, limit + 1))),
              f"break exits when i reaches {stop}, so only 1..{stop - 1} are added: {v}.")
    for n in [10, 9, 20, 7, 12, 15, 6, 25]:
        v = sum(i for i in range(1, n + 1) if i % 2 == 0)
        s.out("out-continue", f"int total = 0;\nfor (int i = 1; i <= {n}; ++i) {{\n  if (i % 2 != 0) continue;\n  total += i;\n}}\nstd::cout << total;",
              v, nd(v, sum(range(1, n + 1)), v - 2),
              f"continue skips odd i, so only even numbers up to {n} are summed: {v}.")
    for a, b in [(3, 4), (5, 5), (2, 7), (10, 3), (4, 4), (6, 2), (1, 9), (8, 8)]:
        s.out("out-nested", f"int count = 0;\nfor (int i = 0; i < {a}; ++i)\n  for (int j = 0; j < {b}; ++j) ++count;\nstd::cout << count;",
              a * b, nd(a * b, a + b, a * b - 1),
              f"The inner loop runs {b} times for each of {a} outer iterations: {a * b}.")
    for start, step in [(0, 3), (1, 2), (10, -2), (5, 5), (100, -25), (2, 4), (7, 7), (50, -10)]:
        seq = []
        i = start
        if step > 0:
            while i < start + step * 4:
                seq.append(i); i += step
            cond = f"i < {start + step * 4}"
        else:
            while i > start + step * 4:
                seq.append(i); i += step
            cond = f"i > {start + step * 4}"
        txt = " ".join(map(str, seq))
        s.out("out-step", f"for (int i = {start}; {cond}; i += {step}) std::cout << i << \" \";",
              txt + " ", sd(txt + " ", txt, " ".join(map(str, seq + [seq[-1] + step])) + " ", ""),
              f"i starts at {start} and changes by {step} each iteration while {cond} holds. Note the trailing space after each value.")
    for n, step in [(10, 2), (9, 3), (20, 5), (7, 2), (12, 4), (15, 3), (8, 8), (30, 7)]:
        v = len(range(0, n, step))
        s.mc("mc-count", f"How many times does the body run? for (int i = 0; i < {n}; i += {step}) {{ }}",
             v, nd(v, n // step + 1, n),
             f"i takes values {', '.join(map(str, range(0, n, step)))}, which is {v} iterations.")
    s.facts("facts-a", [
        ("What are the three parts of a classic for header?",
         "Initialization, condition, and update", ["Start, stop, and print", "Type, name, and value", "Condition, body, and return"],
         "for (init; condition; update) runs init once, then repeats condition/body/update."),
        ("When is the condition of a for loop first checked?",
         "Before the first iteration", ["After the first iteration", "Only at the end", "Never if init runs"],
         "A for loop may run zero times if the condition starts false."),
        ("What does continue do in a for loop?",
         "Skips to the update expression and next condition check",
         ["Exits the loop", "Restarts the whole loop", "Skips the condition check"],
         "continue jumps to the update step, unlike break which exits."),
        ("Which loop guarantees at least one iteration?", "do-while",
         ["for", "while", "range-based for"], "do-while checks its condition after the body."),
        ("What is the scope of a variable declared in the for init?",
         "The loop statement only", ["The whole function", "The whole file", "Until main returns"],
         "for (int i...) confines i to the loop."),
    ])
    s.facts("facts-b", [
        ("Range-based for over a std::string visits what?",
         "Each char in order", ["Each word", "Indexes only", "The string once"],
         "for (char c : text) iterates characters."),
        ("Why prefer ++i over i++ for iterators in loops?",
         "Pre-increment avoids creating a copy of the old iterator",
         ["i++ does not compile for iterators", "++i is always faster for ints too", "i++ skips an element"],
         "For class-type iterators, post-increment copies; pre-increment does not."),
        ("What does break inside a nested loop exit?",
         "Only the innermost enclosing loop", ["All loops", "The function", "The switch outside"],
         "break exits one level; use a flag or return to leave more."),
        ("An infinite loop in C++ with no side effects is…",
         "Undefined behavior if it never terminates and does nothing observable",
         ["Always fine", "A compile error", "Optimized to a sleep"],
         "The standard lets compilers assume such loops terminate; real loops need progress or effects."),
        ("Which condition loops while n is positive, halving each time?",
         "while (n > 0) { n /= 2; }", ["while (n >= 0) { n /= 2; }", "while (n) { n++; }", "for (;;) { n /= 2; }"],
         "Halving reaches 0, so n > 0 terminates; n >= 0 would spin at 0."),
    ])
    s.scenarios("scenarios", [
        ("You must process every element of a vector without needing indexes. Best loop?",
         "Range-based for: for (const auto& x : v)",
         ["for with i <= v.size()", "while (true) with break", "do-while over indexes"],
         "Range-for cannot go out of bounds and states intent clearly."),
        ("Searching a list and stopping at the first match. Which control?",
         "break once found", ["continue after found", "return from main", "goto end of file"],
         "break exits the search loop immediately."),
        ("A retry loop must attempt at least once, then repeat while it fails. Best fit?",
         "do { attempt(); } while (!ok && tries < 3);",
         ["while (false) attempt();", "for loop with no condition", "Recursion with no base case"],
         "do-while models attempt-first-then-check naturally."),
        ("Summing a huge array where the total may exceed int range. Fix?",
         "Accumulate in long long", ["Accumulate in float", "Sum twice and average", "Use unsigned char"],
         "A 64-bit accumulator avoids overflow for realistic sizes."),
        ("A loop over a map modifies the map's values but not its structure. Safe?",
         "Yes; updating values during iteration is fine, inserting/erasing needs care",
         ["No, any modification invalidates everything", "Only with break", "Only in reverse"],
         "Structural changes can invalidate iterators; value updates do not."),
    ])
    s.truths([
        ("for (int i = 0; i < 5; ++i) runs its body 5 times.", True,
         "i takes 0,1,2,3,4."),
        ("A while loop body always runs at least once.", False,
         "The condition is checked first; it may run zero times."),
        ("break exits the innermost loop or switch.", True,
         "It leaves exactly one enclosing loop/switch."),
        ("continue in a while loop skips the condition re-check.", False,
         "It jumps to the condition check; forgetting the update there causes infinite loops."),
        ("Range-based for can modify elements if you use auto&.", True,
         "A reference loop variable aliases each element."),
        ("for (;;) is an infinite loop unless broken out of.", True,
         "Empty condition means true."),
    ])
    s.bugs([
        ("Why does this loop run one time too many?",
         "for (int i = 0; i <= 10; ++i) process(i);",
         "<= includes 10, giving 11 iterations (0..10); use i < 10 for ten",
         ["++i should be i++", "process needs a return", "i must start at 1"],
         "Off-by-one: < n gives n iterations starting from 0."),
        ("Why does this never terminate?",
         "int n = 10;\nwhile (n > 0) { std::cout << n; }",
         "n never changes inside the loop, so the condition stays true",
         ["cout blocks forever", "while needs braces removed", "n should be const"],
         "The loop must make progress toward the exit condition."),
        ("What is wrong when indexing a vector here?",
         "for (std::size_t i = 0; i <= v.size(); ++i) std::cout << v[i];",
         "i == v.size() is out of bounds; the condition should be i < v.size()",
         ["size_t cannot index", "v[i] needs at()", "++i skips the last element"],
         "Valid indexes run 0..size()-1."),
        ("Why is the total wrong?",
         "int total;\nfor (int i = 1; i <= 5; ++i) total += i;",
         "total is uninitialized before accumulating into it",
         ["The loop should start at 0", "total must be double", "+= is invalid for int"],
         "Initialize accumulators: int total = 0;."),
        ("Why does continue cause an infinite loop here?",
         "int i = 0;\nwhile (i < 10) {\n  if (i == 5) continue;\n  ++i;\n}",
         "When i is 5, continue skips ++i, so i stays 5 forever",
         ["continue exits while loops", "i == 5 is never true", "while needs a for header"],
         "Increment before continue, or use a for loop whose update always runs."),
        ("What is the bug in this countdown?",
         "for (unsigned int i = 5; i >= 0; --i) std::cout << i;",
         "Unsigned i wraps past 0 to a huge value; i >= 0 is always true",
         ["--i is invalid", "cout cannot print unsigned", "5 is too small"],
         "Use a signed counter or loop while i > 0 and handle 0 separately."),
    ])
    s.flush()


# ---------------------------------------------------------------- L6 functions
def l6(bank, lid, idx):
    s = Les(bank, lid, idx, ["Follow the argument into the parameter, then the return value out.",
                             "By-value parameters are copies; references alias the caller's variable.",
                             "A static local keeps its value between calls."])
    for a, b in [(4, 2), (7, 3), (10, 5), (6, 6), (9, 1), (12, 4), (3, 8), (15, 2)]:
        s.out("out-lambda", f"auto add = [](int x, int y) {{ return x + y; }};\nstd::cout << add({a}, {b});",
              a + b, nd(a + b, a * b, a - b),
              f"The lambda returns x + y, so add({a}, {b}) is {a + b}.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.out("out-byvalue", f"auto bump = [](int x) {{ x += 10; }};\nint n = {a};\nbump(n);\nstd::cout << n;",
              a, nd(a, a + 10, 10),
              "The parameter is a copy; modifying it does not affect the caller's n.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.out("out-byref", f"auto bump = [](int& x) {{ x += 10; }};\nint n = {a};\nbump(n);\nstd::cout << n;",
              a + 10, nd(a + 10, a, 10),
              "The int& parameter aliases n, so += 10 changes the caller's variable.")
    for n in [5, 6, 4, 7, 3, 8, 10, 1]:
        import math
        v = math.factorial(n)
        s.out("out-recursion", "std::function<int(int)> fact = [&](int n) {\n  return n <= 1 ? 1 : n * fact(n - 1);\n};\n"
              f"std::cout << fact({n});", v, nd(v, n * n, v // max(n, 1)),
              f"fact recurses down to the base case, computing {n}! = {v}.")
    for calls in [3, 5, 1, 4, 6, 2, 7, 10]:
        body = "\n".join("counter();" for _ in range(calls - 1))
        s.out("out-static-local", "auto counter = []() {\n  static int count = 0;\n  return ++count;\n};\n"
              + (body + "\n" if body else "") +
              "std::cout << counter();", calls, nd(calls, 1, calls - 1),
              f"The static local persists between calls, so call number {calls} returns {calls}.")
    for a, b in [(3, 7), (10, 2), (5, 5), (8, 9), (1, 0), (12, 12), (4, 15), (20, 6)]:
        s.out("out-pair-return", f"auto minmax = [](int x, int y) {{\n  return std::make_pair(std::min(x, y), std::max(x, y));\n}};\n"
              f"auto p = minmax({a}, {b});\nstd::cout << p.first << \" \" << p.second;",
              f"{min(a, b)} {max(a, b)}",
              sd(f"{min(a, b)} {max(a, b)}", f"{max(a, b)} {min(a, b)}", f"{a} {b}", ""),
              "Returning a pair delivers two values; first is the min, second the max.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 4), (9, 2), (6, 6), (12, 3)]:
        s.mc("mc-generic", f"auto twice = [](auto x) {{ return x + x; }}; What is twice({a}) + twice({b})?",
             2 * a + 2 * b, nd(2 * a + 2 * b, a + b, 2 * (a + b) + 1),
             f"The generic lambda doubles each argument: {2 * a} + {2 * b}.")
    s.facts("facts-a", [
        ("What does a function declaration (prototype) provide?",
         "The name, parameter types, and return type, without the body",
         ["The compiled machine code", "Default arguments only", "A variable"],
         "A declaration lets callers compile before the definition is seen."),
        ("How do you give a parameter a default value?",
         "void greet(std::string name = \"friend\");",
         ["void greet(std::string name := \"friend\");", "void greet(default name);", "void greet(name = \"friend\");"],
         "Defaults go in the declaration and must trail non-default parameters."),
        ("What is function overloading?",
         "Several functions sharing a name but differing in parameter types/count",
         ["A function calling itself", "A function with too many lines", "Renaming a function"],
         "The compiler picks the overload matching the argument types."),
        ("Why pass a large std::string by const reference?",
         "It avoids copying while promising not to modify the argument",
         ["It makes the string global", "It converts it to a pointer", "It is required syntax"],
         "const T& is the standard read-only, no-copy parameter."),
        ("What does return; do in a void function?",
         "Returns control to the caller immediately",
         ["Returns 0", "Restarts the function", "Exits the program"],
         "A bare return exits a void function early."),
    ])
    s.facts("facts-b", [
        ("Can overloads differ only by return type?", "No; the parameter list must differ",
         ["Yes, always", "Yes, if one is const", "Only for templates"],
         "Callers could not disambiguate by return type alone."),
        ("What does [[nodiscard]] on a function do?",
         "Warns when a caller ignores the return value",
         ["Makes the function inline", "Deletes the function", "Forces const return"],
         "It flags likely bugs where an important result is discarded."),
        ("What is a lambda capture [&]?",
         "Captures used local variables by reference",
         ["Captures everything by copy", "Captures nothing", "Makes the lambda static"],
         "[&] aliases locals; [=] copies them."),
        ("Why must a recursive lambda usually use std::function or a generic self parameter?",
         "Its type is not yet known inside its own initializer",
         ["Lambdas cannot call functions", "Recursion needs a header", "auto forbids return"],
         "std::function gives the variable a declared type the body can call."),
        ("What does inline suggest for a function defined in a header?",
         "It permits multiple identical definitions across translation units",
         ["It forces inlining at every call", "It makes the function private", "It removes the return type"],
         "inline mainly relaxes the one-definition rule for headers."),
    ])
    s.scenarios("scenarios", [
        ("A function must update the caller's score and also report success. Clean design?",
         "Return bool and take int& score, or return a small struct",
         ["Use a global score", "Print the score instead", "Take score by value and hope"],
         "Reference out-parameters or a result struct make data flow explicit."),
        ("A helper is used only inside one .cpp file. How to limit its visibility?",
         "Put it in an anonymous namespace or mark it static",
         ["Make it a macro", "Declare it in every header", "Name it with underscores"],
         "Internal linkage keeps the helper out of other translation units."),
        ("Callers keep ignoring an error code return. Best annotation?",
         "[[nodiscard]] on the function", ["inline", "constexpr", "virtual"],
         "nodiscard turns ignored results into compiler warnings."),
        ("A pure computation on two ints is called in a hot loop. Which specifier may help and guarantees compile-time use?",
         "constexpr", ["volatile", "mutable", "extern"],
         "constexpr functions can run at compile time and inline well."),
        ("Overloads f(int) and f(double) exist. Which one does f(2.5f) call?",
         "f(double): float-to-double is a promotion, ranked above the float-to-int conversion",
         ["f(int): float truncates to int first", "The call is ambiguous and fails to compile",
          "Neither; a float argument needs an exact float overload"],
         "Overload resolution ranks promotions above conversions, so f(double) wins unambiguously."),
    ])
    s.truths([
        ("A function can return a std::vector by value efficiently thanks to move semantics.", True,
         "Return-by-value moves (or elides) instead of copying."),
        ("Default arguments are specified at the call site.", False,
         "They are written in the declaration."),
        ("A lambda is an object with an operator() member.", True,
         "Each lambda expression creates a unique closure type."),
        ("Passing by value lets the function modify the caller's variable.", False,
         "The parameter is an independent copy."),
        ("A function declared void may still use return;.", True,
         "Bare return exits early."),
        ("Overload resolution considers argument types at compile time.", True,
         "It is static, based on the declared types."),
    ])
    s.bugs([
        ("Why does the caller's variable not change?",
         "void reset(int score) { score = 0; }\nint s = 50;\nreset(s);",
         "score is passed by value; the function only zeroes its copy. Use int&",
         ["reset needs a return value", "s must be const", "50 is too large"],
         "Reference parameters alias the argument."),
        ("What is wrong with this function?",
         "int add(int a, int b) {\n  int sum = a + b;\n}",
         "It never returns the promised int; reaching the end is undefined behavior",
         ["sum should be global", "add needs three parameters", "int cannot hold a sum"],
         "Every path of a non-void function must return a value."),
        ("Why does this fail to compile?",
         "int f(int x = 1, int y) { return x + y; }",
         "Parameters with defaults must come after those without",
         ["x cannot default to 1", "f needs a prototype", "return needs parentheses"],
         "Reorder to f(int y, int x = 1)."),
        ("What is the dangling-reference bug?",
         "const std::string& name() {\n  std::string local = \"Ada\";\n  return local;\n}",
         "It returns a reference to a local that is destroyed on return",
         ["std::string cannot be returned", "const is misplaced", "local needs static storage in the header"],
         "Return by value; move semantics make it cheap."),
        ("Why is this recursion broken?",
         "int fact(int n) { return n * fact(n - 1); }",
         "There is no base case, so it recurses until the stack overflows",
         ["fact must return double", "n - 1 needs parentheses", "Recursion is banned in C++"],
         "Add if (n <= 1) return 1;."),
        ("The lambda prints garbage after the loop. Why?",
         "std::function<int()> f;\n{\n  int x = 42;\n  f = [&]() { return x; };\n}\nstd::cout << f();",
         "The lambda captures x by reference, but x is destroyed before f() runs",
         ["std::function cannot return int", "42 is out of scope for cout", "Braces end the program"],
         "Capture by value [=] when the lambda outlives the locals."),
    ])
    s.flush()


# ---------------------------------------------------------------- L7 vectors
def l7(bank, lid, idx):
    s = Les(bank, lid, idx, ["Indexes start at 0; size() is the element count.",
                             "push_back appends; insert/erase shift elements.",
                             "at() checks bounds; operator[] does not."])
    for vals, i in [([4, 7, 9], 1), ([10, 20, 30, 40], 2), ([5], 0),
                    ([8, 6, 4, 2], 3), ([1, 2, 3], 0), ([9, 9, 9, 9], 2),
                    ([3, 1, 4, 1, 5], 4), ([7, 14, 21], 2)]:
        s.out("out-index", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\nstd::cout << v[{i}];",
              vals[i], nd(vals[i], vals[0], len(vals)),
              f"Index {i} is the {i + 1}-th element: {vals[i]}.")
    for vals, extra in [([4, 7], 9), ([1], 2), ([], 5), ([3, 3, 3], 3),
                        ([10, 20], 30), ([8], 8), ([2, 4, 6], 8), ([5, 5], 5)]:
        init = "{" + ", ".join(map(str, vals)) + "}" if vals else "{}"
        s.out("out-push", f"std::vector<int> v = {init};\nv.push_back({extra});\nstd::cout << v.size() << \" \" << v.back();",
              f"{len(vals) + 1} {extra}",
              sd(f"{len(vals) + 1} {extra}", f"{len(vals)} {extra}",
                 f"{len(vals) + 1} {vals[-1] if vals else extra}", ""),
              f"push_back appends {extra}; size grows to {len(vals) + 1} and back() is the new element.")
    for vals, pos in [([1, 2, 3, 4], 1), ([5, 6, 7], 0), ([10, 20, 30], 2),
                      ([4, 4, 4, 4], 3), ([9, 8, 7, 6, 5], 2), ([2, 4], 0),
                      ([7, 7, 7], 1), ([1, 3, 5, 7], 0)]:
        rest = vals[:pos] + vals[pos + 1:]
        s.out("out-erase", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\nv.erase(v.begin() + {pos});\n"
              "for (int x : v) std::cout << x << \" \";",
              " ".join(map(str, rest)) + " ",
              sd(" ".join(map(str, rest)) + " ", " ".join(map(str, vals)) + " ",
                 " ".join(map(str, rest)), ""),
              f"erase removes the element at index {pos} and shifts the rest left.")
    for vals in [[3, 1, 4], [9, 2, 7, 1], [5, 5, 1], [10, 3, 8],
                 [6, 6, 6], [2, 1], [7, 0, 7, 0], [4, 9, 2, 8, 5]]:
        sv = sorted(vals)
        s.out("out-sort", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\nstd::sort(v.begin(), v.end());\n"
              "std::cout << v.front() << \" \" << v.back();",
              f"{sv[0]} {sv[-1]}", sd(f"{sv[0]} {sv[-1]}", f"{sv[-1]} {sv[0]}",
                                      f"{vals[0]} {vals[-1]}", ""),
              "std::sort orders ascending, so front() is the minimum and back() the maximum.")
    for vals in [[1, 2, 3], [10, 20], [5, 5, 5, 5], [7], [2, 4, 6, 8],
                 [100, 1], [3, 3, 3], [9, 8, 7]]:
        s.out("out-sum", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\n"
              "std::cout << std::accumulate(v.begin(), v.end(), 0);",
              sum(vals), nd(sum(vals), len(vals), vals[-1]),
              f"std::accumulate folds the elements with + starting from 0: {sum(vals)}.")
    for vals, i in [([1, 2, 3], 5), ([4, 5], 2), ([9], 1), ([1, 2, 3, 4], 10),
                    ([7, 8, 9], 3), ([0], 100), ([2, 4, 6], 3), ([5, 6], 7)]:
        s.out("out-at-throws", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\n"
              f"try {{ std::cout << v.at({i}); }}\ncatch (const std::out_of_range&) {{ std::cout << \"range\"; }}",
              "range", sd("range", "0", str(vals[-1]), "crash"),
              f"at({i}) is past the last index {len(vals) - 1}, so it throws std::out_of_range, which the catch handles.")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 10, 10], 10),
                    ([2, 4, 6], 4), ([8, 1, 8], 8), ([3, 3, 3, 3], 3),
                    ([9, 7, 5], 5), ([1, 1, 2], 1)]:
        v = vals.count(x)
        s.mc("mc-count", f"std::vector<int> v = {{{', '.join(map(str, vals))}}}; What does std::count(v.begin(), v.end(), {x}) return?",
             v, nd(v, len(vals), 1),
             f"Exactly {v} element(s) equal {x}.")
    s.facts("facts-a", [
        ("Which header declares std::vector?", "<vector>",
         ["<array>", "<list>", "<containers>"], "std::vector lives in <vector>."),
        ("What does v.reserve(100) do?",
         "Ensures capacity for at least 100 elements without changing size",
         ["Adds 100 default elements", "Sets size to 100", "Sorts the vector"],
         "reserve affects capacity only; size stays as it was."),
        ("What is the difference between size() and capacity()?",
         "size is elements stored; capacity is allocated slots before reallocation",
         ["They are always equal", "capacity counts bytes", "size includes spare slots"],
         "capacity >= size; growth reallocates when size would exceed capacity."),
        ("Which operation is O(1) amortized on a vector?", "push_back",
         ["Insert at begin", "Erase at begin", "Search for a value"],
         "Appending occasionally reallocates but averages constant time."),
        ("What does v.clear() do to capacity?",
         "Size becomes 0; capacity is unchanged",
         ["Capacity becomes 0", "The vector is destroyed", "Elements become null pointers"],
         "clear removes elements but keeps the allocation."),
    ])
    s.facts("facts-b", [
        ("Why can iterators be invalidated by push_back?",
         "Reallocation moves the storage, so old iterators/pointers dangle",
         ["push_back sorts elements", "Iterators expire after one use", "The vector becomes const"],
         "Growth may allocate a new buffer and free the old one."),
        ("What does emplace_back do differently from push_back?",
         "Constructs the element in place from constructor arguments",
         ["Inserts at the front", "Removes duplicates", "Reserves memory"],
         "emplace_back forwards arguments to the element constructor."),
        ("Which algorithm removes consecutive duplicates after sorting?",
         "std::unique followed by erase", ["std::sort alone", "v.dedup()", "std::remove_copy"],
         "The erase-remove idiom with unique compacts then truncates."),
        ("What type does v.size() return?", "std::size_t (unsigned)",
         ["int", "long", "double"], "Sizes are unsigned size_t values."),
        ("How do you iterate a vector in reverse?",
         "for (auto it = v.rbegin(); it != v.rend(); ++it)",
         ["for (auto it = v.end(); it != v.begin(); --it) dereferencing end first", "v.reverse() then range-for", "Range-for with negative index"],
         "Reverse iterators rbegin/rend walk from last to first safely."),
    ])
    s.scenarios("scenarios", [
        ("You know roughly 10,000 items are coming into a vector. Avoid repeated reallocations by…",
         "Calling v.reserve(10000) before the loop",
         ["Calling v.resize(10000) then push_back", "Using a linked list", "Sorting after each push"],
         "reserve allocates once up front."),
        ("You must erase items matching a predicate from a vector. Idiomatic approach?",
         "Erase-remove: v.erase(std::remove_if(...), v.end())",
         ["Erase inside a forward index loop without adjusting", "Set matching items to 0", "Clear and rebuild by hand always"],
         "remove_if compacts survivors; erase truncates the tail."),
        ("Frequent insertions at the front of a sequence are required. Better container?",
         "std::deque, which supports efficient front insertion",
         ["std::vector with insert(begin)", "std::array", "std::string"],
         "Vector front-insertion shifts everything; deque does not."),
        ("A function reads a vector without modifying it. Parameter type?",
         "const std::vector<T>&", ["std::vector<T> by value", "std::vector<T>*", "auto&& always"],
         "Const reference avoids a copy and promises read-only access."),
        ("Indexes from user input access a vector. Safer accessor?",
         "v.at(i) inside try/catch, or check i < v.size() first",
         ["v[i] unchecked", "v.data()[i] unchecked", "v.back() always"],
         "Bounds checking turns crashes into handleable errors."),
    ])
    s.truths([
        ("v[0] is the first element of a non-empty vector.", True,
         "Indexing is zero-based."),
        ("push_back can invalidate pointers to elements.", True,
         "Reallocation moves the buffer."),
        ("std::vector elements are stored contiguously.", True,
         "Contiguous storage is guaranteed, like an array."),
        ("v.at(v.size()) returns the last element.", False,
         "It throws std::out_of_range; last index is size()-1."),
        ("Sorting a vector requires <algorithm>.", True,
         "std::sort is declared in <algorithm>."),
        ("A vector's capacity is always equal to its size.", False,
         "Capacity may exceed size to allow growth."),
    ])
    s.bugs([
        ("Why is this loop undefined behavior?",
         "for (std::size_t i = 0; i <= v.size(); ++i) std::cout << v[i];",
         "i reaches v.size(), one past the last valid index",
         ["size_t overflows", "v[i] needs at()", "++i skips elements"],
         "Use i < v.size()."),
        ("What goes wrong here?",
         "auto it = v.begin();\nv.push_back(99);\nstd::cout << *it;",
         "push_back may reallocate, invalidating it before dereference",
         ["begin() returns end()", "99 does not fit", "cout cannot print *it"],
         "Re-acquire iterators after any operation that may grow the vector."),
        ("Why does this erase loop skip elements?",
         "for (std::size_t i = 0; i < v.size(); ++i)\n  if (v[i] < 0) v.erase(v.begin() + i);",
         "After erasing, elements shift left but i still increments past the next one",
         ["erase needs an index", "v.size() is cached", "Negative values cannot be erased"],
         "Decrement i after erase, or use erase-remove_if."),
        ("What is the bug?",
         "std::vector<int> v;\nstd::cout << v[0];",
         "Indexing an empty vector is out of bounds (undefined behavior)",
         ["v needs reserve first", "cout prints vectors as 0", "0 is not a valid index type"],
         "Check v.empty() or use at() for checked access."),
        ("Why does the sum overflow for large inputs?",
         "int total = std::accumulate(v.begin(), v.end(), 0);",
         "The accumulator type is int because the initial value 0 is int",
         ["accumulate skips the first element", "v must be sorted", "total needs const"],
         "Pass 0LL to accumulate in long long."),
        ("What is wrong with this removal?",
         "std::remove(v.begin(), v.end(), 5);\nstd::cout << v.size();",
         "remove only compacts; size is unchanged until you erase the tail",
         ["remove deletes the vector", "5 must be a variable", "size() is wrong after sort"],
         "Use v.erase(std::remove(...), v.end())."),
    ])
    s.flush()


# ---------------------------------------------------------------- L8 pointers
def l8(bank, lid, idx):
    s = Les(bank, lid, idx, ["& takes an address; * follows a pointer to its value.",
                             "Pointer arithmetic moves in elements, not bytes.",
                             "A reference is an alias, not a copy."])
    for a, b in [(42, 50), (7, 9), (100, 1), (3, 3), (15, 25), (8, 80), (1, 2), (60, 6)]:
        s.out("out-deref", f"int score = {a};\nint* ptr = &score;\n*ptr = {b};\nstd::cout << score;",
              b, nd(b, a, a + b),
              f"ptr points at score, so *ptr = {b} writes through to score.")
    for vals, i in [([10, 20, 30, 40], 2), ([5, 6, 7], 1), ([9, 8, 7, 6], 3),
                    ([1, 2, 3], 0), ([4, 4, 4], 2), ([100, 200], 1),
                    ([3, 6, 9, 12, 15], 4), ([7, 7, 8], 2)]:
        s.out("out-ptr-arith", f"int arr[] = {{{', '.join(map(str, vals))}}};\nint* p = arr;\nstd::cout << *(p + {i});",
              vals[i], nd(vals[i], vals[0], i),
              f"p + {i} points at element {i} (arithmetic is in elements), so *(p + {i}) is {vals[i]}.")
    for a, b in [(42, 50), (1, 99), (10, 20), (7, 7), (5, 6), (100, 200), (3, 4), (9, 1)]:
        s.out("out-ref", f"int score = {a};\nint& ref = score;\nref = {b};\nstd::cout << score << \" \" << ref;",
              f"{b} {b}", sd(f"{b} {b}", f"{a} {b}", f"{b} {a}", f"{a} {a}"),
              "ref is another name for score, so assigning through ref changes both views.")
    for a, b in [(1, 2), (10, 20), (5, 9), (100, 1), (7, 3), (0, 8), (42, 24), (6, 6)]:
        s.out("out-swap-ptr", f"int x = {a}, y = {b};\nauto swap = [](int* p, int* q) {{\n  int t = *p; *p = *q; *q = t;\n}};\nswap(&x, &y);\nstd::cout << x << \" \" << y;",
              f"{b} {a}", sd(f"{b} {a}", f"{a} {b}", f"{b} {b}", ""),
              "Swapping through pointers exchanges the caller's variables.")
    for a in [5, 12, 0, 7, 99, 3, 21, 8]:
        s.out("out-double-ptr", f"int n = {a};\nint* p = &n;\nint** pp = &p;\n**pp += 1;\nstd::cout << n;",
              a + 1, nd(a + 1, a, a + 2),
              "**pp dereferences twice to reach n, so n increases by 1.")
    for a, b in [(10, 20), (5, 5), (1, 100), (8, 3), (50, 60), (7, 7), (2, 9), (30, 4)]:
        s.out("out-nullptr-check", f"int n = {a};\nint* p = nullptr;\nif (p == nullptr) p = &n;\nstd::cout << *p + {b};",
              a + b, nd(a + b, a, b),
              f"p starts null, the check assigns &n, so *p is {a} and the sum is {a + b}.")
    for a, b in [(3, 4), (10, 1), (6, 6), (8, 2), (5, 12), (9, 9), (1, 7), (20, 5)]:
        s.mc("mc-ptr-diff", f"int arr[] = {{{a}, {b}, {a + b}, {a * b}}}; int* p = &arr[3]; int* q = &arr[1]; What is p - q?",
             2, nd(2, 8, a),
             "Pointer difference counts elements between them: index 3 minus index 1 is 2.")
    s.facts("facts-a", [
        ("What does the & operator do in int* p = &score;?",
         "Takes the address of score", ["Creates a reference", "Bitwise ANDs score", "Declares a label"],
         "Unary & is address-of in an expression."),
        ("What is nullptr?", "A null pointer value of type std::nullptr_t",
         ["The integer 0 always", "An empty string", "A macro for NULL in all contexts"],
         "nullptr is type-safe and converts to any pointer type."),
        ("Can a reference be reseated to another variable?", "No; it aliases one object for its lifetime",
         ["Yes, with =", "Yes, with &", "Only if const"],
         "Assignment through a reference writes to the aliased object."),
        ("What does const int* p promise?",
         "The int pointed to cannot be modified through p",
         ["p itself cannot change", "p is null", "The int is in ROM"],
         "const before * protects the pointee; int* const protects the pointer."),
        ("What happens when you dereference nullptr?", "Undefined behavior",
         ["It returns 0", "It throws std::null_pointer", "It prints null"],
         "Dereferencing a null pointer is UB, often a crash."),
    ])
    s.facts("facts-b", [
        ("What does delete[] do versus delete?",
         "delete[] destroys an array allocated with new[]; delete destroys a single object",
         ["They are interchangeable", "delete[] only frees memory", "delete works on arrays too"],
         "Mismatching new/delete forms is undefined behavior."),
        ("Why prefer references over pointers for required parameters?",
         "A reference cannot be null and needs no dereferencing syntax",
         ["References are faster always", "Pointers cannot be parameters", "References can be reseated"],
         "Use pointers when null or reseating is meaningful."),
        ("What is a dangling pointer?",
         "A pointer to memory whose object has been destroyed",
         ["A pointer to nullptr", "A pointer with no type", "A const pointer"],
         "Dereferencing it is undefined behavior."),
        ("What does void* point to?", "An object of unknown type; it cannot be dereferenced directly",
         ["Nothing at all", "A function only", "An int"],
         "void* must be cast back to a concrete type before use."),
        ("Array name arr in int* p = arr; decays to what?",
         "A pointer to arr[0]", ["A copy of the array", "The array size", "A reference to the last element"],
         "Array-to-pointer decay yields &arr[0] in most expressions."),
    ])
    s.scenarios("scenarios", [
        ("An optional output parameter may be absent. Best type?",
         "A pointer, where nullptr means absent",
         ["A reference to a dummy", "A global variable", "An int flag plus reference"],
         "Pointers express optionality; references cannot be null."),
        ("You allocate an object whose lifetime is tied to the current scope. Best tool?",
         "A stack object or std::unique_ptr, not raw new/delete",
         ["Raw new with manual delete", "A global pointer", "malloc without free"],
         "RAII ties cleanup to scope exit, even on exceptions."),
        ("A function only reads a big struct. Parameter choice?",
         "const Struct&", ["Struct by value", "Struct* without const", "void*"],
         "Const reference: no copy, no modification, no null."),
        ("Two pointers must be compared for identity of the object. Compare…",
         "The pointer values themselves (p == q)",
         ["*p == *q always", "Their string forms", "sizeof(p)"],
         "p == q tests same address; *p == *q tests equal values."),
        ("Legacy C API fills a buffer via int* out. How to call it safely?",
         "Pass &variable (or buffer.data()) and check its return code",
         ["Pass the variable by value", "Pass nullptr and hope", "Cast the function"],
         "Address-of gives the API somewhere to write."),
    ])
    s.truths([
        ("A reference must be initialized when declared.", True,
         "References cannot be left unbound."),
        ("p + 1 advances a pointer by one byte.", False,
         "It advances by one element (sizeof the pointee)."),
        ("nullptr can be compared with any pointer type.", True,
         "It converts to any pointer type for comparison."),
        ("int* const p means the pointee is const.", False,
         "It means p itself is const; the pointee may change."),
        ("Deleting the same pointer twice is undefined behavior.", True,
         "Double free corrupts the heap."),
        ("A pointer can point to a function.", True,
         "Function pointers store callable addresses."),
    ])
    s.bugs([
        ("What is the bug?", "int* p;\n*p = 42;",
         "p is uninitialized and points nowhere valid; writing through it is UB",
         ["42 needs a cast", "p must be const", "*p is invalid syntax"],
         "Point p at a real object (or allocate) before dereferencing."),
        ("Why is this undefined behavior?",
         "int* p = new int(5);\ndelete p;\nstd::cout << *p;",
         "Use after free: p dangles after delete",
         ["new int(5) is invalid", "cout cannot print *p", "delete needs []"],
         "Set p = nullptr after delete and do not dereference it."),
        ("What goes wrong here?",
         "int arr[3] = {1, 2, 3};\nint* p = arr;\nstd::cout << *(p + 3);",
         "p + 3 is one past the end; dereferencing it is UB",
         ["arr decays to int", "p + 3 is a compile error", "cout prints the size"],
         "One-past-the-end pointers may be compared, not dereferenced."),
        ("Why does this leak / crash pattern occur?",
         "int* p = new int[10];\ndelete p;",
         "Array allocation needs delete[]; plain delete is UB",
         ["new int[10] needs parentheses", "p must be nullptr first", "delete cannot free heap memory"],
         "Match new[] with delete[], or use std::vector."),
        ("What is wrong with returning this pointer?",
         "int* make() {\n  int local = 7;\n  return &local;\n}",
         "local is destroyed on return; the pointer dangles",
         ["Functions cannot return pointers", "7 must be const", "local needs a header"],
         "Return by value, or allocate with a smart pointer."),
        ("Why does the swap not work?",
         "void swap(int* a, int* b) { int* t = a; a = b; b = t; }",
         "It swaps the local pointer copies, not the pointed-to values",
         ["Pointers cannot be swapped", "t must be int", "swap is a keyword"],
         "Swap *a and *b through a temporary int."),
    ])
    s.flush()


# ---------------------------------------------------------------- L9 structs/RAII
def l9(bank, lid, idx):
    s = Les(bank, lid, idx, ["Members are constructed in declaration order, destroyed in reverse.",
                             "unique_ptr owns exclusively; shared_ptr counts owners.",
                             "RAII ties cleanup to scope exit, even during exceptions."])
    for name, level in [("Sara", 5), ("Ali", 3), ("Mina", 9), ("Omar", 1),
                        ("Lina", 7), ("Karim", 4), ("Nour", 10), ("Hana", 2)]:
        s.out("out-aggregate", "struct User { std::string name; int level; };\n"
              f"User u{{\"{name}\", {level}}};\nstd::cout << u.name << \" \" << u.level;",
              f"{name} {level}", sd(f"{name} {level}", f"{level} {name}", name, ""),
              "Aggregate initialization fills members in declaration order.")
    for w, h in [(3, 4), (5, 5), (10, 2), (7, 6), (1, 9), (12, 3), (8, 8), (4, 15)]:
        s.out("out-method", "struct Rect {\n  int w, h;\n  int area() const { return w * h; }\n};\n"
              f"Rect r{{{w}, {h}}};\nstd::cout << r.area();",
              w * h, nd(w * h, w + h, 2 * (w + h)),
              f"area() multiplies the members: {w} * {h} = {w * h}.")
    for a, b in [("A", "B"), ("X", "Y"), ("first", "second"), ("outer", "inner"),
                 ("one", "two"), ("left", "right"), ("top", "bottom"), ("red", "blue")]:
        s.out("out-dtor-order", "struct Guard {\n  std::string id;\n  ~Guard() { std::cout << id; }\n};\n"
              f"{{\n  Guard g1{{\"{a}\"}};\n  Guard g2{{\"{b}\"}};\n}}\nstd::cout << \"done\";",
              f"{b}{a}done", sd(f"{b}{a}done", f"{a}{b}done", "done", f"{a}{b}"),
              "Local objects are destroyed in reverse construction order when the scope ends.")
    for name, level in [("Sara", 5), ("Ali", 3), ("Mina", 9), ("Omar", 1),
                        ("Lina", 7), ("Karim", 4), ("Nour", 10), ("Hana", 2)]:
        s.out("out-unique-ptr", "struct User { std::string name; int level; };\n"
              f"auto u = std::make_unique<User>(User{{\"{name}\", {level}}});\nstd::cout << u->name << \" \" << u->level;",
              f"{name} {level}", sd(f"{name} {level}", f"{level} {name}", "nullptr", ""),
              "make_unique creates the object; -> accesses members through the pointer.")
    for copies, val in [(1, 42), (2, 7), (3, 9), (0, 1), (4, 5), (5, 3), (2, 11), (3, 13)]:
        lines = "\n".join(f"auto p{i} = p;" for i in range(copies))
        code = f"auto p = std::make_shared<int>({val});\n" + (lines + "\n" if lines else "") + "std::cout << p.use_count();"
        s.out("out-shared-count", code, copies + 1, nd(copies + 1, copies, 1),
              f"Each shared_ptr copy shares ownership; with {copies} copies plus p, use_count is {copies + 1}.")
    for tag in ["file", "lock", "db", "socket", "temp", "cache", "log", "conn"]:
        s.out("out-raii-except", "struct Guard {\n  ~Guard() { std::cout << \"cleanup \"; }\n};\n"
              f"try {{\n  Guard g;\n  throw std::runtime_error(\"{tag}\");\n}} catch (const std::exception& e) {{\n  std::cout << e.what();\n}}",
              f"cleanup {tag}", sd(f"cleanup {tag}", f"{tag} cleanup", tag, "cleanup"),
              "Stack unwinding destroys g before the catch handler runs, so cleanup prints first.")
    for a, b in [(3, 4), (10, 20), (5, 5), (7, 1), (12, 8), (9, 9), (2, 6), (15, 3)]:
        s.mc("mc-ctor-init", f"struct Point {{ int x; int y; }}; Point p{{{a}, {b}}}; What is p.x + p.y?",
             a + b, nd(a + b, a * b, b - a),
             f"Members initialize in order: x={a}, y={b}, sum {a + b}.")
    s.facts("facts-a", [
        ("Default member access in a struct is…", "public",
         ["private", "protected", "internal"], "struct defaults to public; class defaults to private."),
        ("What does RAII stand for in practice?",
         "Resource Acquisition Is Initialization: cleanup in the destructor",
         ["Random Access Input Interface", "A garbage collector", "Reference counting only"],
         "The resource's lifetime is bound to an object's lifetime."),
        ("Which smart pointer expresses exclusive ownership?", "std::unique_ptr",
         ["std::shared_ptr", "std::weak_ptr", "Raw pointer"], "unique_ptr cannot be copied, only moved."),
        ("What does std::make_unique do?",
         "Allocates and constructs an object, returning a unique_ptr to it",
         ["Copies a unique_ptr", "Creates a shared_ptr", "Deletes an object"],
         "It is the exception-safe way to create unique_ptr-managed objects."),
        ("When is a local object's destructor called?",
         "When execution leaves its scope, including via exception",
         ["At program exit only", "When garbage collected", "Never automatically"],
         "Scope exit, normal or exceptional, destroys locals in reverse order."),
    ])
    s.facts("facts-b", [
        ("What is the rule of three/five about?",
         "If you define destructor/copy/move operations, you likely need to consider all of them",
         ["Classes may have at most five members", "Three constructors maximum", "Inheritance depth limits"],
         "Resource-owning classes must handle copying and moving consistently."),
        ("What does std::weak_ptr do?",
         "Observes a shared_ptr-managed object without keeping it alive",
         ["Owns exclusively", "Deletes the object early", "Copies the object"],
         "lock() upgrades it to shared_ptr if the object still exists."),
        ("Why prefer member initializer lists in constructors?",
         "Members are initialized directly instead of default-constructed then assigned",
         ["They run after the body", "They are required for all types", "They avoid destructors"],
         "Initialization is more efficient and required for const/reference members."),
        ("What does = default mean for a destructor?",
         "Use the compiler-generated implementation",
         ["Delete the destructor", "Make it virtual", "Delay destruction"],
         "= default requests the implicit behavior explicitly."),
        ("What does = delete on the copy constructor do?",
         "Makes the class non-copyable; copying fails to compile",
         ["Deletes copies at runtime", "Makes copies share memory", "Hides the constructor"],
         "Deleted functions participate in overload resolution and error if chosen."),
    ])
    s.scenarios("scenarios", [
        ("A class owns a file handle that must close on every exit path. Design?",
         "Wrap it in an RAII class whose destructor closes it",
         ["Remember to call close() before each return", "Use a global handle", "Leak it; the OS cleans up"],
         "RAII guarantees cleanup on returns and exceptions alike."),
        ("Ownership of a heap object transfers from a factory to the caller. Return type?",
         "std::unique_ptr<T>", ["T*", "std::shared_ptr<T> always", "T&"],
         "unique_ptr expresses transfer of exclusive ownership."),
        ("Several subsystems share a cache and it must live until the last user finishes. Use?",
         "std::shared_ptr", ["std::unique_ptr", "Raw pointer with manual delete", "A static raw pointer"],
         "Reference counting keeps it alive exactly as long as needed."),
        ("A parent and child point at each other with shared_ptr and never die. Fix?",
         "Make one direction a std::weak_ptr to break the cycle",
         ["Add more shared_ptrs", "Call delete manually", "Use raw new"],
         "Cycles keep counts above zero; weak_ptr does not contribute."),
        ("A struct is a plain data bundle with invariants none. Style?",
         "Public members with aggregate initialization",
         ["Getters/setters for every field", "Private everything plus friend", "A class with virtual methods"],
         "Plain aggregates are idiomatic for simple data."),
    ])
    s.truths([
        ("std::unique_ptr can be copied.", False,
         "It is move-only to preserve exclusive ownership."),
        ("Destructors run during exception stack unwinding.", True,
         "That is what makes RAII exception-safe."),
        ("struct and class differ only in default access and inheritance.", True,
         "Otherwise they are the same kind of type."),
        ("shared_ptr copies share one reference count.", True,
         "The object dies when the count reaches zero."),
        ("Members are destroyed in declaration order.", False,
         "Reverse declaration order."),
        ("make_shared is generally preferred over new with shared_ptr.", True,
         "One allocation for object plus control block, and exception safety."),
    ])
    s.bugs([
        ("Why does this fail to compile?",
         "auto p = std::make_unique<int>(5);\nauto q = p;",
         "unique_ptr is not copyable; ownership must be moved with std::move",
         ["make_unique needs a header for q", "int cannot be owned", "auto cannot deduce q"],
         "Use auto q = std::move(p); and p becomes null."),
        ("What is the leak here?",
         "void f() {\n  int* p = new int(5);\n  if (fail()) return;\n  delete p;\n}",
         "The early return skips delete; an RAII owner would clean up on every path",
         ["new int(5) is invalid", "fail() must be const", "delete needs []"],
         "Hold the resource in unique_ptr from the start."),
        ("Why is this destructor order surprising to the author?",
         "struct A { ~A() { std::cout << \"A\"; } };\nstruct B { A a; ~B() { std::cout << \"B\"; } };",
         "B's destructor body runs first, then member a is destroyed: prints BA",
         ["Members die before the enclosing object", "Destructors run alphabetically", "A is never destroyed"],
         "Destruction is the mirror of construction."),
        ("What is wrong with this copy?",
         "struct Buffer {\n  int* data = new int[10];\n  ~Buffer() { delete[] data; }\n};\nBuffer a; Buffer b = a;",
         "Default copy shares the pointer; both destructors delete[] the same array",
         ["Buffer needs a header", "new int[10] is invalid in a class", "b must be const"],
         "Apply the rule of three/five or store a std::vector instead."),
        ("Why might this print after the object is gone?",
         "User* u = new User{\"Ada\", 1};\ndelete u;\nstd::cout << u->name;",
         "Use after delete: u dangles once the object is destroyed",
         ["name is private", "delete needs []", "cout cannot print name"],
         "Do not touch an object after deleting it; prefer smart pointers."),
        ("What is the initialization-order bug?",
         "struct S {\n  int b;\n  int a;\n  S() : a(1), b(a + 1) {}\n};",
         "Members initialize in declaration order (b before a), so b reads uninitialized a",
         ["Initializer lists run alphabetically", "a(1) is invalid", "S needs a destructor"],
         "Order the initializer list to match declaration order."),
    ])
    s.flush()


# ---------------------------------------------------------------- L10 maps/sets
def l10(bank, lid, idx):
    s = Les(bank, lid, idx, ["std::map and std::set keep keys sorted.",
                             "operator[] inserts a default value for a missing key.",
                             "Sets store unique elements only."])
    for pairs, key in [([("Ali", 95), ("Sara", 98)], "Ali"),
                       ([("Mina", 80), ("Omar", 70), ("Lina", 90)], "Lina"),
                       ([("A", 1), ("B", 2)], "B"),
                       ([("cat", 3), ("dog", 4)], "cat"),
                       ([("red", 10), ("blue", 20), ("green", 30)], "green"),
                       ([("x", 7)], "x"),
                       ([("pen", 2), ("book", 5)], "book"),
                       ([("north", 1), ("south", 2)], "north")]:
        init = ", ".join(f'{{"{k}", {v}}}' for k, v in pairs)
        ans = dict(pairs)[key]
        s.out("out-map-lookup", f"std::map<std::string, int> scores = {{{init}}};\nstd::cout << scores[\"{key}\"];",
              ans, nd(ans, len(pairs), 0),
              f"The key \"{key}\" maps to {ans}.")
    for pairs in [[("b", 2), ("a", 1), ("c", 3)], [("z", 1), ("y", 2)],
                  [("dog", 1), ("cat", 2), ("bird", 3)], [("m", 1), ("a", 2), ("z", 3), ("b", 4)],
                  [("pear", 1), ("apple", 2)], [("k2", 1), ("k10", 2), ("k1", 3)],
                  [("sun", 1), ("moon", 2), ("star", 3)], [("b", 1), ("a", 2)]]:
        init = ", ".join(f'{{"{k}", {v}}}' for k, v in pairs)
        keys = sorted(k for k, _ in pairs)
        s.out("out-map-order", f"std::map<std::string, int> m = {{{init}}};\nfor (const auto& kv : m) std::cout << kv.first << \" \";",
              " ".join(keys) + " ",
              sd(" ".join(keys) + " ", " ".join(k for k, _ in pairs) + " ",
                 " ".join(reversed(keys)) + " ", ""),
              "std::map iterates in sorted key order, regardless of insertion order.")
    for vals in [[3, 1, 3, 2, 1], [5, 5, 5], [1, 2, 3, 4], [9, 7, 9, 7, 9],
                 [2, 2], [8, 3, 8, 3, 8, 3], [4, 1, 4, 1, 4], [6, 6, 7, 7]]:
        uniq = sorted(set(vals))
        s.out("out-set-dedup", f"std::set<int> s = {{{', '.join(map(str, vals))}}};\nstd::cout << s.size() << \" \" << *s.begin();",
              f"{len(uniq)} {uniq[0]}",
              sd(f"{len(uniq)} {uniq[0]}", f"{len(vals)} {vals[0]}",
                 f"{len(uniq)} {uniq[-1]}", ""),
              f"A set keeps unique sorted elements: {uniq}, so size is {len(uniq)} and begin is the smallest.")
    for vals, x in [([10, 20, 30, 40], 25), ([5, 15, 25], 15), ([1, 2, 3], 0),
                    ([100, 200], 150), ([7, 14, 21], 20), ([3, 6, 9], 9),
                    ([50, 60, 70], 55), ([2, 4, 8, 16], 5)]:
        lb = min(v for v in vals if v >= x)
        s.out("out-lower-bound", f"std::set<int> s = {{{', '.join(map(str, vals))}}};\nstd::cout << *s.lower_bound({x});",
              lb, nd(lb, x, vals[0]),
              f"lower_bound({x}) points at the first element >= {x}, which is {lb}.")
    for pairs, key in [([("Ali", 95), ("Sara", 98)], "Omar"),
                       ([("A", 1)], "B"), ([("cat", 3), ("dog", 4)], "fish"),
                       ([("x", 7), ("y", 8)], "z"), ([("red", 1)], "blue"),
                       ([("pen", 2)], "pencil"), ([("m", 5), ("n", 6)], "o"),
                       ([("sun", 1)], "moon")]:
        init = ", ".join(f'{{"{k}", {v}}}' for k, v in pairs)
        s.out("out-map-default", f"std::map<std::string, int> m = {{{init}}};\nstd::cout << m[\"{key}\"] << \" \" << m.size();",
              f"0 {len(pairs) + 1}",
              sd(f"0 {len(pairs) + 1}", f"0 {len(pairs)}", "error", ""),
              f"operator[] inserts a default 0 for missing key \"{key}\", growing the map.")
    for pairs, key in [([("Ali", 95), ("Sara", 98), ("Omar", 70)], "Sara"),
                       ([("A", 1), ("B", 2)], "A"), ([("x", 1), ("y", 2), ("z", 3)], "y"),
                       ([("cat", 1), ("dog", 2)], "cat"), ([("m", 1), ("n", 2), ("o", 3), ("p", 4)], "o"),
                       ([("red", 1), ("blue", 2)], "red"), ([("k", 9), ("j", 8)], "j"),
                       ([("sun", 1), ("moon", 2), ("star", 3)], "moon")]:
        init = ", ".join(f'{{"{k}", {v}}}' for k, v in pairs)
        s.out("out-map-erase", f"std::unordered_map<std::string, int> m = {{{init}}};\nm.erase(\"{key}\");\nstd::cout << m.size() << \" \" << m.count(\"{key}\");",
              f"{len(pairs) - 1} 0",
              sd(f"{len(pairs) - 1} 0", f"{len(pairs)} 0", f"{len(pairs) - 1} 1", ""),
              f"erase removes \"{key}\"; size drops and count for it becomes 0. (Lookup results do not depend on hash order.)")
    for vals, x in [([1, 2, 3, 4], 3), ([5, 6, 7], 9), ([10, 20], 10),
                    ([2, 4, 6, 8], 5), ([9, 9, 9], 9), ([1, 3, 5], 4),
                    ([7, 14, 21], 14), ([100], 100)]:
        v = 1 if x in set(vals) else 0
        s.mc("mc-set-count", f"std::set<int> s = {{{', '.join(map(str, vals))}}}; What does s.count({x}) return?",
             v, nd(v, len(vals), vals.count(x)),
             f"count on a set is 1 if {x} is present, else 0; here it is {v}.")
    s.facts("facts-a", [
        ("What is the average lookup complexity of std::unordered_map?",
         "O(1) average", ["O(log n)", "O(n)", "O(n log n)"],
         "Hashing gives constant-time average lookup."),
        ("What ordering does std::map maintain?", "Sorted by key",
         ["Insertion order", "Hash order", "Reverse insertion"],
         "It is typically a balanced binary search tree keyed in order."),
        ("What does m.find(key) return when the key is absent?",
         "m.end()", ["nullptr", "A default value", "It throws"],
         "find returns the end iterator; check before dereferencing."),
        ("Which container allows duplicate keys with sorted order?",
         "std::multimap", ["std::map", "std::set", "std::unordered_set"],
         "multimap/multiset permit equivalent keys."),
        ("What does insert return for std::map?",
         "A pair of iterator and bool saying whether insertion happened",
         ["Just the iterator", "The value", "Nothing"],
         "The bool is false when the key already existed."),
    ])
    s.facts("facts-b", [
        ("Why is m[key] not usable on a const map?",
         "operator[] may insert, so it is non-const; use find or at",
         ["Const maps have no keys", "[] needs an int", "It would sort the map"],
         "at() is the const, checked accessor."),
        ("What does std::set require of its element type by default?",
         "operator< for ordering", ["A hash function", "Equality only", "A default constructor"],
         "Ordered containers compare with std::less by default."),
        ("What does unordered_map need for a custom key type?",
         "A hash function and equality comparison",
         ["operator<", "A toString method", "Serialization"],
         "Hash containers bucket by hash and resolve collisions with ==."),
        ("Erasing from a map while iterating: safe pattern?",
         "it = m.erase(it); which returns the following iterator (C++17)",
         ["Erase then ++it on the old iterator", "Clear the map", "Restart from begin each time"],
         "erase returns an iterator following the removed element."),
        ("What does emplace do on a map?",
         "Constructs the pair in place from forwarded arguments",
         ["Inserts only if absent and returns bool only", "Sorts the map", "Removes duplicates"],
         "emplace avoids a temporary pair construction."),
    ])
    s.scenarios("scenarios", [
        ("Counting word frequencies in a document. Best container?",
         "unordered_map<string, int> with ++counts[word]",
         ["vector of pairs searched linearly", "set of words", "map from int to word"],
         "Hash map counting is the classic O(1)-per-word approach."),
        ("You must repeatedly find the smallest remaining key and iterate in order. Use?",
         "std::map (ordered)", ["unordered_map", "vector unsorted", "stack"],
         "Ordered maps give sorted iteration and lower_bound."),
        ("Checking membership in a large set of IDs, order irrelevant. Use?",
         "unordered_set for average O(1) contains",
         ["vector with linear search", "map from ID to bool always", "Sorted output each time"],
         "Hash sets are built for membership tests."),
        ("A cache keyed by a custom struct. What must you provide for unordered_map?",
         "A hash specialization (or hash functor) plus operator==",
         ["operator< only", "A print method", "Inheritance from a base"],
         "The container needs to hash and compare keys."),
        ("Leaderboard needs scores sorted, ties allowed, lookup by player. Design?",
         "map player->score plus sorting a snapshot for display, or multimap score->player",
         ["set of scores only", "unordered_map and hope order is sorted", "One giant string"],
         "Separate the lookup structure from the ranking view."),
    ])
    s.truths([
        ("std::map iteration order is sorted by key.", True,
         "Ordered associative containers maintain key order."),
        ("unordered_map iteration order is insertion order.", False,
         "It depends on hashes and bucket layout; do not rely on it."),
        ("m[key] on a missing key inserts a default value.", True,
         "That is why it cannot be used on const maps."),
        ("A std::set can contain duplicate values.", False,
         "Duplicates are rejected; use multiset for duplicates."),
        ("find() inserts the key if absent.", False,
         "find only looks up; it returns end() when absent."),
        ("map::at throws std::out_of_range for a missing key.", True,
         "at is the checked accessor."),
    ])
    s.bugs([
        ("Why does this grow the map unexpectedly?",
         "std::map<std::string, int> m;\nif (m[\"key\"] > 0) use();",
         "operator[] inserts a default 0 for the missing key during the check",
         ["map auto-adds all keys", "> inserts values", "m needs reserve"],
         "Use find or count to test presence without inserting."),
        ("What is the bug?",
         "auto it = m.find(\"x\");\nstd::cout << it->second;",
         "If x is absent, it is m.end() and dereferencing it is UB",
         ["find returns a value", "second needs parentheses", "m must be const"],
         "Check it != m.end() first."),
        ("Why does the loop skip or crash?",
         "for (auto it = m.begin(); it != m.end(); ++it)\n  if (it->second < 0) m.erase(it);",
         "erase invalidates it, then ++it uses the invalidated iterator",
         ["map cannot erase", "second is const", "begin() is invalid"],
         "Use it = m.erase(it) in the branch, else ++it."),
        ("Why is the count always 1 here?",
         "std::set<int> s;\ns.insert(5); s.insert(5);\nstd::cout << s.count(5);",
         "Sets store unique elements; the second insert is ignored",
         ["count returns bool", "insert needs a position", "5 is reserved"],
         "Use multiset if duplicates matter."),
        ("What is wrong with relying on this output order?",
         "std::unordered_map<int, int> m = {{1, 10}, {2, 20}, {3, 30}};\nfor (auto& kv : m) std::cout << kv.first;",
         "Unordered iteration order is unspecified and may differ across runs/libraries",
         ["unordered_map cannot iterate", "Keys must be strings", "cout skips ints"],
         "Use std::map when order matters."),
        ("Why does this fail to compile?",
         "const std::map<std::string, int> m = {{\"a\", 1}};\nstd::cout << m[\"a\"];",
         "operator[] is non-const because it may insert; use m.at(\"a\")",
         ["Const maps cannot be read", "\"a\" needs a variable", "map needs a header for const"],
         "at() and find() work on const maps."),
    ])
    s.flush()


# ---------------------------------------------------------------- L11 threads
def l11(bank, lid, idx):
    s = Les(bank, lid, idx, ["Only deterministic behavior is predictable; races are bugs.",
                             "join waits for a thread to finish.",
                             "Atomics make single operations indivisible."])
    for a, b in [(0, 10), (5, 3), (100, 1), (7, 7), (20, 30), (1, 99), (50, 50), (3, 4)]:
        s.out("out-atomic-add", f"std::atomic<int> total{{{a}}};\ntotal += {b};\nstd::cout << total.load();",
              a + b, nd(a + b, a, b),
              f"The atomic add updates total from {a} to {a + b}; load reads it back.")
    for a, b in [(5, 9), (0, 1), (42, 42), (10, 20), (7, 3), (100, 0), (1, 2), (8, 8)]:
        s.out("out-atomic-exchange", f"std::atomic<int> x{{{a}}};\nint old = x.exchange({b});\nstd::cout << old << \" \" << x.load();",
              f"{a} {b}", sd(f"{a} {b}", f"{b} {a}", f"{b} {b}", ""),
              "exchange atomically stores the new value and returns the previous one.")
    for a, b in [(0, 1), (5, 6), (10, 10), (3, 4), (100, 101), (7, 8), (1, 1), (9, 10)]:
        s.out("out-fetch-add", f"std::atomic<int> counter{{{a}}};\nint before = counter.fetch_add({b});\nstd::cout << before << \" \" << counter.load();",
              f"{a} {a + b}", sd(f"{a} {a + b}", f"{a + b} {a + b}", f"{a} {a}", ""),
              "fetch_add returns the value from before the addition.")
    for val in ["ready", "done", "loaded", "ok", "result", "value", "data", "answer"]:
        s.out("out-promise", "std::promise<std::string> p;\nstd::future<std::string> f = p.get_future();\n"
              f"p.set_value(\"{val}\");\nstd::cout << f.get();",
              val, sd(val, "future", "", "promise"),
              "The promise delivers the value; future::get retrieves it (blocking until set).")
    for a, b in [(3, 4), (10, 5), (7, 8), (1, 1), (12, 3), (9, 9), (20, 2), (6, 7)]:
        s.out("out-async-deferred", f"auto fut = std::async(std::launch::deferred, []() {{ return {a} * {b}; }});\nstd::cout << fut.get();",
              a * b, nd(a * b, a + b, a),
              "With launch::deferred the task runs lazily when get() is called, returning the product.")
    for n in [1, 2, 3, 5, 10, 7, 4, 6]:
        s.out("out-lock-guard", "std::mutex m;\nint total = 0;\n{\n  std::lock_guard<std::mutex> lock(m);\n"
              f"  total += {n};\n}}\nstd::cout << total;",
              n, nd(n, 0, n + 1),
              "lock_guard locks on construction and unlocks at scope exit; the guarded update still happens.")
    for a, b in [(2, 3), (5, 5), (10, 1), (7, 8), (4, 6), (9, 2), (12, 12), (1, 100)]:
        s.mc("mc-atomic-cas", f"std::atomic<int> x{{{a}}}; int expected = {a}; bool ok = x.compare_exchange_strong(expected, {b}); What are ok and x afterwards?",
             f"true and {b}", sd(f"true and {b}", f"false and {a}", f"true and {a}", f"false and {b}"),
             "The current value equals expected, so the exchange succeeds and stores the new value.")
    s.facts("facts-a", [
        ("What must you do with a std::thread before it is destroyed?",
         "join() it or detach() it", ["Delete it", "Lock it", "Nothing; destruction joins automatically"],
         "Destroying a joinable thread calls std::terminate."),
        ("What is a data race?",
         "Concurrent unsynchronized access to shared memory with at least one write",
         ["Two threads reading the same value", "A slow thread", "Using two mutexes"],
         "Data races are undefined behavior in C++."),
        ("What does std::lock_guard do on destruction?",
         "Unlocks the mutex it locked on construction",
         ["Locks again", "Destroys the mutex", "Joins a thread"],
         "It is RAII for mutexes."),
        ("What does future::get do if the value is not ready?",
         "Blocks until the value is available, then returns it (once)",
         ["Returns a default", "Throws immediately", "Returns nullptr"],
         "get waits and can be called only once on a future."),
        ("Which header declares std::thread?", "<thread>",
         ["<mutex>", "<future>", "<atomic>"], "Threads, mutexes, futures, and atomics each have their own header."),
    ])
    s.facts("facts-b", [
        ("How do you avoid deadlock with two mutexes?",
         "Always acquire them in a consistent global order (or use std::scoped_lock)",
         ["Lock faster", "Use more threads", "Unlock in random order"],
         "Consistent ordering prevents circular waiting."),
        ("What does std::async return?", "A std::future for the task's result",
         ["A thread id only", "The result directly", "A mutex"],
         "The future delivers the return value or exception."),
        ("Why pass arguments to std::thread by std::ref when needed?",
         "Thread arguments are copied by default; std::ref wraps a reference",
         ["Threads cannot take arguments", "ref makes it atomic", "It avoids joining"],
         "std::thread decays and copies its arguments."),
        ("What does condition_variable::wait require?",
         "A unique_lock on a mutex, and it releases the mutex while waiting",
         ["A lock_guard", "No lock", "An atomic bool only"],
         "wait atomically releases the mutex and sleeps until notified."),
        ("What is thread-local storage (thread_local)?",
         "Each thread gets its own copy of the variable",
         ["A variable shared by all threads", "A lock-free queue", "Stack memory only"],
         "thread_local variables have per-thread instances."),
    ])
    s.scenarios("scenarios", [
        ("Two threads increment a shared counter and the total is too low. Cause and fix?",
         "Lost updates from a data race; use std::atomic or a mutex",
         ["The CPU is slow; add sleep", "Ints overflow; use double", "Threads need detach"],
         "++ is read-modify-write; synchronization makes it atomic."),
        ("A worker thread must deliver a computed result to main. Cleanest tool?",
         "std::async / future, or promise-future pair",
         ["A global variable plus polling", "Printing from the thread", "detach and hope"],
         "Futures transport values and exceptions safely."),
        ("Locking a mutex and then calling code that may throw. Safe pattern?",
         "std::lock_guard so the destructor unlocks during unwinding",
         ["Manual lock/unlock pairs", "Never unlock", "Lock twice"],
         "RAII locking is exception-safe."),
        ("Threads A and B each lock one mutex then wait for the other. This is…",
         "Deadlock from inconsistent lock ordering",
         ["A data race on ints", "Starvation by priority", "A compiler bug"],
         "Fix by ordering locks consistently or using scoped_lock."),
        ("A background thread uses a reference to a local that goes out of scope. Fix?",
         "Join before scope exit, or pass data by value / shared ownership",
         ["Detach it", "Make the local volatile", "Sleep in main"],
         "Lifetime must cover the thread's use of the data."),
    ])
    s.truths([
        ("Destroying a joinable std::thread terminates the program.", True,
         "You must join or detach first."),
        ("Reading a shared variable from two threads without writes is safe.", True,
         "Concurrent reads are not a data race."),
        ("std::atomic<int> increment is a single atomic operation.", True,
         "operator++ on atomics is atomic (with seq_cst by default)."),
        ("detach() makes a thread's lifetime management automatic and safe.", False,
         "Detached threads can outlive the data they use."),
        ("A mutex protects data only if every access holds the lock.", True,
         "One unguarded access reintroduces the race."),
        ("future::get can be called repeatedly to re-read the value.", False,
         "It moves the value out; a second get is invalid."),
    ])
    s.bugs([
        ("What is wrong here?",
         "std::thread t([]() { work(); });\n// end of scope, no join",
         "Destroying a joinable thread calls std::terminate; join or detach it",
         ["work must be static", "Lambdas cannot run on threads", "t needs a mutex"],
         "Always decide the thread's fate explicitly."),
        ("Why is the total unreliable?",
         "int total = 0;\nauto inc = [&]() { for (int i = 0; i < 1000; ++i) ++total; };\nstd::thread a(inc), b(inc);\na.join(); b.join();",
         "Both threads race on total; increments are lost without atomic/mutex",
         ["join returns too early", "1000 is too large", "Lambdas capture by reference illegally"],
         "Make total std::atomic<int> or guard it with a mutex."),
        ("What is the deadlock risk?",
         "// Thread 1: lock(m1); lock(m2);\n// Thread 2: lock(m2); lock(m1);",
         "Opposite acquisition orders can circularly wait forever",
         ["Mutexes cannot be nested", "lock is not thread-safe", "Two mutexes need three threads"],
         "Use a global lock order or std::scoped_lock(m1, m2)."),
        ("Why might this print garbage?",
         "std::string msg = \"hi\";\nstd::thread t([&]() { std::cout << msg; });\nt.detach();\n// msg goes out of scope",
         "The detached thread may read msg after it is destroyed",
         ["cout is not thread-safe for strings", "detach copies msg", "msg must be const"],
         "Join the thread or capture msg by value."),
        ("What is wrong with this wait?",
         "std::condition_variable cv;\nstd::mutex m;\ncv.wait(std::unique_lock<std::mutex>(m));",
         "wait without a predicate can wake spuriously and proceed too early",
         ["unique_lock cannot be temporary", "cv needs a thread", "wait returns a value"],
         "Use cv.wait(lock, predicate) to re-check the condition."),
        ("Why does the argument not update?",
         "void fill(int& x) { x = 5; }\nint n = 0;\nstd::thread t(fill, n);\nt.join();",
         "std::thread copies arguments; n was copied, so fill modified the copy. Pass std::ref(n)",
         ["fill must return int", "join resets n", "Threads cannot take references at all"],
         "Wrap reference arguments in std::ref."),
    ])
    s.flush()


# ---------------------------------------------------------------- L12 exceptions
def l12(bank, lid, idx):
    s = Les(bank, lid, idx, ["The first matching catch handler wins.",
                             "Catch by const reference to avoid slicing.",
                             "Destructors run during stack unwinding."])
    for msg in ["Disk full", "Not found", "Timeout", "Bad input", "Denied",
                "Offline", "Overflow", "Missing"]:
        s.out("out-basic-catch", f"try {{\n  throw std::runtime_error(\"{msg}\");\n}} catch (const std::exception& e) {{\n  std::cout << e.what();\n}}",
              msg, sd(msg, "exception", "runtime_error", ""),
              f"what() returns the message the exception was constructed with: \"{msg}\".")
    for n in [0, 1, 2, 5, 10, 3, 7, 9]:
        v = "zero" if n == 0 else "positive"
        s.out("out-throw-int", f"try {{\n  if ({n} == 0) throw 0;\n  std::cout << \"positive\";\n}} catch (int code) {{\n  std::cout << \"zero\";\n}}",
              v, sd(v, "zero" if v == "positive" else "positive", "0", ""),
              "throw transfers control to the matching catch; otherwise execution continues normally.")
    for kind, tag in [("range", "a"), ("logic", "b"), ("runtime", "c"),
                      ("range", "d"), ("logic", "e"), ("runtime", "f"),
                      ("range", "g"), ("logic", "h")]:
        exc = {"range": "std::out_of_range", "logic": "std::logic_error",
               "runtime": "std::runtime_error"}[kind]
        s.out("out-catch-order", f"try {{\n  throw {exc}(\"{tag}\");\n}} catch (const std::logic_error&) {{\n  std::cout << \"logic\";\n}} catch (const std::exception&) {{\n  std::cout << \"generic\";\n}}",
              "logic" if kind in ("range", "logic") else "generic",
              sd("logic" if kind in ("range", "logic") else "generic",
                 "generic" if kind in ("range", "logic") else "logic", "x", ""),
              "Handlers are tried in order; out_of_range derives from logic_error, runtime_error does not.")
    for text in ["42x", "7", " 12", "-5", "100abc", "3.9", "0", "2024year"]:
        import re
        v = int(re.match(r"\s*-?\d+", text).group())
        s.out("out-stoi", f"std::cout << std::stoi(\"{text}\");", v,
              nd(v, 0, len(text)),
              f"std::stoi parses the leading integer and stops at the first non-digit: {v}.")
    for text in ["abc", "", "x42", "--1", " ", "hello", "?", "NaN-ish"]:
        s.out("out-stoi-throws", f"try {{\n  std::cout << std::stoi(\"{text}\");\n}} catch (const std::invalid_argument&) {{\n  std::cout << \"invalid\";\n}}",
              "invalid", sd("invalid", "0", text, "crash"),
              "With no leading digits to parse, stoi throws std::invalid_argument.")
    for msg in ["retry", "fallback", "default", "cached", "empty", "guest", "zero", "none"]:
        s.out("out-rethrow", "auto attempt = []() {\n  try { throw std::runtime_error(\"fail\"); }\n"
              "  catch (...) { std::cout << \"log \"; throw; }\n};\n"
              f"try {{ attempt(); }} catch (const std::exception&) {{ std::cout << \"{msg}\"; }}",
              f"log {msg}", sd(f"log {msg}", msg, "log", "fail"),
              "throw; rethrows the current exception after logging, so the outer handler still runs.")
    for n in [2, 3, 4, 5, 6, 7, 8, 9]:
        s.mc("mc-finally", f"A function has {n} return paths and must release a resource on all of them. In C++, the idiomatic mechanism is…",
             "RAII: a destructor that runs on every scope exit",
             ["A finally block", "goto cleanup at each return", "A global flag"],
             "C++ has no finally; RAII destructors cover returns and exceptions uniformly.")
    s.facts("facts-a", [
        ("Which base class do standard exceptions derive from?", "std::exception",
         ["std::error", "std::throwable", "std::runtime_error for all"],
         "Catching const std::exception& catches the standard hierarchy."),
        ("Why catch exceptions by const reference?",
         "It avoids copying and slicing, preserving the dynamic type",
         ["References are required syntax", "It makes what() faster only", "It prevents rethrow"],
         "Catch-by-value slices derived exceptions to the base."),
        ("What does noexcept promise?",
         "The function will not let an exception escape; if one does, terminate is called",
         ["The function never throws internally at all", "The function is inline", "The function ignores errors"],
         "noexcept is a contract enforced by std::terminate."),
        ("What happens if no catch handler matches?",
         "std::terminate is called and the program ends",
         ["The exception is ignored", "main restarts", "It returns an error code"],
         "Uncaught exceptions terminate the program."),
        ("Which header declares std::runtime_error?", "<stdexcept>",
         ["<exception>", "<error>", "<throw>"],
         "Standard exception types live in <stdexcept>; std::exception in <exception>."),
    ])
    s.facts("facts-b", [
        ("Why should destructors not throw?",
         "Throwing during stack unwinding calls std::terminate",
         ["Destructors cannot contain throw syntax", "It leaks memory always", "It is only a style issue"],
         "Destructors are implicitly noexcept."),
        ("What does catch (...) do?", "Catches any exception type",
         ["Catches only std::exception", "Rethrows automatically", "Ignores the exception silently by requirement"],
         "Catch-all is useful for cleanup-then-rethrow."),
        ("When is throwing appropriate versus returning an error code?",
         "For exceptional failures the caller cannot reasonably handle locally",
         ["For normal control flow like loop exit", "For every invalid user keystroke", "Never in C++"],
         "Exceptions separate error handling from the happy path."),
        ("What does std::exception_ptr allow?",
         "Capturing an exception to rethrow it later, e.g. across threads",
         ["Deleting exceptions", "Printing stack traces", "Catching by value"],
         "current_exception/rethrow_exception transport exceptions."),
        ("Move constructors should usually be marked…", "noexcept",
         ["virtual", "explicit", "static"],
         "Containers like vector only move elements during growth if moves are noexcept."),
    ])
    s.scenarios("scenarios", [
        ("A constructor fails halfway after acquiring a resource. What cleans up?",
         "Destructors of already-constructed members (RAII)",
         ["The object's own destructor", "The garbage collector", "Nothing; it leaks by design"],
         "The enclosing destructor does not run, but member destructors do."),
        ("Library code must report a file-open failure to distant callers. Best?",
         "Throw a specific exception type carrying context",
         ["Print and exit(1)", "Return -1 with no documentation", "Set a global flag"],
         "Exceptions propagate with type and message intact."),
        ("A noexcept callback lets an exception escape. Result?",
         "std::terminate ends the program",
         ["The exception is swallowed", "It converts to an error code", "The caller catches it"],
         "noexcept boundaries are hard limits."),
        ("You catch, log, and want the caller to handle it too. Pattern?",
         "catch (...) { log(); throw; }",
         ["catch (...) { log(); }", "throw new exception without context", "return from catch"],
         "Bare throw; rethrows the original exception."),
        ("Parsing user input that is often invalid, in a hot path. Consider?",
         "A non-throwing parse (e.g. std::from_chars) returning an error code",
         ["Exceptions for every keystroke", "Ignoring invalid input", "Crashing with a message"],
         "Expected failures can be cheaper as values than exceptions."),
    ])
    s.truths([
        ("Catch handlers are tried in the order written.", True,
         "First matching handler wins; order derived before base."),
        ("Catching by value preserves the derived exception type.", False,
         "It slices to the catch parameter's type."),
        ("Stack unwinding destroys local objects.", True,
         "That is the foundation of RAII."),
        ("throw; outside a catch block rethrows the last exception.", False,
         "It is only valid while handling an exception; otherwise terminate."),
        ("std::out_of_range derives from std::logic_error.", True,
         "It is in the logic_error family."),
        ("Exceptions should be used for ordinary loop termination.", False,
         "That is normal control flow, not an exceptional condition."),
    ])
    s.bugs([
        ("Why does the specific handler never run?",
         "try { risky(); }\ncatch (const std::exception&) { generic(); }\ncatch (const std::runtime_error&) { specific(); }",
         "The base-class handler matches first; derived handlers must come earlier",
         ["runtime_error is not an exception", "catch order is alphabetical", "risky must be noexcept"],
         "Order catch blocks from most to least derived."),
        ("What is lost here?",
         "try { risky(); } catch (std::exception e) { std::cout << e.what(); }",
         "Catch by value slices the exception; what() may lose derived behavior",
         ["e needs a pointer", "what() needs an argument", "exception cannot be caught"],
         "Catch by const reference."),
        ("Why can this terminate the program?",
         "struct S { ~S() { throw std::runtime_error(\"x\"); } };",
         "Destructors are noexcept; throwing out of one calls terminate, especially during unwinding",
         ["Structs cannot throw", "runtime_error needs a header in destructors", "S must be a class"],
         "Handle errors inside the destructor instead of throwing."),
        ("What is the bug in this cleanup?",
         "void f() {\n  FILE* fp = open();\n  risky();  // may throw\n  close(fp);\n}",
         "If risky() throws, close(fp) is skipped; wrap fp in RAII",
         ["open() returns void", "risky must be const", "close needs a reference"],
         "RAII cleanup runs on exceptional exits too."),
        ("Why is this catch useless?",
         "try { risky(); } catch (...) { }",
         "It silently swallows every exception, hiding bugs",
         ["catch (...) is invalid syntax", "It catches nothing", "risky cannot throw"],
         "At minimum log, and usually rethrow or handle specifically."),
        ("What goes wrong when this throws?",
         "int* p = new int[100];\nrisky();\ndelete[] p;",
         "The exception skips delete[], leaking the array",
         ["new int[100] is invalid", "risky frees p", "delete[] needs a size"],
         "Hold the array in unique_ptr<int[]> or a vector."),
    ])
    s.flush()


# ---------------------------------------------------------------- L13 namespaces
def l13(bank, lid, idx):
    s = Les(bank, lid, idx, ["std:: qualifies names from the standard library.",
                             "using-declarations bring one name in; using-directives bring many.",
                             "Headers declare; source files define."])
    for word in ["hello", "namespace", "header", "compiler", "linker", "module", "include", "scope"]:
        s.out("out-using-decl", f"using std::string;\nstring word = \"{word}\";\nstd::cout << word.size();",
              len(word), nd(len(word), len(word) + 1, 0),
              f"The using-declaration lets you write string for std::string; \"{word}\" has {len(word)} characters.")
    for a, b in [(3, 9), (10, 2), (5, 5), (7, 1), (100, 99), (8, 8), (4, 12), (6, 3)]:
        s.out("out-qualified", f"std::cout << std::max({a}, {b}) << \" \" << std::min({a}, {b});",
              f"{max(a, b)} {min(a, b)}", sd(f"{max(a, b)} {min(a, b)}",
                                              f"{min(a, b)} {max(a, b)}", f"{a} {b}", ""),
              "std::max/min from <algorithm> return the larger/smaller argument.")
    for name, age in [("Ada", 36), ("Alan", 41), ("Grace", 85), ("Edsger", 72),
                      ("Barbara", 84), ("Donald", 86), ("Margaret", 87), ("Dennis", 70)]:
        s.out("out-pair", f"auto person = std::make_pair(std::string(\"{name}\"), {age});\nstd::cout << person.first << \" \" << person.second;",
              f"{name} {age}", sd(f"{name} {age}", f"{age} {name}", name, ""),
              "std::pair bundles two values as first and second.")
    for secs in [90, 150, 3600, 45, 600, 125, 7200, 30]:
        s.out("out-chrono", f"auto d = std::chrono::seconds({secs});\n"
              "std::cout << std::chrono::duration_cast<std::chrono::minutes>(d).count();",
              secs // 60, nd(secs // 60, secs, secs // 60 + 1),
              f"duration_cast to minutes truncates: {secs} seconds is {secs // 60} whole minutes.")
    for word, ch in [("banana", "a"), ("hello", "l"), ("mississippi", "s"),
                     ("programming", "m"), ("namespace", "a"), ("header", "e"),
                     ("compiler", "i"), ("linker", "k")]:
        v = word.count(ch)
        s.out("out-std-count", f"std::string w = \"{word}\";\nstd::cout << std::count(w.begin(), w.end(), '{ch}');",
              v, nd(v, len(word), 1),
              f"std::count tallies occurrences of '{ch}' in \"{word}\": {v}.")
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30, 40], [7], [2, 4, 6],
                 [9, 9, 9], [100, 1], [3, 1, 4, 1]]:
        s.out("out-alias", "using IntVec = std::vector<int>;\n"
              f"IntVec v = {{{', '.join(map(str, vals))}}};\nstd::cout << v.size() << \" \" << v[0];",
              f"{len(vals)} {vals[0]}", sd(f"{len(vals)} {vals[0]}",
                                            f"{vals[0]} {len(vals)}", str(len(vals)), ""),
              "A type alias is just another name for std::vector<int>.")
    for a, b, c in [(1, 2, 3), (10, 20, 30), (5, 5, 5), (7, 8, 9),
                    (0, 1, 0), (4, 3, 2), (9, 9, 1), (6, 6, 6)]:
        s.mc("mc-tuple", f"auto t = std::make_tuple({a}, {b}, {c}); What is std::get<1>(t)?",
             b, nd(b, a, c), "std::get<1> retrieves the second element (zero-based index).")
    s.facts("facts-a", [
        ("What does #include <vector> do?",
         "Inserts the declarations from the vector header into this translation unit",
         ["Links the vector library", "Compiles vector.cpp", "Creates a namespace"],
         "Preprocessing pastes header contents before compilation."),
        ("Why avoid using namespace std; in a header?",
         "It pollutes the namespace of every file that includes the header",
         ["It is illegal in headers", "It slows the linker", "std cannot be used in headers"],
         "Headers should qualify names or use narrow using-declarations."),
        ("What is an include guard / #pragma once for?",
         "Preventing a header's contents being included twice in one translation unit",
         ["Speeding up the linker", "Hiding private members", "Declaring namespaces"],
         "Double inclusion would redefine types and functions."),
        ("What is the one-definition rule (ODR)?",
         "Each entity must have exactly one definition across the program (with inline exceptions)",
         ["One function per file", "One namespace per project", "Headers may define everything"],
         "Violating ODR causes link errors or undefined behavior."),
        ("What does an anonymous namespace give its contents?",
         "Internal linkage: visible only in this translation unit",
         ["Global visibility", "Faster code", "Automatic inlining"],
         "It is the modern replacement for static at namespace scope."),
    ])
    s.facts("facts-b", [
        ("What is ADL (argument-dependent lookup)?",
         "Unqualified calls also search the namespaces of their argument types",
         ["A linker optimization", "Automatic header inclusion", "A type of template"],
         "ADL is why std::swap can be found for std types without qualification in generic code."),
        ("Where should a non-inline function definition normally live?",
         "In a .cpp file, with its declaration in the header",
         ["In the header, always", "In main only", "In a namespace block in each file"],
         "Definitions in headers cause multiple-definition link errors."),
        ("What does extern declare?",
         "A variable defined in another translation unit",
         ["A function with C linkage only", "A global constant", "A deleted variable"],
         "extern int x; declares without defining."),
        ("Nested namespace syntax namespace a::b { } arrived in…", "C++17",
         ["C++98", "C++11", "C++23 only"], "C++17 added the compact nested namespace syntax."),
        ("What is a translation unit?",
         "One source file plus everything it includes, after preprocessing",
         ["One function", "The whole program", "A header file"],
         "Compilation happens per translation unit; linking combines them."),
    ])
    s.scenarios("scenarios", [
        ("Two libraries both define a function log(). How do you call each unambiguously?",
         "Qualify with namespaces: liba::log() and libb::log()",
         ["Rename your file", "Use using namespace for both", "Add more parameters"],
         "Namespaces exist precisely to prevent name collisions."),
        ("A header defines a global variable and three .cpp files include it; link fails. Fix?",
         "Declare it extern in the header and define it in one .cpp (or inline variable, C++17)",
         ["Make it static in the header for one shared copy", "Remove the header", "Rename per file"],
         "static would give each file its own copy; extern/inline gives one."),
        ("Compile times explode because a header includes everything. Improvement?",
         "Forward-declare types and include only what the header needs",
         ["Add using namespace std", "Move code into macros", "Include the .cpp files"],
         "Reducing header dependencies cuts rebuild cascades."),
        ("A helper used in one .cpp should not clash with others. Put it in…",
         "An anonymous namespace in that .cpp",
         ["The global namespace", "std namespace", "A header"],
         "Internal linkage hides it from other translation units. Never add to std."),
        ("Generic code swaps two std::string values and should find the efficient swap. Rely on…",
         "ADL with using std::swap; swap(a, b);",
         ["std::swap always, ignoring custom swaps", "Manual temp copies", "memcpy"],
         "The using+unqualified idiom picks the best swap via ADL."),
    ])
    s.truths([
        ("using namespace std; is required to use std::cout.", False,
         "Qualification always works without it."),
        ("Headers typically contain declarations, not definitions.", True,
         "Definitions belong in .cpp files, templates/inline aside."),
        ("Adding your own functions to namespace std is allowed.", False,
         "It is undefined behavior except for certain specializations."),
        ("#pragma once prevents multiple inclusion of a header.", True,
         "It is widely supported as an include guard alternative."),
        ("A namespace can be reopened in multiple files.", True,
         "Namespaces are open; declarations accumulate."),
        ("Inline variables (C++17) can be defined in a header.", True,
         "The linker merges them into one instance."),
    ])
    s.bugs([
        ("Why the link error 'multiple definition of counter'?",
         "// config.h\nint counter = 0;\n// included by three .cpp files",
         "Each translation unit defines counter; declare extern in the header, define once in a .cpp",
         ["counter must be const", "Headers cannot contain ints", "Three files is too many"],
         "Or mark it inline (C++17) for a single shared instance."),
        ("Why does this header break other files?",
         "// utils.h\nusing namespace std;\nstring name();",
         "The using-directive leaks into every includer, causing name clashes",
         ["string cannot be returned", "Headers need include guards only", "std is not a namespace"],
         "Write std::string in headers."),
        ("What is missing here?",
         "// point.h\nstruct Point { int x, y; };\n// included twice in one file",
         "An include guard or #pragma once, so Point is not redefined",
         ["A namespace", "A semicolon after the struct in the .cpp", "using namespace std"],
         "Guards make repeated inclusion harmless."),
        ("Why 'undefined reference' at link time?",
         "// math.h: int square(int);\n// main.cpp calls square(4); no math.cpp exists",
         "The function is declared but never defined",
         ["square needs a namespace", "int cannot be returned", "main cannot call functions"],
         "Provide the definition in a .cpp and link it."),
        ("What is wrong with this declaration?",
         "namespace std {\n  int my_helper() { return 1; }\n}",
         "Adding new declarations to namespace std is undefined behavior",
         ["my_helper must be inline", "std needs a header", "Functions cannot be in namespaces"],
         "Put helpers in your own namespace."),
        ("Why does the compiler not find helper()?",
         "// a.cpp defines helper() in anonymous namespace\n// b.cpp calls helper()",
         "Anonymous-namespace contents have internal linkage, invisible to other files",
         ["helper needs to be static in b.cpp", "Linker is broken", "helper must return void"],
         "Declare it in a header in a named namespace to share it."),
    ])
    s.flush()


# ---------------------------------------------------------------- L14 polymorphism
def l14(bank, lid, idx):
    s = Les(bank, lid, idx, ["Virtual calls dispatch on the dynamic type.",
                             "A pure virtual function makes a class abstract.",
                             "Base destructors should be virtual for polymorphic deletion."])
    for kind, msg in [("Email", "hi"), ("Sms", "yo"), ("Push", "alert"),
                      ("Email", "report"), ("Sms", "code"), ("Push", "update"),
                      ("Email", "invoice"), ("Sms", "reminder")]:
        s.out("out-dispatch", "struct Notifier {\n  virtual void send(const std::string& m) const = 0;\n  virtual ~Notifier() = default;\n};\n"
              "struct Email : Notifier {\n  void send(const std::string& m) const override { std::cout << \"Email: \" << m; }\n};\n"
              "struct Sms : Notifier {\n  void send(const std::string& m) const override { std::cout << \"Sms: \" << m; }\n};\n"
              "struct Push : Notifier {\n  void send(const std::string& m) const override { std::cout << \"Push: \" << m; }\n};\n"
              f"{kind} n;\nconst Notifier& ref = n;\nref.send(\"{msg}\");",
              f"{kind}: {msg}", sd(f"{kind}: {msg}", f"Notifier: {msg}", msg, ""),
              "The virtual call dispatches to the override of the object's dynamic type.")
    for a, b in [("base", "derived"), ("A", "B"), ("parent", "child"),
                 ("shape", "circle"), ("animal", "dog"), ("vehicle", "car"),
                 ("logger", "file"), ("worker", "manager")]:
        s.out("out-slicing", "struct Base {\n  virtual std::string name() const { return \""
              + a + "\"; }\n  virtual ~Base() = default;\n};\n"
              "struct Derived : Base {\n  std::string name() const override { return \""
              + b + "\"; }\n};\nDerived d;\nBase copy = d;\nstd::cout << copy.name();",
              a, sd(a, b, "Base", ""),
              "Copying into a Base object slices off the Derived part; copy really is a Base.")
    for a, b in [("base", "derived"), ("A", "B"), ("parent", "child"),
                 ("shape", "circle"), ("animal", "dog"), ("vehicle", "car"),
                 ("logger", "file"), ("worker", "manager")]:
        s.out("out-vdtor", "struct Base {\n  virtual ~Base() { std::cout << \"~"
              + a + " \"; }\n};\n"
              "struct Derived : Base {\n  ~Derived() override { std::cout << \"~"
              + b + " \"; }\n};\n"
              "std::unique_ptr<Base> p = std::make_unique<Derived>();\np.reset();\nstd::cout << \"done\";",
              f"~{b} ~{a} done", sd(f"~{b} ~{a} done", f"~{a} ~{b} done",
                                     f"~{a} done", "done"),
              "The virtual destructor ensures Derived's destructor runs first, then Base's.")
    for is_derived, extra in [(True, 7), (False, 1), (True, 3), (False, 2),
                              (False, 5), (True, 9), (False, 4), (True, 6)]:
        decl = "Derived obj;" if is_derived else "Base obj;"
        s.out("out-dynamic-cast", "struct Base { virtual ~Base() = default; };\n"
              f"struct Derived : Base {{ int extra = {extra}; }};\n"
              f"{decl}\nBase* p = &obj;\nDerived* d = dynamic_cast<Derived*>(p);\n"
              "std::cout << (d ? \"derived\" : \"base\");",
              "derived" if is_derived else "base",
              sd("derived" if is_derived else "base",
                 "base" if is_derived else "derived", "nullptr", "error"),
              "dynamic_cast checks the dynamic type at runtime and yields nullptr on mismatch.")
    for r in [1, 2, 3, 4, 5, 6, 7, 10]:
        area = 3 * r * r  # integer pi approx used in snippet
        s.out("out-interface-area", "struct Shape {\n  virtual int area() const = 0;\n  virtual ~Shape() = default;\n};\n"
              "struct Circle : Shape {\n  int r;\n  explicit Circle(int radius) : r(radius) {}\n"
              "  int area() const override { return 3 * r * r; }\n};\n"
              f"std::unique_ptr<Shape> s = std::make_unique<Circle>({r});\nstd::cout << s->area();",
              area, nd(area, r * r, 6 * r),
              f"Through the Shape interface, Circle::area computes 3*{r}*{r} = {area}.")
    for vals in [[1, 2], [3, 4, 5], [10], [7, 8], [2, 2, 2], [5, 6, 7, 8], [9], [4, 4]]:
        init = ", ".join(f"std::make_unique<Const>({v})" for v in vals)
        s.out("out-poly-container", "struct Expr {\n  virtual int value() const = 0;\n  virtual ~Expr() = default;\n};\n"
              "struct Const : Expr {\n  int v;\n  explicit Const(int x) : v(x) {}\n"
              "  int value() const override { return v; }\n};\n"
              f"std::vector<std::unique_ptr<Expr>> items;\n"
              + "\n".join(f"items.push_back(std::make_unique<Const>({v}));" for v in vals)
              + "\nint total = 0;\nfor (const auto& e : items) total += e->value();\nstd::cout << total;",
              sum(vals), nd(sum(vals), len(vals), vals[-1]),
              "A vector of unique_ptr<Base> holds heterogeneous derived objects; virtual calls sum their values.")
    for a, b in [(2, 3), (5, 1), (10, 10), (7, 2), (4, 9), (6, 6), (1, 8), (12, 3)]:
        s.mc("mc-override", f"struct B {{ virtual int f() const {{ return {a}; }} }}; struct D : B {{ int f() const override {{ return {b}; }} }}; D d; const B& r = d; What is r.f()?",
             b, nd(b, a, a + b),
             "Virtual dispatch selects D::f through the base reference.")
    s.facts("facts-a", [
        ("What makes a class abstract?", "Having at least one pure virtual function",
         ["Having a virtual destructor", "Being in a namespace", "Having private members"],
         "Abstract classes cannot be instantiated directly."),
        ("What does override guarantee?",
         "The function really overrides a base virtual; otherwise compile error",
         ["It makes the function virtual", "It hides the base function", "It is only a comment"],
         "override catches signature mismatches at compile time."),
        ("Why must a polymorphic base have a virtual destructor?",
         "So deleting through a base pointer destroys the derived object fully",
         ["To allow inheritance", "To make the class abstract", "For faster calls"],
         "Without it, derived cleanup is skipped (undefined behavior)."),
        ("What is object slicing?",
         "Copying a derived object into a base object, losing derived parts",
         ["Splitting an object across threads", "Deleting half an object", "A compiler optimization"],
         "Store polymorphic objects by pointer/reference, not by value."),
        ("What does final do on a class or virtual function?",
         "Prevents further derivation or overriding",
         ["Makes it const", "Deletes it", "Makes it static"],
         "final seals the inheritance hierarchy at that point."),
    ])
    s.facts("facts-b", [
        ("Can a constructor be virtual?", "No; construction knows the exact type being built",
         ["Yes, always", "Only in abstract classes", "Only with override"],
         "Virtual dispatch needs a complete object; use factory functions instead."),
        ("What is the difference between static and dynamic type?",
         "Static is the declared type; dynamic is the actual object's type",
         ["Static means const", "Dynamic means heap-allocated", "They are always equal"],
         "Virtual calls use the dynamic type."),
        ("What does dynamic_cast to a reference do on failure?",
         "Throws std::bad_cast", ["Returns nullptr", "Returns a default", "Undefined behavior"],
         "Pointer casts yield nullptr; reference casts throw."),
        ("Why prefer composition over deep inheritance?",
         "It is more flexible and avoids fragile base-class coupling",
         ["Inheritance is banned in modern C++", "Composition is always faster", "Virtual functions are deprecated"],
         "Inherit for substitutability (is-a), compose for has-a."),
        ("What does protected access allow?",
         "Derived classes can access the member; unrelated code cannot",
         ["Everyone can access", "Only friends", "Only the class itself"],
         "protected is the middle ground between private and public."),
    ])
    s.scenarios("scenarios", [
        ("A payment system must support card, PayPal, and bank transfer interchangeably. Design?",
         "An abstract PaymentMethod interface with derived implementations",
         ["A switch on a type string everywhere", "One class with flags", "Copy-pasted functions"],
         "Polymorphism localizes each method's behavior in its class."),
        ("Adding a new shape type forces edits in five switch statements. Better design?",
         "Virtual functions on a Shape interface (open/closed principle)",
         ["Bigger switches", "Macros per shape", "Global variables"],
         "New types should add code, not modify existing dispatch."),
        ("A base class is used polymorphically but has no virtual destructor. Risk?",
         "Deleting derived objects through base pointers skips derived cleanup",
         ["Slower construction", "Larger objects only", "No risk"],
         "Add a virtual destructor to polymorphic bases."),
        ("You need a container of mixed derived objects. Store…",
         "std::vector<std::unique_ptr<Base>>",
         ["std::vector<Base> by value", "std::vector<void*>", "Separate vectors per type always"],
         "Pointers avoid slicing and preserve dynamic type."),
        ("A derived class accidentally declares f(int) instead of overriding f(double). Prevention?",
         "Mark it override so the compiler errors",
         ["Add a comment", "Make f final in derived", "Rename the class"],
         "override turns silent hiding into a compile error."),
    ])
    s.truths([
        ("An abstract class cannot be instantiated.", True,
         "It exists to be derived from."),
        ("Virtual function calls are resolved at compile time.", False,
         "They dispatch at runtime based on dynamic type (devirtualization aside)."),
        ("A derived object can be used wherever its public base is expected.", True,
         "That is substitutability, the point of public inheritance."),
        ("override is required for a function to override.", False,
         "It is optional but strongly recommended as a check."),
        ("Deleting through a base pointer without virtual destructor is UB.", True,
         "The derived destructor may not run."),
        ("Interfaces in C++ are classes with only pure virtual functions.", True,
         "C++ has no interface keyword; abstract classes serve the role."),
    ])
    s.bugs([
        ("Why does this print the base version?",
         "struct B { void f() { std::cout << \"B\"; } };\nstruct D : B { void f() { std::cout << \"D\"; } };\nD d; B& r = d; r.f();",
         "f is not virtual, so the call binds statically to B::f",
         ["r must be a pointer", "D::f needs override keyword to exist", "References cannot call methods"],
         "Declare B::f virtual for dynamic dispatch."),
        ("What is the slicing bug?",
         "std::vector<Base> items;\nitems.push_back(Derived{});",
         "The Derived object is sliced into a Base when stored by value",
         ["vector cannot hold Base", "push_back needs a pointer type declared", "Derived{} is invalid"],
         "Store unique_ptr<Base> instead."),
        ("Why is this deletion undefined behavior?",
         "struct B { ~B() {} };\nstruct D : B { std::string s; };\nB* p = new D;\ndelete p;",
         "B's destructor is not virtual, so D's members may not be destroyed",
         ["new D needs parentheses", "string cannot be a member", "delete needs []"],
         "Give polymorphic bases virtual destructors."),
        ("Why does this fail to compile?",
         "struct Shape { virtual double area() const = 0; };\nShape s;",
         "Shape is abstract because area() is pure virtual",
         ["area must return int", "Shape needs a constructor", "virtual needs override"],
         "Instantiate a derived class that implements area()."),
        ("What is wrong with this override attempt?",
         "struct B { virtual void draw() const; };\nstruct D : B { void draw() override; };",
         "D::draw lacks const, so it does not override; override correctly errors",
         ["draw must return int", "override is misspelled", "B::draw must be pure"],
         "Match the signature exactly, including const."),
        ("Why might this dynamic_cast always return nullptr?",
         "struct B { };\nstruct D : B { };\nB* p = new D;\nD* d = dynamic_cast<D*>(p);",
         "B is not polymorphic (no virtual functions), so dynamic_cast cannot work",
         ["D must be final", "new D is invalid", "dynamic_cast needs references"],
         "Add a virtual function (typically the destructor) to the base."),
    ])
    s.flush()


# ---------------------------------------------------------------- L15 testing
def l15(bank, lid, idx):
    s = Les(bank, lid, idx, ["Tests should be fast, isolated, and deterministic.",
                             "assert checks in debug builds; it vanishes with NDEBUG.",
                             "Compare floating point with a tolerance."])
    for a, b in [(2, 3), (10, 5), (7, 8), (1, 1), (100, 23), (6, 6), (9, 4), (15, 15)]:
        s.out("out-assert-pass", f"int sum = {a} + {b};\nassert(sum == {a + b});\nstd::cout << \"ok \" << sum;",
              f"ok {a + b}", sd(f"ok {a + b}", "assert failed", str(a + b), ""),
              "The assertion holds, so execution continues to the print.")
    for a, b, expected in [(2, 3, 5), (4, 4, 9), (10, 1, 11), (7, 7, 14),
                           (5, 5, 10), (3, 9, 13), (8, 2, 10), (6, 6, 12)]:
        v = "pass" if a + b == expected else "fail"
        s.out("out-check-eq", "auto check = [](int actual, int expected) {\n"
              "  std::cout << (actual == expected ? \"pass\" : \"fail\");\n};\n"
              f"check({a} + {b}, {expected});",
              v, sd(v, "fail" if v == "pass" else "pass", str(a + b), ""),
              f"{a} + {b} is {a + b}, which {'equals' if v == 'pass' else 'does not equal'} the expected {expected}.")
    for a, b in [(0.1 + 0.2, 0.3), (1.0, 1.0), (2.5, 2.5000001), (3.14, 3.15),
                 (0.5, 0.5), (1.1, 1.1000001), (9.99, 9.98), (4.0, 4.0000001)]:
        v = "near" if abs(a - b) < 1e-6 else "far"
        s.out("out-near", f"double a = {a!r}, b = {b!r};\n"
              "std::cout << (std::abs(a - b) < 1e-6 ? \"near\" : \"far\");",
              v, sd(v, "far" if v == "near" else "near", "equal", ""),
              "Tolerance comparison treats tiny floating-point differences as equal.")
    for expr, v in [("sizeof(char)", 1), ("sizeof(bool) >= 1", 1),
                    ("sizeof(int) >= 2", 1), ("sizeof(double) >= sizeof(float)", 1),
                    ("sizeof(long long) >= 8", 1), ("alignof(char)", 1),
                    ("sizeof(short) >= 2", 1), ("sizeof(void*) >= 4", 1)]:
        s.out("out-static-assert", f"static_assert({expr}, \"check\");\nstd::cout << \"compiled\";",
              "compiled", sd("compiled", "error", str(v), ""),
              "static_assert is checked at compile time; passing means the program runs and prints.")
    for n in [0, 1, 5, 10, 3, 7, 100, 42]:
        s.out("out-expect-throw", "auto divide = [](int a, int b) {\n"
              "  if (b == 0) throw std::invalid_argument(\"zero\");\n  return a / b;\n};\n"
              f"try {{ std::cout << divide({n}, 0); }} catch (const std::invalid_argument&) {{ std::cout << \"threw\"; }}",
              "threw", sd("threw", "0", str(n), "crash"),
              "The test verifies the function throws on invalid input instead of dividing by zero.")
    for vals in [[3, 1, 2], [5, 4, 3, 2, 1], [1], [2, 2, 1], [9, 7, 8],
                 [4, 4, 4], [10, 1, 10], [6, 5]]:
        sv = sorted(vals)
        s.out("out-sort-test", f"std::vector<int> v = {{{', '.join(map(str, vals))}}};\n"
              "std::sort(v.begin(), v.end());\n"
              "std::cout << (std::is_sorted(v.begin(), v.end()) ? \"sorted\" : \"unsorted\") << \" \" << v.front();",
              f"sorted {sv[0]}", sd(f"sorted {sv[0]}", f"unsorted {sv[0]}",
                                     f"sorted {vals[0]}", ""),
              "After sorting, is_sorted holds and front() is the minimum.")
    for goal, correct, wrong in [
            ("verify two ints are equal and continue the test either way",
             "EXPECT_EQ(expected, actual)", ["ASSERT_EQ(expected, actual)", "EXPECT_TRUE(expected = actual)", "EXPECT_NEAR(expected, actual, 0)"]),
            ("stop the test immediately if a pointer is null, before dereferencing it",
             "ASSERT_NE(ptr, nullptr)", ["EXPECT_NE(ptr, nullptr)", "EXPECT_EQ(ptr, nullptr)", "ASSERT_TRUE(ptr == nullptr)"]),
            ("compare two computed doubles that may differ by rounding",
             "EXPECT_NEAR(expected, actual, 1e-9)", ["EXPECT_EQ(expected, actual)", "EXPECT_TRUE(expected == actual)", "ASSERT_STREQ(expected, actual)"]),
            ("verify that parsing invalid input throws std::invalid_argument",
             "EXPECT_THROW(parse(\"x\"), std::invalid_argument)", ["EXPECT_EQ(parse(\"x\"), 0)", "ASSERT_NO_THROW(parse(\"x\"))", "EXPECT_TRUE(parse(\"x\"))"]),
            ("check that an error message contains a substring",
             "EXPECT_THAT(msg, testing::HasSubstr(\"timeout\"))", ["EXPECT_EQ(msg, \"timeout\")", "EXPECT_STREQ(msg, \"timeout\")", "ASSERT_TRUE(msg.empty())"]),
            ("verify a boolean condition holds",
             "EXPECT_TRUE(cache.contains(key))", ["EXPECT_EQ(cache.contains(key), 1) is the only option", "ASSERT_FALSE(cache.contains(key))", "EXPECT_NEAR(cache.contains(key), true, 0)"]),
            ("compare two std::vectors element by element",
             "EXPECT_EQ(expectedVec, actualVec)", ["EXPECT_TRUE(expectedVec.data() == actualVec.data())", "EXPECT_STREQ(expectedVec, actualVec)", "ASSERT_EQ(expectedVec.size(), actualVec.size()) alone"]),
            ("verify that invalid usage crashes the process (death test)",
             "EXPECT_DEATH(die(), \".*\")", ["EXPECT_THROW(die(), std::exception)", "ASSERT_TRUE(die())", "EXPECT_EQ(die(), 0)"])]:
        s.mc("mc-assert-choice",
             f"In GoogleTest, you want to {goal}. Best assertion?",
             correct, wrong,
             "Pick the assertion matching the check: EXPECT_* records and continues, ASSERT_* aborts the test.")
    s.facts("facts-a", [
        ("What does EXPECT_EQ(a, b) do in GoogleTest?",
         "Records a non-fatal failure if a != b and continues the test",
         ["Aborts the test immediately", "Prints a and b", "Compares pointers"],
         "EXPECT_* continues; ASSERT_* aborts the current test."),
        ("What is a test fixture?",
         "Shared setup/teardown code for a group of tests (SetUp/TearDown)",
         ["A mock object", "A test data file", "The test runner"],
         "Fixtures factor common arrangement out of each test."),
        ("What does assert do when NDEBUG is defined?",
         "It expands to nothing; the check is removed",
         ["It throws instead", "It prints a warning", "It becomes static_assert"],
         "Release builds typically define NDEBUG, disabling assert."),
        ("What is a mock object?",
         "A test double that verifies interactions, e.g. expected calls",
         ["A copy of production data", "A slow test", "A compiler flag"],
         "Mocks check behavior; stubs provide canned answers."),
        ("What does TEST(MathTest, AddsNumbers) define?",
         "A test case named AddsNumbers in the MathTest suite",
         ["A function AddsNumbers in namespace MathTest", "A macro expansion error", "A fixture class only"],
         "GoogleTest registers it for the test runner."),
    ])
    s.facts("facts-b", [
        ("What is the Arrange-Act-Assert pattern?",
         "Set up inputs, run the code, then verify the outcome",
         ["Sort tests alphabetically", "A build order", "Assert before acting"],
         "AAA keeps tests readable and focused."),
        ("Why avoid tests depending on wall-clock time?",
         "They become flaky and slow; inject a fake clock instead",
         ["Time cannot be measured", "Tests run at night", "Clocks are not in headers"],
         "Deterministic tests are trustworthy tests."),
        ("What does code coverage measure?",
         "Which lines/branches tests executed, not whether assertions are good",
         ["Test quality directly", "Bug count", "Performance"],
         "High coverage with weak assertions can still miss bugs."),
        ("What is a regression test?",
         "A test capturing a past bug so it cannot silently return",
         ["A performance benchmark", "A test that runs backwards", "Deleting old tests"],
         "Fix the bug, keep the test forever."),
        ("How do you test that code throws?",
         "EXPECT_THROW(statement, ExceptionType) in GoogleTest",
         ["EXPECT_EQ with nullptr", "try/catch is forbidden in tests", "ASSERT_TRUE(false)"],
         "EXPECT_THROW verifies the exception type is raised."),
    ])
    s.scenarios("scenarios", [
        ("A bug report includes exact inputs that crash the parser. First step?",
         "Write a failing test with those inputs, then fix",
         ["Fix by guessing", "Delete the parser", "Add logging only"],
         "A regression test proves the fix and prevents recurrence."),
        ("Tests pass alone but fail when run together. Likely cause?",
         "Shared mutable state between tests; isolate each test",
         ["The runner is broken", "Too many assertions", "Tests need sleep"],
         "Order dependence means tests are not independent."),
        ("A function reads the system clock directly, making tests flaky. Refactor?",
         "Inject a clock interface; tests supply a fake",
         ["Mock the operating system", "Run tests at midnight", "Remove the tests"],
         "Dependency injection makes time controllable."),
        ("Comparing two doubles in a test with EXPECT_EQ keeps failing. Use?",
         "EXPECT_NEAR or EXPECT_DOUBLE_EQ with tolerance",
         ["EXPECT_TRUE(a == b)", "Cast to int", "Print both and eyeball"],
         "Floating-point comparisons need tolerance."),
        ("A slow integration test suite discourages running tests. Strategy?",
         "Keep fast unit tests separate; run integration tests in CI",
         ["Delete slow tests", "Run tests monthly", "Add sleeps to unit tests"],
         "Fast feedback locally, thorough checks in CI."),
    ])
    s.truths([
        ("assert is suitable for validating user input in production.", False,
         "assert disappears with NDEBUG; validate input with real checks."),
        ("static_assert failures are compile errors.", True,
         "It is evaluated during compilation."),
        ("A test with no assertions can still catch crashes.", True,
         "It verifies the code runs without crashing, though weakly."),
        ("Mocks and stubs are exactly the same thing.", False,
         "Stubs provide answers; mocks verify interactions."),
        ("Tests should be independent of execution order.", True,
         "Shared state makes suites flaky."),
        ("EXPECT_* failures abort the whole test program.", False,
         "They record failure and continue; ASSERT_* aborts the test."),
    ])
    s.bugs([
        ("Why is this test useless?",
         "TEST(Math, Adds) {\n  EXPECT_EQ(add(2, 3), add(2, 3));\n}",
         "It compares the function to itself; any wrong result passes",
         ["EXPECT_EQ needs strings", "add must be const", "TEST needs a fixture"],
         "Compare against an independently known expected value: 5."),
        ("What is the flakiness source?",
         "TEST(Cache, Expires) {\n  cache.put(\"k\", 1);\n  std::this_thread::sleep_for(std::chrono::seconds(2));\n  EXPECT_FALSE(cache.has(\"k\"));\n}",
         "Real time and sleeps make it slow and timing-sensitive; inject a fake clock",
         ["sleep_for needs a mutex", "cache cannot expire", "EXPECT_FALSE is wrong"],
         "Control time in tests instead of waiting for it."),
        ("Why does this assertion vanish in release?",
         "assert(ptr != nullptr);\nptr->run();",
         "NDEBUG disables assert, so the null check disappears and run() may crash",
         ["ptr is const", "assert needs a header in release", "run() is virtual"],
         "Use a real check for conditions that must hold in production."),
        ("What is wrong with this floating-point test?",
         "EXPECT_EQ(0.1 + 0.2, 0.3);",
         "Binary floating point makes exact equality fail; use EXPECT_NEAR",
         ["0.3 is not a double", "EXPECT_EQ cannot take doubles", "Addition is not allowed in tests"],
         "Compare with a tolerance."),
        ("Why do these tests interfere?",
         "int counter = 0;\nTEST(A, One) { EXPECT_EQ(++counter, 1); }\nTEST(B, Two) { EXPECT_EQ(++counter, 1); }",
         "Shared global state makes results depend on test order",
         ["counter must be const", "TEST names clash", "++ is invalid in tests"],
         "Give each test its own fixture state."),
        ("What is the side-effect bug?",
         "assert(++calls > 0);\n// release build: calls never increments",
         "The increment inside assert disappears with NDEBUG, changing behavior",
         ["++calls is invalid", "assert returns bool", "calls must be atomic"],
         "Never put required side effects inside assert."),
    ])
    s.flush()


# ---------------------------------------------------------------- L16 move semantics
def l16(bank, lid, idx):
    s = Les(bank, lid, idx, ["std::move is a cast to rvalue; the move happens in the constructor/assignment.",
                             "Moved-from objects are valid but unspecified; reassign before relying on them.",
                             "unique_ptr move transfers ownership and nulls the source."])
    for vals in [[1, 2, 3], [5, 5], [10, 20, 30, 40], [7], [2, 4, 6],
                 [9, 9, 9], [100, 1], [3, 1, 4, 1]]:
        s.out("out-move-vector", f"std::vector<int> a = {{{', '.join(map(str, vals))}}};\n"
              "std::vector<int> b = std::move(a);\nstd::cout << b.size() << \" \" << b[0];",
              f"{len(vals)} {vals[0]}", sd(f"{len(vals)} {vals[0]}",
                                            f"{vals[0]} {len(vals)}", "0 0", ""),
              "Moving transfers the buffer to b, which now holds all elements.")
    for val in [5, 42, 7, 100, 1, 99, 3, 2024]:
        s.out("out-move-unique", f"auto p = std::make_unique<int>({val});\nauto q = std::move(p);\n"
              "std::cout << *q << \" \" << (p == nullptr);",
              f"{val} 1", sd(f"{val} 1", f"{val} 0", "0 1", ""),
              "After the move, q owns the int and p is guaranteed null.")
    for word in ["Antigravity", "hello", "move", "semantics", "vector", "string", "rvalue", "lvalue"]:
        s.out("out-move-string", f"std::string s = \"{word}\";\nstd::vector<std::string> names;\nnames.push_back(std::move(s));\n"
              "s = \"reused\";\nstd::cout << names[0] << \" \" << s;",
              f"{word} reused", sd(f"{word} reused", f"reused {word}", word, ""),
              "The string's buffer moves into the vector; the moved-from s can be reassigned and reused.")
    for n in [1, 2, 3, 5, 10, 7, 4, 100]:
        s.out("out-reserve", f"std::vector<int> v;\nv.reserve({n});\n"
              f"for (int i = 0; i < {n}; ++i) v.push_back(i);\nstd::cout << v.size() << \" \" << v.back();",
              f"{n} {n - 1}", sd(f"{n} {n - 1}", f"{n} {n}", f"{n - 1} {n - 1}", ""),
              f"reserve pre-allocates capacity; after {n} pushes size is {n} and back is {n - 1}.")
    for a, b in [(1, 2), (10, 20), (5, 9), (100, 1), (7, 7), (3, 4), (8, 8), (42, 24)]:
        s.out("out-swap", f"std::string x = \"{a}\", y = \"{b}\";\nstd::swap(x, y);\nstd::cout << x << \" \" << y;",
              f"{b} {a}", sd(f"{b} {a}", f"{a} {b}", f"{b} {b}", ""),
              "std::swap exchanges values, using moves internally for efficiency.")
    for name, level in [("Sara", 5), ("Ali", 3), ("Mina", 9), ("Omar", 1),
                        ("Lina", 7), ("Karim", 4), ("Nour", 10), ("Hana", 2)]:
        s.out("out-emplace", "struct User { std::string name; int level; };\n"
              "std::vector<User> users;\n"
              f"users.emplace_back(User{{\"{name}\", {level}}});\nstd::cout << users[0].name << \" \" << users.size();",
              f"{name} 1", sd(f"{name} 1", f"1 {name}", name, ""),
              "emplace_back constructs the element in the vector's storage.")
    for a in [5, 10, 3, 7, 20, 1, 12, 8]:
        s.mc("mc-move-int", f"int x = {a}; int y = std::move(x); What are x and y afterwards?",
             f"Both are {a}", sd(f"Both are {a}", f"x is 0, y is {a}",
                                 f"x is unspecified, y is {a}", "x is null"),
             "Moving a trivial type like int is just a copy; x keeps its value.")
    s.facts("facts-a", [
        ("What does std::move actually do?",
         "Casts its argument to an rvalue reference, enabling move operations",
         ["Moves bytes immediately", "Deletes the source", "Copies faster"],
         "std::move itself moves nothing; the receiving constructor/assignment does."),
        ("What is an rvalue?",
         "A temporary or expiring value that can be moved from",
         ["A variable on the right of =", "A const object", "A pointer"],
         "Rvalues bind to T&& parameters, selecting move operations."),
        ("What state is a moved-from std::vector in?",
         "Valid but unspecified; safe to destroy, assign to, or clear",
         ["Guaranteed empty by the standard for all types", "Null and unusable", "Identical to before"],
         "Only some types (like unique_ptr) guarantee a specific moved-from state."),
        ("Why mark move constructors noexcept?",
         "Containers like vector only use moves during reallocation if they cannot throw",
         ["It makes them inline", "It is required syntax", "It prevents copying"],
         "Otherwise vector falls back to copying for exception safety."),
        ("What is perfect forwarding?",
         "Passing arguments preserving their lvalue/rvalue nature via std::forward",
         ["Forwarding headers", "Moving everything", "A linker feature"],
         "Templates with T&& and std::forward<T> preserve value category."),
    ])
    s.facts("facts-b", [
        ("When does the compiler generate move operations automatically?",
         "When no copy/move/destructor is user-declared (rule of zero territory)",
         ["Always", "Never", "Only for structs"],
         "User-declaring copy operations or a destructor suppresses implicit moves."),
        ("What is copy elision?",
         "Constructing a return value directly in the caller's storage, skipping copy/move",
         ["Deleting copies", "A linker pass", "Moving instead of copying always"],
         "Mandatory elision applies to prvalues in C++17."),
        ("Why return large objects by value instead of via out-parameters?",
         "Move semantics and elision make it efficient and clear",
         ["Out-parameters are illegal", "Return by value copies always", "It uses globals"],
         "Modern C++ favors return-by-value."),
        ("What does std::forward do that std::move does not?",
         "Conditionally casts based on the original value category",
         ["Moves twice", "Copies lvalues", "Deletes temporaries"],
         "forward preserves lvalueness; move always casts to rvalue."),
        ("What is the rule of zero?",
         "Prefer classes needing no custom destructor/copy/move by using RAII members",
         ["Zero members allowed", "Zero-cost abstractions only", "No constructors"],
         "Let smart pointers/containers handle resources; defaults then work."),
    ])
    s.scenarios("scenarios", [
        ("A function takes ownership of a string argument it will store. Parameter style?",
         "Take std::string by value and std::move it into the member",
         ["const std::string& then copy always", "std::string&& only", "A raw char*"],
         "By-value + move handles both lvalues and rvalues efficiently."),
        ("Profiling shows vector reallocations dominating. First fix?",
         "reserve() the expected capacity before filling",
         ["Use a linked list", "Sort less often", "Make elements smaller by truncating data"],
         "One allocation instead of repeated growth copies/moves."),
        ("A class holds a unique_ptr member and needs to be movable. What to declare?",
         "Defaulted move constructor/assignment; delete or default copies appropriately",
         ["A copy constructor copying the pointer", "Nothing; it is copyable", "A virtual destructor only"],
         "unique_ptr makes the class move-only by default."),
        ("Passing a temporary vector into a function that stores it. Efficient signature?",
         "void store(std::vector<int> v) and move v into place",
         ["void store(const std::vector<int>&) then copy", "void store(int*)", "Global vector"],
         "The temporary moves into the parameter, then into storage."),
        ("Code moves from a variable then reads it later. Review verdict?",
         "Bug risk: moved-from state is unspecified; reassign or restructure",
         ["Fine; moved-from equals original", "Fine if it compiles", "Only slow"],
         "Treat moved-from objects as empty shells until reassigned."),
    ])
    s.truths([
        ("std::move performs the move itself.", False,
         "It is only a cast; the move constructor/assignment does the work."),
        ("Moved-from objects can safely be destroyed.", True,
         "They remain valid objects."),
        ("unique_ptr's moved-from state is nullptr.", True,
         "That guarantee is specific to unique_ptr."),
        ("Returning a local vector by value copies all elements.", False,
         "Elision/move transfers the buffer."),
        ("const objects can be moved from efficiently.", False,
         "Moving from const falls back to copying."),
        ("emplace_back can avoid a temporary element.", True,
         "It constructs in place from arguments."),
    ])
    s.bugs([
        ("Why is this read unreliable?",
         "std::string s = \"data\";\nstd::string t = std::move(s);\nstd::cout << s.size();",
         "s is moved-from; its size is unspecified until reassigned",
         ["s.size() throws", "move deletes s", "t shares s's buffer"],
         "Only destroy, assign, or clear a moved-from object."),
        ("Why does this copy instead of move?",
         "const std::string s = \"data\";\nstd::string t = std::move(s);",
         "Moving from a const object binds to the copy constructor instead",
         ["std::move needs a header", "Strings cannot move", "t must be const"],
         "Drop const if you intend to move from it."),
        ("What is the performance bug?",
         "std::vector<int> v;\nfor (int i = 0; i < 100000; ++i) v.push_back(i);",
         "Repeated reallocation as v grows; reserve(100000) first",
         ["push_back is O(n) each", "int overflow at 100000", "Loops cannot fill vectors"],
         "Growth is amortized but reserve avoids the copies entirely."),
        ("Why does this class fail to move in a vector?",
         "struct S {\n  S(S&&) noexcept = default;\n  S(const S&) = delete;\n  std::unique_ptr<int> p;\n};",
         "It is actually movable; the bug would be expecting copies to work",
         ["unique_ptr blocks moves", "noexcept prevents moves", "S needs a destructor"],
         "Move-only types work in vectors; copying them does not compile."),
        ("What is wrong with this forwarding?",
         "template <typename T>\nvoid relay(T&& arg) { target(std::move(arg)); }",
         "It always moves, even when arg was an lvalue; use std::forward<T>(arg)",
         ["Templates cannot take references", "target needs a header", "T&& is an rvalue only"],
         "Perfect forwarding preserves the caller's value category."),
        ("Why is this return pessimizing?",
         "std::vector<int> make() {\n  std::vector<int> v = {1, 2, 3};\n  return std::move(v);\n}",
         "std::move on a local return prevents copy elision (NRVO)",
         ["Vectors cannot be returned", "move needs a cast", "v must be static"],
         "Just return v; elision or implicit move applies."),
    ])
    s.flush()


_BUILDERS = [l1, l2, l3, l4, l5, l6, l7, l8, l9, l10, l11, l12, l13, l14, l15, l16]


def build(bank, lessons):
    global _POOL
    _POOL = bank.pool
    for idx, (lid, _name) in enumerate(lessons):
        _BUILDERS[idx](bank, lid, idx)


def verify(bank):
    """Compile every outputPrediction snippet in the pool with g++ and
    compare captured stdout (trailing newlines stripped) to the answer."""
    import subprocess
    import tempfile
    from pathlib import Path

    questions = [q for q in (_POOL or bank["questions"])
                 if q["type"] == "outputPrediction"]
    parts = [
        "#include <bits/stdc++.h>",
        "#include <cassert>",
        "int main() {",
        "  auto run = [](int i, auto&& fn) {",
        "    std::ostringstream oss;",
        "    auto* old = std::cout.rdbuf(oss.rdbuf());",
        "    auto flags = std::cout.flags();",
        "    auto prec = std::cout.precision();",
        "    auto fill = std::cout.fill();",
        "    try { fn(); } catch (...) { oss << \"<uncaught>\"; }",
        "    std::cout.rdbuf(old);",
        "    std::cout.flags(flags);",
        "    std::cout.precision(prec);",
        "    std::cout.fill(fill);",
        "    std::cout << \"@@@\" << i << \"@@@\" << oss.str() << \"@@@END@@@\\n\";",
        "  };",
    ]
    for i, q in enumerate(questions):
        parts.append(f"  run({i}, []() {{")
        parts.append(q["code"])
        parts.append("  });")
    parts.append("  return 0;\n}")
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "harness.cpp"
        exe = Path(tmp) / "harness"
        src.write_text("\n".join(parts))
        comp = subprocess.run(
            ["g++", "-std=c++17", "-O0", "-pthread", "-o", str(exe), str(src)],
            capture_output=True, text=True, timeout=600)
        if comp.returncode != 0:
            return [f"cpp verify: harness failed to compile:\n{comp.stderr[:4000]}"]
        run = subprocess.run([str(exe)], capture_output=True, text=True,
                             timeout=120)
        if run.returncode != 0:
            return [f"cpp verify: harness exited {run.returncode}: {run.stderr[:2000]}"]
    found = {}
    import re
    for m in re.finditer(r"@@@(\d+)@@@(.*?)@@@END@@@", run.stdout, re.S):
        found[int(m.group(1))] = m.group(2)
    for i, q in enumerate(questions):
        if i not in found:
            errors.append(f"cpp verify: no output captured for {q['lessonId']} snippet {i}: {q['code'][:80]!r}")
            continue
        got = found[i].rstrip("\n")
        if got != q["correctAnswer"]:
            errors.append(
                f"cpp verify: {q['lessonId']} snippet {q['code'][:100]!r} "
                f"printed {got!r}, answer says {q['correctAnswer']!r}")
    return errors
