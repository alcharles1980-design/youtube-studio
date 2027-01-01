#!/usr/bin/env python3
"""Free repairs to made pictures (art-director, 30 Dec 2026): a crop or a paint-out where that solves a fault, so nothing is re-ordered.
  python3 content/2026-12-30-anthropic/visuals/retouch.py
Runs on the pictures as MADE (checked by their sha256; an already repaired or re-made picture is skipped), rewrites them in
visuals/backgrounds/. After it, `python3 pipeline/imagery/media_sync.py push content/2026-12-30-anthropic` stores the repaired files."""
import hashlib, pathlib, sys
import cv2, numpy as np

BG = pathlib.Path(__file__).resolve().parent / 'backgrounds'
W, H = 1920, 1088
RNG = np.random.default_rng(7)

def crop(im, box):                       # box = x0, y0, x1, y1 (close to 16:9); scaled back to full size
    x0, y0, x1, y1 = box
    return cv2.resize(im[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_LANCZOS4)

def marks(im, boxes, test, grow=5, radius=6):
    """paint out small marks (lettering, numbers) inside boxes; test(patch_bgr, grey, local_median) -> bool mask of the marks"""
    grey = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); med = cv2.medianBlur(grey, 41); mask = np.zeros(grey.shape, np.uint8)
    for x0, y0, x1, y1 in boxes:
        mask[y0:y1, x0:x1] = test(im[y0:y1, x0:x1], grey[y0:y1, x0:x1].astype(int), med[y0:y1, x0:x1].astype(int)).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((grow, grow), np.uint8))
    return cv2.inpaint(im, mask, radius, cv2.INPAINT_TELEA)

def flat_rows(im, x0, y0, x1, y1, grain_from):
    """a flat surface between columns x0 and x1: each row runs from the colour left of it to the colour right of it"""
    out = im.astype(np.float32).copy()
    left = cv2.GaussianBlur(out[y0:y1, x0 - 12:x0].mean(axis=1, keepdims=True), (1, 31), 0)
    right = cv2.GaussianBlur(out[y0:y1, x1:x1 + 12].mean(axis=1, keepdims=True), (1, 31), 0)
    t = np.linspace(0, 1, x1 - x0, dtype=np.float32)[None, :, None]
    fill = left * (1 - t) + right * t
    gx0, gy0, gx1, gy1 = grain_from; p = im[gy0:gy1, gx0:gx1].astype(np.float32); g = p - cv2.GaussianBlur(p, (0, 0), 3)
    fill += np.tile(g, ((y1 - y0) // g.shape[0] + 1, (x1 - x0) // g.shape[1] + 1, 1))[:y1 - y0, :x1 - x0]
    out[y0:y1, x0:x1] = fill
    return np.clip(out, 0, 255).astype(np.uint8)

def paste(canvas, piece, x, y, feather):
    h, w = piece.shape[:2]
    a = np.zeros((h, w), np.float32); a[feather:h - feather, feather:w - feather] = 1
    a = cv2.GaussianBlur(a, (0, 0), feather / 2.2)[..., None]
    canvas[y:y + h, x:x + w] = (piece * a + canvas[y:y + h, x:x + w] * (1 - a)).astype(np.uint8)

def tiled(patch):                        # a background made of one plain patch, mirrored so no seam shows
    t = np.vstack([patch, patch[::-1]]); t = np.hstack([t, t[:, ::-1]])
    return np.tile(t, (H // t.shape[0] + 1, W // t.shape[1] + 1, 1))[:H, :W].copy()

# ---- one function a picture ----
def seven_envelopes(im):                 # six envelopes where the voice says all seven founders
    cut = [(76, 92, 654, 524), (686, 92, 1264, 524), (1294, 92, 1872, 524), (76, 532, 654, 964)]
    env = [cv2.resize(im[y0:y1, x0:x1], (440, 329), interpolation=cv2.INTER_AREA) for x0, y0, x1, y1 in cut]
    out = tiled(im[4:80, 0:960])
    for i in range(7):
        col, row = (i, 0) if i < 4 else (i - 4, 1)
        paste(out, env[i % 4], 46 + col * 462 + (231 if row else 0), 190 + row * 372, 6)
    return out

def seven_keys(im):                      # six keys where the same seven founders' shares are meant
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    gold = (hsv[..., 0] > 8) & (hsv[..., 0] < 40) & (hsv[..., 1] > 90) & (hsv[..., 2] > 50)
    iron = (hsv[..., 2] < 140) & ((hsv[..., 1] < 140) | (hsv[..., 0] < 45))          # the dull hooks and rings
    near = np.zeros(gold.shape, bool)
    for c in (222, 528, 816, 1094, 1402, 1716): near[60:330, c - 50:c + 40] = True
    obj = cv2.morphologyEx((gold | (iron & near)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    obj = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    obj[:60] = 0; obj[900:] = 0
    obj = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), 1.6)
    out = tiled(im[905:1085, 0:1920]).astype(np.float32)
    centres = (222, 528, 816, 1094, 1402, 1716)
    for i, k in enumerate((0, 1, 2, 3, 4, 5, 1)):
        c, x = centres[k], 137 + i * 274
        a = obj[:, c - 130:c + 130][..., None]
        shade = cv2.GaussianBlur(np.roll(a[..., 0], (14, -16), (0, 1)), (0, 0), 7)[..., None]
        part = out[:, x - 130:x + 130] * (1 - 0.45 * shade)
        out[:, x - 130:x + 130] = part * (1 - a) + im[:, c - 130:c + 130] * a
    return np.clip(out, 0, 255).astype(np.uint8)

def seven_crates(im):                    # ten crates where the voice says seven suppliers: three top crates come off
    out = im.copy(); wall = np.median(im[196:250].astype(np.float32), axis=0, keepdims=True)
    for x0, x1 in ((34, 436), (826, 1176), (1524, 1910)):
        h = 596 - 254; fill = np.repeat(wall[:, x0:x1], h, axis=0) + RNG.normal(0, 2.2, (h, x1 - x0, 1))
        out[254:596, x0:x1] = np.clip(fill, 0, 255).astype(np.uint8)
    return out

def seven_pouches(im):                   # eight pouches, seven founders: the top right one becomes plain ground (a curve fitted to the ground of this picture)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    green = (hsv[..., 0] > 60) & (hsv[..., 0] < 95) & (hsv[..., 1] > 140)
    solid = cv2.morphologyEx((~green).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    near = cv2.dilate(solid, np.ones((61, 61), np.uint8)) == 0                                   # ground well away from any pouch or shadow
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = gx / W, gy / H
    terms = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], axis=-1)
    coef = np.linalg.lstsq(terms[near][::23], im[near][::23].astype(np.float32), rcond=None)[0]
    ground = terms @ coef
    p = im[20:150, 20:420].astype(np.float32); g = p - cv2.GaussianBlur(p, (0, 0), 3)
    ground += np.tile(g, (H // g.shape[0] + 1, W // g.shape[1] + 1, 1))[:H, :W]
    mask = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(mask, [np.array([(1550, 190), (1920, 190), (1920, 730), (1745, 730), (1668, 640), (1590, 556), (1550, 536)], np.int32)], 255)
    soft = cv2.GaussianBlur(mask, (0, 0), 7).astype(np.float32)[..., None] / 255
    soft = np.maximum(soft, (cv2.erode(mask, np.ones((5, 5), np.uint8)) > 0).astype(np.float32)[..., None])
    return np.clip(im * (1 - soft) + ground * soft, 0, 255).astype(np.uint8)

def seven_pens(im):                      # nine pens where the voice says all seven founders signed
    return flat_rows(im, 1425, 150, 1800, 1000, (1800, 200, 1880, 1000))

def blank_cheque(im):
    dark = lambda p, g, m: g < 175
    im = marks(im, [(540, 185, 935, 345)], lambda p, g, m: g < m - 10, grow=9)
    return marks(im, [(470, 322, 595, 380), (1310, 390, 1610, 488), (270, 478, 500, 562), (1270, 515, 1540, 628), (890, 665, 1060, 735)], dark, grow=7)

def blank_cheques(im):
    dark = lambda p, g, m: g < m - 13
    return marks(im, [(470, 185, 625, 265), (180, 365, 260, 420), (0, 465, 135, 545), (1405, 505, 1665, 645), (1125, 675, 1425, 850),
                      (955, 795, 1255, 975), (1525, 415, 1800, 540), (1745, 195, 1920, 305), (470, 0, 640, 60)], dark, grow=9)

def plain_gauge(im):                     # the dial keeps its ticks and needle; the nonsense numbers go
    def dark(p, g, m): return (g < 185) & ~((p[..., 2].astype(int) - p[..., 1].astype(int)) > 25)
    return marks(im, [(240, 285, 352, 395), (480, 178, 596, 282), (740, 236, 808, 338), (898, 396, 958, 494), (918, 616, 978, 714),
                      (766, 806, 882, 914), (272, 818, 332, 915), (148, 516, 206, 618), (472, 736, 652, 802), (532, 840, 602, 916)], dark, grow=7)

def plain_ruler(im):
    return marks(im, [(62, 494, 1920, 534)], lambda p, g, m: g < m - 22, grow=5, radius=4)

def plain_beaker(im):
    return marks(im, [(505, 490, 770, 895), (505, 270, 690, 420)], lambda p, g, m: g > m + 9, grow=7)

def plain_lens(im):
    light = lambda p, g, m: g > m + 22
    return marks(im, [(1125, 200, 1285, 650), (1590, 530, 1690, 596), (1500, 205, 1595, 285), (1575, 350, 1660, 430), (1125, 750, 1225, 905)], light, grow=5)

def plain_robots(im):
    every = lambda p, g, m: np.ones(g.shape, bool)
    return marks(im, [(636, 262, 712, 312), (1148, 190, 1228, 238), (330, 966, 392, 1008), (1514, 944, 1588, 990)], every, grow=3, radius=9)

def plain_bib(im):
    return marks(im, [(1172, 396, 1312, 462), (1122, 420, 1204, 478)], lambda p, g, m: (g < 140) | (np.abs(p[..., 0].astype(int) - p[..., 2].astype(int)) < 12) & (g < 190), grow=5, radius=5)

# ---- repairs of the 24 pictures made again (30 Dec 2026, second look) ----
def blank_faces(discs):                  # coins: the head and the digits go; the face becomes the coin's own plain shading (rim kept)
    def fn(im):
        out = im.astype(np.float32).copy(); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
        for i, (cx, cy, rx, ry, above) in enumerate(discs):
            m = ((gx - cx) / rx) ** 2 + ((gy - cy) / ry) ** 2 <= 1
            for ax, ay, ar in above: m &= (gx - ax) ** 2 + (gy - ay) ** 2 > ar * ar
            X, Y = (gx - cx) / rx, (gy - cy) / ry
            T = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], axis=-1)
            keep = m.copy()
            for _ in range(4):
                coef = np.linalg.lstsq(T[keep][::7], out[keep][::7], rcond=None)[0]; fit = T @ coef
                err = np.abs(out - fit).sum(axis=2); keep = m & (err <= np.percentile(err[m], 65))
            grain = out - cv2.GaussianBlur(out, (0, 0), 3)
            soft_grain = cv2.GaussianBlur(np.clip(grain, -9, 9), (0, 0), 1.0)
            noise = cv2.GaussianBlur(RNG.normal(0, 9, (H, W)).astype(np.float32), (0, 0), 1.4)[..., None]
            fill = fit + noise + 0 * soft_grain
            a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None] * m[..., None]
            out = out * (1 - a) + fill * a
        return np.clip(out, 0, 255).astype(np.uint8)
    return fn

def soften(poly, sigma):                 # garbled print (banknote numbers, a newspaper's top fold) goes out of focus
    def fn(im):
        m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
        a = cv2.GaussianBlur(m, (0, 0), 8).astype(np.float32)[..., None] / 255
        return np.clip(im * (1 - a) + cv2.GaussianBlur(im, (0, 0), sigma) * a, 0, 255).astype(np.uint8)
    return fn

def two_lengths(im):                     # one strip where the voice says half: cut it into two equal lengths
    out = im.astype(np.float32).copy(); x0, x1, y0, y1 = 906, 990, 325, 775
    t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    top = out[y0 - 10:y0, x0:x1].mean(axis=0, keepdims=True); bot = out[y1:y1 + 10, x0:x1].mean(axis=0, keepdims=True)
    fill = top * (1 - t) + bot * t
    p = im[100:260, 300:620].astype(np.float32); g = p - cv2.GaussianBlur(p, (0, 0), 3)
    fill += np.tile(g, (4, 1, 1))[:y1 - y0, :x1 - x0]
    out[y0:y1, x0:x1] = fill
    for k in range(14):                  # a little shadow beside the left length's new edge, as on its other edges
        out[352:752, x0 + k] *= 1 - 0.28 * (1 - k / 14)
    return np.clip(out, 0, 255).astype(np.uint8)

def one_sand_timer(im):                  # two sand timers, one lying: the lying one is painted out with the ground beside it
    out = im.copy(); x0, x1, y0, y1 = 520, 924, 590, 884
    xx, yy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    xs = 2 * x0 - xx                                           # mirrored, and shifted down the slope of the seat so its edge stays one straight line
    src = cv2.remap(im, xs, yy + 0.0507 * (xx - xs), cv2.INTER_LINEAR)
    m = np.zeros((y1 - y0, x1 - x0), np.float32); m[8:-4, 12:] = 1
    m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    out[y0:y1, x0:x1] = (src * m + out[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
    axis, d, y0, y1 = 1038, 150, 560, 806                      # the standing glass is symmetric: its clear right half is mirrored over the left
    a = np.ones((y1 - y0, d), np.float32); a[:6] = 0; a[-6:] = 0; a[:, :8] = 0
    a = cv2.GaussianBlur(a, (0, 0), 3)[..., None]
    mirror = cv2.flip(out[y0:y1, axis:axis + d], 1)
    out[y0:y1, axis - d:axis] = (mirror * a + out[y0:y1, axis - d:axis] * (1 - a)).astype(np.uint8)
    return out

def plain_bars(im):                      # garbled stamps on the bars: each is filled with the plain shading of its own top face (a curve fitted to the face)
    faces = [([(712, 190), (915, 66), (1495, 352), (1312, 492)], [(895, 140, 1078, 262), (1175, 288, 1362, 412)]),
             ([(578, 396), (756, 286), (1224, 546), (1054, 656)], [(730, 350, 900, 466), (940, 472, 1112, 588)]),
             ([(230, 492), (668, 236), (690, 300), (470, 590)], [(410, 420, 545, 520)]),
             ([(975, 850), (1335, 722), (1405, 750), (1060, 932)], [(1110, 818, 1232, 898)])]
    out = im.astype(np.float32).copy(); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = gx / W, gy / H
    T = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], axis=-1)
    for poly, boxes in faces:
        face = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(face, [np.array(poly, np.int32)], 255)
        holes = np.zeros_like(face)
        for x0, y0, x1, y1 in boxes: holes[y0:y1, x0:x1] = 255
        keep = (face > 0) & (holes == 0)
        coef = np.linalg.lstsq(T[keep][::5], out[keep][::5], rcond=None)[0]; fit = T @ coef
        fit += cv2.GaussianBlur(RNG.normal(0, 5, (H, W)).astype(np.float32), (0, 0), 1.0)[..., None]
        hole = cv2.bitwise_and(holes, cv2.erode(face, np.ones((3, 3), np.uint8)))
        a = (cv2.GaussianBlur(hole, (0, 0), 6).astype(np.float32) / 255 * (face > 0))[..., None]
        out = out * (1 - a) + fit * a
    return np.clip(out, 0, 255).astype(np.uint8)

def no_bars(im):                         # two black bars on the page read as blacked-out names, and the clouds are only not named (c290): a plain page
    out = im.astype(np.float32).copy(); y0, y1, x0, x1 = 622, 798, 308, 1599
    top = cv2.GaussianBlur(out[y0 - 8:y0, x0:x1].mean(axis=0, keepdims=True), (31, 1), 0)
    bot = cv2.GaussianBlur(out[y1:y1 + 8, x0:x1].mean(axis=0, keepdims=True), (31, 1), 0)
    t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    p = im[300:480, 500:1400].astype(np.float32); g = p - cv2.GaussianBlur(p, (0, 0), 3)
    out[y0:y1, x0:x1] = top * (1 - t) + bot * t + np.tile(g, (1, 2, 1))[:y1 - y0, :x1 - x0]
    return np.clip(out, 0, 255).astype(np.uint8)

def no_maker(im):                        # a maker's name on the earcup: invented lettering, painted out
    return marks(im, [(634, 784, 672, 838)], lambda p, g, m: g < m - 14, grow=5, radius=4)

EDITS = {
    'p17_02': ('2291fd317d9c9b96', no_maker),
    'p11_03': ('97c9d239eff12384', no_bars),
    'p06_03': ('e1d38538a823ea1e', lambda im: crop(im, (0, 0, 1795, 1018))),          # a red sign with lettering at the bottom edge
    'p09_05': ('a41027ca678adf7a', lambda im: crop(im, (62, 70, 1858, 1088))),        # shop signs with lettering at the top edge
    'p42_04': ('d708ff3945a68d35', lambda im: crop(im, (0, 62, 1452, 885))),          # five flags where the voice says four states
    'p24_01': ('db012cb40ff9391f', lambda im: crop(im, (300, 110, 1900, 1017))),  # near-copy of another portrait (near_copy.py): framed closer
    'p51_03': ('5d330d074c7ce9d8', lambda im: crop(im, (250, 60, 1670, 865))),  # near-copy of the first portrait: framed closer
    'p41_05': ('1332c5e378fc5834', lambda im: crop(im, (560, 300, 1700, 946))),  # near-copy by hash: framed on the tear
    'p09_04': ('f9c6b78c54159285', lambda im: cv2.flip(im, 1)),  # near-copy by hash: mirrored
    'p03_02': ('a634ff008f36cb0c', lambda im: cv2.flip(im, 1)),  # near-copy by hash with the keys: mirrored (no lettering)
    'p41_02': ('d48cd9c0364d2099', lambda im: crop(im, (432, 222, 1920, 1059))),        # six suitcases where the voice says the five biggest customers
    'p27_01': ('1d79d72d85d23080', seven_pens),
    'p48_06': ('1d05c7e6b939199d', seven_pouches),
    'p32_09': ('c077de926ecfe487', seven_crates),
    'p34_08': ('c464c15b6b87ef5a', seven_envelopes),
    'p34_09': ('7a25760c700b6dfb', lambda im: crop(seven_keys(im), (0, 40, 1760, 1037))),
    'p31_04': ('cdc8ec3063308172', lambda im: crop(im, (0, 0, 1064, 603))),   # the voice says receipt; the roll read as masking tape
    'p16_01': ('6c965b464acf69ee', blank_cheque),
    'p17_07': ('ecb3c677a4c37498', blank_cheques),
    'p29_01': ('a08f3c404e66849e', plain_ruler),
    'p40_02': ('37c91ae2b1192111', plain_lens),
    'p42_06': ('406387f2f1ee326a', plain_robots),
    'p17_03': ('3e517371ec044b43', plain_bib),
    'p02_01': ('af5583d9de22301e', blank_faces([(1097, 545, 250, 250, [])])),
    'p03_05': ('44e3a9b4b30f3c41', blank_faces([(463, 579, 224, 224, [(912, 560, 272), (1406, 564, 272)]), (912, 562, 224, 224, [(1406, 564, 272)]), (1406, 564, 228, 228, [])])),
    'p48_04': ('82d7d35f0a81a174', blank_faces([(985, 647, 92, 56, [])])),
    'p06_06': ('e56fadb4bae8f728', soften([(590, 650), (1330, 450), (1650, 640), (880, 940)], 6)),
    'p14_02': ('1bda531ea0f285cc', soften([(540, 80), (1180, 80), (1180, 215), (540, 215)], 5)),
    'p26_08': ('63317879de6373ab', two_lengths),
    'p25_03': ('b12e7cb66d7032ea', one_sand_timer),
    'p46_03': ('e4d35fc99cacc84d', plain_bars),
}

# ---- third look: faults found on the built pages (early look, 30 Dec 2026); each runs once, on the picture as it stood then ----
def ticker_screens(im):                  # three blank colour billboards read as placeholders: they become dark screens with rows of ticker lights (no lettering, no line, no trend)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    zone = np.zeros(im.shape[:2], bool); zone[60:735, 160:1795] = True
    lit = zone & (hsv[..., 2] > 170) & ((hsv[..., 1] > 110) | ((hsv[..., 2] > 225) & (hsv[..., 1] < 75) & (np.indices(im.shape[:2])[1] > 1230)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(lit.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    mask = np.zeros(im.shape[:2], np.uint8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 6000: mask[lab == i] = 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    screen = np.zeros_like(im); screen[:] = (38, 24, 14)
    cols = [(120, 210, 70), (230, 230, 235), (60, 190, 255)]
    for y in range(70, 735, 46):
        x = 160 + int(RNG.integers(0, 40))
        while x < 1795:
            w = int(RNG.integers(14, 64)); c = cols[int(RNG.integers(0, 3))]
            cv2.rectangle(screen, (x, y), (x + w, y + 16), c, -1); x += w + int(RNG.integers(12, 34))
    a = (cv2.GaussianBlur(mask, (0, 0), 1.5).astype(np.float32) / 255)[..., None]
    return np.clip(im * (1 - a) + cv2.GaussianBlur(screen, (0, 0), 1.0) * a, 0, 255).astype(np.uint8)

def chalk_stacks(im):                    # a blank black slab read as nothing: chalk boxes stacked higher and higher ("how did the promises get this big?")
    chalk = np.zeros(im.shape[:2], np.uint8)
    for col, n in enumerate((1, 2, 4, 7)):
        x = 700 + col * 190
        for k in range(n):
            y = 800 - k * 90
            j = lambda: int(RNG.integers(-4, 5))
            pts = np.array([(x + j(), y + j()), (x + 140 + j(), y + j()), (x + 140 + j(), y - 76 + j()), (x + j(), y - 76 + j())], np.int32)
            cv2.polylines(chalk, [pts], True, 255, 7, cv2.LINE_AA); cv2.line(chalk, (x + 70, y - 76), (x + 70, y - 46), 255, 6, cv2.LINE_AA)
    grain = np.clip(RNG.normal(0.82, 0.22, chalk.shape), 0.25, 1).astype(np.float32)
    a = (chalk.astype(np.float32) / 255 * grain)[..., None]
    return np.clip(im * (1 - a) + np.array((222, 228, 232), np.float32) * a, 0, 255).astype(np.uint8)

def honest_dice(im):                     # impossible dice (one number on two or three faces): pips painted out so each die shows three different faces (5, 3, 1 and 5, 4, 1)
    hole = np.zeros(im.shape[:2], np.uint8)
    for x, y in ((450, 530), (300, 640), (630, 536), (820, 444), (640, 750), (822, 660), (1370, 590), (1550, 496), (1360, 812), (1550, 706)):
        cv2.ellipse(hole, (x, y), (60, 68), 0, 0, 360, 255, -1)
    body = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); felt = ((body[..., 0] > 45) & (body[..., 0] < 95) & (body[..., 1] > 130) & (body[..., 2] > 75)).astype(np.uint8)
    felt = cv2.morphologyEx(felt, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    hole[cv2.dilate(felt, np.ones((5, 5), np.uint8)) > 0] = 0          # the felt round the die is left as it is
    out = cv2.inpaint(im, hole, 4, cv2.INPAINT_NS)
    soft = cv2.GaussianBlur(out, (0, 0), 6); a = (cv2.GaussianBlur(hole, (0, 0), 5).astype(np.float32) / 255)[..., None]
    grain = RNG.normal(0, 2.2, im.shape[:2]).astype(np.float32)[..., None]
    return np.clip(out * (1 - a) + (soft + grain) * a, 0, 255).astype(np.uint8)

def nozzle_no_bell(im):                  # a bell joined to rocket nozzles: the engine bell on its stand is cut out and set alone before the plain wall
    mask = np.zeros(im.shape[:2], np.uint8); bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.setRNGSeed(7); cv2.grabCut(im, mask, (40, 320, 540, 440), bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    a = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.float32)
    a[:, 500:] = 0                                              # nothing right of the engine's neck: the bell began there
    ys, xs = np.nonzero(a); x, y, w, h = xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    strip = im[:, 1755:1915]; wall = np.tile(np.hstack([strip[:, ::-1], strip]), (1, 7, 1))[:, :W].copy()
    s = 1.7; obj = cv2.resize(im[y:y + h, x:x + w], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    al = cv2.GaussianBlur(cv2.resize(a[y:y + h, x:x + w], (obj.shape[1], obj.shape[0])), (0, 0), 1.5)[..., None]
    hh, ww = obj.shape[:2]; px, py = (W - ww) // 2, max(0, (H - hh) // 2)
    hh = min(hh, H - py)
    fx, fy = px + ww - 6, int(py + (545 - y) * s)                # the neck: a flange, and a steel stand under it
    for dx in (-150, 110):
        cv2.line(wall, (fx - 20, fy + 40), (fx + dx, 1040), (96, 98, 100), 30, cv2.LINE_AA); cv2.line(wall, (fx - 26, fy + 40), (fx + dx - 6, 1040), (168, 170, 172), 8, cv2.LINE_AA)
    cv2.line(wall, (fx - 115, 890), (fx + 85, 890), (96, 98, 100), 20, cv2.LINE_AA)
    cv2.ellipse(wall, (fx, fy), (38, 150), 0, 0, 360, (52, 56, 62), -1, cv2.LINE_AA); cv2.ellipse(wall, (fx + 8, fy), (24, 128), 0, 0, 360, (104, 108, 114), -1, cv2.LINE_AA)
    reg = wall[py:py + hh, px:px + ww].astype(np.float32)
    wall[py:py + hh, px:px + ww] = (reg * (1 - al[:hh]) + obj[:hh] * al[:hh]).astype(np.uint8)
    return crop(wall, (64, 72, 1856, 1080))

def pad_no_rocket(im):                   # an invented rocket stood for SpaceX: it is painted out; a launch tower on flat marsh is left
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    mask = np.zeros(im.shape[:2], np.uint8); mask[150:1088, 975:1115] = 255
    white = np.zeros_like(mask); white[(hsv[..., 2] > 150) & (hsv[..., 1] < 80)] = 255
    hole = cv2.bitwise_and(mask, cv2.dilate(white, np.ones((9, 9), np.uint8)))
    cv2.rectangle(hole, (990, 160), (1100, 1000), 255, -1)
    out = im.copy()
    sky = im[:, 1180:1300]                                     # the clear sky and ground to the right, row for row
    fill = np.hstack([sky[:, ::-1], sky])[:, :im.shape[1]]
    a = (cv2.GaussianBlur(hole, (0, 0), 4).astype(np.float32) / 255)[..., None]
    w = np.zeros_like(im); w[:, 960:960 + 240] = fill[:, :240]
    a[:, :960] = 0; a[:, 1200:] = 0
    return np.clip(out * (1 - a) + w * a, 0, 255).astype(np.uint8)

def empty_table(im):                     # a drawn man under Matt Scherer's name reads as him: leaves are laid over him; table, notebook and bench stay
    leaves = im[0:800, 0:860]
    fill = leaves[:, ::-1]
    m = np.zeros(im.shape[:2], np.float32); m[0:778, 940:1800] = 1; m[0:640, 800:940] = 1
    canvas = im.copy(); canvas[0:800, 940 - 140:940 - 140 + 1000] = np.hstack([fill, fill[:, ::-1]])[:, :1000]
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    out = np.clip(im * (1 - m) + canvas * m, 0, 255).astype(np.uint8)
    half = out[:, :890]                                        # the sleeve and coat left under the table: the table's clear left half is mirrored over them
    out = np.hstack([half, half[:, ::-1]])
    return crop(out, (0, 80, 1780, 1081))

def leaves_only(im):                     # the same for the older man under Scherer's quotation: framed on the garden beside him
    return crop(im, (900, 120, 1920, 697))

def dollar_coin(im):                     # a blank disc says nothing about a dollar: a dollar sign is struck into it
    face = np.zeros(im.shape[:2], np.uint8)
    cv2.putText(face, '$', (756, 720), cv2.FONT_HERSHEY_TRIPLEX, 17, 255, 46, cv2.LINE_AA)
    a = face.astype(np.float32)[..., None] / 255
    hi = np.roll(a, (-7, -7), (0, 1)); lo = np.roll(a, (7, 7), (0, 1))
    out = im.astype(np.float32) * (1 - 0.30 * a) + 70 * np.clip(hi - a, 0, 1) - 80 * np.clip(lo - a, 0, 1)
    return np.clip(out, 0, 255).astype(np.uint8)

def coin_pile(im):                       # one blank disc filling the frame: seven small copies of it, lying together on the velvet
    g = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 1]
    m = cv2.morphologyEx((g > 60).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = st[i, :4]; coin = im[y:y + h, x:x + w]; a0 = (lab[y:y + h, x:x + w] == i).astype(np.float32)
    out = tiled(im[0:170, 0:240]).astype(np.float32)
    s = 380 / w; small = cv2.resize(coin, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(cv2.resize(a0, (small.shape[1], small.shape[0])), (0, 0), 1.2)[..., None]
    for px, py in ((300, 330), (690, 270), (1090, 350), (1420, 300), (500, 560), (920, 620), (1300, 590)):
        hh, ww = small.shape[:2]
        sh = cv2.GaussianBlur(np.pad(a[..., 0], 60), (0, 0), 18)[..., None]
        reg = out[py - 30:py - 30 + hh + 120, px - 30:px - 30 + ww + 120]; reg *= 1 - 0.6 * sh[:reg.shape[0], :reg.shape[1]]
        out[py:py + hh, px:px + ww] = out[py:py + hh, px:px + ww] * (1 - a) + small * a
        c = (px + ww // 2, py + hh // 2)
        cv2.ellipse(out, c, (int(ww * 0.39), int(hh * 0.39)), 0, 0, 360, (70, 130, 170), 6, cv2.LINE_AA)
        cv2.ellipse(out, c, (int(ww * 0.2), int(hh * 0.2)), 0, 0, 360, (90, 150, 190), 5, cv2.LINE_AA)
    return np.clip(out, 0, 255).astype(np.uint8)

def half_receipt(im):                    # two blank white cards: item lines make them a receipt, and one of the two is marked
    out = im.copy()
    out[325:690, 932:1688] = (out[325:690, 932:1688].astype(np.float32) * np.array((0.45, 0.93, 1.0), np.float32)).astype(np.uint8)
    for x0 in (100, 932):
        for k, y in enumerate(range(380, 660, 46)):
            w = (330, 420, 270, 470, 360, 410, 300)[k % 7]
            cv2.rectangle(out, (x0 + 60, y), (x0 + 60 + w, y + 14), (140, 132, 126), -1, cv2.LINE_AA)
            cv2.rectangle(out, (x0 + 600, y), (x0 + 690, y + 14), (140, 132, 126), -1, cv2.LINE_AA)
    return out

def paid_column(im):                     # an empty ruled page: what is promised is written in (as bars), what has been paid is left empty
    out = im.copy()
    for (x0, y0), (x1, y1) in (((140, 735), (545, 605)), ((185, 790), (590, 660)), ((230, 850), (640, 715)), ((280, 915), (690, 778))):
        cv2.line(out, (x0, y0 - 22), (x0 + int((x1 - x0) * 0.8), y0 - 22 + int((y1 - y0) * 0.8)), (70, 60, 52), 20, cv2.LINE_AA)
    return out

def three_days(im):                      # a blank calendar: three days are ringed
    out = im.copy()
    for k in range(3):
        cv2.ellipse(out, (560 + 280 * k, 640), (105, 78), -4, 0, 360, (40, 36, 196), 16, cv2.LINE_AA)
    return out

def benches_close(im):                   # empty benches read as a school room: framed close on the work top and stools
    return crop(im, (0, 420, 1186, 1088))

def envelopes_up(im):                    # the card covered one of the seven envelopes: all seven move up, clear of the lower band
    small = cv2.resize(im, None, fx=0.8, fy=0.8, interpolation=cv2.INTER_AREA)
    out = tiled(im[4:80, 0:960]); paste(out, small[60:760, 0:1536], 192, 96, 10)
    return out

def pouches_up(im):                      # the card covered one pouch: all seven move up; the ground is a curve fitted to the ground of this picture
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    solid = cv2.morphologyEx((~((hsv[..., 0] > 60) & (hsv[..., 0] < 95) & (hsv[..., 1] > 140))).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = gx / W, gy / H
    terms = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], axis=-1)
    near = cv2.dilate(solid, np.ones((61, 61), np.uint8)) == 0
    coef = np.linalg.lstsq(terms[near][::23], im[near][::23].astype(np.float32), rcond=None)[0]
    ground = terms @ coef + cv2.GaussianBlur(RNG.normal(0, 4, (H, W)).astype(np.float32), (0, 0), 1.0)[..., None]
    m = cv2.GaussianBlur(cv2.dilate(solid, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 9)
    sm = cv2.resize(im.astype(np.float32), None, fx=0.8, fy=0.8, interpolation=cv2.INTER_AREA)
    a = cv2.resize(m, (sm.shape[1], sm.shape[0]))[..., None]
    y0, x0 = 20, 192; reg = ground[y0:y0 + sm.shape[0], x0:x0 + sm.shape[1]]
    ground[y0:y0 + sm.shape[0], x0:x0 + sm.shape[1]] = reg * (1 - a) + sm * a
    return np.clip(ground, 0, 255).astype(np.uint8)

def mirror(im): return cv2.flip(im, 1)   # the middle one of three quotations moves to the left, so its picture is mirrored

def racks_mirrored(im):                  # a maker's sign on the wall goes, then mirrored as above
    out = marks(im, [(1650, 270, 1700, 380)], lambda p, g, m: np.ones(g.shape, bool), grow=3, radius=8)
    return cv2.flip(out, 1)

def plain_trailers(im):                 # a garbled fleet number on the near trailer (opening review 11, finding 11)
    dark = lambda p, g, m: (m - g) > 18
    return marks(im, [(1390, 766, 1492, 816)], dark, grow=7, radius=6)

def one_lamp(im): return crop(im, (188, 220, 1731, 1088))      # the second shade hanging with no cord goes (opening fix batch, draft 11)

def no_red_sign(im): return crop(im, (212, 63, 1920, 1025))     # a small red sign with a garbled mark beside the hall is cut off

def plain_earcup(im): return marks(im, [(696, 686, 790, 752)], lambda p, g, m: (g - m) > 9, grow=7, radius=6)      # a garbled maker's name on the earcup

def plain_top_note(im):                  # money into the brass slot (31 Dec 2026): the top note's portrait, "100" and garbled print become plain pale note paper, shaded as before
    poly = np.array([(338, 468), (700, 466), (1000, 462), (1250, 443), (1482, 429), (1668, 500), (1500, 515), (1250, 538), (1060, 556), (800, 558), (405, 556), (372, 520)], np.int32)
    m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 255)
    xs = np.arange(W, dtype=np.float32)
    tone = np.array([176, 205, 203], np.float32) + (np.array([190, 218, 214], np.float32) - np.array([176, 205, 203], np.float32)) * (xs / W)[:, None]      # BGR pale green paper
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    shade = 1 - 0.22 * np.clip((500 - yy) / 70, 0, 1)                                   # darker toward the back, inside the slot
    lines = 1 - 0.05 * (np.sin((yy + 5 * np.sin(xx / 46)) * 0.9) > 0.55)                   # faint wavy engraving, no figures
    border = 1 - 0.14 * ((cv2.erode(m, np.ones((15, 15), np.uint8)) > 0) & (cv2.erode(m, np.ones((27, 27), np.uint8)) == 0))
    fill = tone[None, :, :] * (shade * lines * border)[..., None]
    ink = np.zeros(im.shape[:2], np.uint8); a_ = np.linspace(0, 2 * np.pi, 900)
    for cx, cy, rx, ry, petals in ((1008, 500, 150, 38, 24), (520, 512, 70, 24, 12), (1500, 484, 70, 24, 12)):      # guilloche rosettes, flattened as the note is: ornament only
        for k in range(7):
            r = 1 - 0.11 * k + 0.07 * np.sin(petals * a_ + 0.9 * k)
            cv2.polylines(ink, [np.stack([cx + rx * r * np.cos(a_), cy + ry * r * np.sin(a_) - 0.04 * (cx + rx * r * np.cos(a_) - cx)], axis=1).astype(np.int32)], True, 255, 1, cv2.LINE_AA)
    t_ = cv2.GaussianBlur(ink, (0, 0), 0.6).astype(np.float32)[..., None] / 255
    fill = fill * (1 - 0.75 * t_) + np.array([88, 132, 96], np.float32) * 0.75 * t_
    fill += cv2.GaussianBlur(RNG.normal(0, 9, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None]
    a = cv2.GaussianBlur(m, (0, 0), 1.1).astype(np.float32)[..., None] / 255
    return np.clip(im * (1 - a) + fill * a, 0, 255).astype(np.uint8)

EDITS2 = {
    'p33_01': ('1c668d5ddab3f67f', ticker_screens), 'p23_06': ('adca097a151e9dce', chalk_stacks), 'p24_09': ('2ae495538b396227', honest_dice),
    'p50_05': ('bb80fb008d2aed20', nozzle_no_bell), 'p28_04': ('c99eb21b9dabf1dc', pad_no_rocket), 'p28_06': ('9a230b40ad37172a', empty_table),
    'p43_04': ('482e123bfefc6a4d', leaves_only), 'p09_03': ('e6a0551d3532726c', dollar_coin), 'p18_05': ('e3743b4fb27f5d4d', coin_pile),
    'p26_08': ('985fed5ec3844140', half_receipt), 'p49_03': ('fb39c35555f4d916', paid_column), 'p38_04': ('fc980b0bc6a22d86', three_days),
    'p39_11': ('47e1ef7d7fff1ef5', benches_close), 'p34_08': ('859074c07e1af863', envelopes_up), 'p48_06': ('f464905a91ead068', pouches_up),
    'p18_07': ('89ef976c1c231183', mirror), 'p24_04': ('6512ebbeb82a5780', mirror), 'p45_03': ('b0173a5cdabd7b99', racks_mirrored), 'p04_01': ('d49196f5e56a3fe9', one_lamp), 'p47_02': ('fab9248235cc5ca9', no_red_sign), 'p04_02': ('ddb032b611a374bb', plain_earcup), 'p05_03': ('41314d0892f8dfd3', plain_trailers),
    'p02_04': ('e0f3d0c9d0a03b3a', plain_top_note),
}

def main(only):
    done = []
    for stem, (sha, fn) in list(EDITS.items()) + list(EDITS2.items()):
        f = BG / f'an_{stem}.jpg'
        if only and stem not in only: continue
        if not f.exists() or not hashlib.sha256(f.read_bytes()).hexdigest().startswith(sha): continue
        cv2.imwrite(str(f), fn(cv2.imread(str(f))), [cv2.IMWRITE_JPEG_QUALITY, 92]); done.append(stem)
    print(f'retouch: {len(done)} repaired', ' '.join(done))

if __name__ == '__main__': main(sys.argv[1:])
