"""scripts/ship.sh against a stub `gh` (setup review, 14 Dec 2026). Run: python3 tests/test_machinery_ship.py
Cases: green run -> merged; red run -> never merged; MISSING run -> never merged (the 14 Dec #105 case: merged before its run existed);
a run that turns green late -> merged only after it; a run that never finishes -> timeout, not merged; main red after the merge ->
non-zero; on main / dirty tree / failing repo test / stale state.py -> refused; the merge is pinned to the head sha and never a squash."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
STUB = r'''#!/usr/bin/env python3
import json, os, sys
d = os.environ['STUB_DIR']
args = sys.argv[1:]
open(d + '/calls.log', 'a').write(' '.join(args) + '\n')
sc = json.load(open(d + '/scenario.json'))
path = next((a for a in args[1:] if a.startswith('repos/')), '')
if '/pulls' in path and '/merge' in path:
    if sc.get('merge_fail'): print('{"message":"nope"}'); sys.exit(1)
    print(json.dumps({'sha': sc['merge_sha'], 'merged': True})); sys.exit(0)
if '/pulls?' in path:
    print('[]'); sys.exit(0)
if path.endswith('/pulls'):
    print(json.dumps({'number': 7})); sys.exit(0)
if '/actions/runs' in path:
    sha = path.split('head_sha=')[1].split('&')[0]
    seq = sc['runs'].get(sha, [{'workflow_runs': []}])
    n = int(open(d + '/n_' + sha).read()) if os.path.exists(d + '/n_' + sha) else 0
    open(d + '/n_' + sha, 'w').write(str(n + 1))
    print(json.dumps(seq[min(n, len(seq) - 1)])); sys.exit(0)
print('{}')
'''


def run_(event, status, conclusion=None):
    return {'name': 'validate-agent-team', 'event': event, 'status': status, 'conclusion': conclusion}


def scenario(td, head, **kw):
    ok = lambda ev: {'workflow_runs': [run_(ev, 'completed', 'success')]}
    sc = {'merge_sha': 'm' * 40, 'runs': {}}
    sc.update(kw)
    json.dump(sc, open(td / 'stub' / 'scenario.json', 'w'))


def setup(td, branch='feat/x', test_cmd='true', retro=True):
    work, bare = td / 'work', td / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    work.mkdir(); (work / 'scripts').mkdir()
    shutil.copy(ROOT / 'scripts/ship.sh', work / 'scripts/ship.sh')
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null')
    (work / 'a.txt').write_text('1'); (work / 'learning/retros').mkdir(parents=True); (work / 'learning/retros/.gitkeep').write_text(''); g('add', '-A'); g('commit', '-qm', 'base'); g('remote', 'add', 'origin', str(bare)); g('push', '-q', 'origin', 'main')
    g('switch', '-q', '-c', branch); (work / 'a.txt').write_text('2')
    if retro: (work / 'learning/retros/t.jsonl').write_text('{}\n')
    g('add', '-A'); g('commit', '-qm', 'change')
    (td / 'stub').mkdir()
    (td / 'stub' / 'gh.py').write_text(STUB)
    return work, g('rev-parse', 'HEAD').stdout.strip()


def ship(td, work, extra_env=None, args=('title',)):
    env = {**os.environ, 'GH': f'python3 {td}/stub/gh.py', 'STUB_DIR': str(td / 'stub'), 'SHIP_REPO': 'o/r', 'SHIP_POLL': '0.1',
           'SHIP_TIMEOUT': '1', 'SHIP_TEST_CMD': 'true', 'GIT_CONFIG_GLOBAL': '/dev/null'}
    env.update(extra_env or {})
    r = subprocess.run(['bash', 'scripts/ship.sh', *args], cwd=work, env=env, capture_output=True, text=True, timeout=60)
    calls = (td / 'stub' / 'calls.log').read_text() if (td / 'stub' / 'calls.log').exists() else ''
    return r, calls


fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

done = lambda ev: {'workflow_runs': [run_(ev, 'completed', 'success')]}
MSHA = 'm' * 40

# 1 green -> merged, pinned to the head sha, merge commit not squash, main checked, one SHIPPED line
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work)
    check('green: exit 0 and SHIPPED line', r.returncode == 0 and f'SHIPPED: PR 7 merged, main green at {MSHA}' in r.stdout, r.stdout + r.stderr)
    check('green: merge pinned to the head sha, merge_method=merge', f'sha={head}' in calls and 'merge_method=merge' in calls and 'squash' not in calls, calls)
    check('green: body carries the Co-Authored-By line', 'Co-Authored-By: Claude <noreply@anthropic.com>' in calls, calls)

# 2 red -> never merged
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [{'workflow_runs': [run_('push', 'completed', 'failure'), run_('pull_request', 'in_progress')]}]})
    r, calls = ship(td, work)
    check('red: exit 1, no merge call', r.returncode == 1 and '/merge' not in calls and 'RED' in r.stderr, r.stdout + r.stderr + calls)

# 3 missing run (the #105 case) -> waits, times out, never merges
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={})
    r, calls = ship(td, work)
    check('missing run: exit 1, no merge call, says so', r.returncode == 1 and '/merge' not in calls and 'no finished' in r.stderr, r.stdout + r.stderr)
# 3b only the push run exists (pull_request run not created yet) -> not a pass
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [done('push')]})
    r, calls = ship(td, work)
    check('push run alone is not a pass', r.returncode == 1 and '/merge' not in calls, r.stdout + r.stderr)

# 4 turns green late -> merged, and only after the late poll
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    seq = [{'workflow_runs': []}, {'workflow_runs': [run_('pull_request', 'queued')]}, {'workflow_runs': [run_('pull_request', 'in_progress')]}, done('pull_request')]
    scenario(td, head, runs={head: seq, MSHA: [done('push')]})
    r, calls = ship(td, work, {'SHIP_TIMEOUT': '10'})
    n_polls = calls.count(f'head_sha={head}')
    check('late green: merged after the fourth poll', r.returncode == 0 and n_polls >= 4 and 'SHIPPED' in r.stdout, f'{n_polls} {r.stdout}{r.stderr}')
    lines = calls.splitlines(); merge_at = next(i for i, l in enumerate(lines) if '/merge' in l); last_poll = max(i for i, l in enumerate(lines) if f'head_sha={head}' in l)
    check('merge attempted before the run exists: the merge call comes after the last poll of that sha, never before the run was green', merge_at > last_poll, calls)

# 5 never finishes -> timeout, no merge
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [{'workflow_runs': [run_('pull_request', 'in_progress')]}]})
    r, calls = ship(td, work)
    check('timeout: exit 1, no merge, names the state', r.returncode == 1 and '/merge' not in calls and 'pending' in r.stderr, r.stdout + r.stderr)

# 6 main goes red after the merge -> non-zero, no SHIPPED
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [{'workflow_runs': [run_('push', 'completed', 'failure')]}]})
    r, calls = ship(td, work)
    check('main red after merge: exit 1, MAIN RED, no SHIPPED', r.returncode == 1 and 'MAIN RED' in r.stderr and 'SHIPPED' not in r.stdout, r.stdout + r.stderr)

# 7 --no-merge never calls merge
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [done('pull_request')]})
    r, calls = ship(td, work, args=('title', '--no-merge'))
    check('--no-merge: exit 0, no merge call', r.returncode == 0 and '/merge' not in calls, r.stdout + r.stderr)

# 8 refusals
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td); scenario(td, head)
    (work / 'a.txt').write_text('dirty')
    r, calls = ship(td, work)
    check('dirty tree refused before any gh call', r.returncode == 1 and 'uncommitted' in r.stderr and calls == '', r.stderr)
    subprocess.run(['git', '-C', str(work), 'checkout', '-q', 'a.txt'], check=True)
    r, calls = ship(td, work, {'SHIP_TEST_CMD': 'false'})
    check('failing repo test refused', r.returncode == 1 and 'repo test failed' in r.stderr and calls == '', r.stderr)
    r, calls = ship(td, work, {'SHIP_SESSION_CMD': 'echo session file stale; exit 1'})
    check('end-of-session checks failing -> refused, nothing pushed to GitHub', r.returncode == 1 and 'end-of-session' in r.stderr and calls == '', r.stderr)
    (work / 'scripts/state.py').write_text('import sys; sys.exit(1)\n')
    subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 's'], check=True, capture_output=True)
    r, calls = ship(td, work)
    check('state.py check failing -> "run python3 scripts/state.py write"', r.returncode == 1 and 'state.py write' in r.stderr and calls == '', r.stderr)
    subprocess.run(['git', '-C', str(work), 'switch', '-q', 'main'], check=True)
    r, calls = ship(td, work)
    check('refuses on main', r.returncode == 1 and 'on main' in r.stderr and calls == '', r.stderr)
    r, calls = ship(td, work, args=())
    check('no title refused', r.returncode == 1 and 'title' in r.stderr, r.stderr)

# retro: a branch with no retro change is refused, and the message names the command
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, retro=False); scenario(td, head, runs={head: [done('pull_request')]})
    r, calls = ship(td, work)
    check('no retro on the branch -> refused with the retro command, no gh call', r.returncode == 1 and 'scripts/retro.py' in r.stderr and calls == '', r.stderr)

print('\n'.join(fails) if fails else 'ship tests: all passed')
sys.exit(1 if fails else 0)
