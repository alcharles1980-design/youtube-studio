#!/usr/bin/env python3
"""SCENE-FACTS: three checks of a film built from visuals/SCENES.yaml (29 Dec 2026; evals/INBOX.md i594, i633, i634, i636, i626; learning/PROBLEMS.md P109). A video without
the file is not touched. FAIL for videos dated 2026-12-21 or later, WARN before (quote_ground.strict).

  python3 pipeline/qa/scene_facts.py content/<folder>

  SCENE-VALUES  a figure drawn on a chart, ring or sum is that of the ledger row it names, with the same sign (rounded as it is shown; a panel names no rows: any row will do);
                bars and rings are drawn to the scale of their labels; a sum works out with the signs the page draws
  SCENE-FACTS   on the built page, the source line over a made picture (credit ILLUSTRATION or PAINTED PORTRAIT) starts "Facts:", so nobody reads it as a photo credit
  SCENE-VOICE   the plan against the voice as it is now: `from_words` and `arrives_on` are spoken in their paragraph; WARN: a picture more than LATE_S s off its own words
                because the ones beside it are too short, and a normal picture over its limit. plan_gate.py runs it before the pictures pack"""
import html, itertools, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

LATE_S = 1.0
MULT = {'k': 1e3, 'thousand': 1e3, 'm': 1e6, 'million': 1e6, 'bn': 1e9, 'b': 1e9, 'billion': 1e9, 'tn': 1e12, 'trillion': 1e12, '\u00a2': 0.01}
FIGURE = re.compile(r'^[^\w+\-\u2212$\u00a3\u20ac]*(?P<hedge>(?:(?:up to|about|around|roughly|nearly|almost|over|under|more than|less than)\s+)*)(?P<s1>[+\-\u2212]?)\s*(?P<cur>[$\u00a3\u20ac]?)\s*(?P<s2>[+\-\u2212]?)\s*'
                    r'(?P<n>\d[\d,]*(?:\.\d+)?)\s*(?P<unit>%|percent|\u00a2|(?:bn|billion|tn|trillion|million|thousand|[mkb])\b)?(?P<rest>[^\d]*)$', re.I)
OP = re.compile(r'^\s*([=\u2248\u00d7+\-\u2212<>\u2192]|x(?=\s*\d))\s*(?=\S)', re.I)
DOWN = re.compile(r"\b(loss(?:es)?|lost|los(?:e|es|ing)|costs?|short(?:fall)?|gap|deficit|fell|fall(?:s|en)?|down|dropp?(?:ed|s)?|shrank|shrunk|cut|fewer|less|lower|below|minus|negative|declined?|decreased?|spent|burn(?:t|ed)?)\b", re.I)
UP = re.compile(r'\b(profits?|earn(?:s|ed|ings)?|gains?|made)\b', re.I)
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
plain = lambda t: html.unescape(str(t or '')).strip()


class Fig:
    """One figure as it is drawn. x: signed; half: how far its shown digits leave it open; sign: '+', '-' or '' (none drawn); unit '$', '%', '\u00a2' or ''."""
    def __init__(self, x, half, sign, unit): self.x, self.half, self.sign, self.unit = x, half, sign, unit


def figure(text):
    """"About $4.9bn" -> 4.9e9, open by 0.05e9. A round number said with "about", "nearly", "over" or "+" is open by 6 percent, as in the spoken words (contract_check's
    rounding); a plain count is exact. None for words, dates, two numbers, or a count of something named ("5 years")."""
    m = FIGURE.match(plain(text))
    if not m: return None
    n = m['n'].replace(',', ''); unit = (m['unit'] or '').lower(); cur = bool(m['cur']); k = MULT.get(unit, 1)
    if not unit and not cur and re.search(r'[a-z]{2,}', m['rest'], re.I): return None
    hedged = bool(m['hedge']) or m['rest'].strip().startswith('+'); half = 0.5 * 10 ** -(len(n.split('.')[1]) if '.' in n else 0) * k if unit or cur or '.' in n or hedged else 0
    x = float(n) * k; sign = (m['s1'] or m['s2']).replace('\u2212', '-')
    if hedged and '.' not in n and n.endswith('0'): half = max(half, 0.06 * x)
    return Fig(-x if sign == '-' else x, half, sign, '\u00a2' if unit == '\u00a2' else '$' if cur else '%' if unit in ('%', 'percent') else '')


def graphics(video):
    """-> dicts (key, kind, items, words, split) of every full-frame chart, ring, timeline and sum, and of every bar, share and sum panel drawn over a picture.
    item: text (the figure as shown), label, value (what the bar or ring is drawn from), claims (None: a panel names no rows), op (the sign the page draws before a term)."""
    import scene_plan
    G = scene_plan._graphics_file(video); ops = {plain(k): v for k, v in (G.get('ops') or {}).items()}; splits = {plain(k): v for k, v in (G.get('split') or {}).items()}
    item = lambda text, label='', value=None, claims=None, op=None: dict(text=plain(text), label=plain(label), value=value, claims=claims, op=op)
    rows = lambda g, name: [x for x in g.get(name) or [] if isinstance(x, dict)]
    ids = lambda x: re.findall(r'c\d+', str(x.get('claim') or ''))
    for sc, i, pic, extra in scene_plan.pictures(video):
        key = f'{sc.get("scene")}.{i}'; g = pic.get('graphic') if isinstance(pic.get('graphic'), dict) else {}
        words = ' '.join(plain(x) for x in (g.get('title'), sc.get('headline'), (pic.get('text') or {}).get('words')))
        if pic.get('layout') in (None, 'photo'): g = {}      # not drawn: the panel is
        for name, show, value in (('bars', 'shown', 'value'), ('rings', 'shown', 'share')):
            if rows(g, name): yield dict(key=key, kind=name, words=words, split=None, items=[item(x.get(show), x.get('label'), x.get(value), ids(x)) for x in rows(g, name)])
        if rows(g, 'points'): yield dict(key=key, kind='points', words=words, split=None, items=[item(x.get('what'), x.get('when'), None, ids(x)) for x in rows(g, 'points')])
        T = rows(g, 'terms')
        if T:
            o = g.get('ops') or ops.get(plain(T[0].get('big'))) or []
            yield dict(key=key, kind='sum', words=words, split=splits.get(plain(T[0].get('big'))), items=[item(x.get('big'), x.get('small'), None, ids(x), plain(o[n]) if len(o) == len(T) else None) for n, x in enumerate(T)])
        p = (extra or {}).get('panel') or {}; words = f'{plain(p.get("title"))} {words}'; its = [x for x in p.get('items') or [] if isinstance(x, list) and x]
        if p.get('mode') == 'sum': yield dict(key=key, kind='sum', words=words, split=None, items=[item(x[0], x[1] if len(x) > 1 else '') for x in its])
        if p.get('mode') == 'bars': yield dict(key=key, kind='bars', words=words, split=None, items=[item(x[2], x[0], x[1]) for x in its if len(x) > 2])
        if p.get('mode') == 'share': yield dict(key=key, kind='rings', words=words, split=None, items=[item(p.get('big'), p.get('sub'), p.get('share'))])


class Ledger:
    def __init__(self, video):
        import quote_ground
        self.rows = {str(c.get('id')): c for c in quote_ground.rows_of(video)}; self.told = {}
        for i, c in self.rows.items():
            t = ' '.join([str(c.get('quote') or c.get('fact') or '')] + re.findall(r'"([^"]+)"', str(c.get('note') or ''))); own = c.get('value')
            # "(3,295)" and "-3.295" in a filing are losses; "2025-26" is not. "6.4 billion" says its own scale; a bare number has the scale its row's value is written in, else any
            found = []
            for m in re.finditer(r'(\()?(?:(?<![\w)])([-\u2212])\s?\$?)?(\d[\d,]*(?:\.\d+)?)(\))?(?:\s?(bn|billion|million|m|trillion|tn|thousand)\b)?', t, re.I):
                if m[3].strip(','): found.append((float(m[3].replace(',', '')) * (-1 if m[1] and m[4] or m[2] else 1), MULT.get((m[5] or '').lower())))
            scale = [k for k in (1, 1e3, 1e6, 1e9) if num(own) and own and any(u is None and abs(abs(x) * k - abs(own)) <= 0.001 * abs(own) for x, u in found)]
            self.told[i] = [(x * k, bool(u or scale)) for x, u in found for k in ([u] if u else scale or (1, 1e3, 1e6, 1e9))]      # (the figure, is its scale known)

    def value(self, i): v = self.rows.get(i, {}).get('value'); return v if num(v) else None


def fits(f, y): return any(abs(abs(f.x) - abs(z)) <= f.half * 1.02 + 1e-9 * max(1, abs(z)) for z in ([y, y * 100] if f.unit == '%' else [y, y / 100] if f.unit == '\u00a2' else [y]))


def sign_fault(f, y, it, words, facts):
    """'' or how the drawn sign goes against the row's. An unsigned figure of a loss needs a word that says so; a row may hold a loss as a plain number when its own words say it."""
    if f.sign == '+' and y < 0: return 'drawn with a plus, but it is a minus figure'
    if f.sign == '-' and y > 0 and not DOWN.search(facts): return 'drawn with a minus, but it is a plus figure'
    if not f.sign and y < 0 and it['op'] not in ('-', '\u2212') and (UP.search(it['label']) and not DOWN.search(it['label']) or not DOWN.search(f'{it["label"]} {words}')): return 'a minus figure drawn with no minus and no word that says loss, cost or fall'
    return ''


def row_check(it, f, words, L):
    """-> (fault, note) of one drawn figure against the ledger rows it names; a panel names none, so any row of the ledger will do."""
    ids = it['claims']; panel = ids is None; ids = list(L.rows) if panel else ids
    lost = [i for i in ids if i not in L.rows]
    if lost: return f'names {", ".join(lost)}, which the ledger does not have', ''
    if not ids: return f'"{it["text"]}" names no ledger row', ''
    facts = lambda i: f'{L.rows[i].get("fact")} {L.rows[i].get("quote")}'
    vals = [(L.value(i), facts(i)) for i in ids if L.value(i) is not None]
    if not panel and len(vals) > 1: vals.append((sum(v for v, _ in vals), ' '.join(t for _, t in vals)))
    faults = []
    for y, t in vals:
        if fits(f, y):
            bad = sign_fault(f, y, it, words, t)
            if not bad: return '', ''
            faults.append(bad)
    for i in ids:
        for y, sure in L.told[i]:
            if (sure or not panel) and fits(f, y):
                bad = sign_fault(f, y, it, words, facts(i))
                if not bad: return '', '' if panel or L.value(i) is None else f'"{it["text"]}" is not the value of its row {i} ({L.value(i):,}) but another figure in the row\'s words: is it the right one?'
                faults.append(bad)
    if faults: return f'"{it["text"]}" ({it["label"][:30]}) is {faults[0]} in {"the ledger" if panel else ", ".join(ids)}', ''
    return f'shows "{it["text"]}", ' + ('and no ledger row holds it' if panel else f'its row {", ".join(ids)} holds {", ".join(f"{v:,}" for v, _ in vals) or "no such figure"}'), ''


def share_of(text):
    """"1 in 8", "2/3" -> the share; None otherwise."""
    m = re.search(r'\b(\d+)\s*(?:in|of|/|out of)\s*(\d+)\b', plain(text)); return int(m[1]) / int(m[2]) if m and int(m[2]) else None


def scale_faults(g):
    """A bar or ring is drawn from its value and read by its label: all labels of one chart must be its values on ONE scale, with the same sign."""
    got = [(it, figure(it['text'])) for it in g['items'] if num(it['value'])]; bad = []
    for it, _ in got:
        s = share_of(it['text'])
        if g['kind'] == 'rings' and s is not None and abs(s - it['value']) > 0.02: bad.append(f'"{it["text"]}" is drawn as {it["value"]:.0%}')
    if g['kind'] == 'rings' and any(it['value'] < 0 or it['value'] > 1 for it, _ in got): bad.append('a ring is drawn from a share that is not between 0 and 1')
    got = [(it, f) for it, f in got if f]
    if not got: return bad
    def off(k): return [it for it, f in got if abs((abs(f.x) if it['value'] >= 0 and not f.sign or it['value'] < 0 and not f.sign else f.x) - (it['value'] if f.sign else abs(it['value'])) * k) > f.half * 1.02 + 1e-6 * abs(f.x)]
    worst = min((off(k) for k in ([100] if g['kind'] == 'rings' else [1, 100, 0.01, 1e3, 1e6, 1e9, 1e12])), key=len)
    return bad + [f'"{it["text"]}" ({it["label"][:30]}) is drawn from the value {it["value"]:g}: not to scale with its label' for it in worst]


def sum_faults(g):
    """The signs the page draws (ops, or a sign before the figure) worked out from left to right."""
    T = []
    for n, it in enumerate(g['items']):
        op, text = it['op'], it['text']
        if op is None:
            m = OP.match(text)
            if m and (m[1] in '=\u2248\u00d7<>\u2192xX' or re.match(r'\s*[+\-\u2212]\s', text)): op, text = m[1], text[m.end():]
        T.append((None if op is None else op.strip().replace('\u2212', '-').replace('\u2248', '=').replace('x', '\u00d7'), figure(text), it))
    say = 'the sum on screen does not work out: ' + ' '.join(it['text'] if it['op'] is None else f'{it["op"]} {it["text"]}'.strip() for _, _, it in T); bad = []
    for n, (o, f, it) in enumerate(T):
        if n and f and (o == '+' and f.sign == '-' or o == '-' and f.sign == '+'): bad.append(f'"{it["text"]}" stands after a {o}: the page drops its own sign')
    figs = [(o, f, it) for o, f, it in T if f]; units = {f.unit for _, f, _ in figs if f.unit}
    if len(units) > 1: return bad
    if any(o is not None for o, _, _ in T):
        run = None; room = 0.0; joined = 0
        for n, (o, f, it) in enumerate(T):
            if n and o in ('<', '>') and f and run is not None and not (abs(run) > abs(f.x) if o == '>' else abs(run) < abs(f.x)): bad.append(say)
            if o == '=':
                if run is not None and f and joined and (abs(run - f.x) > (room + f.half) * 1.02 + 1e-9 and not (run < 0 and not f.sign and DOWN.search(it['label']) and abs(-run - f.x) <= (room + f.half) * 1.02)): bad.append(say)
                run, room, joined = (f.x, f.half, 0) if f else (None, 0.0, 0); continue
            if n == 0 or run is None or not f or o in ('', '\u2192', '<', '>'):
                keep = n == 0 or o in ('', '\u2192', '<', '>', None)      # a term in words breaks the sum: what follows cannot be worked out
                run, room, joined = (f.x, f.half, 0) if f and keep else (None, 0.0, 0); continue
            joined += 1
            if o == '\u00d7': room = abs(run) * f.half + abs(f.x) * room; run *= f.x
            else: run += f.x if o is None else -abs(f.x) if o == '-' else abs(f.x); room += f.half
    elif len(figs) >= 3:
        *parts, (_, total, last) = figs; room = (total.half + sum(f.half for _, f, _ in parts)) * 1.02 + 1e-9
        if any(f.sign for _, f, _ in parts): ok = abs(sum(f.x for _, f, _ in parts) - total.x) <= room or not total.sign and DOWN.search(last['label']) and abs(sum(f.x for _, f, _ in parts) + total.x) <= room
        else: ok = any(abs(sum(s * f.x for s, (_, f, _) in zip(signs, parts)) - total.x) <= room for signs in itertools.product((1, -1), repeat=len(parts)))      # no sign is drawn: any reading that works
        if not ok: bad.append(say)
    return list(dict.fromkeys(bad))


def split_faults(g, L):
    """A sum drawn as one bar that splits (graphics.yaml split): its total is a ledger figure and each part is its row's share of it."""
    sp = g['split']; total = figure(sp.get('total')); parts = [p for p in sp.get('parts') or [] if num(p)]; bad = []
    if not total or not parts: return []
    f, _ = row_check(dict(text=plain(sp.get('total')), label=plain(sp.get('total_label')), claims=None, op=None), total, g['words'], L)
    if f: bad.append(f)
    if abs(sum(parts) - 1) > 0.011: bad.append(f'the split bar\'s parts add up to {sum(parts):.0%}')
    for p, it in zip(parts, g['items']):
        v = [abs(L.value(i)) for i in it['claims'] or [] if L.value(i) is not None]
        if v and not any(abs(p - y / abs(total.x)) <= 0.015 for y in v): bad.append(f'the split bar gives "{it["label"]}" {p:.0%} of {plain(sp.get("total"))}, its row {v[0] / abs(total.x):.0%}')
    return bad


def values(video):
    """-> (fails, warns, info)."""
    L = Ledger(video); bad, notes = [], []; n = 0
    import ledger_drawn, scene_plan
    for sc, i, pic, _ in scene_plan.pictures(video):      # a ledger graphic's finished words, read back against its rows: value, sign, unit, date
        if pic.get('ledger'):
            bad += [f'{sc.get("scene")}.{i}: {x}' for x in ledger_drawn.faults(L.rows, pic['ledger'], *ledger_drawn.planned(pic['graphic'], pic['ledger']))]
            notes += [f'{sc.get("scene")}.{i}: {x}' for x in ledger_drawn.hedges(L.rows, pic['graphic'], pic['ledger'])]
    for g in graphics(video):
        tell = lambda rows, out=bad: out.extend(f'{g["key"]}: {x}' for x in rows if x)
        for it in g['items']:
            op = OP.match(it['text']) if it['op'] is None and g['kind'] == 'sum' else None
            f = figure(it['text'][op.end():] if op and op[1] in '=\u2248\u00d7xX' else it['text'])
            if not f or op and op[1] in '\u00d7xX' or it['claims'] is None and g['kind'] == 'sum' and not f.unit: continue      # "times 12" is a count of months, not a figure of the ledger
            n += 1; fault, note = row_check(it, f, g['words'], L); tell([fault]); tell([note], notes)
        if g['kind'] in ('bars', 'rings'): tell(scale_faults(g))
        if g['kind'] == 'sum': tell(split_faults(g, L) if g['split'] else sum_faults(g))
    notes += word_amounts(video, L)
    return bad, notes, f'{n} drawn figures agree with their ledger rows, signs too; charts to scale, sums worked out'


AMOUNT = re.compile(r'(?:(?:about|around|nearly|almost|over|more than|up to)\s+)*[+\-\u2212]?\$\d[\d,]*(?:\.\d+)?(?:\s?(?:bn|billion|million|m|trillion|tn)\b)?|\d[\d,]*(?:\.\d+)?\s?(?:%|percent)|\d[\d,]*(?:\.\d+)? (?:billion|million|trillion)', re.I)


def word_amounts(video, L):
    """Money and percentages in headlines and picture texts, which name no row: some row holds the amount, size and sign included. A list to read (WARN)."""
    import scene_plan
    for sc, i, pic, _ in scene_plan.pictures(video):
        t = pic.get('text') or {}
        for text in ([sc.get('headline')] if i == 0 else []) + ([t.get('words')] if t.get('type') != 'quote' and not t.get('who') else []):
            for m in AMOUNT.finditer(plain(text)):
                f = figure(m[0]); fault = row_check(dict(text=m[0], label=plain(text), claims=None, op=None), f, '', L)[0] if f else ''
                if fault: yield f'{sc.get("scene")}.{i}: "{plain(text)[:60]}": {fault}'


def facts_lines(video):
    """-> (fails, warns, info or None). The quiet line at the end of the film (SCENES.yaml `end: line`, P32) says how the pictures were made: it is no source line."""
    import scene_plan, yaml
    from scene_check import MADE
    d = yaml.safe_load((pathlib.Path(video) / scene_plan.FILE).read_text()); last = plain(((d.get('end') if isinstance(d, dict) else None) or {}).get('line'))
    made = {f'{sc.get("scene")}.{i}' for sc, i, pic, _ in scene_plan.pictures(video) if str(pic.get('credit') or '').startswith(MADE) and pic.get('layout') in (None, 'photo')}
    pages = scene_plan.built_pages(video); bad = []; n = 0
    for _, beats, _ in pages:
        for b in beats:
            for el in b.get('add', []):
                t = plain(el.get('t'))
                if str(b.get('id')) in made and el.get('k') == 'src' and not el.get('cr') and not (last and t == last):
                    n += 1
                    if not t.startswith('Facts:'): bad.append(f'{b["id"]}: the source line over a made picture reads as a photo credit: "{t[:60]}" (start it "Facts:")')
    return bad, [], f'{n} source lines over made pictures start "Facts:"' if pages else None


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
        try: bad, warns, info = (fn or voice)(video)
        except Exception as e: add(lvl, f'{label}: could not run ({type(e).__name__}: {str(e)[:100]})'); continue
        for level, rows in ((lvl, bad), ('WARN', warns)):
            for x in rows[:8]: add(level, f'{label}: {x}')
            if len(rows) > 8: add(level, f'{label}: and {len(rows) - 8} more: python3 pipeline/qa/scene_facts.py content/{pathlib.Path(video).name}')
        if not bad and info: add('PASS', f'{label}: {info}')


if __name__ == '__main__':
    if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_dir(): sys.exit(__doc__)
    import scene_plan
    v = pathlib.Path(sys.argv[1]); out = []
    if not scene_plan.has(v): print(f'SCENE-FACTS: {v.name} has no {scene_plan.FILE}: nothing to check'); sys.exit(0)
    for label, fn in (('SCENE-VALUES', values), ('SCENE-FACTS', facts_lines), ('SCENE-VOICE', voice)):
        f, w, info = fn(v); out += [('FAIL', f'{label}: {x}') for x in f] + [('WARN', f'{label}: {x}') for x in w]; print(f'{label}: {info or "no built page yet"}' if not f else f'{label}: {len(f)} FAIL')
    for l, m in out: print(l, '', m)
    print(f'SCENE-FACTS: {sum(l == "FAIL" for l, _ in out)} FAIL, {sum(l == "WARN" for l, _ in out)} WARN'); sys.exit(1 if any(l == 'FAIL' for l, _ in out) else 0)
