"""The shared picture cache (pipeline/render/engine/media_cache.py): a hit gives the bytes a fresh build gives; damage is rebuilt; two builds at once make
each entry once; the Hugging Face mirror (a fake here: nothing leaves the machine) fills an empty machine. Run: python3 tests/test_media_cache.py
YS_MEDIA_TEST_VIDEO=<folder with visuals/backgrounds and visuals/depth> runs it on up to 3 of that video's real pictures; otherwise on made ones."""
import json, multiprocessing, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ys-mc-test-'))
os.environ['YS_MEDIA_CACHE'] = str(TMP / 'unused'); os.environ['YS_MEDIA_CACHE_HF'] = '0'


def new(name):
    d = pathlib.Path(tempfile.mkdtemp(prefix=name + '-', dir=TMP)); return d


def fresh_cache():
    os.environ['YS_MEDIA_CACHE'] = str(new('cache')); return pathlib.Path(os.environ['YS_MEDIA_CACHE'])


def make_video():
    """-> (video folder, picture ids, ids with a depth map). Real pictures when YS_MEDIA_TEST_VIDEO names a video, else made ones."""
    from PIL import Image
    import numpy as np
    v = new('video'); [(v / 'visuals' / d).mkdir(parents=True) for d in ('backgrounds', 'archive', 'depth')]
    real = os.environ.get('YS_MEDIA_TEST_VIDEO')
    if real:
        src = pathlib.Path(real) / 'visuals'
        deep = sorted(p.stem for p in (src / 'depth').glob('*.png') if (src / 'backgrounds' / f'{p.stem}.jpg').exists())[:2]
        other = sorted(p.stem for p in (src / 'backgrounds').glob('*.jpg') if not (src / 'depth' / f'{p.stem}.png').exists())[:1]
        assert deep and other, f'{real} has no pictures to test with'
        for i in deep + other: shutil.copy(src / 'backgrounds' / f'{i}.jpg', v / 'visuals/backgrounds')
        for i in deep: shutil.copy(src / 'depth' / f'{i}.png', v / 'visuals/depth')
        return v, sorted(deep + other), deep
    rng = np.random.default_rng(3); px = lambda h, w: Image.fromarray((rng.random((h, w, 3)) * 255).astype('uint8'))
    px(60, 500).save(v / 'visuals/backgrounds/a.jpg'); px(70, 500).save(v / 'visuals/archive/b.jpg'); px(60, 500).save(v / 'visuals/backgrounds/c.jpg')
    Image.linear_gradient('L').resize((500, 60)).save(v / 'visuals/depth/a.png')
    return v, ['a', 'b', 'c'], ['a']


def snapshot(bg):
    return {p.name: p.read_bytes() for p in bg.iterdir()}


def without_cache(video, ids):
    """what build.py made before the cache existed"""
    from paths import prep_backgrounds
    import depth_motion
    w = new('plain'); prep_backgrounds(video, w, only=set(ids)); depth_motion.build(video, w / 'bg', ids); return snapshot(w / 'bg')


def with_cache(video, ids, mirror=None, work=None):
    import media_cache as mc
    w = work or new('work'); a = mc.backgrounds(video, w / 'bg', ids, mirror); b = mc.layers(video, w / 'bg', ids, mirror); return w, a, b


@__import__('contextlib').contextmanager
def no_building():
    def boom(*x, **k): raise AssertionError('a picture was built again: not a cache hit')
    # the key is made from the functions' source, so the builders are blocked one level below them
    import media_cache as mc
    bu, bl = mc._build_upscale, mc._build_layers; mc._build_upscale = mc._build_layers = boom
    try: yield
    finally: mc._build_upscale, mc._build_layers = bu, bl


def test_cold_and_warm_are_byte_identical_to_a_build_without_the_cache():
    v, ids, _ = make_video(); fresh_cache(); want = without_cache(v, ids); n = len(ids)
    w1, a, b = with_cache(v, ids)
    assert a == (0, n) and b == (0, n), (a, b)
    assert snapshot(w1 / 'bg') == want, 'the cold build differs from a build without the cache'
    with no_building(): w2, a, b = with_cache(v, ids)
    assert a == (n, 0) and b == (n, 0), (a, b)
    assert snapshot(w2 / 'bg') == want, 'a cache hit is not byte-identical to a fresh build'
    # and the two old functions then find nothing to do
    from paths import prep_backgrounds
    import depth_motion
    real, depth_motion.make_layers = depth_motion.make_layers, lambda *a, **k: (_ for _ in ()).throw(AssertionError('layers cut again after a hit'))
    before = {p.name: p.stat().st_mtime_ns for p in (w2 / 'bg').iterdir()}
    try: prep_backgrounds(v, w2, only=set(ids)); depth_motion.build(v, w2 / 'bg', ids)
    finally: depth_motion.make_layers = real
    assert before == {p.name: p.stat().st_mtime_ns for p in (w2 / 'bg').iterdir()}, 'a file the cache placed was made again'


def test_damaged_and_half_written_entries_are_rebuilt():
    v, ids, _ = make_video(); root = fresh_cache(); want = without_cache(v, ids); with_cache(v, ids)
    entries = sorted(p for p in root.iterdir() if (p / 'meta.json').exists())
    assert len(entries) == 2 * len(ids), entries
    f = next(p for p in entries[0].iterdir() if p.name != 'meta.json'); f.write_bytes(f.read_bytes()[:50])      # cut off
    (entries[1] / 'meta.json').unlink()                                                                          # never finished
    (entries[2] / 'meta.json').write_text('{"files": ')                                                          # half a record
    w, a, b = with_cache(v, ids)
    assert a[1] + b[1] == 3, f'3 damaged entries, {a[1] + b[1]} rebuilt'
    assert snapshot(w / 'bg') == want


def test_an_entry_that_agrees_with_itself_but_lacks_a_file_is_rebuilt():
    """a fresh-context review found it: meta.json and the files match each other, one expected name is gone; into a work folder that has the files already"""
    v, ids, _ = make_video(); root = fresh_cache(); want = without_cache(v, ids); w, _, _ = with_cache(v, ids)
    metas = [p / 'meta.json' for p in root.iterdir() if (p / 'meta.json').exists()]
    m = next(m for m in metas if 'near.webp' in json.loads(m.read_text())['files'])
    d = json.loads(m.read_text()); del d['files']['near.webp']; m.write_text(json.dumps(d))
    _, a, b = with_cache(v, ids, work=w)
    assert a[1] + b[1] == 1 and 'near.webp' in json.loads(m.read_text())['files'], (a, b)
    assert snapshot(w / 'bg') == want


def test_a_fault_inside_the_cache_never_stops_a_build():
    import media_cache as mc
    v, ids, _ = make_video(); fresh_cache(); want = without_cache(v, ids)
    def boom(*a, **k): raise KeyError('near.webp')
    for name in ('_place', '_libs'):      # while the files are placed, and while the work list is made
        real = getattr(mc, name); setattr(mc, name, boom)
        try: w, a, b = with_cache(v, ids)
        finally: setattr(mc, name, real)
        assert a == (0, 0) and b == (0, 0), (name, a, b)
        from paths import prep_backgrounds
        import depth_motion
        prep_backgrounds(v, w, only=set(ids)); depth_motion.build(v, w / 'bg', ids)
        assert snapshot(w / 'bg') == want, name


def test_another_layout_gets_another_key():
    import media_cache as mc
    up, lay = mc.upscale_key('1'), mc.layers_key('1', '2')
    real = dict(mc.LAYER_FILES)
    mc.LAYER_FILES['extra.png'] = '_extra.png'
    try: assert mc.layers_key('1', '2') != lay, 'another file set, same key'
    finally: mc.LAYER_FILES.clear(); mc.LAYER_FILES.update(real)
    for kind, key, make in (('upscale', up, lambda: mc.upscale_key('1')), ('layers', lay, lambda: mc.layers_key('1', '2'))):
        old = mc._BUILDERS[kind]
        def other(*a): return {}
        mc._BUILDERS[kind] = other
        try: assert make() != key, f'other {kind} entry code, same key'
        finally: mc._BUILDERS[kind] = old


def test_a_hub_entry_with_a_bad_image_is_not_used():
    """the files and meta.json on the Hub agree with each other, the picture does not decode or has another width"""
    import io, hashlib, media_cache as mc
    from PIL import Image
    v, ids, _ = make_video(); fake = FakeHub(); hub = mc.Hub(api=fake, download=fake.download)
    fresh_cache(); want = without_cache(v, ids); with_cache(v, ids, hub)
    small = io.BytesIO(); Image.new('RGB', (100, 20)).save(small, 'JPEG')
    ups = sorted((fake.dir / 'cache').glob('*/*/up.jpg')); fars = sorted((fake.dir / 'cache').glob('*/*/far.jpg'))
    bad = [(ups[0], b'POISON'), (ups[1], small.getvalue()), (fars[0], fars[0].read_bytes()[:200])]
    for f, data in bad:
        f.write_bytes(data); m = f.parent / 'meta.json'; d = json.loads(m.read_text()); d['files'][f.name] = hashlib.sha256(data).hexdigest(); m.write_text(json.dumps(d))
    short = ups[2].parent; (short / 'up.jpg').unlink()      # and a file the Hub lost
    fresh_cache(); w, a, b = with_cache(v, ids, hub)
    assert a[1] + b[1] == 4, f'4 bad hub entries, {a[1] + b[1]} rebuilt'
    assert snapshot(w / 'bg') == want
    assert all(f.read_bytes() != data for f, data in bad) and (short / 'up.jpg').exists(), 'the bad entries stay on the hub'


def test_a_damaged_or_half_placed_work_folder_is_repaired():
    v, ids, _ = make_video(); fresh_cache(); want = without_cache(v, ids); w, _, _ = with_cache(v, ids)
    i = ids[0]; (w / 'bg' / f'{i}.jpg').write_bytes(b'cut'); (w / 'bg' / f'{i}_mid.webp').unlink()
    with no_building(): with_cache(v, ids, work=w)
    assert snapshot(w / 'bg') == want


def test_changed_picture_depth_or_tool_code_changes_the_key():
    import media_cache as mc, depth_motion
    a = mc.layers_key('1', '2')
    assert a != mc.layers_key('9', '2') and a != mc.layers_key('1', '9') and mc.upscale_key('1') != mc.upscale_key('2')
    real = depth_motion.make_layers
    def make_layers(img, depth=None): return None
    depth_motion.make_layers = make_layers
    try: assert mc.layers_key('1', '2') != a, 'other layer code, same key'
    finally: depth_motion.make_layers = real


def _race(video, ids, log):
    import media_cache as mc, time
    for name in ('_build_upscale', '_build_layers'):
        real = getattr(mc, name)
        def slow(*x, real=real, name=name):
            with open(log, 'a') as f: f.write(name + '\n')
            time.sleep(0.3); return real(*x)
        setattr(mc, name, slow)
    with_cache(video, ids)


def test_builds_at_the_same_time_make_each_entry_once():
    v, ids, _ = make_video(); fresh_cache(); log = new('log') / 'built'
    ps = [multiprocessing.get_context('fork').Process(target=_race, args=(v, ids, log)) for _ in range(3)]
    [p.start() for p in ps]; [p.join(120) for p in ps]
    assert [p.exitcode for p in ps] == [0, 0, 0]
    assert len(log.read_text().split()) == 2 * len(ids), log.read_text()


def _quiet(f):
    """-> (f(), what it printed)"""
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out): r = f()
    return r, out.getvalue()


class Log:
    """a list a fake fills in the Hub process and the test reads here"""
    def __init__(self): self.f = new('log') / 'lines'; self.f.touch()
    def append(self, x):
        with open(self.f, 'a') as h: h.write(x + '\n')
    def __iter__(self): return iter(self.f.read_text().split())
    def __len__(self): return len(list(iter(self)))


def test_a_network_loss_mid_pull_stops_the_pull_and_uploads_nothing_again():
    """huggingface_hub raises LocalEntryNotFoundError for an outage or a timeout, and it is a subclass of EntryNotFoundError"""
    import threading, media_cache as mc
    from huggingface_hub.errors import LocalEntryNotFoundError
    v, ids, _ = make_video(); fake = FakeHub(); n = len(ids)
    fresh_cache(); want = without_cache(v, ids); with_cache(v, ids, mc.Hub(api=fake, download=fake.download))
    # one entry arrives whole, then the network is gone
    good = sorted((fake.dir / 'cache').glob('*/*/up.jpg'))[0].parent.name; calls = Log(); came = threading.Semaphore(0)
    def dies(repo, filename, repo_type, local_dir):
        calls.append(filename)
        if good in filename:
            fake.download(repo, filename, repo_type, local_dir); came.release(); return
        for _ in range(2): came.acquire(timeout=5)      # the good entry's two files are in first
        came.release(2)
        raise LocalEntryNotFoundError('cannot reach the Hub')
    root = fresh_cache(); commits = fake.commits
    (w, a, b), said = _quiet(lambda: with_cache(v, ids, mc.Hub(api=fake, download=dies)))
    assert fake.commits == commits, 'entries that are on the hub were uploaded again'
    assert snapshot(w / 'bg') == want
    assert a[0] == 1 and b == (0, n), f'the entry that came whole is kept, the rest built here: {a} {b}'
    assert said.count('media cache: could not') == 1 and 'LocalEntryNotFoundError' in said, said
    assert not any(f.endswith('.webp') for f in calls), 'the second pull went to a Hub that had just failed'


def test_a_failed_read_uploads_nothing_even_a_proven_broken_entry_and_a_later_build_repairs_it():
    import threading, media_cache as mc
    from huggingface_hub.errors import LocalEntryNotFoundError
    v, ids, _ = make_video(); fake = FakeHub(); fresh_cache(); with_cache(v, ids, mc.Hub(api=fake, download=fake.download))
    bad = sorted((fake.dir / 'cache').glob('*/*/up.jpg'))[0]; bad.write_bytes(b'broken'); came = threading.Semaphore(0)
    def dies(repo, filename, repo_type, local_dir):
        if bad.parent.name in filename:
            fake.download(repo, filename, repo_type, local_dir); came.release(); return
        for _ in range(2): came.acquire(timeout=5)
        came.release(2)
        raise LocalEntryNotFoundError('cannot reach the Hub')
    fresh_cache(); commits = fake.commits; _quiet(lambda: with_cache(v, ids, mc.Hub(api=fake, download=dies)))
    assert fake.commits == commits and bad.read_bytes() == b'broken', 'uploaded to a Hub that had just failed'
    fresh_cache(); with_cache(v, ids, mc.Hub(api=fake, download=fake.download))
    assert bad.read_bytes() != b'broken' and fake.commits == commits + 1, 'a later build did not repair it'


def test_a_failed_download_stops_the_queued_ones_at_once():
    import threading, time, media_cache as mc
    from huggingface_hub.errors import LocalEntryNotFoundError
    calls = Log()
    def gone(repo, filename, repo_type, local_dir):
        calls.append(filename)
        time.sleep(0.2); raise LocalEntryNotFoundError('timed out')
    fresh_cache(); hub = mc.Hub(api=FakeHub(), download=gone); t0 = time.time()
    got, broken, error = hub.pull({f'{i:064x}': ['up.jpg'] for i in range(500)})
    assert got == 0 and not broken and error.kind == 'LocalEntryNotFoundError', (got, broken, error)
    assert len(calls) <= 8 and time.time() - t0 < 5, f'{len(calls)} downloads tried, {time.time() - t0:.1f}s'


def test_the_mirror_that_cannot_be_set_up_is_left_out():
    import media_cache as mc, huggingface_hub
    v = new('v'); (v / 'visuals').mkdir(); (v / 'visuals/media_manifest.json').write_text('{}')
    def boom(): raise PermissionError('token file cannot be read')
    real = huggingface_hub.get_token; huggingface_hub.get_token = boom
    os.environ.pop('YS_MEDIA_CACHE_HF')
    try: r, said = _quiet(lambda: mc.mirror_for(v))
    finally: os.environ['YS_MEDIA_CACHE_HF'] = '0'; huggingface_hub.get_token = real
    assert r is None and said.count('media cache:') == 1, (r, said)


def test_after_a_failed_read_nothing_new_is_uploaded():
    """one entry is new to the hub and another cannot be downloaded: the new one waits for a later build (review 3 S5)"""
    import media_cache as mc
    from huggingface_hub.errors import LocalEntryNotFoundError
    v, ids, _ = make_video(); fake = FakeHub(); fresh_cache(); with_cache(v, ids[:2], mc.Hub(api=fake, download=fake.download))
    def dies(repo, filename, repo_type, local_dir): raise LocalEntryNotFoundError('cannot reach the Hub')
    fresh_cache(); commits = fake.commits
    (_, a, _), said = _quiet(lambda: with_cache(v, ids, mc.Hub(api=fake, download=dies)))
    assert a == (0, len(ids)) and 'LocalEntryNotFoundError' in said, (a, said)
    assert fake.commits == commits, 'uploaded to a Hub that had just failed'


def _silent_hub(mode):
    """A server that accepts every connection. It answers only the path lookup ('push': nothing is there; 'pull': all of it is there);
    every other request gets no byte back, ever. 'lookup' answers nothing at all. 'put' (nothing is there) also answers the two requests that come
    before a file upload without hf_xet, and is silent on the upload itself. -> (server, what it was asked)"""
    import socketserver, threading, urllib.parse
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    asked = []; never = threading.Event()
    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def log_message(self, *a): pass
        def out(self, value):
            out = json.dumps(value).encode()
            self.send_response(200); self.send_header('content-type', 'application/json'); self.send_header('content-length', str(len(out))); self.end_headers(); self.wfile.write(out)
        def _serve(self):
            asked.append(f'{self.command} {self.path}')
            body = self.rfile.read(int(self.headers.get('content-length') or 0))
            if '/paths-info/' in self.path and mode != 'lookup':
                paths = urllib.parse.parse_qs(body.decode()).get('paths', []) if mode == 'pull' else []
                self.out([dict(type='file', path=p, size=1, oid='0' * 40) for p in paths])
            elif mode == 'put' and '/preupload/' in self.path:
                self.out(dict(files=[dict(path=f['path'], uploadMode='regular' if f['path'].endswith('.json') else 'lfs', shouldIgnore=False) for f in json.loads(body)['files']]))
            elif mode == 'put' and 'objects/batch' in self.path:
                me = f'http://127.0.0.1:{self.server.server_port}'
                self.out(dict(transfer='basic', objects=[dict(oid=o['oid'], size=o['size'], authenticated=True, actions=dict(upload=dict(href=me + '/put/' + o['oid']))) for o in json.loads(body)['objects']]))
            else: never.wait()
        do_GET = do_POST = do_HEAD = do_PUT = _serve
    srv = ThreadingHTTPServer(('127.0.0.1', 0), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, asked


_CHILD = '''
import sys, pathlib, json
sys.path[:0] = [sys.argv[1] + '/pipeline/render/engine', sys.argv[1] + '/pipeline/imagery']
import media_cache as mc
mc.KEYS_S = mc.STALL_S = mc.COMMIT_S = 3; mc.PULL_S = 30
v = pathlib.Path(sys.argv[2]); ids = json.loads(sys.argv[3]); w = pathlib.Path(sys.argv[4]); hub = mc.Hub()
print('RESULT', mc.backgrounds(v, w / 'bg', ids, hub), mc.layers(v, w / 'bg', ids, hub), flush=True)
'''


def _hub_env(srv):
    home = new('hfhome'); (home / '.agent_harnesses.json').write_text('{"standardEnvVars": [], "harnesses": {}}')      # else the library fetches it first (its own 3 s limit)
    env = dict(os.environ, HF_ENDPOINT=f'http://127.0.0.1:{srv.server_port}', HF_HOME=str(home), HF_TOKEN='hf_not_a_token',
               HF_HUB_DISABLE_XET='1', NO_PROXY='127.0.0.1', no_proxy='127.0.0.1')
    env.pop('HF_HUB_OFFLINE', None)
    return env


def _against_a_silent_hub(mode):
    """the real huggingface_hub client in a process of its own, which must finish AND exit"""
    v, ids, _ = make_video(); fresh_cache(); want = without_cache(v, ids); fresh_cache(); w = new('work'); srv, asked = _silent_hub(mode)
    env = _hub_env(srv)
    try: p = subprocess.run([sys.executable, '-c', _CHILD, str(ROOT), str(v), json.dumps(ids), str(w)], capture_output=True, text=True, timeout=60, env=env)
    except subprocess.TimeoutExpired: raise AssertionError(f'the build still waits on a silent Hub after 60 s ({mode}); asked: {asked[:4]}')
    finally: srv.shutdown(); srv.server_close()
    n = len(ids)
    assert p.returncode == 0 and f'RESULT (0, {n}) (0, {n})' in p.stdout, p.stdout[-900:] + p.stderr[-900:]
    assert snapshot(w / 'bg') == want, 'wrong files after a silent Hub'
    assert p.stdout.count('Stalled') == 1 and 'skipped' in p.stdout, 'said once, with what was skipped: ' + p.stdout
    return p.stdout, asked


def test_a_hub_that_never_answers_the_lookup_is_left_after_its_limit():
    said, asked = _against_a_silent_hub('lookup')
    assert len(asked) == 1, f'asked again after a stall: {asked}'


def test_a_hub_that_never_answers_a_download_is_left_after_its_limit():
    # the lookup says every entry is there, then no download gets an answer
    v, ids, _ = make_video()
    said, asked = _against_a_silent_hub('pull')
    assert f'skipped {len(ids)} of {len(ids)} entries' in said and not any('/commit/' in a for a in asked), (said, asked)


def test_a_hub_that_never_answers_an_upload_is_left_after_its_limit():
    said, asked = _against_a_silent_hub('push')
    assert 'could not upload' in said and sum('/paths-info/' in a for a in asked) == 1, (said, asked)


def test_an_upload_that_stalls_on_the_file_itself_does_not_keep_the_process_alive():
    """without hf_xet the library uploads through a thread pool of its own, which Python joins at exit: the script ended, the process did not"""
    said, asked = _against_a_silent_hub('put')
    assert any(a.startswith('PUT ') for a in asked), f'the upload itself was never reached: {asked}'
    assert 'could not upload' in said, said


class Panic(BaseException):
    """stands for a panic in a library's native code, which is not an Exception"""


def test_a_fault_of_any_kind_in_the_hub_never_stops_the_build_and_is_said():
    import signal, media_cache as mc
    v, ids, _ = make_video(); want = without_cache(v, ids); full = FakeHub(); fresh_cache(); with_cache(v, ids, mc.Hub(api=full, download=full.download))
    def panic(*a, **k): raise Panic('boom')
    def die(*a, **k): os.kill(os.getpid(), signal.SIGKILL)
    for fault, name in ((panic, 'Panic'), (die, 'HubProcessDied')):
        for stage in ('lookup', 'download', 'upload'):
            fake = FakeHub() if stage != 'download' else full
            api = FakeHub(); api.dir = fake.dir; api._commits = fake._commits
            if stage == 'lookup': api.get_paths_info = fault
            if stage == 'upload': api.create_commit = fault
            fresh_cache()
            try: (w, a, b), said = _quiet(lambda: with_cache(v, ids, mc.Hub(api=api, download=fault if stage == 'download' else api.download)))
            except BaseException as e: raise AssertionError(f'{name} in the {stage} stopped the build: {type(e).__name__}')
            assert snapshot(w / 'bg') == want, (name, stage)
            assert said.count(name) == 1 and 'skipped' in said, (name, stage, said)


def test_nothing_of_a_stalled_pull_arrives_later():
    import time, media_cache as mc
    ran = Log()
    def late(repo, filename, repo_type, local_dir):
        time.sleep(1.5); d = pathlib.Path(local_dir) / filename; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(b'late'); ran.append(filename)
    old = mc.STALL_S; mc.STALL_S = 0.5; root = fresh_cache()
    try: (got, broken, error), _ = _quiet(lambda: mc.Hub(api=FakeHub(), download=late).pull({'0' * 64: ['up.jpg']}))
    finally: mc.STALL_S = old
    assert got == 0 and error.kind == 'Stalled', (got, error)
    time.sleep(2)
    assert not len(ran) and not list(root.glob('.tmp-*')), (list(ran), list(root.glob('.tmp-*')))


def test_one_build_has_one_total_of_waiting_on_the_hub():
    """every call answers inside its own limit, together they are too slow"""
    import time, media_cache as mc
    v, ids, _ = make_video(); want = without_cache(v, ids)
    class Slow(FakeHub):
        def get_paths_info(self, *a, **k):
            time.sleep(0.7); return super().get_paths_info(*a, **k)
    fake = Slow(); old = getattr(mc, 'BUDGET_S', None); mc.BUDGET_S = 1; fresh_cache(); t0 = time.time()
    try: (w, a, b), said = _quiet(lambda: with_cache(v, ids, mc.Hub(api=fake, download=fake.download)))
    finally: mc.BUDGET_S = old
    assert said.count("this build's 1 s") == 1 and snapshot(w / 'bg') == want, said


def _children(pid):
    """the live child processes of pid"""
    out = []
    for f in pathlib.Path('/proc').glob('[0-9]*/stat'):
        try: state, parent = f.read_text().rsplit(')', 1)[1].split()[:2]
        except OSError: continue
        if int(parent) == pid and state != 'Z': out.append(int(f.parent.name))
    return out


def _alive(pid):
    try: return pathlib.Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[0] != 'Z'
    except OSError: return False


def test_a_killed_build_is_not_waited_for_and_its_hub_process_ends_by_itself():
    import signal, time
    srv, asked = _silent_hub('lookup')
    code = ("import sys; sys.path.insert(0, sys.argv[1] + '/pipeline/render/engine'); import media_cache as mc; "
            "mc.KEYS_S, mc.MARGIN_S = 8, 1; mc.Hub().keys(['0' * 64])")
    p = subprocess.Popen([sys.executable, '-c', code, str(ROOT)], env=_hub_env(srv), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        t0 = time.time()
        while not asked and time.time() - t0 < 30: time.sleep(0.1)
        assert asked, 'the lookup never arrived'
        hub = _children(p.pid); assert len(hub) == 1, hub
        p.send_signal(signal.SIGKILL)
        try: p.communicate(timeout=4)      # as a caller that captures the build's output
        except subprocess.TimeoutExpired: raise AssertionError('the caller of a killed build still waits: its Hub process holds the output')
        assert _alive(hub[0]), 'the Hub process was gone already: this run proves nothing about the output'
        t0 = time.time()
        while _alive(hub[0]) and time.time() - t0 < 20: time.sleep(0.2)
        assert not _alive(hub[0]), 'the Hub process is still running 20 s after its build was killed'
    finally: p.kill(); p.wait(); srv.shutdown(); srv.server_close()


_STAND_IN = """
import os, subprocess, sys, time
w = int(sys.argv[2]); quiet = subprocess.DEVNULL
g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'], pass_fds=[w], stdin=quiet, stdout=quiet, stderr=quiet)
open(__file__ + '.grandchild', 'w').write(str(g.pid))
print('{"found": ["x/stray/meta.json"]}', flush=True)
os.write(w, b'{"found": ["x/real/meta.json"]}\\n{"ok": true}\\n')
time.sleep(60)
"""


def test_the_report_is_read_up_to_ok_only_from_its_own_pipe_and_the_process_is_reaped():
    """a stand-in for the Hub process, started as the real one is: it prints a line that looks like a result, leaves a grandchild holding the
    report pipe, and does not end"""
    import signal, time, media_cache as mc
    d = new('standin'); (d / 'media_cache.py').write_text(_STAND_IN); made = []
    class Seen(subprocess.Popen):
        def __init__(self, args, **k):
            super().__init__(args, **k)
            if '--hub' in args: made.append(self)
    old = mc.HERE, mc.KEYS_S, subprocess.Popen; mc.HERE, mc.KEYS_S, subprocess.Popen = d, 20, Seen
    try:
        t0 = time.time(); held = mc.Hub().keys(['0' * 64]); took = time.time() - t0
        assert held == {'real'} and took < 10, (held, took)
        assert len(made) == 1 and made[0].returncode == -signal.SIGKILL, f'not killed and reaped: {[p.returncode for p in made]}'
    finally:
        mc.HERE, mc.KEYS_S, subprocess.Popen = old
        for p in made: p.kill(); p.wait()
        g = d / 'media_cache.py.grandchild'
        if g.exists(): os.kill(int(g.read_text()), signal.SIGKILL)


def test_no_hub_process_is_started_once_the_build_has_used_its_waiting_time():
    import media_cache as mc
    started = []; hub = mc.Hub(); hub.spent = hub.budget
    def start(job): started.append(job); raise AssertionError('a Hub process was started with no time left')
    hub._start = start
    try: hub.keys(['0' * 64])
    except mc.Stalled: pass
    else: raise AssertionError('no time left, and no error')
    assert not started


def test_a_pull_that_trickles_is_ended_by_the_whole_pull_limit():
    import media_cache as mc, time
    from huggingface_hub.errors import RemoteEntryNotFoundError
    fake = FakeHub(); calls = Log()
    def slow(repo, filename, repo_type, local_dir):
        calls.append(filename); time.sleep(0.2); fake.download(repo, filename, repo_type, local_dir)
    old = {n: getattr(mc, n, None) for n in ('STALL_S', 'PULL_S')}; mc.STALL_S, mc.PULL_S = 30, 1
    fresh_cache(); t0 = time.time()
    try: (got, broken, error), said = _quiet(lambda: mc.Hub(api=fake, download=slow).pull({f'{i:064x}': ['up.jpg'] for i in range(200)}))
    finally:
        for n, x in old.items(): setattr(mc, n, x)
    assert time.time() - t0 < 4 and error.kind == 'Stalled' and len(calls) < 100, (time.time() - t0, error, len(calls))


class FakeHub:
    """a folder that stands for the dataset, behind the two calls media_cache.Hub uses"""
    def __init__(self):
        self.dir = new('hub'); self._commits = Log()
    @property
    def commits(self): return len(self._commits)
    def get_paths_info(self, repo, paths, repo_type):      # as the Hub: a path that is not there is left out
        from types import SimpleNamespace
        return [SimpleNamespace(path=p) for p in paths if (self.dir / p).is_file()]
    def create_commit(self, repo, ops, repo_type, commit_message):
        self._commits.append('commit')
        for o in ops:
            d = self.dir / o.path_in_repo; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(o.path_or_fileobj, d)
    def download(self, repo, filename, repo_type, local_dir):
        from huggingface_hub.errors import RemoteEntryNotFoundError
        if not (self.dir / filename).is_file():      # what hf_hub_download raises on a 404
            try: import httpx2 as httpx
            except ImportError: import httpx      # huggingface_hub 1.x
            raise RemoteEntryNotFoundError(filename, response=httpx.Response(404, request=httpx.Request('GET', 'http://hub/' + filename)))
        d = pathlib.Path(local_dir) / filename; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(self.dir / filename, d)


def test_the_mirror_fills_an_empty_machine_and_a_broken_download_is_rebuilt():
    import media_cache as mc
    v, ids, _ = make_video(); fake = FakeHub(); hub = mc.Hub(api=fake, download=fake.download); n = len(ids)
    fresh_cache(); want = without_cache(v, ids); with_cache(v, ids, hub)
    entries = list((fake.dir / 'cache').glob('*/*'))
    assert len(entries) == 2 * n and fake.commits == 2 and all(len(p.parent.name) == 2 and p.name.startswith(p.parent.name) for p in entries), entries
    fresh_cache()
    with no_building(): w, a, b = with_cache(v, ids, hub)
    assert a == (n, 0) and b == (n, 0) and snapshot(w / 'bg') == want
    assert fake.commits == 2, 'uploaded again what was there'
    bad = next(p for p in (fake.dir / 'cache').rglob('*') if p.is_file() and p.name != 'meta.json'); bad.write_bytes(b'broken')
    fresh_cache(); w, a, b = with_cache(v, ids, hub)
    assert a[1] + b[1] == 1 and snapshot(w / 'bg') == want
    assert bad.read_bytes() != b'broken', 'the broken entry stays broken on the hub'
    fresh_cache()
    with no_building(): w, a, b = with_cache(v, ids, hub)
    assert snapshot(w / 'bg') == want


def test_a_hub_or_cache_that_fails_never_stops_a_build():
    import media_cache as mc
    v, ids, _ = make_video(); want = without_cache(v, ids)
    class Down:
        def keys(self, keys): raise ConnectionError('hub is down')
    fresh_cache(); w, _, _ = with_cache(v, ids, Down()); assert snapshot(w / 'bg') == want
    class NoWrite(FakeHub):
        def create_commit(self, *a, **k): raise PermissionError('read-only token')
    f = NoWrite(); fresh_cache(); w, _, _ = with_cache(v, ids, mc.Hub(api=f, download=f.download)); assert snapshot(w / 'bg') == want
    blocked = new('blocked') / 'file'; blocked.write_text('not a folder'); os.environ['YS_MEDIA_CACHE'] = str(blocked)
    w, a, b = with_cache(v, ids); assert a == (0, 0) and b == (0, 0) and not list((w / 'bg').glob('*'))


def test_the_mirror_is_only_for_videos_whose_media_live_on_the_hub():
    import media_cache as mc
    v = new('v'); (v / 'visuals').mkdir()
    os.environ.pop('YS_MEDIA_CACHE_HF')
    try: assert mc.mirror_for(v) is None
    finally: os.environ['YS_MEDIA_CACHE_HF'] = '0'
    (v / 'visuals/media_manifest.json').write_text('{}'); assert mc.mirror_for(v) is None      # switched off


def _build_video():
    """make_video() with what build.py needs: two pictures used, one of them with a depth map and moving"""
    v, ids, deep = make_video(); (v / 'voice').mkdir()
    rows = [dict(p=p, s=0, sec='Hook' if p < 1 else 'Chapter 1', vis='x', text=f'Line {p}.', say=f'Line {p}.', t0=0.0, dur=2.0) for p in range(2)]
    (v / 'voice/sentences.json').write_text(json.dumps(rows)); (v / 'voice/lines.json').write_text(json.dumps(rows))
    (v / 'visuals/spec.py').write_text(f"HOOK_PARAGRAPHS = 1\nSPEC = [dict(bg='{next(i for i in ids if i != deep[0])}', steps=[[{{'k':'bgm','img':'{deep[0]}'}}]])]\n")
    return v


def _run_build(v, env):
    """-> (what build.py printed, the files of WORK/bg)"""
    w = new('w'); p = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/build.py'), str(v), str(w)], capture_output=True, text=True, timeout=300, env=env)
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
    return p.stdout, {f.name: f.read_bytes() for f in (w / 'bg').iterdir()}


def test_build_py_takes_a_second_work_folder_from_the_cache():
    v = _build_video(); fresh_cache(); out = [_run_build(v, None) for _ in range(2)]
    assert 'upscaled pictures: 0 hit (0 from Hugging Face), 2 built' in out[0][0], out[0][0]
    assert 'upscaled pictures: 2 hit (0 from Hugging Face), 0 built' in out[1][0] and 'depth layers: 1 hit (0 from Hugging Face), 0 built' in out[1][0], out[1][0]
    assert out[0][1] == out[1][1]


def _holding_hub():
    """A server with the four requests the cache makes, keeping what is committed: lookup, preupload, commit, download. -> (server, its files)"""
    import base64, hashlib, threading, urllib.parse
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    files = {}
    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def log_message(self, *a): pass
        def out(self, body, status=200, **headers):
            self.send_response(status)
            for k, v in headers.items(): self.send_header(k.replace('_', '-'), v)
            self.send_header('content-length', str(len(body))); self.end_headers()
            if self.command != 'HEAD': self.wfile.write(body)
        def do_POST(self):
            body = self.rfile.read(int(self.headers.get('content-length') or 0))
            if '/paths-info/' in self.path:
                asked = urllib.parse.parse_qs(body.decode()).get('paths', [])
                r = [dict(type='file', path=p, size=len(files[p]), oid='0' * 40) for p in asked if p in files]
            elif '/preupload/' in self.path:
                r = dict(files=[dict(path=f['path'], uploadMode='regular', shouldIgnore=False) for f in json.loads(body)['files']])
            elif '/commit/' in self.path:
                for row in map(json.loads, body.splitlines()):
                    if row['key'] == 'file': files[row['value']['path']] = base64.b64decode(row['value']['content'])
                r = dict(commitUrl=f'http://127.0.0.1/datasets/x/y/commit/{"1" * 40}', commitOid='1' * 40)
            else: return self.out(b'', 404)
            self.out(json.dumps(r).encode(), content_type='application/json')
        def do_GET(self):
            data = files.get(urllib.parse.unquote(self.path.split('/resolve/main/')[-1].split('?')[0]))
            if data is None: return self.out(b'', 404, X_Error_Code='EntryNotFound')
            self.out(data, ETag=f'"{hashlib.sha256(data).hexdigest()}"', X_Repo_Commit='1' * 40)
        do_HEAD = do_GET
    srv = ThreadingHTTPServer(('127.0.0.1', 0), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, files


def test_build_py_sends_to_the_hub_and_an_empty_machine_takes_it_back_with_the_real_client():
    """the path a render takes: build.py, mirror_for, the Hub process, huggingface_hub; only the server is local"""
    v = _build_video(); (v / 'visuals/media_manifest.json').write_text('{"files": []}'); srv, files = _holding_hub(); out = []
    try:
        for _ in range(2):
            env = _hub_env(srv); env.pop('YS_MEDIA_CACHE_HF', None); env['YS_MEDIA_CACHE'] = str(new('cache')); out.append(_run_build(v, env))
    finally: srv.shutdown(); srv.server_close()
    first, second = out[0][0], out[1][0]
    assert 'upscaled pictures: 2 sent to Hugging Face' in first and 'depth layers: 1 sent to Hugging Face' in first, first
    assert sum(p.endswith('/meta.json') for p in files) == 3, sorted(files)
    assert 'upscaled pictures: 2 hit (2 from Hugging Face), 0 built' in second and 'depth layers: 1 hit (1 from Hugging Face), 0 built' in second, second
    assert out[0][1] == out[1][1], 'what came back from the Hub differs from what was built'


if __name__ == '__main__':
    fails = []
    try:
        for n, f in list(globals().items()):
            if n.startswith('test_') and callable(f):
                try: f()
                except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(('real pictures' if os.environ.get('YS_MEDIA_TEST_VIDEO') else 'made pictures') + ': ' + ('\n'.join(fails) if fails else 'media cache test: all good')); sys.exit(1 if fails else 0)
