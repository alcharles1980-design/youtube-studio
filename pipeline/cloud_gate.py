#!/usr/bin/env python3
"""cloud_gate.py: ONE verdict for one PUSHED commit before it goes to review, from Hugging Face machines side by side (docs/CLOUD_GATE.md; Albert, 24 and 25 Dec 2026).

  python3 pipeline/cloud_gate.py <commit>   [--wait S: poll up to S seconds, default 480]   [--again]

  a  the full test suite, split over machines        cloud_checks.py's own suite: same jobs, same records, never a second launcher
  d  every test file the diff adds or changes, run 10 times     a run that fails some of the time is FLAKY, a run past 300 s is SLOW: both fail, with the times
  b  the guard-removal table: not built in this change (change request 173)
  c  forced failures of outside calls, e  fresh clone, f  static rules: not built

Exit, as cloud_checks.py: 0 passed, 1 failed, 2 no verdict, 3 still running: run the SAME command again (it only polls; nothing is launched twice).
What a job's end means is cloud_checks.outcome(), for the suite and the ten runs alike. --again pays on purpose for a job that broke and left no verdict, and only for that: part d
gets NEW jobs for just the files left over, the suite launches just the broken shards again. A finished job whose result cannot be fetched is pending: run the same command
again; nothing pays for it twice.
What has failed stays failed, also when seen only in a job log: it is written into the run record, no later run takes it away, and the verdict is FAIL whatever else goes wrong.
A job that left no result and no end line in its log is UNPROVEN (it may have been red): nothing replaces it until --accept-lost TAG "why" records that it may be run again.
The first run of a commit writes its run record (in the git folder, ys_gate_runs/<commit>.json): everything that decides a launch (base, changed files, CI setup, job program
with its sha256, machine type, limits, image, boot line, and every job with its key). Every later run uses it, so neither a merge to main nor a later edit of the program, its
limits or this file launches or pays for anything again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and takes the newest job of a key by
the job's own time. Nothing depends on this process staying alive: every job is a pipeline/paidjob.py run record (kind 'check', the test line) and a Hugging Face job found
again by its key. Each job has a timeout; the jobs of one try of a part are under $0.50 at worst. Run it from a work copy whose gate program files are committed: it refuses
otherwise."""
import argparse, contextlib, hashlib, io, json, os, re, statistics, sys, time, types

import cloud_checks as cc, paidjob

SUITE_JOBS = 10        # part a: CI's other steps in 1 job, the tests in 9. From 9 on the slowest job is the slowest single test file (814 s; 7 shards: 989 s); billing is by the minute
REPEAT = 10            # part d: runs of each added or changed test file
SLOW_S = 300           # part d: a single run longer than this, on the job's machine (2 to 3 times slower than GitHub's), is SLOW
MAX_JOBS = 16          # machines part d may use
NOT_REPEATED = ('tests/test_cloud_states.py',)      # part d: one run takes 991 s on the job's machine, ten fit no job. The suite (part a) runs it; part d names it NOT COVERED
AGAIN_MAX = 3          # how often --again adds new jobs for what has no verdict
BAD = ('SLOW', 'FLAKY', 'FAILS', 'RED')      # the answers about a test file that fail the commit
NOT_BUILT = (('b', 'not built in this change (guard table: change request 173)'), ('c', 'not built: forced failures of outside calls'), ('e', 'not built: fresh clone'), ('f', 'not built: static rules'))
FLAVOR = 'cpu-upgrade'      # the machine of every job of the gate
STATE = {0: 'PASS', 1: 'FAIL', 2: 'NO VERDICT', 3: 'RUNNING'}
POLL = 45
# the files a job's key is made from: with an edit of one of them not committed, every job would be keyed anew and paid for a second time (25 Dec 2026: 16 jobs)
PROGRAM = ('pipeline/cloud_gate.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py')


def git_out(*a):
    r = cc.git(*a)
    if r.returncode: raise cc.NoVerdict(f'git {" ".join(a)[:80]} failed: {r.stderr[-200:]} This run launched nothing.')
    return r.stdout


# ---------- what the commit changes ----------
def base_of(sha):
    """the commit the diff is taken against: where the commit left origin's main (asked of origin itself); for a commit already on main, its first parent"""
    tip = git_out('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
    if not tip: raise cc.NoVerdict('origin has no branch main to compare the commit with. This run launched nothing.')
    git_out('fetch', '-q', '--no-tags', 'origin', 'refs/heads/main')      # a no-op when the clone has it already
    base = git_out('merge-base', tip, sha).strip()
    return git_out('rev-parse', '--verify', sha + '~1').strip() if base == sha else base


def diff_files(base, sha):
    return [f for f in git_out('diff', '--name-only', '--no-renames', '--diff-filter=AMT', '-z', base, sha).split('\0') if f]      # --no-renames: a copy or a rename is an added file, whatever diff.renames says


# ---------- the run record of a commit: everything that decides a launch, fixed by the first run ----------
RECORD = ('commit', 'base', 'files', 'tests', 'setup', 'source', 'source_sha256', 'times', 'limit', 'flavor', 'image', 'boot', 'jobs', 'failed')


def record_of(sha):
    return (cc.ROOT / git_out('rev-parse', '--git-common-dir').strip()).resolve() / 'ys_gate_runs' / f'{sha}.json'      # shared by every worktree, as the paid-job records are


def plan_of(sha):
    """-> the record of this commit, made now if there is none. Written under another name and then linked into place: never half a file, and of two first runs one wins."""
    source = cc.job_source()      # read BEFORE the check below: what is read here is what is committed
    edited = git_out('status', '--porcelain', '--', *PROGRAM)
    if edited: raise cc.NoVerdict('REFUSED: the gate\'s own program has edits that are not committed, so its jobs would be launched and paid a second time:\n' + edited + 'Commit or put them back, then run this again. This run launched nothing.')
    f = record_of(sha)
    if not f.exists():
        base = base_of(sha); files = diff_files(base, sha)
        tests = [x for x in files if re.fullmatch(r'tests/test_\w+\.py', x)]
        plan = dict(commit=sha, base=base, files=files, tests=tests, setup=cc.ci_plan(sha)[0], source=source,
                    source_sha256=hashlib.sha256(source.encode()).hexdigest(), times=REPEAT, limit=SLOW_S, flavor=FLAVOR, image=cc.CI_IMAGE, boot=cc.BOOT, jobs={}, failed={})
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(plan))
        with contextlib.suppress(FileExistsError): os.link(tmp, f)
        tmp.unlink()
    plan = read_record(sha)
    if plan['source'] != source: print(f"note: the jobs of this commit use the job program of its first run (sha256 {plan['source_sha256'][:12]}), not the one here. To judge it with the one here, delete {f}: every repeat job is then paid again.")
    return plan


def read_record(sha):
    f = record_of(sha)
    try:
        plan = json.loads(f.read_text())
        whole = all(k in plan for k in RECORD) and plan['commit'] == sha and hashlib.sha256(plan['source'].encode()).hexdigest() == plan['source_sha256']
    except (OSError, ValueError, TypeError, AttributeError): whole = False
    if not whole: raise cc.NoVerdict(f'REFUSED: the run record {f} is damaged. Look at the Hugging Face jobs, then delete the file (the next run plans the commit anew and may pay for jobs again).')      # also raised after a launch: it must not say nothing was launched
    return plan


def add_reds(into, more):
    for letter, found in more.items():
        have = into.setdefault(letter, {})
        for k, v in found.items(): have.setdefault(k, v)


def update(ctx, change):
    """one change of the run record, read and written under the paid-job lock, so two runs never drop each other's jobs or failures. Every red this run knows is written with it."""
    with paidjob.locked():
        plan = read_record(ctx['sha']); add_reds(plan['failed'], ctx['failed']); change(plan); paidjob.atomic(record_of(ctx['sha']), json.dumps(plan))
    ctx['jobs'], ctx['failed'] = plan['jobs'], plan['failed']


def remember(ctx, letter, found):
    """a red run is a red run: known at once (also when the record cannot be written), written into the record, and no later run takes it away"""
    add_reds(ctx['failed'], {letter: found})
    update(ctx, lambda p: None)


# ---------- the jobs of one part ----------
def job_of(api, ctx, check, mode, part, key_part, timeout, round_=0):
    """one job as the record keeps it, its key worked out once. NO price is kept or asked: what a job costs is read when it is launched (cloud_checks.launch_jobs)"""
    return dict(check=check, mode=mode, part=part, key_part=key_part, flavor=ctx['flavor'], timeout=timeout, round=round_, image=ctx['image'], boot=ctx['boot'],
                key=paidjob.key_of(cc.KIND, ctx['sha'], check, key_part, ctx['image'], ctx['source'], ctx['boot']))


def repeat_jobs(api, ctx, files, round_):
    n = min(MAX_JOBS, len(files)); word = f'r{round_}-' if round_ else ''; out = []
    for k in range(n):
        part = dict(files=files[k::n], times=ctx['times'], limit=ctx['limit'], user='runner', setup=ctx['setup'])
        out.append(job_of(api, ctx, f'repeat-{word}{k + 1}of{n}', 'repeat', part, part, cc.TIMEOUT['repeat'], round_))
    return out


said = cc.said


def launch(api, ctx, letter, jobs):
    """every job of `jobs` not yet launched in this run -> why one is not, or None. Adopted, never launched twice (cloud_checks.launch_jobs: the existing ones first). A refusal
    is remembered for this run: the next poll launches nothing new, and still reads every job that exists. A second try that was refused leaves the record, so that no later run
    pays for it without --again."""
    todo = [j for j in jobs if j['check'] not in ctx['recs']]
    def start(j, price_h, est):
        return cc.launch_job(api, types.SimpleNamespace(flavor=j['flavor'], again=False), ctx['sha'], cc.REPO_VIDEO, j['check'], j['part'], j['key_part'], j['mode'], j['image'],
                             ctx['source'], price_h, est, j['timeout'], ctx['branch'], ctx['url'], key=j['key'], boot=j['boot'])
    got, why, no = cc.launch_jobs(api, ctx['flavor'], todo, start, f'{todo[0]["mode"]} jobs' if todo else 'jobs', refused=ctx['refused'].get(letter))
    ctx['recs'].update(got)
    if no:
        ctx['refused'][letter] = why
        drop = {x['check'] for x in todo if x['round'] and x['check'] not in got and not any(r.get('stage') != 'NEVER_LAUNCHED' for r in mine(ctx['sha'], x['check']))}
        update(ctx, lambda p: p['jobs'].__setitem__(letter, [x for x in p['jobs'][letter] if x['check'] not in drop]))
    return why or ctx['refused'].get(letter)


def note_reds(ctx, jobs, judged):
    """part d: a red or slow run SEEN, in a result or only in a job log, goes into the run record at once, under its file"""
    found = {}
    for j in jobs:
        x = judged.get(j['check'])
        if x is None: continue
        files = j['part']['files']
        for f in files:
            if x.result is not None:
                end, line = judge_repeat(f, x.result.get('steps') or [], ctx['times'])
                if end in BAD: found.setdefault(f, [end, line])
            else:
                seen = [(name, rc, failing) for name, rc, failing in x.red if name.rpartition(' #')[0] == f or name.rpartition(' #')[0] not in files]      # a line too cut to name a file counts for each of them
                if seen:
                    end = 'SLOW' if any(rc is None for _, rc, _ in seen) else 'RED'
                    found.setdefault(f, [end, f"{end} {f}: seen in the job log of {j['check']}, which gave no result: {'; '.join(f'{n}: {(l or [rc])[-1]}' for n, rc, l in seen[:2])[:300]}"])
    remember(ctx, 'd', found)


def gather(api, sha, ctx, jobs):
    """-> ({check: outcome of an ended job}, [check still running], [why a job gave no verdict]). The last list names the pending ones first: those are never paid for again."""
    judged, running, pending, broken = {}, [], [], []
    for j in jobs:
        check = j['check']
        if check not in ctx['recs']: continue
        try:      # job by job: one that cannot be asked, read or recorded hides nothing of the others
            done = cc.wait(api, ctx['recs'][check], 0)
            if done is None: running.append(check); continue
            x = judged[check] = cc.judge(api, done, check, sha)
            if x.state == 'PENDING': pending.append(f'{check}: result pending, {x.why}: run the same command again (nothing is launched)')
            elif x.state == 'UNPROVEN': pending.append(f'{check}: UNPROVEN, {x.why}')
            elif x.result is None: broken.append(f"{check}: {x.said.splitlines()[0][:200] if x.said else x.why}" + ('; the job log is unclear' if 'unclear' in x.why else ''))
            elif x.result.get('error'):
                broken.append(f"{check}: {x.result['error']}")
                x.result = dict(x.result, steps=[s for s in x.result.get('steps') or [] if not s['ok']])      # of a job that broke, only what had already failed counts
            elif x.state == 'NONE': broken.append(f'{check}: {x.why}')
            note_reds(ctx, [j], judged)
        except Exception as e: broken.append(f'{check}: {type(e).__name__}: {said(e)[:160]} (run the same command again: a job that exists is adopted)')
    return judged, running, pending + broken


def run_jobs(api, o, ctx, letter, plan, retry):
    """plan() -> the jobs of the first try, made once and recorded. Launch or adopt, collect. With --again, what has no verdict (retry(judged) -> the jobs for what is left)
    gets NEW jobs of their own names, added to the record before the launch: an earlier run is never launched again and never replaced."""
    if letter not in ctx['jobs']:
        jobs = plan()
        update(ctx, lambda p: p['jobs'].setdefault(letter, jobs))
    jobs = ctx['jobs'][letter]
    why = launch(api, ctx, letter, jobs)
    judged, running, broken = gather(api, ctx['sha'], ctx, jobs)
    if o.again and letter not in ctx['again'] and not running and not why:
        round_ = 1 + max((j['round'] for j in jobs), default=0)
        new = retry(judged, round_)
        if new and round_ > AGAIN_MAX: broken.insert(0, f'NO VERDICT after {AGAIN_MAX} more tries: another --again launches nothing. Fix the cause in a new commit.')
        elif new:
            ctx['again'].add(letter)
            update(ctx, lambda p: p['jobs'][letter].extend(j for j in new if j['check'] not in {x['check'] for x in p['jobs'][letter]}))
            why = launch(api, ctx, letter, new); jobs = ctx['jobs'][letter]
            judged, running, broken = gather(api, ctx['sha'], ctx, jobs)
    if why: broken.append(why)
    return jobs, judged, running, broken


def mine(sha, prefix):
    return [r for r in paidjob.records(cc.KIND, cc.REPO_VIDEO) if any(i.startswith(f'{sha[:12]}:{prefix}') for i in r['items'])]


def money(sha, prefix):
    """-> (estimate, actual so far, jobs, is a cost still to come) of this commit's jobs whose check name starts with prefix, from the ledger's rows wherever they are (this
    work copy's, the launching ones', rows committed by an earlier session) and, for a run with no row there, from its record. Left out: only a job that was never made."""
    recs = {r.get('tag') or f'record {i}': r for i, r in enumerate(mine(sha, prefix))}
    rows = cc.booked([cc.ROOT / 'sessions/costs.csv', *[paidjob.ledger(r) for r in recs.values()]])
    made = re.compile(rf'ESTIMATE \({re.escape(prefix)}[^ ;]* of commit {sha[:12]}\b')
    tags = dict.fromkeys([*recs, *[t for (t, kind), (_, text) in rows.items() if made.search(text)]])
    est = act = 0.0; jobs = 0; owed = False
    for t in tags:
        r = recs.get(t) or {}; a = rows.get((t, 'ACTUAL'))
        if r.get('stage') == 'NEVER_LAUNCHED' or (a and 'NEVER_LAUNCHED' in a[1]): continue
        e = rows.get((t, 'ESTIMATE')); cost = a[0] if a else r.get('actual_usd')
        jobs += 1; est += e[0] if e else r.get('est') or 0; act += cost or 0; owed = owed or cost is None
    return round(est, 4), round(act, 4), jobs, owed


def live(api, sha, prefix):
    """the jobs of this part that are still running, whoever launched them and whatever happened to this part: they are asked about (which also books one that has ended).
    A launch that got no reply is running when the hub lists a job with its tag, or when the hub cannot be asked."""
    out = []
    for r in mine(sha, prefix):
        if r.get('state') != 'open' or r.get('stage') in paidjob.TERMINAL or not (r.get('job_id') or r.get('launching')): continue
        name = f"{r['items'][0].partition(':')[2]} (job {r.get('job_id') or 'of a launch with no reply'})"
        try:
            if not r.get('job_id'):
                if list(api.list_jobs(labels={'ys_run': r['tag']})): out.append(name)
            elif cc.wait(api, r, 0) is None: out.append(name)
        except Exception as e: out.append(f'{name}, state not known ({type(e).__name__})')
    return out


def part(letter, what, state, detail, seconds=None, pending=False): return dict(part=letter, what=what, state=state, detail=detail, seconds=seconds, pending=pending)


def slowest(judged): return max((x.result.get('seconds') or 0 for x in judged.values() if x.result is not None), default=None)


def some(items, n): return '; '.join(items[:n]) + (f'; and {len(items) - n} more' if len(items) > n else '')


# ---------- part a: the suite ----------
def suite_once(api, o, ctx, again):
    """-> (exit code, its text, {check: outcome}); again: the shards that broke, and only those, are launched again"""
    buf = io.StringIO()
    args = types.SimpleNamespace(commit=ctx['sha'], wait=0, again=again, timeout=0, flavor=ctx['flavor'], shards=0, source=ctx['source'], jobs=ctx['jobs'].get('a'), outcomes={}, relaunch=lambda x: x.state == 'NONE',
                                 refused=ctx['refused'].get('a'))
    try:
        with contextlib.redirect_stdout(buf): code = cc.suite_in_shards(api, args)
    finally:      # also what it said, and the red it saw, before a refusal part-way
        if getattr(args, 'no', False): ctx['refused']['a'] = args.why
        (ctx['out'] / 'suite.txt').write_text(buf.getvalue())
        remember(ctx, 'a', {check: f'{check}: {cc.red_line(x)}' for check, x in args.outcomes.items() if x.state == 'RED'})
    return code, buf.getvalue(), args.outcomes


def part_suite(api, o, ctx):
    if 'a' not in ctx['jobs']:
        jobs = [job_of(api, ctx, j['check'], j['mode'], j['part'], j['key_part'], cc.TIMEOUT['shard']) for j in cc.shard_jobs(ctx['sha'], SUITE_JOBS)]
        update(ctx, lambda p: p['jobs'].setdefault('a', jobs))
    code, text, seen = suite_once(api, o, ctx, False)
    if code == 2 and o.again and 'a' not in ctx['again'] and any(x.state == 'NONE' for x in seen.values()):
        ctx['again'].add('a'); code, text, seen = suite_once(api, o, ctx, True)
    last = (text.splitlines() or [''])[-1][:400]
    if code == 1: remember(ctx, 'a', {'suite': last})
    if ctx['refused'].get('a'): last += f"; {ctx['refused']['a'][:600]}"
    f = cc.ROOT / 'WORK/cloud_checks/checks' / ctx['sha'] / 'suite/result.json'
    secs = json.loads(f.read_text()).get('slowest_job_seconds') if code != 3 and f.exists() else None
    return part('a', 'full test suite', STATE[code], last, secs, any(x.state == 'PENDING' for x in seen.values()))


def judge_repeat(f, steps, times_wanted=REPEAT):
    """the runs of one test file -> (verdict, line). A red or stopped run is a failure however few runs there are; ok only when all `times_wanted` ran and passed (the number the run record fixed). A run cut by the end
    of its job, or one that was killed, is no run."""
    mine_ = [s for s in steps if s['name'].rpartition(' #')[0] == f and not s.get('cut') and not s.get('none')]; secs = [s['seconds'] for s in mine_]
    times = f'{len(mine_)} runs, {min(secs):.0f} / {statistics.median(secs):.0f} / {max(secs):.0f} s (fastest / median / slowest)' if mine_ else 'no run'
    red = sum(not s['ok'] for s in mine_)
    end = 'SLOW' if any(s['rc'] is None for s in mine_) else ('FLAKY' if red < len(mine_) else 'FAILS') if red else 'NO VERDICT' if len(mine_) != times_wanted else 'ok'
    why = next((s['failing'][-1][:200] for s in mine_ if not s['ok'] and s.get('failing')), '')
    return end, f'{end} {f}: {times}' + (f', {red} of {len(mine_)} red' if red else '') + (f': {why}' if why else '')


def unrepeated(files):
    """changed test files part d does not run: shell tests, test_*.py anywhere else under tests/, and NOT_REPEATED"""
    return [f for f in files if f.startswith('tests/') and (f in NOT_REPEATED or f.endswith('.sh') or (re.search(r'/test_[^/]*\.py$', f) and not re.fullmatch(r'tests/test_\w+\.py', f)))]


def file_results(tests, jobs, judged, failed, times):
    """[(verdict, line)] per file, each job's runs judged by themselves: a failure in any try stands, else ten green runs in one try"""
    out = []
    for f in tests:
        steps_of = lambda x: (x.result.get('steps') or []) if x is not None and x.result is not None else []
        each = [judge_repeat(f, steps_of(judged.get(j['check'])), times) for j in jobs if f in j['part']['files']]
        kept = failed.get(f)
        out.append(tuple(kept) if kept else next((e for e in each if e[0] in BAD), None) or next((e for e in each if e[0] == 'ok'), None) or each[-1])      # every file is in a job of the first try
    return out


def part_repeat(api, o, ctx):
    skipped = unrepeated(ctx['files']); note = [f'NOT COVERED (changed, not repeated): {", ".join(skipped)}'] if skipped else []
    tests = [f for f in ctx['tests'] if f not in skipped]; what = f'{len(tests)} new or changed test files x{ctx["times"]}'
    if not tests: return part('d', what, 'PASS', note[0] if note else 'the diff adds or changes no test file')
    ends_of = lambda jobs, judged: file_results(tests, jobs, judged, ctx['failed'].get('d', {}), ctx['times'])
    waiting = lambda jobs, judged: {f for j in jobs if j['check'] not in judged or judged[j['check']].state in ('PENDING', 'UNPROVEN') for f in j['part']['files']}      # not judged, or nothing proven about it

    def retry(judged, round_):
        jobs = ctx['jobs']['d']; pending = waiting(jobs, judged)      # a pending or unproven file is never paid for again
        left = [f for f, (e, _) in zip(tests, ends_of(jobs, judged)) if e == 'NO VERDICT' and f not in pending]
        return repeat_jobs(api, ctx, left, round_)      # no file left = no job
    jobs, judged, running, broken = run_jobs(api, o, ctx, 'd', lambda: repeat_jobs(api, ctx, tests, 0), retry)
    ends = ends_of(jobs, judged); pending = any(x.state == 'PENDING' for x in judged.values())
    if running: return part('d', what, 'RUNNING', '; '.join([f'{len(running)} of {len(jobs)} jobs still running ({some(running, 6)})', *broken[-1:]]), pending=pending)
    (ctx['out'] / 'repeat.txt').write_text('\n'.join([l for _, l in ends] + note) + '\n')
    bad = [l for e, l in ends if e in BAD]; unknown = [l for e, l in ends if e == 'NO VERDICT']
    if unknown: unknown += broken
    state = 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS'
    return part('d', what, state, '; '.join([x for x in [some(bad + unknown, 4)] if x] + note) or f"all {len(tests)} files green {ctx['times']} times; times: {ctx['out'] / 'repeat.txt'}", slowest(judged), pending)


# name prefix of each part's jobs in the run records, and the part. A part not built yet (b, c, e, f) is one more function(api, o, ctx) -> part(...) added here.
PARTS = (('a', 'suite-', part_suite), ('d', 'repeat-', part_repeat))


def run_part(letter, prefix, fn, api, o, ctx):
    """one part never hides the others: a refusal or a hub error in it is that part's NO VERDICT. While any job of the part still runs, the part is RUNNING and names it."""
    try:
        p = fn(api, o, ctx)
    except (cc.NoVerdict, paidjob.Stop) as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', said(e)[:600])
    except Exception as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', f'{type(e).__name__}: {str(e)[:200]} (run the same command again: a job that exists is adopted)'.replace('\n', ' / ')[:300])
    try: running = [] if p['state'] == 'RUNNING' else live(api, ctx['sha'], prefix)
    except Exception as e: running = [f'jobs not known ({type(e).__name__}: {str(e)[:160]})']
    if running: p.update(state='RUNNING', detail=f"{p['detail']}; still running: {', '.join(running)}")
    return p


def red_lines(found):
    """one line a red test; the suite's own last line only when it names no shard"""
    return [v if isinstance(v, str) else v[1] for k, v in found.items() if k != 'suite' or len(found) == 1]


def verdict(parts):
    """-> exit code: a failure wins (also while other jobs run), then still running (run it again), then a missing verdict"""
    states = [p['state'] for p in parts]
    return 1 if 'FAIL' in states else 3 if 'RUNNING' in states else 2 if set(states) != {'PASS'} else 0


def conclude(ctx, parts):
    """THE verdict, in this one place, from everything known: a red run in the run record or seen in this call is FAIL, whatever else raised, was refused, could not be asked
    or still runs. -> exit code; the parts are marked."""
    with contextlib.suppress(cc.NoVerdict): add_reds(ctx['failed'], read_record(ctx['sha'])['failed'])      # another run's too
    for p in parts:
        p['running'] = p['state'] == 'RUNNING'
        lines = red_lines(ctx['failed'].get(p['part']) or {})
        if not lines: continue
        if not all(l[:80] in p['detail'] for l in lines[:3]): p['detail'] = f"RED: {some(lines, 3)}; {p['detail']}"
        if p['state'] != 'FAIL': p['state'], p['detail'] = 'FAIL', 'a red run of this commit stands. ' + p['detail']
    return verdict(parts)


def report(ctx, parts):
    code = conclude(ctx, parts); est = act = 0.0
    print(f"CLOUD GATE {STATE[code]}: commit {ctx['sha'][:12]} against {ctx['base'][:12]} ({len(ctx['files'])} files changed)")
    running = any(p['running'] for p in parts); pending = running
    for (_, prefix, _), p in zip(PARTS, parts):
        e, a, n, owed = money(ctx['sha'], prefix); est += e; act += a; pending = pending or owed; p.update(est_usd=e, actual_usd=a, jobs=n)
        t = f"{p['seconds'] / 60:.1f} min" if p['seconds'] else '-'
        print(f"  {p['part']}  {p['state']:<10} {t:>9}  est ${e:.4f}  actual ${a:.4f}  {n:>2} jobs  {p['what']}: {p['detail']}")
    for letter, why in NOT_BUILT: print(f'  {letter}  {why}')
    accepted = [cc.lost_line(r['tag'], r['accepted_lost']) for r in mine(ctx['sha'], '') if r.get('accepted_lost')]
    for line in accepted: print('  ' + line)
    print(f"  cost: estimated ${est:.4f}, actual {'so far ' if pending else ''}${act:.4f}; files: {ctx['out']}")
    if code == 2:
        if any(p.get('pending') for p in parts): print(f"  NO VERDICT: a finished job's result cannot be read yet: python3 pipeline/cloud_gate.py {ctx['sha']} (without --again); nothing is launched for it")
        print(f"  NO VERDICT: once the cause is fixed, python3 pipeline/cloud_gate.py {ctx['sha']} --again launches again only what broke and left no verdict, never a pending or unproven job")
    if code == 3: print('  STILL RUNNING: run the same command again (without --again); it only polls, nothing is launched twice.')
    if code == 1 and running: print('  Jobs are still running: run the same command again to collect them; the verdict stays FAIL.')
    (ctx['out'] / 'gate.json').write_text(json.dumps(dict(commit=ctx['sha'], base=ctx['base'], verdict=STATE[code], est_usd=round(est, 4), actual_usd=round(act, 4), accepted_lost=accepted, parts=parts), indent=1))
    return code


def known_reds(commit, ctx):
    """every red known for this commit, from this run and from its record, when the run itself could not finish"""
    found = {}
    if ctx: add_reds(found, ctx['failed'])
    with contextlib.suppress(Exception): add_reds(found, read_record(git_out('rev-parse', '--verify', f'{commit}^{{commit}}').strip())['failed'])
    return [l for f in found.values() for l in red_lines(f)]


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('commit'); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true'); a.add_argument('--accept-lost', nargs=2, metavar=('TAG', 'WHY'))
    o = a.parse_args(argv)
    ctx = None
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        sha, branch, url = cc.pushed_commit(o.commit)
        plan = plan_of(sha)
        out = cc.ROOT / 'WORK/cloud_gate' / sha; out.mkdir(parents=True, exist_ok=True)
        ctx = dict(plan, sha=sha, branch=branch, url=url, out=out, recs={}, refused={}, again=set())
        if o.accept_lost: cc.accept_lost(api, sha, *o.accept_lost)
        end = time.time() + o.wait
        while True:
            parts = [run_part(letter, prefix, fn, api, o, ctx) for letter, prefix, fn in PARTS]
            if all(p['state'] != 'RUNNING' for p in parts) or time.time() >= end: break
            time.sleep(min(POLL, max(0.1, end - time.time())))
        return report(ctx, parts)
    except (cc.NoVerdict, paidjob.Stop) as e: print(e)
    except Exception as e:      # never a traceback with exit 1, which means "the commit failed"
        print(f'CLOUD GATE NO VERDICT ({type(e).__name__}: {str(e)[:200]}). Jobs already launched stay launched: run the same command again, they are adopted.')
    reds = known_reds(o.commit, ctx)
    if not reds: return 2
    print(f'CLOUD GATE FAIL: a red run of this commit is known, whatever else went wrong: {some(reds, 3)}'); return 1


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
