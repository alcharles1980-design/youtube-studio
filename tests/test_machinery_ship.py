"""scripts/ship.sh against a stub `gh` (setup review, 14 Dec 2026). Run: python3 tests/test_machinery_ship.py
Cases: green run -> merged; red run -> never merged; MISSING run -> never merged (the 14 Dec #105 case: merged before its run existed);
a run that turns green late -> merged only after it; a run that never finishes -> timeout, not merged; main red after the merge ->
non-zero; on main / dirty tree / failing repo test / stale state.py -> refused; the merge is pinned to the head sha and never a squash.
Round 2 (15 Dec 2026): the pin is asserted on the merge call itself (and the test is shown to fail when the pin is removed); the REAL session.sh end
runs in a scratch repo; --resume; the base-main PR lookup; the checks-changed refusal; the retro must have real content."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
STUB = r'''#!/usr/bin/env python3
import json, os, sys, urllib.parse
d = os.environ['STUB_DIR']
args = sys.argv[1:]
open(d + '/calls.log', 'a').write(' '.join(args) + '\n')
sc = json.load(open(d + '/scenario.json'))
path = next((a for a in args[1:] if a.startswith('repos/')), '')
fields = {a.split('=', 1)[0]: a.split('=', 1)[1] for a in args if '=' in a and not a.startswith('repos/')}
if '/pulls' in path and '/merge' in path:
    if sc.get('merge_fail'): print('{"message":"nope"}'); sys.exit(1)
    # GitHub refuses a merge whose sha is not the head of the pull request
    if sc.get('head') and fields.get('sha') != sc['head']:
        print('{"message":"Head branch was modified. Review and try the merge again."}'); sys.exit(1)
    print(json.dumps({'sha': sc['merge_sha'], 'merged': True})); sys.exit(0)
if '/pulls?' in path:
    q = urllib.parse.parse_qs(path.split('?', 1)[1])
    prs = sc.get('prs', [])
    if not sc.get('ignore_query'):
        prs = [p for p in prs if p['base']['ref'] == q.get('base', [p['base']['ref']])[0]]
    print(json.dumps(prs)); sys.exit(0)
if path.endswith('/pulls'):
    open(d + '/created_body.txt', 'w').write(fields.get('body', ''))
    print(json.dumps({'number': 7})); sys.exit(0)
if '/pulls/' in path:
    print(json.dumps({'mergeable': False} if sc.get('conflict') else {'mergeable': True})); sys.exit(0)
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
    sc = {'merge_sha': 'm' * 40, 'runs': {}, 'head': head}
    sc.update(kw)
    json.dump(sc, open(td / 'stub' / 'scenario.json', 'w'))


RETRO_LINE = '{"task": "change a", "outcome": "success"}\n'


def setup(td, branch='feat/x', test_cmd='true', retro=True):
    work, bare = td / 'work', td / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    work.mkdir(); (work / 'scripts').mkdir()
    shutil.copy(ROOT / 'scripts/ship.sh', work / 'scripts/ship.sh'); shutil.copy(ROOT / 'scripts/ship_state.jq', work / 'scripts/ship_state.jq')
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null')
    (work / 'a.txt').write_text('1'); (work / 'learning/retros').mkdir(parents=True); (work / 'learning/retros/.gitkeep').write_text(''); g('add', '-A'); g('commit', '-qm', 'base'); g('remote', 'add', 'origin', str(bare)); g('push', '-q', 'origin', 'main')
    g('switch', '-q', '-c', branch); (work / 'a.txt').write_text('2')
    if retro: (work / 'learning/retros/t.jsonl').write_text(RETRO_LINE)
    g('add', '-A'); g('commit', '-qm', 'change')
    (td / 'stub').mkdir()
    (td / 'stub' / 'gh.py').write_text(STUB)
    return work, g('rev-parse', 'HEAD').stdout.strip()


def ship(td, work, extra_env=None, args=('title',), script='scripts/ship.sh'):
    env = {**os.environ, 'GH': f'python3 {td}/stub/gh.py', 'STUB_DIR': str(td / 'stub'), 'SHIP_REPO': 'o/r', 'SHIP_POLL': '0.1',
           'SHIP_TIMEOUT': '1', 'SHIP_TEST_CMD': 'true', 'SHIP_MIN_FREE_GB': '0', 'GIT_CONFIG_GLOBAL': '/dev/null'}
    env.update(extra_env or {})
    (td / 'stub' / 'calls.log').unlink(missing_ok=True)       # each run reports only its own calls
    r = subprocess.run(['bash', script, *args], cwd=work, env=env, capture_output=True, text=True, timeout=60)
    calls = (td / 'stub' / 'calls.log').read_text() if (td / 'stub' / 'calls.log').exists() else ''
    return r, calls


def merge_pinned(calls, head):
    """True when the call to the merge endpoint (and no other line) carries sha=<head>."""
    ml = [l for l in calls.splitlines() if '/merge' in l]
    return len(ml) == 1 and f' sha={head}' in ml[0]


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
    check('green: the MERGE call itself carries sha=<the commit whose check was read>, merge_method=merge', merge_pinned(calls, head) and 'merge_method=merge' in calls and 'squash' not in calls, calls)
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
    check('failing repo test refused', r.returncode == 1 and 'repo check failed' in r.stderr and calls == '', r.stderr)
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


# --- round 2 ---
g_ = lambda work, *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)

# R2: the pin test must FAIL when the pin is removed: run a copy of ship.sh without `-f sha=`; the stub refuses the merge and merge_pinned says False
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    mut = (work / 'scripts/ship_nopin.sh'); mut.write_text((work / 'scripts/ship.sh').read_text().replace(' -f sha="$SHA"', ''))
    check('mutation: the mutated copy really lacks the pin', '-f sha=' not in mut.read_text())
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'mut')
    head = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work, script='scripts/ship_nopin.sh')
    check('mutation: with the pin removed, the pin assertion FAILS (and the stub refuses the merge)', not merge_pinned(calls, head) and r.returncode == 1, r.stdout + r.stderr + calls)

# R9: an open PR from this branch into ANOTHER base is never merged; a PR into main is reused
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    other = {'number': 99, 'base': {'ref': 'video/x'}, 'head': {'ref': 'feat/x', 'sha': head}}
    scenario(td, head, prs=[other], ignore_query=True, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work)
    check('R9: a PR into another base is not touched (a new PR 7 into main is opened and merged)', r.returncode == 0 and 'pulls/99' not in calls and 'pulls/7/merge' in calls, r.stdout + r.stderr + calls)
    check('R9: the lookup asks for base=main', 'base=main' in calls, calls)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    mine = {'number': 99, 'base': {'ref': 'main'}, 'head': {'ref': 'feat/x', 'sha': head}}
    scenario(td, head, prs=[mine], runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work)
    check('R9: an open PR into main from this branch is reused (no second PR is created)', r.returncode == 0 and 'pulls/99/merge' in calls and 'title=' not in calls and merge_pinned(calls, head), r.stdout + r.stderr + calls)

# R6: --resume carries on without a local test; the local check runs ONCE; every give-up prints the resume command
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x'); marker = td / 'tested.txt'
    mine = {'number': 7, 'base': {'ref': 'main'}, 'head': {'ref': 'feat/x', 'sha': head}}
    scenario(td, head, prs=[mine], runs={})            # no run yet: the first ship gives up
    r, calls = ship(td, work, {'SHIP_TEST_CMD': f'echo x >> {marker}'})
    check('R6: giving up while waiting names the exact command to carry on', r.returncode == 1 and 'bash scripts/ship.sh --resume' in r.stderr and '/merge' not in calls, r.stderr)
    check('R6: the local check ran exactly once in that run', marker.read_text().count('x') == 1)
    check('R6: state is kept inside .git, nothing new is tracked', (work / '.git' / 'ship-state-feat-x').exists() and g_(work, 'status', '--porcelain', '--untracked-files=no').stdout == '')
    scenario(td, head, prs=[mine], runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work, {'SHIP_TEST_CMD': f'echo x >> {marker}'}, args=('--resume',))
    check('R6: --resume merges the exact commit and waits for main, with no second local test', r.returncode == 0 and f'SHIPPED: PR 7 merged, main green at {MSHA}' in r.stdout and merge_pinned(calls, head) and marker.read_text().count('x') == 1, r.stdout + r.stderr)
    # resume after the merge went through but main's run was cut off
    scenario(td, head, prs=[], runs={MSHA: [done('push')]})
    open(work / '.git' / 'ship-state-feat-x', 'a').write(f'PHASE=merged\nMSHA={MSHA}\nPR=7\n')
    r, calls = ship(td, work, args=('--resume',))
    check('R6: --resume after a merge only waits for main', r.returncode == 0 and 'SHIPPED' in r.stdout and '/merge' not in calls, r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x'); scenario(td, head, prs=[])
    r, calls = ship(td, work, args=('--resume',))
    check('R6: --resume with nothing to resume says so and does nothing', r.returncode == 1 and 'Nothing to resume' in r.stderr and '/merge' not in calls, r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    mine = {'number': 7, 'base': {'ref': 'main'}, 'head': {'ref': 'feat/x', 'sha': 'f' * 40}}
    scenario(td, head, prs=[mine])
    r, calls = ship(td, work, args=('--resume',))
    check('R6: --resume refuses when the PR is at another commit than this folder', r.returncode == 1 and 'exact commit' in r.stderr and '/merge' not in calls, r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    scenario(td, head, conflict=True, runs={head: [done('pull_request')]})
    r, calls = ship(td, work)
    check('R14: a merge conflict is named, not waited for', r.returncode == 1 and 'merge conflict' in r.stderr and '/merge' not in calls, r.stderr)

# R7: a missing state.py / session.sh is said in one line
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td); scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work)
    check('R7: no scripts/state.py -> one line says the state check was NOT run', 'scripts/state.py is not in this copy: the state check was NOT run' in r.stdout, r.stdout)
    check('R7: no scripts/session.sh -> one line says so', 'scripts/session.sh is not in this copy' in r.stdout, r.stdout)

# R8: the retro must be real
def retro_case(name, writer, want_ok):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td, retro=False, branch='feat/x'); writer(work)
        g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'retro')
        head = g_(work, 'rev-parse', 'HEAD').stdout.strip()
        scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
        r, calls = ship(td, work)
        check(f'R8: {name}', (r.returncode == 0) == want_ok, r.stdout + r.stderr)
retro_case('an EMPTY new retro file is refused', lambda w: (w / 'learning/retros/new.jsonl').write_text(''), False)
retro_case('a retro line with no task is refused', lambda w: (w / 'learning/retros/new.jsonl').write_text('{}\n'), False)
retro_case('a one-byte edit of an old retro is refused', lambda w: (w / 'learning/retros/old.jsonl').write_text('x\n'), False)
retro_case('a retro file deleted is refused', lambda w: (w / 'learning/retros/.gitkeep').unlink(), False)
retro_case('a real line in a new file passes', lambda w: (w / 'learning/retros/new.jsonl').write_text(RETRO_LINE), True)
retro_case('a real line in learning/retros/<branch>.jsonl passes', lambda w: (w / 'learning/retros/feat-x.jsonl').write_text(RETRO_LINE), True)

# checks-changed: a branch that edits the checks needs a reason, which goes into the pull request text
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    (work / 'tests').mkdir(); (work / 'tests/check_repo.py').write_text('print("always green")\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'weaken the check'); head = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work)
    check('checks-changed: refused, lists the file, asks for --checks-changed, nothing sent to GitHub', r.returncode == 1 and 'tests/check_repo.py' in r.stderr and '--checks-changed' in r.stderr and calls == '', r.stderr)
    r, calls = ship(td, work, args=('title', '--checks-changed', 'TEST ONLY: reason words'))
    body = (td / 'stub' / 'created_body.txt').read_text()
    check('checks-changed: with a reason it goes on, and the reason is in the pull request text', r.returncode == 0 and 'TEST ONLY: reason words' in body and 'tests/check_repo.py' in body, r.stdout + r.stderr + body)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td, branch='feat/x')
    (work / '.agent-team.yaml').write_text('test: true\nci_setup: x\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'yaml'); head = g_(work, 'rev-parse', 'HEAD').stdout.strip(); scenario(td, head)
    r, calls = ship(td, work)
    check('checks-changed: a new test/ci_setup line in .agent-team.yaml counts', r.returncode == 1 and '.agent-team.yaml' in r.stderr and calls == '', r.stderr)

# R1: a step that writes a tracked file is named with its file and its command
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td); scenario(td, head)
    r, calls = ship(td, work, {'SHIP_SESSION_CMD': 'echo more >> a.txt'})
    check('R1: a check that writes a tracked file is refused, naming the file and the command', r.returncode == 1 and 'a.txt' in r.stderr and 'echo more >> a.txt' in r.stderr and calls == '', r.stderr)

# R1: the REAL scripts/session.sh end, in a scratch repo, with the ledger ignored (as .gitignore now says) -> ship.sh gets past it
def real_session_repo(td, ignore_ledger):
    work, head = setup(td, branch='feat/x')
    for n in ('session.sh', 'fingerprint.sh', 'adapter.py', 'learn.py', 'retro.py', 'clock.py', '__init__.py'): shutil.copy(ROOT / 'scripts' / n, work / 'scripts' / n)
    (work / '.claude/hooks').mkdir(parents=True); shutil.copy(ROOT / '.claude/hooks/lib.sh', work / '.claude/hooks/lib.sh')
    (work / '.githooks').mkdir()
    for n in ('secret-patterns.txt', 'secret_patterns.sh', 'secret_patterns.py'): shutil.copy(ROOT / '.githooks' / n, work / '.githooks' / n)   # the shared reader lives beside the list
    shutil.copy(ROOT / 'learning/retro.schema.json', work / 'learning/retro.schema.json')
    (work / '.gitignore').write_text('__pycache__/\nsessions/logs/\n' + ('sessions/ledger/\n' if ignore_ledger else ''))
    (work / '.agent-team.yaml').write_text('project: x\n')
    (work / 'sessions/active').mkdir(parents=True)
    (work / 'sessions/active/feat-x.md').write_text('# s\nObjective: o\nStatus: s\n## Next step\nrun bash x\n'); (work / 'sessions/active/feat-x.state.json').write_text('{}\n')
    if not ignore_ledger:                               # the old situation: a tracked ledger file that session.sh end appends to
        (work / 'sessions/ledger').mkdir(); (work / 'sessions/ledger/feat-x.csv').write_text('utc,branch,event,detail\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'machinery')
    fp = subprocess.run(['bash', str(work / 'scripts/fingerprint.sh'), str(work)], capture_output=True, text=True).stdout.strip()
    (work / 'learning/retros/t.jsonl').write_text(json.dumps({'task': 'x', 'outcome': 'success', 'fingerprint': fp}) + '\n')
    (work / 'learning/retros/feat-x.jsonl').write_text(json.dumps({'task': 'x', 'outcome': 'success', 'fingerprint': fp}) + '\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'retro'); return work, g_(work, 'rev-parse', 'HEAD').stdout.strip()
env_real = {'HOME': os.environ.get('HOME', '/tmp'), 'CLAUDE_PROJECT_DIR': ''}
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = real_session_repo(td, ignore_ledger=True)
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work, {'CLAUDE_PROJECT_DIR': str(work)})
    check('R1: with the REAL session.sh end, ship.sh gets past it and ships', r.returncode == 0 and 'Handoff complete' in r.stdout and 'SHIPPED' in r.stdout, r.stdout + r.stderr)
    check('R1: the real session.sh end left no tracked file changed', g_(work, 'status', '--porcelain', '--untracked-files=no').stdout == '')
# R1 (rebuilt, join 1): a check of the test's OWN that writes a tracked file (a tracked sessions/ledger file, as the old session.sh end did) is named with the file and the command
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = real_session_repo(td, ignore_ledger=False)
    scenario(td, head)
    stub_check = 'echo more >> sessions/ledger/feat-x.csv'
    r, calls = ship(td, work, {'CLAUDE_PROJECT_DIR': str(work), 'SHIP_SESSION_CMD': stub_check})
    check('R1: a stub check that writes a tracked file stops ship.sh, naming the file and the command', r.returncode == 1 and 'sessions/ledger/feat-x.csv' in r.stderr and stub_check in r.stderr and calls == '', r.stdout + r.stderr)
    check('R1: the scratch repo holds .githooks/ (no "No such file" from lib.sh)', 'No such file' not in r.stdout + r.stderr, r.stdout + r.stderr)

print('\n'.join(fails) if fails else 'ship tests: all passed')
sys.exit(1 if fails else 0)
