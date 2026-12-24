#!/usr/bin/env python3
"""The pre-review gate (docs/PREREVIEW.md; Albert, 23 Dec 2026: "get it right first time"): a builder runs it before hand-off, the main chat before it starts a review.

  python3 scripts/prereview.py --commit <pushed sha> [--work <that branch's work copy>] [--base origin/main] [--wait S] [--again]
  python3 scripts/prereview.py --report <a reviewer's report file>       its format only

Checks: the work copy is clean and the commit is a pushed branch tip, it is green (GitHub's run or the Hugging Face suite), lint on the changed lines, then on
Hugging Face CPU jobs the checks listed in ops/prereview.yaml and changed-lines mutation.
Exit: 0 ready for review, 1 not ready, 2 could not judge (never "ready"), 3 still running: run the same command again (it picks the job up, never starts another).
It does not replace the fresh reviewer."""
import argparse, hashlib, json, math, pathlib, re, subprocess, sys, tempfile, threading, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('pipeline', 'scripts'): sys.path.insert(0, str(ROOT / _d))
import yaml
import cloud_checks as cc
import paidjob

MAIN = 'origin/main'
ENGINE = 'pipeline/cloudjobs/run_prereview.py'
OWN = ['scripts/prereview.py', ENGINE, 'ops/prereview.yaml']      # the gate itself: a branch that changes these is judged by main's copy too
JUDGES = OWN + ['pipeline/cloud_checks.py', 'pipeline/paidjob.py', 'pipeline/cloudjobs/run_check.py', '.github/workflows/validate.yml', 'scripts/ci_shards.py', 'tests/check_repo.py', 'scripts/repo_ci.sh', '.agent-team.yaml', 'scripts/handoff_check.py']
WORDS = {0: 'ready for review', 1: 'not ready', 2: 'could not judge: not ready', 3: 'still running: run the same command again'}
MIN_REASON = 15
HUB_LIMIT = 90      # seconds a Hugging Face read may take; the library sets no limit of its own on these


def worst_of(codes):
    return next((c for c in (1, 2, 3) if c in codes), 0)


def source_of(gate, path):
    """the text of a gate file: main's copy, or the one on disk here"""
    if gate == MAIN: return cc.git('show', f'{MAIN}:{path}').stdout
    return (ROOT / path).read_text()


def on_main(path): return cc.git('cat-file', '-e', f'{MAIN}:{path}').returncode == 0


def module(name, src, path):
    m = types.ModuleType(name); m.__file__ = str(ROOT / path); exec(compile(src, str(ROOT / path), 'exec'), m.__dict__); return m


def gates():
    """-> the copies of the gate that judge: main's; also this checkout's when it differs; only this checkout's while main has none"""
    if not all(on_main(p) for p in OWN): return ['disk']
    same = all((ROOT / p).read_text() == cc.git('show', f'{MAIN}:{p}').stdout for p in OWN)
    return [MAIN] if same else [MAIN, 'disk']


# ---------- what wastes a review round before any check runs ----------
def net(*a, cwd=None):
    """a git command that goes to origin, with a time limit: a remote that never answers is no verdict, never a wait without end"""
    try: return subprocess.run(['git', *a], cwd=cwd or ROOT, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired: raise cc.NoVerdict(f'git {a[0]} gave no answer in 90 s')


def preflight(work, sha):
    """-> (faults, notes): the commit must be what is pushed, and the work copy that holds it clean (the gate's own cost rows aside)"""
    faults, notes = [], []
    heads = net('ls-remote', '--heads', 'origin')
    if heads.returncode: raise cc.NoVerdict('origin could not be asked: ' + heads.stderr.strip()[-200:])
    if sha not in [l.split('\t')[0] for l in heads.stdout.splitlines()]: faults.append(f'commit {sha[:8]} is not the tip of any pushed branch: review what is pushed now')
    def g(*a):
        try: return subprocess.run(['git', *a], cwd=work, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired: raise cc.NoVerdict(f'git {a[0]} in {work} gave no answer in 60 s')
    head, st = g('rev-parse', 'HEAD'), g('status', '--porcelain', '--untracked-files=all')
    if head.returncode or st.returncode: raise cc.NoVerdict(f'{work} is not a work copy git can read')
    if head.stdout.strip() != sha: notes.append(f'the work copy {work} is not on this commit, so whether its tree is clean was not checked (--work)')
    else:
        dirty = [l for l in st.stdout.splitlines() if l[3:] != 'sessions/costs.csv']
        if dirty: faults.append('uncommitted files: ' + '; '.join(dirty[:4]))
    return faults, notes


def report_format(text):
    """-> faults of a reviewer's report"""
    lines = [l for l in text.split('\n') if l.strip()]
    verdicts = [l for l in text.split('\n') if re.match(r'\W*verdict\b', l, re.I)]
    faults = [] if lines and lines[0].startswith('Area:') else ['the first line must be "Area: <area>"']
    if len(verdicts) != 1 or verdicts[0] not in ('Verdict: PASS', 'Verdict: FAIL'): faults.append(f'exactly one line "Verdict: PASS" or "Verdict: FAIL" (found: {verdicts})')
    return faults


def limited(what, fn, *a, **k):
    """a library call with a time limit: a daemon thread that is left behind when it never answers, and no verdict"""
    box = {}

    def work():
        try: box['value'] = fn(*a, **k)
        except BaseException as e: box['error'] = e
    t = threading.Thread(target=work, daemon=True); t.start(); t.join(HUB_LIMIT)
    if t.is_alive(): raise cc.NoVerdict(f'{what} gave no answer in {HUB_LIMIT} s')
    if 'error' in box: raise box['error']
    return box['value']


# ---------- green on the exact commit ----------
def github_state(sha, url):
    """-> ('green'|'red'|'running'|'missing'|'unknown', words) from the latest validate.yml run of each event on this very commit"""
    repo = re.sub(r'^.*github\.com/|\.git$', '', url)
    try:
        r = subprocess.run(['gh', 'api', f'repos/{repo}/actions/runs?head_sha={sha}&per_page=100'], capture_output=True, text=True, timeout=90)
        if r.returncode: return 'unknown', 'GitHub could not be asked: ' + r.stderr.strip()[-120:]
        d = json.loads(r.stdout); runs = d['workflow_runs']
        if d['total_count'] > len(runs): return 'unknown', f"GitHub lists {d['total_count']} runs and gave {len(runs)}"
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError) as e: return 'unknown', f'GitHub could not be asked ({type(e).__name__})'
    last = {}
    for x in sorted(runs, key=lambda x: x['run_number']):
        if x.get('path', '').endswith('validate.yml') and x.get('conclusion') not in ('cancelled', 'skipped'): last[x['event']] = x
    say = lambda x: f"GitHub run {x['id']} ({x['event']}): {x.get('conclusion') or x['status']}"
    for state, test in (('red', lambda x: x['status'] == 'completed' and x['conclusion'] != 'success'), ('running', lambda x: x['status'] != 'completed'), ('green', lambda x: True)):
        hit = [x for x in last.values() if test(x)]
        if hit: return state, say(hit[0])
    return 'missing', 'no GitHub run'


def hub_state(api, sha):
    """the same, from the results the Hugging Face suite uploaded for this commit (pipeline/cloud_checks.py suite)"""
    try:
        try: names = limited('the Hugging Face listing', lambda: [pathlib.PurePosixPath(e.path).name for e in api.list_repo_tree(cc.DATASET, path_in_repo=f'checks/{sha}', repo_type='dataset')])
        except Exception as e:
            if not cc._missing(e): raise
            names = []
        groups = {}
        from huggingface_hub import hf_hub_download
        with tempfile.TemporaryDirectory() as t:
            for name in names:
                m = re.fullmatch(r'suite(?:-\d+of(\d+))?', name)
                if not m: continue
                try: f = limited('a Hugging Face download', hf_hub_download, cc.DATASET, f'checks/{sha}/{name}/result.json', repo_type='dataset', local_dir=t)
                except Exception as e:
                    if not cc._missing(e): raise
                    continue
                groups.setdefault(int(m[1] or 0), {})[name] = json.loads(pathlib.Path(f).read_text())
        for n, res in groups.items():
            if any(not r['ok'] and not r.get('error') for r in res.values()): return 'red', 'Hugging Face suite: FAILED'
        for n, res in groups.items():
            if all(r['ok'] for r in res.values()) and (not n or (len(res) == n and not cc.merge(cc.files_at(sha), res, n))): return 'green', f'Hugging Face suite: passed ({len(res)} jobs)'
        running = [r for r in paidjob.records(cc.KIND) if r['state'] == 'open' and r['stage'] not in paidjob.TERMINAL and any(i.startswith(f'{sha[:12]}:suite') for i in r['items'])]
        return ('running', 'Hugging Face suite: running') if running else ('missing', 'no complete Hugging Face suite')
    except Exception as e: return 'unknown', f'the Hugging Face results could not be read ({type(e).__name__}: {str(e)[:100]})'


def tree_state(work, sha):
    """as /home/claude/reviewable.sh: a whole suite that passed, in this work copy, on a commit holding exactly this tree (a commit of records after it changes the tree)"""
    tree = lambda c: cc.git('rev-parse', '-q', '--verify', f'{c}^{{tree}}').stdout.strip()
    for f in sorted(pathlib.Path(work).glob('WORK/cloud_checks/checks/*/suite/result.json')):
        try: r = json.loads(f.read_text())
        except (OSError, ValueError): continue      # a damaged result proves nothing
        c = f.parts[-3]
        if tree(c) == tree(sha) and r.get('ok') is True and not r.get('faults') and r.get('check') == 'suite': return 'green', f'Hugging Face suite PASS on {c[:8]} (same tree)'
    return 'missing', 'no suite result for this tree here'


def green(api, sha, url, work):
    seen = [github_state(sha, url), hub_state(api, sha), tree_state(work, sha)]
    states = [s for s, _ in seen]
    state = next(s for s in ('red', 'unknown', 'green', 'running', 'missing') if s in states)
    return state, '; '.join(w for _, w in seen)


# ---------- the branch's own test mapping and accepted findings ----------
def overrides(sha, base):
    """ops/prereview/*.yaml as the commit holds them -> (tests map, {id: reason}, faults). Committed, so the reviewer sees every acceptance in the diff."""
    tests, accept, faults = {}, {}, []
    r = cc.git('diff', '--name-only', '--diff-filter=AM', base, sha, '--', 'ops/prereview/')
    if r.returncode: raise cc.NoVerdict('git diff failed: ' + r.stderr.strip()[-200:])
    for path in r.stdout.split():
        try:
            d = yaml.safe_load(cc.git('show', f'{sha}:{path}').stdout) or {}
            for src, ts in (d.get('tests') or {}).items(): tests.setdefault(src, []).extend(ts)
            for a in d.get('accept') or []:
                why = str(a.get('reason') or '').strip()
                if len(re.sub(r'\s', '', why)) < MIN_REASON: faults.append(f"{path}: {a.get('id')} is accepted with no real reason (write why, at least {MIN_REASON} letters)")
                else: accept[str(a['id'])] = why
        except (yaml.YAMLError, AttributeError, TypeError, KeyError) as e: faults.append(f'{path} cannot be read ({type(e).__name__}): tests: {{file: [tests]}}, accept: [{{id, reason}}]')
    return tests, accept, faults


# ---------- the jobs ----------
def run_jobs(api, o, engine, gate, sha, branch, url, spec, n, cfg):
    """launch (or adopt) n jobs and bring their results back -> list of results, or None while one still runs"""
    m = cfg['mutation']; price_h, est, worst = cc.cost_of(api, 'tests', cfg['flavor'], m['timeout_s'])
    if worst * n > cfg['cap_usd']: raise cc.NoVerdict(f"REFUSED: worst case ${worst * n:.3f} is over the ${cfg['cap_usd']:.2f} a gate run may cost. Nothing was launched.")
    print(f'money ({gate}): {n} job(s) on {cfg["flavor"]}, estimate ${est * n:.4f}, worst case ${worst * n:.4f}')
    source = f"import sys, types\nRC = types.ModuleType('run_check'); exec(compile({source_of(gate, 'pipeline/cloudjobs/run_check.py')!r}, 'run_check.py', 'exec'), RC.__dict__)\n" + source_of(gate, ENGINE)
    opts = argparse.Namespace(flavor=cfg['flavor'], again=o.again)
    jobs = []
    for i in range(n):
        check = f"prereview-{'main' if gate == MAIN else 'own'}-{hashlib.sha256(source.encode()).hexdigest()[:6]}-{i + 1}of{n}"      # a changed gate never clashes with its earlier run
        part = dict(spec, part=[i, n])
        jobs.append((cc.launch_job(api, opts, sha, cc.REPO_VIDEO, check, part, part, 'tests', cc.CI_IMAGE, source, price_h, est, m['timeout_s'], branch, url), check))
    done = [(cc.wait(api, rec, o.wait), check) for rec, check in jobs]
    if any(d is None for d, _ in done): return None
    out = []
    for d, check in done:
        lines = limited('the job log', lambda: [str(l) for l in api.fetch_job_logs(job_id=d['job_id'])])
        res = engine.unpack_result(lines)
        ok = bool(res) and not res.get('error') and 'prereview' in res and res.get('tag') == d['tag']
        if d['state'] == 'open': paidjob.done(d, ok, '' if ok else 'no result in the job log')
        if not ok: raise cc.NoVerdict(f"job {d['job_id']} ({d['stage']}) gave no result: {(res or {}).get('error') or ' | '.join(lines[-3:])[-300:]}. Fix the cause, then add --again.")
        print(f"job {d['job_id']}: {res['seconds']:.0f} s, ${(paidjob.find(tag=d['tag']) or d).get('actual_usd') or 0:.4f}")
        out.append(res['prereview'])
    return out


# ---------- one gate copy ----------
def judge(api, o, gate):
    """-> (exit code, report) as `gate` (main's copy or this checkout's) sees the commit"""
    engine = module('run_prereview', source_of(gate, ENGINE), ENGINE); cfg = yaml.safe_load(source_of(gate, 'ops/prereview.yaml'))
    sha, branch, url = cc.pushed_commit(o.commit)
    r = cc.git('merge-base', o.base, sha)
    if r.returncode: raise cc.NoVerdict(f'no common commit with {o.base}: {r.stderr.strip()[-200:]}')
    base = r.stdout.strip()
    changed = engine.changed_lines(ROOT, base, sha)
    if not changed: raise cc.NoVerdict(f'commit {sha[:12]} changes nothing against {o.base}: nothing to judge')
    tests_map, accept, faults = overrides(sha, base)
    early, early_notes = preflight(o.work, sha); faults += early
    state, words = green(api, sha, url, o.work)
    found, listed, unjudged, notes = [], [], [], early_notes
    text = lambda p: cc.git('show', f'{sha}:{p}').stdout
    lines_changed = sum(len(v) for p, v in changed.items() if not p.startswith('tests/') and (p.endswith('.py') or p.endswith('.sh')))
    weak = sorted(set(JUDGES) & set(changed))
    if weak: notes.append('READ THESE, REVIEWER: the branch changes files it is judged by: ' + ', '.join(weak))
    for p in sorted(changed):
        if p.startswith('tests/'): listed += engine.lint_tags(p, text(p), changed[p], cfg)
        elif engine.is_python(p):
            try: found += engine.lint_python(p, text(p), changed[p], cfg)
            except SyntaxError as e: found.append(engine.finding('syntax', p, e.lineno or 1, '', 'does not compile'))
        elif engine.is_shell(p, text(p)): found += engine.lint_shell(p, text(p), changed[p], cfg)
    todo, untested = engine.collect_mutants(ROOT, base, sha, cfg, tests_map)
    found += [engine.finding('no-test', p, 1, '', 'no test file names this file: nothing checks its changed lines') for p in untested]
    m = cfg['mutation']; killed = ran = 0; running = False; slow = set()
    if len(todo) > m['max_mutants']: unjudged.append(f"{len(todo)} mutants, over the {m['max_mutants']} one run judges: split the branch")
    else:      # always: the record checks and the shell lint need a checkout of the commit
        flat = {**{k: v for k, v in cfg.items() if k != 'mutation'}, **m}
        setup = cc.ci_plan(sha)[0]
        n = max(1, min(m['max_jobs'], math.ceil(len(todo) / m['per_job'])))
        out = run_jobs(api, o, engine, gate, sha, branch, url, dict(user='runner', setup=setup, base=base, cfg=flat, tests_map=tests_map), n, cfg)
        if out is None: running = True
        else:
            for x in out:
                for f in x['survivors']: (found if f['what'] in m['block'] else listed).append(f)
                found += x['blocking']; listed += x['listed']; killed += x['killed']; ran += x['run']
                unjudged += [u for u in (f"tests fail without any mutant: {t}" for t in x['baseline_failed']) if u not in unjudged]
                found += [dict(f, what='not run (no fast enough, passing test, or out of time): ' + f['what'], check='not-run') for f in x['not_run']]
                slow |= set(x['slow'])
            if slow: notes.append('test files too slow to run per mutant: ' + ', '.join(sorted(slow)))
            covered = sum(x['run'] + len(x['not_run']) for x in out)
            if covered != len(todo) or any(x['total'] != len(todo) for x in out): unjudged.append(f"the jobs answered for {covered} mutants of {len(todo)}: not all were judged")
    ok = [dict(f, reason=accept[f['id']]) for f in found if f['id'] in accept]
    found, listed = ([f for f in g if f['id'] not in accept] for g in (found, listed))
    stale = sorted(set(accept) - {f['id'] for f in ok})
    if stale and not running: notes.append('accepted ids that match nothing now (remove them): ' + ', '.join(stale))
    bad = faults or [f for f in found if f['check'] != 'not-run'] or state in ('red', 'missing')
    # a job still out: there is no verdict yet, whatever is already known (the hits so far are printed)
    code = 3 if running else 1 if bad else 2 if unjudged or found or state == 'unknown' else 3 if state == 'running' else 0
    return code, dict(commit=sha, base=base, branch=branch, gate=gate, exit=code, verdict=WORDS[code], green=state, green_detail=words, findings=found, listed=listed, accepted=ok, faults=faults, unjudged=unjudged,
                      notes=notes, running=running, mutants=len(todo), killed=killed, run=ran, changed_code_lines=lines_changed)


def why(rep):
    """the exact reasons, for the last line"""
    out = [*rep['faults'], *(['GitHub / Hugging Face: ' + rep['green']] if rep['green'] != 'green' else []), *rep['unjudged']]
    if rep['findings']: out.append(f"{len(rep['findings'])} finding(s) to fix or accept")
    return '; '.join(out)[:300]


def show(rep, cfg_show=7):
    sha = rep['commit']
    print(f"\nPRE-REVIEW GATE  commit {sha[:12]}  base {rep['base'][:12]}  gate code: {'main' if rep['gate'] == MAIN else 'this checkout'}")
    print(f"  green on this commit   {rep['green'].upper():8} {rep['green_detail']}")
    if rep['running']: print(f"  job checks             STILL RUNNING on Hugging Face ({rep['mutants']} mutants): no verdict yet")
    else: print(f"  mutation               {rep['run']} of {rep['mutants']} mutants run, {rep['killed']} caught")
    for title, rows in (('MUST FIX OR ACCEPT', rep['findings']), ('LISTED for the reviewer (does not block)', rep['listed'])):
        count = {}
        for f in rows: count[f['check']] = count.get(f['check'], 0) + 1
        print(f"  {title}: {len(rows)} {count if count else ''}")
        per = {}
        for f in rows:
            k = (f['file'], f['check']); per[k] = per.get(k, 0) + 1
            if per[k] <= (cfg_show if rows is rep['findings'] else 3): print(f"  [{f['id']}] {f['file']}:{f['line']} {f['check']}: {f['what']}\n      {f['code']}")
    for f in rep['accepted']: print(f"  accepted [{f['id']}] {f['file']}:{f['line']} {f['check']}: {f['reason']}")
    for x in rep['faults'] + rep['unjudged'] + rep['notes']: print('  ' + x)
    if rep['green'] in ('missing', 'red'): print(f'  fix: push, then  python3 pipeline/cloud_checks.py suite --commit {sha}  (or wait for the green GitHub run)')
    if rep['findings']: print('  fix: write the test (or the code) for each line above. To accept one, with the reason the reviewer reads, commit in ops/prereview/<branch>.yaml:\n    accept:\n    - {id: <id>, reason: "why this is right"}')


def save(rep):
    r = cc.git('rev-parse', '--git-common-dir')
    d = (ROOT / r.stdout.strip() if r.returncode == 0 else ROOT / 'WORK') / 'ys_prereview'; d.mkdir(parents=True, exist_ok=True)
    f = d / f"{rep['commit']}{'' if rep['gate'] == MAIN else '-own'}.json"; paidjob.atomic(f, json.dumps(rep, indent=1))
    print(f'  for the reviewer brief: {f}')


def main(argv, api=None, only=None):
    """only: judge as this one copy (how main's copy of this file is run from a branch that changes it)"""
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--commit', default='HEAD'); a.add_argument('--work', default=str(ROOT)); a.add_argument('--report'); a.add_argument('--base', default=MAIN); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true')
    o = a.parse_args(argv)
    if o.report:
        try: faults = report_format(pathlib.Path(o.report).read_text())
        except (OSError, UnicodeDecodeError) as e: print(f'could not judge: not ready ({e})'); return 2
        print('\n'.join(faults) or 'report format: ok'); return 1 if faults else 0
    codes, reasons = [], []
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        r = net('fetch', '-q', '--no-tags', 'origin', '+refs/heads/main:refs/remotes/origin/main')
        if r.returncode: raise cc.NoVerdict('origin/main could not be fetched, so main\'s copy of the gate is not known: ' + r.stderr.strip()[-200:])
        copies = [only] if only else gates()
        if copies == ['disk'] and not only: print('NOTE: main has no pre-review gate yet, so this commit is judged by this checkout\'s own copy: the reviewer must read the gate itself')
        if len(copies) > 1: print("NOTE: this checkout's gate differs from main's: main's copy judges, and this one runs as well; both must be satisfied")
        for gate in copies:
            mine = 'scripts/prereview.py'
            if gate == MAIN and not only and source_of(MAIN, mine) != (ROOT / mine).read_text():
                codes.append(module('prereview_main', source_of(MAIN, mine), mine).main(argv, api, only=MAIN)); continue
            code, rep = judge(api, o, gate); show(rep); save(rep); codes.append(code); reasons.append(why(rep) if code in (1, 2) else '')
    except cc.NoVerdict as e: print(e); codes.append(2)
    except paidjob.Stop as e: print(e); codes.append(2)
    except Exception as e: print(f'the gate broke ({type(e).__name__}: {str(e)[:300]}). Run the same command again: a job that exists is picked up, not relaunched.'); codes.append(2)
    code = worst_of(codes)
    if not only: print(WORDS[code] + ''.join(f': {w}' for w in dict.fromkeys(reasons) if w))
    return code


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
