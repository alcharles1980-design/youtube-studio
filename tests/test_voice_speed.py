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
def upload_file(*, path_or_fileobj, path_in_repo, **k): _put(path_in_repo, path_or_fileobj)
def upload_folder(*, folder_path, path_in_repo, **k):
    for f in pathlib.Path(folder_path).rglob('*'):
        if f.is_file(): _put(path_in_repo + '/' + f.relative_to(folder_path).as_posix(), f)
def hf_hub_download(repo, path, repo_type=None, local_dir=None, revision=None, **k):
    if repo != 'Greattests/cu-tts-test': return '/nowhere/' + path
    if not (F / path).exists(): raise FileNotFoundError(path)
    with open(D / 'downloads.txt', 'a') as h: h.write(path + '\n')
    if not local_dir: return str(F / path)
    out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(F / path, out); return str(out)
def _job(j):
    st = _load('stages.json', {}).get(j['id'], 'RUNNING')
    return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=st), durations=types.SimpleNamespace(running_secs=360), started_at=None, finished_at=None)
class HfApi:
    upload_file = staticmethod(upload_file)
    def run_job(self, **k):
        jobs = _load('jobs.json', []); j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], env=k['env'], command=k['command'], timeout=k['timeout']); jobs.append(j); _save('jobs.json', jobs); return _job(j)
    def list_jobs(self, labels=None, **k): return [_job(j) for j in _load('jobs.json', []) if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id):
        for j in _load('jobs.json', []):
            if j['id'] == job_id: return _job(j)
        raise KeyError('404')
'''

# fake speech: a take is a flat signal; sample 0 = the line number, sample 1 = the pitch (the seed decides it). Line 5's base take is "heard" wrong.
LIBS = {
    'torch/__init__.py': "seed=[0]\ndef manual_seed(s): seed[0]=s\n",
    'torchaudio/__init__.py': "import soundfile as sf\ndef save(p, w, sr): sf.write(p, w, sr, subtype='FLOAT')\n",
    'chatterbox/__init__.py': '',
    'chatterbox/tts.py': '''import numpy as np, re, torch
class ChatterboxTTS:
    sr = 16000
    @classmethod
    def from_local(cls, *a): return cls()
    def prepare_conditionals(self, *a, **k): pass
    def generate(self, say, **k):
        n = int(re.search(r'\\d+', say).group()); s = torch.seed[0]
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
    def __init__(self, n=8):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_voiceround_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        for rel in ('scripts', 'pipeline'): shutil.copytree(ROOT / rel, r / rel, ignore=shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*'))
        (r / 'pipeline/voice/fenrir_ref.wav').write_bytes(b'ref')
        (r / 'pipeline/qa/contract_check.py').write_text('def bare_dates(s): return []\nif __name__ == "__main__": print("contract_check: PASS (stand-in)")\n')
        for x in ('sessions', 'memory', 'ops'): (r / x).mkdir()
        (r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
        self.hub = self.d / 'hub'; (self.hub / 'files').mkdir(parents=True)
        fake = self.d / 'fake'
        for rel, src in dict(LIBS, **{'huggingface_hub/__init__.py': FAKE_HUB}).items():
            (fake / rel).parent.mkdir(parents=True, exist_ok=True); (fake / rel).write_text(src)
        (self.d / 'job_driver.py').write_text(JOB_DRIVER)
        self.v = r / 'content' / NAME; (self.v / 'voice').mkdir(parents=True); (self.v / 'status.md').write_text(STATUS)
        self.lines = self.v / 'voice/lines.json'
        self.lines.write_text(json.dumps([dict(p=i, s=0, sec='Hook', text=f'Line number {i}. It holds.', say=f'Line number {i}. It holds.') for i in range(n)]))

    def env(self, **extra):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('FAKE_', 'HF_', 'PICK_')) and (not k.startswith('YS_') or k == 'YS_HEAVY_LOCK')}
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='video/roundcase', HOME=str(self.d / 'home'), PYTHONUSERBASE=site.getuserbase(), **extra); return e      # GitHub installs packages per user: a fake HOME must not hide them

    def run(self, *a, cwd=None, **env):
        p = subprocess.run([sys.executable, *[str(x) for x in a]], capture_output=True, text=True, timeout=120, cwd=cwd or self.r, env=self.env(**env)); return p.returncode, p.stdout + p.stderr

    def launch(self, *a): return self.run(self.r / 'pipeline/voice/launch_job.py', 'vr', self.lines, '--jobs-per-seed', '1', *a)      # no --round: the default
    def collect(self, *a): return self.run(self.r / 'pipeline/voice/launch_job.py', 'vr', self.lines, '--collect', self.d / 'pick', *a)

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
        w = self.d / f"work_{job['id']}"; p = job['env']['VOICE_PREFIX']; (w / p).mkdir(parents=True, exist_ok=True)
        shutil.copy(self.hub / 'files' / p / 'job_full.py', w / p / 'job_full.py')
        rc, out = self.run(self.d / 'job_driver.py', f'{p}/job_full.py', cwd=w, **job['env'], **env)
        self.stage(job['id'], 'COMPLETED' if rc == 0 else 'ERROR'); return rc, out, w


def test_round_end_to_end():
    R = Repo()
    rc, out = R.launch()
    expect(rc == 0 and 'dry run' in out and '4 jobs' in out and not R.jobs(), f'dry run of a round: {rc} {out[-500:]}')
    rc, out = R.launch('--go'); jobs = R.jobs()
    expect(rc == 0 and len(jobs) == 4, f'a round of 4 jobs: {rc} {len(jobs)} {out[-800:]}')
    if len(jobs) != 4: return
    voiced = sorted(int(x) for j in jobs for x in j['env']['ROWS'].split(','))
    expect(voiced == list(range(8)) and all(j['env']['SEEDS'] == 'base,2000,3000,4000' for j in jobs), f'every line once, four takes each: {[j["env"]["ROWS"] for j in jobs]}')
    expect(len(R.rows(' ESTIMATE ')) == 4 and not R.rows(' ACTUAL '), f'one ESTIMATE per job: {R.rows()}')
    rc, out = R.launch('--go')
    expect(rc == 0 and len(R.jobs()) == 4 and 'adopted' in out and len(R.rows(' ESTIMATE ')) == 4, f'the same command again must adopt, not launch: {len(R.jobs())} {out[-500:]}')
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
    name = lambda o: pathlib.Path(o['pick']).name
    expect(all(o['scored'] == 'cloud' for o in got) and all(o['scored'] == 'here' and o['why'] == 'test comparison' for o in direct), 'takes.json does not say where its picks were scored')
    # scoring here never happens by itself, and never writes over cloud picks
    before = (R.d / 'pick/takes.json').read_bytes(), [(R.d / 'pick/wav' / f'{n:03d}.wav').read_bytes() for n in range(8)]
    rc, out = R.run(R.r / 'pipeline/voice/pick_takes.py', R.lines, R.d / 'silent', *dirs)
    expect(rc != 0 and 'refused' in out and not (R.d / 'silent').exists() and '--local' not in out, f'a local pick without a stated reason: {rc} {out[-300:]}')
    rc, out = R.run(R.r / 'pipeline/voice/pick_takes.py', '--local', 'try again', R.lines, R.d / 'pick', *dirs, PICK_CLOSE_MODEL='')
    expect(rc != 0 and 'holds cloud picks' in out, f'local scoring wrote over the cloud picks: {rc} {out[-300:]}')
    expect(before == ((R.d / 'pick/takes.json').read_bytes(), [(R.d / 'pick/wav' / f'{n:03d}.wav').read_bytes() for n in range(8)]), 'the cloud picks changed')
    expect([name(o) for o in direct] == [name(o) for o in got], f'the round picks differ from a direct run: {[name(o) for o in got]} vs {[name(o) for o in direct]}')
    expect(len({name(o).split('_')[-1] for o in got}) > 1, 'the fixture does not discriminate: every pick is the same seed')
    for a, b in zip(direct, got):
        expect((R.d / 'direct/wav' / f"{a['line']:03d}.wav").read_bytes() == (R.d / 'pick/wav' / f"{b['line']:03d}.wav").read_bytes(), f"line {a['line']}: another wav")
    p = got[0]['all'][0]['prosody']
    expect(len(p['sentences']) == 2 and p['pauses'] == 1 and p['pause_share_ge_0_7s'] == 1.0 and p['sentences'][0]['gap_after'] == 0.8, f'prosody measures: {p}')
    expect(len(got[5]['all']) < 4 or all(x['acc'] >= 0.97 for x in got[5]['all']), 'a misheard take was kept')
    rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 4 and json.load(open(R.d / 'pick/takes.json')) == got, f'collect twice: {out[-400:]}')
    rc, out = R.launch('--go')
    expect(rc == 0 and len(R.jobs()) == 4 and 'done already' in out, f'a finished round must not be launched again: {rc} {len(R.jobs())} {out[-500:]}')
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--jobs-per-seed', '2', '--go')
    expect(rc != 0 and 'another split' in out and len(R.jobs()) == 4, f'another split of a done round would pay twice: {rc} {out[-400:]}')


def test_failed_job_is_redone_in_the_cloud_only():
    R = Repo(); R.launch('--go'); jobs = R.jobs()
    expect(len(jobs) == 4, 'setup')
    if len(jobs) != 4: return
    for j in jobs[:3]: R.work(j)
    rc, out, w = R.work(jobs[3], FAKE_SCORING_DIES='1')
    expect(rc != 0 and list((R.hub / 'files' / jobs[3]['env']['VOICE_PREFIX'] / 'wav').glob('*.wav')), f'a scoring failure must fail the job after its takes are saved: {rc} {out[-600:]}')
    rc, out = R.collect('--wait')
    expect(rc != 0 and 'no scores from vr-p04of04' in out and 'run the same launch command with --go again' in out and not (R.d / 'pick/takes.json').exists(), f'collect with a failed job: {rc} {out[-600:]}')
    expect('local' not in out.split('COLLECT:')[-1].lower(), 'the message suggests a local run')
    rc, out = R.launch('--go')
    expect(rc == 0 and len(R.jobs()) == 5 and R.jobs()[4]['env']['VOICE_PREFIX'] == 'vr-p04of04', f'only the failed job is launched again: {rc} {len(R.jobs())} {out[-600:]}')
    if len(R.jobs()) != 5: return
    R.work(R.jobs()[4]); rc, out = R.collect()
    expect(rc == 0 and len(R.rows(' ACTUAL ')) == 5 and len(R.rows(' ESTIMATE ')) == 5, f'after the retry: {rc} {out[-600:]} {R.rows()}')


def test_round_money():
    R = Repo()
    rc, out = R.launch('--timeout', '14400', '--go')      # 4 jobs x 4 h x $0.40 = $6.40
    expect(rc != 0 and 'REFUSED' in out and 'whole voice round' in out and not R.jobs() and not R.rows() and not list((R.hub / 'files').iterdir()), f'a round over the run limit: {rc} {out[-600:]}')
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--seeds', '2000', '--go')
    expect(rc != 0 and 'R13' in out and not R.jobs(), f'two takes a line is not a round: {out[-300:]}')
    R.engine = lambda **k: (R.r / 'ops/engine.json').write_text(json.dumps(dict(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on'), **k)))
    R.engine(paid_jobs='off'); rc, out = R.launch('--go')
    expect(rc != 0 and not R.jobs() and not R.rows() and not list((R.hub / 'files').iterdir()), f'paid jobs off: the round uploaded or launched: {rc} {out[-300:]}')
    R.engine(video_budget_usd=0.5); rc, out = R.launch('--go')      # 4 jobs x $0.20 = $0.80
    expect(rc != 0 and 'video budget' in out and '(4 voice jobs' in out and not R.jobs() and not list((R.hub / 'files').iterdir()), f'a round over the video budget: {rc} {out[-900:]}')
    R.engine()
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); import launch_job as lj
    rows = [dict(say='x' * (20 + 7 * (i % 9)), text='x') for i in range(63)]
    a = lj.plan_shards(rows, 12); expect(len(a) == 12 and sorted(sum(a, [])) == list(range(63)) and a == lj.plan_shards(rows, 12) and max(map(len, a)) <= 8, f'shards: {a}')
    jobs = [dict(prefix=str(k), rows=x, takes=4) for k, x in enumerate(a)]
    expect(3 * 0.0 + len(jobs) * lj.ROUND_TIMEOUT / 3600 * lj.PRICE_H <= 3 and lj.SETUP_MIN + 8 * 4 * lj.TAKE_S / 60 < lj.ROUND_TIMEOUT / 60 / 1.2, 'the default round must fit its own timeout and the run limit')


def test_again_and_a_fixed_job_never_pay_for_done_jobs():
    R = Repo(); R.launch('--go'); jobs = R.jobs()
    expect(len(jobs) == 4, 'setup')
    if len(jobs) != 4: return
    for j in jobs[:2]: R.work(j)
    R.stage(jobs[2]['id'], 'COMPLETED'); R.stage(jobs[3]['id'], 'ERROR')      # job 3 ended and was never collected or looked at
    # path built in parts (as in test_pipeline_launch): this test runs job_full.py with FAKE torch and chatterbox on its own path, so CI needs neither
    f = R.r / 'pipeline' / 'voice' / 'job_full.py'; f.write_text(f.read_text() + '# the fix for the failed job\n')
    rc, out = R.launch('--go', '--again')
    new = [j['env']['VOICE_PREFIX'] for j in R.jobs()[4:]]
    expect(rc == 0 and new == ['vr-p04of04'], f'only the failed job may be paid again (after a code fix, with --again): {rc} {new} {out[-800:]}')


def test_single_is_the_only_one_job_path():
    R = Repo()
    rc, out = R.run(R.r / 'pipeline/voice/launch_job.py', 'vr', R.lines, '--go')
    expect(rc == 0 and len(R.jobs()) == 8 and all('ROWS' in j['env'] for j in R.jobs()), f'the plain command is a voice round: {rc} {len(R.jobs())} {out[-500:]}')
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
    if name.startswith('test_'): f()
print('\n'.join(fails) if fails else 'voice round test: all good'); sys.exit(1 if fails else 0)
