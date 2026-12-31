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
        rc, out = run('p', lines, '--hook-only', '--round-jobs', bad, '--timeout', '14400'); expect(rc != 0 and 'REFUSED' in out and 'at least' in out, f'--round-jobs {bad} was not refused: rc {rc} {out[-300:]}')
    rc, out = run('p', lines, '--hook-only', '--round-jobs', '1', '--timeout', '3000')
    expect('round of 4 job(s)' in out, f'--round-jobs 1 lowered the round below R13\'s four jobs: {out[-300:]}')
    c = lj.costs(100, 1, 5400, lj.round_jobs(None)); expect(abs(c['worst_round'] - 4 * 5400 / 3600 * 0.40) < 1e-9, f'worst case is not price x timeout x jobs: {c}')
    try: lj.costs(10, 1, 5400, 0); fails.append('costs() accepted a round of 0 jobs')
    except SystemExit: pass
    rc, out = run('p', lines, '--hook-only', '--timeout', '999999'); expect(rc != 0 and '4 h' in out, f'a 277-hour timeout was not refused: {out[-200:]}')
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
    # ---- 19 Dec 2026 (Albert, 05:02 ET: "Update the limit to $3 going forward"): the limit is ops/engine.json run_limit_usd, $3 in this repo
    import spend_guard
    expect(abs(spend_guard.LIMIT - 3) < 1e-9 and json.load(open(ROOT / 'ops/engine.json')).get('run_limit_usd') == 3, f'the per-run limit is not $3 from ops/engine.json: {spend_guard.LIMIT}')
    expect(lj.check_money(lj.costs(139, 1, 5400, 4), '', 5400, 'zz-no-such-video', rows=[], spent=(0.0, 0.0, 5.0, 40.0)) is None, 'a $2.40 round must go ahead without asking under the $3 limit')
    expect('REFUSED' in (lj.check_money(lj.costs(139, 1, 7200, 4), '', 7200, 'zz-no-such-video', rows=[], spent=(0.0, 0.0, 5.0, 40.0)) or ''), 'a $3.20 round must still need a recorded approval')
    # ---- 3. above the limit (here $1, the scratch repo's) only a RECORDED approval passes, and it must hold up under approve.py's own check (G14); budgets cap many small launches (G15)
    # Everything here runs in a SCRATCH COPY of the repo (its own memory/APPROVALS.md, sessions/costs.csv and ops/engine.json): no environment variable or flag can swap a ledger.
    import shutil
    S = d / 'repo'
    for rel in ('scripts/approve.py', 'scripts/engine.py', 'scripts/clock.py', 'pipeline/spend_guard.py', 'pipeline/paidjob.py', 'pipeline/qa/spend.py', 'pipeline/qa/first_chapter.py'): (S / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / rel, S / rel)
    shutil.copytree(ROOT / 'pipeline/voice', S / 'pipeline/voice', ignore=shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', '*.json'))
    (S / 'ops').mkdir(); (S / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=1, video_budget_usd=5, month_budget_usd=40, max_fix_rounds=3)))   # the mechanism at a $1 limit (the real one is $3 from 19 Dec 2026: below)
    (S / 'sessions').mkdir(); (S / 'memory').mkdir(); LED = S / 'memory/APPROVALS.md'; COST = S / 'sessions/costs.csv'; COST.write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')      # a work copy always has the ledger (tracked); the guard refuses without it
    today = clock.today(); T = clock.day_text(today); Y = clock.day_text(today - datetime.timedelta(days=1)); OLD = clock.day_text(today - datetime.timedelta(days=5))
    SPEND = ('\n## 12. Spend (fixture)\n- [ ] **Albert approves the voice-round spend of up to $2.40** (box A)\n- [ ] **Albert approves the voice-round spend of up to $2.40** again (box AA)\n'
             '- [ ] **Albert approves the voice round** (box N)\n- [ ] **Albert approves the voice-round spend of up to $1.50** (box S)\n'
             '- [ ] **Albert approves spend on this run and this video, up to $6** (box V)\n')
    def svideo(name):
        v = S / 'content' / name; (v / 'voice').mkdir(parents=True); (v / 'status.md').write_text(STATUS + SPEND); (v / 'voice/lines.json').write_text(json.dumps(hook + body)); return v
    sv, so = svideo('2026-01-01-case'), svideo('2026-01-05-other')
    st0 = (sv / 'status.md').read_text()
    def srun(*a, env=None):
        p = subprocess.run([sys.executable, str(S / 'pipeline/voice/launch_job.py')] + [str(x) for x in a], capture_output=True, text=True, timeout=120, cwd=S, env={**os.environ, **(env or {})}); return p.returncode, p.stdout + p.stderr
    def sap(*a): return subprocess.run([sys.executable, str(S / 'scripts/approve.py'), *a], capture_output=True, text=True, timeout=60, cwd=S)
    def reset():
        for v in (sv, so): (v / 'status.md').write_text(st0)
        LED.unlink(missing_ok=True); COST.write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
        rec(T, 'approved the opening', words='TEST ONLY not Albert: the opening is good')      # a body voice needs his recorded word on that box (P134)
    def rec(date, box, words='TEST ONLY not Albert: yes do it', video='2026-01-01-case', no=False):
        r = sap('record', f'content/{video}', '--box', box, '--words', words, '--source', 'TEST ONLY scratch fixture, not Albert', '--date', date, *(['--no'] if no else []))
        expect(r.returncode == 0, 'fixture record failed: ' + r.stderr[-200:])
    def costrow(what, usd, day=None):
        new = not COST.exists()
        with open(COST, 'a') as f:
            if new: f.write('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
            f.write(f'{(day or datetime.datetime.now(datetime.timezone.utc).date()).isoformat()}T10:00:00Z,x,youtube-studio,huggingface,{what},{usd},,fixture\n')
    big = ('p', sv / 'voice/lines.json', '--timeout', '5400'); ap = ('--approval', 'voice-round spend')
    reset(); rc, out = srun(*big)
    expect(rc != 0 and 'no recorded approval' in out and 'scripts/approve.py ask content/2026-01-01-case' in out and 'scripts/approve.py record content/2026-01-01-case' in out and '--source' in out, f'no ledger row: the exact approve.py lines were not printed:\n{out[-900:]}')
    expect('logged for this video' in out and 'logged this month' in out and "this launch's worst case" in out, f'the three numbers were not printed:\n{out[-600:]}')
    rc, out = srun(*big, '--albert-ok', 'ok'); expect(rc != 0, f'the old free-text flag still exists: {out[-200:]}')
    reset(); rec(T, '(box A)'); rc, out = srun(*big, *ap)
    expect(rc == 0 and 'dry run' in out, f'a good row (this video, $2.40, today) did not allow it:\n{out[-500:]}')
    reset(); rec(Y, '(box A)'); rc, out = srun(*big, *ap); expect(rc == 0, f'yesterday\'s row was refused:\n{out[-400:]}')
    # 17 Dec 2026 (audit of video 2): --go runs contract_check.py --stage voice first and refuses on a FAIL; a dry run prints it. The fixture has no script.md, so the contract check fails.
    # No network can be reached from here: a fake token and offline mode, so a launch that slipped past the refusal could not start a job.
    safe = {'HF_TOKEN': 'invalid-test-token', 'HF_HUB_OFFLINE': '1', 'HF_HOME': str(d / 'nohf'), 'HOME': str(d / 'nohome')}
    reset(); rec(T, '(box A)'); rc, out = srun(*big, *ap, '--go', env=safe)
    expect(rc != 0 and 'CONTRACT' in out and 'REFUSED' in out and 'nothing was uploaded' in out, f'--go was not refused on a failing contract check:\n{out[-500:]}')
    reset(); rec(T, '(box A)'); rc, out = srun(*big, *ap, env=safe)
    expect(rc == 0 and 'CONTRACT (contract_check.py --stage voice)' in out and 'dry run' in out and 'REFUSED' in out, f'the dry run did not print the contract result and say --go would be refused:\n{out[-500:]}')
    reset(); rec(OLD, '(box A)'); rc, out = srun(*big, *ap); expect(rc != 0 and 'today and yesterday only' in out, f'a five-day-old row was accepted:\n{out[-400:]}')
    reset(); rec(T, '(box A)', video='2026-01-05-other'); rc, out = srun(*big, *ap); expect(rc != 0 and 'no row' in out, f'a row for ANOTHER video was accepted:\n{out[-400:]}')
    reset(); rec(T, '(box N)'); rc, out = srun(*big, '--approval', 'voice round'); expect(rc != 0 and 'names no spend' in out, f'a row whose box names no spend was accepted:\n{out[-400:]}')
    reset(); rec(T, '(box S)'); rc, out = srun(*big, *ap); expect(rc != 0 and 'ask for the larger amount' in out, f'a $1.50 row covered a $2.40 round:\n{out[-300:]}')
    reset(); rec(T, '(box A)'); rec(T, '(box AA)', words='TEST ONLY not Albert: yes again'); rc, out = srun(*big, *ap); expect(rc != 0 and 'match' in out, f'two matching rows were not refused as ambiguous:\n{out[-300:]}')
    reset(); rec(T, '(box A)', words='TEST ONLY not Albert: no way', no=True); rc, out = srun(*big, *ap); expect(rc != 0 and 'marked no' in out, f'a row marked no was accepted:\n{out[-400:]}')
    reset(); rec(T, '(box A)'); rc, out = srun(*big, '--approval', 'something else entirely'); expect(rc != 0, 'an approval phrase that matches no row was accepted')
    rc, out = srun(*big); expect(rc != 0, 'no --approval given, a row exists: still has to be named')
    # G14: a row typed into the ledger alone (no words on the status page) is refused, with the line that says to use approve.py record
    reset()
    LED.write_text(LED.read_text() + f'| {T} | 2026-01-01-case | Albert approves the voice-round spend of up to $9.00 | "TEST ONLY not Albert: typed" | yes | typed by hand |\n')
    rc, out = srun(*big, *ap); expect(rc != 0 and 'typed into the ledger alone' in out and 'approve.py record' in out, f'G14: a hand-typed ledger row authorised spend:\n{out[-500:]}')
    # G14: no environment variable swaps the ledger (APPROVALS_MD is gone); the scratch ledger above is the only one read
    good = d / 'other_ledger.md'; good.write_text(LED.read_text())
    reset(); rc, out = srun(*big, *ap, env={'APPROVALS_MD': str(good), 'COSTS_CSV': str(d / 'elsewhere.csv')}); expect(rc != 0, f'G14: an environment variable swapped the ledger or the costs file:\n{out[-300:]}')
    src = (ROOT / 'pipeline/voice/launch_job.py').read_text() + (ROOT / 'pipeline/spend_guard.py').read_text() + (ROOT / 'pipeline/hf_wan_launch.py').read_text()
    expect('APPROVALS_MD' not in src.replace("'APPROVALS_MD'", '') and "environ.get('COSTS_CSV'" not in src and 'os.environ' not in (ROOT / 'pipeline/spend_guard.py').read_text(), 'G14: an environment override of the ledger or costs file is still in the code')
    # G15: many launches under $1 are not unlimited: the worst case is added to what is already logged for the video and for the month
    small = ('p', sv / 'voice/lines.json', '--timeout', '1500')       # worst case 4 jobs x 1500 s x $0.40/h = $0.67
    reset(); rc, out = srun(*small); expect(rc == 0 and 'dry run' in out and 'logged for this video $0.00' in out, f'G15: a small launch with nothing logged should pass and print the numbers:\n{out[-400:]}')
    reset(); costrow('voice job 2026-01-01-case job 1', '4.80'); rc, out = srun(*small); expect(rc != 0 and '$4.80 already logged for this video' in out and 'video budget' in out and 'logged for this video $4.80' in out, f'G15: $4.80 logged + $0.67 passed the $5 video budget:\n{out[-500:]}')
    reset(); costrow('voice job 2026-01-05-other job 1', '39.60'); rc, out = srun(*small); expect(rc != 0 and 'month budget' in out and 'logged this month $39.60' in out, f'G15: $39.60 logged this month + $0.67 passed the $40 month budget:\n{out[-500:]}')
    reset(); costrow('voice job 2026-01-01-case job 1', '4.80'); rec(T, '(box A)'); rc, out = srun(*small, *ap); expect(rc != 0 and 'does not lift the video cap' in out, f'P132: a run yes lifted the video budget:\n{out[-400:]}')
    reset(); costrow('voice job 2026-01-01-case job 1', '4.80'); rec(T, '(box V)'); rc, out = srun(*small, '--approval', 'this run and this video'); expect(rc == 0, f'G15: a recorded approval covering the worst case should allow the launch past the video budget:\n{out[-400:]}')
    reset(); costrow('voice job 2026-01-01-case old', '4.80', today - datetime.timedelta(days=45)); rc, out = srun(*small); expect(rc != 0 and 'video budget' in out, 'G15: the video budget counts every logged row of the video, whatever its month')
    reset()
    # G16: hf_wan_launch.py (an a100 job) has the same guard through the same function; this test never starts a job (no --go, and it stops at the refusal)
    shutil.copy(ROOT / 'pipeline/hf_wan_launch.py', S / 'pipeline/hf_wan_launch.py')
    def wan(*a): p = subprocess.run([sys.executable, str(S / 'pipeline/hf_wan_launch.py'), *a], capture_output=True, text=True, timeout=60, cwd=S); return p.returncode, p.stdout + p.stderr
    rc, out = wan(); expect(rc != 0 and 'timeout' in out.lower() and 'job ' not in out.replace('a job needs', ''), f'G16: no timeout given must be refused:\n{out[-300:]}')
    rc, out = wan('--timeout', '2700'); expect(rc != 0 and '$1.88' in out and 'recorded approval' in out and 'no recorded approval' in out, f'G16: an a100 job of $1.88 worst case needs a recorded approval:\n{out[-400:]}')
    expect(rc != 0 and 'dry run' not in out, 'G16: refused run must not reach the start')
    rc, out = wan('--timeout', '600'); expect(rc == 0 and 'dry run' in out and '$0.42' in out, f'G16: a $0.42 job passes the guard and, with no --go, starts nothing:\n{out[-300:]}')
    sys.path.insert(0, str(ROOT / 'pipeline')); import spend_guard
    expect(abs(spend_guard.worst_case('a100-large', 3600) - 2.5) < 1e-9, 'G16: a100-large is not priced at $2.50 an hour')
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
# ---- 15. the engine comes from PyPI and the maker's weights unless the job is told to use our copy (launch_job.py --from-copy)
es = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'engine_source']
expect(bool(es), 'job_full.py has no engine_source()')
if es:
    ns = {'sys': sys}; exec(compile(ast.Module(es, []), 'job_full', 'exec'), ns)
    ver, repo, rev, cmds = ns['engine_source']({}); said = ' '.join(x for c in cmds for x in c)
    expect(repo == 'ResembleAI/chatterbox' and rev.startswith('5bb1f6ee58e5') and len(cmds) == 1 and 'chatterbox-tts==0.1.7' in said and 'copy' not in said, f'the default must stay PyPI and the pinned weights: {repo} {rev} {cmds}')
    ver, repo, rev, cmds = ns['engine_source']({'CHATTERBOX_FROM_COPY': '1'}); said = ' '.join(x for c in cmds for x in c)
    expect(repo == 'Greattests/voice-engine-chatterbox-copy' and len(rev) == 40 and 'chatterbox-tts==' not in said and 'copy_engine/package/chatterbox_tts-0.1.7-py3-none-any.whl' in cmds[-1]
           and 'copy_engine/package/resemble_perth-1.0.1-py3-none-any.whl' in cmds[-1] and cmds[0][:2] == ['hf', 'download'] and rev in cmds[0], f'--from-copy must install engine and perth from the copy at one full revision: {cmds}')
print('\n'.join(fails) if fails else 'launch tests: all good'); sys.exit(1 if fails else 0)
