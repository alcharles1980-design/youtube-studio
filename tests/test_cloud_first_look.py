"""First look of a cloud tail (change request 152, part 2): the phone copy and the check results reach this machine while the upload copy is still being made, a broken or old first look changes
nothing, and a silent step of the job prints a line. The fake hub and the fixture are test_cloud_tail.py's.
Run: python3 tests/test_cloud_first_look.py"""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_tail as H
T, CT, paidjob, media_safe, Patched, ROOT = H.T, H.CT, H.paidjob, H.media_safe, H.Patched, H.ROOT


class Held(H.Api):
    """the job stored its first look and is still encoding: result.json and the upload copy are held back until the second time the job is asked about; `end` is how it ends"""
    end = 'COMPLETED'; spoil = staticmethod(lambda folder: None); asked = 0; seen = None; work = None

    def run_job_body(self, key):
        super().run_job_body(key); self.folder = self.root / f'tail/{key}'; aside = pathlib.Path(tempfile.mkdtemp()); self.held = []
        self.order = [(self.folder / n).stat().st_mtime_ns for n in ('phone-720p.mp4', 'final_check.md', 'first.json', 'upload-1080p.mp4')]
        for n in ('result.json', 'upload-1080p.mp4'): shutil.move(self.folder / n, aside / n); self.held.append((aside / n, self.folder / n))
        self.spoil(self.folder); self.stage = 'RUNNING'

    def inspect_job(self, *, job_id):
        self.asked += 1
        if self.asked == 1 and self.end != 'COMPLETED': self.stage = self.end      # it dies between the launch and the first poll
        if self.asked == 2:
            self.seen = sorted(f.name for f in (self.work / 'first_look').glob('*')), (self.work / 'upload-1080p.mp4').exists()
            self.stage = self.end
            if self.end == 'COMPLETED':
                for a, b in self.held: shutil.move(a, b)
        return T.Job(job_id, self.stage)


def held(end='COMPLETED', spoil=None):
    v, w, h, b = H.fixture(); W = H.World(); W.api = Held(W.d / 'hub'); W.api.end = end; W.api.work = w
    if spoil: W.api.spoil = spoil
    return W, (v, w, h, b)


def test_the_first_look_is_here_before_the_upload_copy_exists():
    W, a = held(); w = a[1]
    (w / 'first_look').mkdir(); (w / 'first_look/final_check.md').write_text('an earlier render')
    with W:
        res, out = W.run(*a)
        line = f"FIRST LOOK ready: {w / 'first_look/phone-720p.mp4'}, checks FAIL; the upload copy is still being made"
        assert out.count('FIRST LOOK') == 1 and line in out.splitlines(), out[-2000:]
        assert W.api.seen == (['final_check.json', 'final_check.md', 'phone-720p.mp4'], False), W.api.seen      # here while the job still runs, with no upload copy
        assert W.api.order == sorted(W.api.order), W.api.order      # first.json is stored after what it lists and before the upload copy
        assert res['rc'] == 1 and CT.sha256(w / 'first_look/phone-720p.mp4') == res['outputs']['phone-720p.mp4']['sha256'] == CT.sha256(w / 'phone-720p.mp4')
        assert 'earlier render' not in (w / 'first_look/final_check.md').read_text()
        assert not list((w / 'first_look').glob('*.inputs.json')), 'a first look has no record, so pre_albert.py refuses it'
        assert len(W.api.launched) == 1 and len(W.rows('ESTIMATE')) == 1 and len(W.rows('ACTUAL')) == 1 and W.api.launched[0]['env'].get('RUN', '?') in W.rows('ESTIMATE')[0]


def test_a_half_written_first_look_changes_nothing_about_the_result():
    W, a = held(spoil=lambda f: (f / 'first.json').write_text((f / 'first.json').read_text()[:40])); w = a[1]
    with W:
        res, out = W.run(*a)
        assert 'FIRST LOOK' not in out and out.count('the first look could not be fetched') == 1, out[-2000:]
        assert res['rc'] == 1 and (w / 'upload-1080p.mp4').exists() and (w / 'final_check.md').exists() and not list((w / 'first_look').glob('*.mp4'))
        assert len(W.api.launched) == 1 and len(W.rows('ACTUAL')) == 1 and all(r['state'] == 'closed' for r in paidjob.records('tail'))


def test_a_job_that_dies_after_its_first_look_still_hands_it_over_and_still_fails():
    W, a = held(end='ERROR'); w = a[1]
    with W:
        try: W.run(*a); msg = out = ''
        except CT.TailFailed as e: msg = str(e)
        assert 'ended ERROR without a result' in msg and (w / 'first_look/phone-720p.mp4').exists() and not (w / 'phone-720p.mp4').exists() and not (w / 'upload-1080p.mp4').exists(), msg
        rec = paidjob.records('tail')[0]
        assert rec['state'] == 'closed' and len(W.rows('ACTUAL')) == 1 and len(W.api.launched) == 1


def test_a_first_look_the_job_cannot_store_does_not_stop_the_job():
    v, w, h, b = H.fixture()
    broken = H.JOB.replace('cloud_tail.job(sys.argv[2])', "real = Hub._put\ndef put(self, src, path):\n    if path.endswith('first.json'): raise OSError('no')\n    real(self, src, path)\nHub._put = put\ncloud_tail.job(sys.argv[2])")
    assert broken != H.JOB
    with H.World() as W, Patched((H, 'JOB', broken)):
        res, _ = W.run(v, w, h, b)
        assert res['rc'] == 1 and 'the first look could not be stored (OSError)' in W.api.log and (w / 'upload-1080p.mp4').exists(), W.api.log[-2000:]
        assert not (W.d / 'hub' / f"tail/{res['key']}/first.json").exists()


class Looks:
    """one first look on a fake hub, and the client's watcher on it"""
    def __init__(self, rc=0, run='t1', key='K', reports=True, frames=30):
        self.d = pathlib.Path(tempfile.mkdtemp()); self.hub = H.Hub(self.d / 'hub'); self.work = self.d / 'work'; self.work.mkdir(); self.f = self.d / 'hub/tail/K'; self.f.mkdir(parents=True)
        H.film(self.f / 'phone-720p.mp4', frames, 10); (self.f / 'final_check.json').write_text('{}'); (self.f / 'final_check.md').write_text('report')
        names = CT.FIRST if reports else CT.FIRST[:1]
        self.doc = dict(key=key, run=run, rc=rc, outputs={n: dict(sha256=CT.sha256(self.f / n)) for n in names}); self.write()
        self.watch = CT.watcher(self.hub, self.work, 'K', 30)

    def write(self): (self.f / 'first.json').write_text(json.dumps(self.doc))

    def poll(self, **k):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): self.watch(dict(tag='t1', job_id='j', stage='RUNNING'), 0, **k)
        return out.getvalue()

    def files(self): return sorted(f.name for f in (self.work / 'first_look').glob('*') if f.is_file())


def test_the_checks_are_stated_as_they_came_out():
    for rc, reports, word in ((0, True, 'PASS'), (1, True, 'FAIL'), (3, True, 'NOT RUN'), (2, True, 'NOT RUN'), (0, False, 'NOT RUN'), (1, False, 'NOT RUN')):
        L = Looks(rc=rc, reports=reports); out = L.poll()
        assert f'checks {word};' in out, (rc, reports, out)
        assert L.files() == sorted(CT.FIRST if reports else CT.FIRST[:1]) and L.poll() == '', 'said once'


def test_the_client_says_where_the_job_is_once_a_minute():
    L = Looks(run='not-yet'); out = io.StringIO(); rec = dict(tag='t1', job_id='j', stage='RUNNING')
    with contextlib.redirect_stdout(out):
        for waited in (30, 65, 95, 125): L.watch(rec, waited)
    assert out.getvalue().splitlines() == ['cloud tail: 1 min, job RUNNING: (no job log)', 'cloud tail: 2 min, job RUNNING: (no job log)'], out.getvalue()


def test_another_job_s_first_look_is_not_picked_up():
    L = Looks(run='an-older-run')
    assert L.poll() == '' and not L.files()
    L.doc['run'] = 't1'; L.write()
    assert 'FIRST LOOK ready' in L.poll()      # this job's own, once it is there
    L = Looks(key='another-key')
    assert L.poll() == '' and not L.files()


def test_an_old_local_copy_is_not_accepted_when_the_hub_cannot_be_asked():
    L = Looks(); old = L.work / 'first_look/.dl/tail/K'; old.mkdir(parents=True); [shutil.copy(f, old / f.name) for f in L.f.iterdir() if f.is_file()]      # a whole older first look: with first.json alone this passed with the guard off (INBOX i514)

    def keeps_the_old_one(repo, path, repo_type=None, local_dir=None):
        d = pathlib.Path(local_dir) / path
        if d.exists(): return str(d)      # what the hub library does when its request fails and a local copy is there
        raise OSError('down')
    L.hub.hf_hub_download = keeps_the_old_one
    with Patched((CT.C, '_hf_download', keeps_the_old_one)):
        out = L.poll()
    assert 'FIRST LOOK' not in out and 'could not be fetched' in out and not L.files(), out


def test_a_first_look_that_is_not_what_the_job_made_is_not_shown():
    for name, spoil in (('other bytes', lambda L: (L.f / 'final_check.md').write_text('changed')),
                        ('short film', lambda L: (H.film(L.f / 'phone-720p.mp4', 12, 10), L.doc['outputs']['phone-720p.mp4'].update(sha256=CT.sha256(L.f / 'phone-720p.mp4')), L.write())),
                        ('file missing', lambda L: (L.f / 'phone-720p.mp4').unlink()),
                        ('no phone copy listed', lambda L: (L.doc['outputs'].pop('phone-720p.mp4'), L.write()))):
        L = Looks()
        with Patched((CT.C, '_hf_download', L.hub.hf_hub_download)):
            spoil(L); out = L.poll() + L.poll()
        assert 'FIRST LOOK' not in out and out.count('could not be fetched') == 1 and not L.files(), (name, out, L.files())


def test_a_silent_step_of_the_job_prints_a_line():
    """the real run_tail.py, with pip, apt-get, git and the hub replaced; each step is silent for 3 s, fifteen times the limit set here, so a loaded machine still prints twice"""
    d = pathlib.Path(tempfile.mkdtemp())
    for p in ('lib/pip', 'lib/huggingface_hub', 'bin', 'apt', 'job', 'put'): (d / p).mkdir(parents=True)
    (d / 'lib/pip/__init__.py').write_text('')      # without it `python -m pip` runs the real pip, which is done before a second line is due
    (d / 'lib/pip/__main__.py').write_text('import time; time.sleep(3)\n')
    (d / 'spec.json').write_text(json.dumps(dict(apt_preferences='', pins=dict(apt='1'))))
    (d / 'lib/huggingface_hub/__init__.py').write_text(f"import shutil\nclass HfApi:\n    def upload_file(self, path_or_fileobj, path_in_repo, **k): shutil.copy(path_or_fileobj, '{d}/put/' + path_in_repo.rsplit('/', 1)[1])\n"
                                                       f"def hf_hub_download(*a, **k): return '{d}/spec.json'\n")
    (d / 'bin/apt-get').write_text('#!/bin/sh\n[ "$1" = install ] && sleep 3\nexit 0\n')
    (d / 'bin/git').write_text('#!/bin/sh\nif [ "$1" = init ]; then mkdir -p "$3/pipeline/render"; printf "import time; time.sleep(3)\\n" > "$3/pipeline/render/cloud_tail.py"; printf \'{}\' > "$YS_JOB_DIR/result.json"; fi\n')
    for f in (d / 'bin').iterdir(): f.chmod(0o755)
    env = dict(os.environ, PATH=f"{d / 'bin'}:{os.environ['PATH']}", PYTHONPATH=str(d / 'lib'), REPO='r', KEY='k', COMMIT='c', URL='u', YS_APT_DIR=str(d / 'apt'), YS_JOB_DIR=str(d / 'job'), YS_TAIL_SILENT='0.2')
    r = subprocess.run([sys.executable, '-u', str(ROOT / 'pipeline/cloudjobs/run_tail.py')], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0 and 'UPLOADED' in r.stdout, r.stdout + r.stderr
    for what in ('setting up (pip)', 'installing the pinned ffmpeg', 'in the tail step'): assert r.stdout.count(f'run_tail: still {what}') >= 2, (what, r.stdout)
    assert 'run_tail: still' not in (d / 'put/tail.log').read_text(), 'the check lines that come back to the render are not buried'
    assert "os.environ.get('YS_TAIL_SILENT') or 28)" in (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text(), '28 s plus the 2 s poll: at least a line every 30 s'


def test_watching_waits_out_the_same_hub_outage_as_before():
    """review first-look F1: asked every 30 s instead of 60, the five tries were used up after 166 s of outage; without a watcher the wait lives through 280 s"""
    def lives(outage, watch):
        clock = [0.0]
        def resolve(api, rec):
            if 900 <= clock[0] < 900 + outage: raise ConnectionError('hub down')
            return dict(rec, state='closed', stage='COMPLETED') if clock[0] > 2000 else rec
        with Patched((CT, '_sleep', lambda s: clock.__setitem__(0, clock[0] + s)), (paidjob, 'resolve', resolve), (CT.C, '_hub_error', lambda e: isinstance(e, ConnectionError))), contextlib.redirect_stdout(io.StringIO()):
            try: return CT.wait(None, dict(tag='t', job_id='j', state='open', stage='RUNNING'), 5000, watch=watch)['state'] == 'closed'
            except ConnectionError: return False
    for outage in (120, 200, 280):
        assert lives(outage, None) and lives(outage, lambda rec, waited: None), f'{outage} s: without a watcher {lives(outage, None)}, with one {lives(outage, lambda rec, waited: None)}'
    assert not lives(2000, lambda rec, waited: None), 'a hub that stays away still ends the wait'


if __name__ == '__main__':
    fails = []
    for n, f in sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f)):
        try: f(); print('ok', n, flush=True)
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:1500]}')
    print('\n'.join(fails) if fails else 'first look test: all good'); sys.exit(1 if fails else 0)
