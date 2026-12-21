"""Charts for the SpaceX video body, drawn to scale with PIL (art-director, 19 Dec 2026). usage: python charts.py [NAME ...]
Every figure comes from script.md's picture notes and claims.yaml (kept in the DATA block below, with the claim id).
Each chart is drawn in SCREEN coordinates (1920x1080, content at least 90 px inside every edge: P23) and saved twice:
  backgrounds/ch_NAME.jpg  as a paragraph background (camera 1.0, 1.0): screen = canvas - (96, 63)
  backgrounds/cv_NAME.jpg  as a COVER picture (spec.py COVER, a card 108% of the frame, object-fit cover): the same picture lands on the same pixels,
                           so a background and its covers never jump when a new stage swaps in.
STAGES: a chart with stages (0, 1, 2) draws a little more each time, so the voice's numbers show as they are said (P25).
Scale rule (P22): every bar of one chart is the same pixels per unit, from zero."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent / 'backgrounds'
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
INK, RED, YEL, PAPER, GREY, GREEN, WHITE = (18, 18, 18), (200, 50, 42), (255, 210, 63), (247, 245, 240), (85, 82, 75), (46, 125, 50), (255, 255, 255)
def F(p, s): return ImageFont.truetype(p, s)
CUR = [None]    # the chart or panel being drawn (set by regen.py): its scene is the backdrop (R17)
def screen():
    import scenes
    im = scenes.backdrop(CUR[0] or 'x', 'dim')       # R17 (r12): a dark, full scene, with the chart on a solid paper panel in front (not a 70% white wash)
    box = (100, 104, 1820, 1016); sh = Image.new('RGB', im.size, (0, 0, 0)); im = Image.blend(im, sh, 0.0)
    panel = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), PAPER); reg = im.crop(box); im.paste(Image.blend(reg, panel, 0.93), box[:2])
    d = ImageDraw.Draw(im); d.rectangle(box, outline=INK, width=8)
    return im, d
def save(name, im):
    bg = Image.new('RGB', (2112, 1188), PAPER); bg.paste(im, (96, 63)); bg.save(HERE / f'ch_{name}.jpg', quality=93)
    k = 2112 / (1.08 * 1920)                    # cover: element 1.08 x frame, image scaled 0.9818 into it, frame centred
    cv = Image.new('RGB', (2112, 1188), PAPER); sc = im.resize((round(1920 * k), round(1080 * k)), Image.LANCZOS)
    cv.paste(sc, (round(0.04 * 1920 * k), round(0.04 * 1080 * k))); cv.save(HERE / f'cv_{name}.jpg', quality=93)
def txt(d, xy, s, font, fill=INK, anchor='la', sp=0):
    x, y = xy
    if sp:
        w = sum(d.textlength(c, font=font) + sp for c in s) - sp
        x = x - (w / 2 if anchor[0] == 'm' else w if anchor[0] == 'r' else 0); anchor = 'l' + anchor[1]
        for c in s: d.text((x, y), c, font=font, fill=fill, anchor=anchor); x += d.textlength(c, font=font) + sp
    else: d.text((x, y), s, font=font, fill=fill, anchor=anchor)
def title(d, s, x=130, y=150): txt(d, (x, y), s, F(INTER, 40), RED, sp=4)
def sub(d, s, x=130, y=202): txt(d, (x, y), s, F(INTER, 32), GREY)
def label_box(d, cx, y, s, size=46, bg=INK, fg=WHITE):
    f = F(ANTON, size); w = d.textlength(s, font=f); h = size + 26; d.rectangle((cx - w / 2 - 18, y, cx + w / 2 + 18, y + h), fill=bg); d.text((cx, y + h / 2 + 2), s, font=f, fill=fg, anchor='mm')
def hatch(d, x0, y0, x1, y1, col, gap=20, wd=5):
    """Fine diagonal stripes a shade darker than the fill: a bar is a textured drawing, not a flat slab (R17 frame fill)."""
    x0, x1 = int(min(x0, x1)) + 7, int(max(x0, x1)) - 7; y0, y1 = int(min(y0, y1)) + 7, int(max(y0, y1)) - 7
    if x1 - x0 < 10 or y1 - y0 < 10: return
    sh = tuple(int(c * 0.84) for c in col[:3]); m = Image.new('L', (x1 - x0, y1 - y0), 0); md = ImageDraw.Draw(m); W_, H_ = m.size
    for k in range(-H_, W_, gap): md.line((k, H_, k + H_, 0), fill=255, width=wd)
    d._image.paste(sh, (x0, y0), m)
def vbar(d, x, base, v, px, w, col, top=None, topcol=INK, inner=None, size=74):
    h = v * px; y0, y1 = (base - h, base) if v >= 0 else (base, base - h)
    d.rectangle((x, y0, x + w, y1), fill=col, outline=INK, width=7); hatch(d, x, y0, x + w, y1, col)
    if top: d.text((x + w / 2, (y0 - 14) if v >= 0 else (y1 + 14)), top, font=F(ANTON, size), fill=topcol, anchor='ms' if v >= 0 else 'ma')
    if inner and abs(h) > 50: d.text((x + w / 2, (y0 + y1) / 2), inner[0], font=F(ANTON, inner[2] if len(inner) > 2 else 52), fill=inner[1], anchor='mm')
def axis(d, y, x0=130, x1=1790): d.line((x0, y, x1, y), fill=INK, width=7)
def hbar(d, x, y, v, px, h, col, lab=None, labcol=INK, size=66, inside=None):
    (d.rectangle((x, y, x + v * px, y + h), fill=col, outline=INK, width=7), hatch(d, x, y, x + v * px, y + h, col)) if v >= 0 else (d.rectangle((x + v * px, y, x, y + h), fill=col, outline=INK, width=7), hatch(d, x + v * px, y, x, y + h, col))
    if lab: d.text(((x + v * px + 22) if v >= 0 else (x + v * px - 22), y + h / 2), lab, font=F(ANTON, size), fill=labcol, anchor='lm' if v >= 0 else 'rm')
def dashed(d, p0, p1, col=RED, w=5, on=16, off=10):
    import math
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); n = int(L // (on + off)) + 1
    for i in range(n):
        a = i * (on + off) / L; b = min(1, (i * (on + off) + on) / L); d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=col, width=w)

# ---- the charts -------------------------------------------------------------------------------------------------
def cots(stage):   # NASA $278M + $118M added = $396M (c11); SpaceX $454M (c125 says 53% of 454+396, our arithmetic)
    im, d = screen(); title(d, 'PAYING FOR THE DEVELOPMENT, 2006 AGREEMENT'); sub(d, 'NASA and SpaceX, millions of dollars, drawn to the same scale'); base = 900; px = 430 / 454
    vbar(d, 420, base, 278, px, 330, YEL, inner=('$278M', INK, 56)); vbar(d, 420, base - 278 * px, 118, px, 330, WHITE, inner=('+$118M ADDED', RED, 44))
    d.text((395, base - 396 * px + 40), '$396M', font=F(ANTON, 80), fill=INK, anchor='rm'); label_box(d, 585, base + 26, 'NASA')
    if stage >= 1:
        vbar(d, 1090, base, 454, px, 330, RED, top='$454M', inner=('SPACEX', WHITE, 56)); label_box(d, 1255, base + 26, 'SPACEX')
        dashed(d, (370, base - 454 * px), (1480, base - 454 * px), INK, 4); txt(d, (1255, 330), '53%, OUR ARITHMETIC', F(ANTON, 58), RED, 'mm')
    axis(d, base); return im
def starlink_sales(stage):   # c68: 3.869 -> 11.387 (script 3.9, 7.6, 11.4); stage 0 axes only, 1 the 2023 bar, 2 all three
    im, d = screen(); title(d, 'STARLINK SALES, DOLLARS BILLION'); sub(d, 'Over the two years to 2025'); base = 880; px = 520 / 11.4
    for i, (y, v, t) in enumerate([('2023', 3.9, '$3.9B'), ('2024', 7.6, '$7.6B'), ('2025', 11.4, '$11.4B')]):
        x = 360 + i * 430
        if stage >= (0 if i == 0 else (1 if i == 2 else 2)): vbar(d, x, base, v, px, 300, RED if i == 2 else YEL, top=t, size=82)
        if stage >= (0 if i == 0 else (1 if i == 2 else 2)): label_box(d, x + 150, base + 26, y)
    axis(d, base); return im
def starlink_profit(stage):   # c-rows: profit 0.47, 2.0, 4.4; rocket sales 2025 4.1
    im, d = screen(); title(d, 'STARLINK OPERATING PROFIT, DOLLARS BILLION'); sub(d, 'Same scale for every bar'); px = 1000 / 4.6; x0 = 420
    rows = [('2023', 0.47, '$0.47B', YEL), ('2024', 2.0, '$2.0B', YEL), ('2025', 4.4, '$4.4B', RED)]
    for i, (y, v, t, c) in enumerate(rows):
        yy = 250 + i * 130; txt(d, (x0 - 30, yy + 48), y, F(ANTON, 60), INK, 'rm'); hbar(d, x0, yy, v, px, 96, c, t, size=70)
    if stage >= 1:
        yy = 250 + 3 * 130 + 60; txt(d, (x0 - 30, yy + 48), 'ROCKETS 2025', F(ANTON, 44), INK, 'rm'); hbar(d, x0, yy, 4.1, px, 96, WHITE, '$4.1B', size=70)
        txt(d, (x0, yy + 120), 'ROCKET BUSINESS: ALL OF ITS SALES', F(INTER, 34), GREY); dashed(d, (x0 + 4.4 * px, 240), (x0 + 4.4 * px, yy + 110), RED)
    d.line((x0, 230, x0, 800 if stage else 640), fill=INK, width=7); return im
def rocket_sales(stage):   # 3.6, 3.8, 4.1 and the 2025 operating result -657M, same scale
    im, d = screen(); title(d, 'ROCKET BUSINESS, DOLLARS BILLION'); sub(d, 'Sales, 2023 to 2025, and the 2025 operating result'); base = 700; px = 330 / 4.1
    for i, (y, v, t) in enumerate([('2023', 3.6, '$3.6B'), ('2024', 3.8, '$3.8B'), ('2025', 4.1, '$4.1B')]):
        x = 220 + i * 340; vbar(d, x, base, v, px, 240, YEL, top=t, size=72)
    for i, y in enumerate(['2023', '2024', '2025']): label_box(d, 220 + i * 340 + 120, 880, y, 40)
    axis(d, base, 130, 1250)
    if stage >= 1:
        vbar(d, 1400, base, -0.657, px, 240, RED, top='-$657M', topcol=RED, size=72); label_box(d, 1520, 880, '2025 RESULT', 40, RED)
        txt(d, (1520, 590), 'OPERATING', F(INTER, 34), GREY, 'ma'); txt(d, (1520, 628), 'RESULT', F(INTER, 34), GREY, 'ma')
        d.line((1250, base, 1790, base), fill=INK, width=7)
    return im
def twotwentyfive(stage):   # Starlink +4.4 green, rockets -0.657 red, same scale
    im, d = screen(); title(d, 'OPERATING RESULT, 2025, DOLLARS BILLION'); sub(d, 'Starlink against the rocket business'); base = 720; px = 290 / 4.4
    vbar(d, 420, base, 4.4, px, 360, GREEN, top='+$4.4B', topcol=GREEN, size=90); label_box(d, 600, 870, 'STARLINK', 52)
    if stage >= 1: vbar(d, 1100, base, -0.657, px, 360, RED, top='-$657M', topcol=RED, size=90); label_box(d, 1280, 870, 'ROCKETS', 52, RED)
    axis(d, base); return im
def group_sales(stage):   # group (recast) 10.4, 14.0, 18.7; operating result 2025 -2.6
    im, d = screen(); title(d, 'GROUP SALES, DOLLARS BILLION'); sub(d, 'Recast to include xAI and X'); base = 780; px = 460 / 18.7
    for i, (y, v, t) in enumerate([('2023', 10.4, '$10.4B'), ('2024', 14.0, '$14.0B'), ('2025', 18.7, '$18.7B')]):
        x = 150 + i * 330; vbar(d, x, base, v, px, 250, RED if i == 2 else YEL, top=t, size=78); label_box(d, x + 125, base + 26, y, 44)
    axis(d, base, 130, 1380)
    if stage >= 1:
        vbar(d, 1500, base, -2.6, px, 240, RED, top='-$2.6B', topcol=RED, size=78); d.line((1380, base, 1790, base), fill=INK, width=7); txt(d, (1620, 560), '2025 OPERATING', F(INTER, 32), GREY, 'ma'); txt(d, (1620, 600), 'RESULT, THE GROUP', F(INTER, 32), GREY, 'ma')
    return im
def ai_vs_starlink(stage):   # AI 2025: sales 3.2, operating loss -6.4; Starlink +4.4; AI building spend 12.7 of 20.7
    im, d = screen(); title(d, 'AI BUSINESS, 2025, DOLLARS BILLION'); sub(d, 'Drawn to the same scale as Starlink'); px = 100; zero = 940
    d.line((zero, 230, zero, 900), fill=INK, width=7)
    hbar(d, zero, 290, 3.2, px, 100, YEL, '$3.2B SALES', size=60); txt(d, (zero - 40, 340), 'AI', F(ANTON, 60), INK, 'rm')
    if stage >= 1:
        hbar(d, zero, 440, -6.4, px, 100, RED, None); txt(d, (zero - 320, 490), '-$6.4B OPERATING LOSS', F(ANTON, 54), WHITE, 'mm'); txt(d, (zero + 40, 490), 'AI', F(ANTON, 60), INK, 'lm')
    if stage >= 2:
        hbar(d, zero, 640, 4.4, px, 100, GREEN, '+$4.4B', GREEN, size=60); txt(d, (zero - 40, 690), 'STARLINK PROFIT', F(ANTON, 54), INK, 'rm')
    return im
def ipo(stage):   # base 75.0, with the extra shares 86.25 (our sum), received after costs 85.7
    im, d = screen(); title(d, 'THE SHARE SALE, DOLLARS BILLION'); sub(d, 'At $135 a share, 11 June 2026 prospectus; closed 15 June 2026'); base = 880; px = 470 / 86.25
    items = [('BASE DEAL', 75.0, '$75.0B', YEL), ('WITH THE EXTRA SHARES (OUR SUM)', 86.25, '$86.25B', WHITE), ('RECEIVED AFTER COSTS', 85.7, '$85.7B', RED)]
    for i, (n, v, t, c) in enumerate(items):
        x = 230 + i * 520
        if stage >= i: vbar(d, x, base, v, px, 330, c, top=t, size=84); label_box(d, x + 165, base + 26, n, 34 if i == 1 else 40, INK)
    axis(d, base); return im
def qthree(stage):    # Q3 2026 sales 14.6 (14.575) up 161% from 5.6
    im, d = screen(); title(d, 'SALES, JULY TO SEPTEMBER, DOLLARS BILLION'); sub(d, 'Third quarter of 2026 against a year earlier'); base = 880; px = 520 / 14.6
    vbar(d, 420, base, 5.6, px, 330, YEL, top='$5.6B'); label_box(d, 585, base + 26, '2025')
    if stage >= 1:
        vbar(d, 1020, base, 14.575, px, 330, RED, top='$14.6B'); label_box(d, 1185, base + 26, '2026')
        txt(d, (1440, 470), '+161%', F(ANTON, 150), RED, 'la'); txt(d, (1440, 672), 'ALL SALES, OUR SUM', F(INTER, 32), GREY, 'la')
    axis(d, base, 130, 1790); return im
def qthreeseg(stage):    # Q3 2026: stage 0 the three bars; 1 same as 0 (spare); 2 + rockets' clause; 3 + Starlink's; 4 + AI's (type >= 4% of the frame; the dish-kit footnote is in the source line, c137)
    im, d = screen(); title(d, 'SALES BY BUSINESS, JULY TO SEPTEMBER 2026'); sub(d, 'Share of $14.6B, drawn to scale'); px = 800 / 52; x0 = 350; bh = 70
    ys = (290, 505, 750)   # AI, STARLINK, ROCKETS (bar tops)
    rows = [('AI', 52, '52%', RED, ys[0]), ('STARLINK', 36, '36%', YEL, ys[1]), ('ROCKETS', 12, '12%', WHITE, ys[2])]
    for n, v, t, col, y in rows:
        txt(d, (x0 - 24, y + bh / 2), n, F(ANTON, 58), INK, 'rm'); hbar(d, x0, y, v, px, bh, col, t, size=60)
    L = x0 + 18; f = F(INTER, 44)
    if stage >= 2: txt(d, (L, ys[2] + bh + 14), 'LAUNCHES $1.13B + GOVERNMENT SPACE PROGRAMMES $0.64B', f, INK)
    if stage >= 3:
        txt(d, (L, ys[1] + bh + 14), 'CONSUMER $3.1B', f, INK); txt(d, (L, ys[1] + bh + 66), 'BUSINESS, GOVERNMENT, PHONE SERVICE $2.1B', f, INK)
    if stage >= 4:
        txt(d, (L, ys[0] + bh + 14), 'ADS ON X $0.54B', f, INK); txt(d, (L, ys[0] + bh + 66), 'COMPUTING, SUBSCRIPTIONS, GROK, CURSOR $7.0B', f, INK)
    d.line((x0, 270, x0, 975), fill=INK, width=7); return im
def opsnine(stage):   # nine months 2026: Starlink +5.211, rockets -1.211, AI -3.295 -> +0.705
    im, d = screen(); title(d, 'OPERATING RESULTS, JANUARY TO SEPTEMBER 2026'); sub(d, 'Dollars billion, our sum from SpaceX figures'); base = 800; px = 420 / 5.211
    top = base - 5.211 * px
    vbar(d, 220, base, 5.211, px, 260, GREEN, top='+$5.2B', topcol=GREEN, size=76); label_box(d, 350, base + 26, 'STARLINK', 42)
    y1 = base - (5.211 - 1.211) * px
    d.rectangle((560 + 40, top, 560 + 40 + 260, y1), fill=RED, outline=INK, width=7); hatch(d, 600, top, 860, y1, RED); d.text((730, (top + y1) / 2), '-$1.2B', font=F(ANTON, 60), fill=WHITE, anchor='mm'); label_box(d, 730, base + 26, 'ROCKETS', 42)
    y2 = y1 + 3.295 * px
    d.rectangle((900 + 40, y1, 900 + 40 + 260, y2), fill=RED, outline=INK, width=7); hatch(d, 940, y1, 1200, y2, RED); d.text((1070, (y1 + y2) / 2), '-$3.3B', font=F(ANTON, 60), fill=WHITE, anchor='mm'); label_box(d, 1070, base + 26, 'AI', 42)
    d.rectangle((1240 + 40, base - 0.705 * px, 1240 + 40 + 260, base), fill=GREEN, outline=INK, width=7); hatch(d, 1280, base - 0.705 * px, 1540, base, GREEN); d.text((1410, base - 0.705 * px - 14), '+$0.7B', font=F(ANTON, 80), fill=GREEN, anchor='ms'); label_box(d, 1410, base + 26, 'GROUP', 42)   # the end bar is in every stage (pictures review r13 finding 12)
    if stage >= 1:
        txt(d, (1410, 340), 'MATCHES SPACEX\'S', F(INTER, 34), INK, 'ma'); txt(d, (1410, 382), 'OWN TOTAL', F(INTER, 34), INK, 'ma')
    axis(d, base); return im
def gap(stage):   # Q3 2026: cash from the business 9.631, building spend 19.593 (AI 84%), gap -9.96
    im, d = screen(); title(d, 'JULY TO SEPTEMBER 2026, DOLLARS BILLION'); sub(d, 'What the business produced against what it spent on building'); base = 880; px = 520 / 19.6
    vbar(d, 380, base, 9.631, px, 340, YEL, top='$9.6B'); label_box(d, 550, base + 26, 'CASH FROM THE BUSINESS', 36)
    if stage >= 1:
        vbar(d, 1020, base, 19.593, px, 340, WHITE, top='$19.6B'); h = 19.593 * px * 0.84
        d.rectangle((1020, base - h, 1360, base), fill=RED, outline=INK, width=7); hatch(d, 1020, base - h, 1360, base, RED); txt(d, (1190, base - h / 2), '84% AI', F(ANTON, 70), WHITE, 'mm'); label_box(d, 1190, base + 26, 'BUILDING SPEND', 40); txt(d, (1190, base - 19.593 * px + (19.593 * px - h) / 2), 'OTHER', F(ANTON, 40), INK, 'mm')
        dashed(d, (720, base - 9.631 * px), (1020, base - 9.631 * px), INK, 4); dashed(d, (720, base - 19.593 * px), (1020, base - 19.593 * px), RED, 4)
        d.line((760, base - 19.593 * px + 6, 760, base - 9.631 * px - 6), fill=RED, width=7)
        txt(d, (880, base - 15.8 * px), 'ABOUT', F(INTER, 28), RED, 'ma'); txt(d, (880, base - 15.8 * px + 34), '-$10B', F(ANTON, 66), RED, 'ma'); txt(d, (880, base - 15.8 * px + 112), 'GAP', F(INTER, 28), RED, 'ma')
    if stage >= 2:
        d.rectangle((1422, 412, 1812, 842), fill=(210, 208, 202)); d.rectangle((1410, 400, 1800, 830), fill=YEL, outline=INK, width=7)
        txt(d, (1435, 425), 'CASH, NOT PROFIT', F(INTER, 30), RED, sp=2)
        for k, l in enumerate(['INCLUDES MONEY', 'PAID UP FRONT;', 'LEAVES OUT', 'EQUIPMENT', 'WEARING OUT']): txt(d, (1435, 480 + k * 62), l, F(ANTON, 48), INK)
    axis(d, base); return im
def cash(stage):   # cash + marketable securities 100.009 -> 89.855
    im, d = screen(); title(d, 'CASH AND MARKETABLE SECURITIES, DOLLARS BILLION'); sub(d, 'End of June 2026 and end of September 2026'); base = 880; px = 500 / 100
    vbar(d, 420, base, 100.0, px, 330, YEL, top='$100.0B'); label_box(d, 585, base + 26, '30 JUNE')
    if stage >= 1:
        vbar(d, 1020, base, 89.9, px, 330, RED, inner=('$89.9B', WHITE, 80)); label_box(d, 1185, base + 26, '30 SEPTEMBER')
        dashed(d, (750, base - 100 * px), (1390, base - 100 * px), INK, 4); txt(d, (1450, base - 95 * px), 'DOWN', F(INTER, 34), RED, 'la'); txt(d, (1450, base - 95 * px + 40), '$10.15B', F(ANTON, 76), RED, 'la')
    axis(d, base); return im
def perdollar(stage):   # building spend per dollar of sales, Q3 2026: Starlink 0.29, rockets 0.91, AI 2.18
    im, d = screen(); title(d, 'BUILDING SPEND PER DOLLAR OF SALES, Q3 2026'); sub(d, 'Our arithmetic, dollars'); px = 520; x0 = 400
    rows = [('STARLINK', 0.29, '$0.29', YEL), ('ROCKETS', 0.91, '$0.91', YEL), ('AI', 2.18, '$2.18', RED)]
    for i, (n, v, t, c) in enumerate(rows):
        if stage >= i: y = 270 + i * 200; txt(d, (x0 - 24, y + 50), n, F(ANTON, 60), INK, 'rm'); hbar(d, x0, y, v, px, 100, c, t, size=78)
    dashed(d, (x0 + 1.0 * px, 240), (x0 + 1.0 * px, 900), INK); txt(d, (x0 + 1.0 * px, 925), 'EVERY DOLLAR OF SALES', F(INTER, 32), INK, 'ma')
    d.line((x0, 230, x0, 900), fill=INK, width=7); return im
def nine(stage):   # nine months 2026 vs 2025: sales 13.7 -> 27.1; building spend 13.8 -> 48.1; segments +2%, +57%, 4.8x (+380%)
    im, d = screen(); title(d, 'JANUARY TO SEPTEMBER, DOLLARS BILLION'); base = 880; px = 520 / 48.1
    if stage >= 1:
        if stage == 1: sub(d, 'Sales, 2025 and 2026')
        vbar(d, 150, base, 13.7, px, 170, YEL, top='$13.7B', size=60); vbar(d, 345, base, 27.1, px, 170, RED, top='$27.1B', size=60); label_box(d, 330, base + 26, 'SALES', 40)
        for x, y_, col in ((150, '2025', INK), (345, '2026', WHITE)): txt(d, (x + 85, base - 34), y_, F(ANTON, 44), col, 'mm')
    if stage >= 2:
        sub(d, 'Sales and building spend, 2025 and 2026')
        vbar(d, 640, base, 13.8, px, 170, YEL, top='$13.8B', size=60); vbar(d, 835, base, 48.1, px, 170, RED, top='$48.1B', size=60); label_box(d, 820, base + 26, 'BUILDING SPEND', 40)
        for x, y_, col in ((640, '2025', INK), (835, '2026', WHITE)): txt(d, (x + 85, base - 34), y_, F(ANTON, 44), col, 'mm')
        txt(d, (920, 520), 'ABOUT', F(INTER, 26), WHITE, 'mm'); txt(d, (920, 580), '3.5x', F(ANTON, 70), WHITE, 'mm')
    axis(d, base, 130, 1080)
    if stage >= 3:
        txt(d, (1160, 250), 'SALES BY BUSINESS, 2026 VS 2025', F(INTER, 30), GREY); px2 = 450 / 380
        for i, (n, v, t, c) in enumerate([('ROCKETS', 2.2, '+2%', WHITE), ('STARLINK', 56.8, '+57%', YEL), ('AI', 380, '4.8x', RED)]):
            y = 320 + i * 190; txt(d, (1160, y), n, F(ANTON, 48), INK, 'la'); hbar(d, 1160, y + 70, v, px2, 70, c, t, size=60)
    return im
def backlog(stage):   # 28.4 -> 63.0 (2.2x); ~67% within a year; 14.1 cloud; Starshield >6; Q3 orders
    im, d = screen(); title(d, 'BACKLOG, DOLLARS BILLION'); sub(d, 'Work customers have signed up for and SpaceX has not yet done'); base = 880; px = 520 / 63
    vbar(d, 190, base, 28.4, px, 280, YEL, top='$28.4B'); label_box(d, 330, base + 26, '31 DEC 2025', 36)
    if stage >= 1:
        vbar(d, 560, base, 63.0, px, 280, RED, top='$63.0B'); label_box(d, 700, base + 26, '30 SEP 2026', 36); txt(d, (900, 250), '2.2x', F(ANTON, 110), RED, 'la'); txt(d, (1150, 290), 'OUR SUM', F(INTER, 30), GREY)
    if stage >= 2:   # about 67% expected as revenue within a year (type >= 4% of the frame)
        d.rectangle((900, 400, 1790, 600), fill=WHITE, outline=INK, width=6); txt(d, (930, 460), 'ABOUT 67% EXPECTED AS', F(INTER, 46), INK, 'lm'); txt(d, (930, 530), 'REVENUE WITHIN A YEAR', F(INTER, 46), INK, 'lm')
    if stage >= 3:   # new orders in Q3 2026 (an ORDER for the Moon, never a landing; stage 4 lights it as the voice names it); drawn alone, at a readable size
        d.rectangle((900, 400, 1790, 690), fill=WHITE, outline=INK, width=6); txt(d, (930, 440), 'NEW ORDERS IN Q3 2026', F(INTER, 44), RED, 'lm', 3)
        txt(d, (930, 520), '3 NASA CREW MISSIONS', F(ANTON, 56), INK, 'lm'); txt(d, (930, 600), '18 NATIONAL SECURITY LAUNCHES', F(ANTON, 56), INK, 'lm')
    if stage >= 4:
        d.rectangle((900, 720, 1790, 990), fill=YEL, outline=INK, width=5)
        for k, l in enumerate(['A CONTRACT TO LAND A', 'PAYLOAD ON THE MOON', 'WITH STARSHIP']): txt(d, (930, 770 + k * 76), l, F(ANTON, 60), INK, 'lm')
    axis(d, base, 130, 830); return im
def launches(stage):    # Q3 2025: 44 launches, Q3 2026: 35. BOTH bars, each with its quarter, in every stage (pictures review r13 finding 1: the stages only change the scene under the chart)
    im, d = screen(); title(d, 'LAUNCHES IN THE THIRD QUARTER'); sub(d, 'Same quarter, a year apart'); base = 880; px = 520 / 44
    vbar(d, 420, base, 44, px, 330, YEL, top='44'); label_box(d, 585, base + 26, 'Q3 2025')
    vbar(d, 1020, base, 35, px, 330, RED, top='35'); label_box(d, 1185, base + 26, 'Q3 2026')
    axis(d, base); return im
def revsub(stage):    # monthly revenue per consumer subscriber: 83 (Q3 2025), 66 (Q2 2026), 69 (Q3 2026)
    im, d = screen(); title(d, 'MONTHLY REVENUE PER CONSUMER SUBSCRIBER, DOLLARS'); sub(d, 'Starlink'); base = 880; px = 520 / 83
    for i, (n, v, c) in enumerate([('Q3 2025', 83, YEL), ('Q2 2026', 66, WHITE), ('Q3 2026', 69, RED)]):
        x = 260 + i * 460; vbar(d, x, base, v, px, 300, c, top=f'${v}'); label_box(d, x + 150, base + 26, n)   # all three bars with their quarter in every stage (finding 2)
    axis(d, base); return im
def good(stage):    # Starlink Q3 operating profit 2.4 vs 1.2 a year earlier; AI +431M
    im, d = screen(); title(d, 'STARLINK OPERATING PROFIT, JULY TO SEPTEMBER'); sub(d, 'Dollars billion, third quarter of 2026 against 2025'); base = 810; px = 450 / 2.4
    vbar(d, 280, base, 1.2, px, 300, YEL, top='$1.2B'); label_box(d, 430, base + 26, 'Q3 2025')
    if stage >= 1: vbar(d, 700, base, 2.4, px, 300, GREEN, top='$2.4B', topcol=INK); label_box(d, 850, base + 26, 'Q3 2026')
    axis(d, base, 130, 1000)
    if stage >= 2:
        d.rectangle((1330, 400, 1790, 760), fill=WHITE, outline=INK, width=7); txt(d, (1560, 440), 'AI BUSINESS', F(INTER, 34), RED, 'ma', 3); txt(d, (1560, 500), '+$431M', F(ANTON, 100), GREEN, 'ma'); txt(d, (1560, 625), 'FIRST OPERATING PROFIT', F(INTER, 28), INK, 'ma'); txt(d, (1560, 662), "IN SPACEX'S PUBLISHED", F(INTER, 28), INK, 'ma'); txt(d, (1560, 699), 'FIGURES', F(INTER, 28), INK, 'ma')
    return im
def reuse(stage):    # over 540 of about 650 orbital launches on reused rockets; one booster reflown 34 times
    im, d = screen(); px = 1100 / 650; x0 = 330
    txt(d, (130, 150), "ORBITAL LAUNCHES, SPACEX'S OWN COUNT", F(INTER, 40), RED, sp=4); txt(d, (130, 202), 'Launches to 31 March 2026', F(INTER, 32), GREY); txt(d, (130, 535), "ORBITAL LAUNCHES: ALL, AND ON REUSED ROCKETS", F(INTER, 32), GREY)
    txt(d, (x0 - 24, 295), 'ALL', F(ANTON, 56), INK, 'rm'); hbar(d, x0, 245, 650, px, 100, YEL, 'ABOUT 650', INK, 66) if False else None
    d.rectangle((x0, 245, x0 + 650 * px, 345), fill=YEL, outline=INK, width=7); txt(d, (x0 + 650 * px - 22, 295), 'ABOUT 650', F(ANTON, 64), INK, 'rm')
    txt(d, (x0 - 24, 455), 'REUSED', F(ANTON, 50), INK, 'rm'); d.rectangle((x0, 405, x0 + 540 * px, 505), fill=RED, outline=INK, width=7); txt(d, (x0 + 540 * px - 22, 455), 'OVER 540', F(ANTON, 64), WHITE, 'rm')
    if stage >= 1:
        txt(d, (130, 600), 'ONE BOOSTER, FLOWN AGAIN AND AGAIN', F(INTER, 34), RED, sp=3)
        for i in range(34):
            r, c = divmod(i, 17); x = 150 + c * 98; y = 670 + r * 140; d.rounded_rectangle((x, y, x + 74, y + 100), 14, fill=WHITE, outline=INK, width=5); txt(d, (x + 37, y + 50), str(i + 1), F(ANTON, 42), INK, 'mm')
        txt(d, (130, 960), '34 REFLIGHTS', F(ANTON, 60), RED, 'la')
    return im
CH = dict(cots=(cots, 2), starlink_sales=(starlink_sales, 3), starlink_profit=(starlink_profit, 2), rocket_sales=(rocket_sales, 2), twotwentyfive=(twotwentyfive, 2), group_sales=(group_sales, 2),
          ai_vs_starlink=(ai_vs_starlink, 3), ipo=(ipo, 3), qthree=(qthree, 2), qthreeseg=(qthreeseg, 5), opsnine=(opsnine, 2), gap=(gap, 3), cash=(cash, 2), perdollar=(perdollar, 3), nine=(nine, 4),
          backlog=(backlog, 5), launches=(launches, 3), revsub=(revsub, 3), good=(good, 3), reuse=(reuse, 2))

def plate(boxes, ttl=None, subt=None):
    """text boxes: (x, y, w, h, kicker, big_lines, small_lines, fill). Sizes: kicker 34, big 56, small 36 (phone legible)."""
    im, d = screen()
    if ttl: title(d, ttl)
    if subt: sub(d, subt)
    for x, y, w, h, k, big, small, fill in boxes:
        nw = max([d.textlength(k or '', font=F(INTER, 34)) + 2 * len(k or '')] + [d.textlength(b, font=F(ANTON, 58)) for b in big] + [d.textlength(t, font=F(INTER, 36)) for t in small])
        w = min(w, int(nw) + 70); h = 24 + (54 if k else 0) + 70 * len(big) + (6 + 48 * len(small) if small else 0) + 18
        d.rectangle((x + 12, y + 12, x + w + 12, y + h + 12), fill=(210, 208, 202)); d.rectangle((x, y, x + w, y + h), fill=fill, outline=INK, width=7)
        yy = y + 24
        if k: txt(d, (x + 28, yy), k, F(INTER, 34), RED, sp=2); yy += 54
        for b in big: txt(d, (x + 28, yy), b, F(ANTON, 58), INK); yy += 70
        for t in small: txt(d, (x + 28, yy + 6), t, F(INTER, 36), GREY); yy += 48
    return im
def attempts(stage):   # Falcon 1: March 2006, March 2007, August 2008 failed; 28 September 2008 orbit
    im, d = screen(); title(d, 'FALCON 1: FOUR TRIES'); sub(d, 'Three failures, then orbit')
    for i, (a, dt) in enumerate([('ATTEMPT 1', 'MARCH 2006'), ('ATTEMPT 2', 'MARCH 2007'), ('ATTEMPT 3', 'AUGUST 2008'), ('ATTEMPT 4', '28 SEPTEMBER 2008')]):
        x = 130 + i * 440
        if i == 3 and stage < 1: continue
        d.rectangle((x, 300, x + 400, 760), fill=WHITE, outline=INK, width=7); txt(d, (x + 200, 350), a, F(ANTON, 56), INK, 'ma'); txt(d, (x + 200, 700), dt, F(INTER, 36), INK, 'ma')
        if i < 3: d.line((x + 110, 440, x + 290, 620), fill=RED, width=22); d.line((x + 290, 440, x + 110, 620), fill=RED, width=22)
        else: d.line((x + 100, 540, x + 175, 620), fill=GREEN, width=24); d.line((x + 175, 620, x + 305, 430), fill=GREEN, width=24); txt(d, (x + 200, 780), 'ORBIT', F(ANTON, 70), GREEN, 'ma')
    return im
def reasons(stage):    # SpaceX's own reasons for Q3 growth
    b = [(130, 250, 820, 420, 'CLOUD CONTRACTS, E.G. ANTHROPIC', ['$1.25B A MONTH TO MAY 2029'], ['AGREED MAY 2026','EITHER SIDE MAY END THEM AFTER', 'THE FIRST THREE MONTHS, ON', '90 DAYS\u2019 NOTICE'], WHITE)]
    if stage >= 1: b.append((130, 720, 820, 200, 'ALSO', ['MORE USE OF GROK'], [], YEL))
    if stage >= 2: b.append((1000, 250, 790, 420, 'CURSOR, BOUGHT 14 AUG 2026', ['VALUED AT $60B,', 'PAID IN SPACEX SHARES'], ['$608M OF SALES TO 30 SEP'], WHITE))
    return plate(b, "SPACEX'S OWN REASONS", 'Third quarter of 2026')
def compute(stage):   # stage 0: the count; 1: + the GPU equipment lease (under the lease sentence). Big plates sized to fill the paper panel (pictures review r13 finding 7: a small plate in one corner left the panel half blank)
    im, d = screen(); title(d, 'BUILDING THE COMPUTING')
    def box(x, y, w, h, k, big, small, fill=WHITE, bs=150, ss=46, ks=40):
        d.rectangle((x + 14, y + 14, x + w + 14, y + h + 14), fill=(210, 208, 202)); d.rectangle((x, y, x + w, y + h), fill=fill, outline=INK, width=7)
        txt(d, (x + 40, y + 34), k, F(INTER, ks), RED, sp=2); txt(d, (x + 40, y + 100), big, F(ANTON, bs), INK)
        for j, t in enumerate(small): txt(d, (x + 40, y + 100 + bs + 40 + j * (ss + 10)), t, F(INTER, ss), GREY)
    if stage == 0: box(260, 290, 1400, 520, 'NAMEPLATE COMPUTE, 30 SEP 2026', '1.7 GIGAWATTS', ["SPACEX'S COUNT", 'UP FROM 0.6 GW A YEAR EARLIER'], bs=190, ss=58)
    else:
        box(140, 300, 850, 500, 'NAMEPLATE COMPUTE, 30 SEP 2026', '1.7 GIGAWATTS', ["SPACEX'S COUNT", 'UP FROM 0.6 GW A YEAR EARLIER'], bs=100, ss=36, ks=32)
        box(1020, 300, 760, 500, 'GPU EQUIPMENT LEASE, 1 DEC 2026', 'UP TO $51.3B', ['FROM AN APOLLO-LINKED ENTITY', 'AT AN AVERAGE RATE OF ABOUT 8.28%', 'IT BUYS IT, THEN LEASES IT TO SPACEX'], bs=100, ss=34, ks=32)
    return im
def customer_b(stage):   # the 10-Q's "Customer B": a faceless silhouette (ours, not a person) and the card; 34.5% of revenue, Jul-Sep 2026 (c152). Right side left free for the Analyst.
    im, d = screen(); title(d, 'ONE CUSTOMER, JULY TO SEPTEMBER 2026')
    d.ellipse((200, 300, 400, 500), fill=GREY, outline=INK, width=7); d.pieslice((80, 520, 520, 960), 180, 360, fill=GREY, outline=INK, width=7)
    txt(d, (300, 400), '?', F(ANTON, 130), WHITE, 'mm')
    d.rectangle((622, 262, 1430, 862), fill=(210, 208, 202)); d.rectangle((610, 250, 1418, 850), fill=WHITE, outline=INK, width=7)
    txt(d, (645, 290), "CUSTOMER B (THE FILING'S LABEL)", F(INTER, 34), RED, sp=2); txt(d, (645, 345), 'NOT NAMED', F(INTER, 34), GREY)
    txt(d, (645, 430), 'A CUSTOMER OF THE AI BUSINESS', F(ANTON, 52), INK); txt(d, (645, 520), '34.5%', F(ANTON, 160), RED)
    txt(d, (645, 735), "OF SPACEX'S REVENUE,", F(ANTON, 42), INK); txt(d, (645, 785), 'JULY TO SEPTEMBER 2026', F(ANTON, 42), INK)
    return im
def doc(stage):   # a public document page WITH ITS REAL WORDS (v2, 19 Dec 2026: no grey placeholder lines; panels.doc). 0 424B4 Corporate Information; 1 424B4 risk factor; 2 NASA history ch.5; 3 424B4 landing words; 4 10-Q Customer B; 5 10-Q special committee
    import panels
    S = [dict(kick='SPACEX 424B4 PROSPECTUS, 11 JUN 2026', head='CORPORATE INFORMATION', quote='We were founded and incorporated as Space Exploration Technologies Corp., a Delaware corporation, on March 14, 2002', gloss='INCORPORATED = THE COMPANY WAS LEGALLY CREATED'),
         dict(kick='SPACEX 424B4 PROSPECTUS, RISK FACTORS', head='ONE OF THE RISKS IT LISTS', quote='We are highly dependent on the continued service and performance of Mr. Musk, whose leadership, vision, and expertise are critical to the development of our technologies and the execution of our business strategy.', gloss='A RISK FACTOR = A WARNING TO SHARE BUYERS'),
         None,
         dict(kick='SPACEX 424B4 PROSPECTUS, 11 JUN 2026', head='SPACEX\'S OWN WORDS', quote='In December 2015, we achieved what many deemed impossible: landing a rocket launched to space back on Earth.', gloss='A ROCKET THAT LANDS CAN FLY AGAIN'),
         dict(kick='SPACEX 10-Q, Q3 2026, CONCENTRATION OF RISK', head='ONE CUSTOMER, NOT NAMED', quote='revenue from Customer B relates to the SI segment', gloss='ONE BUYER: 34.5% OF REVENUE, JUL-SEP 2026'),
         dict(kick='SPACEX 10-Q, Q3 2026', head='THE BOARD\'S WORDS', quote='our board of directors has formed a special committee to evaluate a potential combination between SpaceX and Tesla, Inc.', gloss='A COMBINATION = TWO COMPANIES JOINING')][stage]
    CUR[0] = f'doc{stage}'
    if S is None: return doc_nasa()
    return panels.doc(S, 1)
def doc_nasa():   # the NASA document page (own function: its $278 million is NASA's, not the other pages')
    import panels
    S = [dict(kick='NASA SP-2014-617, CHAPTER 5', head='THE 2006 AGREEMENT', quote='In August of 2006 NASA awarded SpaceX its COTS Space Act Agreement worth $278 million, to be paid in increments upon successful milestone completion', gloss='A MILESTONE = AN AGREED JOB, PAID WHEN IT IS DONE')]
    return panels.doc(S[0], 1)
def vote_pie(stage):   # 424B4 after the sale: Musk about 82.3% of the votes (c-row), the rest 17.7%
    import math
    im, d = screen(); title(d, 'PROSPECTUS: VOTES AFTER THE SHARE SALE (ABOUT)'); cx, cy, r = 1250, 520, 330
    d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.823, fill=RED, outline=INK, width=8); d.pieslice((cx - r, cy - r, cx + r, cy + r), -90 + 360 * 0.823, 270, fill=WHITE, outline=INK, width=8)
    txt(d, (cx + 20, cy + 110), '82.3%', F(ANTON, 150), WHITE, 'mm')
    txt(d, (130, 330), "MUSK'S SHARE OF THE VOTES", F(ANTON, 54), RED); txt(d, (130, 410), 'ALL OTHER HOLDERS: 17.7%', F(ANTON, 54), INK)
    return im
def orbit_plan(stage):   # P49 S3: the satellite as a plan, dashed, and a 2026 to 2028 strip (no result drawn)
    import random
    import scenes; im = scenes.backdrop('orbit_plan', 'dimdeep'); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(160): x, y = r.randrange(1920), r.randrange(1080); d.ellipse((x, y, x + 3, y + 3), fill=(220, 220, 235))
    W_ = (240, 240, 245)
    def dbox(x0, y0, x1, y1):
        dashed(d, (x0, y0), (x1, y0), W_, 6); dashed(d, (x1, y0), (x1, y1), W_, 6); dashed(d, (x1, y1), (x0, y1), W_, 6); dashed(d, (x0, y1), (x0, y0), W_, 6)
    dbox(1080, 600, 1440, 760); dbox(720, 630, 1060, 730); dbox(1460, 630, 1800, 730)
    for k in range(1, 4): dashed(d, (720 + k * 85, 630), (720 + k * 85, 730), (150, 170, 220), 3); dashed(d, (1460 + k * 85, 630), (1460 + k * 85, 730), (150, 170, 220), 3)
    txt(d, (1260, 800), 'ORBITAL AI COMPUTE SATELLITE: A PLAN', F(INTER, 34), W_, 'mm')
    d.line((760, 880, 1700, 880), fill=W_, width=6)
    for x, t in ((760, '2026'), (1700, '2028')): d.line((x, 855, x, 905), fill=W_, width=6); txt(d, (x, 950), t, F(ANTON, 54), W_, 'mm')
    txt(d, (1700, 830), 'AS EARLY AS', F(INTER, 30), (255, 210, 63), 'mm')
    return im
def payslip(stage):   # P16 (v2): the wages plate, real words
    import panels; return panels.draw('wages', 0)
def calendar(stage):   # P58: a wall-calendar page, no dates drawn
    im, d = screen(); x0, y0, w_, h_ = 460, 250, 1000, 700
    d.rectangle((x0 + 16, y0 + 16, x0 + w_ + 16, y0 + h_ + 16), fill=(210, 208, 202)); d.rectangle((x0, y0, x0 + w_, y0 + h_), fill=WHITE, outline=INK, width=7); d.rectangle((x0, y0, x0 + w_, y0 + 110), fill=RED, outline=INK, width=7)
    txt(d, (x0 + w_ // 2, y0 + 55), 'NEXT QUARTERLY RESULTS', F(ANTON, 60), WHITE, 'mm')
    for k, n in enumerate(['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']): txt(d, (x0 + 70 + k * 140, y0 + 150), n, F(INTER, 28), GREY, 'mm')
    for rr in range(5):
        for cc in range(7): d.rectangle((x0 + cc * 140 + 6, y0 + 180 + rr * 100 + 6, x0 + cc * 140 + 134, y0 + 180 + rr * 100 + 96), outline=(190, 188, 182), width=3)
    txt(d, (x0 + w_ // 2, y0 + 400), '?', F(ANTON, 330), (215, 60, 50), 'mm'); label_box(d, x0 + w_ // 2, y0 + 560, 'DATE NOT YET ANNOUNCED', 56, YEL, INK)
    return im
def words(stage):
    b = [(130, 260, 800, 520, "NASA'S HISTORY OF THE 2006 DEAL", ['"TO BE PAID IN INCREMENTS', 'UPON SUCCESSFUL', 'MILESTONE COMPLETION"'], ['NASA SP-2014-617, chapter 5'], WHITE)]
    if stage >= 1: b.append((990, 260, 800, 520, 'SPACEX PROSPECTUS, 2026', ['"TO FUND OUR', 'GROWTH STRATEGY"'], ['Use of Proceeds, share sale'], YEL))
    return plate(b)
def payers(stage):   # stage 0 = empty staircase; stage s = first s+1 steps shown (1..3); stage 4 = all four + the gap pair
    im, d = screen(); steps = [('PRIVATE MONEY', 'FROM 2002'), ('NASA', 'MILESTONES, DELIVERIES'), ('STARLINK CUSTOMERS', 'EVERY MONTH'), ('SHARE AND BOND BUYERS', 'FROM JUNE 2026')]
    n = [1, 2, 3, 4, 4][stage]
    for i in range(n):
        x = 130 + i * 420; y = 700 - i * 130; col = YEL if i % 2 == 0 else WHITE
        d.rectangle((x + 10, y + 10, x + 390, y + 200), fill=(210, 208, 202)); d.rectangle((x, y, x + 380, y + 190), fill=col, outline=INK, width=7)
        txt(d, (x + 190, y + 64), steps[i][0], F(ANTON, 54 if len(steps[i][0]) < 16 else (44 if len(steps[i][0]) < 20 else 36)), INK, 'mm'); txt(d, (x + 190, y + 140), steps[i][1], F(INTER, 28), GREY, 'mm')
    if stage >= 4:
        px = 9; txt(d, (130, 170), 'JULY TO SEPTEMBER 2026', F(INTER, 30), GREY, 'la')
        d.rectangle((130, 220, 130 + 19.6 * px * 2, 270), fill=RED, outline=INK, width=6); txt(d, (130 + 19.6 * px * 2 + 14, 245), '$19.6B BUILDING, JUL-SEP 2026', F(ANTON, 40), INK, 'lm')
        d.rectangle((130, 300, 130 + 9.6 * px * 2, 350), fill=YEL, outline=INK, width=6); txt(d, (130 + 9.6 * px * 2 + 14, 325), '$9.6B CASH FROM THE BUSINESS, JUL-SEP 2026 (OUR SUM)', F(ANTON, 34), INK, 'lm')
        txt(d, (130, 385), 'GAP ABOUT $10B', F(ANTON, 44), RED, 'la')
    return im
CH.update(attempts=(attempts, 2), reasons=(reasons, 3), compute=(compute, 2), words=(words, 2), payers=(payers, 5))

def pfaa(stage):   # Part 1: the FAA's words on Falcon 1's fourth flight (script Chapter 1 last line)
    return plate([(130, 260, 1660, 520, 'FAA, 2008 YEAR IN REVIEW', ['FIRST SUCCESSFUL ORBITAL FLIGHT OF A', 'PRIVATELY DEVELOPED AND OPERATED', 'LIQUID-FUELLED ROCKET'], ['Falcon 1, 28 September 2008'], YEL)], 'FALCON 1 REACHED ORBIT')
CH.update(pfaa=(pfaa, 1))

def pnoteone(stage):   # P31 (v2): the filing's own words, not a grey page
    import panels; return panels.draw('recast', 0)
CH.update(pnoteone=(pnoteone, 1))

def lead_risk(stage):   # Part 4 (lead fix): the risk factor's first words, on a plate so it replaces the voting pie cleanly
    return plate([(130, 280, 1660, 420, 'RISK FACTORS, SPACEX 424B4', ['"WE ARE HIGHLY DEPENDENT ON THE', 'CONTINUED SERVICE AND PERFORMANCE', 'OF MR. MUSK"'], [], YEL)], 'ONE OF THE RISKS THE PROSPECTUS LISTS')
CH.update(lead_risk=(lead_risk, 1), customer_b=(customer_b, 1), doc=(doc, 6), vote_pie=(vote_pie, 1), orbit_plan=(orbit_plan, 1), payslip=(payslip, 1), calendar=(calendar, 1))
import panels; panels.register(CH)    # v2 information panels (visuals/panels.py)
if __name__ == '__main__':
    for n in (sys.argv[1:] or CH):
        fn, k = CH[n]
        for s in range(k):
            save(f'{n}_{s}', fn(s))
        print('drew', n, k)
