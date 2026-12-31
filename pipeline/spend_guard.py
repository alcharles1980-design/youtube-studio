#!/usr/bin/env python3
"""The ONE money guard for every paid job (final fixes G14, G15, G16; 15 Dec 2026). Albert's rule: "A compute run that costs up to $1 may go ahead. Anything above $1:
state the cost and wait for approval." Raised on 19 Dec 2026, 05:02 ET: "Update the limit to $3 going forward": the limit is ops/engine.json run_limit_usd (now $3).

  worst case of a run = price per hour x timeout x jobs (a job with no timeout is refused: nothing bounds its cost).
  A run needs a RECORDED approval when
    - its worst case is above the per-run limit (ops/engine.json run_limit_usd: $3 from 19 Dec 2026; $1 before), or
    - this launch's worst case added to what sessions/costs.csv already logs for the video, or for the month, would pass a budget in ops/engine.json
      (video_budget_usd, month_budget_usd): many launches under the limit are not unlimited. What ONE video may cost is scripts/engine.py video_budget(): the general
      video_budget_usd, or that video's own figure (ops/engine.json video_budgets, or a ticked box of its status.md).
  The logged spend is read by scripts/engine.py's own functions (video_spend, month_spend): one way of counting, and no environment variable or flag can point it at
  another file. The three numbers are always printed: logged for the video, logged for the month, this launch's worst case.
  REPO TEST RUNS (Albert, 24 Dec 2026, 16:42 ET: "Make test budget 20"): spend booked under TEST_LINE ('repo-checks': the suite and test-file runs of pipeline/cloud_checks.py)
  is judged against its OWN line, ops/engine.json test_month_budget_usd ($30 for December 2026, Albert 26 Dec; back to $20 from January) a calendar month, counted as the month budget is counted, and NOT against the video budget. The run
  limit and the month budget hold for it as for everything else, and its spend still counts toward the month budget. The printed line names the limits that applied.
  The line belongs to what a job IS, not to the name it is booked under: only a launch of kind TEST_KIND (the check launcher's) may use the name; any other launch that
  gives the name is refused by test_run_problem(): in check() here (so in paidjob.guard, which states the kind to it), in paidjob.start and in cloud_render.video_guard. No approval lifts that refusal.
  ONE MONTH (attack pass 1, 24 Dec 2026): a month in this guard is the UTC month of pipeline/paidjob.py now_utc(), the clock every row and run record is stamped with: month_now().
  The US Eastern day (scripts/clock.py) is used only for the date of an approval. Before, the month was the Eastern day's, and for the last hours of a month finished runs were in no total.
  FAILS CLOSED: a limit in ops/engine.json that is not a finite number above 0 and at most LIMIT_CEILING (limit_of), a settings file that cannot be read, a ledger that is missing or cannot
  be read as the ledger, and a ledger row whose amount is not a finite number at or above 0 (ledger(), which names the row) each refuse the launch with a named line. Nothing is read at import.
  A recorded approval is a row of memory/APPROVALS.md for THIS video, answered yes, dated today or yesterday (scripts/clock.py), whose box text says "spend" and "up to $X",
  with X at or above what the launch would reach under every cap it passes, and names each of those caps: "this run", "this video", "this month" (a box that names none is
  for this run only; box_cap, P132), AND which scripts/approve.py's own check holds for (approve.row_problem: the same words are on that video's status.md in Albert's written form).
  A row typed into the ledger alone is refused with a line that says to use `approve.py record`. This file never writes the ledger. There is no environment override:
  tests give `rows=` to the functions, or run in a scratch copy of the repo.
usage (a check, never starts anything): python3 pipeline/spend_guard.py FLAVOR TIMEOUT_SECONDS [--jobs N] [--video FOLDER] [--approval "box words"]"""
import csv, datetime, math, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
HEADER = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by'.split(',')      # the ledger's first line, as paidjob.cost_row writes it
PROJECT = 'youtube-studio'
STAMP = re.compile(r'[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T[0-9]{2}:[0-9]{2}:[0-9]{2}Z')
AMOUNT = re.compile(r'-?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?')      # a plain number as the writers write one (ASCII digits; no sign but a minus, no `_`, no words): float() alone also takes 1_9.95, +5, nan and digits of other scripts      # the UTC stamp as paidjob.now_utc writes it; its first 7 characters are the row's month
DUST = 0.005                # dollars: an amount down to minus half a cent is rounding dust (the adder rounds its total to 2 places); the real ledger has one, an estimate of -0.0003 (21 Dec 2026)


def settings():
    """scripts/engine.py settings(), or a named refusal when ops/engine.json cannot be read (it used to end in a raw JSONDecodeError)."""
    import engine
    try: return engine.settings()
    except (OSError, ValueError) as e: raise SystemExit(f'REFUSED: ops/engine.json cannot be read ({type(e).__name__}: {str(e)[:140]}): the money guard needs Albert\'s limits')


def limit_value(v, name):
    """`v` as a limit in dollars, or a named refusal: a finite number above 0 and at most LIMIT_CEILING. `name` says where the figure came from. The ONE rule for every limit,
    whether it is read from ops/engine.json (limit_of) or handed to check() by a caller in `spent`."""
    import engine      # the rule itself is scripts/engine.py limit_problem (the engine's brakes ask it too, and the engine runs where pipeline/ is not copied)
    x, why = engine.limit_problem(v)
    if why: raise SystemExit(f"REFUSED: {name} {why}: the money guard needs every one of Albert's limits")
    return x


def amount_value(v, name):
    """`v` as dollars already spent or about to be spent, or a named refusal: a finite number at or above 0 (rounding dust down to -DUST passes, as in ledger()). A NaN here
    makes every comparison in check() false, so nothing would refuse; a negative figure lowers a total."""
    try: v = float(v) if not isinstance(v, bool) else float('x')      # true is not an amount
    except (ValueError, TypeError, OverflowError) as e: raise SystemExit(f'REFUSED: {name} is not a number ({type(e).__name__}): the money guard cannot judge a launch on it. Nothing is launched.')
    if not math.isfinite(v) or v < -DUST: raise SystemExit(f'REFUSED: {name} is {v}: it must be a finite amount at or above 0. Nothing is launched.')
    return v


def limit_of(s, key, default=None):
    """one limit of Albert's from the settings `s`, in dollars: a finite number above 0 and at most LIMIT_CEILING, or a named refusal. The ONE reader of every limit the guard
    compares against (the run limit, the video budget, the test line, the month budget, the tooling cap): a NaN made every comparison false, so the limit never refused (attack pass 1)."""
    try: v = s.get(key, default)      # no default given: a missing key reads as None, which is not a number
    except (AttributeError, TypeError) as e: raise SystemExit(f'REFUSED: ops/engine.json {key} is not a number ({type(e).__name__}): the money guard needs every one of Albert\'s limits')
    return limit_value(v, f'ops/engine.json {key}')


def _run_limit():
    """Albert's per-run limit (19 Dec 2026, 05:02 ET: "Update the limit to $3 going forward"; it was $1): ops/engine.json run_limit_usd, read
    through scripts/engine.py settings() like the budgets (its DEFAULTS hold the same $3). One number for every launcher; no environment override."""
    return limit_of(settings(), 'run_limit_usd')


def __getattr__(name):
    """spend_guard.LIMIT, read when it is asked for and never at import: a broken ops/engine.json must not stop `cloud_checks.py --help`, a collect of a paid job or an import."""
    if name == 'LIMIT': return _run_limit()
    if name == 'LIMIT_CEILING':
        import engine; return engine.LIMIT_CEILING      # one place for the ceiling: scripts/engine.py
    raise AttributeError(name)


def month_now():
    """the month every figure of this guard is for: the UTC month of paidjob.now_utc(), the clock that stamps every ledger row and every run record. 'YYYY-MM'."""
    import paidjob
    return paidjob.now_utc()[:7]


def ledger(path=None):
    """the rows of sessions/costs.csv for this project, for the guard's sums, or a named refusal (`path`: another ledger file, for scripts/tooling_spend.py's `costs=`; no
    guard of a launch passes one): the file must be there, start with the header, and every row must have its
    cells, a project, a UTC stamp and amounts that are empty or a finite number at or above 0 (rounding dust down to -DUST passes). The adder (pipeline/qa/spend.py) reads a
    missing file as no rows and an odd amount as $0: fine for a status line, not for a launch (attack pass 1: each of those allowed a launch)."""
    import engine
    if path is not None and not isinstance(path, (str, pathlib.PurePath)): raise SystemExit(f'REFUSED: the ledger to read was given as a {type(path).__name__}, not a path. Nothing is launched.')
    name = 'sessions/costs.csv' if path is None else str(path)
    bad = lambda why: SystemExit(f'REFUSED: {name} {why}: the money guard cannot tell what is already spent, so nothing is launched. Mend the file (git shows its last good state); do not delete it.')
    try:
        with open(engine.COSTS if path is None else path, newline='') as fh: lines = list(csv.reader(fh))
    except FileNotFoundError: raise bad('is missing')
    except (OSError, ValueError, csv.Error) as e: raise bad(f'cannot be read as the ledger ({type(e).__name__})')
    if not lines or lines[0] != HEADER: raise bad(f"does not start with its header line ({','.join(HEADER)})")
    out, dust = [], 0.0
    for n, r in enumerate(lines[1:], 2):
        if not r: continue      # an empty line
        if len(r) != len(HEADER): raise bad(f'row {n} has {len(r)} cells, not {len(HEADER)}')
        d = {k: c.strip() for k, c in zip(HEADER, r)}      # every cell stripped ONCE, here; every adder is handed this row, so no reader judges a cell another one reads differently
        if not d['project']: raise bad(f'row {n} names no project')
        if not STAMP.fullmatch(d['utc']): raise bad(f'row {n} has no UTC stamp ({d["utc"][:25]!r}; it is written like 2026-12-24T17:00:00Z): the stamp says which month the row is in')
        if not d['est_usd'] and not d['actual_usd']: raise bad(f'row {n} has no amount (est_usd and actual_usd are both empty): a row is an estimate or a cost')
        for c in ('est_usd', 'actual_usd'):
            cell = d[c]
            if not cell: continue
            try: v = float(cell) if AMOUNT.fullmatch(cell) else float('not a plain number')
            except ValueError: raise bad(f'row {n}: {c} is {cell[:25]!r}, not a plain number')
            if not math.isfinite(v): raise bad(f'row {n}: {c} is {cell[:25]!r}, not a finite amount')
            if v < 0:      # rounding dust: counted as 0, and all of it together may not pass the dust line either (400 rows of -0.005 lowered a total by $2)
                dust += v; d[c] = '0'
                if dust < -DUST: raise bad(f'row {n}: {c} is {cell[:25]!r}, and the amounts below 0 now add up to {dust:.4f}: more than rounding dust')
        if d['project'] != PROJECT:
            if ''.join(d['project'].lower().split()) == PROJECT: raise bad(f"row {n}: its project is written {d['project']!r}, not {PROJECT!r}: the row would be left out of every total")
            continue      # another project's row
        out.append(d)
    return out
TEST_LINE = 'repo-checks'      # the name paid repo test runs are booked under (pipeline/cloud_checks.py REPO_VIDEO is this name): their own line, not a video's budget
TEST_KIND = 'check'            # the kind of job that may book under it (pipeline/cloud_checks.py KIND is this kind: its suite, shard and test-file jobs)


def test_run_problem(video, kind):
    """None, or the refusal for a launch that gives the test line's name and is not a repo test run. The kind is stated by the launcher (paidjob.start's own `kind`);
    a caller that states none (the command line here, a launcher that calls check() itself) is not a repo test run."""
    if video == TEST_LINE and kind != TEST_KIND:
        return f"REFUSED: {TEST_LINE} is the test line: only repo test runs book against it (jobs of kind '{TEST_KIND}' from pipeline/cloud_checks.py; this launch is of kind {kind!r}). Book a video's job to its video."
    return None
PRICE_H = {'t4-small': 0.40, 'a100-large': 2.50}        # Hugging Face Jobs, dollars an hour (a100-large: the lead's figure, about $2.50)
MAX_TIMEOUT = 4 * 3600


def price_of(flavor):
    if not isinstance(flavor, str) or flavor not in PRICE_H: raise SystemExit(f'REFUSED: no price known for the flavor {flavor!r}: add it to pipeline/spend_guard.py PRICE_H before any job of that kind')
    return PRICE_H[flavor]


def worst_case(flavor, timeout, jobs=1):
    """price x timeout x jobs. No timeout (or one outside 60 s to 4 h) is refused: without it nothing bounds the cost."""
    plain = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and -1e9 <= v <= 1e9      # NaN, inf and a number too long to be one fail the range
    if not plain(timeout) or timeout < 60 or timeout > MAX_TIMEOUT: raise SystemExit(f'REFUSED: --timeout {str(timeout)[:40]}: a job needs a timeout between 60 s and {MAX_TIMEOUT} s (4 h); worst case = price x timeout, so none given means no bound')
    if not plain(jobs) or jobs < 1: raise SystemExit(f'REFUSED: a round of {str(jobs)[:40]} job(s): the number of jobs must be at least 1')
    return timeout / 3600 * price_of(flavor) * jobs


def _row_date(text):
    m = re.match(r'^(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})$', text.strip())
    if not m: return None
    return datetime.date(int(m.group(3)), 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m.group(2)) + 1, int(m.group(1)))


CAP_NAMES = dict(run=r'\bthis (?:run|round)\b', video=r'\bthis video\b', month=r'\bthis month\b')


def box_cap(box):
    """-> (X, the caps it names) for a box that says "spend" and "up to $X" (the lowest X when it says several), else (None, none). A box that names no cap is for this run only."""
    up = [float(x.replace(',', '')) for x in re.findall(r'(?i)\bup\s?to\s+\$\s*(\d[\d,]*(?:\.\d+)?)', box)]
    if not up or not re.search(r'(?i)\bspend', box): return None, set()
    return min(up), {k for k, rx in CAP_NAMES.items() if re.search(rx, box, re.I)} or {'run'}


def recorded_cap(video, scope, day=None):
    """-> the highest X of a standing recorded yes (approve.row_problem holds) of `video` whose box lifts the `scope` cap, else None. With `day` (a date): only a yes dated that
    day or the day before, as a launch of that day needed. For what was ALREADY spent (pipeline/qa/spend_check.py); a launch asks approval_problem."""
    import approve
    got = []
    for r in approve.in_force(approve.ledger_rows()):
        if r.get('video') != video or r.get('yn') != 'yes': continue
        cap, named = box_cap(r.get('box', '')); d = _row_date(r.get('date', ''))
        if scope not in named or (day is not None and (d is None or not day - datetime.timedelta(days=1) <= d <= day)): continue
        if approve.row_problem(r) is None: got.append(cap)
    return max(got, default=None)


def approval_problem(video, phrase, worst, rows, today, verify=None, need=None):
    """None when ONE ledger row is for this video, matches `phrase` in its box text, names a spend of at least `worst` dollars, is dated today or yesterday, and holds up under
    approve.row_problem (verify(row) -> reason or None; the real one by default); else the reason. rows = approve.ledger_rows(); today = clock.today()."""
    if not (phrase or '').strip(): return 'no approval named'
    norm = lambda t: ' '.join(str(t).lower().split())
    every = [r for r in rows if r['video'] == video and norm(phrase) in norm(r['box'])]
    import approve
    mine = [r for r in approve.in_force(rows) if r['video'] == video and norm(phrase) in norm(r['box']) and r.get('yn') == 'yes']    # a "no" row is his refusal; a later "no" or "not yet" takes a yes back
    last = next((r.get('yn') for r in reversed(every) if r.get('yn') != 'yes'), None)
    if every and not mine and last == 'not-yet': return f'memory/APPROVALS.md for {video} has "{phrase}" answered not yet: Albert has not approved this'
    if every and not mine: return f'the row of memory/APPROVALS.md for {video} that has "{phrase}" in its box text is marked no: Albert said no, so this is not approved'
    if not mine: return f'no row of memory/APPROVALS.md for {video} has "{phrase}" in its box text'
    if len(mine) > 1: return f'{len(mine)} rows of memory/APPROVALS.md for {video} match "{phrase}": name one (use more of its box text)'
    r = mine[0]; d = _row_date(r['date'])
    if d is None: return f"the row's date {r['date']!r} is not written like 14 Dec 2026"
    if not (today - datetime.timedelta(days=1) <= d <= today): return f"the row is dated {r['date']}: Albert's yes counts today and yesterday only ({today.isoformat()}), ask again"
    sums = [float(x.replace(',', '')) for x in re.findall(r'\$\s*(\d[\d,]*(?:\.\d+)?)', r['box'])]
    if not sums: return f"the row's box text ({r['box']!r}) names no spend (a $ amount): the box must say what he approved spending"
    if max(sums) + 1e-9 < worst: return f"the row approves ${max(sums):.2f} but the worst case for this round is ${worst:.2f}: ask for the larger amount"
    cap, named = box_cap(r['box'])
    for scope, reach in (need or {'run': worst}).items():      # P132: a yes lifts only the cap it names, and to its figure
        if scope not in named: return f"the row's box text does not lift the {scope} cap: it must say \"spend\", \"up to $X\" and \"this {scope}\" (${reach:.2f} or more)"
        if reach > cap + 1e-9: return f"the row approves up to ${cap:.2f} for this {scope} but this launch would take it to ${reach:.2f}: ask for the larger amount"
    if verify is None:
        import approve; verify = approve.row_problem
    bad = verify(r)
    if bad: return bad
    return None


def logged(video, today=None, month=None):
    """-> (dollars logged for the video, dollars logged this month, video budget, month budget): the ledger's rows through ledger(), added by the one adder
    (pipeline/qa/spend.py, as scripts/engine.py video_spend and month_spend add them), and the limits through limit_of(). The month is `month`, else month_now() (UTC);
    `today` is not used for it (callers still pass the Eastern day they hold)."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import spend
    s = settings(); rows = ledger()
    import engine
    cap = limit_of(s, 'video_budget_usd')      # the general limit must be readable, whatever this video's own figure is
    if video: cap = engine.video_budget(video, cap, s)[0]      # THE one answer to what this video may cost
    return (spend.spend(video=video, rows=rows) if video else 0.0), spend.spend(month=month or month_now(), rows=rows), cap, limit_of(s, 'month_budget_usd')


def logged_test(month=None):
    """the same four for a repo test run: (dollars logged for repo test runs THIS MONTH, dollars logged this month, the test line, month budget). The same rows and the same
    adder, held to the same month as the month budget's figure. The test line is ops/engine.json test_month_budget_usd, the ONE place its figure is written."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import spend
    s = settings(); rows = ledger(); month = month or month_now()
    return spend.spend(video=TEST_LINE, month=month, rows=rows), spend.spend(month=month, rows=rows), limit_of(s, 'test_month_budget_usd'), limit_of(s, 'month_budget_usd')


def check(worst, video, approval='', rows=None, today=None, verify=None, spent=None, kind=None):
    """-> (message or None, line of the three numbers). None = the run may go ahead. `rows`, `today`, `verify` and `spent` ((video $, month $, video budget, month budget))
    are for tests; by default the ledger, the clock, approve.row_problem and the logged spend are read from this repo. `kind` is the launcher's own kind of job: a repo
    test run (TEST_LINE with TEST_KIND) is judged on logged_test()'s four and the words say so; TEST_LINE with any other kind, or none, is refused by name."""
    for what, v, kinds in (('the video name', video, (str,)), ('the approval named', approval, (str, type(None))), ('the kind of job', kind, (str, type(None))), ('the day', today, (datetime.date, type(None))), ('the approval rows', rows, (list, tuple, type(None))), ('the check of an approval row', None if callable(verify) else verify, (type(None),))):
        if not isinstance(v, kinds) or (what == 'the approval rows' and v is not None and not all(isinstance(r, dict) for r in v)): raise SystemExit(f'REFUSED: {what} was handed to the money guard as a {type(v).__name__} ({str(v)[:40]!r}). Nothing is launched.')
    if video != video.strip(): raise SystemExit(f'REFUSED: the video name {video!r} has a space before or after it: its rows in the ledger would not be found under that name, so its budget would read $0.00. Nothing is launched.')
    worst = amount_value(worst, "this launch's worst case")      # first of all: a NaN worst case is above no limit and past no budget, and every line below prints it
    bad = test_run_problem(video, kind)
    if bad: return bad, f"this launch's worst case ${worst:.2f} (nothing was counted: the launch is refused by its name)"
    test = video == TEST_LINE
    if today is None:
        import clock; today = clock.today()
    if spent is not None:      # figures handed in by a caller (paidjob.guard adds open jobs to the ledger's; tests) are held to the same rules as the ones read here
        try: vs, ms, vb, mb = spent
        except (TypeError, ValueError) as e: raise SystemExit(f'REFUSED: the spend handed to the money guard is not its four figures ({type(e).__name__}). Nothing is launched.')
        vs, ms = amount_value(vs, f'the spend already logged for {"repo test runs" if test else "the video"} (handed to the money guard)'), amount_value(ms, 'the spend already logged for the month (handed to the money guard)')
        vb, mb = limit_value(vb, f'the {"test budget for the month" if test else "video budget"} handed to the money guard'), limit_value(mb, 'the month budget handed to the money guard')
    else: vs, ms, vb, mb = logged_test() if test else logged(video, today)
    LIMIT = _run_limit()
    what, line, name = ('repo test runs this month', f'${vb:.2f} a month for repo test runs', 'test budget for the month') if test else ('this video', f'${vb:.2f} a video', 'video budget')
    nums = f"logged for {what} ${vs:.2f}, logged this month ${ms:.2f}, this launch's worst case ${worst:.2f} (limits: ${LIMIT:.2f} a run, {line}, ${mb:.2f} a month)"
    why, need = [], {}
    if worst > LIMIT + 1e-9: why.append(f'its worst case ${worst:.2f} is above the ${LIMIT:.2f} limit'); need['run'] = worst
    if video and vs + worst > vb + 1e-9: why.append(f'${vs:.2f} already logged for {what} plus ${worst:.2f} would pass the ${vb:.2f} {name}'); need['month' if test else 'video'] = vs + worst      # the test line is a month's figure
    if ms + worst > mb + 1e-9: why.append(f'${ms:.2f} already logged this month plus ${worst:.2f} would pass the ${mb:.2f} month budget'); need['month'] = max(ms + worst, need.get('month', 0))
    if not why: return None, nums
    if rows is None:
        import approve; rows = approve.ledger_rows()
    bad = approval_problem(video, approval, worst, rows, today, verify, need)
    if bad is None: return None, nums
    return ("REFUSED: " + '; '.join(why) + f", and there is no recorded approval ({bad}).\n"
            f"Albert's rule: a paid run up to ${LIMIT:g} may go ahead; above ${LIMIT:g}, state the cost and wait for his approval (\"Update the limit to $3 going forward\", 19 Dec 2026; it was $1)."
            + ("\nFor a repo test run: pipeline/cloud_checks.py takes no --approval, so no approval can be named for it: a run past its line waits for the next UTC month, or for Albert to raise ops/engine.json test_month_budget_usd; a run past the run limit is split into smaller runs." if test else ''), nums)


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(description='Check what a paid job would cost and whether it may go ahead. Starts nothing.')
    a.add_argument('flavor'); a.add_argument('timeout', type=int); a.add_argument('--jobs', type=int, default=1); a.add_argument('--video', default=''); a.add_argument('--approval', default='')
    o = a.parse_args()
    w = worst_case(o.flavor, o.timeout, o.jobs); msg, nums = check(w, o.video, o.approval)
    print(nums + " [this work copy's ledger only: a real launch also counts open jobs at their worst case and other work copies' jobs]"); print(msg or 'ok: within the limits (or a recorded approval covers it)'); sys.exit(1 if msg else 0)
