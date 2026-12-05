#!/usr/bin/env python3
"""Fail when a skill's name or rename-from line is not its directory."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RENAME = re.compile(r"Rename directory from `([^`]+)`")
NAME = re.compile(r"^name:\s*['\"]?(.+?)['\"]?\s*$", re.M)


def main() -> int:
    errors = []
    for skill in sorted(ROOT.rglob("SKILL.md")):
        text = skill.read_text()
        rel = skill.relative_to(ROOT)
        actual = skill.parent.name
        fm_end = text.find("\n---", 3)
        fm = text[:fm_end] if fm_end != -1 else ""
        found = NAME.search(fm)
        if not found:
            errors.append(
                f"{rel}: frontmatter has no name. README.md says name is the directory name. "
                f"Set name to `{actual}`."
            )
        else:
            named = found.group(1).strip()
            if named != actual:
                line = text[: found.start()].count("\n") + 1
                errors.append(
                    f"{rel}:{line}: frontmatter name is `{named}`, but this file is in `{actual}/`. "
                    f"README.md says name is the directory name. Set name to `{actual}`."
                )
        for number, line in enumerate(text.splitlines(), 1):
            match = RENAME.search(line)
            if not match:
                continue
            named = match.group(1)
            if named != actual:
                errors.append(
                    f"{rel}:{number}: checklist says to rename the directory from `{named}`, "
                    f"but this file is in `{actual}/`. README.md says to copy "
                    f"`create-convergence-skill/assets/template/` and rename that directory. "
                    f"Change the checklist to: Rename directory from `{actual}` to your skill name."
                )
    if errors:
        print("skill name or template checklist does not match the directory:")
        for item in errors:
            print(f"- {item}")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
