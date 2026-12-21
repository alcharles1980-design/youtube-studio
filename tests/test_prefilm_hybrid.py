"""pipeline/render/engine/prefilm.py hybrid(): recorded lengths for unchanged sentences, estimates for changed or new ones,
time given back for removed ones, later rows shifted, hook and body on their own clocks (19 Dec 2026).
Run: python3 tests/test_prefilm_hybrid.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
from prefilm import hybrid
fails = []
def expect(c, m):
    if not c: fails.append(m)
H = 2
def line(p, s, say): return dict(p=p, s=s, sec='Hook' if p < H else 'Chapter 1', vis='v', text=say, say=say)
# recorded: hook p0 (2 rows), p1 (1 row); body p2 (2 rows), p3 (1 row), p4 (1 row); body clock restarts at 0
REC = [dict(line(0, 0, 'one two three four'), t0=0.0, dur=2.0), dict(line(0, 1, 'five six'), t0=2.0, dur=1.0),
       dict(line(1, 0, 'seven eight nine ten'), t0=3.0, dur=2.0),
       dict(line(2, 0, 'a b c d e f'), t0=0.0, dur=3.0), dict(line(2, 1, 'g h i j'), t0=3.0, dur=2.0),
       dict(line(3, 0, 'k l m n o p q r'), t0=5.5, dur=4.0), dict(line(4, 0, 's t'), t0=10.0, dur=1.0)]
L0 = [line(r['p'], r['s'], r['say']) for r in REC]
rows, notes = hybrid(L0, REC, H)
expect(rows == REC and notes == [], f'unchanged: rows differ or notes {notes}')
# a changed body sentence: p2 s1 gets 8 words (pace of p2's unchanged row: 6 words / 3 s = 2 w/s -> 4 s, +2 s)
L1 = [dict(x) for x in L0]; L1[4] = line(2, 1, 'g h i j w x y z')
rows, notes = hybrid(L1, REC, H)
t = {(r['p'], r['s']): (r['t0'], r['dur']) for r in rows}
expect(t[(2, 1)] == (3.0, 4.0), f'changed row: {t[(2, 1)]}')
expect(t[(3, 0)] == (7.5, 4.0) and t[(4, 0)] == (12.0, 1.0), f'later body rows not shifted by +2: {t[(3, 0)]}, {t[(4, 0)]}')
expect(t[(0, 0)] == (0.0, 2.0) and t[(1, 0)] == (3.0, 2.0), 'hook rows moved by a body change')
expect(notes == [((2, 1), 4.0, 'changed')], f'notes: {notes}')
# a new sentence at the end of p3 (8 words at p3's 2 w/s = 4 s), after p3 s0's end at 9.5
L2 = [dict(x) for x in L0]; L2.insert(6, line(3, 1, 'u v w x y z aa bb'))
rows, notes = hybrid(L2, REC, H)
t = {(r['p'], r['s']): (r['t0'], r['dur']) for r in rows}
expect(t[(3, 1)] == (9.5, 4.0), f'new row: {t.get((3, 1))}')
expect(t[(4, 0)] == (14.0, 1.0), f'row after the new one not shifted by +4: {t[(4, 0)]}')
expect([r['p'] for r in rows] == [0, 0, 1, 2, 2, 3, 3, 4], 'row order')
# a removed sentence (p2 s1, 2 s): later body rows move back 2 s
L3 = [x for x in L0 if (x['p'], x['s']) != (2, 1)]
rows, notes = hybrid(L3, REC, H)
t = {(r['p'], r['s']): (r['t0'], r['dur']) for r in rows}
expect((2, 1) not in t and t[(3, 0)] == (3.5, 4.0) and t[(4, 0)] == (8.0, 1.0), f'removed row: {t}')
expect(((2, 1), 2.0, 'removed') in notes, f'removed not noted: {notes}')
# a hook change moves only hook rows
L4 = [dict(x) for x in L0]; L4[1] = line(0, 1, 'five six seven eight')
rows, notes = hybrid(L4, REC, H)
t = {(r['p'], r['s']): (r['t0'], r['dur']) for r in rows}
expect(t[(1, 0)][0] > 3.0 and t[(2, 0)] == (0.0, 3.0) and t[(4, 0)] == (10.0, 1.0), f'hook change leaked into the body: {t}')
print('\n'.join(fails) if fails else 'prefilm hybrid test: all good'); sys.exit(1 if fails else 0)
