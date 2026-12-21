#!/usr/bin/env python3
"""Reliability rounds are kept, appended and judged pooled (review of structure-study-A, 21 Dec 2026: `agree --write` had
replaced the 14 Dec round, so four fields that failed it were compared again).
 - research/structure/reliability.json holds every round (14 Dec hits and 21 Dec type A at least), each with its date, videos and two coders' files;
 - each round's counts can be worked out again from its two files, and the stored pooled counts are their sum;
 - `agree --write` on a pair already on record writes nothing; on a new pair it appends a round and keeps the others;
 - unreliable() judges on the pooled counts (chapters 21 of 28 = 75%: not reliable)."""
import contextlib, io, json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/research'))
import structure_study as s
bad = []
def ok(c, m):
    if not c: bad.append(m)
rs = s.rounds()
ok([r['date'] for r in rs][:2] == ['2026-12-14', '2026-12-21'], f'the 14 Dec and 21 Dec rounds must both be on record, oldest first: {[r["date"] for r in rs]}')
for r in rs:
    src = [ROOT / p for p in r['sources']]
    ok(len(src) == 2 and all(p.exists() for p in src), f'round {r["date"]}: its two coders\' files must be in the repo')
    if all(p.exists() for p in src):
        agr, both = s.agreement(s.load(src[0]), s.load(src[1]))
        ok({k: list(v) for k, v in agr.items()} == r['fields'] and len(both) == r['videos'], f'round {r["date"]} does not match its coders\' files')
stored = json.loads(s.RELY.read_text())
ok({k: list(v) for k, v in s.pooled(rs).items()} == stored.get('pooled'), 'the stored pooled counts are not the sum of the rounds')
ok('chapters' in s.unreliable(), 'chapters (21 of 28 pooled) must be judged not reliable')
real = s.RELY
try:
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        s.RELY = pathlib.Path(d) / 'reliability.json'; shutil.copy(real, s.RELY)
        r1 = [ROOT / p for p in rs[0]['sources']]
        s.cmd_agree(str(r1[0]), str(r1[1]), quiet=True, write=True)
        ok(len(s.rounds()) == len(rs), 'agree --write on a pair already on record must write nothing')
        s.RELY.write_text(json.dumps(dict(rule='x', rounds=rs[1:], pooled={})))
        s.cmd_agree(str(r1[0]), str(r1[1]), quiet=True, write=True)
        ok([r['date'] for r in s.rounds()][0] == rs[1]['date'] and len(s.rounds()) == len(rs), 'agree --write must append a new round and keep the others')
finally: s.RELY = real
print('\n'.join(bad) if bad else f'structure reliability: {len(rs)} rounds, all checks pass'); sys.exit(1 if bad else 0)
