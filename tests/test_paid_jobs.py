"""Every paid Hugging Face job (pictures, depth, voice, video clips) goes through pipeline/paidjob.py: one run record a job, launched once, adopted not relaunched, the money guard and an
ESTIMATE row before the launch, an off switch, a $0 close on a refused job, an ACTUAL row after. FAKE HUB ONLY: each launcher runs as its real command line in a scratch copy of the repo, with a
stand-in `huggingface_hub` package first on the path (its jobs live in a JSON file). Nothing is launched and nothing is spent. Run: python3 tests/test_paid_jobs.py"""
import atexit, csv, io, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent

FAKE = r'''
import io, json, os, pathlib, tarfile, types
D = pathlib.Path(os.environ['FAKE_HUB'])
def _load(n, d):
    f = D / n
    return json.loads(f.read_text()) if f.exists() else d
def _save(n, v): (D / n).write_text(json.dumps(v))
def _stage(): return (D / 'stage').read_text().strip() if (D / 'stage').exists() else 'COMPLETED'
class BadRequestError(Exception): pass
def get_token(): return 'fake-token'
class CommitOperationAdd:
    def __init__(self, **k): pass
def _job(j):
    st = 'CANCELED' if j['canceled'] else _stage()
    return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=st), durations=types.SimpleNamespace(running_secs=j['secs']), started_at=None, finished_at=None, created_at=None)
class HfApi:
    def create_repo(self, *a, **k): pass
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k):
        if os.environ.get('FAKE_UPLOAD_FAILS'): raise OSError('upload failed')
        u = _load('uploads.json', {}); u[path_in_repo] = path_or_fileobj.decode() if isinstance(path_or_fileobj, bytes) else str(path_or_fileobj); _save('uploads.json', u)
    def run_job(self, **k):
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
        raise KeyError('404')
    def cancel_job(self, *, job_id):
        jobs = _load('jobs.json', []); [j.update(canceled=True) for j in jobs if j['id'] == job_id]; _save('jobs.json', jobs)
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    d = pathlib.Path(local_dir or D / 'dl'); d.mkdir(parents=True, exist_ok=True); out = d / pathlib.Path(path).name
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

STATUS = '## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening (hook only)\n- [x] **Albert approved the opening** (date)\n'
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
        self.engine(); self.hub = self.d / 'hub'; self.hub.mkdir(); fake = self.d / 'fake/huggingface_hub'; fake.mkdir(parents=True); (fake / '__init__.py').write_text(FAKE)
        v = self.v = r / 'content' / NAME; (v / 'voice').mkdir(parents=True); (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/archive').mkdir()
        (v / 'status.md').write_text(STATUS); (v / 'voice/lines.json').write_text(json.dumps([dict(p=i, s=0, sec='Hook', say=f'Line {i}.') for i in range(3)]))
        (v / 'visuals/image_notes.yaml').write_text('images:\n  p1a: {p: 1, note: "a crane"}\n  p1b: {p: 1, note: "a barge"}\n'); (v / 'visuals/archive/old.jpg').write_bytes(b'x')

    def engine(self, **kw):
        d = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on'); d.update(kw)
        (self.r / 'ops/engine.json').write_text(json.dumps({k: v for k, v in d.items() if v is not None}))

    def run(self, *a, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_'))}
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
        import datetime
        g = self.r / 'sessions/costs.csv'
        if not g.exists(): g.write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
        with open(g, 'a') as f: f.write(f'{datetime.date.today().isoformat()}T00:00:00Z,video/paidcase,youtube-studio,huggingface,{what},{usd},,x\n')


LAUNCHERS = ('img', 'depth', 'voice', 'wan')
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
    expect('paidjob.off_reason' in seg and seg.index('paidjob.off_reason') < seg.index('ensure_uploaded(') and 'def cost_row' not in t and 'def _atomic' not in t, 'cloud_render does not use the shared module (off switch before any upload; one row writer)')


if __name__ == '__main__':
    only = sys.argv[1:]
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            before = len(FAILS)
            try: f()
            except Exception as e: FAILS.append(f'{n}: {type(e).__name__}: {e}')
            print(('ok   ' if len(FAILS) == before else 'FAIL ') + n)
    print('\n'.join(FAILS) if FAILS else 'paid jobs test: all good'); sys.exit(1 if FAILS else 0)
