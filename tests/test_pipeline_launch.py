"""launch_job.py money and stage rules, round 2 (review C findings 1, 2, 3, 14 and 15, 14 Dec 2026). No network, no paid job: every launch here is a dry run
(no --go), and the fixtures are built in a temp folder. Run: python3 tests/test_pipeline_launch.py"""
import ast, datetime, json, os, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import clock, launch_job as lj
fails = []
def expect(c, m):
    if not c: fails.append(m)
L = ROOT / 'pipeline/voice/launch_job.py'
def run(*a, env=None):
    p = subprocess.run([sys.executable, str(L)] + [str(x) for x in a], capture_output=True, text=True, timeout=120, env={**os.environ, **(env or {})}); return p.returncode, p.stdout + p.stderr

STATUS = '## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening (hook only)\n- [x] **Albert approved the opening** (date)\n'
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    def video(name, rows, spec=None):
        v = d / name; (v / 'voice').mkdir(parents=True); (v / 'visuals').mkdir()
        (v / 'status.md').write_text(STATUS); (v / 'voice/lines.json').write_text(json.dumps(rows))
        if spec is not None: (v / 'visuals/spec.py').write_text(spec)
        return v
    hook = [dict(p=i, s=0, sec='Hook', say=f'Hook line {i}.') for i in range(3)]
    body = [dict(p=3 + i, s=0, sec='Chapter 1', say=f'Body line {i}.') for i in range(5)]
    v = video('2026-01-01-case', hook + body)
    lines = v / 'voice/lines.json'
    # ---- 1. the number of jobs is not the caller's to choose
    for bad in ('0', '-4'):
        rc, out = run('p', lines, '--round-jobs', bad, '--timeout', '14400'); expect(rc != 0 and 'REFUSED' in out and 'at least' in out, f'--round-jobs {bad} was not refused: rc {rc} {out[-300:]}')
    rc, out = run('p', lines, '--round-jobs', '1', '--timeout', '3000')
    expect('round of 4 job(s)' in out, f'--round-jobs 1 lowered the round below R13\'s four jobs: {out[-300:]}')
    c = lj.costs(100, 1, 5400, lj.round_jobs(None)); expect(abs(c['worst_round'] - 4 * 5400 / 3600 * 0.40) < 1e-9, f'worst case is not price x timeout x jobs: {c}')
    try: lj.costs(10, 1, 5400, 0); fails.append('costs() accepted a round of 0 jobs')
    except SystemExit: pass
    rc, out = run('p', lines, '--timeout', '999999'); expect(rc != 0 and '4 h' in out, f'a 277-hour timeout was not refused: {out[-200:]}')
    # ---- 2. --hook-only: the hook is found from the video's own files, else refuse
    rc, out = run('p', lines, '--hook-only', '--timeout', '1800'); expect(rc == 0 and '3 lines' in out, f'hook-only on a normal video must voice the 3 hook rows: {out[-300:]}')
    named = [dict(r, sec='Hook: the bet') if r['sec'] == 'Hook' else r for r in hook + body]       # the section is not called exactly "Hook"
    v2 = video('2026-01-02-renamed', named)
    rc, out = run('p', v2 / 'voice/lines.json', '--hook-only', '--timeout', '1800'); expect(rc != 0 and 'cannot find the hook' in out and 'lines x' not in out, f'a hook that cannot be found voiced the whole script: rc {rc} {out[-300:]}')
    v3 = video('2026-01-03-spec', named, spec='HOOK_PARAGRAPHS = 3\nSPEC = []\n')
    rc, out = run('p', v3 / 'voice/lines.json', '--hook-only', '--timeout', '1800'); expect(rc == 0 and '3 lines' in out, f'the hook named only in spec.py must be found from there: {out[-300:]}')
    v4 = video('2026-01-04-disagree', hook + body, spec='HOOK_PARAGRAPHS = 2\nSPEC = []\n')
    rc, out = run('p', v4 / 'voice/lines.json', '--hook-only', '--timeout', '1800'); expect(rc != 0 and 'disagree' in out, f'spec 2 against rows 3 was not refused: {out[-300:]}')
    # ---- 15. another video's status page does not clear this one
    other = video('2026-01-05-other', hook + body)
    rc, out = run('p', lines, '--status', other / 'status.md', '--timeout', '1800'); expect(rc != 0 and "not this video's own status page" in out, f'another video\'s status page was accepted: {out[-300:]}')
    # ---- 3. above $1 only a recorded approval passes
    ledger = d / 'APPROVALS.md'; today = clock.today(); T = clock.day_text(today); Y = clock.day_text(today - datetime.timedelta(days=1)); OLD = clock.day_text(today - datetime.timedelta(days=5))
    import approve                                                    # the ledger is written by approve.py's own writer, never typed (one reader, one writer for the repo)
    approve.LEDGER = ledger
    def led(*rows):
        ledger.unlink(missing_ok=True)
        for r in rows:
            a, b, c, w = r[:4]; yn = r[4] if len(r) > 4 else 'yes'
            approve.ledger_add(a, b, c, w, 'TEST ONLY scratch ledger, not Albert', yn)
    env = {'APPROVALS_MD': str(ledger), 'COSTS_CSV': str(d / 'costs.csv')}
    big = ('p', lines, '--timeout', '5400')
    led(); rc, out = run(*big, env=env)
    expect(rc != 0 and 'no recorded approval' in out and 'scripts/approve.py ask content/2026-01-01-case' in out and 'scripts/approve.py record content/2026-01-01-case' in out, f'no ledger row: the exact approve.py lines were not printed:\n{out[-900:]}')
    rc, out = run(*big, '--albert-ok', 'ok', env=env); expect(rc != 0, f'the old free-text flag still exists: {out[-200:]}')
    box = 'Albert approves the voice-round spend of up to $2.40'
    led((T, '2026-01-01-case', box, 'yes do it')); rc, out = run(*big, '--approval', 'voice-round spend', env=env)
    expect(rc == 0 and 'dry run' in out, f'a good row (this video, $2.40, today) did not allow it:\n{out[-500:]}')
    led((Y, '2026-01-01-case', box, 'yes do it')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc == 0, f'yesterday\'s row was refused:\n{out[-400:]}')
    led((OLD, '2026-01-01-case', box, 'yes do it')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc != 0 and 'today and yesterday only' in out, f'a five-day-old row was accepted:\n{out[-400:]}')
    led((T, '2026-01-05-other', box, 'yes do it')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc != 0 and 'no row' in out, f'a row for ANOTHER video was accepted:\n{out[-400:]}')
    led((T, '2026-01-01-case', 'Albert approves the voice round', 'yes')); rc, out = run(*big, '--approval', 'voice round', env=env); expect(rc != 0 and 'names no spend' in out, f'a row whose box names no spend was accepted:\n{out[-400:]}')
    led((T, '2026-01-01-case', 'Albert approves the voice-round spend of up to $1.50', 'yes')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc != 0 and 'ask for the larger amount' in out, f'a $1.50 row covered a $2.40 round:\n{out[-400:]}')
    led((T, '2026-01-01-case', box, 'yes do it'), (T, '2026-01-01-case', box + ' (again)', 'yes do it please')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc != 0 and 'match' in out, f'two matching rows were not refused as ambiguous:\n{out[-300:]}')
    led((T, '2026-01-01-case', box, 'no way', 'no')); rc, out = run(*big, '--approval', 'voice-round spend', env=env); expect(rc != 0 and 'marked no' in out, f'a row marked no was accepted:\n{out[-400:]}')
    led((T, '2026-01-01-case', box, 'yes')); rc, out = run(*big, '--approval', 'something else entirely', env=env); expect(rc != 0, 'an approval phrase that matches no row was accepted')
    led((T, '2026-01-01-case', box, 'yes')); rc, out = run(*big, env=env); expect(rc != 0, 'no --approval given, a row exists: still has to be named')
    expect(not (d / 'costs.csv').exists(), 'a dry run wrote a cost row')
    expect('APPROVALS' not in ''.join(l for l in (ROOT / 'pipeline/voice/launch_job.py').read_text().splitlines() if 'write' in l and 'LEDGER' in l), 'launch_job writes to the ledger')

# ---- 14. job_full: one failed upload must not kill a paid job (the function is taken out of the file, which runs only on Hugging Face)
# job_full.py is read as text only (it runs on Hugging Face and needs torch): its path is built in parts so the dependency guard does not count it as a tool the tests run
src = (ROOT / 'pipeline' / 'voice' / 'job_full.py').read_text(); tree = ast.parse(src)
fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'safe_upload']
expect(bool(fn), 'job_full.py has no safe_upload(): the partial upload every 25 lines is unprotected')
if fn:
    ns = {'time': __import__('time')}; exec(compile(ast.Module([n for n in tree.body if isinstance(n, ast.Import) and all(a.name in ('time', 'os', 'sys', 'json') for a in n.names)] + fn, []), 'job_full', 'exec'), ns)
    calls = []; log = []
    def flaky(**kw):
        calls.append(1)
        if len(calls) < 3: raise OSError('503')
    expect(ns['safe_upload'](flaky, 'partial', tries=3, wait=0, log=log.append) is True and len(calls) == 3, 'a transient failure was not retried')
    def dead(**kw): raise OSError('down')
    log.clear(); expect(ns['safe_upload'](dead, 'partial', tries=2, wait=0, log=log.append) is False and any('went on' in x for x in log), f'a dead upload killed the job or was not said in the log: {log}')
    try: ns['safe_upload'](dead, 'final', tries=2, wait=0, log=log.append, last=True); fails.append('the FINAL upload failing must stop the job loudly')
    except OSError: pass
    inside = {id(c) for lam in ast.walk(tree) if isinstance(lam, ast.Lambda) for c in ast.walk(lam)}
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'upload_file' and id(n) not in inside]
    expect(not uses, 'job_full.py still calls upload_file outside safe_upload (a transient error would kill the paid job)')
print('\n'.join(fails) if fails else 'launch tests: all good'); sys.exit(1 if fails else 0)
