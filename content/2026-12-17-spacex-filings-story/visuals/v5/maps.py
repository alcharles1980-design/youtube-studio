"""The four map pictures of SpaceX v5, drawn from Natural Earth (public domain, naturalearthdata.com; see visuals/sources.yaml).
usage: python maps.py NE_DIR OUT_DIR   (NE_DIR holds ne_50m_land, ne_10m_land, ne_10m_minor_islands, ne_10m_reefs, ne_50m_admin_1_states_provinces_lines .geojson, tag v5.1.2)
Prints the page pixel of each pinned place, so that spec.py's pins sit on it (the map shots do not move)."""
import json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
NE, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
W, H, SS = 1920, 1080, 2
FONT = str(pathlib.Path(__file__).resolve().parents[4] / 'env/fonts')

def geo(name): return json.load(open(NE / f'{name}.geojson'))['features']
def parts(g):
    t, c = g['type'], g['coordinates']
    if t == 'Polygon': return [c[0]]
    if t == 'MultiPolygon': return [p[0] for p in c]
    if t == 'LineString': return [c]
    if t == 'MultiLineString': return c
    return []

def ocean(c0, c1):
    im = Image.new('RGB', (W * SS, H * SS), c1); g = Image.new('L', (192, 108), 0); d = ImageDraw.Draw(g)
    for r in range(90, 0, -2): d.ellipse([96 - r * 1.5, 50 - r, 96 + r * 1.5, 50 + r], fill=int(255 * (1 - r / 90)))
    im.paste(Image.new('RGB', im.size, c0), (0, 0), g.resize(im.size, Image.BICUBIC)); return im

def font(sz):
    f = next((p for p in pathlib.Path(FONT).rglob('*') if 'anton' in p.name.lower() and p.suffix in ('.ttf', '.woff2', '.otf', '.woff')), None)
    return ImageFont.truetype(str(f), sz * SS) if f else ImageFont.load_default(sz * SS)

def text(d, x, y, s, sz, col):
    d.text((x * SS, y * SS), s, font=font(sz), fill=col, anchor='mm', stroke_width=4 * SS, stroke_fill=(3, 14, 30))

def land_layer(im, polys, fill, edge, glow):
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for p in polys:
        if len(p) > 2: d.polygon(p, fill=255)
    halo = m.filter(ImageFilter.GaussianBlur(16))
    im.paste(Image.new('RGB', im.size, glow), (0, 0), halo.point(lambda v: int(v * .7)))
    top, bot = Image.new('RGB', (1, 2)), None
    grad = Image.new('RGB', (1, 2)); grad.putpixel((0, 0), fill[0]); grad.putpixel((0, 1), fill[1])
    im.paste(grad.resize(im.size, Image.BILINEAR), (0, 0), m)
    d = ImageDraw.Draw(im)
    for p in polys:
        if len(p) > 2: d.line(p + [p[0]], fill=edge, width=2 * SS)

def merc(lon0, lon1, lat_c):
    """Equirectangular with true shape at lat_c; lon0..lon1 spans the width."""
    k = W / (lon1 - lon0); ky = k / math.cos(math.radians(lat_c))
    return lambda lon, lat: ((lon - lon0) * k * SS, (H / 2 - (lat - lat_c) * ky) * SS)

def draw_flat(pj, feats, wrap_below=None):
    out = []
    for f in feats:
        for r in parts(f['geometry']):
            add = 360 if wrap_below is not None and sum(x for x, _ in r) / len(r) < wrap_below else 0      # a whole ring moves, never single points
            pts = [pj(x + add, y) for x, y in r]
            if min(x for x, _ in pts) < W * SS and max(x for x, _ in pts) > 0: out.append(pts)
    return out

def save(im, name):
    im.resize((2112, 1188), Image.LANCZOS).save(OUT / f'{name}.jpg', quality=93); print('wrote', name)

# 1. the Pacific, Kwajalein pinned, with the atoll itself enlarged from the 1:10m data
pj = merc(95, 255, 10)
im = ocean((14, 92, 150), (4, 26, 58))
land_layer(im, draw_flat(pj, geo('ne_50m_land'), 5), ((60, 200, 140), (20, 130, 110)), (170, 255, 220), (20, 180, 200))
d = ImageDraw.Draw(im)
kx, ky = pj(167.73, 9.0)
text(d, 1330, 250, 'PACIFIC OCEAN', 58, (150, 205, 240))
text(d, pj(134, -24)[0] / SS, pj(134, -24)[1] / SS, 'AUSTRALIA', 48, (255, 255, 255))
# inset: the atoll's islands and reef, to their own scale
cx, cy, R = 1500, 660, 240      # open ocean: no coast under the inset or its label
d.line([(kx, ky), (cx * SS, cy * SS)], fill=(255, 210, 31), width=3 * SS)
ins = ocean((30, 170, 190), (10, 90, 130)); di = ImageDraw.Draw(ins)
def ij(lon, lat): k = 2 * R / 1.55; return ((cx + (lon - 167.35) * k * math.cos(math.radians(9))) * SS, (cy - (lat - 9.05) * k) * SS)
for name, col in (('ne_10m_reefs', (150, 235, 225)), ('ne_10m_minor_islands', (255, 236, 170)), ('ne_10m_land', (255, 236, 170))):
    for f in geo(name):
        for r in parts(f['geometry']):
            if not any(166.4 < x < 168.3 and 8.4 < y < 9.7 for x, y in r): continue
            p = [ij(x, y) for x, y in r]
            if len(p) > 2 and name != 'ne_10m_reefs': di.polygon(p, fill=col); di.line(p + [p[0]], fill=col, width=3 * SS)
            else: di.line(p, fill=col, width=3 * SS)
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([(cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS], fill=255); im.paste(ins, (0, 0), m)
d = ImageDraw.Draw(im); d.ellipse([(cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS], outline=(255, 210, 31), width=6 * SS)
text(d, cx, cy + R + 44, 'THE ATOLL, ENLARGED', 46, (255, 210, 31))
save(im, 'v5g_p08_map'); print('pin p08', round(kx / SS), round(ky / SS))

# 2 and 4. globes (orthographic)
def globe(name, lon0, lat0, R, cx, cy, c_land):
    im = ocean((12, 22, 64), (2, 4, 14)); d = ImageDraw.Draw(im)
    import random; rnd = random.Random(3)
    for _ in range(500):
        x, y = rnd.random() * W * SS, rnd.random() * H * SS; r = rnd.choice((1, 1, 2)) * SS; d.ellipse([x, y, x + r, y + r], fill=(150, 170, 215))
    halo = Image.new('L', im.size, 0); ImageDraw.Draw(halo).ellipse([(cx - R - 22) * SS, (cy - R - 22) * SS, (cx + R + 22) * SS, (cy + R + 22) * SS], fill=200)
    im.paste(Image.new('RGB', im.size, (40, 150, 255)), (0, 0), halo.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im); d.ellipse([(cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS], fill=(10, 66, 140))
    l0, p0 = math.radians(lon0), math.radians(lat0)
    def pj(lon, lat):
        l, p = math.radians(lon), math.radians(lat)
        c = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
        x = math.cos(p) * math.sin(l - l0); y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)
        if c < 0:      # behind the globe: held on the rim
            n = math.hypot(x, y) or 1; x, y = x / n, y / n
        return ((cx + R * x) * SS, (cy - R * y) * SS), c >= 0
    polys = []
    for f in geo('ne_50m_land'):
        for r in parts(f['geometry']):
            q = [pj(x, y) for x, y in r]
            if any(v for _, v in q): polys.append([p for p, _ in q])
    m = Image.new('L', im.size, 0); dm = ImageDraw.Draw(m)
    for p in polys:
        if len(p) > 2: dm.polygon(p, fill=255)
    im.paste(Image.new('RGB', im.size, c_land), (0, 0), m)
    save(im, name)
    return lambda lon, lat: tuple(round(v / SS) for v in pj(lon, lat)[0])

globe('v5g_p27_map', -85, 20, 300, 960, 540, (50, 190, 130))
pj = globe('v5g_p60_map', -96, 36, 470, 960, 600, (70, 180, 190)); print('pin p60', pj(-96, 36))

# 3. the Gulf coast with Louisiana
pj = merc(-108, -74, 31.5)
im = ocean((16, 110, 165), (6, 40, 80))
land_layer(im, draw_flat(pj, geo('ne_50m_land')), ((225, 170, 70), (160, 105, 55)), (255, 232, 170), (250, 190, 80))
d = ImageDraw.Draw(im)
for f in geo('ne_50m_admin_1_states_provinces_lines'):
    for r in parts(f['geometry']):
        p = [pj(x, y) for x, y in r]
        d.line(p, fill=(255, 240, 200), width=2 * SS)
text(d, pj(-90, 25.6)[0] / SS, pj(-90, 25.6)[1] / SS, 'GULF OF MEXICO', 52, (160, 215, 250))
text(d, pj(-99.5, 31.3)[0] / SS, pj(-99.5, 31.3)[1] / SS, 'TEXAS', 56, (255, 255, 255))
save(im, 'v5g_p48_map'); x, y = pj(-92.4, 30.6); print('pin p48 (the state, not a site)', round(x / SS), round(y / SS))
