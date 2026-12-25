"""One train, one run of the tests, one merge; a branch that breaks it is named and the rest ship (Albert, 23 Dec 2026 20:28 ET: "Yes, ship in
batches"). The real ship_train.sh, ship.sh, merge_main.py and agents.py; a stand-in GitHub that really merges into a bare repo and is red
whenever the pushed commit holds a file named BROKEN. Run: python3 tests/test_ship_train.py"""
import os, time, pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

STUB = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
d = os.environ['STUB_DIR']; args = sys.argv[1:]; path = next((a for a in args if a.startswith('repos/')), '')
open(d + '/calls.log', 'a').write(' '.join(args) + '\n')
fields = dict(a.split('=', 1) for a in args if '=' in a and not a.startswith('repos/'))
def git(repo, *a): return subprocess.run(['git', '-C', repo, '-c', 'user.name=g', '-c', 'user.email=g@g', *a], capture_output=True, text=True)
def run(ev, red): return {'id': 1, 'name': 'validate-agent-team', 'event': ev, 'status': 'completed', 'conclusion': 'failure' if red else 'success'}
bare = d + '/../o.git'
if path.endswith('/merge'):
    c = d + '/clone'
    if not os.path.isdir(c): subprocess.run(['git', 'clone', '-q', bare, c], check=True)
    git(c, 'fetch', '-q', 'origin'); git(c, 'checkout', '-q', '-B', 'main', 'origin/main')
    assert git(c, 'merge', '-q', '--no-ff', '--no-edit', fields['sha']).returncode == 0
    assert git(c, 'push', '-q', 'origin', 'main').returncode == 0
    print(json.dumps({'sha': git(c, 'rev-parse', 'HEAD').stdout.strip(), 'merged': True}))
elif '/pulls?' in path: print('[]')
elif path.endswith('/pulls'): print('{"number": 7}')
elif '/pulls/' in path: print('{"mergeable": true}')
elif 'branch=main' in path: print(json.dumps({'workflow_runs': [run('push', True)] if os.path.exists(d + '/main_red') else []}))
elif 'head_sha=' in path:
    sha = path.split('head_sha=')[1].split('&')[0]
    red = git(bare, 'cat-file', '-e', sha + ':BROKEN').returncode == 0
    if os.path.exists(d + '/red_after') and git(bare, 'rev-parse', 'main').stdout.strip() == sha: red = True      # main's own run, after the merge
    print(json.dumps({'workflow_runs': [run('pull_request', red), run('push', red)]}))
else: print('{}')
'''


def make(branches):
    """branches: {name: {file: text}}; each is committed from main and has a recorded PASS review."""
    b = Box(('ship.sh', 'ship_state.jq', 'agents.py', 'ship_train.sh', 'merge_main.py'))
    b.put('.githooks/verify_merges.sh', (ROOT / '.githooks/verify_merges.sh').read_text())
    b.g('switch', '-q', 'main'); shutil.copy(ROOT / '.gitattributes', b.w / '.gitattributes'); b.put('.gitignore', '__pycache__/\n'); b.save('tree'); b.g('push', '-q', 'origin', 'main')
    for name, files in branches.items():
        b.g('switch', '-q', '-c', name, 'main')
        for p, t in files.items(): b.put(p, t)
        b.add('memory/DECISIONS.md', f'- decided on {name}'); b.save(name); sha = b.g('rev-parse', 'HEAD')
        rep = b.td / (name.replace('/', '-') + '.md'); rep.write_text(f'{sha[:8]}\nVerdict: PASS\n')
        r = sh(b.w, sys.executable, 'scripts/agents.py', 'reviewed', name, str(rep), sha); assert r.returncode == 0, r.stderr
    b.g('switch', '-q', 'main'); (b.td / 'stub').mkdir(); (b.td / 'stub/gh.py').write_text(STUB)
    return b

def train(b, *args):
    r = sh(b.w, 'bash', 'scripts/ship_train.sh', *args, GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_POLL='0.1',
           SHIP_TIMEOUT='20', SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='false')
    b.g('fetch', '-q', 'origin')
    calls = (b.td / 'stub/calls.log').read_text() if (b.td / 'stub/calls.log').exists() else ''
    return r, calls

on_main = lambda b, p: sh(b.w, 'git', 'cat-file', '-e', f'origin/main:{p}').returncode == 0

b = make({'f/one': {'one.py': '1\n'}, 'f/two': {'two.py': '2\n'}})
r, calls = train(b, 'f/one', 'f/two')
decisions = b.g('show', 'origin/main:memory/DECISIONS.md')
check('two reviewed branches ship in one train: one pull request, one merge', r.returncode == 0 and calls.count('/pulls -f') == 1 and calls.count('/merge') == 1
      and on_main(b, 'one.py') and on_main(b, 'two.py'), r.stdout + r.stderr[-900:])
check("both branches' decision lines arrive, each once", decisions.count('decided on f/one') == 1 and decisions.count('decided on f/two') == 1, decisions)
check('the scratch train branch and worktree are gone', 'train/' not in b.g('branch') and 'train' not in b.g('worktree', 'list').replace(str(b.td), ''), b.g('branch'))
b.close()

b = make({'f/one': {'one.py': '1\n'}, 'f/bad': {'bad.py': 'x\n', 'BROKEN': 'x\n'}, 'f/three': {'three.py': '3\n'}, 'f/four': {'four.py': '4\n'}})
r, calls = train(b, '--ready')
check('--ready picks every reviewed branch; the breaking one is named and the other three ship', r.returncode == 1 and all(on_main(b, p) for p in ('one.py', 'three.py', 'four.py'))
      and not on_main(b, 'BROKEN') and 'f/bad' in r.stderr.split('NOT shipped')[-1] and 'f/one' not in r.stderr.split('NOT shipped')[-1], r.stdout + r.stderr[-1500:])
b.close()

b = make({'f/one': {'code.py': 'a = 10\n'}, 'f/two': {'code.py': 'a = 1\nb = 2\n'}, 'f/three': {'three.py': '3\n'}})
b.g('switch', '-q', '-c', 'f/unreviewed', 'main'); b.put('u.py', 'u\n'); b.save('u'); b.g('switch', '-q', 'main')
r, calls = train(b, 'f/one', 'f/two', 'f/unreviewed', 'f/three')
left = r.stderr.split('NOT shipped')[-1]
check('two branches on one code file: the second is left out; so is one with no review', r.returncode == 1 and on_main(b, 'three.py') and not on_main(b, 'u.py')
      and b.g('show', 'origin/main:code.py') == 'a = 10' and 'f/two' in left and 'f/unreviewed' in left and 'f/one' not in left, r.stdout + r.stderr[-1500:])
b.close()

# a branch changed after its review does not ride
b = make({'f/one': {'one.py': '1\n'}})
b.g('switch', '-q', 'f/one'); b.put('one.py', '2\n'); b.save('after'); b.g('switch', '-q', 'main')
r, calls = train(b, 'f/one')
check('code added after the review keeps a branch off the train', r.returncode == 1 and not on_main(b, 'one.py') and '/merge' not in calls, r.stdout + r.stderr[-900:])
b.close()
# a red main is not the train's code: it stops, and nothing is split
b = make({'f/one': {'one.py': '1\n'}, 'f/two': {'two.py': '2\n'}}); (b.td / 'stub/main_red').write_text('1')
r, calls = train(b, 'f/one', 'f/two')
check('a red main stops the train at once, with no splitting', r.returncode == 1 and 'main is RED' in r.stderr and 'splitting' not in r.stderr and '/merge' not in calls, r.stdout + r.stderr[-900:])
b.close()
# main red AFTER the merge: the branches are on main and are said to be
b = make({'f/one': {'one.py': '1\n'}, 'f/two': {'two.py': '2\n'}}); (b.td / 'stub/red_after').write_text('1')
r, calls = train(b, 'f/one', 'f/two')
check('a train that merged and then saw main red says it is merged', r.returncode == 1 and 'MERGED (on main: f/one f/two)' in r.stderr and 'splitting' not in r.stderr, r.stdout + r.stderr[-900:])
b.close()
# a failed push of the id claims is not the branches' fault: no splitting, nobody blamed
b = make({'f/one': {'one.py': '1\n'}, 'f/two': {'two.py': '2\n'}})
b.put('scripts/ids.py', 'import sys\nsys.exit(1 if "--push" in sys.argv else 0)\n'); b.save('ids'); b.g('push', '-q', 'origin', 'main')
r, calls = train(b, 'f/one', 'f/two')
check('a network failure in a local check blames no branch', r.returncode == 1 and 'splitting' not in r.stderr and 'BREAKS' not in r.stderr, r.stdout + r.stderr[-900:])
b.close()
# the ship queue refuses the train: nothing was pushed, so there is nothing to resume and no train/ branch is left
b = make({'f/one': {'one.py': '1\n'}})
holder = subprocess.Popen(['sleep', '120'])
r = sh(b.w, sys.executable, 'scripts/agents.py', 'ship-acquire', 'someone/else', str(holder.pid)); assert r.returncode == 0, r.stderr
r, calls = train(b, 'f/one'); holder.terminate(); holder.wait()
check('a train the queue refused says run it again, and leaves no train/ branch', r.returncode == 1 and '--resume' not in r.stderr.split('train: STOPPED')[-1]
      and 'run the train again' in r.stderr and 'train/' not in b.g('branch'), r.stdout + r.stderr[-900:] + b.g('branch'))
b.close()
# a fetch that hangs is cut off (every network call of the train has a limit)
b = make({'t/a': {'a.py': '1\n'}}); d = b.td / 'bin'; d.mkdir(); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" fetch "*) exec sleep 60;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
t0 = time.time(); r = sh(b.w, 'bash', 'scripts/ship_train.sh', 't/a', PATH=f'{d}:' + os.environ['PATH'], SHIP_NET_SECONDS='2')
check('a hung fetch stops the train', r.returncode == 1 and 'fetch origin main failed' in r.stderr and time.time() - t0 < 30, f'{time.time() - t0:.0f}s {r.returncode} {r.stderr[-300:]}')
t0 = time.time(); r = sh(b.w, 'bash', 'scripts/ship_train.sh', '--ready', PATH=f'{d}:' + os.environ['PATH'], SHIP_NET_SECONDS='2')
check('and so does the hung fetch of --ready', r.returncode == 1 and 'fetch origin main failed' in r.stderr and time.time() - t0 < 30, f'{time.time() - t0:.0f}s {r.returncode} {r.stderr[-300:]}'); b.close()

# closing a red train's pull request and deleting its branch: a remote or GitHub that never answers there is cut off too
b = make({'f/one': {'one.py': '1\n'}, 'f/bad': {'BROKEN': 'x\n'}}); d = b.td / 'bin'; d.mkdir(); hit = d / 'hit'
(d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" push -q origin --delete "*) echo push >> {hit}; exec sleep 60;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
(b.td / 'stub/gh.py').write_text(STUB.replace("fields = dict(", "if 'PATCH' in args:\n    import time; open(d + '/patched', 'a').write('x'); time.sleep(60)\nfields = dict(").replace("print('[]')", "print('[{\\\"number\\\": 7}]')"))
os.environ.update(SHIP_NET_SECONDS='3', SHIP_PUSH_SECONDS='3'); t0 = time.time()
try:
    r = sh(b.w, 'bash', 'scripts/ship_train.sh', 'f/one', 'f/bad', GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20',
           SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='false', SHIP_NET_SECONDS='3', SHIP_PUSH_SECONDS='3', PATH=f'{d}:' + os.environ['PATH'])
except subprocess.TimeoutExpired as e: r = subprocess.CompletedProcess(e.cmd, -1, '', 'the train did not end: a call had no time limit')
for k in ('SHIP_NET_SECONDS', 'SHIP_PUSH_SECONDS'): del os.environ[k]
b.g('fetch', '-q', 'origin')
check('a hung close and a hung branch delete are cut off, and the good branch still ships', hit.exists() and (b.td / 'stub/patched').exists() and time.time() - t0 < 100 and on_main(b, 'one.py'),
      f'{time.time() - t0:.0f}s rc={r.returncode} hit={hit.exists()} {r.stderr[-900:]}'); b.close()

# a fetch or a worktree that fails stops the train there, even when the next try would work
for what, pat, words, args in (('the fetch of --ready fails once', ' fetch -q origin main ', 'git fetch origin main failed', ('--ready',)),
                               ('the train worktree cannot be made', ' worktree add -q -b train/', 'could not make the train worktree', ('f/one',))):
    b = make({'f/one': {'one.py': '1\n'}}); d = b.td / 'bin'; d.mkdir(); hit = d / 'hit'
    (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *"{pat}"*) [ -e {hit} ] || {{ : > {hit}; exit 128; }} ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
    r = sh(b.w, 'bash', 'scripts/ship_train.sh', *args, GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20',
           SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='false', PATH=f'{d}:' + os.environ['PATH'])
    b.g('fetch', '-q', 'origin')
    check(f'the train stops when {what}', r.returncode == 1 and words in r.stderr and hit.exists() and not on_main(b, 'one.py'), f'rc={r.returncode} {r.stderr[-600:]}'); b.close()

# the train's state file cannot be read: the train branch is kept (never "no pull request, delete it")
b = make({'f/one': {'one.py': '1\n'}}); d = b.td / 'bin'; d.mkdir()
(d / 'grep').write_text(f'#!/bin/sh\ncase "$*" in *"^PR=."*) exit 2 ;; esac\nexec {shutil.which("grep")} "$@"\n'); (d / 'grep').chmod(0o755)
(b.td / 'stub/gh.py').write_text(STUB.replace("run('pull_request', red), run('push', red)]", "dict(run('pull_request', red), status='in_progress', conclusion=None)]"))
r = sh(b.w, 'bash', 'scripts/ship_train.sh', 'f/one', GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_POLL='0.2', SHIP_TIMEOUT='2',
       SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='false', PATH=f'{d}:' + os.environ['PATH'])
check('a state file that cannot be read keeps the train branch', r.returncode == 1 and 'train/' in b.g('branch') and 'The branch is kept' in r.stderr, r.stderr[-900:] + b.g('branch')); b.close()

# a command that fails stops the train: no temporary folder, or a train worktree git cannot read
for tool, when, word in (('mktemp', '*', 'no temporary folder'), ('git', '*"/train rev-parse HEAD "*', 'cannot read the train worktree')):
    b = make({'t/a': {'a.py': '1\n'}}); d = b.td / 'bin'; d.mkdir()
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) exit 1 ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    if tool == 'mktemp':      # a train that went on would have an empty name for its folder: no worktree is ever made under it
        (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" worktree add "*) exit 1 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
    r = sh(b.w, 'bash', 'scripts/ship_train.sh', 't/a', PATH=f'{d}:' + os.environ['PATH'], GH=f'python3 {b.td}/stub/gh.py', STUB_DIR=str(b.td / 'stub'), SHIP_REPO='o/r', SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='false')
    check(f'the train stops: {word}', r.returncode == 1 and word in r.stderr and not on_main(b, 'a.py'), r.stdout + r.stderr[-600:]); b.close()

print('\n'.join(fails) if fails else 'ship train ok'); sys.exit(1 if fails else 0)
