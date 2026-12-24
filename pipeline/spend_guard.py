#!/usr/bin/env python3
"""The ONE money guard for every paid job (final fixes G14, G15, G16; 15 Dec 2026). Albert's rule: "A compute run that costs up to $1 may go ahead. Anything above $1:
state the cost and wait for approval." Raised on 19 Dec 2026, 05:02 ET: "Update the limit to $3 going forward": the limit is ops/engine.json run_limit_usd (now $3).

  worst case of a run = price per hour x timeout x jobs (a job with no timeout is refused: nothing bounds its cost).
  A run needs a RECORDED approval when
    - its worst case is above the per-run limit (ops/engine.json run_limit_usd: $3 from 19 Dec 2026; $1 before), or
    - this launch's worst case added to what the cost ledger already logs for the video, or for the month, would pass a budget in ops/engine.json
      (video_budget_usd, month_budget_usd): many launches under the limit are not unlimited.
  The logged spend is read and added up by pipeline/qa/spend.py (the same function scripts/engine.py uses): one way of counting, and no environment variable or flag can point it at
  another file. The three numbers are always printed: logged for the video, logged for the month, this launch's worst case.
  A recorded approval is a row of memory/APPROVALS.md for THIS video, answered yes, dated today or yesterday (scripts/clock.py), whose box text names a spend ($) at or above
  the worst case, AND which scripts/approve.py's own check holds for (approve.row_problem: the same words are on that video's status.md in Albert's written form).
  A row typed into the ledger alone is refused with a line that says to use `approve.py record`. This file never writes the ledger. There is no environment override:
  tests give `rows=` to the functions, or run in a scratch copy of the repo.
usage (a check, never starts anything): python3 pipeline/spend_guard.py FLAVOR TIMEOUT_SECONDS [--jobs N] [--video FOLDER] [--approval "box words"]"""
import datetime, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
def _run_limit():
    """Albert's per-run limit (19 Dec 2026, 05:02 ET: "Update the limit to $3 going forward"; it was $1): ops/engine.json run_limit_usd, read
    through scripts/engine.py settings() like the budgets (its DEFAULTS hold the same $3). One number for every launcher; no environment override."""
    import engine
    try: v = float(engine.settings()['run_limit_usd'])
    except (ValueError, KeyError, TypeError) as e: raise SystemExit(f'REFUSED: ops/engine.json run_limit_usd is not a number ({type(e).__name__}): the money guard needs Albert\'s per-run limit')
    if v <= 0: raise SystemExit(f'REFUSED: ops/engine.json run_limit_usd is {v}: it must be above 0')
    return v
LIMIT = _run_limit()
PRICE_H = {'t4-small': 0.40, 'a100-large': 2.50}        # Hugging Face Jobs, dollars an hour (a100-large: the lead's figure, about $2.50)
MAX_TIMEOUT = 4 * 3600


def price_of(flavor):
    if flavor not in PRICE_H: raise SystemExit(f'REFUSED: no price known for the flavor {flavor!r}: add it to pipeline/spend_guard.py PRICE_H before any job of that kind')
    return PRICE_H[flavor]


def worst_case(flavor, timeout, jobs=1):
    """price x timeout x jobs. No timeout (or one outside 60 s to 4 h) is refused: without it nothing bounds the cost."""
    if not timeout or timeout < 60 or timeout > MAX_TIMEOUT: raise SystemExit(f'REFUSED: --timeout {timeout}: a job needs a timeout between 60 s and {MAX_TIMEOUT} s (4 h); worst case = price x timeout, so none given means no bound')
    if jobs < 1: raise SystemExit(f'REFUSED: a round of {jobs} job(s): the number of jobs must be at least 1')
    return timeout / 3600 * price_of(flavor) * jobs


def _row_date(text):
    m = re.match(r'^(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})$', text.strip())
    if not m: return None
    return datetime.date(int(m.group(3)), 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m.group(2)) + 1, int(m.group(1)))


def approval_problem(video, phrase, worst, rows, today, verify=None):
    """None when ONE ledger row is for this video, matches `phrase` in its box text, names a spend of at least `worst` dollars, is dated today or yesterday, and holds up under
    approve.row_problem (verify(row) -> reason or None; the real one by default); else the reason. rows = approve.ledger_rows(); today = clock.today()."""
    if not (phrase or '').strip(): return 'no approval named'
    norm = lambda t: ' '.join(str(t).lower().split())
    every = [r for r in rows if r['video'] == video and norm(phrase) in norm(r['box'])]
    mine = [r for r in every if r.get('yn') == 'yes']                      # only a row marked yes is an approval (a "no" row is his refusal)
    if every and not mine: return f'the row of memory/APPROVALS.md for {video} that has "{phrase}" in its box text is marked no: Albert said no, so this is not approved'
    if not mine: return f'no row of memory/APPROVALS.md for {video} has "{phrase}" in its box text'
    if len(mine) > 1: return f'{len(mine)} rows of memory/APPROVALS.md for {video} match "{phrase}": name one (use more of its box text)'
    r = mine[0]; d = _row_date(r['date'])
    if d is None: return f"the row's date {r['date']!r} is not written like 14 Dec 2026"
    if not (today - datetime.timedelta(days=1) <= d <= today): return f"the row is dated {r['date']}: Albert's yes counts today and yesterday only ({today.isoformat()}), ask again"
    sums = [float(x.replace(',', '')) for x in re.findall(r'\$\s*(\d[\d,]*(?:\.\d+)?)', r['box'])]
    if not sums: return f"the row's box text ({r['box']!r}) names no spend (a $ amount): the box must say what he approved spending"
    if max(sums) + 1e-9 < worst: return f"the row approves ${max(sums):.2f} but the worst case for this round is ${worst:.2f}: ask for the larger amount"
    if verify is None:
        import approve; verify = approve.row_problem
    bad = verify(r)
    if bad: return bad
    return None


def utc_month(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m')


def unshared():
    """Before money is spent: read the other machines' rows (scripts/records.py). -> dollars to count on top of what is logged: 0, or one run limit when
    another machine logged a cost this week and GitHub's ledger has not been read for 30 minutes, or nobody has read it for a day. A source that is
    damaged or was never read raises records.Damaged."""
    import records
    records.refresh(max_age=60, root=ROOT)
    bad = records.unproven(ROOT)
    if bad: raise records.Damaged('the spend is not known, a part of the ledger is damaged or unread: ' + '; '.join(bad[:3]) + '. Put that right, then run again.')
    m = records.unseen_minutes(ROOT)
    if m is None or m <= 30: return 0.0
    print(f"MONEY: another machine logged costs this week and GitHub's ledger has not been read for {'ever' if m == float('inf') else f'{m:.0f} min'}: ${LIMIT:g} is added to the video and month totals")
    return LIMIT


def logged(video, today):
    """-> (dollars logged for the video, dollars logged this month, video budget, month budget): pipeline/qa/spend.py over the ledger, scripts/engine.py's settings.
    Rows carry UTC stamps and `today` is Albert's day: around a month's end the two months differ, and the larger figure is taken."""
    import engine, spend
    s = engine.settings(); extra = unshared(); rows = spend.read(root=ROOT)      # the union, read once: every work copy's rows
    month = max(spend.spend(month=m, rows=rows) for m in {today.strftime('%Y-%m'), utc_month()})
    return (spend.spend(video=video, rows=rows) + extra if video else 0.0), month + extra, float(s['video_budget_usd']), float(s['month_budget_usd'])


def check(worst, video, approval='', rows=None, today=None, verify=None, spent=None):
    """-> (message or None, line of the three numbers). None = the run may go ahead. `rows`, `today`, `verify` and `spent` ((video $, month $, video budget, month budget))
    are for tests; by default the ledger, the clock, approve.row_problem and the logged spend are read from this repo."""
    if today is None:
        import clock; today = clock.today()
    import records
    try: vs, ms, vb, mb = spent if spent is not None else logged(video, today)
    except records.Damaged as e: return f'REFUSED: {e}', f"this launch's worst case ${worst:.2f}; the logged spend could not be read"
    nums = f"logged for this video ${vs:.2f}, logged this month ${ms:.2f}, this launch's worst case ${worst:.2f} (limits: ${LIMIT:.2f} a run, ${vb:.2f} a video, ${mb:.2f} a month)"
    why = []
    if worst > LIMIT + 1e-9: why.append(f'its worst case ${worst:.2f} is above the ${LIMIT:.2f} limit')
    if video and vs + worst > vb + 1e-9: why.append(f'${vs:.2f} already logged for this video plus ${worst:.2f} would pass the ${vb:.2f} video budget')
    if ms + worst > mb + 1e-9: why.append(f'${ms:.2f} already logged this month plus ${worst:.2f} would pass the ${mb:.2f} month budget')
    if not why: return None, nums
    if rows is None:
        import approve; rows = approve.ledger_rows()
    bad = approval_problem(video, approval, worst, rows, today, verify)
    if bad is None: return None, nums
    return ("REFUSED: " + '; '.join(why) + f", and there is no recorded approval ({bad}).\n"
            f"Albert's rule: a paid run up to ${LIMIT:g} may go ahead; above ${LIMIT:g}, state the cost and wait for his approval (\"Update the limit to $3 going forward\", 19 Dec 2026; it was $1).", nums)


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(description='Check what a paid job would cost and whether it may go ahead. Starts nothing.')
    a.add_argument('flavor'); a.add_argument('timeout', type=int); a.add_argument('--jobs', type=int, default=1); a.add_argument('--video', default=''); a.add_argument('--approval', default='')
    o = a.parse_args()
    w = worst_case(o.flavor, o.timeout, o.jobs); msg, nums = check(w, o.video, o.approval)
    print(nums); print(msg or 'ok: within the limits (or a recorded approval covers it)'); sys.exit(1 if msg else 0)
