#!/usr/bin/env python3
"""Mastery question bank: SQL.

Output-prediction questions show CREATE/INSERT setup plus one final
SELECT (for UPDATE/transaction lessons, the mutation statements precede
the final SELECT). The stated answer format is: one row per line,
columns separated by " | ", NULL written as NULL, "(no rows)" when the
result is empty. Correct answers and wrong-query distractors are
computed by executing the SQL in in-memory SQLite at generation time,
and verify() re-executes every selected output question and compares.
Dialect-specific facts are phrased as standard-SQL or SQLite behavior.
"""

from __future__ import annotations

import sqlite3

COURSE_ID = "sql"
PREFIX = "sql"

PATTERNS = [
    [1, 1, 2, 1, 2, 2, 1, 2],   # lessons 1-3
    [1, 2, 2, 3, 1, 2, 3, 2],   # lessons 4-7
    [2, 3, 2, 3, 3, 2, 3, 1],   # lessons 8-10
    [3, 3, 2, 3, 3, 2, 3, 3],   # lessons 11-16
]


def _group(idx):
    return 0 if idx < 3 else 1 if idx < 7 else 2 if idx < 10 else 3


def df(idx, i):
    """Difficulty for the i-th computed question of lesson index idx."""
    return PATTERNS[_group(idx)][i % 8]


class Stage:
    """Collects questions so finalize() can interleave difficulties
    inside each family before the framework's round-robin selection."""

    def __init__(self):
        self.rows = []

    def _add(self, lesson, family, qtype, text, correct, distractors,
             explanation, hint, difficulty, code=None):
        self.rows.append((lesson, family, qtype, text, str(correct),
                          [str(d) for d in distractors], explanation, hint,
                          difficulty, code))

    def output(self, lesson, family, code, correct, distractors,
               explanation, hint, difficulty, text="What does this code print?"):
        self._add(lesson, family, "outputPrediction", text, correct,
                  distractors, explanation, hint, difficulty, code)

    def mc(self, lesson, family, text, correct, distractors,
           explanation, hint, difficulty):
        self._add(lesson, family, "multipleChoice", text, correct,
                  distractors, explanation, hint, difficulty)

    def bug(self, lesson, family, text, code, correct, distractors,
            explanation, hint, difficulty):
        self._add(lesson, family, "bugFixing", text, correct,
                  distractors, explanation, hint, difficulty, code)

    def tf(self, lesson, family, statement, is_true, explanation, hint,
           difficulty):
        self._add(lesson, family, "trueFalse", statement,
                  "True" if is_true else "False", [], explanation, hint,
                  difficulty)

    def facts(self, lesson, family, rows):
        for q, correct, distractors, expl, hint, diff in rows:
            self.mc(lesson, family, q, correct, distractors, expl, hint, diff)

    def truths(self, lesson, family, rows):
        for statement, is_true, expl, hint, diff in rows:
            self.tf(lesson, family, statement, is_true, expl, hint, diff)

    def scenarios(self, lesson, family, rows):
        for situation, best, distractors, expl, hint, diff in rows:
            self.mc(lesson, family, situation, best, distractors, expl,
                    hint, diff)


def finalize(stage, bank, lessons):
    order = {lid: i for i, (lid, _) in enumerate(lessons)}
    families = {}
    for row in stage.rows:
        families.setdefault((row[0], row[1]), []).append(row)
    for (lesson, _family), rows in sorted(
            families.items(), key=lambda kv: order[kv[0][0]]):
        pattern = PATTERNS[_group(order[lesson])]
        remaining = list(rows)
        interleaved = []
        step = 0
        while remaining:
            want = pattern[step % len(pattern)]
            step += 1
            pick = next((r for r in remaining if r[8] == want), remaining[0])
            remaining.remove(pick)
            interleaved.append(pick)
        for (_l, fam, qtype, text, correct, distractors, expl, hint,
             diff, code) in interleaved:
            bank.add(lesson, fam, qtype, text, correct, distractors,
                     expl, hint, diff, code=code)


def D(correct, candidates, fallbacks=()):
    """Three unique distractors, none equal to the correct answer."""
    out = []
    for cand in list(candidates) + list(fallbacks):
        cand = str(cand)
        if cand != str(correct) and cand not in out:
            out.append(cand)
        if len(out) == 3:
            return out
    raise ValueError(f"not enough distractors for {correct!r}: {out}")


# ---------------------------------------------------------------- SQL exec

def _fmt_val(value):
    if value is None:
        return "NULL"
    if isinstance(value, float):
        text = f"{value:.4f}".rstrip("0").rstrip(".")
        return text if text not in ("-0", "") else "0"
    return str(value)


def fmt_rows(rows):
    if not rows:
        return "(no rows)"
    return "\n".join(" | ".join(_fmt_val(v) for v in row) for row in rows)


def run_sql(setup, query):
    con = sqlite3.connect(":memory:")
    con.isolation_level = None
    try:
        if setup.strip():
            con.executescript(setup)
        return con.execute(query).fetchall()
    finally:
        con.close()


ROW_TEXT = ("What rows does the final SELECT return? Format: one row per "
            "line, columns separated by ' | ', NULL shown as NULL, in the "
            "order returned. If it returns nothing, the answer is (no rows).")


def _mutators(correct):
    lines = correct.split("\n")
    out = []
    if len(lines) > 1:
        out.append("\n".join(reversed(lines)))          # wrong order
        out.append("\n".join(lines[:-1]))               # missing a row
        out.append("\n".join(sorted(lines)))            # sorted instead
        out.append("\n".join(lines + [lines[0]]))       # extra duplicate
    out.append("(no rows)")
    if correct == "(no rows)":
        out.extend(["NULL", "0", "(one row of NULLs)"])
    if len(lines) == 1 and correct != "(no rows)":
        out.extend([lines[0] + "\n" + lines[0], "NULL"])
    # numeric tweak of the first number found
    import re
    m = re.search(r"-?\d+(?:\.\d+)?", correct)
    if m:
        val = float(m.group())
        for delta in (1, -1, 10):
            tweaked = _fmt_val(val + delta)
            out.append(correct[:m.start()] + tweaked + correct[m.end():])
    return out


def out_sql(b, lesson, family, setup, query, wrong_queries, expl, hint,
            diff, text=ROW_TEXT):
    """Output question whose answer (and wrong-query distractors) are
    computed by executing the SQL."""
    correct = fmt_rows(run_sql(setup, query))
    candidates = []
    for wrong in wrong_queries:
        try:
            candidates.append(fmt_rows(run_sql(setup, wrong)))
        except sqlite3.Error:
            pass
    code = (setup.rstrip().rstrip(";") + ";\n" + query.rstrip().rstrip(";")
            + ";") if setup.strip() else query.rstrip().rstrip(";") + ";"
    b.output(lesson, family, code, correct,
             D(correct, candidates, _mutators(correct)), expl, hint, diff,
             text=text)


def verify(bank):
    """Re-execute every selected output question and compare answers."""
    errors = []
    checked = 0
    for q in bank["questions"]:
        if q["type"] != "outputPrediction":
            continue
        statements = [s.strip() for s in q["code"].split(";\n") if s.strip()]
        last = statements[-1].rstrip(";").strip()
        if not last.upper().startswith(("SELECT", "WITH")):
            errors.append(f"{q['id']}: final statement is not a SELECT")
            continue
        setup = ";\n".join(s.rstrip(";") for s in statements[:-1])
        if setup:
            setup += ";"
        try:
            result = fmt_rows(run_sql(setup, last))
        except sqlite3.Error as exc:
            errors.append(f"{q['id']}: SQL failed to execute: {exc}")
            continue
        checked += 1
        if result != q["correctAnswer"]:
            errors.append(
                f"{q['id']}: executed result {result!r} != "
                f"correctAnswer {q['correctAnswer']!r}")
    if checked == 0:
        errors.append("sql verify: no output questions were checked")
    errors.extend(_verify_bug_claims(bank))
    return errors


def _verify_bug_claims(bank):
    """Execute bug-fix items whose answer makes a checkable claim about
    SQLite behavior (valid code, PK-lookup plans, committed deletes),
    so schema/setup mismatches cannot slip through as wrong lessons."""
    import re as _re
    errors = []
    for q in bank["questions"]:
        if q["type"] != "bugFixing" or not q["code"]:
            continue
        code = _re.sub(r"--.*", "", q["code"])
        if not code.lstrip().upper().startswith("CREATE TABLE"):
            continue  # snippet-only items have no setup to execute
        correct = q["correctAnswer"]
        claim_pk = "primary-key lookup" in correct
        claim_commit = "committed and stands" in correct
        claim_valid = correct.startswith("Nothing is wrong")
        if not (claim_pk or claim_commit or claim_valid):
            continue
        statements = [s.strip() for s in code.split(";") if s.strip()]
        con = sqlite3.connect(":memory:", isolation_level=None)
        try:
            for stmt in statements:
                if claim_pk and stmt.upper().startswith("EXPLAIN"):
                    query = stmt[len("EXPLAIN"):].strip()
                    plan = " ".join(
                        str(row[-1]) for row in con.execute(
                            "EXPLAIN QUERY PLAN " + query))
                    if "SEARCH" not in plan or \
                            "PRIMARY KEY" not in plan:
                        errors.append(
                            f"{q['id']}: claimed PK lookup but plan is "
                            f"{plan!r}")
                    continue
                try:
                    con.execute(stmt)
                except sqlite3.Error as exc:
                    # The trailing ROLLBACK after COMMIT is expected to
                    # fail: no transaction is active any more.
                    if claim_commit and stmt.upper() == "ROLLBACK":
                        continue
                    errors.append(
                        f"{q['id']}: claimed-valid SQL failed: "
                        f"{stmt[:60]!r} -> {exc}")
                    break
            if claim_commit:
                remaining = con.execute(
                    "SELECT COUNT(*) FROM orders WHERE user_id = 1"
                ).fetchone()[0]
                if remaining != 0:
                    errors.append(
                        f"{q['id']}: committed delete did not stand; "
                        f"{remaining} rows remain")
        finally:
            con.close()
    return errors


# ------------------------------------------------------------- datasets

def q_(value):
    if value is None:
        return "NULL"
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return str(value)


def table(name, columns, rows):
    ddl = f"CREATE TABLE {name} ({columns});"
    values = ",\n  ".join(
        "(" + ", ".join(q_(v) for v in row) + ")" for row in rows)
    return f"{ddl}\nINSERT INTO {name} VALUES\n  {values};"


NAMES = ["Ali", "Sara", "Omar", "Lina", "Yusuf", "Mona", "Karim", "Nour",
         "Hana", "Tariq", "Rana", "Bilal"]
CITIES = ["Cairo", "Amman", "Dubai", "Riyadh", "Beirut", "Doha"]
PRODUCTS = ["Keyboard", "Mouse", "Monitor", "Laptop", "Headphones",
            "Webcam", "Printer", "Tablet", "Speaker", "Charger"]
CATEGORIES = ["audio", "input", "display", "computing"]


def users_setup(offset=0, n=5):
    rows = []
    for i in range(n):
        rows.append((i + 1, NAMES[(offset + i) % len(NAMES)],
                     CITIES[(offset + i) % len(CITIES)],
                     19 + ((offset * 7 + i * 6) % 40)))
    return table("users", "id INTEGER, name TEXT, city TEXT, age INTEGER",
                 rows), rows


def products_setup(offset=0, n=6):
    rows = []
    for i in range(n):
        rows.append((i + 1, PRODUCTS[(offset + i) % len(PRODUCTS)],
                     CATEGORIES[(offset + i) % len(CATEGORIES)],
                     15 + ((offset * 13 + i * 27) % 180),
                     (offset + i * 3) % 25))
    return table("products",
                 "id INTEGER, name TEXT, category TEXT, price INTEGER, "
                 "stock INTEGER", rows), rows


def orders_setup(offset=0):
    users, urows = users_setup(offset, 4)
    orows = []
    oid = 1
    for i, u in enumerate(urows):
        for j in range(i % 3):          # 0,1,2,0 orders per user
            orows.append((oid, u[0], 40 + ((offset + oid * 17) % 160),
                          ["paid", "pending", "paid", "shipped"][oid % 4]))
            oid += 1
    orders = table("orders",
                   "id INTEGER, user_id INTEGER, amount INTEGER, "
                   "status TEXT", orows)
    return users + "\n" + orders, urows, orows


def employees_setup(offset=0):
    depts = ["eng", "sales", "ops"]
    rows = []
    for i in range(6):
        rows.append((i + 1, NAMES[(offset + i) % len(NAMES)],
                     depts[i % 3], 3000 + ((offset * 5 + i * 7) % 9) * 500))
    return table("employees",
                 "id INTEGER, name TEXT, dept TEXT, salary INTEGER",
                 rows), rows


# ================================================================ LESSONS

def lesson1(b, L):
    idx = 0
    # -- output: choosing columns / column order
    for i in range(9):
        setup, rows = users_setup(i)
        cols = [("name, city", "city, name"), ("city, name", "name, city"),
                ("id, name", "name, id"), ("name, age", "age, name")][i % 4]
        out_sql(b, L, "out-columns", setup,
                f"SELECT {cols[0]} FROM users ORDER BY id",
                [f"SELECT {cols[1]} FROM users ORDER BY id",
                 f"SELECT {cols[0]} FROM users ORDER BY id DESC",
                 f"SELECT * FROM users ORDER BY id"],
                f"The SELECT list fixes both which columns appear and their "
                f"order: here {cols[0]}, row by row in id order.",
                "Read the SELECT list left to right; it is the output shape.",
                df(idx, i))
    # -- output: expressions and aliases
    for i in range(9):
        setup, rows = products_setup(i)
        expr, wrong = [
            ("price * 2 AS double_price", "price + 2"),
            ("price + stock AS total", "price * stock"),
            ("price - 5 AS sale_price", "price + 5"),
            ("stock * price AS inventory_value", "stock + price"),
        ][i % 4]
        out_sql(b, L, "out-expressions", setup,
                f"SELECT name, {expr} FROM products ORDER BY id LIMIT 3",
                [f"SELECT name, {wrong} FROM products ORDER BY id LIMIT 3",
                 f"SELECT name, {expr.split(' AS')[0]} FROM products "
                 f"ORDER BY id DESC LIMIT 3",
                 "SELECT name, price FROM products ORDER BY id LIMIT 3"],
                "Expressions in the SELECT list are computed per row; the "
                "alias after AS only renames the output column.",
                "Compute the expression separately for each row.",
                df(idx, i + 2))
    # -- output: string concatenation
    for i in range(8):
        setup, rows = users_setup(i + 3)
        sep = [" - ", " (", ": ", " / "][i % 4]
        tail = ")" if sep == " (" else ""
        out_sql(b, L, "out-concat", setup,
                f"SELECT name || '{sep}' || city || '{tail}' AS label "
                f"FROM users ORDER BY id LIMIT 3",
                [f"SELECT city || '{sep}' || name || '{tail}' FROM users "
                 f"ORDER BY id LIMIT 3",
                 "SELECT name FROM users ORDER BY id LIMIT 3",
                 "SELECT name, city FROM users ORDER BY id LIMIT 3"],
                "In SQLite (and standard SQL) || concatenates strings; the "
                "literal in single quotes is inserted between the values.",
                "Join the pieces left to right for each row.",
                df(idx, i + 4))
    # -- output: DISTINCT
    for i in range(8):
        setup, rows = products_setup(i + 1)
        col = ["category", "stock", "category", "price"][i % 4]
        out_sql(b, L, "out-distinct", setup,
                f"SELECT DISTINCT {col} FROM products ORDER BY {col}",
                [f"SELECT {col} FROM products ORDER BY {col}",
                 f"SELECT DISTINCT {col} FROM products ORDER BY {col} DESC",
                 f"SELECT COUNT(DISTINCT {col}) FROM products"],
                f"DISTINCT collapses duplicate {col} values so each "
                f"distinct value appears once.",
                "List the values, then remove repeats.",
                df(idx, i + 1))
    # -- mc: clause purposes (table-driven)
    clauses = [
        ("SELECT", "chooses which columns (or expressions) appear in the result",
         ["filters rows before grouping", "sorts the result rows",
          "names the table to read from"]),
        ("FROM", "names the table (or tables) the query reads from",
         ["chooses the output columns", "limits how many rows return",
          "groups rows for aggregation"]),
        ("AS", "gives a column or table an alias (a temporary name)",
         ["compares two values for equality", "joins two tables",
          "marks a value as required"]),
        ("DISTINCT", "removes duplicate rows from the result",
         ["sorts rows in descending order", "counts the rows",
          "filters out NULL values only"]),
        ("*", "in SELECT * means all columns of the table",
         ["multiplies two columns", "matches any single character",
          "means the query is a comment"]),
        ("a semicolon ;", "ends one SQL statement",
         ["separates columns in the SELECT list", "starts a string literal",
          "means 'not equal to'"]),
        ("single quotes '...'", "delimit a string literal such as 'Cairo'",
         ["delimit a column name in standard SQL", "start a comment",
          "mark a number as negative"]),
        ("ORDER BY", "sorts the result rows by one or more columns",
         ["filters rows by a condition", "groups rows together",
          "renames a column"]),
    ]
    for i, (token, correct, wrong) in enumerate(clauses):
        b.mc(L, "mc-clauses",
             f"In a SQL query, what does {token} do?", correct, wrong,
             f"{token} {correct}.", "Think of the job of each clause.",
             df(idx, i))
    # -- mc: pick the query for a goal
    goals = [
        ("list every product name with its price, cheapest table order aside",
         "SELECT name, price FROM products",
         ["SELECT products FROM name, price", "GET name, price FROM products",
          "SELECT name price FROM products"]),
        ("show each user's city only once, no duplicates",
         "SELECT DISTINCT city FROM users",
         ["SELECT UNIQUE city FROM users", "SELECT city FROM users DISTINCT",
          "SELECT city FROM users GROUP city"]),
        ("show product names renamed to title in the output",
         "SELECT name AS title FROM products",
         ["SELECT name = title FROM products",
          "SELECT title(name) FROM products",
          "SELECT name FROM products AS title"]),
        ("show all columns of the orders table",
         "SELECT * FROM orders",
         ["SELECT all FROM orders", "SELECT orders.*.all FROM orders",
          "SHOW orders"]),
        ("show each employee's name and salary doubled",
         "SELECT name, salary * 2 FROM employees",
         ["SELECT name, salary x 2 FROM employees",
          "SELECT name, DOUBLE(salary) FROM employees",
          "SELECT name AND salary * 2 FROM employees"]),
        ("show user names together with their ages",
         "SELECT name, age FROM users",
         ["SELECT name + age FROM users", "SELECT name age FROM users",
          "SELECT (name, age) FROM users"]),
        ("show product categories with duplicates removed",
         "SELECT DISTINCT category FROM products",
         ["SELECT category DISTINCT FROM products",
          "SELECT DISTINCT(category) FROM products GROUP BY name",
          "SELECT category FROM products UNIQUE"]),
        ("show order ids and amounts, amount renamed to total",
         "SELECT id, amount AS total FROM orders",
         ["SELECT id, total AS amount FROM orders",
          "SELECT id, amount = total FROM orders",
          "SELECT id amount total FROM orders"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-query", f"Which query would {goal}?", correct, wrong,
             f"The query that does this is: {correct}.",
             "Match the SELECT list to the requested output.", df(idx, i + 3))
    # -- mc: literals and types
    b.facts(L, "mc-literals", [
        ("Which of these is a string literal in SQL?", "'paid'",
         ['"paid" in standard SQL', "paid", "[paid]"],
         "String literals use single quotes; double quotes name identifiers "
         "in standard SQL.", "Think quotes: single for values.", 1),
        ("What does SELECT 2 + 3 * 4 return?", "14",
         ["20", "24", "9"],
         "Multiplication binds tighter than addition: 2 + 12 = 14.",
         "Apply operator precedence.", 2),
        ("Which value represents a missing/unknown value in SQL?", "NULL",
         ["0", "'' (empty string)", "None"],
         "NULL means unknown/missing and is different from 0 or ''.",
         "It is a keyword, not a value like 0.", 1),
        ("In SQLite, what is the type of the literal 19.99?", "a REAL (floating point) number",
         ["TEXT", "INTEGER", "a date"],
         "A decimal literal is a REAL in SQLite.",
         "The decimal point is the clue.", 2),
        ("Which column name needs quoting in standard SQL because it contains a space?",
         '"unit price"', ["unit_price", "unitprice", "price2"],
         "Identifiers with spaces must be double-quoted in standard SQL.",
         "Underscores never need quoting.", 2),
        ("What does SELECT 'a' || 'b' produce in SQLite?", "'ab'",
         ["'a b'", "an error", "2"],
         "|| concatenates strings, giving 'ab'.",
         "|| is the concatenation operator.", 1),
        ("Which statement reads data without changing it?", "SELECT",
         ["UPDATE", "DELETE", "INSERT"],
         "SELECT is read-only; the others modify data.",
         "Only one of these is a query.", 1),
        ("Keywords such as SELECT and FROM in SQL are…",
         "case-insensitive: select and SELECT both work",
         ["required to be uppercase", "required to be lowercase",
          "case-sensitive like table data"],
         "SQL keywords are case-insensitive; uppercase is just convention.",
         "Style, not syntax.", 1),
    ])
    # -- mc: scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A report needs product names and prices only, but the query uses "
         "SELECT *. What is the main downside?",
         "It returns unneeded columns and can break if the schema changes",
         ["It returns rows in the wrong order", "It deletes extra columns",
          "It makes the query read-only"],
         "Naming columns explicitly is clearer, leaner, and stable against "
         "schema changes.", "Think about future schema changes.", 2),
        ("You need a column headed 'full label' combining name and city. "
         "Best approach?",
         "SELECT name || ' - ' || city AS label FROM users",
         ["SELECT name + city FROM users",
          "SELECT name, city AS label FROM users",
          "SELECT CONCAT name city FROM users"],
         "Concatenate with || and alias the expression.",
         "One expression, one alias.", 2),
        ("A dashboard shows the same city many times; you want each city once. "
         "Use…", "SELECT DISTINCT city FROM users",
         ["SELECT city FROM users ORDER BY city",
          "SELECT city FROM users LIMIT 1",
          "SELECT UNIQUE(city) FROM users"],
         "DISTINCT removes duplicate result rows.",
         "Which keyword removes duplicates?", 1),
        ("Why alias a computed column, e.g. price * stock AS value?",
         "So the result column has a clear, stable name for apps/reports",
         ["To make the calculation faster", "To store it in the table",
          "Because expressions cannot be selected without an alias"],
         "Aliases name output columns; they do not store or speed anything.",
         "It is about the result's shape.", 2),
        ("A teammate writes SELECT name city FROM users and gets an error. Why?",
         "Columns in the SELECT list must be separated by commas",
         ["city is a reserved word", "FROM must come before SELECT",
          "name must be quoted"],
         "Missing comma between select items is a syntax error.",
         "Look between the two column names.", 1),
        ("You only need to check what columns a table has and sample values. "
         "A reasonable first query is…",
         "SELECT * FROM products LIMIT 5",
         ["SELECT * FROM products", "DELETE FROM products LIMIT 5",
          "SELECT columns FROM products"],
         "Sampling a few rows avoids pulling a huge table.",
         "Limit the sample size.", 2),
        ("An API returns user objects; the query selects id, name, email. "
         "Adding a password_hash column to the table later would…",
         "not affect this query's output, since columns are named explicitly",
         ["automatically add password_hash to the API response",
          "break the query with an error",
          "rename the email column"],
         "Explicit column lists insulate consumers from schema additions.",
         "Explicit beats SELECT * here.", 2),
    ])
    # -- tf
    b.truths(L, "tf-basics", [
        ("SELECT * returns every column of the table.", True,
         "* expands to all columns.", "Star means all.", 1),
        ("The alias in SELECT price AS cost renames the column in the table itself.",
         False, "An alias only names the output column; the table is unchanged.",
         "Aliases are temporary.", 1),
        ("SELECT DISTINCT city removes duplicate city values from the result.",
         True, "DISTINCT deduplicates result rows.", "Distinct = unique rows.", 1),
        ("In standard SQL, string literals are written with double quotes.",
         False, "Strings use single quotes; double quotes delimit identifiers.",
         "Single quotes for values.", 2),
        ("Column order in the result follows the order in the SELECT list.",
         True, "The SELECT list order is the output order.",
         "Left to right.", 1),
        ("A SELECT query modifies the data it reads.", False,
         "SELECT is read-only.", "Reading is not writing.", 1),
        ("SELECT name, name FROM users is valid and returns the name twice.",
         True, "The same column may appear more than once in the SELECT list.",
         "Nothing forbids repeats.", 2),
        ("NULL and the empty string '' are the same value in SQL.", False,
         "NULL means unknown; '' is a known empty string.",
         "Unknown is not empty.", 2),
    ])
    # -- bug fixing
    bugs = [
        ("SELECT name price FROM products;",
         "Add a comma: SELECT name, price FROM products;",
         ["Remove FROM", "Quote price: SELECT name 'price' FROM products;",
          "Add DISTINCT after SELECT"],
         "Select items are comma-separated.", "Look for the missing comma."),
        ("SELECT name, FROM users;",
         "Remove the trailing comma: SELECT name FROM users;",
         ["Add a semicolon after name", "Replace FROM with WHERE",
          "Quote users"],
         "A trailing comma before FROM is a syntax error.",
         "The comma promises another column."),
        ("SELECT * FROMM users;",
         "Fix the keyword: SELECT * FROM users;",
         ["Remove the *", "Add a comma after *", "Quote users"],
         "FROMM is not a keyword.", "Check each keyword's spelling."),
        ("SELECT name AS 'full name' FROM users;",
         "Use double quotes for the alias: SELECT name AS \"full name\" FROM users;",
         ["Remove AS", "Use backticks in standard SQL",
          "Put the alias before name"],
         "Aliases with spaces are identifiers, so they take double quotes in "
         "standard SQL, not single quotes.", "Single quotes make a string."),
        ("SELECT city DISTINCT FROM users;",
         "Move DISTINCT after SELECT: SELECT DISTINCT city FROM users;",
         ["Remove city", "Add GROUP BY city after DISTINCT",
          "Replace DISTINCT with UNIQUE"],
         "DISTINCT belongs immediately after SELECT.",
         "Keyword order matters."),
        ("SELECT name || city AS label FROM users ORDER BY label DESC LIMIT 3",
         "Nothing is wrong; the query is valid (the final semicolon is optional in many tools)",
         ["|| must be replaced with +", "Aliases cannot be used in ORDER BY",
          "LIMIT must come before ORDER BY"],
         "Concatenation, aliasing, ordering by alias, and LIMIT are all fine.",
         "Check each piece before assuming a bug."),
        ("SELECT 'name' FROM users;",
         "Remove the quotes to select the column: SELECT name FROM users;",
         ["Add AS name after 'name'", "Replace FROM with IN",
          "Add DISTINCT"],
         "'name' is a constant string, returned for every row; name without "
         "quotes is the column.", "Quotes turn it into a literal."),
        ("SELECT name, age FROM user;",
         "The table is named users: SELECT name, age FROM users;",
         ["Quote age", "Add a comma after FROM",
          "Replace SELECT with GET"],
         "The setup table is users (plural); user does not exist here.",
         "Compare with the table name in the setup."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = users_setup(i)
        if "products" in code:
            setup, _ = products_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson2(b, L):
    idx = 1
    # -- output: comparisons
    for i in range(9):
        setup, rows = users_setup(i + 2)
        cond, wrong = [
            ("age >= 30", "age > 30"), ("age < 30", "age <= 30"),
            ("city = 'Cairo'", "city != 'Cairo'"),
            ("age <> 25", "age = 25"),
        ][i % 4]
        out_sql(b, L, "out-compare", setup,
                f"SELECT name, age, city FROM users WHERE {cond} ORDER BY id",
                [f"SELECT name, age, city FROM users WHERE {wrong} ORDER BY id",
                 "SELECT name, age, city FROM users ORDER BY id",
                 f"SELECT name FROM users WHERE {cond} ORDER BY id"],
                f"WHERE keeps only rows where {cond} is true; other rows are "
                f"dropped before output.",
                "Test the condition row by row.", df(idx, i))
    # -- output: AND / OR / NOT precedence
    for i in range(9):
        setup, rows = products_setup(i + 2)
        cond, wrongs = [
            ("category = 'audio' OR category = 'input' AND price > 100",
             ["(category = 'audio' OR category = 'input') AND price > 100",
              "category = 'audio' AND price > 100",
              "category = 'input' OR price > 100"]),
            ("price > 50 AND stock > 0",
             ["price > 50 OR stock > 0", "price > 50 AND stock = 0",
              "price < 50 AND stock > 0"]),
            ("NOT category = 'display'",
             ["category = 'display'", "NOT price > 0",
              "category != 'audio'"]),
            ("stock = 0 OR price < 30",
             ["stock = 0 AND price < 30", "stock > 0 OR price < 30",
              "price < 30 AND stock > 0"]),
        ][i % 4]
        out_sql(b, L, "out-logic", setup,
                f"SELECT name, category, price, stock FROM products "
                f"WHERE {cond} ORDER BY id",
                [f"SELECT name, category, price, stock FROM products "
                 f"WHERE {w} ORDER BY id" for w in wrongs],
                "AND binds tighter than OR, and NOT negates its condition; "
                "parentheses make the intended grouping explicit.",
                "Evaluate AND groups before OR.", df(idx, i + 2))
    # -- output: BETWEEN / IN / LIKE
    for i in range(9):
        setup, rows = products_setup(i + 4)
        cond, wrongs = [
            ("price BETWEEN 50 AND 120",
             ["price > 50 AND price < 120", "price BETWEEN 120 AND 50",
              "price >= 120"]),
            ("category IN ('audio', 'display')",
             ["category NOT IN ('audio', 'display')",
              "category = 'audio' AND category = 'display'",
              "category IN ('input', 'computing')"]),
            ("name LIKE 'M%'",
             ["name LIKE '%M'", "name LIKE 'M_'", "name = 'M%'"]),
            ("name LIKE '%e%'",
             ["name LIKE 'e%'", "name LIKE '%e'", "name NOT LIKE '%e%'"]),
        ][i % 4]
        out_sql(b, L, "out-ranges-patterns", setup,
                f"SELECT name, category, price FROM products WHERE {cond} "
                f"ORDER BY id",
                [f"SELECT name, category, price FROM products WHERE {w} "
                 f"ORDER BY id" for w in wrongs],
                "BETWEEN is inclusive at both ends, IN matches any listed "
                "value, and LIKE uses % for any run of characters and _ for "
                "exactly one.", "Check boundary and pattern rules.",
                df(idx, i + 4))
    # -- output: NULL handling
    for i in range(8):
        rows = [(1, NAMES[i], CITIES[i % 6], 30),
                (2, NAMES[(i + 1) % len(NAMES)], None, 25),
                (3, NAMES[(i + 2) % len(NAMES)], CITIES[(i + 2) % 6], None),
                (4, NAMES[(i + 3) % len(NAMES)], None, None),
                (5, NAMES[(i + 4) % len(NAMES)], CITIES[(i + 4) % 6], 41)]
        setup = table("users", "id INTEGER, name TEXT, city TEXT, "
                               "age INTEGER", rows)
        cond, wrongs = [
            ("city IS NULL", ["city = NULL", "city IS NOT NULL",
                              "city = ''"]),
            ("age IS NOT NULL", ["age IS NULL", "age > 0", "age != NULL"]),
            ("city IS NULL OR age IS NULL",
             ["city IS NULL AND age IS NULL", "city IS NOT NULL",
              "age IS NULL"]),
            ("NOT (city IS NULL)", ["city IS NULL", "city = NULL",
                                    "age IS NOT NULL"]),
        ][i % 4]
        out_sql(b, L, "out-null", setup,
                f"SELECT name, city, age FROM users WHERE {cond} ORDER BY id",
                [f"SELECT name, city, age FROM users WHERE {w} ORDER BY id"
                 for w in wrongs],
                "NULL means unknown: test it with IS NULL / IS NOT NULL. "
                "Comparisons like city = NULL are never true.",
                "Unknown values need IS, not =.", df(idx, i + 1))
    # -- mc: operators
    ops = [
        ("<>", "not equal to (same as != in most databases)",
         ["less than or greater than as two separate tests on ranges only",
          "approximately equal", "between two values"]),
        ("BETWEEN 10 AND 20", "greater than or equal to 10 and less than or equal to 20",
         ["greater than 10 and less than 20, excluding both ends",
          "equal to 10 or equal to 20 only", "outside the range 10 to 20"]),
        ("IN ('a', 'b')", "equal to 'a' or equal to 'b'",
         ["equal to both 'a' and 'b' at once", "containing the text a, b",
          "between 'a' and 'b' alphabetically"]),
        ("LIKE 'A%'", "starts with the letter A",
         ["ends with the letter A", "is exactly the letter A",
          "contains A anywhere"]),
        ("LIKE '%son'", "ends with the letters son",
         ["starts with son", "contains son followed by more letters",
          "is exactly three letters long"]),
        ("LIKE 'a_c'", "three characters: a, any single character, c",
         ["a followed by any number of characters then c",
          "the literal text a_c only", "starts with a and ends anywhere"]),
        ("IS NULL", "the value is missing/unknown",
         ["the value is zero", "the value is an empty string",
          "the column does not exist"]),
        ("NOT IN (1, 2)", "equal to neither 1 nor 2 (careful: NULL in the list breaks it)",
         ["equal to 1 and 2 at the same time", "less than 1 or greater than 2 always",
          "the same as IN (1, 2)"]),
    ]
    for i, (token, correct, wrong) in enumerate(ops):
        b.mc(L, "mc-operators",
             f"In a WHERE clause, x {token} means x is…", correct, wrong,
             f"x {token}: x is {correct}.", "Recall the operator's meaning.",
             df(idx, i))
    # -- mc: pick the filter
    goals = [
        ("users aged at least 18 and under 65",
         "WHERE age >= 18 AND age < 65",
         ["WHERE age >= 18 OR age < 65", "WHERE 18 <= age < 65",
          "WHERE age BETWEEN 18 AND 65 AND age < 65 OR age >= 18"]),
        ("products that are out of stock",
         "WHERE stock = 0",
         ["WHERE stock IS NULL", "WHERE stock < 0", "WHERE NOT stock"]),
        ("orders that are paid or shipped",
         "WHERE status IN ('paid', 'shipped')",
         ["WHERE status = 'paid' AND status = 'shipped'",
          "WHERE status LIKE 'paid, shipped'",
          "WHERE status IN paid OR shipped"]),
        ("users whose city is unknown",
         "WHERE city IS NULL",
         ["WHERE city = NULL", "WHERE city = ''", "WHERE NOT city"]),
        ("products priced over 100 in the audio category",
         "WHERE price > 100 AND category = 'audio'",
         ["WHERE price > 100 OR category = 'audio'",
          "WHERE price > '100' AND category = audio",
          "WHERE category = 'audio' AND price >= 100 OR price > 100"]),
        ("names containing the letter 'a' anywhere",
         "WHERE name LIKE '%a%'",
         ["WHERE name LIKE 'a%'", "WHERE name LIKE '%a'",
          "WHERE name = '%a%'"]),
        ("employees not in the sales department",
         "WHERE dept <> 'sales'",
         ["WHERE dept NOT 'sales'", "WHERE NOT dept = 'sales' AND dept IS NULL",
          "WHERE dept = 'not sales'"]),
        ("orders with amount between 50 and 100 inclusive",
         "WHERE amount BETWEEN 50 AND 100",
         ["WHERE amount > 50 AND amount < 100",
          "WHERE amount BETWEEN 100 AND 50",
          "WHERE amount IN (50, 100)"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-filter", f"Which WHERE clause keeps {goal}?",
             correct, wrong, f"The filter is {correct}.",
             "Translate each requirement into a condition.", df(idx, i + 3))
    # -- mc: three-valued logic facts
    b.facts(L, "mc-logic-facts", [
        ("What is the result of the comparison NULL = NULL in SQL?",
         "NULL (unknown), not true",
         ["True", "False", "An error in every database"],
         "Any comparison with NULL yields unknown; use IS NULL to test.",
         "Unknown compared to unknown stays unknown.", 2),
        ("A WHERE condition evaluates to unknown (NULL) for a row. The row is…",
         "excluded, because WHERE keeps only rows where the condition is true",
         ["included, like true", "included only if ORDER BY is present",
          "an error"],
         "WHERE keeps TRUE only; FALSE and UNKNOWN both drop the row.",
         "Only TRUE survives WHERE.", 2),
        ("Which expression is true exactly when x is 5 or x is unknown?",
         "x = 5 OR x IS NULL",
         ["x = 5 OR x = NULL", "x IN (5, NULL)", "x >= 5"],
         "NULL needs IS NULL; IN with NULL never matches the NULL.",
         "Handle NULL separately.", 2),
        ("AND and OR precedence: a OR b AND c is evaluated as…",
         "a OR (b AND c)",
         ["(a OR b) AND c", "left to right always", "an error without parentheses"],
         "AND binds tighter than OR; parentheses override.",
         "AND before OR.", 1),
        ("Why is WHERE name = 'Ali' different from WHERE name LIKE 'Ali'?",
         "They match the same here, but LIKE treats % and _ as wildcards",
         ["LIKE is case-sensitive and = is not, in all databases",
          "= compares numbers only", "LIKE also matches NULL"],
         "Without wildcards they coincide; LIKE adds pattern matching. "
         "(Case sensitivity of LIKE varies by database/collation.)",
         "Wildcards are the difference.", 2),
        ("What does WHERE price > ALL (SELECT price FROM products WHERE category = 'audio') mean?",
         "price exceeds every audio product's price",
         ["price exceeds at least one audio price",
          "price equals the average audio price",
          "price is greater than the count of audio products"],
         "ALL requires the comparison to hold for every subquery value.",
         "ALL = every single one.", 2),
        ("Escaping in LIKE: to match a literal percent sign in standard SQL you typically write…",
         "LIKE '%\\%%' ESCAPE '\\'",
         ["LIKE '%%%'", "LIKE '%[%]%' in standard SQL",
          "LIKE '%' || '%'"],
         "An ESCAPE character makes % literal; bracket escapes are a "
         "SQL Server extension, not standard.",
         "Declare an escape character.", 2),
        ("Which condition is always false for every row (including NULLs)?",
         "WHERE 1 = 0",
         ["WHERE x = NULL", "WHERE x <> x", "WHERE NOT (x = x)"],
         "1 = 0 is false outright; x <> x is unknown when x is NULL, which "
         "also filters the row out but is not 'false'.",
         "Distinguish false from unknown.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A search box should match product names containing the typed text "
         "anywhere. The filter pattern is…",
         "name LIKE '%' || :term || '%'",
         ["name = :term", "name LIKE :term || '%'",
          "name IN (:term)"],
         "Percent signs on both sides mean 'contains'.",
         "Contains needs % on both ends.", 2),
        ("A report excludes cancelled orders but must keep orders whose "
         "status is missing. Best filter?",
         "WHERE status IS NULL OR status <> 'cancelled'",
         ["WHERE status <> 'cancelled'", "WHERE status != NULL",
          "WHERE NOT status = 'cancelled' AND status IS NOT NULL"],
         "status <> 'cancelled' is unknown for NULL, dropping those rows; "
         "add the IS NULL branch explicitly.",
         "Remember three-valued logic.", 2),
        ("Filtering age >= 18 AND age <= 65 can be written more readably as…",
         "age BETWEEN 18 AND 65",
         ["age IN (18, 65)", "age LIKE '18-65'", "18 <= age <= 65 in standard SQL"],
         "BETWEEN is inclusive shorthand for the two comparisons.",
         "Inclusive range keyword.", 1),
        ("A query returns no rows for WHERE city = 'cairo' although 'Cairo' "
         "exists. Likely cause in many databases?",
         "String comparison is case-sensitive under the column's collation",
         ["WHERE cannot compare text", "city needs IS instead of =",
          "The semicolon is missing"],
         "Equality follows collation rules; many setups are case-sensitive.",
         "Check letter case and collation.", 2),
        ("You need users from Cairo or Amman who are adults. Correct grouping?",
         "WHERE (city = 'Cairo' OR city = 'Amman') AND age >= 18",
         ["WHERE city = 'Cairo' OR city = 'Amman' AND age >= 18",
          "WHERE city IN ('Cairo', 'Amman') OR age >= 18",
          "WHERE city = 'Cairo' AND city = 'Amman' AND age >= 18"],
         "Parentheses force the OR group before AND; without them AND binds "
         "first and Cairo minors slip in.", "Group the OR explicitly.", 2),
        ("A discount applies to orders over 100 that are not yet shipped. "
         "Filter?", "WHERE amount > 100 AND status <> 'shipped'",
         ["WHERE amount >= 100 OR status <> 'shipped'",
          "WHERE amount > 100 AND status = 'not shipped'",
          "WHERE amount > 100 WHERE status <> 'shipped'"],
         "Both conditions must hold: AND.",
         "Both requirements, one AND.", 1),
        ("Why prefer IN over a chain of ORs for status checks?",
         "It is shorter, clearer, and easier to extend with more values",
         ["IN ignores NULL statuses automatically in a useful way",
          "OR cannot compare strings", "IN also sorts the result"],
         "IN is readability sugar for repeated equality ORs.",
         "Clarity, not magic.", 1),
    ])
    # -- tf
    b.truths(L, "tf-where", [
        ("WHERE price BETWEEN 10 AND 20 includes a price of exactly 20.", True,
         "BETWEEN is inclusive at both ends.", "Inclusive range.", 1),
        ("WHERE city = NULL finds rows whose city is missing.", False,
         "Comparison with NULL is unknown; use IS NULL.",
         "IS NULL, not = NULL.", 1),
        ("AND is evaluated before OR when parentheses are absent.", True,
         "AND has higher precedence than OR.", "AND binds tighter.", 1),
        ("LIKE 'a%' matches the single-letter string 'a'.", True,
         "% matches zero or more characters, so 'a' qualifies.",
         "% can match nothing.", 2),
        ("WHERE NOT (age < 18) keeps rows where age is NULL.", False,
         "age < 18 is unknown for NULL, NOT unknown is unknown, and WHERE "
         "drops unknown.", "NOT does not rescue NULL.", 2),
        ("x IN (1, 2, 3) is equivalent to x = 1 OR x = 2 OR x = 3.", True,
         "IN is shorthand for that OR chain (NULL caveats aside).",
         "IN expands to ORs.", 1),
        ("WHERE can filter on a column that is not in the SELECT list.", True,
         "Filtering and output columns are independent.",
         "Filter columns need not be shown.", 1),
        ("In standard SQL, <> and != both mean not-equal, but <> is the standard spelling.",
         True, "Standard SQL uses <>; != is a common extension.",
         "Standard form is <>.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT name FROM users WHERE city = NULL;",
         "Use IS NULL: WHERE city IS NULL",
         ["Use city == NULL", "Quote NULL: city = 'NULL'",
          "Remove WHERE"],
         "= NULL is never true.", "NULL needs IS."),
        ("SELECT name FROM products WHERE price > 50 AND < 100;",
         "Repeat the column: WHERE price > 50 AND price < 100",
         ["Use price > 50 AND price < 100 OR price = 75 only",
          "Replace AND with a comma", "Move < 100 before WHERE"],
         "Each comparison needs its own left operand.",
         "SQL does not share the column."),
        ("SELECT name FROM users WHERE city = Cairo;",
         "Quote the string: WHERE city = 'Cairo'",
         ["Use city = \"Cairo\" as a string in standard SQL",
          "Remove the equals sign", "Add DISTINCT"],
         "Unquoted Cairo is read as a column name.",
         "Strings need single quotes."),
        ("SELECT name FROM products WHERE category = 'audio' OR 'input';",
         "Repeat the comparison: WHERE category = 'audio' OR category = 'input' (or IN)",
         ["Replace OR with AND", "Quote category",
          "Move 'input' into the SELECT list"],
         "'input' alone is not a condition.", "OR joins full conditions."),
        ("SELECT name FROM users WHERE age => 18;",
         "The operator is >= : WHERE age >= 18",
         ["Use =>> 18", "Use age = > 18", "Quote 18"],
         "Greater-or-equal is written >=.", "Angle bracket first."),
        ("SELECT name FROM products WHERE name LIKE 'M*';",
         "Use % as the wildcard: WHERE name LIKE 'M%'",
         ["Use name = 'M*'", "Use name LIKE 'M?'",
          "Remove LIKE and use IN"],
         "SQL LIKE wildcards are % and _, not *.",
         "Percent, not asterisk."),
        ("SELECT name FROM users WHERE age BETWEEN 65 AND 18;",
         "Swap the bounds: WHERE age BETWEEN 18 AND 65",
         ["Replace BETWEEN with IN", "Add OR age IS NULL",
          "Quote the numbers"],
         "BETWEEN needs the low bound first; reversed bounds match nothing.",
         "Low AND high."),
        ("SELECT name FROM orders WHERE status NOT IN ('paid', NULL);",
         "Remove NULL from the list (and handle NULL separately if needed): NOT IN ('paid')",
         ["Replace NOT IN with IN", "Quote NULL as 'NULL' to fix it",
          "Add DISTINCT"],
         "NOT IN with NULL in the list yields unknown for every row, so "
         "nothing is returned.", "NULL poisons NOT IN."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = (products_setup(i) if "products" in code
                    else users_setup(i))
        if "orders" in code:
            setup = table("orders", "id INTEGER, user_id INTEGER, "
                                    "amount INTEGER, status TEXT",
                          [(1, 1, 50, "paid"), (2, 2, 80, "pending")])
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson3(b, L):
    idx = 2
    # -- output: single-key sort
    for i in range(9):
        setup, rows = products_setup(i + 1)
        key, wrongs = [
            ("price ASC", ["price DESC", "name ASC", "stock ASC"]),
            ("price DESC", ["price ASC", "id DESC", "name DESC"]),
            ("name ASC", ["name DESC", "price ASC", "category ASC"]),
            ("stock DESC, price ASC", ["stock ASC, price ASC",
                                       "price ASC, stock DESC",
                                       "stock DESC, price DESC"]),
        ][i % 4]
        out_sql(b, L, "out-sort", setup,
                f"SELECT name, price, stock FROM products ORDER BY {key} "
                f"LIMIT 4",
                [f"SELECT name, price, stock FROM products ORDER BY {w} "
                 f"LIMIT 4" for w in wrongs],
                f"ORDER BY {key} sorts the rows before LIMIT keeps the "
                f"first four.", "Sort first, then take the top rows.",
                df(idx, i))
    # -- output: multi-key sort
    for i in range(9):
        setup, rows = employees_setup(i)
        key, wrongs = [
            ("dept ASC, salary DESC", ["dept ASC, salary ASC",
                                       "salary DESC, dept ASC",
                                       "dept DESC, salary DESC"]),
            ("salary DESC, name ASC", ["salary ASC, name ASC",
                                       "name ASC, salary DESC",
                                       "salary DESC, name DESC"]),
            ("dept ASC, name ASC", ["name ASC, dept ASC",
                                    "dept DESC, name ASC",
                                    "dept ASC, salary DESC"]),
            ("salary ASC, id DESC", ["salary ASC, id ASC",
                                     "salary DESC, id DESC",
                                     "id DESC, salary ASC"]),
        ][i % 4]
        out_sql(b, L, "out-multisort", setup,
                f"SELECT name, dept, salary FROM employees ORDER BY {key}",
                [f"SELECT name, dept, salary FROM employees ORDER BY {w}"
                 for w in wrongs],
                "Later ORDER BY keys only break ties left by earlier keys.",
                "Sort by the first key; use the next only for ties.",
                df(idx, i + 2))
    # -- output: LIMIT / OFFSET
    for i in range(9):
        setup, rows = users_setup(i, 6)
        lim, off = [(2, 0), (2, 2), (3, 3), (1, 4)][i % 4]
        out_sql(b, L, "out-limit-offset", setup,
                f"SELECT name, age FROM users ORDER BY age DESC, id "
                f"LIMIT {lim} OFFSET {off}",
                [f"SELECT name, age FROM users ORDER BY age DESC, id "
                 f"LIMIT {lim} OFFSET {off + lim}",
                 f"SELECT name, age FROM users ORDER BY age ASC, id "
                 f"LIMIT {lim} OFFSET {off}",
                 f"SELECT name, age FROM users ORDER BY age DESC, id "
                 f"LIMIT {lim + 1} OFFSET {off}"],
                f"After sorting, OFFSET {off} skips that many rows and "
                f"LIMIT {lim} keeps the next {lim}.",
                "Sort, skip, then take.", df(idx, i + 4))
    # -- output: NULL ordering + ordinal/alias sort
    for i in range(8):
        rows = [(1, NAMES[i], 3000), (2, NAMES[(i + 1) % len(NAMES)], None),
                (3, NAMES[(i + 2) % len(NAMES)], 5000), (4, NAMES[(i + 3) % len(NAMES)], None),
                (5, NAMES[(i + 4) % len(NAMES)], 4000)]
        setup = table("employees", "id INTEGER, name TEXT, salary INTEGER",
                      rows)
        key, wrongs = [
            ("salary ASC", ["salary DESC", "name ASC", "id DESC"]),
            ("salary DESC", ["salary ASC", "name DESC", "id ASC"]),
            ("2 DESC", ["2 ASC", "1 DESC", "3 DESC"]),
            ("salary IS NULL, salary DESC",
             ["salary DESC", "salary IS NULL DESC, salary DESC",
              "salary ASC"]),
        ][i % 4]
        out_sql(b, L, "out-null-sort", setup,
                f"SELECT name, salary FROM employees ORDER BY {key}",
                [f"SELECT name, salary FROM employees ORDER BY {w}"
                 for w in wrongs],
                "In SQLite NULL is treated as smaller than any value, so it "
                "comes first in ASC and last in DESC. (Standard SQL leaves "
                "NULL placement to the database; NULLS FIRST/LAST makes it "
                "explicit where supported.)",
                "Where do NULLs sit in SQLite ordering?", df(idx, i + 1))
    # -- mc: sorting concepts
    b.facts(L, "mc-sort-facts", [
        ("Without ORDER BY, the order of rows returned by SELECT is…",
         "unspecified; the database may return them in any order",
         ["always insertion order", "always primary-key order",
          "always alphabetical"],
         "Only ORDER BY guarantees an order.", "No ORDER BY, no promise.", 1),
        ("ORDER BY price DESC, name ASC means…",
         "highest price first; equal prices sorted by name A to Z",
         ["name A to Z first, then price descending",
          "price ascending within each name",
          "both keys descending"],
         "Keys apply left to right; DESC/ASC is per key.",
         "First key dominates.", 1),
        ("What does LIMIT 10 OFFSET 20 return (with ORDER BY)?",
         "Rows 21 to 30 of the sorted result",
         ["Rows 11 to 20", "The first 10 rows after row 20 is deleted",
          "20 rows starting at row 10"],
         "OFFSET skips 20, LIMIT takes the next 10.",
         "Skip 20, take 10.", 1),
        ("ORDER BY 2 sorts by…", "the second column in the SELECT list",
         ["the column named 2", "two columns at once",
          "the second table in FROM"],
         "Ordinal positions refer to SELECT list columns.",
         "Position, not name.", 2),
        ("Can ORDER BY use a column that is not in the SELECT list?",
         "Yes, in a plain SELECT you may sort by any column of the table",
         ["No, never", "Only with DISTINCT", "Only numeric columns"],
         "Sorting keys need not be output columns (DISTINCT restricts this).",
         "Sort keys are independent.", 2),
        ("Ties in ORDER BY salary DESC with no second key are ordered…",
         "arbitrarily; add a tiebreaker such as id for a stable order",
         ["by insertion order, guaranteed", "alphabetically by name",
          "the query errors"],
         "Tie order is unspecified without more keys.",
         "Add a unique tiebreaker.", 2),
        ("In SQLite, ORDER BY salary ASC puts NULL salaries…",
         "first, because NULL counts as smaller than any value",
         ["last", "in the middle", "NULL rows are excluded"],
         "SQLite sorts NULL smallest. Other databases may differ; use "
         "NULLS FIRST/LAST where supported.",
         "NULL is smallest in SQLite.", 2),
        ("Why pair LIMIT with ORDER BY for 'top 5' queries?",
         "Without ORDER BY, 'top' is meaningless; any 5 rows may return",
         ["LIMIT requires ORDER BY syntactically",
          "ORDER BY makes LIMIT faster in all cases",
          "LIMIT alone sorts descending"],
         "LIMIT without ORDER BY takes an arbitrary subset.",
         "Top needs an order.", 1),
    ])
    # -- mc: pick the query
    goals = [
        ("the 3 most expensive products",
         "SELECT name, price FROM products ORDER BY price DESC LIMIT 3",
         ["SELECT name, price FROM products ORDER BY price ASC LIMIT 3",
          "SELECT name, price FROM products LIMIT 3 ORDER BY price DESC",
          "SELECT TOP 3 name, price FROM products ORDER BY price DESC in SQLite"]),
        ("users alphabetically by name",
         "SELECT name FROM users ORDER BY name ASC",
         ["SELECT name FROM users ORDER BY name DESC",
          "SELECT name FROM users SORT BY name",
          "SELECT name FROM users GROUP BY name DESC"]),
        ("employees by department, then highest salary first within each",
         "SELECT name, dept, salary FROM employees ORDER BY dept ASC, salary DESC",
         ["SELECT name, dept, salary FROM employees ORDER BY salary DESC, dept ASC",
          "SELECT name, dept, salary FROM employees ORDER BY dept, salary",
          "SELECT name, dept, salary FROM employees ORDER BY dept DESC, salary DESC"]),
        ("the second page of 10 products ordered by id",
         "SELECT * FROM products ORDER BY id LIMIT 10 OFFSET 10",
         ["SELECT * FROM products ORDER BY id LIMIT 10 OFFSET 1",
          "SELECT * FROM products ORDER BY id LIMIT 20 OFFSET 10",
          "SELECT * FROM products ORDER BY id PAGE 2 SIZE 10"]),
        ("the single youngest user",
         "SELECT name, age FROM users ORDER BY age ASC LIMIT 1",
         ["SELECT name, age FROM users ORDER BY age DESC LIMIT 1",
          "SELECT name, MIN(age) FROM users GROUP BY name",
          "SELECT name, age FROM users LIMIT 1"]),
        ("orders newest first, assuming bigger id means newer",
         "SELECT * FROM orders ORDER BY id DESC",
         ["SELECT * FROM orders ORDER BY id ASC",
          "SELECT * FROM orders ORDER BY amount DESC",
          "SELECT * FROM orders REVERSE"],
         ),
        ("products by category A-Z, then price low to high",
         "SELECT name, category, price FROM products ORDER BY category ASC, price ASC",
         ["SELECT name, category, price FROM products ORDER BY price ASC, category ASC",
          "SELECT name, category, price FROM products ORDER BY category DESC, price ASC",
          "SELECT name, category, price FROM products ORDER BY category, price DESC"]),
        ("the 5 cheapest in-stock products",
         "SELECT name, price FROM products WHERE stock > 0 ORDER BY price ASC LIMIT 5",
         ["SELECT name, price FROM products ORDER BY price ASC LIMIT 5 WHERE stock > 0",
          "SELECT name, price FROM products WHERE stock > 0 ORDER BY price DESC LIMIT 5",
          "SELECT name, price FROM products WHERE stock >= 0 ORDER BY price ASC LIMIT 5"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-sort", f"Which query returns {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Check clause order: WHERE, then ORDER BY, then LIMIT.",
             df(idx, i + 3))
    # -- mc: scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A leaderboard sometimes swaps two players with equal scores "
         "between refreshes. The fix is…",
         "Add a deterministic tiebreaker, e.g. ORDER BY score DESC, id ASC",
         ["Add DISTINCT", "Sort in the application by score only",
          "Use LIMIT without ORDER BY"],
         "Unspecified tie order causes the flicker; a unique tiebreaker "
         "stabilizes it.", "Break ties deterministically.", 2),
        ("Page 1 shows items 1-20, page 2 repeats item 20. With LIMIT 20, "
         "page 2 should use…", "OFFSET 20",
         ["OFFSET 19", "OFFSET 21", "OFFSET 2"],
         "Page n (size 20) starts at offset (n-1)*20 = 20.",
         "Offset counts skipped rows.", 1),
        ("A 'recent orders' widget must show the latest 5. Best query shape?",
         "ORDER BY created_at DESC, id DESC LIMIT 5",
         ["LIMIT 5 with no ORDER BY", "ORDER BY created_at ASC LIMIT 5",
          "ORDER BY amount DESC LIMIT 5"],
         "Sort newest first (id breaks timestamp ties), then limit.",
         "Newest first, then take five.", 2),
        ("Sorting names gives 'Zara' before 'adam' in your database. Why?",
         "The collation sorts uppercase before lowercase (byte order)",
         ["ORDER BY is broken for text", "Names must be quoted to sort",
          "DESC was used implicitly"],
         "Text order follows collation; case-insensitive collations or "
         "LOWER(name) change it.", "Collation decides text order.", 2),
        ("You need products sorted by price but NULL prices last in SQLite. "
         "Use…", "ORDER BY price IS NULL, price ASC",
         ["ORDER BY price ASC", "ORDER BY price DESC",
          "WHERE price IS NOT NULL ORDER BY price"],
         "price IS NULL is 0 for priced rows and 1 for NULLs, pushing "
         "NULLs last; filtering them out would lose rows.",
         "Sort by is-null flag first.", 2),
        ("An export must be byte-identical between runs. The query needs…",
         "ORDER BY on a unique key (or keys that together are unique)",
         ["SELECT DISTINCT", "LIMIT with OFFSET",
          "ORDER BY on a non-unique column only"],
         "Only a total order guarantees identical output.",
         "Unique sort key, stable output.", 2),
        ("Why can ORDER BY RAND() LIMIT 1 be slow on a huge table?",
         "It typically assigns a random value to every row and sorts them all",
         ["RAND() locks the table", "LIMIT forces a full backup",
          "Random ordering disables indexes permanently"],
         "Sorting the whole table to pick one row is expensive at scale.",
         "It sorts everything.", 2),
    ])
    # -- tf
    b.truths(L, "tf-sort", [
        ("Rows come back in insertion order if ORDER BY is omitted.", False,
         "Order without ORDER BY is unspecified, even if it often looks "
         "like insertion order.", "No ORDER BY, no guarantee.", 1),
        ("ASC is the default direction in ORDER BY.", True,
         "ORDER BY price means ascending.", "Default is ascending.", 1),
        ("LIMIT 5 OFFSET 5 returns the 6th to 10th rows of the sorted result.",
         True, "Skip five, take five.", "Skip, then take.", 1),
        ("ORDER BY can sort by an expression, e.g. ORDER BY price * stock DESC.",
         True, "Any expression can be a sort key.", "Expressions allowed.", 2),
        ("With ORDER BY a, b, b decides the order only where a ties.", True,
         "Later keys break ties.", "Left key dominates.", 1),
        ("Text sorting is identical in every database and collation.", False,
         "Collation (case, accents, locale) changes text order.",
         "Collation matters.", 2),
        ("ORDER BY name DESC LIMIT 1 gives the alphabetically last name.", True,
         "Descending order puts the last name first; LIMIT 1 keeps it.",
         "Reverse, then take one.", 1),
        ("Adding ORDER BY id to a paginated query prevents rows repeating or "
         "vanishing between pages when the main sort key has ties.", True,
         "A unique tiebreaker makes page boundaries stable.",
         "Stable pages need total order.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT name FROM products LIMIT 3 ORDER BY price DESC;",
         "Move ORDER BY before LIMIT: ... ORDER BY price DESC LIMIT 3",
         ["Remove LIMIT", "Replace LIMIT with TOP",
          "Quote price"],
         "Clause order is ORDER BY then LIMIT.", "Sort before limiting."),
        ("SELECT name, price FROM products ORDER BY price DESCENDING;",
         "Use DESC: ORDER BY price DESC",
         ["Use DOWN", "Use ORDER BY price REVERSE",
          "Remove ORDER BY"],
         "The keyword is DESC (or ASC).", "Short keyword."),
        ("SELECT name FROM users ORDER BY age DESC LIMIT -1;",
         "LIMIT must be non-negative here; use a positive count (SQLite treats negative LIMIT as no limit, which is rarely intended)",
         ["Quote -1", "Move LIMIT before ORDER BY",
          "Replace DESC with ASC"],
         "A negative limit is a footgun; in SQLite it means unlimited.",
         "Check the limit value."),
        ("SELECT name, salary FROM employees ORDER BY salary DESC, salary ASC;",
         "Remove the redundant second key; it can never break a tie the first key left",
         ["Swap the keys", "Add DISTINCT", "Quote salary"],
         "The same column twice adds nothing.", "Duplicate sort key."),
        ("SELECT * FROM products ORDER BY category, price DESC LIMIT 10 OFFSET 10;",
         "Nothing is wrong; this is page 2 of a category/price ordering",
         ["OFFSET must come before LIMIT in SQLite",
          "category needs ASC written out",
          "Two sort keys require GROUP BY"],
         "Mixed directions and OFFSET after LIMIT are valid.",
         "Verify before fixing."),
        ("SELECT name FROM users WHERE age > 18 ORDER BY name LIMIT 5 OFFSET;",
         "OFFSET needs a number: ... LIMIT 5 OFFSET 5 (for page 2)",
         ["Remove ORDER BY", "Replace OFFSET with SKIP in SQLite",
          "Quote OFFSET"],
         "OFFSET without a value is a syntax error.",
         "Offset of how many?"),
        ("SELECT name, price FROM products ORDER BY 3;",
         "There is no third column; sort by price: ORDER BY 2 (or ORDER BY price)",
         ["Add a third table", "Use ORDER BY '3'",
          "Remove the SELECT list"],
         "Ordinal 3 exceeds the two output columns.",
         "Count the output columns."),
        ("SELECT name FROM employees ORDER BY dept ASC salary DESC;",
         "Add a comma: ORDER BY dept ASC, salary DESC",
         ["Remove ASC", "Replace salary with 'salary'",
          "Move dept into WHERE"],
         "Sort keys are comma-separated.", "Missing comma again."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = (products_setup(i) if "products" in code
                    else employees_setup(i) if "employees" in code
                    else users_setup(i))
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson4(b, L):
    idx = 3
    # -- output: COUNT variants
    for i in range(9):
        rows = [(1, NAMES[i], CITIES[i % 6]), (2, NAMES[(i + 1) % len(NAMES)], None),
                (3, NAMES[(i + 2) % len(NAMES)], CITIES[i % 6]), (4, NAMES[(i + 3) % len(NAMES)], None),
                (5, NAMES[(i + 4) % len(NAMES)], CITIES[(i + 3) % 6]),
                (6, NAMES[(i + 5) % len(NAMES)], CITIES[i % 6])]
        setup = table("users", "id INTEGER, name TEXT, city TEXT", rows)
        expr, wrongs = [
            ("COUNT(*)", ["COUNT(city)", "COUNT(DISTINCT city)",
                          "COUNT(*) - 1"]),
            ("COUNT(city)", ["COUNT(*)", "COUNT(DISTINCT city)",
                             "COUNT(name)"]),
            ("COUNT(DISTINCT city)", ["COUNT(city)", "COUNT(*)",
                                      "COUNT(DISTINCT name)"]),
            ("COUNT(*) - COUNT(city)", ["COUNT(city)", "COUNT(*)",
                                        "COUNT(DISTINCT city)"]),
        ][i % 4]
        out_sql(b, L, "out-count", setup,
                f"SELECT {expr} AS n FROM users",
                [f"SELECT {w} AS n FROM users" for w in wrongs],
                "COUNT(*) counts rows; COUNT(col) skips NULLs; "
                "COUNT(DISTINCT col) counts distinct non-NULL values.",
                "Which values does this COUNT skip?", df(idx, i))
    # -- output: SUM/AVG/MIN/MAX
    for i in range(9):
        setup, rows = products_setup(i + 2)
        expr, wrongs = [
            ("SUM(price)", ["AVG(price)", "SUM(stock)", "MAX(price)"]),
            ("ROUND(AVG(price), 1)", ["SUM(price)", "AVG(stock)",
                                      "MIN(price)"]),
            ("MIN(price), MAX(price)", ["MAX(price), MIN(price)",
                                        "MIN(stock), MAX(stock)",
                                        "AVG(price), SUM(price)"]),
            ("SUM(price * stock)", ["SUM(price) * SUM(stock)",
                                    "SUM(price + stock)", "AVG(price)"]),
        ][i % 4]
        out_sql(b, L, "out-aggregates", setup,
                f"SELECT {expr} FROM products",
                [f"SELECT {w} FROM products" for w in wrongs],
                "Aggregates collapse the whole table (no GROUP BY) into one "
                "summary row.", "One row out, computed over all rows.",
                df(idx, i + 2))
    # -- output: aggregate with WHERE
    for i in range(9):
        setup, urows, orows = orders_setup(i)
        cond, wrongs = [
            ("status = 'paid'", ["status = 'pending'", "1 = 1",
                                 "status <> 'paid'"]),
            ("amount > 100", ["amount >= 100", "amount < 100", "1 = 1"]),
            ("status <> 'paid'", ["status = 'paid'", "1 = 1",
                                  "amount > 100"]),
            ("amount BETWEEN 50 AND 150",
             ["amount > 50 AND amount < 150", "1 = 1", "amount >= 150"]),
        ][i % 4]
        out_sql(b, L, "out-agg-where", setup,
                f"SELECT COUNT(*), SUM(amount) FROM orders WHERE {cond}",
                [f"SELECT COUNT(*), SUM(amount) FROM orders WHERE {w}"
                 for w in wrongs],
                "WHERE filters rows first; aggregates then summarize only "
                "the surviving rows.", "Filter, then summarize.",
                df(idx, i + 4))
    # -- output: empty-set aggregates
    for i in range(8):
        setup, rows = products_setup(i)
        expr, wrongs = [
            ("COUNT(*)", ["SUM(price)", "AVG(price)", "MAX(price)"]),
            ("SUM(price)", ["COUNT(*)", "MIN(price)", "COUNT(price)"]),
            ("AVG(price)", ["COUNT(*)", "SUM(price)", "COUNT(DISTINCT price)"]),
            ("COUNT(*), SUM(price)", ["SUM(price), COUNT(*)",
                                      "COUNT(*), COUNT(price)",
                                      "AVG(price), SUM(price)"]),
        ][i % 4]
        out_sql(b, L, "out-agg-empty", setup,
                f"SELECT {expr} FROM products WHERE price > 100000",
                [f"SELECT {w} FROM products WHERE price > 100000"
                 for w in wrongs],
                "Over zero rows COUNT gives 0, but SUM/AVG/MIN/MAX give "
                "NULL (unknown), and the query still returns one row.",
                "Empty set: count is 0, others NULL.", df(idx, i + 1))
    # -- mc: aggregate table
    aggs = [
        ("COUNT(*)", "the number of rows, including rows with NULLs",
         ["the number of non-NULL values in the first column",
          "the sum of all numeric columns", "the number of distinct rows"]),
        ("SUM(amount)", "the total of amount over the selected rows, ignoring NULLs",
         ["the average amount", "the count of amounts",
          "the largest amount"]),
        ("AVG(price)", "the mean of non-NULL prices (SUM divided by COUNT(price))",
         ["SUM(price) divided by COUNT(*) always, even with NULLs",
          "the middle price", "the most common price"]),
        ("MIN(created_at)", "the earliest timestamp among selected rows",
         ["the smallest id", "the first row inserted, guaranteed",
          "the count of distinct dates"]),
        ("MAX(salary)", "the highest salary among selected rows",
         ["the salary of the last row", "the sum of top salaries",
          "the most frequent salary"]),
        ("COUNT(DISTINCT city)", "how many different non-NULL cities appear",
         ["how many rows have a city", "how many cities are NULL",
          "the total rows minus duplicates of every column"]),
        ("TOTAL(amount) in SQLite", "like SUM but returns 0.0 instead of NULL for no rows",
         ["the count of amounts", "a running total per row",
          "the maximum amount"]),
        ("GROUP_CONCAT(name) in SQLite", "all names joined into one string",
         ["the longest name", "names counted per group",
          "the first name alphabetically"]),
    ]
    for i, (token, correct, wrong) in enumerate(aggs):
        b.mc(L, "mc-aggregates", f"What does {token} compute?", correct,
             wrong, f"{token} computes {correct}.",
             "Recall each aggregate's job.", df(idx, i))
    # -- mc: pick the query
    goals = [
        ("how many orders exist in total",
         "SELECT COUNT(*) FROM orders",
         ["SELECT SUM(*) FROM orders", "SELECT COUNT(orders) FROM orders",
          "SELECT TOTAL(*) FROM orders"]),
        ("total revenue from paid orders",
         "SELECT SUM(amount) FROM orders WHERE status = 'paid'",
         ["SELECT COUNT(amount) FROM orders WHERE status = 'paid'",
          "SELECT SUM(amount) FROM orders WHERE status <> 'paid'",
          "SELECT AVG(amount) FROM orders WHERE status = 'paid'"]),
        ("the average product price, rounded to 2 decimals",
         "SELECT ROUND(AVG(price), 2) FROM products",
         ["SELECT AVG(ROUND(price, 2)) FROM products WHERE price IS NULL",
          "SELECT SUM(price) / COUNT(*) FROM products",
          "SELECT ROUND(SUM(price), 2) FROM products"]),
        ("how many different cities users come from",
         "SELECT COUNT(DISTINCT city) FROM users",
         ["SELECT COUNT(city) FROM users",
          "SELECT DISTINCT COUNT(city) FROM users",
          "SELECT COUNT(*) FROM users GROUP BY city"]),
        ("the most expensive product's price",
         "SELECT MAX(price) FROM products",
         ["SELECT price FROM products ORDER BY price LIMIT 1",
          "SELECT TOP(price) FROM products",
          "SELECT SUM(price) FROM products WHERE price = MAX(price)"]),
        ("how many users have no city recorded",
         "SELECT COUNT(*) FROM users WHERE city IS NULL",
         ["SELECT COUNT(city) FROM users WHERE city IS NULL",
          "SELECT COUNT(*) - COUNT(*) FROM users",
          "SELECT SUM(city) FROM users WHERE city IS NULL"]),
        ("total units in stock across all products",
         "SELECT SUM(stock) FROM products",
         ["SELECT COUNT(stock) FROM products",
          "SELECT AVG(stock) FROM products",
          "SELECT MAX(stock) FROM products"]),
        ("the cheapest and priciest product in one row",
         "SELECT MIN(price), MAX(price) FROM products",
         ["SELECT MIN(price) AND MAX(price) FROM products",
          "SELECT price FROM products ORDER BY price LIMIT 2",
          "SELECT MINMAX(price) FROM products"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-agg", f"Which query finds {goal}?", correct, wrong,
             f"The query is: {correct}.",
             "Match aggregate + filter to the goal.", df(idx, i + 3))
    # -- mc facts: aggregate semantics
    b.facts(L, "mc-agg-facts", [
        ("SUM over a column containing NULLs…",
         "ignores the NULL rows (unless all are NULL, giving NULL)",
         ["treats NULL as 0 and always returns a number",
          "returns NULL if any NULL exists", "errors"],
         "Aggregates skip NULL inputs; all-NULL gives NULL for SUM.",
         "NULLs are skipped, not zeroed.", 2),
        ("AVG(price) where some prices are NULL equals…",
         "SUM(price) / COUNT(price)",
         ["SUM(price) / COUNT(*)", "SUM(price) / COUNT(DISTINCT price)",
          "the median price"],
         "AVG divides by the count of non-NULL values.",
         "Denominator skips NULLs too.", 2),
        ("SELECT COUNT(*) FROM t WHERE false-condition returns…",
         "one row containing 0",
         ["zero rows", "one row containing NULL", "an error"],
         "An aggregate without GROUP BY always returns exactly one row.",
         "One summary row, always.", 2),
        ("Why can SELECT name, MAX(salary) FROM employees mislead?",
         "name comes from an arbitrary row (SQLite picks a row with the max, standard SQL rejects the mix)",
         ["MAX returns the name too", "It returns every name",
          "It always errors in SQLite"],
         "Mixing bare columns with aggregates is invalid in standard SQL; "
         "SQLite's bare-column-with-MAX is a special extension.",
         "Bare columns plus aggregates are trouble.", 3),
        ("COALESCE(SUM(amount), 0) is used to…",
         "turn a NULL total (no matching rows) into 0 for display",
         ["round the total", "count the rows instead",
          "ignore negative amounts"],
         "COALESCE returns the first non-NULL argument.",
         "Fallback for NULL.", 2),
        ("COUNT(1) versus COUNT(*)…",
         "both count rows; COUNT(*) is the idiomatic spelling",
         ["COUNT(1) counts only rows where the first column is 1",
          "COUNT(*) is slower in modern databases as a rule",
          "COUNT(1) skips NULL rows"],
         "A constant argument is non-NULL for every row.",
         "Same count, clearer spelling wins.", 2),
        ("Which aggregate can take DISTINCT in standard SQL?",
         "COUNT(DISTINCT x), and also SUM/AVG(DISTINCT x)",
         ["Only COUNT", "MAX(DISTINCT x) changes the result",
          "None; DISTINCT belongs after SELECT only"],
         "DISTINCT inside aggregates deduplicates inputs first.",
         "Distinct inputs, then aggregate.", 3),
        ("Integer division trap: in SQLite, SELECT AVG(x) vs SUM(x)/COUNT(x) with integer x…",
         "AVG returns a float; SUM/COUNT of integers truncates in SQLite",
         ["both always return floats", "both truncate",
          "AVG truncates, division does not"],
         "SQLite integer division truncates; AVG is floating point. "
         "Cast to REAL for manual averages.",
         "Watch integer division.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A dashboard shows 'total sales: (blank)' on days with no orders. "
         "The query uses SUM(amount). Fix for display?",
         "COALESCE(SUM(amount), 0)",
         ["COUNT(amount)", "SUM(amount) WHERE amount IS NOT NULL",
          "AVG(amount)"],
         "SUM of no rows is NULL; COALESCE substitutes 0.",
         "Blank means NULL total.", 2),
        ("Average rating looks too low because unrated items (NULL) should "
         "not count. AVG(rating) already…",
         "excludes NULLs from both sum and count, so it is correct as-is",
         ["counts NULL as 0, so filter rating > 0",
          "errors on NULL", "needs COUNT(*) in the denominator"],
         "AVG skips NULL inputs entirely.",
         "AVG already skips NULL.", 2),
        ("You need the number of orders and their total in one query. Use…",
         "SELECT COUNT(*), SUM(amount) FROM orders",
         ["Two SELECTs joined by AND",
          "SELECT COUNT(SUM(amount)) FROM orders",
          "SELECT COUNT(*) + SUM(amount) FROM orders"],
         "Multiple aggregates can share one SELECT.",
         "Side by side in one SELECT.", 1),
        ("'How many users signed up per day?' cannot be answered by a plain "
         "COUNT(*) because…",
         "it needs GROUP BY day to produce one count per day",
         ["COUNT(*) only works on one day", "dates cannot be counted",
          "WHERE must filter each day separately in 365 queries"],
         "Per-group counts need grouping (next lesson).",
         "One count per group = GROUP BY.", 2),
        ("A report's total revenue double-counts because the query joined "
         "orders to order_items and summed orders.amount. The core issue is…",
         "the join multiplied each order row once per item, inflating SUM",
         ["SUM cannot be used with JOIN", "amount should be AVG",
          "DISTINCT is missing from SELECT"],
         "Fan-out joins inflate aggregates over the 'one' side.",
         "Join fan-out inflates sums.", 3),
        ("Checking 'does any product cost over 500?' efficiently: use…",
         "SELECT COUNT(*) FROM products WHERE price > 500, or EXISTS",
         ["SELECT MAX(price) and compare in app code only",
          "SELECT * and count in the app", "SUM(price) > 500"],
         "A filtered count or EXISTS answers existence without hauling rows.",
         "Count matches, don't fetch all.", 2),
        ("Finance wants revenue excluding refunds (negative amounts) and "
         "including only paid orders. Query core?",
         "SUM(amount) WHERE status = 'paid' AND amount > 0",
         ["SUM(amount) WHERE status = 'paid' OR amount > 0",
          "AVG(amount) WHERE status = 'paid'",
          "SUM(ABS(amount)) WHERE status = 'paid'"],
         "Both filters apply before summing.",
         "Filter first, then sum.", 2),
    ])
    # -- tf
    b.truths(L, "tf-agg", [
        ("COUNT(*) counts rows even if every column is NULL.", True,
         "COUNT(*) counts rows, not values.", "Rows, not values.", 1),
        ("SUM(amount) over zero matching rows returns 0.", False,
         "It returns NULL; wrap in COALESCE for 0.",
         "Empty sum is NULL.", 2),
        ("AVG ignores NULL values.", True,
         "NULLs are excluded from sum and count.", "NULLs skipped.", 1),
        ("An aggregate query without GROUP BY returns exactly one row.", True,
         "The whole filtered set is one group.", "One group, one row.", 2),
        ("COUNT(DISTINCT city) counts NULL as one distinct city.", False,
         "DISTINCT aggregates ignore NULL.", "NULL never counts.", 2),
        ("MIN and MAX work on text and dates, not only numbers.", True,
         "Any orderable type works, per collation for text.",
         "Orderable types qualify.", 1),
        ("WHERE COUNT(*) > 5 is a valid way to filter by group size.", False,
         "Aggregates cannot go in WHERE; that is HAVING's job.",
         "Aggregates belong after grouping.", 2),
        ("SUM(price * stock) equals SUM(price) * SUM(stock).", False,
         "Per-row products summed differ from product of sums.",
         "Multiply per row first.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT COUNT(*) FROM orders WHERE SUM(amount) > 100;",
         "Aggregates cannot be in WHERE; filter rows first, e.g. WHERE amount > 100, or use HAVING with GROUP BY",
         ["Quote SUM(amount)", "Replace COUNT with SUM",
          "Move WHERE after a semicolon"],
         "WHERE runs before aggregation.", "Wrong clause for aggregates."),
        ("SELECT SUM(amount) AS total FROM orders ORDER BY total WHERE status = 'paid';",
         "Move WHERE before ORDER BY: ... WHERE status = 'paid' ORDER BY total",
         ["Remove the alias", "Replace SUM with COUNT",
          "Quote 'paid' differently"],
         "Clause order: WHERE, then ORDER BY.", "WHERE comes earlier."),
        ("SELECT COUNT(city) FROM users WHERE city IS NULL;",
         "COUNT(city) counts non-NULL cities, so this is always 0; use COUNT(*)",
         ["Use SUM(city)", "Remove WHERE", "Use COUNT(DISTINCT city)"],
         "Counting the very column filtered to NULL gives 0.",
         "COUNT(col) skips NULLs."),
        ("SELECT AVG(price) FROM products WHERE category = audio;",
         "Quote the string: WHERE category = 'audio'",
         ["Replace AVG with SUM", "Remove WHERE",
          "Use category == 'audio' in standard SQL"],
         "Unquoted audio is a column name.", "Strings need quotes."),
        ("SELECT MAX(price), name FROM products;",
         "In standard SQL this mixes an aggregate with a bare column; use a subquery/ORDER BY ... LIMIT 1 to get the priciest product",
         ["Add DISTINCT", "Swap the columns", "Quote name"],
         "Bare columns with aggregates are invalid in standard SQL "
         "(SQLite has a narrow MAX/MIN exception).",
         "Which name would it even pick?"),
        ("SELECT SUM(amount) FROM orders WHERE status = 'paid' AND status = 'shipped';",
         "A status cannot be both; use IN ('paid', 'shipped')",
         ["Replace SUM with COUNT", "Add GROUP BY status",
          "Quote amount"],
         "AND of two different equalities on one column matches nothing.",
         "Both at once is impossible."),
        ("SELECT COUNT(*) AS n FROM users ORDER BY n;",
         "Nothing is wrong; ordering a single aggregate row by its alias is valid (if pointless)",
         ["Aliases cannot be used in ORDER BY",
          "COUNT(*) needs a GROUP BY", "n must be quoted"],
         "Valid SQL, one row out.", "Check before fixing."),
        ("SELECT TOTAL(price) FROM products;",
         "TOTAL is SQLite-specific; portable SQL uses SUM(price) (with COALESCE if 0 is wanted)",
         ["TOTAL needs DISTINCT", "Replace FROM with IN",
          "Add WHERE price > 0 to make TOTAL standard"],
         "TOTAL exists in SQLite but is not standard SQL.",
         "Dialect-specific function."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "products" in code:
            setup, _ = products_setup(i)
        elif "orders" in code:
            setup, _, _ = orders_setup(i)
        else:
            setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson5(b, L):
    idx = 4
    # -- output: group counts
    for i in range(9):
        setup, rows = employees_setup(i)
        agg, wrongs = [
            ("COUNT(*)", ["SUM(salary)", "COUNT(DISTINCT salary)",
                          "AVG(salary)"]),
            ("SUM(salary)", ["COUNT(*)", "AVG(salary)", "MAX(salary)"]),
            ("ROUND(AVG(salary))", ["SUM(salary)", "MIN(salary)",
                                    "COUNT(*)"]),
            ("MIN(salary), MAX(salary)",
             ["MAX(salary), MIN(salary)", "SUM(salary), COUNT(*)",
              "AVG(salary), SUM(salary)"]),
        ][i % 4]
        out_sql(b, L, "out-group-agg", setup,
                f"SELECT dept, {agg} FROM employees GROUP BY dept "
                f"ORDER BY dept",
                [f"SELECT dept, {w} FROM employees GROUP BY dept "
                 f"ORDER BY dept" for w in wrongs] +
                [f"SELECT {agg} FROM employees"],
                "GROUP BY dept makes one group per department; the "
                "aggregate is computed within each group.",
                "One output row per group.", df(idx, i))
    # -- output: group by with where
    for i in range(9):
        setup, rows = products_setup(i + 3)
        cond, wrongs = [
            ("stock > 0", ["stock >= 0", "1 = 1", "stock = 0"]),
            ("price >= 50", ["price > 50", "1 = 1", "price < 50"]),
            ("category <> 'audio'", ["category = 'audio'", "1 = 1",
                                     "stock > 0"]),
            ("price < 150", ["price <= 150", "1 = 1", "price >= 150"]),
        ][i % 4]
        out_sql(b, L, "out-group-where", setup,
                f"SELECT category, COUNT(*), SUM(stock) FROM products "
                f"WHERE {cond} GROUP BY category ORDER BY category",
                [f"SELECT category, COUNT(*), SUM(stock) FROM products "
                 f"WHERE {w} GROUP BY category ORDER BY category"
                 for w in wrongs],
                "WHERE removes rows before grouping, so groups only contain "
                "surviving rows (a group can disappear entirely).",
                "Filter rows, then group.", df(idx, i + 2))
    # -- output: group by expression / multiple keys
    for i in range(8):
        setup, urows, orows = orders_setup(i + 1)
        queries = [
            ("SELECT status, COUNT(*) FROM orders GROUP BY status "
             "ORDER BY status",
             ["SELECT status, COUNT(*) FROM orders GROUP BY user_id "
              "ORDER BY status",
              "SELECT COUNT(*) FROM orders",
              "SELECT status, SUM(amount) FROM orders GROUP BY status "
              "ORDER BY status"]),
            ("SELECT user_id, COUNT(*), SUM(amount) FROM orders "
             "GROUP BY user_id ORDER BY user_id",
             ["SELECT user_id, COUNT(*) FROM orders GROUP BY status "
              "ORDER BY user_id",
              "SELECT COUNT(*), SUM(amount) FROM orders",
              "SELECT user_id, SUM(amount) FROM orders GROUP BY user_id "
              "ORDER BY user_id DESC"]),
            ("SELECT user_id, status, COUNT(*) FROM orders "
             "GROUP BY user_id, status ORDER BY user_id, status",
             ["SELECT user_id, status, COUNT(*) FROM orders "
              "GROUP BY user_id ORDER BY user_id, status",
              "SELECT status, COUNT(*) FROM orders GROUP BY status "
              "ORDER BY status",
              "SELECT user_id, COUNT(*) FROM orders GROUP BY user_id "
              "ORDER BY user_id"]),
            ("SELECT amount > 100 AS big, COUNT(*) FROM orders "
             "GROUP BY amount > 100 ORDER BY big",
             ["SELECT amount > 100 AS big, COUNT(*) FROM orders "
              "GROUP BY status ORDER BY big",
              "SELECT COUNT(*) FROM orders WHERE amount > 100",
              "SELECT big, COUNT(*) FROM orders GROUP BY amount "
              "ORDER BY big"]),
        ]
        query, wrongs = queries[i % 4]
        out_sql(b, L, "out-group-keys", setup, query, wrongs,
                "Grouping keys define the buckets: one row per distinct "
                "combination of key values.",
                "Count the distinct key combinations.", df(idx, i + 4))
    # -- output: NULL group + distinct count per group
    for i in range(8):
        rows = [(1, NAMES[i], CITIES[i % 6]), (2, NAMES[(i + 1) % len(NAMES)], None),
                (3, NAMES[(i + 2) % len(NAMES)], CITIES[i % 6]), (4, NAMES[(i + 3) % len(NAMES)], None),
                (5, NAMES[(i + 4) % len(NAMES)], CITIES[(i + 2) % 6]),
                (6, NAMES[(i + 5) % len(NAMES)], CITIES[i % 6])]
        setup = table("users", "id INTEGER, name TEXT, city TEXT", rows)
        query, wrongs = [
            ("SELECT city, COUNT(*) FROM users GROUP BY city ORDER BY city",
             ["SELECT city, COUNT(*) FROM users WHERE city IS NOT NULL "
              "GROUP BY city ORDER BY city",
              "SELECT COUNT(*) FROM users",
              "SELECT city, COUNT(DISTINCT name) FROM users "
              "GROUP BY city ORDER BY city DESC"]),
            ("SELECT city, COUNT(name) FROM users GROUP BY city "
             "ORDER BY COUNT(*) DESC, city",
             ["SELECT city, COUNT(*) FROM users GROUP BY city ORDER BY city",
              "SELECT COUNT(*) FROM users GROUP BY city",
              "SELECT city, SUM(id) FROM users GROUP BY city ORDER BY city"]),
        ][i % 2]
        out_sql(b, L, "out-group-null", setup, query, wrongs,
                "For GROUP BY, all NULLs form a single group of their own, "
                "unlike comparisons where NULL never equals NULL.",
                "NULLs group together.", df(idx, i + 1))
    # -- mc facts
    b.facts(L, "mc-group-facts", [
        ("GROUP BY dept produces…",
         "one output row per distinct dept value",
         ["one row per employee, sorted by dept",
          "a single row for the whole table",
          "one row per dept only if HAVING is present"],
         "Each distinct key value becomes one group/row.",
         "Distinct keys = rows out.", 1),
        ("In SELECT dept, name, COUNT(*) ... GROUP BY dept, standard SQL says…",
         "invalid: name is neither grouped nor aggregated",
         ["name is the first employee in each dept, guaranteed",
          "name becomes a list of names", "COUNT(*) counts names only"],
         "Selected columns must be grouping keys or aggregates (or "
         "functionally dependent on a key).",
         "Group keys or aggregates only.", 2),
        ("WHERE and GROUP BY order of operations:",
         "WHERE filters rows first, then GROUP BY groups the survivors",
         ["GROUP BY first, then WHERE filters groups",
          "They run simultaneously", "WHERE runs after aggregates"],
         "Logical order: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY.",
         "WHERE before grouping.", 2),
        ("GROUP BY city where some cities are NULL…",
         "all NULL cities form one group",
         ["each NULL is its own group", "NULL rows are dropped",
          "the query errors"],
         "Grouping treats NULLs as one bucket.",
         "One NULL bucket.", 2),
        ("SELECT category, COUNT(*) FROM products GROUP BY category "
         "ORDER BY COUNT(*) DESC gives…",
         "categories from most to fewest products",
         ["categories alphabetically", "products sorted by count",
          "only the largest category"],
         "ORDER BY can sort by an aggregate.",
         "Sort groups by their count.", 2),
        ("Grouping by two columns, GROUP BY dept, city, creates groups for…",
         "each distinct (dept, city) pair",
         ["dept first, then city separately in two result sets",
          "only rows where dept equals city",
          "the larger of the two columns"],
         "The pair is the key.", "Pairs are the buckets.", 2),
        ("An aggregate query with GROUP BY over zero rows returns…",
         "zero rows (no groups exist)",
         ["one row with COUNT 0", "one row of NULLs", "an error"],
         "Unlike ungrouped aggregates, grouped ones return no rows when "
         "nothing matches.", "No rows, no groups.", 3),
        ("Why might GROUP BY use an index or a sort internally?",
         "To bring rows with equal keys together efficiently",
         ["To delete duplicates permanently", "To lock the table",
          "GROUP BY always requires an index"],
         "Hashing or sorting gathers each group; indexes can pre-sort.",
         "Gather equal keys.", 3),
    ])
    # -- mc pick query
    goals = [
        ("number of employees per department",
         "SELECT dept, COUNT(*) FROM employees GROUP BY dept",
         ["SELECT dept, COUNT(*) FROM employees",
          "SELECT COUNT(*) FROM employees ORDER BY dept",
          "SELECT dept FROM employees GROUP BY COUNT(*)"]),
        ("total sales amount per order status",
         "SELECT status, SUM(amount) FROM orders GROUP BY status",
         ["SELECT status, SUM(amount) FROM orders",
          "SELECT SUM(amount) FROM orders GROUP BY amount",
          "SELECT status, COUNT(amount) FROM orders GROUP BY status"]),
        ("average price per product category",
         "SELECT category, AVG(price) FROM products GROUP BY category",
         ["SELECT category, AVG(price) FROM products",
          "SELECT AVG(price) FROM products GROUP BY price",
          "SELECT category, SUM(price) FROM products GROUP BY category"]),
        ("orders per user, biggest customers first",
         "SELECT user_id, COUNT(*) AS n FROM orders GROUP BY user_id ORDER BY n DESC",
         ["SELECT user_id, COUNT(*) AS n FROM orders ORDER BY n DESC",
          "SELECT user_id, COUNT(*) AS n FROM orders GROUP BY n ORDER BY user_id",
          "SELECT user_id FROM orders GROUP BY user_id ORDER BY COUNT(*) ASC"]),
        ("users per city, ignoring users with no city",
         "SELECT city, COUNT(*) FROM users WHERE city IS NOT NULL GROUP BY city",
         ["SELECT city, COUNT(*) FROM users GROUP BY city WHERE city IS NOT NULL",
          "SELECT city, COUNT(city) FROM users GROUP BY city",
          "SELECT city, COUNT(*) FROM users GROUP BY city IS NOT NULL"]),
        ("highest salary in each department",
         "SELECT dept, MAX(salary) FROM employees GROUP BY dept",
         ["SELECT dept, MAX(salary) FROM employees",
          "SELECT MAX(salary) FROM employees GROUP BY salary",
          "SELECT dept, salary FROM employees ORDER BY salary DESC LIMIT 1"]),
        ("how many products in each category are in stock",
         "SELECT category, COUNT(*) FROM products WHERE stock > 0 GROUP BY category",
         ["SELECT category, COUNT(*) FROM products GROUP BY category WHERE stock > 0",
          "SELECT category, SUM(stock) FROM products GROUP BY category",
          "SELECT category, COUNT(stock) FROM products GROUP BY category"]),
        ("revenue per user from paid orders only",
         "SELECT user_id, SUM(amount) FROM orders WHERE status = 'paid' GROUP BY user_id",
         ["SELECT user_id, SUM(amount) FROM orders GROUP BY user_id WHERE status = 'paid'",
          "SELECT user_id, SUM(amount) FROM orders WHERE status = 'paid'",
          "SELECT status, SUM(amount) FROM orders GROUP BY user_id"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-group", f"Which query finds the {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Key column in SELECT and GROUP BY; aggregate beside it.",
             df(idx, i + 3))
    # -- mc: expression grouping / rollup concepts
    b.facts(L, "mc-group-advanced", [
        ("GROUP BY substr(created_at, 1, 7) groups orders by…",
         "year-month, e.g. '2026-12'",
         ["day of month", "the first 7 orders", "hour of day"],
         "Grouping by an expression buckets by its value.",
         "The expression is the key.", 2),
        ("SELECT price > 100 AS expensive, COUNT(*) FROM products "
         "GROUP BY expensive — in SQLite this…",
         "works: grouping by the output alias/expression (0/1 buckets)",
         ["always errors in every database",
          "groups by the text 'expensive'", "counts only expensive rows"],
         "SQLite allows grouping by alias; standard SQL would repeat the "
         "expression.", "Boolean buckets 0 and 1.", 3),
        ("What does GROUP BY () (empty grouping set) mean in standard SQL?",
         "One grand-total group over all rows",
         ["No grouping, error", "Group by every column",
          "Exclude all rows"],
         "Empty grouping set = single total group, used with ROLLUP/CUBE.",
         "Grand total bucket.", 3),
        ("ROLLUP(dept, city) adds which extra rows versus plain GROUP BY?",
         "Subtotals per dept and a grand total",
         ["A row per employee", "Only the grand total, no detail",
          "Duplicates of each group"],
         "ROLLUP produces hierarchical subtotals.",
         "Subtotals plus total.", 3),
        ("Why is SELECT DISTINCT city equivalent to GROUP BY city (no aggregates)?",
         "Both return one row per distinct city value",
         ["DISTINCT sorts, GROUP BY does not return rows",
          "They differ when NULLs exist: GROUP BY drops NULL",
          "DISTINCT requires an index"],
         "Same distinct-values result, NULL bucket included in both.",
         "Distinct values either way.", 2),
        ("A group key with very high cardinality (e.g. GROUP BY user_id on "
         "millions of users) mainly costs…",
         "memory/time to track millions of groups",
         ["correctness", "the ability to use WHERE",
          "nothing; grouping is free"],
         "Many groups mean large hash tables or big sorts.",
         "Many buckets, much bookkeeping.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A chart needs daily signup counts for the last month. Query shape?",
         "SELECT date(created_at) AS day, COUNT(*) FROM users GROUP BY day ORDER BY day",
         ["SELECT COUNT(*) FROM users ORDER BY created_at",
          "SELECT created_at, COUNT(*) FROM users",
          "SELECT day, COUNT(*) FROM users WHERE day > 30"],
         "Group by the day expression, count per group, sort by day.",
         "Bucket by day.", 2),
        ("Some days have zero signups and vanish from the chart. To show "
         "them you need…",
         "A calendar/dates table LEFT JOINed to the counts, with COALESCE(count, 0)",
         ["GROUP BY with HAVING", "COUNT(DISTINCT day)",
          "ORDER BY day DESC"],
         "Groups only exist for present rows; a date spine supplies the "
         "missing days.", "Missing groups need a spine.", 3),
        ("'Top category by revenue' in one query: use…",
         "GROUP BY category ORDER BY SUM(amount) DESC LIMIT 1",
         ["GROUP BY category LIMIT 1", "MAX(category) with SUM(amount)",
          "ORDER BY category DESC LIMIT 1"],
         "Aggregate per group, sort groups, take the first.",
         "Sort the groups, take one.", 2),
        ("A per-department average salary report includes a department with "
         "one intern, skewing comparisons. A helpful addition is…",
         "Also select COUNT(*) so readers see group sizes",
         ["Remove the department with WHERE", "Use SUM instead of AVG",
          "Add DISTINCT"],
         "Group size context prevents misreading small-group averages.",
         "Show the n behind the average.", 2),
        ("Counting distinct buyers per category from orders joined to "
         "products needs…",
         "COUNT(DISTINCT orders.user_id) grouped by category",
         ["COUNT(*) grouped by category", "COUNT(DISTINCT category)",
          "SUM(user_id) grouped by category"],
         "Distinct buyers, not order rows.", "Distinct users per group.", 3),
        ("A report groups by status but 'Paid' and 'paid' appear as separate "
         "groups. Root cause and fix?",
         "Inconsistent casing in data; normalize with LOWER(status) or fix the data/constraints",
         ["GROUP BY is case-sensitive by bug; add DISTINCT",
          "Use ORDER BY status", "Statuses must be quoted"],
         "Grouping follows value equality under collation; dirty casing "
         "splits groups.", "Clean the values or fold case.", 3),
        ("Monthly revenue must exclude refunded orders. Where does the "
         "status filter go?",
         "WHERE status <> 'refunded' before GROUP BY month",
         ["HAVING status <> 'refunded'", "In the SELECT list",
          "ORDER BY status"],
         "Row filters go in WHERE, before grouping.",
         "Filter rows first.", 2),
    ])
    # -- tf
    b.truths(L, "tf-group", [
        ("GROUP BY produces one row per distinct key value.", True,
         "Each key value is one group.", "Distinct keys, rows out.", 1),
        ("WHERE filters groups after aggregation.", False,
         "WHERE filters rows before grouping; HAVING filters groups.",
         "WHERE is pre-group.", 2),
        ("NULL keys are excluded from GROUP BY results.", False,
         "NULLs form their own group.", "NULL bucket exists.", 2),
        ("ORDER BY COUNT(*) DESC sorts groups by size.", True,
         "Aggregates can be sort keys.", "Sort by the aggregate.", 2),
        ("SELECT dept, COUNT(*) FROM employees (no GROUP BY) gives per-dept counts.",
         False, "Without GROUP BY there is one group for the whole table "
         "(and dept is a bare column).", "No GROUP BY, one group.", 2),
        ("Grouping by an expression like substr(date,1,7) is allowed.", True,
         "Any expression can be a grouping key.", "Expressions can bucket.", 2),
        ("Groups with no rows after WHERE still appear with COUNT 0.", False,
         "Absent groups produce no row; use a spine table + LEFT JOIN.",
         "No rows, no group.", 3),
        ("GROUP BY a, b and GROUP BY b, a produce the same groups.", True,
         "Key order does not change the partition (only sorting hints).",
         "Same pairs either way.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT dept, COUNT(*) FROM employees WHERE COUNT(*) > 2 GROUP BY dept;",
         "Group filters belong in HAVING: GROUP BY dept HAVING COUNT(*) > 2",
         ["Quote COUNT(*)", "Replace WHERE with ORDER BY",
          "Remove GROUP BY"],
         "WHERE cannot see aggregates.", "HAVING filters groups."),
        ("SELECT category, name, COUNT(*) FROM products GROUP BY category;",
         "name is neither grouped nor aggregated; drop it or aggregate it (standard SQL rejects this)",
         ["Add name to ORDER BY", "Quote name",
          "Replace COUNT(*) with SUM(*)"],
         "Bare column beside GROUP BY.", "Group keys or aggregates."),
        ("SELECT status, SUM(amount) FROM orders GROUP BY amount;",
         "Group by the selected key: GROUP BY status",
         ["Remove status from SELECT and keep GROUP BY amount as the fix for per-status totals",
          "Add DISTINCT", "Quote status"],
         "Per-status totals need GROUP BY status.",
         "Match key to goal."),
        ("SELECT city, COUNT(*) FROM users GROUP BY city WHERE city IS NOT NULL;",
         "WHERE must come before GROUP BY",
         ["Replace WHERE with HAVING city IS NOT NULL as the only fix needed for clause order",
          "Remove GROUP BY", "Quote city"],
         "Clause order: WHERE, then GROUP BY.", "WHERE earlier."),
        ("SELECT dept COUNT(*) FROM employees GROUP BY dept;",
         "Add a comma: SELECT dept, COUNT(*) ...",
         ["Remove GROUP BY", "Quote dept", "Replace COUNT with SUM"],
         "Missing comma in SELECT list.", "Comma between items."),
        ("SELECT user_id, COUNT(*) AS n FROM orders GROUP BY user_id ORDER BY COUNT;",
         "Order by the alias or aggregate: ORDER BY n DESC (or COUNT(*) DESC)",
         ["Quote COUNT", "Remove ORDER BY", "Add WHERE n > 1"],
         "COUNT alone is not a column.", "Name the aggregate."),
        ("SELECT category, AVG(price) FROM products GROUP BY category ORDER BY category;",
         "Nothing is wrong; average price per category, sorted by category",
         ["AVG needs DISTINCT", "GROUP BY must come after ORDER BY",
          "category cannot be both selected and grouped"],
         "Valid grouped aggregate query.", "Verify before fixing."),
        ("SELECT dept, SUM(salary) FROM employees GROUP BY dept HAVING salary > 5000;",
         "HAVING must test an aggregate or key, e.g. HAVING SUM(salary) > 5000; row filter salary > 5000 belongs in WHERE",
         ["Quote salary", "Replace HAVING with ORDER BY",
          "Remove GROUP BY"],
         "Bare salary in HAVING is not a group property.",
         "HAVING sees groups."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = (products_setup(i) if "products" in code
                    else employees_setup(i) if "employees" in code
                    else users_setup(i))
        if "orders" in code:
            setup, _, _ = orders_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson6(b, L):
    idx = 5
    # -- output: inner join
    for i in range(9):
        setup, urows, orows = orders_setup(i)
        extra = " WHERE o.status = 'paid'" if i % 2 else ""
        out_sql(b, L, "out-inner-join", setup,
                f"SELECT u.name, o.amount, o.status FROM users u "
                f"JOIN orders o ON o.user_id = u.id{extra} ORDER BY o.id",
                [f"SELECT u.name, o.amount, o.status FROM users u "
                 f"JOIN orders o ON o.user_id = u.id ORDER BY o.id DESC",
                 "SELECT u.name, o.amount FROM users u, orders o "
                 "ORDER BY o.id LIMIT 3",
                 f"SELECT u.name, COUNT(*) FROM users u JOIN orders o "
                 f"ON o.user_id = u.id GROUP BY u.name ORDER BY u.name"],
                "An inner join keeps only user/order pairs where "
                "o.user_id = u.id; users without orders vanish.",
                "Match rows on the ON condition.", df(idx, i))
    # -- output: join + aggregate per user
    for i in range(9):
        setup, urows, orows = orders_setup(i + 2)
        agg, wrongs = [
            ("COUNT(*)", ["SUM(o.amount)", "COUNT(DISTINCT o.status)",
                          "AVG(o.amount)"]),
            ("SUM(o.amount)", ["COUNT(*)", "AVG(o.amount)",
                               "MAX(o.amount)"]),
            ("ROUND(AVG(o.amount))", ["SUM(o.amount)", "MIN(o.amount)",
                                      "COUNT(*)"]),
            ("COUNT(*), SUM(o.amount)",
             ["SUM(o.amount), COUNT(*)", "COUNT(*), AVG(o.amount)",
              "SUM(o.amount), SUM(o.amount)"]),
        ][i % 4]
        out_sql(b, L, "out-join-agg", setup,
                f"SELECT u.name, {agg} FROM users u JOIN orders o "
                f"ON o.user_id = u.id GROUP BY u.name ORDER BY u.name",
                [f"SELECT u.name, {w} FROM users u JOIN orders o "
                 f"ON o.user_id = u.id GROUP BY u.name ORDER BY u.name"
                 for w in wrongs],
                "Join first to attach orders to users, then group by user "
                "to aggregate each user's orders. Users with no orders "
                "are absent (inner join).",
                "Join, then group.", df(idx, i + 2))
    # -- output: three-table join
    for i in range(8):
        users, urows = users_setup(i, 3)
        prods, prows = products_setup(i, 3)
        items = table("order_items",
                      "id INTEGER, user_id INTEGER, product_id INTEGER, "
                      "qty INTEGER",
                      [(1, 1, 1, 2), (2, 1, 2, 1), (3, 2, 3, 5),
                       (4, 3, 1, 1)])
        setup = users + "\n" + prods + "\n" + items
        out_sql(b, L, "out-three-join", setup,
                "SELECT u.name, p.name, i.qty, p.price * i.qty AS line_total "
                "FROM order_items i "
                "JOIN users u ON u.id = i.user_id "
                "JOIN products p ON p.id = i.product_id ORDER BY i.id",
                ["SELECT u.name, p.name, i.qty FROM order_items i "
                 "JOIN users u ON u.id = i.user_id ORDER BY i.id",
                 "SELECT u.name, p.name, i.qty, p.price + i.qty "
                 "FROM order_items i JOIN users u ON u.id = i.user_id "
                 "JOIN products p ON p.id = i.product_id ORDER BY i.id",
                 "SELECT p.name, u.name, i.qty, p.price * i.qty "
                 "FROM order_items i JOIN users u ON u.id = i.user_id "
                 "JOIN products p ON p.id = i.product_id ORDER BY i.id"],
                "Each JOIN attaches one related table via its key; the "
                "line total multiplies price by quantity per row.",
                "Follow each foreign key.", df(idx, i + 4))
    # -- output: self-join (manager)
    for i in range(8):
        rows = [(1, NAMES[i], None), (2, NAMES[(i + 1) % len(NAMES)], 1),
                (3, NAMES[(i + 2) % len(NAMES)], 1), (4, NAMES[(i + 3) % len(NAMES)], 2),
                (5, NAMES[(i + 4) % len(NAMES)], 2)]
        setup = table("employees",
                      "id INTEGER, name TEXT, manager_id INTEGER", rows)
        join = "JOIN" if i % 2 == 0 else "LEFT JOIN"
        out_sql(b, L, "out-self-join", setup,
                f"SELECT e.name AS employee, m.name AS manager "
                f"FROM employees e {join} employees m "
                f"ON m.id = e.manager_id ORDER BY e.id",
                ["SELECT e.name, m.name FROM employees e "
                 "JOIN employees m ON m.id = e.id ORDER BY e.id",
                 "SELECT name, manager_id FROM employees ORDER BY id",
                 "SELECT m.name, e.name FROM employees e "
                 "JOIN employees m ON m.id = e.manager_id ORDER BY e.id"],
                "A self-join reads the same table twice under two aliases: "
                "e for the employee, m for their manager row. "
                + ("The boss with NULL manager_id drops out of an inner "
                   "join." if join == "JOIN" else
                   "LEFT JOIN keeps the boss with a NULL manager."),
                "Two aliases, one table.", df(idx, i + 1))
    # -- mc facts: join types
    b.facts(L, "mc-join-facts", [
        ("An INNER JOIN returns…",
         "only rows that match in both tables",
         ["all rows from the left table", "all rows from both tables",
          "rows that match in neither table"],
         "Inner = intersection of matches.", "Matches only.", 1),
        ("The ON clause in a JOIN specifies…",
         "how rows from the two tables are matched",
         ["which columns to output", "how to sort the result",
          "a filter applied after grouping"],
         "ON is the matching condition, usually key equality.",
         "ON = matching rule.", 1),
        ("A CROSS JOIN of 4 users and 5 products returns how many rows?",
         "20 (every combination)", ["9", "5", "4"],
         "Cross join is the Cartesian product: 4 x 5.",
         "Multiply the counts.", 2),
        ("Table aliases like FROM users u are used to…",
         "qualify columns (u.id) and shorten references, required for self-joins",
         ["rename the table permanently", "create an index",
          "filter rows"],
         "Aliases scope column references.", "Short names, clear columns.", 1),
        ("Joining orders to users when a user has 3 orders produces…",
         "3 rows for that user, one per order",
         ["1 row with orders combined", "3 users and 1 order",
          "an error about duplicates"],
         "Joins multiply rows on the 'many' side.",
         "One row per match.", 2),
        ("USING (user_id) instead of ON o.user_id = u.user_id…",
         "joins on the same-named column and outputs it once (standard SQL)",
         ["is invalid in all databases", "performs a cross join",
          "filters NULL user_ids only"],
         "USING is shorthand when key names match.",
         "Same name, shorthand.", 3),
        ("NATURAL JOIN is risky because…",
         "it silently joins on every same-named column, so schema changes alter meaning",
         ["it is always slower", "it cannot use indexes",
          "it returns no rows with NULLs"],
         "Implicit join keys break when columns are added.",
         "Implicit keys are fragile.", 3),
        ("In a join, WHERE o.status = 'paid' versus putting it in ON for an "
         "INNER JOIN…",
         "gives the same result for inner joins",
         ["ON version returns more rows", "WHERE version errors",
          "they differ only with ORDER BY"],
         "For inner joins the filter placement does not matter; for outer "
         "joins it does.", "Inner: same either way.", 3),
    ])
    # -- mc pick query
    goals = [
        ("each order with the name of the user who placed it",
         "SELECT o.id, u.name FROM orders o JOIN users u ON u.id = o.user_id",
         ["SELECT o.id, u.name FROM orders o JOIN users u ON u.id = o.id",
          "SELECT o.id, name FROM orders, users",
          "SELECT o.id, u.name FROM orders o WHERE u.id = o.user_id"]),
        ("total spent per user (only users who ordered)",
         "SELECT u.name, SUM(o.amount) FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.name",
         ["SELECT u.name, SUM(o.amount) FROM users u GROUP BY u.name",
          "SELECT name, SUM(amount) FROM orders GROUP BY name",
          "SELECT u.name, COUNT(o.amount) FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.name"]),
        ("products with their category names from a categories table",
         "SELECT p.name, c.name FROM products p JOIN categories c ON c.id = p.category_id",
         ["SELECT p.name, c.name FROM products p JOIN categories c ON c.id = p.id",
          "SELECT p.name, category FROM products JOIN categories",
          "SELECT name, name FROM products, categories"]),
        ("employees with their manager's name",
         "SELECT e.name, m.name FROM employees e JOIN employees m ON m.id = e.manager_id",
         ["SELECT e.name, m.name FROM employees e JOIN employees m ON m.id = e.id",
          "SELECT name, manager_id FROM employees",
          "SELECT e.name, e.manager_id FROM employees e JOIN managers m ON m.id = e.id"]),
        ("paid orders with buyer names, largest first",
         "SELECT u.name, o.amount FROM orders o JOIN users u ON u.id = o.user_id WHERE o.status = 'paid' ORDER BY o.amount DESC",
         ["SELECT u.name, o.amount FROM orders o JOIN users u ON u.id = o.user_id ORDER BY o.amount DESC WHERE o.status = 'paid'",
          "SELECT u.name, o.amount FROM orders o JOIN users u ON u.id = o.id WHERE o.status = 'paid'",
          "SELECT name, amount FROM orders WHERE status = 'paid' ORDER BY amount"]),
        ("each order item with product name and line total",
         "SELECT p.name, i.qty * p.price FROM order_items i JOIN products p ON p.id = i.product_id",
         ["SELECT p.name, i.qty + p.price FROM order_items i JOIN products p ON p.id = i.product_id",
          "SELECT name, qty * price FROM order_items, products",
          "SELECT p.name, SUM(i.qty) FROM order_items i JOIN products p ON p.id = i.id"]),
        ("users who have placed at least one order, each listed once",
         "SELECT DISTINCT u.name FROM users u JOIN orders o ON o.user_id = u.id",
         ["SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id",
          "SELECT DISTINCT name FROM orders",
          "SELECT u.name FROM users u WHERE o.user_id = u.id"]),
        ("order count per city (via the ordering user)",
         "SELECT u.city, COUNT(*) FROM orders o JOIN users u ON u.id = o.user_id GROUP BY u.city",
         ["SELECT city, COUNT(*) FROM orders GROUP BY city",
          "SELECT u.city, COUNT(*) FROM users u GROUP BY u.city",
          "SELECT u.city, SUM(o.amount) FROM orders o JOIN users u ON u.id = o.user_id GROUP BY u.city"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-join", f"Which query lists {goal}?", correct, wrong,
             f"The query is: {correct}.",
             "Match foreign key to primary key in ON.", df(idx, i + 3))
    # -- mc: keys and relationships
    b.facts(L, "mc-keys", [
        ("A foreign key column such as orders.user_id typically references…",
         "the primary key of the users table",
         ["any column with the same name", "the first column of orders",
          "an index on orders"],
         "FK -> PK is the standard relationship.", "FK points at a PK.", 1),
        ("If orders.user_id has no matching users.id and there is no FK "
         "constraint, an inner join…",
         "silently drops that order from results",
         ["errors", "invents a user row", "returns the order with NULL name"],
         "Unmatched rows vanish in inner joins; FK constraints prevent "
         "orphans.", "Orphans disappear.", 2),
        ("Joining on a non-key column like city = city usually…",
         "matches many-to-many combinations and can explode row counts",
         ["is always an error", "returns one row per city",
          "acts like GROUP BY"],
         "Non-unique join keys multiply rows.", "Many-to-many explosion.", 3),
        ("Ambiguous column error: SELECT id FROM users JOIN orders ... "
         "happens because…",
         "both tables have an id column; qualify it as users.id or orders.id",
         ["id is a reserved word", "JOIN needs DISTINCT",
          "the tables need aliases to exist at all"],
         "Qualify shared column names.", "Say which table's id.", 2),
        ("A one-to-many relationship (user -> orders) is stored by…",
         "putting user_id on each order row",
         ["listing order ids in a users.orders text column",
          "duplicating the user row per order in users",
          "a shared primary key"],
         "The FK lives on the 'many' side.", "FK on the many side.", 2),
        ("Why index the foreign key column orders.user_id?",
         "Joins and per-user lookups can find matching orders without scanning all orders",
         ["Indexes enforce uniqueness of user_id",
          "Joins require indexes to run at all",
          "It makes user_id the primary key"],
         "FK indexes speed join lookups (some databases create them "
         "automatically, SQLite does not).", "Fast matching lookups.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Revenue per user report misses users who never ordered, but "
         "marketing wants them shown with 0. Change…",
         "INNER JOIN to LEFT JOIN and COALESCE(SUM(amount), 0)",
         ["Add DISTINCT", "GROUP BY amount", "Use CROSS JOIN"],
         "Outer join keeps orderless users; COALESCE turns NULL sum to 0.",
         "Keep left rows, fill zeros.", 3),
        ("A join returns far more rows than orders exist. First suspect?",
         "The ON condition matches multiple rows per order (wrong key or missing condition)",
         ["ORDER BY duplicates rows", "SUM multiplies rows",
          "Aliases duplicate tables"],
         "Row explosion means the match is many-to-many.",
         "Check the ON condition.", 2),
        ("You need orders with user name AND product name; orders has "
         "user_id and product_id. Structure?",
         "Two JOINs: orders->users and orders->products",
         ["One JOIN with two ON clauses on the same table",
          "UNION of users and products", "GROUP BY user_id, product_id only"],
         "Each relationship gets its own join.", "One join per relationship.", 2),
        ("Counting orders per user after joining users to orders gives "
         "inflated counts for users whose orders have many items because…",
         "a second join to items fanned out rows; COUNT(DISTINCT orders.id) fixes the count",
         ["COUNT(*) counts users", "GROUP BY is missing",
          "items table needs DISTINCT"],
         "Fan-out inflates COUNT(*); count distinct order ids.",
         "Count distinct parents.", 3),
        ("A query joins on email strings instead of ids. The main risks are…",
         "case/format mismatches, slower matching, and breakage when emails change",
         ["emails cannot be indexed", "joins on text are invalid",
          "NULL emails match each other"],
         "Stable surrogate keys make robust joins.", "Join on stable keys.", 3),
        ("To find orders whose user was deleted (orphans), with no FK "
         "constraint, use…",
         "LEFT JOIN users and WHERE u.id IS NULL",
         ["INNER JOIN users", "CROSS JOIN users",
          "GROUP BY user_id HAVING COUNT(*) = 0"],
         "Anti-join pattern finds unmatched rows.",
         "Left join plus IS NULL.", 3),
        ("A self-join for 'employees earning more than their manager' needs…",
         "employees e JOIN employees m ON m.id = e.manager_id WHERE e.salary > m.salary",
         ["employees WHERE salary > manager_id",
          "GROUP BY manager_id HAVING MAX(salary)",
          "employees e JOIN employees m ON m.id = e.id WHERE e.salary > m.salary"],
         "Compare each employee row to their manager row via self-join.",
         "Two aliases, compare salaries.", 3),
    ])
    # -- tf
    b.truths(L, "tf-join", [
        ("INNER JOIN drops rows with no match on either side.", True,
         "Only matched pairs survive.", "Matches only.", 1),
        ("JOIN without ON is a cross join in SQLite.", True,
         "JOIN with no condition pairs every row with every row.",
         "No condition, all pairs.", 2),
        ("A user with 3 orders appears 3 times in a users-orders inner join.",
         True, "One output row per match.", "Rows multiply.", 1),
        ("Table aliases change the stored table name.", False,
         "Aliases exist only within the query.", "Query-local names.", 1),
        ("ON o.user_id = u.id and ON u.id = o.user_id are equivalent.", True,
         "Equality is symmetric.", "Either direction matches.", 1),
        ("Joining more tables always reduces the row count.", False,
         "Joins can multiply rows when matches are many.",
         "Joins can fan out.", 2),
        ("SELECT * from a join includes columns from both tables.", True,
         "* expands across all joined tables.", "Star covers both.", 1),
        ("A foreign key must reference a primary key specifically; unique "
         "columns cannot be referenced.", False,
         "FKs may reference any unique key, though PKs are typical.",
         "Unique keys qualify.", 3),
    ])
    # -- bug
    bugs = [
        ("SELECT u.name, o.amount FROM users u JOIN orders o;",
         "Add the match condition: JOIN orders o ON o.user_id = u.id (otherwise it is a cross join)",
         ["Add DISTINCT", "Remove the alias u", "Add GROUP BY u.name"],
         "Missing ON pairs every user with every order.",
         "No ON, Cartesian product."),
        ("SELECT name, amount FROM users JOIN orders ON orders.user_id = users.id;",
         "name/amount are fine here, but qualify shared names when both tables have them; this query actually runs — the real fix if 'name' existed in both would be users.name",
         ["Add WHERE name IS NOT NULL", "Replace JOIN with UNION",
          "Quote amount"],
         "Only ambiguous columns need qualification; here name is only in "
         "users and amount only in orders.", "Check for ambiguity first."),
        ("SELECT u.name, o.amount FROM users u JOIN orders o ON o.id = u.id;",
         "Join on the foreign key: ON o.user_id = u.id",
         ["Add DISTINCT", "Swap SELECT columns", "Add LIMIT 10"],
         "o.id = u.id matches order number to user number by coincidence.",
         "FK to PK, not id to id."),
        ("SELECT u.name, COUNT(*) FROM users u JOIN orders o ON o.user_id = u.id;",
         "Add GROUP BY u.name (or u.id) for per-user counts",
         ["Remove COUNT(*)", "Add ORDER BY u.name only",
          "Replace JOIN with CROSS JOIN"],
         "Without GROUP BY the count is one grand total with a bare name.",
         "Per-user needs grouping."),
        ("SELECT * FROM users u JOIN orders o ON o.user_id = u.id WHERE o.status = 'paid' ORDER BY amount;",
         "Nothing is wrong; amount exists only in orders so it is unambiguous",
         ["amount must be quoted", "WHERE must move into ON for inner joins",
          "SELECT * is invalid with JOIN"],
         "Valid inner join with filter and sort.", "Verify before fixing."),
        ("SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id HAVING o.amount > 100;",
         "HAVING needs an aggregate: HAVING SUM(o.amount) > 100 (or filter rows in WHERE)",
         ["Quote o.amount", "Remove GROUP BY", "Replace HAVING with LIMIT"],
         "Bare o.amount is not a group property.", "HAVING sees aggregates."),
        ("SELECT e.name, m.name FROM employees e JOIN employees m ON m.manager_id = e.id;",
         "That finds subordinates, not managers; for manager names use ON m.id = e.manager_id",
         ["Add DISTINCT", "Rename m to manager", "Add WHERE m.id IS NOT NULL"],
         "Join direction determines whose name m holds.",
         "Check which side is the manager."),
        ("SELECT u.name, o.amount FROM users u, orders o WHERE o.user_id = u.id AND o.status = 'paid';",
         "This comma join is valid but old-style; explicit JOIN ... ON is clearer and less error-prone",
         ["Comma joins are syntax errors in SQLite",
          "WHERE cannot contain join conditions",
          "Aliases are required with comma joins"],
         "Implicit joins work; explicit JOIN is preferred style.",
         "Valid, but dated style."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "employees" in code:
            setup = table("employees",
                          "id INTEGER, name TEXT, manager_id INTEGER",
                          [(1, NAMES[i], None), (2, NAMES[(i + 1) % len(NAMES)], 1)])
        else:
            setup, _, _ = orders_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson7(b, L):
    idx = 6
    # -- output: UPDATE one/many rows then SELECT
    for i in range(9):
        setup, rows = products_setup(i)
        upd, wrongs = [
            ("UPDATE products SET price = price + 10 WHERE category = 'audio'",
             ["UPDATE products SET price = price + 10",
              "UPDATE products SET price = 10 WHERE category = 'audio'",
              "UPDATE products SET price = price - 10 WHERE category = 'audio'"]),
            ("UPDATE products SET stock = 0 WHERE stock < 5",
             ["UPDATE products SET stock = 0",
              "UPDATE products SET stock = stock - 5 WHERE stock < 5",
              "DELETE FROM products WHERE stock < 5"]),
            ("UPDATE products SET price = price * 2 WHERE id = 2",
             ["UPDATE products SET price = price * 2",
              "UPDATE products SET price = price + 2 WHERE id = 2",
              "UPDATE products SET price = price * 2 WHERE id = 3"]),
            ("UPDATE products SET category = 'sale' WHERE price > 120",
             ["UPDATE products SET category = 'sale'",
              "UPDATE products SET category = 'sale' WHERE price < 120",
              "UPDATE products SET price = 120 WHERE price > 120"]),
        ][i % 4]
        query = ("SELECT id, name, category, price, stock FROM products "
                 "ORDER BY id")
        # wrong answers: run wrong mutation then same select
        correct = fmt_rows(run_sql(setup + "\n" + upd + ";", query))
        cand = [fmt_rows(run_sql(setup + "\n" + w + ";", query))
                for w in wrongs]
        b.output(L, "out-update", setup + "\n" + upd + ";\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "UPDATE changes only rows matching WHERE; expressions like "
                 "price + 10 use each row's current value. The final SELECT "
                 "shows the table after the update.",
                 "Apply the change to matching rows only.", df(idx, i),
                 text=ROW_TEXT)
    # -- output: INSERT then SELECT
    for i in range(9):
        setup, rows = users_setup(i, 3)
        new = (10 + i, NAMES[(i + 5) % 12], CITIES[i % 6], 20 + i)
        ins = (f"INSERT INTO users VALUES ({new[0]}, '{new[1]}', "
               f"'{new[2]}', {new[3]})")
        query = "SELECT id, name, city, age FROM users ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + ins + ";", query))
        cand = [
            fmt_rows(run_sql(setup, query)),
            fmt_rows(run_sql(setup + "\n" + ins.replace(
                f"'{new[2]}'", "'Nowhere'") + ";", query)),
            fmt_rows(run_sql(setup + "\n" + ins + ";",
                             "SELECT id, name, city, age FROM users "
                             "ORDER BY id DESC")),
        ]
        b.output(L, "out-insert", setup + "\n" + ins + ";\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "INSERT adds one new row with values in column order; "
                 "existing rows are unchanged.",
                 "Append the new row, then sort by id.", df(idx, i + 2),
                 text=ROW_TEXT)
    # -- output: DELETE then SELECT
    for i in range(8):
        setup, urows, orows = orders_setup(i + 1)
        cond, wrongs = [
            ("status = 'pending'", ["status = 'paid'", "1 = 1",
                                    "status <> 'pending'"]),
            ("amount < 60", ["amount <= 60", "amount > 60", "1 = 1"]),
            ("user_id = 2", ["user_id <> 2", "1 = 1", "id = 2"]),
            ("status <> 'paid'", ["status = 'paid'", "1 = 1",
                                  "amount < 60"]),
        ][i % 4]
        query = "SELECT id, user_id, amount, status FROM orders ORDER BY id"
        dele = f"DELETE FROM orders WHERE {cond}"
        correct = fmt_rows(run_sql(setup + "\n" + dele + ";", query))
        cand = [fmt_rows(run_sql(
            setup + f"\nDELETE FROM orders WHERE {w};", query))
            for w in wrongs]
        b.output(L, "out-delete", setup + "\n" + dele + ";\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "DELETE removes rows matching WHERE; the survivors are "
                 "what the final SELECT shows.",
                 "Cross out matching rows.", df(idx, i + 4), text=ROW_TEXT)
    # -- output: UPDATE with subquery / CASE
    for i in range(8):
        setup, rows = employees_setup(i)
        upd, wrongs = [
            ("UPDATE employees SET salary = salary + 500 WHERE dept = 'eng'",
             ["UPDATE employees SET salary = salary + 500",
              "UPDATE employees SET salary = 500 WHERE dept = 'eng'",
              "UPDATE employees SET salary = salary + 500 WHERE dept = 'ops'"]),
            ("UPDATE employees SET salary = CASE WHEN dept = 'sales' "
             "THEN salary + 300 ELSE salary END",
             ["UPDATE employees SET salary = salary + 300",
              "UPDATE employees SET salary = CASE WHEN dept = 'sales' "
              "THEN 300 ELSE salary END",
              "UPDATE employees SET salary = salary - 300 WHERE dept = 'sales'"]),
            ("UPDATE employees SET salary = (SELECT MAX(salary) FROM employees) "
             "WHERE id = 1",
             ["UPDATE employees SET salary = (SELECT MIN(salary) FROM employees) "
              "WHERE id = 1",
              "UPDATE employees SET salary = salary + 1 WHERE id = 1",
              "UPDATE employees SET salary = (SELECT MAX(salary) FROM employees)"]),
            ("UPDATE employees SET dept = 'people' WHERE salary < 4000",
             ["UPDATE employees SET dept = 'people'",
              "UPDATE employees SET dept = 'people' WHERE salary > 4000",
              "DELETE FROM employees WHERE salary < 4000"]),
        ][i % 4]
        query = ("SELECT id, name, dept, salary FROM employees ORDER BY id")
        correct = fmt_rows(run_sql(setup + "\n" + upd + ";", query))
        cand = [fmt_rows(run_sql(setup + "\n" + w + ";", query))
                for w in wrongs]
        b.output(L, "out-update-advanced",
                 setup + "\n" + upd + ";\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "SET expressions are evaluated per row from current values "
                 "(CASE and subqueries included); WHERE limits which rows "
                 "change.", "Evaluate SET row by row.", df(idx, i + 1),
                 text=ROW_TEXT)
    # -- mc facts: DML
    b.facts(L, "mc-dml-facts", [
        ("UPDATE without WHERE…",
         "updates every row in the table",
         ["updates no rows", "is a syntax error", "updates only the first row"],
         "No WHERE means all rows match.", "No filter, all rows.", 1),
        ("In UPDATE products SET price = price * 1.1, price on the right is…",
         "each row's current price before the update",
         ["the new price being assigned", "the average price",
          "NULL until assigned"],
         "SET expressions read pre-update values.", "Old value in, new value out.", 2),
        ("INSERT INTO users (name, city) VALUES ('Ali', 'Cairo') leaves other columns…",
         "at their DEFAULT, or NULL if no default is defined",
         ["empty strings", "copied from the previous row", "an error always"],
         "Unspecified columns take defaults/NULL.", "Defaults fill gaps.", 2),
        ("DELETE FROM orders versus DROP TABLE orders:",
         "DELETE removes rows (table remains); DROP removes the table itself",
         ["they are identical", "DROP removes rows only",
          "DELETE removes the table structure"],
         "DML versus DDL.", "Rows versus table.", 1),
        ("RETURNING clause (SQLite/PostgreSQL) on UPDATE/INSERT/DELETE…",
         "returns the affected rows as a result set",
         ["rolls back the change", "returns the number of tables",
          "is standard SQL since 1992"],
         "RETURNING is a widely supported extension, not classic standard.",
         "See what you changed.", 3),
        ("UPDATE ... SET a = b, b = a in standard SQL…",
         "swaps values, because all SET expressions use pre-update row values",
         ["sets both to b", "sets both to a", "is a syntax error"],
         "Assignments are conceptually simultaneous. (MySQL evaluates "
         "left-to-right, a known exception.)", "Simultaneous assignment.", 3),
        ("A multi-row INSERT VALUES (...), (...), (...)…",
         "inserts all listed rows in one statement",
         ["inserts only the first row", "requires a transaction block",
          "is invalid in SQLite"],
         "Multi-row VALUES is standard and efficient.", "Many rows, one statement.", 2),
        ("Why run a SELECT with the same WHERE before a big UPDATE/DELETE?",
         "To preview exactly which rows will be affected",
         ["SELECT locks the rows for the update",
          "UPDATE requires a prior SELECT syntactically",
          "It creates a backup automatically"],
         "Previewing the match set prevents mass accidents.",
         "Look before you leap.", 2),
    ])
    # -- mc pick statement
    goals = [
        ("raise every audio product's price by 10",
         "UPDATE products SET price = price + 10 WHERE category = 'audio'",
         ["UPDATE products SET price = 10 WHERE category = 'audio'",
          "UPDATE price SET price + 10 FROM products WHERE category = 'audio'",
          "INSERT INTO products SET price = price + 10 WHERE category = 'audio'"]),
        ("add a new user named Sara from Amman, age 30 (id auto-assigned)",
         "INSERT INTO users (name, city, age) VALUES ('Sara', 'Amman', 30)",
         ["INSERT INTO users VALUES (Sara, Amman, 30)",
          "ADD INTO users (name, city, age) VALUES ('Sara', 'Amman', 30)",
          "UPDATE users SET name = 'Sara', city = 'Amman', age = 30"]),
        ("remove all cancelled orders",
         "DELETE FROM orders WHERE status = 'cancelled'",
         ["DELETE orders WHERE status = 'cancelled'",
          "DROP FROM orders WHERE status = 'cancelled'",
          "UPDATE orders SET status = NULL WHERE status = 'cancelled'"]),
        ("mark order 42 as shipped",
         "UPDATE orders SET status = 'shipped' WHERE id = 42",
         ["UPDATE orders SET status = shipped WHERE id = 42",
          "UPDATE orders SET status = 'shipped'",
          "INSERT INTO orders (status) VALUES ('shipped') WHERE id = 42"]),
        ("give every employee a 5% raise",
         "UPDATE employees SET salary = salary * 1.05",
         ["UPDATE employees SET salary = salary + 5%",
          "UPDATE employees SET salary = 1.05",
          "SELECT salary * 1.05 FROM employees"]),
        ("set stock to 0 for discontinued products",
         "UPDATE products SET stock = 0 WHERE category = 'discontinued'",
         ["DELETE FROM products WHERE category = 'discontinued'",
          "UPDATE products SET stock = NULL WHERE category = 'discontinued'",
          "UPDATE stock SET stock = 0 FROM products"]),
        ("copy paid orders into an archive table with the same columns",
         "INSERT INTO orders_archive SELECT * FROM orders WHERE status = 'paid'",
         ["COPY orders TO orders_archive WHERE status = 'paid'",
          "UPDATE orders_archive SET * FROM orders WHERE status = 'paid'",
          "SELECT * INTO orders_archive FROM orders WHERE status = 'paid' in SQLite"]),
        ("increase quantity by 1 for cart item 7 only",
         "UPDATE cart_items SET qty = qty + 1 WHERE id = 7",
         ["UPDATE cart_items SET qty = 1 WHERE id = 7",
          "UPDATE cart_items SET qty = qty + 1",
          "INSERT INTO cart_items (qty) VALUES (qty + 1) WHERE id = 7"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-dml", f"Which statement would {goal}?", correct,
             wrong, f"The statement is: {correct}.",
             "Verb first: INSERT, UPDATE, or DELETE?", df(idx, i + 3))
    # -- mc: update-from / safety
    b.facts(L, "mc-update-advanced", [
        ("UPDATE orders SET total = (SELECT SUM(qty*price) FROM items "
         "WHERE items.order_id = orders.id) is an example of…",
         "a correlated subquery computing each row's new value",
         ["a join that duplicates orders", "an aggregate over all orders",
          "a window function"],
         "The subquery runs per order row.", "Per-row subquery.", 3),
        ("SQLite/PostgreSQL UPDATE ... FROM lets you…",
         "update rows using values joined from another table",
         ["update the FROM clause itself", "skip the WHERE clause safely",
          "update multiple tables atomically in standard SQL"],
         "UPDATE FROM is a common extension; standard SQL uses subqueries "
         "or MERGE.", "Join-powered update.", 3),
        ("Before running DELETE on production, the safest habit is…",
         "wrap in a transaction, check the affected row count, then COMMIT or ROLLBACK",
         ["add LIMIT 1", "run it twice to be sure",
          "disable backups for speed"],
         "Transactions make destructive statements reversible until commit.",
         "Transaction as safety net.", 2),
        ("An UPDATE that sets a column to its current value for all rows…",
         "still writes rows (locks, triggers, row versions may change)",
         ["is optimized to a no-op everywhere", "errors",
          "deletes duplicate rows"],
         "No-op updates still cost writes; add WHERE col <> new to skip.",
         "Writes still happen.", 3),
        ("INSERT INTO t SELECT ... WHERE NOT EXISTS (...) is used to…",
         "insert only rows that are not already present",
         ["delete duplicates", "update existing rows",
          "create the table"],
         "Anti-existence guard prevents duplicate inserts.",
         "Insert if missing.", 3),
        ("Why specify column names in INSERT instead of relying on order?",
         "Schema changes (added/reordered columns) won't silently misplace values",
         ["It is required syntax", "It makes inserts transactional",
          "Values cannot be strings otherwise"],
         "Explicit columns are robust to schema evolution.",
         "Name your columns.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A script meant to fix one user's email updated every user. The "
         "missing piece was almost certainly…",
         "a WHERE clause limiting the UPDATE to that user",
         ["a semicolon", "DISTINCT", "an alias"],
         "UPDATE without WHERE hits all rows.", "No WHERE, all rows.", 1),
        ("Prices must rise 10% for audio and 5% for video in one pass. Use…",
         "UPDATE products SET price = price * CASE category WHEN 'audio' THEN 1.10 WHEN 'video' THEN 1.05 ELSE 1 END",
         ["Two UPDATEs are impossible; rewrite the table",
          "UPDATE products SET price = price * 1.10, price = price * 1.05",
          "INSERT new prices and delete old rows"],
         "CASE in SET applies per-category factors.", "CASE per row.", 3),
        ("Soft-delete (status = 'deleted') versus DELETE for user accounts: "
         "soft-delete mainly helps with…",
         "auditing, recovery, and keeping foreign-key history intact",
         ["saving disk space", "faster SELECTs always",
          "avoiding WHERE clauses"],
         "Keeping rows preserves history and references.",
         "History and recovery.", 2),
        ("A bulk import inserts 100k rows one INSERT at a time and is slow. "
         "Biggest easy win?",
         "Batch rows into multi-row INSERTs inside one transaction",
         ["Add an index first", "Use SELECT instead",
          "Remove the primary key"],
         "Per-statement and per-transaction overhead dominates.",
         "Batch and transact.", 3),
        ("Two admins edit the same product's price simultaneously; last "
         "write wins silently. A common guard is…",
         "optimistic locking: UPDATE ... WHERE id = ? AND version = ? and check rows affected",
         ["DELETE then INSERT", "SELECT * before updating",
          "adding DISTINCT"],
         "Version check detects concurrent modification.",
         "Check the version.", 3),
        ("After DELETE FROM sessions WHERE expired, ids of new sessions…",
         "may reuse old ids depending on the database/autoincrement settings; never assume ids are never reused unless guaranteed",
         ["always continue from the maximum ever, in every database",
          "restart from 1 always", "become NULL"],
         "Id reuse rules vary; AUTOINCREMENT/IDENTITY settings matter.",
         "Don't assume id behavior.", 3),
        ("Updating a user's city in users and also in a denormalized "
         "orders.ship_city risks…",
         "the copies drifting out of sync; prefer one source of truth",
         ["faster joins", "NULL cities", "duplicate primary keys"],
         "Duplicated facts need synchronized writes.", "One source of truth.", 2),
    ])
    # -- tf
    b.truths(L, "tf-dml", [
        ("UPDATE without WHERE updates all rows.", True,
         "Every row matches an absent filter.", "All rows match.", 1),
        ("DELETE FROM t removes the table definition.", False,
         "DELETE removes rows; DROP TABLE removes the table.",
         "Rows, not structure.", 1),
        ("INSERT can add several rows in one statement with multi-row VALUES.",
         True, "VALUES (...), (...) is standard.", "Many rows at once.", 1),
        ("SET price = price + 10 uses the updated price on the right side.",
         False, "The right side reads the pre-update value.",
         "Old value on the right.", 2),
        ("A failed INSERT (e.g. duplicate key) inside a transaction can be "
         "rolled back with the rest of the transaction.", True,
         "Transactions are atomic units.", "All or nothing.", 2),
        ("UPDATE can change a primary key value (if constraints allow).", True,
         "PKs are updatable, though cascading FKs must be considered.",
         "Keys can change, carefully.", 3),
        ("DELETE with a WHERE that matches nothing is an error.", False,
         "It succeeds and affects zero rows.", "Zero rows is fine.", 1),
        ("INSERT INTO t SELECT ... requires the SELECT columns to match the "
         "target columns in count and compatible types.", True,
         "Positional matching applies.", "Shape must match.", 2),
    ])
    # -- bug
    bugs = [
        ("UPDATE products SET price = price + 10 WHERE category = audio;",
         "Quote the string: WHERE category = 'audio'",
         ["Remove WHERE", "Replace SET with VALUES", "Quote price"],
         "Unquoted audio is a column name.", "Strings need quotes."),
        ("DELETE * FROM orders WHERE status = 'cancelled';",
         "DELETE takes no column list: DELETE FROM orders WHERE ...",
         ["Replace * with id", "Add DISTINCT", "Quote status"],
         "DELETE removes whole rows.", "No column list."),
        ("INSERT INTO users (name, city) VALUES ('Ali');",
         "Provide a value per listed column: VALUES ('Ali', 'Cairo') or drop city from the list",
         ["Quote Ali differently", "Add WHERE", "Replace VALUES with SET"],
         "Column/value counts must match.", "Count both sides."),
        ("UPDATE users SET city = 'Cairo' AND age = 30 WHERE id = 1;",
         "Separate assignments with commas: SET city = 'Cairo', age = 30",
         ["Replace AND with OR", "Remove WHERE", "Quote age"],
         "SET assignments are comma-separated.", "Commas in SET."),
        ("UPDATE orders SET status = 'shipped' WHERE id = 42 ORDER BY id;",
         "Plain UPDATE has no ORDER BY in standard SQL/SQLite; drop it (the WHERE already targets one row)",
         ["Move ORDER BY before WHERE", "Add LIMIT 1 after ORDER BY in standard SQL",
          "Quote status"],
         "ORDER BY in UPDATE is a MySQL extension, not standard/SQLite.",
         "Dialect extension."),
        ("INSERT INTO products (name, price) VALUES ('Mouse', 'cheap');",
         "price is numeric; insert a number such as 25, not the text 'cheap' (SQLite type affinity may store text, corrupting later math)",
         ["Quote Mouse differently", "Add a third value",
          "Replace INSERT with UPDATE"],
         "Type discipline matters despite SQLite flexibility.",
         "Numbers unquoted."),
        ("UPDATE employees SET salary = salary * 1.05 WHERE dept = 'eng';",
         "Nothing is wrong; engineers get a 5% raise",
         ["salary * 1.05 needs quotes", "WHERE cannot follow SET",
          "dept must be in the SET list"],
         "Valid targeted update.", "Verify before fixing."),
        ("DELETE FROM users WHERE id IN (SELECT user_id FROM orders);",
         "This deletes users who HAVE orders; to delete users without orders use NOT IN / NOT EXISTS (and mind NULLs with NOT IN)",
         ["Quote user_id", "Replace DELETE with DROP",
          "Add DISTINCT"],
         "Logic inversion: IN finds matched users.", "Check the direction."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "products" in code:
            setup, _ = products_setup(i)
        elif "employees" in code:
            setup, _ = employees_setup(i)
        elif "orders" in code:
            setup, _, _ = orders_setup(i)
        else:
            setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson8(b, L):
    idx = 7
    # -- output: left join basics
    for i in range(9):
        setup, urows, orows = orders_setup(i)
        out_sql(b, L, "out-left-join", setup,
                "SELECT u.name, o.id, o.amount FROM users u "
                "LEFT JOIN orders o ON o.user_id = u.id ORDER BY u.id, o.id",
                ["SELECT u.name, o.id, o.amount FROM users u "
                 "JOIN orders o ON o.user_id = u.id ORDER BY u.id, o.id",
                 "SELECT u.name, o.id, o.amount FROM orders o "
                 "LEFT JOIN users u ON o.user_id = u.id ORDER BY u.id, o.id",
                 "SELECT u.name, COUNT(o.id) FROM users u "
                 "LEFT JOIN orders o ON o.user_id = u.id "
                 "GROUP BY u.name ORDER BY u.id"],
                "LEFT JOIN keeps every user; users with no orders appear "
                "once with NULL order columns.",
                "All left rows survive.", df(idx, i))
    # -- output: count with left join (0 counts)
    for i in range(9):
        setup, urows, orows = orders_setup(i + 3)
        expr, wrongs = [
            ("COUNT(o.id)", ["COUNT(*)", "COUNT(u.id)", "SUM(o.amount)"]),
            ("COALESCE(SUM(o.amount), 0)",
             ["SUM(o.amount)", "COUNT(o.id)", "AVG(o.amount)"]),
            ("COUNT(o.id), COALESCE(SUM(o.amount), 0)",
             ["COUNT(*), SUM(o.amount)", "SUM(o.amount), COUNT(o.id)",
              "COUNT(u.id), COALESCE(SUM(o.amount), 0)"]),
            ("COUNT(DISTINCT o.status)",
             ["COUNT(o.status)", "COUNT(*)", "COUNT(DISTINCT u.id)"]),
        ][i % 4]
        out_sql(b, L, "out-left-count", setup,
                f"SELECT u.name, {expr} FROM users u "
                f"LEFT JOIN orders o ON o.user_id = u.id "
                f"GROUP BY u.id, u.name ORDER BY u.id",
                [f"SELECT u.name, {w} FROM users u "
                 f"LEFT JOIN orders o ON o.user_id = u.id "
                 f"GROUP BY u.id, u.name ORDER BY u.id" for w in wrongs],
                "COUNT(o.id) ignores the NULL-extended row, giving 0 for "
                "orderless users; COUNT(*) would wrongly give 1. SUM over "
                "no orders is NULL, hence COALESCE to 0.",
                "Count the right table's key.", df(idx, i + 2))
    # -- output: anti-join
    for i in range(8):
        setup, urows, orows = orders_setup(i + 1)
        query, wrongs = [
            ("SELECT u.name FROM users u LEFT JOIN orders o "
             "ON o.user_id = u.id WHERE o.id IS NULL ORDER BY u.id",
             ["SELECT u.name FROM users u JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id",
              "SELECT DISTINCT u.name FROM users u JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id",
              "SELECT u.name FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id WHERE o.id IS NOT NULL ORDER BY u.id"]),
            ("SELECT u.name FROM users u WHERE NOT EXISTS "
             "(SELECT 1 FROM orders o WHERE o.user_id = u.id) ORDER BY u.id",
             ["SELECT u.name FROM users u WHERE EXISTS "
              "(SELECT 1 FROM orders o WHERE o.user_id = u.id) ORDER BY u.id",
              "SELECT name FROM orders ORDER BY id",
              "SELECT u.name FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id"]),
        ][i % 2]
        out_sql(b, L, "out-anti-join", setup, query, wrongs,
                "The anti-join pattern (LEFT JOIN + IS NULL, or NOT EXISTS) "
                "finds left rows with no match.",
                "No match means NULL right side.", df(idx, i + 4))
    # -- output: multi-table left joins + filter placement
    for i in range(8):
        users, urows = users_setup(i, 4)
        orders = table("orders", "id INTEGER, user_id INTEGER, "
                                 "amount INTEGER, status TEXT",
                       [(1, 1, 100, "paid"), (2, 1, 50, "pending"),
                        (3, 2, 70, "paid")])
        setup = users + "\n" + orders
        query, wrongs = [
            ("SELECT u.name, o.amount FROM users u LEFT JOIN orders o "
             "ON o.user_id = u.id AND o.status = 'paid' ORDER BY u.id, o.id",
             ["SELECT u.name, o.amount FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id WHERE o.status = 'paid' "
              "ORDER BY u.id, o.id",
              "SELECT u.name, o.amount FROM users u JOIN orders o "
              "ON o.user_id = u.id AND o.status = 'paid' ORDER BY u.id",
              "SELECT u.name, o.amount FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id, o.id"]),
            ("SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o "
             "ON o.user_id = u.id AND o.amount > 60 "
             "GROUP BY u.id, u.name ORDER BY u.id",
             ["SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id WHERE o.amount > 60 "
              "GROUP BY u.id, u.name ORDER BY u.id",
              "SELECT u.name, COUNT(*) FROM users u LEFT JOIN orders o "
              "ON o.user_id = u.id AND o.amount > 60 "
              "GROUP BY u.id, u.name ORDER BY u.id",
              "SELECT u.name, COUNT(o.id) FROM users u JOIN orders o "
              "ON o.user_id = u.id AND o.amount > 60 "
              "GROUP BY u.id, u.name ORDER BY u.id"]),
        ][i % 2]
        out_sql(b, L, "out-left-filter", setup, query, wrongs,
                "A condition on the right table in ON restricts matches but "
                "keeps all left rows; the same condition in WHERE would "
                "drop NULL-extended rows, turning it into an inner join.",
                "ON filters matches; WHERE filters result rows.",
                df(idx, i + 1))
    # -- mc facts
    b.facts(L, "mc-left-facts", [
        ("LEFT JOIN keeps…",
         "every row from the left table, with NULLs where the right side has no match",
         ["only matched rows", "every row from both tables",
          "only unmatched left rows"],
         "Left table is preserved.", "Left rows all survive.", 2),
        ("RIGHT JOIN is equivalent to…",
         "swapping the tables and using LEFT JOIN",
         ["INNER JOIN", "FULL JOIN always", "CROSS JOIN with a filter"],
         "Right join preserves the right table; most style guides prefer "
         "rewriting as LEFT JOIN.", "Swap and left-join.", 2),
        ("FULL OUTER JOIN returns…",
         "matched pairs plus unmatched rows from both sides, NULL-extended",
         ["only unmatched rows", "the Cartesian product",
          "matched pairs only"],
         "Both sides preserved. (SQLite supports FULL JOIN from 3.39.)",
         "Both sides survive.", 2),
        ("COUNT(*) after LEFT JOIN for a user with no orders gives…",
         "1, because the NULL-extended row still counts as a row",
         ["0", "NULL", "an error"],
         "Use COUNT(o.id) to get 0.", "Count the right key.", 2),
        ("WHERE o.status = 'paid' after LEFT JOIN orders o…",
         "removes users with no paid orders, effectively making it an inner join",
         ["keeps all users with NULL amounts",
          "filters only the orders shown but keeps users",
          "is a syntax error"],
         "NULL status fails the WHERE test. Put the condition in ON to "
         "preserve left rows.", "WHERE kills NULL-extended rows.", 3),
        ("COALESCE(SUM(o.amount), 0) in a left-join report…",
         "shows 0 instead of NULL for users with no orders",
         ["counts the orders", "rounds the sum",
          "excludes orderless users"],
         "SUM of no rows is NULL; COALESCE substitutes 0.",
         "NULL total to zero.", 2),
        ("Joining users LEFT JOIN orders LEFT JOIN items can inflate "
         "SUM(o.amount) because…",
         "each order repeats once per item (fan-out)",
         ["LEFT JOIN duplicates users", "SUM counts NULLs",
          "items has no key"],
         "Aggregate the 'one' side before joining the 'many' side, or use "
         "DISTINCT-aware aggregates.", "Fan-out inflates sums.", 3),
        ("Self LEFT JOIN for employees/managers keeps…",
         "the top boss, with NULL manager name",
         ["only employees with managers", "managers only",
          "duplicate boss rows per employee"],
         "Outer join preserves managerless employees.",
         "Boss survives with NULL.", 2),
    ])
    # -- mc pick query
    goals = [
        ("all users with their order counts, including zero-order users",
         "SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.name",
         ["SELECT u.name, COUNT(*) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.name",
          "SELECT u.name, COUNT(o.id) FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.name",
          "SELECT name, COUNT(*) FROM orders GROUP BY user_id"]),
        ("users who never ordered",
         "SELECT u.name FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL",
         ["SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL",
          "SELECT u.name FROM users u WHERE u.id NOT IN (SELECT id FROM orders)",
          "SELECT name FROM users WHERE id IS NULL"]),
        ("every product with units sold, 0 if never sold",
         "SELECT p.name, COALESCE(SUM(i.qty), 0) FROM products p LEFT JOIN order_items i ON i.product_id = p.id GROUP BY p.id, p.name",
         ["SELECT p.name, SUM(i.qty) FROM products p JOIN order_items i ON i.product_id = p.id GROUP BY p.id, p.name",
          "SELECT p.name, COUNT(*) FROM products p LEFT JOIN order_items i ON i.product_id = p.id GROUP BY p.id, p.name",
          "SELECT name, SUM(qty) FROM order_items GROUP BY product_id"]),
        ("all departments with headcount, including empty departments",
         "SELECT d.name, COUNT(e.id) FROM departments d LEFT JOIN employees e ON e.dept_id = d.id GROUP BY d.id, d.name",
         ["SELECT d.name, COUNT(*) FROM departments d LEFT JOIN employees e ON e.dept_id = d.id GROUP BY d.id, d.name",
          "SELECT dept, COUNT(*) FROM employees GROUP BY dept",
          "SELECT d.name FROM departments d JOIN employees e ON e.dept_id = d.id"]),
        ("users with their paid-order totals, keeping users with none",
         "SELECT u.name, COALESCE(SUM(o.amount), 0) FROM users u LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'paid' GROUP BY u.id, u.name",
         ["SELECT u.name, SUM(o.amount) FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.status = 'paid' GROUP BY u.id, u.name",
          "SELECT u.name, SUM(o.amount) FROM users u JOIN orders o ON o.user_id = u.id AND o.status = 'paid' GROUP BY u.id, u.name",
          "SELECT name, SUM(amount) FROM orders WHERE status = 'paid' GROUP BY user_id"]),
        ("categories with product counts, including empty categories",
         "SELECT c.name, COUNT(p.id) FROM categories c LEFT JOIN products p ON p.category_id = c.id GROUP BY c.id, c.name",
         ["SELECT category, COUNT(*) FROM products GROUP BY category",
          "SELECT c.name, COUNT(*) FROM categories c LEFT JOIN products p ON p.category_id = c.id GROUP BY c.id, c.name",
          "SELECT c.name FROM categories c JOIN products p ON p.category_id = c.id"]),
        ("employees and manager names, keeping the CEO",
         "SELECT e.name, m.name FROM employees e LEFT JOIN employees m ON m.id = e.manager_id",
         ["SELECT e.name, m.name FROM employees e JOIN employees m ON m.id = e.manager_id",
          "SELECT name, manager_id FROM employees",
          "SELECT e.name, m.name FROM employees e LEFT JOIN employees m ON m.manager_id = e.id"]),
        ("orders with customer name, keeping orders whose customer was deleted",
         "SELECT o.id, u.name FROM orders o LEFT JOIN users u ON u.id = o.user_id",
         ["SELECT o.id, u.name FROM orders o JOIN users u ON u.id = o.user_id",
          "SELECT o.id, u.name FROM users u LEFT JOIN orders o ON o.user_id = u.id",
          "SELECT id, user_id FROM orders"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-left", f"Which query lists {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Preserved table goes on the left.", df(idx, i + 3))
    # -- mc: multi-join reasoning
    b.facts(L, "mc-multi-join", [
        ("users LEFT JOIN orders JOIN products ON products.id = orders.product_id "
         "— users with no orders…",
         "disappear, because the inner JOIN to products cannot match their NULL order",
         ["stay with NULL product", "stay with their last product",
          "cause an error"],
         "A later inner join can undo an earlier outer join's preservation.",
         "Inner join downstream drops NULLs.", 3),
        ("To keep all users through two optional relationships, use…",
         "LEFT JOIN for both relationships",
         ["LEFT JOIN then INNER JOIN", "CROSS JOIN both",
          "GROUP BY user first"],
         "Each optional relationship needs its own outer join.",
         "Outer join each optional side.", 2),
        ("Pre-aggregating orders per user in a subquery before joining users "
         "mainly prevents…",
         "fan-out double counting when another many-side table joins later",
         ["NULL user names", "the need for GROUP BY anywhere",
          "index usage"],
         "Aggregate to one row per user first, then join safely.",
         "Shrink before joining.", 3),
        ("A LEFT JOIN with a WHERE on a left-table column (u.city = 'Cairo')…",
         "still preserves matching-city users with no orders",
         ["becomes an inner join", "drops all users",
          "must move to ON"],
         "Filtering the preserved side in WHERE is fine.",
         "Left-side filters are safe.", 3),
        ("EXISTS versus LEFT JOIN anti-join for 'users with no orders':",
         "both work; NOT EXISTS is often clearest and NULL-safe",
         ["only LEFT JOIN works", "NOT EXISTS returns duplicates",
          "EXISTS requires GROUP BY"],
         "NOT EXISTS avoids NOT IN's NULL trap too.",
         "NOT EXISTS is NULL-safe.", 3),
        ("Join order in FROM a LEFT JOIN b LEFT JOIN c is evaluated…",
         "left to right: (a LEFT JOIN b) LEFT JOIN c",
         ["right to left", "all at once with no order",
          "c joins a first"],
         "Joins associate left to right; parentheses can regroup.",
         "Left-associative joins.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A sales report must list every salesperson, even with zero sales "
         "this month. Pattern?",
         "salespeople LEFT JOIN sales (month filter in ON) with COALESCE(SUM, 0)",
         ["INNER JOIN with month filter in WHERE",
          "GROUP BY salesperson on sales only",
          "CROSS JOIN sales"],
         "Preserve people, restrict matches in ON, zero-fill totals.",
         "Left join plus ON filter.", 3),
        ("Churn analysis: users who ordered last year but not this year. "
         "Approach?",
         "Users with a last-year order, anti-joined against this-year orders (NOT EXISTS)",
         ["LEFT JOIN all orders and count",
          "GROUP BY user HAVING COUNT(*) = 1",
          "INNER JOIN orders twice on the same year"],
         "Set difference via anti-join.", "Had then, not now.", 3),
        ("A dashboard count of orders per user shows 1 for new users with no "
         "orders. Bug?",
         "COUNT(*) counts the NULL-extended row; use COUNT(o.id)",
         ["LEFT JOIN duplicates users", "GROUP BY is missing",
          "COALESCE is missing"],
         "Count right-side keys, not rows.", "COUNT(*) counts the placeholder.", 2),
        ("Joining orders to items then summing order totals double-counts. "
         "Robust fix?",
         "Aggregate items per order in a subquery/CTE first, then join",
         ["Add DISTINCT to SELECT", "Use LEFT JOIN instead of JOIN",
          "SUM(DISTINCT amount) as a general fix"],
         "Pre-aggregation avoids fan-out; SUM(DISTINCT) breaks with equal "
         "amounts.", "Aggregate before joining.", 3),
        ("Finding products never sold for a clearance list: use…",
         "products LEFT JOIN order_items WHERE item id IS NULL",
         ["products JOIN order_items WHERE qty = 0",
          "GROUP BY product HAVING COUNT(*) = 0 on items",
          "products WHERE stock > 0"],
         "Anti-join finds unsold products.", "No match = never sold.", 2),
        ("A report joins users->orders->payments and revenue is inflated "
         "because an order can have multiple payments. The sum should be "
         "taken from…",
         "payments alone (or pre-aggregated per order), not orders.amount after the fan-out",
         ["orders.amount with DISTINCT on the whole row",
          "users table", "COUNT(payments)"],
         "Sum at the grain you joined to, or pre-aggregate.",
         "Mind the grain.", 3),
        ("Optional profile data: users LEFT JOIN profiles. A user with two "
         "profile rows (data bug) appears twice. Prevention?",
         "A UNIQUE constraint on profiles.user_id enforcing one-to-one",
         ["DISTINCT in every query", "INNER JOIN instead",
          "ORDER BY profile id"],
         "Constraints enforce the intended cardinality.",
         "Enforce one-to-one.", 3),
    ])
    # -- tf
    b.truths(L, "tf-left", [
        ("LEFT JOIN preserves all rows of the left table.", True,
         "Unmatched left rows get NULL right columns.",
         "Left side preserved.", 2),
        ("COUNT(*) and COUNT(o.id) agree after a LEFT JOIN.", False,
         "COUNT(*) counts NULL-extended rows; COUNT(o.id) skips them.",
         "Placeholder row counts in COUNT(*).", 2),
        ("A WHERE condition on the right table can turn LEFT JOIN into "
         "inner-join behavior.", True,
         "NULL-extended rows fail most WHERE tests.",
         "WHERE drops placeholders.", 3),
        ("Putting a right-table condition in ON preserves left rows.", True,
         "ON restricts matches, not left-row survival.",
         "ON is match-only.", 3),
        ("FULL OUTER JOIN preserves unmatched rows from both sides.", True,
         "Both tables are preserved.", "Both sides survive.", 2),
        ("Anti-join (LEFT JOIN + IS NULL) and NOT EXISTS give the same "
         "users-with-no-orders result.", True,
         "Both express 'no match exists'.", "Same set difference.", 3),
        ("SUM over a left join is 0 for unmatched left rows automatically.",
         False, "It is NULL; COALESCE to 0.", "NULL until coalesced.", 2),
        ("RIGHT JOIN cannot be rewritten as LEFT JOIN.", False,
         "Swap table order and use LEFT JOIN.", "Swap sides.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT u.name, COUNT(*) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.name;",
         "Use COUNT(o.id) so orderless users count 0, not 1",
         ["Add DISTINCT", "Replace LEFT JOIN with JOIN",
          "Remove GROUP BY"],
         "COUNT(*) counts the NULL-extended row.", "Count right-side keys."),
        ("SELECT u.name, o.amount FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.status = 'paid';",
         "Move the status test into ON to keep users without paid orders",
         ["Quote 'paid' differently", "Add GROUP BY u.name",
          "Replace WHERE with ORDER BY"],
         "WHERE on o.status drops NULL-extended rows.",
         "ON preserves, WHERE filters."),
        ("SELECT u.name FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.id = NULL;",
         "Use IS NULL: WHERE o.id IS NULL",
         ["Use o.id == NULL", "Quote NULL", "Remove WHERE"],
         "= NULL is never true.", "IS NULL for missing."),
        ("SELECT u.name, SUM(o.amount) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.name;",
         "Wrap in COALESCE(SUM(o.amount), 0) if orderless users should show 0 instead of NULL",
         ["Replace SUM with COUNT", "Add WHERE o.amount > 0",
          "Remove GROUP BY"],
         "SUM of no orders is NULL.", "Zero-fill the total."),
        ("SELECT * FROM orders o RIGHT JOIN users u ON o.user_id = u.id;",
         "Prefer the clearer LEFT JOIN form: FROM users u LEFT JOIN orders o ON o.user_id = u.id",
         ["RIGHT JOIN is invalid in SQLite 3.45",
          "Add DISTINCT", "Remove ON"],
         "RIGHT JOIN works but LEFT JOIN reads better; preserved table "
         "first.", "Preserved table on the left."),
        ("SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.name;",
         "Group by u.id as well; two users sharing a name would merge into one group",
         ["Remove COUNT", "Quote u.name", "Add ORDER BY u.name only"],
         "Group by the key, not just the display name.",
         "Names are not unique."),
        ("SELECT d.name, COUNT(e.id) FROM departments d LEFT JOIN employees e ON e.dept_id = d.id GROUP BY d.id, d.name;",
         "Nothing is wrong; empty departments correctly show 0",
         ["COUNT(e.id) should be COUNT(*)", "LEFT JOIN should be JOIN",
          "GROUP BY needs HAVING"],
         "Correct zero-count pattern.", "Verify before fixing."),
        ("SELECT u.name FROM users u WHERE u.id NOT IN (SELECT user_id FROM orders);",
         "If orders.user_id can be NULL, NOT IN returns nothing; use NOT EXISTS instead",
         ["Quote user_id", "Replace NOT IN with IN",
          "Add DISTINCT to the subquery to fix NULLs"],
         "NULL in a NOT IN list poisons the result.",
         "NOT IN plus NULL trap."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "departments" in code:
            setup = (table("departments", "id INTEGER, name TEXT",
                           [(1, "eng"), (2, "legal")]) + "\n" +
                     table("employees", "id INTEGER, dept_id INTEGER",
                           [(1, 1), (2, 1)]))
        else:
            setup, _, _ = orders_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson9(b, L):
    idx = 8
    # -- output: HAVING filters
    for i in range(9):
        setup, rows = employees_setup(i)
        cond, wrongs = [
            ("COUNT(*) >= 2", ["COUNT(*) > 2", "COUNT(*) >= 1",
                               "SUM(salary) > 0"]),
            ("AVG(salary) > 4000", ["AVG(salary) >= 4000",
                                    "SUM(salary) > 4000",
                                    "MAX(salary) > 4000"]),
            ("SUM(salary) > 9000", ["SUM(salary) >= 9000",
                                    "COUNT(*) > 1", "AVG(salary) > 9000"]),
            ("MAX(salary) >= 6000", ["MAX(salary) > 6000",
                                     "MIN(salary) >= 6000",
                                     "COUNT(*) >= 2"]),
        ][i % 4]
        out_sql(b, L, "out-having", setup,
                f"SELECT dept, COUNT(*), SUM(salary) FROM employees "
                f"GROUP BY dept HAVING {cond} ORDER BY dept",
                [f"SELECT dept, COUNT(*), SUM(salary) FROM employees "
                 f"GROUP BY dept HAVING {w} ORDER BY dept" for w in wrongs],
                "HAVING filters whole groups after aggregation; groups "
                "failing the test disappear from the result.",
                "Aggregate first, then filter groups.", df(idx, i))
    # -- output: conditional aggregation CASE
    for i in range(9):
        setup, urows, orows = orders_setup(i)
        expr, wrongs = [
            ("SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid_n",
             ["SUM(CASE WHEN status = 'paid' THEN 0 ELSE 1 END)",
              "COUNT(*)", "SUM(amount)"]),
            ("SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END) AS paid_total",
             ["SUM(amount)", "SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END)",
              "COUNT(CASE WHEN status = 'paid' THEN amount END)"]),
            ("COUNT(CASE WHEN amount > 100 THEN 1 END) AS big_n",
             ["COUNT(*)", "SUM(CASE WHEN amount > 100 THEN amount ELSE 0 END)",
              "COUNT(CASE WHEN amount <= 100 THEN 1 END)"]),
            ("SUM(CASE WHEN status <> 'paid' THEN amount ELSE 0 END) AS unpaid_total",
             ["SUM(amount)", "SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END)",
              "COUNT(*)"]),
        ][i % 4]
        out_sql(b, L, "out-case-agg", setup,
                f"SELECT user_id, {expr} FROM orders GROUP BY user_id "
                f"ORDER BY user_id",
                [f"SELECT user_id, {w} FROM orders GROUP BY user_id "
                 f"ORDER BY user_id" for w in wrongs],
                "CASE inside an aggregate includes only matching rows in "
                "that aggregate, enabling per-status pivots in one pass.",
                "CASE decides each row's contribution.", df(idx, i + 2))
    # -- output: FILTER clause + ratios
    for i in range(8):
        setup, rows = products_setup(i + 2)
        expr, wrongs = [
            ("COUNT(*) FILTER (WHERE stock > 0)",
             ["COUNT(*)", "COUNT(*) FILTER (WHERE stock = 0)",
              "SUM(stock)"]),
            ("SUM(price) FILTER (WHERE category = 'audio')",
             ["SUM(price)", "COUNT(*) FILTER (WHERE category = 'audio')",
              "SUM(price) FILTER (WHERE category <> 'audio')"]),
            ("ROUND(100.0 * SUM(CASE WHEN stock > 0 THEN 1 ELSE 0 END) / "
             "COUNT(*), 1)",
             ["ROUND(100.0 * COUNT(*) / SUM(stock), 1)",
              "SUM(CASE WHEN stock > 0 THEN 1 ELSE 0 END)",
              "COUNT(*)"]),
            ("COUNT(DISTINCT category)",
             ["COUNT(category)", "COUNT(*)", "COUNT(DISTINCT price)"]),
        ][i % 4]
        out_sql(b, L, "out-filter-ratio", setup,
                f"SELECT {expr} FROM products",
                [f"SELECT {w} FROM products" for w in wrongs],
                "FILTER (WHERE ...) restricts which rows an aggregate sees "
                "(standard SQL, supported by SQLite/PostgreSQL). Ratios "
                "need a float multiplier to avoid integer division.",
                "Which rows does the aggregate see?", df(idx, i + 4))
    # -- output: WHERE + HAVING combined, duplicates finder
    for i in range(8):
        rows = [(1, NAMES[i], CITIES[i % 6]), (2, NAMES[(i + 1) % len(NAMES)], CITIES[i % 6]),
                (3, NAMES[i], CITIES[(i + 1) % 6]),
                (4, NAMES[(i + 2) % len(NAMES)], CITIES[i % 6]),
                (5, NAMES[(i + 1) % len(NAMES)], CITIES[(i + 2) % 6]),
                (6, NAMES[(i + 3) % len(NAMES)], CITIES[(i + 1) % 6])]
        setup = table("users", "id INTEGER, name TEXT, city TEXT", rows)
        query, wrongs = [
            ("SELECT name, COUNT(*) FROM users GROUP BY name "
             "HAVING COUNT(*) > 1 ORDER BY name",
             ["SELECT name, COUNT(*) FROM users GROUP BY name ORDER BY name",
              "SELECT name, COUNT(*) FROM users GROUP BY city "
              "HAVING COUNT(*) > 1 ORDER BY name",
              "SELECT DISTINCT name FROM users ORDER BY name"]),
            ("SELECT city, COUNT(*) FROM users WHERE name <> '"
             + NAMES[(i + 3) % len(NAMES)] + "' GROUP BY city HAVING COUNT(*) >= 2 "
             "ORDER BY city",
             ["SELECT city, COUNT(*) FROM users GROUP BY city "
              "HAVING COUNT(*) >= 2 ORDER BY city",
              "SELECT city, COUNT(*) FROM users WHERE name <> '"
              + NAMES[(i + 3) % len(NAMES)] + "' GROUP BY city ORDER BY city",
              "SELECT city, COUNT(*) FROM users GROUP BY city "
              "HAVING COUNT(*) > 2 ORDER BY city"]),
        ][i % 2]
        out_sql(b, L, "out-having-combo", setup, query, wrongs,
                "WHERE trims rows, GROUP BY buckets them, HAVING keeps "
                "only groups meeting the aggregate test — the classic "
                "duplicate-finder shape.",
                "Rows, then groups, then group filter.", df(idx, i + 1))
    # -- mc facts
    b.facts(L, "mc-having-facts", [
        ("HAVING differs from WHERE because HAVING…",
         "filters groups after aggregation and can test aggregates",
         ["filters rows before grouping", "sorts groups",
          "only works without GROUP BY"],
         "WHERE = rows, HAVING = groups.", "Groups versus rows.", 2),
        ("Why can't WHERE COUNT(*) > 5 work?",
         "WHERE runs before grouping, so no count exists yet",
         ["COUNT(*) needs an alias", "5 must be quoted",
          "WHERE only allows text comparisons"],
         "Logical order: WHERE before GROUP BY/HAVING.",
         "Too early for aggregates.", 2),
        ("HAVING without GROUP BY…",
         "treats the whole table as one group and filters that single row",
         ["is always a syntax error", "acts like WHERE on each row",
          "groups by every column"],
         "One implicit group; HAVING decides if its row appears.",
         "Single implicit group.", 3),
        ("SUM(CASE WHEN status='paid' THEN amount ELSE 0 END) computes…",
         "total amount of paid rows only, 0 if none",
         ["total of all rows", "count of paid rows",
          "NULL if any row is unpaid"],
         "Conditional aggregation pivots subsets in one pass.",
         "CASE gates the sum.", 2),
        ("COUNT(CASE WHEN x > 0 THEN 1 END) counts…",
         "rows where x > 0, because other rows produce NULL which COUNT skips",
         ["all rows", "rows where x <= 0", "distinct x values"],
         "Missing ELSE gives NULL; COUNT skips NULL.",
         "NULL results are not counted.", 3),
        ("FILTER (WHERE ...) versus CASE inside aggregate:",
         "both restrict aggregate input; FILTER is cleaner standard syntax where supported",
         ["FILTER changes grouping", "CASE is invalid inside aggregates",
          "FILTER works in WHERE"],
         "Same idea, different spelling.", "Two spellings, one idea.", 3),
        ("A ratio like SUM(paid)/COUNT(*) in SQLite needs care because…",
         "integer division truncates; multiply by 1.0 or CAST to REAL",
         ["SUM returns text", "COUNT(*) can be NULL",
          "division is not supported"],
         "Force float arithmetic for ratios.", "Avoid integer division.", 3),
        ("HAVING dept <> 'ops' (grouping by dept) is equivalent to…",
         "WHERE dept <> 'ops' before grouping, but WHERE is clearer and can use indexes earlier",
         ["nothing; it errors", "ORDER BY dept",
          "filtering after LIMIT"],
         "Group-key conditions can move to WHERE.",
         "Key filters belong in WHERE.", 3),
    ])
    # -- mc pick query
    goals = [
        ("departments with more than 5 employees",
         "SELECT dept, COUNT(*) FROM employees GROUP BY dept HAVING COUNT(*) > 5",
         ["SELECT dept, COUNT(*) FROM employees WHERE COUNT(*) > 5 GROUP BY dept",
          "SELECT dept FROM employees GROUP BY dept HAVING salary > 5",
          "SELECT dept, COUNT(*) FROM employees GROUP BY dept ORDER BY COUNT(*) > 5"]),
        ("users who placed at least 3 orders",
         "SELECT user_id, COUNT(*) FROM orders GROUP BY user_id HAVING COUNT(*) >= 3",
         ["SELECT user_id, COUNT(*) FROM orders WHERE COUNT(*) >= 3 GROUP BY user_id",
          "SELECT user_id FROM orders GROUP BY user_id HAVING amount >= 3",
          "SELECT DISTINCT user_id FROM orders LIMIT 3"]),
        ("paid and unpaid totals side by side per user",
         "SELECT user_id, SUM(CASE WHEN status='paid' THEN amount ELSE 0 END), SUM(CASE WHEN status<>'paid' THEN amount ELSE 0 END) FROM orders GROUP BY user_id",
         ["SELECT user_id, SUM(amount) FROM orders GROUP BY user_id, status",
          "SELECT user_id, COUNT(status) FROM orders GROUP BY user_id",
          "SELECT status, SUM(amount) FROM orders GROUP BY status"]),
        ("categories whose average price exceeds 100",
         "SELECT category, AVG(price) FROM products GROUP BY category HAVING AVG(price) > 100",
         ["SELECT category, AVG(price) FROM products WHERE AVG(price) > 100 GROUP BY category",
          "SELECT category FROM products WHERE price > 100 GROUP BY category",
          "SELECT category, AVG(price) FROM products GROUP BY category ORDER BY AVG(price) > 100"]),
        ("duplicate emails in users",
         "SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1",
         ["SELECT DISTINCT email FROM users",
          "SELECT email FROM users WHERE COUNT(*) > 1 GROUP BY email",
          "SELECT email, COUNT(*) FROM users GROUP BY email HAVING email > 1"]),
        ("percentage of orders that are paid, as a number 0-100",
         "SELECT 100.0 * SUM(CASE WHEN status='paid' THEN 1 ELSE 0 END) / COUNT(*) FROM orders",
         ["SELECT SUM(status='paid') / COUNT(*) FROM orders",
          "SELECT COUNT(status) / COUNT(*) FROM orders WHERE status='paid'",
          "SELECT AVG(status) FROM orders"]),
        ("cities with at least 2 users and average age over 30",
         "SELECT city FROM users GROUP BY city HAVING COUNT(*) >= 2 AND AVG(age) > 30",
         ["SELECT city FROM users WHERE COUNT(*) >= 2 GROUP BY city",
          "SELECT city FROM users GROUP BY city HAVING age > 30",
          "SELECT city FROM users WHERE age > 30 GROUP BY city HAVING COUNT(*) >= 2 as the exact equivalent"]),
        ("products categories with total stock under 10 (reorder alert)",
         "SELECT category, SUM(stock) FROM products GROUP BY category HAVING SUM(stock) < 10",
         ["SELECT category, SUM(stock) FROM products WHERE SUM(stock) < 10 GROUP BY category",
          "SELECT category FROM products WHERE stock < 10 GROUP BY category",
          "SELECT category, COUNT(*) FROM products GROUP BY category HAVING stock < 10"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-having", f"Which query finds {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Aggregate test goes in HAVING.", df(idx, i + 3))
    # -- mc: pivot / conditional patterns
    b.facts(L, "mc-conditional", [
        ("Pivoting statuses into columns in one query uses…",
         "one conditional aggregate per status value",
         ["one JOIN per status necessarily", "GROUP BY status only",
          "UNION of whole tables"],
         "CASE/FILTER per bucket makes columns from values.",
         "Values become columns.", 3),
        ("MAX(CASE WHEN dept='eng' THEN salary END) gives…",
         "the highest engineering salary, NULL if none",
         ["the highest salary overall", "count of engineers",
          "average engineering salary"],
         "Conditional MAX over the subset.", "Subset aggregate.", 3),
        ("Why ELSE 0 in SUM(CASE...) but no ELSE in COUNT(CASE...)?",
         "SUM needs 0 contributions to avoid NULL totals; COUNT relies on NULL to skip rows",
         ["style only; both behave identically always",
          "COUNT requires ELSE", "SUM errors without ELSE"],
         "Different NULL handling per aggregate.", "Mind each aggregate's NULL rule.", 3),
        ("Conditional aggregation versus separate filtered queries: main win is…",
         "one scan/pass producing all buckets consistently",
         ["it avoids GROUP BY entirely in all cases",
          "it uses no CASE", "it guarantees index usage"],
         "Single pass, consistent snapshot.", "One pass, all buckets.", 2),
        ("SUM(amount) FILTER (WHERE status='paid') in MySQL…",
         "is not supported; MySQL uses SUM(IF(...)) or CASE instead",
         ["works identically", "is standard in MySQL 5",
          "requires a plugin"],
         "FILTER is standard SQL/PostgreSQL/SQLite, not MySQL.",
         "Dialect support varies.", 3),
        ("A HAVING clause referencing a SELECT alias, HAVING n > 5…",
         "works in SQLite/MySQL but is not standard SQL; repeat the aggregate for portability",
         ["is standard everywhere", "never works",
          "requires ORDER BY n"],
         "Alias visibility in HAVING is an extension.",
         "Extension, not standard.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Fraud check: accounts with more than 10 orders in a day. Shape?",
         "GROUP BY user_id, date(created_at) HAVING COUNT(*) > 10",
         ["WHERE COUNT(*) > 10 GROUP BY user_id",
          "GROUP BY user_id HAVING amount > 10",
          "ORDER BY COUNT(*) DESC LIMIT 10"],
         "Group by user+day, filter groups by count.",
         "Group, then HAVING.", 3),
        ("A funnel report needs signups, activations, and purchases per "
         "cohort month in one row each. Technique?",
         "Conditional aggregation with one SUM(CASE...) per funnel step",
         ["Three separate tables", "GROUP BY step only",
          "CROSS JOIN events"],
         "Pivot steps into columns per cohort.", "Conditional aggregates.", 3),
        ("Data quality: find product SKUs appearing more than once. Use…",
         "GROUP BY sku HAVING COUNT(*) > 1",
         ["SELECT DISTINCT sku", "WHERE COUNT(*) > 1",
          "ORDER BY sku LIMIT 1"],
         "Duplicate finder = group + having.", "Group and count.", 2),
        ("Average order value per user, only for users with 5+ orders, "
         "sorted best first:",
         "GROUP BY user_id HAVING COUNT(*) >= 5 ORDER BY AVG(amount) DESC",
         ["WHERE COUNT(*) >= 5 GROUP BY user_id",
          "GROUP BY user_id ORDER BY AVG(amount) DESC LIMIT 5 as the same thing",
          "HAVING AVG(amount) >= 5 GROUP BY user_id"],
         "HAVING filters groups; ORDER BY sorts them.",
         "Filter groups, sort groups.", 3),
        ("A KPI shows paid share as 0 or 1 only. Likely bug?",
         "Integer division truncated the ratio; use 1.0 * numerator / denominator",
         ["COUNT(*) is NULL", "CASE needs ELSE 1",
          "GROUP BY is missing"],
         "Classic integer-division trap.", "Force float division.", 3),
        ("Filtering groups by a key condition in HAVING instead of WHERE "
         "mainly costs…",
         "performance/clarity: WHERE can prune rows (and use indexes) before grouping",
         ["correctness in all cases", "the ability to sort",
          "NULL handling of aggregates"],
         "Push row filters as early as possible.", "Filter early.", 2),
        ("Monthly active users: distinct users per month needs…",
         "GROUP BY month with COUNT(DISTINCT user_id)",
         ["COUNT(*) per month", "SUM(user_id) per month",
          "GROUP BY user_id, month with COUNT(*) as the final answer"],
         "Distinct users within each month group.",
         "Count distinct per group.", 3),
    ])
    # -- tf
    b.truths(L, "tf-having", [
        ("HAVING filters groups; WHERE filters rows.", True,
         "Different stages of the pipeline.", "Rows versus groups.", 2),
        ("WHERE can test aggregate results.", False,
         "Aggregates do not exist yet at WHERE time.",
         "Too early.", 2),
        ("SUM(CASE WHEN cond THEN x ELSE 0 END) sums x only where cond holds.",
         True, "Conditional aggregation.", "CASE gates rows.", 2),
        ("COUNT(CASE WHEN cond THEN 1 END) counts rows where cond is false.",
         False, "It counts rows where cond is true; false rows yield NULL.",
         "NULLs are skipped.", 3),
        ("HAVING can combine multiple aggregate tests with AND/OR.", True,
         "Any boolean expression over aggregates/keys works.",
         "Combine freely.", 2),
        ("FILTER (WHERE ...) is supported by every SQL database.", False,
         "Standard and in PostgreSQL/SQLite, but not MySQL/SQL Server.",
         "Dialect-dependent.", 3),
        ("Groups failing HAVING still appear with NULL aggregates.", False,
         "Failing groups are removed entirely.", "Groups vanish.", 2),
        ("Integer division can silently truncate ratio calculations.", True,
         "Multiply by 1.0 or cast.", "Watch division types.", 3),
    ])
    # -- bug
    bugs = [
        ("SELECT dept, SUM(salary) FROM employees WHERE SUM(salary) > 9000 GROUP BY dept;",
         "Move the aggregate test to HAVING: GROUP BY dept HAVING SUM(salary) > 9000",
         ["Quote COUNT(*)", "Replace WHERE with ORDER BY",
          "Remove GROUP BY"],
         "WHERE cannot see aggregates.", "HAVING filters groups."),
        ("SELECT user_id, SUM(CASE status = 'paid' THEN amount END) FROM orders GROUP BY user_id;",
         "CASE needs WHEN: SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END)",
         ["Remove SUM", "Quote status", "Replace CASE with IF in standard SQL"],
         "Searched CASE syntax is CASE WHEN cond THEN ...",
         "Missing WHEN."),
        ("SELECT category, AVG(price) AS avg_price FROM products GROUP BY category HAVING price > 100;",
         "HAVING must test the aggregate: HAVING AVG(price) > 100",
         ["Quote price", "Move HAVING before GROUP BY",
          "Replace AVG with SUM"],
         "Bare price is not a group property.", "Aggregate in HAVING."),
        ("SELECT status, COUNT(*) FROM orders GROUP BY status HAVING COUNT(*) > 1 ORDER BY status;",
         "Nothing is wrong; statuses with more than one order, sorted",
         ["HAVING must come before GROUP BY",
          "COUNT(*) cannot be in HAVING", "status cannot be grouped"],
         "Valid group filter.", "Verify before fixing."),
        ("SELECT user_id, COUNT(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) FROM orders GROUP BY user_id;",
         "COUNT counts the ELSE 0 rows too; drop ELSE (NULL) or use SUM(CASE...THEN 1 ELSE 0 END)",
         ["Add DISTINCT", "Replace COUNT with AVG",
          "Quote 'paid' differently"],
         "COUNT counts non-NULL, including 0.", "ELSE 0 defeats COUNT."),
        ("SELECT dept, SUM(salary) FROM employees GROUP BY dept HAVING SUM(salary) > AVG(salary);",
         "This compares group total to group average — valid SQL, but almost always true for groups over 1; check the intended threshold",
         ["It is a syntax error", "HAVING cannot contain two aggregates",
          "SUM and AVG cannot coexist"],
         "Valid but probably not the intended business rule.",
         "Valid syntax, dubious logic."),
        ("SELECT city, COUNT(*) n FROM users GROUP BY city HAVING n >= 2;",
         "Alias in HAVING is a SQLite/MySQL extension; portable form: HAVING COUNT(*) >= 2",
         ["n must be quoted", "Remove GROUP BY", "Replace HAVING with WHERE n >= 2"],
         "Standard SQL does not expose aliases to HAVING.",
         "Repeat the aggregate."),
        ("SELECT user_id, SUM(amount)/COUNT(*) AS avg_amt FROM orders GROUP BY user_id;",
         "In SQLite integer division truncates; use AVG(amount) or SUM(amount)*1.0/COUNT(*)",
         ["Quote amount", "Remove GROUP BY", "Replace SUM with TOTAL"],
         "Integer division trap.", "Force float math."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "employees" in code:
            setup, _ = employees_setup(i)
        elif "products" in code:
            setup, _ = products_setup(i)
        elif "users" in code:
            setup, _ = users_setup(i)
        else:
            setup, _, _ = orders_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson10(b, L):
    idx = 9
    # -- output: scalar subquery comparison
    for i in range(9):
        setup, rows = products_setup(i)
        query, wrongs = [
            ("SELECT name, price FROM products WHERE price > "
             "(SELECT AVG(price) FROM products) ORDER BY price",
             ["SELECT name, price FROM products WHERE price >= "
              "(SELECT AVG(price) FROM products) ORDER BY price",
              "SELECT name, price FROM products WHERE price > "
              "(SELECT MAX(price) FROM products) ORDER BY price",
              "SELECT name, price FROM products ORDER BY price DESC LIMIT 2"]),
            ("SELECT name, price FROM products WHERE price = "
             "(SELECT MAX(price) FROM products)",
             ["SELECT name, price FROM products WHERE price = "
              "(SELECT MIN(price) FROM products)",
              "SELECT name, MAX(price) FROM products",
              "SELECT name, price FROM products ORDER BY price LIMIT 1"]),
            ("SELECT name, price, price - (SELECT MIN(price) FROM products) "
             "AS above_min FROM products ORDER BY id LIMIT 3",
             ["SELECT name, price, price - (SELECT MAX(price) FROM products) "
              "FROM products ORDER BY id LIMIT 3",
              "SELECT name, price FROM products ORDER BY id LIMIT 3",
              "SELECT name, price, price + (SELECT MIN(price) FROM products) "
              "FROM products ORDER BY id LIMIT 3"]),
            ("SELECT name FROM products WHERE stock > "
             "(SELECT AVG(stock) FROM products) ORDER BY name",
             ["SELECT name FROM products WHERE stock >= "
              "(SELECT AVG(stock) FROM products) ORDER BY name",
              "SELECT name FROM products WHERE stock > 0 ORDER BY name",
              "SELECT name FROM products ORDER BY stock DESC LIMIT 2"]),
        ][i % 4]
        out_sql(b, L, "out-scalar-sub", setup, query, wrongs,
                "A scalar subquery returns one value that the outer query "
                "compares each row against.",
                "Compute the inner value first.", df(idx, i))
    # -- output: IN / EXISTS subqueries
    for i in range(9):
        setup, urows, orows = orders_setup(i)
        query, wrongs = [
            ("SELECT name FROM users WHERE id IN "
             "(SELECT user_id FROM orders WHERE amount > 100) ORDER BY id",
             ["SELECT name FROM users WHERE id NOT IN "
              "(SELECT user_id FROM orders WHERE amount > 100) ORDER BY id",
              "SELECT name FROM users WHERE id IN "
              "(SELECT id FROM orders WHERE amount > 100) ORDER BY id",
              "SELECT DISTINCT u.name FROM users u JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id"]),
            ("SELECT name FROM users u WHERE EXISTS "
             "(SELECT 1 FROM orders o WHERE o.user_id = u.id "
             "AND o.status = 'paid') ORDER BY u.id",
             ["SELECT name FROM users u WHERE NOT EXISTS "
              "(SELECT 1 FROM orders o WHERE o.user_id = u.id "
              "AND o.status = 'paid') ORDER BY u.id",
              "SELECT name FROM users u WHERE EXISTS "
              "(SELECT 1 FROM orders o WHERE o.status = 'paid') ORDER BY u.id",
              "SELECT DISTINCT u.name FROM users u JOIN orders o "
              "ON o.user_id = u.id ORDER BY u.id"]),
            ("SELECT name FROM users WHERE id NOT IN "
             "(SELECT user_id FROM orders) ORDER BY id",
             ["SELECT name FROM users WHERE id IN "
              "(SELECT user_id FROM orders) ORDER BY id",
              "SELECT name FROM users ORDER BY id",
              "SELECT name FROM users WHERE id NOT IN "
              "(SELECT id FROM orders) ORDER BY id"]),
            ("SELECT name, (SELECT COUNT(*) FROM orders o "
             "WHERE o.user_id = u.id) AS n FROM users u ORDER BY u.id",
             ["SELECT name, (SELECT COUNT(*) FROM orders) AS n "
              "FROM users u ORDER BY u.id",
              "SELECT u.name, COUNT(o.id) FROM users u JOIN orders o "
              "ON o.user_id = u.id GROUP BY u.id ORDER BY u.id",
              "SELECT name, (SELECT SUM(amount) FROM orders o "
              "WHERE o.user_id = u.id) AS n FROM users u ORDER BY u.id"]),
        ][i % 4]
        out_sql(b, L, "out-in-exists", setup, query, wrongs,
                "IN tests membership in the subquery's set; EXISTS tests "
                "whether a correlated match exists. Correlated subqueries "
                "reference the outer row.",
                "Evaluate the inner query per outer row where correlated.",
                df(idx, i + 2))
    # -- output: CTEs
    for i in range(8):
        setup, urows, orows = orders_setup(i + 2)
        query, wrongs = [
            ("WITH totals AS (SELECT user_id, SUM(amount) AS total "
             "FROM orders GROUP BY user_id) "
             "SELECT user_id, total FROM totals WHERE total > 100 "
             "ORDER BY user_id",
             ["WITH totals AS (SELECT user_id, SUM(amount) AS total "
              "FROM orders GROUP BY user_id) "
              "SELECT user_id, total FROM totals ORDER BY user_id",
              "SELECT user_id, SUM(amount) FROM orders GROUP BY user_id "
              "HAVING SUM(amount) > 100 ORDER BY user_id DESC",
              "WITH totals AS (SELECT user_id, COUNT(*) AS total "
              "FROM orders GROUP BY user_id) "
              "SELECT user_id, total FROM totals WHERE total > 100 "
              "ORDER BY user_id"]),
            ("WITH paid AS (SELECT * FROM orders WHERE status = 'paid') "
             "SELECT COUNT(*), SUM(amount) FROM paid",
             ["SELECT COUNT(*), SUM(amount) FROM orders",
              "WITH paid AS (SELECT * FROM orders WHERE status <> 'paid') "
              "SELECT COUNT(*), SUM(amount) FROM paid",
              "SELECT COUNT(*) FROM orders WHERE status = 'paid'"]),
            ("WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL "
             "SELECT n + 1 FROM seq WHERE n < 5) SELECT n FROM seq",
             ["WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL "
              "SELECT n + 1 FROM seq WHERE n < 4) SELECT n FROM seq",
              "WITH RECURSIVE seq(n) AS (SELECT 0 UNION ALL "
              "SELECT n + 1 FROM seq WHERE n < 5) SELECT n FROM seq",
              "SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3"]),
            ("WITH ranked AS (SELECT user_id, SUM(amount) AS total "
             "FROM orders GROUP BY user_id) "
             "SELECT user_id, total FROM ranked ORDER BY total DESC, user_id "
             "LIMIT 2",
             ["WITH ranked AS (SELECT user_id, SUM(amount) AS total "
              "FROM orders GROUP BY user_id) "
              "SELECT user_id, total FROM ranked ORDER BY total ASC, user_id "
              "LIMIT 2",
              "SELECT user_id, SUM(amount) FROM orders GROUP BY user_id "
              "ORDER BY user_id LIMIT 2",
              "WITH ranked AS (SELECT user_id, COUNT(*) AS total "
              "FROM orders GROUP BY user_id) "
              "SELECT user_id, total FROM ranked ORDER BY total DESC LIMIT 2"]),
        ][i % 4]
        out_sql(b, L, "out-cte", setup, query, wrongs,
                "A CTE (WITH ...) names a sub-result so the main query can "
                "filter/aggregate it readably; RECURSIVE CTEs iterate until "
                "their stop condition.",
                "Compute the named step first.", df(idx, i + 4))
    # -- output: derived table / subquery in FROM
    for i in range(8):
        setup, rows = employees_setup(i)
        query, wrongs = [
            ("SELECT dept, avg_sal FROM (SELECT dept, AVG(salary) AS avg_sal "
             "FROM employees GROUP BY dept) WHERE avg_sal > 4000 ORDER BY dept",
             ["SELECT dept, AVG(salary) FROM employees GROUP BY dept "
              "ORDER BY dept",
              "SELECT dept, avg_sal FROM (SELECT dept, SUM(salary) AS avg_sal "
              "FROM employees GROUP BY dept) WHERE avg_sal > 4000 ORDER BY dept",
              "SELECT dept, avg_sal FROM (SELECT dept, AVG(salary) AS avg_sal "
              "FROM employees GROUP BY dept) WHERE avg_sal < 4000 ORDER BY dept"]),
            ("SELECT COUNT(*) FROM (SELECT DISTINCT dept FROM employees)",
             ["SELECT COUNT(*) FROM employees",
              "SELECT COUNT(DISTINCT salary) FROM employees",
              "SELECT COUNT(*) FROM (SELECT dept FROM employees)"]),
            ("SELECT name, salary FROM employees WHERE salary > "
             "(SELECT AVG(salary) FROM employees e2 WHERE e2.dept = employees.dept) "
             "ORDER BY id",
             ["SELECT name, salary FROM employees WHERE salary > "
              "(SELECT AVG(salary) FROM employees) ORDER BY id",
              "SELECT name, salary FROM employees WHERE salary >= "
              "(SELECT AVG(salary) FROM employees e2 WHERE e2.dept = employees.dept) "
              "ORDER BY id",
              "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 3"]),
        ][i % 3]
        out_sql(b, L, "out-derived", setup, query, wrongs,
                "A subquery in FROM (derived table) produces rows the outer "
                "query then filters; correlated scalar subqueries compare "
                "each row to its own group's aggregate.",
                "Inner result first, then outer filter.", df(idx, i + 1))
    # -- mc facts
    b.facts(L, "mc-subquery-facts", [
        ("A scalar subquery must return…",
         "at most one row and one column (zero rows gives NULL)",
         ["exactly one row always", "any number of rows",
          "one column but many rows"],
         "Scalar context needs a single value.", "One value or NULL.", 2),
        ("A correlated subquery is one that…",
         "references columns of the outer query, so it conceptually runs per outer row",
         ["runs once before the outer query", "contains a JOIN",
          "returns correlated columns"],
         "Outer reference = correlated.", "References the outer row.", 2),
        ("EXISTS (SELECT 1 ...) cares about…",
         "whether any row matches; the selected values are irrelevant",
         ["the value 1 specifically", "the count of rows",
          "the first column's type"],
         "Existence only.", "Any row at all?", 2),
        ("NOT IN with a subquery that can return NULL…",
         "returns no rows at all, because comparisons with NULL are unknown",
         ["ignores the NULL", "errors", "treats NULL as 0"],
         "Classic trap; prefer NOT EXISTS.", "NULL poisons NOT IN.", 3),
        ("A CTE defined with WITH can be referenced…",
         "multiple times in the main query (and by later CTEs)",
         ["only once", "only in WHERE", "only after COMMIT"],
         "Named sub-results are reusable within the statement.",
         "Define once, use many times.", 2),
        ("Recursive CTEs need…",
         "an anchor member, a recursive member joined by UNION ALL, and a stop condition",
         ["a LOOP keyword", "an index", "GROUP BY"],
         "Anchor + recursion + termination.", "Base case plus step.", 3),
        ("Subquery in FROM (derived table) in standard SQL requires…",
         "an alias for the derived table",
         ["a WHERE clause", "DISTINCT", "an index"],
         "Derived tables need names (SQLite is lenient).",
         "Name the derived table.", 3),
        ("ANY/SOME and ALL: x > ANY (subquery) means…",
         "x exceeds at least one value from the subquery",
         ["x exceeds every value", "x equals some value",
          "x is greater than the count"],
         "ANY = at least one; ALL = every one.", "ANY one, ALL every.", 3),
    ])
    # -- mc pick query
    goals = [
        ("products pricier than the average product",
         "SELECT name FROM products WHERE price > (SELECT AVG(price) FROM products)",
         ["SELECT name FROM products WHERE price > AVG(price)",
          "SELECT name, AVG(price) FROM products GROUP BY name",
          "SELECT name FROM products HAVING price > AVG(price)"]),
        ("users who have placed at least one order (no duplicates)",
         "SELECT name FROM users u WHERE EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id)",
         ["SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id",
          "SELECT name FROM users WHERE id = (SELECT user_id FROM orders)",
          "SELECT name FROM orders"]),
        ("users who never ordered, NULL-safe",
         "SELECT name FROM users u WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id)",
         ["SELECT name FROM users WHERE id NOT IN (SELECT user_id FROM orders) as the NULL-safe form",
          "SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL",
          "SELECT name FROM users WHERE id IS NULL"]),
        ("each employee with their department's average salary beside them",
         "SELECT name, salary, (SELECT AVG(salary) FROM employees e2 WHERE e2.dept = e.dept) FROM employees e",
         ["SELECT name, salary, AVG(salary) FROM employees GROUP BY dept",
          "SELECT name, salary FROM employees WHERE salary > AVG(salary)",
          "SELECT dept, AVG(salary) FROM employees GROUP BY dept"]),
        ("top 3 customers by total spend, using a CTE",
         "WITH t AS (SELECT user_id, SUM(amount) AS total FROM orders GROUP BY user_id) SELECT * FROM t ORDER BY total DESC LIMIT 3",
         ["WITH t AS (SELECT * FROM orders) SELECT * FROM t LIMIT 3",
          "SELECT user_id, SUM(amount) FROM orders ORDER BY total DESC LIMIT 3",
          "WITH t AS (SELECT user_id FROM orders) SELECT * FROM t ORDER BY user_id LIMIT 3"]),
        ("orders larger than every order of user 1",
         "SELECT * FROM orders WHERE amount > ALL (SELECT amount FROM orders WHERE user_id = 1)",
         ["SELECT * FROM orders WHERE amount > ANY (SELECT amount FROM orders WHERE user_id = 1)",
          "SELECT * FROM orders WHERE amount > (SELECT amount FROM orders WHERE user_id = 1)",
          "SELECT * FROM orders WHERE user_id <> 1 ORDER BY amount DESC LIMIT 1 as the equivalent"]),
        ("a generated series of numbers 1 to 10",
         "WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM s WHERE n < 10) SELECT n FROM s",
         ["SELECT n FROM numbers WHERE n BETWEEN 1 AND 10 without such a table",
          "WITH s AS (SELECT 1) SELECT n + 1 FROM s",
          "SELECT 1..10"]),
        ("departments whose average salary beats the company average",
         "SELECT dept FROM employees GROUP BY dept HAVING AVG(salary) > (SELECT AVG(salary) FROM employees)",
         ["SELECT dept FROM employees WHERE salary > (SELECT AVG(salary) FROM employees) GROUP BY dept as the same thing",
          "SELECT dept, AVG(salary) FROM employees HAVING AVG(salary) > 0",
          "SELECT DISTINCT dept FROM employees WHERE AVG(salary) > (SELECT AVG(salary) FROM employees)"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-subquery", f"Which query finds {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Inner query computes the comparison set/value.", df(idx, i + 3))
    # -- mc: CTE vs subquery vs view
    b.facts(L, "mc-cte-facts", [
        ("CTE versus nested subquery: the main advantage of a CTE is…",
         "readability and reuse; performance is usually equivalent (database-dependent)",
         ["CTEs always materialize and are faster",
          "subqueries cannot aggregate", "CTEs persist like tables"],
         "CTEs are named, reusable steps within one statement.",
         "Readability first.", 2),
        ("A VIEW differs from a CTE because a view…",
         "is a stored schema object reusable across queries/sessions",
         ["is faster by definition", "can contain parameters",
          "exists only in one statement"],
         "Views persist; CTEs are statement-local.", "Stored versus local.", 2),
        ("WITH ... UPDATE/INSERT/DELETE (data-modifying CTEs) are…",
         "a PostgreSQL feature; not available in SQLite/standard SQL",
         ["standard SQL", "available in SQLite", "required for CTEs"],
         "Dialect feature, know your database.", "PostgreSQL extension.", 3),
        ("Chaining CTEs (WITH a AS (...), b AS (SELECT ... FROM a)) lets you…",
         "build multi-step transformations where each step feeds the next",
         ["run statements in parallel transactions",
          "create permanent tables", "avoid SELECT"],
         "Pipeline of named steps.", "Stepwise pipeline.", 2),
        ("A recursive CTE without a stop condition…",
         "runs until the database errors or a recursion limit hits",
         ["stops after one iteration", "returns the anchor only",
          "is rejected at parse time always"],
         "Termination is your responsibility.", "Always add a stop.", 3),
        ("Materialization hints (AS MATERIALIZED) in PostgreSQL/SQLite…",
         "control whether a CTE is computed once and stored or inlined",
         ["create an index", "make the CTE a view",
          "force parallel execution"],
         "Optimization fence control where supported.",
         "Compute once or inline.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Second-highest salary (distinct) without window functions: use…",
         "SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)",
         ["SELECT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1 as always-correct with ties",
          "SELECT AVG(salary) FROM employees",
          "SELECT MAX(salary) - 1 FROM employees"],
         "Max below the max handles ties correctly.",
         "Max of the rest.", 3),
        ("Users who ordered in both January and February: cleanest shape?",
         "EXISTS January order AND EXISTS February order (or INTERSECT of user sets)",
         ["GROUP BY user HAVING COUNT(*) = 2",
          "JOIN orders twice without date filters",
          "WHERE month IN (1, 2) GROUP BY user as sufficient"],
         "Both conditions must hold per user.", "Exists in both months.", 3),
        ("A report query nests subqueries four levels deep and nobody can "
         "read it. Refactor to…",
         "a chain of CTEs, one named step per level",
         ["a single JOIN with no subqueries at any cost",
          "application-side loops", "a temporary table per level always"],
         "Named steps restore readability.", "Name each step.", 2),
        ("Finding each user's latest order: correlated subquery approach is…",
         "WHERE o.created_at = (SELECT MAX(created_at) FROM orders WHERE user_id = o.user_id) — mind ties",
         ["GROUP BY user_id with MAX(amount)",
          "ORDER BY created_at DESC LIMIT 1 for all users",
          "DISTINCT user_id"],
         "Per-user max via correlation; ties need care.",
         "Latest per group.", 3),
        ("Anti-join choice for deleting orphan order_items: NOT EXISTS is "
         "preferred over NOT IN because…",
         "NOT IN breaks if the subquery yields NULL; NOT EXISTS is NULL-safe",
         ["NOT EXISTS is always faster", "NOT IN cannot be used in DELETE",
          "EXISTS deletes rows itself"],
         "NULL safety decides.", "NULL-safe anti-join.", 3),
        ("A scalar subquery returns two rows and the query errors. Fix "
         "options include…",
         "aggregate it (MAX/AVG), LIMIT 1 with ORDER BY, or switch to IN/EXISTS as semantics require",
         ["add DISTINCT to the outer query", "quote the subquery",
          "move it to ORDER BY"],
         "Scalar context demands one value.", "One row, one column.", 3),
        ("Generating a date spine for a report without a calendar table: use…",
         "a recursive CTE generating each date in range",
         ["GROUP BY date on sparse data", "CROSS JOIN users",
          "SELECT DISTINCT created_at"],
         "Recursive CTE builds the spine.", "Generate the missing days.", 3),
    ])
    # -- tf
    b.truths(L, "tf-subquery", [
        ("A scalar subquery returning zero rows yields NULL.", True,
         "No value means unknown.", "Empty scalar is NULL.", 2),
        ("EXISTS cares about the values the subquery selects.", False,
         "Only row existence matters.", "Existence only.", 2),
        ("NOT IN is safe even when the subquery can return NULL.", False,
         "NULL makes NOT IN return nothing.", "NULL trap.", 3),
        ("CTEs can reference earlier CTEs in the same WITH.", True,
         "Chained steps build on each other.", "Pipeline steps.", 2),
        ("Correlated subqueries reference outer-query columns.", True,
         "That is the definition.", "Outer reference.", 2),
        ("Recursive CTEs require UNION ALL between anchor and recursive parts.",
         True, "Anchor UNION ALL recursive step.", "Anchor plus step.", 3),
        ("IN (subquery) and = ANY (subquery) are equivalent.", True,
         "Membership equals equality to some value.", "IN means = ANY.", 3),
        ("A subquery in FROM is called a derived table.", True,
         "It acts as a table for the outer query.", "Derived table.", 2),
    ])
    # -- bug
    bugs = [
        ("SELECT name FROM products WHERE price > AVG(price);",
         "Aggregates need a subquery: WHERE price > (SELECT AVG(price) FROM products)",
         ["Add GROUP BY name", "Quote AVG(price)",
          "Replace WHERE with HAVING price > AVG(price) as a per-row filter"],
         "No aggregate in plain WHERE.", "Subquery computes the average."),
        ("SELECT name FROM users WHERE id = (SELECT user_id FROM orders);",
         "The subquery returns many rows; use IN instead of =",
         ["Add DISTINCT to users", "Quote user_id",
          "Replace id with name"],
         "Scalar = cannot take a set.", "Set needs IN."),
        ("WITH totals AS (SELECT user_id, SUM(amount) total FROM orders GROUP BY user_id) SELECT * FROM totals WHERE total > 100;",
         "Nothing is wrong; CTE plus filter on its column",
         ["CTEs cannot be filtered", "total needs AS in SQLite",
          "WITH must come after SELECT"],
         "Valid CTE query.", "Verify before fixing."),
        ("SELECT name FROM users u WHERE EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id AND o.amount > 1000);",
         "Nothing is wrong; users with a big order",
         ["EXISTS needs SELECT *", "u.id must be quoted",
          "Correlated subqueries are invalid"],
         "Valid correlated EXISTS.", "Check semantics, not just syntax."),
        ("SELECT dept, AVG(salary) FROM employees GROUP BY dept HAVING AVG(salary) > (SELECT AVG(salary) FROM employees WHERE dept = employees.dept);",
         "The correlated subquery compares dept average to itself; drop the correlation for company average",
         ["Add DISTINCT", "Quote dept", "Replace HAVING with WHERE"],
         "Self-comparison is always false.", "Compare to the whole company."),
        ("WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM s) SELECT n FROM s;",
         "Add a stop condition: WHERE n < 100 in the recursive member",
         ["Remove RECURSIVE", "Replace UNION ALL with UNION to stop it",
          "Add GROUP BY n"],
         "Unbounded recursion.", "Termination condition missing."),
        ("SELECT * FROM (SELECT dept, COUNT(*) AS n FROM employees GROUP BY dept) WHERE n > 2;",
         "In standard SQL the derived table needs an alias: ... ) AS t WHERE n > 2 (SQLite tolerates it)",
         ["n must be quoted", "Remove the outer SELECT",
          "GROUP BY cannot be in a subquery"],
         "Derived tables need names in standard SQL.",
         "Alias the derived table."),
        ("SELECT name FROM users WHERE id NOT IN (SELECT user_id FROM orders WHERE user_id IS NOT NULL);",
         "This actually fixes the NULL trap by filtering NULLs; NOT EXISTS is the cleaner equivalent",
         ["NOT IN is still broken here", "Remove the WHERE in the subquery",
          "Replace NOT IN with IN"],
         "Filtering NULLs makes NOT IN behave.", "NULLs removed, trap avoided."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "products" in code:
            setup, _ = products_setup(i)
        elif "employees" in code:
            setup, _ = employees_setup(i)
        else:
            setup, _, _ = orders_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson11(b, L):
    idx = 10
    # -- output: ROW_NUMBER / RANK / DENSE_RANK
    for i in range(9):
        rows = [(1, NAMES[i], "eng", 5000), (2, NAMES[(i + 1) % len(NAMES)], "eng", 5000),
                (3, NAMES[(i + 2) % len(NAMES)], "eng", 4000), (4, NAMES[(i + 3) % len(NAMES)], "ops", 6000),
                (5, NAMES[(i + 4) % len(NAMES)], "ops", 3000)]
        setup = table("employees",
                      "id INTEGER, name TEXT, dept TEXT, salary INTEGER",
                      rows)
        fn, wrongs = [
            ("ROW_NUMBER() OVER (ORDER BY salary DESC)",
             ["RANK() OVER (ORDER BY salary DESC)",
              "DENSE_RANK() OVER (ORDER BY salary DESC)",
              "ROW_NUMBER() OVER (ORDER BY salary ASC)"]),
            ("RANK() OVER (ORDER BY salary DESC)",
             ["ROW_NUMBER() OVER (ORDER BY salary DESC)",
              "DENSE_RANK() OVER (ORDER BY salary DESC)",
              "RANK() OVER (ORDER BY salary ASC)"]),
            ("DENSE_RANK() OVER (ORDER BY salary DESC)",
             ["RANK() OVER (ORDER BY salary DESC)",
              "ROW_NUMBER() OVER (ORDER BY salary DESC)",
              "DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC)"]),
            ("ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC)",
             ["ROW_NUMBER() OVER (ORDER BY salary DESC)",
              "RANK() OVER (PARTITION BY dept ORDER BY salary DESC)",
              "ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary ASC)"]),
        ][i % 4]
        out_sql(b, L, "out-ranking", setup,
                f"SELECT name, dept, salary, {fn} AS r FROM employees "
                f"ORDER BY salary DESC, id",
                [f"SELECT name, dept, salary, {w} AS r FROM employees "
                 f"ORDER BY salary DESC, id" for w in wrongs],
                "ROW_NUMBER is always unique; RANK shares ranks and skips "
                "after ties; DENSE_RANK shares without skipping. PARTITION "
                "BY restarts numbering per group.",
                "How are ties numbered?", df(idx, i))
    # -- output: running totals / window aggregates
    for i in range(9):
        rows = [(1, "2026-01-01", 100 + i * 10), (2, "2026-01-02", 50 + i * 5),
                (3, "2026-01-03", 200 + i * 10), (4, "2026-01-04", 30 + i * 5)]
        setup = table("sales", "id INTEGER, day TEXT, amount INTEGER", rows)
        expr, wrongs = [
            ("SUM(amount) OVER (ORDER BY day)",
             ["SUM(amount) OVER ()", "SUM(amount) OVER (ORDER BY day DESC)",
              "COUNT(*) OVER (ORDER BY day)"]),
            ("SUM(amount) OVER ()",
             ["SUM(amount) OVER (ORDER BY day)", "AVG(amount) OVER ()",
              "MAX(amount) OVER ()"]),
            ("ROUND(AVG(amount) OVER (ORDER BY day ROWS BETWEEN 1 PRECEDING "
             "AND CURRENT ROW), 1)",
             ["ROUND(AVG(amount) OVER (), 1)",
              "SUM(amount) OVER (ORDER BY day)",
              "ROUND(AVG(amount) OVER (ORDER BY day ROWS BETWEEN CURRENT ROW "
              "AND 1 FOLLOWING), 1)"]),
            ("amount - LAG(amount) OVER (ORDER BY day)",
             ["amount - LEAD(amount) OVER (ORDER BY day)",
              "LAG(amount) OVER (ORDER BY day)",
              "amount + LAG(amount) OVER (ORDER BY day)"]),
        ][i % 4]
        out_sql(b, L, "out-window-agg", setup,
                f"SELECT day, amount, {expr} AS w FROM sales ORDER BY day",
                [f"SELECT day, amount, {w} AS w FROM sales ORDER BY day"
                 for w in wrongs],
                "Window aggregates compute over a frame of related rows "
                "without collapsing them: ORDER BY in OVER makes a running "
                "calculation; empty OVER () means the whole result.",
                "Which rows are in each frame?", df(idx, i + 2))
    # -- output: LAG/LEAD/NTILE/FIRST_VALUE
    for i in range(8):
        setup, rows = employees_setup(i)
        expr, wrongs = [
            ("LAG(salary) OVER (ORDER BY salary)",
             ["LEAD(salary) OVER (ORDER BY salary)",
              "LAG(salary) OVER (ORDER BY salary DESC)",
              "FIRST_VALUE(salary) OVER (ORDER BY salary)"]),
            ("LEAD(name) OVER (ORDER BY id)",
             ["LAG(name) OVER (ORDER BY id)",
              "LEAD(name) OVER (ORDER BY id DESC)",
              "FIRST_VALUE(name) OVER (ORDER BY id)"]),
            ("NTILE(2) OVER (ORDER BY salary DESC)",
             ["NTILE(3) OVER (ORDER BY salary DESC)",
              "ROW_NUMBER() OVER (ORDER BY salary DESC)",
              "RANK() OVER (ORDER BY salary DESC)"]),
            ("salary - AVG(salary) OVER (PARTITION BY dept)",
             ["salary - AVG(salary) OVER ()",
              "AVG(salary) OVER (PARTITION BY dept)",
              "salary - SUM(salary) OVER (PARTITION BY dept)"]),
        ][i % 4]
        out_sql(b, L, "out-lag-lead", setup,
                f"SELECT name, dept, salary, {expr} AS w FROM employees "
                f"ORDER BY id",
                [f"SELECT name, dept, salary, {w} AS w FROM employees "
                 f"ORDER BY id" for w in wrongs],
                "LAG/LEAD peek at neighboring rows in the window order "
                "(NULL at the edges); NTILE splits rows into near-equal "
                "buckets; partitioned aggregates compare each row to its "
                "group.", "Neighbors and buckets in window order.",
                df(idx, i + 4))
    # -- output: top-N per group via CTE + window
    for i in range(8):
        setup, rows = employees_setup(i + 1)
        query, wrongs = [
            ("WITH r AS (SELECT name, dept, salary, ROW_NUMBER() OVER "
             "(PARTITION BY dept ORDER BY salary DESC, id) AS rn "
             "FROM employees) SELECT name, dept, salary FROM r WHERE rn = 1 "
             "ORDER BY dept",
             ["WITH r AS (SELECT name, dept, salary, ROW_NUMBER() OVER "
              "(PARTITION BY dept ORDER BY salary ASC, id) AS rn "
              "FROM employees) SELECT name, dept, salary FROM r WHERE rn = 1 "
              "ORDER BY dept",
              "SELECT dept, MAX(salary) FROM employees GROUP BY dept "
              "ORDER BY dept",
              "WITH r AS (SELECT name, dept, salary, ROW_NUMBER() OVER "
              "(ORDER BY salary DESC) AS rn FROM employees) "
              "SELECT name, dept, salary FROM r WHERE rn = 1 ORDER BY dept"]),
            ("WITH r AS (SELECT name, dept, salary, RANK() OVER "
             "(PARTITION BY dept ORDER BY salary DESC) AS rk "
             "FROM employees) SELECT name, dept, salary, rk FROM r "
             "WHERE rk <= 2 ORDER BY dept, salary DESC, name",
             ["WITH r AS (SELECT name, dept, salary, ROW_NUMBER() OVER "
              "(PARTITION BY dept ORDER BY salary DESC, id) AS rk "
              "FROM employees) SELECT name, dept, salary, rk FROM r "
              "WHERE rk <= 2 ORDER BY dept, salary DESC, name",
              "SELECT name, dept, salary FROM employees ORDER BY dept, "
              "salary DESC LIMIT 4",
              "WITH r AS (SELECT name, dept, salary, RANK() OVER "
              "(ORDER BY salary DESC) AS rk FROM employees) "
              "SELECT name, dept, salary, rk FROM r WHERE rk <= 2 "
              "ORDER BY dept, salary DESC, name"]),
        ][i % 2]
        out_sql(b, L, "out-topn-group", setup, query, wrongs,
                "Top-N-per-group: number rows within each partition in a "
                "CTE, then filter on the row number in the outer query "
                "(window results cannot be filtered in the same WHERE).",
                "Number inside groups, filter outside.", df(idx, i + 1))
    # -- mc facts
    b.facts(L, "mc-window-facts", [
        ("Window functions differ from GROUP BY because they…",
         "compute over related rows without collapsing them into one row per group",
         ["run faster always", "cannot use ORDER BY",
          "require an index"],
         "Rows stay; a window value is attached to each.",
         "No collapsing.", 2),
        ("PARTITION BY in OVER…",
         "splits rows into groups where the window calculation restarts",
         ["filters rows", "sorts the final result",
          "groups rows into one output row"],
         "Partitions are window-local groups.", "Restart per partition.", 2),
        ("RANK() with salaries 100, 100, 90 descending gives…",
         "1, 1, 3", ["1, 1, 2", "1, 2, 3", "0, 0, 2"],
         "RANK skips after ties.", "Ties share, then skip.", 2),
        ("DENSE_RANK() with 100, 100, 90 gives…",
         "1, 1, 2", ["1, 1, 3", "1, 2, 3", "2, 2, 1"],
         "No skipping in dense rank.", "Dense = no gaps.", 2),
        ("Why can't WHERE rn = 1 filter a ROW_NUMBER() computed in the same SELECT?",
         "WHERE runs before window functions are evaluated; wrap in a CTE/subquery",
         ["rn is not a real column name", "ROW_NUMBER needs GROUP BY",
          "WHERE cannot compare to 1"],
         "Logical order: WHERE, GROUP BY, HAVING, then windows in SELECT.",
         "Windows evaluate late.", 3),
        ("Default frame with ORDER BY in OVER (standard/SQLite) is…",
         "RANGE UNBOUNDED PRECEDING to CURRENT ROW, including peers with equal ORDER BY values",
         ["just the current row", "the whole partition",
          "ROWS 1 PRECEDING to 1 FOLLOWING"],
         "Peers share the frame end under RANGE — a classic surprise.",
         "Peers included by default.", 3),
        ("LAG(amount) on the first row returns…",
         "NULL (or the default you pass as third argument)",
         ["0 always", "the first amount", "an error"],
         "No previous row means NULL/default.", "Edge gives NULL.", 2),
        ("Named WINDOW clause (WINDOW w AS (...)) lets you…",
         "define a window once and reuse it for several functions",
         ["create a view", "partition the table permanently",
          "skip OVER"],
         "Reuse window definitions.", "Define once, reuse.", 3),
    ])
    # -- mc pick query
    goals = [
        ("rank employees by salary within each department, ties sharing rank with gaps",
         "SELECT name, RANK() OVER (PARTITION BY dept ORDER BY salary DESC) FROM employees",
         ["SELECT name, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) FROM employees",
          "SELECT name, RANK() OVER (ORDER BY dept, salary DESC) FROM employees",
          "SELECT dept, MAX(salary) FROM employees GROUP BY dept"]),
        ("running total of daily sales",
         "SELECT day, SUM(amount) OVER (ORDER BY day) FROM sales",
         ["SELECT day, SUM(amount) FROM sales GROUP BY day",
          "SELECT day, SUM(amount) OVER (PARTITION BY day) FROM sales",
          "SELECT day, amount + LAG(amount) OVER (ORDER BY day) FROM sales as the running total"]),
        ("each order with the previous order's amount for the same user",
         "SELECT *, LAG(amount) OVER (PARTITION BY user_id ORDER BY created_at) FROM orders",
         ["SELECT *, LAG(amount) OVER (ORDER BY created_at) FROM orders",
          "SELECT *, LEAD(amount) OVER (PARTITION BY user_id ORDER BY created_at) FROM orders",
          "SELECT user_id, MAX(amount) FROM orders GROUP BY user_id"]),
        ("top earner per department",
         "WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) rn FROM employees) SELECT * FROM r WHERE rn = 1",
         ["SELECT dept, name, MAX(salary) FROM employees GROUP BY dept as standard SQL",
          "SELECT * FROM employees ORDER BY salary DESC LIMIT 1 per dept",
          "SELECT *, RANK() OVER (ORDER BY salary DESC) FROM employees WHERE rank = 1"]),
        ("each product's price as a share of its category total",
         "SELECT name, price * 1.0 / SUM(price) OVER (PARTITION BY category) FROM products",
         ["SELECT name, price / SUM(price) FROM products GROUP BY category",
          "SELECT category, SUM(price) FROM products GROUP BY category",
          "SELECT name, price / COUNT(*) OVER () FROM products"]),
        ("split customers into 4 spending quartiles",
         "SELECT *, NTILE(4) OVER (ORDER BY total_spent DESC) FROM customers",
         ["SELECT *, RANK() OVER (ORDER BY total_spent) / 4 FROM customers",
          "SELECT *, ROW_NUMBER() OVER () % 4 FROM customers as quartiles",
          "SELECT total_spent, COUNT(*) FROM customers GROUP BY total_spent"]),
        ("7-day moving average of daily revenue",
         "SELECT day, AVG(amount) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) FROM daily",
         ["SELECT day, AVG(amount) OVER (PARTITION BY day) FROM daily",
          "SELECT AVG(amount) FROM daily WHERE day > 7",
          "SELECT day, SUM(amount) OVER (ORDER BY day) / 7 FROM daily as the moving average"]),
        ("first order date per user shown on every order row",
         "SELECT *, MIN(created_at) OVER (PARTITION BY user_id) FROM orders",
         ["SELECT user_id, MIN(created_at) FROM orders GROUP BY user_id as one row per order",
          "SELECT *, FIRST_VALUE(created_at) OVER (ORDER BY created_at) FROM orders",
          "SELECT *, LAG(created_at) OVER (PARTITION BY user_id ORDER BY created_at) FROM orders"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-window", f"Which query computes {goal}?", correct,
             wrong, f"The query is: {correct}.",
             "Partition for groups, order for sequence.", df(idx, i + 3))
    # -- mc: frame / function details
    b.facts(L, "mc-window-advanced", [
        ("ROWS versus RANGE frames differ when…",
         "ORDER BY has ties: RANGE includes all peer rows, ROWS counts physical rows",
         ["there are NULLs only", "the partition is empty",
          "using SUM instead of AVG"],
         "Peer handling is the difference.", "Peers versus physical rows.", 3),
        ("PERCENT_RANK() returns…",
         "relative rank between 0 and 1: (rank - 1) / (rows - 1)",
         ["the percentage of the total value", "rank as a percent string",
          "the percentile value itself"],
         "Relative standing, 0 to 1.", "Zero to one standing.", 3),
        ("QUALIFY clause (Snowflake/BigQuery/DuckDB)…",
         "filters on window function results without a subquery; not in SQLite/standard SQL",
         ["is standard SQL", "replaces WHERE for row filters",
          "creates a window"],
         "Dialect convenience.", "Window filter clause.", 3),
        ("Window functions in ORDER BY of the outer query…",
         "are allowed; the final sort can use window results",
         ["are forbidden", "require GROUP BY", "ignore PARTITION BY"],
         "Windows are available to ORDER BY.", "Sort by window value.", 3),
        ("SUM(x) OVER (PARTITION BY dept ORDER BY salary) with tied salaries…",
         "gives tied rows the same cumulative sum under the default RANGE frame",
         ["gives each tied row a different sum in id order",
          "errors on ties", "excludes tied rows"],
         "Peer rows share frame boundaries.", "Ties share the total.", 3),
        ("To get a strictly row-by-row running total despite ties, add…",
         "a unique tiebreaker to the window ORDER BY and/or ROWS frame",
         ["DISTINCT", "GROUP BY", "HAVING"],
         "Deterministic order plus ROWS frame.", "Tiebreaker plus ROWS.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Dedupe: keep the newest record per email. Pattern?",
         "ROW_NUMBER() OVER (PARTITION BY email ORDER BY created_at DESC), keep rn = 1",
         ["GROUP BY email with MAX(created_at) and join back on timestamp alone",
          "DISTINCT email", "DELETE with LIMIT"],
         "Number duplicates, keep first.", "Rank within email groups.", 3),
        ("Sessionization/gaps: detecting when a user's events are >30 min "
         "apart uses…",
         "LAG(created_at) per user and compare the difference",
         ["GROUP BY user HAVING COUNT(*) > 1",
          "NTILE over time", "RANK over created_at"],
         "Previous-event comparison.", "Compare to previous event.", 3),
        ("Leaderboard with ties shown as joint winners should use…",
         "RANK() (or DENSE_RANK) and keep rank <= 3, accepting extra tied rows",
         ["ROW_NUMBER with LIMIT 3, hiding ties arbitrarily",
          "ORDER BY score LIMIT 3 as tie-safe",
          "GROUP BY score"],
         "Tie-aware ranking.", "Share ranks for ties.", 3),
        ("Month-over-month growth per product: core expression?",
         "(amount - LAG(amount) OVER (PARTITION BY product ORDER BY month)) / LAG(amount) OVER (...)",
         ["AVG(amount) OVER (PARTITION BY product)",
          "SUM(amount) OVER (ORDER BY month)",
          "RANK() OVER (PARTITION BY product ORDER BY amount)"],
         "Compare to previous month in partition.", "Lag within product.", 3),
        ("A running total jumps by two rows' amounts at once on tied dates. "
         "Cause?",
         "Default RANGE frame includes peer rows with equal ORDER BY values",
         ["SUM is broken with dates", "PARTITION BY is missing an index",
          "NULL amounts"],
         "Peer-inclusive frame.", "RANGE peers strike.", 3),
        ("Percent of total revenue per order row: use…",
         "amount * 1.0 / SUM(amount) OVER ()",
         ["amount / SUM(amount) with GROUP BY amount",
          "RANK() OVER (ORDER BY amount) / COUNT(*)",
          "AVG(amount) OVER ()"],
         "Whole-result window sum as denominator.", "Share of grand total.", 3),
        ("Finding the median salary per department in SQLite (no MEDIAN "
         "aggregate): approach?",
         "ROW_NUMBER/COUNT window trick or percentile logic in a CTE",
         ["AVG(salary) is the median", "MAX(salary)/2",
          "GROUP BY salary HAVING COUNT(*) > 1"],
         "Median needs order statistics.", "Order-based median.", 3),
    ])
    # -- tf
    b.truths(L, "tf-window", [
        ("Window functions collapse rows like GROUP BY.", False,
         "They keep every row and attach computed values.",
         "Rows stay.", 2),
        ("PARTITION BY restarts the window calculation per group.", True,
         "Each partition is independent.", "Restart per group.", 2),
        ("RANK skips numbers after ties; DENSE_RANK does not.", True,
         "1,1,3 versus 1,1,2.", "Skip versus dense.", 2),
        ("Window results can be filtered in the same query's WHERE.", False,
         "WHERE runs first; use a CTE/subquery or QUALIFY where supported.",
         "Filter outside.", 3),
        ("LAG returns NULL at the start of a partition by default.", True,
         "No previous row.", "Edge is NULL.", 2),
        ("SUM(x) OVER () gives the grand total on every row.", True,
         "Empty window = whole result.", "Total on each row.", 2),
        ("ORDER BY inside OVER also sorts the final output.", False,
         "Window order is independent; outer ORDER BY sorts output.",
         "Separate orderings.", 3),
        ("ROW_NUMBER ties are broken arbitrarily without a unique ORDER BY.",
         True, "Add a tiebreaker for determinism.", "Tiebreaker needed.", 3),
    ])
    # -- bug
    bugs = [
        ("SELECT name, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS rn FROM employees WHERE rn = 1;",
         "Filter in an outer query/CTE; WHERE cannot see window results",
         ["Quote rn", "Replace WHERE with HAVING rn = 1 in standard SQL",
          "Remove PARTITION BY"],
         "Windows evaluate after WHERE.", "Wrap and filter outside."),
        ("SELECT name, RANK() OVER (ORDER BY salary) FROM employees;",
         "For highest-first ranking use ORDER BY salary DESC (ASC ranks lowest first)",
         ["RANK needs PARTITION BY", "Quote salary",
          "Replace RANK with COUNT"],
         "Direction decides who is rank 1.", "Check sort direction."),
        ("SELECT day, SUM(amount) OVER (ORDER BY day) FROM sales GROUP BY day;",
         "GROUP BY collapses rows before windows; if sales has one row per day drop GROUP BY, else aggregate in a CTE first",
         ["Add DISTINCT", "Quote day", "Replace SUM with COUNT"],
         "Grouping plus window order matters.", "Aggregate first if needed."),
        ("SELECT name, LAG(salary) OVER (PARTITION BY dept) FROM employees;",
         "LAG needs an ORDER BY inside OVER to define 'previous'",
         ["Add GROUP BY dept", "Quote salary", "Replace LAG with LEAD"],
         "No order, no previous.", "Define the sequence."),
        ("SELECT name, salary, AVG(salary) OVER dept FROM employees;",
         "Window specification needs parentheses: OVER (PARTITION BY dept)",
         ["Quote dept", "Remove AVG", "Add GROUP BY dept"],
         "OVER takes a parenthesized specification.", "Parentheses required."),
        ("WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) rn FROM employees) SELECT * FROM r WHERE rn <= 2;",
         "Nothing is wrong; top 2 per department",
         ["CTEs cannot contain window functions",
          "rn must be quoted", "PARTITION BY needs GROUP BY"],
         "Correct top-N-per-group pattern.", "Verify before fixing."),
        ("SELECT name, SUM(salary) OVER (ORDER BY dept) FROM employees;",
         "Running sum ordered by dept mixes departments; partition by dept and order by a sequence, or use OVER (PARTITION BY dept) for dept totals",
         ["Add DISTINCT", "Quote dept", "Replace SUM with AVG"],
         "Window order/partition mismatch.", "Partition versus order."),
        ("SELECT name, NTILE(4) OVER (ORDER BY salary) AS quartile FROM employees WHERE quartile = 4;",
         "Filter quartile in an outer query; WHERE cannot reference the window alias",
         ["Quote quartile", "Replace NTILE with RANK",
          "Move WHERE before SELECT"],
         "Same late-evaluation issue.", "Wrap and filter."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "sales" in code:
            setup = table("sales", "id INTEGER, day TEXT, amount INTEGER",
                          [(1, "2026-01-01", 100), (2, "2026-01-02", 50)])
        else:
            setup, _ = employees_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last query?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson12(b, L):
    idx = 11
    # -- output: index does not change results; range queries
    for i in range(9):
        setup, rows = users_setup(i, 6)
        city = CITIES[i % 6]
        query, wrongs = [
            (f"SELECT name, age FROM users WHERE city = '{city}' ORDER BY id",
             ["SELECT name, age FROM users ORDER BY id",
              f"SELECT name, age FROM users WHERE city <> '{city}' ORDER BY id",
              f"SELECT name FROM users WHERE city = '{city}' ORDER BY id"]),
            ("SELECT name, age FROM users WHERE age BETWEEN 25 AND 40 "
             "ORDER BY age, id",
             ["SELECT name, age FROM users WHERE age > 25 AND age < 40 "
              "ORDER BY age, id",
              "SELECT name, age FROM users ORDER BY age, id",
              "SELECT name, age FROM users WHERE age BETWEEN 25 AND 40 "
              "ORDER BY age DESC, id"]),
        ][i % 2]
        indexed = setup + "\nCREATE INDEX idx_users_city_age ON users(city, age);"
        out_sql(b, L, "out-index-result", indexed, query, wrongs,
                "Indexes change how rows are found, never which rows a "
                "query returns (ordering still needs ORDER BY).",
                "Same result, faster path.", df(idx, i))
    # -- output: unique index / expression index effects on data
    for i in range(8):
        setup, rows = products_setup(i)
        query, wrongs = [
            ("SELECT category, COUNT(*) FROM products GROUP BY category "
             "ORDER BY category",
             ["SELECT category, COUNT(*) FROM products GROUP BY category "
              "ORDER BY COUNT(*) DESC",
              "SELECT COUNT(*) FROM products",
              "SELECT category, SUM(stock) FROM products GROUP BY category "
              "ORDER BY category"]),
            ("SELECT name, price FROM products WHERE price >= 100 "
             "ORDER BY price, id",
             ["SELECT name, price FROM products WHERE price > 100 "
              "ORDER BY price, id",
              "SELECT name, price FROM products ORDER BY price, id",
              "SELECT name, price FROM products WHERE price >= 100 "
              "ORDER BY price DESC, id"]),
        ][i % 2]
        indexed = (setup + "\nCREATE INDEX idx_products_category "
                   "ON products(category);\nCREATE INDEX idx_products_price "
                   "ON products(price);")
        out_sql(b, L, "out-index-agg", indexed, query, wrongs,
                "Grouping/filtering results are identical with or without "
                "the indexes; indexes only affect the execution plan.",
                "Results first, plan second.", df(idx, i + 2))
    # -- output: computed selectivity / scan estimates (mc-style output)
    # Use output format with a stats table so answers are executed.
    for i in range(8):
        total = [100000, 50000, 200000, 10000][i % 4] + i * 1000
        distinct = [5000, 100, 20000, 10][i % 4]
        setup = table("stats", "table_rows INTEGER, distinct_values INTEGER",
                      [(total, distinct)])
        query, wrongs = [
            ("SELECT table_rows / distinct_values AS avg_rows_per_value "
             "FROM stats",
             ["SELECT distinct_values FROM stats",
              "SELECT table_rows FROM stats",
              "SELECT table_rows / 100 FROM stats"]),
            ("SELECT table_rows * 100 / distinct_values / 100 AS est FROM stats",
             ["SELECT table_rows FROM stats",
              "SELECT distinct_values * 2 FROM stats",
              "SELECT 100 FROM stats"]),
        ][i % 2]
        out_sql(b, L, "out-selectivity", setup, query, wrongs,
                "Average rows per distinct value estimates how selective an "
                "equality lookup on that column is: fewer rows per value "
                "means a more useful index.",
                "Rows divided by distinct values.", df(idx, i + 4))
    # -- output: covering-index style query result
    for i in range(8):
        setup, urows, orows = orders_setup(i)
        query, wrongs = [
            ("SELECT user_id, COUNT(*) FROM orders GROUP BY user_id "
             "ORDER BY user_id",
             ["SELECT user_id, SUM(amount) FROM orders GROUP BY user_id "
              "ORDER BY user_id",
              "SELECT COUNT(*) FROM orders",
              "SELECT user_id, COUNT(*) FROM orders GROUP BY status "
              "ORDER BY user_id"]),
            ("SELECT id, amount FROM orders WHERE user_id = 2 ORDER BY id",
             ["SELECT id, amount FROM orders WHERE user_id = 1 ORDER BY id",
              "SELECT id, amount FROM orders ORDER BY id",
              "SELECT user_id, amount FROM orders WHERE user_id = 2 "
              "ORDER BY id"]),
        ][i % 2]
        indexed = (setup + "\nCREATE INDEX idx_orders_user_amount "
                   "ON orders(user_id, amount);")
        out_sql(b, L, "out-covering", indexed, query, wrongs,
                "A composite index on (user_id, amount) can answer this "
                "from the index alone (covering), but the returned rows "
                "are the same as without it.",
                "Index-only access, same rows.", df(idx, i + 1))
    # -- mc facts: indexes
    b.facts(L, "mc-index-facts", [
        ("An index mainly speeds up…",
         "lookups/filters/joins on its columns, at the cost of storage and slower writes",
         ["all queries equally", "INSERTs", "backups only"],
         "Read speed traded against write cost and space.",
         "Faster reads, slower writes.", 2),
        ("EXPLAIN (QUERY PLAN) shows…",
         "the execution plan the database chose: scans, index use, join order",
         ["the query result", "table definitions",
          "user permissions"],
         "Plan inspection tool.", "See the plan.", 2),
        ("A composite index on (user_id, created_at) can efficiently serve…",
         "filters on user_id alone, or user_id plus created_at range/order",
         ["filters on created_at alone equally well",
          "any column order", "only exact matches on both"],
         "Leftmost-prefix rule.", "Prefix of the index works.", 3),
        ("Why might the planner ignore an index on a boolean/status column?",
         "Low selectivity: if half the rows match, a table scan is cheaper",
         ["Indexes cannot hold text", "Status columns are locked",
          "The index needs DISTINCT"],
         "Selectivity drives plan choice.", "Too many matches, scan wins.", 3),
        ("A covering index is one that…",
         "contains every column a query needs, avoiding table lookups",
         ["covers the whole table", "is the primary key",
          "spans multiple tables"],
         "Index-only scans.", "All needed columns inside.", 3),
        ("Functions on indexed columns, e.g. WHERE LOWER(email) = 'a@b.c',…",
         "usually prevent plain index use unless an expression index exists",
         ["always use the index", "error", "make the index unique"],
         "Expression indexes match function queries.", "Match the expression.", 3),
        ("Leading-wildcard LIKE '%son' and a B-tree index on name…",
         "cannot use the index for the search (no prefix to seek)",
         ["uses the index fully", "requires a unique index",
          "is a syntax error"],
         "B-trees seek by prefix.", "No prefix, no seek.", 3),
        ("Adding many indexes to a write-heavy table mainly hurts…",
         "INSERT/UPDATE/DELETE speed and storage, since every index must be maintained",
         ["SELECT correctness", "the ability to use WHERE",
          "transaction safety"],
         "Write amplification.", "Every index taxes writes.", 2),
    ])
    # -- mc: plan reading scenarios
    b.scenarios(L, "mc-plan-scenarios", [
        ("EXPLAIN shows 'SCAN orders' for WHERE user_id = 42 on a huge "
         "table. Likely fix?",
         "Add an index on orders(user_id) (check selectivity/statistics first)",
         ["Add DISTINCT", "Rewrite as SELECT *",
          "Increase LIMIT"],
         "Full scan for a point lookup signals a missing index.",
         "Scan where seek belongs.", 3),
        ("A query filtering city='Cairo' AND age>30 uses an index on "
         "(age, city) poorly. Better index?",
         "(city, age): equality column first, then range column",
         ["(age) alone", "(city) with DESC", "No index can help"],
         "Equality before range in composite indexes.",
         "Equality first, range last.", 3),
        ("ORDER BY created_at DESC LIMIT 20 is slow despite an index on "
         "created_at. Possible cause?",
         "A filter forces scanning many index entries before 20 matches, or the index direction/type mismatches",
         ["LIMIT disables indexes", "DESC cannot use indexes anywhere",
          "created_at needs to be text"],
         "Filtered top-N can scan far.", "Few matches, long scan.", 3),
        ("Statistics are stale after a bulk load and plans went bad. Run…",
         "ANALYZE (SQLite/PostgreSQL) to refresh planner statistics",
         ["VACUUM only", "DROP INDEX", "REINDEX everything blindly"],
         "Planner needs fresh stats.", "Refresh statistics.", 3),
        ("A join between big tables shows a nested loop with a full scan "
         "inside. Fix direction?",
         "Index the inner table's join key so each outer row seeks matches",
         ["Add GROUP BY", "Use DISTINCT", "Sort the outer query"],
         "Indexed nested loop.", "Seek inside the loop.", 3),
        ("An index exists on email but WHERE email = 'A@B.com' still scans "
         "because the column collation differs from the literal comparison. "
         "Lesson?",
         "Index usability depends on collation/type matching, not just column presence",
         ["Email cannot be indexed", "Quotes disable indexes",
          "The planner is random"],
         "Collation must match.", "Matching rules matter.", 3),
        ("Partial index (WHERE status='pending') fits when…",
         "queries almost always filter to that small subset",
         ["the table is tiny", "status has many values",
          "writes dominate and reads never filter"],
         "Index only the hot subset.", "Small hot subset.", 3),
    ])
    # -- mc: index design
    b.facts(L, "mc-index-design", [
        ("Primary key indexes in SQLite (rowid tables)…",
         "the rowid is the table's B-tree key; INTEGER PRIMARY KEY aliases it",
         ["require a separate index always", "cannot be used in WHERE",
          "store rows unsorted"],
         "Rowid tables are clustered by rowid.", "Rowid is the key.", 3),
        ("A UNIQUE index additionally…",
         "enforces uniqueness of its column combination",
         ["sorts the table", "prevents NULLs entirely",
          "makes queries read-only"],
         "Uniqueness enforcement plus lookup.", "Constraint plus index.", 2),
        ("NULLs in a unique index (standard/SQLite):",
         "multiple NULLs are allowed because NULLs are considered distinct",
         ["only one NULL allowed everywhere", "NULLs error",
          "NULLs are treated as 0"],
         "NULL distinctness in unique indexes (some databases differ).",
         "NULLs don't collide.", 3),
        ("Index on (last_name, first_name) helps ORDER BY last_name, first_name…",
         "by providing rows already in that order, avoiding a sort",
         ["only if DISTINCT is used", "never; indexes don't sort",
          "only for DESC"],
         "Indexes store sorted entries.", "Pre-sorted access.", 3),
        ("High-cardinality columns make better index candidates because…",
         "each value matches few rows, so lookups are selective",
         ["they compress better", "they are always integers",
          "planners prefer text"],
         "Selectivity again.", "Few rows per value.", 2),
        ("An expression index ON users(lower(email)) supports…",
         "WHERE lower(email) = 'a@b.c' lookups",
         ["WHERE email = 'a@b.c' with any case automatically",
          "ORDER BY email", "unique emails case-insensitively if also UNIQUE"],
         "Matches the exact expression.", "Index the expression.", 3),
    ])
    # -- mc pick: best index
    goals = [
        ("WHERE user_id = ? ORDER BY created_at DESC on orders",
         "INDEX on orders(user_id, created_at)",
         ["INDEX on orders(created_at, user_id) as equally good",
          "INDEX on orders(amount)", "No index; sort is free"]),
        ("WHERE email = ? login lookups on users",
         "UNIQUE INDEX on users(email)",
         ["INDEX on users(name)", "INDEX on users(created_at)",
          "FULLTEXT index on email"]),
        ("WHERE status = 'pending' AND due_at < ? on jobs, pending is rare",
         "Partial/composite INDEX on jobs(due_at) WHERE status='pending' (or (status, due_at))",
         ["INDEX on jobs(status) alone as optimal",
          "INDEX on jobs(id)", "No index; status is text"]),
        ("JOIN orders ON orders.user_id = users.id with per-user totals",
         "INDEX on orders(user_id) (covering with amount if summed)",
         ["INDEX on users(name)", "INDEX on orders(status)",
          "Indexes never help joins"]),
        ("WHERE lower(username) = ? case-insensitive login",
         "Expression INDEX on users(lower(username))",
         ["Plain INDEX on users(username) always suffices",
          "INDEX on users(id)", "UNIQUE INDEX on users(password)"]),
        ("WHERE category = ? AND price BETWEEN ? AND ? on products",
         "INDEX on products(category, price)",
         ["INDEX on products(price, category) as equally good",
          "INDEX on products(name)", "INDEX on products(stock)"]),
        ("ORDER BY created_at DESC LIMIT 50 feed with no filter",
         "INDEX on posts(created_at DESC) (or plain; B-tree scans backward)",
         ["INDEX on posts(title)", "No index can help ORDER BY",
          "INDEX on posts(author_id)"]),
        ("WHERE sku LIKE 'ABC%' prefix search",
         "INDEX on products(sku) (prefix seek)",
         ["INDEX on products(name)", "No index helps LIKE at all",
          "UNIQUE INDEX on products(price)"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-index",
             f"Best index for queries shaped like {goal}?", correct, wrong,
             f"The fitting index is: {correct}.",
             "Equality columns first, then range/order columns.",
             df(idx, i + 3))
    # -- tf
    b.truths(L, "tf-index", [
        ("Indexes change query results.", False,
         "They change plans, not results (order still needs ORDER BY).",
         "Plan, not result.", 2),
        ("Composite indexes serve leftmost-prefix filters.", True,
         "(a,b) helps a and a+b, not b alone efficiently.",
         "Prefix rule.", 3),
        ("More indexes always make a database faster.", False,
         "Writes and storage pay for each index.", "Write tax.", 2),
        ("EXPLAIN shows the chosen execution plan.", True,
         "Scans, seeks, join order.", "Plan inspection.", 2),
        ("Low-selectivity columns are usually poor index candidates.", True,
         "Scans win when many rows match.", "Selectivity matters.", 3),
        ("A covering index can avoid table lookups.", True,
         "Index-only scans.", "All columns inside.", 3),
        ("LIKE 'abc%' can use a B-tree index; LIKE '%abc' generally cannot.",
         True, "Prefix seeks work; leading wildcard does not.",
         "Prefix yes, suffix no.", 3),
        ("Unique indexes allow multiple NULLs in SQLite.", True,
         "NULLs are distinct for uniqueness.", "NULLs don't collide.", 3),
    ])
    # -- bug
    bugs = [
        ("CREATE INDEX idx ON orders(user_id); SELECT * FROM orders WHERE user_id + 0 = 42;",
         "The expression user_id + 0 defeats the index; use WHERE user_id = 42",
         ["Quote 42", "Add DISTINCT", "Remove the index"],
         "Functions/expressions on the column block seeks.",
         "Bare column for index use."),
        ("SELECT * FROM users WHERE lower(email) = 'a@b.c'; -- only a plain index on email exists",
         "Add an expression index on lower(email), or store/compare normalized emails",
         ["Quote email", "Add LIMIT 1", "Replace lower with upper on one side only"],
         "Plain index does not match the expression.",
         "Index the expression."),
        ("CREATE INDEX idx1 ON t(a); CREATE INDEX idx2 ON t(a);",
         "Duplicate indexes waste writes/storage; drop one",
         ["Add a third for safety", "Rename t", "Make both unique"],
         "Identical indexes are pure overhead.", "Duplicate index."),
        ("SELECT * FROM orders WHERE status = 'paid' ORDER BY created_at; -- index only on (created_at)",
         "Consider (status, created_at) so filter and order share one index",
         ["Remove ORDER BY", "Add DISTINCT", "Quote status"],
         "Equality plus order composite.", "Filter then order columns."),
        ("EXPLAIN SELECT * FROM users WHERE id = 5;",
         "Nothing is wrong; this shows the plan for a primary-key lookup",
         ["EXPLAIN needs ANALYZE in SQLite", "id must be quoted",
          "EXPLAIN runs the DELETE"],
         "Valid plan inspection.", "Verify before fixing."),
        ("CREATE UNIQUE INDEX idx_email ON users(email); -- table already has duplicate emails",
         "Clean duplicates first; creating the unique index will fail while duplicates exist",
         ["Add DISTINCT to the index", "Quote email",
          "Use CREATE INDEX IF NOT EXISTS to skip duplicates"],
         "Uniqueness is validated at creation.", "Dedupe before unique."),
        ("SELECT * FROM products WHERE price > 10; -- expecting the price index to speed this on a table where 99% of rows cost > 10",
         "The planner will rightly scan; the predicate is not selective",
         ["Force the index for speed", "Add DISTINCT",
          "Quote 10"],
         "Non-selective predicates don't benefit.", "Selectivity decides."),
        ("CREATE INDEX idx ON orders(user_id, created_at); SELECT * FROM orders WHERE created_at > '2026-01-01';",
         "The index's leftmost column is user_id, so a created_at-only filter can't seek; add an index starting with created_at if that query matters",
         ["Quote the date differently", "Add ORDER BY user_id",
          "Remove the index"],
         "Leftmost-prefix rule.", "Prefix must match."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        if "products" in code:
            setup, _ = products_setup(i)
        elif "created_at" in code:
            setup = table(
                "orders",
                "id INTEGER PRIMARY KEY, user_id INTEGER, "
                "status TEXT, created_at TEXT",
                [(1, 1, "paid", "2026-01-03"),
                 (2, 1, "pending", "2026-01-05"),
                 (3, 2, "paid", "2026-01-07")])
            if "status = 'paid'" in code:
                setup += ("\nCREATE INDEX idx_orders_created "
                          "ON orders(created_at);")
        elif "orders" in code:
            setup, _, _ = orders_setup(i)
        elif "email" in code:
            setup = table(
                "users",
                "id INTEGER PRIMARY KEY, name TEXT, email TEXT",
                [(1, "Ali", "a@b.c"), (2, "Sara", "a@b.c"),
                 (3, "Omar", "omar@x.y")])
            if "lower(email)" in code:
                setup += "\nCREATE INDEX idx_users_email ON users(email);"
        elif "EXPLAIN" in code:
            # id must really be the PK for the claimed PK lookup plan
            setup = table(
                "users",
                "id INTEGER PRIMARY KEY, name TEXT, city TEXT, "
                "age INTEGER",
                [(1, "Ali", "Cairo", 30), (2, "Sara", "Doha", 25),
                 (3, "Omar", "Amman", 40), (4, "Lina", "Dubai", 22),
                 (5, "Yusuf", "Beirut", 47)])
        elif "CREATE INDEX idx1" in code:
            setup = table("t", "a INTEGER, b TEXT",
                          [(1, "x"), (2, "y")])
        else:
            setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "The setup creates the table(s) shown. What is the fix for "
              "the last statement/query?", setup + "\n" + code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson13(b, L):
    idx = 12
    # -- output: transaction rollback/commit
    for i in range(9):
        setup = table("accounts", "id INTEGER, owner TEXT, balance INTEGER",
                      [(1, NAMES[i], 500), (2, NAMES[(i + 1) % len(NAMES)], 300)])
        script, wrongs = [
            ("BEGIN;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\n"
             "UPDATE accounts SET balance = balance + 100 WHERE id = 2;\nROLLBACK;",
             ["BEGIN;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\n"
              "UPDATE accounts SET balance = balance + 100 WHERE id = 2;\nCOMMIT;",
              "UPDATE accounts SET balance = balance - 100 WHERE id = 1;",
              "BEGIN;\nDELETE FROM accounts WHERE id = 1;\nROLLBACK;"]),
            ("BEGIN;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\n"
             "UPDATE accounts SET balance = balance + 100 WHERE id = 2;\nCOMMIT;",
             ["BEGIN;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\n"
              "UPDATE accounts SET balance = balance + 100 WHERE id = 2;\nROLLBACK;",
              "UPDATE accounts SET balance = 0;",
              "BEGIN;\nUPDATE accounts SET balance = balance + 100 WHERE id = 1;\nCOMMIT;"]),
            ("BEGIN;\nUPDATE accounts SET balance = 0 WHERE id = 1;\n"
             "SAVEPOINT s;\nUPDATE accounts SET balance = 999 WHERE id = 2;\n"
             "ROLLBACK TO s;\nCOMMIT;",
             ["BEGIN;\nUPDATE accounts SET balance = 0 WHERE id = 1;\n"
              "SAVEPOINT s;\nUPDATE accounts SET balance = 999 WHERE id = 2;\nCOMMIT;",
              "BEGIN;\nUPDATE accounts SET balance = 0 WHERE id = 1;\nROLLBACK;",
              "UPDATE accounts SET balance = 999;"]),
        ][i % 3]
        query = "SELECT id, owner, balance FROM accounts ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-transaction",
                 setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "A transaction is atomic: COMMIT makes all its changes "
                 "permanent, ROLLBACK undoes them all; ROLLBACK TO a "
                 "savepoint undoes only work after that savepoint.",
                 "All changes, or none.", df(idx, i), text=ROW_TEXT)
    # -- output: constraints shaping data (check/unique via insert-or-ignore)
    for i in range(8):
        setup = ("CREATE TABLE products (id INTEGER PRIMARY KEY, "
                 "sku TEXT UNIQUE, price INTEGER CHECK (price >= 0));\n"
                 f"INSERT INTO products VALUES (1, 'SKU-{i}', 50);")
        script, wrongs = [
            (f"INSERT OR IGNORE INTO products VALUES (2, 'SKU-{i}', 80);",
             [f"INSERT OR IGNORE INTO products VALUES (2, 'SKU-{i + 1}', 80);",
              "DELETE FROM products WHERE id = 1;",
              "UPDATE products SET price = 80 WHERE id = 1;"]),
            ("INSERT OR IGNORE INTO products VALUES (2, 'NEW-1', -5);",
             ["INSERT OR IGNORE INTO products VALUES (2, 'NEW-1', 5);",
              "UPDATE products SET price = 5 WHERE id = 1;",
              "DELETE FROM products;"]),
            ("INSERT INTO products VALUES (2, 'NEW-2', 70);",
             ["INSERT INTO products VALUES (2, 'NEW-2', 7);",
              "DELETE FROM products WHERE id = 2;",
              "UPDATE products SET sku = 'NEW-2' WHERE id = 1;"]),
        ][i % 3]
        query = "SELECT id, sku, price FROM products ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-constraints",
                 setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "UNIQUE and CHECK constraints reject violating rows; "
                 "INSERT OR IGNORE (SQLite) skips them silently instead of "
                 "erroring, leaving existing data unchanged.",
                 "Constraints guard the data.", df(idx, i + 2),
                 text=ROW_TEXT)
    # -- output: FK cascade / restrict behavior via pragma
    for i in range(8):
        setup = ("PRAGMA foreign_keys = ON;\n"
                 "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);\n"
                 "CREATE TABLE orders (id INTEGER PRIMARY KEY, "
                 "user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, "
                 "amount INTEGER);\n"
                 f"INSERT INTO users VALUES (1, '{NAMES[i]}'), "
                 f"(2, '{NAMES[(i + 1) % len(NAMES)]}');\n"
                 "INSERT INTO orders VALUES (1, 1, 100), (2, 1, 50), "
                 "(3, 2, 70);")
        script, wrongs = [
            ("DELETE FROM users WHERE id = 1;",
             ["DELETE FROM users WHERE id = 2;",
              "DELETE FROM orders WHERE user_id = 2;",
              "UPDATE orders SET user_id = NULL WHERE user_id = 1;"]),
            ("DELETE FROM users WHERE id = 2;",
             ["DELETE FROM users WHERE id = 1;",
              "DELETE FROM orders;",
              "UPDATE users SET name = 'x' WHERE id = 2;"]),
        ][i % 2]
        query = "SELECT id, user_id, amount FROM orders ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-fk-cascade",
                 setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "ON DELETE CASCADE removes child rows when the parent is "
                 "deleted (with foreign_keys enforcement on in SQLite).",
                 "Children follow the parent.", df(idx, i + 4),
                 text=ROW_TEXT)
    # -- output: default / not null / generated
    for i in range(8):
        setup = ("CREATE TABLE tasks (id INTEGER PRIMARY KEY, "
                 "title TEXT NOT NULL, status TEXT DEFAULT 'open', "
                 "priority INTEGER DEFAULT 3);")
        script, wrongs = [
            (f"INSERT INTO tasks (id, title) VALUES (1, 'Task {i}');",
             [f"INSERT INTO tasks VALUES (1, 'Task {i}', 'done', 1);",
              f"INSERT INTO tasks (id, title, status) VALUES (1, 'Task {i}', NULL);",
              "DELETE FROM tasks;"]),
            (f"INSERT INTO tasks (id, title, priority) VALUES (1, 'Task {i}', 1);",
             [f"INSERT INTO tasks (id, title) VALUES (1, 'Task {i}');",
              f"INSERT INTO tasks VALUES (1, 'Task {i}', 'open', 3);",
              f"UPDATE tasks SET priority = 1;"]),
        ][i % 2]
        query = "SELECT id, title, status, priority FROM tasks ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-defaults",
                 setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "Columns omitted from INSERT take their DEFAULT (or NULL); "
                 "NOT NULL columns must be provided or have a default.",
                 "Defaults fill omitted columns.", df(idx, i + 1),
                 text=ROW_TEXT)
    # -- mc facts: ACID
    b.facts(L, "mc-acid", [
        ("Atomicity means…",
         "a transaction's changes all happen or none do",
         ["transactions run one at a time", "data survives crashes",
          "constraints always hold"],
         "All-or-nothing execution.", "All or none.", 2),
        ("Consistency (ACID) means…",
         "transactions move the database between valid states respecting constraints/rules",
         ["all replicas agree instantly", "queries return same results",
          "no NULLs exist"],
         "Validity preserved across transactions.", "Valid state to valid state.", 3),
        ("Isolation means…",
         "concurrent transactions don't see each other's uncommitted intermediate states (per isolation level)",
         ["each user has a private database", "tables are locked forever",
          "transactions cannot fail"],
         "Concurrency control.", "No peeking at half-done work.", 3),
        ("Durability means…",
         "once committed, changes survive crashes/power loss",
         ["data is backed up nightly", "transactions are fast",
          "rows cannot be deleted"],
         "Committed means permanent.", "Survives crashes.", 2),
        ("ROLLBACK does what?",
         "Undoes all uncommitted changes in the current transaction",
         ["Deletes the table", "Undoes the last committed transaction",
          "Restarts the database"],
         "Abort the transaction.", "Undo uncommitted work.", 2),
        ("A savepoint lets you…",
         "roll back part of a transaction without aborting all of it",
         ["commit part of a transaction permanently while rest continues uncommitted in all databases",
          "save the database to disk", "skip constraints"],
         "Partial rollback markers.", "Undo back to a marker.", 3),
        ("Read-your-own-writes within a transaction means…",
         "your SELECTs see your own uncommitted changes",
         ["other sessions see them too", "changes auto-commit",
          "SELECT locks rows"],
         "Own changes are visible to self.", "See your own work.", 3),
        ("Autocommit mode means…",
         "each statement is its own transaction unless BEGIN starts one explicitly",
         ["changes are never saved", "ROLLBACK is disabled",
          "all statements batch hourly"],
         "Statement = transaction by default.", "Each statement commits.", 2),
    ])
    # -- mc: constraints
    b.facts(L, "mc-constraints", [
        ("PRIMARY KEY implies…",
         "unique and not null identification of each row",
         ["sorted storage in every database", "auto-increment always",
          "foreign key to another table"],
         "Row identity.", "Unique plus not null.", 2),
        ("CHECK (price >= 0) is enforced…",
         "on INSERT and UPDATE of price",
         ["only on SELECT", "only at table creation",
          "only when an index exists"],
         "Row-level validity rule.", "Checked on write.", 2),
        ("FOREIGN KEY ... ON DELETE SET NULL means…",
         "deleting a parent sets children's FK to NULL (column must allow NULL)",
         ["children are deleted", "parent delete is blocked",
          "children keep a dangling reference"],
         "Referential action choice.", "Null out the reference.", 3),
        ("ON DELETE RESTRICT / NO ACTION…",
         "blocks deleting a parent that still has children",
         ["deletes children first", "sets FK to 0",
          "ignores the FK"],
         "Protect referenced parents.", "Blocked while referenced.", 3),
        ("SQLite foreign key enforcement is…",
         "off by default per connection; enable with PRAGMA foreign_keys = ON",
         ["always on", "a compile-time impossibility",
          "only for WITHOUT ROWID tables"],
         "Famous SQLite gotcha.", "Pragma turns it on.", 3),
        ("NOT NULL plus DEFAULT: inserting without the column…",
         "uses the default, satisfying NOT NULL",
         ["errors always", "inserts NULL then errors on read",
          "uses empty string"],
         "Default supplies the value.", "Default fills it.", 2),
        ("Deferred constraints are checked…",
         "at COMMIT rather than per statement (where supported)",
         ["never", "at SELECT time", "only on backup"],
         "Useful for circular references.", "Check at commit.", 3),
        ("A UNIQUE constraint on (user_id, product_id) in a likes table…",
         "prevents the same user liking the same product twice",
         ["makes both columns primary keys separately",
          "prevents NULLs", "speeds all queries"],
         "Composite uniqueness.", "Pair must be unique.", 2),
    ])
    # -- mc pick: transaction/constraint design
    goals = [
        ("transfer money between accounts safely",
         "BEGIN; debit; credit; COMMIT; (ROLLBACK on any error)",
         ["Two separate autocommit UPDATEs",
          "UPDATE both accounts in one SET without WHERE",
          "DELETE and re-INSERT accounts"]),
        ("prevent negative inventory",
         "CHECK (stock >= 0) on products",
         ["A trigger that emails admin", "UNIQUE (stock)",
          "DEFAULT 0 alone"]),
        ("ensure every order belongs to a real user",
         "FOREIGN KEY (user_id) REFERENCES users(id)",
         ["INDEX on orders(user_id) alone", "CHECK (user_id > 0)",
          "UNIQUE (user_id)"]),
        ("one profile per user",
         "UNIQUE (user_id) on profiles (or user_id as PK)",
         ["INDEX on profiles(user_id)", "CHECK (user_id IS NOT NULL)",
          "DEFAULT user_id"]),
        ("order status only from a known set",
         "CHECK (status IN ('pending','paid','shipped','cancelled')) or a lookup table FK",
         ["VARCHAR length limit", "UNIQUE (status)",
          "INDEX on status"]),
        ("retry a failed multi-step import without partial data",
         "Wrap the import in one transaction; ROLLBACK on failure",
         ["INSERT with OR IGNORE everywhere",
          "Commit after each row", "Disable constraints during import permanently"]),
        ("allow deleting a user while keeping anonymized orders",
         "ON DELETE SET NULL on orders.user_id (nullable)",
         ["ON DELETE CASCADE", "ON DELETE RESTRICT",
          "Remove the FK entirely as the only option"]),
        ("email addresses unique case-insensitively in SQLite",
         "UNIQUE index on lower(email) or COLLATE NOCASE unique column",
         ["UNIQUE (email) with default binary collation suffices",
          "CHECK (email = lower(email)) alone without uniqueness",
          "INDEX on email"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-txn", f"Best mechanism to {goal}?", correct, wrong,
             f"The mechanism is: {correct}.",
             "Match the guarantee to the tool.", df(idx, i + 3))
    # -- scenarios: isolation anomalies
    b.scenarios(L, "mc-scenarios", [
        ("Two transactions read stock=1, both sell the last item. The "
         "classic problem is…",
         "a race/lost update; fix with atomic UPDATE ... WHERE stock > 0, locking, or serializable isolation",
         ["dirty read of committed data", "too many indexes",
          "NULL stock"],
         "Check-then-act races need atomicity.", "Atomic decrement guard.", 3),
        ("A report reads a total mid-transfer and sees money missing. "
         "Isolation should prevent…",
         "seeing uncommitted intermediate state (dirty read)",
         ["all concurrent writes", "index usage", "ROLLBACK"],
         "Read committed or stronger hides partial transfers.",
         "No dirty reads.", 3),
        ("Long-running transaction holds locks and blocks writers. Mitigation?",
         "Keep transactions short; do slow work outside, transact only the writes",
         ["Add more indexes", "Use SELECT *", "Disable COMMIT"],
         "Short transactions, fewer conflicts.", "Short and focused.", 3),
        ("Application crashes after debit but before credit, outside a "
         "transaction. Result?",
         "Money vanishes; a transaction would have rolled back the debit",
         ["Database auto-repairs", "Credit happens on restart",
          "Debit is undone by autocommit"],
         "Atomicity prevents partial transfers.", "All or none.", 2),
        ("Deadlock between two transactions updating rows in opposite "
         "order. Prevention?",
         "Update rows in a consistent order and retry on deadlock",
         ["Remove constraints", "Use longer transactions",
          "Add DISTINCT"],
         "Consistent lock ordering.", "Same order, plus retries.", 3),
        ("Import must be all-or-nothing across 50k rows but also resumable. "
         "Common compromise?",
         "Chunked transactions with progress tracking and idempotent upserts",
         ["One giant transaction always", "Autocommit with no checks",
          "Disable durability"],
         "Balance atomicity and resumability.", "Chunks plus idempotency.", 3),
        ("CHECK constraint exists but bad data still arrived via a column "
         "the check doesn't cover (e.g. discount > price). Lesson?",
         "Constraints must encode the actual business rule across columns",
         ["CHECK never works", "Add an index", "Use DEFAULT"],
         "Encode the real invariant.", "Rule must match reality.", 3),
    ])
    # -- tf
    b.truths(L, "tf-txn", [
        ("COMMIT makes transaction changes permanent.", True,
         "Durability after commit.", "Commit persists.", 2),
        ("ROLLBACK can undo a transaction committed yesterday.", False,
         "Only uncommitted work rolls back; use backups/compensating "
         "transactions after commit.", "Committed is final.", 2),
        ("Foreign keys guarantee child rows reference existing parents "
         "(when enforced).", True,
         "Referential integrity.", "Parents must exist.", 2),
        ("SQLite enforces foreign keys by default on every connection.",
         False, "PRAGMA foreign_keys = ON is required per connection.",
         "Off by default in SQLite.", 3),
        ("A CHECK constraint can reference other columns of the same row.",
         True, "Row-level rules across columns are allowed.",
         "Same-row columns.", 3),
        ("Savepoints allow partial rollback within a transaction.", True,
         "ROLLBACK TO savepoint.", "Partial undo.", 3),
        ("PRIMARY KEY columns can contain NULL in standard SQL.", False,
         "PK implies NOT NULL.", "Keys are never NULL.", 2),
        ("Isolation levels trade consistency guarantees against concurrency.",
         True, "Stronger isolation, more blocking/aborts.",
         "Consistency versus concurrency.", 3),
    ])
    # -- bug
    bugs = [
        ("BEGIN; UPDATE accounts SET balance = balance - 100 WHERE id = 1; -- app crashes here, no COMMIT",
         "On crash/disconnect the uncommitted transaction rolls back; ensure code COMMITs or ROLLBACKs explicitly",
         ["The debit is permanent", "Balance becomes NULL",
          "The table locks forever"],
         "Uncommitted work is discarded.", "No commit, no change."),
        ("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id)); -- inserts of user_id=999 succeed in SQLite",
         "Enable PRAGMA foreign_keys = ON on the connection",
         ["Add an index", "Quote user_id", "Make user_id UNIQUE"],
         "SQLite FK enforcement is opt-in per connection.",
         "Pragma missing."),
        ("INSERT INTO products (sku, price) VALUES ('A1', -10); -- CHECK (price >= 0) exists",
         "The insert is rejected by the CHECK constraint; validate/fix the price",
         ["It inserts with price 0", "CHECK only warns",
          "It inserts NULL price"],
         "Constraints reject violations.", "Check rejects."),
        ("UPDATE users SET email = 'a@b.c' WHERE id = 2; -- another user already has that email, UNIQUE(email) exists",
         "The update fails on the unique constraint; handle the conflict in app logic",
         ["Both users share the email", "The other user is deleted",
          "Email becomes NULL"],
         "Uniqueness is enforced on update too.", "Unique violation."),
        ("BEGIN; DELETE FROM orders WHERE user_id = 1; COMMIT; ROLLBACK;",
         "The delete is committed and stands; the trailing ROLLBACK cannot undo it (no transaction is active)",
         ["It restores the deleted orders", "It errors and restores them",
          "It also deletes the matching users"],
         "Committed work cannot roll back; ROLLBACK after COMMIT has "
         "no transaction to undo.", "Too late to roll back."),
        ("CREATE TABLE t (id INTEGER PRIMARY KEY, qty INTEGER CHECK (qty > 0) DEFAULT 0);",
         "The DEFAULT 0 violates the CHECK; inserts omitting qty will fail — set DEFAULT 1",
         ["Defaults bypass CHECK", "CHECK ignores defaults",
          "qty becomes NULL"],
         "Defaults must satisfy constraints.", "Default versus check."),
        ("SAVEPOINT s; UPDATE t SET x = 1; RELEASE s;",
         "Nothing is wrong; RELEASE merges the savepoint into the transaction",
         ["RELEASE commits the whole transaction in standard SQL",
          "Savepoints need BEGIN inside", "UPDATE needs WHERE"],
         "Valid savepoint usage.", "Verify before fixing."),
        ("UPDATE accounts SET balance = balance - 100 WHERE id = 1 AND balance >= 100; -- app ignores rows-affected",
         "Check affected rows: 0 means insufficient funds and the credit must not proceed",
         ["The update always succeeds", "Balance goes negative",
          "Add DISTINCT"],
         "Guarded update plus rowcount check.", "Verify the guard matched."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup = table("accounts", "id INTEGER, balance INTEGER",
                      [(1, 500), (2, 300)])
        if "products" in code:
            setup = ("CREATE TABLE products (id INTEGER PRIMARY KEY, "
                     "sku TEXT, price INTEGER CHECK (price >= 0));")
        elif "DELETE FROM orders" in code:
            setup = table("orders",
                          "id INTEGER PRIMARY KEY, user_id INTEGER, "
                          "amount INTEGER",
                          [(1, 1, 100), (2, 1, 50), (3, 2, 70)])
        elif "REFERENCES users" in code:
            setup, _ = users_setup(i, 3)
        elif "UPDATE users SET email" in code:
            setup = table(
                "users",
                "id INTEGER PRIMARY KEY, name TEXT, "
                "email TEXT UNIQUE",
                [(1, "Ali", "a@b.c"), (2, "Sara", "sara@x.y")])
        elif "SAVEPOINT" in code:
            setup = table("t", "id INTEGER PRIMARY KEY, x INTEGER",
                          [(1, 0), (2, 0)])
        elif "users" in code and "orders" not in code:
            setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "Given the setup, what is the issue/fix for the last "
              "statement(s)?", setup + "\n" + code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson14(b, L):
    idx = 13
    # -- output: join reconstructs normalized data
    for i in range(9):
        users, urows = users_setup(i, 3)
        orders = table("orders", "id INTEGER, user_id INTEGER, "
                                 "amount INTEGER",
                       [(1, 1, 100), (2, 1, 50), (3, 2, 70)])
        setup = users + "\n" + orders
        query, wrongs = [
            ("SELECT o.id, u.name, u.city, o.amount FROM orders o "
             "JOIN users u ON u.id = o.user_id ORDER BY o.id",
             ["SELECT o.id, u.name, o.amount FROM orders o "
              "JOIN users u ON u.id = o.user_id ORDER BY o.id",
              "SELECT o.id, u.city, u.name, o.amount FROM orders o "
              "JOIN users u ON u.id = o.user_id ORDER BY o.id",
              "SELECT u.name, SUM(o.amount) FROM orders o "
              "JOIN users u ON u.id = o.user_id GROUP BY u.name "
              "ORDER BY u.name"]),
            ("SELECT u.city, COUNT(o.id), SUM(o.amount) FROM users u "
             "LEFT JOIN orders o ON o.user_id = u.id "
             "GROUP BY u.city ORDER BY u.city",
             ["SELECT u.city, COUNT(*) FROM users u "
              "LEFT JOIN orders o ON o.user_id = u.id "
              "GROUP BY u.city ORDER BY u.city",
              "SELECT city, COUNT(*) FROM users GROUP BY city ORDER BY city",
              "SELECT u.name, SUM(o.amount) FROM users u "
              "JOIN orders o ON o.user_id = u.id GROUP BY u.name "
              "ORDER BY u.name"]),
        ][i % 2]
        out_sql(b, L, "out-normalized-join", setup, query, wrongs,
                "Normalized storage keeps user facts once in users; joins "
                "reconstruct the combined view at query time.",
                "Store once, join to read.", df(idx, i))
    # -- output: junction table many-to-many
    for i in range(8):
        students = table("students", "id INTEGER, name TEXT",
                         [(1, NAMES[i]), (2, NAMES[(i + 1) % len(NAMES)]),
                          (3, NAMES[(i + 2) % len(NAMES)])])
        courses = table("courses", "id INTEGER, title TEXT",
                        [(1, "SQL"), (2, "Python"), (3, "CSS")])
        enroll = table("enrollments",
                       "student_id INTEGER, course_id INTEGER",
                       [(1, 1), (1, 2), (2, 1), (3, 3)])
        setup = students + "\n" + courses + "\n" + enroll
        query, wrongs = [
            ("SELECT s.name, c.title FROM enrollments e "
             "JOIN students s ON s.id = e.student_id "
             "JOIN courses c ON c.id = e.course_id "
             "ORDER BY s.id, c.id",
             ["SELECT s.name, c.title FROM students s "
              "JOIN courses c ON c.id = s.id ORDER BY s.id",
              "SELECT c.title, COUNT(*) FROM enrollments e "
              "JOIN courses c ON c.id = e.course_id GROUP BY c.title "
              "ORDER BY c.title",
              "SELECT s.name, COUNT(*) FROM enrollments e "
              "JOIN students s ON s.id = e.student_id GROUP BY s.name "
              "ORDER BY s.name"]),
            ("SELECT c.title, COUNT(e.student_id) FROM courses c "
             "LEFT JOIN enrollments e ON e.course_id = c.id "
             "GROUP BY c.id, c.title ORDER BY c.id",
             ["SELECT c.title, COUNT(*) FROM courses c "
              "LEFT JOIN enrollments e ON e.course_id = c.id "
              "GROUP BY c.id, c.title ORDER BY c.id",
              "SELECT s.name, COUNT(e.course_id) FROM students s "
              "LEFT JOIN enrollments e ON e.student_id = s.id "
              "GROUP BY s.id, s.name ORDER BY s.id",
              "SELECT title FROM courses ORDER BY id"]),
        ][i % 2]
        out_sql(b, L, "out-junction", setup, query, wrongs,
                "Many-to-many relationships live in a junction table with "
                "two foreign keys; joins through it list pairings.",
                "Junction table holds the pairs.", df(idx, i + 2))
    # -- output: redundancy counting in denormalized vs normalized
    for i in range(8):
        rows = [(1, NAMES[i], CITIES[i % 6], 100),
                (2, NAMES[i], CITIES[i % 6], 50),
                (3, NAMES[(i + 1) % len(NAMES)], CITIES[(i + 1) % 6], 70),
                (4, NAMES[i], CITIES[i % 6], 30)]
        setup = table("orders_flat",
                      "id INTEGER, user_name TEXT, user_city TEXT, "
                      "amount INTEGER", rows)
        query, wrongs = [
            ("SELECT user_name, COUNT(*) FROM orders_flat "
             "GROUP BY user_name ORDER BY user_name",
             ["SELECT COUNT(DISTINCT user_name) FROM orders_flat",
              "SELECT user_city, COUNT(*) FROM orders_flat "
              "GROUP BY user_city ORDER BY user_city",
              "SELECT user_name, SUM(amount) FROM orders_flat "
              "GROUP BY user_name ORDER BY user_name"]),
            ("SELECT COUNT(DISTINCT user_name), COUNT(*) FROM orders_flat",
             ["SELECT COUNT(*), COUNT(DISTINCT user_name) FROM orders_flat",
              "SELECT COUNT(DISTINCT user_city), COUNT(*) FROM orders_flat",
              "SELECT COUNT(*) FROM orders_flat"]),
        ][i % 2]
        out_sql(b, L, "out-redundancy", setup, query, wrongs,
                "In the flat table, user facts repeat on every order row — "
                "the redundancy normalization removes (update anomalies "
                "follow).", "Repeated facts signal redundancy.",
                df(idx, i + 4))
    # -- output: history / slowly changing via effective dates
    for i in range(8):
        rows = [(1, 1, CITIES[i % 6], "2025-01-01"),
                (2, 1, CITIES[(i + 2) % 6], "2026-01-01"),
                (3, 2, CITIES[(i + 1) % 6], f"2025-06-{i + 1:02d}")]
        setup = table("user_cities",
                      "id INTEGER, user_id INTEGER, city TEXT, "
                      "valid_from TEXT", rows)
        query, wrongs = [
            ("SELECT user_id, city FROM user_cities uc WHERE valid_from = "
             "(SELECT MAX(valid_from) FROM user_cities "
             "WHERE user_id = uc.user_id) ORDER BY user_id",
             ["SELECT user_id, city FROM user_cities ORDER BY user_id, valid_from",
              "SELECT user_id, MIN(city) FROM user_cities GROUP BY user_id "
              "ORDER BY user_id",
              "SELECT user_id, city FROM user_cities WHERE valid_from = "
              "(SELECT MIN(valid_from) FROM user_cities "
              "WHERE user_id = uc.user_id) ORDER BY user_id"]),
            ("SELECT user_id, COUNT(*) FROM user_cities GROUP BY user_id "
             "ORDER BY user_id",
             ["SELECT COUNT(*) FROM user_cities",
              "SELECT user_id, COUNT(DISTINCT city) FROM user_cities "
              "GROUP BY user_id ORDER BY user_id",
              "SELECT city, COUNT(*) FROM user_cities GROUP BY city "
              "ORDER BY city"]),
        ][i % 2]
        out_sql(b, L, "out-history", setup, query, wrongs,
                "History tables keep one row per change with effective "
                "dates; 'current' is the row with the latest valid_from "
                "per user.", "Latest row wins.", df(idx, i + 1))
    # -- mc facts: normal forms
    b.facts(L, "mc-normal-forms", [
        ("First Normal Form (1NF) requires…",
         "atomic values: no lists/repeating groups inside a column",
         ["a primary key on every table only", "no NULLs",
          "foreign keys everywhere"],
         "One value per cell.", "Atomic values.", 2),
        ("Storing tags as 'sql,css,html' in one column violates…",
         "1NF (non-atomic, hard to query/join/constraint)",
         ["3NF only", "no normal form", "ACID"],
         "Comma lists are the classic 1NF violation.",
         "Lists in cells break 1NF.", 2),
        ("Second Normal Form (2NF) removes…",
         "partial dependencies: non-key columns depending on part of a composite key",
         ["transitive dependencies", "all redundancy",
          "NULL values"],
         "Whole key, not part of it.", "No partial dependencies.", 3),
        ("Third Normal Form (3NF) removes…",
         "transitive dependencies: non-key columns depending on other non-key columns",
         ["partial dependencies", "many-to-many relationships",
          "indexes"],
         "Facts depend on the key, the whole key, and nothing but the key.",
         "Nothing but the key.", 3),
        ("orders(id, user_id, user_city) where user_city depends on user_id "
         "violates…",
         "3NF: user_city belongs in users, not repeated per order",
         ["1NF", "no rule; it is fine", "2NF only if id is composite"],
         "Transitive dependency through user_id.", "City belongs to user.", 3),
        ("An update anomaly is when…",
         "changing a fact in one place leaves inconsistent copies elsewhere",
         ["an UPDATE is slow", "a transaction deadlocks",
          "an index is missing"],
         "Redundant copies drift.", "Copies disagree.", 2),
        ("A deletion anomaly is when…",
         "deleting a row destroys unrelated facts stored only there",
         ["DELETE is blocked by FK", "rows cannot be deleted",
          "a table is dropped"],
         "Facts entangled in one row.", "Losing facts by deleting.", 3),
        ("BCNF strengthens 3NF by requiring…",
         "every determinant (left side of a dependency) to be a candidate key",
         ["no composite keys", "no NULLs", "single-column tables"],
         "Determinants must be keys.", "Every determinant a key.", 3),
    ])
    # -- mc: schema design choices
    b.facts(L, "mc-schema-design", [
        ("Many-to-many (students/courses) is modeled with…",
         "a junction table with two FKs (composite PK of both)",
         ["a comma list of course ids on students",
          "course1, course2, course3 columns",
          "duplicating student rows per course in students"],
         "Junction table pattern.", "Pairs in their own table.", 2),
        ("Surrogate keys (auto id) versus natural keys (email): surrogate "
         "keys mainly…",
         "stay stable when natural values change and keep joins compact",
         ["are always faster in every query", "remove the need for uniqueness on email",
          "are required by SQL"],
         "Stability and size.", "Stable identity.", 3),
        ("Storing money as FLOAT is risky because…",
         "binary floating point cannot represent many decimal amounts exactly; use DECIMAL/integer cents",
         ["floats are slower", "floats cannot be summed",
          "floats need quotes"],
         "Exact decimal arithmetic for money.", "Cents or DECIMAL.", 2),
        ("Timestamps should generally be stored…",
         "in UTC with timezone-aware handling at display time",
         ["in each user's local time without offset",
          "as formatted text 'Jan 5, 2026'",
          "as separate date and time strings"],
         "UTC storage avoids DST ambiguity.", "Store UTC.", 3),
        ("A polymorphic association (commentable_type + commentable_id) "
         "trade-off:",
         "flexibility, but no real foreign key can enforce the reference",
         ["it is fully enforced by FKs", "it requires junction tables",
          "it prevents joins"],
         "No FK integrity for polymorphic refs.", "Flexibility versus integrity.", 3),
        ("Denormalizing (e.g. cached counters) is justified when…",
         "measured read performance needs it and you maintain consistency deliberately",
         ["always, for simplicity", "never under any circumstances",
          "only in NoSQL"],
         "Deliberate, measured trade-off.", "Measure, then denormalize.", 3),
        ("Soft-delete flags interact with UNIQUE(email) by…",
         "blocking re-registration with a deleted account's email unless the unique index is partial",
         ["no interaction", "automatically freeing the email",
          "deleting the row"],
         "Partial unique indexes solve it.", "Deleted rows still collide.", 3),
        ("An EAV (entity-attribute-value) table's main downside is…",
         "queries get complex and types/constraints are hard to enforce",
         ["it cannot store strings", "it needs no keys",
          "it is always slower for single-attribute reads"],
         "Flexibility costs queryability.", "Hard to query and constrain.", 3),
    ])
    # -- mc pick schema
    goals = [
        ("product tags where each product has many tags and tags are shared",
         "products, tags, product_tags(product_id, tag_id) junction",
         ["products.tags_csv text column",
          "tag1..tag5 columns on products",
          "duplicate product row per tag"]),
        ("order line items with quantity and price at purchase time",
         "order_items(order_id, product_id, qty, unit_price) — price snapshot on the item",
         ["orders.product_ids list",
          "products.order_id single column",
          "order_items without price, always joining current product price as history-safe"]),
        ("user addresses where users can have several",
         "addresses(id, user_id FK, ...) one-to-many",
         ["users.address1, address2, address3 columns",
          "addresses stored as JSON list with no keys as the relational design",
          "duplicate user rows per address"]),
        ("audit trail of who changed what when",
         "audit_log(id, actor_id, entity, entity_id, action, created_at, details)",
         ["overwriting rows and relying on memory",
          "a boolean changed flag",
          "storing history in the row's name column"]),
        ("hierarchical categories (parent category)",
         "categories(id, parent_id FK -> categories.id, name) self-reference",
         ["category_level1, level2, level3 columns",
          "a separate table per level",
          "comma-separated path as the only structure"]),
        ("exactly one settings row per user",
         "settings(user_id PK/FK, ...) — user_id as primary key",
         ["settings with no key", "settings duplicated per login",
          "JSON blob on users as the enforced design"]),
        ("prices that change over time with history queries",
         "price_history(product_id, price, valid_from) plus current-price logic",
         ["overwriting products.price only",
          "price_old, price_new columns",
          "storing price in the product name"]),
        ("likes: user can like a post once",
         "likes(user_id, post_id, PK(user_id, post_id))",
         ["posts.like_count only, no who",
          "users.liked_post_ids csv",
          "likes with no uniqueness"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-schema", f"Best schema for {goal}?", correct,
             wrong, f"The design is: {correct}.",
             "One fact, one place; relationships as tables/keys.",
             df(idx, i + 3))
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A user's city is stored on users and copied onto every order; "
         "after a move, reports disagree. Root cause?",
         "Redundant fact with update anomaly; store city once (or snapshot intentionally as ship_city)",
         ["Missing index", "Too many joins", "NULL cities"],
         "One source of truth, or deliberate snapshot.",
         "Copies drift.", 3),
        ("Querying 'products with tag sql' is painful with tags_csv. Fix?",
         "Normalize into tags + junction table; then join/filter cleanly",
         ["LIKE '%sql%' forever", "Add an index on tags_csv",
          "Split into tag1..tag9"],
         "Atomic values enable relational queries.", "Normalize the list.", 2),
        ("A report is slow joining 6 normalized tables. Before "
         "denormalizing, first check…",
         "indexes on join/filter keys and the actual execution plan",
         ["dropping constraints", "adding redundant columns everywhere",
          "removing primary keys"],
         "Plans and indexes before schema surgery.", "Measure the plan.", 3),
        ("Order totals stored on orders and also computable from items "
         "disagree after item edits. Design answer?",
         "Decide the source of truth: compute from items, or maintain total transactionally with constraints/triggers",
         ["Store a third copy", "Round both", "Delete items"],
         "Derived data needs a maintenance rule.", "One source of truth.", 3),
        ("Multi-tenant app: every table has tenant_id. Key integrity "
         "practice?",
         "Composite FKs/indexes including tenant_id so cross-tenant references are impossible",
         ["Trust app code only", "Separate database per row",
          "UNIQUE(id) alone suffices"],
         "Tenant-scoped keys enforce isolation.", "Tenant in the keys.", 3),
        ("A 'flexible' JSON column holds product attributes; filtering by "
         "attribute is now core. Evolution?",
         "Promote hot attributes to real columns/indexes (or generated columns), keep JSON for the long tail",
         ["More JSON nesting", "EAV for everything",
          "LIKE searches on JSON text"],
         "Promote what you query.", "Columns for hot attributes.", 3),
        ("Deleting a product must not erase sales history. Schema answer?",
         "order_items snapshot name/price and FK with RESTRICT or soft-delete products",
         ["ON DELETE CASCADE from products to items",
          "No FK at all", "Store product name only in products"],
         "History must survive catalog changes.", "Snapshot plus restrict.", 3),
    ])
    # -- tf
    b.truths(L, "tf-schema", [
        ("Comma-separated lists in a column violate 1NF.", True,
         "Values must be atomic.", "Atomic values.", 2),
        ("Many-to-many relationships need a junction table in relational design.",
         True, "Pairs get their own table.", "Junction table.", 2),
        ("3NF removes transitive dependencies.", True,
         "Non-key facts depend only on the key.", "Nothing but the key.", 3),
        ("Denormalization is always a mistake.", False,
         "Measured, maintained denormalization can be right.",
         "Deliberate trade-off.", 3),
        ("Storing money in FLOAT risks rounding errors.", True,
         "Use DECIMAL or integer cents.", "Exact decimals.", 2),
        ("A foreign key column belongs on the 'many' side of one-to-many.",
         True, "Each child points to its parent.", "FK on many side.", 2),
        ("Surrogate keys remove the need for unique constraints on natural identifiers.",
         False, "Emails still need UNIQUE if they must be unique.",
         "Keep natural uniqueness.", 3),
        ("Normalization mainly trades write simplicity/integrity against join cost at read time.",
         True, "Store once, join to read.", "Integrity versus joins.", 3),
    ])
    # -- bug
    bugs = [
        ("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_name TEXT, user_city TEXT, amount INTEGER);",
         "Normalize: orders.user_id FK to users(id, name, city); user facts stored once",
         ["Add an index on user_name", "Make user_city UNIQUE",
          "Rename amount"],
         "Repeated user facts cause update anomalies.",
         "Facts in the wrong table."),
        ("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, tags TEXT); -- tags = 'sql,css'",
         "Split into tags + product_tags junction table (1NF)",
         ["Index tags", "Quote tags", "Make tags UNIQUE"],
         "List in a cell.", "Atomic values."),
        ("CREATE TABLE enrollments (student_id INTEGER, course_id INTEGER); -- duplicates allowed",
         "Add PRIMARY KEY (student_id, course_id) and FKs to both tables",
         ["Add a name column", "Make student_id UNIQUE alone",
          "Remove course_id"],
         "Junction needs composite key plus FKs.", "Key the pair."),
        ("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT); -- app assumes emails unique",
         "Add UNIQUE constraint on email so the database enforces it",
         ["Add an index only", "Quote email", "Make email the PK and drop id as the only fix"],
         "Assumptions need constraints.", "Enforce uniqueness."),
        ("CREATE TABLE order_items (order_id INTEGER, product_id INTEGER, qty INTEGER); -- price read from products",
         "Snapshot unit_price on order_items so history survives price changes",
         ["Add product name only", "Make qty UNIQUE",
          "Remove product_id"],
         "Historical price must be captured.", "Snapshot the price."),
        ("CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, manager_name TEXT);",
         "Use manager_id FK referencing employees(id), not a copied name",
         ["Index manager_name", "Make manager_name UNIQUE",
          "Quote manager_name"],
         "Reference by key, not copied text.", "FK, not name copy."),
        ("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER REFERENCES users(id) ON DELETE CASCADE, body TEXT); -- deleting a user erases all posts silently",
         "Decide deliberately: RESTRICT, SET NULL with nullable author, or soft-delete users",
         ["CASCADE is always correct", "Remove author_id",
          "Add DISTINCT"],
         "Cascade is a policy choice with data-loss impact.",
         "Deliberate delete policy."),
        ("CREATE TABLE settings (user_id INTEGER, theme TEXT, lang TEXT); -- multiple rows per user appear",
         "Make user_id the PRIMARY KEY (one settings row per user)",
         ["Add an index on theme", "Quote lang",
          "Add a second user_id column"],
         "One-to-one needs key enforcement.", "Key enforces cardinality."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup = "-- schema under review"
        b.bug(L, "bug-fix",
              "What is the schema design fix?", code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson15(b, L):
    idx = 14
    # -- output: parameterized-style literal matching (injection payload as data)
    for i in range(9):
        setup, rows = users_setup(i)
        payload = ["' OR '1'='1", "x' OR 1=1 --", "' OR ''='",
                   "admin'--"][i % 4]
        escaped = payload.replace("'", "''")
        query = (f"SELECT name FROM users WHERE name = '{escaped}' "
                 f"ORDER BY id")
        wrongs = ["SELECT name FROM users ORDER BY id",
                  f"SELECT name FROM users WHERE name = '{rows[0][1]}' "
                  f"ORDER BY id",
                  "SELECT name FROM users WHERE 1 = 1 ORDER BY id"]
        out_sql(b, L, "out-injection-data", setup, query, wrongs,
                "When a value is bound as a parameter (shown here as a "
                "properly escaped literal), an injection payload is just "
                "data: it matches no name and returns no rows.",
                "Payload as data matches nothing.", df(idx, i))
    # -- output: LIKE escaping / wildcard data
    for i in range(8):
        rows = [(1, "100% legit"), (2, "1000 items"), (3, "100x zoom"),
                (4, "50% off")]
        setup = table("products", "id INTEGER, name TEXT", rows)
        query, wrongs = [
            ("SELECT name FROM products WHERE name LIKE '100\\%%' "
             "ESCAPE '\\' ORDER BY id",
             ["SELECT name FROM products WHERE name LIKE '100%' ORDER BY id",
              "SELECT name FROM products WHERE name LIKE '%100%' ORDER BY id",
              "SELECT name FROM products ORDER BY id"]),
            ("SELECT name FROM products WHERE name LIKE '%\\%%' "
             "ESCAPE '\\' ORDER BY id",
             ["SELECT name FROM products WHERE name LIKE '%%%' ORDER BY id",
              "SELECT name FROM products WHERE name LIKE '100%' ORDER BY id",
              "SELECT name FROM products WHERE name LIKE '%off' ORDER BY id"]),
        ][i % 2]
        # vary setup slightly per i to keep code unique within lesson
        setup = setup.replace("'50% off'", f"'{40 + i}% off'")
        out_sql(b, L, "out-like-escape", setup, query, wrongs,
                "Escaping % in LIKE (with ESCAPE) matches a literal percent "
                "sign instead of acting as a wildcard — user input in "
                "patterns needs this treatment.",
                "Literal percent needs escaping.", df(idx, i + 2))
    # -- output: least-privilege style filtered view result
    for i in range(8):
        setup, rows = users_setup(i, 5)
        query, wrongs = [
            ("SELECT id, name, city FROM users WHERE city = '"
             + CITIES[i % 6] + "' ORDER BY id",
             ["SELECT id, name, city FROM users ORDER BY id",
              "SELECT name FROM users ORDER BY id",
              "SELECT id, name, city FROM users WHERE city <> '"
              + CITIES[i % 6] + "' ORDER BY id"]),
            ("SELECT COUNT(*) AS users_in_city FROM users WHERE city = '"
             + CITIES[(i + 2) % 6] + "'",
             ["SELECT COUNT(*) FROM users",
              "SELECT COUNT(DISTINCT city) FROM users",
              "SELECT COUNT(*) FROM users WHERE city <> '"
              + CITIES[(i + 2) % 6] + "'"]),
        ][i % 2]
        out_sql(b, L, "out-scoped-access", setup, query, wrongs,
                "Scoped queries/views expose only the rows and columns a "
                "role needs — the data-level side of least privilege.",
                "Only needed rows and columns.", df(idx, i + 4))
    # -- output: password hash column never selected / masked output
    for i in range(8):
        rows = [(1, NAMES[i], "hash-a"), (2, NAMES[(i + 1) % len(NAMES)], "hash-b"),
                (3, NAMES[(i + 2) % len(NAMES)], "hash-c")]
        setup = table("users", "id INTEGER, name TEXT, password_hash TEXT",
                      rows)
        query, wrongs = [
            ("SELECT id, name FROM users ORDER BY id",
             ["SELECT id, name, password_hash FROM users ORDER BY id",
              "SELECT name, password_hash FROM users ORDER BY id",
              "SELECT * FROM users ORDER BY id"]),
            ("SELECT name, '********' AS password FROM users ORDER BY id",
             ["SELECT name, password_hash FROM users ORDER BY id",
              "SELECT name FROM users ORDER BY id",
              "SELECT password_hash, name FROM users ORDER BY id"]),
        ][i % 2]
        out_sql(b, L, "out-no-secrets", setup, query, wrongs,
                "Never select secret columns into API/report output; name "
                "columns explicitly instead of SELECT * so hashes cannot "
                "leak when schemas grow.",
                "Explicit columns, no secrets.", df(idx, i + 1))
    # -- mc facts: injection
    b.facts(L, "mc-injection", [
        ("SQL injection happens when…",
         "untrusted input is concatenated into SQL text and parsed as code",
         ["queries are too long", "indexes are missing",
          "users type in uppercase"],
         "Data/code confusion.", "Input becomes code.", 2),
        ("The primary defense against SQL injection is…",
         "parameterized queries / prepared statements with bound parameters",
         ["escaping quotes by hand", "blocking the word SELECT",
          "using stored procedures with concatenation inside"],
         "Parameters separate code from data.", "Bind, don't concatenate.", 2),
        ("Why can't table/column names be bound parameters?",
         "Parameters bind values, not identifiers; whitelist identifiers in code instead",
         ["They can, with quotes", "Identifiers are values",
          "Only in MySQL"],
         "Identifiers need allowlists.", "Values bind, names whitelist.", 3),
        ("Dynamic ORDER BY from user input should be handled by…",
         "mapping input to a fixed allowlist of sort columns/directions",
         ["concatenating the raw input", "binding it as a string parameter",
          "escaping quotes only"],
         "Allowlist dynamic identifiers.", "Allowlist sorts.", 3),
        ("Second-order injection is when…",
         "stored malicious data is later concatenated into another query",
         ["two injections happen at once", "the database injects the app",
          "injection via CSS"],
         "Stored payload, later execution.", "Delayed payload.", 3),
        ("Escaping input manually instead of parameters is fragile because…",
         "encoding/charset and context edge cases are easy to miss",
         ["escaping is illegal", "parameters are slower always",
          "quotes cannot be escaped"],
         "Hand-escaping misses contexts.", "Parameters are systematic.", 3),
        ("An ORM prevents injection only if…",
         "you use its parameter binding, not raw string interpolation",
         ["it is installed", "models are defined",
          "migrations exist"],
         "Raw SQL in ORMs can still inject.", "Binding still required.", 3),
        ("Error messages revealing table/column names help attackers by…",
         "guiding injection payload crafting (information disclosure)",
         ["slowing the database", "locking tables",
          "disabling parameters"],
         "Verbose errors leak schema.", "Hide internal errors.", 3),
    ])
    # -- mc: least privilege / grants
    b.facts(L, "mc-privilege", [
        ("Least privilege means an app account should have…",
         "only the permissions its job needs (e.g. SELECT/INSERT/UPDATE on its tables)",
         ["superuser for convenience", "DROP on all tables",
          "no password"],
         "Minimum necessary access.", "Only what's needed.", 2),
        ("GRANT SELECT ON reports TO analyst_role; gives…",
         "read-only access to that table/view for that role (standard SQL)",
         ["ownership of the table", "delete rights",
          "access to all tables"],
         "Scoped read grant.", "Read-only, scoped.", 2),
        ("Why separate read-only reporting credentials?",
         "A leaked/compromised reporter cannot modify or delete data",
         ["Reports run faster", "SELECT needs special hardware",
          "It avoids indexes"],
         "Blast-radius reduction.", "Limit the damage.", 3),
        ("Row-level security (PostgreSQL RLS) enforces…",
         "per-row access policies inside the database itself",
         ["faster joins", "column encryption",
          "automatic backups"],
         "Database-enforced row policies.", "Policies per row.", 3),
        ("Secrets (DB passwords) should live…",
         "in a secret manager/environment, never committed to source control",
         ["in the README", "hardcoded in SQL files",
          "in table names"],
         "Secret management basics.", "Never in the repo.", 2),
        ("Password storage in the users table should be…",
         "a slow salted hash (bcrypt/argon2), never plaintext or fast unsalted hash",
         ["plaintext for support", "MD5 for speed",
          "reversible encryption with key in the same DB"],
         "Salted slow hashing.", "Hash, salt, slow.", 2),
        ("Audit logging of sensitive data access helps…",
         "detect misuse and satisfy compliance investigations",
         ["speed queries", "replace backups", "encrypt data"],
         "Who saw what, when.", "Trace access.", 3),
        ("GRANT ... WITH GRANT OPTION additionally lets the grantee…",
         "pass the privilege on to others — grant sparingly",
         ["delete the table", "bypass RLS",
          "create superusers"],
         "Delegation of privileges.", "Can re-grant.", 3),
    ])
    # -- mc pick secure code
    goals = [
        ("find a user by email from a login form",
         "Prepared statement: SELECT ... WHERE email = ? with the email bound as a parameter",
         ["f\"SELECT ... WHERE email = '{email}'\" string formatting",
          "\"SELECT ... WHERE email = '\" + email + \"'\"",
          "Escaping single quotes manually then concatenating"]),
        ("sort products by a user-chosen column",
         "Map the choice through an allowlist {'price': 'price', 'name': 'name'} then interpolate the fixed identifier",
         ["ORDER BY {user_input} directly",
          "ORDER BY ? with column name as parameter",
          "ORDER BY 'price' quoted string as column sort"]),
        ("search names containing user text",
         "WHERE name LIKE ? with parameter '%' + escaped_term + '%' and ESCAPE for %/_ in the term",
         ["WHERE name LIKE '%{term}%' concatenated",
          "WHERE name = term",
          "Blocking % in input as the only defense"]),
        ("IN list from a variable number of ids",
         "Generate one placeholder per id: IN (?, ?, ?) and bind each",
         ["IN ({','.join(ids)}) with raw input strings",
          "IN (?) binding the whole list as one string",
          "Concatenate ids after checking they look numeric-ish in comments"]),
        ("reporting tool needs sales data",
         "Read-only role on a reporting view exposing only needed columns",
         ["Production superuser credentials",
          "App's write account shared",
          "Direct table access including password hashes"]),
        ("admin deletes a user by id from a form",
         "Parameterized DELETE with id bound, plus authorization check and audit log",
         ["DELETE concatenated with the raw id field",
          "DROP TABLE users",
          "DELETE without WHERE after checking id in the UI"]),
        ("store API keys for integrations",
         "Store a hash of the key, show the secret once, compare hashes on use",
         ["Store plaintext keys in a table",
          "Store keys in source code",
          "Email keys to all admins"]),
        ("multi-tenant queries must not leak other tenants' rows",
         "Always scope by tenant_id from the authenticated session (and/or RLS policies)",
         ["Trust a tenant_id sent by the client",
          "Filter in the frontend only",
          "Use SELECT * and hide rows in UI"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-secure", f"Secure approach to {goal}?", correct,
             wrong, f"The secure approach: {correct}.",
             "Parameters for values, allowlists for identifiers.",
             df(idx, i + 3))
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A pen test shows ' OR '1'='1 in the search box returns all users. "
         "Root cause and fix?",
         "String concatenation in the query; switch to bound parameters",
         ["Missing index", "Too many users", "LIKE wildcard issue only"],
         "Classic injection.", "Bind the parameter.", 2),
        ("The app connects as DB superuser; an injection bug becomes full "
         "database compromise. Defense in depth?",
         "Least-privilege app account so injected SQL still cannot DROP/grant/read secrets",
         ["Longer passwords only", "More indexes",
          "Disable SELECT"],
         "Limit blast radius.", "Least privilege contains bugs.", 3),
        ("Backups contain password hashes and PII; storing them unencrypted "
         "on a shared drive risks…",
         "breach impact multiplication; encrypt backups and restrict access",
         ["slower restores only", "nothing, hashes are safe anywhere",
          "index corruption"],
         "Backups are sensitive data too.", "Encrypt and restrict backups.", 3),
        ("A debug endpoint returns raw SQL errors with schema details in "
         "production. Fix?",
         "Log details server-side; return generic errors to clients",
         ["Add more detail", "Disable logging",
          "Return the query text too"],
         "Information disclosure.", "Generic client errors.", 3),
        ("CSV export of user-generated names opened in spreadsheets can "
         "execute formulas (=cmd...). This is…",
         "CSV/formula injection; sanitize leading =, +, -, @ in exported cells",
         ["SQL injection", "XSS", "a JOIN problem"],
         "Spreadsheet formula injection.", "Sanitize export cells.", 3),
        ("Timing differences reveal whether an email exists at login. "
         "Mitigation direction?",
         "Uniform responses/timing and rate limiting for auth endpoints",
         ["Faster indexes", "Longer emails", "CAPTCHA on SELECT"],
         "User enumeration defense.", "Uniform auth responses.", 3),
        ("A read replica for analytics has prod credentials with write "
         "rights. Risk?",
         "Analytics compromise or accidental writes affect production data paths",
         ["None, replicas ignore writes always",
          "Slower reports", "Too much storage"],
         "Scope replica credentials read-only.", "Read-only analytics.", 3),
    ])
    # -- tf
    b.truths(L, "tf-security", [
        ("Parameterized queries are the primary SQL injection defense.", True,
         "Code/data separation.", "Bind parameters.", 2),
        ("Escaping quotes by hand is as reliable as parameter binding.",
         False, "Context/encoding edge cases make it fragile.",
         "Parameters win.", 3),
        ("Table names can be bound as query parameters.", False,
         "Only values bind; identifiers need allowlists.",
         "Names aren't values.", 3),
        ("Apps should connect with least-privilege accounts.", True,
         "Limit blast radius.", "Minimum access.", 2),
        ("Passwords should be stored as salted slow hashes.", True,
         "bcrypt/argon2 class.", "Salted and slow.", 2),
        ("SELECT * in APIs risks leaking newly added sensitive columns.",
         True, "Explicit columns prevent surprise exposure.",
         "Name your columns.", 3),
        ("Stored procedures automatically prevent injection.", False,
         "Concatenation inside procedures still injects.",
         "Binding still required.", 3),
        ("Read-only reporting roles reduce damage from credential leaks.",
         True, "Cannot modify data.", "Read-only containment.", 3),
    ])
    # -- bug
    bugs = [
        ("query = \"SELECT * FROM users WHERE email = '\" + email + \"'\"",
         "Use a prepared statement with email as a bound parameter",
         ["Escape email twice", "Block emails containing quotes",
          "Add LIMIT 1 as the injection fix"],
         "Concatenation enables injection.", "Bind, don't build."),
        ("SELECT * FROM products ORDER BY \" + sort_column_from_request",
         "Allowlist sort columns/directions; never interpolate raw request input",
         ["Bind sort_column as a ? parameter",
          "Quote the column name with single quotes",
          "Remove ORDER BY entirely as the only option"],
         "Identifier injection.", "Allowlist identifiers."),
        ("GRANT ALL PRIVILEGES ON *.* TO 'app'@'%'",
         "Grant only needed privileges on the app's database/tables, from expected hosts",
         ["Add WITH GRANT OPTION", "Use root instead",
          "Grant ALL on the app DB only as least privilege"],
         "Wildly excessive privileges.", "Least privilege."),
        ("SELECT id, name, password_hash FROM users; -- for the public profile API",
         "Drop password_hash (and prefer explicit safe columns) from API output",
         ["Hash it again in SQL", "Rename the column",
          "Add DISTINCT"],
         "Secret leakage.", "Never expose hashes."),
        ("WHERE name LIKE '%\" + term + \"%'  -- term may contain % and _",
         "Bind the pattern as a parameter and escape %/_/escape-char in term with ESCAPE",
         ["Block all searches with %", "Use = instead of LIKE always",
          "Concatenate but uppercase term"],
         "Wildcard injection plus SQL injection.", "Escape pattern metachars."),
        ("INSERT INTO users (email, password) VALUES (?, ?)  -- password is plaintext from the form",
         "Hash with bcrypt/argon2 (salted, slow) before storing; never store plaintext",
         ["Encrypt with a key stored beside it",
          "MD5 the password", "Base64-encode it"],
         "Plaintext password storage.", "Salted slow hash."),
        ("SELECT * FROM orders WHERE tenant_id = \" + tenant_from_request_body",
         "Take tenant_id from the authenticated session and bind it as a parameter; enforce with RLS where available",
         ["Trust the client value but quote it",
          "Filter tenants in the frontend",
          "Add ORDER BY tenant_id"],
         "Client-controlled tenant scoping leaks data.",
         "Server-side tenant scope."),
        ("cursor.execute(\"SELECT * FROM t WHERE id = %s\", (user_id,))",
         "Nothing is wrong; this is proper parameter binding (driver placeholder style)",
         ["%s formatting is string interpolation here",
          "Parameters need quotes around %s",
          "execute cannot take tuples"],
         "Correct parameterized query.", "Verify before fixing."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "What is the security fix?", code, correct, wrong,
              expl, hint, df(idx, i + 5))


def lesson16(b, L):
    idx = 15
    # -- output: keyset pagination
    for i in range(9):
        rows = [(j + 1, f"post-{j + 1}", 100 - j * 10 + i) for j in range(8)]
        setup = table("posts", "id INTEGER, title TEXT, score INTEGER", rows)
        last_id = [2, 4, 0, 6][i % 4]
        query, wrongs = [
            (f"SELECT id, title FROM posts WHERE id > {last_id} "
             f"ORDER BY id LIMIT 3",
             [f"SELECT id, title FROM posts WHERE id >= {last_id} "
              f"ORDER BY id LIMIT 3",
              f"SELECT id, title FROM posts ORDER BY id LIMIT 3 "
              f"OFFSET {last_id}",
              f"SELECT id, title FROM posts WHERE id > {last_id} "
              f"ORDER BY id DESC LIMIT 3"]),
            (f"SELECT id, title, score FROM posts "
             f"WHERE (score, id) < (80, 3) ORDER BY score DESC, id DESC "
             f"LIMIT 3",
             ["SELECT id, title, score FROM posts ORDER BY score DESC, "
              "id DESC LIMIT 3 OFFSET 2",
              "SELECT id, title, score FROM posts WHERE score < 80 "
              "ORDER BY score DESC, id DESC LIMIT 3",
              "SELECT id, title, score FROM posts "
              "WHERE (score, id) > (80, 3) ORDER BY score DESC, id DESC "
              "LIMIT 3"]),
        ][i % 2]
        out_sql(b, L, "out-keyset", setup, query, wrongs,
                "Keyset (cursor) pagination seeks past the last seen key "
                "instead of counting/skipping rows, staying fast and "
                "stable as data changes.",
                "Seek past the cursor.", df(idx, i))
    # -- output: upsert ON CONFLICT
    for i in range(9):
        setup = ("CREATE TABLE counters (name TEXT PRIMARY KEY, "
                 "n INTEGER NOT NULL);\n"
                 f"INSERT INTO counters VALUES ('visits', {10 + i}), "
                 f"('signups', {3 + i});")
        script, wrongs = [
            ("INSERT INTO counters VALUES ('visits', 1) "
             "ON CONFLICT(name) DO UPDATE SET n = n + 1;",
             ["INSERT INTO counters VALUES ('visits', 1) "
              "ON CONFLICT(name) DO NOTHING;",
              "UPDATE counters SET n = 1 WHERE name = 'visits';",
              "INSERT OR REPLACE INTO counters VALUES ('visits', 1);"]),
            ("INSERT INTO counters VALUES ('downloads', 5) "
             "ON CONFLICT(name) DO UPDATE SET n = excluded.n;",
             ["INSERT INTO counters VALUES ('downloads', 5) "
              "ON CONFLICT(name) DO NOTHING;",
              "UPDATE counters SET n = 5 WHERE name = 'downloads';",
              "DELETE FROM counters WHERE name = 'downloads';"]),
            ("INSERT INTO counters VALUES ('signups', 100) "
             "ON CONFLICT(name) DO UPDATE SET n = excluded.n "
             "WHERE excluded.n > counters.n;",
             ["INSERT INTO counters VALUES ('signups', 100) "
              "ON CONFLICT(name) DO UPDATE SET n = n + excluded.n;",
              "INSERT OR IGNORE INTO counters VALUES ('signups', 100);",
              "UPDATE counters SET n = 100;"]),
        ][i % 3]
        query = "SELECT name, n FROM counters ORDER BY name"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-upsert", setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "Upsert: INSERT ... ON CONFLICT DO UPDATE atomically "
                 "inserts or updates; excluded.col refers to the proposed "
                 "row's value.",
                 "Insert or update atomically.", df(idx, i + 2),
                 text=ROW_TEXT)
    # -- output: offset vs keyset page contents
    for i in range(8):
        setup, rows = users_setup(i, 6)
        page = [1, 2, 0][i % 3]
        query, wrongs = [
            (f"SELECT id, name FROM users ORDER BY id LIMIT 2 "
             f"OFFSET {page * 2}",
             [f"SELECT id, name FROM users ORDER BY id LIMIT 2 "
              f"OFFSET {page * 2 + 2}",
              "SELECT id, name FROM users ORDER BY id DESC LIMIT 2 "
              f"OFFSET {page * 2}",
              f"SELECT id, name FROM users ORDER BY id LIMIT 3 "
              f"OFFSET {page * 2}"]),
            (f"SELECT id, name FROM users WHERE id > {page * 2} "
             f"ORDER BY id LIMIT 2",
             [f"SELECT id, name FROM users WHERE id >= {page * 2} "
              f"ORDER BY id LIMIT 2",
              "SELECT id, name FROM users ORDER BY id LIMIT 2",
              f"SELECT id, name FROM users WHERE id > {page * 2} "
              f"ORDER BY id DESC LIMIT 2"]),
        ][i % 2]
        out_sql(b, L, "out-pagination", setup, query, wrongs,
                "OFFSET pages count from the start each time; keyset pages "
                "seek from the last key. Both need a deterministic ORDER BY.",
                "Skip-count versus seek.", df(idx, i + 4))
    # -- output: locking-adjacent atomic increment / queue claim simulation
    for i in range(8):
        setup = ("CREATE TABLE jobs (id INTEGER PRIMARY KEY, "
                 "status TEXT, worker TEXT);\n"
                 f"INSERT INTO jobs VALUES (1, 'pending', NULL), "
                 f"(2, 'pending', NULL), (3, 'done', 'w{i}');")
        script, wrongs = [
            ("UPDATE jobs SET status = 'running', worker = 'w2' "
             "WHERE id = (SELECT id FROM jobs WHERE status = 'pending' "
             "ORDER BY id LIMIT 1);",
             ["UPDATE jobs SET status = 'running', worker = 'w2' "
              "WHERE status = 'pending';",
              "UPDATE jobs SET status = 'running' WHERE id = 3;",
              "DELETE FROM jobs WHERE status = 'pending';"]),
            ("UPDATE jobs SET status = 'pending', worker = NULL "
             "WHERE status = 'running';",
             ["UPDATE jobs SET status = 'done' WHERE status = 'running';",
              "DELETE FROM jobs WHERE status = 'running';",
              "UPDATE jobs SET worker = 'w9';"]),
        ][i % 2]
        query = "SELECT id, status, worker FROM jobs ORDER BY id"
        correct = fmt_rows(run_sql(setup + "\n" + script, query))
        cand = [fmt_rows(run_sql(setup + "\n" + w, query)) for w in wrongs]
        b.output(L, "out-atomic-claim",
                 setup + "\n" + script + "\n" + query + ";",
                 correct, D(correct, cand, _mutators(correct)),
                 "Claiming work with a single atomic UPDATE (subquery picks "
                 "one pending job) avoids two workers grabbing the same "
                 "job; in PostgreSQL, SELECT ... FOR UPDATE SKIP LOCKED "
                 "is the queue pattern.",
                 "One atomic claim.", df(idx, i + 1), text=ROW_TEXT)
    # -- mc facts: pagination
    b.facts(L, "mc-pagination", [
        ("OFFSET 100000 LIMIT 20 is slow because…",
         "the database must scan and discard 100000 rows to reach the page",
         ["LIMIT is slow", "OFFSET locks the table",
          "20 rows need sorting always"],
         "Skipped rows still cost work.", "Discarded rows cost time.", 2),
        ("Keyset pagination requires…",
         "a deterministic sort key (ideally unique/indexed) and remembering the last key",
         ["page numbers", "COUNT(*) first", "OFFSET"],
         "Cursor on the sort key.", "Last key is the cursor.", 3),
        ("OFFSET pagination under concurrent inserts can…",
         "repeat or skip rows between pages as the window shifts",
         ["never repeat rows", "lock inserts", "error"],
         "Shifting windows.", "Inserts shift pages.", 3),
        ("Total page count UI ('page 3 of 42') typically needs…",
         "a COUNT(*) of the filtered set, which can itself be expensive",
         ["keyset cursors", "an index on LIMIT", "DISTINCT"],
         "Counting everything costs.", "Count for totals.", 3),
        ("Sorting for pagination must be deterministic because…",
         "ties without a tiebreaker can straddle pages inconsistently",
         ["ORDER BY needs ASC", "LIMIT requires unique columns",
          "indexes sort ties by name"],
         "Add unique tiebreaker.", "Stable page boundaries.", 3),
        ("Cursor tokens exposed to clients should be…",
         "opaque (encoded/signed) rather than raw internal ids where that matters",
         ["the SQL text", "the table name",
          "always page numbers"],
         "Opaque cursors.", "Hide internals.", 3),
    ])
    # -- mc: upserts and locks
    b.facts(L, "mc-upsert-locks", [
        ("INSERT ... ON CONFLICT DO UPDATE (SQLite/PostgreSQL) is…",
         "an atomic upsert keyed on a unique index/constraint",
         ["two statements in a transaction always",
          "MySQL syntax", "a DELETE plus INSERT"],
         "Atomic insert-or-update.", "One atomic statement.", 3),
        ("excluded.column in ON CONFLICT DO UPDATE refers to…",
         "the value proposed by the INSERT that conflicted",
         ["the existing row", "a deleted row", "the index"],
         "Proposed row values.", "The would-be row.", 3),
        ("MySQL's upsert spelling is…",
         "INSERT ... ON DUPLICATE KEY UPDATE",
         ["ON CONFLICT DO UPDATE", "MERGE INTO only",
          "INSERT OR REPLACE as exact equivalent"],
         "Dialect spellings differ.", "MySQL: ON DUPLICATE KEY.", 3),
        ("SELECT ... FOR UPDATE (PostgreSQL/MySQL)…",
         "locks selected rows until transaction end for a later update",
         ["updates rows immediately", "is available in SQLite",
          "prevents all reads"],
         "Pessimistic row locking.", "Lock now, update later.", 3),
        ("SKIP LOCKED is used for…",
         "job queues: workers claim unlocked rows without waiting on each other",
         ["skipping indexes", "ignoring constraints",
          "faster COUNT"],
         "Queue claiming pattern.", "Skip locked jobs.", 3),
        ("Deadlocks are best handled by…",
         "consistent lock ordering plus automatic retry of the aborted transaction",
         ["longer transactions", "disabling isolation",
          "more indexes only"],
         "Order plus retry.", "Order locks, retry aborts.", 3),
        ("Optimistic locking uses…",
         "a version column checked in UPDATE ... WHERE version = ?",
         ["row locks held across user think time",
          "SELECT FOR UPDATE", "table locks"],
         "Version check instead of locks.", "Check the version.", 3),
        ("SQLite write concurrency model:…",
         "one writer at a time per database (WAL allows concurrent readers)",
         ["unlimited parallel writers", "row-level write locks like PostgreSQL",
          "no transactions"],
         "Single-writer design.", "One writer, many readers (WAL).", 3),
    ])
    # -- mc pick pattern
    goals = [
        ("infinite-scroll feed, newest first, stable under inserts",
         "Keyset pagination on (created_at, id) with cursor",
         ["OFFSET pages", "LIMIT without ORDER BY",
          "SELECT all and slice in the app"]),
        ("increment a counter row, creating it if missing, race-free",
         "INSERT ... ON CONFLICT DO UPDATE SET n = n + 1",
         ["SELECT then INSERT or UPDATE in app code without transaction",
          "INSERT OR REPLACE with n = 1",
          "UPDATE then check error then INSERT as separate autocommits"]),
        ("multiple workers processing a jobs table",
         "Claim with FOR UPDATE SKIP LOCKED (or atomic UPDATE ... WHERE status='pending')",
         ["SELECT pending then UPDATE later without locking",
          "Each worker takes OFFSET pages",
          "DELETE jobs before processing"]),
        ("admin grid with page numbers and total count, modest data",
         "OFFSET/LIMIT with COUNT(*) is acceptable",
         ["Keyset only, no totals possible",
          "Load all rows to the browser",
          "CURSOR without ORDER BY"]),
        ("prevent two checkouts from overselling stock",
         "Atomic UPDATE ... SET stock = stock - ? WHERE id = ? AND stock >= ?; check rowcount",
         ["SELECT stock, check in app, then UPDATE",
          "Add an index on stock",
          "Use DISTINCT"]),
        ("syncing an external catalog nightly by SKU",
         "Upsert each row ON CONFLICT(sku) DO UPDATE with new values",
         ["DELETE all then INSERT (downtime/FK breakage)",
          "INSERT and ignore errors silently for updates too",
          "UPDATE only, never insert"]),
        ("long report query blocking writers (PostgreSQL)",
         "Run it on a read replica or with appropriate isolation; MVCC readers don't block writers there",
         ["Lock the table first", "Add OFFSET",
          "Disable indexes"]),
        ("hot row counter updated by thousands of requests",
         "Consider sharded counters/aggregation or queueing; single-row updates serialize",
         ["Add more indexes on the counter",
          "Use SELECT FOR UPDATE longer",
          "Store counter as text"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-scaling", f"Best pattern for {goal}?", correct,
             wrong, f"The pattern is: {correct}.",
             "Atomicity and seek-based access scale.", df(idx, i + 3))
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("API pages get slower the deeper users scroll with OFFSET. "
         "Migration path?",
         "Switch to keyset/cursor pagination on the sort key",
         ["Bigger LIMIT", "Cache page 1 only", "Remove ORDER BY"],
         "Seek beats skip at depth.", "Cursor pagination.", 3),
        ("Two upserts race on a new SKU; one errors with unique violation "
         "despite SELECT-then-INSERT logic. Fix?",
         "Use atomic ON CONFLICT upsert instead of check-then-act",
         ["Catch and ignore all errors", "Remove the unique index",
          "Serialize the whole app"],
         "Atomic upsert closes the race.", "One atomic statement.", 3),
        ("A queue table's workers keep grabbing the same job. Cause?",
         "SELECT-then-UPDATE without locking/atomic claim",
         ["Too many workers exist", "Jobs table needs DISTINCT",
          "LIMIT is missing from SELECT alone as the fix"],
         "Claim must be atomic.", "Atomic claim.", 3),
        ("Read scaling: reports hammer the primary. Standard move?",
         "Read replica for reporting, accepting replication lag",
         ["More write indexes", "Bigger OFFSET",
          "Disable transactions"],
         "Offload reads.", "Replica for reports.", 3),
        ("A single tenant's data dwarfs others and queries slow down. "
         "Options include…",
         "partitioning/sharding by tenant or time, with indexes first",
         ["Deleting other tenants", "SELECT * with LIMIT",
          "Removing primary keys"],
         "Partition the hot dimension.", "Shard by tenant/time.", 3),
        ("Connection pool exhaustion under load: each request holds a "
         "connection during slow external calls inside a transaction. Fix?",
         "Shorten transactions; don't hold DB connections across external I/O",
         ["Raise pool to infinity", "Add indexes",
          "Use OFFSET"],
         "Hold connections briefly.", "Short transactions.", 3),
        ("Exact COUNT(*) on a huge table for a dashboard badge is slow. "
         "Pragmatic options?",
         "Approximate/cached counts, maintained counter table, or planner estimates where acceptable",
         ["COUNT with DISTINCT", "Remove WHERE",
          "Index every column"],
         "Exact counts are expensive at scale.", "Cache or approximate.", 3),
    ])
    # -- tf
    b.truths(L, "tf-scaling", [
        ("OFFSET pagination scans/discards skipped rows.", True,
         "Deep pages cost more.", "Skips cost work.", 2),
        ("Keyset pagination needs a deterministic sort key.", True,
         "Cursor must identify position.", "Unique-ish key.", 3),
        ("ON CONFLICT DO UPDATE is atomic.", True,
         "Single-statement upsert.", "Atomic upsert.", 3),
        ("Consistent lock ordering helps prevent deadlocks.", True,
         "Same order, no cycles.", "Order your locks.", 3),
        ("SELECT ... FOR UPDATE exists in SQLite.", False,
         "SQLite uses database-level write locking instead.",
         "Not in SQLite.", 3),
        ("Optimistic locking checks a version column on update.", True,
         "Conflict detected by rowcount.", "Version check.", 3),
        ("Read replicas may lag behind the primary.", True,
         "Replication is asynchronous typically.", "Lag is normal.", 3),
        ("INSERT OR REPLACE is identical to ON CONFLICT DO UPDATE.", False,
         "REPLACE deletes the conflicting row first, affecting FKs/triggers/defaults.",
         "Replace deletes first.", 3),
    ])
    # -- bug
    bugs = [
        ("SELECT * FROM posts ORDER BY created_at DESC LIMIT 20 OFFSET 100000;",
         "Use keyset pagination: WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20",
         ["Increase LIMIT", "Remove ORDER BY", "Add DISTINCT"],
         "Deep OFFSET scans and discards.", "Seek with a cursor."),
        ("SELECT * FROM posts LIMIT 20 OFFSET 40; -- no ORDER BY",
         "Add deterministic ORDER BY (with unique tiebreaker) or pages are meaningless",
         ["Quote LIMIT", "Replace OFFSET with WHERE",
          "Add GROUP BY id"],
         "Unordered pagination.", "Order first."),
        ("INSERT INTO counters VALUES ('visits', 1) ON CONFLICT DO UPDATE SET n = 1;",
         "Specify the conflict target and increment: ON CONFLICT(name) DO UPDATE SET n = n + 1",
         ["Remove ON CONFLICT", "Quote visits",
          "Replace INSERT with SELECT"],
         "Resetting instead of incrementing; target missing.",
         "Increment atomically."),
        ("-- worker: SELECT id FROM jobs WHERE status='pending' LIMIT 1; then later UPDATE jobs SET status='running' WHERE id=?",
         "Claim atomically (single UPDATE ... WHERE id = (SELECT ...) or FOR UPDATE SKIP LOCKED) to avoid double-claims",
         ["Add ORDER BY to the SELECT as the fix",
          "Use DISTINCT", "Increase LIMIT"],
         "Check-then-act race.", "Atomic claim."),
        ("UPDATE stock SET qty = qty - 1 WHERE product_id = 5; -- no qty guard",
         "Add AND qty > 0 and check affected rows to prevent negative stock",
         ["Add DISTINCT", "Quote qty", "Remove WHERE"],
         "Unguarded decrement oversells.", "Guard and check rowcount."),
        ("BEGIN; SELECT * FROM accounts WHERE id = 1; -- long user think time; UPDATE ...; COMMIT;",
         "Don't hold transactions/locks across think time; use optimistic locking or short transactions",
         ["Add an index", "Use OFFSET", "Remove COMMIT"],
         "Long transactions block others.", "Short transactions."),
        ("INSERT INTO t VALUES (1, 'x') ON CONFLICT(id) DO UPDATE SET name = excluded.name;",
         "Nothing is wrong; standard SQLite/PostgreSQL upsert",
         ["excluded is invalid", "ON CONFLICT needs WHERE",
          "Upserts require a transaction block"],
         "Valid upsert.", "Verify before fixing."),
        ("SELECT * FROM events WHERE user_id = ? ORDER BY created_at DESC LIMIT 50; -- no index, huge table",
         "Add composite index on (user_id, created_at) to seek and read in order",
         ["Add DISTINCT", "Remove LIMIT", "Quote user_id"],
         "Filter plus order needs composite index.",
         "Equality then order columns."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        setup, _ = users_setup(i)
        b.bug(L, "bug-fix",
              "What is the scaling/concurrency fix?", code, correct, wrong,
              expl, hint, df(idx, i + 5))


LESSON_BUILDERS = [lesson1, lesson2, lesson3, lesson4, lesson5, lesson6,
                   lesson7, lesson8, lesson9, lesson10, lesson11, lesson12,
                   lesson13, lesson14, lesson15, lesson16]


def build(bank, lessons):
    stage = Stage()
    for (lesson_id, _name), builder in zip(lessons, LESSON_BUILDERS):
        builder(stage, lesson_id)
    finalize(stage, bank, lessons)
