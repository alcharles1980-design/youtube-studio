#!/usr/bin/env python3
"""Append a task retro: the input to the learning loop. Works for any agent or LLM.

Flags (repeatable where it makes sense):
  python scripts/retro.py --task "gamma v2 backtest" --outcome success \
      --skill gamma-levels:ok --skill pattern-scan:fail:"missed weekly bars":"add weekly step" \
      --gotcha "Alpaca options trades need start=" --procedure "rebuild ADV lists:6" \
      --correction "use the four lists, not five" --guardrail "block writes to stats DB" \
      --scope general --model claude-opus-5-5

Or the whole retro as JSON:   python scripts/retro.py --json '{"task": "...", "outcome": "success", ...}'
  An apostrophe or quote inside the text breaks a shell command line: put the JSON in a file and use   --json-file retro.json   (or --json-file - for stdin).
--outcome is exactly success, partial or fail (the sentence goes in --task or --went-well). Skill format: name:ok | name:fail:"lesson":"fix" | name:deviated:"lesson"
--correction "<Albert's words>" is filed as Albert's only when --correction-from albert is given (the default for a CLI run in this session); a retro given as
JSON that sets its own id, utc, branch or model is treated as IMPORTED (from another tool or model): its corrections are filed "unverified, from <source>".
(setup review, 14 Dec 2026; review 02 finding 4, review 06 finding 6.) Any wrong argument prints one line saying what is allowed.
"""
import argparse, json, subprocess, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock

OUTCOMES = ('success', 'partial', 'fail')
RESULTS = ('ok', 'fail', 'deviated')

def die(msg): print('retro: ' + msg, file=sys.stderr); sys.exit(2)

def branch():
    try: b = subprocess.check_output(["git", "-C", str(ROOT), "branch", "--show-current"], text=True).strip()
    except Exception: b = ""
    return b or "default"

def validate(r):
    schema = json.loads((ROOT / "learning/retro.schema.json").read_text())
    try:
        import jsonschema
        try: jsonschema.validate(r, schema)
        except jsonschema.ValidationError as e:
            where = '.'.join(str(x) for x in e.absolute_path) or 'the retro'
            die(f'{where}: {e.message[:100]}. Allowed: outcome = {"|".join(OUTCOMES)}; skill result = {"|".join(RESULTS)}.')
    except ImportError:  # minimal fallback check
        missing = [k for k in schema["required"] if k not in r]
        if missing: sys.exit(f"retro missing {missing}")
        if r["outcome"] not in ("success", "partial", "fail"): sys.exit("outcome must be success|partial|fail")

def parse_skill(s):
    parts = s.split(":", 3)
    if len(parts) > 1 and parts[1] not in RESULTS: die(f'--skill {s!r}: the result must be one of {"|".join(RESULTS)} (name:ok | name:fail:"lesson":"fix" | name:deviated:"lesson")')
    d = {"skill": parts[0], "result": parts[1] if len(parts) > 1 else "ok"}
    if len(parts) > 2: d["lesson"] = parts[2]
    if len(parts) > 3: d["fix"] = parts[3]
    return d

def main():
    ap = argparse.ArgumentParser(description="Append a task retro (the learning loop's input).", epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json"); ap.add_argument("--json-file"); ap.add_argument("--task"); ap.add_argument("--outcome", choices=OUTCOMES, metavar="success|partial|fail")
    ap.add_argument("--correction-from", default="albert", help="who said the --correction text(s): 'albert' (default, in this session) or another source, filed as unverified")
    ap.add_argument("--project", default=""); ap.add_argument("--model", default="unknown")
    ap.add_argument("--scope", default="project", choices=["project", "general"])
    ap.add_argument("--skill", action="append", default=[]); ap.add_argument("--gotcha", action="append", default=[])
    ap.add_argument("--procedure", action="append", default=[]); ap.add_argument("--correction", action="append", default=[])
    ap.add_argument("--guardrail", action="append", default=[])
    ap.add_argument("--time-lost", default=""); ap.add_argument("--went-well", default="")
    ap.error = lambda m: die(m + ". Allowed: --outcome success|partial|fail; see: python3 scripts/retro.py --help")
    a = ap.parse_args()

    r = {}
    if a.json_file:
        try: raw = sys.stdin.read() if a.json_file == "-" else Path(a.json_file).read_text()
        except OSError as e: die(f"--json-file {a.json_file}: cannot read it ({e.strerror})")
    else: raw = a.json
    if raw:
        try: r = json.loads(raw)
        except ValueError as e: die(f"the JSON is not valid ({str(e)[:60]}). An apostrophe or a quote inside a shell argument often breaks it: write it to a file and use --json-file FILE.")
        if not isinstance(r, dict): die("the JSON must be one object {...}")
        if any(k in r for k in ("id", "utc", "branch", "model")): r["external"] = True       # it names its own author, date or branch: an imported retro
    r.setdefault("task", a.task); r.setdefault("outcome", a.outcome)
    r.setdefault("project", a.project); r.setdefault("model", a.model); r.setdefault("scope", a.scope)
    fb = r.setdefault("skill_feedback", []) + [parse_skill(s) for s in a.skill]
    r["skill_feedback"] = fb
    r["skills_used"] = sorted(set(r.get("skills_used", []) + [f["skill"] for f in fb]))
    r["gotchas"] = r.get("gotchas", []) + a.gotcha
    r["procedures"] = r.get("procedures", []) + [
        {"name": p.split(":")[0], **({"steps": int(p.split(":")[1])} if ":" in p and p.split(":")[1].isdigit() else {})}
        for p in a.procedure]
    r["corrections"] = r.get("corrections", []) + a.correction
    cs = dict(r.get("correction_sources") or {})
    for c in a.correction: cs[c] = a.correction_from
    if cs: r["correction_sources"] = cs
    r["guardrail_ideas"] = r.get("guardrail_ideas", []) + a.guardrail
    if a.time_lost: r["time_lost_on"] = a.time_lost
    if a.went_well: r["went_well"] = a.went_well
    r.setdefault("id", uuid.uuid4().hex[:12])
    r.setdefault("utc", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    r.setdefault("day", clock.today().isoformat())          # Albert's day (US Eastern): a note at 22:30 on the 14th is the 14th, not the 15th
    r.setdefault("branch", branch())
    try:  # content fingerprint: lets the Stop hook know this retro covers the current work
        r["fingerprint"] = subprocess.check_output(["bash", str(ROOT / "scripts/fingerprint.sh"), str(ROOT)], text=True).strip()
    except Exception:
        r["fingerprint"] = ""
    if not r.get("task") or not r.get("outcome"): die("--task and --outcome are required (--outcome is success, partial or fail)")
    validate(r)

    out = ROOT / "learning/retros" / (r["branch"].replace("/", "-") + ".jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as fh: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"retro {r['id']} → {out.relative_to(ROOT)}  (run: python scripts/learn.py)")

if __name__ == "__main__":
    main()
