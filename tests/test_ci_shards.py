"""The sharded check on GitHub (22 Dec 2026; scripts/ci_shards.py, .github/workflows/validate.yml, docs/SHIPPING.md). Run: python3 tests/test_ci_shards.py
No test file may drop out of CI: every file is planned into exactly one shard, the final job is red when one ran in none or in two, and the workflow
still runs every step it ran before."""
import json, os, pathlib, subprocess, sys, tempfile
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import ci_shards as cs

fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {str(detail)[:400]}')
    print(('ok   ' if cond else 'FAIL ') + name)

wf = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text())
jobs, N = wf['jobs'], int(wf['env']['SHARDS'])
files = cs.test_files()
check('the real test files are seen (this one and the ones that are named to run alone)', {'test_ci_shards.py', *cs.ALONE} <= set(files), files[:5])

# the plan
bins = cs.plan(files, N)
flat = [f for b in bins for f in b]
every = cs.units(files)
check('every test file, and every part of a split file, is in exactly one shard', sorted(flat) == sorted(every) and {cs.file_of(u) for u in flat} == set(files), set(every) ^ set(flat))
check('a file that runs alone and is not split has a shard to itself', all([a] in bins for a in cs.ALONE if a in every), [b for b in bins if len(b) < 3])
split = sorted({cs.file_of(u) for u in every if '#' in u})
check('cloud_states and pre_albert are split', {'test_cloud_states.py', 'test_pre_albert.py'} <= set(split), split)
check('parts of one file are in different shards', all(sum(f == cs.file_of(u) for u in b) <= 1 for b in bins for f in split), bins)
check('no shard is empty', all(bins), bins)
check('a file never measured is planned too', 'test_zz_new.py' in [f for b in cs.plan(files + ['test_zz_new.py'], N) for f in b])
b = cs.plan(['test_a.py', 'test_b.py', 'test_c.py', 'test_d.py'], 2, {'test_a.py': 100, 'test_b.py': 60, 'test_c.py': 30, 'test_d.py': 20})
check('slices are balanced by measured seconds', sorted(map(sorted, b)) == [['test_a.py'], ['test_b.py', 'test_c.py', 'test_d.py']], b)
check('shard(i/n) is slice i of the plan', [cs.shard(files, f'{i}/{N}') for i in range(1, N + 1)] == bins)
for bad in ('', '0/7', '8/7', '1', 'a/b', '1/2'):
    try: cs.shard(files, bad); got = 'accepted'
    except ValueError: got = 'refused'
    check(f'shard spec {bad!r} is refused', got == 'refused')

# the final job's verdict, from what the jobs say they ran
def verdict(reports):
    with tempfile.TemporaryDirectory() as t:
        for k, (spec, ran) in enumerate(reports): (pathlib.Path(t) / f'shard-{k}.json').write_text(json.dumps({'shard': spec, 'ran': {f: 1 for f in ran}}))
        return cs.verify(['test_a.py', 'test_b.py'], 2, t)
check('all ran once: no fault', verdict([('1/2', ['test_a.py']), ('2/2', ['test_b.py'])]) == [])
for label, reports, needle in (('a file in no shard', [('1/2', ['test_a.py']), ('2/2', [])], 'test_b.py ran in NO shard'),
                               ('a file in two shards', [('1/2', ['test_a.py', 'test_b.py']), ('2/2', ['test_b.py'])], 'test_b.py ran in 2 shards'),
                               ('a shard with no report', [('1/2', ['test_a.py', 'test_b.py'])], 'no report from shard 2/2'),
                               ('a matrix with another count', [('1/3', ['test_a.py']), ('2/3', ['test_b.py'])], 'not in the plan'),
                               ('nothing reported', [], 'ran in NO shard')):
    got = verdict(reports)
    check(f'red for {label}', any(needle in f for f in got), got)
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/ci_shards.py'), 'verify', '--shards', str(N), t], capture_output=True, text=True)
    check('verify exits 1 when there are no reports', r.returncode == 1 and 'NO shard' in r.stdout, r.stdout[:300] + r.stderr)
    for i, b in enumerate(bins, 1): (pathlib.Path(t) / f'shard-{i}.json').write_text(json.dumps({'shard': f'{i}/{N}', 'ran': {f + (f'@1:{cs.parts_of(cs.file_of(f))}' if '#' in f else ''): 1 for f in b}}))
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/ci_shards.py'), 'verify', '--shards', str(N), t], capture_output=True, text=True)
    check('verify exits 0 when the planned shards report every real file', r.returncode == 0, r.stdout[-300:] + r.stderr)

# durations: read from a CI log as GitHub writes it
with tempfile.TemporaryDirectory() as t:
    log, store = pathlib.Path(t) / 'ci.log', pathlib.Path(t) / 'd.json'
    log.write_text('2026-12-22T22:52:42.33Z dur tests/test_a.py 12.5\n2026-12-22T22:52:43Z dur tests/test_gone.py 3\nother text\n')
    store.write_text('{"test_b.py": 4}')
    n = cs.refresh([log], store, ['test_a.py', 'test_b.py'])
    check('refresh stores new seconds, keeps the others, drops files that are gone', n == 2 and json.loads(store.read_text()) == {'test_a.py': 12.5, 'test_b.py': 4}, store.read_text())
    log.write_text('nothing here\n')
    try: cs.refresh([log], store, []); got = 'written'
    except ValueError: got = 'refused'
    check('a log with no durations writes nothing', got == 'refused' and 'test_a.py' in store.read_text())

# parts: the helper, the planner and the verdict
import ci_part
for n in (1, 2, 3, 5):
    takes = [ci_part.Part(f'{i}/{n}') for i in range(1, n + 1)]
    mine = [[k for k in range(17) if p.takes()] for p in takes]
    check(f'{n} parts take every case exactly once', sorted(sum(mine, [])) == list(range(17)) and [p.ran for p in takes] == [len(m) for m in mine] and {p.seen for p in takes} == {17}, mine)
groups = [0, 1, 2, 3, 3, 0]
for n in (1, 3, 4):
    takes = [ci_part.Part(f'{i}/{n}') for i in range(1, n + 1)]
    mine = [[k for k, g in enumerate(groups) if p.takes(g)] for p in takes]
    check(f'{n} parts take every grouped case exactly once', sorted(sum(mine, [])) == list(range(6)) and {p.seen for p in takes} == {6}, mine)
    check(f'{n} parts: a group stays in one part', all(sum(any(groups[k] == g for k in m) for m in mine) == 1 for g in set(groups)), mine)
for bad in ('0/2', '3/2', '2', 'x'):
    try: ci_part.Part(bad); got = 'accepted'
    except ValueError: got = 'refused'
    check(f'part spec {bad!r} is refused', got == 'refused')
os.environ['CI_PART'] = '2/3'; p = ci_part.Part()
check('the part comes from CI_PART and is not handed on to what the test starts', (p.i, p.n) == (2, 3) and 'CI_PART' not in os.environ)
with tempfile.TemporaryDirectory() as t:
    (pathlib.Path(t) / 'tests').mkdir()
    (pathlib.Path(t) / 'tests/test_a.py').write_text('CI_PARTS = 3      # why\n'); (pathlib.Path(t) / 'tests/test_b.py').write_text('x = "CI_PARTS = 4"\n')
    check('parts are declared on a line of their own', cs.units(['test_a.py', 'test_b.py'], t) == ['test_a.py#1of3', 'test_a.py#2of3', 'test_a.py#3of3', 'test_b.py'], cs.units(['test_a.py', 'test_b.py'], t))
    b = cs.plan(['test_a.py', 'test_b.py'], 4, {'test_a.py': 90, 'test_b.py': 1}, t)
    check('three parts go to three shards, though another is emptier', sorted(sum(cs.file_of(u) == 'test_a.py' for u in x) for x in b) == [0, 1, 1, 1], b)
ok3 = [('1/2', ['test_a.py#1of3@4:11', 'test_a.py#2of3@4:11']), ('2/2', ['test_a.py#3of3@3:11', 'test_b.py'])]
check('all parts once and the counts add up: no fault', verdict(ok3) == [], verdict(ok3))
for label, second, needle in (('a part in no shard', ['test_b.py'], 'part 3/3 ran in NO shard'),
                              ('a part in two shards', ['test_a.py#3of3@3:11', 'test_a.py#1of3@4:11', 'test_b.py'], 'part 1/3 ran in 2 shards'),
                              ('parts that do not add up', ['test_a.py#3of3@2:11', 'test_b.py'], 'ran 10 cases of 11'),
                              ('parts that count different totals', ['test_a.py#3of3@3:12', 'test_b.py'], 'different numbers of cases'),
                              ('a part that ran nothing', ['test_a.py#3of3@0:11', 'test_b.py'], 'ran no case'),
                              ('a part that did not report its cases', ['test_a.py#3of3', 'test_b.py'], 'did not say how many cases'),
                              ('the whole file beside its parts', ['test_a.py#3of3@3:11', 'test_a.py', 'test_b.py'], 'test_a.py ran in'),
                              ('two different splits', ['test_a.py#2of2@3:11', 'test_b.py'], 'different numbers of parts')):
    got = verdict([ok3[0], ('2/2', second)])
    check(f'red for {label}', any(needle in f for f in got), got)

# stored durations that are far off are named; they never turn the check red
with tempfile.TemporaryDirectory() as t:
    (pathlib.Path(t) / 'shard-1.json').write_text(json.dumps({'shard': '1/1', 'ran': {'test_a.py': 200.0, 'test_b.py': 50.0, 'test_c.py': 20.0, 'test_d.py#1of2@1:2': 100.0, 'test_e.py': 60.0}}))
    got = cs.stale(t, {'test_a.py': 90, 'test_b.py': 40, 'test_d.py': 190})
    text = ' | '.join(got)
    check('a figure off by more than 2x, or missing, is named; a close one, a part of its share and a short file are not',
          'test_a.py took 200' in text and 'test_e.py took 60 s, stored: nothing' in text and not any(x in text for x in ('test_b.py', 'test_c.py', 'test_d.py')) and 'refresh' in got[-1], got)
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/ci_shards.py'), 'verify', '--shards', '1', t], capture_output=True, text=True)
    check('verify prints them as GitHub warnings', '::warning::' in r.stdout, r.stdout[-300:])
with tempfile.TemporaryDirectory() as t:
    log, store = pathlib.Path(t) / 'ci.log', pathlib.Path(t) / 'd.json'
    store.write_text('{"test_a.py": 90, "test_b.py": 4}'); log.write_text('x dur tests/test_a.py#1of2 40\nx dur tests/test_a.py#2of2 41\n')
    cs.refresh([log], store, ['test_a.py', 'test_b.py'])
    check('refresh stores parts and drops the older whole-file figure', json.loads(store.read_text()) == {'test_a.py#1of2': 40.0, 'test_a.py#2of2': 41.0, 'test_b.py': 4}, store.read_text())

# the workflow itself
runs = {j: ' ; '.join(s.get('run', '') + ' ' + s.get('uses', '') for s in v['steps']) for j, v in jobs.items()}
allrun = ' ; '.join(runs.values())
for step in ('requirements-agent-team.txt', 'bash tests/test_hooks.sh', 'scripts/adapter.py check', 'scripts/repo_ci.sh', 'scripts/skill_lint.py', 'gitleaks/gitleaks-action'):
    check(f'CI still runs: {step}', step in allrun)
check('the matrix is 1..SHARDS, 6 to 8 of them', jobs['shard']['strategy']['matrix']['shard'] == list(range(1, N + 1)) and 6 <= N <= 8)
check('one red shard does not cancel the others', jobs['shard']['strategy']['fail-fast'] is False)
check('each tests job passes its slice and its report file', 'CHECK_REPO_SHARD="$SHARD/$SHARDS"' in runs['shard'] and 'CHECK_REPO_SHARD_OUT=' in runs['shard'] and 'upload-artifact' in runs['shard'])
last = jobs['test']
check('the gate job is named exactly test (main\'s protection requires that name) and no other job is',
      [v.get('name', k) for k, v in jobs.items() if v.get('name', k) == 'test'] == ['test'] and 'matrix' not in str(last))
check('the gate waits for every other job and runs even when one fails', set(last['needs']) == set(jobs) - {'test'} and last['if'] == 'always()', last)
check('the gate verifies the reports', 'ci_shards.py verify --shards "$SHARDS"' in runs['test'] and 'download-artifact' in runs['test'])
gate = last['steps'][0]['run']
for results, want in (('success success success', 0), ('success failure success', 1), ('success skipped success', 1), ('success cancelled success', 1), ('', 1)):
    rc = subprocess.run(['bash', '-e', '-c', gate], env={**os.environ, 'RESULTS': results}, capture_output=True).returncode
    check(f'the gate is {"green" if not want else "red"} for job results {results!r}', rc == want, rc)

# check_repo takes its slice from the environment and does not hand it on to the tests it runs
src = (ROOT / 'tests/check_repo.py').read_text()
check('check_repo pops the shard variables (a nested run is never sharded)', "os.environ.pop('CHECK_REPO_SHARD', '')" in src and "os.environ.pop('CHECK_REPO_SHARD_OUT', '')" in src)
check('ship.sh counts scripts/ci_shards.py as one of the checks', 'out="$out scripts/ci_shards.py"' in (ROOT / 'scripts/ship.sh').read_text())

sh = (ROOT / 'scripts/ship.sh').read_text()
check('ship.sh requires the job the workflow ends in', 'REQUIRED="test"' in sh and 'test' in jobs)
doc = (ROOT / 'docs/SHIPPING.md').read_text()
for need in ('`test`', 'Allow auto-merge', 'Require status checks to pass', 'up to date', 'bypass', 'force push', 'deletion'):
    check(f'docs/SHIPPING.md tells Albert: {need}', need.lower() in doc.lower())

print('\n'.join(fails) if fails else 'ci shards: all good'); sys.exit(1 if fails else 0)
