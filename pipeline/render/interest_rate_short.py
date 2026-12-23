import sys, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/Inter-"
def font(w, s): return ImageFont.truetype(f"{F}{w}.otf", s)

BG = (11, 18, 32); CARD = (22, 32, 52); WHITE = (241, 245, 249); MUTED = (148, 163, 184)
GREEN = (34, 197, 94); AMBER = (245, 158, 11)

DUR = [3.301, 5.071, 2.511 + 0.45]
CAPS = ["An interest rate is the price of borrowing money.",
        "Borrow $100 at 5%, and you pay back $105.",
        "Save it instead, and the bank pays you."]

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, b): return clamp((t - a) / (b - a))

def blend(c, a):  # colour faded toward bg by alpha a
    return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def ctext(d, y, s, f, col, a=1.0, x=W // 2):
    if a <= 0: return
    d.text((x, y), s, font=f, fill=blend(col, a), anchor="mm")

def caption(d, i, t):
    a = ease(prog(t, 0, 0.25))
    f = font("SemiBold", 46)
    words = CAPS[i].split(); lines = []; cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > 880: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    h = 70 * len(lines) + 40; y0 = 1640 - h // 2
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 28, fill=blend((30, 41, 64), a))
    for k, ln in enumerate(lines):
        ctext(d, y0 + 55 + 70 * k, ln, f, WHITE, a)

def header(d):
    d.text((70, 110), "MONEY IN 10 SECONDS", font=font("Bold", 34), fill=MUTED)
    d.rectangle((70, 160, 190, 166), fill=GREEN)

def scene0(d, t):
    header(d)
    a = ease(prog(t, 0.0, 0.5)); dy = int(60 * (1 - a))
    ctext(d, 520 + dy, "What is an", font("Bold", 70), MUTED, a)
    ctext(d, 630 + dy, "INTEREST RATE?", font("Black", 104), WHITE, a)
    # % coin
    s = back(prog(t, 0.6, 1.2)); r = int(170 * s)
    if r > 2:
        cx, cy = W // 2, 960
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=AMBER)
        d.ellipse((cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18), outline=(255, 200, 90), width=8)
        if r > 60: ctext(d, cy + 6, "%", font("Black", int(190 * s)), BG)
    b = ease(prog(t, 1.5, 2.1))
    ctext(d, 1250, "= the price of", font("SemiBold", 64), WHITE, b)
    ctext(d, 1335, "borrowing money", font("Black", 76), GREEN, b)

def card(d, x0, y0, x1, y1, a):
    d.rounded_rectangle((x0, y0, x1, y1), 36, fill=blend(CARD, a))

def scene1(d, t):
    header(d)
    a = ease(prog(t, 0.0, 0.4))
    card(d, 70, 300, 505, 620, a)
    ctext(d, 370, "YOU BORROW", font("Bold", 38), MUTED, a, x=295)
    ctext(d, 490, "$100", font("Black", 120), GREEN, a, x=295)
    # arrow
    p = ease(prog(t, 0.5, 1.0))
    if p > 0:
        d.polygon([(515, 425), (515 + int(40 * p), 460), (515, 495)], fill=blend(WHITE, p))
    b = ease(prog(t, 0.9, 1.3))
    card(d, 575, 300, 1010, 620, b)
    ctext(d, 370, "YOU PAY BACK", font("Bold", 38), MUTED, b, x=785)
    n = 100 + 5 * ease(prog(t, 1.6, 3.0))
    ctext(d, 490, f"${n:.0f}", font("Black", 120), WHITE, b, x=785)
    # bars
    base = 1400; scale = 5.0
    g = ease(prog(t, 0.3, 1.2))
    h100 = int(100 * scale * g)
    d.rounded_rectangle((200, base - h100, 440, base), 18, fill=GREEN) if h100 > 20 else None
    h2 = int(100 * scale * ease(prog(t, 1.1, 1.9)))
    if h2 > 20: d.rounded_rectangle((640, base - h2, 880, base), 18, fill=GREEN)
    e = ease(prog(t, 1.6, 3.0)); h5 = int(5 * scale * 4 * e)  # 5% shown 4x tall so it reads
    if h5 > 2:
        top = base - h2
        d.rounded_rectangle((640, top - h5, 880, top + 10), 12, fill=AMBER)
    ctext(d, base + 50, "Borrowed", font("SemiBold", 40), MUTED, g, x=320)
    ctext(d, base + 50, "Repaid", font("SemiBold", 40), MUTED, ease(prog(t, 1.1, 1.9)), x=760)
    c = back(prog(t, 2.6, 3.2))
    if c > 0.05:
        f = font("Black", max(8, int(42 * c)))
        d.rounded_rectangle((560, 660, 1010, 760), 30, fill=AMBER)
        ctext(d, 712, "+$5 = 5% interest", f, BG, x=785)

def scene2(d, t):
    header(d)
    a = ease(prog(t, 0.0, 0.4))
    ctext(d, 400, "Flip it:", font("Bold", 64), MUTED, a)
    ctext(d, 500, "SAVE IT", font("Black", 110), WHITE, a)
    # bank icon
    cx, cy = W // 2, 900; s = back(prog(t, 0.2, 0.8))
    if s > 0.05:
        w = int(220 * s); col = blend(WHITE, min(1, s))
        d.polygon([(cx - w - 30, cy - int(60 * s)), (cx, cy - int(180 * s)), (cx + w + 30, cy - int(60 * s))], fill=col)
        for k in range(4):
            x = cx - w + int(k * (2 * w) / 3)
            d.rectangle((x - int(18 * s), cy - int(40 * s), x + int(18 * s), cy + int(150 * s)), fill=col)
        d.rectangle((cx - w - 30, cy + int(160 * s), cx + w + 30, cy + int(200 * s)), fill=col)
    # coin flying out to "you"
    p = ease(prog(t, 0.9, 1.7))
    if p > 0:
        x = int(cx + 0 * p); y = int(1120 + 120 * p); r = 46
        d.ellipse((x - r, y - r, x + r, y + r), fill=AMBER)
        ctext(d, y + 2, "%", font("Black", 56), BG)
    b = ease(prog(t, 1.4, 1.9))
    ctext(d, 1370, "+5% paid to you", font("Black", 72), GREEN, b)

SCENES = [scene0, scene1, scene2]

def render(i):
    n = round(DUR[i] * FPS); tmp = f"s{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        im = frame(i, k / FPS); p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"s{i}.mp4")

def frame(i, t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    SCENES[i](d, t); caption(d, i, t)
    # fade in at very start, fade out at very end
    if i == 0 and t < 0.2: im = Image.blend(Image.new("RGB", (W, H), BG), im, t / 0.2)
    return im

if __name__ == "__main__":
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv): heavylock.acquire('interest_rate_short')      # Q12: it decodes or encodes a whole video
    if sys.argv[1] == "preview":
        for i, t in [(0, 2.5), (1, 4.0), (2, 2.4)]:
            frame(i, t).save(f"p{i}.png")
    else:
        for i in range(3): render(i)
