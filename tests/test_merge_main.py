"""scripts/merge_main.sh: one command merges main into a branch, main's rows first (change request 145; a hand merge put 72 cost rows in the middle).
Run: python3 tests/test_merge_main.py"""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

def env(**x):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_', 'SHIP_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', PYTHONDONTWRITEBYTECODE='1'); e.update(x)
    return e

COSTS, ROUNDS, DEC, INBOX = 'sessions/costs.csv', 'ops/fix_rounds.csv', 'memory/DECISIONS.md', 'evals/INBOX.md'
OWN, OTHER, STATE = 'sessions/active/feat-x.md', 'sessions/active/other.md', 'projects/p/STATE.md'
state = lambda now, top='top', end='end': f'{top}\n<!-- NOW:BEGIN -->\n{now}\n<!-- NOW:END -->\n1\n2\n3\n4\n5\n{end}\n'


class Box:
    def __init__(self, files=None):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='mm-')); self.w = self.td / 'w'; (self.w / 'scripts').mkdir(parents=True)
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.td / 'o.git')], check=True)
        for f in ('scripts/merge_main.sh', 'scripts/merge_main.py', 'scripts/agents.py', '.gitattributes'):
            if (ROOT / f).exists(): shutil.copy(ROOT / f, self.w / f)
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', '/dev/null')
        self.put('.gitignore', '__pycache__/\n')
        for f, t in (files or {}).items(): self.put(f, t)
        self.save('base'); self.g('remote', 'add', 'origin', str(self.td / 'o.git')); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', '-c', 'feat/x')
    def run(self, *a, **x): return subprocess.run(list(a), cwd=self.w, env=env(**x), capture_output=True, text=True, timeout=120)
    def g(self, *a):
        r = self.run('git', *a); assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout
    def put(self, p, t): (self.w / p).parent.mkdir(parents=True, exist_ok=True); (self.w / p).write_text(t)
    def read(self, p): return (self.w / p).read_text() if (self.w / p).exists() else ''
    def add(self, p, line): self.put(p, self.read(p) + line + '\n')
    def save(self, m): self.g('add', '-A'); self.g('commit', '-qm', m)
    def on_main(self, fn):
        self.g('switch', '-q', 'main'); fn(); self.save('main moves'); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', 'feat/x')
    def merge(self, *a): return self.run('bash', 'scripts/merge_main.sh', *a)
    def head(self): return self.g('rev-parse', 'HEAD').strip()
    def untouched(self, head):
        return self.head() == head and self.g('status', '--porcelain', '--untracked-files=no') == '' and self.run('git', 'rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode != 0
    def done(self): shutil.rmtree(self.td, ignore_errors=True)


BASE = {COSTS: 'h\nbase\n', ROUNDS: 'h\nr0\n', DEC: 'D\none\ntwo\nthree\nfour\n', INBOX: 'h\nrow1 open\n', 'code.py': 'a = 1\n',
        'memory/MEMORY.md': '# M\n- 2026-01-01 old lesson\n- 2026-01-02 kept\n', 'memory/ARCHIVE.md': '# A\n', 'content/BOARD.md': 'base\n',
        OWN: 'base\n', OTHER: 'base\n', STATE: state('base')}

# both sides add rows everywhere and change the same generated pages
b = Box(BASE)
b.add(COSTS, '01:00,mine'); b.add(ROUNDS, 'mine-round'); b.put(DEC, 'D\nmine\none\ntwo\nthree\nfour\n'); b.add(INBOX, 'mine-inbox')
b.put('content/BOARD.md', 'mine\n'); b.put(OWN, 'mine\n'); b.put(OTHER, 'mine\n'); b.put(STATE, state('mine', end='mine-end'))
b.add('memory/MEMORY.md', '- 2026-01-03 mine'); b.put('feature.py', 'f = 1\n'); b.save('mine')
def main():
    b.add(COSTS, '01:00,main'); b.add(ROUNDS, 'main-round'); b.add(DEC, 'main'); b.put(INBOX, 'h\nrow1 done\nmain-inbox\n')
    b.put('content/BOARD.md', 'theirs\n'); b.put(OWN, 'theirs\n'); b.put(OTHER, 'theirs\n'); b.put(STATE, state('theirs', top='theirs-top'))
    b.put('memory/ARCHIVE.md', '# A\n- 2026-01-01 old lesson\n'); b.put('memory/MEMORY.md', '# M\n- 2026-01-02 kept\n'); b.put('code.py', 'a = 2\n')
b.on_main(main)
head0 = b.head(); r = b.merge()
check('one command merges main, conflicts in logs and generated pages included', r.returncode == 0 and b.head() != head0 and b.g('status', '--porcelain', '--untracked-files=no') == ''
      and len(b.g('rev-list', '--parents', '-n', '1', 'HEAD').split()) == 3 and b.read('code.py') == 'a = 2\n' and b.read('feature.py'), r.stdout + r.stderr)
check("cost rows: main's first, then the branch's (git's own union puts the branch's first)", b.read(COSTS) == 'h\nbase\n01:00,main\n01:00,mine\n', b.read(COSTS))
check("review-round rows: main's first", b.read(ROUNDS) == 'h\nr0\nmain-round\nmine-round\n', b.read(ROUNDS))
check("a log git merged cleanly is still put in main's-first order", b.read(DEC) == 'D\none\ntwo\nthree\nfour\nmain\nmine\n', b.read(DEC))
check("the inbox takes main's settled row and the branch's new one", b.read(INBOX) == 'h\nrow1 done\nmain-inbox\nmine-inbox\n', b.read(INBOX))
check("generated pages are main's, this branch's own session page stays", b.read('content/BOARD.md') == 'theirs\n' and b.read(OTHER) == 'theirs\n' and b.read(OWN) == 'mine\n', b.read(OWN) + b.read(OTHER))
check("STATE.md: main's Now block, both hand texts", b.read(STATE) == state('theirs', 'theirs-top', 'mine-end'), b.read(STATE))
check('MEMORY.md: a line main archived does not come back, the branch line stays', 'old lesson' not in b.read('memory/MEMORY.md') and '2026-01-03 mine' in b.read('memory/MEMORY.md'), b.read('memory/MEMORY.md'))
msg = b.g('log', '-1', '--format=%B')
check('the merge commit carries no skip-CI mark (ship.sh would refuse it as the head)', 'merge_main.sh' in msg and '[skip' not in msg, msg)
head1 = b.head(); r = b.merge(); check('a second run has nothing to do', r.returncode == 0 and 'nothing to merge' in r.stdout and b.head() == head1, r.stdout + r.stderr)
b.done()

def small():
    b = Box(BASE); b.add(COSTS, 'mine'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main')); return b

b = small(); b.put('code.py', 'a = 3\n'); b.save('c'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); head0 = b.head(); r = b.merge()
check('a code conflict changes nothing and names the file, not the logs', r.returncode == 1 and 'code.py' in r.stderr and 'costs' not in r.stderr and b.untouched(head0), r.stdout + r.stderr); b.done()
b = small(); b.put(COSTS, 'h\nCHANGED\n'); b.save('rewrite'); head0 = b.head(); r = b.merge()
check('a rewritten history row is left to a person', r.returncode == 1 and COSTS in r.stderr and b.untouched(head0), r.stdout + r.stderr); b.done()
b = small(); hooks = b.td / 'hooks'; hooks.mkdir(); (hooks / 'pre-commit').write_text('#!/bin/sh\necho "lease says no" >&2\nexit 1\n'); (hooks / 'pre-commit').chmod(0o755)
b.g('config', 'core.hooksPath', str(hooks)); head0 = b.head(); r = b.merge()
check('the commit hooks run; a refusal undoes the merge and is shown', r.returncode == 1 and 'lease says no' in r.stderr and b.untouched(head0), r.stdout + r.stderr); b.done()
b = small(); b.put('code.py', 'half\n'); head0 = b.head(); r = b.merge()
check('an uncommitted change is refused at the start', r.returncode == 1 and 'uncommitted' in r.stderr and b.head() == head0 and b.read('code.py') == 'half\n', r.stderr); b.done()
b = small(); b.g('remote', 'set-url', 'origin', str(b.td / 'gone.git')); head0 = b.head(); r = b.merge()
check('a failed fetch merges nothing', r.returncode == 1 and 'fetch origin main failed' in r.stderr and b.untouched(head0), r.stderr); b.done()
b = small(); b.g('switch', '-q', 'main'); r = b.merge(); check('refused on main', r.returncode == 1 and 'you are on main' in r.stderr, r.stderr); b.done()
b = small(); b.g('fetch', '-q', 'origin'); b.run('git', 'merge', '--no-commit', '--no-ff', 'origin/main'); r = b.merge()
check('refused while a merge is in progress, which is left alone', r.returncode == 1 and 'already in progress' in r.stderr and b.run('git', 'rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode == 0, r.stderr); b.done()

# a merge is never left half done in silence (review ship-faults R1)
def shim(b, when, script):
    """A git on PATH that runs SCRIPT in place of the first git call whose arguments hold WHEN ($real is git, $@ its arguments)."""
    d = b.td / 'bin'; d.mkdir(exist_ok=True)
    (d / 'git').write_text(f'#!/bin/sh\nreal={shutil.which("git")}\ncase " $* " in *{when}*) if [ ! -e {d}/done ]; then touch {d}/done; {script}; fi;; esac\nexec $real "$@"\n'); (d / 'git').chmod(0o755)
    return dict(PATH=f'{d}:' + os.environ['PATH'])
def shimmed(b, *s): return b.run('bash', 'scripts/merge_main.sh', **shim(b, *s))
def two():      # a merge that changes several files, one of them code
    b = Box(BASE); b.add(COSTS, 'mine'); b.save('mine'); b.on_main(lambda: (b.add(COSTS, 'main'), b.put('code.py', 'a = 2\n'), b.put('new.py', 'n\n'))); return b
def way_back(b, r):
    """Run the commands the tool printed."""
    cmds = [l.strip() for l in r.stderr.splitlines() if l.startswith('    ')]
    for c in cmds: subprocess.run(['bash', '-c', c], cwd=b.w, env=env(), capture_output=True, timeout=60)
    return cmds

for sig in ('TERM', 'INT'):
    b = two(); head0 = b.head(); r = shimmed(b, '" merge -q "', f'$real "$@"; rc=$?; kill -{sig} $PPID; sleep 1; exit $rc')
    check(f'SIG{sig} during git\'s merge: the child is waited for and the merge is undone', r.returncode != 0 and 'signal' in r.stderr and b.untouched(head0) and not b.read('new.py'), f'{r.returncode} {r.stderr} {b.g("status", "--short")}'); b.done()

b = two(); head0 = b.head(); r = shimmed(b, '" add "', ': > .git/index.lock')
check('index lock held: it says the merge is NOT undone, never "nothing is changed", and how to get back', r.returncode != 0 and 'NOT UNDONE' in r.stderr and 'index.lock' in r.stderr and 'nothing is changed' not in r.stderr, r.stderr)
cmds = way_back(b, r); check('and the printed commands do get back', cmds and b.untouched(head0) and not b.read('new.py'), f'{cmds} {b.g("status", "--short")}'); b.done()

b = two(); hooks = b.td / 'hooks'; hooks.mkdir(); (hooks / 'pre-commit').write_text('#!/bin/sh\necho edited >> sessions/costs.csv\necho "no" >&2\nexit 1\n'); (hooks / 'pre-commit').chmod(0o755)
b.g('config', 'core.hooksPath', str(hooks)); head0 = b.head(); r = b.merge()
check('a refusing hook that edited a log: the failed undo is said, with the way back', r.returncode != 0 and 'NOT UNDONE' in r.stderr and 'git reset --hard HEAD' in r.stderr and 'nothing is changed' not in r.stderr, r.stderr)
cmds = way_back(b, r); check('and the printed commands do get back', cmds and b.untouched(head0), f'{cmds} {b.g("status", "--short")}'); b.done()

b = two(); head0 = b.head(); shimmed(b, '" merge -q "', '$real "$@"; kill -9 $PPID; exit 0'); r = b.merge()
check('after a killed run (SIGKILL) the next one says it is half a merge, not "commit them first"', r.returncode != 0 and 'interrupted' in r.stderr and 'commit them first' not in r.stderr, r.stderr)
(b.w / '.git/MERGE_HEAD').unlink(); r = b.merge()
check('also when git had not written MERGE_HEAD', r.returncode != 0 and 'interrupted' in r.stderr and 'commit them first' not in r.stderr, r.stderr)
way_back(b, r); r = b.merge(); check('and after the printed commands the merge goes through', r.returncode == 0 and b.read('new.py') == 'n\n', r.stdout + r.stderr); b.done()

# 30 Dec 2026 (P115): the generated pages are rebuilt, and a merge after a review says a new look is needed
def review(b, commit):
    b.put('.git/agents/report.md', 'x')
    rec = {'feat/x': {'report': str(b.w / '.git/agents/report.md'), 'sha256': __import__('hashlib').sha256(b'x').hexdigest(), 'commit': commit}}
    b.put('.git/agents/reviews.json', __import__('json').dumps(rec))
def shipstub(b, body):
    b.put('scripts/ship.sh', body); b.save('ship stub')

b = Box(BASE); shipstub(b, 'echo "$@" >> .git/prepared\n'); b.put('code.py', 'a = 1\nmine = 1\n\n\n\n\n\n'); b.save('mine'); review(b, b.head())
b.on_main(lambda: b.put('other.py', 'o = 1\n')); r = b.merge()
check('the merge rebuilds the generated pages through ship.sh --prepare', r.returncode == 0 and b.read('.git/prepared') == '--prepare\n', r.stdout + r.stderr)
check("main's own new code needs no new look, and it says so", 'no new look needed' in r.stdout and 'NEW LOOK IS NEEDED' not in r.stdout, r.stdout); b.done()
b = Box({**BASE, 'code.py': 'a = 1\n\n\n\n\nz = 1\n'}); b.put('code.py', 'a = 2\n\n\n\n\nz = 1\n'); b.save('mine'); review(b, b.head())
b.on_main(lambda: b.put('code.py', 'a = 1\n\n\n\n\nz = 2\n')); r = b.merge()
check('main changed a reviewed file: it says a new look is needed and names it', r.returncode == 0 and 'A NEW LOOK IS NEEDED' in r.stdout and 'code.py' in r.stdout, r.stdout + r.stderr); b.done()
b = small(); b.put('docs/reviews/r1.md', 'Verdict: PASS\n'); b.save('saved review'); r = b.merge()
check('a review saved but not recorded: it warns', r.returncode == 0 and 'A NEW LOOK WILL BE NEEDED' in r.stdout, r.stdout + r.stderr); b.done()
b = small(); r = b.merge(); check('no review yet: nothing is said about a new look', r.returncode == 0 and 'NEW LOOK' not in r.stdout, r.stdout + r.stderr); b.done()
b = small(); shipstub(b, 'echo prepare broke >&2; exit 1\n'); head0 = b.head(); r = b.merge()
check('pages that cannot be rebuilt are a loud failure with the command; main stays merged', r.returncode == 1 and 'NOT rebuilt' in r.stderr and 'ship.sh --prepare' in r.stderr
      and 'prepare broke' in r.stderr and b.head() != head0, r.stdout + r.stderr); b.done()

print(f'{len(fails)} failure(s)' if fails else 'all merge_main tests passed')
sys.exit(1 if fails else 0)
