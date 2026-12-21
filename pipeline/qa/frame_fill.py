#!/usr/bin/env python3
"""FRAME-FILL: how much of each still is bare background, and how empty each card is (R17; PILOT_LESSONS 109 and 110; Albert, 20 Dec 2026).

  python3 pipeline/qa/frame_fill.py VIDEO PACK_DIR [--quiet]

VIDEO     content/<folder> (used for the name in the summary only).
PACK_DIR  what a pictures pack wrote: the stills are found in PACK_DIR/stills/{hook,body}/still_*.jpg, else in PACK_DIR_work/stills (pictures_pack.py's
          default work folder), else PACK_DIR itself (*.jpg named still_*). Contact sheets (early_NN, late_NN) are not read.
Method (1920x1080 still -> grey and colour at 960x540, 16 px blocks):
  * a block is FLAT when at most 8% of its pixels differ from the block's median by more than 12 grey levels (a grid line of the paper page is 1 px of 16
    and so stays flat; text, a drawing or a photo does not).
  * BARE background = flat blocks of the page's own colour (the most common flat colour) that connect to a frame edge through such blocks. A flat sky in
    a drawn scene is counted too, which is right when it is a large plain area.
  * CARD = a rectangular region (at least 0.7 of its box, 6 blocks across, 1.5% to 60% of the frame) of flat blocks of one colour that is not the page, with its text
    holes closed; its EMPTY share is the flat blocks inside its box over all non-page blocks inside it (words or a picture fill a block; a flat fill does not).
FAIL: bare area over FAIL_BARE (45%), or a card with more than FAIL_CARD_EMPTY (40%) empty. WARN: bare over WARN_BARE (30%), or a card over WARN_CARD_EMPTY
(25%) empty. Calibration (20 Dec 2026): the SpaceX v2 stills 'WHO BUYS STARLINK' and 'A ROCKET NEEDS A LOAD' FAIL; the NVIDIA-style drawn scenes with a card on
them (the Buffett pilot v6) pass (tests/test_frame_fill.py; numbers in the summary line).
Exit 1 on any FAIL. Limits: a photo with a large plain sky or wall reads as bare; a card with no border and the page's colour is not seen as a card."""
import json, pathlib, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

BLOCK = 16
FLAT_DEV = 12            # grey levels from the block median
CARD_STD = 2.5           # a card's fill: block grey std at most this (a drawn wall has grain above it)
FRAME_SHARE = 0.85       # share of each side of a card that needs a frame line
INK_DEV = 40             # grey levels from a card's fill that count as ink (words, a picture, a number)
FLAT_SHARE = 0.08        # share of a block's pixels allowed to deviate
FAIL_BARE, WARN_BARE = 0.45, 0.30
FAIL_CARD_EMPTY, WARN_CARD_EMPTY = 0.40, 0.25
CARD_MIN = 0.015         # a card is at least this share of the frame
PANEL_MIN = 0.20         # PANEL-FILL (21 Dec 2026, pictures review r13 finding 7): a light paper or white document panel is at least this share of the frame
FAIL_PANEL_BARE, WARN_PANEL_BARE = 0.50, 0.40    # the largest empty rectangle inside such a panel, as a share of the panel's box

def _empty(g, fill, xs, ys):
    """Empty share of a card whose flat fill has grey level `fill` and whose block box is xs x ys: 1 - (the box around everything inside that is not the fill) / (the card box).
    Words pinned to a corner of a big card leave most of the box outside that ink box; a card sized to its words leaves only its padding."""
    x0, x1, y0, y1 = xs.start * BLOCK, xs.stop * BLOCK, ys.start * BLOCK, ys.stop * BLOCK
    box = g[y0:y1, x0:x1]; ink = np.abs(box - fill) > INK_DEV
    if ink.sum() < 20: return 1.0
    r, c = np.where(ink.any(axis=1))[0], np.where(ink.any(axis=0))[0]
    return float(1 - ((r[-1] - r[0] + 1) * (c[-1] - c[0] + 1)) / box.size)

def _framed(g, fill, xs, ys):
    """A card has a frame: just outside its flat fill (1 to 18 px) at least FRAME_SHARE of each side differs from the fill by INK_DEV or more (a border, a shadow, a text edge).
    A plain wall or sky in a drawn scene fades into what is next to it and fails this."""
    x0, x1, y0, y1 = xs.start * BLOCK, xs.stop * BLOCK, ys.start * BLOCK, ys.stop * BLOCK
    out = []
    for d in range(1, BLOCK + 3):
        a, b, c, e = y0 - d, y1 + d - 1, x0 - d, x1 + d - 1
        if a < 0 or c < 0 or b >= g.shape[0] or e >= g.shape[1]: continue
        out.append((np.abs(g[a, x0:x1] - fill) > INK_DEV, np.abs(g[b, x0:x1] - fill) > INK_DEV, np.abs(g[y0:y1, c] - fill) > INK_DEV, np.abs(g[y0:y1, e] - fill) > INK_DEV))
    if not out: return True      # the card touches the frame edge: its frame is the picture's edge
    return all(max(o[k].mean() for o in out) >= FRAME_SHARE for k in range(4))

def _max_rect(m):
    """Area (in blocks) of the largest all-True axis-aligned rectangle in a boolean grid."""
    H, W = m.shape; h = np.zeros(W, int); best = 0
    for y in range(H):
        h = np.where(m[y], h + 1, 0); st = []
        for x in range(W + 1):
            cur = h[x] if x < W else 0; start = x
            while st and st[-1][1] >= cur:
                s0, hh = st.pop(); best = max(best, hh * (x - s0)); start = s0
            st.append((start, cur))
    return best

def panel_bare(img):
    """-> [(x0, y0, x1, y1, empty)] for every light flat panel (white document card, paper chart panel) of at least PANEL_MIN of the frame: `empty` = the largest rectangle of
    flat light blocks inside its box / the box. Words, bars, numbers and drawings break flat blocks, so only a real blank area counts; the thin gaps between lines do not."""
    if not isinstance(img, Image.Image): img = Image.open(img)
    im = img.convert('RGB').resize((960, 540), Image.BILINEAR); g = np.asarray(im).astype(np.int16).mean(axis=2)
    H, W = 540 // BLOCK, 960 // BLOCK
    gb = g[:H * BLOCK, :W * BLOCK].reshape(H, BLOCK, W, BLOCK).transpose(0, 2, 1, 3).reshape(H, W, -1)
    med = np.median(gb, axis=2)
    cand = ((np.abs(gb - med[..., None]) > FLAT_DEV).mean(axis=2) <= 0.02) & (gb.std(axis=2) <= 3) & (med >= 225)
    lab, n = ndimage.label(ndimage.binary_closing(cand, np.ones((3, 3)), iterations=2)); out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        ys, xs = sl; box = (ys.stop - ys.start) * (xs.stop - xs.start)
        if box < PANEL_MIN * H * W or min(ys.stop - ys.start, xs.stop - xs.start) < 8: continue
        out.append((xs.start * BLOCK * 2, ys.start * BLOCK * 2, xs.stop * BLOCK * 2, ys.stop * BLOCK * 2, float(_max_rect(cand[sl] & (lab[sl] == i)) / box)))
    return out

def analyse(img):
    """-> dict(bare, cards=[(x0, y0, x1, y1, empty)], flat) for a PIL image or an array path."""
    if not isinstance(img, Image.Image): img = Image.open(img)
    im = img.convert('RGB').resize((960, 540), Image.BILINEAR)
    rgb = np.asarray(im).astype(np.int16); g = rgb.mean(axis=2)
    H, W = 540 // BLOCK, 960 // BLOCK
    gb = g[:H * BLOCK, :W * BLOCK].reshape(H, BLOCK, W, BLOCK).transpose(0, 2, 1, 3).reshape(H, W, -1)
    med = np.median(gb, axis=2, keepdims=True)
    flat = ((np.abs(gb - med) > FLAT_DEV).mean(axis=2) <= FLAT_SHARE)
    cb = rgb[:H * BLOCK, :W * BLOCK].reshape(H, BLOCK, W, BLOCK, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, -1, 3)
    col = np.median(cb, axis=2)                                     # block colour
    q = (col // 24).astype(int); key = q[..., 0] * 100 + q[..., 1] * 10 + q[..., 2]
    bare = np.zeros_like(flat)
    if flat.any():
        vals, cnt = np.unique(key[flat], return_counts=True); page = vals[cnt.argmax()]
        pc = col[flat & (key == page)].mean(axis=0)
        same = flat & (np.abs(col - pc).max(axis=2) <= 24)
        lab, n = ndimage.label(same)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        bare = np.isin(lab, list(edge))
    # cards: a big, rectangular, flat-filled region that is not the page (a white / yellow / black fill), with its text holes closed; its box is the card
    cand = flat & ~bare & (gb.std(axis=2) <= CARD_STD); cards = []   # a card's fill is digital-flat; a wall in a drawn scene has paper grain
    left = cand.copy()
    for _ in range(6):
        if left.sum() < 6: break
        vals, cnt = np.unique(key[left], return_counts=True); c0 = col[left & (key == vals[cnt.argmax()])].mean(axis=0)
        cls = left & (np.abs(col - c0).max(axis=2) <= 24); left &= ~cls
        closed = ndimage.binary_fill_holes(ndimage.binary_closing(cls, structure=np.ones((3, 3)), iterations=2))
        lab, n = ndimage.label(closed)
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            ys, xs = sl; h, w = ys.stop - ys.start, xs.stop - xs.start; box = h * w
            if box < CARD_MIN * H * W or box > 0.6 * H * W or min(h, w) < 6: continue    # a full-frame scene is not a card
            if (lab[sl] == i).sum() / box < 0.7: continue                                  # not a rectangle
            if not _framed(g, c0.mean(), xs, ys): continue                                # a plain wall or sky has no frame line
            empty = _empty(g, c0.mean(), xs, ys)
            cards.append((xs.start * BLOCK * 2, ys.start * BLOCK * 2, xs.stop * BLOCK * 2, ys.stop * BLOCK * 2, float(empty)))
    return dict(bare=float(bare.mean()), flat=float(flat.mean()), cards=cards, panels=panel_bare(img))

def verdict(r):
    """-> ('FAIL'|'WARN'|'PASS', [reasons])"""
    why, lvl = [], 'PASS'
    if r['bare'] > FAIL_BARE: lvl = 'FAIL'; why.append(f"{r['bare']:.0%} of the frame is bare background (over {FAIL_BARE:.0%})")
    elif r['bare'] > WARN_BARE: lvl = 'WARN'; why.append(f"{r['bare']:.0%} bare background (over {WARN_BARE:.0%})")
    for x0, y0, x1, y1, e in r['cards']:
        if e > FAIL_CARD_EMPTY: lvl = 'FAIL'; why.append(f'a card at ({x0},{y0}) is {e:.0%} empty (over {FAIL_CARD_EMPTY:.0%})')
        elif e > WARN_CARD_EMPTY and lvl != 'FAIL': lvl = 'WARN'; why.append(f'a card at ({x0},{y0}) is {e:.0%} empty (over {WARN_CARD_EMPTY:.0%})')
    for x0, y0, x1, y1, e in r.get('panels', []):
        if e >= FAIL_PANEL_BARE: lvl = 'FAIL'; why.append(f'a paper panel at ({x0},{y0}) has an empty area of {e:.0%} of its size (over {FAIL_PANEL_BARE:.0%}; centre it and size it to its words)')
        elif e >= WARN_PANEL_BARE and lvl != 'FAIL': lvl = 'WARN'; why.append(f'a paper panel at ({x0},{y0}) has an empty area of {e:.0%} of its size (over {WARN_PANEL_BARE:.0%})')
    return lvl, why

def find_stills(pack):
    pack = pathlib.Path(pack)
    for d in (pack / 'stills', pack.parent / (pack.name + '_work') / 'stills'):
        fs = sorted(d.glob('*/still_*.jpg')) + sorted(d.glob('still_*.jpg'))
        if fs: return fs
    return sorted(pack.glob('still_*.jpg'))

def tkey(f):
    m = re.search(r'still_([\d.]+)\.jpg', f.name); return (f.parent.name != 'hook', float(m.group(1)) if m else 0)

def run(video, pack, quiet=False):
    """-> (n_fail, n_warn, n_stills, lines). A pack with no stills is a FAIL (nothing was checked)."""
    fs = sorted(find_stills(pack), key=tkey)
    # (20 Dec 2026) body stills after the narration ends show the engine's end card, which is judged by the pictures review, not here (as final_check skips it)
    try:
        rows = json.loads((pathlib.Path(video) / 'voice/sentences.json').read_text()); end = max(float(r['t0']) + float(r['dur']) for r in rows if 't0' in r) + 0.3
        fs = [x for x in fs if not (tkey(x)[0] and tkey(x)[1] > end)]
    except Exception: pass
    if not fs: return 1, 0, 0, [f'FAIL FRAME-FILL: no stills found under {pack}']
    lines, nf, nw = [], 0, 0
    for f in fs:
        r = analyse(f); lvl, why = verdict(r)
        nf += lvl == 'FAIL'; nw += lvl == 'WARN'
        if lvl != 'PASS' or not quiet:
            lines.append(f"{lvl} FRAME-FILL {f.parent.name}/{f.stem[6:]}s: bare {r['bare']:.0%}, cards {len(r['cards'])}" + (' ; ' + '; '.join(why) if why else ''))
    lines.append(f'FRAME-FILL: {"FAIL" if nf else "PASS"}: {len(fs)} stills, {nf} FAIL, {nw} WARN (bare over {FAIL_BARE:.0%} a card over {FAIL_CARD_EMPTY:.0%} empty or a paper panel with a {FAIL_PANEL_BARE:.0%} blank rectangle fails; R17, PILOT_LESSONS 109)')
    return nf, nw, len(fs), lines

def main(a):
    quiet = '--quiet' in a; pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 2: sys.exit(__doc__)
    nf, nw, n, lines = run(pos[0], pos[1], quiet)
    print('\n'.join(lines)); sys.exit(1 if nf else 0)

if __name__ == '__main__': main(sys.argv[1:])

# Holds PILOT_LESSONS 133 (channel/PILOT_LESSONS.md row 133, pictures review r13, 20 Dec 2026): the panel-fill measure is that lesson's check.
