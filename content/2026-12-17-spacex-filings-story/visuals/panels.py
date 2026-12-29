"""Information panels for SpaceX v2 (art-director, 19 Dec 2026; Albert's v1 notes: infographic content always, no blank document pages, faster; R15, R16).
Each panel is a full 1920x1080 picture (same look and 90 px safe margins as charts.py) drawn in STAGES: stage k shows the first n_k items, so a cover
swapped in at each spoken item makes a visible change and the viewer always has words to read. All text is the script's, a claims-row quote, or a
plain-words gloss (listed in drafts/pictures_plan_v2.md). `means=` is R16's "what it means" line, taken only from the script's own words; it shows on the
last stage. Registered into charts.CH by charts.py (panels.register(CH)).
Kinds: cols (boxes side by side), rows (boxes stacked), doc (a document page with its REAL words highlighted), flow (boxes joined by arrows)."""

def _env():
    import charts as C
    return C

def wrap(d, s, font, w):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if d.textlength(t, font=font) <= w or not cur: cur = t
        else: out.append(cur); cur = word
    if cur: out.append(cur)
    return out


def _tl(d, s, font, sp=0):
    """Width of s as txt() draws it: letter-spaced text is wider than textlength (pictures review r13 finding 4: kickers ran into the card edge)."""
    return d.textlength(s, font=font) + sp * len(s)
def _wrapk(d, s, font, w, sp):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if _tl(d, t, font, sp) <= w or not cur: cur = t
        else: out.append(cur); cur = word
    if cur: out.append(cur)
    return out
def _ex(C, size):
    """Ink of Anton hangs below the nominal line by this much: whatever sits under a headline starts after it (finding 3: subtitle printed over the headline)."""
    return max(0, C.F(C.ANTON, size).getbbox('$Ag')[3] - size)

THEMES = {'paper': ((247, 245, 240), (236, 234, 229), None), 'butter': ((255, 238, 176), (244, 224, 150), None), 'ink': ((24, 24, 24), (44, 44, 44), True)}
def _start(C, spec, with_title=True):
    """A new screen: the panel's scene (scenes.py) as the backdrop, the title and sub-line as caption chips on it (R17: never a bare grid)."""
    from PIL import Image, ImageDraw
    import scenes
    dark = THEMES[spec.get('theme', 'paper')][2]
    im = scenes.backdrop(C.CUR[0] or 'x', 'dimdeep' if dark else 'dim'); d = ImageDraw.Draw(im)
    if with_title:
        f = C.F(C.INTER, 40); t = spec['title']; w = sum(d.textlength(ch, font=f) + 4 for ch in t)
        d.rectangle((110, 92, 110 + w + 40, 92 + 62), fill=C.INK); C.txt(d, (130, 105), t, f, C.YEL, sp=4)
        if spec.get('sub'):
            f2 = C.F(C.INTER, 32); w2 = d.textlength(spec['sub'], font=f2); d.rectangle((110, 154, 110 + w2 + 40, 154 + 50), fill=(247, 245, 240)); C.txt(d, (130, 162), spec['sub'], f2, C.GREY)
    return im, d

def _means(C, d, spec, n, N, y=832):
    m = spec.get('means')
    if not m or n < N: return
    f = C.F(C.ANTON, 40); lines = wrap(d, 'MEANS: ' + m, f, 1560)[:2]; h = 28 + 50 * len(lines)
    d.rectangle((130, y, 1790, y + h), fill=(250, 232, 228), outline=C.RED, width=6)
    for j, l in enumerate(lines): C.txt(d, (160, y + 14 + 50 * j), l, f, C.INK)

def _lay(C, d, w, kick, big, small, bigmax=76):
    """Lay a card's words out inside width w: -> (list of (text, font, role), height, natural width). The card is then drawn exactly as wide and high as its words."""
    out = []; yy = 22; nw = 0
    if kick:
        f = C.F(C.INTER, 36)
        for l in _wrapk(d, kick, f, w - 50, 1): out.append((l, f, 'k', yy)); yy += 46; nw = max(nw, _tl(d, l, f, 1))
        yy += 6
    if big:
        size = bigmax
        while size > 36 and (len(wrap(d, big, C.F(C.ANTON, size), w - 50)) * (size + 14) > 286 or max(d.textlength(t, font=C.F(C.ANTON, size)) for t in big.split(' ')) > w - 50): size -= 4
        f = C.F(C.ANTON, size)
        for l in wrap(d, big, f, w - 50): out.append((l, f, 'b', yy)); yy += size + 14; nw = max(nw, d.textlength(l, font=f))
        yy += 6
    if small:
        f = C.F(C.INTER, 40)
        for l in wrap(d, small, f, w - 50): out.append((l, f, 's', yy)); yy += 50; nw = max(nw, d.textlength(l, font=f))
    return out, yy + 22, int(nw) + 52
def _box(C, d, x, y, w, h, fill, kick, big, small, bigmax=76, dark=False):
    d.rectangle((x + 12, y + 12, x + w + 12, y + h + 12), fill=(210, 208, 202)); d.rectangle((x, y, x + w, y + h), fill=C.INK if dark else fill, outline=C.RED if dark else C.INK, width=7)
    kc, bc, sc = (C.YEL, C.WHITE, (222, 220, 214)) if dark else (C.RED, C.INK, C.GREY)
    for l, f, role, yy in _lay(C, d, w, kick, big, small, bigmax)[0]: C.txt(d, (x + 26, y + yy), l, f, {'k': kc, 'b': bc, 's': sc}[role], sp=1 if role == 'k' else 0)
def _box_h(C, d, w, kick, big, small, bigmax=76):
    return _lay(C, d, w, kick, big, small, bigmax)[1]
def _fit(C, d, w, it, bigmax):
    """-> (w_i, h_i): the card for item it, as wide and high as its words need (at most w)."""
    k, b, s = _it(it)[:3]; _, h, nw = _lay(C, d, w, k, b, s, bigmax); w2 = max(300, min(w, nw + 6)); _, h2, _ = _lay(C, d, w2, k, b, s, bigmax)
    return w2, h2
def _anchor(spec, hmax, top=250, bottom=800):
    """Vertical place of a card block: top, middle or low, by the panel's name, so neighbouring panels do not share one layout."""
    import hashlib
    k = int(hashlib.md5(str(spec.get('title', '')).encode()).hexdigest()[:4], 16) % 3
    return max(top, [top, (top + bottom - hmax) // 2, bottom - hmax][k])      # never above the top limit (r13: a tall box rose over the title chip)

def _it(it): return (list(it) + [None, None, None, None])[:4]

def _hv(spec, mod):
    import hashlib
    return int(hashlib.md5((spec.get('title', '') + '|v').encode()).hexdigest()[4:8], 16) % mod

def banner(spec, n):
    """A lower-third / upper-left documentary caption: one statement at a time, large (R17 variety: not another row of boxes)."""
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); kick, big, small, fill = _it(items[min(n, N) - 1])
    W = 1500; fb = C.F(C.ANTON, 120); bl = wrap(d, big or '', fb, W - 90)
    while len(bl) > 2 and fb.size > 70: fb = C.F(C.ANTON, fb.size - 8); bl = wrap(d, big or '', fb, W - 90)
    sl = wrap(d, small or '', C.F(C.INTER, 44), W - 90)
    W = min(1500, int(max([d.textlength(l, font=fb) for l in bl] + [d.textlength(l, font=C.F(C.INTER, 44)) for l in sl] + [_tl(d, kick or '', C.F(C.INTER, 38), 2)])) + 110)
    h = 40 + (52 if kick else 0) + len(bl) * (fb.size + 14) + 18 + len(sl) * 56 + 30
    low = _hv(spec, 2) == 0; y = 880 - h if low else 250
    if spec.get('means') and n >= N: y = min(y, 740 - h + 60) if low else y
    d.rectangle((142, y + 14, 142 + W, y + h + 14), fill=(30, 30, 30)); d.rectangle((130, y, 130 + W, y + h), fill=C.INK, outline=C.RED, width=7); d.rectangle((130, y, 156, y + h), fill=C.YEL)
    yy = y + 24
    if kick: C.txt(d, (190, yy), kick, C.F(C.INTER, 38), C.YEL, sp=2); yy += 52
    for l in bl: C.txt(d, (190, yy), l, fb, C.WHITE); yy += fb.size + 14
    yy += 8
    for l in sl: C.txt(d, (190, yy), l, C.F(C.INTER, 44), (222, 220, 214)); yy += 56
    f = spec.get('foot')
    if f and n >= N: C.txt(d, (130, min(y + h + 30, 940)), f, C.F(C.ANTON, 56), C.YEL)
    _means(C, d, spec, n, N, y=(y + h + 30 if y + h + 30 + 120 < 1040 else y - 130)); return im

def cols(spec, n):
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); gap = 30; w = (1660 - (N - 1) * gap) // N; bm = 84 if N <= 2 else 70
    fit = [_fit(C, d, w, it, bm) for it in items]; stag = (spec.get('_tiles') or _hv(spec, 3) == 1) and N >= 2; off = 60 if stag else 0
    h = max(f[1] for f in fit); tw = sum(f[0] for f in fit) + gap * (N - 1)
    x = 130 if _hv(spec, 2) == 0 else 130 + (1660 - tw) // 2
    y = _anchor(spec, h + off * (N - 1), 250, 800 if not spec.get('means') else 760)
    for i, it in enumerate(items[:n]):
        kick, big, small, fill = _it(it); wi, hi = fit[i]
        _box(C, d, x, y + off * i, wi, hi, fill or C.WHITE, kick, big, small, bigmax=bm, dark=(i == n - 1)); x += wi + gap
    yb = y + h + off * (N - 1)
    f = spec.get('foot')
    if f and n >= spec.get('foot_at', N): C.txt(d, (130, min(yb + 40, 930)), f, C.F(C.ANTON, 58), C.RED)
    _means(C, d, spec, n, N, y=min(yb + 40, 832)); return im

def rows(spec, n):
    """Stacked statements, each row sized to its words (kicker, wrapped big text, gloss); a row is as wide as its longest line needs (R17: no empty half)."""
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); W = 1660 if N > 1 else 1500; pad = 50
    for size in (64, 58, 52, 46, 42):
        fb = C.F(C.ANTON, size); fs = C.F(C.INTER, 36); hs = []
        for it in items:
            kick, big, small, fill = _it(it)
            hs.append(24 + (44 if kick else 0) + len(wrap(d, big or '', fb, W - 2 * pad - 40)) * (size + 10) + (len(wrap(d, small or '', fs, W - 2 * pad - 40)) * 46 + 8 if small else 0) + 22)
        gap = 22
        if sum(hs) + gap * (N - 1) <= (560 if spec.get('means') else 640): break
    lw_ = 0
    for it in items:
        kick, big, small, fill = _it(it)
        for l in wrap(d, big or '', fb, W - 2 * pad - 40): lw_ = max(lw_, d.textlength(l, font=fb))
        for l in wrap(d, small or '', fs, W - 2 * pad - 40): lw_ = max(lw_, d.textlength(l, font=fs))
        lw_ = max(lw_, _tl(d, kick or '', C.F(C.INTER, 32), 1))
    Wall = min(W, int(lw_) + 2 * pad + 50); W = Wall
    tot = sum(hs) + gap * (N - 1); y0 = max(240, _anchor(spec, tot, 240, 840 if not spec.get('means') else 760)); left = 130 if _hv(spec, 2) == 0 else 1790 - W
    yy = y0
    for i, it in enumerate(items[:n]):
        kick, big, small, fill = _it(it); h = hs[i]; dk = (i == n - 1); kc, bc, sc = (C.YEL, C.WHITE, (222, 220, 214)) if dk else (C.RED, C.INK, C.GREY)
        rw = int(max([d.textlength(l, font=fb) for l in wrap(d, big or '', fb, W - 2 * pad - 40)] + [d.textlength(l, font=fs) for l in wrap(d, small or '', fs, W - 2 * pad - 40)] + [_tl(d, kick or '', C.F(C.INTER, 32), 1)])) + 2 * pad + 50; rw = min(W, rw)
        d.rectangle((left + 12, yy + 12, left + rw + 12, yy + h + 12), fill=(30, 30, 30)); d.rectangle((left, yy, left + rw, yy + h), fill=C.INK if dk else (fill or C.WHITE), outline=C.RED if dk else C.INK, width=7)
        d.rectangle((left, yy, left + 30, yy + h), fill=C.RED, outline=C.INK, width=7)
        ty = yy + 20
        if kick: C.txt(d, (left + pad + 10, ty), kick, C.F(C.INTER, 32), kc, sp=1); ty += 44
        for l in wrap(d, big or '', fb, W - 2 * pad - 40): C.txt(d, (left + pad + 10, ty), l, fb, bc); ty += size + 10
        if small:
            ty += 4
            for l in wrap(d, small, fs, W - 2 * pad - 40): C.txt(d, (left + pad + 10, ty), l, fs, sc); ty += 46
        yy += h + gap
    f = spec.get('foot')
    if f and n >= N: C.txt(d, (130, min(yy + 10, 940)), f, C.F(C.ANTON, 50), C.RED)
    _means(C, d, spec, n, N, y=min(yy + 10, 832)); return im

def doc(spec, n):
    """A document card sized to its words and centred (pictures review r13 finding 7: a fixed 470 px card in one corner left 70% blank). The quote is set as large as fits."""
    C = _env(); im, d = _start(C, spec, False)
    wd = 1400; gl = 210 if spec.get('gloss') else 40
    for sz in (66, 60, 54, 48, 44, 42):
        f = C.F(C.INTER, sz); lines = wrap(d, spec['quote'], f, wd - 100); hh = 176 + (sz + 22) * len(lines) + gl
        if hh <= 800: break
    need = max([d.textlength(l, font=f) for l in lines] + [_tl(d, spec['kick'], C.F(C.INTER, 32), 2) + 20, d.textlength(spec['head'], font=C.F(C.ANTON, 52)), d.textlength(spec.get('gloss') or '', font=C.F(C.ANTON, 44)) * (0.55 if spec.get('gloss') else 0)])
    wd = max(1000, min(wd, int(need) + 140)); lines = wrap(d, spec['quote'], f, wd - 100)
    x0 = (1920 - wd) // 2; y0 = (1080 - hh) // 2 - 10; x1, y1 = x0 + wd, y0 + hh
    d.rectangle((x0 + 16, y0 + 16, x1 + 16, y1 + 16), fill=(30, 30, 30)); d.rectangle((x0, y0, x1, y1), fill=C.WHITE, outline=C.INK, width=7)
    C.txt(d, (x0 + 40, y0 + 26), spec['kick'], C.F(C.INTER, 32), C.RED, sp=2); C.txt(d, (x0 + 40, y0 + 76), spec['head'], C.F(C.ANTON, 52), C.INK)
    d.line((x0 + 40, y0 + 150, x1 - 40, y0 + 150), fill=C.INK, width=5)
    yy = y0 + 176
    for l in lines:
        wlen = d.textlength(l, font=f); d.rectangle((x0 + 44, yy - 2, x0 + 56 + wlen, yy + sz + 12), fill=C.YEL); C.txt(d, (x0 + 50, yy), l, f, C.INK); yy += sz + 22
    if spec.get('gloss'):
        gy = y1 - 190
        d.rectangle((x0 + 40, gy, x1 - 40, y1 - 30), fill=(250, 232, 228), outline=C.RED, width=5)
        C.txt(d, (x0 + 60, gy + 12), 'IN PLAIN WORDS', C.F(C.INTER, 30), C.RED, sp=2)
        for j, l in enumerate(wrap(d, spec['gloss'], C.F(C.ANTON, 44), x1 - x0 - 150)[:2]): C.txt(d, (x0 + 60, gy + 52 + j * 52), l, C.F(C.ANTON, 44), C.INK)
    return im

def flow(spec, n):
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); aw = 110; w = (1660 - (N - 1) * aw) // N
    lim = (780 if not spec.get('means') else 740) - 270
    for bm in (70, 62, 54, 48, 42):
        fit = [_fit(C, d, w, it, bm) for it in items]; h = max(f[1] for f in fit)
        if h <= lim: break
    y = _anchor(spec, h, 270, 780 if not spec.get('means') else 740)
    x = 130 + (1660 - (sum(f[0] for f in fit) + aw * (N - 1))) // 2
    for i, it in enumerate(items[:n]):
        kick, big, small, fill = _it(it); wi, hi = fit[i]
        if i > 0:
            cy = y + h // 2; d.line((x + 14, cy, x + aw - 30, cy), fill=C.RED, width=14); d.polygon([(x + aw - 34, cy - 30), (x + aw - 4, cy), (x + aw - 34, cy + 30)], fill=C.RED); x += aw
        _box(C, d, x, y + (h - hi) // 2, wi, hi, fill or C.WHITE, kick, big, small, bigmax=bm, dark=(i == n - 1)); x += wi
    f = spec.get('foot')
    if f and n >= N: C.txt(d, (130, min(y + h + 40, 930)), f, C.F(C.ANTON, 56), C.RED)
    _means(C, d, spec, n, N, y=min(y + h + 40, 832)); return im


def bignum(spec, n):
    """One big statement at a time, as large as it can go on a dark plate sized to it (R17 layout variety: a big number on a scene)."""
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); kick, big, small, fill = _it(items[min(n, N) - 1]); W = 1500
    size = 210
    while size > 90:
        fb = C.F(C.ANTON, size); bl = wrap(d, big or '', fb, W - 100)
        if len(bl) <= 2 and max(d.textlength(l, font=fb) for l in bl) <= W - 100: break
        size -= 10
    fb = C.F(C.ANTON, size); bl = wrap(d, big or '', fb, W - 100); fs = C.F(C.INTER, 46); sl = wrap(d, small or '', fs, W - 100)
    nw = int(max([d.textlength(l, font=fb) for l in bl] + [d.textlength(l, font=fs) for l in sl] + [_tl(d, kick or '', C.F(C.INTER, 40), 2)])) + 120
    ex = _ex(C, size) if sl else 0; h = 36 + (56 if kick else 0) + len(bl) * (size + 8) + ex + (12 + len(sl) * 58 if sl else 0) + 34; x = (1920 - nw) // 2 if _hv(spec, 2) else 130; y = 300 if _hv(spec, 3) != 1 else 420
    if spec.get('means') and n >= N: y = min(y, 600 - h // 2)
    d.rectangle((x + 14, y + 14, x + nw + 14, y + h + 14), fill=(20, 20, 20)); d.rectangle((x, y, x + nw, y + h), fill=C.INK, outline=C.YEL, width=8)
    yy = y + 24
    if kick: C.txt(d, (x + 50, yy), kick, C.F(C.INTER, 40), C.YEL, sp=2); yy += 56
    for l in bl: C.txt(d, (x + 50, yy), l, fb, C.WHITE); yy += size + 8
    yy += ex
    for l in sl: C.txt(d, (x + 50, yy + 12), l, fs, (222, 220, 214)); yy += 58
    _means(C, d, spec, n, N, y=min(y + h + 40, 832)); return im

def split(spec, n):
    """Two halves of the frame, one idea on each side of a dashed line (R17 layout variety)."""
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); half = 800
    fit = [_fit(C, d, half, it, 80) for it in items[:2]]; h = max(f[1] for f in fit); y = _anchor(spec, h, 270, 760 if not spec.get('means') else 700)
    for k in range(0, 740, 36):
        if y - 40 < 260 + k < y + h + 40: d.line((960, 260 + k, 960, 260 + k + 20), fill=C.RED, width=8)
    for i, it in enumerate(items[:min(n, 2)]):
        kick, big, small, fill = _it(it); wi, hi = fit[i]; x = (130 + (half - wi) // 2) if i == 0 else (990 + (half - wi) // 2)
        _box(C, d, x, y, wi, hi, fill or C.WHITE, kick, big, small, bigmax=80, dark=(i == min(n, 2) - 1))
    f = spec.get('foot')
    if f and n >= N: C.txt(d, (130, min(y + h + 40, 930)), f, C.F(C.ANTON, 56), C.RED)
    _means(C, d, spec, n, N, y=min(y + h + 40, 832)); return im

def timeline(spec, n):
    """A line with a dot for each step, the words above and below it in turn (R17 layout variety)."""
    C = _env(); im, d = _start(C, spec)
    items = spec['items']; N = len(items); w = (1660 - 40 * (N - 1)) // N + 120
    lim = 800 if spec.get('means') else 980      # r13: the lower boxes end above the MEANS bar, the upper ones start below the title chip (y 230)
    for bm in (64, 56, 50, 44):
        fit = [_fit(C, d, min(w, 620), it, bm) for it in items]
        up = max([f[1] for i, f in enumerate(fit) if i % 2 == 0] or [0]); dn = max([f[1] for i, f in enumerate(fit) if i % 2] or [0])
        lo, hi_ = 230 + 70 + up, lim - 70 - dn
        if lo <= hi_: break
    ly = max(lo, min(560, hi_))
    d.rectangle((120, ly - 8, 1800, ly + 8), fill=C.INK)
    for i, it in enumerate(items[:n]):
        kick, big, small, fill = _it(it); wi, hi = fit[i]; cx = 130 + (i * 1660) // max(1, N - 1) if N > 1 else 960
        cx = max(130 + wi // 2, min(1790 - wi // 2, cx)); up = (i % 2 == 0)
        by = ly - 70 - hi if up else ly + 70
        d.line((cx, ly, cx, ly - 70 if up else ly + 70), fill=C.RED, width=8); d.ellipse((cx - 22, ly - 22, cx + 22, ly + 22), fill=C.YEL, outline=C.INK, width=7)
        _box(C, d, cx - wi // 2, by, wi, hi, fill or C.WHITE, kick, big, small, bigmax=bm, dark=(i == n - 1))
    _means(C, d, spec, n, N, y=832); return im

def table(spec, n):
    C = _env(); im, d = _start(C, spec)
    heads = spec['heads']; rows_ = spec['rows']; lw = 470; cw = (1660 - lw) // len(heads); x0, y0 = 130, 225
    for j, h in enumerate(heads):
        x = x0 + lw + j * cw; d.rectangle((x + 6, y0, x + cw - 6, y0 + 78), fill=C.INK if spec.get('theme') != 'ink' else C.WHITE, outline=C.INK, width=6)
        C.txt(d, (x + cw // 2, y0 + 41), h, C.F(C.ANTON, 50), C.WHITE if spec.get('theme') != 'ink' else C.INK, 'mm')
    rh = 138
    for i, (lab, cells, lit, note) in enumerate(rows_[:n]):
        y = y0 + 96 + i * (rh + 12)
        d.rectangle((x0, y, x0 + lw - 10, y + rh), fill=C.WHITE, outline=C.INK, width=6)
        for k, l in enumerate(wrap(d, lab, C.F(C.INTER, 30), lw - 50)[:3]): C.txt(d, (x0 + 22, y + 14 + k * 38), l, C.F(C.INTER, 30), C.RED)
        for j, c in enumerate(cells):
            x = x0 + lw + j * cw; on = (j == lit and i == n - 1)
            d.rectangle((x + 6, y, x + cw - 6, y + rh), fill=C.INK if on else (C.YEL if j == lit else C.WHITE), outline=C.RED if on else C.INK, width=6)
            col = C.WHITE if on else (C.RED if c.startswith('-') else (C.GREEN if c.startswith('+') else C.INK))
            C.txt(d, (x + cw // 2, y + (52 if on and note else rh // 2)), c, C.F(C.ANTON, 66), col, 'mm')
            if on and note: C.txt(d, (x + cw // 2, y + 108), note, C.F(C.INTER, 28), C.YEL, 'mm')
    return im
KINDS_EXTRA = dict(table=table)
def tiles(spec, n): return cols(dict(spec, _tiles=True), n)
KINDS = dict(cols=cols, rows=rows, doc=doc, flow=flow, table=table, banner=banner, tiles=tiles, bignum=bignum, split=split, timeline=timeline)
PANELS = {}      # name -> (kind, spec, [items shown at each stage])
_n = [0]
def add(name, kind, stages, **spec):
    spec.setdefault('theme', ['paper', 'butter', 'ink'][_n[0] % 3]); _n[0] += 1; PANELS[name] = (kind, spec, stages)
def draw(name, stage):
    kind, spec, stages = PANELS[name]; return KINDS[kind](spec, stages[stage])
def ch_entries(): return {n: ((lambda s, n=n: draw(n, s)), len(PANELS[n][2])) for n in PANELS}

def load_content():
    import charts as C
    Y, W = C.YEL, C.WHITE
    add('three', 'cols', [1, 2, 3], title='SPACEX TODAY: THREE BUSINESSES', sub='The same company, three ways of making money',
        items=[('BUSINESS 1', 'ROCKETS', 'LAUNCHES FOR CUSTOMERS', W), ('BUSINESS 2', 'STARLINK', 'THE INTERNET SERVICE', Y), ('NEWEST OF ALL', 'AI', 'ARTIFICIAL INTELLIGENCE', W)])
    add('salesthree', 'rows', [1, 2, 3, 4], title='WHERE THE SALES CAME FROM, JULY TO SEPTEMBER 2026', sub="SpaceX Q3 2026 release; our sums; sales = money customers paid",
        items=[('ROCKETS', '12%  $1,767M', 'ABOUT ONE DOLLAR IN EVERY EIGHT', W), ('STARLINK', '36%  $5,248M', 'MORE THAN A THIRD', Y), ('AI', '52%  $7,560M', 'ABOUT HALF', W), ('THE QUESTION', 'WHICH OF THE THREE PAYS FOR THE OTHERS?', 'OUR ARITHMETIC, FROM SPACEX\'S OWN FIGURES', (250, 232, 228))],
        means='ROCKETS BROUGHT IN ABOUT ONE DOLLAR IN EVERY EIGHT OF THE SALES')
    add('founded', 'doc', [1], kick='SPACEX 424B4 PROSPECTUS, 11 JUN 2026', head='CORPORATE INFORMATION',
        quote='We were founded and incorporated as Space Exploration Technologies Corp., a Delaware corporation, on March 14, 2002', gloss='INCORPORATED = THE COMPANY WAS LEGALLY CREATED')
    add('sec', 'rows', [2], title='AUGUST 2002: A NOTICE TO THE SEC', sub='SEC EDGAR, SpaceX filing index; our summary',
        items=[('IN PLAIN WORDS', 'SPACEX FILED ITS FIRST NOTICE OF A PRIVATE SHARE SALE', 'A PAPER FILING: NO AMOUNT IS SHOWN ONLINE', Y), ('A PRIVATE SALE =', 'SHARES SOLD TO CHOSEN INVESTORS', 'NOT TO THE PUBLIC', W)])
    add('fonea', 'cols', [1, 2, 3], title='FALCON 1, ATTEMPT 1', sub='SpaceX\'s first rocket',
        items=[('WHEN', 'MARCH 2006', 'ON A PACIFIC ATOLL', W), ('WHAT HAPPENED', 'FAILED', 'ABOUT 30 SECONDS AFTER LIFT-OFF', Y), ('THE CAUSE, THE FAA THOUGHT', 'A FUEL LEAK', 'FAA, 2Q 2006 LAUNCH REPORT', W)])
    add('nasasix', 'timeline', [1, 2, 3], title='18 AUGUST 2006: THE NASA AGREEMENT', sub="NASA SP-2014-617; months after the first failed launch",
        items=[('NASA', 'THE CUSTOMER', 'THE US SPACE AGENCY', W), ('SIGNED AN AGREEMENT WORTH', '$278 MILLION', 'FOR CARGO TO ORBIT', Y), ('SPACEX', 'THE SUPPLIER', 'TO DEVELOP THE WAY TO DO IT', W)],
        means='NASA WAS PAYING SPACEX TO DEVELOP A COMMERCIAL WAY OF CARRYING CARGO INTO ORBIT')
    add('purpose', 'rows', [1, 2], title='WHAT THE NASA MONEY WAS FOR', sub='SpaceX and NASA, 2006',
        items=[('THE GOAL', 'A COMMERCIAL WAY OF CARRYING CARGO INTO ORBIT', 'COMMERCIAL = SOLD AS A SERVICE', Y), ('THE DEAL', 'SPACEX DEVELOPS IT, NASA PAYS', 'THE MONEY CAME IN STEPS (NEXT)', W)])
    add('incr', 'doc', [1], kick='NASA SP-2014-617, CHAPTER 5', head='THE 2006 AGREEMENT',
        quote='In August of 2006 NASA awarded SpaceX its COTS Space Act Agreement worth $278 million, to be paid in increments upon successful milestone completion',
        gloss='A MILESTONE = AN AGREED JOB, PAID WHEN IT IS DONE')
    add('steps', 'rows', [1, 2, 3], title='THE MILESTONES: WHAT NASA PAID FOR', sub='NASA paid as each agreed step was completed',
        items=[('EARLY STEPS', 'FINANCIAL', 'SPACEX SHOWS IT CAN RAISE ITS OWN PART OF THE COST', Y), ('OTHER STEPS', 'DESIGN REVIEWS AND TESTS', 'CHECKS THAT THE DESIGN WORKS', W), ('ON THE WAY TO', 'DEMONSTRATION FLIGHTS', 'THE FINAL PROOF', W)])
    add('rest', 'rows', [1, 2], title='NASA PAID PART OF THE COST, NOT ALL', sub='NASA SP-2014-617; our sums',
        items=[('NASA LATER ADDED MORE', 'BUT NASA\'S MONEY DID NOT COVER THE WHOLE COST', 'THE PROGRAMME HISTORY, CHAPTERS 5 AND 6', W), ('SO SPACEX HAD TO', 'FIND THE REST ITSELF', 'FROM ITS OWN BACKERS', Y)])
    add('silicon', 'flow', [1, 2, 3], title='WHERE THE REST CAME FROM', sub='NASA\'s history of the programme',
        items=[('FIRST', 'MUSK\'S OWN RESOURCES', 'HIS OWN MONEY', W), ('THEN', 'COLLEAGUES IN SILICON VALLEY', 'LEAD LATER ROUNDS OF FUNDING', Y), ('RESULT', 'SPACEX PUT IN OVER HALF', 'OF THE TOTAL COST', W)],
        means='NASA DID NOT PAY FOR IT ALL: SPACEX AND ITS BACKERS PAID OVER HALF')
    add('struggle', 'doc', [1], kick='NASA SP-2014-617, CHAPTER 5', head='THE PROGRAMME HISTORY SAYS',
        quote='SpaceX did experience financial struggles', gloss='FINANCIAL STRUGGLES = MONEY WAS HARD TO RAISE')
    add('hardest', 'cols', [1, 2], title='SHOTWELL\'S HARDEST JOB', sub='Gwynne Shotwell, SpaceX\'s president, to a NASA interviewer',
        items=[('JOB 1', 'FINDING INVESTORS', 'PEOPLE WILLING TO PUT MONEY IN', Y), ('JOB 2', 'PERSUADING CUSTOMERS', 'TO BUY LAUNCHES BEFORE THE ROCKETS HAD PROVED THEMSELVES', W)])
    add('shotwell', 'doc', [1], kick='GWYNNE SHOTWELL, NASA INTERVIEW, 15 JAN 2013', head='IN HER OWN WORDS',
        quote='I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it', gloss='THE HARD YEARS: KEEPING STAFF PAID WHILE ROCKETS FAILED')
    add('roll', 'cols', [1, 2], title='FALCON 1, ATTEMPT 2: MARCH 2007', sub='It climbed to about 300 kilometres',
        items=[('THE FAULT', 'ROLL', 'THE SECOND STAGE RAN INTO A PROBLEM CONTROLLING ITS ROLL (ITS SPIN)', Y), ('THE RESULT', 'NO ORBIT', 'FAA, 2Q 2007 LAUNCH REPORT', W)])
    add('sep', 'flow', [1, 2, 3], title='FALCON 1, ATTEMPT 3: AUGUST 2008', sub='What went wrong, in order',
        items=[('STEP 1', 'THE TWO STAGES SEPARATE', '', W), ('STEP 2', 'THE SPENT FIRST STAGE STRUCK THE SECOND', '', Y), ('STEP 3', 'ONCE AGAIN, NO ORBIT', 'FAA, 2008 YEAR IN REVIEW', W)])
    add('tally', 'cols', [1, 2, 3], title='FALCON 1, THE SCORE', sub='Four tries, 2006 to 2008',
        items=[('TRIES 1 TO 3', 'FAILED', 'MARCH 2006, MARCH 2007, AUGUST 2008', Y), ('TRY 4', 'ORBIT', '28 SEPTEMBER 2008', W), ('PRIVATELY DEVELOPED', 'BUILT BY A COMPANY', 'NOT BY A GOVERNMENT', W)])
    add('wages', 'cols', [1, 2, 3], title='ONE ORBIT IS NOT A BUSINESS', sub='Late 2008',
        items=[('REACHING ORBIT ONCE', 'PAYS NO WAGES', 'ONE SUCCESS BRINGS NO REGULAR INCOME', Y), ('REGULAR WORK', 'DOES', 'PAYS THE STAFF EVERY MONTH', W), ('ONLY MONTHS LATER', 'NASA OFFERED SOME', 'A CARGO CONTRACT (NEXT)', W)])
    add('cargo', 'tiles', [1, 2, 3], title='23 DECEMBER 2008: THE NASA CARGO CONTRACT', sub="NASA SP-2014-617, chapter 6; cargo to the space station",
        items=[('WORTH', '$1.6 BILLION', 'A CONTRACT FOR WORK DONE', Y), ('FOR', '12 FLIGHTS', 'CARGO TO THE SPACE STATION', W), ('USING', 'DRAGON', 'THE COMPANY\'S CAPSULE', W)],
        means='REGULAR WORK: NASA PAYING SPACEX TO CARRY CARGO')
    add('payhow', 'rows', [1, 2], title='TWO WAYS NASA PAID', sub='NASA SP-2014-617, chapters 5 and 6',
        items=[('2006 AGREEMENT', 'PAID PER MILESTONE', 'CARRIED ON THROUGH 2012. NASA PAID $396M; 18 MILESTONES ADDED', W), ('2008 CONTRACT', 'PAID PER DELIVERY', 'THE NEW MONEY WAS FOR DELIVERIES', Y)],
        means='THE NEW MONEY DEPENDED ON FLYING AGAIN AND AGAIN')
    add('two_veh', 'flow', [1, 2, 3], title='WHAT THE MILESTONE MONEY HELPED BUILD', sub='Two vehicles',
        items=[('THE ROCKET', 'FALCON 9', 'CARRIES THINGS TO SPACE', W), ('THE CAPSULE', 'DRAGON', 'GOES ON TOP OF THE ROCKET', Y), ('RESULT', 'BOTH CAME GOOD', 'THE MONEY BUILT TWO WORKING VEHICLES', W)])
    add('fnfirst', 'cols', [1], title='FALCON 9: FIRST FLIGHT', sub='The rocket the NASA money helped develop',
        items=[('FIRST FLEW ON', '4 JUNE 2010', 'FALCON 9, SPACEX\'S ROCKET', Y)])
    add('berth', 'cols', [1, 2], title='DRAGON AT THE SPACE STATION', sub='Almost two years after Falcon 9\'s first flight',
        items=[('THE CAPSULE BERTHED', '25 MAY 2012', 'DRAGON ARRIVES AT THE STATION', Y), ('SPACEX COUNTS DRAGON AS THE', 'FIRST COMMERCIAL SPACECRAFT', 'TO DELIVER CARGO THERE AND BRING CARGO BACK', W)])
    add('landing', 'doc', [1], kick='SPACEX 424B4 PROSPECTUS, 11 JUN 2026', head='SPACEX\'S OWN WORDS',
        quote='In December 2015, we achieved what many deemed impossible: landing a rocket launched to space back on Earth.', gloss='A ROCKET THAT LANDS CAN FLY AGAIN')
    add('landed', 'cols', [1, 2], title='THE LANDING, DECEMBER 2015', sub='SpaceX launched a rocket to space and landed it back on Earth',
        items=[('THE FEAT', 'A ROCKET LANDED BACK ON EARTH', 'AFTER LAUNCHING TO SPACE', Y), ('IN SPACEX\'S OWN WORDS', 'WHAT MANY DEEMED IMPOSSIBLE', 'THE COMPANY\'S OWN DESCRIPTION', W)])
    add('reuse_how', 'flow', [1, 2, 3], title='LAND IT, THEN FLY IT AGAIN', sub='SpaceX\'s own account, 424B4',
        items=[('DECEMBER 2015', 'A ROCKET LANDS', 'BACK ON EARTH', W), ('THE FIRST STAGE', 'IS RECOVERED', 'INSTEAD OF BEING THROWN AWAY', Y), ('BY 2017', 'REUSED ROUTINELY', 'THE FIRST STAGE OF FALCON 9', W)])
    add('carry', 'split', [1, 2], title='A ROCKET NEEDS A LOAD', sub='Chapter 3: the dish pays',
        items=[('A ROCKET THAT FLIES THAT OFTEN', 'STILL NEEDS SOMETHING TO CARRY', '', W), ('SPACEX\'S OWN CARGO', 'SATELLITES', 'THE FIRST STARLINK SATELLITES, 2019', Y)])
    add('starlink_what', 'flow', [1, 2, 3], title='WHAT STARLINK IS', sub='SpaceX 424B4',
        items=[('LAUNCHED FROM 2019', 'SATELLITES', 'THE FIRST STARLINK SATELLITES', W), ('THEY BEAM', 'INTERNET DOWN', 'FROM SPACE TO THE GROUND', Y), ('THE SERVICE', 'STARLINK', 'SPACEX\'S INTERNET BUSINESS', W)])
    add('tl_starlink', 'cols', [1, 2], title='STARLINK TIMELINE', sub='From first launch to paying customers',
        items=[('FIRST STARLINK LAUNCH', '2019', 'SPACEX\'S OWN CARGO', W), ('CUSTOMER SERVICE SWITCHED ON', '2020', 'CUSTOMERS START TO PAY', Y)])
    add('constellation', 'doc', [1], kick='SPACEX 424B4, PROSPECTUS SUMMARY', head='SPACEX\'S OWN WORDS',
        quote='the largest LEO constellation in existence', gloss='LEO = LOW EARTH ORBIT; A CONSTELLATION = A GROUP OF SATELLITES')
    add('three_years', 'timeline', [1, 2, 3], title='WITHIN THREE YEARS OF THE FIRST LAUNCH', sub='SpaceX says',
        items=[('SOLVED', 'TECHNICAL PROBLEMS', 'OF THE SATELLITES', W), ('AND SOLVED', 'PRODUCTION PROBLEMS', 'BUILDING THEM', Y), ('RESULT', 'LARGEST OF ITS KIND', 'CONSTELLATION IN LOW ORBIT', W)])
    add('sub_vs_launch', 'tiles', [1, 2], title='WHY A SUBSCRIPTION IS DIFFERENT', sub="SpaceX 424B4; a launch against a dish",
        items=[('A LAUNCH', 'PAID FOR ONCE', '', W), ('A SUBSCRIPTION', 'MONEY IN EVERY MONTH', 'ABOUT 10.3 MILLION SUBSCRIBERS, 31 MARCH 2026', Y)],
        means='A SUBSCRIPTION BRINGS MONEY IN EVERY MONTH; A LAUNCH IS PAID FOR ONCE')
    add('customers', 'rows', [1, 2, 3, 4], title='WHO BUYS STARLINK', sub='Besides homes',
        items=[('CUSTOMER 1', 'HOMES', 'THE DISH ON THE ROOF', W), ('CUSTOMER 2', 'AIRLINES, SHIPS', 'E.G. UNITED AIRLINES, CARNIVAL, MAERSK', Y), ('CUSTOMER 3', 'GOVERNMENTS', 'AND OTHER BUSINESSES', W), ('CUSTOMER 4', 'PHONES', 'THROUGH CARRIERS SUCH AS T-MOBILE', W)])
    add('growth', 'rows', [1, 2, 3], title='STARLINK SALES, 2023 TO 2025', sub='Sales = the money customers paid; SpaceX 424B4 and our arithmetic',
        items=[('2023', '$3.9B', 'STARLINK SALES', W), ('2025', '$11.4B', 'STARLINK SALES', Y), ('OUR ARITHMETIC', 'ABOUT 2.9 TIMES', 'IN TWO YEARS', W)],
        means='STARLINK GREW INTO A BIG BUSINESS FAST')
    add('opdef', 'flow', [1, 2, 3], title='STARLINK, 2025: SALES AND PROFIT', sub="SpaceX 424B4; profit from running it = operating profit",
        items=[('SALES', '$11.4B', 'WHAT CUSTOMERS PAID', W), ('MINUS', 'COSTS OF RUNNING IT', '', Y), ('OPERATING PROFIT', '$4.4B', 'WHAT WAS LEFT', W)],
        means='STARLINK\'S PROFIT ALONE WAS MORE THAN ALL THE ROCKET BUSINESS\'S SALES THAT YEAR')
    add('launch_share', 'cols', [1, 2, 3], title='SPACEX\'S LAUNCHES, 2025', sub='SpaceX\'s own count, 424B4',
        items=[('MISSIONS', '170', 'LAUNCHES IN 2025', W), ('MEASURED BY', 'WEIGHT', 'HOW MUCH WENT TO ORBIT', Y), ('SPACEX\'S SHARE', 'OVER 80%', 'OF THE WORLD\'S MASS TO ORBIT', W)],
        means='SPACEX LAUNCHED MOST OF EVERYTHING THE WORLD SENT TO ORBIT, BY WEIGHT')
    add('starship', 'tiles', [1, 2], title='THE NEXT-GENERATION ROCKET', sub="SpaceX 424B4, rocket business, 2025",
        items=[('NAME', 'STARSHIP', 'SPACEX\'S NEXT-GENERATION ROCKET', W), ('RESEARCH SPENT, 2025', '$3 BILLION', 'ON A ROCKET THAT HAD NOT YET FLOWN A REVENUE MISSION', Y)],
        means='ALL THAT RESEARCH MONEY WENT INTO A ROCKET THAT HAD NOT YET BROUGHT IN REVENUE')
    add('reading', 'split', [1, 2], title='OUR READING OF THE FIGURES, 2025', sub='Our reading, not SpaceX\'s words',
        items=[('IT HAD BECOME', 'A SATELLITE-INTERNET BUSINESS', 'STARLINK, THE PART MAKING MONEY', Y), ('THAT ALSO', 'BUILDS ITS OWN ROCKETS', 'THE ROCKETS WERE THE PART LOSING MONEY', W)], means='THE ROCKETS WERE THE PART LOSING MONEY')
    add('prospectus', 'rows', [2], title='WHAT A PROSPECTUS IS', sub='SpaceX 424B4; our summary',
        items=[('IN PLAIN WORDS', 'THE DOCUMENT A COMPANY FILES BEFORE SELLING SHARES TO THE PUBLIC', 'OUR SUMMARY, NOT A QUOTE', Y), ('SPACEX PUBLISHED ONE', 'JUNE 2026', 'THE 424B4 PROSPECTUS', W)])
    add('prosp_flow', 'timeline', [1, 2, 3], title='HOW SHARES GET SOLD', sub='The order of events',
        items=[('FIRST', 'FILE A PROSPECTUS', 'THE DOCUMENT SHOWS THE BUSINESS', W), ('THEN', 'SELL SHARES', 'TO THE PUBLIC', Y), ('SPACEX\'S WAS', 'JUNE 2026', 'AND IT SHOWED A THIRD BUSINESS', W)])
    add('merge', 'flow', [1, 2, 3], title='2 FEBRUARY 2026: SPACEX BOUGHT XAI', sub='SpaceX 424B4, Note 1',
        items=[('THE BUYER', 'SPACEX', 'ROCKETS AND STARLINK', W), ('BOUGHT ON 2 FEB 2026', 'XAI', 'AN ARTIFICIAL INTELLIGENCE COMPANY', Y), ('XAI ALSO OWNED', 'THE SOCIAL NETWORK X', '', W)])
    add('recast', 'doc', [1], kick='SPACEX 424B4, BASIS OF PRESENTATION', head='THE FILING SAYS',
        quote='retrospectively recast for all periods presented ... because these transactions were between entities under common control',
        gloss='SPACEX REDREW EVERY PAST YEAR TO INCLUDE XAI AND X')
    add('thennow', 'cols', [1, 2], title='WHY EARLIER SALES LOOK BIGGER', sub='Same years, two ways of counting',
        items=[('THEN', 'SPACEX ALONE', 'SALES AS SPACEX\'S OWN WERE AT THE TIME', W), ('NOW', 'WITH XAI AND X', 'THE GROUP\'S EARLIER SALES LOOK BIGGER', Y)])
    add('fromhere', 'rows', [1], title='FROM HERE ON', sub='So every figure is counted the same way',
        items=[('EVERY FIGURE FOR SPACEX AS A WHOLE', 'INCLUDES XAI AND X', 'IN THE PAST YEARS AND IN THE LATEST ONES', Y)])
    add('cagr', 'cols', [1, 2, 3], title='THE GROUP\'S SALES, 2023 TO 2025', sub='Our arithmetic from the 424B4',
        items=[('2023', '$10.4B', 'GROUP SALES', W), ('2025', '$18.7B', 'GROUP SALES', Y), ('OUR ARITHMETIC', 'ABOUT 34% A YEAR', 'IN TWO YEARS, ABOUT 1.8 TIMES', W)],
        means='THE GROUP\'S SALES GREW ABOUT 34 PERCENT A YEAR FROM 2023 TO 2025')
    add('ai_sources', 'rows', [1, 2, 3, 4], title='WHERE THE AI BUSINESS\'S SALES CAME FROM', sub='2025, SpaceX 424B4',
        items=[('SOURCE 1', 'ADVERTISING ON X', '', W), ('SOURCE 2', 'SUBSCRIPTIONS', '', Y), ('SOURCE 3', 'DATA DEALS', '', W), ('SOURCE 4', 'GROK ACCESS', 'ACCESS TO ITS GROK AI MODELS', W)])
    add('shares', 'timeline', [1, 2, 3], title='A SHARE SALE, IN PLAIN WORDS', sub='What changed hands',
        items=[('SPACEX GIVES', 'PART OF THE COMPANY', 'SHARES', W), ('OUTSIDE INVESTORS GIVE', 'THEIR CASH', 'IN RETURN FOR THE SHARES', Y), ('THE BANKS RUNNING THE SALE', 'BOUGHT EVERY EXTRA SHARE', 'THEY HAD THE RIGHT TO BUY', W)])
    add('use_of', 'rows', [1, 2, 3, 4], title='WHAT THE SHARE-SALE MONEY IS FOR', sub='424B4, Use of Proceeds',
        items=[('THE PROSPECTUS SAID', 'TO FUND THE COMPANY\'S GROWTH', 'NO AMOUNT GIVEN FOR EACH USE', W), ('FIRST IN ITS LIST', 'AI COMPUTING', '', Y), ('THEN', 'LAUNCH', '', W), ('THEN', 'SATELLITES', 'AND GENERAL PURPOSES', W)])

    add('who', 'banner', [1], title='WHO IS TELLING THIS', sub='NASA interview, 15 January 2013',
        items=[('PRESIDENT OF SPACEX', 'GWYNNE SHOTWELL', 'LATER TOLD A NASA INTERVIEWER WHAT HER HARDEST JOB HAD BEEN', Y)])

    # ======== v2b (draft 3w, 19 Dec 2026): panels for the changed chapters 1-4 sentences and for chapters 5-7 ========
    add('salesthree', 'rows', [1, 2, 3, 4], title='WHERE THE SALES CAME FROM, JULY TO SEPTEMBER 2026', sub="SpaceX Q3 2026 release; our sums; sales = money customers paid",
        items=[('ROCKETS', '12%  $1,767M', 'ABOUT ONE DOLLAR IN EVERY EIGHT', W), ('STARLINK', '36%  $5,248M', 'MORE THAN A THIRD', Y), ('AI', '52%  $7,560M', 'ABOUT HALF: THE BIGGEST SELLER', W), ('THE QUESTION', 'WHICH OF THE THREE PAYS FOR THE OTHERS?', 'OUR ARITHMETIC, FROM SPACEX\'S OWN FIGURES', (250, 232, 228))],
        means='THE NEWEST BUSINESS SELLS THE MOST', theme='butter')
    add('start', 'cols', [1, 2], title='14 MARCH 2002', sub='Where SpaceX\'s story starts',
        items=[('INCORPORATED', '14 MARCH 2002', 'SPACE EXPLORATION TECHNOLOGIES, SPACEX FOR SHORT', Y), ('ITS FOUNDER', 'ELON MUSK', '', W)])
    add('steady', 'flow', [1, 2, 3], title='HOW THE 2008 CONTRACT PAID', sub='Paid per delivery',
        items=[('THE ROCKETS WORK', 'FLIGHTS HAPPEN', 'CARGO REACHES THE STATION', W), ('NASA PAYS', 'PER DELIVERY', 'FOR EACH FLIGHT', Y), ('RESULT', 'STEADY INCOME', 'AS LONG AS THE ROCKETS WORKED', W)],
        means='STEADY INCOME, IF THE ROCKETS WORK')
    add('payhow', 'rows', [1, 2], title='TWO WAYS NASA PAID', sub='NASA SP-2014-617, chapters 5 and 6',
        items=[('2006 AGREEMENT', 'PAID PER MILESTONE', 'CARRIED ON THROUGH 2012. NASA PAID $396M; 18 MILESTONES ADDED', W), ('2008 CONTRACT', 'PAID PER DELIVERY', 'THE NEW MONEY WAS FOR DELIVERIES', Y)])
    add('tlsix', 'cols', [1, 2], title='MARCH TO AUGUST 2006', sub="NASA SP-2014-617; FAA, 2Q 2006",
        items=[('MAR 2006', 'FAILED LAUNCH', 'FALCON 1, ATTEMPT 1', W), ('18 AUG 2006', 'NASA DEAL: $278 MILLION', 'MONEY PAID ONE STEP AT A TIME', Y)], means='NASA MONEY, PAID STEP BY STEP')
    add('steps', 'rows', [1, 2], title='THE MILESTONES: WHAT NASA PAID FOR', sub='NASA paid as each agreed step was completed',
        items=[('EACH AGREED MILESTONE', 'PAID WHEN IT IS COMPLETED', 'NOT BEFORE', Y), ('SOME OF THEM', 'PROOF SPACEX COULD RAISE ITS OWN PART OF THE COST', 'THE FINANCIAL MILESTONES', W)])
    add('carried', 'tiles', [1, 2], title='PAYING FOR THE DEVELOPMENT, 2006 AGREEMENT', sub='NASA SP-2014-617; our sums',
        items=[('NASA, AFTER ADDING MORE', '$396M', '$278M, PLUS $118M ADDED', W), ('SPACEX ITSELF', '$454M', '53% OF THE TOTAL, OUR ARITHMETIC', Y)], means='SPACEX PAID MOST OF IT ITSELF')
    add('hardest', 'cols', [1, 2], title='SHOTWELL\'S HARDEST JOB', sub='Gwynne Shotwell, SpaceX\'s president, to a NASA interviewer',
        items=[('HER HARDEST JOB, PART 1', 'FINDING INVESTORS', 'PEOPLE WILLING TO PUT MONEY IN', Y), ('PART 2', 'PERSUADING CUSTOMERS TO BUY LAUNCHES', 'BEFORE THE ROCKETS HAD PROVED THEMSELVES', W)])
    add('trytwo', 'rows', [1, 2, 3], title='FALCON 1, ATTEMPT 2', sub='A second try',
        items=[('WHEN', 'MARCH 2007', 'FAA, 2Q 2007 LAUNCH REPORT', W), ('CLIMBED TO', 'ABOUT 300 KM', '', Y), ('RESULT', 'STILL MISSED ORBIT', '', W)])
    add('trythree', 'cols', [1, 2], title='FALCON 1, ATTEMPT 3', sub='A third failure',
        items=[('WHEN', 'AUGUST 2008', 'FAA, 2008 YEAR IN REVIEW', W), ('RESULT', 'A THIRD FAILURE', 'THE SPENT FIRST STAGE STRUCK THE SECOND', Y)])
    add('two_veh', 'flow', [1, 2, 3], title='WHAT THE MILESTONE MONEY HELPED BUILD', sub='Two vehicles',
        items=[('THE ROCKET', 'FALCON 9', 'CARRIES THINGS TO SPACE', W), ('THE CAPSULE', 'DRAGON', 'GOES ON TOP OF THE ROCKET', Y), ('RESULT', 'BOTH CAME GOOD', 'THE MONEY BUILT TWO WORKING VEHICLES', W)])
    add('berth', 'cols', [1, 2], title='DRAGON AT THE SPACE STATION', sub='NASA SP-2014-617; SpaceX 424B4',
        items=[('SPACEX COUNTS DRAGON AS THE', 'FIRST COMMERCIAL SPACECRAFT', 'TO DELIVER CARGO TO THE STATION', Y), ('AND TO', 'BRING CARGO BACK', 'DRAGON RETURNS WITH CARGO', W)])
    add('leadthree', 'cols', [1, 2, 3], title='STARLINK, FROM LAUNCH TO LARGEST', sub='SpaceX 424B4',
        items=[('2019', 'FIRST LAUNCH', '', W), ('2020', 'SERVICE FOR CUSTOMERS', 'CUSTOMERS START TO PAY', Y), ('WITHIN 3 YEARS OF FIRST LAUNCH', 'LARGEST OF ITS KIND', 'CONSTELLATION IN LOW ORBIT, SPACEX SAYS', W)])
    add('growth', 'rows', [1, 2, 3], title='STARLINK SALES, 2023 TO 2025', sub='Sales = the money customers paid; SpaceX 424B4 and our arithmetic',
        items=[('2023', '$3.9B', 'STARLINK SALES', W), ('2025', '$11.4B', 'STARLINK SALES', Y), ('OUR ARITHMETIC', 'ABOUT 2.9 TIMES', 'IN TWO YEARS', W)], means='SALES ALMOST TRIPLED')
    add('opdef', 'flow', [1, 2, 3], title='STARLINK, 2025: SALES AND PROFIT', sub="SpaceX 424B4; profit from running it = operating profit",
        items=[('SALES', '$11.4B', 'WHAT CUSTOMERS PAID', W), ('MINUS', 'COSTS OF RUNNING IT', '', Y), ('OPERATING PROFIT', '$4.4B', 'WHAT WAS LEFT', W)])
    add('payrest', 'cols', [1], title='THE PART THAT PAYS', sub='Our reading of the figures',
        items=[('STARLINK, 2025', 'THE PART OF SPACEX THAT COULD HELP PAY FOR THE REST', 'ITS PROFIT WAS MORE THAN ALL ROCKET SALES', Y)], means='STARLINK CAN HELP PAY FOR THE REST')
    add('starship', 'tiles', [1, 2], title='THE NEXT-GENERATION ROCKET', sub="SpaceX 424B4, rocket business, 2025",
        items=[('NAME', 'STARSHIP', 'SPACEX\'S NEXT-GENERATION ROCKET', W), ('RESEARCH SPENT, 2025', '$3 BILLION', 'ON A ROCKET THAT HAD NOT YET FLOWN A REVENUE MISSION', Y)], means='MONEY SPENT BEFORE ANY REVENUE')
    add('notsame', 'cols', [1, 2], title='SALES AGAINST MONEY MADE', sub="SpaceX 424B4, the group, 2025; our arithmetic",
        items=[('SALES', 'GROWING', 'ABOUT 34% A YEAR, 2023 TO 2025', W), ('OPERATING RESULT', 'A LOSS', 'GROWING SALES ARE NOT THE SAME AS MAKING MONEY', Y)], means='SALES UP, BUT STILL A LOSS')
    add('aisank', 'split', [1, 2], title='THE AI BUSINESS AND THE GROUP', sub='2025, SpaceX 424B4',
        items=[('THE AI BUSINESS', 'LOST $6.4 BILLION', 'MORE THAN STARLINK\'S WHOLE PROFIT', Y), ('BECAUSE OF IT', 'THE WHOLE GROUP LOST MONEY', '', W)], means='AI\'S LOSS SANK THE GROUP')
    add('cash_more', 'cols', [1], title='AFTER THE SHARE SALE', sub="SpaceX Q3 2026 release; 15 June 2026",
        items=[('NEW CASH, AFTER COSTS', 'ABOUT $85.7 BILLION', 'FAR MORE THAN ITS BUSINESSES BROUGHT IN: MONEY IT COULD SPEND ON GROWING', Y)], means='FAR MORE CASH THAN THE BUSINESS MAKES')
    add('bonds', 'split', [1, 2], title='ELEVEN DAYS AFTER THE SHARE SALE CLOSED', sub="SpaceX 8-Ks of 15 and 26 June 2026; our arithmetic",
        items=[('15 JUNE 2026', 'THE SHARE SALE CLOSED', 'OUTSIDE INVESTORS BOUGHT SHARES', W), ('11 DAYS LATER', 'BONDS SOLD: $25B', 'BORROWED FROM INVESTORS, PAID BACK LATER WITH INTEREST', Y)])
    add('bridge', 'timeline', [1, 2, 3], title='WHAT THE BOND MONEY DID', sub='SpaceX 8-Ks of 23 and 26 June 2026; 10-Q Q2 2026',
        items=[('BONDS SOLD', '$25 BILLION', 'JUNE 2026', Y), ('PAID OFF', 'A BRIDGE LOAN ($20B)', 'TAKEN OUT EARLIER THAT YEAR', W), ('RESULT', 'REPAID IN FULL', 'ANYTHING LEFT: GENERAL PURPOSES', W)])
    add('pile', 'cols', [1, 2, 3], title='THE PILE, END OF JUNE 2026', sub='SpaceX Q2 2026 release; 10-Q Q2 2026',
        items=[('THE PILE', 'ABOUT $100 BILLION', 'CASH AND MONEY LENT TO GOVERNMENTS', Y), ('ABOUT $93.5B', 'CASH, OR CLOSE TO IT', '', W), ('ABOUT $6.5B', 'SHORT-TERM SECURITIES', 'MONEY IT HAD LENT TO GOVERNMENTS', Y)])
    add('bothcash', 'cols', [1], title='WHAT ITS FILINGS SAY', sub="SpaceX 10-Q Q2 2026; Q2 2026 release",
        items=[('THE FILINGS LIST BOTH', 'AMONG ITS MAIN SOURCES OF CASH', 'THE CASH AND THE SHORT-TERM SECURITIES', Y)], means='A PILE OF ABOUT $100B TO SPEND')
    add('ask', 'rows', [1, 2], title='EVERYTHING THAT FOLLOWS TRACKS THAT PILE', sub='Chapter 5',
        items=[('QUESTION 1', 'WHERE IS THE MONEY GOING?', '', Y), ('QUESTION 2', 'CAN THE BUSINESS PAY ITS OWN WAY YET?', '', W)])
    add('tbl', 'table', [1, 2, 3, 4], title='THE THREE BUSINESSES, SIDE BY SIDE', sub="SpaceX Q3 2026 release; 10-Q; our sums",
        heads=['ROCKETS', 'STARLINK', 'AI'], rows=[('SALES, Q3 2026', ['$1.77B', '$5.25B', '$7.56B'], 2, 'GREW FASTEST'),
        ('OPERATING RESULT, JAN-SEP 2026 (MADE OR LOST FROM RUNNING IT)', ['-$1.2B', '+$5.2B', '-$3.3B'], 1, 'ONLY ONE IN THE GREEN'),
        ('BUILDING SPEND, Q3 2026 (TOTAL $19.6B)', ['$1.6B', '$1.5B', '$16.4B'], 2, '84% OF IT'),
        ('BUILDING PER $1 OF SALES, Q3 2026', ['$0.91', '$0.29', '$2.18'], 2, 'OVER 2x ITS SALES')])
    add('three_reasons', 'cols', [1, 2, 3], title='SPACEX GIVES THREE REASONS', sub='For the third-quarter jump in sales',
        items=[('REASON 1', 'RENTING OUT COMPUTING POWER', 'NEW CONTRACTS WITH OTHER COMPANIES', W), ('REASON 2', 'MORE USE OF GROK', '', Y), ('REASON 3', 'CURSOR', 'BOUGHT AUG 2026, PAID IN SPACEX SHARES', W)])
    add('anthropic', 'cols', [1, 2], title='ONE OF THE COMPUTING CONTRACTS', sub='SpaceX 424B4 prospectus (11 Jun 2026), Business',
        items=[('ANTHROPIC, AGREED MAY 2026', '$1.25 BILLION A MONTH', 'TO MAY 2029', Y), ('BUT', 'EITHER SIDE MAY END IT', 'AFTER THE FIRST 3 MONTHS, ON 90 DAYS\' NOTICE', W)])
    add('rentout', 'flow', [1, 2, 3], title='BUILT FOR AI, RENTED OUT', sub='SpaceX 424B4, Business',
        items=[('SPACEX\'S', 'DATA CENTRES', 'BUILT FOR AI', W), ('RENTED', 'COMPUTING POWER', 'STRAIGHT OUT', Y), ('TO', 'OTHER AI COMPANIES', 'SUCH AS ANTHROPIC', W)], means='IT RENTS OUT WHAT IT BUILDS')
    add('balance', 'cols', [1, 2], title='STARLINK AGAINST THE OTHER TWO', sub="SpaceX Q3 2026 release, nine months; our arithmetic",
        items=[('STARLINK, A PROFIT OF', '+$5.2B', 'MADE FROM RUNNING ITS BUSINESS', Y), ('ROCKETS AND AI, LOSSES OF', '-$1.2B AND -$3.3B', 'PUT TOGETHER, SMALLER THAN STARLINK\'S PROFIT', W)])
    add('onlystar', 'cols', [1], title='WHO PAYS ITS OWN WAY', sub="SpaceX Q3 2026 release, nine months; our arithmetic",
        items=[('LEFT OVER', '+$705 MILLION', 'A SMALL OPERATING PROFIT FOR THE WHOLE GROUP, MATCHING SPACEX\'S OWN TOTAL', Y)], means='ONLY STARLINK PAYS ITS WAY')
    add('build_def', 'tiles', [1, 2, 3], title='WHAT "BUILDING" MEANS', sub='Things that last for years',
        items=[('BUILDING 1', 'DATA CENTRES', 'FULL OF AI COMPUTERS', W), ('BUILDING 2', 'ROCKETS AND LAUNCH SITES', '', Y), ('BUILDING 3', 'STARLINK SATELLITES', '', W)], means='BUILDING = THINGS THAT LAST FOR YEARS')
    add('cashnote', 'cols', [1, 2], title='CASH IS NOT PROFIT', sub='SpaceX 10-Qs',
        items=[('CASH INCLUDES', 'MONEY CUSTOMERS PAID UP FRONT', '', Y), ('AND LEAVES OUT', 'COSTS THAT USE NO CASH', 'LIKE EQUIPMENT WEARING OUT', W)])
    add('cantcover', 'cols', [1], title='JULY TO SEPTEMBER 2026', sub="SpaceX 10-Qs; Q3 2026 release; our arithmetic",
        items=[('THE BUSINESS', 'COULD NOT YET COVER ITS BUILDING', 'ABOUT $10B SHORT OF THE CASH IT NEEDED', Y)], means='THE BUSINESS CAN\'T YET PAY FOR ITS BUILDING')
    add('bondsheld', 'rows', [1, 2], title='WHAT THE SEPTEMBER PILE WAS MADE OF', sub="30 Sep 2026; Q3 2026 release (cash); 10-Q Q3 2026, Note 7",
        items=[('CASH', '$51.3B', 'A MAIN SOURCE OF MONEY TO SPEND', W), ('GOVERNMENT BONDS', '$38.5B', 'SHORT-TERM SECURITIES, ALSO A MAIN SOURCE', Y)])
    add('shrink', 'cols', [1], title='THE PILE, 30 JUNE TO 30 SEPTEMBER', sub="SpaceX 10-Q Q2 2026; Q3 2026 release; our arithmetic",
        items=[('THE PILE BUILT UP BY THE SHARE SALE', 'WAS SHRINKING', 'DOWN ABOUT $10B IN THREE MONTHS', Y)], means='THE SHARE-SALE MONEY IS PAYING THE GAP')
    add('twice', 'cols', [1], title='BUILDING AGAINST SALES, Q3 2026', sub="SpaceX Q3 2026 release; our arithmetic",
        items=[('THE AI BUSINESS', 'SPENT MORE THAN TWICE WHAT IT SOLD', 'THE OTHER TWO SPENT LESS THAN THEY SOLD', Y)], means='AI BUILDS MORE THAN TWICE WHAT IT SELLS')
    add('pulling', 'cols', [1, 2], title='JANUARY TO SEPTEMBER, 2025 AGAINST 2026', sub="SpaceX 10-Q Q3 2026; Q3 2026 release; our arithmetic",
        items=[('SALES', 'ALMOST DOUBLED', '$13.7B TO $27.1B', W), ('BUILDING', 'GREW MUCH FASTER', '$13.8B TO $48.1B', Y)], means='BUILDING IS PULLING AHEAD OF SALES')
    add('backlog_def', 'bignum', [1], title='BACKLOG', sub='SpaceX\'s word for sales already lined up',
        items=[('BACKLOG =', 'WORK CUSTOMERS HAVE SIGNED UP FOR', 'SOME OF IT ALREADY PAID FOR, THAT SPACEX HAS NOT YET DONE', Y)])
    add('grew', 'cols', [1], title='THE BACKLOG, NINE MONTHS', sub='SpaceX 424B4 (31 Dec 2025); 10-Q Q3 2026 (30 Sep 2026)',
        items=[('BACKLOG GREW', '$28.4B TO $63B', 'FROM THE END OF 2025 TO NINE MONTHS LATER', Y)])
    add('quarters', 'cols', [1, 2], title='HOW BIG IS THE BACKLOG?', sub="SpaceX 10-Q Q3 2026; Q3 2026 release; our arithmetic",
        items=[('$63.0B', 'ABOUT 4 QUARTERS OF SALES', 'AT THE THIRD QUARTER\'S RATE OF $14.6B', W), ('BUT SPACEX EXPECTS', 'ABOUT 67% WITHIN A YEAR', 'TO TURN INTO SALES', Y)], means='MUCH OF NEXT YEAR\'S SALES ALREADY SIGNED')
    add('three_builds', 'cols', [1, 2, 3], title='EACH BUSINESS BUILDS SOMETHING DIFFERENT', sub='SpaceX filings',
        items=[('ROCKETS', 'STARSHIP', 'THE ROCKET WHOSE RESEARCH COST SO MUCH IN 2025', W), ('STARLINK', 'NEW SATELLITES', 'AND THE GROUND STATIONS THAT TALK TO THEM', Y), ('AI', 'DATA CENTRES', 'FULL OF CHIPS', W)])
    add('flight', 'cols', [1, 2, 3], title='STARSHIP, THIRD QUARTER OF 2026', sub="SpaceX Q3 2026 release; 424B4 (Starship V3 plan)",
        items=[('FIRST', 'ORBITAL FLIGHT', 'IN THE SAME QUARTER', W), ('CARRYING', 'A NEW GENERATION OF STARLINK SATELLITES', '26 STARLINK V3 SATELLITES', Y), ('ACCORDING TO SPACEX', 'FIRST MISSION THAT BROUGHT IN REVENUE', 'STARSHIP V3 (PLAN): 100 TONNES TO ORBIT, FULLY REUSABLE', W)])
    add('louisiana', 'tiles', [1, 2, 3], title='BEYOND STARSHIP ITSELF', sub='Plans, SpaceX Q3 2026 release',
        items=[('PLAN', 'A NEW SPACEPORT IN LOUISIANA', 'STARBASE', W), ('DESIGNED FOR', 'THOUSANDS OF STARSHIP FLIGHTS A YEAR', '', Y), ('FIRST LAUNCH TARGETED', '2029', '', W)])
    add('vthree', 'cols', [1, 2], title='WHAT STARLINK BUILDS', sub='Plans, SpaceX Q3 2026 release; 424B4',
        items=[('NEW SATELLITES (STARLINK V3, A PLAN)', 'UP TO 60 PER STARSHIP LAUNCH', 'SPACEX EXPECTS', Y), ('ALSO', 'GROUND STATIONS', 'THE DISHES THAT TALK TO THE SATELLITES', W)])
    add('gw', 'rows', [1, 2], title='BUILDING FOR AI', sub="Computing capacity in gigawatts; SpaceX Q3 2026 release",
        items=[('30 SEPTEMBER 2025', '0.6 GW', 'A YEAR EARLIER', W), ('30 SEPTEMBER 2026', '1.7 GW', 'NEARLY TRIPLED IN A YEAR (OUR ARITHMETIC)', Y)])
    add('lease', 'timeline', [1, 2, 3], title='RENTING THE EQUIPMENT', sub='SpaceX 8-K, 1 December 2026 (filed 4 December)',
        items=[('AN APOLLO-LINKED ENTITY', 'BUYS THE EQUIPMENT', 'UP TO ABOUT $51.3B OF AI COMPUTING EQUIPMENT', W), ('THEN', 'LEASES IT TO SPACEX', '', Y), ('SPACEX', 'PAYS RENT OVER ABOUT 5 YEARS', 'AVERAGE RATE ABOUT 8.28%', W)], means='RENT, NOT ALL THE CASH AT ONCE')
    add('terafab', 'cols', [1, 2], title='TERAFAB', sub='SpaceX 424B4 (June 2026); Texas, August 2026',
        items=[('A CHIP PLAN WITH TESLA AND INTEL', 'TERAFAB', 'MAKE CHIPS', Y), ('AUGUST 2026: TEXAS ANNOUNCED ITS FIRST PHASE', 'OVER $16.8 BILLION', 'THE CHIP PLAN HAD BECOME A NAMED PROJECT', W)])
    add('three_q', 'cols', [1, 2, 3], title='THREE QUESTIONS THE FILINGS LEAVE OPEN', sub='SpaceX 10-Q Q3 2026; 424B4; 8-K 7 Dec 2026',
        items=[('QUESTION 1', 'WHO IS CUSTOMER B?', '', Y), ('QUESTION 2', 'WHICH TERMS, BEYOND PRICE, STOPPED A TESLA COMBINATION?', '', W), ('QUESTION 3', 'HOW IS THE SHARE-SALE MONEY SPLIT?', 'BETWEEN AI, LAUNCH AND SATELLITES', W)])
    add('committee', 'rows', [1, 2, 3], title='20 OCTOBER 2026', sub='SpaceX 10-Q, Q3 2026, MD&A',
        items=[('THE BOARD', 'SET UP A SPECIAL COMMITTEE', '', W), ('TO LOOK AT', 'COMBINING WITH TESLA', '', Y), ('A POSSIBLE COMBINATION', 'TWO COMPANIES JOINING', '', W)])
    add('dissq', 'doc', [1], kick='SPACEX 8-K, 7 DEC 2026', head='THE TWO SIDES SAID',
        quote='the parties were unable to reach agreement on price and other terms', gloss='NO DEAL ON THE PRICE OR OTHER TERMS')
    add('dissolved', 'cols', [1, 2, 3], title='7 DECEMBER 2026', sub='SpaceX 8-K, 7 Dec 2026',
        items=[('THE TWO SIDES WERE', 'UNABLE TO REACH AGREEMENT', 'ON PRICE AND OTHER TERMS', Y), ('THE COMMITTEE', 'WAS DISSOLVED', '', W), ('SPACEX SAYS', 'STAND-ALONE STRATEGY CONTINUES', '', W)])
    add('nextfour', 'rows', [1, 2, 3, 4], title='FOUR THINGS COME NEXT', sub='SpaceX Q3 2026 release; 10-Q; 424B4',
        items=[('FIRST', 'NEXT QUARTERLY RESULTS: DATE NOT YET ANNOUNCED', '', Y), ('THEN, FIRST HALF OF 2027', 'AIRWAVES DEAL FOR STARLINK MOBILE', 'EXPECTED TO CLOSE', W), ('12 JUNE 2027', 'MUSK\'S SHARES LEAVE THE LOCK-UP', '', W), ('BY 30 NOV 2027', 'ECHOSTAR AIRWAVES PURCHASE', 'SPACEX\'S ASSUMPTION', W)])

    add('onethird', 'cols', [1], title='IF THAT ONE CUSTOMER LEFT', sub="SpaceX 10-Q Q3 2026, Concentration of risk; our reading",
        items=[('34.5% OF REVENUE, JULY TO SEPTEMBER 2026', 'ABOUT A THIRD OF THE COMPANY\'S SALES WOULD GO WITH IT', '', Y)], means='A THIRD OF SALES FROM ONE CUSTOMER')
    add('alone', 'cols', [1], title='ABOUT 82.3% OF THE VOTES', sub='SpaceX 424B4, after the share sale',
        items=[('WITH THAT MANY, MUSK', 'ALONE COULD DECIDE ANY VOTE OF THE SHAREHOLDERS', '', Y)], means='HE ALONE CONTROLS THE VOTES')

    add('paysfour', 'cols', [1, 2], title='WHAT THE GOOD NEWS SHOWS', sub="SpaceX Q3 2026 release; 10-Q; our arithmetic",
        items=[('THE BUSINESS THAT PAYS FOR THE OTHERS', 'STARLINK, STILL GROWING', 'ITS PROFIT ABOUT DOUBLE A YEAR EARLIER', Y), ('THE BIGGEST SPENDER', 'COVERED ITS RUNNING COSTS', 'AI, FOR ONE QUARTER: JULY TO SEPTEMBER 2026', W)], means='STARLINK GROWING; AI COVERED ITS COSTS FOR ONE QUARTER')
    add('appol', 'split', [1, 2], title='FOR ITS AI COMPUTERS', sub="SpaceX 8-K filed 4 Dec 2026 (lease signed 1 Dec)",
        items=[('AN APOLLO-LINKED INVESTOR', 'BUYS THE EQUIPMENT', 'UP TO ABOUT $51.3B', Y), ('THEN', 'LEASES IT TO SPACEX', 'SO SPACEX PAYS RENT, NOT ALL AT ONCE', W)])
    add('orbitq', 'doc', [1], kick='SPACEX 424B4 PROSPECTUS, 11 JUN 2026', head='ORBITAL AI COMPUTE SATELLITES',
        quote='We expect to begin deploying our orbital AI compute satellites as early as 2028', gloss='ORBITAL = IN ORBIT AROUND THE EARTH')
    add('watchthree', 'rows', [1, 2, 3], title='THREE THINGS WILL SHOW WHETHER THIS CAN LAST', sub='SpaceX Q3 2026 release; 424B4; 10-Q',
        items=[('WATCH 1', 'NEXT QUARTERLY RESULTS: DATE NOT YET ANNOUNCED', 'IS THE PILE STILL SHRINKING?', Y), ('WATCH 2', '12 JUNE 2027: THE LOCK-UP ON MUSK\'S SHARES ENDS', 'AFTER IT, HE IS FREE TO SELL SOME', W), ('WATCH 3', 'DURING 2027: TWO AIRWAVES PURCHASES', 'WHO PAYS NEXT?', W)], means='WATCH THE PILE')
    add('airtwo', 'tiles', [1, 2], title='TWO AIRWAVES PURCHASES, 2027', sub='AIRWAVES = RADIO FREQUENCIES TO REACH PHONES; SpaceX Q3 2026 release; 10-Q',
        items=[('FIRST HALF OF 2027', 'AIRWAVES DEAL FOR STARLINK MOBILE', 'EXPECTED TO CLOSE', Y), ('BY 30 NOV 2027 (SPACEX\'S ASSUMPTION)', 'ECHOSTAR AIRWAVES PURCHASE', 'ECHOSTAR DEBT PAID OFF: UP TO $8.5B; IN SPACEX SHARES: ABOUT $11.1B', W)])
    add('whonext', 'cols', [1], title='EACH OF THOSE WILL SHOW', sub='',
        items=[('WHO IS PAYING FOR SPACEX', 'NEXT', 'PAYMENT FOR ONE OF THEM MOSTLY IN SPACEX SHARES, NOT CASH', Y)])
    add('lockup', 'cols', [1, 2], title='12 JUNE 2027', sub='SpaceX 424B4, Shares Eligible for Future Sale',
        items=[('THE LOCK-UP ON MUSK\'S SHARES', 'COMES TO AN END', 'THE AGREEMENT THAT HAS KEPT THEM FROM BEING SOLD', Y), ('AFTER IT', 'FREE TO SELL SOME OF THEM', '', W)])

    add('whopays', 'cols', [1], title='THE QUESTION', sub='Our arithmetic, from SpaceX\'s figures',
        items=[('THE NEWEST BUSINESS WAS ALREADY THE BIGGEST SELLER', 'WHICH OF THE THREE PAYS FOR THE OTHERS?', 'SALES ARE NOT PROFIT', Y)])
    add('regd', 'cols', [1], title='AUGUST 2002', sub='SEC EDGAR, SpaceX filing index',
        items=[('SPACEX TOLD THE SEC', 'IT WAS RAISING MONEY PRIVATELY', 'FROM INVESTORS RATHER THAN THE PUBLIC', Y)])
    add('shotq', 'doc', [1], kick='NASA INTERVIEW, 15 JAN 2013', head='GWYNNE SHOTWELL, IN HER OWN WORDS',
        quote='I was focused on keeping the company alive, keeping people paid while we were struggling and getting through it', gloss='HER FOCUS: KEEPING THE COMPANY ALIVE')
    add('starshield', 'cols', [1], title='STARSHIELD', sub='SpaceX 424B4, Business',
        items=[('A SECURE VERSION OF STARLINK', 'FOR US NATIONAL SECURITY', '', Y)])
    add('timesfoursix', 'cols', [1], title='THE SHARE SALE CASH AGAINST A YEAR OF SALES', sub="SpaceX 424B4; Q3 2026 release; our arithmetic",
        items=[('$85.7B RECEIVED', 'ABOUT 4.6x', '2025 SALES OF SPACEX AS A WHOLE: $18.7B', Y)], means='FAR MORE CASH THAN A YEAR OF SALES')
    add('yearly', 'cols', [1, 2], title='ONE CONTRACT, OVER A YEAR', sub='Our arithmetic; SpaceX 424B4 and 10-Q',
        items=[('12 MONTHS x $1.25B', 'ABOUT $15B A YEAR', 'ANTHROPIC, AGREED MAY 2026', Y), ('IF IT RAN ITS FULL COURSE', 'OUR ARITHMETIC', 'EITHER SIDE MAY END IT AFTER THE FIRST 3 MONTHS', W)], means='ABOUT $15B A YEAR, IF IT RUNS ITS COURSE')
    add('tx', 'cols', [1], title='TERAFAB, AUGUST 2026', sub='Office of the Texas Governor, 6 Aug 2026',
        items=[('TEXAS ANNOUNCED ITS FIRST PHASE', 'OVER $16.8B', 'THE CHIP PLAN HAD BECOME A NAMED PROJECT', Y)])
    add('aifirst', 'banner', [1], title='THE AI BUSINESS, JULY TO SEPTEMBER 2026', sub='SpaceX Q3 2026 release',
        items=[('OPERATING PROFIT, FIRST TIME', '+$431 MILLION', 'IN THE FIGURES SPACEX HAS PUBLISHED', Y)], means='AI COVERED ITS RUNNING COSTS, FOR ONE QUARTER')
    add('custb', 'bignum', [1], title='ONE CUSTOMER OF THE AI BUSINESS', sub='SpaceX 10-Q Q3 2026, Concentration of risk',
        items=[('UNNAMED IN THE FILING', '34.5% OF SPACEX\'S SALES', 'JULY TO SEPTEMBER 2026', Y)])
    add('buyers', 'cols', [1, 2], title='SINCE JUNE 2026', sub="SpaceX 424B4; 8-K 26 Jun 2026; our arithmetic",
        items=[('NEW MONEY FROM', 'BUYERS OF THE SHARES', 'THE SHARE SALE', Y), ('AND FROM', 'BUYERS OF ITS BONDS', '$25B SOLD 26 JUNE 2026', W)])
    add('gapten', 'cols', [1, 2], title='JULY TO SEPTEMBER 2026', sub="Our arithmetic, from SpaceX's 10-Qs and Q3 2026 release",
        items=[('BUILDING RAN AHEAD OF', 'THE CASH THE BUSINESS PRODUCES', 'ABOUT $10B', Y), ('OUR READING', 'THE SHARE SALE CASH PAYS THE DIFFERENCE', '', W)], means='THE SHARE-SALE CASH PAYS THE GAP')

    add('cents', 'cols', [1, 2], title='BUILDING PER $1 OF SALES, Q3 2026', sub='Our arithmetic; SpaceX Q3 2026 release',
        items=[('STARLINK', 'ABOUT 29 CENTS', 'FOR EVERY DOLLAR OF ITS SALES', Y), ('THE ROCKETS', 'ABOUT 91 CENTS', 'FOR EVERY DOLLAR OF THEIR SALES', W)], means='THE OTHER TWO SPENT LESS THAN THEY SOLD')
    add('salestwo', 'bignum', [1], title='JANUARY TO SEPTEMBER', sub="SpaceX 10-Q Q3 2026; our arithmetic",
        items=[('SALES, FIRST THREE QUARTERS OF 2026', '$13.7B TO $27.1B', 'ALMOST DOUBLE THE SAME MONTHS A YEAR BEFORE', Y)])
    add('founders', 'tiles', [1, 2], title='WHO PAID FIRST', sub='SEC filing index; NASA SP-2014-617',
        items=[('FIRST', 'ITS FOUNDER AND PRIVATE INVESTORS', 'FROM 2002', Y), ('THEN', 'NASA', 'MILESTONE BY MILESTONE, LATER DELIVERY BY DELIVERY', W)])
    add('starl', 'cols', [1], title='AFTER THAT', sub='SpaceX 424B4; Q3 2026 release',
        items=[('THE MONEY CAME FROM', 'MILLIONS OF PEOPLE PAYING FOR STARLINK', 'EVERY MONTH', Y)])
    add('edu', 'banner', [1], title='BEFORE YOU GO', sub='Capital Unwrapped',
        items=[('THIS VIDEO IS FOR EDUCATION ONLY', 'NOT INVESTMENT ADVICE', 'EVERY FIGURE HERE COMES FROM A DATED SOURCE SHOWN ON SCREEN', Y)])

    add('lthirtyfive', 'tiles', [1, 2], title='LAUNCHES, JULY TO SEPTEMBER', sub='SpaceX Q3 2026 release',
        items=[('Q3 2026', '35 LAUNCHES', 'THE THIRD QUARTER OF 2026', Y), ('DOWN FROM', '44 LAUNCHES', 'THE SAME THREE MONTHS A YEAR EARLIER', W)])

    add('priv', 'cols', [1], title='FALCON 1, REACHING ORBIT', sub='FAA, 2008 Year in Review',
        items=[('PRIVATELY DEVELOPED', 'BUILT BY A COMPANY', 'NOT BY A GOVERNMENT', Y)])

    add('cashin', 'bignum', [1], title='JULY TO SEPTEMBER 2026', sub='SpaceX 10-Qs for Q2 and Q3 2026; our arithmetic',
        items=[('CASH IN FROM THE BUSINESS', '$9.6 BILLION', 'AFTER PAYING ITS RUNNING COSTS', Y)])
    add('aheadten', 'cols', [1], title='BUILDING AGAINST THAT CASH', sub="SpaceX 10-Qs; Q3 2026 release; our arithmetic",
        items=[('BUILDING RAN', 'ABOUT $10B AHEAD', 'OF THE CASH THE BUSINESS PRODUCED', Y)], means='BUILDING OUTRAN THE CASH BY ABOUT $10B')

def register(CH):
    load_content(); CH.update(ch_entries())
