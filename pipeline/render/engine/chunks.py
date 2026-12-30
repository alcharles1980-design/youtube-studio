"""Partial re-render: film the body one paragraph at a time and reuse every paragraph whose picture has not changed.
A paragraph's frames depend only on what the page draws in them (times taken relative to its start; the last picture of the
paragraph before it, which the cross-fade draws, included), the files they load and the page's code. Those make the chunk's key; a chunk
with the same key and the same frame count is reused from the cache, so a fix to three lines re-films three or four
paragraphs (minutes) instead of the whole body (~80 min on 2 CPUs).
usage (normally called by render_video.py --chunks):
  python chunks.py render VIDEO_DIR WORK_DIR             -> WORK_DIR/body_v.mp4 (cache: WORK_DIR/chunks/)
  python chunks.py seed VIDEO_DIR OLD_WORK_DIR OLD_BODY.mp4 CACHE_DIR
      cut an earlier render's body into chunks keyed from OLD_WORK_DIR/page.html, so the next render reuses them
      (one re-encode at CRF 18: visually lossless). OLD_BODY.mp4 starts at the body's first frame.
  python chunks.py plan VIDEO_DIR WORK_DIR                -> which paragraphs would be re-filmed (cache WORK_DIR/chunks/)"""
import json, re, sys, os, math, hashlib, pathlib, subprocess, concurrent.futures as cf
HERE = pathlib.Path(__file__).resolve().parent
FPS = 30
import fingerprint
sys.path.insert(0, str(HERE)); import media_safe
KEY_VERSION = 'key-v4-drawn'
# The draw rules a key knows (P113). A page is keyed by what it draws only when its draw rule is one of these; anything else is keyed by the WHOLE
# page (every change re-films every part: slow, never stale). SCENE_DRAW: sha256[:16] of a scene page's script from `const ALLI=` to </script>
# (SHOTS, ELS, paint, render). After editing that section of a page2.html: read it, teach scene_drawn() any new thing it draws from, add the new hash.
SCENE_DRAW = ('73930a834aacc97f',      # content/2026-12-17-spacex-filings-story/visuals/v5/page2.html
              'c7346e848137e72e',      # pipeline/render/scene/page2.html, the shared builder's (fitDoc measures the document's own box only)
              # content/2026-12-30-anthropic/visuals/v5/page2.html (frozen): the shared page's section but for one comment and headlines sorted last in ELS.
              # That sort is stable and reads only the element's own kind, so the drawing order still follows from the data scene_drawn() lists.
              'c4cad6630c20075b')
PAGE_GLOBALS = re.compile(r'\b(BEATS|PARAS|SHOTS|ALLI|ELS|TOTAL)\b')

def page_data(page):
    h = pathlib.Path(page).read_text()
    beats = json.loads(re.search(r'const BEATS=(\[.*?\]), PARAS=', h, re.S).group(1))
    paras = json.loads(re.search(r', PARAS=(\[.*?\]), FACE=', h, re.S).group(1))
    total = float(re.search(r'window\.TOTAL=([\d.]+)', h).group(1))
    # the template without its data: any code change re-films everything
    tmpl = re.sub(r'const BEATS=.*?window\.TOTAL=[\d.]+;', '', h, flags=re.S)
    return beats, paras, total, hashlib.sha256(tmpl.encode()).hexdigest()

def rel(x, t0):
    # times relative to the paragraph start, in whole frames: a re-assembled narration shifts them by a millisecond, which
    # changes no frame worth re-filming (13 Dec 2026: unrounded, 49 of 70 v6 paragraphs looked changed, 1 ms each)
    if isinstance(x, dict): return {k: (round((v - t0) * FPS) if k in ('t0', 't1') and isinstance(v, (int, float))
                                        else round(v, 2) if k == 'dur' and isinstance(v, (int, float)) else rel(v, t0)) for k, v in x.items()}
    if isinstance(x, list): return [rel(v, t0) for v in x]
    return x

file_hash = fingerprint.file_hash          # one hash function (fingerprint.py): a missing file raises, nothing hashes as 'missing'

def page_kind(page):
    """-> 'scene' (a page2.html whose draw rule is known), 'engine' (page_tmpl.html) or 'unknown'."""
    h = pathlib.Path(page).read_text()
    if 'const ALLI=' in h:
        head, tail = h.split('const ALLI=', 1)
        outside = [l for l in head.split('\n') if PAGE_GLOBALS.search(l) and not l.startswith('const BEATS=')]      # a helper above the draw rule that reads the whole film is not known
        return 'scene' if not outside and hashlib.sha256(('const ALLI=' + tail.split('</script>')[0]).encode()).hexdigest()[:16] in SCENE_DRAW else 'unknown'
    return 'engine' if 'function scene(pi,t)' in h else 'unknown'

def scene_drawn(beats, total, t0, a, z):
    """Everything a scene page draws from its data in frames a..z-1, times relative to the part's start t0 (mirrors page2.html render() and paint()).
    -> (key data, the drawn objects). A shot: a picture (bgm / scene); the one before the first is drawn while the first one's transition runs."""
    objs = [o for b in beats for o in b.get('add', [])]
    shots = sorted((o for o in objs if o.get('k') in ('bgm', 'scene')), key=lambda o: o['t0'])
    els = sorted((o for o in objs if o.get('k') not in ('bgm', 'scene')), key=lambda o: o.get('k') != 'gmap')      # the page's drawing order (z-order)
    first_t, last_t = a / FPS, max(a, z - 1) / FPS
    at = lambda t: max([0] + [i for i, o in enumerate(shots) if t >= o['t0'] - 1e-6])
    drawn, used = [], []
    if shots:
        i0, i1 = at(first_t), at(last_t); s = shots[i0]; tr = s.get('tr') or 'dis'
        d0 = 0 if tr == 'cut' else 0.45 if tr == 'dis' else 0.6
        before = i0 > 0 and d0 > 0 and first_t - s['t0'] < d0
        for i in range(i0 - 1 if before else i0, i1 + 1):
            o = shots[i]
            if i < i0: o = {k: v for k, v in o.items() if k != 'tr'}      # the earlier picture is painted; its own way in is not drawn again
            following = shots[i + 1]['t0'] if i + 1 < len(shots) else total      # paint(): the camera's speed comes from how long the picture stays
            drawn.append([rel(o, t0), round((following - t0) * FPS), i % 4]); used.append(o)      # i % 4: paint() picks the zoom and drift direction from the picture's number in the film
    on = [o for o in els if o['t0'] <= last_t and o.get('t1', float('inf')) > first_t]
    return [drawn, [rel(o, t0) for o in on]], used + on

def scene_pictures(objs):
    """the bg/ file names a scene page loads to draw these objects"""
    names = set()
    for o in objs:
        for x in (o, o.get('a'), o.get('b')):
            if isinstance(x, dict) and x.get('img'): names.add(f"{x['img']}.jpg")
        names.update(m.group(1) for m in fingerprint.RAW_IMG.finditer(json.dumps(o)))
    return sorted(names)

def chunk_plan(page, bgdir=None):
    """One key per paragraph (fingerprint.py): what the paragraph's frames draw, by page_kind(). The pictures are read from the built page's own bg/ folder; bgdir is only a fallback for a file that is not there."""
    beats, paras, total, th = page_data(page); glob = fingerprint.globals_fingerprint(page); kind = page_kind(page)
    if kind == 'unknown': print(f'chunks: {pathlib.Path(page).name} has a draw rule the keys do not know: every part is keyed by the whole page (any change re-films all)', file=sys.stderr, flush=True)
    version = KEY_VERSION + ('+draft720-' + os.environ['YS_DRAFT'] if os.environ.get('YS_DRAFT') else '')
    out = []
    for i, P in enumerate(paras):
        t0, t1 = P['t0'], (paras[i + 1]['t0'] if i + 1 < len(paras) else total)
        # frame f shows time f/FPS: a paragraph owns the frames from the first at or after its start
        a = math.ceil(t0 * FPS - 1e-6)
        z = math.ceil(t1 * FPS - 1e-6) if i + 1 < len(paras) else int(total * FPS)
        if kind == 'scene':
            data, objs = scene_drawn(beats, total, t0, a, z)
            data = [data, round((t1 - t0) * FPS)]
            pics = fingerprint.pictures(page, bgdir, beats, paras, i, names=scene_pictures(objs), blobs=[json.dumps(o) for o in objs])
        elif kind == 'engine':
            data = [rel(dict(P, t1=t1), t0), [rel(b, t0) for b in beats if b.get('para') == i], engine_previous(beats, paras, i, t0)]
            pics = fingerprint.pictures(page, bgdir, beats, paras, i)
        else:
            data = [i, rel(paras, t0), rel(beats, t0), round((total - t0) * FPS)]
            pics = fingerprint.folder_hashes(fingerprint.picture_dir(page, bgdir))
        key = hashlib.sha256(json.dumps([version, th, data, pics, glob], sort_keys=True).encode()).hexdigest()[:20]
        out.append(dict(i=i, key=key, a=a, z=z, n=z - a))
    return out

def engine_previous(beats, paras, i, t0):
    """What page_tmpl.html's 0.3 s cross-fade draws of paragraph i-1 (render()): at a chapter start its whole scene, elsewhere baseHTML: its background
    (zoom by how far the paragraph has run, and the 0.6 s beat pulse) or its last documentary picture (bgm) with that picture's own framing and start."""
    if not i: return []
    Q = paras[i - 1]; mine = [b for b in beats if b.get('para') == i - 1]
    entry = rel(Q, t0)      # its own start and end too: the background's zoom is (t - t0) / (t1 - t0)
    if paras[i].get('chapter'): return [entry, [rel(b, t0) for b in mine]]
    pictures = [b for b in mine for o in b.get('add', []) if o.get('k') == 'bgm']
    last = []
    if pictures:
        b = pictures[-1]; o = [o for o in b['add'] if o.get('k') == 'bgm'][-1]
        later = next((x['t0'] for x in mine if x['t0'] > b['t0'] + 1e-6 and any(y.get('k') == 'bgm' for y in x.get('add', []))), Q.get('t1', t0))
        last = [round((b['t0'] - t0) * FPS), rel(o, t0), round((min(Q.get('t1', t0), later) - t0) * FPS)]      # bgmEnd()
    return [entry, [rel(b, t0) for b in mine if b['t0'] > t0 - 0.6 - 1.0 / FPS], last]

def nframes(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)

def enc(*a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *map(str, a)], check=True)

def film_chunk(page, cache, c, shoot=None, count=None, check=None):
    """Film one chunk into the cache safely (PILOT_LESSONS 70, 16 Dec 2026: two runs wrote the same chunk names and one chunk
    came out with zero frames, which a duration test passed). The film goes to a temp name unique to this process and chunk,
    its frames are counted and it is decoded from end to end, and only a clean chunk with exactly n frames is synced and renamed
    to its key; anything else is deleted and fails. shoot(page, out, a, z), count(file) and check(file) can be replaced in a test.
    -> the cache file."""
    shoot = shoot or (lambda pg, out, a, z: subprocess.run([render_python(), HERE / 'shoot.py', pg, out, '--range', str(a), str(z)], check=True))
    count = count or nframes
    check = check or media_safe.decode_problem
    final = pathlib.Path(cache) / f"{c['key']}.mp4"
    tmp = pathlib.Path(cache) / f"{c['key']}.{os.getpid()}.{c['i']}.part.mp4"
    try:
        shoot(page, tmp, c['a'], c['z'])
        have = count(tmp) if tmp.exists() else 0
        if have != c['n']: raise RuntimeError(f"chunk {c['i']}: filmed {have} frames, expected {c['n']}: not cached (film it again)")
        why = check(tmp)
        if why: raise RuntimeError(f"chunk {c['i']}: {why}: not cached (film it again)")
        media_safe.commit(tmp, final); media_safe.stamp(final)
    finally:
        if tmp.exists(): tmp.unlink()
    return final

def usable(f, n):
    """May a cached chunk be reused? A file with no stamp (seeded, from the cloud, or from before 21 Dec 2026) or one that changed since its
    check is decoded once. A chunk that is damaged or more than 2 frames off (a timing shift is 1) is deleted, so it is filmed again."""
    f = pathlib.Path(f)
    if not f.exists(): return False
    have = None
    if media_safe.stamped(f): have = nframes(f)
    why = None if have is not None else media_safe.decode_problem(f)
    if have is None: have = nframes(f)
    if not why and abs(have - n) > 2: why = f'{have} frames, the paragraph has {n}'
    if why:
        print(f'cached chunk {f.name}: {why}: deleted, filming it again', flush=True); f.unlink(); media_safe.stamp_path(f).unlink(missing_ok=True); return False
    media_safe.stamp(f); return True

def fit(src, n, dst):
    """Make a cached chunk exactly n frames (a shift of the timings can change a paragraph's length by a frame)."""
    have = nframes(src)
    if have == 0:           # a broken cache file (16 Dec 2026): never pad nothing into a paragraph; delete it so the next run films it
        pathlib.Path(src).unlink(missing_ok=True)
        raise RuntimeError(f'{src}: a cached chunk with 0 frames (deleted): run the render again to film it')
    if have == n: return src
    return media_safe.make(dst, ['-i', src, '-vf', f'tpad=stop_mode=clone:stop={max(0, n - have)},trim=end_frame={n}', '-c:v', 'libx264', '-threads', '8', '-preset', 'veryfast',
                                 '-crf', '18', '-pix_fmt', 'yuv420p', '-r', FPS], [src], frames=n)

def render_python():
    """The python that films, or exit with a clear message (fingerprint.require_render_env): ~/.venvs/render with the playwright pinned in render_env.json. Never a quiet fallback.
    Measured 21 Dec 2026: chunks of 1.63 and 1.66.1 differ by about 31 dB PSNR; with the same pin 40.6 dB."""
    return fingerprint.require_render_env()

def film_workers(avail_mb=None, peak_mb=None):
    """How many chunks to film at once (PILOT_LESSONS 206): env YS_FILM_WORKERS, else min(2, MemAvailable // the measured peak of one film process), at least 1.
    The peak is the last pipeline/qa/mem_check.py measurement (sessions/ledger/mem_check.json), else 2000 MB (the R20i mark)."""
    if os.environ.get('YS_FILM_WORKERS'): return max(1, int(os.environ['YS_FILM_WORKERS']))
    try:
        if avail_mb is None: avail_mb = next(int(l.split()[1]) // 1024 for l in open('/proc/meminfo') if l.startswith('MemAvailable:'))
    except (OSError, StopIteration): return 1
    if peak_mb is None:
        try: peak_mb = int(json.loads((HERE.parents[2] / 'sessions/ledger/mem_check.json').read_text())['peak_tree_rss_mb'])
        except (OSError, ValueError, KeyError): peak_mb = 2000
    return max(1, min(2, int(avail_mb // max(peak_mb * 1.25, 1))))

def render(video, work):
    video, work = pathlib.Path(video), pathlib.Path(work)
    cache = work / 'chunks'; cache.mkdir(exist_ok=True)
    media_safe.sweep(cache); media_safe.sweep(work)
    plan = chunk_plan(work / 'page.html')
    todo = [c for c in plan if not usable(cache / f"{c['key']}.mp4", c['n'])]
    print(f"chunks: {len(plan)} paragraphs, {len(plan) - len(todo)} reused, {len(todo)} to film", flush=True)
    if todo and os.environ.get('YS_NO_LOCAL_FILM'): sys.exit(f"chunks: {len(todo)} chunk(s) are still missing after the cloud step and YS_NO_LOCAL_FILM is set (--path cloud): not filming them locally; fix the cause and run the same render again; paragraphs {[c['i'] for c in todo][:12]}")
    def film(c):
        film_chunk(work / 'page.html', cache, c)
        return c['i']
    sys.path.insert(0, str(HERE.parents[2] / 'scripts')); import progress      # PROGRESS.json after every chunk (PILOT_LESSONS 212)
    if todo: import heavylock; heavylock.acquire('chunks film')      # Q12: the parallel shoots below are its children and pass
    n_done = 0; progress.write(work, 'film', 0 if todo else 1, len(todo) + 1, f'{len(plan) - len(todo)} of {len(plan)} paragraphs already cached' + ('' if todo else '; nothing to film, joining'))      # +1: the join is the last part, so a finished film never reads FINISHED while the join runs (review 12)
    with cf.ThreadPoolExecutor(film_workers()) as ex:
        for i in ex.map(film, todo): n_done += 1; print('filmed paragraph', i, flush=True); progress.write(work, 'film', n_done, len(todo) + 1, f'paragraph {i} filmed')
    return join(work, plan, [c['i'] for c in todo])

def join(work, plan, filmed=()):
    """The cached chunks, each fitted to its frame count, as WORK/body_v.mp4. Also run by the cloud tail job (pipeline/render/cloud_tail.py), with the plan the launcher computed."""
    work = pathlib.Path(work); cache = work / 'chunks'; files = []
    for c in plan:
        f = fit(cache / f"{c['key']}.mp4", c['n'], work / f"fit_{c['i']:03d}.mp4")
        files.append(f)
    (work / 'chunks.txt').write_text(''.join(f"file '{f}'\n" for f in files))
    media_safe.make(work / 'body_v.mp4', ['-f', 'concat', '-safe', '0', '-i', work / 'chunks.txt', '-c', 'copy'], files, frames=sum(c['n'] for c in plan))
    json.dump(dict(plan=plan, filmed=list(filmed)), open(work / 'chunks.json', 'w'), indent=0)
    return work / 'body_v.mp4'

def seed(video, old_work, old_body, cache):
    cache = pathlib.Path(cache); cache.mkdir(parents=True, exist_ok=True)
    plan = chunk_plan(pathlib.Path(old_work) / 'page.html')
    for c in plan:
        out = cache / f"{c['key']}.mp4"
        if out.exists(): continue
        # seek half a frame early: at exactly a/FPS the stored time stamp can round just below it and the cut starts a
        # frame late (seen 13 Dec 2026: every seeded chunk one frame behind a fresh render)
        enc('-ss', f"{(c['a'] - 0.5) / FPS:.4f}", '-i', old_body, '-frames:v', c['n'], '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', FPS, out)
        print('seeded paragraph', c['i'], nframes(out), '/', c['n'], flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['render']: print(render(a[1], a[2]))
    elif a[:1] == ['seed']: seed(*a[1:5])
    elif a[:1] == ['plan']:
        plan = chunk_plan(pathlib.Path(a[2]) / 'page.html')
        todo = [c['i'] for c in plan if not (pathlib.Path(a[2]) / 'chunks' / f"{c['key']}.mp4").exists()]
        print(f'{len(todo)} of {len(plan)} paragraphs to film:', todo)
    else: print(__doc__)
