import json, os, re, subprocess, sys, tempfile
"""Thin wrapper: extract a JSON payload, run the skill's validate-json.sh, map findings. No extra checks."""
text = open(sys.argv[sys.argv.index("--response") + 1]).read()
VALIDATOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scripts/validate-json.sh")
blob = raw = None
for b in re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S) or [text]:
    try:
        blob, raw = json.loads(b), b
        break
    except Exception:
        pass
errs, vexit = [], None
if blob is None:
    errs.append({"code": "no_json", "msg": "no parseable JSON block"})
else:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
        t.write(raw)
    p = subprocess.run([VALIDATOR, "--file", t.name], capture_output=True, text=True)
    os.unlink(t.name)
    vexit = p.returncode
    try:
        findings = json.loads(p.stdout).get("findings", [])
    except Exception:
        findings = []
        if vexit != 0:
            errs.append({"code": "validator_crash", "msg": (p.stderr or p.stdout)[-300:]})
    for f in findings:
        errs.append({
            "code": f.get("constraint") or f.get("id") or "validator",
            "msg": (f.get("description", "") + " " + f.get("evidence", "")).strip()[:300],
        })
    if vexit != 0 and not findings and not errs:
        errs.append({"code": "validator_exit_%d" % vexit, "msg": (p.stderr or p.stdout)[-300:]})
print(json.dumps({"pass": not errs, "errors": errs, "validator_exit": vexit}))
sys.exit(1 if errs else 0)
