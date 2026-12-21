#!/usr/bin/env python3
"""tooling_spend.py: the Hugging Face build's own spend against Albert's cap (PILOT_LESSONS 203; 21 Dec 2026: "Up to $10").

  python3 scripts/tooling_spend.py                 prints "tooling $X.XX of $10.00" (exit 1 past the cap)
  python3 scripts/tooling_spend.py add WHAT USD    log one tooling row (what is prefixed "tooling: "; branch from git; est and actual USD)
  python3 scripts/tooling_spend.py room USD        exit 1 unless USD more still fits under the cap
Every launch of a build job runs `room` first. The sum comes from pipeline/qa/spend.py (one function)."""
import csv, datetime, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import spend as S
def _cap():
    import json
    try: return float(json.loads((ROOT / 'ops/engine.json').read_text()).get('tooling_budget_usd', 10))
    except (OSError, ValueError): return 10.0
CAP = _cap()      # ops/engine.json tooling_budget_usd (Albert, 21 Dec 2026: up to $10)


def total(costs=None, rows=None): return S.spend(kind='tooling', costs=costs, rows=rows)


def add(what, usd, branch=None, costs=None):
    f = pathlib.Path(costs or S.COSTS)
    branch = branch or subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or 'ops/hf-phase1'
    with f.open('a', newline='') as fh:
        csv.writer(fh).writerow([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), branch, 'youtube-studio', 'huggingface',
                                 what if what.startswith('tooling:') else f'tooling: {what}', usd, usd, 'Albert 21 Dec 2026 (up to $10 tooling)'])


def room(usd, costs=None, rows=None): return total(costs, rows) + float(usd) <= CAP + 1e-9


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['add'] and len(a) >= 3: add(a[1], a[2])
    elif a[:1] == ['room'] and len(a) >= 2: sys.exit(0 if room(a[1]) else (print(f'REFUSED: tooling ${total():.2f} + ${a[1]} is past the ${CAP:g} cap') or 1))
    else: print(f'tooling ${total():.2f} of ${CAP:.2f}'); sys.exit(1 if total() > CAP else 0)
