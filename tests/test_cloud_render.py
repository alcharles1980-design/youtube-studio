"""cloud_render.py with a fake Hugging Face API (PILOT_LESSONS 208): only the needed pictures are sent, the intent is saved and an ESTIMATE row written BEFORE launch, a restart resumes
without a second launch, a short chunk is not cached, a failed job STOPS with the local command and never films locally, and the run limit is held on the estimate.
Run: python3 tests/test_cloud_render.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import io, json, os, pathlib, subprocess, sys, tarfile, tempfile, types
import atexit, shutil
_BASE = tempfile.mkdtemp(prefix='ys_cloudtest_'); tempfile.tempdir = _BASE; atexit.register(shutil.rmtree, _BASE, True)      # the test's own temp folders go when it ends (a full states run made 25 GB)
os.environ['YS_HEAVY_LOCK'] = tempfile.mkdtemp() + '/heavy.lock'      # fake launches never take the machine's real heavy lock
os.environ['YS_CLOUD_EXPERIMENTAL'] = '1'      # the cloud path is switched off without this (step A)
ROOT = pathlib.Path(__file__).resolve().parent.parent
os.environ['YS_STAGETIME_LOG'] = tempfile.mkdtemp() + '/s.csv'
sys.path.insert(0, str(ROOT / 'pipeline/render')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import cloud_render as C, chunks, fonts

ROWS = []
C.cost_row = lambda what, est=None, actual=None, branch=None, tooling=False, costs=None: ROWS.append(dict(what=what, est=est, actual=actual, tooling=tooling))

def make_page(n_paras=4):
    """a built page whose paragraphs have pictures: paragraph i uses bg p<i>; paragraph 2 has a bgm with depth layers"""
    w = pathlib.Path(tempfile.mkdtemp()); (w / 'bg').mkdir(); fonts.install(w)
    paras = [dict(t0=i * 1.0, bg=f'p{i}', cam=[1, 1.1, 0, 0]) for i in range(n_paras)]
    beats = [dict(para=2, t0=2.2, add=[dict(k='bgm', img='deep', L=1, mv='lr')])]
    names = {f'p{i}.jpg' for i in range(n_paras)} | {'deep.jpg', 'deep_far.jpg', 'deep_mid.webp', 'deep_near.webp'}
    for n in names: (w / 'bg' / n).write_bytes(b'x' + n.encode())
    (w / 'noise.png').write_bytes(b'n')
    (w / 'page.html').write_text('x const BEATS=%s, PARAS=%s, FACE={}, LOGO=""; window.TOTAL=%s; z' % (json.dumps(beats), json.dumps(paras), float(n_paras)))
    v = w / 'content/2026-12-21-fixture'; v.mkdir(parents=True); return w, v

def mp4(path, frames):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:r=30', '-frames:v', str(frames), '-pix_fmt', 'yuv420p', str(path)], check=True)

class Job:
    def __init__(self, i, stage='COMPLETED', secs=120): self.id = i; self.status = types.SimpleNamespace(stage=stage); self.durations = types.SimpleNamespace(running_secs=secs); self.labels = {}

class FakeApi:
    def __init__(self, stage='COMPLETED'): self.uploads, self.launched, self.stage, self.cancelled = [], [], stage, []
    def list_jobs_hardware(self): return [types.SimpleNamespace(name='cpu-upgrade', unit_cost_usd=0.0005, unit_label='minute')]
    def create_repo(self, *a, **k): pass
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k):
        self.uploads.append((path_in_repo, path_or_fileobj if isinstance(path_or_fileobj, bytes) else pathlib.Path(path_or_fileobj).read_bytes()))
    def run_job(self, **k):
        j = Job(f'job{len(self.launched):016d}', 'RUNNING'); j.labels = k['labels']; self.launched.append(k); self.last = k; return j
    def list_jobs(self, labels=None, **k):
        out = []
        for n, k_ in enumerate(self.launched):
            if labels and any(k_['labels'].get(a) != b for a, b in labels.items()): continue
            j = Job(f'job{n:016d}', self.stage); j.labels = k_['labels']; out.append(j)
        return out
    def inspect_job(self, *, job_id): return Job(job_id, self.stage)
    def fetch_job_logs(self, **k): return ['boom']
    def cancel_job(self, *, job_id): self.cancelled.append(job_id)

def make_tar(chunk_list, bad_keys=(), env='1.66.1'):
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'out').mkdir()
    for c in chunk_list: mp4(d / 'out' / f"{c['key']}.mp4", c['n'] - 5 if c['key'] in bad_keys else c['n'])
    if env: (d / 'out/env.json').write_text(json.dumps({'playwright': env}))
    tf = d / 'c.tar'
    with tarfile.open(tf, 'w') as t: t.add(d / 'out', arcname='out')
    return str(tf)

class Patched:
    """set module attributes for one test and always put them back (a stub must not leak into the next test)"""
    def __init__(self, *pairs): self.pairs = pairs
    def __enter__(self): self.old = [(o, n, getattr(o, n)) for o, n, _ in self.pairs]; [setattr(o, n, v) for o, n, v in self.pairs]
    def __exit__(self, *a): [setattr(o, n, v) for o, n, v in self.old]

def fake_download(tmp_files):
    def dl(repo, path, repo_type=None, local_dir=None):
        return tmp_files[path]
    return dl

def test_bundle_holds_only_what_the_jobs_chunks_load():
    w, v = make_page(); plan = chunks.chunk_plan(w / 'page.html'); t = pathlib.Path(tempfile.mkdtemp()) / 'b.tar'
    C.bundle(w, [plan[0]], t); names = tarfile.open(t).getnames()
    assert 'work/bg/p0.jpg' in names and 'work/bg/p3.jpg' not in names and 'work/bg/deep.jpg' not in names and 'work/shoot.py' in names and 'work/fonts/fonts.css' in names, names
    C.bundle(w, [plan[2]], t); names = tarfile.open(t).getnames()
    assert {'work/bg/deep_far.jpg', 'work/bg/deep_mid.webp', 'work/bg/deep_near.webp', 'work/bg/p2.jpg', 'work/bg/p1.jpg'} <= set(names) and 'work/bg/p3.jpg' not in names, names     # the paragraph before is drawn in the cross-fade

def test_intent_and_estimate_rows_before_launch_and_job_shape():
    ROWS.clear(); w, v = make_page(); api = FakeApi(); seen = {}
    orig = api.run_job
    def run_job(**k):
        seen['intent'] = json.loads(C.state_file(w).read_text()); seen['rows'] = [r['what'] for r in ROWS]; return orig(**k)
    api.run_job = run_job
    rc = C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api)
    assert rc == 3 and seen['intent'] and seen['rows'][0].endswith('ESTIMATE (cloud render, 2 chunks, cpu-upgrade)') or 'ESTIMATE' in seen['rows'][0], seen
    k = api.last; assert k['attempts'] == 2 and k['scheduling_timeout'] == 300 and k['labels']['ys_run'] and 'HF_TOKEN' in k['secrets'] and k['command'][0] == 'python', k.keys()
    assert 'hf download' not in C.JOB_PY and "huggingface_hub import" in C.JOB_PY, 'the job must use the Python API, not the hf command'
    tags = {u[0].split('/')[1] for u in api.uploads}; assert len(tags) == 1 and list(tags)[0].count('-') >= 3

def test_restart_resumes_without_a_second_launch():
    w, v = make_page(); api = FakeApi('RUNNING'); C.run(v, w, 3, None, 'cpu-upgrade', wait=False, api=api)
    tag = list(json.loads(C.state_file(w).read_text()))[0]; n = len(api.launched); assert n == 3
    s = C.load_state(w, tag); s['job_ids'] = s['job_ids'][:1]; C.save_state(w, s)                  # a restart after the first launch only
    with Patched((C, 'poll', lambda *a, **k: {j.id: 'RUNNING' for j in api.list_jobs()})): rc = C.resume_open(api, w, C.load_state(w, tag))
    assert rc == 3 and len(api.launched) == n, 'resume_open finds the launched jobs by their labels and launches nothing twice'
    assert len(C.load_state(w, tag)['job_ids']) == 3

def test_wrong_frame_count_not_cached_and_good_one_is():
    ROWS.clear(); w, v = make_page(); api = FakeApi(); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; c0, c1 = st['jobs'][0][0], st['jobs'][0][1]
    tf = make_tar([c0, c1], bad_keys={c1['key']})
    import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: tf)): ok, bad, bkeys = C.fetch_job(api, st['tag'], 0, w, st['jobs'])
    assert ok == 1 and len(bad) == 3 and 'chunk 1: 25 frames, expected 30: not cached' in bad[0] and c1['key'] in bkeys, (ok, bad)      # chunks 2 and 3 were not in the tar
    assert (w / 'chunks' / f"{c0['key']}.mp4").exists() and not (w / 'chunks' / f"{c1['key']}.mp4").exists()

def test_failed_job_stops_logs_and_never_films_locally():
    ROWS.clear(); w, v = make_page(); api = FakeApi('ERROR'); called = []
    orig = chunks.render; chunks.render = lambda *a, **k: called.append(1)
    try: rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    finally: chunks.render = orig
    assert rc == 1 and not called, rc
    log = json.loads((w / 'path_log.json').read_text()); assert log[0]['result'] == 'failed' and '--path local' in log[0]['local_command'], log
    assert any('ACTUAL' in r['what'] for r in ROWS) and not (w / 'chunks').exists() or not list((w / 'chunks').glob('*.mp4'))

def test_slice_returns_running_while_jobs_run():
    api = FakeApi('RUNNING'); w, v = make_page(); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api); st = list(json.loads(C.state_file(w).read_text()).values())[0]
    clock = [0]; got = C.poll(api, st['tag'], st['job_ids'], seconds=30, every=15, sleep=lambda s: clock.__setitem__(0, clock[0] + s), now=lambda: clock[0])
    assert set(got.values()) == {'RUNNING'} and C.settle(api, w, st, got) == 3

def test_guard_holds_run_limit_on_the_estimate_and_tooling_cap():
    ok, lines = C.guard(3.5, 4.0, 2); assert not ok and 'REFUSED' in lines[1], lines
    ok, lines = C.guard(0.5, 9.0, 2); assert ok and 'worst case $9.0000' in lines[0], 'the worst case is printed but the limit is on the estimate'
    import tooling_spend; old = tooling_spend.total; tooling_spend.total = lambda *a, **k: 9.9
    try: ok, lines = C.guard(0.1, 0.5, 1, tooling=True); assert not ok and 'cap' in ' '.join(lines)
    finally: tooling_spend.total = old

def test_second_run_continues_the_open_run_and_launches_nothing():
    ROWS.clear(); w, v = make_page(); api = FakeApi('RUNNING'); C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api); n = len(api.launched); rows = len(ROWS); ups = len(api.uploads)
    with Patched((C, 'poll', lambda *a, **k: {j.id: 'RUNNING' for j in api.list_jobs()})): rc = C.run(v, w, 2, None, 'cpu-upgrade', api=api)
    assert rc == 3 and len(api.launched) == n and len(ROWS) == rows and len(api.uploads) == ups, 'a second run must not launch, upload or write an ESTIMATE row again'

def test_finished_but_unfetched_run_is_fetched_not_relaunched():
    ROWS.clear(); w, v = make_page(); api = FakeApi('COMPLETED'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api); n = len(api.launched)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; tf = make_tar(st['jobs'][0])
    import huggingface_hub; old = huggingface_hub.hf_hub_download; calls = [0]
    def dl(*a, **k):
        calls[0] += 1
        if calls[0] <= 2: raise OSError('network')
        return str(tf)
    huggingface_hub.hf_hub_download = dl
    try:
        oldpoll = C.poll; C.poll = lambda *a, **k: {j.id: 'COMPLETED' for j in api.list_jobs()}
        rc1 = C.run(v, w, 1, None, 'cpu-upgrade', api=api); actual_rows = sum('ACTUAL' in r['what'] for r in ROWS)
        rc2 = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    finally: huggingface_hub.hf_hub_download = old; C.poll = oldpoll
    assert rc1 == 1 and rc2 == 0 and len(api.launched) == n, (rc1, rc2, len(api.launched), n)
    assert actual_rows == 1 and sum('ACTUAL' in r['what'] for r in ROWS) == 1, 'the ACTUAL row is written once even when the fetch failed and was retried'
    assert len(list((w / 'chunks').glob('*.mp4'))) == 4

def _hf(tf): import huggingface_hub; return Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: tf))

def test_wrong_frame_chunk_closes_the_run_and_is_refilmed():          # hf_rev2_N3
    w, v = make_page(); api = FakeApi('COMPLETED'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; bad = st['jobs'][0][1]['key']; tf = make_tar(st['jobs'][0], bad_keys={bad})
    with _hf(tf), Patched((C, 'poll', lambda *a, **k: {j.id: 'COMPLETED' for j in api.list_jobs()})): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 1 and not (w / 'chunks' / f'{bad}.mp4').exists()
    assert C.open_run(w, {bad}) is None, 'a run whose chunk has the wrong frame count is closed, not kept open for ever'
    n = len(api.launched)
    with _hf(tf), Patched((C, 'poll', lambda *a, **k: {j.id: 'RUNNING' for j in api.list_jobs()})): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert len(api.launched) == n + 1, 'the next run films the bad chunk again'

def test_crash_during_uploads_reuploads_before_any_launch():          # hf_rev2_N4
    w, v = make_page(); api = FakeApi('RUNNING'); order = []
    oup = api.upload_file; orun = api.run_job
    api.upload_file = lambda **k: (order.append(('up', k['path_in_repo'].rsplit('/', 1)[1])), oup(**k))[1]
    api.run_job = lambda **k: (order.append(('run', k['labels']['k'])), orun(**k))[1]
    C.run(v, w, 3, None, 'cpu-upgrade', wait=False, api=api)
    for k in range(3):
        assert order.index(('up', f'work_{k}.tar')) < order.index(('run', str(k))), order      # each job only after its own upload
    tag = list(json.loads(C.state_file(w).read_text()))[0]; s = C.load_state(w, tag)
    s['job_ids'] = []; s['uploaded'] = [0]; s['spec_up'] = True; s['launching'] = {}; C.save_state(w, s)                  # a crash after work_0 only
    api2 = FakeApi('RUNNING')
    with Patched((C, 'poll', lambda *a, **k: {})): C.resume_open(api2, w, C.load_state(w, tag), wait=False)
    ups = [u[0].rsplit('/', 1)[1] for u in api2.uploads]
    assert 'work_1.tar' in ups and 'work_2.tar' in ups and 'work_0.tar' not in ups and len(api2.launched) == 3, (ups, len(api2.launched))

def test_open_run_with_some_chunks_launches_the_rest():          # hf_rev2_N5
    w, v = make_page(); api = FakeApi('RUNNING')
    plan = chunks.chunk_plan(w / 'page.html'); first = [c for c in C.todo(v, w)[1]][:1]
    C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api, keep=first); n = len(api.launched); assert n == 1
    with Patched((C, 'poll', lambda *a, **k: {j.id: 'RUNNING' for j in api.list_jobs()}), (C, 'finish', lambda *a, **k: 3)):
        rc = C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    held = {c['key'] for j in json.loads(C.state_file(w).read_text()).values() for jj in j['jobs'] for c in jj}
    assert {c['key'] for c in C.todo(v, w)[1]} <= held, 'every missing chunk is held by some run'
    assert len(api.launched) == 2, 'a second job for the chunks the open run did not hold'

def test_job_with_other_playwright_is_not_cached():          # hf_rev2_N6
    w, v = make_page(); api = FakeApi('COMPLETED'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]
    for env in ('1.63.0', None):
        tf = make_tar(st['jobs'][0], env=env)
        with _hf(tf): ok, bad, bk = C.fetch_job(api, st['tag'], 0, w, st['jobs'])
        assert ok == 0 and bad and 'playwright' in bad[0] and not list((w / 'chunks').glob('*.mp4')), (env, ok, bad)

def test_fallback_actual_counts_both_attempts_and_month_check_failure_refuses():          # hf_rev2_N9
    import spend as sp
    with Patched((sp, 'spend', lambda **k: (_ for _ in ()).throw(OSError('x')))): ok, lines = C.guard(0.01, 0.02, 1)
    assert not ok and 'could not run' in ' '.join(lines)
    src = pathlib.Path(C.__file__).read_text(); assert "* ATTEMPTS" in src[src.index('def settle'):src.index('def load_state')]

def test_wait_limit_stops_and_unknown_job_is_inspected():          # hf_rev2_N11
    w, v = make_page(); api = FakeApi('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; st['created'] = '2020-01-01T00:00:00Z'; st['launched_at'] = {'0': '2020-01-01T00:00:00Z'}; C.save_state(w, st)
    with Patched((C, 'poll', lambda *a, **k: {j: 'RUNNING' for j in st['job_ids']}), (C, 'settle', lambda *a, **k: 3)):
        rc = C.finish(api, w, C.load_state(w, st['tag']))
    assert rc == 1, 'a run past its own timeouts stops with the cancel command'
    api2 = FakeApi('ERROR'); api2.list_jobs = lambda **k: []; got = C.poll(api2, 'x', ['jobX'], seconds=0)
    assert got == {'jobX': 'ERROR'}, got

def test_wait_limit_counts_from_the_launch_not_from_the_saved_intent():          # hf_rev3_P2
    w, v = make_page(); api = FakeApi('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; st['created'] = '2020-01-01T00:00:00Z'; C.save_state(w, st)      # saved long ago, launched just now
    with Patched((C, 'poll', lambda *a, **k: {j: 'RUNNING' for j in st['job_ids']}), (C, 'settle', lambda *a, **k: 3)):
        assert C.finish(api, w, C.load_state(w, st['tag'])) == 3

def test_resume_does_not_count_the_runs_own_estimate_twice():          # hf_rev3_P3
    seen = {}
    import spend as sp
    with Patched((sp, 'spend', lambda **k: 39.0)): ok, lines = C.guard(0.5, 2.0, 1, spend_now=-0.5)
    assert not ok; seen['a'] = ok
    with Patched((sp, 'spend', lambda **k: 38.4)): ok, lines = C.guard(0.5, 2.0, 1, spend_now=-0.5)
    assert ok, lines

def test_same_failure_twice_is_not_paid_for_again():          # hf_rev3_P5
    w, v = make_page(); api = FakeApi('COMPLETED'); keys = []
    for round_ in range(2):
        C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
        st = sorted(json.loads(C.state_file(w).read_text()).values(), key=lambda x: x['created'] + x['tag'])[-1]; keys = [c['key'] for c in st['jobs'][0]]
        tf = make_tar(st['jobs'][0], env='1.63.0')
        with _hf(tf), Patched((C, 'poll', lambda *a, **k: {j.id: 'COMPLETED' for j in api.list_jobs()})): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
        assert rc == 1
    n = len(api.launched)
    assert C.repeated_failures(w, keys) == sorted(keys)
    assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1 and len(api.launched) == n, 'a chunk that failed twice for the same reason is not launched a third time'

def test_invariant_many_run_calls_launch_each_chunk_once():          # hf_rev3_P1: one source of truth, many calls, crashes and partial runs mixed in
    import random
    w, v = make_page(6); api = FakeApi('RUNNING'); plan, todo_all = C.todo(v, w); allkeys = [c['key'] for c in todo_all]
    C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api, keep=todo_all[:2])          # a partial run first
    def launched_keys():
        return [c['key'] for k in api.launched for c in json.loads(C.state_file(w).read_text())[k['labels']['ys_run']]['jobs'][int(k['labels']['k'])]]
    rnd = random.Random(7)
    for i in range(14):
        if i == 4:      # a crash: the newest run loses its job ids, as if the process died after saving the intent
            runs = sorted(json.loads(C.state_file(w).read_text()).values(), key=lambda x: x['tag']); s = C.load_state(w, runs[-1]['tag']); s['job_ids'] = s['job_ids'][:0]; s['uploaded'] = []; s['spec_up'] = False; C.save_state(w, s)
        with Patched((C, 'poll', lambda *a, **k: {j.id: 'RUNNING' for j in api.list_jobs()})): C.run(v, w, rnd.choice([1, 2, 3]), None, 'cpu-upgrade', api=api, wait=rnd.choice([True, False]))
        lk = launched_keys(); dup = {k for k in lk if lk.count(k) > 1}
        assert not dup, f'call {i}: chunks launched more than once: {sorted(dup)}'
    assert set(launched_keys()) == set(allkeys), 'every chunk is launched by some run'

def test_open_run_is_settled_even_when_every_chunk_is_cached():          # hf_rev4_R3
    ROWS.clear(); w, v = make_page(2); api = FakeApi('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    (w / 'chunks').mkdir(exist_ok=True)
    for c in C.todo(v, w)[0]: mp4(w / 'chunks' / f"{c['key']}.mp4", c['n'])
    tf = make_tar(list(json.loads(C.state_file(w).read_text()).values())[0]['jobs'][0])
    with _hf(tf), Patched((C, 'poll', lambda *a, **k: {j.id: 'COMPLETED' for j in api.list_jobs()})): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 0 and sum('ACTUAL' in r['what'] for r in ROWS) == 1 and not C.open_runs(w), 'the ACTUAL row is written and the run closed'

def test_failed_job_is_counted_as_a_failure_and_run_stops_while_sibling_runs():          # hf_rev4_R1_R2
    w, v = make_page(4); api = FakeApi('RUNNING'); C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api); n = len(api.launched)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; ids = st['job_ids']
    with Patched((C, 'poll', lambda *a, **k: {ids[0]: 'ERROR', ids[1]: 'RUNNING'}), (C, 'running_minutes', lambda j: 1.0)):
        rc = C.run(v, w, 2, None, 'cpu-upgrade', api=api)
    assert rc == 3 and len(api.launched) == n, 'nothing is launched in the call that meets a failed job; the healthy sibling is still waited for'
    f = json.loads(C.failures_file(w).read_text()); assert any(r == ['job-ERROR'] for r in f.values()), f

def test_run_lock_and_atomic_state():          # hf_rev4_R5
    import fcntl
    w, v = make_page(2); api = FakeApi('RUNNING'); w.mkdir(exist_ok=True)
    with open(w / 'cloud_runs.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 2 and not api.launched, 'a second call is refused while the lock is held'
    C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api); assert not list(w.glob('.cloud_runs.json.*.tmp')) and json.loads(C.state_file(w).read_text())

def test_own_estimate_rows_are_zero_without_rows():          # hf_rev4_R4
    assert C.own_estimate_rows(dict(tag='no-such-tag-xyz')) == 0

def test_a_second_launch_phase_in_one_invocation_raises():          # pass 5: the design guard
    C.new_invocation()
    with C.launch_phase(): pass
    try:
        with C.launch_phase(): pass
        raise AssertionError('a second launch phase was allowed')
    except RuntimeError as e: assert 'second launch phase' in str(e)
    C.new_invocation()
    try: C.launch(FakeApi(), dict(tag='t', jobs=[[]], video='v', flavor='f', timeouts=[1]), '.', 0); raise AssertionError('launch outside the phase')
    except RuntimeError as e: assert 'outside the launch phase' in str(e)

def test_wait_calls_never_launch_and_a_missing_chunk_is_reported_not_relaunched():          # hf_rev5_N1
    w, v = make_page(2); api = FakeApi('COMPLETED'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api); n = len(api.launched)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; tf = make_tar(st['jobs'][0], bad_keys={st['jobs'][0][0]['key']})
    with _hf(tf), Patched((C, 'poll', lambda *a, **k: {j.id: 'COMPLETED' for j in api.list_jobs()})): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
    assert rc == 1 and len(api.launched) == n and json.loads(C.failures_file(w).read_text()), 'the wait call stops and records, it does not launch'

def test_unknown_stage_and_deleted_job_do_not_wedge_the_run():          # hf_rev5_N3
    class A(FakeApi):
        def inspect_job(self, *, job_id): raise RuntimeError('404 not found')
    w, v = make_page(2); api = A('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api); st = list(json.loads(C.state_file(w).read_text()).values())[0]
    assert C._inspect_stage(api, 'x') == 'DELETED'
    with Patched((C, 'poll', lambda *a, **k: {st['job_ids'][0]: 'PAUSING'}), (C, 'UNKNOWN_LIMIT', 0)):
        C.settle(api, w, C.load_state(w, st['tag']), {st['job_ids'][0]: 'PAUSING'})
        import time as _t; _t.sleep(0.01); rc = C.settle(api, w, C.load_state(w, st['tag']), {st['job_ids'][0]: 'PAUSING'})
    assert rc == 1 and not C.open_runs(w), 'an unknown stage past the limit settles the run as DELETED, and an uninspectable job does not raise'

def test_launch_label_is_deterministic_and_atomic_writes_are_synced():          # hf_rev5_N5_N6
    w, v = make_page(2); api = FakeApi('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; import hashlib
    assert api.launched[0]['labels']['chunks'] == hashlib.sha1(''.join(c['key'] for c in st['jobs'][0]).encode()).hexdigest()[:12]
    calls = []; real = os.fsync
    with Patched((os, 'fsync', lambda fd: (calls.append(fd), real(fd))[1])): C.path_log(w, x=1); C.save_state(w, st)
    assert len(calls) >= 2, 'the state and the path log are flushed to disk before the rename'

def test_spend_month_is_utc():          # hf_rev5_N7
    src = pathlib.Path(C.__file__).read_text(); assert ('date.' + 'today()') not in src

def test_worst_case_counts_every_attempt_and_tooling_is_kept_in_state():
    ROWS.clear(); w, v = make_page(); api = FakeApi('RUNNING'); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api, tooling=True)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; one = sum(t / 60 * st['price'] for t in st['timeouts'])
    assert st['tooling'] is True and abs(st['worst'] - round(one * C.ATTEMPTS, 4)) < 1e-6 and C.ATTEMPTS == 2, st['worst']
    api.stage = 'COMPLETED'; ROWS.clear(); C.settle(api, w, st, {j: 'ERROR' for j in st['job_ids']})
    assert ROWS and all(r['tooling'] for r in ROWS), 'the ACTUAL row of a tooling run carries the tooling label even when settled later'

def test_cloud_job_script_uses_far_plate_name():
    import fingerprint; assert any(n.endswith('_far.jpg') for n in fingerprint.beat_images([dict(para=0, add=[dict(k='bgm', img='z', L=1)])], [dict(bg='paper')], 0))

def test_timeouts_and_split():
    assert C.timeouts([2.0]) == [600] and C.timeouts([20]) == [(30 + 5) * 60]
    j = C.split([dict(i=0, n=100), dict(i=1, n=90), dict(i=2, n=10)], 2); assert sorted(sum(c['n'] for c in x) for x in j) == [100, 100]

def test_production_job_script_is_valid_python():
    import ast; ast.parse(C.JOB_PY); assert 'cloud/%s/' in C.JOB_PY and 'env.json' in C.JOB_PY and 'result.json' in C.JOB_PY

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else 'cloud render test: all good'); sys.exit(1 if fails else 0)
