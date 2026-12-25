"""The attack pass of 24 Dec 2026 on the faster-shipping change: MISSING guards, and their siblings.
A failed outside call is never a good answer or "nothing to do"; "same as reviewed" looks at mode and type, not only text; printed advice works and
loses nothing unsaid; a finished state is never read from a stale or unreadable record. Run: python3 tests/test_attack5.py"""
import json, os, pathlib, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

SELF = 'ran the changed function by hand'
# GitHub as far as these cases need it. Like the real one it starts NO run for a commit whose message carries the skip mark.
STUB = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
args = sys.argv[1:]; path = next((a for a in args[1:] if a.startswith('repos/')), '')
ok = lambda ev: {'id': 1, 'name': 'validate-agent-team', 'event': ev, 'status': 'completed', 'conclusion': 'success'}
if '/merge' in path: print(json.dumps({'sha': 'm' * 40, 'merged': True}))
elif '/pulls?' in path: print(os.environ.get('PULLS') if 'PULLS' in os.environ else json.dumps([{'number': 7, 'head': {'ref': 'feat/x', 'sha': os.environ['PR_SHA']}, 'base': {'ref': 'main'}}]) if os.environ.get('PR_SHA') else '[]')
elif path.endswith('/pulls'): print('{"number": 7}')
elif '/pulls/' in path: print(os.environ.get('PULL', '{"mergeable": true, "merged": false, "auto_merge": null}'))
elif 'branch=main' in path: print('{"workflow_runs": []}')
elif 'head_sha=' in path:
    msg = subprocess.run(['git', 'log', '-1', '--format=%B', path.split('head_sha=')[1].split('&')[0]], capture_output=True, text=True).stdout
    print(json.dumps({'workflow_runs': [] if '[skip ci]' in msg else [ok('pull_request'), ok('push')]}))
else: print('{}')
'''


def box():
    b = Box(('ship.sh', 'ship_state.jq', 'agents.py', 'review_after.py', 'clock.py', 'merge_main.py', 'merge_main.sh', 'ship_train.sh'))
    b.g('switch', '-q', 'main'); b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\n'); b.put('scripts/metrics.py', 'print(1)\n')
    b.put('ops/review_after_allow.yaml', (ROOT / 'ops/review_after_allow.yaml').read_text()); b.put('.gitignore', '__pycache__/\n'); b.save('tree'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', '-C', 'feat/x', 'main')
    b.gh = b.td / 'gh'; b.gh.write_text(STUB); b.gh.chmod(0o755)
    return b


def ship(b, *a, **e):
    e = {**dict(GH=str(b.gh), SHIP_REPO='o/r', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true', SHIP_POLL='1', SHIP_TIMEOUT='4'), **e}
    return sh(b.w, 'bash', 'scripts/ship.sh', *a, **e)


def work(b, text='a = 2\n', review=True):
    b.put('code.py', text); b.save('work')
    if review: b.reviewed()


def pushed(b): return sh(b.td / 'o.git', 'git', 'rev-parse', '-q', '--verify', 'refs/heads/feat/x').returncode == 0


def broken(b, tool, when, body='exit 128', also=False):
    """A stand-in for TOOL that does BODY when its arguments match the shell pattern WHEN, else calls the real one. ALSO keeps the earlier stand-ins."""
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    for old in [] if also else d.iterdir(): old.unlink()
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) {body} ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    return f'{d}:' + os.environ['PATH']


def state(b, **kv): (b.w / '.git/ship-state-feat-x').write_text(''.join(f'{k}={v}\n' for k, v in kv.items()))


def said(r): return r.stdout + r.stderr


def to_main(b): b.g('push', '-q', 'origin', 'HEAD:main'); b.g('branch', '-qf', 'main', 'HEAD'); b.g('fetch', '-q', 'origin')


# ---- a fetch that fails: nothing is judged against the old main
b = box(); b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nEIGHT\n'); b.save('work'); b.reviewed()
c = b.td / 'c'; sh(b.td, 'git', 'clone', '-q', str(b.td / 'o.git'), str(c)); (c / 'both.py').write_text('ONE\n2\n3\n4\n5\n6\n7\n8\n'); sh(c, 'git', 'commit', '-qam', 'm'); assert sh(c, 'git', 'push', '-q', 'origin', 'main').returncode == 0
path = broken(b, 'git', '*" fetch -q origin main "*')
r = ship(b, 'title', PATH=path); check('a failed fetch of main stops the ship before any push', r.returncode != 0 and 'cannot be judged against main' in r.stderr and 'SHIPPED' not in r.stdout and not pushed(b), said(r)[-700:])
r = ship(b, '--preflight', PATH=path); check('a preflight that could not fetch main does not say OK', r.returncode != 0 and 'PREFLIGHT OK' not in r.stdout and 'cannot be judged against main' in said(r), said(r)[-700:])
b.g('push', '-q', 'origin', 'feat/x'); state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), PHASE='pushed')
r = ship(b, '--resume', PATH=path, PR_SHA=b.g('rev-parse', 'HEAD')); check('--resume with a failed fetch of main merges nothing', r.returncode != 0 and 'cannot be judged against main' in r.stderr and 'SHIPPED' not in r.stdout, said(r)[-700:]); b.close()

# ---- mode and type count: after a PASS, and in the other places that ask "is it the same"
def covered(change, before=lambda b: None):
    b = box(); before(b); work(b); change(b); b.save('after the review'); r = b.covered(); b.close()
    return r.returncode == 0, said(r)
def hook(b): b.put('hooks/pre-push', '#!/bin/sh\n'); (b.w / 'hooks/pre-push').chmod(0o755); b.save('hook'); to_main(b)
def link(b, f): t = (b.w / f).read_text(); (b.w / f).unlink(); os.symlink(t, b.w / f)
ok, out = covered(lambda b: (b.w / 'hooks/pre-push').chmod(0o644), hook); check('a hook that lost its executable bit after the PASS needs a review', not ok and 'hooks/pre-push' in out, out)
ok, out = covered(lambda b: ((b.w / 'other.py').unlink(), os.symlink('o = 1\n', b.w / 'other.py'))); check('a file turned into a symlink with the same text needs a review', not ok and 'other.py' in out, out)
ok, out = covered(lambda b: link(b, 'ops/fix_rounds.csv')); check('a record page turned into a symlink is no record', not ok and 'ops/fix_rounds.csv' in out, out)
ok, out = covered(lambda b: (b.put('sessions/n.md', 'x\n'), (b.w / 'sessions/s.md').parent.mkdir(exist_ok=True), os.symlink('../code.py', b.w / 'sessions/s.md'))); check('a new symlink under a record folder is no record', not ok and 'sessions/s.md' in out and 'sessions/n.md' not in out, out)
b = box(); work(b); b.g('update-index', '--add', '--cacheinfo', f'160000,{b.g("rev-parse", "HEAD")},sessions/sub.md'); b.g('config', 'diff.ignoreSubmodules', 'all'); b.g('commit', '-qm', 'gitlink')
r = b.covered(); check('a submodule entry is seen even when git is told to ignore submodules, and is no record', r.returncode != 0 and 'sessions/sub.md' in r.stderr, said(r)); b.close()
b = box(); (b.w / 'sessions').mkdir(exist_ok=True); os.symlink('../code.py', b.w / 'sessions/s.md'); b.save('only a link')
r = b.covered(); check('a branch that only adds a symlink under a record folder does not ship unreviewed', r.returncode != 0 and 'no fresh review' in r.stderr, said(r)); b.close()
b = box(); (b.w / 'code.py').chmod(0o755); b.save('mode'); r = b.covered(); check('a branch that only changes a mode needs a review', r.returncode != 0 and 'no fresh review' in r.stderr, said(r)); b.close()
# a merge made by hand may not give a generated page or a line file a mode or type that neither side has
b = box(); b.put('content/BOARD.md', 'board\n'); b.save('page'); to_main(b); work(b)
b.on_main(lambda: b.put('other.py', 'o = 2\n')); sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); (b.w / 'content/BOARD.md').chmod(0o755); b.save('merge by hand')
r = sh(b.w, 'bash', 'scripts/merge_main.sh', '--verify'); check('--verify refuses a merge that changes the mode of a generated page', r.returncode != 0 and 'content/BOARD.md' in r.stderr and 'mode or type' in r.stderr, said(r))
(b.w / 'content/BOARD.md').chmod(0o644); b.save('mode back'); r = sh(b.w, 'bash', 'scripts/merge_main.sh', '--verify'); check('... and passes once a later commit puts it back', r.returncode == 0, said(r)); b.close()
# ... and a merge by hand may add a plain page neither side has (a generator run before the commit)
b = box(); work(b); b.on_main(lambda: b.put('other.py', 'o = 2\n')); sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put('learning/agents/new.md', 'page\n'); b.save('merge with a new page')
r = sh(b.w, 'bash', 'scripts/merge_main.sh', '--verify'); check('--verify accepts a new plain generated page in a merge', r.returncode == 0, said(r)); b.close()
# ship first, review after: a mode change alone is owed a review; a symlink never goes before its review
b = box(); (b.w / 'scripts/metrics.py').chmod(0o755); b.save('mode')
r = ship(b, 'title', '--review-after', SELF); debt = b.g('show', 'HEAD:ops/review_debt.csv')
check('a mode-only review-after ship records a debt', r.returncode == 0 and 'SHIPPED' in r.stdout and ',0,debt,' in debt, debt + said(r)[-700:]); b.close()
b = box(); (b.w / 'scripts/metrics.py').unlink(); os.symlink('../code.py', b.w / 'scripts/metrics.py'); b.save('link')
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'check', '--base', 'origin/main'); check('a listed file turned into a symlink is review first', r.returncode != 0 and 'symlink' in r.stdout, said(r)); b.close()

# ---- a head with the skip mark: merge main, then ship again, to the letter
b = box(); work(b); b.on_main(lambda: b.put('other.py', 'o = 2\n'))
r = sh(b.w, 'bash', 'scripts/merge_main.sh'); assert r.returncode == 0 and '[skip ci]' in b.g('log', '-1', '--format=%B'), said(r)
r = ship(b, 'title'); check('merge_main.sh then ship: the ship ships', r.returncode == 0 and 'SHIPPED' in r.stdout and '[skip ci]' not in b.g('log', '-1', '--format=%B'), said(r)[-900:])
check('... and the ship queue is free', not (b.w / '.git/agents/ship_lock.json').exists(), said(r)[-300:]); b.close()
b = box(); b.put('code.py', 'a = 2\n'); b.g('add', '-A'); b.g('commit', '-qm', 'work [skip ci]'); b.reviewed(); b.g('push', '-q', 'origin', 'feat/x'); head = b.g('rev-parse', 'HEAD'); t0 = time.time()
r = ship(b, '--resume', PR_SHA=head); check('--resume of a marked head says so at once instead of waiting', r.returncode != 0 and 'skip mark' in r.stderr and 'no finished' not in r.stderr, said(r)[-700:])
r = ship(b, 'a title [skip ci]'); check('a title with the skip mark is refused', r.returncode != 0 and 'title carries a skip mark' in r.stderr, said(r)[-300:])
r = ship(b, 'title', PATH=broken(b, 'git', '*" log -1 --format=%B "*')); check('a commit message that cannot be read stops the ship before any push', r.returncode != 0 and 'cannot read the message' in r.stderr and 'SHIPPED' not in r.stdout, said(r)[-500:]); b.close()

# ---- a finished state is never read from a record about another commit
OLD = '1' * 40
b = box(); work(b); state(b, PR=7, SHA=OLD, AUTO=0, MSHA='c' * 40, PHASE='merged')
r = ship(b, '--resume'); check('--resume with an old "merged" record and new work does not say SHIPPED', r.returncode != 0 and 'has NOT shipped' in r.stderr and 'SHIPPED' not in r.stdout, said(r)[-700:])
state(b, PR=7, SHA=OLD, MSHA='c' * 40, PHASE='done')
r = ship(b, '--resume', PULL=json.dumps(dict(merged=True, merge_commit_sha='c' * 40, head=dict(sha=OLD)))); check('... nor after a finished ship (GitHub still says the OLD commit is merged)', r.returncode != 0 and 'has NOT shipped' in r.stderr and 'SHIPPED' not in r.stdout, said(r)[-700:])
state(b, PR=7, MSHA='c' * 40, PHASE='merged')
r = ship(b, '--resume'); check('... nor on a record that names no commit', r.returncode != 0 and 'not at which commit' in r.stderr and 'SHIPPED' not in r.stdout, said(r)[-700:])
state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), MSHA='c' * 40, PHASE='merged')
r = ship(b, '--resume'); check('the recorded commit itself: --resume still watches main and reports', r.returncode == 0 and 'SHIPPED' in r.stdout, said(r)[-700:]); b.close()

# the folder moved on to main itself after its ship: nothing is unshipped, and "ship it" could not work
b = box(); work(b); was = b.g('rev-parse', 'HEAD'); b.g('push', '-q', 'origin', 'HEAD:main')
b.g('switch', '-q', 'main'); b.g('merge', '-q', '--ff-only', 'feat/x'); b.put('z.txt', 'later\n'); b.save('main moves'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--ff-only', 'main')
state(b, PR=7, SHA=was, MSHA='c' * 40, PHASE='merged'); r = ship(b, '--resume')
check('--resume with the folder moved on to what main already holds still watches main', r.returncode == 0 and 'SHIPPED' in r.stdout, said(r)[-700:]); b.close()
# the record of auto-merge cannot be written: it is not switched on
b = box(); work(b); (b.w / '.git/ship-state-feat-x.new').mkdir(); b.g('push', '-q', 'origin', 'feat/x'); state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), PHASE='pushed')
log = b.td / 'gh.log'; wrap = b.td / 'ghlog'; wrap.write_text(f'#!/bin/sh\necho "$*" >> {log}\nexec {b.gh} "$@"\n'); wrap.chmod(0o755)
r = ship(b, '--resume', GH=str(wrap), PR_SHA=b.g('rev-parse', 'HEAD'), PULL='{"auto_merge": {"merge_method": "merge"}, "mergeable": true, "merged": false}')
check('... and auto-merge that GitHub already has on is asked off, record or no record', '--disable-auto' in log.read_text(), log.read_text()[-400:] + said(r)[-400:])
check('a record that cannot be written stops the run before anything is merged', r.returncode != 0 and 'so it is not switched on by this run' in r.stderr and 'waiting for' not in r.stdout and 'SHIPPED' not in r.stdout, said(r)[-700:]); b.close()

# ---- GitHub not read is never "nothing"
b = box(); work(b)
for what, e in (('gh fails', dict(GH='false')), ('gh prints nothing', dict(GH='true')), ('gh prints an error page', dict(PULLS='{"message": "rate limit"}'))):
    r = ship(b, '--disarm', **e); check(f'--disarm, {what}: "NOT known", not "nothing to switch off"', r.returncode != 0 and 'NOT known' in r.stderr and 'nothing to switch off' not in r.stderr, said(r)[-500:])
    r = ship(b, '--resume', **e); check(f'--resume, {what}: not "nothing to resume"', r.returncode != 0 and 'could not be read' in r.stderr and 'Nothing to resume' not in r.stderr, said(r)[-500:])
    r = ship(b, 'title', **e); check(f'ship, {what}: nothing is pushed', r.returncode != 0 and 'SHIPPED' not in r.stdout and not pushed(b), said(r)[-500:])
r = ship(b, '--disarm'); check('--disarm, GitHub answers "none": nothing to switch off', r.returncode != 0 and 'nothing to switch off' in r.stderr, said(r)[-300:])
state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), PHASE='pushed')
r = ship(b, '--resume', PULL=''); check('--resume, the pull request cannot be read: not "nothing to resume"', r.returncode != 0 and 'whether PR 7 was merged is not known' in r.stderr, said(r)[-500:]); b.close()

# ---- a jq that answers nothing with status 0 is not a yes and not "none"
b = box(); work(b); state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), AUTO=1, PHASE='pushed'); armed = '{"auto_merge": {"merge_method": "merge"}, "merged": false}'
for what, when in (('whether it is merged', "*'.merged == true'*"), ('whether auto-merge is off', "*'has(\"auto_merge\") and .auto_merge == null'*")):
    r = ship(b, '--disarm', PULL=armed, PATH=broken(b, 'jq', when, 'exit 0')); check(f'--disarm, jq answers nothing for {what}: the block stays', r.returncode != 0 and 'could NOT be switched off' in r.stderr and 'AUTO=1' in (b.w / '.git/ship-state-feat-x').read_text(), said(r)[-500:])
(b.w / '.git/ship-state-feat-x').unlink()
r = ship(b, '--disarm', PATH=broken(b, 'jq', '*', 'exit 0')); check('--disarm, jq answers nothing: "NOT known"', r.returncode != 0 and 'NOT known' in r.stderr, said(r)[-500:]); b.close()
src = (ROOT / 'scripts/ship.sh').read_text()
check('ship.sh takes no yes from the exit status of jq alone', not [l for l in src.splitlines() if 'jq -e ' in l and not l.lstrip().startswith('! jq -e')], '')

# ---- the train: a list it cannot read is not an empty queue
def ready(b, **e): return sh(b.w, 'bash', 'scripts/ship_train.sh', '--ready', GH=str(b.gh), SHIP_REPO='o/r', **e)
b = box(); work(b); b.g('switch', '-q', 'main'); rv = b.w / '.git/agents/reviews.json'; good = rv.read_text()
for what, text in (('damaged', good[:20]), ('empty', ''), ('not a table', '[1]')):
    rv.write_text(text); r = ready(b); check(f'--ready, the review list is {what}: it stops', r.returncode != 0 and 'could not be read' in r.stderr and 'no reviewed branch' not in r.stdout, said(r)[-500:])
rv.write_text(good)
for what, body in (('fails', 'exit 127'), ('answers nothing', 'exit 0')):
    r = ready(b, PATH=broken(b, 'jq', '*', body)); check(f'--ready with a jq that {what}: it stops', r.returncode != 0 and 'no reviewed branch' not in r.stdout, said(r)[-500:])
for what, when in (('its common folder', '*" rev-parse --git-common-dir "*'), ('a branch', '*" rev-parse -q --verify refs/heads/feat/x "*')):
    r = ready(b, PATH=broken(b, 'git', when)); check(f'--ready, git cannot read {what}: it stops', r.returncode != 0 and 'no reviewed branch' not in r.stdout, said(r)[-500:])
rv.unlink(); r = ready(b); check('--ready with no review list at all: nothing is waiting', r.returncode == 0 and 'no reviewed branch is waiting' in r.stdout, said(r)); b.close()

# ---- ship.sh: a git that fails or answers nothing
b = box(); work(b); b.g('push', '-q', 'origin', 'feat/x')
for what, body in (('fails', 'exit 128'), ('prints nothing', 'exit 0')):
    r = ship(b, 'title', PATH=broken(b, 'git', '*" rev-parse --verify HEAD^{commit} "*', body))
    check(f'git {what} for the commit of this folder: nothing runs, the branch on origin is still there', r.returncode != 0 and 'which commit' in r.stderr and pushed(b), said(r)[-500:])
    r = ship(b, 'title', PATH=broken(b, 'git', '*" rev-parse --git-common-dir "*', body))
    check(f'git {what} for the common folder: it stops', r.returncode != 0 and 'common folder' in r.stderr, said(r)[-500:])
r = ship(b, 'title', PATH=broken(b, 'git', '*" merge-base HEAD refs/remotes/origin/main "*')); check('a failing merge-base is not answered from the local main', r.returncode != 0 and 'cannot find where this branch left main' in r.stderr, said(r)[-500:])
# the record of the run is read and written without outside programs: auto-merge "on" survives a broken sed and grep
state(b, PR=7, SHA=b.g('rev-parse', 'HEAD'), AUTO=1, PHASE='pushed')
path = broken(b, 'sed', '*ship-state*', 'exit 2'); broken(b, 'grep', '*ship-state*', 'exit 2', also=True)
r = ship(b, '--disarm', PATH=path, PULL='{"auto_merge": {"merge_method": "merge"}, "merged": false}'); rec = (b.w / '.git/ship-state-feat-x').read_text()
check('a broken sed or grep neither hides nor drops the record of auto-merge', r.returncode != 0 and 'could NOT be switched off' in r.stderr and 'AUTO=1' in rec and 'PR=7' in rec and 'SHA=' in rec, rec + said(r)[-500:])
(b.w / '.git/ship-state-feat-x').unlink(); (b.w / '.git/ship-state-feat-x').mkdir()
r = ship(b, '--disarm'); check('a record that cannot be read stops the run', r.returncode != 0 and 'cannot be read' in r.stderr, said(r)[-300:]); b.close()

# ---- a checker that ends with 0 and says nothing has checked nothing
for what, when, word, extra in (('the review check', '*" scripts/agents.py ship-review "*', 'gave no answer', ()), ('the check for overdue reviews', '*" scripts/review_after.py overdue "*', 'gave no answer', ()),
                                ('the review-after check', '*" scripts/review_after.py check "*', 'gave no answer', ('--review-after', SELF))):
    b = box(); work(b, review=False) if 'review check' in what else work(b)
    r = ship(b, 'title', *extra, PATH=broken(b, 'python3', when, 'exit 0')); check(f'{what} answers nothing: nothing ships', r.returncode != 0 and word in said(r) and 'SHIPPED' not in r.stdout and not pushed(b), said(r)[-600:])
    if not extra:
        b.g('push', '-q', 'origin', 'feat/x'); sha = b.g('rev-parse', 'HEAD'); state(b, PR=7, SHA=sha, PHASE='pushed')
        r = ship(b, '--resume', PR_SHA=sha, PATH=broken(b, 'python3', when, 'exit 0')); check(f'--resume, {what} answers nothing: nothing is merged', r.returncode != 0 and 'SHIPPED' not in r.stdout and 'not merged' in r.stderr, said(r)[-600:])
    b.close()

# ---- a preflight that could not read main's run says so in its verdict line
b = box(); work(b); r = ship(b, '--preflight', GH='false'); line = [l for l in r.stdout.splitlines() if l.startswith('PREFLIGHT OK')]
check('preflight with GitHub unreadable says so in the OK line itself', bool(line) and "could NOT be read" in line[0], said(r)[-600:]); b.close()
# ---- the printed repair of a hand edit in a merge says what it overwrites
check('merge_main: the repair command says it overwrites later edits', 'That command overwrites the file, later and uncommitted edits of it included' in (ROOT / 'scripts/merge_main.py').read_text(), '')
# ---- and after "has NOT shipped", shipping (as printed) works
b = box(); work(b); state(b, PR=7, SHA='1' * 40, AUTO=0, MSHA='c' * 40, PHASE='merged'); r = ship(b, 'title'); check('the printed next step after a stale "merged" record ships', r.returncode == 0 and 'SHIPPED' in r.stdout, said(r)[-700:]); b.close()

# main merged in, a file both sides changed: an empty answer for the reviewed commit's own common commit must not skip the both-sides check
b = box(); b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nEIGHT\n'); b.save('work'); b.reviewed(); old = b.g('rev-parse', 'HEAD'); b.on_main(lambda: b.put('both.py', 'ONE\n2\n3\n4\n5\n6\n7\n8\n')); b.g('fetch', '-q', 'origin'); b.merge()
r = sh(b.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x', PATH=broken(b, 'git', f'*" merge-base {old} "*', 'exit 0'))
check('git names no common commit for the reviewed one: the review does not pass', r.returncode != 0 and 'named no common commit' in r.stderr, said(r)[-500:]); b.close()

# ---- a git that answers nothing (and says it succeeded) does not make the review check pass
for what, when in (('the common commit', '*" merge-base "*'), ('the tip of main', '*" rev-parse -q --verify refs/remotes/origin/main^{commit} "*'), ('the list of changed files', '*" diff --name-only "*')):
    b = box(); b.put('both.py', '1\n2\n3\n4\n5\n6\n7\nEIGHT\n'); b.save('work'); b.reviewed(); b.on_main(lambda: b.put('both.py', 'ONE\n2\n3\n4\n5\n6\n7\n8\n')); b.g('fetch', '-q', 'origin')
    if what == 'the list of changed files': b.put('code.py', 'a = 5\n'); b.save('not reviewed')
    r = sh(b.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x', PATH=broken(b, 'git', when, 'exit 0'))
    check(f'git answers nothing for {what}: the review does not pass', r.returncode != 0 and 'review record ok' not in r.stdout, said(r)[-500:]); b.close()
b = box(); (b.w / 'scripts/metrics.py').write_text('print(2)\n'); b.save('c'); b.put('pipeline/new.py', 'x\n'); b.save('new')
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'check', PATH=broken(b, 'git', '*" diff --numstat "*', 'exit 0'))
check('git counts nothing: review-after is not allowed', r.returncode != 0 and 'allowed' not in r.stdout, said(r)[-500:]); b.close()

# ---- the printed way out of a three-parent merge says what it costs
for f in ('.githooks/pre-push', 'scripts/scan_merges.sh'):
    t = (ROOT / f).read_text()
    check(f'{f}: the advice is bound to the newest commit and says later ones are dropped', 'If that merge is your newest commit and is not pushed' in t and 'it also drops every commit made after the merge' in t, f)

# ---- a note of an unfinished merge belongs to its branch
b = box(); work(b); b.on_main(lambda: b.put('other.py', 'o = 2\n'))
(b.w / 'scripts/learn.py').write_text('raise SystemExit(1)\n'); b.g('add', 'scripts/learn.py'); b.g('commit', '-qm', 'a generator that fails')
r = sh(b.w, 'bash', 'scripts/merge_main.sh'); notes = list((b.w / '.git').glob('merge_main_pending*')); assert r.returncode != 0 and len(notes) == 1, said(r)
b.g('switch', '-q', '-c', 'feat/y', 'main'); r = sh(b.w, 'bash', 'scripts/merge_main.sh'); check('a run on another branch leaves this branch\'s unfinished-merge note', notes[0].exists(), said(r)); b.close()

# ---- names git quotes, and a file that changes its type, still meet the name and syntax rules
def commit(b, name, text):
    b.put(name, text); b.g('add', '-A'); return sh(b.w, 'bash', '.githooks/pre-commit')
def hooked():
    b = box(); shutil.copytree(ROOT / '.githooks', b.w / '.githooks'); b.save('hooks'); return b
b = hooked(); r = commit(b, 'caf\u00e9/.env', 'x=1\n'); check('pre-commit: a .env in a folder with an accent is refused', r.returncode != 0 and 'secrets file' in r.stdout, said(r)); b.close()
b = hooked(); r = commit(b, 'caf\u00e9/a.sh', 'if\n'); check('pre-commit: a broken script with an accented path is refused', r.returncode != 0, said(r)); b.close()
b = hooked(); os.symlink('code.py', b.w / 'x.sh'); b.save('a link'); (b.w / 'x.sh').unlink(); r = commit(b, 'x.sh', 'if\n'); check('pre-commit: a link turned into a broken script is refused', r.returncode != 0, said(r)); b.close()
def push(b): return sh(b.w, 'git', '-c', 'core.hooksPath=.githooks', 'push', 'origin', 'feat/x')
b = hooked(); b.put('caf\u00e9/a.sh', 'if\n'); b.save('broken'); r = push(b); check('pre-push: a broken script with an accented path is refused', r.returncode != 0 and 'static checks' in said(r), said(r)[-500:]); b.close()
b = hooked(); os.symlink('code.py', b.w / 'x.sh'); b.save('a link'); to_main(b); (b.w / 'x.sh').unlink(); b.put('x.sh', 'if\n'); b.save('now a file')
r = push(b); check('pre-push: a link turned into a broken script is refused', r.returncode != 0 and 'static checks' in said(r), said(r)[-500:]); b.close()

print('\n'.join(fails) if fails else 'attack5 ok'); sys.exit(1 if fails else 0)
