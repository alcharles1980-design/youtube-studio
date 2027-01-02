"""Scene builder of the Credo film (a copy of the Anthropic v5 builder, which can build a hook before the body is voiced): visuals/SCENES.yaml + v5/graphics.yaml +
voice/narration_words.json -> WORK/page.html (page2.html).
usage: python build_scenes.py VIDEO_DIR WORK_DIR [--body | --hook | --all]
Every headline, text and source line is read from SCENES.yaml (a `graphic: {design: ...}` is filled from claims.yaml by
pipeline/render/graphics); nothing is typed here. --body (default, what the engine asks for) = the first paragraph after the hook to the
end, clock 0 = the end of the hook; --hook = the hook (spec.py HOOK_PARAGRAPHS); --all = one page on the video clock."""
import json, os, pathlib, re, sys, wave

HERE = pathlib.Path(__file__).resolve().parent
import site; sys.path += [site.getusersitepackages(), f'{sys.base_prefix}/lib/python{sys.version_info[0]}.{sys.version_info[1]}/site-packages']      # PyYAML and fontTools sit outside the pinned render venv
import yaml
sys.path.insert(0, str(HERE)); from stops import HOLD, kicker, too_short, label_spoken, takeaway, title_only, FIGURES, FIRST
video, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); work.mkdir(parents=True, exist_ok=True)
mode = (sys.argv[3:] or ['--body'])[0].lstrip('-')
REPO = video.parents[1]; sys.path.insert(0, str(REPO / 'pipeline/render/engine'))

sys.path += [str(REPO / 'pipeline/qa'), str(REPO / 'pipeline/voice')]; import scene_check
from scene_check import MADE
if scene_check.main(['plan', str(video / 'visuals/SCENES.yaml'), '--video', str(video)]): sys.exit('V5 BUILD FAIL: scene_check.py plan failed on visuals/SCENES.yaml (lines above)')
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
lines = json.load(open(video / 'voice/lines.json'))
# 30 Dec 2026: the hook is voiced before the body (the opening test, gate 9). With no body.wav yet, --hook reads voice/hook_words.json and plans the hook's pictures alone
HOOK_ONLY = mode == 'hook' and not (video / 'voice/body.wav').exists()
W = json.load(open(video / ('voice/hook_words.json' if HOOK_ONLY else 'voice/narration_words.json'))); W = W['words'] if isinstance(W, dict) else W
DOC = yaml.safe_load(open(video / 'visuals/SCENES.yaml'))
SCENES, why_ = scene_check.load_scenes(video / 'visuals/SCENES.yaml')      # ledger designs arrive as finished figures
if SCENES is None: sys.exit(f'V5 BUILD FAIL: {why_}')
from hookcount import hook_count
HOOK_N = hook_count(video, rows=lines)
if HOOK_ONLY: lines = [r for r in lines if r['p'] < HOOK_N]; SCENES = [x for x in SCENES if x['paragraph'] < HOOK_N]
gone_ = [r['p'] for r in lines if r['p'] not in {s['paragraph'] for s in SCENES}]
if gone_: sys.exit(f'V5 BUILD FAIL: paragraphs with no scene in visuals/SCENES.yaml: {sorted(set(gone_))} (write them in visuals/parts/, then join_scenes.py)')
owed_ = [f"{s['scene']}.{i}" for s in SCENES for i, p_ in enumerate(s['pictures']) if 'to be filled' in str(p_.get('credit'))]
if owed_: sys.exit(f'V5 BUILD FAIL: archive pictures with no credit line yet ({", ".join(owed_)}): add the sources.yaml row and the real credit, or drop `arch`')
# the end of the video (SCENES.yaml `end:`): the last picture holds tail_s seconds after the last word for YouTube's end screen,
# clear of every overlay but one quiet line. 0 (the default) = no tail. The render pads the sound with silence by itself.
ENDING = DOC.get('end') or {}
ILLUSTRATION_LABEL = False      # Albert, 28 Dec 2026: no ILLUSTRATION chip on the pictures; the credit stays in SCENES.yaml
GRAPH = yaml.safe_load(open(HERE / 'graphics.yaml'))
HOOK_WAV = next((video / 'voice' / n for n in ('hook_mix.wav', 'hook.wav') if (video / 'voice' / n).exists()), video / 'voice/hook_mix.wav')      # as voice_check.pick_narration
with wave.open(str(HOOK_WAV)) as w: HOOK_END = w.getnframes() / w.getframerate()
END = HOOK_END
if not HOOK_ONLY:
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
# ---------- 2. balance: every picture long enough; a chart or graphic holds whole for HOLD s ----------
LEAD, STEP, MIN = 0.1, 0.2, 2.52                                     # seconds (stops.HOLD: a chart whole on screen); element after picture; between parts; shortest picture
SOFT = {'map': 1.1, 'who': 1.5, 'document': 1.6, 'list': 1.6}        # not charts: whole for at least this long (the graphic stays on; the word decides when it builds)
hold = lambda kind, key=None: HOLD_BY.get(key, SOFT.get(kind, HOLD))      # graphics.yaml `hold:` for one picture
GROW = {'chart': 0.55, 'ring': 1.0, 'timeline': 0.35, 'sum': 0.35, 'list': 0.35, 'who': 0.4, 'document': 0.7, 'map': 0.4}
def full(pic): return pic.get('layout', 'photo') not in (None, 'photo')
def parts(pic):
    """(kind, [the parts that arrive on a word]) of a full-frame graphic."""
    g, lay = pic['graphic'], pic['layout']
    if g.get('kind') == 'who_paid': return 'who', [x for x in g['payers'] if x.get('state') == 'new']
    if 'places' in g: return 'map', [x for x in g['places'] if x.get('state') == 'new']
    if 'bars' in g: return 'chart', g['bars']
    if 'rings' in g: return 'ring', g['rings']
    if 'points' in g: return 'timeline', g['points']
    if 'terms' in g: return 'sum', g['terms']
    if 'list' in g: return 'list', g['list']
    if 'lines' in g: return 'document', g['lines']
    sys.exit(f'V5 BUILD FAIL: unknown graphic ({lay}): {g}')
def screen_mask(path, box):
    """Where a picture's plain screen is (the colour at the middle of the box), as a full-frame alpha mask in a data URI."""
    import base64, io
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); sc = max(1920 / im.width, 1080 / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    l, t = (im.width - 1920) // 2, (im.height - 1080) // 2; im = im.crop((l, t, l + 1920, t + 1080))
    x, y, w, h = box; cx, cy = x + w // 2, y + h // 2
    col = im.crop((cx - 6, cy - 6, cx + 6, cy + 6)).resize((1, 1), Image.BOX).getpixel((0, 0))
    r, g, b = ImageChops.difference(im, Image.new('RGB', im.size, col)).split()
    near = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 62 else 0)
    area = Image.new('L', im.size, 0); ImageDraw.Draw(area).rectangle((x - 16, y - 16, x + w + 16, y + h + 16), fill=255)
    m = ImageChops.multiply(near, area).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    a = Image.new('RGBA', im.size, (0, 0, 0, 255)); a.putalpha(m); buf = io.BytesIO(); a.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def panel_anim(mode_, n):
    return {'bars': 0.2 + (n - 1) * 0.18 + 0.5, 'share': 1.25, 'line': max(0.9, 0.15 + (n - 1) * 0.3 + 0.35), 'sum': 0.15 + (n - 1) * 0.3 + 0.3}[mode_]
lead = lambda sh: LEAD + (0.35 if sh['chapter'] else 0)                   # after a fade through dark, nothing is drawn over the old picture
EARLY = 0.3                                                             # seconds a part may show before its word
def word_at(sh, phrase):
    """Video-clock time the phrase is said, looked for from just before the picture's own first word; None when not found."""
    return find(sh['p'], phrase, max(0, sh['k'] - 3))[0] if phrase else None
QUOTE_AFTER = 1.7        # seconds from the start of a quotation's last word to the next picture (at least 1.2 s after the word ends)
QUOTE_HOLD = 1.3                                                        # seconds a quotation stays after its last word begins
def quote_parts(words):
    """(label, quotation) of `His argument: "the words"` or `"the words" (all: his word)`: the style sheet keeps such a label on screen beside the
    quotation; only the quoted words are spoken and lit. ('', words) when nothing stands outside the quote marks."""
    m = re.match(r'^([^"]*)"(.+)"([^"]*)$', words.strip())
    if not m: return '', words.strip().strip('"')
    return '; '.join(x for x in (m[1].strip(' :,'), m[3].strip(' ,.()')) if x), m[2]
def where_line(tx):
    """Where the words were said, then the label that stood beside the quotation unless that line says it already."""
    note = quote_parts(tx['words'])[0]
    return tx['where'] + ('. ' + note if note and note.lower() not in tx['where'].lower() else '')
def quote_times(sh):
    """Video-clock start of every word of the picture's quotation, as the voice says it; [] when the words are not found."""
    quote = quote_parts(sh['pic']['text']['words'])[1]
    t, k = find(sh['p'], quote, max(0, sh['k'] - 3))
    ix = IDX[sh['p']]
    if t is None or k + len(quote.split()) > len(ix): return []
    return [tm[i][0] if i in tm else t for i in ix[k:k + len(quote.split())]]
def same_quote(i, j):      # one quotation card held across two pictures of a scene: its words are written on both (31 Dec 2026, opening review 3)
    if not (0 <= i < len(shots) and 0 <= j < len(shots)): return False
    a, b = shots[i], shots[j]
    return bool(a['sc'] is b['sc'] and a['pic']['text'].get('who') and a['pic']['text']['words'] == b['pic']['text']['words'])
def least(pic):      # P27: a number holds MIN; a picture with no figure may be shorter, so a short sentence does not push the later pictures off their words (opening review 11, findings 1 and 3)
    return MIN if re.search(r'\d', pic['text']['words']) else 2.0
def runs_on(i):      # one quotation split over two cards: the first need not stand after its last word, the voice goes straight on
    a, b = shots[i], shots[i + 1] if i + 1 < len(shots) else None
    return bool(b and a['sc'] is b['sc'] and a['pic']['text'].get('who') and b['pic']['text'].get('who') and not a['pic']['text']['words'].rstrip('"').endswith(('.', '?', '!')))
def need(sh):
    pic, key = sh['pic'], f"{sh['sc']['scene']}.{sh['pi']}"
    if full(pic):
        kind, ps = parts(pic)
        build = STEP + STEP * max(len(ps) - 1, 0) + GROW[kind]
        if kind == 'map': build = max(build, VIEWS.get(key, {}).get('zoom_s', 1.4) + 0.2)
        said = [w for w in (word_at(sh, x.get('on')) for x in ps) if w is not None]
        late = max(said) - sh['t'] - EARLY + GROW[kind] if said else 0
        # wait for the words only as far as the plan leaves room before the next picture: pushing it would take it off its own words
        sh['base'] = max(MIN, lead(sh) + build + hold(kind, key) + 0.03)
        return max(sh['base'], min(late + hold(kind, key) + 0.03, sh['room'] + WAIT))
    i_ = shots.index(sh)
    if same_quote(i_, i_ + 1) or same_quote(i_ - 1, i_): return max(least(pic), MIN_S.get(f"{sh['sc']['scene']}.{sh['pi']}", 0))      # one card over both pictures: neither waits for the last word (the next picture still does)
    if pic['text'].get('who'):          # a spoken quotation: its picture stays until the last quoted word has been said, and a little longer
        times = quote_times(sh)
        return max(least(pic), times[-1] - sh['t'] + (0.5 if runs_on(shots.index(sh)) else QUOTE_HOLD)) if times else least(pic)
    a = 0
    g = GRAPH.get(key)
    if g: a = panel_anim(g['mode'], len(g.get('items', [1])))
    on_ = g.get('on') if g else None
    if pic['text']['type'] == 'small chart':
        a = max(a, panel_anim('bars', len(pic['text']['words'].split(' / '))), 1.25); on_ = on_ or pic['text'].get('arrives_on')
    said = word_at(sh, on_) if a else None
    anim_ = a
    if said is not None: a = max(a, min(said - sh['t'] - EARLY - lead(sh) + anim_, sh['room'] - lead(sh) - HOLD - 0.02))
    if key in HOLD_TAG: a = max(a, 0.3 + 0.03 - lead(sh))          # its figure comes with the picture and then stays HOLD s (P27)
    return max(MIN, lead(sh) + a + HOLD + 0.02) if a else least(pic)
HOLD_TAG = set(GRAPH.get('hold_tag', []))
HOLD_BY, MIN_S = GRAPH.get('hold', {}), GRAPH.get('min_s', {})
VIEWS = GRAPH.get('views', {})
WAIT = float(os.environ.get('V5_WAIT', 0.5))                          # seconds a graphic may take from the next pictures to wait for a word
SPLIT = GRAPH.get('split', {})
for i_, x in enumerate(shots): x['room'] = (shots[i_ + 1]['t'] if i_ + 1 < len(shots) else END) - x['t']
M = [max(need(x), MIN_S.get(f"{x['sc']['scene']}.{x['pi']}", 0)) for x in shots]
# a quotation's length is counted from its ideal start; one that starts later needs less (the loop below still keeps QUOTE_AFTER after its last word)
M = [min(m_, GRAPH.get('max_s', {}).get(f"{x['sc']['scene']}.{x['pi']}", m_)) for x, m_ in zip(shots, M)]
M = [max(m_, MIN) if x['p'] >= HOOK_N else m_ for m_, x in zip(M, shots)]      # R19a: no body picture under 2.5 s (1 Jan 2027; the finished opening is left as it is)
for i_, x in enumerate(shots):                                        # a label stays up until its own noun has been said
    tx_ = x['pic']['text']
    if full(x['pic']) or tx_['type'] not in ('label', 'name'): continue
    stems_ = [norm(w)[:5] for w in tx_['words'].split() if len(norm(w)) >= 3]
    said_ = [w[1] for w in W if x['t'] - 0.2 <= w[1] <= x['t'] + 3.5 and any(norm(w[0]).startswith(m) for m in stems_)]
    if said_: M[i_] = max(M[i_], round(said_[0] - x['t'] + 0.25, 2))
for i_, x in enumerate(shots):      # a quotation at the end of the hook or the film cannot hold past the voice: it must not pull the pictures before it off their words
    if x['pic']['text'].get('who') and (i_ + 1 == len(shots) or (x['p'] < HOOK_N <= shots[i_ + 1]['p'])):
        M[i_] = max(least(x['pic']), min(M[i_], round((HOOK_END if x['p'] < HOOK_N else END) - x['t'], 3)))
# every picture as near its words as the needed lengths allow: isotonic regression (pool adjacent violators), the start of the
# video and of the body fixed. t[i] = u[i] + the lengths needed before i, and u may never fall.
ideal = [x['t'] for x in shots]
def balance():
    for x, t_ in zip(shots, ideal): x['t'] = t_
    cum = [0.0]
    for m_ in M[:-1]: cum.append(cum[-1] + m_)
    cuts = [0] + [i for i, x in enumerate(shots) if i and x['p'] == HOOK_N and shots[i - 1]['p'] != HOOK_N] + [len(shots)]      # one cut, the first body picture, however many scenes paragraph HOOK_N has (1 Jan 2027)
    for n_, (a_, b_) in enumerate(zip(cuts, cuts[1:])):
        t_a = 0.0 if a_ == 0 else HOOK_END
        t_b = HOOK_END if b_ < len(shots) else END
        low, high = t_a - cum[a_], t_b - sum(M[a_:b_]) - cum[a_]
        if high < low - 1e-6: raise OverflowError(f'{b_ - a_} pictures need {sum(M[a_:b_]):.1f} s and have {t_b - t_a:.1f} s')
        blocks = []
        for i in range(a_ + 1, b_):
            blocks.append([shots[i]['t'] - cum[i], 1])
            while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
                v2, w2 = blocks.pop(); v1, w1 = blocks.pop(); blocks.append([(v1 * w1 + v2 * w2) / (w1 + w2), w1 + w2])
        shots[a_]['t'] = t_a; i = a_ + 1
        for v_, w_ in blocks:
            for _ in range(w_): shots[i]['t'] = min(max(v_, low), high) + cum[i]; i += 1
def off_their_words():
    """Pictures whose label's noun is no longer said while they show."""
    return [i for i, x in enumerate(shots) if not full(x['pic']) and x['pic']['text']['type'] in ('label', 'name')
            and not label_spoken(x['pic']['text']['words'], W, x['t'], shots[i + 1]['t'] if i + 1 < len(shots) else END)]
extra = lambda i: M[i] - shots[i].get('base', M[i])
for _ in range(900):                       # wait for every word, then take back only what a label or the hook's length needs
    try: balance()
    except OverflowError as e_:
        wide = [i for i in range(len(shots)) if extra(i) > 0.001]
        if not wide: sys.exit(f'V5 BUILD FAIL: {e_}')
        for i in wide: M[i] -= min(0.2, extra(i))
        continue
    cut = False
    for j in off_their_words():
        before = [i for i in range(j - 1, max(j - 8, -1), -1) if extra(i) > 0.001][:1]          # it starts late: something before it
        after = [i for i in range(j, min(j + 8, len(shots))) if extra(i) > 0.001][:1]              # it ends early: something after pulls it
        near = (before or after) if shots[j]['t'] >= ideal[j] - 0.05 else (after or before)
        if near: M[near[0]] -= min(0.25, extra(near[0])); cut = True
    if not cut: break
for i, x in enumerate(shots):              # a quotation stands whole after its last word: the next picture (and any it crowds) starts later
    times = quote_times(x) if x['pic']['text'].get('who') else []
    if not times or i + 1 >= len(shots) or runs_on(i) or same_quote(i, i + 1): continue
    t_, j, moved = times[-1] + QUOTE_AFTER, i + 1, {}
    while j < len(shots) and shots[j]['t'] < t_ - 0.001:        # each crowded picture keeps the length it needs (M: a chart stays whole)
        moved[j] = t_; t_, j = t_ + M[j], j + 1
    if t_ <= END + 0.001:
        for k, at_ in moved.items(): shots[k]['t'] = at_
ends = lambda i: shots[i + 1]['t'] if i + 1 < len(shots) else END
for i, x in enumerate(shots): x['end'] = ends(i)
HOOK_TAIL = float(GRAPH.get('hook_test_tail_s') or 0) if HOOK_ONLY else 0.0      # the test cut of the hook alone: the picture stands on after the last word (the render pads the sound)

LAST_P = max(s['p'] for s in shots)
lo, hi, T0 = {'body': (HOOK_N, LAST_P, HOOK_END), 'hook': (0, HOOK_N - 1, 0.0), 'all': (0, LAST_P, 0.0)}[mode]
TOTAL = (HOOK_END if mode == 'hook' else END) - T0
if HOOK_TAIL: TOTAL += HOOK_TAIL; shots[-1]['end'] += HOOK_TAIL
TAIL = 0.0 if mode == 'hook' else float(ENDING.get('tail_s') or 0)
if TAIL < 0 or TAIL > 20: sys.exit(f'V5 BUILD FAIL: end.tail_s is {TAIL:g}; it must be 0 to 20 seconds')       # YouTube's end screen lasts at most 20 s
VOICE_TOTAL = TOTAL
LINGER = 1.5                    # the last words on screen stay this long into the tail, so the closing question can be read
if TAIL:
    if full(shots[-1]['pic']): sys.exit('V5 BUILD FAIL: end.tail_s is set but the last picture is a full-frame graphic; the end screen needs a photo')
    TOTAL += TAIL; shots[-1]['end'] += TAIL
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
    if tx.get('small'): e['s2'] = esc(tx['small'])          # one line of small print under the words (a report's source)
    if tx.get('number_style') in ('C', 'L', 'O'): e['ns'] = tx['number_style']      # how page2.html draws the figure; T and no style: the plain big card
    return dict(k='tag', t=esc(words), size=size, c=col, **e)

def graphic(spec, place, has_kick):
    g = dict(spec); g.pop('on', None); g.pop('ons', None)
    mode_ = g['mode']
    size = {'bars': (680, 430), 'share': (740, 340), 'line': (1240, 250), 'sum': (820, 230)}[mode_]
    w, h = g.pop('w', size[0]), g.pop('h', size[1])
    if mode_ == 'line' and any(len(str(i_[1])) > 24 for i_ in g.get('items', [])): h = max(h, 290)      # a two-line label stays inside the card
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

def payer_picture(x):
    """[data URI, caption] of a known payer's small picture; ['', ''] for an empty slot."""
    row = GRAPH.get('payer_pictures', {}).get(x.get('name'))
    if not row or x.get('state') == 'empty': return ['', '']
    import base64, io
    from PIL import Image, ImageOps
    im = ImageOps.fit(Image.open(video / row[0]).convert('RGB'), (280, 270), Image.LANCZOS, centering=(0.5, 0.35))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=88)
    return ['data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), row[1]]
PAY = ['cyan', 'violet', 'lime', 'orange', 'yellow', 'pink']
def world(pl): return [round(((pl['lon'] % 360) - 140) * 20, 1), round((60 - pl['lat']) * 20, 1)]
def full_el(shot, pic, key, t, end):
    """The full-frame graphic of one picture: element + (seconds after picture start at which it is whole)."""
    g = pic['graphic']; kind, ps = parts(pic); t0 = t + min(lead(shot), 0.3)          # the empty frame is up by 0.4 s, also after a chapter's fade
    if norm(g.get('title', '')) == norm(shot['sc']['headline']): g = dict(g, title='')            # not the headline twice
    delays, prev = {}, 0.0
    for i, x in enumerate(ps):
        at = word_at(shot, x.get('on'))
        d = (at - T0 - t0 - EARLY) if at is not None else STEP + i * 0.6
        d = min(d, end - hold(kind, key) - GROW[kind] - t0)                     # no room: early rather than gone too soon
        d = max(d, STEP + (i * STEP if at is None else 0))
        delays[id(x)] = prev = round(d, 3)
        if at is not None: PARTS.append((key, x.get('on'), round(t0 + d + T0 - at, 2)))
    if kind in FIGURES and ps:                                             # the first figure or line lights by 1.0 s; the others stay on their words
        first = min(ps, key=lambda x: delays[id(x)])
        delays[id(first)] = min(delays[id(first)], round(FIRST - (t0 - t), 3))
    if key in GRAPH.get('at_once', []): t0, delays = t, {k_: -GROW[kind] for k_ in delays}          # already drawn as the graphic before it leaves
    whole = max(delays.values(), default=STEP) + GROW[kind]
    BUILDUP.append((key, kind, round(t0 - t, 2), round(t0 - t + min(delays.values(), default=STEP), 2)))
    FOOT = 988 if shot['p'] >= HOOK_N else 1008      # body: nothing to read in the player bar's bottom 8% (2 Jan 2027)
    B = 880 if takeaway(shot['sc']['headline'], pic) else FOOT
    e = dict(t0=round(t0, 3), t1=round(end - 0.02, 3), title=esc(g.get('title', '')), box=[120, 232, 1680, B - 232])
    if kind == 'who':
        e.update(k='gwho', items=[[esc(x['name']), esc(x.get('when', '')), PAY[i], x.get('state', 'empty'), delays.get(id(x), 0.1), *payer_picture(x)] for i, x in enumerate(g['payers'])], vsize=54, box=[70, 232, 1780, min(B, 962) - 232])
    elif kind == 'chart':
        e.update(k='gchart', box=[140, 215, 1640, (900 if takeaway(shot['sc']['headline'], pic) else FOOT + 2) - 215], items=[[esc(x['label']), x['value'], esc(x['shown']), x.get('colour', 'cyan'), delays[id(x)]] for x in ps])
        if g.get('max'): e['max'] = g['max']
        if any(x['value'] < 0 for x in ps): e['vsize'] = 110
    elif kind == 'ring' and len(g['rings']) > 1:
        e.update(k='grings', box=[160, 232, 1600, B - 232], items=[[x['share'], esc(x['shown']), esc(x['label']), x.get('colour', 'yellow'), delays[id(x)]] for x in ps])
    elif kind == 'ring':
        x = g['rings'][0]; e.update(k='gshare', share=x['share'], big=esc(x['shown']), sub=esc(x['label']), col=x.get('colour', 'yellow'), d=delays[id(x)])
    elif kind == 'timeline':
        e.update(k='gline', items=[[esc(x['when']), esc(x['what']), 'on' if x.get('state') == 'on' else '', delays[id(x)]] for x in ps])
    elif kind == 'sum' and ps[0]['big'] in SPLIT:
        sp = SPLIT[ps[0]['big']]
        e.update(k='gsplit', total=esc(sp['total']), total_label=esc(sp['total_label']),
                 parts=[[sp['parts'][i], esc(x['small'] + sp['suffix'][i]), sp['colours'][i], delays[id(x)]] for i, x in enumerate(ps)])
    elif kind == 'sum':
        ops = g.get('ops') or GRAPH.get('ops', {}).get(ps[0]['big'])
        if len(ps) > 1 and (not ops or len(ops) != len(ps)): sys.exit(f'V5 BUILD FAIL: {key} is a sum with no signs (+, -, =) between its terms: add them to graphics.yaml ops')
        ops = ops or ['']
        big = lambda x, i: re.sub(r'^[+-]', '', x['big']) if i and ops[i] else (x['big'][1:] if x['big'].startswith('+') else x['big'])
        def amount(t):
            m = re.search(r'\$(\d+(?:\.\d+)?)\s?(bn|m|billion|million)', t)
            return None if not m else float(m.group(1)) / (1000 if m.group(2) in ('m', 'million') else 1)
        am = [amount(x['big']) for x in ps]; top = max([v for v in am if v], default=0); blocks, run = [None] * len(ps), 0.0
        if sum(v is not None for v in am) > 1:
            for i, v in enumerate(am):
                if v is None: continue
                sign = ops[i]
                if sign == '&minus;': run -= v; blocks[i] = [run / top, v / top]                  # taken off the end
                elif sign == '+': blocks[i] = [run / top, v / top]; run += v
                elif sign == '=' and '&minus;' in ops: blocks[i] = [0.0, v / top]                  # what is left
                else: blocks[i] = [0.0, v / top]; run = v if i == 0 else run
        e.update(k='gsum', items=[[esc(big(x, i)), esc(x['small']), x.get('colour', 'white'), delays[id(x)], ops[i], blocks[i]] for i, x in enumerate(ps)])
    elif kind == 'list':
        e.update(k='glist', items=[[esc(str(x['n'])), esc(x['text']), delays[id(x)]] for x in ps], mark=esc(g.get('unknown', '')))
    elif kind == 'document':
        e.update(k='gdoc', box=[120, 232, 1680, B - 232 - 6], kick=esc(g.get('note', '')), tight=int(len(ps) > 2), size=92 if len(ps) < 3 else 74, msize=66 if len(ps) < 3 else 56, rows=3 if len(ps) < 3 else 0, lines=[[esc(x['text']), delays[id(x)]] for x in ps])
    elif kind == 'map':
        v = VIEWS.get(key)
        if not v: sys.exit(f'V5 BUILD FAIL: {key} is a map with no view in graphics.yaml')
        sides = v.get('sides', {})
        e.update(k='gmap', t0=round(t, 3), pins=[world(x) + [esc(x['name']), esc(x.get('note', '')), 1 if x.get('state') == 'new' else 0, sides.get(x['name'], 'r'), delays.get(id(x), 0.1)] for x in g['places']])
        e['from'], e['to'], e['zoom_s'] = v['from'], v['to'], v.get('zoom_s', 1.4)
        e.pop('box'); e['ty'] = 960 if not takeaway(shot['sc']['headline'], pic) else 210
        whole = max(whole + t0 - t, e['zoom_s']) - LEAD
    return e, t0 + whole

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
UNSPOKEN, WHOLE, PARTS, BUILDUP = [], [], [], []
last_scene_of_chapter = None
for j, i in enumerate(use):
    s = shots[i]; pic = s['pic']; sc = s['sc']; key = f"{sc['scene']}.{s['pi']}"
    t, end = s['t'] - T0, min(s['end'] - T0, TOTAL)
    f = pathlib.Path(pic['file']); stem = f.stem
    iw, ih = Image.open(picfile(pic['file'])).size
    isfull = full(pic)
    shot = dict(k='bgm', img=stem, t0=round(t, 3), tr='dis')
    if s['scene_first']:
        shot['tr'] = 'fade' if s['chapter'] else TR[ntr % len(TR)]; ntr += 1
    if s['p'] < HOOK_N and not s['chapter']: shot['tr'] = 'dis'                     # the opening has no hard-edged wipes or slides
    if j == 0: shot['tr'] = 'cut'
    side = None
    if isfull:       # every graphic's background lands at the same middle level, whatever its picture
        from PIL import ImageStat
        lum = ImageStat.Stat(Image.open(picfile(pic['file'])).convert('L').resize((96, 54))).mean[0]
        if key not in GRAPH.get('sharp', []): shot['soft'], shot['bright'] = 1, GRAPH.get('layout', {}).get(pathlib.Path(pic['file']).stem, {}).get('bright') or round(min(2.8, max(0.4, 78 / max(lum, 1))), 2)
        else: shot['bright'] = GRAPH.get('layout', {}).get(pathlib.Path(pic['file']).stem, {}).get('bright') or round(min(0.85, max(0.42, 66 / max(lum, 1))), 2)      # `sharp:` keeps the photograph unblurred under its graphic (1 Jan 2027)
    elif iw / ih < 1.2:                                                         # an upright picture: half the frame, the words on the other half
        side = 'left' if 'right' in pic['text']['place'] or 'left' not in pic['text']['place'] else 'right'
        shot['split'], shot['cw'] = side, 960
    if same_quote(i - 1, i): shot['tr'] = 'wipe'      # the card stays while the picture behind it changes, soft-edged (a plain dissolve under the dark wash read as no change)
    add = [shot]
    rf = GRAPH.get('reframe', {}).get(key)      # a second framing of the same picture on a word, soft-edged (no picture is added)
    if rf:
        at_ = word_at(s, rf['on'])
        if at_ is None: sys.exit(f'V5 BUILD FAIL: {key} reframe: "{rf["on"]}" is not said in its paragraph')
        add.append(dict(shot, t0=round(at_ - T0, 3), tr=rf.get('tr', 'wipe'), z=rf['z'], fx=rf['fx'], fy=rf['fy'], **{k_: rf[k_] for k_ in ('soft', 'bright') if k_ in rf}))
    hy = 0
    if s['scene_first'] or j == 0:
        head = dict(k='head', t=esc(sc['headline']), t0=round(t + 0.1, 3) if t + T0 > 0.01 else -0.6, t1=round(min(scene_end[sc['scene']] - T0, TOTAL) - (0.5 if T0 > 0 and sc['headline'] in ('Who surged?', 'An even bigger lean', 'Founded 2008', 'Two of the founders') else 0.02), 3))      # these two leave early so they never cross the next headline; -0.6: the film's first frame carries its headline
        cut = GRAPH.get('head_ends', {}).get(sc['scene'])
        if cut is not None: head['t1'] = round(next(x['t'] for x in shots if x['sc'] is sc and x['pi'] == cut) - T0 - 0.02, 3)
        if s['chapter'] and kicker(SEC[s['p']]): head['kick'] = esc(kicker(SEC[s['p']]))
        add.append(head)
    has_kick = any(kicker(SEC[x['p']]) for x in shots if x['sc'] is sc and x['chapter'])
    lay = GRAPH.get('layout', {}).get(stem, {})
    if lay.get('tr'): shot['tr'] = lay['tr']
    if lay.get('text'): pic = dict(pic, text=dict(pic['text'], place=lay['text']))
    if lay.get('shift'):
        for x_ in [shot]: x_['pad'] = 1; x_['ty'] = lay['shift']
    if lay.get('z'): shot['z'], shot['fx'], shot['fy'] = lay['z'], lay.get('fx', 50), lay.get('fy', 50)
    if lay.get('oy') is not None: shot['oy'] = lay['oy']
    if lay.get('ox') is not None: shot['ox'] = lay['ox']
    scr = GRAPH.get('screens', {}).get(stem)
    if scr and not isfull: shot['screen'] = [dict({k_: (esc(v_) if k_ in ('t', 's') else v_) for k_, v_ in d.items() if k_ != 'key'}, **({'mask': screen_mask(picfile(pic['file']), d['box'])} if d.get('key') else {})) for d in scr]
    el = text_el(s, pic)
    if pic['text'].get('who'):
        tx, times = pic['text'], quote_times(s)
        if not times: sys.exit(f'V5 BUILD FAIL: {key} shows a quotation whose words are not spoken in its paragraph: {tx["words"]}')
        start = t + min(lead(s), 0.3)
        el = dict(k='say', design=tx.get('design', 'lower'), side='right' if 'right' in tx['place'] else 'left', who=esc(tx['who']), when=esc(tx['when']), where=esc(where_line(tx)), note=esc(tx.get('note', '')),
                  words=[[esc(w), round(max(0.0, at_ - T0 - start - EARLY), 3)] for w, at_ in zip(quote_parts(tx['words'])[1].split(), times)], quote_start=round(start, 3))
    if isfull:      # the plan's words are the graphic's takeaway line, under the graphic
        n_ = len(pic['text']['words'])
        el = dict(k='tag', t=esc(pic['text']['words']), size=58 if n_ <= 48 else 48, c='yellow' if pic['text']['type'] in ('figure', 'sum', 'date') else 'cyan', center=True, y=912 if s['p'] < HOOK_N else 884, w=1700)      # body: clear of the source line (1 Jan 2027)
    if s['p'] >= HOOK_N and el['k'] == 'tag' and el.get('y') in (780, 850):      # body: a label stays above the player bar
        el['y'] = 720 if el['y'] == 780 else 800
    # body: a takeaway under a graphic moves up when the scene's source line shares the picture (2 Jan 2027)
    lifted = isfull and s['p'] >= HOOK_N and takeaway(sc['headline'], pic) and sc.get('source_line') and (sc['scene'] in GRAPH.get('source_all', []) or s['pi'] == len(sc['pictures']) - 1)
    two_ = lifted and len(sc['source_line']) > 88      # a source line on two rows reaches higher: the takeaway and the graphic move up with it
    if lifted: el['y'] = 786 if two_ else 820
    if lay.get('box') and el['k'] == 'tag':
        for k_ in ('r', 'center'): el.pop(k_, None)
        el['x'], el['y'], el['w'] = lay['box']
    if two_ and el['k'] == 'tag': el['y'] = min(el['y'], 786)
    if side and el['k'] in ('tag', 'qcard'):
        for k_ in ('r', 'center'): el.pop(k_, None)
        el.update(x=1030 if side == 'left' else 70, y=470, w=820)
    if pic['text']['type'] in ('label', 'name') and not isfull and not label_spoken(pic['text']['words'], W, s['t'], s['end']): UNSPOKEN.append(f"{key} \"{pic['text']['words']}\" ({s['t']:.1f}-{s['end']:.1f}: " + " ".join(w[0] for w in W if s['t'] - 0.5 <= w[1] <= s['end'] + 0.3) + ")")
    at, _ = find(s['p'], pic['text']['arrives_on'], max(0, s['k'] - 3))
    at = (at - T0 - 0.05) if at is not None else t + 0.4
    # how long a card stands before the cut (31 Dec 2026, opening v2: cards of 1.0 s were full for 0.5 s): full for 0.25 s a word, never under 1.3 s,
    # plus the 0.52 s it takes to fade in and out; a card whose word comes later than that arrives before its word
    read_ = max(1.3, 0.25 * len(pic['text']['words'].split())) + 0.52
    el['t0'] = round(min(max(at, t + 0.3), max(t + 0.02, end - read_, at - 0.9)), 3); el['t1'] = round(end - 0.02, 3)      # early for reading, never more than 1 s before its word
    if key in GRAPH.get('early_out', []): el['t1'] = round(end - 0.16, 3)      # gone before the next picture's words come up
    if key in HOLD_TAG or key in GRAPH.get('with_picture', []): el['t0'] = round(t + 0.02, 3)               # not on its word: too late to be read for HOLD s (or says what the photograph is)
    if el['k'] == 'say': el['t0'] = el.pop('quote_start')              # the card with name, date and setting is up at once; the words light as they are said
    if has_kick and el.get('y', 999) < 300: el['y'] += 60
    point = None if isfull or side else GRAPH.get('points', {}).get(stem)
    px = py = None
    if point and el['k'] == 'tag':      # screen fractions; the light drift scales the picture about its centre by ~1.055
        px = round(960 + (point[0] * 1920 - 960) * 1.055); py = round(540 + (point[1] * 1080 - 540) * 1.055)
        ew, eh = el['w'], 190
        ex = (1920 - ew) / 2 if el.get('center') else (1920 - el['r'] - ew) if el.get('r') is not None else el.get('x', 70)
        if ex - 30 < px < ex + ew + 30 and el['y'] - 30 < py < el['y'] + eh:      # a tag never covers its own target
            el['y'] = 200 if el['y'] > 500 else (720 if s['p'] >= HOOK_N else 780)
        el['px'], el['py'] = px, py
    if lay.get('panel') and el['k'] == 'panel': el['x'], el['y'] = lay['panel'][:2]
    def hold_panel(e_):     # a chart is whole for at least HOLD seconds
        a_ = panel_anim(e_['mode'], len(e_.get('items', [1])))
        e_['t0'] = round(max(t + lead(s), min(e_['t0'], end - 0.02 - a_ - HOLD)), 3)
        WHOLE.append((key, e_['mode'], round(end - e_['t0'] - a_, 2), HOLD))
    if el['k'] == 'panel': hold_panel(el)
    if same_quote(i - 1, i) and el['k'] == 'say':      # the same card as the picture before: it stays, no second one
        SAY['t1'] = round(end - 0.02, 3)
    elif not (isfull and not takeaway(sc['headline'], pic)):
        add.append(el)
        if el['k'] == 'say': SAY = el
    if isfull:
        ge, whole = full_el(s, pic, key, t, end); add.insert(1, ge)
        if GRAPH.get('gbox', {}).get(key): ge['box'] = GRAPH['gbox'][key]
        if ge.get('box') and ge['k'] == 'gshare' and sc.get('source_line') and s['pi'] == len(sc['pictures']) - 1:
            ge['box'] = [*ge['box'][:3], ge['box'][3] - 70]                    # the words beside the ring stay above the source line
        if ge['k'] == 'glist' and sc.get('source_line') and sc['scene'] in GRAPH.get('source_all', []):
            ge['box'] = [*ge['box'][:3], ge['box'][3] - 70]                    # the rows stay clear of the source line
        if lifted and ge.get('box'): ge['box'] = [*ge['box'][:3], min(ge['box'][3], (772 if two_ else 806) - ge['box'][1])]
        if has_kick and ge.get('box'): x_, y_, w_, h_ = ge['box']; ge['box'] = [x_, y_ + 36, w_, h_ - 36]      # air under a two-storey headline
        if ge['k'] == 'gchart' and sc.get('source_line') and s['pi'] == len(sc['pictures']) - 1:
            ge['box'] = [*ge['box'][:3], ge['box'][3] - 60]                    # a bar label on two lines stays above the source line
        WHOLE.append((key, ge['k'], round(end - whole, 2), hold(parts(pic)[0], key)))
    g = None if isfull else GRAPH.get(key)
    if g:
        ge = graphic(g, pic['text']['place'], has_kick)
        if lay.get('panel'):
            ge['x'], ge['y'] = lay['panel'][:2]
            if len(lay['panel']) > 2: ge['w'] = lay['panel'][2]
        gat = None
        if g.get('on'): gat, _ = find(s['p'], g['on'], max(0, s['k'] - 3))
        gat = (gat - T0) if gat is not None else t + 0.5
        ge['t0'] = round(max(gat, t + 0.3), 3); ge['t1'] = round(end - 0.02, 3)
        if g.get('ons'):                                                  # bars that come one by one, each with its word
            ds = [round(max(0.0, word_at(s, w) - T0 - EARLY - ge['t0']), 3) for w in g['ons']]
            ge['items'] = [list(it) + [d] for it, d in zip(ge['items'], ds)]
            WHOLE.append((key, ge['mode'], round(end - ge['t0'] - ds[-1] - 0.5, 2), HOLD))
        else: hold_panel(ge)
        add.append(ge)
    if not pic.get('credit'): sys.exit(f'V5 BUILD FAIL: {key} has no credit')
    hidden = pic['credit'] == 'ILLUSTRATION' and not ILLUSTRATION_LABEL
    if not hidden: add.append(dict(k='src', cr=1, t=esc(pic['credit']), top=True, t0=round(t + 0.2, 3), t1=round(end - 0.02, 3)))
    bottom_right = pic['text']['place'] in ('bottom right', 'lower band, full width')
    whole_ = sc['scene'] in GRAPH.get('source_all', [])      # the source line stands from the scene's first picture to its end
    if sc.get('source_line') and s['pi'] == (0 if whole_ else len(sc['pictures']) - 1):
        # over a made picture a news outlet's name reads as a photo credit: "Facts: " says what the line is (safety review of v6)
        cited = ('Facts: ' if pic['credit'].startswith(MADE) and not sc['source_line'].startswith('Facts:') else '') + sc['source_line']
        add.append(dict(k='src', s=1, size=36, t=esc(cited), left=bottom_right, t0=round(t + 0.05, 3), t1=round((min(scene_end[sc['scene']] - T0, TOTAL) if whole_ else end) - 0.02, 3)))
    if isfull and pic['text'].get('small'):     # a full-frame graphic has no card to hold the plan's small print: it gets its own line, in the free bottom corner
        add.append(dict(k='src', size=36, t=esc(pic['text']['small']), left=not (sc.get('source_line') and s['pi'] == len(sc['pictures']) - 1 and bottom_right), t0=round(t + 0.4, 3), t1=round(end - 0.02, 3)))
    said = min(end, VOICE_TOTAL)               # where the speech over this picture stops (the last picture runs on through the tail)
    # a long picture gets a second framing, pushed in on the thing it is about
    if said - t > 5.5 and not isfull and not side:
        mid = t + (said - t) * 0.55
        two = dict(shot, t0=round(mid, 3), tr='dis', z=1.18)
        if px is not None: two['fx'], two['fy'] = round(px / 19.2, 1), round(py / 10.8, 1)
        add.insert(1, two)
    if s['p'] >= HOOK_N:                       # body: source and small-print lines sit above the player bar (2 Jan 2027)
        for o in add:
            if o['k'] == 'src' and not o.get('cr'): o['up'] = 1
    BEATS.append(dict(t0=round(t, 3), dur=round(end - t, 3), para=paras_in.index(s['p']), add=add, id=key))

if TAIL:          # every overlay leaves just after the last word, then the frame is clear for the end screen but for one quiet line
    gone = VOICE_TOTAL + LINGER
    ask = [o for o in BEATS[-1]['add'] if o['k'] == 'tag']       # the closing question stays for the end screen's whole time (left third, clear of its boxes)
    for o in (o for b in BEATS for o in b['add']):
        if o in ask: o['t1'] = round(TOTAL + 1.0, 3)
        elif o.get('t1', 0) > gone: o['t1'] = round(gone, 3)
    if ENDING.get('line'): BEATS[-1]['add'].append(dict(k='src', up=1, left=True, size=36, t=esc(ENDING['line']), t0=round(gone, 3), t1=round(TOTAL + 1.0, 3)))    # past the end: no fade-out on the last frame

if UNSPOKEN: sys.exit('V5 BUILD FAIL: a label whose own noun is not spoken while its picture shows: ' + '; '.join(UNSPOKEN))
bare = title_only(BUILDUP)
if bare: sys.exit('V5 BUILD FAIL: a full-frame graphic with only its title: ' + '; '.join(bare))
short = too_short(WHOLE)
if short: sys.exit('V5 BUILD FAIL: a chart or graphic fully drawn for too short a time: ' + '; '.join(short))
used = {o['img']: shots[i]['pic']['file'] for i in use for o in [dict(img=pathlib.Path(shots[i]['pic']['file']).stem)]}
from paths import prep_backgrounds
prep_backgrounds(video, work, only=set(used))
import fonts; fonts.install(work)
html = (open(HERE / 'page2.html').read().replace('__BEATS__', json.dumps(BEATS)).replace('__PARAS__', json.dumps(PARAS))
        .replace('__MAP__', (HERE / 'worldmap.json').read_text() if (HERE / 'worldmap.json').exists() else '{}').replace('__FACES__', '{}').replace('__LOGO__', '""').replace('__TOTAL__', str(round(TOTAL, 3))))
out = work / ('hook.html' if mode == 'hook' else 'page.html'); out.write_text(html)
import glyphs; glyphs.check_file(out)
json.dump(dict(T0=T0, TOTAL=TOTAL, mode=mode, beats=[{k: b[k] for k in ('t0', 'dur', 'para', 'id', 'add')} for b in BEATS], whole=WHOLE, parts=PARTS), open(work / ('hook_meta.json' if mode == 'hook' else 'meta.json'), 'w'))
late = []      # a picture or its text more than 1 s off the word it goes with (opening review 11: the suggested check)
for i in use:
    s = shots[i]; key = f"{s['sc']['scene']}.{s['pi']}"
    if abs(s['t'] - ideal[i]) > 1.0 and not s['chapter'] and i: late.append(f"{key} picture {s['t'] - ideal[i]:+.1f} s from its first words")
    said_ = word_at(s, s['pic']['text']['arrives_on'])
    tags = [o for b in BEATS if b['id'] == key for o in b['add'] if o['k'] == 'tag']
    if said_ is not None and tags and abs(tags[0]['t0'] + T0 - said_) > 1.0: late.append(f"{key} text {tags[0]['t0'] + T0 - said_:+.1f} s from \"{s['pic']['text']['arrives_on']}\"")
print(f'words and pictures more than 1 s apart: {len(late)}' + ''.join(f'\n  {x}' for x in late))
(work / 'build_warnings.txt').write_text('\n'.join(WARN + late))
ds = [b['dur'] for b in BEATS]
print(f'scene page [{mode}]: {len(BEATS)} pictures, {TOTAL:.1f} s, clock 0 = video {T0:.2f} s; {len(BEATS) / TOTAL * 60:.1f} a minute; '
      f'shortest {min(ds):.1f}, longest {max(ds):.1f}, under 2.5: {sum(d < 2.5 for d in ds)}, over 5.5: {sum(d > 5.5 for d in ds)}; {len(WARN)} word-match warnings')
