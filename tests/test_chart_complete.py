"""pipeline/qa/chart_complete.py (pictures review r13 findings 1 and 2, PILOT_LESSONS 130): a chart whose complete picture is never on screen for 0.3 s before it is replaced or the
scene cuts fails; both bars drawn from the first frame passes; a chart built across later paragraphs only warns. Run: python3 tests/test_chart_complete.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import chart_complete as cc
fails = []
def expect(c, m):
    if not c: fails.append(m)
def cover(name, n, frac=None):
    d = {'k': 'card', 'kick': '', 'big': f'<img src="bg/cv_{name}_{n}.jpg">'}
    if frac: d['frac'] = frac
    return d
# one paragraph of 10 s, one sentence per step
def rows(*durs, p=4):
    out, t = [], 0.0
    for s, d in enumerate(durs): out.append({'p': p, 's': s, 't0': t, 'dur': d}); t += d
    return out
EL = {'launches': [{('t', '44'), ('t', '35')}] * 3, 'cash': [{('t', '100')}, {('t', '100'), ('t', '89.9')}]}
# 1. launches: both bars in every stage, shown from the first frame: PASS, no warning
spec = [dict(bg='mission_control', steps=[[cover('launches', 0)], [cover('launches', 1, 0.5)]])]
f, w = cc.analyse(spec, rows(3, 7), 4, EL); expect(not f and not w, f'both bars from the first frame: {f} {w}')
# 2. the 2-stage chart, complete stage shown only 0.1 s before the next picture covers it: FAIL
spec = [dict(bg='mission_control', steps=[[cover('cash', 0)], [cover('cash', 1, 0.5), cover('other', 0, 0.51)]])]
f, w = cc.analyse(spec, rows(3, 7), 4, EL); expect(len(f) == 1 and 'cash' in f[0], f'complete stage covered at once: {f} {w}')
# 3. complete stage shown for 3 s: PASS (a WARN for holding under 2.5 s is not a FAIL)
spec = [dict(bg='mission_control', steps=[[cover('cash', 0)], [cover('cash', 1, 0.3)]])]
f, w = cc.analyse(spec, rows(3, 7), 4, EL); expect(not f, f'complete stage held: {f}')
# 4. the chart's complete stage is never shown (only stage 0): FAIL
spec = [dict(bg='mission_control', steps=[[cover('cash', 0)], []])]
f, w = cc.analyse(spec, rows(3, 7), 4, EL); expect(len(f) == 1, f'never complete: {f}')
# 5. a chart built across paragraphs: stage 0 in this one, the complete stage in the next: WARN only
spec = [dict(bg='x', steps=[[cover('cash', 0)]]), dict(bg='x', steps=[[cover('cash', 1)]])]
rr = rows(6, p=4) + rows(6, p=5)
for r in rr[1:]: r['t0'] += 6
f, w = cc.analyse(spec, rr, 4, EL); expect(not f and len(w) >= 1 and 'later paragraphs' in w[0], f'built across paragraphs: {f} {w}')
# 6. a stage index of a variant (n = stage + k) counts as that stage
spec = [dict(bg='x', steps=[[cover('cash', 0)], [cover('cash', 3, 0.1)]])]
f, w = cc.analyse(spec, rows(3, 7), 4, EL); expect(not f, f'variant of the complete stage: {f}')
# 7. complete_stages: stages that build on each other, and pages that do not
expect(cc.complete_stages([{1}, {1, 2}]) == {1} and cc.complete_stages([{1}, {2}]) == {0, 1}, 'complete_stages')
# 8. the SpaceX video: the plan as it stands passes (only where its files are in this checkout)
v = ROOT / 'content/2026-12-17-spacex-filings-story'
if (v / 'visuals/charts.py').exists() and (v / 'voice/sentences.json').exists():
    fl, lines = cc.run(v, quiet=True); expect(not fl, f'SpaceX plan: {fl[:3]}')
print('\n'.join(fails) if fails else 'chart_complete test: all good'); sys.exit(1 if fails else 0)
