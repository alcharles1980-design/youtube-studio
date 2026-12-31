"""Thumbnail A, for title B ("The Real Engine Behind Warren Buffett's Fortune"): BUFFETT'S / MONEY MACHINE. usage: python3 make_thumbnail.py -> thumbnail.png
True to the film: its payoff says "Strip away the legend, and what's left is a machine", insurers collecting other people's money before the bills came due.
The film's own engine room (engine.jpg, the hook's picture of that machine; a later card reads BUILT THE MONEY MACHINE) and its drawn Buffett. No dollar figure: the $176 billion is Berkshire's float, not his money.
Was, 13 Dec 2026: "BUFFETT'S SECRET / $176 BILLION", white ground with the Analyst (git show bafa7495)."""
from film_kit import *
im = scene('engine.jpg', zoom=1.2, cx=.5, cy=.48, sat=1.25, con=1.12, gain=.9)
im = shade(im, (22, 4, 2), 'left', .82, .3, 1.0); im = glow(im, (900, 260), 620, (255, 190, 90), .5)
person(im, cutout(), 980, 625, 30, rim=(255, 205, 110), rim_dir=(9, 4), rim_k=.6, sat=1.15, con=1.06, gain=1.03)
words(im, "BUFFETT'S", (44, 190), 124); words(im, 'MONEY', (40, 430), 220, YEL); words(im, 'MACHINE', (40, 668), 220, YEL, max_w=640); save(im, 'thumbnail.png')
