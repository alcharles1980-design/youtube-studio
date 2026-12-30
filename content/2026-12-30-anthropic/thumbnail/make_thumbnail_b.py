"""Thumbnail B, for title B ("Anthropic's $900 Billion Bet, Explained"): the film's painted Dario Amodei with his eyes lowered (an_p18_02) and the very long blank
receipt that stands for the promises (an_p28_02, chapter 4). Words: AMODEI: CAN CLAUDE PAY? (proposed, not approved). True to the film: chapters 4 to 6 ask whether
the customers of Claude can cover what is promised, and the payoff says that is still unknown. The receipt runs past him; he does not hold it.
usage: python3 make_thumbnail_b.py"""
from thumb_common import *
bg = vivid(pic('an_p28_02.jpg', (330, 0, 1610, 720), (W, H)), 1.1, 1.3, .8)
face = vivid(pic('an_p18_02.jpg', (740, 0, 1920, 1062), (800, 720)), 1.15, 1.08, 1.06)
layer = Image.new('RGB', (W, H)); layer.paste(face, (560, 0))
bg.paste(layer, (0, 0), brush_edge(690, slant=-70).point(lambda v: 255 - v))
word(bg, 'AMODEI:', (40, 10), 156, WHITE, 580)
word(bg, 'CAN CLAUDE', (40, 190), 200, YEL, 600, stroke=11)
word(bg, 'PAY?', (40, 350), 260, YEL, 600, stroke=11)
save(bg, 'thumbnail-b.png')
