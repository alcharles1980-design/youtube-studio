#!/usr/bin/env python3
"""paidjob.py: the run record and the money steps of EVERY paid Hugging Face job (pictures, depth, voice, video clips), and the pieces cloud_render.py shares with them
(atomic writes, the lock, the one costs.csv row writer, job stages, "the hub refused", the off switch). MASTER_PLAN phase 2, audit row D2.

  python3 pipeline/paidjob.py status                every run record on this machine: kind, video, job, stage, what is logged
  python3 pipeline/paidjob.py reconcile             ask the hub about every job with no ACTUAL row; write the row of each one that has ended (launches nothing)
  python3 pipeline/paidjob.py balance               the prepaid credit left on the Hugging Face account (reads only; exit 1 when it is low or cannot be read)
  python3 pipeline/paidjob.py abandon TAG           a human's decision: cancel the job if it lives, charge it (a job that may exist but is not listed: at the worst case), close the record

One record per job (<git common dir>/ys_paid_runs/<tag>.json, shared by all worktrees, never committed; WORK/paid_runs without git). The rules, in start():
  - OFF SWITCH: nothing is uploaded or launched unless ops/engine.json says "paid_jobs": "on"; YS_PAID_JOBS=off stops them too (the environment can only switch OFF).
  - LAUNCH ONCE: the same job (same `key`) with an open record is ADOPTED, never launched again; a finished one needs --again; one that failed twice needs --again.
    A launch that was started and whose job the hub does not list stops everything (the job may exist): look, then abandon. A job the hub has under the same key, live or finished, becomes a record first even when the record is lost (pictures: matched by what each job was asked to make, so a differently split batch is not paid twice).
  - MONEY: pipeline/spend_guard.py on the worst case (price x timeout): the run limit, the video budget, the month budget (sessions/costs.csv through pipeline/qa/spend.py),
    or a recorded approval. Jobs that have no ACTUAL row yet are counted at their worst case. An ESTIMATE row is written before anything is uploaded.
    Every row of a record goes to the sessions/costs.csv of the worktree that launched it (skipped, with a message, when that worktree is gone).
  - CREDIT: the account's own balance is looked at before every launch (credit_left): less than this launch's estimate is a refusal, before any row or job (the cloud tail has put its files up by then); low is said out loud.
    A balance that cannot be read stops nothing: the hub's own refusal (NO CREDIT) still stands behind it.
  - a launch that never made a job (the hub refused it, or the upload failed) is closed with a $0 ACTUAL row. A finished job gets its ACTUAL row once."""
import contextlib, csv, datetime, hashlib, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('pipeline', 'pipeline/qa', 'pipeline/imagery', 'scripts'): sys.path.insert(0, str(ROOT / _d))

LIVE = ('SCHEDULING', 'RUNNING')
TERMINAL = ('COMPLETED', 'ERROR', 'CANCELED', 'DELETED')


class Stop(SystemExit):
    """a paid step that must not go on; the message says why and what to do"""


# ---------- shared pieces (cloud_render.py uses these too) ----------
def now_utc(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def atomic(path, text):
    """write a temp file, then rename: a crash mid-write never leaves a half file (pass 4 R5)"""
    path = pathlib.Path(path); tmp = path.with_name(f'.{path.name}.{os.getpid()}.tmp')
    with open(tmp, 'w') as fh: fh.write(text); fh.flush(); os.fsync(fh.fileno())      # on disk before the rename (pass 5 N6)
    os.replace(tmp, path)


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def branch_of(video=None):
    import re
    if os.environ.get('YS_COST_BRANCH'): return os.environ['YS_COST_BRANCH']
    if video:
        st = pathlib.Path(video) / 'status.md'
        if st.exists():
            t = st.read_text()      # 'Branch: x', else the ticked box every status page really has ('- [x] Branch `video/...` made'); an unticked box names none
            m = re.search(r'^\**Branch:?\**:?\s*`?([\w./-]+)`?', t, re.M) or re.search(r'^- \[[xX]\] Branch `(video/[\w./-]+)`', t, re.M)
            if m: return m.group(1)
    return git('rev-parse', '--abbrev-ref', 'HEAD') or 'unknown'


def cost_row(what, est=None, actual=None, branch=None, tooling=False, costs=None, approved=None):
    """the one writer of a job's row in sessions/costs.csv"""
    f = pathlib.Path(costs or ROOT / 'sessions/costs.csv'); new = not f.exists() or f.stat().st_size == 0
    with f.open('a', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new: w.writerow(['utc', 'branch', 'project', 'service', 'what', 'est_usd', 'actual_usd', 'approved_by'])
        w.writerow([now_utc(), branch or branch_of(), 'youtube-studio', 'huggingface', ('tooling: ' if tooling and not what.startswith('tooling:') else '') + what,
                    '' if est is None else est, '' if actual is None else actual, approved or ('Albert 21 Dec 2026 (up to $10 tooling)' if tooling else 'run limit $3 on the estimate')])


def stage_of(j):
    s = j.status.stage if getattr(j, 'status', None) else 'UNKNOWN'
    return str(getattr(s, 'value', s))


def running_minutes(j):
    d = getattr(j, 'durations', None); s = getattr(d, 'running_secs', None) if d else None
    if s is None and getattr(j, 'started_at', None) and getattr(j, 'finished_at', None): s = (j.finished_at - j.started_at).total_seconds()
    return round(s / 60, 2) if s is not None else None


def _is_404(e):
    """the hub answered 404: decided by the HTTP status of the error, never by its words (a url, a job id or a request id in the message of a 503 can hold '404')"""
    return getattr(getattr(e, 'response', None), 'status_code', 0) == 404


def inspect_stage(api, jid):
    try: return stage_of(api.inspect_job(job_id=jid))
    except Exception as e: return 'DELETED' if _is_404(e) else 'UNKNOWN'      # 404: the job is gone


def refused(e):
    """a definitive refusal (HTTP 400 / 422; 401 / 402 / 403: bad token, no credit, not allowed; 429: rate limit): the hub made no job"""
    return type(e).__name__ == 'BadRequestError' or getattr(getattr(e, 'response', None), 'status_code', 0) in (400, 401, 402, 403, 422, 429)      # 429: turned away by the rate limit


def no_credit(e):
    """'' or the plain words for HTTP 402: the prepaid balance of the Hugging Face account is used up (28 Dec 2026: a gate said only UNPROVEN, an hour before a film; problem P102)"""
    if getattr(getattr(e, 'response', None), 'status_code', 0) != 402: return ''
    return ' NO CREDIT: the Hugging Face balance is used up. Every cloud job is refused until Albert adds funds (huggingface.co, Billing): ask him now, trying again does not help.'


LOW_CREDIT = 10.0      # dollars left on the account, after this launch and the jobs already out, under which every launch says so: about two films with their checks
LOOK_LIMIT = 20.0      # seconds the look at the balance may take in all: it happens inside the paid-job lock


def account_usd(api):
    """the prepaid balance of the Hugging Face account in dollars, or None when it cannot be read (a stand-in hub in a test, no network, a slow or another answer than expected). Never raises, never prints the token,
    and never follows a redirect: the request carries the token, and a redirect would hand it to whatever host it names."""
    import threading, urllib.request
    base = getattr(api, 'endpoint', None)
    if not isinstance(base, str) or not base.startswith(('https://', 'http://127.0.0.1:')): return None
    class Stay(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None      # urllib then raises the 30x as an error: "could not be read"
    got = []
    def look():
        try:
            token = getattr(api, 'token', None)
            if not isinstance(token, str) or not token:
                from huggingface_hub import get_token
                token = get_token()
            if not token: return
            q = urllib.request.Request(base.rstrip('/') + '/api/settings/billing/credits', headers={'Authorization': 'Bearer ' + token})
            with urllib.request.build_opener(Stay).open(q, timeout=15) as f: d = json.loads(f.read(100_000))
            v = d.get('balanceUsd') if isinstance(d, dict) and d.get('billingMode') == 'prepaid' else None      # an account billed afterwards has no balance to run out of
            if isinstance(v, (int, float)) and not isinstance(v, bool) and -10 ** 6 < v < 10 ** 6: got.append(float(v))
        except Exception: pass
    t = threading.Thread(target=look, daemon=True); t.start(); t.join(LOOK_LIMIT)
    return got[0] if got else None


def credit_left(api, est, out=0.0):
    """-> (ok, line) before a launch that is expected to cost `est` dollars, with `out` dollars expected of jobs already running (P102, 28 Dec 2026: the credit ran out an hour before a film and 15 jobs were cancelled at once).
    Refused: nothing left, or less than this launch's own estimate. The jobs already out only count for the warning."""
    left = account_usd(api)
    if left is None: return True, 'CREDIT: the balance of the Hugging Face account could not be read; the hub refuses the job itself if there is none'
    if left <= 0 or left < est:
        need = f' and this launch is expected to cost ${max(est, 0.01):.2f}' if est > 0 else ''
        return False, f'REFUSED: NO CREDIT: ${left:.2f} is left on the Hugging Face account{need}. Ask Albert to add funds (huggingface.co, Billing); trying again before that does not help.'
    return True, f'CREDIT: ${left:.2f} left on the Hugging Face account' + (f'. LOW (under ${LOW_CREDIT:g} once this launch and the jobs already out are paid): ask Albert to add funds now, before the next film' if left - est - out < LOW_CREDIT else '')


def off_reason():
    """None when paid jobs may be launched, else why not. Fails closed: only "paid_jobs": "on" in ops/engine.json switches them on; the environment can only switch them off."""
    env = os.environ.get('YS_PAID_JOBS', '')
    if env and env.strip().lower() != 'on': return f'paid jobs are OFF (YS_PAID_JOBS={env})'
    import engine      # the one reader of the settings file (an object, no key twice); a list or null there used to end in a raw AttributeError here, before any guard was asked
    try: v = engine.load_settings(ROOT / 'ops/engine.json').get('paid_jobs')
    except (OSError, ValueError) as e: return f'paid jobs are OFF (ops/engine.json cannot be read: {type(e).__name__}: {str(e)[:120]})'
    return None if v == 'on' else f'paid jobs are OFF (ops/engine.json "paid_jobs" is {v!r}; it must be "on")'


def require_on():
    why = off_reason()
    if why: raise Stop(f'REFUSED: {why}. Nothing was uploaded or launched.')


# ---------- the records ----------
def state_dir():
    r = subprocess.run(['git', 'rev-parse', '--git-common-dir'], cwd=ROOT, capture_output=True, text=True)
    d = (ROOT / r.stdout.strip()).resolve() / 'ys_paid_runs' if r.returncode == 0 and r.stdout.strip() else ROOT / 'WORK/paid_runs'
    d.mkdir(parents=True, exist_ok=True); return d


_HELD = [0]
LOCK_WAIT = 20 * 60      # seconds a call waits for another one's lock before it stops and says who holds it


@contextlib.contextmanager
def locked():
    """one paid-job step at a time on this machine: every read-then-write of a record happens inside it, so no process closes or relaunches what another is launching or fetching. Re-entrant in one process."""
    if _HELD[0]:
        yield; return
    import fcntl
    with open(state_dir() / 'paid.lock', 'a+') as lk:      # a+: opening it never wipes the holder's line
        t0 = time.time(); said = False
        while True:
            try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); break
            except BlockingIOError:
                lk.seek(0); who = lk.read().strip() or 'an unknown process'
                if time.time() - t0 >= LOCK_WAIT: raise Stop(f'STOPPED: gave up after {LOCK_WAIT} s waiting for the paid-job lock, held by {who}. Nothing was launched by this wait. If that process is stuck, end it (its records are saved), then run the same command again.')
                if not said: print(f'waiting for the paid-job lock, held by {who} (gives up after {LOCK_WAIT} s)', flush=True); said = True
                time.sleep(0.5)
        lk.seek(0); lk.truncate(); lk.write(f"pid {os.getpid()} ({' '.join(sys.argv[:3])}) since {now_utc()}"); lk.flush(); _HELD[0] = 1
        try: yield
        finally: _HELD[0] = 0


def save(rec): atomic(state_dir() / f"{rec['tag']}.json", json.dumps(rec, indent=1))


def _money(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 10 ** 9      # NaN, inf and a number too long to be an amount all fail the range


def record_problem(r):
    """None, or what is wrong with a run record's own fields: the ones every reader here sorts, matches and counts money on. A record with no `created`, or a worst case that
    is not a finite amount, used to end the money guard in a raw KeyError or let a NaN into its sum (attack pass 1, the record shapes)."""
    import re
    if not isinstance(r, dict): return f'it is a {type(r).__name__}, not a record'
    for k in ('tag', 'kind', 'video', 'key'):
        if not isinstance(r.get(k), str) or not r[k] and k != 'key': return f'its `{k}` is {r.get(k)!r}, not a name'
    if not isinstance(r.get('created'), str) or not re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', r['created']): return f"its `created` is {r.get('created')!r}, not a UTC stamp: it says which month the job is in"
    if not isinstance(r.get('actual_written'), bool): return f"its `actual_written` is {str(r.get('actual_written'))[:40]!r}, not true or false: it says whether the job's cost is booked"
    if r.get('state') not in ('open', 'closed'): return f"its `state` is {r.get('state')!r}, not open or closed"
    if not isinstance(r.get('items'), list) or not all(isinstance(i, str) for i in r['items']): return f"its `items` is {str(r.get('items'))[:40]!r}, not a list of names"
    for k in ('job_id', 'stage', 'root', 'branch', 'launching', 'flavor', 'closed'):
        if r.get(k) is not None and not isinstance(r[k], str): return f'its `{k}` is {str(r[k])[:40]!r}, not text'
    if r.get('timeout') is not None and not _money(r['timeout']): return f"its `timeout` is {str(r['timeout'])[:40]!r}, not a number of seconds"
    for k in ('worst', 'est'):
        if not _money(r.get(k)): return f'its `{k}` is {str(r.get(k))[:40]!r}, not a finite amount at or above 0'
    if r.get('actual_usd') is not None and not _money(r['actual_usd']): return f"its `actual_usd` is {r['actual_usd']!r}, not a finite amount at or above 0"
    if r.get('price_h') is not None and not _money(r['price_h']): return f"its `price_h` is {str(r['price_h'])[:40]!r}, not a finite price at or above 0"
    return None


def records(kind=None, video=None, loose=False):
    """every run record, oldest first. A record that cannot be read, or whose own fields are not what a record holds (record_problem), stops the caller with a named refusal
    that names the file: every caller but two decides on money or on a launch with them. `loose` (status and reconcile, which decide nothing): such a file is reported
    in a loud line and left out, so the other records can still be listed and booked."""
    out = []
    for f in sorted(state_dir().glob('*.json')):
        try: r = json.loads(f.read_text()); why = record_problem(r)
        except (OSError, ValueError) as e: r, why = None, f'it cannot be read ({type(e).__name__})'
        if why:
            msg = f'the run record {f} is damaged ({why}): it may name a running job, and nothing can be counted for it. Look at the Hugging Face jobs, then mend or delete the file.'
            if not loose: raise Stop('REFUSED: ' + msg + ' Nothing was uploaded or launched.')
            print('DAMAGED RECORD, LEFT OUT: ' + msg, flush=True); continue
        if (kind is None or r['kind'] == kind) and (video is None or r['video'] == video): out.append(r)
    return sorted(out, key=lambda r: r['created'])


def find(tag=None, job_id=None):
    for r in records():
        if (tag and r['tag'] == tag) or (job_id and r.get('job_id') == job_id): return r
    return None


def key_of(*parts):
    h = hashlib.sha256()
    for p in parts: h.update((p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, default=str).encode()) + b'\0')
    return h.hexdigest()[:16]


# ---------- money ----------
def ledger(rec):
    """the sessions/costs.csv of the worktree that launched the job (every row of a record goes there); None when that worktree is gone"""
    d = pathlib.Path(rec.get('root') or ROOT) / 'sessions'
    return d / 'costs.csv' if d.is_dir() else None


def _in(path, text):
    return bool(path) and path.exists() and text in path.read_text()


def row_here(rows, tag, kind):
    """is the job's ESTIMATE or ACTUAL row among `rows`, the ledger's rows as spend_guard.ledger() hands them to the adder (stripped, this project's only)? The same rows on
    both sides: a row the adder counts is a row found here, and a row it leaves out is not. The row's `what` starts with the tag, then the kind, as _row() writes it
    ("tooling: " may come first); the tag is matched whole, so run `a1` is not found inside run `xa1` or `a10`, and an ESTIMATE row is not taken for the ACTUAL."""
    import re
    pat = re.compile(r'(?:tooling:\s*)?' + re.escape(tag) + ' ' + kind + r'\b')
    return any(pat.match(r.get('what') or '') for r in rows)


def _row(rec, kind, text, **kv):
    """a row of a record's job, into the launching worktree's ledger. That worktree gone: the record moves here (saved), so the money is never lost."""
    if ledger(rec) is None:
        print(f"run {rec['tag']} was launched from {rec['root']}, which is gone (no sessions/ folder): its rows are booked in this worktree from now on")
        rec['root'] = str(ROOT); save(rec)
    cost_row(f"{rec['tag']} {kind} ({text}) [{rec['video']}]", branch=rec.get('branch'), tooling=bool(rec.get('tooling')), approved=rec.get('approved_by'), costs=ledger(rec), **kv)      # a record with no branch: the row is booked under this work copy's


def not_in_ledger(r, rows):
    """dollars of a run record's job that the ledger's `rows` (spend_guard.ledger()) do not already hold: the ONE rule, for paidjob.guard and for the cloud render's video budget. Open: its worst
    case, less its ESTIMATE row when that row is here (the adder counts it). Finished: nothing once its ACTUAL row is here; until then its recorded cost (its worst case when
    the record has none), less its ESTIMATE row when that one is here: a job whose estimate was merged in while it ran is not counted at the estimate, and a job of this
    work copy whose rows have left this ledger is not counted at $0."""
    est = r['est'] if row_here(rows, r['tag'], 'ESTIMATE') else 0.0
    if row_here(rows, r['tag'], 'ACTUAL'): return 0.0      # also for a record still marked open (a stop between the row and the record's save): the row is the cost, counted once
    return max(0.0, float(r['worst'] if r.get('actual_usd') is None else r['actual_usd']) - est)


def guard(worst, video, approval='', skip=(), kind=None):
    """spend_guard on the worst case, with every job that has no ACTUAL row yet counted at its worst case. Jobs of other worktrees are counted too: their rows are in another ledger. -> the line of numbers; raises Stop.
    Repo test runs (spend_guard.TEST_LINE booked by a job of kind spend_guard.TEST_KIND) have their own line for the calendar month, so their jobs are counted for it as jobs are counted
    for the month budget: this month's, and every open one. `kind` is the launcher's kind of job (start() passes its own); the test line's name with any other kind, or none, is refused."""
    import clock, spend_guard
    try: skip = tuple(skip or ())
    except TypeError: raise Stop(f'REFUSED: the runs to leave out were handed to the money guard as a {type(skip).__name__}, not a list of tags. Nothing was uploaded or launched.')
    test = video == spend_guard.TEST_LINE      # with any kind but the test runs' own, check() below refuses the name whatever the figures are
    today = clock.today(); month = spend_guard.month_now()      # ONE month for rows, records and both month figures: the UTC month of the clock that stamps them (today, US Eastern, only dates an approval)
    try: vs, ms, vb, mb = spend_guard.logged_test(month) if test else spend_guard.logged(video, today, month)
    except SystemExit as e: raise Stop(f'{e}\nNothing was uploaded or launched.')      # a limit or a ledger the guard cannot read: a refusal like any other (cloud_checks: no verdict, never "the check failed")

    rows = spend_guard.ledger()      # the rows the adder has just counted (logged() above refused a ledger it could not read): the same rows for the sums and for "is this job's row here"
    extra = lambda r: not_in_ledger(r, rows)
    rs = [r for r in records() if r['tag'] not in skip]
    this_month = lambda r: not r.get('actual_written') or r['created'][:7] == month
    mine = sum(extra(r) for r in rs if r['video'] == video and (not test or this_month(r)))
    try: msg, nums = spend_guard.check(worst, video, approval, today=today, spent=(vs + mine, ms + sum(extra(r) for r in rs if this_month(r)), vb, mb), kind=kind)
    except SystemExit as e: raise Stop(f'{e}\nNothing was uploaded or launched.')
    if msg:      # INBOX i609: the ledger alone said $5.89 while the guard refused at $11.31
        jobs = [f"{r['tag']} ({r['video']}) ${extra(r):.2f}" for r in rs if extra(r) > 0 and (this_month(r) or r['video'] == video)]
        raise Stop(msg + '\n' + nums + (f"\nCounted beside this copy's ledger, {len(jobs)} job(s): " + ', '.join(jobs[:8]) + (' ...' if len(jobs) > 8 else '') if jobs else '') + '\nNothing was uploaded or launched.')
    return nums


def _close(rec, stage, **kv):
    if not rec.get('actual_written'):      # never closed without its ACTUAL row: it stays open until reconcile (or abandon) has booked it
        rec.update(**kv); save(rec); print(f"run {rec['tag']} stays open: its ACTUAL row is not written yet (python3 pipeline/paidjob.py reconcile)"); return
    rec.update(state='closed', stage=stage, closed=now_utc(), launching=None, **kv); save(rec)


def never_launched(rec, why):
    """no job exists: the $0 ACTUAL row, and the record is closed"""
    if not rec.get('actual_written'): _row(rec, 'ACTUAL', f'NEVER_LAUNCHED, $0: {why}', actual=0); rec.update(actual_written=True, actual_usd=0)
    _close(rec, 'NEVER_LAUNCHED')


def write_actual(api, rec, stage):
    """the ACTUAL row, once. Unknown running time: charged at the worst case."""
    if rec.get('actual_written'): return
    mins = None
    try: mins = running_minutes(api.inspect_job(job_id=rec['job_id']))
    except Exception: pass
    known = _money(mins) and _money(rec.get('price_h'))      # a running time or a price that is not a plain amount (the hub's answer, an older record): the worst case, never a raw error or a NaN row
    usd = round(mins / 60 * rec['price_h'] if known else rec['worst'], 4)
    if not known: mins = None
    _row(rec, 'ACTUAL', f"{stage}, {mins} min{'' if mins is not None else ', charged at the worst case'}, job {rec['job_id']}", actual=usd)
    rec.update(actual_written=True, actual_usd=usd, minutes=mins); save(rec)


def refresh(api, rec):
    """where an open record's job stands now. Ended: the ACTUAL row; a job that did not complete closes the record. Never launches."""
    if not rec.get('job_id') or (rec['state'] == 'closed' and rec.get('actual_written')): return rec
    st = inspect_stage(api, rec['job_id'])
    if rec['state'] == 'closed':      # closed without its row (an older record): book it, keep what it says it ended as
        if st in TERMINAL: write_actual(api, rec, rec['stage'])
        return rec
    rec['stage'] = st
    if st in TERMINAL:
        write_actual(api, rec, st)
        if rec.get('actual_written') and (st != 'COMPLETED' or not rec.get('fetches', True)): _close(rec, st)
    save(rec); return rec


def done(rec, ok=True, why=''):
    """the results are here (or the job made nothing: ok=False counts as a failure): close the record"""
    _close(rec, rec['stage'] if ok else 'NO_OUTPUT', fetched=ok, fetched_in=str(ROOT), reason=why)


def _by_label(api, **labels):
    return list(api.list_jobs(labels=labels))


def resolve(api, rec):
    """make an open record true: adopt the job of a launch whose reply was lost, close one that never launched, stop when a job may exist. -> the record"""
    with locked():
        return _resolve(api, find(tag=rec['tag']) or rec)      # read again inside the lock: another process may have moved it on


def _resolve(api, rec):
    if rec['state'] != 'open': return rec
    if not rec.get('job_id'):
        have = _by_label(api, ys_run=rec['tag'])
        if have: rec.update(job_id=have[0].id, stage=stage_of(have[0]), launching=None); save(rec); print(f"adopted job {rec['job_id']} (run {rec['tag']})")
        elif rec.get('launching'): raise Stop(f"STOPPED: run {rec['tag']} was being launched and no job with its label is listed: it may exist. Look: python3 pipeline/paidjob.py status (and the Hugging Face jobs); if none exists: python3 pipeline/paidjob.py abandon {rec['tag']}")
        else: never_launched(rec, 'the launch was interrupted before the job was asked for'); return rec
    return refresh(api, rec)


def unrecorded(api, kind, video):
    """jobs on the hub for this video and kind that no record here knows: the record was lost, or this is a fresh clone"""
    known = {r.get('job_id') for r in records()}
    return [j for j in _by_label(api, video=video[:50], stage=kind) if j.id not in known]


def launch_problem(*, kind, video, key, items, flavor, price_h, timeout, est, what, branch=None, approved_by=None, sigs=None, calls=()):
    """stops (Stop) a launch or an adoption whose own description is not what a record holds, before any record, row, upload or job: a name that is not text, a price,
    a timeout or an estimate that is not a plain amount. The worst case is price x timeout: a NaN there is above no limit."""
    no = lambda what_, v: Stop(f'REFUSED: a paid job was described with {what_} of {str(v)[:40]!r} ({type(v).__name__}). Nothing was uploaded or launched.')
    for n, v in (('a kind', kind), ('a video name', video), ('a flavor', flavor), ('a description', what)):
        if not isinstance(v, str) or not v.strip(): raise no(n, v)
    if not isinstance(key, str): raise no('a key', key)
    if not isinstance(items, (list, tuple)) or not all(isinstance(i, str) for i in items): raise no('items', items)
    for n, v in (('a price an hour', price_h), ('an estimate', est)):
        if not _money(v): raise no(n, v)
    if not _money(timeout) or not (1 <= timeout <= 24 * 3600): raise no('a timeout in seconds', timeout)
    for n, v in (('a branch', branch), ('an approver', approved_by)):      # they go into the record and its rows: a record with a branch of 5 is "damaged" for every later launch
        if v is not None and (not isinstance(v, str) or not v.strip()): raise no(n, v)
    if sigs is not None and not isinstance(sigs, dict): raise no('fingerprints', sigs)
    for n, v, needed in calls:      # what start() will call: the job's maker, the upload step, another money rule
        if (v is None and needed) or (v is not None and not callable(v)): raise no(n + ' that cannot be called', v)


def adopt(api, job, *, kind, video, key, items, flavor, price_h, timeout, est, what, branch=None, approved_by=None, fetches=True, sigs=None):
    """make a record for a job found on the hub, with its rows where they are missing. A finished job's ACTUAL is written; it stays open while its results are still to be fetched. -> the record"""
    import jobids
    launch_problem(kind=kind, video=video, key=key, items=items, flavor=flavor, price_h=price_h, timeout=timeout, est=est, what=what, branch=branch, approved_by=approved_by, sigs=sigs)
    tag = (job.labels or {}).get('ys_run') or jobids.new_tag(video[11:] or video, kind)
    made = getattr(job, 'created_at', None)      # when the JOB was made, not when it was adopted: that says which run is the newest, and which month paid
    made = made.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if isinstance(made, datetime.datetime) else now_utc()
    rec = dict(tag=tag, key=key, kind=kind, video=video, items=list(items), flavor=flavor, price_h=price_h, timeout=int(timeout), est=round(est, 4), worst=round(timeout / 3600 * price_h, 4), created=made, state='open',
               branch=branch or branch_of(), root=str(ROOT), job_id=job.id, stage=stage_of(job), launching=None, actual_written=False, actual_usd=None, fetched=False, fetches=fetches, approved_by=approved_by, sigs=sigs, from_hub=True)
    here = ledger(rec)
    if not _in(here, f'{tag} ESTIMATE'): _row(rec, 'ESTIMATE', f'{what}; adopted job {job.id}', est=rec['est'])
    if rec['stage'] in TERMINAL:
        had = here.read_text() if here and here.exists() else ''
        if had.count(f'{tag} ACTUAL') > had.count(f'{tag} ACTUAL (UNSEEN_LAUNCH'): rec['actual_written'] = True      # a worst case booked for a launch nobody saw is not this job's cost
        else: write_actual(api, rec, rec['stage'])
        if rec['stage'] != 'COMPLETED' or not fetches: _close(rec, rec['stage'], abandoned=rec['stage'] in ('CANCELED', 'DELETED'))
    save(rec); print(f"adopted: job {job.id} ({rec['stage']}) was on the hub and had no record here"); return rec


def start(api, *, kind, video, key, items, flavor, price_h, timeout, est, what, create, prepare=None, approval='', again=False, branch=None, approved_by=None, block_done=False, fetches=True, sigs=None, money=None):
    """Launch one job, or adopt the one that is already there. create(tag, labels) -> job; prepare(tag) uploads what the job reads.
    money(worst) -> a line of numbers, or raises Stop: another money rule in place of guard() (the cloud tail holds itself to cloud_render's, which knows a video's approved higher budget).
    sigs: {item: fingerprint of what it was asked to make}; a fetch into another worktree takes only items whose fingerprint still matches.
    fetches: the record stays open after a COMPLETED job until done() (the results are fetched); False for a job nobody fetches here.
    block_done: a COMPLETED record of the same key is not launched again without `again` (pictures pass False: the caller drops what it already has).
    -> the record; rec['adopted'] says whether this call adopted instead of launching."""
    import jobids
    launch_problem(kind=kind, video=video, key=key, items=items, flavor=flavor, price_h=price_h, timeout=timeout, est=est, what=what, branch=branch, approved_by=approved_by, sigs=sigs,
                   calls=(('a job maker', create, True), ('an upload step', prepare, False), ('a money rule', money, False)))
    with locked():
        known = {r.get('job_id') for r in records()}
        for job in _by_label(api, ys_key=key):      # the record may be lost (a fresh clone): every job the hub has under this key becomes a record first, so the rules below see it
            if job.id not in known and not (again and stage_of(job) in TERMINAL):
                adopt(api, job, kind=kind, video=video, key=key, items=items, flavor=flavor, price_h=price_h, timeout=timeout, est=est, what=what, branch=branch, approved_by=approved_by, fetches=fetches, sigs=sigs)
        same = [r for r in records(kind, video) if r['key'] == key]
        for r in same:
            if r['state'] == 'open': r = resolve(api, r)
            if r['state'] == 'open' and not (block_done and again and r['stage'] == 'COMPLETED'):
                print(f"adopted: job {r['job_id']} of run {r['tag']} is already out ({r['stage']}); nothing is launched"); return dict(r, adopted=True)
        if again:
            for r in records(kind, video):
                if r['key'] == key and r['state'] == 'open' and r['stage'] == 'COMPLETED': _close(r, 'COMPLETED', reason='run again on purpose (--again) before its results were fetched')
        same = [r for r in records(kind, video) if r['key'] == key]
        if not again:
            if block_done:
                fin = [r for r in same if r.get('stage') == 'COMPLETED']
                if fin: raise Stop(f"REFUSED: this job was done already (run {fin[-1]['tag']}, job {fin[-1]['job_id']}): fetch its results; to pay for it again on purpose add --again. Nothing was launched.")
            bad = [r for r in same if r.get('stage') not in ('COMPLETED', 'NEVER_LAUNCHED', None) and not r.get('abandoned')]
            if len(bad) >= 2: raise Stop(f"REFUSED: this job has failed twice ({', '.join(r['stage'] for r in bad)}; jobs {', '.join(str(r.get('job_id')) for r in bad)}): read the job log, fix the cause, then add --again. Nothing was launched.")
        clash = [r for r in records(kind, video) if r['state'] == 'open' and set(r['items']) & set(items)]
        if clash: raise Stop(f"REFUSED: run {clash[0]['tag']} is still open for {sorted(set(clash[0]['items']) & set(items))[:4]}: fetch it, or python3 pipeline/paidjob.py abandon {clash[0]['tag']}. Nothing was launched.")
        worst = round(timeout / 3600 * price_h, 4)
        rec = dict(tag=None, key=key, kind=kind, video=video, items=list(items), flavor=flavor, price_h=price_h, timeout=int(timeout), est=round(est, 4), worst=worst, created=now_utc(), state='open',
                   branch=branch or branch_of(), root=str(ROOT), sigs=sigs, job_id=None, stage=None, launching=None, actual_written=False, actual_usd=None, fetched=False, fetches=fetches, approved_by=approved_by)
        require_on()
        import spend_guard
        bad = spend_guard.test_run_problem(video, kind)      # also when another money rule stands in for guard(): the test line's name is for repo test runs only
        if bad: raise Stop(bad + '\nNothing was uploaded or launched.')
        line = money(worst) if money else guard(worst, video, approval, kind=kind)
        if not isinstance(line, str) or not line.strip(): raise Stop(f'REFUSED: the money rule of this launch answered {str(line)[:40]!r}, not its line of figures: without it nothing says the launch was judged. Nothing was uploaded or launched.')
        print('MONEY: ' + line)
        good, left = credit_left(api, rec['est'], out=sum(r['est'] for r in records() if r['state'] == 'open' and not r.get('actual_written')))
        if not good: raise Stop(left + '\nNo job was launched and no cost was booked.')      # not "nothing was uploaded": the cloud tail puts its files up first
        print(left)
        rec['tag'] = tag = jobids.new_tag(video[11:] or video, kind); save(rec)      # the intent BEFORE any row, upload or launch
        _row(rec, 'ESTIMATE', f'{what}; {flavor}, timeout {int(timeout)} s, worst ${worst:.2f}', est=rec['est'])
        try:
            if prepare: prepare(tag)
        except Exception as e:
            never_launched(rec, f'the upload failed ({type(e).__name__})'); raise
        rec['launching'] = now_utc(); save(rec)      # BEFORE run_job: from here a job may exist
        try: j = create(tag, {'ys_run': tag, 'ys_key': key, 'video': video[:50], 'stage': kind})
        except Exception as e:
            if not refused(e): print(f'the reply to the launch was lost ({type(e).__name__}): run the same command again, it adopts the job if one was made'); raise      # the mark stays
            never_launched(rec, 'the hub refused the job at creation'); raise Stop(f'the hub refused to create the job ({type(e).__name__}: {str(e)[:200]}); no job exists and $0 was charged.' + no_credit(e))
        rec.update(job_id=j.id, stage='SCHEDULING', launching=None); save(rec)
        return dict(rec, adopted=False)


def abandon(api, tag):
    """cancel the job if it lives, charge it, close. -> 0 closed, 1 still open (try again), 2 no such run"""
    with locked():
        rec = find(tag=tag)
        if not rec: print(f'no run {tag}'); return 2
        if rec['state'] != 'open':
            if rec.get('actual_written') or not rec.get('job_id'): print(f'run {tag} is already closed'); return 0
            refresh(api, rec); print(f"run {tag}: " + (f"booked ${rec['actual_usd']:.4f}" if rec['actual_written'] else 'its job has not ended: nothing booked, try again')); return 0 if rec['actual_written'] else 1
        if not rec.get('job_id'):
            have = _by_label(api, ys_run=tag)
            if have: rec.update(job_id=have[0].id); save(rec)
            elif not rec.get('launching'): never_launched(rec, 'abandoned before the job was asked for'); return 0
            else:
                _row(rec, 'ACTUAL', 'UNSEEN_LAUNCH, abandoned; charged at the worst case: it may exist', actual=rec['worst']); rec.update(actual_written=True, actual_usd=rec['worst'], abandoned=True); _close(rec, 'UNSEEN_LAUNCH'); return 0
        st = inspect_stage(api, rec['job_id'])
        if st not in TERMINAL:
            api.cancel_job(job_id=rec['job_id']); st = inspect_stage(api, rec['job_id'])
            if st not in TERMINAL: print(f"the hub does not confirm that {rec['job_id']} has stopped ({st}); the run stays open: abandon again"); return 1
        write_actual(api, rec, st); _close(rec, st, abandoned=True); print(f"run {tag} abandoned ({st}), ${rec['actual_usd']:.4f} logged"); return 0


def commit_of(r):
    """the commit a repo check's record belongs to ('' for any other job)"""
    i = r.get('items')
    return str(i[0]).partition(':')[0] if r.get('kind') == 'check' and isinstance(i, list) and i else ''


def waits_for(api, rec, recs):
    """True when rec's ACTUAL row waits: another job of the same commit is live (cloud_checks books them together, so the tracked ledger is not written mid-run)"""
    c = commit_of(rec)
    return bool(c) and any(commit_of(r) == c and r.get('job_id') and r['job_id'] != rec.get('job_id') and not r.get('actual_written') and inspect_stage(api, r['job_id']) not in TERMINAL + ('UNKNOWN',) for r in recs)


def reconcile(api):
    with locked():
        rs = records(loose=True)
        for r in rs:
            if not r.get('actual_written') and r.get('job_id'):
                if waits_for(api, r, rs): print(f"{r['tag']}: not booked yet: another job of its commit is still running"); continue
                refresh(api, r); print(f"{r['tag']}: {r['stage']}" + (f", ${r['actual_usd']:.4f} logged" if r['actual_written'] else ''))


def status():
    rs = records(loose=True)
    for r in rs: print(f"{r['tag']}  {r['kind']}  {r['video']}  {r['state']}  job {r.get('job_id')} {r.get('stage')}  est ${r['est']:.2f} worst ${r['worst']:.2f} actual {r.get('actual_usd')}")
    if not rs: print('no run records')
    why = off_reason()
    if why: print(why)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['status']: status()
    elif a == ['balance']:
        from huggingface_hub import HfApi
        left = account_usd(HfApi()); ok, line = credit_left(HfApi(), 0) if left is not None else (False, 'CREDIT: the balance could not be read'); print(line); sys.exit(0 if ok and 'LOW' not in line else 1)
    elif a == ['reconcile'] or (len(a) == 2 and a[0] == 'abandon'):
        from huggingface_hub import HfApi
        if a[0] == 'reconcile': reconcile(HfApi())
        else: sys.exit(abandon(HfApi(), a[1]))
    else: sys.exit(__doc__)
