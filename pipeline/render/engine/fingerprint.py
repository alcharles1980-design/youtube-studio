"""fingerprint.py: the one content fingerprint of a chunk (PILOT_LESSONS 204; R20a, 21 Dec 2026). Used by chunks.py (the render), prefilm.py and cloud_render.py.

A frame may be reused only when every input that makes it is byte-identical. Before 21 Dec 2026 the key hashed one `bg` file per paragraph from
visuals/backgrounds and named every other picture by NAME only: an archive picture read as 'missing', a depth layer, a face, the logo, noise.png, a font
or shoot.py could change and nothing re-filmed. The key of a paragraph now covers:
  - KEY_VERSION and the page template without its data (page_tmpl.html code, as before);
  - the paragraph's own entry and beats and the previous paragraph's (times in frames relative to the start; chunks.py builds that part);
  - the BYTES of every picture file the page loads for paragraphs i-1 and i, read from the built page's own bg/ folder (the upscaled jpg and the
    _mid / _near depth layers; archive pictures too): `beat_images()` mirrors page_tmpl.html's own loading;
  - the FACE and LOGO data (they sit inside the data block that the template hash cuts out);
  - noise.png, the bundled font files, shoot.py (encode settings, preload code) and the engine's render_env.json;
  - draft mode.
A named picture that is not there raises FileNotFoundError: nothing hashes as 'missing'. The memo is keyed by (path, size, mtime_ns), never by path alone."""
import hashlib, json, os, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_MEMO = {}
FILE_EXT = r'(?:jpe?g|webp|png|svg|gif|avif|mp4|webm|woff2?|ttf|otf)'      # every file type a page can load from bg/ (review 8 row B: the NVIDIA wordmark is an svg)
RAW_IMG = re.compile(r'bg/([\w\-]+(?:\.[\w\-]+)*?\.' + FILE_EXT + r')\b')      # a superset of build.py's r'bg/(\w+)\.jpg'


def file_hash(p):
    p = pathlib.Path(p); st = p.stat()          # raises FileNotFoundError: a named file that is missing is an error, never 'missing'
    k = (str(p), st.st_size, st.st_mtime_ns)
    if k not in _MEMO: _MEMO[k] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    return _MEMO[k]


def beat_images(beats, paras, i):
    """-> sorted picture file names (with extension) the page loads to draw paragraph i: its background and every picture its beats name
    (bgm / map `img`, wall `imgs`, split `a.img` / `b.img`; a bgm with depth layers `L` also its _mid and _near webp). Mirrors page_tmpl.html."""
    names = set(); P = paras[i]
    if P.get('bg') and P['bg'] != 'paper': names.add(f"{P['bg']}.jpg")
    for b in beats:
        if b.get('para') != i: continue
        for o in b.get('add', []):
            if o.get('img'):
                names.add(f"{o['img']}.jpg")
                if o.get('k') == 'bgm' and o.get('L'): names.update((f"{o['img']}_far.jpg", f"{o['img']}_mid.webp", f"{o['img']}_near.webp"))
            for x in o.get('imgs', []) or []: names.add(f'{x}.jpg')
            for x in (o.get('a'), o.get('b')):
                if isinstance(x, dict) and x.get('img'): names.add(f"{x['img']}.jpg")
        names.update(m.group(1) for m in RAW_IMG.finditer(json.dumps(b)))      # raw <img src="bg/x.jpg"> inside a beat's HTML (NVIDIA RESEARCH_PROFIT, SpaceX NO_NEXT); build.py prepares them by the same regex (review 7 row 2)
    return sorted(names)


def data_parts(html):
    """FACE and LOGO text (inside the data block the template hash cuts out)."""
    m = re.search(r', FACE=(.*?), LOGO=(.*?); ?window\.TOTAL=', html, re.S)
    if not m: raise ValueError('fingerprint: the page has no FACE / LOGO data block (the template changed?): chunk keys would drop them')
    return hashlib.sha256(m.group(1).encode()).hexdigest()[:16], hashlib.sha256(m.group(2).encode()).hexdigest()[:16]


def picture_dir(page, bgdir=None):
    d = pathlib.Path(page).parent / 'bg'
    return d if d.is_dir() else pathlib.Path(bgdir) if bgdir else d


def pictures(page, bgdir, beats, paras, i):
    """-> [(name, hash)] for paragraphs i-1 and i, read from the built page's bg/ (else bgdir)."""
    d = picture_dir(page, bgdir); names = set(beat_images(beats, paras, i)) | (set(beat_images(beats, paras, i - 1)) if i else set())
    out = []
    if builds_paths_in_js(beats, paras, i, names): out += [('bg-folder/' + n, h) for n, h in folder_hashes(d)]      # review 9 K: a path built in JS cannot be parsed: key the whole folder (re-filming is cheap, a stale frame is not)
    for n in sorted(names):
        f = d / n
        if not f.exists() and bgdir and (pathlib.Path(bgdir) / n).exists(): f = pathlib.Path(bgdir) / n
        if not f.exists(): raise FileNotFoundError(f'fingerprint: paragraph {i} loads {n} but {f} does not exist: build the page again (python3 pipeline/render/engine/build.py) before keying or filming')
        out.append((n, file_hash(f)))
    return out


def builds_paths_in_js(beats, paras, i, names):
    """True when paragraph i-1 or i may load a picture the parse did not name: a 'bg/' in its beats that no parsed name accounts for (a template literal `bg/${x}.jpg`, 'bg/'+x),
    (`names`, the parsed names, is not used)."""
    for j in ([i - 1] if i else []) + [i]:
        blob = json.dumps([b for b in beats if b.get('para') == j])
        if blob.count('bg/') > len(RAW_IMG.findall(blob)): return True
    return False


def folder_hashes(d, skip=()):
    """-> [(relative path, content hash)] of EVERY file under folder d (sorted); [] when d is not a folder."""
    d = pathlib.Path(d)
    return sorted((str(f.relative_to(d)), file_hash(f)) for f in d.rglob('*') if f.is_file() and not any(x in f.relative_to(d).parts for x in skip)) if d.is_dir() else []


def fonts_dir(page):
    d = pathlib.Path(page).parent / 'fonts'
    return d if d.is_dir() else ROOT / 'env/fonts'


_ENV = {}
_BROWSER_OK = set()
_FF = []


def ffmpeg_version():
    import subprocess
    if not _FF:
        try: _FF.append(subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout.split('\n')[0][:60])
        except OSError: _FF.append('no ffmpeg')
    return _FF[0]


def render_python():
    """the python that films: env YS_RENDER_PYTHON, else ~/.venvs/render/bin/python (scripts/setup_render_env.sh); None when missing."""
    p = pathlib.Path(os.environ.get('YS_RENDER_PYTHON') or pathlib.Path.home() / '.venvs/render/bin/python')
    return str(p) if p.exists() else None


def env_actual(py=None):
    """-> {'playwright': version, 'chromium': the browser revision playwright pins} of the render python, or {'playwright': 'unavailable'}. Part of every chunk key (review 5)."""
    import subprocess
    py = py or render_python()
    if not py: return {'playwright': 'unavailable'}
    if py not in _ENV:
        code = ("import importlib.metadata as m, json, pathlib, playwright; b=json.load(open(pathlib.Path(playwright.__file__).parent/'driver/package/browsers.json'))['browsers']; "
                "print(json.dumps(dict(playwright=m.version('playwright'), chromium=[x.get('revision') for x in b if x['name']=='chromium-headless-shell'][0] if any(x['name']=='chromium-headless-shell' for x in b) else [x.get('revision') for x in b if x['name']=='chromium'][0])))")
        r = subprocess.run([py, '-c', code], capture_output=True, text=True)
        try: _ENV[py] = json.loads(r.stdout)
        except ValueError: _ENV[py] = {'playwright': 'unreadable'}
    return _ENV[py]


def require_render_env():
    """-> the python to film with, or exit with a clear message: missing venv or a playwright that is not the one render_env.json names (review 5; never a quiet fallback).
    Only a draft (YS_DRAFT) may go on with another version, with a warning."""
    want = json.loads((HERE / 'render_env.json').read_text())['playwright']; py = render_python(); got = env_actual(py)['playwright']
    if py and got == want and py in _BROWSER_OK: return py      # once per process (review 8 row H: chunks.py asks once per chunk)
    if py and got == want:
        import subprocess      # the browser itself must be installed too (review 7 row 7), else the film dies after the gates with playwright's own traceback
        r = subprocess.run([py, '-c', 'import pathlib; from playwright.sync_api import sync_playwright as s\nwith s() as p: print(pathlib.Path(p.chromium.executable_path).exists())'], capture_output=True, text=True)
        if r.stdout.strip() != 'True': raise SystemExit('RENDER-ENV: the playwright package is right but its Chromium is not installed here. Run: bash scripts/setup_render_env.sh, then export PLAYWRIGHT_BROWSERS_PATH as the script prints')
        _BROWSER_OK.add(py); return py
    msg = f"RENDER-ENV: filming needs playwright {want} (render_env.json); {'no render python found' if not py else 'this one has ' + got}. Run: bash scripts/setup_render_env.sh"
    if os.environ.get('YS_DRAFT') and py: print(msg + ' (a draft: going on with it)', flush=True); return py
    raise SystemExit(msg)


def globals_fingerprint(page):
    """what every chunk of this page shares: noise, fonts, shoot.py, render_env.json, FACE, LOGO."""
    page = pathlib.Path(page); g = {}
    noise = page.parent / 'noise.png'; g['noise'] = file_hash(noise) if noise.exists() else ''
    fd = fonts_dir(page); g['fonts'] = sorted((f.name, file_hash(f)) for f in fd.glob('*') if f.is_file()) if fd.is_dir() else []
    g['shoot'] = file_hash(HERE / 'shoot.py')
    env = HERE / 'render_env.json'; g['env'] = file_hash(env) if env.exists() else ''
    g['face_logo'] = data_parts(page.read_text()); g['render_env'] = env_actual(); g['ffmpeg'] = ffmpeg_version()
    return g


INPUT_DIRS = ('bg', 'fonts', 'assets', 'noise')      # the ONLY folders of a work folder a page loads from (hook pages and page_tmpl.html: bg/, fonts/fonts.css, noise.png; assets/ and noise/ for a page that adds them)
INPUT_FILES = ('noise.png',)      # the only file of the work folder's root a page loads
INPUT_TYPES = ('.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif', '.avif', '.mp4', '.webm', '.css', '.js', '.json', '.woff', '.woff2', '.ttf', '.otf')      # what a page can load from those folders; never the render's own outputs (review 10, first row)


def work_inputs(work):
    """Content hashes of what a page in this work folder can load: the allow-listed folders (INPUT_DIRS, those file types only) and INPUT_FILES, plus the bundled fonts. Never the work folder's root,
    never any other folder, never what a render writes (contact sheets, *.inputs.json, chapters.json, chunks.json, final_check, stills, other renders and picture packs). No page text is parsed for names
    (review 9 K: hook pages build paths in JS)."""
    work = pathlib.Path(work); g = {}
    for name in INPUT_DIRS:
        d = work / name; g[name] = sorted((str(f.relative_to(d)), file_hash(f)) for f in d.rglob('*') if f.is_file() and f.suffix.lower() in INPUT_TYPES) if d.is_dir() else []
    g['files'] = [(n, file_hash(work / n)) for n in INPUT_FILES if (work / n).is_file()]
    fb = ROOT / 'env/fonts'; g['bundled_fonts'] = sorted((str(f.relative_to(fb)), file_hash(f)) for f in fb.rglob('*') if f.is_file()) if fb.is_dir() else []
    return g


def inputs_digest(work, draft='', py=None):
    """-> hex digest of work_inputs, shoot.py, render_env.json, the actual playwright / Chromium of the python that films (py), the ffmpeg version and draft mode."""
    g = dict(inputs=work_inputs(work), shoot=file_hash(HERE / 'shoot.py'), env=file_hash(HERE / 'render_env.json') if (HERE / 'render_env.json').exists() else '',
             render_env=env_actual(py), ffmpeg=ffmpeg_version(), draft=draft)
    return hashlib.sha256(json.dumps(g, sort_keys=True).encode()).hexdigest()


def hook_fingerprint(work, draft='', py=None):
    """-> bytes: the key of the hook film: hook.html's bytes and inputs_digest. Errs toward re-filming: any change in bg/ re-films the hook."""
    return hashlib.sha256((pathlib.Path(work) / 'hook.html').read_bytes()).hexdigest().encode() + b'\n' + inputs_digest(work, draft, py).encode()


def body_film_key(work, n, py=None):
    """-> bytes: the key of the opening test's body film (frames 0..n of page.html): the page bytes, n and inputs_digest (review 9 L)."""
    return (pathlib.Path(work) / 'page.html').read_bytes() + str(n).encode() + inputs_digest(work, '', py).encode()
