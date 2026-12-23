"""media_cache.py: one shared, content-addressed cache for the files build.py derives from pictures (speed audit item 6; docs/MEDIA_CACHE.md).

The upscaled jpg (paths.prep_backgrounds) and the depth layers (depth_motion.build) are the same in every work folder, so they are made once:
  key   = sha256(kind, bytes of the source picture and depth map, source code of the functions that make the files, library versions)
  value = the derived files, each with its sha256 in meta.json
  where = $YS_MEDIA_CACHE or ~/.cache/ys-media, mirrored to Hugging Face dataset Greattests/youtube-studio-media under cache/<first 2 of key>/<key>/
build.py calls backgrounds() and layers() BEFORE the two functions above: they put the files and their stamps into WORK/bg, and the functions then
find nothing to do. A cache that cannot be read or written, or a Hub that fails, never stops a build: those two functions make the files as before."""
import contextlib, fcntl, functools, hashlib, inspect, json, os, pathlib, platform, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'imagery'))
REPO = 'Greattests/youtube-studio-media'
PREFIX = 'cache'
LAYER_FILES = {'far.jpg': '_far.jpg', 'mid.webp': '_mid.webp', 'near.webp': '_near.webp', 'layers.json': '.layers.json'}      # stamp last
ASK = 500             # paths in one Hub lookup
PER_COMMIT = 100      # entries in one Hub commit: an entry's files are always in the same commit, so a reader never sees half of one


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


def _hubdir(key):
    return f'{PREFIX}/{key[:2]}/{key}'      # 256 folders: the Hub advises under 10,000 items in one


class Hub:
    """The mirror on Hugging Face. api and download are replaced by fakes in tests."""
    def __init__(self, api=None, download=None):
        from huggingface_hub import HfApi, hf_hub_download
        from huggingface_hub.utils import disable_progress_bars
        disable_progress_bars()      # thousands of bar lines would bury the build's own output
        self.api = api or HfApi(); self.download = download or hf_hub_download

    def keys(self, keys):
        """-> which of these entries the mirror holds. Asks for their meta.json by path: the dataset is never listed."""
        paths = [f'{_hubdir(k)}/meta.json' for k in sorted(set(keys))]
        return {p.path.split('/')[-2] for i in range(0, len(paths), ASK) for p in self.api.get_paths_info(REPO, paths[i:i + ASK], repo_type='dataset')}

    def pull(self, wanted):
        """wanted: {key: file names}. Fetch these entries into the local cache -> (number taken, keys proven broken: built here and
        uploaded again, the error that stopped the pull or None). Only a 404 means a file is not there. Any other error (network,
        timeout, rate limit, token) stops the downloads not yet started; an entry not fetched in full is not judged."""
        from huggingface_hub.errors import RemoteEntryNotFoundError      # NOT EntryNotFoundError: an outage raises a subclass of that
        tmp = _tmpdir(); stop = threading.Event(); errors = []; unfetched = set()
        try:
            def fetch(job):
                key, path = job
                if stop.is_set(): unfetched.add(key); return
                try: self.download(REPO, path, repo_type='dataset', local_dir=str(tmp))
                except RemoteEntryNotFoundError: pass      # a file short: the entry then fails the check below
                except Exception as e:
                    stop.set(); errors.append(e); unfetched.add(key)
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(fetch, [(k, f'{_hubdir(k)}/{n}') for k, names in wanted.items() for n in ['meta.json', *names]]))
            got = 0; broken = set()
            for k, names in wanted.items():
                if k in unfetched: continue
                made = tmp / _hubdir(k)
                if not _sound(made, names): broken.add(k); continue
                with _lock(k):
                    if not valid(root() / k, names): _install(k, made); got += 1
            return got, broken, errors[0] if errors else None
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def push(self, keys):
        from huggingface_hub import CommitOperationAdd
        keys = sorted(keys)
        for i in range(0, len(keys), PER_COMMIT):
            ops = [CommitOperationAdd(path_in_repo=f'{_hubdir(k)}/{f.name}', path_or_fileobj=str(f)) for k in keys[i:i + PER_COMMIT] for f in sorted((root() / k).iterdir())]
            self.api.create_commit(REPO, ops, repo_type='dataset', commit_message=f'media cache: {len(keys[i:i + PER_COMMIT])} entries')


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
    print(f'media cache: {what} ({type(e).__name__}: {str(e).splitlines()[0][:160] if str(e) else ""})', flush=True)


def _run(label, items, mirror):
    """items: [(key, file names, build(tmp), place(files))]. -> (hits, built); (0, 0) when the cache gave up (the build then makes what is not placed)."""
    if not items: return 0, 0
    built = 0; fetched = 0; remote = None; broken = set(); failed = None
    try:
        _sweep()
        if mirror and not getattr(mirror, 'down', False):
            try:
                remote = mirror.keys([k for k, _, _, _ in items])
                need = {k: names for k, names, _, _ in items if k in remote and not valid(root() / k, names)}
                if need: fetched, broken, failed = mirror.pull(need); remote -= broken
            except Exception as e:      # the network, the token, the Hub: the files are then made here, as without a mirror
                failed = e
            if failed:      # not asked again in this build: every further try can take minutes
                mirror.down = True; _warn('could not read the Hugging Face mirror', failed)
        for key, names, build, place in items:
            files, new = _make(key, names, build); built += new
            place(files)
        if remote is not None:
            # not on the hub (also those an earlier failed upload left behind) or proven broken there; after a failed read, only the proven broken
            send = {k for k, names, _, _ in items if (k in broken if failed else k not in remote) and valid(root() / k, names)}
            if send:
                try: mirror.push(send); print(f'media cache: {label}: {len(send)} sent to Hugging Face', flush=True)
                except Exception as e: _warn('could not upload to the Hugging Face mirror', e)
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
