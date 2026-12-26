"""cloud_tail.py (stage 4, 23 Dec 2026): the tail of a cloud render on one job. A fake hub is a folder; the 'job' is the real cloud_tail.job run in a child process, so the join, the encodes, the
checks and the exit code are the real ones, on a tiny fixture. Verdict parity with the local tail, money (one launch, adopt, $0 again, refusals), missing-only uploads, no local fallback.
Run: python3 tests/test_cloud_tail.py"""
import contextlib, hashlib, importlib.util, io, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time, types
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T      # the temp folders, the pinned-encoder stub and the private heavy lock
C, Patched, ROOT, chunks = T.C, T.Patched, T.ROOT, T.chunks
import cloud_tail as CT, paidjob, media_safe, render_tail, voice_check

FAKEHUB = r'''
import hashlib, json, pathlib, shutil, sys, types
class Hub:
    def __init__(self, root): self.root = pathlib.Path(root); self.uploaded = []
    def create_repo(self, *a, **k): pass
    def _put(self, src, path):
        d = self.root / path; d.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(src, bytes): d.write_bytes(src)
        else: shutil.copy(src, d)
        self.uploaded.append(path)
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k):
        with open(self.root.parent / (self.root.name + '.commits'), 'a') as f: f.write(path_in_repo.rsplit('/', 1)[1] + '\n')
        self._put(path_or_fileobj, path_in_repo)
    def create_commit(self, *, operations, **k):
        with open(self.root.parent / (self.root.name + '.commits'), 'a') as f: f.write(' '.join(o.path_in_repo.rsplit('/', 1)[1] for o in operations) + '\n')
        for o in operations: self._put(o.path_or_fileobj, o.path_in_repo)
    def list_repo_tree(self, repo, path_in_repo=None, repo_type=None, recursive=False):
        d = self.root / (path_in_repo or ''); self.listed = getattr(self, 'listed', []) + [path_in_repo]
        return [self._file(f) for f in sorted(d.rglob('*')) if f.is_file()] if d.is_dir() else []
    def _file(self, f): return types.SimpleNamespace(path=str(f.relative_to(self.root)), lfs=types.SimpleNamespace(sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    def get_paths_info(self, repo, paths, repo_type=None): return [self._file(self.root / p) for p in paths if (self.root / p).is_file()]
    def hf_hub_download(self, repo, path, repo_type=None, local_dir=None):
        d = pathlib.Path(local_dir) / path; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(self.root / path, d); return str(d)
'''
exec(FAKEHUB)
JOB = FAKEHUB + r'''
import os, huggingface_hub
huggingface_hub.HfApi = lambda: Hub(sys.argv[1])
sys.path.insert(0, sys.argv[3]); import cloud_tail
if os.environ.get('FAKE_429'):      # every commit of the job is refused once for the hub's limit
    cloud_tail.LIMIT_WAIT_S = 0
    real_commit, refused = Hub.create_commit, []
    def create_commit(self, **k):
        if k['commit_message'] not in refused or os.environ['FAKE_429'] == 'for good':
            refused.append(k['commit_message'])
            if len(refused) > 40: print('FAKE HUB: the job is still asking after 40 refusals', flush=True); os._exit(7)      # a job with no end to its waits must not hang the test
            raise RuntimeError('429 Too Many Requests')
        return real_commit(self, **k)
    Hub.create_commit = create_commit
    if os.environ['FAKE_429'] == 'for good':      # the ordinary retries after the budget sleep for real: shortened
        import time
        real_nap = time.sleep; time.sleep = lambda s: real_nap(min(s, 0.05))
if os.environ.get('FAKE_BOOM'):      # a step dies after the checks, before the first version is on the dataset
    sys.path.insert(0, os.path.join(sys.argv[3], '..', 'qa')); import pace_probe
    def boom(*a): raise RuntimeError('boom at the pace')
    pace_probe.finished_pace = boom
if os.environ.get('FAKE_FIRST_FAIL'):      # the commit of the first version fails every try of one retry
    import time
    real_sleep = time.sleep; time.sleep = lambda s: real_sleep(min(s, 0.05))
    real_commit2, left = Hub.create_commit, [6]
    def create_commit(self, **k):
        if 'first.json' in k['commit_message'] and left[0]: left[0] -= 1; raise OSError('the hub is away')
        return real_commit2(self, **k)
    Hub.create_commit = create_commit
if os.environ.get('FAKE_429_DL'):      # every input download is refused once for the hub's download limit
    real_dl, hit = Hub.hf_hub_download, []
    def hf_hub_download(self, repo, path, **k):
        if path not in hit: hit.append(path); raise RuntimeError('429 Too Many Requests')
        return real_dl(self, repo, path, **k)
    Hub.hf_hub_download = hf_hub_download
if os.environ.get('FAKE_PACE'):      # the pace verdict alone decides
    sys.path.insert(0, os.path.join(sys.argv[3], '..', 'qa')); import pace_probe
    pace_probe.finished_pace = lambda *a: (os.environ['FAKE_PACE'] == 'fail', 'PACE: ' + os.environ['FAKE_PACE'])
if os.environ.get('FAKE_429_TREE'):      # the job's one listing of its output folder is refused once
    real_tree, once = Hub.list_repo_tree, []
    def list_repo_tree(self, *a, **k):
        if not once: once.append(1); raise RuntimeError('429 Too Many Requests')
        return real_tree(self, *a, **k)
    Hub.list_repo_tree = list_repo_tree
cloud_tail.job(sys.argv[2])
'''


class Api(Hub):
    """the launcher's side: run_job runs the real job code at once, on a folder of its own"""
    def __init__(self, root, stage='COMPLETED', fail=False): super().__init__(root); self.launched = []; self.stage = stage; self.fail = fail; self.log = ''
    def list_jobs_hardware(self): return []
    def run_job(self, **k):
        key = k['env']['KEY']; self.launched.append(k); j = T.Job(f'tail{len(self.launched):012d}', self.stage); j.labels = k['labels']; self._jobs = getattr(self, '_jobs', []) + [j]
        if not self.fail: self.run_job_body(key)
        return j
    def run_job_body(self, key):
        w = pathlib.Path(tempfile.mkdtemp()); shutil.copy(self.root / f'tail/{key}/spec.json', w / 'spec.json')
        env = dict(os.environ, REPO=C.REPO, YS_HEAVY_LOCK=str(w / 'heavy.lock'), YS_TAIL_BEAT='0.05', RUN=self.launched[-1]['env'].get('RUN', '')); env.pop('YS_HEAVY_HELD', None)
        with open(w / 'tail.log', 'w') as out:      # as run_tail.py does: the job's output is in tail.log while it runs
            r = subprocess.run([sys.executable, '-u', '-c', JOB, str(self.root), str(w), str(ROOT / 'pipeline/render')], stdout=out, stderr=subprocess.STDOUT, env=env)
        self.log = (w / 'tail.log').read_text()
        assert r.returncode == 0, self.log[-3000:]
        (self.root / f'tail/{key}/tail.log').write_text(self.log); shutil.copy(w / 'result.json', self.root / f'tail/{key}/result.json')
    def list_jobs(self, labels=None, **k): return [j for j in getattr(self, '_jobs', []) if all(j.labels.get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id): return T.Job(job_id, self.stage)
    def fetch_job_logs(self, **k): return ['boom in the job']


def film(path, frames, colour):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'testsrc2=s=320x180:r=30,hue=h={colour}', '-frames:v', str(frames), '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', str(path)], check=True)


def tone(path, seconds):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'sine=f=330:r=48000:d={seconds}', '-af', 'volume=0.5', '-c:a', 'pcm_s16le', str(path)], check=True)


def fixture():
    """-> (video, work, hook wav, body wav): a built page of 3 one-second paragraphs, their chunks, a 2 s hook film, narration, and hook holds"""
    w, v = T.make_page(3)
    (v / 'visuals').mkdir(); (v / 'voice').mkdir()
    (v / 'visuals/hook_page.py').write_text('NUMBER_HOLDS = [(0.0, 0.5, "a figure held too short")]\n')
    (v / 'voice/sentences.json').write_text(json.dumps([dict(t0=0, dur=3.0)]))
    (w / 'chunks').mkdir()
    for n, c in enumerate(chunks.chunk_plan(w / 'page.html')):
        f = w / 'chunks' / f"{c['key']}.mp4"; film(f, c['n'], 40 * n); media_safe.stamp(f)
    film(w / 'hook_v.mp4', 60, 200); tone(v / 'voice/hook.wav', 2); tone(v / 'voice/body.wav', 3)
    (v / 'media.json').write_text(json.dumps(dict(repo_id=C.REPO, folder='videos/2026-12-21-fixture/', files={})))
    return v, w, v / 'voice/hook.wav', v / 'voice/body.wav'


class World:
    """the fake hub, private run records and ledger, no real money rules and no code check: one test's world"""
    def __init__(self, **api):
        self.d = pathlib.Path(tempfile.mkdtemp()); (self.d / 'state').mkdir(); (self.d / 'hub').mkdir(); self.api = Api(self.d / 'hub', **api); self.ledger = self.d / 'costs.csv'
    def __enter__(self):
        self.p = Patched((paidjob, 'state_dir', lambda: self.d / 'state'), (paidjob, 'ledger', lambda rec: self.ledger), (C, 'guard', lambda *a, **k: (True, ['ok'])), (CT, '_clean_code', lambda c: None), (C, '_hf_download', self.api.hf_hub_download),
                         (CT, '_sleep', lambda s: None), (CT, 'origin_url', lambda: 'https://example.invalid/r.git'))
        self.p.__enter__(); self.old = os.environ.pop('YS_PAID_JOBS', None); C._CALLS.clear(); return self
    def __exit__(self, *a):
        self.p.__exit__()
        if self.old is not None: os.environ['YS_PAID_JOBS'] = self.old
    def rows(self, kind): return [l for l in (self.ledger.read_text() if self.ledger.exists() else '').splitlines() if f' {kind} (' in l]
    def run(self, v, w, h, b):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): res = CT.run(v, w, h, b, 'HEAD', api=self.api)
        return res, out.getvalue()


def verdict_lines(text):
    """the check lines of a tail's output: everything final_check, the holds and the pace print"""
    keep = ('NUMBER HOLDS', 'PACE', 'visible changes', 'longest stretch', 'SLOW', 'minute ', '| ', '**', ' s, ', 'dBTP', '  a figure')
    out = [l for l in text.splitlines() if any(k in l for k in keep) and not l.startswith(('TAIL', '>', 'cloud tail', 'FIRST VERSION'))]
    return list(dict.fromkeys(out))      # the client prints the check lines with the first version and again with the whole job log


def test_the_cloud_tail_gives_the_local_tail_s_verdict_frames_and_bytes():
    v, w, h, b = fixture()
    local = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(w, local, dirs_exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        chunks.join(local, chunks.chunk_plan(local / 'page.html'))
    (local / 'parts.txt').write_text(f"file '{local}/hook_v.mp4'\nfile '{local}/body_v.mp4'\n")
    code = 'import sys,pathlib; sys.path.insert(0, sys.argv[1]); import render_tail; sys.exit(render_tail.finish(*[pathlib.Path(a) for a in sys.argv[2:]]))'
    r = subprocess.run([sys.executable, '-u', '-c', code, str(ROOT / 'pipeline/render/engine'), str(v), str(local), str(h), str(b)], capture_output=True, text=True)
    with World() as W:
        res, out = W.run(v, w, h, b)
        assert res['rc'] == r.returncode == 1, (res['rc'], r.returncode, r.stdout[-800:], r.stderr[-800:])      # the short hold fails in both places
        assert verdict_lines(out) == verdict_lines(r.stdout) and any('NUMBER HOLDS' in l for l in verdict_lines(out)) and any('longest stretch' in l for l in verdict_lines(out)), (verdict_lines(out), verdict_lines(r.stdout))
        for n in CT.FILMS:
            assert res['outputs'][n]['frames'] == media_safe.nframes(local / n) == 150, (n, res['outputs'][n])
        # the master is a copy of the chunk bytes plus one AAC track: the same bytes. The two x264 copies are not promised byte for byte (seen 23 Dec 2026: the upload copy of one input differed between two runs on one machine)
        assert res['outputs']['master-1080p.mp4']['sha256'] == CT.sha256(local / 'master-1080p.mp4')
        assert CT.sha256(w / 'upload-1080p.mp4') == res['outputs']['upload-1080p.mp4']['sha256'] and (w / 'phone-720p.mp4').exists() and (w / 'final_check.md').read_text() == (local / 'final_check.md').read_text()
        assert not (w / 'master-1080p.mp4').exists() and not (w / 'all_v.mp4').exists() and not (w / 'body_v.mp4').exists(), 'nothing is joined or muxed here'
        assert media_safe.stamped(w / 'upload-1080p.mp4') and (W.d / 'hub' / f"tail/{res['key']}/master-1080p.mp4").exists()
        assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1, W.ledger.read_text()
        # the same inputs again: fetched from the hub, nothing launched, nothing paid, nothing uploaded
        (w / 'upload-1080p.mp4').unlink(); before = list(W.api.uploaded)
        res2, _ = W.run(v, w, h, b)
        assert res2['key'] == res['key'] and res2['rc'] == 1 and (w / 'upload-1080p.mp4').exists() and len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1 and W.api.uploaded == before


def test_only_the_inputs_the_hub_does_not_hold_are_uploaded_and_listed():
    v, w, h, b = fixture()
    with World(fail=True, stage='ERROR') as W:
        there = sorted((w / 'chunks').glob('*.mp4'))[0]
        d = W.d / 'hub/cloud/x-film/out_0'; d.mkdir(parents=True); shutil.copy(there, d / there.name)      # a film job left this one there
        (w / 'cloud_run.json').write_text(json.dumps(dict(tag='x-film')))
        other = W.d / 'hub/cloud/old-film/out_0'; other.mkdir(parents=True); shutil.copy(there, other / there.name)      # another run's folder: never looked at
        try: W.run(v, w, h, b)
        except CT.TailFailed as e: msg = str(e)
        cas = [p for p in W.api.uploaded if p.startswith('cas/')]
        assert [x for x in W.api.listed if x.split('/')[0] in ('cloud', 'cas')] == ['cloud/x-film'], W.api.listed      # H7: not all of cloud/ and cas/
        assert len(cas) == 2 + 1 + 2 and not any(CT.sha256(there) in p for p in cas), cas      # two chunks, the hook film, two narrations
        key = W.api.launched[0]['env']['KEY']; spec = json.loads((W.d / f'hub/tail/{key}/spec.json').read_text())
        assert [c['path'] for c in spec['chunks'] if c['sha'] == CT.sha256(there)] == [f'cloud/x-film/out_0/{there.name}']
        assert all(x['path'].endswith('.flac') for x in spec['voice']) and [x['wav_sha'] for x in spec['voice']] == [CT.sha256(h), CT.sha256(b)]
        assert 'ended ERROR without a result' in msg and 'boom in the job' in msg and len(W.rows('ACTUAL')) == 1 and not (w / 'upload-1080p.mp4').exists(), msg


def test_a_failed_tail_stops_the_render_with_the_cloud_retry_command_and_encodes_nothing_here():
    v, w, h, b = fixture()
    with World(fail=True, stage='ERROR') as W:
        with Patched((CT, 'run', lambda *a, **k: (_ for _ in ()).throw(CT.TailFailed('job x ended ERROR')))):
            try: CT.render_step(v, w, h, b, 'HEAD', 'CLOUD-RETRY'); msg = ''
            except SystemExit as e: msg = str(e)
        assert 'retry in the cloud: CLOUD-RETRY' in msg and '--path local' not in msg, msg


def test_a_twice_failed_tail_names_the_switch_render_video_reads():
    """cloudtail_review1 T1: paidjob's refusal says 'add --again', but render_video.py has no --again flag; the render's message names YS_TAIL_AGAIN=1"""
    v, w, h, b = fixture()
    with World() as W:
        def refused(*a, **k): raise paidjob.Stop("REFUSED: this job has failed twice (ERROR, ERROR; jobs a, b): read the job log, fix the cause; to pay for it again on purpose add --again. Nothing was launched.")
        with Patched((paidjob, 'start', refused)):
            try: W.run(v, w, h, b); msg = ''
            except SystemExit as e: msg = str(e)
        assert 'YS_TAIL_AGAIN=1' in msg and 'add --again' not in msg, msg
        assert not W.api.launched


def test_a_run_killed_after_the_launch_is_adopted_not_launched_again():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        def killed(api, rec, limit, watch=None): raise KeyboardInterrupt
        with Patched((CT, 'wait', killed)):
            try: W.run(v, w, h, b)
            except KeyboardInterrupt: pass
        assert len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 0
        W.api.stage = 'COMPLETED'; W.api.run_job_body(W.api.launched[0]['env']['KEY'])      # the job finishes on its own
        res, _ = W.run(v, w, h, b)
        assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1 and res['rc'] == 1
        assert all(r['state'] == 'closed' for r in paidjob.records('tail'))


def test_a_second_job_does_not_make_again_what_the_first_uploaded():
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b)
        (W.d / f"hub/tail/{res['key']}/result.json").unlink(); (W.d / f"hub/tail/{res['key']}/phone-720p.mp4").unlink()      # cut off after the upload copy
        with Patched((os, 'environ', dict(os.environ, YS_TAIL_AGAIN='1'))): res2, out = W.run(v, w, h, b)      # the result was taken off the hub: a second job only on purpose
        assert len(W.api.launched) == 2 and 'kept master-1080p.mp4' in out and 'kept upload-1080p.mp4' in out and 'kept phone-720p.mp4' not in out, out[-1500:]
        assert res2['outputs']['upload-1080p.mp4'] == res['outputs']['upload-1080p.mp4'] and res2['rc'] == res['rc']


def test_a_check_that_did_not_run_or_left_no_report_keeps_its_exit_code_and_is_run_again():
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.run_job_body
        def odd(key):
            """the job's result, as when final_check could not be run: exit 3 and no report"""
            real(key); f = W.api.root / f'tail/{key}/result.json'; r = json.loads(f.read_text()); r['rc'] = 3
            for n in ('final_check.json', 'final_check.md'): r['outputs'].pop(n); (W.api.root / f'tail/{key}/{n}').unlink()
            f.write_text(json.dumps(r))
        W.api.run_job_body = odd
        res, _ = W.run(v, w, h, b)
        assert res['rc'] == 3 and (w / 'upload-1080p.mp4').exists() and not (w / 'final_check.json').exists(), res
        W.api.run_job_body = real
        res2, _ = W.run(v, w, h, b)
        assert len(W.api.launched) == 2 and res2['rc'] == 1 and (w / 'final_check.json').exists(), (len(W.api.launched), res2['rc'])


def test_the_first_version_is_ready_before_the_upload_copy_exists():
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.run_job_body; later = W.d / 'later'; later.mkdir(); seen = {}

        def half(key):
            """the job has got as far as first.json: what comes after it is not on the hub yet"""
            real(key)
            for n in ('upload-1080p.mp4', 'result.json'): shutil.move(str(W.d / f'hub/tail/{key}/{n}'), str(later / n))
            seen['key'] = key
        W.api.run_job_body = half
        (w / 'upload-1080p.mp4').write_bytes(b'the upload copy of an earlier render')
        out = io.StringIO()

        def nap(s):
            if 'first' not in seen:
                seen['first'] = out.getvalue(); seen['phone'] = (w / 'phone-720p.mp4').exists(); seen['upload'] = (w / 'upload-1080p.mp4').exists()
                seen['rec'] = json.loads((w / 'phone-720p.mp4.inputs.json').read_text()); seen['tail'] = json.loads((w / 'cloud_tail.json').read_text())
            seen['naps'] = seen.get('naps', 0) + 1
            if seen['naps'] == 4:
                for n in ('upload-1080p.mp4', 'result.json'): shutil.move(str(later / n), str(W.d / f"hub/tail/{seen['key']}/{n}"))
                W.api.stage = 'COMPLETED'
        with Patched((CT, '_sleep', nap)), contextlib.redirect_stdout(out): res = CT.run(v, w, h, b, 'HEAD', api=W.api)
        first = seen['first']
        assert 'FIRST VERSION READY at ' in first and ' ET ' in first and 'a check FAILED (above): do not send' in first and 'NUMBER HOLDS' in first and 'longest stretch' in first, first[-1500:]
        assert seen['phone'] and not seen['upload'], 'the phone copy is here and no upload copy of another render stays beside it'
        assert seen['rec']['film_sha256'] == res['outputs']['phone-720p.mp4']['sha256'] and 'upload-1080p.mp4' not in seen['tail']['outputs'] and seen['tail']['rc'] == 1
        assert CT.sha256(w / 'upload-1080p.mp4') == res['outputs']['upload-1080p.mp4']['sha256'] and out.getvalue().count('FIRST VERSION READY') == 1
        assert 'job RUNNING: the first version is in the work folder; waiting for the upload copy. Job log: boom' in out.getvalue(), out.getvalue()[:3000]      # a status line a minute (naps of 10, 20, 30, 30 s)
        names = [n for n, _ in res['steps']]
        assert names == ['inputs and join', 'master-1080p.mp4', 'phone-720p.mp4', 'chapters.json', 'final_check.json', 'final_check.md', 'first version', 'upload-1080p.mp4'], names
        assert 'TAIL: still on ' in W.api.log, W.api.log[-1500:]


def test_a_first_json_of_another_job_is_not_taken_for_this_one():
    """a whole first version of an earlier job is on the hub, files and all: only its run tag says it is not this job's"""
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b)
        hub = W.d / f"hub/tail/{res['key']}"; (hub / 'result.json').unlink()
        doc = json.loads((hub / 'first.json').read_text()); doc['run'] = 'an-earlier-run'; (hub / 'first.json').write_text(json.dumps(doc))
        (w / 'phone-720p.mp4').unlink(); W.api.fail = True; W.api.stage = 'RUNNING'; naps = []

        def nap(s):
            naps.append(s)
            if len(naps) == 2: W.api.stage = 'ERROR'
        out = io.StringIO()
        with Patched((CT, '_sleep', nap), (os, 'environ', dict(os.environ, YS_TAIL_AGAIN='1'))), contextlib.redirect_stdout(out):      # the result was taken off the hub: a second job only on purpose
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed: pass
        assert len(W.api.launched) == 2 and 'FIRST VERSION' not in out.getvalue() and not (w / 'phone-720p.mp4').exists(), out.getvalue()[-1500:]


def test_the_narration_is_on_the_dataset_and_listed_so_a_machine_with_no_run_folder_gets_it():
    """H6 (stage 6, 23 Dec 2026): 'no hook narration on disk or on Hugging Face': the wavs were on one machine only"""
    v, w, h, b = fixture()
    with World() as W:
        before_render = (v / 'media.json').read_bytes()
        _, out = W.run(v, w, h, b)
        assert (v / 'media.json').read_bytes() == before_render, 'a render writes no tracked file'
        assert 'media.json names no sha256 of this narration (hook.wav, body.wav)' in out and 'cloud_tail.py narration' in out, out[-800:]
        CT.publish_narration(W.api, v, [h, b])
        _, out = W.run(v, w, h, b)
        assert 'names no sha256' not in out
        m = json.loads((v / 'media.json').read_text())['files']
        assert m['voice/hook.wav']['sha256'] == CT.sha256(h) and m['voice/body.wav']['size'] == b.stat().st_size, m
        fresh = pathlib.Path(tempfile.mkdtemp()) / v.name; fresh.mkdir(); shutil.copy(v / 'media.json', fresh / 'media.json')
        import huggingface_hub
        def dl(repo, path, repo_type=None, local_dir=None): return W.api.hf_hub_download(repo, path, local_dir=local_dir)
        with Patched((huggingface_hub, 'hf_hub_download', dl)):
            got = [voice_check.pick_narration(fresh, None, part) for part in ('hook', 'body')]
            assert [CT.sha256(x) for x in got] == [CT.sha256(h), CT.sha256(b)]
            (W.d / f'hub/videos/{v.name}/voice/body.wav').write_bytes(b'another narration')
            shutil.rmtree(fresh / 'hf')
            try: voice_check.pick_narration(fresh, None, 'body'); assert False, 'took bytes media.json does not list'
            except SystemExit as e: assert 'sha256' in str(e)
        before = list(W.api.uploaded)
        assert CT.publish_narration(W.api, v, [h]) == [] and W.api.uploaded == before      # there already: nothing is sent again


def test_one_run_makes_few_dataset_commits():
    """the dataset allows 128 commits an hour (24 Dec 2026): the first version is one commit"""
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b)
        got = (W.d / 'hub.commits').read_text().split('\n')[:-1]
        assert 'phone-720p.mp4 chapters.json final_check.json final_check.md first.json' in got, got
        assert got.count('master-1080p.mp4') == 1 and got.count('upload-1080p.mp4') == 1 and len(got) == 5, got      # spec, inputs, master, first version, upload (the fake job writes its log and result without the hub)


def test_a_wait_for_the_heavy_lock_is_said():
    out = io.StringIO()
    with Patched((CT, 'QUIET_S', 0.05)), contextlib.redirect_stdout(out):
        with CT.said('waiting for the heavy lock'): time.sleep(0.4)
    assert out.getvalue().count('still waiting for the heavy lock') >= 3, out.getvalue()


def test_a_commit_the_hub_refuses_for_its_hourly_limit_is_waited_out():
    v, w, h, b = fixture()
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text()
    code = s[s.index('def retry('):s.index('SILENT_S =')] + s[s.index('def put(files):'):s.index("subprocess.run([sys.executable, '-m', 'pip'")]
    calls, naps = [], []

    class Hub429:
        def create_commit(self, **k):
            calls.append(k)
            if len(calls) <= 5: raise RuntimeError('429 Too Many Requests')
    g = dict(api=Hub429(), KEY='k', REPO='r', say=lambda x: None, random=__import__('random'), time=types.SimpleNamespace(sleep=naps.append, time=time.time), print=lambda *a, **k: None)
    exec(code, g); g['put']([(h, 'tail.log')])
    assert len(calls) == 6 and naps.count(240) >= 1, (len(calls), naps)


class Limit(RuntimeError):
    def __init__(self): super().__init__('429 Client Error: Too Many Requests for url: .../commit/main')


def refuse(api, name, times):
    """the hub refuses the first `times` calls of api.<name> whose target is named like a tail spec, or every create_commit"""
    real = getattr(api, name); left = [times]

    def call(*a, **k):
        if (name == 'create_commit' or k.get('path_in_repo', '').endswith('spec.json')) and left[0]: left[0] -= 1; raise Limit()
        return real(*a, **k)
    setattr(api, name, call)


def test_the_client_s_own_commits_wait_for_the_hub_s_limit_and_say_so():
    v, w, h, b = fixture()
    with World() as W:
        refuse(W.api, 'upload_file', 2); refuse(W.api, 'create_commit', 1)
        res, out = W.run(v, w, h, b)
        assert res['rc'] == 1 and len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1
        assert out.count('the job spec waits') == 8 and out.count('the inputs waits') == 4, out[:3000]      # a line a minute, 4 minutes a wait


def test_a_client_commit_that_never_gets_through_launches_nothing_and_the_rerun_launches_once():
    for name in ('upload_file', 'create_commit'):
        v, w, h, b = fixture()
        with World() as W:
            naps = []; refuse(W.api, name, CT.CLIENT_LIMIT_TRIES + 1)
            with Patched((CT, '_sleep', naps.append)):
                try: W.run(v, w, h, b); assert False, f'{name} refused for good and the run went on'
                except Exception as e: assert 'Too Many Requests' in str(e)
            assert naps == [60] * 4 * CT.CLIENT_LIMIT_TRIES and not W.api.launched and not W.ledger.exists(), (len(naps), W.api.launched)
            W.run(v, w, h, b)
            assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1, W.ledger.read_text()


def test_the_job_s_timeout_holds_every_wait_for_the_limit_on_the_shortest_film():
    v, w, h, b = fixture()      # 5 s of film: the 40 minute floor
    with World() as W:
        W.run(v, w, h, b)
        timeout = W.api.launched[0]['timeout']; run_tail_waits = 2
        assert 'for a in range(3):      # two waits' in (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text()
        assert (CT.JOB_LIMIT_TRIES + run_tail_waits) * CT.LIMIT_WAIT_S <= CT.LIMIT_ROOM_S and timeout >= 2400 + CT.LIMIT_ROOM_S, (timeout, CT.LIMIT_ROOM_S)
        assert timeout / 3600 * C.PRICE['cpu-upgrade'] * 60 < 0.10      # worst case in dollars


def test_a_request_id_holding_429_is_not_the_limit():
    assert not CT.limited(RuntimeError('500 Server Error (Request ID: Root=1-6b2c429f)')) and CT.limited(Limit())

    def answered(code, text): e = RuntimeError(text); e.response = types.SimpleNamespace(status_code=code); return e
    assert CT.limited(answered(429, 'slow down')) and not CT.limited(answered(404, 'no file named Too Many Requests'))
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); g = dict(api=None, KEY='k', REPO='r', say=lambda x: None, random=__import__('random'), time=time, print=lambda *a, **k: None, naps=[])
    exec(s[s.index('def retry('):s.index('SILENT_S =')] + s[s.index('def put(files):'):s.index("subprocess.run([sys.executable, '-m', 'pip'")], g)
    g['retry'] = lambda *a, **k: (_ for _ in ()).throw(answered(404, 'Too Many Requests'))
    g['time'] = types.SimpleNamespace(sleep=g['naps'].append)
    try: g['put']([(__file__, 'tail.log')]); assert False
    except RuntimeError: assert not g['naps'], 'waited for a 404'
    g['naps'].clear(); g['retry'] = lambda *a, **k: (_ for _ in ()).throw(answered(404, 'Not Found (Request ID: Root=1-6b2c429f)'))
    try: g['put']([(__file__, 'tail.log')]); assert False
    except RuntimeError: assert not g['naps'], 'waited for a 404 whose request id holds 429'


def test_narration_publish_keeps_an_entry_added_while_it_uploads():
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.create_commit

        def meanwhile(**k):
            m = json.loads((v / 'media.json').read_text()); m['files']['previews/cut.mp4'] = dict(what='delivered meanwhile', sha256='aa', size=1); (v / 'media.json').write_text(json.dumps(m))
            return real(**k)
        W.api.create_commit = meanwhile
        CT.publish_narration(W.api, v, [h, b])
        assert sorted(json.loads((v / 'media.json').read_text())['files']) == ['previews/cut.mp4', 'voice/body.wav', 'voice/hook.wav']


def test_a_listed_effects_mix_is_never_swapped_for_the_plain_hook():
    v, w, h, b = fixture()
    mix = h.with_name('hook_mix.wav'); tone(mix, 2.5)
    with World() as W:
        CT.publish_narration(W.api, v, [mix, b])
        assert {'voice/hook_mix.wav', 'voice/hook.wav'} <= set(json.loads((v / 'media.json').read_text())['files'])
        fresh = pathlib.Path(tempfile.mkdtemp()) / v.name; fresh.mkdir(); shutil.copy(v / 'media.json', fresh / 'media.json')
        import huggingface_hub

        def dl(repo, path, repo_type=None, local_dir=None):
            if path.endswith('hook_mix.wav'): raise OSError('one failed download')
            return W.api.hf_hub_download(repo, path, local_dir=local_dir)
        with Patched((huggingface_hub, 'hf_hub_download', dl)):
            try: got = voice_check.pick_narration(fresh, None, 'hook'); assert False, f'took {got.name} for the listed mix'
            except SystemExit as e: assert 'hook_mix.wav' in str(e) and 'could not be fetched' in str(e), e
        mix.unlink(); before = (v / 'media.json').read_bytes()      # the same voice on a machine that lacks the mix: not de-listed
        try: CT.publish_narration(W.api, v, [h, b]); assert False, 'de-listed the mix of this voice'
        except SystemExit as e: assert 'hook_mix.wav' in str(e)
        assert (v / 'media.json').read_bytes() == before
        tone(h, 1.5)      # a new voice with no mix: the old mix leaves the list
        CT.publish_narration(W.api, v, [h, b])
        assert 'voice/hook_mix.wav' not in json.loads((v / 'media.json').read_text())['files']


def test_the_job_waits_out_the_limit_with_one_budget_for_all_its_commits():
    v, w, h, b = fixture()
    with World() as W:
        with Patched((os, 'environ', dict(os.environ, FAKE_429='1'))): res, _ = W.run(v, w, h, b)
        assert res['rc'] == 1 and all(f'({n} of {CT.JOB_LIMIT_TRIES})' in W.api.log for n in (1, 2, 3)), W.api.log[-2000:]


def test_the_job_s_budget_of_waits_has_an_end():
    """commits refused again and again: the job waits JOB_LIMIT_TRIES times in all, then stops; its timeout holds exactly that many waits"""
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        key = killed_after_launch(W, v, w, h, b)
        with Patched((os, 'environ', dict(os.environ, FAKE_429='for good'))):
            try: W.api.run_job_body(key); stopped = False
            except AssertionError: stopped = True
        assert stopped, 'a job whose commits are refused for good did not stop'
        assert f'({CT.JOB_LIMIT_TRIES} of {CT.JOB_LIMIT_TRIES})' in W.api.log and f'({CT.JOB_LIMIT_TRIES + 1} of' not in W.api.log and 'still asking after 40 refusals' not in W.api.log, W.api.log[-2000:]
        assert 'the finished files could not be kept' in W.api.log and not (W.d / f'hub/tail/{key}/result.json').exists()


def killed_after_launch(W, v, w, h, b):
    """launch, then the client dies: -> the job's key, its body not yet run"""
    def killed(api, rec, limit, watch=None): raise KeyboardInterrupt
    with Patched((CT, 'wait', killed)):
        try: W.run(v, w, h, b)
        except KeyboardInterrupt: pass
    return W.api.launched[0]['env']['KEY']


def test_the_job_makes_nothing_from_an_input_with_other_bytes():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        key = killed_after_launch(W, v, w, h, b)
        chunk = json.loads((W.d / f'hub/tail/{key}/spec.json').read_text())['chunks']
        shutil.copy(W.d / 'hub' / chunk[1]['path'], W.d / 'hub' / chunk[0]['path'])      # a good film, the wrong one
        try: W.api.run_job_body(key); assert False, 'made a film from other bytes'
        except AssertionError as e: assert 'other bytes than the launcher sent' in str(e), str(e)[-800:]
        assert not (W.d / f'hub/tail/{key}/master-1080p.mp4').exists()


def test_a_job_that_dies_after_the_checks_keeps_what_it_had_finished():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        key = killed_after_launch(W, v, w, h, b)
        with Patched((os, 'environ', dict(os.environ, FAKE_BOOM='1'))):
            try: W.api.run_job_body(key); assert False, 'the job did not die'
            except AssertionError as e: assert 'boom at the pace' in str(e), str(e)[-800:]
        have = {p.name for p in (W.d / f'hub/tail/{key}').iterdir()}
        assert {'master-1080p.mp4', 'phone-720p.mp4', 'final_check.json', 'final_check.md', 'chapters.json'} <= have and 'first.json' not in have, have


def test_a_failed_look_for_the_first_version_does_not_stop_the_client():
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.hf_hub_download; failed = []

        def once(repo, path, **k):
            if path.endswith('first.json') and not failed: failed.append(1); raise OSError('the hub is away')
            return real(repo, path, **k)
        naps = []

        def nap(s):
            naps.append(s)
            if len(naps) == 2: W.api.stage = 'COMPLETED'
        out = io.StringIO()
        with Patched((CT, '_sleep', nap), (C, '_hf_download', once)), contextlib.redirect_stdout(out): res = CT.run(v, w, h, b, 'HEAD', api=W.api)
        assert failed and 'could not be fetched yet (OSError' in out.getvalue() and 'FIRST VERSION READY' in out.getvalue() and res['rc'] == 1, out.getvalue()[-1500:]


def test_a_fetched_file_with_other_bytes_is_refused():
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b)
        (w / 'upload-1080p.mp4').unlink(); (W.d / f"hub/tail/{res['key']}/upload-1080p.mp4").write_bytes(b'other bytes')
        try: W.run(v, w, h, b); assert False, 'took other bytes'
        except CT.TailFailed as e: assert 'other bytes' in str(e)
        assert not (w / 'upload-1080p.mp4').exists()


def test_a_pass_with_no_final_check_reports_is_not_a_pass():
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.run_job_body

        def hollow(key):
            real(key)
            for n in ('first.json', 'result.json'):
                f = W.d / f'hub/tail/{key}/{n}'; d = json.loads(f.read_text()); d['rc'] = 0
                for m in ('final_check.json', 'final_check.md'): d['outputs'].pop(m)
                f.write_text(json.dumps(d))
        W.api.run_job_body = hollow
        naps = []

        def nap(s):
            naps.append(s)
            if len(naps) == 2: W.api.stage = 'COMPLETED'
        out = io.StringIO()
        with Patched((CT, '_sleep', nap)), contextlib.redirect_stdout(out): res = CT.run(v, w, h, b, 'HEAD', api=W.api)
        assert 'every check passed' not in out.getvalue() and 'a check DID NOT RUN' in out.getvalue() and res['rc'] == 3, (res['rc'], out.getvalue()[-1500:])


def test_a_first_version_that_could_not_be_uploaded_goes_up_with_the_upload_copy():
    v, w, h, b = fixture()
    with World() as W:
        with Patched((os, 'environ', dict(os.environ, FAKE_FIRST_FAIL='1'))): res, out = W.run(v, w, h, b)
        assert 'the first version could not be uploaded' in W.api.log, W.api.log[-2000:]
        assert (W.d / f"hub/tail/{res['key']}/first.json").exists(), 'first.json is never sent again'
        got = [l for l in (W.d / 'hub.commits').read_text().split('\n') if 'first.json' in l]
        assert len(got) == 1 and 'phone-720p.mp4' in got[0] and 'upload-1080p.mp4' in got[0], got


def test_the_beat_outlives_a_part_file_renamed_while_it_is_counted():
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'a.part.mp4').write_bytes(b'x' * 1000000)

    class Gone:
        def exists(self): return True
        def stat(self): raise FileNotFoundError('renamed')
    assert CT.mb_written(types.SimpleNamespace(glob=lambda pat: [Gone(), d / 'a.part.mp4'])) == 1.0


def test_a_slow_upload_from_this_machine_is_said():
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.create_commit

        def slow(**k): time.sleep(0.4); return real(**k)
        W.api.create_commit = slow
        with Patched((CT, 'QUIET_S', 0.05)):
            _, out = W.run(v, w, h, b)
            said = io.StringIO()
            with contextlib.redirect_stdout(said): CT.publish_narration(W.api, v, [h, b])
        assert 'still uploading the inputs' in out and 'still uploading the narration' in said.getvalue(), (out[:1500], said.getvalue())


def test_a_local_plain_hook_never_stands_in_for_the_listed_mix_of_the_same_voice():
    v, w, h, b = fixture()
    mix = h.with_name('hook_mix.wav'); tone(mix, 2.5)
    with World() as W:
        CT.publish_narration(W.api, v, [mix, b])
        fresh = pathlib.Path(tempfile.mkdtemp()) / v.name; (fresh / 'voice').mkdir(parents=True); shutil.copy(v / 'media.json', fresh / 'media.json'); shutil.copy(h, fresh / 'voice/hook.wav')
        import huggingface_hub
        down = []

        def dl(repo, path, repo_type=None, local_dir=None):
            if down: raise OSError('no hub')
            return W.api.hf_hub_download(repo, path, local_dir=local_dir)
        with Patched((huggingface_hub, 'hf_hub_download', dl)):
            assert voice_check.pick_narration(fresh, None, 'hook', download=False) is None, 'the plain hook stood in'
            got = voice_check.pick_narration(fresh, None, 'hook')
            assert got.name == 'hook_mix.wav' and CT.sha256(got) == CT.sha256(mix), got
            down.append(1); shutil.rmtree(fresh / 'hf')
            try: got = voice_check.pick_narration(fresh, None, 'hook'); assert False, f'took {got.name}'
            except SystemExit as e: assert 'hook_mix.wav' in str(e)
            work = pathlib.Path(tempfile.mkdtemp()); (work / 'voice').mkdir(); shutil.copy(mix, work / 'voice/hook_mix.wav')
            assert voice_check.pick_narration(fresh, work, 'hook') == work / 'voice/hook_mix.wav', 'the mix in the work folder wins over the plain hook in the video folder'
            tone(fresh / 'voice/hook.wav', 1.5)      # a new voice: the listed mix is the old voice's
            assert voice_check.pick_narration(fresh, None, 'hook') == fresh / 'voice/hook.wav'


def test_two_narration_commands_at_once_keep_each_other_s_entries():
    """not checked by anyone until the fourth counted round: two commands for one video, as two processes whose uploads end in the same instant. Each read the list, each wrote it, and
    the later write dropped the other's entry while both had said 'listed' (seen 7 times in 8 without the lock)."""
    import multiprocessing as mp
    for turn in range(4):
        v, w, h, b = voiced(); listed_as(v, {'visuals/pic.png': 'a picture'})
        with World() as W:
            together = mp.Barrier(2, timeout=10); real = W.api.create_commit

            def slow(**k):
                try: together.wait()      # both uploads end at the same moment
                except Exception: pass
                return real(**k)
            W.api.create_commit = slow

            def one(f):
                with contextlib.redirect_stdout(io.StringIO()): CT.publish_narration(W.api, v, [f], beside=False)
            ps = [mp.get_context('fork').Process(target=one, args=(f,)) for f in (h, b)]
            for p in ps: p.start()
            for p in ps: p.join(60)
            assert [p.exitcode for p in ps] == [0, 0] and sorted(listed_files(v)) == ['visuals/pic.png', 'voice/body.wav', 'voice/hook.wav'], (turn, [p.exitcode for p in ps], sorted(listed_files(v)))
            assert [l for l in voice_check.check(v, w, 'render')[1] if l.startswith('FAIL')] == [], turn


def test_a_tail_job_left_out_for_other_inputs_is_named_and_settled_before_another_is_launched():
    """the client was stopped while a tail job was out, then the body was voiced again: the next run has another key, and the first job was never named, booked or closed"""
    for ended in (True, False):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']
            tone(b, 3.02); W.api.fail = False      # voiced again: other bytes, so another key
            if ended:      # the first job has ended by now: it is booked, closed and named, and the new one is launched
                W.api.stage = 'COMPLETED'; res, out = W.run(v, w, h, b)
                old = paidjob.find(tag=first)
                assert len(W.api.launched) == 2 and first in out and 'OTHER inputs' in out, out[-900:]
                assert old['state'] == 'closed' and old['actual_written'] and len(W.rows('ESTIMATE')) == 2 and len(W.rows('ACTUAL')) == 2, (old, W.rows('ACTUAL'))
                assert not [r for r in paidjob.records('tail', v.name) if r['state'] == 'open']
            else:      # it still runs: no second job beside it; the stop names it and says to come back when it has ended
                try: W.run(v, w, h, b); end = 'ran'
                except CT.TailFailed as e: end = str(e)
                assert first in end and 'run the same command again after that' in end and 'abandon' not in end and 'OTHER inputs' in end and 'Nothing was launched' in end, end
                assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and paidjob.find(tag=first)['state'] == 'open'


def test_the_list_and_the_input_files_are_asked_again_before_the_paid_tail_job():
    """the check before filming compared bytes, list and input files; before the launch only the bytes were compared again, so a list or a page changed during the filming
    bought a tail job for a film the delivery check then refuses"""
    for what in ('nothing', 'the list', 'an input file', 'a mix listed meanwhile'):
        v, w, h, b = fixture(); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
        proven = [CT.sha256(h), CT.sha256(b)]; inputs = voice_check.files_record(v, 'render'); assert inputs, 'the fixture has input files'
        if what == 'the list': listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': dict(sha256='ab' * 32, size=1)})      # a pull, a checkout, a narration command from another machine's files
        if what == 'an input file': f = v / sorted(inputs)[0]; f.write_text(f.read_text() + ' ')
        if what == 'a mix listed meanwhile': listed_as(v, {'voice/hook_mix.wav': dict(sha256='cd' * 32, size=1), 'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})      # the film holds the plain hook; the delivery check would say film again
        with World() as W:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                try: CT.run(v, w, h, b, 'HEAD', api=W.api, proven=proven, inputs=inputs); end = 'ran'
                except CT.TailFailed as e: end = str(e)
            want = {'nothing': 'ran', 'the list': 'media.json changed after the render checked the narration, so no tail job is launched', 'an input file': f'{sorted(inputs)[0]} changed after the render took its sums', 'a mix listed meanwhile': 'media.json lists hook_mix.wav for this voice'}[what]
            assert want in end and len(W.api.launched) == (what == 'nothing') and len(W.rows('ESTIMATE')) == (what == 'nothing') and len(W.api.uploaded) == (len(W.api.uploaded) if what == 'nothing' else 0), (what, end, len(W.api.launched), W.api.uploaded)


def test_one_odd_answer_of_the_hub_never_buys_a_second_tail_job_for_a_result_that_was_made():
    """a finished, fetched result; the same inputs again while the hub answers the folder listing with a 404 once (or with an empty folder): that read as 'no result' and launched again"""
    class EntryNotFoundError(Exception): pass
    for odd, knows in (('a 404 once', 'its record'), ('an empty listing once', 'the work folder')):      # each of the two things this machine can know it by, alone
        v, w, h, b = fixture()
        with World() as W:
            must('the first run', lambda: W.run(v, w, h, b)); assert len(W.api.launched) == 1
            if knows == 'its record': (w / 'cloud_tail.json').unlink()
            else:
                for r in paidjob.records('tail', v.name): (paidjob.state_dir() / f"{r['tag']}.json").unlink()      # a fresh clone: the records are gone, the work folder still names the result
            real = W.api.list_repo_tree; n = [0]

            def once(*a, **k):
                n[0] += 1
                if n[0] == 1 and odd == 'a 404 once': raise EntryNotFoundError('404 Client Error')
                return [] if n[0] == 1 else real(*a, **k)
            W.api.list_repo_tree = once
            end = ends(W, v, w, h, b)[0]
            assert 'does not show the result' in end and 'YS_TAIL_AGAIN=1' in end and 'run the same command again' in end, (odd, end)
            assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1, (odd, len(W.api.launched))
            res, out = must('the same command again, the hub answering', lambda: W.run(v, w, h, b))      # the same command again, the hub answering: fetched, nothing launched
            assert len(W.api.launched) == 1 and res['rc'] is not None
            if knows == 'the work folder': continue
            n[0] = 0
            with Patched((os, 'environ', dict(os.environ, YS_TAIL_AGAIN='1'))): must('paid again on purpose', lambda: W.run(v, w, h, b))      # on purpose: paid again
            assert len(W.api.launched) == 2, odd


def test_one_404_for_a_running_job_s_stage_never_buys_a_second_job_beside_it():
    """the hub-answer table of the attack pass after round 4: a job of these inputs is out, the client was stopped, and ONE 404 for the job's stage closed its run as DELETED and launched
    a second job beside the first. Now a 404 before the job's time is up is no answer: the run stays open, nothing is booked, and the same command adopts the job and waits for it."""
    for when in ('at a look of its own', 'at the launch step', 'while it is waited for'):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            key = killed_after_launch(W, v, w, h, b); real = W.api.inspect_job; n = [0]

            def once(**k):
                n[0] += 1
                if n[0] == (2 if when == 'while it is waited for' else 1): raise NotFound()
                return real(**k)
            W.api.inspect_job = once
            if when == 'at a look of its own':
                paidjob.resolve(W.api, paidjob.records('tail', v.name)[0]); r = paidjob.records('tail', v.name)[0]
                assert r['state'] == 'open' and r['stage'] != 'DELETED' and not r['actual_written'] and not W.rows('ACTUAL'), ('one 404 closed or booked the run', r)

            def nap(s):
                if n[0] >= 2 and W.api.stage == 'RUNNING': W.api.run_job_body(key); W.api.stage = 'COMPLETED'
            end, out = ends(W, v, w, h, b, nap)
            assert end == 'ran' and 'nothing is launched' in out and len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1, (when, end, len(W.api.launched), out[-900:])
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # its time is up (the record is older than its timeout): a 404 then ends it, and the same command launches again
        killed_after_launch(W, v, w, h, b); r = paidjob.records('tail', v.name)[0]; r['created'] = '2026-01-01T00:00:00Z'; paidjob.save(r)

        def gone(**k):
            if k['job_id'] == r['job_id']: raise NotFound()
            return T.Job(k['job_id'], W.api.stage)
        W.api.inspect_job = gone; W.api.fail = False; W.api.stage = 'COMPLETED'
        end, out = ends(W, v, w, h, b)
        assert end == 'ran' and len(W.api.launched) == 2 and paidjob.find(tag=r['tag'])['stage'] == 'DELETED' and paidjob.find(tag=r['tag'])['state'] == 'closed', (end, out[-900:])


class NotFound(Exception):
    def __init__(self): super().__init__('404 Client Error: Not Found'); self.response = type('R', (), {'status_code': 404})()


class EntryNotFoundError(Exception): pass


def must(what, fn):
    """the call returns: a crash of the code under test fails THIS test by its own assertion, in words"""
    try: return fn()
    except AssertionError: raise
    except BaseException as e: raise AssertionError(f'{what}: {type(e).__name__}: {str(getattr(e, "code", None) or e)[:600]}') from None


def ends(W, v, w, h, b, nap=None, **k):
    """-> ('ran' or 'Kind: words of the stop', what was printed): every way a run ends is a value the test asserts on"""
    out = io.StringIO()
    with Patched((CT, '_sleep', nap or (lambda s: None))), contextlib.redirect_stdout(out):
        try: CT.run(v, w, h, b, 'HEAD', api=W.api, **k); end = 'ran'
        except BaseException as e: end = f'{type(e).__name__}: {getattr(e, "code", None) or e}'
    return end, out.getvalue()


def stopped_client(s): raise KeyboardInterrupt


def job_that_stops_at_the_first_version(W, later):
    """the job has got as far as first.json: result.json and the upload copy are moved aside -> give(): the job goes on to its end"""
    real = W.api.run_job_body; later.mkdir(); key_ = []

    def half(key):
        real(key); key_.append(key)
        for n in ('upload-1080p.mp4', 'result.json'): shutil.move(str(W.d / f'hub/tail/{key}/{n}'), str(later / n))
    W.api.run_job_body = half

    def give(s=0):
        for n in ('upload-1080p.mp4', 'result.json'):
            if (later / n).exists(): shutil.move(str(later / n), str(W.d / f'hub/tail/{key_[0]}/{n}'))
        W.api.stage = 'COMPLETED'
    return give


def test_a_first_version_is_never_read_as_the_finished_result():
    """practice review A, PA-1: the record of the FIRST version counted as 'a result was made', so (a) after a job that died in its upload encode and (b) after a client stopped while the
    job still ran, every rerun was refused with 'the hub does not show the result', for ever"""
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:      # (a) the job dies after the first version
        real = W.api.run_job_body

        def dies(key):
            real(key)
            if len(W.api.launched) > 1: W.api.stage = 'COMPLETED'; return
            for n in ('upload-1080p.mp4', 'result.json'): (W.d / f'hub/tail/{key}/{n}').unlink()
            W.api.stage = 'ERROR'
        W.api.run_job_body = dies
        end, out = ends(W, v, w, h, b)
        assert 'ended ERROR without a result' in end and 'first version' in end.lower() and (w / 'cloud_tail.json').exists(), (end, out[-600:])
        end, out = ends(W, v, w, h, b)
        assert end == 'ran' and len(W.api.launched) == 2 and (w / 'upload-1080p.mp4').exists(), ('the rerun after a job that died past its first version', end, len(W.api.launched))
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:      # (b) the client is stopped after FIRST VERSION READY while the job runs
        give = job_that_stops_at_the_first_version(W, W.d / 'later')
        end, out = ends(W, v, w, h, b, stopped_client)
        assert end.startswith('KeyboardInterrupt') and 'FIRST VERSION READY' in out, (end, out[-600:])
        end, out = ends(W, v, w, h, b, give)
        assert end == 'ran' and 'nothing is launched' in out and len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1, ('a stopped client adopts the running job', end, out[-900:])


def test_one_404_for_a_job_of_other_inputs_closes_nothing_and_launches_nothing():
    """practice review A, PA-2 (money): ONE 404 for a running job of OTHER inputs closed its run as DELETED, said 'it ended' and launched a second job beside it"""
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; tone(b, 3.02); real = W.api.inspect_job; n = [0]

        def once(**k):
            n[0] += 1
            if n[0] == 1: raise NotFound()
            return real(**k)
        W.api.inspect_job = once
        end, out = ends(W, v, w, h, b, stopped_client)
        r = paidjob.find(tag=first)
        assert 'OTHER inputs' in end and first in end and 'abandon' not in end and len(W.api.launched) == 1 and r['state'] == 'open' and r['stage'] != 'DELETED' and not W.rows('ACTUAL') and 'is closed now' not in out, (end, len(W.api.launched), r, out)


def test_a_render_that_is_launching_or_joins_later_never_has_its_job_named_for_abandoning():
    """practice review A, PA-3: the record was saved before the job and the waiting render written into it only afterwards, and the other render asked the record as it had LISTED it"""
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # at the moment of the launch the record names its render already
        real = W.api.run_job; seen = []

        def run_job(**k):
            seen.extend(paidjob.records('tail', v.name)); return real(**k)
        W.api.run_job = run_job
        ends(W, v, w, h, b, stopped_client)
        assert seen and [x.get('pid') for x in seen[0].get('waiters') or []] == [os.getpid()], ('the record at the launch names no waiting render', seen)
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # another render joins the job between this one's list of the records and its decision
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; other = subprocess.Popen(['sleep', '60'])
        try:
            r = paidjob.find(tag=first); r['waiters'] = []; paidjob.save(r); real_records = paidjob.records; done_ = []

            def records(*a, **k):
                got = real_records(*a, **k)
                if a == ('tail', v.name) and not done_:
                    done_.append(1); x = json.loads((paidjob.state_dir() / f'{first}.json').read_text()); x['waiters'] = [dict(pid=other.pid, started=CT._proc_started(other.pid), work='/another/work')]; paidjob.save(x)
                return got
            tone(b, 3.02); W.api.fail = False; W.api.stage = 'COMPLETED'
            with Patched((paidjob, 'records', records)): end, out = ends(W, v, w, h, b)
            assert end == 'ran' and 'is left to that render' in out and 'abandon' not in out, (end, out[-900:])
        finally: other.kill(); other.wait()


def test_every_render_that_waits_for_a_job_is_recorded():
    """practice review A, PA-4: only the first live render was written into the record; a second one that adopted the job was forgotten when the first stopped"""
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; other = subprocess.Popen(['sleep', '60'])
        try:
            r = paidjob.find(tag=first); r['waiters'] = [dict(pid=other.pid, started=CT._proc_started(other.pid), work='/w1')]; paidjob.save(r)
            end, out = ends(W, v, w, h, b, stopped_client)      # the second render adopts and waits
            assert end.startswith('KeyboardInterrupt') and len(W.api.launched) == 1, (end, out[-600:])
        finally: other.kill(); other.wait()
        r = paidjob.find(tag=first)
        with Patched((os, 'getpid', lambda: -1)):      # asked by a third process, after the first render has ended
            alive = CT.client_alive(r)
        assert isinstance(alive, dict) and alive.get('work') == str(w.resolve()), ('the second render that waits is not in the record', r.get('waiters'))


def test_a_failed_job_without_a_log_says_so_and_shows_no_other_job_s_lines():
    """practice review A, PA-5: tail/<key>/tail.log is one path for every job of a key and was read first: a second job that uploaded none was reported with the FIRST job's lines"""
    for second_log in ('empty', 'unfetchable'):
        v, w, h, b = fixture()
        with World(fail=True, stage='ERROR') as W:
            def logs(*, job_id, **k):
                if job_id.endswith('1'): return []
                if second_log == 'unfetchable': raise NotFound()
                return []
            W.api.fetch_job_logs = logs; real = W.api.run_job

            def run_job(**k):
                j = real(**k)
                if len(W.api.launched) == 1: (W.d / f"hub/tail/{k['env']['KEY']}/tail.log").write_text(f"TAIL: run {k['env']['RUN']}\nLOG OF JOB ONE: disk full\n")
                return j
            W.api.run_job = run_job
            end, out = ends(W, v, w, h, b)
            assert 'LOG OF JOB ONE' in end, ('the dataset log of THIS run is shown when the job log is empty', end)
            end, out = ends(W, v, w, h, b)
            assert 'no log of this job' in end and 'LOG OF JOB ONE' not in end + out, (second_log, end, out[-600:])
    v, w, h, b = fixture()
    with World() as W:      # a result on the hub, and a tail.log that another job left over it
        res, out = W.run(v, w, h, b)
        assert 'TAIL: run ' in out, out[-600:]
        (W.d / f"hub/tail/{res['key']}/tail.log").write_text('TAIL: run another\nLOG OF ANOTHER JOB\n')
        end, out = ends(W, v, w, h, b)
        assert end == 'ran' and 'LOG OF ANOTHER JOB' not in out and 'not shown' in out, (end, out[-600:])


def test_an_adopted_record_that_carries_no_amount_is_no_crash():
    """practice review B, PB-1: a fresh clone (records gone, the committed ledger kept) adopted a finished job with actual_written and no amount; the line that prints the cost ended in a
    TypeError, before the fetch, for ever"""
    for ledger_row in ('reads', 'does not read'):
        v, w, h, b = fixture()
        with World() as W:
            W.run(v, w, h, b); paid = paidjob.records('tail', v.name)[0]['actual_usd']
            for r in paidjob.records('tail', v.name): (paidjob.state_dir() / f"{r['tag']}.json").unlink()
            (w / 'cloud_tail.json').unlink(); (w / 'upload-1080p.mp4').unlink()
            if ledger_row == 'does not read': W.ledger.write_text(''.join(l.replace(f',{paid},', ',about a cent,') if ' ACTUAL (' in l else l for l in W.ledger.read_text().splitlines(True)))
            real = W.api.list_repo_tree; n = [0]

            def once(*a, **k):
                n[0] += 1; return [] if n[0] == 1 else real(*a, **k)
            W.api.list_repo_tree = once
            end, out = ends(W, v, w, h, b)
            r = paidjob.records('tail', v.name)[0]
            assert end == 'ran' and len(W.api.launched) == 1 and (w / 'upload-1080p.mp4').exists() and len(W.rows('ACTUAL')) == 1, (ledger_row, end, len(W.api.launched), out[-600:])
            assert r['actual_usd'] == (paid if ledger_row == 'reads' else None), (ledger_row, r)
            r.update(state='open'); paidjob.save(r); said_ = io.StringIO()      # the printed way out of an adopted record that is still open
            with contextlib.redirect_stdout(said_): rc = must('abandon of an adopted record', lambda: paidjob.abandon(W.api, r['tag']))
            assert rc == 0 and 'logged' in said_.getvalue() and len(W.rows('ACTUAL')) == 1, (rc, said_.getvalue())


def test_the_narration_choice_is_asked_again_right_before_the_paid_tail_job():
    """practice review B, PB-2: WHICH file is the narration was decided before the filming and not asked again, so a mix that appeared meanwhile bought a film the delivery check refuses"""
    for what in ('nothing', 'a mix file appears', 'a mix listed as text', 'a nearer body appears', 'a mix appears while the inputs upload'):
        v, w, h, b = fixture()
        if what == 'a nearer body appears': (w / 'voice').mkdir(); b = pathlib.Path(shutil.move(str(b), str(w / 'voice/body.wav')))
        listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); proven = [CT.sha256(h), CT.sha256(b)]; inputs = voice_check.files_record(v, 'render')
        if what == 'a mix file appears': tone(v / 'voice/hook_mix.wav', 2)
        if what == 'a mix listed as text': listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b), 'voice/hook_mix.wav': 'the mix'})
        if what == 'a nearer body appears': tone(v / 'voice/body.wav', 3.02)
        with World(fail=True) as W:
            if what == 'a mix appears while the inputs upload':
                real = W.api.create_commit

                def meanwhile(**k): tone(v / 'voice/hook_mix.wav', 2); return real(**k)
                W.api.create_commit = meanwhile
            W.api.run_job_body = lambda key: None; W.api.fail = False
            end, out = ends(W, v, w, h, b, stopped_client, proven=proven, inputs=inputs)
            if what == 'nothing': assert len(W.api.launched) == 1, (end, out[-600:]); continue
            assert end.startswith('TailFailed: ') and 'no tail job is launched' in end and not W.api.launched and not W.ledger.exists() and not paidjob.records(), (what, end, len(W.api.launched))


def test_only_a_record_written_from_the_result_counts_as_made():
    """the builder's sweep: the two marks finished_here() looks for, each alone; and a record another process closed is left as it closed it"""
    assert hasattr(CT, 'finished_here') and hasattr(CT, 'close_open'), 'no one place says what counts as made'
    d = pathlib.Path(tempfile.mkdtemp()); sums = {n: dict(sha256='a') for n in ('final_check.json', 'final_check.md', 'upload-1080p.mp4')}
    for what, doc, want in (('the result', dict(key='k', rc=0, outputs=sums), True), ('a first version that lists a kept upload copy', dict(key='k', rc=0, outputs=sums, first_version=True), False),
                            ('an older record of a first version', dict(key='k', rc=0, outputs={n: v for n, v in sums.items() if n != 'upload-1080p.mp4'}), False), ('another key', dict(key='j', rc=0, outputs=sums), False)):
        (d / 'cloud_tail.json').write_text(json.dumps(doc)); assert CT.finished_here(d, 'k') is want, what
    with World() as W:
        paidjob.save(dict(tag='t-1', kind='tail', video='x', key='k', items=['k'], state='closed', stage='ERROR', created=paidjob.now_utc(), actual_written=True, actual_usd=0.01, est=0.01, worst=0.02, job_id='j'))
        before = paidjob.find(tag='t-1'); CT.close_open('t-1')
        assert paidjob.find(tag='t-1') == before, ('a closed record was closed again', paidjob.find(tag='t-1'))


def test_a_result_another_render_made_during_the_uploads_is_not_paid_for_again():
    """the builder's sweep (a decision on a stale read): 'launch' is decided before the uploads; another render of the same inputs may finish and close its record meanwhile"""
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.upload_file

        def meanwhile(**k):
            real(**k); rec = dict(tag='other-render', kind='tail', video=v.name, key=k['path_in_repo'].split('/')[1], items=['x'], state='closed', stage='COMPLETED', fetched=True, created=paidjob.now_utc(),
                                  actual_written=True, actual_usd=0.01, est=0.01, worst=0.02, job_id='j-other', timeout=3000)
            paidjob.save(rec)
        W.api.upload_file = meanwhile
        end, out = ends(W, v, w, h, b)
        assert end.startswith('TailFailed: another render') and not W.api.launched and not W.ledger.exists(), (end, len(W.api.launched))


def test_the_bytes_the_job_would_get_are_compared_with_the_checked_ones_too():
    """a wav that is other bytes only while the job's inputs are read, and the checked ones again afterwards: what is SENT is compared, not only what lies on the disk now"""
    v, w, h, b = fixture(); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); proven = [CT.sha256(h), CT.sha256(b)]; real = CT.gather

    def swapped(*a):
        good = b.read_bytes(); tone(b, 3.02)
        try: return real(*a)
        finally: b.write_bytes(good)
    with World() as W:
        with Patched((CT, 'gather', swapped)): end, out = ends(W, v, w, h, b, proven=proven)
        assert end.startswith('TailFailed: a narration wav changed after the render checked it') and not W.api.launched and not W.api.uploaded, (end, len(W.api.launched))


def test_a_result_reply_of_any_kind_stops_nothing_and_buys_nothing():
    """the same class as PA-1 and PA-2: a cut reply, a failed call or a reply of another shape about a result that was made"""
    for reply in ('cut', 'another shape', 'listing fails', 'download fails'):
        v, w, h, b = fixture()
        with World() as W:
            res, _ = W.run(v, w, h, b); f = W.d / f"hub/tail/{res['key']}/result.json"; good = f.read_bytes(); real_tree, real_dl = W.api.list_repo_tree, C._hf_download
            def fails(*a, **k): raise ConnectionError('Connection refused')
            if reply == 'cut': f.write_bytes(good[:40])
            if reply == 'another shape': f.write_text('[1, 2]')
            if reply == 'listing fails': W.api.list_repo_tree = fails
            with Patched((C, '_hf_download', fails if reply == 'download fails' else real_dl)): end, out = ends(W, v, w, h, b)
            assert end.startswith('TailFailed: ') and 'run the same command again' in end and len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1, (reply, end, len(W.api.launched))
            f.write_bytes(good); W.api.list_repo_tree = real_tree
            end, out = ends(W, v, w, h, b)
            assert end == 'ran' and len(W.api.launched) == 1, (reply, end)


def test_a_finished_result_is_fetched_whatever_the_hub_says_about_an_open_record():
    """the same class: the result is there, and a record still out gets no answer (404 for its stage, or an empty job list for a launch whose reply was lost): the films come back"""
    for odd in ('a 404 for the stage', 'an empty job list', 'an unseen launch for other inputs'):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            key = killed_after_launch(W, v, w, h, b); W.api.run_job_body(key)
            if odd == 'a 404 for the stage':
                def gone(**k): raise NotFound()
                W.api.inspect_job = gone
            elif odd == 'an empty job list':
                r = paidjob.records('tail', v.name)[0]; r.update(job_id=None, launching=r['created']); paidjob.save(r); W.api.list_jobs = lambda **k: []
            else:
                r = paidjob.records('tail', v.name)[0]; paidjob.save(dict(r, tag=r['tag'] + '-other', key='0' * 16, items=['0' * 16], job_id=None, stage=None, launching=r['created'], waiters=[]))
                W.api.list_jobs = lambda labels=None, **k: []; W.api.inspect_job = lambda **k: T.Job(k['job_id'], 'COMPLETED')
            x = paidjob.records('tail', v.name)[0]; x['waiters'] = []; paidjob.save(x)
            assert hasattr(CT, 'SETTLE_S'), 'a record that gets no answer holds the finished films back: there is no limit on waiting for it'
            with Patched((CT, 'SETTLE_S', 0)): end, out = ends(W, v, w, h, b)
            assert end == 'ran' and (w / 'upload-1080p.mp4').exists() and 'cloud tail: NOTE' in out and len(W.api.launched) == 1, (odd, end, out[-900:])
            if odd == 'an unseen launch for other inputs': continue
            r = paidjob.records('tail', v.name)[0]
            assert r['state'] == 'open' and not W.rows('ACTUAL') and [y.get('pid') for y in r.get('waiters') or []] == [os.getpid()], (odd, r)


# one rule for what a run does, asked with every kind of reply about the result and every state of this key's records
REPLIES = {'a finished result': 'result', 'a result with no verdict': 'half', 'a 404 for the folder': 'none', 'an empty listing': 'none', 'a listing without it': 'none',
           'the listing fails': 'none', 'the download fails': 'none', 'a cut reply': 'none', 'another shape': 'none', 'the result of another key': 'none'}
_R = lambda state, stage, **k: [dict(state=state, stage=stage, **k)]
STATES = {      # -> (records, finished_here); then what a run does on NO ANSWER, on a result with no verdict, and each of the two again with YS_TAIL_AGAIN=1
    'no record': ([], False, 'launch', 'launch', 'launch', 'launch'),
    'no record, the work folder holds a finished result': ([], True, 'stop', 'launch', 'launch', 'launch'),
    'open, scheduling': (_R('open', 'SCHEDULING'), False, 'adopt', 'adopt', 'adopt', 'adopt'),
    'open, running': (_R('open', 'RUNNING'), False, 'adopt', 'adopt', 'adopt', 'adopt'),
    'open, no job id yet': (_R('open', None), False, 'adopt', 'adopt', 'adopt', 'adopt'),
    'open, completed and not fetched': (_R('open', 'COMPLETED'), False, 'adopt', 'adopt', 'launch', 'launch'),
    'open, completed, the work folder holds a result': (_R('open', 'COMPLETED'), True, 'adopt', 'adopt', 'launch', 'launch'),
    'closed, completed and fetched': (_R('closed', 'COMPLETED', fetched=True), False, 'stop', 'launch', 'launch', 'launch'),
    'closed, completed, fetched, no amount': (_R('closed', 'COMPLETED', fetched=True, actual_written=True, actual_usd=None), False, 'stop', 'launch', 'launch', 'launch'),
    'closed, failed': (_R('closed', 'ERROR'), False, 'launch', 'launch', 'launch', 'launch'),
    'closed, gone after its time': (_R('closed', 'DELETED'), False, 'launch', 'launch', 'launch', 'launch'),
    'closed, made nothing': (_R('closed', 'NO_OUTPUT'), False, 'launch', 'launch', 'launch', 'launch'),
    'closed, abandoned': (_R('closed', 'CANCELED', abandoned=True), False, 'launch', 'launch', 'launch', 'launch'),
    # the safe outcome of a job that COMPLETED and was never fetched: it made something that was paid for, so no answer never buys it again
    'closed, completed and not fetched (inputs changed, then changed back)': (_R('closed', 'COMPLETED', fetched=False), False, 'stop', 'launch', 'launch', 'launch'),
    'closed, abandoned after it had completed': (_R('closed', 'COMPLETED', fetched=False, abandoned=True), False, 'stop', 'launch', 'launch', 'launch'),
    'closed, never launched': (_R('closed', 'NEVER_LAUNCHED'), False, 'launch', 'launch', 'launch', 'launch'),
    'closed, a launch never seen and abandoned': (_R('closed', 'UNSEEN_LAUNCH', abandoned=True), False, 'launch', 'launch', 'launch', 'launch'),
    'two: an older one fetched, one running': (_R('closed', 'COMPLETED', fetched=True) + _R('open', 'RUNNING'), False, 'adopt', 'adopt', 'adopt', 'adopt'),
    'two: one failed, one completed and closed': (_R('closed', 'ERROR') + _R('closed', 'COMPLETED', fetched=False), False, 'stop', 'launch', 'launch', 'launch'),
    'two: one completed and closed, one failed': (_R('closed', 'COMPLETED', fetched=False) + _R('closed', 'ERROR'), False, 'stop', 'launch', 'launch', 'launch'),
    'two open: one completed, one running': (_R('open', 'COMPLETED') + _R('open', 'RUNNING'), False, 'adopt', 'adopt', 'adopt', 'adopt'),
    'two open: one running, one completed': (_R('open', 'RUNNING') + _R('open', 'COMPLETED'), False, 'adopt', 'adopt', 'adopt', 'adopt'),
}


def reply_of(kind, key):
    """-> (api, download) that answer the way `kind` says"""
    good = dict(key=key, rc=0, outputs={n: dict(sha256='a') for n in ('final_check.json', 'final_check.md')})
    if kind == 'a result with no verdict': good = dict(key=key, rc=3, outputs={})
    if kind == 'the result of another key': good['key'] = 'another'
    listed = [types.SimpleNamespace(path=f'tail/{key}/{n}') for n in ('result.json', 'first.json')]
    if kind == 'a listing without it': listed = listed[1:]

    def tree(*a, **k):
        if kind == 'a 404 for the folder': raise EntryNotFoundError('404 Client Error')
        if kind == 'the listing fails': raise ConnectionError('Connection refused')
        return [] if kind == 'an empty listing' else listed

    def dl(repo, path, repo_type=None, local_dir=None):
        if kind == 'the download fails': raise NotFound()
        f = pathlib.Path(local_dir) / 'reply.json'; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(good)[:25] if kind == 'a cut reply' else '[]' if kind == 'another shape' else json.dumps(good)); return str(f)
    return types.SimpleNamespace(list_repo_tree=tree, hf_hub_download=dl), dl


def decision_grid():
    d = tempfile.mkdtemp(); rows, wrong = [], []
    for reply, want_said in REPLIES.items():
        api, dl = reply_of(reply, 'k1')
        said_ = must(f'reading the hub: {reply}', lambda: CT.hub_result(api, 'k1', d))[0]
        for state, (recs, here, none, half, none_again, half_again) in STATES.items():
            want = {'result': ('fetch', 'fetch'), 'none': (none, none_again), 'half': (half, half_again)}[want_said]
            got = tuple(CT.decide(said_, recs, here, again) for again in (False, True))
            rows.append((reply, state, said_, *got))
            if said_ != want_said or got != want: wrong.append(f'{reply} | {state}: read as {said_}, does {got}; the rule says {want_said}, {want}')
    return rows, wrong


def test_one_rule_for_every_reply_of_the_hub_and_every_state_of_the_records():
    assert hasattr(CT, 'decide') and hasattr(CT, 'hub_result'), 'there is no one place that decides what a run does with an answer of the hub'
    rows, wrong = decision_grid()
    assert len(rows) == len(REPLIES) * len(STATES) and not wrong, f'{len(wrong)} of {len(rows)} cells break the rule:\n' + '\n'.join(wrong[:12])
    assert not [r for r in rows if r[2] == 'none' and r[3] == 'launch' and ('open' in r[1] or 'fetched' in r[1] or 'holds' in r[1])], 'no answer launched beside or after a paid job'


def test_an_answer_about_a_job_s_stage_that_is_no_answer_changes_no_record():
    assert hasattr(paidjob, 'stage_answer'), 'there is no one rule for an answer about a job\'s stage'
    assert paidjob.SCHED_ROOM_S == C.SCHED_TIMEOUT
    now = paidjob.now_utc(); wrong = []
    for kind in ('tail', 'image'):
        for had in ('SCHEDULING', 'RUNNING', 'COMPLETED', None):
            for said_ in ('UNKNOWN', 'DELETED', 'SCHEDULING', 'RUNNING', 'COMPLETED', 'ERROR', 'CANCELED'):
                for age, created in (('in time', now), ('time up', '2026-01-01T00:00:00Z')):
                    got = paidjob.stage_answer(dict(kind=kind, stage=had, created=created, timeout=3600), said_)
                    if kind != 'tail': want = said_
                    elif had == 'COMPLETED': want = 'COMPLETED'
                    elif said_ == 'UNKNOWN' or (said_ == 'DELETED' and age == 'in time'): want = had or 'UNKNOWN'
                    else: want = said_
                    if got != want: wrong.append((kind, had, said_, age, got, want))
    assert not wrong, wrong[:8]
    for answer in ('404', 'error'):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            killed_after_launch(W, v, w, h, b); rec = paidjob.records('tail', v.name)[0]

            def odd(**k): raise NotFound() if answer == '404' else ConnectionError('refused')
            def no_cancel(**k): raise NotFound()
            W.api.inspect_job = odd; W.api.cancel_job = no_cancel
            for call in ('resolve', 'reconcile', 'abandon'):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = must(f'{call} on {answer}', lambda: paidjob.resolve(W.api, rec) if call == 'resolve' else paidjob.reconcile(W.api) if call == 'reconcile' else paidjob.abandon(W.api, rec['tag']))
                r = paidjob.find(tag=rec['tag'])
                assert r['state'] == 'open' and r['stage'] != 'DELETED' and not r['actual_written'] and not W.rows('ACTUAL'), (answer, call, r)
            assert rc == 1, ('abandon reported a job it could not confirm as stopped', rc)


def test_wait_counts_the_time_the_hub_calls_took_and_gather_reads_each_wav_once():
    # the limit of a wait is on the clock: slow hub calls count, not only the naps between them
    clock = iter(range(0, 10 ** 7, 400)); naps = []
    rec = dict(state='open', stage='RUNNING', job_id='j1', tag='t1')
    with Patched((paidjob, 'resolve', lambda api, r: r), (CT, '_sleep', naps.append), (CT.time, 'monotonic', lambda: next(clock))):
        try: CT.wait(None, rec, 1000); assert False, 'no limit'
        except CT.TailFailed as e: assert 'is still RUNNING after' in str(e), e
    assert len(naps) <= 4 and sum(naps) < 1000, naps      # three turns of 400 s each on the clock, though the naps add up to a minute
    # one read of each narration wav before the job: the sum and the file that is sent come from the same private copy
    v, w, h, b = fixture(); packed = []; real = CT.pack_voice

    def pack(wav, folder): packed.append(pathlib.Path(wav)); return real(wav, folder)
    with Patched((CT, 'pack_voice', pack)): spec, files, total = CT.gather(v, w, h, b, 'HEAD')
    assert len(packed) == 2 and all(p.parent == w / '_tail' and p not in (h, b) for p in packed), packed
    assert [x['wav_sha'] for x in spec['voice']] == [CT.sha256(p) for p in packed] == [CT.sha256(h), CT.sha256(b)]


def test_deliver_and_the_narration_command_take_one_lock_and_neither_undoes_the_other():
    """a narration command that landed between deliver's second read of the list and its write was undone without a word: REPLACES and REMOVED said, the old entries back"""
    import deliver, clock, threading
    v, w, h, b = fixture(); mix = v / 'voice/hook_mix.wav'; tone(mix, 2)
    listed_as(v, {'voice/hook.wav': entry(h), 'voice/hook_mix.wav': entry(mix), 'voice/body.wav': entry(b)})
    tone(h, 2.02); new = CT.sha256(h)      # a new voice for the hook, no mix yet
    cut = pathlib.Path(tempfile.mkdtemp()) / 'notes.md'; cut.write_text('notes'); side = []
    with World() as W:
        def narration():
            with contextlib.redirect_stdout(io.StringIO()): CT.publish_narration(W.api, v, [h], beside=False)

        def between():      # deliver calls this between its read of the list and its write
            t = threading.Thread(target=narration); t.start(); t.join(1.0); side.append(t); return 'today'
        with Patched((clock, 'day_text', between)): rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=lambda *a: None)
        side[0].join(30); files = listed_files(v)
        assert rc == 0 and not side[0].is_alive() and 'previews/full-v3-notes.md' in files, (rc, lines)
        assert files['voice/hook.wav']['sha256'] == new and 'voice/hook_mix.wav' not in files, ('deliver wrote the narration command\'s change away', sorted(files))
    assert not [f for f in v.iterdir() if f.name.startswith('.media.json')], 'a temp file of the write was left'
    # where no lock can be made the tool says so and goes on; with the lock, a second writer waits (whatever TMPDIR either was started with: the lock is on the list's folder)
    import fcntl
    def refuse(*a): raise OSError('no locks on this file system')
    out = io.StringIO()
    with Patched((fcntl, 'flock', refuse)), contextlib.redirect_stdout(out):
        with voice_check.list_lock(v / 'media.json', 'deliver'): pass
    assert 'deliver: no lock for' in out.getvalue() and 'do not run another command that writes this media.json' in out.getvalue(), out.getvalue()
    got = []
    def second():
        with Patched((os, 'environ', dict(os.environ, TMPDIR=tempfile.mkdtemp()))):
            with voice_check.list_lock(v / 'media.json'): got.append(time.time())
    with voice_check.list_lock(v / 'media.json'):
        t = threading.Thread(target=second); t.start(); t.join(0.4); assert t.is_alive() and not got, 'a second writer did not wait for the lock'
        released = time.time()
    t.join(10); assert got and got[0] >= released


def hook_rule_grid():
    """which hook does this list mean? 3 list forms of the mix x 3 of the plain hook x the wavs in the video folder or the run folder, asked of the four places that answer it:
    a full render and a draft (the same check), the opening test, and the delivery check on a film that holds the mix and on one that holds the plain hook. -> (rows, what breaks the rule)"""
    rows, wrong = [], []
    for where in ('video folder', 'run folder'):
        for mform in ('not listed', 'listed with its sum', 'listed without a sum'):
            for hform in ('not listed', 'listed with its sum', 'listed without a sum'):
                v, w, h, b = voiced(); mix = v / 'voice/hook_mix.wav'; tone(mix, 2.1)
                if where == 'run folder': (w / 'voice').mkdir(exist_ok=True); mix, h = [pathlib.Path(shutil.move(f, w / 'voice' / f.name)) for f in (mix, h)]
                files = {'voice/body.wav': entry(b)}
                for key, f, form in (('voice/hook_mix.wav', mix, mform), ('voice/hook.wav', h, hform)):
                    if form != 'not listed': files[key] = entry(f) if form == 'listed with its sum' else 'a plain string'
                listed_as(v, files)

                def plays(stage):
                    with contextlib.redirect_stdout(io.StringIO()):
                        try: f = voice_check.pick_narration(v, w, 'hook', download=False)
                        except SystemExit: return 'stop'
                        if f is None: return 'stop'
                        lines = voice_check.check(v, w, stage, hook=f, body=b)[1]
                    return 'stop' if any(l.startswith('FAIL hook') for l in lines) else f.name + (' (WARN)' if any(l.startswith('WARN hook') for l in lines) else '')
                gate = {f.name: 'accepts' if voice_check.film_narration(v, w / 'film.mp4', 'hook', {'file': f.name, 'sha256': CT.sha256(f), 'from': 'x'}) is None else 'film again' for f in (mix, h)}
                full, draft, opening = plays('render'), plays('render'), plays('opening')
                rows.append((where, mform, hform, full, draft, opening, gate['hook_mix.wav'], gate['hook.wav']))
                label = f'{where} | mix {mform} | hook {hform}'
                if full != 'stop':
                    if opening != full: wrong.append(f'{label}: the render plays {full}, the opening test {opening}')
                    if gate[full] != 'accepts': wrong.append(f'{label}: the render plays {full}, the delivery check refuses a film that holds it')
                    for other in set(gate) - {full}:
                        if gate[other] == 'accepts': wrong.append(f'{label}: the render plays {full}, and the delivery check accepts a film that holds {other}')
                if opening not in ('stop', full) and '(WARN)' not in opening: wrong.append(f'{label}: the opening test plays {opening} with no warning where a full render gives {full}')
    return rows, wrong


def test_the_render_the_draft_the_opening_and_the_delivery_check_mean_the_same_hook():
    """found by the attack after round 4: with the mix AND the plain hook listed (the form the folder command writes), the delivery check passed a film that holds the plain hook,
    while a render of the same list plays the mix. One rule now answers all four (voice_check.mix_is_listed_for_sum)."""
    rows, wrong = hook_rule_grid()
    assert len(rows) == 18 and not wrong, '\n'.join(wrong)
    both = [r for r in rows if r[1] == r[2] == 'listed with its sum']
    assert both and all(r[3] == 'hook_mix.wav' and r[6] == 'accepts' and r[7] == 'film again' for r in both), both


def hook_table():
    rows, wrong = hook_rule_grid()
    print('| the wavs are in | hook_mix.wav is | hook.wav is | full render plays | draft plays | opening test plays | delivery check, film holds the mix | delivery check, film holds the plain hook |\n|' + '---|' * 8)
    for r in rows: print('| ' + ' | '.join(r) + ' |')
    print(f'\n{len(rows)} states; rows that break the rule (where a render plays a file, the opening plays the same and the delivery check accepts that file only): {len(wrong)}' + ''.join('\n- ' + x for x in wrong))


def test_small_wrong_inputs_of_the_list_and_the_command_are_stops_in_words():
    """rows of the attack after round 4, each a few lines: a folder path of the wrong shape, a list copied from another video, a key written twice, a wav that is a folder,
    a list that is a link, a list that cannot be written, a mix older than its hook, a command with a stray word"""
    import runpy, huggingface_hub
    def command(v, *args):
        with World() as W:
            out = io.StringIO()
            with Patched((huggingface_hub, 'HfApi', lambda: W.api), (C, 'throttled', lambda api: api), (sys, 'argv', ['cloud_tail.py', 'narration', str(v), *map(str, args)])), contextlib.redirect_stdout(out):
                try: runpy.run_path(str(ROOT / 'pipeline/render/cloud_tail.py'), run_name='__main__'); end = ''
                except SystemExit as e: end = str(e.code)
                except Exception as e: end = f'RAISED {type(e).__name__}: {e}'
            return end, out.getvalue(), [p for p in W.api.uploaded if '/voice/' in p]
    # the folder: its shape, and whose it is. Nothing is uploaded in any of them
    for folder, want in (('videos/../other/', 'is not a folder path on the dataset'), ('/videos/x/', 'is not a folder path on the dataset'), (' videos/x/ ', 'is not a folder path on the dataset'), ('videos\\x/', 'is not a folder path on the dataset'),
                         ('videos/another-video/', "is not this video's")):
        v, w, h, b = voiced(); (v / 'media.json').write_text(json.dumps(dict(repo_id='o/d', folder=folder, files={}))); before = (v / 'media.json').read_bytes()
        end, said, up = command(v, h)
        assert end.startswith('NARRATION: ') and want in end and 'Nothing was changed' in end and not up and (v / 'media.json').read_bytes() == before, (folder, end, up)
        lines = [l for l in voice_check.check(v, w, 'render')[1] if l.startswith('FAIL')] if want.endswith("video's") else None
        assert lines is None or all('cloud_tail.py narration' not in l for l in lines), lines      # no stop prints the command that would refuse
    # a key twice: named, never dropped on a write-back
    v, w, h, b = voiced(); (v / 'media.json').write_text('{"repo_id": "o/d", "folder": "videos/%s/", "files": {"visuals/a.png": {"sha256": "1"}}, "files": {}}' % v.name); before = (v / 'media.json').read_bytes()
    end, said, up = command(v, h)
    assert 'names "files" twice' in end and not up and (v / 'media.json').read_bytes() == before, end
    # a wav that is a folder is no narration file: words, at the check and at the command
    v, w, h, b = voiced(); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); b.unlink(); b.mkdir()
    try: got = voice_check.check(v, w, 'render')[1]
    except Exception as e: got = [f'RAISED {type(e).__name__}']
    assert any(l.startswith('FAIL body') for l in got) and not any('RAISED' in l for l in got), got
    end, said, up = command(v, b); assert end.startswith('NARRATION: name each of') and not up, end
    # a list that is a link stays a link, and the file it points to is the one written
    v, w, h, b = voiced(); listed_as(v, {}); real = v.parent / 'the-real-list.json'; shutil.move(v / 'media.json', real); (v / 'media.json').symlink_to(real)
    end, said, up = command(v, h, b)
    assert end == '' and (v / 'media.json').is_symlink() and sorted(json.loads(real.read_text())['files']) == ['voice/body.wav', 'voice/hook.wav'], (end, said)
    # a list that cannot be written after the upload: words that say where things stand
    v, w, h, b = voiced(); listed_as(v, {})
    def cannot(mj, text): raise PermissionError(13, 'Permission denied')
    with Patched((voice_check, 'write_list', cannot)): end, said, up = command(v, h)
    assert end.startswith('NARRATION: the wavs are on the dataset, but') and 'could not be written (PermissionError' in end and 'run the same command again' in end and up, (end, up)
    # the hook voiced again, the mix not made again: the render says so, and so does the command that lists the new hook beside the old mix
    v, w, h, b = voiced(); mix = v / 'voice/hook_mix.wav'; tone(mix, 2.1); listed_as(v, {'voice/hook_mix.wav': entry(mix), 'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    out = io.StringIO()
    with contextlib.redirect_stdout(out): assert voice_check.pick_narration(v, w, 'hook', download=False) == mix
    assert 'WARNING' not in out.getvalue()
    tone(h, 2.05); out = io.StringIO()
    with contextlib.redirect_stdout(out): assert voice_check.pick_narration(v, w, 'hook', download=False) == mix
    assert 'WARNING' in out.getvalue() and 'the mix of the OLD hook' in out.getvalue(), out.getvalue()
    end, said, up = command(v)      # the folder form: the new hook beside the old mix
    assert end == '' and 'WARNING hook.wav is replaced and the listed hook_mix.wav is not' in said, (end, said)
    # a stray word, or a name in capitals: one line, nothing changed
    v, w, h, b = voiced(); listed_as(v, {}); before = (v / 'media.json').read_bytes()
    for args in ((h, 'extra'), (w, h), (str(h).replace('hook.wav', 'HOOK.WAV'),)):
        end, said, up = command(v, *args)
        assert ('usage' in end) == (args[-1] != str(h).replace('hook.wav', 'HOOK.WAV')) and ('name each of' in end) == ('usage' not in end), (args, end[:300])      # a wav named in capitals is told its name, not that it is no wav
        assert end.startswith('NARRATION: ') and 'Nothing was changed' in end and len(end) < 600 and not up and (v / 'media.json').read_bytes() == before, (args, end[:300])


def test_the_prune_tool_writes_the_list_under_the_lock_from_a_fresh_read():
    """every writer of media.json: scripts/media_prune.py wrote back the list it had read before its question and its delete, so what another tool listed meanwhile was dropped"""
    sys.path.insert(0, str(ROOT / 'scripts')); import media_prune
    v, w, h, b = voiced(); listed_as(v, {'previews/old.mp4': dict(sha256='1' * 64), 'voice/body.wav': entry(b)}); mj = v / 'media.json'; stale = json.loads(mj.read_text())

    class Api:
        def create_commit(self, *a, **k):      # while the files are deleted on the dataset, a narration command lists the hook
            m = json.loads(mj.read_text()); m['files']['voice/hook.wav'] = entry(h); mj.write_text(json.dumps(m))
    with Patched((media_prune, 'plan', lambda folder: dict(mj=mj, meta=stale, drop=[('previews/old.mp4', 1)], api=Api(), video=v, base='videos/x/')), (media_prune, 'show', lambda p: None)), contextlib.redirect_stdout(io.StringIO()):
        assert media_prune.main(['apply', str(v), '--yes']) == 0
    assert sorted(listed_files(v)) == ['voice/body.wav', 'voice/hook.wav'], sorted(listed_files(v))


def test_a_render_running_in_another_work_folder_keeps_its_tail_job_and_a_stopped_one_s_is_settled_when_it_has_ended():
    """the builder's own sweep before the last round. (1) The page promises that two renders of one video in two work folders, a chunk filmed again in one, each pay for and record their
    own tail; the settling of a job left out for other inputs stopped the second one and told its owner to abandon the job the first was waiting for. The open record now names the
    render that waits for it, and only a job whose render is gone is settled. (2) What that stop says to do, followed: run the same command after the job has ended; it is booked, and the
    render then launches its own. No command it prints ends a job that is running."""
    for first_render in ('is running', 'is gone', 'its process id now belongs to another process'):
        v, w, h, b = fixture(); other = subprocess.Popen(['sleep', '60'])
        try:
            with World(fail=True, stage='RUNNING') as W:
                killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; r = paidjob.find(tag=first)
                c = (r.get('waiters') or [{}])[0]
                assert c.get('pid') == os.getpid() and c.get('started') and c.get('work') == str(w.resolve()), r.get('waiters')
                if first_render != 'is gone': r['waiters'] = [dict(pid=other.pid, started=CT._proc_started(other.pid) if first_render == 'is running' else '1', work='/another/work')]; paidjob.save(r)
                before = paidjob.find(tag=first); tone(b, 3.02); W.api.fail = False      # a chunk filmed again or a wav voiced again: other inputs, another key
                if first_render == 'is running':
                    W.api.stage = 'COMPLETED'; res, out = W.run(v, w, h, b)
                    assert len(W.api.launched) == 2 and 'is left to that render' in out and first in out and '/another/work' in out and 'abandon' not in out, out[-900:]
                    assert paidjob.find(tag=first) == before and len(W.rows('ACTUAL')) == 1 and len(W.rows('ESTIMATE')) == 2, (paidjob.find(tag=first), W.rows('ACTUAL'))      # the first render's record is not touched: it settles its own
                    continue
                try: W.run(v, w, h, b); end = 'ran'
                except CT.TailFailed as e: end = str(e)
                assert first in end and 'run the same command again after that' in end and 'abandon' not in end and len(W.api.launched) == 1, (first_render, end)
                W.api.stage = 'COMPLETED'; res, out = W.run(v, w, h, b)      # "run the same command again after that"
                assert len(W.api.launched) == 2 and len(W.rows('ESTIMATE')) == 2 and len(W.rows('ACTUAL')) == 2 and not [x for x in paidjob.records('tail', v.name) if x['state'] == 'open'], out[-600:]
        finally: other.kill(); other.wait()


def test_one_odd_listing_after_a_completed_job_is_asked_again_and_a_work_folder_file_of_another_shape_stops_nothing():
    """the builder's own sweep (every hub call by its position x every odd answer; every file the client reads x a wrong shape). A job that ended COMPLETED uploads its result last:
    ONE 404 or one empty listing right after it closed the paid run as 'made nothing' and told the owner to fix a cause that was not there."""
    class EntryNotFoundError(Exception): pass
    for odd in ('a 404', 'an empty listing'):
        v, w, h, b = fixture()
        with World() as W:
            real = W.api.list_repo_tree; n = [0]

            def once(*a, **k):
                if W.api.launched: n[0] += 1
                if n[0] == 1 and odd == 'a 404': raise EntryNotFoundError('404 Client Error')
                return [] if n[0] == 1 else real(*a, **k)
            W.api.list_repo_tree = once; res, out = must('a run whose result is listed late', lambda: W.run(v, w, h, b)); rec = paidjob.records('tail', v.name)[0]
            assert res['rc'] is not None and len(W.api.launched) == 1 and rec['state'] == 'closed' and rec['stage'] == 'COMPLETED' and rec['fetched'] is True and len(W.rows('ACTUAL')) == 1, (odd, rec)
    v, w, h, b = fixture()
    with World(fail=True, stage='COMPLETED') as W:      # a job that COMPLETED and really made no result: said after RESULT_LOOKS looks, not asked for ever
        real = W.api.list_repo_tree; n = [0]

        def count(*a, **k):
            n[0] += bool(W.api.launched); return real(*a, **k)
        W.api.list_repo_tree = count
        with contextlib.redirect_stdout(io.StringIO()):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); end = 'ran'
            except CT.TailFailed as e: end = str(e)
        assert 'without a result' in end and 'job tail000000000001 ended' in end and CT.RESULT_LOOKS <= n[0] <= CT.RESULT_LOOKS + 1, (end[:200], n)      # + the one look for a first version
        r = paidjob.records('tail', v.name)[0]      # not seeing the result of a COMPLETED job is no answer: the run stays open, and only the named switch pays again
        assert r['state'] == 'open' and r['stage'] == 'COMPLETED' and 'YS_TAIL_AGAIN=1' in end and 'run the same command again' in end, (r, end)
        end2, out = ends(W, v, w, h, b)
        assert 'ended COMPLETED' in end2 and len(W.api.launched) == 1, (end2[:300], len(W.api.launched))
        W.api.fail = False
        with Patched((os, 'environ', dict(os.environ, YS_TAIL_AGAIN='1'))): end3, out = ends(W, v, w, h, b)
        assert end3 == 'ran' and len(W.api.launched) == 2 and len(W.rows('ACTUAL')) == 2 and not [x for x in paidjob.records('tail', v.name) if x['state'] == 'open'], (end3[:300], out[-600:])
    # the work folder's own files in another shape than the client writes: they name no render, and nothing stops for them
    v, w, h, b = fixture()
    with World() as W:
        res, out = W.run(v, w, h, b)
        for text in ('[]', '7', '"text"', '{"key": 7}', '{half'):
            (w / 'cloud_tail.json').write_text(text); (w / 'phone-720p.mp4').unlink(missing_ok=True)
            must(f'the first version beside a cloud_tail.json of {text}', lambda: CT.fetch(W.api, w, dict(res), CT.FIRST)); assert (w / 'phone-720p.mp4').is_file(), text
        (w / C.HISTORY).write_text(json.dumps(['text', 7, None, {'tag': 7}, {'tag': 'film-run-1'}, {'no': 'tag'}])); (w / C.STATE).write_text('"text"')
        assert must('film-run files of another shape', lambda: CT.work_tags(w)) == ['film-run-1'], CT.work_tags(w)
        (w / 'cloud_tail.json').write_text('[]'); res2, out = W.run(v, w, h, b); assert len(W.api.launched) == 1 and res2['rc'] == res['rc']


def test_deliver_and_the_prune_tool_read_the_list_through_the_one_reader_and_say_where_things_stand():
    """the builder's own sweep, siblings of the key written twice: scripts/deliver.py read the list with a plain JSON read and wrote it back, so the first of two "files" objects
    (with every entry in it) was dropped without a word; scripts/media_prune.py ended in a traceback when the list changed shape while it deleted"""
    import deliver
    sys.path.insert(0, str(ROOT / 'scripts')); import media_prune
    twice = '{"repo_id": "o/d", "folder": "videos/x/", "files": {"voice/hook.wav": {"sha256": "1"}}, "files": {}}'
    v, w, h, b = fixture(); cut = pathlib.Path(tempfile.mkdtemp()) / 'notes.md'; cut.write_text('notes'); mj = v / 'media.json'; sent = []
    mj.write_text(twice); rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=lambda *a: sent.append(a))
    assert rc == 2 and lines[0].startswith('deliver: ') and 'names "files" twice' in lines[0] and 'Nothing was uploaded' in lines[0] and not sent and mj.read_text() == twice, (rc, lines)
    mj.write_text(json.dumps(dict(folder='videos/x/', files={})))      # written so while the cut is uploaded
    rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=lambda *a: mj.write_text(twice))
    assert rc == 1 and 'is uploaded' in lines[0] and 'names "files" twice' in lines[0] and 'NOT listed' in lines[0] and mj.read_text() == twice, (rc, lines)
    for bad in (twice, json.dumps(dict(folder='videos/x/', files=[])), '{half', '[]'):
        mj.write_text(json.dumps(dict(repo_id='o/d', folder='videos/x/', files={'previews/old.mp4': dict(sha256='1' * 64)}))); stale = json.loads(mj.read_text())

        class Api:
            def create_commit(self, *a, **k): mj.write_text(bad)      # the list changes while the files are deleted on the dataset
        out = io.StringIO()
        with Patched((media_prune, 'plan', lambda folder: dict(mj=mj, meta=stale, drop=[('previews/old.mp4', 1)], api=Api(), video=v, base='videos/x/')), (media_prune, 'show', lambda p: None)), contextlib.redirect_stdout(out):
            try: rc = media_prune.main(['apply', str(v), '--yes'])
            except BaseException as e: rc = f'RAISED {type(e).__name__}: {e}'
        assert rc == 1 and '1 files were deleted on the dataset' in out.getvalue() and 'NOT removed' in out.getvalue() and 'previews/old.mp4' in out.getvalue() and mj.read_text() == bad, (bad, rc, out.getvalue())


def test_each_way_forward_a_new_stop_prints_is_followed_once():
    """the builder's own sweep: every line of this round that tells the owner what to do next, done once as printed, to see that the stop is then gone"""
    import runpy, huggingface_hub, deliver

    def narrate(W, v, *args):
        out = io.StringIO()
        with Patched((huggingface_hub, 'HfApi', lambda: W.api), (C, 'throttled', lambda api: api), (sys, 'argv', ['cloud_tail.py', 'narration', str(v), *map(str, args)])), contextlib.redirect_stdout(out):
            try: runpy.run_path(str(ROOT / 'pipeline/render/cloud_tail.py'), run_name='__main__'); end = ''
            except SystemExit as e: end = str(e.code)
        return end, out.getvalue()

    class NotFound(Exception):
        def __init__(self): super().__init__('404 Client Error: Not Found'); self.response = type('R', (), {'status_code': 404})()
    # one 404 for a running job's stage: the job is waited for, and the stop at the end of the wait says "run the same command again to go on waiting, or: python3 pipeline/paidjob.py abandon <run>"
    for way in ('the same command again', 'the printed abandon command'):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            key = killed_after_launch(W, v, w, h, b); real = W.api.inspect_job; n = [0]

            def once(**k):
                n[0] += 1
                if n[0] == 1: raise NotFound()
                return real(**k)
            W.api.inspect_job = once
            end, _ = ends(W, v, w, h, b)
            said_ = re.search(r'run the same command again to go on waiting, or: python3 pipeline/paidjob\.py abandon (\S+)', end)
            assert said_ and len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and not W.rows('ACTUAL'), end
            W.api.fail = False
            if way == 'the same command again':
                W.api.stage = 'COMPLETED'; W.api.run_job_body(key); launches, rows = 1, 1
            else:
                cancelled = cancels(W)      # the job is still running: the printed command ends nothing, and the job's own end is waited for
                with contextlib.redirect_stdout(io.StringIO()): assert paidjob.abandon(W.api, said_.group(1)) == 1 and not cancelled
                W.api.stage = 'COMPLETED'; W.api.run_job_body(key); launches, rows = 1, 1
            end, out = ends(W, v, w, h, b)
            assert end == 'ran' and len(W.api.launched) == launches and len(W.rows('ESTIMATE')) == rows and len(W.rows('ACTUAL')) == rows, (way, end, len(W.api.launched), W.rows('ACTUAL'))
            assert not [r for r in paidjob.records('tail', v.name) if r['state'] == 'open']
    # the master command after a hub failure: "run the same command again when the hub answers"
    v, w, h, b = fixture()
    with World() as W:
        res, out = W.run(v, w, h, b); real = W.api.hf_hub_download

        def down(*a, **k): raise ConnectionError('Connection refused')
        W.api.hf_hub_download = down
        try: CT.fetch_master(w, W.api); end = 'went on'
        except SystemExit as e: end = str(e.code)
        assert end.startswith('MASTER: ') and 'run the same command again when the hub answers' in end and not (w / 'master-1080p.mp4').exists(), end
        W.api.hf_hub_download = real; got = CT.fetch_master(w, W.api)
        assert got == w / 'master-1080p.mp4' and CT.sha256(got) == res['outputs']['master-1080p.mp4']['sha256']
    # deliver.py after a failed upload: "run the same command again when the hub answers"
    v, w, h, b = fixture(); cut = pathlib.Path(tempfile.mkdtemp()) / 'notes.md'; cut.write_text('notes'); sent = []
    def refuse(*a): raise TimeoutError('The read operation timed out')
    rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=refuse); assert rc == 1 and 'run the same command again when the hub answers' in lines[0], lines
    rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=lambda *a: sent.append(a)); assert rc == 0 and len(sent) == 1 and 'previews/full-v3-notes.md' in listed_files(v), (rc, lines)
    # the list could not be written after the upload: "make the video folder writable and run the same command again (nothing is uploaded twice)"
    v, w, h, b = voiced(); listed_as(v, {})
    with World() as W:
        def cannot(mj, text): raise PermissionError(13, 'Permission denied')
        with Patched((voice_check, 'write_list', cannot)): end, said = narrate(W, v, h, b)
        sent = list(W.api.uploaded); assert 'make the video folder writable and run the same command again (nothing is uploaded twice)' in end and len(sent) == 2 and not listed_files(v), (end, sent)
        end, said = narrate(W, v, h, b); assert end == '' and W.api.uploaded == sent and sorted(listed_files(v)) == ['voice/body.wav', 'voice/hook.wav'], (end, said, W.api.uploaded)
        assert [l for l in voice_check.check(v, w, 'render')[1] if l.startswith('FAIL')] == []
    # a folder of another video, of another shape, a key written twice: the line names what to set; set as said, the same command lists
    for text in ('{"repo_id": "o/d", "folder": "videos/another-video/", "files": {}}', '{"repo_id": "o/d", "folder": "/videos/x/", "files": {}}', '{"repo_id": "o/d", "folder": "videos/NAME/", "files": {}, "files": {}}'):
        v, w, h, b = voiced(); (v / 'media.json').write_text(text.replace('NAME', v.name))
        with World() as W:
            end, said = narrate(W, v, h, b); assert end.startswith('NARRATION: ') and 'run this again' in end and not W.api.uploaded, end
            want = re.search(r'Set "folder" to "([^"]+)"|Set it to "videos/<the video folder name>/"', end)
            assert want or 'keep one' in end, end
            (v / 'media.json').write_text(json.dumps(dict(repo_id='o/d', folder=(want.group(1) if want and want.group(1) else f'videos/{v.name}/'), files={})))
            end, said = narrate(W, v, h, b); assert end == '' and sorted(listed_files(v)) == ['voice/body.wav', 'voice/hook.wav'], (text, end, said)
    # the hook voiced again under an old mix: "Make the mix again from the new hook and list both": done, the warning is gone at the render and at the command
    v, w, h, b = voiced(); mix = v / 'voice/hook_mix.wav'; tone(mix, 2.1); listed_as(v, {'voice/hook_mix.wav': entry(mix), 'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    tone(h, 2.05); out = io.StringIO()
    with contextlib.redirect_stdout(out): voice_check.pick_narration(v, w, 'hook', download=False)
    assert 'Make the mix again from the new hook and list both' in out.getvalue(), out.getvalue()
    tone(mix, 2.06)
    with World() as W: end, said = narrate(W, v, mix, h)
    out = io.StringIO()
    with contextlib.redirect_stdout(out): got = voice_check.pick_narration(v, w, 'hook', download=False)
    assert end == '' and 'WARNING' not in said and got == mix and 'WARNING' not in out.getvalue() and voice_check.not_the_listed(v, mix) is None, (end, said, out.getvalue())
    # the delivery check on a film that holds the plain hook of a voice whose mix is listed: "(if this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json and run this check again)"
    v, w, h, b = voiced(); mix = v / 'voice/hook_mix.wav'; tone(mix, 2.1); listed_as(v, {'voice/hook_mix.wav': entry(mix), 'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    nr = {'file': 'hook.wav', 'sha256': CT.sha256(h), 'from': 'x'}; line = voice_check.film_narration(v, w / 'film.mp4', 'hook', nr)
    assert line and 'delete the voice/hook_mix.wav entry from media.json and run this check again' in line, line
    listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); assert voice_check.film_narration(v, w / 'film.mp4', 'hook', nr) is None


def hub_failures():
    """three ways the hub fails a call: no connection, no answer in time, an answer with a 5xx status"""
    class Http(Exception):
        def __init__(self, status): super().__init__(f'{status} Server Error: Service Unavailable for url: https://huggingface.co/api/x'); self.response = type('R', (), {'status_code': status})()
    return [ConnectionError('Connection refused'), TimeoutError('The read operation timed out'), Http(503)]


def test_a_hub_that_cannot_be_reached_stops_the_narration_command_in_words_and_changes_nothing():
    """the command a stop prints must never end in the hub library's traceback: both of its hub calls, three kinds of failure each"""
    import runpy, shlex, huggingface_hub
    for where in ('get_paths_info', 'create_commit'):
        for err in hub_failures():
            v, w, h, b = voiced(); listed_as(v, {'visuals/pic.png': dict(sha256='7' * 64)}); before = (v / 'media.json').read_bytes(); kind = type(err).__name__
            with World() as W:
                def down(*a, _e=err, **k): raise _e
                setattr(W.api, where, down); out = io.StringIO()
                with Patched((huggingface_hub, 'HfApi', lambda: W.api), (C, 'throttled', lambda api: api), (sys, 'argv', ['cloud_tail.py', 'narration', str(v), str(h), str(b)])), contextlib.redirect_stdout(out):
                    try: runpy.run_path(str(ROOT / 'pipeline/render/cloud_tail.py'), run_name='__main__'); end = 'the command went on'
                    except SystemExit as e: end = str(e.code)
                    except Exception as e: end = f'RAISED {type(e).__name__}: {e}'      # what a person would see as a traceback
                assert end.startswith('NARRATION: ') and kind in end and 'media.json is unchanged' in end and 'run the same command again when the hub answers' in end, (where, kind, end)
                assert ('nothing was uploaded' in end) == (where == 'get_paths_info') and ('HTTP 503' in end) == (kind == 'Http'), (where, kind, end)      # after a failed upload the line does not claim more than is known
                assert (v / 'media.json').read_bytes() == before and not [p for p in W.api.uploaded if '/voice/' in p] and 'narration listed' not in out.getvalue(), (where, kind, W.api.uploaded, out.getvalue())
    # the same command again, the hub answering: it lists, and sends each file once
    with World() as W:
        said = follow('x python3 pipeline/render/cloud_tail.py narration ' + ' '.join(shlex.quote(str(x)) for x in (v, h, b)) + '  ', W)
        assert 'narration listed' in said and sorted(k for k in listed_files(v) if k.startswith('voice/')) == ['voice/body.wav', 'voice/hook.wav'], said


def test_a_hub_that_cannot_be_reached_stops_the_master_command_and_deliver_in_words():
    import deliver
    # the master of a finished cloud render: fetched, or a stop that says nothing in the work folder was changed
    for err in hub_failures():
        w = pathlib.Path(tempfile.mkdtemp()); (w / 'cloud_tail.json').write_text(json.dumps(dict(key='k' * 16, outputs={'master-1080p.mp4': dict(sha256='5' * 64)})))
        class Api:
            def hf_hub_download(self, *a, _e=err, **k): raise _e
        try: CT.fetch_master(w, Api()); end = 'went on'
        except SystemExit as e: end = str(e.code)
        except Exception as e: end = f'RAISED {type(e).__name__}: {e}'
        assert end.startswith('MASTER: ') and type(err).__name__ in end and 'run the same command again when the hub answers' in end and not (w / 'master-1080p.mp4').exists(), end
    for text in (None, '', '{}', json.dumps(dict(key='k', outputs={})), '[]'):      # no finished cloud render in that folder
        w = pathlib.Path(tempfile.mkdtemp())
        if text is not None: (w / 'cloud_tail.json').write_text(text)
        try: CT.fetch_master(w, None); end = 'went on'
        except SystemExit as e: end = str(e.code)
        except Exception as e: end = f'RAISED {type(e).__name__}: {e}'
        assert end.startswith('MASTER: ') and 'Nothing was fetched' in end, (text, end)
    # deliver.py: the upload of a cut fails: words, the list unchanged, the delivery check not run
    for err in hub_failures():
        v, w, h, b = fixture(); cut = pathlib.Path(tempfile.mkdtemp()) / 'notes.md'; cut.write_text('notes'); before = (v / 'media.json').read_bytes(); ran = []
        def upload(local, repo, remote, _e=err): raise _e
        try: rc, lines = deliver.deliver(v, cut, 'full-v3-notes.md', upload=upload, pre=lambda *a: ran.append(a) or (0, ''))
        except Exception as e: rc, lines = 'RAISED', [f'{type(e).__name__}: {e}']
        assert rc == 1 and lines[0].startswith('deliver: the upload of full-v3-notes.md') and type(err).__name__ in lines[0] and 'media.json is unchanged' in lines[0] and 'run the same command again' in lines[0], (rc, lines)
        assert (v / 'media.json').read_bytes() == before and not ran, lines


def test_deliver_keeps_an_entry_added_while_it_uploads():
    import deliver
    v, w, h, b = fixture()
    cut = pathlib.Path(tempfile.mkdtemp()) / 'notes.md'; cut.write_text('notes')

    def upload(local, repo, remote):
        m = json.loads((v / 'media.json').read_text()); m['files']['voice/hook.wav'] = dict(sha256='aa', size=1); (v / 'media.json').write_text(json.dumps(m))      # the narration command finishes meanwhile
    rc, lines = must('a delivery while the narration command writes the list', lambda: deliver.deliver(v, cut, 'full-v3-notes.md', upload=upload))
    assert rc == 0 and sorted(json.loads((v / 'media.json').read_text())['files']) == ['previews/full-v3-notes.md', 'voice/hook.wav'], (rc, lines)
    # a media.json typed wrongly by hand, or one that becomes unreadable while the cut is uploaded: words and nothing uploaded, or words that say it is uploaded and not listed. Never a traceback
    sent = []
    for text in ('', '[]', '7', json.dumps(dict(folder=7, files={})), json.dumps(dict(folder='videos/x/', repo_id=7, files={})), json.dumps(dict(folder='videos/x/', files=[])), json.dumps(dict(folder='videos/x/', files={'previews/full-v4-notes.md': 'a string'}))):
        (v / 'media.json').write_text(text)
        try: rc, lines = deliver.deliver(v, cut, 'full-v4-notes.md', upload=lambda *a: sent.append(a))
        except BaseException as e: rc, lines = 'RAISED', [f'{type(e).__name__}: {e}']
        assert rc == 2 and lines[0].startswith('deliver: ') and not sent, (text, rc, lines)

    def spoil(local, repo, remote): (v / 'media.json').write_text('{half')
    (v / 'media.json').write_text(json.dumps(dict(folder='videos/x/', files={})))
    try: rc, lines = deliver.deliver(v, cut, 'full-v4-notes.md', upload=spoil)
    except BaseException as e: rc, lines = 'RAISED', [f'{type(e).__name__}: {e}']
    assert rc == 1 and 'is uploaded' in lines[0] and 'NOT listed' in lines[0] and 'run the same command again' in lines[0], (rc, lines)


def test_refused_input_downloads_leave_the_commits_their_waits():
    v, w, h, b = fixture()
    with World() as W:
        with Patched((os, 'environ', dict(os.environ, FAKE_429='1', FAKE_429_DL='1'))): res, out = W.run(v, w, h, b)
        assert res['rc'] == 1 and all(f'({n} of {CT.JOB_LIMIT_TRIES})' in W.api.log for n in (1, 2, 3)) and f'(4 of {CT.JOB_LIMIT_TRIES})' not in W.api.log, W.api.log[:3000]


def test_the_pace_alone_fails_the_first_version():
    for pace, rc in (('pass', 0), ('fail', 1)):
        v, w, h, b = fixture()
        (v / 'visuals/hook_page.py').write_text('NUMBER_HOLDS = []\n')
        with World() as W:
            with Patched((os, 'environ', dict(os.environ, FAKE_PACE=pace))): res, out = W.run(v, w, h, b)
            first = json.loads((W.d / f"hub/tail/{res['key']}/first.json").read_text())['rc']
            assert res['rc'] == rc == first and f'PACE: {pace}' in out, (pace, res['rc'], first, W.api.log[-2000:])


def test_a_hub_error_whose_text_holds_404_does_not_disown_a_running_job():
    """first counted review, the money part: one failed poll closed the record DELETED, and the next call paid for a second job"""
    def answered(code, text):
        e = RuntimeError(text)
        if code: e.response = types.SimpleNamespace(status_code=code)
        return e
    for code, text, want in ((503, '503 Server Error for url .../jobs/x404y', 'UNKNOWN'), (None, '404 Client Error', 'UNKNOWN'), (404, 'gone', 'DELETED'), (500, '404', 'UNKNOWN')):
        class A:
            def inspect_job(self, *, job_id): raise answered(code, text)
        assert paidjob.inspect_stage(A(), 'j') == want, (code, text)
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.inspect_job; polls = []

        def once(**k):
            polls.append(1)
            if len(polls) == 1: raise answered(503, '503 Server Error (Request ID: Root=1-4040)')
            W.api.stage = 'COMPLETED'; return real(**k)
        W.api.inspect_job = once
        res, out = W.run(v, w, h, b)
        assert res['rc'] == 1 and len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1 and 'DELETED' not in out, out[-1500:]


def test_everything_a_result_lists_is_on_the_hub_when_the_first_version_commit_failed_and_the_upload_copy_was_kept():
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b); hub = W.d / f"hub/tail/{res['key']}"
        for n in ('result.json', 'phone-720p.mp4', 'first.json'): (hub / n).unlink()
        (w / 'phone-720p.mp4').unlink()
        with Patched((os, 'environ', dict(os.environ, FAKE_FIRST_FAIL='1', YS_TAIL_AGAIN='1'))): res2, _ = must('the second job beside a kept upload copy', lambda: W.run(v, w, h, b))
        assert all((hub / n).exists() for n in res2['outputs']) and (hub / 'first.json').exists()


def test_a_first_json_that_lists_no_phone_copy_is_not_a_first_version():
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.run_job_body

        def thin(key):
            real(key); hub = W.d / f'hub/tail/{key}'; d = json.loads((hub / 'first.json').read_text())
            d['outputs'] = {'master-1080p.mp4': d['outputs']['master-1080p.mp4']}; (hub / 'first.json').write_text(json.dumps(d)); (hub / 'result.json').unlink()
        W.api.run_job_body = thin; (w / 'phone-720p.mp4').write_bytes(b'the phone copy of an earlier render'); naps = []

        def nap(s):
            naps.append(s)
            if len(naps) == 3: W.api.stage = 'ERROR'
        out = io.StringIO()
        with Patched((CT, '_sleep', nap)), contextlib.redirect_stdout(out):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed: pass
        assert 'FIRST VERSION READY' not in out.getvalue()
        # the stop is the fetch's own, in words that name the film the job did not make. Without that guard the line after it (the record takes the phone copy's sum from first.json)
        # would stop the same case by accident, with a KeyError, and the old phone copy would be one line from being called this job's first version
        assert 'the job made no phone-720p.mp4' in out.getvalue() and 'KeyError' not in out.getvalue(), out.getvalue()[-900:]


def test_a_job_that_dies_between_two_polls_still_hands_over_its_first_version():
    v, w, h, b = fixture()
    with World(stage='ERROR') as W:
        real = W.api.run_job_body

        def died(key): real(key); (W.d / f'hub/tail/{key}/result.json').unlink()
        W.api.run_job_body = died; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed as e: msg = str(e)
        assert 'FIRST VERSION READY' in out.getvalue() and (w / 'phone-720p.mp4').exists() and 'The first version (phone copy and checks) is in the work folder' in msg, msg
        assert 'The job has ended: the upload copy was not fetched.' in out.getvalue() and 'Still waiting for the upload copy' not in out.getvalue(), out.getvalue()[-1500:]
    v, w, h, b = fixture()
    with World(stage='ERROR') as W:
        real = W.api.run_job_body

        def died_too(key): real(key); (W.d / f'hub/tail/{key}/result.json').unlink()

        def away(repo, path, **k):
            if path.endswith('first.json'): raise OSError('the hub is away')
            return W.api.hf_hub_download(repo, path, **k)
        W.api.run_job_body = died_too; out = io.StringIO()
        with Patched((C, '_hf_download', away)), contextlib.redirect_stdout(out):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed: pass
        assert 'could not be fetched yet (OSError' in out.getvalue() and 'trying again' not in out.getvalue(), out.getvalue()[-1500:]
    v, w, h, b = fixture()
    with World() as W:      # the hub says COMPLETED, the first version is there, the result is not: the run stays open and nothing more is waited for in this call
        real = W.api.run_job_body

        def lost(key): real(key); (W.d / f'hub/tail/{key}/result.json').unlink()
        W.api.run_job_body = lost; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed: pass
        assert 'The job has ended: the upload copy was not fetched.' in out.getvalue() and 'Still waiting for the upload copy' not in out.getvalue(), out.getvalue()[-1500:]
        rec = paidjob.records('tail', v.name)[0]; said_ = io.StringIO(); (w / 'phone-720p.mp4').unlink()      # the record closed by ANOTHER process, under a stage that is no job stage: that job is over too
        watch, _ = CT.watcher(W.api, v, w, rec['key'], {'hook': h, 'body': b})
        with contextlib.redirect_stdout(said_): watch(dict(rec, state='closed', stage='NO_OUTPUT'), 0)
        assert 'The job has ended: the upload copy was not fetched.' in said_.getvalue() and 'Still waiting' not in said_.getvalue(), said_.getvalue()[-900:]


def test_a_refused_listing_in_the_job_is_tried_again():
    v, w, h, b = fixture()
    with World() as W:
        with Patched((os, 'environ', dict(os.environ, FAKE_429_TREE='1'))): res, _ = W.run(v, w, h, b)
        assert res['rc'] == 1 and 'retry the output folder' in W.api.log, W.api.log[-2000:]


def test_the_job_may_run_no_longer_than_the_money_guard_priced():
    v, w, h, b = fixture()
    with World() as W:
        W.run(v, w, h, b); rec = paidjob.records('tail', v.name)[0]
        assert W.api.launched[0]['timeout'] == rec['timeout'] and abs(rec['worst'] - rec['timeout'] / 3600 * rec['price_h']) < 1e-3, rec


def test_a_local_narration_that_is_not_the_listed_one_is_said_before_filming_and_stops_a_full_render():
    """first counted review, the narration part: the local file went into the film and the only word came after the paid job, as 'not listed'"""
    v, w, h, b = fixture()
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(t0=0, dur=2.0, text='a')])); (v / 'voice/body_sentences.json').write_text(json.dumps([dict(t0=0, dur=3.0, text='b')]))
    mix = h.with_name('hook_mix.wav'); tone(mix, 2)
    with World() as W:
        out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.publish_narration(W.api, v, [mix, b])
        assert 'REPLACES' not in out.getvalue()      # a first listing replaces nothing
        ok, lines = voice_check.check(v, w, 'render'); assert ok, lines
        listed = CT.sha256(b); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=880:r=48000:d=3', '-c:a', 'pcm_s16le', str(b)], check=True)      # another body of the same length
        ok, lines = voice_check.check(v, w, 'render'); said = [l for l in lines if 'NOT the body.wav media.json lists' in l]
        assert not ok and len(said) == 1 and said[0].startswith('FAIL body') and listed[:12] in said[0] and 'cloud_tail.py narration' in said[0], lines
        ok, lines = voice_check.check(v, w, 'opening'); assert ok and any(l.startswith('WARN body') for l in lines), lines      # an opening test goes on, and says it
        _, text = W.run(v, w, mix, b); assert 'names no sha256 of this narration (body.wav)' in text, text[-600:]      # the render's own note still names the file
        out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.publish_narration(W.api, v, [mix, b])
        assert f'body.wav REPLACES the listed one (sha256 {listed[:12]}' in out.getvalue(), out.getvalue()
        ok, lines = voice_check.check(v, w, 'render'); assert ok, lines
        good = mix.read_bytes(); tone(mix, 2.2)      # another mix in the video folder
        ok, lines = voice_check.check(v, w, 'render'); assert not ok and any(l.startswith('FAIL hook') and 'NOT the hook_mix.wav' in l for l in lines), lines
        mix.write_bytes(good)
        # the listed voice's plain hook in the video folder, another mix in the work folder: the listed mix is fetched, the other one never stands in
        fresh = pathlib.Path(tempfile.mkdtemp()) / v.name; (fresh / 'voice').mkdir(parents=True); shutil.copy(v / 'media.json', fresh / 'media.json'); shutil.copy(h, fresh / 'voice/hook.wav')
        work = pathlib.Path(tempfile.mkdtemp()); (work / 'voice').mkdir(); tone(work / 'voice/hook_mix.wav', 2.5)
        import huggingface_hub
        said = io.StringIO()
        with Patched((huggingface_hub, 'hf_hub_download', lambda repo, path, repo_type=None, local_dir=None: W.api.hf_hub_download(repo, path, local_dir=local_dir))), contextlib.redirect_stdout(said):
            got = voice_check.pick_narration(fresh, work, 'hook'); assert CT.sha256(got) == CT.sha256(mix) and got != work / 'voice/hook_mix.wav', got
        assert f"{fresh / 'voice/hook.wav'} is not used" in said.getvalue() and f"{work / 'voice/hook_mix.wav'} is not used" in said.getvalue(), said.getvalue()
        ok, lines = voice_check.check(fresh, work, 'render'); assert not ok and any('hook.wav is here, but media.json lists hook_mix.wav' in l for l in lines), lines      # the gate gives the true reason
        (fresh / 'media.json').write_text('{half')      # an unreadable list is a stop, never 'no mix is listed'
        for part in ('hook', 'body'):
            try: voice_check.pick_narration(fresh, None, part); assert False, 'went on under an unreadable media.json'
            except SystemExit as e: assert 'cannot be read' in str(e)
        try: voice_check.not_the_listed(fresh, fresh / 'voice/hook.wav'); assert False
        except SystemExit as e: assert 'cannot be read' in str(e)


def test_a_listed_mix_that_names_no_bytes_is_refused_by_name():
    v, w, h, b = fixture()
    for files in ({'voice/hook_mix.wav': 'the mix'}, {'voice/hook_mix.wav': {'sha256': 'aa'}, 'voice/hook.wav': 'the hook'}, {'voice/hook_mix.wav': {'what': 'no sum'}}):
        m = json.loads((v / 'media.json').read_text()); m['files'] = files; (v / 'media.json').write_text(json.dumps(m))
        for where in (v, pathlib.Path(tempfile.mkdtemp())):      # with a plain hook on this machine, and with none (it would be fetched past the unnamed mix)
            if where != v: shutil.copy(v / 'media.json', where / 'media.json')
            try: voice_check.pick_narration(where, None, 'hook', download=False); assert False, (files, where)
            except SystemExit as e: assert 'without a sha256' in str(e) and 'no command can name' in str(e) and 'cloud_tail.py narration' not in str(e), e      # the mix is not on disk
    m['files'] = {'voice/hook.wav': 'the hook', 'voice/body.wav': 'the body'}; (v / 'media.json').write_text(json.dumps(m))      # no mix: strings are still read (the Buffett video)
    assert voice_check.pick_narration(v, w, 'hook', download=False) == h


def follow(message, W):
    """run the command a refusal names, as printed: the real `narration` command of cloud_tail.py on the fake hub -> what it said"""
    import huggingface_hub, runpy, shlex
    words = shlex.split(message[message.index('python3 pipeline/render/cloud_tail.py narration'):].split('  ')[0])
    out = io.StringIO()
    with Patched((huggingface_hub, 'HfApi', lambda: W.api), (C, 'throttled', lambda api: api), (sys, 'argv', words[1:])), contextlib.redirect_stdout(out):
        try: runpy.run_path(str(ROOT / words[1]), run_name='__main__')
        except SystemExit as e: raise AssertionError(f'the printed command stopped: {e}')      # a failed test, never an exit of the test run
    return out.getvalue()


def voiced():
    v, w, h, b = fixture()
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(t0=0, dur=2.0, text='a')])); (v / 'voice/body_sentences.json').write_text(json.dumps([dict(t0=0, dur=3.0, text='b')]))
    return v, w, h, b


def listed_as(v, files):
    m = json.loads((v / 'media.json').read_text()); m['files'] = files; (v / 'media.json').write_text(json.dumps(m))


def entry(f): return dict(sha256=CT.sha256(f), size=f.stat().st_size)


# ---------- every stop or FAIL line that names a remedy, in every form that can print it: the PRINTED command is run and the same check asked again ----------
def narration_args(line):
    """-> the file arguments of the command the line prints, or None when it prints none"""
    if 'cloud_tail.py narration' not in line: return None
    return shlex.split(line[line.index('python3 pipeline/render/cloud_tail.py narration'):].split('  ')[0])[4:]


def listed_files(v): return json.loads((v / 'media.json').read_text())['files'] if (v / 'media.json').exists() else {}


def usable(e):
    """the sha256 an entry of the list names: 64 lower-case hex characters inside an object, else None"""
    s = e.get('sha256') if isinstance(e, dict) else None
    return s if isinstance(s, str) and re.fullmatch('[0-9a-f]{64}', s) else None


def said(line):
    """what a printed line SAYS its command does to the list -> (lists, REPLACES, REMOVES): three sets of entries"""
    clause = line[line.index(voice_check.NARRATION_CMD):].split('  ', 1)[1]

    def names(lead):
        m = re.search(lead + r' ([\w.]+(?: and [\w.]+)*)', clause); return {'voice/' + n for n in m.group(1).split(' and ')} if m else set()
    return names('it lists'), names('it REPLACES the listed'), set(re.findall(r'it REMOVES (voice/[\w.]+) from the list', clause))


def did(before, after):
    """what the command DID to the list -> (listed, replaced, removed, other). other: any further change (an entry rewritten around the same sum, or a sum lost)"""
    listed = {k for k in after if usable(after[k]) and not usable(before.get(k))}
    replaced = {k for k in after if usable(after[k]) and usable(before.get(k)) and usable(after[k]) != usable(before[k])}
    removed = set(before) - set(after)
    return listed, replaced, removed, {k for k in after if after[k] != before.get(k)} - listed - replaced


def remedy_case(c, v, w, h, b):
    """one row: -> (the state, what is in use, how the stops are asked)"""
    mix = v / 'voice/hook_mix.wav'; run = w / 'voice'; run.mkdir(exist_ok=True)
    got = w / 'hf' / v.name / 'voice'      # a fetched copy
    def renders(hook, body): return lambda: [l for l in voice_check.check(v, w, 'render', hook=hook, body=body)[1] if l.startswith('FAIL')]
    def refusal(part='hook'):
        def ask():
            try: voice_check.pick_narration(v, w, part, download=False); return []
            except SystemExit as e: return [str(e)]
        return ask
    def film(files):      # the delivery check, on what the film records
        rec = voice_check.write_record(w / 'hook_v.mp4', v, 'render', files, w)
        def ask():
            n = json.loads(rec.read_text())['narration']
            return [x for x in (voice_check.film_narration(v, w / 'hook_v.mp4', p, n[p]) for p in sorted(n)) if x]
        return ask
    def move(src, d): d.mkdir(parents=True, exist_ok=True); shutil.move(src, d / src.name); return d / src.name
    def other(path, seconds=None): tone(path, seconds or (3.05 if path.name == 'body.wav' else 2.1)); return path      # other bytes, a length the timings still accept
    good = {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}
    strings = {'voice/hook.wav': 'the hook', 'voice/body.wav': 'the body'}
    if c in TYPED_SUMS:      # fourth counted round: the printed command crashed on a sum that is not text ('int' object is not subscriptable)
        listed_as(v, {'voice/hook.wav': {'sha256': TYPED_SUMS[c], 'size': 1}, 'voice/body.wav': {'sha256': TYPED_SUMS[c]}}); return renders(h, b), [h, b], ('without a usable sha256', 'it lists')
    if c == 'a new plain hook under a listed mix: the line says REPLACES and REMOVES':      # fourth counted round: the command took the mix off the list and its line said only REPLACES
        listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64, size=5), 'voice/hook.wav': dict(sha256='2' * 64, size=5), 'voice/body.wav': entry(b), 'visuals/pic.png': 'a picture'})
        return renders(h, b), [h], ('it REPLACES the listed hook.wav; it REMOVES voice/hook_mix.wav from the list', 'the film plays the plain hook until a new mix is made and listed', 'add that hook_mix.wav to this command instead')
    if c == 'a new plain hook and a new body under a listed voice with no mix: REPLACES, nothing removed':
        listed_as(v, {'voice/hook.wav': dict(sha256='2' * 64), 'voice/body.wav': dict(sha256='3' * 64)}); return renders(h, b), [h, b], ('it REPLACES the listed hook.wav', '!REMOVES')
    if c == 'video folder, plain strings': listed_as(v, strings); return renders(h, b), [h, b]
    if c == 'video folder, no sha256': listed_as(v, {'voice/hook.wav': {'what': 'x'}, 'voice/body.wav': {'size': 1}}); return renders(h, b), [h, b]
    if c == 'video folder, an empty sha256 and a broken one': listed_as(v, {'voice/hook.wav': {'sha256': ''}, 'voice/body.wav': {'sha256': 'aa'}}); return renders(h, b), [h, b]
    if c == 'first voice': listed_as(v, {}); return renders(h, b), [h, b]
    if c == 'other bytes than listed': listed_as(v, good); other(b); return renders(h, b), [b]
    if c == 'run folder': listed_as(v, strings); h2, b2 = move(h, run), move(b, run); return renders(h2, b2), [h2, b2]
    if c == 'fetched copy': listed_as(v, strings); h2, b2 = move(h, got), move(b, got); return renders(h2, b2), [h2, b2]
    if c == 'mix listed nowhere beside the listed plain hook': listed_as(v, good); other(mix); return renders(mix, b), [mix]
    if c == 'a mix not listed, its plain hook not listed either': listed_as(v, {'voice/body.wav': entry(b)}); other(mix); return renders(mix, b), [mix, h]
    if c == 'unnamed mix, a plain string': other(mix); listed_as(v, {'voice/hook_mix.wav': 'the mix'}); return refusal(), [mix, h], ('. List the narration first: ', "!is this voice's mix")
    if c == 'unnamed mix, everything a plain string': other(mix); listed_as(v, {'voice/hook_mix.wav': 'the mix', **strings}); return refusal(), [mix, h]
    if c == 'unnamed mix, empty sha256': other(mix); listed_as(v, {'voice/hook_mix.wav': {'sha256': ''}, 'voice/hook.wav': {'sha256': ''}}); return refusal(), [mix, h]
    if c == 'unnamed mix in a run folder':      # the video folder holds a plain hook that is looked at first: nothing shows the run folder's mix is this voice's, so the line is a condition with the other way out
        other(run / 'hook_mix.wav'); listed_as(v, {'voice/hook_mix.wav': 'the mix'})
        return refusal(), [run / 'hook_mix.wav', h], (f"If {run / 'hook_mix.wav'} is this voice's mix, list the narration first: ", 'If this voice has no effects mix, delete the voice/hook_mix.wav entry from media.json instead')
    if c == 'unnamed mix in the video folder, its plain hook only in the run folder':
        other(mix); h2 = move(h, run); listed_as(v, {'voice/hook_mix.wav': 'the mix', 'voice/hook.wav': 'the hook'})
        return refusal(), [mix, h2], (f"If {mix} is this voice's mix and {h2} its plain hook, list the narration first: ",)
    if c == 'unnamed mix in a run folder with its own plain hook': other(run / 'hook_mix.wav'); other(run / 'hook.wav', 2.2); listed_as(v, {'voice/hook_mix.wav': 'the mix', 'voice/hook.wav': 'the hook'}); return refusal(), [run / 'hook_mix.wav', run / 'hook.wav']
    if c == 'mix with a sum, plain hook a plain string': other(mix); listed_as(v, {'voice/hook_mix.wav': entry(mix), 'voice/hook.wav': 'the hook'}); return refusal(), [mix, h]
    if c == 'old mix passed over, the new one is listed by its line':
        other(run / 'hook_mix.wav'); listed_as(v, good | {'voice/hook_mix.wav': dict(sha256='0' * 64)})      # the video folder's plain hook is used, and the line about the run folder's mix is printed
        def ask():
            out = io.StringIO()
            with contextlib.redirect_stdout(out): voice_check.pick_narration(v, w, 'hook', download=False)
            return [l for l in out.getvalue().splitlines() if 'is not the listed hook_mix.wav' in l]
        return ask, [run / 'hook_mix.wav', h]
    if c == 'note after the tail job, a first voice with a mix: three files in one command':
        other(mix); listed_as(v, {})
        def ask():
            out = io.StringIO()
            with contextlib.redirect_stdout(out): CT.narration_note(v, [mix, b])
            return out.getvalue().splitlines()
        assert len(narration_args(ask()[0])) == 3, ask()
        return ask, [mix, b, h], ('it lists hook_mix.wav and body.wav and hook.wav',)
    if c == 'a run folder whose path has a space and a letter that is not ASCII':
        listed_as(v, {'voice/hook.wav': entry(h)}); b2 = move(b, w / 'my run \u00e9 x' / 'voice'); return renders(h, b2), [b2]
    if c == 'note after the tail job, run folder':
        listed_as(v, {'voice/hook.wav': entry(h)}); b2 = move(b, run)
        def ask():
            out = io.StringIO()
            with contextlib.redirect_stdout(out): CT.narration_note(v, [h, b2])
            return out.getvalue().splitlines()
        return ask, [b2]
    if c == 'film, video folder': listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': 'the body'}); return film({'hook': h, 'body': b}), [b]
    if c == 'film, run folder': listed_as(v, {}); h2, b2 = move(h, run), move(b, run); return film({'hook': h2, 'body': b2}), [h2, b2]
    if c == 'film, run folder, other bytes listed': listed_as(v, good); b.unlink(); b2 = other(run / 'body.wav'); return film({'hook': h, 'body': b2}), [b2]
    if c == "film, the video folder's other body moved away as the line says":
        listed_as(v, good); b2 = other(run / 'body.wav'); other(b, 3.1); ask = film({'hook': h, 'body': b2})
        assert 'move that one away and run this check again' in ask()[0]; b.unlink(); return ask, [b2]
    if c == 'film, fetched copy': listed_as(v, strings); h2, b2 = move(h, got), move(b, got); return film({'hook': h2, 'body': b2}), [h2, b2]
    # ---- no command can help: words only
    if c == 'words: film, the video folder holds a third body': listed_as(v, good); b2 = other(run / 'body.wav'); other(b, 3.1); return film({'hook': h, 'body': b2}), None
    if c == 'words: film, its file is on this machine no more':
        listed_as(v, good); b2 = other(run / 'body.wav'); ask = film({'hook': h, 'body': b2}); b2.unlink()
        return ask, None, (f"no file with those bytes is in {v / 'voice'} or {run}", "the film's record says it came from the WORK folder (voice/)")
    if c == 'words: film holds the plain hook, a mix is listed and no hook.wav':      # nothing can be put beside a file that is already in a film
        listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/body.wav': entry(b)}); return film({'hook': h, 'body': b}), None, ('media.json lists hook_mix.wav for this voice and a full render plays the listed mix: film again', 'delete the voice/hook_mix.wav entry from media.json', '!put the mix beside it')
    if c == 'words: film holds the plain hook, the listed mix has no sum':      # reaches the sentence of the remedy itself: a finished film is never told to put a mix beside it
        listed_as(v, {'voice/hook_mix.wav': 'the mix', 'voice/body.wav': entry(b)}); return film({'hook': h, 'body': b}), None, ('No command can list it while media.json lists hook_mix.wav', 'delete the voice/hook_mix.wav entry from media.json. Then run this again.', '!put the mix beside it')
    if c == 'words: mix with a sum and not here, plain hook a plain string and here':      # the entry without a sum is the plain hook's: the line must not ask for the mix's entry to be deleted as if it named no bytes
        listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/hook.wav': 'the hook'})
        return refusal(), None, ('put the listed hook_mix.wav beside it', 'or delete the voice/hook.wav entry from media.json if it is a leftover', '!no voice/hook_mix.wav is in')
    if c == 'words: note after the tail job, the body was voiced again while the job ran':
        listed_as(v, {'voice/hook.wav': entry(h)}); given = dict(hook=CT.sha256(h), body=CT.sha256(b)); other(b)
        def ask():
            out = io.StringIO()
            with contextlib.redirect_stdout(out): CT.narration_note(v, [h, b], given)
            return out.getvalue().splitlines()
        return ask, None, ('changed while the tail job ran', f"The film holds body.wav sha256 {given['body'][:12]}")
    if c == 'words: media.json is missing': (v / 'media.json').unlink(); return renders(h, b), None, ('media.json is missing, so nothing can be listed: copy content/_template/media.json there',)
    if c == 'words: the placeholder folder':
        (v / 'media.json').write_text(json.dumps(dict(repo_id=C.REPO, folder='videos/<this folder name>/', files={}))); return renders(h, b), None, ('still has the placeholder folder',)
    if c == 'words: a repo_id that is a number':
        (v / 'media.json').write_text(json.dumps(dict(repo_id=7, folder='videos/x/', files={}))); return renders(h, b), None, ('is not a dataset name (7)',)
    if c == 'words: a new mix, its plain hook a plain string and not here':      # the sentence says why no command is printed; it does not say that none could exist (a command naming a hook.wav from another folder would be taken)
        listed_as(v, {'voice/hook.wav': 'the hook', 'voice/body.wav': entry(b)}); other(mix); h.unlink(); return renders(mix, b), None, ('No command is printed for it: with the mix listed alone a full render would still stop', '!No command can list it')
    if c == 'words: film, its file is gone and the video folder has none of that name': listed_as(v, {'voice/hook.wav': entry(h)}); b2 = move(b, run); ask = film({'hook': h, 'body': b2}); b2.unlink(); return ask, None
    if c == 'words: unnamed mix that is not here': listed_as(v, {'voice/hook_mix.wav': 'the mix', 'voice/hook.wav': 'the hook'}); return refusal(), None
    if c == 'words: mix with a sum, plain hook a string and not here': listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/hook.wav': 'the hook'}); h.unlink(); return refusal(), None
    if c == 'words: mix listed, no plain-hook entry, only the hook here': listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/body.wav': entry(b)}); return renders(h, b), None
    if c == 'words: mix listed, plain hook with an empty sha256': listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/hook.wav': {'sha256': ''}, 'voice/body.wav': entry(b)}); h.unlink(); other(run / 'hook.wav'); return lambda: [voice_check.not_the_listed(v, run / 'hook.wav')] if voice_check.not_the_listed(v, run / 'hook.wav') else [], None
    raise KeyError(c)


TYPED_SUMS = {'a sha256 typed as a number': 12345, 'a sha256 typed as a decimal': 1.5, 'a sha256 typed as true': True, 'a sha256 typed as an object': {'a': 1}, 'a sha256 typed as null': None, 'a sha256 typed as a list': ['x']}
REMEDY_CASES = [*TYPED_SUMS, 'a new plain hook under a listed mix: the line says REPLACES and REMOVES', 'a new plain hook and a new body under a listed voice with no mix: REPLACES, nothing removed',
                'unnamed mix in the video folder, its plain hook only in the run folder', 'note after the tail job, a first voice with a mix: three files in one command', 'a run folder whose path has a space and a letter that is not ASCII',
                'words: film holds the plain hook, a mix is listed and no hook.wav', 'words: film holds the plain hook, the listed mix has no sum', 'words: mix with a sum and not here, plain hook a plain string and here', 'words: note after the tail job, the body was voiced again while the job ran',
                'words: media.json is missing', 'words: the placeholder folder', 'words: a repo_id that is a number',
                'video folder, plain strings', 'video folder, no sha256', 'video folder, an empty sha256 and a broken one', 'first voice', 'other bytes than listed', 'run folder', 'fetched copy',
                'mix listed nowhere beside the listed plain hook', 'a mix not listed, its plain hook not listed either', 'unnamed mix, a plain string', 'unnamed mix, everything a plain string', 'unnamed mix, empty sha256',
                'unnamed mix in a run folder', 'unnamed mix in a run folder with its own plain hook', 'mix with a sum, plain hook a plain string', 'old mix passed over, the new one is listed by its line', 'note after the tail job, run folder',
                'film, video folder', 'film, run folder', 'film, run folder, other bytes listed', 'film, fetched copy', "film, the video folder's other body moved away as the line says",
                'words: film, the video folder holds a third body', 'words: film, its file is on this machine no more', 'words: film, its file is gone and the video folder has none of that name', 'words: unnamed mix that is not here', 'words: a new mix, its plain hook a plain string and not here', 'words: mix with a sum, plain hook a string and not here',
                'words: mix listed, no plain-hook entry, only the hook here', 'words: mix listed, plain hook with an empty sha256']


def test_every_remedy_printed_can_be_followed():
    """rounds 2 and 3 failed on a printed command that could not work: a placeholder, no run folder, the same stop again, a third file listed"""
    wrong = []
    for c in REMEDY_CASES:
        try: one_remedy(c)
        except Exception as e: wrong.append(f'{c}: {type(e).__name__}: {str(e)[:300]}')
    assert not wrong, '\n'.join(wrong)
    v, w, h, b = voiced(); mix = h.with_name('hook_mix.wav'); tone(mix, 2.1); listed_as(v, {})
    assert narration_args(voice_check.remedy(v, [mix])) == [str(mix), str(h)], 'a mix is listed together with the plain hook beside it'
    with World() as W: follow(voice_check.NARRATION_CMD + f' {v} {mix}', W)
    assert set(listed_files(v)) == {'voice/hook_mix.wav'}, 'the command lists the files named and no other'


def one_remedy(c):
    must(f'the remedy row {c!r}', lambda: _one_remedy(c))


def _one_remedy(c):
    v, w, h, b = voiced(); row = remedy_case(c, v, w, h, b); ask, used, says = row[0], row[1], (row[2] if len(row) > 2 else ())
    stops = ask(); assert stops, 'no stop to remedy'
    for s in says:      # the words this row is about; '!...' = words that must NOT be in the line
        assert (s[1:] not in stops[0]) if s.startswith('!') else (s in stops[0]), ('the line does not say what this row is about', s, stops[0])
    before = listed_files(v)
    if used is None:
        for line in stops: assert narration_args(line) is None and len(line) > 60, ('a command where none can help', line)
        return
    used = {str(f): CT.sha256(f) for f in used}; named = {}; gone = set()
    for _ in range(2):      # a second stop may name a second file (hook, then body)
        line = ask()
        if not line: break
        args = narration_args(line[0]); assert args, ('no command', line[0])
        assert all(a in used for a in args), ('the command names a file that is not the one in use', args, list(used))
        named.update({pathlib.Path(a).name: used[a] for a in args}); was = listed_files(v)
        with World() as W: follow(line[0], W)
        listed, replaced, removed, other = did(was, listed_files(v)); gone |= removed
        assert said(line[0]) == (listed, replaced, removed), ('the line must say EVERYTHING its command does to the list: (it lists, it REPLACES, it REMOVES) said, then done', said(line[0]), (listed, replaced, removed), line[0])
        assert other <= {'voice/' + pathlib.Path(a).name for a in args}, ('the command rewrote an entry it did not name', other)
    left = ask(); assert not left, ('the stop is still there', left)
    after = listed_files(v)
    for name, sha in named.items(): assert after['voice/' + name]['sha256'] == sha, (name, 'the bytes listed are not the bytes in use')
    for f, sha in used.items():      # a plain hook BESIDE its mix is listed with it: a command that leaves it out clears the stop and lists half of the voice
        if pathlib.Path(f).name != 'hook.wav' or str(pathlib.Path(f).with_name('hook_mix.wav')) not in used: continue
        e = after.get('voice/hook.wav'); assert isinstance(e, dict) and e.get('sha256') == sha, ('the plain hook beside the mix in use is not listed after the remedies', f)
    changed = {k for k in set(before) | set(after) if after.get(k) != before.get(k)}      # the WHOLE list, before against after: added, changed and removed
    assert changed <= {'voice/' + n for n in named} | gone, ('the command changed an entry it did not name', changed)




def test_only_a_file_proven_to_be_the_listed_one_goes_into_a_full_render():
    """confirmation of the narration stop: it compared by name, so a mix listed nowhere, a name listed as a plain string and an entry with no sum all went into a full render with no word"""
    v, w, h, b = voiced(); mix = h.with_name('hook_mix.wav'); tone(mix, 2)
    forms = {'a mix listed nowhere beside the listed plain hook': ({'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}, 'hook'),
             'the body alone a plain string': ({'voice/hook.wav': entry(h), 'voice/body.wav': 'the body'}, 'body'),
             'both names as plain strings': ({'voice/hook.wav': 'the hook', 'voice/body.wav': 'the body'}, 'both'),
             'entries with no sha256': ({'voice/hook.wav': {'what': 'x'}, 'voice/body.wav': {'size': 1}}, 'both'),
             'nothing listed (a first voice)': ({}, 'both')}
    for label, (files, part) in forms.items():
        if label != 'a mix listed nowhere beside the listed plain hook' and mix.exists(): mix.unlink()
        listed_as(v, files)
        ok, lines = voice_check.check(v, w, 'render'); bad = [l for l in lines if l.startswith('FAIL') and 'cloud_tail.py narration' in l]
        assert not ok and len(bad) == (2 if part == 'both' else 1), (label, lines)
        ok, lines = voice_check.check(v, w, 'opening'); assert ok and any(l.startswith('WARN body' if part == 'body' else 'WARN hook') for l in lines), (label, lines)      # an opening goes on and says it
        with World() as W:      # the remedies, followed as printed: each line names the file it is about
            for x in bad: follow(x, W)
        ok, lines = voice_check.check(v, w, 'render'); assert ok, (label, lines)
    # a fetched copy that nothing proves: the printed command is told where it lies, and works
    listed_as(v, {'voice/hook.wav': 'the hook', 'voice/body.wav': 'the body'})
    got = pathlib.Path(tempfile.mkdtemp()) / 'hf/videos/x'; (got / 'voice').mkdir(parents=True); shutil.move(h, got / 'voice/hook.wav'); shutil.move(b, got / 'voice/body.wav')
    ok, lines = voice_check.check(v, w, 'render', hook=got / 'voice/hook.wav', body=got / 'voice/body.wav'); bad = [l for l in lines if l.startswith('FAIL')]
    assert not ok and len(bad) == 2, lines
    with World() as W:
        for x in bad: follow(x, W)
    ok, lines = voice_check.check(v, w, 'render', hook=got / 'voice/hook.wav', body=got / 'voice/body.wav'); assert ok, lines


def test_an_unnamed_mix_is_listed_by_the_command_its_refusal_names():
    """confirmation of the tail: the refusal named the narration command, and that command gave the same refusal"""
    v, w, h, b = voiced(); mix = h.with_name('hook_mix.wav'); tone(mix, 2); listed_as(v, {'voice/hook_mix.wav': 'the mix'})
    try: voice_check.pick_narration(v, w, 'hook', download=False); assert False
    except SystemExit as e: msg = str(e)
    with World() as W:
        follow(msg, W)
    lines = voice_check.check(v, w, 'render')[1]; assert not [l for l in lines if l.startswith('FAIL hook')], lines      # the body has its own line
    listed_as(v, {'voice/hook_mix.wav': 'the mix'})      # the FOLDER form (the voice step's own command, docs/CLOUD_TAIL.md) on the same list: it is what gives a mix its bytes, so the refusal must not stop it either
    with World() as W: said_ = follow(f'{voice_check.NARRATION_CMD} {shlex.quote(str(v))}', W)
    assert voice_check.listed_sha(v, 'hook_mix.wav') == CT.sha256(mix) and voice_check.listed_sha(v, 'hook.wav') == CT.sha256(h) and 'narration listed' in said_, said_
    for files in ({'voice/hook_mix.wav': {'what': 'no sum'}}, {'voice/hook_mix.wav': {'sha256': 'aa'}, 'voice/hook.wav': 'the hook'}):      # the other two forms of a mix that names no bytes
        listed_as(v, files)
        try: voice_check.pick_narration(v, w, 'hook', download=False); assert False, files
        except SystemExit as e: msg = str(e)
        with World() as W:
            follow(msg, W)
        assert not [l for l in voice_check.check(v, w, 'render')[1] if l.startswith('FAIL hook')], files
    # the mix is not on this machine and nothing shows the plain hook is another voice: the listed mix is never dropped
    for old in ({'voice/hook.wav': 'the hook'}, {}, {'voice/hook.wav': {'what': 'x'}}, {'voice/hook.wav': {'sha256': ''}}, {'voice/hook.wav': {'sha256': 'aa'}}):
        mix.unlink(missing_ok=True); files = dict(old, **{'voice/hook_mix.wav': 'the mix'}); listed_as(v, files)
        with World() as W:
            try: CT.publish_narration(W.api, v, [h, b]); assert False, old
            except SystemExit as e: assert 'delete the voice/hook_mix.wav entry' in str(e), e
        assert json.loads((v / 'media.json').read_text())['files'] == files
    mix.unlink(missing_ok=True); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); h.unlink()      # one part here only: it is listed, the other is left
    with World() as W: said = follow('python3 pipeline/render/cloud_tail.py narration ' + str(v), W)
    assert 'no hook wav' in said and 'voice/hook.wav' in json.loads((v / 'media.json').read_text())['files'], said
    b.unlink()
    with World() as W:
        try: follow('python3 pipeline/render/cloud_tail.py narration ' + str(v), W); assert False, 'listed nothing and said nothing'
        except AssertionError as e: assert 'no hook or body wav' in str(e), e


def test_the_render_s_note_names_the_run_folder_its_command_needs():
    v, w, h, b = fixture(); (w / 'voice').mkdir(exist_ok=True); shutil.move(b, w / 'voice/body.wav'); shutil.move(h, v / 'voice/hook.wav')
    out = io.StringIO()
    with contextlib.redirect_stdout(out): CT.narration_note(v, [v / 'voice/hook.wav', w / 'voice/body.wav'])
    said = out.getvalue(); assert f'cloud_tail.py narration {v} {v}/voice/hook.wav {w}/voice/body.wav  and commit' in said, said
    with World() as W: follow(said, W)
    assert voice_check.listed_sha(v, 'body.wav') == CT.sha256(w / 'voice/body.wav')


def test_replaces_is_said_for_every_listing_form_when_other_bytes_are_overwritten():
    v, w, h, b = fixture()
    for old in ('the body', {'what': 'no sum'}, None):
        with World() as W:
            listed_as(v, {} if old is None else {'voice/body.wav': old})
            d = W.d / f'hub/videos/{v.name}/voice'; d.mkdir(parents=True); (d / 'body.wav').write_bytes(b'what the dataset held')
            out = io.StringIO()
            with contextlib.redirect_stdout(out): CT.publish_narration(W.api, v, [b])
            held = hashlib.sha256(b'what the dataset held').hexdigest()[:12]      # the list named no sum: what is replaced is the DATASET's file, and the line gives that sum as the dataset's, not as "the listed one"
            assert 'body.wav' in out.getvalue() and f'REPLACES the file on the dataset, which media.json did not name by its sha256; the file on the dataset (sha256 {held}) is overwritten' in out.getvalue() and 'REPLACES the listed one' not in out.getvalue(), (old, out.getvalue())
    with World() as W:      # the list names one sum, the dataset holds a third file: both are said, each as what it is; and with no file on the dataset nothing is called overwritten
        listed_as(v, {'voice/body.wav': dict(sha256='ab' * 32, size=1)}); out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.publish_narration(W.api, v, [b])
        assert f"body.wav REPLACES the listed one (sha256 {'ab' * 6} -> {CT.sha256(b)[:12]}); the dataset showed no other file at that path" in out.getvalue() and 'overwritten' not in out.getvalue(), out.getvalue()
        listed_as(v, {'voice/body.wav': dict(sha256='ab' * 32, size=1)}); (W.d / f'hub/videos/{v.name}/voice/body.wav').write_bytes(b'what the dataset held'); out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.publish_narration(W.api, v, [b])
        assert f"REPLACES the listed one (sha256 {'ab' * 6} -> {CT.sha256(b)[:12]}); the file on the dataset (sha256 {held}) is overwritten" in out.getvalue(), out.getvalue()


def gate(v, film_, mode):
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/pre_albert.py'), str(v), mode, str(film_), '--offline'], capture_output=True, text=True, timeout=200)
    return r.returncode, r.stdout + r.stderr


def test_the_delivery_check_stops_an_unproven_narration_and_shows_an_opening_s_warning():
    """the check's lines reach the report the owner reads: a FAIL on a full film, the WARN of an opening, and the narration the film itself records"""
    v, w, h, b = voiced(); (v / 'script.md').write_text('# t\n'); film_ = w / 'hook_v.mp4'
    listed_as(v, {'voice/hook.wav': 'the hook', 'voice/body.wav': 'the body'})
    rc, out = gate(v, film_, '--render'); unproven = [l for l in out.splitlines() if l.startswith('FAIL VOICE:') and 'without a usable sha256' in l]
    assert rc == 1 and len(unproven) == 2, out[-2500:]
    _, out = gate(v, film_, '--opening'); assert any(l.startswith('NOTE WARN hook:') and 'without a usable sha256' in l for l in out.splitlines()) and 'FAIL VOICE: hook: /' not in out, out[-2500:]      # the opening's line, carried as a note
    listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    other = w / 'voice'; other.mkdir(exist_ok=True); tone(other / 'body.wav', 3.1)      # the film records a run folder's body that media.json does not list
    voice_check.write_record(film_, v, 'render', {'hook': h, 'body': other / 'body.wav'}, w)
    _, out = gate(v, film_, '--render'); assert "FAIL VOICE-FILM: the film's body narration" in out and "the film's hook narration" not in out, out[-1500:]
    voice_check.write_record(film_, v, 'opening', {'hook': h, 'body': other / 'body.wav'}, w)      # an opening's own record: the line reaches the report as a warning
    _, out = gate(v, film_, '--opening'); assert "NOTE WARN VOICE-FILM: the film's body narration" in out and 'FAIL VOICE-FILM' not in out, out[-1500:]      # never a stop
    voice_check.write_record(film_, v, 'render', {'hook': h, 'body': other / 'body.wav'}, w)
    b.unlink(); _, out = gate(v, film_, '--render'); line = [l for l in out.splitlines() if l.startswith('FAIL VOICE-FILM')]
    assert line, out[-1500:]
    with World() as W: follow(line[0], W)      # the line the report prints, followed
    _, out = gate(v, film_, '--render'); assert 'VOICE-FILM' not in out, out[-1500:]


def test_a_film_s_record_that_names_no_narration_or_cannot_be_read_is_a_stop_in_words():
    """fourth counted round, the same class as a record that names the wrong narration: a record that names NONE for a part of a full film, or that cannot be read, proves nothing
    about the film. The delivery check stops on it, in words."""
    v, w, h, b = voiced(); (v / 'script.md').write_text('# t\n'); film_ = w / 'hook_v.mp4'; listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    rec = voice_check.write_record(film_, v, 'render', {'hook': h, 'body': b}, w); whole = json.loads(rec.read_text())
    for nr in (None, 'body.wav', {'file': 'body.wav'}, {'file': 'body.wav', 'sha256': 7}, {'sha256': '0' * 64}, {'file': 'body.wav', 'sha256': 'AB' * 32}):
        try: said_ = voice_check.film_narration(v, film_, 'body', nr)
        except Exception as e: said_ = f'RAISED {type(e).__name__}: {e}'
        assert said_ and 'names no body narration with a file name and a sha256' in said_ and said_.endswith('film again'), (nr, said_)
    assert voice_check.film_narration(v, film_, 'body', whole['narration']['body']) is None      # the whole record: no line
    rec.write_text(json.dumps(dict(whole, narration={'hook': whole['narration']['hook']})))
    rc, out = gate(v, film_, '--render'); assert rc == 1 and "FAIL VOICE-FILM: the film's record names no body narration" in out and "the film's record names no hook narration" not in out and 'Traceback' not in out, out[-1500:]
    rec.write_text('{half')
    rc, out = gate(v, film_, '--render'); assert rc == 1 and f'FAIL MADE-FROM: {rec.name} cannot be read as the record render_video.py writes' in out and 'Traceback' not in out, out[-1500:]


def test_the_preview_sample_says_when_its_narration_is_not_the_listed_one():
    v, w, h, b = voiced(); listed_as(v, {'voice/body.wav': dict(sha256='0' * 64)})
    spec = importlib.util.spec_from_file_location('preview', ROOT / 'scripts/preview.py'); pv = importlib.util.module_from_spec(spec); spec.loader.exec_module(pv)
    out_file = w / 'sample_720p.mp4'

    def run(cmd, **k):      # build.py, shoot.py and ffmpeg stand in: only the last lines of film_sample are under test
        if 'shoot.py' in str(cmd[1]): pathlib.Path(cmd[3]).write_bytes(b'v')
        return types.SimpleNamespace(returncode=0, stdout='', stderr='')
    said = io.StringIO()
    with Patched((pv, 'subprocess', types.SimpleNamespace(run=run))), contextlib.redirect_stdout(said): ok, note = pv.film_sample(v, w, 0, 1, out_file)
    assert ok and 'WARN body:' in note and 'is NOT the body.wav media.json lists' in note and 'WARN body:' in said.getvalue(), (note, said.getvalue())


def test_the_narration_command_replaces_other_bytes_on_the_dataset_path():
    v, w, h, b = fixture()
    with World() as W:
        CT.publish_narration(W.api, v, [h, b])
        (W.d / f'hub/videos/{v.name}/voice/body.wav').write_bytes(b'another narration')      # the dataset path holds other bytes than the list says
        CT.publish_narration(W.api, v, [h, b])
        assert CT.sha256(W.d / f'hub/videos/{v.name}/voice/body.wav') == CT.sha256(b)


def test_a_second_call_on_a_work_folder_in_use_and_changed_code_are_refused():
    v, w, h, b = fixture()
    with World() as W:
        with C.locked(w) as got:
            assert got
            try: W.run(v, w, h, b); assert False, 'ran beside another cloud call'
            except CT.TailFailed as e: assert 'another cloud call is using' in str(e)
        def changed(commit): raise CT.NotReady('uncommitted changes under pipeline/')
        with Patched((CT, '_clean_code', changed)):      # filming took an hour: the code is looked at again before the tail
            try: W.run(v, w, h, b); assert False, 'ran with changed code'
            except CT.NotReady: pass
        assert not W.api.launched and not W.api.uploaded and not W.ledger.exists()


def test_the_setup_of_the_job_is_never_silent():
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); head = s[s.index('SILENT_S ='):s.index('def put(files):')]
    code = 'import os, sys, threading, time\n' + head + "last[1] = 'installing'\ntime.sleep(1)\n"
    r = subprocess.run([sys.executable, '-u', '-c', code], capture_output=True, text=True, env=dict(os.environ, YS_TAIL_SILENT='0.2'))
    assert r.stdout.count('run_tail: still installing') >= 3, (r.stdout, r.stderr)


def test_the_off_switch_and_a_money_refusal_upload_nothing_past_them_and_cost_nothing():
    v, w, h, b = fixture()
    with World() as W:
        os.environ['YS_PAID_JOBS'] = 'off'
        try: W.run(v, w, h, b); assert False, 'ran with paid jobs off'
        except SystemExit as e: assert 'OFF' in str(e)
        finally: os.environ.pop('YS_PAID_JOBS')
        assert not W.api.uploaded and not W.api.launched and not W.ledger.exists()
        with Patched((C, 'guard', lambda *a, **k: (False, ['REFUSED: past the video budget']))):
            try: W.run(v, w, h, b); assert False, 'launched past the budget'
            except SystemExit as e: assert 'video budget' in str(e)
        assert not W.api.launched and not W.rows('ESTIMATE')


def test_the_records_accept_a_master_that_is_only_in_the_cloud():
    v, w, h, b = fixture()
    (w / 'upload-1080p.mp4').write_bytes(b'u')
    rec = json.loads(voice_check.write_record(w / 'master-1080p.mp4', v, 'render', {'hook': h, 'body': b}, w, film_sha256='ab' * 32).read_text())
    assert rec['film'] == 'master-1080p.mp4' and rec['film_sha256'] == 'ab' * 32 and rec['narration']['hook']['sha256'] == CT.sha256(h)


def test_uncommitted_qa_changes_are_refused():
    d = pathlib.Path(tempfile.mkdtemp())
    def git(*a): subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=d, check=True, capture_output=True)
    git('init', '-q'); (d / 'pipeline/qa').mkdir(parents=True); (d / 'pipeline/qa/final_check.py').write_text('a\n'); git('add', '.'); git('commit', '-qm', 'x')
    with Patched((CT, 'ROOT', d)):
        CT._clean_code('HEAD')
        for name, text in (('pipeline/qa/final_check.py', 'b\n'), ('pipeline/qa/new_check.py', 'c\n')):
            (d / name).write_text(text)
            try: CT._clean_code('HEAD'); assert False, f'{name} was not noticed'
            except CT.NotReady as e: assert name in str(e)
            git('checkout', '-q', '--', 'pipeline/qa/final_check.py')


def test_render_video_asks_for_a_pushed_commit_before_it_films():
    t = (ROOT / 'pipeline/render/engine/render_video.py').read_text()
    assert 0 < t.index('cloud_tail.pushed_head()') < t.index("HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)\nif _path") < t.index('cloud_render.render_step(')
    assert t.index('cloud_render.launch_step(') < t.index("HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)\nif _path"), 'the jobs are launched before the hook is filmed here'


STAND_IN = r"""
import runpy, shutil, subprocess, sys, types
def log(what): print('CALL ' + what, flush=True)
def stub(name, **kw):
    m = types.ModuleType(name); m.__dict__.update(kw); sys.modules[name] = m; return m
nothing = lambda *a, **k: None
import contextlib, hashlib, os, pathlib
def sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parents[2] / 'qa')); import voice_check      # the real one, with every read of a narration wav said aloud
_sha256 = voice_check.sha256
def said_sha256(f):
    if str(f).endswith('.wav') and '_pinned' not in str(f): log('read ' + pathlib.Path(f).name)
    return _sha256(f)
voice_check.sha256 = said_sha256
def touch(env):      # the files named in this switch get other bytes NOW (a wav voiced again, a page edited)
    for f in [x for x in os.environ.get(env, '').split(':') if x and x != 'none']: open(f, 'ab').write(b'another take')
def finish(video, work, hook_wav, body_wav, draft=False, **k):      # the local tail: its 'films' say which narration bytes they were muxed from
    got = f'{sha(hook_wav)} {sha(body_wav)}'; log('local tail got ' + got); touch('YS_STAND_TAIL')
    for n in (['draft-720p.mp4'] if draft else ['master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4']): (pathlib.Path(work) / n).write_text('film of ' + got)
    return 0
stub('render_lock', acquire=nothing, release=nothing, stop=nothing); stub('diskcheck', preflight=nothing); stub('heavylock', acquire=nothing, release=nothing); stub('media_safe'); stub('render_tail', finish=finish, verdict_line=lambda rc: 'done:')
stub('paidjob', off_reason=lambda: None); stub('fingerprint', require_render_env=lambda: sys.executable, hook_fingerprint=lambda *a: b'k', body_film_key=lambda *a: b'b'); stub('progress', write=nothing); stub('fonts', install=nothing)
stub('contract_check', render_gate=lambda *a, **k: (False, [], '')); stub('plan_gate', gate=lambda *a, **k: (True, [])); stub('plan_holds', from_folder=lambda v: ([], ''), lines=lambda h: [])
def tail(video, work, hook_wav, body_wav, *a, proven=None, inputs=None, **k):
    import voice_check
    log('tail job'); log('proven ' + ('same' if proven == [sha(w) for w in (hook_wav, body_wav)] else 'differs' if proven else 'none'))
    log('inputs ' + ('same' if inputs == voice_check.files_record(video, 'render') else 'differ' if inputs else 'none'))
    if not os.environ.get('YS_STAND_TAIL'): sys.exit(8)
    touch('YS_STAND_TAIL')      # while the tail job runs
    for n in ('upload-1080p.mp4', 'phone-720p.mp4'): (pathlib.Path(work) / n).write_text('a film fetched from the job')
    job = lambda what: hashlib.sha256(('the job says ' + what).encode()).hexdigest()      # the job's own answers: not what any file on this disk holds
    return dict(rc=0, master='hf://master', records={n: job(n) for n in ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')}, narration=dict(hook=job('hook'), body=job('body')))
stub('cloud_tail', NotReady=type('NotReady', (Exception,), {}), pushed_head=lambda: log('pushed_head') or 'c', render_step=tail)
def launch(*a, **k):
    log('film jobs'); swap = os.environ.get('YS_STAND_SWAP')
    if not swap: sys.exit(7)      # reached means a paid job would start: the stand-in ends there
    touch('YS_STAND_SWAP')      # a wav swapped while the pictures are filmed
stub('cloud_render', launch_step=launch, render_step=lambda *a, **k: None, jobs_out=lambda *a: contextlib.nullcontext())
real = subprocess.run
def run(cmd, *a, **k):      # build.py, hook_page.py, shoot.py, chunks.py and ffmpeg stand in; ffprobe is real
    cmd = [str(c) for c in cmd]
    if cmd[0] == 'ffprobe': return real(cmd, *a, **k)
    if any(c.endswith('hook_page.py') for c in cmd): touch('YS_STAND_BUILD')      # while the pages are built
    if any(c.endswith('chunks.py') for c in cmd) or '--range' in cmd: touch('YS_STAND_SWAP')      # while the pictures are filmed on this machine
    if cmd[0] == 'ffmpeg':
        ins = [cmd[i + 1] for i, c in enumerate(cmd[:-1]) if c == '-i']; out = pathlib.Path(cmd[-1]); wavs = [f for f in ins if f.endswith('.wav')]
        if wavs: got = ' '.join(sha(f) for f in wavs); log('mux read ' + got); out.write_text('film of ' + got); touch('YS_STAND_TAIL')      # the mux of an opening test
        elif out.name == 'opening_v.mp4': shutil.copy(out.with_name('hook_v.mp4'), out)      # the joined pictures: a real film, ffprobe reads its length
        else: shutil.copy(ins[0], out)
    return types.SimpleNamespace(returncode=0, stdout='', stderr='')
subprocess.run = run
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def real_render_video(v, w, *flags, swap=None, tail=None, build=None):
    """the real entry of a render, every module but voice_check stood in: -> (exit code, what it said).
    swap / tail / build: files that get other bytes while the pictures are filmed / while the tail (or an opening's mux) runs / while the pages are built ('none' = go on, change nothing)."""
    env = dict(os.environ, **{k: str(x) for k, x in (('YS_STAND_SWAP', swap), ('YS_STAND_TAIL', tail), ('YS_STAND_BUILD', build)) if x})
    r = subprocess.run([sys.executable, '-c', STAND_IN, str(ROOT / 'pipeline/render/engine/render_video.py'), str(v), str(w), *flags], capture_output=True, text=True, timeout=200, env=env)
    return r.returncode, r.stdout + r.stderr


def test_a_full_render_with_an_unlisted_body_exits_before_any_job_is_launched():
    v, w, h, b = voiced(); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    rc, out = real_render_video(v, w); assert rc == 7 and 'CALL film jobs' in out, ('the stand-in must be able to see a launch', rc, out[-2000:])
    rc, out = real_render_video(v, w, '--draft', '--chunks'); assert rc == 0 and 'CALL local tail' in out, ('the stand-in must be able to see a draft encode', rc, out[-2000:])
    tone(b, 3.05)      # another body than the listed one
    rc, out = real_render_video(v, w)
    assert rc == 1 and 'CALL film jobs' not in out and 'CALL tail job' not in out and 'FAIL body:' in out, (rc, out[-2000:])
    rc, out = real_render_video(v, w, '--draft', '--chunks')
    assert rc == 1 and 'CALL local tail' not in out and 'FAIL body:' in out, ('a draft is stopped the same way', rc, out[-2000:])


def test_a_wav_swapped_during_the_filming_reaches_no_tail_job():
    v, w, h, b = voiced(); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    rc, out = real_render_video(v, w, swap='none'); assert rc == 8 and 'CALL proven same' in out, ('render_video hands the tail the sums it checked', rc, out[-2000:])
    assert out.count('CALL read hook.wav') == 1 and out.count('CALL read body.wav') == 1, ('each wav is read ONCE for the rule: the sums handed on are the ones the check compared with the list, not a second read', out.count('CALL read hook.wav'), out.count('CALL read body.wav'))
    rc, out = real_render_video(v, w, swap=b); assert rc == 8 and 'CALL proven differs' in out, ('the sums must be the ones from BEFORE the filming', rc, out[-2000:])
    v, w, h, b = fixture(); sums = [CT.sha256(h), CT.sha256(b)]
    with World() as W:
        tone(b, 3.05)
        try: CT.run(v, w, h, b, 'HEAD', api=W.api, proven=sums); raise AssertionError('a tail job was launched on a swapped wav')
        except CT.TailFailed as e: assert 'changed after the render checked it' in str(e), e
        assert not W.api.launched and not W.rows('ESTIMATE')
        # the same through render_step, the one function the render calls (fourth counted round: its hand-over of the sums to run() could be deleted with every test green)
        import huggingface_hub
        stopped = None
        with Patched((huggingface_hub, 'HfApi', lambda: W.api)):
            try: CT.render_step(v, w, h, b, 'HEAD', 'RETRY-IN-THE-CLOUD', proven=sums)
            except SystemExit as e: stopped = str(e)
        assert stopped and 'changed after the render checked it' in stopped and 'RETRY-IN-THE-CLOUD' in stopped, ('render_step let a swapped wav through to a tail job', stopped)
        assert not W.api.launched and not W.rows('ESTIMATE') and not W.api.uploaded, 'nothing is launched, paid for or uploaded'


FILMS3 = ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4')


def record_of(film_): return json.loads(pathlib.Path(f'{film_}.inputs.json').read_text())


def sums_in(rec): return [rec['narration'][p]['sha256'] for p in ('hook', 'body')]


def test_the_records_of_a_cloud_render_name_what_the_job_was_given_whatever_is_on_the_disk_afterwards():
    """fourth counted round: the body was voiced again and listed while the tail job ran (about 25 minutes). The film's record took its sum from the disk AFTER the job, so it named
    the new body, and the delivery check passed a film that holds the old one."""
    v, w, h, b = voiced(); (v / 'script.md').write_text('# t\n'); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    sums = [CT.sha256(h), CT.sha256(b)]; inputs = voice_check.files_record(v, 'render'); import huggingface_hub
    with World(stage='RUNNING') as W:
        job, fetch, naps = W.api.run_job_body, CT.fetch, []

        def meanwhile(key):      # WHILE THE JOB RUNS: the body is voiced again and listed as the new voice, and the script is edited
            job(key); tone(b, 3.03); listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); (v / 'script.md').write_text('# another\n')

        def fetched(api, work, res, names=CT.LOCAL):      # ... and right after the first version is fetched, another file lands on the phone copy's name
            fetch(api, work, res, names)
            if names == CT.FIRST: (w / 'phone-720p.mp4').write_bytes(b'not the film the job made')

        def nap(s):
            naps.append(s)
            if len(naps) == 1: naps.append(record_of(w / 'phone-720p.mp4'))      # the first version's record, as the waiting client wrote it
            if len(naps) >= 3: W.api.stage = 'COMPLETED'
        W.api.run_job_body = meanwhile; out = io.StringIO()
        with Patched((CT, '_sleep', nap), (CT, 'fetch', fetched), (huggingface_hub, 'HfApi', lambda: W.api)), contextlib.redirect_stdout(out):
            res = CT.render_step(v, w, h, b, 'HEAD', 'RETRY', proven=sums, inputs=inputs)
        assert len(W.api.launched) == 1, 'sums that still match are no stop: the tail job runs'
        key = W.api.launched[0]['env']['KEY']; spec = json.loads((W.d / f'hub/tail/{key}/spec.json').read_text()); made = json.loads((W.d / f'hub/tail/{key}/result.json').read_text())['outputs']
        assert [x['wav_sha'] for x in spec['voice']] == sums and CT.sha256(b) != sums[1] and voice_check.listed_sha(v, 'body.wav') == CT.sha256(b), 'the job got the old body; the disk and the list hold the new one'
        assert res['narration'] == dict(hook=sums[0], body=sums[1]), ('the tail answers with the sums the job was given', res['narration'])
        assert res['records'] == {n: made[n]['sha256'] for n in CT.FILMS}, ('each film is recorded under the sum the job gave for it', res['records'])
        first = naps[1]
        assert sums_in(first) == sums, ("the first version's record must name the narration the job was given, not the file as it is now", sums_in(first), sums)
        assert first['inputs']['voice/body.wav'] == sums[1] and first['inputs']['script.md'] == inputs['script.md'], ("the first version's record must carry the inputs from before the filming", first['inputs'])
        assert first['film_sha256'] == made['phone-720p.mp4']['sha256'], "the first version's record must name the film the job made, not what lies under that name now"
        line = voice_check.film_narration(v, w / 'phone-720p.mp4', 'body', first['narration']['body'])      # the delivery check, on that record
        assert line and 'film again' in line and narration_args(line) is None, ('the delivery check must stop a film that holds another body than the listed one', line)
        said_ = out.getvalue(); assert 'changed while the tail job ran' in said_ and f'The film holds body.wav sha256 {sums[1][:12]}' in said_ and 'names no sha256 of this narration' not in said_, said_[-900:]


def test_a_render_s_own_records_are_written_from_what_the_tail_was_given():
    """the same rule at the render's own lines (render_video.py): after a cloud tail, a local tail and an opening's mux, each film's record carries the narration sums the tail was GIVEN, the
    film sum the job gave and the inputs from before the pages were built. Files change while the stand-in tail runs; no record may follow them."""
    good = lambda v, h, b: listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    job = lambda what: hashlib.sha256(('the job says ' + what).encode()).hexdigest()      # the stand-in tail's own answers (STAND_IN)
    # a cloud render: the body and a page file get other bytes while the tail job runs
    v, w, h, b = voiced(); good(v, h, b); page = v / 'visuals/hook_page.py'; before = CT.sha256(page)
    rc, out = real_render_video(v, w, swap='none', tail=f'{b}:{page}')
    assert rc == 0 and 'CALL proven same' in out and 'CALL inputs same' in out, ('the render hands the tail the sums it checked and the inputs it hashed before the pages were built', rc, out[-2000:])
    for n in FILMS3:
        rec = record_of(w / n)
        assert sums_in(rec) == [job('hook'), job('body')], (n, "the record's narration is what the tail job was given (its answer), never the disk now", sums_in(rec))
        assert rec['film_sha256'] == job(n), (n, "the record's film is the one the job made (its answer)")
        assert rec['inputs']['visuals/hook_page.py'] == before and rec['inputs']['voice/body.wav'] == job('body'), (n, "the record's inputs are the ones from before the filming", rec['inputs'])
    # a page file edited while the pages are being built: the record holds the sum from BEFORE (the edit shows at delivery as a change)
    v, w, h, b = voiced(); good(v, h, b); page = v / 'visuals/hook_page.py'; before = CT.sha256(page)
    rc, out = real_render_video(v, w, swap='none', tail='none', build=page)
    assert rc == 0 and 'CALL inputs differ' in out and record_of(w / 'phone-720p.mp4')['inputs']['visuals/hook_page.py'] == before != CT.sha256(page), (rc, out[-1500:])
    # a local render: the same two files change while the local tail encodes
    v, w, h, b = voiced(); good(v, h, b); page = v / 'visuals/hook_page.py'; before = CT.sha256(page); sums = [CT.sha256(h), CT.sha256(b)]
    rc, out = real_render_video(v, w, '--path', 'local', '--chunks', tail=f'{b}:{page}')
    assert rc == 0 and f'CALL local tail got {sums[0]} {sums[1]}' in out and CT.sha256(b) != sums[1], (rc, out[-2000:])
    for n in FILMS3:
        rec = record_of(w / n)
        assert (w / n).read_text() == f'film of {sums[0]} {sums[1]}' and sums_in(rec) == sums, (n, 'the record names the bytes the local tail muxed', sums_in(rec), sums)
        assert rec['inputs']['voice/body.wav'] == sums[1] and rec['inputs']['visuals/hook_page.py'] == before, (n, rec['inputs'])
    # an opening test: both wavs change while its body pictures are filmed (after the check, before the mux)
    v, w, h, b = voiced(); good(v, h, b); page = v / 'visuals/hook_page.py'; before = CT.sha256(page); sums = [CT.sha256(h), CT.sha256(b)]
    rc, out = real_render_video(v, w, '--opening', swap=f'{h}:{b}', build=page)
    assert rc == 0 and f'CALL mux read {sums[0]} {sums[1]}' in out and CT.sha256(h) != sums[0], ('the mux of an opening reads the bytes the check read', rc, out[-2000:])
    for n in ('opening-test.mp4', 'opening-test-phone.mp4'):
        rec = record_of(w / n)
        assert sums_in(rec) == sums and rec['inputs']['voice/hook.wav'] == sums[0] and rec['inputs']['visuals/hook_page.py'] == before, (n, rec)


def test_a_wav_replaced_while_the_pictures_are_filmed_reaches_no_local_mux_and_no_draft():
    """not checked by anyone until the fourth counted round: --path local and --draft mux on this machine, up to an hour after the check. The mux reads a private copy proven to be the
    checked bytes; a wav that changed meanwhile stops the run before anything is encoded."""
    listed = lambda v, h, b: listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})
    for flags, film_ in ((('--path', 'local', '--chunks'), 'master-1080p.mp4'), (('--draft', '--chunks'), 'draft720/draft-720p.mp4')):
        v, w, h, b = voiced(); listed(v, h, b); sums = [CT.sha256(h), CT.sha256(b)]
        rc, out = real_render_video(v, w, *flags)
        assert rc == 0 and f'CALL local tail got {sums[0]} {sums[1]}' in out and (w / film_).read_text() == f'film of {sums[0]} {sums[1]}', ('the stand-in must be able to see a local mux', flags, rc, out[-1500:])
        (w / film_).unlink()      # the same work folder again (the private copies of the first run are there): a hook replaced during the filming still stops the run
        rc, out = real_render_video(v, w, *flags, swap=h)
        assert rc == 1 and 'CALL local tail' not in out and f'{h} changed after the render checked it' in out and not (w / film_).exists(), (flags, 'hook', rc, out[-1500:])
        v, w, h, b = voiced(); listed(v, h, b)
        rc, out = real_render_video(v, w, *flags, swap=b)
        assert rc == 1 and 'CALL local tail' not in out and f'{b} changed after the render checked it' in out and not (w / film_).exists(), (flags, 'body', rc, out[-1500:])
    v, w, h, b = voiced(); want = CT.sha256(b); one = voice_check.pinned(b, want, w / '_pinned')      # the copy itself
    os.utime(one, ns=(10 ** 9, 10 ** 9)); made = one.stat().st_mtime_ns      # an old time: a rewrite inside one tick of the file clock would otherwise look untouched
    assert one.parent == w / '_pinned' and CT.sha256(one) == want and voice_check.pinned(b, want, w / '_pinned') == one and one.stat().st_mtime_ns == made, 'the same bytes again: the same copy, untouched (outputs made from it are kept)'
    (w / '_pinned' / f'.{one.name}.99999').write_bytes(b'half a copy, left by a run that was killed')      # it must not stay (a body is some 100 MB)
    for label, spoil in (('other bytes', lambda: tone(b, 3.05)), ('gone', b.unlink)):
        spoil(); stopped = None
        try: voice_check.pinned(b, want, w / '_pinned')
        except SystemExit as e: stopped = str(e)
        assert stopped and stopped.startswith('RENDER: ') and 'run the render again' in stopped and CT.sha256(one) == want and sorted(f.name for f in (w / '_pinned').iterdir()) == [one.name], (label, stopped)


def test_the_private_copies_of_the_narration_make_the_same_film():
    """the mux on this machine now reads private copies of the two wavs (the same bytes under another path): the real tail, run both ways, makes the same film byte for byte"""
    v, w, h, b = fixture(); made = []
    code = 'import sys,pathlib; sys.path.insert(0, sys.argv[1]); import render_tail; sys.exit(render_tail.finish(*[pathlib.Path(a) for a in sys.argv[2:]], draft=True))'
    for how in ('the wavs themselves', 'their private copies'):
        local = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(w, local, dirs_exist_ok=True)
        with contextlib.redirect_stdout(io.StringIO()): chunks.join(local, chunks.chunk_plan(local / 'page.html'))
        (local / 'parts.txt').write_text(f"file '{local}/hook_v.mp4'\nfile '{local}/body_v.mp4'\n")
        hook, body = (h, b) if how == 'the wavs themselves' else (voice_check.pinned(f, CT.sha256(f), local / '_pinned') for f in (h, b))
        r = subprocess.run([sys.executable, '-u', '-c', code, str(ROOT / 'pipeline/render/engine'), str(v), str(local), str(hook), str(body)], capture_output=True, text=True)
        assert r.returncode == 0 and (local / 'draft-720p.mp4').exists(), (how, r.stdout[-600:], r.stderr[-600:])
        made.append(CT.sha256(local / 'draft-720p.mp4'))
    assert made[0] == made[1], 'the film muxed from the private copies is not the film muxed from the wavs themselves'


def test_an_opening_test_warns_and_goes_on_and_stops_on_a_narration_that_fails_its_check():
    """the opening's two lines, by behaviour: an unlisted narration is a WARN and the test is filmed; a narration that does not fit its timing file stops before the mux"""
    v, w, h, b = voiced(); listed_as(v, {})
    rc, out = real_render_video(v, w, '--opening')
    assert rc == 0 and 'WARN hook:' in out and 'CALL mux read' in out, (rc, out[-2000:])
    tone(h, 5)      # 5 s of voice for 2 s of timings
    rc, out = real_render_video(v, w, '--opening')
    assert rc == 1 and 'FAIL hook:' in out and 'RENDER: a narration check failed' in out and 'CALL mux read' not in out, (rc, out[-2000:])


def test_a_media_json_that_cannot_be_read_after_the_tail_job_costs_no_result():
    """fourth counted round: the note after the PAID job raised on a media.json that had become unreadable during the render (a half-saved edit), and the render ended in
    'the cloud tail stopped' before the records of the fetched films were written"""
    v, w, h, b = fixture(); import huggingface_hub
    with World() as W:
        job = W.api.run_job_body

        def meanwhile(key): job(key); (v / 'media.json').write_text('{half')
        W.api.run_job_body = meanwhile; out = io.StringIO(); lost = None
        with Patched((huggingface_hub, 'HfApi', lambda: W.api)), contextlib.redirect_stdout(out):
            try: res = CT.render_step(v, w, h, b, 'HEAD', 'RETRY')
            except SystemExit as e: lost = str(e)
        assert lost is None, f'the result of a paid tail job was lost to an error after it: {lost}'
        said_ = out.getvalue()
        assert res['rc'] == 1 and (w / 'upload-1080p.mp4').exists() and (w / 'phone-720p.mp4').exists() and len(W.rows('ACTUAL')) == 1, res
        assert 'WARNING: after the tail job, media.json could not be compared with the narration in the film' in said_ and 'repair media.json, then run the delivery check' in said_, said_[-900:]
    for text in ('', '[]', '7', 'null', json.dumps(dict(folder=7, files={})), json.dumps(dict(repo_id=7, folder='videos/x/', files={})), json.dumps(dict(folder='videos/x/', files=[])),
                 json.dumps(dict(folder='videos/x/', files={'voice/body.wav': 7, 'voice/hook.wav': {'sha256': 7}}))):      # every other wrong form: a line, never an exception
        (v / 'media.json').write_text(text); out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.narration_note(v, [h, b])
        assert out.getvalue().startswith('WARNING'), (text, out.getvalue())


def test_the_narration_command_refuses_what_it_cannot_list_and_changes_nothing():
    """fourth counted round: the file form's own check (the three names, each once, each a file that is here) had no test that went red without it. It is one rule now
    (voice_check.list_plan), asked by the command and by every line that prints a command."""
    v, w, h, b = voiced(); listed_as(v, {'voice/hook.wav': entry(h)}); run = w / 'voice'; run.mkdir(exist_ok=True)
    take = run / 'take.wav'; tone(take, 1); twin = run / 'body.wav'; tone(twin, 3.05); before = (v / 'media.json').read_bytes()
    for label, files, why in (('another name', [take], str(take)), ('a file that is not here', [run / 'hook.wav'], str(run / 'hook.wav')), ('a name given twice', [b, twin], 'a name is given twice'), ('a wrong name beside a right one', [b, take], str(take))):
        with World() as W:
            stopped = None
            try: follow(voice_check.list_command(v, files), W)
            except AssertionError as e: stopped = str(e)
            assert stopped and 'NARRATION: name each of hook_mix.wav, hook.wav, body.wav once, as a file that is here' in stopped and why in stopped and 'Nothing was changed' in stopped, (label, stopped)
            assert (v / 'media.json').read_bytes() == before and not W.api.uploaded, (label, 'the list or the dataset changed')
        assert narration_args(voice_check.remedy(v, files)) is None, (label, 'a line must not print a command that the command itself refuses')
    with World() as W:      # the folder form: a mistyped file name is not taken for a run folder (it would list the video folder's files instead)
        stopped = None
        try: follow(f"{voice_check.NARRATION_CMD} {shlex.quote(str(v))} {shlex.quote(str(run / 'body.wva'))}", W)
        except AssertionError as e: stopped = str(e)
        assert stopped and 'is neither a run folder nor a .wav file' in stopped and (v / 'media.json').read_bytes() == before and not W.api.uploaded, stopped
    with World() as W:      # media.json becomes unreadable WHILE the wavs are uploaded: words that say what is done (the upload) and what is not (the list), never a traceback
        real = W.api.create_commit

        def meanwhile(**k): (v / 'media.json').write_text('{half'); return real(**k)
        W.api.create_commit = meanwhile; stopped = None
        try: follow(voice_check.list_command(v, [b]), W)
        except AssertionError as e: stopped = str(e)
        assert stopped and 'the wavs are on the dataset' in stopped and 'Nothing was listed: repair media.json and run the same command again' in stopped and (v / 'media.json').read_text() == '{half', stopped
    (v / 'media.json').write_bytes(before)
    # the list CHANGES while the wavs are uploaded (minutes): another command lists a new mix with its plain hook. This command decided before its upload to REPLACE the hook and REMOVE the old
    # mix; carried out now it would take the other command's new mix off the list. Its plan is asked again under the lock and no longer holds: a stop in words, the other command's list untouched
    mix2, hook2 = run / 'hook_mix.wav', run / 'hook.wav'; tone(mix2, 2.2); tone(hook2, 2.3)
    listed_as(v, {'voice/hook_mix.wav': dict(sha256='1' * 64), 'voice/hook.wav': dict(sha256='2' * 64), 'voice/body.wav': entry(b)})
    with World() as W:
        real = W.api.create_commit

        def another_command(**k): listed_as(v, {'voice/hook_mix.wav': entry(mix2), 'voice/hook.wav': entry(hook2), 'voice/body.wav': entry(b)}); return real(**k)
        W.api.create_commit = another_command; stopped = None
        try: follow(voice_check.list_command(v, [h]), W)
        except AssertionError as e: stopped = str(e)
        assert stopped and 'the list in' in stopped and 'changed while they were uploaded' in stopped and 'Nothing was listed: run the same command again' in stopped, stopped
        assert listed_files(v) == {'voice/hook_mix.wav': entry(mix2), 'voice/hook.wav': entry(hook2), 'voice/body.wav': entry(b)}, ("the other command's entries must be as it left them", listed_files(v))
    (v / 'media.json').write_bytes(before)
    # a mix entry that is listed as nothing at all (an empty string, null) is an entry too: taken off the list by the command that says REMOVES, not left behind in silence
    for empty in ('', None, {}, 0, False):
        listed_as(v, {'voice/hook_mix.wav': empty, 'voice/hook.wav': dict(sha256='2' * 64), 'voice/body.wav': entry(b)})
        with World() as W: text = follow(voice_check.list_command(v, [h]), W)
        assert 'voice/hook_mix.wav' not in listed_files(v) and 'voice/hook_mix.wav is REMOVED from the list' in text and listed_files(v)['voice/hook.wav']['sha256'] == CT.sha256(h), (empty, text, listed_files(v))


def test_render_video_checks_the_narration_and_stops_before_anything_is_launched():
    t = (ROOT / 'pipeline/render/engine/render_video.py').read_text()
    check, stop = "ok, lines = voice_check.check(video, work, 'render', hook=hook_wav, body=body_wav, sums=SUMS)", "\nif not ok: sys.exit('RENDER: a narration check failed"
    assert check in t and stop in t[t.index(check):], 'a full render no longer checks the narration, or no longer stops on a FAIL'
    a = t.index(check); b = t.index(stop, a)
    assert a < b < t.index('cloud_tail.pushed_head()') < t.index('cloud_render.launch_step(')
    opening = "ok, lines = voice_check.check(video, work, 'opening', hook=aud, body=body_wav, sums=SUMS); print('\\n'.join(lines))\n    if not ok: sys.exit('RENDER: a narration check failed"
    assert opening in t and t.index(opening) < t.index("hd = dur(work / 'hook_v.mp4')"), 'the opening test prints the narration lines and stops on a FAIL before it films on'


def test_the_tail_job_sets_up_only_and_runs_the_commit_s_own_code():
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); compile(s, 'run_tail', 'exec')
    head = s[s.index("with open(log, 'w') as out:"):s.index('    def sh(cmd, **k):')]; log = pathlib.Path(tempfile.mkdtemp()) / 'tail.log'      # the log's first line, run as it stands: a job that dies in its setup is still known by it
    exec(head + '    pass\n', dict(log=log, os=types.SimpleNamespace(environ={'RUN': 'run-7'})))
    assert log.read_text() == 'TAIL: run run-7\n', log.read_text()
    assert "cloud_tail.py'), 'job'" in s and 'git checkout -q {COMMIT}' in s and "put([(log, 'tail.log'), (W / 'result.json', 'result.json')])" in s and s.index('if rc:\n    put([(log') < s.index("(W / 'result.json', 'result.json')])")


# ---------- media.json typed wrongly by hand: every field this change reads, every wrong type, at every place that reads it. No cell may end in a traceback ----------
WRONG = {'a number': 7, 'a decimal': 1.5, 'true': True, 'null': None, 'a list': ['x'], 'an object': {'a': 1}, 'an empty string': ''}
KEEPS_THE_PROOF = ('"folder"', '"repo_id"', '"note"', 'the size of', 'the what of')      # states that leave voice/hook.wav and voice/body.wav listed with their sha256 in a list that can be read


def typed_states(h, b):
    """-> {label: the text of media.json}: the good list (both wavs listed with their bytes) with ONE thing typed wrongly"""
    good = dict(repo_id=C.REPO, folder='videos/2026-12-21-fixture/', files={'voice/hook.wav': dict(what='narration', **entry(h)), 'voice/body.wav': dict(what='narration', **entry(b))}, note='a note')
    S = {'the file is empty': '', 'the file is not JSON': '{half', 'the file is a list': '[]', 'the file is a number': '7', 'the file is a string': '"x"', 'the file is null': 'null', 'the file is true': 'true'}
    put = lambda label, m: S.__setitem__(label, json.dumps(m))
    put('"files" is an empty list', {**good, 'files': []})
    for k, val in WRONG.items():
        for name in ('files', 'folder', 'repo_id', 'note'): put(f'"{name}" is {k}', {**good, name: val})
        put(f'the entry voice/body.wav is {k}', {**good, 'files': {**good['files'], 'voice/body.wav': val}})
        for name in ('sha256', 'size', 'what'): put(f'the {name} of voice/body.wav is {k}', {**good, 'files': {**good['files'], 'voice/body.wav': {**good['files']['voice/body.wav'], name: val}}})
        put(f'the entry voice/hook_mix.wav is {k} (no mix on this machine)', {**good, 'files': {**good['files'], 'voice/hook_mix.wav': val}})
    return S


def typed_readers(v, w, h, b, film_, sums):
    """-> {place: ask}. ask() -> its stop lines ([] = no stop); a SystemExit is a stop in words. The two command forms run the command itself."""
    FW = ('FAIL', 'WARN')

    def render(stage, download):
        def ask():
            hook = voice_check.pick_narration(v, w, 'hook'); body = voice_check.pick_narration(v, w, 'body', download=download)
            return [l for l in voice_check.check(v, w, stage, hook=hook, body=body)[1] if l.startswith(FW)]
        return ask

    def command(*files):
        def ask():
            with World() as W: follow(voice_check.list_command(v, files), W)
            return []
        return ask

    def note():
        out = io.StringIO()
        with contextlib.redirect_stdout(out): CT.narration_note(v, [h, b], sums)
        return out.getvalue().splitlines()
    spec = importlib.util.spec_from_file_location('pre_albert_for_the_grid', ROOT / 'scripts/pre_albert.py'); PA = importlib.util.module_from_spec(spec); spec.loader.exec_module(PA)
    nr = {p: dict(file=f.name, sha256=sums[p], **{'from': 'the video folder (voice/)'}) for p, f in (('hook', h), ('body', b))}
    return {'opening test (its warning)': render('opening', False), 'full render and draft (the same lines)': render('render', True),
            'delivery check: the narration check': lambda: [l for l in voice_check.check(v, None, 'render')[1] if l.startswith(FW)],
            'delivery check: the inputs as they are now': lambda: voice_check.input_record(v, 'render') and [],
            'delivery check: the film line': lambda: [x for x in (voice_check.film_narration(v, film_, p, nr[p]) for p in ('hook', 'body')) if x],
            'delivery check: is the film listed': lambda: PA.media_check(v, film_, True)[0],
            'narration command, folder form': command(), 'narration command, file form': command(h, b),
            'after the tail job (the note)': note, 'preview sample': lambda: [x for x in [voice_check.not_the_listed(v, b)] if x]}


def typed_cell(ask):
    """one cell: ask; follow every command a stop prints (the real command, at most 3 turns); -> what happened in words. Anything that is not a stop (a TypeError, a KeyError, a command
    that a printed line names and that then refuses) is raised: the caller counts it as a traceback."""
    def stops():
        try: return list(ask())
        except SystemExit as e: return [str(e)]
        except AssertionError as e:      # follow(): the command itself stopped, with words
            if 'the printed command stopped: ' in str(e): return [str(e).split('the printed command stopped: ', 1)[1]]
            raise
    got = stops(); turns = 0
    if not got: return 'no stop'
    while turns < 3 and any(narration_args(s) for s in got):
        with World() as W: follow(next(s for s in got if narration_args(s)), W)      # a printed command that refuses or crashes raises here
        turns += 1; got = stops()
    return 'stop in words' if not turns else 'stop with a command; followed: ' + ('no stop left' if not got else 'a stop in words is left')


def gate_lines(out):
    """the FAIL lines of a pre_albert.py report that are about the list (the fixture's film is listed nowhere and has no reviews: those lines are always there)"""
    return [l for l in out.splitlines() if l.startswith('FAIL') and 'media.json' in l and 'is not listed in media.json under files with that sha256' not in l]


def typed_grid(real_entries=None):
    """-> ({(state, place): outcome}, [what went wrong]). real_entries=(first, last): the real render_video.py (stand-in tail) and the real pre_albert.py as well, for those states (about 12 s a state)."""
    import huggingface_hub
    v, w, h, b = voiced(); film_ = w / 'hook_v.mp4'; sums = dict(hook=CT.sha256(h), body=CT.sha256(b)); states = typed_states(h, b)
    (v / 'media.json').write_text(json.dumps(dict(repo_id=C.REPO, folder='videos/2026-12-21-fixture/', files={'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})))
    voice_check.write_record(film_, v, 'render', {'hook': h, 'body': b}, w)
    cells, wrong = {}, []

    def no_hub(*a, **k): raise OSError('no hub in this test')
    with Patched((huggingface_hub, 'hf_hub_download', no_hub), (voice_check, 'wav_seconds', lambda f: 2.0 if pathlib.Path(f).name.startswith('hook') else 3.0)):      # the lengths are not what this grid asks
        readers = typed_readers(v, w, h, b, film_, sums)
        for label, text in states.items():
            for place, ask in readers.items():
                (v / 'media.json').write_text(text)
                try: cells[label, place] = typed_cell(ask)
                except Exception as e: cells[label, place] = f'TRACEBACK {type(e).__name__}: {str(e)[:160]}'; wrong.append(f'{label} | {place}: {type(e).__name__}: {str(e)[:300]}')
    if real_entries:
        (v / 'script.md').write_text('# t\n'); voice_check.write_record(film_, v, 'render', {'hook': h, 'body': b}, w, sums=sums, inputs=dict(voice_check.files_record(v, 'render')))      # the gate wants a script; the renders are asked without one
        for label, text in list(states.items())[real_entries[0]:real_entries[1]]:
            (v / 'script.md').unlink(missing_ok=True)
            for place, flags in (('REAL render_video.py --opening', ('--opening',)), ('REAL render_video.py (full render)', ()), ('REAL render_video.py --draft', ('--draft', '--chunks'))):
                (v / 'media.json').write_text(text); rc, out = real_render_video(v, w, *flags)
                went_on = ('CALL film jobs' in out) if not flags else ('CALL local tail' in out or 'CALL mux read' in out)
                cells[label, place] = 'TRACEBACK' if 'Traceback' in out else ('goes on and says WARN' if 'WARN hook' in out or 'WARN body' in out else 'no stop') if went_on else 'stop with a command' if 'cloud_tail.py narration' in out else 'stop in words'
                if 'Traceback' in out or (not went_on and rc == 0): wrong.append(f'{label} | {place}: exit {rc}: {out[-300:]}')
            (v / 'script.md').write_text('# t\n'); (v / 'media.json').write_text(text); rc, out = gate(v, film_, '--render'); place = 'REAL pre_albert.py --render'
            lines = gate_lines(out)
            cells[label, place] = 'TRACEBACK' if 'Traceback' in out else 'no stop' if not lines else 'stop with a command' if any('cloud_tail.py narration' in l for l in lines) else 'stop in words'
            if 'Traceback' in out or rc == 0: wrong.append(f'{label} | {place}: exit {rc}: {out[-300:]}')
    return cells, wrong


def test_no_wrong_type_in_media_json_ends_in_a_traceback_or_lets_unproven_narration_through():
    """fourth counted round: a sha256 typed as a number was read as no sum, the stop printed the listing command, and that command crashed ('int' object is not subscriptable). Every
    field, every wrong type, every place that reads the list: a stop in words, or a stop whose printed command works when followed, or (where the narration is still proven) no stop."""
    cells, wrong = typed_grid()
    assert not wrong, f'{len(wrong)} cell(s) ended in an error instead of a stop:\n' + '\n'.join(wrong)
    must_stop = ('full render and draft (the same lines)', 'delivery check: the narration check', 'delivery check: the film line')
    film_line_exempt = 'the entry voice/hook_mix.wav is'      # the film's own hook.wav IS listed with its bytes there; the broken mix entry is stopped by the narration check of the same delivery check
    open_ = [f'{label} | {place}' for (label, place), got in cells.items() if place in must_stop and got == 'no stop' and not label.startswith(KEEPS_THE_PROOF) and not (place == must_stop[2] and label.startswith(film_line_exempt))]
    assert not open_, 'narration that the list no longer proves went through:\n' + '\n'.join(open_)
    shut = [f'{label} | {place}: {got}' for (label, place), got in cells.items() if place in must_stop and got != 'no stop' and label.startswith(KEEPS_THE_PROOF)]
    assert not shut, 'a list that still proves the narration was refused:\n' + '\n'.join(shut)
    for label in [f'the sha256 of voice/body.wav is {k}' for k in WRONG]:      # the row of the finding itself
        assert cells[label, 'full render and draft (the same lines)'] == 'stop with a command; followed: no stop left', (label, cells[label, 'full render and draft (the same lines)'])
        assert cells[label, 'narration command, file form'] == 'no stop', (label, cells[label, 'narration command, file form'])
    for (label, place), got in cells.items():      # a folder or a dataset name that is not text: the command refuses in words before anything is uploaded (the stand-in hub would take any name)
        if label.startswith(('"folder"', '"repo_id"')) and place.startswith('narration command'): assert got == 'stop in words', (label, place, got)
    # the real entries on the states that broke something once: render_video.py (opening, full, draft) and pre_albert.py end in words too
    v, w, h, b = voiced(); (v / 'script.md').write_text('# t\n'); film_ = w / 'hook_v.mp4'; states = typed_states(h, b)
    listed_as(v, {'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)}); voice_check.write_record(film_, v, 'render', {'hook': h, 'body': b}, w); (v / 'script.md').unlink()
    for label in ('the sha256 of voice/body.wav is a number', '"files" is a list', 'the file is not JSON', '"folder" is a number'):
        for flags in (('--opening',), (), ('--draft', '--chunks')):
            (v / 'media.json').write_text(states[label]); rc, out = real_render_video(v, w, *flags)
            assert 'Traceback' not in out and rc in (0, 1, 7), (label, flags, rc, out[-1200:])
            if label.startswith(KEEPS_THE_PROOF): assert rc == (0 if flags else 7), (label, flags, 'a list that still proves the narration stopped a render', rc, out[-1200:])
            elif flags != ('--opening',): assert rc == 1 and 'CALL film jobs' not in out and 'CALL local tail' not in out, (label, flags, 'unproven narration reached a film', rc, out[-1200:])
    (v / 'script.md').write_text('# t\n')
    (v / 'media.json').write_text(json.dumps(dict(repo_id=C.REPO, folder='videos/2026-12-21-fixture/', files={'voice/hook.wav': entry(h), 'voice/body.wav': entry(b)})))
    rc, out = gate(v, film_, '--render'); assert 'Traceback' not in out and not gate_lines(out), ('with the good list the delivery check has no line about the list', gate_lines(out))
    for label, words in (('"files" is a list', 'cannot be read as a JSON object'), ('the sha256 of voice/body.wav is a number', 'media.json lists voice/body.wav without a usable sha256')):
        (v / 'media.json').write_text(states[label]); rc, out = gate(v, film_, '--render')
        assert rc == 1 and 'Traceback' not in out and any(l.startswith('FAIL VOICE') and words in l for l in gate_lines(out)), (label, rc, out[-1500:])


def types_table(first=0, last=None):
    """`python3 tests/test_cloud_tail.py types-table [first last]`: the grid as a table, every cell RUN: the ten places in this process for every state, and for the states first..last the
    real render_video.py (opening, full, draft; stand-in tail) and the real pre_albert.py as well (about 12 s a state: run it in slices)"""
    cells, wrong = typed_grid(real_entries=(first, last)); states = list(dict.fromkeys(s for s, _ in cells))[first:last]; places = list(dict.fromkeys(p for s, p in cells if s == states[0]))
    short = {'no stop': 'goes on', 'stop in words': 'words', 'stop with a command': 'command', 'stop with a command; followed: no stop left': 'command, works', 'stop with a command; followed: a stop in words is left': 'command, works; then words'}
    if not first: print('| media.json | ' + ' | '.join(places) + ' |\n|' + '---|' * (len(places) + 1))
    for s in states: print(f'| {s} | ' + ' | '.join(short.get(cells[s, p], cells[s, p]) for p in places) + ' |')
    print(f'\nSLICE {first}..{last}: {len(states)} states x {len(places)} places = {len(states) * len(places)} cells run; cells of the whole grid that ended in an error instead of a stop: {len(wrong)}' + ''.join('\n- ' + x for x in wrong))
    return 1 if wrong else 0


# ---------- practice pass 2 ----------
NOTHING_LISTED = lambda *a, **k: []      # the worst moment of the hub: a listing that answers, and answers nothing


def cancels(W):
    """-> the list every cancel_job call of this world lands in"""
    got = []; W.api.cancel_job = lambda **k: got.append(k['job_id']); return got


def followed(what, fn):
    with contextlib.redirect_stdout(io.StringIO()) as out: rc = must(what, fn)
    return rc, out.getvalue()


def test_a_made_result_outlives_inputs_that_changed_and_changed_back():
    """practice pass 2, 2A-1 (money): the finished job of the first inputs was rewritten as 'made nothing' when the inputs changed; restored, ONE empty listing bought it again"""
    v, w, h, b = fixture()
    with World() as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; kept = w / 'body.kept'; shutil.copy(b, kept)
        tone(b, 3.02); end, out = ends(W, v, w, h, b)
        assert end == 'ran' and len(W.api.launched) == 2, (end, out[-900:])
        old = paidjob.find(tag=first); assert old['state'] == 'closed' and old['stage'] == 'COMPLETED' and not old['fetched'], old
        shutil.copy(kept, b); real = W.api.list_repo_tree; W.api.list_repo_tree = NOTHING_LISTED
        end, out = ends(W, v, w, h, b)
        assert len(W.api.launched) == 2 and first in end and 'no tail job is launched' in end, (len(W.api.launched), end, out[-900:])
        W.api.list_repo_tree = real; end, out = ends(W, v, w, h, b)      # "run the same command again"
        assert end == 'ran' and len(W.api.launched) == 2 and len(W.rows('ESTIMATE')) == 2 and len(W.rows('ACTUAL')) == 2, (end, len(W.api.launched))


def test_abandon_on_a_job_that_had_just_completed_keeps_its_result():
    """practice pass 2, 2A-1 (money): `abandon`, the command the stops print, met a COMPLETED job; the same render with one empty listing then paid for it a second time"""
    v, w, h, b = fixture()
    with World() as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; cancelled = cancels(W)
        rc, said_ = followed('abandon', lambda: paidjob.abandon(W.api, first))
        assert rc == 0 and not cancelled and 'fetches it for $0' in said_, (rc, cancelled, said_)
        real = W.api.list_repo_tree; W.api.list_repo_tree = NOTHING_LISTED; end, out = ends(W, v, w, h, b)
        assert len(W.api.launched) == 1 and 'no tail job is launched' in end, (len(W.api.launched), end, out[-900:])
        W.api.list_repo_tree = real; end, out = ends(W, v, w, h, b)
        assert end == 'ran' and len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1 and (w / 'upload-1080p.mp4').exists(), (end, len(W.api.launched))


def test_a_fresh_clone_names_and_books_the_running_job_of_other_inputs_and_launches_nothing():
    """practice pass 2, 2A-2 (money): no records here (fresh clone), a healthy hub, a RUNNING tail job of this video for other inputs: a second job was launched beside it, unnamed and never booked"""
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; cancelled = cancels(W)
        shutil.rmtree(W.d / 'state'); (W.d / 'state').mkdir(); W.ledger.unlink(); tone(b, 3.02)
        end, out = ends(W, v, w, h, b)
        assert len(W.api.launched) == 1 and first in end and 'OTHER inputs' in end and 'Nothing was launched' in end and 'abandon' not in end, (len(W.api.launched), end, out[-900:])
        r = paidjob.find(tag=first); assert r and r['state'] == 'open' and r['job_id'] and len(W.rows('ESTIMATE')) == 1 and not cancelled, r
        W.api.stage = 'COMPLETED'; W.api.fail = False; end, out = ends(W, v, w, h, b)      # "run the same command again after that"
        assert end == 'ran' and len(W.api.launched) == 2 and len(W.rows('ACTUAL')) == 2 and paidjob.find(tag=first)['state'] == 'closed', (end, W.rows('ACTUAL'))


def test_only_a_job_that_is_out_and_has_no_record_is_taken_up_for_other_inputs():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # a fresh clone and a job that has ENDED: not taken up (its rows are in the ledger of the clone that launched it)
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; shutil.rmtree(W.d / 'state'); (W.d / 'state').mkdir(); tone(b, 3.02)
        W.api._jobs[0].status.stage = 'ERROR'; W.api.stage = 'RUNNING'; W.api.fail = False
        end, out = ends(W, v, w, h, b, stopped_client)
        assert not paidjob.find(tag=first) and len(W.api.launched) == 2, (end, out[-600:])
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # a launch cut off between the job and its record: the record there is goes on, with who waits for it
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; other = subprocess.Popen(['sleep', '60'])
        try:
            paidjob.save(dict(paidjob.find(tag=first), job_id=None, stage=None, waiters=[dict(pid=other.pid, started=CT._proc_started(other.pid), work='/another/work')]))
            tone(b, 3.02); W.api.fail = False
            end, out = ends(W, v, w, h, b, stopped_client)
            assert 'is left to that render' in out and (paidjob.find(tag=first).get('waiters') or [{}])[0].get('work') == '/another/work', (end, out[-900:])
        finally: other.kill(); other.wait()


def test_an_ended_job_of_other_inputs_whose_cost_cannot_be_read_is_said_to_have_ended():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; tone(b, 3.02); real = W.api.inspect_job; W.api.stage = 'ERROR'; n = [0]

        def second(**k):
            n[0] += 1
            if n[0] == 2: raise ConnectionError('refused')
            return real(**k)
        W.api.inspect_job = second
        end, out = ends(W, v, w, h, b, stopped_client)
        assert first in end and 'has ended, but its cost could not be read' in end and len(W.api.launched) == 1 and not W.rows('ACTUAL'), (end, out[-600:])


def _completed_and_not_shown(W, v, w, h, b):
    """a job that COMPLETED, its record open and saying so, its result not listed -> the run's tag"""
    killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; W.api.stage = 'COMPLETED'; W.api.list_repo_tree = NOTHING_LISTED
    end, out = ends(W, v, w, h, b); r = paidjob.find(tag=first)
    assert len(W.api.launched) == 1 and r['state'] == 'open' and r['stage'] == 'COMPLETED', (end, r)
    return first


def test_a_paid_again_run_that_launches_nothing_changes_nothing():
    """practice pass 2, P2B-1 (money): YS_TAIL_AGAIN=1 closed the finished run before the launch; refused or failed, the next PLAIN command paid for a second job"""
    def money_no(*a, **k): return False, ['REFUSED: over the budget']

    def no_upload(**k): raise ConnectionError('the upload failed')

    def hub_refuses(**k): e = RuntimeError('402 Payment Required'); e.response = types.SimpleNamespace(status_code=402); raise e
    for how in ('paid jobs off', 'the spec upload fails', 'the money rule refuses', 'the hub refuses the job'):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            first = _completed_and_not_shown(W, v, w, h, b); before = paidjob.find(tag=first); real_up, real_run = W.api.upload_file, W.api.run_job
            os.environ['YS_TAIL_AGAIN'] = '1'
            try:
                if how == 'paid jobs off': os.environ['YS_PAID_JOBS'] = 'off'
                if how == 'the spec upload fails': W.api.upload_file = no_upload
                if how == 'the hub refuses the job': W.api.run_job = hub_refuses
                with Patched((C, 'guard', money_no if how == 'the money rule refuses' else C.guard)): end, out = ends(W, v, w, h, b)
            finally: os.environ.pop('YS_TAIL_AGAIN'); os.environ.pop('YS_PAID_JOBS', None)
            W.api.upload_file, W.api.run_job = real_up, real_run
            r = paidjob.find(tag=first)
            assert end != 'ran' and len(W.api.launched) == 1 and (r['state'], r['stage'], r['fetched']) == (before['state'], before['stage'], before['fetched']), (how, end, r)
            end, out = ends(W, v, w, h, b)      # the next plain command
            assert len(W.api.launched) == 1, (how, 'the plain command paid for a second job', end, out[-900:])
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # a launch whose reply is lost: a job may exist, the NEW run holds the guard
        first = _completed_and_not_shown(W, v, w, h, b)

        def lost(**k): raise ConnectionError('the reply was lost')
        real_run, W.api.run_job = W.api.run_job, lost; os.environ['YS_TAIL_AGAIN'] = '1'
        try: end, out = ends(W, v, w, h, b)
        finally: os.environ.pop('YS_TAIL_AGAIN')
        W.api.run_job = real_run; open_ = [r for r in paidjob.records('tail', v.name) if r['state'] == 'open']
        assert len(open_) == 1 and open_[0]['tag'] != first and paidjob.find(tag=first)['stage'] == 'NO_OUTPUT', (end, open_)
        end, out = ends(W, v, w, h, b)
        assert len(W.api.launched) == 1 and 'abandon' in end, (end, out[-600:])
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # and one that does launch gives the old run up
        first = _completed_and_not_shown(W, v, w, h, b); W.api.fail = False; del W.api.list_repo_tree; os.environ['YS_TAIL_AGAIN'] = '1'
        try: end, out = ends(W, v, w, h, b)
        finally: os.environ.pop('YS_TAIL_AGAIN')
        old = paidjob.find(tag=first)
        assert end == 'ran' and len(W.api.launched) == 2 and old['state'] == 'closed' and old['stage'] == 'NO_OUTPUT', (end, len(W.api.launched), old)


def test_abandon_never_cancels_a_tail_job_that_is_out():
    """every stop that prints `abandon` may be followed at the worst moment: the job still runs, or the hub gives no answer"""
    def no_answer(**k): raise ConnectionError('refused')

    def not_found(**k): raise NotFound()
    for moment, stage in (('running', 'RUNNING'), ('scheduling', 'SCHEDULING'), ('no answer', None), ('a 404 while it runs', 404)):
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; cancelled = cancels(W); real = W.api.inspect_job
            if stage is None: W.api.inspect_job = no_answer
            elif stage == 404: W.api.inspect_job = not_found
            else: W.api.stage = stage
            rc, said_ = followed(f'abandon, {moment}', lambda: paidjob.abandon(W.api, first))
            assert rc == 1 and not cancelled and paidjob.find(tag=first)['state'] == 'open' and not W.rows('ACTUAL') and '--cancel' not in said_, (moment, rc, cancelled, said_)
            rc, said_ = followed(f'reconcile, {moment}', lambda: paidjob.reconcile(W.api))
            assert not cancelled and paidjob.find(tag=first)['state'] == 'open' and not W.rows('ACTUAL'), (moment, said_)
            W.api.inspect_job = real; W.api.stage = 'RUNNING'
            for again in ('', '1'):      # the same command again, plain and with YS_TAIL_AGAIN=1: the job is taken up, nothing is launched
                os.environ['YS_TAIL_AGAIN'] = again
                try: end, out = ends(W, v, w, h, b, stopped_client)
                finally: os.environ.pop('YS_TAIL_AGAIN')
                assert len(W.api.launched) == 1 and not cancelled, (moment, again, end)
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # ending it on purpose is its own switch
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; got = []

        def cancel(**k): got.append(k['job_id']); W.api.stage = 'CANCELED'
        W.api.cancel_job = cancel
        assert hasattr(paidjob, 'main'), 'the command line cannot be run on a given hub'

        def refused(**k): raise ConnectionError('refused')
        W.api.cancel_job = refused
        rc, said_ = followed('abandon --cancel, the cancel refused', lambda: paidjob.main(['abandon', first, '--cancel'], W.api))
        assert rc == 1 and 'the cancel did not go through' in said_ and paidjob.find(tag=first)['state'] == 'open', (rc, said_)
        W.api.cancel_job = cancel
        rc, said_ = followed('abandon without --cancel', lambda: paidjob.main(['abandon', first], W.api))
        assert rc == 1 and not got, (rc, got, said_)
        rc, said_ = followed('abandon --cancel', lambda: paidjob.main(['abandon', first, '--cancel'], W.api))
        assert rc == 0 and got and paidjob.find(tag=first)['stage'] == 'CANCELED', (rc, got, said_)
    for listed in (True, False):      # "it may exist ... if none exists: abandon": it does exist and runs, and the job list shows it, or for once shows nothing
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:
            killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; cancelled = cancels(W)
            r = paidjob.find(tag=first); paidjob.save(dict(r, job_id=None, stage=None, launching=r['created'], waiters=[])); real = W.api.list_jobs
            if not listed: W.api.list_jobs = lambda **k: []
            rc, said_ = followed('abandon of a launch never seen', lambda: paidjob.abandon(W.api, first))
            W.api.list_jobs = real
            assert rc == (1 if listed else 0) and not cancelled, (listed, rc, said_)
            end, out = ends(W, v, w, h, b, stopped_client)
            assert len(W.api.launched) == 1 and not cancelled, (listed, 'a second job beside the one that runs', end)


def test_again_on_a_job_that_has_its_result_fetches_it():
    v, w, h, b = fixture()
    with World() as W:
        killed_after_launch(W, v, w, h, b); os.environ['YS_TAIL_AGAIN'] = '1'
        try: end, out = ends(W, v, w, h, b)
        finally: os.environ.pop('YS_TAIL_AGAIN')
        assert end == 'ran' and len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1, (end, len(W.api.launched))


def test_no_failed_call_books_a_tail_job_at_the_worst_case():
    """practice pass 2, P2B-3: a record closed without its cost row, one failed call: the worst case was booked for good"""
    def fails(**k): raise ConnectionError('refused')

    def not_found(**k): raise NotFound()
    for state in ('closed', 'open'):
        for how in ('error', 'a 404 before its time', 'only the second call fails'):
            v, w, h, b = fixture()
            with World(fail=True, stage='RUNNING') as W:
                killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; r = paidjob.find(tag=first)
                if state == 'closed': paidjob.save(dict(r, state='closed', stage='ERROR'))
                real = W.api.inspect_job; W.api.stage = 'ERROR'; n = [0]

                def second(**k):
                    n[0] += 1
                    if n[0] == 2: raise ConnectionError('refused')
                    return real(**k)
                W.api.inspect_job = fails if how == 'error' else not_found if how == 'a 404 before its time' else second
                followed('reconcile', lambda: paidjob.reconcile(W.api))
                assert not W.rows('ACTUAL') and not paidjob.find(tag=first)['actual_written'], (state, how, W.rows('ACTUAL'), paidjob.find(tag=first))
                W.api.inspect_job = real; followed('reconcile', lambda: paidjob.reconcile(W.api))
                assert len(W.rows('ACTUAL')) == 1 and paidjob.find(tag=first)['actual_written'], (state, how, 'never booked once the hub answered')
        v, w, h, b = fixture()
        with World(fail=True, stage='RUNNING') as W:      # long after its time a 404 is an answer: the job is gone, and it is booked at the worst case
            killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; r = paidjob.find(tag=first)
            paidjob.save(dict(r, created='2026-01-01T00:00:00Z', state=state, stage='ERROR' if state == 'closed' else 'RUNNING')); W.api.inspect_job = not_found
            followed('reconcile', lambda: paidjob.reconcile(W.api))
            assert len(W.rows('ACTUAL')) == 1, (state, 'a job long gone is never booked', paidjob.find(tag=first))
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:      # abandon whose cost cannot be read stays open and says so
        killed_after_launch(W, v, w, h, b); first = W.api.launched[0]['labels']['ys_run']; real = W.api.inspect_job; W.api.stage = 'ERROR'; n = [0]

        def second(**k):
            n[0] += 1
            if n[0] == 2: raise ConnectionError('refused')
            return real(**k)
        W.api.inspect_job = second
        rc, said_ = followed('abandon', lambda: paidjob.abandon(W.api, first))
        assert rc == 1 and not W.rows('ACTUAL') and paidjob.find(tag=first)['state'] == 'open' and 'logged' not in said_, (rc, said_)


def test_a_cancelled_job_is_booked_by_what_the_hub_shows_of_it_never_always_at_the_worst_case():
    """sweep after practice pass 2 (class: a cancelled job booked at the worst case): the hub gives a CANCELED job no durations and no end time, so EVERY cancelled job was booked at price x timeout.
    The table: the answer's shape x the kind of job x the path that books it."""
    import datetime
    utc = datetime.timezone.utc; now = datetime.datetime.now(utc); ago = lambda s: now - datetime.timedelta(seconds=s); PRICE, TIMEOUT = 0.6, 3600; WORST = round(TIMEOUT / 3600 * PRICE, 4)
    job = lambda stage, **k: types.SimpleNamespace(id='j1', labels={}, status=types.SimpleNamespace(stage=stage), **k)
    shapes = (      # name, the hub's answer, the least and the most that may be booked, words the row must carry
        ('cancelled before it got a machine', lambda: job('CANCELED', created_at=ago(600), started_at=None, finished_at=None, durations=None), 0, 0, 'cancelled before it got a machine'),
        ('cancelled 3 minutes after its start', lambda: job('CANCELED', created_at=ago(200), started_at=ago(180), finished_at=None, durations=None), 0.03, 0.0305, 'at most'),
        ('cancelled, its start without a time zone', lambda: job('CANCELED', created_at=ago(200), started_at=ago(180).replace(tzinfo=None), finished_at=None, durations=None), 0.03, 0.0305, 'at most'),
        ('cancelled, started longer ago than its timeout', lambda: job('CANCELED', created_at=ago(9000), started_at=ago(8000), finished_at=None, durations=None), WORST, WORST, 'at most'),
        ('cancelled, a start in the future', lambda: job('CANCELED', created_at=ago(10), started_at=ago(-500), finished_at=None, durations=None), 0, 0, 'at most'),
        ('cancelled, the hub gives its running time', lambda: job('CANCELED', created_at=ago(600), started_at=ago(500), finished_at=None, durations=types.SimpleNamespace(running_secs=120)), 0.02, 0.02, '2.0 min,'),
        ('cancelled, start and end given', lambda: job('CANCELED', created_at=ago(600), started_at=ago(500), finished_at=ago(440), durations=None), 0.01, 0.01, '1.0 min,'),
        ('cancelled, an answer with no creation time (not a whole answer)', lambda: job('CANCELED', started_at=None, finished_at=None, durations=None), WORST, WORST, 'charged at the worst case'),
        ('cancelled, a start that is not a time', lambda: job('CANCELED', created_at=ago(600), started_at='yesterday', finished_at=None, durations=None), WORST, WORST, 'charged at the worst case'),
        ('failed, nothing about its time', lambda: job('ERROR', created_at=ago(600), started_at=None, finished_at=None, durations=None), WORST, WORST, 'charged at the worst case'),
        ('completed, nothing about its time', lambda: job('COMPLETED', created_at=ago(600), started_at=None, finished_at=None, durations=None), WORST, WORST, 'charged at the worst case'))
    for name, answer, least, most, words in shapes:
        for kind in ('tail', 'check', 'pictures'):
            for path in ('abandon', 'abandon --cancel', 'reconcile', 'resolve', 'closed without its row'):
                with World() as W:
                    api = types.SimpleNamespace(inspect_job=lambda job_id: answer(), cancel_job=lambda job_id: None, list_jobs=lambda **k: [])
                    rec = dict(tag='run1', key='k1', kind=kind, video='2026-01-01-x', items=['k1'], flavor='cpu-upgrade', price_h=PRICE, timeout=TIMEOUT, est=0.05, worst=WORST, created=paidjob.now_utc(), state='open', branch='b',
                               root=None, job_id='j1', stage='RUNNING', launching=None, actual_written=False, actual_usd=None, fetched=False, fetches=True, approved_by=None)
                    if path == 'closed without its row': rec.update(state='closed', stage=answer().status.stage)
                    paidjob.save(rec)
                    with contextlib.redirect_stdout(io.StringIO()):
                        if path.startswith('abandon'): paidjob.abandon(api, 'run1', cancel=path.endswith('--cancel'))
                        elif path == 'resolve': paidjob.resolve(api, rec)
                        else: paidjob.reconcile(api)
                    rows, r = W.rows('ACTUAL'), paidjob.find(tag='run1'); where = (name, kind, path, rows, r.get('actual_usd'))
                    assert len(rows) == 1 and r['actual_written'], ('booked once', where)
                    assert least <= r['actual_usd'] <= most, ('the amount', least, most, where)
                    assert words in rows[0] and float(rows[0].rsplit(',', 2)[1]) == r['actual_usd'], ('the row says how the amount was found, and holds the amount of the record', words, where)
                    with contextlib.redirect_stdout(io.StringIO()): paidjob.reconcile(api); paidjob.abandon(api, 'run1', cancel=True)
                    assert len(W.rows('ACTUAL')) == 1 and paidjob.find(tag='run1')['actual_usd'] == r['actual_usd'], ('never booked a second time', where)
    assert paidjob.running_minutes(job('CANCELED', created_at=ago(200), started_at=None, finished_at=None, durations=None)) is None, 'the cloud film reads this one too and books its own rows: it is not changed here'
    for bad in (None, 'an hour', float('nan'), True, -1):
        assert paidjob.cancelled_minutes(job('CANCELED', created_at=ago(200), started_at=ago(180), finished_at=None, durations=None), bad) == (None, ''), ('a bound needs a limit that is an amount', bad)


# seconds of the tests that take 15 s or more (cloud run of 4b26b04c, 8 CPUs, four slices); every other test counts as LIGHT_S. Only the balance of the slices reads this: a name
# that is missing or stale changes how long the file takes, never which tests run.
HEAVY_S = {
    'test_the_delivery_check_stops_an_unproven_narration_and_shows_an_opening_s_warning': 102,
    'test_no_wrong_type_in_media_json_ends_in_a_traceback_or_lets_unproven_narration_through': 64,
    'test_a_film_s_record_that_names_no_narration_or_cannot_be_read_is_a_stop_in_words': 41,
    'test_a_result_reply_of_any_kind_stops_nothing_and_buys_nothing': 35,
    'test_every_remedy_printed_can_be_followed': 34,
    'test_one_odd_listing_after_a_completed_job_is_asked_again_and_a_work_folder_file_of_another_shape_stops_nothing': 31,
    'test_each_way_forward_a_new_stop_prints_is_followed_once': 30,
    'test_one_404_for_a_running_job_s_stage_never_buys_a_second_job_beside_it': 30,
    'test_a_render_running_in_another_work_folder_keeps_its_tail_job_and_a_stopped_one_s_is_settled_when_it_has_ended': 28,
    'test_refused_input_downloads_leave_the_commits_their_waits': 27,
    'test_a_finished_result_is_fetched_whatever_the_hub_says_about_an_open_record': 24,
    'test_a_first_version_is_never_read_as_the_finished_result': 23,
    'test_a_job_that_dies_between_two_polls_still_hands_over_its_first_version': 22,
    'test_one_odd_answer_of_the_hub_never_buys_a_second_tail_job_for_a_result_that_was_made': 21,
    'test_a_paid_again_run_that_launches_nothing_changes_nothing': 20,
    'test_a_client_commit_that_never_gets_through_launches_nothing_and_the_rerun_launches_once': 18,
    'test_a_made_result_outlives_inputs_that_changed_and_changed_back': 16,
    'test_an_adopted_record_that_carries_no_amount_is_no_crash': 15,
}
LIGHT_S = 5


def slices(names, k):
    """the test names in k slices, every name in exactly one: the file's tests run side by side, one process a slice (25 Dec 2026: at 483 s and growing on GitHub, the file ran past the 600 s a
    test file may take and turned six runs of this change red). The longest tests first, each into the slice that holds the least so far, so no slice is much longer than another."""
    out, load = [[] for _ in range(k)], [0] * k
    for n in sorted(names, key=lambda n: (-HEAVY_S.get(n, LIGHT_S), n)):
        i = load.index(min(load)); out[i].append(n); load[i] += HEAVY_S.get(n, LIGHT_S)
    return out


def jobs():
    """how many slices: one a CPU, four at most (YS_TEST_JOBS=1 runs them in one process, as before)"""
    try: n = int(os.environ.get('YS_TEST_JOBS') or 0)
    except ValueError: n = 0
    return max(1, min(n or (os.cpu_count() or 1), 4))


def run_names(names):
    fails = []
    for n in names:
        before = set(os.listdir(T._BASE)); t0 = time.time()
        try: globals()[n](); print(f'ok {n} ({time.time() - t0:.1f} s)', flush=True)
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:1500]}')
        finally:      # each test's films go when it ends: together they passed the 1500 MB a test may keep (suite of 8740f950)
            for x in set(os.listdir(T._BASE)) - before: shutil.rmtree(os.path.join(T._BASE, x), ignore_errors=True)
    return fails


def verdict(names, outs):
    """the slices' outputs -> the lines that fail the file: a test's own failure, a slice that died, a test that ran in no slice or in two"""
    fails, ran = [], []
    for i, (rc, out) in enumerate(outs):
        lines = out.splitlines(); ran += [l.split()[1] for l in lines if l.startswith('ok ')] + [l[5:].split(':')[0] for l in lines if l.startswith('FAIL ')]
        fails += [l[5:] for l in lines if l.startswith('FAIL ')]
        if rc != (1 if any(l.startswith('FAIL ') for l in lines) else 0) or 'SLICE END' not in lines: fails.append(f'slice {i} ended with exit {rc} and no proper end: {out[-1500:]}')
    fails += [f'{n}: ran in no slice' for n in names if n not in ran] + [f'{n}: ran {ran.count(n)} times' for n in sorted(set(ran)) if ran.count(n) > 1 or n not in names]
    return fails


def main(argv):
    names = sorted(n for n, f in globals().items() if n.startswith('test_') and callable(f))
    if argv[:1] == ['--slice']:
        i, k = map(int, argv[1].split('/')); fails = run_names(slices(names, k)[i])
        for f in fails: print('FAIL ' + f.replace('\n', ' | '))
        print('SLICE END', flush=True); return 1 if fails else 0
    k = jobs()
    if k == 1: fails = run_names(names)
    else:
        env = {a: b for a, b in os.environ.items() if a not in ('YS_WORK_REGISTRY', 'YS_HEAVY_LOCK')}      # this process made those two for itself (test_cloud_render.py): each slice makes its own
        ps = [subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), '--slice', f'{i}/{k}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env) for i in range(k)]
        outs = [(lambda o: (p.returncode, o))(p.communicate()[0]) for p in ps]
        for _, o in outs: print('\n'.join(l for l in o.splitlines() if l.startswith('ok ')))
        fails = verdict(names, outs)
    print('\n'.join(fails) if fails else 'cloud tail test: all good'); return 1 if fails else 0


def test_every_test_of_this_file_runs_in_exactly_one_slice_and_a_dead_slice_fails_the_file():
    names = sorted(n for n, f in globals().items() if n.startswith('test_') and callable(f)); mk = globals().get('slices')
    assert callable(mk), 'the file runs its tests one after the other in one process: 483 s on GitHub at f1886eda, past the 600 s limit since 1744e6a9'
    for k in range(1, 9):
        parts = mk(names, k); flat = [n for part in parts for n in part]
        assert len(parts) == k and sorted(flat) == names, (k, 'a test in no slice, or in two')
        loads = [sum(HEAVY_S.get(n, LIGHT_S) for n in part) for part in parts]
        assert max(loads) - min(loads) <= max(HEAVY_S.values()), (k, loads, 'one slice holds far more than another: the file takes as long as its longest slice')
    assert all(n in names for n in HEAVY_S), ('a test named in HEAVY_S is not in this file any more', [n for n in HEAVY_S if n not in names])
    with Patched((os, 'environ', dict(os.environ, YS_TEST_JOBS='1'))): assert jobs() == 1
    with Patched((os, 'environ', dict(os.environ, YS_TEST_JOBS='99'))): assert jobs() == 4
    with Patched((os, 'environ', dict(os.environ, YS_TEST_JOBS='x'))): assert 1 <= jobs() <= 4
    two = ['test_a', 'test_b']; good = [(0, 'ok test_a (0.1 s)\nSLICE END\n'), (0, 'ok test_b (0.1 s)\nSLICE END\n')]
    assert verdict(two, good) == []
    for what, outs, word in (('a slice killed before its end', [good[0], (-9, 'ok test_b (0.1 s)\n')], 'no proper end'),
                             ('a slice that died at once', [good[0], (1, 'Traceback (most recent call last):\n')], 'ran in no slice'),
                             ('a failed test', [good[0], (1, 'FAIL test_b: AssertionError: x\nSLICE END\n')], 'test_b: AssertionError'),
                             ('exit 0 with a failed test', [good[0], (0, 'FAIL test_b: AssertionError: x\nSLICE END\n')], 'no proper end'),
                             ('exit 0 and every test ok, but the slice never said it reached its end', [good[0], (0, 'ok test_b (0.1 s)\n')], 'no proper end'),
                             ('exit 1 with no failed test', [good[0], (1, 'ok test_b (0.1 s)\nSLICE END\n')], 'no proper end'),
                             ('a test that ran twice', [good[0], (0, 'ok test_a (0.1 s)\nok test_b (0.1 s)\nSLICE END\n')], 'test_a: ran 2 times'),
                             ('a test left out', [good[0], (0, 'SLICE END\n')], 'test_b: ran in no slice')):
        assert any(word in f for f in verdict(two, outs)), (what, verdict(two, outs))


if __name__ == '__main__':
    if sys.argv[1:2] == ['hook-table']: hook_table(); sys.exit(0)
    if sys.argv[1:2] == ['types-table']: sys.exit(types_table(*map(int, sys.argv[2:4])))
    sys.exit(main(sys.argv[1:]))
