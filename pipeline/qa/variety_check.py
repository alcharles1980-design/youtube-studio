#!/usr/bin/env python3
"""VARIETY: does the picture plan repeat one layout or one camera move so often that it becomes a pattern? (R17; PILOT_LESSONS 109 and 110; Albert, 20 Dec 2026)

  python3 pipeline/qa/variety_check.py content/<folder> [--quiet]

Reads visuals/spec.py (its SPEC list; one entry per script paragraph after the hook) and, to name the panel templates, visuals/panels.py (the
`add('name', 'kind', ...)` lines, read as text; nothing is imported from the video). Every ENTRY (one picture plan, one paragraph) gets
  LAYOUT  what carries the picture, first match wins:
            panel:<kind>     a cover (cv_<name>_<stage> image) that panels.py defines: cols, rows, doc, flow, table ...
            chart            any other cover (a drawn chart or plate), or a ch_ background
            scene+<o>        a drawn or photo-style background in visuals/backgrounds (not ch_/cv_) with overlays; <o> = the main overlay (card, quote, bars, tag, stamp, name, kin ...)
            scene            a background with no overlay
            paper+<o>        the plain paper page with overlays only (the bare page; R17 wants none)
  MOTION  the camera tuple: static, push-in / pull-out (slight < 0.06, medium < 0.15, big), pan-<direction> (+zoom).
FAIL: one LAYOUT runs more than 2 entries in a row (R17); one LAYOUT or one MOTION carries more than 25% of the entries (R17), counted once the plan has
at least MIN_ENTRIES (8) entries. Prints the share of each. Exit 1 on any FAIL. Limits: the hook page (visuals/hook_page.py) is not read; a cover's content is
judged by its panel kind only, so two different charts both read as 'chart'."""
import pathlib, re, runpy, sys
MAX_RUN, MAX_SHARE, MIN_ENTRIES = 2, 0.25, 8

def panel_kinds(video):
    f = pathlib.Path(video) / 'visuals/panels.py'
    return dict(re.findall(r"""\badd\(\s*['"](\w+)['"]\s*,\s*['"](\w+)['"]""", f.read_text())) if f.exists() else {}

def motion(cam):
    try: z0, z1, px, py = (list(cam) + [0, 0, 0, 0])[:4]
    except TypeError: return 'static'
    dz = z1 - z0; size = 'slight' if abs(dz) < 0.06 else 'medium' if abs(dz) < 0.15 else 'big'
    if px or py:
        d = ('left' if px < 0 else 'right' if px > 0 else '') + ('up' if py < 0 else 'down' if py > 0 else '')
        return f'pan-{d}' + ('+zoom' if abs(dz) >= 0.03 else '')
    return f'push-in-{size}' if dz > 0 else f'pull-out-{size}' if dz < 0 else 'static'

def layout(e, kinds, scenes):
    bg = str(e.get('bg', ''))
    covers = [m for st in e.get('steps', []) for o in st if isinstance(o, dict) and o.get('k') == 'card'
              for m in re.findall(r'bg/cv_(\w+?)_\d+\.jpg', str(o.get('big', '')))]
    for c in covers:
        if c in kinds: return 'panel:' + kinds[c]
    if covers or bg.startswith(('ch_', 'cv_')): return 'chart'
    have = {o.get('k') for st in e.get('steps', []) for o in st if isinstance(o, dict) and not (o.get('k') == 'card' and o.get('x', 0) >= 3000)}
    ov = next((k for k in ('card', 'quote', 'bars', 'pie', 'blocks', 'split2', 'tag', 'stamp', 'name', 'kin', 'note', 'face') if k in have), '')   # the main overlay
    if bg in scenes: return 'scene+' + ov if ov else 'scene'
    return 'paper+' + ov if ov else 'paper'

def analyse(spec, kinds=None, scenes=()):
    """-> (rows, fails, shares): rows [(i, layout, motion)], fails [str], shares {'layout': {k: n}, 'motion': {k: n}}."""
    kinds = kinds or {}; rows = [(i, layout(e, kinds, scenes), motion(e.get('cam'))) for i, e in enumerate(spec)]
    n = len(rows); fails = []
    for what, ix in (('layout', 1), ('motion', 2)):
        i = 0
        while i < n:
            j = i
            while j + 1 < n and rows[j + 1][ix] == rows[i][ix]: j += 1
            if what == 'layout' and j - i + 1 > MAX_RUN:
                fails.append(f'RUN: {rows[i][ix]} runs {j - i + 1} entries in a row (entries {i} to {j}; the most allowed is {MAX_RUN})')
            i = j + 1
    shares = {'layout': {}, 'motion': {}}
    for r in rows:
        shares['layout'][r[1]] = shares['layout'].get(r[1], 0) + 1; shares['motion'][r[2]] = shares['motion'].get(r[2], 0) + 1
    if n >= MIN_ENTRIES:
        for what, d in shares.items():
            for k, c in sorted(d.items(), key=lambda x: -x[1]):
                if c / n > MAX_SHARE: fails.append(f'SHARE: {what} {k} carries {c / n:.0%} of the {n} entries (the most allowed is {MAX_SHARE:.0%})')
    return rows, fails, shares

def run(video):
    """-> (fails, lines). A video with no spec.py has nothing to read: no lines, no FAIL."""
    v = pathlib.Path(video); f = v / 'visuals/spec.py'
    if not f.exists(): return [], []
    m = runpy.run_path(str(f)); spec = m.get('SPEC') or m.get('S') or []
    bgd = v / 'visuals/backgrounds'
    scenes = {p.stem for p in bgd.glob('*.jpg') if not p.stem.startswith(('ch_', 'cv_'))} if bgd.exists() else set()
    rows, fails, shares = analyse(spec, panel_kinds(v), scenes); n = len(rows)
    lines = []
    for what in ('layout', 'motion'):
        lines.append(f'VARIETY {what} share of {n} entries: ' + ', '.join(f'{k} {c / n:.0%}' for k, c in sorted(shares[what].items(), key=lambda x: -x[1])) if n else f'VARIETY {what}: no entries')
    lines += ['FAIL VARIETY ' + x for x in fails]
    lines.append(f'VARIETY: {"FAIL" if fails else "PASS"}: {len(fails)} problems in {n} entries (a layout over {MAX_RUN} in a row, or over {MAX_SHARE:.0%} of the video, fails; R17, PILOT_LESSONS 109)')
    return fails, lines

def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    fails, lines = run(pos[0]); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
