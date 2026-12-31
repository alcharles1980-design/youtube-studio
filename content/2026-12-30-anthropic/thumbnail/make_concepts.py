"""The three thumbnail concepts for Albert to choose from (30 Dec 2026). usage: python3 make_concepts.py -> seen/concept1-a.png ... concept3-b.png, seen/concepts.jpg
Words: A AMODEI: WHO KEEPS IT? (the film's answer: the companies that own the computers, so A shows computers); B AMODEI: CAN CLAUDE PAY? (chapters 4 to 6: can the customers' money cover what is promised)."""
from concept_kit import *
# 1. the film's own scene fills the frame, in full light
im = scene('an_p45_03.jpg', zoom=1.25, cx=.6, cy=.62, sat=1.7, con=1.15, gain=1.3, blur=1.4); im = glow(im, (1000, 330), 800, (20, 90, 255), .5)
person(im, 'tn_dario1.png', 860, -172, -8, rim=(110, 180, 255), rim_dir=(-8, 4), rim_k=.6, sat=1.12, gain=1.15)
words(im, 'AMODEI:', (646, 170), 130); words(im, 'WHO', (642, 415), 235, YEL); words(im, 'KEEPS IT?', (642, 650), 235, YEL, 600); save(im, 'concept1-a.png')
im = scene('an_p06_06.jpg', sat=1.35, con=1.08, gain=1.1)
person(im, 'tn_dario2.png', 860, -250, -8, sat=1.12, gain=1.2)
words(im, 'AMODEI:', (646, 170), 130); words(im, 'CAN CLAUDE', (642, 365), 200, YEL, 600); words(im, 'PAY?', (642, 640), 270, YEL); save(im, 'concept1-b.png')
# 2. clean split: studio ground | the whole object, words across the foot
im = seam(panel((255, 168, 38), (232, 92, 16)), right_half('an_p45_05.jpg', 590, zoom=1.0, cx=.76, sat=1.3, con=1.1, gain=1.25), 720, 600)
person(im, 'tn_dario3.png', 740, -150, -14, gain=1.1, sat=1.12, drop=.5, shadow=(90, 30, 0)); bar(im, 'AMODEI: WHO KEEPS IT?', (40, 694), 128); save(im, 'concept2-a.png')
im = seam(panel((40, 178, 108), (6, 92, 54)), right_half('an_p09_03.jpg', 590, zoom=1.0, cx=.48, sat=1.35, con=1.12, gain=1.15), 720, 600)
person(im, 'tn_dario3.png', 740, -150, -14, gain=1.1, sat=1.12, drop=.5, shadow=(0, 40, 20)); bar(im, 'AMODEI: CAN CLAUDE PAY?', (40, 694), 116); save(im, 'concept2-b.png')
# 3. cinema: night, very close, lit by the scene, the founder on the right
im = scene('an_p47_02.jpg', zoom=1.15, cx=.4, cy=.6, sat=1.6, con=1.15, gain=1.05); im = shade(im, (2, 6, 24), 'right', .8, .4, .8)
person(im, 'tn_dario1_plain.png', 1000, -200, -20, flip=True, rim=(255, 180, 80), rim_dir=(12, 4), rim_k=.6, sat=1.15, con=1.08, gain=1.12)
words(im, 'AMODEI:', (44, 210), 130); words(im, 'WHO', (40, 440), 220, YEL); words(im, 'KEEPS IT?', (40, 670), 220, YEL, 590); save(im, 'concept3-a.png')
im = scene('an_p36_02.jpg', zoom=1.15, cx=.62, cy=.5, sat=1.5, con=1.2, gain=.6); im = glow(im, (330, 380), 480, (255, 180, 40), .55); im = shade(im, (8, 4, 0), 'right', .8, .45, .8)
person(im, 'tn_dario2.png', 1000, -120, -20, flip=True, sat=1.15, con=1.08, gain=1.15)
words(im, 'AMODEI:', (44, 210), 130); words(im, 'CAN CLAUDE', (40, 400), 190, YEL, 560); words(im, 'PAY?', (40, 670), 260, YEL); save(im, 'concept3-b.png')
overview([1, 2, 3])
