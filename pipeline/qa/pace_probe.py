#!/usr/bin/env python3
"""Probe film and finished-render pace helpers (PILOT_LESSONS 163, 21 Dec 2026: SpaceX v4's pack said "longest 5.0 s" from a probe the page had since outgrown, and the finished film
had five still stretches of 6-7 s; the probe was deleted so the difference could not be diffed).

  python3 pipeline/qa/pace_probe.py finished VIDEO.mp4 [--video-dir content/<folder>] [--hook-s S]   pace_check on the BODY of a finished render (exit 1 on FAIL)

keep_probe(work, out)   copy work/probe_5fps.mp4 to out/ with the page's sha, so a later difference can be diffed (a few MB)
fresh_probe(work)       True when work/probe_5fps.mp4 was filmed from the CURRENT work/page.html; otherwise film it again (shoot.py --probe 6) and return False
finished_pace(video, hook_s, end)   -> (fail, text) pace_check on a finished render, body only (from the hook's end to the narration's end)"""
import hashlib, json, os, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
SHOOT = ROOT / 'pipeline/render/engine/shoot.py'
# Holds PILOT_LESSONS 163 (channel/PILOT_LESSONS.md row 163, 21 Dec 2026): this file is that lesson's check.

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]

def film_probe(page, probe, workers=1):
    """the 5 fps probe of the whole page; with workers > 1, that many stretches are filmed at once and joined (the same frames: every stretch starts on a multiple of 6)"""
    page, probe = pathlib.Path(page), pathlib.Path(probe)
    m = re.search(r'window\.TOTAL=([\d.]+)', page.read_text()) if workers > 1 else None
    if not m: subprocess.run([sys.executable, SHOOT, page, probe, '--probe', '6'], check=True, capture_output=True); return
    sys.path.insert(0, str(SHOOT.parent)); import heavylock; heavylock.acquire('pace probe')      # held here, so the film processes pass it
    n = int(float(m.group(1)) * 30); cuts = [n * i // workers // 6 * 6 for i in range(workers)] + [n]
    parts = [(probe.with_name(f'{probe.stem}_part{i}.mp4'), a, z) for i, (a, z) in enumerate(zip(cuts, cuts[1:])) if z > a]
    procs = [subprocess.Popen([sys.executable, SHOOT, page, f, '--probe', '6', '--range', str(a), str(z)], stdout=subprocess.DEVNULL) for f, a, z in parts]
    codes = [p.wait() for p in procs]
    if any(codes): raise subprocess.CalledProcessError(next(c for c in codes if c), 'shoot.py --probe (one of the film processes)')
    listing = probe.with_name(probe.stem + '_parts.txt'); listing.write_text(''.join(f"file '{f.resolve()}'\n" for f, _, _ in parts))
    tmp = probe.with_name(probe.stem + '.tmp.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c', 'copy', str(tmp)], check=True)
    os.replace(tmp, probe)
    for f, _, _ in parts: f.unlink()
    listing.unlink()


def fresh_probe(work):
    """The probe must match the page it is read for: a page changed after the last filming (a split-card resize, a moved stamp) re-films it."""
    work = pathlib.Path(work); page, probe, stamp = work / 'page.html', work / 'probe_5fps.mp4', work / 'probe_5fps.page_sha'
    if not page.exists(): return probe.exists()
    if probe.exists() and stamp.exists() and stamp.read_text().strip() == sha(page): return True
    film_probe(page, probe, int(os.environ.get('YS_FILM_WORKERS') or 1))
    stamp.write_text(sha(page) + '\n'); return False

def keep_probe(work, out):
    work, out = pathlib.Path(work), pathlib.Path(out)
    if not (work / 'probe_5fps.mp4').exists(): return None
    import shutil
    shutil.copy(work / 'probe_5fps.mp4', out / 'probe_5fps.mp4')
    if (work / 'probe_5fps.page_sha').exists(): shutil.copy(work / 'probe_5fps.page_sha', out / 'probe_5fps.page_sha')
    return out / 'probe_5fps.mp4'

class NotJudged(RuntimeError): """a scene video PACE cannot judge here: the reason is the message"""


def scene_inputs(video_dir, work=None):
    """-> (files of the video folder, files of WORK) that the scene video's limits are read from, so a job can be given exactly these; ([], []) for any other video.
    Raises NotJudged when the video is a scene video and they are not all there: it is never judged without them."""
    sys.path.insert(0, str(HERE)); import scene_plan, scene_limits
    v = pathlib.Path(video_dir)
    try: named = scene_plan.has(v) and scene_plan.builder(v)
    except (OSError, SyntaxError, ValueError): return [], []      # a spec that does not parse builds no scene film: the old rules
    if not named: return [], []
    if not (v / named).is_file(): raise NotJudged(f'visuals/spec.py names the builder {named}, and it is not there')
    if not scene_plan.filmed(v): return [], []
    try: how = scene_limits.measure(v, work)[1]
    except Exception as e: raise NotJudged(f'the scene plan or the built page could not be read ({type(e).__name__}: {str(e)[:80]})')
    if how != 'built': raise NotJudged('the built page does not hold every picture of visuals/SCENES.yaml (needs page.html, meta.json, hook.html and hook_meta.json of this film)')
    beside = pathlib.PurePosixPath(named).parent / 'graphics.yaml'
    files = [scene_plan.FILE, 'visuals/spec.py', named] + ([str(beside)] if (v / beside).is_file() else []) + (['visuals/scene.yaml'] if (v / 'visuals/scene.yaml').is_file() else [])
    built = [n for n in ('page.html', 'meta.json', 'hook.html', 'hook_meta.json') if work and (pathlib.Path(work) / n).is_file()]
    return files, built


def excused(video_dir, work=None, start=None):
    """-> pace_check's arguments for a scene video, on the measured file's clock: --excuse (graphics that keep building), --pictures (normal scene pictures
    within their 6 s) and --planned (where the plan changes picture). start: the second of the video where that clock starts (default: the body page's
    own start). Not a scene video -> []. A scene video whose plan or built page cannot be read raises NotJudged."""
    scene_inputs(video_dir, work)
    sys.path.insert(0, str(HERE)); import scene_plan, scene_limits
    graphics, pictures, changes = scene_limits.pace_spans(video_dir, work)
    if not (graphics or pictures or changes): return []
    if start is None: start = next(float(m['T0']) for f, _, m in scene_plan.built_pages(video_dir, work) if f.name == 'page.html')
    spans = lambda x: ','.join(f'{max(0.0, a - start):.2f}-{b - start:.2f}' for a, b in x if b > start)
    out = []
    if spans(graphics): out += ['--excuse', spans(graphics)]
    if spans(pictures): out += ['--pictures', spans(pictures)]
    moved = ','.join(f'{t - start:.2f}' for t in changes if t > start)
    if moved: out += ['--planned', moved]
    return out

def finished_pace(video, hook_s=0.0, end=None, video_dir=None, work=None):
    """pace_check on a finished render, body only. end = narration end in body time (the engine's end card after it holds by design)."""
    cmd = [sys.executable, HERE / 'pace_check.py', video, '--start', f'{hook_s:.2f}'] + (['--dur', f'{end:.2f}'] if end else [])
    try:
        if video_dir: cmd += excused(video_dir, work, hook_s)
    except NotJudged as e: return None, f'PACE: NOT RUN: {e}'
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 3: return None, r.stderr.strip()      # not started (heavy lock or disk floor): neither pass nor fail
    return r.returncode != 0, r.stdout.strip()

def margin_note(text, limit=5.0, margin=0.5):
    import re
    m = re.search(r'longest stretch without a change: ([\d.]+) s', text)
    if m and limit - float(m.group(1)) < margin and float(m.group(1)) <= limit: return f'MARGIN: longest stretch {m.group(1)} s is within {margin} s of the {limit:g} s limit: a small shift of a crossfade can flip it'
    return ''

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != 'finished': sys.exit(__doc__)
    vd = pathlib.Path(a[a.index('--video-dir') + 1]) if '--video-dir' in a else None
    hook_s = float(a[a.index('--hook-s') + 1]) if '--hook-s' in a else (sum(json.load(open(vd / 'voice/hook_durs.json'))['durs']) if vd else 0.0)
    end = None
    if vd and (vd / 'voice/sentences.json').exists():
        rows = json.loads((vd / 'voice/sentences.json').read_text()); end = max(float(r['t0']) + float(r['dur']) for r in rows) + 0.3
    fail, text = finished_pace(a[1], hook_s, end, vd)
    if fail is None: print(f'PACE FINISHED RENDER: not run. {text}'); sys.exit(3)
    print(text); print('PACE FINISHED RENDER: ' + ('FAIL (a still stretch the pictures pack missed: fix visuals/, film only that paragraph with shoot.py --probe 6 --range, then render)' if fail else 'PASS'))
    sys.exit(1 if fail else 0)
