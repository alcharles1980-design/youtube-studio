#!/usr/bin/env python3
"""Measure the pace of a RENDERED video (rule R1): visible picture changes a minute, the longest stretch without one,
and how much moves on screen. Counts what a viewer sees, not what the plan says (added 14 Dec 2026, after Albert on
video 2's opening: "too less, too slow, not interesting, not captivating"; the plan counted ~30 beats where the video
showed 3 visible changes in 25 s).

  python3 pipeline/qa/pace_check.py VIDEO [--start S] [--dur D] [--opening] [--all-changes]

STRICTER COUNT (PILOT_LESSONS 110, R17; 20 Dec 2026, Albert 04:27 ET "use a stricter pace count"): a change counts only when at least MIN_MOVE (25%, pace_targets.json
min_move_share) of the frame's pixels move between the frame 2 before it and the frame 3 after it. SpaceX v2 reached 39 a minute by revealing small cards one at a time
on an empty page; a card added to an otherwise unchanged frame now counts for nothing and does not reset the still timer. --all-changes gives the old count.

A "change" is a frame whose scene score (ffmpeg) exceeds 0.08: a cut, a new background, or a large card or chart landing.
Targets (R1): opening (first 45 s or the whole opening test) >= 25 changes a minute and no gap over 4 s; body >= 15 a
minute and no gap over 8 s. Benchmark (pilot v6, first 30 s): 30 a minute, longest gap 6.2 s. Exit 1 on a miss.

SCENES (P27, 14 Dec 2026): `--scenes` prints every FULL scene change (score >= CUT_SCORE 0.30: calibrated on the NVIDIA opening v3 / v4, where the
real cuts score 0.33-0.64 and zoom punches / cards landing score 0.03-0.26) with each scene's start, end and length, so a reviewer can read how long
a picture holds. pipeline/qa/opening_check.py uses the same function to test the hook page's NUMBER_HOLDS (a picture that carries a number or a
comparison must hold 2.5 s).

Ceiling (P27, Albert on opening v3, 14 Dec 2026: "at 7 to 11 seconds the animation is too fast it doesnt let the view process it"):
a FAST RUN is a stretch where each visible change follows the last within --min-hold seconds (default 0.8) and the whole
stretch lasts --fast-span seconds or more (default 3). Printed as WARN with its start and length; it does not change the
exit code unless --fast-fail is given. Pace has a floor (25 a minute) and a ceiling.
"""
import argparse, json, pathlib, re, subprocess, sys
TARGETS = json.load(open(pathlib.Path(__file__).resolve().parent / 'pace_targets.json'))   # the one file with the pass/fail numbers (N12)

# Same page, same answer at any size or frame rate (19 Dec 2026, SpaceX: the 1080p/30 fps file read 6.2 a minute, its 320 px/5 fps probe 14.6).
# Cause: ffmpeg's scene score compares each frame with the one before, so at 30 fps a card or bar growing over a second moves ~3% a frame and never
# crosses the threshold, while at 5 fps the same build moves ~15% a frame and does. Every measure here therefore first resamples to SAMPLE_FPS and
# SAMPLE_W, the rate and size of the pictures pack's probe, which the thresholds were set on; any input then gives the same number.
SAMPLE_FPS = 5
SAMPLE_W = 320

MIN_MOVE = TARGETS.get('min_move_share', 0.25)
MOVE_PX = 30          # grey levels (largest channel difference) that make a pixel "moved"

def move_shares(path, start, dur, times):
    """-> [share of pixels that differ between frame i-2 and frame i+3] for each time (s, relative to `start`), at SAMPLE_FPS and 160 px."""
    import numpy as np
    W, H = 160, 90
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', str(path), '-vf', f'fps={SAMPLE_FPS},scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    r = subprocess.run(cmd, capture_output=True, timeout=1800)
    if r.returncode != 0: sys.exit(f'PACE: ffmpeg could not read {path} (exit {r.returncode}): {r.stderr.decode()[-200:]}')
    fr = np.frombuffer(r.stdout, np.uint8); n = fr.size // (W * H * 3); fr = fr[:n * W * H * 3].reshape(n, H, W, 3)
    out = []
    for t in times:
        i = int(round(t * SAMPLE_FPS)); a, b = fr[max(0, min(n - 1, i - 2))].astype(np.int16), fr[max(0, min(n - 1, i + 3))].astype(np.int16)
        out.append(float((np.abs(a - b).max(axis=2) > MOVE_PX).mean()))
    return out

def scene_times(path, start, dur, th=TARGETS['scene_threshold'], min_move=None):
    """Times (s from start) of visible changes: ffmpeg scene score over `th`, kept only if at least `min_move` (default MIN_MOVE; 0 = the old count) of the pixels move."""
    t = _scene_times(path, start, dur, th); mm = MIN_MOVE if min_move is None else min_move
    if not t or mm <= 0: return t
    return [x for x, sh in zip(t, move_shares(path, start, dur, t)) if sh >= mm]

def _scene_times(path, start, dur, th=TARGETS['scene_threshold']):
    cmd = ['ffmpeg', '-hide_banner', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + [
        '-i', path, '-vf', f"fps={SAMPLE_FPS},scale={SAMPLE_W}:-2,select='gt(scene,{th})',showinfo", '-f', 'null', '-']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900); err = r.stderr
    if r.returncode != 0: sys.exit(f'PACE: ffmpeg could not read {path} (exit {r.returncode}): {err.strip()[-200:]}')
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', err)]

CUT_SCORE = 0.30     # a full scene change (new picture): real cuts in the NVIDIA openings score 0.33-0.64; punches and card landings stay under 0.27
CLUSTER = 0.20       # frames of one cut that follow each other (the after-shock of a cut scores 0.15-0.26) count as one change

def scene_events(path, start=0.0, dur=None, th=CUT_SCORE):
    """-> [(time, score)] of full scene changes: ffmpeg's scene score per frame, frames within CLUSTER s of each other merged into one change (time of the first, score of the strongest)."""
    cmd = ['ffmpeg', '-hide_banner', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + [
        '-i', str(path), '-vf', f"fps={SAMPLE_FPS},scale={SAMPLE_W}:-2,select='gt(scene,0.02)',metadata=print:file=-", '-f', 'null', '-']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0: sys.exit(f'PACE: ffmpeg could not read {path} (exit {r.returncode}): {r.stderr.strip()[-200:]}')
    ev = [(float(a), float(b)) for a, b in re.findall(r'pts_time:([\d.]+)\s*\n?\s*lavfi\.scene_score=([\d.]+)', r.stdout)]
    out = []
    for t, sc in ev:
        if sc < th: continue
        if out and t - out[-1][0] <= CLUSTER: out[-1] = (out[-1][0], max(out[-1][1], sc))
        else: out.append((t, sc))
    return [(round(start + t, 3), round(sc, 3)) for t, sc in out]

def scenes(path, start=0.0, dur=None):
    """-> [(start, end, length)] between the full scene changes (the video's own first and last frame close the first and last scene)."""
    total = length(path); end = start + (dur or total - start)
    edges = [start] + [t for t, _ in scene_events(path, start, dur) if start < t < end] + [end]
    return [(round(a, 2), round(b, 2), round(b - a, 2)) for a, b in zip(edges, edges[1:])]

def fast_runs(t, hold=0.8, span=3.0):
    """-> [(start, length, changes)] stretches where every change follows the previous one within `hold` s and the stretch lasts `span` s or more."""
    runs, i = [], 0
    while i < len(t) - 1:
        j = i
        while j + 1 < len(t) and t[j + 1] - t[j] <= hold: j += 1
        if j > i and t[j] - t[i] >= span: runs.append((t[i], t[j] - t[i], j - i + 1))
        i = j + 1
    return runs

EXCUSE_TOL = 0.6      # s: a cross-fade into or out of a graphic is seen up to this much outside it (ours, a judgement; the picture changes at 5 fps over 0.45 s)

def excused(gap_from, gap_s, spans, most):
    """True when this still stretch lies wholly inside one graphic that keeps building and is no longer than `most` (a scene video: the limit put
    to Albert and accepted, 28 Dec 2026)."""
    return gap_s <= most + 1e-6 and any(a - EXCUSE_TOL <= gap_from and gap_from + gap_s <= b + EXCUSE_TOL for a, b in spans)

def planned_changes(path, start, dur, times, seen):
    """-> the changes to add: a picture change of the plan that the scene score missed (a cross-fade) and at which the frames before (0.4 s) and after
    (0.6 s) really differ, by the same measure every change must pass: MIN_MOVE of the pixels moved by more than MOVE_PX grey levels."""
    times = [t for t in times if 0 < t < dur and not any(abs(t - x) <= EXCUSE_TOL for x in seen)]
    return [t for t, share in zip(times, move_shares(path, start, dur, times)) if share >= MIN_MOVE] if times else []

def length(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.strip(): sys.exit(f'PACE: ffprobe could not read {path}: {r.stderr.strip()[:150]}')
    return float(r.stdout.strip())

def summarise(text, code):
    """-> dict(fail, head, slow) from pace_check's printed output (used by pictures_pack.py for map.md's header). Exit 3 = not run: fail is None, nothing was measured."""
    if code == 3: return dict(fail=None, head='not run', slow='the heavy lock or the disk floor refused it')
    m = re.search(r'([\d.]+) a minute', text); lg = re.search(r'longest stretch without a change: ([\d.]+) s', text)
    slow = re.findall(r'SLOW: ([\d.]+) s from ([\d.]+) s', text)
    top = ', '.join(f'{g} s from {t} s' for g, t in sorted(slow, key=lambda x: -float(x[0]))[:5])
    return dict(fail=code != 0, head=f"{m.group(1) if m else '?'} changes a minute, longest still stretch {lg.group(1) if lg else '?'} s",
                slow=f"{len(slow)} stretches over {TARGETS['body']['max_gap_s']:g} s" + (f"; worst: {top}" if top else ''))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--start', type=float, default=0); ap.add_argument('--dur', type=float)
    ap.add_argument('--opening', action='store_true', help='use the opening targets (25 a minute, gaps <= 4 s)')
    ap.add_argument('--min-hold', type=float, default=0.8, help='P27: changes closer together than this (s) count as too fast')
    ap.add_argument('--fast-span', type=float, default=3.0, help='P27: a too-fast stretch this long (s) or longer is flagged')
    ap.add_argument('--all-changes', action='store_true', help='PILOT_LESSONS 110: count every scene-score change, not only those where 25%% of the pixels move (the old count)')
    ap.add_argument('--scenes', action='store_true', help='print every full scene (start, end, length) and exit')
    ap.add_argument('--fast-fail', action='store_true', help='P27: a too-fast stretch fails the check (default: WARN only)')
    ap.add_argument('--excuse', default='', help='A-B,C-D: graphics that keep building (s from --start); a still stretch wholly inside one may last up to 12 s')
    ap.add_argument('--pictures', default='', help='A-B,C-D: normal scene pictures (s from --start); a still stretch wholly inside ONE may last as long as that picture may (6 s plus the cross-fade tolerance)')
    ap.add_argument('--planned', default='', help='T,T: where the scene plan changes picture (s from --start); counted when the frames really differ')
    a = ap.parse_args()
    if a.scenes:
        for i, (x0, x1, ln) in enumerate(scenes(a.video, a.start, a.dur), 1): print(f'scene {i:3d}: {x0:7.2f} - {x1:7.2f} s  ({ln:5.2f} s)')
        return
    dur = a.dur or (length(a.video) - a.start)
    t = scene_times(a.video, a.start, dur, min_move=0 if a.all_changes else None)
    added = planned_changes(a.video, a.start, dur, [float(x) for x in a.planned.split(',') if x], t)
    t = sorted(t + added)
    edges = [0] + t + [dur]
    gaps = [(edges[i], edges[i + 1] - edges[i]) for i in range(len(edges) - 1)]
    rate = len(t) / dur * 60
    t_ = TARGETS['opening' if a.opening else 'body']; need, gap_max = t_['min_changes_per_minute'], t_['max_gap_s']
    pairs = lambda x: [tuple(map(float, y.split('-'))) for y in x.split(',') if y]
    spans, held = pairs(a.excuse), pairs(a.pictures)
    scene = json.load(open(pathlib.Path(__file__).resolve().parents[2] / 'channel/imagery_targets.json'))['scene_video'] if spans or held else {}
    over = [(s, g) for s, g in gaps if g > gap_max]
    inside = [(s, g) for s, g in over if excused(s, g, spans, scene.get('graphic_max_s', 0))]
    # scene videos: the accepted limit of 6 s on a normal picture (the text put to Albert, 28 Dec 2026); EXCUSE_TOL is ours. Two pictures or more in one still stretch keep the normal limit.
    normal = [(s, g) for s, g in over if (s, g) not in inside and excused(s, g, held, scene.get('picture_max_s', 0) + EXCUSE_TOL)]
    kept = [x for x in gaps if x not in inside and x not in normal]
    long = [(round(a.start + s, 1), round(g, 1)) for s, g in kept if g > gap_max]
    print(f'{len(t)} visible changes in {dur:.1f} s = {rate:.1f} a minute (target {need}+; a change counts when {MIN_MOVE:.0%}+ of the pixels move)' if not a.all_changes else f'{len(t)} visible changes (ALL, no movement filter) in {dur:.1f} s = {rate:.1f} a minute (target {need}+)')
    print(f'longest stretch without a change: {max((g for _, g in kept), default=0):.1f} s (target <= {gap_max:g} s)')
    if inside: print(f'  allowed inside building graphics (up to {scene["graphic_max_s"]:g} s): {len(inside)} stretch(es), longest {max(g for _, g in inside):.1f} s, from ' + ', '.join(f'{a.start + s:.1f}' for s, _ in inside) + ' s')
    if normal: print(f'  allowed on one normal picture (up to {scene["picture_max_s"]:g} s): {len(normal)} stretch(es), longest {max(g for _, g in normal):.1f} s, from ' + ', '.join(f'{a.start + s:.1f}' for s, _ in normal) + ' s')
    if added: print(f'  {len(added)} picture change(s) of the scene plan counted that the scene score missed, at ' + ', '.join(f'{a.start + x:.1f}' for x in added) + ' s')
    for s, g in long: print(f'  SLOW: {g} s from {s} s')
    # one-minute windows for long videos
    if dur > 90:
        for m in range(int(dur // 60)):
            n = sum(1 for x in t if m * 60 <= x < (m + 1) * 60)
            flag = '' if n >= need else '  <- under target'
            print(f'  minute {m + 1}: {n}{flag}')
    fast = fast_runs(t, a.min_hold, a.fast_span)
    for s0, ln, n in fast: print(f'  WARN FAST (P27): {n} changes in {ln:.1f} s from {a.start + s0:.1f} s (a change every {ln / (n - 1):.2f} s): a number or comparison needs ~2.5 s to be read')
    ok = rate >= need and not long and not (fast and a.fast_fail)
    print('PACE: PASS' if ok else 'PACE: FAIL')
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv):      # help and usage measure nothing: no lock
        try: heavylock.acquire('pace_check')      # Q12: it decodes or encodes a whole video
        except SystemExit as e: print(f'PACE: not run. {e}', file=sys.stderr); sys.exit(3)      # 3 = not started: nothing was measured, so never read as FAIL
    main()
