#!/usr/bin/env python3
"""cloud_gate.py: ONE verdict for one PUSHED commit before it goes to review, from Hugging Face 8-CPU machines side by side (docs/CLOUD_GATE.md; Albert, 24 Dec 2026).

  python3 pipeline/cloud_gate.py <commit>      [--wait S: poll up to S seconds, default 480]  [--flavor F, default cpu-upgrade]  [--guard-flavor F, default cpu-basic]  [--again]
  python3 pipeline/cloud_gate.py <commit> --plan        what the first run would launch and cost; launches and writes nothing

  a  the full test suite, split over machines        cloud_checks.py's own suite: same jobs, same records, never a second launcher
  b  the guard-removal table                         every statement the commit's diff against main adds or changes in pipeline/ and scripts/ Python is taken out or forced
                                                     (pipeline/guard_edits.py, made from the diff, never by hand), and the tests that cover its file are run. A removal no test
                                                     catches FAILS the gate unless tests/guard_excused.json of the commit says why it changes nothing.
  d  every test file the diff adds or changes, run 10 times     a run that fails some of the time is FLAKY, a run past 300 s is SLOW: both fail, with the times
  c  forced failures of outside calls, e  fresh clone, f  static rules: version 2, not built (PARTS below is where they go)

Exit, as cloud_checks.py: 0 passed, 1 failed, 2 no verdict, 3 still running: run the SAME command again (it only polls; nothing is launched twice).
--again pays on purpose for what has no verdict: part b and d get NEW jobs for just the rows and files left over (the suite, as in cloud_checks.py: every shard).
What has failed stays failed: it is written into the run record, and no later run takes it away.
The first run of a commit writes its run record (in the git folder, ys_gate_runs/<commit>.json): everything that decides a launch (base, edits, CI setup, job program with its
sha256, machine types, image, boot line, and every job with its key). Every later run uses it, so neither a merge to main nor a later edit of the program, its limits or this
file launches or pays for anything again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and takes the newest job of a key by the job's own time.
Nothing depends on this process staying alive: every job is a pipeline/paidjob.py run record (kind 'check', the test line) and a Hugging Face job found again by its key.
Each job has a timeout; the jobs of one try of a part are under $0.50 at worst. Run it from a work copy whose gate program files are committed: it refuses otherwise."""
import argparse, contextlib, hashlib, io, json, os, pathlib, re, statistics, sys, time, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import cloud_checks as cc, paidjob, guard_edits

REPEAT = 10            # part d: runs of each added or changed test file
SLOW_S = 300           # part d: a single run longer than this, on the job's machine (2 to 3 times slower than GitHub's), is SLOW
GUARD_JOBS = 40        # machines the guard table may use (guard_edits.pack fills them by expected seconds)
GUARD_FLAVOR = 'cpu-basic'      # part b runs one test at a time: two CPUs are enough, at a third of the price of eight
MAX_JOBS = 16          # machines part d may use
AGAIN_MAX = 3          # how often --again adds new jobs for what has no verdict
CODE = ('pipeline/', 'scripts/')      # part b reads Python here (shell guards: version 2)
EXCUSED = 'tests/guard_excused.json'
V2 = (('c', 'forced failures of outside calls'), ('e', 'fresh clone'), ('f', 'static rules'))
STATE = {0: 'PASS', 1: 'FAIL', 2: 'NO VERDICT', 3: 'RUNNING'}
POLL = 45
# the files a job's key is made from: with an edit of one of them not committed, every job would be keyed anew and paid for a second time (25 Dec 2026: 16 jobs)
PROGRAM = ('pipeline/cloud_gate.py', 'pipeline/guard_edits.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py')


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
    return [f for f in git_out('diff', '--name-only', '--diff-filter=AMRT', '-z', base, sha).split('\0') if f]


def added_lines(base, sha, rel):
    """the line numbers (in the commit) of what the diff adds or changes in one file"""
    lines = set()
    for l in git_out('diff', '-U0', '--no-color', '--no-ext-diff', '--no-textconv', '--text', base, sha, '--', rel).split('\n'):      # whatever the machine's git settings say
        if l.startswith('@@'):
            start, _, n = l.split('+')[1].split(' ')[0].partition(','); lines.update(range(int(start), int(start) + int(n or 1)))
    return lines


def plan_rows(sha, base, files, changed):
    """-> (rows for the guard table, notes, census): guard_edits' rows of every changed Python file under CODE, each with the tests that cover its file. The census counts what
    became of every changed statement, and must add up to a count made on its own."""
    rows, notes, census = [], [], dict.fromkeys(guard_edits.CENSUS, 0)
    times = guard_edits.times_of(str(cc.ROOT), sha); sources = guard_edits.test_sources(str(cc.ROOT), sha)
    for rel in files:
        if not rel.startswith(CODE):
            if rel.endswith('.py') and not rel.startswith('tests/'): notes.append(f'not covered in version 1 (Python outside pipeline/ and scripts/): {rel}')
            continue
        if not rel.endswith('.py'):
            if not rel.endswith('.json'): notes.append(f'not covered in version 1 (not Python): {rel}')
            continue
        try:
            text = git_out('show', f'{sha}:{rel}'); lines = added_lines(base, sha, rel)
            ms, seen = guard_edits.analyse(rel, text, lines); units = guard_edits.changed_units(text, lines)
        except SyntaxError as e: raise cc.NoVerdict(f'{rel} of commit {sha[:12]} is not Python that can be read ({e}). This run launched nothing.')
        if sum(seen.values()) != units: raise cc.NoVerdict(f'REFUSED: the guard table lost count in {rel}: {units} changed statements, {sum(seen.values())} accounted for. A fault of the generator. This run launched nothing.')
        for k, v in seen.items(): census[k] += v
        tests, more = guard_edits.covering(sources, rel, changed, times)
        if more and ms: notes.append(f'{rel}: {more} more test files cover it and are not asked (at most {guard_edits.MAX_TESTS}); a row they alone would catch shows as NOT HELD')
        rows += [dict(m, tests=tests) for m in ms]
    return [dict(m, i=i) for i, m in enumerate(rows)], notes, census


def excused_of(sha):
    """{(file, kind, was, line, n): why} from the commit's own tests/guard_excused.json: the edits that change nothing a test could see. One entry excuses ONE row: `line` is the
    row's line, `n` (default 1) which of the rows of that file, kind, text and line. An entry without its reason or its line is refused."""
    r = cc.git('show', f'{sha}:{EXCUSED}')
    if r.returncode: return {}
    try: out = {(e['file'], e['kind'], e['was'], int(e['line']), int(e.get('n', 1))): e['why'].strip() for e in json.loads(r.stdout)}
    except (ValueError, KeyError, TypeError, AttributeError) as e: raise cc.NoVerdict(f'REFUSED: {EXCUSED} of commit {sha[:12]} cannot be read ({type(e).__name__}): a list of {{file, kind, was, line, why}}, `n` if several rows share those. This run launched nothing.')
    bad = [k for k, why in out.items() if len(why) < 20]
    if bad: raise cc.NoVerdict(f'REFUSED: {EXCUSED} excuses {bad[0][0]} ({bad[0][1]}) without saying why in a sentence. This run launched nothing.')
    return out


# ---------- the run record of a commit: everything that decides a launch, fixed by the first run ----------
RECORD = ('commit', 'base', 'files', 'tests', 'rows', 'notes', 'census', 'setup', 'source', 'source_sha256', 'times', 'limit', 'flavor', 'guard_flavor', 'image', 'boot', 'jobs', 'failed')


def record_of(sha):
    return (cc.ROOT / git_out('rev-parse', '--git-common-dir').strip()).resolve() / 'ys_gate_runs' / f'{sha}.json'      # shared by every worktree, as the paid-job records are


def plan_of(sha, o):
    """-> the record of this commit, made now if there is none. Written under another name and then linked into place: never half a file, and of two first runs one wins."""
    source = cc.job_source()      # read BEFORE the check below: what is read here is what is committed
    edited = git_out('status', '--porcelain', '--', *PROGRAM)
    if edited: raise cc.NoVerdict('REFUSED: the gate\'s own program has edits that are not committed, so its jobs would be launched and paid a second time:\n' + edited + 'Commit or put them back, then run this again. This run launched nothing.')
    f = record_of(sha)
    if not f.exists():
        base = base_of(sha); files = diff_files(base, sha)
        tests = [x for x in files if re.fullmatch(r'tests/test_\w+\.py', x)]
        rows, notes, census = plan_rows(sha, base, files, tests)
        plan = dict(commit=sha, base=base, files=files, tests=tests, rows=rows, notes=notes, census=census, setup=cc.ci_plan(sha)[0], source=source,
                    source_sha256=hashlib.sha256(source.encode()).hexdigest(), times=REPEAT, limit=SLOW_S, flavor=o.flavor, guard_flavor=o.guard_flavor, image=cc.CI_IMAGE, boot=cc.BOOT, jobs={}, failed={})
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(plan))
        with contextlib.suppress(FileExistsError): os.link(tmp, f)
        tmp.unlink()
    plan = read_record(sha)
    if plan['source'] != source: print(f"note: the jobs of this commit use the job program of its first run (sha256 {plan['source_sha256'][:12]}), not the one here. To judge it with the one here, delete {f}: every guards and repeat job is then paid again.")
    if (plan['flavor'], plan['guard_flavor']) != (o.flavor, o.guard_flavor): print(f"note: the jobs of this commit keep the machines of its first run ({plan['flavor']}; guard table {plan['guard_flavor']})")
    return plan


def read_record(sha):
    f = record_of(sha)
    try:
        plan = json.loads(f.read_text())
        whole = all(k in plan for k in RECORD) and plan['commit'] == sha and hashlib.sha256(plan['source'].encode()).hexdigest() == plan['source_sha256']
    except (OSError, ValueError, TypeError, AttributeError): whole = False
    if not whole: raise cc.NoVerdict(f'REFUSED: the run record {f} is damaged. Look at the Hugging Face jobs, then delete the file (the next run plans the commit anew and may pay for jobs again). This run launched nothing.')
    return plan


def update(ctx, change):
    """one change of the run record, read and written under the paid-job lock, so two runs never drop each other's jobs or failures"""
    with paidjob.locked():
        plan = read_record(ctx['sha']); change(plan); paidjob.atomic(record_of(ctx['sha']), json.dumps(plan))
    ctx['jobs'], ctx['failed'] = plan['jobs'], plan['failed']


def remember(ctx, letter, found):
    """a red run is a red run: what failed is written into the record, and no later run takes it away"""
    new = {k: v for k, v in found.items() if k not in ctx['failed'].get(letter, {})}
    if new: update(ctx, lambda p: p['failed'].setdefault(letter, {}).update(new))


# ---------- the jobs of one part ----------
def job_of(api, ctx, check, mode, part, key_part, flavor, timeout, expected=None, round_=0):
    """one job as the record keeps it, its key worked out once"""
    price_h, est, _ = cc.cost_of(api, mode, flavor, timeout)
    if expected: est = round(min(expected / 3600 * price_h, timeout / 3600 * price_h), 4)
    return dict(check=check, mode=mode, part=part, key_part=key_part, flavor=flavor, timeout=timeout, price_h=price_h, est=est, round=round_, image=ctx['image'], boot=ctx['boot'],
                key=paidjob.key_of(cc.KIND, ctx['sha'], check, key_part, ctx['image'], ctx['source'], ctx['boot']))


def guard_jobs(api, ctx, rows, round_):
    times = guard_edits.times_of(str(cc.ROOT), ctx['sha'])
    send = [m for m in rows if m['tests'] and m['text'] is not None]
    try: packed = guard_edits.pack(send, times, GUARD_JOBS, thorough=bool(round_)) if send else []
    except ValueError as e: raise cc.NoVerdict(f'{e} No job of this part was launched.')
    word = f'r{round_}-' if round_ else ''; out = []
    for k, j in enumerate(packed):
        part = dict(rows=j['rows'], user='runner', setup=ctx['setup'])
        out.append(job_of(api, ctx, f'guards-{word}{k + 1}of{len(packed)}', 'guards', part, part, ctx['guard_flavor'], j['timeout'], j['seconds'], round_))
    return out


def repeat_jobs(api, ctx, files, round_):
    n = min(MAX_JOBS, len(files)); word = f'r{round_}-' if round_ else ''; out = []
    for k in range(n):
        part = dict(files=files[k::n], times=ctx['times'], limit=ctx['limit'], user='runner', setup=ctx['setup'])
        out.append(job_of(api, ctx, f'repeat-{word}{k + 1}of{n}', 'repeat', part, part, ctx['flavor'], cc.TIMEOUT['repeat'], round_=round_))
    return out


def afford(api, letter, jobs):
    """refused before the first launch when the worst case of these jobs is over what a part may cost"""
    worst = sum(j['timeout'] / 3600 * j['price_h'] for j in jobs)
    if worst > cc.JOB_CAP_USD: raise cc.NoVerdict(f'REFUSED: worst case ${worst:.2f} for {len(jobs)} {jobs[0]["mode"]} jobs is over the ${cc.JOB_CAP_USD:.2f} a part may cost. No job of this part was launched.')


def said(e):
    """an exception as one line of a part that may already have launched jobs: paidjob's and cloud_checks' "Nothing ... launched" is about the one job they refused"""
    return re.sub(r'Nothing was (uploaded or )?launched\.', 'That job was not launched.', str(e)).replace('\n', ' / ')


def launch(api, ctx, letter, jobs):
    """every job of `jobs` not yet launched in this run -> why one is not, or None. Adopted, never launched twice. A refusal is remembered for this run: the next poll does not
    ask again, and it keeps the jobs already launched. A second try that was refused leaves the record, so that no later run pays for it without --again."""
    if letter in ctx['refused']: return ctx['refused'][letter]
    todo = [j for j in jobs if j['check'] not in ctx['recs']]
    if not todo: return None
    afford(api, letter, todo)
    for j in todo:
        try:
            ctx['recs'][j['check']] = cc.launch_job(api, types.SimpleNamespace(flavor=j['flavor'], again=False), ctx['sha'], cc.REPO_VIDEO, j['check'], j['part'], j['key_part'], j['mode'], j['image'],
                                                    ctx['source'], j['price_h'], j['est'], j['timeout'], ctx['branch'], ctx['url'], key=j['key'], boot=j['boot'])
        except (cc.NoVerdict, paidjob.Stop) as e:
            ctx['refused'][letter] = why = f"{j['check']} and any job after it: {said(e)[:600]}"
            drop = {x['check'] for x in todo if x['round'] and x['check'] not in ctx['recs'] and not any(i == f"{ctx['sha'][:12]}:{x['check']}" for r in mine(ctx['sha'], x['check']) if r.get('stage') != 'NEVER_LAUNCHED' for i in r['items'])}
            if drop: update(ctx, lambda p: p['jobs'].__setitem__(letter, [x for x in p['jobs'][letter] if x['check'] not in drop]))
            return why
        except Exception as e: return f"{j['check']} and any job after it: {type(e).__name__}: {str(e)[:160]} (it may exist; run the same command again: a job that exists is adopted)"
    return None


def gather(api, sha, ctx, jobs):
    """-> ({check: result}, [check still running], [why a job gave no result]). Of a job whose setup or program broke, only what had already failed is kept: that stands."""
    results, running, broken = {}, [], []
    for j in jobs:
        check = j['check']
        if check not in ctx['recs']: continue
        done = cc.wait(api, ctx['recs'][check], 0)
        if done is None: running.append(check); continue
        try: res = cc.collect(api, done, check, sha)[0]
        except cc.NoVerdict as e: broken.append(f'{check}: {str(e).splitlines()[0][:200]}'); continue
        if res.get('error'):
            broken.append(f"{check}: {res['error']}")
            res = dict(res, steps=[s for s in res.get('steps') or [] if not s['ok']], rows=[r for r in res.get('rows') or [] if r['end'] in BAD_ROWS])
        results[check] = res
    return results, running, broken


def run_jobs(api, o, ctx, letter, plan, retry):
    """plan() -> the jobs of the first try, made once and recorded. Launch or adopt, collect. With --again, what has no verdict (retry(results) -> what is left, and the jobs for
    it) gets NEW jobs of their own names, added to the record before the launch: an earlier run is never launched again and never replaced."""
    if letter not in ctx['jobs']:
        jobs = plan()
        update(ctx, lambda p: p['jobs'].setdefault(letter, jobs))
    jobs = ctx['jobs'][letter]
    why = launch(api, ctx, letter, jobs)
    results, running, broken = gather(api, ctx['sha'], ctx, jobs)
    if o.again and letter not in ctx['again'] and not running and not why:
        round_ = 1 + max((j['round'] for j in jobs), default=0)
        new = retry(results, round_)
        if new and round_ > AGAIN_MAX: broken.insert(0, f'NO VERDICT after {AGAIN_MAX} more tries: another --again launches nothing. Fix the cause in a new commit.')
        elif new:
            ctx['again'].add(letter); afford(api, letter, new)
            update(ctx, lambda p: p['jobs'][letter].extend(j for j in new if j['check'] not in {x['check'] for x in p['jobs'][letter]}))
            why = launch(api, ctx, letter, new); jobs = ctx['jobs'][letter]
            results, running, broken = gather(api, ctx['sha'], ctx, jobs)
    if why: broken.append(why)
    return jobs, results, running, broken


def mine(sha, prefix):
    return [r for r in paidjob.records(cc.KIND, cc.REPO_VIDEO) if any(i.startswith(f'{sha[:12]}:{prefix}') for i in r['items'])]


def money(sha, prefix):
    """-> (estimate, actual so far, jobs, is a cost still to come) of this commit's jobs whose check name starts with prefix: every run record but one that says no job was made
    (NEVER_LAUNCHED), so what a human abandoned is counted as the ledger counts it"""
    rs = [r for r in mine(sha, prefix) if r.get('stage') != 'NEVER_LAUNCHED']
    return round(sum(r['est'] for r in rs), 4), round(sum(r.get('actual_usd') or 0 for r in rs), 4), len(rs), any(r.get('actual_usd') is None for r in rs)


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


def part(letter, what, state, detail, seconds=None): return dict(part=letter, what=what, state=state, detail=detail, seconds=seconds)


def slowest(results): return max((r.get('seconds') or 0 for r in results.values()), default=None)


def some(items, n): return '; '.join(items[:n]) + (f'; and {len(items) - n} more' if len(items) > n else '')


# ---------- part a: the suite ----------
def suite_once(api, o, ctx, again):
    buf = io.StringIO()
    args = types.SimpleNamespace(commit=ctx['sha'], wait=0, again=again, timeout=0, flavor=ctx['flavor'], shards=0, source=ctx['source'], jobs=ctx['jobs'].get('a'))
    try:
        with contextlib.redirect_stdout(buf): code = cc.suite_in_shards(api, args)
    finally: (ctx['out'] / 'suite.txt').write_text(buf.getvalue())      # also what it said before a refusal part-way
    return code, buf.getvalue()


def part_suite(api, o, ctx):
    if 'a' in ctx['refused']: raise cc.NoVerdict(ctx['refused']['a'])      # refused earlier in this run: not asked again
    if 'a' not in ctx['jobs']:
        jobs = [job_of(api, ctx, j['check'], j['mode'], j['part'], j['key_part'], ctx['flavor'], cc.TIMEOUT['shard']) for j in cc.shard_jobs(ctx['sha'])]
        update(ctx, lambda p: p['jobs'].setdefault('a', jobs))
    try:
        code, text = suite_once(api, o, ctx, False)
        if code == 2 and o.again and 'a' not in ctx['again'] and ('left no result' in text or 'NO VERDICT (setup failed' in text):
            ctx['again'].add('a'); code, text = suite_once(api, o, ctx, True)      # as `cloud_checks.py suite --again`: every shard of the suite is paid again
    except (cc.NoVerdict, paidjob.Stop) as e:
        ctx['refused']['a'] = said(e)[:600]; raise cc.NoVerdict(said(e))
    last = (text.splitlines() or [''])[-1][:200]
    if code == 1: remember(ctx, 'a', {'suite': last})
    red = ctx['failed'].get('a', {}).get('suite')
    if red and code != 3: code, last = 1, red if code == 1 else f'an earlier run of this commit was red, and that stands: {red}'
    f = cc.ROOT / 'WORK/cloud_checks/checks' / ctx['sha'] / 'suite/result.json'
    secs = json.loads(f.read_text()).get('slowest_job_seconds') if code != 3 and f.exists() else None
    return part('a', 'full test suite', STATE[code], last, secs)


# ---------- part b: the guard-removal table ----------
BAD_ROWS = ('STILL GREEN', 'ESCAPE', 'EDIT INVALID')      # a row's failures: once seen they stand
VERDICTS = ('RED',) + BAD_ROWS


def row_results(rows, jobs, results, failed):
    """{i: result} from every job of every try. In one try a row split over several jobs is RED when one of them caught it, STILL GREEN only when all of them ran it to the end
    and none did. A failure of any try stands."""
    out = {}
    for m in rows:
        tries = {}
        for j in jobs:
            if any(x['i'] == m['i'] for x in j['part']['rows']):
                got = next((r for r in (results.get(j['check']) or {}).get('rows') or [] if r['i'] == m['i']), None)
                tries.setdefault(j['round'], []).append(got)
        said_ = []
        for parts in tries.values():
            have = [r for r in parts if r]; pick = lambda *ends: next((r for r in have if r['end'] in ends), None)
            whole = len(have) == len(parts) and all(r['end'] == 'STILL GREEN' for r in have)
            r = pick('ESCAPE', 'EDIT INVALID') or pick('RED') or (have[0] if whole else None) or next((r for r in have if r['end'] != 'STILL GREEN'), None)
            if r: said_.append(r)
        kept = failed.get(str(m['i']))
        r = dict(i=m['i'], end=kept[0], test=kept[1], why=kept[2]) if kept else next((r for r in said_ if r['end'] in BAD_ROWS), None) or next((r for r in said_ if r['end'] == 'RED'), None) or (said_[-1] if said_ else None)
        if r: out[m['i']] = r
    return out


def judge_rows(rows, got, excused):
    """-> (state, [(row, result, why)]): RED holds; STILL GREEN and NOT COVERED fail unless excused; EDIT INVALID (the edit, not a test, broke the program) and ESCAPE fail;
    anything else is no verdict for that row"""
    table, bad, unknown, seen = [], 0, 0, {}
    for m in rows:
        where = (m['file'], m['kind'], m['was'], m['line']); n = seen[where] = seen.get(where, 0) + 1
        if m.get('text', '') is None: r = dict(end='NOT COVERED', why='no edit of this statement keeps the program valid: nothing shows that a test holds it', test='')
        else: r = got.get(m['i']) or (dict(end='STILL GREEN', why='no test file names this module', test='') if not m['tests'] else dict(end='NOT RUN', why='its job gave no result for this row', test=''))
        end, why = r['end'], r['why']
        if end in ('STILL GREEN', 'NOT COVERED'):
            reason = excused.get((*where, n))
            if reason: end, why = 'excused', reason
            else: end, bad, why = 'NOT HELD' if end == 'STILL GREEN' else end, bad + 1, why + (f' (to excuse it: line {m["line"]}, n {n})' if n > 1 else '')
        elif end in ('ESCAPE', 'EDIT INVALID'): bad += 1
        elif end != 'RED': unknown += 1
        table.append((m, end, f"{r['test']}: {why}" if r['test'] else why))
    return 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS', table


def census_line(rows, census):
    total = sum(census[k] for k in ('decision', 'removal', 'not_covered'))
    return (f"{total} changed statements that do something: {census['decision']} with decision rows, {census['removal']} with a removal row, {census['not_covered']} NOT COVERED; "
            f"{census['nothing']} with nothing to take out (docstring, pass, global, try:, a def without decorator or default); {len(rows)} rows")


def write_table(ctx, table, notes, state):
    cell = lambda s: '`' + str(s).replace('|', '\\|').replace('`', "'").replace('\n', ' ')[:110] + '`'
    count = {}
    for _, end, _ in table: count[end] = count.get(end, 0) + 1
    L = [f"# Guard-removal table, commit {ctx['sha']}", '', f"{state}: {len(table)} edits on the lines the diff against {ctx['base'][:12]} adds or changes: " + ', '.join(f'{v} {k}' for k, v in sorted(count.items())), '',
         census_line(ctx['rows'], ctx['census']), '',
         'Made from the diff by pipeline/guard_edits.py. NOT HELD = no test went red with the statement or decision taken out.', '']
    L += [f'- {n}' for n in notes] + ([''] if notes else []) + ['| # | file:line | decision | was | edited to | result | test and why |', '|---|---|---|---|---|---|---|']
    L += [f"| {m['i'] + 1} | {m['file']}:{m['line']} | {m['kind']} | {cell(m['was'])} | {cell(m['text'] if m['text'] else '(removed)' if m['text'] == '' else '-')} | {end} | {str(why).replace('|', '/')[:200]} |" for m, end, why in table]
    f = ctx['out'] / 'guards.md'; f.write_text('\n'.join(L) + '\n'); return f, count


def part_guards(api, o, ctx):
    rows, notes = ctx['rows'], ctx['notes']; what = f'guard-removal table ({len(rows)} edits)'
    got_of = lambda jobs, results: row_results(rows, jobs, results, ctx['failed'].get('b', {}))

    def retry(results, round_):
        got = got_of(ctx['jobs']['b'], results)
        left = [m for m in rows if m['tests'] and m['text'] is not None and (got.get(m['i']) or {}).get('end') not in VERDICTS]
        return guard_jobs(api, ctx, left, round_)
    jobs, results, running, broken = run_jobs(api, o, ctx, 'b', lambda: guard_jobs(api, ctx, rows, 0), retry)
    got = got_of(jobs, results)
    remember(ctx, 'b', {str(i): [r['end'], r['test'], r['why']] for i, r in got.items() if r['end'] in BAD_ROWS and not (running and r['end'] == 'STILL GREEN')})
    if running: return part('b', what, 'RUNNING', '; '.join([f'{len(running)} of {len(jobs)} jobs still running ({some(running, 6)})', *broken[-1:]]))
    state, table = judge_rows(rows, got, ctx['excused'])
    f, count = write_table(ctx, table, notes + broken, state)
    return part('b', what, state, ', '.join(f'{v} {k}' for k, v in sorted(count.items())) + f' in {len(jobs)} jobs; {census_line(rows, ctx["census"])}; table: {f}' + ''.join(f'; {x}' for x in [some(broken + notes, 3)] if x), slowest(results))


# ---------- part d: new and changed tests, ten times ----------
def judge_repeat(f, steps):
    """the runs of one test file -> (verdict, line). A red or stopped run is a failure however few runs there are; ok only when all REPEAT ran and passed. A run cut by the end
    of its job is no run."""
    mine_ = [s for s in steps if s['name'].rpartition(' #')[0] == f and not s.get('cut')]; secs = [s['seconds'] for s in mine_]
    times = f'{len(mine_)} runs, {min(secs):.0f} / {statistics.median(secs):.0f} / {max(secs):.0f} s (fastest / median / slowest)' if mine_ else 'no run'
    red = sum(not s['ok'] for s in mine_)
    end = 'SLOW' if any(s['rc'] is None for s in mine_) else ('FLAKY' if red < len(mine_) else 'FAILS') if red else 'NO VERDICT' if len(mine_) != REPEAT else 'ok'
    return end, f'{end} {f}: {times}' + (f', {red} of {len(mine_)} red' if red else '')


def unrepeated(files):
    """changed test files part d does not run: shell tests, and test_*.py anywhere else under tests/"""
    return [f for f in files if f.startswith('tests/') and (f.endswith('.sh') or (re.search(r'/test_[^/]*\.py$', f) and not re.fullmatch(r'tests/test_\w+\.py', f)))]


def runs_nothing(sha, f):
    """cloud_checks' rule: test_ functions and no `__main__` runner, so running the file runs no test"""
    text = cc.git('show', f'{sha}:{f}').stdout
    return bool(re.search(r'(?m)^def test_\w+\(', text)) and '__main__' not in text


def file_results(tests, jobs, results, failed):
    """[(verdict, line)] per file, each job's runs judged by themselves: a failure in any try stands, else ten green runs in one try"""
    out = []
    for f in tests:
        each = [judge_repeat(f, (results.get(j['check']) or {}).get('steps') or []) for j in jobs if f in j['part']['files']]
        kept = failed.get(f)
        out.append(tuple(kept) if kept else next((e for e in each if e[0] not in ('ok', 'NO VERDICT')), None) or next((e for e in each if e[0] == 'ok'), None) or (each[-1] if each else judge_repeat(f, [])))
    return out


def part_repeat(api, o, ctx):
    tests = ctx['tests']; what = f'{len(tests)} new or changed test files x{REPEAT}'
    skipped = unrepeated(ctx['files']); note = [f'NOT COVERED (changed, not repeated): {", ".join(skipped)}'] if skipped else []
    quiet = [f for f in tests if runs_nothing(ctx['sha'], f)]
    empty = [f'NOTHING RAN {f}: it defines test_ functions and has no `if __name__ == "__main__":` runner' for f in quiet]
    tests = [f for f in tests if f not in quiet]
    if not tests and not empty: return part('d', what, 'PASS', note[0] if note else 'the diff adds or changes no test file')
    ends_of = lambda jobs, results: file_results(tests, jobs, results, ctx['failed'].get('d', {}))

    def retry(results, round_):
        left = [f for f, (e, _) in zip(tests, ends_of(ctx['jobs']['d'], results)) if e == 'NO VERDICT']
        return repeat_jobs(api, ctx, left, round_) if left else []
    jobs, results, running, broken = run_jobs(api, o, ctx, 'd', lambda: repeat_jobs(api, ctx, tests, 0), retry)
    ends = ends_of(jobs, results)
    remember(ctx, 'd', {f: [e, l] for f, (e, l) in zip(tests, ends) if e in ('SLOW', 'FLAKY', 'FAILS')})
    if running: return part('d', what, 'RUNNING', '; '.join([f'{len(running)} of {len(jobs)} jobs still running ({some(running, 6)})', *broken[-1:]]))
    (ctx['out'] / 'repeat.txt').write_text('\n'.join([l for _, l in ends] + empty + note) + '\n')
    bad = [l for e, l in ends if e in ('SLOW', 'FLAKY', 'FAILS')] + empty; unknown = [l for e, l in ends if e == 'NO VERDICT']
    if unknown: unknown += broken
    state = 'FAIL' if bad else 'NO VERDICT' if unknown else 'PASS'
    return part('d', what, state, '; '.join([x for x in [some(bad + unknown, 4)] if x] + note) or f"all {len(tests)} files green {REPEAT} times; times: {ctx['out'] / 'repeat.txt'}", slowest(results))


# name prefix of each part's jobs in the run records, and the part. A version 2 part (c, e, f) is one more function(api, o, ctx) -> part(...) added here.
PARTS = (('a', 'suite-', part_suite), ('b', 'guards-', part_guards), ('d', 'repeat-', part_repeat))


def run_part(letter, prefix, fn, api, o, ctx):
    """one part never hides the others: a refusal or a hub error in it is that part's NO VERDICT. While any job of the part still runs, the part is RUNNING and names it."""
    try: p = fn(api, o, ctx)
    except (cc.NoVerdict, paidjob.Stop) as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', said(e)[:600])
    except Exception as e: p = part(letter, fn.__name__.removeprefix('part_'), 'NO VERDICT', f'{type(e).__name__}: {str(e)[:200]} (run the same command again: a job that exists is adopted)'.replace('\n', ' / ')[:300])
    if p['state'] != 'RUNNING':
        running = live(api, ctx['sha'], prefix)
        if running: p.update(state='RUNNING', detail=f"{p['detail']}; still running: {', '.join(running)}")
    return p


def verdict(parts):
    """-> exit code: still running wins (run it again), then a failure, then a missing verdict"""
    states = [p['state'] for p in parts]
    return 3 if 'RUNNING' in states else 1 if 'FAIL' in states else 2 if set(states) != {'PASS'} else 0


def report(ctx, parts):
    code = verdict(parts); est = act = 0.0
    print(f"CLOUD GATE {STATE[code]}: commit {ctx['sha'][:12]} against {ctx['base'][:12]} ({len(ctx['files'])} files changed)")
    pending = code == 3
    for (_, prefix, _), p in zip(PARTS, parts):
        e, a, n, owed = money(ctx['sha'], prefix); est += e; act += a; pending = pending or owed; p.update(est_usd=e, actual_usd=a, jobs=n)
        t = f"{p['seconds'] / 60:.1f} min" if p['seconds'] else '-'
        print(f"  {p['part']}  {p['state']:<10} {t:>9}  est ${e:.4f}  actual ${a:.4f}  {n:>2} jobs  {p['what']}: {p['detail']}")
    for letter, what in V2: print(f'  {letter}  not built (version 2): {what}')
    print(f"  cost: estimated ${est:.4f}, actual {'so far ' if pending else ''}${act:.4f}; files: {ctx['out']}")
    if code == 2: print(f"  NO VERDICT: once the cause is fixed, python3 pipeline/cloud_gate.py {ctx['sha']} --again launches what has no verdict, and only that (the suite: every shard)")
    if code == 3: print('  STILL RUNNING: run the same command again (without --again); it only polls, nothing is launched twice.')
    (ctx['out'] / 'gate.json').write_text(json.dumps(dict(commit=ctx['sha'], base=ctx['base'], verdict=STATE[code], est_usd=round(est, 4), actual_usd=round(act, 4), parts=parts), indent=1))
    return code


def estimate(api, sha, o):
    """--plan: what the first run of this commit would launch and cost. Launches nothing, writes nothing."""
    base = base_of(sha); files = diff_files(base, sha); tests = [x for x in files if re.fullmatch(r'tests/test_\w+\.py', x)]
    rows, notes, census = plan_rows(sha, base, files, tests)
    ctx = dict(sha=sha, setup=cc.ci_plan(sha)[0], source=cc.job_source(), image=cc.CI_IMAGE, boot=cc.BOOT, flavor=o.flavor, guard_flavor=o.guard_flavor, times=REPEAT, limit=SLOW_S)
    print(f'{census_line(rows, census)}; {sum(1 for m in rows if not m["tests"])} rows with no test')
    total = 0.0
    for what, jobs in (('suite', [job_of(api, ctx, j['check'], j['mode'], j['part'], j['key_part'], o.flavor, cc.TIMEOUT['shard']) for j in cc.shard_jobs(sha)]),
                       ('guards', guard_jobs(api, ctx, rows, 0)), ('repeat', repeat_jobs(api, ctx, [f for f in tests if not runs_nothing(sha, f)], 0))):
        est = sum(j['est'] for j in jobs); total += est
        print(f"{what}: {len(jobs)} jobs, estimate ${est:.4f}, worst case ${sum(j['timeout'] / 3600 * j['price_h'] for j in jobs):.4f} (a part may cost ${cc.JOB_CAP_USD:.2f}), timeouts up to {max([j['timeout'] for j in jobs], default=0)} s")
    print(f'estimate for the run: ${total:.4f}')
    return 0


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('commit'); a.add_argument('--wait', type=int, default=480); a.add_argument('--flavor', default='cpu-upgrade'); a.add_argument('--again', action='store_true')
    a.add_argument('--guard-flavor', default=GUARD_FLAVOR); a.add_argument('--plan', action='store_true')
    o = a.parse_args(argv)
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        sha, branch, url = cc.pushed_commit(o.commit)
        if o.plan: return estimate(api, sha, o)
        plan = plan_of(sha, o)
        out = cc.ROOT / 'WORK/cloud_gate' / sha; out.mkdir(parents=True, exist_ok=True)
        ctx = dict(plan, sha=sha, branch=branch, url=url, excused=excused_of(sha), out=out, recs={}, refused={}, again=set())
        end = time.time() + o.wait
        while True:
            parts = [run_part(letter, prefix, fn, api, o, ctx) for letter, prefix, fn in PARTS]
            if verdict(parts) != 3 or time.time() >= end: break
            time.sleep(min(POLL, max(0.1, end - time.time())))
        return report(ctx, parts)
    except (cc.NoVerdict, paidjob.Stop) as e: print(e); return 2
    except Exception as e:      # never a traceback with exit 1, which means "the commit failed"
        print(f'CLOUD GATE NO VERDICT ({type(e).__name__}: {str(e)[:200]}). Jobs already launched stay launched: run the same command again, they are adopted.'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
