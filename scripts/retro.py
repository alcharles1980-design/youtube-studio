#!/usr/bin/env python3
"""Append a task retro: the input to the learning loop. Works for any agent or LLM.

Flags (repeatable where it makes sense):
  python scripts/retro.py --task "gamma v2 backtest" --outcome success \
      --skill gamma-levels:ok --skill pattern-scan:fail:"missed weekly bars":"add weekly step" \
      --gotcha "Alpaca options trades need start=" --procedure "rebuild ADV lists:6" \
      --correction "use the four lists, not five" --guardrail "block writes to stats DB" \
      --scope general --model claude-opus-5-5

Or the whole retro as JSON:   python scripts/retro.py --json '{"task": "...", "outcome": "success", ...}'
Skill format: name:ok | name:fail:"lesson":"fix" | name:deviated:"lesson"
"""
import argparse, json, subprocess, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def branch():
    try: b = subprocess.check_output(["git", "-C", str(ROOT), "branch", "--show-current"], text=True).strip()
    except Exception: b = ""
    return b or "default"

def validate(r):
    schema = json.loads((ROOT / "learning/retro.schema.json").read_text())
    try:
        import jsonschema
        jsonschema.validate(r, schema)
    except ImportError:  # minimal fallback check
        missing = [k for k in schema["required"] if k not in r]
        if missing: sys.exit(f"retro missing {missing}")
        if r["outcome"] not in ("success", "partial", "fail"): sys.exit("outcome must be success|partial|fail")

def parse_skill(s):
    parts = s.split(":", 3)
    d = {"skill": parts[0], "result": parts[1] if len(parts) > 1 else "ok"}
    if len(parts) > 2: d["lesson"] = parts[2]
    if len(parts) > 3: d["fix"] = parts[3]
    return d

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json"); ap.add_argument("--task"); ap.add_argument("--outcome")
    ap.add_argument("--project", default=""); ap.add_argument("--model", default="unknown")
    ap.add_argument("--scope", default="project", choices=["project", "general"])
    ap.add_argument("--skill", action="append", default=[]); ap.add_argument("--gotcha", action="append", default=[])
    ap.add_argument("--procedure", action="append", default=[]); ap.add_argument("--correction", action="append", default=[])
    ap.add_argument("--guardrail", action="append", default=[])
    ap.add_argument("--time-lost", default=""); ap.add_argument("--went-well", default="")
    a = ap.parse_args()

    r = json.loads(a.json) if a.json else {}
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
    r["guardrail_ideas"] = r.get("guardrail_ideas", []) + a.guardrail
    if a.time_lost: r["time_lost_on"] = a.time_lost
    if a.went_well: r["went_well"] = a.went_well
    r.setdefault("id", uuid.uuid4().hex[:12])
    r.setdefault("utc", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    r.setdefault("branch", branch())
    try:  # content fingerprint: lets the Stop hook know this retro covers the current work
        r["fingerprint"] = subprocess.check_output(["bash", str(ROOT / "scripts/fingerprint.sh"), str(ROOT)], text=True).strip()
    except Exception:
        r["fingerprint"] = ""
    if not r.get("task") or not r.get("outcome"): sys.exit("--task and --outcome are required")
    validate(r)

    out = ROOT / "learning/retros" / (r["branch"].replace("/", "-") + ".jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as fh: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"retro {r['id']} → {out.relative_to(ROOT)}  (run: python scripts/learn.py)")

if __name__ == "__main__":
    main()
