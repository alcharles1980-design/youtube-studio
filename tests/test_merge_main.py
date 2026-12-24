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
shutil.rmtree(b.td, ignore_errors=True)

# a code conflict is left to the human; the record files are already settled; --continue finishes
b = Box(); b.put('code.py', 'a = 3\n'); b.add(COSTS, 'mine-cost'); b.save('mine')
b.on_main(lambda: (b.put('code.py', 'a = 2\n'), b.add(COSTS, 'main-cost')))
r = b.merge()
check('a code conflict stops and names the file only', r.returncode == 1 and 'code.py' in r.stderr and 'costs.csv' not in r.stderr, r.stderr)
b.put('code.py', 'a = 23\n'); b.g('add', 'code.py'); r = b.merge('--continue')
check('--continue commits it, the rows in order', r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr + b.read(COSTS))
shutil.rmtree(b.td, ignore_errors=True)

# a branch that rewrote an old row is not "fixed" by the helper
b = Box(); b.put(COSTS, 'h\nCHANGED\n'); b.save('rewrite'); b.on_main(lambda: b.add(COSTS, 'main-cost'))
r = b.merge()
check('a rewritten history line is left to a human, never merged away', r.returncode == 1 and COSTS in r.stderr, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# a builder (leases) can commit the merge: main's files and record unions are not its edits
b = Box(); both_sides(b); b.g('switch', '-q', 'main'); wt = b.td / 'wt'; b.g('worktree', 'add', '-q', str(wt), 'feat/x')
reg = sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'b1', '--role', 'builder', '--parent', 'main-x', '--worktree', str(wt), '--area', 'feature.py')
hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True); hook.write_text('#!/bin/sh\nexec python3 scripts/agents.py hook-commit\n'); hook.chmod(0o755)
b.g('config', 'core.hooksPath', str(hook.parent))
r = sh(wt, 'bash', 'scripts/merge_main.sh', AGENT_ID='b1')
if reg.returncode == 0:
    # MEMORY.md changed on both sides is not main's copy and no proven line order: it needs its lease; every other page of the merge passes
    check('a page changed on both sides is named and needs its lease', r.returncode == 1 and 'memory/MEMORY.md is outside what b1 holds' in r.stderr, r.stdout + r.stderr)
    sh(b.w, sys.executable, 'scripts/agents.py', 'lease', 'b1', 'memory/MEMORY.md'); r = sh(wt, 'bash', 'scripts/merge_main.sh', '--continue', AGENT_ID='b1')
    check("a builder's merge of main then passes the lease check", r.returncode == 0, r.stdout + r.stderr)
    (wt / 'code.py').write_text('a = 9\n'); sh(wt, 'git', 'add', '-A'); r = sh(wt, 'git', 'commit', '-qm', 'outside', AGENT_ID='b1')
    check('the lease check still refuses a file outside its lease', r.returncode != 0 and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr)
else: check('registering the stand-in builder', False, reg.stdout + reg.stderr)
shutil.rmtree(b.td, ignore_errors=True)
# during a merge of main a builder may not delete a branch-only file, or edit the answers file, outside its lease
for what in ('delete', 'asks'):
    b = Box(); b.put('theirs.py', 't\n'); b.put('ops/asks.yaml', 'a\n'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n'))
    b.g('switch', '-q', 'main'); wt = b.td / 'wt'; b.g('worktree', 'add', '-q', str(wt), 'feat/x')
    sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'b1', '--role', 'builder', '--parent', 'main-x', '--worktree', str(wt), '--area', 'feature.py')
    hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True); hook.write_text('#!/bin/sh\nexec python3 scripts/agents.py hook-commit\n'); hook.chmod(0o755)
    b.g('config', 'core.hooksPath', str(hook.parent))
    sh(wt, 'git', 'fetch', '-q', 'origin'); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main')
    if what == 'delete': sh(wt, 'git', 'rm', '-q', 'theirs.py')
    else: (wt / 'ops/asks.yaml').write_text('b\n'); sh(wt, 'git', 'add', 'ops/asks.yaml')
    r = sh(wt, 'git', 'commit', '-qm', 'm', AGENT_ID='b1')
    check(f'a merge does not let a builder {what} outside its lease', r.returncode != 0 and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr)
    shutil.rmtree(b.td, ignore_errors=True)
shutil.rmtree(b.td, ignore_errors=True)

# committing a review log or debt row after the retro does not stale it
b = Box(); before = b.fp()
for p in (ROUNDS, 'ops/review_debt.csv', 'docs/reviews/r.md', 'sessions/costs.csv', 'content/BOARD.md'): b.add(p, 'row')
b.save('records'); check('record files (review logs, debt, costs, board) do not change the retro fingerprint', b.fp() == before, f'{before} {b.fp()}')
b.put('code.py', 'a = 5\n'); check('a code change does', b.fp() != before)
shutil.rmtree(b.td, ignore_errors=True)

# cut off before the line files were settled (the same state as a plain git merge): --continue settles them before it commits
def rows_both(b):
    b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main-cost')); b.g('fetch', '-q', 'origin')
b = Box(); rows_both(b); b.g('merge', '-q', '--no-commit', '--no-ff', 'origin/main'); r = b.merge('--continue')
check("after a cut-off merge, --continue commits main's rows first", r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr + b.read(COSTS))
shutil.rmtree(b.td, ignore_errors=True)
# a merge already committed in git's order is repaired by a re-run, not called "nothing to do"
b = Box(); rows_both(b); b.g('merge', '-q', '--no-edit', 'origin/main'); r = b.merge()
check('a finished merge with the lines in the wrong order is repaired by a re-run', r.returncode == 0 and 'repaired' in r.stdout and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n'
      and b.g('status', '--porcelain', '--untracked-files=no') == '', r.stdout + r.stderr + b.read(COSTS))
r = b.merge(); check('and then there is nothing to do', 'nothing to do' in r.stdout, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)
# a rewritten line the tool stopped on is not committed untouched by --continue
b = Box(); b.put(COSTS, 'h\nCHANGED\n'); b.save('rewrite'); b.on_main(lambda: b.add(COSTS, 'main-cost')); b.merge(); b.g('add', '-A'); r = b.merge('--continue')
check('--continue does not commit a rewritten history line', r.returncode == 1 and COSTS in r.stderr, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# files that were lying in the folder before the merge stay untracked
b = Box(); both_sides(b); stray = ('sessions/active/other-chat.md', 'evals/tmp_probe.py', 'memory/scratch.md', 'learning/notes.txt')
for p in stray: b.put(p, 'x\n')
r = b.merge(); left = b.g('ls-files', '-o', '--exclude-standard').split()
check("another chat's untracked files are not swept into the merge commit", r.returncode == 0 and all(p in left for p in stray), r.stdout + r.stderr + str(left))
shutil.rmtree(b.td, ignore_errors=True)

# a lesson the union merge brings back is dropped before learn.py can archive it a second time
b = Box(); b.on_main(lambda: b.put('scripts/learn.py', "import pathlib\nm, a = pathlib.Path('memory/MEMORY.md'), pathlib.Path('memory/ARCHIVE.md')\nL = m.read_text().splitlines()\n"
                 "old = [l for l in L if 'old lesson' in l]\nm.write_text(''.join(l + '\\n' for l in L if l not in old)); a.write_text(a.read_text() + ''.join(l + '\\n' for l in old))\n")); b.g('rebase', '-q', 'main')
b.put('memory/MEMORY.md', '# M\n- 2026-01-01 old lesson\n- 2026-01-03 mine\n- 2026-01-02 kept\n'); b.save('mine')
b.on_main(lambda: (b.put('memory/ARCHIVE.md', '# A\n- 2026-01-01 old lesson\n'), b.put('memory/MEMORY.md', '# M\n- 2026-01-02 kept\n')))
r = b.merge()
check('no lesson is archived twice', r.returncode == 0 and b.read('memory/ARCHIVE.md').count('old lesson') == 1, r.stdout + r.stderr + b.read('memory/ARCHIVE.md'))
shutil.rmtree(b.td, ignore_errors=True)

# a clone whose fetch settings leave main out still takes the new main
b = Box(); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main-cost'))
b.g('update-ref', 'refs/remotes/origin/main', 'HEAD~1'); b.g('config', 'remote.origin.fetch', '+refs/heads/feat/*:refs/remotes/origin/feat/*'); r = b.merge()
check('main is fetched by name', r.returncode == 0 and 'main-cost' in b.read(COSTS), r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# a file somebody makes while the conflict is open is left alone and named
b = Box(); b.put('code.py', 'a = 3\n'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); b.merge()
b.put('code.py', 'a = 23\n'); b.g('add', 'code.py'); b.put('sessions/active/other-chat.md', 'x\n'); b.put('code.py.orig', 'x\n'); r = b.merge('--continue')
left = b.g('ls-files', '-o', '--exclude-standard').split()
check('files made while the conflict was open are not swept in', r.returncode == 0 and {'sessions/active/other-chat.md', 'code.py.orig'} <= set(left) and 'code.py.orig' in r.stdout, r.stdout + r.stderr + str(left))
shutil.rmtree(b.td, ignore_errors=True)
# taking main's whole copy of a line file does not lose the branch's rows without a word
b = Box(); b.add(COSTS, 'mine-cost'); b.put('code.py', 'a = 3\n'); b.save('mine'); b.on_main(lambda: (b.add(COSTS, 'main-cost'), b.put('code.py', 'a = 2\n'))); b.merge()
b.g('checkout', 'MERGE_HEAD', '--', '.'); r = b.merge('--continue')
check('--continue stops when a row this branch added is gone', r.returncode == 1 and 'mine-cost' in r.stderr, r.stdout + r.stderr)
r = b.merge('--continue', '--dropped-ok'); check('and goes on when told it is meant', r.returncode == 0, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)
# an earlier hand merge in git's order is put right in the same run, also when main did not touch the file this time
b = Box(); rows_both(b); b.g('merge', '-q', '--no-edit', 'origin/main'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); r = b.merge()
check('one run is enough after an earlier hand merge', r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr + b.read(COSTS))
r = b.merge(); check('the next run changes nothing', 'nothing to do' in r.stdout, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# the same when this merge needed --continue
b = Box(); rows_both(b); b.g('merge', '-q', '--no-edit', 'origin/main'); b.put('code.py', 'a = 3\n'); b.save('mine code'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); b.merge()
b.put('code.py', 'a = 23\n'); b.g('add', 'code.py'); r = b.merge('--continue')
check('--continue also puts an earlier hand merge right', r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr + b.read(COSTS))
shutil.rmtree(b.td, ignore_errors=True)
# conflict marks left in a page are not committed
for name in ('docs/x.md', 'ops/x.yaml'):
    b = Box(); b.put('code.py', 'a = 3\n'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); b.merge(); head = b.g('rev-parse', 'HEAD')
    b.put('code.py', 'a = 23\n'); b.put(name, '<<<<<<< HEAD\na\n=======\nb\n>>>>>>> origin/main\n'); b.g('add', '-A'); r = b.merge('--continue')
    check(f'conflict marks left in {name} stop the commit', r.returncode == 1 and name in r.stderr and b.g('rev-parse', 'HEAD') == head, r.stdout + r.stderr)
    b.put(name, 'Title\n=======\nsettled\n'); b.g('add', '-A'); r = b.merge('--continue'); check(f'and an underlined heading is not a mark ({name})', r.returncode == 0, r.stdout + r.stderr)
    shutil.rmtree(b.td, ignore_errors=True)
# origin unreachable: nothing is merged
b = Box(); b.add(COSTS, 'mine-cost'); b.save('mine'); head = b.g('rev-parse', 'HEAD'); b.g('remote', 'set-url', 'origin', str(b.td / 'gone.git')); r = b.merge()
check('origin unreachable is refused', r.returncode == 1 and 'nothing was merged' in r.stderr and b.g('rev-parse', 'HEAD') == head, r.stdout + r.stderr)
shutil.rmtree(b.td, ignore_errors=True)

# the lease exemption for a merge of main: only what is exactly main's, by the full ref name, and nothing on any doubt
def builder_box():
    b = Box(); b.g('switch', '-q', 'main'); b.put('theirs.py', 't\n'); b.put('other.py', 'o\n'); b.save('t'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x'); b.g('rebase', '-q', 'main')
    return b
def as_builder(b):
    b.g('switch', '-q', 'main'); wt = b.td / 'wt'; b.g('worktree', 'add', '-q', str(wt), 'feat/x')
    sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'b1', '--role', 'builder', '--parent', 'main-x', '--worktree', str(wt), '--area', 'feature.py')
    hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True); hook.write_text('#!/bin/sh\nexec python3 scripts/agents.py hook-commit\n'); hook.chmod(0o755)
    b.g('config', 'core.hooksPath', str(hook.parent)); sh(wt, 'git', 'fetch', '-q', 'origin')
    return wt
def refused(name, b, wt, path):
    r = sh(wt, 'git', 'commit', '-qm', 'm', AGENT_ID='b1')
    check(name, r.returncode != 0 and path in r.stdout + r.stderr and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr); shutil.rmtree(b.td, ignore_errors=True)
# L1
for kind in ('tag', 'branch'):
    b = builder_box(); b.g('switch', '-q', '-c', 'evil', 'main'); b.put('theirs.py', 'evil\n'); b.save('evil'); b.g(kind, 'origin/main', 'evil'); b.g('switch', '-q', 'feat/x')
    wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'evil')
    refused(f'a local {kind} named origin/main earns no exemption', b, wt, 'theirs.py')
# L2
for moved in ('theirs.py', 'other.py'):
    b = builder_box(); b.on_main(lambda: b.put('theirs.py', 't2\n')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main'); sh(wt, 'git', 'update-index', '--chmod=+x', moved)
    refused(f'a mode-only change is not main\'s copy ({moved})', b, wt, moved)
# L3
b = builder_box(); old = b.g('rev-parse', 'main'); b.on_main(lambda: b.put('theirs.py', 't2\n')); b.g('fetch', '-q', 'origin'); b.g('merge', '-q', '--no-edit', 'origin/main')
wt = as_builder(b); pathlib.Path(wt, sh(wt, 'git', 'rev-parse', '--git-path', 'MERGE_HEAD').stdout.strip()).write_text(old + '\n'); (wt / 'theirs.py').write_text('t\n'); sh(wt, 'git', 'add', 'theirs.py')
refused('a hand-written MERGE_HEAD naming old main reverts nothing', b, wt, 'theirs.py')
# a record page settled any other way than main's lines then ours needs its lease
b = builder_box(); b.on_main(lambda: b.put('theirs.py', 't2\n')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
(wt / 'memory/MEMORY.md').write_text('# M\nrewritten\n'); sh(wt, 'git', 'add', 'memory/MEMORY.md')
refused('a record page rewritten during a merge needs its lease', b, wt, 'memory/MEMORY.md')
# main's own change and main's own deletion still need none
b = builder_box(); b.on_main(lambda: (b.put('theirs.py', 't2\n'), (b.w / 'other.py').unlink())); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
r = sh(wt, 'git', 'commit', '-qm', 'm', AGENT_ID='b1'); check("main's change and deletion need no lease", r.returncode == 0, r.stdout + r.stderr); shutil.rmtree(b.td, ignore_errors=True)
# a local ref of that name: merge_main stops and says so
b = Box(); b.g('tag', 'origin/main', 'HEAD'); r = b.merge()
check('merge_main refuses while a local ref is named origin/main', r.returncode == 1 and 'named origin/main' in r.stderr, r.stdout + r.stderr); shutil.rmtree(b.td, ignore_errors=True)

print('\n'.join(fails) if fails else 'merge_main ok'); sys.exit(1 if fails else 0)
