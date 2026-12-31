"""Thumbnail A, for title A ("Where Does Anthropic's $17 Billion Go?"): the painted Dario Amodei on an orange and turquoise ground (pics/tp_a1.jpg) and one of the
computers of the film's workshop (an_p48_02, shown at "most of that computing"). Words: AMODEI: WHO KEEPS IT? True to the film: its question is "who ends up with it?"
and its answer is the companies that own the computers, so the object is a computer and not gold: beside gold the words read as "he keeps it".
usage: python3 make_thumbnail.py"""
from thumb_common import *
im = vivid(pic('tp_a1.jpg', (170, 34, 1530, 799), (W, H), OWN), 1.22, 1.1, 1.08)
hsv = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2HSV).astype(np.float32); teal = np.clip(1 - np.abs(hsv[..., 0] - 90) / 22, 0, 1); teal[:, :520] = 0      # the turquoise strokes of the ground, as strong as the orange
teal = cv2.GaussianBlur(teal, (0, 0), 2) * np.clip(hsv[..., 1] / 60, 0, 1); hsv[..., 1] = np.clip(hsv[..., 1] * (1 + .9 * teal), 0, 255)
im = Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB))
src = vivid(pic('an_p48_02.jpg'), 1.2, 1.12, 1.25)
box = [(822, 622), (836, 615), (977, 597), (1215, 646), (1215, 982), (1195, 992), (1042, 1032), (1025, 1027), (830, 945), (823, 939)]
place(im, src, outline_mask(src.size, box), 400, (806, 350))
word(im, 'AMODEI:', (1240, 14), 130, WHITE, 640, anchor='ra')
word(im, 'WHO KEEPS IT?', (1240, 172), 200, YEL, 725, stroke=10, anchor='ra')
save(im, 'thumbnail.png')
