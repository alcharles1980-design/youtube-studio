#!/usr/bin/env python3
"""The drawn backdrops of the opening's graphics (31 Dec 2026, opening review 3, finding 6: no more server halls behind the figures, and no
photograph left that is not already used elsewhere, the document pages' grounds included: visuals/docs.py GROUND). Free, the same file every run.
  python3 content/2026-12-30-anthropic/visuals/drawn_hook.py   ->  visuals/backgrounds/dr_p03_months.jpg, dr_p03_till.jpg, dr_p00_quarter.jpg"""
import pathlib, random
from PIL import Image, ImageDraw, ImageFilter
OUT = pathlib.Path(__file__).resolve().parent / 'backgrounds'
FONT = 'env/fonts/Anton-Regular.ttf'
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
def quarter():     # three month pages, July, August and September 2026: plain day squares on the right weekdays, bold enough to read through the soft blur
    im = Image.new('RGB', (W, H), (14, 66, 50)); d = ImageDraw.Draw(im)
    for i, (first, days) in enumerate([(2, 31), (5, 31), (1, 30)]):      # weekday of the 1st (Monday = 0)
        x, y = 80 + i * 605, 170
        d.rounded_rectangle((x, y, x + 550, y + 790), 30, fill=(244, 232, 205)); d.rounded_rectangle((x, y, x + 550, y + 170), 30, fill=(204, 74, 48)); d.rectangle((x, y + 120, x + 550, y + 170), fill=(204, 74, 48))
        for rx in (x + 130, x + 420): d.rounded_rectangle((rx - 18, y - 60, rx + 18, y + 55), 18, fill=(214, 184, 110))
        for n in range(days):
            k = first + n; cx, cy = x + 30 + (k % 7) * 71, y + 215 + (k // 7) * 110
            d.rounded_rectangle((cx, cy, cx + 55, cy + 82), 10, fill=(120, 92, 66))
    return im.filter(ImageFilter.GaussianBlur(2))
def years():       # a ruled ledger page, soft, behind the three earlier years' bars
    im = Image.new('RGB', (W, H), (20, 34, 74)); d = ImageDraw.Draw(im)
    for y in range(90, H, 74): d.line((0, y, W, y), fill=(86, 118, 178), width=5)
    for x in (260, 300, 1620, 1700): d.line((x, 0, x - 60, H), fill=(176, 84, 74) if x < 900 else (86, 118, 178), width=7)
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((950, -350, 2300, 850), fill=120); glow = glow.filter(ImageFilter.GaussianBlur(240))
    im = Image.composite(Image.new('RGB', (W, H), (214, 160, 92)), im, glow)
    return im.filter(ImageFilter.GaussianBlur(6))
def inflow():      # money going into the company: notes and dollar coins into a slot under the name, in our own lettering
    from PIL import ImageFont
    k = 2
    font = lambda n: ImageFont.truetype(str(pathlib.Path(__file__).resolve().parents[3] / FONT), n * k)
    im = Image.new('RGB', (W * k, H * k), (12, 70, 50)); d = ImageDraw.Draw(im)
    for x in range(0, W * k, 150 * k): d.rectangle((x, 0, x + 6 * k, H * k), fill=(9, 56, 40))
    def box(a, rad, fill, **kw): d.rounded_rectangle([v * k for v in a], rad * k, fill=fill, **kw)
    box((430, 590, 1520, 1010), 40, (6, 34, 25)); box((410, 570, 1500, 990), 40, (196, 150, 70)); box((430, 590, 1480, 970), 30, (222, 180, 96))
    for x, y in ((470, 630), (1440, 630), (470, 930), (1440, 930)): d.ellipse([v * k for v in (x - 16, y - 16, x + 16, y + 16)], fill=(140, 100, 44))
    d.text((955 * k, 860 * k), 'ANTHROPIC', font=font(150), fill=(52, 34, 12), anchor='mm')
    def note(cx, top, angle):
        n = Image.new('RGBA', (300 * k, 520 * k), (0, 0, 0, 0)); e = ImageDraw.Draw(n)
        e.rounded_rectangle((0, 0, 300 * k - 1, 520 * k - 1), 18 * k, fill=(208, 226, 184)); e.rounded_rectangle((22 * k, 22 * k, 278 * k, 498 * k), 12 * k, outline=(70, 122, 82), width=9 * k)
        e.ellipse((65 * k, 150 * k, 235 * k, 320 * k), fill=(110, 158, 110)); e.text((150 * k, 235 * k), '$', font=font(130), fill=(240, 246, 220), anchor='mm')
        n = n.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(n, (cx * k - n.width // 2, top * k), n)
    note(760, 180, 10); note(1150, 210, -8); note(955, 250, 0)
    box((600, 700, 1310, 756), 28, (40, 24, 8)); box((600, 694, 1310, 712), 9, (140, 100, 44))
    def coin(x, y, s):
        d.ellipse([v * k for v in (x - s + 12, y - s + 16, x + s + 12, y + s + 16)], fill=(8, 48, 34)); d.ellipse([v * k for v in (x - s, y - s, x + s, y + s)], fill=(232, 184, 78))
        d.ellipse([v * k for v in (x - s + 12, y - s + 12, x + s - 12, y + s - 12)], outline=(156, 112, 36), width=7 * k); d.text((x * k, y * k), '$', font=font(int(s * 1.15)), fill=(132, 92, 28), anchor='mm')
    for x, y, s in ((560, 500, 66), (300, 620, 54), (1490, 230, 70), (1390, 440, 80), (1640, 130, 56), (1660, 410, 50), (190, 520, 48)): coin(x, y, s)
    return im.resize((W, H), Image.LANCZOS)
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    months().save(OUT / 'dr_p03_months.jpg', quality=92); till().save(OUT / 'dr_p03_till.jpg', quality=92); quarter().save(OUT / 'dr_p00_quarter.jpg', quality=92)
    years().save(OUT / 'dr_p00_years.jpg', quality=92); inflow().save(OUT / 'dr_p02_inflow.jpg', quality=92)
