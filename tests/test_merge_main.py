"""scripts/merge_main.sh: main is merged with no hand work (Albert, 23 Dec 2026: hours a ship). Run: python3 tests/test_merge_main.py
Scratch repos with the real merge_main.py, agents.py, fingerprint.sh and .gitattributes; stand-ins for the generators."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

def env(**x):
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'AGENTS_', 'SHIP_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', PYTHONDONTWRITEBYTECODE='1'); e.update(x)
    return e

def sh(cwd, *a, **x): return subprocess.run(list(a), cwd=cwd, env=env(**x), capture_output=True, text=True, timeout=120)

COSTS, ROUNDS = 'sessions/costs.csv', 'ops/fix_rounds.csv'
# the stand-in generators: the board lists the .txt files of items/, the rules view likewise
GEN = {'rules.py': "import pathlib\npathlib.Path('channel/CURRENT_RULES.md').write_text(''.join(sorted(p.name + '\\n' for p in pathlib.Path('items').glob('*'))))\n",
       'state.py': "import pathlib\npathlib.Path('content/BOARD.md').write_text(''.join(sorted(p.name + '\\n' for p in pathlib.Path('items').glob('*'))))\n",
       'learn.py': ''}


class Box:
    def __init__(self):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='mm-')); self.w = self.td / 'w'; self.w.mkdir()
        sh(self.td, 'git', 'init', '-q', '--bare', '-b', 'main', 'o.git')
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', '/dev/null')
        for f in ('merge_main.sh', 'merge_main.py', 'agents.py', 'fingerprint.sh'):
            (self.w / 'scripts').mkdir(exist_ok=True)
            if (ROOT / 'scripts' / f).exists(): shutil.copy(ROOT / 'scripts' / f, self.w / 'scripts' / f)
        for n, body in GEN.items(): self.put(f'scripts/{n}', body)
        shutil.copy(ROOT / '.gitattributes', self.w / '.gitattributes')
        self.put('.gitignore', '__pycache__/\n'); self.put(COSTS, 'h\nbase\n'); self.put(ROUNDS, 'h\nr0\n'); self.put('code.py', 'a = 1\n')
        self.put('memory/MEMORY.md', '# M\n- 2026-01-01 old lesson\n- 2026-01-02 kept\n'); self.put('memory/ARCHIVE.md', '# A\n')
        self.put('items/base', 'x'); self.put('content/BOARD.md', 'base\n'); self.put('channel/CURRENT_RULES.md', 'base\n')
        self.save('base'); self.g('remote', 'add', 'origin', str(self.td / 'o.git')); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', '-c', 'feat/x')

    def g(self, *a):
        r = sh(self.w, 'git', *a); assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout
    def put(self, p, t): (self.w / p).parent.mkdir(parents=True, exist_ok=True); (self.w / p).write_text(t)
    def read(self, p): return (self.w / p).read_text() if (self.w / p).exists() else ''
    def add(self, p, line): self.put(p, self.read(p) + line + '\n')
    def save(self, m): self.g('add', '-A'); self.g('commit', '-qm', m)
    def on_main(self, fn):
        self.g('switch', '-q', 'main'); fn(); self.save('main moves'); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', 'feat/x')
    def merge(self, *a): return sh(self.w, 'bash', 'scripts/merge_main.sh', *a)
    def fp(self): return sh(self.w, 'bash', 'scripts/fingerprint.sh', str(self.w)).stdout.strip()


def both_sides(b):
    b.add(COSTS, 'mine-cost'); b.add(ROUNDS, 'mine-round'); b.put('items/mine', 'x'); b.put('content/BOARD.md', 'base\nmine\n')
    b.put('channel/CURRENT_RULES.md', 'base\nmine\n'); b.add('memory/MEMORY.md', '- 2026-01-03 mine')
    b.put('feature.py', 'f = 1\n')
    b.put('learning/retros/feat-x.jsonl', ''); b.save('mine')
    fp = b.fp(); b.put('learning/retros/feat-x.jsonl', json.dumps({'task': 't', 'fingerprint': fp}) + '\n'); b.save('retro')
    def main():
        b.add(COSTS, 'main-cost'); b.add(ROUNDS, 'main-round'); b.put('items/theirs', 'x'); b.put('content/BOARD.md', 'base\ntheirs\n')
        b.put('channel/CURRENT_RULES.md', 'base\ntheirs\n'); b.put('memory/ARCHIVE.md', '# A\n- 2026-01-01 old lesson\n')
        b.put('memory/MEMORY.md', '# M\n- 2026-01-02 kept\n'); b.put('code.py', 'a = 2\n')
    b.on_main(main)
    return fp

b = Box(); fp = both_sides(b)
r = b.merge()
check('one command merges main with conflicts in generated pages', r.returncode == 0 and b.g('status', '--porcelain', '--untracked-files=no') == '', r.stdout + r.stderr)
check("cost rows: main's first, then the branch's", b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', b.read(COSTS))
check("fix-round rows: main's first, then the branch's", b.read(ROUNDS) == 'h\nr0\nmain-round\nmine-round\n', b.read(ROUNDS))
check('generated pages are rebuilt from both sides', b.read('content/BOARD.md') == 'base\nmine\ntheirs\n' == b.read('channel/CURRENT_RULES.md'), b.read('content/BOARD.md'))
check('MEMORY guard: an archived line the union merge brought back is dropped, the branch line stays',
      'old lesson' not in b.read('memory/MEMORY.md') and '2026-01-03 mine' in b.read('memory/MEMORY.md'), b.read('memory/MEMORY.md'))
check('it is one merge commit holding main', len(b.g('rev-list', '--parents', '-n', '1', 'HEAD').split()) == 3 and 'main-cost' in b.g('show', 'origin/main:' + COSTS))
carried = b.read('learning/carried/feat-x.txt')
check('a retro that covered the work before the merge still covers it', f'{fp} {b.fp()}' in carried.splitlines(), f'{fp} {b.fp()} / {carried!r}')
r = b.merge(); check('a second run has nothing to do', r.returncode == 0 and 'nothing to do' in r.stdout, r.stdout + r.stderr)
shutil.rmtree(b.td)

# a code conflict is left to the human; the record files are already settled; --continue finishes
b = Box(); b.put('code.py', 'a = 3\n'); b.add(COSTS, 'mine-cost'); b.save('mine')
b.on_main(lambda: (b.put('code.py', 'a = 2\n'), b.add(COSTS, 'main-cost')))
r = b.merge()
check('a code conflict stops and names the file only', r.returncode == 1 and 'code.py' in r.stderr and 'costs.csv' not in r.stderr, r.stderr)
b.put('code.py', 'a = 23\n'); b.g('add', 'code.py'); r = b.merge('--continue')
check('--continue commits it, the rows in order', r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr + b.read(COSTS))
shutil.rmtree(b.td)

# a branch that rewrote an old row is not "fixed" by the helper
b = Box(); b.put(COSTS, 'h\nCHANGED\n'); b.save('rewrite'); b.on_main(lambda: b.add(COSTS, 'main-cost'))
r = b.merge()
check('a rewritten history line is left to a human, never merged away', r.returncode == 1 and COSTS in r.stderr, r.stdout + r.stderr)
shutil.rmtree(b.td)

# a builder (leases) can commit the merge: main's files and record unions are not its edits
b = Box(); both_sides(b); b.g('switch', '-q', 'main'); wt = b.td / 'wt'; b.g('worktree', 'add', '-q', str(wt), 'feat/x')
reg = sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'b1', '--role', 'builder', '--parent', 'main-x', '--worktree', str(wt), '--area', 'feature.py')
hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True); hook.write_text('#!/bin/sh\nexec python3 scripts/agents.py hook-commit\n'); hook.chmod(0o755)
b.g('config', 'core.hooksPath', str(hook.parent))
r = sh(wt, 'bash', 'scripts/merge_main.sh', AGENT_ID='b1')
if reg.returncode == 0:
    check("a builder's merge of main passes the lease check", r.returncode == 0, r.stdout + r.stderr)
    (wt / 'code.py').write_text('a = 9\n'); sh(wt, 'git', 'add', '-A'); r = sh(wt, 'git', 'commit', '-qm', 'outside', AGENT_ID='b1')
    check('the lease check still refuses a file outside its lease', r.returncode != 0 and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr)
else: check('registering the stand-in builder', False, reg.stdout + reg.stderr)
shutil.rmtree(b.td)

# committing a review log or debt row after the retro does not stale it
b = Box(); before = b.fp()
for p in (ROUNDS, 'ops/review_debt.csv', 'docs/reviews/r.md', 'sessions/costs.csv', 'content/BOARD.md'): b.add(p, 'row')
b.save('records'); check('record files (review logs, debt, costs, board) do not change the retro fingerprint', b.fp() == before, f'{before} {b.fp()}')
b.put('code.py', 'a = 5\n'); check('a code change does', b.fp() != before)
shutil.rmtree(b.td)

print('\n'.join(fails) if fails else 'merge_main ok'); sys.exit(1 if fails else 0)
