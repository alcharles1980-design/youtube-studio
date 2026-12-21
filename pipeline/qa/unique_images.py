#!/usr/bin/env python3
"""UNIQUE: R18a, unique pictures (PILOT_LESSONS 150) (Albert, 20 Dec 2026). Numbers: channel/imagery_targets.json "unique".

  python3 pipeline/qa/unique_images.py content/<folder> [--quiet]

  FAIL  a scene image shown in more than max_uses_per_image (1) paragraphs of the video (the plain 'paper' page is exempt)
  FAIL  a stretch of narration longer than max_gap_s (6.0 s) with no new background (the front picture of consecutive steps is the same)
  FAIL  fewer than per_paragraph_fail_below (3) distinct images per paragraph on average;  WARN  under per_paragraph_warn_below (4)
Reads the video's imagery plan (imagery_plan.py). Without step times the gap rule is skipped with a WARN. Strict (FAIL) for R18 videos; advisory for older ones."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip


def analyse(steps, t=None):
    """steps: plan steps. -> (fails, warns, info)."""
    t = (t or ip.targets())['unique']; fails, warns = [], []
    if not steps: return fails, ['UNIQUE: no pictures in the plan to judge'], 'UNIQUE: nothing to read'
    uses = {}
    for s in steps:
        for im in s.get('images', []):
            if im in t['exempt_images']: continue
            uses.setdefault(im, set()).add(s['p'])
    for im, ps in sorted(uses.items()):
        if len(ps) > t['max_uses_per_image']: fails.append(f'UNIQUE: image {im} is used in {len(ps)} paragraphs ({", ".join(map(str, sorted(ps)))}); every picture may be used {t["max_uses_per_image"]} time(s)')
    timed = sorted((s for s in steps if s.get('t0') is not None and s.get('images')), key=lambda s: s['t0'])
    longest = 0.0
    if timed:
        end = ip.narration_end(timed); change_times = [0.0]; prev = None
        for s in timed:
            front = s['images'][-1]
            if front != prev: change_times.append(s['t0'])
            prev = front
        change_times.append(end)
        for a, b in zip(change_times, change_times[1:]):
            longest = max(longest, b - a)
            if b - a > t['max_gap_s'] + 1e-9:
                fails.append(f'UNIQUE: no new background from {a:.1f} s to {b:.1f} s ({b - a:.1f} s; the most allowed is {t["max_gap_s"]:.1f} s)')
    else: warns.append('UNIQUE: no step times, so the "new background every 6 s" rule was not measured')
    per = {}
    for s in steps: per.setdefault(s['p'], set()).update(s.get('images', []))
    avg = sum(len(x) for x in per.values()) / len(per)
    if avg < t['per_paragraph_fail_below']: fails.append(f'UNIQUE: {avg:.1f} distinct images a paragraph on average (FAIL under {t["per_paragraph_fail_below"]:g}; the target is {t["per_paragraph_warn_below"]:g}+)')
    elif avg < t['per_paragraph_warn_below']: warns.append(f'UNIQUE: {avg:.1f} distinct images a paragraph on average (WARN under {t["per_paragraph_warn_below"]:g})')
    return fails, warns, f'UNIQUE: {len(uses)} images, {len(per)} paragraphs, {avg:.1f} distinct a paragraph, longest stretch without a new background {longest:.1f} s'


def run(video, plan=None):
    pl = plan or ip.plan(video); f, w, i = analyse(pl['steps'])
    return f, w + [f'UNIQUE: {n}' for n in pl['notes']], i


if __name__ == '__main__': sys.exit(ip.run_cli('unique_images', run))
