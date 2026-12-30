"""holds.py VIDEO_DIR WORK_DIR: fill the video's visuals/hook_page.py NUMBER_HOLDS from the built hook (WORK_DIR/hook_meta.json), so no second is typed by hand.
A held figure is a picture with a graphic, or whose text is a figure or a sum: the whole picture, from its start to its end.
Run it after the hook page is built, BEFORE the reviews (hook_page.py is part of the Screen sha), and again if the voice changes."""
import json, os, pathlib, re, sys

if len(sys.argv) != 3: sys.exit('usage: python3 holds.py VIDEO_DIR WORK_DIR')
video = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'qa')); import scene_plan
meta = json.loads((pathlib.Path(sys.argv[2]) / 'hook_meta.json').read_text())
pics = {f'{sc["scene"]}.{i}': p for sc, i, p, _ in scene_plan.pictures(video)}
rows = []
for b in meta['beats']:
    p = pics[b['id']]
    if not (p.get('graphic') or p['text']['type'] in ('figure', 'sum')): continue
    rows.append((round(b['t0'], 3), round(b['t0'] + b['dur'], 3), p['text']['words']))
f = video / 'visuals/hook_page.py'
new, n = re.subn(r'(?ms)^NUMBER_HOLDS = \[.*?\]$', lambda _: 'NUMBER_HOLDS = [' + ''.join(f'\n    {r!r},' for r in rows) + ('\n' if rows else '') + ']', f.read_text())
assert n == 1
tmp = f.with_name(f.name + '.tmp'); tmp.write_text(new); os.replace(tmp, f)
for a, b, w in rows: print(f'{a:7.2f} {b:7.2f}  {b - a:4.2f} s  {w}' + ('   UNDER 2.5 s' if b - a < 2.5 else ''))
