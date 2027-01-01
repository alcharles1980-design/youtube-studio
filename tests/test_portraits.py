#!/usr/bin/env python3
"""pipeline/qa/portraits.py: no painted face of a real person goes on unless it was compared with captioned photos and passed (Albert, 31 Dec 2026). Run: python3 tests/test_portraits.py"""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import portraits as P, precheck, yaml
bad = []
def ok(c, m):
    if not c: bad.append(m)
DESC = 'Jane Roe, a woman in her fifties, short straight silver hair parted on the left and tucked behind the ears, high forehead, long narrow face, thin dark brows, round steel glasses, straight nose, thin lips, no make-up, slim, a charcoal jacket over a white shirt'
ALL = dict(hair='match', hairline='match', face='match', glasses='match', facial_hair='match', age='match', brows='match', eyes='near', nose='match', mouth='match')
PAGES = [dict(url='https://a.example/team', caption='Jane Roe, chief executive', looked='2026-12-31'), dict(url='https://b.example/bio', caption='Ms Roe in 2025', looked='2026-12-31')]
def case(feats=ALL, pages=PAGES, desc=DESC, note=None, name='2027-02-01-x', sheet=True, looked=True, touch=False, **more):
    v = pathlib.Path(tempfile.mkdtemp()) / name; (v / 'visuals/refs').mkdir(parents=True); (v / 'visuals/backgrounds').mkdir(); img = v / 'visuals/backgrounds/p1.jpg'; img.write_bytes(b'one')
    (v / 'visuals/image_notes.yaml').write_text(yaml.safe_dump(dict(images=dict(p1=dict(p=1, portrait=True, note=(note or DESC) + ', deep green ground'), p2=dict(p=1, note='a chip on a table')))))
    if sheet:
        (v / 'visuals/refs/roe.yaml').write_text(yaml.safe_dump(dict(name='Jane Roe', seen=pages, description=desc, **more)))
        if looked: P.look(v, 'roe', 'p1', 1, dict(feats))
    if touch: img.write_bytes(b'two')
    return P.check(v)
def fails(word, **k):
    f, _, _ = case(**k); ok(any(word in x for x in f), f'{k}: wanted a FAIL with "{word}", got {f}')
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    f, t, n = case(); ok(not f and not t and n == 1, f'a good one passes: {f} {t} {n}')
    fails('no sheet', sheet=False); fails('not compared', looked=False); fails('repainted since', touch=True)
    for k in P.MUST: fails('must match', feats=dict(ALL, **{k: 'near'}))
    fails('missed: nose', feats=dict(ALL, nose='miss')); fails('only near', feats=dict(ALL, nose='near')); fails('fewer than three', feats={k: 'match' for k in P.MUST})
    fails('two are needed', pages=PAGES[:1]); fails('two are needed', pages=[PAGES[0], dict(PAGES[0], url='https://a.example/team#top')]); fails('two are needed', pages=[PAGES[0], dict(PAGES[1], caption='The team in 2025')])
    fails('never kept', photo='refs/roe.jpg'); fails('30 or more', desc='Jane Roe, a woman in a jacket', note='Jane Roe, a woman in a jacket'); fails('letter for letter', note='Jane Roe, a woman in her fifties in a dark jacket')
    f, t, _ = case(sheet=False, name='2026-12-17-old'); ok(not f and len(t) == 1, f'an older video with no sheet is told, not stopped: {f} {t}')
    fails('must match', name='2026-12-17-old', feats=dict(ALL, hair='miss'))
    v = pathlib.Path(tempfile.mkdtemp()) / 'v'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/backgrounds/p1.jpg').write_bytes(b'x'); P.main(['new', str(v), 'roe', 'Jane Roe']); ok(P.sheets(v)['roe']['name'] == 'Jane Roe', 'the empty sheet can be read')
    o = io.StringIO()
    with contextlib.redirect_stdout(o): P.look(v, 'roe', 'p1', 2, dict(ALL, hair='miss')); P.look(v, 'roe', 'p1', 3, dict(ALL, hair='miss'))
    ok('REPAINT, round 2' in o.getvalue() and 'NO FACE after 3' in o.getvalue(), f'three rounds, then no face: {o.getvalue()}')
    ok('portraits' in [r[0] for r in precheck.checks(v, 'pictures')] and 'portraits' not in [r[0] for r in precheck.checks(v, 'script')], 'precheck runs it at the pictures stage')
if bad: print('portraits test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('portraits test: all good')
