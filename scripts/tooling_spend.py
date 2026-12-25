#!/usr/bin/env python3
"""tooling_spend.py: the Hugging Face build's own spend against Albert's cap (PILOT_LESSONS 203; 21 Dec 2026: "Up to $10").

  python3 scripts/tooling_spend.py                 prints "tooling $X.XX of $10.00" (exit 1 past the cap)
  python3 scripts/tooling_spend.py add WHAT USD    log one tooling row (what is prefixed "tooling: "; branch from git; est and actual USD)
  python3 scripts/tooling_spend.py room USD        exit 1 unless USD more still fits under the cap
Every launch of a build job runs `room` first. The sum comes from pipeline/qa/spend.py (one function)."""
import csv, datetime, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('pipeline/qa', 'pipeline'): sys.path.insert(0, str(ROOT / _d))
import spend as S


def _guard():
    import spend_guard      # the one money guard: its reader of a limit, of the settings file, of the ledger and of an amount (one rule for each, shared with every launcher)
    return spend_guard


def cap():
    """Albert's tooling cap (21 Dec 2026: up to $10): ops/engine.json tooling_budget_usd through spend_guard.limit_of, or a named refusal. A file that could not be read used to
    read as $10, and NaN, inf, 0, a negative or a huge figure were taken as the cap. Read when asked for, never at import."""
    g = _guard(); return g.limit_of(g.settings(), 'tooling_budget_usd')


def __getattr__(name):
    if name == 'CAP': return cap()      # tooling_spend.CAP, as pipeline/render/cloud_render.py prints it
    raise AttributeError(name)


def total(costs=None, rows=None):
    """the tooling rows' sum by the one adder. The rows come through spend_guard.ledger(): a missing, empty or headerless ledger, or a row whose amount is not an amount, is a
    named refusal (it used to read as $0.00 spent, so the cap never refused). `rows` given by a caller are added as they are."""
    if rows is None: rows = _guard().ledger(costs)
    elif not isinstance(rows, (list, tuple)) or not all(isinstance(r, dict) for r in rows): raise SystemExit(f'REFUSED: the rows handed to the tooling sum are a {type(rows).__name__}, not ledger rows. Nothing is launched.')
    return S.spend(kind='tooling', rows=rows)


def add(what, usd, branch=None, costs=None):
    g = _guard(); usd = g.amount_value(usd, 'the amount of a tooling row')
    for n, v, ok in (('what it was for', what, isinstance(what, str) and bool(what.strip())), ('the branch', branch, branch is None or isinstance(branch, str)), ('the ledger', costs, costs is None or isinstance(costs, (str, pathlib.PurePath)))):
        if not ok: raise SystemExit(f'REFUSED: a tooling row needs {n} as text; it was {str(v)[:40]!r} ({type(v).__name__}). Nothing was written.')
    import engine; f = pathlib.Path(costs) if costs is not None else engine.COSTS      # with no ledger named: the one the guard reads (scripts/engine.py COSTS), never a second idea of where it is
    g.ledger(f)      # the row goes into a ledger the guard can read, or nowhere: a row added to a missing file made a ledger with no header line
    branch = branch or subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or 'ops/hf-phase1'
    with f.open('a', newline='') as fh:
        csv.writer(fh, lineterminator='\n').writerow([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), branch, 'youtube-studio', 'huggingface',
                                 what if what.startswith('tooling:') else f'tooling: {what}', usd, usd, 'Albert 21 Dec 2026 (up to $10 tooling)'])


def room(usd, costs=None, rows=None):
    """True when `usd` more still fits under the cap. A figure that is not a finite amount at or above 0, a cap or a ledger that cannot be read: a named refusal (SystemExit)."""
    return total(costs, rows) + _guard().amount_value(usd, 'the amount asked of the tooling cap') <= cap() + 1e-9


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['add'] and len(a) == 3: add(a[1], a[2])
    elif a[:1] == ['room'] and len(a) == 2: sys.exit(0 if room(a[1]) else (print(f'REFUSED: tooling ${total():.2f} + ${a[1]} is past the ${cap():g} cap') or 1))
    elif a: sys.exit('REFUSED: tooling_spend.py takes no arguments, `add WHAT USD` or `room USD` (it got: ' + ' '.join(x[:20] for x in a[:4]) + '). Nothing was written.')      # a missing or an extra word used to be read as "print the total"
    else: print(f'tooling ${total():.2f} of ${cap():.2f}'); sys.exit(1 if total() > cap() else 0)
