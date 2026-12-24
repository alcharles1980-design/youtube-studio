"""A merge of main needs no new review unless both sides changed the same code (Albert, 23 Dec 2026 20:28 ET, "Yes, skip it"), and the ship
stops at once on an unmergeable pull request and re-runs a setup-only red job once. Run: python3 tests/test_fast_merge.py"""
import contextlib, json, os, pathlib, shutil, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, env, check, fails

@contextlib.contextmanager
def reviewed_branch(mine, main):
    b = Box()
    try:
        mine(b); b.save('mine'); b.reviewed(); b.on_main(lambda: main(b)); yield b
    finally: b.close()

A = lambda b: (b.put('both.py', 'mine\n2\n3\n4\n5\n6\n7\n8\n'), b.add('memory/DECISIONS.md', '- mine'), b.add('ops/fix_rounds.csv', 'mine'))

with reviewed_branch(A, lambda b: (b.put('other.py', 'o = 2\n'), b.add('memory/DECISIONS.md', '- main'), b.add('ops/fix_rounds.csv', 'main'))) as b:
    b.merge(); b.put('memory/DECISIONS.md', '# D\n- old\n- main\n- mine\n'); b.put('ops/fix_rounds.csv', 'h\nr0\nmain\nmine\n')      # merge_main.sh's order
    sh(b.w, 'git', 'commit', '-qam', 'order'); r = b.covered()
    check('main merged, only record lines changed on both sides (main first): no new review', r.returncode == 0, r.stderr)
    b.add('memory/DECISIONS.md', '- slipped in after'); b.save('x'); r = b.covered()
    check('a decision line written after the review still needs one', r.returncode != 0 and 'DECISIONS.md' in r.stderr, r.stdout + r.stderr)

with reviewed_branch(A, lambda b: b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nmain\n')) as b:
    r = b.merge(); assert r.returncode == 0, r.stderr; r = b.covered()
    check('a code file changed on both sides (merged cleanly) needs a review', r.returncode != 0 and 'both.py' in r.stderr, r.stdout + r.stderr)

with reviewed_branch(A, lambda b: b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nmain\n')) as b:
    sh(b.w, 'git', 'merge', '--no-edit', '-q', '-s', 'ours', 'origin/main'); r = b.covered()
    check("a merge that keeps the branch's copy and drops main's change needs a review", r.returncode != 0 and 'both.py' in r.stderr, r.stdout + r.stderr)

with reviewed_branch(A, lambda b: (b.put('other.py', 'o = 2\n'), b.put('new_on_main.py', 'n = 1\n'))) as b:
    sh(b.w, 'git', 'merge', '--no-edit', '-q', '-s', 'ours', 'origin/main'); r = b.covered()
    check('a merge that throws away what main brought (no diff from the reviewed commit) needs a review', r.returncode != 0 and 'other.py' in r.stderr and 'new_on_main.py' in r.stderr, r.stdout + r.stderr)


with reviewed_branch(A, lambda b: b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nmain\n')) as b:
    r = b.covered()
    check('the same code file changed on main and on the branch needs a review also when main was never merged here', r.returncode != 0 and 'both.py' in r.stderr, r.stdout + r.stderr)


# ---- the ship: an unmergeable pull request, and a red run that never reached a test ----
STUB = r'''#!/usr/bin/env python3
import json, os, sys
d = os.environ['STUB_DIR']; args = sys.argv[1:]
sc = json.load(open(d + '/sc.json'))
open(d + '/calls.log', 'a').write(' '.join(args) + '\\n')
rerun = os.path.exists(d + '/rerun')
path = next((a for a in args[1:] if a.startswith('repos/')), '')
def reads(k):
    f = d + '/n_' + k; n = int(open(f).read()) if os.path.exists(f) else 0; open(f, 'w').write(str(n + 1)); return n
def run(event, concl, att=1): return {'id': 5, 'name': 'validate-agent-team', 'event': event, 'status': 'completed', 'conclusion': concl, 'run_attempt': att}
if args[:2] == ['run', 'rerun']: open(d + '/rerun', 'w').write('1'); sys.exit(0)
if '/merge' in path: print(json.dumps({'sha': 'm' * 40, 'merged': True})); sys.exit(0)
if '/pulls?' in path: print('[]'); sys.exit(0)
if path.endswith('/pulls'): print('{"number": 7}'); sys.exit(0)
if path == 'repos/o/r/pulls/7':
    dirty = sc.get('dirty_after') is not None and reads('pr') >= sc['dirty_after']
    print(json.dumps({'mergeable': not dirty, 'mergeable_state': 'dirty' if dirty else 'clean', 'merged': False, 'auto_merge': None})); sys.exit(0)
if path.startswith('repos/o/r/actions/runs/5/jobs'):
    print(json.dumps({'jobs': [{'id': 11, 'name': 'shard (3)', 'conclusion': 'failure', 'steps': [{'name': sc.get('step', "Repo's own tests"), 'conclusion': 'failure'}]},
                               {'id': 12, 'name': 'test', 'conclusion': 'failure', 'steps': [{'name': 'Every job passed', 'conclusion': 'failure'}]}]})); sys.exit(0)
if path.startswith('repos/o/r/actions/jobs/11/logs'): print(sc['log']); sys.exit(0)
if 'branch=main' in path: print('{"workflow_runs": []}'); sys.exit(0)
if '/actions/runs' in path:
    if 'head_sha=' + 'm' * 40 in path: print(json.dumps({'workflow_runs': [run('push', 'success')]})); sys.exit(0)
    if sc.get('pending'): print(json.dumps({'workflow_runs': [dict(run('pull_request', None), status='in_progress')]})); sys.exit(0)
    if rerun and sc.get('second') and reads('second') >= 2: print(json.dumps({'workflow_runs': [run('pull_request', sc['second'], 2)]})); sys.exit(0)
    print(json.dumps({'workflow_runs': [run('pull_request', 'failure', sc.get('att', 1))]})); sys.exit(0)
print('{}')
'''

def ship(sc):
    b = Box(('ship.sh', 'ship_state.jq'))
    try:
        b.put('code.py', 'a = 2\n'); b.save('change'); (b.td / 'stub').mkdir(); (b.td / 'stub/gh.py').write_text(STUB); (b.td / 'stub/sc.json').write_text(json.dumps(sc))
        t0 = time.time()
        r = sh(b.w, 'bash', 'scripts/ship.sh', 'title', GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_POLL='0.1',
               SHIP_TIMEOUT='20', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true')
        return r, (b.td / 'stub/calls.log').read_text(), time.time() - t0
    finally: b.close()

r, calls, secs = ship({'pending': True, 'dirty_after': 2})
check('a pull request that turns unmergeable stops the ship at once and says how to merge main', r.returncode == 1 and 'bash scripts/merge_main.sh' in r.stderr and secs < 15, f'{secs:.0f}s {r.stderr[-500:]}')
SETUP = '2026 repo_ci: setup\\nE: Failed to fetch mirror'
r, calls, secs = ship({'log': SETUP, 'second': 'success'})
check('a job that failed only in setup is re-run once, and the ship goes on when it is green', r.returncode == 0 and calls.count('run rerun 5 --repo o/r --failed') == 1
      and 'SHIPPED' in r.stdout and 'only in its setup step' in r.stderr, r.stdout + r.stderr[-600:])
r, calls, secs = ship({'log': SETUP, 'second': 'failure'})
check('red again on the second try: no third', r.returncode == 1 and calls.count('run rerun') == 1 and 'is RED' in r.stderr, r.stderr[-600:])
r, calls, secs = ship({'log': 'repo_ci: setup\\nrepo_ci: python3 tests/check_repo.py\\nFAIL x'})
check('a red test run is never re-run', r.returncode == 1 and 'run rerun' not in calls and 'is RED' in r.stderr, r.stderr[-600:])
r, calls, secs = ship({'step': 'Run sudo apt-get install -y jq && pip install -r requirements-agent-team.txt', 'log': '', 'second': 'success'})
check('a failed install step of the static or hooks job counts as setup', r.returncode == 0 and calls.count('run rerun') == 1, r.stderr[-600:])

r, calls, secs = ship({'log': SETUP, 'second': 'success', 'att': 2})
check('a run already on its second try is not re-run again (a --resume allows no third)', r.returncode == 1 and 'run rerun' not in calls, r.stderr[-600:])
line = [l for l in (ROOT / '.agent-team.yaml').read_text().splitlines() if l.startswith('test:')]
check('the test line starts with python3: setup-only detection reads "repo_ci: python3 "', bool(line) and line[0].split()[1] == 'python3', str(line))

# a git read the review check cannot make refuses (it never skips the both-sides check); a fingerprint list both sides changed needs a review
for what, when in (('the reviewed commit and main', lambda old: f'*" merge-base {old} "*'), ('the branch and main', lambda old: '*" merge-base HEAD "*'), ('the tip of main', lambda old: '*"origin/main^{commit} "*')):
    with reviewed_branch(A, lambda b: b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nmain\n')) as b:
        old = b.g('rev-parse', 'HEAD'); b.merge(); d = b.td / 'bin'; d.mkdir(); n = d / 'seen'
        def run(fail_at):      # the matching call number FAIL_AT fails (0: none); -> (the run, how many matched)
            n.write_text(''); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in {when(old)}) echo x >> {n}; [ $(wc -l < {n}) -eq {fail_at} ] && exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
            return sh(b.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x', PATH=f'{d}:' + os.environ['PATH']), len(n.read_text().split())
        r, count = run(run(0)[1])      # the LAST such call is the one inside the review check (earlier ones ask where the branch left main)
        check(f'review check: a git that cannot read {what} refuses', count > 0 and r.returncode != 0 and 'failed' in r.stderr, r.stdout + r.stderr)
with reviewed_branch(lambda b: (b.put('.gitleaksignore', 'mine-fp\n')), lambda b: b.put('.gitleaksignore', 'main-fp\n')) as b:
    b.merge(); b.put('.gitleaksignore', 'main-fp\nmine-fp\n'); b.save('both fingerprints'); r = b.covered()
    check('a fingerprint list changed on both sides needs a review', r.returncode != 0 and '.gitleaksignore' in r.stderr, r.stdout + r.stderr)

# recording a review: each refusal says its own reason (not a later traceback)
b = Box(); sha = b.g('rev-parse', 'HEAD'); (b.td / 'r.md').write_text(f'{sha[:8]}\nVerdict: PASS\n')
for name, args, word in (('a report that is not there is named', (str(b.td / 'none.md'), sha), 'no such report file'), ('a commit that is not there is named', (str(b.td / 'r.md'), 'f' * 40), 'no commit')):
    r = sh(b.w, sys.executable, 'scripts/agents.py', 'reviewed', 'feat/x', *args)
    check(name, r.returncode != 0 and word in r.stderr and 'Traceback' not in r.stderr, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# nothing to judge from, and a reviewed commit that left the branch: each refused in its own words
b = Box(); b.put('code.py', 'a = 2\n'); b.save('mine'); b.reviewed(); b.g('commit', '-q', '--amend', '-m', 'rewritten'); r = b.covered()
check('a reviewed commit that is no longer in the branch is not a review', r.returncode != 0 and 'not part of this branch' in r.stderr, r.stdout + r.stderr)
b.g('update-ref', '-d', 'refs/remotes/origin/main'); b.g('branch', '-q', '-D', 'main'); r = b.covered()
check('with no main to judge from, the review check says so and refuses', r.returncode != 0 and 'git cannot find where' in r.stderr, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

print('\n'.join(fails) if fails else 'fast merge ok'); sys.exit(1 if fails else 0)
