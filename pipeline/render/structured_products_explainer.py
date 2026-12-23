import sys, subprocess, os, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/Inter-"
_fc = {}
def font(w, s):
    s = max(8, int(s))
    if (w, s) not in _fc: _fc[(w, s)] = ImageFont.truetype(f"{F}{w}.otf", s)
    return _fc[(w, s)]

BG = (11, 18, 32); CARD = (22, 32, 52); WHITE = (241, 245, 249); MUTED = (148, 163, 184)
GREEN = (34, 197, 94); AMBER = (245, 158, 11); BLUE = (59, 130, 246); RED = (239, 68, 68)

DUR = json.load(open("durs.json")); DUR[-1] += 1.6
CAPS = ["Hi Tanya! A structured product is two investments, wrapped into one.",
        "Invest $100: about $90 goes into a safe bond that grows back to $100 by the end.",
        "The other $10 buys a derivative, called an option, that pays off if the market rises.",
        "Market up? You share in the gains. Market down? You still get your $100 back.",
        "The catch: gains are often capped, your money is locked in, and it's only as safe as the issuing bank."]

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, b): return clamp((t - a) / (b - a))
def blend(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * clamp(a)) for i in range(3))
def ctext(d, y, s, f, col, a=1.0, x=W // 2, anchor="mm"):
    if a > 0.01: d.text((x, y), s, font=f, fill=blend(col, a), anchor=anchor)

def caption(d, i, t):
    a = ease(prog(t, 0, 0.25)); f = font("SemiBold", 44)
    lines, cur = [], ""
    for w in CAPS[i].split():
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > 880: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    h = 64 * len(lines) + 44; y0 = 1650 - h // 2
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 28, fill=blend((30, 41, 64), a))
    for k, ln in enumerate(lines): ctext(d, y0 + 54 + 64 * k, ln, f, WHITE, a)

def header(d):
    d.text((70, 105), "FOR TANYA  ·  STRUCTURED PRODUCTS 101", font=font("Bold", 32), fill=MUTED)
    d.rectangle((70, 155, 190, 161), fill=GREEN)

def box(d, x0, y0, x1, y1, col, label, sub, a, fs=52):
    if a <= 0.01: return
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=blend(col, a))
    cx = (x0 + x1) // 2; cy = (y0 + y1) // 2
    ctext(d, cy - (22 if sub else 0), label, font("Black", fs), BG, a, x=cx)
    if sub: ctext(d, cy + 34, sub, font("SemiBold", 32), BG, a, x=cx)

def arrow_down(d, cx, y0, y1, a):
    if a <= 0.01: return
    col = blend(WHITE, a); y = y0 + int((y1 - y0) * a)
    d.rectangle((cx - 6, y0, cx + 6, y - 24), fill=col)
    d.polygon([(cx - 26, y - 28), (cx + 26, y - 28), (cx, y)], fill=col)

def tri(d, cx, cy, up, col, s=1.0):
    r = int(34 * s)
    pts = [(cx - r, cy + r // 2), (cx + r, cy + r // 2), (cx, cy - r)] if up else [(cx - r, cy - r // 2), (cx + r, cy - r // 2), (cx, cy + r)]
    d.polygon(pts, fill=col)

# --- scenes ---------------------------------------------------------------
def s0(d, t):
    header(d)
    a = ease(prog(t, 0, 0.5)); dy = int(50 * (1 - a))
    ctext(d, 330 + dy, "Hi Tanya!", font("Bold", 72), GREEN, a)
    ctext(d, 450 + dy, "What is a", font("SemiBold", 56), MUTED, a)
    ctext(d, 545 + dy, "STRUCTURED PRODUCT?", font("Black", 76), WHITE, a)
    # two boxes slide together, then a wrapper appears
    m = ease(prog(t, 1.6, 2.6))
    b1 = back(prog(t, 0.7, 1.2)); b2 = back(prog(t, 1.0, 1.5))
    gap = int(120 * (1 - m)) + 20
    w = 330; cy = 900
    box(d, W // 2 - gap // 2 - w, cy - 110, W // 2 - gap // 2, cy + 110, BLUE, "BOND", "safe part", b1)
    box(d, W // 2 + gap // 2, cy - 110, W // 2 + gap // 2 + w, cy + 110, AMBER, "OPTION", "growth part", b2)
    r = ease(prog(t, 2.5, 3.2))
    if r > 0.01:
        x0, x1 = W // 2 - gap // 2 - w - 30, W // 2 + gap // 2 + w + 30
        d.rounded_rectangle((x0, cy - 140, x1, cy + 140), 40, outline=blend(GREEN, r), width=10)
        d.rectangle((W // 2 - 8, cy - 140, W // 2 + 8, cy + 140), fill=blend(GREEN, r))
        ctext(d, cy + 220, "= one packaged investment", font("Bold", 50), GREEN, r)

def s1(d, t):
    header(d)
    a = ease(prog(t, 0, 0.4))
    ctext(d, 300, "You invest", font("SemiBold", 54), MUTED, a)
    ctext(d, 400, "$100", font("Black", 130), WHITE, a)
    sp = ease(prog(t, 0.9, 1.6))
    # $100 bar splits into $90 (bond) + $10 (option)
    X0, X1, Y0, Y1 = 140, 940, 520, 640
    if a > 0.01:
        split = X0 + int((X1 - X0) * 0.9)
        g = int(30 * sp)
        d.rounded_rectangle((X0, Y0, split - g // 2, Y1), 22, fill=blend(BLUE, a))
        d.rounded_rectangle((split + g // 2, Y0, X1 + g // 2, Y1), 22, fill=blend(AMBER if sp > 0.05 else BLUE, a))
        ctext(d, (Y0 + Y1) // 2, "$90", font("Black", 60), BG, sp, x=(X0 + split) // 2)
        ctext(d, (Y0 + Y1) // 2, "$10", font("Black", 32), BG, sp, x=(split + X1 + g) // 2)
    # bond grows from 90 to 100 over a timeline
    gr = ease(prog(t, 2.2, 5.6)); v = 90 + 10 * gr
    b = ease(prog(t, 1.8, 2.3))
    ctext(d, 760, "Safe bond", font("Black", 64), BLUE, b)
    base = 1430; full = 470
    h = int(full * v / 100 * b)
    if h > 20: d.rounded_rectangle((390, base - h, 690, base), 24, fill=BLUE)
    ctext(d, base - h - 50, f"${v:.0f}", font("Black", 66), WHITE, b)
    ctext(d, base + 50, "Today" if gr < 0.5 else "By the end", font("SemiBold", 42), MUTED, b)

def s2(d, t):
    header(d)
    a = back(prog(t, 0, 0.5))
    box(d, 290, 250, 790, 420, AMBER, "$10", "buys an option", clamp(a), fs=80)
    b = ease(prog(t, 0.8, 1.3))
    ctext(d, 510, "An option is a", font("SemiBold", 50), MUTED, b)
    ctext(d, 585, "DERIVATIVE", font("Black", 86), AMBER, b)
    ctext(d, 665, "its value comes from the market", font("SemiBold", 42), WHITE, b)
    # market line rising, option value rising with it
    c = ease(prog(t, 2.0, 4.6))
    pts = [(150, 1300), (300, 1250), (420, 1280), (560, 1150), (680, 1180), (820, 1020), (930, 950)]
    n = c * (len(pts) - 1)
    if c > 0.01:
        k = int(n); seg = pts[:k + 1]
        if k < len(pts) - 1:
            fr = n - k; p0, p1 = pts[k], pts[k + 1]
            seg = seg + [(p0[0] + (p1[0] - p0[0]) * fr, p0[1] + (p1[1] - p0[1]) * fr)]
        d.line(seg, fill=GREEN, width=12, joint="curve")
        ex, ey = seg[-1]; d.ellipse((ex - 18, ey - 18, ex + 18, ey + 18), fill=GREEN)
        d.line([(150, 1340), (930, 1340)], fill=MUTED, width=3)
        ctext(d, 1395, "Market", font("SemiBold", 38), MUTED, c, x=540)
    p = ease(prog(t, 4.0, 4.6))
    ctext(d, 790, "Market rises  →  option pays", font("Black", 52), GREEN, p)

def s3(d, t):
    header(d)
    a = back(prog(t, 0.1, 0.6)); b = back(prog(t, 2.2, 2.7))
    for (y0, col, up, title, res, s) in [(260, GREEN, True, "MARKET UP", "$100 + a share of gains", a),
                                         (800, BLUE, False, "MARKET DOWN", "You still get $100 back", b)]:
        s = clamp(s)
        if s <= 0.01: continue
        d.rounded_rectangle((90, y0, 990, y0 + 440), 40, fill=blend(CARD, s))
        tri(d, 190, y0 + 110, up, blend(col, s), 1.3)
        ctext(d, y0 + 110, title, font("Black", 70), col, s, x=270, anchor="lm")
        # money bar
        bw = int(560 * s)
        d.rounded_rectangle((190, y0 + 210, 190 + bw, y0 + 300), 20, fill=blend(BLUE, s))
        ctext(d, y0 + 255, "$100", font("Black", 48), BG, s, x=190 + 140)
        if up:
            g = ease(prog(t, 0.8, 1.6)); gw = int(200 * g)
            if gw > 10:
                d.rounded_rectangle((190 + bw + 10, y0 + 210, 190 + bw + 10 + gw, y0 + 300), 20, fill=GREEN)
                ctext(d, y0 + 255, "+gains", font("Black", 38), BG, g, x=190 + bw + 10 + gw // 2)
        ctext(d, y0 + 370, res, font("Bold", 48), WHITE, s, x=190, anchor="lm")

def s4(d, t):
    header(d)
    a = ease(prog(t, 0, 0.4))
    ctext(d, 330, "THE CATCH", font("Black", 100), AMBER, a)
    items = [("Gains are often capped", 1.1), ("Your money is locked in", 2.2), ("Only as safe as the bank", 3.5)]
    for k, (s, st) in enumerate(items):
        p = ease(prog(t, st, st + 0.5)); y = 540 + k * 230; dx = int(60 * (1 - p))
        if p <= 0.01: continue
        d.rounded_rectangle((90 + dx, y, 990 + dx, y + 180), 34, fill=blend(CARD, p))
        cx, cy = 180 + dx, y + 90
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), fill=blend(AMBER, p))
        ctext(d, cy + 2, "!", font("Black", 64), BG, p, x=cx)
        ctext(d, cy, s, font("Bold", 52), WHITE, p, x=260 + dx, anchor="lm")
    e = ease(prog(t, 5.2, 5.8))
    ctext(d, 1300, "Not investment advice", font("SemiBold", 36), MUTED, e)

SC = [s0, s1, s2, s3, s4]

def frame(i, t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    SC[i](d, t); caption(d, i, t)
    if i == 0 and t < 0.2: im = Image.blend(Image.new("RGB", (W, H), BG), im, t / 0.2)
    return im

def render(i):
    n = round(DUR[i] * FPS); tmp = f"s{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(i, k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"s{i}.mp4")

if __name__ == "__main__":
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv): heavylock.acquire('structured_products_explainer')      # Q12: it decodes or encodes a whole video
    if sys.argv[1] == "preview":
        ims = [frame(i, DUR[i] - 0.3).resize((432, 768)) for i in range(5)]
        sh = Image.new("RGB", (432 * 5, 768)); [sh.paste(m, (432 * k, 0)) for k, m in enumerate(ims)]
        sh.save("sheet.png")
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(5) as ex: list(ex.map(render, range(5)))
