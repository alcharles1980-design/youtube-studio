"""The listen-back as a cloud job (plan item P14): the real listen_cloud.py, listen_job.py and listen_check.py run in a scratch copy with a FAKE HUB and FAKE
SPEECH LIBRARIES (real ffmpeg); nothing is launched and nothing is spent. Run: python3 tests/test_listen_cloud.py"""
import ast, atexit, csv, json, os, pathlib, shutil, site, subprocess, sys, tempfile, wave
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['YS_HEAVY_LOCK'] = tempfile.mkdtemp(prefix='ys_heavy_') + '/heavy.lock'
fails = []
def expect(c, m):
    if not c: fails.append(m)

FAKE_HUB = r'''
import json, os, pathlib, shutil, types
D = pathlib.Path(os.environ['FAKE_HUB']); F = D / 'files'
def _load(n, d):
    f = D / n
    return json.loads(f.read_text()) if f.exists() else d
def _save(n, v): (D / n).write_text(json.dumps(v))
def _put(path, src):
    out = F / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(pathlib.Path(src).read_bytes())
def get_token(): return 'fake-token'
def upload_folder(*, folder_path, path_in_repo, **k):
    for f in pathlib.Path(folder_path).rglob('*'):
        if f.is_file(): _put(path_in_repo + '/' + f.relative_to(folder_path).as_posix(), f)
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    if not (F / path).exists(): raise FileNotFoundError(path)
    if not local_dir: return str(F / path)
    out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(F / path, out); return str(out)
def _job(j):
    st = _load('stages.json', {}).get(j['id'], 'RUNNING')
    return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=st), durations=types.SimpleNamespace(running_secs=360), started_at=None, finished_at=None)
class HfApi:
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k): _put(path_in_repo, path_or_fileobj)
    def run_job(self, **k):
        jobs = _load('jobs.json', []); j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], env=k['env'], command=k['command'], timeout=k['timeout'], flavor=k['flavor']); jobs.append(j); _save('jobs.json', jobs); return _job(j)
    def list_jobs(self, labels=None, **k): return [_job(j) for j in _load('jobs.json', []) if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id):
        for j in _load('jobs.json', []):
            if j['id'] == job_id: return _job(j)
        raise KeyError('404')
'''

HOOK = ['On 22 January the company filed.']
BODY = ['SpaceX spent 19 billion dollars.', 'Sales were 14 billion dollars.']
# fake speech: the audio's loudness says which part it is; body sentence 2 is "heard" with another number
LIBS = {
    'librosa/__init__.py': '''import os, numpy as np
def pyin(y, fmin, fmax, sr):
    if os.environ.get('FAKE_NO_PITCH'): raise ImportError('no pitch tool')
    return np.full(1 + len(y) // 512, 120.0), None, None
''',
    'faster_whisper/__init__.py': '''from types import SimpleNamespace as N
HOOK = ['On 22 January the company filed.']
BODY = ['SpaceX spent 19 billion dollars.', 'Sales were 41 billion dollars.']
class WhisperModel:
    def __init__(self, *a, **k): pass
    def transcribe(self, y, word_timestamps=False, **k):
        part = HOOK if float(abs(y).max()) < 0.15 else BODY
        if not word_timestamps: return [N(text=part[0])], None
        ws = []
        for i, s in enumerate(part):
            w = s.split(); ws += [N(word=' ' + x, start=2 * i + 1.5 * j / len(w), end=2 * i + 1.5 * (j + 1) / len(w), probability=0.99) for j, x in enumerate(w)]
        return [N(text=' '.join(part), words=ws)], None
''',
}

NAME = '2026-01-01-listencase'


def wav(path, level, seconds):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(int(level * 32767).to_bytes(2, 'little', signed=True) * int(16000 * seconds))


class Repo:
    def __init__(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_listen_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        for rel in ('scripts', 'pipeline', '.claude/skills/capital-unwrapped-brand/scripts'): shutil.copytree(ROOT / rel, r / rel, ignore=shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*'))
        for x in ('sessions', 'memory', 'ops'): (r / x).mkdir()
        (r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
        self.hub = self.d / 'hub'; (self.hub / 'files').mkdir(parents=True)
        self.fake = self.d / 'fake'
        for rel, src in dict(LIBS, **{'huggingface_hub/__init__.py': FAKE_HUB}).items():
            (self.fake / rel).parent.mkdir(parents=True, exist_ok=True); (self.fake / rel).write_text(src)
        self.v = r / 'content' / NAME; (self.v / 'voice').mkdir(parents=True)
        for part, texts, level in (('hook', HOOK, 0.1), ('body', BODY, 0.2)):
            wav(self.v / f'voice/{part}.wav', level, 2 * len(texts))
            (self.v / f'voice/{part}_sentences.json').write_text(json.dumps([dict(p=i, t0=2.0 * i, dur=1.6, text=t) for i, t in enumerate(texts)]))

    def env(self, **extra):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('FAKE_', 'HF_')) and (not k.startswith('YS_') or k == 'YS_HEAVY_LOCK')}
        e.update(PYTHONPATH=str(self.fake), FAKE_HUB=str(self.hub), YS_COST_BRANCH='video/listencase', HOME=str(self.d / 'home'), PYTHONUSERBASE=site.getuserbase(), **extra); return e      # GitHub installs packages per user: a fake HOME must not hide them

    def launch(self, *a):
        p = subprocess.run([sys.executable, str(self.r / 'pipeline/voice/listen_cloud.py'), str(self.v), '--wait', '0', *a], capture_output=True, text=True, timeout=120, cwd=self.r, env=self.env()); return p.returncode, p.stdout + p.stderr

    def read(self, n, d):
        f = self.hub / n
        return json.loads(f.read_text()) if f.exists() else d
    def jobs(self): return self.read('jobs.json', [])
    def stage(self, jid, s): (self.hub / 'stages.json').write_text(json.dumps(dict(self.read('stages.json', {}), **{jid: s})))
    def rows(self, kind=''):
        f = self.r / 'sessions/costs.csv'
        return [r for r in csv.reader(open(f)) if r[0] != 'utc' and kind in r[4]] if f.exists() else []
    def audits(self): return sorted(p.name for p in (self.v / 'audits').glob('*')) if (self.v / 'audits').exists() else []

    def work(self, job, **env):
        """run one fake job: what the boot line does after the installs (fetch code/, run listen_job.py)"""
        w = self.d / f"work_{job['id']}"; run = job['env']['RUN_DIR']
        shutil.copytree(self.hub / 'files' / run / 'code', w / run / 'code')
        p = subprocess.run([sys.executable, str(w / run / 'code/pipeline/voice/listen_job.py')], capture_output=True, text=True, timeout=300, cwd=w, env=self.env(**job['env'], **env))
        self.stage(job['id'], 'COMPLETED' if p.returncode == 0 else 'ERROR'); return p.returncode, p.stdout + p.stderr


def test_launch_collect_and_record():
    R = Repo()
    rc, out = R.launch()
    expect(rc == 0 and 'dry run' in out and not R.jobs() and not R.rows(), f'dry run: {rc} {out[-500:]}')
    rc, out = R.launch('--go'); jobs = R.jobs()
    expect(rc == 3 and len(jobs) == 1 and len(R.rows(' ESTIMATE ')) == 1, f'one job, one ESTIMATE: {rc} {out[-900:]}')
    if len(jobs) != 1: return
    expect(jobs[0]['flavor'] == 'cpu-upgrade' and jobs[0]['timeout'] == 2400 and 'listen_job.py' in jobs[0]['command'][2], f'the job: {jobs[0]}')
    expect(jobs[0]['env'].get('OPENBLAS_NUM_THREADS') == '1' and jobs[0]['env'].get('OMP_NUM_THREADS') == '4', f'thread settings (488 s against 813 s): {jobs[0]["env"].keys()}')
    rc, out = R.launch('--go')
    expect(rc == 3 and len(R.jobs()) == 1 and len(R.rows(' ESTIMATE ')) == 1, f'the same command adopts: {rc} {len(R.jobs())} {out[-500:]}')
    rc, out = R.work(jobs[0]); expect(rc == 0, f'the job: {out[-2000:]}')
    if rc: return
    rc, out = R.launch()      # no --go: collecting a launched run is free
    expect(rc == 0 and len(R.jobs()) == 1 and len(R.rows(' ACTUAL ')) == 1, f'collect: {rc} {out[-1500:]}')
    got = R.audits()
    expect(len(got) == 8 and any(x.endswith('_listen_body.md') for x in got) and any(x.endswith('_listen_close.md') for x in got) and any(x.endswith('_listen_hook_close.md') for x in got), f'reports: {got}')
    expect('1 NUMBER?' in out, f'the changed number must be flagged: {out[-900:]}')
    before = {x: (R.v / 'audits' / x).read_bytes() for x in got}
    rc, out = R.launch('--go')
    expect(rc == 0 and len(R.jobs()) == 1 and len(R.rows(' ACTUAL ')) == 1 and {x: (R.v / 'audits' / x).read_bytes() for x in R.audits()} == before, f'again after done: {rc} {len(R.jobs())} {out[-600:]}')
    # the render gate reads these reports as the body listen-back
    code = ('import sys, pathlib; sys.path[:0] = [sys.argv[1] + "/pipeline/qa", sys.argv[1] + "/scripts"]; import contract_check as c; got = []; '
            'c.check_listen_body(pathlib.Path(sys.argv[2]), lambda k, m: got.append(k + " " + m)); print("\\n".join(got))')
    p = subprocess.run([sys.executable, '-c', code, str(R.r), str(R.v)], capture_output=True, text=True, env=R.env(), cwd=R.r)
    expect(p.returncode == 0 and 'PASS LISTEN-BODY' in p.stdout and 'FAIL' not in p.stdout, f'contract_check on the cloud reports: {p.stdout[-600:]} {p.stderr[-600:]}')


def test_a_job_that_did_not_hear_the_launched_files_writes_nothing():
    for env, tamper, why in ((dict(FAKE_NO_PITCH='1'), False, 'pitch tool missing'), ({}, True, 'another file on the dataset')):
        R = Repo(); R.launch('--go'); jobs = R.jobs()
        expect(len(jobs) == 1, 'setup')
        if len(jobs) != 1: return
        if tamper: (R.hub / 'files' / jobs[0]['env']['RUN_DIR'] / 'in/body.wav').write_bytes(b'other')
        rc, out = R.work(jobs[0], **env); expect(rc != 0, f'{why}: the job must fail: {out[-600:]}')
        rc, out = R.launch()
        expect(rc == 1 and not R.audits() and len(R.rows(' ACTUAL ')) == 1 and 'local' not in out.lower(), f'{why}: {rc} {R.audits()} {out[-600:]}')
        rc, out = R.launch('--go')
        expect(rc == 3 and len(R.jobs()) == 2, f'{why}: the same command with --go tries again in the cloud: {rc} {len(R.jobs())} {out[-600:]}')


def test_an_incomplete_report_is_refused():
    R = Repo(); R.launch('--go'); jobs = R.jobs()
    expect(len(jobs) == 1, 'setup')
    if len(jobs) != 1: return
    R.work(jobs[0])
    f = R.hub / 'files' / jobs[0]['env']['RUN_DIR'] / 'out/body_full.md'; f.write_text(f.read_text().replace('of 2 sentences', 'of 1 sentences'))
    rc, out = R.launch()
    expect(rc != 0 and 'not a complete report' in out and not R.audits(), f'a report of fewer sentences: {rc} {R.audits()} {out[-600:]}')


def test_timings_out_of_step_and_versions():
    R = Repo(); other = R.d / 'out'; shutil.copytree(R.v / 'voice', other)
    (other / 'body_sentences.json').write_text(json.dumps([dict(p=0, t0=0, dur=1, text='Other.')]))
    rc, out = R.launch('--audio', str(other), '--go')
    expect(rc != 0 and 'is not the timings file' in out and not R.jobs() and not R.rows(), f'other timings: {rc} {out[-400:]}')
    # the path is built in parts: job_full.py runs only on a GPU job (tests/test_machinery_deps.py)
    pins = lambda f, n: next(ast.literal_eval(x.value) for x in ast.parse(f.read_text()).body if isinstance(x, ast.Assign) and getattr(x.targets[0], 'id', '') == n)
    expect(pins(ROOT / 'pipeline' / 'voice' / 'job_full.py', 'PICK_PINS') == pins(ROOT / 'pipeline/voice/listen_cloud.py', 'PINS'), 'the listen job must use the same versions as the take scoring')


for name, f in list(globals().items()):
    if name.startswith('test_'): f()
print('\n'.join(fails) if fails else 'cloud listen-back test: all good'); sys.exit(1 if fails else 0)
