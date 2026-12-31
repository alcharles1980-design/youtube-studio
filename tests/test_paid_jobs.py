"""Every paid Hugging Face job (pictures, depth, voice, video clips) goes through pipeline/paidjob.py: one run record a job, launched once, adopted not relaunched, the money guard and an
ESTIMATE row before the launch, an off switch, a $0 close on a refused job, an ACTUAL row after. FAKE HUB ONLY: each launcher runs as its real command line in a scratch copy of the repo, with a
stand-in `huggingface_hub` package first on the path (its jobs live in a JSON file). Nothing is launched and nothing is spent. Run: python3 tests/test_paid_jobs.py"""
import contextlib, atexit, csv, io, json, os, pathlib, shutil, subprocess, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ.setdefault('YS_HEAVY_LOCK', tempfile.mkdtemp(prefix='ys_heavy_') + '/heavy.lock')      # fake launches never take the machine's real heavy lock

FAKE = r'''
import io, json, os, pathlib, tarfile, types
D = pathlib.Path(os.environ['FAKE_HUB'])
class Http404(Exception):      # what the hub raises for a job it no longer has: decided by the status code, never by the words
    response = types.SimpleNamespace(status_code=404)


def _load(n, d):
    f = D / n
    return json.loads(f.read_text()) if f.exists() else d
def _save(n, v): (D / n).write_text(json.dumps(v))
def _stage(): return (D / 'stage').read_text().strip() if (D / 'stage').exists() else 'COMPLETED'
class BadRequestError(Exception): pass
class AuthError(Exception):
    def __init__(self, code): super().__init__('%d no' % code); self.response = types.SimpleNamespace(status_code=code)
def get_token(): return 'fake-token'
class CommitOperationAdd:
    def __init__(self, **k): pass
def _job(j):
    st = 'CANCELED' if j['canceled'] else _stage()
    return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=st), durations=types.SimpleNamespace(running_secs=j['secs']), started_at=None, finished_at=None, created_at=None)
class HfApi:
    if os.environ.get('FAKE_ENDPOINT'): endpoint = os.environ['FAKE_ENDPOINT']      # a real little server: the balance is read over HTTP as in life
    def create_repo(self, *a, **k): pass
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k):
        if os.environ.get('FAKE_UPLOAD_FAILS'): raise OSError('upload failed')
        import time; time.sleep(float(os.environ.get('FAKE_SLOW', '0')))
        u = _load('uploads.json', {}); u[path_in_repo] = (path_or_fileobj if isinstance(path_or_fileobj, bytes) else pathlib.Path(path_or_fileobj).read_bytes() if pathlib.Path(str(path_or_fileobj)).is_file() else b'').decode('latin-1'); _save('uploads.json', u)
    def run_job(self, **k):
        if os.environ.get('FAKE_AUTH'): raise AuthError(int(os.environ['FAKE_AUTH']))
        if os.environ.get('FAKE_REFUSE'): raise BadRequestError('400 bad request')
        jobs = _load('jobs.json', []); j = dict(id='%024x' % (len(jobs) + 1), labels=k.get('labels') or {}, secs=600, canceled=False, env=k.get('env')); jobs.append(j); _save('jobs.json', jobs)
        if os.environ.get('FAKE_CRASH'): os._exit(9)                                   # the process dies after the hub made the job, before the record got its id
        if os.environ.get('FAKE_REPLY_LOST'): raise ConnectionError('reply lost')
        return _job(j)
    def list_jobs(self, labels=None, **k):
        if os.environ.get('FAKE_HIDE'): return []
        return [_job(j) for j in _load('jobs.json', []) if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id):
        for j in _load('jobs.json', []):
            if j['id'] == job_id: return _job(j)
        raise Http404('404')
    def cancel_job(self, *, job_id):
        jobs = _load('jobs.json', []); [j.update(canceled=True) for j in jobs if j['id'] == job_id]; _save('jobs.json', jobs)
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    d = pathlib.Path(local_dir or D / 'dl'); d.mkdir(parents=True, exist_ok=True); out = d / pathlib.Path(path).name
    if '/in/' in path:
        u = _load('uploads.json', {})
        if path not in u: raise FileNotFoundError(path)
        out.write_bytes(u[path].encode('latin-1')); return str(out)
    if os.environ.get('FAKE_DL_FAILS'): raise OSError('download failed')
    if path.endswith('out.tar.gz'):
        tag = path.split('/')[1]; spec = json.loads(_load('uploads.json', {})['jobs/%s/in/%s.json' % (tag, tag)])
        names = ['out/img/%s.jpg' % c['id'] for c in spec.get('images', [])] + ['out/depth/%s.png' % i for i in spec.get('depth', [])] + ['out/depth/%s.png' % pathlib.Path(p).stem for p in spec.get('depth_files', [])]
        with tarfile.open(out, 'w:gz') as t:
            for n in names:
                i = tarfile.TarInfo(n); i.size = 1; t.addfile(i, io.BytesIO(b'x'))
    elif path.endswith('wav.tar') and not path.split('/')[-1].startswith('partial'):
        with tarfile.open(out, 'w') as t:
            i = tarfile.TarInfo('wav/000.wav'); i.size = 1; t.addfile(i, io.BytesIO(b'x'))
    elif path.endswith('.wav'): out.write_bytes(b'ref')
    else: raise FileNotFoundError(path)
    return str(out)
'''

STATUS = '## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening (hook only)\n- [x] **Albert approved the opening** **Albert (1 Dec 2026):** "TEST ONLY not Albert"\n'
NAME = '2026-01-01-paidcase'


class Repo:
    """a scratch copy of the pipeline with its own ledger, costs.csv, ops/engine.json, run records and fake hub"""
    def __init__(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_paidjobs_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        skip = shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*')
        for rel in ('scripts', 'pipeline'): shutil.copytree(ROOT / rel, r / rel, ignore=skip)
        (r / 'channel').mkdir(); shutil.copy(ROOT / 'channel/imagery_targets.json', r / 'channel/imagery_targets.json')
        (r / 'pipeline/voice/fenrir_ref.wav').write_bytes(b'ref')
        (r / 'pipeline/qa/contract_check.py').write_text('def bare_dates(s): return []\nif __name__ == "__main__": print("contract_check: PASS (stand-in)")\n')
        for n in ('sessions', 'memory', 'ops'): (r / n).mkdir()
        (r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')      # the ledger is a tracked file: a work copy always has it, and the money guard refuses without it
        self.engine(); self.hub = self.d / 'hub'; self.hub.mkdir(); fake = self.d / 'fake/huggingface_hub'; fake.mkdir(parents=True); (fake / '__init__.py').write_text(FAKE)
        (r / 'memory/APPROVALS.md').write_text(f'| date | video | box | words | yn | source |\n|---|---|---|---|---|---|\n| 1 Dec 2026 | {NAME} | Albert approved the opening | "TEST ONLY not Albert" | yes | test fixture |\n')
        v = self.v = r / 'content' / NAME; (v / 'voice').mkdir(parents=True); (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/archive').mkdir()
        (v / 'status.md').write_text(STATUS); (v / 'voice/lines.json').write_text(json.dumps([dict(p=i, s=0, sec='Hook', say=f'Line {i}.') for i in range(3)]))
        (v / 'visuals/image_notes.yaml').write_text('images:\n  p1a: {p: 1, note: "a lighthouse"}\n  p1b: {p: 1, note: "a barge"}\n'); (v / 'visuals/archive/old.jpg').write_bytes(b'x')

    def engine(self, **kw):
        d = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on'); d.update(kw)
        (self.r / 'ops/engine.json').write_text(json.dumps({k: v for k, v in d.items() if v is not None}))

    def run(self, *a, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_')) or k == 'YS_HEAVY_LOCK'}      # without it a fake launch meets another run's real lock (23 Dec 2026)
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='video/paidcase', HOME=str(self.d / 'home'), **env)
        p = subprocess.run([sys.executable, str(self.r / a[0]), *[str(x) for x in a[1:]]], capture_output=True, text=True, timeout=60, cwd=self.r, env=e); return p.returncode, p.stdout + p.stderr

    # the four launchers
    def img(self, *a, **env): return self.run('pipeline/imagery/gpu_images.py', 'run', self.v, '--jobs', '1', '--wait', '0', *a, **env)
    def depth(self, *a, **env): return self.run('pipeline/imagery/depth_motion.py', 'depth', self.v, '--wait', '0', *a, **env)
    def voice(self, *a, **env): return self.run('pipeline/voice/launch_job.py', 'pfx', self.v / 'voice/lines.json', '--timeout', '1800', '--go', *a, **env)
    def wan(self, *a, **env): return self.run('pipeline/hf_wan_launch.py', '--timeout', '600', '--video', NAME, '--go', *a, **env)
    def pj(self, *a, **env): return self.run('pipeline/paidjob.py', *a, **env)

    def jobs(self): f = self.hub / 'jobs.json'; return json.loads(f.read_text()) if f.exists() else []
    def uploads(self): f = self.hub / 'uploads.json'; return json.loads(f.read_text()) if f.exists() else {}
    def stage(self, s): (self.hub / 'stage').write_text(s)
    def rows(self):
        f = self.r / 'sessions/costs.csv'
        if not f.exists(): return []
        keys = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by'.split(',')
        return [dict(zip(keys, r)) for r in csv.reader(open(f)) if r and r[0] != 'utc']
    def spent(self): rc, out = self.run('pipeline/qa/spend.py', '--video', NAME); return float(out.split('$')[1].split()[0])
    def log_spend(self, usd, what=f'earlier [{NAME}]'):
        import datetime      # stamped in UTC, as every real row is: the guard's month is the UTC month
        g = self.r / 'sessions/costs.csv'
        if not g.exists(): g.write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
        with open(g, 'a') as f: f.write(f'{datetime.datetime.now(datetime.timezone.utc).date().isoformat()}T00:00:00Z,video/paidcase,youtube-studio,huggingface,{what},{usd},,x\n')


LAUNCHERS = ('img', 'depth', 'voice', 'wan')


def forget(R): shutil.rmtree(R.r / 'WORK/paid_runs', ignore_errors=True)


def worktrees():
    """the scratch copy as a git repo with a second worktree B: the records are shared (git common dir), the ledgers are not"""
    R = Repo(); (R.r / '.gitignore').write_text('WORK/\n__pycache__/\n'); (R.r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
    g = lambda *a: subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=R.r, capture_output=True, text=True, check=True)
    g('init', '-q'); g('add', '-A'); g('commit', '-qm', 'x'); B = R.d / 'wtB'; g('worktree', 'add', '-q', '-b', 'other', str(B)); return R, B


def in_b(R, B, *a, **env):
    old = R.r; R.r = B
    try: return R.run(*a, **env)
    finally: R.r = old


def ledger(root): return (root / 'sessions/costs.csv').read_text()
FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


def test_launch_once_and_estimate_before_launch():
    for k in LAUNCHERS:
        R = Repo(); R.stage('RUNNING')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1, f'{k}: first launch made {len(R.jobs())} jobs: {out[-500:]}')
        est = [r for r in R.rows() if 'ESTIMATE' in r['what']]; expect(len(est) == 1 and NAME in est[0]['what'] and float(est[0]['est_usd']) > 0, f'{k}: one ESTIMATE row naming the video: {R.rows()}')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1, f'{k}: a second call launched again ({len(R.jobs())} jobs): {out[-500:]}')
        expect(len([r for r in R.rows() if 'ESTIMATE' in r['what']]) == 1 and not [r for r in R.rows() if 'ACTUAL' in r['what']], f'{k}: a running job was given a second estimate or an ACTUAL: {R.rows()}')


def test_adopt_after_a_crash_between_launch_and_record():
    for k in LAUNCHERS:
        R = Repo(); R.stage('RUNNING')
        rc, out = getattr(R, k)(FAKE_CRASH='1'); expect(rc == 9 and len(R.jobs()) == 1, f'{k}: fixture: the process should die after run_job: rc {rc} {out[-400:]}')
        expect([r for r in R.rows() if 'ESTIMATE' in r['what']], f'{k}: no ESTIMATE row survives a crash: it was not written before the launch')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1 and 'adopted' in out, f'{k}: after the crash the job was not adopted ({len(R.jobs())} jobs): {out[-500:]}')


def test_a_lost_reply_that_the_hub_does_not_list_stops_everything():
    for k in LAUNCHERS:
        R = Repo(); R.stage('RUNNING'); getattr(R, k)(FAKE_REPLY_LOST='1')
        rc, out = getattr(R, k)(FAKE_HIDE='1'); expect(rc != 0 and len(R.jobs()) == 1 and 'abandon' in out, f'{k}: a job that may exist was launched again or no way out was named: {len(R.jobs())} jobs, {out[-500:]}')


def test_a_lost_record_adopts_the_live_job_by_label():
    for k in LAUNCHERS:
        R = Repo(); R.stage('RUNNING'); getattr(R, k)(); shutil.rmtree(R.r / 'WORK/paid_runs', ignore_errors=True)
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1 and 'adopted' in out, f'{k}: the record was lost and a live job with the same key was launched twice: {len(R.jobs())} {out[-500:]}')


def test_every_cap_refuses_before_anything_is_sent():
    big = dict(img=('--timeout', '5000'), depth=(), voice=(), wan=('--timeout', '5400'))
    for k in LAUNCHERS:
        for name, setup, args, word in (('run', lambda R: R.engine(run_limit_usd=0.001) if k == 'depth' else None, big[k], 'limit'),
                                        ('video', lambda R: R.log_spend(7.499), (), 'video'),
                                        ('month', lambda R: R.log_spend(39.999, 'another video'), (), 'month')):
            R = Repo(); setup(R)
            if k == 'voice' and name == 'run': args = ('--timeout', '7200')
            rc, out = getattr(R, k)(*args)
            expect(rc != 0 and 'REFUSED' in out and word in out.lower(), f'{k}: the {name} cap did not refuse: rc {rc} {out[-500:]}')
            expect(not R.jobs() and not R.uploads(), f'{k}: refused by the {name} cap but something was sent: {R.jobs()} {list(R.uploads())}')
            expect(not [r for r in R.rows() if 'ESTIMATE' in r['what']], f'{k}: a refused launch wrote an estimate row')


def test_a_launch_that_is_running_is_counted_at_its_worst_case():
    R = Repo(); R.stage('RUNNING'); R.log_spend(6.0); rc, out = R.wan('--timeout', '1500'); expect(len(R.jobs()) == 1, f'fixture: {out[-300:]}')      # worst $1.04
    rc, out = R.img('--timeout', '1200'); expect(rc != 0 and 'video' in out and len(R.jobs()) == 1, f'$6.00 logged + $1.04 running + $0.83 is past $7.50 and was launched: {out[-500:]}')


def test_off_switch():
    for k in LAUNCHERS:
        for how, kw, env in (('engine.json off', dict(paid_jobs='off'), {}), ('engine.json without the key', dict(paid_jobs=None), {}), ('YS_PAID_JOBS=off', {}, dict(YS_PAID_JOBS='off'))):
            R = Repo(); R.engine(**kw); rc, out = getattr(R, k)(**env)
            expect(rc != 0 and 'OFF' in out and not R.jobs() and not R.uploads() and not R.rows(), f'{k}: {how} did not stop the launch: rc {rc} {out[-400:]}')
    R = Repo(); R.engine(paid_jobs='off'); rc, out = R.voice(YS_PAID_JOBS='on'); expect(rc != 0 and not R.jobs(), 'the environment switched paid jobs ON over ops/engine.json')


def test_which_answers_of_the_hub_say_no_job_was_made():
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import paidjob
    class E(Exception):
        def __init__(self, status): self.response = None if status is None else types.SimpleNamespace(status_code=status)
    for status, no_job in ((400, True), (401, True), (402, True), (403, True), (422, True), (429, True), (404, False), (408, False), (409, False), (500, False), (502, False), (503, False), (504, False), (None, False)):
        expect(paidjob.refused(E(status)) is no_job, f'HTTP {status}: a refusal {no_job}')
    expect(paidjob.refused(type('BadRequestError', (Exception,), {})()), 'the hub library\'s bad request')


def test_a_refused_job_closes_at_zero():
    for k in LAUNCHERS:
        R = Repo(); rc, out = getattr(R, k)(FAKE_REFUSE='1')
        zero = [r for r in R.rows() if 'ACTUAL' in r['what'] and float(r['actual_usd']) == 0]
        expect(rc != 0 and len(zero) == 1 and R.spent() == 0, f'{k}: a refused job must close with $0: rc {rc} {R.rows()} {out[-300:]}')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1, f'{k}: after a refusal a fixed launch must be possible: {out[-400:]}')
    R = Repo(); rc, out = R.voice(FAKE_UPLOAD_FAILS='1'); expect(rc != 0 and R.spent() == 0 and not R.jobs(), f'a failed upload launched nothing and must count $0: {R.rows()} {out[-300:]}')


def test_actual_row_after_and_no_double_count():
    want = dict(img=600 / 3600 * 2.50, depth=600 / 3600 * 0.03, voice=600 / 3600 * 0.40, wan=600 / 3600 * 2.50)
    for k in LAUNCHERS:
        R = Repo(); rc, out = getattr(R, k)()
        if k == 'voice': rc, out = R.run('pipeline/voice/launch_job.py', '--fetch', R.jobs()[0]['id'], 'pfx', '--into', R.d / 'takes')
        if k == 'wan': rc, out = R.pj('reconcile')
        act = [r for r in R.rows() if 'ACTUAL' in r['what']]
        expect(len(act) == 1 and R.jobs()[0]['id'] in act[0]['what'] and NAME in act[0]['what'], f'{k}: one ACTUAL row naming the job and the video: {R.rows()} {out[-400:]}')
        expect(abs(R.spent() - round(want[k], 2)) < 0.011, f'{k}: spend.py reads ${R.spent()} for a ${want[k]:.3f} job (double count, or the estimate kept): {R.rows()}')
        R.pj('reconcile'); expect(len([r for r in R.rows() if 'ACTUAL' in r['what']]) == 1, f'{k}: reconcile wrote a second ACTUAL row')


def test_pictures_are_fetched_after_a_wait_that_ran_out():
    R = Repo(); R.stage('RUNNING'); rc, out = R.img(); expect(rc == 3, f'a job still running must answer 3, not {rc}: {out[-400:]}')
    R.stage('COMPLETED'); rc, out = R.img()
    expect(rc == 0 and len(R.jobs()) == 1 and (R.v / 'visuals/backgrounds/p1a.jpg').exists() and (R.v / 'visuals/depth/p1b.png').exists(), f'the running job was not adopted and fetched: rc {rc}, {len(R.jobs())} jobs, {out[-600:]}')
    rc, out = R.img(); expect(rc == 0 and len(R.jobs()) == 1 and 'nothing to make' in out, f'made pictures were sent again: {out[-300:]}')


def test_done_voice_job_and_twice_failed_job_are_not_relaunched():
    R = Repo(); ref = R.r / 'pipeline/voice/fenrir_ref.wav'; ref.unlink(); rc, out = R.voice()      # INBOX i057: a fresh copy without the channel's voice clip fetches it
    expect(rc == 0 and ref.read_bytes() == b'ref' and any(k.endswith('/fenrir_ref.wav') for k in R.uploads()), f'the voice clip was not fetched for the job: {rc} {sorted(R.uploads())} {out[-300:]}')
    R = Repo(); R.voice(); rc, out = R.voice(); expect(len(R.jobs()) == 1 and '--fetch' in out, f'a finished, unfetched voice job was paid for twice or its fetch not named: {len(R.jobs())} {out[-400:]}')
    R.run('pipeline/voice/launch_job.py', '--fetch', R.jobs()[0]['id'], 'pfx', '--into', R.d / 'takes')
    rc, out = R.voice(); expect(rc != 0 and len(R.jobs()) == 1 and '--again' in out, f'a fetched voice job was paid for twice: {len(R.jobs())} {out[-400:]}')
    rc, out = R.voice('--again'); expect(len(R.jobs()) == 2, f'--again must launch: {out[-400:]}')
    R = Repo(); R.voice(); rc, out = R.voice('--again'); expect(len(R.jobs()) == 2, f'--again on an unfetched finished job must launch: {out[-400:]}')
    R = Repo(); R.wan(); rc, out = R.wan(); expect(rc != 0 and len(R.jobs()) == 1 and '--again' in out, f'a finished video-clip job was paid for twice: {len(R.jobs())} {out[-400:]}')
    R = Repo(); R.stage('ERROR'); R.voice(); R.voice(); rc, out = R.voice()
    expect(rc != 0 and len(R.jobs()) == 2 and 'twice' in out, f'a job that failed twice was launched a third time: {len(R.jobs())} {out[-400:]}')


def test_abandon():
    R = Repo(); R.stage('RUNNING'); R.wan(); tag = R.jobs()[0]['labels']['ys_run']
    rc, out = R.pj('abandon', tag); expect(rc == 0 and R.jobs()[0]['canceled'] and [r for r in R.rows() if 'ACTUAL' in r['what']], f'abandon must cancel the job and write its ACTUAL: rc {rc} {out[-400:]}')


def test_cloud_render_obeys_the_off_switch():
    t = (ROOT / 'pipeline/render/cloud_render.py').read_text()
    seg = t[t.index('def launch_jobs'):t.index('def _cached')]
    st = t[t.index('def start('):t.index('def _poll_once')]
    expect('paidjob.off_reason' in st and st.index('paidjob.off_reason') < st.index('_continue_launch(') and st.index('paidjob.off_reason') < st.index('_write_estimates('), 'cloud_render writes ESTIMATE rows before asking the off switch')
    expect('paidjob.off_reason' in seg and seg.index('paidjob.off_reason') < seg.index('ensure_uploaded(') and 'def cost_row' not in t and 'def _atomic' not in t, 'cloud_render does not use the shared module (off switch before any upload; one row writer)')


def test_a_lost_record_after_the_job_ended_never_pays_twice():
    for k in LAUNCHERS:
        R = Repo(); R.stage('RUNNING'); getattr(R, k)(); forget(R); R.stage('COMPLETED')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1, f'{k}: record lost, job finished, rerun launched again ({len(R.jobs())} jobs): {out[-400:]}')
        if k == 'wan': expect(rc != 0 and '--again' in out, f'wan: a finished job found on the hub must need --again: {rc} {out[-300:]}')
        if k in ('img', 'depth'): expect(rc == 0 and (R.v / 'visuals/depth' / ('p1a.png' if k == 'img' else 'old.png')).exists(), f'{k}: the finished job was not fetched: {rc} {out[-400:]}')
        forget(R); getattr(R, k)(); expect(len(R.jobs()) == 1 and len([r for r in R.rows() if 'ESTIMATE' in r['what']]) == 1, f'{k}: lost again: {len(R.jobs())} jobs, {R.rows()}')
        want = dict(img=600 / 3600 * 2.50, depth=600 / 3600 * 0.03, voice=600 / 3600 * 0.40, wan=600 / 3600 * 2.50)[k]
        expect(abs(R.spent() - round(want, 2)) < 0.011, f'{k}: adopting an ended job logged ${R.spent()} for ${want:.3f}: {R.rows()}')
        rc, out = getattr(R, k)('--again') if k in ('voice', 'wan') else (0, '')
        if k in ('voice', 'wan'): expect(len(R.jobs()) == 2, f'{k}: --again must still launch: {out[-300:]}')


def test_a_fresh_clone_with_half_a_picture_batch_fetched_pays_nothing():
    R = Repo(); R.stage('COMPLETED'); (R.v / 'visuals/image_notes.yaml').write_text('images:\n' + ''.join(f'  p{i}: {{p: 1, note: "n{i}"}}\n' for i in range(4)))
    two = lambda: R.run('pipeline/imagery/gpu_images.py', 'run', R.v, '--jobs', '2', '--wait', '0')
    two(); expect(len(R.jobs()) == 2, 'fixture: two jobs'); forget(R)
    for i in (0, 2): (R.v / f'visuals/backgrounds/p{i}.jpg').unlink()      # one job's pictures never arrived here
    rc, out = two(); expect(len(R.jobs()) == 2 and (R.v / 'visuals/backgrounds/p0.jpg').exists() and (R.v / 'visuals/backgrounds/p2.jpg').exists(), f'the other job was split again and paid for: {len(R.jobs())} jobs, {out[-500:]}')


def test_another_worktree_writes_to_the_ledger_that_launched():
    for how in (('pipeline/paidjob.py', 'reconcile'), ('pipeline/voice/launch_job.py', '--settle')):
        R, B = worktrees(); R.stage('RUNNING'); R.wan(); R.stage('COMPLETED'); before = ledger(B)
        rc, out = in_b(R, B, *how)
        expect(ledger(B) == before, f'{how}: a row of worktree A was written into worktree B: {ledger(B)}')
        expect('ACTUAL' in ledger(R.r) and abs(R.spent() - 0.42) < 0.011, f"{how}: A's ledger did not get its ACTUAL: ${R.spent()} {out[-300:]}")
    R, B = worktrees(); R.stage('RUNNING'); R.wan(); shutil.move(str(R.r / 'sessions'), str(R.d / 'away')); R.stage('COMPLETED'); before = ledger(B)
    rc, out = in_b(R, B, 'pipeline/paidjob.py', 'reconcile')
    expect('ACTUAL' in ledger(B) and 'gone' in out, f'the launching ledger is gone: the run must be booked here, with a message: {out[-400:]}')


def test_another_worktrees_open_job_counts_at_its_worst_case():
    R, B = worktrees(); R.stage('RUNNING'); R.wan('--timeout', '1500')                   # worst $1.04, its estimate is only in A's ledger
    with open(B / 'sessions/costs.csv', 'a') as f: f.write(f'2000-01-01T00:00:00Z,x,youtube-studio,huggingface,earlier [{NAME}],6.0,,x\n')      # B: $6.00 + $1.04 + $0.83 > $7.50
    rc, out = in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', B / 'content' / NAME, '--jobs', '1', '--wait', '0') if (B / 'content' / NAME).exists() else (None, 'no content in B')
    expect(rc not in (0, 3, None) and 'video' in out and len(R.jobs()) == 1, f"A's running job was not counted at its worst case in B: {rc} {out[-500:]}")


def test_pictures_fetched_in_another_worktree_are_refetched_not_repaid():
    R, B = worktrees(); R.stage('RUNNING'); R.img(); R.stage('COMPLETED')
    in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', B / 'content' / NAME, '--jobs', '1', '--wait', '0')
    rc, out = R.img(); expect(len(R.jobs()) == 1 and (R.v / 'visuals/backgrounds/p1a.jpg').exists() and abs(R.spent() - 0.42) < 0.011, f'A paid again or has no pictures or ledger: {len(R.jobs())} ${R.spent()} {out[-500:]}')


def test_two_processes_never_write_a_false_zero():
    import threading, time
    for k in ('img', 'depth'):
        R = Repo(); R.stage('RUNNING'); res = {}
        def go(i): res[i] = getattr(R, k)(FAKE_SLOW='2')
        th = [threading.Thread(target=go, args=(i,)) for i in range(2)]; th[0].start(); time.sleep(0.8); th[1].start(); [t.join() for t in th]
        expect(len(R.jobs()) == 1 and not [r for r in R.rows() if 'ACTUAL' in r['what']], f'{k}: the second process closed the first one\'s launch: {len(R.jobs())} jobs, {[r["what"][:70] for r in R.rows()]}')


def test_a_failed_download_never_sends_the_pictures_again():
    for k in ('img', 'depth'):
        R = Repo(); getattr(R, k)(FAKE_DL_FAILS='1'); getattr(R, k)(FAKE_DL_FAILS='1'); getattr(R, k)('--again', FAKE_DL_FAILS='1')
        rc, out = getattr(R, k)(); expect(len(R.jobs()) == 1 and rc == 0, f'{k}: {len(R.jobs())} jobs after failed downloads, rc {rc} {out[-300:]}')


def test_an_auth_or_credit_refusal_costs_nothing():
    for code in ('401', '402', '403'):
        R = Repo(); rc, out = R.wan(FAKE_AUTH=code); expect(rc != 0 and R.spent() == 0 and [r for r in R.rows() if 'NEVER_LAUNCHED' in r['what']], f'{code}: {R.rows()} {out[-300:]}')
        expect(('NO CREDIT' in out) is (code == '402'), f'{code}: an empty balance must be said in plain words, and nothing else may be called one: {out[-300:]}')


@contextlib.contextmanager
def balance_server(body, status=200):
    """the hub's credits page. Yields (its address, the requests it got)"""
    import http.server, threading
    seen = []
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.path, self.headers.get('Authorization'))); self.send_response(status); self.end_headers(); self.wfile.write(body if isinstance(body, bytes) else json.dumps(body).encode())
        def log_message(self, *a): pass
    s = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    try: yield f'http://127.0.0.1:{s.server_port}', seen
    finally: s.shutdown(); s.server_close()


def test_the_accounts_own_balance_is_looked_at_before_a_launch():
    money = lambda v: {'billingMode': 'prepaid', 'balanceUsd': v}
    for k in LAUNCHERS:      # nothing left: refused before a row, an upload or a job
        with balance_server(money(0)) as (url, seen):
            R = Repo(); rc, out = getattr(R, k)(FAKE_ENDPOINT=url)
            expect(rc != 0 and 'NO CREDIT' in out and not R.jobs() and not R.rows() and not R.uploads(), f'{k}: an empty account must refuse before anything is written: rc {rc} {R.rows()} {out[-300:]}')
            expect(seen and seen[0] == ('/api/settings/billing/credits', 'Bearer fake-token') and 'fake-token' not in out, f'{k}: the balance is asked for once, and the token is never printed: {seen} {out[-200:]}')
    with balance_server(money(4.0)) as (url, _): R = Repo(); rc, out = R.voice(FAKE_ENDPOINT=url); expect(len(R.jobs()) == 1 and 'CREDIT: $4.00' in out and 'LOW' in out, f'a low balance launches and says so: {out[-300:]}')
    with balance_server(money(52.57)) as (url, _): R = Repo(); rc, out = R.voice(FAKE_ENDPOINT=url); expect(len(R.jobs()) == 1 and 'CREDIT: $52.57' in out and 'LOW' not in out, f'plenty left: {out[-300:]}')
    for what, body, status in (('an error page', b'<html>', 500), ('no JSON', b'<html>', 200), ('a list', [], 200), ('no figure', money(None), 200), ('a word', money('12'), 200), ('billed afterwards', {'billingMode': 'postpaid', 'balanceUsd': 0}, 200)):
        with balance_server(body, status) as (url, _):
            R = Repo(); rc, out = R.voice(FAKE_ENDPOINT=url); expect(len(R.jobs()) == 1 and 'could not be read' in out, f'{what}: a balance that cannot be read stops nothing and is said: rc {rc} {out[-300:]}')


def test_the_balance_rule_itself_and_its_request():
    import http.server, threading, time
    sys.path.insert(0, str(ROOT / 'pipeline')); import paidjob
    was = paidjob.account_usd
    try:
        for left, est, out, ok, low in ((2.00, 2.01, 0, False, False), (2.01, 2.01, 0, True, True), (0, 0, 0, False, False), (11.0, 0.5, 0, True, False), (10.4, 0.5, 0, True, True), (11.0, 0.5, 0.6, True, True), (9.99, 0, 0, True, True), (10.0, 0, 0, True, False)):
            paidjob.account_usd = lambda api: left
            got, line = paidjob.credit_left(None, est, out); expect(got is ok and ('LOW' in line) is low, f'left {left}, estimate {est}, out {out}: {got} {line}')
        expect('expected to cost' not in paidjob.credit_left(None, 0)[1], 'no launch, no cost is named')
    finally: paidjob.account_usd = was
    with balance_server({'billingMode': 'prepaid', 'balanceUsd': 77}) as (other, seen):      # a redirect must not carry the token to another host
        class Away(http.server.BaseHTTPRequestHandler):
            def do_GET(self): self.send_response(302); self.send_header('Location', other + self.path); self.end_headers()
            def log_message(self, *a): pass
        class Drip(Away):
            def do_GET(self):
                self.send_response(200); self.end_headers()
                try:
                    for _ in range(40): self.wfile.write(b' '); self.wfile.flush(); time.sleep(0.1)
                except OSError: pass
        for H in (Away, Drip):
            s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
            limit, paidjob.LOOK_LIMIT = paidjob.LOOK_LIMIT, 1.0; t0 = time.time()
            try: v = paidjob.account_usd(types.SimpleNamespace(endpoint=f'http://127.0.0.1:{s.server_port}', token='dummy'))
            finally: paidjob.LOOK_LIMIT = limit; s.shutdown()
            expect(v is None and not seen and time.time() - t0 < 3, f'{H.__name__}: {v}, the other host got {seen}, {time.time() - t0:.1f} s')


def test_balance_command():
    for v, want in ((52.57, 0), (4.0, 1), (0, 1)):
        with balance_server({'billingMode': 'prepaid', 'balanceUsd': v}) as (url, _): R = Repo(); rc, out = R.pj('balance', FAKE_ENDPOINT=url); expect(rc == want and f'${v:.2f}' in out, f'{v}: rc {rc} {out[-200:]}')
    R = Repo(); rc, out = R.pj('balance'); expect(rc == 1 and 'could not be read' in out, f'unreadable: rc {rc} {out[-200:]}')


def test_the_voice_job_uses_our_engine_copy_only_when_told():
    R = Repo(); rc, out = R.voice(); expect(len(R.jobs()) == 1 and 'CHATTERBOX_FROM_COPY' not in R.jobs()[0]['env'], f'the copy must be off by default: rc {rc} {out[-300:]}')
    R = Repo(); rc, out = R.voice('--from-copy'); expect(len(R.jobs()) == 1 and R.jobs()[0]['env'].get('CHATTERBOX_FROM_COPY') == '1', f'--from-copy did not reach the job: rc {rc} {out[-300:]}')


def test_turning_the_engine_copy_on_or_off_never_buys_the_same_voice_twice():
    """join2_review1, C1: the switch was part of the launch-once key."""
    for first, second in (((), ('--from-copy',)), (('--from-copy',), ())):
        R = Repo(); R.voice(*first); rc, out = R.voice(*second); expect(len(R.jobs()) == 1, f'{first} then {second}: {len(R.jobs())} jobs, rc {rc} {out[-300:]}')
        R = Repo(); R.voice(*first); forget(R); rc, out = R.voice(*second); expect(len(R.jobs()) == 1, f'record lost, {first} then {second}: {len(R.jobs())} jobs, rc {rc} {out[-300:]}')


def test_fetch_without_a_record_names_the_video_or_refuses():
    R = Repo(); R.voice(); forget(R); jid = R.jobs()[0]['id']
    R.run('pipeline/voice/launch_job.py', '--fetch', jid, 'pfx', '--into', R.d / 'takes')
    act = [r for r in R.rows() if 'ACTUAL' in r['what']]; expect(len(act) == 1 and NAME in act[0]['what'] and abs(R.spent() - 0.07) < 0.011, f'fetch without a record: ${R.spent()} {R.rows()}')
    R = Repo(); R.voice(); forget(R); (R.r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'); j = R.jobs(); j[0]['labels'] = {}; (R.hub / 'jobs.json').write_text(json.dumps(j))
    rc, out = R.run('pipeline/voice/launch_job.py', '--fetch', jid, 'pfx', '--into', R.d / 'takes'); expect(rc != 0 and '--video' in out and not R.rows(), f'a job no one can name was logged without a video: {rc} {R.rows()} {out[-300:]}')
    rc, out = R.run('pipeline/voice/launch_job.py', '--fetch', jid, 'pfx', '--into', R.d / 'takes', '--video', R.v); expect(rc == 0 and abs(R.spent() - 0.07) < 0.011, f'--video did not name it: {R.rows()} {out[-300:]}')


def records_of(R):
    d = R.r / '.git/ys_paid_runs'; d = d if d.exists() else R.r / 'WORK/paid_runs'
    return [json.loads(f.read_text()) for f in d.glob('*.json')]


def test_a_job_launched_from_a_removed_worktree_is_still_booked():
    for how in ('run', 'reconcile'):
        R, B = worktrees(); R.stage('RUNNING')
        in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', B / 'content' / NAME, '--jobs', '1', '--wait', '0'); expect(len(R.jobs()) == 1, 'fixture: B launched')
        subprocess.run(['git', 'worktree', 'remove', '--force', str(B)], cwd=R.r, check=True); R.stage('COMPLETED')
        rc, out = R.img() if how == 'run' else R.pj('reconcile')
        rec = records_of(R)[0]; expect(rec['actual_written'] and abs(R.spent() - 0.42) < 0.011, f'{how}: a $0.42 job is in no ledger: written {rec["actual_written"]} ${R.spent()} {out[-400:]}')
        expect(how != 'run' or (R.v / 'visuals/backgrounds/p1a.jpg').exists(), f'the pictures were not fetched: {out[-300:]}')


def test_a_refusal_for_money_names_the_jobs_it_counted():
    """INBOX i609: the launcher's own ledger said $5.89 while the guard refused at $11.31"""
    R, B = worktrees(); R.stage('RUNNING'); in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', B / 'content' / NAME, '--jobs', '1', '--wait', '0'); expect(len(R.jobs()) == 1, 'fixture: B launched')
    tag = records_of(R)[0]['tag']; R.engine(video_budget_usd=0.5, month_budget_usd=0.5); rc, out = R.wan()
    expect(rc != 0 and len(R.jobs()) == 1 and "Counted beside this copy's ledger, 1 job(s): " + tag in out, f'the open job of the other copy is not named: {rc} {out[-600:]}')
    R = Repo(); R.engine(video_budget_usd=0.01, month_budget_usd=0.01); rc, out = R.wan(); expect(rc != 0 and 'Counted beside' not in out, f'no open job, none named: {out[-300:]}')


def test_a_closed_record_without_its_actual_can_be_booked():
    for how in ('reconcile', 'abandon'):
        R = Repo(); R.stage('COMPLETED'); R.wan(); d = R.r / 'WORK/paid_runs'; f = next(d.glob('*.json')); r = json.loads(f.read_text()); r.update(state='closed', stage='COMPLETED', actual_written=False); f.write_text(json.dumps(r))
        rc, out = R.pj('reconcile') if how == 'reconcile' else R.pj('abandon', r['tag'])
        expect(len([x for x in R.rows() if 'ACTUAL' in x['what']]) == 1 and abs(R.spent() - 0.42) < 0.011, f'{how} did not book a closed record with no ACTUAL: {R.rows()} {out[-300:]}')


NEW_NOTE = 'images:\n  p1a: {p: 1, note: "a NEW lighthouse"}\n  p1b: {p: 1, note: "a barge"}\n'


def test_pictures_made_elsewhere_are_taken_only_while_their_note_is_unchanged():
    for again in ((), ('--again',)):
        for state in ('fetched in A', 'left unfetched by A'):
            R, B = worktrees(); v = B / 'content' / NAME
            if state == 'fetched in A': R.img()
            else: R.stage('RUNNING'); R.img(); R.stage('COMPLETED')
            (v / 'visuals/image_notes.yaml').write_text(NEW_NOTE); (v / 'visuals/backgrounds').mkdir(exist_ok=True)
            run = lambda: in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', v, '--jobs', '1', '--wait', '0', *again)
            rc, out = run()
            expect(len(R.jobs()) == 2, f'{state} {again}: the revised picture was not made anew ({len(R.jobs())} jobs): {out[-500:]}')
            spec = json.loads(R.uploads()['jobs/%s/in/%s.json' % ((R.jobs()[-1]['labels']['ys_run'],) * 2)])
            expect('p1a' in [s['id'] for s in spec['images']] and 'NEW' in [s for s in spec['images'] if s['id'] == 'p1a'][0]['prompt'], f'{state}: job 2 was not asked for the new lighthouse: {spec}')
            if not again and state == 'fetched in A': expect([s['id'] for s in spec['images']] == ['p1a'], f'the unchanged picture was paid for again: {[s["id"] for s in spec["images"]]}')


def test_a_fetch_never_overwrites_a_picture_that_is_there():
    R, B = worktrees(); v = B / 'content' / NAME; R.img(); (v / 'visuals/backgrounds').mkdir(exist_ok=True); (v / 'visuals/backgrounds/p1b.jpg').write_bytes(b'mine')
    in_b(R, B, 'pipeline/imagery/gpu_images.py', 'run', v, '--jobs', '1', '--wait', '0')
    expect((v / 'visuals/backgrounds/p1b.jpg').read_bytes() == b'mine' and (v / 'visuals/backgrounds/p1a.jpg').exists() and len(R.jobs()) == 1, f'an existing picture was overwritten or the missing one not refetched: {len(R.jobs())}')


def test_a_depth_map_is_matched_by_the_pictures_content():
    for how in ('other worktree', 'lost record'):
        if how == 'lost record': R = Repo(); root = R.r; R.depth(); forget(R); (R.v / 'visuals/depth/old.png').unlink()
        else: R, root = worktrees(); R.depth()
        v = root / 'content' / NAME; (v / 'visuals/archive/old.jpg').write_bytes(b'a different picture')
        run = lambda: in_b(R, root, 'pipeline/imagery/depth_motion.py', 'depth', v, '--wait', '0')
        rc, out = run(); expect(len(R.jobs()) == 2, f'{how}: a changed picture got the old depth map ({len(R.jobs())} jobs): {out[-400:]}')
    R = Repo(); R.depth(); forget(R); (R.v / 'visuals/depth/old.png').unlink(); rc, out = R.depth(); expect(len(R.jobs()) == 1 and (R.v / 'visuals/depth/old.png').exists(), f'the same picture, record lost: paid again: {len(R.jobs())} {out[-300:]}')


def test_the_lock_says_who_holds_it_and_gives_up():
    R = Repo()
    code = ('import sys; sys.path.insert(0, "pipeline"); import paidjob, subprocess\n'
            'with paidjob.locked():\n'
            '    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, \'pipeline\'); import paidjob; paidjob.LOCK_WAIT = 1\\nwith paidjob.locked(): print(\'GOT IT\')"], capture_output=True, text=True, timeout=30)\n'
            '    print(r.stdout + r.stderr)\n')
    (R.r / 'hold.py').write_text(code); rc, out = R.run('hold.py')
    expect('waiting for the paid-job lock' in out and 'pid' in out and 'gave up' in out and 'GOT IT' not in out, f'a held lock is silent or has no end: {out[-500:]}')


def test_fake_launches_never_meet_the_machines_lock():
    R = Repo(); holder = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("held by this test", min_gb=0); print("held", flush=True); time.sleep(120)',
                                           str(ROOT / 'pipeline/render/engine')], env={k: v for k, v in os.environ.items() if k != 'YS_HEAVY_HELD'}, stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline().strip() == 'held'
        for how in ('img', 'wan'):
            rc, out = getattr(R, how)()
            expect(rc != 0 and 'held by this test' in out and not R.jobs(), f'{how} did not look at the test\'s own lock: rc {rc} {out[-300:]}')
    finally: holder.kill(); holder.wait()


def test_a_gone_job_is_decided_by_the_status_code_never_by_words():
    """hf_rev2_C3: the hub's error text holds the url with the job id and a request id, so '404' can stand in any 503. Only HTTP status 404 means the job is gone."""
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import paidjob as P
    def err(status, text):
        e = RuntimeError(text)
        if status is not None: e.response = types.SimpleNamespace(status_code=status)
        return e
    table = ((404, 'Not Found', 'DELETED'), (404, 'no digits in this message', 'DELETED'), (503, '503 Service Unavailable for url /api/jobs/me/6b2f404aa (Request ID: Root=1-404404)', 'UNKNOWN'),
             (504, 'Gateway Time-out 404', 'UNKNOWN'), (500, '404', 'UNKNOWN'), (None, '404 Client Error: job not found', 'UNKNOWN'), (None, 'connection reset', 'UNKNOWN'), (429, 'too many requests 404', 'UNKNOWN'))
    for status, text, want in table:
        def inspect_job(*, job_id, e=err(status, text)): raise e
        got = P.inspect_stage(types.SimpleNamespace(inspect_job=inspect_job), 'j'); expect(got == want, f'hub error status {status} "{text}": {got}, not {want}')
        expect(P._is_404(err(status, text)) == (want == 'DELETED'), f'_is_404 for status {status} "{text}"')
    # a running job whose inspect fails with such a 503 stays open and is not booked
    rec = dict(tag='t', job_id='j', state='open', stage='RUNNING', worst=0.03, price_h=0.03)
    def inspect_job(*, job_id): raise err(503, 'for url /jobs/x404y, request id 404')
    saved = []; real = P.save; P.save = saved.append
    try: out = P.refresh(types.SimpleNamespace(inspect_job=inspect_job), rec)
    finally: P.save = real
    expect(out['state'] == 'open' and out['stage'] == 'UNKNOWN' and not out.get('actual_written'), f'a 503 with 404 in its words: the run stays open, nothing is booked: {out}')


if __name__ == '__main__':
    only = sys.argv[1:]
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            before = len(FAILS)
            try: f()
            except Exception as e: FAILS.append(f'{n}: {type(e).__name__}: {e}')
            print(('ok   ' if len(FAILS) == before else 'FAIL ') + n)
    print('\n'.join(FAILS) if FAILS else 'paid jobs test: all good'); sys.exit(1 if FAILS else 0)
