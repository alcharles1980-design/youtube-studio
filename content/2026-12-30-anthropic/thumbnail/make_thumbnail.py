"""Thumbnail A, for title A ("Where Does Anthropic's $17 Billion Go?"): the film's painted Dario Amodei (an_p03_04, the portrait of the opening) beside
an open till full of gold (an_p00_04, the first paragraph's picture). Words: AMODEI: WHO KEEPS IT? (proposed, not approved). True to the film: its question is
"who ends up with it?" and its answer is the companies that own the computers. He looks at the words, not at the gold, and touches nothing.
usage: python3 make_thumbnail.py"""
from thumb_common import *
till = vivid(pic('an_p00_04.jpg', (60, 60, 1860, 1080), (900, 510)), 1.2, 1.15, 1.12)
bg = Image.new('RGB', (W, H), (4, 44, 32)); fade = Image.linear_gradient('L').resize((900, 510)).point(lambda v: min(255, int(v * 3.2)))
bg.paste(till, (440, 210), fade)
face = vivid(pic('an_p03_04.jpg', (300, 20, 1481, 1083), (800, 720)), 1.2, 1.08, 1.08)
layer = Image.new('RGB', (W, H)); layer.paste(face, (-110, 0))
bg.paste(layer, (0, 0), brush_edge(590))
word(bg, 'AMODEI:', (652, 14), 150, WHITE, 600)
word(bg, 'WHO KEEPS IT?', (652, 184), 200, YEL, 610, stroke=10)
save(bg, 'thumbnail.png')
