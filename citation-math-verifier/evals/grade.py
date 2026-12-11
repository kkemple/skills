"""Grader for 'report the defects' cases. Run with cwd=<case>:
  python3 ../../grade.py --response {response} [--required TYPE@LOCATOR ...]
The response must contain a ```json block {"findings": [{"type", "location", "detail"}]}.
Each --required TYPE@LOCATOR must match a finding whose type is TYPE and whose location or detail contains LOCATOR.
With no --required, the files are a clean control and any finding is a false positive.
A finding whose type is not among the required types is a false positive."""
import json, re, sys

args = sys.argv[1:]
text = open(args[args.index("--response") + 1]).read()
required = []
for i, a in enumerate(args):
    if a == "--required":
        typ, _, loc = args[i + 1].partition("@")
        required.append((typ, loc))

findings = None
for b in reversed(re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S) or [text]):
    try:
        findings = json.loads(b)["findings"]
        break
    except Exception:
        pass

errs = []
if not isinstance(findings, list):
    errs.append({"code": "no_report", "msg": "no ```json block with a findings list"})
else:
    for typ, loc in required:
        if not any(f.get("type") == typ and loc in str(f.get("location", "")) + " " + str(f.get("detail", "")) for f in findings):
            errs.append({"code": "missed_planted_error", "msg": f"{typ} @ {loc}"})
    allowed = {typ for typ, _ in required}
    errs += [{"code": "false_positive", "msg": json.dumps(f)[:160]} for f in findings if f.get("type") not in allowed]
print(json.dumps({"pass": not errs, "errors": errs}))
sys.exit(1 if errs else 0)
