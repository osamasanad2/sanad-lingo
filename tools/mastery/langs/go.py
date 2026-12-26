"""Go mastery bank. Snippets are fragments (statements inside main, or a
func/type declaration followed by its use), matching the course examples.
Outputs are computed in Python from Go semantics; no Go runtime is used.
Cap-after-append-growth is never asserted (implementation detail)."""

COURSE_ID = "go"
PREFIX = "go"

NAMES = ["Mina", "Sara", "Ali", "Lina", "Omar", "Nora", "Karim", "Hana",
         "Yusuf", "Dana", "Rami", "Tara"]
WORDS = ["gopher", "channel", "slice", "module", "goroutine", "package",
         "interface", "struct", "pointer", "error", "context", "benchmark"]
ITEMS = ["apples", "books", "coins", "tickets", "pages", "points",
         "seats", "boxes", "cards", "steps", "files", "tasks"]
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

    # ---------------- L1 Printing with fmt ----------------
    li, l = 0, L[0]
    for i, (n, w) in enumerate(zip(NAMES, WORDS)):
        O(l, "println-string", 'fmt.Println("Hello, %s!")' % n,
          "Hello, %s!" % n,
          ['"Hello, %s!"' % n, "Hello,%s!" % n, "Hello, %s" % n],
          "Println writes the string contents (no quotes) plus a newline.",
          "Quotes delimit the string; they are not printed.", diff(li, i))
        O(l, "println-two-args", 'fmt.Println("%s", "%s")' % (n, w),
          "%s %s" % (n, w),
          ["%s%s" % (n, w), "%s, %s" % (n, w), "%s-%s" % (n, w)],
          "Println puts a space between operands and ends with a newline.",
          "Think about the separator Println inserts.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "println-ints", "fmt.Println(%d, %d)" % (a, b), "%d %d" % (a, b),
          ["%d%d" % (a, b), str(a + b), "%d, %d" % (a, b)],
          "Println separates its operands with a space; it does not add them.",
          "Two operands, one separator.", diff(li, i))
        O(l, "println-expr", "fmt.Println(%d + %d * %d)" % (a, b, b),
          str(a + b * b), nd(a + b * b),
          "Multiplication binds tighter than addition: %d + %d = %d."
          % (a, b * b, a + b * b),
          "Evaluate * before +.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [3, 7, 12, 5, 9, 14, 2, 8, 11, 6, 4, 10])):
        O(l, "print-vs-println",
          'fmt.Print("%s")\nfmt.Println(%d)' % (n, a), "%s%d" % (n, a),
          ["%s %d" % (n, a), "%s\n%d" % (n, a), "%d%s" % (a, n)],
          "Print adds no newline or trailing space, so the next output "
          "continues on the same line.",
          "Only Println ends the line.", diff(li, i))
        O(l, "println-concat", 'fmt.Println("%s" + " has " + "%d")' % (n, a)
          if False else 'fmt.Println("%s" + "!")' % n, n + "!",
          [n + " !", n, "!%s" % n],
          "The + operator concatenates strings before printing.",
          "Join the two string pieces first.", diff(li, i))
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "println-slice", "fmt.Println([]int{%d, %d, %d})" % (a, b, c),
          "[%d %d %d]" % (a, b, c),
          ["[%d, %d, %d]" % (a, b, c), "(%d %d %d)" % (a, b, c),
           "%d %d %d" % (a, b, c)],
          "A slice prints in brackets with space-separated elements, "
          "no commas.", "Go's default format uses spaces, not commas.",
          diff(li, i))
        M(l, "fmt-facts",
          "Which call prints %d, a space, then %d, then a newline?" % (a, b),
          "fmt.Println(%d, %d)" % (a, b),
          ["fmt.Print(%d, %d)" % (a, b), "fmt.Println(%d + %d)" % (a, b),
           "print(%d, %d)" % (a, b)],
          "Println separates operands with spaces and appends a newline; "
          "the builtin print is not the fmt way.",
          "You need both the separator and the newline.", diff(li, i))
    bank.facts(l, "fmt-facts2", [
        ("Which package provides Println?", "fmt", ["os", "strings", "log"],
         "Println lives in the fmt package and is imported as \"fmt\".",
         "Its name is short for format.", 1),
        ("What does fmt.Println() with no arguments print?",
         "Just a newline", ["Nothing at all", "nil", "A space"],
         "Println always appends a newline, even with no operands.",
         "The 'ln' part still happens.", 1),
        ("How does fmt.Print(1, 2) differ from fmt.Println(1, 2)?",
         "Print adds spaces between non-string operands but no newline",
         ["Print adds no spaces at all", "Print adds a newline only",
          "They are identical"],
         "Print inserts spaces only between operands when neither is a "
         "string, and never adds a newline.",
         "Print(1, 2) gives '1 2' with no line break.", 2),
        ("What does fmt.Print(\"a\", \"b\") output?", "ab",
         ["a b", "a\nb", "\"ab\""],
         "Print adds no space between two string operands.",
         "Spaces appear only between non-string operands.", 2),
        ("Which escape in a Go string literal means a newline?",
         "\\n", ["\\t", "\\r\\n only", "/n"],
         "\\n is the newline escape; \\t is a tab.",
         "n for newline.", 1),
        ("What does fmt.Println(true) print?", "true",
         ["True", "1", "TRUE"],
         "Go booleans print lowercase: true and false.",
         "Go is not Python here.", 1),
        ("What does fmt.Println(3.5) print?", "3.5",
         ["3.500000", "3", "%v"],
         "The default format for a float prints the shortest form, 3.5.",
         "No trailing zeros with %v-style formatting.", 2),
        ("Where does fmt.Println write by default?",
         "Standard output", ["Standard error", "A log file",
          "The return value only"],
         "Println writes to os.Stdout.",
         "fmt.Fprintln is the variant taking a writer.", 1),
        ("What must a file do before calling fmt.Println?",
         "import \"fmt\"", ["declare package fmt", "run go get fmt",
          "Nothing; it is a builtin"],
         "fmt is a standard-library package that must be imported.",
         "Standard library still needs an import.", 1),
        ("Which statement about unused imports is correct?",
         "An imported but unused package is a compile error",
         ["It is only a warning", "It is silently removed at runtime",
          "It panics when main starts"],
         "Go rejects unused imports at compile time to keep code clean.",
         "Go is strict about unused imports and variables.", 2),
    ])
    for i, (n, w) in enumerate(zip(NAMES, WORDS)):
        B(l, "fix-print",
          "This code fails to compile. Which change fixes it?",
          'fmt.Println("%s)' % n,
          'Add the closing quote: fmt.Println("%s")' % n,
          ["Replace Println with Print", "Remove the fmt. prefix",
           "Add a semicolon inside the string"],
          "The string literal is unterminated; it needs its closing quote.",
          "Count the quotes.", diff(li, i))
    bank.truths(l, "print-truths", [
        ("fmt.Println adds a newline after its operands.", True,
         "The ln suffix means a line break is appended.", "ln = line.", 1),
        ("fmt.Println(\"a\", \"b\") prints 'ab' with no space.", False,
         "Println always separates operands with spaces: 'a b'.",
         "Println differs from Print here.", 1),
        ("Go requires a semicolon at the end of every statement.", False,
         "Semicolons are inserted automatically; idiomatic Go omits them.",
         "The lexer inserts them for you.", 1),
        ("fmt.Println can take several operands of different types.", True,
         "It accepts variadic interface{} arguments of any type.",
         "Mixed types are fine.", 1),
        ("Printing a string with Println also prints its quotes.", False,
         "Only the contents are printed, not the delimiting quotes.",
         "Quotes are syntax, not data.", 1),
        ("fmt.Print and fmt.Println are the same function.", False,
         "Print omits the newline and only spaces non-string operands.",
         "The ln matters.", 2),
        ("An unused import still compiles in Go.", False,
         "Unused imports are compile errors in Go.",
         "Go keeps imports honest.", 2),
        ("fmt.Println(1, 2) prints '1 2'.", True,
         "Operands are space-separated, then a newline.",
         "Two numbers, one space.", 1),
        ("String concatenation with + inserts a space automatically.", False,
         "+ joins strings exactly; add spaces yourself.",
         "No automatic separator.", 2),
        ("fmt.Println writes to standard error by default.", False,
         "It writes to standard output; log/Fprintln target elsewhere.",
         "Stdout is the default.", 2),
    ])

    # ---------------- L2 Short variable declarations ----------------
    li, l = 1, L[1]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "declare-arith", "x := %d\ny := %d\nfmt.Println(x + y)" % (a, b),
          str(a + b), nd(a + b),
          "x + y = %d + %d = %d." % (a, b, a + b),
          "Substitute both values.", diff(li, i))
        O(l, "reassign", "x := %d\nx = x + %d\nfmt.Println(x)" % (a, b),
          str(a + b), nd(a + b),
          "= reassigns the existing variable: %d + %d = %d." % (a, b, a + b),
          "The second line updates x.", diff(li, i))
        O(l, "compound-assign", "x := %d\nx += %d\nx *= 2\nfmt.Println(x)"
          % (a, b), str((a + b) * 2), nd((a + b) * 2),
          "x becomes %d, then doubles to %d." % (a + b, (a + b) * 2),
          "Apply += then *= in order.", diff(li, i))
        O(l, "int-div-mod",
          "fmt.Println(%d / %d, %d %% %d)" % (a + b, b, a + b, b),
          "%d %d" % ((a + b) // b, (a + b) % b),
          ["%d %d" % ((a + b) // b + 1, (a + b) % b),
           "%s %d" % (round((a + b) / b, 2), (a + b) % b),
           "%d %d" % ((a + b) % b, (a + b) // b)],
          "Integer / truncates toward zero and % gives the remainder.",
          "Both operands are ints, so no fraction.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [4, 9, 15, 3, 8, 20, 6, 11, 2, 13, 7, 5])):
        O(l, "multi-assign",
          "name, score := \"%s\", %d\nfmt.Println(name, score)" % (n, a),
          "%s %d" % (n, a),
          ["%d %s" % (a, n), "%s%d" % (n, a), "%s, %d" % (n, a)],
          ":= can declare several variables at once, matched in order.",
          "Left side order matches right side order.", diff(li, i))
        O(l, "swap", "a, b := %d, %d\na, b = b, a\nfmt.Println(a, b)"
          % (a, a + 3), "%d %d" % (a + 3, a),
          ["%d %d" % (a, a + 3), "%d %d" % (a + 3, a + 3),
           "%d %d" % (a, a)],
          "Multiple assignment evaluates the right side first, so a and b "
          "swap without a temp variable.",
          "Both new values come from the old ones.", diff(li, i))
    for i, a in enumerate([0, 1, 5, 8, 13, 21, 3, 7, 10, 17, 4, 9]):
        O(l, "zero-values",
          "var n%d int\nvar s%d string\nvar ok%d bool\n"
          "fmt.Println(n%d, s%d == \"\", ok%d)" % (i, i, i, i, i, i),
          "0 true false",
          ["0 false true", "nil true false", "0 \"\" false"],
          "Zero values: int is 0, string is \"\", bool is false.",
          "var without a value gives the type's zero value.", diff(li, i))
        O(l, "shadow-block",
          "x := %d\nif true {\n    x := %d\n    fmt.Println(x)\n}\n"
          "fmt.Println(x)" % (a, a + 100), "%d\n%d" % (a + 100, a),
          ["%d\n%d" % (a + 100, a + 100), "%d\n%d" % (a, a),
           "%d" % (a + 100)],
          ":= inside the block declares a new x that shadows the outer one; "
          "the outer x is unchanged.",
          "Inner := creates a separate variable.", diff(li, i))
    bank.facts(l, "declare-facts", [
        ("What does x := 8 do?",
         "Declares x with inferred type int and value 8",
         ["Assigns to an existing x only", "Declares a constant",
          "Declares x as float64"],
         ":= declares and initializes, inferring the type from the value.",
         "Declare + assign in one step.", 1),
        ("Where can := be used?",
         "Only inside functions", ["At package level too",
          "Only in main", "Only for constants"],
         "Short declarations are function-local; package level needs var.",
         "Package scope requires var.", 2),
        ("What happens if a declared local variable is never used?",
         "Compile error", ["It becomes nil", "A runtime panic",
          "Nothing; it is fine"],
         "Go rejects declared-and-not-used local variables.",
         "Same strictness as unused imports.", 2),
        ("Which declares an int variable with value 0 explicitly?",
         "var n int", ["n := int", "int n", "n = 0"],
         "var n int declares n with the zero value 0.",
         "var name type, no initializer.", 1),
        ("What is the zero value of a string?", "\"\" (empty string)",
         ["nil", "\" \" (a space)", "undefined"],
         "Strings zero to the empty string, not nil.",
         "Only pointers/maps/slices/interfaces can be nil.", 1),
        ("What type does f := 2.5 infer?", "float64",
         ["float32", "int", "decimal"],
         "Untyped floating constants default to float64.",
         "Go's default float is 64-bit.", 2),
        ("What type does r := 'a' infer?", "rune (int32)",
         ["string", "byte", "char"],
         "A single-quoted character literal is a rune, alias for int32.",
         "Single quotes mean rune, double quotes mean string.", 2),
        ("In a, b := 1, 2 followed by a, c := 3, 4, what is a?",
         "3; := is allowed because c is new",
         ["Compile error always", "1; a is not updated",
          "It declares a second a in the same scope"],
         "Redeclaration with := is allowed when at least one variable on "
         "the left is new; existing ones are assigned.",
         "One new name is enough.", 3),
        ("Which is a constant declaration?", "const Pi = 3.14",
         ["var Pi = 3.14", "Pi := 3.14", "final Pi = 3.14"],
         "const declares a compile-time constant.",
         "const is the keyword.", 1),
        ("What does _ do in value, _ := f()?",
         "Discards the second return value",
         ["Declares a variable named _ you can read later",
          "Makes the call lazy", "Ignores errors at runtime only"],
         "The blank identifier discards a value and avoids unused errors.",
         "_ means 'I don't need this'.", 2),
    ])
    for i, a in enumerate([2, 5, 9, 14, 7, 11, 3, 18, 6, 10, 4, 8]):
        B(l, "fix-declare", "This code fails to compile. Which change fixes it?",
          "score := %d\nscore := %d\nfmt.Println(score)" % (a, a + 1),
          "Change the second := to =",
          ["Rename score in Println", "Remove fmt.Println",
           "Make score a constant"],
          ":= cannot redeclare score in the same scope with no new "
          "variables; plain = reassigns it.",
          "Declare once, assign after.", diff(li, i))
    bank.truths(l, "declare-truths", [
        (":= infers the variable's type from the initial value.", True,
         "Type inference is the point of short declarations.",
         "The value decides the type.", 1),
        ("x := 5 at package level (outside any function) compiles.", False,
         ":= is only allowed inside function bodies.",
         "Package level needs var.", 2),
        ("Go variables must be initialized when declared with var.", False,
         "var x int gives the zero value automatically.",
         "Zero values fill the gap.", 1),
        ("a, b = b, a swaps a and b without a temporary.", True,
         "The right side is evaluated before any assignment.",
         "Simultaneous assignment.", 2),
        ("An unused local variable is just a warning in Go.", False,
         "It is a compile error.",
         "Go is strict here.", 1),
        ("x += 3 means x = x + 3.", True,
         "Compound assignment combines operation and assignment.",
         "Shorthand for the long form.", 1),
        ("Integer division 7 / 2 in Go gives 3.5.", False,
         "Int division truncates: 7 / 2 is 3.",
         "Both ints, int result.", 1),
        ("7 % 2 in Go is 1.", True,
         "% is the remainder operator.",
         "7 = 3*2 + 1.", 1),
        ("Shadowing with := in an inner block changes the outer variable.",
         False,
         "The inner := creates a new variable; the outer is untouched.",
         "Same name, different variable.", 2),
        ("const values can be reassigned later like variables.", False,
         "Constants are fixed at compile time.",
         "const means constant.", 1),
    ])

    # ---------------- L3 Formatting strings ----------------
    li, l = 2, L[2]
    for i, (n, a) in enumerate(zip(NAMES, [5, 12, 3, 9, 17, 6, 21, 4, 10, 8, 15, 2])):
        O(l, "printf-verbs",
          'fmt.Printf("%%s scored %%d", "%s", %d)' % (n, a),
          "%s scored %d" % (n, a),
          ["%s scored %s" % (n, a), "%%s scored %%d", "%d scored %s" % (a, n)],
          "%s takes the string and %d the integer, in order.",
          "Verbs consume arguments left to right.", diff(li, i))
        O(l, "printf-newline",
          'fmt.Printf("Hi, %%s\\n", "%s")\nfmt.Println("done")' % n,
          "Hi, %s\ndone" % n,
          ["Hi, %s done" % n, "Hi, %sdone" % n, "done\nHi, %s" % n],
          "Printf adds no newline itself; the \\n in the format string does.",
          "Look for \\n in the format.", diff(li, i))
        O(l, "sprintf",
          'msg := fmt.Sprintf("%%s:%%d", "%s", %d)\nfmt.Println(msg)' % (n, a),
          "%s:%d" % (n, a),
          ["%s: %d" % (n, a), "msg", "%d:%s" % (a, n)],
          "Sprintf returns the formatted string instead of printing it.",
          "S = string result.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        price = a + b / 10.0
        O(l, "printf-float",
          'fmt.Printf("%%.2f", %.2f)' % price, "%.2f" % price,
          ["%.1f" % price, "%.4f" % price, str(int(price))],
          "%.2f prints exactly two digits after the decimal point.",
          "The .2 sets precision.", diff(li, i))
        O(l, "printf-width",
          'fmt.Printf("[%%5d]", %d)' % a, "[%5d]" % a,
          ["[%d]" % a, "[%-5d]" % a, "[%05d]" % a],
          "%5d right-aligns in a field of width 5, padding with spaces.",
          "Width pads on the left by default.", diff(li, i))
        O(l, "printf-zero-pad",
          'fmt.Printf("%%04d", %d)' % (a * 7), "%04d" % (a * 7),
          ["%4d" % (a * 7), "%d" % (a * 7), "%04d" % a],
          "%04d pads with leading zeros to width 4.",
          "The 0 flag means zero-padding.", diff(li, i))
    for i, (w, a) in enumerate(zip(WORDS, [65, 97, 48, 66, 98, 49, 67, 99, 50, 68, 100, 51])):
        O(l, "printf-verbs2",
          'fmt.Printf("%%q %%t %%x", "%s", true, %d)' % (w, a),
          '"%s" true %x' % (w, a),
          ["%s true %d" % (w, a), '"%s" True %x' % (w, a),
           "%s true %x" % (w, a)],
          "%q quotes a string, %t prints a bool, %x prints hex.",
          "One verb per argument, in order.", diff(li, i))
        O(l, "printf-percent",
          'fmt.Printf("%d%% of %s", %d, "%s")' % (a % 90 + 5, "%s", a % 90 + 5, w)
          if False else 'fmt.Printf("%%d%%%% done", %d)' % a,
          "%d%% done" % a,
          ["%d done" % a, "%d%%%% done" % a, "%%d%% done"],
          "%% in the format string prints one literal percent sign.",
          "Doubling % escapes the verb.", diff(li, i))
    bank.facts(l, "format-facts", [
        ("Which verb prints an integer in decimal?", "%d",
         ["%i", "%s", "%v only"],
         "Go uses %d for decimal integers (there is no %i).",
         "d for decimal.", 1),
        ("Which verb prints a value in its default format?", "%v",
         ["%d", "%s", "%q"],
         "%v is the universal default-format verb.",
         "v for value.", 1),
        ("What does %+v add for structs?", "Field names",
         ["Quotes around strings", "Hex addresses", "Newlines per field"],
         "%+v prints struct field names alongside values.",
         "Plus means more detail.", 2),
        ("What does %#v produce?", "A Go-syntax representation",
         ["A hash of the value", "Only exported fields", "JSON"],
         "%#v prints a Go-syntax literal-like form.",
         "# means Go-syntax form.", 2),
        ("Which function formats into a string instead of printing?",
         "fmt.Sprintf", ["fmt.Printf", "fmt.Println", "fmt.Scanf"],
         "Sprintf returns the formatted string.",
         "S stands for string.", 1),
        ("Which function formats to an io.Writer such as a file?",
         "fmt.Fprintf", ["fmt.Sprintf", "fmt.Errorf", "fmt.Print"],
         "Fprintf writes formatted output to a writer.",
         "F stands for file/writer.", 2),
        ("What happens when Printf gets too few arguments for its verbs?",
         "It prints %!d(MISSING)-style markers; go vet flags it",
         ["It panics", "It fails to compile", "It prints empty strings"],
         "Missing arguments produce %!verb(MISSING) in the output; "
         "the compiler does not reject it, but vet does.",
         "Runtime marker, vet warning.", 3),
        ("Which verb prints a string safely quoted?", "%q",
         ["%s", "%v", "%x"],
         "%q produces a double-quoted, escaped Go string.",
         "q for quoted.", 1),
        ("What does %-8s do?", "Left-aligns a string in width 8",
         ["Right-aligns in width 8", "Truncates to 8 chars",
          "Prints 8 copies"],
         "The - flag left-aligns within the field width.",
         "Minus pushes padding to the right.", 2),
        ("Which verb prints a float in scientific notation?", "%e",
         ["%f", "%g only", "%d"],
         "%e uses exponent form like 1.23e+04.",
         "e for exponent.", 2),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-format", "The output shows %!d(string=...) instead of the "
          "name. Which change fixes it?",
          'fmt.Printf("Hi, %%d", "%s")' % n,
          "Use %s for the string argument",
          ["Use %q with no argument", "Switch to fmt.Println with %d",
           "Add a second argument"],
          "%d expects an integer; a string needs %s (or %v).",
          "Match the verb to the type.", diff(li, i))
    bank.truths(l, "format-truths", [
        ("fmt.Printf adds a trailing newline automatically.", False,
         "Printf prints exactly the format string; add \\n yourself.",
         "No ln, no newline.", 1),
        ("%v works for almost any value.", True,
         "%v is the default-format verb for all types.",
         "The universal verb.", 1),
        ("%% in a format string prints a single %.", True,
         "Doubling escapes the percent sign.",
         "%% becomes %.", 1),
        ("Sprintf prints to standard output.", False,
         "Sprintf returns a string and prints nothing.",
         "S = string.", 1),
        ("%05d pads with leading zeros.", True,
         "The 0 flag zero-pads to the given width.",
         "Zeros, not spaces.", 2),
        ("Arguments are matched to verbs from right to left.", False,
         "Verbs consume arguments left to right.",
         "Order matters left-to-right.", 1),
        ("%t is the verb for booleans.", True,
         "%t prints true or false.",
         "t for true/false.", 1),
        ("Using %d with a string argument is a compile error.", False,
         "It compiles and prints a %!d(string=...) marker; vet warns.",
         "Runtime marker, not compile error.", 3),
        ("%.2f rounds to two decimal places.", True,
         "Precision after the dot sets decimal places for %f.",
         ".2 means two places.", 1),
        ("fmt.Errorf formats and returns an error value.", True,
         "Errorf is Sprintf for errors, and %w wraps another error.",
         "Errorf builds errors.", 2),
    ])

    # ---------------- L4 If statements ----------------
    li, l = 3, L[3]
    for i, a in enumerate([3, 10, 7, 15, 9, 20, 4, 12, 8, 25, 6, 11]):
        grade = "A" if a >= 15 else ("B" if a >= 10 else "C")
        O(l, "if-elseif",
          "score := %d\nif score >= 15 {\n    fmt.Println(\"A\")\n} else if "
          "score >= 10 {\n    fmt.Println(\"B\")\n} else {\n"
          "    fmt.Println(\"C\")\n}" % a, grade,
          [g for g in "ABC" if g != grade] + ["AB"],
          "Branches are tested top to bottom; score=%d lands in %s."
          % (a, grade), "Check each threshold in order.", diff(li, i))
        O(l, "if-init",
          "if n := %d; n%%2 == 0 {\n    fmt.Println(\"even\", n)\n} else {\n"
          "    fmt.Println(\"odd\", n)\n}" % a,
          "%s %d" % ("even" if a % 2 == 0 else "odd", a),
          ["%s %d" % ("odd" if a % 2 == 0 else "even", a),
           "even", "odd"],
          "The init statement declares n scoped to the if/else; %d is %s."
          % (a, "even" if a % 2 == 0 else "odd"),
          "n % 2 == 0 tests evenness.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        res = "both" if (a > 5 and b > 3) else "no"
        O(l, "if-and",
          "a, b := %d, %d\nif a > 5 && b > 3 {\n    fmt.Println(\"both\")\n}"
          " else {\n    fmt.Println(\"no\")\n}" % (a, b), res,
          ["no" if res == "both" else "both", "both no", "error"],
          "&& needs both sides true: a>5 is %s, b>3 is %s."
          % (a > 5, b > 3), "Evaluate both comparisons.", diff(li, i))
        res2 = "yes" if (a < 5 or b > 8) else "no"
        O(l, "if-or-not",
          "a, b := %d, %d\nif !(a >= 5) || b > 8 {\n    fmt.Println(\"yes\")"
          "\n} else {\n    fmt.Println(\"no\")\n}" % (a, b), res2,
          ["no" if res2 == "yes" else "yes", "yes no", "error"],
          "!(a>=5) is a<5; || needs only one true side.",
          "Negate first, then OR.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [0, 1, 2, 3, 5, 8, 13, 21, 4, 6, 9, 12])):
        O(l, "nested-if",
          "n := %d\nif n > 0 {\n    if n > 10 {\n        fmt.Println(\"big\")"
          "\n    } else {\n        fmt.Println(\"small\")\n    }\n} else {\n"
          "    fmt.Println(\"zero\")\n}" % a,
          "big" if a > 10 else ("small" if a > 0 else "zero"),
          [x for x in ["big", "small", "zero"]
           if x != ("big" if a > 10 else ("small" if a > 0 else "zero"))],
          "The outer test runs first, then the inner one for positive n.",
          "Trace outer, then inner.", diff(li, i))
        O(l, "if-string-eq",
          "name := \"%s\"\nif name == \"%s\" {\n    fmt.Println(\"match\")\n}"
          " else {\n    fmt.Println(\"other\")\n}" % (n, NAMES[(i + 1) % 12]),
          "other", ["match", "match other", "error"],
          "== compares string contents; \"%s\" != \"%s\"."
          % (n, NAMES[(i + 1) % 12]),
          "Compare the two names.", diff(li, i))
    bank.facts(l, "if-facts", [
        ("Does Go have a ternary ?: operator?",
         "No; use if/else statements",
         ["Yes, like C", "Yes, but only for ints", "Only in templates"],
         "Go deliberately omits the ternary operator.",
         "Plain if/else instead.", 1),
        ("What must an if condition be in Go?",
         "A bool expression", ["Any non-zero number", "An int 0 or 1",
          "A pointer"],
         "Conditions must be bool; if 1 does not compile.",
         "No truthy numbers in Go.", 1),
        ("Are parentheses required around an if condition?",
         "No, and gofmt removes them",
         ["Yes, always", "Only with &&", "Only in else if"],
         "Go conditions are written without parentheses.",
         "Braces are required, parens are not.", 1),
        ("Are braces required for a one-line if body in Go?",
         "Yes, always", ["No", "Only with else", "Only in functions"],
         "Go always requires braces around if bodies.",
         "No brace-less bodies.", 1),
        ("In if v := f(); v > 0 { ... }, where is v visible?",
         "In the if and else branches only",
         ["In the whole function", "Only in the condition",
          "Nowhere after the condition"],
         "The init-statement variable is scoped to the if/else chain.",
         "Scoped to the statement.", 2),
        ("What does else if chain evaluation do?",
         "Tests conditions top to bottom, runs the first true branch",
         ["Runs every true branch", "Tests bottom to top",
          "Requires a default else"],
         "Only the first matching branch runs.",
         "First true wins.", 1),
        ("Which operator means logical AND in Go?", "&&",
         ["&", "and", "||"],
         "&& is logical AND; single & is bitwise AND.",
         "Double for logic.", 1),
        ("What is !true in Go?", "false", ["true", "0", "nil"],
         "! negates a bool.",
         "Flip it.", 1),
        ("When is switch usually preferred over long else-if chains?",
         "When comparing one value against many cases",
         ["When conditions are booleans", "Never; switch is deprecated",
          "Only for strings"],
         "switch reads better for one value with many cases and needs "
         "no break statements.",
         "One value, many cases.", 2),
        ("In a Go switch, does execution fall through to the next case?",
         "No, unless fallthrough is written explicitly",
         ["Yes, like C", "Only for int cases", "Only with default"],
         "Go cases break automatically; fallthrough opts in.",
         "No accidental fallthrough.", 2),
    ])
    for i, a in enumerate([1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34]):
        B(l, "fix-if", "This code fails to compile. Which change fixes it?",
          "score := %d\nif score = 10 {\n    fmt.Println(\"ten\")\n}" % a,
          "Use == to compare: if score == 10",
          ["Add parentheses around score = 10", "Change score to a string",
           "Remove the braces"],
          "= is assignment, not comparison; the condition must be a bool "
          "from ==.", "One = assigns, two compare.", diff(li, i))
    bank.truths(l, "if-truths", [
        ("if (x > 0) { } with parentheses is idiomatic Go.", False,
         "Parentheses are allowed but gofmt removes them; idiomatic Go "
         "omits them.", "No parens around conditions.", 2),
        ("An if condition in Go must evaluate to bool.", True,
         "There is no truthiness for numbers or pointers.",
         "Bool only.", 1),
        ("else must start on the same line as the closing brace.", True,
         "Automatic semicolon insertion forces } else { on one line.",
         "} else { together.", 2),
        ("&& short-circuits: the right side may not run.", True,
         "If the left side is false, the right side is skipped.",
         "Short-circuit evaluation.", 2),
        ("Go switch cases need explicit break statements.", False,
         "Cases break automatically in Go.",
         "fallthrough is opt-in.", 2),
        ("A variable from an if init statement is usable after the if.",
         False, "Its scope ends with the if/else chain.",
         "Scoped to the statement.", 2),
        ("Comparing strings with == compares their contents.", True,
         "Go string equality is by content, not identity.",
         "Content comparison.", 1),
        ("if x := 5; x > 3 is valid Go syntax.", True,
         "The init statement form is standard Go.",
         "Init then condition.", 2),
        ("Go has an unless keyword for negated conditions.", False,
         "Use if !cond instead; there is no unless.",
         "Negate with !.", 1),
        ("Nested if statements are allowed in Go.", True,
         "If bodies can contain any statements, including ifs.",
         "Nesting is fine.", 1),
    ])

    # ---------------- L5 For loops ----------------
    li, l = 4, L[4]
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        O(l, "for-count",
          "for i := 1; i <= %d; i++ {\n    fmt.Print(i)\n}" % a,
          "".join(str(x) for x in range(1, a + 1)),
          ["".join(str(x) for x in range(0, a)),
           "".join(str(x) for x in range(1, a)),
           " ".join(str(x) for x in range(1, a + 1))],
          "i runs 1..%d and Print adds no separators." % a,
          "Inclusive upper bound, no spaces.", diff(li, i))
        O(l, "for-sum",
          "sum := 0\nfor i := 1; i <= %d; i++ {\n    sum += i\n}\n"
          "fmt.Println(sum)" % a, str(a * (a + 1) // 2),
          nd(a * (a + 1) // 2),
          "Sum 1..%d = %d." % (a, a * (a + 1) // 2),
          "Add every i from 1 up.", diff(li, i))
        O(l, "for-step",
          "for i := 0; i < %d; i += 2 {\n    fmt.Print(i)\n}" % (a * 2),
          "".join(str(x) for x in range(0, a * 2, 2)),
          ["".join(str(x) for x in range(0, a * 2 + 1, 2)),
           "".join(str(x) for x in range(1, a * 2, 2)),
           "".join(str(x) for x in range(0, a * 2))],
          "i takes even values below %d." % (a * 2),
          "Start 0, step 2, stop before the bound.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        vals = [a, b, a + b]
        O(l, "range-slice",
          "nums := []int{%d, %d, %d}\nfor _, n := range nums {\n"
          "    fmt.Print(n, \" \")\n}" % tuple(vals),
          "".join("%d " % v for v in vals),
          [" ".join(str(v) for v in vals),
           "".join("%d " % v for v in reversed(vals)),
           "".join(str(v) for v in vals)],
          "range visits elements in order; each print adds a trailing space.",
          "Order preserved, trailing space included.", diff(li, i))
        O(l, "range-index",
          "nums := []int{%d, %d, %d}\nfor i, n := range nums {\n"
          "    fmt.Print(i, n, \";\")\n}" % tuple(vals),
          "".join("%d%d;" % (j, v) for j, v in enumerate(vals)),
          ["".join("%d%d;" % (v, j) for j, v in enumerate(vals)),
           "".join("%d;" % v for v in vals),
           "".join("%d%d" % (j, v) for j, v in enumerate(vals))],
          "range yields index then value for slices.",
          "i is the index, n the element.", diff(li, i))
    for i, a in enumerate([10, 7, 12, 5, 9, 15, 6, 11, 8, 14, 4, 13]):
        evens = [x for x in range(1, a + 1) if x % 2 == 0]
        O(l, "continue-loop",
          "for i := 1; i <= %d; i++ {\n    if i%%2 == 1 {\n"
          "        continue\n    }\n    fmt.Print(i)\n}" % a,
          "".join(str(x) for x in evens),
          ["".join(str(x) for x in range(1, a + 1) if x % 2 == 1),
           "".join(str(x) for x in range(1, a + 1)),
           "".join(str(x) for x in evens[:-1])],
          "continue skips odd i, so only evens print.",
          "Odd values are skipped.", diff(li, i))
        O(l, "break-loop",
          "for i := 1; ; i++ {\n    if i > %d {\n        break\n    }\n"
          "    fmt.Print(i)\n}" % a,
          "".join(str(x) for x in range(1, a + 1)),
          ["".join(str(x) for x in range(1, a)),
           "".join(str(x) for x in range(0, a + 1)), "infinite loop"],
          "The loop prints 1..%d, then break exits when i exceeds %d."
          % (a, a), "break exits the loop entirely.", diff(li, i))
    for i, (a, b) in enumerate([(2, 3), (3, 3), (2, 4), (4, 2), (3, 2),
                                (5, 2), (2, 5), (4, 3), (3, 4), (6, 2),
                                (2, 6), (5, 3)]):
        O(l, "nested-loop",
          "count := 0\nfor i := 0; i < %d; i++ {\n    for j := 0; j < %d; "
          "j++ {\n        count++\n    }\n}\nfmt.Println(count)" % (a, b),
          str(a * b), [str(a + b), str(a * b + 1), str(a * (b - 1))],
          "The inner body runs %d times per outer iteration: %d*%d=%d."
          % (b, a, b, a * b), "Multiply the trip counts.", diff(li, i))
        M(l, "loop-choice",
          "You must repeat while a queue is non-empty, checking before "
          "each pass. Which Go loop form fits?",
          "for len(queue) > 0 { ... }",
          ["while len(queue) > 0 { ... }", "do { ... } while len(queue) > 0",
           "for queue { ... }"],
          "Go has only for; the condition-only form is its while loop.",
          "Go's while is spelled for.", diff(li, i))
    bank.facts(l, "loop-facts", [
        ("Which loop keywords does Go have?",
         "Only for (with several forms)", ["for and while",
          "for, while, and do-while", "foreach only"],
         "Go unifies all looping under for.",
         "One keyword, many forms.", 1),
        ("What does for { ... } do?",
         "Loops forever until break/return/panic",
         ["Runs once", "Is a compile error", "Loops while true is set"],
         "An omitted condition means true.",
         "Infinite until you break.", 1),
        ("In for i, v := range s, what are i and v for a slice?",
         "Index and element value", ["Value and index",
          "Key and pointer", "Length and capacity"],
         "Range over a slice yields index, then value.",
         "Index first.", 1),
        ("What does break do inside a switch inside a for loop?",
         "Breaks the switch, not the loop",
         ["Breaks the loop", "Breaks both", "Is illegal there"],
         "break targets the innermost switch/select/for; use a label "
         "to break the loop.",
         "Innermost construct wins.", 3),
        ("How do you break an outer loop from an inner loop?",
         "Use a labeled break: break Outer",
         ["break break", "return is the only way", "goto is required"],
         "Labels let break/continue target an outer loop.",
         "Label the outer loop.", 2),
        ("What does continue do?",
         "Skips to the next iteration (post statement still runs)",
         ["Exits the loop", "Restarts the function",
          "Skips the post statement"],
         "continue jumps to the post statement and condition check.",
         "Next iteration, please.", 2),
        ("Ranging over a string yields what?",
         "Byte index and rune for each character",
         ["Index and byte always", "Only runes, no index",
          "Each byte as a string"],
         "String range decodes UTF-8: index is the byte offset, value "
         "is the rune.",
         "Runes with byte offsets.", 3),
        ("What is the loop variable capture behavior in Go 1.22+?",
         "Each iteration gets its own variable",
         ["All iterations share one variable",
          "Capture is a compile error", "Only range loops differ"],
         "Since Go 1.22, loop variables are per-iteration, fixing the "
         "classic closure capture bug.",
         "Per-iteration since 1.22.", 3),
        ("for i := 10; i > 0; i-- runs how many times?",
         "10", ["9", "11", "Infinite"],
         "i takes 10 down to 1: ten iterations.",
         "Count down from 10 to 1.", 1),
        ("Which is valid Go?", "for i, v := range items { _ = i; _ = v }",
         ["foreach items as v { }", "for v in items { }",
          "while i < len(items) { }"],
         "range is Go's iteration form; there is no foreach/in/while.",
         "range is the keyword.", 1),
    ])
    for i, a in enumerate([3, 5, 7, 9, 11, 4, 6, 8, 10, 12, 14, 16]):
        B(l, "fix-loop",
          "This loop never terminates. Which change fixes it?",
          "i := 0\nfor i < %d {\n    fmt.Println(i)\n}" % a,
          "Add i++ inside the loop body",
          ["Change < to <=", "Replace for with while",
           "Print i twice"],
          "i never changes, so the condition stays true; increment i "
          "each pass.", "What changes i?", diff(li, i))
    bank.truths(l, "loop-truths", [
        ("Go has a while keyword.", False,
         "Condition-only for serves as while.",
         "for is the only loop keyword.", 1),
        ("for i := 0; i < 3; i++ runs its body 3 times.", True,
         "i is 0, 1, 2.", "Count the i values.", 1),
        ("continue exits the loop completely.", False,
         "continue skips to the next iteration; break exits.",
         "Skip vs exit.", 1),
        ("range over a map visits keys in sorted order.", False,
         "Map iteration order is deliberately randomized.",
         "Never rely on map order.", 2),
        ("The post statement i++ runs after each iteration.", True,
         "Init once, then condition/body/post repeat.",
         "Post runs each round.", 1),
        ("A labeled break can exit an outer loop.", True,
         "break Label targets the labeled loop.",
         "Labels name the loop.", 2),
        ("Modifying a slice element via the range value variable "
         "updates the slice.", False,
         "The range value is a copy; assign via the index instead.",
         "Range value is a copy.", 3),
        ("for range over an integer (Go 1.22+) iterates 0..n-1.", True,
         "for i := range 5 yields 0 to 4 since Go 1.22.",
         "Range over int is new-ish.", 3),
        ("break inside a for loop skips the post statement.", True,
         "break leaves immediately without running i++.",
         "Immediate exit.", 2),
        ("An empty for loop body is a compile error.", False,
         "for cond {} compiles, though it may spin.",
         "Empty bodies are legal.", 2),
    ])

    # ---------------- L6 Functions and return values ----------------
    li, l = 5, L[5]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "func-basic",
          "func add(a, b int) int { return a + b }\n"
          "fmt.Println(add(%d, %d))" % (a, b), str(a + b), nd(a + b),
          "add returns %d + %d = %d." % (a, b, a + b),
          "Substitute the arguments.", diff(li, i))
        O(l, "func-multi-return",
          "func divmod(a, b int) (int, int) { return a / b, a %% b }\n"
          "q, r := divmod(%d, %d)\nfmt.Println(q, r)" % (a + b, b),
          "%d %d" % ((a + b) // b, (a + b) % b),
          ["%d %d" % ((a + b) % b, (a + b) // b),
           "%d %d" % ((a + b) // b + 1, (a + b) % b),
           str((a + b) // b)],
          "Multiple return values are assigned in order: quotient, remainder.",
          "Two results, two variables.", diff(li, i))
        O(l, "func-variadic",
          "func sum(nums ...int) int {\n    total := 0\n    for _, n := "
          "range nums {\n        total += n\n    }\n    return total\n}\n"
          "fmt.Println(sum(%d, %d, %d))" % (a, b, a + b),
          str(2 * (a + b)), nd(2 * (a + b)),
          "Variadic nums collects the arguments into a slice to sum.",
          "Add all three arguments.", diff(li, i))
    for i, a in enumerate([3, 4, 5, 6, 2, 7, 8, 3, 9, 4, 6, 5]):
        import math as _m
        O(l, "func-recursion",
          "func fact(n int) int {\n    if n <= 1 {\n        return 1\n"
          "    }\n    return n * fact(n-1)\n}\nfmt.Println(fact(%d))" % a,
          str(_m.factorial(a)), nd(_m.factorial(a)),
          "fact(%d) = %d! = %d." % (a, a, _m.factorial(a)),
          "Unroll the recursion down to 1.", diff(li, i))
        O(l, "closure-counter",
          "count := %d\ninc := func() int {\n    count++\n    return count\n"
          "}\ninc()\ninc()\nfmt.Println(inc())" % a,
          str(a + 3), [str(a + 1), str(a + 2), str(a)],
          "The closure captures count by reference; three calls add 3.",
          "Each call increments the same count.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [2, 5, 8, 3, 11, 6, 9, 4, 13, 7, 10, 12])):
        O(l, "named-return",
          "func greet(name string) (msg string) {\n    msg = \"Hi \" + name\n"
          "    return\n}\nfmt.Println(greet(\"%s\"))" % n,
          "Hi %s" % n, ["Hi, %s" % n, n, "msg"],
          "A bare return returns the named result msg.",
          "Named results are returned by bare return.", diff(li, i))
        O(l, "func-value",
          "double := func(x int) int { return x * 2 }\n"
          "fmt.Println(double(%d))" % a, str(a * 2), nd(a * 2),
          "Functions are values; double(%d) = %d." % (a, a * 2),
          "Call the variable like a function.", diff(li, i))
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        O(l, "defer-order",
          "func f%d() {\n    defer fmt.Println(\"first\")\n"
          "    defer fmt.Println(\"second\")\n    fmt.Println(\"body\")\n}\nf%d()"
          % (a, a),
          "body\nsecond\nfirst",
          ["body\nfirst\nsecond", "first\nsecond\nbody",
           "second\nfirst\nbody"],
          "Deferred calls run LIFO when f returns, after the body.",
          "Last deferred, first run.", diff(li, i))
        M(l, "func-design",
          "A helper must return both a parsed number and a failure reason. "
          "What is the idiomatic Go signature?",
          "func parse(s string) (int, error)",
          ["func parse(s string) int // panics on bad input",
           "func parse(s string) (error, int)",
           "func parse(s string) int, error"],
          "Go convention: result(s) first, error last.",
          "Error goes last.", diff(li, i))
    bank.facts(l, "func-facts", [
        ("How are parameter types written in Go?",
         "Name before type: func f(x int)",
         ["Type before name: func f(int x)", "func f(x: int)",
          "Types are inferred"],
         "Go puts the name first, then the type.",
         "x int, not int x.", 1),
        ("What does func f(a, b int) mean?",
         "Both a and b are int",
         ["a is untyped, b is int", "a is a slice of b",
          "It is invalid syntax"],
         "Consecutive same-type parameters share the type.",
         "One type for the group.", 1),
        ("Can Go functions return multiple values?",
         "Yes, listed in parentheses", ["No, only via structs",
          "Only two, and one must be error", "Only with variadic"],
         "Multiple returns are a core Go feature.",
         "Return (int, error) etc.", 1),
        ("What is a variadic parameter ...int inside the function?",
         "A slice []int", ["An array [3]int", "A channel",
          "A pointer to int"],
         "Variadic arguments arrive as a slice.",
         "Collected into a slice.", 2),
        ("How do you pass a slice to a variadic function?",
         "f(slice...)", ["f(slice)", "f(&slice)", "f(slice[])"],
         "The ... after the slice spreads it into arguments.",
         "Spread with trailing ...", 2),
        ("Are function arguments passed by value or reference in Go?",
         "By value (slices/maps share underlying data)",
         ["By reference always", "By value only for ints",
          "The caller chooses per call"],
         "Everything is pass-by-value; slice headers copy but share "
         "the backing array.",
         "Copy of the header, shared array.", 3),
        ("What does defer do?",
         "Schedules a call to run when the function returns",
         ["Runs the call in a goroutine", "Delays compilation",
          "Runs the call at program start"],
         "Deferred calls run LIFO at function exit, even on panic.",
         "Cleanup at return time.", 2),
        ("When are deferred call arguments evaluated?",
         "Immediately, when the defer statement runs",
         ["When the deferred call runs", "At compile time",
          "Never; they are re-read"],
         "Arguments are evaluated at defer time; only the call is delayed.",
         "Args now, call later.", 3),
        ("Can a function be stored in a variable in Go?",
         "Yes, functions are first-class values",
         ["No", "Only methods", "Only builtins"],
         "Function types can be variables, parameters, and results.",
         "First-class functions.", 2),
        ("What must main look like in a Go program?",
         "func main() in package main, no args or returns",
         ["func main() int", "static void main()",
          "func Main() in any package"],
         "The entry point is main.main with no parameters or results.",
         "package main + func main().", 1),
    ])
    for i, a in enumerate([2, 4, 6, 8, 10, 3, 5, 7, 9, 11, 12, 14]):
        B(l, "fix-func", "This code fails to compile. Which change fixes it?",
          "func double(x int) int {\n    x * 2\n}\nfmt.Println(double(%d))" % a,
          "Add return: return x * 2",
          ["Remove the int result type", "Rename double to Double",
           "Add a semicolon after x * 2"],
          "A function declaring an int result must return one; a bare "
          "expression is not a return.",
          "Declared result needs return.", diff(li, i))
    bank.truths(l, "func-truths", [
        ("Go supports default parameter values.", False,
         "No defaults; use variadic options or explicit arguments.",
         "All arguments are explicit.", 2),
        ("Go supports function overloading by parameter types.", False,
         "One name, one function per package (methods aside).",
         "No overloading.", 2),
        ("A closure can modify variables it captures.", True,
         "Closures capture variables by reference.",
         "Shared captured state.", 2),
        ("Deferred calls run in FIFO order.", False,
         "They run LIFO: last deferred, first executed.",
         "Stack order.", 2),
        ("Named return values can be modified by a deferred closure.",
         True, "A deferred func can change named results before return.",
         "Classic defer trick.", 3),
        ("Recursion needs an explicit base case to terminate.", True,
         "Without one it recurses until stack exhaustion.",
         "Base case stops it.", 1),
        ("func f() (int, error) returns error first by convention.",
         False, "Convention is error last.",
         "Error last.", 2),
        ("Anonymous functions can be called immediately: func(){}().",
         True, "Immediately-invoked function literals are valid Go.",
         "Define and call in one go.", 2),
        ("Passing a struct to a function copies it.", True,
         "Structs are values; the callee gets a copy.",
         "Value semantics.", 2),
        ("A function with no return type can still use bare return.",
         True, "return alone exits a void function early.",
         "Early exit is fine.", 1),
    ])

    # ---------------- L7 Slices and indexes ----------------
    li, l = 6, L[6]
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "slice-index",
          "scores := []int{%d, %d, %d}\nfmt.Println(scores[1])" % (a, b, c),
          str(b), [str(a), str(c), str(a + b + c)],
          "Indexes start at 0, so scores[1] is the second element, %d." % b,
          "0-based indexing.", diff(li, i))
        O(l, "slice-len-append",
          "s := []int{%d, %d}\ns = append(s, %d)\nfmt.Println(len(s), s[2])"
          % (a, b, c), "3 %d" % c,
          ["2 %d" % c, "3 %d" % b, "4 %d" % c],
          "append grows the slice to length 3 with %d last." % c,
          "append returns the grown slice.", diff(li, i))
        O(l, "slice-expr",
          "s := []int{%d, %d, %d, %d}\nfmt.Println(s[1:3])"
          % (a, b, c, a + b), "[%d %d]" % (b, c),
          ["[%d %d %d]" % (a, b, c), "[%d %d]" % (a, b),
           "[%d %d %d]" % (b, c, a + b)],
          "s[1:3] includes indexes 1 and 2, excluding 3.",
          "Half-open interval [low, high).", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "slice-make",
          "s := make([]int, %d)\nfmt.Println(len(s), s[0])" % (a % 5 + 2),
          "%d 0" % (a % 5 + 2),
          ["%d %d" % (a % 5 + 2, a), "0 0", "%d nil" % (a % 5 + 2)],
          "make([]int, n) creates length n with zero values.",
          "Length n, elements zeroed.", diff(li, i))
        O(l, "slice-sum-range",
          "s := []int{%d, %d, %d}\nsum := 0\nfor _, v := range s {\n"
          "    sum += v\n}\nfmt.Println(sum)" % (a, b, b),
          str(a + 2 * b), nd(a + 2 * b),
          "Range adds each element: %d+%d+%d=%d." % (a, b, b, a + 2 * b),
          "Add all elements.", diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "slice-strings",
          "names := []string{\"%s\", \"%s\"}\nnames = append(names, \"%s\")"
          "\nfmt.Println(names)" % (n, NAMES[(i + 1) % 12],
                                    NAMES[(i + 2) % 12]),
          "[%s %s %s]" % (n, NAMES[(i + 1) % 12], NAMES[(i + 2) % 12]),
          ["[%s, %s, %s]" % (n, NAMES[(i + 1) % 12], NAMES[(i + 2) % 12]),
           "[%s %s]" % (n, NAMES[(i + 1) % 12]),
           "%s %s %s" % (n, NAMES[(i + 1) % 12], NAMES[(i + 2) % 12])],
          "A string slice prints bracketed, space-separated, no quotes.",
          "No quotes, no commas.", diff(li, i))
        O(l, "slice-mutate",
          "s := []int{1, 2, 3}\ns[0] = %d\nfmt.Println(s)" % (i + 4),
          "[%d 2 3]" % (i + 4),
          ["[1 2 3]", "[%d 2 3 4]" % (i + 4), "[2 3 %d]" % (i + 4)],
          "Index assignment replaces the element in place.",
          "s[0] is the first slot.", diff(li, i))
    for i, a in enumerate([5, 8, 3, 11, 6, 14, 2, 9, 7, 12, 4, 10]):
        O(l, "slice-last",
          "s := []int{%d, %d, %d}\nfmt.Println(s[len(s)-1])"
          % (a, a + 1, a + 2), str(a + 2), [str(a), str(a + 1), str(a + 3)],
          "len(s)-1 is the last valid index.",
          "Last index is len-1.", diff(li, i))
        M(l, "slice-choice",
          "You need a growable list of ints starting empty. Best choice?",
          "s := []int{} (or var s []int) then append",
          ["s := [0]int{} then append", "s := make(map[int]int)",
           "s := new(int)"],
          "Slices grow with append; arrays have fixed length.",
          "Growable means slice.", diff(li, i))
    bank.facts(l, "slice-facts", [
        ("What is the difference between []int and [3]int?",
         "[]int is a slice (dynamic length); [3]int is an array (fixed)",
         ["No difference", "[3]int is a slice of capacity 3",
          "[]int is an array of unknown size"],
         "Length in brackets makes an array; empty brackets make a slice.",
         "Brackets with a number = array.", 2),
        ("What does append return?",
         "The possibly reallocated slice; you must keep the result",
         ["Nothing; it modifies in place always", "The new length",
          "An error"],
         "append may allocate a new backing array, so always assign "
         "the result back.",
         "s = append(s, x) always.", 2),
        ("What happens on s[len(s)]?",
         "Runtime panic: index out of range",
         ["Returns zero value", "Returns nil", "Compile error always"],
         "Out-of-range indexing panics at runtime.",
         "Valid indexes are 0..len-1.", 1),
        ("What is a nil slice's length?", "0",
         ["It panics to ask", "-1", "Undefined"],
         "len(nil slice) is 0 and ranging over it does nothing.",
         "Nil slice behaves like empty for reads.", 2),
        ("Can you append to a nil slice?",
         "Yes, append allocates as needed",
         ["No, it panics", "Only with make first", "Only strings"],
         "append works on nil slices, which makes var s []int a fine start.",
         "Nil slice + append is idiomatic.", 2),
        ("What does s[:2] give?",
         "The first two elements",
         ["Elements from index 2 on", "The last two elements",
          "A copy of the whole slice"],
         "Omitted low defaults to 0: s[0:2].",
         "Missing low means 0.", 1),
        ("What does s[2:] give?",
         "Elements from index 2 to the end",
         ["The first two elements", "Only element 2",
          "An empty slice"],
         "Omitted high defaults to len(s).",
         "Missing high means len.", 1),
        ("Are slices comparable with ==?",
         "Only against nil; use slices.Equal for contents",
         ["Yes, element-wise", "Yes, by identity of header",
          "Only if elements are ints"],
         "Slices are not comparable except to nil.",
         "slices.Equal compares contents.", 3),
        ("What does copy(dst, src) return?",
         "The number of elements copied (min of the lengths)",
         ["The destination slice", "An error", "Nothing"],
         "copy copies min(len(dst), len(src)) elements and returns that count.",
         "Min length wins.", 2),
        ("How do you remove element i from slice s idiomatically?",
         "s = append(s[:i], s[i+1:]...)",
         ["delete(s, i)", "s.remove(i)", "s[i] = nil"],
         "Append the tail over the removed element (or slices.Delete).",
         "Splice with append.", 3),
    ])
    for i, a in enumerate([4, 6, 8, 10, 12, 5, 7, 9, 11, 13, 15, 17]):
        B(l, "fix-slice", "This code panics. Which change fixes it?",
          "s := []int{%d, %d, %d}\nfmt.Println(s[3])" % (a, a + 1, a + 2),
          "Use s[2] for the last element (indexes are 0-based)",
          ["Use s[4]", "Declare s with make", "Print len(s) instead"],
          "A 3-element slice has indexes 0, 1, 2; s[3] is out of range.",
          "Last index is len-1 = 2.", diff(li, i))
    bank.truths(l, "slice-truths", [
        ("Slice indexes start at 0.", True,
         "The first element is s[0].", "Zero-based.", 1),
        ("append always modifies the original backing array.", False,
         "When capacity runs out, append allocates a new array.",
         "Growth may reallocate.", 2),
        ("len(s) and cap(s) are always equal.", False,
         "Capacity can exceed length after slicing or preallocation.",
         "cap >= len.", 2),
        ("A nil slice and an empty slice both have len 0.", True,
         "Both report length 0; only nil equals nil.",
         "Same length, different identity.", 2),
        ("s[1:3] includes the element at index 3.", False,
         "The high bound is exclusive.",
         "Half-open interval.", 1),
        ("Assigning s[0] = x changes the slice in place.", True,
         "Index assignment writes through to the backing array.",
         "In-place element write.", 1),
        ("Arrays in Go are passed by value (copied).", True,
         "Unlike slices, arrays copy wholesale on assignment/pass.",
         "Arrays are values.", 2),
        ("make([]int, 3) creates length 3, capacity 3.", True,
         "With one size argument, len equals cap.",
         "len = cap here.", 2),
        ("You can compare two slices with == for equality.", False,
         "Only comparison to nil is allowed.",
         "Use slices.Equal.", 3),
        ("Ranging over a nil slice panics.", False,
         "It simply runs zero iterations.",
         "Nil slice range is a no-op.", 2),
    ])

    # ---------------- L8 Pointers & struct methods ----------------
    li, l = 7, L[7]
    for i, a in enumerate([3, 7, 10, 5, 12, 8, 15, 4, 9, 20, 6, 11]):
        O(l, "pointer-deref",
          "x := %d\np := &x\n*p = %d\nfmt.Println(x)" % (a, a + 5),
          str(a + 5), [str(a), str(a + 10), "address of x"],
          "p points at x, so *p = %d writes through to x." % (a + 5),
          "*p is x itself.", diff(li, i))
        O(l, "pointer-receiver",
          "type Counter struct { Value int }\n"
          "func (c *Counter) Inc() { c.Value++ }\n"
          "c := Counter{Value: %d}\nc.Inc()\nc.Inc()\nfmt.Println(c.Value)" % a,
          str(a + 2), [str(a), str(a + 1), str(a + 3)],
          "A pointer receiver mutates the original struct; two Inc calls "
          "add 2.", "Pointer receiver = mutation sticks.", diff(li, i))
        O(l, "value-receiver",
          "type Counter struct { Value int }\n"
          "func (c Counter) Inc() { c.Value++ }\n"
          "c := Counter{Value: %d}\nc.Inc()\nfmt.Println(c.Value)" % a,
          str(a), [str(a + 1), str(a + 2), "0"],
          "A value receiver gets a copy; incrementing the copy leaves "
          "c.Value at %d." % a, "Copy in, no change out.", diff(li, i))
    for i, (n, a) in enumerate(zip(NAMES, [28, 34, 22, 41, 30, 26, 38, 24, 33, 29, 45, 31])):
        O(l, "struct-fields",
          "type User struct {\n    Name string\n    Age  int\n}\n"
          "u := User{Name: \"%s\", Age: %d}\nfmt.Println(u.Name, u.Age)"
          % (n, a), "%s %d" % (n, a),
          ["%d %s" % (a, n), "{%s %d}" % (n, a), "%s" % n],
          "Field access uses dot notation on the struct value.",
          "u.Name and u.Age.", diff(li, i))
        O(l, "struct-print",
          "type Point struct{ X, Y int }\np := Point{%d, %d}\n"
          "fmt.Println(p)" % (a % 10, a % 7),
          "{%d %d}" % (a % 10, a % 7),
          ["Point{%d %d}" % (a % 10, a % 7),
           "{%d, %d}" % (a % 10, a % 7), "[%d %d]" % (a % 10, a % 7)],
          "A struct prints as {field1 field2} with %v.",
          "Braces, spaces, no field names.", diff(li, i))
        O(l, "struct-pointer-field",
          "type User struct { Name string }\n"
          "u := &User{Name: \"%s\"}\nu.Name = \"%s\"\nfmt.Println(u.Name)"
          % (n, NAMES[(i + 3) % 12]), NAMES[(i + 3) % 12],
          [n, "panic: nil pointer", "&{%s}" % NAMES[(i + 3) % 12]],
          "Go auto-dereferences pointer-to-struct for field access; "
          "u.Name works like (*u).Name.",
          "No -> operator in Go.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "swap-pointers",
          "func swap(a, b *int) { *a, *b = *b, *a }\n"
          "x, y := %d, %d\nswap(&x, &y)\nfmt.Println(x, y)" % (a, b),
          "%d %d" % (b, a), ["%d %d" % (a, b), "%d %d" % (b, b),
                              "%d %d" % (a, a)],
          "Pointers let swap modify the caller's variables.",
          "Addresses in, values swapped.", diff(li, i))
        O(l, "method-value-receiver-read",
          "type Rect struct{ W, H int }\n"
          "func (r Rect) Area() int { return r.W * r.H }\n"
          "fmt.Println(Rect{%d, %d}.Area())" % (a, b),
          str(a * b), nd(a * b),
          "Area multiplies the fields: %d*%d=%d." % (a, b, a * b),
          "Read-only method, value receiver is fine.", diff(li, i))
    bank.facts(l, "pointer-facts", [
        ("What does &x produce?", "A pointer to x (*T)",
         ["A copy of x", "The value x points to", "A reference type alias"],
         "& takes the address; * dereferences.",
         "& address, * value.", 2),
        ("What is the zero value of a pointer?", "nil",
         ["0", "An empty struct", "Undefined"],
         "Pointers zero to nil; dereferencing nil panics.",
         "Nil until assigned.", 2),
        ("When should a method use a pointer receiver?",
         "When it mutates the receiver or the struct is large",
         ["Always", "Never; value receivers only",
          "Only for exported methods"],
         "Pointer receivers mutate the original and avoid copies.",
         "Mutation needs a pointer.", 2),
        ("What does new(T) return?", "A *T pointing to a zeroed T",
         ["A zeroed T value", "nil", "An interface"],
         "new allocates zeroed memory and returns its address.",
         "new gives *T.", 3),
        ("Can you do pointer arithmetic like p++ in Go?",
         "No (outside unsafe)", ["Yes, like C", "Only on slices",
          "Only with int pointers"],
         "Go forbids pointer arithmetic for safety.",
         "No p++ in safe Go.", 2),
        ("If a method has a pointer receiver, can you call it on an "
         "addressable value c?", "Yes; Go takes &c automatically",
         ["No; you must write (&c).M()", "Only if c is exported",
          "Only in the same package"],
         "c.Inc() works when c is addressable; Go inserts &.",
         "Automatic address-taking.", 3),
        ("What is method promotion with embedding?",
         "Embedded type's methods become available on the outer struct",
         ["Methods are copied into the outer type",
          "Only fields are promoted, never methods",
          "It requires an interface"],
         "Embedding promotes fields and methods of the inner type.",
         "Composition over inheritance.", 3),
        ("Struct fields starting with a lowercase letter are…",
         "Unexported (package-private)",
         ["Private to the struct only", "Read-only everywhere",
          "Invalid in Go"],
         "Capitalization controls export at package level.",
         "Lowercase = unexported.", 2),
        ("Are two structs with == comparable if all fields are?",
         "Yes, == compares field by field",
         ["No, structs never compare", "Only pointers compare",
          "Only with reflect"],
         "Comparable fields make the struct comparable.",
         "Field-wise equality.", 2),
        ("What does (*p).Field vs p.Field mean for struct pointer p?",
         "They are equivalent; Go auto-dereferences",
         ["p.Field is invalid", "(*p).Field copies the struct",
          "p.Field needs unsafe"],
         "Selector expressions auto-dereference pointers.",
         "Same thing.", 2),
    ])
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        B(l, "fix-receiver",
          "Inc should increase the counter but it never changes. Fix it:",
          "type Counter struct { Value int }\n"
          "func (c Counter) Inc() { c.Value++ }\n"
          "c := Counter{Value: %d}\nc.Inc()" % a,
          "Use a pointer receiver: func (c *Counter) Inc()",
          ["Return c from Inc and ignore it", "Make Value unexported",
           "Call Inc twice"],
          "A value receiver mutates a copy; a pointer receiver mutates "
          "the original.", "Receiver must point at the original.",
          diff(li, i))
    bank.truths(l, "pointer-truths", [
        ("*p reads or writes the value p points to.", True,
         "Dereferencing accesses the pointee.", "* follows the pointer.", 2),
        ("Go pointers support arithmetic like C.", False,
         "No pointer arithmetic in safe Go.", "Safety by design.", 2),
        ("A value-receiver method can mutate the caller's struct.", False,
         "It receives a copy.", "Copy in, copy changed.", 2),
        ("Dereferencing a nil pointer panics.", True,
         "Nil dereference is a runtime panic.", "Check for nil first.", 2),
        ("Structs can embed other structs for composition.", True,
         "Embedding promotes fields and methods.", "Composition, not inheritance.", 3),
        ("Methods can be defined on any named type in its package, "
         "not just structs.", True,
         "type Celsius float64 can have methods too.",
         "Any named type works.", 3),
        ("Taking & of a local variable is unsafe in Go.", False,
         "Escape analysis moves it to the heap safely; GC handles it.",
         "Safe to return &local.", 3),
        ("p.Field works when p is a struct pointer.", True,
         "Auto-dereference for selectors.", "No -> needed.", 2),
        ("Two pointers are == when they point to the same variable.",
         True, "Pointer equality compares addresses.",
         "Same address, equal.", 2),
        ("A method set of *T includes value-receiver methods.", True,
         "*T's method set includes both receiver kinds; T's only value.",
         "Pointer set is the superset.", 3),
    ])

    # ---------------- L9 Slices & capacity ----------------
    li, l = 8, L[8]
    for i, (a, b) in enumerate(PAIRS):
        capv = a % 4 + 4
        O(l, "make-len-cap",
          "s := make([]int, 0, %d)\ns = append(s, %d, %d)\n"
          "fmt.Println(len(s), cap(s))" % (capv, a, b),
          "2 %d" % capv,
          ["2 2", "%d %d" % (capv, capv), "2 %d" % (capv * 2)],
          "make with capacity %d: appending 2 within capacity keeps "
          "cap=%d, len=2." % (capv, capv),
          "Preallocated capacity stays.", diff(li, i))
        O(l, "slice-cap-expr",
          "s := make([]int, 6, 10)\nt := s[2:4]\n"
          "fmt.Println(len(t), cap(t))",
          "2 8", ["2 10", "4 8", "2 4"],
          "Slicing from index 2: len=4-2=2, cap=10-2=8 (capacity extends "
          "to the end of the backing array).",
          "cap(t) = cap(s) - low.", diff(li, i)) if i == 0 else None
    # varied slice-cap-expr variants
    for i, (ln, cp, lo, hi) in enumerate([(6, 10, 2, 4), (8, 12, 3, 5),
                                          (5, 9, 1, 4), (10, 16, 4, 7),
                                          (7, 7, 2, 6), (9, 20, 5, 8),
                                          (4, 8, 0, 3), (12, 12, 6, 10),
                                          (6, 15, 3, 3), (8, 8, 8, 8),
                                          (5, 6, 2, 5), (11, 14, 1, 9)]):
        O(l, "slice-cap-expr2",
          "s := make([]int, %d, %d)\nt := s[%d:%d]\n"
          "fmt.Println(len(t), cap(t))" % (ln, cp, lo, hi),
          "%d %d" % (hi - lo, cp - lo),
          ["%d %d" % (hi - lo, cp), "%d %d" % (hi, cp - lo),
           "%d %d" % (hi - lo, hi - lo)],
          "len = high-low = %d; cap = cap(s)-low = %d."
          % (hi - lo, cp - lo), "Capacity reaches the array's end.",
          diff(li, i))
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 15, 25, 35]):
        O(l, "aliasing-append",
          "s := make([]int, 3, 6)\ns[0], s[1], s[2] = 1, 2, 3\n"
          "t := s[:2]\nt = append(t, %d)\nfmt.Println(s)" % a,
          "[1 2 %d]" % a,
          ["[1 2 3]", "[1 2]", "[1 %d 3]" % a],
          "t has spare capacity into s's array, so append(t, %d) "
          "overwrites s[2]. Classic aliasing gotcha." % a,
          "Shared backing array, spare capacity.", diff(li, i))
        O(l, "aliasing-write",
          "s := []int{1, 2, 3}\nt := s[1:]\nt[0] = %d\nfmt.Println(s)" % a,
          "[1 %d 3]" % a,
          ["[1 2 3]", "[%d 2 3]" % a, "[1 2 %d]" % a],
          "t shares s's backing array starting at index 1, so t[0] is s[1].",
          "Sub-slices alias the original.", diff(li, i))
    for i, (a, b, c) in enumerate(TRIPLES):
        O(l, "three-index",
          "s := []int{%d, %d, %d, %d}\nt := s[0:2:2]\n"
          "fmt.Println(len(t), cap(t))" % (a, b, c, a + b),
          "2 2", ["2 4", "4 4", "2 3"],
          "The three-index slice caps capacity at 2, so appending to t "
          "must reallocate and cannot clobber s.",
          "Third index limits capacity.", diff(li, i))
        O(l, "copy-slice",
          "src := []int{%d, %d, %d}\ndst := make([]int, 2)\n"
          "n := copy(dst, src)\nfmt.Println(n, dst)" % (a, b, c),
          "2 [%d %d]" % (a, b),
          ["3 [%d %d]" % (a, b), "2 [%d %d %d]" % (a, b, c),
           "2 [0 0]"],
          "copy moves min(len(dst), len(src)) = 2 elements and returns 2.",
          "Destination length limits the copy.", diff(li, i))
    for i, a in enumerate([3, 5, 7, 9, 11, 13, 4, 6, 8, 10, 12, 14]):
        O(l, "append-realloc-len",
          "s := make([]int, 0, 2)\nfor i := 0; i < %d; i++ {\n"
          "    s = append(s, i)\n}\nfmt.Println(len(s), s[%d])" % (a, a - 1),
          "%d %d" % (a, a - 1),
          ["%d %d" % (a, a), "2 %d" % (a - 1), "%d 0" % a],
          "append grows beyond the initial capacity as needed; final "
          "len is %d (exact cap growth is an implementation detail)." % a,
          "Length is deterministic; growth factor is not.", diff(li, i))
        M(l, "capacity-design",
          "You will append exactly %d known items to a slice. Best start?"
          % (a * 100),
          "make([]T, 0, %d) to preallocate capacity" % (a * 100),
          ["var s []T and let append grow repeatedly",
           "make([]T, %d) then append (adds zeros first)" % (a * 100),
           "Use an array of size %d" % (a * 100)],
          "Preallocating capacity avoids repeated reallocation and copying; "
          "length 0 avoids stray zero values.",
          "Cap known, len zero.", diff(li, i))
    bank.facts(l, "capacity-facts", [
        ("What does cap(s) report?",
         "Elements from s's start to the end of its backing array",
         ["Total array size always", "Allocated bytes",
          "Maximum length append allows"],
         "Capacity is how far s can grow before reallocating.",
         "Room before realloc.", 2),
        ("When append exceeds capacity, what happens?",
         "A new, larger backing array is allocated and elements copied",
         ["It panics", "It overwrites following memory",
          "The slice silently truncates"],
         "Growth reallocates; the old array may still be referenced "
         "by other slices.",
         "New array, copy over.", 2),
        ("Why can append to a sub-slice corrupt the parent?",
         "Spare capacity means writing into the shared backing array",
         ["Append always copies", "Sub-slices are independent",
          "Only with maps"],
         "If cap allows, append writes in place where the parent can see it.",
         "Shared array + spare cap.", 3),
        ("What does s[low:high:max] do?",
         "Limits the new slice's capacity to max-low",
         ["Sets length to max", "Copies the slice",
          "Sorts the range"],
         "Full slice expressions cap capacity to prevent aliasing surprises.",
         "Third index = capacity cap.", 3),
        ("How do you clone a slice's contents independently?",
         "slices.Clone(s) or append to a fresh slice",
         ["t := s", "t := s[:]", "t := &s"],
         "Assignment and slicing share the backing array; Clone copies.",
         "Clone for independence.", 2),
        ("What is make([]int, 3, 5)?",
         "Length 3, capacity 5, zero-valued elements",
         ["Length 5, capacity 3", "Length 3, capacity 3",
          "A compile error"],
         "make takes length then optional capacity.",
         "Len first, cap second.", 2),
        ("Can make's capacity be smaller than its length?",
         "No; it panics (makeslice: cap out of range)",
         ["Yes, append fixes it", "Yes, cap is ignored",
          "Only for byte slices"],
         "cap must be >= len.",
         "Capacity at least length.", 2),
        ("Why preallocate with make when size is known?",
         "Avoids repeated reallocation and copying during append",
         ["It makes append O(1) guaranteed per element always",
          "It sorts elements", "It prevents panics"],
         "One allocation instead of many growth copies.",
         "Allocate once.", 2),
        ("What does slices.Grow(s, n) do?",
         "Ensures capacity for n more elements",
         ["Appends n zero values", "Doubles length",
          "Sorts and grows"],
         "Grow increases capacity without changing length.",
         "Capacity only.", 3),
        ("Holding a small sub-slice of a huge slice can cause…",
         "The whole backing array to stay in memory",
         ["A panic", "Automatic copying", "Stack overflow"],
         "The sub-slice references the array, preventing GC of the rest; "
         "clone to release it.",
         "Memory retention gotcha.", 3),
    ])
    for i, a in enumerate([7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]):
        B(l, "fix-aliasing",
          "Appending to t unexpectedly changes s. Which fix prevents it?",
          "s := []int{1, 2, 3, %d}\nt := s[:2]\nt = append(t, 99)" % a,
          "Cap t's capacity: t := s[:2:2] (or clone t)",
          ["Append twice", "Make s a map", "Use fmt.Println(t) first"],
          "t shares s's array with spare capacity; a three-index slice "
          "forces append to reallocate.",
          "Limit capacity to force realloc.", diff(li, i))
    bank.truths(l, "capacity-truths", [
        ("cap(s) is always >= len(s).", True,
         "Capacity bounds length from above.", "cap >= len invariant.", 2),
        ("The exact capacity after append growth is guaranteed by the "
         "language spec.", False,
         "Growth policy is an implementation detail; do not assert it.",
         "Len is spec, cap growth is not.", 3),
        ("Sub-slices share the parent's backing array.", True,
         "Slicing creates a view, not a copy.", "Views alias.", 2),
        ("append(s, x) without assignment still grows s.", False,
         "The returned header must be kept; s itself is unchanged.",
         "Always assign append's result.", 2),
        ("make([]int, 0, 10) has len 0 and cap 10.", True,
         "Length and capacity are separate arguments.",
         "Len 0, cap 10.", 2),
        ("copy creates a new backing array for dst.", False,
         "copy writes into dst's existing array.",
         "dst must already exist.", 2),
        ("A three-index slice can prevent append aliasing bugs.", True,
         "Capping capacity forces reallocation on append.",
         "Cap the cap.", 3),
        ("slices.Clone returns a slice sharing the backing array.", False,
         "Clone copies elements into a new array.",
         "Clone is independent.", 2),
        ("Appending a slice to itself s = append(s, s...) works.", True,
         "append handles the overlap correctly.",
         "Self-append is legal.", 3),
        ("len of a nil slice is 0 but cap panics.", False,
         "cap(nil slice) is also 0.",
         "Both are 0.", 2),
    ])

    # ---------------- L10 Maps & comma-ok ----------------
    li, l = 9, L[9]
    for i, (n, a) in enumerate(zip(NAMES, [28, 34, 22, 41, 30, 26, 38, 24, 33, 29, 45, 31])):
        other = NAMES[(i + 5) % 12]
        O(l, "map-lookup-ok",
          "ages := map[string]int{\"%s\": %d}\nage, ok := ages[\"%s\"]\n"
          "fmt.Println(age, ok)" % (n, a, n), "%d true" % a,
          ["%d false" % a, "0 true", "panic"],
          "Comma-ok returns the value and true when the key exists.",
          "Present key, ok=true.", diff(li, i))
        O(l, "map-missing-ok",
          "ages := map[string]int{\"%s\": %d}\nage, ok := ages[\"%s\"]\n"
          "fmt.Println(age, ok)" % (n, a, other), "0 false",
          ["%d false" % a, "0 true", "panic: missing key"],
          "A missing key yields the zero value and ok=false; no panic.",
          "Missing = zero + false.", diff(li, i))
        O(l, "map-update-delete",
          "m := map[string]int{\"%s\": %d}\nm[\"%s\"] = %d\ndelete(m, \"%s\")\n"
          "fmt.Println(len(m))" % (n, a, other, a + 1, n),
          "1", ["2", "0", "3"],
          "After adding %s and deleting %s, one entry remains."
          % (other, n), "Add one, delete one.", diff(li, i))
    for i, (w, a) in enumerate(zip(WORDS, [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8])):
        O(l, "map-counting",
          "counts := map[string]int{}\nfor _, w := range []string{\"%s\", "
          "\"%s\", \"%s\"} {\n    counts[w]++\n}\nfmt.Println(counts[\"%s\"])"
          % (w, w, WORDS[(i + 1) % 12], w),
          "2", ["1", "3", "0"],
          "counts[w]++ works from the zero value; %s appears twice." % w,
          "Missing keys start at 0.", diff(li, i))
        O(l, "map-zero-increment",
          "m := map[string]int{}\nm[\"%s\"] += %d\nfmt.Println(m[\"%s\"])"
          % (w, a, w), str(a), nd(a),
          "Reading a missing key gives 0, so += %d stores %d." % (a, a),
          "Zero value makes counting easy.", diff(li, i))
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]):
        O(l, "map-len-make",
          "m := make(map[string]int, %d)\nm[\"a\"] = %d\nfmt.Println(len(m))"
          % (a, a), "1", [str(a), "0", "2"],
          "make's size hint is capacity, not length; one insert gives len 1.",
          "Hint is not length.", diff(li, i))
        M(l, "map-design",
          "You must tell apart 'key absent' from 'key present with value 0'. "
          "What do you use?",
          "The comma-ok idiom: v, ok := m[key]",
          ["Check v == 0", "Recover from a panic", "len(m) before lookup"],
          "ok reports presence regardless of the stored value.",
          "ok distinguishes absence.", diff(li, i))
    bank.facts(l, "map-facts", [
        ("What is the zero value of a map type?", "nil",
         ["An empty allocated map", "0", "A map with one entry"],
         "var m map[string]int is nil until made.",
         "Maps zero to nil.", 2),
        ("Reading from a nil map…",
         "Works, returning zero values",
         ["Panics", "Returns nil always", "Is a compile error"],
         "Nil map reads are safe; only writes panic.",
         "Read nil fine, write panics.", 2),
        ("Writing to a nil map…", "Panics at runtime",
         ["Allocates automatically", "Is silently ignored",
          "Is a compile error"],
         "You must make the map before inserting.",
         "make before write.", 2),
        ("Map iteration order in Go is…",
         "Deliberately randomized; never rely on it",
         ["Insertion order", "Sorted by key", "Hash order, stable"],
         "Range order over maps is randomized by design.",
         "Sort keys yourself if needed.", 2),
        ("Which types can be map keys?",
         "Comparable types (strings, ints, structs of comparables…)",
         ["Any type including slices", "Only strings and ints",
          "Only pointers"],
         "Keys must support ==; slices/maps/functions cannot be keys.",
         "Comparable keys only.", 3),
        ("What does delete(m, key) do if key is absent?",
         "Nothing; it is a no-op",
         ["Panics", "Returns an error", "Returns false"],
         "Deleting a missing key is safe and silent.",
         "Safe no-op.", 2),
        ("How do you check membership without using the value?",
         "_, ok := m[key]",
         ["ok := m.contains(key)", "if key in m",
          "m[key] != nil"],
         "Comma-ok with blank identifier tests presence.",
         "Blank + ok.", 2),
        ("Are maps safe for concurrent read/write?",
         "No; use sync.Mutex or sync.Map",
         ["Yes, always", "Only reads need locks",
          "Only with make"],
         "Concurrent map write/read can crash the program.",
         "Synchronize map access.", 3),
        ("What does len(m) count?", "The number of key-value pairs",
         ["Allocated buckets", "Capacity hint", "Total key bytes"],
         "len is the entry count.",
         "Pairs, not buckets.", 2),
        ("How do you iterate a map in sorted key order?",
         "Collect keys, sort them, then look up each",
         ["range with sort flag", "Use an ordered map literal",
          "It is already sorted"],
         "Extract keys into a slice, slices.Sort, iterate.",
         "Sort keys manually.", 3),
    ])
    for i, n in enumerate(NAMES):
        B(l, "fix-nil-map", "This code panics. Which change fixes it?",
          "var scores map[string]int\nscores[\"%s\"] = 10" % n,
          "Initialize it: scores := make(map[string]int)",
          ["Use scores[\"%s\"]++ instead" % n, "Declare scores as a slice",
           "Add a recover"],
          "Writing to a nil map panics; make allocates the map.",
          "make before insert.", diff(li, i))
    bank.truths(l, "map-truths", [
        ("m[key] for a missing key returns the zero value.", True,
         "No panic, just the type's zero value.", "Zero, not panic.", 2),
        ("Comma-ok distinguishes absent keys from zero values.", True,
         "That is exactly its purpose.", "ok tells presence.", 2),
        ("Map iteration order is insertion order.", False,
         "It is randomized.", "Never rely on it.", 2),
        ("delete on a missing key panics.", False,
         "It is a no-op.", "Safe to delete blindly.", 2),
        ("A slice can be a map key.", False,
         "Keys must be comparable; slices are not.", "Comparable keys only.", 3),
        ("make(map[string]int, 100) creates 100 entries.", False,
         "The hint is capacity; length starts at 0.", "Hint, not entries.", 2),
        ("Maps are reference-like: assigning m2 := m shares entries.",
         True, "Both headers point at the same runtime map.",
         "Shared underlying map.", 3),
        ("Reading a nil map panics.", False,
         "Reads return zero values safely.", "Only writes panic.", 2),
        ("counts[w]++ works even when w is absent.", True,
         "It reads 0, adds 1, stores 1.", "Counting idiom.", 2),
        ("Concurrent map writes are safe without locks.", False,
         "They can trigger a fatal runtime error.",
         "Use a mutex or sync.Map.", 3),
    ])

    # ---------------- L11 Goroutines & channels ----------------
    li, l = 10, L[10]
    for i, w in enumerate(WORDS):
        O(l, "chan-rendezvous",
          "ch := make(chan string)\ngo func() {\n    ch <- \"%s\"\n}()\n"
          "msg := <-ch\nfmt.Println(msg)" % w, w,
          ["deadlock", "", "done"],
          "An unbuffered channel rendezvous: the send completes when main "
          "receives, delivering \"%s\"." % w,
          "Send waits for receive.", diff(li, i))
        O(l, "chan-buffered",
          "ch := make(chan int, 2)\nch <- %d\nch <- %d\n"
          "fmt.Println(<-ch, <-ch)" % (i + 1, i + 2),
          "%d %d" % (i + 1, i + 2),
          ["%d %d" % (i + 2, i + 1), "deadlock", str(i + 1)],
          "A buffered channel holds up to its capacity; receives are FIFO.",
          "First in, first out.", diff(li, i))
        O(l, "chan-close-range",
          "ch := make(chan int, 3)\nch <- %d\nch <- %d\nclose(ch)\n"
          "for v := range ch {\n    fmt.Print(v)\n}" % (i + 1, i + 5),
          "%d%d" % (i + 1, i + 5),
          ["%d%d" % (i + 5, i + 1), "deadlock", str(i + 1)],
          "Range over a channel ends when it is closed and drained.",
          "Close signals no more values.", diff(li, i))
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        O(l, "chan-closed-recv",
          "ch := make(chan int, 1)\nch <- %d\nclose(ch)\nv, ok := <-ch\n"
          "w, ok2 := <-ch\nfmt.Println(v, ok, w, ok2)" % a,
          "%d true 0 false" % a,
          ["%d true %d true" % (a, a), "0 false 0 false",
           "%d false 0 false" % a],
          "After draining a closed channel, receives give zero value "
          "with ok=false.", "Closed + empty = 0, false.", diff(li, i))
        O(l, "select-default",
          "ch := make(chan int)\nselect {\ncase v := <-ch:\n"
          "    fmt.Println(v)\ndefault:\n    fmt.Println(\"none %d\")\n}" % a,
          "none %d" % a, ["0", "deadlock", "none"],
          "With default, select never blocks; no sender means default runs.",
          "default = non-blocking.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "waitgroup-sum",
          "var wg sync.WaitGroup\nresults := make(chan int, 2)\n"
          "for _, n := range []int{%d, %d} {\n    wg.Add(1)\n"
          "    go func(n int) {\n        defer wg.Done()\n"
          "        results <- n * 2\n    }(n)\n}\nwg.Wait()\nclose(results)\n"
          "sum := 0\nfor r := range results {\n    sum += r\n}\n"
          "fmt.Println(sum)" % (a, b), str(2 * (a + b)), nd(2 * (a + b)),
          "Both goroutines finish before Wait returns; the sum of doubles "
          "is deterministic regardless of order.",
          "Order varies, sum does not.", diff(li, i))
        M(l, "concurrency-design",
          "Workers produce results that one collector aggregates. "
          "Idiomatic Go design?",
          "Workers send on a channel; collector ranges over it",
          ["Workers write a shared map without locks",
           "Workers print and collector parses stdout",
           "A global variable with sleep-based polling"],
          "Share memory by communicating: channels move ownership of data.",
          "Communicate, don't share.", diff(li, i))
    bank.facts(l, "goroutine-facts", [
        ("What does the go keyword do?",
         "Starts a function running concurrently as a goroutine",
         ["Runs it in parallel on a new OS thread guaranteed",
          "Schedules it after main returns", "Makes it a method"],
         "go f() launches a lightweight goroutine managed by the runtime.",
         "Concurrent, lightweight.", 3),
        ("What happens when main returns?",
         "The program exits, even if goroutines are still running",
         ["It waits for all goroutines", "Goroutines keep it alive",
          "It panics"],
         "main returning ends the process; synchronize explicitly.",
         "No implicit waiting.", 3),
        ("An unbuffered channel send blocks until…",
         "A receiver is ready to take the value",
         ["The buffer drains", "close is called", "A timeout passes"],
         "Unbuffered channels synchronize sender and receiver.",
         "Rendezvous semantics.", 3),
        ("Sending on a closed channel…", "Panics",
         ["Blocks forever", "Is ignored", "Reopens the channel"],
         "Only the sender should close, and never send after closing.",
         "Close means done sending.", 3),
        ("Receiving from a closed, drained channel…",
         "Returns the zero value immediately",
         ["Blocks forever", "Panics", "Returns nil error"],
         "Closed channels yield zero values; comma-ok detects closure.",
         "Zero + ok=false.", 3),
        ("What is a deadlock in Go?",
         "All goroutines blocked; runtime panics with 'all goroutines "
         "are asleep'",
         ["Two goroutines printing at once", "A slow channel",
          "A data race warning"],
         "The runtime detects total deadlock and crashes with a trace.",
         "Everyone waiting, nobody moving.", 3),
        ("chan<- int vs <-chan int mean…",
         "Send-only vs receive-only channel types",
         ["Buffered vs unbuffered", "Pointer vs value",
          "Closed vs open"],
         "Direction types restrict how a function may use a channel.",
         "Arrow shows direction.", 3),
        ("What does sync.WaitGroup do?",
         "Waits for a counter of goroutines to reach zero via Done",
         ["Limits goroutines to N", "Replaces channels",
          "Locks a mutex"],
         "Add before launching, Done when finished, Wait to block.",
         "Count down to zero.", 3),
        ("select with multiple ready cases…",
         "Chooses one pseudo-randomly",
         ["Runs all of them", "Picks the first written",
          "Panics"],
         "Ready cases are chosen uniformly at random to avoid starvation.",
         "Random among ready.", 3),
        ("Goroutines compared to OS threads are…",
         "Much cheaper; thousands to millions can exist",
         ["Heavier", "Exactly one per thread",
          "Only for I/O"],
         "Goroutines start with small stacks managed by the runtime.",
         "Lightweight by design.", 2),
    ])
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        B(l, "fix-deadlock", "This program deadlocks. Which change fixes it?",
          "ch := make(chan int)\nch <- %d\nfmt.Println(<-ch)" % a,
          "Send from a goroutine (or buffer the channel)",
          ["Close the channel before sending", "Receive twice",
           "Make ch a string channel"],
          "An unbuffered send blocks with no receiver running; a goroutine "
          "sender or a buffer lets it proceed.",
          "Sender and receiver must meet.", diff(li, i))
    bank.truths(l, "goroutine-truths", [
        ("A goroutine is an OS thread.", False,
         "Goroutines are multiplexed onto threads by the runtime.",
         "Lighter than threads.", 3),
        ("Buffered channels decouple sender and receiver up to capacity.",
         True, "Sends block only when the buffer is full.",
         "Capacity is slack.", 3),
        ("Closing a channel twice panics.", True,
         "Double close is a runtime panic.",
         "Close once, by the sender.", 3),
        ("The receiver should close the channel.", False,
         "The sender closes to signal no more values.",
         "Sender closes.", 3),
        ("Data races are caught by go run -race / go test -race.", True,
         "The race detector instruments memory accesses.",
         "-race finds races.", 3),
        ("time.Sleep is a reliable synchronization mechanism.", False,
         "Sleep guesses timing; use channels/WaitGroup instead.",
         "Synchronize, don't sleep.", 2),
        ("A nil channel blocks forever on send and receive.", True,
         "Useful to disable a select case.",
         "Nil channel never ready.", 3),
        ("select without default blocks until a case is ready.", True,
         "It waits like a switch over communication.",
         "Blocks until ready.", 3),
        ("Channels are typed: chan int carries only ints.", True,
         "Channel element type is fixed at creation.",
         "Typed pipes.", 2),
        ("wg.Add(1) inside the goroutine is as safe as before launching.",
         False, "Add must happen before Wait can return; add before go.",
         "Add before launch.", 3),
    ])

    # ---------------- L12 Idiomatic error handling ----------------
    li, l = 11, L[11]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "error-return",
          "func divide(a, b float64) (float64, error) {\n"
          "    if b == 0 {\n        return 0, errors.New(\"division by zero\")\n"
          "    }\n    return a / b, nil\n}\nv, err := divide(%d, 0)\n"
          "fmt.Println(v, err)" % a,
          "0 division by zero",
          ["%d <nil>" % a, "panic", "0 <nil>"],
          "The error branch returns 0 and a non-nil error whose message "
          "prints directly.", "Check err, read its message.", diff(li, i))
        O(l, "error-nil-check",
          "func halve(n int) (int, error) {\n    if n%%2 == 1 {\n"
          "        return 0, errors.New(\"odd\")\n    }\n"
          "    return n / 2, nil\n}\nv, err := halve(%d)\n"
          "if err != nil {\n    fmt.Println(\"bad\")\n} else {\n"
          "    fmt.Println(v)\n}" % (a * 2),
          str(a), ["bad", str(a * 2), "0"],
          "Even input succeeds with nil error, printing %d." % a,
          "err == nil means success.", diff(li, i))
        O(l, "error-wrap-is",
          "var ErrNotFound = errors.New(\"not found\")\n"
          "err := fmt.Errorf(\"load user %d: %%w\", ErrNotFound)\n"
          "fmt.Println(errors.Is(err, ErrNotFound))" % a,
          "true", ["false", "panic", "not found"],
          "%w wraps the sentinel so errors.Is finds it in the chain.",
          "%w preserves the chain.", diff(li, i))
    for i, n in enumerate(NAMES):
        O(l, "errorf-context",
          "err := fmt.Errorf(\"open %s: %%w\", errors.New(\"permission denied\"))"
          "\nfmt.Println(err)" % n.lower(),
          "open %s: permission denied" % n.lower(),
          ["permission denied", "open %s" % n.lower(),
           "open %s: %%w" % n.lower()],
          "Errorf adds context while wrapping the underlying error.",
          "Context prefix plus cause.", diff(li, i))
        O(l, "custom-error",
          "type ValidationError struct{ Field string }\n"
          "func (e *ValidationError) Error() string {\n"
          "    return \"invalid \" + e.Field\n}\n"
          "err := &ValidationError{Field: \"%s\"}\nfmt.Println(err)"
          % n.lower(),
          "invalid %s" % n.lower(),
          ["&{%s}" % n.lower(), "ValidationError", n.lower()],
          "Any type with Error() string satisfies error; printing uses it.",
          "Error() defines the message.", diff(li, i))
        O(l, "errors-as",
          "type ValidationError struct{ Field string }\n"
          "func (e *ValidationError) Error() string { return e.Field }\n"
          "err := fmt.Errorf(\"save: %%w\", &ValidationError{\"%s\"})\n"
          "var ve *ValidationError\n"
          "if errors.As(err, &ve) {\n    fmt.Println(ve.Field)\n}" % n.lower(),
          n.lower(), ["save", "false", "panic"],
          "errors.As unwraps the chain to find a *ValidationError and "
          "assigns it to ve.", "As extracts the typed error.", diff(li, i))
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        O(l, "panic-recover",
          "func f() (msg string) {\n    defer func() {\n"
          "        if r := recover(); r != nil {\n"
          "            msg = \"recovered %d\"\n        }\n    }()\n"
          "    panic(\"boom\")\n}\nfmt.Println(f())" % a,
          "recovered %d" % a, ["boom", "panic: boom", ""],
          "recover in a deferred func stops the panic and can set the "
          "named return value.", "defer + recover catches panic.",
          diff(li, i))
        M(l, "error-design",
          "A library function fails to open a config file. Idiomatic "
          "handling inside the library?",
          "Return a wrapped error: fmt.Errorf(\"open config: %w\", err)",
          ["Panic with the error", "Print it and return nil",
           "Call os.Exit(1)"],
          "Libraries return errors with context; main decides to exit.",
          "Return, don't panic, in libraries.", diff(li, i))
    bank.facts(l, "error-facts", [
        ("What is Go's error type?",
         "An interface with Error() string",
         ["A struct with a code field", "A string alias",
          "An exception class"],
         "error is a one-method interface; any type implementing it "
         "qualifies.", "One-method interface.", 3),
        ("What does err == nil mean?",
         "Success; no error occurred",
         ["The error message is empty", "The function returned nothing",
          "A panic is pending"],
         "Nil error is the success signal by convention.",
         "Nil means OK.", 2),
        ("Difference between %w and %v in fmt.Errorf?",
         "%w wraps for errors.Is/As; %v only formats the message",
         ["They are identical", "%v wraps, %w formats",
          "%w panics on nil"],
         "Only %w preserves the error chain.",
         "%w wraps.", 3),
        ("What is a sentinel error?",
         "A package-level var like io.EOF compared with errors.Is",
         ["An error that panics", "The first error returned",
          "An error with code -1"],
         "Sentinels are predefined values callers can test for.",
         "Named, comparable errors.", 3),
        ("When is panic appropriate?",
         "For unrecoverable programmer errors, not normal failures",
         ["For file-not-found", "Whenever err != nil",
          "In library code generally"],
         "Expected failures are error values; panic is for bugs.",
         "Errors for expected, panic for bugs.", 3),
        ("What does errors.Is do?",
         "Reports whether any error in the chain matches a target",
         ["Compares error strings", "Checks err is non-nil",
          "Wraps an error"],
         "Is walks the Unwrap chain comparing to the target.",
         "Chain-aware equality.", 3),
        ("What does errors.As do?",
         "Finds a chain error assignable to a target type",
         ["Renames an error", "Asserts err != nil",
          "Formats with %w"],
         "As extracts typed errors from the chain.",
         "Typed extraction.", 3),
        ("Why add context when wrapping errors?",
         "So logs show where/why it failed, not just the root cause",
         ["To hide the cause", "Required by compiler",
          "To make errors comparable"],
         "Context like 'open config:' makes failures debuggable.",
         "Context aids debugging.", 2),
        ("What happens to deferred functions during a panic?",
         "They still run as the stack unwinds",
         ["They are skipped", "Only the first runs",
          "They run after program exit"],
         "Defers run during panic unwinding; recover can stop it.",
         "Defers always run.", 3),
        ("log.Fatal vs returning an error from main's helper?",
         "log.Fatal exits immediately (defers skipped); returning lets "
         "main decide",
         ["They are identical", "log.Fatal runs defers",
          "Returning is illegal in main"],
         "Fatal calls os.Exit, skipping deferred cleanup.",
         "Exit skips defers.", 3),
    ])
    for i, a in enumerate([2, 4, 6, 8, 10, 12, 3, 5, 7, 9, 11, 13]):
        B(l, "fix-error-check",
          "This code can panic or misuse a failed result. Fix it:",
          "v, err := divide(%d, 0)\nfmt.Println(v * 2)" % a,
          "Check err != nil before using v",
          ["Ignore err with _", "Wrap in a goroutine",
           "Print err after v"],
          "The error must be handled before trusting v; ignoring it "
          "hides failures.", "Handle err first.", diff(li, i))
    bank.truths(l, "error-truths", [
        ("Go has try/catch exceptions.", False,
         "Errors are values; panic/recover is not exception handling.",
         "Errors as values.", 2),
        ("errors.New creates a simple error value.", True,
         "It returns an error with the given message.",
         "Simplest error constructor.", 2),
        ("%w can wrap only one error per Errorf in older Go; multiple "
         "%w is allowed since 1.20.", True,
         "Go 1.20+ allows multiple %w producing a multi-error.",
         "Multi-wrap since 1.20.", 3),
        ("Comparing wrapped errors with == is reliable.", False,
         "Use errors.Is to walk the chain.",
         "== misses wrapping.", 3),
        ("A typed nil *MyError returned as error is != nil.", True,
         "The interface holds a type, so it is non-nil: classic pitfall.",
         "Typed nil trap.", 3),
        ("recover only works inside a deferred function.", True,
         "Called elsewhere it returns nil and does nothing.",
         "Defer + recover pair.", 3),
        ("Ignoring errors with _ is always fine.", False,
         "It hides failures; justify or handle them.",
         "Blank means deliberate.", 2),
        ("fmt.Errorf with %w returns an error that unwraps.", True,
         "The wrapped error is reachable via Unwrap/Is/As.",
         "Chain preserved.", 3),
        ("Sentinel errors should be compared with errors.Is.", True,
         "Is handles wrapping; == does not.",
         "Is over ==.", 3),
        ("panic in a goroutine can be recovered by another goroutine.",
         False, "recover only works in the panicking goroutine's defers.",
         "Same goroutine only.", 3),
    ])

    # ---------------- L13 Packages & modules ----------------
    li, l = 12, L[12]
    pkgs = ["pricing", "auth", "store", "cache", "mailer", "router",
            "config", "logger", "parser", "billing", "search", "notify"]
    for i, (p, a) in enumerate(zip(pkgs, [5, 10, 15, 20, 8, 12, 3, 7, 9, 11, 14, 6])):
        M(l, "export-rule",
          "In package %s, which identifier can other packages use?" % p,
          "Calculate%d" % a,
          ["calculate%d" % a, "_calculate%d" % a, "calculate_%d" % a],
          "Identifiers starting with a capital letter are exported.",
          "Capital = exported.", diff(li, i))
        O(l, "package-use",
          "package %s\n\nfunc Double(n int) int { return n * 2 }\n"
          "// in main: fmt.Println(%s.Double(%d))" % (p, p, a),
          str(a * 2), nd(a * 2),
          "Imported package members are accessed as pkg.Name.",
          "Package qualifier dot name.", diff(li, i))
        M(l, "import-alias",
          "Two imported packages are both named %s. How do you use both?"
          % p,
          "Alias one: import %s2 \"example.com/other/%s\"" % (p, p),
          ["Import both and hope", "Rename the files",
           "Use dot imports for both"],
          "Import aliases disambiguate colliding package names.",
          "Alias resolves collisions.", diff(li, i))
    bank.facts(l, "module-facts", [
        ("What file defines a Go module and its dependencies?",
         "go.mod", ["go.sum only", "package.json", "main.go"],
         "go.mod declares the module path and required versions.",
         "go.mod is the manifest.", 3),
        ("What does go mod tidy do?",
         "Adds missing and removes unused dependencies in go.mod/go.sum",
         ["Formats all files", "Deletes the module cache",
          "Runs tests"],
         "tidy syncs requirements with actual imports.",
         "Sync deps with imports.", 3),
        ("What is go.sum for?",
         "Checksums verifying downloaded module contents",
         ["Listing packages", "Build flags", "Test results"],
         "go.sum pins cryptographic hashes of dependencies.",
         "Integrity checksums.", 3),
        ("How do you run the program in the current directory?",
         "go run .", ["go exec .", "go start", "run main"],
         "go run . compiles and runs the main package here.",
         "go run dot.", 2),
        ("What does go build produce?",
         "An executable binary (for package main)",
         ["Only object files in cache", "A zip of sources",
          "Documentation"],
         "build compiles packages; main yields a binary.",
         "Binary out.", 2),
        ("What is special about a directory named internal?",
         "Its packages can only be imported within the parent tree",
         ["It is ignored by the compiler", "It holds tests only",
          "It must be package main"],
         "internal restricts import visibility to the enclosing tree.",
         "Import fence.", 3),
        ("What does import _ \"pkg\" do?",
         "Imports for side effects (init) without using its names",
         ["Imports it as blank package", "Deletes the package",
          "Makes it unexported"],
         "Blank imports run init(), e.g. database drivers.",
         "Side-effect import.", 3),
        ("When does a package's init() run?",
         "Before main, after variable initialization, once",
         ["On first function call", "After main returns",
          "At compile time"],
         "init functions run automatically at program startup.",
         "Startup hook.", 3),
        ("What must every Go file start with (after comments)?",
         "A package clause", ["An import block", "func main",
          "A module line"],
         "package name declares which package the file belongs to.",
         "Package clause first.", 2),
        ("Semantic version v2+ of a module requires…",
         "A /v2 suffix in the module path",
         ["A new repository", "go.mod version 2",
          "Nothing special"],
         "Major versions 2+ encode the version in the import path.",
         "/v2 in the path.", 3),
    ])
    for i, p in enumerate(pkgs):
        B(l, "fix-export",
          "main cannot call this function. Which change fixes it?",
          "package %s\n\nfunc calculateTax(amount float64) float64 {\n"
          "    return amount * 0.15\n}" % p,
          "Rename it to CalculateTax (exported)",
          ["Move it to main.go unchanged", "Add import \"fmt\"",
           "Make amount an int"],
          "Lowercase identifiers are unexported; capitalizing exports it.",
          "Capital first letter exports.", diff(li, i))
        M(l, "module-scenario",
          "Your %s package needs a helper only it should use. Best place?"
          % p,
          "An unexported function in the same package",
          ["An exported function everyone can call",
           "A new public module", "Copy-paste it into each caller"],
          "Unexported helpers stay package-private and reusable internally.",
          "Keep helpers unexported.", diff(li, i))
    bank.truths(l, "package-truths", [
        ("All files in a directory must declare the same package "
         "(except _test files).", True,
         "One package per directory is the rule.",
         "Directory = package.", 3),
        ("Exported means starting with a capital letter.", True,
         "Capitalization is Go's visibility mechanism.",
         "Capital exports.", 2),
        ("Circular imports between packages are allowed.", False,
         "Import cycles are compile errors; restructure instead.",
         "No import cycles.", 3),
        ("go vet reports suspicious code like bad Printf verbs.", True,
         "vet catches common mistakes the compiler allows.",
         "vet is the linter-lite.", 3),
        ("gofmt is the standard formatter; gofmt -w rewrites files.",
         True, "Uniform formatting is a Go cultural norm.",
         "Format with gofmt.", 2),
        ("A module can contain many packages.", True,
         "Modules version a tree of packages together.",
         "Module ⊃ packages.", 3),
        ("Dot imports (import . \"fmt\") are idiomatic.", False,
         "They pollute the namespace and are discouraged.",
         "Avoid dot imports.", 3),
        ("init() can be defined multiple times in a package.", True,
         "Multiple init functions run in file order.",
         "Many inits allowed.", 3),
        ("go get adds or updates a dependency.", True,
         "go get pkg@version manages requirements.",
         "get fetches deps.", 3),
        ("Package name must match its directory name.", False,
         "It conventionally does, but the compiler does not require it.",
         "Convention, not rule.", 3),
    ])
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        M(l, "command-choice",
          "You changed imports in %d files and go.mod is stale. Run?" % a,
          "go mod tidy",
          ["go fmt ./...", "go clean -modcache", "go vet ./..."],
          "tidy reconciles go.mod/go.sum with the imports actually used.",
          "Tidy the module.", diff(li, i))

    # ---------------- L14 Implicit interfaces & context ----------------
    li, l = 13, L[13]
    for i, n in enumerate(NAMES):
        O(l, "implicit-interface",
          "type Greeter interface { Greet() string }\n"
          "type English struct{}\n"
          "func (English) Greet() string { return \"Hello %s\" }\n"
          "var g Greeter = English{}\nfmt.Println(g.Greet())" % n,
          "Hello %s" % n, ["compile error: not declared",
                            "Hello", n],
          "English satisfies Greeter implicitly by having Greet(); no "
          "implements keyword exists.", "Method set decides.", diff(li, i))
        O(l, "stringer",
          "type Name string\nfunc (n Name) String() string {\n"
          "    return \"<\" + string(n) + \">\"\n}\n"
          "fmt.Println(Name(\"%s\"))" % n,
          "<%s>" % n, [n, "\"%s\"" % n, "Name(%s)" % n],
          "fmt uses String() (fmt.Stringer) when printing the value.",
          "String() controls printing.", diff(li, i))
        O(l, "type-assertion-ok",
          "var v any = \"%s\"\ns, ok := v.(string)\nfmt.Println(s, ok)" % n,
          "%s true" % n, ["%s false" % n, "panic", " true"],
          "Comma-ok type assertion succeeds for the dynamic type string.",
          "Assert with ok to be safe.", diff(li, i))
    for i, a in enumerate([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]):
        O(l, "type-switch",
          "var v any = %d\nswitch x := v.(type) {\ncase int:\n"
          "    fmt.Println(\"int\", x)\ncase string:\n"
          "    fmt.Println(\"string\", x)\ndefault:\n"
          "    fmt.Println(\"other\")\n}" % a,
          "int %d" % a, ["string %d" % a, "other", "int"],
          "A type switch branches on the dynamic type; x is int here.",
          "Match the dynamic type.", diff(li, i))
        O(l, "context-cancel",
          "ctx, cancel := context.WithCancel(context.Background())\n"
          "cancel()\nselect {\ncase <-ctx.Done():\n"
          "    fmt.Println(\"cancelled %d\")\ndefault:\n"
          "    fmt.Println(\"running\")\n}" % a,
          "cancelled %d" % a, ["running", "deadlock", "cancelled"],
          "cancel() closes the Done channel, so the select case is ready.",
          "Done closes on cancel.", diff(li, i))
    for i, (a, b) in enumerate(PAIRS):
        O(l, "interface-dispatch",
          "type Shape interface { Area() int }\n"
          "type Square struct{ Side int }\n"
          "func (s Square) Area() int { return s.Side * s.Side }\n"
          "var sh Shape = Square{%d}\nfmt.Println(sh.Area())" % (a % 9 + 2),
          str((a % 9 + 2) ** 2), nd((a % 9 + 2) ** 2),
          "Dynamic dispatch calls Square.Area through the interface.",
          "Side squared.", diff(li, i))
        M(l, "interface-design",
          "A function only needs to read bytes sequentially. Accept…",
          "io.Reader (small interface), not a concrete file type",
          ["*os.File specifically", "any and type-assert inside",
           "A struct with all methods"],
          "Accept interfaces, return structs; small interfaces decouple "
          "callers from implementations.",
          "Small interface, big flexibility.", diff(li, i))
    bank.facts(l, "interface-facts", [
        ("How does a type satisfy an interface in Go?",
         "Implicitly, by implementing its methods",
         ["With an implements clause", "By embedding the interface",
          "By registering in init"],
         "No declaration needed; the method set is what counts.",
         "Implicit satisfaction.", 3),
        ("What is the empty interface any?",
         "interface{} — satisfied by every type",
         ["A nil interface only", "An interface with one method",
          "A generic type parameter"],
         "any is an alias for interface{} and holds any value.",
         "any holds anything.", 3),
        ("A nil interface vs an interface holding a typed nil…",
         "The typed-nil interface is != nil",
         ["Both equal nil", "Both panic on comparison",
          "Typed nil equals nil"],
         "Interface equality needs both type and value nil.",
         "Typed nil trap again.", 3),
        ("What does context.Context carry?",
         "Cancellation, deadlines, and request-scoped values",
         ["Database connections", "Global variables",
          "Goroutine IDs"],
         "Context propagates cancellation and deadlines across calls.",
         "Cancellation carrier.", 3),
        ("Where should ctx usually appear in a function signature?",
         "First parameter: func f(ctx context.Context, ...)",
         ["Last parameter", "As a struct field",
          "As a global"],
         "Convention: ctx first, never stored in structs.",
         "ctx first.", 3),
        ("What does context.WithTimeout return?",
         "A derived ctx and a cancel func you must call",
         ["Only a ctx", "A timer channel only",
          "An error"],
         "Always defer cancel() to release resources.",
         "ctx + cancel pair.", 3),
        ("io.Reader's single method is…",
         "Read(p []byte) (n int, err error)",
         ["ReadAll() []byte", "ReadString() string",
          "Scan() bool"],
         "One method makes Reader easy to implement and compose.",
         "Read into a buffer.", 3),
        ("Why define interfaces at the consumer side?",
         "The consumer declares only the methods it needs",
         ["Producers cannot define interfaces",
          "It compiles faster", "Interfaces must live with types"],
         "Small consumer-defined interfaces keep coupling low.",
         "Consumer defines needs.", 3),
        ("What happens on a failed single-value type assertion v.(string)?",
         "It panics",
         ["Returns \"\"", "Returns nil, false", "Compile error"],
         "Use comma-ok form to avoid the panic.",
         "Assert safely with ok.", 3),
        ("context.Background() is used as…",
         "The root context in main/tests",
         ["A cancelled context", "A value carrier only",
          "A replacement for cancel"],
         "Background is the empty root from which others derive.",
         "Root of the tree.", 3),
    ])
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]):
        B(l, "fix-interface",
          "This fails: Square does not implement Shape. Why and fix?",
          "type Shape interface { Area() int }\n"
          "type Square struct{ Side int }\n"
          "func (s *Square) Area() int { return s.Side * s.Side }\n"
          "var sh Shape = Square{%d}" % a,
          "Use Square value receiver, or assign &Square{%d}" % a,
          ["Add implements Shape", "Rename Area to area",
           "Make Side exported (it already is)"],
          "Only *Square has Area in its method set; a Square value does "
          "not satisfy Shape.", "Pointer method set vs value.", diff(li, i))
    bank.truths(l, "interface-truths", [
        ("Go interfaces are satisfied implicitly.", True,
         "No implements keyword exists.", "Method set decides.", 3),
        ("Bigger interfaces are generally better design.", False,
         "Small interfaces compose; 'the bigger the interface, the "
         "weaker the abstraction'.", "Small is strong.", 3),
        ("any and interface{} are the same type.", True,
         "any is an alias introduced in Go 1.18.", "Alias, not new type.", 3),
        ("Storing context.Context in a struct is idiomatic.", False,
         "Pass ctx as a parameter instead.", "ctx flows as argument.", 3),
        ("ctx.Err() returns context.Canceled or DeadlineExceeded.", True,
         "Err explains why Done closed.", "Reason for cancellation.", 3),
        ("A type switch can bind the asserted value per case.", True,
         "switch x := v.(type) gives x the case's type.",
         "Typed binding per case.", 3),
        ("Interface values hold a (type, value) pair.", True,
         "Dynamic type plus dynamic value.", "Pair under the hood.", 3),
        ("Calling a method on a nil interface panics.", True,
         "No dynamic type means no method to call.",
         "Nil interface, no dispatch.", 3),
        ("context.WithValue is for passing optional dependencies.", False,
         "It is for request-scoped data, not dependency injection.",
         "Values, not services.", 3),
        ("fmt.Stringer requires a String() string method.", True,
         "fmt checks for it when formatting.", "String() hooks fmt.", 3),
    ])

    # ---------------- L15 Table-driven tests ----------------
    li, l = 14, L[14]
    for i, (a, b) in enumerate(PAIRS):
        M(l, "table-test-design",
          "Testing Add for cases (%d,%d) and more. Best structure?" % (a, b),
          "A slice of {a, b, want} cases looped with t.Run subtests",
          ["One Test function per case, copy-pasted",
           "Print results and eyeball them",
           "A single case is enough"],
          "Table-driven tests keep cases as data and name subtests "
          "for clear failures.", "Cases as data.", diff(li, i))
        O(l, "test-assert-logic",
          "cases := []struct{ name string; got, want int }{"
          "{\"add\", Add(%d, %d), %d}}\n"
          "for _, tc := range cases {\n"
          "    if tc.got != tc.want {\n"
          "        fmt.Println(tc.name, \"FAIL\")\n    } else {\n"
          "        fmt.Println(tc.name, \"ok\")\n    }\n}"
          % (a, b, a + b), "add ok", ["add FAIL", "ok", "FAIL"],
          "Equal got/want means the assertion passes silently in real "
          "tests (t.Errorf only fires on mismatch).",
          "Match means pass.", diff(li, i))
    bank.facts(l, "testing-facts", [
        ("Test functions must be named…",
         "TestXxx(t *testing.T) in _test.go files",
         ["testXxx()", "Test_Xxx() int", "CheckXxx(t)"],
         "The testing package discovers TestXxx with that signature.",
         "Test prefix + *testing.T.", 3),
        ("t.Errorf vs t.Fatalf difference?",
         "Errorf marks failure and continues; Fatalf stops the test",
         ["Fatalf continues, Errorf stops", "Identical",
          "Fatalf only logs"],
         "Fatalf calls runtime.Goexit for that test goroutine.",
         "Fatal stops, Error continues.", 3),
        ("What does t.Run do?",
         "Runs a named subtest, selectable with -run TestX/name",
         ["Runs the test in parallel", "Retries the test",
          "Benchmarks the case"],
         "Subtests give per-case names and isolation.",
         "Named subtests.", 3),
        ("What does t.Helper() do?",
         "Marks a helper so failures report the caller's line",
         ["Runs setup code", "Skips the test",
          "Makes the test parallel"],
         "Helper improves failure locations in shared assertions.",
         "Better line numbers.", 3),
        ("How do you run only tests matching Add?",
         "go test -run Add ./...",
         ["go test --only Add", "go run -test Add",
          "go test -filter Add"],
         "-run takes a regex matched against test names.",
         "-run regex.", 3),
        ("What does go test -count=1 do?",
         "Disables test result caching",
         ["Runs each test once per CPU", "Limits to one package",
          "Counts assertions"],
         "Fresh run instead of cached pass.",
         "Bypass the cache.", 3),
        ("t.Parallel() does what?",
         "Lets the test run concurrently with other parallel tests",
         ["Runs subtests in order", "Uses all CPUs for one test",
          "Retries on failure"],
         "Parallel tests pause until sequential ones finish, then run "
         "together.", "Opt-in concurrency.", 3),
        ("Where do external test packages put tests?",
         "package foo_test in the same directory",
         ["A tests/ folder only", "package main",
          "They are not allowed"],
         "foo_test tests the public API as a consumer would.",
         "Black-box test package.", 3),
        ("What does go test -cover report?",
         "Percentage of statements covered by tests",
         ["Number of test files", "Lines of test code",
          "Race conditions"],
         "Coverage shows which code tests exercise.",
         "Statement coverage.", 3),
        ("Fuzz tests are named and run how?",
         "FuzzXxx(f *testing.F); go test -fuzz=FuzzXxx",
         ["TestFuzzXxx; go fuzz", "FuzzXxx(t *testing.T)",
          "They run with go vet"],
         "Fuzzing mutates seed inputs to find crashes.",
         "Fuzz prefix + -fuzz flag.", 3),
    ])
    for i, (a, b) in enumerate(PAIRS):
        B(l, "fix-test",
          "This test never fails even when Add is wrong. Fix it:",
          "func TestAdd(t *testing.T) {\n"
          "    want := %d\n"
          "    if got := Add(%d, %d); got != want {\n"
          "        fmt.Println(\"wrong\", got)\n    }\n}" % (a + b, a, b),
          "Report via t.Errorf(\"got %d, want %d\", got, want)",
          ["Print louder with log.Println", "Add t.Skip()",
           "Rename the test to CheckAdd"],
          "fmt.Println does not fail a test; t.Errorf marks it failed.",
          "Fail through t, not fmt.", diff(li, i))
        M(l, "test-scenario",
          "A table case fails only sometimes depending on map order. "
          "Best fix in the code under test or test?",
          "Sort keys before output (or compare as sets) to make it "
          "deterministic",
          ["Re-run until it passes", "Add time.Sleep",
           "Delete the case"],
          "Flaky tests usually signal nondeterminism; fix the source, "
          "not the symptom.", "Determinism first.", diff(li, i))
    bank.truths(l, "testing-truths", [
        ("Test files end in _test.go and are excluded from builds.", True,
         "They compile only under go test.", "Test-only files.", 3),
        ("A test with no t.Error calls passes.", True,
         "Passing is the absence of reported failures.",
         "Silent = pass.", 3),
        ("t.Fatalf can be called safely from any goroutine.", False,
         "Fatal must run in the test's own goroutine; Error is safe.",
         "Fatal is goroutine-bound.", 3),
        ("Subtests can be run individually with -run.", True,
         "-run TestX/subname selects one case.", "Slash selects subtest.", 3),
        ("Table-driven tests make adding cases cheap.", True,
         "One more row in the slice.", "Data-driven cases.", 2),
        ("go test caches passing results by default.", True,
         "Use -count=1 to force a fresh run.", "Cached passes.", 3),
        ("Example functions (ExampleXxx) are verified by output comment.",
         True, "// Output: comments are checked and shown in docs.",
         "Executable docs.", 3),
        ("Mocking every dependency is required for unit tests.", False,
         "Fakes and real small components often beat mocks.",
         "Test behavior, not wiring.", 3),
        ("t.Cleanup registers teardown run after the test.", True,
         "Cleanup runs LIFO even on failure.", "Deferred teardown.", 3),
        ("Race detector runs with go test -race.", True,
         "It flags unsynchronized concurrent access.",
         "-race in tests.", 3),
    ])
    for i, a in enumerate([60, 65, 70, 75, 80, 85, 90, 55, 50, 95, 72, 88]):
        M(l, "coverage-scenario",
          "Coverage is %d%% but a critical error path is untested. "
          "Best next step?" % a,
          "Add a table case forcing that error path and asserting handling",
          ["Chase 100% with trivial getter tests",
           "Delete the error path", "Lower the coverage gate"],
          "Coverage is a guide; untested critical paths matter more "
          "than the percentage.", "Risk over percentage.", diff(li, i))

    # ---------------- L16 Benchmarks & optimization ----------------
    li, l = 15, L[15]
    for i, (a, b) in enumerate(PAIRS):
        M(l, "benchmark-design",
          "Benchmarking Join over %d strings. Correct skeleton?" % (a * 10),
          "func BenchmarkJoin(b *testing.B) { for i := 0; i < b.N; i++ "
          "{ Join(parts) } }",
          ["func BenchmarkJoin(t *testing.T) { Join(parts) }",
           "func BenchmarkJoin(b *testing.B) { Join(parts) }",
           "func TestJoin(b *testing.B) { for i := 0; i < 100; i++ {} }"],
          "Benchmarks loop b.N times; the framework calibrates N.",
          "Loop to b.N.", diff(li, i))
        O(l, "builder-join",
          "var sb strings.Builder\nfor i := 0; i < %d; i++ {\n"
          "    sb.WriteString(\"go\")\n}\nfmt.Println(sb.Len())" % a,
          str(a * 2), nd(a * 2),
          "Each WriteString adds 2 bytes; %d writes give Len %d."
          % (a, a * 2), "Builder accumulates length.", diff(li, i))
    bank.facts(l, "bench-facts", [
        ("How do you run benchmarks?",
         "go test -bench=. (add -benchmem for allocations)",
         ["go bench ./...", "go run -bench", "go test -run=Bench"],
         "Benchmarks run via go test with -bench regex.",
         "-bench flag.", 3),
        ("What does b.N represent?",
         "Iteration count chosen by the framework for stable timing",
         ["Number of CPUs", "Nanoseconds budget", "Test cases"],
         "The framework scales N until timing is reliable.",
         "Calibrated iterations.", 3),
        ("What does -benchmem report?",
         "Bytes allocated and allocations per operation",
         ["Peak RSS", "GC pause time", "Binary size"],
         "B/op and allocs/op guide allocation optimization.",
         "Allocations per op.", 3),
        ("Why is strings.Builder faster than += in a loop?",
         "It grows one buffer amortized instead of copying each time",
         ["It uses goroutines", "It skips bounds checks",
          "Strings become mutable"],
         "Repeated += copies the whole string each iteration: O(n^2).",
         "Amortized growth wins.", 3),
        ("What does pprof provide?",
         "CPU/heap profiles showing where time and memory go",
         ["Code formatting", "Dependency graphs",
          "Test coverage"],
         "Profile before optimizing; pprof shows hot spots.",
         "Measure, then optimize.", 3),
        ("Escape analysis decides…",
         "Whether a value can live on the stack or must heap-allocate",
         ["Goroutine scheduling", "Inlining only",
          "GC frequency"],
         "Values escaping the function allocate on the heap.",
         "Stack vs heap.", 3),
        ("How do you see escape decisions?",
         "go build -gcflags='-m'",
         ["go vet -escape", "go test -benchmem",
          "GODEBUG=escape=1"],
         "-m prints inlining and escape diagnostics.",
         "-gcflags=-m.", 3),
        ("b.ResetTimer() is used to…",
         "Exclude setup time from the measurement",
         ["Restart the benchmark", "Reset b.N to 1",
          "Clear allocations"],
         "Call after expensive setup, before the loop.",
         "Setup not measured.", 3),
        ("Preallocating a slice with known capacity helps by…",
         "Avoiding repeated growth copies and allocations",
         ["Making append thread-safe", "Sorting elements",
          "Reducing element size"],
         "One allocation instead of many.",
         "Allocate once.", 3),
        ("The first rule of optimization in Go is…",
         "Profile first; optimize the measured hot spot",
         ["Rewrite in assembly", "Add goroutines everywhere",
          "Remove all interfaces"],
         "Guessing wastes effort; data points to the bottleneck.",
         "Measure first.", 3),
    ])
    for i, a in enumerate([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]):
        B(l, "fix-benchmark",
          "This benchmark reports nonsense (near-zero, unstable). Fix it:",
          "func BenchmarkJoin(b *testing.B) {\n"
          "    parts := make([]string, %d)\n"
          "    _ = strings.Join(parts, \",\")\n}" % a,
          "Loop the work b.N times: for i := 0; i < b.N; i++ { ... }",
          ["Rename it TestJoin", "Add b.Parallel() only",
           "Print b.N"],
          "Without the b.N loop the framework cannot calibrate or "
          "measure per-operation cost.", "Benchmarks must loop b.N.",
          diff(li, i))
        M(l, "optimization-scenario",
          "Profiling shows %d%% of time in string concatenation in a "
          "loop. Best fix?" % (a % 60 + 30),
          "Switch to strings.Builder (with Grow if size is known)",
          ["Add more goroutines", "Increase GOMAXPROCS",
           "Cache the binary"],
          "Builder avoids quadratic copying; Grow preallocates.",
          "Builder beats += loops.", diff(li, i))
    bank.truths(l, "bench-truths", [
        ("Benchmark results include ns/op.", True,
         "Nanoseconds per operation is the headline metric.",
         "ns/op headline.", 3),
        ("Allocations always dominate performance.", False,
         "Only profiling tells; CPU or I/O may dominate.",
         "Profile, don't assume.", 3),
        ("strings.Join is efficient for joining a slice of strings.",
         True, "It precomputes total length and allocates once.",
         "Join allocates once.", 3),
        ("Converting []byte to string always copies.", False,
         "The compiler optimizes some cases (map lookups, comparisons).",
         "Optimized conversions exist.", 3),
        ("sync.Pool can reduce allocation pressure for reusable objects.",
         True, "Pooling reuses buffers across operations.",
         "Reuse via Pool.", 3),
        ("Inlining small functions removes call overhead.", True,
         "The compiler inlines eligible small functions.",
         "Small funcs inline.", 3),
        ("GOMAXPROCS defaults to the number of logical CPUs.", True,
         "Since Go 1.5 it defaults to NumCPU.",
         "Defaults to CPUs.", 3),
        ("Benchmarks should consume results to avoid dead-code "
         "elimination.", True,
         "Assign to a package-level sink so work is not optimized away.",
         "Sink the result.", 3),
        ("Amdahl's law limits parallel speedup by the serial fraction.",
         True, "Serial parts cap total gains.",
         "Serial fraction rules.", 3),
        ("go test -cpuprofile writes a CPU profile for pprof.", True,
         "Then go tool pprof analyzes it.",
         "Profile flags built in.", 3),
    ])
    for i, a in enumerate([4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]):
        O(l, "prealloc-len",
          "s := make([]int, 0, %d)\nfor i := 0; i < %d; i++ {\n"
          "    s = append(s, i)\n}\nfmt.Println(len(s), cap(s))" % (a, a),
          "%d %d" % (a, a),
          ["%d %d" % (a, a * 2), "0 %d" % a, "%d 0" % a],
          "Appending exactly the preallocated capacity: len=cap=%d, "
          "no reallocation." % a,
          "Fill exactly to capacity.", diff(li, i))

    # Extra families for L15/L16 depth.
    li, l = 14, L[14]
    for i, (a, b) in enumerate(PAIRS):
        O(l, "subtest-name",
          "name := fmt.Sprintf(\"add_%%d_%%d\", %d, %d)\nfmt.Println(name)"
          % (a, b),
          "add_%d_%d" % (a, b),
          ["add %d %d" % (a, b), "add_%d" % a, "TestAdd"],
          "Descriptive subtest names make -run selection and failure "
          "output clear.", "Name encodes the case.", diff(li, i))
        B(l, "fix-parallel-capture",
          "Parallel subtests all see the last case (pre-1.22 style bug "
          "pattern). Robust fix?",
          "for _, tc := range cases {\n    t.Run(tc.name, func(t "
          "*testing.T) {\n        t.Parallel()\n"
          "        check(tc) // tc shared\n    })\n} // case %d" % a,
          "Shadow per iteration: tc := tc (or pass tc as parameter)",
          ["Remove t.Parallel and keep sharing",
           "Add time.Sleep in each subtest", "Rename tc to testCase"],
          "Each parallel subtest needs its own copy of the case value; "
          "shadowing (automatic in Go 1.22+) isolates them.",
          "Per-iteration copy.", diff(li, i))
    li, l = 15, L[15]
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]):
        O(l, "strings-repeat",
          "s := strings.Repeat(\"go\", %d)\nfmt.Println(len(s))" % a,
          str(a * 2), nd(a * 2),
          "Repeat builds the string in one allocation: %d copies of "
          "2 bytes = %d." % (a, a * 2), "Copies times length.", diff(li, i))
        M(l, "alloc-scenario",
          "A hot function allocates a %d-byte buffer per call. "
          "First optimization to try?" % (a * 512),
          "Reuse buffers via sync.Pool or a caller-provided buffer",
          ["Rewrite in assembly immediately",
           "Disable the GC with GOGC=off in production",
           "Add a mutex around allocation"],
          "Buffer reuse cuts allocation and GC pressure in hot paths.",
          "Reuse, don't reallocate.", diff(li, i))

    # Late-lesson topic depth: hand-written API-focused families.
    li, l = 13, L[13]
    for i, (code, correct, distractors, expl) in enumerate([
        ("ctx, cancel := context.WithCancel(context.Background())\n"
         "cancel()\nfmt.Println(ctx.Err())",
         "context canceled", ["<nil>", "context deadline exceeded", "panic"],
         "After cancel(), ctx.Err() reports context.Canceled."),
        ("ctx, cancel := context.WithTimeout(context.Background(), -time.Second)\n"
         "defer cancel()\n<-ctx.Done()\nfmt.Println(ctx.Err())",
         "context deadline exceeded", ["context canceled", "<nil>", "timeout"],
         "An already-expired deadline closes Done with DeadlineExceeded."),
        ("type ctxKey string\n"
         "ctx := context.WithValue(context.Background(), ctxKey(\"user\"), \"Mina\")\n"
         "fmt.Println(ctx.Value(ctxKey(\"user\")))",
         "Mina", ["<nil>", "user", "panic"],
         "WithValue carries request-scoped values; unexported key types avoid collisions."),
        ("r := strings.NewReader(\"go interfaces\")\n"
         "b, _ := io.ReadAll(r)\nfmt.Println(string(b))",
         "go interfaces", ["[103 111]", "go", "error"],
         "io.ReadAll drains any io.Reader into bytes."),
        ("var w io.Writer = &strings.Builder{}\n"
         "fmt.Fprint(w, \"via writer\")\nfmt.Println(w)",
         "via writer", ["&{via writer}", "<nil>", "compile error"],
         "fmt.Fprint writes to any io.Writer; Builder's String method prints contents."),
        ("type Stringer interface{ String() string }\n"
         "var s Stringer\nfmt.Println(s == nil)",
         "true", ["false", "panic", "compile error"],
         "A zero interface value is nil in both type and value."),
        ("ctx := context.Background()\n"
         "select {\ncase <-ctx.Done():\n    fmt.Println(\"done\")\n"
         "default:\n    fmt.Println(\"active\")\n}",
         "active", ["done", "deadlock", "panic"],
         "Background context is never canceled; Done never fires."),
        ("var v any = 42\nn, ok := v.(int)\nfmt.Println(n, ok)",
         "42 true", ["0 false", "panic", "42 false"],
         "Comma-ok assertion extracts the dynamic int value."),
    ]):
        O(l, "context-io-api", code, correct, distractors, expl,
          "Trace the API call.", diff(li, i))
    bank.facts(l, "context-facts2", [
        ("Why pass ctx as the first parameter?",
         "Convention makes cancellation flow visible in signatures",
         ["Compiler requirement", "It must be stored in structs",
          "For performance"],
         "ctx first, never stored in a struct, is the Go convention.",
         "ctx first by convention.", 3),
        ("context.WithValue should carry…",
         "Request-scoped data (trace IDs, auth), not optional parameters",
         ["Database handles", "Function arguments generally",
          "Configuration structs"],
         "Values are for request scope, not dependency injection.",
         "Request scope only.", 3),
        ("A typed nil pointer stored in an interface is…",
         "Non-nil as an interface (type present, value nil)",
         ["Equal to nil", "A compile error", "Automatically unwrapped"],
         "Classic pitfall: return nil explicitly for error interfaces.",
         "Typed nil trap.", 3),
        ("Accept interfaces, return structs means…",
         "Parameters are small interfaces; results are concrete types",
         ["Return interfaces always", "Accept structs only",
          "Avoid interfaces"],
         "Callers stay decoupled; constructors stay concrete.",
         "Small in, concrete out.", 3),
        ("context.AfterFunc runs a function…",
         "When the context is canceled, in its own goroutine",
         ["Before main", "On every request", "At compile time"],
         "Useful for cleanup tied to cancellation.", "Cancel callback.", 3),
        ("errgroup (golang.org/x/sync) adds…",
         "WaitGroup-like coordination with first-error propagation and cancel",
         ["A new channel type", "Automatic retries", "A mutex"],
         "errgroup ties goroutine lifecycles to context cancellation.",
         "Group with errors.", 3),
        ("io.Copy(dst, src) copies until…",
         "EOF or error, returning bytes written",
         ["Buffer full", "One chunk only", "Context cancel only"],
         "Streaming copy between Reader and Writer.", "Copy until EOF.", 3),
        ("Defining an interface with one method is preferred because…",
         "Small interfaces are easier to satisfy and fake",
         ["Compiler limit", "Methods are expensive", "Reflection"],
         "io.Reader/Writer/Stringer are the model.", "Small is strong.", 3),
    ])
    li, l = 14, L[14]
    for i, (code, correct, distractors, expl) in enumerate([
        ("cases := []struct{ name string; in, want int }{"
         "{\"double\", 2, 4}, {\"zero\", 0, 0}}\n"
         "for _, tc := range cases {\n"
         "    fmt.Println(tc.name, tc.in*2 == tc.want)\n}",
         "double true\nzero true", ["double false\nzero true", "true", "zero true\ndouble true"],
         "Table cases run in slice order, each named for -run selection."),
        ("func assertEqual(t *testing.T, got, want int) {\n"
         "    t.Helper()\n    if got != want {\n"
         "        t.Errorf(\"got %d, want %d\", got, want)\n    }\n}\n"
         "// in test: assertEqual(t, Add(2, 3), 5); fmt.Println(\"checked\")",
         "checked", ["FAIL", "panic", "got 5, want 5"],
         "t.Helper marks the helper so failures point at the caller; "
         "equal values report nothing."),
        ("fmt.Println(testing.Short()) // with go test -short",
         "true", ["false", "compile error", "panic"],
         "testing.Short reports whether -short was passed, to skip slow tests."),
        ("names := []string{\"add/positive\", \"add/negative\"}\n"
         "fmt.Println(strings.Join(names, \",\"))",
         "add/positive,add/negative", ["add/positive add/negative", "add", "compile error"],
         "Subtest names use slashes for hierarchy in -run patterns."),
    ]):
        O(l, "table-test-api", code, correct, distractors, expl,
          "Trace the test API.", diff(li, i))
    bank.facts(l, "testing-facts2", [
        ("t.Error/t.Errorf vs t.Fatal/t.Fatalf?",
         "Error marks failure and execution continues; Fatal stops the test",
         ["Error stops the test", "Fatal continues", "Identical"],
         "Use Fatal when continuing is meaningless (setup failure); "
         "Error to report multiple mismatches.",
         "Error continues, Fatal stops.", 3),
        ("t.Setenv(key, value) does what?",
         "Sets an env var for the test and restores it after",
         ["Sets it permanently", "Reads env", "Fails if unset"],
         "Cleanup is automatic via t.Cleanup.", "Scoped env var.", 3),
        ("t.TempDir() returns…",
         "A fresh temp directory removed after the test",
         ["The system temp root", "A file", "A cached dir"],
         "Isolated filesystem state per test.", "Isolated temp dir.", 3),
        ("The testdata directory is…",
         "Ignored by the go tool; conventional home for test fixtures",
         ["Compiled into the binary", "For benchmarks only",
          "Deleted by go test"],
         "Golden files and fixtures live in testdata/.", "Fixture home.", 3),
        ("go test -shuffle=on helps find…",
         "Order-dependent tests by randomizing execution order",
         ["Slow tests", "Race conditions only", "Coverage gaps"],
         "Shuffling exposes hidden inter-test dependencies.",
         "Expose order dependence.", 3),
        ("go test -failfast stops…",
         "After the first failing test",
         ["Before running tests", "At compile errors only",
          "After all packages"],
         "Fast feedback in large suites.", "Stop at first failure.", 3),
        ("Golden file testing compares output against…",
         "A stored expected file, updated with an -update flag pattern",
         ["Random data", "The previous run in memory", "Coverage"],
         "Review diffs when goldens change.", "Stored expected output.", 3),
        ("TestMain(m *testing.M) allows…",
         "Setup/teardown around the whole package's tests via m.Run()",
         ["Renaming tests", "Skipping compilation", "Parallel main"],
         "One TestMain per package controls the test binary.",
         "Package-level setup.", 3),
    ])
    li, l = 15, L[15]
    for i, (code, correct, distractors, expl) in enumerate([
        ("parts := []string{\"go\", \"bench\", \"mark\"}\n"
         "fmt.Println(len(strings.Join(parts, \"-\")))",
         "13", ["12", "11", "3"],
         "Join allocates once with exact total length: 2+1+5+1+4=13."),
        ("var buf bytes.Buffer\nbuf.WriteString(\"profile\")\n"
         "fmt.Println(buf.Len())",
         "7", ["8", "0", "profile"],
         "bytes.Buffer accumulates without repeated string copying."),
        ("s := make([]int, 0, 128)\nfor i := 0; i < 128; i++ {\n"
         "    s = append(s, i)\n}\nfmt.Println(len(s), cap(s))",
         "128 128", ["128 256", "0 128", "128 0"],
         "Filling exactly the preallocated capacity avoids reallocation."),
        ("var sb strings.Builder\nsb.Grow(64)\nsb.WriteString(\"hot\")\n"
         "fmt.Println(sb.Len(), sb.Cap() >= 64)",
         "3 true", ["64 true", "3 false", "0 true"],
         "Grow reserves buffer capacity up front; Len is bytes written."),
    ]):
        O(l, "perf-api", code, correct, distractors, expl,
          "Trace the API.", diff(li, i))
    bank.facts(l, "bench-facts2", [
        ("benchstat is used to…",
         "Compare benchmark runs statistically (old vs new)",
         ["Run benchmarks", "Profile CPU", "Format code"],
         "Multiple -count runs plus benchstat prove improvements.",
         "Statistical comparison.", 3),
        ("go test -bench=. -count=10 helps by…",
         "Repeating benchmarks to reduce measurement noise",
         ["Running tests 10x", "Using 10 CPUs", "Caching results"],
         "Repeat and compare distributions, not single runs.",
         "Repeat for stability.", 3),
        ("CPU profile vs heap profile in pprof?",
         "CPU shows time hot spots; heap shows allocation sites",
         ["Identical", "Heap shows goroutines", "CPU shows memory"],
         "Choose the profile matching the bottleneck.", "Time vs memory.", 3),
        ("A benchmark sink (package-level var) prevents…",
         "Dead-code elimination of the measured work",
         ["GC pauses", "Inlining", "Race conditions"],
         "Assign results to a sink so the compiler keeps the work.",
         "Sink the result.", 3),
        ("Escape analysis moving a value to heap happens when…",
         "It outlives the function (returned pointer, interface, closure)",
         ["It is large only", "It is a struct", "Always for slices"],
         "Check with -gcflags=-m when allocations surprise.",
         "Outlives means heap.", 3),
        ("sync.Pool is appropriate for…",
         "Reusing temporary buffers/objects across operations",
         ["Shared mutable state", "Connection pooling with lifecycle",
          "Caching forever"],
         "Pool items may be dropped at GC; no guarantees.", "Reusable temporaries.", 3),
        ("b.RunParallel benchmarks…",
         "Concurrent throughput across goroutines",
         ["Sequential latency", "Compile time", "Memory only"],
         "For contention-sensitive code paths.", "Parallel throughput.", 3),
        ("Premature micro-optimization risk is…",
         "Complexity without measured benefit; profile first",
         ["Slower compile only", "More allocations always",
          "None"],
         "Measure, optimize hot spot, re-measure.", "Profile first.", 3),
    ])

    # Scenario MC families (2 per lesson) for type balance.
    MC = [
      [("{name} must print a report line ending with a newline. Best call?",
        "fmt.Println(report)", ["fmt.Print(report)", "print(report)", "fmt.Sprintf(report)"],
        "Println appends the newline.", "ln means line."),
       ("Printing {n} values separated by spaces on one line: best call?",
        "fmt.Println(a, b, c)", ["fmt.Print(a, b, c) with manual spaces everywhere", "fmt.Println(a+b+c)", "log.Println(a) only"],
        "Println separates operands with spaces.", "Operands, not concatenation."),
       ("{name} sees quotes around printed text. Likely cause?",
        "The string itself contains quote characters (or %q was used)",
        ["Println adds quotes", "fmt is in debug mode", "The terminal adds them"],
        "Println prints contents only; quotes come from the data or %q.", "Quotes are data."),
       ("Which writes to stderr instead of stdout?",
        "fmt.Fprintln(os.Stderr, msg)", ["fmt.Println(msg)", "fmt.Print(msg)", "fmt.Sprintf(msg)"],
        "Fprintln takes the destination writer.", "F = writer argument.")],
      [("{name} declares a counter inside a function, type inferred. Syntax?",
        "count := 0", ["int count = 0", "count = 0 (undeclared)", "var count := 0"],
        ":= declares with inference inside functions.", "Colon-equals declares."),
       ("A package-level variable must use which form?",
        "var total int", ["total := 0", "int total", "total = 0"],
        ":= is function-local only.", "Package level needs var."),
       ("{name} gets 'declared and not used' for x. Fix?",
        "Use x, or assign to _ if intentionally discarded",
        ["Add a semicolon", "Make x a constant", "Move x to package level unchanged"],
        "Unused locals are compile errors.", "Use it or blank it."),
       ("Swapping {n} and another variable idiomatically?",
        "a, b = b, a", ["a = b; b = a", "swap(a, b) builtin", "a ^= b only"],
        "Multiple assignment swaps without a temp.", "Simultaneous assignment.")],
      [("Formatting a price with exactly two decimals for {name}?",
        "fmt.Sprintf(\"%.2f\", price)", ["fmt.Sprintf(\"%f\", price)", "fmt.Sprintf(\"%d\", price)", "fmt.Sprintf(\"%v.2\", price)"],
        "%.2f fixes two decimal places.", "Precision after the dot."),
       ("Padding an ID to {n} digits with leading zeros?",
        "fmt.Sprintf(\"%0*d\", width, id) style zero-pad verb",
        ["fmt.Sprintf(\"%s\", id)", "strings.Repeat only", "fmt.Println(id)"],
        "The 0 flag zero-pads numeric fields.", "Zero flag pads."),
       ("Building a message string without printing it?",
        "fmt.Sprintf(...)", ["fmt.Printf(...)", "fmt.Println(...)", "fmt.Scanf(...)"],
        "Sprintf returns the string.", "S for string."),
       ("go vet flags a Printf call in {name}'s code. Likely issue?",
        "Verb/argument type or count mismatch",
        ["Missing newline", "Too many arguments always", "Printf is deprecated"],
        "vet checks format strings against arguments.", "Verbs must match args.")],
      [("Checking whether {name}'s score is in [10, 20)?",
        "if score >= 10 && score < 20", ["if 10 <= score < 20", "if score in 10..20", "if score >= 10 || score < 20"],
        "Go needs both comparisons joined by &&.", "Two tests, ANDed."),
       ("A condition must be true when a flag is off?",
        "if !enabled { ... }", ["if enabled == false == true", "unless enabled", "if not enabled"],
        "! negates a bool.", "Bang negates."),
       ("Many branches on one status string: prefer?",
        "switch status { case ... }", ["Nested ifs five deep", "goto labels", "A map of bools only"],
        "switch fits one value, many cases.", "One value, many cases."),
       ("Guard clause style for invalid input in {name}'s function?",
        "if invalid { return err } early, then happy path unindented",
        ["Wrap everything in else", "Panic on invalid", "Ignore invalid input"],
        "Early returns keep the happy path flat.", "Fail fast, flat code.")],
      [("Iterating {name}'s slice with index and value?",
        "for i, v := range items", ["for v in items", "foreach items", "for i := range items only"],
        "range yields index and value.", "range is the form."),
       ("Looping until a channel closes?",
        "for v := range ch", ["for ch { }", "while open(ch)", "for i := 0; ; i++ with sleep"],
        "Range over channel ends on close.", "Close ends range."),
       ("Skipping negative values while summing?",
        "if v < 0 { continue }", ["if v < 0 { break }", "if v < 0 { return }", "goto next"],
        "continue skips one iteration.", "Skip, not exit."),
       ("Breaking out of nested loops searching a grid?",
        "Labeled break: break Search", ["break break", "return from main", "panic and recover"],
        "Labels target the outer loop.", "Label the outer loop.")],
      [("A function returns a value and possibly failure. Signature?",
        "func f() (T, error)", ["func f() (error, T)", "func f() T // panics", "func f() (T, bool) always"],
        "Error last is the convention.", "Error goes last."),
       ("{name} needs cleanup on every return path. Use?",
        "defer cleanup()", ["Copy cleanup before each return", "A goroutine", "goto end"],
        "defer runs at function exit.", "Defer the cleanup."),
       ("Passing a callback that transforms ints?",
        "func apply(f func(int) int, x int) int",
        ["func apply(f string, x int)", "Callbacks are impossible", "Use interface{} always"],
        "Function types are first-class parameters.", "Func type as parameter."),
       ("Variable number of tags for {name}'s function?",
        "func tag(names ...string)", ["func tag(names []string) only way", "func tag(names ...)", "Overload per count"],
        "Variadic parameters accept any count.", "...T is variadic.")],
      [("Appending {n} items to a slice correctly?",
        "s = append(s, items...)", ["append(s, items)", "s += items", "s.push(items)"],
        "Keep append's result; spread slices with ...", "Assign the result."),
       ("Last element of a non-empty slice?",
        "s[len(s)-1]", ["s[len(s)]", "s[-1]", "s.last()"],
        "Indexes are 0..len-1.", "len-1 is last."),
       ("Checking a slice is empty?",
        "len(s) == 0 (works for nil too)", ["s == nil only", "cap(s) == 0 only", "s == []int{}"],
        "len covers nil and empty.", "Length test covers both."),
       ("Copying {name}'s slice to modify independently?",
        "slices.Clone(s)", ["t := s", "t := s[:]", "t := &s"],
        "Clone copies the backing array.", "Clone for independence.")],
      [("A method must mutate its receiver. Receiver type?",
        "Pointer receiver *T", ["Value receiver T", "Interface receiver", "No receiver"],
        "Pointer receivers mutate the original.", "Pointer to mutate."),
       ("{name} has a huge struct passed around read-only. Prefer?",
        "Pass *T to avoid copies (mind aliasing)",
        ["Pass by value always", "Make it a map", "Global variable"],
        "Pointers avoid large copies.", "Pointer avoids copy."),
       ("Optional config that may be absent: idiomatic type?",
        "*Config with nil meaning defaults", ["Config with magic zero fields only", "any", "chan Config"],
        "Nil pointer signals absence.", "Nil means absent."),
       ("Embedding a type in a struct gives…?",
        "Promoted fields and methods (composition)",
        ["Inheritance with overriding", "Private fields access", "Automatic interfaces"],
        "Embedding composes, not inherits.", "Composition over inheritance.")],
      [("Building a slice of known final size {n}?",
        "make([]T, 0, n) then append", ["make([]T, n) then append", "var s []T; hope", "new([n]T)"],
        "Capacity preallocation avoids regrowth.", "Cap known, len 0."),
       ("Sub-slice must not let append clobber the parent?",
        "Three-index slice s[a:b:b]", ["s[a:b] always safe", "Copy by assignment", "Make parent a map"],
        "Capping capacity forces reallocation.", "Cap the capacity."),
       ("Memory stays high after slicing a huge array down. Fix?",
        "Clone the small slice so the big array can be GC'd",
        ["Set parent to nil only", "Call runtime.GC in a loop", "Nothing can help"],
        "Sub-slices retain the backing array.", "Clone to release."),
       ("append result discarded: s stays same length. Why?",
        "append returns a new header that must be assigned",
        ["append is lazy", "Capacity was zero", "Slices are immutable"],
        "Always s = append(s, ...).", "Assign append's result.")],
      [("Counting word frequencies for {name}?",
        "counts[w]++ on a map[string]int", ["counts.add(w)", "A slice searched linearly always", "map with slice keys"],
        "Zero value makes counting one line.", "Missing keys start at 0."),
       ("Distinguishing absent key from stored zero?",
        "v, ok := m[key]", ["v == 0 check", "len(m) check", "Recover from panic"],
        "Comma-ok reports presence.", "ok tells presence."),
       ("Printing a map in deterministic order?",
        "Sort keys, then print in key order", ["range and hope", "fmt.Println sorts maps", "Use delete first"],
        "Map order is randomized; sort keys.", "Sort keys yourself."),
       ("Concurrent map access from goroutines needs…?",
        "sync.Mutex around access or sync.Map", ["Nothing", "Bigger make hint", "Buffered channel only"],
        "Unsynchronized concurrent map use can crash.", "Lock or sync.Map.")],
      [("Waiting for {n} workers to finish?",
        "sync.WaitGroup with Add/Done/Wait", ["time.Sleep(long enough)", "A for loop checking a bool", "os.Exit after launch"],
        "WaitGroup counts completions.", "Count down to zero."),
       ("One goroutine must signal completion with a value?",
        "Send the value on a channel", ["Set a global and sleep", "Print it", "Panic with the value"],
        "Channels communicate results.", "Send, don't share."),
       ("Selecting between a result and a timeout?",
        "select { case v := <-ch: ...; case <-time.After(d): ... }",
        ["if/else with sleep", "Two receives in sequence", "A mutex"],
        "select waits on multiple communications.", "Result or timeout."),
       ("Who should close a channel?",
        "The sender, when no more values will be sent",
        ["The receiver", "main always", "The garbage collector"],
        "Closing signals end of stream from sender side.", "Sender closes.")],
      [("Adding context to an error while keeping errors.Is working?",
        "fmt.Errorf(\"load %s: %w\", name, err)", ["fmt.Errorf(\"load: %v\", err)", "errors.New(err.Error())", "panic(err)"],
        "%w wraps and preserves the chain.", "%w wraps."),
       ("A sentinel error callers test for?",
        "var ErrNotFound = errors.New(\"not found\") + errors.Is",
        ["Comparing message strings", "Error codes as ints only", "Panicking with a string"],
        "Sentinels plus Is are the pattern.", "Sentinel + Is."),
       ("Library code hits an expected failure. It should…?",
        "Return an error value", ["Panic", "log.Fatal", "Print and continue"],
        "Libraries return errors; callers decide.", "Return, don't exit."),
       ("Recovering from a panic to return an error?",
        "defer func() { if r := recover(); r != nil { err = ... } }()",
        ["try/catch", "recover() in main body", "Ignore panics"],
        "recover works only in deferred funcs.", "Defer + recover.")],
      [("Hiding a helper from other packages?",
        "Name it with a lowercase first letter", ["Put it in internal_test", "Prefix with _", "Make it a method"],
        "Lowercase = unexported.", "Lowercase hides."),
       ("Adding a dependency at a specific version?",
        "go get example.com/pkg@v1.2.3", ["go install pkg", "Edit go.sum by hand", "copy the source"],
        "go get manages module requirements.", "get fetches versions."),
       ("Two packages would import each other. Fix?",
        "Extract shared types into a third package",
        ["Allow the cycle", "Merge into main", "Use dot imports"],
        "Import cycles are illegal; restructure.", "Break the cycle."),
       ("Formatting all files the standard way?",
        "gofmt -w . (or go fmt ./...)", ["Manual alignment", "go vet -fix", "tabs vs spaces debate"],
        "gofmt is the canonical formatter.", "gofmt decides.")],
      [("Accepting anything that can Read?",
        "Parameter of type io.Reader", ["*os.File parameter", "any parameter", "[]byte only"],
        "Small interfaces decouple implementations.", "Accept interfaces."),
       ("Propagating cancellation to a DB call?",
        "Pass ctx and use QueryContext(ctx, ...)",
        ["Global cancel flag", "Kill the goroutine", "time.Sleep then check"],
        "Context carries cancellation down the call chain.", "ctx flows down."),
       ("A deadline for an operation?",
        "context.WithTimeout(parent, d) + defer cancel()",
        ["time.Sleep(d) first", "A channel of durations", "Set a global timer"],
        "WithTimeout derives a deadline context.", "Deadline via context."),
       ("Testing code that takes an interface?",
        "Pass a fake implementation in tests",
        ["Mock the whole standard library", "Only integration tests", "Reflection hacks"],
        "Interfaces make fakes easy.", "Fake the interface.")],
      [("Many input/output pairs to verify?",
        "Table-driven test with t.Run subtests",
        ["Copy-pasted test funcs", "Print and eyeball", "One giant if"],
        "Cases as data scale well.", "Table of cases."),
       ("A test helper assertion failing shows wrong line. Add?",
        "t.Helper() in the helper", ["t.Skip()", "log.SetFlags", "panic with line"],
        "Helper reports the caller's line.", "Helper fixes lines."),
       ("Running one subtest while debugging?",
        "go test -run 'TestX/case_name'", ["go test -only case", "go run test", "Delete other cases"],
        "-run regex selects subtests.", "Slash selects subtest."),
       ("Flaky test depending on timing sleeps. Better?",
        "Synchronize with channels/WaitGroup or fake clocks",
        ["Longer sleeps", "Retry until pass", "Skip in CI"],
        "Deterministic synchronization beats sleeps.", "Sync, don't sleep.")],
      [("Finding where CPU time actually goes?",
        "Profile with pprof, then optimize the hot spot",
        ["Guess and rewrite", "Add goroutines blindly", "Remove interfaces"],
        "Measure before optimizing.", "Profile first."),
       ("Repeated string building in a hot loop?",
        "strings.Builder with Grow", ["+= concatenation", "fmt.Sprintf each time", "[]string of runes"],
        "Builder avoids quadratic copying.", "Builder beats +="),
       ("Benchmark shows many allocs/op. Likely fix?",
        "Preallocate/reuse buffers; avoid escaping allocations",
        ["Increase b.N", "Disable GC", "Use bigger machine"],
        "Allocation reduction is a common win.", "Reuse buffers."),
       ("Validating a speedup claim?",
        "Compare benchmarks before/after (benchstat)",
        ["Time one run by eye", "Trust intuition", "Check binary size"],
        "Benchmarks with statistics prove gains.", "Measure both sides.")],
    ]
    for li2, stems in enumerate(MC):
        l2 = L[li2]
        for fam_i in range(2):
            for i in range(12):
                stem, correct, distractors, expl, hint = stems[(i + fam_i * 2) % 4]
                text = stem.format(name=NAMES[(i * 5 + li2) % 12],
                                   n=(i + 2) * (li2 + 3))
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
# Late-lesson diversity families (L14-L16): each family has four variants
# with different code shapes / phrasings / explanations (not just renamed
# values), so round-robin selection keeps genuinely distinct patterns.
# ---------------------------------------------------------------------------
def _late_diversity(bank, L):
    O, M, B, T = bank.output, bank.mc, bank.bug, bank.tf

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

    def tf(li, fam, rows):
        for i, (text, is_true, expl, hint) in enumerate(rows):
            T(L[li], fam, text, is_true, expl, hint, diff(li, i))

    # ---- L14 interfaces & context ----
    out(13, "iface-embed-methodset", [
        ("An interface embeds Reader and Closer and File provides both "
         "methods. What is printed?",
         "type Reader interface{ Read() string }\n"
         "type Closer interface{ Close() string }\n"
         "type RC interface{ Reader; Closer }\n"
         "type File struct{}\n"
         "func (File) Read() string  { return \"data\" }\n"
         "func (File) Close() string { return \"closed\" }\n"
         "var rc RC = File{}\nfmt.Println(rc.Read(), rc.Close())",
         "data closed", ["closed data", "data", "compile error"],
         "Embedding unions the method sets, so RC requires Read and Close "
         "and both are callable through the interface value.",
         "Embedded interfaces add their methods."),
        ("Inc has a pointer receiver; Value has a value receiver. What is "
         "printed after two increments?",
         "type Counter struct{ n int }\n"
         "func (c *Counter) Inc()      { c.n++ }\n"
         "func (c Counter) Value() int { return c.n }\n"
         "c := &Counter{}\nc.Inc()\nc.Inc()\nfmt.Println(c.Value())",
         "2", ["0", "1", "compile error"],
         "The pointer receiver mutates the shared Counter, and the value "
         "receiver reads the updated field through the pointer.",
         "Pointer receivers mutate; value receivers read a copy."),
        ("String() is defined on the value type but t is a pointer. What "
         "does Println show?",
         "type Temp struct{ deg int }\n"
         "func (t Temp) String() string {\n"
         "    return fmt.Sprintf(\"%dC\", t.deg)\n}\n"
         "t := &Temp{21}\nfmt.Println(t)",
         "21C", ["&{21}", "{21}", "compile error"],
         "A pointer's method set includes value-receiver methods, so "
         "*Temp satisfies fmt.Stringer and Println uses String().",
         "Pointer method set includes value methods."),
        ("The interface holds a Point; the assertion recovers it. What is "
         "printed?",
         "type Point struct{ X, Y int }\n"
         "var i any = Point{3, 4}\n"
         "p := i.(Point)\nfmt.Println(p.X + p.Y)",
         "7", ["3", "4", "panic"],
         "A single-value type assertion extracts the concrete Point, so "
         "its fields are accessible again.",
         "Assert back to the concrete type."),
    ])
    out(13, "ctx-lifecycle-output", [
        ("A request-scoped value rides in the context. What is printed?",
         "ctx := context.WithValue(context.Background(), \"user\", \"Mina\")\n"
         "fmt.Println(ctx.Value(\"user\"))",
         "Mina", ["<nil>", "user", "panic"],
         "WithValue stores the pair in the derived context and Value "
         "looks it up through the parent chain.",
         "Value reads what WithValue stored."),
        ("cancel() is called before Err() is read. What is printed?",
         "ctx, cancel := context.WithCancel(context.Background())\n"
         "cancel()\nfmt.Println(ctx.Err())",
         "context canceled",
         ["<nil>", "context deadline exceeded", "panic"],
         "Calling cancel closes Done and sets Err() to context.Canceled, "
         "whose message is 'context canceled'.",
         "Explicit cancel means Canceled, not deadline."),
        ("The timeout is already in the past when created. What is "
         "printed?",
         "ctx, cancel := context.WithTimeout(context.Background(),\n"
         "    -time.Second)\ndefer cancel()\nfmt.Println(ctx.Err())",
         "context deadline exceeded",
         ["<nil>", "context canceled", "panic"],
         "A deadline that has already passed expires immediately, so "
         "Err() reports DeadlineExceeded.",
         "Past deadline: already expired."),
        ("The root context is never cancelled. What is printed?",
         "fmt.Println(context.Background().Err())",
         "<nil>", ["context canceled", "context deadline exceeded", "(empty)"],
         "Background is the non-cancellable root; its Err() stays nil "
         "and a nil error prints as <nil>.",
         "Background never expires."),
    ])
    out(13, "iface-equality-output", [
        ("Two interface values hold the same int. What is printed?",
         "var a, b any = 3, 3\nfmt.Println(a == b)",
         "true", ["false", "panic", "compile error"],
         "Interface equality compares dynamic type and value; both hold "
         "int 3, so they are equal.",
         "Same dynamic type and value."),
        ("Both interfaces hold slices with equal elements. What happens?",
         "var a any = []int{1, 2}\nvar b any = []int{1, 2}\n"
         "fmt.Println(a == b)",
         "It panics: slices are not comparable",
         ["true", "false", "compile error"],
         "Comparing interfaces whose dynamic type is uncomparable (a "
         "slice) panics at runtime instead of returning false.",
         "Uncomparable dynamic type: runtime panic."),
        ("A declared-but-unassigned error interface is checked. What is "
         "printed?",
         "var err error\nfmt.Println(err == nil)",
         "true", ["false", "panic", "compile error"],
         "The zero interface value has neither type nor value, so it "
         "equals nil.",
         "Zero interface equals nil."),
        ("The dynamic types differ even though the text looks alike. What "
         "is printed?",
         "var a any = 3\nvar b any = \"3\"\nfmt.Println(a == b)",
         "false", ["true", "panic", "compile error"],
         "int 3 and string \"3\" have different dynamic types, so the "
         "interface values are not equal.",
         "Type is part of interface equality."),
    ])
    bug(13, "fix-ctx-iface-bugs", [
        ("The handler reaches into a stored context instead of receiving "
         "one. Best fix?",
         "type Server struct{ ctx context.Context }\n"
         "func (s *Server) handle() { doWork(s.ctx) }",
         "Pass ctx as the first parameter: handle(ctx context.Context)",
         ["Store a fresher ctx before each request",
          "Make ctx a package-level variable",
          "Call context.Background() inside handle"],
         "Contexts are request-scoped: pass them explicitly so each "
         "call carries its own cancellation and deadline.",
         "ctx travels as a parameter."),
        ("This assertion can panic when the value is not a string. "
         "Safer form?",
         "func name(i any) string { return i.(string) }",
         "s, ok := i.(string); return s only when ok is true",
         ["Wrap it in recover and ignore the panic",
          "Assert to []byte instead",
          "Compare i == \"\" first"],
         "The comma-ok assertion reports success instead of panicking "
         "on a mismatched dynamic type.",
         "Comma-ok avoids the panic."),
        ("Square is meant to satisfy Shape but does not. Why, and what "
         "fixes it?",
         "type Shape interface{ Area() float64 }\n"
         "type Square struct{ side float64 }\n"
         "func (s Square) Area() int { return int(s.side * s.side) }",
         "Area returns int, not float64; change the return type to "
         "float64",
         ["Square needs an implements clause",
          "side must be exported for the interface",
          "Area must have a pointer receiver"],
         "Method signatures must match exactly, including return "
         "types; int does not satisfy Area() float64.",
         "Exact signature match required."),
        ("The cancel function is thrown away. What is wrong?",
         "ctx, _ := context.WithTimeout(parent, time.Second)\n"
         "doWork(ctx)",
         "Keep cancel and defer cancel() so timer resources are "
         "released promptly",
         ["Nothing; timeouts clean up after themselves instantly",
          "The timeout should be a string",
          "WithTimeout needs a goroutine to work"],
         "Discarding cancel leaks the timer until it fires; vet's "
         "lostcancel check flags exactly this.",
         "Always call the cancel you are given."),
    ])
    mc(13, "iface-design-choices", [
        ("A logger should accept files, buffers and network sinks "
         "without knowing which. The parameter type should be…",
         "io.Writer — anything with Write([]byte) (int, error)",
         ["*os.File, converted by callers",
          "any, with a type switch for each sink",
          "string, printed later by main"],
         "Depending on the small io.Writer interface decouples the "
         "logger from concrete destinations.",
         "Depend on behaviour, not the concrete sink."),
        ("Callers must tell 'not found' apart from other wrapped "
         "failures. The idiomatic check is…",
         "errors.Is(err, ErrNotFound) with %w wrapping",
         ["err.Error() == \"not found\" string comparison",
          "A type switch on every error message",
          "Checking err != nil twice"],
         "Sentinel errors plus %w wrapping let errors.Is match through "
         "layers of context.",
         "Sentinel + %w + errors.Is."),
        ("An interface has grown to twelve methods and every fake is "
         "painful. The Go-style remedy is…",
         "Split it into small interfaces each consumer actually needs",
         ["Add default implementations for all twelve",
          "Replace it with a struct of function fields everywhere",
          "Make all methods unexported"],
         "Small, consumer-defined interfaces keep fakes trivial and "
         "coupling low.",
         "The bigger the interface, the weaker the abstraction."),
        ("A trace ID must follow one request through many calls. Where "
         "does it belong?",
         "In the context via WithValue with an unexported key type",
         ["In a package-level variable set per request",
          "As an extra parameter on every function signature",
          "In an environment variable"],
         "Request-scoped metadata is exactly what context values are "
         "for; a private key type avoids collisions.",
         "Request-scoped data rides the context."),
    ])
    tf(13, "iface-ctx-truths", [
        ("An interface value internally pairs a dynamic type with a "
         "dynamic value.", True,
         "That pair explains equality, assertions and the typed-nil "
         "surprise.",
         "Type plus value."),
        ("A type must declare 'implements' before it can satisfy an "
         "interface.", False,
         "Satisfaction is implicit: having the methods is enough, no "
         "declaration exists in Go.",
         "No implements keyword in Go."),
        ("context.Background() is never cancelled and has no deadline.",
         True,
         "It is the root context from which cancellable ones derive.",
         "Background is the root."),
        ("WithValue is the right way to pass optional function "
         "parameters like a page size.", False,
         "Values are for request-scoped data crossing API boundaries; "
         "ordinary parameters should stay explicit.",
         "Parameters stay parameters."),
    ])

    # ---- L15 table-driven tests ----
    out(14, "table-count-output", [
        ("The loop counts how many table cases pass. What is printed?",
         "cases := []struct{ in, want int }{{2, 4}, {3, 7}, {5, 10}}\n"
         "pass := 0\nfor _, tc := range cases {\n"
         "    if tc.in*2 == tc.want { pass++ }\n}\nfmt.Println(pass)",
         "2", ["1", "3", "0"],
         "Doubling matches the want for 2 and 5 but not 3, so two of "
         "the three cases pass.",
         "Check each row by hand."),
        ("A float result is compared with a tolerance instead of ==. "
         "What is printed?",
         "got := 0.1 + 0.2\n"
         "fmt.Println(math.Abs(got-0.3) < 1e-9)",
         "true", ["false", "0.30000000000000004", "panic"],
         "Binary floating point makes 0.1+0.2 slightly more than 0.3, "
         "but well within a 1e-9 tolerance.",
         "Floats need a tolerance."),
        ("Two slices are compared element by element. What is printed?",
         "fmt.Println(slices.Equal([]int{1, 2, 3}, []int{1, 2, 3}))",
         "true", ["false", "compile error", "panic"],
         "slices.Equal compares length and elements; == on slices does "
         "not even compile.",
         "slices.Equal for slice comparison."),
        ("A map result is checked against the expected map. What is "
         "printed?",
         "got := map[string]int{\"a\": 1}\n"
         "want := map[string]int{\"a\": 1, \"b\": 2}\n"
         "fmt.Println(reflect.DeepEqual(got, want))",
         "false", ["true", "compile error", "panic"],
         "DeepEqual requires the same keys and values; the missing "
         "\"b\" entry makes them unequal.",
         "DeepEqual checks every key."),
    ])
    out(14, "test-double-output", [
        ("A fake mailer records sends instead of delivering. What is "
         "printed?",
         "type FakeMailer struct{ sent int }\n"
         "func (f *FakeMailer) Send(to string) { f.sent++ }\n"
         "m := &FakeMailer{}\nm.Send(\"a@x.io\")\nm.Send(\"b@x.io\")\n"
         "fmt.Println(m.sent)",
         "2", ["0", "1", "compile error"],
         "The fake counts calls, letting the test assert the service "
         "sent exactly two messages.",
         "Fakes record interactions."),
        ("A stub repository always fails; the service wraps the error. "
         "What is printed?",
         "var ErrDB = errors.New(\"db down\")\n"
         "err := fmt.Errorf(\"load user: %w\", ErrDB)\n"
         "fmt.Println(errors.Is(err, ErrDB))",
         "true", ["false", "db down", "panic"],
         "%w wrapping preserves the chain, so errors.Is still finds "
         "the stubbed sentinel.",
         "Wrapped errors stay matchable."),
        ("A spy remembers the last argument it saw. What is printed?",
         "type Spy struct{ last string }\n"
         "func (s *Spy) Notify(msg string) { s.last = msg }\n"
         "spy := &Spy{}\nspy.Notify(\"hi\")\nspy.Notify(\"bye\")\n"
         "fmt.Println(spy.last)",
         "bye", ["hi", "hibye", "<nil>"],
         "Each call overwrites last, so the spy reports the most "
         "recent notification.",
         "The spy keeps the latest call."),
        ("A fake clock only moves when told to. What is printed?",
         "type FakeClock struct{ t int }\n"
         "func (c *FakeClock) Advance(sec int) { c.t += sec }\n"
         "clock := &FakeClock{t: 100}\nclock.Advance(30)\n"
         "clock.Advance(12)\nfmt.Println(clock.t)",
         "142", ["100", "130", "112"],
         "Injecting a controllable clock makes expiry tests "
         "deterministic: 100 + 30 + 12 = 142.",
         "Fake time advances on demand."),
    ])
    out(14, "fixture-cleanup-output", [
        ("Two deferred cleanups run at the end of the test helper. In "
         "what order do they print?",
         "func run() {\n    defer fmt.Print(\"close-db \")\n"
         "    defer fmt.Print(\"remove-files \")\n}\nrun()",
         "remove-files close-db",
         ["close-db remove-files", "close-db", "remove-files"],
         "Deferred calls run last-in-first-out, so the cleanup "
         "registered last runs first.",
         "Defer is a stack: LIFO."),
        ("A fixture path is assembled portably. What is printed?",
         "fmt.Println(path.Join(\"testdata\", \"cases\", \"add.json\"))",
         "testdata/cases/add.json",
         ["testdata\\cases\\add.json", "add.json", "testdata/cases"],
         "path.Join joins with forward slashes and cleans the result, "
         "ideal for testdata fixture paths.",
         "Join cleans and separates."),
        ("An environment variable is set for one test only. What is "
         "printed?",
         "os.Setenv(\"APP_MODE\", \"test\")\n"
         "fmt.Println(os.Getenv(\"APP_MODE\"))",
         "test", ["<nil>", "APP_MODE", "(empty)"],
         "Getenv returns what Setenv stored; t.Setenv additionally "
         "restores the old value after the test.",
         "Setenv then Getenv."),
        ("Golden output is compared after trimming. What is printed?",
         "got := \"  hello\\n\"\n"
         "fmt.Println(strings.TrimSpace(got) == \"hello\")",
         "true", ["false", "hello", "panic"],
         "TrimSpace removes surrounding whitespace so golden-file "
         "comparisons ignore trailing newlines.",
         "Trim before comparing goldens."),
    ])
    bug(14, "fix-test-bugs2", [
        ("This assertion does not compile. What is the fix?",
         "func TestList(t *testing.T) {\n"
         "    if got := List(); got != []int{1, 2} {\n"
         "        t.Errorf(\"got %v\", got)\n    }\n}",
         "Compare with slices.Equal(got, []int{1, 2})",
         ["Cast got to string first",
          "Use got == nil instead",
          "Add a build tag to the test"],
         "Slices are not comparable with !=; slices.Equal (or "
         "reflect.DeepEqual) compares contents.",
         "Slices need Equal, not ==."),
        ("The float assertion is flaky across platforms. Better form?",
         "if got := 0.1 + 0.2; got != 0.3 {\n"
         "    t.Errorf(\"got %v\", got)\n}",
         "Check math.Abs(got-0.3) < 1e-9 instead of exact equality",
         ["Round got to an int before comparing",
          "Compare got.String() with \"0.3\"",
          "Retry the test until it passes"],
         "Exact float equality breaks on representation error; a "
         "tolerance expresses the real requirement.",
         "Tolerance, not equality, for floats."),
        ("The failure call happens inside a goroutine the test spawned. "
         "What is wrong?",
         "go func() {\n    if err := work(); err != nil {\n"
         "        t.Fatal(err)\n    }\n}()",
         "t.Fatal must run on the test goroutine; send the error back "
         "over a channel and fail there",
         ["Nothing; Fatal is goroutine-safe",
          "Use t.Skip instead of t.Fatal",
          "Add time.Sleep after spawning"],
         "FailNow/Fatal call runtime.Goexit, which only stops the "
         "calling goroutine and can hang or corrupt the test.",
         "Fail on the test's own goroutine."),
        ("Tests pass alone but fail together; this fixture is shared. "
         "Best fix?",
         "var cache = map[string]int{}\n"
         "func TestA(t *testing.T) { cache[\"x\"] = 1 }\n"
         "func TestB(t *testing.T) { /* expects empty cache */ }",
         "Give each test its own fixture (build it in the test or "
         "setUp), not a shared package-level map",
         ["Run the tests in alphabetical order",
          "Add t.Parallel to both tests",
          "Clear the map in TestA only"],
         "Shared mutable fixtures couple tests together; isolated "
         "setup makes order irrelevant.",
         "Isolate mutable fixtures."),
    ])
    mc(14, "testing-toolbox-choices", [
        ("You want the fuzzer to hunt for inputs that break a parser "
         "invariant. You write…",
         "func FuzzParse(f *testing.F) with f.Add seeds and f.Fuzz",
         ["func TestParse with a thousand hard-coded inputs",
          "A benchmark with random data",
          "go vet with the fuzz flag"],
         "Native fuzzing mutates seed inputs and reports any that "
         "violate the invariant or crash.",
         "FuzzParse + f.Add + f.Fuzz."),
        ("An HTTP handler must be tested without a real server. The "
         "standard tool is…",
         "net/http/httptest.NewRecorder with a constructed request",
         ["curl against localhost in the test",
          "A mocked net.Conn implementation",
          "Skipping handler tests entirely"],
         "httptest records the response in memory, so status, headers "
         "and body are assertable directly.",
         "httptest records responses."),
        ("A data race is suspected in concurrent code. Which flag "
         "detects it during tests?",
         "go test -race",
         ["go test -cover", "go test -shuffle=on",
          "go test -count=10"],
         "The race detector instruments memory accesses and reports "
         "unsynchronised concurrent use.",
         "-race finds data races."),
        ("Slow integration tests should be skippable in quick runs. "
         "The idiomatic guard is…",
         "if testing.Short() { t.Skip(...) } with go test -short",
         ["Deleting them from CI",
          "Naming them with a Z prefix",
          "A build tag nobody documents"],
         "testing.Short lets developers run the fast suite locally "
         "while CI runs everything.",
         "-short skips the slow ones."),
    ])
    tf(14, "testing-truths2", [
        ("A test in package foo can call unexported helpers of package "
         "foo.", True,
         "Same-package (white-box) tests see unexported identifiers; "
         "foo_test package tests see only the public API.",
         "White-box tests see internals."),
        ("go test runs the tests of one package in parallel by "
         "default.", False,
         "Tests run sequentially unless they call t.Parallel().",
         "Parallel is opt-in."),
        ("t.Skip marks a test as skipped rather than passed or failed.",
         True,
         "Skipped tests are reported separately, e.g. for missing "
         "fixtures or short mode.",
         "Skip is its own outcome."),
        ("An Example function without an // Output: comment is still "
         "verified by go test.", False,
         "Without the Output comment the example is compiled but not "
         "run for verification.",
         "No Output comment, no check."),
    ])

    # ---- L16 benchmarks & optimisation ----
    out(15, "builder-buffer-output", [
        ("A Builder accumulates pieces without copying each time. What "
         "is printed?",
         "var b strings.Builder\nb.WriteString(\"go\")\n"
         "b.WriteByte('!')\nfmt.Println(b.Len(), b.String())",
         "3 go!", ["2 go", "3 go", "go! 3"],
         "WriteString and WriteByte append into the builder's buffer; "
         "Len reports the total bytes written.",
         "Builder appends in place."),
        ("A bytes.Buffer is measured after two writes. What is printed?",
         "var buf bytes.Buffer\nbuf.WriteString(\"hello\")\n"
         "buf.WriteString(\" world\")\nfmt.Println(buf.Len())",
         "11", ["5", "6", "12"],
         "The buffer holds both writes: 5 + 6 = 11 bytes, with no "
         "intermediate string copies.",
         "Add the write lengths."),
        ("A slice is created with spare capacity. What is printed?",
         "s := make([]int, 0, 10)\nfmt.Println(len(s), cap(s))",
         "0 10", ["10 10", "0 0", "10 0"],
         "make with length 0 and capacity 10 preallocates room for "
         "ten elements without exposing any.",
         "Length zero, capacity reserved."),
        ("Appending within capacity reuses the backing array. What is "
         "printed?",
         "s := make([]int, 2, 4)\ns = append(s, 3)\n"
         "fmt.Println(len(s), cap(s))",
         "3 4", ["3 3", "3 8", "2 4"],
         "With capacity to spare, append writes in place: length "
         "grows to 3 while capacity stays 4.",
         "No growth needed inside capacity."),
    ])
    out(15, "aliasing-copy-output", [
        ("A slice alias writes through to the original. What is printed?",
         "s := []int{1, 2, 3}\nt := s\nt[0] = 99\nfmt.Println(s[0])",
         "99", ["1", "3", "panic"],
         "Slices share a backing array, so writing via t is visible "
         "through s — cheap, but aliasing surprises follow.",
         "Slices alias their array."),
        ("An array assignment copies every element. What is printed?",
         "a := [3]int{1, 2, 3}\nb := a\nb[0] = 99\nfmt.Println(a[0])",
         "1", ["99", "3", "panic"],
         "Arrays are values: b is an independent copy, which is why "
         "large arrays are usually passed as slices.",
         "Arrays copy; slices share."),
        ("Converting a string to bytes copies it. What is printed?",
         "s := \"cat\"\nb := []byte(s)\nb[0] = 'b'\nfmt.Println(s)",
         "cat", ["bat", "b", "panic"],
         "The []byte conversion allocates a copy, so mutating it "
         "leaves the immutable string untouched.",
         "Conversion copies the bytes."),
        ("A map passed to a helper is shared, not copied. What is "
         "printed?",
         "func add(m map[string]int) { m[\"x\"] = 5 }\n"
         "m := map[string]int{}\nadd(m)\nfmt.Println(m[\"x\"])",
         "5", ["0", "panic", "compile error"],
         "Maps are reference-like: the helper's insert is visible to "
         "the caller without returning anything.",
         "Maps are shared by reference."),
    ])
    out(15, "bench-math-output", [
        ("A benchmark ran 500 iterations in 1500 ms total. What is the "
         "per-op cost printed?",
         "totalMs, ops := 1500, 500\nfmt.Println(totalMs/ops, \"ms/op\")",
         "3 ms/op", ["0 ms/op", "500 ms/op", "1500 ms/op"],
         "ns/op (here ms/op) is total time divided by iterations: "
         "1500/500 = 3.",
         "Total divided by iterations."),
        ("Allocations total 8000 bytes over 200 operations. What is "
         "printed?",
         "fmt.Println(8000/200, \"B/op\")",
         "40 B/op", ["8000 B/op", "200 B/op", "4 B/op"],
         "-benchmem reports bytes per operation: 8000/200 = 40 B/op.",
         "Bytes divided by operations."),
        ("A change cuts runtime from 200 ns to 50 ns. What speedup is "
         "printed?",
         "fmt.Printf(\"%.1fx\\n\", 200.0/50.0)",
         "4.0x", ["0.3x", "150.0x", "4x"],
         "Speedup is old time over new time: 200/50 = 4.0x, formatted "
         "to one decimal.",
         "Old over new."),
        ("Half the allocations are eliminated from a 90 allocs/op "
         "baseline. What remains?",
         "allocs := 90\nallocs -= allocs / 2\nfmt.Println(allocs)",
         "45", ["90", "40", "0"],
         "Removing half of 90 leaves 45 allocs/op — the kind of "
         "before/after benchstat compares.",
         "Half of ninety."),
    ])
    bug(15, "fix-benchmark-bugs2", [
        ("This benchmark reports near-zero time. Why, and what fixes "
         "it?",
         "func BenchmarkAdd(b *testing.B) {\n"
         "    for i := 0; i < b.N; i++ { Add(2, 3) }\n}",
         "The result is unused so the call may be optimised away; "
         "assign it to a package-level sink",
         ["b.N is too small; hard-code 1000000",
          "Add must be inlined manually",
          "Benchmarks need t.Parallel"],
         "Dead-code elimination removes unused work; a sink variable "
         "forces the computation to happen.",
         "Sink the result."),
        ("Setup work is inside the timed loop. Best fix?",
         "func BenchmarkParse(b *testing.B) {\n"
         "    for i := 0; i < b.N; i++ {\n"
         "        data := loadFixture()\n        Parse(data)\n    }\n}",
         "Load the fixture once before the loop (and b.ResetTimer() "
         "if setup must be timed out)",
         ["Increase b.N so setup matters less",
          "Move Parse into loadFixture",
          "Run with -count=1"],
         "Benchmarks must time only the operation of interest; "
         "fixture loading would dominate the measurement.",
         "Setup outside the loop."),
        ("The loop count is hard-coded instead of using b.N. What is "
         "wrong?",
         "func BenchmarkSort(b *testing.B) {\n"
         "    for i := 0; i < 1000; i++ { sort.Ints(data) }\n}",
         "The framework scales b.N to get stable timing; a fixed "
         "count gives unreliable ns/op",
         ["1000 iterations is always too many",
          "sort.Ints cannot be benchmarked",
          "Benchmarks must return a value"],
         "b.N adapts to the machine and operation speed so results "
         "are comparable across runs.",
         "Let b.N scale."),
        ("Parallel benchmark workers share one counter unsynchronised. "
         "Best fix?",
         "var count int\nb.RunParallel(func(pb *testing.PB) {\n"
         "    for pb.Next() { count++; work() }\n})",
         "Use an atomic counter (sync/atomic) or per-goroutine "
         "counters summed afterwards",
         ["Add time.Sleep between increments",
          "Make count a string",
          "Remove work() from the loop"],
         "RunParallel executes concurrently; a plain count++ is a "
         "data race that -race would flag.",
         "Atomics for shared counters."),
    ])
    mc(15, "profiling-toolbox-choices", [
        ("You need to know which functions allocate the most memory. "
         "You collect…",
         "A heap profile and inspect it with go tool pprof",
         ["A CPU profile only",
          "The output of go vet",
          "Benchmark ns/op alone"],
         "Heap profiles attribute allocations to call sites, showing "
         "where to cut allocs/op.",
         "Heap profile for allocations."),
        ("Escape analysis decisions for a hot function are shown by…",
         "go build -gcflags='-m' and reading 'moved to heap' notes",
         ["go test -cover",
          "Adding fmt.Println of pointers",
          "The race detector"],
         "-gcflags=-m prints inlining and escape decisions so you can "
         "see what forces heap allocation.",
         "-m shows escape decisions."),
        ("A binary should be tuned with real workload profiles. The "
         "modern Go feature is…",
         "Profile-guided optimization (PGO) using a CPU profile",
         ["Compiling with -O3",
          "Disabling the garbage collector",
          "Building with -race for production"],
         "PGO feeds a representative CPU profile back into the "
         "compiler for better inlining and layout.",
         "PGO uses production profiles."),
        ("GC pressure is high but memory is plentiful. A first knob "
         "to try is…",
         "Raising GOGC (or setting GOMEMLIMIT) to collect less often",
         ["Calling runtime.GC() in the hot loop",
          "Making every variable global",
          "Disabling escape analysis"],
         "A higher GOGC trades memory for fewer collection cycles; "
         "GOMEMLIMIT caps the total footprint.",
         "Trade memory for fewer GCs."),
    ])
    tf(15, "perf-truths2", [
        ("append may allocate a new backing array when capacity runs "
         "out.", True,
         "Growth copies elements to a larger array, which is why "
         "preallocating capacity helps hot loops.",
         "Growth means copying."),
        ("Building a string with += in a loop copies the accumulated "
         "text each iteration.", True,
         "Strings are immutable, so each += allocates a fresh string; "
         "strings.Builder avoids the quadratic copying.",
         "Immutable strings copy on +="),
        ("A benchmark function runs exactly once per go test "
         "invocation.", False,
         "The framework runs it repeatedly with growing b.N until "
         "timing stabilises.",
         "b.N scales up."),
        ("Map iteration order in Go is randomised on purpose.", True,
         "Randomised iteration prevents code from depending on an "
         "order that was never guaranteed.",
         "Never rely on map order."),
    ])
