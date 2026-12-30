#!/usr/bin/env python3
"""graphics.py: the v6 chart and number designs, each FILLED FROM claims.yaml row ids, so the figure, its unit, its date and its source label cannot be mistyped (29 Dec 2026).

  python3 pipeline/render/graphics/graphics.py check content/<folder> visuals/graphics_ledger.yaml      every entry built or refused, all refusals together
  python3 pipeline/render/graphics/graphics.py build content/<folder> visuals/graphics_ledger.yaml --out DIR    DIR/graphics.json (overlay dicts) + DIR/<key>.html (a still of each)

The yaml: {graphics: {<key>: {design: ..., ...}}}. Designs and their fields (every `id` is a claims.yaml row id):
  number    id, label                                   one large figure
  compare   bars: [{id, label}, {id, label}]            two bars to one scale; the two rows must have one unit
  share     id, label                                   a ring; the row is a fraction, share or percent
  timeline  points: [{id, words, state?, precision?}]   dates from the rows' as_of (precision: day | month (default) | year); state: on | ok | x
  ranked    items: [{id, label}] (2 to 6)               largest first, one unit
  flow      steps: [{id, label, sign?}] (2 to 4)        money from step to step; sign: + - = > (an arrow)
  quote     id, by, words?                              the row's own `quote`; `words` must be a part of it, letter for letter
Common: title?. Free text (title, label, words, by) may hold a number only if a row the graphic cites holds it. The source line is made from the rows: `screen_source` on a
row if it has one, else the document name at the start of `source`; a row of our own arithmetic says so. graphics.js beside this file draws them (the v6 builder's page
already holds the same functions, so graphics.json's dicts go straight into its beats)."""
import datetime, html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOX = [160, 190, 1600, 720]
COLOURS = ('yellow', 'cyan', 'lime', 'orange')
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')
SIGNS = {'+': '+', '-': '&minus;', '=': '=', '>': '&rarr;'}


class Refused(Exception):
    pass


def ledger(video):
    """-> {id: row} of claims.yaml"""
    import yaml
    d = yaml.safe_load((pathlib.Path(video) / 'claims.yaml').read_text())
    return {str(r['id']): r for r in (d.get('claims') if isinstance(d, dict) else d) or []}


def row(rows, i):
    if str(i) not in rows: raise Refused(f'{i!r} is not a row of claims.yaml')
    return rows[str(i)]


def trim(x, places): return f'{x:,.{places}f}'.rstrip('0').rstrip('.') if places else f'{x:,.0f}'


def figure(r, places=None):
    """the row's value and unit as the screen writes them; places (0 to 2) only rounds, to match the voice"""
    if places is not None and places not in (0, 1, 2): raise Refused(f'places {places!r} is not 0, 1 or 2')
    p = lambda default: default if places is None else places
    v, unit = r.get('value'), str(r.get('unit') or '')
    if isinstance(v, bool) or not isinstance(v, (int, float)): raise Refused(f'row {r["id"]} has no numeric value')
    sign, a = ('-' if v < 0 else ''), abs(v)
    money = re.match(r'USD(?![\w])(?!.* per )(.*)$', unit)
    if money:
        for size, tag in ((1e12, 'tn'), (1e9, 'bn'), (1e6, 'm')):
            if a >= size: s = f'${trim(a / size, p(1 if a / size >= 10 else 2))}{tag}'; break
        else: s = f'${trim(a, 0 if a == int(a) else 2)}'
        return sign + s + money[1]
    if unit in ('fraction', 'share'): return f'{sign}{trim(a * 100, p(0 if a >= 0.1 else 1))}%'
    if unit == 'percent' or unit.startswith('percent '): return f'{sign}{trim(a, p(1))}%'
    if unit == 'times': return f'{sign}{trim(a, p(1))}x'
    if not unit: raise Refused(f'row {r["id"]} has a value and no unit')
    if a >= 1e9: return f'{sign}{trim(a / 1e9, 2)}bn {unit}'
    if a >= 1e6: return f'{sign}{trim(a / 1e6, 2)}m {unit}'
    return f'{sign}{trim(a, 0 if a == int(a) else 2)} {unit}'


def date(r, precision='month'):
    try: d = datetime.date.fromisoformat(str(r.get('as_of'))[:10])
    except ValueError: raise Refused(f'row {r["id"]} has no as_of date')
    if precision == 'year': return str(d.year)
    if precision == 'month': return f'{MONTHS[d.month - 1]} {d.year}'
    if precision == 'day': return f'{d.day} {MONTHS[d.month - 1]} {d.year}'
    raise Refused(f'precision {precision!r} is not day, month or year')


def source_of(r):
    if r.get('screen_source'): return str(r['screen_source']).strip().rstrip('.')
    if r.get('kind') == 'own' and not r.get('source'): return 'our arithmetic'
    s = re.split(r';|, (?=accession\b|page\b|p\. ?\d)', str(r.get('source') or ''))[0].strip().rstrip('.')
    if not s or len(s) > 130: raise Refused(f'row {r["id"]}: no short source label can be made from its `source`; add `screen_source:` to the row')
    return s


def numbers(text): return {n.replace(',', '') for n in re.findall(r'\d[\d,]*(?:\.\d+)?', str(text))}


def free(text, cited, what):
    """free text, refused when it holds a number no cited row holds"""
    s = str(text or '').strip()
    have = set()
    for r in cited: have |= numbers(' '.join(str(r.get(k) or '') for k in ('fact', 'quote', 'as_of'))) | numbers(' '.join(map(str, r.get('says') or [])))
    bad = sorted(numbers(s) - have)
    if bad: raise Refused(f'{what} {s!r}: the number {", ".join(bad)} is in none of the cited rows ({", ".join(str(r["id"]) for r in cited)})')
    return html.escape(s, quote=False)


def one_unit(cited):
    units = {str(r.get('unit')) for r in cited}
    if len(units) > 1: raise Refused(f'rows {", ".join(str(r["id"]) for r in cited)} have different units ({", ".join(sorted(units))}): they cannot share one scale')


def build(rows, spec, box=None):
    """one entry -> [the design's overlay dict, the source line's]"""
    d = spec.get('design'); box = box or BOX
    lists = dict(compare=('bars', 2, 2), timeline=('points', 2, 6), ranked=('items', 2, 6), flow=('steps', 2, 4))
    if d in lists:
        field, lo, hi = lists[d]; items = spec.get(field)
        if not isinstance(items, list) or not lo <= len(items) <= hi: raise Refused(f'{d} takes `{field}:` with {lo} to {hi} entries')
        cited = [row(rows, x.get('id')) for x in items]
    elif d in ('number', 'share', 'quote'): items = []; cited = [row(rows, spec.get('id'))]
    else: raise Refused(f'design {d!r} is not one of number, compare, share, timeline, ranked, flow, quote')
    need = lambda x, k: x.get(k) or _refuse(f'{d}: every entry needs `{k}`')
    title = free(spec.get('title'), cited, 'title'); o = dict(box=box, title=title)
    if d == 'number': o.update(k='gsum', items=[[figure(cited[0], spec.get('places')), free(need(spec, 'label'), cited, 'label'), 'yellow']])
    elif d == 'compare':
        one_unit(cited)
        o.update(k='gchart', items=[[free(need(x, 'label'), cited, 'label'), r['value'], figure(r, x.get('places')), COLOURS[n]] for n, (x, r) in enumerate(zip(items, cited))])
    elif d == 'share':
        r = cited[0]; u = str(r.get('unit') or ''); v = r.get('value')
        part = v if u in ('fraction', 'share') else v / 100 if u.split(' ')[0] == 'percent' and isinstance(v, (int, float)) else None
        if not isinstance(part, (int, float)) or not 0 <= part <= 1: raise Refused(f'share: row {r["id"]} ({v!r} {u!r}) is not a part of a whole')
        o.update(k='gshare', share=part, big=('About ' if spec.get('about') else '') + figure(r, spec.get('places')), sub=free(need(spec, 'label'), cited, 'label'), col='yellow')
    elif d == 'timeline':
        days = [str(r.get('as_of')) for r in cited]
        if days != sorted(days): raise Refused('timeline: the points are not in date order (' + ', '.join(days) + ')')
        if any(x.get('state') not in (None, 'on', 'ok', 'x') for x in items): raise Refused('timeline: state is on, ok or x')
        o.update(k='gline', items=[[date(r, x.get('precision', 'month')), free(need(x, 'words'), cited, 'words'), x.get('state') or ''] for x, r in zip(items, cited)])
    elif d == 'ranked':
        one_unit(cited); order = sorted(zip(items, cited), key=lambda p: (figure(p[1]) and -p[1]['value']))      # figure() first: a row with no number is refused, not a TypeError
        o.update(k='glist', items=[[str(n), f'{free(need(x, "label"), cited, "label")}: {figure(r, x.get("places"))}'] for n, (x, r) in enumerate(order, 1)])
    elif d == 'flow':
        out = []
        for n, (x, r) in enumerate(zip(items, cited)):
            sign = x.get('sign') or ('>' if n else '')
            if sign and sign not in SIGNS: raise Refused(f'flow: sign {sign!r} is not one of {" ".join(SIGNS)}')
            out.append([figure(r, x.get('places')), free(need(x, 'label'), cited, 'label'), COLOURS[n], None, SIGNS.get(sign, '')])
        o.update(k='gsum', items=out)
    else:
        r = cited[0]; whole = str(r.get('quote') or '').strip(); words = str(spec.get('words') or whole).strip()
        if not whole or words not in whole: raise Refused(f'quote: row {r["id"]} has no `quote`, or `words` is not a part of it letter for letter')
        by = free(need(spec, 'by'), cited, 'by')
        o.update(k='gquote', q=html.escape(words, quote=False), by=f'{by}, {date(r)}')
    labels = list(dict.fromkeys(source_of(r) for r in cited))
    return [o, dict(k='src', t=html.escape('Facts: ' + '; '.join(labels) + '.', quote=False))]


def _refuse(why): raise Refused(why)


SCENE_LAYOUT = dict(number='sum', compare='chart', share='chart', timeline='timeline', ranked='list', flow='sum', quote='quote')


def scene_graphic(rows, spec):
    """one ledger entry -> (picture layout, the graphic in the scene file's own form, so the builder and every check read the finished words, the source label)"""
    o, src = build(rows, spec); d = spec['design']; plain = html.unescape
    on = lambda x: x.get('on', x.get(True))      # YAML 1.1 reads a bare `on:` key as True
    def part(x, **kw):
        kw.update(claim=str(x.get('id')))
        if on(x): kw['on'] = on(x)
        return kw
    g = {'title': plain(o['title'])} if o.get('title') else {}
    if d == 'number': g['terms'] = [part(spec, big=o['items'][0][0], small=plain(o['items'][0][1]), colour='yellow')]
    elif d == 'compare': g['bars'] = [part(x, label=plain(i[0]), value=i[1], shown=i[2], colour=i[3]) for x, i in zip(spec['bars'], o['items'])]
    elif d == 'share': g['rings'] = [part(spec, share=o['share'], shown=o['big'], label=plain(o['sub']), colour='yellow')]
    elif d == 'timeline': g['points'] = [part(x, when=i[0], what=plain(i[1]), **({'state': i[2]} if i[2] else {})) for x, i in zip(spec['points'], o['items'])]
    elif d == 'ranked':
        order = sorted(spec['items'], key=lambda x: -rows[str(x['id'])]['value'])
        g['list'] = [part(x, n=i[0], text=plain(i[1])) for x, i in zip(order, o['items'])]
    elif d == 'flow':
        g['terms'] = [part(x, big=i[0], small=plain(i[1]), colour=i[2]) for x, i in zip(spec['steps'], o['items'])]
        g['ops'] = [i[4] for i in o['items']]
    else: g.update(part(spec, quote=plain(o['q']), by=plain(o['by'])))
    return SCENE_LAYOUT[d], g, plain(src['t'])


def expand(scenes, video):
    """every picture whose `graphic:` names a `design` is replaced, in place, by the finished graphic of its claims.yaml rows; a scene with no source line gets theirs.
    -> scenes. Raises Refused naming the picture; a file with no `design` is left alone and claims.yaml is not read."""
    rows = None
    for s in scenes:
        labels = []
        for i, p in enumerate(s.get('pictures') or []):
            spec = p.get('graphic') if isinstance(p, dict) else None
            if not isinstance(spec, dict) or 'design' not in spec: continue
            try:
                if rows is None: rows = ledger(video)
                p['layout'], p['graphic'], label = scene_graphic(rows, spec)
            except Refused as e: raise Refused(f'{s.get("scene")}.{i}: {e}')
            except (OSError, AttributeError, TypeError, KeyError, ValueError) as e: raise Refused(f'{s.get("scene")}.{i}: the graphic cannot be built ({type(e).__name__}: {str(e)[:100]})')
            p['ledger'] = spec['design']; labels.append(label[len('Facts: '):].rstrip('.'))
        if labels and not s.get('source_line'): s['source_line'] = 'Facts: ' + '; '.join(dict.fromkeys(labels)) + '.'
    return scenes


def build_all(video, specs):
    """-> ({key: [overlays]}, [refusals])"""
    return build_all_from(ledger(video), specs)


def build_all_from(rows, specs):
    out, bad = {}, []
    for key, spec in specs.items():
        try: out[key] = build(rows, spec or {})
        except Refused as e: bad.append(f'{key}: {e}')
        except (AttributeError, TypeError, KeyError) as e: bad.append(f'{key}: the entry is not in the form above ({type(e).__name__}: {e})')
    return out, bad


def page(overlays, at=4.0, background='#05070d', fonts='fonts'):
    """a still page of one graphic at `at` seconds"""
    css = ("html,body{margin:0;width:1920px;height:1080px;overflow:hidden;font-family:Inter;color:#fff}*{box-sizing:border-box;margin:0;padding:0;text-wrap:balance}"
           f"@font-face{{font-family:'AntonT';src:url({fonts}/Anton-Regular.ttf);ascent-override:101%;descent-override:6%;line-gap-override:0%}}"
           ".a{font-family:AntonT,Anton,sans-serif;text-transform:uppercase;line-height:1.14;letter-spacing:.5px}.abs{position:absolute}")
    data = json.dumps(overlays).replace('</', '<\\/')
    return (f'<!doctype html><meta charset="utf-8"><link href="{fonts}/fonts.css" rel="stylesheet"><style>{css}body{{background:{background}}}</style><div id="fx"></div>\n'
            f'<script>\n{(HERE / "graphics.js").read_text()}\ndocument.getElementById("fx").innerHTML={data}.map(o=>O[o.k](o,{float(at)})).join("");\n</script>\n')


def main(a):
    if len(a) < 3 or a[0] not in ('check', 'build') or (a[0] == 'build' and '--out' not in a): sys.exit(__doc__)
    import yaml
    video = pathlib.Path(a[1]).resolve(); f = pathlib.Path(a[2]); f = f if f.exists() else video / a[2]
    specs = (yaml.safe_load(f.read_text()) or {}).get('graphics') or {}
    if not specs: print(f'REFUSED: {f} holds no `graphics:`'); return 1
    out, bad = build_all(video, specs)
    for line in bad: print('FAIL ', line)
    print(f'{len(out)} graphics built, {len(bad)} refused')
    if a[0] == 'build' and not bad:
        d = pathlib.Path(a[a.index('--out') + 1]); d.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import fonts
        fonts.install(d); (d / 'graphics.json').write_text(json.dumps(out, indent=1))
        for key, o in out.items(): (d / f'{re.sub(r"[^A-Za-z0-9._-]", "_", key)}.html').write_text(page(o))
        print(d)
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
