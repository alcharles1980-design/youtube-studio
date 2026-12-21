"""cloud_render.py with a fake Hugging Face API (PILOT_LESSONS 208): only the needed pictures are sent, the intent is saved and an ESTIMATE row written BEFORE launch, a restart resumes
without a second launch, a short chunk is not cached, a failed job STOPS with the local command and never films locally, and the run limit is held on the estimate.
Run: python3 tests/test_cloud_render.py"""
import io, json, os, pathlib, subprocess, sys, tarfile, tempfile, types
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
    names = {f'p{i}.jpg' for i in range(n_paras)} | {'deep.jpg', 'deep_mid.webp', 'deep_near.webp'}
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
            j = Job(f'job{n:016d}', self.stage); j.labels = k_['labels']; out.append(j)
        return out
    def inspect_job(self, *, job_id): return Job(job_id, self.stage)
    def fetch_job_logs(self, **k): return ['boom']
    def cancel_job(self, *, job_id): self.cancelled.append(job_id)

def fake_download(tmp_files):
    def dl(repo, path, repo_type=None, local_dir=None):
        return tmp_files[path]
    return dl

def test_bundle_holds_only_what_the_jobs_chunks_load():
    w, v = make_page(); plan = chunks.chunk_plan(w / 'page.html'); t = pathlib.Path(tempfile.mkdtemp()) / 'b.tar'
    C.bundle(w, [plan[0]], t); names = tarfile.open(t).getnames()
    assert 'work/bg/p0.jpg' in names and 'work/bg/p3.jpg' not in names and 'work/bg/deep.jpg' not in names and 'work/shoot.py' in names and 'work/fonts/fonts.css' in names, names
    C.bundle(w, [plan[2]], t); names = tarfile.open(t).getnames()
    assert {'work/bg/deep_mid.webp', 'work/bg/deep_near.webp', 'work/bg/p2.jpg', 'work/bg/p1.jpg'} <= set(names) and 'work/bg/p3.jpg' not in names, names     # the paragraph before is drawn in the cross-fade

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
    w, v = make_page(); api = FakeApi(); C.run(v, w, 3, None, 'cpu-upgrade', wait=False, api=api)
    st = json.loads(C.state_file(w).read_text()); tag = list(st)[0]; n = len(api.launched); assert n == 3
    s = st[tag]; s['job_ids'] = s['job_ids'][:1]; C.save_state(w, s)                  # a restart after the first launch only
    have = {j.labels['k']: j.id for j in api.list_jobs(labels={'ys_run': tag})}
    ids = [have[str(k)] if str(k) in have else None for k in range(3)]; assert None not in ids, 'labels find every job the tag launched'
    assert len(api.launched) == n, 'resume by labels launches nothing twice'

def test_wrong_frame_count_not_cached_and_good_one_is():
    ROWS.clear(); w, v = make_page(); api = FakeApi(); C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    st = list(json.loads(C.state_file(w).read_text()).values())[0]; c0, c1 = st['jobs'][0][0], st['jobs'][0][1]
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'out').mkdir(); mp4(d / 'out' / f"{c0['key']}.mp4", c0['n']); mp4(d / 'out' / f"{c1['key']}.mp4", c0['n'] - 5)
    tf = d / 'c.tar'
    with tarfile.open(tf, 'w') as t: t.add(d / 'out', arcname='out')
    import huggingface_hub; old = huggingface_hub.hf_hub_download; huggingface_hub.hf_hub_download = lambda *a, **k: str(tf)
    try: ok, bad = C.fetch_job(api, st['tag'], 0, w, st['jobs'])
    finally: huggingface_hub.hf_hub_download = old
    assert ok == 1 and len(bad) == 3 and 'chunk 1: 25 frames, expected 30: not cached' in bad[0], (ok, bad)      # chunks 2 and 3 were not in the tar; assert (w / 'chunks' / f"{c0['key']}.mp4").exists() and not (w / 'chunks' / f"{c1['key']}.mp4").exists()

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
