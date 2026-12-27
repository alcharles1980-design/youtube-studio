"""What the test files of the cloud gate share. Not a test file. A scratch repo holding a COPY of the pipeline (so every path the code derives is the scratch one), its own origin,
and a stand-in hub in memory: jobs, dataset files, job logs, and a switch to make any hub call fail. Nothing is launched and nothing is spent."""
import atexit, contextlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix)); atexit.register(shutil.rmtree, d, True); return d


@contextlib.contextmanager
def patched(obj, **kv):
    old = {k: getattr(obj, k) for k in kv}
    for k, v in kv.items(): setattr(obj, k, v)
    try: yield
    finally:
        for k, v in old.items(): setattr(obj, k, v)


def main(tests, what):
    """run every test of a file in its order; the first failing test is the answer"""
    for n, f in list(tests.items()):
        if n.startswith('test_') and callable(f):
            before = len(FAILS)
            try: f()
            except (Exception, SystemExit) as e:
                import traceback
                FAILS.append(f'{n} broke: {type(e).__name__}: {str(e)[:300]} {traceback.format_exc()[-600:]}')
            FAILS[before:] = [f'{n}: {x}' for x in FAILS[before:]]
            if FAILS: break
    print('FAIL ' + '\nFAIL '.join(FAILS) if FAILS else f'ok: {what}')
    sys.exit(1 if FAILS else 0)


class Http404(Exception):
    response = types.SimpleNamespace(status_code=404)
class EntryNotFoundError(Exception): pass
class LocalEntryNotFoundError(EntryNotFoundError): pass
class Down(Exception): pass
class RepositoryNotFoundError(Http404): pass      # the whole dataset is gone, or the token cannot read it
class TooManyRequests(Exception):
    response = types.SimpleNamespace(status_code=429)


class Hub:
    """the hub, the dataset and the job logs. down: names of calls that raise; after[name] = n: the call works n times, then raises. price: $ a minute of cpu-upgrade."""
    def __init__(self):
        self.jobs, self.files, self.logs, self.down, self.after, self.calls, self.price, self.hook = [], {}, {}, set(), {}, [], 0.0005, {}

    def call(self, name, *a):
        self.calls.append(name)
        if name in self.hook: self.hook[name](*a)
        if name in self.after:
            if self.after[name] > 0: self.after[name] -= 1
            else: raise Down(name)
        if name in self.down: raise Down(name)

    def _job(self, j):
        return types.SimpleNamespace(id=j['id'], labels=dict(j['labels']), flavor=j.get('flavor', 'cpu-upgrade'), environment=dict(SPEC=json.dumps(dict(dict(timeout=j.get('timeout', 2700)), **j.get('spec', {})))), status=types.SimpleNamespace(stage=j['stage'], message='msg of ' + j['id']), durations=types.SimpleNamespace(running_secs=600),
                                     started_at=None, finished_at=None, created_at=None)

    def run_job(self, *, image, command, flavor, env, secrets, timeout, labels):
        self.call('run_job')
        j = dict(id=f'{len(self.jobs) + 1:024x}', labels=labels, stage='RUNNING', spec=json.loads(env['SPEC']), command=command, secrets=secrets, timeout=timeout, flavor=flavor, image=image)
        self.jobs.append(j); self.call('run_job_after'); return self._job(j)

    def list_jobs(self, labels=None):
        self.call('list_jobs', labels)
        return [self._job(j) for j in self.jobs if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]

    def find(self, job_id): return next((j for j in self.jobs if j['id'] == job_id), None)

    def inspect_job(self, *, job_id):
        self.call('inspect_job')
        j = self.find(job_id)
        if not j: raise Http404()
        return self._job(j)

    def fetch_job_logs(self, *, job_id):
        self.call('fetch_job_logs', job_id)
        if job_id not in self.logs: raise Http404()
        return self.logs[job_id]

    def list_jobs_hardware(self):
        self.call('list_jobs_hardware')
        return [types.SimpleNamespace(name='cpu-upgrade', unit_label='minute', unit_cost_usd=self.price)]

    def create_repo(self, *a, **k):
        self.call('create_repo'); assert k == dict(repo_type='dataset', private=True, exist_ok=True), f'the dataset is private: {k}'
    def cancel_job(self, *, job_id): self.find(job_id)['stage'] = 'CANCELED'

    def module(self):
        hub = self
        def get(repo, path, repo_type=None, local_dir=None, **k):
            hub.call('download', path)
            if 'download:' + path.split('/')[0] in hub.down: raise LocalEntryNotFoundError(path)
            if path not in hub.files: raise EntryNotFoundError(path)
            out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(hub.files[path]); return str(out)
        def snapshot(repo, repo_type=None, local_dir=None, allow_patterns=(), **k):
            import fnmatch
            hub.call('snapshot')
            for p, b in hub.files.items():
                if any(fnmatch.fnmatch(p, x) for x in allow_patterns):
                    out = pathlib.Path(local_dir) / p; out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(b)
        m = types.ModuleType('huggingface_hub'); m.hf_hub_download = get; m.snapshot_download = snapshot; m.get_token = lambda: 'fake-secret-token'
        return m

    # ----- what a job left behind -----
    def steps_of(self, spec):
        import cloud_checks as cc
        m = spec['mode']
        if m == 'shard': names = [f"tests/check_repo.py, shard {spec['shard']}/{spec['of']}"]
        elif m == 'suite': names = cc.suite_steps(spec['steps'])
        elif m == 'tests': names = spec['files']
        elif m == 'repeat': names = [f'{f} #{i}' for f in spec['files'] for i in range(1, spec['times'] + 1)]
        else: names = cc.PICTURE_STEPS
        return [dict(name=n, rc=0, ok=True, seconds=1.0, failing=[]) for n in names]

    def finish(self, j, how='green', stage='COMPLETED', result=True, log=True, began=True, change=None):
        """how: green | red | setup (a setup that failed: no test) | open (cut at the deadline) | nothing (no result at all; see the other switches)"""
        spec = j['spec']; tag = spec['tag']; j['stage'] = stage
        steps = self.steps_of(spec); reds = opened = 0; error = None
        if how == 'red': steps[0].update(ok=False, rc=1, failing=['AssertionError: planted']); reds = 1
        if how == 'setup': steps = []; error = 'RuntimeError: apt failed'
        if how == 'open': steps[-1].update(ok=False, rc=None, none="stopped at the job's deadline", cut=True); opened = 1
        res = dict(tag=tag, key=spec['key'], commit=spec['commit'], check=spec['check'], steps=steps, reds=reds, open=opened, error=error, ok=how == 'green', seconds=60.0, pack=[], missing=[], shard='', durations={})
        if spec['mode'] == 'shard':
            import ci_shards, cloud_checks as cc
            res['shard'] = f"{spec['shard']}/{spec['of']}"; res['durations'] = {'tests/' + f: 1.0 for f in ci_shards.shard([p.split('/')[-1] for p in cc.files_at(spec['commit'])], res['shard'])}
        if change: change(res)
        if how == 'nothing': result = False
        else:
            if result: self.files[f'runs/{tag}.json'] = json.dumps(res).encode(); self.files[f'runs/{tag}.log.txt'] = b'log'
        if began: self.files[f'began/{tag}'] = b'began'
        if log:
            lines = ['$ a command', '(exit 0)']
            if how == 'red': lines.append(f'YS-RED {tag} ' + json.dumps([steps[0]['name'], 1, ['AssertionError: planted']]))
            if how != 'nothing': lines.append(f'YS-END {tag} reds={reds} open={opened}')
            self.logs[j['id']] = lines
        return res

    def finish_all(self, how='green', **kv):
        for j in self.jobs:
            if j['stage'] == 'RUNNING': self.finish(j, how, **kv)


class World:
    """the scratch repo, one per test file; reset() empties the records, the ledger and the hub"""
    def __init__(self):
        self.d = tmp('ys_cloud_'); r = self.r = self.d / 'repo'
        skip = shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*')
        for rel in ('scripts', 'pipeline'): shutil.copytree(ROOT / rel, r / rel, ignore=skip)
        for n in ('sessions', 'memory', 'ops', 'tests', 'content/2026-01-01-case/visuals', '.github/workflows'): (r / n).mkdir(parents=True)
        for n in ('test_a.py', 'test_b.py', 'test_c.py', 'test_c9_clean_tree.py', 'test_cloud_states.py'): (r / 'tests' / n).write_text('print(1)\n')
        (r / 'content/2026-01-01-case/visuals/media_manifest.json').write_text('{"files": []}')
        (r / '.gitignore').write_text('WORK/\n__pycache__/\n')
        (r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, test_month_budget_usd=20, paid_jobs='on')))
        self.head = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'; (r / 'sessions/costs.csv').write_text(self.head)
        for n in ('.github/workflows/validate.yml', '.agent-team.yaml'): shutil.copy(ROOT / n, r / n)
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'base')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True)
        git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        os.environ['YS_COST_BRANCH'] = 'ops/case'; os.environ.pop('YS_PAID_JOBS', None)
        sys.path.insert(0, str(r / 'pipeline')); sys.path.insert(1, str(r / 'scripts'))
        import cloud_checks, cloud_gate, paidjob
        assert str(r) in cloud_checks.__file__, cloud_checks.__file__
        self.cc, self.cg, self.pj = cloud_checks, cloud_gate, paidjob
        git(r, 'checkout', '-q', '-b', 'work'); self.commit('tests/test_a.py', 'print(2)\n')
        self.sha = git(r, 'rev-parse', 'HEAD'); self.reset()

    def commit(self, path, text):
        (self.r / path).write_text(text); git(self.r, 'add', '-A'); git(self.r, 'commit', '-qm', 'change'); git(self.r, 'push', '-q', '-f', 'origin', 'work')

    def reset(self):
        for d in ('.git/ys_paid_runs', '.git/ys_gate_runs', 'WORK'): shutil.rmtree(self.r / d, ignore_errors=True)
        (self.r / 'sessions/costs.csv').write_text(self.head)
        self.hub = Hub(); sys.modules['huggingface_hub'] = self.hub.module(); return self.hub

    def run(self, tool, *a):
        """-> (exit code, what it printed)"""
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = tool.main([*a, '--wait', '0'], api=self.hub)
        return code, out.getvalue()

    def gate(self, *a): return self.run(self.cg, self.sha, *a)
    def tests(self, *a): return self.run(self.cc, 'tests', 'tests/test_a.py', *a)
    def records(self): return [json.loads(f.read_text()) for f in sorted((self.r / '.git/ys_paid_runs').glob('*.json'))]
    def gate_record(self): return json.loads((self.r / f'.git/ys_gate_runs/{self.sha}.json').read_text())
    def rows(self): return (self.r / 'sessions/costs.csv').read_text().split('\n')[1:-1]
