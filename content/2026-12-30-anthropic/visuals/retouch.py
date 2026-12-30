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

EDITS = {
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

def main(only):
    done = []
    for stem, (sha, fn) in EDITS.items():
        f = BG / f'an_{stem}.jpg'
        if only and stem not in only: continue
        if not f.exists() or not hashlib.sha256(f.read_bytes()).hexdigest().startswith(sha): continue
        cv2.imwrite(str(f), fn(cv2.imread(str(f))), [cv2.IMWRITE_JPEG_QUALITY, 92]); done.append(stem)
    print(f'retouch: {len(done)} repaired', ' '.join(done))

if __name__ == '__main__': main(sys.argv[1:])
