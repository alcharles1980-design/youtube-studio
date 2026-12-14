"""Ten-bar charts for chapter 5 and the chapter 7 callback (round 1 fix, 14 Dec 2026), drawn from research/data/edgar_NVDA.csv and the
ledger's data-centre shares (claims.yaml c83, c190-c197, c82). The engine's 'float' chart takes six bars at most, so these are
pictures used as backgrounds (house look: newsprint grid, yellow bars with ink outline, last bar red). Only the end bars carry a
number (the script's own numbers); every fiscal year has its bar and its label. usage: python visuals/charts.py"""
import csv, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE.parent / 'research/data/edgar_NVDA.csv')))
def fy(label): return [int(r['value']) / 1e9 for r in rows if r['label'] == label]   # ten fiscal years, 2017 to 2026, in order
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
INK, RED, YEL, PAPER, GREY = (18, 18, 18), (200, 50, 42), (255, 210, 63), (247, 245, 240), (85, 82, 75)
W, H, OX, OY = 2112, 1188, 96, 63     # canvas as the page shows it: the visible 1920x1080 starts at (96, 63)
def f(p, s): return ImageFont.truetype(p, s)
def canvas():
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    for x in range(OX % 96, W, 96): d.line((x, 0, x, H), fill=(235, 233, 228), width=2)
    for y in range(OY % 96, H, 96): d.line((0, y, W, y), fill=(235, 233, 228), width=2)
    return im, d
def text(d, xy, s, font, fill=INK, anchor='la', spacing=0):
    x, y = xy
    if spacing:
        for ch in s: d.text((x, y), ch, font=font, fill=fill, anchor=anchor); x += d.textlength(ch, font=font) + spacing
    else: d.text((x + 0, y), s, font=font, fill=fill, anchor=anchor)
def chart(name, title, vals, mx, labels, last_red=True, ghost=None, extra=None, step=165, bw=120, x0=170, legend=None):
    im, d = canvas(); V = lambda x, y: (x + OX, y + OY)
    text(d, V(110, 120), title, f(INTER, 38), RED, spacing=4)
    if legend: text(d, V(110, 175), legend, f(INTER, 30), GREY)
    base = 800; d.line((V(130, base), V(1820, base)), fill=INK, width=6)
    for i, v in enumerate(vals):
        x = x0 + i * step; hgt = max(v / mx * 560, 4); red = last_red and i == len(vals) - 1 and extra is None or (last_red and i == len(vals) - 1 and extra is not None and False)
        if ghost:
            gh = ghost[i] / mx * 560
            d.rectangle((*V(x, base - gh), *V(x + bw, base)), outline=GREY, width=4)
        d.rectangle((*V(x, base - hgt), *V(x + bw, base)), fill=RED if (i == len(vals) - 1 and last_red) else YEL, outline=INK, width=6)
        text(d, V(x + bw / 2, 862), f'FY{2017 + i}', f(ANTON, 38), INK, 'ma')
        if labels.get(i): text(d, V(x + bw / 2, base - hgt - 20), labels[i], f(ANTON, 66 if i == len(vals) - 1 else 54), RED if i == len(vals) - 1 else INK, 'ms')
    if extra:
        x = extra['x']; d.line((V(x - 60, 230), V(x - 60, 900)), fill=GREY, width=5)
        for yy in range(230, 900, 40): d.line((V(x - 60, yy), V(x - 60, yy + 20)), fill=PAPER, width=7)
        hgt = extra['v'] / mx * 560
        d.rectangle((*V(x, base - hgt), *V(x + extra['w'], base)), fill=RED, outline=INK, width=6)
        text(d, V(x + extra['w'] / 2, base - hgt - 20), extra['label'], f(ANTON, 66), RED, 'ms')
        for k, line in enumerate(extra['under']): text(d, V(x + extra['w'] / 2, 862 + k * 38), line, f(ANTON, 34), INK, 'ma')
    out = HERE / 'backgrounds' / f'{name}.jpg'; im.save(out, quality=93); print('drew', out.name)
sales, profit = fy('Revenue'), fy('Net income')
assert len(sales) == 10 and len(profit) == 10
chart('chart_sales_10', "NVIDIA'S SALES BY FISCAL YEAR", sales, 216, {0: '$6.9B', 9: '$215.9B'})
chart('chart_profit_10', "NVIDIA'S PROFIT BY FISCAL YEAR, SAME SCALE AS SALES", profit, 216, {}, last_red=True, ghost=sales, legend='THE OUTLINES ARE EACH YEAR\'S SALES')
share = [12, 19.9, 25.0, 27.3, 40.2, 39.4, 55.6, 78.0, 88.3, 89.7]
chart('chart_dc_share_10', "DATA-CENTRE SHARE OF NVIDIA'S SALES, BY FISCAL YEAR", share, 100, {0: '12%', 9: '90%'}, last_red=False, step=140, bw=100,
      extra=dict(x=1660, w=130, v=93, label='93%', under=['QUARTER TO', '25 OCT 2026']))

# Round 3 (14 Dec 2026): the script's red loss bars, 1993 to 1997 (P18). No amounts are in the script, so every bar has the same length and the
# picture says so; 1997 is red for its first three quarters only ("that run of losses ended only in the last months of 1997").
def loss_bars(name='loss_bars_1993_97'):
    """Five red year tiles, 1993 to 1997; 1997 is red for its first three quarters only (round 4: no amounts, no disclaimer)."""
    im, d = canvas(); V = lambda x, y: (x + OX, y + OY)
    x0, step, tw, th, y0 = 150, 330, 270, 420, 330
    for i, yr in enumerate(range(1993, 1998)):
        x = x0 + i * step
        if yr < 1997:
            d.rectangle((*V(x, y0), *V(x + tw, y0 + th)), fill=RED, outline=INK, width=8)
            text(d, V(x + tw / 2, y0 + th / 2 + 10), str(yr), f(ANTON, 110), (255, 255, 255), 'mm')
        else:
            q = th / 4
            d.rectangle((*V(x, y0), *V(x + tw, y0 + 3 * q)), fill=RED, outline=INK, width=8)
            d.rectangle((*V(x, y0 + 3 * q), *V(x + tw, y0 + th)), fill=PAPER, outline=GREY, width=6)
            text(d, V(x + tw / 2, y0 + 3 * q / 2 + 10), str(yr), f(ANTON, 110), (255, 255, 255), 'mm')
            text(d, V(x + tw / 2, y0 + th + 24), 'THE RUN ENDED IN THE LAST MONTHS', f(INTER, 24), GREY, 'ma')
    im.save(HERE / 'backgrounds' / f'{name}.jpg', quality=93); print('drew', name)
loss_bars()
