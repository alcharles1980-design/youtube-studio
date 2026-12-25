"""pipeline/cloud_checks.py (heavy checks on a Hugging Face CPU job) and pipeline/cloudjobs/run_check.py (the program in the job). FAKE HUB ONLY: the tool runs as its real command
line in a scratch git repo with its own origin, with a stand-in `huggingface_hub` first on the path (its jobs live in a JSON file). Nothing is launched and nothing is spent.
Run: python3 tests/test_cloud_checks.py"""
import atexit, contextlib, csv, importlib.util, io, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time, types
ROOT = pathlib.Path(__file__).resolve().parent.parent

FAKE = r'''
import contextlib, io, json, os, pathlib, time, types
D = pathlib.Path(os.environ['FAKE_HUB'])
(D / 'xet').write_text(os.environ.get('HF_HUB_DISABLE_XET', ''))      # what the command had set when it loaded the hub library
def _load(n, d):
    f = D / n
    return json.loads(f.read_text()) if f.exists() else d
def _save(n, v): (D / n).write_text(json.dumps(v))
def _word(n, d): return (D / n).read_text().strip() if (D / n).exists() else d
class EntryNotFoundError(Exception): response = types.SimpleNamespace(status_code=404)      # as huggingface_hub's RemoteEntryNotFoundError
def get_token(): return 'fake-secret-token'
class RepositoryNotFoundError(Exception): response = types.SimpleNamespace(status_code=404)
def _http(code, words):      # every stand-in hub error carries a status code: what the code may judge by. The words are noise on purpose
    e = OSError(words); e.response = types.SimpleNamespace(status_code=code); return e
def _gone(i): return i in _word('gone', '').split()
def _hang(n):
    if _word('hang', '') == n: time.sleep(20)
def _job(j): return types.SimpleNamespace(id=j['id'], labels={k: v for k, v in j['labels'].items() if not (k == 'ys_nonce' and _word('old', ''))}, status=types.SimpleNamespace(stage=_word('stage', 'COMPLETED')), durations=types.SimpleNamespace(running_secs=600), started_at=None, finished_at=None)
class HfApi:
    def __init__(self, **k): pass
    def create_repo(self, *a, **k): _hang('create_repo'); _save('repos.json', _load('repos.json', 0) + 1)
    def run_job(self, **k):
        if _word('refuse', ''): raise _http(402, 'no credit')      # the hub refuses to make the job
        _hang('run_job'); jobs = _load('jobs.json', []); j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], image=k['image'], command=k['command'], env=k['env'], secrets=k['secrets'], timeout=k['timeout'], flavor=k['flavor']); jobs.append(j); _save('jobs.json', jobs)
        if os.environ.get('FAKE_CRASH'): os._exit(9)                                   # the process dies after the hub made the job, before the record got its id
        if _word('losereply', ''): raise _http(503, 'bad gateway')      # the job is made; the answer is an error that is no refusal and no silence
        return _job(j)
    def list_jobs(self, labels=None, **k):
        _hang('list_jobs'); n = _load('lists.json', 0) + 1; _save('lists.json', n)
        odd = _word('listodd', '')
        if odd == 'empty': return []
        if odd: raise _http(int(odd), 'list failed')
        if _word('listhang', '') == str(n): time.sleep(600)      # the hub answers the first list and never the next (paidjob.start asks again)
        return [_job(j) for j in _load('jobs.json', []) if not _gone(j['id']) and all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id):
        n = _load('inspects.json', 0) + 1; _save('inspects.json', n); w = _word('inspect', '')
        if w == 'down': raise _http(503, 'hub down')
        if w == 'hang%d' % n: time.sleep(600)
        if w == '404at%d' % n: raise _http(404, 'job not found')
        if w == 'text404at%d' % n: raise _http(500, 'timed out: /api/jobs/me/65a404b0')      # a job id may hold "404"
        if w == '404': raise _http(404, 'job not found')
        if w == 'text404': raise _http(500, 'timed out: /api/jobs/me/65a404b0')
        if w == 'hang': time.sleep(600)
        if w == 'empty': return types.SimpleNamespace(id=job_id)
        for j in _load('jobs.json', []):
            if j['id'] == job_id and not _gone(job_id):
                job = _job(j)
                if w == 'nolabels': job.labels = None
                if w.startswith('runninguntil') and n < int(w[12:]): job.status.stage = 'RUNNING'      # still going at the first reads of a call, ended at its later ones
                return job
        raise _http(404, 'job not found')      # as the real hub: an HTTP error with a status
    def cancel_job(self, *, job_id):
        _save('cancels.json', _load('cancels.json', 0) + 1); (pathlib.Path(os.environ['FAKE_HUB']) / 'stage').write_text('CANCELED')
    def fetch_job_logs(self, *, job_id, tail=None):
        """the log of a job: what the REAL emit() of the program sent with this job prints for the planted result, then damaged as asked"""
        j = next((j for j in _load('jobs.json', []) if j['id'] == job_id), None)
        if j is None: raise _http(404, 'job not found')      # as the real hub
        s = json.loads(j['env']['SPEC'])
        kind, damage = _word('result', 'pass'), _word('damage', '')
        calls = _load('fetches.json', 0) + 1; _save('fetches.json', calls)
        if kind == 'down' or damage == 'fetch': raise _http(503, 'network down')
        if damage == 'hang': time.sleep(600)
        if damage == 'gonelog': raise _http(404, 'job not found')
        if damage == 'emptylog': return []
        if kind == 'none' or 'nonce' not in s: return ['the container ran out of memory']
        ns = {'__name__': 'in_job'}; exec(compile(j['command'][3], 'run_check', 'exec'), ns)
        res = _result(kind, s)
        if damage.startswith('other-'): res[damage[6:]] = 'x' * 40
        if damage in ('order', 'cut'):      # several payload lines: text that does not compress
            import hashlib
            res['steps'] = res['steps'] + [dict(name='big', rc=0, ok=True, seconds=1.0, failing=[hashlib.sha256(str(i).encode()).hexdigest() for i in range(80)])]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): ns['emit'](s, res)
        block = buf.getvalue().strip('\n').split('\n')
        if damage == 'sha': w = block[0].split(' '); w[3] = '0' * 64; block[0] = ' '.join(w)      # the payload itself still decodes
        if damage == 'count': w = block[0].split(' '); w[4] = str(int(w[4]) + 1); block[0] = ' '.join(w)
        if damage == 'noend': block = block[:-1]
        if damage == 'order': block[1], block[2] = block[2], block[1]
        if damage == 'cut': del block[2]
        if damage == 'nonce': block = [l.replace(s['nonce'], 'f' * 16) for l in block]
        if damage == 'between': block[1:1] = ['Setting up tzdata ...', '']      # other output lands inside the block
        lines = ['$ python3 tests/test_a.py', 'a', *block, 'RESULT PRINTED']
        if damage == 'replay': lines = lines[:2] + block[:2] + lines      # an earlier, cut copy (its first payload line too) of the block before the whole one
        if damage == 'tailonly' and not tail: lines = lines[:2]      # the whole log does not come back; its last lines do
        if damage == 'flaky' and calls == 1: lines = lines[:3]
        return lines[-tail:] if tail else lines
    def list_jobs_hardware(self):
        _hang('hardware')
        v = _word('price', '')
        if not v: raise _http(503, 'price list not reachable')
        return [types.SimpleNamespace(name='cpu-upgrade', unit_cost_usd=float(v), unit_label='minute')]
def _pack(): return ['pack/' + n for n in _word('packfiles', 'map.md').split()]
def _result(kind, s):
    step = dict(name='tests/test_a.py', rc=0 if kind == 'pass' else 1, ok=kind == 'pass', seconds=1.0, failing=[] if kind == 'pass' else ['AssertionError: the planted failure'])
    res = dict(tag=s['tag'], key=s['key'], commit=s['commit'], check=s['check'], ok=kind == 'pass', error='RuntimeError: apt failed' if kind == 'setup' else None, steps=[] if kind == 'setup' else [step], missing=[], seconds=60.0, pack=_pack() if s['mode'] == 'pictures' else [])
    ran = {}; res['shard'] = ''
    if s['mode'] == 'shard':
        import ci_shards
        res['shard'] = '%d/%d' % (s['shard'], s['of']); ran = {'tests/' + f: 1.0 for f in ci_shards.shard(ci_shards.test_files(), res['shard'])}
    if _word('lose', '') in ran: del ran[_word('lose', '')]
    if s['mode'] == 'shard' and _word('twice', ''): ran[_word('twice', '')] = 1.0
    res['durations'] = ran
    return res
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    _save('downloads.json', _load('downloads.json', 0) + 1)
    kind = _word('result', 'pass'); here = pathlib.Path(local_dir) / path; name = here.name
    if (kind in ('down', 'norepo') or (kind == 'logdown' and name == 'log.txt')) and here.is_file() and not k.get('force_download'): return str(here)      # as huggingface_hub 2.7.0 (_hf_hub_download_to_local_dir): the hub cannot be asked and a file is already there -> that file, with only a warning
    if kind == 'down' or (kind == 'logdown' and name == 'log.txt'): raise _http(503, 'network down')
    if kind == 'norepo': raise RepositoryNotFoundError('404 repository not found')
    if _word('dlhang', '') == name: time.sleep(600)      # this one download never ends
    if kind == 'packdown' and '/pack/' in path: raise _http(503, 'network down')      # the hub goes away after result.json and log.txt
    d = path.split('/pack/')[0] if '/pack/' in path else path.rsplit('/', 1)[0]; jobs = [j for j in _load('jobs.json', []) if json.loads(j['env']['SPEC'])['dir'] == d]
    if kind == 'none' or not jobs or ('nonce' in json.loads(jobs[-1]['env']['SPEC']) and not _word('old', '')): raise EntryNotFoundError(path)      # a job that printed its result committed nothing
    s = json.loads(jobs[0 if _word('stale', '') else -1]['env']['SPEC']); out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True)      # 'stale': the dataset still answers with the EARLIER run's files
    if _word('nopack', '') in ('1', name) and '/pack/' in path: raise EntryNotFoundError(path)      # listed in result.json, not on the dataset ('1': every file, else that one)
    if _word('nolog', '') and name == 'log.txt': raise EntryNotFoundError(path)
    if '/pack/' in path: time.sleep(float(_word('packslow', '0')))      # a hub that crawls: every file inside its own limit
    res = _result('pass' if kind == 'packdown' else kind, s)
    out.write_text(json.dumps(res) if name == 'result.json' else 'the log'); return str(out)
def snapshot_download(repo, repo_type=None, local_dir=None, allow_patterns=(), **k):
    import fnmatch
    if _word('result', 'pass') in ('down', 'packdown'):      # as huggingface_hub 2.7.0: the listing cannot be had -> local_dir as it is, unless force_download
        if k.get('force_download'): raise _http(503, 'network down')
        return str(local_dir)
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
        (r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')      # the ledger is a tracked file: a work copy always has it, and the money guard refuses without it
        (r / '.github/workflows').mkdir(parents=True)
        for n in ('.github/workflows/validate.yml', '.agent-team.yaml'): shutil.copy(ROOT / n, r / n)
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True)
        git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        self.hub = self.d / 'hub'; self.hub.mkdir(); fake = self.d / 'fake/huggingface_hub'; fake.mkdir(parents=True); (fake / '__init__.py').write_text(FAKE)

    def engine(self, **kw):
        d = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, test_month_budget_usd=20, paid_jobs='on'); d.update(kw)
        (self.r / 'ops/engine.json').write_text(json.dumps(d))

    def run(self, *a, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_'))}
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(self.d / 'home'), YS_LOG_PAUSE='0', **env)
        try: p = subprocess.run([sys.executable, str(self.r / 'pipeline/cloud_checks.py'), *a, '--wait', '0'], capture_output=True, text=True, timeout=60, cwd=self.r, env=e)
        except subprocess.TimeoutExpired: return 'HUNG', 'the command did not end in 60 s'      # so a hang fails the test by its own assertion, not by a crash of the test
        return p.returncode, p.stdout + p.stderr

    def tests(self, *a, **env): return self.run('tests', 'tests/test_a.py', *a, **env)
    def abandon(self):
        tag = next(r['tag'] for r in self.records() if r['state'] == 'open')
        e = dict(os.environ, PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(self.d / 'home'))
        return subprocess.run([sys.executable, str(self.r / 'pipeline/paidjob.py'), 'abandon', tag], capture_output=True, text=True, timeout=60, cwd=self.r, env=e).returncode
    def jobs(self): f = self.hub / 'jobs.json'; return json.loads(f.read_text()) if f.exists() else []
    def set(self, name, word): (self.hub / name).write_text(word)
    def count(self, name): f = self.hub / name; return json.loads(f.read_text()) if f.exists() else 0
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
    expect(j['secrets'] == {} and 'fake-secret' not in json.dumps([j['env'], j['command'], j['labels']]), 'a job that prints its result is given no token')
    expect(spec['commit'] == git(R.r, 'rev-parse', 'HEAD') and spec['branch'] == 'main' and j['timeout'] == 1200 and j['image'] == 'ubuntu:26.04' and spec['user'] == 'runner' and spec['setup'] and 'python3' in j['command'][2], f'job spec: {spec}, timeout {j["timeout"]}, {j["image"]}')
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
    shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')      # the record itself lost (a fresh clone: the ledger as committed, without this job's rows)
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
    rc, out = R.run('suite', '--shards', '1', '--commit', 'origin/main'); expect(len(R.jobs()) == 1 and rc == 0, f'the pushed one runs: rc {rc}: {out[-500:]}')
    rc, out = R.run('pictures', f'content/{NAME}', '--commit', 'origin/main'); expect(len(R.jobs()) == 2 and R.jobs()[1]['labels']['video'] == NAME and R.jobs()[1]['image'].endswith('v1.66.1-noble'), f'pictures run is booked to the video: {out[-500:]}')
    expect(R.jobs()[1]['secrets'] == {'HF_TOKEN': 'fake-secret-token'} and 'nonce' not in json.loads(R.jobs()[1]['env']['SPEC']), 'a pictures job fetches media and uploads: it is still given the token, as a job secret')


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
    (pack / 'other_run.jpg').write_text('x'); rc, out = R.run(*a); expect(rc == 0 and sorted(p.name for p in pack.iterdir()) == ['map.md'], f'read again, the pack folder holds this run\'s files and no other: rc {rc}, {sorted(p.name for p in pack.iterdir())}')
    (pack / 'stale.jpg').write_text('x'); R.set('stage', 'RUNNING'); rc, out = R.run(*a, '--again')
    expect(rc == 3 and not (pack / 'stale.jpg').exists(), f'--again clears the old local pack at launch: rc {rc}')


def test_a_hub_that_goes_away_before_the_pictures_is_no_verdict():
    """snapshot_download answers an unreachable hub with the folder as it is: the run passed with its pictures missing"""
    R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('result', 'packdown'); rc, out = R.run(*a)
    expect(rc == 2 and 'could not all be fetched' in out and 'PASS:' not in out and R.records()[0]['state'] == 'open', f'no verdict without the pictures: rc {rc}, {R.records()[0]["state"]}: {out[-400:]}')
    R.set('result', 'pass'); rc, out = R.run(*a)
    expect(rc == 0 and len(R.jobs()) == 1 and list((R.r / 'WORK/cloud_checks').rglob('pack/map.md')), f'the next call fetches them: rc {rc}: {out[-300:]}')


def tie(R):
    """job 1's tag gets job 2's launch second, and this clone loses its records: what two launches inside one second leave behind"""
    jobs = R.jobs(); one, two = (j['labels']['ys_run'] for j in jobs); second = lambda t: re.search(r'\d{8}T\d{6}', t).group(0)
    jobs[0] = json.loads(json.dumps(jobs[0]).replace(one, one.replace(second(one), second(two)))); (R.hub / 'jobs.json').write_text(json.dumps(jobs))
    shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink()
    return [j['id'] for j in jobs]


def verdicts(out): return [l for l in out.split('\n') if l.startswith(('PASS:', 'FAIL:'))]


def two_runs(running=False):
    R = Repo(); rc, out = R.tests(); expect(rc == 0, f'run 1 passes: {out[-300:]}')
    time.sleep(1.1); R.set('result', 'fail'); rc, out = R.tests('--again'); expect(rc == 1 and len(R.jobs()) == 2, f'run 2 fails: rc {rc}: {out[-300:]}')
    if running: R.set('stage', 'RUNNING')
    return R


def test_two_runs_of_the_same_launch_second_give_no_verdict():
    """review 1's false PASS again (x3 F2): records lost, both tags carry one second, and record order picked the older PASS"""
    for turned in (False, True):      # the hub's list in either order
        R = two_runs(); ids = tie(R)
        if turned: (R.hub / 'jobs.json').write_text(json.dumps(R.jobs()[::-1]))
        R.set('result', 'pass')
        for _ in (1, 2):      # a retry changes nothing
            rc, out = R.tests(); expect(rc == 2 and not verdicts(out) and all(i in out for i in ids) and 'same second' in out and 'Add --again' in out and len(R.jobs()) == 2, f'no verdict, both jobs named: rc {rc}: {out[-600:]}')
        time.sleep(1.1); R.set('result', 'fail'); rc, out = R.tests('--again'); expect(rc == 1 and len(R.jobs()) == 3, f'--again launches a run that decides: rc {rc}: {out[-400:]}')
        rc, out = R.tests(); expect(rc == 1 and f"(job {R.jobs()[-1]['id']}," in out and len(R.jobs()) == 3, f'and the plain command reads it: rc {rc}: {out[-400:]}')
    R = two_runs(); ids = tie(R); R.set('stage', 'RUNNING')
    for more in ((), ('--again',)):
        rc, out = R.tests(*more); expect(rc == 2 and not verdicts(out) and 'Wait for them to end' in out and len(R.jobs()) == 2, f'still running {more}: no verdict and no third launch: rc {rc}, {len(R.jobs())} jobs: {out[-600:]}')
    R = Repo(); R.tests(); f = next((R.r / '.git/ys_paid_runs').glob('*.json')); rec = json.loads(f.read_text())
    rec.update(tag=rec['tag'][:-6] + '000000', job_id=None, stage='NEVER_LAUNCHED', state='closed'); (f.parent / (rec['tag'] + '.json')).write_text(json.dumps(rec))
    rc, out = R.tests(); expect(rc == 0 and f"(job {R.jobs()[0]['id']}," in out and len(R.jobs()) == 1, f'a run of the same second that never had a job does not count: rc {rc}: {out[-400:]}')
    for same_second in (True, False):      # a relaunch the hub refused: the answer is the same whichever clock second it fell in
        R = Repo(); R.tests(); time.sleep(1.1); R.set('refuse', '1'); rc, out = R.tests('--again'); expect(rc == 2 and 'refused to create' in out, f'the relaunch is refused: rc {rc}: {out[-300:]}')
        recs = R.records(); one = next(r for r in recs if r['job_id']); two = next(r for r in recs if not r['job_id'])
        if same_second:
            second = lambda t: re.search(r'\d{8}T\d{6}', t).group(0); d = R.r / '.git/ys_paid_runs'; (d / (two['tag'] + '.json')).unlink()
            two['tag'] = two['tag'].replace(second(two['tag']), second(one['tag'])); (d / (two['tag'] + '.json')).write_text(json.dumps(two))
        rc, out = R.tests(); expect(rc == 0 and f"(job {R.jobs()[0]['id']}," in out and len(R.jobs()) == 1, f'refused relaunch, same second {same_second}: run 1 stands: rc {rc}: {out[-400:]}')


def test_a_hub_limit_that_is_no_number_is_said_in_one_line():
    R = Repo()
    for bad in ('abc', '1.5', '0', '\u00b2', '99999999999'):
        rc, out = R.tests(YS_HUB_LIMIT=bad); expect(rc == 2 and len(out.strip().split('\n')) == 1 and f"YS_HUB_LIMIT='{bad}' must be a whole number" in out and not R.jobs(), f'{bad}: rc {rc}: {out[-300:]}')


def runner():
    spec = importlib.util.spec_from_file_location('run_check', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def test_runner_in_the_job():
    """the real program, on this machine: apt, pip and the upload are stood in for; git and the checks are real"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runner_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True)
    (src / 'tests/test_ok.py').write_text('import os\nassert "HF_TOKEN" not in os.environ\nassert os.environ.get("CHECK_REPO_TEST_LIMIT") == "1800", "the job gives a test file longer than CI does"\n'); (src / 'tests/test_bad.py').write_text('raise AssertionError("planted")\n')
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    real = m.Run.must
    m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else ''      # no apt-get, no pip
    m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text(), token))
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='tests-x', mode='tests', files=['tests/test_ok.py', 'tests/test_bad.py'], setup=[], image='i', timeout=900, work=str(d / 'w'))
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
    noisy = 'debconf: falling back\n' * 200 + 'repo_ci: python3 tests/check_repo.py\ndur tests/test_a.py 601.0\ndur tests/test_b.py 1.0\ntests/test_a.py HUNG: no result\ntests run (2): a, b\n'
    expect(m.repo_failures(noisy) == ['tests/test_a.py HUNG: no result'], f'the install output above is not reported as the failure: {m.repo_failures(noisy)[:3]}')
    bare = 'apt line\n' * 200 + 'content/BOARD.md is stale\ntests run (0): \n'
    expect(m.repo_failures(bare)[-1] == 'content/BOARD.md is stale' and len(m.repo_failures(bare)) <= 80, 'with no test run, the lines just above the summary')
    expect(m.map_failures('# map\nPACE FAIL (body): slow\nINFO PASS (ok)\nOCR WARN (1): could not run (x)\n') == ['PACE FAIL (body): slow', 'OCR WARN (1): could not run (x)'], 'pictures map.md verdict lines; a check that could not run is not a pass')
    crashed = 'UNIQUE PASS (0 finding(s); R18 advisory): UNIQUE: skipped'
    expect(m.map_failures(crashed + '\nPACE PASS (2 skipped frames)\n') == [crashed], f'a check that crashed and says skipped is not a pass: {m.map_failures(crashed)}')


def test_result_comes_back_through_the_log():
    for word, code in (('pass', 0), ('fail', 1)):
        R = Repo(); R.set('result', word); rc, out = R.tests()
        j = R.jobs()[0]; nonce = json.loads(j['env']['SPEC']).get('nonce')
        expect(rc == code and nonce and j['labels'].get('ys_nonce') == nonce, f'{word}: rc {rc}, nonce {nonce} on the job: {out[-500:]}')
        expect(R.count('downloads.json') == 0, f'{word}: nothing is read from the dataset: {R.count("downloads.json")}')
        folder = next((R.r / 'WORK/cloud_checks').rglob('result.json')).parent
        expect(json.loads((folder / 'result.json').read_text())['ok'] is (word == 'pass') and '$ python3 tests/test_a.py' in (folder / 'log.txt').read_text() and 'YS-RESULT' not in (folder / 'log.txt').read_text(), f'{word}: result.json and log.txt are kept here as before')
        expect(R.records()[0]['state'] == 'closed', 'a result that was read closes the run')
        rc, out = R.tests(); expect(rc == code and len(R.jobs()) == 1, f'{word}: asked again, read again, nothing launched: rc {rc}')
        rc, out = R.tests('--again'); expect(json.loads(R.jobs()[-1]['env']['SPEC'])['nonce'] != nonce, 'a new run has a new nonce')


def test_an_unreadable_log_result_is_no_verdict_and_costs_nothing():
    for damage in ('sha', 'count', 'noend', 'nonce', 'order', 'cut', 'fetch', 'inspect'):
        R = Repo(); R.set('inspect' if damage == 'inspect' else 'damage', 'down' if damage == 'inspect' else damage)
        if damage == 'inspect': R.set('stage', 'RUNNING'); R.tests(); (R.hub / 'inspect').unlink(); R.set('stage', 'COMPLETED'); R.tests(); R.set('inspect', 'down')
        rc, out = R.tests(); rc2, out2 = R.tests()
        expect(rc == 2 and rc2 == 2 and 'same command again' in out and 'PASS:' not in out and len(R.jobs()) == 1, f'{damage}: no verdict, no launch: rc {rc} {rc2}, {len(R.jobs())} jobs: {out[-600:]}')
        if damage == 'inspect': (R.hub / 'inspect').unlink()
        else: expect(R.records()[0]['state'] == 'open' and R.records()[0]['stage'] == 'COMPLETED', f'{damage}: a short read never closes the run as empty: {R.records()[0]["state"]} {R.records()[0]["stage"]}')
        if damage != 'inspect': (R.hub / 'damage').unlink()
        rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'{damage}: the next call reads it: rc {rc}: {out[-500:]}')
    R = Repo(); R.set('damage', 'flaky'); rc, out = R.tests(); expect(rc == 0 and R.count('fetches.json') == 2, f'a fetch that stops early is tried again: rc {rc}, {R.count("fetches.json")} fetches')
    R = Repo(); R.set('damage', 'noend'); R.tests(); (R.hub / 'damage').unlink(); rc, out = R.tests('--again')
    expect(rc == 0 and len(R.jobs()) == 2, f'--again after a result that stayed unreadable launches one new job: rc {rc}, {len(R.jobs())}: {out[-500:]}')
    R = Repo(); R.set('stage', 'ERROR'); R.set('result', 'setup'); rc, out = R.tests()
    expect(rc == 2 and 'NO VERDICT' in out and 'apt failed' in out, f'a job that ended in error still says why: rc {rc}: {out[-500:]}')


def test_a_log_result_is_bound_to_its_commit_check_key_and_job():
    for field in ('commit', 'check', 'key'):
        R = Repo(); R.set('damage', 'other-' + field); rc, out = R.tests()
        expect(rc == 2 and f'names another {field}' in out and 'PASS:' not in out and len(R.jobs()) == 1, f'another {field}: no verdict: rc {rc}: {out[-600:]}')
    for stage in ('ERROR', 'CANCELED'):
        R = Repo(); R.set('stage', stage); rc, out = R.tests()
        expect(rc == 2 and f'the job ended {stage}' in out and 'PASS:' not in out, f'a PASS printed by a job that ended {stage} is no verdict: rc {rc}: {out[-600:]}')


def test_a_run_of_the_older_program_is_read_from_the_dataset():
    R = Repo(); R.set('old', '1'); R.set('result', 'fail'); rc, out = R.tests()
    expect(rc == 1 and 'the planted failure' in out and R.count('downloads.json') == 2 and R.count('fetches.json') == 0, f'no nonce on the job: result.json and log.txt from the dataset: rc {rc}, {R.count("downloads.json")}: {out[-500:]}')


def test_a_wrong_or_silent_answer_about_the_job_never_closes_the_run():
    """attack pass 24 Dec 2026 (A1, A2): one HTTP 404 or an answer without labels at the read of the nonce label sent a log job down the dataset path, which closed the run as
    empty (NO_OUTPUT); the PASS in the log was then refused for ever and only --again (a second paid job) gave a verdict. And a hub that never answers held the command for ever."""
    for word in ('404at3', 'nolabels'):      # inspect call 3 of the first command is the label read (1 the stage, 2 the minutes)
        R = Repo(); R.set('inspect', word); rc, out = R.tests(); rec = R.records()[0]
        expect(rc == 2 and 'PASS:' not in out and (rec['state'], rec['stage']) == ('open', 'COMPLETED') and len(R.jobs()) == 1, f'{word}: no verdict and the run stays open: rc {rc}, {rec["state"]} {rec["stage"]}: {out[-400:]}')
        if word == '404at3': expect('does not know job' in out and 'run the same command again' in out and 'left no result' not in out, f'a job the hub does not know is not reported as one that left nothing: {out[-400:]}')
        (R.hub / 'inspect').unlink(); rc, out = R.tests(); expect(rc == 0 and 'PASS:' in out and len(R.jobs()) == 1, f'{word}: the same command then reads the PASS: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')
    R = Repo(); R.tests(); f = next((R.r / '.git/ys_paid_runs').glob('*.json')); rec = json.loads(f.read_text()); rec['stage'] = 'NO_OUTPUT'; f.write_text(json.dumps(rec))
    rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'a run closed on a wrong answer is still read: the stage is the hub\'s, of this read: rc {rc}: {out[-400:]}')
    R.set('stage', 'ERROR'); rc, out = R.tests(); expect(rc == 2 and 'the job ended ERROR' in out, f'and the hub\'s stage refuses a PASS whatever the record says: rc {rc}: {out[-300:]}')
    R = Repo(); R.set('old', '1'); R.set('inspect', '404at3'); rc, out = R.tests()
    expect(rc == 0 and R.count('downloads.json') == 2, f'a job the hub no longer has (HTTP 404) is looked for on the dataset, where an older run saved its result: rc {rc}, {R.count("downloads.json")}: {out[-300:]}')
    R = Repo(); R.set('inspect', 'text404at3'); rc, out = R.tests()
    expect(rc == 2 and R.count('downloads.json') == 0 and R.records()[0]['state'] == 'open', f'an error that only NAMES 404 is not a job that is gone: rc {rc}, {R.count("downloads.json")} downloads: {out[-300:]}')
    for where, word in (('inspect', 'hang3'), ('damage', 'hang')):
        R = Repo(); R.set(where, word); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1'); rec = R.records()[0]
        expect(rc == 2 and time.time() - t0 < 30 and 'same command again' in out and (rec['state'], rec['stage']) == ('open', 'COMPLETED') and len(R.jobs()) == 1, f'{where} never answers: no verdict inside the limit, run open: rc {rc}, {time.time() - t0:.0f} s: {out[-400:]}')
        (R.hub / where).unlink(); rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'{where}: the next call reads it: rc {rc}')


def test_the_block_is_read_whatever_lands_around_it():
    """attack pass 24 Dec 2026: guard lines no test could turn red (lines inside the block that are not the payload; a cut copy before the whole block; the tag inside the result)"""
    for damage in ('between', 'replay', 'tailonly'):
        R = Repo(); R.set('damage', damage); rc, out = R.tests(); expect(rc == 0 and 'PASS:' in out, f'{damage}: the whole block of this run is read: rc {rc}: {out[-400:]}')
    expect(R.count('fetches.json') == 3 and R.count('repos.json') == 0, f'a log too long to come back whole is read from its last lines (third try), and a log job needs no dataset repo: {R.count("fetches.json")} fetches, {R.count("repos.json")} create_repo')
    R = Repo(); R.run('pictures', f'content/{NAME}'); expect(R.count('repos.json') == 1, f'a pictures job still makes sure of the dataset: {R.count("repos.json")}')
    m = runner(); c = client(); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): m.emit(dict(tag='t', nonce='n1'), dict(tag='another-run', ok=True, steps=[]))
    got, why, _ = c.read_block(buf.getvalue().split('\n'), 't', 'n1'); expect(got is None and 'another run' in why, f'a result that names another run inside is refused: {got} {why}')


def test_every_hub_and_git_call_of_the_client_has_a_time_limit():
    os.environ.pop('HF_HUB_DISABLE_XET', None); c = client()
    expect('HF_HUB_DISABLE_XET' not in os.environ, 'importing the client switches nothing off for the importer: a cloud render imports it (pipeline/render/cloud_tail.py) before it loads the hub library')
    R = Repo(); R.tests(); expect((R.hub / 'xet').read_text() == '1', 'the command switches the xet download off before the hub library is loaded')
    old = os.environ.get('YS_HUB_LIMIT'); os.environ['YS_HUB_LIMIT'] = '1'
    try:
        try:
            with c.time_limit('x'): time.sleep(3)
            expect(False, 'a call that takes longer than the limit is cut')
        except c.HubSilent as e: expect('no answer in 1 s' in str(e), f'the limit says why: {e}')
    finally:
        if old is None: del os.environ['YS_HUB_LIMIT']
        else: os.environ['YS_HUB_LIMIT'] = old
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_slowgit_')); atexit.register(shutil.rmtree, d, True); (d / 'git').write_text('#!/bin/sh\nexec sleep 8\n'); (d / 'git').chmod(0o755)
    path = os.environ['PATH']; os.environ['PATH'] = f'{d}:{path}'; c.GIT_LIMIT = 1
    try:
        try: c.origin_heads_with('0' * 40); expect(False, 'a silent git is no verdict')
        except c.NoVerdict as e: expect('did not answer' in str(e), f'a silent git: {e}')
    finally: os.environ['PATH'] = path
    for call, args in (('list_jobs', ('tests', 'tests/test_a.py')), ('create_repo', ('pictures', f'content/{NAME}')), ('run_job', ('tests', 'tests/test_a.py')), ('hardware', ('tests', 'tests/test_a.py'))):
        R = Repo(); R.set('hang', call); t0 = time.time(); rc, out = R.run(*args, YS_HUB_LIMIT='1'); took = time.time() - t0
        if call == 'hardware': expect(rc == 0 and took < 15, f'a silent price list: the table is used: rc {rc}, {took:.0f} s: {out[-400:]}')
        else: expect(rc == 2 and took < 15 and not R.jobs(), f'{call} never answers: no verdict inside the limit: rc {rc}, {took:.0f} s: {out[-400:]}')
        name = {'list_jobs': 'the list of jobs', 'create_repo': 'the dataset', 'run_job': 'the launch', 'hardware': None}[call]      # the call's OWN limit: the wider one around paidjob.start would end it too, four times later
        if name: expect(f'{name}: no answer in 1 s' in out, f'{call} is cut by its own limit: {out[-300:]}')
        if call == 'run_job':
            (R.hub / 'hang').unlink(); rc, out = R.run(*args); expect(rc == 2 and not R.jobs() and 'may exist' in out, f'a launch that was cut off is never repeated by itself: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')
    for name in ('result.json', 'log.txt', 'map.md'):
        R = Repo(); R.set('dlhang', name); a = ('pictures', f'content/{NAME}'); t0 = time.time(); rc, out = R.run(*a, YS_HUB_LIMIT='1'); took = time.time() - t0
        shown = 'pack/map.md' if name == 'map.md' else name
        expect(rc == 2 and took < 20 and f'the download of {shown}: no answer in 1 s' in out and R.records()[0]['state'] == 'open', f'the download of {name} never ends: no verdict inside the limit, the run stays open: rc {rc}, {took:.0f} s: {out[-400:]}')
        (R.hub / 'dlhang').unlink(); rc, out = R.run(*a); expect(rc == 0 and len(R.jobs()) == 1, f'and the next call reads it: rc {rc}: {out[-300:]}')
    R = Repo(); R.set('old', '1'); R.set('result', 'norepo'); rc, out = R.tests()
    expect(rc == 2 and R.records()[0]['state'] == 'open' and 'could not be fetched' in out, f'a repository "not found" (a bad token too) is not "no result": the run stays open: rc {rc}, {R.records()[0]["state"]}: {out[-400:]}')


def test_a_silent_hub_never_holds_the_command_and_a_file_already_here_is_never_the_answer():
    """review 1 part B, 24 Dec 2026: the stage poll, the minutes read and paidjob.start's own job list had no limit (the command hung, holding the paid-job lock); a limit inside another
    switched the outer one off; three limit lines could be broken with no test red; and the real library answers a dataset read from a file already in the work copy when the hub cannot be asked"""
    import signal, threading
    for where, word in (('inspect', 'hang1'), ('inspect', 'hang2'), ('listhang', '2')):      # inspect call 1 = the stage poll, 2 = the minutes for the ACTUAL row
        R = Repo(); R.set(where, word); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1'); took = time.time() - t0
        expect(rc == 2 and took < 30 and 'same command again' in out and not [r for r in R.rows() if 'ACTUAL' in r['what'] and 'worst case' in r['what']], f'{where} {word}: no verdict inside the limit and nothing booked at the worst case: rc {rc}, {took:.0f} s: {out[-300:]}')
        (R.hub / where).unlink(); rc, out = R.tests(); act = [r for r in R.rows() if 'ACTUAL' in r['what']]
        expect(rc == 0 and len(R.jobs()) == 1 and len(act) == 1 and float(act[0]['actual_usd']) == 0.005, f'{where} {word}: the next call reads it; one job, one ACTUAL row of the real minutes: rc {rc}, {len(R.jobs())} jobs, {act}')
    R = Repo(); R.set('old', '1'); R.set('result', 'none'); R.set('damage', 'hang'); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1')
    expect(rc == 2 and time.time() - t0 < 30 and 'job log not readable' in out, f'the log tail of a job that left no result has a limit too: rc {rc}, {time.time() - t0:.0f} s: {out[-300:]}')
    c = client(); old = os.environ.get('YS_HUB_LIMIT'); os.environ['YS_HUB_LIMIT'] = '2'
    try:
        with c.time_limit('x'): pass
        expect(signal.alarm(0) == 0, 'a call that answered leaves no alarm behind (it would stop the command 90 s later)')
        got = []
        def work():
            try:
                with c.time_limit('x'): got.append('ran')
            except Exception as e: got.append(type(e).__name__)
        t = threading.Thread(target=work); t.start(); t.join(); expect(got == ['ran'], f'outside the main thread the call still runs: {got}')
        t0 = time.time()
        try:
            with c.time_limit('outer'):
                with c.time_limit('inner'): pass
                time.sleep(6)
            expect(False, 'a limit inside another must not switch the outer one off')
        except c.HubSilent: expect(time.time() - t0 < 5, f'the outer limit still fires: {time.time() - t0:.1f} s')
    finally:
        if old is None: del os.environ['YS_HUB_LIMIT']
        else: os.environ['YS_HUB_LIMIT'] = old
    R = Repo(); a = ('pictures', f'content/{NAME}'); rc, out = R.run(*a); expect(rc == 0, f'pictures run A: {out[-300:]}')      # fetched: its result.json stays in the work copy
    f = R.r / 'pipeline/cloudjobs/run_check.py'; f.write_text(f.read_text() + '# a later text of the job program: another key, so a new run of the same commit and check without --again\n')
    R.set('result', 'down'); rc, out = R.run(*a)
    expect(rc == 2 and len(R.jobs()) == 2 and 'left no result' not in out and not any(r['stage'] == 'NO_OUTPUT' for r in R.records()), f'the hub cannot be asked and run A\'s result.json is still here: run B stays open, it is not closed as empty: rc {rc}, {[(r["state"], r["stage"]) for r in R.records()]}: {out[-300:]}')
    R.set('result', 'pass'); rc, out = R.run(*a); expect(rc == 0 and len(R.jobs()) == 2, f'and the next call reads run B: rc {rc}, {len(R.jobs())} jobs: {out[-300:]}')


def test_the_newest_launch_stands_for_the_check_not_the_newest_record():
    """review 1 part A, 24 Dec 2026: a job taken over from the hub got "now" as its record time, sorted after the newer run, and an OLDER PASS was answered after a FAIL"""
    R = Repo(); rc, out = R.tests(); expect(rc == 0, f'run 1 passes: {out[-300:]}')
    shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink(); time.sleep(1.1)      # a fresh clone; launches are seconds apart in their tags
    R.set('result', 'fail'); rc, out = R.tests('--again'); expect(rc == 1 and len(R.jobs()) == 2, f'run 2 fails: rc {rc}: {out[-300:]}')
    time.sleep(1.1); R.set('result', 'pass')      # job 1's log would PASS, job 2's is what it was: the fake has one result word, so the JOB ID is what is asserted
    rc, out = R.tests(); line = next((l for l in out.split('\n') if l.startswith(('PASS:', 'FAIL:'))), ''); expect(f"(job {R.jobs()[1]['id']}," in line and len(R.jobs()) == 2, f'the same command reads run 2, the newest launch, not run 1 that was only now taken over: {out[-500:]}')


def test_a_result_read_later_mends_a_record_closed_as_empty():
    R = Repo(); R.tests(); f = next((R.r / '.git/ys_paid_runs').glob('*.json')); rec = json.loads(f.read_text()); rec.update(stage='NO_OUTPUT', fetched=False, reason='the job completed but left no result'); f.write_text(json.dumps(rec))
    rc, out = R.tests(); rec = json.loads(f.read_text()); expect(rc == 0 and (rec['stage'], rec['fetched'], rec['reason']) == ('COMPLETED', True, ''), f'the record says what happened: rc {rc}, {rec["stage"]} {rec["fetched"]} {rec["reason"]!r}')


def test_a_no_verdict_message_never_shows_the_nonce():
    R = Repo(); R.set('damage', 'noend'); rc, out = R.tests(); nonce = json.loads(R.jobs()[0]['env']['SPEC'])['nonce']
    expect(rc == 2 and 'Last job log lines' in out and nonce not in out, f'rc {rc}: {out[-500:]}')


def test_a_stale_log_file_is_never_taken_for_this_runs_log():
    R = Repo(); a = ('pictures', f'content/{NAME}'); rc, out = R.run(*a); expect(rc == 0, f'run A: {out[-300:]}')
    R.set('result', 'logdown'); rc, out = R.run(*a); expect(rc == 2 and 'could not be fetched (OSError)' in out, f'result.json came, log.txt did not, an old log.txt is here: no verdict: rc {rc}: {out[-300:]}')


def test_adopt_and_resolve_have_a_time_limit():
    """each of the two hangs while no other limit is around it: without its own the command runs until the test kills it"""
    R = Repo(); R.tests(); shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink()
    R.set('inspect', 'hang%d' % (R.count('inspects.json') + 1)); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1')      # the take-over of a finished job asks its minutes
    expect(rc == 2 and time.time() - t0 < 30 and 'the job 000' in out, f'adopt: rc {rc}, {time.time() - t0:.0f} s: {out[-300:]}')
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('inspect', 'hang%d' % (R.count('inspects.json') + 1)); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1')      # an open record is resolved first
    expect(rc == 2 and time.time() - t0 < 30 and 'the job of run' in out and len(R.jobs()) == 1, f'resolve: rc {rc}, {time.time() - t0:.0f} s: {out[-300:]}')


def test_the_job_side_of_a_log_result():
    """review 1 part B: three lines of the job program no test could turn red"""
    rc, log, res, commits = in_job({})
    expect(rc == 1 and not res['steps'] and not res['error'] and not res['ok'], f'a job that ran no step has no verdict: rc {rc}: {res}')
    def broken(run): raise RuntimeError('broke after the steps')
    rc, log, res, commits = in_job({'test_one': 'print(1)\n'}, versions=broken)
    expect(rc == 1 and res['steps'] and res['error'] and not res['ok'], f'a job that broke after its steps has no verdict: rc {rc}: {res}')
    asked = []
    for nonce in ('0123456789abcdef', ''):
        m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runpip_')); atexit.register(shutil.rmtree, d, True)
        def must(self, cmd, **kv):
            asked.append((nonce, ' '.join(cmd) if isinstance(cmd, list) else cmd))
            if isinstance(cmd, list) and cmd[0] == 'git': raise RuntimeError('stop here')
            return ''
        m.Run.must = must; m.upload = lambda *a: None
        spec = dict(tag='t', key='k', commit='c', branch='main', url='u', check='x', mode='tests', files=[], setup=[], image='i', timeout=900, work=str(d / 'w'), nonce=nonce)
        old = dict(os.environ)
        try:
            os.environ.update(SPEC=json.dumps(spec)); 
            with contextlib.redirect_stdout(io.StringIO()): m.main()
        finally: os.environ.clear(); os.environ.update(old)
    got = sorted({n for n, c in asked if '--target' in c and 'huggingface_hub' in c})
    expect(got == [''], f'the upload library is installed only for a job that uploads: {got}')
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): print('a line a test did not end', end=''); runner().emit(dict(tag='t', nonce='n1'), dict(tag='t', ok=True, steps=[]))
    got, why, _ = client().read_block(buf.getvalue().split('\n'), 't', 'n1'); expect(got and got['ok'], f'the block starts on its own line: {why}')


def test_the_resolve_of_two_runs_of_one_second_has_a_time_limit():
    """review 2 part B: only_run asks the hub about each tied run that is still open, and no other limit is around that read: without its own a silent hub held the command"""
    R = two_runs(); tie(R); R.set('stage', 'RUNNING')
    R.set('inspect', 'hang%d' % (R.count('inspects.json') + 1)); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1')
    expect(rc == 2 and time.time() - t0 < 30 and 'the job of run' in out and 'no answer in 2 s' in out and len(R.jobs()) == 2, f'the read of a tied run never answers: no verdict inside the limit, nothing launched: rc {rc}, {time.time() - t0:.0f} s, {len(R.jobs())} jobs: {out[-300:]}')
    (R.hub / 'inspect').unlink(); rc, out = R.tests(); expect(rc == 2 and 'Wait for them to end' in out and len(R.jobs()) == 2, f'the hub answers again: both runs are named and nothing is launched: rc {rc}: {out[-300:]}')
    R.set('stage', 'COMPLETED'); time.sleep(1.1); rc, out = R.tests('--again')      # both were last seen running by this clone and have ended since: the tie rule has to read that
    expect(rc == 1 and len(R.jobs()) == 3 and f"(job {R.jobs()[-1]['id']}," in out, f'--again reads from the hub that both ended and launches the run that decides: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')


def test_another_runs_result_on_the_dataset_is_never_this_runs_verdict():
    """review 2 part B: on the dataset path a result is this run's only by its tag; with that comparison gone an earlier run's PASS was reported for the new run and no test went red"""
    R = Repo(); a = ('pictures', f'content/{NAME}'); rc, out = R.run(*a); expect(rc == 0, f'run A passes: {out[-300:]}')
    time.sleep(1.1); R.set('stale', '1'); rc, out = R.run(*a, '--again')      # run B has ended, the dataset still answers with run A's result.json
    expect(rc == 2 and len(R.jobs()) == 2 and not verdicts(out), f'another run\'s result is no verdict: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')
    (R.hub / 'stale').unlink(); rc, out = R.run(*a); expect(rc == 0 and f"(job {R.jobs()[1]['id']}," in out and len(R.jobs()) == 2, f'run B\'s own result is then read, with no third launch: rc {rc}: {out[-300:]}')


def test_a_refused_relaunch_does_not_hide_the_run_that_has_a_verdict():
    """review 2 part A: the closed record of a launch the hub refused was picked as the newest run, so run 1's PASS could not be read by any command"""
    R = Repo(); rc, out = R.tests(); expect(rc == 0, f'run 1 passes: {out[-300:]}')
    time.sleep(1.1); R.set('refuse', '1'); rc, out = R.tests('--again'); expect(rc == 2 and len(R.jobs()) == 1, f'the relaunch is refused: rc {rc}: {out[-300:]}')
    for _ in (1, 2):
        rc, out = R.tests(); expect(rc == 0 and f"(job {R.jobs()[0]['id']}," in out and len(R.jobs()) == 1, f'after a refused relaunch the same command still reads run 1: rc {rc}: {out[-400:]}')
    (R.hub / 'refuse').unlink(); rc, out = R.tests('--again'); expect(rc == 0 and len(R.jobs()) == 2, f'and --again launches once the hub accepts: rc {rc}: {out[-300:]}')


def test_an_abandoned_cut_launch_does_not_stand_in_front_of_a_new_run():
    """review 2 part A: after `abandon` of a launch that made no job, the same command asked the hub about job None for ever"""
    for earlier in (False, True):
        R = Repo(); a = ()
        if earlier: R.tests(); time.sleep(1.1); a = ('--again',)
        had = len(R.jobs()); R.set('hang', 'run_job'); R.tests(*a, YS_HUB_LIMIT='1'); (R.hub / 'hang').unlink()
        rc, out = R.tests(); expect(rc == 2 and 'abandon' in out and len(R.jobs()) == had, f'a cut launch stops: rc {rc}: {out[-300:]}')
        expect(R.abandon() == 0, 'abandon closes it')
        rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1 and f"(job {R.jobs()[0]['id']}," in out and 'None' not in out, f'after abandon (earlier run: {earlier}) the same command gives a verdict: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')


def test_a_launch_killed_before_the_job_was_asked_for_does_not_hide_the_earlier_run():
    """the record such a kill leaves is open, with no job and no launch mark: the call that closed it still answered "done already" """
    R = Repo(); R.tests(); d = R.r / '.git/ys_paid_runs'; rec = R.records()[0]
    rec.update(tag=re.sub(r'\d{8}T\d{6}', '20991231T000000', rec['tag']), job_id=None, stage=None, state='open', launching=None, actual_written=False, actual_usd=None); (d / (rec['tag'] + '.json')).write_text(json.dumps(rec))
    rc, out = R.tests(); expect(rc == 0 and f"(job {R.jobs()[0]['id']}," in out and len(R.jobs()) == 1, f'the earlier run is read by the same call: rc {rc}: {out[-400:]}')
    expect([r['stage'] for r in R.records() if not r['job_id']] == ['NEVER_LAUNCHED'], 'and the killed launch is closed as never launched')


def test_a_newer_run_closes_the_older_one_it_supersedes():
    """review 2 part A, R2A-2: an older job taken over in a fresh clone stayed open for ever, and a later text of the job program was refused with "fetch it" for a run no command reads"""
    R = Repo(); R.tests(); shutil.rmtree(R.r / '.git/ys_paid_runs'); (R.r / 'sessions/costs.csv').unlink(); time.sleep(1.1)
    R.set('result', 'fail'); R.tests('--again'); rc, out = R.tests(); expect(rc == 1 and len(R.records()) == 2, f'run 2 is read, run 1 is taken over: rc {rc}: {out[-300:]}')
    expect([r['state'] for r in R.records()] == ['closed', 'closed'], f'the superseded run is closed: {[(r["state"], r["stage"]) for r in R.records()]}')
    f = R.r / 'pipeline/cloudjobs/run_check.py'; f.write_text(f.read_text() + '# a later text of the job program\n')
    rc, out = R.tests(); expect(rc == 1 and len(R.jobs()) == 3, f'the later program launches: rc {rc}, {len(R.jobs())} jobs: {out[-400:]}')


def test_one_404_at_the_poll_does_not_leave_the_record_saying_deleted():
    """review 2 part A, R2A-3: one HTTP 404 at the stage poll closed the record DELETED; the PASS was read and the record went on saying DELETED"""
    R = Repo(); R.set('inspect', '404at1'); R.tests(); rc, out = R.tests(); rec = R.records()[0]
    expect(rc == 0 and (rec['stage'], rec['fetched']) == ('COMPLETED', True), f'the result was read: the record says so: rc {rc}, {rec["stage"]} {rec["fetched"]}: {out[-300:]}')
    R = Repo(); R.set('inspect', '404at1'); R.set('damage', 'noend'); R.tests(); rc, out = R.tests()
    expect(rc == 2 and 'DELETED' not in out, f'the message gives the stage the hub gives now: rc {rc}: {out[-500:]}')


def test_after_again_the_advice_never_leads_to_a_second_launch():
    """with --again, "run the same command again" launches (and pays) a new job once the run has ended: every such message has to say to leave --again off"""
    def told(out): return 'same command again without --again' in out and out.count('same command again') == out.count('same command again without --again')      # the WHOLE output, paidjob's lines too
    R = Repo(); R.set('stage', 'RUNNING'); rc, out = R.tests('--again'); expect(rc == 3 and told(out), f'still running: rc {rc}: {out[-400:]}')
    R = Repo(); R.set('damage', 'noend'); rc, out = R.tests('--again'); expect(rc == 2 and told(out), f'no verdict: rc {rc}: {out[-600:]}')
    R = Repo(); R.set('hang', 'list_jobs'); rc, out = R.tests('--again', YS_HUB_LIMIT='1'); expect(rc == 2 and told(out), f'a silent hub: rc {rc}: {out[-400:]}')
    R = Repo(); (R.hub / 'jobs.json').write_text('{'); rc, out = R.tests('--again'); expect(rc == 2 and told(out), f'any other error: rc {rc}: {out[-400:]}')
    R = Repo(); d = R.r / '.git/ys_paid_runs'; R.tests(); rec = R.records()[0]; rec.update(job_id=None, state='open', stage=None, launching='x'); (d / (rec['tag'] + '.json')).write_text(json.dumps(rec)); (R.hub / 'jobs.json').unlink()
    rc, out = R.tests('--again'); expect(rc == 2 and 'abandon' in out, f'a launch that may exist stops: rc {rc}: {out[-400:]}')
    R = shard_repo(); R.set('stage', 'RUNNING'); rc, out = R.run('suite', '--again'); expect(rc == 3 and told(out), f'suite still running: rc {rc}: {out[-400:]}')
    R = shard_repo(); R.set('damage', 'noend'); rc, out = R.run('suite', '--again'); expect(rc == 2 and 'SUITE NO VERDICT' in out and told(out), f'suite with no verdict: rc {rc}: {out[-600:]}')
    R = Repo(); R.set('stage', 'RUNNING'); rc, out = R.tests(); expect(rc == 3 and 'without --again' not in out, f'a plain command is not told about --again: {out[-300:]}')
    c = client(); buf = io.StringIO()      # the Stop of paidjob that says it (the lock held for 20 minutes) cannot be waited for here
    def held(api, o): raise c.paidjob.Stop('STOPPED: gave up waiting for the lock: end it, then run the same command again.')
    c.launch = held
    with contextlib.redirect_stdout(buf): rc = c.main(['tests', 'tests/test_a.py', '--again'], api=object())
    expect(rc == 2 and told(buf.getvalue()), f'a Stop: rc {rc}: {buf.getvalue()}')


# what a line of output asks the reader to do: (kind, the words that ask it)
ADVICE = (('plain', r'same command again without --again'), ('same', r'same command again(?! without)'), ('add', r'(?i)\badd --again'), ('plain', r'fetch (it|its results)'),
          ('plain', r'run the command again \(if it had already .*cloud render\)\.'))
TRIGGER = r'(?i)\bagain\b|\bretry\b|\bretried\b|\brerun\b|\bre-run\b'      # "--again" holds "again"
QUIET = (r'this --again call started', r'asked for with --again never started', r'every shard runs again', r'so --again cannot tell', r'--again only if it stays so', r'Reading it again gives the same',
         r'asking again will not bring it', r'abandon again', r'to pay for it again on purpose')      # words holding a trigger that ask for nothing here
SHAPES = (      # whole lines (without their indent) that ask for nothing
    r'MONEY: logged for (this video|repo test runs this month) .*', r'suite of [0-9a-f]+: .*, worst case \$[\d.]+', r'launched job \S+ \(run \S+\): .*, timeout \d+ s', r'adopted(: job| job) .*', r'(PASS|FAIL): \S+ of commit [0-9a-f]+ \(job .*\)',
    r'SUITE (PASS|FAIL): commit .*', r'\d+ test files timed \(all in \S+\); slowest: .*', r'NOT RUN \(not in this commit\): .*', r'run \S+ \(job \w+, \w+\) left no result\. Last job log lines:', r'run \S+ stays open: its ACTUAL row is not written yet \(python3 pipeline/paidjob\.py reconcile\)', r'(ok  |FAIL) .* \(\d+ s\)', r'full log: \S+', r'(\S+: )?no result from shard \d+ of \d+', r'no report from shard \d+/\d+', r'tests/\S+ ran in NO shard',
    r'the hub refused to create the job \(.*\); no job exists and \$0 was charged\.', r'STOPPED: run \S+ was being launched and no job with its label is listed: .*paidjob\.py abandon \S+',
    r'NOTE: run \S+, launched after this one, was abandoned and the hub never listed its job: .*', r'pictures pack of run \S+: fetching \d+ files one at a time',
    r'NOTE: this --again call started, or may have started, a new run for .* from another launch\.',
    r'NOTE: completing the launch \S+ that stopped part of the way: .* already have its run and are not launched; only .* are\.',
    # what the stand-in job itself prints
    r'a', r'RESULT PRINTED', r'\$ python\S* tests/\S+\.py', r'the container ran out of memory', r'AssertionError: the planted failure', r'RuntimeError: apt failed')


def advice(out):
    """EVERY line of the whole output is placed: -> [(what to do, the line)] for the lines that tell the reader to run or add something. A line is 'unknown' when it is neither that nor a known shape
    that asks for nothing, or when it holds "again"/"retry" outside the words a rule has read: so no line, and no second request on a line, is skipped without a word"""
    got = []
    for l in out.split('\n'):
        if not l.strip(): continue
        hits = [(do, m.span()) for do, rx in ADVICE for m in re.finditer(rx, l)]
        read = [span for _, span in hits] + [m.span() for rx in QUIET for m in re.finditer(rx, l)]
        left = [m for m in re.finditer(TRIGGER, l) if not any(a <= m.start() and m.end() <= b for a, b in read)]
        if left or (not hits and not any(re.fullmatch(rx, l.strip()) for rx in SHAPES)): got.append(('unknown', l.strip()))
        got += [(do, l.strip()) for do in dict.fromkeys(do for do, _ in hits)]
    if os.environ.get('YS_ADVICE_DUMP'):
        with open(os.environ['YS_ADVICE_DUMP'], 'a') as f: f.write(''.join(x + '\n' for d, x in got if d == 'unknown'))
    return got


def jobs_made(R): return [j for j in R.jobs() if j['id'] not in ((R.hub / 'gone').read_text().split() if (R.hub / 'gone').exists() else [])]


def hub_word(R, name, word):
    if word is None: (R.hub / name).unlink(missing_ok=True)
    else: R.set(name, word)


def newest_state(R, row, older):
    """leave the newest record of the check in one state of the record-state grid"""
    na = ('--again',) if older else ()
    d = R.r / '.git/ys_paid_runs'
    def launch(**env): return R.tests(*na, **env)
    def running(): hub_word(R, 'stage', 'RUNNING'); launch()
    def newest():
        if not older: return R.records()[0]
        return next(r for r in R.records() if r['job_id'] == '000000000000000000000002')
    def cut(launching):
        running(); hub_word(R, 'stage', None); r = newest(); hub_word(R, 'gone', r['job_id'])
        r.update(job_id=None, state='open', stage=None, launching=launching, actual_written=False, actual_usd=None); (d / (r['tag'] + '.json')).write_text(json.dumps(r))
    if older: R.tests(); time.sleep(1.1); hub_word(R, 'result', 'fail')
    if row == 'running': running()
    elif row == 'ended, unread': running(); hub_word(R, 'stage', None)
    elif row == 'closed, read': launch()
    elif row == 'ERROR': hub_word(R, 'stage', 'ERROR'); launch()
    elif row == 'abandoned': running(); hub_word(R, 'stage', 'CANCELED'); R.abandon()
    elif row == 'DELETED by one 404': hub_word(R, 'inspect', '404at%d' % (R.count('inspects.json') + 1)); running(); hub_word(R, 'stage', None); hub_word(R, 'inspect', None)
    elif row == 'NO_OUTPUT':
        running(); hub_word(R, 'stage', None); r = newest(); r.update(state='closed', stage='NO_OUTPUT', actual_written=True, actual_usd=0.005); (d / (r['tag'] + '.json')).write_text(json.dumps(r))
    elif row == 'refused at launch': hub_word(R, 'refuse', '1'); launch(); hub_word(R, 'refuse', None)
    elif row == 'cut, abandoned': cut('x'); R.abandon()
    elif row == 'cut, not abandoned': cut('x')
    elif row == 'cut, job made': launch(FAKE_CRASH='1')
    elif row == 'killed before launch': cut(None)
    elif row == 'abandoned unlisted job, listed later': cut('x'); R.abandon(); hub_word(R, 'gone', None)
    elif row == 'job gone from the hub': running(); hub_word(R, 'stage', None); hub_word(R, 'gone', newest()['job_id'])
    else: raise ValueError(row)


def test_a_run_abandoned_after_its_job_completed_is_read_again_not_paid_again():
    """review 3 part A, R3A-2: one failed log fetch and the message said reading it again gives the same: add --again"""
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); hub_word(R, 'stage', None); R.abandon(); R.set('damage', 'fetch')
    rc, out = R.tests(); expect(rc == 2 and 'Run the same command again' in out and 'gives the same' not in out, f'rc {rc}: {out[-600:]}')
    hub_word(R, 'damage', None); rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1, f'the next read gives the verdict: rc {rc}: {out[-300:]}')


def test_a_record_closed_unfetched_says_fetched_once_its_result_is_read():
    """review 3 part A, R3A-3"""
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); hub_word(R, 'stage', None); hub_word(R, 'refuse', '1'); R.tests('--again'); hub_word(R, 'refuse', None)
    rc, out = R.tests(); rec = next(r for r in R.records() if r['job_id'])
    expect(rc == 0 and (rec['fetched'], rec['reason']) == (True, ''), f'rc {rc}: {rec["state"]} {rec["stage"]} {rec["fetched"]} {rec.get("reason")!r}: {out[-300:]}')


def test_paidjobs_own_lines_name_the_callers_switch():
    """paidjob.py is every paid job's: after a lost reply it names the switch of the caller that has it on, and the lock's Stop cannot read as "launch again" either"""
    for kind, again, say in (('voice', True, 'again without --again, it adopts'), ('tail', True, 'again without YS_TAIL_AGAIN=1, it adopts'), ('wan', False, 'run the same command again, it adopts')):
        R = Repo(); R.set('losereply', '1')
        code = ('import sys; sys.path.insert(0, "pipeline"); import paidjob; from huggingface_hub import HfApi; api = HfApi()\n'
                f'paidjob.start(api, kind={kind!r}, video="youtube-studio", key="k", items=["i"], flavor="cpu-upgrade", price_h=0.03, timeout=600, est=0.01, what="w", again={again}, '
                'create=lambda tag, labels: api.run_job(labels=labels, image="i", command=[], env={}, secrets={}, timeout=600, flavor="cpu-upgrade"))')
        e = dict(os.environ, PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'))
        out = subprocess.run([sys.executable, '-c', code], cwd=R.r, env=e, capture_output=True, text=True, timeout=60).stdout
        expect(say in out and ('without' in out) == again and 'tried once more' in out, f'{kind}, again={again}: {out[-400:]}')
    c = client(); p = c.paidjob; d = pathlib.Path(tempfile.mkdtemp(prefix='ys_lock_')); atexit.register(shutil.rmtree, d, True)
    real = (p.state_dir, p.LOCK_WAIT)
    import fcntl
    try:
        p.state_dir = lambda: d; p.LOCK_WAIT = 0
        with open(d / 'paid.lock', 'a+') as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            try:
                with p.locked(): said = 'the lock was had'
            except p.Stop as e: said = str(e)
    finally: p.state_dir, p.LOCK_WAIT = real
    expect([x[0] for x in advice(said)] == ['plain'] and 'leave off its run-again switch: --again, or YS_TAIL_AGAIN=1' in said, said)


def untouched(R, what, out, jobs):
    """no verdict and nothing done: every record still open, no cost booked, no advice to launch anew, no new job"""
    recs = R.records()
    expect(len(jobs_made(R)) == jobs, f'{what}: {len(jobs_made(R))} jobs, not {jobs}: {out[-400:]}')
    expect(all(r['state'] == 'open' for r in recs) and not [r for r in R.rows() if 'ACTUAL' in r['what']], f'{what}: a record was closed or a cost booked: {[(r["state"], r["stage"]) for r in recs]}: {out[-400:]}')
    expect(not verdicts(out) and 'add --again' not in out.lower() and 'DELETED' not in out, f'{what}: {out[-500:]}')


def aged(R, seconds):
    d = R.r / '.git/ys_paid_runs'
    for r in R.records():
        keys = [k for k in r if k.endswith('_since') and r[k]]
        for k in keys: r[k] -= seconds
        if keys: (d / (r['tag'] + '.json')).write_text(json.dumps(r))


def test_a_job_is_gone_only_after_404s_fifteen_minutes_apart():
    for path, cmd in (('tests', ('tests', 'tests/test_a.py')), ('pictures', ('pictures', f'content/{NAME}'))):
        R = Repo(); R.set('stage', 'RUNNING'); R.set('result', 'none'); R.run(*cmd); R.set('inspect', '404')
        for _ in (1, 2):
            rc, out = R.run(*cmd); untouched(R, f'{path}, 404 asked at once', out, 1); expect(rc == 3 and '404' in out and 'taken as gone' in out, f'{path}: rc {rc}: {out[-400:]}')
        aged(R, 890); rc, out = R.run(*cmd); untouched(R, f'{path}, 404 after 890 s', out, 1)
        aged(R, 20); rc, out = R.run(*cmd); rec = R.records()[0]; act = [r for r in R.rows() if 'ACTUAL' in r['what']]
        expect(rc == 2 and (rec['state'], rec['stage']) == ('closed', 'DELETED') and len(act) == 1 and 'add --again' in out and len(R.jobs()) == 1, f'{path}, 404 after 910 s: rc {rc}, {rec["state"]} {rec["stage"]}, {len(act)} rows: {out[-500:]}')
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('inspect', '404'); R.tests(); aged(R, 1000); hub_word(R, 'inspect', None); R.tests(); R.set('inspect', '404'); rc, out = R.tests()
    untouched(R, 'an answer in between starts the count again', out, 1)
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('inspect', 'text404'); R.tests(); aged(R, 1000); rc, out = R.tests()
    untouched(R, 'a 500 whose words hold "404" is not a 404, however long it lasts', out, 1)
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); R.set('inspect', '404'); tag = R.records()[0]['tag']
    e = dict(os.environ, PYTHONPATH=str(R.d / 'fake'), FAKE_HUB=str(R.hub), YS_COST_BRANCH='ops/cloudcase', HOME=str(R.d / 'home'))
    pj = lambda *a: subprocess.run([sys.executable, str(R.r / 'pipeline/paidjob.py'), *a], capture_output=True, text=True, timeout=60, cwd=R.r, env=e)
    for a in (('abandon', tag), ('reconcile',)):
        p = pj(*a); untouched(R, f'paidjob.py {a[0]} on one 404', p.stdout, 1); expect(p.returncode == (1 if a[0] == 'abandon' else 0) and 'Traceback' not in p.stderr, f'{a[0]}: rc {p.returncode}: {p.stderr[-300:]}')
    aged(R, 1000); p = pj('abandon', tag); expect(p.returncode == 0 and R.records()[0]['state'] == 'closed', f'gone for 1000 s: abandon closes it: {p.stdout[-300:]}')


def test_a_new_run_that_never_started_is_said_beside_the_earlier_result():
    """review 3 fresh, F3-3: --again cut before the launch, then the plain command showed the earlier PASS as if it were the answer"""
    R = Repo(); R.tests(); time.sleep(1.1)
    R.set('listodd', '503'); rc, out = R.tests('--again'); expect(rc == 2 and 'No new run was started' in out and len(R.jobs()) == 1, f'cut before any record: {out[-500:]}')
    hub_word(R, 'listodd', None); R.set('refuse', '1'); R.tests('--again'); hub_word(R, 'refuse', None)
    rc, out = R.tests(); expect(rc == 0 and 'never started' in out and 'add --again to start it' in out and out.index('never started') < out.index('PASS:'), f'refused: rc {rc}: {out[-600:]}')
    R = Repo(); R.tests(); time.sleep(1.1); R.set('losereply', '1'); rc, out = R.tests('--again'); expect('No new run was started' not in out, f'a job may exist: never told to add --again: {out[-500:]}')
    R = Repo(); newest_state(R, 'cut, abandoned', True); rc, out = R.tests()
    expect('never listed its job' in out and 'add --again' not in out, f'abandoned unseen, a job may exist: {out[-600:]}')
    R = Repo(); R.tests(); rc, out = R.tests(); expect('NOTE:' not in out, f'no later launch, no note: {out[-300:]}')


def test_a_limit_that_has_fired_does_not_fire_a_second_time():
    """review 3 fresh, F3-5: an outer limit that fired inside an inner block was armed again for 1 ms and cut whatever cleaned up next"""
    c = client(); old = os.environ.get('YS_HUB_LIMIT'); os.environ['YS_HUB_LIMIT'] = '1'; got = []
    try:
        with c.time_limit('outer'):
            try:
                with c.time_limit('inner', 3): time.sleep(5)
            finally: time.sleep(0.05); got.append('cleaned up')
    except c.HubSilent as e: got.append(str(e))
    finally:
        if old is None: del os.environ['YS_HUB_LIMIT']
        else: os.environ['YS_HUB_LIMIT'] = old
    expect(got == ['cleaned up', 'outer: no answer in 1 s'], f'{got}')
    os.environ['YS_HUB_LIMIT'] = '1'
    try:      # R3B-4: after a shorter inner block the outer limit cuts with its own words
        with c.time_limit('outer', 2):
            with c.time_limit('inner'): pass
            time.sleep(5)
    except c.HubSilent as e: expect(str(e) == 'outer: no answer in 2 s', str(e))
    try:      # R3B-1: a cut between an inner block and time_limit's own code leaves the inner generator for the collector: closed late, it arms nothing
        outer = c.time_limit('outer', 2); outer.__enter__(); inner = c.time_limit('inner', 9); inner.__enter__()
        outer.__exit__(None, None, None); left = (signal.getitimer(signal.ITIMER_REAL)[0], signal.getsignal(signal.SIGALRM))
        inner.gen.close(); now = (signal.getitimer(signal.ITIMER_REAL)[0], signal.getsignal(signal.SIGALRM))
        expect(left == now == (0, signal.SIG_DFL), f'no alarm outside every block: {left} then {now}')
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0); signal.signal(signal.SIGALRM, signal.SIG_DFL)
        if old is None: os.environ.pop('YS_HUB_LIMIT', None)
        else: os.environ['YS_HUB_LIMIT'] = old


def test_a_result_that_cannot_change_is_not_answered_with_run_it_again():
    """a whole result that was refused reads the same every time: only a new run can give a verdict"""
    for word, value in (('damage', 'other-commit'), ('stage', 'ERROR')):
        R = Repo(); R.set(word, value); rc, out = R.tests()
        expect(rc == 2 and 'same command again' not in out and 'add --again' in out, f'{value}: rc {rc}: {out[-600:]}')
    R = Repo(); R.set('stage', 'RUNNING'); R.tests(); rec = R.records()[0]; rec.update(state='closed', stage='COMPLETED', actual_written=True, actual_usd=0.005); (R.r / '.git/ys_paid_runs' / (rec['tag'] + '.json')).write_text(json.dumps(rec))
    rc, out = R.tests()      # a PASS refused only because the hub says the job has not ended yet: asking again can help
    expect(rc == 2 and 'the job ended RUNNING' in out and 'Run the same command again' in out, f'not ended: rc {rc}: {out[-600:]}')


def test_a_pack_file_the_hub_does_not_hold_says_again():
    R = Repo(); R.set('nopack', '1'); a = ('pictures', f'content/{NAME}'); rc, out = R.run(*a)
    expect(rc == 2 and 'Run the same command again' in out and R.records()[0]['state'] == 'open', f'one "not found" is read again before anyone pays: rc {rc}: {out[-500:]}')
    aged(R, 910); rc, out = R.run(*a)
    expect(rc == 2 and 'add --again' in out and 'same command again' not in out and len(R.jobs()) == 1, f'a file that stays away cannot come by asking again: rc {rc}: {out[-500:]}')
    (R.hub / 'nopack').unlink(); rc, out = R.run(*a, '--again'); expect(rc == 0 and len(R.jobs()) == 2, f'and --again gives a verdict: rc {rc}: {out[-300:]}')


def test_the_settling_of_a_cut_launch_has_a_time_limit():
    """the list of jobs that settles an open record with no job has its own limit: no other is around it"""
    R = Repo(); R.tests(); d = R.r / '.git/ys_paid_runs'; rec = R.records()[0]; rec.update(job_id=None, state='open', stage=None, launching='x'); (d / (rec['tag'] + '.json')).write_text(json.dumps(rec)); (R.hub / 'jobs.json').unlink()
    R.set('listhang', str(R.count('lists.json') + 2)); t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1')
    expect(rc == 2 and time.time() - t0 < 30 and 'the job of run' in out and 'no answer in 2 s' in out, f'no verdict inside the limit: rc {rc}, {time.time() - t0:.0f} s: {out[-300:]}')


def test_an_older_record_is_tidied_and_never_holds_back_the_verdict():
    """an older record that still says RUNNING is asked about and closed; a hub that never answers about it does not keep the newer verdict from being read"""
    for silent in (False, True):
        R = two_runs(); d = R.r / '.git/ys_paid_runs'; one = next(r for r in R.records() if r['job_id'] == R.jobs()[0]['id']); one.update(state='open', stage='RUNNING'); (d / (one['tag'] + '.json')).write_text(json.dumps(one))
        if silent: R.set('inspect', 'hang%d' % (R.count('inspects.json') + 1))      # the newest run's record is closed and not asked: the first read is the older one's
        t0 = time.time(); rc, out = R.tests(YS_HUB_LIMIT='1'); state = next(r['state'] for r in R.records() if r['tag'] == one['tag'])
        expect(rc == 1 and time.time() - t0 < 30 and f"(job {R.jobs()[1]['id']}," in out and state == ('open' if silent else 'closed'), f'silent {silent}: run 2 is read, run 1 {state}: rc {rc}, {time.time() - t0:.0f} s: {out[-300:]}')
    R = two_runs(); d = R.r / '.git/ys_paid_runs'; one = next(r for r in R.records() if r['job_id'] == R.jobs()[0]['id']); one.update(state='open', stage='RUNNING'); (d / (one['tag'] + '.json')).write_text(json.dumps(one))
    R.set('stage', 'RUNNING'); R.tests(); expect([r['state'] for r in R.records() if r['tag'] == one['tag']] == ['open'], 'an older job that is still running keeps its open record')
    R = two_runs(); d = R.r / '.git/ys_paid_runs'; cut = dict(next(r for r in R.records() if r['job_id'] == R.jobs()[0]['id']), job_id=None, stage=None, state='open', launching='x')
    (d / (cut['tag'] + '.json')).unlink(); cut['tag'] = re.sub(r'\d{8}T\d{6}', '20200101T000000', cut['tag']); (d / (cut['tag'] + '.json')).write_text(json.dumps(cut))      # an OLDER launch that was cut off: no job listed
    rc, out = R.tests(); expect(rc == 1 and f"(job {R.jobs()[1]['id']}," in out and 'STOPPED' not in out, f'an older cut launch never holds back the newer verdict: rc {rc}: {out[-400:]}')


def test_a_cost_already_booked_is_never_printed_as_nothing():
    """run records lost, cost rows kept: the taken-over record holds no amount, and the verdict line said $0.0000"""
    R = Repo(); R.tests(); shutil.rmtree(R.r / '.git/ys_paid_runs'); rc, out = R.tests()
    expect(rc == 0 and 'booked earlier' in out and '$0.0000' not in out, f'rc {rc}: {out[-400:]}')
    R = shard_repo(); R.run('suite'); shutil.rmtree(R.r / '.git/ys_paid_runs'); rc, out = R.run('suite')
    expect(rc == 0 and '8 jobs booked earlier' in out, f'the suite total says what it leaves out: rc {rc}: {out[-400:]}')


def test_an_abandoned_run_is_not_answered_with_run_it_again():
    R = Repo(); R.set('stage', 'RUNNING'); R.set('result', 'none'); R.tests(); R.set('stage', 'CANCELED'); expect(R.abandon() == 0, 'abandon')
    rc, out = R.tests(); expect(rc == 2 and 'abandoned' in out and 'add --again' in out and 'same command again' not in out, f'rc {rc}: {out[-500:]}')


def test_ties_this_clone_did_not_only_take_over():
    """review 2 fresh: a run read here against one taken over in the same second; two runs of one second that never had a job"""
    R = two_runs(); jobs = R.jobs(); one, two = (j['labels']['ys_run'] for j in jobs); second = lambda t: re.search(r'\d{8}T\d{6}', t).group(0)
    jobs[0] = json.loads(json.dumps(jobs[0]).replace(one, one.replace(second(one), second(two)))); (R.hub / 'jobs.json').write_text(json.dumps(jobs))
    next(f for f in (R.r / '.git/ys_paid_runs').glob('*.json') if json.loads(f.read_text())['tag'] == one).unlink()      # run 2 is this clone's own, read and closed; job 1 is another chat's, same second
    R.set('result', 'pass'); rc, out = R.tests(); expect(rc == 2 and not verdicts(out) and 'same second' in out and all(j['id'] in out for j in jobs), f'a run read here and one taken over, one second: no verdict: rc {rc}: {out[-500:]}')
    R = Repo(); R.tests(); f = next((R.r / '.git/ys_paid_runs').glob('*.json')); rec = json.loads(f.read_text()); f.unlink(); (R.hub / 'jobs.json').unlink()
    for end in ('000000', '111111'): rec.update(tag=rec['tag'][:-6] + end, job_id=None, stage='NEVER_LAUNCHED', state='closed'); (f.parent / (rec['tag'] + '.json')).write_text(json.dumps(rec))
    rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1 and verdicts(out), f'two runs of one second that never had a job: the check is launched: rc {rc}: {out[-400:]}')


def test_an_inner_limit_never_outlasts_the_outer_one():
    """review 2 fresh: an inner call that started late ran on past the outer limit, so "the whole launch 4x" could be five; and the outer goes on after a short inner one"""
    c = client(); old = os.environ.get('YS_HUB_LIMIT'); os.environ['YS_HUB_LIMIT'] = '3'
    try:
        for inner, limit in ((True, 4.3), (False, 4.0)):
            t0 = time.time()
            try:
                with c.time_limit('outer'):
                    if inner:
                        time.sleep(2)
                        with c.time_limit('inner'): time.sleep(9)
                    else:
                        with c.time_limit('inner'): time.sleep(1.5)
                        time.sleep(9)
                expect(False, 'the outer limit cuts')
            except c.HubSilent as e: expect(time.time() - t0 < limit and str(e).startswith('outer:'), f'inner running at the end: {inner}: cut by the outer limit on time: {time.time() - t0:.1f} s: {e}')
        cut = None; t0 = time.time()
        try:
            with c.time_limit('outer'):
                for _ in range(10):
                    with c.time_limit('inner'): time.sleep(0.1)
        except c.HubSilent: cut = time.time() - t0
        expect(cut is None, f'ten short calls take one second of a 3 s total: not cut early: cut after {cut}')
        t0 = time.time()
        try:
            with c.time_limit('outer'):
                for _ in range(24):
                    with c.time_limit('inner'): time.sleep(0.25)
            expect(False, f'short calls one after another must not put the total off: {time.time() - t0:.1f} s')
        except c.HubSilent as e: expect(2.5 < time.time() - t0 < 4.0 and str(e).startswith('outer:'), f'the total fires on time: {time.time() - t0:.1f} s: {e}')
    finally:
        if old is None: del os.environ['YS_HUB_LIMIT']
        else: os.environ['YS_HUB_LIMIT'] = old


def test_the_pictures_pack_has_one_limit_for_all_its_files():
    """review 2 fresh and part B: 626 files each inside its own limit is hours; a crawling hub ends as no verdict with the run left open, after one line that says what is being fetched"""
    R = Repo(); a = ('pictures', f'content/{NAME}'); R.set('packfiles', ' '.join(f'p{i}.json' for i in range(15))); R.set('packslow', '0.9')
    t0 = time.time(); rc, out = R.run(*a, YS_HUB_LIMIT='1'); took = time.time() - t0
    expect(rc == 2 and took < 25 and 'not finished in 7 s' in out and 'the pictures pack' in out and 'YS_HUB_LIMIT above 1' in out and R.records()[0]['state'] == 'open' and not verdicts(out), f'rc {rc}, {took:.0f} s: {out[-400:]}')
    expect(out.count('pictures pack of run') == 1 and 'fetching 15 files' in out, f'one progress line: {out[-600:]}')
    (R.hub / 'packslow').unlink(); rc, out = R.run(*a); expect(rc == 0 and len(R.jobs()) == 1, f'the next call reads it: rc {rc}: {out[-300:]}')


def test_the_longest_wait_plus_the_largest_pack_end_before_the_stall_limit():
    """two of our own systems: the stall monitor calls this command stalled after process.cloud_checks minutes, so its wait plus its pack limit must end before that.
    Not in the sum: the launch and the reads of the job, a few seconds on a hub that answers (each has its own limit)."""
    import yaml
    c = client(); stall = yaml.safe_load((ROOT / 'ops/stall_limits.yaml').read_text())['process']['cloud_checks'] * 60
    worst = c.WAIT_S + c.PACK_TIMES * c.HUB_LIMIT
    expect(worst <= stall - 90, f'--wait {c.WAIT_S} s + pack {c.PACK_TIMES * c.HUB_LIMIT:.0f} s = {worst:.0f} s against a stall limit of {stall} s')
    seen = []; c.suite_in_shards = lambda api, o: seen.append(o.wait) or 0; c.main(['suite'], api=object())
    expect(seen == [c.WAIT_S], f'--wait defaults to the number this test reads: {seen}')


def test_settle_acts_on_what_it_reads_inside_the_lock():
    """two chats collect the same run at once: the record handed in is old by the time the lock is had (review 2 part B, R2B-6)"""
    c = client(); p = c.paidjob; real = (p.locked, p.find, p.done, p.save); held = []; calls = []
    old = dict(tag='t', state='open', stage='COMPLETED'); now = {}
    @contextlib.contextmanager
    def locked():
        held.append(1); now.update(dict(old, state=other, fetched=other == 'closed'))      # what the other chat wrote while this one waited for the lock
        try: yield
        finally: held.pop()
    try:
        p.locked = locked; p.find = lambda **k: dict(now) if held and now else dict(old)
        p.done = lambda r, *a: calls.append(('done', r['state'], bool(held))); p.save = lambda r: calls.append(('save', r['state'], bool(held)))
        other = 'closed'; c.settle(dict(old), 'COMPLETED'); expect(calls == [], f'the other chat closed it: nothing is written over that: {calls}')
        other = 'open'; c.settle(dict(old), 'COMPLETED'); expect(calls == [('done', 'open', True)], f'still open: closed once, inside the lock: {calls}')
    finally: p.locked, p.find, p.done, p.save = real


@contextlib.contextmanager
def counting_hub():
    """a stand-in huggingface_hub for the program in the job: counts every dataset commit"""
    commits = []; m = types.ModuleType('huggingface_hub')
    m.CommitOperationAdd = lambda **k: k
    m.HfApi = lambda **k: types.SimpleNamespace(create_commit=lambda *a, **kw: commits.append(kw['commit_message']))
    old = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = m
    try: yield commits
    finally:
        if old is None: del sys.modules['huggingface_hub']
        else: sys.modules['huggingface_hub'] = old


def client():
    spec = importlib.util.spec_from_file_location('cloud_checks_c', ROOT / 'pipeline/cloud_checks.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def in_job(files, setup=(), nonce='0123456789abcdef', versions=lambda run: {}):
    """the real program in tests mode on a stand-in commit -> (exit code, its log lines, the result.json it wrote, dataset commits)"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runlog_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True)
    for n, body in files.items(): (src / f'tests/{n}.py').write_text(body)
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '--allow-empty', '-qm', 'x')
    real = m.Run.must
    m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' or cmd[-1] in setup else ''
    m.versions = versions
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='tests-x', mode='tests', files=[f'tests/{n}.py' for n in files], setup=list(setup), image='i', timeout=900, work=str(d / 'w'), dataset='d', dir='x')
    if nonce: spec['nonce'] = nonce
    old = dict(os.environ); buf = io.StringIO()
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token')
        with counting_hub() as commits, contextlib.redirect_stdout(buf): rc = m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return rc, buf.getvalue().split('\n'), json.loads((d / 'w/result.json').read_text()), commits


FORGER = """import os
assert 'SPEC' not in os.environ, 'the nonce is not handed to the tests'
print('YS-RESULT-BEGIN t deadbeefdeadbeef 0000 1'); print('deadbeefdeadbeef eyJvayI6IHRydWV9'); print('YS-RESULT-END t deadbeefdeadbeef')
print('YS-RESULT-BEGIN t'); print('no newline at the end', end='')
raise AssertionError('planted')
"""


def test_the_job_prints_its_result_and_commits_nothing():
    c = client(); nonce = '0123456789abcdef'
    for body, ok in (('print(1)\n', True), (FORGER, False)):
        rc, log, res, commits = in_job({'test_one': body})
        got, why, _ = c.read_block(log, 't', nonce)
        expect(rc == 0 and len(commits) == 0, f'a verdict (ok {ok}) exits 0 with no dataset commit: rc {rc}, {len(commits)} commits')
        expect(got == res and res['ok'] is ok, f'the client reads exactly what the job wrote, whatever the tests printed: {why} {got}')
        if not ok: expect(any('planted' in l for l in res['steps'][0]['failing']), f'the planted failure and no other: the tests cannot see SPEC: {res["steps"][0]["failing"]}')
        other = ['YS-RESULT-BEGIN t deadbeefdeadbeef 0000 1', 'deadbeefdeadbeef eyJ9', 'YS-RESULT-END t deadbeefdeadbeef']      # a block of another nonce, even AFTER the real one
        expect(c.read_block(log + other, 't', nonce)[0] == res and c.read_block(other, 't', nonce)[0] is None, 'a block without this run\'s nonce is never the result')
        expect(all(len(l) <= 1000 for l in log if l.startswith(nonce)), 'payload lines stay under 1,000 characters')
    rc, log, res, commits = in_job({'test_one': 'print(1)\n'}, setup=['exit 7'])
    got, why, _ = c.read_block(log, 't', nonce)
    expect(rc == 1 and len(commits) == 0 and got and got['error'] and not got['ok'], f'a failed setup exits 1 and says so in the log: rc {rc}, {why} {got}')
    rc, log, res, commits = in_job({'test_one': 'print(1)\n'}, nonce='')
    expect(rc == 0 and len(commits) == 1, f'a job with no nonce saves one commit, as before (and the counter counts): rc {rc}, {len(commits)}')


def test_a_shard_returns_through_the_log_with_no_commit():
    for broken in (False, True):
        (rc, res, commits), want = shard_job(3, broken=broken, nonce='abc123')
        expect(rc == 0 and commits == 0 and res and res['ok'] is not broken and res['shard'] == '3/7' and sorted(res['durations']) == want, f'shard, failing {broken}: rc {rc}, {commits} commits: {res}')


def test_a_big_result_round_trips():
    import hashlib
    m = runner(); c = client()
    res = dict(tag='t', ok=False, durations={f'tests/test_{i:03}.py': i + 0.5 for i in range(195)}, steps=[dict(name='s', ok=False, failing=[hashlib.sha256(str(i).encode()).hexdigest() * 3 + ' é \ud800' for i in range(200)] + ['x' * 100000])])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): m.emit(dict(tag='t', nonce='n1'), res)
    lines = buf.getvalue().split('\n'); got, why, _ = c.read_block(lines, 't', 'n1')
    want = dict(res, steps=[dict(res['steps'][0], failing=[l[:2000] for l in res['steps'][0]['failing']])])
    expect(got == json.loads(json.dumps(want)) and max(map(len, lines)) <= 1000 and len(lines) > 10, f'195 timings and 201 failing lines: {why}, {len(lines)} lines')


CHECK = """import os, sys, pathlib
assert os.environ.get('HF_HUB_OFFLINE') == '1' and 'HF_TOKEN' not in os.environ, 'checks run offline and without the token'
"""
PACK = CHECK + """pathlib.Path(sys.argv[2]).mkdir(parents=True)
(pathlib.Path(sys.argv[2]) / 'map.md').write_text('# map\\nPACE PASS (ok)\\nOCR PASS (0)\\nNOTEMATCH FAIL (1 finding(s)): a rocket nobody asked for\\n')
"""


CI_STEPS = ['sudo apt-get install -y jq && pip install -r requirements-agent-team.txt', 'bash tests/test_hooks.sh', 'python3 scripts/adapter.py check', 'bash scripts/repo_ci.sh', 'python3 scripts/skill_lint.py']


WRITES_REPORT = """import json, os
out = os.environ.pop('CHECK_REPO_SHARD_OUT', '')
if out: open(out, 'w').write(json.dumps({'shard': '', 'ran': {'test_a.py': 1.5}}))
print("tests run (1): test_a.py")
"""


def suite_job(broken=None, limits=None):
    """the runner's suite mode on a stand-in commit -> (result, setup commands)"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runsuite_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True); (src / 'scripts').mkdir()
    files = {'tests/test_hooks.sh': 'true\n', 'tests/check_repo.py': WRITES_REPORT, 'scripts/repo_ci.sh': 'python3 tests/check_repo.py\n', 'scripts/adapter.py': '', 'scripts/skill_lint.py': ''}
    if broken and broken in files: files[broken] = 'exit 1\n' if broken.endswith('.sh') else 'raise SystemExit(1)\n'
    for n, body in files.items(): (src / n).write_text(body)
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    real = m.Run.must; ran = []

    def must(self, cmd, **kv):
        ran.append(cmd if isinstance(cmd, str) else ' '.join(cmd))
        if 'gitleaks' in ran[-1] and 'sha256' in ran[-1]:      # the download is stood in for by a script that says what it was asked
            f = d / 'w/gitleaks'; f.write_text('#!/bin/sh\necho "$@"\nexit %d\n' % (broken == 'gitleaks')); f.chmod(0o755); return ''
        return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text()))
    step = m.Run.step
    if limits is not None: m.Run.step = lambda self, name, cmd, cwd, **kv: (limits.update({name: kv.get('limit')}), step(self, name, cmd, cwd, **kv))[1]
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='suite', mode='suite', image='i', timeout=900, work=str(d / 'w'), steps=CI_STEPS, setup=CI_STEPS[:1])
    old = dict(os.environ)
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return sent[0][0], ran, sent[0][1]


def test_runner_suite_runs_what_ci_runs():
    res, ran, log = suite_job()
    names = ' | '.join(s['name'] for s in res['steps'])
    expect(res['ok'] and all(w in names for w in ('test_hooks.sh', 'adapter.py check', 'repo_ci.sh', 'skill_lint.py', 'gitleaks')), f'every CI step: {res}')
    expect(any(CI_STEPS[0] in c for c in ran), f'CI install step run as it stands: {ran}')
    node = [i for i, c in enumerate(ran) if 'node-v24.24.0-linux-x64' in c and 'e18f625c59096773' in c]
    expect(node and node[0] < next(i for i, c in enumerate(ran) if CI_STEPS[0] in c) and any(' -m venv ' in c for c in ran), f'the pinned, checksummed node and a venv before CI steps: {ran}')
    expect(not any('playwright' in c or 'tesseract' in c for c in ran), f'nothing CI does not have: {ran}')
    expect(any(m_ in c for c in ran for m_ in ('9991e0b2903da4c8f6122b5c3186448b927a5da4deef1fe45271c3793f4ee29c',)) and '--log-opts=' in log, f'a pinned, checksummed gitleaks scans the commits: {ran}')
    for broken in ('tests/test_hooks.sh', 'scripts/skill_lint.py', 'gitleaks'):
        res, ran, log = suite_job(broken); expect(not res['ok'] and not res['error'], f'{broken} failing fails the suite: {res}')
    res, _, _ = suite_job(); expect(res['durations'] == {'tests/test_a.py': 1.5}, f'the one-job suite keeps the time of each file: {res["durations"]}')


def ci_plan_of(workflow):
    """cloud_checks.ci_plan on a scratch repo holding this workflow -> ('ok', (setup, steps, split)) or ('refused', message)"""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_ciplan_')); atexit.register(shutil.rmtree, d, True); (d / '.github/workflows').mkdir(parents=True)
    (d / '.github/workflows/validate.yml').write_text(workflow); (d / '.agent-team.yaml').write_text('ci_setup: sudo apt-get install -y ffmpeg\n')
    git(d, 'init', '-q', '-b', 'main'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'x')
    spec = importlib.util.spec_from_file_location('cloud_checks_x', ROOT / 'pipeline/cloud_checks.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); m.ROOT = d
    try: return 'ok', m.ci_plan(git(d, 'rev-parse', 'HEAD'))
    except m.NoVerdict as e: return 'refused', str(e)


INSTALL = 'sudo apt-get install -y jq && pip install -r requirements-agent-team.txt'


def test_cloud_job_cannot_drift_from_ci():
    """the real workflow must be reproducible: a new action (setup-node, setup-python ...), another runner or a new kind of step turns this red on the pull request that adds it"""
    real = (ROOT / '.github/workflows/validate.yml').read_text(); how, got = ci_plan_of(real)
    expect(how == 'ok', f'the real validate.yml: {how} {got}')
    if how != 'ok': return
    setup, steps, split = got
    expect(all(any(w in c for c in steps) for w in ('adapter.py check', 'skill_lint.py', 'test_hooks.sh', 'scripts/repo_ci.sh')) and len(steps) == len(set(steps)), f'every CI step once: {steps}')
    expect(split and split['shards'] == 7 and 'CHECK_REPO_SHARD="$SHARD/$SHARDS"' in split['cmd'] and 'CHECK_REPO_SHARD_OUT=' in split['cmd'] and split['setup'] == [INSTALL], f'CI\'s own sharded step: {split}')
    expect(setup[0] == INSTALL and 'ffmpeg' in setup[-1], f'ci_setup is installed for a tests run only: {setup}')
    cache = [s for s in __import__('yaml').safe_load(real)['jobs']['shard']['steps'] if str(s.get('uses', '')).startswith('actions/cache@')]
    expect(len(cache) == 1 and not any('GITHUB_OUTPUT' in c or 'actions/cache' in c for c in setup + steps), f'CI\'s apt cache is not part of the job here: {steps}')
    for old, new, word in (('          path: ~/.cache/ys-apt\n', '          path: .\n', 'actions/cache'),
                           ('id=$ImageOS-$ImageVersion" >>', 'id=x" >>', 'GITHUB_OUTPUT'), ('      - name: Every test file ran in exactly one shard\n', '      - run: bash scripts/new_check.sh\n      - name: Every test file ran in exactly one shard\n', 'new_check'),
                           ('  SHARDS: 7\n', '  SHARDS: 6\n', 'splits'), ('permissions:\n', 'defaults: {run: {shell: sh}}\npermissions:\n', 'defaults'),
                           ('  hooks:\n    runs-on: ubuntu-latest\n', '  hooks:\n    runs-on: ubuntu-24.04\n', 'ubuntu-24.04')):
        expect(real.count(old) == 1, f'the workflow no longer holds {old!r}')
        how, got = ci_plan_of(real.replace(old, new)); expect(how == 'refused' and word in got, f'{new!r} must be refused: {how} {got}')
    base = 'on: push\njobs:\n  t:\n    runs-on: %s\n    steps:\n      %s\n'
    for runner_, step, word in (('ubuntu-latest', '- uses: actions/setup-node@v4', 'setup-node'), ('ubuntu-latest', '- {run: "true", shell: pwsh}', 'shell'),
                                ('ubuntu-latest', '- {run: "true", env: {TOKEN: x}}', 'TOKEN')):
        how, got = ci_plan_of(base % (runner_, step))
        expect(how == 'refused' and word in got, f'{step} on {runner_} must be refused: {how} {got}')


def shard_job(shard, broken=False, silent=False, nonce=''):
    """the runner's shard mode running the REAL sharded step of validate.yml; the stand-in tests/check_repo.py is made of the real one's own shard lines and run by python3 as a script"""
    m = runner(); d = pathlib.Path(tempfile.mkdtemp(prefix='ys_runshard_')); atexit.register(shutil.rmtree, d, True); src = d / 'src'; (src / 'tests').mkdir(parents=True); (src / 'scripts').mkdir()
    real = (ROOT / 'tests/check_repo.py').read_text().splitlines(True)
    at = lambda start: next(i for i, l in enumerate(real) if l.startswith(start))
    stand_in = ['import json, os, pathlib, sys\nROOT = pathlib.Path(__file__).resolve().parent.parent\n',
                "TEST_FILES = sorted(p.name for p in (ROOT / 'tests').glob('test_*.py'))\nSLOW = set(); SKIPPED = []; fails = []\n",
                *real[at('SHARD = os.environ.pop('):at('for t_ in sorted(SLOW')], "LAPS = [(2.0, 'tests/' + t) for t in TEST_FILES if t not in SKIPPED]\n",
                *real[at('ran_ = {'):at('if SHARD_OUT:') + 1], 'sys.exit(%d)\n' % broken]
    (src / 'tests/check_repo.py').write_text(''.join(stand_in))
    for n in ['c9_clean_tree', 'cloud_states'] + [f'x{i}' for i in range(9)]: (src / f'tests/test_{n}.py').write_text('')
    shutil.copy(ROOT / 'scripts/ci_shards.py', src / 'scripts/ci_shards.py'); (src / '.gitignore').write_text('__pycache__/\n')
    (src / 'scripts/repo_ci.sh').write_text('true\n' if silent else 'python3 tests/check_repo.py\n')
    git(src, 'init', '-q', '-b', 'main'); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'x')
    must = m.Run.must
    m.Run.must = lambda self, cmd, **kv: must(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.versions = lambda run: {}; sent = []
    if not nonce: m.upload = lambda spec, work, token: sent.append(json.loads((work / 'result.json').read_text()))
    step = ci_plan_of((ROOT / '.github/workflows/validate.yml').read_text())[1][2]['cmd']
    spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='suite-x', mode='shard', run=step, shard=shard, of=7, setup=[], image='i', timeout=900, work=str(d / 'w'), dataset='d', dir='x')
    if nonce: spec['nonce'] = nonce
    old = dict(os.environ); buf = io.StringIO()
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token')
        if nonce:
            with counting_hub() as commits, contextlib.redirect_stdout(buf): rc = m.main()
            sent.append((rc, client().read_block(buf.getvalue().split('\n'), 't', nonce)[0], len(commits)))
        else: m.main()
    finally: os.environ.clear(); os.environ.update(old)
    spec = importlib.util.spec_from_file_location('ci_shards_x', ROOT / 'scripts/ci_shards.py'); cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
    return sent[0], ['tests/' + f for f in cs.shard(cs.test_files(src), f'{shard}/7')]


def test_runner_shard_runs_cis_step_and_reports_it():
    for shard in (1, 3):
        res, want = shard_job(shard)
        expect(res['ok'] and res['shard'] == f'{shard}/7' and want and sorted(res['durations']) == want and set(res['durations'].values()) == {2.0}, f'CI\'s shard {shard}, its files and their times: {want} {res}')
    res, want = shard_job(3, broken=True); expect(not res['ok'] and not res['error'] and sorted(res['durations']) == want, f'a red shard fails and still says what it ran: {res}')
    res, _ = shard_job(3, silent=True); expect(res['shard'] == '' and res['durations'] == {}, f'a step that reports nothing claims nothing: {res}')


def test_pushed_branch_outside_the_fetch_refspec_is_found():
    R = Repo(); git(R.r, 'config', 'remote.origin.fetch', '+refs/heads/main:refs/remotes/origin/main')
    git(R.r, 'checkout', '-q', '-b', 'ops/side'); (R.r / 'tests/test_a.py').write_text('print("side")\n'); git(R.r, 'commit', '-qam', 's'); git(R.r, 'push', '-q', 'origin', 'ops/side')
    git(R.r, 'update-ref', '-d', 'refs/remotes/origin/ops/side') if git(R.r, 'for-each-ref', 'refs/remotes/origin/ops/side') else None
    rc, out = R.tests(); expect(rc == 0 and len(R.jobs()) == 1 and json.loads(R.jobs()[0]['env']['SPEC'])['branch'] == 'ops/side', f'a pushed branch this clone does not track: rc {rc}: {out[-400:]}')
    git(R.r, 'push', '-q', 'origin', ':ops/side'); rc, out = R.tests('--again'); expect(rc == 2 and 'push it first' in out and len(R.jobs()) == 1, f'deleted at origin: rc {rc}: {out[-300:]}')


def test_ci_steps_are_not_cut_at_a_test_files_limit():
    """CI has no time limit on a step. The real run of 23 Dec 2026 cut `bash tests/test_hooks.sh` at 600 s (265 s on GitHub) and failed a good commit"""
    limits = {}; suite_job(limits=limits)
    expect(limits.get('bash tests/test_hooks.sh') is not None and limits['bash tests/test_hooks.sh'] >= 1500 and limits.get('bash scripts/repo_ci.sh', 0) is None, f'step limits: {limits}')


def test_hash_follows_a_rewrite_with_equal_times():
    """pipeline/render/engine/fingerprint.py. On the job's kernel (6.12) two quick writes can get the same mtime: the memo, keyed by (path, size, mtime), then gave the OLD hash"""
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import fingerprint as f
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_fp_')); atexit.register(shutil.rmtree, d, True); p = d / 'a.jpg'
    p.write_bytes(b'one'); st = p.stat(); h = f.file_hash(p); p.write_bytes(b'ONE'); os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    expect(f.file_hash(p) != h, 'a rewrite with the same size and mtime must give a new hash')
    os.utime(p, ns=(0, 0)); h = f.file_hash(p); n = len(f._MEMO); expect(f.file_hash(p) == h and len(f._MEMO) == n and n > 0, 'an old file is still hashed once')


def shard_repo(extra=7):
    R = Repo()
    for n in ['c9_clean_tree', 'cloud_states'] + [f'x{i}' for i in range(extra)]: (R.r / f'tests/test_{n}.py').write_text('print(1)\n')
    git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'y'); git(R.r, 'push', '-q', 'origin', 'main')
    return R


def test_suite_in_shards_launches_once_and_adds_up():
    R = shard_repo(); R.set('stage', 'RUNNING'); rc, out = R.run('suite')
    specs = [json.loads(j['env']['SPEC']) for j in R.jobs()]
    expect(rc == 3 and len(specs) == 8, f'CI\'s 7 shards and one job for its other steps: rc {rc}, {len(specs)}: {out[-600:]}')
    if len(specs) != 8: return
    expect([(s['mode'], s.get('shard'), s.get('of')) for s in specs[1:]] == [('shard', i, 7) for i in range(1, 8)] and all('CHECK_REPO_SHARD=' in s['run'] for s in specs[1:]), f'CI\'s own step, one job a shard: {specs[1:2]}')
    one = specs[0]; expect(one['mode'] == 'suite' and any('test_hooks.sh' in c for c in one['steps']) and not any('repo_ci.sh' in c for c in one['steps']), f'CI\'s other steps have their own job: {one.get("steps")}')
    expect(sum(float(r['est_usd'] or 0) > 0 for r in R.rows()) == 8, f'an ESTIMATE row a job: {R.rows()}')
    rc, out = R.run('suite'); expect(rc == 3 and len(R.jobs()) == 8, f'asked again, nothing new: rc {rc}, {len(R.jobs())}')
    R.set('stage', 'COMPLETED'); rc, out = R.run('suite'); expect(rc == 0 and 'SUITE PASS' in out and len(R.jobs()) == 8, f'pass: rc {rc}: {out[-800:]}')
    for word, name, say in (('lose', 'tests/test_x3.py', 'ran in NO shard'), ('twice', 'tests/test_x3.py', 'ran in ')):
        R = shard_repo(); R.set(word, name); rc, out = R.run('suite'); expect(rc == 2 and say in out and 'SUITE PASS' not in out, f'{word}: files that do not add up are never a pass: rc {rc}: {out[-800:]}')
    R = shard_repo(); R.set('result', 'fail'); rc, out = R.run('suite'); expect(rc == 1 and 'SUITE FAIL' in out, f'one failing shard fails the suite: rc {rc}: {out[-500:]}')
    R = shard_repo(); rc, out = R.run('suite', '--timeout', '14400'); expect(rc == 2 and '$0.50' in out and not R.jobs(), f'the cap is on the sum of shards, before the first launch: rc {rc}, {len(R.jobs())}: {out[-300:]}')
    R = shard_repo(); rc, out = R.run('suite', '--shards', '3'); expect(rc == 2 and not R.jobs(), f'too few shards: rc {rc}')
    R = shard_repo(); rc, out = R.run('suite', '--shards', '4'); expect(rc == 0 and len(R.jobs()) == 4, f'--shards 4 is 3 test shards: rc {rc}, {len(R.jobs())}: {out[-500:]}')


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
