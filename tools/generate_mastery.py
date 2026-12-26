#!/usr/bin/env python3
"""Generate/validate mastery question banks for all SanadLingo tracks.

Usage:
    python3 tools/generate_mastery.py                 # all 15 non-Python tracks
    python3 tools/generate_mastery.py --course go     # one track
    python3 tools/generate_mastery.py --check         # validate, write nothing
    python3 tools/generate_mastery.py --all --check   # incl. Python bank

Python keeps its original generator (tools/generate_python_mastery.py),
whose output-prediction answers are verified by executing the snippets;
--all delegates to it so one command covers every track.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mastery.core import (ROOT, build_bank, output_path, render, summarize,
                          validate_bank)

COURSES = ["cpp", "csharp", "css", "dart", "go", "html", "java",
           "javascript", "kotlin", "php", "ruby", "rust", "sql", "swift",
           "typescript"]


def load_module(course_id):
    return importlib.import_module(f"mastery.langs.{course_id}")


def generate(course_id):
    module = load_module(course_id)
    bank = build_bank(
        course_id,
        module.PREFIX,
        module.build,
        f"tools/generate_mastery.py (tools/mastery/langs/{course_id}.py)",
    )
    errors = validate_bank(bank, course_id)
    # Optional per-language re-verification (e.g. execute JS/SQL/C++).
    verify = getattr(module, "verify", None)
    if verify is not None:
        errors.extend(verify(bank))
    return bank, errors


def process(course_id, check):
    bank, errors = generate(course_id)
    if errors:
        print(f"VALIDATION FAILED ({course_id}):", file=sys.stderr)
        for error in errors[:50]:
            print(f"  - {error}", file=sys.stderr)
        return False
    rendered = render(bank)
    path = output_path(course_id)
    if check:
        if not path.exists():
            print(f"CHECK FAILED: {path.relative_to(ROOT)} does not exist",
                  file=sys.stderr)
            return False
        if path.read_text() != rendered:
            print(f"CHECK FAILED: {path.relative_to(ROOT)} differs from "
                  "regenerated bank; rerun without --check", file=sys.stderr)
            return False
        existing_errors = validate_bank(json.loads(path.read_text()),
                                        course_id)
        if existing_errors:
            print("CHECK FAILED: " + "; ".join(existing_errors[:10]),
                  file=sys.stderr)
            return False
        print(f"CHECK OK: {path.relative_to(ROOT)} is reproducible")
    else:
        path.write_text(rendered)
        print(f"Wrote {path.relative_to(ROOT)}")
    print(summarize(bank))
    return True


def process_python(check):
    import generate_python_mastery as pygen
    bank = pygen.build_bank()
    errors = pygen.validate(bank)
    if errors:
        print("VALIDATION FAILED (python):", file=sys.stderr)
        for error in errors[:50]:
            print(f"  - {error}", file=sys.stderr)
        return False
    rendered = render(bank)
    path = output_path("python")
    if check:
        if not path.exists() or path.read_text() != rendered:
            print("CHECK FAILED: python bank differs from regeneration",
                  file=sys.stderr)
            return False
        print(f"CHECK OK: {path.relative_to(ROOT)} is reproducible")
    else:
        path.write_text(rendered)
        print(f"Wrote {path.relative_to(ROOT)}")
    print(summarize(bank))
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--course", choices=COURSES + ["python"],
                        help="only this track")
    parser.add_argument("--all", action="store_true",
                        help="include the Python bank too")
    parser.add_argument("--check", action="store_true",
                        help="validate existing assets match regeneration")
    args = parser.parse_args(argv)

    if args.course == "python":
        return 0 if process_python(args.check) else 1
    courses = [args.course] if args.course else COURSES
    ok = True
    for course_id in courses:
        ok = process(course_id, args.check) and ok
    if args.all and not args.course:
        ok = process_python(args.check) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
