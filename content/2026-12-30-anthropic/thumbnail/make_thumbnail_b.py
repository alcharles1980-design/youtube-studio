"""Thumbnail B, for title B ("Anthropic's $900 Billion Bet, Explained"): the painted Dario Amodei on a coral and violet ground (pics/tp_b2.jpg) and the film's big gold coin
(an_p09_03, turned half round so that the part its picture cuts off lies below our frame; a dollar sign looks the same turned half round). Words: AMODEI: CAN CLAUDE PAY?
True to the film: chapters 4 to 6 ask whether Claude's customers can cover what is promised, and the payoff says that is still unknown. He does not hold the coin.
usage: python3 make_thumbnail_b.py"""
from thumb_common import *
im = vivid(pic('tp_b2.jpg', (170, 34, 1530, 799), (W, H), OWN), 1.22, 1.08, 1.05)
raw = pic('an_p09_03.jpg'); a = np.asarray(raw).astype(int)
m = ((a[..., 0] > 105) & (a[..., 0] - a[..., 2] > 25) & (a[..., 0] > a[..., 1])).astype(np.uint8); m[:, :215] = 0; m[:, 1530:] = 0; m[1016:] = 0; m[:60] = 0      # the shelf behind and the shine on the counter
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
hull = cv2.convexHull(max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)); mask = np.zeros_like(m); cv2.drawContours(mask, [hull], -1, 255, -1)
mask = Image.fromarray(cv2.erode(mask, np.ones((5, 5), np.uint8))).filter(ImageFilter.GaussianBlur(1.5))
place(im, vivid(raw, 1.25, 1.2, 1.15).rotate(180), mask.rotate(180), 484, (764, 370))
word(im, 'AMODEI:', (1240, 14), 130, WHITE, 640, anchor='ra')
word(im, 'CAN CLAUDE PAY?', (1240, 172), 200, YEL, 735, stroke=10, anchor='ra')
save(im, 'thumbnail-b.png')
