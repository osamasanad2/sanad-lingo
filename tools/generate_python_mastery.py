#!/usr/bin/env python3
"""Generate the Python mastery question bank for SanadLingo.

The bank supplements (never replaces) the 80 hand-written lesson questions in
assets/courses/python/course.json.  Every output-prediction answer is produced
by actually executing the snippet, so computed answers cannot drift from real
Python behaviour.  Only question types the current quiz UI renders and grades
correctly are emitted:

* multipleChoice   -- rendered from questionText only, so code is embedded in
                      the text when needed (the `code` field is not shown).
* outputPrediction -- code block + options.
* bugFixing        -- code block + options.
* trueFalse        -- options are exactly ["True", "False"].

fillInBlank / codeWriting submit on the first keystroke in the current UI and
codeOrdering / matching keep stale widget state between questions, so they are
intentionally not generated.

Usage:
    python3 tools/generate_python_mastery.py           # write the asset
    python3 tools/generate_python_mastery.py --check   # validate, write nothing
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import hashlib
import io
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COURSE_PATH = ROOT / "assets/courses/python/course.json"
DEFAULT_OUTPUT = ROOT / "assets/courses/python/mastery_questions.json"

# New mastery questions per lesson.  Later (harder) lessons get deeper banks.
TARGETS = {
    **{f"python_l{i}": 56 for i in range(1, 4)},
    **{f"python_l{i}": 64 for i in range(4, 8)},
    **{f"python_l{i}": 68 for i in range(8, 11)},
    **{f"python_l{i}": 72 for i in range(11, 17)},
}  # total = 1060

CHOICE_TYPES = {"multipleChoice", "outputPrediction", "bugFixing"}


def run_code(code: str) -> str:
    """Execute a generated snippet and return its stdout (no trailing NL)."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exec(compile(code, "<mastery-question>", "exec"), {"__name__": "__main__"})
    return buffer.getvalue().rstrip("\n")


def _unique(values):
    seen, out = set(), []
    for value in values:
        text = str(value)
        if text not in seen:
            seen.add(text)
            out.append(text)
    return out


class Bank:
    def __init__(self) -> None:
        self.pool: list[dict] = []

    def add(self, lesson, family, qtype, text, correct, distractors,
            explanation, hint, difficulty, code=None):
        correct = str(correct)
        options = _unique([correct, *distractors])
        if qtype == "trueFalse":
            options = ["True", "False"]
            assert correct in options, (lesson, text, correct)
        else:
            if len(options) < 4:
                # Parameter grids can occasionally make a distractor coincide
                # with the answer (e.g. 7/2 formatted to 1 decimal).  Pad with
                # nearby numeric values, or generic outcomes for text answers.
                try:
                    numeric = float(correct)
                except ValueError:
                    padding = ["Error", "None", "Nothing is printed"]
                else:
                    def fmt(v):
                        return str(int(v)) if v == int(v) else str(v)
                    padding = [fmt(numeric + 1), fmt(numeric - 1),
                               fmt(numeric * 2), fmt(numeric + 10)]
                options = _unique([*options, *padding])
            assert len(options) >= 4, (lesson, family, text, options)
            options = options[:4]
        assert 1 <= difficulty <= 3
        assert explanation.strip() and hint.strip()
        self.pool.append({
            "lessonId": lesson, "_family": family, "type": qtype,
            "questionText": text, "code": code, "options": options,
            "correctAnswer": correct, "explanation": explanation,
            "hint": hint, "difficulty": difficulty,
        })

    def output(self, lesson, family, code, distractors, explanation, hint,
               difficulty, text="What does this code print?"):
        correct = run_code(code)
        self.add(lesson, family, "outputPrediction", text, correct,
                 distractors, explanation, hint, difficulty, code=code)

    def mc(self, lesson, family, text, correct, distractors, explanation,
           hint, difficulty):
        self.add(lesson, family, "multipleChoice", text, correct, distractors,
                 explanation, hint, difficulty)

    def bug(self, lesson, family, text, code, correct, distractors,
            explanation, hint, difficulty):
        self.add(lesson, family, "bugFixing", text, correct, distractors,
                 explanation, hint, difficulty, code=code)

    def tf(self, lesson, family, statement, is_true, explanation, hint,
           difficulty):
        self.add(lesson, family, "trueFalse", statement,
                 "True" if is_true else "False", [], explanation, hint,
                 difficulty)

    def facts(self, lesson, family, rows):
        """rows: (question, correct, [distractors], explanation, hint, diff)"""
        for question, correct, distractors, explanation, hint, diff in rows:
            self.mc(lesson, family, question, correct, distractors,
                    explanation, hint, diff)

    def truths(self, lesson, family, rows):
        """rows: (statement, is_true, explanation, hint, difficulty)"""
        for statement, is_true, explanation, hint, diff in rows:
            self.tf(lesson, family, statement, is_true, explanation, hint, diff)


def num_options(value, *deltas):
    return [value + d for d in (deltas or (1, -1, 10))]


# --------------------------------------------------------------------------
# Lesson 1: Hello World / print
# --------------------------------------------------------------------------
def lesson1(b: Bank) -> None:
    L = "python_l1"
    words = [("Sanad", "Lingo"), ("Python", "Rocks"), ("Hello", "World"),
             ("Code", "Daily"), ("Learn", "Fast"), ("Build", "Apps"),
             ("Zero", "Hero"), ("Think", "Create")]
    for a, c in words:
        b.output(L, "print-args", f'print("{a}", "{c}")',
                 [f"{a}{c}", f"{a}, {c}", f'"{a}" "{c}"'],
                 "print() separates multiple arguments with a single space by default.",
                 "Remember the default separator.", 1)
        b.output(L, "print-sep", f'print("{a}", "{c}", sep="-")',
                 [f"{a} {c}", f"{a}-{c}-", f"{a} - {c}"],
                 "sep replaces the default space between printed arguments.",
                 "sep controls what goes between arguments.", 1)
        b.output(L, "print-concat", f'print("{a}" + " " + "{c}")',
                 [f"{a}{c}", f"{a} + {c}", "Error"],
                 "The + operator joins strings before print() displays the result.",
                 "Join first, then print.", 1)
    for x, y in [(3, 4), (7, 5), (12, 8), (9, 6), (15, 4), (20, 3)]:
        b.output(L, "print-arith", f"print({x} + {y})",
                 num_options(x + y, 1, -2, 10),
                 f"Python evaluates {x} + {y} = {x + y} and prints the number.",
                 "Do the arithmetic first.", 1)
        b.output(L, "print-expr", f"print({x} * {y} - {y})",
                 num_options(x * y - y, y, -y, 1),
                 f"Multiplication happens before subtraction: {x}*{y} - {y} = {x * y - y}.",
                 "Multiplication binds tighter than subtraction.", 2)
        b.output(L, "print-str-vs-num", f'print("{x}" + "{y}")',
                 [x + y, f"{x} {y}", "Error"],
                 "Quoted values are strings, so + concatenates them instead of adding.",
                 "Quotes make it text, not a number.", 2)
    for word, n in [("Go", 3), ("Ha", 4), ("Py", 5), ("OK", 2)]:
        b.output(L, "print-repeat", f'print("{word}" * {n})',
                 [word * (n + 1), f"{word} * {n}", word],
                 f"Multiplying a string by {n} repeats it {n} times.",
                 "String * int repeats the string.", 2)
    for a, c in words[:4]:
        b.output(L, "print-end",
                 f'print("{a}", end=" ")\nprint("{c}")',
                 [f"{a}\n{c}", f"{a}{c}", f"{a}  {c}"],
                 'end=" " replaces the newline, so the next print continues on the same line.',
                 "end controls what follows the output.", 2)
        b.output(L, "print-fstring",
                 f'name = "{a}"\nprint(f"Hi {{name}}!")',
                 ["Hi {name}!", "Hi name!", "Error"],
                 "An f-string inserts the value of name inside the braces.",
                 "The f prefix enables interpolation.", 2)
    b.facts(L, "print-facts", [
        ("Which line prints the text Ready without quotes?",
         'print("Ready")', ["print Ready", 'echo("Ready")', "Print(Ready)"],
         "print is a built-in function; text needs quotes and parentheses.",
         "Python is case-sensitive.", 1),
        ("What does print() with no arguments do?",
         "Prints an empty line", ["Prints None", "Raises an error", "Prints 0"],
         "print() outputs just the newline character.",
         "Think about the default end value.", 1),
        ("Which character starts a single-line comment in Python?",
         "#", ["//", "/*", "--"],
         "Everything after # on a line is ignored by Python.",
         "It is not the C-style marker.", 1),
        ("In print('a', 'b', sep=''), what is printed?",
         "ab", ["a b", "a-b", "a, b"],
         "An empty separator joins the arguments with nothing between them.",
         "sep='' means no separator at all.", 2),
        ("Which escape sequence inserts a tab character?",
         "\\t", ["\\n", "\\s", "\\tab"],
         "\\t is the tab escape; \\n is a newline.",
         "t stands for tab.", 2),
        ("What is printed by print('line1\\nline2')?",
         "line1 and line2 on separate lines",
         ["line1\\nline2 literally", "line1 line2 on one line", "An error"],
         "\\n inside a string is a newline character.",
         "n stands for newline.", 1),
    ])
    b.truths(L, "print-tf", [
        ("Python statements usually end with a semicolon.", False,
         "Semicolons are allowed but not required; newlines end statements.",
         "Compare with C or Java.", 1),
        ("print() adds a newline at the end by default.", True,
         "The default end parameter is '\\n'.", "Recall the end parameter.", 1),
        ("Indentation is part of Python syntax, not just style.", True,
         "Blocks are defined by indentation; wrong indentation raises IndentationError.",
         "Python has no braces for blocks.", 1),
        ("print('5' + 5) prints 10.", False,
         "Adding a string and an int raises TypeError.",
         "Types must match for +.", 2),
    ])
    bugs = [
        ('print("Hello)', 'print("Hello")', "Close the string quote"),
        ("print(Hello)", 'print("Hello")', "Put quotes around the text"),
        ('Print("Hello")', 'print("Hello")', "Use lowercase print"),
        ('print("Hello"))', 'print("Hello")', "Remove the extra parenthesis"),
    ]
    for broken, fixed, fix in bugs:
        b.bug(L, "print-bugs", "Which fix makes this line run correctly?",
              broken, fix,
              [d for _, _, d in bugs if d != fix],
              f"The corrected line is {fixed}.",
              "Check quotes, case, and parentheses.", 1)


# --------------------------------------------------------------------------
# Lesson 2: Variables
# --------------------------------------------------------------------------
def lesson2(b: Bank) -> None:
    L = "python_l2"
    names = ["score", "level", "coins", "lives", "points", "streak"]
    for i, name in enumerate(names):
        x, y = 4 + i * 3, 2 + i
        b.output(L, "var-arith", f"{name} = {x}\n{name} = {name} + {y}\nprint({name})",
                 num_options(x + y, 1, -y, y),
                 f"{name} starts at {x} and is reassigned to {x} + {y} = {x + y}.",
                 "The right side is evaluated before assignment.", 1)
        b.output(L, "var-augmented", f"{name} = {x}\n{name} *= {y}\nprint({name})",
                 num_options(x * y, x + y, -x, y),
                 f"{name} *= {y} is shorthand for {name} = {name} * {y} = {x * y}.",
                 "Augmented assignment updates in place.", 2)
        b.output(L, "var-two", f"a = {x}\nb = {y}\nprint(a - b)",
                 num_options(x - y, y - x, x + y, 1),
                 f"a - b = {x} - {y} = {x - y}.", "Substitute both values.", 1)
    for x, y in [(5, 9), (3, 7), (10, 2), (8, 3)]:
        b.output(L, "var-swap", f"a, b = {x}, {y}\na, b = b, a\nprint(a, b)",
                 [f"{x} {y}", f"{y} {y}", f"{x} {x}"],
                 "Tuple unpacking swaps the values without a temporary variable.",
                 "The right side is built first.", 2)
        b.output(L, "var-unpack", f"x, y, z = {x}, {y}, {x + y}\nprint(z - x)",
                 num_options(y, x, x + y, -y),
                 f"z is {x + y} and x is {x}, so z - x = {y}.",
                 "Unpack left to right.", 2)
    for text, suffix in [("Sanad", "Lingo"), ("Py", "thon"), ("Data", "Base")]:
        b.output(L, "var-string",
                 f'word = "{text}"\nword += "{suffix}"\nprint(word)',
                 [text, suffix, f"{text} {suffix}"],
                 "+= on strings concatenates and reassigns.",
                 "Strings join with +.", 1)
        b.output(L, "var-len", f'word = "{text}{suffix}"\nprint(len(word))',
                 num_options(len(text + suffix), 1, -1, 2),
                 f'"{text}{suffix}" has {len(text + suffix)} characters.',
                 "Count every character.", 1)
    for raw, add in [("42", 8), ("17", 3), ("100", 25), ("9", 1)]:
        b.output(L, "var-convert", f'value = int("{raw}") + {add}\nprint(value)',
                 num_options(int(raw) + add, 1, -add, 10),
                 f'int("{raw}") converts the text to the number {raw} before adding.',
                 "Convert before arithmetic.", 2)
        b.output(L, "var-str-convert",
                 f'label = "Level " + str({add})\nprint(label)',
                 [f"Level{add}", f"Level {add + 1}", "Error"],
                 "str() converts the number so it can be concatenated with text.",
                 "Only strings concatenate with +.", 2)
    b.output(L, "var-chained", "a = b = 6\nb += 1\nprint(a, b)",
             ["7 7", "6 6", "7 6"],
             "Chained assignment binds both names to 6; rebinding b does not change a.",
             "Integers are immutable; += rebinds b.", 3)
    b.output(L, "var-shadow", "value = 10\nvalue = 'ten'\nprint(value)",
             ["10", "Error", "None"],
             "Python variables can be rebound to a value of a different type.",
             "Dynamic typing allows rebinding.", 2)
    valid = ["player_name", "_score", "level2", "totalXP", "x"]
    invalid = ["2level", "player-name", "player name", "class"]
    for good in valid:
        bad = invalid[:3] if good != "x" else invalid[1:]
        b.mc(L, "var-names",
             "Which of these is a valid Python variable name: "
             + ", ".join([good, *bad]) + "?",
             good, bad,
             "Names may contain letters, digits, and underscores, must not start "
             "with a digit, and must not be a keyword.",
             "Underscores are allowed; hyphens are not.", 1)
    b.facts(L, "var-facts", [
        ("What does the = operator do in x = 5?",
         "Binds the name x to the value 5",
         ["Tests whether x equals 5", "Declares x as an int forever",
          "Copies x into 5"],
         "Assignment binds a name to an object; == is the equality test.",
         "Single = is assignment.", 1),
        ("Which naming style does PEP 8 recommend for variables?",
         "snake_case", ["camelCase", "PascalCase", "SCREAMING_SNAKE"],
         "PEP 8 uses lowercase words separated by underscores for variables.",
         "Like player_score.", 2),
        ("What happens when you use a variable before assigning it?",
         "NameError is raised", ["It defaults to 0", "It defaults to None",
                                   "Python creates it automatically"],
         "Reading an unbound name raises NameError.",
         "Python does not auto-declare.", 2),
        ("Which statement swaps a and b in one line?",
         "a, b = b, a", ["a = b; b = a", "swap(a, b)", "a <-> b"],
         "Tuple unpacking evaluates the right side before assigning.",
         "No temporary variable needed.", 2),
    ])
    b.truths(L, "var-tf", [
        ("A Python variable must be declared with a type before use.", False,
         "Python infers the type from the assigned value (dynamic typing).",
         "No int x; declaration exists.", 1),
        ("x += 1 and x = x + 1 have the same effect for integers.", True,
         "Augmented assignment is shorthand for the longer form.",
         "Both rebind x.", 1),
        ("Variable names are case-sensitive: Score and score differ.", True,
         "Python treats differently-cased names as different variables.",
         "Case matters everywhere.", 1),
        ("Constants in Python are enforced by the language.", False,
         "UPPER_CASE is only a convention; nothing stops reassignment.",
         "Convention, not enforcement.", 2),
    ])


# --------------------------------------------------------------------------
# Lesson 3: Data Types
# --------------------------------------------------------------------------
def lesson3(b: Bank) -> None:
    L = "python_l3"
    samples = [("42", "int"), ("3.5", "float"), ("'text'", "str"),
               ("True", "bool"), ("[1, 2]", "list"), ("(1, 2)", "tuple"),
               ("{'a': 1}", "dict"), ("{1, 2}", "set"), ("None", "NoneType")]
    others = ["int", "float", "str", "bool", "list", "dict"]
    for expr, kind in samples:
        distractors = [o for o in others if o != kind][:3]
        if kind in ("tuple", "set", "NoneType"):
            distractors = ["list", "dict", "str"]
        b.output(L, "type-of", f"print(type({expr}).__name__)", distractors,
                 f"{expr} is a value of type {kind}.",
                 "Look at the literal's shape.", 1)
    for x, y in [(7, 2), (9, 4), (10, 3), (15, 6)]:
        b.output(L, "type-div", f"print({x} / {y})",
                 [x // y, round(x / y), f"{x / y:.1f}"],
                 "/ always performs true division and returns a float.",
                 "Single slash means float result.", 2)
        b.output(L, "type-floordiv", f"print({x} // {y}, {x} % {y})",
                 [f"{x // y + 1} {x % y}", f"{x // y} {x % y + 1}",
                  f"{round(x / y)} {x % y}"],
                 f"// is floor division ({x // y}) and % is the remainder ({x % y}).",
                 "Quotient and remainder.", 2)
        b.output(L, "type-power", f"print({y} ** 3)",
                 num_options(y ** 3, y * 3, y ** 2, 1),
                 f"** is exponentiation: {y} ** 3 = {y ** 3}.",
                 "Double star means power.", 2)
    for word in ["python", "SanadLingo", "developer", "backend"]:
        b.output(L, "str-methods",
                 f'word = "{word}"\nprint(word.upper()[:3])',
                 [word[:3], word.upper()[-3:], word.lower()[:3]],
                 "upper() makes it uppercase, then [:3] takes the first three letters.",
                 "Apply the method, then slice.", 2)
        b.output(L, "str-index", f'word = "{word}"\nprint(word[-1], len(word))',
                 [f"{word[0]} {len(word)}", f"{word[-1]} {len(word) - 1}",
                  f"{word[1]} {len(word)}"],
                 "Index -1 is the last character; len() counts all characters.",
                 "Negative indexes count from the end.", 2)
    for text in ["a,b,c", "red-green-blue", "one two three"]:
        sep = "," if "," in text else ("-" if "-" in text else " ")
        parts = text.split(sep)
        b.output(L, "str-split", f'print("{text}".split("{sep}"))',
                 [str(parts[::-1]), str([text]), str(parts + [""])],
                 f"split({sep!r}) breaks the string at each separator into {parts}.",
                 "The separator itself is removed.", 2)
    for expr, value in [("bool(0)", False), ("bool('')", False),
                        ("bool([])", False), ("bool('False')", True),
                        ("bool(0.0)", False), ("bool([0])", True),
                        ("bool(None)", False), ("bool(-1)", True)]:
        b.output(L, "truthiness", f"print({expr})",
                 [str(not value), "None", "Error"],
                 "Empty/zero/None values are falsy; any non-empty value is truthy, "
                 "even the string 'False' or a list containing 0.",
                 "Emptiness decides truthiness.", 3)
    for x, y in [(5, 3), (2, 8), (10, 10)]:
        b.output(L, "bool-ops", f"print({x} > {y} and {y} > 0)",
                 [str(not (x > y and y > 0)), "None", "Error"],
                 "and is True only when both comparisons are True.",
                 "Evaluate both sides.", 2)
        b.output(L, "bool-not", f"print(not ({x} == {y}))",
                 [str(x == y), "None", "Error"],
                 "not flips the boolean result of the comparison.",
                 "Compare first, then negate.", 2)
    b.facts(L, "type-facts", [
        ("Which type is immutable?",
         "tuple", ["list", "dict", "set"],
         "Tuples cannot be changed after creation; lists, dicts, and sets can.",
         "Think of a fixed record.", 2),
        ("What is the result type of 3 + 4.0?",
         "float", ["int", "str", "complex"],
         "Mixing int and float promotes the result to float.",
         "The wider type wins.", 2),
        ("Which value represents the absence of a value in Python?",
         "None", ["null", "nil", "undefined"],
         "None is Python's single 'no value' object.",
         "Capital N, like True.", 1),
        ("What does isinstance(True, int) return?",
         "True", ["False", "Error", "None"],
         "bool is a subclass of int, so True is an instance of int (value 1).",
         "True behaves like 1 in arithmetic.", 3),
        ("Which literal creates a complex number?",
         "3 + 4j", ["3 + 4i", "complex(3,4) only", "(3, 4)"],
         "Python uses j for the imaginary part.",
         "Not i as in mathematics.", 3),
    ])
    b.truths(L, "type-tf", [
        ("Strings in Python can be changed in place, character by character.",
         False, "Strings are immutable; operations create new strings.",
         "s[0] = 'x' raises TypeError.", 2),
        ("0.1 + 0.2 == 0.3 evaluates to True in Python.", False,
         "Floating-point rounding makes it 0.30000000000000004.",
         "Use math.isclose for floats.", 3),
        ("True + True equals 2.", True,
         "bool is an int subclass and True has value 1.",
         "True acts as 1.", 3),
        ("A tuple with one element is written as (5,).", True,
         "The trailing comma makes it a tuple; (5) is just an int in parentheses.",
         "The comma is what counts.", 2),
    ])


# --------------------------------------------------------------------------
# Lesson 4: If/Else
# --------------------------------------------------------------------------
def lesson4(b: Bank) -> None:
    L = "python_l4"
    for score in [95, 82, 71, 55, 40, 100, 60, 89]:
        code = (f"score = {score}\n"
                "if score >= 90:\n    grade = 'A'\n"
                "elif score >= 80:\n    grade = 'B'\n"
                "elif score >= 70:\n    grade = 'C'\n"
                "elif score >= 60:\n    grade = 'D'\n"
                "else:\n    grade = 'F'\nprint(grade)")
        b.output(L, "if-grades", code, ["A", "B", "C", "D", "F"],
                 "Conditions are checked top to bottom; the first true branch wins.",
                 "Find the first threshold the score reaches.", 2)
    for age in [12, 17, 18, 21, 65, 70]:
        code = (f"age = {age}\n"
                "if age < 13:\n    label = 'child'\n"
                "elif age < 18:\n    label = 'teen'\n"
                "elif age < 65:\n    label = 'adult'\n"
                "else:\n    label = 'senior'\nprint(label)")
        b.output(L, "if-age", code, ["child", "teen", "adult", "senior"],
                 "elif branches are only tested when earlier conditions were false.",
                 "Walk down the chain in order.", 2)
    for x in [4, 9, 15, 22, 30]:
        b.output(L, "if-ternary",
                 f"x = {x}\nprint('even' if x % 2 == 0 else 'odd')",
                 ["even", "odd", "Error"],
                 "The conditional expression picks 'even' when x % 2 == 0.",
                 "Check the remainder after dividing by 2.", 2)
        b.output(L, "if-nested",
                 f"x = {x}\nif x > 10:\n    print('big', 'even' if x % 2 == 0 else 'odd')\n"
                 "else:\n    print('small')",
                 ["big even", "big odd", "small"],
                 "The outer if decides big/small; the inner expression decides even/odd.",
                 "Evaluate outer first.", 3)
    for a, c in [(5, 3), (2, 9), (7, 7), (0, 4)]:
        b.output(L, "if-and-or",
                 f"a, b = {a}, {c}\nprint(a > b or b > 5)",
                 [str(not (a > c or c > 5)), "None", "Error"],
                 "or is True when at least one side is True.",
                 "One true side is enough.", 2)
        b.output(L, "if-chained",
                 f"x = {a + c}\nprint(5 <= x <= 12)",
                 [str(not (5 <= a + c <= 12)), "None", "Error"],
                 "Chained comparisons mean 5 <= x and x <= 12.",
                 "Python allows math-style chains.", 3)
    for item in ["apple", "pear", "kiwi", "plum"]:
        b.output(L, "if-in",
                 f"basket = ['apple', 'kiwi', 'plum']\n"
                 f"print('yes' if '{item}' in basket else 'no')",
                 ["yes", "no", "Error"],
                 "The in operator tests membership in the list.",
                 "Scan the list for the item.", 2)
    b.facts(L, "if-facts", [
        ("Which operator tests equality without assigning?",
         "==", ["=", "===", "equals"],
         "== compares values; = assigns. Python has no === operator.",
         "Double equals compares.", 1),
        ("What must follow an if condition in Python?",
         "A colon and an indented block",
         ["Curly braces", "The word then", "A semicolon"],
         "Python uses a colon plus indentation to define the block.",
         "No braces in Python.", 1),
        ("When does an elif branch run?",
         "When all previous conditions were false and its condition is true",
         ["Always after if", "Only when the if was true",
          "At the same time as else"],
         "The chain stops at the first true condition.",
         "First match wins.", 2),
        ("Which expression checks that x is between 1 and 10 inclusive?",
         "1 <= x <= 10", ["1 <= x or x <= 10", "x in 1..10", "between(x, 1, 10)"],
         "Chained comparisons express ranges directly.",
         "Math-style chaining works.", 2),
        ("What is the difference between == and is?",
         "== compares values; is compares object identity",
         ["They are identical", "is compares values; == compares identity",
          "is only works for numbers"],
         "Use == for equality and is mainly for None checks.",
         "Identity vs equality.", 3),
    ])
    b.truths(L, "if-tf", [
        ("An else block runs when the if condition is false.", True,
         "else is the fallback branch.", "It catches everything else.", 1),
        ("Python has a switch statement like C.", False,
         "Python 3.10+ has match/case, not switch.",
         "Think structural pattern matching.", 2),
        ("if x = 5: is valid Python for comparing x to 5.", False,
         "Assignment in a condition is a SyntaxError; use ==.",
         "One equals assigns.", 2),
        ("An empty list is treated as False in an if condition.", True,
         "Empty collections are falsy.", "Emptiness means false.", 2),
    ])
    bugs = [
        ("x = 5\nif x = 5:\n    print('five')", "Change = to =="),
        ("x = 5\nif x == 5\n    print('five')", "Add a colon after the condition"),
        ("x = 5\nif x == 5:\nprint('five')", "Indent the print line"),
        ("x = 5\nif x == 5:\n    print('five')\nelse x != 5:\n    print('other')",
         "Remove the condition after else"),
    ]
    for broken, fix in bugs:
        b.bug(L, "if-bugs", "What is wrong with this code?", broken, fix,
              [d for _, d in bugs if d != fix],
              "Conditions need ==, a colon, and an indented block; else takes no condition.",
              "Check operator, colon, and indentation.", 2)


# --------------------------------------------------------------------------
# Lesson 5: Loops
# --------------------------------------------------------------------------
def lesson5(b: Bank) -> None:
    L = "python_l5"
    for stop in [3, 4, 5, 6]:
        b.output(L, "loop-range",
                 f"total = 0\nfor i in range({stop}):\n    total += i\nprint(total)",
                 num_options(sum(range(stop)), stop, -1, 1),
                 f"range({stop}) yields 0..{stop - 1}; their sum is {sum(range(stop))}.",
                 "range excludes the stop value.", 2)
        b.output(L, "loop-range-step",
                 f"print(list(range(0, {stop * 3}, 3)))",
                 [str(list(range(0, stop * 3, 2))),
                  str(list(range(1, stop * 3, 3))),
                  str(list(range(0, stop * 3 + 1, 3)))],
                 "range(start, stop, step) jumps by the step and excludes stop.",
                 "Third argument is the step.", 2)
    for start in [5, 8, 10]:
        b.output(L, "loop-while",
                 f"n = {start}\nsteps = 0\nwhile n > 1:\n    n //= 2\n    steps += 1\nprint(steps)",
                 num_options(3, 1, -1, 2),
                 "Each iteration halves n (floor division) until it reaches 1.",
                 "Trace n: it shrinks quickly.", 3)
    for limit in [6, 9, 12]:
        b.output(L, "loop-break",
                 f"for i in range(20):\n    if i == {limit}:\n        break\nprint(i)",
                 num_options(limit, limit - 1, 19, 1),
                 f"break exits the loop when i reaches {limit}, leaving i at that value.",
                 "break stops immediately.", 2)
        b.output(L, "loop-continue",
                 f"total = 0\nfor i in range({limit}):\n    if i % 2 == 0:\n        continue\n    total += i\nprint(total)",
                 num_options(sum(i for i in range(limit) if i % 2),
                             sum(range(limit)), 1, -2),
                 "continue skips even numbers, so only odd values are added.",
                 "Skipped iterations add nothing.", 3)
    words = [["red", "green", "blue"], ["cat", "dog"], ["a", "bb", "ccc", "dddd"]]
    for items in words:
        b.output(L, "loop-enumerate",
                 f"for i, w in enumerate({items!r}):\n    print(i, w)",
                 ["\n".join(f"{i + 1} {w}" for i, w in enumerate(items)),
                  "\n".join(items),
                  "\n".join(f"{w} {i}" for i, w in enumerate(items))],
                 "enumerate pairs each item with its index, starting at 0.",
                 "Index first, then value.", 2)
        b.output(L, "loop-reversed",
                 f"print(list(reversed({items!r})))",
                 [str(items), str(sorted(items)), str(items[1:])],
                 "reversed() iterates from the last item to the first.",
                 "Back to front.", 2)
    for pairs in [([1, 2, 3], [10, 20, 30]), (["a", "b"], [1, 2, 3])]:
        xs, ys = pairs
        b.output(L, "loop-zip",
                 f"for x, y in zip({xs!r}, {ys!r}):\n    print(x, y)",
                 ["\n".join(f"{x} {y}" for x, y in zip(xs, ys, strict=False)) + "\nextra",
                  str(list(zip(xs, ys))),
                  "\n".join(f"{y} {x}" for x, y in zip(xs, ys))],
                 "zip pairs items positionally and stops at the shorter iterable.",
                 "Shortest input wins.", 3)
    for n in [3, 4]:
        b.output(L, "loop-nested",
                 f"count = 0\nfor i in range({n}):\n    for j in range({n}):\n        count += 1\nprint(count)",
                 num_options(n * n, n + n, n, 1),
                 f"The inner loop runs {n} times for each of {n} outer iterations: {n * n}.",
                 "Multiply the loop sizes.", 3)
        b.output(L, "loop-else",
                 f"for i in range({n}):\n    if i == 99:\n        break\nelse:\n    print('done')",
                 ["Nothing is printed", "done\n99", "99"],
                 "A loop's else runs when the loop finishes without break.",
                 "No break means else runs.", 3)
    b.facts(L, "loop-facts", [
        ("What does range(2, 8, 2) produce?",
         "[2, 4, 6]", ["[2, 4, 6, 8]", "[2, 3, 4, 5, 6, 7]", "[8, 6, 4]"],
         "Start 2, step 2, stop before 8: 2, 4, 6.",
         "Stop is exclusive.", 2),
        ("Which loop is best when the number of repetitions is unknown?",
         "while", ["for", "do-while", "foreach"],
         "while repeats until a condition becomes false.",
         "Condition-driven repetition.", 1),
        ("What does continue do inside a loop?",
         "Skips to the next iteration",
         ["Exits the loop", "Restarts the program", "Pauses the loop"],
         "continue abandons the current iteration only; break exits entirely.",
         "Skip vs stop.", 2),
        ("How do you loop over a list with indexes idiomatically?",
         "for i, item in enumerate(items):",
         ["for i in len(items):", "for item in items.index():",
          "while items.next():"],
         "enumerate yields (index, value) pairs.",
         "Built-in pairing helper.", 2),
    ])
    b.truths(L, "loop-tf", [
        ("range(5) includes the number 5.", False,
         "The stop value is excluded: 0 through 4.", "Half-open interval.", 1),
        ("A while loop body may run zero times.", True,
         "If the condition starts false, the body never runs.",
         "Condition checked first.", 1),
        ("break only exits the innermost enclosing loop.", True,
         "Outer loops keep running after an inner break.",
         "One level at a time.", 3),
        ("Modifying a list while iterating over it is safe and recommended.",
         False, "It causes skipped items; iterate over a copy instead.",
         "Use list(items) for a snapshot.", 3),
    ])


# --------------------------------------------------------------------------
# Lesson 6: Functions
# --------------------------------------------------------------------------
def lesson6(b: Bank) -> None:
    L = "python_l6"
    for x, y in [(3, 4), (6, 2), (9, 5), (12, 7)]:
        b.output(L, "func-basic",
                 f"def add(a, b):\n    return a + b\n\nprint(add({x}, {y}))",
                 num_options(x + y, x - y, x * y, 1),
                 f"add returns a + b = {x} + {y} = {x + y}.",
                 "Follow the return value.", 1)
        b.output(L, "func-default",
                 f"def power(base, exp=2):\n    return base ** exp\n\nprint(power({y}))",
                 num_options(y ** 2, y * 2, y, 1),
                 f"exp defaults to 2, so the result is {y} squared = {y ** 2}.",
                 "Default fills the missing argument.", 2)
        b.output(L, "func-kwargs",
                 f"def show(a, b=1):\n    return a * 10 + b\n\nprint(show(b={y}, a={x}))",
                 num_options(x * 10 + y, y * 10 + x, x + y, 1),
                 "Keyword arguments bind by name, regardless of order.",
                 "Names decide, not positions.", 2)
    for nums in [(1, 2, 3), (4, 5), (2, 2, 2, 2)]:
        b.output(L, "func-args",
                 f"def total(*nums):\n    return sum(nums)\n\nprint(total{nums!r})",
                 num_options(sum(nums), len(nums), max(nums), 1),
                 "*nums collects positional arguments into a tuple that sum() adds.",
                 "Star packs arguments.", 3)
        b.output(L, "func-lambda",
                 f"double = lambda n: n * 2\nprint(double({nums[0] + 5}))",
                 num_options((nums[0] + 5) * 2, nums[0] + 5, nums[0] * 2, 1),
                 "A lambda is a small anonymous function; this one doubles its input.",
                 "lambda params: expression.", 2)
    for n in [4, 5, 6]:
        import math
        b.output(L, "func-recursion",
                 f"def fact(n):\n    return 1 if n <= 1 else n * fact(n - 1)\n\nprint(fact({n}))",
                 num_options(math.factorial(n), n * (n - 1), n ** 2, 1),
                 f"Recursion multiplies {n} by fact({n - 1}) down to the base case: {math.factorial(n)}.",
                 "Unwind from the base case.", 3)
    b.output(L, "func-no-return",
             "def greet():\n    print('hi')\n\nresult = greet()\nprint(result)",
             ["hi", "hi\ngreet", "None"],
             "A function without return returns None, after printing 'hi'.",
             "Missing return means None.", 2)
    b.output(L, "func-scope",
             "x = 10\ndef show():\n    x = 5\n    return x\n\nprint(show(), x)",
             ["5 5", "10 10", "10 5"],
             "The local x inside show() shadows the global x without changing it.",
             "Local assignment stays local.", 3)
    b.output(L, "func-kwargs-dict",
             "def info(**data):\n    return sorted(data)\n\nprint(info(name='Sara', age=30))",
             ["['name', 'age']", "['Sara', 30]", "{'age': 30, 'name': 'Sara'}"],
             "**data collects keyword arguments into a dict; sorted() lists its keys.",
             "Double star packs keywords.", 3)
    b.output(L, "func-higher-order",
             "words = ['pear', 'fig', 'banana']\nprint(sorted(words, key=len))",
             [str(sorted(['pear', 'fig', 'banana'])),
              str(sorted(['pear', 'fig', 'banana'], reverse=True)),
              "['fig', 'pear']"],
             "key=len sorts by word length instead of alphabetically.",
             "The key function transforms each item for comparison.", 3)
    b.output(L, "func-map",
             "print(list(map(str.upper, ['a', 'b'])))",
             ["['a', 'b']", "AB", "['A']"],
             "map applies str.upper to every item; list() materializes the result.",
             "map is lazy until consumed.", 3)
    b.facts(L, "func-facts", [
        ("What does a function return if it has no return statement?",
         "None", ["0", "False", "An empty string"],
         "Python implicitly returns None.",
         "The absence value again.", 2),
        ("Why is def f(items=[]) dangerous?",
         "The same list is shared across calls",
         ["Lists cannot be defaults", "It is a syntax error",
          "It copies the list each call"],
         "Mutable defaults are created once; use None and create inside.",
         "Shared mutable state.", 3),
        ("What is a docstring?",
         "A string literal as the first statement describing the function",
         ["A comment above the function", "The function's type hints",
          "A test for the function"],
         "Docstrings are stored in __doc__ and shown by help().",
         "First statement, triple quotes.", 2),
        ("Which call passes arguments by keyword?",
         "greet(name='Sara')", ["greet('Sara')", "greet(*['Sara'])",
                                 "greet(**'Sara')"],
         "name=value syntax binds by parameter name.",
         "Look for the equals sign.", 2),
    ])
    b.truths(L, "func-tf", [
        ("Functions are objects that can be passed as arguments.", True,
         "Python treats functions as first-class values.",
         "sorted(key=len) relies on this.", 3),
        ("A lambda can contain multiple statements.", False,
         "Lambda bodies are a single expression.",
         "One expression only.", 2),
        ("Positional arguments must come before keyword arguments in a call.",
         True, "Mixing them the other way is a SyntaxError.",
         "Positionals first.", 2),
        ("Every recursive function needs a base case.", True,
         "Without one it recurses until RecursionError.",
         "Something must stop it.", 2),
    ])
    bugs = [
        ("def add(a, b)\n    return a + b", "Add a colon after the def line"),
        ("def add(a, b):\nreturn a + b", "Indent the function body"),
        ("def add(a, b):\n    a + b\nprint(add(1, 2))",
         "Return the result instead of just computing it"),
        ("def greet(name='Sara', title):\n    return title + name",
         "Move the parameter without a default before the one with a default"),
    ]
    for broken, fix in bugs:
        b.bug(L, "func-bugs", "What is wrong with this function?", broken, fix,
              [d for _, d in bugs if d != fix],
              "Definitions need a colon, an indented body, a return for results, "
              "and non-default parameters first.",
              "Check the def line and body.", 2)


# --------------------------------------------------------------------------
# Lesson 7: Lists
# --------------------------------------------------------------------------
def lesson7(b: Bank) -> None:
    L = "python_l7"
    lists = [[5, 3, 8, 1], [10, 20, 30, 40], [7, 7, 2, 9, 4], [1, 2, 3]]
    for items in lists:
        b.output(L, "list-index",
                 f"nums = {items!r}\nprint(nums[0], nums[-1], len(nums))",
                 [f"{items[-1]} {items[0]} {len(items)}",
                  f"{items[0]} {items[-1]} {len(items) - 1}",
                  f"{items[1]} {items[-1]} {len(items)}"],
                 "Index 0 is first, -1 is last, len() counts the items.",
                 "Zero-based indexing.", 1)
        b.output(L, "list-slice",
                 f"nums = {items!r}\nprint(nums[1:3])",
                 [str(items[:2]), str(items[1:]), str(items[2:3])],
                 "A slice [1:3] includes indexes 1 and 2, excluding 3.",
                 "Stop index is excluded.", 2)
        b.output(L, "list-stats",
                 f"nums = {items!r}\nprint(sum(nums), max(nums), min(nums))",
                 [f"{sum(items)} {min(items)} {max(items)}",
                  f"{sum(items) + 1} {max(items)} {min(items)}",
                  f"{len(items)} {max(items)} {min(items)}"],
                 "sum, max, and min scan the whole list.",
                 "Three separate aggregates.", 2)
        b.output(L, "list-sort",
                 f"nums = {items!r}\nnums.sort()\nprint(nums)",
                 [str(sorted(items, reverse=True)), str(items),
                  str(sorted(items)[1:])],
                 "list.sort() sorts in place in ascending order.",
                 "In place, ascending.", 2)
    for items, extra in [([1, 2], 3), (["a"], "b"), ([5, 6], 7)]:
        b.output(L, "list-append",
                 f"items = {items!r}\nitems.append({extra!r})\nprint(items)",
                 [str(items + [extra, extra]), str(items),
                  str([extra] + items)],
                 "append adds one item to the end of the list.",
                 "End of the list.", 1)
        b.output(L, "list-extend",
                 f"items = {items!r}\nitems.extend([{extra!r}, {extra!r}])\nprint(len(items))",
                 num_options(len(items) + 2, 1, -1, 2),
                 "extend adds each item of the iterable, growing the list by two here.",
                 "extend iterates its argument.", 2)
    for items in [[10, 20, 30], [1, 2, 3, 4]]:
        b.output(L, "list-pop",
                 f"nums = {items!r}\nlast = nums.pop()\nprint(last, nums)",
                 [f"{items[0]} {items[1:]}", f"{items[-1]} {items}",
                  f"None {items[:-1]}"],
                 "pop() removes and returns the last item.",
                 "Remove and return.", 2)
        b.output(L, "list-insert",
                 f"nums = {items!r}\nnums.insert(0, 99)\nprint(nums[0], len(nums))",
                 [f"99 {len(items)}", f"{items[0]} {len(items) + 1}",
                  f"99 {len(items) + 2}"],
                 "insert(0, 99) shifts existing items right and grows the list by one.",
                 "Insert shifts, not replaces.", 2)
    b.output(L, "list-alias",
             "a = [1, 2]\nb = a\nb.append(3)\nprint(a)",
             ["[1, 2]", "[3]", "Error"],
             "b = a binds another name to the same list, so appending via b shows in a.",
             "Assignment shares the object.", 3)
    b.output(L, "list-copy",
             "a = [1, 2]\nb = a.copy()\nb.append(3)\nprint(a, b)",
             ["[1, 2, 3] [1, 2, 3]", "[1, 2] [1, 2]", "[3] [1, 2, 3]"],
             "copy() makes a separate list, so a is unaffected by appending to b.",
             "Copy breaks the alias.", 3)
    b.output(L, "list-nested",
             "grid = [[1, 2], [3, 4]]\nprint(grid[1][0])",
             num_options(3, 1, 2, -1),
             "grid[1] is [3, 4]; indexing [0] of that gives 3.",
             "Row first, then column.", 2)
    b.output(L, "list-count",
             "nums = [2, 5, 2, 8, 2]\nprint(nums.count(2), nums.index(8))",
             ["3 4", "2 3", "3 3"],
             "count(2) finds three 2s; index(8) returns its zero-based position, 3.",
             "Count vs position.", 2)
    b.output(L, "list-unpack",
             "first, *rest = [10, 20, 30, 40]\nprint(first, rest)",
             ["10 [20, 30]", "10 20", "[10] [20, 30, 40]"],
             "Starred unpacking collects the remaining items into a list.",
             "Star gathers the rest.", 3)
    b.facts(L, "list-facts", [
        ("What does nums[-1] return?",
         "The last item", ["The first item", "An error", "The length"],
         "Negative indexes count from the end.",
         "-1 is the end.", 1),
        ("Difference between append([1, 2]) and extend([1, 2])?",
         "append adds the list as one item; extend adds each item",
         ["They are identical", "extend adds one item; append adds each",
          "append only works with numbers"],
         "append nests; extend flattens one level.",
         "One item vs many.", 2),
        ("Which creates an empty list?",
         "[]", ["{}", "()", "list"],
         "Square brackets with nothing inside; {} is a dict.",
         "Brackets mean list.", 1),
        ("What does sorted(nums) return compared with nums.sort()?",
         "A new list, leaving nums unchanged",
         ["None, sorting in place", "The same list object",
          "A tuple of the items"],
         "sorted() is non-mutating; sort() mutates and returns None.",
         "Function vs method.", 3),
    ])
    b.truths(L, "list-tf", [
        ("Lists can hold items of different types.", True,
         "A list may mix ints, strings, and other objects.",
         "No single-type rule.", 1),
        ("nums.sort() returns the sorted list.", False,
         "It sorts in place and returns None.",
         "Use sorted() for a new list.", 2),
        ("Accessing nums[100] on a short list raises IndexError.", True,
         "Out-of-range indexing raises IndexError (slices do not).",
         "Indexing is strict.", 2),
        ("[0] * 3 creates [0, 0, 0].", True,
         "List multiplication repeats the items.",
         "Like string repetition.", 2),
    ])


# --------------------------------------------------------------------------
# Lesson 8: Dictionaries & Sets
# --------------------------------------------------------------------------
def lesson8(b: Bank) -> None:
    L = "python_l8"
    people = [("Sara", "dev", 30), ("Omar", "designer", 25),
              ("Lina", "manager", 41), ("Karim", "dev", 28)]
    for name, role, age in people:
        b.output(L, "dict-get",
                 f"user = {{'name': '{name}', 'role': '{role}'}}\n"
                 "print(user.get('city', 'Cairo'))",
                 ["None", "KeyError", name],
                 "get() returns the default 'Cairo' because 'city' is not a key.",
                 "Default avoids KeyError.", 2)
        b.output(L, "dict-access",
                 f"user = {{'name': '{name}', 'age': {age}}}\n"
                 "print(user['name'], user['age'] + 1)",
                 [f"{name} {age}", f"{age} {name}", f"{name} {age + 2}"],
                 "Square brackets fetch values by key; arithmetic then applies.",
                 "Key lookup, then compute.", 1)
        b.output(L, "dict-update",
                 f"user = {{'name': '{name}'}}\nuser['role'] = '{role}'\n"
                 "print(sorted(user))",
                 ["['name']", "['role']", "['name', 'role', 'age']"],
                 "Assigning to a new key adds it; sorted() lists keys alphabetically.",
                 "New key, new entry.", 2)
    for scores in [{"math": 90, "art": 75}, {"a": 1, "b": 2, "c": 3}]:
        b.output(L, "dict-values",
                 f"scores = {scores!r}\nprint(sum(scores.values()))",
                 num_options(sum(scores.values()), 1, -1, len(scores)),
                 "values() yields every value; sum() adds them.",
                 "Values, not keys.", 2)
        b.output(L, "dict-items-len",
                 f"data = {scores!r}\nprint(len(data), list(data))",
                 [f"{len(scores)} {list(scores.values())}",
                  f"{len(scores) + 1} {list(scores)}",
                  f"{len(scores)} {sorted(scores.values())}"],
                 "len() counts keys; list(dict) gives the keys in insertion order.",
                 "Iterating a dict yields keys.", 3)
    b.output(L, "dict-merge",
             "a = {'x': 1, 'y': 2}\nb = {'y': 9, 'z': 3}\nprint(a | b)",
             ["{'x': 1, 'y': 2, 'z': 3}", "{'x': 1, 'y': 11, 'z': 3}",
              "{'y': 9, 'z': 3}"],
             "The | merge keeps all keys; on conflict the right value wins.",
             "Right side wins ties.", 3)
    b.output(L, "dict-pop",
             "d = {'a': 1, 'b': 2}\nvalue = d.pop('a')\nprint(value, d)",
             ["1 {'a': 1, 'b': 2}", "None {'b': 2}", "2 {'a': 1}"],
             "pop(key) removes the entry and returns its value.",
             "Remove and return.", 2)
    set_pairs = [({1, 2, 3}, {3, 4}), ({'a', 'b'}, {'b', 'c'}),
                 ({5, 6, 7}, {7, 8, 9})]
    for left, right in set_pairs:
        b.output(L, "set-union",
                 f"print(sorted(set({sorted(left)!r}) | set({sorted(right)!r})))",
                 [str(sorted(left & right)), str(sorted(left - right)),
                  str(sorted(left))],
                 "The | operator unions sets, keeping each value once.",
                 "Union means everything.", 2)
        b.output(L, "set-intersection",
                 f"print(sorted(set({sorted(left)!r}) & set({sorted(right)!r})))",
                 [str(sorted(left | right)), str(sorted(left - right)),
                  str(sorted(right - left))],
                 "The & operator keeps only values present in both sets.",
                 "Intersection means common.", 2)
        b.output(L, "set-difference",
                 f"print(sorted(set({sorted(left)!r}) - set({sorted(right)!r})))",
                 [str(sorted(right - left)), str(sorted(left & right)),
                  str(sorted(left | right))],
                 "Difference keeps values in the left set but not the right.",
                 "Order matters for -.", 3)
    for items in [[1, 2, 2, 3, 3, 3], ["a", "b", "a", "c"]]:
        b.output(L, "set-dedupe",
                 f"print(len(set({items!r})))",
                 num_options(len(set(items)), 1, -1, 2),
                 "Converting to a set drops duplicates before counting.",
                 "Sets store unique values.", 2)
    b.output(L, "set-add",
             "tags = {'python'}\ntags.add('python')\ntags.add('web')\nprint(len(tags))",
             num_options(2, 1, 2, -1),
             "Adding an existing value changes nothing; the set ends with two items.",
             "Duplicates are ignored.", 2)
    b.facts(L, "dict-facts", [
        ("Which types can be dictionary keys?",
         "Immutable types like str, int, and tuple",
         ["Lists and dicts", "Only strings", "Any type at all"],
         "Keys must be hashable; mutable containers are not.",
         "Hashable means immutable-ish.", 3),
        ("Average time complexity of a dict lookup?",
         "O(1)", ["O(n)", "O(log n)", "O(n log n)"],
         "Hash tables give constant-time average lookups.",
         "Hashing jumps straight there.", 3),
        ("How do you create an empty set?",
         "set()", ["{}", "[]", "set[]"],
         "{} creates an empty dict, so set() is required.",
         "Braces alone mean dict.", 2),
        ("What does 'name' in user check?",
         "Whether 'name' is a key in the dict",
         ["Whether 'name' is a value", "Whether user has length",
          "Whether name is a variable"],
         "Membership on a dict tests keys.",
         "Keys, not values.", 2),
    ])
    b.truths(L, "dict-tf", [
        ("Dictionaries preserve insertion order.", True,
         "Since Python 3.7, dict order is guaranteed to be insertion order.",
         "Order is reliable now.", 2),
        ("Sets keep their items in sorted order.", False,
         "Sets are unordered; sort explicitly if order matters.",
         "No ordering guarantee.", 2),
        ("d['missing'] returns None instead of raising.", False,
         "Bracket access raises KeyError; use get() for a default.",
         "get() is the safe one.", 2),
        ("Checking membership in a set is typically faster than in a list.",
         True, "Set lookup is O(1) average versus O(n) for a list scan.",
         "Hashing beats scanning.", 3),
    ])


# --------------------------------------------------------------------------
# Lesson 9: Comprehensions
# --------------------------------------------------------------------------
def lesson9(b: Bank) -> None:
    L = "python_l9"
    for n in [5, 6, 8]:
        b.output(L, "comp-square",
                 f"print([x * x for x in range({n})])",
                 [str([x * 2 for x in range(n)]),
                  str([x * x for x in range(1, n)]),
                  str([x + x for x in range(n)])],
                 "The comprehension squares each value from range().",
                 "Transform every item.", 2)
        b.output(L, "comp-filter",
                 f"print([x for x in range({n * 2}) if x % 3 == 0])",
                 [str([x for x in range(n * 2) if x % 2 == 0]),
                  str([x for x in range(n * 2) if x % 3 == 1]),
                  str(list(range(n * 2)))],
                 "The if clause keeps only multiples of 3.",
                 "Filter after generating.", 2)
        b.output(L, "comp-conditional",
                 f"print(['even' if x % 2 == 0 else 'odd' for x in range({n})])",
                 [str(['odd' if x % 2 == 0 else 'even' for x in range(n)]),
                  str(['even'] * n), str(list(range(n)))],
                 "A conditional expression inside the comprehension labels each number.",
                 "Label, do not filter.", 3)
    for words in [["hi", "python", "code"], ["a", "bb", "ccc"]]:
        b.output(L, "comp-dict",
                 f"words = {words!r}\nprint({{w: len(w) for w in words}})",
                 [str({w: len(w) + 1 for w in words}),
                  str({len(w): w for w in words}), str(words)],
                 "A dict comprehension maps each word to its length.",
                 "Key: value pairs.", 3)
        b.output(L, "comp-upper",
                 f"print([w.upper() for w in {words!r} if len(w) > 1])",
                 [str([w.upper() for w in words]),
                  str([w for w in words if len(w) > 1]),
                  str([w.lower() for w in words])],
                 "Only words longer than one character survive, uppercased.",
                 "Filter and transform together.", 3)
    for nums in [[1, 2, 2, 3, 3], [5, 5, 6, 7, 7]]:
        b.output(L, "comp-set",
                 f"print(sorted({{x * 10 for x in {nums!r}}}))",
                 [str(sorted({x * 10 for x in nums}) + [0]),
                  str([x * 10 for x in nums]),
                  str(sorted(set(nums)))],
                 "A set comprehension deduplicates the transformed values.",
                 "Braces with one expression make a set.", 3)
    b.output(L, "comp-nested",
             "print([(i, j) for i in range(2) for j in range(2)])",
             [str([(i, j) for i in range(2) for j in range(2) if i != j]),
              str([(0, 0), (1, 1)]), str([0, 1, 2, 3])],
             "Nested fors in a comprehension produce every (i, j) combination.",
             "Outer loop first.", 3)
    b.output(L, "comp-genexp",
             "print(sum(x * x for x in range(5)))",
             num_options(30, 10, 5, -5),
             "A generator expression feeds sum() lazily: 0+1+4+9+16 = 30.",
             "No intermediate list needed.", 3)
    b.output(L, "comp-enumerate",
             "names = ['a', 'b', 'c']\nprint({i: n for i, n in enumerate(names)})",
             ["{1: 'a', 2: 'b', 3: 'c'}", "{'a': 0, 'b': 1, 'c': 2}",
              "['a', 'b', 'c']"],
             "enumerate supplies indexes starting at 0 as dict keys.",
             "Index becomes the key.", 3)
    b.output(L, "comp-zip",
             "keys = ['a', 'b']\nvals = [1, 2]\nprint({k: v for k, v in zip(keys, vals)})",
             ["{'a': 2, 'b': 1}", "{1: 'a', 2: 'b'}", "[('a', 1), ('b', 2)]"],
             "zip pairs keys with values; the comprehension builds the dict.",
             "Pair, then map.", 3)
    b.output(L, "comp-flatten",
             "rows = [[1, 2], [3, 4]]\nprint([x for row in rows for x in row])",
             ["[[1, 2], [3, 4]]", "[1, 3, 2, 4]", "[4, 3, 2, 1]"],
             "Reading left to right: for each row, for each x in the row.",
             "Flatten one level.", 3)
    b.facts(L, "comp-facts", [
        ("What does [x for x in range(10) if x > 7] produce?",
         "[8, 9]", ["[7, 8, 9]", "[0, 1, 2]", "[9]"],
         "Only 8 and 9 pass the filter.",
         "Strictly greater than 7.", 2),
        ("When should you avoid a comprehension?",
         "When the logic is complex and a loop reads clearer",
         ["Never; always use comprehensions", "When the list is small",
          "When using strings"],
         "Readability wins; nested conditions belong in a plain loop.",
         "Clarity over cleverness.", 3),
        ("What type does (x for x in range(3)) create?",
         "A generator", ["A tuple", "A list", "A set"],
         "Parentheses with a comprehension make a lazy generator.",
         "Lazy, one item at a time.", 3),
        ("In [f(x) for x in items if cond(x)], what runs first per item?",
         "The condition check", ["f(x)", "Both at once", "Neither"],
         "Items failing the condition never reach f(x).",
         "Filter before transform.", 3),
    ])
    b.truths(L, "comp-tf", [
        ("Comprehensions are usually faster than append loops.", True,
         "They avoid repeated attribute lookups and append calls.",
         "Optimized bytecode path.", 3),
        ("A dict comprehension uses {key: value for ...} syntax.", True,
         "The colon distinguishes it from a set comprehension.",
         "Colon means dict.", 2),
        ("Variables inside a comprehension leak into the outer scope.",
         False, "Comprehensions have their own scope in Python 3.",
         "The loop variable stays inside.", 3),
        ("[x for x in 'abc'] produces ['a', 'b', 'c'].", True,
         "Iterating a string yields its characters.",
         "Strings are iterable.", 2),
    ])


# --------------------------------------------------------------------------
# Lesson 10: Sorting, Slicing & Algorithms
# --------------------------------------------------------------------------
def lesson10(b: Bank) -> None:
    L = "python_l10"
    word_lists = [["pear", "fig", "apple"], ["banana", "kiwi", "plum", "fig"],
                  ["ccc", "a", "bb"]]
    for words in word_lists:
        b.output(L, "sort-key-len",
                 f"words = {words!r}\nprint(sorted(words, key=len))",
                 [str(sorted(words)), str(sorted(words, key=len, reverse=True)),
                  str(words)],
                 "key=len orders words by length, shortest first.",
                 "Length decides order.", 2)
        b.output(L, "sort-reverse",
                 f"print(sorted({words!r}, reverse=True))",
                 [str(sorted(words)), str(words[::-1]),
                  str(sorted(words, key=len))],
                 "reverse=True sorts descending alphabetically.",
                 "Descending order.", 2)
    for nums in [[3, -1, 2, -5], [-10, 4, -2, 7]]:
        b.output(L, "sort-key-abs",
                 f"print(sorted({nums!r}, key=abs))",
                 [str(sorted(nums)), str(sorted(nums, key=abs, reverse=True)),
                  str([abs(n) for n in nums])],
                 "key=abs compares magnitudes while keeping the original values.",
                 "Compare by absolute value.", 3)
    people = [[("Sara", 30), ("Omar", 25), ("Lina", 41)],
              [("a", 3), ("b", 1), ("c", 2)]]
    for rows in people:
        b.output(L, "sort-key-lambda",
                 f"people = {rows!r}\nprint(sorted(people, key=lambda p: p[1]))",
                 [str(sorted(rows)), str(sorted(rows, key=lambda p: p[1], reverse=True)),
                  str(rows)],
                 "The lambda extracts the second element as the sort key.",
                 "Sort by age/score.", 3)
    for text in ["python", "developer", "sanad"]:
        b.output(L, "slice-reverse",
                 f"text = {text!r}\nprint(text[::-1])",
                 [text, text[1:], text[:-1]],
                 "A step of -1 walks the string backwards.",
                 "Negative step reverses.", 2)
        b.output(L, "slice-step",
                 f"text = {text!r}\nprint(text[::2])",
                 [text[1::2], text[:2], text[::3]],
                 "[::2] takes every second character starting at index 0.",
                 "Skip one, take one.", 2)
        b.output(L, "slice-range",
                 f"text = {text!r}\nprint(text[1:-1])",
                 [text[1:], text[:-1], text[0:-1]],
                 "[1:-1] drops the first and last characters.",
                 "Trim both ends.", 2)
    for word in ["banana", "mississippi", "level"]:
        from collections import Counter
        top = Counter(word).most_common(1)
        b.output(L, "counter-top",
                 "from collections import Counter\n"
                 f"print(Counter({word!r}).most_common(1))",
                 [str(Counter(word).most_common(2)),
                  str([(word[0], 1)]), str(len(set(word)))],
                 "Counter tallies characters; most_common(1) returns the top pair.",
                 "Count, then rank.", 3)
    b.output(L, "algo-dedupe",
             "nums = [3, 1, 3, 2, 1]\nseen = []\nfor n in nums:\n"
             "    if n not in seen:\n        seen.append(n)\nprint(seen)",
             ["[1, 2, 3]", "[3, 1, 2, 3]", "[3, 2, 1]"],
             "Tracking seen values preserves first-occurrence order.",
             "Keep first, drop repeats.", 3)
    b.output(L, "algo-two-sum",
             "nums = [2, 7, 11, 15]\ntarget = 9\n"
             "pair = [(i, j) for i in range(len(nums)) for j in range(i + 1, len(nums)) "
             "if nums[i] + nums[j] == target]\nprint(pair)",
             ["[(0, 2)]", "[(1, 2)]", "[]"],
             "2 + 7 = 9, so indexes 0 and 1 form the pair.",
             "Find two that add to 9.", 3)
    b.output(L, "algo-palindrome",
             "word = 'racecar'\nprint(word == word[::-1])",
             ["False", "None", "Error"],
             "A palindrome reads the same reversed, so the comparison is True.",
             "Reverse and compare.", 2)
    b.output(L, "algo-max-run",
             "nums = [1, 4, 2, 8, 5]\nbest = max(nums[i] + nums[i + 1] "
             "for i in range(len(nums) - 1))\nprint(best)",
             num_options(13, 12, 9, -3),
             "Adjacent pair sums are 5, 6, 10, 13; the maximum is 13.",
             "Check each neighboring pair.", 3)
    b.facts(L, "algo-facts", [
        ("What is the time complexity of Python's built-in sort (Timsort)?",
         "O(n log n) average", ["O(n)", "O(n^2) always", "O(log n)"],
         "Timsort runs in O(n log n) worst/average and O(n) on sorted data.",
         "Comparison sorts need n log n.", 3),
        ("Binary search requires the data to be...",
         "Sorted", ["Unique", "Numeric only", "Stored in a set"],
         "Halving the search space only works on ordered data.",
         "Order enables halving.", 2),
        ("Which structure gives O(1) average membership tests?",
         "set", ["list", "tuple", "sorted list with linear scan"],
         "Hash-based sets answer membership in constant average time.",
         "Hashing again.", 3),
        ("What does text[10:20] do when text has only 5 characters?",
         "Returns an empty string", ["Raises IndexError", "Returns the text",
                                      "Returns None"],
         "Slices clamp to bounds instead of raising.",
         "Slices are forgiving.", 3),
    ])
    b.truths(L, "algo-tf", [
        ("Python's sort is stable: equal keys keep their original order.",
         True, "Stability lets you sort by multiple keys in passes.",
         "Timsort is stable.", 3),
        ("sorted() modifies the list it is given.", False,
         "sorted() returns a new list; sort() modifies in place.",
         "Function vs method.", 2),
        ("A slice creates a copy of a list.", True,
         "nums[:] is a shallow copy, independent of the original list object.",
         "Copy, not alias.", 2),
        ("Counter is a subclass of dict.", True,
         "Counter maps items to counts with dict behaviour.",
         "Counts as values.", 3),
    ])


# --------------------------------------------------------------------------
# Lesson 11: Classes, Inheritance & Dataclasses
# --------------------------------------------------------------------------
def lesson11(b: Bank) -> None:
    L = "python_l11"
    for name, age in [("Sara", 30), ("Omar", 25), ("Lina", 41)]:
        b.output(L, "class-basic",
                 "class User:\n    def __init__(self, name, age):\n"
                 "        self.name = name\n        self.age = age\n\n"
                 f"u = User({name!r}, {age})\nprint(u.name, u.age + 1)",
                 [f"{name} {age}", f"{age} {name}", f"{name} {age + 2}"],
                 "__init__ stores the arguments as instance attributes.",
                 "self holds the data.", 2)
        start = age - 25
        b.output(L, "class-method",
                 f"class Counter:\n    def __init__(self):\n        self.n = {start}\n"
                 "    def bump(self):\n        self.n += 1\n        return self.n\n\n"
                 "c = Counter()\nc.bump()\nprint(c.bump())",
                 num_options(start + 2, 1, 3, -1),
                 "Each bump() call increments the same instance attribute.",
                 "State persists on the instance.", 2)
    b.output(L, "class-attr",
             "class Team:\n    size = 0\n\n"
             "a, b = Team(), Team()\na.size = 5\nprint(a.size, b.size, Team.size)",
             ["5 5 5", "0 0 0", "5 5 0"],
             "Assigning a.size creates an instance attribute shadowing the class one; "
             "b and Team still see 0.",
             "Instance shadows class.", 3)
    b.output(L, "class-inherit",
             "class Animal:\n    def speak(self):\n        return '...'\n\n"
             "class Dog(Animal):\n    def speak(self):\n        return 'Woof'\n\n"
             "print(Dog().speak(), Animal().speak())",
             ["... Woof", "Woof Woof", "... ..."],
             "Dog overrides speak(); Animal keeps its own version.",
             "Override replaces for subclass.", 2)
    b.output(L, "class-super",
             "class A:\n    def greet(self):\n        return 'A'\n\n"
             "class B(A):\n    def greet(self):\n        return super().greet() + 'B'\n\n"
             "print(B().greet())",
             ["B", "BA", "A"],
             "super().greet() calls the parent implementation, then 'B' is appended.",
             "Parent first, then extend.", 3)
    b.output(L, "class-isinstance",
             "class A:\n    pass\n\nclass B(A):\n    pass\n\n"
             "print(isinstance(B(), A), isinstance(A(), B))",
             ["False True", "True True", "False False"],
             "A subclass instance is an instance of the parent, not vice versa.",
             "Is-a flows downward.", 3)
    b.output(L, "dataclass-eq",
             "from dataclasses import dataclass\n\n@dataclass\nclass Point:\n"
             "    x: int\n    y: int = 0\n\nprint(Point(1, 2) == Point(1, 2), Point(3).y)",
             ["False 0", "True 3", "False 3"],
             "@dataclass generates __eq__ comparing fields, and y defaults to 0.",
             "Generated equality and defaults.", 3)
    b.output(L, "dataclass-repr",
             "from dataclasses import dataclass\n\n@dataclass\nclass Task:\n"
             "    title: str\n    done: bool = False\n\nprint(Task('Ship'))",
             ["Task(title='Ship', done=False)", "<Task object>",
              "Task('Ship', False)"],
             "@dataclass generates a readable __repr__ with field names.",
             "Name=value format.", 3)
    b.output(L, "class-property",
             "class Circle:\n    def __init__(self, r):\n        self.r = r\n"
             "    @property\n    def diameter(self):\n        return self.r * 2\n\n"
             "print(Circle(4).diameter)",
             num_options(8, 4, 16, -2),
             "@property lets a method be accessed like an attribute (no parentheses).",
             "Access, do not call.", 3)
    b.output(L, "class-dunder",
             "class Bag:\n    def __init__(self, items):\n        self.items = items\n"
             "    def __len__(self):\n        return len(self.items)\n\n"
             "print(len(Bag([1, 2, 3])))",
             num_options(3, 0, 2, 1),
             "__len__ is what len() calls on the object.",
             "Dunder hooks power built-ins.", 3)
    b.output(L, "class-str",
             "class Money:\n    def __init__(self, amount):\n        self.amount = amount\n"
             "    def __str__(self):\n        return f'${self.amount}'\n\n"
             "print(Money(50))",
             ["50", "<Money object>", "$50.00"],
             "print() uses __str__ for the human-readable form.",
             "str is for users.", 3)
    b.output(L, "class-composition",
             "class Engine:\n    def start(self):\n        return 'vroom'\n\n"
             "class Car:\n    def __init__(self):\n        self.engine = Engine()\n\n"
             "print(Car().engine.start())",
             ["Error", "Engine", "None"],
             "Composition: a Car has an Engine and delegates to it.",
             "Has-a, not is-a.", 3)
    b.facts(L, "class-facts", [
        ("What is self in a method definition?",
         "The instance the method was called on",
         ["The class itself", "A keyword that must be named self",
          "The parent class"],
         "Python passes the instance explicitly as the first argument.",
         "Explicit instance.", 2),
        ("When is __init__ called?",
         "Automatically when an instance is created",
         ["When the class is defined", "Only if you call it manually",
          "When the object is deleted"],
         "Construction triggers __init__ to set up the instance.",
         "Creation time.", 2),
        ("What does @dataclass(frozen=True) add?",
         "Immutability: fields cannot be reassigned",
         ["Faster creation", "Automatic JSON output", "Private fields"],
         "Frozen dataclasses raise on attribute assignment and become hashable.",
         "Frozen means locked.", 3),
        ("Why prefer composition over deep inheritance?",
         "Looser coupling and easier reuse of parts",
         ["It runs faster", "Inheritance is deprecated",
          "Composition needs no classes"],
         "Has-a relationships compose flexibly; deep hierarchies get rigid.",
         "Flexibility wins.", 3),
        ("What does @classmethod receive as its first argument?",
         "The class (cls)", ["The instance", "Nothing", "The module"],
         "Class methods operate on the class, useful as alternative constructors.",
         "cls, not self.", 3),
    ])
    b.truths(L, "class-tf", [
        ("Python supports multiple inheritance.", True,
         "A class can inherit from several parents, resolved by the MRO.",
         "class C(A, B) is legal.", 3),
        ("Name-mangled attributes like __x are truly private.", False,
         "They are renamed to _ClassName__x but still accessible.",
         "Convention plus mangling.", 3),
        ("dataclass field(default_factory=list) is the safe mutable default.",
         True, "The factory creates a fresh list per instance.",
         "Fresh object each time.", 3),
        ("Every class implicitly inherits from object.", True,
         "object is the root of the class hierarchy.",
         "Ultimate ancestor.", 2),
    ])


# --------------------------------------------------------------------------
# Lesson 12: Exceptions, Context Managers & Modules
# --------------------------------------------------------------------------
def lesson12(b: Bank) -> None:
    L = "python_l12"
    for raw in ["42", "abc", "7", "3.5"]:
        b.output(L, "exc-parse",
                 f"try:\n    value = int({raw!r})\n    print(value * 2)\n"
                 "except ValueError:\n    print('invalid')",
                 ["invalid", raw, "Error"],
                 "int() raises ValueError for non-integer text, which the except handles.",
                 "Conversion can fail.", 2)
    for a, d in [(10, 2), (10, 0), (9, 3)]:
        b.output(L, "exc-div",
                 f"try:\n    print({a} // {d})\nexcept ZeroDivisionError:\n"
                 "    print('no')\nfinally:\n    print('done')",
                 ["done", "no", f"{a // d if d else 0}\ndone"],
                 "finally always runs, whether or not an exception occurred.",
                 "finally is unconditional.", 3)
    b.output(L, "exc-else",
             "try:\n    x = int('5')\nexcept ValueError:\n    print('bad')\n"
             "else:\n    print('ok', x)",
             ["bad", "ok", "ok 5\nbad"],
             "The else block runs only when try raised nothing.",
             "Else means success path.", 3)
    b.output(L, "exc-raise",
             "def check(age):\n    if age < 0:\n        raise ValueError('negative')\n"
             "    return age\n\ntry:\n    check(-1)\nexcept ValueError as e:\n    print(e)",
             ["ValueError", "-1", "Error"],
             "raise sends the exception to the matching except, bound to e.",
             "The message travels with it.", 3)
    b.output(L, "exc-custom",
             "class TooBig(Exception):\n    pass\n\ntry:\n    raise TooBig('huge')\n"
             "except TooBig:\n    print('caught')",
             ["huge", "Exception", "Error"],
             "Custom exceptions subclass Exception and are caught by their own type.",
             "Subclass to define.", 3)
    b.output(L, "exc-order",
             "try:\n    int('x')\nexcept Exception:\n    print('general')\n"
             "except ValueError:\n    print('specific')",
             ["specific", "general\nspecific", "Error"],
             "Handlers are tried in order; the broad Exception matches first here, "
             "which is why specific handlers must come first.",
             "First match wins.", 3)
    b.output(L, "ctx-custom",
             "class Box:\n    def __enter__(self):\n        print('open')\n"
             "        return self\n    def __exit__(self, *args):\n"
             "        print('close')\n\nwith Box():\n    print('inside')",
             ["inside\nopen\nclose", "open\ninside", "open\nclose\ninside"],
             "with calls __enter__ before the block and __exit__ after it.",
             "Enter, body, exit.", 3)
    b.output(L, "module-math",
             "import math\nprint(math.floor(3.9), math.ceil(3.1))",
             ["4 3", "3 3", "4 4"],
             "floor rounds down, ceil rounds up.",
             "Down then up.", 2)
    b.output(L, "module-json",
             "import json\ndata = json.loads('{\"a\": 1}')\nprint(data['a'] + 1)",
             num_options(2, 1, 3, -1),
             "json.loads parses JSON text into Python objects.",
             "Text in, dict out.", 3)
    b.output(L, "module-datetime",
             "from datetime import date\nprint(date(2026, 1, 2).year)",
             num_options(2026, 1, 2, -1),
             "date objects expose .year, .month, and .day attributes.",
             "Attribute access.", 2)
    b.output(L, "module-collections",
             "from collections import defaultdict\ncounts = defaultdict(int)\n"
             "counts['a'] += 1\ncounts['a'] += 1\nprint(counts['a'], counts['b'])",
             ["2 KeyError", "1 0", "2 1"],
             "defaultdict(int) creates missing values as 0, so += works directly.",
             "Missing keys auto-create.", 3)
    b.facts(L, "exc-facts", [
        ("Which exception does int('abc') raise?",
         "ValueError", ["TypeError", "KeyError", "SyntaxError"],
         "The type is right (str) but the value cannot be parsed.",
         "Bad value, not bad type.", 2),
        ("What is the purpose of a context manager (with)?",
         "Guaranteed setup and cleanup, even on errors",
         ["Faster loops", "Private variables", "Thread safety"],
         "with ensures resources like files are closed reliably.",
         "Cleanup guarantee.", 3),
        ("How do you import only sqrt from math?",
         "from math import sqrt",
         ["import math.sqrt", "include math.sqrt", "using math import sqrt"],
         "from X import Y brings one name into your namespace.",
         "from ... import ...", 2),
        ("What does the if __name__ == '__main__': guard do?",
         "Runs code only when the file is executed directly, not imported",
         ["Speeds up imports", "Marks the main class", "Enables debugging"],
         "Imported modules have __name__ set to their module name.",
         "Direct run vs import.", 3),
        ("Which clause re-raises the current exception?",
         "A bare raise inside except",
         ["raise again", "throw", "except: pass"],
         "Bare raise propagates the active exception after handling/logging.",
         "Raise with no argument.", 3),
    ])
    b.truths(L, "exc-tf", [
        ("finally runs even when the try block returns a value.", True,
         "finally executes before the function actually returns.",
         "Cleanup before exit.", 3),
        ("Catching bare except: is recommended practice.", False,
         "It also catches KeyboardInterrupt and SystemExit; catch specific types.",
         "Too broad is dangerous.", 3),
        ("Exceptions are objects that can carry data.", True,
         "Exception instances hold args and custom attributes.",
         "They are regular objects.", 2),
        ("A module is imported and executed only once per process.", True,
         "Subsequent imports reuse the cached module in sys.modules.",
         "Import caching.", 3),
    ])


# --------------------------------------------------------------------------
# Lesson 13: Asyncio & Concurrency
# --------------------------------------------------------------------------
def lesson13(b: Bank) -> None:
    L = "python_l13"
    for x, y in [(1, 2), (3, 4), (5, 6)]:
        b.output(L, "async-gather",
                 "import asyncio\n\nasync def double(n):\n    return n * 2\n\n"
                 "async def main():\n"
                 f"    print(await asyncio.gather(double({x}), double({y})))\n\n"
                 "asyncio.run(main())",
                 [str([x, y]), str([y * 2, x * 2]), str(x * 2 + y * 2)],
                 "gather runs the coroutines concurrently and returns results in order.",
                 "Order preserved.", 3)
        b.output(L, "async-await",
                 "import asyncio\n\nasync def add(a, b):\n    return a + b\n\n"
                 f"print(asyncio.run(add({x}, {y})))",
                 num_options(x + y, x * y, x - y, 1),
                 "asyncio.run drives the coroutine to completion and returns its result.",
                 "run() is the entry point.", 3)
    b.output(L, "async-order",
             "import asyncio\n\nasync def task(name, delay):\n"
             "    await asyncio.sleep(delay)\n    print(name)\n\n"
             "async def main():\n"
             "    await asyncio.gather(task('slow', 0.05), task('fast', 0.01))\n\n"
             "asyncio.run(main())",
             ["slow\nfast", "slow", "fast"],
             "The shorter sleep finishes first even though it started second: "
             "awaiting sleep yields control to the event loop.",
             "Non-blocking waits overlap.", 3)
    b.facts(L, "async-facts", [
        ("What does calling an async def function return?",
         "A coroutine object that must be awaited",
         ["The result immediately", "A thread", "A Future that already ran"],
         "The body does not execute until awaited or scheduled.",
         "Nothing runs yet.", 3),
        ("Why is time.sleep() harmful inside async code?",
         "It blocks the whole event loop thread",
         ["It raises an error", "It cancels other tasks",
          "It only sleeps the current coroutine"],
         "Blocking calls freeze every coroutine; use await asyncio.sleep().",
         "One thread, many tasks.", 3),
        ("What does asyncio.create_task() do?",
         "Schedules a coroutine to run concurrently on the loop",
         ["Creates an OS thread", "Runs the coroutine immediately to completion",
          "Copies the coroutine"],
         "Tasks are scheduled and run when the current coroutine awaits.",
         "Schedule, then await later.", 3),
        ("asyncio.gather returns results in which order?",
         "The order the awaitables were passed in",
         ["Completion order", "Random order", "Reverse order"],
         "gather preserves input order regardless of finish order.",
         "Input order guaranteed.", 3),
        ("When is asyncio the right tool?",
         "Many I/O-bound operations waiting on network or disk",
         ["CPU-heavy number crunching", "Replacing all threads everywhere",
          "Single-threaded math loops"],
         "Concurrency helps while waiting; CPU work needs processes.",
         "Waiting, not computing.", 3),
        ("How do you run blocking code without stalling the loop?",
         "await asyncio.to_thread(blocking_fn)",
         ["Call it directly", "Wrap it in async def",
          "Use time.sleep(0) first"],
         "to_thread offloads blocking work to a worker thread.",
         "Offload the blocker.", 3),
        ("What happens to a coroutine that is never awaited?",
         "It never runs and Python warns about it",
         ["It runs in the background", "It raises immediately",
          "It runs at program exit"],
         "Unawaited coroutines produce a RuntimeWarning and do nothing.",
         "Await or schedule it.", 3),
        ("What does an asyncio.Lock protect?",
         "A critical section from concurrent coroutines",
         ["A file from other processes", "Memory from garbage collection",
          "The event loop from stopping"],
         "Only one coroutine holds the lock at a time.",
         "Mutual exclusion for coroutines.", 3),
        ("What does asyncio.Semaphore(3) limit?",
         "At most 3 coroutines in the guarded section at once",
         ["Total tasks created to 3", "The loop to 3 threads",
          "Sleep time to 3 seconds"],
         "Semaphores cap concurrency, e.g. parallel downloads.",
         "A concurrency cap.", 3),
        ("How is a task usually cancelled?",
         "task.cancel(), raising CancelledError inside it",
         ["task.stop()", "Deleting the task object", "asyncio.kill(task)"],
         "Cancellation injects CancelledError at the next await point.",
         "Cooperative cancellation.", 3),
    ])
    b.truths(L, "async-tf", [
        ("await can only be used inside async def functions.", True,
         "Using await elsewhere is a SyntaxError (outside REPL tricks).",
         "Async context required.", 2),
        ("Asyncio runs coroutines on multiple CPU cores by default.", False,
         "One event loop thread; parallelism needs processes.",
         "Concurrency, not parallelism.", 3),
        ("asyncio.sleep(0) yields control to the event loop.", True,
         "Even a zero sleep lets other tasks run.",
         "A cooperative yield.", 3),
        ("Exceptions in gather propagate to the awaiter by default.", True,
         "The first exception is raised unless return_exceptions=True.",
         "Errors surface.", 3),
    ])
    bugs = [
        ("async def fetch():\n    return 42\n\nresult = fetch()\nprint(result + 1)",
         "Await the coroutine: result = await fetch() (inside async code)"),
        ("import asyncio\n\nasync def main():\n    asyncio.sleep(1)\n    print('done')",
         "Await the sleep: await asyncio.sleep(1)"),
        ("import asyncio\n\nasync def main():\n    time.sleep(5)\n\nasyncio.run(main())",
         "Replace time.sleep with await asyncio.sleep to avoid blocking the loop"),
        ("def main():\n    await fetch()\n\nmain()",
         "Make main an async def so await is legal inside it"),
    ]
    for broken, fix in bugs:
        b.bug(L, "async-bugs", "What is wrong with this async code?", broken, fix,
              [d for _, d in bugs if d != fix],
              "Coroutines must be awaited, sleeps must be non-blocking, and "
              "await requires an async function.",
              "Look for the missing await.", 3)


# --------------------------------------------------------------------------
# Lesson 14: Type Hints & Protocols
# --------------------------------------------------------------------------
def lesson14(b: Bank) -> None:
    L = "python_l14"
    b.output(L, "types-runtime",
             "def add(a: int, b: int) -> int:\n    return a + b\n\n"
             "print(add('x', 'y'))",
             ["Error", "TypeError", "None"],
             "Annotations are not enforced at runtime; 'x' + 'y' happily concatenates. "
             "Static checkers like mypy catch this before running.",
             "Hints advise, not enforce.", 3)
    b.output(L, "types-annotations",
             "def greet(name: str) -> str:\n    return 'Hi ' + name\n\n"
             "print(greet.__annotations__)",
             ["{'name': 'str', 'return': 'str'}", "{}", "['str', 'str']"],
             "__annotations__ stores the hint objects keyed by parameter name.",
             "Hints are stored data.", 3)
    b.output(L, "types-protocol",
             "from typing import Protocol\n\nclass Renderable(Protocol):\n"
             "    def render(self) -> str: ...\n\n"
             "class Page:\n    def render(self):\n        return '<html>'\n\n"
             "def show(item: Renderable):\n    print(item.render())\n\nshow(Page())",
             ["Error", "None", "Renderable"],
             "Protocol uses structural typing: Page qualifies by having render(), "
             "without inheriting anything.",
             "Shape matters, not ancestry.", 3)
    b.facts(L, "types-facts", [
        ("In Python 3.10+, how do you annotate 'int or None'?",
         "int | None", ["int?", "nullable<int>", "int && None"],
         "PEP 604 added the | union syntax.",
         "Pipe means or.", 2),
        ("How do you annotate a list of strings (3.9+)?",
         "list[str]", ["list of str", "str[]", "List(str)"],
         "Built-in generics use square brackets: list[str].",
         "Bracket the element type.", 2),
        ("What does -> None mean on a function?",
         "It returns nothing meaningful",
         ["It returns the string 'None'", "It cannot return",
          "It raises an error"],
         "None annotates procedures with no useful return value.",
         "No return value.", 2),
        ("What is a Protocol used for?",
         "Structural typing: any object with the right methods qualifies",
         ["Network protocols", "Inheritance enforcement",
          "Runtime type checking"],
         "Protocols describe required shape without inheritance.",
         "Duck typing, formalized.", 3),
        ("What does Literal['red', 'green'] restrict a value to?",
         "Exactly one of those literal values",
         ["Any string", "Colors only at runtime", "A list of two strings"],
         "Literal narrows a type to specific values for checkers.",
         "Specific values only.", 3),
        ("What does Callable[[int], str] describe?",
         "A function taking an int and returning a str",
         ["A list of ints", "A class with int fields",
          "A dict mapping int to str"],
         "Callable[[args], return] annotates function values.",
         "Args in brackets, then return.", 3),
        ("What is a TypedDict?",
         "A dict shape with known keys and value types",
         ["A dict that checks types at runtime", "An ordered dict",
          "A dict subclass for databases"],
         "TypedDict documents expected keys for static checkers.",
         "Known keys, typed values.", 3),
        ("What does Final indicate?",
         "The name should not be reassigned or overridden",
         ["The last variable in a file", "A constant enforced at runtime",
          "A final class that cannot be subclassed at runtime"],
         "Final is a checker-level promise, not runtime enforcement.",
         "Checker-enforced only.", 3),
        ("Why add type hints to a large codebase?",
         "Checkers catch mismatches early and code documents itself",
         ["They make code run faster", "They replace tests",
          "Python requires them"],
         "Hints enable mypy/pyright analysis and clearer APIs.",
         "Early error detection.", 2),
        ("What does TypeVar enable?",
         "Generic functions/classes that preserve type relationships",
         ["Variables that change type", "Runtime type switching",
          "Dynamic imports"],
         "TypeVar links input and output types generically.",
         "Generic placeholders.", 3),
    ])
    b.truths(L, "types-tf", [
        ("Type hints change how fast Python code runs.", False,
         "Annotations have no runtime performance effect.",
         "Zero runtime cost.", 2),
        ("mypy checks types without running the program.", True,
         "Static analysis inspects annotations and code structure.",
         "Static, not runtime.", 2),
        ("dict[str, int] is valid annotation syntax in modern Python.", True,
         "Built-in generics work since Python 3.9.",
         "Bracket syntax.", 2),
        ("Optional[int] and int | None mean the same thing.", True,
         "Optional[X] is shorthand for X | None.",
         "Same union.", 3),
    ])
    bugs = [
        ("def total(nums: list[int]) -> int:\n    return sum(nums)\n\ntotal(['a', 'b'])",
         "Pass ints: the annotation promises list[int], not list[str]"),
        ("def find(user_id: int) -> str:\n    return None",
         "Annotate the return as str | None since None is returned"),
        ("class Sized(Protocol):\n    def __len__(self) -> str: ...",
         "__len__ must return int, not str"),
        ("def greet(name: str = 42) -> str:\n    return name",
         "The default 42 does not match the str annotation"),
    ]
    for broken, fix in bugs:
        b.bug(L, "types-bugs", "What type problem does a checker flag here?",
              broken, fix, [d for _, d in bugs if d != fix],
              "Annotations form a contract; values and returns must match it.",
              "Compare promise vs reality.", 3)


# --------------------------------------------------------------------------
# Lesson 15: Testing with Pytest
# --------------------------------------------------------------------------
def lesson15(b: Bank) -> None:
    L = "python_l15"
    b.facts(L, "pytest-facts", [
        ("How does pytest discover test files by default?",
         "Files named test_*.py or *_test.py",
         ["Any .py file", "Files in a tests folder only",
          "Files listed in setup.py"],
         "Default discovery matches test_*.py and *_test.py.",
         "Naming convention.", 2),
        ("How do you assert an exception is raised in pytest?",
         "with pytest.raises(ValueError): ...",
         ["assert raises(ValueError)", "try: ... except: pass",
          "pytest.expect_error(ValueError)"],
         "pytest.raises is a context manager checking the exception type.",
         "Context manager pattern.", 3),
        ("What does @pytest.mark.parametrize do?",
         "Runs one test function with many input/expected combinations",
         ["Runs tests in parallel", "Skips the test",
          "Generates random inputs"],
         "Parametrization turns cases into separate test items.",
         "Many cases, one function.", 3),
        ("What is a fixture in pytest?",
         "A reusable setup function injected into tests by parameter name",
         ["A fixed test data file", "A mock object",
          "A test that never changes"],
         "Fixtures provide setup/teardown and dependency injection.",
         "Injected by name.", 3),
        ("Which fixture gives a temporary directory path?",
         "tmp_path", ["temp_dir", "tmpdir_path", "sandbox"],
         "tmp_path is a pathlib.Path to a per-test temp directory.",
         "Built-in fixture name.", 3),
        ("How do you compare floats safely in pytest?",
         "assert result == pytest.approx(0.3)",
         ["assert result == 0.3", "assert round(result) == 0.3",
          "pytest.float_equal(result, 0.3)"],
         "approx tolerates floating-point rounding.",
         "Approximate equality.", 3),
        ("What does monkeypatch do?",
         "Temporarily replaces attributes/env vars, undoing after the test",
         ["Patches Python itself", "Mocks the network permanently",
          "Renames test functions"],
         "monkeypatch applies reversible changes for one test.",
         "Temporary patching.", 3),
        ("What does the capsys fixture capture?",
         "Printed stdout/stderr for assertions",
         ["System calls", "Keyboard input", "File writes"],
         "capsys.readouterr() returns captured output.",
         "Captured printing.", 3),
        ("What does @pytest.mark.skip do?",
         "Skips the test and reports it as skipped",
         ["Deletes the test", "Runs it last", "Marks it as failed"],
         "Skip is for tests that cannot run in this environment.",
         "Reported, not run.", 2),
        ("What does xfail mean?",
         "The test is expected to fail (known bug)",
         ["Extra-fast test", "The test file failed to load",
          "Cross-platform failure"],
         "xfail documents a known failure without breaking the suite.",
         "Expected failure.", 3),
        ("Where do shared fixtures for many test files live?",
         "conftest.py", ["fixtures.py", "setup.cfg", "pytest.ini only"],
         "conftest.py fixtures are auto-discovered for its directory tree.",
         "Shared configuration file.", 3),
        ("Why test edge cases like empty input and zero?",
         "Bugs cluster at boundaries",
         ["They run faster", "Coverage tools require it",
          "Pytest generates them automatically"],
         "Boundary values expose off-by-one and empty-state bugs.",
         "Edges break first.", 2),
    ])
    b.truths(L, "pytest-tf", [
        ("Pytest uses plain assert statements with rich failure output.", True,
         "Assertion rewriting shows the values involved in failures.",
         "Plain assert, smart report.", 2),
        ("A test function name must start with test_ to be discovered.", True,
         "Default python_functions pattern is test_*.",
         "Naming matters.", 2),
        ("Fixtures can depend on other fixtures.", True,
         "Pytest resolves the fixture dependency graph automatically.",
         "Fixtures compose.", 3),
        ("Good tests should depend on execution order.", False,
         "Tests must be independent and pass in any order.",
         "Isolation is key.", 2),
        ("Mocking everything makes tests more reliable.", False,
         "Over-mocking tests the mocks, not the real behaviour.",
         "Mock boundaries only.", 3),
    ])
    bugs = [
        ("def test_add():\n    assert 1 + 1 == 3",
         "Fix the expectation: 1 + 1 == 2"),
        ("def check_total():\n    assert total([1, 2]) == 3",
         "Rename to test_check_total so pytest discovers it"),
        ("def test_divide():\n    assert 0.1 + 0.2 == 0.3",
         "Use pytest.approx for the float comparison"),
        ("def test_user():\n    user = create_user()\n    assert user",
         "Assert something specific, e.g. user.name == expected"),
        ("@pytest.mark.parametrize('a,b', [(1, 2), (3, 4)])\n"
         "def test_sum(a, b, expected):\n    assert a + b == expected",
         "Add expected to the parametrize names and tuples"),
    ]
    for broken, fix in bugs:
        b.bug(L, "pytest-bugs", "What is wrong with this test?", broken, fix,
              [d for _, d in bugs if d != fix],
              "Tests must be discoverable, specific, and tolerant of float rounding.",
              "Check name, assertion, and parameters.", 3)
    for cases in [3, 5, 8]:
        b.mc(L, "pytest-count",
             f"A test is parametrized with {cases} cases and also uses a fixture "
             "parametrized with 2 values. How many test items run?",
             str(cases * 2), [str(cases + 2), str(cases), str(cases * 2 + 1)],
             "Parametrization multiplies: every case runs with every fixture value.",
             "Multiply the combinations.", 3)


# --------------------------------------------------------------------------
# Lesson 16: Generators, Caching & Performance
# --------------------------------------------------------------------------
def lesson16(b: Bank) -> None:
    L = "python_l16"
    for n in [3, 4, 5]:
        b.output(L, "gen-sequence",
                 f"def count(n):\n    for i in range(n):\n        yield i * i\n\n"
                 f"print(list(count({n})))",
                 [str([i * i for i in range(1, n + 1)]),
                  str([i * 2 for i in range(n)]), str(list(range(n)))],
                 "Each yield produces the next square lazily; list() collects them.",
                 "Yield one at a time.", 3)
        b.output(L, "gen-next",
                 f"gen = (x + 10 for x in range({n}))\nprint(next(gen), next(gen))",
                 ["10 11", "0 1", f"10 {10 + n}"],
                 "next() pulls values one by one from the generator expression.",
                 "Pull, pause, pull.", 3)
    b.output(L, "gen-exhausted",
             "gen = (x for x in [1])\nprint(next(gen))\n"
             "try:\n    next(gen)\nexcept StopIteration:\n    print('done')",
             ["1", "done", "1\ndone\nError"],
             "After the last value, next() raises StopIteration.",
             "Exhaustion signal.", 3)
    b.output(L, "gen-yield-from",
             "def chain():\n    yield from [1, 2]\n    yield from [3]\n\n"
             "print(list(chain()))",
             ["[1, 2]", "[[1, 2], [3]]", "[3, 2, 1]"],
             "yield from delegates to each iterable in sequence.",
             "Delegate iteration.", 3)
    b.output(L, "cache-hits",
             "from functools import lru_cache\n\ncalls = 0\n\n@lru_cache(maxsize=None)\n"
             "def square(n):\n    global calls\n    calls += 1\n    return n * n\n\n"
             "square(4)\nsquare(4)\nsquare(5)\nprint(calls)",
             num_options(2, 1, 3, -1),
             "The second square(4) is served from cache, so the body ran twice total.",
             "Cache hits skip the body.", 3)
    b.output(L, "cache-info",
             "from functools import lru_cache\n\n@lru_cache(maxsize=128)\n"
             "def f(n):\n    return n + 1\n\nf(1)\nf(1)\nf(2)\n"
             "info = f.cache_info()\nprint(info.hits, info.misses)",
             ["1 2", "2 1", "0 3"],
             "One repeated call is a hit; two first-time calls are misses.",
             "Hits vs misses.", 3)
    b.output(L, "itertools-islice",
             "from itertools import islice\nprint(list(islice(range(100), 3)))",
             ["[0, 1, 2, 3]", "[97, 98, 99]", "[0, 1, 2, 3, 4]"],
             "islice takes the first items of an iterable without building it all.",
             "Slice an iterator.", 3)
    b.output(L, "perf-join",
             "parts = ['a', 'b', 'c']\nprint('-'.join(parts))",
             ["abc", "a-b-c-", "-a-b-c"],
             "str.join builds the result in one pass, unlike repeated concatenation.",
             "Join is the fast path.", 2)
    b.facts(L, "perf-facts", [
        ("Why do generators save memory?",
         "They produce values lazily instead of storing them all",
         ["They compress data", "They run on the GPU",
          "They delete variables"],
         "Only the current state is kept, not the whole sequence.",
         "Lazy production.", 3),
        ("What does @lru_cache(maxsize=128) do when full?",
         "Evicts the least recently used entries",
         ["Raises an error", "Clears everything", "Grows without limit"],
         "LRU eviction keeps the most useful recent results.",
         "Least recently used goes.", 3),
        ("Which is faster for repeated membership tests on 1M items?",
         "A set (O(1) average)", ["A list (O(n))", "A tuple (O(n))",
                                    "They are equal"],
         "Hash lookup beats linear scanning at scale.",
         "Hashing wins.", 3),
        ("What should you do before optimizing code?",
         "Profile to find the actual bottleneck",
         ["Rewrite everything", "Add caching everywhere",
          "Buy a faster machine"],
         "Measure first; intuition about hotspots is often wrong.",
         "Profile, then fix.", 3),
        ("Why is ''.join(parts) preferred over += in a loop?",
         "It avoids creating many intermediate strings",
         ["It sorts the parts", "It uses less syntax",
          "Concatenation is deprecated"],
         "Repeated += can be O(n^2); join is linear.",
         "One allocation.", 3),
        ("What does a generator function return when called?",
         "A generator object; the body has not run yet",
         ["The first yielded value", "A list of all values", "None"],
         "Execution starts on the first next() call.",
         "Lazy from the start.", 3),
        ("When is caching a bad idea?",
         "When results change or inputs are unhashable/huge",
         ["For pure functions", "For repeated calls",
          "For expensive computations"],
         "Stale or unbounded caches cause bugs and memory growth.",
         "Freshness matters.", 3),
        ("Which module profiles function call time?",
         "cProfile", ["timeit only", "traceback", "gc"],
         "cProfile reports per-function call counts and time.",
         "Built-in profiler.", 3),
    ])
    b.truths(L, "perf-tf", [
        ("A generator can be iterated more than once.", False,
         "Generators are exhausted after one pass; recreate to re-iterate.",
         "One pass only.", 3),
        ("lru_cache requires hashable arguments.", True,
         "Arguments form the cache key, so lists cannot be passed.",
         "Keys must hash.", 3),
        ("Premature optimization can hurt readability for no gain.", True,
         "Optimize measured hotspots, not guesses.",
         "Measure first.", 2),
        ("yield pauses the function and preserves its local state.", True,
         "Locals survive between yields until the next request.",
         "State is frozen.", 3),
    ])


# --------------------------------------------------------------------------
# Supplemental families: deepen every lesson pool beyond its target so the
# round-robin selection can keep variety instead of scraping the bottom.
# --------------------------------------------------------------------------
def lesson2_extra(b: Bank) -> None:
    L = "python_l2"
    for x in [6, 11, 14]:
        b.output(L, "var-modulo", f"total = {x}\nprint(total % 4, total // 4)",
                 [f"{x % 4 + 1} {x // 4}", f"{x // 4} {x % 4}", f"{x} 4"],
                 "// gives the quotient and % the remainder when dividing by 4.",
                 "Quotient first, remainder second.", 2)
        b.output(L, "var-fstring",
                 f"score = {x}\nprint(f'Score: {{score}} pts')",
                 [f"Score: {{score}} pts", f"Score {x} pts", "Score: score pts"],
                 "The f-string substitutes the value of score.",
                 "Braces hold the expression.", 1)


def lesson3_extra(b: Bank) -> None:
    L = "python_l3"
    for text in ["  padded  ", "MiXeD", "hello world"]:
        b.output(L, "str-clean",
                 f"text = {text!r}\nprint(text.strip().title())",
                 [text.strip(), text.title(), text.upper()],
                 "strip() removes surrounding spaces; title() capitalizes each word.",
                 "Clean, then capitalize.", 2)
        b.output(L, "str-find",
                 f"text = {text!r}\nprint(text.find('l'), 'z' in text)",
                 [f"{text.find('l') + 1} False", "-1 False",
                  f"{text.find('l')} True"],
                 "find() returns the first index or -1; in tests membership.",
                 "Search, then membership.", 3)


def lesson4_extra(b: Bank) -> None:
    L = "python_l4"
    for temp in [-5, 0, 15, 28, 35]:
        code = (f"temp = {temp}\n"
                "if temp < 0:\n    label = 'freezing'\n"
                "elif temp < 20:\n    label = 'cool'\n"
                "elif temp < 30:\n    label = 'warm'\n"
                "else:\n    label = 'hot'\nprint(label)")
        b.output(L, "if-temp", code, ["freezing", "cool", "warm", "hot"],
                 "The first matching temperature band wins.",
                 "Check bands in order.", 2)
    for amount in [40, 75, 120, 250]:
        code = (f"total = {amount}\n"
                "discount = 0.2 if total >= 200 else 0.1 if total >= 100 else 0\n"
                "print(total - total * discount)")
        b.output(L, "if-discount", code,
                 [str(amount), str(amount * 0.9), str(amount * 0.8)],
                 "Nested conditional expressions pick the discount tier by total.",
                 "Highest tier first.", 3)
    for x, y in [(3, 9), (12, 4), (7, 7), (-2, -5)]:
        b.output(L, "if-max",
                 f"a, b_ = {x}, {y}\nprint(a if a >= b_ else b_)",
                 num_options(max(x, y), min(x, y) - max(x, y), 1, -1),
                 "The conditional expression returns the larger value.",
                 "Compare, then pick.", 2)
        b.output(L, "if-sign",
                 f"x = {x - y}\nprint('pos' if x > 0 else 'neg' if x < 0 else 'zero')",
                 ["pos", "neg", "zero"],
                 "Chained conditional expressions classify the sign.",
                 "Positive, negative, or zero.", 2)
    for year in [2024, 2023, 2000, 1900]:
        leap = year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)
        b.output(L, "if-leap",
                 f"year = {year}\nprint(year % 400 == 0 or "
                 "(year % 4 == 0 and year % 100 != 0))",
                 [str(not leap), "None", "Error"],
                 "Leap years are divisible by 400, or by 4 but not by 100.",
                 "Century rule matters.", 3)
    b.facts(L, "if-extra-facts", [
        ("What does match/case (Python 3.10+) match on?",
         "Structural patterns of values",
         ["Only integers", "Regular expressions", "Exception types"],
         "match performs structural pattern matching, beyond simple equality.",
         "Patterns, not just values.", 3),
        ("In if a and b:, when is b evaluated?",
         "Only if a is truthy (short-circuit)",
         ["Always", "Only if a is falsy", "Never"],
         "and short-circuits: a falsy left side decides the result.",
         "Short-circuit evaluation.", 3),
    ])


def lesson5_extra(b: Bank) -> None:
    L = "python_l5"
    for n in [4, 5, 6, 7]:
        b.output(L, "loop-sum-squares",
                 f"total = 0\nfor i in range(1, {n + 1}):\n    total += i * i\nprint(total)",
                 num_options(sum(i * i for i in range(1, n + 1)), n * n, 1, -n),
                 "The accumulator adds each square from 1 upward.",
                 "Accumulate squares.", 2)
        b.output(L, "loop-factorial",
                 f"result = 1\nfor i in range(2, {n + 1}):\n    result *= i\nprint(result)",
                 num_options(__import__('math').factorial(n), n * (n - 1), 1, -n),
                 "Multiplying 2..n builds the factorial.",
                 "Running product.", 2)
        b.output(L, "loop-countdown",
                 f"values = []\nn = {n}\nwhile n > 0:\n    values.append(n)\n    n -= 2\nprint(values)",
                 [str(list(range(n, 0, -1))), str(list(range(n, 0, -2))[::-1]),
                  str([n])],
                 "The while loop appends n, then decreases it by 2 each pass.",
                 "Step down by two.", 3)
    for word in ["banana", "education", "programming"]:
        vowels = sum(1 for ch in word if ch in "aeiou")
        b.output(L, "loop-vowels",
                 f"word = {word!r}\ncount = 0\nfor ch in word:\n"
                 "    if ch in 'aeiou':\n        count += 1\nprint(count)",
                 num_options(vowels, 1, -1, 2),
                 "The loop counts characters that are vowels.",
                 "Test each character.", 2)
        b.output(L, "loop-string-build",
                 f"result = ''\nfor ch in {word[:4]!r}:\n    result = ch + result\nprint(result)",
                 [word[:4], word[:4][::-1].upper(), word[1:5]],
                 "Prepending each character reverses the string.",
                 "New char goes first.", 3)
    for items in [["x", "y", "z"], ["one", "two"]]:
        b.output(L, "loop-enumerate-start",
                 f"for i, item in enumerate({items!r}, start=1):\n    print(i, item)",
                 ["\n".join(f"{i} {v}" for i, v in enumerate(items)),
                  "\n".join(items),
                  "\n".join(f"{v} {i + 1}" for i, v in enumerate(items))],
                 "enumerate(start=1) numbers items from 1, handy for display.",
                 "Start offset applies.", 2)
    b.output(L, "loop-search-else",
             "for n in [3, 7, 9]:\n    if n == 7:\n        print('found')\n"
             "        break\nelse:\n    print('missing')",
             ["missing", "found\nmissing", "7"],
             "break skips the loop else, so only 'found' prints.",
             "Break suppresses else.", 3)
    b.output(L, "loop-zip-sum",
             "totals = [a + b for a, b in zip([1, 2, 3], [10, 20, 30])]\nprint(totals)",
             ["[11, 22, 33, 44]", "[1, 2, 3, 10, 20, 30]", "[30, 40, 50]"],
             "zip pairs corresponding items; each pair is summed.",
             "Pairwise addition.", 3)
    b.facts(L, "loop-extra-facts", [
        ("What does for i in range(10, 0, -3) produce first?",
         "10", ["0", "7", "13"],
         "Negative step counts down from the start value.",
         "Start is included.", 2),
        ("How do you avoid an infinite while loop?",
         "Ensure the condition eventually becomes false",
         ["Add a semicolon", "Use range instead always",
          "Python stops it automatically"],
         "Something in the body must move toward termination.",
         "Progress toward false.", 2),
    ])


def lesson6_extra(b: Bank) -> None:
    L = "python_l6"
    for w, h in [(3, 4), (5, 6), (7, 2), (9, 9)]:
        b.output(L, "func-area",
                 f"def rectangle(w, h):\n    return w * h, 2 * (w + h)\n\n"
                 f"area, perimeter = rectangle({w}, {h})\nprint(area, perimeter)",
                 [f"{w * h} {w + h}", f"{2 * (w + h)} {w * h}",
                  f"{w * h} {2 * w + h}"],
                 "Returning a tuple lets the caller unpack area and perimeter.",
                 "Two values, unpacked.", 3)
        b.output(L, "func-clamp",
                 f"def clamp(value, low=0, high=10):\n"
                 "    return max(low, min(value, high))\n\n"
                 f"print(clamp({w * h}))",
                 num_options(min(w * h, 10), w * h, 1, -1),
                 "clamp limits the value to the [low, high] range.",
                 "Cap at the maximum.", 3)
    for n in [6, 7, 10]:
        b.output(L, "func-apply-twice",
                 f"def twice(fn, value):\n    return fn(fn(value))\n\n"
                 f"print(twice(lambda x: x + 3, {n}))",
                 num_options(n + 6, n + 3, n * 2, 1),
                 "The function is applied, then applied again to its result.",
                 "Compose with itself.", 3)
        b.output(L, "func-filter",
                 f"print(list(filter(lambda x: x % 2 == 0, range({n + 4}))))",
                 [str([x for x in range(n + 4) if x % 2]),
                  str(list(range(n + 4))), str([x for x in range(n + 4) if x % 3 == 0])],
                 "filter keeps items where the predicate returns True.",
                 "Keep the evens.", 3)
    b.output(L, "func-closure",
             "def make_counter():\n    count = 0\n    def inc():\n"
             "        nonlocal count\n        count += 1\n        return count\n"
             "    return inc\n\ncounter = make_counter()\ncounter()\nprint(counter())",
             num_options(2, 1, 3, -1),
             "The closure remembers count between calls via nonlocal.",
             "Captured variable persists.", 3)
    b.output(L, "func-decorator",
             "def shout(fn):\n    def wrapper(name):\n"
             "        return fn(name).upper()\n    return wrapper\n\n"
             "@shout\ndef greet(name):\n    return 'hi ' + name\n\nprint(greet('sara'))",
             ["hi sara", "HI", "greet"],
             "The decorator wraps greet and uppercases its result.",
             "Wrapper transforms output.", 3)
    b.output(L, "func-recursion-sum",
             "def total(n):\n    return 0 if n == 0 else n + total(n - 1)\n\n"
             "print(total(5))",
             num_options(15, 10, 25, -5),
             "Recursive sum: 5+4+3+2+1+0 = 15.",
             "Unwind the calls.", 3)
    b.facts(L, "func-extra-facts", [
        ("What does functools.partial do?",
         "Creates a new function with some arguments pre-filled",
         ["Runs a function partially", "Splits a function in two",
          "Caches function results"],
         "partial binds leading arguments for later calls.",
         "Pre-fill arguments.", 3),
        ("What is a pure function?",
         "Same inputs always give same output, with no side effects",
         ["A function with no arguments", "A function written in one line",
          "A function that only prints"],
         "Purity makes functions predictable and easy to test/cache.",
         "No side effects.", 3),
    ])


def lesson7_extra(b: Bank) -> None:
    L = "python_l7"
    lists = [[4, 8, 15, 16], [2, 4, 6, 8, 10], [9, 3, 7]]
    for items in lists:
        b.output(L, "list-assign",
                 f"nums = {items!r}\nnums[1] = 99\nprint(nums)",
                 [str(items), str([99] + items[1:]), str(items + [99])],
                 "Index assignment replaces the item at that position.",
                 "Replace, not insert.", 1)
        b.output(L, "list-remove",
                 f"nums = {items!r}\nnums.remove({items[1]})\nprint(nums)",
                 [str(items[1:]), str(items), str(items[:-1])],
                 "remove(value) deletes the first matching value.",
                 "By value, not index.", 2)
        b.output(L, "list-concat",
                 f"print({items!r} + [0])",
                 [str(items), str([0] + items), str(items + [0, 0])],
                 "List + list creates a new combined list.",
                 "Concatenation copies.", 1)
        b.output(L, "list-membership",
                 f"print({items[0]} in {items!r}, 100 in {items!r})",
                 ["True True", "False True", "False False"],
                 "in scans for the value; 100 is absent.",
                 "Membership scan.", 1)
    b.output(L, "list-rotate",
             "nums = [1, 2, 3, 4]\nprint(nums[1:] + nums[:1])",
             ["[4, 1, 2, 3]", "[2, 3, 4]", "[1, 2, 3, 4]"],
             "Slicing and concatenating rotates the list left by one.",
             "Head moves to tail.", 3)
    b.output(L, "list-sort-desc",
             "nums = [3, 1, 4]\nnums.sort(reverse=True)\nprint(nums)",
             ["[1, 3, 4]", "[3, 1, 4]", "[4, 3]"],
             "reverse=True sorts descending in place.",
             "Largest first.", 2)
    b.output(L, "list-clear",
             "nums = [1, 2]\nnums.clear()\nprint(nums, len(nums))",
             ["None 0", "[1, 2] 2", "[] 2"],
             "clear() empties the list in place.",
             "Empty but same object.", 2)
    b.facts(L, "list-extra-facts", [
        ("What is the complexity of inserting at index 0 of a list?",
         "O(n): all items shift", ["O(1)", "O(log n)", "O(n log n)"],
         "Shifting every element makes front-insertion linear; use deque.",
         "Everything moves.", 3),
        ("Which method finds an item's position or raises ValueError?",
         "index()", ["find()", "search()", "position()"],
         "list.index(value) returns the first matching position.",
         "Lists have index, strings have find.", 2),
    ])


def lesson8_extra(b: Bank) -> None:
    L = "python_l8"
    for pairs in [(["a", "b"], [1, 2]), (["x", "y", "z"], [7, 8, 9])]:
        keys, vals = pairs
        b.output(L, "dict-from-zip",
                 f"print(dict(zip({keys!r}, {vals!r})))",
                 [str(dict(zip(vals, keys))), str(list(zip(keys, vals))),
                  str({k: v + 1 for k, v in zip(keys, vals)})],
                 "dict(zip(keys, values)) pairs them into a dictionary.",
                 "Zip, then convert.", 3)
    for word in ["hello", "banana", "python"]:
        from collections import Counter
        counts = dict(Counter(word))
        b.output(L, "dict-count-manual",
                 f"counts = {{}}\nfor ch in {word!r}:\n"
                 "    counts[ch] = counts.get(ch, 0) + 1\nprint(counts)",
                 [str({k: v + 1 for k, v in counts.items()}),
                  str(sorted(set(word))), str(len(word))],
                 "get(ch, 0) + 1 increments each character's tally.",
                 "Default zero, then add.", 3)
    b.output(L, "dict-nested",
             "config = {'db': {'host': 'localhost', 'port': 5432}}\n"
             "print(config['db']['port'])",
             num_options(5432, 1, -2, 10),
             "Nested dicts are accessed by chaining keys.",
             "Drill down level by level.", 2)
    b.output(L, "set-symmetric",
             "print(sorted({1, 2, 3} ^ {3, 4}))",
             ["[1, 2, 4]", "[3]", "[1, 2, 3, 4]"],
             "Symmetric difference keeps values in exactly one set.",
             "Exclusive or for sets.", 3)
    b.output(L, "set-subset",
             "print({1, 2} <= {1, 2, 3}, {1, 4} <= {1, 2, 3})",
             ["True True", "False True", "False False"],
             "<= tests whether the left set is a subset of the right.",
             "All elements contained?", 3)
    b.output(L, "set-discard",
             "tags = {'a', 'b'}\ntags.discard('z')\nprint(sorted(tags))",
             ["KeyError", "['a']", "['a', 'b', 'z']"],
             "discard ignores missing values, unlike remove which raises.",
             "Safe removal.", 3)
    b.output(L, "dict-setdefault",
             "groups = {}\ngroups.setdefault('a', []).append(1)\n"
             "groups.setdefault('a', []).append(2)\nprint(groups)",
             ["{'a': [2]}", "{'a': [1]}", "{}"],
             "setdefault creates the list once, then appends to it.",
             "Create if missing.", 3)
    b.facts(L, "dict-extra-facts", [
        ("What does dict.setdefault(key, default) return?",
         "The existing value, or the default it just inserted",
         ["Always the default", "None", "True or False"],
         "It returns the value now stored under the key.",
         "Get-or-create.", 3),
        ("Why must set elements be hashable?",
         "Sets locate elements by their hash value",
         ["To keep them sorted", "To save memory", "Sets require strings"],
         "Hashing enables O(1) membership; mutable items cannot be hashed.",
         "Hash-based storage.", 3),
    ])


def lesson9_extra(b: Bank) -> None:
    L = "python_l9"
    for n in [6, 8, 10, 12]:
        b.output(L, "comp-cubes-filter",
                 f"print([x ** 3 for x in range({n}) if x % 2 == 1])",
                 [str([x ** 3 for x in range(n) if x % 2 == 0]),
                  str([x ** 2 for x in range(n) if x % 2 == 1]),
                  str([x for x in range(n) if x % 2 == 1])],
                 "Odd numbers are kept, then cubed.",
                 "Filter odds, cube them.", 3)
        b.output(L, "comp-dict-squares",
                 f"print({{x: x * x for x in range(1, {n // 2 + 1})}})",
                 [str({x: x * 2 for x in range(1, n // 2 + 1)}),
                  str([x * x for x in range(1, n // 2 + 1)]),
                  str({x * x: x for x in range(1, n // 2 + 1)})],
                 "A dict comprehension maps each number to its square.",
                 "Number to square.", 3)
        b.output(L, "comp-any-all",
                 f"nums = list(range({n}))\nprint(any(x > {n - 2} for x in nums), "
                 f"all(x < {n} for x in nums))",
                 ["True False", "False True", "False False"],
                 "any() needs one match; all() needs every item to pass.",
                 "One vs everyone.", 3)
    for text in ["programming", "developer", "sanadlingo"]:
        b.output(L, "comp-vowels",
                 f"print(''.join(ch for ch in {text!r} if ch in 'aeiou'))",
                 [''.join(ch for ch in text if ch not in 'aeiou'),
                  text, ''.join(sorted(set(text)))],
                 "The generator keeps vowels; join reassembles them.",
                 "Keep vowels only.", 3)
        b.output(L, "comp-char-counts",
                 f"text = {text!r}\nprint({{ch: text.count(ch) for ch in sorted(set(text))}})",
                 [str({ch: text.count(ch) + 1 for ch in sorted(set(text))}),
                  str(sorted(set(text))), str(len(text))],
                 "Each distinct character maps to its frequency.",
                 "Character frequencies.", 3)
    b.output(L, "comp-transpose",
             "matrix = [[1, 2], [3, 4]]\n"
             "print([[row[i] for row in matrix] for i in range(2)])",
             ["[[1, 2], [3, 4]]", "[[4, 3], [2, 1]]", "[1, 3, 2, 4]"],
             "Transposing swaps rows and columns.",
             "Column i becomes row i.", 3)
    b.output(L, "comp-grades",
             "scores = [95, 72, 58]\n"
             "print(['pass' if s >= 60 else 'fail' for s in scores])",
             ["['pass', 'pass', 'pass']", "['fail', 'pass', 'pass']",
              "[95, 72]"],
             "Each score is labelled by the 60-point threshold.",
             "Label each score.", 2)
    b.facts(L, "comp-extra-facts", [
        ("What does {x for x in range(5)} create?",
         "A set of 0..4", ["A dict", "A list", "A generator"],
         "Braces with a single expression form a set comprehension.",
         "No colon, so set.", 2),
        ("Why prefer sum(x*x for x in nums) over sum([x*x for x in nums])?",
         "The generator avoids building an intermediate list",
         ["It is always faster for tiny inputs", "Lists cannot hold squares",
          "sum requires a generator"],
         "Lazy evaluation saves memory on large inputs.",
         "Stream, do not store.", 3),
    ])


def lesson10_extra(b: Bank) -> None:
    L = "python_l10"
    rows_list = [[("b", 2), ("a", 2), ("c", 1)], [("x", 5), ("y", 3), ("z", 5)]]
    for rows in rows_list:
        b.output(L, "sort-multi-key",
                 f"rows = {rows!r}\nprint(sorted(rows, key=lambda r: (r[1], r[0])))",
                 [str(sorted(rows)), str(sorted(rows, key=lambda r: r[1])),
                  str(rows)],
                 "A tuple key sorts by the second field, then alphabetically.",
                 "Primary, then tie-breaker.", 3)
    for nums, target in [([1, 3, 5, 7, 9], 7), ([2, 4, 6, 8], 5),
                         ([10, 20, 30], 10)]:
        b.output(L, "algo-binary-search",
                 "import bisect\n"
                 f"nums = {nums!r}\ni = bisect.bisect_left(nums, {target})\n"
                 "print(i, i < len(nums) and nums[i] == " + str(target) + ")",
                 [f"{nums.index(target) if target in nums else -1} "
                  f"{target in nums}", "0 True", f"{len(nums)} False"],
                 "bisect_left finds the insertion point; check it holds the target.",
                 "Insertion point plus check.", 3)
    for word in ["listen", "triangle", "dormitory"]:
        other = {"listen": "silent", "triangle": "integral",
                 "dormitory": "dirtyroom"}[word]
        b.output(L, "algo-anagram",
                 f"print(sorted({word!r}) == sorted({other!r}))",
                 ["False", "None", "Error"],
                 "Anagrams contain the same letters, so sorted forms match.",
                 "Same letters, sorted equal.", 3)
    b.output(L, "algo-bubble-pass",
             "nums = [5, 2, 4, 1]\nfor i in range(len(nums) - 1):\n"
             "    if nums[i] > nums[i + 1]:\n        nums[i], nums[i + 1] = nums[i + 1], nums[i]\n"
             "print(nums)",
             ["[1, 2, 4, 5]", "[2, 4, 1, 5]", "[5, 4, 2, 1]"],
             "One bubble pass swaps adjacent out-of-order pairs, moving 5 to the end.",
             "Largest bubbles right.", 3)
    b.output(L, "algo-heap",
             "import heapq\nnums = [5, 1, 4, 2]\nheapq.heapify(nums)\n"
             "print(heapq.heappop(nums), heapq.heappop(nums))",
             ["5 4", "1 4", "2 1"],
             "A heap pops the smallest item first.",
             "Min-heap order.", 3)
    b.output(L, "algo-slice-assign",
             "nums = [1, 2, 3, 4]\nnums[1:3] = [9]\nprint(nums)",
             ["[1, 9, 9, 4]", "[1, 2, 9, 4]", "[9, 3, 4]"],
             "Slice assignment replaces the slice, changing the length.",
             "Replace a range.", 3)
    b.facts(L, "algo-extra-facts", [
        ("What does bisect.insort do?",
         "Inserts into a sorted list keeping it sorted",
         ["Sorts a list in place", "Searches unsorted data",
          "Removes duplicates"],
         "insort finds the position with bisect and inserts there.",
         "Insert in order.", 3),
        ("Average complexity of looking up a dict key vs scanning a list?",
         "O(1) vs O(n)", ["O(n) vs O(1)", "Both O(log n)", "Both O(n)"],
         "Hashing jumps to the bucket; scanning checks each item.",
         "Hash vs scan.", 3),
    ])


def lesson11_extra(b: Bank) -> None:
    L = "python_l11"
    for balance, amount in [(100, 30), (50, 80), (200, 45)]:
        b.output(L, "class-account",
                 "class Account:\n    def __init__(self, balance):\n"
                 "        self.balance = balance\n"
                 "    def withdraw(self, amount):\n"
                 "        if amount > self.balance:\n            return 'insufficient'\n"
                 "        self.balance -= amount\n        return self.balance\n\n"
                 f"print(Account({balance}).withdraw({amount}))",
                 [str(balance - amount), "insufficient", str(balance)],
                 "withdraw checks funds before deducting.",
                 "Guard, then deduct.", 3)
        b.output(L, "class-rectangle",
                 "class Rectangle:\n    def __init__(self, w, h):\n"
                 "        self.w, self.h = w, h\n"
                 "    @property\n    def area(self):\n        return self.w * self.h\n\n"
                 f"print(Rectangle({balance // 10}, {amount // 10}).area)",
                 num_options((balance // 10) * (amount // 10), balance, amount, 1),
                 "The area property multiplies width by height.",
                 "Width times height.", 2)
    b.output(L, "class-classmethod",
             "class User:\n    def __init__(self, name):\n        self.name = name\n"
             "    @classmethod\n    def guest(cls):\n        return cls('guest')\n\n"
             "print(User.guest().name)",
             ["User", "None", "Error"],
             "A classmethod alternative constructor builds an instance via cls.",
             "Factory on the class.", 3)
    b.output(L, "class-staticmethod",
             "class Math:\n    @staticmethod\n    def double(n):\n        return n * 2\n\n"
             "print(Math.double(21))",
             num_options(42, 21, 2, -1),
             "staticmethod needs neither instance nor class state.",
             "Plain function in a class.", 3)
    b.output(L, "class-eq",
             "class Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n"
             "    def __eq__(self, other):\n"
             "        return (self.x, self.y) == (other.x, other.y)\n\n"
             "print(Point(1, 2) == Point(1, 2))",
             ["False", "Error", "None"],
             "__eq__ defines value equality instead of identity comparison.",
             "Compare fields.", 3)
    b.output(L, "class-add",
             "class Vec:\n    def __init__(self, x):\n        self.x = x\n"
             "    def __add__(self, other):\n        return Vec(self.x + other.x)\n\n"
             "print((Vec(3) + Vec(4)).x)",
             num_options(7, 12, 1, -1),
             "__add__ overloads the + operator for the class.",
             "Operator overloading.", 3)
    b.output(L, "dataclass-field",
             "from dataclasses import dataclass, field\n\n@dataclass\nclass Team:\n"
             "    members: list = field(default_factory=list)\n\n"
             "a, b_ = Team(), Team()\na.members.append('Sara')\nprint(b_.members)",
             ["['Sara']", "None", "Error"],
             "default_factory gives each instance its own list.",
             "Fresh list per instance.", 3)
    b.output(L, "class-abc",
             "from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n"
             "    @abstractmethod\n    def area(self): ...\n\n"
             "class Square(Shape):\n    def area(self):\n        return 9\n\n"
             "print(Square().area())",
             ["Error", "None", "Shape"],
             "Subclasses must implement abstract methods before instantiation.",
             "Contract enforced.", 3)
    b.output(L, "class-iterator",
             "class Countdown:\n    def __init__(self, n):\n        self.n = n\n"
             "    def __iter__(self):\n        return self\n"
             "    def __next__(self):\n        if self.n == 0:\n"
             "            raise StopIteration\n        self.n -= 1\n"
             "        return self.n + 1\n\nprint(list(Countdown(3)))",
             ["[0, 1, 2]", "[3, 2]", "[1, 2, 3]"],
             "__iter__/__next__ make the class usable in loops and list().",
             "Iterator protocol.", 3)
    b.facts(L, "class-extra-facts", [
        ("What does super().__init__() do in a subclass?",
         "Runs the parent class initializer",
         ["Creates a new object", "Deletes the parent", "Copies attributes"],
         "It ensures parent setup happens before subclass setup.",
         "Parent setup first.", 3),
        ("What is the MRO?",
         "The order Python searches classes for a method",
         ["A memory layout", "A type checker", "A module loader"],
         "Method Resolution Order matters with multiple inheritance.",
         "Search order.", 3),
        ("Why define __repr__ as well as __str__?",
         "__repr__ is the unambiguous developer representation",
         ["They are interchangeable", "__repr__ is for end users",
          "print() requires both"],
         "repr aims to recreate the object; str aims to read nicely.",
         "Developer vs user view.", 3),
    ])


def lesson12_extra(b: Bank) -> None:
    L = "python_l12"
    scenarios = [
        ("nums = [1, 2]\nprint(nums[5])", "IndexError"),
        ("d = {}\nprint(d['x'])", "KeyError"),
        ("print('a' + 1)", "TypeError"),
        ("x = None\nprint(x.upper())", "AttributeError"),
        ("print(undefined_name)", "NameError"),
        ("print(1 / 0)", "ZeroDivisionError"),
    ]
    for code, exc in scenarios:
        wrapped = ("try:\n    " + code.replace("\n", "\n    ") +
                   f"\nexcept {exc}:\n    print('caught {exc}')")
        others = [e for _, e in scenarios if e != exc][:3]
        b.output(L, "exc-types", wrapped,
                 [f"caught {o}" for o in others],
                 f"This failure raises {exc}, which the handler catches.",
                 "Name the failure precisely.", 3)
    b.output(L, "module-re",
             "import re\nprint(re.findall(r'\\d+', 'a12 b3 c456'))",
             ["['12', '3']", "[12, 3, 456]", "['a', 'b', 'c']"],
             "findall returns every run of digits as strings.",
             "Pattern matching.", 3)
    b.output(L, "module-statistics",
             "import statistics\nprint(statistics.mean([2, 4, 6]), "
             "statistics.median([1, 3, 9]))",
             ["4 3", "4.0 9", "6 3"],
             "mean averages; median is the middle value.",
             "Average vs middle.", 3)
    b.output(L, "module-pathlib",
             "from pathlib import PurePath\np = PurePath('data/report.csv')\n"
             "print(p.suffix, p.stem)",
             [".csv report", "csv .report", "data report"],
             "PurePath parses suffix (extension) and stem (name without it).",
             "Path parts.", 3)
    b.output(L, "module-random-seed",
             "import random\nrandom.seed(42)\nprint(random.randint(1, 100))",
             ["42", "1", "100"],
             "Seeding makes random output reproducible; the value is deterministic.",
             "Seed fixes the sequence.", 3)
    b.output(L, "ctx-suppress",
             "from contextlib import suppress\nwith suppress(ValueError):\n"
             "    int('abc')\nprint('continued')",
             ["Error", "ValueError", "Nothing is printed"],
             "suppress swallows the listed exception and execution continues.",
             "Ignore this failure.", 3)
    b.facts(L, "exc-extra-facts", [
        ("What does raise ... from err do?",
         "Chains exceptions, showing the original cause",
         ["Suppresses the error", "Retries the code", "Logs the error"],
         "Explicit chaining preserves context in tracebacks.",
         "Cause and effect.", 3),
        ("Where does Python look for modules to import?",
         "sys.path directories in order",
         ["Only the current file", "The internet", "The home directory only"],
         "sys.path lists search locations; earlier entries win.",
         "Search path order.", 3),
        ("What is a package in Python?",
         "A directory of modules, usually with __init__.py",
         ["A zip file", "A single function", "An installed app"],
         "Packages group related modules under one namespace.",
         "Folder of modules.", 2),
    ])


def lesson13_extra(b: Bank) -> None:
    L = "python_l13"
    b.output(L, "async-queue",
             "import asyncio\n\nasync def main():\n"
             "    queue = asyncio.Queue()\n    await queue.put('job')\n"
             "    print(await queue.get())\n\nasyncio.run(main())",
             ["None", "Queue", "Error"],
             "asyncio.Queue passes items between producer and consumer coroutines.",
             "Producer-consumer channel.", 3)
    b.output(L, "async-event",
             "import asyncio\n\nasync def main():\n"
             "    event = asyncio.Event()\n    event.set()\n"
             "    await event.wait()\n    print('go')\n\nasyncio.run(main())",
             ["Nothing is printed", "Error", "wait"],
             "A set Event lets waiters proceed immediately.",
             "Signal flag.", 3)
    b.output(L, "async-wait-for",
             "import asyncio\n\nasync def slow():\n"
             "    await asyncio.sleep(10)\n    return 'late'\n\n"
             "async def main():\n    try:\n"
             "        await asyncio.wait_for(slow(), timeout=0.01)\n"
             "    except asyncio.TimeoutError:\n        print('timeout')\n\n"
             "asyncio.run(main())",
             ["late", "Error", "Nothing is printed"],
             "wait_for cancels the coroutine when the timeout expires.",
             "Deadline enforcement.", 3)
    b.facts(L, "async-extra-facts", [
        ("What does asyncio.TaskGroup (3.11+) provide?",
         "Structured concurrency: child tasks finish or cancel together",
         ["Thread pooling", "Faster sleeps", "Automatic retries"],
         "TaskGroup scopes tasks so none outlive the block unnoticed.",
         "Structured scope.", 3),
        ("What is an async generator?",
         "An async def function using yield, consumed with async for",
         ["A generator of threads", "A faster list", "A coroutine factory"],
         "Async generators stream values with await points between items.",
         "Yield plus await.", 3),
        ("What does async with manage?",
         "Async context managers with awaitable enter/exit",
         ["Threads", "Files only", "Locks only"],
         "Resources like connections need async setup/teardown.",
         "Awaitable cleanup.", 3),
        ("Why avoid creating tasks without keeping references?",
         "They may be garbage-collected mid-flight",
         ["They run twice", "They block the loop", "They raise immediately"],
         "Keep strong references or use TaskGroup to own tasks.",
         "Own your tasks.", 3),
        ("What does loop.run_in_executor do?",
         "Runs blocking work in a thread/process pool",
         ["Runs the loop twice", "Executes JavaScript",
          "Cancels pending tasks"],
         "Executors keep blocking calls off the event loop thread.",
         "Offload blocking work.", 3),
        ("How do you limit parallel downloads to 5 at a time?",
         "Guard each download with asyncio.Semaphore(5)",
         ["Create 5 event loops", "Sleep between downloads",
          "Use gather with 5 items"],
         "A semaphore caps concurrent holders.",
         "Concurrency cap.", 3),
        ("What happens when a task awaiting sleep is cancelled?",
         "CancelledError is raised inside it for cleanup",
         ["The whole program exits", "Sleep finishes instantly",
          "Other tasks cancel too"],
         "Cancellation is delivered at the await point.",
         "Cooperative stop.", 3),
        ("Which is true about threads vs asyncio?",
         "Threads suit blocking libraries; asyncio suits many I/O waits",
         ["Asyncio always beats threads", "Threads share no memory",
          "Asyncio uses multiple cores"],
         "Choose based on the workload and libraries involved.",
         "Tool per workload.", 3),
    ])
    b.truths(L, "async-extra-tf", [
        ("await asyncio.gather(...) runs awaitables concurrently.", True,
         "gather schedules them together on the loop.",
         "Concurrent scheduling.", 3),
        ("A single event loop can handle thousands of connections.", True,
         "Non-blocking I/O multiplexes many sockets on one thread.",
         "Many waits, one thread.", 3),
        ("CPU-bound loops speed up when wrapped in async def.", False,
         "Without await points they still block the loop.",
         "No await, no yielding.", 3),
        ("asyncio.run() should be called once as the program entry point.",
         True, "It creates and closes the loop; nesting it raises.",
         "One entry point.", 3),
    ])


def lesson14_extra(b: Bank) -> None:
    L = "python_l14"
    b.output(L, "types-get-args",
             "from typing import get_args\nprint(get_args(list[int]))",
             ["['int']", "list", "()"],
             "get_args returns the type arguments of a generic alias.",
             "Inspect the parameters.", 3)
    b.output(L, "types-cast",
             "from typing import cast\nvalue = cast(int, '42')\nprint(type(value).__name__)",
             ["int", "42", "Error"],
             "cast only informs the checker; the runtime value stays a str.",
             "Checker-only assertion.", 3)
    annotations = [
        ("dict[str, list[int]]", "A dict mapping strings to lists of ints"),
        ("tuple[int, ...]", "A tuple of any number of ints"),
        ("set[str]", "A set of strings"),
        ("Iterable[int]", "Any iterable producing ints"),
        ("Sequence[str]", "A sized, indexable sequence of strings"),
        ("Mapping[str, int]", "A read-only mapping from str to int"),
        ("Awaitable[int]", "Something awaitable that yields an int"),
        ("Iterator[str]", "An iterator producing strings"),
    ]
    for annotation, meaning in annotations:
        others = [m for a, m in annotations if a != annotation][:3]
        b.mc(L, "types-reading", f"What does the annotation {annotation} describe?",
             meaning, others,
             "Generic annotations describe container and element types.",
             "Read outside-in.", 3)
    b.facts(L, "types-extra-facts", [
        ("What does NoReturn indicate?",
         "The function never returns normally (raises or exits)",
         ["It returns None", "It has no parameters", "It is deprecated"],
         "NoReturn marks functions that always raise or loop forever.",
         "Never comes back.", 3),
        ("What is an overload?",
         "Multiple declared signatures for one function, chosen by argument types",
         ["A function defined twice at runtime", "Too many parameters",
          "A decorated function"],
         "@overload lets checkers pick the right signature per call.",
         "Signature variants.", 3),
        ("What does Self annotate?",
         "The type of the enclosing class instance",
         ["The module", "Any object", "A string name"],
         "Self keeps fluent/builder return types precise in subclasses.",
         "Own class type.", 3),
        ("What is TypeGuard used for?",
         "Telling checkers a predicate narrows a type",
         ["Runtime validation", "Guarding threads", "Protecting attributes"],
         "TypeGuard functions refine types in conditional branches.",
         "Narrowing predicate.", 3),
        ("Why annotate *args and **kwargs?",
         "To type the collected tuple/dict values, e.g. *args: int",
         ["Annotations are required there", "To limit argument count",
          "To make them keyword-only"],
         "*args: int means every positional argument is an int.",
         "Element type annotation.", 3),
        ("What does from __future__ import annotations do?",
         "Postpones annotation evaluation, storing them as strings",
         ["Enables runtime checking", "Imports future Python versions",
          "Makes hints mandatory"],
         "Lazy annotations avoid forward-reference problems.",
         "Deferred evaluation.", 3),
    ])
    b.truths(L, "types-extra-tf", [
        ("A subclass instance satisfies a base-class annotation.", True,
         "Subtyping: B is acceptable where A is expected.",
         "Is-a relationship.", 3),
        ("list[int] is a subtype of list[object] for checkers.", False,
         "Mutable containers are invariant; list[int] is not list[object].",
         "Invariance trap.", 3),
        ("Protocols can be checked with isinstance if @runtime_checkable.",
         True, "runtime_checkable enables isinstance against method presence.",
         "Opt-in runtime check.", 3),
        ("Annotating every local variable is required for mypy.", False,
         "Checkers infer most local types from assignments.",
         "Inference helps.", 2),
    ])


def lesson15_extra(b: Bank) -> None:
    L = "python_l15"
    b.facts(L, "pytest-extra-facts", [
        ("What does pytest -x do?",
         "Stops at the first failure",
         ["Runs extra tests", "Excludes slow tests", "Shows coverage"],
         "-x is fail-fast for quick feedback.",
         "Fail fast flag.", 3),
        ("What does pytest -k 'login' do?",
         "Runs only tests whose name matches 'login'",
         ["Skips login tests", "Runs tests in parallel",
          "Keeps output quiet"],
         "-k filters by keyword expression.",
         "Name filter.", 3),
        ("What is a test double?",
         "A stand-in object: stub, fake, mock, or spy",
         ["Running a test twice", "A duplicated test file",
          "Two assertions in one test"],
         "Doubles replace collaborators to isolate the unit.",
         "Stand-in collaborators.", 3),
        ("What does unittest.mock.patch replace?",
         "An attribute where it is looked up, during the test",
         ["The original definition everywhere forever",
          "Only built-in functions", "Test files on disk"],
         "Patch where it is used, not where it is defined.",
         "Patch the lookup site.", 3),
        ("What does assert mock.called_once_with(5) verify?",
         "The mock was called exactly once with argument 5",
         ["The mock returned 5", "The mock exists",
          "The function ran five times"],
         "Mock assertions verify interactions.",
         "Interaction verification.", 3),
        ("What is the Arrange-Act-Assert pattern?",
         "Set up, execute, then verify, in separate phases",
         ["Alphabetical test order", "Three files per test",
          "Assert before acting"],
         "AAA keeps tests readable and focused.",
         "Three clear phases.", 2),
        ("Why avoid asserting on implementation details?",
         "Tests break on refactors that keep behaviour correct",
         ["It is slower", "Pytest forbids it", "Coverage drops"],
         "Test observable behaviour, not internals.",
         "Behaviour over internals.", 3),
        ("What does coverage measure?",
         "Which lines/branches tests executed",
         ["Test quality directly", "Bug count", "Speed of the suite"],
         "High coverage does not guarantee good assertions.",
         "Execution, not correctness.", 3),
    ])
    b.truths(L, "pytest-extra-tf", [
        ("Fixtures with scope='session' run once per test session.", True,
         "Session fixtures suit expensive shared setup.",
         "Widest scope.", 3),
        ("A yield fixture runs teardown code after the yield.", True,
         "Code after yield is the cleanup phase.",
         "Setup, yield, teardown.", 3),
        ("Tests should share mutable state to run faster.", False,
         "Shared state makes tests order-dependent and flaky.",
         "Isolation first.", 2),
        ("Parametrized cases appear as separate test items.", True,
         "Each combination is reported independently.",
         "Separate items.", 3),
    ])
    bugs = [
        ("def test_login():\n    assert login('a', 'b')",
         "Assert the specific expected result, not just truthiness"),
        ("def test_total():\n    result = total([1, 2, 3])\n    print(result)",
         "Replace print with an assert on the expected total"),
        ("@pytest.fixture\ndef user():\n    return create_user()\n\n"
         "def test_name():\n    assert user.name == 'Sara'",
         "Request the fixture as a parameter: def test_name(user):"),
        ("def test_raises():\n    with pytest.raises(ValueError):\n        int('42')",
         "int('42') succeeds; use invalid input like int('abc')"),
    ]
    for broken, fix in bugs:
        b.bug(L, "pytest-extra-bugs", "What is wrong with this test?", broken,
              fix, [d for _, d in bugs if d != fix],
              "Tests need specific assertions, requested fixtures, and inputs "
              "that actually trigger the expected behaviour.",
              "Check assertion and setup.", 3)


def lesson16_extra(b: Bank) -> None:
    L = "python_l16"
    b.output(L, "itertools-chain",
             "from itertools import chain\nprint(list(chain([1, 2], [3], [4, 5])))",
             ["[[1, 2], [3], [4, 5]]", "[1, 2, 3]", "[5, 4, 3, 2, 1]"],
             "chain flattens iterables into one sequence lazily.",
             "Concatenate lazily.", 3)
    b.output(L, "itertools-accumulate",
             "from itertools import accumulate\nprint(list(accumulate([1, 2, 3, 4])))",
             ["[1, 3, 6, 10, 15]", "[10]", "[1, 2, 3, 4]"],
             "accumulate yields running totals.",
             "Prefix sums.", 3)
    b.output(L, "itertools-product",
             "from itertools import product\nprint(list(product([1, 2], 'ab')))",
             ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b'), (3, 'a')]",
              "['1a', '2b']"],
             "product yields the Cartesian product of its inputs.",
             "Every combination.", 3)
    b.output(L, "functools-partial",
             "from functools import partial\nadd5 = partial(lambda a, b: a + b, 5)\n"
             "print(add5(10))",
             num_options(15, 5, 10, -5),
             "partial pre-fills the first argument.",
             "Bind leading arguments.", 3)
    b.output(L, "deque-ops",
             "from collections import deque\nq = deque([1, 2, 3])\nq.appendleft(0)\n"
             "print(q.popleft(), list(q))",
             ["3 [0, 1, 2]", "0 [1, 2, 3, 0]", "1 [0, 2, 3]"],
             "deque supports O(1) operations at both ends.",
             "Double-ended queue.", 3)
    b.output(L, "gen-send",
             "def echo():\n    received = yield 'ready'\n    yield received\n\n"
             "gen = echo()\nprint(next(gen))\nprint(gen.send('hello'))",
             ["ready\nNone", "hello\nready", "ready\nready"],
             "send() resumes the generator, delivering a value to the yield expression.",
             "Two-way generators.", 3)
    b.facts(L, "perf-extra-facts", [
        ("What does __slots__ do on a class?",
         "Reduces per-instance memory by fixing attribute names",
         ["Makes attributes private", "Speeds up imports",
          "Enables multiple inheritance"],
         "Slots avoid a per-instance __dict__.",
         "Memory optimization.", 3),
        ("Which is O(1) for a list?",
         "Appending to the end (amortized)",
         ["Inserting at index 0", "Searching for a value",
          "Deleting from the middle"],
         "Append is amortized constant time; front operations shift items.",
         "End is cheap.", 3),
        ("What does timeit measure?",
         "Execution time of small code snippets over many runs",
         ["Memory usage", "Test coverage", "Import order"],
         "timeit repeats snippets for reliable micro-benchmarks.",
         "Micro-benchmarking.", 3),
        ("Why can recursion hit RecursionError in Python?",
         "Python caps stack depth and has no tail-call optimization",
         ["Recursion is banned", "Memory is always tiny",
          "Functions cannot call themselves"],
         "Deep recursion needs iteration or a higher limit.",
         "Stack depth limit.", 3),
    ])
    b.truths(L, "perf-extra-tf", [
        ("functools.cache is lru_cache with no size limit.", True,
         "@cache keeps every result; watch memory growth.",
         "Unbounded cache.", 3),
        ("Generator expressions are always faster than list comprehensions.",
         False, "They save memory; speed depends on consumption pattern.",
         "Memory vs speed.", 3),
        ("bisect on a sorted list is O(log n).", True,
         "Binary search halves the range each step.",
         "Logarithmic search.", 3),
        ("Caching works best for pure functions with repeated inputs.", True,
         "Same inputs must mean same outputs for reuse to be correct.",
         "Purity plus repetition.", 3),
    ])


def lesson5_drills(b: Bank) -> None:
    L = "python_l5"
    for start, stop, step in [(1, 10, 2), (0, 20, 5), (5, 0, -1),
                              (2, 12, 3), (10, 0, -2), (1, 8, 1)]:
        values = list(range(start, stop, step))
        b.output(L, "drill-range-list",
                 f"print(list(range({start}, {stop}, {step})))",
                 [str(values[::-1]), str(values + [stop]), str(values[1:])],
                 "range(start, stop, step) excludes stop and moves by step.",
                 "Half-open, stepped.", 2)
        b.output(L, "drill-range-sum",
                 f"print(sum(range({start}, {stop}, {step})))",
                 num_options(sum(values), len(values), stop, -step),
                 "sum() adds every value the range produces.",
                 "Generate, then add.", 2)
    for n in [16, 27, 40, 100]:
        steps, value = 0, n
        while value > 1:
            value //= 2
            steps += 1
        b.output(L, "drill-halving",
                 f"n, steps = {n}, 0\nwhile n > 1:\n    n //= 2\n"
                 "    steps += 1\nprint(steps)",
                 num_options(steps, 1, -1, 2),
                 "Each pass halves n until it reaches 1.",
                 "Count the halvings.", 3)
    for word in ["loop", "python", "mastery"]:
        b.output(L, "drill-enumerate-word",
                 f"print([f'{{i}}:{{ch}}' for i, ch in enumerate({word!r})])",
                 [str([f"{i + 1}:{ch}" for i, ch in enumerate(word)]),
                  str(list(word)), str([f"{ch}:{i}" for i, ch in enumerate(word)])],
                 "enumerate pairs each character with its index.",
                 "Index:character pairs.", 3)


def lesson6_drills(b: Bank) -> None:
    L = "python_l6"
    ops = [("add", "a + b"), ("sub", "a - b"), ("mul", "a * b"),
           ("bigger", "max(a, b)"), ("smaller", "min(a, b)")]
    for name, expr in ops:
        for x, y in [(8, 3), (5, 9)]:
            result = eval(expr, {"a": x, "b": y, "max": max, "min": min})
            b.output(L, "drill-func-ops",
                     f"def {name}(a, b):\n    return {expr}\n\nprint({name}({x}, {y}))",
                     num_options(result, x + y - result, 1, -1),
                     f"The function returns {expr} with a={x}, b={y}.",
                     "Substitute and evaluate.", 2)
    for price, tax in [(100, 10), (50, 20), (80, 25)]:
        total = price + price * tax // 100
        b.output(L, "drill-func-default-tax",
                 f"def total(price, tax={tax}):\n"
                 "    return price + price * tax // 100\n\n"
                 f"print(total({price}))",
                 num_options(total, price, tax, -1),
                 "The default tax rate applies when only price is passed.",
                 "Default fills in.", 2)
        b.output(L, "drill-func-kwarg-tax",
                 f"def total(price, tax=5):\n"
                 "    return price + price * tax // 100\n\n"
                 f"print(total({price}, tax={tax}))",
                 num_options(total, price, tax, -1),
                 "The keyword argument overrides the default tax rate.",
                 "Keyword overrides default.", 2)


def lesson7_drills(b: Bank) -> None:
    L = "python_l7"
    lists = [[3, 6, 9, 12, 15], [5, 10, 15, 20], [8, 4, 6, 2, 10, 12]]
    for items in lists:
        b.output(L, "drill-list-slices",
                 f"nums = {items!r}\nprint(nums[:2], nums[-2:])",
                 [f"{items[:2]} {items[:2]}", f"{items[-2:]} {items[:2]}",
                  f"{items[2:]} {items[-2:]}"],
                 "[:2] takes the first two; [-2:] takes the last two.",
                 "Head and tail slices.", 2)
        b.output(L, "drill-list-average",
                 f"nums = {items!r}\nprint(sum(nums) // len(nums))",
                 num_options(sum(items) // len(items), len(items), max(items), -1),
                 "Integer average is total divided by count, floored.",
                 "Sum over count.", 2)
        b.output(L, "drill-list-evens",
                 f"nums = {items!r}\nprint([n for n in nums if n % 2 == 0])",
                 [str([n for n in items if n % 2]), str(items),
                  str([n * 2 for n in items])],
                 "The comprehension keeps even values.",
                 "Filter evens.", 2)
        b.output(L, "drill-list-reverse-copy",
                 f"nums = {items!r}\nprint(nums[::-1][0])",
                 num_options(items[-1], items[0] - items[-1], 1, -1),
                 "Reversing puts the last item first.",
                 "Last becomes first.", 2)


def lesson8_drills(b: Bank) -> None:
    L = "python_l8"
    dicts = [{"a": 3, "b": 7, "c": 5}, {"x": 10, "y": 4}, {"p": 2, "q": 9, "r": 6}]
    for data in dicts:
        b.output(L, "drill-dict-max-key",
                 f"data = {data!r}\nprint(max(data, key=data.get))",
                 [max(data), min(data, key=data.get), list(data)[0]],
                 "max with key=data.get finds the key with the largest value.",
                 "Compare by value.", 3)
        b.output(L, "drill-dict-filter",
                 f"data = {data!r}\nprint({{k: v for k, v in data.items() if v > 5}})",
                 [str({k: v for k, v in data.items() if v <= 5}), str(data),
                  str({k: v * 2 for k, v in data.items()})],
                 "The dict comprehension keeps entries whose value exceeds 5.",
                 "Filter by value.", 3)
        b.output(L, "drill-dict-invert",
                 f"data = {data!r}\nprint({{v: k for k, v in data.items()}})",
                 [str(data), str(list(data.values())), str(list(data))],
                 "Inverting swaps keys and values.",
                 "Swap the pairs.", 3)
    set_pairs = [({1, 2, 3, 4}, {3, 4, 5}), ({'a', 'b', 'c'}, {'c', 'd'}),
                 ({10, 20, 30}, {20, 40})]
    for left, right in set_pairs:
        b.output(L, "drill-set-ops",
                 f"a, b_ = set({sorted(left)!r}), set({sorted(right)!r})\nprint(len(a | b_), len(a & b_))",
                 [f"{len(left | right)} {len(left - right)}",
                  f"{len(left)} {len(right)}",
                  f"{len(left & right)} {len(left | right)}"],
                 "Union size counts all distinct values; intersection counts shared ones.",
                 "Union vs intersection sizes.", 3)
        b.output(L, "drill-set-common-sorted",
                 f"print(sorted(set({sorted(left)!r}) & set({sorted(right)!r})))",
                 [str(sorted(left | right)), str(sorted(left - right)),
                  str(sorted(right - left))],
                 "Intersection keeps shared values; sorted orders them.",
                 "Shared, then sorted.", 2)


def lesson9_drills(b: Bank) -> None:
    L = "python_l9"
    for n, mod in [(10, 2), (12, 3), (15, 5), (9, 4)]:
        b.output(L, "drill-comp-mod",
                 f"print([x * 2 for x in range({n}) if x % {mod} == 0])",
                 [str([x * 2 for x in range(n) if x % mod == 1]),
                  str([x for x in range(n) if x % mod == 0]),
                  str([x * 2 for x in range(n)])],
                 f"Multiples of {mod} are kept and doubled.",
                 "Filter, then double.", 3)
        b.output(L, "drill-comp-sum-filter",
                 f"print(sum(x for x in range({n}) if x % {mod} == 0))",
                 num_options(sum(x for x in range(n) if x % mod == 0),
                             sum(range(n)), n, -mod),
                 "The generator expression feeds matching values to sum().",
                 "Sum the matches.", 3)
    for words in [["apple", "fig", "banana"], ["red", "green", "blue", "pink"]]:
        b.output(L, "drill-comp-long-words",
                 f"words = {words!r}\nprint([w for w in words if len(w) >= 4])",
                 [str([w for w in words if len(w) < 4]), str(words),
                  str([w.upper() for w in words])],
                 "Only words with at least four letters survive.",
                 "Length filter.", 2)
        b.output(L, "drill-comp-initials",
                 f"words = {words!r}\nprint(''.join(w[0] for w in words))",
                 [''.join(w[-1] for w in words), words[0],
                  ''.join(w[0] for w in words[::-1])],
                 "Joining first letters builds an acronym.",
                 "First letters joined.", 3)


def lesson10_drills(b: Bank) -> None:
    L = "python_l10"
    lists = [[9, 3, 7, 1, 8], [4, 4, 2, 9, 1], [15, 6, 11, 3]]
    for items in lists:
        b.output(L, "drill-sort-slice",
                 f"nums = {items!r}\nprint(sorted(nums)[-3:])",
                 [str(sorted(items)[:3]), str(sorted(items, reverse=True)[:3]),
                  str(items[-3:])],
                 "Sorting then slicing [-3:] gives the three largest, ascending.",
                 "Top three, ascending.", 3)
        b.output(L, "drill-second-largest",
                 f"nums = {items!r}\nprint(sorted(set(nums))[-2])",
                 num_options(sorted(set(items))[-2], max(items), min(items), -1),
                 "Dedupe, sort, and take the second from the end.",
                 "Unique, sorted, second last.", 3)
        b.output(L, "drill-median",
                 f"import statistics\nprint(statistics.median({items!r}))",
                 [str(sorted(items)[0]), str(sum(items) // len(items)),
                  str(max(items))],
                 "The median is the middle value of the sorted data.",
                 "Middle value.", 3)
    for text in ["algorithms", "sorting", "pythonista"]:
        mid = len(text) // 2
        b.output(L, "drill-slice-middle",
                 f"text = {text!r}\nmid = len(text) // 2\nprint(text[mid - 1:mid + 2])",
                 [text[:3], text[-3:], text[mid:mid + 3]],
                 "The slice extracts three characters around the center.",
                 "Center window.", 3)
        b.output(L, "drill-counter-letters",
                 "from collections import Counter\n"
                 f"print(Counter({text!r})['o'])",
                 num_options(text.count('o'), 1, -1, 2),
                 "Counter tallies each letter; ['o'] reads its count.",
                 "Count one letter.", 3)


def lesson11_drills(b: Bank) -> None:
    L = "python_l11"
    for name, score in [("Sara", 80), ("Omar", 65), ("Lina", 92), ("Karim", 74)]:
        b.output(L, "drill-student",
                 "class Student:\n    def __init__(self, name, score):\n"
                 "        self.name, self.score = name, score\n"
                 "    def grade(self):\n"
                 "        return 'pass' if self.score >= 70 else 'retry'\n\n"
                 f"s = Student({name!r}, {score})\nprint(s.name, s.grade())",
                 [f"{name} pass", f"{name} retry", f"{score} pass"],
                 "grade() applies the 70-point threshold to the stored score.",
                 "Method reads instance data.", 2)
        b.output(L, "drill-dataclass-student",
                 "from dataclasses import dataclass\n\n@dataclass\nclass Student:\n"
                 "    name: str\n    score: int = 0\n\n"
                 f"print(Student({name!r}, {score}).score + 5)",
                 num_options(score + 5, score, 5, -1),
                 "The dataclass stores score; arithmetic uses it directly.",
                 "Field access plus math.", 2)
    for kind, sound in [("Cat", "Meow"), ("Cow", "Moo"), ("Duck", "Quack")]:
        b.output(L, "drill-inherit-sound",
                 "class Animal:\n    def speak(self):\n        return '...'\n\n"
                 f"class {kind}(Animal):\n    def speak(self):\n"
                 f"        return {sound!r}\n\nprint({kind}().speak())",
                 ["...", "Animal", "Error"],
                 f"{kind} overrides speak() with its own sound.",
                 "Override wins.", 2)
    for start, step in [(0, 5), (10, 3), (100, -20)]:
        b.output(L, "drill-counter-step",
                 "class Counter:\n    def __init__(self, start):\n"
                 "        self.value = start\n"
                 "    def advance(self, step):\n"
                 "        self.value += step\n        return self.value\n\n"
                 f"c = Counter({start})\nc.advance({step})\nprint(c.advance({step}))",
                 num_options(start + 2 * step, start + step, start, -step),
                 "Each advance adds the step to the stored value.",
                 "State accumulates.", 3)


def lesson12_drills(b: Bank) -> None:
    L = "python_l12"
    for a, d in [(20, 4), (7, 0), (15, 3), (9, 2)]:
        b.output(L, "drill-try-div",
                 f"try:\n    print({a} / {d})\nexcept ZeroDivisionError:\n"
                 "    print('undefined')",
                 ["undefined", str(a // d if d else 0), "Error"],
                 "Division by zero raises ZeroDivisionError; otherwise the quotient prints.",
                 "Guard the zero case.", 2)
    for raw in ["12", "x9", "3.0", ""]:
        b.output(L, "drill-try-int",
                 f"try:\n    print(int({raw!r}) + 1)\nexcept ValueError:\n"
                 "    print('bad input')",
                 ["bad input", raw, "Error"],
                 "int() succeeds only for integer text.",
                 "Parse or fail.", 2)
    for values in [[4, 8, 15], [1, 2, 3, 4], [10, 20]]:
        b.output(L, "drill-module-stats",
                 f"import statistics\nprint(statistics.median({values!r}))",
                 [str(values[0]), str(sum(values) // len(values)), str(max(values))],
                 "statistics.median returns the middle value.",
                 "Middle of sorted data.", 3)
    for text in ["order 66 items", "room 101", "no digits"]:
        import re
        found = re.findall(r"\d+", text)
        b.output(L, "drill-module-re",
                 f"import re\nprint(re.findall(r'\\d+', {text!r}))",
                 [str([int(x) for x in found]), str(found + ["0"]), "[]"],
                 "findall returns digit runs as strings.",
                 "Strings, not ints.", 3)
    b.facts(L, "exc-drill-facts", [
        ("What does import os.path as path do?",
         "Imports the submodule under the alias path",
         ["Renames the os module", "Imports every submodule",
          "Creates a variable named os"],
         "as binds the imported module to a chosen name.",
         "Alias on import.", 3),
        ("Which exception signals a missing dict key?",
         "KeyError", ["IndexError", "ValueError", "LookupError only"],
         "KeyError is the specific subclass raised for missing keys.",
         "Keys raise KeyError.", 2),
    ])


def lesson13_drills(b: Bank) -> None:
    L = "python_l13"
    for values in [(2, 3), (4, 5, 6), (10, 20)]:
        args = ", ".join(f"square({v})" for v in values)
        b.output(L, "drill-async-gather-squares",
                 "import asyncio\n\nasync def square(n):\n    return n * n\n\n"
                 "async def main():\n"
                 f"    print(await asyncio.gather({args}))\n\nasyncio.run(main())",
                 [str([v * 2 for v in values]), str(list(values)),
                  str([v * v for v in reversed(values)])],
                 "gather collects each square in input order.",
                 "Concurrent, ordered results.", 3)
    scenarios = [
        ("Fetching 500 URLs from an API", "asyncio with an async HTTP client"),
        ("Resizing 10,000 images (CPU work)", "A process pool"),
        ("Waiting on a slow database query in a web handler",
         "An async database driver with await"),
        ("Running a blocking legacy library call",
         "asyncio.to_thread around the call"),
        ("Limiting simultaneous uploads to 4", "asyncio.Semaphore(4)"),
        ("Cancelling a stuck request after 2 seconds",
         "asyncio.wait_for with timeout=2"),
    ]
    for scenario, answer in scenarios:
        others = [a for s, a in scenarios if s != scenario][:3]
        b.mc(L, "drill-async-scenarios",
             f"Best approach: {scenario}?", answer, others,
             "Match the tool to whether the work waits, computes, or blocks.",
             "Waiting vs computing vs blocking.", 3)
    b.facts(L, "async-drill-facts", [
        ("What does await do when the awaited coroutine sleeps?",
         "Suspends this coroutine and lets the loop run others",
         ["Blocks the thread", "Cancels other tasks", "Restarts the loop"],
         "Awaiting yields control cooperatively.",
         "Cooperative multitasking.", 3),
        ("What is the event loop responsible for?",
         "Scheduling coroutines and I/O callbacks",
         ["Compiling Python", "Managing memory", "Rendering UI"],
         "The loop is the scheduler at the heart of asyncio.",
         "Scheduler role.", 3),
    ])


def lesson14_drills(b: Bank) -> None:
    L = "python_l14"
    signatures = [
        ("def f(name: str, age: int = 0) -> bool",
         "Takes a str and optional int, returns bool"),
        ("def f(items: list[int]) -> int",
         "Takes a list of ints, returns an int"),
        ("def f() -> None", "Takes nothing, returns nothing meaningful"),
        ("def f(data: dict[str, int]) -> list[str]",
         "Takes a str-to-int dict, returns a list of strings"),
        ("def f(callback: Callable[[int], None]) -> None",
         "Takes a function accepting an int, returns nothing"),
        ("def f(value: int | str) -> str",
         "Takes an int or str, returns a str"),
    ]
    for signature, meaning in signatures:
        others = [m for s, m in signatures if s != signature][:3]
        b.mc(L, "drill-signature-reading",
             f"What does this signature promise? {signature}", meaning, others,
             "Parameter annotations precede the arrow; the return follows it.",
             "Read left to right.", 3)
    b.facts(L, "types-drill-facts", [
        ("What does Iterable[str] accept that list[str] does not?",
         "Generators, tuples, and other iterables of strings",
         ["Only lists", "Dictionaries of strings", "Integers"],
         "Iterable is broader: anything you can loop over.",
         "Broader contract.", 3),
        ("When is Any appropriate?",
         "At untyped boundaries, sparingly",
         ["Everywhere for flexibility", "For return types only",
          "Never in Python"],
         "Any disables checking; confine it to dynamic edges.",
         "Escape hatch, use sparingly.", 3),
        ("What does a type checker do with unreachable code after NoReturn?",
         "Flags it as unreachable",
         ["Runs it", "Ignores the function", "Deletes it"],
         "NoReturn lets checkers prove code cannot execute.",
         "Reachability analysis.", 3),
    ])


def lesson15_drills(b: Bank) -> None:
    L = "python_l15"
    for cases, expected in [(4, 4), (6, 6), (3, 3)]:
        b.mc(L, "drill-parametrize-count",
             f"@pytest.mark.parametrize with {cases} cases on one test function "
             "produces how many test items?",
             str(cases), [str(cases + 1), "1", str(cases * 2)],
             "Each parameter set becomes its own test item.",
             "One item per case.", 2)
    needs = [
        ("A test needs a temporary file path", "tmp_path fixture"),
        ("A test needs to capture printed output", "capsys fixture"),
        ("A test needs an environment variable set temporarily",
         "monkeypatch.setenv"),
        ("A test must run the same checks for 10 inputs",
         "@pytest.mark.parametrize"),
        ("A test checks a ValueError is raised", "pytest.raises(ValueError)"),
        ("Setup is expensive and shared by the whole session",
         "A fixture with scope='session'"),
        ("A known bug should not break the suite", "@pytest.mark.xfail"),
        ("Float results differ in the last decimal", "pytest.approx"),
    ]
    for need, answer in needs:
        others = [a for n, a in needs if n != need][:3]
        b.mc(L, "drill-pytest-needs", f"Which pytest tool fits? {need}",
             answer, others,
             "Pytest provides a dedicated tool for each testing need.",
             "Match need to tool.", 3)
    b.facts(L, "pytest-drill-facts", [
        ("What makes a test flaky?",
         "Non-determinism: timing, order, randomness, or shared state",
         ["Too many assertions", "Long test names", "Using fixtures"],
         "Flaky tests pass and fail without code changes.",
         "Determinism is essential.", 3),
        ("Why run tests in CI on every push?",
         "Catch regressions before they merge",
         ["To generate coverage badges", "To slow down development",
          "CI is required by pytest"],
         "Automated gates keep the main branch green.",
         "Early regression detection.", 2),
    ])


def lesson16_drills(b: Bank) -> None:
    L = "python_l16"
    for n in [5, 8, 11]:
        b.output(L, "drill-gen-filter",
                 f"print(list(x for x in range({n}) if x % 2 == 1))",
                 [str([x for x in range(n) if x % 2 == 0]),
                  str(list(range(n))), str([x for x in range(n) if x % 3 == 1])],
                 "The generator expression yields odd numbers lazily.",
                 "Lazy odd filter.", 3)
        b.output(L, "drill-cache-repeat",
                 "from functools import cache\n\n@cache\ndef f(n):\n"
                 "    return n * 3\n\n"
                 f"print(f({n}), f({n}), f.cache_info().hits)",
                 [f"{n * 3} {n * 3} 0", f"{n * 3} {n * 3} 2",
                  f"{n} {n} 1"],
                 "The repeated call is a cache hit.",
                 "Second call hits.", 3)
    complexities = [
        ("Looking up a key in a dict", "O(1) average"),
        ("Scanning a list for a value", "O(n)"),
        ("Binary search on sorted data", "O(log n)"),
        ("Sorting n items", "O(n log n)"),
        ("Nested loops over n items each", "O(n^2)"),
        ("Appending to a list", "O(1) amortized"),
    ]
    for operation, answer in complexities:
        others = [a for o, a in complexities if o != operation][:3]
        b.mc(L, "drill-complexity",
             f"Typical time complexity: {operation}?", answer, others,
             "Complexity describes how cost grows with input size.",
             "Growth rate.", 3)
    b.facts(L, "perf-drill-facts", [
        ("What does heapq.nlargest(3, nums) return?",
         "The three largest values, descending",
         ["The three smallest", "A sorted copy of nums", "The maximum only"],
         "nlargest is efficient when k is small relative to n.",
         "Top-k selection.", 3),
        ("Why stream large files line by line?",
         "Constant memory instead of loading everything",
         ["It is always faster", "Files cannot be read whole",
          "It sorts the lines"],
         "Iterating a file object yields one line at a time.",
         "Constant memory.", 3),
    ])


def _fact_rows(b, lesson, family, rows, difficulty=3):
    """rows: (question, correct, [distractors], explanation, hint)"""
    for question, correct, distractors, explanation, hint in rows:
        b.mc(lesson, family, question, correct, distractors, explanation,
             hint, difficulty)


def lesson8_final(b: Bank) -> None:
    L = "python_l8"
    _fact_rows(b, L, "dict-final-facts", [
        ("What does dict.pop(key, default) do when key is missing?",
         "Returns the default without raising",
         ["Raises KeyError", "Inserts the default", "Returns None always"],
         "The two-argument pop is the safe removal form.",
         "Safe pop.",),
        ("How do you merge two dicts into a new one (3.9+)?",
         "a | b", ["a + b", "a.merge(b)", "dict(a, b)"],
         "The | operator merges dicts; right side wins conflicts.",
         "Pipe merge.",),
        ("What is a frozenset?",
         "An immutable set that can be hashed",
         ["A sorted set", "A set of frozen foods", "A dict without values"],
         "Frozensets can be dict keys or set elements.",
         "Immutable set.",),
        ("Which operation is O(1) average for dicts?",
         "Key lookup", ["Finding a value", "Sorting keys",
                         "Finding the maximum value"],
         "Hashing locates keys directly; value searches scan.",
         "Keys are indexed.",),
    ])
    for data in [{"a": 1, "b": 2}, {"x": 5, "y": 6, "z": 7}]:
        b.output(L, "dict-final-items",
                 f"data = {data!r}\nprint([f'{{k}}={{v}}' for k, v in data.items()])",
                 [str(list(data)), str(list(data.values())),
                  str([f"{v}={k}" for k, v in data.items()])],
                 "items() yields key-value pairs in insertion order.",
                 "Pairs in order.", 2)
        b.output(L, "dict-final-sum-keys",
                 f"data = {data!r}\nprint(len(data), sum(data.values()))",
                 [f"{len(data)} {sum(data.values()) + 1}",
                  f"{sum(data.values())} {len(data)}", f"{len(data)} {len(data)}"],
                 "len counts entries; sum adds the values.",
                 "Count and total.", 2)


def lesson9_final(b: Bank) -> None:
    L = "python_l9"
    for n in [7, 9, 11]:
        b.output(L, "comp-final-pairs",
                 f"print([(x, x * x) for x in range(1, {n}) if x % 3 == 0])",
                 [str([(x, x * x) for x in range(1, n) if x % 3 == 1]),
                  str([x * x for x in range(1, n) if x % 3 == 0]),
                  str([(x, x) for x in range(1, n)])],
                 "Multiples of 3 are paired with their squares.",
                 "Filter, then pair.", 3)
        b.output(L, "comp-final-set-len",
                 f"print(len({{x % 3 for x in range({n})}}))",
                 num_options(3, 1, -1, 2),
                 "Remainders mod 3 can only be 0, 1, or 2, so the set has 3 items.",
                 "Possible remainders.", 3)
    _fact_rows(b, L, "comp-final-facts", [
        ("What does [x for x in range(5) if x % 2] keep?",
         "Odd numbers, because non-zero remainders are truthy",
         ["Even numbers", "Nothing", "All numbers"],
         "The condition x % 2 is truthy exactly for odd x.",
         "Truthy remainder.",),
        ("Why can a comprehension replace map/filter chains?",
         "It expresses transform and filter in one readable form",
         ["It runs in parallel", "It avoids iteration",
          "map/filter are removed"],
         "Comprehensions are the idiomatic Python spelling.",
         "Readable single form.",),
    ])


def lesson10_final(b: Bank) -> None:
    L = "python_l10"
    for items in [[6, 2, 9, 4], [12, 5, 8, 5, 1]]:
        b.output(L, "algo-final-top2",
                 f"import heapq\nprint(heapq.nlargest(2, {items!r}))",
                 [str(sorted(items)[:2]), str(sorted(items, reverse=True)[:3]),
                  str([max(items)])],
                 "nlargest returns the top values in descending order.",
                 "Top-k descending.", 3)
        b.output(L, "algo-final-unique-sorted",
                 f"print(sorted(set({items!r})))",
                 [str(sorted(items)), str(list(set(items))), str(items)],
                 "set deduplicates; sorted orders the result.",
                 "Dedupe, then sort.", 2)
    _fact_rows(b, L, "algo-final-facts", [
        ("What does heapq.heappop return?",
         "The smallest item in the heap",
         ["The largest item", "The last inserted", "A random item"],
         "Python heaps are min-heaps.",
         "Minimum first.",),
        ("When is a deque better than a list?",
         "Frequent appends/pops at both ends",
         ["Random access by index", "Sorting", "Slicing"],
         "deque end operations are O(1); list front operations are O(n).",
         "Both ends fast.",),
    ])


def lesson11_final(b: Bank) -> None:
    L = "python_l11"
    b.output(L, "class-final-property-setter",
             "class Temperature:\n    def __init__(self):\n        self._c = 0\n"
             "    @property\n    def celsius(self):\n        return self._c\n"
             "    @celsius.setter\n    def celsius(self, value):\n"
             "        self._c = max(-273, value)\n\n"
             "t = Temperature()\nt.celsius = -300\nprint(t.celsius)",
             num_options(-273, -300, 0, 1),
             "The setter validates and clamps the assigned value.",
             "Setter guards assignment.", 3)
    b.output(L, "class-final-mixin",
             "class JsonMixin:\n    def to_dict(self):\n        return vars(self)\n\n"
             "class User(JsonMixin):\n    def __init__(self, name):\n"
             "        self.name = name\n\nprint(User('Sara').to_dict())",
             ["{'name': 'Sara', 'age': 0}", "User(name='Sara')", "['name']"],
             "A mixin adds behaviour via multiple inheritance without being a base type.",
             "Reusable behaviour slice.", 3)
    b.output(L, "dataclass-final-post-init",
             "from dataclasses import dataclass\n\n@dataclass\nclass Rectangle:\n"
             "    w: int\n    h: int\n    def __post_init__(self):\n"
             "        self.area = self.w * self.h\n\nprint(Rectangle(3, 4).area)",
             num_options(12, 7, 1, -1),
             "__post_init__ runs after the generated __init__ for derived fields.",
             "Post-construction hook.", 3)
    _fact_rows(b, L, "class-final-facts", [
        ("What does @dataclass(order=True) generate?",
         "Comparison methods based on field order",
         ["Sorted fields", "A database index", "JSON ordering"],
         "order=True adds <, <=, >, >= comparing field tuples.",
         "Tuple comparison.",),
        ("What is ClassVar used for in a dataclass?",
         "Marking class attributes that are not fields",
         ["Required fields", "Private fields", "Computed fields"],
         "ClassVar annotations are excluded from __init__.",
         "Not a field.",),
        ("What does polymorphism mean in practice?",
         "Different classes respond to the same method call differently",
         ["One class, many names", "Methods with many arguments",
          "Inheriting from many classes"],
         "Callers depend on the interface, not the concrete class.",
         "Same call, varied behaviour.",),
        ("Why is a frozen dataclass hashable?",
         "Immutability makes its hash stable",
         ["It has no fields", "Hashing is forced", "Fields are strings"],
         "Frozen instances can be dict keys and set members.",
         "Stable hash.",),
        ("What does __slots__ prevent?",
         "Creating arbitrary new attributes on instances",
         ["Inheritance", "Method calls", "Pickling"],
         "Slots fix the attribute set and save memory.",
         "Fixed attributes.",),
        ("What is duck typing?",
         "Suitability determined by methods present, not class ancestry",
         ["Naming classes after animals", "Runtime type conversion",
          "Inheritance from object"],
         "If it walks and quacks like a duck, treat it as one.",
         "Behaviour over ancestry.",),
    ])


def lesson12_final(b: Bank) -> None:
    L = "python_l12"
    b.output(L, "module-final-enum",
             "from enum import Enum\n\nclass Status(Enum):\n"
             "    ACTIVE = 1\n    DONE = 2\n\nprint(Status.ACTIVE.name, Status(2).name)",
             ["ACTIVE ACTIVE", "1 DONE", "Status.ACTIVE DONE"],
             "Enum members have .name and can be looked up by value.",
             "Named constants.", 3)
    b.output(L, "module-final-json-dumps",
             "import json\nprint(json.dumps({'b': 1, 'a': 2}, sort_keys=True))",
             ['{"b": 1, "a": 2}', "{'a': 2, 'b': 1}", '["a", "b"]'],
             "dumps serializes to JSON text; sort_keys orders the keys.",
             "Serialize with sorted keys.", 3)
    b.output(L, "ctx-final-contextmanager",
             "from contextlib import contextmanager\n\n@contextmanager\n"
             "def tag(name):\n    print(f'<{name}>')\n    yield\n"
             "    print(f'</{name}>')\n\nwith tag('p'):\n    print('text')",
             ["<p>\ntext", "text\n<p>\n</p>", "<p>\n</p>\ntext"],
             "Code before yield is setup; code after is teardown.",
             "Yield splits setup/teardown.", 3)
    _fact_rows(b, L, "exc-final-facts", [
        ("What does logging offer over print for diagnostics?",
         "Levels, timestamps, and configurable destinations",
         ["Faster output", "Automatic fixes", "No configuration"],
         "Logging separates severity and routing from call sites.",
         "Structured diagnostics.",),
        ("What happens to assert statements under python -O?",
         "They are removed entirely",
         ["They always pass", "They raise warnings", "They run twice"],
         "Never use assert for input validation in production paths.",
         "Optimized mode strips them.",),
        ("What is a virtual environment?",
         "An isolated Python with its own installed packages",
         ["A cloud server", "A Docker container", "A Python version manager"],
         "venvs isolate project dependencies.",
         "Dependency isolation.",),
        ("What does __all__ control in a module?",
         "Names exported by from module import *",
         ["All functions defined", "Module visibility",
          "Import speed"],
         "__all__ defines the public API surface.",
         "Public names list.",),
        ("Why can circular imports break?",
         "Modules see each other partially initialized",
         ["Python forbids them always", "They slow startup only",
          "They duplicate code"],
         "Restructure or defer imports to break cycles.",
         "Partial initialization.",),
        ("What does subprocess.run(check=True) do on failure?",
         "Raises CalledProcessError for non-zero exit",
         ["Retries the command", "Ignores the failure", "Prints a warning"],
         "check=True turns exit codes into exceptions.",
         "Fail loudly.",),
    ])


def lesson13_final(b: Bank) -> None:
    L = "python_l13"
    b.output(L, "async-final-return-exceptions",
             "import asyncio\n\nasync def ok():\n    return 1\n\n"
             "async def bad():\n    raise ValueError('x')\n\n"
             "async def main():\n"
             "    results = await asyncio.gather(ok(), bad(), return_exceptions=True)\n"
             "    print(results[0], type(results[1]).__name__)\n\nasyncio.run(main())",
             ["1 ValueError('x')", "Error", "None ValueError"],
             "return_exceptions=True collects exceptions as results instead of raising.",
             "Collect, do not raise.", 3)
    _fact_rows(b, L, "async-final-facts", [
        ("What protocol makes an object usable with async for?",
         "__aiter__ returning an async iterator with __anext__",
         ["__iter__ only", "__await__", "__call__"],
         "Async iteration mirrors sync iteration with awaitable steps.",
         "Async iterator protocol.",),
        ("What does asyncio.shield protect?",
         "An awaitable from cancellation of the outer waiter",
         ["Memory from leaks", "The loop from exceptions",
          "Threads from the GIL"],
         "Shielding lets the inner work finish despite outer cancellation.",
         "Cancellation shield.",),
        ("Why reuse one HTTP client session in async code?",
         "Connection pooling avoids repeated handshakes",
         ["Sessions are required by asyncio", "It enables threads",
          "It caches responses forever"],
         "Pooling reuses connections for many requests.",
         "Reuse connections.",),
        ("What blocks an async web handler most often?",
         "Synchronous I/O or CPU work inside the handler",
         ["Too many routes", "JSON responses", "Type hints"],
         "One blocking call stalls every concurrent request on the loop.",
         "Blocking stalls all.",),
        ("What does contextvars provide in async code?",
         "Per-task context values that do not leak between tasks",
         ["Global variables", "Thread locals only", "Environment variables"],
         "Context variables propagate correctly across awaits.",
         "Task-local context.",),
        ("How do you call loop code safely from another thread?",
         "loop.call_soon_threadsafe(callback)",
         ["loop.run(callback)", "Directly call the coroutine",
          "asyncio.run in the thread"],
         "call_soon_threadsafe is the thread-safe entry point.",
         "Thread-safe scheduling.",),
    ])


def lesson14_final(b: Bank) -> None:
    L = "python_l14"
    b.output(L, "types-final-newtype",
             "from typing import NewType\nUserId = NewType('UserId', int)\n"
             "uid = UserId(7)\nprint(uid + 1, type(uid).__name__)",
             ["8 UserId", "Error", "7 int"],
             "NewType is a checker distinction; at runtime it is the plain int.",
             "Runtime identity.", 3)
    _fact_rows(b, L, "types-final-facts", [
        ("What are stub files (.pyi) for?",
         "Type declarations separate from implementation",
         ["Test fixtures", "Compiled bytecode", "Documentation only"],
         "Stubs type libraries without annotating their source.",
         "Declarations only.",),
        ("What does assert_never help checkers prove?",
         "That a branch is unreachable when all cases are handled",
         ["That code never runs", "That values are never None",
          "That functions return"],
         "Exhaustiveness checking for unions and enums.",
         "Exhaustive handling.",),
        ("What does @override (3.12+) signal?",
         "The method intentionally overrides a base method",
         ["The method is faster", "The method is private",
          "The class cannot be subclassed"],
         "Checkers flag it if no base method exists.",
         "Intentional override.",),
        ("Why is Sequence[str] often better than list[str] as a parameter?",
         "It accepts tuples and other sequences, not just lists",
         ["It is faster", "It allows mutation", "It checks at runtime"],
         "Accept the broadest input type you actually need.",
         "Broad inputs, narrow outputs.",),
        ("What does LiteralString guarantee?",
         "The string is a literal, safe for SQL/shell construction checks",
         ["The string is short", "The string is interned",
          "The string contains no spaces"],
         "LiteralString helps checkers prevent injection.",
         "Injection defence.",),
        ("What is a type alias?",
         "A name bound to a type expression for reuse",
         ["A renamed class", "A runtime copy", "A string annotation"],
         "Aliases like Vector = list[float] document intent.",
         "Named type expression.",),
    ])


def lesson15_final(b: Bank) -> None:
    L = "python_l15"
    _fact_rows(b, L, "pytest-final-facts", [
        ("What does pytest-xdist provide?",
         "Parallel test execution across workers",
         ["Coverage reports", "Random test order", "Snapshot testing"],
         "xdist distributes tests to speed large suites.",
         "Parallel workers.",),
        ("What is property-based testing (Hypothesis)?",
         "Generating many inputs to check invariants hold",
         ["Testing object properties", "Checking CSS properties",
          "Testing only getters"],
         "Hypothesis searches for counterexamples automatically.",
         "Invariant checking.",),
        ("What does caplog capture?",
         "Log records emitted during the test",
         ["Printed output", "File writes", "Network traffic"],
         "caplog asserts on logging behaviour.",
         "Log capture.",),
        ("Why use factories instead of shared test objects?",
         "Each test gets fresh, independent data",
         ["Factories run faster", "Shared objects are banned",
          "Factories mock the database"],
         "Fresh data prevents cross-test contamination.",
         "Independent data.",),
        ("What does --durations=10 show?",
         "The 10 slowest tests",
         ["Total suite time only", "Failed tests", "Coverage gaps"],
         "Durations help hunt slow tests.",
         "Slowest first.",),
        ("What should a failing test message tell you?",
         "What was expected, what happened, and where",
         ["Only the test name", "The full stack of the framework",
          "Nothing; rerun to see"],
         "Good failures are diagnosable without debugging.",
         "Clear failure output.",),
    ])


def lesson16_final(b: Bank) -> None:
    L = "python_l16"
    b.output(L, "perf-final-array",
             "from array import array\nnums = array('i', [1, 2, 3])\n"
             "print(sum(nums), nums[0])",
             ["6 1", "3 1", "6 3"],
             "array stores typed values compactly and iterates like a list.",
             "Compact typed storage.", 3)
    _fact_rows(b, L, "perf-final-facts", [
        ("What does tracemalloc track?",
         "Memory allocations by line of code",
         ["CPU time", "Network bytes", "Garbage collections"],
         "tracemalloc snapshots reveal where memory grows.",
         "Allocation tracing.",),
        ("Why is pickle unsafe for untrusted data?",
         "Unpickling can execute arbitrary code",
         ["It is slow", "It corrupts data", "It needs a password"],
         "Never unpickle data from untrusted sources.",
         "Code execution risk.",),
        ("What does the GIL limit?",
         "Threads executing Python bytecode simultaneously",
         ["Asyncio tasks", "Multiprocessing", "I/O concurrency"],
         "The Global Interpreter Lock serializes bytecode execution.",
         "One bytecode thread.",),
        ("When does multiprocessing beat threading?",
         "CPU-bound work that can run in parallel processes",
         ["I/O-bound waits", "Tiny tasks", "Shared-memory updates"],
         "Processes bypass the GIL at the cost of IPC overhead.",
         "Parallel CPU work.",),
        ("What does dis.dis show?",
         "The bytecode instructions of a function",
         ["Memory layout", "Type hints", "Test coverage"],
         "Bytecode inspection explains evaluation order and costs.",
         "Bytecode view.",),
        ("Why prefer bytes over str for binary data?",
         "Bytes represent raw data without encoding assumptions",
         ["Bytes are always smaller", "Str cannot be stored",
          "Bytes sort faster"],
         "Decode at boundaries; keep binary as bytes inside.",
         "Raw data type.",),
    ])


def _scenario_rows(b, lesson, family, rows, explanation, hint):
    """rows: (prompt, answer); distractors are neighbouring answers."""
    answers = [answer for _, answer in rows]
    for i, (prompt, answer) in enumerate(rows):
        distractors = [answers[(i + offset) % len(answers)]
                       for offset in (1, 2, 3)]
        b.mc(lesson, family, prompt, answer, distractors, explanation,
             hint, 3)


def advanced_scenarios(b: Bank) -> None:
    _scenario_rows(b, "python_l11", "class-scenarios", [
        ("A class must not be instantiated directly, only subclassed. Use?",
         "An abstract base class with @abstractmethod"),
        ("Instances should be immutable and hashable. Use?",
         "@dataclass(frozen=True)"),
        ("Many instances need lower memory. Use?",
         "__slots__"),
        ("Attribute access needs validation on assignment. Use?",
         "A property with a setter"),
        ("Alternative constructor from a string. Use?",
         "A @classmethod factory"),
        ("Shared behaviour without a common base type. Use?",
         "A mixin class"),
        ("Objects should support len(). Implement?",
         "__len__"),
        ("Objects should support + between them. Implement?",
         "__add__"),
        ("Equality should compare field values. Implement?",
         "__eq__ (or use @dataclass)"),
        ("A dataclass field needs a fresh list per instance. Use?",
         "field(default_factory=list)"),
        ("Derived data computed after dataclass creation. Use?",
         "__post_init__"),
        ("Subclass must run parent setup. Call?",
         "super().__init__()"),
        ("Class attribute shared by all instances. Define it?",
         "On the class body, outside __init__"),
        ("Method needs the class, not an instance. Decorate with?",
         "@classmethod"),
        ("Helper needs neither instance nor class. Decorate with?",
         "@staticmethod"),
        ("Instances should be usable in a for loop. Implement?",
         "__iter__ and __next__"),
    ], "Choose the object-oriented tool that matches the requirement.",
        "Match mechanism to need.")

    _scenario_rows(b, "python_l12", "exc-scenarios", [
        ("A file must close even if parsing fails. Use?",
         "A with block (context manager)"),
        ("Invalid user input should be reported, not crash. Use?",
         "try/except around parsing with a friendly message"),
        ("A domain error needs its own type. Define?",
         "A custom Exception subclass"),
        ("Cleanup must run on every path. Use?",
         "A finally block"),
        ("Only run follow-up when nothing failed. Use?",
         "The else clause of try/except"),
        ("Add context while preserving the original error. Use?",
         "raise NewError(...) from err"),
        ("Parse JSON text into Python data. Use?",
         "json.loads"),
        ("Serialize a dict to JSON text. Use?",
         "json.dumps"),
        ("Work with filesystem paths portably. Use?",
         "pathlib.Path"),
        ("Extract all numbers from text. Use?",
         "re.findall with a digit pattern"),
        ("Named constants with identity. Use?",
         "enum.Enum"),
        ("Run an external command and fail on error. Use?",
         "subprocess.run(..., check=True)"),
        ("Isolate project dependencies. Create?",
         "A virtual environment (venv)"),
        ("Code should run only when executed directly. Guard with?",
         "if __name__ == '__main__':"),
        ("Suppress one expected exception cleanly. Use?",
         "contextlib.suppress"),
        ("Diagnostics need severity levels. Use?",
         "The logging module"),
    ], "Pick the error-handling or standard-library tool that fits.",
        "Match tool to task.")

    _scenario_rows(b, "python_l13", "async-scenarios-2", [
        ("Run 100 API calls concurrently and collect all results. Use?",
         "asyncio.gather"),
        ("Cap simultaneous connections at 10. Use?",
         "asyncio.Semaphore(10)"),
        ("A request must time out after 5 seconds. Use?",
         "asyncio.wait_for(..., timeout=5)"),
        ("Producer and consumer coroutines exchange items. Use?",
         "asyncio.Queue"),
        ("Wait until another coroutine signals readiness. Use?",
         "asyncio.Event"),
        ("Protect a shared counter from interleaving. Use?",
         "asyncio.Lock"),
        ("Call a blocking library from async code. Use?",
         "await asyncio.to_thread(...)"),
        ("Child tasks must not outlive their scope. Use?",
         "asyncio.TaskGroup"),
        ("Stream results as they complete. Use?",
         "asyncio.as_completed"),
        ("One failure should not cancel sibling results. Use?",
         "gather(..., return_exceptions=True)"),
        ("Cancel a stuck task cleanly. Call?",
         "task.cancel() and handle CancelledError"),
        ("Non-blocking pause inside a coroutine. Use?",
         "await asyncio.sleep(...)"),
        ("Start the async program. Call?",
         "asyncio.run(main())"),
        ("Schedule work without awaiting it yet. Use?",
         "asyncio.create_task(...)"),
        ("Per-request data must not leak between tasks. Use?",
         "contextvars.ContextVar"),
        ("Async resource needs setup/teardown. Use?",
         "async with"),
    ], "Choose the asyncio primitive that matches the coordination need.",
        "Match primitive to problem.")

    _scenario_rows(b, "python_l14", "types-scenarios", [
        ("A value may be missing. Annotate as?",
         "int | None"),
        ("A function accepts any iterable of strings. Annotate as?",
         "Iterable[str]"),
        ("A callback takes int and returns bool. Annotate as?",
         "Callable[[int], bool]"),
        ("Only 'red' or 'green' are allowed. Annotate as?",
         "Literal['red', 'green']"),
        ("Any object with a render() method qualifies. Define?",
         "A Protocol with render()"),
        ("A dict has known keys with typed values. Define?",
         "A TypedDict"),
        ("A name must never be reassigned. Mark it?",
         "Final"),
        ("Generic function preserves element type. Use?",
         "A TypeVar"),
        ("A function always raises. Annotate return as?",
         "NoReturn"),
        ("Builder method returns the subclass type. Annotate as?",
         "Self"),
        ("Check types before running. Run?",
         "mypy or pyright"),
        ("Third-party library lacks annotations. Add?",
         "Stub files (.pyi)"),
        ("A predicate narrows a union type. Annotate with?",
         "TypeGuard"),
        ("Distinct ID types must not mix. Define with?",
         "NewType"),
        ("All union cases handled; prove exhaustiveness with?",
         "assert_never"),
        ("Annotation refers to a class defined later. Use?",
         "from __future__ import annotations"),
    ], "Pick the typing construct that expresses the contract.",
        "Match annotation to meaning.")

    _scenario_rows(b, "python_l15", "pytest-scenarios-2", [
        ("Same test, many input rows. Use?",
         "@pytest.mark.parametrize"),
        ("Shared expensive setup for the session. Use?",
         "A session-scoped fixture"),
        ("Test needs a temp directory. Request?",
         "tmp_path"),
        ("Test checks printed output. Request?",
         "capsys"),
        ("Test checks log output. Request?",
         "caplog"),
        ("Environment variable must change for one test. Use?",
         "monkeypatch.setenv"),
        ("Float comparison is flaky. Use?",
         "pytest.approx"),
        ("Expected exception must be verified. Use?",
         "pytest.raises"),
        ("Known bug should not fail CI. Mark?",
         "@pytest.mark.xfail"),
        ("Test cannot run on this platform. Mark?",
         "@pytest.mark.skipif"),
        ("Suite is slow; run tests in parallel. Use?",
         "pytest-xdist"),
        ("Find the slowest tests. Run with?",
         "--durations=10"),
        ("Stop at the first failure. Run with?",
         "pytest -x"),
        ("Run only login-related tests. Run with?",
         "pytest -k login"),
        ("Generate inputs to find edge cases. Use?",
         "Hypothesis property-based tests"),
        ("Replace a collaborator with a controllable fake. Use?",
         "unittest.mock / patch"),
    ], "Choose the pytest feature built for that testing need.",
        "Match feature to need.")

    _scenario_rows(b, "python_l16", "perf-scenarios", [
        ("Stream a huge file without loading it. Use?",
         "Iterate the file object line by line"),
        ("Repeated expensive pure calls. Add?",
         "@lru_cache"),
        ("Membership tests on a million items. Use?",
         "A set for O(1) lookup"),
        ("Top 5 values from a large list. Use?",
         "heapq.nlargest"),
        ("Queue with pops from both ends. Use?",
         "collections.deque"),
        ("Find where code spends time. Run?",
         "cProfile"),
        ("Track memory growth by line. Use?",
         "tracemalloc"),
        ("Join many string pieces. Use?",
         "''.join(parts)"),
        ("CPU-bound parallel work. Use?",
         "multiprocessing"),
        ("Many instances, memory matters. Add?",
         "__slots__"),
        ("Lazy sequence of computed values. Use?",
         "A generator (yield)"),
        ("Binary search in sorted data. Use?",
         "bisect"),
        ("Count item frequencies. Use?",
         "collections.Counter"),
        ("Group consecutive equal items. Use?",
         "itertools.groupby"),
        ("Benchmark a small snippet reliably. Use?",
         "timeit"),
        ("Avoid intermediate lists in sum. Use?",
         "A generator expression"),
    ], "Pick the performance tool that fits the bottleneck.",
        "Measure, then match the tool.")


LESSON_BUILDERS = [lesson1, lesson2, lesson3, lesson4, lesson5, lesson6,
                   lesson7, lesson8, lesson9, lesson10, lesson11, lesson12,
                   lesson13, lesson14, lesson15, lesson16,
                   lesson2_extra, lesson3_extra, lesson4_extra, lesson5_extra,
                   lesson6_extra, lesson7_extra, lesson8_extra,
                   lesson9_extra, lesson10_extra, lesson11_extra,
                   lesson12_extra, lesson13_extra, lesson14_extra,
                   lesson15_extra, lesson16_extra,
                   lesson5_drills, lesson6_drills, lesson7_drills,
                   lesson8_drills, lesson9_drills, lesson10_drills,
                   lesson11_drills, lesson12_drills, lesson13_drills,
                   lesson14_drills, lesson15_drills, lesson16_drills,
                   lesson8_final, lesson9_final, lesson10_final,
                   lesson11_final, lesson12_final, lesson13_final,
                   lesson14_final, lesson15_final, lesson16_final,
                   advanced_scenarios]


def build_bank() -> dict:
    bank = Bank()
    for builder in LESSON_BUILDERS:
        builder(bank)

    # Reject duplicate question+code combinations inside the pool.
    seen = set()
    for q in bank.pool:
        key = (q["lessonId"], q["questionText"], q["code"])
        if key in seen:
            raise ValueError(f"duplicate question in pool: {key}")
        seen.add(key)

    by_lesson: dict[str, list[dict]] = collections.defaultdict(list)
    for q in bank.pool:
        by_lesson[q["lessonId"]].append(q)

    selected: list[dict] = []
    for lesson_id, target in TARGETS.items():
        pool = by_lesson[lesson_id]
        if len(pool) < target:
            raise ValueError(
                f"{lesson_id}: pool has {len(pool)} questions, target is {target}")
        # Round-robin across families so trimming never drops a whole topic.
        families: dict[str, list[dict]] = collections.defaultdict(list)
        for q in pool:
            families[q["_family"]].append(q)
        queues = list(families.values())
        picked: list[dict] = []
        while len(picked) < target:
            for queue in queues:
                if queue and len(picked) < target:
                    picked.append(queue.pop(0))
        picked.sort(key=lambda q: (q["difficulty"], q["_family"],
                                   q["questionText"], q["code"] or ""))
        selected.extend(picked)

    questions = []
    counters: collections.Counter = collections.Counter()
    for q in selected:
        lesson_number = int(q["lessonId"].removeprefix("python_l"))
        counters[q["lessonId"]] += 1
        qid = f"py_m_l{lesson_number}_{counters[q['lessonId']]:03d}"
        options = list(q["options"])
        if q["type"] in CHOICE_TYPES:
            seed = int(hashlib.sha256(qid.encode()).hexdigest()[:8], 16)
            random.Random(seed).shuffle(options)
        questions.append({
            "id": qid,
            "lessonId": q["lessonId"],
            "type": q["type"],
            "questionText": q["questionText"],
            "code": q["code"],
            "options": options,
            "correctAnswer": q["correctAnswer"],
            "explanation": q["explanation"],
            "hint": q["hint"],
            "difficulty": q["difficulty"],
        })

    return {
        "courseId": "python",
        "version": 1,
        "generatedBy": "tools/generate_python_mastery.py",
        "questionCount": len(questions),
        "questions": questions,
    }


def validate(bank: dict) -> list[str]:
    errors: list[str] = []
    course = json.loads(COURSE_PATH.read_text())
    lesson_ids = [lesson["id"] for unit in course["units"]
                  for lesson in unit["lessons"]]
    existing_ids = {q["id"] for unit in course["units"]
                    for lesson in unit["lessons"] for q in lesson["questions"]}
    questions = bank.get("questions", [])

    if bank.get("courseId") != "python":
        errors.append("courseId must be 'python'")
    if bank.get("questionCount") != len(questions):
        errors.append("questionCount does not match questions length")
    if len(questions) < 1000:
        errors.append(f"only {len(questions)} mastery questions (< 1000)")

    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        errors.append("duplicate question ids")
    if existing_ids & set(ids):
        errors.append("mastery ids collide with existing lesson question ids")

    combos = [(q["lessonId"], q["questionText"], q["code"]) for q in questions]
    if len(set(combos)) != len(combos):
        errors.append("duplicate question+code combinations")

    per_lesson = collections.Counter(q["lessonId"] for q in questions)
    for lesson_id in lesson_ids:
        if per_lesson[lesson_id] < 50:
            errors.append(f"{lesson_id} has only {per_lesson[lesson_id]} questions")
    unknown = set(per_lesson) - set(lesson_ids)
    if unknown:
        errors.append(f"unknown lesson ids: {sorted(unknown)}")

    for q in questions:
        label = q["id"]
        if q["type"] in CHOICE_TYPES:
            if len(q["options"]) != 4 or len(set(q["options"])) != 4:
                errors.append(f"{label}: choice questions need 4 unique options")
            if q["correctAnswer"] not in q["options"]:
                errors.append(f"{label}: correctAnswer not in options")
        elif q["type"] == "trueFalse":
            if q["options"] != ["True", "False"]:
                errors.append(f"{label}: trueFalse options must be True/False")
            if q["correctAnswer"] not in q["options"]:
                errors.append(f"{label}: correctAnswer not in options")
        else:
            errors.append(f"{label}: unsupported type {q['type']}")
        if q["type"] == "multipleChoice" and q["code"]:
            errors.append(f"{label}: multipleChoice code is not rendered by UI")
        if q["type"] in ("outputPrediction", "bugFixing") and not q["code"]:
            errors.append(f"{label}: {q['type']} needs a code block")
        if not q["explanation"].strip() or not (q["hint"] or "").strip():
            errors.append(f"{label}: explanation and hint are required")
        if q["difficulty"] not in (1, 2, 3):
            errors.append(f"{label}: difficulty must be 1-3")
        if q["type"] == "outputPrediction":
            try:
                actual = run_code(q["code"])
            except Exception as exc:  # noqa: BLE001 - report, do not crash
                errors.append(f"{label}: code raised {exc!r}")
            else:
                if actual != q["correctAnswer"]:
                    errors.append(
                        f"{label}: answer {q['correctAnswer']!r} != stdout {actual!r}")
    return errors


def summarize(bank: dict) -> str:
    questions = bank["questions"]
    per_lesson = collections.Counter(q["lessonId"] for q in questions)
    by_type = collections.Counter(q["type"] for q in questions)
    by_diff = collections.Counter(q["difficulty"] for q in questions)
    lines = [f"mastery questions: {len(questions)}",
             f"per lesson: min={min(per_lesson.values())} "
             f"max={max(per_lesson.values())} "
             f"lessons={len(per_lesson)}",
             "by type: " + ", ".join(f"{k}={v}" for k, v in sorted(by_type.items())),
             "by difficulty: " + ", ".join(
                 f"{k}={by_diff[k]}" for k in sorted(by_diff))]
    for lesson_id in sorted(per_lesson, key=lambda s: int(s.removeprefix("python_l"))):
        lines.append(f"  {lesson_id}: {per_lesson[lesson_id]}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="validate the existing asset matches regeneration")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    bank = build_bank()
    errors = validate(bank)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for error in errors[:50]:
            print(f"  - {error}", file=sys.stderr)
        return 1

    rendered = json.dumps(bank, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not args.output.exists():
            print(f"CHECK FAILED: {args.output} does not exist", file=sys.stderr)
            return 1
        existing = args.output.read_text()
        if existing != rendered:
            print("CHECK FAILED: asset differs from regenerated bank; "
                  "rerun without --check", file=sys.stderr)
            return 1
        existing_errors = validate(json.loads(existing))
        if existing_errors:
            print("CHECK FAILED: " + "; ".join(existing_errors[:10]),
                  file=sys.stderr)
            return 1
        print(f"CHECK OK: {args.output.relative_to(ROOT)} is reproducible")
    else:
        args.output.write_text(rendered)
        print(f"Wrote {args.output.relative_to(ROOT)}")
    print(summarize(bank))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
