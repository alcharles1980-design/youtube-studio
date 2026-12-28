"""SpaceX v5 scene builder: visuals/SCENES.yaml + v5/graphics.yaml + voice/narration_words.json -> WORK/page.html (page2.html).
usage: python build_scenes.py VIDEO_DIR WORK_DIR [--body | --hook | --all]
Every headline, text and source line is read from SCENES.yaml; nothing is typed here. --body (default, what the engine asks
for) = paragraph 4 to the end, clock 0 = the end of the hook; --hook = paragraphs 0-3; --all = one page on the video clock."""
import json, pathlib, re, sys, wave

HERE = pathlib.Path(__file__).resolve().parent
import site; sys.path += [site.getusersitepackages(), f'{sys.base_prefix}/lib/python{sys.version_info[0]}.{sys.version_info[1]}/site-packages']      # PyYAML and fontTools sit outside the pinned render venv
import yaml
video, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); work.mkdir(parents=True, exist_ok=True)
mode = (sys.argv[3:] or ['--body'])[0].lstrip('-')
REPO = video.parents[1]; sys.path.insert(0, str(REPO / 'pipeline/render/engine'))

sys.path.insert(0, str(REPO / 'pipeline/qa')); import scene_check
if scene_check.main(['plan', str(video / 'visuals/SCENES.yaml'), '--video', str(video)]): sys.exit('V5 BUILD FAIL: scene_check.py plan failed on visuals/SCENES.yaml (lines above)')
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
lines = json.load(open(video / 'voice/lines.json'))
W = json.load(open(video / 'voice/narration_words.json')); W = W['words'] if isinstance(W, dict) else W
SCENES = yaml.safe_load(open(video / 'visuals/SCENES.yaml'))['scenes']
GRAPH = yaml.safe_load(open(HERE / 'graphics.yaml'))
with wave.open(str(video / 'voice/hook_mix.wav')) as w: HOOK_END = w.getnframes() / w.getframerate()
with wave.open(str(video / 'voice/body.wav')) as w: END = HOOK_END + w.getnframes() / w.getframerate()

# every script word -> its spoken time
import difflib
mine = [(r['p'], norm(m)) for r in lines for m in r['text'].split()]
sm = difflib.SequenceMatcher(a=[m[1] for m in mine], b=[norm(w[0]) for w in W], autojunk=False); tm = {}
for a, b, n in sm.get_matching_blocks():
    for i in range(n): tm[a + i] = (W[b + i][1], W[b + i][2])
IDX = {}
for i, (p, _) in enumerate(mine): IDX.setdefault(p, []).append(i)
WARN = []
def find(p, phrase, start=0):
    """(time, word index in the paragraph) of phrase at or after word `start`; the longest leading part that is there."""
    ix = IDX[p]; words = [norm(w) for w in phrase.split() if norm(w)]
    for n in range(len(words), 0, -1):
        for s0 in (start, 0):
            for k in range(s0, len(ix) - n + 1):
                if all(mine[ix[k + j]][1] == words[j] for j in range(n)):
                    t = next((tm[i][0] for i in ix[k:] if i in tm), None)
                    if t is not None:
                        if n < len(words) or s0 != start: WARN.append(f'p{p}: "{phrase}" matched only "{" ".join(words[:n])}"')
                        return t, k
        if n < 2: break
    return None, start
def p_start(p): return next(tm[i][0] for i in IDX[p] if i in tm)
def p_end(p): return max(tm[i][1] for i in IDX[p] if i in tm)
SEC = {r['p']: r.get('sec') for r in lines}
chapter_first = {p for p in SEC if p and SEC[p] != SEC.get(p - 1)}

# ---------- 1. every picture's start on the video clock ----------
shots = []
for si, sc in enumerate(SCENES):
    p, cur = sc['paragraph'], 0
    for pi, pic in enumerate(sc['pictures']):
        t, k = find(p, pic['from_words'], cur)
        if t is None: WARN.append(f"{sc['scene']}.{pi}: from_words not found"); t = shots[-1]['t'] + 3.0
        cur = k
        t -= 0.25
        first_of_p = pi == 0 and (si == 0 or SCENES[si - 1]['paragraph'] != p)
        if first_of_p and p in chapter_first: t = min(t, p_end(p - 1) + 0.55)   # the new chapter's scene opens in the pause
        shots.append(dict(t=t, sc=sc, si=si, pi=pi, pic=pic, p=p, k=k, scene_first=pi == 0, chapter=first_of_p and p in chapter_first))
shots[0]['t'] = 0.0
# ---------- 2. balance: no picture under 2.5 s where its neighbours can give the time ----------
MIN = 2.6
fixed = {0} | {i for i, s in enumerate(shots) if mode != 'all' and s['pi'] == 0 and s['p'] == 4}
for i in range(1, len(shots)):                                   # forward: push a late neighbour
    if i not in fixed: shots[i]['t'] = max(shots[i]['t'], shots[i - 1]['t'] + MIN)
ends = lambda i: shots[i + 1]['t'] if i + 1 < len(shots) else END
for i in range(len(shots) - 1, 0, -1):                           # backward: pull an early neighbour
    if i not in fixed: shots[i]['t'] = min(shots[i]['t'], ends(i) - MIN)
for i in fixed - {0}: shots[i]['t'] = HOOK_END
for i, s in enumerate(shots): s['end'] = ends(i)

lo, hi, T0 = {'body': (4, 61, HOOK_END), 'hook': (0, 3, 0.0), 'all': (0, 61, 0.0)}[mode]
TOTAL = (HOOK_END if mode == 'hook' else END) - T0
use = [i for i, s in enumerate(shots) if lo <= s['p'] <= hi]

# ---------- 3. elements ----------
PLACE = {'top right': dict(r=70, y=200, w=760), 'bottom right': dict(r=70, y=780, w=820), 'bottom left': dict(x=70, y=780, w=820),
         'left third': dict(x=70, y=470, w=640), 'right third': dict(r=70, y=470, w=620),
         'lower band, full width': dict(center=True, y=850, w=1600), 'top left, under the headline': dict(x=70, y=290, w=820)}
COLS = ['cyan', 'yellow', 'lime', 'orange']
def numval(s):
    m = re.search(r'-?\$?(\d+(?:\.\d+)?)', s); return float(m.group(1)) if m else None
def text_el(shot, pic):
    tx = pic['text']; words = tx['words']; typ = tx['type']; place = PLACE.get(tx['place']) or PLACE['bottom left']
    e = dict(place)
    if typ == 'small chart':
        parts = [x.strip() for x in words.split(' / ')]
        vals = []
        for part in parts:
            if ':' in part: lab, v = [x.strip() for x in part.split(':', 1)]
            else:
                m = re.search(r'\$?\d+(\.\d+)?(bn|m)?( billion| million)?', part)
                v, lab = (m.group(0), (part[:m.start()] + part[m.end():]).strip()) if m else (None, part)
            vals.append((lab, v))
        if len(vals) > 1 and all(v and numval(v) is not None for _, v in vals):
            w = 700
            x = 1920 - 70 - w if ('right' in tx['place']) else 70
            return dict(k='panel', mode='bars', x=x, y=560 if 'bottom' in tx['place'] else 280, w=w, h=420,
                        items=[[esc(l), numval(v), esc(v), COLS[n % 4]] for n, (l, v) in enumerate(vals)])
        frac = tx.get('share') or {'about half': 0.5, 'a third': 1 / 3}.get(next((k for k in ('about half', 'a third') if k in words), ''), None)
        if frac and len(vals) == 1:
            lab, v = vals[0]
            w = 720; x = 1920 - 70 - w if 'right' in tx['place'] else 70
            return dict(k='panel', mode='share', x=x, y=620 if 'bottom' in tx['place'] else 280, w=w, h=330, share=frac,
                        big=esc(lab), sub=esc(v or ''))
        typ = 'key phrase'
    n = len(words)
    size = 80 if n <= 18 else 68 if n <= 30 else 58 if n <= 46 else 50
    if typ == 'quote':
        return dict(k='qcard', t=esc(words), size=min(size, 56), **e)
    if typ in ('figure', 'date', 'sum'): size += 6
    col = {'figure': 'yellow', 'sum': 'yellow', 'date': 'orange', 'name': 'lime', 'label': 'cyan', 'key phrase': 'cyan'}.get(typ, 'cyan')
    return dict(k='tag', t=esc(words), size=size, c=col, **e)

def graphic(spec, place, has_kick):
    g = dict(spec); g.pop('on', None)
    mode_ = g['mode']
    size = {'bars': (680, 430), 'share': (740, 340), 'line': (1240, 250), 'sum': (820, 230)}[mode_]
    w, h = g.pop('w', size[0]), g.pop('h', size[1])
    top = 330 if has_kick else 290
    right, left = 1920 - 70 - w, 70
    if mode_ == 'line':
        x, y = (1920 - w) // 2, (740 if place in ('top right', 'top left, under the headline') else top + 20)
        if place == 'right third': x, y = 70, 780
        if place == 'left third': x, y = 1920 - 70 - w, 780
    else:
        x = right if place in ('bottom left', 'left third', 'top left, under the headline', 'lower band, full width') else left
        y = top
        if mode_ != 'bars' and place in ('top right',): y = 640
        if mode_ == 'bars' and place in ('top right',): y = 500
        if place == 'lower band, full width': y = 250 if not has_kick else 330
    return dict(k='panel', x=x, y=g.pop('y', y), w=w, h=h, **g)

from PIL import Image
def picfile(f): return video / f
BEATS, PARAS = [], []
missing = [s['pic']['file'] for s in (shots[i] for i in use) if not picfile(s['pic']['file']).exists()]
if missing: sys.exit(f'V5 BUILD FAIL: missing pictures: {missing}')
scene_end, scene_start = {}, {}
for s in shots:
    scene_start.setdefault(s['sc']['scene'], s['t']); scene_end[s['sc']['scene']] = s['end']
TR = ['slide', 'wipe', 'up', 'slide', 'wipe']
paras_in = sorted({shots[i]['p'] for i in use})
for n, p in enumerate(paras_in):
    a = next(s['t'] for s in shots if s['p'] == p); b = max(s['end'] for s in shots if s['p'] == p)
    PARAS.append(dict(bg='paper', p=p, t0=round(a - T0, 3), t1=round(min(b - T0, TOTAL), 3), chapter=None))
ntr = 0
last_scene_of_chapter = None
for j, i in enumerate(use):
    s = shots[i]; pic = s['pic']; sc = s['sc']; key = f"{sc['scene']}.{s['pi']}"
    t, end = s['t'] - T0, min(s['end'] - T0, TOTAL)
    f = pathlib.Path(pic['file']); stem = f.stem
    iw, ih = Image.open(picfile(pic['file'])).size
    pad = iw / ih < 1.45
    shot = dict(k='bgm', img=stem, t0=round(t, 3), tr='dis')
    if s['scene_first']:
        shot['tr'] = 'fade' if s['chapter'] else TR[ntr % len(TR)]; ntr += 1
    if j == 0: shot['tr'] = 'cut'
    if pad: shot['pad'] = 1
    add = [shot]
    hy = 0
    if s['scene_first'] or j == 0:
        head = dict(k='head', t=esc(sc['headline']), t0=round(t + 0.2, 3), t1=round(min(scene_end[sc['scene']] - T0, TOTAL) - 0.02, 3))
        if s['chapter'] and SEC[s['p']]: head['kick'] = esc(SEC[s['p']])
        add.append(head)
    has_kick = any(x['p'] in chapter_first and SEC[x['p']] for x in shots if x['sc'] is sc and x['chapter'])
    lay = GRAPH.get('layout', {}).get(stem, {})
    if lay.get('text'): pic = dict(pic, text=dict(pic['text'], place=lay['text']))
    if lay.get('shift'):
        for x_ in [shot]: x_['pad'] = 1; x_['ty'] = lay['shift']
    el = text_el(s, pic)
    at, _ = find(s['p'], pic['text']['arrives_on'], max(0, s['k'] - 3))
    at = (at - T0 - 0.05) if at is not None else t + 0.4
    el['t0'] = round(min(max(at, t + 0.3), max(t + 0.3, end - 1.6)), 3); el['t1'] = round(end - 0.02, 3)
    if has_kick and el.get('y', 999) < 300: el['y'] += 60
    point = GRAPH.get('points', {}).get(stem)
    px = py = None
    if point and el['k'] == 'tag':      # screen fractions; the light drift scales the picture about its centre by ~1.055
        px = round(960 + (point[0] * 1920 - 960) * 1.055); py = round(540 + (point[1] * 1080 - 540) * 1.055)
        ew, eh = el['w'], 190
        ex = (1920 - ew) / 2 if el.get('center') else (1920 - el['r'] - ew) if el.get('r') is not None else el.get('x', 70)
        if ex - 30 < px < ex + ew + 30 and el['y'] - 30 < py < el['y'] + eh:      # a tag never covers its own target
            el['y'] = 200 if el['y'] > 500 else 780
        el['px'], el['py'] = px, py
    if lay.get('panel') and el['k'] == 'panel': el['x'], el['y'] = lay['panel'][:2]
    add.append(el)
    g = GRAPH.get(key)
    if g:
        ge = graphic(g, pic['text']['place'], has_kick)
        if lay.get('panel'):
            ge['x'], ge['y'] = lay['panel'][:2]
            if len(lay['panel']) > 2: ge['w'] = lay['panel'][2]
        gat = None
        if g.get('on'): gat, _ = find(s['p'], g['on'], max(0, s['k'] - 3))
        gat = (gat - T0) if gat is not None else t + 0.5
        ge['t0'] = round(min(max(gat, t + 0.3), max(t + 0.3, end - 2.2)), 3); ge['t1'] = round(end - 0.02, 3)
        add.append(ge)
    if not pic.get('credit'): sys.exit(f'V5 BUILD FAIL: {key} has no credit')
    add.append(dict(k='src', cr=1, t=esc(pic['credit']), top=True, t0=round(t + 0.2, 3), t1=round(end - 0.02, 3)))
    bottom_right = pic['text']['place'] in ('bottom right', 'lower band, full width')
    if sc.get('source_line') and s['pi'] == len(sc['pictures']) - 1:
        add.append(dict(k='src', t=esc(sc['source_line']), left=bottom_right, t0=round(t + 0.4, 3), t1=round(end - 0.02, 3)))
    # a long picture gets a second framing, pushed in on the thing it is about
    if end - t > 5.5:
        mid = t + (end - t) * 0.55
        two = dict(shot, t0=round(mid, 3), tr='dis', z=1.18)
        if px is not None: two['fx'], two['fy'] = round(px / 19.2, 1), round(py / 10.8, 1)
        add.insert(1, two)
    BEATS.append(dict(t0=round(t, 3), dur=round(end - t, 3), para=paras_in.index(s['p']), add=add, id=key))

used = {o['img']: shots[i]['pic']['file'] for i in use for o in [dict(img=pathlib.Path(shots[i]['pic']['file']).stem)]}
from paths import prep_backgrounds
prep_backgrounds(video, work, only=set(used))
import fonts; fonts.install(work)
html = (open(HERE / 'page2.html').read().replace('__BEATS__', json.dumps(BEATS)).replace('__PARAS__', json.dumps(PARAS))
        .replace('__FACES__', '{}').replace('__LOGO__', '""').replace('__TOTAL__', str(round(TOTAL, 3))))
out = work / ('hook.html' if mode == 'hook' else 'page.html'); out.write_text(html)
import glyphs; glyphs.check_file(out)
json.dump(dict(T0=T0, TOTAL=TOTAL, mode=mode, beats=[{k: b[k] for k in ('t0', 'dur', 'para', 'id', 'add')} for b in BEATS]), open(work / ('hook_meta.json' if mode == 'hook' else 'meta.json'), 'w'))
(work / 'build_warnings.txt').write_text('\n'.join(WARN))
ds = [b['dur'] for b in BEATS]
print(f'scene page [{mode}]: {len(BEATS)} pictures, {TOTAL:.1f} s, clock 0 = video {T0:.2f} s; {len(BEATS) / TOTAL * 60:.1f} a minute; '
      f'shortest {min(ds):.1f}, longest {max(ds):.1f}, under 2.5: {sum(d < 2.5 for d in ds)}, over 5.5: {sum(d > 5.5 for d in ds)}; {len(WARN)} word-match warnings')
