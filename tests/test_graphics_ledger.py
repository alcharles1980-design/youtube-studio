"""The ledger graphics (29 Dec 2026): number, unit, date and source label come from a claims.yaml row id and nowhere else; a number typed into free text is refused; the v6 drawing code
draws what was built (run in node, as the runner has it). pipeline/render/graphics/graphics.py and graphics.js. Run: python3 tests/test_graphics_ledger.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/graphics'))
import graphics as G


def r(i, value=None, unit=None, as_of='2026-09-30', **kw):
    return dict(dict(id=i, fact=f'fact of {i}', value=value, unit=unit, as_of=as_of, source='Acme Q3 results release, page 4', kind='primary', says=[]), **kw)


ROWS = {x['id']: x for x in [
    r('a', 2791000000, 'USD'), r('b', -1211000000, 'USD'), r('c', 3100000000, 'USD a month', as_of='2026-11-18', quote='about $3.1 billion per month once delivered'),
    r('d', 0.3601, 'fraction', kind='own', source=None), r('e', 80, 'percent', screen_source='Acme prospectus'), r('f', 4, 'times'), r('g', None, None, as_of='2006-03-25'),
    r('h', 300, 'km', as_of='2008-09-28'), r('i', 12, None), r('j', 5, 'USD', source='x' * 140)]}


def refused(spec, word):
    try: G.build(ROWS, spec)
    except G.Refused as e: assert word in str(e), (word, str(e)); return
    raise AssertionError(f'not refused: {spec}')


def test_figure_unit_date_and_source_come_from_the_row():
    assert [G.figure(ROWS[k]) for k in 'abcdefh'] == ['$2.79bn', '-$1.21bn', '$3.1bn a month', '36%', '80%', '4x', '300 km']
    assert G.date(ROWS['g']) == 'March 2006' and G.date(ROWS['h'], 'day') == '28 September 2008'
    o, src = G.build(ROWS, dict(design='number', id='a', label='Operating income'))
    assert o['items'][0][0] == '$2.79bn' and src['t'] == 'Facts: Acme Q3 results release.'
    assert G.build(ROWS, dict(design='share', id='d', label='of sales'))[1]['t'] == 'Facts: our arithmetic.'
    assert G.build(ROWS, dict(design='share', id='e', label='of weight'))[1]['t'] == 'Facts: Acme prospectus.'


def test_the_seven_designs():
    o = G.build(ROWS, dict(design='compare', bars=[dict(id='a', label='Rockets'), dict(id='b', label='AI')]))[0]
    assert o['k'] == 'gchart' and [(i[1], i[2]) for i in o['items']] == [(2791000000, '$2.79bn'), (-1211000000, '-$1.21bn')]
    assert G.build(ROWS, dict(design='share', id='d', label='x'))[0]['share'] == 0.3601 and G.build(ROWS, dict(design='share', id='e', label='x'))[0]['share'] == 0.8
    o = G.build(ROWS, dict(design='timeline', points=[dict(id='g', words='failed', state='x'), dict(id='h', words='orbit', state='ok', precision='day')]))[0]
    assert o['items'] == [['March 2006', 'failed', 'x'], ['28 September 2008', 'orbit', 'ok']]
    o = G.build(ROWS, dict(design='ranked', items=[dict(id='b', label='AI'), dict(id='a', label='Group')]))[0]
    assert o['items'] == [['1', 'Group: $2.79bn'], ['2', 'AI: -$1.21bn']]
    o = G.build(ROWS, dict(design='flow', steps=[dict(id='a', label='Sales'), dict(id='b', label='Spent', sign='-')]))[0]
    assert [i[0] for i in o['items']] == ['$2.79bn', '-$1.21bn'] and o['items'][1][4] == '&minus;'
    o = G.build(ROWS, dict(design='quote', id='c', by='Acme filing', words='about $3.1 billion per month'))[0]
    assert o['q'] == 'about $3.1 billion per month' and o['by'] == 'Acme filing, November 2026'


def test_what_cannot_come_from_the_ledger_is_refused():
    refused(dict(design='number', id='zz', label='x'), 'not a row')
    refused(dict(design='number', id='g', label='x'), 'no numeric value')
    refused(dict(design='number', id='i', label='x'), 'no unit')
    refused(dict(design='number', id='a', label='Up 40% in a year'), '40')
    refused(dict(design='number', id='a', title='Best in 2025', label='x'), '2025')
    refused(dict(design='number', id='j', label='x'), 'screen_source')
    refused(dict(design='compare', bars=[dict(id='a', label='x'), dict(id='e', label='y')]), 'different units')
    refused(dict(design='share', id='a', label='x'), 'not a part')
    refused(dict(design='quote', id='c', by='Acme', words='about $4 billion'), 'letter for letter')
    refused(dict(design='quote', id='a', by='Acme'), 'quote')
    refused(dict(design='timeline', points=[dict(id='h', words='x'), dict(id='g', words='y')]), 'date order')
    refused(dict(design='pie', id='a'), 'not one of')
    out, bad = G.build_all_from(ROWS, dict(ok=dict(design='number', id='a', label='x'), no=dict(design='number', id='zz', label='x'), odd=dict(design='compare', bars=['a', 'b'])))
    assert list(out) == ['ok'] and len(bad) == 2


def test_the_v6_code_draws_the_figures():
    node = shutil.which('node'); assert node, 'node is needed (the runner has it)'
    specs = [dict(design='number', id='a', label='Income'), dict(design='compare', bars=[dict(id='a', label='Rockets'), dict(id='b', label='AI')]), dict(design='share', id='d', label='of sales'),
             dict(design='timeline', points=[dict(id='g', words='failed'), dict(id='h', words='orbit')]), dict(design='ranked', items=[dict(id='a', label='Group'), dict(id='b', label='AI')]),
             dict(design='flow', steps=[dict(id='a', label='Sales'), dict(id='b', label='Spent')]), dict(design='quote', id='c', by='Acme')]
    overlays = [o for s in specs for o in G.build(ROWS, s)]
    js = (ROOT / 'pipeline/render/graphics/graphics.js').read_text() + f'\nfor(const o of {json.dumps(overlays)}) console.log(JSON.stringify(O[o.k](o,6)));'
    p = subprocess.run([node, '-'], input=js, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    drawn = [json.loads(l) for l in p.stdout.splitlines()]
    for o, h in zip(overlays, drawn): assert 'undefined' not in h and 'NaN' not in h, (o['k'], h[:400])
    text = ' '.join(drawn)
    for want in ('$2.79bn', '-$1.21bn', '36%', 'March 2006', 'Group: $2.79bn', 'Acme Q3 results release'): assert want in text, want
    assert 'rotateY' not in text and 'perspective' not in text      # no 3D depth
    assert '<script>' in G.page(overlays) and '</script><' not in json.dumps(overlays)


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
