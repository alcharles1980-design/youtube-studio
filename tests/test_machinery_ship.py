"""scripts/ship.sh against a stub `gh` (setup review, 14 Dec 2026). Run: python3 tests/test_machinery_ship.py
Cases: green run -> merged; red run -> never merged; MISSING run -> never merged (the 14 Dec #105 case: merged before its run existed);
a run that turns green late -> merged only after it; a run that never finishes -> timeout, not merged; main red after the merge ->
non-zero; on main / dirty tree / failing repo test / stale state.py -> refused; the merge is pinned to the head sha and never a squash.
Round 2 (15 Dec 2026): the pin is asserted on the merge call itself (and the test is shown to fail when the pin is removed); the REAL session.sh end
runs in a scratch repo; --resume; the base-main PR lookup; the checks-changed refusal; the retro must have real content."""
import atexit, json, os, pathlib, shutil, signal, subprocess, sys, tempfile, time, uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import tempcap
# Everything this test starts inherits TAG, also a child in a session of its own; the last check looks for survivors (check_repo does the same).
TAG = f'YS_SHIPTEST_{uuid.uuid4().hex}'; os.environ[TAG] = '1'
STARTED = []
def background(cmd, **kw):
    """A background process in a group of its own, so stop() takes its children with it (killing bash alone orphans its `sleep`)."""
    p = subprocess.Popen(cmd, start_new_session=True, **kw); STARTED.append(p); return p
def stop(p):
    try: os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    p.wait()
atexit.register(lambda: [stop(p) for p in STARTED if p.poll() is None])     # also when a scenario raises half-way
STUB = r'''#!/usr/bin/env python3
import json, os, sys, urllib.parse
d = os.environ['STUB_DIR']
args = sys.argv[1:]
open(d + '/calls.log', 'a').write(' '.join(args) + '\n')
sc = json.load(open(d + '/scenario.json'))
def seq_next(key, seq):
    n = int(open(d + '/n_' + key).read()) if os.path.exists(d + '/n_' + key) else 0
    open(d + '/n_' + key, 'w').write(str(n + 1))
    return seq[min(n, len(seq) - 1)]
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
if args[:2] == ['pr', 'merge']:
    if '--disable-auto' in args:
        if sc.get('disarm_fails'): sys.exit(1)
        open(d + '/disarmed', 'w').write('1'); sys.exit(0)
    if sc.get('auto_refused'): sys.exit(1)
    if os.path.exists(d + '/disarmed'): os.unlink(d + '/disarmed')
    st = os.path.join(d, '..', 'work', '.git', 'ship-state-feat-x')      # what was on record at the moment of arming
    open(d + '/state_at_arm', 'w').write(open(st).read() if os.path.exists(st) else '')
    open(d + '/armed', 'w').write('1'); sys.exit(0)
if path == 'repos/o/r': print(json.dumps({'allow_auto_merge': sc.get('allow_auto', False)})); sys.exit(0)
if path == 'repos/o/r/branches/main':
    print(json.dumps({'protection': {'required_status_checks': {'contexts': sc.get('required', [])}}})); sys.exit(0)
if path == 'repos/o/r/rules/branches/main': print('[]'); sys.exit(0)
if path == 'repos/o/r/pulls/7' and sc.get('unreadable') and seq_next('pr7', list(range(1000))) < sc['unreadable']: sys.exit(1)
if path == 'repos/o/r/pulls/7' and sc.get('auto'):
    armed = os.path.exists(d + '/armed') and not os.path.exists(d + '/disarmed')
    head = sc['head']
    if sc.get('moved_to'):          # a push that beat the guard: the head is another commit from the Nth read after arming
        n = seq_next('armedreads', list(range(1000))) if os.path.exists(d + '/armed') else -1      # a moved head stays moved after the switch-off
        if n >= sc.get('moved_after', 0): head = sc['moved_to']
    print(json.dumps({'mergeable': True, 'auto_merge': {} if armed else None, 'merged': bool(sc.get('gh_merged')),
                      'merge_commit_sha': sc['merge_sha'], 'head': {'sha': head}})); sys.exit(0)
if '/pulls/' in path:
    print(json.dumps({'mergeable': False} if sc.get('conflict') else {'mergeable': True})); sys.exit(0)
if '/actions/runs' in path and 'branch=main' in path:       # "is main red?" (asked at the start and again before the merge)
    print(json.dumps(seq_next('main', sc.get('main', [{'workflow_runs': []}])))); sys.exit(0)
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
    for p in [*(td / 'stub').glob('n_*'), td / 'stub' / 'armed', td / 'stub' / 'disarmed']: p.unlink(missing_ok=True)      # each scenario starts again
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
    calls = ''.join(l for l in calls.splitlines(True) if 'branch=main' not in l)      # the read-only "is main red?" look (every ship starts with it)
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

# --- main's last finished run (22 Dec 2026: the ship queue no longer waits for main, so the next ship looks) ---
def mrun(i, conclusion, status='completed'):
    return {'id': i, 'name': 'validate-agent-team', 'event': 'push', 'status': status, 'conclusion': conclusion, 'head_sha': 'd' * 40}
GREEN_MAIN, RED_MAIN = {'workflow_runs': [mrun(1, 'success')]}, {'workflow_runs': [mrun(1, 'success'), mrun(2, 'failure')]}
def main_case(main, args=('title',), **extra):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        scenario(td, head, main=main, runs={head: [done('pull_request')], MSHA: [done('push')]}, **extra)
        r, calls = ship(td, work, args=args)
        body = td / 'stub' / 'created_body.txt'
        return r, calls, body.read_text() if body.exists() else ''
r, calls, _ = main_case([RED_MAIN])
check('red main blocks the next ship at its start: nothing pushed, no PR, and it says so', r.returncode == 1 and 'main is RED' in r.stderr and '/pulls' not in calls, r.stdout + r.stderr)
r, calls, _ = main_case([{'workflow_runs': [mrun(2, 'failure'), mrun(3, None, 'in_progress')]}])
check('a newer unfinished run does not hide a red main', r.returncode == 1 and 'main is RED' in r.stderr and '/merge' not in calls, r.stdout + r.stderr)
r, calls, _ = main_case([{'workflow_runs': [mrun(1, 'success'), mrun(2, None, 'in_progress')]}])
check("the previous ship's main run still going does not block", r.returncode == 0 and '/merge' in calls, r.stdout + r.stderr)
r, calls, _ = main_case([GREEN_MAIN, RED_MAIN])
check('main turned red during the ship: not merged', r.returncode == 1 and 'not merged: main is RED' in r.stderr and '/merge' not in calls, r.stdout + r.stderr)
r, calls, _ = main_case([GREEN_MAIN, {'message': 'rate limited'}])
check('main unreadable before the merge: not merged, and says how to resume', r.returncode == 1 and 'could not be read' in r.stderr and '--resume' in r.stderr and '/merge' not in calls, r.stdout + r.stderr)
r, calls, body = main_case([RED_MAIN], args=('title', '--fix-red-main', 'TEST repairs the red'))
check('--fix-red-main with a reason ships onto a red main and writes the reason into the PR', r.returncode == 0 and '/merge' in calls and 'TEST repairs the red' in body, r.stdout + r.stderr)
r, calls, _ = main_case([RED_MAIN], args=('title', '--fix-red-main', 'fix'))
check('--fix-red-main without real words is refused', r.returncode == 1 and 'in words' in r.stderr and calls == '', r.stderr)

# --- auto-merge (22 Dec 2026): GitHub does the merge only when the repo allows it AND main requires test; else the ship merges ---
ON = dict(auto=True, allow_auto=True, required=['test'])
def auto_case(run_seq=None, args=('title',), **kw):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        scenario(td, head, runs={head: run_seq or [done('pull_request')], MSHA: [done('push')]}, **kw)
        r, calls = ship(td, work, args=args)
        return r, calls, head, (td / 'stub' / 'disarmed').exists()
r, calls, head, off = auto_case(gh_merged=True, **ON)
check('auto-merge on: armed with the pinned commit, GitHub merges, the ship sends no merge call and watches main',
      r.returncode == 0 and f'pr merge 7 --repo o/r --auto --merge --match-head-commit {head}' in calls and 'pulls/7/merge' not in calls and f'main green at {MSHA}' in r.stdout, r.stdout + r.stderr + calls)
for label, kw in (('auto-merge not allowed', dict(ON, allow_auto=False)), ('main not protected (auto would merge on red)', dict(ON, required=[])),
                  ('main requires some other check', dict(ON, required=['other-check'])), ('GitHub refuses to switch it on', dict(ON, auto_refused=True))):
    r, calls, head, off = auto_case(**kw)
    api_merges = [l for l in calls.splitlines() if 'pulls/7/merge' in l]
    check(f'{label}: the ship waits and merges itself, pinned', r.returncode == 0 and len(api_merges) == 1 and f' sha={head}' in api_merges[0], r.stdout + r.stderr + calls)
    if 'refuses' not in label: check(f'{label}: auto-merge is never switched on', 'pr merge' not in calls, calls)
r, calls, head, off = auto_case([{'workflow_runs': [run_('pull_request', 'completed', 'failure')]}], **ON)
check('auto-merge on and the run is red: auto-merge is switched off again', r.returncode == 1 and 'RED' in r.stderr and off, r.stderr + calls)
r, calls, head, off = auto_case([{'workflow_runs': [run_('pull_request', 'in_progress')]}], **ON)
check('auto-merge on and the wait runs out: it is switched off, and the message says how to carry on', r.returncode == 1 and off and '--resume' in r.stderr and 'GitHub merges it' not in r.stderr, r.stderr + calls)
r, calls, head, off = auto_case(args=('title', '--no-merge'), **ON)
check('--no-merge never switches auto-merge on', r.returncode == 0 and 'pr merge' not in calls, calls)
# the ship was cut off and GitHub merged the PR meanwhile: --resume only watches main
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    (work / '.git' / 'ship-state-feat-x').write_text(f'PR=7\nSHA={head}\nPHASE=pushed\n')
    scenario(td, head, prs=[], gh_merged=True, runs={MSHA: [done('push')]}, **ON)
    r, calls = ship(td, work, args=('--resume',))
    check('--resume after GitHub merged on its own: watches main, no merge call', r.returncode == 0 and 'SHIPPED' in r.stdout and '/merge' not in calls, r.stdout + r.stderr)
# a PR left armed by a cut-off ship is switched off before new code is pushed to it
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    mine = {'number': 7, 'base': {'ref': 'main'}, 'head': {'ref': 'feat/x', 'sha': head}}
    scenario(td, head, prs=[mine], gh_merged=True, runs={head: [done('pull_request')], MSHA: [done('push')]}, **ON)
    (td / 'stub' / 'armed').write_text('1')
    r, calls = ship(td, work)
    lines = calls.splitlines(); off_at = [i for i, l in enumerate(lines) if '--disable-auto' in l]; arm_at = [i for i, l in enumerate(lines) if '--auto --merge' in l]
    check('an armed PR is disarmed before the push and armed again for the new commit', r.returncode == 0 and off_at and arm_at and off_at[0] < arm_at[0], r.stdout + r.stderr + calls)

# --- finished sessions already on main move to the archive with the next ship (the bot no longer pushes to main) ---
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    g_(work, 'switch', '-q', 'main'); (work / 'sessions/active').mkdir(parents=True)
    for n, st in (('old-done', 'done'), ('old-live', 'building'), ('main', 'done')):
        (work / f'sessions/active/{n}.md').write_text(f'Status: {st}\n'); (work / f'sessions/active/{n}.state.json').write_text('{}')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'sessions'); g_(work, 'push', '-q', 'origin', 'main'); g_(work, 'switch', '-q', 'feat/x'); g_(work, 'merge', '-q', '--no-edit', 'main')
    for n in ('feat-x', 'new-done'):      # this branch's own, and one main has never seen
        (work / f'sessions/active/{n}.md').write_text('Status: done\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'own sessions'); g_(work, 'config', 'user.name', 't'); g_(work, 'config', 'user.email', 't@t')
    r, calls = ship(td, work, args=('--preflight',))
    check('a preflight archives nothing', (work / 'sessions/active/old-done.md').exists(), r.stdout)
    before = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    scenario(td, head)
    r, calls = ship(td, work)
    left = sorted(p.name for p in (work / 'sessions/active').glob('*.md'))
    gone = sorted(p.name[11:] for p in (work / 'sessions/archive').glob('*')) if (work / 'sessions/archive').exists() else []
    check('only the finished session that is on main moves (md and state.json)', left == ['feat-x.md', 'main.md', 'new-done.md', 'old-live.md'] and gone == ['old-done.md', 'old-done.state.json'], f'{left} {gone} {r.stderr}')
    new = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    check('the move is one commit, and that commit is what gets pushed', g_(work, 'rev-parse', 'HEAD~1').stdout.strip() == before and f'pushing feat/x ({new})' in r.stdout, r.stdout + r.stderr)
ay = (ROOT / '.github/workflows/archive-session.yml').read_text()
check('the archive-session job no longer pushes anywhere', 'git push' not in ay and 'contents: read' in ay)

# --- fresh review 1 (F1, F2, F3): auto-merge must never outlive the ship that switched it on, and nothing else may push to an armed branch ---
import contextlib, signal, time
PENDING = {'workflow_runs': [run_('pull_request', 'in_progress')]}
MINE = lambda head: {'number': 7, 'base': {'ref': 'main'}, 'head': {'ref': 'feat/x', 'sha': head}}

def record(work, key):
    f = work / '.git' / 'ship-state-feat-x'
    vals = [l.split('=', 1)[1] for l in f.read_text().splitlines() if l.startswith(key + '=')] if f.exists() else []
    return vals[-1] if vals else ''

@contextlib.contextmanager
def armed_repo(recorded=True, **kw):
    """A branch whose PR 7 is open with auto-merge on, as a cut-off ship leaves it."""
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        g_(work, 'push', '-q', 'origin', 'feat/x')
        sc = dict(ON, prs=[MINE(head)], runs={head: [done('pull_request')], MSHA: [done('push')]}); sc.update(kw)
        scenario(td, head, **sc)
        (td / 'stub' / 'armed').write_text('1')
        if recorded: (work / '.git' / 'ship-state-feat-x').write_text(f'PR=7\nSHA={head}\nPHASE=pushed\nAUTO=1\n')
        yield td, work, head

is_off = lambda td: (td / 'stub' / 'disarmed').exists()

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]}, gh_merged=True, **ON)
    r, calls = ship(td, work)
    at_arm = (td / 'stub' / 'state_at_arm').read_text()
    check('arming: AUTO=1, the PR number and the commit are on record BEFORE gh is asked', 'AUTO=1' in at_arm and 'PR=7' in at_arm and f'SHA={head}' in at_arm, at_arm)
    check('after the merge the record says AUTO=0', record(work, 'AUTO') == '0', record(work, 'AUTO') + r.stdout + r.stderr)

for label, kw, env in (('the PR run never finishes', {'runs': None}, {}), ('the PR is green but GitHub never merges', {}, {})):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        scenario(td, head, runs={head: [PENDING if 'runs' in kw else done('pull_request')], MSHA: [done('push')]}, **ON)
        r, calls = ship(td, work)
        check(f'timeout ({label}): auto-merge switched off, record AUTO=0', r.returncode == 1 and is_off(td) and record(work, 'AUTO') == '0', r.stdout + r.stderr + calls)

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, runs={head: [PENDING]}, disarm_fails=True, **ON)
    r, calls = ship(td, work)
    check('switching off fails: said loudly, and the record keeps AUTO=1 so pushes stay blocked', r.returncode == 1 and 'could NOT be switched off' in r.stderr and record(work, 'AUTO') == '1', r.stderr)

# --resume stops (F2): each one switches auto-merge off
def agents_stub(work, body): (work / 'scripts/agents.py').write_text(body)
with armed_repo(recorded=False, unreadable=2) as (td, work, head):      # switched on outside this tool, and GitHub cannot be read when ship first asks
    (work / '.git' / 'ship-state-feat-x').write_text(f'PR=7\nSHA={head}\nPHASE=pushed\n')
    agents_stub(work, "import sys; sys.exit(1 if sys.argv[1] == 'ship-review' else 0)\n")
    r, calls = ship(td, work, args=('--resume',))
    check('--resume when GitHub cannot say whether auto-merge is on: it is switched off at the stop all the same', r.returncode == 1 and is_off(td), r.stderr + calls)
# the two other places that ask GitHub: an answer that cannot be read is never "off" there either
with armed_repo(recorded=False, unreadable=1, disarm_fails=True) as (td, work, head):
    g_(work, 'commit', '-q', '--allow-empty', '-m', 'new work')
    r, calls = ship(td, work)
    check('before a push, GitHub cannot say whether auto-merge is on: not pushed until it is confirmed off', r.returncode == 1 and 'not pushed' in r.stderr, r.stdout + r.stderr + calls)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    scenario(td, head, prs=[], unreadable=3, runs={head: [done('pull_request')]}, **ON)
    (td / 'stub' / 'armed').write_text('1')
    r, calls = ship(td, work, args=('title', '--no-merge'))
    check('at the merge step, GitHub cannot say whether auto-merge is on: it is switched off all the same', is_off(td), r.stdout + r.stderr + calls)
with armed_repo() as (td, work, head):
    agents_stub(work, "import sys; sys.exit(1 if sys.argv[1] == 'ship-review' else 0)\n")
    r, calls = ship(td, work, args=('--resume',))
    check('--resume without a fresh review: refused AND auto-merge switched off', r.returncode == 1 and 'no fresh review' in r.stderr and is_off(td) and record(work, 'AUTO') == '0', r.stderr + calls)
with armed_repo() as (td, work, head):
    agents_stub(work, "import subprocess, sys\nif sys.argv[1] == 'ship-review': subprocess.run('git -c user.name=t -c user.email=t@t commit -q --allow-empty -m moved', shell=True, check=True); print('ship: review record ok')\n")
    r, calls = ship(td, work, args=('--resume',))
    check('--resume when HEAD moved while resuming: auto-merge switched off', r.returncode == 1 and 'HEAD moved' in r.stderr and is_off(td), r.stderr + calls)
with armed_repo(recorded=False) as (td, work, head):
    g_(work, 'commit', '-q', '--allow-empty', '-m', 'local only')
    r, calls = ship(td, work, args=('--resume',))
    check('--resume with the folder at another commit (no local record either): auto-merge switched off', r.returncode == 1 and 'exact commit' in r.stderr and is_off(td), r.stderr + calls)
with armed_repo() as (td, work, head):
    agents_stub(work, "import sys; sys.exit(1 if sys.argv[1] == 'ship-acquire' else 0)\n")
    r, calls = ship(td, work, args=('--resume',))
    check('no turn in the ship queue: an armed PR is still switched off', r.returncode == 1 and is_off(td), r.stderr + calls)
with armed_repo() as (td, work, head):
    agents_stub(work, "import sys; sys.exit(1 if sys.argv[1] == 'ship-acquire' else 0)\n")
    other = background(['bash', '-c', 'sleep 600; true', 'ship.sh'])
    open(work / '.git' / 'ship-state-feat-x', 'a').write(f'RUNNER={other.pid}\n')
    r, calls = ship(td, work, args=('--resume',))
    check('a second run does not switch off the auto-merge of a ship that is still running', r.returncode == 1 and not is_off(td), r.stderr + calls)
    stop(other)
with armed_repo() as (td, work, head):
    (work / 'a.txt').write_text('dirty')
    r, calls = ship(td, work)
    check('a new ship that stops at a local check switches the old auto-merge off', r.returncode == 1 and 'uncommitted' in r.stderr and is_off(td), r.stderr + calls)
with armed_repo(disarm_fails=True) as (td, work, head):
    g_(work, 'commit', '-q', '--allow-empty', '-m', 'new work')
    r, calls = ship(td, work)
    check('a new ship never pushes onto a PR whose auto-merge it could not switch off', r.returncode == 1 and 'not pushed' in r.stderr
          and g_(work, 'ls-remote', 'origin', 'refs/heads/feat/x').stdout.split()[0] == head, r.stdout + r.stderr)

# F3: main turns red while GitHub holds the merge
for label, args, want_off in (('switched off', ('title',), True), ('kept on for the declared repair', ('title', '--fix-red-main', 'TEST repairs the red'), False)):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        start = RED_MAIN if '--fix-red-main' in args else GREEN_MAIN
        scenario(td, head, main=[start, start, RED_MAIN], runs={head: [PENDING, PENDING, done('pull_request')], MSHA: [done('push')]}, gh_merged=False, **ON)
        r, calls = ship(td, work, {'SHIP_TIMEOUT': '3'}, args=args)
        if want_off:
            check(f'main turns red during the auto-merge wait: {label}, at once', r.returncode == 1 and 'main is RED' in r.stderr and is_off(td) and calls.count(f'head_sha={head}') <= 1, r.stderr + calls)
        else:
            check(f'main red during the wait: {label}', 'not merged: main is RED' not in r.stderr and 'has not merged' in r.stderr, r.stderr + calls)

# cut off: SIGTERM runs the switch-off; SIGKILL cannot, so the record must hold the door
def interrupted(sig):
    t = tempfile.TemporaryDirectory(); td = pathlib.Path(t.name); work, head = setup(td)
    scenario(td, head, runs={head: [PENDING]}, **ON)
    env = {**os.environ, 'GH': f'python3 {td}/stub/gh.py', 'STUB_DIR': str(td / 'stub'), 'SHIP_REPO': 'o/r', 'SHIP_POLL': '0.1',
           'SHIP_TIMEOUT': '60', 'SHIP_TEST_CMD': 'true', 'SHIP_MIN_FREE_GB': '0', 'GIT_CONFIG_GLOBAL': '/dev/null'}
    p = background(['bash', 'scripts/ship.sh', 'title'], cwd=work, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.time() + 40
    while time.time() < end and not (td / 'stub' / f'n_{head}').exists(): time.sleep(0.05)
    if sig == signal.SIGKILL: os.killpg(p.pid, sig)
    else: p.send_signal(sig)
    p.wait(timeout=30)
    return t, td, work, head

t, td, work, head = interrupted(signal.SIGTERM)
check('cut off by SIGTERM: auto-merge switched off', is_off(td) and record(work, 'AUTO') == '0', record(work, 'AUTO'))
t.cleanup()

# the pre-push guard, through the REAL .githooks/pre-push and the REAL scripts/step_done.sh
def guard(work):
    (work / '.githooks').mkdir(exist_ok=True)
    for n in ('pre-push', 'verify_merges.sh', 'secret_patterns.sh', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / n, work / '.githooks' / n)
    (work / '.githooks/pre-push').chmod(0o755)
    shutil.copy(ROOT / 'scripts/step_done.sh', work / 'scripts/step_done.sh')
    for n in ('state.py', 'learn.py', 'pm.py'): (work / 'scripts' / n).write_text('')
    g_(work, 'config', 'core.hooksPath', '.githooks')
def remote_head(work): return (g_(work, 'ls-remote', 'origin', 'refs/heads/feat/x').stdout.split() or [''])[0]
def run_in(cwd, cmd, **env):
    e = {**{k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_TEAM_'))}, 'GIT_CONFIG_GLOBAL': '/dev/null', **env}
    return subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, timeout=60)

t, td, work, head = interrupted(signal.SIGKILL)
check('killed outright: the record still says AUTO=1', record(work, 'AUTO') == '1', record(work, 'AUTO'))
guard(work)
(work / 'later.txt').write_text('unreviewed')
r = run_in(work, ['bash', 'scripts/step_done.sh', 'a later agent step'])
check("step_done's push to an armed branch is refused and origin keeps the reviewed commit", r.returncode == 1 and 'auto-merge is on' in r.stderr + r.stdout
      and '--disarm' in r.stderr + r.stdout and remote_head(work) == head, r.stdout + r.stderr)
new = g_(work, 'rev-parse', 'HEAD').stdout.strip()
r = run_in(work, ['git', 'push', '-q', 'origin', 'HEAD:refs/heads/feat/x'])
check('a plain push under another refspec is refused too', r.returncode != 0 and remote_head(work) == head, r.stderr)
g_(work, 'switch', '-q', 'main'); g_(work, 'worktree', 'add', '-q', str(td / 'wt'), 'feat/x')
guard(td / 'wt')
r = run_in(td / 'wt', ['git', 'push', '-q', 'origin', 'feat/x'])
check('the guard holds from a linked worktree', r.returncode != 0 and 'auto-merge is on' in r.stderr and remote_head(work) == head, r.stderr)
r = run_in(work, ['git', 'push', '-q', 'origin', 'feat/x'], AGENT_TEAM_PREPUSH_TESTED=new)
check("the ship's own tested commit may be pushed", r.returncode == 0 and remote_head(work) == new, r.stderr)
t.cleanup()

# --disarm: the way out that the refusal names
with armed_repo() as (td, work, head):
    (work / 'a.txt').write_text('dirty')
    r, calls = ship(td, work, args=('--disarm',))
    check('--disarm switches auto-merge off and clears the record, even with a dirty tree', r.returncode == 0 and is_off(td) and record(work, 'AUTO') == '0', r.stdout + r.stderr)
    guard(work); g_(work, 'commit', '-qam', 'next step')
    r = run_in(work, ['git', 'push', '-q', 'origin', 'feat/x'])
    check('after --disarm the branch can be pushed', r.returncode == 0, r.stderr)
with armed_repo(disarm_fails=True) as (td, work, head):
    r, calls = ship(td, work, args=('--disarm',))
    check('--disarm that cannot switch it off exits 1 and keeps the block', r.returncode == 1 and record(work, 'AUTO') == '1', r.stdout + r.stderr)
with armed_repo(gh_merged=True, disarm_fails=True) as (td, work, head):
    r, calls = ship(td, work, args=('--disarm',))
    check('--disarm on a PR GitHub already merged clears the record', r.returncode == 0 and record(work, 'AUTO') == '0' and 'already merged' in r.stdout, r.stdout + r.stderr)

# F10: any workflow can satisfy the required check, so a change to any of them is a change to the checks
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td)
    (work / '.github/workflows').mkdir(parents=True); (work / '.github/workflows/other.yml').write_text('jobs: {}\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'workflow'); scenario(td, head)
    r, calls = ship(td, work)
    check('checks-changed: a new or edited workflow counts', r.returncode == 1 and '.github/workflows/other.yml' in r.stderr and calls == '', r.stderr)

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
    for n in ('secret-patterns.txt', 'secret_patterns.sh', 'secret_patterns.py', 'verify_merges.sh'): shutil.copy(ROOT / '.githooks' / n, work / '.githooks' / n)   # the shared reader lives beside the list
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
REAL_ARGS = ('title', '--checks-changed', 'TEST ONLY: the real session scripts are copied in')      # adapter.py is on the changed-checks list
env_real = {'HOME': os.environ.get('HOME', '/tmp'), 'CLAUDE_PROJECT_DIR': ''}
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = real_session_repo(td, ignore_ledger=True)
    scenario(td, head, runs={head: [done('pull_request')], MSHA: [done('push')]})
    r, calls = ship(td, work, args=REAL_ARGS, extra_env={'CLAUDE_PROJECT_DIR': str(work)})
    check('R1: with the REAL session.sh end, ship.sh gets past it and ships', r.returncode == 0 and 'Handoff complete' in r.stdout and 'SHIPPED' in r.stdout, r.stdout + r.stderr)
    check('R1: the real session.sh end left no tracked file changed', g_(work, 'status', '--porcelain', '--untracked-files=no').stdout == '')
# R1 (rebuilt, join 1): a check of the test's OWN that writes a tracked file (a tracked sessions/ledger file, as the old session.sh end did) is named with the file and the command
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = real_session_repo(td, ignore_ledger=False)
    scenario(td, head)
    stub_check = 'echo more >> sessions/ledger/feat-x.csv'
    r, calls = ship(td, work, args=REAL_ARGS, extra_env={'CLAUDE_PROJECT_DIR': str(work), 'SHIP_SESSION_CMD': stub_check})
    check('R1: a stub check that writes a tracked file stops ship.sh, naming the file and the command', r.returncode == 1 and 'sessions/ledger/feat-x.csv' in r.stderr and stub_check in r.stderr and calls == '', r.stdout + r.stderr)
    check('R1: the scratch repo holds .githooks/ (no "No such file" from lib.sh)', 'No such file' not in r.stdout + r.stderr, r.stdout + r.stderr)

# --- fresh review 2 (G1: an unreviewed commit merged while the ship is alive and armed) ---
X = 'x' * 40
CANCELLED = {'workflow_runs': [run_('pull_request', 'completed', 'cancelled')]}
def timed(label_seq, **kw):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = setup(td)
        scenario(td, head, runs={head: label_seq, MSHA: [done('push')]}, **dict(ON, **kw))
        t0 = time.time(); r, calls = ship(td, work, {'SHIP_TIMEOUT': '30'}); secs = time.time() - t0
        return r, calls, head, is_off(td), record(work, 'AUTO'), secs

r, calls, head, off, auto, secs = timed([PENDING], moved_to=X)
check('G1: head moved right after arming: stopped at once, auto-merge off, no wait', r.returncode == 1 and X in r.stderr and off and auto == '0'
      and calls.count(f'head_sha={head}') == 0 and secs < 20, f'{secs} {r.stderr}')
r, calls, head, off, auto, secs = timed([CANCELLED], moved_to=X, moved_after=2)
check('G1: head moved and the checked run cancelled: stopped within one poll, auto-merge off, never "no finished run"', r.returncode == 1 and X in r.stderr and off and auto == '0'
      and calls.count(f'head_sha={head}') <= 2 and 'no finished' not in r.stderr and secs < 20, f'{secs} {r.stderr}')
r, calls, head, off, auto, secs = timed([CANCELLED], moved_to=X, moved_after=1, gh_merged=True)
check('G1: GitHub already merged the moved head: stopped, says it is not the checked commit, never SHIPPED', r.returncode == 1 and 'SHIPPED' not in r.stdout
      and 'NOT the commit this ship checked' in r.stderr and secs < 20, f'{secs} {r.stderr}')
r, calls, head, off, auto, secs = timed([CANCELLED])
check('G1: a cancelled run on the checked commit is a stop reason, not a silent wait', r.returncode == 1 and 'CANCELLED' in r.stderr and '--resume' in r.stderr
      and off and calls.count(f'head_sha={head}') == 2 and secs < 20, f'{secs} {r.stderr}')
r, calls, head, off, auto, secs = timed([CANCELLED, done('pull_request')], gh_merged=False)
check('a single cancelled reading (a run being replaced) does not stop the ship', 'CANCELLED' not in r.stderr and calls.count(f'head_sha={head}') >= 2, r.stderr)
r, calls, head, off, auto, secs = timed([PENDING], gh_merged=True)
check('G1: armed and merged at the checked commit while the run still reads pending: merged_now, main watched', r.returncode == 0 and 'SHIPPED' in r.stdout
      and calls.count(f'head_sha={head}') == 0 and 'pulls/7/merge' not in calls, r.stdout + r.stderr)

# G1a: a push whose hook read AUTO=0 before the ship armed (the record turns AUTO=1 while the repo test runs)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td); guard(work)
    g_(work, 'push', '-q', '--no-verify', 'origin', 'feat/x')
    (work / 'tests').mkdir(exist_ok=True)      # one of the hook's quick checks: the record turns AUTO=1 while it runs
    (work / 'tests/test_append_only.py').write_text(f"open(r'{work}/.git/ship-state-feat-x', 'w').write('PR=7\\nAUTO=1\\n')\n")
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'next step')
    r = run_in(work, ['git', 'push', '-q', 'origin', 'feat/x'])
    check('G1: armed during the hook\'s checks: the push is refused and origin does not move', r.returncode != 0 and 'auto-merge is on' in r.stderr and remote_head(work) == head, r.stdout + r.stderr)

# G2: --resume records the commit it now checks
with armed_repo() as (td, work, head):
    (work / '.git' / 'ship-state-feat-x').write_text(f'PR=7\nSHA={"o" * 40}\nPHASE=pushed\nAUTO=0\n'); (td / 'stub' / 'armed').unlink()
    scenario(td, head, prs=[MINE(head)], runs={head: [done('pull_request')], MSHA: [done('push')]}, auto=False)
    r, calls = ship(td, work, args=('--resume',))
    check('G2: --resume updates the recorded SHA to the commit it checks', r.returncode == 0 and record(work, 'SHA') == head, record(work, 'SHA') + r.stderr)

# G5: the way out when GitHub cannot confirm
with armed_repo(disarm_fails=True) as (td, work, head):
    r, calls = ship(td, work, args=('--disarm', '--force-local-clear'))
    check('G5: --force-local-clear clears the local block, loudly', r.returncode == 0 and record(work, 'AUTO') == '0' and 'WITHOUT' in r.stderr and '!!!' in r.stderr, r.stdout + r.stderr)
with armed_repo() as (td, work, head):
    r, calls = ship(td, work, args=('--force-local-clear', 'title'))
    check('G5: --force-local-clear without --disarm is refused', r.returncode == 1 and 'only goes with --disarm' in r.stderr and record(work, 'AUTO') == '1', r.stderr)

# G7: a switch-off that fails keeps the ship queue
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = setup(td); log = td / 'lock.log'
    agents_stub(work, f"import sys; open(r'{log}', 'a').write(' '.join(sys.argv[1:]) + '\\n'); print('ship: review record ok')\n")
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'agents stub'); head = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    scenario(td, head, runs={head: [{'workflow_runs': [run_('pull_request', 'completed', 'failure')]}]}, disarm_fails=True, **ON)
    r, calls = ship(td, work, args=('title', '--checks-changed', 'TEST ONLY: agents stub'))      # agents.py is on the changed-checks list (PILOT_LESSONS 224)
    lines = log.read_text().splitlines()
    check('G7: disarm failed: the queue lock is not released and its phase holds it', r.returncode == 1 and not any(l.startswith('ship-release') for l in lines)
          and lines[-1] == 'ship-phase feat/x pushed', f'{lines} {r.stderr}')

# --prepare: stale generated pages are rebuilt and ONLY they are committed, by hand and at the start of every ship
GEN = {'evals.py': ("if sys.argv[1:3] == ['lessons', '--write']: w('evals/LESSONS_INDEX.md')\nif sys.argv[1:3] == ['cards', '--write']: w('learning/agents/a.md')\n"
                    "if '--check' in sys.argv: sys.exit(0 if ok({'lessons': 'evals/LESSONS_INDEX.md', 'cards': 'learning/agents/a.md'}[sys.argv[1]]) else 1)\n"),
       'rules.py': "if sys.argv[1] == 'build': w('channel/CURRENT_RULES.md')\n",
       'state.py': "if sys.argv[1] == 'write': w('content/BOARD.md')\nif sys.argv[1] == 'check' and not ok('content/BOARD.md'): print('  - content/BOARD.md'); sys.exit(1)\n"}
PAGES = ['channel/CURRENT_RULES.md', 'content/BOARD.md', 'evals/LESSONS_INDEX.md', 'learning/agents/a.md']
def stale_repo(td):
    work, head = setup(td)
    for n, body in GEN.items():
        (work / 'scripts' / n).write_text("import sys, pathlib\ndef ok(p): return pathlib.Path(p).read_text() == 'fresh'\n"
                                          "def w(p): q = pathlib.Path(p); q.parent.mkdir(parents=True, exist_ok=True); q.write_text('fresh')\n" + body)
    for f in PAGES: (work / f).parent.mkdir(parents=True, exist_ok=True); (work / f).write_text('stale')
    (work / '.gitignore').write_text('__pycache__/\n')
    g_(work, 'add', '-A'); g_(work, 'commit', '-qm', 'stale pages'); g_(work, 'config', 'user.name', 't'); g_(work, 'config', 'user.email', 't@t')
    (work / 'notes.txt').write_text('mine')          # untracked and not a generated page
    return work, g_(work, 'rev-parse', 'HEAD').stdout.strip()
changed = lambda work, a: sorted(g_(work, 'diff', '--name-only', a, 'HEAD').stdout.split())
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head)
    r, calls = ship(td, work, args=('--prepare',))
    check('--prepare commits exactly the generated pages, no gh call, nothing else', r.returncode == 0 and changed(work, head) == PAGES and calls == ''
          and (work / 'notes.txt').exists() and 'notes.txt' not in g_(work, 'ls-files').stdout, r.stdout + r.stderr)
    new = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    r, calls = ship(td, work, args=('--prepare',))
    check('--prepare a second time commits nothing', r.returncode == 0 and g_(work, 'rev-parse', 'HEAD').stdout.strip() == new, r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head)
    (work / 'a.txt').write_text('dirty')
    r, calls = ship(td, work, args=('--prepare',))
    check('--prepare refuses a dirty tree', r.returncode == 1 and 'uncommitted' in r.stderr and g_(work, 'rev-parse', 'HEAD').stdout.strip() == head, r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head)
    r, calls = ship(td, work, args=('--preflight',))
    check('a preflight prepares nothing', g_(work, 'rev-parse', 'HEAD').stdout.strip() == head, r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head)
    r, calls = ship(td, work)
    new = g_(work, 'rev-parse', 'HEAD').stdout.strip()
    check('a real ship with stale pages prepares first, passes, and pushes the prepared commit', new != head and changed(work, head) == PAGES and f'pushing feat/x ({new})' in r.stdout, r.stdout + r.stderr)

# fresh review 3: H1 prepare never commits a page the generators did not write; H3 a failing generator commits nothing; H10 the preflight dry run
def scratch(work):      # another chat's untracked session notes and a scratch page: they match the generated patterns
    files = {'sessions/active/someone-else.md': 'Branch: other/branch\nhand notes from another chat\n', 'projects/zz/STATE.md': 'a scratch page'}
    for f, text in files.items(): (work / f).parent.mkdir(parents=True, exist_ok=True); (work / f).write_text(text)
    return files
now = lambda work: g_(work, 'rev-parse', 'HEAD').stdout.strip()
status = lambda work: g_(work, 'status', '--porcelain', '--untracked-files=all').stdout
for label, args in (('--prepare', ('--prepare',)), ('a real ship', ('title',))):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head); files = scratch(work)
        r, calls = ship(td, work, args=args)
        check(f'H1: {label} refuses when a matching page was untracked before, commits and changes nothing',
              r.returncode == 1 and now(work) == head and all((work / f).read_text() == x for f, x in files.items()) and all(f in r.stderr for f in files)
              and (work / 'content/BOARD.md').read_text() == 'stale' and '/merge' not in calls and 'pushing' not in r.stdout, r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); g_(work, 'rm', '-q', 'content/BOARD.md'); g_(work, 'commit', '-qm', 'no board yet'); head = now(work); scenario(td, head)
    r, calls = ship(td, work, args=('--prepare',))
    check('H1: a page the generators newly create is committed', r.returncode == 0 and changed(work, head) == PAGES, r.stdout + r.stderr)
for label, args in (('--prepare', ('--prepare',)), ('a real ship', ('title',))):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, head = stale_repo(td)
        with open(work / 'scripts/rules.py', 'a') as fh: fh.write("if sys.argv[1] == 'build': sys.exit('boom in rules')\n")
        g_(work, 'commit', '-qam', 'a generator that fails'); head = now(work); scenario(td, head)
        r, calls = ship(td, work, args=args)
        check(f'H3: {label} fails when a generator fails and commits nothing', r.returncode == 1 and now(work) == head and 'boom in rules' in r.stderr
              and 'rules.py build' in r.stderr and 'pushing' not in r.stdout, r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, head = stale_repo(td); scenario(td, head); before = status(work)
    r, calls = ship(td, work, args=('--preflight',))
    out = r.stdout + r.stderr
    check('H10: a preflight reports what a ship would rebuild and writes nothing', 'would rebuild' in out and all(x in out for x in ('content/BOARD.md', 'evals/LESSONS_INDEX.md', 'lesson cards'))
          and now(work) == head and status(work) == before and all((work / f).read_text() == 'stale' for f in PAGES), out)
    scratch(work); r, calls = ship(td, work, args=('--preflight',))
    check('H10: a preflight says a real ship will refuse the untracked page', 'projects/zz/STATE.md' in r.stderr and 'refuse' in r.stderr and now(work) == head, r.stdout + r.stderr)

end = time.time() + 5       # something already on its way out may take a moment
while (left := tempcap.carrying(TAG)) and time.time() < end: time.sleep(0.1)
check('nothing this test (or a ship it ran) started is still running', not left,
      [pathlib.Path(f'/proc/{i}/cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace') for i in left if pathlib.Path(f'/proc/{i}').exists()])
for i in left:
    try: os.kill(i, signal.SIGKILL)
    except ProcessLookupError: pass
print('\n'.join(fails) if fails else 'ship tests: all passed')
sys.exit(1 if fails else 0)
