"""pipeline/qa/frame_fill.py (R17, PILOT_LESSONS 109 and 110; 20 Dec 2026): a bare frame fails, a full picture passes, a half-empty card fails, a card sized to its
words on a picture passes, and the SpaceX v2 screens Albert flagged fail (only when their stills are in this workspace). Run: python3 tests/test_frame_fill.py"""
import pathlib, random, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import frame_fill as ff
fails = []
def expect(c, m):
    if not c: fails.append(m)

def grid_page(dark=False):
    bg, gl = ((24, 24, 24), (44, 44, 44)) if dark else ((247, 245, 240), (236, 234, 229))
    im = Image.new('RGB', (1920, 1080), bg); d = ImageDraw.Draw(im)
    for x in range(0, 1920, 96): d.line((x, 0, x, 1080), fill=gl, width=2)
    for y in range(0, 1080, 96): d.line((0, y, 1920, y), fill=gl, width=2)
    return im, d

def scene():
    """A busy full-frame picture: coloured blobs and strokes everywhere, plus noise."""
    rnd = random.Random(1); im = Image.new('RGB', (1920, 1080), (120, 150, 170)); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rnd.randrange(1920), rnd.randrange(1080); r = rnd.randrange(10, 60)
        d.ellipse((x, y, x + r, y + r), fill=tuple(rnd.randrange(256) for _ in range(3)))
    return im

def text_lines(d, x, y, n, w=520):
    for i in range(n): d.rectangle((x, y + i * 56, x + w - (i % 2) * 90, y + i * 56 + 30), fill=(250, 250, 250))

# 1. a bare grid page with one tiny label: FAIL (bare)
im, d = grid_page(); d.rectangle((130, 105, 600, 150), fill=(190, 40, 40))
r = ff.analyse(im); lvl, why = ff.verdict(r); expect(lvl == 'FAIL' and r['bare'] > 0.8, f'bare frame: {lvl} {r["bare"]:.2f} {why}')
# 2. the same on the dark page
im, d = grid_page(True); d.rectangle((130, 105, 600, 150), fill=(250, 200, 40))
r = ff.analyse(im); lvl, _ = ff.verdict(r); expect(lvl == 'FAIL' and r['bare'] > 0.8, f'bare dark frame: {lvl} {r["bare"]:.2f}')
# 3. a full picture: PASS
r = ff.analyse(scene()); lvl, why = ff.verdict(r); expect(lvl == 'PASS' and r['bare'] < 0.2, f'full picture: {lvl} {r["bare"]:.2f} {why}')
# 4. a full picture with a card sized to its words: PASS
im = scene(); d = ImageDraw.Draw(im); d.rectangle((120, 700, 760, 940), fill=(255, 255, 255), outline=(200, 30, 30), width=6)
for i in range(3): d.text((150, 725 + i * 70), 'WORDS ' * 6, fill=(0, 0, 0))
d.rectangle((150, 725, 700, 760), outline=(0, 0, 0), width=4); d.rectangle((150, 795, 700, 830), outline=(0, 0, 0), width=4); d.rectangle((150, 865, 700, 900), outline=(0, 0, 0), width=4)
r = ff.analyse(im); lvl, why = ff.verdict(r); expect(lvl == 'PASS', f'card on a picture: {lvl} {why}')
# 5. a half-empty card on a picture: words in the top third only -> FAIL (card empty)
im = scene(); d = ImageDraw.Draw(im); d.rectangle((120, 200, 1000, 900), fill=(20, 20, 20), outline=(200, 30, 30), width=6)
text_lines(d, 150, 230, 3, 600)
r = ff.analyse(im); lvl, why = ff.verdict(r); big = [c for c in r['cards'] if c[2] - c[0] > 700]
expect(lvl == 'FAIL' and big and big[0][4] > ff.FAIL_CARD_EMPTY and r['bare'] < 0.1, f'half-empty card: {lvl} {why} {[c[4] for c in r["cards"]]}')
# 6. a card on a picture with words filling it: not empty
im = scene(); d = ImageDraw.Draw(im); d.rectangle((120, 200, 1000, 900), fill=(20, 20, 20), outline=(200, 30, 30), width=6)
text_lines(d, 150, 230, 11, 700)
r = ff.analyse(im); big = [c for c in r['cards'] if c[2] - c[0] > 700]
expect(not big or big[0][4] < ff.WARN_CARD_EMPTY, f'full card: {[c[4] for c in r["cards"]]}')   # words everywhere: no flat fill left, so no (empty) card
# 7. two cards on a bare dark page (the 'A ROCKET NEEDS A LOAD' shape): FAIL
im, d = grid_page(True); d.rectangle((128, 200, 1000, 700), outline=(200, 30, 30), width=6); text_lines(d, 160, 240, 3, 600)
r = ff.analyse(im); lvl, _ = ff.verdict(r); expect(lvl == 'FAIL', f'one card on a dark page: {lvl} {r["bare"]:.2f}')
# 8. run(): a folder of stills; an empty folder is a FAIL, never a silent pass
import tempfile
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); (t / 'pack/stills/body').mkdir(parents=True)
    scene().save(t / 'pack/stills/body/still_1.5.jpg'); im, _ = grid_page(); im.save(t / 'pack/stills/body/still_3.0.jpg')
    nf, nw, n, lines = ff.run('x', t / 'pack'); expect(n == 2 and nf == 1 and any('body/3.0s' in l and l.startswith('FAIL') for l in lines), f'run: {nf} {n} {lines}')
    nf, nw, n, lines = ff.run('x', t / 'nothing'); expect(nf == 1 and n == 0, f'no stills must FAIL: {lines}')
# 9. the real SpaceX v2 screens (WHO BUYS STARLINK, A ROCKET NEEDS A LOAD), when the workspace has their pictures
bg = ROOT / 'WORK/pictures_v2a_work/bg'
for name in ('cv_carry_0', 'cv_customers_1'):
    f = bg / f'{name}.jpg'
    if f.exists():
        im = Image.open(f).crop((96, 54, 2016, 1134)); lvl, why = ff.verdict(ff.analyse(im)); expect(lvl == 'FAIL', f'SpaceX {name}: {lvl} {why}')
# 10. the pictures pack writes a FRAME line into map.md and OUT/frame_fill.txt (first line 'video: <name>', which contract_check reads)
import pictures_pack as pp
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); (t / 'work/stills/body').mkdir(parents=True); (t / 'out').mkdir(); (t / 'out/map.md').write_text('MAP\nPACE PASS\nINFO PASS\nrest\n')
    im, _ = grid_page(); im.save(t / 'work/stills/body/still_3.0.jpg')
    ok = pp.frame_into_map(t / 'zz-2099-test-pics', t / 'work', t / 'out'); m = (t / 'out/map.md').read_text().split('\n')
    expect(ok is False and m[3].startswith('FRAME FAIL') and m[0] == 'MAP' and m[1] == 'PACE PASS', f'pack FRAME line: {m[:5]}')
    expect((t / 'out/frame_fill.txt').read_text().split('\n')[0] == 'video: 2099-test', 'frame_fill.txt header')
    n = ff.run('x', t / 'out')[2]; expect(n == 1, f'the pack folder alone must hold its stills when --work is elsewhere (precheck reads the pack): {n}')
# 11. PANEL-FILL (21 Dec 2026, pictures review r13 finding 7): a big white document panel with its words in one corner is a FAIL; the same panel with words across it passes
def white_panel(words_h):
    im = scene(); d = ImageDraw.Draw(im); d.rectangle((260, 180, 1660, 900), fill=(255, 255, 255), outline=(18, 18, 18), width=7)
    for k in range(words_h): d.rectangle((300, 215 + k * 64, 300 + 1000 - (k % 3) * 120, 215 + k * 64 + 36), fill=(0, 0, 0))   # dense ink rows
    return im
r = ff.analyse(white_panel(2)); lvl, why = ff.verdict(r); big = [p for p in r['panels'] if p[2] - p[0] > 1000]
expect(lvl == 'FAIL' and big and big[0][4] >= ff.FAIL_PANEL_BARE and any('paper panel' in w for w in why), f'half-empty white panel: {lvl} {why} {r["panels"]}')
r = ff.analyse(white_panel(10)); lvl, why = ff.verdict(r)
expect(not any('paper panel' in w for w in why), f'full white panel must not be flagged: {why} {r["panels"]}')
# i236: a body still after the narration ends shows the end card: not judged here; the same bare frame a second earlier, or in the hook, is
import json, tempfile
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'v'; pk = pathlib.Path(d) / 'pack'; (v / 'voice').mkdir(parents=True)
    (v / 'voice/sentences.json').write_text(json.dumps([dict(t0=0, dur=9.0)]))
    for part in ('hook', 'body'): (pk / 'stills' / part).mkdir(parents=True)
    grid_page(dark=True)[0].save(pk / 'stills/body/still_12.0.jpg'); grid_page(dark=True)[0].save(pk / 'stills/body/still_8.0.jpg'); grid_page(dark=True)[0].save(pk / 'stills/hook/still_12.0.jpg')
    nf, nw, n, out = ff.run(v, pk); expect((nf, n) == (2, 2), f'the end card alone is left out: {nf} FAIL of {n} stills: {out}')
print('\n'.join(fails) if fails else 'frame_fill test: all good'); sys.exit(1 if fails else 0)
