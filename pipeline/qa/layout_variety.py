#!/usr/bin/env python3
"""LAYOUT: R18d, layout variety (Albert, 20 Dec 2026). Numbers and the named list: channel/imagery_targets.json "layout".

  python3 pipeline/qa/layout_variety.py content/<folder> [--quiet]

Each layout segment of the plan is one of the named types (card, chart, map, timeline, document-zoom, split-screen, photo-wall, quote, full-bleed photo, clip);
the older variety_check names (panel:doc, scene+card ...) map to them through the "aliases" table.
  FAIL  fewer than min_types (6) different named types in the video
  FAIL  one type over max_share (20%) of screen time (counted by segments when no times are known)
  FAIL  the same type more than max_run (2) in a row
  FAIL  a segment whose type is not in the named list and has no alias
variety_check.py (R17: layouts and motion of the plan) stays; this adds the named list and the screen-time view."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip


def analyse(layouts, t=None):
    T = t or ip.targets(); t = T['layout']; fails, warns = [], []
    if not layouts: return fails, ['LAYOUT: no layouts in the plan to judge'], 'LAYOUT: nothing to read'
    types = []
    for l in layouts:
        ty = ip.alias_layout(l['type'], T) if not str(l['type']).startswith('?') else None
        if ty is None: fails.append(f'LAYOUT: paragraph {l.get("p")} has the layout "{str(l["type"]).lstrip("?")}", which is not in the named list {t["named_types"]} and has no alias')
        types.append(ty or str(l['type']))
    timed = all(l.get('dur') for l in layouts)
    weight = [l['dur'] if timed else 1.0 for l in layouts]; total = sum(weight)
    share = {}
    for ty, w in zip(types, weight): share[ty] = share.get(ty, 0) + w / total
    named = {ty for ty in types if ty in t['named_types']}
    if len(named) < t['min_types']: fails.append(f'LAYOUT: {len(named)} layout types ({", ".join(sorted(named))}); at least {t["min_types"]} are needed')
    for ty, sh in sorted(share.items(), key=lambda x: -x[1]):
        if sh > t['max_share'] + 1e-9: fails.append(f'LAYOUT: {ty} fills {sh:.0%} of the {"screen time" if timed else "segments"} (the most allowed is {t["max_share"]:.0%})')
    i = 0
    while i < len(types):
        j = i
        while j + 1 < len(types) and types[j + 1] == types[i]: j += 1
        if j - i + 1 > t['max_run']: fails.append(f'LAYOUT: {types[i]} runs {j - i + 1} in a row (paragraphs {layouts[i].get("p")} to {layouts[j].get("p")}; the most allowed is {t["max_run"]})')
        i = j + 1
    return fails, warns, 'LAYOUT: ' + f'{len(named)} types; share ' + ', '.join(f'{k} {v:.0%}' for k, v in sorted(share.items(), key=lambda x: -x[1])[:6])


def run(video, plan=None):
    import scene_plan
    if plan is None and scene_plan.filmed(video):
        return [], [], 'LAYOUT: not applied to a scene video (the limits Albert accepted, 28 Dec 2026: no limit on full-screen pictures); UNIQUE holds its limits'
    pl = plan or ip.plan(video); f, w, i = analyse(pl['layouts'])
    return f, w + [f'LAYOUT: {n}' for n in pl['notes']], i


if __name__ == '__main__': sys.exit(ip.run_cli('layout_variety', run))
