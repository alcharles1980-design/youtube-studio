#!/usr/bin/env python3
"""ledger_drawn.py: what a ledger graphic DRAWS, read back against its claims.yaml rows: value, sign, unit and date (pictures review 1, P1 and P2, 30 Dec 2026).

A separate reading on purpose: it parses the drawn words itself and shares no formatting code with pipeline/render/graphics/graphics.py, so a fault there or in the scene
builder is caught and not repeated. Used on the finished words of the scene file (scene_facts.py), and on the built page (the scene builder and scene_drawn.py)."""
import datetime, html, re

NUMBER = re.compile(r'^(?:About )?(-)?(\$)?(\d[\d,]*(?:\.(\d+))?)(tn|bn|m(?![a-z])|%|x(?![a-z]))?(.*)$', re.S)
SCALE = {'tn': 1e12, 'bn': 1e9, 'm': 1e6}
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')
DATE_FIELD = {'quote': 'said_on', 'timeline': 'happened_on'}
# where a built page's graphic element keeps each part's drawn words
ELEMENT = dict(gsum=('items', 0), gchart=('items', 2), grings=('items', 1), gline=('items', 0), glist=('items', 1))


def figure_fault(text, row):
    """'' or how the drawn figure differs from the row"""
    v, unit = row.get('value'), str(row.get('unit') or '')
    if isinstance(v, bool) or not isinstance(v, (int, float)): return 'its row has no numeric value'
    m = NUMBER.match(text.strip())
    if not m: return 'no figure can be read'
    minus, cur, n, places, tag, rest = m.groups(); tag = tag or ''; rest = rest.strip()
    if bool(minus) != (v < 0): return 'the row is a minus figure and it is drawn without a minus' if v < 0 else 'drawn with a minus and the row is not negative'
    percent = unit in ('fraction', 'share') or unit == 'percent' or unit.startswith('percent ')
    if (tag == '%') != percent or (tag == 'x') != (unit == 'times') or bool(cur) != bool(re.match(r'USD(?![\w])(?!.* per )', unit)): return f'the unit drawn is not the row\'s ({unit!r})'
    want = unit[3:].strip() if cur else str(row.get('screen_unit') or '').strip() if percent else '' if unit == 'times' else unit
    if rest != want: return f'drawn with "{rest}" where the row\'s unit needs "{want}"'
    scale = SCALE.get(tag, 1); shown = float(n.replace(',', '')) * scale; true = abs(v) * (100 if unit in ('fraction', 'share') else 1)
    if abs(shown - true) > 0.5 * 10 ** -len(places or '') * scale * 1.000001: return f'the row holds {v!r} {unit}'
    return ''


def date_fault(text, row, field):
    """'' or how the drawn date differs from the row's `field` (YYYY, YYYY-MM or YYYY-MM-DD): never finer than the row holds"""
    m = re.match(r'(\d{4})(?:-(\d\d)(?:-(\d\d))?)?$', str(row.get(field) or ''))
    if not m: return f'the row has no `{field}`'
    y, mo, d = m.groups(); forms = [y]
    if mo: forms.append(f'{MONTHS[int(mo) - 1]} {y}')
    if d: forms.append(f'{int(d)} {MONTHS[int(mo) - 1]} {y}')
    return '' if text.strip() in forms else f'the row\'s `{field}` is {row.get(field)}'


def faults(rows, design, claims, drawn):
    """claims: the row id of each part; drawn: the words drawn for each part, in the same order -> [fault lines]"""
    if len(claims) != len(drawn): return [f'{len(drawn)} parts are drawn and the graphic names {len(claims)} rows']
    out = []
    for i, text in zip(claims, drawn):
        r = rows.get(str(i)); text = html.unescape(str(text))
        if r is None: out.append(f'row {i} is not in claims.yaml'); continue
        if design == 'quote':
            why = date_fault(text.rsplit(', ', 1)[-1], r, 'said_on')
            if not why and not str(r.get('quote') or ''): why = 'the row has no quote'
        elif design == 'timeline': why = date_fault(text, r, 'happened_on')
        else: why = figure_fault(text.split(': ')[-1] if design == 'ranked' else text, r)
        if why: out.append(f'"{text}" (row {i}): {why}')
    return out


HEDGES = r'(over|about|up to|at least|nearly|more than)'


def hedges(rows, graphic, design):
    """-> [warnings]: the row says "over", "up to" ... right before this figure and neither the figure nor its label does (pictures review 2, Q2; advice, never a block)"""
    if design in ('quote', 'timeline'): return []
    key, field = dict(number=('terms', 'big'), flow=('terms', 'big'), compare=('bars', 'shown'), share=('rings', 'shown'), ranked=('list', 'text'))[design]
    out = []
    for x in graphic.get(key) or []:
        r = rows.get(str(x.get('claim'))) or {}; drawn = str(x.get(field) or ''); n = re.search(r'\d[\d,]*(?:\.\d+)?', drawn.split(': ')[-1])
        if not n: continue
        n = n[0].replace(',', '')
        said = ' '.join(str(r.get(k) or '') for k in ('fact', 'quote')) + ' ' + ' '.join(map(str, r.get('says') or []))
        m = re.search(rf'\b{HEDGES}\s+(?:US\s?)?\$?{re.escape(n)}(?!\.?\d)', re.sub(r'(?<=\d),(?=\d)', '', said), re.I)
        screen = ' '.join(str(x.get(k) or '') for k in (field, 'label', 'small', 'what')).lower()
        if m and m[1].lower() not in screen: out.append(f'"{drawn}": row {x.get("claim")} says "{m[1].lower()}" before {n} and the screen does not; put it in the label (or `about: true`)')
    return out


def planned(graphic, design):
    """(claims, drawn words) of a scene file's finished ledger graphic"""
    if design == 'quote': return [graphic.get('claim')], [graphic.get('by')]
    key, field = dict(number=('terms', 'big'), flow=('terms', 'big'), compare=('bars', 'shown'), share=('rings', 'shown'), timeline=('points', 'when'), ranked=('list', 'text'))[design]
    return [x.get('claim') for x in graphic.get(key) or []], [x.get(field) for x in graphic.get(key) or []]


def built(rows, design, graphic, elements):
    """the built page's elements of one picture -> [fault lines]; also the quoted words themselves and the arc of a ring"""
    claims = planned(graphic, design)[0]
    els = [e for e in elements if e.get('k') in (*ELEMENT, 'gshare', 'gquote')]
    if len(els) != 1: return [f'{len(els)} graphics are drawn where the scene file gives one']
    e = els[0]
    if e['k'] == 'gquote':
        r = rows.get(str(claims[0])) or {}; q = html.unescape(str(e.get('q')))
        return faults(rows, design, claims, [e.get('by')]) + ([] if q and q in str(r.get('quote') or '') else [f'"{q[:60]}" is not in the quote of row {claims[0]}'])
    if e['k'] == 'gshare':
        r = rows.get(str(claims[0])) or {}; v = r.get('value'); part = v if r.get('unit') in ('fraction', 'share') else v / 100 if isinstance(v, (int, float)) else None
        arc = [] if isinstance(part, (int, float)) and abs(part - e.get('share', -1)) < 1e-9 else [f'the ring is drawn from {e.get("share")!r} and row {claims[0]} holds {v!r}']
        return faults(rows, design, claims, [e.get('big')]) + arc
    name, at = ELEMENT[e['k']]
    return faults(rows, design, claims, [x[at] for x in e.get(name) or []])


def rows_of(video):
    import pathlib, yaml
    d = yaml.safe_load((pathlib.Path(video) / 'claims.yaml').read_text())
    return {str(r['id']): r for r in (d.get('claims') if isinstance(d, dict) else d) or []}
