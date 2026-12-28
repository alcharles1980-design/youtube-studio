"""Thumbnail B, the test, for title B ("SpaceX Spent $19.6 Billion in 3 Months. Who Pays?"): the painted Musk (v5_musk4, approved style, used in p52.1)
against rows of data-centre racks (v5r_p05_03, used in p05.2). Words: MUSK'S AI BILL. True to the film: "The biggest bill, though, is for AI"
(p49) and "AI took most of the building money" (p44). usage: SPACEX_V5_PICS=<backgrounds> python3 make_thumbnail_b.py"""
from thumb_common import *
bg = vivid(pic('v5r_p05_03.jpg', size=(1700, 963)).crop((400, 200, 1680, 920)), 1.35, 1.12, 1.12)
face = vivid(pic('v5_musk4.jpg', (500, 5, 1390, 806), (800, 720)), 1.18, 1.08, 1.06)
layer = Image.new('RGB', (W, H)); layer.paste(face, (-70, 0))
bg.paste(layer, (0, 0), brush_edge(612))
word(bg, "MUSK'S", (668, 48), 176, WHITE, 570)
word(bg, 'AI BILL', (668, 262), 262, YEL, 590, stroke=11)
save(bg, 'thumbnail-b.png')
