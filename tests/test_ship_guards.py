"""The refusals ship.sh makes before it does anything: each stops there, in its own words, with nothing pushed. Run: python3 tests/test_ship_guards.py
(Mutation table, 24 Dec 2026: these could be taken out with every test green.)"""
import os, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

b = Box(('ship.sh', 'ship_state.jq', 'agents.py', 'review_after.py', 'clock.py'))
b.put('.gitignore', '__pycache__/\n'); b.save('ignore'); b.put('code.py', 'a = 2\n'); b.save('work')
train_list = b.td / 'train.txt'; train_list.write_text(f'feat/x {b.g("rev-parse", "HEAD")}\n')
SELF = 'ran the changed line by hand'


def stops(name, words, *args, **env):
    r = sh(b.w, 'bash', 'scripts/ship.sh', 'title', *args, GH='false', SHIP_REPO='o/r', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true', **env)
    pushed = sh(b.td / 'o.git', 'git', 'rev-parse', '-q', '--verify', f'refs/heads/{b.g("branch", "--show-current")}').returncode == 0
    check(name, r.returncode == 1 and words in r.stderr and not pushed, f'rc={r.returncode} pushed={pushed} {r.stdout[-200:]} {r.stderr[-1500:]}')


stops('--train on a branch that is not a train', 'only for a train/ branch', '--train', str(train_list))
stops('--review-after together with --no-review-check', 'do not go together', '--review-after', SELF, '--no-review-check', 'no reviewer at hand')
b.g('switch', '-q', '-c', 'train/t')
stops('--train with --no-review-check: a train is never shipped unreviewed', 'every branch in a train has its own review', '--train', str(train_list), '--no-review-check', 'no reviewer at hand')
stops('--train with --review-after', 'every branch in a train has its own review', '--train', str(train_list), '--review-after', SELF)
b.g('switch', '-q', 'feat/x')
d = b.td / 'bin'; d.mkdir(); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" fetch -q origin main "*) exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
stops('--review-after when main cannot be fetched: the record of reviews owed would be old', 'needs main as it is now', '--review-after', SELF, PATH=f'{d}:' + os.environ['PATH'])

# --- stops further on: each has one branch of its own
b.g('switch', '-q', 'main'); b.put('tests/test_x.py', 'assert 1\n'); b.put('sessions/active/old.md', 'Status: done\n'); b.save('a test and a finished session'); b.g('push', '-q', 'origin', 'main')


def branch(name):
    b.g('reset', '-q', '--hard'); b.g('clean', '-qfd'); b.g('switch', '-q', '-C', name, 'main'); b.put('code.py', f'a = "{name}"\n'); b.save(name)


def pushed(): return sh(b.td / 'o.git', 'git', 'rev-parse', '-q', '--verify', f'refs/heads/{b.g("branch", "--show-current")}').returncode == 0
NOREV = ('--no-review-check', 'no reviewer at hand')
STUB = ('--checks-changed', 'a stub stands in for the real one here')
FAILS = 'import sys; print("stub refuses"); sys.exit(1)\n'

branch('g/checks'); b.put('.gitleaksignore', 'x\n'); b.save('a check changed')
stops('a branch that changes a check must say why', 'say why', *NOREV)

branch('g/rounds'); b.put('scripts/fix_rounds.py', FAILS); b.save('rounds')
stops('the fix-rounds rule refuses the ship', 'the fix-rounds rule', *NOREV, *STUB)
r = sh(b.w, 'bash', 'scripts/ship.sh', '--preflight-fast', *STUB, GH='false', SHIP_REPO='o/r', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true')
check('a fast preflight with a failure ends in failure, never OK', r.returncode == 1 and 'FAST CHECKS FAILED' in r.stderr and 'FAST PREFLIGHT OK' not in r.stdout, f'rc={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}')

branch('g/testcmd')
stops('the extra repo check writes a tracked file', 'changed tracked file', *NOREV, SHIP_TEST_CMD='echo x >> code.py')
branch('g/state'); b.put('scripts/state.py', 'import sys\nif sys.argv[1:] == ["check"]: open("code.py", "a").write("# written by a check\\n")\n'); b.save('state')
r_ = sh(b.w, sys.executable, 'scripts/state.py', 'write')
stops('the state check writes a tracked file', 'changed tracked file', *NOREV)

# the record of a review owed
branch('g/record'); real = (b.w / 'scripts/review_after.py').read_text()
OK_ = 'print("review-after: " + ("allowed" if sys.argv[1] == "check" else "nothing overdue"))\n'      # a verdict is its words
b.put('scripts/review_after.py', 'import sys\nif sys.argv[1] == "record": print("stub refuses"); sys.exit(1)\n' + OK_); b.save('record fails')
stops('the review debt cannot be recorded: nothing is pushed without it', 'could not be recorded', '--review-after', SELF, *STUB)
b.g('switch', '-q', 'main')
b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\n'); b.save('debt log'); b.g('push', '-q', 'origin', 'main')
branch('g/commit'); b.put('scripts/review_after.py', 'import sys\nif sys.argv[1] == "record": open("ops/review_debt.csv", "a").write("x\\n")\n' + OK_); b.save('record writes')
(d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" commit -qm review-after:"*) exit 1 ;; esac\nexec {shutil.which("git")} "$@"\n')
stops('the review debt cannot be committed: nothing is pushed without it', 'could not be committed', '--review-after', SELF, *STUB, PATH=f'{d}:' + os.environ['PATH'])

# staged work of the chat is never swept into the commit that archives finished sessions, nor into a rebuild
branch('g/staged'); b.put('other.py', 'o = "half done"\n'); b.g('add', 'other.py'); head = b.g('rev-parse', 'HEAD')
stops('uncommitted work: the ship stops', 'uncommitted changes', *NOREV)
check('and it committed none of it: the branch has not moved', b.g('rev-parse', 'HEAD') == head and b.g('diff', '--cached', '--name-only') == 'other.py', b.g('log', '--oneline', '-3'))

branch('g/preflight')
r = sh(b.w, 'bash', 'scripts/ship.sh', '--preflight', *NOREV, GH='false', SHIP_REPO='o/r', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='false')
check('a full preflight with a failure ends there: nothing is pushed', r.returncode == 1 and 'PREFLIGHT FAILED' in r.stderr and not pushed(), f'rc={r.returncode} {r.stdout[-300:]} {r.stderr[-500:]}')

b.close()
print(f'\n{len(fails)} failed: {fails}' if fails else '\nship guards ok')
sys.exit(1 if fails else 0)
