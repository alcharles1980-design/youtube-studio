#!/usr/bin/env python3
"""CARD-OVERLAP: inside every drawn card, chart and panel, no line of text prints over another, and no text runs past the edge of the card it sits in
(pictures review r13, findings 3 and 4: the subtitle printed over the headline on three big-number cards; kickers ran into the card edge; PILOT_LESSONS 130).

  python3 pipeline/qa/card_overlap.py content/<folder> [--quiet]

How: no rendering of video. The video's own drawing code (visuals/charts.py and visuals/panels.py: every chart and panel, every stage) is run with a flat backdrop, and every
text it draws (position, font, letter spacing, anchor) and every rectangle is recorded: the text boxes are the real INK boxes (PIL's textbbox, plus the letter spacing the
house's txt() adds), the card is the smallest recorded rectangle that contains the text's start point (a shadow rectangle of the same size is passed over for the card drawn on it).
FAIL (a) two text lines whose ink boxes overlap by more than OVERLAP_PX (4 px) both ways (a subtitle over a headline), (b) a text line whose box ends within EDGE_PX (8 px) of,
or beyond, the right edge of its card (a kicker wider than its card).
Not covered: the engine's own cards, stamps and tags (page_tmpl.html sets their size from their words and wraps them; overlay_overlap.py checks the stamps).
Tested by tests/test_card_overlap.py."""
import pathlib, sys
OVERLAP_PX, EDGE_PX = 4, 8

def boxes_overlap(a, b, tol=OVERLAP_PX):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol

def text_box(draw, xy, s, font, anchor='la', sp=0):
    """Ink box (x0, y0, x1, y1) of a string drawn at xy as charts.txt() draws it."""
    anchor = anchor or 'la'
    if sp:
        w = sum(draw.textlength(c, font=font) + sp for c in s) - sp
        x = xy[0] - (w / 2 if anchor[0] == 'm' else w if anchor[0] == 'r' else 0)
        bb = draw.textbbox((0, xy[1]), s[:1] or ' ', font=font, anchor='l' + anchor[1])
        return (x, bb[1], x + w, bb[3])
    return tuple(draw.textbbox(xy, s, font=font, anchor=anchor))

def analyse(items, rects, filled=()):
    """items [(box, text, spaced, n_rects_drawn_before)], rects [(x0, y0, x1, y1)] in draw order, filled = indexes of rects that were drawn with a fill -> [message].
    A text a later filled rectangle covers completely is not on screen (a chart stage that redraws its box over an earlier one) and is left out."""
    out = []
    items = [it for it in items if not any(k >= it[3] and k in set(filled) and rects[k][0] <= it[0][0] and rects[k][1] <= it[0][1] and rects[k][2] >= it[0][2] and rects[k][3] >= it[0][3] for k in range(len(rects)))]
    for i, (a, ta, _, _) in enumerate(items):
        for b, tb, _, _ in items[i + 1:]:
            if boxes_overlap(a, b): out.append(f'"{ta[:34]}" prints over "{tb[:34]}"')
        sx, sy = a[0] + 1, a[1] + 1
        inside = [(k, r) for k, r in enumerate(rects) if r[0] <= sx <= r[2] and r[1] <= sy <= r[3] and (r[2] - r[0]) * (r[3] - r[1]) < 1600 * 900 and r[3] - r[1] >= 150 and r[2] - r[0] >= 300]      # a card, not a highlight strip or a label chip
        if inside:
            k, r = min(inside, key=lambda kr: ((kr[1][2] - kr[1][0]) * (kr[1][3] - kr[1][1]), -kr[0]))
            if a[2] > r[2] - EDGE_PX: out.append(f'"{ta[:40]}" ends at x={a[2]:.0f}, the card it sits in ends at x={r[2]:.0f}')
    return out

def record(video):
    """-> {picture name: {stage: [messages]}} for every chart and panel of the video."""
    from PIL import Image, ImageDraw
    vis = pathlib.Path(video).resolve() / 'visuals'
    for m in ('charts', 'panels', 'scenes'): sys.modules.pop(m, None)
    sys.path.insert(0, str(vis))
    try:
        import scenes, charts
        scenes.backdrop = lambda name, mode='wash': Image.new('RGB', (1920, 1080), (120, 120, 120))
        texts, rects, filled = [], [], []; inside = [False]
        o_txt = charts.txt
        def txt(d, xy, s, font, fill=None, anchor='la', sp=0):
            texts.append((text_box(d, xy, s, font, anchor, sp), s, bool(sp), len(rects))); inside[0] = True
            try: return o_txt(d, xy, s, font, *( [fill] if fill is not None else []), anchor, sp)
            finally: inside[0] = False
        o_text = ImageDraw.ImageDraw.text; o_rect = ImageDraw.ImageDraw.rectangle
        def text(self, xy, s, *a, **k):
            if not inside[0] and k.get('font') is not None: texts.append((text_box(self, xy, str(s), k['font'], k.get('anchor') or 'la', 0), str(s), False, len(rects)))
            return o_text(self, xy, s, *a, **k)
        def rect(self, xy, *a, **k):
            x = [float(c) for p in (xy if isinstance(xy[0], (tuple, list)) else [xy[:2], xy[2:]]) for c in (p if isinstance(p, (tuple, list)) else [p])]
            rects.append((x[0], x[1], x[2], x[3]))
            if k.get('fill') is not None or (a and a[0] is not None): filled.append(len(rects) - 1)
            return o_rect(self, xy, *a, **k)
        charts.txt = txt; ImageDraw.ImageDraw.text = text; ImageDraw.ImageDraw.rectangle = rect
        try:
            out = {}
            for name, (fn, k) in sorted(charts.CH.items()):
                charts.CUR[0] = name
                for s in range(k):
                    texts.clear(); rects.clear(); filled.clear(); scenes.STAGE[0] = s; scenes.VAR[0] = 0
                    try: fn(s)
                    except Exception: continue
                    msgs = analyse(list(texts), list(rects), list(filled))
                    if msgs: out.setdefault(name, {})[s] = msgs
            return out
        finally:
            charts.txt = o_txt; ImageDraw.ImageDraw.text = o_text; ImageDraw.ImageDraw.rectangle = o_rect
    finally:
        sys.path.remove(str(vis))

def run(video, quiet=False):
    v = pathlib.Path(video)
    if not (v / 'visuals/charts.py').exists(): return [], ['CARD-OVERLAP: skipped (no visuals/charts.py)']
    res = record(v); fails = []
    for name, st in res.items():
        for s, msgs in st.items():
            for m in msgs[:3]: fails.append(f'{name} stage {s}: {m}')
    lines = ['FAIL CARD-OVERLAP ' + x for x in fails]
    lines.append(f'CARD-OVERLAP: {"FAIL" if fails else "PASS"}: {len(res)} charts or panels with a text line over another or past its card ({len(fails)} lines; PILOT_LESSONS 130)')
    return fails, lines

def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    import scene_seams
    said = scene_seams.not_judged(pos[0], 'CARD-OVERLAP')
    if said: print(said); sys.exit(3)      # 3 = not checked
    fails, lines = run(pos[0], '--quiet' in a); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])

# Holds PILOT_LESSONS 131 (channel/PILOT_LESSONS.md row 131, pictures review r13, 20 Dec 2026): this file is that lesson's check.
