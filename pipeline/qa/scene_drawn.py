#!/usr/bin/env python3
"""The drawing checks of a video filmed from visuals/SCENES.yaml, read from its built page and the scene file (Albert's rules stay; this is their scene
version, built 28 Dec 2026 because the old checks read spec.py and charts.py, which such a film is not built from).

  python3 pipeline/qa/scene_drawn.py content/<folder> [--work WORK]

  CHART-COMPLETE  every graphic holds every part the scene file gives it, and is whole at least 0.3 s before it leaves (WARN under 2.5 s: P27)
  GRAPHIC-EMPTY   a graphic's frame shows no figure or line for more than 1.0 s after it appears (a title or a label does not count; a map is a figure)
  CARD-OVERLAP    drawn boxes (panels, graphics) do not cross each other or the frame edge, and no measured text crosses a panel; text over text and
                  text off the page are TEXTFIT's. Reads the pack's textfit.json (the body page; the hook page's text is not measured)
  MOTION          R18c as changed on 28 Dec 2026: a slow drift or a near stand-still; no 3D or parallax layer, no push beyond 1.25, no flashing
                  (a picture replaced in under 1.0 s)
Still not measured: SCENE-EVENTS (no field says which words an archive picture belongs at). Without a built page every check FAILs as not measured."""
import hashlib, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import scene_plan, scene_limits, opening_pin
from chart_complete import MIN_S, HOLD_S

EMPTY_MAX_S, FLASH_S, ZOOM_MAX = 1.0, 1.0, 1.25      # our numbers
GROW = {'gchart': 0.55, 'gshare': 1.0, 'grings': 1.0, 'gline': 0.35, 'gsum': 0.35, 'gsplit': 0.35, 'glist': 0.35, 'gwho': 0.4, 'gdoc': 0.7, 'gmap': 0.4, 'gquote': 1.5}      # build_scenes.py GROW
PLAN_PARTS = ('payers', 'places', 'bars', 'rings', 'points', 'terms', 'list', 'lines')
DEPTH = ('depth', 'far', 'near', 'layers', 'parallax')
CSS_3D = re.compile(r'perspective\s*[:(]|rotate[XY]\s*\(|translateZ|translate3d|matrix3d|preserve-3d')
W, H = 1920, 1080


def built(video, work=None):
    """-> [(page file, T0, [beats])] when the built pages hold every picture of the plan, else None."""
    if not scene_plan.built_beats(video, work): return None
    return [(f, float(m.get('T0', 0.0)), bs) for f, bs, m in scene_plan.built_pages(video, work)]


def graphics_of(pages):
    for f, T0, beats in pages:
        for b in beats:
            for el in b.get('add', []):
                if el.get('k') in scene_limits.DRAWN: yield str(b.get('id')), f, T0, el


def rows_of(el):
    """-> (number of parts the element holds, [the seconds after it appears at which each figure or line starts])."""
    k = el['k']
    if k == 'gshare': return 1, [float(el.get('d') or 0.0)]
    if k == 'gquote': return 1, [0.0]
    if k == 'panel':
        n = len(el.get('items') or []) or 1
        return n, [i * scene_limits.PANEL_STEP.get(el.get('mode'), 0) for i in range(n)]
    name, at, _ = scene_limits.ROWS[k]; rows = el.get(name) or []
    return len(rows), [float(r[at]) for r in rows]


def plan_counts(video):
    out = {}
    for sc, i, pic, extra in scene_plan.pictures(video):
        key = f'{sc.get("scene")}.{i}'; g = pic.get('graphic') if pic.get('layout') not in (None, 'photo') else (extra or {}).get('panel')
        if not g: continue
        names = ('items',) if g.get('mode') else PLAN_PARTS
        out[key] = next((len(g[n]) for n in names if isinstance(g.get(n), list)), 0)
    return out


def completeness(video, pages):
    fails, warns, n = [], [], 0; want = plan_counts(video); seen = set()
    for key, _, _, el in graphics_of(pages):
        have, starts = rows_of(el); n += 1; seen.add(key)
        if have < want.get(key, 0): fails.append(f'CHART-COMPLETE: {key} draws {have} of the {want[key]} parts the scene file gives it')
        if not starts or 't1' not in el: continue
        grow = 0.5 if el['k'] == 'panel' else GROW[el['k']]
        left = float(el['t1']) - (float(el['t0']) + max(starts) + grow)
        if left < MIN_S - 0.001: fails.append(f'CHART-COMPLETE: {key}: the last part is not whole {MIN_S:g} s before the graphic leaves ({left:+.2f} s)')
        elif left < HOLD_S - 0.05: warns.append(f'CHART-COMPLETE: {key} is whole for only {left:.2f} s (a number picture needs {HOLD_S:g} s)')
    for key in sorted(set(want) - seen): fails.append(f'CHART-COMPLETE: {key}: the scene file gives it a graphic and the built page draws none')
    wrong, _, _ = ledger_figures(video, pages)
    return fails + wrong, warns, f'CHART-COMPLETE: {n} graphics, each whole with all its parts before it leaves'


def empty(video, pages):
    fails, n, worst = [], 0, 0.0
    for key, _, T0, el in graphics_of(pages):
        if el['k'] == 'gmap': continue      # the map itself is drawn as the frame appears
        _, starts = rows_of(el); n += 1; wait = min(starts) if starts else float('inf'); worst = max(worst, wait)
        if wait > EMPTY_MAX_S + 0.001:
            fails.append(f'GRAPHIC-EMPTY: {key} (from {T0 + float(el["t0"]):.1f} s) shows no figure or line for {wait:.2f} s after its frame appears (at most {EMPTY_MAX_S:g} s)')
    return fails, [], f'GRAPHIC-EMPTY: {n} graphic frames, longest wait for a first figure or line {worst:.2f} s'


def rect(el):
    if el['k'] == 'panel': return [el['x'], el['y'], el['x'] + el['w'], el['y'] + el['h']]
    b = el.get('box')
    return [b[0], b[1], b[0] + b[2], b[1] + b[3]] if b else None


def plain(s): return ' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(str(s))).split()).casefold()


def crosses(a, b, tol=2): return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def boxes(video, pages):
    fails = []; drawn = [(key, f, T0, el, rect(el)) for key, f, T0, el in graphics_of(pages) if rect(el)]
    for key, _, _, el, r in drawn:
        if r[0] < -2 or r[1] < -2 or r[2] > W + 2 or r[3] > H + 2: fails.append(f'CARD-OVERLAP: {key}: its box {r} runs past the frame edge')
    for i, (ka, fa, _, a, ra) in enumerate(drawn):
        for kb, fb, _, b, rb in drawn[i + 1:]:
            if fa == fb and min(a.get('t1', 0), b.get('t1', 0)) - max(a['t0'], b['t0']) > 0.05 and crosses(ra, rb): fails.append(f'CARD-OVERLAP: the boxes of {ka} and {kb} cross while both are on screen')
    page = next((f for f, _, _ in pages if f.name == 'page.html'), None)
    measured = page.parent.parent / page.parent.name.removesuffix('_work') / 'textfit.json' if page else None
    d = json.loads(measured.read_text()) if measured and measured.is_file() else None
    if not d or d.get('page_sha') != hashlib.sha256(page.read_bytes()).hexdigest()[:16]:
        return fails + ['CARD-OVERLAP: the text of the built page was never measured (no textfit.json for this page): run the pictures pack'], [], 'CARD-OVERLAP: text not measured'
    T0 = next(t for f, t, _ in pages if f == page); seen = set()
    for step in d['steps']:
        t = step['t'] - T0
        for key, f, _, el, r in drawn:
            if f != page or el['k'] != 'panel' or not el['t0'] + 0.4 <= t < el.get('t1', 0): continue
            own = [plain(x) for x in scene_plan.drawn_texts(el)]
            for b in step['boxes']:
                x = b['box']; s = plain(b['text'])
                if b.get('slide') or not crosses(x, r): continue
                inside = x[0] >= r[0] - 2 and x[1] >= r[1] - 2 and x[2] <= r[2] + 2 and x[3] <= r[3] + 2
                if inside and any(s in o or o in s for o in own if o): continue
                if (key, s) not in seen: seen.add((key, s)); fails.append(f'CARD-OVERLAP: "{b["text"]}" crosses the panel of {key} at {step["t"]:.1f} s')
    return fails, [], f'CARD-OVERLAP: {len(drawn)} drawn boxes inside the frame, none crossing another or a text ({len(d["steps"])} measured steps)'


def motion(video, work=None):
    pages = built(video, work)
    if pages is None: return ['MOTION: no built page holds the scene file\'s pictures, so movement was NOT measured'], [], 'MOTION: not measured'
    fails, notes, n, zoom = [], [], 0, 1.0; ok = opening_pin.gate(video)
    for f, T0, beats in pages:
        s = f.read_text(); code = s[:s.find('const BEATS=')] + s[s.find('function ', max(0, s.find('const BEATS='))):]
        if CSS_3D.search(code): fails.append(f'MOTION: {f.name} draws with a 3D transform (no 3D, R18c)')
        last = None
        for b in beats:
            for el in b.get('add', []):
                if el.get('k') != 'bgm': continue
                n += 1; z = float(el.get('z') or 1.0); zoom = max(zoom, z); at = T0 + float(el['t0'])
                if any(k in el for k in DEPTH): fails.append(f'MOTION: {b.get("id")} has a depth or parallax layer (no 3D, R18c)')
                if z > ZOOM_MAX:
                    said = f'MOTION: {b.get("id")} pushes in {z:g} times (at most {ZOOM_MAX:g}: a gentle move)'
                    if ok and ok.hook([b.get('id')]) and at < ok.end: notes.append(ok.note(said))      # the approved opening
                    else: fails.append(said)
                if last and el.get('img') != last[0] and at - last[1] < FLASH_S: fails.append(f'MOTION: the picture changes {at - last[1]:.2f} s after the last one at {at:.1f} s (flashing: under {FLASH_S:g} s)')
                if not last or el.get('img') != last[0]: last = (el.get('img'), at)
    return fails, notes, f'MOTION: {n} backgrounds: slow drift, closest push {zoom:g}, no depth layer, no 3D, none under {FLASH_S:g} s'


CHECKS = (('CHART-COMPLETE', completeness), ('GRAPHIC-EMPTY', empty), ('CARD-OVERLAP', boxes))


def ledger_figures(video, pages):
    import ledger_drawn
    want = {f'{sc.get("scene")}.{i}': pic for sc, i, pic, _ in scene_plan.pictures(video) if pic.get('ledger')}
    if not want: return [], [], 'LEDGER-DRAWN: no ledger graphic in the scene file'
    rows = ledger_drawn.rows_of(video); beats = {str(b.get('id')): b for _, _, bs in pages for b in bs}; fails = []
    for key, pic in want.items():
        if key not in beats: fails.append(f'LEDGER-DRAWN: {key} is not on the built page'); continue
        fails += [f'LEDGER-DRAWN: {key}: {x}' for x in ledger_drawn.built(rows, pic['ledger'], pic['graphic'], beats[key].get('add', []))]
    return fails, [], f'LEDGER-DRAWN: {len(want)} ledger graphics, each drawn as its rows hold'


def run(video, work=None):
    """-> [(label, fails, warns, info)] of the three drawing checks."""
    pages = built(video, work)
    if pages is None: return [(label, [f'{label}: no built page holds the scene file\'s pictures, so nothing was measured (run the pictures pack)'], [], f'{label}: not measured') for label, _ in CHECKS]
    return [(label, *fn(video, pages)) for label, fn in CHECKS]


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    work = a[a.index('--work') + 1] if '--work' in a else None
    out = run(a[0], work) + [('MOTION', *motion(a[0], work))]; bad = False
    for label, f, w, i in out:
        for x in f: print('FAIL', x)
        for x in w: print('WARN', x)
        if not f: print('PASS', i)
        bad |= bool(f)
    sys.exit(1 if bad else 0)
