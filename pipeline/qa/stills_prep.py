"""Prepare the picture review (gate 7): estimated timings, sentence-to-overlay MAP and labelled contact sheets.
usage:
  python pipeline/qa/stills_prep.py timings VIDEO_DIR [HOOK_PARAGRAPHS] [WORDS_PER_S=2.6] [--force-estimate]
      the hook count comes from the video's own spec.py / lines.json (no default); an argument must agree with them
      writes estimated VIDEO_DIR/voice/sentences.json and hook_durs.json from voice/lines.json. Use it only on a
      check copy (content/zz-<name>/, git-ignored), never on the real video folder once it has been voiced.
      It refuses when the folder already holds a recorded body voice's timings (voice/body.wav, voice/body_sentences.json,
      or body rows in voice/sentences.json that carry "say"): a check copy of a voiced video keeps the REAL timings
      (copy voice/*.json and skip `timings`). --force-estimate overrides (19 Dec 2026: the SpaceX pictures review r2 pack
      was built on 2.6 words/s estimates, a 924 s body against the recorded 834.7 s, so every hold read ~10% long).
  python pipeline/qa/stills_prep.py sheets VIDEO_DIR WORK_DIR OUT_DIR
      after `render_video.py VIDEO_DIR WORK_DIR --stills`: writes OUT_DIR/map.md (every sentence with the overlay step
      that appears on it), early_NN.jpg and late_NN.jpg (six scenes a sheet, labelled P<paragraph>) and hook.jpg, the
      names pipeline/qa/visual_review_prompt.md expects."""
import json, re, sys, pathlib, importlib.util
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'voice')); from hookcount import hook_count

def recorded(d, H):
    """What in voice folder d shows a recorded body voice (19 Dec 2026): its files, or body rows of sentences.json with "say"."""
    d = pathlib.Path(d); why = [n for n in ('body.wav', 'body_sentences.json') if (d / n).exists()]
    try: old = json.load(open(d / 'sentences.json')) if (d / 'sentences.json').exists() else []
    except (ValueError, OSError): old = []
    if any(isinstance(r, dict) and 'say' in r and r.get('p', -1) >= H for r in old): why.append('sentences.json (body rows with "say")')
    return why

def timings(video, H=None, wps=2.6, force=False):
    d = pathlib.Path(video) / 'voice'; rows = json.load(open(d / 'lines.json'))
    if not rows: sys.exit('STILLS PREP: voice/lines.json has no sentences: run prep_lines.py first')
    H = hook_count(video, rows=rows, override=H)
    why = recorded(d, H)
    if why and not force:
        sys.exit(f"STILLS PREP: {d} already holds a recorded body voice's timings ({', '.join(why)}); estimated timings would "
                 "overwrite them. Use the real voice/sentences.json and hook_durs.json (skip `timings`), or pass --force-estimate.")
    recs, t, hook = [], {'h': 0.0, 'b': 0.0}, []
    for i, r in enumerate(rows):
        dur = round(len(r['say'].split()) / wps, 3); part = 'h' if r['p'] < H else 'b'
        gap = 0.3 if (i + 1 < len(rows) and rows[i + 1]['p'] != r['p']) else 0.12
        recs.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], t0=round(t[part], 3), dur=dur))
        t[part] += dur + gap
        if part == 'h': hook.append(dur + gap)
    json.dump(recs, open(d / 'sentences.json', 'w'), indent=0)
    pd = {}
    for r, x in zip([r for r in rows if r['p'] < H], hook): pd[r['p']] = pd.get(r['p'], 0) + x
    json.dump({'lines': [r['text'] for r in rows if r['p'] < H], 'durs': hook, 'pdurs': [pd[p] for p in sorted(pd)]}, open(d / 'hook_durs.json', 'w'))
    print(f"estimated: hook {t['h']:.1f} s, body {t['b']:.1f} s")

def plain_card(v, words=lambda img: img):
    """(20 Dec 2026, pictures review r13 finding 13) a picture card's 'big' is HTML (an <img> in a cover): the words it shows, never the markup."""
    v = str(v)
    if '<' not in v: return v
    m = re.findall(r'bg/([\w.-]+?)\.jpg', v)
    if m: return 'PICTURE ' + ', '.join(words(x) for x in m)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', v)).strip() or '(picture)'

def sheets(video, work, out):
    video, work, out = map(pathlib.Path, (video, work, out)); out.mkdir(parents=True, exist_ok=True)
    sp = importlib.util.spec_from_file_location('spec', video / 'visuals/spec.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    H, SPEC = m.HOOK_PARAGRAPHS, m.SPEC
    rows = json.load(open(video / 'voice/sentences.json'))
    rec = any('say' in r and r.get('p', -1) >= H for r in rows)       # which timings this map shows (19 Dec 2026)
    lines = ['# MAP: every sentence and the overlays that appear with it (overlays stay up to the end of the paragraph)', '',
             'Timings: ' + ('the RECORDED body voice (voice/sentences.json from the voice round).' if rec else
                            'word-count ESTIMATES (2.6 words a second, `stills_prep.py timings`): every length and hold below is approximate.'), '']
    _PN = {}
    try:      # the words of each information panel (visuals/panels.py), so a picture card prints what is on it
        sys.path.insert(0, str(video / 'visuals')); import panels as _pm, charts as _cm; _pm.load_content(); _PN.update(_pm.PANELS)
    except Exception: pass
    def _words(img):
        mm = re.match(r'(?:cv|ch)_(\w+?)_(\d+)$', img)
        if not mm: return img
        nm, st = mm.group(1), int(mm.group(2))
        if nm not in _PN: return f'chart {nm} stage {st}'
        kind, sp, stages = _PN[nm]; k = len(stages); n = stages[st % k]
        if kind == 'doc': return f"{nm}: {sp.get('head', '')}: {sp.get('quote', '')}"
        if kind == 'table': return f"{nm}: {sp.get('title', '')}"
        its = sp.get('items', [])[:n]; last = its[-1] if its else ()
        return f"{nm}: " + ' / '.join(str(x) for x in list(last)[:3] if isinstance(x, str) and x)
    _plain = lambda v: plain_card(v, _words)
    def label(o): return ' '.join(_plain(o.get(k)) for k in ('k', 't', 'kick', 'big', 'q', 'n', 'a', 'b', 'title') if o.get(k) not in (None, ''))
    for r in rows:
        if r['p'] < H: lines.append(f"HOOK P{r['p']}: {r['text']}"); continue
        st = SPEC[r['p'] - H]['steps']; i = r['s']
        ov = ' | '.join(label(o) for o in st[i]) if i < len(st) else '(no new overlay)'
        hold = ''
        if i >= len(st) and r['dur'] >= 4:
            hold = f'  HOLD? {r["dur"]:.1f} s with no new overlay (P20)'
        elif i < len(st) and not any('frac' in o or 'at' in o for o in st[i]) and (
                r['dur'] >= 9 or (r['dur'] >= 6.5 and r is not rows[-1] and rows[rows.index(r) + 1]['sec'] != r['sec'])):
            # 9+ s anywhere, or 6.5+ s on the last line of a chapter (Albert's 10:19 note: the money machine sat still)
            hold = f'  HOLD? {r["dur"]:.1f} s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)'
        lines.append(f"P{r['p']} S{r['s']}: {r['text']}\n    -> {ov}{hold}")
    (out / 'map.md').write_text('\n'.join(lines))
    print(sum('HOLD?' in l for l in lines), 'HOLD? lines (a sentence of 4+ s with no new overlay) in map.md')
    paras = json.loads(re.search(r', PARAS=(\[.*?\]), FACE=', (work / 'page.html').read_text(), re.S).group(1))
    stills = {float(f.stem[6:]): f for f in (work / 'stills/body').glob('still_*.jpg')}
    if not stills:
        print('no stills in', work / 'stills/body', '(render with --stills for the sheets); map.md written'); return
    font = ImageFont.load_default(size=36) if hasattr(ImageFont, 'load_default') else None
    def sheet(items, name):
        W, Hh = 640, 360; img = Image.new('RGB', (W * 3, Hh * 2), 'white')
        for k, (lab, f) in enumerate(items):
            im = Image.open(f).resize((W, Hh)); img.paste(im, ((k % 3) * W, (k // 3) * Hh))
            ImageDraw.Draw(img).text(((k % 3) * W + 10, (k // 3) * Hh + 8), lab, fill='red', font=font, stroke_width=3, stroke_fill='white')
        img.save(out / name, quality=88)
    for which, f in (('early', .35), ('late', .9)):
        items = []
        for j, p in enumerate(paras):
            t = round(p['t0'] + (p['t1'] - p['t0']) * f, 2)
            near = min(stills, key=lambda x: abs(x - t)); items.append((f'P{H + j}', stills[near]))
        for n in range(0, len(items), 6): sheet(items[n:n + 6], f'{which}_{n // 6:02d}.jpg')
    hk = sorted((work / 'stills/hook').glob('still_*.jpg'), key=lambda f: float(f.stem[6:]))
    sheet([(f'hook {f.stem[6:]}s', f) for f in hk][:6], 'hook.jpg')
    print('sheets and map in', out)

if __name__ == '__main__':
    a = sys.argv[1:]
    force = '--force-estimate' in a; a = [x for x in a if x != '--force-estimate']
    if a and a[0] == 'timings': timings(a[1], *(int(a[2]),) if len(a) > 2 else (), *(float(a[3]),) if len(a) > 3 else (), force=force)
    elif a and a[0] == 'sheets': sheets(a[1], a[2], a[3])
    else: print(__doc__)
