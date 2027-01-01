"""holds.py WORK_DIR: fill visuals/hook_page.py NUMBER_HOLDS from the built hook (WORK_DIR/hook_meta.json), so no second is typed by hand.
A held figure is a picture with a graphic, or whose text is a figure or a sum: the whole picture, from its start to its end;
for a figure on a plain card, from the moment the card is there.
Run it after hook_page.py, BEFORE the reviews (hook_page.py is part of the Screen sha), and again if the voice changes."""
import json, pathlib, re, sys

video = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(video.parents[1] / 'pipeline/qa')); import scene_plan
meta = json.loads((pathlib.Path(sys.argv[1]) / 'hook_meta.json').read_text())
pics = {f'{sc["scene"]}.{i}': p for sc, i, p, _ in scene_plan.pictures(video)}
rows = []
for b in meta['beats']:
    p = pics[b['id']]
    if 'list' in (p.get('graphic') or {}) and not re.search(r'\d', p['text']['words']): continue      # a list of plain words is no number or comparison picture
    if not (p.get('graphic') or p['text']['type'] in ('figure', 'sum')): continue
    # a figure on a plain card is on screen from the card's own start, not from the picture's; a graphic fills the picture
    start = min(o['t0'] for o in b['add'] if o['k'].startswith('g')) if p.get('graphic') else min(o['t0'] for o in b['add'] if o['k'] in ('tag', 'qcard', 'panel'))
    start = max(start, b['t0'] + 0.12)      # nothing is readable while the picture is still dissolving in
    later = [o['t0'] for o in b['add'] if o['k'] == 'bgm'][1:]      # a second framing ends the held stretch
    rows.append((round(start, 3), round(min(later + [b['t0'] + b['dur']]), 3), p['text']['words']))
f = video / 'visuals/hook_page.py'
new, n = re.subn(r'(?ms)^NUMBER_HOLDS = \[.*?\]$', lambda _: 'NUMBER_HOLDS = [' + ''.join(f'\n    {r!r},' for r in rows) + ('\n' if rows else '') + ']', f.read_text())
assert n == 1
f.write_text(new)
for a, b, w in rows: print(f'{a:7.2f} {b:7.2f}  {b - a:4.2f} s  {w}' + ('   UNDER 2.5 s' if b - a < 2.5 else ''))
