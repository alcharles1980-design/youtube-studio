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
        env = dict(os.environ, REPO=C.REPO, YS_HEAVY_LOCK=str(w / 'heavy.lock'), YS_TAIL_BEAT='0.05', RUN=next((k['env'].get('RUN', '') for k in reversed(self.launched) if k['env']['KEY'] == key), 'none')); env.pop('YS_HEAVY_HELD', None)
        with open(w / 'tail.log', 'w') as out:      # as run_tail.py does: the job's output is in tail.log while it runs
            r = subprocess.run([sys.executable, '-u', '-c', JOB, str(self.root), str(w), str(ROOT / 'pipeline/render')], stdout=out, stderr=subprocess.STDOUT, env=env)
        self.log = (w / 'tail.log').read_text(); self.logs = dict(getattr(self, 'logs', {}), **{key[-1]: self.log})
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
        assert len(W.api.launched) == 3 and len(W.rows('ESTIMATE')) == 3 and len(W.rows('ACTUAL')) == 3, W.ledger.read_text()
        assert [k['env']['KEY'] for k in W.api.launched] == [f"{res['key']}/{p}" for p in 'cab']
        parts = {p: json.loads((W.d / f"hub/tail/{res['key']}/{p}/result.json").read_text()) for p in 'abc'}
        assert {r['outputs']['master-1080p.mp4']['sha256'] for r in parts.values()} == {res['outputs']['master-1080p.mp4']['sha256']} and all(r['outputs']['master-1080p.mp4']['frames'] == 150 for r in parts.values())
        assert [p for p in 'abc' if 'TAIL: uploaded master-1080p.mp4' in W.api.logs[p]] == ['a'], 'one job puts the master on the dataset'
        assert [n for n, _ in parts['b']['steps']] == ['inputs and join', 'master-1080p.mp4', 'upload-1080p.mp4'] and 'phone-720p.mp4' in parts['c']['outputs'] and 'final_check.json' not in parts['c']['outputs']
        # the same inputs again: fetched from the hub, nothing launched, nothing paid, nothing uploaded
        (w / 'upload-1080p.mp4').unlink(); before = list(W.api.uploaded)
        res2, _ = W.run(v, w, h, b)
        assert res2['key'] == res['key'] and res2['rc'] == 1 and (w / 'upload-1080p.mp4').exists() and len(W.api.launched) == 3 and len(W.rows('ACTUAL')) == 3 and W.api.uploaded == before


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
        key = W.api.launched[0]['env']['KEY']; spec = json.loads((W.d / f'hub/tail/{key}/spec.json').read_text()); assert spec['part'] == 'c'
        assert [c['path'] for c in spec['chunks'] if c['sha'] == CT.sha256(there)] == [f'cloud/x-film/out_0/{there.name}']
        assert all(x['path'].endswith('.flac') for x in spec['voice']) and [x['wav_sha'] for x in spec['voice']] == [CT.sha256(h), CT.sha256(b)]
        assert 'ended ERROR without a result' in msg and 'boom in the job' in msg and len(W.rows('ACTUAL')) == 3 and not (w / 'upload-1080p.mp4').exists(), msg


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
        def killed(api, recs, limit, watch=None): raise KeyboardInterrupt
        with Patched((CT, 'wait', killed)):
            try: W.run(v, w, h, b)
            except KeyboardInterrupt: pass
        assert len(W.api.launched) == 3 and len(W.rows('ACTUAL')) == 0
        W.api.stage = 'COMPLETED'
        for k in W.api.launched: W.api.run_job_body(k['env']['KEY'])      # the jobs finish on their own
        res, _ = W.run(v, w, h, b)
        assert len(W.api.launched) == 3 and len(W.rows('ESTIMATE')) == 3 and len(W.rows('ACTUAL')) == 3 and res['rc'] == 1
        assert all(r['state'] == 'closed' for r in paidjob.records('tail'))


def test_only_the_missing_part_is_run_again_and_its_kept_output_is_not_made_twice():
    v, w, h, b = fixture()
    with World() as W:
        res, _ = W.run(v, w, h, b); K = res['key']
        for n in ('result.json', 'c/result.json'): (W.d / f'hub/tail/{K}/{n}').unlink()      # part c cut off after its phone copy
        res2, out = W.run(v, w, h, b)
        assert [k['env']['KEY'] for k in W.api.launched[3:]] == [f'{K}/c'] and 'kept phone-720p.mp4' in out, out[-1500:]
        assert res2['outputs'] == res['outputs'] and res2['rc'] == res['rc'] and (W.d / f'hub/tail/{K}/result.json').exists()


def test_one_failed_part_leaves_the_others_and_is_the_only_one_run_again():
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.run_job_body

        def b_fails(key):
            if not key.endswith('/b'): real(key)
        W.api.run_job_body = b_fails
        try: W.run(v, w, h, b); assert False, 'a result without the upload copy'
        except CT.TailFailed as e: msg = str(e)
        K = W.api.launched[0]['env']['KEY'][:-2]
        assert 'the upload copy job' in msg and 'master and checks job' not in msg and 'phone copy and pace job' not in msg, msg
        assert (w / 'phone-720p.mp4').exists() and (w / 'final_check.md').exists() and not (w / 'upload-1080p.mp4').exists() and not (W.d / f'hub/tail/{K}/result.json').exists()
        W.api.run_job_body = real
        res, _ = W.run(v, w, h, b)
        assert [k['env']['KEY'] for k in W.api.launched[3:]] == [f'{K}/b'] and (w / 'upload-1080p.mp4').exists() and res['rc'] == 1 and len(W.rows('ACTUAL')) == 4, W.ledger.read_text()


def test_parts_that_made_different_masters_are_not_put_together():
    one = dict(video='v', commit='c', rc=0, outputs={'master-1080p.mp4': dict(sha256='a' * 64)})
    two = dict(one, outputs={'master-1080p.mp4': dict(sha256='b' * 64)})
    try: CT.merge('k', dict(a=one, c=two)); assert False, 'took two masters'
    except CT.TailFailed as e: assert 'same master' in str(e)
    assert [CT.merge('k', dict(a=dict(one, rc=a), c=dict(one, rc=c)))['rc'] for a, c in ((0, 0), (1, 3), (3, 1), (0, 1), (0, 3))] == [0, 1, 3, 1, 3], 'final_check or the holds first, then the pace, as the single run'


def test_a_check_that_did_not_run_or_left_no_report_keeps_its_exit_code_and_is_run_again():
    v, w, h, b = fixture()
    with World() as W:
        real = W.api.run_job_body
        def odd(key):
            """part a's result, as when final_check could not be run: exit 3 and no report"""
            real(key)
            if not key.endswith('/a'): return
            f = W.api.root / f'tail/{key}/result.json'; r = json.loads(f.read_text()); r['rc'] = 3
            for n in ('final_check.json', 'final_check.md'): r['outputs'].pop(n); (W.api.root / f'tail/{key[:-2]}/{n}').unlink()
            f.write_text(json.dumps(r))
        W.api.run_job_body = odd
        res, _ = W.run(v, w, h, b)
        assert res['rc'] == 3 and (w / 'upload-1080p.mp4').exists() and not (w / 'final_check.json').exists(), res
        W.api.run_job_body = real
        res2, _ = W.run(v, w, h, b)
        assert len(W.api.launched) == 4 and res2['rc'] == 1 and (w / 'final_check.json').exists(), (len(W.api.launched), res2['rc'])


def test_the_first_version_is_ready_before_the_upload_copy_exists():
    v, w, h, b = fixture()
    with World(stage='RUNNING') as W:
        real = W.api.run_job_body; later = W.d / 'later'; later.mkdir(); seen = {}

        def half(key):
            """parts a and c are done; the upload copy job is still encoding"""
            real(key)
            if key.endswith('/b'):
                base = key[:-2]; seen['key'] = base
                shutil.move(str(W.d / f'hub/tail/{base}/upload-1080p.mp4'), str(later / 'upload-1080p.mp4')); shutil.move(str(W.d / f'hub/tail/{key}/result.json'), str(later / 'result.json'))
        W.api.run_job_body = half
        (w / 'upload-1080p.mp4').write_bytes(b'the upload copy of an earlier render')
        out = io.StringIO()

        def nap(s):
            if 'first' not in seen:
                seen['first'] = out.getvalue(); seen['phone'] = (w / 'phone-720p.mp4').exists(); seen['upload'] = (w / 'upload-1080p.mp4').exists()
                seen['rec'] = json.loads((w / 'phone-720p.mp4.inputs.json').read_text()); seen['tail'] = json.loads((w / 'cloud_tail.json').read_text())
            seen['naps'] = seen.get('naps', 0) + 1
            if seen['naps'] == 4:
                shutil.move(str(later / 'upload-1080p.mp4'), str(W.d / f"hub/tail/{seen['key']}/upload-1080p.mp4")); shutil.move(str(later / 'result.json'), str(W.d / f"hub/tail/{seen['key']}/b/result.json"))
                W.api.stage = 'COMPLETED'
        with Patched((CT, '_sleep', nap)), contextlib.redirect_stdout(out): res = CT.run(v, w, h, b, 'HEAD', api=W.api)
        first = seen['first']
        assert 'FIRST VERSION READY at ' in first and ' ET ' in first and 'a check FAILED (above): do not send' in first and 'NUMBER HOLDS' in first and 'longest stretch' in first, first[-1500:]
        assert seen['phone'] and not seen['upload'], 'the phone copy is here and no upload copy of another render stays beside it'
        assert seen['rec']['film_sha256'] == res['outputs']['phone-720p.mp4']['sha256'] and 'upload-1080p.mp4' not in seen['tail']['outputs'] and seen['tail']['rc'] == 1
        assert CT.sha256(w / 'upload-1080p.mp4') == res['outputs']['upload-1080p.mp4']['sha256'] and out.getvalue().count('FIRST VERSION READY') == 1
        assert 'the first version is in the work folder | ' in out.getvalue() and 'upload copy: RUNNING [boom in the job]' in out.getvalue(), out.getvalue()[:3000]      # a status line a minute (naps of 10, 20, 30, 30 s)
        assert [n for n, _ in res['steps']['c']] == ['inputs and join', 'master-1080p.mp4', 'phone-720p.mp4'] and 'TAIL: still on ' in W.api.logs['b'], (res['steps'], W.api.logs['b'][-800:])


def test_a_half_answer_of_an_earlier_job_is_not_taken_for_the_first_version():
    v, w, h, b = fixture()
    with World(fail=True, stage='RUNNING') as W:
        def nap(s):
            key = W.api.launched[0]['env']['KEY'][:-2]
            for p in 'ac':
                f = W.d / f'hub/tail/{key}/{p}/result.json'
                if f.exists(): W.api.stage = 'ERROR'
                f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(video=v.name, commit='c', run='an-earlier-run', rc=3, outputs={'master-1080p.mp4': dict(sha256='a' * 64)})))
        out = io.StringIO()
        with Patched((CT, '_sleep', nap)), contextlib.redirect_stdout(out):
            try: CT.run(v, w, h, b, 'HEAD', api=W.api); assert False
            except CT.TailFailed: pass
        assert 'FIRST VERSION' not in out.getvalue() and not (w / 'phone-720p.mp4').exists()


def test_the_narration_is_on_the_dataset_and_listed_so_a_machine_with_no_run_folder_gets_it():
    """H6 (stage 6, 23 Dec 2026): 'no hook narration on disk or on Hugging Face': the wavs were on one machine only"""
    v, w, h, b = fixture()
    with World() as W:
        W.run(v, w, h, b)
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


def test_the_setup_of_the_job_is_never_silent():
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); head = s[s.index('SILENT_S ='):s.index('def put(f, name):')]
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


def test_the_tail_job_sets_up_only_and_runs_the_commit_s_own_code():
    s = (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(); compile(s, 'run_tail', 'exec')
    assert "cloud_tail.py'), 'job'" in s and 'git checkout -q {COMMIT}' in s and s.index("put(log, 'tail.log')") < s.index("put(W / 'result.json', 'result.json')")


if __name__ == '__main__':
    fails = []
    for n, f in sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f)):
        try: f(); print('ok', n)
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:1500]}')
    print('\n'.join(fails) if fails else 'cloud tail test: all good'); sys.exit(1 if fails else 0)
