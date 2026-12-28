"""cloud_tail.py (stage 4, 23 Dec 2026): the tail of a cloud render on one job. A fake hub is a folder; the 'job' is the real cloud_tail.job run in a child process, so the join, the encodes, the
checks and the exit code are the real ones, on a tiny fixture. Verdict parity with the local tail, money (one launch, adopt, $0 again, refusals), missing-only uploads, no local fallback.
Run: python3 tests/test_cloud_tail.py"""
import contextlib, hashlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, types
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
    def upload_file(self, *, path_or_fileobj, path_in_repo, **k): self._put(path_or_fileobj, path_in_repo)
    def create_commit(self, *, operations, **k):
        for o in operations: self._put(o.path_or_fileobj, o.path_in_repo)
    def list_repo_tree(self, repo, path_in_repo=None, repo_type=None, recursive=False):
        d = self.root / (path_in_repo or '')
        return [types.SimpleNamespace(path=str(f.relative_to(self.root)), lfs=types.SimpleNamespace(sha256=hashlib.sha256(f.read_bytes()).hexdigest())) for f in sorted(d.rglob('*')) if f.is_file()] if d.is_dir() else []
    def hf_hub_download(self, repo, path, repo_type=None, local_dir=None):
        d = pathlib.Path(local_dir) / path; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(self.root / path, d); return str(d)
'''
exec(FAKEHUB)
JOB = FAKEHUB + r'''
import os, huggingface_hub
huggingface_hub.HfApi = lambda: Hub(sys.argv[1])
sys.path.insert(0, sys.argv[3]); import cloud_tail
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
        env = dict(os.environ, REPO=C.REPO, RUN=self.launched[-1]['env'].get('RUN', ''), YS_HEAVY_LOCK=str(w / 'heavy.lock')); env.pop('YS_HEAVY_HELD', None)
        r = subprocess.run([sys.executable, '-u', '-c', JOB, str(self.root), str(w), str(ROOT / 'pipeline/render')], capture_output=True, text=True, env=env)
        self.log = r.stdout + r.stderr
        assert r.returncode == 0, self.log[-3000:]
        (self.root / f'tail/{key}/tail.log').write_text(r.stdout); shutil.copy(w / 'result.json', self.root / f'tail/{key}/result.json')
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
    return [l for l in text.splitlines() if any(k in l for k in keep) and not l.startswith(('TAIL', '>', 'cloud tail'))]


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
        # the first look comes first: phone copy and check report are made and stored before the slow upload copy is encoded (change request 152, part 1)
        when = lambda n: (local / n).stat().st_mtime_ns
        assert when('phone-720p.mp4') < when('final_check.md') < when('upload-1080p.mp4'), {n: when(n) for n in ('phone-720p.mp4', 'final_check.md', 'upload-1080p.mp4')}
        hub = lambda n: (W.d / 'hub' / f"tail/{res['key']}" / n).stat().st_mtime_ns
        assert hub('phone-720p.mp4') < hub('upload-1080p.mp4') and hub('final_check.md') < hub('upload-1080p.mp4'), 'the first look is stored before the upload copy exists'
        # the same inputs again: fetched from the hub, nothing launched, nothing paid, nothing uploaded
        (w / 'upload-1080p.mp4').unlink(); before = list(W.api.uploaded)
        res2, _ = W.run(v, w, h, b)
        assert res2['key'] == res['key'] and res2['rc'] == 1 and (w / 'upload-1080p.mp4').exists() and len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1 and W.api.uploaded == before


def test_only_the_inputs_the_hub_does_not_hold_are_uploaded_and_listed():
    v, w, h, b = fixture()
    with World(fail=True, stage='ERROR') as W:
        there = sorted((w / 'chunks').glob('*.mp4'))[0]
        d = W.d / 'hub/cloud/x-film/out_0'; d.mkdir(parents=True); shutil.copy(there, d / there.name)      # a film job left this one there
        try: W.run(v, w, h, b)
        except CT.TailFailed as e: msg = str(e)
        cas = [p for p in W.api.uploaded if p.startswith('cas/')]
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
        res2, out = W.run(v, w, h, b)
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


def test_the_tail_job_sets_up_only_and_runs_the_commit_s_own_code():
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); compile(s, 'run_tail', 'exec')
    assert "cloud_tail.py'), 'job'" in s and 'git checkout -q {COMMIT}' in s and s.index("put(log, 'tail.log')") < s.index("put(W / 'result.json', 'result.json')")


if __name__ == '__main__':
    fails = []
    for n, f in sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f)):
        try: f(); print('ok', n)
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:1500]}')
    print('\n'.join(fails) if fails else 'cloud tail test: all good'); sys.exit(1 if fails else 0)
