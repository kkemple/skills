#!/usr/bin/env python3
"""Fail when an evals/cases/<id>/ directory is missing a file README requires."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = ("case.json", "ref.md")
REQUIRED_DIRS = ("fixtures", "mutants")


def main() -> int:
    cases = sorted(path for path in ROOT.glob("**/evals/cases/*") if path.is_dir())
    if not cases:
        print("no evals/cases/<id>/ directories found")
        return 1
    missing = []
    for case in cases:
        rel = case.relative_to(ROOT)
        for name in REQUIRED_FILES:
            path = case / name
            if not path.is_file() or path.stat().st_size == 0:
                missing.append(
                    f"{rel}: missing {name}. README.md (Eval cases) says a case directory "
                    f"contains case.json, fixtures/, ref.md, and mutants/. Add {name}."
                )
        for name in REQUIRED_DIRS:
            path = case / name
            if not path.is_dir():
                missing.append(
                    f"{rel}: missing {name}/. README.md (Eval cases) says a case directory "
                    f"contains case.json, fixtures/, ref.md, and mutants/. Add {name}/."
                )
    if missing:
        print("eval case layout does not match README.md:")
        for item in missing:
            print(f"- {item}")
        return 1
    print(f"ok ({len(cases)} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
