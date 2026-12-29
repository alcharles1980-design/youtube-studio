#!/usr/bin/env python3
"""SCENE-FACTS: three checks of a film built from visuals/SCENES.yaml (29 Dec 2026; evals/INBOX.md i594, i633, i634, i636, i626; learning/PROBLEMS.md P109). A video without
the file is not touched. FAIL for videos dated 2026-12-21 or later, WARN before (quote_ground.strict).

  python3 pipeline/qa/scene_facts.py content/<folder>

  SCENE-VALUES  a figure drawn on a full-frame chart or sum is the value of the ledger row it names (rounded as it is shown); and the last figure of a sum follows from the
                others by adding and taking away (or by multiplying, when a term starts with a times sign), within their rounding
  SCENE-FACTS   on the built page, the source line over a made picture (credit ILLUSTRATION or PAINTED PORTRAIT) starts "Facts:", so nobody reads it as a photo credit
  SCENE-VOICE   the plan against the voice as it is now: `from_words` and `arrives_on` are spoken in their paragraph; WARN: a picture more than LATE_S s off its own words
                because the ones beside it are too short, and a normal picture over its limit. plan_gate.py runs it before the pictures pack"""
import html, itertools, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

LATE_S = 1.0
MULT = {'k': 1e3, 'thousand': 1e3, 'm': 1e6, 'million': 1e6, 'bn': 1e9, 'b': 1e9, 'billion': 1e9, 'tn': 1e12, 'trillion': 1e12}
FIGURE = re.compile(r'^\W*?(?:about|around|up to about|up to|nearly|almost|over|more than|=|\u00d7|x(?=\s?\d))?\s*([+\-\u2212]?)\s*([$\u00a3\u20ac]?)\s*([+\-\u2212]?)\s*(\d[\d,]*(?:\.\d+)?)\s*(%|percent|bn|billion|tn|trillion|million|thousand|[mkb]\b)?[^\d]*$', re.I)


def figure(text):
    """"About $4.9bn" -> (4.9e9, 0.05e9, '$'): the number, half its last shown digit, its unit ('$', '%', ''). None for words, dates and lines with two numbers."""
    m = FIGURE.match(html.unescape(str(text)).strip())
    if not m: return None
    n = m.group(4).replace(',', ''); unit = (m.group(5) or '').lower(); k = MULT.get(unit, 1)
    half = 0.5 * 10 ** -(len(n.split('.')[1]) if '.' in n else 0) * k if unit or '.' in n or m.group(2) else 0      # a plain count is exact
    return (-1 if (m.group(1) or m.group(3)) in ('-', '\u2212') else 1) * float(n) * k, half, '$' if m.group(2) else '%' if unit in ('%', 'percent') else ''


def graphics(video):
    """-> [(key, kind, [(shown text, claim ids)])] of every full-frame chart, ring and sum, and of every sum panel drawn over a picture."""
    import scene_plan
    for sc, i, pic, extra in scene_plan.pictures(video):
        key = f'{sc.get("scene")}.{i}'; g = pic.get('graphic') if isinstance(pic.get('graphic'), dict) else {}
        for name, show in (('bars', 'shown'), ('rings', 'shown'), ('terms', 'big')):
            rows = [x for x in g.get(name) or [] if isinstance(x, dict)]
            if rows: yield key, 'sum' if name == 'terms' else name, [(str(x.get(show) or ''), re.findall(r'c\d+', str(x.get('claim') or ''))) for x in rows]
        panel = (extra or {}).get('panel') or {}
        if panel.get('mode') == 'sum': yield key, 'sum', [(str(x[0]), []) for x in panel.get('items') or [] if x]


def values(video):
    import quote_ground
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool); ledger = {}; words = {}; bad = []; n = 0
    for c in quote_ground.rows_of(video): ledger[str(c.get('id'))] = c.get('value'); words[str(c.get('id'))] = ' '.join([str(c.get('quote') or c.get('fact') or '')] + re.findall(r'"([^"]+)"', str(c.get('note') or '')))
    def written(i):      # a row often holds more than its one value: every figure in the source's words it keeps (our own rows have none: their fact), in thousands, millions or billions
        found = [float(m.replace(',', '')) for m in re.findall(r'\d[\d,]*(?:\.\d+)?', words.get(i, '')) if m.strip(',')]; own = ledger.get(i)
        scale = [k for k in (1, 1e3, 1e6, 1e9) if num(own) and own and any(abs(x * k - abs(own)) <= 0.001 * abs(own) for x in found)]      # the scale its own value is written in, when it is
        return [x * k for x in found for k in scale or (1, 1e3, 1e6, 1e9)]
    for key, kind, items in graphics(video):
        figs = [(t, figure(t)) for t, _ in items]
        for t, ids in items:
            f = figure(t); held = [ledger[i] for i in ids if num(ledger.get(i))]
            if not f or not held or not f[2] and re.search(r'\d\W*[a-z]{2,}', t, re.I): continue      # "About 5 years" beside a money row is not that row's figure
            n += 1; x, half, unit = f; near = lambda y: any(abs(abs(x) - abs(z)) <= half * 1.02 + 1e-9 for z in ((y, y * 100) if unit == '%' else (y,)))
            if not (any(near(y) for y in held) or len(held) > 1 and near(sum(held)) or any(near(y) for i in ids for y in written(i))): bad.append(f'{key}: shows "{t}", its row {", ".join(ids)} holds {", ".join(f"{y:,}" for y in held)}')
        got = [f for _, f in figs if f]
        if kind != 'sum' or len(got) < 3 or len({u for _, _, u in got if u}) > 1: continue
        n += 1; *parts, (total, half, _) = got; room = half + sum(h for _, h, _ in parts)
        if any(re.match(r'\s*[\u00d7x]\s*\d', html.unescape(t)) for t, _ in items):
            made = math.prod(x for x, _, _ in parts); room = half + sum(abs(made / x) * h for x, h, _ in parts if x)
            ok = abs(made - total) <= room * 1.02
        else: ok = any(abs(sum(s * abs(x) for s, (x, _, _) in zip(signs, parts)) - abs(total)) <= room * 1.02 for signs in itertools.product((1, -1), repeat=len(parts)))
        if not ok: bad.append(f'{key}: the sum on screen does not work out: {" | ".join(t for t, f in figs if f)}')
    return bad, f'{n} drawn figures and sums agree with their ledger rows'


def facts_lines(video):
    import scene_plan
    from scene_check import MADE
    made = {f'{sc.get("scene")}.{i}' for sc, i, pic, _ in scene_plan.pictures(video) if str(pic.get('credit') or '').startswith(MADE) and pic.get('layout') in (None, 'photo')}
    pages = scene_plan.built_pages(video); bad = []; n = 0
    for _, beats, _ in pages:
        for b in beats:
            for el in b.get('add', []):
                if str(b.get('id')) in made and el.get('k') == 'src' and not el.get('cr'):
                    n += 1
                    if not str(el.get('t') or '').startswith('Facts:'): bad.append(f'{b["id"]}: the source line over a made picture reads as a photo credit: "{str(el.get("t"))[:60]}" (start it "Facts:")')
    return bad, f'{n} source lines over made pictures start "Facts:"' if pages else None


def voice(video):
    """-> (fails, warns, info)."""
    import scene_plan
    v = pathlib.Path(video); norm = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower()); said = {}
    for r in scene_plan.lines(v): said.setdefault(r['p'], []).extend(w for w in map(norm, r['text'].split()) if w)
    if not said: return [], [], 'no voice lines yet: not measured'
    spoken = lambda p, phrase: (lambda w: bool(w) and any(said.get(p, [])[i:i + len(w)] == w for i in range(len(said.get(p, [])))))([x for x in map(norm, str(phrase).split()) if x])
    pics = scene_plan.pictures(v); fails, warns = [], []; keys = [f'{sc.get("scene")}.{i}' for sc, i, _, _ in pics]
    for key, (sc, _, pic, _) in zip(keys, pics):
        for name, phrase in (('from_words', pic.get('from_words')), ('arrives_on', (pic.get('text') or {}).get('arrives_on'))):
            if phrase and not spoken(sc.get('paragraph'), phrase): fails.append(f'{key}: {name} "{phrase}" is not spoken in paragraph {sc.get("paragraph")}')
    asked = []; starts, end, _ = scene_plan.times(v, asked=asked)
    if not asked or starts[0] is None: return fails, warns, 'the voice has no word times yet: times not measured'
    import scene_limits
    top = scene_limits.limits()['picture_max_s']; until = starts[1:] + [end]
    for n, key in enumerate(keys):
        off = starts[n] - asked[n]
        if n and abs(off) > LATE_S: warns.append(f'{key} comes {abs(off):.1f} s {"after" if off > 0 else "before"} its words')
        if pics[n][2].get('layout') in (None, 'photo') and n + 1 < len(keys) and until[n] - starts[n] > top + 0.05: warns.append(f'{key} stays {until[n] - starts[n]:.1f} s (a normal picture: at most {top:g})')
    return fails, warns, f'{len(keys)} pictures timed on the voice as it is now'


def run_voice(video):
    """for plan_gate.py: (fails, warns, info)."""
    import scene_plan
    if not scene_plan.has(video): return [], [], 'SCENE-VOICE: no scene file'
    f, w, i = voice(video); lab = lambda x: [f'SCENE-VOICE: {l}' for l in x]
    return lab(f), lab(w), f'SCENE-VOICE: {i}'


def check(video, add):
    """for contract_check.py."""
    import quote_ground, scene_plan
    if not scene_plan.has(video): return
    lvl = 'FAIL' if quote_ground.strict(video) else 'WARN'
    for label, fn in (('SCENE-VALUES', values), ('SCENE-FACTS', facts_lines), ('SCENE-VOICE', None)):
        try: bad, warns, info = voice(video) if fn is None else (lambda r: (r[0], [], r[1]))(fn(video))
        except Exception as e: add(lvl, f'{label}: could not run ({type(e).__name__}: {str(e)[:100]})'); continue
        for level, rows in ((lvl, bad), ('WARN', warns)):
            for x in rows[:8]: add(level, f'{label}: {x}')
            if len(rows) > 8: add(level, f'{label}: and {len(rows) - 8} more: python3 pipeline/qa/scene_facts.py content/{pathlib.Path(video).name}')
        if not bad and info: add('PASS', f'{label}: {info}')


if __name__ == '__main__':
    if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_dir(): sys.exit(__doc__)
    v = pathlib.Path(sys.argv[1]); out = [('FAIL', 'SCENE-VALUES: ' + x) for x in values(v)[0]] + [('FAIL', 'SCENE-FACTS: ' + x) for x in facts_lines(v)[0]]
    f, w, i = voice(v); out += [('FAIL', 'SCENE-VOICE: ' + x) for x in f] + [('WARN', 'SCENE-VOICE: ' + x) for x in w]
    for l, m in out: print(l, '', m)
    print(f'SCENE-FACTS: {sum(l == "FAIL" for l, _ in out)} FAIL, {sum(l == "WARN" for l, _ in out)} WARN; {i}'); sys.exit(1 if any(l == 'FAIL' for l, _ in out) else 0)
