"""Pre-film the body's chunk cache ON THIS MACHINE, only when a person asks for it (--path local; R20z).
NOT a normal step since 22 Dec 2026: the final render (render_video.py VIDEO WORK --chunks) films its missing chunks in the cloud
(Hugging Face, docs/PIPELINE.md), so nothing is filmed here ahead of it. Without --path local, `start` refuses and says so.
Nothing filmed here is a film for anyone: it only fills WORK/chunks/.
usage:
  python3 pipeline/render/engine/prefilm.py start content/<folder> WORK_DIR --path local   copy, hybrid timings, pages, then film in the background
  python3 pipeline/render/engine/prefilm.py status WORK_DIR                                chunks filmed so far; running or not
  python3 pipeline/render/engine/prefilm.py stop WORK_DIR                                  = render_video.py --stop WORK_DIR
Timings (hybrid): a sentence whose words are unchanged since the voice was recorded keeps its recorded length; a changed or new
sentence is estimated at its paragraph's recorded pace; a removed one gives its time back; the rows after a change shift (hook and
body each on their own clock). A chunk reads times relative to its own paragraph, so every unchanged paragraph is filmed exactly as
the final render will film it; only the changed paragraphs and the ones right after them film again at the end.
Needs the recorded body voice (voice/sentences.json from the voice round). The background filmer holds the work folder's render
lock (render_lock.py), so a final render on the same folder refuses until the pre-film ends or is stopped. It never writes in the
video folder: its copy is content/zz-<folder>-prefilm (git-ignored, never status.md), removed when the filming ends.
It fills WORK/chunks/ only (no joined body file: about 2.3 GB for a 14-minute body). Watch the disk: `df -h /`."""
import json, os, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import render_lock

COPY_FILES = ('script.md', 'claims.yaml', 'metadata.json')


def hybrid(lines, recorded, hook):
    """lines: voice/lines.json rows (what will be said); recorded: voice/sentences.json rows of the recording (with t0, dur, say);
    hook: the hook paragraph count. -> (rows for sentences.json, [((p, s), seconds, 'changed'|'new'|'removed')])."""
    by = {(r['p'], r['s']): r for r in recorded}
    want = {(r['p'], r['s']) for r in lines}
    same = {k for k in want if k in by and by[k].get('say') == next(r for r in lines if (r['p'], r['s']) == k).get('say')}
    def pace(p):
        ref = [by[k] for k in same if k[0] == p] or [by[k] for k in same]
        words = sum(len(r['say'].split()) for r in ref); secs = sum(r['dur'] for r in ref)
        return words / secs if secs > 0 and words else 2.6
    out, notes, shift = [], [], {'h': 0.0, 'b': 0.0}
    lk = {(r['p'], r['s']) for r in lines}
    gone = sorted(k for k in by if k not in lk)
    order = sorted(recorded, key=lambda r: (r['p'] >= hook, r['t0']))
    pos = {(r['p'], r['s']): i for i, r in enumerate(order)}
    for r in lines:
        k = (r['p'], r['s']); part = 'h' if r['p'] < hook else 'b'
        # time given back by removed recorded rows that came before this row on the same clock
        for g in [g for g in gone if g in by and ((g[0] < hook) == (part == 'h')) and k in pos and pos[g] < pos[k]]:
            shift[part] -= by[g]['dur']; gone.remove(g); notes.append((g, round(by[g]['dur'], 3), 'removed'))
        old = by.get(k)
        if k in same:
            out.append(dict(old, t0=round(old['t0'] + shift[part], 3))); continue
        dur = round(len(r['say'].split()) / pace(r['p']), 3)
        if old:
            out.append(dict(old, say=r['say'], text=r.get('text', r['say']), dur=dur, t0=round(old['t0'] + shift[part], 3)))
            shift[part] += dur - old['dur']; notes.append((k, dur, 'changed'))
        else:
            prev = next((x for x in reversed(out) if (x['p'] < hook) == (part == 'h')), None)
            t0 = round(prev['t0'] + prev['dur'], 3) if prev else 0.0
            out.append(dict(p=r['p'], s=r['s'], sec=r.get('sec', ''), vis=r.get('vis', ''), text=r.get('text', r['say']), say=r['say'], t0=t0, dur=dur))
            shift[part] += dur; notes.append((k, dur, 'new'))
    for g in gone: notes.append((g, round(by[g]['dur'], 3), 'removed'))
    return out, notes


def make_copy(video, copy):
    if copy.exists(): shutil.rmtree(copy)
    (copy / 'voice').mkdir(parents=True); (copy / 'visuals').mkdir()
    for f in COPY_FILES:
        if (video / f).exists(): shutil.copy(video / f, copy / f)
    for f in (video / 'voice').glob('*.json'): shutil.copy(f, copy / 'voice' / f.name)
    for f in (video / 'visuals').glob('*.py'): shutil.copy(f, copy / 'visuals' / f.name)
    (copy / 'visuals/backgrounds').symlink_to(video / 'visuals/backgrounds')
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import scene_plan; scene_plan.copy_film(video, copy)


def start(video, work):
    video, work = pathlib.Path(video).resolve(), pathlib.Path(work).resolve()
    rec = video / 'voice/sentences.json'
    recorded = json.loads(rec.read_text()) if rec.exists() else []
    lines = json.loads((video / 'voice/lines.json').read_text())
    from hookcount import hook_count
    H = hook_count(video, rows=lines)
    if not any('say' in r and r['p'] >= H for r in recorded):
        sys.exit('PREFILM: no recorded body timings in voice/sentences.json (rows with "say" after the hook): record the body voice first; '
                 'before that, the final render films everything anyway.')
    old = render_lock.read(work)
    if old and render_lock.alive(old.get('pid')):
        sys.exit(f'PREFILM: a render or pre-film is running on {work} (pid {old["pid"]}); wait, or: python3 {HERE}/prefilm.py stop {work}')
    copy = video.parent / f'zz-{video.name}-prefilm'
    make_copy(video, copy)
    rows, notes = hybrid(lines, recorded, H)
    (copy / 'voice/sentences.json').write_text(json.dumps(rows, indent=0))
    print(f'hybrid timings: {len(rows)} sentences; estimated or moved: {notes or "none"}', flush=True)
    work.mkdir(parents=True, exist_ok=True)
    (work / 'prefilm.json').write_text(json.dumps(dict(video=str(video), copy=str(copy), notes=[[list(k), d, w] for k, d, w in notes])))
    with open(work / 'prefilm_stills.log', 'w') as fh:
        r = subprocess.run([sys.executable, str(HERE / 'render_video.py'), str(copy), str(work), '--stills'], stdout=fh, stderr=subprocess.STDOUT)
    if r.returncode:
        shutil.rmtree(copy, ignore_errors=True)
        held = next((l for l in (work / 'prefilm_stills.log').read_text(errors='replace').splitlines() if 'HEAVY LOCK' in l), '')
        sys.exit(f'PREFILM: not started. {held}' if held else f'PREFILM: building the pages failed (exit {r.returncode}); read {work}/prefilm_stills.log')
    log = open(work / 'prefilm.log', 'w')
    p = subprocess.Popen([sys.executable, str(HERE / 'prefilm.py'), '_film', str(copy), str(work)], stdout=log, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    print(f'pre-film running in the background: pid {p.pid}, log {work}/prefilm.log', flush=True)
    print(f'  status: python3 {HERE.relative_to(ROOT)}/prefilm.py status {work}')
    print(f'  final render (after the reviews and retakes): python3 {HERE.relative_to(ROOT)}/render_video.py {video.relative_to(ROOT)} {work} --chunks')


def film(copy, work):
    """The background filmer: holds the render lock, fills WORK/chunks/, removes the copy."""
    copy, work = pathlib.Path(copy), pathlib.Path(work)
    render_lock.acquire(work, argv=sys.argv)
    try:
        import chunks, concurrent.futures as cf
        # film into the cache only: no body_v.mp4 (a 2.3 GB join nobody uses; the final render joins its own), 19 Dec 2026
        cache = work / 'chunks'; cache.mkdir(exist_ok=True)
        plan = chunks.chunk_plan(work / 'page.html')
        todo = [c for c in plan if not (cache / f"{c['key']}.mp4").exists()]
        print(f"chunks: {len(plan)} paragraphs, {len(plan) - len(todo)} reused, {len(todo)} to film", flush=True)
        def one(c):
            chunks.film_chunk(work / 'page.html', cache, c); return c['i']
        sys.path.insert(0, str(HERE.parents[2] / 'scripts')); import progress
        if todo: import heavylock; heavylock.acquire('prefilm')      # Q12: the parallel shoots below are its children and pass (as in chunks.py)
        n_done = 0; progress.write(work, 'prefilm', 0, max(len(todo), 1), 'started')
        with cf.ThreadPoolExecutor(chunks.film_workers()) as ex:
            for i in ex.map(one, todo): n_done += 1; print('filmed paragraph', i, flush=True); progress.write(work, 'prefilm', n_done, len(todo), f'paragraph {i} filmed')
        print('PREFILM DONE', flush=True)
    finally:
        shutil.rmtree(copy, ignore_errors=True)
        render_lock.release(work)


def status(work):
    work = pathlib.Path(work).resolve(); import chunks
    if not (work / 'prefilm.json').exists():
        sys.exit(f'PREFILM: no {work}/prefilm.json: this work folder was not started by prefilm.py start (its keys need the video folder)')
    meta = json.loads((work / 'prefilm.json').read_text())
    lock = render_lock.read(work); running = bool(lock and render_lock.alive(lock.get('pid')))
    bg = pathlib.Path(meta.get('video', '')) / 'visuals/backgrounds'
    plan = chunks.chunk_plan(work / 'page.html') if (work / 'page.html').exists() else []
    have = sum((work / 'chunks' / f"{c['key']}.mp4").exists() for c in plan)
    print(f"pre-film {'RUNNING (pid ' + str(lock['pid']) + ')' if running else 'not running'}: {have} of {len(plan)} paragraphs filmed in {work / 'chunks'}")
    return have, len(plan), running


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['start'] and len(a) == 5 and a[3:] == ['--path', 'local']: start(a[1], a[2])
    elif a[:1] == ['start'] and len(a) == 3:
        sys.exit(f'PREFILM: nothing was filmed. The body is filmed in the cloud by the final render: python3 pipeline/render/engine/render_video.py {a[1]} {a[2]} --chunks   '
                 '(Pre-filming here is only for a person who asks for it: add --path local.)')
    elif a[:1] == ['status'] and len(a) == 2: status(a[1])
    elif a[:1] == ['stop'] and len(a) == 2:
        w = pathlib.Path(a[1]).resolve(); render_lock.stop(w)
        # a stopped filmer never reaches its `finally`: remove its check copy here (19 Dec 2026)
        try: cp = json.loads((w / 'prefilm.json').read_text()).get('copy', '')
        except (OSError, ValueError): cp = ''
        if cp and pathlib.Path(cp).name.startswith('zz-') and pathlib.Path(cp).exists(): shutil.rmtree(cp, ignore_errors=True); print('removed the check copy', cp)
    elif a[:1] == ['_film'] and len(a) == 3: film(a[1], a[2])
    else: print(__doc__); sys.exit(2)
