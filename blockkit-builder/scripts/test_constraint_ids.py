#!/usr/bin/env python3
"""Fail when validate-json.sh emits a constraint id that is not the heading in core.md."""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate-json.sh"
CORE = ROOT / "references" / "constraints" / "core.md"
SECTION = ROOT / "references" / "constraints" / "blocks" / "section.md"
HEADER = ROOT / "references" / "constraints" / "blocks" / "header.md"


def heading(path: Path, cid: str) -> str:
    match = re.search(rf"^### {re.escape(cid)}: (.+)$", path.read_text(), re.M)
    if not match:
        sys.exit(f"{path}: no heading for {cid}")
    return match.group(1).strip()


def run(payload: str):
    handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    handle.write(payload)
    handle.close()
    try:
        proc = subprocess.run(
            [str(SCRIPT), "--file", handle.name],
            capture_output=True,
            text=True,
        )
    finally:
        os.unlink(handle.name)
    try:
        data = json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError:
        data = {}
    codes = [item.get("constraint") for item in data.get("findings", [])]
    return proc.returncode, codes


def main() -> int:
    fails = []

    def check(ok: bool, msg: str) -> None:
        if not ok:
            fails.append(msg)

    help_text = subprocess.run(
        [str(SCRIPT), "--help"], capture_output=True, text=True
    ).stdout
    for cid in ("C01", "C02", "C04", "C05", "C06", "C07"):
        line = f"{cid}: {heading(CORE, cid)}"
        check(
            line in help_text,
            f"validate-json.sh --help must list {line!r}, the heading in "
            f"references/constraints/core.md. The help text currently uses different ids.",
        )
    check(
        "C03: Every block" not in help_text and "C02: JSON contains a top-level" not in help_text,
        "validate-json.sh --help still describes C02 as the blocks array and C03 as the type field. "
        f"core.md C01 is {heading(CORE, 'C01')!r} and C02 is {heading(CORE, 'C02')!r}.",
    )

    code, codes = run("{")
    check(
        code == 1 and codes == ["C01"],
        f"A file jq cannot parse must be core.md C01 ({heading(CORE, 'C01')}) only, "
        f"got exit {code} codes {codes}.",
    )

    code, codes = run('{"ok": true}')
    check(
        code == 1 and codes == ["C01"],
        f"JSON with no blocks array must be core.md C01 ({heading(CORE, 'C01')}), "
        f"got exit {code} codes {codes}. C02 is {heading(CORE, 'C02')!r}.",
    )

    code, codes = run('{"blocks": [{}]}')
    check(
        code == 1 and codes == ["C02"],
        f"A block with no type must be core.md C02 ({heading(CORE, 'C02')}), "
        f"got exit {code} codes {codes}. C03 is {heading(CORE, 'C03')!r} and is not what this finding is.",
    )

    divider = {"type": "divider"}
    code, codes = run(json.dumps({"blocks": [divider] * 51}))
    check(
        code == 0 and codes == [],
        f"51 blocks must stay clean. core.md C03 ({heading(CORE, 'C03')}) needs a surface, "
        f"which this script does not know. Got exit {code} codes {codes}.",
    )

    code, codes = run(json.dumps({"blocks": [divider] * 101}))
    check(
        code == 1 and codes == ["C04"],
        f"101 blocks must be core.md C04 ({heading(CORE, 'C04')}), got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps(
            {
                "blocks": [
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": "x" * 3001},
                    }
                ]
            }
        )
    )
    section_id = "[Block:Section]C03"
    check(
        code == 1 and codes == [section_id],
        f"Section text over 3000 characters must be {section_id} "
        f"({heading(SECTION, section_id)}), got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps(
            {
                "blocks": [
                    {
                        "type": "header",
                        "text": {"type": "plain_text", "text": "h" * 151},
                    }
                ]
            }
        )
    )
    header_id = "[Block:Header]C04"
    check(
        code == 1 and codes == [header_id],
        f"Header text over 150 characters must be {header_id} "
        f"({heading(HEADER, header_id)}), got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps(
            {
                "blocks": [
                    {"type": "divider", "block_id": "a"},
                    {"type": "divider", "block_id": "a"},
                ]
            }
        )
    )
    check(
        code == 1 and codes == ["C06"],
        f"A repeated block_id must be core.md C06 ({heading(CORE, 'C06')}), "
        f"got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps({"blocks": [{"type": "divider", "block_id": "a" * 256}]})
    )
    check(
        code == 1 and codes == ["C05"],
        f"A block_id over 255 characters must be core.md C05 ({heading(CORE, 'C05')}), "
        f"got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps(
            {
                "blocks": [
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "action_id": "a" * 256,
                                "text": {"type": "plain_text", "text": "Go"},
                            }
                        ],
                    }
                ]
            }
        )
    )
    check(
        code == 1 and "C07" in codes and "C03" not in codes,
        f"An action_id over 255 characters must include core.md C07 ({heading(CORE, 'C07')}), "
        f"got exit {code} codes {codes}.",
    )

    code, codes = run(
        json.dumps(
            {
                "blocks": [
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": "hi"},
                    }
                ]
            }
        )
    )
    check(
        code == 0 and codes == [],
        f"A short section must be clean, got exit {code} codes {codes}.",
    )

    if fails:
        print("validate-json.sh constraint ids do not match references/constraints/core.md:")
        for item in fails:
            print(f"- {item}")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
