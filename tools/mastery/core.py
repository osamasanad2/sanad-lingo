#!/usr/bin/env python3
"""Shared framework for SanadLingo mastery question banks.

Each language module in tools/mastery/langs/<course>.py exposes:

    COURSE_ID = "javascript"
    PREFIX = "js"                 # question ids: js_m_l1_001, ...
    def build(bank, lessons):     # lessons: [(lesson_id, lesson_name), ...]
        L = [lid for lid, _ in lessons]
        bank.output(L[0], "family-name", code, correct, [distractors],
                    explanation, hint, difficulty)
        bank.mc(lesson, family, text, correct, [distractors],
                explanation, hint, difficulty)
        bank.bug(lesson, family, text, code, correct, [distractors],
                 explanation, hint, difficulty)
        bank.tf(lesson, family, statement, is_true, explanation, hint, diff)
        bank.facts(lesson, family, [(q, correct, [distractors], expl, hint, diff)])
        bank.truths(lesson, family, [(statement, is_true, expl, hint, diff)])
        bank.scenarios(lesson, family, [(situation, best, [distractors], expl, hint, diff)])

Only UI-safe question types are emitted (see generate_python_mastery.py):
multipleChoice (code is NOT rendered -> code stays None; embed code in the
question text when needed), outputPrediction, bugFixing, trueFalse.

Targets per lesson position match the Python bank: 56/64/68/72 by unit
depth, 1,060 new questions per track. Builders should over-produce a pool;
selection round-robins across families so trimming keeps every topic.
"""

from __future__ import annotations

import collections
import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHOICE_TYPES = {"multipleChoice", "outputPrediction", "bugFixing"}
UI_SAFE_TYPES = CHOICE_TYPES | {"trueFalse"}


def targets_for(lesson_ids):
    """Mastery questions per lesson, by position (total 1,060 for 16)."""
    targets = {}
    for i, lesson_id in enumerate(lesson_ids):
        if i < 3:
            targets[lesson_id] = 56
        elif i < 7:
            targets[lesson_id] = 64
        elif i < 10:
            targets[lesson_id] = 68
        else:
            targets[lesson_id] = 72
    return targets


def course_lessons(course_id):
    path = ROOT / f"assets/courses/{course_id}/course.json"
    course = json.loads(path.read_text())
    return [(lesson["id"], lesson["name"])
            for unit in course["units"] for lesson in unit["lessons"]]


def _unique(values):
    seen, out = set(), []
    for value in values:
        text = str(value)
        if text not in seen:
            seen.add(text)
            out.append(text)
    return out


class Bank:
    def __init__(self):
        self.pool = []

    def add(self, lesson, family, qtype, text, correct, distractors,
            explanation, hint, difficulty, code=None):
        correct = str(correct)
        options = _unique([correct, *distractors])
        if qtype == "trueFalse":
            options = ["True", "False"]
            assert correct in options, (lesson, text, correct)
        else:
            if len(options) < 4:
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
        assert 1 <= difficulty <= 3, (lesson, family, difficulty)
        assert explanation.strip() and hint.strip(), (lesson, family, text)
        assert text.strip(), (lesson, family)
        if qtype == "multipleChoice":
            assert code is None, (lesson, family, "MC code is not rendered")
        if qtype in ("outputPrediction", "bugFixing"):
            assert code and code.strip(), (lesson, family, text)
        self.pool.append({
            "lessonId": lesson, "_family": family, "type": qtype,
            "questionText": text, "code": code, "options": options,
            "correctAnswer": correct, "explanation": explanation,
            "hint": hint, "difficulty": difficulty,
        })

    def output(self, lesson, family, code, correct, distractors,
               explanation, hint, difficulty,
               text="What does this code print?"):
        self.add(lesson, family, "outputPrediction", text, correct,
                 distractors, explanation, hint, difficulty, code=code)

    def mc(self, lesson, family, text, correct, distractors,
           explanation, hint, difficulty):
        self.add(lesson, family, "multipleChoice", text, correct,
                 distractors, explanation, hint, difficulty)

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
        for question, correct, distractors, explanation, hint, diff in rows:
            self.mc(lesson, family, question, correct, distractors,
                    explanation, hint, diff)

    def truths(self, lesson, family, rows):
        for statement, is_true, explanation, hint, diff in rows:
            self.tf(lesson, family, statement, is_true, explanation, hint,
                    diff)

    def scenarios(self, lesson, family, rows):
        """rows: (situation, best_choice, [distractors], expl, hint, diff)"""
        for situation, best, distractors, explanation, hint, diff in rows:
            self.mc(lesson, family, situation, best, distractors,
                    explanation, hint, diff)


def num_distractors(value, *deltas):
    return [value + d for d in (deltas or (1, -1, 10))]


def build_bank(course_id, prefix, build_fn, generated_by):
    lessons = course_lessons(course_id)
    lesson_ids = [lid for lid, _ in lessons]
    targets = targets_for(lesson_ids)
    bank = Bank()
    build_fn(bank, lessons)

    seen = set()
    for q in bank.pool:
        key = (q["lessonId"], q["questionText"], q["code"])
        if key in seen:
            raise ValueError(f"{course_id}: duplicate question in pool: {key}")
        seen.add(key)
        if q["lessonId"] not in targets:
            raise ValueError(f"{course_id}: unknown lesson {q['lessonId']}")

    by_lesson = collections.defaultdict(list)
    for q in bank.pool:
        by_lesson[q["lessonId"]].append(q)

    selected = []
    selected_combos = set()
    for lesson_id in lesson_ids:
        target = targets[lesson_id]
        pool = by_lesson[lesson_id]
        if len(pool) < target:
            raise ValueError(
                f"{course_id}/{lesson_id}: pool has {len(pool)} questions, "
                f"target is {target}")
        families = collections.defaultdict(list)
        for q in pool:
            families[q["_family"]].append(q)
        queues = list(families.values())
        picked = []
        while len(picked) < target:
            progressed = False
            for queue in queues:
                while queue and len(picked) < target:
                    candidate = queue.pop(0)
                    combo = (candidate["questionText"], candidate["code"])
                    if combo in selected_combos:
                        continue  # exact duplicate of an earlier lesson
                    selected_combos.add(combo)
                    picked.append(candidate)
                    progressed = True
                    break
            if not progressed:
                raise ValueError(
                    f"{course_id}/{lesson_id}: pool exhausted by "
                    "cross-lesson duplicate removal")
        picked.sort(key=lambda q: (q["difficulty"], q["_family"],
                                   q["questionText"], q["code"] or ""))
        selected.extend(picked)

    questions = []
    counters = collections.Counter()
    for q in selected:
        counters[q["lessonId"]] += 1
        suffix = re.search(r"(l\d+)$", q["lessonId"]).group(1)
        qid = f"{prefix}_m_{suffix}_{counters[q['lessonId']]:03d}"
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
        "courseId": course_id,
        "version": 1,
        "generatedBy": generated_by,
        "questionCount": len(questions),
        "questions": questions,
    }


def validate_bank(bank, course_id):
    errors = []
    course_path = ROOT / f"assets/courses/{course_id}/course.json"
    course = json.loads(course_path.read_text())
    lesson_ids = [lesson["id"] for unit in course["units"]
                  for lesson in unit["lessons"]]
    existing_ids = {q["id"] for unit in course["units"]
                    for lesson in unit["lessons"] for q in lesson["questions"]}
    questions = bank.get("questions", [])

    if bank.get("courseId") != course_id:
        errors.append(f"courseId must be {course_id!r}")
    if bank.get("questionCount") != len(questions):
        errors.append("questionCount does not match questions length")
    if len(questions) < 1000:
        errors.append(f"only {len(questions)} mastery questions (< 1000)")

    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        errors.append("duplicate question ids")
    if existing_ids & set(ids):
        errors.append("mastery ids collide with existing lesson question ids")

    combos = [(q["questionText"], q["code"]) for q in questions]
    if len(set(combos)) != len(combos):
        errors.append("duplicate question+code combinations (any lesson)")

    per_lesson = collections.Counter(q["lessonId"] for q in questions)
    for lesson_id in lesson_ids:
        if per_lesson[lesson_id] < 50:
            errors.append(
                f"{lesson_id} has only {per_lesson[lesson_id]} questions")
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
        if q["correctAnswer"] == "":
            errors.append(f"{label}: empty correctAnswer renders blank; "
                          "use '(empty)' or replace the question")
    return errors


def summarize(bank):
    questions = bank["questions"]
    per_lesson = collections.Counter(q["lessonId"] for q in questions)
    by_type = collections.Counter(q["type"] for q in questions)
    by_diff = collections.Counter(q["difficulty"] for q in questions)
    lines = [f"{bank['courseId']}: mastery questions: {len(questions)}",
             f"  per lesson: min={min(per_lesson.values())} "
             f"max={max(per_lesson.values())} lessons={len(per_lesson)}",
             "  by type: " + ", ".join(
                 f"{k}={v}" for k, v in sorted(by_type.items())),
             "  by difficulty: " + ", ".join(
                 f"{k}={by_diff[k]}" for k in sorted(by_diff))]
    return "\n".join(lines)


def render(bank):
    return json.dumps(bank, ensure_ascii=False, indent=2) + "\n"


def output_path(course_id):
    return ROOT / f"assets/courses/{course_id}/mastery_questions.json"
