"""cloud_render.py v2 (minimal, one run record) with a fake Hugging Face API (PILOT_LESSONS 208): only the needed pictures are sent, the intent and an ESTIMATE row are written BEFORE launch, no second start while a record is open,
wait never launches, fetch verifies, abandon is the only way out of an unknown stage, nothing relaunches by itself, a chunk that failed twice for the same reason is refused.
Run: python3 tests/test_cloud_render.py"""
import contextlib, io, json, os, pathlib, subprocess, sys, tarfile, tempfile, threading, types
import atexit, shutil
_BASE = tempfile.mkdtemp(prefix='ys_cloudtest_'); tempfile.tempdir = _BASE; atexit.register(shutil.rmtree, _BASE, True)      # every temp folder of this test is under one folder that goes when it ends (a full states run made 25 GB; review 1 row 13: unique per run)
os.environ.setdefault('YS_WORK_REGISTRY', tempfile.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders (and no temp folder is left outside _BASE)
os.environ.pop('YS_PAID_JOBS', None)      # these tests use a fake hub; the off switch is tested where it is named
os.environ['YS_HEAVY_LOCK'] = tempfile.mkdtemp() + '/heavy.lock'      # fake launches never take the machine's real heavy lock
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['YS_STAGETIME_LOG'] = tempfile.mkdtemp() + '/s.csv'
sys.path.insert(0, str(ROOT / 'pipeline/render')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import cloud_render as C, chunks, fonts, fingerprint as F

# These tests use a fake hub, so they must not depend on the ffmpeg / x264 build of the machine that runs them (GitHub's runner installs whatever apt ships): the once-per-process cache of
# the local build is filled with the pins, so start() sees a pinned encoder everywhere. The real refusal is tested with a stand-in ffmpeg on PATH in test_cloud_regressions.py (test_V6_row2_stand_in).
PINS = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text())
F._FF[:] = [PINS['ffmpeg_version'] + ' (stubbed by the test)']; F._X264[:] = [PINS['x264']]

ROWS = []
import spend; spend.spend = lambda **k: 0.0      # never our real month: near the $40 budget the real log refused these fake launches and turned every change red (29 Dec 2026)
VT = [0.0]; SLEPT = []      # a virtual clock: nothing in a test really sleeps, and the sleeps are counted
class Http404(Exception):      # what the hub raises for a job it no longer has: decided by the status code, never by the words
    response = types.SimpleNamespace(status_code=404)


def _vsleep(s): SLEPT.append(s); VT[0] += s
C._sleep = _vsleep; C._clock = lambda: VT[0]
C.cost_row = lambda what, est=None, actual=None, branch=None, tooling=False, costs=None: ROWS.append(dict(what=what, est=est, actual=actual, tooling=tooling))

def make_page(n_paras=4):
    """a built page whose paragraphs have pictures: paragraph i uses bg p<i>; paragraph 2 has a bgm with depth layers"""
    w = pathlib.Path(tempfile.mkdtemp()); (w / 'bg').mkdir(); fonts.install(w)
    paras = [dict(t0=i * 1.0, bg=f'p{i}', cam=[1, 1.1, 0, 0]) for i in range(n_paras)]
    beats = [dict(para=2, t0=2.2, add=[dict(k='bgm', img='deep', L=1, mv='lr')])]
    names = {f'p{i}.jpg' for i in range(n_paras)} | {'deep.jpg', 'deep_far.jpg', 'deep_mid.webp', 'deep_near.webp'}
    for n in names: (w / 'bg' / n).write_bytes(b'x' + n.encode())
    (w / 'noise.png').write_bytes(b'n')
    (w / 'page.html').write_text('x const BEATS=%s, PARAS=%s, FACE={}, LOGO=""; window.TOTAL=%s; z function scene(pi,t){}' % (json.dumps(beats), json.dumps(paras), float(n_paras)))
    v = w / 'content/2026-12-21-fixture'; v.mkdir(parents=True); return w, v

def mp4(path, frames):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:r=30', '-frames:v', str(frames), '-pix_fmt', 'yuv420p', str(path)], check=True)

HUB = {}      # the folder of what 'the job uploaded' (make_tar), while _hf is in force

class Job:
    def __init__(self, i, stage='COMPLETED', secs=120): self.id = i; self.status = types.SimpleNamespace(stage=stage); self.durations = types.SimpleNamespace(running_secs=secs); self.labels = {}

class FakeApi:
    def __init__(self, stage='COMPLETED'): self.uploads, self.launched, self.stage, self.cancelled, self.canceled_ids = [], [], stage, [], set()
    def list_jobs_hardware(self): return [types.SimpleNamespace(name='cpu-upgrade', unit_cost_usd=0.0005, unit_label='minute')]
    def create_repo(self, *a, **k): pass
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k):
        self.uploads.append((path_in_repo, path_or_fileobj if isinstance(path_or_fileobj, bytes) else pathlib.Path(path_or_fileobj).read_bytes()))
    def create_commit(self, *, operations, repo_id=None, **k):
        for o in operations: self.upload_file(path_or_fileobj=o.path_or_fileobj, path_in_repo=o.path_in_repo, repo_id=repo_id)
    def run_job(self, **k):
        j = Job(f'job{len(self.launched):016d}', 'RUNNING'); j.labels = k['labels']; self.launched.append(k); self.last = k; return j
    def list_jobs(self, labels=None, **k):
        out = []
        for n, k_ in enumerate(self.launched):
            if labels and any(k_['labels'].get(a) != b for a, b in labels.items()): continue
            j = Job(f'job{n:016d}', 'CANCELED' if f'job{n:016d}' in self.canceled_ids else self.stage); j.labels = k_['labels']; out.append(j)
        return out
    def inspect_job(self, *, job_id): return Job(job_id, 'CANCELED' if job_id in self.canceled_ids else self.stage)
    def fetch_job_logs(self, **k): return ['boom']
    def list_repo_tree(self, repo, path_in_repo=None, repo_type=None):
        d = HUB.get('dir'); return [types.SimpleNamespace(path=f'{path_in_repo}/{n}') for n in (sorted(f.name for f in pathlib.Path(d).iterdir()) if d else (['env.json'] if self.stage == 'COMPLETED' else []))]      # no make_tar in force: the job did upload, and a test's download then fails or succeeds as it says
    def cancel_job(self, *, job_id): self.cancelled.append(job_id); self.canceled_ids.add(job_id)

def make_tar(chunk_list, bad_keys=(), env='1.66.1', ffmpeg=None, x264=None):
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'out').mkdir()
    for c in chunk_list: mp4(d / 'out' / f"{c['key']}.mp4", c['n'] - 5 if c['key'] in bad_keys else c['n'])
    pins = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text())
    if env: (d / 'out/env.json').write_text(json.dumps({'playwright': env, 'ffmpeg': ffmpeg or pins['ffmpeg_version'] + ' Copyright (c) 2000-2023 the FFmpeg developers', 'x264': x264 or pins['x264']}))
    return str(d / 'out')      # the hub folder cloud/<tag>/out_<k>: one file a chunk, env.json beside them

class Patched:
    """set module attributes for one test and always put them back (a stub must not leak into the next test)"""
    def __init__(self, *pairs): self.pairs = pairs
    def __enter__(self): self.old = [(o, n, getattr(o, n)) for o, n, _ in self.pairs]; [setattr(o, n, v) for o, n, v in self.pairs]
    def __exit__(self, *a): [setattr(o, n, v) for o, n, v in self.old]

@contextlib.contextmanager
def _hf(out):
    """the hub holds what make_tar made: list_repo_tree names its files and a download hands back a copy under local_dir, as the hub client does"""
    import huggingface_hub
    def dl(repo, path, repo_type=None, local_dir=None):
        f = pathlib.Path(local_dir) / path; f.parent.mkdir(parents=True, exist_ok=True); shutil.copy(pathlib.Path(out) / path.rsplit('/', 1)[1], f); return str(f)
    HUB['dir'] = out
    try:
        with Patched((huggingface_hub, 'hf_hub_download', dl)): yield dl
    finally: HUB.pop('dir', None)

def test_bundle_holds_only_what_the_jobs_chunks_load():
    w, v = make_page(); plan = chunks.chunk_plan(w / 'page.html'); t = pathlib.Path(tempfile.mkdtemp()) / 'b.tar'
    C.bundle(w, [plan[0]], t); names = tarfile.open(t).getnames()
    assert 'work/bg/p0.jpg' in names and 'work/bg/p3.jpg' not in names and 'work/bg/deep.jpg' not in names and 'work/shoot.py' in names and 'work/fonts/fonts.css' in names, names
    C.bundle(w, [plan[2]], t); names = tarfile.open(t).getnames()
    assert {'work/bg/deep_far.jpg', 'work/bg/deep_mid.webp', 'work/bg/deep_near.webp', 'work/bg/p2.jpg', 'work/bg/p1.jpg'} <= set(names) and 'work/bg/p3.jpg' not in names, names     # the paragraph before is drawn in the cross-fade


def _api(stage='RUNNING'): return FakeApi(stage)

def _rec(w): return C.load_run(w)

def _start(w, v, api, n=2, **k): return C.run(v, w, n, None, 'cpu-upgrade', wait=False, api=api, **k)

def _finish_all(api, stage='COMPLETED'):
    api.stage = stage

def test_intent_and_estimate_rows_before_launch_and_job_shape():
    ROWS.clear(); w, v = make_page(); api = FakeApi(); seen = {}
    orig = api.run_job
    def run_job(**k):
        seen['intent'] = _rec(w); seen['rows'] = [r['what'] for r in ROWS]; return orig(**k)
    api.run_job = run_job
    rc = _start(w, v, api)
    assert rc == 3 and seen['intent']['state'] == 'open' and 'ESTIMATE' in seen['rows'][0], seen
    assert all(j['label'] for j in _rec(w)['jobs']) and len({j['label'] for j in _rec(w)['jobs']}) == 2
    k = api.last; assert k['attempts'] == 2 and k['scheduling_timeout'] == 300 and k['labels']['ys_run'] and k['labels']['chunks'] and 'HF_TOKEN' in k['secrets'] and k['command'][0] == 'python', k.keys()
    assert 'hf download' not in C.JOB_PY and "huggingface_hub import" in C.JOB_PY
    tags = {u[0].split('/')[1] for u in api.uploads}; assert len(tags) == 1

def test_an_empty_account_refuses_the_film_before_any_record_row_or_upload():
    import paidjob
    ROWS.clear(); w, v = make_page(); api = FakeApi()
    with Patched((paidjob, 'account_usd', lambda a: 0.001)): rc = _start(w, v, api)
    assert rc == 2 and not api.launched and not api.uploads and not ROWS and not C.load_run(w), 'an empty account launched, uploaded or wrote something'
    api = FakeApi('RUNNING'); rc = _start(w, v, api, n=3); assert rc == 3 and len(api.launched) == 3
    rec = _rec(w); rec['phase'] = 'launching'      # a crash: job 1 is out but its id was never saved; job 2 was never made
    rec['jobs'][1].update(job_id=None, launching=1.0); rec['jobs'][2].update(job_id=None, launching=None); api.launched.pop(); C.save_run(w, rec)
    with Patched((paidjob, 'account_usd', lambda a: 0.0)):
        try: C.start(api, v, w, 3, 'cpu-upgrade'); raise AssertionError('job 2 needs credit')
        except C.LaunchRefused as e: assert 'NO CREDIT' in str(e) and 'do not abandon' in str(e), e
    rec = _rec(w); assert rec['jobs'][1]['job_id'] and not rec['jobs'][2]['job_id'] and rec['state'] == 'open' and len(api.launched) == 2, 'the job that is out is taken in, the run waits for funds'
    rec['jobs'][2].update(terminal=True, fetched=True, actual_written=True); rec['jobs'][1].update(job_id=None, launching=1.0); rec['phase'] = 'launching'; C.save_run(w, rec)
    with Patched((paidjob, 'account_usd', lambda a: 0.0)): rc = C.start(api, v, w, 3, 'cpu-upgrade')
    assert rc == 3 and _rec(w)['jobs'][1]['job_id'] and len(api.launched) == 2, 'nothing left to create: an empty account blocks nothing'

def test_a_job_that_is_out_is_taken_in_before_every_refusal():
    import paidjob
    for name, patches, want in (('the money guard refuses', [(C, 'guard', lambda *a, **k: (False, ['REFUSED: the month is full']))], 2), ('paid jobs are off', [(paidjob, 'off_reason', lambda: 'paid jobs are OFF')], 2)):
        w, v = make_page(); api = FakeApi('RUNNING'); assert _start(w, v, api, n=3) == 3
        rec = _rec(w); rec['phase'] = 'launching'; rec['jobs'][1].update(job_id=None, launching=1.0); rec['jobs'][2].update(job_id=None, launching=None); api.launched.pop(); C.save_run(w, rec); rows = len(ROWS)
        with Patched(*patches): rc = C.start(api, v, w, 3, 'cpu-upgrade')
        rec = _rec(w); assert rc == want and rec['jobs'][1]['job_id'] and not rec['jobs'][2]['job_id'] and rec['state'] == 'open' and len(api.launched) == 2 and len(ROWS) == rows, (name, rc, rec['jobs'][1]['job_id'], len(api.launched))
    with Patched((paidjob, 'off_reason', lambda: 'paid jobs are OFF')):
        api.list_jobs = lambda **k: (_ for _ in ()).throw(OSError('no network')); rec['phase'] = 'launching'; C.save_run(w, rec); assert C.start(api, v, w, 3, 'cpu-upgrade') == 2, 'no network: still a plain refusal'

def test_the_look_asks_for_the_jobs_still_to_create_only():
    import paidjob
    w, v = make_page(); api = FakeApi('RUNNING'); assert _start(w, v, api, n=3) == 3
    rec = _rec(w); rec['phase'] = 'launching'; rec['estimate'] = 0.9; rec['jobs'][2].update(job_id=None, launching=None); api.launched.pop(); C.save_run(w, rec); asked = []
    with Patched((paidjob, 'credit_left', lambda a, est, out=0: (asked.append(round(est, 4)), (True, 'CREDIT: enough'))[1])): assert C.start(api, v, w, 3, 'cpu-upgrade') == 3
    assert asked == [0.3], asked

def test_no_second_start_while_a_record_is_open_and_wait_never_launches():
    w, v = make_page(); api = FakeApi('RUNNING'); _start(w, v, api); n = len(api.launched); est = len(ROWS)
    for _ in range(5):
        with Patched((C, 'wait_for', lambda *a, **k: False)): rc = C.run(v, w, 2, None, 'cpu-upgrade', api=api)
        assert rc == 3
    assert len(api.launched) == n and len(ROWS) == est, 'an open record: run only waits and fetches'
    assert C.start(api, v, w, 2, 'cpu-upgrade') == 2 and len(api.launched) == n, 'start refuses while a record is open'
    C.wait_for(api, w, seconds=0); assert len(api.launched) == n

def test_a_crash_in_the_middle_of_start_is_continued_by_label_without_a_second_job():
    w, v = make_page(); api = FakeApi('RUNNING'); _start(w, v, api, n=3); n = len(api.launched); assert n == 3
    rec = _rec(w); rec['phase'] = 'launching'
    for j in rec['jobs'][1:]: j['job_id'] = None; j['launching'] = None      # the process died after job 0 was saved; jobs 1 and 2 exist in the cloud
    C.save_run(w, rec); assert C.start(api, v, w, 3, 'cpu-upgrade') == 3
    assert len(api.launched) == n and all(j['job_id'] for j in _rec(w)['jobs']), 'existing jobs are adopted by label'
    rec = _rec(w); rec['jobs'][2]['job_id'] = None; rec['jobs'][2]['launching'] = 1.0; rec['phase'] = 'launching'; C.save_run(w, rec)
    api.launched.pop()      # job 2 is not in the list although the launch was marked
    try: C.start(api, v, w, 3, 'cpu-upgrade'); raise AssertionError('a marked launch with no job must stop')
    except C.LaunchPending as e: assert 'abandon' in str(e)

def test_uploads_come_before_each_launch():
    w, v = make_page(); api = FakeApi('RUNNING'); order = []; oup = api.upload_file; orun = api.run_job
    api.upload_file = lambda **k: (order.append(('up', k['path_in_repo'].rsplit('/', 1)[1])), oup(**k))[1]
    api.run_job = lambda **k: (order.append(('run', k['labels']['k'])), orun(**k))[1]
    _start(w, v, api, n=3)
    for k in range(3): assert order.index(('up', f'work_{k}.tar')) < order.index(('run', str(k))), order

def test_fetch_marks_chunks_ok_bad_and_failed_and_closes():
    ROWS.clear(); w, v = make_page(); api = FakeApi('COMPLETED'); _start(w, v, api, n=1)
    rec = _rec(w); c0, c1 = rec['jobs'][0]['chunks'][0], rec['jobs'][0]['chunks'][1]; tf = make_tar(rec['jobs'][0]['chunks'], bad_keys={c1['key']})
    with _hf(tf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    rec = _rec(w); st = rec['jobs'][0]['chunk_status']
    assert rc == 1 and rec['state'] == 'closed' and st[c0['key']] == 'ok' and st[c1['key']] == 'bad', (rc, st)
    assert sum('ACTUAL' in r['what'] for r in ROWS) == 1 and (w / 'chunks' / f"{c0['key']}.mp4").exists() and not (w / 'chunks' / f"{c1['key']}.mp4").exists()
    assert json.loads(C.failures_file(w).read_text())[c1['key']] == ['frames']

def test_failed_job_closes_lists_and_never_films_locally_or_relaunches():
    ROWS.clear(); w, v = make_page(); api = FakeApi('ERROR'); called = []
    orig = chunks.render; chunks.render = lambda *a, **k: called.append(1)
    try: rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    finally: chunks.render = orig
    n = len(api.launched); assert rc == 1 and not called and _rec(w)['state'] == 'closed', rc
    log = json.loads((w / 'path_log.json').read_text()); assert log[-1]['result'] == 'chunks-not-ok'
    assert sum('ACTUAL' in r['what'] for r in ROWS) == 1
    assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 1 and len(api.launched) == n, 'a call that waits does not start a new run'

def test_fetch_failure_stays_open_and_retries_without_a_second_actual_row():
    ROWS.clear(); w, v = make_page(); api = FakeApi('COMPLETED'); _start(w, v, api, n=1); tf = make_tar(_rec(w)['jobs'][0]['chunks']); calls = [0]
    import huggingface_hub
    with _hf(tf) as good:
        def dl(*a, **k):
            calls[0] += 1
            if calls[0] == 1: raise OSError('network')
            return good(*a, **k)
        huggingface_hub.hf_hub_download = dl
        rc1 = C.run(v, w, 1, None, 'cpu-upgrade', api=api); rec1 = _rec(w); rc2 = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc1 == 3 and rec1['state'] == 'open' and rc2 == 0 and _rec(w)['state'] == 'closed'
    assert sum('ACTUAL' in r['what'] for r in ROWS) == 1 and len(api.launched) == 1

def test_env_mismatch_is_not_cached_and_counts_as_a_failure():
    w, v = make_page(); api = FakeApi('COMPLETED'); _start(w, v, api, n=1); tf = make_tar(_rec(w)['jobs'][0]['chunks'], env='1.63.0')
    with _hf(tf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 1 and not list((w / 'chunks').glob('*.mp4')) and all(r == ['env'] for r in json.loads(C.failures_file(w).read_text()).values())

def test_unknown_stage_and_not_found_never_close_the_run_only_abandon_does():
    class A(FakeApi):
        def inspect_job(self, *, job_id): raise Http404('404 not found')
    ROWS.clear(); w, v = make_page(); api = A('PAUSING'); _start(w, v, api, n=1)
    for _ in range(3):
        with Patched((C, 'wait_for', lambda *a, **k: False)): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 3
    C.wait_for(api, w, seconds=0); rec = _rec(w); assert rec['state'] == 'open' and rec['jobs'][0]['stage'] == 'PAUSING' and not rec['jobs'][0]['terminal']
    api.list_jobs = lambda **k: []; C.wait_for(api, w, seconds=0); assert _rec(w)['jobs'][0]['stage'] == 'NOT_FOUND' and _rec(w)['state'] == 'open'
    import io, contextlib; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): C.status(w)
    assert 'cannot be found' in buf.getvalue() or 'UNKNOWN' in buf.getvalue()
    rc = C.abandon(api, w, _rec(w)['tag']); rec = _rec(w)
    assert rec['state'] == 'closed' and rec['closed_reason'] == 'abandoned' and not api.cancelled and rc == 1      # a job the hub has lost is not cancelled (review 2 row 1)
    assert sum('ACTUAL' in r['what'] for r in ROWS) == 1, 'the job we could not see is charged once, at its worst case'

def test_wait_limit_stops_the_loop_but_does_not_close():
    w, v = make_page(); api = FakeApi('RUNNING'); _start(w, v, api, n=1)
    rec = _rec(w); rec['jobs'][0]['launched_at'] = '2020-01-01T00:00:00Z'; C.save_run(w, rec)
    with Patched((C, 'wait_for', lambda *a, **k: False)): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 1 and _rec(w)['state'] == 'open'

def test_wait_backs_off_and_stays_under_the_api_limit():
    w, v = make_page(); api = FakeApi('RUNNING'); _start(w, v, api, n=1); sleeps = []; t = [0.0]
    C.wait_for(api, w, seconds=540, sleep=lambda s: (sleeps.append(s), t.__setitem__(0, t[0] + s)), clock=lambda: t[0])
    assert sleeps[:4] == [10, 20, 40, 60] and max(sleeps) == 60 and len(sleeps) < 15, sleeps

def test_a_new_start_films_only_chunks_not_ok_and_refuses_a_chunk_failed_twice_for_the_same_reason():
    w, v = make_page(); api = FakeApi('COMPLETED'); _start(w, v, api, n=1)
    rec = _rec(w); keys = [c['key'] for c in rec['jobs'][0]['chunks']]; tf = make_tar(rec['jobs'][0]['chunks'], bad_keys={keys[1]})
    with _hf(tf): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    n = len(api.launched); api.stage = 'RUNNING'; assert _start(w, v, api, n=1) == 3 and len(api.launched) == n + 1
    assert [c['key'] for c in _rec(w)['jobs'][0]['chunks']] == [keys[1]], 'only the chunk that is not ok'
    api.stage = 'COMPLETED'; tf2 = make_tar(_rec(w)['jobs'][0]['chunks'], bad_keys={keys[1]})
    with _hf(tf2): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert C.repeated_failures(w, [keys[1]]) == [keys[1]]
    n = len(api.launched); assert C.start(api, v, w, 1, 'cpu-upgrade') == 1 and len(api.launched) == n

def test_lock_atomic_and_fsync():
    import fcntl
    w, v = make_page(2); api = FakeApi('RUNNING'); w.mkdir(exist_ok=True)
    with open(w / 'cloud_runs.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 4 and not api.launched
    calls = []; real = os.fsync
    with Patched((os, 'fsync', lambda fd: (calls.append(fd), real(fd))[1])): _start(w, v, api, n=1)
    assert len(calls) >= 3 and not list(w.glob('.cloud_run.json.*.tmp'))

def test_guard_holds_run_limit_on_the_estimate_and_tooling_cap():
    import spend as sp
    ok, lines = C.guard(3.5, 4.0, 2); assert not ok and 'REFUSED' in lines[1], lines
    ok, lines = C.guard(0.5, 9.0, 2); assert ok and 'worst case $9.0000' in lines[0], lines
    with Patched((sp, 'spend', lambda **k: 32.0)): ok, lines = C.guard(0.5, 9.0, 2); assert not ok and 'month budget' in ' '.join(lines), lines
    import tooling_spend, spend as sp; old = tooling_spend.total; tooling_spend.total = lambda *a, **k: 9.9
    try: ok, lines = C.guard(0.1, 0.5, 1, tooling=True); assert not ok and 'cap' in ' '.join(lines)
    finally: tooling_spend.total = old
    with Patched((sp, 'spend', lambda **k: (_ for _ in ()).throw(OSError('x')))): ok, lines = C.guard(0.01, 0.02, 1)
    assert not ok and 'could not run' in ' '.join(lines)

def test_spend_month_is_utc_and_there_is_one_place_that_creates_a_job():
    src = pathlib.Path(C.__file__).read_text(); assert ('date.' + 'today()') not in src and src.count('api.run_job(') == 1 and 'def launch_jobs' in src

def test_cloud_job_script_uses_far_plate_name():
    import fingerprint; assert any(n.endswith('_far.jpg') for n in fingerprint.beat_images([dict(para=0, add=[dict(k='bgm', img='z', L=1)])], [dict(bg='paper')], 0))

def test_timeouts_and_split():
    assert C.timeouts([2.0]) == [1800] and C.timeouts([40]) == [(60 + 5) * 60]      # floor = ops/engine.json cloud_timeout_s
    j = C.split([dict(i=0, n=100), dict(i=1, n=90), dict(i=2, n=10)], 2); assert sorted(sum(c['n'] for c in x) for x in j) == [100, 100]

def test_production_job_script_is_valid_python():
    import ast; ast.parse(C.JOB_PY); assert 'cloud/%s/' in C.JOB_PY and 'env.json' in C.JOB_PY and 'result.json' in C.JOB_PY

def test_start_and_launch_jobs_refuse_by_themselves_with_paid_jobs_off():
    """the two functions that upload and create jobs are gated themselves: a direct call with paid jobs off uploads nothing and creates no job"""
    class Untouchable:
        def __getattr__(self, n): raise AssertionError('the hub was touched: ' + n)
    w, v = make_page(); before = sorted(p.name for p in w.iterdir()); rows = len(ROWS)
    with Patched((C.paidjob, 'off_reason', lambda: 'paid jobs are OFF (test)')):
        assert C.start(Untouchable(), v, w, 2, 'cpu-upgrade') == 2
        assert sorted(p.name for p in w.iterdir()) == before and len(ROWS) == rows, 'nothing is written'
        api = FakeApi(); job = dict(k=0, label='l', chunks=[], job_id=None, terminal=False, launching=None)
        try: C.launch_jobs(api, w, dict(tag='t', jobs=[job])); raise AssertionError('launch_jobs ran with paid jobs off')
        except C.LaunchRefused as e: assert 'OFF' in str(e), e
        assert not api.launched and not api.uploads



# ---------- the heavy lock (Q12) and the cloud: taken for the launch and each decode, never for the wait ----------
def _lock_holder():
    import heavylock
    env = {k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY_HELD')}
    p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(60)', str(pathlib.Path(heavylock.__file__).parent)], env=env, stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == 'held'; return p


def test_the_heavy_lock_is_held_to_launch_and_not_while_waiting():
    import heavylock
    ROWS.clear(); w, v = make_page(); api = FakeApi('RUNNING'); seen = {}
    orig = api.run_job
    api.run_job = lambda **k: (seen.setdefault('launch', heavylock.read()), orig(**k))[1]
    def wait_for(*a, **k): seen['wait'] = heavylock.read(); return False
    with Patched((C, 'wait_for', wait_for), (C, 'fetch', lambda *a: False)):      # _sleep stays the virtual clock: the hub throttle waits on it
        rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 3 and seen['launch'] and seen['wait'] is None, (rc, seen)


def test_the_fetch_decode_takes_the_heavy_lock_and_a_busy_lock_is_not_a_bad_chunk():
    import heavylock, media_safe
    ROWS.clear(); w, v = make_page(); api = FakeApi('RUNNING'); _start(w, v, api, n=1); job = _rec(w)['jobs'][0]; c = job['chunks'][0]
    (w / '_cloud').mkdir(exist_ok=True); seen = []
    class Hub:
        def list_repo_tree(s, repo, path_in_repo=None, repo_type=None): return [types.SimpleNamespace(path=f'{path_in_repo}/{n}') for n in (c['key'] + '.mp4', 'env.json')]
        def hf_hub_download(s, repo, path, repo_type=None, local_dir=None):
            f = pathlib.Path(local_dir) / path; f.parent.mkdir(parents=True, exist_ok=True)
            pins = json.loads((ROOT / 'pipeline/render/engine/render_env.json').read_text())
            f.write_text(json.dumps(dict(playwright=pins['playwright'], ffmpeg=pins['ffmpeg_version'], x264=pins['x264']))) if path.endswith('.json') else f.write_bytes(b'film'); return str(f)
    import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', Hub().hf_hub_download), (chunks, 'nframes', lambda f: c['n']), (media_safe, 'decode_problem', lambda f: seen.append(heavylock.read()))):
        p = _lock_holder()
        try:
            with Patched((C, 'FETCH_LOCK_WAIT', 0)):
                try: C.fetch_job(Hub(), 'T', 0, w, [job['chunks']]); raise AssertionError('decoded beside another heavy job')
                except C.HeavyBusy: pass
            assert not seen and not (w / 'chunks' / f"{c['key']}.mp4").exists() and not (w / 'cloud_failures.json').exists()
        finally: p.kill(); p.wait()
        ok, bad, keys = C.fetch_job(Hub(), 'T', 0, w, [job['chunks']])
    assert ok == 1 and seen and seen[0] and heavylock.read() is None, (ok, bad, seen)

def _finished_job_and_busy_lock(stage):
    """one job ended `stage` with all its chunks on the hub, and another process holds the heavy lock -> what the callers need"""
    import huggingface_hub
    ROWS.clear(); w, v = make_page(); api = FakeApi(stage); _start(w, v, api, n=1); cs = _rec(w)['jobs'][0]['chunks']; out = make_tar(cs)
    n_of = {c['key']: c['n'] for c in cs}
    return w, v, api, cs, out, ((chunks, 'nframes', lambda f: n_of[pathlib.Path(f).stem]), (C, 'FETCH_LOCK_WAIT', 0))


def test_abandon_never_throws_away_finished_chunks_that_wait_for_the_heavy_lock():
    """cloudon_rev4_N1: the record closed, the paid chunks were never fetched and the retry paid for them again"""
    for stage in ('COMPLETED', 'ERROR'):      # an ERROR job keeps what it uploaded: paid for too
        w, v, api, cs, out, patch = _finished_job_and_busy_lock(stage); tag = _rec(w)['tag']; buf = io.StringIO()
        with _hf(out), Patched(*patch):
            p = _lock_holder()
            try:
                with contextlib.redirect_stdout(buf): rc = C.abandon(api, w, tag)
            finally: p.kill(); p.wait()
            r = _rec(w); j = r['jobs'][0]; said = buf.getvalue()
            assert rc == 1 and r['state'] == 'open' and not j['fetched'] and 'abandoned' not in j['chunk_status'].values(), (stage, rc, r['state'], j['chunk_status'])
            assert 'heavy lock' in said and 'fetch --work' in said, said
            with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, tag)      # the heavy job has ended
        assert _rec(w)['state'] == 'closed' and all((w / 'chunks' / f"{c['key']}.mp4").exists() for c in cs) and len(api.launched) == 1, (stage, _rec(w)['jobs'][0])


def test_run_names_the_heavy_lock_not_a_failed_download():
    """cloudon_rev4_N1 / cloudon_rev4_N10"""
    w, v, api, cs, out, patch = _finished_job_and_busy_lock('COMPLETED')
    with _hf(out), Patched(*patch):
        p = _lock_holder()
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
            said = buf.getvalue(); assert rc == 3 and 'heavy lock' in said and 'download failed' not in said, (rc, said)
            r = _rec(w); r['jobs'][0]['launched_at'] = '2000-01-01T00:00:00Z'; C.save_run(w, r); buf = io.StringIO()
            with contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)      # past the wait limit
            said = buf.getvalue(); assert rc == 1 and 'heavy lock' in said and 'fetch --work' in said and 'abandon' not in said and _rec(w)['state'] == 'open', (rc, said)
        finally: p.kill(); p.wait()


def test_the_launch_waits_for_a_heavy_job_that_got_in_first():
    """cloudon_rev4_N3: render_video lets the lock go just before the cloud step; a job already waiting takes it, and the launch was refused at once"""
    ROWS.clear(); w, v = make_page(); api = FakeApi('RUNNING'); was = os.environ.pop('YS_HEAVY_WAIT', None)
    p = _lock_holder()
    t = threading.Timer(3, p.kill); t.start()
    try:
        with Patched((C, 'wait_for', lambda *a, **k: False), (C, 'fetch', lambda *a: False)), contextlib.redirect_stdout(io.StringIO()):
            try: rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
            except SystemExit as e: raise AssertionError(f'the launch was refused: {e}')
    finally:
        t.cancel(); p.kill(); p.wait()
        if was is not None: os.environ['YS_HEAVY_WAIT'] = was
    assert rc == 3 and len(api.launched) == 1, rc

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else 'cloud render test: all good'); sys.exit(1 if fails else 0)
