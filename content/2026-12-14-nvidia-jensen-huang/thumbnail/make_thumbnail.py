"""Thumbnail A, for title A ("Jensen Huang's Three Bets: How NVIDIA Grew 31 Times"): HUANG / GAMES TO AI. usage: python3 make_thumbnail.py -> thumbnail.png
True to the film: the first bet was a chip for games, and 90 percent of sales in the year to January 2026 came from data centres (claims c11, c82).
The film's own pictures only: the data centre of its opening (packed_datacentre) and its drawn Jensen Huang (refs/huang_63)."""
from film_kit import *
im = scene('packed_datacentre.jpg', zoom=1.12, cx=.4, cy=.45, sat=1.5, con=1.15, gain=.85)
im = shade(im, (0, 6, 22), 'left', .72, .35, 1.0); im = glow(im, (560, 120), 520, (60, 190, 255), .5)
person(im, cutout(HERE.parent / 'visuals/refs/huang_63.jpg'), 1010, 440, 24, rim=(90, 200, 255), rim_dir=(9, 4), rim_k=.7, sat=1.2, con=1.08, gain=1.04)
words(im, 'HUANG', (44, 200), 130); words(im, 'GAMES', (40, 440), 225, YEL); words(im, 'TO AI', (40, 672), 225, YEL); save(im, 'thumbnail.png')
