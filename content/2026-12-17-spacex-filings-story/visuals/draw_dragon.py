"""Dragon drawn by hand (PIL), art-director 19 Dec 2026: a blunt cone capsule on a trunk, at a station module. usage: python draw_dragon.py
Writes backgrounds/dragon_a.jpg (approaching the port), dragon_b.jpg (docked), dragon_c.jpg (docked, seen from the other side). 2112x1188 like the other scenes."""
import pathlib, random
from PIL import Image, ImageDraw
OUT = pathlib.Path(__file__).resolve().parent / 'backgrounds'
INK = (28, 28, 34); WHITE = (244, 243, 238); GREYW = (206, 208, 212); PANEL = (36, 70, 140); PANEL2 = (60, 100, 170); HEAT = (92, 70, 58)
def scene(gap, flip=False, seed=3):
    W, H = 2112, 1188; im = Image.new('RGB', (W, H), (10, 12, 26)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(260): x, y = r.randrange(W), r.randrange(H); d.ellipse((x, y, x + 3, y + 3), fill=(220, 220, 235))
    d.ellipse((-700, 880, 2800, 3300), fill=(60, 110, 175), outline=(150, 200, 235), width=10)          # Earth, with an atmosphere rim
    for cx, cy, a, b in [(300, 1050, 260, 70), (800, 1010, 180, 50), (1500, 1000, 300, 60), (1950, 1060, 200, 70)]: d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(96, 150, 95))
    base = im; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # the station + Dragon go on their own layer, scaled to the upper right
    # station module: a long white cylinder along the right, a docking port on its left end, big solar arrays
    mx0, mx1, my0, my1 = 1120, 2060, 380, 600; mid = (my0 + my1) // 2
    d.rounded_rectangle((mx0, my0, mx1, my1), 40, fill=WHITE, outline=INK, width=6)
    for x in range(mx0 + 90, mx1 - 40, 130): d.line((x, my0 + 4, x, my1 - 4), fill=GREYW, width=5)
    d.rectangle((mx0 - 46, mid - 52, mx0, mid + 52), fill=GREYW, outline=INK, width=6)                   # the port
    for (x0, y0, y1) in [(1480, 90, 380), (1480, 600, 890)]:
        d.rectangle((x0, y0, x0 + 330, y1), fill=PANEL, outline=INK, width=6)
        for k in range(1, 5): d.line((x0 + k * 66, y0, x0 + k * 66, y1), fill=PANEL2, width=3)
        for k in range(1, 4): d.line((x0, y0 + k * (y1 - y0) // 4, x0 + 330, y0 + k * (y1 - y0) // 4), fill=PANEL2, width=3)
        d.line((x0 + 165, y0 if y0 > mid else y1, x0 + 165, my0 if y0 < mid else my1), fill=INK, width=8)
    # Dragon: nose cone (points right, at the port), blunt; the capsule widens to the heat shield; behind it the trunk with its solar strip
    nx = mx0 - 46 - gap                                  # x of the nose tip
    d.polygon([(nx, mid - 30), (nx - 250, mid - 120), (nx - 250, mid + 120), (nx, mid + 30)], fill=WHITE, outline=INK)
    d.line([(nx, mid - 30), (nx - 250, mid - 120), (nx - 250, mid + 120), (nx, mid + 30), (nx, mid - 30)], fill=INK, width=6)
    d.rectangle((nx - 26, mid - 36, nx, mid + 36), fill=GREYW, outline=INK, width=6)                      # the docking hatch
    d.ellipse((nx - 150, mid - 20, nx - 106, mid + 20), fill=INK)                                          # a window
    d.rectangle((nx - 270, mid - 124, nx - 250, mid + 124), fill=HEAT, outline=INK, width=6)               # heat shield
    tx0, tx1 = nx - 560, nx - 270
    d.rectangle((tx0, mid - 112, tx1, mid + 112), fill=WHITE, outline=INK, width=6)                       # the trunk
    d.rectangle((tx0 + 20, mid - 112, tx1 - 20, mid - 40), fill=(20, 24, 40), outline=INK, width=4)       # solar cells on its skin
    for k in range(1, 6): d.line((tx0 + 20 + k * (tx1 - tx0 - 40) // 6, mid - 112, tx0 + 20 + k * (tx1 - tx0 - 40) // 6, mid - 40), fill=PANEL2, width=2)
    d.polygon([(tx0, mid - 112), (tx0 + 70, mid - 190), (tx0 + 130, mid - 112)], fill=GREYW, outline=INK); d.polygon([(tx0, mid + 112), (tx0 + 70, mid + 190), (tx0 + 130, mid + 112)], fill=GREYW, outline=INK)   # two fins
    box = im.getbbox(); grp = im.crop(box); k = 0.52; grp = grp.resize((round(grp.width * k), round(grp.height * k)), Image.LANCZOS)
    base.paste(grp, (W - 60 - grp.width, 90), grp); im = base.convert('RGB')
    if flip: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    return im
if __name__ == '__main__':
    scene(240).save(OUT / 'dragon_a.jpg', quality=93); scene(0).save(OUT / 'dragon_b.jpg', quality=93); scene(0, True, 9).save(OUT / 'dragon_c.jpg', quality=93); print('drew dragon_a, dragon_b, dragon_c')
