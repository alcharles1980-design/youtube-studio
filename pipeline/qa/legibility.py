#!/usr/bin/env python3
"""LEGIBILITY: on-screen words are big enough on a phone and stay long enough to read (MASTER_PLAN phase 3; audit B3).

  python3 pipeline/qa/legibility.py content/<folder> --page WORK/page.html [--out DIR] [--quiet]     measure, write DIR/legibility.json + DIR/legibility.md, then judge
  python3 pipeline/qa/legibility.py content/<folder>                                               judge the newest pictures pack's legibility.json

What is measured, from the built body page and the video's drawing code (the hook page is not read):
  - text the page itself draws (cards, stamps, tags, panels, SVG): a browser renders every beat of the plan and reads each visible text and its font size;
  - text inside the drawn pictures (visuals/charts.py and panels.py, ch_ / cv_ pictures): the drawing functions are run with PIL's text call recorded.
    Words under a full-frame picture are dropped (they cannot be seen).
Sizes are font sizes in pixels on a 720p frame (1080p x 2/3). A phone held upright shows that frame about half as large again smaller.
  SIZE  any text under min_px_720 (source lines: source_px_720); a screen whose biggest text is under headline_px_720.
  TIME  words that appear together must stay max(min_s, seconds_per_word x words). A word seen in the last reread_s is not new. Source lines are not counted.
Numbers: pipeline/qa/picture_targets.json (proposals from the audit; calibrate on Albert's phone). FAIL for videos dated 2026-12-23 or later, else WARN.
Not measured: lettering in AI pictures (ocr_check.py), and animations inside a beat (each beat is read just before the next)."""
import hashlib, json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pic_common as pc

SCALE = 2 / 3
BAND_S = 2.5      # page_tmpl.html chapterBand starts to slide out here (gone at 3.0)
JS = """() => {
  const W = innerWidth, H = innerHeight, seen = el => { let o = 1; for (let e = el; e && e !== document.body; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  const covers = [...document.querySelectorAll('img')].filter(i => { const r = i.getBoundingClientRect(); return r.width >= .9 * W && r.height >= .9 * H && seen(i) > .5; });
  const top = covers.length ? covers[covers.length - 1] : null, texts = [];
  const pics = [...document.querySelectorAll('img')].filter(i => seen(i) > .5 && (!top || i === top || (top.compareDocumentPosition(i) & 4))).map(i => (i.getAttribute('src') || '').split('/').pop().replace(/\\.[a-z]+$/i, ''));
  const w = document.createTreeWalker(document.getElementById('s') || document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode, t = n.textContent.replace(/\\s+/g, ' ').trim(), el = n.parentElement; if (!t || !el || /^(script|style)$/i.test(el.tagName)) continue;
    if (top && !(top.compareDocumentPosition(n) & 4)) continue;          // under a full-frame picture
    if (el.closest('[data-nofit]') || seen(el) < .5) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); const r = rg.getBoundingClientRect();
    if (r.width < 1 || r.height < 1 || r.right <= 0 || r.bottom <= 0 || r.left >= W || r.top >= H) continue;
    texts.push({t: t, px: parseFloat(getComputedStyle(el).fontSize), src: !!el.closest('.src')});
  }
  return {texts: texts, pics: pics};
}"""
# runs inside <video>/visuals: every chart and panel stage is drawn once with PIL's text call recorded; nothing is saved
RECORD = r"""
import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '.')
import scenes
scenes.backdrop = lambda *a, **k: Image.new('RGB', (1920, 1080))
import charts
real, calls = ImageDraw.ImageDraw.text, []
def text(self, xy, s, fill=None, font=None, *a, **k):
    calls.append([xy[0], xy[1], str(s), float(getattr(font, 'size', 0) or 0), self.textlength(str(s), font=font)])
    return real(self, xy, s, fill, font, *a, **k)
ImageDraw.ImageDraw.text = text
out = {}
for name in sys.argv[1:]:
    if name not in charts.CH: continue
    fn, stages = charts.CH[name]; charts.CUR[0] = name
    for stage in range(stages):
        calls.clear(); scenes.STAGE[0] = stage; scenes.VAR[0] = 0; fn(stage)
        out[f'{name}_{stage}'] = {'stages': stages, 'calls': list(calls)}
print('\n@@RECORD ' + json.dumps(out))
"""


def join_letters(calls):
    """letter-spaced titles are drawn one character a call: join them. -> [(text, px)]"""
    out = []; run = None
    for x, y, s, size, width in calls:
        if len(s) == 1 and run and run['single'] and run['y'] == y and run['px'] == size and 0 <= x - run['end'] <= max(16, size * .5):
            run['t'] += s; run['end'] = x + width; continue
        if run: out.append((run['t'], run['px']))
        run = {'t': s, 'px': size, 'y': y, 'end': x + width, 'single': len(s) == 1}
    if run: out.append((run['t'], run['px']))
    return [(' '.join(t.split()), px) for t, px in out if t.strip() and px]


def picture_texts(video, names):
    """-> ({picture name ch_x_0 / cv_x_0: [(text, px)]}, [names of drawn pictures whose words could not be read])"""
    video = pathlib.Path(video); want = {}
    for n in names:
        m = re.match(r'(?:ch|cv)_(.+)_(\d+)$', n)
        if m: want[n] = (m.group(1), int(m.group(2)))
    if not want: return {}, []
    if not (video / 'visuals/charts.py').exists(): return {}, sorted(want)
    r = subprocess.run([sys.executable, '-c', RECORD, *sorted({c for c, _ in want.values()})], cwd=video / 'visuals', capture_output=True, text=True, timeout=600)
    line = next((l for l in r.stdout.splitlines() if l.startswith('@@RECORD ')), None)
    if r.returncode or line is None: raise RuntimeError(f'the chart pictures could not be drawn: {r.stderr.strip()[-300:]}')
    rec = json.loads(line[9:]); out, unread = {}, []
    for n, (chart, stage) in want.items():
        k = rec.get(f'{chart}_0', {}).get('stages')
        row = rec.get(f'{chart}_{stage % k}') if k else None      # stage + k: the same picture on a second scene
        if row: out[n] = join_letters(row['calls'])
        else: unread.append(n)
    return out, sorted(unread)


def page_data(page):
    s = pathlib.Path(page).read_text()
    dec = json.JSONDecoder()
    def const(name):
        m = re.search(rf'\b{name}=(?=[\[{{])', s)
        if not m: raise RuntimeError(f'{page}: no {name} in the built page')
        return dec.raw_decode(s, m.end())[0]
    return const('BEATS'), const('PARAS')


def sample_times(beats, paras):
    """-> [(paragraph, time to look, seconds this screen lasts)]: just before each next beat, so every element has arrived."""
    out = []
    for i, p in enumerate(paras):
        end = paras[i + 1]['t0'] if i + 1 < len(paras) else p['t1']
        cuts = {round(p['t0'], 3)} | {round(b['t0'], 3) for b in beats if b['para'] == i and p['t0'] <= b['t0'] < end}
        if p.get('chapter') and p['t0'] + BAND_S < end: cuts.add(round(p['t0'] + BAND_S, 3))      # the chapter band leaves by itself, without a beat
        cuts = sorted(cuts)
        for k, a in enumerate(cuts):
            b = cuts[k + 1] if k + 1 < len(cuts) else end
            if b - a > .05: out.append((i, round(max(b - .02, a), 3), round(b - a, 3)))
    return out


def source_sha(video):
    """what the words on screen come from: the script and the drawing code. A measurement of other contents does not count."""
    v = pathlib.Path(video); h = hashlib.sha256()
    for f in [v / 'script.md', *sorted((v / 'visuals').glob('*.py'))]:
        if f.is_file(): h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def measure(video, page, out):
    """browser + drawing code -> OUT/legibility.json and legibility.md."""
    try: from playwright.sync_api import sync_playwright
    except ImportError as e: raise RuntimeError(f'measuring the built page needs playwright: bash scripts/setup_render_env.sh ({e})')
    beats, paras = page_data(page); screens = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(pathlib.Path(page).resolve().as_uri())
        pg.evaluate('document.fonts.ready')
        for para, t, dur in sample_times(beats, paras):
            pg.evaluate(f'render({t})')
            pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => 0)))')      # a picture not yet decoded has no size, so runs differed
            screens.append({'p': para, 't': t, 'dur': dur, **pg.evaluate(JS)})
        b.close()
    words, unread = picture_texts(video, {n for s in screens for n in s['pics']})
    for s in screens:
        for n in s['pics']:
            s['texts'] += [{'t': t, 'px': px, 'src': False, 'pic': n} for t, px in words.get(n, [])]
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    d = {'video': pc.name_of(video), 'source_sha': source_sha(video), 'page_sha': hashlib.sha256(pathlib.Path(page).read_bytes()).hexdigest()[:16], 'unread_pictures': unread, 'screens': screens}
    (out / 'legibility.json').write_text(json.dumps(d))
    return d


SOURCE = re.compile(r'(?i)^source\b|\b(424B4|10-[QK]|8-K|S-1|NASA SP-\d|our arithmetic|our sums?|our reading)\b')


def is_source(x): return bool(x.get('src') or SOURCE.search(x['t']))


def analyse(screens, T=None):
    """pure. -> {'small': {text: px720}, 'no_headline': [screen], 'rushed': [{t, words, seconds, need, wps, texts}], 'screens': n}"""
    T = T or pc.targets()['legibility']; small, no_head, rushed = {}, [], []
    norm = lambda s: ' '.join(re.sub(r'[^\w$%.]+', ' ', re.sub(r'(?<=\d),(?=\d{3})', '', s.lower())).split())      # "$1,767M" is one word
    for s in screens:
        meaning = []
        for x in s['texts']:
            if not re.search(r'[A-Za-z0-9]', x['t']): continue
            px = x['px'] * SCALE; src = is_source(x)
            if px < (T['source_px_720'] if src else T['min_px_720']) - 1e-6:
                k = x['t'][:80]; small[k] = min(px, small.get(k, px))
            if not src: meaning.append(px)
        if meaning and max(meaning) < T['headline_px_720'] - 1e-6: no_head.append(s)
    keys = [{norm(x['t']) for x in s['texts'] if not is_source(x)} - {''} for s in screens]
    start = [s['t'] - s['dur'] for s in screens]
    last = {}      # text -> when it was last on screen
    for n, s in enumerate(screens):
        new = [k for k in keys[n] if start[n] - last.get(k, -1e9) > T['reread_s'] and not (n and k in keys[n - 1])]
        for k in keys[n]: last[k] = start[n] + s['dur']
        # a line that only grows ("$9" -> "$9.6 BILLION") or a part of a line already shown is not new
        before = ' | '.join(keys[n - 1]) if n else ''
        new = [k for k in new if k not in before]
        words = sum(len(k.split()) for k in new)
        if not words: continue
        seconds = []
        for k in new:
            got = 0; gone = 0
            for m in range(n, len(screens)):
                if k in keys[m]: got += screens[m]['dur']; gone = 0
                else:
                    gone += screens[m]['dur']
                    if gone > T['gap_s']: break
            seconds.append(got)
        have = min(seconds); need = max(T['min_s'], words * T['seconds_per_word'])
        if have < need - .05: rushed.append({'t': round(start[n], 1), 'words': words, 'seconds': round(have, 2), 'need': round(need, 2), 'wps': round(words / have, 1), 'texts': sorted(new)})
    return {'small': small, 'no_headline': no_head, 'rushed': rushed, 'screens': len(screens)}


def mmss(t): return f'{int(t // 60)}:{int(t % 60):02d}'


def newest(video, work_dir=None):
    wd = pathlib.Path(work_dir) if work_dir else pc.ROOT / 'WORK'
    for f in sorted(wd.glob('pictures_*/legibility.json'), key=lambda f: f.stat().st_mtime, reverse=True):
        try: d = json.loads(f.read_text())
        except ValueError: continue
        if d.get('video') == pc.name_of(video): return f, d
    return None, None


def judge(video, d):
    sev = pc.bad(video); ok = pc.exceptions(video, 'legibility'); r = analyse(d['screens']); res = []
    small = {k: v for k, v in r['small'].items() if k not in ok}
    if small:
        e = sorted(small.items(), key=lambda kv: kv[1])
        res.append((sev, f'LEGIBILITY SIZE: {len(small)} texts are too small for a phone (smallest {e[0][1]:.0f} px at 720p): ' + ', '.join(f'"{k[:40]}" {v:.0f} px' for k, v in e[:4])))
    if r['no_headline']:
        res.append((sev, f'LEGIBILITY SIZE: {len(r["no_headline"])} screens have no text of {pc.targets()["legibility"]["headline_px_720"]} px or more (first at {mmss(r["no_headline"][0]["t"])} body time)'))
    rushed = [x for x in r['rushed'] if not all(t in {k.lower() for k in ok} for t in x['texts'])]
    if rushed:
        w = max(rushed, key=lambda x: x['need'] - x['seconds'])
        res.append((sev, f'LEGIBILITY TIME: {len(rushed)} screens put up words faster than they can be read; worst at {mmss(w["t"])} body time: {w["words"]} new words for {w["seconds"]} s (needs {w["need"]} s, {w["wps"]} words a second)'))
    if d.get('unread_pictures'):
        res.append((sev, f'LEGIBILITY: words in {len(d["unread_pictures"])} drawn pictures could not be measured (e.g. {", ".join(d["unread_pictures"][:3])})'))
    if not d['screens']: res.append((sev, 'LEGIBILITY: the measurement holds no screens'))
    return res or [('PASS', f'LEGIBILITY: {r["screens"]} screens, every text large enough and up long enough to read')], r


def write_report(video, d, out):
    res, r = judge(video, d)
    lines = [f'# Phone legibility and reading time, {pc.name_of(video)}', ''] + [f'- {s} {m}' for s, m in res]
    lines += ['', '## Too small (px at 720p)', '', '| px | text |', '|---|---|'] + [f'| {v:.1f} | {k.replace("|", "/")} |' for k, v in sorted(r['small'].items(), key=lambda kv: kv[1])]
    lines += ['', '## Too fast (body time)', '', '| at | new words | on screen s | needs s | words/s | text |', '|---|---|---|---|---|---|']
    lines += [f'| {mmss(x["t"])} | {x["words"]} | {x["seconds"]} | {x["need"]} | {x["wps"]} | {" / ".join(x["texts"])[:160].replace("|", "/")} |' for x in r['rushed']]
    (pathlib.Path(out) / 'legibility.md').write_text('\n'.join(lines) + '\n')


def check(video, work_dir=None):
    video = pathlib.Path(video)
    if not (video / 'visuals/spec.py').exists(): return []
    _, d = newest(video, work_dir)
    if not d: return [(pc.bad(video), f'LEGIBILITY: text size and reading time never measured (python3 pipeline/qa/pictures_pack.py content/{pc.name_of(video)} WORK/pictures_<round>, or legibility.py --page)')]
    if d.get('source_sha') != source_sha(video): return [(pc.bad(video), 'LEGIBILITY: the script or drawing code changed since the text was measured: run the pictures pack again')]
    return judge(video, d)[0]


def main(argv):
    page = None
    if '--page' in argv: i = argv.index('--page'); page = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    if not page: return pc.cli(None, check, argv)
    measured = {}
    def run(video, out):
        out = out or pathlib.Path(page).resolve().parent / 'legibility'
        measured['d'] = measure(video, page, out); write_report(video, measured['d'], out)
    return pc.cli(run, lambda v: judge(v, measured['d'])[0], argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
