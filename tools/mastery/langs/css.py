#!/usr/bin/env python3
"""Mastery question bank: CSS.

Computed families evaluate real CSS rules in the generator: selector
matching on small DOM snippets, specificity tuples (including
:where/:is/:not/:has), cascade/layer winners, box-model and shorthand
arithmetic, em/rem chains, flex grow/shrink distribution, grid fr and
auto-fit track counts, media/container query matching, clamp()
evaluation, custom-property substitution, logical-property mapping,
and keyframe interpolation. Only well-established CSS behavior is used.
"""

from __future__ import annotations

import re

COURSE_ID = "css"
PREFIX = "css"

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
     ", with no extra rules needed"),
    (("cascade", "specificity", "order", "override", "later"),
     " unless a later rule overrides it"),
    (("layout", "width", "height", "margin", "padding", "flex", "grid",
      "position"), " at any viewport width"),
    (("paint", "render", "composite", "animation", "transition"),
     " during layout and paint"),
    (("inherit", "parent", "initial", "unset"),
     ", whatever the parent computes to"),
    (("image", "video", "media", "picture"),
     " on touch devices as well"),
]
_PAD_IMPERATIVE = [" as the only fix needed",
                   " and leave everything else unchanged",
                   " instead of changing the other rules"]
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
    if _qseed % 100 >= 50:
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


# ------------------------------------------------------------- DOM matching

class El:
    def __init__(self, tag, label, id=None, classes=(), attrs=None,
                 children=()):
        self.tag = tag
        self.label = label
        self.id = id
        self.classes = list(classes)
        self.attrs = dict(attrs or {})
        if id:
            self.attrs["id"] = id
        if classes:
            self.attrs["class"] = " ".join(classes)
        self.children = list(children)
        self.parent = None
        for child in self.children:
            child.parent = self

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

    def render(self, depth=0):
        attrs = ""
        if self.id:
            attrs += f' id="{self.id}"'
        if self.classes:
            attrs += f' class="{" ".join(self.classes)}"'
        for key, value in self.attrs.items():
            if key not in ("id", "class"):
                attrs += f' {key}="{value}"'
        pad = "  " * depth
        if not self.children:
            return f"{pad}<{self.tag}{attrs}>{self.label}</{self.tag}>"
        attrs += f' data-label="{self.label}"' 
        inner = "\n".join(c.render(depth + 1) for c in self.children)
        return (f"{pad}<{self.tag}{attrs}>\n{inner}\n{pad}</{self.tag}>")


def _split_selector(selector):
    """Split into [(combinator_to_left, compound), ...]."""
    parts, buf, depth, combinator = [], "", 0, None
    i = 0
    while i < len(selector):
        ch = selector[i]
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if depth == 0 and ch in ">+~":
            if buf.strip():
                parts.append((combinator, buf.strip()))
                buf = ""
            combinator = ch
            i += 1
            while i < len(selector) and selector[i] == " ":
                i += 1
            continue
        if depth == 0 and ch == " ":
            if buf.strip():
                parts.append((combinator, buf.strip()))
                buf = ""
                combinator = " "
            i += 1
            while i < len(selector) and selector[i] == " ":
                i += 1
            if i < len(selector) and selector[i] in ">+~":
                combinator = selector[i]
                i += 1
                while i < len(selector) and selector[i] == " ":
                    i += 1
            continue
        buf += ch
        i += 1
    if buf.strip():
        parts.append((combinator, buf.strip()))
    return parts


def _split_top(text, sep=","):
    parts, buf, depth = [], "", 0
    for ch in text:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == sep and depth == 0:
            parts.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        parts.append(buf.strip())
    return parts


def _nth_matches(expr, index):
    """index is 1-based. expr like '2n+1', 'odd', 'even', '3', '-n+2'."""
    expr = expr.replace(" ", "").lower()
    if expr == "odd":
        expr = "2n+1"
    elif expr == "even":
        expr = "2n"
    m = re.fullmatch(r"([+-]?\d*)n([+-]\d+)?", expr)
    if m:
        a_raw, b_raw = m.groups()
        a = {"": 1, "+": 1, "-": -1}.get(a_raw, None)
        if a is None:
            a = int(a_raw)
        b = int(b_raw) if b_raw else 0
        if a == 0:
            return index == b
        diff = index - b
        return diff % a == 0 and diff // a >= 0
    return index == int(expr)


def _match_compound(el, compound):
    pos = 0
    m = re.match(r"(\*|[a-zA-Z][\w-]*)", compound)
    if m:
        if m.group(1) != "*" and el.tag != m.group(1):
            return False
        pos = m.end()
    while pos < len(compound):
        ch = compound[pos]
        if ch == "#":
            m = re.match(r"#([\w-]+)", compound[pos:])
            if el.id != m.group(1):
                return False
            pos += m.end()
        elif ch == ".":
            m = re.match(r"\.([\w-]+)", compound[pos:])
            if m.group(1) not in el.classes:
                return False
            pos += m.end()
        elif ch == "[":
            end = compound.index("]", pos)
            inner = compound[pos + 1:end]
            m = re.fullmatch(
                r"([\w-]+)(?:\s*([~|^$*]?=)\s*\"?([^\"]*)\"?)?", inner)
            name, op, value = m.groups()
            actual = el.attrs.get(name)
            if actual is None:
                return False
            if op == "=" and actual != value:
                return False
            if op == "~=" and value not in actual.split():
                return False
            if op == "|=" and not (actual == value
                                   or actual.startswith(value + "-")):
                return False
            if op == "^=" and not actual.startswith(value):
                return False
            if op == "$=" and not actual.endswith(value):
                return False
            if op == "*=" and value not in actual:
                return False
            pos = end + 1
        elif ch == ":":
            m = re.match(r"::?([\w-]+)(?:\((.*)\))?", compound[pos:])
            name, arg = m.group(1), m.group(2)
            # find matching close paren for arg
            if arg is not None:
                depth, j = 0, pos + compound[pos:].index("(")
                start = j
                while j < len(compound):
                    if compound[j] == "(":
                        depth += 1
                    elif compound[j] == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                arg = compound[start + 1:j]
                pos = j + 1
            else:
                pos += m.end()
            siblings = el.parent.children if el.parent else [el]
            index = siblings.index(el) + 1
            if name == "first-child" and index != 1:
                return False
            if name == "last-child" and index != len(siblings):
                return False
            if name == "nth-child" and not _nth_matches(arg, index):
                return False
            if name == "nth-last-child" and not _nth_matches(
                    arg, len(siblings) - index + 1):
                return False
            if name == "first-of-type" and next(
                    s for s in siblings if s.tag == el.tag) is not el:
                return False
            if name == "last-of-type" and [s for s in siblings
                                             if s.tag == el.tag][-1] is not el:
                return False
            if name == "only-child" and len(siblings) != 1:
                return False
            if name == "empty" and el.children:
                return False
            if name == "root" and el.parent is not None:
                return False
            if name in ("not", "is", "where"):
                matched = any(_match_selector(el, s)
                              for s in _split_top(arg))
                if name == "not" and matched:
                    return False
                if name in ("is", "where") and not matched:
                    return False
            if name == "has":
                arg = arg.strip()
                if arg.startswith(">"):
                    scope = el.children
                    sub = arg[1:].strip()
                    if not any(_match_selector(c, sub) for c in scope):
                        return False
                elif arg.startswith("+"):
                    nxt = siblings[index] if index < len(siblings) else None
                    if nxt is None or not _match_selector(nxt, arg[1:].strip()):
                        return False
                else:
                    descendants = [d for d in el.walk() if d is not el]
                    if not any(_match_selector(d, arg) for d in descendants):
                        return False
            if name not in ("first-child", "last-child", "nth-child",
                            "nth-last-child", "first-of-type",
                            "last-of-type", "only-child", "empty", "root",
                            "not", "is", "where", "has", "hover", "focus",
                            "active", "visited", "link", "checked",
                            "disabled", "enabled", "required", "before",
                            "after", "first-line", "first-letter", "marker",
                            "placeholder", "selection"):
                raise ValueError(f"unsupported pseudo-class :{name}")
        else:
            raise ValueError(f"bad compound {compound!r} at {pos}")
    return True


def _match_selector(el, selector):
    parts = _split_selector(selector)
    return _match_parts(el, parts, len(parts) - 1)


def _match_parts(el, parts, i):
    combinator, compound = parts[i]
    if not _match_compound(el, compound):
        return False
    if i == 0:
        return True
    if combinator == ">":
        return el.parent is not None and _match_parts(el.parent, parts, i - 1)
    if combinator == " ":
        node = el.parent
        while node is not None:
            if _match_parts(node, parts, i - 1):
                return True
            node = node.parent
        return False
    siblings = el.parent.children if el.parent else [el]
    index = siblings.index(el)
    if combinator == "+":
        return index > 0 and _match_parts(siblings[index - 1], parts, i - 1)
    if combinator == "~":
        return any(_match_parts(s, parts, i - 1) for s in siblings[:index])
    raise ValueError(f"bad combinator {combinator!r}")


def match_labels(root, selector):
    return [el.label for el in root.walk()
            if _match_selector(el, selector)]


def labels_text(labels):
    return ", ".join(labels) if labels else "(no elements)"


def out_match(b, lesson, family, root, selector, wrong_selectors, expl,
              hint, diff):
    correct = labels_text(match_labels(root, selector))
    candidates = [labels_text(match_labels(root, s))
                  for s in wrong_selectors]
    code = root.render()
    leaves = [el.label for el in root.walk() if not el.children]
    fallbacks = ["(no elements)", labels_text(leaves),
                 leaves[0] if leaves else "(no elements)",
                 leaves[-1] if leaves else "(no elements)",
                 root.label,
                 labels_text(leaves[:2])]
    b.output(lesson, family, code, correct,
             D(correct, candidates, fallbacks),
             expl, hint, diff,
             text=f"Which elements does the selector '{selector}' match? "
                  "Identify elements by their text (containers by their "
                  "data-label), in document order.")


# ------------------------------------------------------------- specificity

def specificity(selector):
    """(ids, classes, types) for the selector forms used in this bank."""
    ids = classes = types = 0
    i = 0
    while i < len(selector):
        ch = selector[i]
        if ch == "#":
            ids += 1
            i += 1 + len(re.match(r"[\w-]+", selector[i + 1:]).group())
        elif ch == ".":
            classes += 1
            i += 1 + len(re.match(r"[\w-]+", selector[i + 1:]).group())
        elif ch == "[":
            classes += 1
            i = selector.index("]", i) + 1
        elif ch == ":":
            if selector.startswith("::", i):
                types += 1
                i += 2 + len(re.match(r"[\w-]+", selector[i + 2:]).group())
                if i < len(selector) and selector[i] == "(":
                    i = _skip_parens(selector, i)
                continue
            m = re.match(r":([\w-]+)", selector[i:])
            name = m.group(1)
            i += m.end()
            arg = None
            if i < len(selector) and selector[i] == "(":
                end = _skip_parens(selector, i)
                arg = selector[i + 1:end - 1]
                i = end
            if name == "where":
                pass
            elif name in ("is", "not", "has", "matches"):
                best = max(specificity(s) for s in _split_top(arg))
                ids += best[0]
                classes += best[1]
                types += best[2]
            elif name in ("nth-child", "nth-last-child", "nth-of-type",
                          "nth-last-of-type"):
                classes += 1
                if arg and " of " in arg:
                    of_part = arg.split(" of ", 1)[1]
                    best = max(specificity(s) for s in _split_top(of_part))
                    ids += best[0]
                    classes += best[1]
                    types += best[2]
            else:
                classes += 1
        elif ch == "*":
            i += 1
        elif ch.isalpha():
            types += 1
            i += len(re.match(r"[\w-]+", selector[i:]).group())
        else:
            i += 1
    return (ids, classes, types)


def _skip_parens(text, i):
    depth = 0
    while i < len(text):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return i


def spec_text(spec):
    return f"({spec[0]}, {spec[1]}, {spec[2]})"


def num_options(value, unit="px", deltas=(10, -10, 20, -20, 1, -1)):
    correct = f"{value:g}{unit}"
    candidates = [f"{value + d:g}{unit}" for d in deltas]
    return correct, D(correct, candidates)


COLORS = ["crimson", "teal", "navy", "olive", "coral", "slateblue",
          "darkorange", "seagreen", "indigo", "maroon"]


# ================================================================ LESSONS

def _card_dom(i):
    titles = ["Trail Shoes", "City Backpack", "Rain Jacket", "Desk Lamp",
              "Yoga Mat", "Water Bottle", "Headphones", "Notebook"]
    return El("article", "Card", classes=["card"], children=[
        El("h2", titles[i % len(titles)], classes=["title"]),
        El("p", "Intro", classes=["lead"]),
        El("p", "Details"),
        El("p", "Price", classes=["price"]),
        El("a", "Buy", classes=["btn"], attrs={"href": "/buy"}),
    ])


def _nav_dom(i):
    items = ["Home", "Shop", "Blog", "About", "Contact", "FAQ"]
    return El("nav", "Nav", id="main-nav", children=[
        El("ul", "Menu", classes=["menu"], children=[
            El("li", name, classes=["item"] + (["active"] if j == i % 3
                                               else []))
            for j, name in enumerate(items[:4 + i % 3])]),
    ])


# Second/third cycles of a variant family get a genuinely different
# context: different class names, colors, animation names, token names
# and text content.  Substitutions are applied consistently to code,
# correct answer, distractors and explanation, and never touch CSS
# property names or keyword values (class selectors keep their dot).
_VARY_WORDS = [
    # class selectors
    (".box", ".panel", ".tile"), (".card", ".tile", ".panel"),
    (".item", ".cell", ".entry"), (".items", ".cells", ".entries"),
    (".container", ".wrapper", ".shell"),
    (".grid", ".layout", ".board"), (".btn", ".cta", ".action"),
    (".badge", ".tag", ".pill"), (".hero", ".banner", ".cover"),
    (".header", ".masthead", ".topbar"),
    (".footer", ".colophon", ".bottombar"),
    (".sidebar", ".rail", ".aside-panel"),
    (".nav", ".menu-bar", ".navbar"), (".title", ".heading", ".headline"),
    (".lead", ".deck", ".standfirst"), (".intro", ".summary", ".overview"),
    (".price", ".cost", ".fee"), (".amount", ".total", ".sum"),
    (".active", ".current", ".selected"),
    (".hidden", ".concealed", ".invisible"),
    (".open", ".expanded", ".visible"),
    (".small", ".compact", ".mini"), (".large", ".roomy", ".wide"),
    (".dark", ".night", ".midnight"), (".light", ".day", ".bright"),
    (".primary", ".main-action", ".key-action"),
    (".secondary", ".alt-action", ".minor-action"),
    (".a", ".alpha", ".first"), (".b", ".beta", ".second"),
    (".c", ".gamma", ".third"), (".x", ".extra", ".outer"),
    (".y", ".inner", ".nested"),
    ('class="card"', 'class="tile"', 'class="panel"'),
    ('class="box"', 'class="panel"', 'class="tile"'),
    ('id="intro"', 'id="summary"', 'id="overview"'),
    ('class="lead"', 'class="deck"', 'class="standfirst"'),
    ("#intro", "#summary", "#overview"),
    # colors (keyword values swapped for other valid keywords)
    ("red", "teal", "purple"), ("blue", "navy", "maroon"),
    ("green", "olive", "seagreen"), ("white", "snow", "ivory"),
    ("black", "darkslategray", "midnightblue"),
    ("gray", "silver", "slategray"), ("grey", "silver", "slategray"),
    ("pink", "salmon", "orchid"), ("orange", "coral", "tomato"),
    ("yellow", "gold", "khaki"), ("purple", "violet", "indigo"),
    ("brown", "sienna", "peru"), ("cyan", "turquoise", "steelblue"),
    ("magenta", "orchid", "crimson"), ("lime", "chartreuse", "limegreen"),
    ("#2563eb", "#0f766e", "#b45309"), ("#1d4ed8", "#115e59", "#92400e"),
    ("#eee", "#e2e8f0", "#fef3c7"), ("#ddd", "#cbd5e1", "#fde68a"),
    ("#333", "#1e293b", "#451a03"), ("#666", "#475569", "#78350f"),
    ("#999", "#94a3b8", "#d97706"), ("#000", "#111827", "#1c1917"),
    ("#fff", "#f8fafc", "#fffbeb"), ("#f00", "#dc2626", "#ea580c"),
    ("#00f", "#1d4ed8", "#7c3aed"), ("#0f0", "#16a34a", "#65a30d"),
    # animation / token / custom property names
    ("fade", "appear", "reveal"), ("spin", "rotate", "twirl"),
    ("slide", "glide", "drift"), ("pulse", "throb", "breathe"),
    ("bounce", "hop", "spring"), ("shake", "wobble", "jiggle"),
    ("--brand", "--primary", "--accent"),
    ("--radius", "--corner", "--curve"),
    ("--angle", "--tilt", "--slope"),
    ("--pad", "--gutter", "--inset"),
    ("--space-unit", "--spacing", "--rhythm"),
    ("--font-scale", "--type-scale", "--text-scale"),
    ("--color-action", "--color-primary", "--color-accent"),
    ("--button-bg", "--cta-bg", "--action-bg"),
    ("--font-size-base", "--text-base", "--body-size"),
    ("--font-size-lg", "--text-lg", "--heading-size"),
    ("--blue-600", "--navy-600", "--maroon-600"),
    ("data-theme=\"dark\"", "data-theme=\"night\"",
     "data-theme=\"midnight\""),
    ("dark mode", "night mode", "midnight mode"),
    ("Dark", "Night", "Midnight"),
    # text content / contexts
    ("Hello World", "Welcome Everyone", "Greetings All"),
    ("Hello", "Welcome", "Greetings"), ("World", "Everyone", "All"),
    ("Alpha", "One", "First"), ("Beta", "Two", "Second"),
    ("Gamma", "Three", "Third"),
    ("Shoes", "Jackets", "Watches"), ("shoes", "jackets", "watches"),
    ("Hero", "Banner", "Cover"), ("hero", "banner", "cover"),
    ("Card", "Tile", "Panel"), ("card", "tile", "panel"),
    ("Menu", "Settings", "Profile"),
    ("Ana", "Omar", "Lena"), ("Sara", "Lena", "Maya"),
    ("image.png", "photo.png", "graphic.png"),
    ("hero.jpg", "banner.jpg", "cover.jpg"),
    ("bg.png", "backdrop.png", "texture.png"),
    ("logo.svg", "mark.svg", "emblem.svg"),
    ("Arial", "Verdana", "Georgia"),
    ("Helvetica", "Tahoma", "Palatino"),
    ("Georgia", "Palatino", "Garamond"),
    ("Verdana", "Tahoma", "Trebuchet"),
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
                # selector / token / phrase: require non-name boundary
                s = re.sub(re.escape(key) + r"(?![\w-])", val, s)
        return s

    return sub(code), sub(correct), [sub(w) for w in wrong], sub(expl)


def lesson1(b, L):
    idx = 0
    # -- output: basic selector matching
    selectors = [
        (".card p", [".card > .lead", "p.lead", ".card a"]),
        ("p.lead", ["p", ".price", ".card .title"]),
        (".card .price", [".card p", "p.lead", ".btn"]),
        ("article .btn", ["article p", ".title", "a.lead"]),
        ("h2.title", ["h2.lead", "p.title", ".card h2.title.lead"]),
        (".card > a", [".card > p", ".card a.btn.primary", "article > h2"]),
        ("p, .btn", ["p.lead, .btn", ".title, .price", "a"]),
        ("*", [".card *", "p", ".card"]),
    ]
    for i in range(9):
        sel, wrong = selectors[i % len(selectors)]
        out_match(b, L, "out-match-basic", _card_dom(i), sel, wrong,
                  f"'{sel}' matches exactly the listed elements: type "
                  f"selectors match tag names, .class matches class "
                  f"attributes, and a space means descendant.",
                  "Check tag, class, and ancestry for each element.",
                  df(idx, i))
    # -- output: combinators on nav
    selectors2 = [
        ("#main-nav li", ["#main-nav > li", ".menu > li.active", "nav .item"]),
        (".menu > li", [".menu li.active", "ul > .active", "#main-nav > ul"]),
        ("li.active", ["li.item", ".active li", "ul.active"]),
        ("ul.menu li.item", ["ul li.active", "nav > li", ".menu .active"]),
        ("#main-nav .active", ["#main-nav li", ".menu > li", "nav ul"]),
        ("li + li", ["li ~ li", "li:first-child", ".item.active + li"]),
        ("li ~ li", ["li + li", "li:last-child", ".active ~ li"]),
        ("nav ul.menu", ["nav > li", "ul li", "#main-nav .menu li"]),
    ]
    for i in range(9):
        sel, wrong = selectors2[i % len(selectors2)]
        out_match(b, L, "out-match-combinators", _nav_dom(i), sel, wrong,
                  f"'{sel}': descendant (space) matches at any depth, > "
                  f"requires a direct parent, + the immediately preceding "
                  f"sibling, ~ any preceding sibling.",
                  "Trace the relationship each combinator demands.",
                  df(idx, i + 2))
    # -- output: which color wins (simple cascade: later + specificity intro)
    for i in range(8):
        c1, c2, c3 = COLORS[i % 10], COLORS[(i + 3) % 10], COLORS[(i + 6) % 10]
        variant = i % 4
        if variant == 0:
            code = (f"p {{ color: {c1}; }}\np {{ color: {c2}; }}\n"
                    f"<!-- <p>Text</p> -->")
            correct, wrong = c2, [c1, c3, "black (default)"]
            expl = "Equal specificity: the later rule wins."
        elif variant == 1:
            code = (f".lead {{ color: {c1}; }}\np {{ color: {c2}; }}\n"
                    f"<!-- <p class=\"lead\">Text</p> -->")
            correct, wrong = c1, [c2, c3, "black (default)"]
            expl = "A class selector beats a type selector regardless of order."
        elif variant == 2:
            code = (f"#intro {{ color: {c1}; }}\n.lead {{ color: {c2}; }}\n"
                    f"p {{ color: {c3}; }}\n"
                    f"<!-- <p id=\"intro\" class=\"lead\">Text</p> -->")
            correct, wrong = c1, [c2, c3, "black (default)"]
            expl = "An ID selector beats class and type selectors."
        else:
            code = (f"p.lead {{ color: {c1}; }}\n.lead {{ color: {c2}; }}\n"
                    f"<!-- <p class=\"lead\">Text</p> -->")
            correct, wrong = c1, [c2, c3, "black (default)"]
            expl = "p.lead (type+class) is more specific than .lead alone."
        b.output(L, "out-color-winner", code, correct,
                 D(correct, wrong), expl,
                 "Compare specificity first, then source order.",
                 df(idx, i + 4),
                 text="What color is the element's text?")
    # -- output: color value equivalence
    for i in range(8):
        r, g, bl = [(255, 0, 0), (0, 128, 0), (0, 0, 255), (255, 165, 0),
                    (128, 0, 128), (0, 128, 128), (255, 192, 203),
                    (165, 42, 42)][i % 8]
        hexv = f"#{r:02x}{g:02x}{bl:02x}"
        name = ["red", "green", "blue", "orange", "purple", "teal",
                "pink", "brown"][i % 8]
        variant = i % 2
        if variant == 0:
            code = f".box {{ color: rgb({r}, {g}, {bl}); }}"
            correct = hexv
            wrong = [f"#{bl:02x}{g:02x}{r:02x}", f"#{r:02x}{bl:02x}{g:02x}",
                     name + " is not equal"]
            expl = f"rgb({r}, {g}, {bl}) in hex is {hexv} (each channel " \
                   f"as two hex digits)."
            text = "Which hex value is exactly the same color?"
        else:
            code = f".box {{ color: {hexv}; }}"
            correct = f"rgb({r}, {g}, {bl})"
            wrong = [f"rgb({bl}, {g}, {r})", f"rgb({r}, {bl}, {g})",
                     f"rgba({r}, {g}, {bl}, 0)"]
            expl = f"{hexv} decodes channel by channel to " \
                   f"rgb({r}, {g}, {bl})."
            text = "Which rgb() value is exactly the same color?"
        b.output(L, "out-color-values", code, correct,
                 D(correct, wrong, ['#000000', '#ffffff', '#808080',
                                    'rgb(0, 0, 0)', 'rgb(255, 255, 255)']),
                 expl, "Convert each channel separately.", df(idx, i + 1),
                 text=text)
    # -- mc: selector syntax table
    rows = [
        (".btn", "elements with class=\"btn\"",
         ["the <btn> element", "the element with id=\"btn\"",
          "elements with a btn attribute"]),
        ("#header", "the element with id=\"header\"",
         ["elements with class=\"header\"", "the <header> element",
          "all header cells"]),
        ("p", "all <p> elements",
         ["elements with class=\"p\"", "the first paragraph only",
          "elements containing the letter p"]),
        ("*", "every element (universal selector)",
         ["all text nodes", "only the root element",
          "elements with any class"]),
        ("div.card", "<div> elements that also have class=\"card\"",
         ["divs inside .card", ".card inside a div",
          "divs or cards"]),
        (".a.b", "elements having both classes a and b",
         ["elements with class a inside class b",
          "elements with either class", "the element with id a.b"]),
        ("h1, h2", "all <h1> and all <h2> elements",
         ["h2 inside h1", "h1 followed by h2",
          "elements with classes h1 and h2"]),
        ("a:hover", "links while the pointer hovers over them",
         ["links with class hover", "visited links",
          "links containing the word hover"]),
    ]
    for i, (sel, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-selector-syntax", f"The selector {sel} matches…",
             correct, wrong, f"{sel} matches {correct}.",
             "Recall each selector form.", df(idx, i))
    # -- mc: pick selector
    goals = [
        ("all links inside the footer", "footer a",
         ["footer > a only, always", "a.footer", ".footer > a.link"]),
        ("the element with id=\"sidebar\"", "#sidebar",
         [".sidebar", "sidebar", "[sidebar]"]),
        ("buttons with class primary", "button.primary",
         ["button .primary", ".button primary", "button#primary"]),
        ("list items that are direct children of ul.menu", "ul.menu > li",
         ["ul.menu li", "ul > .menu li", "li.menu"]),
        ("headings h1 through h3 in one rule", "h1, h2, h3",
         ["h1 h2 h3", "h1 + h2 + h3", "h1-h3"]),
        ("inputs of type email", "input[type=\"email\"]",
         ["input.email", "input#email", "input type email"]),
        ("paragraphs with class lead inside articles", "article p.lead",
         ["article.lead p", "p article.lead", ".lead article p"]),
        ("every element on the page", "*",
         ["body * only counts as every element including html",
          "html", ":all"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-selector", f"Which selector matches {goal}?",
             correct, wrong, f"The selector is {correct}.",
             "Combine type/class/id with combinators.", df(idx, i + 3))
    # -- mc facts: color
    b.facts(L, "mc-color-facts", [
        ("color sets…", "the foreground (text) color of an element",
         ["the background color", "the border color only",
          "the link underline color only"],
         "color is inherited text/foreground color.",
         "Foreground, not background.", 1),
        ("#f00 is shorthand for…", "#ff0000 (pure red)",
         ["#f0f0f0", "#0f0000", "a transparent red"],
         "Three-digit hex doubles each digit.", "Double each digit.", 1),
        ("rgba(0, 0, 0, 0.5) is…",
         "black at 50% opacity",
         ["gray #808080 exactly in all contexts",
          "black with 50px blur", "invalid syntax"],
         "The alpha channel controls opacity.", "Alpha means opacity.", 1),
        ("hsl(0, 100%, 50%) is…", "pure red",
         ["pure green", "white", "black"],
         "Hue 0 is red; full saturation, mid lightness.",
         "Hue wheel starts at red.", 2),
        ("currentColor means…",
         "the element's current value of the color property",
         ["the browser's default color", "transparent",
          "the parent's background"],
         "Useful for borders/icons matching text.", "Matches the text color.", 2),
        ("transparent as a color value is…",
         "fully transparent black (rgba(0,0,0,0))",
         ["white", "the page background color", "an error"],
         "Alpha zero.", "See-through.", 1),
        ("Which is a valid modern color syntax?",
         "rgb(255 0 0 / 50%)",
         ["rgb(255,0,0,50%)", "color: #ff0000ff00",
          "rgb[255,0,0]"],
         "Space-separated channels with slash alpha.",
         "Spaces and slash.", 2),
        ("Named color rebeccapurple is…",
         "a standard CSS named color (#663399)",
         ["invalid", "a Sass variable", "only in SVG"],
         "It is in the CSS named-color list.", "Standard named color.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Styling every paragraph on a site: best selector?",
         "p", [".p", "#p", "p.lead"],
         "Type selector matches all paragraphs.", "Tag name selector.", 1),
        ("One special banner needs unique styling. Prefer…",
         "a class like .banner (ids are overly specific and single-use)",
         ["an id for maximum power", "inline style always",
          "* selector"],
         "Classes are reusable and keep specificity low.",
         "Class over id for styling.", 2),
        ("A rule .card p colors text, but a nested .card inside .card also "
         "matches. To target only direct paragraphs use…",
         ".card > p", [".card p", ".card + p", "p.card"],
         "Child combinator limits depth.", "Direct children only.", 2),
        ("Link color must change on hover. Use…",
         "a:hover { color: ... }",
         ["a.hover { color: ... }", "a > hover { }",
          "hover:a { }"],
         "Pseudo-class with colon.", "Colon for pseudo-class.", 1),
        ("Two classes on one element class=\"btn primary\": selector for "
         "primary buttons is…",
         ".btn.primary", [".btn .primary", ".btn, .primary",
                          "#btn.primary"],
         "Chained classes require both.", "Both classes, no space.", 2),
        ("A selector list h1, h2 { } applies the rule to…",
         "both heading levels",
         ["h2 inside h1 only", "the first match only",
          "elements with both tags"],
         "Comma means union.", "Comma is OR.", 1),
        ("Why avoid * { margin: 0 } debates aside, * matches…",
         "every element, including html and body",
         ["only elements with classes", "text nodes",
          "the root only"],
         "Universal selector.", "Everything.", 1),
    ])
    # -- tf
    b.truths(L, "tf-selectors", [
        (".btn matches elements whose class list contains btn.", True,
         "Class selector semantics.", "Dot means class.", 1),
        ("#main and .main mean the same thing.", False,
         "# is id, . is class.", "Hash versus dot.", 1),
        ("A space in a selector means descendant.", True,
         "Descendant combinator.", "Space = inside.", 1),
        ("div.card requires the element to be a div with class card.", True,
         "Compound selector: both conditions.", "Both must hold.", 1),
        ("color is inherited by child elements by default.", True,
         "color inherits unless overridden.", "Text color inherits.", 2),
        ("#fff and #ffffff are the same color.", True,
         "Short hex doubles digits.", "Doubled digits.", 1),
        ("Selector lists with commas require elements to match all selectors.",
         False, "Comma is union (OR).", "Comma means or.", 1),
        ("An id selector beats a class selector in specificity.", True,
         "IDs outweigh classes.", "ID > class > type.", 2),
    ])
    # -- bug
    bugs = [
        (".card { color red; }", "Add the colon: color: red;",
         ["Remove the dot", "Quote red", "Add a comma"],
         "Declarations are property: value.", "Missing colon."),
        ("p { color: red }", "Nothing is wrong; the final semicolon is optional",
         ["Semicolons are always required", "p needs a dot",
          "red must be quoted"],
         "Last declaration may omit the semicolon.",
         "Verify before fixing."),
        ("#btn { color: blue; }  /* meant the class btn */",
         "Use .btn for the class; #btn targets id=\"btn\"",
         ["Quote btn", "Add a space", "Use btn#"],
         "Hash is id, dot is class.", "Wrong prefix."),
        (".card p, { color: gray; }",
         "Remove the trailing comma in the selector list",
         ["Add another selector after the comma as the only fix",
          "Quote gray", "Remove .card"],
         "Trailing comma invalidates the rule.", "Dangling comma."),
        ("p { colour: red; }",
         "The property is color (US spelling) in CSS",
         ["Quote red", "Add a dot before p", "Use colour with a colon twice"],
         "Unknown properties are ignored.", "Spelling matters."),
        (".lead { color: #12; }",
         "Hex colors need 3, 4, 6, or 8 digits, e.g. #112233 or #123",
         ["Quote #12", "Remove the hash", "Use #12px"],
         "Invalid hex length drops the declaration.",
         "Count hex digits."),
        ("a hover { color: red; }",
         "Pseudo-class needs a colon: a:hover",
         ["Add a dot: a.hover as the hover state",
          "Quote hover", "Remove a"],
         "a hover means <hover> inside <a>.", "Colon for pseudo-class."),
        (".card { color: red; background: blue } .card { color: green; }",
         "Nothing is wrong; the later .card rule wins for color",
         ["Duplicate selectors are errors", "background overrides color",
          "The first rule wins"],
         "Cascade: later equal-specificity rule wins.",
         "Later wins ties."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson2(b, L):
    idx = 1
    # -- output: background shorthand reset
    for i in range(8):
        c1, c2 = COLORS[i % 10], COLORS[(i + 4) % 10]
        variant = i % 4
        if variant == 0:
            code = (f".hero {{\n  background-color: {c1};\n"
                    f"  background: url(hero.png);\n}}")
            correct, wrong = "transparent", [c1, c2, "white"]
            expl = "The background shorthand resets background-color to " \
                   "its initial value (transparent) when no color is given."
            text = "What is the element's background-color?"
        elif variant == 1:
            code = (f".hero {{\n  background: url(hero.png) {c1};\n"
                    f"  background-color: {c2};\n}}")
            correct, wrong = c2, [c1, "transparent", "white"]
            expl = "Later declarations win at equal specificity: the " \
                   "longhand after the shorthand overrides its color."
            text = "What is the element's background-color?"
        elif variant == 2:
            code = (".box {\n  background-image: linear-gradient(red, blue);\n"
                    "  background-color: green;\n}")
            correct, wrong = ("The gradient paints over the green",
                              ["The green covers the gradient",
                               "Only green shows; image and color conflict",
                               "They blend 50/50 automatically"])
            expl = "Background color paints below background images; the " \
                   "opaque gradient covers it."
            text = "What does the user see?"
        else:
            code = (".box {\n  background: linear-gradient(red, blue), "
                    "url(pattern.png);\n}")
            correct, wrong = ("The gradient layer is on top",
                              ["The pattern layer is on top",
                               "They are side by side",
                               "Only the last layer renders"])
            expl = "In multiple backgrounds, the first layer listed is " \
                   "painted on top."
            text = "Which background layer is on top?"
        b.output(L, "out-bg-shorthand", code, correct, D(correct, wrong),
                 expl, "Shorthand resets; first layer on top.",
                 df(idx, i), text=text)
    # -- output: background-size / position reasoning
    for i in range(8):
        w, h = [(400, 200), (300, 300), (600, 200), (200, 400),
                (500, 250), (320, 320), (720, 240), (240, 480)][i % 8]
        iw, ih = [(100, 100), (200, 100), (100, 50), (50, 50),
                  (250, 100), (160, 80), (120, 60), (60, 60)][i % 8]
        variant = i % 2
        if variant == 0:
            # cover: scale = max(w/iw, h/ih)
            scale = max(w / iw, h / ih)
            rendered = f"{iw * scale:g}x{ih * scale:g}px, cropped"
            code = ".box { background-size: cover; }"
            correct = rendered
            wrong = [f"{w}x{h}px, stretched (distorted)",
                     f"{iw * min(w/iw, h/ih):g}x{ih * min(w/iw, h/ih):g}px, letterboxed",
                     f"{iw}x{ih}px, original size"]
            expl = "cover scales the image (keeping aspect ratio) until " \
                   "it covers the box, cropping the overflow."
            text = (f"The box is {w}x{h}px and the image is {iw}x{ih}px. "
                    "How is the background image sized?")
        else:
            scale = min(w / iw, h / ih)
            rendered = f"{iw * scale:g}x{ih * scale:g}px, fully visible"
            code = ".box { background-size: contain; }"
            correct = rendered
            wrong = [f"{w}x{h}px, stretched (distorted)",
                     f"{iw * max(w/iw, h/ih):g}x{ih * max(w/iw, h/ih):g}px, cropped",
                     f"{iw}x{ih}px, original size"]
            expl = "contain scales the image (keeping aspect ratio) until " \
                   "it fits entirely inside the box."
            text = (f"The box is {w}x{h}px and the image is {iw}x{ih}px. "
                    "How is the background image sized?")
        b.output(L, "out-bg-size", code, correct, D(correct, wrong), expl,
                 "Cover crops; contain letterboxes.", df(idx, i + 2),
                 text=text)
    # -- output: gradient direction / stops
    for i in range(8):
        c1, c2 = COLORS[i % 10], COLORS[(i + 5) % 10]
        variant = i % 4
        if variant == 0:
            code = f".box {{ background: linear-gradient(to right, {c1}, {c2}); }}"
            correct, wrong = (f"{c1} on the left fading to {c2} on the right",
                              [f"{c2} on the left fading to {c1} on the right",
                               f"{c1} on top fading to {c2} at the bottom",
                               f"Solid {c1}"])
            expl = "to right runs the gradient left to right; first stop " \
                   "starts at the left."
        elif variant == 1:
            code = f".box {{ background: linear-gradient({c1}, {c2}); }}"
            correct, wrong = (f"{c1} on top fading to {c2} at the bottom",
                              [f"{c1} on the left fading to {c2} on the right",
                               f"{c2} on top fading to {c1} at the bottom",
                               f"Solid {c2}"])
            expl = "The default gradient direction is to bottom."
        elif variant == 2:
            code = (f".box {{ background: linear-gradient(90deg, {c1} 0%, "
                    f"{c1} 50%, {c2} 50%, {c2} 100%); }}")
            correct, wrong = ("A hard split: left half one color, right half the other",
                              ["A smooth fade across the whole box",
                               "Vertical stripes",
                               "A radial blend"])
            expl = "Two stops at the same 50% position create a hard edge."
        else:
            code = f".box {{ background: radial-gradient(circle, {c1}, {c2}); }}"
            correct, wrong = (f"{c1} in the center fading to {c2} at the edges",
                              [f"{c2} in the center fading to {c1} at the edges",
                               f"{c1} on top fading to {c2} at the bottom",
                               "Concentric hard rings"])
            expl = "Radial gradients start at the center by default."
        b.output(L, "out-gradient", code, correct, D(correct, wrong), expl,
                 "Direction keyword plus stop order.", df(idx, i + 4),
                 text="What does the background look like?")
    # -- output: repeat / attachment / origin facts as computed choice
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".box { width: 300px; height: 100px;\n"
                    "  background-image: url(tile.png); /* 100x100 */\n"
                    "  background-repeat: repeat-x; }")
            correct, wrong = ("3 tiles across, 1 row",
                              ["3 tiles across, 3 rows", "1 tile stretched",
                               "Tiles only in the corners"])
            expl = "repeat-x tiles horizontally only: 300/100 = 3 across."
            text = "How does the background tile?"
        elif variant == 1:
            code = ".box { background-repeat: no-repeat; background-position: center; }"
            correct, wrong = ("One copy of the image, centered",
                              ["Image tiled from the center outward",
                               "Image stretched to fill",
                               "Image hidden"])
            expl = "no-repeat shows a single copy at the given position."
            text = "What renders?"
        elif variant == 2:
            code = ".hero { background-attachment: fixed; }"
            correct, wrong = ("Background stays fixed relative to the viewport while content scrolls",
                              ["Background scrolls with the element",
                               "Element becomes position: fixed",
                               "Background repeats forever"])
            expl = "background-attachment: fixed pins the background to " \
                   "the viewport (note: mobile browsers often ignore it)."
            text = "What does this do?"
        else:
            code = (".box { border: 10px solid black; padding: 20px;\n"
                    "  background-clip: padding-box; background-color: red; }")
            correct, wrong = ("Red fills content + padding, not under the border",
                              ["Red fills under the border too",
                               "Red fills only the content box",
                               "Red fills the margin area"])
            expl = "background-clip: padding-box clips painting to the " \
                   "padding box edge."
            text = "Where does the red paint?"
        b.output(L, "out-bg-repeat", code, correct, D(correct, wrong),
                 expl, "Repeat, attachment, and clip control painting.",
                 df(idx, i + 1), text=text)
    # -- mc: background properties table
    rows = [
        ("background-color", "the solid color painted below any background image",
         ["the text color", "the border color", "the page margin color"]),
        ("background-image", "one or more image/gradient layers",
         ["an <img> element", "the favicon", "a border image only"]),
        ("background-size: cover", "scale image to cover the box, cropping overflow",
         ["stretch image distorting aspect ratio",
          "tile the image", "show image at natural size"]),
        ("background-size: contain", "scale image to fit entirely inside the box",
         ["crop the image to fill", "repeat the image",
          "hide overflow text"]),
        ("background-repeat: no-repeat", "show the image once",
         ["repeat only vertically", "repeat only horizontally",
          "mirror the image"]),
        ("background-position: center", "center the background image in the area",
         ["center the element on the page", "center the text",
          "center the border"]),
        ("background-attachment: fixed", "background fixed relative to the viewport",
         ["element fixed on screen", "background never repeats",
          "background loads first"]),
        ("background-clip: text", "clip the background to the foreground text shape (with transparent text color)",
         ["clip text to the background size", "hide the text",
          "wrap text around the image"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-bg-props", f"{prop} controls…", correct, wrong,
             f"{prop}: {correct}.", "Recall each background longhand.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("a hero image filling its banner without distortion",
         "background-size: cover; background-position: center;",
         ["background-size: 100% 100%;", "background-repeat: repeat;",
          "background-size: contain; as the fill choice"]),
        ("a subtle repeating pattern",
         "background-image: url(pattern.png); background-repeat: repeat;",
         ["background-size: cover;", "background-attachment: fixed;",
          "background-clip: text;"]),
        ("a two-color fade from top to bottom",
         "background: linear-gradient(red, blue);",
         ["background: radial-gradient(red, blue);",
          "background-color: red blue;",
          "background: linear-gradient(to right, red, blue);"]),
        ("text with a gradient inside the letters",
         "background: linear-gradient(...); background-clip: text; color: transparent;",
         ["color: linear-gradient(...);",
          "background-clip: border-box; color: red;",
          "text-shadow: gradient;"]),
        ("a logo shown once, top-right, at natural size",
         "background: url(logo.png) no-repeat top right;",
         ["background: url(logo.png) repeat center;",
          "background-size: cover;",
          "background-position: bottom left;"]),
        ("fallback color while a hero image loads",
         "background-color set alongside background-image (paints below)",
         ["color set to the image color",
          "border-color as fallback",
          "opacity: 0 until loaded"]),
        ("stripes with a hard edge between colors",
         "linear-gradient with two stops at the same position",
         ["radial-gradient with blur", "background-repeat: stripe",
          "border-image stripes"]),
        ("background that does not paint under a dashed border",
         "background-clip: padding-box;",
         ["background-origin: border-box; as the clip control",
          "background-repeat: no-repeat;",
          "border: none;"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-bg", f"Best CSS for {goal}?", correct, wrong,
             f"The fitting CSS is: {correct}.",
             "Match size/repeat/position to the goal.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-bg-facts", [
        ("The background shorthand…",
         "resets all background longhands to initial values before applying given ones",
         ["only sets the image", "merges with previous longhands",
          "requires a color"],
         "Shorthand reset is a classic gotcha.", "Shorthand resets.", 2),
        ("Multiple background layers are separated by…",
         "commas, first layer on top",
         ["semicolons", "slashes", "spaces only"],
         "Comma-separated layers.", "First on top.", 1),
        ("background-color's initial value is…",
         "transparent", ["white", "black", "the parent's color"],
         "Elements start transparent.", "Transparent by default.", 1),
        ("Gradients are treated as…",
         "background images (they can layer and size like images)",
         ["colors", "borders", "filters"],
         "Gradient = image layer.", "Images, not colors.", 2),
        ("background-size: 50% auto means…",
         "width 50% of the area, height scaled to keep aspect ratio",
         ["50% opacity", "half the image cropped",
          "50px width"],
         "Percent of positioning area.", "Half width, auto height.", 2),
        ("Why set background-color under a photo?",
         "Fallback while loading / if the image fails, and for contrast",
         ["It speeds the download", "It is required syntax",
          "It tints the photo"],
         "Graceful fallback.", "Fallback color.", 1),
        ("background-origin controls…",
         "which box the background positioning area starts from",
         ["where the image file loads from", "the repeat direction",
          "the gradient angle"],
         "Positioning area origin.", "Origin box.", 2),
        ("A huge background photo on mobile mainly costs…",
         "download bandwidth and decode time; use responsive sizes",
         ["specificity", "layout shifts always",
          "nothing if cached in CSS"],
         "Performance cost of big images.", "Bandwidth and decode.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("White text over a photo is unreadable on bright areas. Robust fix?",
         "Dark overlay/gradient layer above the photo, below text, plus fallback color",
         ["Increase font size only", "text-shadow alone as guarantee",
          "Remove the photo"],
         "Overlay ensures contrast.", "Overlay for contrast.", 2),
        ("A pattern looks blurry on retina screens. Use…",
         "a 2x image with background-size set to the CSS pixel size",
         ["background-size: cover", "image-rendering: pixelated for photos",
          "larger repeat count"],
         "Serve higher resolution, size down.", "2x asset, CSS size.", 2),
        ("Hero background-position center crops faces on narrow screens. "
         "Adjust with…",
         "background-position tuned (e.g. center top) or art-directed images per breakpoint",
         ["background-repeat: repeat", "opacity",
          "background-attachment: fixed"],
         "Focal point control.", "Position the focal point.", 2),
        ("Gradient text is invisible in a browser without background-clip: "
         "text support. Guard with…",
         "@supports check and a solid color fallback",
         ["!important on color", "Removing the gradient",
          "z-index"],
         "Progressive enhancement.", "Fallback color first.", 2),
        ("A decorative background conveys information (chart). Accessibility?",
         "Use a real <img> with alt text instead of a CSS background",
         ["Add title to the div", "Backgrounds are announced by screen readers",
          "Increase contrast only"],
         "Content images belong in HTML.", "Meaningful = img element.", 2),
        ("Parallax fixed background janks on mobile. Common response?",
         "Disable fixed attachment on small screens / use transform-based effects sparingly",
         ["Bigger image", "background-size: contain",
          "More layers"],
         "Fixed attachment is expensive/ignored on mobile.",
         "Avoid fixed on mobile.", 2),
        ("Dark mode: a light pattern background glares. Handle by…",
         "swapping background via prefers-color-scheme media query",
         ["opacity: 0.5 always", "filter: invert on body as the clean solution",
          "Removing backgrounds"],
         "Scheme-aware assets.", "Media query swap.", 2),
    ])
    # -- tf
    b.truths(L, "tf-bg", [
        ("background-color paints below background images.", True,
         "Color is the bottom layer.", "Color underneath.", 1),
        ("The first background layer listed is on top.", True,
         "Layer order front to back.", "First on top.", 2),
        ("background shorthand preserves earlier longhands it doesn't mention.",
         False, "It resets them to initial values.", "Shorthand resets.", 2),
        ("cover may crop the image; contain may leave empty space.", True,
         "Cover fills, contain fits.", "Crop versus letterbox.", 1),
        ("Gradients can be layered with images.", True,
         "Gradients are image layers.", "Layer freely.", 1),
        ("background-attachment: fixed is reliable on all mobile browsers.",
         False, "Often ignored/janky on mobile.", "Mobile caveat.", 2),
        ("background-repeat defaults to repeat (both axes).", True,
         "Tiling is the default.", "Tiles by default.", 1),
        ("transparent is the initial background-color.", True,
         "Elements start see-through.", "Transparent default.", 1),
    ])
    # -- bug
    bugs = [
        (".hero { background-color: navy; background: url(hero.png); }",
         "Move background-color after the shorthand, or include navy in the shorthand",
         ["Quote navy", "Remove url()", "Add !important to url"],
         "Shorthand reset wipes the color.", "Order matters."),
        (".box { background-image: linear-gradient(to right red, blue); }",
         "Add the comma: linear-gradient(to right, red, blue)",
         ["Remove 'to right'", "Quote red", "Replace with radial-gradient"],
         "Direction and stops are comma-separated.", "Missing comma."),
        (".box { background-size: cover; } /* image stretched in the design mock, expected distortion */",
         "cover preserves aspect ratio; use background-size: 100% 100% only if distortion is truly intended",
         ["cover distorts by design", "Add background-repeat: stretch",
          "Quote cover"],
         "Cover crops, never distorts.", "Aspect ratio preserved."),
        (".logo { background: url(logo.png) no-repeat center cover; }",
         "Size needs a slash after position: center / cover",
         ["Remove center", "Quote cover", "Move cover before url"],
         "Position/size syntax uses slash.", "Slash before size."),
        (".box { background-color: #12345; }",
         "Hex needs 3/4/6/8 digits: #112345 or #123",
         ["Quote the hex", "Remove the hash", "Add px"],
         "Invalid hex length.", "Count digits."),
        (".box { background: red, url(x.png); }",
         "Color is only allowed in the final layer: background: url(x.png) red; (or separate background-color)",
         ["Swap to background: url(x.png), red; as valid",
          "Quote red", "Remove the comma"],
         "Color belongs to the last layer.", "Color last."),
        (".box { background-repeat: repeat-none; }",
         "The keyword is no-repeat",
         ["Use repeat: none", "Quote it", "Remove background- prefix"],
         "Invalid keyword drops declaration.", "Keyword spelling."),
        (".hero { background-image: url(hero.png); background-size: cover; background-color: #222; color: white; }",
         "Nothing is wrong; fallback color under a cover image with white text",
         ["background-color must come first to work",
          "cover needs repeat", "color conflicts with background"],
         "Sensible hero pattern.", "Verify before fixing."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson3(b, L):
    idx = 2
    # -- output: box model total width
    for i in range(9):
        w = 100 + i * 20
        pad = 10 + (i % 3) * 5
        border = 2 + (i % 4)
        margin = 15
        variant = i % 3
        if variant == 0:
            code = (f".box {{ width: {w}px; padding: {pad}px; "
                    f"border: {border}px solid black; }}")
            total = w + 2 * pad + 2 * border
            correct, wrong = num_options(total)
            expl = "content-box (default): total = width + left/right " \
                   "padding + left/right border."
            text = "What is the element's total rendered width (excluding margin)?"
        elif variant == 1:
            code = (f".box {{ box-sizing: border-box; width: {w}px; "
                    f"padding: {pad}px; border: {border}px solid black; }}")
            content = w - 2 * pad - 2 * border
            correct, wrong = num_options(content)
            expl = "border-box: width includes padding and border, so " \
                   "content = width - padding - border."
            text = "What is the content width inside the box?"
        else:
            code = (f".box {{ width: {w}px; padding: {pad}px; "
                    f"margin: {margin}px; border: {border}px solid black; }}")
            space = w + 2 * pad + 2 * border + 2 * margin
            correct, wrong = num_options(space)
            expl = "Space occupied including margins = content + padding " \
                   "+ border + margins on both sides."
            text = "How much horizontal space does the box occupy including margins?"
        b.output(L, "out-box-total", code, correct, wrong, expl,
                 "Add up the layers on both sides.", df(idx, i), text=text)
    # -- output: shorthand expansion
    for i in range(9):
        vals = [(10,), (10, 20), (10, 20, 30), (10, 20, 30, 40),
                (5, 15), (8, 16, 24), (0, 12), (20, 10, 5, 15),
                (12,)][i % 9]
        prop = ["margin", "padding"][i % 2]
        shown = " ".join(f"{v}px" for v in vals)
        if len(vals) == 1:
            sides = (vals[0],) * 4
        elif len(vals) == 2:
            sides = (vals[0], vals[1], vals[0], vals[1])
        elif len(vals) == 3:
            sides = (vals[0], vals[1], vals[2], vals[1])
        else:
            sides = vals
        side_name = ["top", "right", "bottom", "left"][i % 4]
        value = sides[i % 4]
        code = f".box {{ {prop}: {shown}; }}"
        correct, wrong = num_options(value, deltas=(5, -5, 10, -10))
        b.output(L, "out-shorthand", code, correct, wrong,
                 "Shorthand order is top, right, bottom, left (clockwise); "
                 "missing sides copy from the opposite side.",
                 "Clockwise from the top.", df(idx, i + 2),
                 text=f"What is the {prop}-{side_name} value?")
    # -- output: percentage padding / width
    for i in range(8):
        container = [400, 600, 800, 500][i % 4]
        pct = [10, 25, 5, 20][i % 4]
        variant = i % 2
        if variant == 0:
            code = (f"/* container width: {container}px */\n"
                    f".box {{ padding-top: {pct}%; }}")
            value = container * pct // 100
            correct, wrong = num_options(value)
            expl = "Percentage padding (even vertical) is relative to the " \
                   "containing block's width."
            text = "What is the computed padding-top?"
        else:
            code = (f"/* container width: {container}px */\n"
                    f".box {{ width: {pct}%; padding: 10px; "
                    f"box-sizing: border-box; }}")
            value = container * pct // 100 - 20
            correct, wrong = num_options(value)
            expl = "Width is the percentage of the container; border-box " \
                   "subtracts padding for the content width."
            text = "What is the content width?"
        b.output(L, "out-percent-box", code, correct, wrong, expl,
                 "Percentages resolve against container width.",
                 df(idx, i + 4), text=text)
    # -- output: margin collapsing / auto margins
    for i in range(8):
        variant = i % 4
        a, bb = 20 + i * 5, 30 + i * 5
        if variant == 0:
            code = (f".a {{ margin-bottom: {a}px; }}\n"
                    f".b {{ margin-top: {bb}px; }}\n"
                    f"<!-- .a directly above .b, both in normal flow -->")
            correct, wrong = num_options(max(a, bb))
            expl = "Adjacent vertical margins collapse to the larger one, " \
                   "not their sum."
            text = "What is the gap between .a and .b?"
        elif variant == 1:
            code = (".box { width: 200px; margin-left: auto; "
                    "margin-right: auto; }\n"
                    "/* container width: 600px */")
            correct, wrong = num_options(200)
            expl = "Auto left/right margins split leftover space equally: " \
                   "(600 - 200) / 2 = 200 each side, centering the box."
            text = "What is the computed margin-left?"
        elif variant == 2:
            code = (f".parent {{ margin-top: {a}px; }}\n"
                    f".child {{ margin-top: {bb}px; }}\n"
                    f"<!-- child is first in parent; parent has no border/padding -->")
            correct, wrong = num_options(max(a, bb))
            expl = "Parent/first-child top margins collapse through when " \
                   "nothing separates them; the larger wins."
            text = "What is the effective margin above the parent?"
        else:
            code = (f".a {{ margin-right: {a}px; }}\n"
                    f".b {{ margin-left: {bb}px; }}\n"
                    f"<!-- side-by-side inline-block boxes -->")
            correct, wrong = num_options(a + bb)
            expl = "Horizontal margins never collapse; they add."
            text = "What is the horizontal gap between .a and .b?"
        b.output(L, "out-margin-collapse", code, correct, wrong, expl,
                 "Vertical margins collapse; horizontal add.",
                 df(idx, i + 1), text=text)
    # -- mc: box model parts
    rows = [
        ("content box", "where text/images render, sized by width/height in content-box mode",
         ["the border area", "the margin area", "the padding area"]),
        ("padding", "space between content and border, inside the element",
         ["space outside the border", "the border thickness",
          "space between elements"]),
        ("border", "the edge around padding, can have width/style/color",
         ["outer spacing", "inner spacing", "the outline only"]),
        ("margin", "transparent space outside the border separating elements",
         ["space inside the border", "the background area",
          "text spacing"]),
        ("box-sizing: border-box", "width/height include padding and border",
         ["width excludes padding", "margins are included in width",
          "borders are removed"]),
        ("outline", "a line outside the border that does not affect layout",
         ["part of the box width", "the same as border",
          "inner focus ring only"]),
        ("min-width", "a floor the used width cannot go below",
         ["the preferred width", "the container width",
          "a media query"]),
        ("max-width: 100%", "caps width at the containing block's width (common for responsive images)",
         ["forces width to 100%", "caps height",
          "removes margins"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-box-parts", f"In the box model, {term} is…", correct,
             wrong, f"{term}: {correct}.", "Picture the layers.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("predictable sizing where width includes padding",
         "box-sizing: border-box;",
         ["box-sizing: content-box;", "margin: auto;",
          "padding: 0;"]),
        ("center a fixed-width block horizontally",
         "margin-left: auto; margin-right: auto; (with a width set)",
         ["text-align: center; on the block itself",
          "padding: auto;", "float: center;"]),
        ("space inside a card around its text",
         "padding", ["margin", "border-width", "outline-offset"]),
        ("space between two stacked cards",
         "margin (or gap in flex/grid)",
         ["padding on the parent only as the gap between children",
          "border-spacing outside tables", "line-height"]),
        ("an image that never overflows its container",
         "max-width: 100%; height: auto;",
         ["width: 100vw;", "min-width: 100%;",
          "overflow: hidden on the img"]),
        ("a focus ring that doesn't shift layout",
         "outline (or box-shadow) instead of border",
         ["border-width change on focus", "margin change on focus",
          "padding change on focus"]),
        ("equal padding on all sides in one declaration",
         "padding: 16px;", ["padding: 16px 16px 16px 16px 16px;",
                           "padding-all: 16px;", "padding: 16;"]),
        ("prevent a sidebar from shrinking below 240px",
         "min-width: 240px;", ["max-width: 240px;", "width: 240;",
                               "flex-shrink: 240;"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-box", f"Best CSS for {goal}?", correct, wrong,
             f"The fitting CSS is: {correct}.",
             "Inside space is padding; outside is margin.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-box-facts", [
        ("Default box-sizing is…",
         "content-box: width applies to content only",
         ["border-box", "padding-box", "margin-box"],
         "The historical default.", "Content-box default.", 1),
        ("Why do many resets set * { box-sizing: border-box }?",
         "Widths become predictable: padding/border no longer add to declared width",
         ["It removes margins", "It speeds rendering",
          "It centers everything"],
         "Predictable sizing.", "Width means total width.", 2),
        ("Vertical margins between siblings…",
         "collapse to the larger margin",
         ["add together", "cancel out", "become padding"],
         "Margin collapsing.", "Larger wins.", 2),
        ("Margins of flex/grid items…",
         "do not collapse",
         ["collapse like blocks", "become gap",
          "are ignored"],
         "No collapsing in flex/grid formatting contexts.",
         "No collapse in flex/grid.", 2),
        ("Percentage margin-top is relative to…",
         "the containing block's width",
         ["its height", "the element's height",
          "the viewport height"],
         "All margin/padding percentages use width.",
         "Width, even vertically.", 2),
        ("width: auto on a block element means…",
         "fill the containing block width minus margins/padding/border",
         ["shrink to content", "100vw", "zero width"],
         "Blocks fill available width.", "Fill the container.", 2),
        ("height: 100% requires…",
         "the parent to have a definite height, else it behaves like auto",
         ["nothing; always works", "position: absolute",
          "box-sizing: border-box"],
         "Percentage heights need definite parent height.",
         "Parent height must be definite.", 2),
        ("Negative margins…",
         "are allowed and pull elements closer/overlapping",
         ["are invalid", "become padding", "only work horizontally"],
         "Negative margins are legal.", "Pull, don't push.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A 300px card with 20px padding overflows its 300px column. Fix?",
         "box-sizing: border-box so padding fits inside the 300px",
         ["Reduce font size", "Add margin: auto",
          "overflow: visible"],
         "Border-box includes padding.", "Include padding in width.", 2),
        ("Gap between heading and paragraph is smaller than both margins "
         "suggest. Because…",
         "vertical margins collapsed to the larger value",
         ["padding absorbed it", "line-height shrank",
          "borders overlapped"],
         "Margin collapsing.", "Larger margin wins.", 2),
        ("A button's background extends into its padding but not margin. "
         "Because…",
         "background paints content+padding+border area, margin is transparent",
         ["margin has its own background", "padding is outside the element",
          "borders clip backgrounds always"],
         "Margin never paints.", "Margin is transparent.", 1),
        ("Centering with margin: auto fails on an inline element because…",
         "auto margins compute to 0 for inline boxes; make it block or use text-align on parent",
         ["auto needs !important", "width must be 100%",
          "padding blocks it"],
         "Inline boxes ignore auto margins.", "Block-level needed.", 2),
        ("An aspect-ratio box trick uses padding-top: 56.25% because…",
         "percentage padding is relative to width, giving 16:9 (9/16)",
         ["padding-top % uses height", "56.25 is a magic constant",
          "it sets height directly"],
         "Width-relative padding creates ratio.", "9/16 of width.", 2),
        ("Two 50% columns with padding wrap to two lines. Classic fix?",
         "border-box sizing so padding is inside the 50%",
         ["float: none", "margin: 0 on body only",
          "width: 49% hacks as the principled fix"],
         "Padding added beyond 50% in content-box.", "Border-box columns.", 2),
        ("A child's margin-top pushes the parent down unexpectedly. Cause?",
         "Margin collapsing through the parent's top edge (no border/padding)",
         ["z-index", "float clearing", "line-height"],
         "Parent-child collapse.", "Margins collapse through.", 2),
    ])
    # -- tf
    b.truths(L, "tf-box", [
        ("Padding is inside the border; margin is outside.", True,
         "Layer order: content, padding, border, margin.",
         "Inside versus outside.", 1),
        ("border-box width includes margin.", False,
         "It includes padding and border, not margin.",
         "Margin stays outside.", 2),
        ("Horizontal margins collapse like vertical ones.", False,
         "Only vertical margins collapse.", "Vertical only.", 2),
        ("background-color covers the padding area.", True,
         "Painting extends to the border box by default.",
         "Padding paints.", 1),
        ("width: 100% plus padding overflows in content-box mode.", True,
         "Padding adds beyond 100%.", "Overflow classic.", 2),
        ("outline takes up layout space.", False,
         "Outlines paint without affecting layout.",
         "No layout impact.", 2),
        ("margin: 10px 20px means 10px vertical, 20px horizontal.", True,
         "Two-value shorthand.", "Vertical, horizontal.", 1),
        ("min-width can override a smaller width.", True,
         "Used width is clamped by min/max.", "Clamped width.", 2),
    ])
    # -- bug
    bugs = [
        (".box { width: 200; padding: 10px; }",
         "Non-zero lengths need units: width: 200px",
         ["Quote 200", "Remove padding", "Use width: 200%"],
         "Unitless non-zero lengths are invalid.", "Missing unit."),
        (".box { padding: 10px 20px 30px 40px 50px; }",
         "Shorthand takes at most 4 values",
         ["Add commas", "Quote values", "Use padding-all"],
         "Five values invalid.", "Too many values."),
        (".box { margin: auto; width: 200px; } /* inline span, expected centering */",
         "Make it display: block (auto margins don't center inline boxes)",
         ["Add !important", "Set padding: auto",
          "Use float: center"],
         "Inline auto margins are 0.", "Block needed."),
        (".card { width: 100%; padding: 24px; } /* overflows parent */",
         "Add box-sizing: border-box",
         ["Set margin: -24px as the principled fix",
          "Remove padding", "width: 90% guess"],
         "Content-box adds padding beyond 100%.", "Border-box fix."),
        (".box { border: 1px red; } /* no border appears */",
         "Border style defaults to none; add solid: border: 1px solid red",
         ["Quote red", "Add margin", "Use outline instead as the same thing"],
         "Style none hides the border.", "Missing style."),
        (".box { padding-left: -10px; }",
         "Padding cannot be negative; use margin or restructure",
         ["Quote -10px", "Add !important", "Use padding-left: 0 - 10px"],
         "Negative padding is invalid.", "No negative padding."),
        (".box { margin: 0 auto; max-width: 800px; }",
         "Nothing is wrong; classic centered container",
         ["auto margins need width, max-width doesn't count",
          "margin shorthand invalid", "max-width needs height"],
         "With max-width constraining, auto margins center.",
         "Verify before fixing."),
        (".a { margin-bottom: 40px; } .b { margin-top: 40px; } /* expected 80px gap */",
         "Margins collapse to 40px; use padding/gap or a single margin for 80px",
         ["Add borders to both as the gap fix",
          "Set margin-collapse: none (not a real property)",
          "Quote the values"],
         "Collapsing halves the expected gap.", "Collapse, not sum."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson4(b, L):
    idx = 3
    # -- output: em/rem chains
    for i in range(9):
        root = [16, 10, 20, 18, 14, 12, 22, 15, 24][i % 9]
        variant = i % 3
        if variant == 0:
            parent_em = [1.5, 2, 1.25][i % 3]
            child_em = [0.5, 0.8, 2][i % 3]
            value = root * parent_em * child_em
            code = (f"html {{ font-size: {root}px; }}\n"
                    f".parent {{ font-size: {parent_em}em; }}\n"
                    f".child {{ font-size: {child_em}em; }}")
            correct, wrong = num_options(value, deltas=(2, -2, 4, -4))
            expl = "em in font-size is relative to the parent's font-size, " \
                   "so nested ems multiply."
            text = "What is .child's computed font-size?"
        elif variant == 1:
            rem = [1.5, 2.5, 0.875][i % 3]
            value = root * rem
            code = (f"html {{ font-size: {root}px; }}\n"
                    f".parent {{ font-size: 32px; }}\n"
                    f".child {{ font-size: {rem}rem; }}")
            correct, wrong = num_options(value, deltas=(2, -2, 4, -4))
            expl = "rem is relative to the root (html) font-size only, " \
                   "ignoring the parent."
            text = "What is .child's computed font-size?"
        else:
            pct = [150, 75, 200][i % 3]
            value = root * pct / 100
            code = f".child {{ font-size: {pct}%; }}"
            correct, wrong = num_options(value, deltas=(2, -2, 4, -4))
            expl = "Percentage font-size is relative to the parent's " \
                   "font-size."
            text = (f"The parent font-size is {root}px. What is .child's "
                    "computed font-size?")
        b.output(L, "out-em-rem", code, correct, wrong, expl,
                 "em compounds; rem anchors to root.", df(idx, i),
                 text=text)
    # -- output: line-height computation
    for i in range(8):
        size = [16, 20, 14, 24, 18, 15, 22, 13][i % 8]
        variant = i % 2
        if variant == 0:
            lh = [1.5, 1.25, 2, 1.4, 1.6, 1.3, 1.8, 1.45][i % 8]
            value = size * lh
            code = (f"p {{ font-size: {size}px; line-height: {lh}; }}")
            correct, wrong = num_options(value, deltas=(2, -2, 4, -4))
            expl = "Unitless line-height multiplies the font-size."
            text = "What is the computed line-height?"
        else:
            code = (f"p {{ font-size: {size}px; line-height: 1.5; }}\n"
                    f"span {{ font-size: {size * 2}px; }} "
                    f"/* span inside p */")
            correct, wrong = num_options(size * 1.5, deltas=(4, -4, 8, -8))
            expl = "p's line-height is 1.5 x its own font-size. (The " \
                   "unitless factor also inherits to the span, where it " \
                   "would multiply the span's larger font-size.)"
            text = "What is p's computed line-height?"
        b.output(L, "out-line-height", code, correct, wrong, expl,
                 "Unitless line-height is a multiplier.", df(idx, i + 2),
                 text=text)
    # -- output: font shorthand parsing
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = f"h1 {{ font: italic bold {20 + i * 2}px/1.2 Georgia, serif; }}"
            correct, wrong = ("italic, bold, 24px size, 1.2 line-height, Georgia",
                              ["bold italic swapped meaning",
                               "24px line-height, 1.2 size",
                               "Georgia is the size"])
            expl = "font shorthand: style weight size/line-height family."
            text = "What does this shorthand set?"
        elif variant == 1:
            code = f"p {{ font: {14 + i}px Arial, sans-serif; }}"
            correct, wrong = (f"{14 + i}px Arial, falling back to generic sans-serif",
                              ["16px line-height",
                               "Arial at weight 16",
                               "Invalid: weight required"])
            expl = "font requires size and family; weight/style default " \
                   "to normal (and reset previous values)."
            text = "What does this shorthand set?"
        elif variant == 2:
            code = ("p { font-weight: bold; font-style: italic; }\n"
                    f"p {{ font: {16 + i}px serif; }}")
            correct, wrong = (f"Normal weight and style, {16 + i}px serif (shorthand resets)",
                              [f"Still bold italic {16 + i}px serif",
                               "Bold only", "Italic only"])
            expl = "The font shorthand resets omitted longhands to normal."
            text = "What is p's final font styling?"
        else:
            code = "p { font-family: 'Helvetica Neue', Arial, sans-serif; }"
            correct, wrong = ("Helvetica Neue if available, else Arial, else generic sans-serif",
                              ["All three fonts mixed per letter",
                               "Only sans-serif is used",
                               "Invalid without quotes on Arial"])
            expl = "Font stacks try each family in order."
            text = "How is the font chosen?"
        b.output(L, "out-font-shorthand", code, correct, D(correct, wrong),
                 expl, "Shorthand order and resets.", df(idx, i + 4),
                 text=text)
    # -- output: text properties effect
    for i in range(8):
        variant = i % 4
        if variant == 0:
            heading = ["Hello World", "Welcome Everyone"][i // 4]
            code = (f"<h1>{heading}</h1>\n"
                    "h1 { text-transform: uppercase; }")
            correct, wrong = (f"{heading.upper()} displayed; underlying text unchanged",
                              ["Text content rewritten in the DOM",
                               heading.lower(),
                               f"{heading} in small caps font"])
            expl = "text-transform affects rendering, not the document text " \
                   "(screen readers may vary)."
            text = "What renders?"
        elif variant == 1:
            code = f"p {{ letter-spacing: {1 + i}px; }} /* text: AB */"
            correct, wrong = (f"Extra {1 + i}px after each character including the last",
                              [f"{1 + i}px only between A and B",
                               "Font size grows by 2px",
                               "Word spacing increases"])
            expl = "letter-spacing adds after every character."
            text = "What spacing results?"
        elif variant == 2:
            code = (f".{['article-text', 'story-body'][i // 4]} "
                    "{ text-align: justify; }")
            correct, wrong = ("Lines stretch to align both edges, last line left-aligned",
                              ["All lines centered",
                               "Text aligns to the right",
                               "Words get equal spacing including last line"])
            expl = "Justified text aligns both edges except the last line."
            text = "How does the paragraph align?"
        else:
            code = (f".{['card-title', 'menu-label'][i // 4]} "
                    "{ white-space: nowrap; overflow: hidden; "
                    "text-overflow: ellipsis; }")
            correct, wrong = ("Single line, overflow clipped with an ellipsis",
                              ["Text wraps with ellipsis on each line",
                               "Text shrinks to fit",
                               "Scrollbar appears"])
            expl = "The ellipsis trio: nowrap + hidden overflow + " \
                   "text-overflow: ellipsis."
            text = "What happens to long text?"
        b.output(L, "out-text-props", code, correct, D(correct, wrong),
                 expl, "Text property semantics.", df(idx, i + 1),
                 text=text)
    # -- mc: typography properties
    rows = [
        ("font-size", "size of the text (em/rem/%/px...)",
         ["line spacing", "letter spacing", "font weight"]),
        ("font-weight", "boldness (100-900, normal=400, bold=700)",
         ["font size", "text width", "stroke thickness of borders"]),
        ("line-height", "height of each line box; unitless = multiplier",
         ["paragraph spacing", "font size", "underline offset"]),
        ("letter-spacing", "extra space after each character",
         ["space between words only", "line spacing",
          "indent of first line"]),
        ("word-spacing", "extra space between words",
         ["space between letters", "line height", "tab size"]),
        ("text-align", "horizontal alignment of inline content in a block",
         ["vertical alignment", "element position",
          "flex alignment"]),
        ("text-decoration", "underline/overline/line-through lines",
         ["text color", "text shadow", "font style"]),
        ("font-style: italic", "italic (or oblique) letterforms",
         ["bold text", "underlined text", "small caps"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-type-props", f"{prop} controls…", correct, wrong,
             f"{prop}: {correct}.", "Recall typography longhands.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("readable body text line spacing",
         "line-height: 1.5 (unitless)",
         ["line-height: 1.5px", "letter-spacing: 1.5",
          "font-size: 1.5"]),
        ("sizes that scale with user root font settings",
         "rem units",
         ["px units everywhere", "pt units", "vw only"]),
        ("a font stack with fallbacks",
         "font-family: Inter, Arial, sans-serif;",
         ["font-family: Inter Arial sans-serif;",
          "font: Inter, Arial;", "font-family: 'Inter, Arial';"]),
        ("bold headings without a separate font file weight",
         "font-weight: 700 (browser synthesizes if the family lacks it)",
         ["font-style: bold", "text-decoration: bold",
          "font-size: bold"]),
        ("truncating a long title with …",
         "white-space: nowrap; overflow: hidden; text-overflow: ellipsis;",
         ["text-overflow: ellipsis; alone",
          "overflow: scroll;", "word-break: break-all;"]),
        ("small caps effect",
         "font-variant: small-caps;",
         ["text-transform: small-caps;", "font-style: small-caps;",
          "font-weight: small-caps;"]),
        ("preventing awkward single-word last lines (where supported)",
         "text-wrap: balance / pretty on headings/paragraphs",
         ["text-align: justify always", "letter-spacing: -1px",
          "white-space: pre"]),
        ("tabular numbers in a data table",
         "font-variant-numeric: tabular-nums;",
         ["font-family: monospace as the only option",
          "letter-spacing: 1px", "text-align: right alone"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-type", f"Best CSS for {goal}?", correct, wrong,
             f"The fitting CSS is: {correct}.",
             "Typography property for the job.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-type-facts", [
        ("1rem equals…",
         "the root element's font-size (16px by default in most browsers)",
         ["the parent font-size", "10px always", "1% of viewport"],
         "Root-relative unit.", "Root font-size.", 1),
        ("em in padding/margin is relative to…",
         "the element's own computed font-size",
         ["the parent font-size", "the root font-size",
          "the viewport"],
         "Non-font em uses own size.", "Own font-size.", 2),
        ("Unitless line-height inherits as…",
         "the factor, recomputed per element's font-size",
         ["the computed px value", "normal always",
          "the parent's px height"],
         "Why unitless is preferred.", "Factor inherits.", 2),
        ("font-weight: bold equals numeric…",
         "700", ["600", "800", "900"],
         "normal=400, bold=700.", "Bold is 700.", 1),
        ("Variable fonts allow…",
         "continuous weight/width axes from one font file",
         ["only two weights", "no fallbacks", "animated text only"],
         "One file, many instances.", "Axes in one file.", 2),
        ("@font-face defines…",
         "a downloadable font family and its source files",
         ["a fallback stack", "text alignment",
          "a media query"],
         "Custom font loading.", "Font source definition.", 2),
        ("font-display: swap means…",
         "show fallback text immediately, swap in the webfont when loaded",
         ["hide text until font loads", "never load the font",
          "swap colors"],
         "Avoid invisible text (FOIT).", "Fallback first, swap later.", 2),
        ("ch unit is based on…",
         "the width of the '0' glyph in the element's font",
         ["character count", "viewport width", "root size"],
         "Useful for measure (line length).", "Zero-glyph width.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Nested em font-sizes keep shrinking unexpectedly. Switch inner "
         "sizes to…",
         "rem, anchored to the root",
         ["px with !important", "larger em values",
          "font-size: inherit everywhere"],
         "em compounds; rem doesn't.", "Anchor to root.", 2),
        ("Body text at 12px with line-height 1.2 feels cramped. Better "
         "default?",
         "Around 16px with line-height ~1.5 for readability",
         ["10px with 1.0", "20px with 3.0", "letter-spacing: 3px"],
         "Readable measure and leading.", "Bigger, airier text.", 1),
        ("Headings wrap leaving one word on line two. Modern help?",
         "text-wrap: balance on headings",
         ["white-space: nowrap", "text-align: justify",
          "font-size in vw only"],
         "Balanced heading lines.", "Balance the wrap.", 2),
        ("Numbers in a price column jitter in width. Use…",
         "font-variant-numeric: tabular-nums",
         ["letter-spacing adjustments per row",
          "monospace for the whole page", "text-align: center"],
         "Tabular figures align.", "Equal-width digits.", 2),
        ("Webfont causes layout shift when it swaps in. Mitigations?",
         "font-display: swap with size-adjusted fallback (size-adjust) and preload",
         ["Hide text until load", "Remove fallbacks",
          "Use images of text"],
         "Reduce swap shift.", "Adjusted fallback metrics.", 3),
        ("All-caps labels via text-transform and screen readers: note that…",
         "some screen readers may spell out transformed text; keep source text natural",
         ["transform changes the DOM text",
          "uppercase is required for labels",
          "transform breaks links"],
         "Rendering versus content.", "Source stays natural.", 3),
        ("Long URLs overflow a card. CSS help?",
         "overflow-wrap: anywhere / word-break on the container",
         ["white-space: nowrap", "text-overflow: clip only",
          "font-size: 0"],
         "Allow breaking long words.", "Break anywhere if needed.", 2),
    ])
    # -- tf
    b.truths(L, "tf-type", [
        ("rem is relative to the root font-size.", True,
         "Root-anchored.", "Root relative.", 1),
        ("em font-sizes compound when nested.", True,
         "Parent-relative multiplication.", "Compounding ems.", 2),
        ("Unitless line-height is generally preferred.", True,
         "Inherits as factor.", "Factor inheritance.", 2),
        ("font shorthand resets omitted longhands to normal.", True,
         "Shorthand reset behavior.", "Resets to normal.", 2),
        ("text-transform changes the underlying document text.", False,
         "Rendering only.", "Visual only.", 2),
        ("font-weight: 400 is normal, 700 is bold.", True,
         "Standard mapping.", "400/700.", 1),
        ("letter-spacing adds space only between characters, not after the last.",
         False, "It adds after each character including the last.",
         "After every character.", 2),
        ("Generic families like sans-serif should end a font stack.", True,
         "Ultimate fallback.", "Generic last.", 1),
    ])
    # -- bug
    bugs = [
        ("p { font-size: 16; }",
         "Add a unit: font-size: 16px (or 1rem)",
         ["Quote 16", "Use font-size: 16pt as the only fix",
          "Remove font-size"],
         "Non-zero lengths need units.", "Missing unit."),
        ("p { font-family: Helvetica Neue, Arial; }",
         "Multi-word family names should be quoted: 'Helvetica Neue'",
         ["Remove Arial", "Quote Arial only",
          "Replace comma with space"],
         "Unquoted multi-word names can misparse (though often tolerated).",
         "Quote multi-word names."),
        ("h1 { font-weight: bold; font: 32px serif; } /* expected bold serif */",
         "The shorthand reset weight to normal; put font-weight after, or include bold in shorthand",
         ["Add !important to serif", "Quote 32px",
          "Remove font-weight as the fix for bold"],
         "Shorthand reset.", "Order or include weight."),
        ("p { line-height: 1.5px; } /* cramped overlapping text */",
         "Use unitless line-height: 1.5",
         ["line-height: 150px", "Remove line-height",
          "font-size: 1.5"],
         "1.5px line height overlaps lines.", "Unitless multiplier."),
        (".title { text-overflow: ellipsis; } /* no ellipsis appears */",
         "Add white-space: nowrap and overflow: hidden",
         ["Add text-align: center", "Quote ellipsis",
          "Set font-size smaller"],
         "Ellipsis needs the trio.", "Nowrap plus hidden overflow."),
        ("p { font-style: bold; }",
         "Bold is font-weight: bold; font-style is italic/oblique/normal",
         ["Quote bold", "Use font-style: 700",
          "Remove p"],
         "Wrong property for boldness.", "Weight versus style."),
        ("body { font-family: Inter, sans-serif; line-height: 1.6; }",
         "Nothing is wrong; sensible base typography",
         ["line-height needs px", "sans-serif must be quoted",
          "font-family needs a size"],
         "Valid base styles.", "Verify before fixing."),
        (".price { font-variant-numeric: tabular-nums; } /* digits still proportional in this font */",
         "The font must support tabular figures; check font features/fallbacks",
         ["Quote tabular-nums", "Add letter-spacing",
          "Use text-align: right as the digit fix"],
         "Feature depends on font support.", "Font support matters."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson5(b, L):
    idx = 4
    # -- output: axis / alignment effect
    for i in range(9):
        variant = i % 4
        if variant == 0:
            code = (".row { display: flex; justify-content: space-between; }\n"
                    "/* 3 items, container wider than items */")
            correct, wrong = ("First item at start, last at end, equal gaps between",
                              ["Items centered with gaps at edges",
                               "Equal space around every item including edges",
                               "Items stretched to fill width"])
            expl = "space-between puts free space between items only."
            text = "How are items distributed?"
        elif variant == 1:
            code = (".col { display: flex; flex-direction: column;\n"
                    "  align-items: center; }")
            correct, wrong = ("Items centered horizontally (cross axis is horizontal in column direction)",
                              ["Items centered vertically",
                               "Items stretched full width",
                               "Items in a row, centered"])
            expl = "In column direction the main axis is vertical, so " \
                   "align-items (cross axis) centers horizontally."
            text = "How are items aligned?"
        elif variant == 2:
            code = (".row { display: flex; flex-direction: row-reverse;\n"
                    "  justify-content: flex-start; }")
            correct, wrong = ("Items laid out right to left, starting from the right",
                              ["Items left to right from the left",
                               "Items right to left starting from the left",
                               "Visual order unchanged, DOM reversed"])
            expl = "row-reverse flips the main axis; flex-start is the " \
                   "right side."
            text = "How are items laid out?"
        else:
            code = (".row { display: flex; align-items: stretch; }\n"
                    "/* items have no height set */")
            correct, wrong = ("Items stretch to the container's cross size (height)",
                              ["Items keep content height, top-aligned",
                               "Items center vertically",
                               "Items stretch along the row width"])
            expl = "stretch is the default align-items; auto-height items " \
                   "fill the line's cross size."
            text = "What height do items get?"
        # second cycle uses a different component context
        if i >= 4:
            code = code.replace(".row", ".toolbar").replace(
                ".col", ".stack")
        b.output(L, "out-flex-align", code, correct, D(correct, wrong),
                 expl, "Main axis versus cross axis.", df(idx, i),
                 text=text)
    # -- output: flex-grow distribution
    for i in range(9):
        container = [600, 900, 800, 1000][i % 4]
        basis = [100, 150, 200, 100][i % 4]
        grows = [(1, 1, 1), (1, 2, 1), (2, 1, 1), (1, 3, 0)][i % 4]
        free = container - 3 * basis
        total_grow = sum(grows)
        widths = [basis + free * g // total_grow if total_grow else basis
                  for g in grows]
        # choose numbers divisible: container/basis combos above give
        # free 300/450/200/700; grows sums 3/4/4/4 -> check divisibility
        code = (f"/* container {container}px, three items flex-basis "
                f"{basis}px */\n"
                f".a {{ flex-grow: {grows[0]}; }} "
                f".b {{ flex-grow: {grows[1]}; }} "
                f".c {{ flex-grow: {grows[2]}; }}")
        correct = f"a={widths[0]}px, b={widths[1]}px, c={widths[2]}px"
        wrong = [f"a={basis}px, b={basis}px, c={basis}px",
                 f"a={container // 3}px, b={container // 3}px, c={container // 3}px",
                 f"a={widths[2]}px, b={widths[1]}px, c={widths[0]}px"]
        b.output(L, "out-flex-grow", code, correct, D(correct, wrong),
                 f"Free space is {container} - 3x{basis} = {free}px, "
                 f"split in proportion to flex-grow factors "
                 f"{grows[0]}:{grows[1]}:{grows[2]} and added to each basis.",
                 "Split free space by grow ratio.", df(idx, i + 2),
                 text="What are the final item widths?")
    # -- output: order property
    for i in range(8):
        orders = [(0, 0, 0), (2, 1, 3), (1, -1, 0), (3, 2, 1)][i % 4]
        names = ["Alpha", "Beta", "Gamma"] if i < 4 else \
            ["Header", "Main", "Footer"]
        visual = [names[j] for j in sorted(range(3),
                                           key=lambda j: (orders[j], j))]
        code = "\n".join(
            f".{names[j].lower()} {{ order: {orders[j]}; }}"
            for j in range(3))
        correct = ", ".join(visual)
        wrong = [", ".join(names), ", ".join(reversed(names)),
                 ", ".join(sorted(names, reverse=True))]
        b.output(L, "out-flex-order", code, correct, D(correct, wrong),
                 "Items paint in ascending order value; equal values keep "
                 "DOM order. (Keyboard/screen-reader order still follows "
                 "the DOM.)",
                 "Sort by order, stable for ties.", df(idx, i + 4),
                 text=(f"DOM order is {', '.join(names)}. What is the "
                       "visual left-to-right order?"))
    # -- output: gap / wrap arithmetic
    for i in range(8):
        container = [500, 640, 420, 760][i % 4]
        item = [100, 140, 120, 160][i % 4]
        gap = [20, 20, 30, 40][i % 4]
        per_row = (container + gap) // (item + gap)
        code = (f".row {{ display: flex; flex-wrap: wrap; gap: {gap}px; "
                f"width: {container}px; }}\n"
                f".item {{ width: {item}px; flex: none; }}")
        correct, wrong = num_options(per_row, unit=" items",
                                     deltas=(1, -1, 2))
        b.output(L, "out-flex-wrap", code, correct, wrong,
                 f"Each item plus a gap takes {item + gap}px except the "
                 f"last in a row needs no trailing gap: {per_row} fit in "
                 f"{container}px.",
                 "Count items plus gaps.", df(idx, i + 1),
                 text="How many items fit on the first row?")
    # -- mc: flex properties
    rows = [
        ("justify-content", "distribution of items along the main axis",
         ["cross-axis alignment", "item sizing", "wrapping behavior"]),
        ("align-items", "alignment of items on the cross axis (per line)",
         ["main-axis distribution", "spacing between lines",
          "item order"]),
        ("flex-direction: column", "main axis vertical, items stack top to bottom",
         ["items in a row reversed", "text in columns",
          "grid columns"]),
        ("flex-wrap: wrap", "items may move to new lines when they overflow",
         ["text wraps inside items", "container wraps the page",
          "items shrink to fit one line"]),
        ("gap", "spacing between flex items (and lines)",
         ["margin outside container", "border spacing",
          "padding inside items"]),
        ("flex: 1", "flex-grow 1, flex-shrink 1, flex-basis 0% (equal shares)",
         ["width: 1px", "order: 1", "flex-basis: 1px only"]),
        ("align-self", "per-item override of align-items",
         ["container alignment", "self-centering margin",
          "z-index control"]),
        ("flex-basis", "the item's initial main size before growing/shrinking",
         ["minimum width always", "the container size",
          "the gap size"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-flex-props", f"{prop} controls…", correct, wrong,
             f"{prop}: {correct}.", "Main axis or cross axis?",
             df(idx, i))
    # -- mc pick
    goals = [
        ("a toolbar with logo left and actions right",
         "display: flex; justify-content: space-between;",
         ["display: flex; justify-content: center;",
          "float: left and float: right as the modern approach",
          "text-align: justify;"]),
        ("perfectly centering a child both ways",
         "display: flex; justify-content: center; align-items: center;",
         ["margin: auto on the parent", "text-align: center; alone",
          "position: center;"]),
        ("equal-width columns that share space",
         "children with flex: 1",
         ["children with width: 33% and margins",
          "flex-wrap: wrap alone", "justify-content: stretch"]),
        ("a sidebar that keeps 240px while content flexes",
         "sidebar flex: 0 0 240px; content flex: 1",
         ["both flex: 1", "sidebar width: 240px; flex-shrink: 1 default as guaranteed",
          "order properties"]),
        ("wrapping chips/tags with even spacing",
         "display: flex; flex-wrap: wrap; gap: 8px;",
         ["float: left with margins", "display: block; gap: 8px;",
          "justify-content: space-between; without wrap"]),
        ("vertical stack with centered items",
         "flex-direction: column; align-items: center;",
         ["flex-direction: row; justify-content: center; as vertical centering",
          "align-content: center; alone on one line",
          "text-align: center; on flex items"]),
        ("pushing the last item to the far end",
         "margin-left: auto on the last item (in a row)",
         ["order: 999 alone", "align-self: flex-end for main axis",
          "float: right inside flex"]),
        ("items aligned to the bottom of a row",
         "align-items: flex-end",
         ["justify-content: flex-end in a row",
          "vertical-align: bottom on flex items",
          "align-content: flex-end for a single line as item alignment"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-flex", f"Best flexbox CSS for {goal}?", correct,
             wrong, f"The fitting CSS is: {correct}.",
             "Main axis distribution versus cross alignment.",
             df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-flex-facts", [
        ("Default flex-direction is…",
         "row (main axis horizontal)",
         ["column", "row-reverse", "column-reverse"],
         "Row is default.", "Row default.", 1),
        ("Default align-items is…",
         "stretch (auto-sized items fill the cross axis)",
         ["center", "flex-start", "baseline"],
         "Stretch default.", "Stretch by default.", 2),
        ("flex-shrink: 0 means…",
         "the item will not shrink below its basis/content size",
         ["the item disappears", "the item grows",
          "the item wraps"],
         "No shrinking.", "Refuses to shrink.", 2),
        ("min-width: auto on flex items can cause…",
         "overflow, because items refuse to shrink below content size; min-width: 0 fixes it",
         ["centering", "wrapping", "equal widths"],
         "Classic flex overflow gotcha.", "Content minimum traps.", 3),
        ("order changes…",
         "visual order only; DOM/tab order is unchanged (accessibility concern)",
         ["DOM order", "screen reader order to match",
          "tab order to match"],
         "Visual versus source order.", "Visual only.", 2),
        ("gap in flexbox is supported…",
         "in all modern browsers (row-gap/column-gap too)",
         ["only in grid", "only with margins fallback required forever",
          "only in column direction"],
         "Flex gap is Baseline.", "Modern flex gap.", 2),
        ("align-content applies when…",
         "there are multiple flex lines (wrapped) with extra cross space",
         ["single line always", "items are centered",
          "direction is row only"],
         "Multi-line cross distribution.", "Lines, not items.", 3),
        ("flex-basis: 0 with flex-grow distributes…",
         "all container space by grow ratio (content size ignored)",
         ["space after content sizes", "nothing",
          "equal margins"],
         "Basis zero, pure ratio.", "Pure ratio shares.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A flex row overflows because a long unbroken word won't shrink. "
         "Fix?",
         "min-width: 0 on the item plus overflow-wrap on the text",
         ["flex-wrap: nowrap", "justify-content: center",
          "order: -1"],
         "Automatic minimum size trap.", "min-width: 0 unlocks shrink.", 3),
        ("Navigation links should spread across the full width evenly. Use…",
         "justify-content: space-between (or space-around/evenly)",
         ["align-items: stretch", "flex-direction: column",
          "gap: auto (not a value)"],
         "Main-axis distribution.", "Space between.", 2),
        ("Card footer buttons must stick to the card bottom. Pattern?",
         "Card as column flex; footer margin-top: auto",
         ["position: absolute footer always",
          "justify-content: flex-end on the row",
          "order: 99"],
         "Auto margin pushes to end.", "margin-top auto.", 2),
        ("Equal-height cards in a row come free with flex because…",
         "align-items: stretch makes items match the line height",
         ["flex-grow stretches heights", "gap equalizes",
          "order sorts by height"],
         "Stretch default.", "Stretch equalizes.", 2),
        ("A media object (avatar + text) with text flexing: avatar should…",
         "flex: none (no shrink), text flex: 1 with min-width: 0",
         ["flex: 1 both", "order: 2", "align-self: stretch on avatar image"],
         "Fixed media, flexible text.", "None versus one.", 2),
        ("Reordering visually with order breaks keyboard flow because…",
         "tab order follows DOM, not visual order",
         ["order disables focus", "flex removes tabindex",
          "screen readers use order"],
         "Source order is interaction order.", "DOM order rules tabs.", 3),
        ("Centering fails: justify-content: center but items stay left. "
         "Likely cause?",
         "Container isn't flex (display: flex missing) or direction is column",
         ["gap is too large", "items need order",
          "align-items overrides justify"],
         "Check display and axis.", "Axis check.", 2),
    ])
    # -- tf
    b.truths(L, "tf-flex", [
        ("justify-content works on the main axis.", True,
         "Main-axis distribution.", "Main axis.", 1),
        ("align-items works on the cross axis.", True,
         "Cross-axis alignment.", "Cross axis.", 1),
        ("In column direction, justify-content aligns vertically.", True,
         "Main axis is vertical.", "Axis flips.", 2),
        ("flex: 1 makes items equal width regardless of content (basis 0%).",
         True, "Grow 1, shrink 1, basis 0%.", "Equal shares.", 2),
        ("Margins of flex items collapse.", False,
         "No margin collapsing in flex layout.", "No collapse.", 2),
        ("order affects tab order.", False,
         "Tab order follows DOM.", "Visual only.", 2),
        ("flex-wrap: wrap allows multiple lines.", True,
         "Items wrap to new lines.", "Wrap to lines.", 1),
        ("gap adds space at the container edges too.", False,
         "Gap is only between items/lines.", "Between only.", 2),
    ])
    # -- bug
    bugs = [
        (".row { justify-content: center; align-items: center; } /* not centering */",
         "Add display: flex to the container",
         ["Add !important", "Quote center", "Set width: 100%"],
         "Flex properties need a flex container.", "Missing display flex."),
        (".item { flex: 1; } /* expected equal widths but content sizes differ */",
         "flex: 1 sets basis 0%, so widths should equalize; check for min-width: auto content overflow or margins",
         ["flex: 1 means width 1px", "Add float: left",
          "Remove flex"],
         "Basis 0 equalizes; content minimum may interfere.",
         "Check min-width auto."),
        (".row { display: flex; flex-direction: column; justify-content: center; } /* expected horizontal centering */",
         "In column direction horizontal centering is align-items: center",
         ["Add text-align: center as the flex fix",
          "Remove flex-direction", "Quote center"],
         "Axis confusion.", "Cross axis centers across."),
        (".sidebar { width: 240px; } .row { display: flex; } /* sidebar shrinks */",
         "Add flex-shrink: 0 (or flex: 0 0 240px) to the sidebar",
         ["Add order: -1", "Set gap: 0", "Quote 240px"],
         "Default flex-shrink is 1.", "Shrink default."),
        (".row { display: flex; gap: 16; }",
         "gap needs a unit: gap: 16px",
         ["Quote 16", "Use gap: 16% as the only fix",
          "Remove gap"],
         "Unitless non-zero length invalid.", "Missing unit."),
        (".item { align-self: center; justify-self: center; } /* justify-self ignored */",
         "justify-self does not apply in flexbox (it is a grid property); use margins/justify-content",
         ["Quote center", "Add display: block to item as the fix",
          "Remove align-self"],
         "Grid property in flex context.", "Wrong layout system."),
        (".row { display: flex; flex-wrap: wrap; gap: 12px; }",
         "Nothing is wrong; wrapping flex row with gaps",
         ["gap invalid in flex", "wrap needs column",
          "display flex needs direction"],
         "Valid modern flex.", "Verify before fixing."),
        (".col { display: flex; flex-direction: column; align-content: center; } /* single column not centering items */",
         "align-content needs multiple lines; use align-items: center for items",
         ["Add flex-wrap: wrap as the centering fix alone",
          "Quote center", "Remove column"],
         "align-content versus align-items.", "Lines versus items."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson6(b, L):
    idx = 5
    # -- output: fr track sizing
    for i in range(9):
        container = [600, 900, 800, 1000][i % 4]
        gap = [0, 20, 20, 40][i % 4]
        frs = [(1, 1), (1, 2), (2, 1), (1, 3)][i % 4]
        free = container - gap
        unit = free // sum(frs)
        widths = [unit * f for f in frs]
        code = (f".grid {{ display: grid; width: {container}px; "
                f"gap: {gap}px;\n"
                f"  grid-template-columns: {frs[0]}fr {frs[1]}fr; }}")
        correct = f"{widths[0]}px and {widths[1]}px"
        wrong = [f"{container // 2}px and {container // 2}px",
                 f"{widths[1]}px and {widths[0]}px",
                 f"{free // 2}px and {free // 2}px"]
        b.output(L, "out-grid-fr", code, correct, D(correct, wrong),
                 f"After the {gap}px gap, {free}px is split "
                 f"{frs[0]}:{frs[1]} by the fr units.",
                 "Subtract gaps, split by fr.", df(idx, i),
                 text="What are the two column widths?")
    # -- output: fixed + fr mix
    for i in range(8):
        container = [800, 1000, 720, 900][i % 4]
        fixed = [200, 250, 180, 300][i % 4]
        gap = 20
        rest = container - fixed - 2 * gap
        code = (f".grid {{ display: grid; width: {container}px; "
                f"gap: {gap}px;\n"
                f"  grid-template-columns: {fixed}px 1fr 1fr; }}")
        correct = f"{fixed}px, {rest // 2}px, {rest // 2}px"
        wrong = [f"{fixed}px, {container // 3}px, {container // 3}px",
                 f"{fixed}px, {rest}px, {rest}px",
                 f"{rest // 2}px, {fixed}px, {rest // 2}px"]
        b.output(L, "out-grid-mixed", code, correct, D(correct, wrong),
                 f"Fixed track and gaps take {fixed + 2 * gap}px; the "
                 f"remaining {rest}px splits equally between the 1fr tracks.",
                 "Fixed first, fr shares the rest.", df(idx, i + 2),
                 text="What are the three column widths?")
    # -- output: placement with line numbers / span
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".grid { display: grid; grid-template-columns: "
                    "repeat(4, 1fr); }\n"
                    ".item { grid-column: 2 / 4; }")
            correct, wrong = ("Starts at column line 2, spans columns 2-3 (two tracks)",
                              ["Starts at column 2, spans three tracks",
                               "Column 2, row 4", "Spans columns 2-4 (three tracks)"])
            expl = "grid-column: 2 / 4 goes from line 2 to line 4: two tracks."
        elif variant == 1:
            code = (".grid { display: grid; grid-template-columns: "
                    "repeat(3, 1fr); }\n"
                    ".item { grid-column: span 2; }")
            correct, wrong = ("Occupies two column tracks wherever it is placed",
                              ["Starts at line 2", "Spans two rows",
                               "Occupies columns 1-2 always"])
            expl = "span 2 means two tracks wide from its placement."
        elif variant == 2:
            code = (".grid { display: grid; grid-template-columns: "
                    "repeat(4, 1fr); }\n"
                    ".item { grid-column: 1 / -1; }")
            correct, wrong = ("Spans all four columns (first line to last line)",
                              ["Spans one column", "Invalid negative line",
                               "Spans columns 1 and 4 only"])
            expl = "-1 is the last grid line, so 1 / -1 spans everything."
        else:
            code = (".grid { display: grid; grid-template-areas:\n"
                    "  \"header header\"\n  \"side main\"; }\n"
                    ".item { grid-area: side; }")
            correct, wrong = ("Placed in the bottom-left area named side",
                              ["Placed in the header area",
                               "Placed bottom-right",
                               "Invalid area name"])
            expl = "Named areas map to the template strings."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-grid-placement", code, correct, D(correct, wrong),
                 expl, "Lines versus tracks.", df(idx, i + 4),
                 text="Where does .item sit?")
    # -- output: auto-fit minmax count
    for i in range(8):
        container = [1000, 800, 1200, 700][i % 4]
        minimum = [240, 200, 280, 220][i % 4]
        gap = [20, 20, 20, 20][i % 4]
        count = (container + gap) // (minimum + gap)
        code = (f".grid {{ display: grid; width: {container}px; "
                f"gap: {gap}px;\n"
                f"  grid-template-columns: repeat(auto-fit, "
                f"minmax({minimum}px, 1fr)); }}")
        correct, wrong = num_options(count, unit=" columns",
                                     deltas=(1, -1, 2))
        b.output(L, "out-grid-autofit", code, correct, wrong,
                 f"Each column needs at least {minimum}px plus gaps: "
                 f"{count} columns of >= {minimum}px fit in {container}px, "
                 f"then 1fr stretches them.",
                 "Fit minimums plus gaps.", df(idx, i + 1),
                 text="How many columns are created (with enough items)?")
    # -- mc: grid properties
    rows = [
        ("grid-template-columns", "defines column tracks (sizes/count)",
         ["item placement", "row heights only", "gap size"]),
        ("1fr", "one fraction of the leftover space in the grid container",
         ["1 pixel ratio", "100% width", "one fixed column"]),
        ("repeat(3, 1fr)", "three equal flexible columns",
         ["one column repeated visually", "three rows",
          "a 3px gap"]),
        ("grid-column: 1 / -1", "span from first to last column line (full width)",
         ["column 1 only", "invalid syntax", "last column only"]),
        ("grid-template-areas", "named regions laid out as strings",
         ["area colors", "item order only", "media queries"]),
        ("minmax(200px, 1fr)", "track at least 200px, growing with free space",
         ["exactly 200px", "at most 200px", "200px gap"]),
        ("auto-fit vs auto-fill",
         "auto-fit collapses empty tracks; auto-fill keeps them",
         ["they are identical", "auto-fill collapses empty tracks",
          "auto-fit needs fixed columns"]),
        ("place-items: center", "aligns items both axes within their cells",
         ["centers the grid on the page", "centers text only",
          "distributes tracks"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-grid-props", f"{prop} means…", correct, wrong,
             f"{prop}: {correct}.", "Tracks, lines, areas.", df(idx, i))
    # -- mc pick
    goals = [
        ("a 12-column layout system",
         "grid-template-columns: repeat(12, 1fr);",
         ["flex: 12", "columns: 12 as grid",
          "grid-template-rows: repeat(12, 1fr); for columns"]),
        ("responsive cards without media queries",
         "repeat(auto-fit, minmax(240px, 1fr))",
         ["repeat(4, 240px) fixed", "float: left; width: 25%;",
          "grid-template-columns: auto auto auto;"]),
        ("a holy-grail layout with header/sidebar/main/footer",
         "grid-template-areas with named regions",
         ["floats and clears", "absolute positioning for all regions",
          "table layout"]),
        ("a full-width banner inside a grid",
         "grid-column: 1 / -1;",
         ["width: 100vw;", "grid-column: span 1;",
          "justify-self: stretch; alone"]),
        ("sidebar 280px plus fluid content",
         "grid-template-columns: 280px 1fr;",
         ["grid-template-columns: 1fr 280px; for left sidebar",
          "flex-basis: 280px on the grid",
          "columns: 280px 1fr;"]),
        ("equal-height rows for a gallery",
         "grid-auto-rows: 1fr; (with defined container height)",
         ["align-items: stretch alone for row heights",
          "row-gap: 1fr", "height: 100% on items only"]),
        ("centering one item in its cell",
         "place-self: center;",
         ["margin: center;", "text-align: center; alone",
          "justify-content: center; on the item"]),
        ("dense packing of varied-size tiles",
         "grid-auto-flow: dense;",
         ["grid-auto-flow: column;", "flex-wrap: wrap;",
          "order: dense;"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-grid", f"Best grid CSS for {goal}?", correct,
             wrong, f"The fitting CSS is: {correct}.",
             "Tracks and placement tools.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-grid-facts", [
        ("Grid is primarily…",
         "two-dimensional layout (rows and columns together)",
         ["one-dimensional like flex", "for tables only",
          "a float replacement with no placement control"],
         "2D layout system.", "Rows and columns.", 1),
        ("Grid lines are numbered…",
         "from 1, with -1 as the last line",
         ["from 0", "by track size", "only positively"],
         "Line numbering.", "1-based lines.", 2),
        ("Implicit tracks are created when…",
         "items are placed beyond the explicit grid",
         ["gap is set", "areas are named", "fr is used"],
         "Auto-placement overflow.", "Beyond the explicit grid.", 2),
        ("grid-auto-rows controls…",
         "size of implicitly created rows",
         ["column widths", "item order", "gap rows"],
         "Implicit row sizing.", "Implicit tracks.", 2),
        ("Subgrid allows…",
         "nested grids to align tracks with the parent grid",
         ["grids inside tables", "automatic media queries",
          "infinite columns"],
         "Track alignment across nesting.", "Shared tracks.", 3),
        ("fr units distribute…",
         "free space after fixed tracks and gaps",
         ["total container space ignoring gaps",
          "content size", "viewport fractions"],
         "Leftover space shares.", "Free space only.", 2),
        ("minmax(0, 1fr) instead of 1fr prevents…",
         "content forcing the track wider than its share (min auto overflow)",
         ["columns collapsing to zero always", "gap doubling",
          "row creation"],
         "Minimum zero allows shrinking.", "Zero minimum.", 3),
        ("justify-items versus justify-content in grid:",
         "items align within cells; content distributes the tracks themselves",
         ["they are identical", "content aligns items",
          "items distribute tracks"],
         "Cells versus tracks.", "Items in cells, tracks in container.", 3),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Dashboard widgets must align in both rows and columns. Choose…",
         "CSS grid",
         ["flexbox with wraps", "floats", "inline-block"],
         "2D alignment is grid's strength.", "Two dimensions.", 2),
        ("A toolbar is one row of items with spacing. Choose…",
         "flexbox (1D) rather than grid",
         ["grid with areas", "table", "absolute positioning"],
         "1D flow is flex.", "One dimension.", 2),
        ("Cards overflow because 1fr tracks won't shrink below content. "
         "Fix?",
         "minmax(0, 1fr) columns and min-width: 0 on items",
         ["overflow: visible", "larger gap", "order changes"],
         "Automatic minimum size again.", "Zero minimum tracks.", 3),
        ("A form with labels in column 1 and fields in column 2 aligning "
         "across rows: use…",
         "grid with two columns (or subgrid for nested fieldsets)",
         ["flex rows per field with fixed label widths as the robust alignment",
          "floats", "text-align"],
         "Shared column tracks align.", "Shared tracks.", 2),
        ("Masonry-like layout in pure CSS today is…",
         "not fully supported as grid masonry everywhere; use columns/JS or accept row alignment",
         ["grid-auto-flow: masonry universally",
          "flex column wrap always equals masonry",
          "gap: masonry"],
         "Masonry support is limited.", "Limited support.", 3),
        ("Reordering grid items visually with placement raises…",
         "the same DOM/tab-order accessibility concern as flex order",
         ["no concerns", "SEO penalties automatically",
          "layout thrash"],
         "Visual versus source order.", "Tab order follows DOM.", 3),
        ("A grid area name typo makes an item…",
         "auto-place into an implicit cell (area not found)",
         ["disappear", "span everything", "error the whole grid"],
         "Unknown area falls back to auto-placement.",
         "Fallback placement.", 3),
    ])
    # -- tf
    b.truths(L, "tf-grid", [
        ("Grid handles rows and columns together.", True,
         "Two-dimensional layout.", "2D system.", 1),
        ("1fr shares leftover space after fixed tracks/gaps.", True,
         "Free-space fraction.", "Leftover shares.", 2),
        ("grid-column: 2 / 4 spans three tracks.", False,
         "Line 2 to line 4 is two tracks.", "Lines minus one.", 2),
        ("-1 refers to the last grid line.", True,
         "Negative lines count from the end.", "Last line.", 2),
        ("auto-fit collapses empty tracks.", True,
         "Unlike auto-fill.", "Collapse empty.", 3),
        ("gap works in grid and flex.", True,
         "Both support gap.", "Shared gap.", 1),
        ("Named areas must form rectangles.", True,
         "Non-rectangular areas invalidate the template.",
         "Rectangles only.", 3),
        ("Implicit tracks get sizes from grid-auto-rows/columns.", True,
         "Auto track sizing.", "Implicit sizing.", 2),
    ])
    # -- bug
    bugs = [
        (".grid { display: grid; grid-template-columns: 1fr 1fr 1fr } .item { grid-column: span 4; }",
         "Item spans beyond the 3 explicit columns, creating an implicit column; span 3 for full width",
         ["Quote span", "Remove display grid", "Add gap"],
         "Span exceeds explicit grid.", "Count the tracks."),
        (".grid { grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); } /* single column always */",
         "Add display: grid (and check container width)",
         ["Quote minmax", "Use auto-fill as the display fix",
          "Remove repeat"],
         "Template without grid display does nothing.",
         "Missing display grid."),
        (".grid { display: grid; grid-template-areas: \"a a\" \"a b\"; }",
         "Area 'a' is L-shaped, invalidating the template; areas must be rectangles",
         ["Quote areas differently", "Rename b to a as the rectangle fix",
          "Add gap"],
         "Non-rectangular named area.", "Rectangles only."),
        (".item { grid-area: sidebar; } /* template defines 'side' */",
         "Name mismatch: use grid-area: side or rename the template area",
         ["Quote sidebar", "Add display grid to item",
          "Remove grid-area"],
         "Unknown area auto-places.", "Name must match."),
        (".grid { display: grid; grid-template-columns: 200px 1fr; gap: 20; }",
         "gap needs a unit: gap: 20px",
         ["Quote 20", "Remove gap", "Use gap: 20% as the only fix"],
         "Unitless length invalid.", "Missing unit."),
        (".grid { display: grid; columns: 3; } /* expected 3 grid columns */",
         "columns is multi-column layout; use grid-template-columns: repeat(3, 1fr)",
         ["Quote 3", "Add float", "Remove display grid"],
         "Wrong property for grid tracks.", "Template columns."),
        (".grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }",
         "Nothing is wrong; classic responsive card grid",
         ["auto-fit needs media queries", "minmax invalid with fr",
          "gap invalid in grid"],
         "Valid pattern.", "Verify before fixing."),
        (".item { grid-column: 1 / span 2; grid-row: 1 / span 2; } /* overlaps another item unexpectedly */",
         "Explicit placement can overlap; check both items' line placements or let auto-placement flow",
         ["Add z-index as the placement fix alone",
          "Quote span", "Remove grid-row"],
         "Explicit placement allows overlap.", "Overlap by placement."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson7(b, L):
    idx = 6
    # -- output: media query matching
    for i in range(9):
        width = [320, 600, 768, 1024, 480, 900, 1200, 599, 601][i % 9]
        variant = i % 3
        if variant == 0:
            bp = 600
            applies = width <= bp
            code = (f"@media (max-width: {bp}px) {{\n"
                    f"  .nav {{ display: none; }}\n}}")
            correct = "Applies: .nav is hidden" if applies else \
                "Does not apply: .nav keeps its normal display"
            wrong = ["Does not apply: .nav keeps its normal display"
                     if applies else "Applies: .nav is hidden",
                     "Applies only in print",
                     "Syntax error"]
            expl = "max-width matches at or below the breakpoint (inclusive)."
        elif variant == 1:
            bp = 768
            applies = width >= bp
            code = (f"@media (min-width: {bp}px) {{\n"
                    f"  .grid {{ grid-template-columns: 1fr 1fr 1fr; }}\n}}")
            correct = "Applies: three columns" if applies else \
                "Does not apply: base layout remains"
            wrong = ["Does not apply: base layout remains" if applies
                     else "Applies: three columns",
                     "Applies only below 768px", "Syntax error"]
            expl = "min-width matches at or above the breakpoint (inclusive)."
        else:
            applies = 600 <= width <= 900
            code = (f"@media (min-width: 600px) and (max-width: 900px) {{\n"
                    f"  .sidebar {{ width: 200px; }}\n}}")
            correct = "Applies: sidebar is 200px" if applies else \
                "Does not apply: base sidebar width remains"
            wrong = ["Does not apply: base sidebar width remains" if applies
                     else "Applies: sidebar is 200px",
                     "Applies at every width", "Syntax error"]
            expl = "and requires both conditions to hold."
        b.output(L, "out-media-match", code, correct, D(correct, wrong),
                 expl, "Compare viewport to breakpoint, inclusive.",
                 df(idx, i),
                 text=f"At a viewport width of {width}px, does the media "
                      "query apply?")
    # -- output: cascade across breakpoints
    for i in range(8):
        width = [400, 700, 1000, 1300, 500, 800, 1100, 1440][i % 8]
        base, mid, large = 1, 2, 4
        cols = large if width >= 1024 else mid if width >= 640 else base
        code = (f".grid {{ grid-template-columns: repeat({base}, 1fr); }}\n"
                f"@media (min-width: 640px) {{\n"
                f"  .grid {{ grid-template-columns: repeat({mid}, 1fr); }}\n}}\n"
                f"@media (min-width: 1024px) {{\n"
                f"  .grid {{ grid-template-columns: repeat({large}, 1fr); }}\n}}")
        correct = f"{cols} column(s)"
        wrong = [f"{c} column(s)" for c in (base, mid, large) if c != cols]
        b.output(L, "out-media-cascade", code, correct, D(correct, wrong),
                 "Mobile-first min-width queries layer up; the last "
                 "matching rule in source order wins at equal specificity.",
                 "Which breakpoints match?", df(idx, i + 2),
                 text=f"At a viewport width of {width}px, how many "
                      "columns does .grid have?")
    # -- output: orientation / hover / scheme features
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("@media (orientation: portrait) {\n"
                    "  .hero { height: 60vh; }\n}")
            env = "The viewport is 400x800."
            correct, wrong = ("Applies: height 60vh",
                              ["Does not apply", "Applies only in landscape",
                               "Syntax error"])
            expl = "Height greater than width is portrait."
        elif variant == 1:
            code = ("@media (hover: hover) {\n"
                    "  .card:hover { transform: translateY(-4px); }\n}")
            env = "The device is a touch phone with no hover capability."
            correct, wrong = ("Does not apply: no hover lift on touch device",
                              ["Applies on tap", "Applies always",
                               "Syntax error"])
            expl = "hover: hover matches devices with a hovering pointer."
        elif variant == 2:
            code = ("@media (prefers-color-scheme: dark) {\n"
                    "  body { background: #111; color: #eee; }\n}")
            env = "The user's OS is set to dark mode."
            correct, wrong = ("Applies: dark background and light text",
                              ["Does not apply", "Applies only at night by clock",
                               "Inverts images automatically"])
            expl = "prefers-color-scheme follows the OS/browser setting."
        else:
            code = "@media print {\n  .nav, .ads { display: none; }\n}"
            env = "The user prints the page."
            correct, wrong = ("Applies when printing: nav and ads hidden",
                              ["Applies on screen too",
                               "Never applies", "Hides everything"])
            expl = "print media type targets printed output."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-media-features", code, correct, D(correct, wrong),
                 expl, "Match the feature to the environment.",
                 df(idx, i + 4), text=f"{env} What happens?")
    # -- output: range syntax / em breakpoints
    for i in range(8):
        variant = i % 2
        width = [500, 800, 1100, 650, 620, 900, 1250, 720][i % 8]
        if variant == 0:
            applies = width >= 700
            code = (f"@media (width >= 700px) {{\n"
                    f"  .layout {{ display: grid; }}\n}}")
            correct = "Applies" if applies else "Does not apply"
            wrong = ["Does not apply" if applies else "Applies",
                     "Invalid syntax in modern browsers",
                     "Applies only in print"]
            expl = "Range syntax (width >= 700px) is modern equivalent of " \
                   "min-width: 700px."
        else:
            # 48em at 16px root = 768px; media em uses initial font size
            applies = width >= 768
            code = (f"@media (min-width: 48em) {{\n"
                    f"  .layout {{ display: grid; }}\n}}")
            correct = "Applies (48em = 768px)" if applies else \
                "Does not apply (48em = 768px)"
            wrong = ["Does not apply (48em = 768px)" if applies
                     else "Applies (48em = 768px)",
                     "48em means 48px", "em invalid in media queries"]
            expl = "em in media queries uses the initial font size " \
                   "(typically 16px), so 48em = 768px, and respects user " \
                   "font settings."
        b.output(L, "out-media-range", code, correct, D(correct, wrong),
                 expl, "Convert and compare.", df(idx, i + 1),
                 text=f"At a viewport width of {width}px (browser "
                      "default font 16px), does the media query apply?")
    # -- mc: media features
    rows = [
        ("min-width", "viewport at least the given width",
         ["element minimum width", "viewport at most the width",
          "device physical width only"]),
        ("max-width", "viewport at most the given width",
         ["viewport at least the width", "container width",
          "screen diagonal"]),
        ("orientation: landscape", "width greater than height",
         ["height greater than width", "device rotated physically only",
          "print landscape"]),
        ("prefers-reduced-motion", "user requested minimized animation",
         ["device is slow", "battery saver on",
          "animations disabled by browser always"]),
        ("hover: none", "primary input cannot hover (touch)",
         ["mouse disconnected", "hover styles removed",
          "no pointer events"]),
        ("pointer: coarse", "primary pointer is imprecise (finger)",
         ["mouse with low DPI", "stylus only",
          "no pointer"]),
        ("prefers-color-scheme", "user's light/dark preference",
         ["time of day", "page theme toggle state only",
          "monitor calibration"]),
        ("print", "printed/PDF output",
         ["screen only", "high resolution",
          "projector"]),
    ]
    for i, (feature, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-media-features", f"@media ({feature}) matches when…",
             correct, wrong, f"{feature}: {correct}.",
             "Environment features, not element properties.", df(idx, i))
    # -- mc pick
    goals = [
        ("mobile-first responsive layout",
         "Base styles for small screens, min-width queries layering up",
         ["Desktop base with max-width overrides everywhere as mobile-first",
          "Separate mobile site", "Fixed 1200px layout with zoom"]),
        ("hiding hover effects on touch devices",
         "@media (hover: hover) around hover styles",
         ["@media (max-width: 600px) as a touch detector",
          "JavaScript touch detection only",
          ":hover with !important"]),
        ("respecting reduced-motion preference",
         "@media (prefers-reduced-motion: reduce) to disable/soften animation",
         ["Removing all transitions for everyone",
          "prefers-color-scheme", "hover: none"]),
        ("dark mode support",
         "@media (prefers-color-scheme: dark) with dark tokens",
         ["filter: invert(1) on body", "background: black always",
          "print styles"]),
        ("print-friendly article",
         "@media print hiding nav/ads, expanding links, avoiding breaks",
         ["screen styles only", "display: none on body",
          "fixed positioning"]),
        ("breakpoints based on content, not devices",
         "Add a breakpoint where the layout actually breaks",
         ["Copy device width lists", "Breakpoint every 100px",
          "One breakpoint at 768px for everything"]),
        ("larger tap targets on touch",
         "@media (pointer: coarse) increasing padding/min-height",
         ["hover styles", "smaller fonts", "cursor: pointer alone"]),
        ("high-resolution image swap",
         "srcset in HTML or min-resolution media query for backgrounds",
         ["width: 200%", "image-rendering: pixelated",
          "background-size: cover alone"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-media", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Match feature to user/environment need.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-media-facts", [
        ("Media queries respond to…",
         "the viewport/environment, not the element's container (that's container queries)",
         ["element size", "parent class", "scroll position"],
         "Viewport-level conditions.", "Viewport, not container.", 2),
        ("Viewport meta tag purpose:",
         "width=device-width makes layout viewport match device width on mobile",
         ["zooms the page in", "sets font size",
          "enables media queries in old IE only"],
         "Without it mobile browsers use a wide layout viewport.",
         "Device-width viewport.", 2),
        ("min-width and max-width at the same breakpoint (600px):",
         "both match at exactly 600px; source order decides conflicts",
         ["neither matches", "min-width wins automatically",
          "syntax error"],
         "Inclusive boundaries overlap.", "Both match at the point.", 3),
        ("em breakpoints respond to…",
         "user font-size settings, improving accessibility",
         ["element font-size", "zoom only", "device pixels"],
         "Media em uses initial font size.", "User font settings.", 3),
        ("not and only in media queries:",
         "not negates the whole query; only is a legacy hiding hack",
         ["not negates one feature", "only means exact match",
          "both are required"],
         "Query-level modifiers.", "Negate whole query.", 3),
        ("Comma in a media query list means…",
         "OR: any matching query applies",
         ["AND: all must match", "a range", "invalid"],
         "List is disjunction.", "Comma is OR.", 2),
        ("Breakpoint values in px versus device pixels:",
         "CSS px are reference pixels; high-DPI screens report fewer CSS px than physical",
         ["they are identical always", "media queries use physical pixels",
          "retina doubles breakpoints"],
         "CSS pixel abstraction.", "Reference pixels.", 3),
        ("@supports differs from @media by testing…",
         "CSS feature support (property/value) rather than environment",
         ["viewport size", "user preference", "print output"],
         "Feature queries.", "Support, not environment.", 2),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Layout breaks at 850px but breakpoints are 768/1024 device "
         "widths. Better?",
         "Move/add breakpoint where content breaks (~850px)",
         ["Force users to rotate", "Shrink fonts globally",
          "Hide the sidebar always"],
         "Content-driven breakpoints.", "Break where it breaks.", 2),
        ("Desktop-first max-width queries pile up overrides. Mobile-first "
         "benefit?",
         "Simpler base styles, progressive enhancement, less override fighting",
         ["Faster CSS parsing always", "No media queries needed",
          "Better SEO automatically"],
         "Layer up from small.", "Enhance upward.", 2),
        ("A component in a narrow sidebar needs compact styling while "
         "viewport is wide. Media queries can't see that; use…",
         "container queries on the sidebar/component",
         ["max-width media query", "hover query",
          "print query"],
         "Container size, not viewport.", "Container queries.", 3),
        ("Hover menus trap touch users. Fix pattern?",
         "Gate hover styles behind (hover: hover) and provide click/tap behavior",
         ["Remove menus", "max-width query as touch proxy",
          "cursor: pointer"],
         "Capability-based design.", "Hover capability gate.", 3),
        ("Animations cause discomfort for some users. Respect…",
         "prefers-reduced-motion: reduce",
         ["prefers-color-scheme", "pointer: coarse",
          "orientation"],
         "Motion preference.", "Reduced motion.", 2),
        ("Printed page wastes ink on dark hero backgrounds. Print CSS "
         "should…",
         "reset backgrounds/colors for print and hide non-content",
         ["force background printing", "hide all text",
          "use screen styles unchanged"],
         "Print-specific cleanup.", "Ink-friendly print.", 2),
        ("Testing responsive design only by resizing desktop browser "
         "misses…",
         "touch input, device pixel ratio, mobile browser chrome/viewport units behavior",
         ["colors", "fonts", "media query syntax"],
         "Real device conditions differ.", "Test on devices.", 3),
    ])
    # -- tf
    b.truths(L, "tf-media", [
        ("min-width: 600px matches at exactly 600px.", True,
         "Inclusive boundary.", "Inclusive.", 2),
        ("Media queries measure the element's container.", False,
         "They measure viewport/environment; container queries measure "
         "containers.", "Viewport-level.", 2),
        ("Comma-separated media queries are OR.", True,
         "Any match applies.", "Comma is OR.", 2),
        ("prefers-reduced-motion reflects a user/OS setting.", True,
         "Accessibility preference.", "User setting.", 2),
        ("hover: hover reliably means a mouse is present.", False,
         "It means primary input can hover; hybrid devices vary.",
         "Capability, not device type.", 3),
        ("Mobile-first uses min-width layering.", True,
         "Base small, enhance up.", "Layer upward.", 2),
        ("Print styles apply on screen.", False,
         "print media targets printed output.", "Print only.", 1),
        ("em in media queries uses the element's font-size.", False,
         "It uses the initial font size.", "Initial size.", 3),
    ])
    # -- bug
    bugs = [
        ("@media (max-width: 600) { .nav { display: none; } }",
         "Length needs a unit: max-width: 600px",
         ["Quote 600", "Remove parentheses", "Use min-width"],
         "Unitless length invalidates the query.", "Missing unit."),
        ("@media screen and max-width: 600px { .nav { display: none; } }",
         "Feature needs parentheses: and (max-width: 600px)",
         ["Remove screen", "Quote max-width", "Add a comma"],
         "Media features are parenthesized.", "Parentheses required."),
        ("@media (min-width: 768px) { .grid { columns: 3; } } /* expected grid columns */",
         "Use grid-template-columns: repeat(3, 1fr) on a grid container",
         ["Quote 3", "Add float", "Remove media query"],
         "columns is multi-column layout.", "Wrong property."),
        (".nav { display: block; } @media (max-width: 600px) { .nav { display: none; } } .nav { display: flex; }",
         "Later base rule overrides the media rule at equal specificity; move media query after base rules",
         ["Add !important everywhere as the clean fix",
          "Quote none", "Remove display block"],
         "Source order across media queries.", "Order matters."),
        ("@media (hover: hover) { .btn:hover { background: blue; } } /* touch users get stuck hover */",
         "This gating is correct; stuck hover comes from ungated :hover rules elsewhere",
         ["Remove the media query", "Use max-width instead",
          "Quote hover"],
         "Capability gating is the fix, already applied.",
         "Verify before fixing."),
        ("@media (prefers-color-scheme: dark) { body { filter: invert(1); } }",
         "Inverting everything breaks images/colors; define dark theme tokens instead",
         ["Add !important", "Invert twice", "Quote dark"],
         "Hacky dark mode.", "Theme tokens, not invert."),
        ("@media (min-width: 48em) { .layout { display: grid; } }",
         "Nothing is wrong; em breakpoint respects user font settings",
         ["em invalid in media queries", "48em means 48px",
          "min-width needs px"],
         "Valid accessible breakpoint.", "Verify before fixing."),
        ("@media (max-width: 600px) and (min-width: 900px) { .x { color: red; } }",
         "Impossible range never matches; check intended bounds",
         ["Add a comma", "Quote red", "Remove and"],
         "Contradictory conditions.", "Empty range."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson8(b, L):
    idx = 7
    # -- output: specificity tuple computation
    selectors = [
        "#nav .item:hover", "ul li a", ".card .title span",
        "div.card#main", "[type=\"text\"].field", ":where(#hero) p",
        ":is(#hero, .banner) p", "p:not(.lead)", "a.btn.primary:hover",
        "nav ul li.active a::before",
    ]
    for i in range(9):
        sel = selectors[i % len(selectors)]
        spec = specificity(sel)
        correct = spec_text(spec)
        wrong = [spec_text((spec[0], spec[1] + 1, spec[2])),
                 spec_text((spec[0], spec[1], spec[2] + 1)),
                 spec_text((spec[1], spec[0], spec[2]))]
        b.output(L, "out-specificity", f"{sel} {{ color: red; }}",
                 correct, D(correct, wrong),
                 "Specificity counts (IDs, classes/attributes/pseudo-"
                 "classes, types/pseudo-elements). :where adds zero; "
                 ":is/:not take their most specific argument.",
                 "Count IDs, classes, types.", df(idx, i),
                 text="What is this selector's specificity (IDs, classes, types)?")
    # -- output: cascade winner
    for i in range(9):
        c = [COLORS[i % 10], COLORS[(i + 3) % 10], COLORS[(i + 6) % 10]]
        variant = i % 4
        if variant == 0:
            code = (f"p {{ color: {c[0]}; }}\n.lead {{ color: {c[1]}; }}\n"
                    f"#intro {{ color: {c[2]}; }}\n"
                    f"<!-- <p id=\"intro\" class=\"lead\">Text</p> -->")
            correct, wrong = c[2], [c[0], c[1], "black"]
            expl = "ID beats class beats type."
        elif variant == 1:
            code = (f".lead {{ color: {c[0]} !important; }}\n"
                    f"#intro {{ color: {c[1]}; }}\n"
                    f"<!-- <p id=\"intro\" class=\"lead\">Text</p> -->")
            correct, wrong = c[0], [c[1], c[2], "black"]
            expl = "!important beats normal declarations regardless of " \
                   "specificity (within the same origin/layer rules)."
        elif variant == 2:
            code = (f"#intro {{ color: {c[0]}; }}\n"
                    f"<!-- <p id=\"intro\" style=\"color: {c[1]}\">Text</p> -->")
            correct, wrong = c[1], [c[0], c[2], "black"]
            expl = "Inline styles beat selector rules (unless !important)."
        else:
            code = (f".a .b .c p {{ color: {c[0]}; }}\n"
                    f"#intro {{ color: {c[1]}; }}\n"
                    f"<!-- <div class=\"a\"><div class=\"b\"><div class=\"c\">"
                    f"<p id=\"intro\">Text</p></div></div></div> -->")
            correct, wrong = c[1], [c[0], c[2], "black"]
            expl = "One ID (1,0,0) beats any number of classes (0,3,1): " \
                   "columns compare left to right, no carrying over."
        b.output(L, "out-cascade-winner", code, correct, D(correct, wrong),
                 expl, "Importance, inline, specificity, order.",
                 df(idx, i + 2), text="What color is the text?")
    # -- output: inheritance
    for i in range(8):
        variant = i % 4
        c1 = COLORS[i % 10]
        if variant == 0:
            code = (f".card {{ color: {c1}; border: 1px solid black; }}\n"
                    f"<!-- <div class=\"card\"><p>Text</p></div> -->")
            correct, wrong = (f"Text is {c1}; p has no border",
                              [f"Text is {c1}; p also gets the border",
                               "Text is black; p has the border",
                               "Neither applies to p"])
            expl = "color inherits; border does not."
        elif variant == 1:
            code = (".card { font-size: 20px; padding: 16px; }\n"
                    "<!-- <div class=\"card\"><p>Text</p></div> -->")
            correct, wrong = ("p font-size 20px; p padding 0",
                              ["p font-size 16px; p padding 16px",
                               "Both inherit",
                               "Neither inherits"])
            expl = "font-size inherits; padding does not."
        elif variant == 2:
            code = (f".card {{ color: {c1}; }}\n"
                    f"p {{ color: inherit; }}\n"
                    f"<!-- <div class=\"card\"><p>Text</p></div> -->")
            correct, wrong = (f"Text is {c1} (explicit inherit)",
                              ["Text is black", "Invalid value",
                               "Text is transparent"])
            expl = "inherit forces taking the parent's computed value."
        else:
            code = (f"body {{ color: {c1}; }}\n"
                    f"a {{ color: initial; }}\n"
                    f"<!-- <a href=\"#\">Link</a> in body -->")
            correct, wrong = ("Link is the initial color (black in most browsers), not body color",
                              [f"Link is {c1}", "Link is blue always",
                               "Invalid value"])
            expl = "initial resets to the property's initial value, " \
                   "ignoring inheritance."
        b.output(L, "out-inheritance", code, correct, D(correct, wrong),
                 expl, "Text properties inherit; box properties don't.",
                 df(idx, i + 4), text="What applies to the inner element?")
    # -- output: unset / revert / all
    for i in range(8):
        variant = i % 4
        c1 = COLORS[(i + 2) % 10]
        if variant == 0:
            code = (f".card {{ color: {c1}; }}\n"
                    f"p {{ color: unset; }}\n"
                    f"<!-- <div class=\"card\"><p>Text</p></div> -->")
            correct, wrong = (f"Text is {c1} (unset acts as inherit for inherited properties)",
                              ["Text is black", "Invalid",
                               "Text is transparent"])
            expl = "unset = inherit if the property inherits, else initial."
        elif variant == 1:
            code = (".card { padding: 16px; }\n"
                    "p { padding: unset; }\n"
                    "<!-- <div class=\"card\"><p>Text</p></div> -->")
            correct, wrong = ("p padding is 0 (unset acts as initial for non-inherited properties)",
                              ["p padding is 16px", "Invalid",
                               "p padding is auto"])
            expl = "padding does not inherit, so unset means initial (0)."
        elif variant == 2:
            code = ("button { all: unset; }\n"
                    "<!-- a <button> element -->")
            correct, wrong = ("All properties reset (inherited ones inherit, others initial); button loses native styling and needs cursor/focus styles re-added",
                              ["Only color resets", "Button becomes display: block with native look",
                               "Invalid property"])
            expl = "all: unset is a blunt reset; accessibility styles must " \
                   "be restored."
        else:
            code = (f"p {{ color: {c1}; }}\n"
                    f"p {{ color: revert; }}\n"
                    f"<!-- <p>Text</p>, no other author rules -->")
            correct, wrong = ("Color reverts to user-agent stylesheet value (typically black)",
                              [f"Color stays {c1}", "Color inherits from body rule",
                               "Invalid value"])
            expl = "revert rolls back author styles to UA/user origin."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-unset-revert", code, correct, D(correct, wrong),
                 expl, "unset/revert/initial distinctions.", df(idx, i + 1),
                 text="What is the result?")
    # -- mc: specificity comparisons
    pairs = [
        ("#a", ".a.b.c.d.e"), (".a.b", ".a"), ("div.a", ".a"),
        ("[type=\"text\"]", "input"), ("p::first-line", "p"),
        (":where(#a) .b", ".b.c"), (":is(#a, .b)", ".b.c.d"),
        ("*", "div"), ("ul li a", "a"), (".a:hover", ".a"),
    ]
    for i in range(8):
        a, bb = pairs[i % len(pairs)]
        sa, sb = specificity(a), specificity(bb)
        correct = a if sa > sb else bb if sb > sa else "Equal specificity"
        wrong = [x for x in (a, bb, "Equal specificity") if x != correct]
        b.mc(L, "mc-spec-compare",
             f"Which selector has higher specificity: {a} or {bb}?",
             correct, wrong,
             f"{a} is {spec_text(sa)}; {bb} is {spec_text(sb)}. "
             f"Columns compare left to right.",
             "Compare ID column first.", df(idx, i))
    # -- mc facts: cascade
    b.facts(L, "mc-cascade-facts", [
        ("Cascade order of criteria (simplified):",
         "origin/importance, then specificity, then source order",
         ["source order, then specificity, then importance",
          "specificity only", "alphabetical property order"],
         "Importance beats specificity beats order.",
         "Importance, specificity, order.", 2),
        ("!important in author styles beats…",
         "normal inline styles and higher-specificity normal rules",
         ["everything including user !important",
          "nothing", "only type selectors"],
         "Important author declarations jump the queue (user/UA "
         "important still higher).", "Important jumps queue.", 3),
        ("Inline style versus ID selector:",
         "inline wins over normal selector rules",
         ["ID wins", "later stylesheet wins",
          "they tie"],
         "Inline style specificity is highest in normal cascade.",
         "Inline beats selectors.", 2),
        ("Two rules, same specificity, both match:",
         "the later in source order wins",
         ["the first wins", "both apply merged per property value",
          "browser picks randomly"],
         "Source order breaks ties.", "Later wins ties.", 2),
        ("Inherited value versus a type selector rule on the element:",
         "the direct rule wins; inheritance only fills unset properties",
         ["inheritance wins", "specificity of parent rule decides",
          "they merge"],
         "Any direct declaration beats inheritance.",
         "Direct beats inherited.", 3),
        ("User-agent stylesheet styles (browser defaults) are…",
         "lowest priority author-overridable defaults",
         ["stronger than author styles", "impossible to override",
          "applied after author styles"],
         "UA styles are the base layer.", "Defaults at the bottom.", 2),
        ("Specificity columns do not carry over means…",
         "11 classes still lose to 1 ID",
         ["classes convert to IDs at 10", "types convert to classes",
          "specificity is a single number"],
         "Tuple comparison, not decimal.", "No carrying.", 3),
        ("Shadow DOM styles…",
         "are encapsulated; outside selectors don't reach in (custom properties inherit through)",
         ["inherit all page rules", "override page rules globally",
          "need !important"],
         "Encapsulation boundary.", "Encapsulated styles.", 3),
    ])
    # -- mc: inheritance table
    rows = [
        ("color", True), ("font-family", True), ("border", False),
        ("margin", False), ("line-height", True), ("background-color", False),
        ("visibility", True), ("padding", False),
    ]
    for i, (prop, inherits) in enumerate(rows):
        correct = "Inherited by default" if inherits else \
            "Not inherited by default"
        wrong = ["Not inherited by default" if inherits
                 else "Inherited by default",
                 "Inherited only with !important",
                 "Depends on the element's display"]
        b.mc(L, "mc-inheritance-table",
             f"Is {prop} inherited by child elements by default?",
             correct, wrong,
             f"{prop} is {'inherited' if inherits else 'not inherited'} "
             f"by default. Text/font properties generally inherit; box "
             f"properties generally do not.",
             "Text inherits, boxes don't.", df(idx, i + 3))
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("A utility class won't override a component rule with an ID "
         "selector. Best long-term fix?",
         "Lower the component selector's specificity (drop the ID) instead of adding !important",
         ["Add !important to the utility", "Use inline styles",
          "Duplicate the utility class in the selector repeatedly as the clean fix"],
         "Specificity wars escalate; flatten them.", "Flatten specificity.", 3),
        ("Third-party widget styles leak into your page. Isolation options?",
         "Shadow DOM, iframe, or scoped layers/naming conventions",
         ["More !important", "Global reset of everything",
          "Inline styles everywhere"],
         "Encapsulation boundaries.", "Isolate the widget.", 3),
        ("A link inside a colored card stays blue. Because…",
         "UA stylesheet sets link color directly, beating inheritance",
         ["color doesn't inherit", "links ignore CSS",
          "specificity of card is zero"],
         "Direct UA rule beats inherited value.", "UA rule is direct.", 3),
        ("Reset stylesheet sets margin: 0 on everything; component margins "
         "still work because…",
         "component rules come later / have higher specificity than the reset",
         ["resets don't apply to components", "margins can't be reset",
          "inheritance restores them"],
         "Cascade order/specificity.", "Later, stronger rules win.", 2),
        ("Debugging why a rule loses: first checks?",
         "Is it matching? Specificity/importance? Source order? DevTools computed styles",
         ["Rewrite with !important", "Clear cache only",
          "Rename classes randomly"],
         "Systematic cascade debugging.", "Match, specificity, order.", 2),
        ("Design system wants predictable overrides. Convention?",
         "Single-class selectors, no IDs, layers for ordering",
         ["ID selectors for components", "Deep descendant chains",
          "!important utilities only"],
         "Flat specificity architecture.", "Flat and layered.", 3),
        ("all: unset on a button removed focus outline. Must restore…",
         "visible focus indicator and cursor/interactivity affordances",
         ["only color", "nothing; unset keeps accessibility",
          "border only"],
         "Resetting removes affordances.", "Restore focus styles.", 3),
    ])
    # -- tf
    b.truths(L, "tf-cascade", [
        ("One ID beats any number of classes.", True,
         "Tuple comparison without carrying.", "ID column first.", 2),
        (":where() contributes zero specificity.", True,
         "Where is specificity-free.", "Zero-weight wrapper.", 3),
        ("Later rules win specificity ties.", True,
         "Source order tiebreak.", "Later wins.", 2),
        ("color inherits; border does not.", True,
         "Text versus box properties.", "Text inherits.", 2),
        ("!important should be a routine styling tool.", False,
         "It breaks cascade predictability; reserve for utilities/overrides.",
         "Last resort.", 2),
        ("Inline styles beat !important stylesheet rules.", False,
         "Author !important beats normal inline styles.",
         "Important wins.", 3),
        ("inherit forces the parent's computed value.", True,
         "Explicit inheritance.", "Force inherit.", 2),
        ("unset behaves as inherit for inherited properties.", True,
         "And as initial otherwise.", "Depends on property.", 3),
    ])
    # -- bug
    bugs = [
        ("#nav a { color: blue; } .link { color: red; } /* .link inside #nav stays blue */",
         "ID selector outranks class; lower specificity or raise the override deliberately (avoid !important habit)",
         ["Add !important as the only fix", "Quote red",
          "Move .link first"],
         "Specificity, not order, decides here.", "ID beats class."),
        ("p { color: red !important; } .lead { color: blue; }",
         "Remove !important so normal cascade works",
         ["Add !important to .lead as the clean fix",
          "Quote blue", "Remove .lead"],
         "Important blocks overrides.", "Important escalation."),
        (".card { color: navy; } a { } /* link inside card is blue, expected navy */",
         "UA link color is a direct rule; style a { color: inherit } if links should take card color",
         ["color doesn't inherit at all", "Add !important to .card",
          "Remove href"],
         "Direct UA rule beats inheritance.", "Inherit explicitly."),
        ("* { margin: 0; padding: 0; } h1 { margin-bottom: 16px; } /* works? */",
         "Nothing is wrong; h1 rule has higher specificity than universal selector",
         ["Universal selector beats h1", "Reset breaks headings",
          "margin-bottom invalid after reset"],
         "Type beats universal.", "Verify before fixing."),
        (".a.b.c.d.e.f.g.h.i.j.k { color: red; } #x { color: blue; }",
         "Eleven classes still lose to one ID; simplify selectors",
         ["Classes convert to ID at ten", "Add more classes",
          "Quote blue"],
         "No carrying in specificity.", "Tuple comparison."),
        ("button { all: unset; } /* no focus ring, no pointer cursor */",
         "Restore focus-visible outline and cursor: pointer after the reset",
         ["all: unset keeps accessibility styles",
          "Add !important to unset", "Remove button element"],
         "Blunt reset removes affordances.", "Restore affordances."),
        (":where(.card) p { color: gray; } p { color: black; } /* gray loses */",
         ":where adds zero specificity, so both are (0,0,1) and later p wins; reorder or use :is",
         ["Quote gray", "Add !important as the only fix",
          "Remove p rule"],
         "Zero-weight wrapper ties.", "Where is weightless."),
        (".title { color: inherit; } /* parent has no color set, expected brand color from body */",
         "inherit takes parent's computed value, which itself inherits from body — this actually works if ancestors don't set color",
         ["inherit means initial", "inherit is invalid",
          "Quote inherit"],
         "Inheritance chains through ancestors.", "Chain of inheritance."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix/explanation for this CSS?",
              code, correct, wrong, expl, hint, df(idx, i + 5))


def lesson9(b, L):
    idx = 8
    # -- output: flex shrink distribution
    for i in range(9):
        container = [400, 500, 360, 600][i % 4]
        basis = [200, 200, 180, 250][i % 4]
        shrinks = [(1, 1), (2, 1), (1, 3), (0, 1)][i % 4]
        overflow = 2 * basis - container
        # scaled shrink factor = shrink * basis
        scaled = [s * basis for s in shrinks]
        total_scaled = sum(scaled)
        widths = [basis - overflow * scaled[j] // total_scaled
                  for j in range(2)]
        code = (f"/* container {container}px, two items flex-basis "
                f"{basis}px each */\n"
                f".a {{ flex-shrink: {shrinks[0]}; }} "
                f".b {{ flex-shrink: {shrinks[1]}; }}")
        correct = f"a={widths[0]}px, b={widths[1]}px"
        wrong = [f"a={basis}px, b={basis}px",
                 f"a={widths[1]}px, b={widths[0]}px",
                 f"a={container // 2}px, b={container // 2}px"]
        b.output(L, "out-flex-shrink", code, correct, D(correct, wrong),
                 f"Overflow is {overflow}px, removed in proportion to "
                 f"scaled shrink factors (shrink x basis): "
                 f"{scaled[0]}:{scaled[1]}.",
                 "Shrink proportionally to shrink x basis.",
                 df(idx, i), text="What are the final item widths?")
    # -- output: grid auto-fit/auto-fill + minmax
    for i in range(8):
        container = [960, 800, 1100, 720][i % 4]
        minimum = [220, 180, 260, 200][i % 4]
        gap = 20
        count = (container + gap) // (minimum + gap)
        track = (container - (count - 1) * gap) / count
        code = (f".grid {{ display: grid; width: {container}px; "
                f"gap: {gap}px;\n"
                f"  grid-template-columns: repeat(auto-fit, "
                f"minmax({minimum}px, 1fr)); }}\n"
                f"/* many items */")
        correct = f"{count} columns of about {track:.0f}px"
        wrong = [f"{count + 1} columns of about {minimum}px",
                 f"{count - 1} columns of about {minimum}px",
                 f"{count} columns of exactly {minimum}px"]
        b.output(L, "out-autofit-advanced", code, correct,
                 D(correct, wrong),
                 f"{count} tracks of at least {minimum}px fit; 1fr then "
                 f"stretches them to fill {container}px.",
                 "Fit minimums, stretch with fr.", df(idx, i + 2),
                 text="What layout results?")
    # -- output: grid dense flow / spanning placement
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".grid { display: grid; grid-template-columns: "
                    "repeat(3, 1fr); grid-auto-flow: dense; }\n"
                    "/* items: A spans 2, B, C spans 2, D */")
            correct, wrong = ("D backfills the hole left in row 1",
                              ["Hole remains empty", "Items reorder in DOM",
                               "D starts a new row after C"])
            expl = "dense flow backfills earlier holes with later items " \
                   "(visual order may diverge from DOM)."
        elif variant == 1:
            code = (".grid { display: grid; grid-template-columns: "
                    "repeat(4, 1fr); }\n"
                    ".hero { grid-column: span 4; } "
                    ".side { grid-column: span 1; } "
                    ".main { grid-column: span 3; }")
            correct, wrong = ("Hero full row; side + main share the next row (1+3)",
                              ["All on one row", "Each on its own row",
                               "Side and main overlap"])
            expl = "Spans add up: 4 fills row one; 1+3 fills row two."
        elif variant == 2:
            code = (".row { display: flex; flex-wrap: wrap; }\n"
                    ".item { flex: 1 1 200px; }\n"
                    "/* container 700px, 5 items */")
            correct, wrong = ("Rows of 3 then 2; items grow to fill each row",
                              ["Rows of 2, 2, 1 at 200px each",
                               "One row of 5 shrunk",
                               "Rows of 3 then 2 at exactly 200px"])
            expl = "Basis 200px fits 3 per 700px row; flex-grow stretches " \
                   "each row's items."
        else:
            code = (".grid { display: grid; "
                    "grid-template-columns: repeat(auto-fill, 200px); "
                    "width: 700px; gap: 0; }\n/* only 2 items */")
            correct, wrong = ("3 tracks created (one empty), items 200px each",
                              ["2 tracks stretched to 350px",
                               "1 track", "Items grow to fill"])
            expl = "auto-fill keeps empty tracks; fixed 200px tracks " \
                   "don't stretch."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-flow-patterns", code, correct, D(correct, wrong),
                 expl, "Flow and span arithmetic.", df(idx, i + 4),
                 text="What layout results?")
    # -- output: align-content / place-items in grid
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".grid { display: grid; height: 400px;\n"
                    "  grid-template-rows: 100px 100px;\n"
                    "  align-content: space-between; }")
            correct, wrong = ("Rows pushed to top and bottom with 200px between",
                              ["Rows centered as a block",
                               "Rows stretched to 200px each",
                               "Items centered in cells"])
            expl = "align-content distributes the tracks in extra space."
        elif variant == 1:
            code = (".grid { display: grid; place-items: center; }\n"
                    "/* items smaller than cells */")
            correct, wrong = ("Each item centered in its cell both axes",
                              ["Grid centered on page",
                               "Tracks centered in container",
                               "Text centered only"])
            expl = "place-items = align-items + justify-items."
        elif variant == 2:
            code = (".row { display: flex; flex-wrap: wrap; height: 300px;\n"
                    "  align-content: flex-end; }\n/* two lines of items */")
            correct, wrong = ("Both lines packed at the bottom",
                              ["Items aligned to line bottoms",
                               "Lines spread apart",
                               "Single line at top"])
            expl = "align-content packs flex lines on the cross axis."
        else:
            code = (".grid { display: grid; justify-content: center;\n"
                    "  grid-template-columns: 200px 200px; width: 800px; }")
            correct, wrong = ("The two 200px tracks centered as a group, 200px space each side",
                              ["Tracks stretch to 400px each",
                               "Items centered in 400px cells",
                               "Tracks at the left"])
            expl = "justify-content distributes tracks when they don't " \
                   "fill the container."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-align-content", code, correct, D(correct, wrong),
                 expl, "Content distribution versus item alignment.",
                 df(idx, i + 1), text="What layout results?")
    # -- mc: advanced flex/grid props
    rows = [
        ("flex: 1 1 200px", "grow 1, shrink 1, basis 200px",
         ["order 1, basis 200px", "width 200px fixed",
          "gap 200px"]),
        ("grid-auto-flow: dense", "backfill holes with later items",
         ["pack items tightly by shrinking", "reverse order",
          "column flow"]),
        ("align-content", "distribution of lines/tracks in extra cross space",
         ["item alignment in cells", "main-axis distribution in flex row",
          "text alignment"]),
        ("place-items", "shorthand for align-items + justify-items",
         ["grid placement", "item order", "track sizing"]),
        ("minmax(240px, 1fr)", "track minimum 240px, maximum one fr share",
         ["fixed 240px", "maximum 240px", "240px gap"]),
        ("flex-basis: content", "basis from the item's content size",
         ["basis zero", "basis from container",
          "invalid value"]),
        ("grid-template-rows: subgrid", "rows inherited from parent grid tracks",
         ["rows auto-sized", "nested table rows",
          "rows hidden"]),
        ("order in grid", "affects auto-placement sequence like flex",
         ["no effect in grid", "changes DOM order",
          "sets z-index"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-advanced-props", f"{prop} means…", correct, wrong,
             f"{prop}: {correct}.", "Advanced layout vocabulary.",
             df(idx, i))
    # -- mc pick pattern
    goals = [
        ("responsive card grid, no media queries",
         "grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));",
         ["flex with fixed widths", "float columns",
          "grid-template-columns: 1fr 1fr 1fr 1fr; always"]),
        ("sticky footer with flex column page",
         "body flex column min-height 100dvh; main flex: 1",
         ["footer position: fixed always",
          "margin-top: 100vh", "float footer"]),
        ("sidebar layout that wraps under content on narrow screens",
         "flex-wrap with sidebar flex-basis 280px and content flex: 1 1 320px (or container query)",
         ["absolute sidebar", "table layout",
          "overflow hidden"]),
        ("equal-height pricing cards with aligned buttons",
         "grid/flex stretch plus margin-top: auto on buttons (column flex cards)",
         ["fixed card heights", "absolute buttons",
          "line-height tricks"]),
        ("image gallery with varied spans",
         "grid with span classes and grid-auto-flow: dense",
         ["flex order hacks", "floats",
          "columns property for grid alignment"]),
        ("form labels aligned across rows",
         "grid two columns, or subgrid per fieldset",
         ["flex rows with guessed label widths",
          "text-align: right alone", "tables for layout"]),
        ("app shell: header, sidebar, main, footer",
         "grid-template-areas app shell with 100dvh rows",
         ["floats and clears", "absolute everything",
          "flex row only"]),
        ("centering with margin auto in grid",
         "place-items: center or margin: auto on the item",
         ["text-align: center alone", "float: center",
          "vertical-align: middle on grid item"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-pattern", f"Best pattern for {goal}?", correct,
             wrong, f"The pattern is: {correct}.",
             "Layout pattern recognition.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-advanced-facts", [
        ("flex-grow distributes…",
         "positive free space in proportion to grow factors",
         ["container width equally always", "content size",
          "gap space"]),
        ("flex-shrink removes overflow proportional to…",
         "shrink factor times basis (scaled shrink factor)",
         ["shrink factor alone", "content height",
          "order"]),
        ("auto-fit with fewer items than tracks…",
         "collapses empty tracks so items stretch",
         ["keeps empty tracks", "centers items automatically",
          "adds items"]),
        ("Subgrid is useful for…",
         "aligning nested content (e.g. card internals) across siblings",
         ["faster rendering", "avoiding grid",
          "masonry"]),
        ("Container queries versus media queries for components:",
         "components respond to their own space, reusable in any layout slot",
         ["media queries see containers", "container queries need JS",
          "they are identical"]),
        ("aspect-ratio property…",
         "sets preferred width/height ratio, e.g. 16 / 9",
         ["sets image resolution", "crops images",
          "replaces width and height always"]),
        ("dvh/svh/lvh units account for…",
         "mobile browser chrome showing/hiding (dynamic/small/large viewport height)",
         ["device pixel ratio", "font size",
          "scrollbar width"]),
        ("Logical gap properties row-gap/column-gap…",
         "set gaps per axis in flex/grid/multi-column",
         ["set margins", "only work in grid",
          "replace gap entirely"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Cards in a row have buttons at different heights. Fix?",
         "Column-flex cards with margin-top: auto on the button row",
         ["Fixed text heights", "Absolute buttons with guessed offsets",
          "align-items: flex-end on the row alone"],
         "Push footer to bottom.", "Auto margin footer.", 2),
        ("A grid item's long content blows out the track. Fix?",
         "minmax(0, 1fr) tracks and min-width: 0 / overflow handling on items",
         ["Bigger container", "gap: 0", "order: -1"],
         "Automatic minimum size.", "Zero minimum.", 3),
        ("Sidebar + content must stack on mobile without a media query. "
         "Flex trick?",
         "flex-wrap: wrap with content flex-basis large enough to force wrap",
         ["float: none", "position: static",
          "overflow: auto"],
         "Wrap by basis.", "Basis forces wrap.", 3),
        ("Gallery holes from spanning items look messy. Option?",
         "grid-auto-flow: dense (mind visual/DOM order divergence)",
         ["Remove spans", "flex-wrap", "gap: 0"],
         "Dense backfill.", "Backfill holes.", 2),
        ("Full-height app shell clipped by mobile URL bar. Use…",
         "100dvh instead of 100vh",
         ["100% height on body only", "position: fixed shell",
          "overflow: hidden"],
         "Dynamic viewport units.", "dvh accounts for chrome.", 3),
        ("Two-dimensional alignment of card internals across a row needs…",
         "subgrid rows on cards",
         ["fixed heights", "flex column with guessed sizes",
          "tables"],
         "Shared row tracks.", "Subgrid alignment.", 3),
        ("Flex items refuse to shrink below content in a toolbar. Fix?",
         "min-width: 0 on items and truncation on labels",
         ["flex-shrink: 0", "justify-content: center",
          "order changes"],
         "Minimum size trap.", "min-width zero.", 3),
    ])
    # -- tf
    b.truths(L, "tf-advanced", [
        ("flex-shrink is weighted by basis size.", True,
         "Scaled shrink factor.", "Shrink x basis.", 3),
        ("auto-fit collapses empty tracks; auto-fill keeps them.", True,
         "Fit versus fill.", "Collapse versus keep.", 3),
        ("align-content affects single-line flex containers.", False,
         "It needs multiple lines.", "Multi-line only.", 3),
        ("grid-auto-flow: dense can change visual order versus DOM.", True,
         "Backfilling reorders visually.", "Visual divergence.", 3),
        ("minmax(0, 1fr) prevents content blowout.", True,
         "Zero minimum allows shrink.", "Zero minimum.", 3),
        ("place-items centers tracks in the container.", False,
         "It aligns items in cells; place-content distributes tracks.",
         "Items versus tracks.", 3),
        ("aspect-ratio: 16/9 with width set computes height.", True,
         "Preferred ratio sizing.", "Ratio sizing.", 2),
        ("100dvh adapts to mobile browser chrome.", True,
         "Dynamic viewport height.", "Dynamic units.", 3),
    ])
    # -- bug
    bugs = [
        (".grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); } /* overflow on 280px screen */",
         "minmax minimum exceeds container; use minmax(min(300px, 100%), 1fr)",
         ["Remove gap", "Quote minmax", "Use auto-fill as the overflow fix"],
         "Minimum wider than container overflows.", "Cap the minimum."),
        (".row { display: flex; } .item { flex: 1; min-width: auto; } /* text overflows */",
         "Set min-width: 0 on items so they can shrink/truncate",
         ["flex-shrink: 0", "Add order", "Quote auto"],
         "Automatic minimum size.", "min-width zero."),
        (".grid { display: grid; align-content: center; } /* items not centered in cells */",
         "Use place-items: center for item-in-cell centering",
         ["Add justify-content: center as the cell fix",
          "Quote center", "Remove grid"],
         "Content versus items alignment.", "place-items."),
        (".card { display: flex; flex-direction: column; } .btn { align-self: flex-end; } /* expected bottom */",
         "align-self is cross-axis; use margin-top: auto to push to bottom",
         ["order: 99 alone", "justify-self: end in flex",
          "float: bottom"],
         "Axis confusion.", "Auto margin pushes."),
        (".grid { grid-template-columns: subgrid; } /* parent is not grid */",
         "Subgrid requires the element to be a grid item of a parent grid",
         ["Quote subgrid", "Add display: block",
          "Remove columns"],
         "Subgrid needs parent tracks.", "Parent grid required."),
        (".shell { height: 100vh; } /* clipped by mobile URL bar */",
         "Use 100dvh (with vh fallback)",
         ["height: 100%", "overflow: hidden as the height fix",
          "position: fixed"],
         "Viewport unit choice.", "Dynamic viewport."),
        (".gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }",
         "Nothing is wrong; standard responsive gallery grid",
         ["auto-fit invalid", "gap invalid in grid",
          "minmax needs px maximum"],
         "Valid pattern.", "Verify before fixing."),
        (".row { display: flex; flex-wrap: wrap; } .item { width: 50%; padding: 16px; } /* wraps to 1 per row */",
         "Add box-sizing: border-box so padding fits in 50%",
         ["width: 49% hack as principled fix", "Remove wrap",
          "gap: 0"],
         "Content-box padding overflow.", "Border-box."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson10(b, L):
    idx = 9
    # -- output: containing block identification
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".card { position: relative; }\n"
                    ".badge { position: absolute; top: 0; right: 0; }\n"
                    "/* badge inside card, card inside body */")
            correct, wrong = ("Badge pins to the card's top-right corner",
                              ["Badge pins to the viewport corner",
                               "Badge pins to the body corner always",
                               "Badge stays in flow"])
            expl = "Absolute positioning uses the nearest positioned " \
                   "ancestor as containing block."
        elif variant == 1:
            code = (".badge { position: absolute; top: 0; right: 0; }\n"
                    "/* no positioned ancestor */")
            correct, wrong = ("Badge pins to the initial containing block (page/viewport area)",
                              ["Badge pins to its parent regardless",
                               "Badge is hidden",
                               "Badge becomes fixed"])
            expl = "Without a positioned ancestor, the initial containing " \
                   "block is used."
        elif variant == 2:
            code = (".box { position: relative; top: 10px; left: 20px; }")
            correct, wrong = ("Box visually offsets 10px down, 20px right; original space is preserved",
                              ["Box moves and siblings reflow into its space",
                               "Box pins to viewport",
                               "Offsets are ignored without absolute"])
            expl = "Relative positioning offsets visually without affecting layout."
        else:
            code = (".bar { position: fixed; bottom: 0; left: 0; right: 0; }")
            correct, wrong = ("Bar sticks to viewport bottom while scrolling",
                              ["Bar sticks to page bottom only",
                               "Bar scrolls with content",
                               "Bar needs a positioned ancestor"])
            expl = "Fixed positions relative to the viewport (unless a " \
                   "transformed ancestor intervenes)."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-positioning", code, correct, D(correct, wrong),
                 expl, "Containing block rules.", df(idx, i),
                 text="What happens?")
    # -- output: absolute offsets arithmetic
    for i in range(8):
        cw, ch = [400, 600, 500, 800][i % 4], [300, 400, 300, 500][i % 4]
        w, h = [100, 150, 100, 200][i % 4], [50, 80, 60, 100][i % 4]
        variant = i % 2
        if variant == 0:
            code = (f"/* card {cw}x{ch}px, position: relative */\n"
                    f".badge {{ position: absolute; width: {w}px; "
                    f"height: {h}px; right: 20px; bottom: 20px; }}")
            x, y = cw - 20 - w, ch - 20 - h
            correct = f"Left edge {x}px, top edge {y}px from card's top-left"
            wrong = [f"Left edge 20px, top edge 20px",
                     f"Left edge {cw - w}px, top edge {ch - h}px",
                     f"Left edge {x}px, top edge 20px"]
            expl = "right/bottom offsets measure from the containing " \
                   "block's padding box edges."
        else:
            code = (f"/* card {cw}x{ch}px, position: relative */\n"
                    f".modal {{ position: absolute; width: {w}px; "
                    f"height: {h}px; left: 50%; top: 50%;\n"
                    f"  transform: translate(-50%, -50%); }}")
            x, y = (cw - w) // 2, (ch - h) // 2
            correct = f"Centered: left edge {x}px, top edge {y}px"
            wrong = [f"Left edge {cw // 2}px, top edge {ch // 2}px (corner at center)",
                     "Left edge 0, top edge 0",
                     f"Left edge {cw - w}px, top edge {ch - h}px"]
            expl = "left/top 50% puts the corner at center; translate " \
                   "-50% of own size centers the box."
        b.output(L, "out-absolute-math", code, correct, D(correct, wrong),
                 expl, "Offsets from containing block edges.",
                 df(idx, i + 2), text="Where does the element sit?")
    # -- output: sticky behavior
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("header { position: sticky; top: 0; }\n"
                    "/* long page, header at top */")
            correct, wrong = ("Header scrolls until it hits viewport top, then sticks",
                              ["Header fixed from the start",
                               "Header never sticks without JS",
                               "Header sticks to page bottom"])
            expl = "Sticky toggles between relative and fixed within its " \
                   "scroll container/parent bounds."
        elif variant == 1:
            code = (".sidebar { position: sticky; top: 20px; }\n"
                    "/* parent is only as tall as the sidebar */")
            correct, wrong = ("It never sticks: no room to move within its parent",
                              ["It sticks for the whole page",
                               "It becomes fixed",
                               "It sticks to the bottom"])
            expl = "Sticky is constrained by its containing block; a " \
                   "short parent gives no travel room."
        elif variant == 2:
            code = ("th { position: sticky; top: 0; background: white; }\n"
                    "/* long table */")
            correct, wrong = ("Table header row sticks while body rows scroll under",
                              ["Whole table sticks",
                               "Header repeats on print only",
                               "Invalid on th"])
            expl = "Sticky table headers are a standard pattern (needs " \
                   "background to cover scrolling rows)."
        else:
            code = (".wrap { overflow: hidden; }\n"
                    ".bar { position: sticky; top: 0; }\n"
                    "/* bar inside wrap */")
            correct, wrong = ("Sticky may break: overflow on ancestor creates a scroll container context",
                              ["Sticky works better with overflow hidden",
                               "Bar becomes fixed",
                               "No effect ever"])
            expl = "Overflow ancestors are a classic sticky breaker."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-sticky", code, correct, D(correct, wrong),
                 expl, "Sticky constraints.", df(idx, i + 4),
                 text="What happens?")
    # -- output: stacking / z-index
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".a { position: absolute; z-index: 2; }\n"
                    ".b { position: absolute; z-index: 1; }\n"
                    "/* overlapping siblings */")
            correct, wrong = (".a paints above .b",
                              [".b above .a", "DOM order decides",
                               "z-index ignored on absolute"])
            expl = "Higher z-index wins among positioned siblings in the " \
                   "same stacking context."
        elif variant == 1:
            code = (".a { z-index: 999; } /* static, not flex/grid item */\n"
                    ".b { position: relative; z-index: 1; }\n"
                    "/* overlapping */")
            correct, wrong = (".b paints above .a; z-index doesn't apply to static .a",
                              [".a above .b due to 999",
                               "DOM order decides",
                               "Both ignored"])
            expl = "z-index applies to positioned elements (and flex/grid " \
                   "items)."
        elif variant == 2:
            code = (".parent { position: relative; z-index: 1; }\n"
                    ".child { position: absolute; z-index: 9999; }\n"
                    ".sibling { position: relative; z-index: 2; }\n"
                    "/* child inside parent, overlapping sibling */")
            correct, wrong = (".sibling paints above .child: parent's stacking context (z 1) loses to sibling (z 2)",
                              [".child above all due to 9999",
                               "DOM order decides",
                               "z-index values compare globally"])
            expl = "Stacking contexts are atomic: child's z-index only " \
                   "competes inside its parent context."
        else:
            code = (".a { position: absolute; } .b { position: absolute; }\n"
                    "/* overlapping, .b later in DOM, no z-index */")
            correct, wrong = (".b paints above .a (later in DOM)",
                              [".a above .b", "Neither renders",
                               "Alphabetical order"])
            expl = "Positioned elements with auto z-index paint in DOM order."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-stacking", code, correct, D(correct, wrong),
                 expl, "Stacking contexts are atomic.", df(idx, i + 1),
                 text="Which element paints on top?")
    # -- mc: positioning values
    rows = [
        ("static", "normal flow; top/left/z-index don't apply",
         ["pinned to viewport", "offset from normal position",
          "removed from flow"]),
        ("relative", "offset from its normal position; space preserved; containing block for absolute children",
         ["removed from flow", "pinned to viewport",
          "sticks on scroll"]),
        ("absolute", "removed from flow; positioned vs nearest positioned ancestor",
         ["in flow with offset", "always vs viewport",
          "sticks within parent"]),
        ("fixed", "positioned vs viewport; stays during scroll",
         ["vs nearest ancestor", "in flow",
          "sticks then releases"]),
        ("sticky", "relative until threshold, then fixed within parent bounds",
         ["always fixed", "absolute with top",
          "floats"]),
        ("z-index", "stacking order for positioned/flex/grid items in a context",
         ["layout order", "opacity", "DOM order changer"]),
        ("inset: 0", "top/right/bottom/left all zero",
         ["margin zero", "padding zero", "width zero"]),
        ("isolation: isolate", "creates a stacking context",
         ["hides the element", "removes from flow",
          "disables z-index"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-position-values", f"position: {term} / {term} means…"
             if term in ("static", "relative", "absolute", "fixed",
                         "sticky") else f"{term} means…",
             correct, wrong, f"{term}: {correct}.",
             "Positioning vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("badge on a card corner",
         "card position: relative; badge position: absolute; top/right offsets",
         ["badge float: right", "badge margin-left: auto alone",
          "badge position: fixed"]),
        ("sticky site header",
         "position: sticky; top: 0; with background and z-index",
         ["position: absolute; top: 0;", "float: top;",
          "position: relative; top: 0; alone"]),
        ("modal overlay covering the viewport",
         "position: fixed; inset: 0; with backdrop and dialog semantics",
         ["position: absolute; width: 100%; height: 100%; on body content",
          "float: center", "sticky overlay"]),
        ("dropdown panel under a button",
         "wrapper relative; panel absolute top: 100%; left: 0; z-index above content",
         ["panel fixed to viewport corner",
          "panel static with margins", "panel float"]),
        ("tooltip above an element",
         "absolute positioned relative to trigger wrapper, pointer-events none",
         ["fixed tooltip", "sticky tooltip",
          "inline tooltip"]),
        ("back-to-top button",
         "position: fixed; bottom/right offsets",
         ["sticky bottom", "absolute page bottom",
          "float right"]),
        ("image caption overlaid on photo",
         "figure relative; caption absolute bottom with gradient/scrim",
         ["caption static below as overlay",
          "caption fixed", "background-clip text"]),
        ("sticky table header",
         "th position: sticky; top: 0; background set",
         ["thead position: fixed", "th float: top",
          "overflow hidden on table"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-position", f"Best positioning for {goal}?",
             correct, wrong, f"The approach: {correct}.",
             "Containing block first.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-stacking-facts", [
        ("A stacking context is created by…",
         "positioned element with z-index, opacity < 1, transform, isolation, etc.",
         ["any div", "display: block", "color set"]),
        ("Transformed ancestor effect on fixed descendants:",
         "fixed becomes relative to that ancestor (containing block changes)",
         ["no effect", "fixed becomes static",
          "element hides"]),
        ("z-index: auto versus 0:",
         "auto doesn't create a stacking context (for positioned); 0 does",
         ["identical always", "auto means 999",
          "0 means auto"]),
        ("Painting order basics:",
         "backgrounds/borders, then block backgrounds, floats, inline content, positioned z-auto/0, positive z-index",
         ["DOM order only", "alphabetical",
          "z-index only"]),
        ("Negative z-index child can go…",
         "behind its parent's background if parent doesn't create a stacking context",
         ["always above parent", "nowhere; invalid",
          "behind the page always"]),
        ("Sticky needs a threshold like top: 0 because…",
         "without an inset threshold it never sticks",
         ["top is decorative", "sticky defaults to top 0 always in all cases",
          "it becomes fixed"]),
        ("Absolute elements affect parent height…",
         "not at all; they're out of flow",
         ["they expand parent", "only with z-index",
          "only when visible"]),
        ("inset shorthand with two values means…",
         "vertical (top/bottom) then horizontal (left/right)",
         ["top then right only", "all four same",
          "invalid"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Dropdown is clipped by a card's overflow: hidden. Options?",
         "Move dropdown out (portal), change overflow, or use top-layer/popover",
         ["z-index: 9999 fixes clipping", "opacity",
          "position: static"],
         "Clipping beats z-index.", "Escape the clip.", 3),
        ("Modal under a sticky header despite huge z-index. Cause?",
         "Stacking context: modal's ancestor context loses to header's",
         ["z-index too small", "modal needs float",
          "header is fixed always wins globally"],
         "Contexts are atomic.", "Compare contexts.", 3),
        ("Sticky sidebar doesn't stick. Checklist?",
         "top threshold set? Parent tall enough? Overflow ancestors? Align-self stretch making it full height?",
         ["Add z-index", "Make it fixed",
          "Remove parent"],
         "Sticky failure checklist.", "Threshold, parent, overflow.", 3),
        ("Fixed bar jumps when mobile URL bar hides. Mitigation?",
         "Use dvh-based sizing / avoid bottom-fixed critical UI, test on device",
         ["More z-index", "position: absolute",
          "overflow hidden on body as complete fix"],
         "Viewport resize behavior.", "Dynamic viewport.", 3),
        ("Badge must not intercept clicks. Add…",
         "pointer-events: none",
         ["z-index: -1", "opacity: 0.9",
          "position: static"],
         "Click-through overlay.", "Pointer events none.", 2),
        ("Centering an absolute box of unknown size: use…",
         "inset: 0; margin: auto; with width/height fit-content, or translate technique",
         ["left: 50% alone", "text-align: center",
          "float: center"],
         "Auto margins in absolute.", "Inset plus auto margin.", 3),
        ("A transformed card breaks its fixed child. Explanation?",
         "Transform creates a containing block for fixed descendants",
         ["Fixed always means viewport", "z-index issue",
          "Transform disables positioning"],
         "Transform containing block.", "Fixed becomes local.", 3),
    ])
    # -- tf
    b.truths(L, "tf-position", [
        ("Absolute positions relative to nearest positioned ancestor.", True,
         "Containing block rule.", "Positioned ancestor.", 2),
        ("Relative positioning preserves the element's original space.", True,
         "Visual offset only.", "Space preserved.", 2),
        ("z-index works on static elements generally.", False,
         "Needs positioned or flex/grid item.", "Positioned only.", 3),
        ("Sticky is constrained by its parent.", True,
         "Travels within containing block.", "Parent bounds.", 3),
        ("Fixed is always relative to the viewport.", False,
         "Transformed/filtered ancestors become containing block.",
         "Transform exception.", 3),
        ("Stacking contexts paint atomically.", True,
         "Child z-index competes locally.", "Atomic contexts.", 3),
        ("opacity < 1 creates a stacking context.", True,
         "Grouping property.", "Opacity context.", 3),
        ("inset: 0 sets all four offsets to zero.", True,
         "Shorthand for top/right/bottom/left.", "All zero.", 2),
    ])
    # -- bug
    bugs = [
        (".badge { position: absolute; top: 0; right: 0; } /* pins to page corner, expected card corner */",
         "Add position: relative to the card",
         ["Add z-index to badge", "Quote absolute",
          "Use float: right"],
         "Missing containing block.", "Relative parent."),
        (".bar { position: sticky; } /* never sticks */",
         "Add a threshold: top: 0",
         ["Add z-index", "Make it fixed as the sticky fix",
          "Quote sticky"],
         "No inset threshold.", "Threshold required."),
        (".a { z-index: 9999; } /* static element still under positioned sibling */",
         "z-index needs positioning (or flex/grid item); add position: relative",
         ["Increase z-index", "Add !important",
          "Quote 9999"],
         "Static ignores z-index.", "Position it."),
        (".modal { position: fixed; inset: 0; z-index: 10; } .header { position: sticky; z-index: 20; }",
         "Header legitimately stacks above modal; raise modal context or lower header, ideally use top layer dialog",
         ["z-index 10 beats 20", "Remove inset",
          "Quote fixed"],
         "Stacking comparison.", "Compare contexts."),
        (".wrap { overflow: hidden; } .head { position: sticky; top: 0; }",
         "Overflow ancestor breaks sticky; remove overflow or restructure scroll container",
         ["Add z-index", "Make head fixed as identical behavior",
          "Quote hidden"],
         "Overflow scroll container.", "Overflow breaks sticky."),
        (".box { position: absolute; left: 50%; top: 50%; } /* corner at center */",
         "Add transform: translate(-50%, -50%)",
         ["left: 25%", "margin: auto alone without inset",
          "Quote 50%"],
         "Corner versus center.", "Translate back."),
        (".card { position: relative; } .badge { position: absolute; top: 8px; right: 8px; }",
         "Nothing is wrong; standard badge pattern",
         ["Badge needs fixed", "Card needs z-index",
          "top/right invalid together"],
         "Valid pattern.", "Verify before fixing."),
        (".child { position: absolute; z-index: -1; } /* disappeared behind parent background */",
         "Parent needs stacking context (e.g. isolation: isolate / z-index: 0) or avoid negative z-index",
         ["z-index: -9999", "opacity: 1 on child as fix",
          "Quote -1"],
         "Negative z-index behind parent.", "Context on parent."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson11(b, L):
    idx = 10
    # -- output: var substitution / fallback
    for i in range(9):
        c1, c2 = COLORS[i % 10], COLORS[(i + 4) % 10]
        variant = i % 4
        if variant == 0:
            code = (f":root {{ --accent: {c1}; }}\n"
                    f".btn {{ background: var(--accent); }}")
            correct, wrong = c1, [c2, "transparent", "invalid"]
            expl = "var() substitutes the custom property value."
        elif variant == 1:
            code = f".btn {{ background: var(--missing, {c1}); }}"
            correct, wrong = c1, ["transparent", c2, "invalid declaration, no background"]
            expl = "Undefined variable uses the fallback after the comma."
        elif variant == 2:
            code = (f":root {{ --accent: {c1}; }}\n"
                    f".card {{ --accent: {c2}; }}\n"
                    f".card .btn {{ background: var(--accent); }}")
            correct, wrong = c2, [c1, "transparent", "mixed color"]
            expl = "Custom properties inherit; the closer .card definition wins."
        else:
            code = (f":root {{ --gap: {8 + i * 4}px; }}\n"
                    f".row {{ gap: calc(var(--gap) * 2); }}")
            value = (8 + i * 4) * 2
            correct, wrong = num_options(value)
            expl = "calc() can compute with variable values."
        b.output(L, "out-var-substitute", code, correct,
                 D(correct, wrong), expl,
                 "Substitute, fallback, inherit.", df(idx, i),
                 text="What value is used?")
    # -- output: invalid at computed-value time
    for i in range(8):
        variant = i % 4
        c1 = COLORS[i % 10]
        if variant == 0:
            code = (f"body {{ color: {c1}; }}\n"
                    f".x {{ color: var(--undefined); }}\n"
                    f"<!-- .x inside body -->")
            correct, wrong = (f"color inherits ({c1}): invalid at computed-value time acts as unset",
                              ["color is black initial", "Declaration dropped, earlier rules apply",
                               "Transparent"])
            expl = "Undefined var without fallback makes the declaration " \
                   "invalid at computed-value time; property becomes unset " \
                   "(inherit for color)."
        elif variant == 1:
            code = (":root { --a: var(--b); --b: var(--a); }\n"
                    ".x { color: var(--a, red); }")
            correct, wrong = ("red (cyclic variables are invalid, fallback used)",
                              ["Infinite loop", "Black",
                               "First defined wins"])
            expl = "Cyclic custom properties are invalid at computed-value " \
                   "time; fallbacks apply."
        elif variant == 2:
            code = (":root { --size: 16px; }\n"
                    ".x { color: var(--size); }\n"
                    "body { color: navy; }")
            correct, wrong = ("color unset -> inherits navy (16px is not a color)",
                              ["color: 16px applied", "Black",
                               "Transparent"])
            expl = "Substitution happens before validation; invalid value " \
                   "makes property unset."
        else:
            code = (".x { width: var(--w, 200px); }\n"
                    ".y { --w: 50%; width: var(--w, 200px); }")
            correct, wrong = (".x width 200px; .y width 50%",
                              ["Both 200px", "Both 50%",
                               ".x invalid, .y 50%"])
            expl = "Fallback only when the variable is undefined/invalid."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-var-invalid", code, correct, D(correct, wrong),
                 expl, "Invalid at computed-value time = unset.",
                 df(idx, i + 2), text="What is the result?")
    # -- output: theming scope
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (":root { --bg: white; --fg: black; }\n"
                    "[data-theme=\"dark\"] { --bg: #111; --fg: #eee; }\n"
                    "body { background: var(--bg); color: var(--fg); }\n"
                    "<!-- <html data-theme=\"dark\"> -->")
            correct, wrong = ("Dark background #111, light text #eee",
                              ["White background, black text",
                               "Mixed: white bg, light text",
                               "Invalid theme"])
            expl = "Theme attribute redefines tokens; components using " \
                   "var() update automatically."
        elif variant == 1:
            code = (":root { --brand: blue; }\n"
                    ".btn { background: var(--brand); }\n"
                    "/* JS: document.documentElement.style."
                    "setProperty('--brand', 'green') */")
            correct, wrong = ("Buttons turn green without reloading CSS",
                              ["No effect until reload",
                               "Only new buttons change",
                               "Invalid JS API"])
            expl = "Custom properties are live; changing them repaints " \
                   "dependents."
        elif variant == 2:
            code = (".card { --pad: 16px; padding: var(--pad); }\n"
                    ".card.compact { --pad: 8px; }")
            correct, wrong = ("Normal cards 16px padding; compact cards 8px",
                              ["Both 16px", "Both 8px",
                               "Compact invalid"])
            expl = "Component-scoped variables act as configuration knobs."
        else:
            code = (":root { --radius: 8px; }\n"
                    ".btn { border-radius: var(--radius); }\n"
                    ".pill { --radius: 999px; border-radius: var(--radius); }")
            correct, wrong = ("Buttons 8px radius; pills fully rounded",
                              ["Both 8px", "Both pill",
                               "Pill invalid"])
            expl = "Local override of a token for a variant."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-var-theming", code, correct, D(correct, wrong),
                 expl, "Tokens cascade and inherit.", df(idx, i + 4),
                 text="What is the result?")
    # -- output: calc with vars / typed @property
    for i in range(8):
        variant = i % 4
        if variant == 0:
            base = 4 + i
            code = (f":root {{ --space: {base}px; }}\n"
                    f".box {{ padding: calc(var(--space) * 3); "
                    f"margin: calc(var(--space) + 2px); }}")
            correct = f"padding {base * 3}px, margin {base + 2}px"
            wrong = [f"padding {base + 3}px, margin {base * 2}px",
                     f"padding {base}px, margin {base}px",
                     "Invalid calc with var"]
            expl = "calc arithmetic on token values."
        elif variant == 1:
            code = ("@property --angle {\n"
                    "  syntax: '<angle>'; inherits: false;\n"
                    "  initial-value: 0deg;\n}\n"
                    ".box { --angle: 45deg; rotate: var(--angle); }")
            correct, wrong = ("Registered typed property; can be transitioned/animated smoothly",
                              ["Same as unregistered in all ways",
                               "Invalid at-rule",
                               "Angle becomes a color"])
            expl = "@property registers type/inheritance/initial value, " \
                   "enabling animation of custom properties."
        elif variant == 2:
            code = (".box { --c: red; background: var(--c); "
                    "transition: --c 1s; }\n"
                    ".box:hover { --c: blue; }\n"
                    "/* --c not registered with @property */")
            correct, wrong = ("Color flips discretely (unregistered custom properties don't interpolate)",
                              ["Smooth fade red to blue",
                               "No change on hover",
                               "Transition invalidates background"])
            expl = "Unregistered custom properties animate discretely; " \
                   "register with @property for interpolation."
        else:
            code = (":root { --font-scale: 1.25; }\n"
                    "h1 { font-size: calc(1rem * var(--font-scale) * "
                    "var(--font-scale)); }\n"
                    "/* root font-size 16px */")
            correct, wrong = ("25px (16 x 1.25 x 1.25)",
                              ["20px", "32px", "Invalid nested var"])
            expl = "Modular scale via repeated multiplication."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-var-calc", code, correct, D(correct, wrong),
                 expl, "Typed variables and calc.", df(idx, i + 1),
                 text="What is the result?")
    # -- mc: custom property facts
    rows = [
        ("--accent: blue;", "defines a custom property named --accent",
         ["defines a class", "a comment", "a Sass variable"]),
        ("var(--accent, red)", "uses --accent, falling back to red if undefined/invalid",
         ["defines --accent as red", "mixes accent with red",
          "invalid syntax"]),
        (":root { --gap: 16px; }", "global token available everywhere via inheritance",
         ["only html element styled", "a media query",
          "invalid selector"]),
        ("Custom properties inherit…", "yes, like inherited properties, and cascade normally",
         ["no, each element isolated", "only with inherit keyword",
          "only in shadow DOM"]),
        ("var() in a media query condition…",
         "does not work; media queries can't use custom properties",
         ["works for breakpoints", "works with fallback",
          "works in @supports"]),
        ("@property registration enables…",
         "typed syntax, initial value, inheritance control, and animation",
         ["global variables in JS", "media queries",
          "selector nesting"]),
        ("Cyclic variables (--a: var(--b); --b: var(--a))…",
         "become invalid at computed-value time; fallbacks apply",
         ["cause infinite loops", "first wins",
          "are parse errors"]),
        ("Changing a variable via JS…",
         "updates all dependents live (element.style.setProperty)",
         ["requires reload", "only affects inline styles",
          "is impossible"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-var-facts", f"{term} — which statement is true?",
             correct, wrong, f"{term}: {correct}.",
             "Custom property semantics.", df(idx, i))
    # -- mc pick
    goals = [
        ("dark mode theming",
         "Define tokens on :root, redefine under [data-theme=dark] or prefers-color-scheme",
         ["Duplicate every component rule for dark",
          "filter: invert(1)", "Sass variables recompiled per theme as runtime theming"]),
        ("component variant spacing",
         "Component-scoped --pad variable overridden by modifier class",
         ["New padding rule per variant with higher specificity chains",
          "Inline styles", "!important padding"]),
        ("brand color used in 50 places",
         "--brand token on :root referenced via var()",
         ["Find/replace hex values", "Sass variable only for runtime changes",
          "currentColor everywhere"]),
        ("animating a gradient angle",
         "Register @property --angle as <angle> and transition it",
         ["Transition background-image directly",
          "Unregistered variable transition",
          "JavaScript interval only"]),
        ("fallback for a possibly-undefined token",
         "var(--token, fallback-value)",
         ["var(--token) with separate rule",
          "@supports only", "inherit keyword"]),
        ("spacing scale system",
         "--space-1..n tokens derived from a base unit with calc",
         ["Random px values", "em everywhere without system",
          "margin utilities only"]),
        ("per-instance accent from inline style",
         "style=\"--accent: ...\" consumed by component CSS",
         ["Inline background on every sub-element",
          "Unique class per instance", "JS DOM styling loop"]),
        ("shadow DOM theming from outside",
         "Custom properties pierce shadow boundary via inheritance",
         ["Global selectors reach inside", "!important from outside",
          "No theming possible"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-var", f"Best custom-property approach for {goal}?",
             correct, wrong, f"The approach: {correct}.",
             "Tokens cascade, inherit, and update live.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-var-advanced", [
        ("Sass variables versus CSS custom properties:",
         "Sass vars compile away; custom properties exist at runtime and cascade/inherit",
         ["identical", "custom properties compile away",
          "Sass vars respond to media queries at runtime"]),
        ("var() substitution timing:",
         "at computed-value time, after cascade/inheritance of the variable",
         ["at parse time", "at download time",
          "only on hover"]),
        ("A variable defined on .card is visible to…",
         ".card and its descendants (inheritance), not siblings/parents",
         ["the whole page", "only .card itself",
          "following siblings"]),
        ("Fallback chains var(--a, var(--b, red))…",
         "are valid nested fallbacks",
         ["invalid", "define --a", "mix colors"]),
        ("Whitespace in custom property values…",
         "is preserved as token stream; var(--x)1px concatenation tricks need calc",
         ["always trimmed to nothing", "invalid",
          "becomes commas"]),
        ("@property inherits: false means…",
         "descendants get the initial value, not the parent's value",
         ["property is private to JS", "no initial value",
          "animation disabled"]),
        ("Environment variables env(safe-area-inset-top) are for…",
         "device safe areas (notches) provided by the UA",
         ["user-defined tokens", "media queries",
          "font loading"]),
        ("color-mix() with variables enables…",
         "deriving tints/shades from a token at runtime",
         ["compiling Sass", "image blending only",
          "invalid syntax"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Theme toggle must not reload CSS. Architecture?",
         "Tokens as custom properties switched by data-theme attribute",
         ["Swap stylesheet files", "Inline style every element",
          "Sass recompile"]),
        ("A component library consumers need to rebrand. Expose…",
         "documented custom properties as the theming API",
         ["Deep selectors into internals", "!important overrides",
          "Fork the CSS"]),
        ("Variable typo --accnet silently breaks color. Guard?",
         "Fallbacks var(--accent, blue) plus linting/token naming discipline",
         ["!important", "Duplicate declarations",
          "Inline styles"]),
        ("Breakpoint variable @media (min-width: var(--bp)) fails because…",
         "custom properties don't work in media query conditions",
         ["--bp undefined", "em required", "min-width invalid"]),
        ("Animating a progress ring angle smoothly: use…",
         "@property-registered --angle in conic-gradient, transitioned",
         ["Unregistered variable transition",
          "background-position animation as equivalent",
          "steps() timing"]),
        ("Dark tokens defined but component hardcodes #fff background. Fix?",
         "Replace hardcoded colors with semantic tokens (var(--surface))",
         ["Add dark overrides per component",
          "filter: brightness", "!important backgrounds"]),
        ("User-customizable accent picker in settings: implement via…",
         "JS setProperty('--accent', chosen) persisted to storage",
         ["Regenerate CSS file", "Cookie with stylesheet",
          "Inline styles on all elements"]),
    ])
    # -- tf
    b.truths(L, "tf-var", [
        ("Custom properties inherit.", True,
         "They cascade and inherit like inherited properties.",
         "Inheritance applies.", 2),
        ("var() fallbacks apply when the variable is undefined.", True,
         "Fallback after comma.", "Fallback value.", 2),
        ("Custom properties work inside media query conditions.", False,
         "Media conditions can't use var().", "Not in conditions.", 3),
        ("Cyclic variables become invalid at computed-value time.", True,
         "Fallbacks then apply.", "Cycles invalid.", 3),
        ("Changing a variable updates dependents live.", True,
         "Runtime values.", "Live updates.", 2),
        ("Unregistered custom properties interpolate in transitions.", False,
         "They flip discretely; register with @property.",
         "Discrete flip.", 3),
        (":root tokens are available throughout the document.", True,
         "Inheritance from root.", "Global tokens.", 2),
        ("Sass variables and CSS variables are interchangeable at runtime.",
         False, "Sass compiles away; CSS vars are runtime.",
         "Compile versus runtime.", 3),
    ])
    # -- bug
    bugs = [
        (".btn { background: var(accent); }",
         "Variable names start with --: var(--accent)",
         ["Quote accent", "Remove var()", "Use $accent"],
         "Missing dashes.", "Double dash names."),
        (":root { --accent: blue; } .btn { background: var(--accent, ); }",
         "Empty fallback is allowed but pointless; provide a real fallback or drop the comma",
         ["Syntax error always", "Quote blue", "Remove :root"],
         "Empty fallback semantics.", "Real fallback."),
        ("@media (min-width: var(--bp)) { .layout { display: grid; } }",
         "var() doesn't work in media conditions; hardcode the breakpoint or use container queries",
         ["Define --bp on :root as the fix", "Quote var(--bp)",
          "Use em"],
         "Media conditions can't use variables.", "No var in conditions."),
        (".x { color: var(--missing); } /* expected fallback to earlier color rule */",
         "Invalid at computed-value time makes color unset (inherit), not the earlier declaration; add a fallback",
         ["Earlier rule applies", "Color becomes transparent",
          "Quote missing"],
         "Unset, not fallback to cascade.", "Computed-time invalid."),
        ("--brand: blue; .btn { background: var(--brand); }",
         "Custom properties must be declared inside a rule, e.g. :root { --brand: blue; }",
         ["Quote blue", "Remove dashes", "Add !important"],
         "Declaration needs a selector block.", "Inside a rule."),
        (".box { transition: --c 1s; --c: red; background: var(--c); } .box:hover { --c: blue; }",
         "Register --c with @property as <color> for smooth interpolation",
         ["Add ease", "Transition background instead as identical",
          "Quote --c"],
         "Unregistered flips discretely.", "Register the property."),
        (":root { --gap: 16px; } .row { gap: var(--gap); }",
         "Nothing is wrong; token-driven gap",
         ["gap can't use var", ":root invalid",
          "--gap needs quotes"],
         "Valid token usage.", "Verify before fixing."),
        (".card { --pad: 16px; } .sidebar { padding: var(--pad); } /* sidebar outside card */",
         "Variable scope is card subtree; define --pad on :root or a common ancestor",
         ["Add !important", "Quote --pad", "Move sidebar inside card as only fix"],
         "Scope/inheritance boundary.", "Define higher up."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson12(b, L):
    idx = 11
    # -- output: keyframe interpolation
    for i in range(9):
        start, end = [(0, 100), (0, 200), (10, 110), (50, 150)][i % 4]
        pct = [25, 50, 75, 10][i % 4]
        value = start + (end - start) * pct // 100
        prop = ["translateX", "width", "opacity-x", "left"][i % 4]
        if prop == "opacity-x":
            code = ("@keyframes fade { from { opacity: 0; } "
                    "to { opacity: 1; } }\n"
                    f".box {{ animation: fade 2s linear; }}\n"
                    f"/* at {pct}% through the animation */")
            correct = f"opacity {pct / 100:g}"
            wrong = [f"opacity {1 - pct / 100:g}", "opacity 0.5",
                     "opacity 1"]
            expl = "Linear timing interpolates proportionally."
            text = "What is the opacity at that moment?"
        else:
            unit = "px"
            if prop == "translateX":
                code = (f"@keyframes slide {{ from {{ transform: "
                        f"translateX({start}px); }} to {{ transform: "
                        f"translateX({end}px); }} }}\n"
                        f".box {{ animation: slide 1s linear; }}\n"
                        f"/* at {pct}% through */")
            else:
                code = (f"@keyframes grow {{ from {{ {prop}: {start}px; }} "
                        f"to {{ {prop}: {end}px; }} }}\n"
                        f".box {{ animation: grow 1s linear; }}\n"
                        f"/* at {pct}% through */")
            correct, wrong = num_options(value)
            expl = "Linear interpolation between keyframes."
            text = f"What is the {prop} value at that moment?"
        b.output(L, "out-keyframe-interp", code, correct, wrong, expl,
                 "Proportional interpolation.", df(idx, i), text=text)
    # -- output: transition parsing / behavior
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".btn { transition: background-color 0.3s ease, "
                    "transform 0.2s linear 0.1s; }")
            correct, wrong = ("Background animates 0.3s; transform 0.2s after 0.1s delay",
                              ["Both 0.3s with delay",
                               "Transform delay is 0.2s, duration 0.1s",
                               "Only first transition applies"])
            expl = "Each comma item: property duration timing delay."
        elif variant == 1:
            code = (".btn { background: blue; transition: background 0.3s; }\n"
                    ".btn:hover { background: red; }")
            correct, wrong = ("Hover fades blue to red over 0.3s; leaving fades back",
                              ["Instant change both ways",
                               "Fade only on leaving",
                               "Background can't transition"])
            expl = "Transition on the base state animates both directions."
        elif variant == 2:
            code = (".btn { background: blue; }\n"
                    ".btn:hover { background: red; "
                    "transition: background 0.3s; }")
            correct, wrong = ("Entering hover fades; leaving snaps back instantly",
                              ["Both directions fade",
                               "Neither fades",
                               "Leaving fades, entering snaps"])
            expl = "Transition declared only in hover state applies only " \
                   "while entering."
        else:
            code = (".box { transition: all 0.3s; }\n"
                    "/* width, color, and margin all change via class */")
            correct, wrong = ("All animatable changed properties transition (including layout ones like width/margin)",
                              ["Only color transitions",
                               "all means transform/opacity only",
                               "Nothing transitions without naming properties"])
            expl = "all is convenient but can animate expensive layout " \
                   "properties unintentionally."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-transition", code, correct, D(correct, wrong),
                 expl, "Transition declaration placement matters.",
                 df(idx, i + 2), text="What happens?")
    # -- output: animation fill/direction/iteration
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".box { animation: fade 1s linear forwards; }\n"
                    "@keyframes fade { to { opacity: 0; } }\n"
                    "/* after animation ends */")
            correct, wrong = ("Opacity stays 0 (forwards fill)",
                              ["Opacity returns to 1",
                               "Element removed from DOM",
                               "Animation restarts"])
            expl = "forwards keeps the final keyframe."
        elif variant == 1:
            code = (".box { animation: pulse 1s ease-in-out infinite "
                    "alternate; }\n"
                    "@keyframes pulse { from { transform: scale(1); } "
                    "to { transform: scale(1.1); } }")
            correct, wrong = ("Scales up then back down, repeating smoothly",
                              ["Jumps back to scale(1) each cycle",
                               "Stops after one cycle",
                               "Scales only down"])
            expl = "alternate reverses every other iteration."
        elif variant == 2:
            code = (".box { opacity: 1; animation: fade 1s linear 0.5s "
                    "backwards; }\n"
                    "@keyframes fade { from { opacity: 0; } "
                    "to { opacity: 1; } }\n"
                    "/* during the 0.5s delay */")
            correct, wrong = ("Opacity 0 during delay (backwards fill applies first keyframe)",
                              ["Opacity 1 during delay",
                               "Element hidden with display none",
                               "Animation starts immediately"])
            expl = "backwards fill applies the first keyframe during delay."
        else:
            code = (".box { animation: spin 2s linear infinite; }\n"
                    "@keyframes spin { to { transform: rotate(360deg); } }")
            correct, wrong = ("Continuous rotation, 2s per revolution",
                              ["Rotates once and stops at 360",
                               "Rotates back and forth",
                               "Invalid without from"])
            expl = "Missing from uses current value (0deg)."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-animation-fill", code, correct, D(correct, wrong),
                 expl, "Fill mode and direction.", df(idx, i + 4),
                 text="What happens?")
    # -- output: timing functions / steps
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ".box { transition: transform 1s ease-in; }"
            correct, wrong = ("Starts slow, accelerates toward the end",
                              ["Starts fast, decelerates",
                               "Constant speed", "Bounces at end"])
            expl = "ease-in accelerates."
        elif variant == 1:
            code = ".box { transition: transform 1s ease-out; }"
            correct, wrong = ("Starts fast, decelerates into place",
                              ["Starts slow", "Constant speed",
                               "Overshoots then settles"])
            expl = "ease-out decelerates; good for entrances."
        elif variant == 2:
            code = (".sprite { animation: play 1s steps(4) infinite; }\n"
                    "/* sprite sheet with 4 frames */")
            correct, wrong = ("Jumps through 4 discrete frames, no smooth motion",
                              ["Smooth slide across frames",
                               "Fades between frames",
                               "Plays once"])
            expl = "steps() quantizes progress for sprite animation."
        else:
            code = (".box { transition: transform 0.5s "
                    "cubic-bezier(0.34, 1.56, 0.64, 1); }")
            correct, wrong = ("Overshoots past the target then settles (back-out easing)",
                              ["Linear motion", "Slow start only",
                               "Invalid bezier values"])
            expl = "Y values above 1 create overshoot."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-timing", code, correct, D(correct, wrong),
                 expl, "Timing function shapes progress.", df(idx, i + 1),
                 text="How does the motion progress?")
    # -- mc: animation properties
    rows = [
        ("transition", "animates property changes between states",
         ["defines keyframes", "loops forever",
          "delays rendering"]),
        ("@keyframes", "defines animation steps (from/to or percentages)",
         ["media query", "font loading", "variable definition"]),
        ("animation-duration", "how long one iteration takes",
         ["delay before start", "number of repeats",
          "timing curve"]),
        ("animation-delay", "wait before the animation starts",
         ["duration", "fill behavior", "direction"]),
        ("animation-iteration-count: infinite", "repeats forever",
         ["plays twice", "never plays", "fills forwards"]),
        ("animation-fill-mode: forwards", "keeps final keyframe after ending",
         ["starts from final frame", "reverses",
          "pauses at end"]),
        ("animation-direction: alternate", "reverses every other iteration",
         ["plays backward only", "random direction",
          "two animations"]),
        ("transform: translate/scale/rotate", "compositor-friendly motion without layout",
         ["changes layout size", "reflows siblings",
          "only for text"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-animation-props", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Animation vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("smooth button hover color",
         "transition: background-color 0.2s ease on the base state",
         ["@keyframes on hover only", "animation: hover 1s infinite",
          "transition on :hover only for both directions"]),
        ("loading spinner",
         "@keyframes rotate with animation: spin 1s linear infinite",
         ["transition: rotate", "steps() spinner as smooth",
          "hover animation"]),
        ("modal entrance fade/scale",
         "animation with forwards fill or transition from starting style",
         ["display none to block with transition alone (no starting style)",
          "infinite alternate", "steps(1)"]),
        ("respecting motion sensitivity",
         "@media (prefers-reduced-motion: reduce) disabling non-essential animation",
         ["Removing all animation for everyone",
          "hover: none query", "print styles"]),
        ("performant slide-in panel",
         "transform: translateX transition (compositor) over left animation",
         ["animating left/margin", "animating width",
          "animating top"]),
        ("staggered list entrance",
         "animation-delay incremented per item (nth-child or --i variable)",
         ["Separate keyframes per item", "transition: all",
          "order property"]),
        ("sprite sheet animation",
         "steps() timing with background-position keyframes",
         ["ease timing", "linear gradient",
          "opacity keyframes"]),
        ("scroll-triggered reveal (modern CSS)",
         "animation-timeline: view() scroll-driven animations with fallback",
         ["position: sticky alone", "hover trigger",
          "transition on scroll event only as CSS"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-animation", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Transitions for state, keyframes for sequences.",
             df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-motion-facts", [
        ("Cheapest properties to animate:",
         "transform and opacity (compositor, no layout/paint in typical cases)",
         ["width and height", "top and left", "margin and padding"]),
        ("Animating width/height causes…",
         "layout (reflow) and paint each frame; prefer transform scale",
         ["compositor-only work", "no cost",
          "GPU acceleration always"]),
        ("will-change should be used…",
         "sparingly, shortly before animation; overuse wastes memory",
         ["on every element", "as a permanent global rule",
          "instead of transform"]),
        ("display: none to block transitions…",
         "don't animate by default; use @starting-style / allow-discrete in modern CSS",
         ["animate automatically", "need keyframes always",
          "work with transition: all"]),
        ("prefers-reduced-motion: reduce should…",
         "remove/replace large motion, parallax, and auto-playing animation",
         ["disable all color changes", "hide content",
          "stop scrolling"]),
        ("Animation performance: 60fps budget is about…",
         "16.7ms per frame for style/layout/paint/composite",
         ["100ms per frame", "1s per frame",
          "unlimited with GPU"]),
        ("transition: all risks…",
         "animating unintended/expensive properties and surprises",
         ["nothing", "invalid CSS", "slower parsing only"]),
        ("View Transitions API provides…",
         "animated transitions between DOM states/pages with snapshots",
         ["keyframe editor", "scroll smoothing",
          "font animation"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Accordion animating height is janky. Modern options?",
         "grid-template-rows 0fr->1fr trick or interpolate-size where supported; transform alternatives",
         ["Animate margin", "transition: all",
          "JavaScript height every frame as first choice"]),
        ("Hover lift on cards causes layout shift of neighbors. Use…",
         "transform: translateY instead of margin/top changes",
         ["margin-top negative", "height increase",
          "padding increase"]),
        ("Entrance animation replays on every re-render. Control by…",
         "applying animation class once / animation-fill and state management",
         ["infinite iteration", "steps()",
          "will-change"]),
        ("A spinner must pause for reduced-motion users. Do…",
         "media query replacing spin with static/progress text alternative",
         ["Keep spinning; it's small", "Hide loading indicator entirely",
          "Speed it up"]),
        ("Modal fade doesn't animate from display: none. Use…",
         "@starting-style with transition-behavior: allow-discrete (modern) or keyframe animation",
         ["transition: opacity alone on display change",
          "z-index animation", "visibility transition alone as fade"]),
        ("Stagger delays hard-coded for 20 items is brittle. Use…",
         "calc(var(--i) * 50ms) with --i set per item",
         ["20 keyframe rules", "transition: all",
          "order property"]),
        ("Parallax background-attachment fixed janks on mobile. Replace with…",
         "transform-based scroll effects sparingly or static background on mobile",
         ["Bigger image", "More layers", "opacity animation"]),
    ])
    # -- tf
    b.truths(L, "tf-motion", [
        ("transform and opacity are cheapest to animate.", True,
         "Compositor properties.", "Compositor-friendly.", 2),
        ("Transition on :hover only animates entering, not leaving.", True,
         "Base state needs the transition for both ways.",
         "Placement matters.", 3),
        ("animation-fill-mode: forwards keeps the end state.", True,
         "Final keyframe persists.", "Forwards fill.", 2),
        ("steps() creates smooth motion.", False,
         "It quantizes into discrete jumps.", "Discrete steps.", 2),
        ("prefers-reduced-motion should be respected for large motion.",
         True, "Accessibility requirement.", "Reduce motion.", 2),
        ("Animating width is as cheap as transform.", False,
         "Width triggers layout/paint.", "Layout cost.", 2),
        ("alternate direction reverses every other iteration.", True,
         "Ping-pong playback.", "Alternate reverses.", 2),
        ("will-change on everything improves performance.", False,
         "Overuse wastes memory.", "Use sparingly.", 3),
    ])
    # -- bug
    bugs = [
        (".btn:hover { transition: background 0.3s; background: red; } /* snap back on leave */",
         "Move transition to the base .btn rule",
         ["Add !important", "Quote red", "Remove hover"],
         "Transition placement.", "Base state transition."),
        ("@keyframes fade { from { opacity: 0 } to { opacity: 1 } } .box { animation: fade; }",
         "Animation needs a duration: animation: fade 1s (default 0s)",
         ["Quote fade", "Add infinite as duration",
          "Remove keyframes"],
         "Zero duration default.", "Duration required."),
        (".box { transition: width 0.3s; } /* janky layout animation */",
         "Prefer transform: scaleX with transform-origin, or accept layout cost deliberately",
         ["Add will-change: width everywhere",
          "Quote width", "Remove transition"],
         "Layout property animation.", "Transform instead."),
        (".spinner { animation: spin 1s ease infinite; } @keyframes spin { to { rotate: 360deg; } }",
         "Use linear timing for constant rotation speed",
         ["Add steps", "Quote spin", "Remove infinite"],
         "Easing makes rotation pulse.", "Linear for spin."),
        ("@media (prefers-reduced-motion: reduce) { * { animation: none; } } /* spinner gone, no feedback */",
         "Provide a non-motion loading alternative instead of removing feedback entirely",
         ["Keep spinning anyway", "Hide the loader",
          "Add !important"],
         "Reduced motion still needs feedback.", "Alternative feedback."),
        (".modal { display: none; transition: opacity 0.3s; } .modal.open { display: block; opacity: 1; }",
         "Display change won't transition; use @starting-style/allow-discrete or keyframe animation",
         ["Add transition: all", "Quote opacity",
          "z-index animation"],
         "Discrete property transition.", "Starting style."),
        (".box { transition: transform 0.3s ease, opacity 0.3s ease; }",
         "Nothing is wrong; compositor-friendly transitions",
         ["transform can't transition", "opacity needs keyframes",
          "Comma invalid"],
         "Valid transitions.", "Verify before fixing."),
        (".item { animation: enter 0.5s both; animation-delay: calc(var(--i) * 50ms); } /* --i never set */",
         "Set --i per item (inline style or nth-child) or delay computes invalid/zero",
         ["Quote var(--i)", "Remove both fill",
          "Add infinite"],
         "Missing stagger variable.", "Set --i."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson13(b, L):
    idx = 12
    # -- output: clamp evaluation
    for i in range(9):
        viewport = [320, 600, 1000, 1600, 480, 800, 1280, 2000, 375][i % 9]
        # clamp(1rem, 4vw, 2rem), root 16px
        preferred = viewport * 4 / 100
        value = max(16, min(preferred, 32))
        code = "h1 { font-size: clamp(1rem, 4vw, 2rem); }"
        correct, wrong = num_options(value, deltas=(4, -4, 8, -8))
        b.output(L, "out-clamp", code, correct, wrong,
                 f"Preferred size is 4vw = {preferred:g}px, clamped "
                 f"between 16px (1rem) and 32px (2rem).",
                 "Evaluate preferred, then clamp.", df(idx, i),
                 text=f"At a viewport {viewport}px wide with root "
                      "font-size 16px, what is the computed font-size?")
    # -- output: :has matching
    for i in range(8):
        doms = [
            El("div", "Wrapper", children=[
                El("article", "CardA", classes=["card"], children=[
                    El("img", "Photo"), El("p", "TextA")]),
                El("article", "CardB", classes=["card"], children=[
                    El("p", "TextB")]),
                El("article", "CardC", classes=["card"], children=[
                    El("img", "Icon"), El("p", "TextC")]),
            ]),
        ]
        selectors = [
            (".card:has(> img)", [".card", ".card:has(> p)", "img"]),
            (".card:not(:has(img))", [".card:has(img)", ".card", "p"]),
            ("div:has(.card)", ["div", ".card", "div:has(> img)"]),
            (".card:has(+ .card)", [".card", ".card:last-child",
                                    ".card + .card"]),
        ]
        sel, wrong = selectors[i % 4]
        root = doms[0]
        # vary labels per i to avoid duplicate code
        for el in root.walk():
            if el.label.startswith("Card"):
                el.label = el.label + str(i)
        out_match(b, L, "out-has", root, sel, wrong,
                  ":has() matches an element based on its descendants/"
                  "siblings — a parent selector.",
                  "Look inside/around each candidate.", df(idx, i + 2))
    # -- output: container query matching
    for i in range(8):
        container_w = [300, 500, 700, 900, 350, 650, 750, 1000][i % 8]
        viewport_w = [1200, 400, 1200, 500][i % 4]
        applies = container_w >= 600
        code = (".sidebar { container-type: inline-size; "
                f"width: {container_w}px; }}\n"
                "@container (min-width: 600px) {\n"
                "  .card { display: grid; grid-template-columns: 1fr 1fr; }\n"
                "}\n"
                f"/* viewport {viewport_w}px wide */")
        correct = "Applies: card is two columns" if applies else \
            "Does not apply: card keeps base layout"
        wrong = ["Does not apply: card keeps base layout" if applies
                 else "Applies: card is two columns",
                 "Depends on viewport width",
                 "Syntax error"]
        b.output(L, "out-container-query", code, correct,
                 D(correct, wrong),
                 "Container queries respond to the container's size, not "
                 "the viewport.",
                 "Container width decides.", df(idx, i + 4),
                 text="Does the container query apply?")
    # -- output: cqw units / min-max functions
    for i in range(8):
        variant = i % 4
        if variant == 0:
            container = [400, 800, 600, 1000][i % 4]
            value = container * 5 // 100
            code = (f"/* container width {container}px, "
                    f"container-type: inline-size */\n"
                    f".title {{ font-size: 5cqw; }}")
            correct, wrong = num_options(value, deltas=(5, -5, 10, -10))
            expl = "1cqw is 1% of the container's inline size."
            text = "What is the computed font-size?"
        elif variant == 1:
            code = ".box { width: min(90%, 600px); }\n/* container 800px */"
            correct, wrong = num_options(600)
            expl = "min() picks the smaller: 90% of 800 = 720, so 600px wins."
            text = "What is the used width?"
        elif variant == 2:
            code = ".box { width: max(300px, 50%); }\n/* container 500px */"
            correct, wrong = num_options(300)
            expl = "max() picks the larger: 50% of 500 = 250, so 300px wins."
            text = "What is the used width?"
        else:
            code = ("h1 { font-size: clamp(2rem, 1rem + 3vw, 4rem); }\n"
                    "/* viewport 1000px, root 16px */")
            # preferred = 16 + 30 = 46, clamp 32..64 -> 46
            correct, wrong = num_options(46, deltas=(6, -6, 14, -14))
            expl = "Preferred = 1rem + 3vw = 16 + 30 = 46px, within " \
                   "32-64px bounds."
            text = "What is the computed font-size?"
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-math-functions", code, correct, wrong, expl,
                 "Evaluate each argument.", df(idx, i + 1), text=text)
    # -- mc: modern features
    rows = [
        ("@container", "styles based on a container's size/state",
         ["viewport size", "element's own size for itself",
          "print output"]),
        (":has()", "parent/relational selector based on descendants or siblings",
         ["hover state", "has class check only",
          "attribute presence"]),
        ("clamp(min, preferred, max)", "fluid value bounded between min and max",
         ["fixed value", "media query shorthand",
          "animation timing"]),
        ("container-type: inline-size", "establishes a query container for inline size",
         ["makes element a flex container", "sets width",
          "enables media queries"]),
        ("cqw units", "1% of container inline size",
         ["1% of viewport width", "character width",
          "column width"]),
        ("nesting (&)", "nested rules referencing the parent selector",
         ["comment syntax", "variable definition",
          "media query"]),
        (":is() / :where()", "selector list grouping; :where has zero specificity",
         ["pseudo-elements", "attribute selectors",
          "combinators"]),
        ("@layer", "cascade layers controlling rule priority order",
         ["z-index layers", "image layers",
          "font layers"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-modern", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Modern CSS vocabulary.", df(idx, i))
    # -- mc pick
    goals = [
        ("component that adapts in sidebar vs main content",
         "container queries on the component wrapper",
         ["viewport media queries", "JavaScript resize observer as first choice",
          "fixed sizes"]),
        ("card layout changes when it contains an image",
         ".card:has(> img) { ... }",
         [".card img { } styling the card", "JavaScript class toggle only",
          ".card + img { }"]),
        ("fluid type without breakpoints",
         "font-size: clamp(1rem, 0.5rem + 2vw, 2rem)",
         ["font-size: 4vw alone (unbounded)",
          "media queries every 100px", "font-size: 16px fixed"]),
        ("form field with error styling when input invalid",
         ".field:has(:invalid) { ... } or :user-invalid on input",
         [".field:invalid on the div", "JavaScript only",
          "input + label order hacks"]),
        ("spacing that scales with container",
         "cqw units or clamp() with container-relative preferred value",
         ["vw units always", "px fixed", "em compounding"]),
        ("grouping selectors with low specificity",
         ":where(.card, .panel) p { ... }",
         ["#card p, #panel p", ".card.card p",
          "!important"]),
        ("highlighting a label when its checkbox is checked",
         "label:has(:checked) { ... }",
         ["input:checked + label only when adjacent as the sole pattern",
          "label:checked", "JavaScript class only"]),
        ("named container for a specific region",
         "container-name: sidebar; @container sidebar (min-width: ...)",
         ["id selector in @media", "class in @container as name syntax",
          "container-type: name"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-modern", f"Best modern CSS for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Container/relational/fluid tools.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-modern-facts", [
        ("An element cannot query its own size with container queries because…",
         "queries apply to descendants of the container, avoiding circularity",
         ["it can with container-type: size on itself",
          "only with JavaScript", "only in print"]),
        ("container-type: inline-size side effect:",
         "inline size containment: element's width can't depend on contents in that axis",
         ["height collapses always", "display becomes block",
          "children hidden"]),
        (":has() specificity is…",
         "that of its most specific argument",
         ["zero", "always ID level", "class level always"]),
        ("clamp() with min greater than max…",
         "resolves to the min value (max is ignored)",
         ["invalid", "resolves to max", "average"]),
        ("Nesting & refers to…",
         "the parent selector in nested rules",
         ["and operator", "variable", "comment"]),
        ("Style queries @container style(--theme: dark) test…",
         "custom property values on the container",
         ["computed colors", "media features",
          "class names"]),
        ("cqmin/cqmax units are…",
         "smaller/larger of container inline/block size percentages",
         ["viewport units", "font units", "grid units"]),
        ("Baseline status of container queries/:has/clamp:",
         "widely supported in modern browsers (2023+)",
         ["experimental only", "Safari only",
          "removed from spec"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Same card component in a 300px sidebar and 900px main area. "
         "Responsive strategy?",
         "Container queries so the card adapts to its slot",
         ["Viewport breakpoints", "Two card components",
          "JavaScript measuring"]),
        ("Fluid heading gets huge on ultrawide monitors. Bound it with…",
         "clamp() maximum",
         ["max-width on h1 as font bound", "media query only",
          "overflow hidden"]),
        ("Parent needs styling when a child is focused. Selector?",
         ":focus-within (or :has(:focus))",
         [":focus on parent alone", ":hover",
          "JavaScript focus class only"]),
        ("Table row highlights when its checkbox is checked: use…",
         "tr:has(:checked)",
         ["tr:checked", "input:checked ~ tr",
          "JavaScript row class only"]),
        ("Container query not applying: checklist?",
         "container-type set on ancestor? Query targets descendants? Size threshold met?",
         ["Add !important", "Viewport meta",
          "z-index"]),
        ("clamp preferred value in vw only can zoom poorly for accessibility; "
         "better preferred term?",
         "rem + vw combination so text scales with user font settings",
         ["px only", "vw only larger", "ch units"]),
        ("Empty state styling when a list has no items: selector?",
         ".list:not(:has(> li)) or :empty",
         [".list:empty always matches with whitespace text",
          "li:none", "JavaScript count only"]),
    ])
    # -- tf
    b.truths(L, "tf-modern", [
        ("Container queries respond to container size, not viewport.", True,
         "Component-level responsiveness.", "Container size.", 3),
        (":has() can select a parent based on children.", True,
         "Relational selector.", "Parent selection.", 3),
        ("clamp() bounds a fluid value between min and max.", True,
         "Fluid with limits.", "Bounded fluid.", 2),
        ("An element can container-query its own size.", False,
         "Descendants query the container.", "Descendants only.", 3),
        (":where() adds zero specificity.", True,
         "Weightless grouping.", "Zero weight.", 3),
        ("cqw is relative to viewport width.", False,
         "Relative to container inline size.", "Container units.", 3),
        (":has() specificity comes from its argument.", True,
         "Most specific argument.", "Argument specificity.", 3),
        ("Nesting is native CSS in modern browsers.", True,
         "Baseline nesting support.", "Native nesting.", 3),
    ])
    # -- bug
    bugs = [
        (".card { container-type: inline-size; } @container (min-width: 600px) { .card { display: grid; } }",
         "Container queries style descendants, not the container itself; wrap the card or query an ancestor container",
         ["Add !important", "Quote card", "Use @media instead as identical"],
         "Self-query circularity.", "Descendants only."),
        (".card:has(img) { padding: 0; } /* also matches cards with nested avatar images deep inside */",
         "Scope with child combinator: .card:has(> img)",
         ["Remove :has", "Quote img", "Add z-index"],
         "Descendant versus child scope.", "Child combinator."),
        ("h1 { font-size: clamp(2rem, 5vw, 1rem); }",
         "Min exceeds max; clamp resolves to min — swap to clamp(1rem, 5vw, 2rem)",
         ["Quote clamp", "Remove vw", "Add media query"],
         "Bounds reversed.", "Min below max."),
        ("@container (min-width: 600px) { .card { display: grid; } } /* no container defined */",
         "Define container-type: inline-size on an ancestor",
         ["Add display: grid to ancestor", "Quote container",
          "Use @media as the container fix"],
         "No query container.", "Establish container."),
        (".title { font-size: 5cqw; } /* no container ancestor */",
         "cqw falls back to small viewport units without a container; define a container for intended behavior",
         ["cqw invalid", "Quote 5cqw", "Use px"],
         "Fallback unit behavior.", "Container needed."),
        (".card { &:hover { background: gray; } .title { color: navy; } }",
         "Nothing is wrong; native nesting with &",
         ["Nesting requires Sass", "& invalid",
          "Hover can't nest"],
         "Valid native nesting.", "Verify before fixing."),
        (":where(#hero) p { color: red; } p { color: blue; } /* red loses */",
         ":where zero specificity ties with p; later rule wins — reorder or use :is",
         ["Add !important as only fix", "Quote red",
          "Remove p rule"],
         "Zero-weight wrapper.", "Where is weightless."),
        (".field:has(:invalid) { border-color: red; } /* shows errors before user types */",
         "Use :user-invalid so errors show after interaction",
         ["Remove :has", "Quote invalid", "Add novalidate as styling fix"],
         "Premature error styling.", "user-invalid timing."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson14(b, L):
    idx = 13
    # -- output: logical mapping LTR/RTL
    for i in range(9):
        direction = ["ltr", "rtl"][i % 2]
        prop, ltr_side, rtl_side = [
            ("margin-inline-start", "left", "right"),
            ("padding-inline-end", "right", "left"),
            ("inset-inline-start", "left", "right"),
            ("border-inline-end", "right border", "left border"),
        ][i % 4]
        correct_side = ltr_side if direction == "ltr" else rtl_side
        wrong_side = rtl_side if direction == "ltr" else ltr_side
        code = (f"/* dir=\"{direction}\" document, horizontal writing */\n"
                f".box {{ {prop}: {8 + i * 4}px; }}")
        correct = f"Applies to the {correct_side}"
        wrong = [f"Applies to the {wrong_side}", "Applies to the top",
                 "Applies to both sides"]
        b.output(L, "out-logical-mapping", code, correct,
                 D(correct, wrong),
                 "Inline start/end follow text direction: LTR start=left, "
                 "RTL start=right.",
                 "Start follows reading direction.", df(idx, i),
                 text="Which physical side does this affect?")
    # -- output: logical shorthand expansion
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ".box { margin-inline: 10px 20px; } /* dir=ltr */"
            correct, wrong = ("margin-left: 10px; margin-right: 20px",
                              ["margin-left: 20px; margin-right: 10px",
                               "margin-top: 10px; margin-bottom: 20px",
                               "All margins 10px"])
            expl = "margin-inline: start end; LTR start is left."
        elif variant == 1:
            code = ".box { padding-block: 8px 16px; }"
            correct, wrong = ("padding-top: 8px; padding-bottom: 16px (horizontal writing)",
                              ["padding-left: 8px; padding-right: 16px",
                               "All padding 8px",
                               "padding-bottom: 8px; padding-top: 16px"])
            expl = "Block axis is vertical in horizontal writing modes."
        elif variant == 2:
            code = ".box { inset-inline: 0 auto; } /* dir=rtl */"
            correct, wrong = ("right: 0; left: auto (inline-start is right in RTL)",
                              ["left: 0; right: auto",
                               "top: 0; bottom: auto",
                               "Both sides 0"])
            expl = "Inset inline start maps to right in RTL."
        else:
            code = ".box { margin-block: 24px; }"
            correct, wrong = ("margin-top and margin-bottom: 24px",
                              ["margin-left/right: 24px",
                               "All margins 24px",
                               "margin-top only"])
            expl = "Single value sets both block sides."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-logical-shorthand", code, correct,
                 D(correct, wrong), expl,
                 "Inline = reading direction; block = stacking direction.",
                 df(idx, i + 2), text="What physical properties result?")
    # -- output: text-align start/end, float inline
    for i in range(8):
        direction = ["ltr", "rtl"][i % 2]
        variant = i % 4
        if variant == 0:
            code = (f".{['intro-text', 'article-lead'][i // 4]} "
                    "{ text-align: start; }")
            correct = "Left-aligned" if direction == "ltr" else "Right-aligned"
            wrong = ["Right-aligned" if direction == "ltr" else "Left-aligned",
                     "Centered", "Justified"]
            expl = "start aligns to inline-start side."
        elif variant == 1:
            code = (f".{['caption-text', 'footer-note'][i // 4]} "
                    "{ text-align: end; }")
            correct = "Right-aligned" if direction == "ltr" else "Left-aligned"
            wrong = ["Left-aligned" if direction == "ltr" else "Right-aligned",
                     "Centered", "Justified"]
            expl = "end aligns to inline-end side."
        elif variant == 2:
            code = (f".{['avatar-icon', 'badge-icon'][i // 4]} "
                    "{ float: inline-start; }")
            correct = "Floats left" if direction == "ltr" else "Floats right"
            wrong = ["Floats right" if direction == "ltr" else "Floats left",
                     "Floats top", "Invalid value"]
            expl = "float: inline-start follows direction (modern support)."
        else:
            code = (f".{['card', 'panel'][i // 4]} "
                    f"{{ border-start-start-radius: {4 + i}px; }}")
            correct = ("Top-left corner rounded" if direction == "ltr"
                       else "Top-right corner rounded")
            wrong = ["Top-right corner rounded" if direction == "ltr"
                     else "Top-left corner rounded",
                     "All corners rounded", "Bottom-left rounded"]
            expl = "start-start = block-start + inline-start corner."
        b.output(L, "out-logical-align", code, correct, D(correct, wrong),
                 expl, "Start/end follow direction.", df(idx, i + 4),
                 text=f"In a dir={direction} document, what is the "
                      "physical result?")
    # -- output: writing-mode effects
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".label { writing-mode: vertical-rl; }")
            correct, wrong = ("Text runs top-to-bottom, lines progress right-to-left",
                              ["Text rotated 90 degrees as a block",
                               "Text bottom-to-top",
                               "Horizontal text, right-aligned"])
            expl = "vertical-rl: inline direction is vertical."
        elif variant == 1:
            code = (".box { writing-mode: vertical-rl; "
                    "margin-inline-start: 16px; }")
            correct, wrong = ("Margin at the top (inline-start is top in vertical-rl)",
                              ["Margin at left", "Margin at right",
                               "Margin at bottom"])
            expl = "Logical sides rotate with writing mode."
        elif variant == 2:
            code = (".box { inline-size: 200px; block-size: 100px; }\n"
                    "/* horizontal writing */")
            correct, wrong = ("width: 200px; height: 100px",
                              ["width: 100px; height: 200px",
                               "Both 200px", "Invalid properties"])
            expl = "inline-size = width in horizontal writing."
        else:
            code = ("p { direction: rtl; unicode-bidi: embed; }\n"
                    "/* Arabic text with embedded English/numbers */")
            correct, wrong = ("RTL base direction with bidi algorithm ordering embedded runs",
                              ["Text mirrored letter by letter",
                               "English text reversed",
                               "Numbers move to line start always"])
            expl = "Bidi algorithm orders mixed-direction runs; direction "
            expl += "sets base direction."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-writing-mode", code, correct, D(correct, wrong),
                 expl, "Axes follow writing mode.", df(idx, i + 1),
                 text="What is the result?")
    # -- mc: logical properties
    rows = [
        ("margin-inline-start", "margin at the start of the inline axis (left in LTR, right in RTL)",
         ["always left margin", "top margin", "both inline margins"]),
        ("padding-block", "padding on block-start and block-end (top/bottom in horizontal)",
         ["left/right padding", "all padding", "inline padding"]),
        ("inline-size", "size along inline axis (width in horizontal writing)",
         ["height", "font size", "container width"]),
        ("inset-inline-end", "offset from inline-end side",
         ["always right offset", "bottom offset", "z-index"]),
        ("text-align: start", "align to inline-start (left LTR, right RTL)",
         ["always left", "center", "justify"]),
        ("border-inline", "borders on inline-start and inline-end sides",
         ["top/bottom borders", "all borders", "outline"]),
        ("max-inline-size", "maximum inline size (max-width in horizontal)",
         ["max-height", "line length in characters only",
          "container max"]),
        ("scroll-margin-block-start", "scroll snap margin at block start",
         ["page margin", "inline margin", "scrollbar width"]),
    ]
    for i, (prop, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-logical-props", f"{prop} means…", correct, wrong,
             f"{prop}: {correct}.", "Flow-relative, not physical.",
             df(idx, i))
    # -- mc pick
    goals = [
        ("layout that mirrors correctly in Arabic/Hebrew",
         "Logical properties (margin-inline-start, inset-inline, text-align: start) plus dir attribute",
         ["Physical left/right with RTL override stylesheet duplicating everything",
          "transform: scaleX(-1) on body", "float: right everywhere"]),
        ("icon before label in both directions",
         "Flex row (direction-aware) with gap; order follows dir",
         ["float: left icon", "absolute left icon",
          "margin-right on icon"]),
        ("back arrow that flips in RTL",
         "Use inline-start positioning and flip icon via [dir=rtl] transform or logical asset",
         ["Same arrow both directions always",
          "Rotate 90 degrees", "Hide in RTL"]),
        ("text alignment following language",
         "text-align: start",
         ["text-align: left always", "text-align: justify",
          "direction: ltr forced"]),
        ("vertical Japanese text",
         "writing-mode: vertical-rl",
         ["transform: rotate(90deg) as text layout",
          "letter-spacing vertical", "flex-direction: column alone"]),
        ("numbers/dates inside RTL sentences",
         "Bidi controls: <bdi> element or unicode-bidi: isolate for embedded runs",
         ["Reverse the string in JS", "direction: ltr on whole paragraph",
          "Remove numbers"]),
        ("padding that adapts to writing mode",
         "padding-inline / padding-block",
         ["padding-left/right physical", "margin auto",
          "gap"]),
        ("drawer sliding from the start side",
         "inset-inline-start: 0 with translate based on direction",
         ["left: 0 always", "right: 0 always",
          "float: inline-start for fixed drawer"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-logical", f"Best approach for {goal}?", correct,
             wrong, f"The approach: {correct}.",
             "Flow-relative design.", df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-i18n-facts", [
        ("dir=\"rtl\" on html…",
         "sets base direction; layout, alignment, and logical properties follow",
         ["translates text", "mirrors images",
          "changes font automatically"]),
        ("Flexbox row direction in RTL…",
         "main-start is right; items lay out right-to-left automatically",
         ["still left-to-right", "requires row-reverse",
          "breaks gap"]),
        ("Grid column 1 in RTL is…",
         "the rightmost column (inline-start side)",
         ["leftmost always", "center", "undefined"]),
        ("Icons with directional meaning (arrows, progress) in RTL…",
         "should mirror; non-directional icons (search, play in some contexts) need judgment",
         ["never mirror", "always mirror everything including logos",
          "rotate 180"]),
        ("text-align: left in an RTL page…",
         "stays physically left, often wrong for body text; start is preferred",
         ["becomes right", "invalid", "centers"]),
        ("Logical properties support is…",
         "Baseline in modern browsers",
         ["experimental", "Safari only", "removed"]),
        ("lang attribute matters for…",
         "hyphenation, quotes, font selection, screen reader pronunciation",
         ["layout direction alone", "colors", "media queries"]),
        ("hyphens: auto requires…",
         "lang attribute for correct dictionary",
         ["text-align: justify only", "word-break",
          "overflow hidden"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("An English-designed dashboard must ship in Arabic. First step?",
         "Set dir=rtl/lang=ar and audit physical properties to logical ones",
         ["Translate strings only", "Mirror screenshots",
          "scaleX(-1) the app"]),
        ("A progress bar fills left-to-right in RTL version. Expected?",
         "Fill from inline-start (right) in RTL for reading-direction consistency",
         ["Always left-to-right", "Fill from center",
          "Hide progress"]),
        ("Phone numbers render scrambled inside Arabic text. Fix?",
         "Wrap in <bdi> or unicode-bidi: isolate; keep number LTR",
         ["Reverse digits", "Remove spaces",
          "direction: rtl on number"]),
        ("Sidebar border on the wrong side in RTL because border-right was "
         "used. Replace with…",
         "border-inline-end",
         ["border-left in RTL stylesheet duplication",
          "outline", "box-shadow only"]),
        ("Carousel next/prev buttons: in RTL, 'next' visually points…",
         "left (forward is leftward in RTL)",
         ["right always", "up", "same as LTR"]),
        ("Form labels align left in RTL form. Change to…",
         "text-align: start",
         ["text-align: right hardcoded for all languages",
          "float: right", "direction: ltr"]),
        ("Vertical text label for a chart axis: use…",
         "writing-mode: vertical-rl (or rotate transform for pure decoration)",
         ["letter-spacing", "flex column letters",
          "text-align: vertical"]),
    ])
    # -- tf
    b.truths(L, "tf-logical", [
        ("margin-inline-start is right margin in RTL.", True,
         "Start follows direction.", "Start = right in RTL.", 3),
        ("Logical properties adapt to writing mode and direction.", True,
         "Flow-relative sizing/spacing.", "Flow-relative.", 3),
        ("Flex row automatically reverses in RTL.", True,
         "Main-start follows direction.", "Direction-aware flex.", 3),
        ("text-align: start equals left in RTL.", False,
         "Start is right in RTL.", "Start follows text.", 3),
        ("dir attribute should be set for RTL languages.", True,
         "Base direction declaration.", "Declare direction.", 2),
        ("All icons should mirror in RTL.", False,
         "Only directional icons mirror.", "Directional only.", 3),
        ("block axis is vertical in horizontal writing modes.", True,
         "Blocks stack vertically.", "Block = stacking.", 3),
        ("Physical properties are banned in modern CSS.", False,
         "They remain valid; logical preferred for i18n.",
         "Valid but less adaptive.", 3),
    ])
    # -- bug
    bugs = [
        (".item { margin-left: 16px; } /* icon spacing breaks in RTL */",
         "Use margin-inline-start: 16px (or flex gap)",
         ["Add [dir=rtl] margin-right duplicate as the scalable fix",
          "Quote 16px", "Remove margin"],
         "Physical property doesn't flip.", "Logical spacing."),
        ("html { direction: rtl; } /* Arabic page, lang missing */",
         "Set lang=\"ar\" dir=\"rtl\" in HTML for semantics, fonts, and screen readers",
         ["CSS direction alone is complete",
          "Add text-align: right everywhere",
          "Quote rtl"],
         "Direction belongs in markup.", "lang plus dir."),
        (".drawer { position: fixed; left: 0; } /* expected start side in RTL */",
         "Use inset-inline-start: 0",
         ["right: 0 always", "float: left",
          "Quote left"],
         "Physical inset.", "Logical inset."),
        ("p { text-align: left; } /* RTL article text */",
         "Use text-align: start",
         ["text-align: right for all languages",
          "direction: ltr", "Quote left"],
         "Physical alignment.", "Start alignment."),
        (".arrow { transform: scaleX(-1); } /* applied in both LTR and RTL */",
         "Flip only under [dir=\"rtl\"] for directional icons",
         ["Rotate 180deg", "Remove transform in RTL as the flip",
          "Quote scaleX"],
         "Direction-conditional mirroring.", "Flip in RTL only."),
        (".box { margin-inline: 10px 20px; padding-block: 8px; }",
         "Nothing is wrong; logical shorthands",
         ["margin-inline invalid", "padding-block needs two values",
          "Units missing"],
         "Valid logical CSS.", "Verify before fixing."),
        (".phone { direction: ltr; } /* inside RTL sentence, still scrambled */",
         "Add unicode-bidi: isolate (or <bdi>) so the run is isolated",
         ["Reverse the number", "text-align: left",
          "Quote ltr"],
         "Bidi isolation needed.", "Isolate the run."),
        (".label { writing-mode: vertical-rl; margin-left: 8px; }",
         "Use logical margins (margin-inline/block) that follow the rotated axes",
         ["Quote vertical-rl", "Remove writing-mode",
          "Add float"],
         "Physical margin in vertical mode.", "Logical margins."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


def lesson15(b, L):
    idx = 14
    # -- output: layer order winner
    for i in range(9):
        c1, c2 = COLORS[i % 10], COLORS[(i + 4) % 10]
        variant = i % 4
        if variant == 0:
            code = (f"@layer base, components, utilities;\n"
                    f"@layer components {{ .btn {{ color: {c1}; }} }}\n"
                    f"@layer utilities {{ .btn {{ color: {c2}; }} }}")
            correct, wrong = c2, [c1, "black", "mixed"]
            expl = "Later layers win over earlier layers for normal " \
                   "declarations, regardless of specificity."
        elif variant == 1:
            code = (f"@layer components {{ #hero .btn {{ color: {c1}; }} }}\n"
                    f"@layer utilities {{ .btn {{ color: {c2}; }} }}\n"
                    f"@layer components, utilities;")
            correct, wrong = c2, [c1, "black", "ID always wins"]
            expl = "Layer order beats specificity: utilities layer is " \
                   "later, so its low-specificity rule wins."
        elif variant == 2:
            code = (f"@layer utilities {{ .btn {{ color: {c1}; }} }}\n"
                    f".btn {{ color: {c2}; }} /* unlayered */")
            correct, wrong = c2, [c1, "black", "layered wins"]
            expl = "Unlayered normal styles beat layered styles."
        else:
            code = (f"@layer base, utilities;\n"
                    f"@layer base {{ .btn {{ color: {c1} !important; }} }}\n"
                    f"@layer utilities {{ .btn {{ color: {c2} !important; }} }}")
            correct, wrong = c1, [c2, "black", "later layer wins"]
            expl = "For !important, layer order reverses: earlier layers win."
        b.output(L, "out-layer-winner", code, correct, D(correct, wrong),
                 expl, "Layer order, then specificity.", df(idx, i),
                 text="What color wins?")
    # -- output: token architecture
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (":root {\n  --blue-600: #2563eb;\n"
                    "  --color-action: var(--blue-600);\n"
                    "  --button-bg: var(--color-action);\n}\n"
                    ".btn { background: var(--button-bg); }")
            correct, wrong = ("#2563eb via primitive -> semantic -> component token chain",
                              ["Invalid chained variables",
                               "Blue-600 name only",
                               "Transparent"])
            expl = "Token tiers: primitive palette, semantic role, " \
                   "component token."
        elif variant == 1:
            code = (":root { --space-unit: 4px; }\n"
                    ".card { padding: calc(var(--space-unit) * 4); "
                    "gap: calc(var(--space-unit) * 2); }")
            correct, wrong = ("padding 16px, gap 8px",
                              ["padding 4px, gap 2px",
                               "padding 8px, gap 16px",
                               "Invalid calc"])
            expl = "Spacing scale from a base unit."
        elif variant == 2:
            code = ("[data-theme=\"dark\"] { --surface: #111; "
                    "--text: #eee; }\n"
                    ".card { background: var(--surface); "
                    "color: var(--text); }")
            correct, wrong = ("Semantic tokens swap values; component CSS unchanged",
                              ["Component rules duplicated",
                               "Colors invert automatically",
                               "Invalid attribute selector"])
            expl = "Semantic tokens enable theming without component changes."
        else:
            code = (":root { --font-size-base: 16px; "
                    "--font-size-lg: calc(var(--font-size-base) * 1.25); }\n"
                    "h2 { font-size: var(--font-size-lg); }")
            correct, wrong = ("20px", ["16px", "25px", "Invalid"])
            expl = "Type scale derived from base token."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-tokens", code, correct, D(correct, wrong),
                 expl, "Token tiers and derivation.", df(idx, i + 2),
                 text="What is the result?")
    # -- output: layer + specificity interaction
    for i in range(8):
        variant = i % 4
        c1, c2 = COLORS[(i + 1) % 10], COLORS[(i + 5) % 10]
        if variant == 0:
            code = (f"@layer reset, base, components;\n"
                    f"@layer base {{ a {{ color: {c1}; }} }}\n"
                    f"@layer components {{ .link {{ color: {c2}; }} }}")
            correct, wrong = c2, [c1, "blue", "black"]
            expl = "Components layer after base wins."
        elif variant == 1:
            code = (f"@import url('framework.css') layer(framework);\n"
                    f"@layer framework, app;\n"
                    f"@layer app {{ .btn {{ color: {c1}; }} }}\n"
                    f"/* framework .btn color: {c2} */")
            correct, wrong = c1, [c2, "black", "import order decides"]
            expl = "Imported framework styles in an earlier layer lose to " \
                   "app layer — predictable overrides without specificity wars."
        elif variant == 2:
            code = (f"@layer utilities {{ .text-red {{ color: {c1}; }} }}\n"
                    f"@layer components {{ .card .title {{ color: {c2}; }} }}\n"
                    f"@layer components, utilities;")
            correct, wrong = c1, [c2, "black", "higher specificity wins"]
            expl = "Utility layer last wins despite lower specificity — " \
                   "the point of layering utilities last."
        else:
            code = (f".btn {{ color: {c1}; }} /* unlayered legacy */\n"
                    f"@layer components {{ .btn {{ color: {c2}; }} }}")
            correct, wrong = c1, [c2, "black", "layered wins"]
            expl = "Unlayered legacy styles beat layered ones; migration " \
                   "must layer or remove them."
        b.output(L, "out-layer-specificity", code, correct,
                 D(correct, wrong), expl,
                 "Layers before specificity.", df(idx, i + 4),
                 text="What color wins?")
    # -- output: design token naming / scale
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (":root { --color-text-primary: #111; "
                    "--color-text-secondary: #555; }\n"
                    "p { color: var(--color-text-secondary); }")
            correct, wrong = ("#555 (semantic secondary text token)",
                              ["#111", "Invalid name", "Transparent"])
            expl = "Semantic naming by role, not appearance."
        elif variant == 1:
            code = (":root { --radius-sm: 4px; --radius-md: 8px; "
                    "--radius-lg: 16px; }\n"
                    ".card { border-radius: var(--radius-lg); }")
            correct, wrong = ("16px", ["4px", "8px", "Invalid"])
            expl = "Radius scale tokens."
        elif variant == 2:
            code = ("@layer tokens, base, components, utilities;\n"
                    "@layer tokens { :root { --brand: teal; } }")
            correct, wrong = ("Token layer first; later layers can override tokens if redefined",
                              ["Tokens layer wins over utilities",
                               "Invalid layer name",
                               "Variables can't be layered"])
            expl = "Layer order declared up front governs all rules."
        else:
            code = (":root { --shadow-card: 0 2px 8px rgb(0 0 0 / 0.1); }\n"
                    ".card { box-shadow: var(--shadow-card); }")
            correct, wrong = ("Card gets the token shadow",
                              ["Invalid multi-value variable",
                               "Shadow needs separate variables",
                               "Transparent shadow"])
            expl = "Tokens can hold complex values."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-token-system", code, correct, D(correct, wrong),
                 expl, "Semantic token architecture.", df(idx, i + 1),
                 text="What is the result?")
    # -- mc: layers/tokens facts
    rows = [
        ("@layer order declaration", "first mention order defines layer priority (later wins for normal rules)",
         ["alphabetical order", "specificity order", "file size order"]),
        ("Unlayered styles", "beat layered normal styles",
         ["lose to all layers", "are invalid with layers",
          "apply first"]),
        ("!important in layers", "reverses layer order: earlier layers win",
         ["later layers still win", "important ignored in layers",
          "unlayered important loses to layered normal"]),
        ("Design tokens", "named design decisions (color/space/type) as variables",
         ["CSS classes", "image assets", "media queries"]),
        ("Semantic tokens", "named by role (--color-action) not raw value (--blue-600)",
         ["named by hex", "component-specific only",
          "generated classes"]),
        ("Primitive tokens", "raw palette/scale values feeding semantic tokens",
         ["role names", "component styles", "utilities"]),
        ("@import layer()", "imports a stylesheet into a named cascade layer",
         ["imports fonts", "creates z-index layer",
          "invalid syntax"]),
        ("Utility layer last", "utilities override components predictably without !important",
         ["utilities should be first", "utilities need IDs",
          "layers don't affect utilities"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-layer-facts", f"{term}: which statement is true?",
             correct, wrong, f"{term}: {correct}.",
             "Cascade layer rules.", df(idx, i))
    # -- mc pick architecture
    goals = [
        ("overriding a CSS framework predictably",
         "Import framework into an early layer; app styles in later layers",
         ["Higher specificity selectors everywhere",
          "!important on overrides", "Inline styles"]),
        ("theming with tokens",
         "Semantic tokens redefined per theme; components reference tokens",
         ["Duplicate component CSS per theme",
          "Filter invert", "Sass variables for runtime themes"]),
        ("utility classes that always win over components",
         "Utilities in the last cascade layer",
         ["Utilities with !important everywhere",
          "Utilities first in file", "ID utilities"]),
        ("migrating legacy CSS to layers",
         "Wrap legacy in an early layer or expect unlayered styles to beat layered ones",
         ["Add layers and ignore legacy",
          "Delete legacy", "!important everything"]),
        ("spacing consistency",
         "Spacing scale tokens (4px base multiples) used via var/calc",
         ["Random px values", "em everywhere",
          "margin utilities only"]),
        ("component API for consumers",
         "Documented custom properties + layer order contract",
         ["Deep selector overrides", "Forking CSS",
          "Global resets"]),
        ("reset styles that components can override",
         "Reset in the earliest layer",
         ["Reset unlayered last", "Reset with !important",
          "No reset ever"]),
        ("dark mode token swap",
         "Redefine semantic tokens under prefers-color-scheme/data-theme",
         ["Redefine primitive palette per component",
          "Invert filter", "Duplicate utilities"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-architecture", f"Best architecture for {goal}?",
             correct, wrong, f"The architecture: {correct}.",
             "Layers plus tokens.", df(idx, i + 3))
    # -- mc facts 2
    b.facts(L, "mc-architecture-facts", [
        ("Cascade layers solve…",
         "specificity wars by making rule priority explicit by origin group",
         ["layout", "animation", "font loading"]),
        ("Anonymous layers @layer { }…",
         "create a layer at that position; can't be referenced later by name",
         ["are invalid", "merge with first layer",
          "beat unlayered"]),
        ("Nested layers @layer components { @layer button {} }…",
         "create sublayer ordering within the parent layer",
         ["invalid", "flatten to utilities",
          "reverse order"]),
        ("Token naming --color-action-hover is…",
         "semantic + state naming, scalable across themes",
         ["primitive naming", "component naming only",
          "invalid dashes"]),
        ("Style Dictionary / token pipelines…",
         "generate platform outputs (CSS vars, iOS, Android) from one token source",
         ["compile Sass only", "minify CSS",
          "generate HTML"]),
        ("Specificity inside a layer still matters…",
         "when competing rules are in the same layer",
         ["never", "only with IDs", "only unlayered"]),
        ("@layer statement without block…",
         "declares layer order without adding rules",
         ["invalid", "creates empty rules",
          "resets layers"]),
        ("Component tokens (--button-bg) allow…",
         "per-component theming without touching semantic tokens",
         ["global rebrand only", "no theming",
          "selector nesting"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Utilities stopped overriding components after adopting layers. "
         "Likely cause?",
         "Utilities layer declared before components, or components unlayered",
         ["Utilities need !important", "Specificity too low in same layer as the only cause",
          "Browser bug"]),
        ("Framework overrides require escalating specificity. Layer fix?",
         "Put framework in earliest layer; overrides win by layer order",
         ["More IDs", "Inline styles", "Duplicate rules"]),
        ("Rebrand changes one hex in 200 files. Token fix?",
         "Single primitive token feeding semantic tokens",
         ["Find/replace discipline", "Sass variable only for runtime",
          "Utility classes per color"]),
        ("Dark theme text unreadable on cards. Token audit?",
         "Components using primitive colors instead of semantic surface/text tokens",
         ["Layer order", "Specificity", "Font size"]),
        ("A reset with * margin 0 in unlayered CSS beats layered component "
         "margins. Why?",
         "Unlayered normal styles beat layered styles",
         ["Universal selector specificity", "Reset order",
          "Margin inheritance"]),
        ("Team debates !important utilities versus layers. Layer advantage?",
         "Predictable order without importance escalation; important reverses layers if needed",
         ["Layers are faster to parse", "Utilities become IDs",
          "No advantage"]),
        ("Tokens defined in a layer that loads after components using them: "
         "variables still resolve because…",
         "custom properties resolve at computed-value time, order of definition vs use in file doesn't matter like that",
         ["CSS hoists variables only in layers",
          "Components re-render", "Fallbacks apply"]),
    ])
    # -- tf
    b.truths(L, "tf-layers", [
        ("Later layers beat earlier layers for normal declarations.", True,
         "Layer order priority.", "Later layer wins.", 3),
        ("Unlayered styles beat layered normal styles.", True,
         "Unlayered is highest normal priority.", "Unlayered wins.", 3),
        ("Layer order beats specificity across layers.", True,
         "Specificity only within layer.", "Layers first.", 3),
        ("!important reverses layer precedence.", True,
         "Earlier layer important wins.", "Reversed for important.", 3),
        ("Semantic tokens name roles, not raw values.", True,
         "Role-based naming.", "Roles, not hues.", 3),
        ("@import can place a stylesheet into a layer.", True,
         "layer() import syntax.", "Layered imports.", 3),
        ("Design tokens must be colors.", False,
         "Spacing, type, radius, shadow, motion too.",
         "All design decisions.", 2),
        ("Specificity is irrelevant once layers exist.", False,
         "It decides within a layer.", "Within-layer tiebreak.", 3),
    ])
    # -- bug
    bugs = [
        ("@layer utilities, components; .btn { } /* utilities expected to win */",
         "Declare order components before utilities: @layer components, utilities;",
         ["Add !important to utilities as the architecture",
          "Quote layer names", "Remove layers"],
         "Layer order reversed.", "Later layer wins."),
        (".btn { color: red; } @layer components { .btn { color: blue; } } /* blue expected */",
         "Unlayered red beats layered blue; layer the legacy rule or remove it",
         ["Increase specificity in layer", "Quote blue",
          "Move layer first"],
         "Unlayered beats layered.", "Layer the legacy."),
        ("@layer base { .btn { color: red !important; } } @layer utilities { .btn { color: blue !important; } }",
         "Important reverses layers: base wins; avoid !important in layers or reorder deliberately",
         ["Later layer important wins", "Quote red",
          "Remove base"],
         "Important layer reversal.", "Reversed precedence."),
        (":root { --blue: #00f; } .btn { background: var(--blue); } /* dark theme needs different action color */",
         "Introduce semantic token --color-action mapped per theme instead of primitive directly",
         ["Duplicate .btn for dark", "Filter invert",
          "Quote var"],
         "Primitive used directly blocks theming.", "Semantic layer."),
        ("@import url('framework.css'); @layer app { .btn { color: red; } } /* framework wins */",
         "Import framework into an early layer: @import ... layer(framework);",
         ["Add !important", "Move import last as the layer fix",
          "Quote framework"],
         "Unlayered framework beats layered app.", "Layer the import."),
        ("@layer reset, base, components, utilities;",
         "Nothing is wrong; layer order declaration",
         ["Layers need blocks", "Order must be alphabetical",
          "Utilities first"],
         "Valid order statement.", "Verify before fixing."),
        (".card { padding: 13px; margin: 7px; } /* off-scale spacing */",
         "Use spacing tokens from the scale (e.g. var(--space-3))",
         ["Round to 12px/8px ad hoc everywhere",
          "Use em", "Quote px"],
         "Off-system values drift.", "Token scale."),
        ("@layer components { #hero .btn { color: red; } } @layer utilities { .btn { color: blue; } } @layer components, utilities; /* red expected by specificity */",
         "Blue wins: layer order beats specificity across layers",
         ["ID always wins", "Quote red", "Remove utilities"],
         "Layers before specificity.", "Layer order decides."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix/explanation for this CSS?",
              code, correct, wrong, expl, hint, df(idx, i + 5))


def lesson16(b, L):
    idx = 15
    # -- output: containment effects
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = (".card { content-visibility: auto; "
                    "contain-intrinsic-size: 300px; }\n"
                    "/* long list of offscreen cards */")
            correct, wrong = ("Offscreen cards skip rendering work; 300px placeholder keeps scrollbar stable",
                              ["Cards are display: none",
                               "Cards render faster on screen only",
                               "Content is removed from accessibility tree permanently"])
            expl = "content-visibility: auto skips offscreen rendering; " \
                   "intrinsic size reserves space."
        elif variant == 1:
            code = ".widget { contain: layout style; }"
            correct, wrong = ("Layout/style changes inside don't affect outside; browser can optimize",
                              ["Widget becomes fixed", "Children hidden",
                               "Size becomes zero"])
            expl = "Containment isolates layout/style recalculation."
        elif variant == 2:
            code = (".box { contain: size; width: 200px; height: 100px; }")
            correct, wrong = ("Size is independent of contents; explicit size required or it collapses",
                              ["Box sizes to content", "Contents overflow visibly always",
                               "Invalid value"])
            expl = "Size containment breaks content-based sizing."
        else:
            code = (".list { content-visibility: auto; }\n"
                    "/* no contain-intrinsic-size, tall items */")
            correct, wrong = ("Scrollbar may jump as items render and take real height",
                              ["Perfect scrollbar stability",
                               "Items never render",
                               "Layout is faster with no downside"])
            expl = "Without intrinsic size placeholder, heights change on render."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-containment", code, correct, D(correct, wrong),
                 expl, "Containment isolation.", df(idx, i),
                 text="What is the effect?")
    # -- output: rendering pipeline cost
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ".box:hover { width: 220px; } /* from 200px */"
            correct, wrong = ("Layout + paint + composite each frame",
                              ["Composite only", "Paint only",
                               "No rendering cost"])
            expl = "Width changes geometry: layout recalculation."
        elif variant == 1:
            code = ".box:hover { transform: scale(1.1); }"
            correct, wrong = ("Composite only in typical cases (no layout/paint)",
                              ["Layout + paint", "Paint only",
                               "Reflow of siblings"])
            expl = "Transform is compositor-friendly."
        elif variant == 2:
            code = ".box:hover { background-color: red; }"
            correct, wrong = ("Paint + composite, no layout",
                              ["Layout + paint", "Composite only",
                               "No cost"])
            expl = "Color changes repaint but don't move geometry."
        else:
            code = ".box:hover { box-shadow: 0 10px 30px rgb(0 0 0 / .3); }"
            correct, wrong = ("Paint-heavy; large blur shadows are expensive to repaint",
                              ["Composite only", "Layout only",
                               "Free with GPU always"])
            expl = "Big blurred shadows cost paint time; animate opacity " \
                   "of a pseudo-element instead."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-render-cost", code, correct, D(correct, wrong),
                 expl, "Layout, paint, composite pipeline.", df(idx, i + 2),
                 text="What rendering work does this trigger?")
    # -- output: will-change / layers
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = "* { will-change: transform; }"
            correct, wrong = ("Memory blow-up: hundreds of promoted layers; performance gets worse",
                              ["Everything becomes GPU fast",
                               "No effect", "Invalid selector"])
            expl = "will-change is a hint to use sparingly."
        elif variant == 1:
            code = (".panel { will-change: transform; }\n"
                    "/* added on hover intent, removed after animation */")
            correct, wrong = ("Reasonable: layer prepared just before animating",
                              ["Still always harmful",
                               "Required for transform",
                               "Creates stacking context only"])
            expl = "Targeted, temporary will-change is the intended use."
        elif variant == 2:
            code = (".box { transform: translateZ(0); } /* old GPU hack */")
            correct, wrong = ("Forces a composited layer; legacy hack, prefer will-change/transform animation itself",
                              ["Required for all animations",
                               "Invalid transform", "Centers the box"])
            expl = "translateZ(0) layer promotion hack."
        else:
            code = (".sticky { position: sticky; top: 0; "
                    "backdrop-filter: blur(10px); }")
            correct, wrong = ("Blur over scrolling content is paint/composite expensive; use sparingly",
                              ["Free effect", "Layout cost only",
                               "Invalid property"])
            expl = "Backdrop filters repaint large areas."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-will-change", code, correct, D(correct, wrong),
                 expl, "Layer promotion trade-offs.", df(idx, i + 4),
                 text="What is the performance effect?")
    # -- output: selector / style recalc
    for i in range(8):
        variant = i % 4
        if variant == 0:
            code = ("/* 10,000-row table, toggling class on tbody */\n"
                    "tbody tr td span { color: red; }")
            correct, wrong = ("Style recalculation must check many descendants; simpler selectors/classes help",
                              ["Selector cost is always negligible in every case",
                               "Color causes layout",
                               "Invalid selector"])
            expl = "Deep descendant selectors over huge DOMs cost recalc."
        elif variant == 1:
            code = (".card:has(> img) { padding: 0; }\n"
                    "/* thousands of cards, frequent DOM changes */")
            correct, wrong = (":has can be expensive with frequent mutations; scope and measure",
                              [":has is always free", ":has invalidates whole page always",
                               ":has doesn't work on cards"])
            expl = "Relational selectors need invalidation care."
        elif variant == 2:
            code = ("@font-face { font-family: Brand; src: url(brand.woff2); "
                    "font-display: swap; }")
            correct, wrong = ("Fallback text shows immediately, swaps when font loads (possible shift)",
                              ["Text invisible until load",
                               "Font never loads", "Layout blocked"])
            expl = "swap avoids invisible text."
        else:
            code = ("img { aspect-ratio: 16 / 9; width: 100%; height: auto; }")
            correct, wrong = ("Space reserved before load, reducing layout shift (CLS)",
                              ["Image cropped to 16:9 always",
                               "Image downloads faster",
                               "Invalid property"])
            expl = "Aspect ratio reserves space."
        code, correct, wrong, expl = _vary(code, correct, wrong, expl, i)
        b.output(L, "out-style-cost", code, correct, D(correct, wrong),
                 expl, "Measure before optimizing.", df(idx, i + 1),
                 text="What is the performance implication?")
    # -- mc: containment facts
    rows = [
        ("content-visibility: auto", "skips rendering offscreen content until near viewport",
         ["hides content permanently", "lazy-loads images",
          "virtualizes DOM"]),
        ("contain-intrinsic-size", "placeholder size for skipped content to stabilize scrollbar",
         ["actual content size", "minimum width",
          "font size"]),
        ("contain: strict", "size + layout + style + paint containment",
         ["no containment", "only paint", "display none"]),
        ("contain: layout", "internal layout doesn't affect outside",
         ["size fixed", "paint clipped", "style isolated only"]),
        ("contain: paint", "descendants clipped to element bounds; paint isolation",
         ["background painted", "layout isolated",
          "size containment"]),
        ("will-change", "hint to prepare a layer; use sparingly and temporarily",
         ["required for animation", "global performance switch",
          "replaces transform"]),
        ("Layout thrashing", "interleaved DOM reads/writes forcing repeated synchronous layout",
         ["too many animations", "large images",
          "deep selectors only"]),
        ("CLS (layout shift)", "unexpected movement of visible content; reserve space to prevent",
         ["slow loading", "large DOM", "paint cost"]),
    ]
    for i, (term, correct, wrong) in enumerate(rows):
        b.mc(L, "mc-containment", f"{term} means…", correct, wrong,
             f"{term}: {correct}.", "Rendering performance vocabulary.",
             df(idx, i))
    # -- mc pick optimization
    goals = [
        ("long article with many offscreen sections",
         "content-visibility: auto with contain-intrinsic-size on sections",
         ["display: none offscreen", "will-change on sections",
          "Remove sections"]),
        ("smooth hover lift",
         "transform transition, not margin/width",
         ["Animate top", "Animate height",
          "transition: all"]),
        ("shadow animation without repaint cost",
         "Animate opacity of a pseudo-element with the shadow",
         ["Animate box-shadow blur", "Animate filter drop-shadow large",
          "will-change: box-shadow everywhere"]),
        ("images causing layout shift",
         "width/height attributes or aspect-ratio to reserve space",
         ["loading: lazy on hero", "opacity 0 until load",
          "fixed heights everywhere"]),
        ("huge DOM list performance",
         "Virtualize/window the list or content-visibility; reduce DOM nodes",
         ["will-change on rows", "Deeper selectors",
          "More nested divs"]),
        ("font swap shift",
         "font-display: swap + size-adjust fallback + preload key font",
         ["Hide text until load", "System fonts only as the only option",
          "font-size in vw"]),
        ("scroll jank from sticky blur header",
         "Reduce backdrop-filter area/blur or use solid background",
         ["Add will-change to body", "Increase blur",
          "position: fixed as blur fix"]),
        ("measuring CSS performance",
         "DevTools Performance panel, long tasks, rendering pipeline traces",
         ["Guessing from file size", "Counting selectors only",
          "Lighthouse score alone without traces"]),
    ]
    for i, (goal, correct, wrong) in enumerate(goals):
        b.mc(L, "mc-pick-perf", f"Best optimization for {goal}?", correct,
             wrong, f"The optimization: {correct}.",
             "Skip work, composite cheaply, reserve space.",
             df(idx, i + 3))
    # -- mc facts
    b.facts(L, "mc-perf-facts", [
        ("Rendering pipeline order:",
         "style -> layout -> paint -> composite",
         ["paint -> layout -> style", "composite -> paint -> layout",
          "layout -> composite -> style"]),
        ("Compositor-only properties (typical):",
         "transform and opacity",
         ["width and color", "margin and shadow",
          "font-size and background"]),
        ("content-visibility: auto also affects…",
         "find-in-page/accessibility: content becomes available when relevant (browser handles)",
         ["SEO removal", "DOM deletion", "event listeners removed"]),
        ("contain: size without explicit size…",
         "element collapses as if empty",
         ["sizes to content", "errors", "becomes fixed"]),
        ("Large DOMs mainly cost…",
         "style recalculation, layout, and memory",
         ["network only", "GPU only", "nothing"]),
        ("CSS file size optimization includes…",
         "removing unused CSS, minification, critical CSS for above-fold",
         ["more selectors", "inline everything always",
          "will-change"]),
        ("Animation frame budget at 60Hz:",
         "about 16.7ms total per frame",
         ["100ms", "1ms", "unlimited"]),
        ("backdrop-filter cost is high because…",
         "it must sample/blur everything beneath on scroll/paint",
         ["it triggers layout", "it downloads assets",
          "it creates DOM nodes"]),
    ])
    # -- scenarios
    b.scenarios(L, "mc-scenarios", [
        ("Initial render of a 5,000-comment page is slow. CSS-side help?",
         "content-visibility: auto on comment blocks with intrinsic size",
         ["will-change on comments", "opacity 0",
          "Smaller font"]),
        ("Scroll jank traced to a huge fixed background with blur. Fix?",
         "Reduce/remove blur, shrink painted area, or use static image",
         ["Add more layers", "Animate background-position",
          "Increase z-index"]),
        ("Hover animations on 200 cards all promoted with will-change. "
         "Result?",
         "Memory pressure and worse performance; promote only the hovered card if needed",
         ["Smooth everywhere", "GPU handles unlimited layers",
          "No effect"]),
        ("Layout shift from late-loading banner ad. Mitigation?",
         "Reserve fixed slot size with min-height/aspect-ratio",
         ["loading: lazy", "opacity transition",
          "z-index"]),
        ("Style recalc spikes when toggling a class on body with deep "
         "descendant selectors. Improve by…",
         "Scoping selectors, reducing DOM, containment on subtrees",
         ["More specific selectors", "!important",
          "Inline styles everywhere"]),
        ("Critical CSS inlining trade-off:",
         "Faster first paint, but duplication/cache complexity; inline only above-fold essentials",
         ["Always inline all CSS", "Never inline",
          "Inline JS instead"]),
        ("A transform animation still janks on low-end device. Next checks?",
         "Paint area size, overlapping layers, blur/shadows, long tasks on main thread",
         ["Selector specificity", "Layer order",
          "Token naming"]),
    ])
    # -- tf
    b.truths(L, "tf-perf", [
        ("content-visibility: auto skips offscreen rendering.", True,
         "Rendering skipped until near viewport.", "Skip offscreen.", 3),
        ("contain-intrinsic-size stabilizes scrollbar with content-visibility.",
         True, "Placeholder size.", "Reserve placeholder.", 3),
        ("will-change everywhere improves performance.", False,
         "Layer memory blow-up.", "Use sparingly.", 3),
        ("transform/opacity are compositor-friendly.", True,
         "No layout/paint typically.", "Cheap properties.", 2),
        ("Animating width triggers layout.", True,
         "Geometry change.", "Layout cost.", 2),
        ("contain: size can collapse an element without explicit size.",
         True, "Size independent of content.", "Collapse risk.", 3),
        ("Reserving image aspect ratio reduces CLS.", True,
         "Space before load.", "Reserve space.", 2),
        ("backdrop-filter blur is cheap on large areas.", False,
         "Expensive sampling/blur.", "Paint heavy.", 3),
    ])
    # -- bug
    bugs = [
        ("* { will-change: transform, opacity; }",
         "Remove global will-change; apply temporarily to animating elements only",
         ["Add more properties", "Quote transform",
          "Move to body only as the fix"],
         "Layer memory blow-up.", "Sparing will-change."),
        (".section { content-visibility: auto; } /* scrollbar jumps */",
         "Add contain-intrinsic-size approximating section height",
         ["Remove content-visibility as the only fix",
          "Add will-change", "Quote auto"],
         "Missing placeholder size.", "Intrinsic size."),
        (".box { contain: size; } /* collapsed to zero height */",
         "Size containment needs explicit width/height, or use contain: layout style instead",
         ["Add content", "Quote size", "Remove box"],
         "Size containment collapse.", "Explicit size."),
        (".card:hover { margin-top: -4px; box-shadow: 0 20px 40px rgb(0 0 0/.4); transition: all .3s; }",
         "Animate transform: translateY(-4px) and shadow via pseudo-element opacity",
         ["transition: margin only", "Add will-change to all cards",
          "Quote all"],
         "Layout + paint animation.", "Transform plus opacity."),
        ("img { width: 100%; } /* layout shift on load */",
         "Add aspect-ratio or width/height attributes to reserve space",
         ["loading: eager as shift fix", "opacity 0",
          "fixed height guess everywhere"],
         "No reserved space.", "Aspect ratio."),
        (".header { position: sticky; top: 0; backdrop-filter: blur(20px); } /* scroll jank */",
         "Reduce blur/area or use translucent solid background",
         ["Increase blur", "Add will-change to body",
          "Quote blur"],
         "Backdrop blur cost.", "Cheaper header."),
        (".list { content-visibility: auto; contain-intrinsic-size: auto 500px; }",
         "Nothing is wrong; auto remembers rendered size after first render",
         ["auto invalid in intrinsic size", "content-visibility needs display none",
          "500px must be quoted"],
         "Valid modern pattern.", "Verify before fixing."),
        ("body { overflow-x: hidden; } /* masking horizontal overflow from 100vw elements */",
         "Fix the overflowing elements (100vw includes scrollbar); overflow-x hidden is a band-aid hiding bugs",
         ["overflow-x: hidden is the complete fix",
          "Add will-change", "Quote hidden"],
         "Masked overflow.", "Fix root cause."),
    ]
    for i, (code, correct, wrong, expl, hint) in enumerate(bugs):
        b.bug(L, "bug-fix", "What is the fix for this CSS?", code, correct,
              wrong, expl, hint, df(idx, i + 5))


LESSON_BUILDERS = [lesson1, lesson2, lesson3, lesson4, lesson5, lesson6,
                   lesson7, lesson8, lesson9, lesson10, lesson11, lesson12,
                   lesson13, lesson14, lesson15, lesson16]


def build(bank, lessons):
    stage = Stage()
    for (lesson_id, _name), builder in zip(lessons, LESSON_BUILDERS):
        builder(stage, lesson_id)
    finalize(stage, bank, lessons)
