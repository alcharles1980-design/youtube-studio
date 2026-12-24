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
    check(name, r.returncode == 1 and words in r.stderr and not pushed, f'rc={r.returncode} pushed={pushed} {r.stdout[-200:]} {r.stderr[-400:]}')


stops('--train on a branch that is not a train', 'only for a train/ branch', '--train', str(train_list))
stops('--review-after together with --no-review-check', 'do not go together', '--review-after', SELF, '--no-review-check', 'no reviewer at hand')
b.g('switch', '-q', '-c', 'train/t')
stops('--train with --no-review-check: a train is never shipped unreviewed', 'every branch in a train has its own review', '--train', str(train_list), '--no-review-check', 'no reviewer at hand')
stops('--train with --review-after', 'every branch in a train has its own review', '--train', str(train_list), '--review-after', SELF)
b.g('switch', '-q', 'feat/x')
d = b.td / 'bin'; d.mkdir(); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" fetch -q origin main "*) exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
stops('--review-after when main cannot be fetched: the record of reviews owed would be old', 'needs main as it is now', '--review-after', SELF, PATH=f'{d}:' + os.environ['PATH'])

b.close()
print(f'\n{len(fails)} failed: {fails}' if fails else '\nship guards ok')
sys.exit(1 if fails else 0)
