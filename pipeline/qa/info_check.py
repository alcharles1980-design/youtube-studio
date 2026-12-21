"""INFO-CHECK (PILOT_LESSONS 89, RULES R15; added 19 Dec 2026): something to read on every screen, and no blank document pages.

Albert, 19 Dec 2026, on the SpaceX full video v1: screens at 2:14 and 2:19 were "blank text pages" (code-drawn document pages of grey placeholder
lines), and drawn scenes with nothing to read; "the NVIDIA video presentation style was much better". Eight pictures rounds passed them because no
rule asked for something to read on every screen. This check reads visuals/spec.py the way build.py does (one entry per body paragraph, one step per
sentence, an overlay with 'frac' appearing that far into its sentence) and replays what is on screen, moment by moment.

usage: python3 pipeline/qa/info_check.py content/<folder> [--quiet] [--no-pace]        (exit 1 on any FAIL)
  FAIL EMPTY   nothing readable on screen for more than EMPTY_S (1.0 s). Readable = a chart picture, a card with words, tag, quote, stamp with words,
               kin, name card, note, blocks, bars and the other scene kinds. A drawn background (a scene, plain paper), a drawn-scene cover, the
               source line and the Analyst's face are not readable.
  FAIL THIN    for more than THIN_S (4.5 s) the only things on screen add up to THIN_WORDS (4) words or fewer (one short kin over a drawn scene).
  FAIL DOCPAGE a document page (a chart/plate function in visuals/charts.py that draws grey placeholder lines and has no words beyond its header
               and kicker, e.g. doc() and p31_note1()) is on screen, as a background or a cover. A page shown as a document carries the words
               that matter from it (a quote, a figure, a highlighted line), never grey lines alone.
  WARN PACE    a paragraph changes the picture fewer times a minute than PACE_FRAC (0.6) of the NVIDIA full video's median paragraph (computed from
               content/2026-12-14-nvidia-jensen-huang with the same count), plus the whole-video figure. Pace is judged in full by pace_check.py.
What it cannot do: read pixels. A chart picture counts as readable because charts.py draws a title and labels on every one; whether the numbers
in it are right and explained is the pictures review's and the cold review's job. Test: tests/test_info_check.py."""
import json, pathlib, re, runpy, sys
from statistics import median

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EMPTY_S, THIN_S, THIN_WORDS, PACE_FRAC = 1.0, 4.5, 4, 0.6
BENCH = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
TEXT_KEYS = ('t', 'big', 'kick', 'q', 'n', 'a', 'b', 'v', 'label', 'good', 'bad', 'title', 'next', 'items', 'journal', 'rest', 'txt')
SINGLE = ('quote', 'kin', 'name', 'note')        # one slot each in the engine; a new one replaces the old
IMG_RE = re.compile(r'bg/([A-Za-z0-9_]+)\.jpg')


def mmss(t):
    t = max(0, int(round(t))); return f'{t // 60}:{t % 60:02d}'


def words_of(o):
    out = []
    def walk(x, k=None):
        if isinstance(x, str):
            if k in TEXT_KEYS: out.append(re.sub(r'<[^>]*>', ' ', x))
        elif isinstance(x, dict):
            for kk, vv in x.items(): walk(vv, kk)
        elif isinstance(x, (list, tuple)):
            for vv in x: walk(vv, k)
    walk(o)
    return len(' '.join(out).split())


def grey_pages(folder):
    """-> set of chart/plate function names in visuals/charts.py that draw grey placeholder lines and have no words beyond header and kicker."""
    f = pathlib.Path(folder) / 'visuals/charts.py'
    if not f.exists(): return set()
    src = f.read_text(); out = set()
    for m in re.finditer(r'^def (\w+)\(.*?(?=^def |\Z)', src, re.S | re.M):
        body = m.group(0)
        if re.search(r'fill=\(222,\s*220,\s*214\)', body) and body.count('txt(') <= 4: out.add(m.group(1))
    return out


def image_of(o):
    """-> ('chart'|'scene'|'doc', name) for a cover card or a chart background; None when the overlay is no picture."""
    return None


def classify_image(name, grey):
    """name = a file stem (cv_doc_2, ch_cots_0, dragon_b). -> 'doc' (grey placeholder page), 'chart' (words drawn) or 'scene' (nothing to read)."""
    if name.startswith('chart_'): return 'chart'      # NVIDIA's whole-page chart backgrounds
    m = re.match(r'(?:cv|ch)_(.+)_\d+$', name)
    if not m: return 'scene'
    return 'doc' if m.group(1) in grey else 'chart'


def sentences(folder, spec):
    """-> {paragraph index in spec: [(t0, dur)]} on the body clock, and the offset to video time."""
    rows = json.loads((pathlib.Path(folder) / 'voice/sentences.json').read_text())
    hook = spec.get('HOOK_PARAGRAPHS', 0)
    by = {}
    for r in rows:
        if r['p'] >= hook: by.setdefault(r['p'] - hook, []).append((r['t0'], r['dur']))
    t_first = min((r['t0'] for r in rows if r['p'] == hook), default=0)
    off = 0.0
    try:
        sys.path.insert(0, str(HERE)); import review_pack
        tl = review_pack.timeline(pathlib.Path(folder)); off = tl[[r['p'] for r in tl].index(hook)]['t0'] - t_first
    except (SystemExit, Exception): off = 0.0
    return by, off


def replay(entry, sents, grey):
    """-> (list of (t_start, t_end, words, readable) segments, docpage events [(t, name)], change count). Times on the body clock."""
    bg = str(entry.get('bg', 'paper')); steps = entry.get('steps') or []
    bgkind = classify_image(bg, grey) if bg.startswith(('ch_', 'chart_')) else 'scene'
    ev = []
    for i, step in enumerate(steps):
        if i >= len(sents): break
        t0, dur = sents[i]
        for o in step:
            if isinstance(o, dict): ev.append((t0 + (o.get('frac') or 0) * dur, i, o))
    ev.sort(key=lambda e: (e[0], e[1]))
    t_start = sents[0][0]; t_end = sents[-1][0] + sents[-1][1]
    cards, stamps, single, other, tags = [], [], {}, {}, []
    docs, segs = [], []
    if bgkind == 'doc': docs.append((t_start, bg))

    def state():
        w, readable = 0, False
        if bgkind == 'chart': readable = True; w += 99
        for c in cards:
            if c[0] == 'img':
                if c[1] == 'chart': readable = True; w += 99
            elif c[0] == 'txt': readable = True; w += c[1]
        for s in stamps: readable = readable or s > 0; w += s
        for s in single.values(): readable = readable or s > 0; w += s
        for s in other.values(): readable = readable or s > 0; w += s
        for s in tags: readable = readable or s > 0; w += s
        return w, readable
    cur = t_start; changes = 0
    groups = []
    for t, i, o in ev:
        if groups and abs(groups[-1][0] - t) < 1e-6: groups[-1][1].append(o)
        else: groups.append((t, [o]))
    changes = len(groups)
    for t, objs in groups:
        w, r = state(); segs.append((cur, t, w, r)) if t > cur else None; cur = max(cur, t)
        for o in objs:
            k = o.get('k')
            if k in ('src', 'face'): continue
            if k == 'card':
                im = IMG_RE.search(str(o.get('big', '')))
                if im:
                    kind = classify_image(im.group(1), grey); cards.append(('img', kind))
                    if kind == 'doc': docs.append((t, im.group(1)))
                else:
                    wc = words_of(o) if (o.get('x', 0) < 2900 and (str(o.get('big', '')).strip() or str(o.get('kick', '')).strip())) else 0
                    cards.append(('txt', wc) if wc else ('off', 0))
                cards = cards[-3:]
            elif k == 'stamp':
                stamps.append(words_of(o) if o.get('x', 0) < 2900 else 0); stamps = stamps[-2:]
            elif k in SINGLE: single[k] = words_of(o)
            elif k == 'tag': tags.append(words_of(o))
            else: other[k] = words_of(o) or 3
    w, r = state(); segs.append((cur, t_end, w, r))
    return segs, docs, changes, (t_start, t_end)


def analyse(folder, spec, grey=None):
    """-> list of (level, code, video-or-body time, message) and per-paragraph change rates [(para, changes per minute)]."""
    grey = grey_pages(folder) if grey is None else grey
    by, off = sentences(folder, spec)
    S = spec.get('SPEC', []); res, rates = [], []
    for k, e in enumerate(S):
        sents = by.get(k)
        if not sents: continue
        segs, docs, changes, (a, b) = replay(e, sents, grey)
        tag = f'p{k + spec.get("HOOK_PARAGRAPHS", 0)}'
        for t, name in docs:
            res.append(('FAIL', 'DOCPAGE', t + off, f'{tag}: the document page "{name}" is on screen with grey placeholder lines and no words beyond its header: show the words that matter from it (a quote, a figure, a highlighted line)'))
        # merge neighbouring segments of the same kind into runs
        run = None
        for (s0, s1, w, r) in segs + [(b, b, 99, True)]:
            kind = 'empty' if not r else ('thin' if w <= THIN_WORDS else 'ok')
            if run and run[0] == kind and abs(run[2] - s0) < 1e-6: run = (kind, run[1], s1)
            else:
                if run and run[0] == 'empty' and run[2] - run[1] > EMPTY_S:
                    res.append(('FAIL', 'EMPTY', run[1] + off, f'{tag}: nothing to read on screen for {run[2] - run[1]:.1f} s ({mmss(run[1] + off)}-{mmss(run[2] + off)}): add a card, tag, chart or quote'))
                if run and run[0] == 'thin' and run[2] - run[1] > THIN_S:
                    res.append(('FAIL', 'THIN', run[1] + off, f'{tag}: only a few words ({THIN_WORDS} or fewer) to read for {run[2] - run[1]:.1f} s ({mmss(run[1] + off)}-{mmss(run[2] + off)}): add a figure, chart or card'))
                run = (kind, s0, s1)
        rates.append((k + spec.get('HOOK_PARAGRAPHS', 0), changes / max((b - a) / 60, 1e-6), a + off))
    return res, rates


def bench_median():
    f = BENCH / 'visuals/spec.py'
    if not f.exists() or not (BENCH / 'voice/sentences.json').exists(): return None
    spec = runpy.run_path(str(f))
    _, rates = analyse(BENCH, spec)
    return median(r for _, r, _ in rates) if rates else None


def main(folder, quiet=False, pace=True):
    v = pathlib.Path(folder).resolve(); f = v / 'visuals/spec.py'
    if not f.exists() or not (v / 'voice/sentences.json').exists():
        print('INFO-CHECK: no visuals/spec.py or voice/sentences.json yet: nothing to read'); return 0
    spec = runpy.run_path(str(f))
    res, rates = analyse(v, spec)
    if pace and v != BENCH.resolve():
        med = bench_median()
        if med:
            low = [(p, r, t) for p, r, t in rates if r < PACE_FRAC * med]
            whole = median(r for _, r, _ in rates) if rates else 0
            for p, r, t in low[:15]: res.append(('WARN', 'PACE', t, f'p{p}: {r:.0f} picture changes a minute against the NVIDIA median {med:.0f} (below {PACE_FRAC:.0%} of it)'))
            if len(low) > 15: res.append(('WARN', 'PACE', 0, f'and {len(low) - 15} more paragraphs below {PACE_FRAC:.0%} of the NVIDIA median'))
            res.append(('INFO', 'PACE', 0, f'median paragraph {whole:.0f} changes a minute; NVIDIA median {med:.0f}'))
    for lvl, code, t, msg in sorted(res, key=lambda r: (r[0] != 'FAIL', r[0] != 'WARN', r[2])):
        print(f'{lvl:4}  INFO-CHECK {code} {mmss(t) if t else "":>5}  {msg}')
    fails = sum(r[0] == 'FAIL' for r in res); warns = sum(r[0] == 'WARN' for r in res)
    if not quiet or fails: print(f'INFO-CHECK: {fails} FAIL, {warns} WARN ({len(rates)} body paragraphs read)')
    return fails


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: print(__doc__); sys.exit(2)
    sys.exit(1 if main(a[0], '--quiet' in sys.argv, '--no-pace' not in sys.argv) else 0)
