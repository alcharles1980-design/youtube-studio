"""The founder's new portraits, cut from their plain ground and painted over so that they read as art, never as a photo (R6): edge from the plain ground's colour and the depth map; eyes brown as in the film's
portraits; the blue specks of the picture tool toned to the hair; then two passes of dabs (big ones on the flat parts, small ones on eyes, glasses and mouth) with a colour change from dab to dab and a relief.
usage: python3 cut_v2.py IN.jpg DEPTH.png OUT.png EYES(x,y,x,y in 1920 px)"""
import sys
import cv2
import numpy as np
from PIL import Image
src, dep, out, eyes = sys.argv[1:5]; bgr = cv2.imread(src); h, w = bgr.shape[:2]; d = cv2.resize(cv2.imread(dep, 0), (w, h)).astype(np.float32); d = (d - d.min()) / (d.max() - d.min())
lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / [[[h]], [[w]]]
far = d < np.quantile(d, .15) + .04; A = np.stack([np.ones_like(xx), xx, yy, xx * yy, xx ** 2, yy ** 2], -1); g = np.empty_like(lab)      # the ground as a smooth surface, fitted where it is surely ground
for c in range(3): k = np.linalg.lstsq(A[far][::50], lab[..., c][far][::50], rcond=None)[0]; g[..., c] = A @ k
dist = np.linalg.norm((lab - g) * [1, 1.6, 1.6], axis=2)
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8); m[(dist > 22) & (d > .25)] = cv2.GC_PR_FGD; m[d > .55] = cv2.GC_FGD; m[(dist < 7) & (d < .3)] = cv2.GC_BGD; m[:, :int(w * .1)] = cv2.GC_BGD
cv2.grabCut(bgr, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); fg = np.isin(m, (1, 3)).astype(np.uint8)
n, lb, st, _ = cv2.connectedComponentsWithStats(fg); fg = (lb == 1 + st[1:, 4].argmax()).astype(np.uint8); fg = 1 - fg; n, lb, st, _ = cv2.connectedComponentsWithStats(fg); hole = np.isin(lb, [i for i in range(1, n) if st[i, 4] < 700]); fg = ((1 - fg) | hole).astype(np.float32)
soft = np.clip((dist - 9) / 16, 0, 1); band = cv2.dilate(fg, np.ones((15, 15))) - cv2.erode(fg, np.ones((9, 9))); al = np.where(band > 0, np.minimum(np.maximum(fg * .55, cv2.dilate(fg, np.ones((15, 15))) * .9), 1) * soft, fg); al = cv2.GaussianBlur(al, (0, 0), 1)
im = bgr.astype(np.float32); hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); L = im.mean(2, keepdims=True)
blue = cv2.dilate(((hsv[..., 0] > 95) & (hsv[..., 0] < 125) & (hsv[..., 1] > 150) & (hsv[..., 2] > 90) & (yy < .62)).astype(np.float32), np.ones((7, 7))); blue = cv2.GaussianBlur(blue, (0, 0), 2)[..., None]; im = im * (1 - blue) + blue * L * [.55, .75, 1.0] * .8
x0, y0, x1, y1 = map(int, eyes.split(',')); e = np.zeros((h, w), np.float32); s = hsv[y0:y1, x0:x1]; e[y0:y1, x0:x1] = ((s[..., 0] > 85) & (s[..., 0] < 130) & (s[..., 1] > 25) & (s[..., 2] < 205) & (dist[y0:y1, x0:x1] > 14)); e = cv2.GaussianBlur(e, (0, 0), 2)[..., None]; im = im * (1 - e) + e * L * [.42, .68, 1.0]
def dabs(rgb, r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; a = np.arctan2(y, x); gk = np.exp(-(x ** 2 + y ** 2) / (2 * (r * .55) ** 2)) * (np.hypot(x, y) <= r); num = den = 0
    for k in range(8):
        t = np.abs((a - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); q = (gk * np.clip(1.2 - t / (np.pi / 4), 0, 1)).astype(np.float32); q[r, r] = gk[r, r]; q /= q.sum()
        mm = cv2.filter2D(rgb, -1, q); v = np.clip(cv2.filter2D(rgb ** 2, -1, q) - mm ** 2, 0, None).sum(2, keepdims=True); z = 1 / (1 + v / 10) ** 4; num = num + mm * z; den = den + z
    return (num / den).astype(np.float32)
im = im.astype(np.float32); big, small = dabs(im, 17), dabs(im, 7); G = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
det = cv2.GaussianBlur(np.abs(G - cv2.GaussianBlur(G, (0, 0), 6)), (0, 0), 9); det = np.clip((det - 4) / 8, 0, 1); fe = np.zeros((h, w), np.float32); fe[max(0, y0 - 30):y1 + 40, x0 - 40:x1 + 40] = 1; det = np.maximum(det, cv2.GaussianBlur(fe, (0, 0), 30))[..., None]; o = big * (1 - det) + small * det
rng = np.random.default_rng(3); t = rng.normal(size=(h // 26 + 1, w // 26 + 1, 3)).astype(np.float32); t = cv2.resize(t, (w, h), interpolation=cv2.INTER_CUBIC)      # strokes: noise drawn out along the form
gx, gy = cv2.Sobel(cv2.GaussianBlur(G, (0, 0), 12), cv2.CV_32F, 1, 0), cv2.Sobel(cv2.GaussianBlur(G, (0, 0), 12), cv2.CV_32F, 0, 1); J = [cv2.GaussianBlur(q, (0, 0), 14) for q in (gx * gx, gy * gy, gx * gy)]; th = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2
gridx, gridy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); fine = cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), 2.2); fine /= fine.std(); acc = np.zeros((h, w, 3), np.float32); hair = np.zeros((h, w), np.float32)
for k in range(-14, 15, 2): mx, my = (gridx + k * np.cos(th)).astype(np.float32), (gridy + k * np.sin(th)).astype(np.float32); acc += cv2.remap(t, mx, my, cv2.INTER_LINEAR); hair += cv2.remap(fine, mx, my, cv2.INTER_LINEAR)
acc /= acc.std(); hair /= hair.std(); lum = np.clip(o.mean(2, keepdims=True) / 140, .25, 1.2); o = o + acc * [4.5, 2.2, 5.5] * lum * (1 - .75 * det) + hair[..., None] * 5 * lum * (1 - .6 * det)      # warm and cool dabs side by side, bristle marks
o = o + .9 * (o - cv2.GaussianBlur(o, (0, 0), 4)); hs = cv2.cvtColor(o.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.22, 0, 255); o = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2RGB)
r = np.dstack([o, (al.clip(0, 1) * 255).astype(np.uint8)]); ys, xs = np.where(al > .5); Image.fromarray(r[:, max(0, xs.min() - 10):]).save(out, optimize=True); print(out, r[:, max(0, xs.min() - 10):].shape)
