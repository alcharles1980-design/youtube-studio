"""Thumbnail B, for title A ("How Warren Buffett Turned Insurance Into $176 Billion"): BUFFETT'S / OTHER PEOPLE'S MONEY. usage: python3 make_thumbnail_b.py -> thumbnail-b.png
True to the film: its first line is "176 billion dollars of other people's money", the float Berkshire got to invest.
Same words and same drawn scene as 13 Dec 2026 (visuals/backgrounds/thumb_b_scene.jpg), closer in, without the Analyst, his dollar-sign eyes, the logo and the boxes (git show bafa7495)."""
from film_kit import *
im = scene('thumb_b_scene.jpg', zoom=1.28, cx=.62, cy=.60, sat=1.25, con=1.1, gain=.98)
im = shade(im, (24, 10, 4), 'right', .72, .35, .8)
for t, y, z, c in (("BUFFETT'S", 138, 104, WHITE), ('OTHER', 296, 160, YEL), ("PEOPLE'S", 452, 160, YEL), ('MONEY', 608, 160, YEL)): words(im, t, (1232, y), z, c, anchor='rs')      # the bottom right corner stays clear for YouTube's length badge
save(im, 'thumbnail-b.png')
