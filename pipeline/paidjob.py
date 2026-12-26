#!/usr/bin/env python3
"""paidjob.py: the run record and the money steps of EVERY paid Hugging Face job (pictures, depth, voice, video clips), and the pieces cloud_render.py shares with them
(atomic writes, the lock, the one costs.csv row writer, job stages, "the hub refused", the off switch). MASTER_PLAN phase 2, audit row D2.

  python3 pipeline/paidjob.py status                every run record on this machine: kind, video, job, stage, what is logged
  python3 pipeline/paidjob.py reconcile             ask the hub about every job with no ACTUAL row; write the row of each one that has ended (launches nothing)
  python3 pipeline/paidjob.py abandon TAG           a human's decision: cancel the job if it lives (the cloud tail's: only with --cancel), charge it (a job that may exist but is not listed: at the worst case), close the record

One record per job (<git common dir>/ys_paid_runs/<tag>.json, shared by all worktrees, never committed; WORK/paid_runs without git). The rules, in start():
  - OFF SWITCH: nothing is uploaded or launched unless ops/engine.json says "paid_jobs": "on"; YS_PAID_JOBS=off stops them too (the environment can only switch OFF).
  - LAUNCH ONCE: the same job (same `key`) with an open record is ADOPTED, never launched again; a finished one needs --again; one that failed twice needs --again.
    A launch that was started and whose job the hub does not list stops everything (the job may exist): look, then abandon. A job the hub has under the same key, live or finished, becomes a record first even when the record is lost (pictures: matched by what each job was asked to make, so a differently split batch is not paid twice).
  - MONEY: pipeline/spend_guard.py on the worst case (price x timeout): the run limit, the video budget, the month budget (sessions/costs.csv through pipeline/qa/spend.py),
    or a recorded approval. Jobs that have no ACTUAL row yet are counted at their worst case. An ESTIMATE row is written before anything is uploaded.
    Every row of a record goes to the sessions/costs.csv of the worktree that launched it (skipped, with a message, when that worktree is gone).
  - an odd answer about a job's stage (stage_answer, the kinds in ODD_ANSWER_KINDS: the cloud tail): an error, or a 404 before the job's time is up, changes no record.
  - a launch that never made a job (the hub refused it, or the upload failed) is closed with a $0 ACTUAL row. A finished job gets its ACTUAL row once."""
import contextlib, csv, datetime, hashlib, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('pipeline', 'pipeline/qa', 'pipeline/imagery', 'scripts'): sys.path.insert(0, str(ROOT / _d))

LIVE = ('SCHEDULING', 'RUNNING')
TERMINAL = ('COMPLETED', 'ERROR', 'CANCELED', 'DELETED')
ODD_ANSWER_KINDS = ('tail',)      # the kinds held to stage_answer(): an error or an early 404 of the hub changes nothing in their records
SCHED_ROOM_S = 300      # the longest a job waits for a machine (cloud_render.SCHED_TIMEOUT, held equal by a test): with its timeout, the time after which it cannot be running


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


def cancelled_minutes(j, limit_s):
    """for a job whose running time the hub does not give -> (minutes or None, a note for the cost row). The hub gives a CANCELED job no `durations` and no `finished_at` (37 of 37
    cancelled jobs on our account, 25 Dec 2026), so every cancelled job used to be booked at its worst case. Cancelled with no `started_at` on a whole answer (it has `created_at`):
    it never got a machine, 0 minutes. Cancelled after its start: at most the time from its start to now, never more than `limit_s` (its timeout). Anything else: None (the worst case)."""
    t0 = getattr(j, 'started_at', None)
    if stage_of(j) != 'CANCELED' or not isinstance(getattr(j, 'created_at', None), datetime.datetime): return None, ''
    if t0 is None: return 0.0, ', cancelled before it got a machine'
    if not isinstance(t0, datetime.datetime) or not _money(limit_s): return None, ''
    if t0.tzinfo is None: t0 = t0.replace(tzinfo=datetime.timezone.utc)
    s = min(max(0.0, (datetime.datetime.now(datetime.timezone.utc) - t0).total_seconds()), float(limit_s))
    return round(s / 60, 2), ', at most: cancelled, and the hub gives a cancelled job no end time'


def _is_404(e): return getattr(getattr(e, 'response', None), 'status_code', None) == 404      # the status code only: a job id or a request id may hold '404', and a job wrongly taken for gone is paid for twice


def inspect_stage(api, jid):
    try: return stage_of(api.inspect_job(job_id=jid))
    except Exception as e: return 'DELETED' if _is_404(e) else 'UNKNOWN'      # 404: the job is gone


def time_up(rec):
    """can this record's job no longer be running, whatever the hub answers? Its creation + its timeout + the longest wait for a machine has passed. An unreadable stamp: no."""
    try: t0 = datetime.datetime.strptime(rec['created'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc); room = int(rec.get('timeout') or 24 * 3600) + SCHED_ROOM_S
    except (KeyError, ValueError, TypeError): return False
    return datetime.datetime.now(datetime.timezone.utc) > t0 + datetime.timedelta(seconds=room)


def stage_answer(rec, st):
    """THE rule for one answer of the hub about where a record's job stands (inspect_stage's word). For ODD_ANSWER_KINDS an error ('UNKNOWN') and a 404 before the job's time is up are
    NO ANSWER: what the record says stays, so nothing is closed, booked or launched on them; a job once seen COMPLETED stays COMPLETED. -> the stage the record holds now"""
    if rec.get('kind') not in ODD_ANSWER_KINDS: return st
    if rec.get('stage') == 'COMPLETED': return 'COMPLETED'
    if st == 'UNKNOWN' or (st == 'DELETED' and not time_up(rec)): return rec.get('stage') or 'UNKNOWN'
    return st


def cost_text(rec):
    """a record's cost in words; a record may be booked with no amount (adopted from a ledger whose row could not be read)"""
    if rec.get('actual_usd') is not None: return f"${rec['actual_usd']:.4f}"
    return 'booked in the ledger (the amount is not in this record)' if rec.get('actual_written') else 'not booked yet'


def refused(e):
    """a definitive refusal (HTTP 400 / 422; 401 / 402 / 403: bad token, no credit, not allowed): the hub made no job"""
    return type(e).__name__ == 'BadRequestError' or getattr(getattr(e, 'response', None), 'status_code', 0) in (400, 401, 402, 403, 422)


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


def booked_usd(path, tag):
    """the amount of the job's ACTUAL row in that ledger, or None when there is none that reads as an amount"""
    try:
        with open(path, newline='') as fh:
            for r in csv.DictReader(fh):
                if row_here([r], tag, 'ACTUAL'):
                    v = float(r.get('actual_usd'))
                    return v if _money(v) else None
    except (OSError, ValueError, TypeError, csv.Error): pass
    return None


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
    if msg: raise Stop(msg + '\n' + nums + '\nNothing was uploaded or launched.')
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
    mins, note = None, ''
    try:
        job = api.inspect_job(job_id=rec['job_id']); mins = running_minutes(job)
        if mins is None: mins, note = cancelled_minutes(job, rec.get('timeout'))
    except Exception as e:      # ODD_ANSWER_KINDS: a failed call, or a 404 before the job's time is up, books nothing: a worst-case row cannot be taken back
        if rec.get('kind') in ODD_ANSWER_KINDS and not (_is_404(e) and time_up(rec)):
            print(f"run {rec['tag']}: its cost is not booked yet: the hub gave no answer about job {rec['job_id']} ({type(e).__name__}). python3 pipeline/paidjob.py reconcile books it later."); return
    known = _money(mins) and _money(rec.get('price_h'))      # a running time or a price that is not a plain amount (the hub's answer, an older record): the worst case, never a raw error or a NaN row
    usd = round(mins / 60 * rec['price_h'] if known else rec['worst'], 4)
    if not known: mins = None
    _row(rec, 'ACTUAL', f"{stage}, {mins} min{note if mins is not None else ', charged at the worst case'}, job {rec['job_id']}", actual=usd)
    rec.update(actual_written=True, actual_usd=usd, minutes=mins); save(rec)


def refresh(api, rec):
    """where an open record's job stands now. Ended: the ACTUAL row; a job that did not complete closes the record. Never launches."""
    if not rec.get('job_id') or (rec['state'] == 'closed' and rec.get('actual_written')): return rec
    st = stage_answer(rec, inspect_stage(api, rec['job_id']))
    if rec['state'] == 'closed':      # closed without its row (an older record): book it, keep what it says it ended as
        if st in TERMINAL: write_actual(api, rec, rec['stage'])
        return rec
    rec['stage'] = st
    if st in TERMINAL:
        write_actual(api, rec, st)
        if rec.get('actual_written') and (st != 'COMPLETED' or not rec.get('fetches', True)): _close(rec, st)
    save(rec); return rec


def done(rec, ok=True, why='', keep=False):
    """the results are here (or the job made nothing: ok=False counts as a failure): close the record.
    keep: not fetched here, but a job that COMPLETED stays recorded as COMPLETED: what it made was paid for and may still be fetched"""
    _close(rec, rec['stage'] if ok or (keep and rec['stage'] == 'COMPLETED') else 'NO_OUTPUT', fetched=ok, fetched_in=str(ROOT), reason=why)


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
    rec = dict(tag=tag, key=key, kind=kind, video=video, items=list(items), flavor=flavor, price_h=price_h, timeout=int(timeout), est=round(est, 4), worst=round(timeout / 3600 * price_h, 4), created=now_utc(), state='open',
               branch=branch or branch_of(), root=str(ROOT), job_id=job.id, stage=stage_of(job), launching=None, actual_written=False, actual_usd=None, fetched=False, fetches=fetches, approved_by=approved_by, sigs=sigs, from_hub=True)
    here = ledger(rec)
    if not _in(here, f'{tag} ESTIMATE'): _row(rec, 'ESTIMATE', f'{what}; adopted job {job.id}', est=rec['est'])
    if rec['stage'] in TERMINAL:
        if _in(here, f'{tag} ACTUAL'): rec.update(actual_written=True, actual_usd=booked_usd(here, tag))
        else: write_actual(api, rec, rec['stage'])
        if rec['stage'] != 'COMPLETED' or not fetches: _close(rec, rec['stage'], abandoned=rec['stage'] in ('CANCELED', 'DELETED'))
    save(rec); print(f"adopted: job {job.id} ({rec['stage']}) was on the hub and had no record here"); return rec


def start(api, *, kind, video, key, items, flavor, price_h, timeout, est, what, create, prepare=None, approval='', again=False, branch=None, approved_by=None, block_done=False, fetches=True, sigs=None, money=None, waiter=None, supersede=()):
    """Launch one job, or adopt the one that is already there. create(tag, labels) -> job; prepare(tag) uploads what the job reads.
    waiter: who waits for the job (dict with `pid`): written into the record under the lock, with the launch or the adoption, so no other call ever sees the job without it.
    money(worst) -> a line of numbers, or raises Stop: another money rule in place of guard() (the cloud tail holds itself to cloud_render's, which knows a video's approved higher budget).
    sigs: {item: fingerprint of what it was asked to make}; a fetch into another worktree takes only items whose fingerprint still matches.
    fetches: the record stays open after a COMPLETED job until done() (the results are fetched); False for a job nobody fetches here.
    block_done: a COMPLETED record of the same key is not launched again without `again` (pictures pass False: the caller drops what it already has).
    supersede: tags of open records of this key whose ended job is paid again on purpose: they are not adopted, and they are given up only once the new job exists (or may exist), so a launch
    that is refused or fails changes nothing in them.
    -> the record; rec['adopted'] says whether this call adopted instead of launching."""
    import jobids
    launch_problem(kind=kind, video=video, key=key, items=items, flavor=flavor, price_h=price_h, timeout=timeout, est=est, what=what, branch=branch, approved_by=approved_by, sigs=sigs,
                   calls=(('a job maker', create, True), ('an upload step', prepare, False), ('a money rule', money, False)))
    with locked():
        known = {r.get('job_id') for r in records()}
        for job in _by_label(api, ys_key=key):      # the record may be lost (a fresh clone): every job the hub has under this key becomes a record first, so the rules below see it
            if job.id not in known and not (again and stage_of(job) in TERMINAL):
                adopt(api, job, kind=kind, video=video, key=key, items=items, flavor=flavor, price_h=price_h, timeout=timeout, est=est, what=what, branch=branch, approved_by=approved_by, fetches=fetches, sigs=sigs)
        same = [r for r in records(kind, video) if r['key'] == key and r['tag'] not in supersede]
        for r in same:
            if r['state'] == 'open': r = resolve(api, r)
            if r['state'] == 'open' and not (block_done and again and r['stage'] == 'COMPLETED'):
                if waiter: add_waiter(r, waiter); save(r)
                print(f"adopted: job {r['job_id']} of run {r['tag']} is already out ({r['stage']}); nothing is launched"); return dict(r, adopted=True)
        if again:
            for r in records(kind, video):
                if r['key'] == key and r['state'] == 'open' and r['stage'] == 'COMPLETED' and r['tag'] not in supersede: _close(r, 'COMPLETED', reason='run again on purpose (--again) before its results were fetched')
        same = [r for r in records(kind, video) if r['key'] == key]
        def give_up():
            for t in supersede:
                old = find(tag=t)
                if old and old['state'] == 'open': done(old, ok=False, why='paid again on purpose')
        if not again:
            if block_done:
                fin = [r for r in same if r.get('stage') == 'COMPLETED']
                if fin: raise Stop(f"REFUSED: this job was done already (run {fin[-1]['tag']}, job {fin[-1]['job_id']}): fetch its results; to pay for it again on purpose add --again. Nothing was launched.")
            bad = [r for r in same if r.get('stage') not in ('COMPLETED', 'NEVER_LAUNCHED', None) and not r.get('abandoned')]
            if len(bad) >= 2: raise Stop(f"REFUSED: this job has failed twice ({', '.join(r['stage'] for r in bad)}; jobs {', '.join(str(r.get('job_id')) for r in bad)}): read the job log, fix the cause, then add --again. Nothing was launched.")
        clash = [r for r in records(kind, video) if r['state'] == 'open' and r['tag'] not in supersede and set(r['items']) & set(items)]
        if clash: raise Stop(f"REFUSED: run {clash[0]['tag']} is still open for {sorted(set(clash[0]['items']) & set(items))[:4]}: fetch it, or python3 pipeline/paidjob.py abandon {clash[0]['tag']}. Nothing was launched.")
        worst = round(timeout / 3600 * price_h, 4)
        rec = dict(tag=None, key=key, kind=kind, video=video, items=list(items), flavor=flavor, price_h=price_h, timeout=int(timeout), est=round(est, 4), worst=worst, created=now_utc(), state='open',
                   branch=branch or branch_of(), root=str(ROOT), sigs=sigs, job_id=None, stage=None, launching=None, actual_written=False, actual_usd=None, fetched=False, fetches=fetches, approved_by=approved_by)
        if waiter: add_waiter(rec, waiter)
        require_on()
        import spend_guard
        bad = spend_guard.test_run_problem(video, kind)      # also when another money rule stands in for guard(): the test line's name is for repo test runs only
        if bad: raise Stop(bad + '\nNothing was uploaded or launched.')
        line = money(worst) if money else guard(worst, video, approval, kind=kind)
        if not isinstance(line, str) or not line.strip(): raise Stop(f'REFUSED: the money rule of this launch answered {str(line)[:40]!r}, not its line of figures: without it nothing says the launch was judged. Nothing was uploaded or launched.')
        print('MONEY: ' + line)
        rec['tag'] = tag = jobids.new_tag(video[11:] or video, kind); save(rec)      # the intent BEFORE any row, upload or launch
        _row(rec, 'ESTIMATE', f'{what}; {flavor}, timeout {int(timeout)} s, worst ${worst:.2f}', est=rec['est'])
        try:
            if prepare: prepare(tag)
        except Exception as e:
            never_launched(rec, f'the upload failed ({type(e).__name__})'); raise
        rec['launching'] = now_utc(); save(rec)      # BEFORE run_job: from here a job may exist
        try: j = create(tag, {'ys_run': tag, 'ys_key': key, 'video': video[:50], 'stage': kind})
        except Exception as e:
            if not refused(e): give_up(); print(f'the reply to the launch was lost ({type(e).__name__}): run the same command again, it adopts the job if one was made'); raise      # the mark stays
            never_launched(rec, 'the hub refused the job at creation'); raise Stop(f'the hub refused to create the job ({type(e).__name__}: {str(e)[:200]}); no job exists and $0 was charged.')
        rec.update(job_id=j.id, stage='SCHEDULING', launching=None); save(rec)
        give_up()
        return dict(rec, adopted=False)


def add_waiter(rec, waiter):
    """one more who waits for this record's job; every waiter is kept (a second one is not forgotten because a first one is there). The caller holds the lock and saves."""
    old = rec.get('waiters') if isinstance(rec.get('waiters'), list) else []
    rec['waiters'] = [w for w in old if isinstance(w, dict) and (w.get('pid'), w.get('started')) != (waiter.get('pid'), waiter.get('started'))] + [waiter]


def abandon(api, tag, cancel=False):
    """cancel the job if it lives, charge it, close. A job of ODD_ANSWER_KINDS that is still out is cancelled only with cancel=True (abandon TAG --cancel): the command is printed by stops that
    a person may follow long after they were written, and it must not end a live paid job. -> 0 closed, 1 still open (try again), 2 no such run"""
    with locked():
        rec = find(tag=tag)
        if not rec: print(f'no run {tag}'); return 2
        if rec['state'] != 'open':
            if rec.get('actual_written') or not rec.get('job_id'): print(f'run {tag} is already closed'); return 0
            refresh(api, rec); print(f"run {tag}: " + (f"booked {cost_text(rec)}" if rec['actual_written'] else 'its job has not ended: nothing booked, try again')); return 0 if rec['actual_written'] else 1
        if not rec.get('job_id'):
            have = _by_label(api, ys_run=tag)
            if have: rec.update(job_id=have[0].id); save(rec)
            elif not rec.get('launching'): never_launched(rec, 'abandoned before the job was asked for'); return 0
            else:
                _row(rec, 'ACTUAL', 'UNSEEN_LAUNCH, abandoned; charged at the worst case: it may exist', actual=rec['worst']); rec.update(actual_written=True, actual_usd=rec['worst'], abandoned=True); _close(rec, 'UNSEEN_LAUNCH'); return 0
        st = stage_answer(rec, inspect_stage(api, rec['job_id']))
        if st not in TERMINAL:
            if rec.get('kind') in ODD_ANSWER_KINDS and not cancel:
                print(f"run {tag}: job {rec['job_id']} is not seen to have ended ({st}); nothing is cancelled and the run stays open. It ends by itself within its timeout of {int(rec.get('timeout') or 0) // 60} min: "
                      f"run the render command again after that. (Ending a running job on purpose: docs/CLOUD_TAIL.md, 'abandon'.)"); return 1
            try: api.cancel_job(job_id=rec['job_id'])
            except Exception as e: print(f'the cancel did not go through ({type(e).__name__})')
            st = stage_answer(rec, inspect_stage(api, rec['job_id']))
            if st not in TERMINAL: print(f"the hub does not confirm that {rec['job_id']} has stopped ({st}); the run stays open: abandon again"); return 1
        write_actual(api, rec, st)
        if not rec.get('actual_written'): rec['stage'] = st; save(rec); print(f'run {tag} stays open: abandon again once the hub answers'); return 1
        _close(rec, st, abandoned=True); print(f"run {tag} abandoned ({st}), {cost_text(rec)} logged")
        if st == 'COMPLETED' and rec.get('kind') in ODD_ANSWER_KINDS: print('the job had completed: its result is not given up, the same render command fetches it for $0')
        return 0


def reconcile(api):
    with locked():
        for r in records(loose=True):
            if not r.get('actual_written') and r.get('job_id'):
                refresh(api, r); print(f"{r['tag']}: {r['stage']}" + (f", {cost_text(r)} logged" if r['actual_written'] else ''))


def status():
    rs = records(loose=True)
    for r in rs: print(f"{r['tag']}  {r['kind']}  {r['video']}  {r['state']}  job {r.get('job_id')} {r.get('stage')}  est ${r['est']:.2f} worst ${r['worst']:.2f} actual {r.get('actual_usd')}")
    if not rs: print('no run records')
    why = off_reason()
    if why: print(why)


def main(a, api=None):
    if a == ['status']: status(); return 0
    if not (a == ['reconcile'] or (a[:1] == ['abandon'] and len(a) in (2, 3) and a[2:] in ([], ['--cancel']))): sys.exit(__doc__)
    if api is None:
        from huggingface_hub import HfApi
        api = HfApi()
    if a[0] == 'reconcile': reconcile(api); return 0
    return abandon(api, a[1], cancel=len(a) == 3)


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
