"""A voice round (speed audit #7, 23 Dec 2026; docs/VOICE_SPEED.md): the lines split over jobs, the takes scored inside each job, the path chosen over all jobs'
scores, only the picked wavs fetched. FAKE HUB, FAKE TTS, FAKE SPEECH LIBRARIES: the real launch_job.py, job_full.py and pick_takes.py run in a scratch copy;
nothing is launched and nothing is spent. Run: python3 tests/test_voice_speed.py"""
import atexit, csv, json, os, pathlib, shutil, site, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['YS_HEAVY_LOCK'] = tempfile.mkdtemp(prefix='ys_heavy_') + '/heavy.lock'      # never the machine's real heavy lock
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
    out = F / path; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(src if isinstance(src, bytes) else pathlib.Path(src).read_bytes())
def get_token(): return 'fake-token'
def _count(name):
    n = _load(name, 0) + 1; _save(name, n); return n
class _Http(Exception):
    def __init__(self, code): super().__init__(str(code)); self.response = types.SimpleNamespace(status_code=code)
def upload_file(*, path_or_fileobj, path_in_repo, **k): _put(path_in_repo, path_or_fileobj)
def upload_folder(*, folder_path, path_in_repo, **k):
    if path_in_repo == 'cas/voice' and os.environ.get('FAKE_429_SAVES') and _count('saves.json') <= int(os.environ['FAKE_429_SAVES']): raise _Http(429)
    if os.environ.get('FAKE_EDIT') and path_in_repo.startswith('voice-run/'):      # someone edits the lines file while the round is launching
        f = pathlib.Path(os.environ['FAKE_EDIT']); f.write_text(f.read_text().replace('It holds.', 'It moved.'))
    for f in pathlib.Path(folder_path).rglob('*'):
        if f.is_file(): _put(path_in_repo + '/' + f.relative_to(folder_path).as_posix(), f)
def hf_hub_download(repo, path, repo_type=None, local_dir=None, revision=None, **k):
    if repo != 'Greattests/cu-tts-test': return '/nowhere/' + path
    if os.environ.get('FAKE_DL_FAIL') and os.environ['FAKE_DL_FAIL'] in path: raise ConnectionError('network')
    if not (F / path).exists(): raise FileNotFoundError(path)
    with open(D / 'downloads.txt', 'a') as h: h.write(path + '\n')
    if not local_dir: return str(F / path)
    out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(F / path, out); return str(out)
def _job(j):
    st = _load('stages.json', {}).get(j['id'], 'RUNNING')
    return types.SimpleNamespace(id=j['id'], labels=j['labels'], environment=j['env'], created_at=j['id'], status=types.SimpleNamespace(stage=st), durations=types.SimpleNamespace(running_secs=360), started_at=None, finished_at=None)
class HfApi:
    upload_file = staticmethod(upload_file)
    upload_folder = staticmethod(upload_folder)
    def get_paths_info(self, repo, paths, **k):
        if os.environ.get('FAKE_PATHS_FAIL'): raise ConnectionError('network')
        return [types.SimpleNamespace(path=p) for p in paths if (F / p).exists()]
    def run_job(self, **k):
        n = _count('asks.json')
        if n <= int(os.environ.get('FAKE_429', '0')): raise _Http(429)
        jobs = _load('jobs.json', [])
        if os.environ.get('FAKE_REFUSE_AFTER') and len(jobs) >= int(os.environ['FAKE_REFUSE_AFTER']): raise _Http(402)
        if os.environ.get('FAKE_DIE_AFTER') and len(jobs) >= int(os.environ['FAKE_DIE_AFTER']): os._exit(9)
        j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], env=k['env'], command=k['command'], timeout=k['timeout'], flavor=k['flavor']); jobs.append(j); _save('jobs.json', jobs); return _job(j)
    def list_jobs(self, labels=None, **k):
        if os.environ.get('FAKE_LIST_FAIL'): raise ConnectionError('network')
        if os.environ.get('FAKE_BLIND') and _count('blind.json') <= int(os.environ['FAKE_BLIND']): return []
        return [_job(j) for j in _load('jobs.json', []) if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def cancel_job(self, *, job_id): _save('stages.json', dict(_load('stages.json', {}), **{job_id: 'CANCELED'}))
    def inspect_job(self, *, job_id):
        for j in _load('jobs.json', []):
            if j['id'] == job_id: return _job(j)
        raise KeyError('404')
'''

# fake speech: a take is a flat signal; sample 0 = the line number, sample 1 = the pitch (the seed decides it). Line 5's base take is "heard" wrong.
LIBS = {
    'torch/__init__.py': "import os\nif os.environ.get('FAKE_NO_GPU'): raise ImportError('a score-only job must not load the voice model')\nseed=[0]\ndef manual_seed(s): seed[0]=s\n",
    'torchaudio/__init__.py': "import soundfile as sf\ndef save(p, w, sr): sf.write(p, w, sr, subtype='FLOAT')\n",
    'chatterbox/__init__.py': '',
    'chatterbox/tts.py': '''import numpy as np, re, torch
class ChatterboxTTS:
    sr = 16000
    @classmethod
    def from_local(cls, *a): return cls()
    def prepare_conditionals(self, *a, **k): pass
    def generate(self, say, **k):
        import os
        n = int(re.search(r'\\d+', say).group()); s = torch.seed[0]
        if os.environ.get('FAKE_GEN_FAIL') == str(n): raise RuntimeError('this line cannot be voiced')
        w = np.full(32000, 0.2, np.float32); w[0] = (n + 1) / 1000; w[1] = (110 + (s * 37) % 90) / 1000
        return w
''',
    'librosa/__init__.py': '''import numpy as np
def resample(a, orig_sr, target_sr): return a
def pyin(y, fmin, fmax, sr): return np.full(1 + len(y) // 512, float(y[1]) * 1000), None, None
class effects:
    @staticmethod
    def split(y, top_db): return np.array([[0, len(y)]])
''',
    'faster_whisper/__init__.py': '''from types import SimpleNamespace as N
def download_model(*a): pass
class WhisperModel:
    def __init__(self, *a, **k): pass
    def transcribe(self, y, **k):
        n = int(round(float(y[0]) * 1000)) - 1; p = float(y[1]) * 1000
        words = ['Line', 'number', str(n) + '.', 'It', 'holds.']
        if n == 5 and p < 130: words = ['Lime', 'slumber', str(n) + '.']
        import os
        if os.environ.get('FAKE_NAN_LINE') == str(n): return [N(text=' '.join(words), words=[N(word=' ' + w, start=0.1 + 0.3 * i, end=0.35 + 0.3 * i, probability=float('nan')) for i, w in enumerate(words)])], None
        ws = [N(word=' ' + w, start=0.1 + 0.3 * i + (0.75 if i > 2 else 0), end=0.35 + 0.3 * i + (0.75 if i > 2 else 0), probability=0.95) for i, w in enumerate(words)]
        return [N(text=' '.join(words), words=ws)], None
''',
}

# runs job_full.py as the job would: pip is skipped, the scoring venv's python is this one
JOB_DRIVER = r'''
import os, subprocess, sys, types
script = sys.argv[1]
real = subprocess.run
def run(cmd, *a, **k):
    if cmd[1:3] == ['-m', 'pip']: return types.SimpleNamespace(stdout='', returncode=0)
    if cmd[0].endswith('pickenv/bin/python'):
        if os.environ.get('FAKE_SCORING_DIES'): raise subprocess.CalledProcessError(1, cmd)
        return real([sys.executable] + cmd[1:], *a, **k)
    raise AssertionError(cmd)
subprocess.run = run
popen = subprocess.Popen
subprocess.Popen = lambda a, *x, **k: types.SimpleNamespace(wait=lambda: 0) if a[0] == 'bash' else popen(a, *x, **k)      # bash = the scoring venv's install
sys.argv = [script]
exec(compile(open(script).read(), script, 'exec'), {'__name__': '__main__'})
'''

NAME = '2026-01-01-roundcase'
STATUS = '## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening (hook only)\n- [x] **Albert approved the opening** (date)\n'


class Repo:
    def __init__(self, n=8, hub=None):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_voiceround_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        for rel in ('scripts', 'pipeline'): shutil.copytree(ROOT / rel, r / rel, ignore=shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*'))
        (r / 'pipeline/voice/fenrir_ref.wav').write_bytes(b'ref')
        (r / 'pipeline/qa/contract_check.py').write_text('def bare_dates(s): return []\nif __name__ == "__main__": print("contract_check: PASS (stand-in)")\n')
        for x in ('sessions', 'memory', 'ops'): (r / x).mkdir()
        (r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
        self.hub = hub or self.d / 'hub'; (self.hub / 'files').mkdir(parents=True, exist_ok=True)
        fake = self.d / 'fake'
        for rel, src in dict(LIBS, **{'huggingface_hub/__init__.py': FAKE_HUB}).items():
            (fake / rel).parent.mkdir(parents=True, exist_ok=True); (fake / rel).write_text(src)
        (self.d / 'job_driver.py').write_text(JOB_DRIVER)
        self.v = r / 'content' / NAME; (self.v / 'voice').mkdir(parents=True); (self.v / 'status.md').write_text(STATUS)
        self.lines = self.v / 'voice/lines.json'
        self.lines.write_text(json.dumps([dict(p=i, s=0, sec='Hook', text=f'Line number {i}. It holds.', say=f'Line number {i}. It holds.') for i in range(n)]))

    def env(self, **extra):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('FAKE_', 'HF_', 'PICK_')) and (not k.startswith('YS_') or k == 'YS_HEAVY_LOCK')}
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='video/roundcase', VOICE_RETRY_S='0', HOME=str(self.d / 'home'), PYTHONUSERBASE=site.getuserbase(), **extra); return e      # GitHub installs packages per user: a fake HOME must not hide them

    def run(self, *a, cwd=None, **env):
        p = subprocess.run([sys.executable, *[str(x) for x in a]], capture_output=True, text=True, timeout=120, cwd=cwd or self.r, env=self.env(**env)); return p.returncode, p.stdout + p.stderr

    def records(self): return self.r / 'WORK/paid_runs'
    def go(self, *a, **env): return self.run(self.r / 'pipeline/voice/launch_job.py', 'vr', self.lines, '--jobs-per-seed', '1', '--go', *a, **env)
    def voiced(self, jobs=None): return sorted(int(x) for j in (self.jobs() if jobs is None else jobs) if not j['env'].get('SCORE_ONLY') for x in j['env']['ROWS'].split(','))
    def finish(self, jobs=None, **env):
        for j in self.jobs() if jobs is None else jobs:
            rc, out, w = self.work(j, **env)
            if rc: fails.append(f'a fake job failed: {out[-900:]}')
    def done_round(self):
        rc, out = self.go(); expect(rc == 0, f'launch: {out[-900:]}'); self.finish(); return len(self.jobs())
    def launch(self, *a): return self.run(self.r / 'pipeline/voice/launch_job.py', 'vr', self.lines, '--jobs-per-seed', '1', *a)      # no --round: the default
    def collect(self, *a, **env): return self.run(self.r / 'pipeline/voice/launch_job.py', 'vr', self.lines, '--collect', self.d / 'pick', *a, **env)

    def read(self, n, d):
        f = self.hub / n
        return json.loads(f.read_text()) if f.exists() else d
    def jobs(self): return self.read('jobs.json', [])
    def stage(self, jid, s): (self.hub / 'stages.json').write_text(json.dumps(dict(self.read('stages.json', {}), **{jid: s})))
    def rows(self, kind=''):
        f = self.r / 'sessions/costs.csv'
        return [r for r in csv.reader(open(f)) if r[0] != 'utc' and kind in r[4]] if f.exists() else []

    def work(self, job, **env):
        """run one fake job"""
        w = self.d / f"work_{job['id']}"; p = job['env']['VOICE_PREFIX']; shutil.rmtree(w, True); (w / p).mkdir(parents=True, exist_ok=True)
        shutil.copy(self.hub / 'files' / p / 'job_full.py', w / p / 'job_full.py')
        rc, out = self.run(self.d / 'job_driver.py', f'{p}/job_full.py', cwd=w, **job['env'], **env)
        self.stage(job['id'], 'COMPLETED' if rc == 0 else 'ERROR'); return rc, out, w


def test_round_end_to_end():
    R = Repo()
    rc, out = R.launch()
    expect(rc == 0 and 'dry run' in out and '4 jobs' in out and 'about $' in out and not R.jobs(), f'dry run of a round: {rc} {out[-500:]}')
    rc, out = R.launch('--go'); jobs = R.jobs()
    expect(rc == 0 and len(jobs) == 4, f'a round of 4 jobs: {rc} {len(jobs)} {out[-800:]}')
    if len(jobs) != 4: return
    voiced = sorted(int(x) for j in jobs for x in j['env']['ROWS'].split(','))
    expect(voiced == list(range(8)) and all(j['env']['SEEDS'] == 'base,2000,3000,4000' for j in jobs), f'every line once, four takes each: {[j["env"]["ROWS"] for j in jobs]}')
    expect(len(R.rows(' ESTIMATE ')) == 4 and not R.rows(' ACTUAL '), f'one ESTIMATE per job: {R.rows()}')
    rc, out = R.launch('--go')
    expect(rc == 0 and len(R.jobs()) == 4 and '8 with a job out' in out and len(R.rows(' ESTIMATE ')) == 4, f'the same command again must not launch: {len(R.jobs())} {out[-500:]}')
    rc, out = R.collect()
    expect(rc != 0 and 'not ready' in out and not (R.d / 'pick/takes.json').exists(), f'collect before the jobs ended: {rc} {out[-400:]}')
    works = []
    for j in jobs:
        rc, out, w = R.work(j); works.append(w)
        expect(rc == 0 and 'TIMING scored' in out, f'the job failed: {out[-1500:]}')
    if fails: return
    (R.hub / 'downloads.txt').write_text('')
    rc, out = R.collect(); expect(rc == 0, f'collect: {out[-1500:]}')
    if rc: return
    got = json.load(open(R.d / 'pick/takes.json'))
    wavs = [x for x in (R.hub / 'downloads.txt').read_text().split() if x.endswith('.wav')]
    expect(len(wavs) == 8, f'only the picked takes come back, got {len(wavs)}')
    expect(len(R.rows(' ACTUAL ')) == 4, f'one ACTUAL per job: {R.rows()}')
    # the same picks as one local run of pick_takes.py over all the takes, in today's folder layout
    dirs = []
    for sd in ('', '_2000', '_3000', '_4000'):
        d = R.d / f'takes{sd or "_base"}/wav'; d.mkdir(parents=True); dirs.append(d.parent)
        for w in works:
            for f in (w / 'wav').glob(f'[0-9][0-9][0-9]{sd}.wav'): shutil.copy(f, d / f.name)
    rc, out = R.run(R.r / 'pipeline/voice/pick_takes.py', '--local', 'test comparison', R.lines, R.d / 'direct', *dirs, PICK_CLOSE_MODEL='')
    expect(rc == 0, f'direct pick: {out[-1500:]}')
    if rc: return
    direct = json.load(open(R.d / 'direct/takes.json'))
    name = lambda o: (lambda f: f'{o["line"]:03d}.wav' if f in ('take_base.wav', f'{o["line"]:03d}.wav') else f.split('_')[-1])(pathlib.Path(o['pick']).name)
    expect(all(o['scored'] == 'cloud' for o in got) and all(o['scored'] == 'here' and o['why'] == 'test comparison' for o in direct), 'takes.json does not say where its picks were scored')
    # scoring here never happens by itself, and never writes over cloud picks
    before = (R.d / 'pick/takes.json').read_bytes(), [(R.d / 'pick/wav' / f'{n:03d}.wav').read_bytes() for n in range(8)]
    rc, out = R.run(R.r / 'pipeline/voice/pick_takes.py', R.lines, R.d / 'silent', *dirs)
    expect(rc != 0 and 'refused' in out and not (R.d / 'silent').exists() and '--local' not in out, f'a local pick without a stated reason: {rc} {out[-300:]}')
    rc, out = R.run(R.r / 'pipeline/voice/pick_takes.py', '--local', 'try again', R.lines, R.d / 'pick', *dirs, PICK_CLOSE_MODEL='')
    expect(rc != 0 and 'holds cloud picks' in out, f'local scoring wrote over the cloud picks: {rc} {out[-300:]}')
    expect(before == ((R.d / 'pick/takes.json').read_bytes(), [(R.d / 'pick/wav' / f'{n:03d}.wav').read_bytes() for n in range(8)]), 'the cloud picks changed')
    expect([name(o) for o in direct] == [name(o) for o in got], f'the round picks differ from a direct run: {[name(o) for o in got]} vs {[name(o) for o in direct]}')
    expect(len({'base' if name(o)[:3] == f"{o['line']:03d}" else name(o) for o in got}) > 1, 'the fixture does not discriminate: every pick is the same seed')
    for a, b in zip(direct, got):
        expect((R.d / 'direct/wav' / f"{a['line']:03d}.wav").read_bytes() == (R.d / 'pick/wav' / f"{b['line']:03d}.wav").read_bytes(), f"line {a['line']}: another wav")
    p = got[0]['all'][0]['prosody']
    expect(len(p['sentences']) == 2 and p['pauses'] == 1 and p['pause_share_ge_0_7s'] == 1.0 and p['sentences'][0]['gap_after'] == 0.8, f'prosody measures: {p}')
    expect(len(got[5]['all']) < 4 or all(x['acc'] >= 0.97 for x in got[5]['all']), 'a misheard take was kept')
    rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 4 and json.load(open(R.d / 'pick/takes.json')) == got, f'collect twice: {out[-400:]}')
    expect(all(o['scored'] == 'cloud' and len(o['scorer']) >= 16 for o in got), 'every pick says which scorer scored it')


def nothing_new(R, n, what, *a, **env):
    """the same content asked for again, in whatever shape: no job, no estimate, no voicing"""
    rc, out = R.go(*a, **env)      # (a clone that never launched books the rows of the jobs it finds: still one ESTIMATE a job at most)
    expect(rc == 0 and len(R.jobs()) == n and len(R.rows(' ESTIMATE ')) <= n, f'{what}: paid again: {rc} {n} -> {len(R.jobs())}, {len(R.rows(" ESTIMATE "))} estimates {out[-700:]}')


def test_finished_audio_is_never_paid_again_however_it_is_asked_for():
    R = Repo(); n = R.done_round()
    nothing_new(R, n, 'the same command')
    nothing_new(R, n, 'another split', '--jobs-per-seed', '2')
    nothing_new(R, n, 'another split with --again', '--jobs-per-seed', '3', '--again')
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'other', R.lines, '--go')
    expect(rc == 0 and len(R.jobs()) == n, f'another prefix: {rc} {len(R.jobs())} {out[-500:]}')
    f = R.r / 'pipeline' / 'voice' / 'job_full.py'; f.write_text(f.read_text() + '# a later fix\n')      # path built in parts: the dependency guard must not count this as running it (FAKE speech libraries)
    nothing_new(R, n, 'a fix to job_full.py', '--again')
    moved = R.v.parent / '2026-01-02-renamed'; R.v.rename(moved); R.v = moved; R.lines = moved / 'voice/lines.json'
    nothing_new(R, n, 'a renamed video folder')
    # one changed line is the only one voiced
    rows = json.loads(R.lines.read_text()); rows[2]['say'] = 'Line number 2. It holds firm.'; R.lines.write_text(json.dumps(rows))
    rc, out = R.go()
    expect(rc == 0 and R.voiced(R.jobs()[n:]) == [2], f'one changed line: {rc} {R.voiced(R.jobs()[n:])} {out[-500:]}')


def test_a_fresh_clone_pays_nothing_and_books_what_was_paid():
    R = Repo(); n = R.done_round()
    B = Repo(hub=R.hub)      # another clone: no run records, an empty ledger
    rc, out = B.collect()
    expect(rc == 0 and len(B.rows(' ACTUAL ')) == n and len(B.rows(' ESTIMATE ')) == n, f'collect in a fresh clone books one ESTIMATE and one ACTUAL a job: {rc} {len(B.rows())} {out[-700:]}')
    rc, out = B.collect()
    expect(rc == 0 and len(B.rows(' ACTUAL ')) == n, f'and only once: {len(B.rows())}')
    nothing_new(B, n, 'a fresh clone')


def test_a_download_that_fails_is_not_a_failed_job():
    R = Repo(); n = R.done_round()
    before = sorted((p.name, p.read_text()) for p in R.records().glob('*.json'))
    for what in ('score', 'take_'):      # 'score' also names the old single scores.json of a job
        rc, out = R.collect(FAKE_DL_FAIL=what)
        expect(rc != 0 and 'could not read' in out and '--go' not in out.split('STOPPED')[-1] and not (R.d / 'pick/takes.json').exists(), f'{what} not readable: {rc} {out[-500:]}')
    after = sorted((p.name, p.read_text()) for p in R.records().glob('*.json'))
    expect(all(json.loads(t)['stage'] == 'COMPLETED' for _, t in after) and len(before) == len(after), 'a download error changed what a record says the job did')
    nothing_new(R, n, 'after a failed download')
    rc, out = R.collect(); expect(rc == 0 and len(R.rows(' ACTUAL ')) == n, f'the same command again: {rc} {out[-400:]}')


def test_a_hub_that_does_not_answer_launches_nothing():
    for env in (dict(FAKE_PATHS_FAIL='1'), dict(FAKE_LIST_FAIL='1')):
        R = Repo(); R.done_round(); n = len(R.jobs())
        rc, out = R.go(**env)
        expect(rc != 0 and len(R.jobs()) == n, f'{env}: {rc} {len(R.jobs())} {out[-500:]}')
        R = Repo(); rc, out = R.go(**env)
        expect(rc != 0 and not R.jobs() and not R.rows(), f'{env} before the first launch: {rc} {out[-500:]}')


def test_jobs_still_out_and_a_killed_launcher():
    R = Repo(); rc, out = R.go(); jobs = R.jobs()
    expect(rc == 0 and len(jobs) == 4, f'setup: {out[-500:]}')
    nothing_new(R, 4, 'while the jobs are out', '--jobs-per-seed', '2')
    B = Repo(hub=R.hub); nothing_new(B, 4, 'another clone while the jobs are out')
    rc, out = R.collect(); expect(rc != 0 and 'not ready' in out, f'collect while out: {rc} {out[-300:]}')
    R = Repo(); rc, out = R.go(FAKE_DIE_AFTER='2')
    expect(rc == 9 and len(R.jobs()) == 2, f'fixture: killed after two launches: {rc} {len(R.jobs())}')
    rc, out = R.go()
    if rc and 'abandon' in out:      # the launch that was cut: it may exist, so it is looked at, never repeated blind
        tag = out.split('paidjob.py abandon ')[1].split()[0]; R.run(R.r / 'pipeline/paidjob.py', 'abandon', tag); rc, out = R.go()
    expect(rc == 0 and R.voiced() == list(range(8)), f'after a kill every line is voiced by exactly one job: {rc} {R.voiced()} {out[-700:]}')


def test_two_clients_at_the_same_moment():
    R = Repo(); R.go(); B = Repo(hub=R.hub)
    rc, out = B.run(B.r / 'pipeline/voice/launch_job.py', 'vr', B.lines, '--jobs-per-seed', '2', '--go', FAKE_BLIND='10')      # B saw nothing when it asked
    stages = json.loads((R.hub / 'stages.json').read_text()) if (R.hub / 'stages.json').exists() else {}
    alive = [j for j in R.jobs() if stages.get(j['id']) != 'CANCELED']
    expect(rc == 0 and len(R.jobs()) > 4 and R.voiced(alive) == list(range(8)), f'the younger jobs cancel themselves: {rc} {len(R.jobs())} {R.voiced(alive)} {out[-900:]}')


def test_a_scorer_change_scores_again_and_never_voices_again():
    R = Repo(); n = R.done_round()
    f = R.r / 'pipeline/voice/known_names.txt'; f.write_text(f.read_text() + 'Lime\n')
    nothing_new(R, n, 'a name that no line holds')
    rows = json.loads(R.lines.read_text()); rows[3]['text'] = 'Line number 3. It holds Quillon.'; R.lines.write_text(json.dumps(rows))
    rc, out = R.go(); new = R.jobs()[n:]
    expect(rc == 0 and len(new) == 1 and new[0]['env']['SCORE_ONLY'] == '1' and new[0]['env']['ROWS'] == '3', f'a changed written text is scored again, not voiced: {rc} {[j["env"]["ROWS"] for j in new]} {out[-600:]}')
    R.finish(new, FAKE_NO_GPU='1'); n = len(R.jobs())
    f.write_text(f.read_text() + 'Quillon\n')
    rc, out = R.collect()
    expect(rc != 0 and 'not scored by this scorer' in out and not (R.d / 'pick/takes.json').exists(), f'old scores after a new name: {rc} {out[-500:]}')
    rc, out = R.go(); new = R.jobs()[n:]
    expect(rc == 0 and [j['env']['ROWS'] for j in new] == ['3'] and new[0]['env']['SCORE_ONLY'] == '1', f'only the line that holds the new name: {rc} {[j["env"]["ROWS"] for j in new]}')
    R.finish(new, FAKE_NO_GPU='1'); n = len(R.jobs())
    g = R.r / 'pipeline/voice/pick_takes.py'; g.write_text(g.read_text() + '# a fix to the scorer\n')
    rc, out = R.collect(); expect(rc != 0 and 'not scored by this scorer' in out, f'old scores after a scorer fix: {rc} {out[-500:]}')
    rc, out = R.go(); new = R.jobs()[n:]
    expect(rc == 0 and new and all(j['env']['SCORE_ONLY'] == '1' for j in new) and sorted(int(x) for j in new for x in j['env']['ROWS'].split(',')) == list(range(8)), f'a scorer fix re-scores every line: {rc} {out[-600:]}')
    R.finish(new, FAKE_NO_GPU='1')
    rc, out = R.collect(); expect(rc == 0, f'collect after re-scoring: {out[-600:]}')


def test_a_video_of_63_lines_is_scored_again_at_the_default_timeout():
    R = Repo(n=63); n = R.done_round()
    g = R.r / 'pipeline/voice/pick_takes.py'; g.write_text(g.read_text() + '# a fix to the scorer\n')
    rc, out = R.go(); new = R.jobs()[n:]
    expect(rc == 0 and len(new) == 2 and all(j['env']['SCORE_ONLY'] == '1' and j['timeout'] == 1800 for j in new) and sorted(int(x) for j in new for x in j['env']['ROWS'].split(',')) == list(range(63)),
           f'63 finished lines, a changed scorer, the same command: {rc} {len(new)} jobs {out[-500:]}')


def test_two_machines_with_different_scorers_never_share_a_scorer():
    R = Repo(); R.go(); jobs = R.jobs(); B = Repo(hub=R.hub)
    g = B.r / 'pipeline/voice/pick_takes.py'; s = g.read_text(); g.write_text(s.replace('live=round(live, 2)', 'live=round(live + 100, 2)'))
    expect(g.read_text() != s, 'fixture: the other scorer is the same')
    rc, out = B.run(B.r / 'pipeline/voice/launch_job.py', 'vr', B.lines, '--jobs-per-seed', '1', '--go', FAKE_BLIND='10')      # B saw nothing when it asked
    expect(rc == 0 and len(R.jobs()) == 8, f'B launches, then cancels: {rc} {len(R.jobs())} {out[-700:]}')
    R.finish(jobs); rc, out = R.collect()
    if rc: return expect(False, f'A collects: {out[-700:]}')
    lives = [t['live'] for o in json.load(open(R.d / 'pick/takes.json')) for t in o['all']]
    expect(max(lives) < 100, f"the other machine's scorer made scores filed under this one's key: {max(lives)}")


def test_collect_says_which_job_is_still_running():
    R = Repo(); R.go(); jobs = R.jobs(); R.finish(); R.stage(jobs[3]['id'], 'RUNNING')
    rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 3 and f"job {jobs[3]['id']} is still running" in out and '--collect command again' in out, f'a job still out: {rc} {len(R.rows(" ACTUAL "))} {out[-500:]}')
    R.stage(jobs[3]['id'], 'COMPLETED'); rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 4 and 'still running' not in out, f'and the books complete: {rc} {len(R.rows(" ACTUAL "))} {out[-500:]}')


def test_an_inserted_line_voices_it_and_every_line_after_it():
    R = Repo(); n = R.done_round(); rows = json.loads(R.lines.read_text())
    rows.insert(5, dict(rows[0], text='Line number 8. It holds.', say='Line number 8. It holds.')); R.lines.write_text(json.dumps(rows))
    rc, out = R.go()
    expect(rc == 0 and R.voiced(R.jobs()[n:]) == [5, 6, 7, 8], f'what the template page says: {rc} {R.voiced(R.jobs()[n:])} {out[-500:]}')


def test_failed_scoring_costs_no_second_voicing():
    R = Repo(); R.go(); jobs = R.jobs()
    R.finish(jobs[:3]); rc, out, w = R.work(jobs[3], FAKE_SCORING_DIES='1')
    expect(rc != 0, f'fixture: {out[-600:]}')
    rc, out = R.collect('--wait')
    expect(rc != 0 and 'voiced but not scored' in out and 'local' not in out.split('COLLECT:')[-1].lower() and not (R.d / 'pick/takes.json').exists(), f'collect with a failed job: {rc} {out[-600:]}')
    rc, out = R.go(); new = R.jobs()[4:]
    expect(rc == 0 and len(new) == 1 and new[0]['env']['SCORE_ONLY'] == '1' and new[0]['env']['ROWS'] == jobs[3]['env']['ROWS'], f'only a score job: {rc} {out[-600:]}')
    R.finish(new, FAKE_NO_GPU='1'); rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 5 and len(R.rows(' ESTIMATE ')) == 5, f'after it: {rc} {out[-600:]}')


def test_hook_first_then_the_whole_video():
    R = Repo(); rows = json.loads(R.lines.read_text())
    for r in rows[2:]: r['sec'] = 'Body'
    R.lines.write_text(json.dumps(rows)); rc, out = R.go('--hook-only')
    if rc: return expect(False, f'hook round: {out[-600:]}')
    hook = R.voiced(); R.finish(); n = len(R.jobs())
    rc, out = R.collect('--hook-only'); expect(rc == 0, f'hook collect: {out[-600:]}')
    rc, out = R.go()
    expect(rc == 0 and R.voiced(R.jobs()[n:]) == [i for i in range(8) if i not in hook], f'the hook is not voiced twice: {hook} {R.voiced(R.jobs()[n:])} {out[-500:]}')


def test_a_score_that_is_not_a_number_is_refused():
    R = Repo(); R.go(); jobs = R.jobs()
    bad = [j for j in jobs if '2' in j['env']['ROWS'].split(',')][0]
    rc, out, w = R.work(bad, FAKE_NAN_LINE='2')
    expect(rc != 0 and 'not a number' in out, f'a job with a NaN score must fail: {rc} {out[-600:]}')
    R.finish([j for j in jobs if j is not bad]); rc, out = R.go(); R.finish(R.jobs()[4:])
    rc, out = R.collect(); expect(rc == 0, f'after the re-score: {out[-600:]}')
    f = sorted((R.hub / 'files/cas/voice').glob('*/score_*.json'))[0]; good = f.read_text()
    for change, why in ((lambda d: d['takes'][0].update(live=float('nan')), 'NaN'), (lambda d: d.update(line=99), 'another line'), (lambda d: d.update(n_takes=3), 'takes'), (lambda d: d['takes'][0].update(path='777.wav'), 'take')):
        d = json.loads(good); change(d); f.write_text(json.dumps(d)); rc, out = R.collect()
        expect(rc != 0 and 'refused' in out, f'{why}: {rc} {out[-400:]}')


def test_too_many_requests_costs_nothing():
    R = Repo(); rc, out = R.go(FAKE_429='2')
    expect(rc == 0 and len(R.jobs()) == 4 and not R.rows(' ACTUAL '), f'a 429 is waited out: {rc} {len(R.jobs())} {out[-600:]}')
    R = Repo(); rc, out = R.go(FAKE_429='99')
    expect(rc != 0 and not R.jobs() and R.rows(' ACTUAL ') and all(float(r[6]) == 0 for r in R.rows(' ACTUAL ')), f'a refused launch books $0 by itself: {rc} {R.rows()} {out[-500:]}')
    rc, out = R.go(); expect(rc == 0 and len(R.jobs()) == 4, f'and the next run launches: {rc} {out[-500:]}')


def test_round_money():
    R = Repo()
    rc, out = R.go('--timeout', '14400')      # 4 jobs x 4 h x $0.40 = $6.40
    expect(rc != 0 and 'REFUSED' in out and 'whole voice round' in out and not R.jobs() and not R.rows() and not list((R.hub / 'files').iterdir()), f'a round over the run limit: {rc} {out[-600:]}')
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--seeds', '2000', '--go')
    expect(rc != 0 and 'R13' in out and not R.jobs(), f'two takes a line is not a round: {out[-300:]}')
    R.engine = lambda **k: (R.r / 'ops/engine.json').write_text(json.dumps(dict(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on'), **k)))
    R.engine(paid_jobs='off'); rc, out = R.go()
    expect(rc != 0 and not R.jobs() and not R.rows() and not list((R.hub / 'files').iterdir()), f'paid jobs off: the round uploaded or launched: {rc} {out[-300:]}')
    R.engine(video_budget_usd=0.5); rc, out = R.go()      # 4 jobs x $0.20 = $0.80
    expect(rc != 0 and 'video budget' in out and '(4 voice jobs' in out and not R.jobs() and not list((R.hub / 'files').iterdir()), f'a round over the video budget: {rc} {out[-900:]}')
    # another job of this video still open is counted at its worst case by the round check too, so no round stops half-way
    R.engine(video_budget_usd=2.0)
    R.records().mkdir(parents=True, exist_ok=True)
    (R.records() / 'other-pictures.json').write_text(json.dumps(dict(tag='other-pictures', kind='pictures', video=NAME, key='k', items=['a'], state='open', job_id=None, stage=None, est=0.1, worst=1.6,
                                                                    actual_written=False, created='2026-01-01T00:00:00Z', root=str(R.r))))
    rc, out = R.go()
    expect(rc != 0 and 'video budget' in out and not R.jobs(), f'the whole round must be refused before the first launch: {rc} {len(R.jobs())} {out[-700:]}')


def test_shards():
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import launch_job as lj
    w = {i: 20 + 7 * (i % 9) for i in range(63)}
    a = lj.plan_shards(w, 12); expect(len(a) == 12 and sorted(sum(a, [])) == list(range(63)) and a == lj.plan_shards(w, 12) and max(map(len, a)) <= 8, f'shards: {a}')
    expect(12 * lj.ROUND_TIMEOUT / 3600 * lj.PRICE_H <= 3 and lj.SETUP_MIN + 8 * 4 * lj.TAKE_S / 60 < lj.ROUND_TIMEOUT / 60 / 1.2, 'the default round must fit its own timeout and the run limit')


def test_every_input_of_a_take_changes_its_key():
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import launch_job as lj
    rows = [dict(text=f'Line {i}.', say=f'Line {i}.') for i in range(3)]; files = lj.snapshot()
    key = lambda r=rows, seeds=lj.ROUND_SEEDS, exag='0.65', cfg='0.35', f=files: [k['audio'] for k in lj.line_keys(r, seeds, exag, cfg, f)[1]]
    base = key()
    job = files['job_full.py'].decode(); mark = lj.MARKS[1]
    said = [dict(rows[0], say='Line 0!')] + rows[1:]
    for what, got in (('the spoken text', key(said)[:1]), ('the row', key([rows[1], rows[0], rows[2]])[:1]), ('the seeds', key(seeds='2000,3000,4001')), ('exag', key(exag='0.7')), ('cfg', key(cfg='0.4')),
                      ('the reference clip', key(f=dict(files, **{'fenrir_ref.wav': b'another'}))), ('a new line in the synthesis', key(f=dict(files, **{'job_full.py': job.replace('    ' + mark, '    w=w*0.5\n    ' + mark).encode()}))),
                      ('a changed seed line', key(f=dict(files, **{'job_full.py': job.replace('manual_seed(7)', 'manual_seed(8)').encode()})))):
        expect(all(a != b for a, b in zip(got, base)), f'{what} must change the audio key')
    for name in ('CB_VERSION', 'CB_REPO', 'CB_REV', 'IMAGE', 'FLAVOR'):
        old = getattr(lj, name); setattr(lj, name, old + 'x'); got = key(); setattr(lj, name, old)
        expect(all(a != b for a, b in zip(got, base)), f'{name} must change the audio key')
    expect(key([dict(r, text='Another caption.') for r in rows]) == base and key(f=dict(files, **{'job_full.py': (job + '# later\n').encode()})) == base, 'what does not change the sound must keep the key')
    a, b = job.split(lj.MARKS[0])[1].split(mark)[0], job
    for call in ('manual_seed(', 'm.generate(', 'torchaudio.save(', 'from_local(', 'prepare_conditionals(', 'hf_hub_download(CB_REPO'):
        expect(a.count(call) == b.count(call) > 0, f'{call} must stand inside the synthesis marks of job_full.py')
    for name, want in (('CHATTERBOX_VERSION', lj.CB_VERSION), ('CHATTERBOX_REV', lj.CB_REV), ('CHATTERBOX_WEIGHTS', lj.CB_REPO)):
        expect(f"os.environ.get('{name}','{want}')" in job, f'{name}: job_full.py and launch_job.py pin different engines')


def test_a_line_that_failed_twice_waits_however_it_is_split():
    R = Repo(); R.go(); jobs = R.jobs()
    for j in jobs: R.work(j, FAKE_GEN_FAIL='2')
    rc, out = R.go(); new = R.jobs()[4:]
    expect(rc == 0 and len(new) == 1, f'the first retry: {rc} {len(new)} {out[-600:]}')
    if len(new) != 1: return
    R.work(new[0], FAKE_GEN_FAIL='2'); n = len(R.jobs())
    for split in ('1', '2', '3'):
        rc, out = R.go('--jobs-per-seed', split)
        expect(rc != 0 and 'two failed jobs' in out and len(R.jobs()) == n, f'the third try (split {split}): {rc} {len(R.jobs()) - n} {out[-600:]}')
    rc, out = R.go('--again'); expect(rc == 0 and len(R.jobs()) == n + 1, f'--again: {rc} {out[-500:]}')


def test_a_round_cut_short_does_not_grow():
    R = Repo(n=63); rc, out = R.go('--jobs-per-seed', '3', FAKE_REFUSE_AFTER='8')
    expect(rc != 0 and len(R.jobs()) == 8, f'fixture: {rc} {len(R.jobs())} {out[-500:]}')
    R.records()      # 8 jobs are out: $1.60 held at worst case
    (R.r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=2.2, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
    rc, out = R.go('--jobs-per-seed', '3')
    expect(rc != 0 and '$1.60 already held' in out and len(R.jobs()) == 8, f'the round, not each part, against the run limit: {rc} {out[-700:]}')
    (R.r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
    rc, out = R.go('--jobs-per-seed', '3')
    expect(rc == 0 and len(R.jobs()) == 12 and R.voiced() == list(range(63)), f'the rest takes the jobs it needs, not twelve more: {rc} {len(R.jobs())} {out[-500:]}')


def test_a_line_edited_during_the_launch_changes_nothing():
    R = Repo(); rc, out = R.go(FAKE_EDIT=str(R.lines))
    sent = [json.loads((R.hub / 'files' / j['env']['VOICE_PREFIX'] / 'lines.json').read_text()) for j in R.jobs()]
    expect(rc == 0 and sent and all(r['say'].endswith('It holds.') for x in sent for r in x), f'a job was sent other words than its keys name: {rc} {out[-500:]}')


def test_a_dataset_that_refuses_commits_is_waited_out():
    R = Repo(); R.go()
    for j in R.jobs()[:1]:
        rc, out, w = R.work(j, FAKE_429_SAVES='8', SAVE_WAIT_S='0')
        expect(rc == 0 and list((R.hub / 'files/cas/voice').glob('*/take_base.wav')), f'finished audio was lost to a commit limit: {rc} {out[-700:]}')


def test_seeds_are_whole_numbers_each_once():
    for bad in ('2000,2000,3000', '2000,x,3000', '2000,3000,4000,'):
        R = Repo(); rc, out = R.go('--seeds', bad)
        expect(rc != 0 and '--seeds' in out and not R.jobs() and not R.rows(), f'{bad!r}: {rc} {out[-300:]}')
    R = Repo(); rc, out = R.go('--seeds', '2000, 3000, 4000')
    expect(rc == 0 and R.jobs() and all(j['env']['SEEDS'] == 'base,2000,3000,4000' for j in R.jobs()), f'spaces: {rc} {out[-300:]}')


def test_a_damaged_score_file_or_take_is_refused_and_can_be_mended():
    R = Repo(); n = R.done_round()
    f = sorted((R.hub / 'files/cas/voice').glob('*/score_*.json'))[0]; f.write_text(f.read_text()[:50])
    rc, out = R.collect(); expect(rc != 0 and 'damaged' in out and '--again' in out and not (R.d / 'pick/takes.json').exists(), f'a cut score file: {rc} {out[-500:]}')
    rc, out = R.go('--again'); new = R.jobs()[n:]
    expect(rc == 0 and len(new) == 1 and new[0]['env']['SCORE_ONLY'] == '1', f'--again scores it again: {rc} {len(new)} {out[-500:]}')
    R.finish(new, FAKE_NO_GPU='1'); rc, out = R.collect(); expect(rc == 0, f'and collects: {out[-500:]}')
    for t in (R.hub / 'files/cas/voice').glob('*/take_*.wav'): t.write_bytes(b'')
    (R.d / 'pick/takes.json').unlink()
    rc, out = R.collect(); expect(rc != 0 and 'not the audio that was scored' in out and not (R.d / 'pick/takes.json').exists(), f'emptied takes: {rc} {out[-500:]}')


def test_a_long_list_of_files_is_asked_in_blocks():
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import launch_job as lj, types
    asked = []
    api = types.SimpleNamespace(get_paths_info=lambda repo, paths, **k: (asked.append(len(paths)), [types.SimpleNamespace(path=p) for p in paths])[1])
    got = lj.present(api, [f'p{i}' for i in range(815)])
    expect(len(got) == 815 and max(asked) <= 100 and sum(asked) == 815, f'blocks: {asked}')


def test_single_is_the_only_one_job_path():
    R = Repo()
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--go')
    expect(rc == 0 and len(R.jobs()) == 8 and all('AUDIO_KEYS' in j['env'] for j in R.jobs()), f'the plain command is a voice round: {rc} {len(R.jobs())} {out[-500:]}')
    R = Repo()
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--single', '--only', '1', '--go')
    expect(rc == 0 and len(R.jobs()) == 1 and 'ROWS' not in R.jobs()[0]['env'] and 'not a voice round' in out, f'--single is one unscored job: {rc} {out[-500:]}')


# the scores of real takes: SpaceX v4, 19 Dec 2026 (63 passages x 4 takes), scored by pick_takes.py as it was before this change, and what it picked
def test_replay_v4():
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import pick_takes as pt
    d = json.loads((ROOT / 'tests/fixtures/voice_v4_scores.json').read_text())
    keys = d['keys']
    takes = [[dict(zip(keys, c)) for c in line] for line in d['takes']]
    texts = ['why?' if q else 'so.' for q in d['question']]
    expect(len(takes) == 63 and sum(map(len, takes)) > 150, 'fixture')
    expect(pt.choose(texts, takes) == d['picked'], 'choose() picks other takes than the old script did on the real v4 scores')
    for line in takes:
        for c in line: c['prosody'] = dict(level_sd_st=99, pauses=99)
    expect(pt.choose(texts, takes) == d['picked'], 'the prosody measures changed a pick')


for name, f in list(globals().items()):
    if name.startswith('test_') and (len(sys.argv) < 2 or name[5:] in sys.argv[1:]): f()
print('\n'.join(fails) if fails else 'voice round test: all good'); sys.exit(1 if fails else 0)
