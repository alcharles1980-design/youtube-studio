#!/usr/bin/env python3
"""LEGIBILITY: on-screen words are big enough on a phone and stay long enough to read (MASTER_PLAN phase 3; audit B3).

  python3 pipeline/qa/legibility.py content/<folder> --page WORK/page.html [--out DIR] [--quiet]     measure, write DIR/legibility.json + DIR/legibility.md, then judge
                                               (DIR defaults to WORK/pictures_legibility_<folder>/, where this check and contract_check read it; a DIR elsewhere is not read)
  python3 pipeline/qa/legibility.py content/<folder> --plan       READING TIME BEFORE ANYTHING IS DRAWN (PILOT_LESSONS 236): the words of every picture of visuals/SCENES.yaml, opening and body,
                                               against the seconds it stays up (the voice when there is one, else the plan's estimate). Run it before the first fact review of the screens:
                                               thinning a screen later changes its words and costs another fact round. WARN only. join_scenes.py prints the same lines.
  python3 pipeline/qa/legibility.py content/<folder>                                               judge the newest pictures pack's legibility.json

What is measured, from the built body page and the video's drawing code (the hook page is not read):
  - text the page itself draws (cards, stamps, tags, panels, SVG): a browser renders every beat of the plan and reads each visible text and its font size;
  - text inside the drawn pictures (visuals/charts.py and panels.py, ch_ / cv_ pictures): the drawing functions are run with PIL's text call recorded.
    Words under a full-frame picture are dropped (they cannot be seen).
Sizes are font sizes in pixels on a 720p frame (1080p x 2/3). A phone held upright shows that frame about half as large again smaller.
  SIZE  any text under min_px_720 (source lines: source_px_720); a screen whose biggest text is under headline_px_720.
  TIME  words that appear together must stay max(min_s, seconds_per_word x words). A word seen in the last reread_s is not new. Source lines are not counted.
Numbers: pipeline/qa/picture_targets.json (proposals from the audit; calibrate on Albert's phone). WARN only, for every video, until they are calibrated and page_tmpl.html's sizes meet them.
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


DATA = ('.py', '.json', '.yaml', '.yml', '.txt', '.csv')              # the files pictures_pack.make_copy takes from visuals/
NOT_DRAWN = ('picture_checks_ok.yaml', 'media_manifest.json', 'jobs.yaml')      # reviewed exceptions, the upload list, the spend record: no word on screen comes from them


def source_sha(video):
    """what the words on screen and their timing come from: the script, the drawing code and data in visuals/, and voice/*.json. A measurement of other
    contents does not count. JSON is hashed by value, so re-indenting a file changes nothing."""
    v = pathlib.Path(video); h = hashlib.sha256()
    files = [v / 'script.md', *sorted(f for f in (v / 'visuals').glob('*') if f.suffix.lower() in DATA and f.name not in NOT_DRAWN), *sorted((v / 'voice').glob('*.json'))]
    for f in files:
        if not f.is_file(): continue
        b = f.read_bytes()
        if f.suffix == '.json':
            try: b = json.dumps(json.loads(b), sort_keys=True).encode()
            except ValueError: pass
        h.update(f'{f.parent.name}/{f.name}\0{len(b)}\0'.encode() + b)
    return h.hexdigest()[:16]


def measure(video, page, out, source=None):
    """browser + drawing code -> OUT/legibility.json. source: the folder whose files the measurement stands for (default: video)."""
    try: from playwright.sync_api import sync_playwright
    except ImportError as e: raise RuntimeError(f'measuring the built page needs playwright: bash scripts/setup_render_env.sh ({e})')
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine')); import heavylock, pagefonts; heavylock.acquire('legibility')      # Q12; re-entrant inside pictures_pack (review 9, R9-1)
    beats, paras = page_data(page); screens = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(pathlib.Path(page).resolve().as_uri())
        pagefonts.load(pg, page)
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
    d = {'video': pc.name_of(video), 'source_sha': source_sha(source or video), 'page_sha': hashlib.sha256(pathlib.Path(page).read_bytes()).hexdigest()[:16], 'unread_pictures': unread, 'screens': screens}
    (out / 'legibility.json').write_text(json.dumps(d))
    return d


# an attribution line: it says where a fact comes from (filing forms, report numbers such as NASA SP-2014-617 or GAO-21-330, "our arithmetic")
SOURCE = re.compile(r'(?i)^source\b|\b(424B\d|10-[QK]|8-K|6-K|20-F|S-1|NASA (?:SP|CR|TM|TP|RP)-[\d-]*\d|(?:SP|CR|TM|TP|RP)-\d{4}-\d+|GAO-\d{2}-\d+|our arithmetic|our sums?|our reading)\b')


def is_source(x): return bool(x.get('src') or SOURCE.search(x['t']))


def norm(s):
    """a text as the reading-time rule counts it; "$1,767M" is one word."""
    return ' '.join(re.sub(r'[^\w$%.]+', ' ', re.sub(r'(?<=\d),(?=\d{3})', '', s.lower())).split())


def headline_key(screen):
    """the exception key of a screen with no headline: its biggest text that is not a source line."""
    x = max((x for x in screen['texts'] if re.search(r'[A-Za-z0-9]', x['t']) and not is_source(x)), key=lambda x: x['px'])
    return f'no headline: {x["t"][:80]}'


def analyse(screens, T=None):
    """pure. -> {'small': {text: px720}, 'no_headline': [screen], 'rushed': [{t, words, seconds, need, wps, texts}], 'screens': n}"""
    T = T or pc.targets()['legibility']; small, no_head, rushed = {}, [], []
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
    import packs
    def read(f):
        try: return json.loads(f.read_text())
        except ValueError: return {}
    f = packs.newest(wd, 'legibility.json', video, lambda f: read(f).get('video') == pc.name_of(video))
    return (f, read(f)) if f else (None, None)


def judge(video, d):
    """-> ([(WARN|PASS, message)], the analysis with every reviewed exception taken out). Every finding has a key that picture_checks_ok.yaml can accept."""
    sev = pc.bad(video, 'legibility'); ok = pc.exceptions(video, 'legibility'); r = analyse(d['screens']); res = []
    okn = {norm(k) for k in ok}
    r['small'] = {k: v for k, v in r['small'].items() if k not in ok}
    r['no_headline'] = [s for s in r['no_headline'] if headline_key(s) not in ok]
    r['rushed'] = [x for x in r['rushed'] if not all(t in okn for t in x['texts'])]
    r['unread'] = [n for n in d.get('unread_pictures') or [] if n not in ok]
    if r['small']:
        e = sorted(r['small'].items(), key=lambda kv: kv[1])
        res.append((sev, f'LEGIBILITY SIZE: {len(e)} texts are too small for a phone (smallest {e[0][1]:.0f} px at 720p): ' + ', '.join(f'"{k[:40]}" {v:.0f} px' for k, v in e[:4])))
    if r['no_headline']:
        res.append((sev, f'LEGIBILITY SIZE: {len(r["no_headline"])} screens have no text of {pc.targets()["legibility"]["headline_px_720"]} px or more (first at {mmss(r["no_headline"][0]["t"])} body time, "{headline_key(r["no_headline"][0])[:60]}")'))
    if r['rushed']:
        w = max(r['rushed'], key=lambda x: x['need'] - x['seconds'])
        res.append((sev, f'LEGIBILITY TIME: {len(r["rushed"])} screens put up words faster than they can be read; worst at {mmss(w["t"])} body time: {w["words"]} new words for {w["seconds"]} s (needs {w["need"]} s, {w["wps"]} words a second)'))
    if r['unread']:
        res.append((sev, f'LEGIBILITY: words in {len(r["unread"])} drawn pictures could not be measured (e.g. {", ".join(r["unread"][:3])})'))
    if not d['screens']: res.append((sev, 'LEGIBILITY: the measurement holds no screens'))
    return res or [('PASS', f'LEGIBILITY: {r["screens"]} screens, no finding left unreviewed')], r


def write_report(video, d, out):
    res, r = judge(video, d)
    lines = [f'# Phone legibility and reading time, {pc.name_of(video)}', ''] + [f'- {s} {m}' for s, m in res]
    lines += ['', '## Too small (px at 720p)', '', '| px | text |', '|---|---|'] + [f'| {v:.1f} | {k.replace("|", "/")} |' for k, v in sorted(r['small'].items(), key=lambda kv: kv[1])]
    lines += ['', '## Too fast (body time)', '', '| at | new words | on screen s | needs s | words/s | text |', '|---|---|---|---|---|---|']
    lines += [f'| {mmss(x["t"])} | {x["words"]} | {x["seconds"]} | {x["need"]} | {x["wps"]} | {" / ".join(x["texts"])[:160].replace("|", "/")} |' for x in r['rushed']]
    lines += ['', '## No headline (body time, exception key)', '', '| at | key |', '|---|---|'] + [f'| {mmss(s["t"])} | {headline_key(s).replace("|", "/")} |' for s in r['no_headline']]
    lines += ['', '## Drawn pictures not measured', ''] + [f'- {n}' for n in r['unread']]
    (pathlib.Path(out) / 'legibility.md').write_text('\n'.join(lines) + '\n')


def check(video, work_dir=None):
    video = pathlib.Path(video)
    if not (video / 'visuals/spec.py').exists(): return []
    _, d = newest(video, work_dir)
    n = pc.name_of(video); sev = pc.bad(video, 'legibility')
    cmd = f'python3 pipeline/qa/pictures_pack.py content/{n} WORK/pictures_<round>, or python3 pipeline/qa/legibility.py content/{n} --page WORK/<render folder>/page.html'
    if not d: return [(sev, f'LEGIBILITY: text size and reading time never measured ({cmd})')]
    if d.get('source_sha') != source_sha(video): return [(sev, f'LEGIBILITY: the script, voice timings or visuals files differ from those measured (or the pack used estimated timings): measure again ({cmd})')]
    return judge(video, d)[0]


COLOURS = {'red', 'lime', 'cyan', 'gold', 'white', 'amber', 'green', 'blue', 'grey', 'gray', 'yellow', 'orange'}      # a panel row's colour is not a word


def plan_rushed(video):
    """-> ([rushed], [rushed only when the scene's headline is counted too], number of pictures, real times?) of a scene plan, by the same sum and the same numbers as the built page (analyse)."""
    import scene_plan
    starts, end, _ = scene_plan.times(video); takeaway = scene_plan._takeaway(video); pics = scene_plan.pictures(video)
    T = {**pc.targets()['legibility'], 'min_s': 0}      # only the words against the seconds: a short picture is another check's finding (14 false alarms on Marvell's thinned plan with it)
    real = bool(starts) and starts[0] is not None; clock = 0.0; bare, full = [], []
    for n, (sc, i, pic, extra) in enumerate(pics):
        if real: t = starts[n]; dur = (starts[n + 1] if n + 1 < len(pics) else end) - t
        else: t = clock; dur = float(pic.get('seconds') or 0); clock += dur
        head = str(sc.get('headline') or ''); texts = scene_plan.shown_text(pic, extra)
        if takeaway and pic.get('graphic') and pic.get('layout') not in (None, 'photo') and not takeaway(head, pic): texts = texts[1:]      # the builder leaves this line out
        row = [{'t': x, 'px': 99, 'src': False} for x in texts if x.lower() not in COLOURS]
        one = {'p': sc.get('paragraph'), 't': t + dur, 'dur': dur, 'where': f'{sc.get("scene")}.{i}'}
        bare.append({**one, 'texts': row}); full.append({**one, 'texts': row + [{'t': head, 'px': 99, 'src': False}] * bool(head)})
    def named(screens): return [{**r, 'where': s['where']} for r in analyse(screens, T)['rushed'] for s in screens if round(s['t'] - s['dur'], 1) == r['t']]
    a = named(bare); seen = {r['where'] for r in a}
    return a, [r for r in named(full) if r['where'] not in seen], len(pics), real


def reworded(video, near=4):
    """-> [(where, text, where, text)]: one fact said in different words on two screens close together ("A promise to spend", then "PROMISED TO SPEND"): the viewer reads it twice and
    looks for the difference (PILOT_LESSONS 234). Two short lines (6 words or fewer) whose words of four letters or more are the same or sit inside each other."""
    import scene_plan
    lines = []; out = []
    for n, (sc, i, pic, extra) in enumerate(scene_plan.pictures(video)):
        for x in dict.fromkeys(scene_plan.shown_text(pic, extra) + [str(sc.get('headline') or '')] * (i == 0)):
            stems = {w[:5] for w in re.findall(r'[a-z]{4,}', x.lower())} - {'from', 'with', 'that', 'this', 'then'}
            if len(stems) >= 2 and len(x.split()) <= 6 and not re.search(r'\d', x): lines.append((n, f'{sc.get("scene")}.{i}', x, stems))
    for k, (n, w, x, s) in enumerate(lines):
        for m, w2, y, s2 in lines[k + 1:]:
            a, b = re.sub(r'\W+', ' ', x.lower()).strip(), re.sub(r'\W+', ' ', y.lower()).strip()      # one line held inside the other word for word is a label, not a rewording
            if 0 < m - n <= near and a not in b and b not in a and (s <= s2 or s2 <= s): out.append((w, x, w2, y))
    return out


def plan_lines(video):
    """-> ['WARN ...' or 'PASS ...'] for join_scenes.py, the --plan command and the art-director."""
    a, h, n, real = plan_rushed(video); rate = pc.targets()['legibility']['seconds_per_word']; what = 'the voice' if real else 'estimated times'
    out = [f'WARN READING TIME {r["where"]}: {r["words"]} words up for {r["seconds"]:.1f} s need {r["need"]:.1f} s: fewer words, or hold it longer ("{" / ".join(r["texts"])[:90]}")' for r in a]
    if h: out.append(f'WARN READING TIME: {len(h)} more are short only when the headline is counted as well: ' + ', '.join(r['where'] for r in h[:12]) + (' ...' if len(h) > 12 else ''))
    out += [f'WARN SAME FACT, OTHER WORDS: {w} "{x}" and {w2} "{y}": say it once, or in the same words' for w, x, w2, y in reworded(video)]
    return out + [f'{"WARN" if a else "PASS"} READING TIME: {len(a)} of {n} pictures hold more words than can be read at {rate} s a word ({what})']


def main(argv):
    if '--plan' in argv:
        import scene_plan
        v = pathlib.Path(next((x for x in argv if not x.startswith('--')), ''))
        if not scene_plan.has(v): print(f'READING TIME: NOT MEASURED: {v} has no visuals/SCENES.yaml; a plan in spec.py or hook_page.py is measured only on its built page'); return 2
        print('\n'.join(plan_lines(v))); return 0
    page = None
    if '--page' in argv: i = argv.index('--page'); page = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    if not page: return pc.cli(None, check, argv)
    measured = {}
    def run(video, out):
        out = out or pc.ROOT / 'WORK' / f'pictures_legibility_{pc.name_of(video)}'      # inside newest()'s pattern
        measured['d'] = measure(video, page, out); write_report(video, measured['d'], out)
    return pc.cli(run, lambda v: judge(v, measured['d'])[0], argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
