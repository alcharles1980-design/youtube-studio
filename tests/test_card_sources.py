"""pipeline/qa/card_sources.py (PILOT_LESSONS 105 and 102; 20 Dec 2026): a card's figure must carry its claims row's source (or 'our arithmetic' for an own sum); a figure with no
row fails; a digit in a panel, chart or cover id fails. Run: python3 tests/test_card_sources.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import card_sources as cs
fails = []
def expect(c, m):
    if not c: fails.append(m)
CLAIMS = """claims:
- {id: c1, fact: Starlink sales 5.248bn in Q3 2026, says: [], kind: primary, value: 5248000000, unit: USD, source: 'SpaceX Q3 2026 results release, Highlights'}
- {id: c2, fact: Cash fell 10.15bn, says: [], kind: own, value: 10154000000, unit: USD, calc: c3 - c4}
- {id: c5, fact: Share sale raised 85.7bn, says: [], kind: primary, value: 85700000000, unit: USD, source: 'SpaceX 424B4 prospectus, Use of Proceeds', quote: 'net proceeds of $85.7 billion'}
"""
def video(d, panels, spec='SPEC = []\n', charts=None):
    v = pathlib.Path(d) / 'v'; (v / 'visuals').mkdir(parents=True); (v / 'claims.yaml').write_text(CLAIMS)
    (v / 'visuals/panels.py').write_text(panels); (v / 'visuals/spec.py').write_text(spec)
    if charts: (v / 'visuals/charts.py').write_text(charts)
    return v
def spec_for(name, src):
    cov = "{'k': 'card', 'big': '<img src=\"bg/cv_%s_0.jpg\">'}" % name
    return f"SPEC = [dict(bg='paper', cam=(1,1,0,0), steps=[[{cov}, {{'k': 'src', 't': '{src}'}}]])]\n"
P = lambda name, sub, big: f"def load():\n    add('{name}', 'cols', [1], title='T', sub='{sub}', items=[('K', '{big}', 'x', Y)])\n"
def r(panel, sub='', src='Source: x'):
    with tempfile.TemporaryDirectory() as d:
        v = video(d, panel, spec_for(panel.split("'")[1], src)); return cs.run(v)[0]
# 1. the card names the row's document: PASS
expect(not r(P('sales', 'SpaceX Q3 2026 release', '$5.25B')), 'named release should pass')
# 2. the card names a different document (10-Q for a release figure): FAIL
f = r(P('sales', 'SpaceX 10-Q Q3 2026', '$5.25B')); expect(len(f) == 1 and 'c1' in f[0] and 'names none' in f[0], f'wrong document: {f}')
# 3. an own sum without "our arithmetic": FAIL; with it: PASS
f = r(P('cashfall', 'SpaceX 10-Qs', '$10.15B')); expect(len(f) == 1 and 'our own sum' in f[0], f'own sum unsaid: {f}')
expect(not r(P('cashfall', 'SpaceX 10-Qs; our arithmetic', '$10.15B')), 'own sum said should pass')
# 4. a figure with no claims row: FAIL
f = r(P('mystery', 'SpaceX 424B4', '$7.77B')); expect(len(f) == 1 and 'no claims.yaml row' in f[0], f'no row: {f}')
# 5. the source line may come from the picture plan's src overlay
expect(not r(P('proceeds', '', '$85.7B'), src='Source: SpaceX 424B4, 11 Jun 2026'), 'src overlay should count')
f = r(P('proceeds', '', '$85.7B'), src='Source: SpaceX 10-Q'); expect(len(f) == 1, f'src overlay wrong: {f}')
# 6. a card with no figure is not judged; years and small counts are not figures
expect(not r(P('words', '', 'IN 2026 THERE WERE 12 LAUNCHES')), 'no figure, no verdict')
# 7. PL102: a digit in an id fails; the _0 stage suffix of a picture file does not count
f = r(P('cust345', 'SpaceX 424B4', 'WORDS ONLY')); expect(any('IDS' in x and 'cust345' in x for x in f), f'digit id: {f}')
expect(cs.check_ids('x', ['sales', 'ch_x']) == [], 'clean ids')
# 8. a chart drawn by charts.py is read from its function's strings, and its source line is the entry's src
CH = "CH = dict(cash=(cash, 2))\ndef cash(stage):\n    txt(d, (1, 1), '$5.25B')\n"
with tempfile.TemporaryDirectory() as d:
    v = video(d, 'def load():\n    pass\n', "SPEC = [dict(bg='ch_cash_0', cam=(1,1,0,0), steps=[[{'k': 'src', 't': 'Source: SpaceX 10-Q'}]])]\n", CH)
    f = cs.run(v)[0]; expect(len(f) == 1 and 'cash (chart)' in f[0], f'chart wrong source: {f}')
# 9. no claims.yaml: nothing to read
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / 'v'; (v / 'visuals').mkdir(parents=True); expect(cs.run(v) == ([], []), 'no claims.yaml must be silent')
# 10. PL111 row choice: $7.6B equals two rows by value (AI's Q3 sales 7,560, release; Starlink's 2024 sales 7,599, 424B4). The chart owns the 424B4 row (used_in), so the release in the source line must NOT pass it
C2 = CLAIMS + "- {id: c8, fact: AI sales in Q3 2026 were 7.56bn, says: [], kind: primary, value: 7560000000, unit: USD, source: 'SpaceX Q3 2026 results release', used_in: [script]}\n- {id: c9, fact: Starlink 2024 sales 7.6bn, says: [], kind: primary, value: 7599000000, unit: USD, source: 'SpaceX 424B4 prospectus, Connectivity', used_in: [chart sales_two]}\n"
CH2 = "CH = dict(sales_two=(sales_two, 1))\ndef sales_two(stage):   # c9\n    txt(d, (1, 1), '$7.6B')\n"
def r2(src, claims=C2, chart=CH2):
    with tempfile.TemporaryDirectory() as d:
        v = video(d, 'def load():\n    pass\n', f"SPEC = [dict(bg='ch_sales_two_0', cam=(1,1,0,0), steps=[[{{'k': 'src', 't': '{src}'}}]])]\n", chart)
        (v / 'claims.yaml').write_text(claims); return cs.run(v)
f, lines = r2('Source: SpaceX Q3 2026 results release'); expect(len(f) == 1 and 'c9' in f[0] and 'c8' not in f[0], f'coincidental value picked the wrong row: {f}')
f, lines = r2('Source: SpaceX 424B4 (11 Jun 2026)'); expect(not f and not any('value only' in l for l in lines), f'owned row should pass without a value-only warn: {f} {lines}')
# the same chart with no ownership (used_in [script], no comment id): falls back to value, passes on either row, and says so
f, lines = r2('Source: SpaceX Q3 2026 results release', C2.replace('[chart sales_two]', '[script]'), CH2.replace('# c9', '# note'))
expect(not f and any('value-only match' in l and 'sales_two' in l for l in lines), f'fallback should warn: {f} {lines}')
# ownership by the chart function's own comment id (no used_in naming it)
f, lines = r2('Source: SpaceX Q3 2026 results release', C2.replace('[chart sales_two]', '[script]')); expect(len(f) == 1 and 'c9' in f[0], f'comment id should own c9: {f}')
print('\n'.join(fails) if fails else 'card_sources test: all good'); sys.exit(1 if fails else 0)
