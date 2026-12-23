"""Hardening before the first full cloud render (22 Dec 2026): the video budget is checked, the job stops before filming on another ffmpeg / x264 (apt version pinned), chunks upload as each finishes with
retries and the fetch takes whatever is there, workers are sized from the job's real CPU allowance and several chunks are filmed at once. The REAL job script (cloud_render.JOB_PY) runs here in a child
process against a fake hub folder, a fake playwright and a fake shoot.py; nothing is launched.  Run: python3 tests/test_cloud_harden.py"""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, tarfile, tempfile, types
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T
C, ROWS, FakeApi, Patched, ROOT = T.C, T.ROWS, T.FakeApi, T.Patched, T.ROOT
chunks = T.chunks
PINS = T.PINS
FFTOKEN = PINS['ffmpeg_version'].split()[2]

FAKE_HUB = r'''
import json, os, pathlib, shutil
HUB = pathlib.Path(os.environ['FAKE_HUB'])
def _log(**k): open(os.environ['FAKE_LOG'], 'a').write(json.dumps(k) + '\n')
class EntryNotFoundError(Exception): pass
class CommitOperationAdd:
    def __init__(s, path_in_repo, path_or_fileobj): s.path_in_repo, s.path_or_fileobj = path_in_repo, path_or_fileobj
def hf_hub_download(repo, path, repo_type=None, local_dir=None):
    d = pathlib.Path(local_dir) / path; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(HUB / path, d); return str(d)
class _F:
    def __init__(s, p): s.path = p
class HfApi:
    def create_commit(s, repo_id, operations, commit_message, repo_type=None):
        c = pathlib.Path(os.environ['FAKE_LOG'] + '.fails'); left = int(c.read_text()) if c.exists() else int(os.environ.get('FAKE_FAILS', 0))
        if left > 0: c.write_text(str(left - 1)); _log(ev='commit-failed'); raise ConnectionError('429 too many requests')
        for o in operations:
            d = HUB / o.path_in_repo; d.parent.mkdir(parents=True, exist_ok=True)
            d.write_bytes(o.path_or_fileobj) if isinstance(o.path_or_fileobj, bytes) else shutil.copy(o.path_or_fileobj, d)
        _log(ev='commit', files=[o.path_in_repo.rsplit('/', 1)[1] for o in operations])
    def upload_file(s, *, path_or_fileobj, path_in_repo, repo_id, repo_type=None):
        s.create_commit(repo_id, [CommitOperationAdd(path_in_repo, path_or_fileobj)], 'up', repo_type)
    def list_repo_tree(s, repo_id, path_in_repo=None, repo_type=None):
        d = HUB / path_in_repo
        if not d.is_dir(): raise EntryNotFoundError(path_in_repo)
        return [_F(path_in_repo + '/' + f.name) for f in sorted(d.iterdir())]
'''

FAKE_PW = r'''
import contextlib
class _B:
    version = '999.fake'
    def close(s): pass
@contextlib.contextmanager
def sync_playwright():
    class P:
        class chromium:
            @staticmethod
            def launch(): return _B()
    yield P
'''

# films z-a frames; FAIL_AT makes the chunk that starts at that frame crash; every start and end is logged
FAKE_SHOOT = r'''
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavylock; heavylock.acquire('shoot', min_gb=0)      # as shoot.py does: films run side by side only because the job holds the lock for all of them
a, z = int(sys.argv[4]), int(sys.argv[5])
log = lambda **k: open(os.environ['FAKE_LOG'], 'a').write(json.dumps(k) + '\n')
log(ev='film-start', a=a, t=time.time())
time.sleep(float(os.environ.get('FAKE_SECONDS', 0.3)))
if str(a) in os.environ.get('FAIL_AT', '').split(','): sys.exit(9)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:r=30', '-frames:v', str(z - a), '-pix_fmt', 'yuv420p', sys.argv[2]], check=True)
log(ev='film-end', a=a, t=time.time())
'''

RUNNER = r'''
import importlib.metadata, json, os, subprocess, sys, time
sys.path.insert(0, os.environ['FAKES'])
real = subprocess.run
def run(cmd, *a, **k):
    text = cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))
    log = lambda **kw: open(os.environ['FAKE_LOG'], 'a').write(json.dumps(kw) + '\n')
    if '-m pip' in text: return subprocess.CompletedProcess(cmd, 0, '', '')
    if 'apt-get' in text:
        log(ev='apt', cmd=text); bad = sum('"ev": "apt"' in l for l in open(os.environ['FAKE_LOG'])) <= int(os.environ.get('FAKE_APT_FAILS', 0))
        return subprocess.CompletedProcess(cmd, 100 if bad else 0, 'E: Failed to fetch ... Hash Sum mismatch' if bad else '', '')
    if text == 'ffmpeg -version': return subprocess.CompletedProcess(cmd, 0, 'ffmpeg version %s Copyright\n' % os.environ['FAKE_FFMPEG'], '')
    if text.endswith('-f h264 -'): return subprocess.CompletedProcess(cmd, 0, b'..x264 - core ' + os.environ['FAKE_X264'].encode() + b' H.264', b'')
    return real(cmd, *a, **k)
subprocess.run = run
ver = importlib.metadata.version
importlib.metadata.version = lambda n: os.environ['FAKE_PLAYWRIGHT'] if n == 'playwright' else ver(n)
_sleep = time.sleep
time.sleep = lambda s: _sleep(min(s, 0.05))
import cloud_job
'''


class Job:
    """one job's world: a fake hub folder holding jobspec.json and work_0.tar, and a log of what the job script did"""
    def __init__(s, chunks_, workers=1, vcpus=8, spec_extra=None):
        d = s.d = pathlib.Path(tempfile.mkdtemp()); s.chunks = chunks_
        for n in ('fakes/playwright', 'hub/cloud/T', 'src/work', 'job'): (d / n).mkdir(parents=True)
        (d / 'fakes/huggingface_hub.py').write_text(FAKE_HUB); (d / 'fakes/playwright/__init__.py').write_text(''); (d / 'fakes/playwright/sync_api.py').write_text(FAKE_PW)
        (d / 'fakes/cloud_job.py').write_text(C.JOB_PY); (d / 'runner.py').write_text(RUNNER)
        (d / 'src/work/shoot.py').write_text(FAKE_SHOOT); (d / 'src/work/page.html').write_text('page')
        for n in ('heavylock.py', 'diskcheck.py'): shutil.copy(pathlib.Path(C.__file__).parent / 'engine' / n, d / 'src/work' / n)      # the bundle carries them
        with tarfile.open(d / 'hub/cloud/T/work_0.tar', 'w') as t: t.add(d / 'src/work', arcname='work')
        spec = dict(jobs=[chunks_], commit='x', workers=workers, vcpus=vcpus, pins=C.job_pins() if hasattr(C, 'job_pins') else {}, apt_preferences=C.apt_preferences() if hasattr(C, 'job_pins') else ''); spec.update(spec_extra or {})
        (d / 'hub/cloud/T/jobspec.json').write_text(json.dumps(spec))

    def run(s, cpu_max='800000 100000', **env):
        d = s.d; (d / 'cpu.max').write_text(cpu_max)
        e = dict(os.environ, FAKES=str(d / 'fakes'), FAKE_HUB=str(d / 'hub'), FAKE_LOG=str(d / 'log'), FAKE_FFMPEG=FFTOKEN, FAKE_X264=PINS['x264'][5:], FAKE_PLAYWRIGHT=PINS['playwright'],
                 JOBK='0', TAG='T', REPO='r', YS_JOB_DIR=str(d / 'job'), YS_APT_DIR=str(d / 'job'), YS_CGROUP_CPU_MAX=str(d / 'cpu.max')); e.update({k: str(v) for k, v in env.items()})
        e = {k: v for k, v in e.items() if not k.startswith('YS_HEAVY')}      # a cloud container has no lock of this machine
        r = subprocess.run([sys.executable, str(d / 'runner.py')], env=e, capture_output=True, text=True, timeout=120); s.out = r.stdout + r.stderr; return r.returncode

    def log(s, ev=None):
        f = s.d / 'log'; rows = [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
        return [r for r in rows if ev is None or r['ev'] == ev]

    def hub(s):
        o = s.d / 'hub/cloud/T/out_0'; return sorted(p.name for p in o.iterdir()) if o.is_dir() else []

    def overlap(s):
        ev = sorted([(r['t'], 1) for r in s.log('film-start')] + [(r['t'], -1) for r in s.log('film-end')]); n = top = 0
        for _, x in ev: n += x; top = max(top, n)
        return top


def chunk(i, n=6): return dict(i=i, key=f'k{i}', a=i * 100, z=i * 100 + n, n=n)


class HubDir:
    """the local side of a finished Job: its hub folder answers list_repo_tree and hf_hub_download"""
    def __init__(s, job): s.root = job.d / 'hub'
    def list_repo_tree(s, repo, path_in_repo=None, repo_type=None):
        d = s.root / path_in_repo.replace(path_in_repo.split('/')[1], 'T')
        if not d.is_dir(): raise type('EntryNotFoundError', (Exception,), {})(path_in_repo)
        return [types.SimpleNamespace(path=f'{path_in_repo}/{f.name}') for f in d.iterdir()]
    def download(s, repo, path, repo_type=None, local_dir=None):
        src = s.root / path.replace(path.split('/')[1], 'T'); d = pathlib.Path(local_dir) / path; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, d); return str(d)


def fetch(job, work):
    import huggingface_hub
    h = HubDir(job)
    with Patched((huggingface_hub, 'hf_hub_download', h.download)): return C.fetch_job(h, 'T', 0, work, [job.chunks])


# ---------- 1: the per-video budget ----------
def _video(tmp, cap_line=''):
    v = tmp / 'content' / NAME; v.mkdir(parents=True); (v / 'status.md').write_text(cap_line); return v


NAME = '2026-12-01-budget-fixture'
CAP_LINE = '- [x] **Albert** approves spend above $5 on this video, up to $8.50 for the rebuild **Albert (20 Dec 2026):** "yes you can spend more"\n'


@contextlib.contextmanager
def _logged(vs, root=None):
    import spend_guard, paidjob, approve
    with Patched((approve, 'ROOT', root or approve.ROOT), (spend_guard, 'logged', lambda video, today: (vs, 0.0, 7.5, 40.0)), (paidjob, 'records', lambda: []),
                 (approve, 'ledger_rows', lambda *a: [dict(date='20 Dec 2026', video='2026-12-01-budget-fixture', box='Albert approves spend above $5 on this video, up to $8.50 for', words='yes you can spend more', yn='yes', source='chat')])):
        yield


def test_1_the_video_budget_refuses_a_run_that_would_pass_it():
    v = _video(pathlib.Path(tempfile.mkdtemp()))
    with _logged(7.45): ok, lines = C.guard(0.05, 0.2, 2, video=v)
    assert not ok and 'video' in ' '.join(lines) and '$7.50' in ' '.join(lines), lines
    with _logged(7.0): ok, lines = C.guard(0.05, 0.2, 2, video=v)
    assert ok, lines
    with _logged(7.45): ok, lines = C.guard(0.05, 0.2, 2, tooling=True, video=v)
    assert 'video budget' not in ' '.join(lines), 'tooling rows are never charged to a video'


def test_1_the_recorded_higher_figure_on_status_md_counts_only_when_ticked_and_in_the_ledger():
    d = pathlib.Path(tempfile.mkdtemp())
    with _logged(8.0, d / 'a'): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / 'a', CAP_LINE))
    assert ok, lines
    with _logged(8.4, d / 'b'): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / 'b', CAP_LINE))
    assert not ok and '$8.50' in ' '.join(lines), lines
    for n, text in (('c', CAP_LINE.replace('[x]', '[ ]')), ('e', CAP_LINE.replace('(20 Dec 2026)', '(20 Dec 2026, no)')), ('f', CAP_LINE.replace('$8.50', '$80'))):
        with _logged(8.0, d / n): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / n, text))
        assert not ok, (n, lines)


def test_1_an_approval_line_with_another_date_or_older_than_the_video_or_failing_the_ledger_check_does_not_count():
    """review 1 C4: the dated line must be the ledger row's, not older than the video, and hold under approve.row_problem"""
    import approve
    d = pathlib.Path(tempfile.mkdtemp())
    with _logged(8.0, d / 'a'): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / 'a', CAP_LINE.replace('20 Dec 2026', '1 Jan 2026')))
    assert not ok, ('a date that is not the row\'s', lines)
    old = CAP_LINE.replace('20 Dec 2026', '30 Nov 2026')
    row = dict(date='30 Nov 2026', video=NAME, box='Albert approves spend above $5 on this video, up to $8.50 for', words='yes you can spend more', yn='yes', source='chat')
    with _logged(8.0, d / 'b'), Patched((approve, 'ledger_rows', lambda *a: [row])): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / 'b', old))
    assert not ok, ('dated before the video', lines)
    with _logged(8.0, d / 'c'), Patched((approve, 'row_problem', lambda r: 'not backed')): ok, lines = C.guard(0.05, 0.2, 2, video=_video(d / 'c', CAP_LINE))
    assert not ok, ('row_problem', lines)


def test_1_a_start_over_the_video_budget_uploads_and_launches_nothing_and_rows_name_the_video():
    w, v = T.make_page(); api = FakeApi('RUNNING')
    with _logged(7.5), contextlib.redirect_stdout(io.StringIO()) as out: rc = C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api)
    assert rc == 2 and not api.launched and not api.uploads and C.load_run(w) is None, (rc, out.getvalue())
    ROWS.clear()
    with _logged(0.0), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api) == 3
    assert ROWS and all(v.name in r['what'] for r in ROWS), ('engine.video_spend counts a row that names the video folder', ROWS)


# ---------- 2: the encoder is checked before filming ----------
def test_2_another_ffmpeg_or_x264_stops_the_job_before_any_filming():
    for env in (dict(FAKE_FFMPEG=FFTOKEN + '.1'), dict(FAKE_X264='165 r3200'), dict(FAKE_PLAYWRIGHT='1.63.0')):
        j = Job([chunk(0), chunk(1)]); rc = j.run(**env)
        assert rc != 0 and not j.log('film-start') and 'stop.json' in j.hub(), (env, rc, j.hub(), j.out[-600:])
        w = pathlib.Path(tempfile.mkdtemp()); ok, probs, bad = fetch(j, w)
        assert ok == 0 and set(bad) == {'k0', 'k1'} and 'render_env.json pins' in ' '.join(probs), (probs, bad)


def test_2_the_apt_package_is_pinned_to_the_pinned_version():
    j = Job([chunk(0)]); assert j.run() == 0, j.out[-800:]
    cmd = j.log('apt')[0]['cmd']; assert f'ffmpeg=7:{FFTOKEN}' in cmd and 'Pin: version 7:' + FFTOKEN in C.apt_preferences(), cmd


def test_2_a_passing_mirror_fault_is_retried_and_apt_has_its_own_failure_reason():
    """review 1 C3"""
    j = Job([chunk(0)]); rc = j.run(FAKE_APT_FAILS=2); assert rc == 0 and len(j.log('apt')) == 3, (rc, len(j.log('apt')), j.out[-600:])
    j = Job([chunk(0)]); rc = j.run(FAKE_APT_FAILS=99); assert rc != 0 and len(j.log('apt')) == 3 and not j.log('film-start'), (rc, len(j.log('apt')), j.out[-600:])
    w = pathlib.Path(tempfile.mkdtemp()); ok, probs, bad = fetch(j, w)
    assert ok == 0 and bad == ['k0'] and 'apt could not install' in probs[0] and 'render_env.json pins' not in probs[0], probs
    for stage in ('ERROR', 'COMPLETED'):      # the reason written to cloud_failures.json
        w, v = T.make_page(); api = FakeApi(stage)
        with _logged(0.0), contextlib.redirect_stdout(io.StringIO()):
            C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
            keys = [c['key'] for c in C.load_run(w)['jobs'][0]['chunks']]
            with Patched((C, 'fetch_job', lambda *a: (0, [f'job 0 stopped before filming: {C.APT_FAILED} ffmpeg 7:x'], keys))): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
        assert set(sum(json.loads(C.failures_file(w).read_text()).values(), [])) == {'apt'}, (stage, C.failures_file(w).read_text())


def test_2_a_stop_left_by_the_first_attempt_does_not_name_the_second():
    """review 1 C13: attempt 1 stopped before filming, attempt 2 passed its checks and uploaded no chunk"""
    j = Job([chunk(0)]); j.run(FAKE_APT_FAILS=99); j.run(FAIL_AT=0); assert {'stop.json', 'env.json'} <= set(j.hub()), j.hub()
    ok, probs, bad = fetch(j, pathlib.Path(tempfile.mkdtemp())); assert probs == ['job 0 uploaded no chunk'], probs


def test_9_a_chunk_with_the_right_frame_count_that_does_not_decode_is_not_cached():
    """review 1 C10"""
    cs = [chunk(0, 12), chunk(1, 12)]; j = Job(cs); assert j.run() == 0, j.out[-500:]
    f = j.d / 'hub/cloud/T/out_0/k1.mp4'; b = bytearray(f.read_bytes()); i = b.index(b'mdat'); a = i + 4; z = i - 4 + int.from_bytes(b[i - 4:i], 'big'); b[a:z] = bytes(z - a); f.write_bytes(b)
    assert chunks.nframes(f) == 12, 'the fixture must keep its packet count'
    w = pathlib.Path(tempfile.mkdtemp()); ok, probs, bad = fetch(j, w)
    assert ok == 1 and bad == ['k1'] and 'does not decode' in probs[0] and not (w / 'chunks/k1.mp4').exists(), (ok, probs, bad)
    import media_safe
    assert media_safe.stamped(w / 'chunks/k0.mp4'), 'a decoded chunk is stamped, so the join does not decode it a second time'


# ---------- 3: incremental upload, retries, partial fetch ----------
def test_3_a_late_crash_loses_only_the_unfinished_chunk():
    cs = [chunk(0, 12), chunk(1, 9), chunk(2, 6)]; j = Job(cs, workers=1); rc = j.run(FAIL_AT=200)      # longest first: chunk 2 is last
    assert rc != 0 and {'k0.mp4', 'k1.mp4', 'env.json'} <= set(j.hub()) and 'k2.mp4' not in j.hub(), (rc, j.hub(), j.out[-800:])
    w = pathlib.Path(tempfile.mkdtemp()); ok, probs, bad = fetch(j, w)
    assert ok == 2 and bad == ['k2'] and sorted(p.name for p in (w / 'chunks').glob('*.mp4')) == ['k0.mp4', 'k1.mp4'], (ok, probs, bad)
    assert not list((w / '_cloud').rglob('*.mp4')), 'no downloaded copy is left behind'
    # the hub's second attempt films only what is not there
    before = len(j.log('film-start')); assert j.run() == 0 and [r['a'] for r in j.log('film-start')[before:]] == [200], j.log('film-start')


def test_3_chunks_are_uploaded_as_they_finish_and_a_failed_commit_is_retried():
    j = Job([chunk(0), chunk(1), chunk(2)], workers=1); rc = j.run(FAKE_FAILS=2, FAKE_SECONDS=0.5, YS_COMMIT_GAP=0)
    assert rc == 0 and len(j.log('commit-failed')) == 2 and {'k0.mp4', 'k1.mp4', 'k2.mp4', 'result.json'} <= set(j.hub()), (rc, j.hub(), j.out[-800:])
    ev = [r['ev'] if r['ev'] != 'commit' else 'commit:' + ','.join(r['files']) for r in j.log() if r['ev'] in ('commit', 'film-start')]
    first = next(i for i, e in enumerate(ev) if e.startswith('commit') and 'k0.mp4' in e); assert first < len(ev) - 1 - ev[::-1].index('film-start'), ('the first chunk is on the hub before the last one starts', ev)


def test_3_an_errored_job_keeps_its_uploaded_chunks_and_notes_only_the_others():
    w, v = T.make_page(); api = FakeApi('ERROR')
    with _logged(0.0), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', wait=False, api=api)
    cs = C.load_run(w)['jobs'][0]['chunks']; keys = [c['key'] for c in cs]
    def partial(_api, tag, k, work, jobs):
        (pathlib.Path(work) / 'chunks').mkdir(exist_ok=True); (pathlib.Path(work) / 'chunks' / f'{keys[0]}.mp4').write_bytes(b'x'); return 1, [], keys[1:]
    with Patched((C, 'fetch_job', partial)), contextlib.redirect_stdout(io.StringIO()): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    r = C.load_run(w); st = r['jobs'][0]['chunk_status']
    assert rc == 1 and st[keys[0]] == 'ok' and all(st[k] == 'failed' for k in keys[1:]), (rc, st)
    assert sorted(json.loads(C.failures_file(w).read_text())) == sorted(keys[1:]), 'the chunk that arrived is not a failure'


# ---------- 4 and 5: workers from the real allowance, several chunks at once ----------
def test_4_workers_come_from_the_cgroup_allowance_not_the_host_cpus():
    j = Job([chunk(i) for i in range(4)], workers=4, vcpus=8); assert j.run(cpu_max='200000 100000', FAKE_SECONDS=0.8) == 0, j.out[-800:]
    assert j.overlap() == 2, j.log()
    env = json.loads((j.d / 'hub/cloud/T/out_0/env.json').read_text()); assert env['cpus'] == 2 and env['workers'] == 2, env
    j = Job([chunk(i) for i in range(4)], workers=4, vcpus=3); assert j.run(cpu_max='max 100000', FAKE_SECONDS=0.8) == 0 and j.overlap() == 3, ('no quota: the flavour vCPU', j.log())


def test_5_the_estimate_uses_the_measured_rate_for_6_at_once():
    """review 1 C7"""
    assert C.fps_of(6) == 16.1 and C.fps_of(5) == 19.3 and C.fps_of(4) == 19.3, (C.fps_of(4), C.fps_of(6))


def test_5_n_chunks_are_filmed_at_once_and_engine_json_sets_n():
    j = Job([chunk(i) for i in range(6)], workers=3); assert j.run(FAKE_SECONDS=0.8) == 0 and j.overlap() == 3, (j.overlap(), j.out[-500:])
    w, v = T.make_page(6); api = FakeApi('RUNNING')
    with _logged(0.0), Patched((C, 'settings', lambda: dict(cloud_workers_per_job=2, run_limit_usd=3, month_budget_usd=40))), contextlib.redirect_stdout(io.StringIO()):
        C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api)
    spec = json.loads(next(b for p, b in api.uploads if p.endswith('jobspec.json')))
    assert spec['workers'] == 2 and spec['vcpus'] == 8 and spec['pins']['apt'] == '7:' + FFTOKEN and spec['pins']['x264'] == PINS['x264'], spec
    assert isinstance(json.loads((ROOT / 'ops/engine.json').read_text()).get('cloud_workers_per_job'), int)


# ---------- 6 and 7: the same bytes on any CPU, and a parity check that looks at the whole chunk ----------
FAKE_ASYNC_PW = r'''
import contextlib, subprocess
JPG = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=192x108', '-frames:v', '1', '-f', 'mjpeg', '-'], capture_output=True, check=True).stdout
class _Page:
    async def goto(s, *a): pass
    async def evaluate(s, js): return 1.0 if js == 'TOTAL' else None
    async def wait_for_timeout(s, ms): pass
    async def screenshot(s, **k): return JPG
class _Browser:
    async def new_page(s, **k): return _Page()
    async def close(s): pass
@contextlib.asynccontextmanager
async def async_playwright():
    class P:
        class chromium:
            @staticmethod
            async def launch(**k):
                import json, os, pathlib
                pathlib.Path(os.environ.get('LAUNCH_LOG', os.devnull)).write_text(json.dumps(k.get('args', [])))
                return _Browser()
    yield P
'''


def test_6_a_filmed_chunk_is_encoded_without_mb_tree_which_differs_between_intel_and_amd():
    """22 Dec 2026: the same 181 JPEGs encoded on Intel and on AMD EPYC gave different frames from frame 137 on; with mbtree=0 the two files were byte-identical. x264 writes its settings into the file."""
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'playwright').mkdir(); (d / 'playwright/__init__.py').write_text(''); (d / 'playwright/async_api.py').write_text(FAKE_ASYNC_PW); (d / 'page.html').write_text('x')
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/shoot.py'), str(d / 'page.html'), str(d / 'o.mp4'), '--range', '0', '12'], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(d)), timeout=120)
    assert r.returncode == 0, r.stderr[-400:]
    opts = (d / 'o.mp4').read_bytes(); opts = opts[opts.index(b'x264 - core'):][:1500].decode('latin1')
    assert ' mbtree=0 ' in opts and ' crf=19.0 ' in opts and ' threads=2 ' in opts, opts      # crf 19 without mb-tree: not below the old crf 20 with it (PSNR 40.83 against 40.64 dB on SpaceX chunk 10)


def test_8_the_filming_browser_draws_text_without_lcd_smoothing_which_differed_between_the_machines():
    """22 Dec 2026: with --disable-lcd-text the 9 frames of SpaceX chunk 12 that differed between Intel (here) and AMD (the job) became identical; 13 other flag sets did not. shoot.py is the one film script of both sides."""
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'playwright').mkdir(); (d / 'playwright/__init__.py').write_text(''); (d / 'playwright/async_api.py').write_text(FAKE_ASYNC_PW); (d / 'page.html').write_text('x')
    for n, extra in enumerate((['--range', '0', '3'], ['--stills', '0.1'])):
        log = d / f'launch{n}.json'
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/shoot.py'), str(d / 'page.html'), str(d / f'o{n}.mp4'), *extra], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(d), LAUNCH_LOG=str(log)), timeout=120)
        assert r.returncode == 0 and '--disable-lcd-text' in json.loads(log.read_text()), (r.stderr[-300:], log.read_text() if log.exists() else None)


def test_7_parity_compares_the_whole_paragraph_by_default():
    """the old default (the first 30 frames) passed while frames 137-180 of the same paragraph differed"""
    w, v = T.make_page(3); seen = []; long = dict(i=1, key='p1', a=30, z=211, n=181)
    def run(video, work, n, paras, flavor, **k): seen.extend(k['keep']); return 2
    with Patched((C, 'run', run), (C.subprocess, 'run', lambda *a, **k: types.SimpleNamespace(returncode=0, stdout='', stderr='')), (chunks, 'render_python', lambda: sys.executable), (chunks, 'chunk_plan', lambda page: [long, long])):
        C.parity(v, w, para=1)
        C.parity(v, w, para=1, frames=10)
    assert [(c['a'], c['z'], c['n']) for c in seen] == [(30, 211, 181), (30, 40, 10)], seen


if __name__ == '__main__':
    fails = []; tests = sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f))
    for n, f in tests:
        try: f()
        except AssertionError as e: fails.append(f'{n}: {str(e)[:300]}')
        except BaseException as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:300]}')
    print('\n'.join(fails) if fails else f'cloud harden: all good ({len(tests)} tests)'); sys.exit(1 if fails else 0)
