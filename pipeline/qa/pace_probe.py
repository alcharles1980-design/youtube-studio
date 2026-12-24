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

def finished_pace(video, hook_s=0.0, end=None):
    """pace_check on a finished render, body only. end = narration end in body time (the engine's end card after it holds by design)."""
    cmd = [sys.executable, HERE / 'pace_check.py', video, '--start', f'{hook_s:.2f}'] + (['--dur', f'{end:.2f}'] if end else [])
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
    fail, text = finished_pace(a[1], hook_s, end)
    if fail is None: print(f'PACE FINISHED RENDER: not run (heavy lock or disk floor). {text}'); sys.exit(3)
    print(text); print('PACE FINISHED RENDER: ' + ('FAIL (a still stretch the pictures pack missed: fix visuals/, film only that paragraph with shoot.py --probe 6 --range, then render)' if fail else 'PASS'))
    sys.exit(1 if fail else 0)
