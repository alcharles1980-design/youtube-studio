#!/usr/bin/env python3
"""How well is the agent team working? Summarises the ledgers and the cost log.

    python scripts/metrics.py            # last 30 days
    python scripts/metrics.py --days 7
"""
import csv, glob, sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 30
since = datetime.now(timezone.utc) - timedelta(days=days)

def ts(s):
    try: return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception: return None

rows = []
for f in glob.glob(str(ROOT / "sessions/ledger/*.csv")):
    with open(f) as fh:
        rows += [r for r in csv.DictReader(fh) if (t := ts(r.get("utc", ""))) and t >= since]

ev = Counter(r["event"] for r in rows)
agents = Counter(r["detail"] for r in rows if r["event"] == "agent_done")
blocks = Counter(r["detail"] for r in rows if r["event"] in ("blocked", "ask"))
branches = {r["branch"] for r in rows}

print(f"Agent-team metrics, last {days} days")
print(f"  sessions started {ev['session_start']} · ended {ev['session_end'] + ev['session_end_manual']} · branches {len(branches)}")
print(f"  context compactions {ev['compact']} · stop wrap-ups {ev['stop']}")
print(f"  guardrail blocks {ev['blocked']} · approval prompts {ev['ask']}")
retros = []
import json
for f in glob.glob(str(ROOT / "learning/retros/*.jsonl")):
    for line in open(f):
        if line.strip():
            r = json.loads(line)
            if (t := ts(r.get("utc", ""))) and t >= since: retros.append(r)
stops = ev["stop"] + ev["retro_missing"]
cov = (ev["stop"] / stops * 100) if stops else 0
print(f"  learning: {len(retros)} retros · retro coverage {cov:.0f}% of wrap-ups · corrections {ev['correction']} · urgent hits {ev['learning_urgent']}")
used = Counter(r["detail"] for r in rows if r["event"] == "skill_used")
if used: print("  skills used: " + ", ".join(f"{k} {v}" for k, v in used.most_common(8)))
fails = Counter(fb["skill"] for r in retros for fb in r.get("skill_feedback", []) if fb["result"] != "ok")
if fails: print("  skill problems: " + ", ".join(f"{k} {v}" for k, v in fails.most_common(5)))
if agents: print("  agents used: " + ", ".join(f"{a} {n}" for a, n in agents.most_common(8)))
if blocks: print("  top guardrail hits: " + "; ".join(f"{b[:60]} ×{n}" for b, n in blocks.most_common(5)))

sys.path.insert(0, str(ROOT / "pipeline/qa")); import spend      # the rows of every work copy (scripts/records.py)
c = [r for r in spend.read(root=ROOT) if (t := ts(r.get("utc", ""))) and t >= since]
if c:
    tot = sum(float(r.get("actual_usd") or r.get("est_usd") or 0) for r in c)
    by = Counter()
    for r in c: by[r["service"]] += float(r.get("actual_usd") or r.get("est_usd") or 0)
    print(f"  spend ${tot:.2f}" + (" (" + ", ".join(f"{k} ${v:.2f}" for k, v in by.most_common()) + ")" if by else ""))

backlog = ROOT / ".claude/skills/BACKLOG.md"
if backlog.exists():
    print(f"  skill candidates waiting: {backlog.read_text().count('| candidate |')}")
