"""A branch named in ops/kept_branches.txt with its tip commit is a WARN, not a branch-stale REAL; a new commit on it makes it REAL again
(22 Dec 2026: two old branches turned REAL by date alone and blocked every ship)."""
import datetime, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
import pm

fails = []
def ok(c, m): (None if c else fails.append(m))
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d) / 'kept.txt'
    f.write_text('# comment\norigin/old abc1234 2026-12-22 a backup kept as a record\norigin/bad nothex 2026-12-22 ignored\norigin/typo abc1234 2026-13-45 bad date\norigin/future abc1234 2099-01-01 never lapses?\n')
    kept = pm.load_kept(f)
ok(set(kept) == {'origin/old', 'origin/future'}, f'only well-formed lines are read: {kept}')
tips = {'origin/old': 'abc1234def\n', 'origin/new': 'fff\n'}
r = pm.branch_age_findings([('origin/old', 20), ('origin/new', 20)], today=datetime.date(2026, 12, 23), kept=kept, tip=lambda n: tips[n])
codes = {t.split(':')[0]: (lvl, c) for lvl, c, t in r}
ok(codes['origin/old'] == ('WARN', 'branch-kept'), f'a kept branch at its listed tip is a WARN: {r}')
ok(codes['origin/new'] == ('REAL', 'branch-stale'), f'an unlisted old branch stays REAL: {r}')
tips['origin/old'] = '9999999\n'
r = pm.branch_age_findings([('origin/old', 20)], today=datetime.date(2026, 12, 23), kept=kept, tip=lambda n: tips[n])
ok(r[0][:2] == ('REAL', 'branch-stale'), f'a new commit on a kept branch makes it REAL again: {r}')
r = pm.branch_age_findings([('origin/old', 40)], today=datetime.date(2027, 2, 1), kept=kept, tip=lambda n: 'abc1234\n')
ok(r[0][:2] == ('REAL', 'branch-stale'), f'a kept line older than 30 days lapses: {r}')
r = pm.branch_age_findings([('origin/future', 40)], today=datetime.date(2027, 2, 1), kept=kept, tip=lambda n: 'abc1234\n')
ok(r[0][:2] == ('REAL', 'branch-stale'), f'a kept line dated in the future does not count: {r}')
real = pm.load_kept()
ok(all(len(v[0]) >= 7 for v in real.values()), 'the real ops/kept_branches.txt parses')
# The id record branch (scripts/ids.py pushes refs/ids/claims to origin's ids-claims) is never merged by design: never a stale branch.
def fake(*a):
    if a[0] == 'for-each-ref' and '--no-merged' in a: return 'origin/ids-claims 1000000000\norigin/old-work 1000000000'
    if a[0] == 'ls-remote': return 'x\trefs/heads/main\nx\trefs/heads/ids-claims\nx\trefs/heads/old-work'
    if a[0] == 'for-each-ref': return 'origin/main origin/old-work'
    return ''
res, note = pm.unmerged_branches(datetime.date(2026, 12, 23), run=fake)
names = [n for n, _ in res]
ok('origin/ids-claims' not in names and 'origin/old-work' in names, f'ids-claims is skipped, other old branches are not: {names}')
ok('ids-claims' not in note, f'ids-claims is not reported as unfetched: {note}')


if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print('kept branches: all good')
