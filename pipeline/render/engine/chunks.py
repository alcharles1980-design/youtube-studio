"""Partial re-render: film the body one paragraph at a time and reuse every paragraph whose picture has not changed.
A paragraph's frames depend only on its own entry and beats (times taken relative to its start), the paragraph before it
(the 0.3 s cross-fade), the backgrounds and faces they use, and the page template. Those make the chunk's key; a chunk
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
KEY_VERSION = 'key-v2-prevbeats'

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

def file_hash(p, memo={}):
    p = pathlib.Path(p)
    if p not in memo: memo[p] = hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else 'missing'
    return memo[p]

def chunk_plan(page, bgdir):
    beats, paras, total, th = page_data(page)
    out = []
    for i, P in enumerate(paras):
        t0, t1 = P['t0'], (paras[i + 1]['t0'] if i + 1 < len(paras) else total)
        prev = {k: v for k, v in paras[i - 1].items() if k not in ('t0', 't1')} if i else None
        mine = rel(dict(P, t1=t1), t0)
        bs = [rel(b, t0) for b in beats if b.get('para') == i]
        imgs = sorted({x['bg'] for x in [P] + ([paras[i - 1]] if i else []) if x.get('bg')})
        # the cross-fade draws the previous paragraph too (page_tmpl.html render()): at a chapter start its whole scene (overlays,
        # rain, drip: those read its beats and its start), elsewhere its background, whose 0.6 s beat pulse reads its last beats.
        # KEY_VERSION: a cache made under an older formula is never reused (19 Dec 2026).
        pb = []
        if i:
            pt0 = paras[i - 1]['t0']
            pbeats = [b for b in beats if b.get('para') == i - 1]
            if P.get('chapter'): pb = [round((pt0 - t0) * FPS), [rel(b, t0) for b in pbeats]]
            else: pb = [[rel(b, t0) for b in pbeats if b['t0'] > t0 - 0.6 - 1.0 / FPS]]
        key = hashlib.sha256(json.dumps([KEY_VERSION + ('+draft720' if os.environ.get('YS_DRAFT') else ''), th, mine, prev, pb, bs, [(b, file_hash(f'{bgdir}/{b}.jpg')) for b in imgs]], sort_keys=True).encode()).hexdigest()[:20]
        # frame f shows time f/FPS: a paragraph owns the frames from the first at or after its start
        a = math.ceil(t0 * FPS - 1e-6)
        z = math.ceil(t1 * FPS - 1e-6) if i + 1 < len(paras) else int(total * FPS)
        out.append(dict(i=i, key=key, a=a, z=z, n=z - a))
    return out

def nframes(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)

def enc(*a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *map(str, a)], check=True)

def film_chunk(page, cache, c, shoot=None, count=None):
    """Film one chunk into the cache safely (PILOT_LESSONS 70, 16 Dec 2026: two runs wrote the same chunk names and one chunk
    came out with zero frames, which a duration test passed). The film goes to a temp name unique to this process and chunk,
    its frames are counted, and only a chunk with exactly n frames is renamed to its key; anything else is deleted and fails.
    shoot(page, out, a, z) and count(file) can be replaced in a test. -> the cache file."""
    shoot = shoot or (lambda pg, out, a, z: subprocess.run([sys.executable, HERE / 'shoot.py', pg, out, '--range', str(a), str(z)], check=True))
    count = count or nframes
    final = pathlib.Path(cache) / f"{c['key']}.mp4"
    tmp = pathlib.Path(cache) / f"{c['key']}.{os.getpid()}.{c['i']}.part.mp4"
    try:
        shoot(page, tmp, c['a'], c['z'])
        have = count(tmp) if tmp.exists() else 0
        if have != c['n']: raise RuntimeError(f"chunk {c['i']}: filmed {have} frames, expected {c['n']}: not cached (film it again)")
        os.replace(tmp, final)
    finally:
        if tmp.exists(): tmp.unlink()
    return final

def fit(src, n, dst):
    """Make a cached chunk exactly n frames (a shift of the timings can change a paragraph's length by a frame)."""
    have = nframes(src)
    if have == 0:           # a broken cache file (16 Dec 2026): never pad nothing into a paragraph; delete it so the next run films it
        pathlib.Path(src).unlink(missing_ok=True)
        raise RuntimeError(f'{src}: a cached chunk with 0 frames (deleted): run the render again to film it')
    if have == n: return src
    enc('-i', src, '-vf', f'tpad=stop_mode=clone:stop={max(0, n - have)},trim=end_frame={n}', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '18', '-pix_fmt', 'yuv420p', '-r', FPS, dst)
    return dst

def render(video, work):
    video, work = pathlib.Path(video), pathlib.Path(work)
    cache = work / 'chunks'; cache.mkdir(exist_ok=True)
    plan = chunk_plan(work / 'page.html', video / 'visuals/backgrounds')
    todo = [c for c in plan if not (cache / f"{c['key']}.mp4").exists()]
    print(f"chunks: {len(plan)} paragraphs, {len(plan) - len(todo)} reused, {len(todo)} to film", flush=True)
    def film(c):
        film_chunk(work / 'page.html', cache, c)
        return c['i']
    with cf.ThreadPoolExecutor(2) as ex:
        for i in ex.map(film, todo): print('filmed paragraph', i, flush=True)
    files = []
    for c in plan:
        f = fit(cache / f"{c['key']}.mp4", c['n'], work / f"fit_{c['i']:03d}.mp4")
        files.append(f)
    (work / 'chunks.txt').write_text(''.join(f"file '{f}'\n" for f in files))
    enc('-f', 'concat', '-safe', '0', '-i', work / 'chunks.txt', '-c', 'copy', work / 'body_v.mp4')
    json.dump(dict(plan=plan, filmed=[c['i'] for c in todo]), open(work / 'chunks.json', 'w'), indent=0)
    return work / 'body_v.mp4'

def seed(video, old_work, old_body, cache):
    cache = pathlib.Path(cache); cache.mkdir(parents=True, exist_ok=True)
    plan = chunk_plan(pathlib.Path(old_work) / 'page.html', pathlib.Path(video) / 'visuals/backgrounds')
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
        plan = chunk_plan(pathlib.Path(a[2]) / 'page.html', pathlib.Path(a[1]) / 'visuals/backgrounds')
        todo = [c['i'] for c in plan if not (pathlib.Path(a[2]) / 'chunks' / f"{c['key']}.mp4").exists()]
        print(f'{len(todo)} of {len(plan)} paragraphs to film:', todo)
    else: print(__doc__)
