#!/usr/bin/env python3
"""CARD-SOURCES and IDS: a card's figure carries its claims row's source, and no picture id has a digit (PILOT_LESSONS 105 and 102; added 20 Dec 2026).

  python3 pipeline/qa/card_sources.py content/<folder> [--quiet]

PL105 (card sources). Every panel (visuals/panels.py: add('name', 'kind', stages, title=, sub=, kick=, items=, ...)) and every chart (visuals/charts.py: the strings its
function draws) that shows a FIGURE is matched to claims.yaml and to its source line:
  * figures: $5.25B, $1,767M, 36%, 3.5x, 34.5 and plain numbers of 100 or more or with decimals; years (1900-2100), plain whole numbers under 100 without a unit (counts), and a day before a month are not figures.
  * a figure's CLAIMS ROWS: rows whose `value` equals it (as dollars, millions, billions, a fraction or a percent, within the rounding the card shows, or 0.6%) or whose
    fact / quote / says holds the same digits. No row at all: FAIL (the number has no ledger row).
  * the SOURCE LINE the viewer sees: the panel's sub / kick plus the src overlay of every spec.py entry that shows the panel or chart.
  * PASS when the line says 'our arithmetic', 'our sum(s)', 'our reading', 'our view' (own rows), or names the document of one of the rows' `source` (424B4 / prospectus,
    10-Q, 8-K, a quarter's release, NASA SP-2014-617, FAA, Texas ... see DOCS). FAIL when it names none of them (a source line written from the topic, not from the row).
    A row whose source has no known document name is not judged (WARN).
PL102 (ids). A panel, chart or cover id with a digit in it (cust345, tl06, nasa06, q3, two2025; the stage suffix _0 of a picture file is not part of the id) is a FAIL:
contract_check NUMBERS reads digits in ids as numbers drawn on screen.
ROW CHOICE (PILOT_LESSONS 111; r35: $7.6B matched Q3 AI sales 7,560 by equal value instead of Starlink's 2024 7,599): of the rows a figure matches, the ones the card owns are preferred: a row whose
`used_in` names the chart or panel ('chart starlink_sales', 'panel x'), or whose id is in the card's own comment (a chart function's def-line comment, '# c68: ...'; a panel's add(...) line comment).
Only when none of those fits does it fall back to matching by value, and it prints WARN CARD-SOURCES (value-only match) naming the row it used.
NOUN (PILOT_LESSONS 235, 31 Dec 2026; "Partly bought: Cavium, $487.1m" was Cavium's SALES and read as its price): a dollar figure in one line with a buying word, or set straight after or
before a name ("Cavium, $487.1m"), whose every row measures sales, profit, a loss or a gain, while nothing drawn with it says which: FAIL. Cure: put the row's own noun on the label. A headline does not count
(that screen's headline said "Sales up"). Not judged: costs, debts, orders and values, where the noun left out does not turn into a price; other wordings; spec.py overlays.
Exit 1 on any FAIL. Limits: a figure with no owned row is matched by value, so a coincidence can give a card a row it does not use (then the check passes on any of the candidates, with the WARN);
a source named in a src overlay that is not drawn on the card's own frames is still counted."""
import ast, pathlib, re, runpy, sys

OWN = re.compile(r'\bour\s+(arithmetic|sums?|reading|view|estimate|calculation|count)\b', re.I)
DOCS = [  # (regex on the row's source text, tag the card must contain, normalised)
    (r'424B4|prospectus', ('424b4', 'prospectus')),
    (r'10-Q', ('10-q', '10q')),
    (r'8-K', ('8-k',)),
    (r'NASA', ('nasa',)),
    (r'FAA', ('faa',)),
    (r'Texas', ('texas',)),
    (r'FINRA', ('finra',)),
]
RELEASE = re.compile(r'\bQ([1-4])\s*(20\d\d)\b[^;,]{0,30}?(release|results|ex99)|(release|results)[^;,]{0,20}?\bQ([1-4])\s*(20\d\d)\b', re.I)
FIG = re.compile(r'(?<![\w.])(\$)?(\d[\d,]*(?:\.\d+)?)\s?(%|bn\b|billion|million|[BMKx]\b)?', re.I)
MONTHS = r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)'

def lit(n):
    """A tolerant literal reader for add(...) arguments: names become their text, anything else unreadable becomes None."""
    if isinstance(n, ast.Constant): return n.value
    if isinstance(n, (ast.Tuple, ast.List)): return [lit(x) for x in n.elts]
    if isinstance(n, ast.Dict): return {lit(k): lit(v) for k, v in zip(n.keys, n.values)}
    if isinstance(n, ast.Name): return n.id
    if isinstance(n, ast.JoinedStr): return ''.join(str(lit(v.value) if isinstance(v, ast.FormattedValue) else lit(v)) for v in n.values)
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
        a, b = lit(n.left), lit(n.right); return a + b if isinstance(a, str) and isinstance(b, str) else None
    return None

def strings(x, skip=()):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in skip: yield from strings(v, skip)
    elif isinstance(x, (list, tuple)):
        for v in x: yield from strings(v, skip)

def panels(video):
    """-> {name: dict(kind, spec, figs_text [str], source_text str)} read from panels.py's add(...) calls."""
    f = pathlib.Path(video) / 'visuals/panels.py'; out = {}
    if not f.exists(): return out
    src_lines = f.read_text().splitlines()
    for n in ast.walk(ast.parse(f.read_text())):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'add' and len(n.args) >= 2:
            name, kind = lit(n.args[0]), lit(n.args[1])
            if not isinstance(name, str): continue
            spec = {k.arg: lit(k.value) for k in n.keywords if k.arg}
            for a, v in zip(('stages',), n.args[2:3]): spec[a] = lit(v)
            src = ' '.join(str(spec.get(k) or '') for k in ('sub', 'kick'))
            cm = ' '.join(l.split('#', 1)[1] for l in src_lines[n.lineno - 1:n.end_lineno] if '#' in l)
            out[name] = dict(kind=kind, spec=spec, comment=cm, texts=list(strings(spec, skip=('sub', 'kick', 'theme', 'stages', 'anchor', 'kind'))), source=src)
    return out

def charts(video):
    """-> {name: dict(texts=[strings the function draws])} for the names in charts.py's CH dict / CH.update(...)."""
    f = pathlib.Path(video) / 'visuals/charts.py'; out = {}
    if not f.exists(): return out
    src_lines = f.read_text().splitlines(); tree = ast.parse(f.read_text()); funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    def add(kws):
        for k in kws:
            fn = k.value.elts[0].id if isinstance(k.value, ast.Tuple) and k.value.elts and isinstance(k.value.elts[0], ast.Name) else k.arg
            node = funcs.get(fn); texts = [c.value for c in ast.walk(node) if isinstance(c, ast.Constant) and isinstance(c.value, str)] if node else []
            cm = src_lines[node.lineno - 1].split('#', 1)[1] if node and '#' in src_lines[node.lineno - 1] else ''
            out[k.arg] = dict(texts=texts, comment=cm)
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CH' for t in n.targets) and isinstance(n.value, ast.Call): add(n.value.keywords)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'update' and isinstance(n.func.value, ast.Name) and n.func.value.id == 'CH': add(n.keywords)
    return out

def owned(name, comment, rows):
    """-> ids of the rows this card owns: used_in names it (chart NAME / panel NAME / NAME), or its own comment holds the id (c68)."""
    ids = set(re.findall(r'\bc\d+\b', comment or ''))
    for r in rows:
        u = r.get('used_in'); u = [u] if isinstance(u, str) else (u or [])
        if any(re.search(r'(^|\s)' + re.escape(name) + r'$', str(x).strip()) for x in u): ids.add(r.get('id'))
    return ids

def figures(text):
    """-> [(token, number, unit, decimals)] figures in a text; years, bare single digits and days before a month are left out."""
    out = []
    for m in FIG.finditer(text):
        dollar, num, unit = m.group(1), m.group(2), (m.group(3) or '').lower()
        raw = num.replace(',', ''); end = m.end()
        try: v = float(raw)
        except ValueError: continue
        if not unit and not dollar:
            if re.fullmatch(r'(19|20)\d\d', raw): continue
            if v < 100 and '.' not in raw: continue          # a plain count (12 flights, 44 launches): not judged
            if re.match(r'\s*' + MONTHS, text[end:end + 6], re.I) or re.search(MONTHS + r'\w*\s*$', text[max(0, m.start() - 6):m.start()], re.I): continue
        if unit in ('billion', 'bn'): unit = 'b'
        if unit == 'million': unit = 'm'
        out.append((m.group(0).strip(), v, unit, len(raw.split('.')[1]) if '.' in raw else 0))
    return out

def rows_for(fig, rows):
    """-> the claims rows whose value or words hold this figure."""
    tok, v, unit, dec = fig; hit = []
    scales = {'b': (1e9,), 'm': (1e6,), 'k': (1e3,), '%': (0.01, 1), 'x': (1,), '': (1, 1e3, 1e6, 1e9, 0.01)}[unit]
    digits = re.sub(r',', '', re.sub(r'[^\d.,]', '', tok)).strip('.')
    for r in rows:
        ok = False; rv = r.get('value')
        try: rv = float(rv)
        except (TypeError, ValueError): rv = None
        if rv is not None:
            for s in scales:
                for cand in (v * s, ):
                    tol = max(0.5 * 10 ** -dec * s, 0.006 * abs(rv)) if s != 0.01 else max(0.5 * 10 ** -dec * 0.01, 0.006 * abs(rv))
                    if abs(abs(rv) - cand) <= tol or (unit == '%' and abs(abs(rv) - v) <= max(0.5 * 10 ** -dec, 0.006 * abs(rv))): ok = True
        if not ok and digits and (len(digits.replace('.', '')) >= 3 or '.' in digits or unit):
            body = re.sub(r'(?<=\d),(?=\d)', '', ' '.join(str(r.get(k) or '') for k in ('fact', 'quote', 'note')) + ' ' + ' '.join(map(str, r.get('says') or [])))
            ok = re.search(r'(?<![\d.])' + re.escape(digits) + r'(?![\d])', body) is not None
        if ok: hit.append(r)
    return hit

MEASURES = {'sales': r'sales|revenues?|takings', 'profit or loss': r'profits?|loss(?:es)?|lost|earnings|income', 'gain': r'gains?|gained'}
DRAWN_AS = {'sales': MEASURES['sales'] + r'|sold|sells?|earn(?:s|ed)|brings? in|brought in', 'profit or loss': MEASURES['profit or loss'] + r'|los(?:es|ing)|operations', 'gain': MEASURES['gain'] + r'|profits?'}
BUYING = re.compile(r'\b(bought|buys?|buying|paid|pays|price[ds]?|acquir\w+|takeovers?|purchase[ds]?)\b', re.I)
NAMED = re.compile(r"(?:^|[\s:(])(?!(?:%s)[a-z]*\b)[A-Z][\w'’&.-]+[,:]\s*(?:about |over |up to )?\$\d|\$[\d.,]+\s?(?:bn|m|billion|million|B|M)?\s*[,:]\s*[A-Z][a-z]" % MONTHS.strip('()').title())

def lost_noun(text, drawn, rows):
    """-> message or None. text: one line on screen; drawn: everything drawn on that picture or card; rows: the claims rows it may use."""
    if '$' not in text or not (BUYING.search(text) or NAMED.search(text)): return None
    for fig in figures(text):
        if '$' not in fig[0]: continue
        cand = rows_for(fig, rows); kinds = []
        for r in cand:
            words = f"{r.get('fact') or ''} {r.get('quote') or ''}"
            kinds.append([k for k, rx in MEASURES.items() if re.search(rf'\b(?:{rx})\b', words, re.I)])
        if not cand or not all(kinds): continue
        if any(re.search(rf'\b(?:{DRAWN_AS[k]})\b', drawn, re.I) for ks in kinds for k in ks): continue
        return f'"{text[:80]}": {fig[0]} is {kinds[0][0]} in row {cand[0].get("id")}, and nothing on the screen says so, so it reads as a price: put the noun on the label (PILOT_LESSONS 235)'
    return None

def doc_tags(source):
    """-> list of tag tuples (one per document the row's source names); [] when it names none we know."""
    tags = [t for rx, t in DOCS if re.search(rx, source or '', re.I)]
    for m in RELEASE.finditer(source or ''):
        q, y = (m.group(1), m.group(2)) if m.group(1) else (m.group(5), m.group(6)); tags.append((f'q{q} {y} release', f'q{q} {y} results'))
    return tags

def names(card_text, tags):
    t = re.sub(r'[^a-z0-9\- ]+', ' ', card_text.lower()); t = re.sub(r'\s+', ' ', t)
    return any(any(x in t for x in tag) for tag in tags)

def entries_using(video):
    """-> {cover or chart name: [(entry index, 'src text of the entry')]} from spec.py."""
    f = pathlib.Path(video) / 'visuals/spec.py'; use = {}
    if not f.exists(): return use
    m = runpy.run_path(str(f)); spec = m.get('SPEC') or m.get('S') or []
    for i, e in enumerate(spec):
        srcs = ' '.join(o.get('t', '') for st in e.get('steps', []) for o in st if isinstance(o, dict) and o.get('k') == 'src')
        found = set(re.findall(r'bg/cv_(\w+?)_\d+\.jpg', ' '.join(str(o.get('big', '')) for st in e.get('steps', []) for o in st if isinstance(o, dict))))
        bg = str(e.get('bg', ''))
        if bg.startswith('ch_'): found.add(re.sub(r'_\d+$', '', bg[3:]))
        for n in found: use.setdefault(n, []).append((i, srcs))
    return use

def check_ids(video, names_):
    return [f'IDS: "{n}" has a digit in its id (PILOT_LESSONS 102): rename it without digits (words only)' for n in sorted(names_) if re.search(r'\d', n)]

def run_scenes(v):
    """visuals/SCENES.yaml: every figure a scene puts on screen (headline, picture text, panel) has a claims row, and the scene's source_line names
    that row's document (or says it is our own sum): the card rule, measured where this film writes its words."""
    import yaml, scene_plan
    cf = v / 'claims.yaml'
    if not cf.exists(): return ['CARD-SOURCES: no claims.yaml, so no figure on screen has a row'], []
    rows = (yaml.safe_load(cf.read_text()) or {}).get('claims') or []
    fails, warns = [], []; judged = 0; on = {}
    for sc_, i, p, extra in scene_plan.pictures(v):
        shown = scene_plan.shown_text(p, extra); on.setdefault(str(sc_.get('scene')), []).extend(shown)
        named = [r for r in rows if r.get('id') in {str(x) for x in p.get('rows') or []}]
        for x in shown:
            m = lost_noun(x, ' '.join(shown), named if any(rows_for(g, named) for g in figures(x)) else rows)
            if m: fails.append(f'{sc_.get("scene")}.{i}: {m}')
    for sc in scene_plan.scenes(v):
        sid = str(sc.get('scene')); line = str(sc.get('source_line') or '')
        texts = [str(sc.get('headline') or '')] + on.get(sid, [])
        figs = []
        for t in texts:
            for f in figures(t):
                if f not in figs: figs.append(f)
        mine = owned('scene ' + sid, '', rows)
        for fig in figs:
            judged += 1
            cand = rows_for(fig, rows)
            if not cand: fails.append(f'{sid}: the figure {fig[0]} has no claims.yaml row'); continue
            cand = [r for r in cand if r.get('id') in mine] or cand
            if OWN.search(line) and any(r.get('kind') == 'own' for r in cand): continue
            tagsets = [doc_tags(r.get('source')) for r in cand if r.get('kind') != 'own' and r.get('source')]
            if any(r.get('kind') == 'own' for r in cand) and all(r.get('kind') == 'own' or not r.get('source') for r in cand):
                fails.append(f'{sid}: {fig[0]} is our own sum (rows {", ".join(r["id"] for r in cand[:3])}) but the source line "{line[:70]}" does not say "our arithmetic"/"our sums"/"our reading"'); continue
            if not tagsets: continue
            if any(tags and names(line, tags) for tags in tagsets): continue
            if not any(tagsets): warns.append(f'{sid}: the source of rows {", ".join(r["id"] for r in cand[:3])} names no document we know; not judged'); continue
            want = sorted({t[0] for tags in tagsets for t in tags})
            fails.append(f'{sid}: {fig[0]} comes from row {", ".join(r["id"] for r in cand[:3])} ({want}), but the source line "{line[:70] or "none"}" names none of them')
    lines = ['FAIL CARD-SOURCES ' + x for x in fails] + ['WARN CARD-SOURCES ' + x for x in warns]
    return fails, lines + [f'CARD-SOURCES: {judged} figure(s) on screen judged in the scene file']


def run(video, quiet=False):
    """-> (fails, lines). A video with no claims.yaml or no panels.py / charts.py has nothing to read: ([], [])."""
    import yaml
    v = pathlib.Path(video); cf = v / 'claims.yaml'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(v): return run_scenes(v)
    if not cf.exists() or not ((v / 'visuals/panels.py').exists() or (v / 'visuals/charts.py').exists()): return [], []
    rows = (yaml.safe_load(cf.read_text()) or {}).get('claims') or []
    P, C, use = panels(v), charts(v), entries_using(v); fails, warns, lines = [], [], []; judged = 0
    allnames = set(P) | set(C) | set(use)
    for sp in v.glob('visuals/spec.py'):
        allnames |= set(re.findall(r"\b(?:CV|PN|CH)\(\s*['\"](\w+)['\"]", ''.join(p.read_text() for p in [sp, *v.glob('visuals/parts/*.py')])))
    fails += check_ids(v, allnames)
    items = [(n, 'panel', P[n]['texts'], P[n]['source'], P[n]['comment']) for n in P] + [(n, 'chart', C[n]['texts'], '', C[n]['comment']) for n in C if n not in P]
    for name, what, texts, own_src, comment in sorted(items):
        mine = owned(name, comment, rows)
        figs = []
        for t in texts:
            for f in figures(t):
                if f not in figs: figs.append(f)
        if not figs: continue
        if name not in use: continue                      # drawn but shown by no picture-plan entry: nothing the viewer sees
        views = use[name]; judged += 1
        fails += [f'{name} ({what}): {m}' for m in (lost_noun(x, ' '.join(texts) + ' ' + own_src, [r for r in rows if r.get('id') in mine] or rows) for x in texts) if m]
        for fig in figs:
            cand = rows_for(fig, rows)
            if not cand: fails.append(f'{name} ({what}): the figure {fig[0]} has no claims.yaml row'); continue
            pref = [r for r in cand if r.get('id') in mine]
            if pref: cand = pref
            else: warns.append(f'{name} ({what}): {fig[0]} has no row owned by this card (used_in / its comment); matched by value only: {", ".join(r["id"] for r in cand[:3])}')
            if all(r.get('kind') == 'own' or not r.get('source') for r in cand) and any(r.get('kind') == 'own' for r in cand): need_own = True
            else: need_own = False
            for i, srcs in views:
                text = own_src + ' ' + srcs; where = f' (entry {i})' if i is not None else ''
                if OWN.search(text) and any(r.get('kind') == 'own' for r in cand): continue
                tagsets = [doc_tags(r.get('source')) for r in cand if r.get('kind') != 'own' and r.get('source')]
                if need_own and not OWN.search(text):
                    fails.append(f'{name} ({what}){where}: {fig[0]} is our own sum (rows {", ".join(r["id"] for r in cand[:3])}) but the source line "{text.strip()[:70]}" does not say "our arithmetic"/"our sums"/"our reading"'); continue
                if not tagsets: continue
                if any(tags and names(text, tags) for tags in tagsets): continue
                if not any(tagsets): warns.append(f'{name}: the source of rows {", ".join(r["id"] for r in cand[:3])} names no document we know; not judged'); continue
                want = sorted({t[0] for tags in tagsets for t in tags})
                fails.append(f'{name} ({what}){where}: {fig[0]} comes from row {", ".join(r["id"] for r in cand[:3])} ({want}), but the source line "{text.strip()[:70] or "none"}" names none of them')
    seen, uniq = set(), []
    for f in fails:
        if f not in seen: seen.add(f); uniq.append(f)
    lines += ['FAIL CARD-SOURCES ' + f for f in uniq] + ([] if quiet else ['WARN CARD-SOURCES (value-only match) ' + w if 'by value only' in w else 'WARN CARD-SOURCES ' + w for w in sorted(set(warns))])
    lines.append(f'CARD-SOURCES: {"FAIL" if uniq else "PASS"}: {judged} panels and charts with figures, {len(uniq)} problems (PILOT_LESSONS 105 and 102)')
    return uniq, lines

def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    fails, lines = run(pos[0], '--quiet' in a); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
