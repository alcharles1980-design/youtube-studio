"""Six faults of shipping (28 Dec 2026, change request 145's useful parts). Run: python3 tests/test_ship_faults.py
1 a failed `git fetch origin main` judged the branch against an old main; 2 --resume believed an old "merged" record and said SHIPPED for work that
never reached main; 3 --disarm said there was nothing to switch off when GitHub could not be read; 4 a head commit marked to skip CI never gets a
run, and ship waited 30 minutes for it; 5 saving a review report made the retro stale; 6 a bad "Fixes:" trailer was refused only after the push."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

# gh: down -> every call fails; else no open pull request and green runs
STUB = r'''#!/usr/bin/env python3
import json, os, sys
d = os.environ['STUB_DIR']; a = ' '.join(sys.argv[1:])
open(d + '/calls.log', 'a').write(a + '\n')
if os.path.exists(d + '/down'): sys.exit(1)
sc = json.load(open(d + '/sc.json')) if os.path.exists(d + '/sc.json') else {}
if '/pulls?' in a: print('[]')
elif '/pulls/7' in a: print(json.dumps({'merged': True, 'auto_merge': None, 'merge_commit_sha': sc.get('msha'), 'head': {'sha': sc.get('sha')}}))
elif 'head_sha=' in a: print(json.dumps({'workflow_runs': [{'name': 'validate-agent-team', 'event': 'push', 'status': 'completed', 'conclusion': 'success'}]}))
elif '/actions/runs' in a: print('{"workflow_runs": []}')
else: print('{}')
'''


def env(**x):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_', 'SHIP_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', PYTHONDONTWRITEBYTECODE='1'); e.update(x)
    return e


class Box:
    def __init__(self, *scripts):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='sf-')); self.w = self.td / 'work'; (self.w / 'scripts').mkdir(parents=True)
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.td / 'o.git')], check=True)
        for f in scripts: (self.w / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, self.w / f)
        (self.td / 'gh.py').write_text(STUB)
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', '/dev/null'); self.put('a.txt', '1'); self.save('base')
        self.g('remote', 'add', 'origin', str(self.td / 'o.git')); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', '-c', 'feat/x'); self.put('a.txt', '2'); self.save('change')
    def run(self, *a, **x): return subprocess.run(list(a), cwd=self.w, env=env(**x), capture_output=True, text=True, timeout=90)
    def g(self, *a):
        r = self.run('git', *a); assert r.returncode == 0, (a, r.stderr); return r.stdout.strip()
    def put(self, p, t): (self.w / p).parent.mkdir(parents=True, exist_ok=True); (self.w / p).write_text(t)
    def save(self, m): self.g('add', '-A'); self.g('commit', '-qm', m)
    def ship(self, *args, **x):
        (self.td / 'calls.log').unlink(missing_ok=True)
        r = self.run('bash', 'scripts/ship.sh', *args, GH=f'python3 {self.td}/gh.py', STUB_DIR=str(self.td), SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='1',
                     SHIP_MIN_FREE_GB='0', SHIP_SESSION_CMD='true', **x)
        r.all = r.stdout + r.stderr
        r.calls = (self.td / 'calls.log').read_text() if (self.td / 'calls.log').exists() else ''
        return r
    def record(self, **kv): (self.w / '.git/ship-state-feat-x').write_text(''.join(f'{k}={v}\n' for k, v in kv.items()))
    def done(self): shutil.rmtree(self.td, ignore_errors=True)


def ship_box(): return Box('scripts/ship.sh', 'scripts/ship_state.jq')


# 1 the fetch of main fails
b = ship_box(); b.g('remote', 'set-url', 'origin', str(b.td / 'gone.git'))
r = b.ship('title')
check('fetch fails: a real ship stops and says why, before anything is pushed', r.returncode == 1 and 'git fetch origin main failed' in r.all and 'pushing' not in r.all, r.all)
r = b.ship('--preflight-fast')
check('fetch fails: the preflight lists it', r.returncode == 1 and 'git fetch origin main failed' in r.all, r.all)
b.done()
b = ship_box(); d = b.td / 'bin'; d.mkdir(); real = shutil.which('git')
(d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" fetch "*) if [ ! -e {d}/done ]; then touch {d}/done; exit 1; fi;; esac\nexec {real} "$@"\n'); (d / 'git').chmod(0o755)
r = b.ship('--preflight-fast', PATH=f'{d}:' + os.environ['PATH'])
check('fetch fails once: it is tried again and the ship goes on', r.returncode == 0 and (d / 'done').exists(), r.all)
b.done()

# 2 an old record says "merged", but this work never reached main
M = 'm' * 40
b = ship_box(); b.record(PHASE='merged', MSHA=M, PR=7, SHA=b.g('rev-parse', 'main'))
r = b.ship('--resume')
check('--resume with an old merged record: work that is not in main is never SHIPPED', r.returncode == 1 and 'SHIPPED' not in r.all and 'NOT in main' in r.all, r.all)
(b.td / 'sc.json').write_text(json.dumps({'msha': M, 'sha': b.g('rev-parse', 'main')}))
b.record(PHASE='pushed', PR=7, SHA=b.g('rev-parse', 'main'))
r = b.ship('--resume')
check('--resume: a recorded pull request of an OLDER commit, merged, does not ship this one', r.returncode == 1 and 'SHIPPED' not in r.all, r.all)
b.record(PHASE='merged', MSHA=M, PR=7, SHA=b.g('rev-parse', 'HEAD')); b.g('push', '-q', 'origin', 'HEAD:main')
r = b.ship('--resume')
check('--resume after a real merge (this head is in main) still watches main and says SHIPPED', r.returncode == 0 and 'SHIPPED: PR 7 merged' in r.all, r.all)
b.done()

# 3 --disarm when GitHub cannot be read
b = ship_box(); (b.td / 'down').write_text('')
r = b.ship('--disarm')
check('--disarm with GitHub down says it does not know, never "nothing to switch off"', r.returncode == 1 and 'could not be read' in r.all and 'nothing to switch off' not in r.all, r.all)
(b.td / 'down').unlink(); r = b.ship('--disarm')
check('--disarm with GitHub up and no pull request still says there is nothing to switch off', r.returncode == 1 and 'nothing to switch off' in r.all, r.all)
b.done()

# 4 the head commit is marked to skip CI
for mark in ('[skip ci]', '[CI SKIP]', '[no ci]', '[skip actions]', '[actions skip]', 'x\n\n\nskip-checks: true'):
    b = ship_box(); b.g('commit', '-q', '--allow-empty', '-m', f'records {mark}')
    for args in (('--resume',), ('--preflight-fast',)):
        r = b.ship(*args)
        check(f'{mark!r} on the head: refused at once ({args[0]}), with the fix, nothing asked of GitHub', r.returncode == 1 and 'no run' in r.all and 'one more commit' in r.all and not r.calls, r.all)
    b.done()
# 30 Dec 2026 (P116): a real ship and --prepare add the plain commit themselves, on top; nothing older is changed
for args in (('title',), ('--prepare',)):
    b = ship_box(); b.g('commit', '-q', '--allow-empty', '-m', 'records [skip ci]'); old = b.g('rev-parse', 'HEAD')
    r = b.ship(*args)
    check(f'a marked head ({args[0]}): one plain commit is added on top, the marked one is untouched',
          b.g('rev-parse', 'HEAD~1') == old and b.g('log', '-1', '--format=%B') == 'run the checks' and b.g('diff', old, 'HEAD') == '' and 'added one more commit' in r.all, r.all)
    if args[0] == 'title': check('and the ship goes on to push the plain commit', b.g('ls-remote', 'origin', 'refs/heads/feat/x').split()[0] == b.g('rev-parse', 'HEAD'), r.all)
    b.done()
b = ship_box(); r = b.ship('--prepare'); head = b.g('rev-parse', 'HEAD')
check('--prepare adds nothing to a plain head', r.returncode == 0 and b.g('log', '-1', '--format=%s') == 'change', r.all); b.done()

# 30 Dec 2026 (P115-P117): the review record, the log order and the stale board refuse first, before any slow step, each with its command
def slow(b): b.put('scripts/failfirst.py', f'open({str(b.td / "slow")!r}, "w")\n')
def first(b, r, needle, cmd): check(f'{needle}: refused before the slow checks, with the command', r.returncode == 1 and needle in r.all and cmd in r.all
                                    and not (b.td / 'slow').exists() and 'disk ok' not in r.all and 'pushing' not in r.all, r.all)
b = Box('scripts/ship.sh', 'scripts/ship_state.jq', 'scripts/agents.py'); slow(b); b.save('slow'); head = b.g('rev-parse', 'HEAD'); r = b.ship('title')
first(b, r, 'no fresh review is recorded', 'agents.py reviewed feat/x')
check('and nothing was committed', b.g('rev-parse', 'HEAD') == head); b.done()
b = Box('scripts/ship.sh', 'scripts/ship_state.jq', 'tests/test_append_only.py', 'scripts/retro.py', 'scripts/clock.py')
b.g('switch', '-q', 'main'); b.put('sessions/costs.csv', 'h\n'); b.save('log'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-edit', 'main')
b.put('sessions/costs.csv', 'mine\nh\n'); slow(b); b.save('row in the wrong place')
first(b, b.ship('title'), 'log order', "put main's rows first")
r = b.ship('--preflight-fast'); check('the preflight lists the log order too', r.returncode == 1 and 'log order' in r.all, r.all)
b.g('switch', '-q', 'main'); b.put('sessions/costs.csv', 'h\nmain\n'); b.save('main row'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.put('sessions/costs.csv', 'h\nmine\n'); b.save('order mended')
r = b.ship('--preflight-fast'); check('a branch merely behind main, its own rows at the end, is not refused for log order', 'log order:' not in r.all, r.all[-1500:]); b.done()
b = ship_box(); b.put('scripts/engine.py', 'import sys; sys.exit(1)\n'); b.put('content/BOARD.md', 'old\n'); slow(b); b.save('stale board')
first(b, b.ship('title'), 'content/BOARD.md is stale', 'engine.py board --write')
r = b.ship('--preflight-fast'); check('the preflight says it first as well', r.returncode == 1 and r.all.index('content/BOARD.md is stale') < r.all.index('FAST CHECKS FAILED'), r.all); b.done()

b = ship_box(); b.g('commit', '-q', '--allow-empty', '-m', 'records [skip ci]'); b.g('commit', '-q', '--allow-empty', '-m', 'run the checks')
r = b.ship('--preflight-fast'); check('a mark below the head is no matter', r.returncode == 0, r.all)
r = b.ship('a title [skip ci]'); check('a title with a mark is refused: it goes into main\'s merge commit', r.returncode == 1 and 'title' in r.all and not r.calls, r.all)
b.done()

# 5 the fingerprint the retro carries
b = Box('scripts/fingerprint.sh'); fp = lambda: b.run('bash', 'scripts/fingerprint.sh', str(b.w)).stdout.strip()
was = fp()
b.put('docs/reviews/r1.md', 'PASS\n'); b.put('ops/fix_rounds.csv', 'h\nrow\n'); b.put('sessions/costs.csv', 'h\n1\n'); b.save('review and cost rows')
check('a saved review report and cost rows leave the retro fresh', fp() == was, f'{was} {fp()}')
b.put('a.txt', '3'); check('a changed file still makes it stale', fp() != was)
was = fp(); b.put('docs/other.md', 'x'); check('and so does a new page elsewhere in docs/', fp() != was)
b.done()

# 6 a bad Fixes: trailer is refused by the commit-msg hook, not at ship time
b = Box('scripts/fix_rounds.py', 'scripts/clock.py')
(b.w / '.githooks').mkdir(); shutil.copy(ROOT / '.githooks/commit-msg', b.w / '.githooks/commit-msg')
b.put('ops/fix_areas.yaml', 'area1: [a.txt]\n'); b.put('docs/reviews/rep1.md', '| id | label |\n|---|---|\n| R1 | REAL |\n| F2 | cosmetic |\n| 3 | REAL |\n')
import hashlib
sha = hashlib.sha256((b.w / 'docs/reviews/rep1.md').read_bytes()).hexdigest()
b.put('ops/fix_rounds.csv', f'date,area,event,real,findings,source,sha\n2026-12-28,area1,review,2,R1;rep1#3,docs/reviews/rep1.md,{sha}\n')
b.save('report'); b.g('config', 'core.hooksPath', '.githooks')
def commit(msg): return b.run('git', 'commit', '-q', '--allow-empty', '-m', msg)
r = commit('fix\n\nFixes: R1'); check('a bare id is refused, with the form to use', r.returncode != 0 and 'Fixes: rep1:R1' in r.stderr, r.stderr)
r = commit('fix\n\nFixes: rep1:R9'); check('a finding that no saved report holds is refused', r.returncode != 0 and 'rep1:R9' in r.stderr and '<report name>' in r.stderr, r.stderr)
r = commit('fix\n\nfixes: nope:R1'); check('the key in any case', r.returncode != 0, r.stderr)
r = commit('fix\n\nFixes: rep1:R1, R9'); check('one bad id among good ones is refused', r.returncode != 0 and 'R9' in r.stderr, r.stderr)
r = commit('fix\n\nFixes: rep1:R1 rep1:F2, rep1#3'); check('saved findings, named with their report, are accepted', r.returncode == 0, r.stderr)
r = commit('above\n\n---\n\nbelow\n\nFixes: R1'); check('a --- line above the trailers hides nothing', r.returncode != 0, r.stderr)
r = commit('text that says Fixes: R1 in the body\n\nmore'); check('a mention outside the trailers is no trailer', r.returncode == 0, r.stderr)
b.put('docs/reviews/rep1.md', 'changed\n'); r = commit('fix\n\nFixes: rep1:R1'); check('a report changed since it was saved does not count', r.returncode != 0, r.stderr)
b.done()

print(f'{len(fails)} failure(s)' if fails else 'all ship fault tests passed')
sys.exit(1 if fails else 0)
