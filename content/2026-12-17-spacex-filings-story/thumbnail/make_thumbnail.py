"""Thumbnail A, the lead (28 Dec 2026: Albert, "I like masks profit engine"), for title A ("How SpaceX Makes Money in 2026"): the painted Musk (v5_musk5, used in p54.1) on its own blue canvas, with the
satellite dish (v5_p04_02, not in the final film; p34.2 has a similar one). Words: MUSK'S PROFIT ENGINE. True to the film: Starlink's internet is the part with the profit
("Only Starlink was paying its own running costs", nine months of 2026, p40). usage: SPACEX_V5_PICS=<backgrounds> python3 make_thumbnail.py"""
from thumb_common import *
im = vivid(pic('v5_musk5.jpg', (190, 10, 1630, 820), (W, H)), 1.2, 1.08, 1.05)
src = pic('v5_p04_02.jpg'); w, h = src.size; a = np.asarray(src)
m = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
cv2.ellipse(m, (int(w * .397), int(h * .53)), (int(w * .30), int(h * .53)), -20, 0, 360, cv2.GC_PR_FGD, -1)
cv2.ellipse(m, (int(w * .397), int(h * .53)), (int(w * .2), int(h * .36)), -20, 0, 360, cv2.GC_FGD, -1)
cv2.grabCut(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
mask = Image.fromarray(np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
box = (int(w * .1), 0, int(w * .69), h); s = 440 / h; size = (int((box[2] - box[0]) * s), 440)
dish, dm = src.crop(box).resize(size, Image.LANCZOS), mask.crop(box).resize(size, Image.LANCZOS)
pos = (770, 366)
sh = Image.new('L', (W, H), 0); sh.paste(dm.point(lambda v: v * .6), (pos[0] + 14, pos[1] + 16))
im.paste(Image.new('RGB', (W, H), (0, 10, 50)), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
im.paste(dish, pos, dm)
word(im, "MUSK'S", (1240, 14), 130, WHITE, 640, anchor='ra')
word(im, 'PROFIT ENGINE', (1240, 172), 200, YEL, 770, stroke=10, anchor='ra')
save(im, 'thumbnail.png')
