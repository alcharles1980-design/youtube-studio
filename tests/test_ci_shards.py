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
check('the real test files are seen (this one and the two that run alone)', {'test_ci_shards.py', *cs.ALONE} <= set(files), files[:5])

# the plan
bins = cs.plan(files, N)
flat = [f for b in bins for f in b]
check('every test file is in exactly one shard', sorted(flat) == files, set(files) ^ set(flat))
check('c9 and cloud_states each have a shard to themselves', all([a] in bins for a in cs.ALONE), [b for b in bins if len(b) < 3])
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
    for i, b in enumerate(bins, 1): (pathlib.Path(t) / f'shard-{i}.json').write_text(json.dumps({'shard': f'{i}/{N}', 'ran': {f: 1 for f in b}}))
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
