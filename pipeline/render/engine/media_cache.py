"""media_cache.py: one shared, content-addressed cache for the files build.py derives from pictures (speed audit item 6; docs/MEDIA_CACHE.md).

The upscaled jpg (paths.prep_backgrounds) and the depth layers (depth_motion.build) are the same in every work folder, so they are made once:
  key   = sha256(kind, bytes of the source picture and depth map, source code of the functions that make the files, library versions)
  value = the derived files, each with its sha256 in meta.json
  where = $YS_MEDIA_CACHE or ~/.cache/ys-media, mirrored to Hugging Face dataset Greattests/youtube-studio-media under cache/<first 2 of key>/<key>/
build.py calls backgrounds() and layers() BEFORE the two functions above: they put the files and their stamps into WORK/bg, and the functions then
find nothing to do. A cache that cannot be read or written, or a Hub that fails or never answers, does not stop a build: those two functions make
the files as before. Every Hub call runs in a process of its own that is killed and reaped at a wall-clock limit, so no thread, pool or panic of the
library can hold the build or end it (huggingface_hub sets no time limit on its client)."""
import collections, contextlib, fcntl, functools, hashlib, inspect, json, os, pathlib, platform, select, shutil, signal, subprocess, sys, tempfile, threading, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'imagery'))
REPO = 'Greattests/youtube-studio-media'
PREFIX = 'cache'
LAYER_FILES = {'far.jpg': '_far.jpg', 'mid.webp': '_mid.webp', 'near.webp': '_near.webp', 'layers.json': '.layers.json'}      # stamp last
ASK = 500             # paths in one Hub lookup
PER_COMMIT = 100      # entries in one Hub commit: an entry's files are always in the same commit, so a reader never sees half of one
# Wall-clock limits on the Hub, in seconds. huggingface_hub's own client has timeout=None: a Hub that accepts and never answers held a build for ever.
KEYS_S = 60           # one lookup of up to ASK paths
STALL_S = 90          # a pull in which no further file arrives
PULL_S = 600          # one whole pull, however steadily it trickles (a build without the cache took 538 s)
COMMIT_S = 300        # one upload commit of up to PER_COMMIT entries
BUDGET_S = 900        # all the waiting on the Hub in one build
MARGIN_S = 30         # a Hub process whose build was killed ends itself this long after its limit


def root():
    return pathlib.Path(os.environ.get('YS_MEDIA_CACHE') or pathlib.Path.home() / '.cache/ys-media')


def _sha(b): return hashlib.sha256(b).hexdigest()


def _key(kind, inputs, code, libs):
    return _sha(json.dumps(dict(kind=kind, inputs=inputs, code=_sha(code.encode()), libs=libs), sort_keys=True).encode())


def _libs(numeric):
    import PIL
    from PIL import features
    v = dict(pillow=PIL.__version__, jpg=features.version('jpg'), webp=features.version('webp'), machine=platform.machine())
    if numeric:
        import numpy, scipy
        v.update(numpy=numpy.__version__, scipy=scipy.__version__)
    return v


def _files(kind):
    """The file names one entry of this kind holds, no more and no fewer."""
    return ['up.jpg'] if kind == 'upscale' else list(LAYER_FILES)


def _layout(kind):
    """An entry's layout version: its file names and the code here that fills it. Another layout never shares a key with an old entry."""
    return json.dumps(_files(kind)) + inspect.getsource(_BUILDERS[kind])


def upscale_key(src_sha):
    import paths
    return _key('upscale', [src_sha], inspect.getsource(paths.prep_backgrounds) + _layout('upscale'), _libs(False))


def layers_key(src_sha, depth_sha):
    """The depth map is the depth model's output, so its bytes stand for the model and its revision."""
    import depth_motion as dm
    code = ''.join(inspect.getsource(f) for f in (dm._blur, dm.make_layers, dm.build)) + str(dm.W)
    return _key('layers', [src_sha, depth_sha], code + _layout('layers'), _libs(True))


def valid(entry, names):
    """-> the entry's {file name: sha256} when it lists exactly `names` and every file is there and unchanged, else None."""
    try:
        files = json.loads((entry / 'meta.json').read_text())['files']
        return files if set(files) == set(names) and all(_sha((entry / n).read_bytes()) == s for n, s in files.items()) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


@contextlib.contextmanager
def _lock(key):
    d = root() / '.locks'; d.mkdir(parents=True, exist_ok=True)
    with open(d / f'{key}.lock', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)      # freed by the system if the process dies
        yield


def _tmpdir():
    root().mkdir(parents=True, exist_ok=True)
    return pathlib.Path(tempfile.mkdtemp(prefix='.tmp-', dir=root()))


def _sweep():
    """Folders left by a killed build, over a day old."""
    for d in root().glob('.tmp-*'):
        with contextlib.suppress(OSError):
            if time.time() - d.stat().st_mtime > 86400: shutil.rmtree(d, ignore_errors=True)


def _install(key, made):
    """made: a folder holding one entry's files and meta.json. Moved into place whole (rename). Call under _lock(key)."""
    dst = root() / key
    if dst.exists(): shutil.rmtree(dst)
    os.rename(made, dst)


def _build_upscale(src, tmp):
    import paths
    (tmp / 'v/visuals/backgrounds').mkdir(parents=True); (tmp / 'v/visuals/backgrounds/x.jpg').write_bytes(src)
    (tmp / 'w').mkdir(); (tmp / 'w/noise.png').touch()      # the paper grain is not cached: do not make it once per picture
    paths.prep_backgrounds(tmp / 'v', tmp / 'w', only={'x'})
    return {'up.jpg': tmp / 'w/bg/x.jpg'}


def _build_layers(src, depth, tmp):
    import depth_motion
    (tmp / 'v/visuals/backgrounds').mkdir(parents=True); (tmp / 'v/visuals/backgrounds/x.jpg').write_bytes(src)
    if depth is not None:
        (tmp / 'v/visuals/depth').mkdir(); (tmp / 'v/visuals/depth/x.png').write_bytes(depth)
    depth_motion.build(tmp / 'v', tmp / 'w', ['x'])
    return {n: tmp / 'w' / ('x' + suffix) for n, suffix in LAYER_FILES.items()}


_BUILDERS = {'upscale': _build_upscale, 'layers': _build_layers}


def _width(name):
    """The width an image file of an entry must have (None: not an image)."""
    if name == 'up.jpg': return 2112      # paths.prep_backgrounds
    if name.endswith(('.jpg', '.webp')):
        import depth_motion
        return depth_motion.W


def _sound(entry, names):
    """valid(), and every image decodes to its expected width: an entry from the Hub is only trusted after this (its own meta.json proves no more than itself)."""
    if not valid(entry, names): return False
    from PIL import Image
    try:
        for n in names:
            if _width(n):
                with Image.open(entry / n) as im:
                    im.load()
                    if im.width != _width(n): return False
            elif n.endswith('.json'):
                json.loads((entry / n).read_text())
    except Exception:      # whatever a broken or hostile file makes the decoder raise
        return False
    return True


def _make(key, names, build):
    """-> (files {name: sha256}, True when built now). One builder per key at a time; the others wait and take its files."""
    with _lock(key):
        files = valid(root() / key, names)
        if files: return files, False
        tmp = _tmpdir()
        try:
            made = tmp / 'entry'; made.mkdir(); files = {}
            for name, path in build(tmp).items():
                shutil.move(path, made / name); files[name] = _sha((made / name).read_bytes())
            (made / 'meta.json').write_text(json.dumps(dict(files=files)))
            _install(key, made)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return files, True


def _write(path, data):
    tmp = path.with_name(f'.tmp-{os.getpid()}-{path.name}'); tmp.write_bytes(data); os.replace(tmp, path)


def _place(key, files, outs, stamp):
    """Copy an entry into WORK/bg. outs: [(entry name, target path)]; stamp: (path, text) or None when the stamp is one of the files (last in outs)."""
    want = [(n, p) for n, p in outs if not (p.exists() and _sha(p.read_bytes()) == files[n])]
    stamp_path = stamp[0] if stamp else outs[-1][1]
    if want:
        stamp_path.unlink(missing_ok=True)      # killed half way: no stamp, so nothing trusts the files
        if not stamp and outs[-1] not in want: want.append(outs[-1])
        for n, p in want: _write(p, (root() / key / n).read_bytes())
    if stamp and not (stamp_path.exists() and stamp_path.read_text() == stamp[1]): _write(stamp_path, stamp[1].encode())


class HubError(RuntimeError):
    """A Hub call that failed; kind is the name of what was raised in the Hub process."""
    def __init__(self, kind, text):
        super().__init__(text); self.kind = kind


class Stalled(HubError):
    """The Hub did not answer within the limit."""
    def __init__(self, text): super().__init__('Stalled', text)


def _serve(api, download, job, out):
    """In the Hub process: do one job, report on `out` as JSON lines, then end with os._exit: exit handlers would wait for the library's own threads."""
    lock = threading.Lock()
    def say(**m):
        with lock: out.write((json.dumps(m) + '\n').encode()); out.flush()
    def failed(e):      # BaseException too: a panic in a library's native code is not an Exception
        say(error=[type(e).__name__, (str(e).splitlines() or [''])[0][:160]])
    try:
        signal.signal(signal.SIGALRM, signal.SIG_DFL); signal.alarm(job['life'])      # ends it even if nobody is left to kill it
        if job['op'] == 'lookup':
            say(found=[p.path for p in api.get_paths_info(REPO, job['paths'], repo_type='dataset')])
        elif job['op'] == 'upload':
            from huggingface_hub import CommitOperationAdd
            ops = [CommitOperationAdd(path_in_repo=r, path_or_fileobj=f) for r, f in job['files']]
            api.create_commit(REPO, ops, repo_type='dataset', commit_message=job['message'])
        else:
            from huggingface_hub.errors import RemoteEntryNotFoundError      # NOT EntryNotFoundError: an outage raises a subclass of that
            queue = collections.deque(enumerate(job['paths'])); stop = threading.Event()
            def fetch():
                while not stop.is_set():
                    try: i, path = queue.popleft()
                    except IndexError: return
                    try: download(REPO, path, repo_type='dataset', local_dir=job['into'])
                    except RemoteEntryNotFoundError: pass      # a file short: the entry then fails its check
                    except BaseException as e:
                        stop.set(); failed(e); return
                    say(done=i)
            workers = [threading.Thread(target=fetch, daemon=True) for _ in range(8)]
            for t in workers: t.start()
            for t in workers: t.join()
        say(ok=True)
    except BaseException as e:
        failed(e)
    finally:
        os._exit(0)


def _hubdir(key):
    return f'{PREFIX}/{key[:2]}/{key}'      # 256 folders: the Hub advises under 10,000 items in one


class Hub:
    """The mirror on Hugging Face, for one build. api and download are replaced by fakes in tests."""
    def __init__(self, api=None, download=None):
        self.api = api; self.download = download; self.budget = BUDGET_S; self.spent = 0.0

    def _start(self, job):
        """Start the Hub process for one job -> (the fd its report arrives on, stop() that kills and reaps it and gives its exit code)."""
        r, w = os.pipe()
        try:
            if self.api is None and self.download is None:      # a fresh interpreter: nothing of this process's library state is inherited
                with tempfile.TemporaryFile() as f:
                    f.write(json.dumps(job).encode()); f.seek(0)
                    # its report has its own fd; it gets no stdout or stderr, so a caller that captures a build's output never waits for it
                    proc = subprocess.Popen([sys.executable, str(HERE / 'media_cache.py'), '--hub', str(w)], stdin=f, pass_fds=[w],
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                def stop():
                    proc.kill(); return proc.wait()
            else:      # the fakes of a test live in this process only: fork
                sys.stdout.flush()
                pid = os.fork()
                if pid == 0:
                    os.close(r); _serve(self.api, self.download, job, os.fdopen(w, 'wb'))
                def stop():
                    os.kill(pid, signal.SIGKILL); return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        except BaseException:
            os.close(r); raise
        finally:
            os.close(w)
        return r, stop

    def _job(self, job, limit, what, stall=None):
        """Run one Hub job -> (the messages it reported, None or the HubError that ended it). The process is dead and reaped when this returns:
        nothing of it can arrive later, and there is nothing to wait for at exit."""
        left = self.budget - self.spent
        if left <= 0: return [], Stalled(f'no time left: this build has waited {self.budget:g} s on the Hub')
        cap = min(limit, left); job['life'] = int(cap) + 1 + MARGIN_S
        t0 = last = time.monotonic(); msgs = []; rest = b''; over = None
        fd, stop = self._start(job)
        try:
            while not any('ok' in m for m in msgs):
                now = time.monotonic(); wait = t0 + cap - now
                if stall: wait = min(wait, last + stall - now)
                if wait <= 0:
                    if now - t0 < cap: over = f'{what} gave no further file for {stall:g} s'
                    elif cap < limit: over = f"{what} used up this build's {self.budget:g} s for waiting on the Hub"
                    else: over = f'{what} gave no answer in {limit:g} s'
                    break
                if not select.select([fd], [], [], wait)[0]: continue
                chunk = os.read(fd, 65536)
                if not chunk: break
                *lines, rest = (rest + chunk).split(b'\n')
                for line in lines:
                    msgs.append(json.loads(line))
                    if 'done' in msgs[-1]: last = time.monotonic()
        finally:
            code = stop(); os.close(fd); self.spent += time.monotonic() - t0
        error = next((HubError(*m['error']) for m in msgs if 'error' in m), None)
        if not error and over: error = Stalled(over)
        if not error and not any('ok' in m for m in msgs): error = HubError('HubProcessDied', f'it ended without an answer (exit {code})')
        return msgs, error

    def keys(self, keys):
        """-> which of these entries the mirror holds. Asks for their meta.json by path: the dataset is never listed."""
        paths = [f'{_hubdir(k)}/meta.json' for k in sorted(set(keys))]
        held = set()
        for i in range(0, len(paths), ASK):
            msgs, error = self._job(dict(op='lookup', paths=paths[i:i + ASK]), KEYS_S, 'the lookup')
            if error: raise error
            held.update(p.split('/')[-2] for m in msgs for p in m.get('found', []))
        return held

    def pull(self, wanted):
        """wanted: {key: file names}. Fetch these entries into the local cache -> (number taken, keys proven broken: built here and
        uploaded again by a build whose reads all worked, the error that stopped the pull or None). Only a 404 means a file is not there.
        Any other error stops the downloads not yet started; so do STALL_S without a further file and PULL_S in all.
        An entry not fetched in full is not judged."""
        tmp = _tmpdir()
        try:
            jobs = [(k, f'{_hubdir(k)}/{n}') for k, names in wanted.items() for n in ['meta.json', *names]]
            msgs, error = self._job(dict(op='download', paths=[path for _, path in jobs], into=str(tmp)), PULL_S, 'the pull', stall=STALL_S)
            arrived = {m['done'] for m in msgs if 'done' in m}
            got = 0; broken = set(); unfetched = {k for i, (k, _) in enumerate(jobs) if i not in arrived}
            for k, names in wanted.items():
                if k in unfetched: continue
                made = tmp / _hubdir(k)
                if not _sound(made, names): broken.add(k); continue
                with _lock(k):
                    if not valid(root() / k, names): _install(k, made); got += 1
            if error: print(f'media cache: skipped {len(unfetched)} of {len(wanted)} entries of this pull, they are built here', flush=True)
            return got, broken, error
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def push(self, keys):
        keys = sorted(keys)
        for i in range(0, len(keys), PER_COMMIT):
            part = keys[i:i + PER_COMMIT]
            files = [(f'{_hubdir(k)}/{f.name}', str(f)) for k in part for f in sorted((root() / k).iterdir())]
            _, error = self._job(dict(op='upload', files=files, message=f'media cache: {len(part)} entries'), COMMIT_S,
                                 f'an upload of {len(part)} entries (it may or may not have arrived)')
            if error: raise error


def mirror_for(video):
    """-> a Hub, or None. On for videos whose media already live on Hugging Face (they have a media manifest) when a token is there;
    so test videos never upload. YS_MEDIA_CACHE_HF=0 turns it off."""
    if os.environ.get('YS_MEDIA_CACHE_HF') == '0' or os.environ.get('HF_HUB_OFFLINE') == '1': return None
    if not (pathlib.Path(video) / 'visuals/media_manifest.json').exists(): return None
    try:
        from huggingface_hub import get_token
        return Hub() if get_token() else None
    except ImportError:
        return None
    except Exception as e:
        _warn('no Hugging Face mirror', e)
        return None


def _warn(what, e):
    print(f'media cache: {what} ({getattr(e, "kind", type(e).__name__)}: {str(e).splitlines()[0][:160] if str(e) else ""})', flush=True)


def _run(label, items, mirror):
    """items: [(key, file names, build(tmp), place(files))]. -> (hits, built); (0, 0) when the cache gave up (the build then makes what is not placed)."""
    if not items: return 0, 0
    built = 0; fetched = 0; remote = None; failed = None
    try:
        _sweep()
        if mirror and getattr(mirror, 'down', False):
            print(f'media cache: {label}: skipped the mirror for {len(items)} entries: it failed earlier in this build', flush=True)
        elif mirror:
            try:
                remote = mirror.keys([k for k, _, _, _ in items])
                need = {k: names for k, names, _, _ in items if k in remote and not valid(root() / k, names)}
                if need:
                    fetched, broken, failed = mirror.pull(need); remote -= broken      # proven broken there: sent again below
            except Exception as e:      # the network, the token, the Hub: the files are then made here, as without a mirror
                failed = e
            if failed:      # not asked again in this build: every further try can take minutes
                mirror.down = True; _warn('could not read the Hugging Face mirror', failed)
                if remote is None: print(f'media cache: {label}: skipped the mirror for {len(items)} entries: not looked up, not fetched, not uploaded', flush=True)
        for key, names, build, place in items:
            files, new = _make(key, names, build); built += new
            place(files)
        if remote is not None and not failed:      # after any failed call nothing more is asked of the Hub in this build
            # not on the hub (also those an earlier failed upload left behind) or proven broken there
            send = {k for k, names, _, _ in items if k not in remote and valid(root() / k, names)}
            if send:
                try: mirror.push(send); print(f'media cache: {label}: {len(send)} sent to Hugging Face', flush=True)
                except Exception as e:
                    mirror.down = True
                    _warn('could not upload to the Hugging Face mirror', e)
                    print(f'media cache: {label}: upload of {len(send)} entries skipped or unconfirmed; they stay in the local cache', flush=True)
    except Exception as e:      # any fault of the cache: no build stops for it
        _warn('not usable, the build makes the files itself', e)
        return 0, 0
    print(f'media cache: {label}: {len(items) - built} hit ({fetched} from Hugging Face), {built} built', flush=True)
    return len(items) - built, built


def _source(video, name, dirs):
    return next((p for p in (video / 'visuals' / d / f'{name}.jpg' for d in dirs) if p.exists()), None)


def _guarded(f):
    """A fault while the work list is made (a key, a picture that cannot be read) also leaves the files to the build."""
    @functools.wraps(f)
    def g(*a, **k):
        try: return f(*a, **k)
        except Exception as e:
            _warn('not usable, the build makes the files itself', e)
            return 0, 0
    return g


@_guarded
def backgrounds(video, bgdir, names, mirror=None):
    """WORK/bg/<name>.jpg and its .sha stamp, as paths.prep_backgrounds writes them (backgrounds wins over archive, as there)."""
    video, bgdir = pathlib.Path(video), pathlib.Path(bgdir); bgdir.mkdir(parents=True, exist_ok=True); items = []
    for name in sorted(names):
        f = _source(video, name, ('backgrounds', 'archive'))
        if not f: continue
        src = f.read_bytes(); h = _sha(src)
        key = upscale_key(h)
        items.append((key, _files('upscale'), lambda tmp, src=src: _build_upscale(src, tmp),
                      lambda files, k=key, name=name, h=h: _place(k, files, [('up.jpg', bgdir / f'{name}.jpg')], (bgdir / f'{name}.jpg.sha', h))))
    return _run('upscaled pictures', items, mirror)


@_guarded
def layers(video, bgdir, ids, mirror=None):
    """WORK/bg/<id>_far.jpg, _mid.webp, _near.webp and .layers.json, as depth_motion.build writes them."""
    video, bgdir = pathlib.Path(video), pathlib.Path(bgdir); bgdir.mkdir(parents=True, exist_ok=True); items = []
    for i in sorted(ids):
        f = _source(video, i, ('backgrounds', 'archive'))
        if not f: continue
        dp = video / 'visuals/depth' / f'{i}.png'; src = f.read_bytes(); depth = dp.read_bytes() if dp.exists() else None
        key = layers_key(_sha(src), _sha(depth) if depth is not None else '')
        items.append((key, _files('layers'), lambda tmp, src=src, depth=depth: _build_layers(src, depth, tmp),
                      lambda files, key=key, i=i: _place(key, files, [(n, bgdir / f'{i}{s}') for n, s in LAYER_FILES.items()], None)))
    return _run('depth layers', items, mirror)


if __name__ == '__main__' and sys.argv[1:2] == ['--hub']:      # the Hub process (Hub._start): one job on stdin, the report on the given fd
    from huggingface_hub import HfApi, hf_hub_download
    from huggingface_hub.utils import disable_progress_bars
    disable_progress_bars()
    _serve(HfApi(), hf_hub_download, json.load(sys.stdin), os.fdopen(int(sys.argv[2]), 'wb'))
