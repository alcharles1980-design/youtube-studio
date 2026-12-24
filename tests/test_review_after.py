"""Ship first, review after (Albert, 23 Dec 2026 20:28 ET: "Yes, review after"): only small low-risk changes, one debt at a time.
scripts/review_after.py + scripts/ship.sh --review-after. Run: python3 tests/test_review_after.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

SELF = 'ran the changed function by hand'
STUB = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]; path = next((a for a in args[1:] if a.startswith('repos/')), '')
ok = lambda ev: {'id': 1, 'name': 'validate-agent-team', 'event': ev, 'status': 'completed', 'conclusion': 'success'}
if '/merge' in path: print(json.dumps({'sha': 'm' * 40, 'merged': True}))
elif '/pulls?' in path: print('[]')
elif path.endswith('/pulls'): print('{"number": 7}')
elif '/pulls/' in path: print('{"mergeable": true}')
elif 'branch=main' in path: print('{"workflow_runs": []}')
elif 'head_sha=' in path: print(json.dumps({'workflow_runs': [ok('pull_request'), ok('push')]}))
else: print('{}')
'''

def box():
    b = Box(('ship.sh', 'ship_state.jq', 'agents.py', 'review_after.py', 'clock.py'))
    b.g('switch', '-q', 'main'); b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\n'); b.put('tests/test_x.py', 'assert 1\n')
    b.put('pipeline/paidjob.py', 'x = 1\n'); b.put('pipeline/qa/lint.py', 'y = 1\n'); b.put('.gitignore', '__pycache__/\n'); b.save('tree'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', '-C', 'feat/x')
    return b

def may(b, change):
    b.g('switch', '-q', '-C', 'feat/x', 'main'); change(b); b.save('c')
    r = sh(b.w, sys.executable, 'scripts/review_after.py', 'check', '--base', 'origin/main')
    return r.returncode == 0, r.stdout + r.stderr

b = box()
ok, out = may(b, lambda b: b.put('pipeline/qa/lint.py', 'y = 2\n')); check('a small change to a lint is allowed', ok, out)
ok, out = may(b, lambda b: b.put('code.py', ''.join(f'a{i} = 1\n' for i in range(59)))); check('60 changed lines: allowed', ok, out)
ok, out = may(b, lambda b: b.put('code.py', ''.join(f'a{i} = 1\n' for i in range(60)))); check('61 changed lines: refused', not ok and 'over the limit' in out, out)
ok, out = may(b, lambda b: b.put('sessions/notes.md', 'n\n' * 500)); check('record pages do not count', ok, out)
for path in ('pipeline/paidjob.py', 'pipeline/render/x.py', 'pipeline/cloudjobs/x.py', 'pipeline/publish/x.py', 'pipeline/imagery/media_sync.py', 'scripts/approve.py',
             'ops/engine.json', 'memory/APPROVALS.md', '.githooks/pre-push', '.github/workflows/validate.yml', 'scripts/ship.sh', 'tests/slow_tests.txt'):
    ok, out = may(b, lambda b: b.put(path, (b.w / path).read_text() + '# z\n' if (b.w / path).exists() else 'z\n'))
    check(f'review first: {path}', not ok and path in out, out)
ok, out = may(b, lambda b: b.put('code.py', 'from huggingface_hub import HfApi\n')); check('review first: any file that can upload, wherever it is', not ok and 'spend or send' in out, out)
ok, out = may(b, lambda b: b.put('tests/test_x.py', 'pass\n')); check('review first: a line removed from a test', not ok and 'removed from a test' in out, out)

# the ship: the flag, the debt on main, no second one until the review is done
def ship(b, *args):
    (b.td / 'gh.py').write_text(STUB)
    return sh(b.w, 'bash', 'scripts/ship.sh', 'title', *args, GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20',
              SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true')

def merged(b):      # what GitHub's merge does: main takes the branch
    b.g('switch', '-q', 'main'); b.g('merge', '-q', '--no-ff', '--no-edit', 'feat/x'); b.g('push', '-q', 'origin', 'main')

b.g('switch', '-q', '-C', 'feat/x', 'main'); b.put('code.py', 'a = 2\n'); b.save('small'); first = b.g('rev-parse', 'HEAD')
r = ship(b); check('without the flag it still needs a review', r.returncode == 1 and 'no fresh review' in r.stderr, r.stderr[-500:])
r = ship(b, '--review-after', 'ran it')
check('the self-check must be said in words', r.returncode == 1 and 'at least five' in r.stderr, r.stderr[-300:])
r = ship(b, '--review-after', SELF)
rows = (b.w / 'ops/review_debt.csv').read_text()
check('--review-after ships with no review and commits the debt with the change', r.returncode == 0 and 'SHIPPED' in r.stdout and f'feat/x,{first},2,debt' in rows
      and f'feat/x,{first}' in b.g('show', 'origin/feat/x:ops/review_debt.csv'), r.stdout + r.stderr + rows)
merged(b)
b.g('switch', '-q', '-c', 'feat/y'); b.put('other.py', 'o = 2\n'); b.save('second')
r = ship(b, '--review-after', SELF)
check('a second review-after ship is refused while the first is unreviewed', r.returncode == 1 and 'still unreviewed' in r.stderr and first[:8] in r.stderr, r.stderr[-500:])
rep = b.td / 'late.md'
paid = lambda text: (rep.write_text(text), sh(b.w, sys.executable, 'scripts/review_after.py', 'paid', str(rep), first))[1]
r = paid(f'{first[:8]}\nVerdict: FIX FIRST\n'); check('a review that says FIX FIRST does not close the debt', r.returncode == 1, r.stdout)
r = paid(f'{first[:8]}\nVerdict: PASS\n'); check('a PASS naming the commit closes it', r.returncode == 0, r.stderr); b.save('paid')
r = ship(b, '--review-after', SELF); check('and the next review-after ship goes', r.returncode == 0 and 'SHIPPED' in r.stdout, r.stdout + r.stderr[-600:])
b.put('docs/reviews/late.md', 'edited\n'); b.save('tamper')
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'status')
check('a paid row whose saved report was changed counts as unpaid', first[:8] in r.stdout, r.stdout + r.stderr)
b.close()
print('\n'.join(fails) if fails else 'review after ok'); sys.exit(1 if fails else 0)
