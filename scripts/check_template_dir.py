#!/usr/bin/env python3
"""Fail when the template checklist names a directory other than its own."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERN = re.compile(r"Rename directory from `([^`]+)`")


def main() -> int:
    errors = []
    for skill in sorted(ROOT.rglob("SKILL.md")):
        for number, line in enumerate(skill.read_text().splitlines(), 1):
            match = PATTERN.search(line)
            if not match:
                continue
            named = match.group(1)
            actual = skill.parent.name
            if named != actual:
                rel = skill.relative_to(ROOT)
                errors.append(
                    f"{rel}:{number}: checklist says to rename the directory from `{named}`, "
                    f"but this file is in `{actual}/`. README.md says to copy "
                    f"`create-convergence-skill/assets/template/` and rename that directory. "
                    f"Change the checklist to: Rename directory from `{actual}` to your skill name."
                )
    if errors:
        print("template checklist names a directory that is not the copied directory:")
        for item in errors:
            print(f"- {item}")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
