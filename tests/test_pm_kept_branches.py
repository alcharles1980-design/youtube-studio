"""A branch named in ops/kept_branches.txt with its tip commit is a WARN, not a branch-stale REAL; a new commit on it makes it REAL again
(22 Dec 2026: two old branches turned REAL by date alone and blocked every ship)."""
import datetime, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
import pm

fails = []
def ok(c, m): (None if c else fails.append(m))
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d) / 'kept.txt'
    f.write_text('# comment\norigin/old abc1234 2026-12-22 a backup kept as a record\norigin/bad nothex 2026-12-22 ignored\n')
    kept = pm.load_kept(f)
ok(set(kept) == {'origin/old'}, f'only well-formed lines are read: {kept}')
tips = {'origin/old': 'abc1234def\n', 'origin/new': 'fff\n'}
r = pm.branch_age_findings([('origin/old', 20), ('origin/new', 20)], today=datetime.date(2026, 12, 23), kept=kept, tip=lambda n: tips[n])
codes = {t.split(':')[0]: (lvl, c) for lvl, c, t in r}
ok(codes['origin/old'] == ('WARN', 'branch-kept'), f'a kept branch at its listed tip is a WARN: {r}')
ok(codes['origin/new'] == ('REAL', 'branch-stale'), f'an unlisted old branch stays REAL: {r}')
tips['origin/old'] = '9999999\n'
r = pm.branch_age_findings([('origin/old', 20)], today=datetime.date(2026, 12, 23), kept=kept, tip=lambda n: tips[n])
ok(r[0][:2] == ('REAL', 'branch-stale'), f'a new commit on a kept branch makes it REAL again: {r}')
import datetime
r = pm.branch_age_findings([('origin/old', 40)], today=datetime.date(2027, 2, 1), kept=kept, tip=lambda n: 'abc1234\n')
ok(r[0][:2] == ('REAL', 'branch-stale'), f'a kept line older than 30 days lapses: {r}')
real = pm.load_kept()
ok(all(len(v[0]) >= 7 for v in real.values()), 'the real ops/kept_branches.txt parses')
if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print('kept branches: all good')
