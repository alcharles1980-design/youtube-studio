"""SpaceX v5 page builder: visuals/spec.py + the voice timings -> WORK/page.html (body) or WORK/hook.html (hook), one page template (page.html here).
usage: python build.py VIDEO_DIR WORK_DIR [--hook] [--sample WORDS.json]
  timings  voice/sentences.json when its words equal voice/lines.json; else ESTIMATED from letter counts (said on screen output and in meta.json).
  --sample paragraphs 6-9 only, on the word timings of the voice sample (WORDS.json: [[word, start, end], ...]) -> WORK/page.html.
  words    voice/words.json ([[word, start, end], ...] on the same clock as sentences.json) places the cuts on the spoken words when it is there."""
import difflib, json, pathlib, re, runpy, sys
args = sys.argv[1:]
video, work = pathlib.Path(args[0]).resolve(), pathlib.Path(args[1]).resolve(); work.mkdir(parents=True, exist_ok=True)
HOOK = '--hook' in args
SAMPLE = json.load(open(args[args.index('--sample') + 1])) if '--sample' in args else None
ALL = '--all' in args      # hook and body as one page on the video's clock (the narration's word times)
NAR = video / 'voice/narration_words.json'
REPO = video.parents[1]; ENG = REPO / 'pipeline/render/engine'; sys.path.insert(0, str(ENG))
spec = runpy.run_path(str(video / 'visuals/spec.py'))
H = spec['HOOK_PARAGRAPHS']; ENTRY = {e['p']: e for e in spec['HOOK'] + spec['SPEC']}
lines = json.load(open(video / 'voice/lines.json'))
if SAMPLE: want = [6, 7, 8, 9]
elif HOOK: want = list(range(H))
elif ALL: want = sorted(e['p'] for e in spec['HOOK'] + spec['SPEC'])
else: want = sorted(e['p'] for e in spec['SPEC'])
rows = [r for r in lines if r['p'] in want]
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())

def chapters():
    out, ch, i = {}, None, 0
    for l in (video / 'script.md').read_text().split('\n'):
        if l.startswith('## Sources'): break
        if l.startswith('## '):
            m = re.match(r'## Chapter (\d+): (.*)', l); ch = (int(m.group(1)), m.group(2).strip().upper()) if m else None
        elif l.startswith('['):
            if re.sub(r'^\[(?:[^\[\]]|\[[^\]]*\])*\]\s*', '', l):
                if ch: out[i] = ch; ch = None
                i += 1
    return out

def word_times(text_rows, W):
    """-> {row index: [(char position, start)]}: each script word matched to the voice's word."""
    mine = [(k, m.start(), norm(m.group())) for k, r in enumerate(text_rows) for m in re.finditer(r'\S+', r['text'])]
    said = [norm(w[0]) for w in W]
    sm = difflib.SequenceMatcher(a=[m[2] for m in mine], b=said, autojunk=False); out = {}
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): k, pos, _ = mine[a + i]; out.setdefault(k, []).append((pos, W[b + i][1]))
    return out, sum(n for _, _, n in sm.get_matching_blocks()) / max(len(mine), 1)

# ---------- sentence times ----------
estimated = False
if not SAMPLE and NAR.exists():      # the narration's word times, on the video's clock; the body page's clock starts where the hook ends
    W = json.load(open(NAR)); W = W['words'] if isinstance(W, dict) else W
    hm = video / 'voice/hook_mix.wav'
    if hm.exists():
        import subprocess; hd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(hm)]))
    else: hd = json.load(open(video / 'voice/narration_words.json')).get('hook_s', 38.825)
    off = 0.0 if ALL or HOOK else hd
    mine_p = {r['p'] for r in rows}; n_all = [norm(r['text']) for r in lines]
    lo = 0.0 if ALL or HOOK else hd - 0.2; hi = hd - 0.01 if HOOK else 1e9
    W = [[w[0], round(w[1] - off, 3), round(w[2] - off, 3)] for w in W if lo <= w[1] < hi]
    wt, share = word_times(rows, W)
    if share < 0.85: sys.exit(f'V5 BUILD: only {share:.0%} of the script words are in the narration word times')
    t0s = []
    for k, r in enumerate(rows):
        t0s.append(0.0 if k == 0 else max(t0s[-1] + 0.4, min(t for _, t in wt[k]) - 0.1) if wt.get(k) else t0s[-1] + 3.0)
    end = hd if HOOK else W[-1][2] + 0.5
    T = [dict(r, t0=round(a, 3), dur=round(b - a, 3)) for r, a, b in zip(rows, t0s, t0s[1:] + [end])]
elif SAMPLE:
    wt, share = word_times(rows, SAMPLE)
    if share < 0.7: sys.exit(f'V5 BUILD: only {share:.0%} of the script words are in the sample voice: wrong audio or script')
    T = []
    for k, r in enumerate(rows):
        t0 = 0.0 if k == 0 else min(t for _, t in wt[k]) - 0.12
        T.append(dict(r, t0=round(t0, 3)))
    end = SAMPLE[-1][2] + 0.5
    for a, b in zip(T, T[1:]): a['dur'] = round(b['t0'] - a['t0'], 3)
    T[-1]['dur'] = round(end - T[-1]['t0'], 3)
else:
    sj = video / 'voice/sentences.json'; S = json.load(open(sj)) if sj.exists() else []
    S = [r for r in S if r['p'] in want]
    if [norm(r['text']) for r in S] == [norm(r['text']) for r in rows]:
        T = [dict(r, t0=r['t0'], dur=r['dur']) for r in S]
        if not HOOK:
            base = T[0]['t0']
            for r in T: r['t0'] = round(r['t0'] - base, 3)
    else:
        estimated = True; T = []; t = 0.0
        for r in rows:
            d = round(len(norm(r['text'])) / 14.2 + 0.45, 3); T.append(dict(r, t0=round(t, 3), dur=d)); t += d
    wf = video / 'voice/words.json'
    wt = word_times(T, json.load(open(wf)))[0] if wf.exists() and not estimated else {}

def anchor(k, phrase, after=0):
    after = after or 0
    """time of a phrase inside sentence row k"""
    r = T[k]; i = r['text'].lower().find(phrase.lower(), after)
    if i < 0: i = r['text'].lower().find(phrase.lower())
    got = wt.get(k)
    if got:
        near = [t for pos, t in got if pos >= i]
        if near:
            t = min(near)
            return max(r['t0'], t - 0.08)
    return r['t0'] + i / max(len(r['text']), 1) * r['dur'] * 0.94

# ---------- beats ----------
CH = chapters(); beats, paras, warn = [], [], []
ps = sorted({r['p'] for r in T})
for n, p in enumerate(ps):
    ks = [k for k, r in enumerate(T) if r['p'] == p]
    p0 = T[ks[0]]['t0']; p1 = T[ks[-1]]['t0'] + T[ks[-1]]['dur']
    if n + 1 < len(ps): p1 = T[ks[-1] + 1]['t0']
    steps = ENTRY[p]['steps']; assert len(steps) == len(ks), (p, len(steps), len(ks))
    items = []; last = p0
    for si, k in enumerate(ks):
        for o in steps[si]:
            o = dict(o); at = o.pop('at', None); wait = o.pop('wait', 0); ci = o.pop('ci', 0)
            if at: last = anchor(k, at, ci)
            if not items: last = p0
            t = max(last, items[-1][0] if items else p0) + wait
            items.append((round(min(t, p1 - 0.3), 3), o))
    if p in CH and items: items.append((p0, dict(k='chap', n=CH[p][0], t=CH[p][1])))
    items.sort(key=lambda x: x[0])
    grouped = []
    for t, o in items:
        if grouped and abs(grouped[-1][0] - t) < 0.02: grouped[-1][1].append(o)
        else: grouped.append((t, [o]))
    # a picture held over 3.4 s gets a second cut: the same picture, framed closer
    j = 0
    while j < len(grouped):
        t, add = grouped[j]
        pic = next((o for o in add if o['k'] == 'bgm' and o.get('mv') not in ('still', 'punch', 'slow')), None)
        if pic:
            nxt = next((u for u, g in grouped[j + 1:] if any(o['k'] in ('bgm', 'scene') for o in g)), p1)
            if nxt - t > 3.4 and not any(t < u < nxt for u, _ in grouped):
                c = round(t + (nxt - t) * 0.55, 3)
                grouped.insert(j + 1, (c, [dict(pic, mv='punch')] + [{n_: v_ for n_, v_ in dict(o, t0=t).items() if n_ != 'keep'} for o in add if o['k'] != 'bgm']))
        j += 1
    for j, (t, add) in enumerate(grouped):
        nxt = grouped[j + 1][0] if j + 1 < len(grouped) else p1
        beats.append(dict(t0=t, dur=round(nxt - t, 3), para=n, add=add))
    # a cut shorter than 0.45 s cannot be seen: its picture gives way to the next one
    j = 0
    while j < len(grouped):
        nxt = grouped[j + 1][0] if j + 1 < len(grouped) else p1
        if nxt - grouped[j][0] < 0.45 and j + 1 < len(grouped) and any(o['k'] in ('bgm', 'scene') for o in grouped[j + 1][1]):
            t, add = grouped.pop(j); grouped[j] = (t, grouped[j][1]); warn.append(f'paragraph {p}: a picture under 0.45 s left out at {t:.1f} s: {[o.get("img") or o["k"] for o in add][:1]}')
        else: j += 1
    shots = [t for t, add in grouped if any(o['k'] in ('bgm', 'scene') for o in add)]
    for a, b in zip(shots, shots[1:] + [p1]):
        if b - a < 1.4: warn.append(f'paragraph {p}: a shot of {b - a:.1f} s at {a:.1f} s')
    paras.append(dict(bg='paper', p=p, t0=p0, t1=p1, chapter=list(CH[p]) if p in CH else None))
# a number held across the next cut ('keep', from the plan's text_until): at least 2.5 s on screen when it has a digit
for bi, b in enumerate(beats):
    for o in b['add']:
        if not o.get('keep') or o.get('held'): continue
        o.pop('keep'); keep = 2.5 if re.search(r'\d', str(o.get('t', ''))) else 1.5      # read time, then it goes
        for c in beats[bi + 1:]:
            if c['para'] != b['para'] or c['t0'] >= b['t0'] + keep - 0.3: break
            if any(x['k'] in ('big', 'count', 'quote', 'cols', 'stacks', 'units', 'gauge', 'split', 'label', 'filing') for x in c['add']): break
            if any(x['k'] in ('bgm', 'scene') for x in c['add']): c['add'].append(dict(o, held=1, t0=b['t0']))
TOTAL = paras[-1]['t1'] + (0.0 if HOOK or SAMPLE or ALL else 3.0); paras[-1]['t1'] = TOTAL
if HOOK and not NAR.exists():
    hd = video / 'voice/hook_durs.json'
    if hd.exists() and not estimated: TOTAL = sum(json.load(open(hd))['durs']); paras[-1]['t1'] = TOTAL

# ---------- punch: pictures snap in and hold (Albert, 28 Dec 2026: cuts, not drift); "slow" stays for a big moment ----------
SNAP = ['pop', 'whipL', 'slam', 'whipR', 'pop', 'rise']; n = 0
for b in beats:
    for o in b['add']:
        if o.get('k') != 'bgm': continue
        if o['mv'] not in ('still', 'slow', 'punch') + tuple(SNAP): o['mv'] = SNAP[n % len(SNAP)]
        n += 1
# every made picture carries ILLUSTRATION (NASA photos, our maps and the painted portraits say what they are themselves)
for bi, b in enumerate(beats):
    for o in list(b['add']):
        img = o.get('img', '') if o.get('k') == 'bgm' else ''
        if not img.startswith(('v5_', 'v5r_', 'v5p_')) or 'musk' in img or 'shotwell' in img: continue
        shot = list(b['add'])
        for c in beats[bi + 1:]:
            if c['para'] != b['para'] or any(x['k'] in ('bgm', 'scene') for x in c['add']): break
            shot += c['add']
        if any(x['k'] == 'illus' for x in shot): continue
        low = any(x.get('pos') in ('bl', 'l', None) and x['k'] in ('big', 'label') or x.get('pos') in ('bl', 'l') or x['k'] in ('ribbon', 'quote', 'chap') for x in shot if x['k'] != 'bgm')
        b['add'].append(dict(k='illus', top=low and not any(x.get('pos') == 'tl' for x in shot)))

# ---------- pictures, fonts, page ----------
used = set()
for b in beats:
    for o in b['add']:
        if o.get('img'): used.add(o['img'])
        used.update(x['img'] for x in (o.get('a'), o.get('b')) if isinstance(x, dict) and x.get('img'))
have = {f.stem for d in ('backgrounds', 'archive') for f in (video / 'visuals' / d).glob('*.jpg')}
missing = sorted(used - have)
if missing and '--draft' not in args:      # a placeholder may never reach a sample or a render (seen 28 Dec 2026: "Picture to come" in sample 3)
    sys.exit(f"V5 BUILD FAIL: {len(missing)} picture(s) missing, would show a placeholder: {', '.join(missing[:30])} (--draft builds a look-only page)")
for b in beats:      # a picture not chosen yet: a marked placeholder, never a borrowed picture
    for i, o in enumerate(b['add']):
        if o.get('k') == 'bgm' and o['img'] in missing:
            b['add'][i] = dict(k='scene', tone='slate'); b['add'].append(dict(k='ph', t=o['img']))
from paths import prep_backgrounds
prep_backgrounds(video, work, only=used - set(missing))
import fonts; fonts.install(work)
html = (open(pathlib.Path(__file__).parent / 'page.html').read().replace('__BEATS__', json.dumps(beats)).replace('__PARAS__', json.dumps(paras))
        .replace('__FACES__', '{}').replace('__LOGO__', '""').replace('__TOTAL__', str(round(TOTAL, 3))))
out = work / ('hook.html' if HOOK else 'page.html'); out.write_text(html)
import glyphs; glyphs.check_file(out)
json.dump(dict(T0=None, TOTAL=TOTAL, beats=len(beats), estimated=estimated, missing=missing), open(work / ('hook_meta.json' if HOOK else 'meta.json'), 'w'))
for w in warn: print('V5 BUILD note:', w)
print(f"v5 {'hook' if HOOK else 'body'} page: {len(beats)} beats, {len(paras)} paragraphs, {TOTAL:.1f} s, {len(used)} pictures, {len(missing)} missing"
      + (' (TIMINGS ESTIMATED: no voice for this script yet)' if estimated else ''))
