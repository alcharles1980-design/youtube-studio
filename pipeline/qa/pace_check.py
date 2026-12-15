#!/usr/bin/env python3
"""Measure the pace of a RENDERED video (rule R1): visible picture changes a minute, the longest stretch without one,
and how much moves on screen. Counts what a viewer sees, not what the plan says (added 14 Dec 2026, after Albert on
video 2's opening: "too less, too slow, not interesting, not captivating"; the plan counted ~30 beats where the video
showed 3 visible changes in 25 s).

  python3 pipeline/qa/pace_check.py VIDEO [--start S] [--dur D] [--opening]

A "change" is a frame whose scene score (ffmpeg) exceeds 0.08: a cut, a new background, or a large card or chart landing.
Targets (R1): opening (first 45 s or the whole opening test) >= 25 changes a minute and no gap over 4 s; body >= 15 a
minute and no gap over 8 s. Benchmark (pilot v6, first 30 s): 30 a minute, longest gap 6.2 s. Exit 1 on a miss.
"""
import argparse, re, subprocess, sys

def scene_times(path, start, dur, th=0.08):
    cmd = ['ffmpeg', '-hide_banner', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + [
        '-i', path, '-vf', f"scale=320:-2,select='gt(scene,{th})',showinfo", '-f', 'null', '-']
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', err)]

def length(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout
    return float(out.strip())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--start', type=float, default=0); ap.add_argument('--dur', type=float)
    ap.add_argument('--opening', action='store_true', help='use the opening targets (25 a minute, gaps <= 4 s)')
    a = ap.parse_args()
    dur = a.dur or (length(a.video) - a.start)
    t = scene_times(a.video, a.start, dur)
    edges = [0] + t + [dur]
    gaps = [(edges[i], edges[i + 1] - edges[i]) for i in range(len(edges) - 1)]
    rate = len(t) / dur * 60
    need, gap_max = (25, 4.0) if a.opening else (15, 8.0)
    long = [(round(a.start + s, 1), round(g, 1)) for s, g in gaps if g > gap_max]
    print(f'{len(t)} visible changes in {dur:.1f} s = {rate:.1f} a minute (target {need}+)')
    print(f'longest stretch without a change: {max(g for _, g in gaps):.1f} s (target <= {gap_max:g} s)')
    for s, g in long: print(f'  SLOW: {g} s from {s} s')
    # one-minute windows for long videos
    if dur > 90:
        for m in range(int(dur // 60)):
            n = sum(1 for x in t if m * 60 <= x < (m + 1) * 60)
            flag = '' if n >= need else '  <- under target'
            print(f'  minute {m + 1}: {n}{flag}')
    ok = rate >= need and not long
    print('PACE: PASS' if ok else 'PACE: FAIL')
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
