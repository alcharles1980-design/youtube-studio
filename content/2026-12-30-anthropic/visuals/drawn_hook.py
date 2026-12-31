#!/usr/bin/env python3
"""The two drawn backdrops of the opening's graphics (31 Dec 2026, opening review 3, finding 6: no more server halls behind the figures, and no
photograph left that is not already used elsewhere, the document pages' grounds included: visuals/docs.py GROUND). Free, the same file every run.
  python3 content/2026-12-30-anthropic/visuals/drawn_hook.py   ->  visuals/backgrounds/dr_p03_months.jpg, dr_p03_till.jpg"""
import pathlib, random
from PIL import Image, ImageDraw, ImageFilter
OUT = pathlib.Path(__file__).resolve().parent / 'backgrounds'
W, H = 1920, 1088
def months():      # a wall planner of twelve months, the first nine filled in
    im = Image.new('RGB', (W, H), (58, 30, 66)); d = ImageDraw.Draw(im)
    for i in range(12):
        x, y = 150 + (i % 4) * 420, 110 + (i // 4) * 310; on = i < 9
        d.rounded_rectangle((x, y, x + 360, y + 260), 22, fill=(238, 205, 150) if on else (104, 78, 112))
        d.rounded_rectangle((x, y, x + 360, y + 60), 22, fill=(214, 92, 60) if on else (80, 58, 88))
        for k in range(28): d.ellipse((x + 30 + (k % 7) * 46, y + 90 + (k // 7) * 40, x + 52 + (k % 7) * 46, y + 112 + (k // 7) * 40), fill=(150, 112, 78) if on else (130, 104, 138))
    return im.filter(ImageFilter.GaussianBlur(2))
def till():        # soft lamps over a shop counter, out of focus
    r = random.Random(7); im = Image.new('RGB', (W, H), (10, 46, 52)); d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y, s = r.randrange(W), r.randrange(int(H * .75)), r.randrange(30, 120)
        d.ellipse((x - s, y - s, x + s, y + s), fill=r.choice([(232, 170, 70), (64, 156, 150), (196, 110, 60), (240, 214, 150), (24, 86, 92)]))
    im = im.filter(ImageFilter.GaussianBlur(26)); d = ImageDraw.Draw(im)
    d.rectangle((0, 800, W, H), fill=(92, 52, 30)); d.rectangle((0, 800, W, 838), fill=(166, 106, 62))
    return im.filter(ImageFilter.GaussianBlur(5))
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    months().save(OUT / 'dr_p03_months.jpg', quality=92); till().save(OUT / 'dr_p03_till.jpg', quality=92)
