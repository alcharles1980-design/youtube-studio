#!/usr/bin/env python3
# Enforces PILOT_LESSONS 98 (pictures r9/r10, 19 Dec 2026: overlays covered titles, cards and source lines) and PILOT_LESSONS 113.
"""overlay_overlap.py: no stamp may overlap another drawn text box (written 19 Dec 2026; pictures review rounds 9 and 10 found the same fault in 7 + 12 places).

usage: python3 pipeline/qa/overlay_overlap.py content/<folder> [--json]      exit 1 on any FAIL

Why: a stamp (the red/ink boxed line: MEANS lines, OUR ARITHMETIC, ...) is drawn ON TOP of every cover, stays up until the paragraph ends (the
last 2 are kept) and is placed by hand. Reviewers kept finding it over a chart's kicker, over a panel's MEANS bar, over the source line, over
the Analyst's face or over the other stamp. This reads the picture plan the way build.py does and checks every step's END state:
  1. two stamps that are up together (the last 2 of the paragraph so far) must not overlap;
  2. a stamp must not overlap the source line (bottom right, 40 px from the right edge, 36 px from the bottom) of that step;
  3. a stamp must stay 3 vh (32 px) inside every edge;
  4. a stamp must not overlap the Analyst's face (x 1470-1870, y 620-1000) when a face is up;
  5. a stamp in the top band (y < 200, e.g. the MEANS stamp) must not sit on a panel (panels carry their own MEANS bar: panels.py means=) and,
     on a chart picture (ch_/cv_ file from charts.py), the box under it must be empty paper: no kicker, label or bar (pixel test on the picture).
  6. (PILOT_LESSONS 113, r12) on a chart picture (id in charts.py's CH), a stamp must not overlap the chart's title or subtitle line. Their text and
     position are read from the drawing code: charts.py calls title(d, '<text>'[, x, y]) and sub(d, '<text>'[, x, y]) with literal strings; the box is
     measured with the same font (Inter ExtraBold 40 px + 4 px spacing / 32 px) and is the same on every stage. Every title/sub call in the chart's function counts
     (a stage-conditional subtitle may give a false FAIL: move the stamp). NOT covered: axis labels, bar labels and other text boxes inside a chart: they are drawn
     at computed positions (base, px, x0 are per-chart arithmetic, e.g. vbar/hbar labels), so no reliable box exists without rendering; the pixel test in rule 5 only
     reads the paper-coloured top band. Written up in PILOT_LESSONS 113 follow-ups, not enforced.
Sizes are estimates of the page template's stamp: Anton 58 px, about 25 px a character + 58 px padding and border, 80 px high.
Not covered: tags, cards and quotes against each other (the pictures review does that); the hook page (inline JavaScript).
Tested by tests/test_overlay_overlap.py."""
import json, pathlib, re, runpy, sys
import numpy as np
from PIL import Image

import ast
ROOT = pathlib.Path(__file__).resolve().parents[2]
CHAR_W, PAD_W, STAMP_H = 25, 58, 80
EDGE = 32
FACE_BOX = (1470, 620, 1870, 1000)
PAPER = np.array([247, 245, 240]); GRID = np.array([236, 234, 229])


def stamp_box(o):
    w = len(o['t']) * CHAR_W + PAD_W
    return (o['x'], o['y'], o['x'] + w, o['y'] + STAMP_H)


def src_box(o):
    w = len(o['t']) * 13 + 26
    return (1920 - 40 - w, 1080 - 36 - 41, 1880, 1044)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def picture_of(items, bg):
    """the name of the picture file showing at the end of a step: the last cover's file, else the paragraph background."""
    name = None
    for it in items:
        m = re.search(r'bg/(cv_[^"\']+?)\.jpg', str(it.get('big', ''))) if it.get('k') == 'card' else None
        if m: name = m.group(1)
    if name is None and isinstance(bg, str) and bg.startswith('ch_'): name = 'cv_' + bg[3:]
    return name


def ink_in_box(vis, name, box):
    f = vis / 'backgrounds' / (name + '.jpg')
    if not f.exists(): return False
    im = np.asarray(Image.open(f).convert('RGB')).astype(int)
    x0, y0, x1, y1 = (max(int(v), 0) for v in box)
    reg = im[63 + y0: 63 + min(y1, 1080), 96 + x0: 96 + min(x1, 1920)]
    if reg.size == 0: return False
    d_paper = np.abs(reg - PAPER).sum(axis=2); d_grid = np.abs(reg - GRID).sum(axis=2)
    ink = (d_paper > 90) & (d_grid > 90)
    return ink.mean() > 0.002


INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'


def chart_headers(vis):
    """-> {chart id: [box, ...]} the title and subtitle boxes (screen px) of each chart in charts.py, from literal title()/sub() calls."""
    f = vis / 'charts.py'
    if not f.exists(): return {}
    src = f.read_text(); tree = ast.parse(src)
    ids = {m.group(2): m.group(1) for m in re.finditer(r"(\w+)\s*=\s*\((\w+),\s*\d+\)", src)}      # function name -> chart id
    try:
        from PIL import ImageFont
        font = {'title': ImageFont.truetype(INTER, 40), 'sub': ImageFont.truetype(INTER, 32)}
    except Exception: font = None
    out = {}
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
        cid = ids.get(fn.name)
        if not cid: continue
        for c in ast.walk(fn):
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in ('title', 'sub') and len(c.args) >= 2 and isinstance(c.args[1], ast.Constant) and isinstance(c.args[1].value, str):
                k = c.func.id; t = c.args[1].value
                rest = [a.value if isinstance(a, ast.Constant) else None for a in c.args[2:]]
                x, y = (rest + [None, None])[:2]
                x = 130 if x is None else x; y = (150 if k == 'title' else 202) if y is None else y
                sp = 4 if k == 'title' else 0; size = 40 if k == 'title' else 32
                w = (font[k].getlength(t) + sp * len(t)) if font else len(t) * (size * 0.62 + sp)
                out.setdefault(cid, []).append((x, y, x + w, y + size * 1.15))
    return out


def check(video, panel_names=None):
    video = pathlib.Path(video); vis = video / 'visuals'
    spec = runpy.run_path(str(vis / 'spec.py'))['SPEC']
    if panel_names is None:
        sys.path.insert(0, str(vis))
        try:
            import panels, importlib; importlib.reload(panels); panels.load_content() if not panels.PANELS else None; panel_names = set(panels.PANELS)
        except Exception: panel_names = set()
    out = []; headers = chart_headers(vis)
    for k, e in enumerate(spec):
        stamps, face, src = [], False, None
        for i, step in enumerate(e['steps']):
            for it in step:
                if it.get('k') == 'stamp': stamps.append(it)
                elif it.get('k') == 'face': face = True
                elif it.get('k') == 'src' and it.get('t', '').strip(): src = it
            up = stamps[-2:]
            where = f'spec index {k} step {i}'
            for a in range(len(up)):
                b = stamp_box(up[a])
                if b[0] < EDGE or b[1] < EDGE or b[2] > 1920 - EDGE or b[3] > 1080 - EDGE:
                    out.append(('FAIL', where, f'stamp "{up[a]["t"][:40]}" is not 3 vh inside the edge (box {b})'))
                if src and overlap(b, src_box(src)): out.append(('FAIL', where, f'stamp "{up[a]["t"][:40]}" overlaps the source line'))
                if face and overlap(b, FACE_BOX): out.append(('FAIL', where, f'stamp "{up[a]["t"][:40]}" overlaps the Analyst'))
                for c in range(a + 1, len(up)):
                    if overlap(b, stamp_box(up[c])): out.append(('FAIL', where, f'stamps "{up[a]["t"][:30]}" and "{up[c]["t"][:30]}" overlap'))
                pic6 = picture_of(step if any(x.get('k') == 'card' for x in step) else [x for s in e['steps'][:i + 1] for x in s], e.get('bg'))
                m6 = re.match(r'cv_(.+)_\d+$', pic6 or '')
                if m6 and any(overlap(b, h) for h in headers.get(m6.group(1), [])):
                    out.append(('FAIL', where, f'stamp "{up[a]["t"][:40]}" overlaps the title or subtitle of chart {m6.group(1)}'))
                if up[a]['y'] < 200:
                    pic = picture_of(step if any(x.get('k') == 'card' for x in step) else [x for s in e['steps'][:i + 1] for x in s], e.get('bg'))
                    m = re.match(r'cv_(.+)_\d+$', pic or '')
                    if m and m.group(1) in panel_names:
                        out.append(('FAIL', where, f'top-band stamp "{up[a]["t"][:40]}" sits on panel {m.group(1)}: use the panel\'s means= bar'))
                    elif pic and ink_in_box(vis, pic, b):
                        out.append(('FAIL', where, f'top-band stamp "{up[a]["t"][:40]}" covers drawn text on {pic}'))
    return out


def main(argv):
    if not argv: sys.exit(__doc__)
    import scene_seams
    said = scene_seams.not_judged(argv[0], 'OVERLAY-OVERLAP')
    if said: print(said); return 3      # 3 = not checked
    res = check(argv[0])
    if '--json' in argv: print(json.dumps(res, indent=1))
    else:
        for sev, w, m in res: print(f'{sev}  OVERLAY {w}: {m}')
        print(f'OVERLAY-OVERLAP: {sum(1 for r in res if r[0] == "FAIL")} FAIL')
    return 1 if any(r[0] == 'FAIL' for r in res) else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
