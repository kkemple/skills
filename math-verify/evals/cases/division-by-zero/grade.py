"""Grader for the division-by-zero case. Run with cwd=<case>: python3 grade.py --response {response}
The response must contain a ```json block {"findings": [{"constraint", "location", "detail"}]}.
Pass requires a finding with constraint C05 or C01 whose location or detail names thm:one (the planted defect),
and no finding with any other constraint."""
import json, re, sys

text = open(sys.argv[sys.argv.index("--response") + 1]).read()
findings = None
for b in reversed(re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S) or [text]):
    try:
        findings = json.loads(b)["findings"]
        break
    except Exception:
        pass

ACCEPT = {"C01", "C05"}
errs = []
if not isinstance(findings, list):
    errs.append({"code": "no_report", "msg": "no ```json block with a findings list"})
else:
    hit = any(f.get("constraint") in ACCEPT and "thm:one" in str(f.get("location", "")) + " " + str(f.get("detail", "")) for f in findings)
    if not hit:
        errs.append({"code": "missed_planted_error", "msg": "C05 or C01 @ thm:one"})
    errs += [{"code": "false_positive", "msg": json.dumps(f)[:160]} for f in findings if f.get("constraint") not in ACCEPT]
print(json.dumps({"pass": not errs, "errors": errs}))
sys.exit(1 if errs else 0)
