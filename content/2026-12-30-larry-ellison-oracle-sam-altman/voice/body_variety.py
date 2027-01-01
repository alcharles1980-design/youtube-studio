#!/usr/bin/env python3
"""The body's takes picked together for VARIETY as well as for a clean, connected read (Albert: "too monotonous"). No spend, no sound touched.
Starts from directed.pick, then swaps one passage at a time among the takes that are as well heard, as close and as clean, until the spread of the
sentences' pitch, the flat runs (monotony_gate's own rule) and the pace variation stop improving. Writes voice/body_force.json (the --force list).
  python3 content/<video>/voice/body_variety.py TAKES_DIR [--sd 1.6] [--avoid passage:take,...]      then body_assemble.py TAKES_DIR --force-file voice/body_force.json"""
import argparse, json, math, pathlib, re, sys

V = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(V.parents[2] / 'pipeline/voice')); sys.path.insert(0, str(V.parents[2] / 'pipeline/render/engine'))
import directed as d
import numpy as np
from num2words import num2words
_t = d.toks          # a year of the 1900s is heard as "nineteen ninety-one", not as a count
d.toks = lambda s: _t(re.sub(r'\b19\d\d\b', lambda m: num2words(int(m.group(0)), to='year'), s.replace('1,200', 'twelve hundred')))

a = argparse.ArgumentParser(); a.add_argument('takes'); a.add_argument('--sd', type=float, default=1.6); a.add_argument('--avoid', default=''); o = a.parse_args()
D = d.Direction(V, 'obv1'); ALL = d.load(V / 'obv1_joined_lines.json'); td = pathlib.Path(o.takes)
J = d.load(td / 'j0/rows.json') + ALL[3:]
res = d.by_words(d.analyse(td, J, D.lines), J)
first = d.pick(res, J, D, 'A', {0: next(k for k, t in res.items() if t['row'] == 0)})
avoid = {(int(x.split(':')[0]) - 2, x.split(':')[1]) for x in o.avoid.split(',') if x}
ref = float(np.median([s['hz'] for t in res.values() if 'sents' in t for s in t['sents']]))
D.level = float(np.median([t['level'] for t in res.values() if 'level' in t]))
st = lambda h: 12 * math.log2(h / ref)
pools, unary = [], {}
for n in range(len(J)):
    pool = [(k, t) for k, t in res.items() if t.get('row') == n and 'sents' in t and (n, k) not in avoid]
    if n == 0: pool = [first[0]]
    best = max(t['acc'] for _, t in pool)
    pool = [x for x in pool if x[1]['acc'] >= min(0.99, best)]
    for k, t in pool: unary[k] = d.cost(t, J, D, 'A', ref)
    low = min(unary[k] for k, _ in pool)
    clean = [(k, t) for k, t in pool if unary[k] <= low + 3.0 and t['clarity'] >= min(8.4, max(x['clarity'] for _, x in pool))
             and not any(x.startswith('clipped') or x == 'wrong-words' for x in t.get('scraps', []))]
    pools.append(clean or [min(pool, key=lambda x: unary[x[0]])])


def join(p, t):
    step = st(t['sents'][0]['hz']) - st(p['sents'][-1]['hz'])
    return 1.0 * max(0, abs(step) - 3.5) + 0.6 * max(0, abs(t['level'] - p['level']) - 1.5) + 0.4 * max(0, abs(t['tilt'] - p['tilt']) - 2.5)


def measures(ch):
    S = [s for _, t in ch[1:] for s in t['sents']]
    h = np.array([st(s['hz']) for s in S]); r = np.array([s['rate'] for s in S])
    runs, run = 0, 1
    for k in range(1, len(S) + 1):
        if k < len(S) and abs(h[k] - h[k - 1]) < 1.0 and abs(r[k] - r[k - 1]) / r[k - 1] < 0.10: run += 1
        else: runs += run >= 4; run = 1
    return float(h.std()), int(runs), float(r.std() / r.mean()), float(np.median(np.abs(np.diff(h))))


def ends(ch):
    """(statements ending rising, statements ending flat, squeezed last words) by the takes' own measures"""
    rise = flat = sq = 0
    for _, t in ch[1:]:
        for s, i in zip(t['sents'], J[t['row']]['idx']):
            sq += bool(s['squeezed'])
            if s['fall'] is None or D.lines[i]['text'].rstrip().endswith('?'): continue
            rise += s['fall'] > 0.03; flat += -0.01 < s['fall'] <= 0.03
    return rise, flat, sq


def score(ch):
    sd, runs, cv, step = measures(ch)
    r_, f_, q_ = ends(ch)
    return (7 * r_ + 2.5 * f_ + 2 * q_ + 0.35 * sum(unary[k] for k, _ in ch) + 2.5 * sum(len(t['loud_breaths']) for _, t in ch) + sum(join(ch[i - 1][1], ch[i][1]) for i in range(1, len(ch)))
            + 120 * max(0, o.sd - sd) + 12 * runs + 150 * max(0, 0.125 - cv) + 10 * max(0, 1.2 - step) + 9 * sum(abs(b) > 5.5 for b in np.diff([st(s['hz']) for _, t in ch[1:] for s in t['sents']])))


ch = [next((x for x in pools[n] if x[0] == first[n][0]), min(pools[n], key=lambda x: unary[x[0]])) for n in range(len(J))]
print('current file: ends %d/%d/%d' % ends([first[0]] + [next(x for x in [(k, t) for k, t in res.items()] if x[0] == v) for k_, v in sorted(d.load(V / 'body_force.json').items(), key=lambda z: int(z[0]))]) if (V / 'body_force.json').exists() else '')
print('first pick: sd %.2f, flat runs %d, rate cv %.3f, step %.2f' % measures(ch))
for sweep in range(6):
    moved = 0
    for n in range(1, len(J)):
        have = score(ch); keep = ch[n]
        for x in pools[n]:
            ch[n] = x; s = score(ch)
            if s < have - 1e-6: have, keep = s, x
        moved += keep[0] != ch[n][0] and keep[0] != first[n][0]; ch[n] = keep
    print(f'sweep {sweep + 1}: sd %.2f, flat runs %d, rate cv %.3f, step %.2f' % measures(ch))
    if not moved: break
(V / 'body_force.json').write_text(json.dumps({str(t['row'] + 2): k for k, t in ch[1:]}))
print('ends rising %d, flat %d, squeezed %d' % ends(ch))
print('changed from the first pick:', sum(x[0] != y[0] for x, y in zip(ch, first)), '| takes a passage allowed:', sorted(len(p) for p in pools[1:])[::10])
