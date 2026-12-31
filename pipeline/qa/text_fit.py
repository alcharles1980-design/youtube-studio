#!/usr/bin/env python3
# Holds PILOT_LESSONS 160 (channel/PILOT_LESSONS.md row 160, 20 Dec 2026): headline text clipped by or over its own box or kicker.
"""TEXTFIT: R18e, text fits (Albert, 20 Dec 2026: "text overlapping"). Numbers: channel/imagery_targets.json "textfit".

  python3 pipeline/qa/text_fit.py content/<folder> [--quiet]                 read the newest pictures pack's textfit.json for this video (strict: no measurement = FAIL)
  python3 pipeline/qa/text_fit.py hook content/<folder> HOOK.html OUT.json        measure the built hook page every 0.75 s and judge it (precheck --stage opening)
  python3 pipeline/qa/text_fit.py measure content/<folder> PAGE.html OUT.json [--paras 45-53]   measure the built page in a browser (Playwright, as shoot.py does), write OUT.json

The measurement is a real browser pass over the page the engine built (it defines render(t)): for every step of the plan, at each point of step_sample_points of the
step's time span, render(t) is called and every text element's box (the text's own range) is read. A text's container is its nearest card / panel / source line /
note / element marked data-fit, else the page.
  FAIL  a text box not inside its container (tolerance_px) or not inside the page
  FAIL  two text boxes that intersect (area over min_overlap_px2); the message names the paragraph, the step and BOTH texts
textfit.json: {video, page_sha, steps: [{p, j, t, boxes: [{text, box: [x0,y0,x1,y1], container: [x0,y0,x1,y1]}]}]}; `analyse` is pure, so tests feed it boxes.
Not covered: text drawn into an image (chart pictures), which frame_fill and the pictures review read."""
import hashlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

JS = """(tags) => {
  const out = [], W = innerWidth, H = innerHeight, sel = '.card,.panel,.src,.note,.stamp,[data-fit]';
  const box = r => [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode, txt = n.textContent.replace(/\\s+/g, ' ').trim(); if (!txt) continue;
    const el = n.parentElement; if (!el || !tags.includes(el.tagName.toLowerCase())) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.05) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); const r = rg.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
    if (el.closest('[data-nofit]')) continue;   // the brand lockup (its two stacked lines are drawn flush; the font boxes of Anton spill into each other)
    const c = el.closest(sel); out.push({text: txt.slice(0, 80), slide: !!el.closest('[data-slide]'), box: box(r), container: c ? box(c.getBoundingClientRect()) : [0, 0, W, H]});
  }
  return out; }"""


def inside(b, c, tol): return b[0] >= c[0] - tol and b[1] >= c[1] - tol and b[2] <= c[2] + tol and b[3] <= c[3] + tol


def inter(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def analyse(steps, t=None, page=(1920, 1080)):
    t = (t or ip.targets())['textfit']; fails = []
    for s in steps:
        where = f'paragraph {s.get("p")}, step {s.get("j")}'; bx = s.get('boxes', [])
        bx = [b for b in bx if inter(b['box'], [0, 0, *page]) > 0]       # a text wholly off the page is out of sight (a band sliding in or out), not a layout fault
        for b in bx:
            if not inside(b['box'], [0, 0, *page], t['tolerance_px']) and not b.get('slide'): fails.append(f'TEXTFIT: {where}: "{b["text"]}" runs off the page (its box is {b["box"]})')
            elif not inside(b['box'], b['container'], t['tolerance_px']) and not b.get('slide'): fails.append(f'TEXTFIT: {where}: "{b["text"]}" is not inside its container {b["container"]} (its box is {b["box"]})')
        for i in range(len(bx)):
            for k in range(i + 1, len(bx)):
                if inter(bx[i]['box'], bx[k]['box']) > t['min_overlap_px2']: fails.append(f'TEXTFIT: {where}: "{bx[i]["text"]}" overlaps "{bx[k]["text"]}"')
    seen = set(); out = [f for f in fails if not (f in seen or seen.add(f))]
    return out, [], f'TEXTFIT: {len(steps)} step(s) measured, {sum(len(s.get("boxes", [])) for s in steps)} text boxes'


def measure(video, page, out):
    """Browser pass: writes OUT (json). Times: the plan's step spans (page time = the body timeline)."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine')); import heavylock, pagefonts; heavylock.acquire('text_fit')      # Q12
    from playwright.sync_api import sync_playwright
    T = ip.targets()['textfit']; pl = ip.plan(video); steps = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(pathlib.Path(page).resolve().as_uri())
        pagefonts.load(pg, page); pg.wait_for_timeout(800); pg.evaluate('Promise.all(window._pre||[])')
        off = pl.get('page_t0', 0.0)      # a scene-file plan is on the video clock; its body page starts after the hook (whose own page is not measured here)
        for s in pl['steps']:
            if s.get('t0') is None or s['t0'] < off - 0.01: continue
            for fr in T['step_sample_points']:
                tm = round(s['t0'] + s['dur'] * fr, 2); pg.evaluate(f'render({round(tm - off, 2)})')
                steps.append({'p': s['p'], 'j': s['j'], 't': tm, 'boxes': pg.evaluate(JS, T['text_tags'])})
        b.close()
    pathlib.Path(out).write_text(json.dumps({'video': pathlib.Path(video).name, 'page_sha': hashlib.sha256(pathlib.Path(page).read_bytes()).hexdigest()[:16], 'steps': steps}))
    return steps


def measure_hook(video, page, out, every=0.75):
    """The hook page (the body measure above starts after the hook): render(t) every `every` seconds of page time, up to its TOTAL or the hook's voiced length."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine')); import heavylock, pagefonts; heavylock.acquire('text_fit')      # Q12
    from playwright.sync_api import sync_playwright
    tags = ip.targets()['textfit']['text_tags']; steps = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(pathlib.Path(page).resolve().as_uri())
        pagefonts.load(pg, page); pg.wait_for_timeout(800); pg.evaluate('Promise.all(window._pre||[])')
        total = pg.evaluate('typeof TOTAL === "number" ? TOTAL : 0') or sum(json.loads((pathlib.Path(video) / 'voice/hook_durs.json').read_text())['durs'])
        j = 0
        while 0.2 + j * every < total:
            tm = round(0.2 + j * every, 2); pg.evaluate(f'render({tm})'); steps.append({'p': 'hook', 'j': j, 't': tm, 'boxes': pg.evaluate(JS, tags)}); j += 1
        b.close()
    pathlib.Path(out).write_text(json.dumps({'video': pathlib.Path(video).name, 'page_sha': hashlib.sha256(pathlib.Path(page).read_bytes()).hexdigest()[:16], 'steps': steps}))
    return steps


def newest_measure(video, work_dir=None):
    wd = pathlib.Path(work_dir) if work_dir else ip.ROOT / 'WORK'; name = pathlib.Path(video).resolve().name
    import packs
    def read(f):
        try: return json.loads(f.read_text())
        except ValueError: return {}
    f = packs.newest(wd, 'textfit.json', video, lambda f: read(f).get('video') == name)
    return (f, read(f)) if f else (None, None)


def run(video, work_dir=None):
    f, d = newest_measure(video, work_dir)
    if not d: return ['TEXTFIT: this video\'s text was never measured (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round> measures it; or text_fit.py measure)'], [], 'TEXTFIT: no measurement'
    fails, warns, info = analyse(d['steps'])
    return fails, warns, f'{info} ({f.parent.name})'


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'measure':
        if '--paras' in a: r = a[a.index('--paras') + 1].split('-'); ip.PARA_RANGE = (int(r[0]), int(r[-1])); a = [x for x in a if x not in ('--paras', '%s-%s' % (r[0], r[-1]))]
        if len(a) != 4: sys.exit(__doc__)
        s = measure(a[1], a[2], a[3]); f, w, i = analyse(s); print('\n'.join(f'FAIL {x}' for x in f) or i); sys.exit(1 if f else 0)
    if a and a[0] == 'hook':
        if len(a) != 4: sys.exit(__doc__)
        s = measure_hook(a[1], a[2], a[3]); f, w, i = analyse(s)
        if not any(x['boxes'] for x in s): f = ['TEXTFIT: the hook page gave no text box at all: nothing was measured']
        print('\n'.join(f'FAIL {x}' for x in f) or i); sys.exit(1 if f else 0)
    sys.exit(ip.run_cli('text_fit', run))

# Holds PILOT_LESSONS PL153 (channel/PILOT_LESSONS.md row 153; rule R18, 20 Dec 2026): this file is that lesson's check.
