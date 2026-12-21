#!/usr/bin/env python3
"""MOTION: R18c, nothing static (Albert, 20 Dec 2026). Numbers: channel/imagery_targets.json "motion".

  python3 pipeline/qa/motion_check.py content/<folder> [--probe PROBE.mp4] [--quiet]

Two passes:
  1. PLAN: every background has motion: parallax, a camera move or moving elements (a step's 'motion' in the imagery plan; derived from the spec's camera tuple and steps).
     FAIL a paragraph whose background is static. A chart or figure card held for the numbers (static_ok; background ch_ / cv_) stays legal under the number-hold rule.
  2. PIXELS (when a probe film is given, e.g. a pictures pack's probe_5fps.mp4, or frames in a test): a frame-difference pass at sample_fps in 8 px blocks. A region of at least
     min_region_share of the frame whose pixels change less than diff_threshold for more than max_still_region_s (2.0 s) FAILs, with its time. Windows of a numeric hold card
     (exempt) are skipped. ffmpeg reads the film (as pace_check.py does).
Limits: the plan pass trusts the plan's tags; the pixel pass sees any change (a blinking cursor counts as motion) and only the probe's frames (the body, 320 px wide)."""
import pathlib, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip


def plan_pass(steps, t=None):
    t = (t or ip.targets())['motion']; fails = []; seen = {}
    for s in steps: seen.setdefault(s['p'], []).append(s)
    for p, ss in sorted(seen.items()):
        kinds = {s.get('motion') for s in ss}
        if kinds & set(t['motion_kinds']): continue
        if any(s.get('static_ok') for s in ss): continue
        fails.append(f'MOTION: paragraph {p} has a static background (no parallax, camera move or moving elements; motion "{", ".join(sorted(str(k) for k in kinds))}")')
    return fails, len(seen)


def still_regions(frames, fps, t=None, exempt=()):
    """frames: list of 2-D uint8 grey arrays sampled at `fps`. exempt: [(t0, t1)] windows not judged. -> (longest still-region seconds, [(time, seconds)] violations).
    A region is a connected group of 8 px blocks, at least min_region_share of the frame, each unchanged (mean absolute difference under diff_threshold) frame after frame."""
    from scipy import ndimage
    t = (t or ip.targets())['motion']; B = t['block_px']
    if len(frames) < 2: return 0.0, []
    H, W = frames[0].shape; hb, wb = H // B, W // B
    blocks = lambda f: f[:hb * B, :wb * B].astype(np.float32).reshape(hb, B, wb, B).transpose(0, 2, 1, 3).reshape(hb, wb, -1)
    prev = blocks(frames[0]); run = np.zeros((hb, wb), int); longest = 0.0; viol = []; need = t['min_region_share'] * hb * wb
    for k in range(1, len(frames)):
        cur = blocks(frames[k]); tm = k / fps
        still = np.abs(cur - prev).mean(axis=2) < t['diff_threshold']
        run = np.where(still, run + 1, 0)
        if any(a <= tm <= b for a, b in exempt): run[:] = 0
        prev = cur
        if run.max() == 0: continue
        lo, hi, best = 1, int(run.max()), 0                        # the longest run k such that a connected region of blocks with run >= k has enough area
        while lo <= hi:
            mid = (lo + hi) // 2; lab, n = ndimage.label(run >= mid)
            ok = n and max(np.bincount(lab.ravel())[1:]) >= need
            if ok: best = mid; lo = mid + 1
            else: hi = mid - 1
        secs = best / fps
        if secs > longest: longest = secs
        if secs > t['max_still_region_s'] and not (viol and tm - viol[-1][0] < t['max_still_region_s']): viol.append((round(tm, 1), round(secs, 1)))
    return longest, viol


def read_probe(path, fps=5, w=160, h=90):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'fps={fps},scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: raise RuntimeError(f'ffmpeg could not read {path}: {r.stderr.decode()[-150:]}')
    a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (w * h)
    return list(a[:n * w * h].reshape(n, h, w))


def run(video, probe=None, plan=None):
    t = ip.targets()['motion']; pl = plan or ip.plan(video)
    fails, n = plan_pass(pl['steps']); warns = []; info = f'MOTION: {n} paragraph(s) read'
    if probe:
        fps = t['sample_fps']
        ex = [(s['t0'], s['t0'] + s['dur']) for s in pl['steps'] if s.get('static_ok') and s.get('t0') is not None]
        try: longest, viol = still_regions(read_probe(probe, fps), fps, exempt=ex)
        except RuntimeError as e: return fails + [f'MOTION: {e}'], warns, info
        fails += [f'MOTION: a region of the picture holds still {sec:.1f} s at {tm:.1f} s (the most allowed is {t["max_still_region_s"]:g} s)' for tm, sec in viol[:8]]
        info += f'; pixel pass: longest still region {longest:.1f} s'
    else: warns.append('MOTION: no probe film given, so only the plan was read (pass --probe <pack work>/probe_5fps.mp4 for the frame-difference pass)')
    return fails, warns + [f'MOTION: {x}' for x in pl['notes']], info


if __name__ == '__main__':
    a = sys.argv[1:]; pr = a[a.index('--probe') + 1] if '--probe' in a else None
    sys.exit(ip.run_cli('motion_check', lambda v: run(v, pr), [x for x in a if x not in ('--probe', pr)]))
