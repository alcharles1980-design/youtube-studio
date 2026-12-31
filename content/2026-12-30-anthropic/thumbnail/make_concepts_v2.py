"""Concept 3 again after Albert, 30 Dec 2026 22:01 ET ("use a more recent picture and change the background to more of a data center setting"): the founder on the right, painted as he looks now
(pics/tn_v2_*.png), in a data centre, cool light: A the film's own aisle (an_p14_07), B an aisle made in the same order as the portraits (pics/tn_dc1.jpg). usage: python3 make_concepts_v2.py -> seen/v2-likeness1-a.png ... 3-b.png, seen/concepts_v2.jpg
Words as before: A AMODEI: WHO KEEPS IT? (the companies that own the computers); B AMODEI: CAN CLAUDE PAY? (chapters 4 to 6: can the customers' money cover the computers)."""
from concept_kit import *


def pair_a(portrait, at=(860, 480, -30)):
    im = scene('an_p14_07.jpg', zoom=1.12, cx=.40, cy=.42, sat=1.45, con=1.12, gain=1.02); im = shade(im, (2, 8, 30), 'left', .55, .4, .95); im = glow(im, (930, 300), 520, (30, 110, 255), .45)
    person(im, portrait, *at, rim=(120, 190, 255), rim_dir=(8, 4), rim_k=.55, sat=1.1, con=1.05, gain=1.08)
    words(im, 'AMODEI:', (44, 210), 130); words(im, 'WHO', (40, 440), 220, YEL); words(im, 'KEEPS IT?', (40, 670), 220, YEL, 590); return im


def pair_b(portrait, at=(860, 470, -30)):
    im = scene(HERE / 'pics/tn_dc1.jpg', zoom=1.05, cx=.75, cy=.5, sat=1.35, con=1.12, gain=1.12, flip=True); im = shade(im, (4, 4, 34), 'left', .45, .4, .95); im = glow(im, (930, 320), 560, (0, 170, 230), .5)
    person(im, portrait, *at, rim=(110, 235, 255), rim_dir=(8, 4), rim_k=.55, sat=1.1, con=1.05, gain=1.08)
    words(im, 'AMODEI:', (44, 210), 130); words(im, 'CAN CLAUDE', (40, 400), 190, YEL, 560); words(im, 'PAY?', (40, 670), 260, YEL); return im


def sheet(out='concepts_v2.jpg'):
    """the three likenesses side by side: A, B, then both at phone size (168 px high)"""
    tw, th, g, top = 800, 450, 24, 84; f = ImageFont.truetype(FONT, 50); S = Image.new('RGB', (3 * tw + 4 * g, top + 2 * (th + g) + 168 + g), (236, 238, 242)); d = ImageDraw.Draw(S)
    for i in range(3):
        x = g + i * (tw + g); d.text((x, 12), f'{i + 1}' + ('  (our pick)' if i == 0 else ''), font=f, fill=INK)
        for k, s in enumerate('ab'):
            im = Image.open(HERE / 'seen' / f'v2-likeness{i + 1}-{s}.png'); S.paste(im.resize((tw, th), Image.LANCZOS), (x, top + k * (th + g))); S.paste(im.resize((299, 168), Image.LANCZOS), (x + k * (299 + g), top + 2 * (th + g)))
    S.save(HERE / 'seen' / out, quality=90); print(out, S.size)


if __name__ == '__main__':
    for n, xa, xb in ((1, 480, 470), (2, 480, 480), (3, 420, 400)):
        save(pair_a(f'tn_v2_{n}a.png', (860, xa, -30)), f'v2-likeness{n}-a.png'); save(pair_b(f'tn_v2_{n}b.png', (860, xb, -30)), f'v2-likeness{n}-b.png')
    sheet()
