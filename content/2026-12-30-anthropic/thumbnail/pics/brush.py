"""Makes the brushwork of the cut-out portraits visible, so the founder is plainly a painting and never reads as a photo (rule R6): an oriented 8-sector Kuwahara filter (paint dabs) and a light relief.
usage: python3 brush.py IN.png OUT.png [radius]"""
import sys
import cv2
import numpy as np
from PIL import Image
p = np.asarray(Image.open(sys.argv[1])).astype(np.float32); r = int(sys.argv[3]) if len(sys.argv) > 3 else 9; rgb, al = p[..., :3], p[..., 3:]
yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; ang = np.arctan2(yy, xx); g = np.exp(-(xx ** 2 + yy ** 2) / (2 * (r * .55) ** 2)) * (np.hypot(xx, yy) <= r)
num = den = 0
for k in range(8):
    d = np.abs((ang - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); w = (g * np.clip(1.2 - d / (np.pi / 4), 0, 1)).astype(np.float32); w[r, r] = g[r, r]; w /= w.sum()
    m = cv2.filter2D(rgb, -1, w); v = np.clip(cv2.filter2D(rgb ** 2, -1, w) - m ** 2, 0, None).sum(2, keepdims=True); a = 1 / (1 + v / 12) ** 4; num = num + m * a; den = den + a
o = num / den; o = o + 1.1 * (o - cv2.GaussianBlur(o, (0, 0), 3))      # crisp edges between the dabs
L = o.mean(2); rel = cv2.filter2D(L, -1, np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]], np.float32)) * .22; o = o + rel[..., None]
o = .6 * o.clip(0, 255) + .4 * rgb      # part of the finer painting stays, so it does not turn into a cartoon
Image.fromarray(np.dstack([o.clip(0, 255), al]).astype(np.uint8)).save(sys.argv[2])
