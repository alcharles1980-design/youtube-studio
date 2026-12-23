"""pipeline/cloud_checks.py (heavy checks on a Hugging Face CPU job) and pipeline/cloudjobs/run_check.py (the program in the job). FAKE HUB ONLY: the tool runs as its real command
line in a scratch git repo with its own origin, with a stand-in `huggingface_hub` first on the path (its jobs live in a JSON file). Nothing is launched and nothing is spent.
Run: python3 tests/test_cloud_checks.py"""
import atexit, csv, importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent

FAKE = r'''
import json, os, pathlib, types
D = pathlib.Path(os.environ['FAKE_HUB'])
def _load(n, d):
    f = D / n
    return json.loads(f.read_text()) if f.exists() else d
def _save(n, v): (D / n).write_text(json.dumps(v))
def _word(n, d): return (D / n).read_text().strip() if (D / n).exists() else d
class EntryNotFoundError(Exception): pass
def get_token(): return 'fake-secret-token'
def _job(j): return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=_word('stage', 'COMPLETED')), durations=types.SimpleNamespace(running_secs=600), started_at=None, finished_at=None)
class HfApi:
    def __init__(self, **k): pass
    def create_repo(self, *a, **k): pass
    def run_job(self, **k):
        jobs = _load('jobs.json', []); j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], image=k['image'], command=k['command'], env=k['env'], secrets=k['secrets'], timeout=k['timeout'], flavor=k['flavor']); jobs.append(j); _save('jobs.json', jobs)
        if os.environ.get('FAKE_CRASH'): os._exit(9)                                   # the process dies after the hub made the job, before the record got its id
        return _job(j)
    def list_jobs(self, labels=None, **k): return [_job(j) for j in _load('jobs.json', []) if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id):
        for j in _load('jobs.json', []):
            if j['id'] == job_id: return _job(j)
        raise KeyError('404')
    def fetch_job_logs(self, *, job_id): return ['the container ran out of memory']
    def list_jobs_hardware(self):
        v = _word('price', '')
        if not v: raise OSError('price list not reachable')
        return [types.SimpleNamespace(name='cpu-upgrade', unit_cost_usd=float(v), unit_label='minute')]
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    kind = _word('result', 'pass')
    if kind == 'down': raise OSError('network down')
    d, name = path.rsplit('/', 1); jobs = [j for j in _load('jobs.json', []) if json.loads(j['env']['SPEC'])['dir'] == d]
    if kind == 'none' or not jobs: raise EntryNotFoundError(path)
    s = json.loads(jobs[-1]['env']['SPEC']); out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True)
    step = dict(name='tests/test_a.py', rc=0 if kind == 'pass' else 1, ok=kind == 'pass', seconds=1.0, failing=[] if kind == 'pass' else ['AssertionError: the planted failure'])
    res = dict(tag=s['tag'], key=s['key'], commit=s['commit'], check=s['check'], ok=kind == 'pass', error='RuntimeError: apt failed' if kind == 'setup' else None, steps=[] if kind == 'setup' else [step], missing=[], seconds=60.0, pack=['pack/map.md'])
    out.write_text(json.dumps(res) if name == 'result.json' else 'the log'); return str(out)
def snapshot_download(repo, repo_type=None, local_dir=None, allow_patterns=(), **k):
    import fnmatch
    d = json.loads(_load('jobs.json', [])[-1]['env']['SPEC'])['dir']
    for name in ('pack/map.md', 'pack/old_from_an_earlier_run.jpg'):      # what the dataset folder holds: uploads add, they never delete
        path = d + '/' + name
        if any(fnmatch.fnmatch(path, p) for p in allow_patterns):
            out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(name)
'''

NAME = '2026-01-01-cloudcase'
FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


class Repo:
    def __init__(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_cloudchk_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        skip = shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*')
        for rel in ('scripts', 'pipeline'): shutil.copytree(ROOT / rel, r / rel, ignore=skip)
        for n in ('sessions', 'memory', 'ops', 'tests', f'content/{NAME}/visuals'): (r / n).mkdir(parents=True)
        (r / 'tests/test_a.py').write_text('print("a")\n'); (r / f'content/{NAME}/visuals/media_manifest.json').write_text('{"files": []}')
        (r / '.gitignore').write_text('WORK/\n__pycache__/\n'); self.engine()
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True)
        git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        self.hub = self.d / 'hub'; self.hub.mkdir(); fake = self.d / 'fake/huggingface_hub'; fake.mkdir(parents=True); (fake / '__init__.py').write_text(FAKE)

    def engine(self, **kw):
        d = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on'); d.update(kw)
        (self.r / 'ops/engine.json').write_text(json.dumps(d))

    def run(self, *a, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_'))}
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(self.d / 'home'), **env)
        p = subprocess.run([sys.executable, str(self.r / 'pipeline/cloud_checks.py'), *a, '--wait', '0'], capture_output=True, text=True, timeout=60, cwd=self.r, env=e)
        return p.returncode, p.stdout + p.stderr

    def tests(self, *a, **env): return self.run('tests', 'tests/test_a.py', *a, **env)
    def jobs(self): f = self.hub / 'jobs.json'; return json.loads(f.read_text()) if f.exists() else []
    def set(self, name, word): (self.hub / name).write_text(word)
    def records(self): return [json.loads(f.read_text()) for f in sorted((self.r / '.git/ys_paid_runs').glob('*.json'))]
    def rows(self):
        f = self.r / 'sessions/costs.csv'
        if not f.exists(): return []
        keys = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by'.split(',')
        return [dict(zip(keys, r)) for r in csv.reader(open(f)) if r and r[0] != 'utc']


def test_launch_once_then_result():
    R = Repo(); R.set('stage', 'RUNNING')
    rc, out = R.tests(); expect(rc == 3 and len(R.jobs()) == 1, f'first call: rc {rc}, {len(R.jobs())} jobs: {out[-800:]}')
    rc, out = R.tests(); expect(rc == 3 and len(R.jobs()) == 1, f'second call while running: rc {rc}, {len(R.jobs())} jobs: {out[-500:]}')
    rc, out = R.tests('--again'); expect(rc == 3 and len(R.jobs()) == 1, f'--again while it runs must not launch: {len(R.jobs())} jobs')
    j = R.jobs()[0]; spec = json.loads(j['env']['SPEC'])
    expect(j['secrets'] == {'HF_TOKEN': 'fake-secret-token'} and 'fake-secret' not in json.dumps([j['env'], j['command'], j['labels']]), 'the token goes only as a job secret')
    expect(spec['commit'] == git(R.r, 'rev-parse', 'HEAD') and spec['branch'] == 'main' and j['timeout'] == 900 and j['image'].endswith('v1.66.1-noble'), f'job spec: {spec}, timeout {j["timeout"]}, {j["image"]}')
    expect([r['what'].count('ESTIMATE') for r in R.rows()] == [1], f'one ESTIMATE row before the end: {R.rows()}')
    R.set('stage', 'COMPLETED'); rc, out = R.tests()
    expect(rc == 0 and 'PASS:' in out and len(R.jobs()) == 1, f'finished: rc {rc}: {out[-800:]}')
    rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'asking again fetches, never relaunches: rc {rc}, {len(R.jobs())} jobs')
    act = [r for r in R.rows() if 'ACTUAL' in r['what']]; expect(len(act) == 1 and float(act[0]['actual_usd']) == 0.005, f'one ACTUAL row, 10 min at $0.03/h: {act}')
    expect('fake-secret' not in out + json.dumps(R.records()) + json.dumps(R.rows()), 'the token is never printed or stored')
    rc, out = R.tests('--again'); expect(len(R.jobs()) == 2, f'--again after the end launches: {len(R.jobs())} jobs: {out[-500:]}')


def test_adopt_after_crash():
    R = Repo(); R.set('stage', 'RUNNING')
    rc, out = R.tests(FAKE_CRASH='1'); expect(rc == 9 and len(R.jobs()) == 1, f'the crash: rc {rc}: {out[-500:]}')
    rc, out = R.tests(); expect(rc == 3 and len(R.jobs()) == 1 and 'adopted' in out, f'after a crash the job is adopted: rc {rc}, {len(R.jobs())} jobs: {out[-800:]}')
    shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink()      # the record itself lost (a fresh clone)
    rc, out = R.tests(); expect(rc == 3 and len(R.jobs()) == 1, f'a lost record: taken over from the hub: rc {rc}, {len(R.jobs())} jobs: {out[-800:]}')
    R.set('stage', 'COMPLETED'); rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'and its result read: rc {rc}: {out[-500:]}')


def test_result_parsing():
    R = Repo(); R.set('result', 'fail'); rc, out = R.tests()
    expect(rc == 1 and 'FAIL:' in out and 'AssertionError: the planted failure' in out and 'tests/test_a.py' in out, f'a failing check: rc {rc}: {out[-800:]}')
    R = Repo(); R.set('result', 'setup'); rc, out = R.tests(); expect(rc == 2 and 'NO VERDICT' in out and 'apt failed' in out, f'a broken setup is no verdict: rc {rc}: {out[-500:]}')
    R = Repo(); R.set('result', 'down'); rc, out = R.tests(); expect(rc == 2 and R.records()[0]['state'] == 'open', f'a failed download leaves the run open: rc {rc}: {out[-500:]}')
    R.set('result', 'pass'); rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'and the next call fetches it: rc {rc}')
    R = Repo(); R.set('stage', 'ERROR'); R.set('result', 'none'); rc, out = R.tests()
    expect(rc == 2 and 'ran out of memory' in out, f'a dead job shows its log tail: rc {rc}: {out[-500:]}')
    rc, out = R.tests(); expect(rc == 2 and len(R.jobs()) == 1, f'a dead job is not relaunched by itself: rc {rc}, {len(R.jobs())} jobs')
    rc, out = R.tests('--again'); expect(len(R.jobs()) == 2, '--again relaunches it')
    R = Repo(); R.set('result', 'none'); rc, out = R.tests(); rc2, out = R.tests(); expect(rc == 2 and rc2 == 2 and len(R.jobs()) == 1, f'completed with no result: {rc} {rc2}, {len(R.jobs())} jobs')


def test_off_switch():
    for how in ('file', 'env'):
        R = Repo(); env = {}
        if how == 'file': R.engine(paid_jobs='off')
        else: env = {'YS_PAID_JOBS': 'off'}
        rc, out = R.tests(**env); expect(rc == 2 and 'OFF' in out and not R.jobs() and not R.rows(), f'off switch ({how}): rc {rc}, jobs {len(R.jobs())}: {out[-500:]}')


def test_cap_and_budget_refusals():
    R = Repo(); rc, out = R.tests('--flavor', 'cpu-xl', '--timeout', '3600'); expect(rc == 2 and '$0.50' in out and not R.jobs() and not R.rows(), f'$1.00 worst case is refused: rc {rc}: {out[-500:]}')
    R = Repo(); rc, out = R.tests('--flavor', 't4-small'); expect(rc == 2 and not R.jobs(), f'a flavor with no price is refused: rc {rc}: {out[-300:]}')
    R = Repo(); R.engine(month_budget_usd=0.001); rc, out = R.tests(); expect(rc == 2 and 'month budget' in out and not R.jobs(), f'the money guard holds: rc {rc}: {out[-500:]}')


def test_refuses_what_the_job_cannot_see():
    R = Repo(); (R.r / 'tests/test_new.py').write_text('print(1)\n')
    rc, out = R.run('tests', 'tests/test_new.py'); expect(rc == 2 and 'not a test file of commit' in out and not R.jobs(), f'uncommitted test: rc {rc}: {out[-300:]}')
    rc, out = R.run('tests', 'tests/../x.py'); expect(rc == 2 and not R.jobs(), 'a path outside tests/')
    git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'y')
    rc, out = R.run('suite'); expect(rc == 2 and 'push it first' in out and not R.jobs(), f'unpushed commit: rc {rc}: {out[-300:]}')
    rc, out = R.run('suite', '--commit', 'origin/main'); expect(len(R.jobs()) == 1 and rc == 0, f'the pushed one runs: rc {rc}: {out[-500:]}')
    rc, out = R.run('pictures', f'content/{NAME}', '--commit', 'origin/main'); expect(len(R.jobs()) == 2 and R.jobs()[1]['labels']['video'] == NAME, f'pictures run is booked to the video: {out[-500:]}')


def test_pytest_style_file_that_runs_nothing_is_refused():
    R = Repo(); (R.r / 'tests/test_quiet.py').write_text('def test_x():\n    assert False\n')
    (R.r / 'tests/test_runner.py').write_text("def test_x():\n    pass\n\nif __name__ == '__main__':\n    test_x()\n")
    git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'y'); git(R.r, 'push', '-q', 'origin', 'main')
    rc, out = R.run('tests', 'tests/test_a.py', 'tests/test_quiet.py')
    expect(rc == 2 and 'tests/test_quiet.py' in out and '__main__' in out and not R.jobs() and not R.rows(), f'a file whose tests never run must not PASS: rc {rc}: {out[-500:]}')
    rc, out = R.run('tests', 'tests/test_runner.py'); expect(rc == 0 and len(R.jobs()) == 1, f'a file with a runner is accepted: rc {rc}: {out[-500:]}')


def test_price_is_the_hubs_when_reachable():
    R = Repo(); R.set('price', '0.002'); rc, out = R.tests()
    act = [r for r in R.rows() if 'ACTUAL' in r['what']]; expect(rc == 0 and float(act[0]['actual_usd']) == 0.02, f'10 min at the hub price $0.002/min: rc {rc}, {act}')
    R = Repo(); R.set('price', '0.05'); rc, out = R.tests(); expect(rc == 2 and '$0.50' in out and not R.jobs(), f'the cap uses the hub price: rc {rc}: {out[-300:]}')
    R = Repo(); rc, out = R.tests(); act = [r for r in R.rows() if 'ACTUAL' in r['what']]
    expect(rc == 0 and float(act[0]['actual_usd']) == 0.005, f'list not reachable: the table: rc {rc}, {act}')


def test_again_leaves_no_old_pack_files():
    R = Repo(); a = ('pictures', f'content/{NAME}'); rc, out = R.run(*a); expect(rc == 0, f'pictures: {out[-500:]}')
    pack = next((R.r / 'WORK/cloud_checks').rglob('pack'))
    expect(sorted(p.name for p in pack.iterdir()) == ['map.md'], f'only the files this run uploaded are fetched: {sorted(p.name for p in pack.iterdir())}')
    (pack / 'stale.jpg').write_text('x'); R.set('stage', 'RUNNING'); rc, out = R.run(*a, '--again')
    expect(rc == 3 and not (pack / 'stale.jpg').exists(), f'--again clears the old local pack at launch: rc {rc}')


def runner():
    spec = importlib.util.spec_from_file_location('run_check', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def test_runner_in_the_job():
    """the real program, on this machine: apt, pip and the upload are stood in for; git and the checks are real"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runner_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True)
    (src / 'tests/test_ok.py').write_text('import os\nassert "HF_TOKEN" not in os.environ\n'); (src / 'tests/test_bad.py').write_text('raise AssertionError("planted")\n')
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    real = m.Run.must
    m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else ''      # no apt-get, no pip
    m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text(), token))
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='tests-x', mode='tests', files=['tests/test_ok.py', 'tests/test_bad.py'], image='i', timeout=900, work=str(d / 'w'))
    old = dict(os.environ)
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    res, log, token = sent[0]
    expect([s['ok'] for s in res['steps']] == [True, False] and res['ok'] is False and res['error'] is None, f'runner verdicts (the token is not in the test env): {res}')
    expect(any('planted' in l for l in res['steps'][1]['failing']) and token == 'fake-secret-token' and token not in log, 'failing lines kept; token only to the upload')
    run = m.Run(d, m.time.time() + 1.0, dict(os.environ)); ok, _ = run.step('slow', ['sleep', '30'], d)
    expect(not ok and 'STOPPED' in run.steps[-1]['failing'][-1], f'a step is cut at the deadline, so the job can still report: {run.steps}')
    expect(m.repo_failures('a fails (exit 1)\n  trace\ntests run (3): a, b\ntook 1 s\n') == ['a fails (exit 1)', '  trace'], 'check_repo failures are the lines above "tests run"')
    expect(m.map_failures('# map\nPACE FAIL (body): slow\nINFO PASS (ok)\nOCR WARN (1): could not run (x)\n') == ['PACE FAIL (body): slow', 'OCR WARN (1): could not run (x)'], 'pictures map.md verdict lines; a check that could not run is not a pass')
    crashed = 'UNIQUE PASS (0 finding(s); R18 advisory): UNIQUE: skipped'
    expect(m.map_failures(crashed + '\nPACE PASS (2 skipped frames)\n') == [crashed], f'a check that crashed and says skipped is not a pass: {m.map_failures(crashed)}')


CHECK = """import os, sys, pathlib
assert os.environ.get('HF_HUB_OFFLINE') == '1' and 'HF_TOKEN' not in os.environ, 'checks run offline and without the token'
"""
PACK = CHECK + """pathlib.Path(sys.argv[2]).mkdir(parents=True)
(pathlib.Path(sys.argv[2]) / 'map.md').write_text('# map\\nPACE PASS (ok)\\nOCR PASS (0)\\nNOTEMATCH FAIL (1 finding(s)): a rocket nobody asked for\\n')
"""


def suite_job(broken=None):
    """the runner's suite mode on a stand-in commit -> (result, setup commands)"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runsuite_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True); (src / 'scripts').mkdir()
    files = {'tests/test_hooks.sh': 'true\n', 'tests/check_repo.py': 'print("tests run (0):")\n', 'scripts/adapter.py': '', 'scripts/skill_lint.py': ''}
    if broken and broken in files: files[broken] = 'exit 1\n' if broken.endswith('.sh') else 'raise SystemExit(1)\n'
    for n, body in files.items(): (src / n).write_text(body)
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    real = m.Run.must; ran = []

    def must(self, cmd, **kv):
        ran.append(cmd if isinstance(cmd, str) else ' '.join(cmd))
        if 'gitleaks' in ran[-1]:      # the download is stood in for by a script that says what it was asked
            f = d / 'w/gitleaks'; f.write_text('#!/bin/sh\necho "$@"\nexit %d\n' % (broken == 'gitleaks')); f.chmod(0o755); return ''
        return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text()))
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='suite', mode='suite', image='i', timeout=900, work=str(d / 'w'))
    old = dict(os.environ)
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return sent[0][0], ran, sent[0][1]


def test_runner_suite_runs_what_ci_runs():
    res, ran, log = suite_job()
    names = ' | '.join(s['name'] for s in res['steps'])
    expect(res['ok'] and all(w in names for w in ('test_hooks.sh', 'adapter.py check', 'check_repo.py', 'skill_lint.py', 'gitleaks')), f'every CI step: {res}')
    expect(any(m_ in c for c in ran for m_ in ('9991e0b2903da4c8f6122b5c3186448b927a5da4deef1fe45271c3793f4ee29c',)) and '--log-opts=' in log, f'a pinned, checksummed gitleaks scans the commits: {ran}')
    for broken in ('tests/test_hooks.sh', 'scripts/skill_lint.py', 'gitleaks'):
        res, ran, log = suite_job(broken); expect(not res['ok'] and not res['error'], f'{broken} failing fails the suite: {res}')


def pictures_job(files):
    """the runner's pictures mode on a stand-in commit -> (result, the setup commands it ran)"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runpics_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'pipeline/qa').mkdir(parents=True); (src / 'pipeline/imagery').mkdir()
    (src / 'pipeline/imagery/media_sync.py').write_text("import os\nassert os.environ['HF_TOKEN'] and os.environ.get('HF_HUB_OFFLINE') != '1'\n")
    for name, body in files.items(): (src / f'pipeline/qa/{name}.py').write_text(body)
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    real = m.Run.must; ran = []

    def must(self, cmd, **kv):
        ran.append(cmd if isinstance(cmd, str) else ' '.join(cmd))
        return real(self, cmd, **kv) if cmd[0] == 'git' or 'media_sync' in ran[-1] else ''
    m.Run.must = must; m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append(json.loads((work / 'result.json').read_text()))
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='pictures-x', mode='pictures', video='x', image='i', timeout=900, work=str(d / 'w'))
    old = dict(os.environ)
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); os.environ.pop('HF_HUB_OFFLINE', None); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return sent[0], ran


def test_runner_pictures_with_the_clip_model():
    pin = "REVISION = '6b7c523703ae26e39be4b03774966f8571c7f523'\n"
    res, ran = pictures_job(dict(pictures_pack=PACK, note_screen=CHECK, ocr_check=CHECK, note_match=pin + CHECK, legibility=''))
    get = [i for i, c in enumerate(ran) if 'hf_hub_download' in c]
    expect(len(get) == 1 and get[0] < next(i for i, c in enumerate(ran) if 'media_sync' in c) and 'Xenova/clip-vit-base-patch32 6b7c523703ae26e39be4b03774966f8571c7f523 onnx/vision_model_quantized.onnx' in ran[get[0]], f'the pinned model is fetched during setup: {ran}')
    expect(any('tesseract-ocr wamerican' in c for c in ran) and any('onnxruntime==' in c for c in ran), 'OCR and model programs installed')
    expect([(s['name'], s['ok']) for s in res['steps']] == [('pictures_pack', False), ('note_screen', True), ('ocr_check', True), ('note_match', True)] and not res['missing'], f'all picture checks ran, offline: {res}')
    expect(any('NOTEMATCH FAIL' in l for l in res['steps'][0]['failing']), 'a FAIL line in map.md fails the run although the pack exits 0')
    res, ran = pictures_job(dict(pictures_pack=PACK, note_screen=CHECK))
    expect(not any('hf_hub_download' in c for c in ran) and res['missing'] == [f'pipeline/qa/{n}.py' for n in ('ocr_check', 'note_match', 'legibility')], f'a commit without the picture checks says what was not run: {res}')
    res, ran = pictures_job(dict(pictures_pack=PACK, note_match="REVISION = 'abcdef12'\n"))
    expect(res['error'] and 'approved CLIP revision' in res['error'] and not any('hf_hub_download' in c for c in ran), f'another revision is not downloaded: {res}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(FAILS) if FAILS else 'ok: cloud checks (launch once, adopt, results, off switch, caps, the runner)')
    sys.exit(1 if FAILS else 0)
