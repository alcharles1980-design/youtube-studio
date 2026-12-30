#!/usr/bin/env python3
"""border_check.py: no drawn frame border may show at the edge of the screen (PILOT_LESSONS 29 = PL29; found again 19 Dec 2026 in the SpaceX video, PILOT_LESSONS 82 = PL82).

usage: python3 pipeline/qa/border_check.py content/<folder> [--json]      exit 1 on any FAIL

Why: a drawn background (a picture made with a cream paper margin and an ink frame line, about rows 45-57 and 714-722 of 768) shows
that frame at the top and bottom of the screen whenever the body camera starts too wide. Every drawn scene starts at its cam's z0, so
the frame shows for the first 20-25% of the paragraph; stills taken later in a step miss it (7 pictures-review rounds did).

What it does (geometry copied from pipeline/render/engine/page_tmpl.html, bgHTML; the picture is the 1344 x 768 file):
  img 2112 px wide (x 1.5714), left -96, top -63, transform translate(fx*(z-1)*-900, fy*(z-1)*-900) scale(z) about the image centre
  (960, 540.4) on the 1920 x 1080 screen. At z 1.0 the screen shows source rows 40-727 and columns 61-1283.
  1. Loads visuals/spec.py the way build.py does (runpy, SPEC, each entry's bg and cam; cam defaults to (1.0, 1.08, 0, 0)).
  2. For every paragraph whose cam moves (not NOCAM) it takes the source window at z0 and at the lowest zoom of the move (the beat pulse only adds
     to z), and looks at the outer rows and columns of that window.
  3. FAIL when most of the width (or height) of an edge band is
       - paper margin: pixels near the house paper colour #F7F5F0 (a thin run of rows hugging the picture's edge), or
       - an ink line: near-black pixels in a THIN run (at most INK_MAX_RUN rows). A dark sky is content, not a border: it is a thick run.
  4. One line per failing paragraph: paragraph, background, edge, the zoom at its start, and the smallest z0 that hides it.
  Also looked at (no zoom can help a cover): a BG() picture used as a cover in a step is shown at a fixed crop; it is checked at that crop.
Not covered: visuals/hook_page.py draws its own shots with inline JavaScript (bg(img,p,z0,z1,fx,fy,dim) calls inside each shot function), so
there is no simple geometry to read; the hook is checked by looking at frames (pictures_pack.py hook every 0.5 s).
Tested by tests/test_border_check.py."""
import json, math, pathlib, re, runpy, sys
import numpy as np
from PIL import Image

PAPER = (247, 245, 240)
S = 2112 / 1344                      # source px -> layout px
CX, CY = 960.0, -63 + (2112 * 768 / 1344) / 2     # centre of the scaled picture on the screen
SW, SH = 1920, 1080
BAND = 4                              # source rows / columns examined at each edge of the window
MOST = 0.70                           # kept for reference (fraction of an edge that counts as "most")
MARGIN_UNIFORM = 0.95                 # a drawn margin is one flat colour across the whole edge (real frames measure 0.97-1.0; cream ceilings and walls in the pictures measure 0.8-0.93)
LINE_FULL = 0.85                      # a drawn frame line spans the whole edge (real ones measure 0.95-1.0)
PAPER_DIST = 24                       # RGB distance to the house paper colour
INK_LUM = 48                          # luminance below this is ink
PAPER_MAX_RUN = 90                    # a paper margin hugging the picture's edge is at most this many rows / columns thick
INK_MAX_RUN = 24                      # an ink line is at most this thick; thicker dark is a sky, a night scene, content
DEFAULT_CAM = (1.0, 1.08, 0, 0)       # build.py's default
STEP = 0.005


def window(z, fx=0.0, fy=0.0):
    """Source (x0, x1, y0, y1) visible on the 1920 x 1080 screen for the body camera at zoom z (page_tmpl.html bgHTML)."""
    tx, ty = fx * (z - 1) * -900, fy * (z - 1) * -900
    def src(s, c, t, off): return ((c + (s - c - t) / z) - off) / S
    return (src(0, CX, tx, -96), src(SW, CX, tx, -96), src(0, CY, ty, -63), src(SH, CY, ty, -63))


def cover_window():
    """What a BG() cover shows: object-fit cover in a 108vw x 108vh box centred on the screen (spec.py COVER), no zoom."""
    W, H = 1.08 * SW, 1.08 * SH
    c = max(W / 1344, H / 768)
    return (672 - SW / 2 / c, 672 + SW / 2 / c, 384 - SH / 2 / c, 384 + SH / 2 / c)


def _lum(a): return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def _edge_frame(rgb, edge, lo, hi):
    """How deep a drawn frame reaches in from one edge of the picture, over the cross range lo..hi (source px), or None.
    The frame = a paper margin hugging the picture's edge (cream, bright, low colour, at least 6 rows thick, at most PAPER_MAX_RUN), then an ink line
    (rows clearly darker than the margin, at most INK_MAX_RUN thick) just inside it, or an ink line sitting on the picture's edge itself.
    Returns (depth, kind): depth = rows from the edge to the inner side of the frame."""
    a = rgb.astype(float)
    if edge in ('left', 'right'): a = a.transpose(1, 0, 2)
    if edge in ('bottom', 'right'): a = a[::-1]
    sub = a[:, lo:hi]
    lum = _lum(sub); n = sub.shape[0]
    ref = np.median(sub[0:3].reshape(-1, 3), axis=0)
    rl = float(_lum(ref)); chroma = float(ref.max() - ref.min())
    near = np.sqrt(((sub - ref) ** 2).sum(axis=2)) <= 30
    pf = near.mean(axis=1)
    m = 0
    paper = rl >= 205 and chroma <= 50 and ref[0] - ref[2] >= 8       # cream is warm (red above blue); a pale blue sky is not
    if paper:
        while m < n and pf[m] >= MARGIN_UNIFORM: m += 1
        if m < 6 or m > PAPER_MAX_RUN: paper = False
    start = m if paper else 0
    dark_thr = (rl - 100) if paper else INK_LUM
    dark = (lum < dark_thr).mean(axis=1)
    end = start; r = start
    while r < min(n, start + 4) and dark[r] < LINE_FULL: r += 1      # a transition row or two between the margin and the line
    if paper and r < min(n, start + 4):
        e = r
        while e < n and dark[e] >= LINE_FULL: e += 1                 # the whole dark run, however thick
        inside = float(lum[e:e + 8].mean()) if e < n else 255.0
        line_lum = float(lum[r:e].mean())
        if (e - r) <= INK_MAX_RUN and inside - line_lum >= 40: end = e + 1          # a thin line that contrasts with what is inside it: it shows
        else: end = min(n, start + 3)        # a dark sky / night scene (thick run) or a line as dark as the content inside: only the paper margin can show
    elif not paper and r < min(n, start + 4):
        e = r
        while e < n and dark[e] >= LINE_FULL: e += 1
        if (e - r) <= INK_MAX_RUN: end = e + 1
    line = end > start and (paper or start == 0) and (end - start) <= INK_MAX_RUN + 8
    if paper and not line:       # a bare margin is a border only if it ends sharply (a pale sky or a glow fades smoothly)
        nxt = sub[m:m + 3].reshape(-1, 3).mean(axis=0) if m < n else ref
        if float(np.sqrt(((nxt - ref) ** 2).sum())) < 40: return None
    if not paper and not (line and dark[0] >= LINE_FULL and (end - start) <= INK_MAX_RUN): return None
    return (end if line else m), ('paper margin' + (' + ink line' if line else '')) if paper else 'ink line'


class Pic:
    """One background; findings(window) lists the frame edges that show inside a source window."""
    def __init__(self, rgb):
        self.rgb = rgb; self.h, self.w = rgb.shape[:2]
        self._cache = {}

    def frame(self, edge, lo, hi):
        k = (edge, lo, hi)
        if k not in self._cache: self._cache[k] = _edge_frame(self.rgb, edge, lo, hi)
        return self._cache[k]

    def cross(self, edge):
        """The central 60% of the picture along the edge: where the frame is measured (the same for every window, so the sweep is fast)."""
        n = self.w if edge in ('top', 'bottom') else self.h
        return int(n * 0.2), int(n * 0.8)

    def findings(self, win):
        x0, x1, y0, y1 = win
        out = []
        for edge in ('top', 'bottom', 'left', 'right'):
            if edge in ('top', 'bottom'): lo, hi, size = int(max(0, math.ceil(x0))), int(min(self.w, math.floor(x1))), self.h
            else: lo, hi, size = int(max(0, math.ceil(y0))), int(min(self.h, math.floor(y1))), self.w
            if hi - lo < 20: continue
            fr = self.frame(edge, *self.cross(edge))
            if not fr: continue
            depth, kind = fr
            # distance from the picture's edge to the window's edge on this side; the frame shows when the window reaches inside its depth
            reach = {'top': y0, 'bottom': self.h - y1, 'left': x0, 'right': self.w - x1}[edge]
            if reach < depth - 0.5: out.append((edge, kind))
        return out


def load_pic(path):
    im = Image.open(path).convert('RGB')
    if im.size != (1344, 768): im = im.resize((1344, 768))
    return Pic(np.asarray(im))


def needed_zoom(pic, fx, fy, zmax=1.6):
    """Smallest z (from 1.0) at which the window shows no paper margin and no ink line, or None if none up to zmax."""
    z = 1.0
    while z <= zmax + 1e-9:
        if not pic.findings(window(z, fx, fy)): return round(z, 3)
        z += STEP
    return None


def check_paragraph(pic, cam):
    """Returns (findings at the worst zoom, the smallest start zoom that hides them or None, the zoom checked)."""
    z0, z1, fx, fy = cam
    zlow = min(z0, z1)
    found = pic.findings(window(zlow, fx, fy))
    if z0 != zlow: found = sorted(set(found) | set(pic.findings(window(z0, fx, fy))))
    return found, (needed_zoom(pic, fx, fy) if found else None), zlow


def run(folder):
    folder = pathlib.Path(folder)
    spec_path = folder / 'visuals/spec.py'
    if not spec_path.exists(): return [], ['no visuals/spec.py: nothing to check'], 0
    spec = runpy.run_path(str(spec_path)); SPEC = spec['SPEC']
    bgdir = folder / 'visuals/backgrounds'
    cache = {}
    def pic(name):
        if name not in cache:
            f = bgdir / f'{name}.jpg'
            cache[name] = load_pic(f) if f.exists() else None
        return cache[name]
    fails, notes, n = [], [], 0
    for k, p in enumerate(SPEC):
        bg = p.get('bg'); cam = tuple(p.get('cam', DEFAULT_CAM))
        if bg and bg != 'paper' and cam != (1.0, 1.0, 0, 0) and not (cam[0] == cam[1] == 1.0 and cam[2] == 0 == cam[3]):
            im = pic(bg)
            if im is None: notes.append(f'paragraph {k}: background {bg}.jpg not found'); continue
            n += 1
            found, need, zlow = check_paragraph(im, cam)
            if found:
                edges = sorted({e for e, _ in found}); kinds = sorted({kd for _, kd in found})
                fails.append(dict(para=k, bg=bg, edge='+'.join(edges), kind='+'.join(kinds), z0=cam[0], zlow=zlow, need=need))
        seen = set()
        for si, step in enumerate(p.get('steps', [])):
            for o in step:
                big = o.get('big', '') if isinstance(o, dict) else ''
                for name in re.findall(r'bg/([A-Za-z0-9_\-]+)\.jpg', big if isinstance(big, str) else ''):
                    if name.startswith(('cv_', 'ch_')) or name in seen: continue      # chart pictures are drawn inside the frame by charts.py
                    seen.add(name); im = pic(name)
                    if im is None: continue
                    n += 1
                    found = im.findings(cover_window())
                    if found:
                        fails.append(dict(para=k, bg=name, edge='+'.join(sorted({e for e, _ in found})), kind='+'.join(sorted({kd for _, kd in found})),
                                          z0=None, zlow=None, need=None, cover=True, step=si))
    return fails, notes, n


def main(argv):
    if len(argv) < 1: print(__doc__); return 2
    folder = argv[0]
    import scene_seams
    said = scene_seams.not_judged(folder, 'BORDER')
    if said: print(said); return 3      # 3 = not checked
    fails, notes, n = run(folder)
    if '--json' in argv: print(json.dumps(dict(fails=fails, notes=notes, checked=n), indent=1))
    else:
        for f in fails:
            if f.get('cover'):
                print(f"FAIL BORDER paragraph {f['para']} step {f['step']}: cover {f['bg']}: {f['kind']} at the {f['edge']} edge of its fixed crop (a cover has no zoom): redraw or crop the picture without its frame")
            else:
                hide = f"smallest z0 that hides it: {f['need']}" if f['need'] else 'no zoom up to 1.6 hides it: redraw the picture without its frame'
                print(f"FAIL BORDER paragraph {f['para']} bg {f['bg']}: {f['kind']} at the {f['edge']} edge at zoom {f['zlow']} (cam z0 {f['z0']}); {hide}")
        for t in notes: print('NOTE', t)
        print(f"border_check: {n} picture/camera combinations checked, {len(fails)} FAIL"); print('PASS' if not fails else 'FAIL')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
