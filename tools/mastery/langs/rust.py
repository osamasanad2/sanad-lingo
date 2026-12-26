"""Rust mastery bank. Output snippets are complete, valid Rust programs
(fn main wrapper; helper items defined outside main). Answers computed
in Python from well-established Rust semantics; no rustc is used.
HashMap iteration order and Vec growth capacity are never asserted."""

COURSE_ID = "rust"
PREFIX = "rust"

NAMES = ["Mina", "Sara", "Ali", "Lina", "Omar", "Nora", "Karim", "Hana",
         "Yusuf", "Dana", "Rami", "Tara"]
WORDS = ["borrow", "lifetime", "trait", "crate", "module", "vector",
         "option", "result", "closure", "thread", "struct", "enum"]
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

    # ---------------- L1 Printing with a macro ----------------
    li, l = 0, L[0]
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "println-basic",
          'fn main() {\n    println!("Hello, %s!");\n}' % n,
          "Hello, %s!" % n,
          ['"Hello, %s!"' % n, "Hello,%s!" % n, "Hello, %s" % n],
          "println! writes the text plus a newline; quotes are not printed.",
          "The ! marks a macro.", diff(li, i))
        O(l, "println-placeholder",
          'fn main() {\n    let score = %d;\n    println!("Score: {}", score);\n}' % a,
          "Score: %d" % a,
          ["Score: {}", "Score:%d" % a, "Score: score"],
          "{} is replaced by the argument's Display format.",
          "Braces are the placeholder.", diff(li, i))
        O(l, "println-captured",
          'fn main() {\n    let name = "%s";\n    println!("Hi, {name}!");\n}' % n,
          "Hi, %s!" % n,
          ["Hi, {name}!", "Hi, name!", "Hi %s!" % n],
          "Captured identifiers in format strings insert the variable.",
          "{name} reads the variable.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "println-expr",
          "fn main() {\n    println!(\"{}\", %d + %d * %d);\n}" % (a, b, b),
          str(a + b * b), nd(a + b * b),
          "The expression evaluates first: %d + %d = %d." % (a, b * b, a + b * b),
          "* before +.", diff(li, i))
        O(l, "println-positional",
          'fn main() {\n    println!("{1} then {0}", %d, %d);\n}' % (a, b),
          "%d then %d" % (b, a),
          ["%d then %d" % (a, b), "{1} then {0}", "%d then %d" % (a, a)],
          "Positional placeholders {0} and {1} pick arguments by index.",
          "{1} is the second argument.", diff(li, i))
        O(l, "print-vs-println",
          'fn main() {\n    print!("%s");\n    println!("%d");\n}'
          % (NAMES[i], a),
          "%s%d" % (NAMES[i], a),
          ["%s %d" % (NAMES[i], a), "%s\n%d" % (NAMES[i], a),
           "%d%s" % (a, NAMES[i])],
          "print! adds no newline, so the next output continues the line.",
          "Only println! ends the line.", diff(li, i))
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "println-debug-vec",
          "fn main() {\n    println!(\"{:?}\", vec![%d, %d, %d]);\n}"
          % (a, b, c),
          "[%d, %d, %d]" % (a, b, c),
          ["[%d %d %d]" % (a, b, c), "(%d, %d, %d)" % (a, b, c),
           "%d, %d, %d" % (a, b, c)],
          "Vec has no Display; {:?} uses Debug, printing [a, b, c].",
          "Debug format for collections.", diff(li, i))
        O(l, "println-float-fmt",
          "fn main() {\n    println!(\"{:.2}\", %d.%d);\n}" % (a, b),
          "%.2f" % (a + b / 10.0),
          ["%d.%d" % (a, b), "%.1f" % (a + b / 10.0), str(a)],
          "{:.2} prints exactly two decimal places.",
          ".2 sets precision.", diff(li, i))
    bank.facts(l, "macro-facts", [
        ("Why does println! end with an exclamation mark?",
         "It is a macro, not a function",
         ["It is urgent output", "It panics on error",
          "All Rust functions end with !"],
         "Macros are invoked with ! and expand at compile time.",
         "! means macro invocation.", 1),
        ("Which placeholder prints a value with Debug formatting?",
         "{:?}", ["{}", "{#}", "{!r}"],
         "{:?} uses the Debug trait; {} uses Display.",
         "Question mark for Debug.", 1),
        ("What does print! do differently from println!?",
         "It omits the trailing newline",
         ["It prints to stderr", "It buffers forever",
          "It takes no arguments"],
         "print! is println! without the newline.",
         "ln = line.", 1),
        ("Which macro builds a String without printing?",
         "format!", ["println!", "print!", "write_str!"],
         "format! returns a formatted String.",
         "format! returns, println! prints.", 1),
        ("How do you print literal braces in a format string?",
         "Double them: {{ and }}",
         ["Escape with backslash", "Use single quotes",
          "It is impossible"],
         "{{ prints one { and }} prints one }.",
         "Double to escape.", 2),
        ("What happens if println! gets fewer arguments than placeholders?",
         "Compile error",
         ["Prints empty strings", "Panics at runtime",
          "Prints the placeholder"],
         "Format strings are checked at compile time.",
         "Checked before running.", 2),
        ("Which prints to standard error?",
         "eprintln!", ["println!", "print!", "dbg! only"],
         "eprintln! writes to stderr with a newline.",
         "e for error stream.", 2),
        ("What does println!(\"{}\", true) print?",
         "true", ["True", "1", "TRUE"],
         "Booleans print lowercase true/false.",
         "Lowercase bools.", 1),
        ("Display {} works for which of these?",
         "Numbers and strings (types implementing Display)",
         ["Any Vec", "Any struct automatically", "Only &str"],
         "Vec and most structs lack Display; use {:?} for Debug.",
         "Display is opt-in.", 2),
        ("println!(\"hi\") as the last line of main, with no semicolon…",
         "Compiles: it is a tail expression of type ()",
         ["Fails: semicolon is always required",
          "Prints twice", "Returns the string"],
         "A trailing macro call is an expression statement position; "
         "the semicolon is optional at the end of a block (required "
         "between statements).",
         "Tail expression needs no semicolon.", 2),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-println", "This code fails to compile. Which change fixes it?",
          'fn main() {\n    let name = "%s"\n'
          '    println!("Hello, {name}!");\n}' % n,
          "Add a semicolon after the let binding",
          ["Remove the ! from println!", "Add a comma inside the string",
           "Rename main to Main"],
          "A let statement must end with a semicolon before the next "
          "statement. (A trailing println! without ; would be fine as "
          "a tail expression.)",
          "Missing terminator after let.", diff(li, i))
    bank.truths(l, "print-truths", [
        ("println! is a macro, not a function.", True,
         "The ! indicates macro invocation.", "! means macro.", 1),
        ("println! adds a newline at the end.", True,
         "That is the ln part.", "ln = line.", 1),
        ("{} and {:?} always print the same thing.", False,
         "Display vs Debug differ, e.g. strings get quotes in Debug.",
         "Display vs Debug.", 2),
        ("Format placeholders are checked at compile time.", True,
         "Mismatched arguments fail compilation.", "Compile-time checking.", 2),
        ("print! flushes a newline automatically.", False,
         "print! adds no newline; output may stay buffered.",
         "No newline from print!.", 2),
        ("Captured variables like {name} work in format strings.", True,
         "Since Rust 2021, identifiers can be captured directly.",
         "{name} captures.", 1),
        ("Vec implements Display so {} prints it.", False,
         "Use {:?} for vectors.", "Debug for Vec.", 2),
        ("eprintln! writes to standard output.", False,
         "It writes to standard error.", "e = error stream.", 2),
        ("{{ in a format string prints a single {.", True,
         "Doubling escapes braces.", "Double to print one.", 2),
        ("println!() with no arguments prints an empty line.", True,
         "Just the newline is printed.", "Empty line.", 1),
    ])

    # ---------------- L2 Immutable bindings ----------------
    li, l = 1, L[1]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "let-arith",
          "fn main() {\n    let x = %d;\n    let y = %d;\n"
          "    println!(\"{}\", x + y);\n}" % (a, b),
          str(a + b), nd(a + b),
          "x + y = %d + %d = %d." % (a, b, a + b),
          "Substitute both bindings.", diff(li, i))
        O(l, "let-mut",
          "fn main() {\n    let mut x = %d;\n    x += %d;\n"
          "    println!(\"{x}\");\n}" % (a, b),
          str(a + b), nd(a + b),
          "mut allows reassignment: x becomes %d." % (a + b),
          "mut means mutable.", diff(li, i))
        O(l, "shadowing",
          "fn main() {\n    let x = %d;\n    let x = x + %d;\n"
          "    println!(\"{x}\");\n}" % (a, b),
          str(a + b), [str(a), str(b), str(a + b + 1)],
          "Shadowing creates a new binding x based on the old one.",
          "New let, new x.", diff(li, i))
        O(l, "int-div-mod",
          "fn main() {\n    println!(\"{} {}\", %d / %d, %d %% %d);\n}"
          % (a + b, b, a + b, b),
          "%d %d" % ((a + b) // b, (a + b) % b),
          ["%s %d" % (round((a + b) / b, 2), (a + b) % b),
           "%d %d" % ((a + b) % b, (a + b) // b),
           "%d %d" % ((a + b) // b + 1, (a + b) % b)],
          "Integer / truncates; % is the remainder.",
          "Both ints, int result.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [4, 9, 15, 3, 8, 20, 6, 11, 2, 13, 7, 5])):
        O(l, "let-type-annotation",
          "fn main() {\n    let score: i32 = %d;\n"
          "    println!(\"{score}\");\n}" % a,
          str(a), nd(a),
          "The annotation fixes the type; the value prints as %d." % a,
          "Annotation after the name.", diff(li, i))
        O(l, "shadow-type-change",
          "fn main() {\n    let s = \"%s\";\n    let s = s.len();\n"
          "    println!(\"{s}\");\n}" % n,
          str(len(n)), [n, str(len(n) + 1), "0"],
          "Shadowing can change the type: &str becomes usize length %d."
          % len(n), "New binding, new type.", diff(li, i))
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        O(l, "const-use",
          "const MAX: u32 = %d;\nfn main() {\n    println!(\"{}\", MAX + 1);\n}"
          % (a * 10),
          str(a * 10 + 1), nd(a * 10 + 1),
          "const values are compile-time constants usable anywhere.",
          "MAX + 1.", diff(li, i))
        O(l, "tuple-destructure",
          "fn main() {\n    let (x, y) = (%d, %d);\n"
          "    println!(\"{} {}\", y, x);\n}" % (a, a + 5),
          "%d %d" % (a + 5, a),
          ["%d %d" % (a, a + 5), str(a), str(a + 5)],
          "Tuple destructuring binds x and y in order; printed y then x.",
          "Pattern matches position.", diff(li, i))
    bank.facts(l, "binding-facts", [
        ("By default, let bindings are…",
         "Immutable", ["Mutable", "Constant-folded always",
          "Global"],
         "let is immutable unless you write let mut.",
         "Immutable by default.", 1),
        ("What does let mut x = 5 allow that let x = 5 does not?",
         "Reassigning x later",
         ["Changing x's type", "Using x in other functions",
          "Printing x"],
         "mut permits assignment; the type stays fixed.",
         "Mutate value, not type.", 1),
        ("Shadowing with a second let x…",
         "Creates a new binding, possibly of a different type",
         ["Mutates the old x", "Is a compile error",
          "Only works with mut"],
         "Shadowing rebinds the name to a fresh value.",
         "New binding, same name.", 2),
        ("const declarations require…",
         "A type annotation and a constant expression",
         ["mut", "A runtime value", "No type"],
         "const MAX: u32 = 100; type is mandatory.",
         "Type + const expr.", 2),
        ("What type does let x = 5; infer by default?",
         "i32", ["i64", "u32", "usize"],
         "Integer literals default to i32 when unconstrained.",
         "Default int is i32.", 2),
        ("What type does let x = 2.5; infer?",
         "f64", ["f32", "i32", "decimal"],
         "Float literals default to f64.",
         "Default float is f64.", 2),
        ("Naming convention for variables in Rust?",
         "snake_case", ["camelCase", "PascalCase", "SCREAMING_SNAKE"],
         "Variables/functions use snake_case; constants SCREAMING_SNAKE.",
         "snake_case variables.", 1),
        ("What does let _x = 5; do about unused warnings?",
         "The underscore prefix silences the unused warning",
         ["Makes x mutable", "Deletes x immediately",
          "Makes x a constant"],
         "Leading underscore marks intentional non-use.",
         "Underscore = intentionally unused.", 2),
        ("Can you reassign a mut variable to a different type?",
         "No; type is fixed at declaration",
         ["Yes with mut", "Yes if smaller", "Only to String"],
         "mut changes values, not types; shadow to change type.",
         "Type fixed, value flexible.", 2),
        ("What is a 'binding' in Rust terminology?",
         "A name associated with a value via let/patterns",
         ["A linker symbol", "A mutable reference only",
          "A trait bound"],
         "let binds names to values; they are not 'variables' by default.",
         "Names bound to values.", 2),
    ])
    for i, a in enumerate([2, 5, 9, 14, 7, 11, 3, 18, 6, 10, 4, 8]):
        B(l, "fix-immutable", "This code fails to compile. Which change fixes it?",
          "fn main() {\n    let score = %d;\n    score = %d;\n"
          "    println!(\"{score}\");\n}" % (a, a + 1),
          "Declare it mutable: let mut score",
          ["Remove println!", "Make score a const",
           "Add a semicolon after score"],
          "Immutable bindings cannot be reassigned; mut opts in.",
          "Add mut to reassign.", diff(li, i))
    bank.truths(l, "binding-truths", [
        ("let bindings are immutable by default.", True,
         "mut is opt-in.", "Immutable first.", 1),
        ("Shadowing can change a variable's type.", True,
         "A new binding may have any type.", "New let, new type.", 2),
        ("let mut lets you change the variable's type.", False,
         "Type stays fixed; only the value changes.", "Value yes, type no.", 2),
        ("const values must have explicit types.", True,
         "const requires annotation.", "Type mandatory.", 2),
        ("Unused variables cause compile errors in Rust.", False,
         "They cause warnings, not errors.", "Warning, not error.", 2),
        ("Integer division 7 / 2 equals 3 in Rust.", True,
         "Truncation toward zero.", "Int division truncates.", 1),
        ("let x = 5; let x = x + 1; is valid Rust.", True,
         "Shadowing rebinding is idiomatic.", "Shadow to transform.", 1),
        ("Variables must be initialized before use.", True,
         "Rust rejects use of possibly-uninitialized bindings.",
         "No uninitialized reads.", 2),
        ("static and const are identical in Rust.", False,
         "static has a fixed memory address; const is inlined.",
         "static has an address.", 3),
        ("let (a, b) = (1, 2); binds both names.", True,
         "Tuple patterns destructure.", "Pattern binding.", 2),
    ])

    # ---------------- L3 Owned strings ----------------
    li, l = 2, L[2]
    for i, (n, w) in enumerate(zip(NAMES, WORDS)):
        O(l, "string-from",
          'fn main() {\n    let name = String::from("%s");\n'
          '    println!("Hi, {name}");\n}' % n,
          "Hi, %s" % n, ["Hi, {name}", "Hi %s" % n, n],
          "String::from creates an owned String from a literal.",
          "Owned, heap-allocated string.", diff(li, i))
        O(l, "string-push-str",
          'fn main() {\n    let mut s = String::from("%s");\n'
          '    s.push_str("-%s");\n    println!("{s}");\n}' % (n, w),
          "%s-%s" % (n, w),
          ["%s%s" % (n, w), "%s-%s" % (w, n), n],
          "push_str appends a string slice to the owned String.",
          "Append in place.", diff(li, i))
        O(l, "string-len",
          'fn main() {\n    let s = String::from("%s");\n'
          '    println!("{}", s.len());\n}' % w,
          str(len(w)), [str(len(w) + 1), str(len(w) - 1), w],
          "len() is the byte length; \"%s\" is %d ASCII bytes." % (w, len(w)),
          "Bytes, not characters.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [2, 5, 8, 3, 11, 6, 9, 4, 13, 7, 10, 12])):
        O(l, "format-macro",
          'fn main() {\n    let msg = format!("%s:%d", "%s", %d);\n'
          '    println!("{msg}");\n}' % ("%s", a, n, a) if False else
          'fn main() {\n    let msg = format!("{}:{}", "%s", %d);\n'
          '    println!("{msg}");\n}' % (n, a),
          "%s:%d" % (n, a),
          ["%s: %d" % (n, a), "msg", "%d:%s" % (a, n)],
          "format! builds a String like println! but returns it.",
          "format! returns a String.", diff(li, i))
        O(l, "string-concat-plus",
          'fn main() {\n    let s = String::from("%s") + "-%d";\n'
          '    println!("{s}");\n}' % (n, a),
          "%s-%d" % (n, a),
          ["%s%d" % (n, a), "compile error", n],
          "String + &str concatenates, consuming the left String.",
          "Owned + borrowed.", diff(li, i))
        O(l, "str-slice",
          'fn main() {\n    let s = String::from("%s");\n'
          '    let part = &s[0..2];\n    println!("{part}");\n}' % n,
          n[:2], [n, n[1:3], n[:3]],
          "&s[0..2] borrows the first two bytes as &str.",
          "Half-open byte range.", diff(li, i))
    for i, w in enumerate(WORDS):
        O(l, "string-methods",
          'fn main() {\n    let s = "%s";\n'
          '    println!("{} {}", s.to_uppercase(), s.contains("r"));\n}' % w,
          "%s %s" % (w.upper(), str("r" in w).lower()),
          ["%s %s" % (w, str("r" in w).lower()),
           "%s %s" % (w.upper(), str("r" not in w).lower()),
           w.upper()],
          "to_uppercase returns a new String; contains checks a substring.",
          "Methods return new values.", diff(li, i))
        O(l, "string-trim-replace",
          'fn main() {\n    let s = "  %s  ";\n'
          '    println!("[{}]", s.trim());\n}' % w,
          "[%s]" % w, ["[  %s  ]" % w, w, "[%s ]" % w],
          "trim() returns a slice without surrounding whitespace.",
          "Trim both ends.", diff(li, i))
    bank.facts(l, "string-facts", [
        ("String vs &str: the key difference?",
         "String owns heap data and can grow; &str is a borrowed view",
         ["&str is mutable, String is not", "String is a literal type",
          "They are identical"],
         "Ownership and growability distinguish them.",
         "Owned vs borrowed.", 2),
        ("What does String::from(\"hi\") do?",
         "Allocates an owned String copying the literal",
         ["Borrows the literal", "Creates a &'static str",
          "Parses the string"],
         "It copies the bytes into a heap buffer.",
         "Copy into owned buffer.", 1),
        ("s.len() for a String returns…",
         "The number of bytes, not characters",
         ["Character count", "Capacity", "Grapheme count"],
         "UTF-8 bytes; use .chars().count() for characters.",
         "Bytes, not chars.", 2),
        ("Which creates a String from a &str?",
         "s.to_string() (or String::from(s))",
         ["s.to_str()", "String(s)", "s.clone_str()"],
         "to_string allocates an owned copy.",
         "to_string owns.", 1),
        ("push vs push_str?",
         "push adds one char; push_str adds a &str",
         ["push adds a string; push_str a char", "Identical",
          "push_str replaces contents"],
         "Names hint: str suffix for string slices.",
         "char vs str.", 2),
        ("String literals like \"hi\" have type…",
         "&'static str", ["String", "str", "&String"],
         "Literals are borrowed slices living in the binary.",
         "Static borrowed slice.", 2),
        ("What does format! return?",
         "A new String", ["()", "A &str", "An io::Result"],
         "format! allocates and returns a String.",
         "Returns owned String.", 1),
        ("Indexing a String s[0] is…",
         "Not allowed; use bytes/chars/slices instead",
         ["Returns the first char", "Returns a byte",
          "Allowed for ASCII only"],
         "UTF-8 makes byte indexing unsafe for chars; Rust forbids it.",
         "No string indexing.", 2),
        ("What does s.capacity() tell you?",
         "Bytes allocated in the buffer before reallocation",
         ["Character capacity", "Length in chars",
          "Maximum length ever"],
         "Capacity >= len; growth reallocates.",
         "Buffer size.", 3),
        ("Which method splits a string into parts?",
         "s.split(',') returning an iterator",
         ["s.explode(',')", "s.parts(',')", "split(s, ',')"],
         "split yields substrings lazily.",
         "split iterator.", 2),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-string-mut", "This code fails to compile. Which change fixes it?",
          'fn main() {\n    let s = String::from("%s");\n'
          '    s.push_str("!");\n    println!("{s}");\n}' % n,
          "Declare it mutable: let mut s",
          ["Use println! twice", "Remove String::from",
           "Make s a const"],
          "push_str needs &mut self, so the binding must be mut.",
          "Mutation needs mut.", diff(li, i))
    bank.truths(l, "string-truths", [
        ("String is heap-allocated and growable.", True,
         "It owns a buffer that can reallocate.", "Owned buffer.", 1),
        ("&str can be pushed to with push_str.", False,
         "Borrowed slices cannot grow; String can.", "Only owned grows.", 2),
        ("s.len() counts Unicode characters.", False,
         "It counts bytes; chars().count() counts characters.",
         "Bytes, not chars.", 2),
        ("String::from and to_string both allocate.", True,
         "Both copy into a new owned String.", "Both allocate.", 2),
        ("String literals are &'static str.", True,
         "They live for the whole program.", "Static lifetime.", 2),
        ("format! prints to stdout.", False,
         "It returns a String and prints nothing.", "Returns, not prints.", 1),
        ("Slicing a String at a non-char-boundary panics.", True,
         "Byte indexes must fall on UTF-8 boundaries.", "Boundary or panic.", 3),
        ("String + String works with +.", False,
         "The right operand must be &str (or &String derefs to it).",
         "Owned + borrowed.", 3),
        ("trim() modifies the string in place.", False,
         "It returns a borrowed slice; the original is unchanged.",
         "Returns a view.", 2),
        ("to_uppercase returns a new String.", True,
         "The original is untouched.", "New allocation.", 2),
    ])

    # ---------------- L4 If and else ----------------
    li, l = 3, L[3]
    for i, a in enumerate([3, 10, 7, 15, 9, 20, 4, 12, 8, 25, 6, 11]):
        grade = "A" if a >= 15 else ("B" if a >= 10 else "C")
        O(l, "if-elseif",
          "fn main() {\n    let score = %d;\n"
          "    if score >= 15 {\n        println!(\"A\");\n"
          "    } else if score >= 10 {\n        println!(\"B\");\n"
          "    } else {\n        println!(\"C\");\n    }\n}" % a,
          grade, [g for g in "ABC" if g != grade] + ["AB"],
          "Branches test top to bottom; score=%d gives %s." % (a, grade),
          "First true branch wins.", diff(li, i))
        O(l, "if-expression",
          "fn main() {\n    let n = %d;\n"
          "    let label = if n %% 2 == 0 { \"even\" } else { \"odd\" };\n"
          "    println!(\"{label}\");\n}" % a,
          "even" if a % 2 == 0 else "odd",
          ["odd" if a % 2 == 0 else "even", "even odd", "compile error"],
          "if is an expression; both arms must have the same type.",
          "if returns a value.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        res = "both" if (a > 5 and b > 3) else "no"
        O(l, "if-and",
          "fn main() {\n    let (a, b) = (%d, %d);\n"
          "    if a > 5 && b > 3 {\n        println!(\"both\");\n"
          "    } else {\n        println!(\"no\");\n    }\n}" % (a, b),
          res, ["no" if res == "both" else "both", "both no", "error"],
          "&& needs both comparisons true.", "Evaluate both sides.",
          diff(li, i))
        res2 = "yes" if (a < 5 or b > 8) else "no"
        O(l, "if-or-not",
          "fn main() {\n    let (a, b) = (%d, %d);\n"
          "    if !(a >= 5) || b > 8 {\n        println!(\"yes\");\n"
          "    } else {\n        println!(\"no\");\n    }\n}" % (a, b),
          res2, ["no" if res2 == "yes" else "yes", "yes no", "error"],
          "!(a>=5) means a<5; || needs one true side.",
          "Negate, then OR.", diff(li, i))
        O(l, "if-let-option",
          "fn main() {\n    let v: Option<i32> = Some(%d);\n"
          "    if let Some(x) = v {\n        println!(\"{}\", x + %d);\n"
          "    } else {\n        println!(\"none\");\n    }\n}" % (a, b),
          str(a + b), ["none", str(a), str(b)],
          "if let matches Some and binds the inner value.",
          "Pattern match in if.", diff(li, i))
    for i, a in enumerate([0, 1, 5, 8, 13, 21, 3, 7, 10, 17, 4, 9]):
        O(l, "nested-if",
          "fn main() {\n    let n = %d;\n"
          "    if n > 0 {\n        if n > 10 {\n"
          "            println!(\"big\");\n        } else {\n"
          "            println!(\"small\");\n        }\n"
          "    } else {\n        println!(\"zero\");\n    }\n}" % a,
          "big" if a > 10 else ("small" if a > 0 else "zero"),
          [x for x in ["big", "small", "zero"]
           if x != ("big" if a > 10 else ("small" if a > 0 else "zero"))],
          "Outer test first, then inner for positive n.",
          "Trace outer, then inner.", diff(li, i))
        O(l, "match-basic",
          "fn main() {\n    let n = %d;\n    match n {\n"
          "        0 => println!(\"zero\"),\n"
          "        1..=9 => println!(\"single\"),\n"
          "        _ => println!(\"many\"),\n    }\n}" % a,
          "zero" if a == 0 else ("single" if a <= 9 else "many"),
          [x for x in ["zero", "single", "many"]
           if x != ("zero" if a == 0 else ("single" if a <= 9 else "many"))],
          "match arms test patterns top to bottom; _ catches the rest.",
          "First matching arm wins.", diff(li, i))
    bank.facts(l, "if-facts", [
        ("Rust if conditions must be…",
         "bool expressions (no truthiness)",
         ["Any integer", "Non-null pointers", "0 or 1"],
         "if 1 does not compile; conditions are bool.",
         "Bool only.", 1),
        ("Are parentheses needed around if conditions?",
         "No; they trigger an unused-parens warning",
         ["Yes, always", "Only with &&", "Only in else if"],
         "Rust conditions are bare expressions.",
         "No parens needed.", 1),
        ("if as an expression requires…",
         "Both arms present with the same type",
         ["A semicolon in each arm", "else is optional with a value",
          "Arms of any type"],
         "let x = if c { 1 } else { 2 }; types must match.",
         "Same type both arms.", 2),
        ("What does if let do?",
         "Runs the block when a pattern matches, binding its parts",
         ["Declares a variable always", "Loops while matching",
          "Catches errors"],
         "if let Some(x) = v is match with one interesting arm.",
         "Single-pattern match.", 2),
        ("match must be…",
         "Exhaustive: every possible value covered",
         ["At most 3 arms", "Only for enums", "Sorted by value"],
         "The compiler checks exhaustiveness; _ covers the rest.",
         "Cover every case.", 2),
        ("Which operator is logical AND?",
         "&&", ["&", "and", "||"],
         "&& short-circuits; & is bitwise.",
         "Double for logic.", 1),
        ("Does Rust have a ternary ?: operator?",
         "No; if expressions serve that role",
         ["Yes", "Only for bools", "Behind a feature flag"],
         "let x = if c { a } else { b }; replaces ?:.",
         "if is the ternary.", 1),
        ("In match, 1..=9 as a pattern means…",
         "Any value from 1 to 9 inclusive",
         ["A range value stored", "1 or 9 only", "A slice pattern"],
         "Range patterns match inclusively with ..=.",
         "Inclusive range pattern.", 2),
        ("What does the _ arm in match do?",
         "Matches anything not covered above",
         ["Matches only None", "Is a compile error",
          "Matches the default value"],
         "_ is the catch-all pattern.",
         "Catch-all arm.", 1),
        ("else if chains evaluate…",
         "Top to bottom, first true branch only",
         ["All branches", "Bottom to top", "In parallel"],
         "Exactly one branch runs.",
         "First true wins.", 1),
    ])
    for i, a in enumerate([1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34]):
        B(l, "fix-if-cond", "This code fails to compile. Which change fixes it?",
          "fn main() {\n    let score = %d;\n"
          "    if score {\n        println!(\"yes\");\n    }\n}" % a,
          "Compare explicitly: if score > 0",
          ["Add parentheses: if (score)", "Make score a String",
           "Remove the braces"],
          "Rust has no truthiness; the condition must be bool.",
          "Condition must be bool.", diff(li, i))
    bank.truths(l, "if-truths", [
        ("if is an expression that can return a value.", True,
         "let x = if c { 1 } else { 2 };", "if returns values.", 2),
        ("Rust conditions accept integers as truthy/falsy.", False,
         "Conditions must be bool.", "Bool only.", 1),
        ("match arms need break statements.", False,
         "Arms do not fall through.", "No fallthrough.", 2),
        ("match must cover all possibilities.", True,
         "Exhaustiveness is compiler-checked.", "Cover everything.", 2),
        ("&& and || short-circuit.", True,
         "The right side may not evaluate.", "Short-circuit logic.", 2),
        ("if let can bind values from patterns.", True,
         "if let Some(x) = v binds x.", "Pattern binding.", 2),
        ("else is required for if used as a statement.", False,
         "Statement if may omit else.", "Else optional as statement.", 1),
        ("Braces are required around if bodies.", True,
         "No brace-less bodies in Rust.", "Braces always.", 1),
        ("A match guard adds a condition: Some(x) if x > 0.", True,
         "Guards refine patterns with bool expressions.", "Guard refines.", 3),
        ("Comparing strings with == compares contents.", True,
         "PartialEq for str/String is by content.", "Content equality.", 2),
    ])

    # ---------------- L5 For loops and ranges ----------------
    li, l = 4, L[4]
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        O(l, "range-inclusive",
          "fn main() {\n    for i in 1..=%d {\n        print!(\"{i}\");\n"
          "    }\n}" % a,
          "".join(str(x) for x in range(1, a + 1)),
          ["".join(str(x) for x in range(1, a)),
           "".join(str(x) for x in range(0, a + 1)),
           " ".join(str(x) for x in range(1, a + 1))],
          "1..=%d includes both ends." % a,
          "..= includes the end.", diff(li, i))
        O(l, "range-exclusive",
          "fn main() {\n    for i in 0..%d {\n        print!(\"{i}\");\n"
          "    }\n}" % a,
          "".join(str(x) for x in range(0, a)),
          ["".join(str(x) for x in range(0, a + 1)),
           "".join(str(x) for x in range(1, a)),
           "".join(str(x) for x in range(1, a + 1))],
          "0..%d excludes the end value." % a,
          ".. excludes the end.", diff(li, i))
        O(l, "range-sum",
          "fn main() {\n    let mut sum = 0;\n"
          "    for i in 1..=%d {\n        sum += i;\n    }\n"
          "    println!(\"{sum}\");\n}" % a,
          str(a * (a + 1) // 2), nd(a * (a + 1) // 2),
          "Sum 1..=%d = %d." % (a, a * (a + 1) // 2),
          "Add every value in range.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        vals = [a, b, a + b]
        O(l, "for-array",
          "fn main() {\n    for n in [%d, %d, %d] {\n"
          "        print!(\"{n} \");\n    }\n}" % tuple(vals),
          "".join("%d " % v for v in vals),
          [" ".join(str(v) for v in vals),
           "".join("%d " % v for v in reversed(vals)),
           "".join(str(v) for v in vals)],
          "Iterating an array yields values in order.",
          "Order preserved.", diff(li, i))
        O(l, "enumerate-loop",
          "fn main() {\n    for (i, n) in [%d, %d].iter().enumerate() {\n"
          "        print!(\"{i}:{n};\");\n    }\n}" % (a, b),
          "0:%d;1:%d;" % (a, b),
          ["1:%d;2:%d;" % (a, b), "%d:0;%d:1;" % (a, b),
           "0:%d;1:%d" % (a, b)],
          "enumerate pairs a 0-based index with each element reference.",
          "Index starts at 0.", diff(li, i))
    for i, a in enumerate([10, 7, 12, 5, 9, 15, 6, 11, 8, 14, 4, 13]):
        O(l, "while-loop",
          "fn main() {\n    let mut n = %d;\n    let mut steps = 0;\n"
          "    while n > 1 {\n        n /= 2;\n        steps += 1;\n"
          "    }\n    println!(\"{steps}\");\n}" % a,
          str(a.bit_length() - 1), nd(a.bit_length() - 1),
          "Halving %d (integer division) reaches 1 in %d steps."
          % (a, a.bit_length() - 1), "Count the halvings.", diff(li, i))
        O(l, "loop-break-value",
          "fn main() {\n    let mut n = 1;\n"
          "    let result = loop {\n        n += 1;\n"
          "        if n >= %d {\n            break n * 10;\n"
          "        }\n    };\n    println!(\"{result}\");\n}" % a,
          str(a * 10), nd(a * 10),
          "loop can return a value via break expr; n stops at %d." % a,
          "break carries a value.", diff(li, i))
    for i, (a, b) in enumerate([(2, 3), (3, 3), (2, 4), (4, 2), (3, 2),
                                (5, 2), (2, 5), (4, 3), (3, 4), (6, 2),
                                (2, 6), (5, 3)]):
        O(l, "rev-step",
          "fn main() {\n    for i in (0..%d).rev() {\n"
          "        print!(\"{i}\");\n    }\n}" % (a + b),
          "".join(str(x) for x in range(a + b - 1, -1, -1)),
          ["".join(str(x) for x in range(0, a + b)),
           "".join(str(x) for x in range(a + b, 0, -1)),
           "".join(str(x) for x in range(a + b - 1, 0, -1))],
          ".rev() reverses the range iterator.",
          "Down from the top.", diff(li, i))
        O(l, "continue-loop",
          "fn main() {\n    for i in 1..=%d {\n"
          "        if i %% 2 == 1 {\n            continue;\n        }\n"
          "        print!(\"{i}\");\n    }\n}" % (a * 3),
          "".join(str(x) for x in range(1, a * 3 + 1) if x % 2 == 0),
          ["".join(str(x) for x in range(1, a * 3 + 1) if x % 2 == 1),
           "".join(str(x) for x in range(1, a * 3 + 1)),
           ""],
          "continue skips odd values; evens print.",
          "Skip odds.", diff(li, i))
    bank.facts(l, "loop-facts", [
        ("1..5 includes which values?", "1, 2, 3, 4",
         ["1, 2, 3, 4, 5", "0, 1, 2, 3, 4", "2, 3, 4, 5"],
         "Ranges with .. exclude the end.", "End excluded.", 1),
        ("1..=5 includes which values?", "1, 2, 3, 4, 5",
         ["1, 2, 3, 4", "0 to 5", "5 only"],
         "..= includes both ends.", "End included.", 1),
        ("Which loop can return a value with break?",
         "loop", ["for", "while", "while let"],
         "Only loop is an expression yielding break's value.",
         "loop returns values.", 2),
        ("for x in vec.iter() gives…",
         "References &T to elements",
         ["Owned T values (moves)", "Indexes", "Copies always"],
         "iter() borrows; into_iter() consumes.",
         "iter borrows.", 2),
        ("for x in vec (by value) does what to vec?",
         "Consumes/moves it (into_iter)",
         ["Borrows it", "Copies it", "Clears it but keeps usable"],
         "Iterating by value moves the collection.",
         "By value = consumed.", 2),
        ("What does .step_by(2) do on a range?",
         "Yields every second value",
         ["Adds 2 to each", "Reverses by 2", "Skips first 2 only"],
         "step_by strides through the iterator.",
         "Stride of 2.", 2),
        ("while let Some(x) = iter.next() …",
         "Loops while the pattern matches",
         ["Loops once", "Is invalid syntax", "Catches panics"],
         "while let combines looping with pattern matching.",
         "Loop + pattern.", 3),
        ("Labels like 'outer: allow…",
         "break/continue targeting an outer loop",
         ["Goto anywhere", "Naming variables", "Faster loops"],
         "Labeled break exits nested loops.",
         "Label the outer loop.", 2),
        ("Iterating a &str's chars uses…",
         "s.chars()", ["s.iter()", "for c in s", "s.bytes() for chars"],
         "chars() yields Unicode scalar values.",
         "chars for characters.", 2),
        ("A for loop over 0..0 runs…",
         "Zero times", ["Once", "Forever", "It panics"],
         "Empty range, no iterations.",
         "Empty range, no runs.", 1),
    ])
    for i, a in enumerate([3, 5, 7, 9, 11, 4, 6, 8, 10, 12, 14, 16]):
        B(l, "fix-loop-range",
          "The loop should print 1 through %d inclusive but stops early. "
          "Fix it:" % a,
          "fn main() {\n    for i in 1..%d {\n        print!(\"{i}\");\n"
          "    }\n}" % a,
          "Use the inclusive range 1..=%d" % a,
          ["Use 0..%d" % a, "Add break at the end", "Use while true"],
          ".. excludes the end; ..= includes it.",
          "Inclusive needs ..=.", diff(li, i))
    bank.truths(l, "loop-truths", [
        ("0..5 and 0..=4 yield the same values.", True,
         "Both give 0 through 4.", "Same sequence.", 2),
        ("for loops require an index variable.", False,
         "They iterate values directly.", "Values, not indexes.", 1),
        ("loop { } without break runs forever.", True,
         "It is Rust's infinite loop.", "Break to exit.", 1),
        ("continue skips to the next iteration.", True,
         "The rest of the body is skipped.", "Skip ahead.", 1),
        ("Iterating a Vec by value leaves it usable afterwards.", False,
         "into_iter consumes it.", "Consumed by iteration.", 2),
        ("Ranges are iterators and can be collected.", True,
         "(0..3).collect::<Vec<_>>() works.", "Ranges iterate.", 2),
        ("while conditions must be bool.", True,
         "No truthiness in Rust.", "Bool only.", 1),
        ("break with a value works in for loops.", False,
         "Only loop returns break values.", "loop only.", 3),
        ("enumerate indexes start at 1.", False,
         "They start at 0.", "0-based index.", 2),
        ("rev() works on ranges like (0..5).rev().", True,
         "Ranges are double-ended iterators.", "Reversible ranges.", 2),
    ])

    # ---------------- L6 Functions ----------------
    li, l = 5, L[5]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "fn-basic",
          "fn add(a: i32, b: i32) -> i32 {\n    a + b\n}\n"
          "fn main() {\n    println!(\"{}\", add(%d, %d));\n}" % (a, b),
          str(a + b), nd(a + b),
          "The last expression without semicolon is the return value.",
          "No semicolon = return.", diff(li, i))
        O(l, "fn-early-return",
          "fn clamp(n: i32) -> i32 {\n    if n > %d {\n"
          "        return %d;\n    }\n    n\n}\n"
          "fn main() {\n    println!(\"{}\", clamp(%d));\n}"
          % (a, a, a + b),
          str(a), [str(a + b), str(b), "0"],
          "Early return caps the value at %d." % a,
          "Return exits immediately.", diff(li, i))
        O(l, "fn-tuple-return",
          "fn divmod(a: i32, b: i32) -> (i32, i32) {\n"
          "    (a / b, a %% b)\n}\nfn main() {\n"
          "    let (q, r) = divmod(%d, %d);\n"
          "    println!(\"{q} {r}\");\n}" % (a + b, b),
          "%d %d" % ((a + b) // b, (a + b) % b),
          ["%d %d" % ((a + b) % b, (a + b) // b),
           str((a + b) // b), "%d %d" % ((a + b) // b + 1, (a + b) % b)],
          "Tuples return multiple values; destructure to bind them.",
          "Quotient, remainder.", diff(li, i))
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        import math as _m
        O(l, "fn-recursion",
          "fn fact(n: u64) -> u64 {\n    if n <= 1 {\n        1\n"
          "    } else {\n        n * fact(n - 1)\n    }\n}\n"
          "fn main() {\n    println!(\"{}\", fact(%d));\n}" % a,
          str(_m.factorial(a)), nd(_m.factorial(a)),
          "fact(%d) = %d! = %d." % (a, a, _m.factorial(a)),
          "Unroll to the base case.", diff(li, i))
        O(l, "fn-closure",
          "fn main() {\n    let factor = %d;\n"
          "    let scale = |x| x * factor;\n"
          "    println!(\"{}\", scale(%d));\n}" % (a, a + 2),
          str(a * (a + 2)), nd(a * (a + 2)),
          "The closure captures factor from its environment.",
          "Captured variable multiplies.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [2, 5, 8, 3, 11, 6, 9, 4, 13, 7, 10, 12])):
        O(l, "fn-unit",
          "fn greet(name: &str) {\n    println!(\"Hi {name}\");\n}\n"
          "fn main() {\n    greet(\"%s\");\n}" % n,
          "Hi %s" % n, ["Hi, %s" % n, n, "()"],
          "A function with no return type returns unit ().",
          "No arrow, unit return.", diff(li, i))
        O(l, "fn-expression-block",
          "fn main() {\n    let y = {\n        let x = %d;\n"
          "        x * x + 1\n    };\n    println!(\"{y}\");\n}" % a,
          str(a * a + 1), nd(a * a + 1),
          "A block is an expression; its last value is assigned.",
          "Block value = last expression.", diff(li, i))
    bank.facts(l, "fn-facts", [
        ("Function parameter types in Rust are…",
         "Always explicitly annotated",
         ["Inferred like closures", "Optional", "Only for returns"],
         "fn f(x: i32) — annotations are mandatory in fn signatures.",
         "Annotate parameters.", 2),
        ("A trailing semicolon on the last expression…",
         "Turns it into a statement returning ()",
         ["Is required for returns", "Has no effect",
          "Makes it a macro"],
         "a + b; returns unit, causing a type mismatch if i32 expected.",
         "Semicolon kills the value.", 2),
        ("What does -> i32 in a signature mean?",
         "The function returns an i32",
         ["It takes an i32", "It borrows an i32",
          "It is generic over i32"],
         "The arrow introduces the return type.",
         "Arrow = returns.", 1),
        ("Closures differ from fn items because they…",
         "Can capture variables from their environment",
         ["Are always faster", "Cannot take parameters",
          "Must be annotated"],
         "Capture is the closure superpower.",
         "Closures capture.", 2),
        ("What is the unit type ()?",
         "The type of 'no meaningful value', like void",
         ["An empty tuple pattern only", "A null pointer",
          "An error type"],
         "Functions without returns yield ().",
         "Unit means nothing.", 2),
        ("Snake_case is the convention for…",
         "Function and variable names",
         ["Types", "Constants", "Traits"],
         "Types/traits use PascalCase; functions snake_case.",
         "snake_case functions.", 1),
        ("Can functions be defined inside other functions?",
         "Yes, nested fn items are allowed (but don't capture)",
         ["No", "Only closures", "Only in main"],
         "Inner fn items exist but cannot capture environment.",
         "Nested fn, no capture.", 3),
        ("What does the diverging type ! mean?",
         "The function never returns (panic!, loop, exit)",
         ["It returns bool", "It is unsafe", "It returns unit"],
         "fn f() -> ! never produces a value.",
         "Never returns.", 3),
        ("Passing a function as an argument uses type…",
         "fn(i32) -> i32 (function pointer) or a generic Fn trait",
         ["String name", "macro_rules", "Only closures work"],
         "fn pointers and Fn traits both accept callables.",
         "Callable types.", 3),
        ("Early return uses which keyword?",
         "return", ["break", "exit", "yield"],
         "return exits the function with a value.",
         "return exits early.", 1),
    ])
    for i, a in enumerate([2, 4, 6, 8, 10, 3, 5, 7, 9, 11, 12, 14]):
        B(l, "fix-fn-semicolon",
          "This fails: expected i32, found (). Which change fixes it?",
          "fn double(x: i32) -> i32 {\n    x * 2;\n}\n"
          "fn main() {\n    println!(\"{}\", double(%d));\n}" % a,
          "Remove the semicolon after x * 2",
          ["Add return type ()", "Rename double", "Add mut to x"],
          "The semicolon makes the body return unit; without it the "
          "expression is the return value.",
          "Drop the semicolon.", diff(li, i))
    bank.truths(l, "fn-truths", [
        ("The last expression without semicolon is returned.", True,
         "Expression-oriented bodies.", "No semicolon, value out.", 2),
        ("Function parameters need type annotations.", True,
         "fn signatures are fully typed.", "Annotate always.", 2),
        ("Closures can capture environment variables.", True,
         "That distinguishes them from fn items.", "Capture is key.", 2),
        ("Rust supports default parameter values.", False,
         "No defaults; use Option or builder patterns.", "No defaults.", 2),
        ("Rust supports function overloading.", False,
         "One name per scope; generics/traits instead.", "No overloading.", 2),
        ("Recursion needs a base case.", True,
         "Otherwise stack overflow.", "Base case stops it.", 1),
        ("A function with no -> returns ().", True,
         "Unit is the default return.", "Unit by default.", 2),
        ("Statements end with semicolons; expressions produce values.",
         True, "The statement/expression distinction is core Rust.",
         "Statements vs expressions.", 3),
        ("fn main() can return Result for error propagation.", True,
         "fn main() -> Result<(), E> is allowed.", "Main can return Result.", 3),
        ("Tail-call optimization is guaranteed in Rust.", False,
         "Not guaranteed; deep recursion can overflow.", "No TCO guarantee.", 3),
    ])

    # ---------------- L7 Vectors and indexes ----------------
    li, l = 6, L[6]
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "vec-index",
          "fn main() {\n    let scores = vec![%d, %d, %d];\n"
          "    println!(\"{}\", scores[1]);\n}" % (a, b, c),
          str(b), [str(a), str(c), str(a + b + c)],
          "Indexes are 0-based; scores[1] is %d." % b,
          "Second element.", diff(li, i))
        O(l, "vec-push-len",
          "fn main() {\n    let mut v = vec![%d, %d];\n"
          "    v.push(%d);\n    println!(\"{} {}\", v.len(), v[2]);\n}"
          % (a, b, c),
          "3 %d" % c, ["2 %d" % c, "3 %d" % b, "4 %d" % c],
          "push appends; length becomes 3.", "Push grows the Vec.",
          diff(li, i))
        O(l, "vec-pop",
          "fn main() {\n    let mut v = vec![%d, %d, %d];\n"
          "    let last = v.pop();\n"
          "    println!(\"{:?} {}\", last, v.len());\n}" % (a, b, c),
          "Some(%d) 2" % c,
          ["%d 2" % c, "Some(%d) 3" % c, "None 2"],
          "pop returns Option<T>: Some(last) or None when empty.",
          "pop gives Option.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "vec-get",
          "fn main() {\n    let v = vec![%d, %d];\n"
          "    println!(\"{:?} {:?}\", v.get(1), v.get(5));\n}" % (a, b),
          "Some(%d) None" % b,
          ["%d panic" % b, "Some(%d) Some(0)" % b, "None Some(%d)" % b],
          "get returns Option instead of panicking out of bounds.",
          "get is the safe index.", diff(li, i))
        O(l, "vec-sum-iter",
          "fn main() {\n    let v = vec![%d, %d, %d];\n"
          "    let sum: i32 = v.iter().sum();\n"
          "    println!(\"{sum}\");\n}" % (a, b, b),
          str(a + 2 * b), nd(a + 2 * b),
          "iter().sum() adds all elements.", "Sum the iterator.",
          diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "vec-strings",
          'fn main() {\n    let names = vec!["%s", "%s"];\n'
          '    println!("{:?}", names);\n}' % (n, NAMES[(i + 1) % 12]),
          '["%s", "%s"]' % (n, NAMES[(i + 1) % 12]),
          ["[%s, %s]" % (n, NAMES[(i + 1) % 12]),
           "%s %s" % (n, NAMES[(i + 1) % 12]),
           '("%s", "%s")' % (n, NAMES[(i + 1) % 12])],
          "Debug for Vec<&str> shows quoted strings in brackets.",
          "Debug quotes strings.", diff(li, i))
        O(l, "vec-contains-sort",
          "fn main() {\n    let mut v = vec![%d, %d, %d];\n"
          "    v.sort();\n    println!(\"{:?} {}\", v, v.contains(&%d));\n}"
          % (i + 9, i + 2, i + 5, i + 5),
          "[%d, %d, %d] true" % (i + 2, i + 5, i + 9),
          ["[%d, %d, %d] true" % (i + 9, i + 2, i + 5),
           "[%d, %d, %d] false" % (i + 2, i + 5, i + 9),
           "[%d, %d, %d] true" % (i + 9, i + 5, i + 2)],
          "sort orders ascending in place; contains checks membership.",
          "Sort, then check.", diff(li, i))
    for i, a in enumerate([5, 8, 3, 11, 6, 14, 2, 9, 7, 12, 4, 10]):
        O(l, "vec-slice",
          "fn main() {\n    let v = vec![%d, %d, %d, %d];\n"
          "    println!(\"{:?}\", &v[1..3]);\n}" % (a, a + 1, a + 2, a + 3),
          "[%d, %d]" % (a + 1, a + 2),
          ["[%d, %d, %d]" % (a, a + 1, a + 2),
           "[%d, %d]" % (a, a + 1),
           "[%d, %d, %d]" % (a + 1, a + 2, a + 3)],
          "&v[1..3] borrows elements at indexes 1 and 2.",
          "Half-open slice range.", diff(li, i))
        O(l, "vec-insert-remove",
          "fn main() {\n    let mut v = vec![%d, %d];\n"
          "    v.insert(1, %d);\n    println!(\"{:?}\", v);\n}"
          % (a, a + 2, a + 1),
          "[%d, %d, %d]" % (a, a + 1, a + 2),
          ["[%d, %d, %d]" % (a + 1, a, a + 2),
           "[%d, %d]" % (a, a + 2),
           "[%d, %d, %d]" % (a, a + 2, a + 1)],
          "insert shifts later elements right.", "Insert in the middle.",
          diff(li, i))
    bank.facts(l, "vec-facts", [
        ("Vec<T> vs array [T; N]: key difference?",
         "Vec is heap-allocated and growable; array size is fixed",
         ["Array is growable", "Vec size is compile-time",
          "Identical"],
         "Vec owns a dynamic buffer; arrays are fixed-size values.",
         "Growable vs fixed.", 2),
        ("vec![1, 2, 3] creates…",
         "A Vec<i32> with those elements",
         ["An array", "A slice", "A tuple"],
         "The vec! macro builds a Vec from elements.",
         "vec! builds Vec.", 1),
        ("Indexing v[10] out of bounds…",
         "Panics at runtime",
         ["Returns None", "Returns 0", "Compile error"],
         "Use get() for Option instead of panicking.",
         "Index panics, get returns Option.", 2),
        ("What does Vec::new() create?",
         "An empty Vec with no allocation",
         ["A Vec with capacity 10", "A null pointer",
          "A Vec of zeros"],
         "Empty Vecs don't allocate until pushed to.",
         "No allocation yet.", 2),
        ("Vec::with_capacity(n) helps by…",
         "Preallocating to avoid reallocations while pushing",
         ["Setting length to n", "Sorting elements",
          "Making pushes thread-safe"],
         "Capacity without length: reserve up front.",
         "Reserve capacity.", 3),
        ("All elements of a Vec must be…",
         "The same type",
         ["Numbers", "Copy types", "References"],
         "Vec<T> is homogeneous; use enums/trait objects for variety.",
         "One element type.", 2),
        ("v.first() and v.last() return…",
         "Option<&T>",
         ["&T always", "T copies", "Indexes"],
         "Empty Vec gives None.", "Option for safety.", 2),
        ("What does v.clear() do?",
         "Removes all elements, keeps capacity",
         ["Frees the buffer", "Sets length to capacity",
          "Panics if empty"],
         "Length becomes 0; allocation remains.",
         "Empty but allocated.", 3),
        ("How do you iterate mutably over elements?",
         "for x in v.iter_mut() { *x += 1; }",
         ["for x in v.iter() { *x += 1; }", "v.map_mut()",
          "for x in &v { x += 1 }"],
         "iter_mut yields &mut T.", "iter_mut for mutation.", 3),
        ("A slice &[T] is…",
         "A borrowed view into contiguous elements",
         ["An owned Vec", "A fixed array", "A linked list"],
         "Slices borrow from Vecs/arrays without owning.",
         "Borrowed view.", 3),
    ])
    for i, a in enumerate([4, 6, 8, 10, 12, 5, 7, 9, 11, 13, 15, 17]):
        B(l, "fix-vec-index", "This code panics. Which change fixes it?",
          "fn main() {\n    let v = vec![%d, %d, %d];\n"
          "    println!(\"{}\", v[3]);\n}" % (a, a + 1, a + 2),
          "Use v[2] for the last element, or v.get(3) for Option",
          ["Use v[4]", "Make v mut", "Use vec! with capacity"],
          "A 3-element Vec has indexes 0..2; v[3] panics.",
          "Last index is len-1.", diff(li, i))
    bank.truths(l, "vec-truths", [
        ("Vec elements must all share one type.", True,
         "Vec<T> is homogeneous.", "One type per Vec.", 2),
        ("push requires the Vec binding to be mut.", True,
         "push takes &mut self.", "Mut to push.", 2),
        ("v.get(i) returns Option<&T>.", True,
         "Safe indexing without panic.", "Option from get.", 2),
        ("pop on an empty Vec panics.", False,
         "It returns None.", "None when empty.", 2),
        ("Vec length and capacity are the same thing.", False,
         "Capacity is allocated space; length is element count.",
         "Len vs cap.", 3),
        ("Slicing a Vec borrows its elements.", True,
         "&v[..] is a view, not a copy.", "Views borrow.", 3),
        ("sort() sorts in place and needs mut.", True,
         "It rearranges elements ascending.", "In-place sort.", 2),
        ("vec![] with no elements needs a type annotation sometimes.",
         True, "The element type must be inferable from context.",
         "Type from context.", 3),
        ("Inserting at index 0 is O(1).", False,
         "It shifts all elements: O(n).", "Shifting costs.", 3),
        ("Vec<T> owns its elements and drops them with it.", True,
         "Ownership: dropping the Vec drops elements.", "Owned elements.", 3),
    ])

    # ---------------- L8 Ownership & borrowing ----------------
    li, l = 7, L[7]
    for i, n in enumerate(NAMES):
        O(l, "move-string",
          'fn main() {\n    let a = String::from("%s");\n'
          '    let b = a;\n    println!("{b}");\n}' % n,
          n, ["compile error", "", "moved"],
          "Assignment moves the String; b now owns it and prints fine.",
          "Move transfers ownership.", diff(li, i))
        O(l, "clone-string",
          'fn main() {\n    let a = String::from("%s");\n'
          '    let b = a.clone();\n    println!("{a} {b}");\n}' % n,
          "%s %s" % (n, n), [n, "compile error", "%s" % n],
          "clone() deep-copies, so both a and b remain usable.",
          "Clone for two owners.", diff(li, i))
        O(l, "borrow-read",
          'fn len_of(s: &String) -> usize {\n    s.len()\n}\n'
          'fn main() {\n    let text = String::from("%s");\n'
          '    println!("{} {}", len_of(&text), text);\n}' % n,
          "%d %s" % (len(n), n),
          ["%d" % len(n), "compile error", "%s %d" % (n, len(n))],
          "Borrowing &text lets len_of read without taking ownership.",
          "Borrow, don't move.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "copy-int",
          "fn main() {\n    let x = %d;\n    let y = x;\n"
          "    println!(\"{x} {y}\");\n}" % a,
          "%d %d" % (a, a), [str(a), "compile error", "%d %d" % (a, b)],
          "i32 implements Copy, so assignment copies instead of moving.",
          "Copy types duplicate.", diff(li, i))
        O(l, "mut-borrow",
          "fn add_one(n: &mut i32) {\n    *n += 1;\n}\n"
          "fn main() {\n    let mut x = %d;\n    add_one(&mut x);\n"
          "    println!(\"{x}\");\n}" % a,
          str(a + 1), nd(a + 1),
          "&mut x grants exclusive mutable access; *n writes through.",
          "Mutable borrow mutates.", diff(li, i))
        O(l, "scope-drop",
          "fn main() {\n    let mut total = %d;\n    {\n"
          "        let extra = %d;\n        total += extra;\n    }\n"
          "    println!(\"{total}\");\n}" % (a, b),
          str(a + b), nd(a + b),
          "extra lives in the inner scope; total keeps the sum after.",
          "Scope ends, value stays in total.", diff(li, i))
    for i, w in enumerate(WORDS):
        O(l, "slice-borrow",
          'fn first_word(s: &str) -> &str {\n'
          '    match s.find(\' \') {\n'
          '        Some(i) => &s[..i],\n'
          '        None => s,\n    }\n}\n'
          'fn main() {\n    println!("{}", first_word("%s rust"));\n}' % w,
          w, ["%s rust" % w, "rust", "compile error"],
          "The returned &str borrows from the input slice.",
          "Borrowed slice out.", diff(li, i))
        O(l, "ownership-fn-return",
          'fn shout(s: String) -> String {\n    s + "!"\n}\n'
          'fn main() {\n    let msg = shout(String::from("%s"));\n'
          '    println!("{msg}");\n}' % w,
          w + "!", [w, "compile error", "!" + w],
          "Ownership moves in and back out through the return value.",
          "Move in, move out.", diff(li, i))
    bank.facts(l, "ownership-facts", [
        ("The three ownership rules include…",
         "Each value has one owner; when the owner goes out of scope, "
         "the value is dropped",
         ["Values are garbage collected", "References own data",
          "Copying is always deep"],
         "Single owner + scope-based drop replaces GC.",
         "One owner, scope drop.", 3),
        ("Which types implement Copy?",
         "Simple stack types like i32, bool, char, f64",
         ["String and Vec", "Any struct", "References &mut T"],
         "Copy is for cheap bitwise-duplicable types.",
         "Copy = cheap duplicate.", 3),
        ("How many &mut references to a value can be active at once?",
         "Exactly one active (NLL ends a borrow after its last use)",
         ["Unlimited", "Two if both are read-only",
          "One per scope regardless of use"],
         "Exclusive mutable access prevents data races; non-lexical "
         "lifetimes end borrows at their last use, not scope end.",
         "One active writer XOR many readers.", 3),
        ("How many & (shared) references can be active at once?",
         "Any number, as long as no &mut is active at the same time",
         ["One", "Two", "Zero with Copy types"],
         "Shared reads are unrestricted while no mutable borrow is "
         "active (NLL: borrows end at last use).",
         "Many readers OK.", 3),
        ("What is a dangling reference in Rust?",
         "Impossible in safe code; the borrow checker prevents it",
         ["A null pointer", "A moved value", "A leaked Box"],
         "Lifetimes guarantee references never outlive data.",
         "Borrow checker prevents.", 3),
        ("Lifetimes describe…",
         "How long references are valid; mostly inferred",
         ["Runtime timers", "GC generations", "Thread durations"],
         "Lifetime annotations relate input/output reference validity.",
         "Validity spans.", 3),
        ("When is a lifetime annotation required?",
         "When the compiler cannot infer how output relates to inputs",
         ["On every reference", "Never", "Only in structs"],
         "Elision rules cover common cases; ambiguity needs annotation.",
         "Annotate ambiguity.", 3),
        ("What does 'static mean?",
         "The reference is valid for the entire program",
         ["It is a static variable", "It cannot be dropped",
          "It is thread-local"],
         "String literals are &'static str.", "Whole-program validity.", 3),
        ("Drop runs when…",
         "The owner goes out of scope (RAII cleanup)",
         ["GC collects", "Program exits only", "Manually called"],
         "Deterministic cleanup at scope end.", "Scope-end cleanup.", 3),
        ("Borrow checker errors are…",
         "Compile-time errors preventing memory bugs",
         ["Runtime panics", "Warnings only", "Linker errors"],
         "Safety is enforced before the program runs.",
         "Compile-time safety.", 2),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-use-after-move",
          "This fails: borrow of moved value. Which change fixes it?",
          'fn main() {\n    let a = String::from("%s");\n'
          '    let b = a;\n    println!("{a} {b}");\n}' % n,
          "Clone: let b = a.clone(); (or borrow b = &a)",
          ["Make a mut", "Print b only twice", "Add a semicolon"],
          "String moves on assignment; clone or borrow to keep both usable.",
          "Clone or borrow.", diff(li, i))
    bank.truths(l, "ownership-truths", [
        ("Assignment of a String moves ownership.", True,
         "String is not Copy.", "Move, not copy.", 3),
        ("i32 assignment copies the value.", True,
         "i32 is Copy.", "Copy types duplicate.", 2),
        ("Under NLL, a &mut borrow ends after its last use, so a "
         "later &mut to the same value can then be created.", True,
         "Non-lexical lifetimes end borrows at last use, not at the "
         "end of the enclosing scope.",
         "Borrow ends at last use.", 3),
        ("References must always be valid (non-dangling).", True,
         "The borrow checker guarantees it.", "Always valid.", 3),
        ("clone() is always cheap.", False,
         "Cloning heap data copies it; cost varies.", "Clone can cost.", 3),
        ("A function taking String owns it and drops it at return "
         "unless returned.", True,
         "Ownership moves into the callee.", "Callee owns.", 3),
        ("&String automatically coerces to &str in many positions.", True,
         "Deref coercion: &String -> &str.", "Deref coercion.", 3),
        ("Lifetimes change runtime behavior.", False,
         "They are compile-time checks only, erased at runtime.",
         "Compile-time only.", 3),
        ("You can have &T and &mut T at once if you only read.", False,
         "Any &mut excludes all other references while active.",
         "Exclusive means exclusive.", 3),
        ("Moving a value invalidates the old binding.", True,
         "Use-after-move is a compile error.", "Moved = gone.", 3),
    ])

    # ---------------- L9 Structs & enums ----------------
    li, l = 8, L[8]
    for i, (n, a) in enumerate(zip(NAMES, [28, 34, 22, 41, 30, 26, 38, 24, 33, 29, 45, 31])):
        O(l, "struct-fields",
          "struct User {\n    name: String,\n    age: u32,\n}\n"
          "fn main() {\n    let u = User {\n"
          "        name: String::from(\"%s\"),\n        age: %d,\n    };\n"
          "    println!(\"{} {}\", u.name, u.age);\n}" % (n, a),
          "%s %d" % (n, a),
          ["%d %s" % (a, n), "User { %s, %d }" % (n, a), n],
          "Struct literals name each field; dot access reads them.",
          "Field access with dots.", diff(li, i))
        O(l, "struct-method",
          "struct Rect {\n    w: u32,\n    h: u32,\n}\n"
          "impl Rect {\n    fn area(&self) -> u32 {\n"
          "        self.w * self.h\n    }\n}\n"
          "fn main() {\n    let r = Rect { w: %d, h: %d };\n"
          "    println!(\"{}\", r.area());\n}" % (a % 9 + 2, a % 7 + 2),
          str((a % 9 + 2) * (a % 7 + 2)), nd((a % 9 + 2) * (a % 7 + 2)),
          "Methods live in impl blocks; &self borrows the receiver.",
          "Width times height.", diff(li, i))
        O(l, "enum-match",
          "enum Role {\n    Admin,\n    Member,\n}\n"
          "fn main() {\n    let r = Role::%s;\n    match r {\n"
          "        Role::Admin => println!(\"Full\"),\n"
          "        Role::Member => println!(\"Basic\"),\n    }\n}"
          % ("Admin" if i % 2 == 0 else "Member"),
          "Full" if i % 2 == 0 else "Basic",
          ["Basic" if i % 2 == 0 else "Full", "Admin", "compile error"],
          "match on an enum must cover every variant.",
          "Variant decides arm.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "enum-with-data",
          "enum Shape {\n    Circle(f64),\n    Rect(f64, f64),\n}\n"
          "fn main() {\n    let s = Shape::Rect(%d.0, %d.0);\n"
          "    match s {\n"
          "        Shape::Circle(r) => println!(\"{}\", r),\n"
          "        Shape::Rect(w, h) => println!(\"{}\", w * h),\n"
          "    }\n}" % (a, b),
          "%d" % (a * b) if False else str(float(a * b)).replace(".0", ""),
          [str(a + b), str(a), "compile error"],
          "Enum variants can carry data; patterns bind it. "
          "println of f64 %d.0 shows as %d." % (a * b, a * b),
          "Variant data binds in match.", diff(li, i))
        O(l, "tuple-struct",
          "struct Point(i32, i32);\n"
          "fn main() {\n    let p = Point(%d, %d);\n"
          "    println!(\"{} {}\", p.0, p.1);\n}" % (a, b),
          "%d %d" % (a, b),
          ["%d %d" % (b, a), "Point(%d, %d)" % (a, b), str(a)],
          "Tuple structs access fields by index .0, .1.",
          "Positional fields.", diff(li, i))
        O(l, "struct-update",
          "struct Config {\n    width: u32,\n    height: u32,\n}\n"
          "fn main() {\n    let base = Config { width: %d, height: %d };\n"
          "    let wide = Config { width: %d, ..base };\n"
          "    println!(\"{} {}\", wide.width, wide.height);\n}"
          % (a, b, a + 10),
          "%d %d" % (a + 10, b),
          ["%d %d" % (a, b), "%d %d" % (a + 10, a), "compile error"],
          "Struct update syntax fills remaining fields from base.",
          "..base fills the rest.", diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "derive-debug",
          "#[derive(Debug)]\nstruct User {\n    name: String,\n}\n"
          "fn main() {\n    let u = User { name: String::from(\"%s\") };\n"
          "    println!(\"{:?}\", u);\n}" % n,
          'User { name: "%s" }' % n,
          ["User { name: %s }" % n, n, "compile error"],
          "derive(Debug) generates Debug formatting with field names.",
          "Derived Debug shows fields.", diff(li, i))
        O(l, "option-match",
          "fn main() {\n    let v: Option<i32> = %s;\n    match v {\n"
          "        Some(x) => println!(\"got {x}\"),\n"
          "        None => println!(\"empty\"),\n    }\n}"
          % ("Some(%d)" % (i + 3) if i % 3 else "None"),
          "got %d" % (i + 3) if i % 3 else "empty",
          ["empty" if i % 3 else "got 0", "Some", "compile error"],
          "Option is an enum: Some(T) or None, matched exhaustively.",
          "Some or None.", diff(li, i))
    bank.facts(l, "struct-enum-facts", [
        ("impl blocks contain…",
         "Methods and associated functions for a type",
         ["Fields", "Trait definitions only", "Tests only"],
         "Behavior lives in impl; data in the struct definition.",
         "impl = behavior.", 3),
        ("&self vs &mut self vs self in methods?",
         "Borrow, mutably borrow, or consume the receiver",
         ["All identical", "self is a copy always",
          "&mut self is for reading"],
         "Receiver type controls access and ownership.",
         "Receiver controls access.", 3),
        ("Associated functions like String::from are called…",
         "On the type, without an instance (no self)",
         ["On instances only", "Via traits only", "At compile time only"],
         "Type::function() — constructors are associated functions.",
         "Type::func() call.", 3),
        ("Enums in Rust are powerful because variants can…",
         "Carry different types/amounts of data",
         ["Only be integers", "Inherit from structs",
          "Be mutated freely"],
         "Algebraic data types: each variant has its own payload.",
         "Variants carry data.", 3),
        ("Option<T> replaces what concept?",
         "Null: absence is explicit as None",
         ["Exceptions", "Generics", "Pointers"],
         "No null in safe Rust; Option models absence.",
         "Option instead of null.", 3),
        ("derive(Clone) does what?",
         "Generates a clone() implementation copying fields",
         ["Makes the type Copy", "Derives Debug too",
          "Allows mutation"],
         "Derive macros generate trait impls automatically.",
         "Generated impl.", 3),
        ("Field init shorthand name, means…",
         "Use the variable name as the field value",
         ["Default value", "Skip the field", "Borrow the field"],
         "User { name } equals User { name: name }.",
         "Shorthand init.", 3),
        ("Unit structs like struct Marker; are used as…",
         "Zero-sized marker types",
         ["Empty enums", "Global variables", "Error types only"],
         "They carry no data but have a distinct type.",
         "Marker types.", 3),
        ("match on enum without covering a variant…",
         "Compile error (non-exhaustive)",
         ["Panics at runtime", "Defaults to first variant",
          "Warning only"],
         "Exhaustiveness is enforced; add _ to catch rest.",
         "Cover all variants.", 3),
        ("Struct fields are private by default to…",
         "The defining module (pub makes them public)",
         ["The struct itself only", "Everyone", "The crate"],
         "Visibility is module-based; pub exports fields.",
         "pub exports fields.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-match-exhaustive",
          "This fails: non-exhaustive patterns. Which change fixes it?",
          "enum Role { Admin, Member, Guest }\n"
          "fn main() {\n    let r = Role::Guest;\n    match r {\n"
          "        Role::Admin => println!(\"Full %s\"),\n"
          "        Role::Member => println!(\"Basic\"),\n    }\n}" % n,
          "Add a Guest arm (or a _ catch-all arm)",
          ["Remove the match", "Make r mut", "Add a semicolon"],
          "match must cover every variant, including Guest.",
          "Cover every variant.", diff(li, i))
    bank.truths(l, "struct-enum-truths", [
        ("Enum variants can hold data.", True,
         "Like Some(T) or Rect(f64, f64).", "Payload variants.", 3),
        ("Methods are defined inside the struct body.", False,
         "They go in impl blocks.", "impl holds methods.", 3),
        ("Option<T> is an enum in the standard library.", True,
         "Some/None are its variants.", "Option is an enum.", 3),
        ("Struct update syntax ..base moves/copies remaining fields.",
         True, "Non-Copy fields move out of base.", "Rest from base.", 3),
        ("derive(Debug) enables {:?} printing.", True,
         "Generated Debug impl.", "Debug derived.", 3),
        ("Tuple struct fields are accessed by name.", False,
         "By index: .0, .1.", "Index access.", 3),
        ("An enum value is exactly one variant at a time.", True,
         "That is the algebraic data type model.", "One variant.", 3),
        ("Associated functions take &self.", False,
         "They have no self parameter.", "No self, called on type.", 3),
        ("impl blocks can be split across multiple blocks.", True,
         "Multiple impls for one type are allowed.", "Many impl blocks.", 3),
        ("Enums need explicit integer discriminants.", False,
         "Discriminants are optional (C-like enums may set them).",
         "Optional discriminants.", 3),
    ])

    # ---------------- L10 HashMap & iterators ----------------
    li, l = 9, L[9]
    for i, (n, a) in enumerate(zip(NAMES, [90, 85, 78, 92, 88, 95, 70, 83, 91, 87, 76, 99])):
        O(l, "hashmap-get",
          "use std::collections::HashMap;\nfn main() {\n"
          "    let mut scores = HashMap::new();\n"
          "    scores.insert(\"%s\", %d);\n"
          "    println!(\"{:?}\", scores.get(\"%s\"));\n}" % (n, a, n),
          "Some(%d)" % a, [str(a), "None", "compile error"],
          "get returns Option<&V>: Some when present.",
          "get gives Option.", diff(li, i))
        O(l, "hashmap-entry",
          "use std::collections::HashMap;\nfn main() {\n"
          "    let mut counts: HashMap<&str, i32> = HashMap::new();\n"
          "    *counts.entry(\"%s\").or_insert(0) += %d;\n"
          "    *counts.entry(\"%s\").or_insert(0) += 1;\n"
          "    println!(\"{}\", counts[\"%s\"]);\n}" % (n, a % 10, n, n),
          str(a % 10 + 1), nd(a % 10 + 1),
          "entry/or_insert gets or creates the value to update.",
          "Entry API counting.", diff(li, i))
    for i, (a, b, c) in enumerate(TRIPLES):
        vals = [a, b, c]
        O(l, "iter-map-collect",
          "fn main() {\n    let doubled: Vec<i32> = vec![%d, %d, %d]"
          ".iter().map(|x| x * 2).collect();\n"
          "    println!(\"{:?}\", doubled);\n}" % tuple(vals),
          str([v * 2 for v in vals]).replace("'", ""),
          [str(vals), str([v + 2 for v in vals]),
           str([v * 2 for v in reversed(vals)])],
          "map transforms each element; collect builds the Vec.",
          "Map then collect.", diff(li, i))
        evens = [v for v in vals if v % 2 == 0]
        O(l, "iter-filter",
          "fn main() {\n    let evens: Vec<i32> = vec![%d, %d, %d]"
          ".into_iter().filter(|x| x %% 2 == 0).collect();\n"
          "    println!(\"{:?}\", evens);\n}" % tuple(vals),
          str(evens),
          [str([v for v in vals if v % 2 == 1]), str(vals), "[]"],
          "filter keeps elements where the predicate is true.",
          "Keep evens only.", diff(li, i))
        O(l, "iter-fold",
          "fn main() {\n    let total = vec![%d, %d, %d].iter()"
          ".fold(0, |acc, x| acc + x);\n"
          "    println!(\"{total}\");\n}" % tuple(vals),
          str(sum(vals)), nd(sum(vals)),
          "fold accumulates starting from 0, adding each element.",
          "Accumulate the sum.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "iter-chain-zip",
          "fn main() {\n    let pairs: Vec<(i32, i32)> = vec![%d, %d]"
          ".into_iter().zip(vec![%d, %d]).collect();\n"
          "    println!(\"{:?}\", pairs);\n}" % (a, b, b, a),
          "[(%d, %d), (%d, %d)]" % (a, b, b, a),
          ["[(%d, %d), (%d, %d)]" % (b, a, a, b), "[%d, %d]" % (a, b),
           "compile error"],
          "zip pairs elements positionally into tuples.",
          "Pair up positions.", diff(li, i))
        O(l, "iter-any-all-count",
          "fn main() {\n    let v = vec![%d, %d, %d];\n"
          "    println!(\"{} {}\", v.iter().any(|x| *x > %d), "
          "v.iter().filter(|x| **x %% 2 == 0).count());\n}"
          % (a, b, a + b, a),
          "%s %d" % (str(b > a or a + b > a).lower(),
                     sum(1 for v in [a, b, a + b] if v % 2 == 0)),
          ["false 0", "true 3", "compile error"],
          "any tests existence; filter+count counts matches.",
          "Any and count.", diff(li, i))
    bank.facts(l, "hashmap-iter-facts", [
        ("HashMap iteration order is…",
         "Arbitrary; never rely on it",
         ["Insertion order", "Sorted by key", "Reverse insertion"],
         "Use BTreeMap for sorted keys.", "Order not guaranteed.", 3),
        ("insert on an existing key…",
         "Replaces the value and returns the old one as Option",
         ["Panics", "Keeps both", "Returns bool"],
         "insert returns Option<V> of the previous value.",
         "Old value returned.", 3),
        ("Iterators in Rust are…",
         "Lazy: nothing runs until consumed (collect, sum, for…)",
         ["Eager like loops", "Parallel by default",
          "Only for Vec"],
         "Adapters build a pipeline; consumers drive it.",
         "Lazy until consumed.", 3),
        ("map vs for_each?",
         "map transforms lazily; for_each consumes with side effects",
         ["Identical", "for_each returns a Vec",
          "map prints values"],
         "Use map+collect to transform, for_each to act.",
         "Transform vs act.", 3),
        ("collect() needs…",
         "A target type annotation or turbofish to know what to build",
         ["No type ever", "A Vec always", "mut"],
         "let v: Vec<_> = iter.collect(); type drives construction.",
         "Type guides collect.", 3),
        ("Closures passed to map capture…",
         "Variables from the environment by reference/move",
         ["Nothing", "Only globals", "Only Copy values"],
         "move closures take ownership of captures.",
         "Captures environment.", 3),
        ("What does .enumerate() add?",
         "A 0-based index paired with each item",
         ["Sorting", "Filtering", "Reversal"],
         "(index, item) tuples.", "Index pairs.", 3),
        ("BTreeMap differs from HashMap by…",
         "Keeping keys sorted (log-time ops)",
         ["Being faster always", "Allowing duplicate keys",
          "Storing only ints"],
         "Ordered map with Ord keys.", "Sorted keys.", 3),
        ("HashMap keys must implement…",
         "Eq + Hash",
         ["Ord", "Clone", "Display"],
         "Hashing and equality define key identity.",
         "Eq + Hash keys.", 3),
        ("iter() vs into_iter() vs iter_mut()?",
         "Borrow &T, consume T, borrow &mut T",
         ["All borrow", "All consume", "Only iter exists"],
         "Choose based on ownership needs.", "Three flavors.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-hashmap-index",
          "This panics when the key is absent. Safer fix?",
          "use std::collections::HashMap;\nfn main() {\n"
          "    let scores: HashMap<&str, i32> = HashMap::new();\n"
          "    println!(\"{}\", scores[\"%s\"]);\n}" % n,
          "Use scores.get(\"%s\") and handle None" % n,
          ["Insert a dummy first always", "Make scores mut",
           "Use a Vec instead"],
          "Indexing a HashMap panics on missing keys; get returns Option.",
          "get, don't index.", diff(li, i))
    bank.truths(l, "hashmap-iter-truths", [
        ("HashMap get returns Option<&V>.", True,
         "None when absent.", "Option from get.", 3),
        ("Iterator adapters run immediately when called.", False,
         "They are lazy until consumed.", "Lazy pipelines.", 3),
        ("filter keeps elements where the predicate returns true.", True,
         "Predicate decides membership.", "Keep true ones.", 3),
        ("collect can build Vec, HashMap, String, and more.", True,
         "FromIterator implementations abound.", "Many targets.", 3),
        ("entry API avoids double hash lookups.", True,
         "One lookup to get-or-insert.", "Single lookup.", 3),
        ("HashMap iteration order is insertion order.", False,
         "It is arbitrary.", "No order promise.", 3),
        ("sum() consumes the iterator.", True,
         "Consuming adapters drive iteration.", "Sum consumes.", 3),
        ("Closures implement Fn/FnMut/FnOnce depending on captures.", True,
         "Capture mode decides the trait.", "Capture decides trait.", 3),
        ("zip stops at the shorter iterator.", True,
         "Pairs end when either side ends.", "Shorter wins.", 3),
        ("fold needs an initial accumulator value.", True,
         "fold(init, f) threads the accumulator.", "Init plus step.", 3),
    ])

    # ---------------- L11 Result & the ? operator ----------------
    li, l = 10, L[10]
    for i, a in enumerate([42, 7, 100, 3, 256, 9, 80, 15, 60, 33, 5, 128]):
        O(l, "result-parse-ok",
          "fn main() {\n    let n: Result<i32, _> = \"%d\".parse();\n"
          "    println!(\"{:?}\", n);\n}" % a,
          "Ok(%d)" % a, [str(a), "Err", "Some(%d)" % a],
          "parse returns Result; success is Ok(value).",
          "Ok wraps success.", diff(li, i))
        O(l, "question-mark",
          "fn parse_double(s: &str) -> Result<i32, std::num::ParseIntError> {\n"
          "    let n: i32 = s.parse()?;\n    Ok(n * 2)\n}\n"
          "fn main() {\n    println!(\"{:?}\", parse_double(\"%d\"));\n}" % a,
          "Ok(%d)" % (a * 2), nd(a * 2) + [] if False else
          [str(a * 2), "Err", "Ok(%d)" % a],
          "? unwraps Ok or returns Err early; success doubles the value.",
          "? propagates errors.", diff(li, i))
        O(l, "unwrap-or",
          "fn main() {\n    let n: i32 = \"x%d\".parse().unwrap_or(%d);\n"
          "    println!(\"{n}\");\n}" % (a, a),
          str(a), nd(a),
          "Parsing fails, so unwrap_or supplies the default %d." % a,
          "Default on error.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "result-match",
          "fn divide(a: i32, b: i32) -> Result<i32, String> {\n"
          "    if b == 0 {\n        Err(String::from(\"div0\"))\n"
          "    } else {\n        Ok(a / b)\n    }\n}\n"
          "fn main() {\n    match divide(%d, %d) {\n"
          "        Ok(v) => println!(\"{v}\"),\n"
          "        Err(e) => println!(\"err {e}\"),\n    }\n}"
          % (a + b, b),
          str((a + b) // b), ["err div0", str(a + b), "Ok"],
          "Non-zero divisor gives Ok(quotient), matched and printed.",
          "Match Ok vs Err.", diff(li, i))
        O(l, "option-question",
          "fn first_even(v: &[i32]) -> Option<i32> {\n"
          "    let x = v.iter().find(|n| *n %% 2 == 0)?;\n"
          "    Some(*x + %d)\n}\n"
          "fn main() {\n    println!(\"{:?}\", first_even(&[%d, %d]));\n}"
          % (b, a, b * 2),
          "Some(%d)" % (b * 2 + b) if a % 2 else "Some(%d)" % (a + b),
          ["None", str(b * 2 + b), "compile error"],
          "? on Option returns None early or unwraps Some.",
          "? works on Option too.", diff(li, i))
        O(l, "result-map",
          "fn main() {\n    let r: Result<i32, String> = Ok(%d);\n"
          "    let doubled = r.map(|x| x * 2);\n"
          "    println!(\"{:?}\", doubled);\n}" % a,
          "Ok(%d)" % (a * 2),
          [str(a * 2), "Ok(%d)" % a, "Err"],
          "map transforms the Ok value, leaving Err untouched.",
          "Map the success.", diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "expect-msg",
          "fn main() {\n    let v: Option<i32> = Some(%d);\n"
          "    println!(\"{}\", v.expect(\"missing %s\"));\n}" % (i + 2, n),
          str(i + 2), ["missing %s" % n, "panic", "None"],
          "expect unwraps Some; the message only shows on None panic.",
          "Message is for failure.", diff(li, i))
        M(l, "error-design",
          "A function can fail in expected ways (bad input). Return type?",
          "Result<T, E> so callers must handle failure",
          ["T, panicking on failure", "Option<T> losing error detail always",
           "bool plus global error"],
          "Result makes failure explicit and typed.",
          "Result for fallible.", diff(li, i))
    bank.facts(l, "result-facts", [
        ("Result<T, E> variants are…",
         "Ok(T) and Err(E)",
         ["Some/None", "Success/Failure", "Value/Error"],
         "Ok carries success, Err carries the error.",
         "Ok and Err.", 3),
        ("The ? operator does what on Err?",
         "Returns the Err from the current function immediately",
         ["Panics", "Logs and continues", "Retries"],
         "? is early-return error propagation (with From conversion).",
         "Propagate early.", 3),
        ("? requires the function's return type to be…",
         "Result (or Option) compatible with the error type",
         ["Any type", "unit", "bool"],
         "The error must convert into the return error type via From.",
         "Compatible return type.", 3),
        ("unwrap() on Err/None…",
         "Panics with a message",
         ["Returns default", "Returns None", "Is a compile error"],
         "unwrap asserts success; prefer handling or expect with context.",
         "Unwrap panics.", 3),
        ("expect(msg) differs from unwrap by…",
         "Panicking with your custom message",
         ["Returning Result", "Never panicking", "Logging only"],
         "expect documents why failure is impossible/unacceptable.",
         "Custom panic message.", 3),
        ("map_err transforms…",
         "The Err value, leaving Ok untouched",
         ["The Ok value", "Both", "Neither"],
         "Useful for converting error types.",
         "Transform the error.", 3),
        ("and_then chains…",
         "Fallible steps: Fn(T) -> Result<U, E>",
         ["Infallible maps", "Loops", "Threads"],
         "Flat-map for Result/Option sequencing.",
         "Chain fallible steps.", 3),
        ("From conversions let ? …",
         "Automatically convert error types between layers",
         ["Ignore errors", "Panic with context", "Retry"],
         "impl From<io::Error> for MyError enables ? conversion.",
         "Auto-convert errors.", 3),
        ("Box<dyn Error> is used to…",
         "Return any error type behind one trait object",
         ["Box values on heap only", "Hide panics",
          "Make errors Copy"],
         "Common in main/examples for heterogeneous errors.",
         "Any error, one type.", 3),
        ("Option's ok_or converts…",
         "None into Err(value), Some(x) into Ok(x)",
         ["Ok into Some", "Err into None always", "Result into bool"],
         "Bridge between Option and Result.",
         "Option to Result.", 3),
    ])
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]):
        B(l, "fix-question-mark",
          "This fails: ? used in a function returning (). Fix it:",
          "fn main() {\n    let n: i32 = \"%d\".parse()?;\n"
          "    println!(\"{n}\");\n}" % a,
          "Make main return Result, or handle with match/unwrap_or",
          ["Add mut to n", "Remove the semicolon", "Use println! with ?"],
          "? needs a Result/Option-returning function to propagate into.",
          "? needs Result return.", diff(li, i))
    bank.truths(l, "result-truths", [
        ("Result forces callers to acknowledge failure.", True,
         "Unused Result warns (must_use).", "Must handle Result.", 3),
        ("? works in functions returning Option.", True,
         "None propagates early.", "? for Option too.", 3),
        ("unwrap is always bad practice.", False,
         "Fine when failure is truly impossible, with justification.",
         "Context matters.", 3),
        ("Errors in Rust are values, not exceptions.", True,
         "Result carries them explicitly.", "Errors as values.", 3),
        ("? converts error types via From automatically.", True,
         "That is its superpower over match.", "Auto conversion.", 3),
        ("panic! is for recoverable errors.", False,
         "Panic is for bugs/unrecoverable states.", "Panic for bugs.", 3),
        ("map on Result transforms Err values.", False,
         "map transforms Ok; map_err transforms Err.", "map = Ok side.", 3),
        ("main can return Result<(), E>.", True,
         "The runtime prints Err and exits non-zero.", "Main returns Result.", 3),
        ("is_ok() / is_err() test without consuming.", True,
         "They borrow and report the variant.", "Peek at variant.", 3),
        ("Chaining ? simplifies nested match pyramids.", True,
         "Linear happy-path code with early exits.", "Flatten with ?.", 3),
    ])

    # ---------------- L12 Fearless concurrency ----------------
    li, l = 11, L[11]
    for i, a in enumerate([42, 7, 100, 3, 256, 9, 80, 15, 60, 33, 5, 128]):
        O(l, "thread-join",
          "use std::thread;\nfn main() {\n"
          "    let handle = thread::spawn(|| %d * 2);\n"
          "    let result = handle.join().unwrap();\n"
          "    println!(\"{result}\");\n}" % a,
          str(a * 2), nd(a * 2),
          "join waits for the thread and returns its value.",
          "Join collects the result.", diff(li, i))
        O(l, "channel-send-recv",
          "use std::sync::mpsc;\nfn main() {\n"
          "    let (tx, rx) = mpsc::channel();\n"
          "    tx.send(%d).unwrap();\n"
          "    println!(\"{}\", rx.recv().unwrap());\n}" % a,
          str(a), nd(a),
          "mpsc channels send values between threads; recv blocks until "
          "one arrives.", "Send then receive.", diff(li, i))
        O(l, "arc-mutex-counter",
          "use std::sync::{Arc, Mutex};\nuse std::thread;\n"
          "fn main() {\n    let counter = Arc::new(Mutex::new(0));\n"
          "    let mut handles = vec![];\n"
          "    for _ in 0..%d {\n"
          "        let c = Arc::clone(&counter);\n"
          "        handles.push(thread::spawn(move || {\n"
          "            *c.lock().unwrap() += 1;\n        }));\n    }\n"
          "    for h in handles {\n        h.join().unwrap();\n    }\n"
          "    println!(\"{}\", *counter.lock().unwrap());\n}" % (a % 8 + 2),
          str(a % 8 + 2), nd(a % 8 + 2),
          "Arc shares ownership; Mutex serializes increments; joining "
          "all threads makes the total deterministic.",
          "Lock, increment, join.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "move-closure-thread",
          "use std::thread;\nfn main() {\n    let v = vec![%d, %d];\n"
          "    let handle = thread::spawn(move || v.iter().sum::<i32>());\n"
          "    println!(\"{}\", handle.join().unwrap());\n}" % (a, b),
          str(a + b), nd(a + b),
          "move transfers ownership of v into the thread closure.",
          "Move into thread.", diff(li, i))
        O(l, "scoped-threads",
          "fn main() {\n    let data = vec![%d, %d, %d];\n"
          "    let total = std::thread::scope(|s| {\n"
          "        let h = s.spawn(|| data.iter().sum::<i32>());\n"
          "        h.join().unwrap()\n    });\n"
          "    println!(\"{total} {}\", data.len());\n}" % (a, b, a + b),
          "%d 3" % (2 * (a + b)),
          ["%d 3" % (a + b), "compile error", "%d 0" % (2 * (a + b))],
          "Scoped threads can borrow data because scope guarantees "
          "they finish before it ends.",
          "Borrow safely with scope.", diff(li, i))
    for i, n in enumerate(NAMES):
        M(l, "concurrency-design",
          "%s shares a counter across threads. Safe Rust approach?" % n,
          "Arc<Mutex<i32>> (or an atomic) shared by clones",
          ["Rc<RefCell<i32>> across threads",
           "A plain i32 with unsafe everywhere",
           "static mut without synchronization"],
          "Arc+Mutex is Send/Sync-safe shared mutable state.",
          "Arc plus Mutex.", diff(li, i))
        M(l, "channel-design",
          "Workers report results to one collector. Idiomatic design?",
          "Clone the mpsc Sender per worker; collector iterates Receiver",
          ["Shared Vec without locks", "Print and parse stdout",
           "Global mutable Vec"],
          "Channels transfer ownership of results safely.",
          "Communicate via channel.", diff(li, i))
    bank.facts(l, "concurrency-facts", [
        ("Send means…",
         "Ownership can transfer to another thread safely",
         ["The type is thread-safe to share by reference",
          "It can be sent over a network", "It is Copy"],
         "Send = movable across threads.", "Send = transferable.", 3),
        ("Sync means…",
         "&T can be shared between threads safely",
         ["T can move between threads", "T is synchronized by GC",
          "T locks automatically"],
         "Sync = shareable by reference.", "Sync = shareable.", 3),
        ("Rc<T> is not Send because…",
         "Its reference count is non-atomic",
         ["It is too big", "It lacks Clone", "It is unsafe"],
         "Use Arc<T> for atomic counts across threads.",
         "Rc single-threaded.", 3),
        ("Mutex lock() returns…",
         "A LockResult with a guard that unlocks on drop",
         ["The value directly", "A bool", "A channel"],
         "RAII guard: drop releases the lock.", "Guard unlocks on drop.", 3),
        ("Deadlock with Mutex happens when…",
         "Threads lock in inconsistent order and wait forever",
         ["Too many threads spawn", "A lock is dropped",
          "Channels close"],
         "Consistent lock ordering prevents deadlock.",
         "Order locks consistently.", 3),
        ("thread::spawn requires the closure to be…",
         "'static (no borrowed references) unless scoped",
         ["Copy", "FnMut only", "Small"],
         "Spawned threads may outlive the caller, hence 'static.",
         "'static closures.", 3),
        ("mpsc stands for…",
         "Multiple producer, single consumer",
         ["Multi-process shared channel", "Message passing sync core",
          "Mutex protected shared cell"],
         "Many senders, one receiver.", "Many send, one receive.", 3),
        ("Atomics like AtomicUsize provide…",
         "Lock-free thread-safe integer operations",
         ["Automatic deadlock detection", "Channel semantics",
          "GC"],
         "fetch_add etc. with memory orderings.", "Lock-free counters.", 3),
        ("Data races in safe Rust are…",
         "Impossible; the type system prevents them",
         ["Caught at runtime", "Warnings", "Allowed with mut"],
         "Ownership + Send/Sync eliminate data races at compile time.",
         "Compile-time race freedom.", 3),
        ("join() returns…",
         "thread::Result<T>: Ok(value) or Err if the thread panicked",
         ["The value directly", "()", "A bool"],
         "Panics in threads surface via join.", "Result from join.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-rc-thread",
          "This fails: Rc cannot be sent between threads. Fix it:",
          "use std::rc::Rc;\nuse std::thread;\nfn main() {\n"
          "    let data = Rc::new(String::from(\"%s\"));\n"
          "    let d = Rc::clone(&data);\n"
          "    thread::spawn(move || println!(\"{d}\")).join().unwrap();\n}" % n,
          "Use Arc instead of Rc for cross-thread sharing",
          ["Make data mut", "Remove move", "Use RefCell"],
          "Rc's count is non-atomic; Arc is the thread-safe version.",
          "Arc for threads.", diff(li, i))
    bank.truths(l, "concurrency-truths", [
        ("Safe Rust prevents data races at compile time.", True,
         "Ownership and Send/Sync enforce it.", "Race-free by types.", 3),
        ("Arc<Mutex<T>> is the standard shared-mutable pattern.", True,
         "Atomic ownership plus exclusive access.", "Arc plus Mutex.", 3),
        ("Channels transfer ownership of sent values.", True,
         "Sent values move to the receiver.", "Ownership moves.", 3),
        ("Mutex guards unlock when dropped.", True,
         "RAII lock management.", "Drop unlocks.", 3),
        ("Rc<T> can be shared between threads.", False,
         "Rc is !Send; use Arc.", "Rc stays local.", 3),
        ("Scoped threads can borrow stack data.", True,
         "Scope guarantees completion before borrow ends.",
         "Borrow within scope.", 3),
        ("A panicking thread crashes the whole process immediately.",
         False, "join returns Err; other threads continue.",
         "Panic contained per thread.", 3),
        ("RefCell provides thread-safe interior mutability.", False,
         "RefCell is single-threaded; Mutex/RwLock for threads.",
         "RefCell local only.", 3),
        ("Send and Sync are usually auto-derived.", True,
         "Compiler derives them from fields when safe.",
         "Auto traits.", 3),
        ("Sleep-based synchronization is reliable.", False,
         "Use join/channels/locks instead.", "Sync properly.", 3),
    ])

    # ---------------- L13 Modules & visibility ----------------
    li, l = 12, L[12]
    mods = ["auth", "store", "cache", "mailer", "router", "config",
            "logger", "parser", "billing", "search", "notify", "pricing"]
    for i, (m, a) in enumerate(zip(mods, [5, 10, 15, 20, 8, 12, 3, 7, 9, 11, 14, 6])):
        O(l, "module-pub-fn",
          "mod %s {\n    pub fn double(n: i32) -> i32 {\n"
          "        n * 2\n    }\n}\nfn main() {\n"
          "    println!(\"{}\", %s::double(%d));\n}" % (m, m, a),
          str(a * 2), nd(a * 2),
          "pub items are reachable via module::item paths.",
          "Path with ::.", diff(li, i))
        O(l, "use-import",
          "mod %s {\n    pub fn greet() -> &'static str {\n"
          "        \"hello %s\"\n    }\n}\nuse %s::greet;\n"
          "fn main() {\n    println!(\"{}\", greet());\n}" % (m, m, m),
          "hello %s" % m, ["greet", "compile error", "hello"],
          "use brings the path into scope for direct calls.",
          "use shortens paths.", diff(li, i))
        M(l, "visibility-choice",
          "In module %s, a helper should be usable only within the crate. "
          "Mark it…" % m,
          "pub(crate)", ["pub", "pub(super) only", "No keyword needed"],
          "pub(crate) restricts visibility to the current crate.",
          "Crate-visible.", diff(li, i))
    for i, (m, a) in enumerate(zip(mods, [2, 4, 6, 8, 10, 12, 3, 5, 7, 9, 11, 13])):
        O(l, "nested-module",
          "mod outer {\n    pub mod inner {\n"
          "        pub fn value() -> i32 {\n            %d\n        }\n"
          "    }\n}\nfn main() {\n"
          "    println!(\"{}\", outer::inner::value());\n}" % a,
          str(a), nd(a),
          "Nested modules chain paths with ::; each level needs pub.",
          "Chain the path.", diff(li, i))
        O(l, "pub-struct-fields",
          "mod %s {\n    pub struct Point {\n        pub x: i32,\n"
          "        pub y: i32,\n    }\n}\nfn main() {\n"
          "    let p = %s::Point { x: %d, y: %d };\n"
          "    println!(\"{} {}\", p.x, p.y);\n}" % (m, m, a, a + 1),
          "%d %d" % (a, a + 1),
          ["%d %d" % (a + 1, a), "compile error", str(a)],
          "Struct and fields each need pub for outside construction.",
          "pub struct + pub fields.", diff(li, i))
    bank.facts(l, "module-facts", [
        ("Items in a module are by default…",
         "Private to that module",
         ["Public", "Crate-visible", "Public to children only"],
         "pub opts into visibility; default is private.",
         "Private by default.", 3),
        ("What does `use std::collections::HashMap;` do?",
         "Brings HashMap into scope for unqualified use",
         ["Copies the type", "Imports at runtime",
          "Makes it public"],
         "use creates a local alias for a path.",
         "Scope shortcut.", 3),
        ("crate:: path prefix means…",
         "Start from the crate root",
         ["External crate", "Current module", "Parent module"],
         "Absolute paths within your crate start with crate::.",
         "Root-relative path.", 3),
        ("super:: refers to…",
         "The parent module",
         ["The crate root", "A superclass", "The std library"],
         "super climbs one module level.", "Parent module.", 3),
        ("A file src/foo.rs is loaded as module foo when…",
         "Declared with `mod foo;` in the parent",
         ["Automatically always", "Listed in Cargo.toml",
          "It has pub items"],
         "mod declarations build the module tree.",
         "Declare with mod.", 3),
        ("pub use re-exports…",
         "An item under a new public path (facade pattern)",
         ["Private items only", "Macros only", "Tests"],
         "Re-exporting shapes the public API surface.",
         "Facade re-export.", 3),
        ("Binary crate vs library crate?",
         "Binary has main.rs; library has lib.rs for reuse",
         ["Identical", "Library cannot have modules",
          "Binary cannot use dependencies"],
         "Cargo builds both kinds; lib exposes API.",
         "main vs lib.", 3),
        ("Cargo.toml declares…",
         "Package metadata and dependencies",
         ["Source code", "Compiler flags only", "Test data"],
         "The manifest for the crate.", "Manifest file.", 3),
        ("Glob imports use foo::*; are…",
         "Allowed but often discouraged (name collisions)",
         ["Required", "Illegal", "Only in tests"],
         "Explicit imports are clearer; prelude-style globs exist.",
         "Glob with care.", 3),
        ("The prelude is…",
         "Types/traits auto-imported into every module (Vec, Option…)",
         ["A build script", "The main function", "A test harness"],
         "std::prelude items are always in scope.",
         "Auto-imported basics.", 3),
    ])
    for i, m in enumerate(mods):
        B(l, "fix-private-fn",
          "This fails: function is private. Which change fixes it?",
          "mod %s {\n    fn secret() -> i32 {\n        42\n    }\n}\n"
          "fn main() {\n    println!(\"{}\", %s::secret());\n}" % (m, m),
          "Mark it pub fn secret()",
          ["Rename secret to Secret", "Add use %s::*" % m,
           "Move main into the module unchanged"],
          "Module items are private by default; pub exposes them.",
          "pub to expose.", diff(li, i))
    bank.truths(l, "module-truths", [
        ("Module items are private by default.", True,
         "pub is opt-in visibility.", "Private first.", 3),
        ("Child modules can access private items of ancestors.", True,
         "Privacy means visible to the module and descendants.",
         "Descendants see privates.", 3),
        ("use declarations copy code into your module.", False,
         "They only alias paths.", "Alias, not copy.", 3),
        ("pub(crate) limits visibility to the crate.", True,
         "Not exported to dependents.", "Crate-only pub.", 3),
        ("Every .rs file is automatically a module.", False,
         "It must be declared with mod.", "Declare modules.", 3),
        ("Enums' variants share the enum's visibility.", True,
         "pub enum exposes its variants.", "Variants follow enum.", 3),
        ("Struct fields inherit the struct's pub.", False,
         "Fields need their own pub.", "Fields separately pub.", 3),
        ("Cargo workspaces group multiple crates.", True,
         "Shared Cargo.lock and target dir.", "Workspace of crates.", 3),
        ("extern crate is required in modern Rust (2018+).", False,
         "Dependencies are usable by name directly.", "No extern needed.", 3),
        ("mod tests with #[cfg(test)] compiles only for tests.", True,
         "cfg gates test code out of release builds.", "Test-only module.", 3),
    ])

    # ---------------- L14 Traits & generics ----------------
    li, l = 13, L[13]
    for i, n in enumerate(NAMES):
        O(l, "trait-impl",
          "trait Summary {\n    fn summarize(&self) -> String;\n}\n"
          "struct Article {\n    title: String,\n}\n"
          "impl Summary for Article {\n"
          "    fn summarize(&self) -> String {\n"
          "        format!(\"Article: {}\", self.title)\n    }\n}\n"
          "fn main() {\n    let a = Article {\n"
          "        title: String::from(\"%s\"),\n    };\n"
          "    println!(\"{}\", a.summarize());\n}" % n,
          "Article: %s" % n, [n, "Summary", "compile error"],
          "impl Trait for Type provides the required methods.",
          "Implement the trait.", diff(li, i))
        O(l, "generic-fn",
          "fn largest<T: PartialOrd + Copy>(list: &[T]) -> T {\n"
          "    let mut largest = list[0];\n"
          "    for &item in list {\n"
          "        if item > largest {\n            largest = item;\n"
          "        }\n    }\n    largest\n}\n"
          "fn main() {\n    println!(\"{}\", largest(&[%d, %d, %d]));\n}"
          % (i + 3, i + 9, i + 5),
          str(i + 9), nd(i + 9),
          "Generics with trait bounds work for any comparable Copy type.",
          "Bound enables comparison.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "default-method",
          "trait Greet {\n    fn hello(&self) -> String {\n"
          "        String::from(\"hello %d\")\n    }\n}\n"
          "struct Bot;\nimpl Greet for Bot {}\n"
          "fn main() {\n    println!(\"{}\", Bot.hello());\n}" % a,
          "hello %d" % a, ["compile error", "hello", "Bot"],
          "Default trait methods are inherited unless overridden.",
          "Default implementation.", diff(li, i))
        O(l, "dyn-trait",
          "trait Shape {\n    fn area(&self) -> i32;\n}\n"
          "struct Square(i32);\nimpl Shape for Square {\n"
          "    fn area(&self) -> i32 {\n        self.0 * self.0\n    }\n}\n"
          "fn main() {\n    let s: Box<dyn Shape> = Box::new(Square(%d));\n"
          "    println!(\"{}\", s.area());\n}" % (a % 9 + 2),
          str((a % 9 + 2) ** 2), nd((a % 9 + 2) ** 2),
          "Box<dyn Trait> gives runtime polymorphism via vtable.",
          "Dynamic dispatch.", diff(li, i))
        O(l, "derive-partial-eq",
          "#[derive(PartialEq, Debug)]\nstruct Point {\n    x: i32,\n"
          "    y: i32,\n}\nfn main() {\n"
          "    let p = Point { x: %d, y: %d };\n"
          "    println!(\"{}\", p == Point { x: %d, y: %d });\n}"
          % (a, b, a, b),
          "true", ["false", "compile error", "Point"],
          "derive(PartialEq) generates field-wise equality.",
          "Derived equality.", diff(li, i))
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        O(l, "closure-traits",
          "fn apply<F: Fn(i32) -> i32>(f: F, x: i32) -> i32 {\n"
          "    f(x)\n}\nfn main() {\n"
          "    println!(\"{}\", apply(|v| v + %d, %d));\n}" % (a, a * 2),
          str(a * 3), nd(a * 3),
          "Fn closures can be called repeatedly without mutating captures.",
          "Apply the closure.", diff(li, i))
        M(l, "generic-design",
          "A function works for any type that can be displayed. Signature?",
          "fn show<T: Display>(x: T)",
          ["fn show(x: Display)", "fn show<T>(x: T) with no bounds but uses {}",
           "fn show(x: any)"],
          "Trait bounds declare required capabilities.",
          "Bound the generic.", diff(li, i))
    bank.facts(l, "trait-facts", [
        ("Traits define…",
         "Shared behavior: method signatures types can implement",
         ["Data fields", "Inheritance hierarchies", "Modules"],
         "Like interfaces, but with default methods and generics.",
         "Shared behavior.", 3),
        ("Monomorphization means…",
         "Generic code is specialized per concrete type at compile time",
         ["Runtime type erasure", "One copy for all types",
          "Dynamic dispatch"],
         "Zero-cost generics: speed of hand-written code.",
         "Specialized copies.", 3),
        ("impl Trait in argument position is…",
         "Sugar for a generic parameter with that bound",
         ["A trait object", "A macro", "Dynamic dispatch"],
         "fn f(x: impl Display) ≈ fn f<T: Display>(x: T).",
         "Generic sugar.", 3),
        ("dyn Trait uses…",
         "Runtime dispatch through a vtable (fat pointer)",
         ["Monomorphization", "Compile-time inlining always",
          "Macros"],
         "Trait objects trade a little speed for flexibility.",
         "Vtable dispatch.", 3),
        ("The orphan rule says…",
         "You can impl a trait for a type only if trait or type is local",
         ["Traits cannot be public", "Impls must be in main",
          "No default methods"],
         "Prevents conflicting impls across crates.",
         "Local trait or type.", 3),
        ("where clauses are used to…",
         "Write complex trait bounds readably after the signature",
         ["Filter iterators", "Declare modules", "Add lifetimes only"],
         "fn f<T>(x: T) where T: Display + Clone.",
         "Readable bounds.", 3),
        ("Associated types in traits…",
         "Let implementors choose a related type (e.g. Iterator::Item)",
         ["Are generic parameters", "Store data", "Replace lifetimes"],
         "One impl per type for associated types.",
         "Implementor-chosen type.", 3),
        ("Fn vs FnMut vs FnOnce?",
         "Callable repeatedly / with mutation / only once (consumes captures)",
         ["Speed tiers", "Sync variants", "Return types"],
         "Capture usage determines which trait a closure implements.",
         "Callability levels.", 3),
        ("derive macros generate…",
         "Trait impls like Debug, Clone, PartialEq automatically",
         ["Tests", "Documentation", "Binaries"],
         "#[derive(...)] writes boilerplate impls.",
         "Generated impls.", 3),
        ("Operator overloading works via…",
         "Traits like Add, Mul in std::ops",
         ["Special syntax", "Macros only", "It is impossible"],
         "impl Add for Point enables p1 + p2.",
         "Ops are traits.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-trait-bound",
          "This fails: T doesn't implement Display. Fix it:",
          "fn show<T>(x: T) {\n    println!(\"{x}\");\n}\n"
          "fn main() {\n    show(\"%s\");\n}" % n,
          "Add the bound: fn show<T: std::fmt::Display>(x: T)",
          ["Remove println!", "Make x a String parameter only",
           "Add #[derive(Display)]"],
          "Generic T has no capabilities until bounded by traits.",
          "Bound T by Display.", diff(li, i))
    bank.truths(l, "trait-truths", [
        ("Traits can have default method implementations.", True,
         "Implementors may override them.", "Defaults provided.", 3),
        ("Generics are zero-cost via monomorphization.", True,
         "Specialized code per type.", "Zero-cost abstraction.", 3),
        ("dyn Trait requires Box or another pointer.", True,
         "Trait objects are unsized; use &dyn or Box<dyn>.",
         "Pointer to trait object.", 3),
        ("You can impl foreign traits for foreign types freely.", False,
         "The orphan rule forbids it.", "Orphan rule.", 3),
        ("Closures implement Fn traits automatically.", True,
         "Based on how they capture.", "Auto Fn impls.", 3),
        ("Trait bounds can combine with +: T: Clone + Debug.", True,
         "Multiple bounds compose.", "Bounds compose.", 3),
        ("impl Trait return type hides the concrete type.", True,
         "Callers see only the trait.", "Opaque return.", 3),
        ("Associated types and generics are interchangeable always.",
         False, "Associated types allow one impl; generics allow many.",
         "Different flexibility.", 3),
        ("Drop is a trait for cleanup code.", True,
         "impl Drop runs at scope end.", "Drop trait cleanup.", 3),
        ("Blanket impls apply a trait to all types meeting bounds.",
         True, "impl<T: Display> ToString for T is the classic example.",
         "Blanket implementation.", 3),
    ])

    # ---------------- L15 Testing with Cargo ----------------
    li, l = 14, L[14]
    for i, (a, b) in enumerate(PAIRS):
        M(l, "test-design",
          "Verifying add(%d, %d) == %d in a unit test. Idiomatic?" % (a, b, a + b),
          "#[test] fn adds() { assert_eq!(add(%d, %d), %d); }" % (a, b, a + b),
          ["fn main() { println!(add) }", "#[test] fn adds() { add(%d, %d); }" % (a, b),
           "assert in production code only"],
          "assert_eq! compares and reports both values on failure.",
          "assert_eq! for equality.", diff(li, i))
        O(l, "assert-logic",
          "fn main() {\n    let result: Result<i32, String> = Ok(%d);\n"
          "    assert!(matches!(result, Ok(v) if v == %d));\n"
          "    println!(\"test passed\");\n}" % (a + b, a + b),
          "test passed", ["panic", "false", "Ok"],
          "matches! with a guard is a common assertion pattern for "
          "enum results in tests.",
          "Pattern assertion passes.", diff(li, i))
    bank.facts(l, "testing-facts", [
        ("Unit tests live…",
         "In #[cfg(test)] mod tests inside the source file",
         ["Only in tests/ directory", "In Cargo.toml",
          "In main.rs always"],
         "Unit tests sit beside code and can access private items.",
         "Beside the code.", 3),
        ("Integration tests live…",
         "In tests/ directory, using the public API only",
         ["Inside src/", "In examples/", "In benches/"],
         "Each file in tests/ is its own crate using pub API.",
         "Public API only.", 3),
        ("cargo test runs…",
         "Unit, integration, and doc tests",
         ["Only unit tests", "Only tests in main",
          "Benchmarks too by default"],
         "All test kinds in one command.", "Everything tested.", 3),
        ("#[should_panic] means…",
         "The test passes only if the code panics",
         ["The test is skipped", "Panics are caught silently",
          "It expects an Err"],
         "For testing panic paths, optionally with expected message.",
         "Expect a panic.", 3),
        ("assert! vs assert_eq!?",
         "assert! checks a bool; assert_eq! compares two values with "
         "better messages",
         ["Identical", "assert_eq! is for floats only",
          "assert! is debug-only"],
         "Prefer assert_eq! for equality diagnostics.",
         "Equality with diagnostics.", 3),
        ("Doc tests come from…",
         "Code blocks in /// documentation comments",
         ["README files", "Test names", "Cargo.toml"],
         "Examples in docs are compiled and run by cargo test.",
         "Docs that run.", 3),
        ("Running one test by name?",
         "cargo test test_name (substring filter)",
         ["cargo test --only name", "cargo run test name",
          "rustc --test name"],
         "Filter argument matches test names.", "Name filter.", 3),
        ("Tests run by default…",
         "In parallel threads; use --test-threads=1 to serialize",
         ["Sequentially always", "In separate processes",
          "Only on CI"],
         "Shared state needs care due to parallelism.",
         "Parallel by default.", 3),
        ("A test can return Result to…",
         "Use ? inside tests for concise error propagation",
         ["Skip assertions", "Run faster", "Avoid panics"],
         "fn test() -> Result<(), E> fails on Err.",
         "? in tests.", 3),
        ("#[ignore] on a test means…",
         "Skipped unless run with --ignored",
         ["Deleted", "Run first", "Expected to fail"],
         "For slow/optional tests.", "Opt-in tests.", 3),
    ])
    for i, (a, b) in enumerate(PAIRS):
        B(l, "fix-test-assert",
          "This test passes even when add is wrong. Fix it:",
          "#[test]\nfn adds() {\n    let result = add(%d, %d);\n"
          "    println!(\"{result}\");\n}" % (a, b),
          "Assert: assert_eq!(result, %d);" % (a + b),
          ["Print with eprintln!", "Add #[ignore]",
           "Rename the test"],
          "Printing doesn't fail tests; assertions do.",
          "Assert, don't print.", diff(li, i))
        M(l, "test-scenario",
          "A test fails only when run with the full suite. Likely cause?",
          "Shared mutable state + parallel test execution",
          ["Cargo caching", "Too many assertions",
           "The test name"],
          "Parallel tests sharing state race; isolate or serialize.",
          "Parallel shared state.", diff(li, i))
    bank.truths(l, "testing-truths", [
        ("#[test] functions take no arguments (or return Result).", True,
         "The harness calls them directly.", "No-arg tests.", 3),
        ("Unit tests can access private functions.", True,
         "They are in the same module tree.", "Private access.", 3),
        ("Integration tests use only the public API.", True,
         "They are external crates.", "Public API only.", 3),
        ("cargo test compiles with cfg(test) enabled.", True,
         "Test code is excluded from normal builds.", "cfg(test) gate.", 3),
        ("assert_eq! prints both values on failure.", True,
         "Left/right diagnostics via Debug.", "Both values shown.", 3),
        ("Doc examples are tested by cargo test.", True,
         "Documentation stays honest.", "Executable docs.", 3),
        ("Tests run sequentially by default.", False,
         "They run in parallel threads.", "Parallel default.", 3),
        ("#[should_panic(expected = \"msg\")] checks the message.", True,
         "Substring match on panic payload.", "Message checked.", 3),
        ("Benchmarks use #[bench] on stable Rust.", False,
         "Built-in bench is nightly; use criterion on stable.",
         "Criterion on stable.", 3),
        ("A failing assert panics, failing that test.", True,
         "Panic = test failure, others continue.", "Panic fails test.", 3),
    ])
    for i, a in enumerate([60, 65, 70, 75, 80, 85, 90, 55, 50, 95, 72, 88]):
        M(l, "coverage-scenario",
          "Coverage is %d%% but an error branch is untested. Best step?" % a,
          "Add a test forcing that error and asserting the Err handling",
          ["Chase 100%% with trivial tests", "Delete the branch",
           "Lower the gate"],
          "Risk-based testing beats percentage chasing.",
          "Test the risky path.", diff(li, i))

    # ---------------- L16 Performance & release builds ----------------
    li, l = 15, L[15]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "slice-param-sum",
          "fn sum_slice(nums: &[i32]) -> i32 {\n    nums.iter().sum()\n}\n"
          "fn main() {\n    let v = vec![%d, %d, %d];\n"
          "    println!(\"{}\", sum_slice(&v));\n}" % (a, b, a + b),
          str(2 * (a + b)), nd(2 * (a + b)),
          "Accepting &[i32] works for Vec, arrays, and sub-slices alike.",
          "Slice parameter sums.", diff(li, i))
        O(l, "with-capacity-len",
          "fn main() {\n    let mut v = Vec::with_capacity(%d);\n"
          "    v.push(%d);\n"
          "    println!(\"{} {}\", v.len(), v.capacity() >= %d);\n}"
          % (a * 10, b, a * 10),
          "1 true",
          ["%d true" % (a * 10), "1 false", "0 true"],
          "with_capacity reserves at least the requested capacity "
          "(exact capacity may be larger); length starts at 0.",
          "Capacity at least reserved.", diff(li, i))
    bank.facts(l, "perf-facts", [
        ("cargo build --release differs by…",
         "Optimizations on, debug assertions/overflow checks off",
         ["Only binary name", "Faster compile", "No std library"],
         "Release profile optimizes for speed.", "Optimized profile.", 3),
        ("Integer overflow in debug builds…",
         "Panics (overflow checks on)",
         ["Wraps silently", "Saturates", "Is undefined behavior"],
         "Release wraps (two's complement) unless checks enabled.",
         "Debug panics on overflow.", 3),
        ("Accepting &str instead of &String is better because…",
         "It accepts literals, String slices, and more (deref coercion)",
         ["It is faster to type", "String is deprecated",
          "It copies less always"],
         "Flexible API surface: &str is the general form.",
         "General borrowed type.", 3),
        ("Avoiding clone() in hot paths helps by…",
         "Skipping heap allocations and copies; borrow instead",
         ["Reducing binary size only", "Enabling parallelism",
          "Avoiding the borrow checker"],
         "Borrow when you only need to read.", "Borrow, don't clone.", 3),
        ("Iterators vs manual loops performance?",
         "Equivalent after optimization (zero-cost abstractions)",
         ["Loops always faster", "Iterators allocate",
          "Iterators are interpreted"],
         "LLVM optimizes iterator chains to loop-quality code.",
         "Zero-cost iterators.", 3),
        ("Box<T> allocates…",
         "On the heap, with a pointer on the stack",
         ["On the stack", "In static memory", "Nowhere"],
         "For recursive types and trait objects.", "Heap allocation.", 3),
        ("[profile.release] lto = true does…",
         "Link-time optimization across crates for speed/size",
         ["Faster builds", "More debug info", "Disables inlining"],
         "LTO trades build time for runtime performance.",
         "Cross-crate optimization.", 3),
        ("Profiling before optimizing matters because…",
         "Intuition about hot spots is usually wrong",
         ["Profilers fix code", "Optimization is illegal otherwise",
          "Release builds need profiles"],
         "Measure, then optimize the measured bottleneck.",
         "Measure first.", 3),
        ("Small Copy types passed by value…",
         "Avoid indirection and are cheap",
         ["Always heap allocate", "Need references",
          "Are slower than Box"],
         "Passing i32 by value beats &i32 typically.", "Copy by value.", 3),
        ("cargo build --release binary location?",
         "target/release/<name>",
         ["target/debug/<name>", "./<name>", "src/<name>"],
         "Profiles have separate output directories.",
         "target/release.", 3),
    ])
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]):
        B(l, "fix-clone-hotpath",
          "This clones a big String just to read its length. Fix it:",
          "fn report(s: String) -> usize {\n    s.len()\n}\n"
          "fn main() {\n    let data = \"x\".repeat(%d);\n"
          "    println!(\"{}\", report(data.clone()));\n}" % a,
          "Take &str: fn report(s: &str) and pass &data",
          ["Clone twice", "Box the String", "Make data static"],
          "Borrowing avoids the allocation and copy entirely.",
          "Borrow instead of clone.", diff(li, i))
        M(l, "perf-scenario",
          "Profiling shows %d%% of time reallocating a growing Vec. Fix?"
          % (a % 60 + 30),
          "Vec::with_capacity(expected) before pushing",
          ["Push from multiple threads", "Use a LinkedList",
           "Disable bounds checks with unsafe everywhere"],
          "Preallocation removes growth copies.", "Reserve capacity.",
          diff(li, i))
    bank.truths(l, "perf-truths", [
        ("Release builds enable optimizations by default.", True,
         "opt-level 3 in release profile.", "Optimized release.", 3),
        ("Debug overflow checks panic on integer overflow.", True,
         "Release wraps instead.", "Checked in debug.", 3),
        ("&[T] parameters accept Vec, arrays, and slices.", True,
         "Deref coercion to slice.", "Flexible slice param.", 3),
        ("clone() of a String is O(1).", False,
         "It copies all bytes: O(n).", "Linear copy.", 3),
        ("Iterators are zero-cost abstractions.", True,
         "Optimized to equivalent loops.", "Zero-cost chains.", 3),
        ("Box<dyn Trait> dispatch has a small runtime cost.", True,
         "Vtable lookup per call.", "Vtable cost.", 3),
        ("LTO increases build time.", True,
         "Whole-program optimization is slower to compile.",
         "Slower build, faster run.", 3),
        ("Stack allocation is cheaper than heap allocation.", True,
         "Pointer bump vs allocator work.", "Stack is cheap.", 3),
        ("unwrap() in release builds is free when it succeeds.", True,
         "Just a branch on the variant.", "Cheap check.", 3),
        ("Benchmarking debug builds gives meaningful numbers.", False,
         "Always benchmark release/optimized builds.",
         "Benchmark release.", 3),
    ])
    for i, a in enumerate([4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]):
        O(l, "reserve-exact",
          "fn main() {\n    let mut v = Vec::with_capacity(%d);\n"
          "    for i in 0..%d {\n        v.push(i);\n    }\n"
          "    println!(\"{} {}\", v.len(), v.capacity() >= %d);\n}"
          % (a, a, a),
          "%d true" % a,
          ["%d false" % a, "0 true", "%d 0" % a],
          "Filling up to the reserved capacity needs no reallocation; "
          "capacity is at least the reserved amount (exact growth "
          "capacity is not guaranteed).",
          "Reserved room, no regrowth.", diff(li, i))

    # Late-lesson topic depth: hand-written API-focused families.
    li, l = 13, L[13]
    for i, (code, correct, distractors, expl) in enumerate([
        ("trait Summary {\n    fn summarize(&self) -> String;\n}\n"
         "struct Post;\nimpl Summary for Post {\n"
         "    fn summarize(&self) -> String {\n"
         "        String::from(\"post\")\n    }\n}\n"
         "struct Tweet;\nimpl Summary for Tweet {\n"
         "    fn summarize(&self) -> String {\n"
         "        String::from(\"tweet\")\n    }\n}\n"
         "fn main() {\n"
         "    let items: Vec<Box<dyn Summary>> =\n"
         "        vec![Box::new(Post), Box::new(Tweet)];\n"
         "    for item in &items {\n"
         "        print!(\"{} \", item.summarize());\n    }\n}",
         "post tweet ", ["tweet post ", "post tweet", "compile error"],
         "Trait objects let heterogeneous types share one Vec with "
         "dynamic dispatch."),
        ("trait Named {\n    fn name(&self) -> &'static str;\n}\n"
         "trait Greet: Named {\n    fn greet(&self) -> String {\n"
         "        format!(\"hi {}\", self.name())\n    }\n}\n"
         "struct Bot;\nimpl Named for Bot {\n"
         "    fn name(&self) -> &'static str {\n        \"bot\"\n    }\n}\n"
         "impl Greet for Bot {}\n"
         "fn main() {\n    println!(\"{}\", Bot.greet());\n}",
         "hi bot", ["hi", "compile error", "bot"],
         "Supertraits require the parent trait; default methods can "
         "use it."),
        ("fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {\n"
         "    if x.len() > y.len() {\n        x\n    } else {\n"
         "        y\n    }\n}\n"
         "fn main() {\n"
         "    println!(\"{}\", longest(\"rust\", \"go\"));\n}",
         "rust", ["go", "compile error", "rustgo"],
         "Lifetime 'a ties the output reference to both inputs."),
        ("struct Counter {\n    n: u32,\n}\n"
         "impl Iterator for Counter {\n"
         "    type Item = u32;\n"
         "    fn next(&mut self) -> Option<u32> {\n"
         "        self.n += 1;\n"
         "        if self.n <= 3 {\n            Some(self.n)\n"
         "        } else {\n            None\n        }\n    }\n}\n"
         "fn main() {\n"
         "    let v: Vec<u32> = Counter { n: 0 }.collect();\n"
         "    println!(\"{:?}\", v);\n}",
         "[1, 2, 3]", ["[0, 1, 2]", "[1, 2, 3, 4]", "compile error"],
         "Implementing Iterator (associated Item type) unlocks all "
         "iterator adapters."),
    ]):
        O(l, "trait-api", code, correct, distractors, expl,
          "Trace the trait dispatch.", diff(li, i))
    bank.facts(l, "trait-facts2", [
        ("Object safety: which trait cannot be dyn?",
         "One with generic methods or Self-returning methods (by value)",
         ["One with default methods", "One with &self methods",
          "One with associated constants only"],
         "dyn requires a vtable-compatible method set.", "Vtable-compatible.", 3),
        ("Supertrait syntax trait Greet: Named means…",
         "Implementors of Greet must also implement Named",
         ["Greet inherits fields", "Named is optional",
          "Greet replaces Named"],
         "Supertraits layer requirements.", "Required parent trait.", 3),
        ("Blanket impl example in std?",
         "impl<T: Display> ToString for T",
         ["impl Clone for String", "derive(Debug)", "impl Drop"],
         "One impl covers all types meeting the bound.", "Cover all matching.", 3),
        ("Associated constants in traits…",
         "Provide per-impl constant values: const MAX: u32;",
         ["Store mutable state", "Replace generics", "Are runtime values"],
         "Constants are part of the trait contract.", "Trait constants.", 3),
        ("impl Trait in return position limitation?",
         "All return paths must be the same concrete type",
         ["No methods callable", "Must be Boxed", "Only for closures"],
         "Use Box<dyn Trait> for differing concrete types.",
         "One concrete type.", 3),
        ("Marker traits like Send/Sync/ Sized…",
         "Have no methods; they tag type properties",
         ["Must be derived", "Contain data", "Are unsafe to use"],
         "Auto traits are derived from fields.", "Tagging traits.", 3),
        ("From/Into conversions: implementing From<T> gives…",
         "Into automatically via blanket impl",
         ["Display", "Clone", "PartialEq"],
         "Prefer implementing From; Into comes free.", "From gives Into.", 3),
        ("Deref trait enables…",
         "Smart pointers to behave like references (deref coercion)",
         ["Operator overloading all", "Async", "Serialization"],
         "Box<T> derefs to T; &String coerces to &str.", "Deref coercion.", 3),
    ])
    li, l = 14, L[14]
    for i, (code, correct, distractors, expl) in enumerate([
        ("fn main() {\n"
         "    let v = vec![1, 2, 3];\n"
         "    assert!(v.contains(&2));\n"
         "    println!(\"contains ok\");\n}",
         "contains ok", ["panic", "false", "compile error"],
         "assert! panics only when the condition is false."),
        ("fn main() {\n"
         "    let s = String::from(\"rust\");\n"
         "    assert_eq!(s.len(), 4);\n"
         "    println!(\"len ok\");\n}",
         "len ok", ["panic", "4", "compile error"],
         "assert_eq! compares left and right with Debug diagnostics."),
        ("#[cfg(test)]\nmod tests {\n    #[test]\n"
         "    fn it_works() {\n        assert_eq!(2 + 2, 4);\n    }\n}\n"
         "fn main() {\n    println!(\"binary runs\");\n}",
         "binary runs", ["it_works", "test result: ok", "compile error"],
         "cfg(test) code is excluded from the normal binary build."),
    ]):
        O(l, "test-api", code, correct, distractors, expl,
          "Trace the assertion.", diff(li, i))
    bank.facts(l, "testing-facts2", [
        ("cargo test -- --nocapture does what?",
         "Shows println! output from passing tests too",
         ["Runs tests serially", "Skips doc tests", "Enables benches"],
         "By default the harness captures test output.", "Show test output.", 3),
        ("cargo test -- --test-threads=1 is useful to…",
         "Serialize tests sharing state while debugging flakes",
         ["Speed up tests", "Run doc tests only", "Enable coverage"],
         "Parallel by default; serialize to isolate.", "Serialize tests.", 3),
        ("Property-based testing (proptest) checks…",
         "Invariants over many generated inputs, shrinking failures",
         ["One example only", "Performance", "UI snapshots"],
         "Generators explore edge cases beyond hand-written examples.",
         "Generated inputs.", 3),
        ("Snapshot testing (insta) compares output to…",
         "Stored snapshot files reviewed on change",
         ["Random data", "Previous run memory", "Coverage"],
         "Accept/reject snapshot diffs explicitly.", "Stored snapshots.", 3),
        ("Doc test with ```compile_fail verifies…",
         "The example intentionally does not compile",
         ["It panics", "It is skipped", "It runs twice"],
         "For documenting API misuse prevention.", "Expected compile failure.", 3),
        ("Test helpers shared across integration tests go in…",
         "tests/common/mod.rs (not run as its own test crate)",
         ["src/lib.rs pub", "Cargo.toml", "examples/"],
         "common/mod.rs avoids being treated as a test file.",
         "Shared test helpers.", 3),
        ("#[should_panic(expected = \"...\")] checks…",
         "Panic message contains the substring",
         ["Exact equality only", "Error type", "Exit code"],
         "Substring match on the panic payload.", "Message substring.", 3),
        ("Arrange-Act-Assert structure improves…",
         "Test readability: setup, exercise, verify phases",
         ["Compile speed", "Coverage automatically", "Parallelism"],
         "Clear phases make failures diagnosable.", "Readable phases.", 3),
    ])
    li, l = 15, L[15]
    for i, (code, correct, distractors, expl) in enumerate([
        ("use std::borrow::Cow;\n"
         "fn label<'a>(s: &'a str) -> Cow<'a, str> {\n"
         "    if s.is_empty() {\n        Cow::Owned(String::from(\"none\"))\n"
         "    } else {\n        Cow::Borrowed(s)\n    }\n}\n"
         "fn main() {\n    println!(\"{}\", label(\"\"));\n}",
         "none", ["", "compile error", "Borrowed"],
         "Cow avoids allocation when borrowing suffices, owns when needed."),
        ("use std::collections::HashMap;\n"
         "fn main() {\n"
         "    let mut counts: HashMap<&str, u32> = HashMap::new();\n"
         "    for w in [\"a\", \"b\", \"a\"] {\n"
         "        *counts.entry(w).or_insert(0) += 1;\n    }\n"
         "    println!(\"{}\", counts[\"a\"]);\n}",
         "2", ["1", "3", "compile error"],
         "Entry API counts in one hash lookup per word."),
        ("fn main() {\n"
         "    let v = vec![1, 2, 3];\n"
         "    let total: i32 = v.iter().cloned().sum();\n"
         "    println!(\"{total} {}\", v.len());\n}",
         "6 3", ["6 0", "compile error", "3 3"],
         "iter() borrows, so v remains usable after summing."),
        ("fn main() {\n"
         "    let mut s = String::with_capacity(64);\n"
         "    s.push_str(\"hot\");\n"
         "    println!(\"{} {}\", s.len(), s.capacity() >= 64);\n}",
         "3 true", ["64 true", "3 false", "0 true"],
         "with_capacity reserves at least the requested bytes."),
    ]):
        O(l, "perf-api", code, correct, distractors, expl,
          "Trace the API.", diff(li, i))
    bank.facts(l, "perf-facts2", [
        ("[profile.release] panic = \"abort\" trades…",
         "Smaller binary/no unwinding for abort-on-panic behavior",
         ["Faster tests", "More debug info", "Safer panics"],
         "Abort skips stack unwinding machinery.", "Abort vs unwind.", 3),
        ("codegen-units = 1 in release profile…",
         "Better optimization, slower compile",
         ["Faster compile, same speed", "Parallel tests", "Smaller source"],
         "Single unit enables cross-function optimization.", "Optimize vs compile time.", 3),
        ("opt-level = \"z\" optimizes for…",
         "Binary size over speed",
         ["Maximum speed", "Debug info", "Compile time"],
         "Size-focused optimization level.", "Size optimization.", 3),
        ("target-cpu=native via RUSTFLAGS…",
         "Uses host CPU features; binary may not run on older CPUs",
         ["Portable everywhere", "Only affects tests", "Disables SIMD"],
         "Portability trade-off for speed.", "Host-specific code.", 3),
        ("strip = true in profile…",
         "Removes symbols, shrinking the binary",
         ["Removes code", "Disables panics", "Speeds compile"],
         "Smaller artifacts, harder debugging.", "Strip symbols.", 3),
        ("Criterion benchmarks differ from #[bench] by…",
         "Statistical analysis on stable Rust",
         ["Nightly only", "No warmup", "Single run"],
         "Criterion is the stable benchmarking standard.", "Statistical benches.", 3),
        ("Cow<'a, str> helps by…",
         "Borrowing when possible, allocating only when modification needed",
         ["Always cloning", "Thread safety", "Sorting"],
         "Clone-on-write avoids needless allocation.", "Borrow or own.", 3),
        ("Small-string / small-vec optimizations avoid…",
         "Heap allocation for tiny collections (inline storage)",
         ["Bounds checks", "Borrow checking", "Hashing"],
         "Inline capacity trades stack size for fewer allocations.",
         "Inline storage.", 3),
    ])

    # Scenario MC families (2 per lesson) for type balance.
    MC = [
      [("{name} prints a value with its Debug form. Placeholder?",
        "{:?}", ["{}", "{#}", "{!d}"],
        "Debug uses {:?}.", "Question mark for Debug."),
       ("Building a String message without printing?",
        "format!(...)", ["println!(...)", "print!(...)", "eprintln!(...)"],
        "format! returns a String.", "format! returns."),
       ("Printing an error message to stderr?",
        "eprintln!(...)", ["println!(...)", "dbg!(...) only", "format!(...)"],
        "eprintln! targets stderr.", "e for error."),
       ("Literal braces in output need…?",
        "Doubled braces {{ }}", ["Backslash escapes", "Single quotes", "Raw strings only"],
        "Doubling escapes braces.", "Double to print.")],
      [("{name}'s counter must change over time. Declaration?",
        "let mut count = 0;", ["let count = 0;", "const count: i32 = 0;", "static count = 0;"],
        "mut allows reassignment.", "mut to change."),
       ("Transforming a &str into its length reusing the name?",
        "Shadow: let s = s.len();", ["Mutate type with mut", "Cast with as", "Impossible"],
        "Shadowing can change type.", "Shadow to transform."),
       ("A compile-time maximum used everywhere?",
        "const MAX: u32 = 100;", ["let MAX = 100;", "static mut MAX", "let mut MAX"],
        "const for compile-time constants.", "const with type."),
       ("Unused variable warning for _temp: why silent?",
        "Leading underscore marks intentional non-use",
        ["It is deleted", "It becomes a constant", "Warnings are off"],
        "Underscore prefix silences.", "Underscore = unused OK.")],
      [("{name} needs growable text built in pieces. Type?",
        "String with push_str", ["&str with push_str", "char array", "String literal"],
        "Owned String grows.", "Owned and growable."),
       ("A function only reads text. Parameter type?",
        "&str", ["String", "&String always best", "Box<str>"],
        "&str is the flexible borrowed form.", "Borrow as &str."),
       ("Counting characters (not bytes) in a String?",
        "s.chars().count()", ["s.len()", "s.capacity()", "s.bytes().count()"],
        "chars() yields Unicode scalars.", "chars for characters."),
       ("Joining many pieces efficiently?",
        "Collect into String via format!/push_str or join on slices",
        ["Repeated + on &str", "String literals concat at runtime", "println! each"],
        "Owned building avoids quadratic copies.", "Build owned.")],
      [("Choosing a label based on a condition as a value?",
        "let label = if c { \"a\" } else { \"b\" };",
        ["Ternary c ? a : b", "match only", "if without else returning value"],
        "if expressions return values.", "if is the ternary."),
       ("Handling Some/None in one branch only?",
        "if let Some(x) = v { ... }", ["match with panic arm", "unwrap always", "if v { }"],
        "if let for single pattern.", "if let matches."),
       ("Exhaustive handling of an enum?",
        "match with all variants (or _)", ["if/else on discriminant ints", "unwrap", "Loop"],
        "match enforces exhaustiveness.", "match covers all."),
       ("Condition combining two bools both required?",
        "a && b", ["a & b for logic", "a and b", "a || b"],
        "&& is logical AND.", "Double ampersand.")],
      [("Iterating 1 through {n} inclusive?",
        "for i in 1..={n}", ["for i in 1..{n}", "for i in range({n})", "while i <= {n} only"],
        "..= includes the end.", "Inclusive range."),
       ("Index plus value while iterating?",
        ".iter().enumerate()", [".iter().zip()", "Manual counter only", ".index()"],
        "enumerate pairs index and item.", "enumerate for index."),
       ("Loop returning a computed value?",
        "loop {{ ... break value; }}", ["for with return value", "while returning", "match loop"],
        "loop is an expression.", "loop returns."),
       ("Skipping even numbers in a loop?",
        "if i % 2 == 0 {{ continue; }}", ["break", "return", "panic"],
        "continue skips iteration.", "continue skips.")],
      [("Function returning nothing meaningful?",
        "No -> annotation (returns ())", ["-> void", "-> None", "-> bool always"],
        "Unit is the default return.", "Unit by default."),
       ("Callback parameter that captures environment?",
        "Generic F: Fn(i32) -> i32", ["fn pointer only", "String name", "Macro"],
        "Fn trait accepts closures.", "Fn bound."),
       ("Last expression accidentally returns () due to…?",
        "A trailing semicolon", ["Missing mut", "Wrong name case", "Too many parameters"],
        "Semicolon makes it a statement.", "Drop semicolon."),
       ("Multiple return values idiomatically?",
        "Return a tuple or struct", ["Out parameters", "Globals", "Panic with values"],
        "Tuples/structs bundle results.", "Tuple return.")],
      [("Growable list of scores for {name}?",
        "Vec<i32> with push", ["[i32; 3] fixed", "HashMap", "String"],
        "Vec grows dynamically.", "Vec for growable."),
       ("Safe access that may miss?",
        "v.get(i) returning Option", ["v[i] always", "v.first() only", "Index with -1"],
        "get returns Option.", "get is safe."),
       ("Removing and getting the last element?",
        "v.pop() -> Option<T>", ["v.remove_last()", "v[-1]", "v.clear()"],
        "pop returns Option.", "pop gives Option."),
       ("Preallocating for {n} known items?",
        "Vec::with_capacity({n})", ["vec![0; {n}] then push", "Vec::new() and hope", "Box::new"],
        "Reserve capacity up front.", "with_capacity.")],
      [("{name} passes a String to a function and needs it after. Options?",
        "Borrow &String/&str, or clone, or return ownership",
        ["Move and reuse anyway", "Make it mut", "Use unsafe"],
        "Borrowing avoids moving.", "Borrow or clone."),
       ("Two mutable references at once?",
        "Not allowed; restructure scopes", ["Allowed if careful", "Allowed with mut", "Allowed in release"],
        "Exclusive mutable access.", "One &mut only."),
       ("Cheap Copy types include…?",
        "i32, bool, char, f64", ["String, Vec", "HashMap", "Box<T>"],
        "Stack scalars are Copy.", "Scalars copy."),
       ("Reference outliving its data?",
        "Borrow checker rejects it at compile time",
        ["Runtime panic", "Null reference", "Garbage collected"],
        "Lifetimes prevent dangling refs.", "Compile-time check.")],
      [("Modeling states with different data per state?",
        "Enum with payload variants", ["Struct with Option fields everywhere", "Integer codes", "Trait objects only"],
        "Enums model variants precisely.", "Enum variants."),
       ("Shared behavior across types?",
        "Trait + impl blocks", ["Inheritance", "Copy-paste methods", "Macros only"],
        "Traits define behavior.", "Trait for behavior."),
       ("Constructor-like creation for a struct?",
        "Associated fn new() in impl", ["Special constructor keyword", "Default trait only", "Macro"],
        "new() is a convention.", "Associated new()."),
       ("Absence of a value without null?",
        "Option<T>", ["Null pointer", "Sentinel -1", "Empty String always"],
        "Option models absence.", "Option, not null.")],
      [("Counting occurrences by key?",
        "HashMap entry API: *map.entry(k).or_insert(0) += 1",
        ["Vec of pairs searched linearly always", "BTreeMap only", "Sorting strings"],
        "Entry API counts in one lookup.", "Entry counting."),
       ("Transforming every element into a new Vec?",
        "iter().map(...).collect()", ["for loop only way", "filter().collect()", "sort()"],
        "map + collect transforms.", "Map then collect."),
       ("Keeping only matching elements?",
        "filter(predicate)", ["map(predicate)", "fold only", "zip"],
        "filter selects.", "filter keeps matches."),
       ("Sorted key iteration needed?",
        "BTreeMap", ["HashMap", "Vec of tuples unsorted", "HashSet"],
        "BTreeMap keeps keys sorted.", "BTree sorts keys.")],
      [("Propagating an error concisely?",
        "The ? operator in a Result-returning fn", ["unwrap everywhere", "panic!", "match with todo!()"],
        "? propagates with conversion.", "? propagates."),
       ("Default value when parsing fails?",
        "unwrap_or(default)", ["unwrap()", "expect()", "panic"],
        "unwrap_or supplies fallback.", "Fallback default."),
       ("Converting error types between layers?",
        "impl From<E1> for E2 enabling ?", ["String comparison", "Box::leak", "unsafe transmute"],
        "From powers ? conversion.", "From converts."),
       ("Expected failure in library code?",
        "Return Result<T, E>", ["Panic", "process::exit", "Print and continue"],
        "Result for expected failures.", "Return Result.")],
      [("Sharing mutable state across threads?",
        "Arc<Mutex<T>>", ["Rc<RefCell<T>>", "Plain &mut", "static mut"],
        "Arc+Mutex is thread-safe.", "Arc plus Mutex."),
       ("Sending results from workers?",
        "mpsc channel", ["Shared Vec no locks", "Global variable", "Files"],
        "Channels move ownership.", "Channel results."),
       ("Waiting for a thread's value?",
        "handle.join()", ["Sleep then read", "Detach and hope", "Poll a bool"],
        "join collects result.", "Join waits."),
       ("Borrowing data in spawned threads?",
        "std::thread::scope", ["thread::spawn with references", "unsafe pointers", "Leak the data"],
        "Scoped threads may borrow.", "Scope borrows.")],
      [("Hiding implementation details in a module?",
        "Keep items private (no pub)", ["Prefix with _", "Put in tests/", "Use macros"],
        "Private by default.", "No pub = private."),
       ("Public API facade re-export?",
        "pub use inner::Type;", ["use inner::*;", "mod public;", "extern crate"],
        "pub use re-exports.", "Re-export facade."),
       ("Crate-internal visibility?",
        "pub(crate)", ["pub", "pub(super)", "private"],
        "pub(crate) scopes to crate.", "Crate-visible."),
       ("Declaring a file module?",
        "mod foo; loads foo.rs", ["use foo;", "import foo;", "include! only"],
        "mod builds the tree.", "mod declares.")],
      [("Generic function needing Display?",
        "fn f<T: Display>(x: T)", ["fn f<T>(x: T) using {{}}", "fn f(x: Display)", "Macros"],
        "Trait bounds grant capabilities.", "Bound the generic."),
       ("Runtime polymorphism over shapes?",
        "Box<dyn Shape>", ["Generics only", "Enum always", "Function pointers only"],
        "Trait objects dispatch dynamically.", "dyn dispatch."),
       ("Default trait behavior overridden optionally?",
        "Default methods in trait definition", ["Inheritance", "Copy-paste", "Macros"],
        "Defaults can be overridden.", "Default methods."),
       ("Equality derivation for a struct?",
        "#[derive(PartialEq)]", ["Manual always", "#[derive(Eq)] alone for floats", "impl Display"],
        "Derive generates PartialEq.", "Derive equality.")],
      [("Unit tests accessing private helpers?",
        "#[cfg(test)] mod tests in same file", ["tests/ directory", "examples/", "benches/"],
        "Unit tests see privates.", "Beside the code."),
       ("Testing that code panics?",
        "#[should_panic]", ["assert!(false)", "#[ignore]", "catch_unwind only"],
        "should_panic expects panic.", "Expect panic."),
       ("Running a single test?",
        "cargo test name_filter", ["cargo test --only", "rustc --test", "cargo run test"],
        "Name filter argument.", "Filter by name."),
       ("Flaky parallel tests sharing state?",
        "Isolate state or serialize with --test-threads=1",
        ["Longer sleeps", "Retry loop", "Delete tests"],
        "Parallelism exposes sharing.", "Isolate state.")],
      [("Optimized production binary?",
        "cargo build --release", ["cargo build", "cargo run", "rustc -O manually always"],
        "Release profile optimizes.", "Release build."),
       ("Hot loop cloning Strings to read them?",
        "Borrow &str instead", ["Clone earlier", "Box them", "Disable borrow checker"],
        "Borrowing avoids copies.", "Borrow, don't clone."),
       ("Vec growth reallocations dominating?",
        "with_capacity preallocation", ["LinkedList", "More threads", "unsafe set_len"],
        "Reserve capacity.", "Preallocate."),
       ("Proving an optimization helped?",
        "Benchmark before/after (criterion)", ["Eyeball one run", "Check binary size", "Trust intuition"],
        "Measure both sides.", "Benchmark proof.")],
    ]
    for li2, stems in enumerate(MC):
        l2 = L[li2]
        for fam_i in range(3):
            for i in range(12):
                stem, correct, distractors, expl, hint = stems[(i + fam_i) % 4]
                text = stem.format(name=NAMES[(i * 5 + li2 + fam_i * 3) % 12],
                                   n=(i + 2) * (li2 + 3) + fam_i)
                M(l2, "scenario-mc-%d" % fam_i, text, correct, distractors,
                  expl, hint, diff(li2, i))

    _late_diversity(bank, L)

    # Merge related output families into topic clusters (interleaved so
    # selection keeps every subtopic) for a balanced type mix.
    MERGE = {
        "println-basic": "println-forms", "println-placeholder": "println-forms",
        "println-captured": "println-forms", "println-expr": "println-values",
        "println-positional": "println-values",
        "print-vs-println": "println-values",
        "println-debug-vec": "println-formats",
        "println-float-fmt": "println-formats",
        "let-arith": "let-values", "let-mut": "let-values",
        "int-div-mod": "let-values", "shadowing": "shadowing",
        "shadow-type-change": "shadowing",
        "let-type-annotation": "binding-forms", "const-use": "binding-forms",
        "tuple-destructure": "binding-forms",
        "string-from": "string-building", "string-push-str": "string-building",
        "string-concat-plus": "string-building",
        "string-len": "string-views", "str-slice": "string-views",
        "string-trim-replace": "string-views",
        "format-macro": "string-format-methods",
        "string-methods": "string-format-methods",
        "if-elseif": "if-branches", "nested-if": "if-branches",
        "if-expression": "if-expression", "if-and": "bool-logic",
        "if-or-not": "bool-logic", "if-let-option": "match-forms",
        "match-basic": "match-forms",
        "range-inclusive": "ranges", "range-exclusive": "ranges",
        "range-sum": "ranges", "for-array": "for-iteration",
        "enumerate-loop": "for-iteration", "while-loop": "while-and-loop",
        "loop-break-value": "while-and-loop", "rev-step": "iterator-control",
        "continue-loop": "iterator-control",
        "fn-basic": "fn-returns", "fn-early-return": "fn-returns",
        "fn-tuple-return": "fn-returns", "fn-recursion": "fn-advanced",
        "fn-closure": "fn-advanced", "fn-expression-block": "fn-expressions",
        "vec-index": "vec-access", "vec-get": "vec-access",
        "vec-slice": "vec-access", "vec-push-len": "vec-mutate",
        "vec-pop": "vec-mutate", "vec-insert-remove": "vec-mutate",
        "vec-sum-iter": "vec-ops", "vec-contains-sort": "vec-ops",
        "vec-strings": "vec-ops",
        "move-string": "ownership-move", "clone-string": "ownership-move",
        "ownership-fn-return": "ownership-move",
        "borrow-read": "borrowing", "mut-borrow": "borrowing",
        "slice-borrow": "borrowing", "copy-int": "copy-and-scope",
        "scope-drop": "copy-and-scope",
        "struct-fields": "structs", "struct-method": "structs",
        "struct-update": "structs", "enum-match": "enums",
        "enum-with-data": "enums", "option-match": "enums",
        "hashmap-get": "hashmap", "hashmap-entry": "hashmap",
        "iter-map-collect": "iter-transform", "iter-filter": "iter-transform",
        "iter-chain-zip": "iter-combine", "iter-any-all-count": "iter-combine",
        "result-parse-ok": "result-flow", "question-mark": "result-flow",
        "result-match": "result-flow", "unwrap-or": "unwrap-family",
        "expect-msg": "unwrap-family",
        "thread-join": "threads", "move-closure-thread": "threads",
        "scoped-threads": "threads",
        "trait-impl": "traits", "default-method": "traits",
        "dyn-trait": "traits", "generic-fn": "generics-closures",
        "closure-traits": "generics-closures",
    }
    counters = {}
    for q in bank.pool:
        key = (q["lessonId"], q["_family"])
        q["_idx"] = counters.get(key, 0)
        counters[key] = q["_idx"] + 1
        q["_cluster"] = MERGE.get(q["_family"], q["_family"])
    bank.pool.sort(key=lambda q: (q["lessonId"], q["_cluster"],
                                  q["_idx"], q["_family"]))
    for q in bank.pool:
        q["_family"] = q.pop("_cluster")
        q.pop("_idx")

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

    # ---- L14 traits & generics ----
    out(13, "trait-impl-output2", [
        ("A custom trait is implemented for a struct. What is "
         "printed?",
         "trait Summary { fn summary(&self) -> String; }\n"
         "struct Article { title: String }\n"
         "impl Summary for Article {\n"
         "    fn summary(&self) -> String {\n"
         "        format!(\"Read: {}\", self.title)\n    }\n}\n"
         "fn main() {\n"
         "    let a = Article { title: String::from(\"Rust\") };\n"
         "    println!(\"{}\", a.summary());\n}",
         "Read: Rust", ["Rust", "Article", "compile error"],
         "The impl provides summary for Article, so the method "
         "call resolves to that implementation.",
         "impl Trait for Type."),
        ("A default trait method is overridden by one type. What is "
         "printed?",
         "trait Greet {\n"
         "    fn hello(&self) -> &'static str { \"hello\" }\n}\n"
         "struct Formal;\nimpl Greet for Formal {\n"
         "    fn hello(&self) -> &'static str { \"good day\" }\n}\n"
         "fn main() { println!(\"{}\", Formal.hello()); }",
         "good day", ["hello", "compile error", "Formal"],
         "Overriding replaces the default body for Formal; types "
         "that do not override keep \"hello\".",
         "Override beats default."),
        ("Display is implemented so {} formatting works. What is "
         "printed?",
         "use std::fmt;\nstruct Temp(i32);\n"
         "impl fmt::Display for Temp {\n"
         "    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {\n"
         "        write!(f, \"{}C\", self.0)\n    }\n}\n"
         "fn main() { println!(\"{}\", Temp(21)); }",
         "21C", ["Temp(21)", "21", "compile error"],
         "Implementing Display defines the {} representation; "
         "Debug ({:?}) would need its own derive/impl.",
         "Display powers {}."),
        ("Implementing From gives Into for free. What is printed?",
         "struct Celsius(f64);\nstruct Fahrenheit(f64);\n"
         "impl From<Celsius> for Fahrenheit {\n"
         "    fn from(c: Celsius) -> Self {\n"
         "        Fahrenheit(c.0 * 1.8 + 32.0)\n    }\n}\n"
         "fn main() {\n"
         "    let f: Fahrenheit = Celsius(100.0).into();\n"
         "    println!(\"{}\", f.0);\n}",
         "212", ["100", "180", "compile error"],
         "The blanket Into impl in std converts via your From: "
         "100C is 212F, printed without a decimal point.",
         "From implies Into."),
    ])
    out(13, "generic-bounds-output", [
        ("A generic largest function needs ordering and copying. "
         "What is printed?",
         "fn largest<T: PartialOrd + Copy>(list: &[T]) -> T {\n"
         "    let mut max = list[0];\n"
         "    for &item in list {\n"
         "        if item > max { max = item; }\n    }\n    max\n}\n"
         "fn main() {\n"
         "    println!(\"{}\", largest(&[3, 9, 4]));\n}",
         "9", ["3", "4", "compile error"],
         "PartialOrd enables > and Copy lets values move out of "
         "the slice; the maximum is 9.",
         "Bounds grant operations."),
        ("A generic swap works for any pair of types. What is "
         "printed?",
         "fn swap<A, B>(pair: (A, B)) -> (B, A) { (pair.1, pair.0) }\n"
         "fn main() {\n"
         "    let swapped = swap((1, \"one\"));\n"
         "    println!(\"{} {}\", swapped.0, swapped.1);\n}",
         "one 1", ["1 one", "compile error", "one one"],
         "Two type parameters let the tuple elements trade places "
         "with their types tracked statically.",
         "Type params track positions."),
        ("Generic contains needs equality. What is printed?",
         "fn contains<T: PartialEq>(list: &[T], target: &T) -> bool {\n"
         "    list.iter().any(|item| item == target)\n}\n"
         "fn main() {\n"
         "    println!(\"{}\", contains(&[\"a\", \"b\"], &\"b\"));\n}",
         "true", ["false", "compile error", "b"],
         "PartialEq is the bound that makes == available inside "
         "the generic function.",
         "PartialEq enables ==."),
        ("A generic duplicate clones its argument. What is printed?",
         "fn duplicated<T: Clone>(value: &T) -> (T, T) {\n"
         "    (value.clone(), value.clone())\n}\n"
         "fn main() {\n"
         "    let pair = duplicated(&String::from(\"go\"));\n"
         "    println!(\"{} {}\", pair.0, pair.1);\n}",
         "go go", ["go", "compile error", "panic"],
         "The Clone bound permits making two owned copies from a "
         "borrowed value.",
         "Clone bound, owned copies."),
    ])
    out(13, "iterator-trait-output", [
        ("Iterator adapters chain without intermediate vectors. "
         "What is printed?",
         "fn main() {\n"
         "    let total: i32 = (1..=5)\n"
         "        .filter(|n| n % 2 == 0)\n"
         "        .map(|n| n * 10)\n        .sum();\n"
         "    println!(\"{}\", total);\n}",
         "60", ["150", "6", "compile error"],
         "Evens 2 and 4 map to 20 and 40; sum consumes the lazy "
         "iterator chain in one pass.",
         "Adapters are lazy until consumed."),
        ("fold accumulates with an explicit starting value. What "
         "is printed?",
         "fn main() {\n"
         "    let product = [2, 3, 4].iter().fold(1, |acc, n| "
         "acc * n);\n    println!(\"{}\", product);\n}",
         "24", ["9", "12", "compile error"],
         "fold threads the accumulator: 1*2*3*4 = 24.",
         "fold threads the accumulator."),
        ("zip pairs two iterators element by element. What is "
         "printed?",
         "fn main() {\n"
         "    let pairs: Vec<_> = [1, 2].iter()\n"
         "        .zip([\"a\", \"b\"].iter())\n"
         "        .map(|(n, s)| format!(\"{}{}\", n, s))\n"
         "        .collect();\n    println!(\"{:?}\", pairs);\n}",
         '["1a", "2b"]', ['["a1", "b2"]', '["1a"]', "compile error"],
         "zip stops at the shorter iterator and pairs in order; "
         "collect builds the Vec printed with Debug.",
         "zip pairs in order."),
        ("partition splits into two collections by predicate. What "
         "is printed?",
         "fn main() {\n"
         "    let (even, odd): (Vec<_>, Vec<_>) = (1..=4)\n"
         "        .partition(|n| n % 2 == 0);\n"
         "    println!(\"{:?} {:?}\", even, odd);\n}",
         "[2, 4] [1, 3]", ["[1, 3] [2, 4]", "[2, 4]", "compile error"],
         "partition returns (matching, non-matching) in one pass "
         "over the iterator.",
         "Matching first, rest second."),
    ])
    out(13, "smart-pointer-output", [
        ("Box dereferences to the heap value. What is printed?",
         "fn main() {\n    let boxed = Box::new(42);\n"
         "    println!(\"{}\", *boxed + 1);\n}",
         "43", ["42", "compile error", "panic"],
         "Box<T> owns a heap allocation; *boxed reads the i32 so "
         "arithmetic works as usual.",
         "Deref the Box."),
        ("Rc tracks how many owners exist. What is printed?",
         "use std::rc::Rc;\nfn main() {\n"
         "    let a = Rc::new(String::from(\"shared\"));\n"
         "    let b = Rc::clone(&a);\n"
         "    println!(\"{} {}\", Rc::strong_count(&a), b);\n}",
         "2 shared", ["1 shared", "2", "compile error"],
         "Rc::clone bumps the reference count without copying the "
         "String; both owners see the same data.",
         "Clone the Rc, not the data."),
        ("RefCell allows mutation through a shared reference. What "
         "is printed?",
         "use std::cell::RefCell;\nfn main() {\n"
         "    let counter = RefCell::new(0);\n"
         "    *counter.borrow_mut() += 5;\n"
         "    println!(\"{}\", counter.borrow());\n}",
         "5", ["0", "compile error", "panic"],
         "Interior mutability checks borrow rules at runtime "
         "instead of compile time.",
         "borrow_mut to write."),
        ("Cow avoids copying when the data is already fine. What "
         "is printed?",
         "use std::borrow::Cow;\n"
         "fn label<'a>(name: &'a str) -> Cow<'a, str> {\n"
         "    if name.is_empty() {\n"
         "        Cow::Owned(String::from(\"unknown\"))\n"
         "    } else {\n        Cow::Borrowed(name)\n    }\n}\n"
         "fn main() { println!(\"{}\", label(\"\")); }",
         "unknown", ["(empty)", "compile error", "panic"],
         "Cow is Borrowed when no change is needed and Owned when "
         "a new String must be allocated.",
         "Borrowed if possible, owned if needed."),
    ])
    bug(13, "fix-trait-bugs2", [
        ("This impl violates the orphan rule. Why, and what is the "
         "fix?",
         "impl std::fmt::Display for Vec<i32> {\n"
         "    fn fmt(&self, f: &mut std::fmt::Formatter)\n"
         "        -> std::fmt::Result { write!(f, \"list\") }\n}",
         "Both trait and type are foreign; wrap Vec in a local "
         "newtype and impl Display for that",
         ["Add #[allow(orphan)] to silence it",
          "Make the impl pub",
          "Move it into a submodule"],
         "Coherence requires the trait or the type to be local; a "
         "newtype wrapper is the standard workaround.",
         "Newtype for foreign types."),
        ("The generic function cannot print its argument. Fix?",
         "fn show<T>(value: T) {\n"
         "    println!(\"{:?}\", value);\n}",
         "Add the bound: fn show<T: std::fmt::Debug>(value: T)",
         ["Cast value to String inside",
          "Use println! without placeholders",
          "Make T a concrete i32"],
         "Operations inside a generic need trait bounds; Debug "
         "enables {:?} formatting.",
         "Bound grants the operation."),
        ("This trait cannot be used as dyn Trait. Why?",
         "trait Factory {\n"
         "    fn make<T>(&self) -> T;\n}\n"
         "let f: Box<dyn Factory> = todo!();",
         "Generic methods are not object-safe; remove the type "
         "parameter or use generics instead of dyn",
         ["Box is the wrong pointer; use Rc",
          "Traits need #[dyn] attribute",
          "make must return Self"],
         "Object safety forbids generic methods because the vtable "
         "cannot cover every T.",
         "Generic methods break dyn."),
        ("Two impls conflict for the same type. What is wrong?",
         "impl<T> Summary for T { /* blanket */ }\n"
         "impl Summary for Article { /* specific */ }",
         "The blanket impl already covers Article; Rust forbids "
         "overlapping impls, so choose one",
         ["Order the impls differently",
          "Add a where clause to Article",
          "Make Summary unsafe"],
         "Coherence guarantees one impl per type/trait pair; "
         "specialisation is not stable Rust.",
         "One impl per pair."),
    ])
    mc(13, "trait-choices2", [
        ("impl Trait in argument position versus a named generic "
         "parameter: impl Trait…",
         "Is sugar for an anonymous generic parameter, fine when "
         "the type is used once",
         ["Always uses dynamic dispatch",
          "Allows returning different types per branch",
          "Removes the need for bounds"],
         "Argument-position impl Trait is generic sugar; dyn Trait "
         "is the dynamic-dispatch form.",
         "impl Trait is static sugar."),
        ("An associated type is preferred over a generic parameter "
         "when…",
         "Each implementing type has exactly one natural choice "
         "(like Iterator::Item)",
         ["Callers must pick different types per call",
          "The trait has no methods",
          "You want runtime dispatch"],
         "Associated types are determined by the impl; generic "
         "parameters are chosen by the caller.",
         "One natural choice: associated."),
        ("trait Greet: Named means…",
         "Implementors of Greet must also implement Named "
         "(supertrait bound)",
         ["Greet inherits Named's fields",
          "Named is a module containing Greet",
          "Greet can only be implemented in Named's crate"],
         "Supertraits let Greet methods rely on Named's methods "
         "being available.",
         "Supertrait is a prerequisite."),
        ("Adding methods to a foreign type is done via…",
         "An extension trait defined locally and implemented for "
         "the foreign type",
         ["Reopening the type like Ruby",
          "A macro that edits std",
          "impl blocks in a build script"],
         "Local extension traits are the orphan-rule-compliant way "
         "to add behaviour.",
         "Extension trait pattern."),
    ])

    # ---- L15 testing with Cargo ----
    out(14, "assert-logic-output2", [
        ("Vector equality is asserted structurally. What is "
         "printed?",
         "fn main() {\n"
         "    let actual = vec![1, 2, 3];\n"
         "    println!(\"{}\", actual == vec![1, 2, 3]);\n}",
         "true", ["false", "compile error", "panic"],
         "assert_eq! on vectors compares contents and order, "
         "printing both sides on failure.",
         "Structural vector equality."),
        ("matches! checks a pattern without binding. What is "
         "printed?",
         "fn main() {\n"
         "    let value: Option<i32> = Some(7);\n"
         "    println!(\"{}\", matches!(value, Some(n) if n > 5));\n}",
         "true", ["false", "Some(7)", "compile error"],
         "assert!(matches!(...)) is the idiom for 'is this "
         "variant with this property' in tests.",
         "matches! for variant checks."),
        ("Float results are compared with a tolerance. What is "
         "printed?",
         "fn main() {\n"
         "    let got = 0.1 + 0.2;\n"
         "    println!(\"{}\", (got - 0.3).abs() < 1e-9);\n}",
         "true", ["false", "0.30000000000000004", "panic"],
         "Exact float equality is brittle; epsilon comparison "
         "expresses the real requirement.",
         "Epsilon, not equality."),
        ("assert_ne guards against a regression value. What is "
         "printed?",
         "fn main() {\n"
         "    let status = \"ready\";\n"
         "    println!(\"{}\", status != \"error\");\n}",
         "true", ["false", "ready", "compile error"],
         "assert_ne! fails if both sides are equal, useful when "
         "the exact value may vary but must not be the bad one.",
         "Not-equal assertions."),
    ])
    out(14, "test-fixture-output", [
        ("A builder helper assembles test data tersely. What is "
         "printed?",
         "struct User { name: String, admin: bool }\n"
         "fn a_user() -> User {\n"
         "    User { name: String::from(\"Mina\"), admin: false }\n"
         "}\nfn main() {\n"
         "    let mut user = a_user();\n    user.admin = true;\n"
         "    println!(\"{} {}\", user.name, user.admin);\n}",
         "Mina true", ["Mina false", "true Mina", "compile error"],
         "Fixture builders give sensible defaults so each test "
         "states only what makes it different.",
         "Defaults plus overrides."),
        ("A fake clock makes expiry deterministic. What is "
         "printed?",
         "struct FakeClock { now: u64 }\n"
         "impl FakeClock {\n"
         "    fn advance(&mut self, secs: u64) { self.now += secs; }\n"
         "}\nfn main() {\n"
         "    let mut clock = FakeClock { now: 100 };\n"
         "    clock.advance(30);\n"
         "    println!(\"{}\", clock.now);\n}",
         "130", ["100", "30", "compile error"],
         "Injecting time avoids real sleeps and flaky wall-clock "
         "assertions.",
         "Fake time advances manually."),
        ("An in-memory repository stands in for storage. What is "
         "printed?",
         "use std::collections::HashMap;\n"
         "fn main() {\n"
         "    let mut repo: HashMap<i32, &str> = HashMap::new();\n"
         "    repo.insert(7, \"Mina\");\n"
         "    println!(\"{}\", repo.get(&7).unwrap());\n}",
         "Mina", ["7", "None", "panic"],
         "HashMap-backed fakes exercise repository logic without "
         "disk or database fixtures.",
         "In-memory fake repository."),
        ("A path fixture is built portably. What is printed?",
         "use std::path::PathBuf;\nfn main() {\n"
         "    let path: PathBuf = [\"tests\", \"fixtures\", "
         "\"data.txt\"]\n        .iter().collect();\n"
         "    println!(\"{}\", path.file_name().unwrap()\n"
         "        .to_str().unwrap());\n}",
         "data.txt", ["tests", "fixtures", "compile error"],
         "PathBuf joins segments with the OS separator; tests "
         "should build paths this way, not string-concatenate.",
         "PathBuf joins portably."),
    ])
    out(14, "error-path-output", [
        ("A custom error enum is matched in the test. What is "
         "printed?",
         "#[derive(Debug)]\nenum LoadError { NotFound, Corrupt }\n"
         "fn load() -> Result<String, LoadError> {\n"
         "    Err(LoadError::NotFound)\n}\nfn main() {\n"
         "    println!(\"{}\", matches!(load(),\n"
         "        Err(LoadError::NotFound)));\n}",
         "true", ["false", "NotFound", "compile error"],
         "Matching the exact error variant beats asserting merely "
         "is_err() when the kind matters.",
         "Match the error variant."),
        ("unwrap_err extracts the failure for inspection. What is "
         "printed?",
         "fn main() {\n"
         "    let result: Result<i32, &str> = Err(\"bad input\");\n"
         "    println!(\"{}\", result.unwrap_err());\n}",
         "bad input", ["panic", "Err", "compile error"],
         "unwrap_err panics on Ok, so it also asserts the "
         "operation really failed.",
         "unwrap_err asserts failure."),
        ("Parsing failure is a value, not a panic. What is "
         "printed?",
         "fn main() {\n"
         "    let parsed: Result<i32, _> = \"abc\".parse();\n"
         "    println!(\"{}\", parsed.is_err());\n}",
         "true", ["false", "0", "panic"],
         "parse returns Result; tests assert is_err for invalid "
         "input instead of expecting a panic.",
         "Parse errors are values."),
        ("The ? operator propagates errors from a helper. What is "
         "printed?",
         "fn double(text: &str) -> Result<i32, "
         "std::num::ParseIntError> {\n"
         "    let n: i32 = text.parse()?;\n    Ok(n * 2)\n}\n"
         "fn main() {\n"
         "    println!(\"{:?}\", double(\"21\"));\n}",
         "Ok(42)", ["42", "Err(42)", "compile error"],
         "? unwraps Ok or returns the Err early; Debug prints the "
         "Result wrapper.",
         "? propagates, Debug shows wrapper."),
    ])
    out(14, "property-check-output", [
        ("Reversing twice is the identity (a property). What is "
         "printed?",
         "fn main() {\n"
         "    let data = vec![1, 2, 3];\n"
         "    let twice: Vec<_> = data.iter().rev().rev()\n"
         "        .cloned().collect();\n"
         "    println!(\"{}\", twice == data);\n}",
         "true", ["false", "[3, 2, 1]", "compile error"],
         "Property tests assert invariants like reverse∘reverse = "
         "identity over many generated inputs.",
         "Invariants over examples."),
        ("Sorting an already sorted list changes nothing. What is "
         "printed?",
         "fn main() {\n"
         "    let mut data = vec![3, 1, 2];\n    data.sort();\n"
         "    let once = data.clone();\n    data.sort();\n"
         "    println!(\"{}\", data == once);\n}",
         "true", ["false", "[3, 1, 2]", "compile error"],
         "Idempotence (sort∘sort = sort) is a classic property "
         "for proptest-style checks.",
         "Sorting is idempotent."),
        ("Encode/decode round-trips the original value. What is "
         "printed?",
         "fn main() {\n"
         "    let original = 42;\n"
         "    let encoded = original.to_string();\n"
         "    let decoded: i32 = encoded.parse().unwrap();\n"
         "    println!(\"{}\", decoded == original);\n}",
         "true", ["false", "42", "compile error"],
         "Round-trip properties catch asymmetric serialisation "
         "bugs that example tests miss.",
         "Round-trip must be identity."),
        ("Addition commutes for the sampled pairs. What is "
         "printed?",
         "fn main() {\n"
         "    let pairs = [(2, 3), (5, 7), (10, 1)];\n"
         "    let ok = pairs.iter().all(|(a, b)| a + b == b + a);\n"
         "    println!(\"{}\", ok);\n}",
         "true", ["false", "3", "compile error"],
         "all() checks the property across samples; property "
         "frameworks generate the samples for you.",
         "all() over samples."),
    ])
    bug(14, "fix-test-bugs2", [
        ("Tests share mutable static state and flake in parallel. "
         "Best fix?",
         "static mut COUNT: i32 = 0;\n#[test]\nfn a() { unsafe { "
         "COUNT += 1; } }\n#[test]\nfn b() { assert_eq!(unsafe { "
         "COUNT }, 0); }",
         "Give each test its own fixture; avoid shared statics "
         "(tests run in parallel by default)",
         ["Run with --test-threads=1 forever and keep the static",
          "Rename the tests so a runs after b",
          "Add sleeps between tests"],
         "Parallel test execution makes shared mutable state a "
         "race; isolation is the durable fix.",
         "Isolate test state."),
        ("unwrap in the test hides why setup failed. Better form?",
         "#[test]\nfn loads() {\n"
         "    let config = load_config().unwrap();\n"
         "    assert_eq!(config.port, 8080);\n}",
         "Return Result from the test and use ? so the error is "
         "reported, or expect(\"context\")",
         ["Ignore the Result with let _ =",
          "Panic with a fixed string",
          "Retry until it loads"],
         "Tests may return Result<(), E>; ? then reports the real "
         "error instead of a bare unwrap panic.",
         "? in tests reports errors."),
        ("should_panic passes for the wrong panic. Tighten it how?",
         "#[test]\n#[should_panic]\nfn rejects() {\n"
         "    parse(\"\"); // panics, but maybe from a bug elsewhere\n}",
         "Add expected = \"...\" matching the intended panic "
         "message",
         ["Remove the attribute and hope",
          "Catch the panic manually with no assertion",
          "Make parse return ()"],
         "expected substring ensures the panic is the one the "
         "test means to verify.",
         "Pin the panic message."),
        ("The assertion message gives no context on failure. "
         "Improve it:",
         "#[test]\nfn totals() {\n"
         "    assert!(total(&items) > 0);\n}",
         "assert!(total(&items) > 0, \"total was {}\", "
         "total(&items)) or assert_eq! with the expected value",
         ["Add a comment above the assert",
          "Print the total unconditionally",
          "Split into two asserts with no messages"],
         "Failure messages should show actual values so CI logs "
         "are diagnosable without rerunning.",
         "Messages carry actuals."),
    ])
    mc(14, "testing-toolbox-choices", [
        ("Snapshot testing of formatted output is provided by…",
         "insta, reviewing .snap changes before accepting",
         ["assert_eq! with a thousand-line string literal",
          "Printing and eyeballing in CI",
          "The compiler's --emit flag"],
         "insta stores snapshots beside tests and diffs them on "
         "change for review.",
         "insta snapshots output."),
        ("Generating hundreds of random inputs for invariants is "
         "done with…",
         "proptest (property-based testing with shrinking)",
         ["A loop over three hand-picked values",
          "cargo fuzz only for parsers",
          "Benchmarks"],
         "proptest generates cases and shrinks failures to minimal "
         "counterexamples.",
         "proptest generates and shrinks."),
        ("Mocking a trait dependency in unit tests is eased by…",
         "mockall's #[automock] generating a mock type",
         ["Editing the trait for tests",
          "Global mutable statics",
          "Sleeping until the real service responds"],
         "mockall generates expectation-based mocks from the "
         "trait definition.",
         "mockall generates mocks."),
        ("Measuring test coverage on stable Rust is typically "
         "done with…",
         "cargo llvm-cov using LLVM source-based coverage",
         ["Counting #[test] functions",
          "The release profile",
          "rustfmt --check"],
         "llvm-cov instruments via LLVM and reports line/region "
         "coverage for the test run.",
         "llvm-cov for coverage."),
    ])

    # ---- L16 performance & release builds ----
    out(15, "borrow-avoid-copy-output", [
        ("A function borrows a string slice instead of owning. "
         "What is printed?",
         "fn shout_len(text: &str) -> usize { text.len() }\n"
         "fn main() {\n"
         "    let owned = String::from(\"rust\");\n"
         "    println!(\"{}\", shout_len(&owned));\n}",
         "4", ["compile error", "rust", "panic"],
         "&String coerces to &str, so callers avoid cloning just "
         "to let a function read text.",
         "&str accepts &String."),
        ("Slice windows sum without allocating. What is printed?",
         "fn main() {\n"
         "    let data = [1, 2, 3, 4];\n"
         "    let sums: Vec<i32> = data.windows(2)\n"
         "        .map(|w| w[0] + w[1]).collect();\n"
         "    println!(\"{:?}\", sums);\n}",
         "[3, 5, 7]", ["[3, 7]", "[1, 2, 3, 4]", "compile error"],
         "windows borrows overlapping slices; only the result "
         "vector allocates.",
         "Windows borrow, results allocate."),
        ("A fixed-size array lives on the stack. What is printed?",
         "fn main() {\n"
         "    let buffer = [0u8; 4];\n"
         "    println!(\"{} {}\", buffer.len(), buffer[0]);\n}",
         "4 0", ["0 0", "compile error", "panic"],
         "Arrays avoid heap allocation when the size is known at "
         "compile time.",
         "Known size: stack array."),
        ("Passing a slice avoids copying the vector. What is "
         "printed?",
         "fn total(values: &[i32]) -> i32 { values.iter().sum() }\n"
         "fn main() {\n"
         "    let data = vec![10, 20, 12];\n"
         "    println!(\"{}\", total(&data));\n}",
         "42", ["compile error", "3", "panic"],
         "&[T] parameters accept Vec, arrays and slices without "
         "ownership transfer or copying.",
         "Borrow slices, don't move Vecs."),
    ])
    out(15, "iterator-perf-output", [
        ("Filter-map-sum runs in one pass, no collect. What is "
         "printed?",
         "fn main() {\n"
         "    let total: i32 = (1..=10)\n"
         "        .filter(|n| n % 3 == 0)\n"
         "        .map(|n| n * 2)\n        .sum();\n"
         "    println!(\"{}\", total);\n}",
         "36", ["18", "55", "compile error"],
         "Multiples of 3 (3,6,9) double to 6+12+18=36, computed "
         "lazily without intermediate vectors.",
         "One lazy pass."),
        ("find stops at the first match. How many checks run?",
         "use std::cell::Cell;\nfn main() {\n"
         "    let checks = Cell::new(0);\n"
         "    let found = (1..=100).find(|n| {\n"
         "        checks.set(checks.get() + 1);\n"
         "        *n == 4\n    });\n"
         "    println!(\"{:?} {}\", found, checks.get());\n}",
         "Some(4) 4", ["Some(4) 100", "4 4", "compile error"],
         "find short-circuits: only four elements are inspected, "
         "unlike collect-then-search.",
         "find exits early."),
        ("count consumes without building a collection. What is "
         "printed?",
         "fn main() {\n"
         "    let evens = (1..=20).filter(|n| n % 2 == 0).count();\n"
         "    println!(\"{}\", evens);\n}",
         "10", ["20", "11", "compile error"],
         "count tallies matches in place; collecting first would "
         "allocate a throwaway Vec.",
         "count without collect."),
        ("fold builds a string in a single buffer. What is "
         "printed?",
         "fn main() {\n"
         "    let joined = [\"a\", \"b\", \"c\"].iter()\n"
         "        .fold(String::new(), |mut acc, s| {\n"
         "            acc.push_str(s);\n            acc\n        });\n"
         "    println!(\"{}\", joined);\n}",
         "abc", ["cba", "a b c", "compile error"],
         "Reusing one String buffer avoids the quadratic copying "
         "of repeated format!/concat.",
         "One buffer, push_str."),
    ])
    out(15, "numeric-overflow-output", [
        ("checked_add reports overflow as None. What is printed?",
         "fn main() {\n"
         "    println!(\"{:?}\", 250u8.checked_add(10));\n}",
         "None", ["Some(4)", "260", "panic"],
         "Checked arithmetic returns Option, letting hot code "
         "handle overflow without panicking in debug or wrapping "
         "in release.",
         "checked_ returns Option."),
        ("saturating_add clamps at the maximum. What is printed?",
         "fn main() {\n"
         "    println!(\"{}\", 250u8.saturating_add(10));\n}",
         "255", ["4", "260", "panic"],
         "Saturating arithmetic pins to u8::MAX, useful for "
         "counters and audio-style clamping.",
         "Saturate at the limit."),
        ("wrapping_add wraps modulo 256 explicitly. What is "
         "printed?",
         "fn main() {\n"
         "    println!(\"{}\", 250u8.wrapping_add(10));\n}",
         "4", ["255", "260", "panic"],
         "Wrapping is defined behaviour when chosen explicitly, "
         "unlike accidental release-mode overflow.",
         "Explicit wrap modulo 2^8."),
        ("try_from rejects values that do not fit. What is "
         "printed?",
         "fn main() {\n"
         "    let small: Result<u8, _> = 300i32.try_into();\n"
         "    println!(\"{}\", small.is_err());\n}",
         "true", ["false", "44", "panic"],
         "Fallible conversions return Result instead of silently "
         "truncating with as casts.",
         "try_into checks the range."),
    ])
    out(15, "string-perf-output2", [
        ("push_str appends into existing capacity. What is "
         "printed?",
         "fn main() {\n"
         "    let mut s = String::with_capacity(16);\n"
         "    s.push_str(\"hello\");\n    s.push('!');\n"
         "    println!(\"{} {}\", s, s.len());\n}",
         "hello! 6", ["hello 5", "compile error", "panic"],
         "Pre-sized capacity avoids reallocations while building "
         "the string.",
         "Reserve, then push."),
        ("join builds one string from parts. What is printed?",
         "fn main() {\n"
         "    let parts = [\"usr\", \"local\", \"bin\"];\n"
         "    println!(\"{}\", parts.join(\"/\"));\n}",
         "usr/local/bin", ["usrlocalbin", "bin/local/usr",
          "compile error"],
         "join allocates once for the final string instead of "
         "concatenating stepwise.",
         "join allocates once."),
        ("Byte length and char count differ for accents. What is "
         "printed?",
         "fn main() {\n"
         "    let word = \"café\";\n"
         "    println!(\"{} {}\", word.len(), word.chars().count());\n}",
         "5 4", ["4 4", "4 5", "compile error"],
         "len() is bytes (é is two UTF-8 bytes); chars().count() "
         "walks scalar values — pick per need, it costs a scan.",
         "Bytes versus chars."),
        ("trim borrows a subslice without allocating. What is "
         "printed?",
         "fn main() {\n"
         "    let raw = \"  ready  \";\n"
         "    println!(\"[{}]\", raw.trim());\n}",
         "[ready]", ["[  ready  ]", "ready", "compile error"],
         "trim returns a &str view into the original, so no new "
         "String is allocated.",
         "trim returns a view."),
    ])
    bug(15, "fix-perf-bugs2", [
        ("An intermediate collect feeds a single iteration. Fix?",
         "let doubled: Vec<i32> = data.iter().map(|n| n * 2)"
         ".collect();\nfor value in &doubled { process(value); }",
         "Iterate the adapter directly without collecting: "
         "for value in data.iter().map(|n| n * 2)",
         ["Collect twice to be safe",
          "Clone data first",
          "Box the iterator"],
         "Collecting allocates a Vec that is immediately thrown "
         "away; lazy adapters stream instead.",
         "Skip the throwaway Vec."),
        ("format! inside a loop rebuilds the string each time. "
         "Fix?",
         "let mut out = String::new();\nfor row in rows {\n"
         "    out = format!(\"{}{}\\n\", out, row);\n}",
         "Append with push_str / write! into the same buffer "
         "(reserve capacity first)",
         ["Use format! with more arguments",
          "Clone out each iteration",
          "Make out a &'static str"],
         "Reassigning format! copies the accumulated text every "
         "iteration — quadratic behaviour.",
         "Append, don't rebuild."),
        ("A String is allocated just to compare with a literal. "
         "Fix?",
         "if name == String::from(\"admin\") { grant(); }",
         "Compare with the &str directly: if name == \"admin\"",
         ["Cache the String in a lazy static",
          "Compare lengths only",
          "Hash both sides"],
         "String == &str works via PartialEq impls; allocating "
         "for a comparison is pure waste.",
         "Compare against &str."),
        ("Bounds checks dominate a hot indexing loop. Idiomatic "
         "fix?",
         "for i in 0..data.len() {\n"
         "    total += data[i]; // checked every access\n}",
         "Iterate directly: for value in &data { total += value; } "
         "so the compiler elides checks",
         ["Wrap the loop in unsafe everywhere",
          "Clone data into a bigger Vec",
          "Index with get().unwrap() instead"],
         "Iterator loops let LLVM prove bounds once; manual "
         "indexing re-checks per element.",
         "Iterators elide bounds checks."),
    ])
    mc(15, "release-choices2", [
        ("overflow-checks = true in the release profile trades…",
         "A little speed for panics instead of silent wrapping on "
         "integer overflow",
         ["Binary size for startup time",
          "Safety for undefined behaviour",
          "Compile time for nothing"],
         "Release normally wraps on overflow; enabling checks "
         "makes overflow a loud failure in production too.",
         "Checks make overflow loud."),
        ("A custom global allocator (mimalloc/jemalloc) is chosen "
         "when…",
         "Profiling shows allocation contention or fragmentation "
         "in the default allocator",
         ["The binary must be smaller",
          "Code uses no heap at all",
          "Tests are slow to compile"],
         "Allocator swaps help allocation-heavy multithreaded "
         "workloads; measure before adopting.",
         "Profile allocations first."),
        ("panic = \"abort\" in release mainly…",
         "Shrinks the binary and removes unwinding, at the cost of "
         "catch_unwind and destructors on panic",
         ["Makes panics recoverable",
          "Speeds up all arithmetic",
          "Disables bounds checks"],
         "Abort trades unwind machinery for size; panics then "
         "terminate the process immediately.",
         "Abort: smaller, no unwind."),
        ("Incremental compilation should be off for release "
         "because…",
         "It can inhibit some optimisations and is meant for "
         "edit-compile cycles",
         ["It breaks the borrow checker",
          "Release binaries cannot be incremental by law",
          "It doubles binary size always"],
         "Incremental favours rebuild speed over peak code "
         "quality; release profiles disable it by default.",
         "Incremental is for dev cycles."),
    ])
