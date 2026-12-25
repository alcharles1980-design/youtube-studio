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
    return {k: v for k, v in e.items() if v is not None}

def sh(cwd, *a, **x): return subprocess.run(list(a), cwd=cwd, env=env(**x), capture_output=True, text=True, timeout=120)

COSTS, ROUNDS = 'sessions/costs.csv', 'ops/fix_rounds.csv'
# the stand-in generators: the board lists the .txt files of items/, the rules view likewise
GEN = {'rules.py': "import pathlib\npathlib.Path('channel/CURRENT_RULES.md').write_text(''.join(sorted(p.name + '\\n' for p in pathlib.Path('items').glob('*'))))\n",
       'state.py': "import pathlib, subprocess, sys\nif pathlib.Path('break-generator').exists(): sys.exit('generator broke')\n"
                   "pathlib.Path('content/BOARD.md').write_text(''.join(sorted(p.name + '\\n' for p in pathlib.Path('items').glob('*'))))\n"
                   "if pathlib.Path('cost-board').exists(): pathlib.Path('content/BOARD.md').write_text(pathlib.Path('sessions/costs.csv').read_text())\n"
                   "pathlib.Path('learning/QUEUE.md').write_text(subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True).stdout)\n",
       'learn.py': "import pathlib\nif pathlib.Path('break-generator').exists(): pathlib.Path('learning/processed.txt').write_text('noted\\n'); pathlib.Path('memory/MEMORY.md').open('a').write('- 2026-01-09 noted\\n')\n"}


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
        self.put('items/base', 'x'); self.put('content/BOARD.md', 'base\n'); self.put('channel/CURRENT_RULES.md', 'base\n'); self.put('learning/QUEUE.md', '')
        self.save('base'); self.g('remote', 'add', 'origin', str(self.td / 'o.git')); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', '-c', 'feat/x')

    def g(self, *a):
        r = sh(self.w, 'git', *a); assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout
    def put(self, p, t): (self.w / p).parent.mkdir(parents=True, exist_ok=True); (self.w / p).write_text(t)
    def read(self, p): return (self.w / p).read_text() if (self.w / p).exists() else ''
    def add(self, p, line): self.put(p, self.read(p) + line + '\n')
    def save(self, m): self.g('add', '-A'); self.g('commit', '-qm', m)
    def on_main(self, fn):
        self.g('switch', '-q', 'main'); fn(); self.save('main moves'); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', 'feat/x')
    def merge(self, *a, **x): return sh(self.w, 'bash', 'scripts/merge_main.sh', *a, **x)
    def head(self): return self.g('rev-parse', 'HEAD').strip()
    def untouched(self, head):
        return (self.head() == head and self.g('status', '--porcelain', '--untracked-files=no') == '' and len(self.g('worktree', 'list').splitlines()) == 1
                and not list((self.w / '.git').glob('merge_main_*')) and sh(self.w, 'git', 'rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode != 0)
    def wrap(self, when, then, do='exec'):
        """A git on PATH that runs the shell lines THEN once, when its arguments hold WHEN."""
        d = self.td / 'bin'; d.mkdir(exist_ok=True); real = shutil.which('git')
        (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *{when}*) if [ ! -e {d}/done ]; then touch {d}/done; {then}; fi;; esac\nexec {real} "$@"\n'); (d / 'git').chmod(0o755)
        return dict(PATH=f'{d}:' + os.environ['PATH'])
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

INBOX = 'evals/INBOX.md'
DEC = 'memory/DECISIONS.md'
def done(b): shutil.rmtree(b.td, ignore_errors=True)
def parents(b, rev): return b.g('rev-list', '--parents', '-n', '1', rev).split()[1:]

b = Box(); fp = both_sides(b)
r = b.merge(GIT_AUTHOR_NAME=None, GIT_AUTHOR_EMAIL=None)
check('one command merges main with conflicts in generated pages', r.returncode == 0 and b.g('status', '--porcelain', '--untracked-files=no') == '', r.stdout + r.stderr)
check("cost rows: main's first, then the branch's", b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', b.read(COSTS))
check("fix-round rows: main's first, then the branch's", b.read(ROUNDS) == 'h\nr0\nmain-round\nmine-round\n', b.read(ROUNDS))
check('generated pages are rebuilt from both sides, in this tree on this branch', b.read('content/BOARD.md') == 'base\nmine\ntheirs\n' and b.read('learning/QUEUE.md') == 'feat/x\n', b.read('content/BOARD.md') + b.read('learning/QUEUE.md'))
check('MEMORY guard: an archived line the union merge brought back is dropped, the branch line stays',
      'old lesson' not in b.read('memory/MEMORY.md') and '2026-01-03 mine' in b.read('memory/MEMORY.md'), b.read('memory/MEMORY.md'))
m = b.g('rev-parse', 'HEAD~1').strip()
check("two commits: the merge carries main's generated pages, the generated pages follow", len(parents(b, m)) == 2 and len(parents(b, 'HEAD')) == 1
      and b.g('show', m + ':content/BOARD.md') == 'base\ntheirs\n' and b.g('show', m + ':learning/QUEUE.md') == '', r.stdout)
log = b.g('log', '-1', '--format=%an|%ae|%B', m)
check('the merge commit is authored, signed off and marked the standard way', log.startswith('Claude|noreply@anthropic.com|') and '[skip ci]' in log and 'Co-Authored-By: Claude' in log, log)
carried = b.read('learning/carried/feat-x.txt')
check('a retro that covered the work before the merge still covers it', f'{fp} {b.fp()}' in carried.splitlines(), f'{fp} {b.fp()} / {carried!r}')
check('no scratch tree or record is left', len(b.g('worktree', 'list').splitlines()) == 1 and not list((b.w / '.git').glob('merge_main_*')), b.g('worktree', 'list'))
head0 = b.head(); r = b.merge(); check('a second run has nothing to do', r.returncode == 0 and 'nothing to merge' in r.stdout and b.head() == head0, r.stdout + r.stderr)
r = b.merge('--verify'); check('and the check of the finished merge passes', r.returncode == 0 and 'checked 1 merge' in r.stdout, r.stdout + r.stderr)
done(b)

# rows with the SAME time stamp on both sides are not interleaved: main's block, then the branch's (seen 24 Dec: a clean git merge the append-only check refused)
b = Box(); b.add(COSTS, '01:00,mine-a'); b.add(COSTS, '02:00,mine-b'); b.save('mine'); b.on_main(lambda: (b.add(COSTS, '01:00,main-a'), b.add(COSTS, '02:00,main-b'))); r = b.merge()
check('rows with equal time stamps stay in two blocks', r.returncode == 0 and b.read(COSTS) == 'h\nbase\n01:00,main-a\n02:00,main-b\n01:00,mine-a\n02:00,mine-b\n', r.stdout + r.stderr + b.read(COSTS)); done(b)
# the second commit rebuilds the board when only a line file changed
b = Box(); b.add(COSTS, 'mine-cost'); b.save('mine'); b.add('.git/info/exclude', 'cost-board'); b.put('cost-board', ''); b.on_main(lambda: b.add(COSTS, 'main-cost')); r = b.merge()
check('the board is rebuilt after a merge that only moved cost rows', r.returncode == 0 and b.g('show', 'HEAD:content/BOARD.md') == b.read(COSTS) and 'mine-cost' in b.read('content/BOARD.md'), r.stdout + r.stderr + b.read('content/BOARD.md')); done(b)

# every line file the branch changed is rebuilt, also when git merged it cleanly in its own order
b = Box(); b.put(DEC, 'D\none\ntwo\nthree\nfour\nfive\n'); b.save('d'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.put(DEC, 'D\nmine\none\ntwo\nthree\nfour\nfive\n'); b.save('mine'); b.on_main(lambda: b.add(DEC, 'main')); r = b.merge()
check("a clean text merge still ends with main's lines first", r.returncode == 0 and b.read(DEC) == 'D\none\ntwo\nthree\nfour\nfive\nmain\nmine\n', r.stdout + r.stderr + b.read(DEC)); done(b)

# lines are bytes; no newline at the end glues nothing; identical lines are counted
b = Box(); b.put(COSTS, 'h\nbase\ntwice\ntwice\ncaf\u00e9'); (b.w / COSTS).write_bytes(b'h\nbase\ntwice\ntwice\ncaf\xe9'); b.save('mine'); b.on_main(lambda: b.put(COSTS, 'h\nbase\nmain')); r = b.merge()
check('bytes are kept, rows are not glued, identical rows are both kept', r.returncode == 0 and (b.w / COSTS).read_bytes() == b'h\nbase\nmain\ntwice\ntwice\ncaf\xe9\n', r.stdout + r.stderr + repr((b.w / COSTS).read_bytes())); done(b)
b = Box(); (b.w / COSTS).write_bytes(b'h\r\nbase\r\nmine\r\n'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main')); head0 = b.head(); r = b.merge()
check('CR line endings are refused by name', r.returncode == 1 and COSTS in r.stderr and 'CR line endings' in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)

# the inbox: main settles a row in place while the branch adds one
b = Box(); b.put(INBOX, 'h\nrow1 open\n'); b.save('i'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.add(INBOX, 'mine-inbox'); b.save('mine'); b.on_main(lambda: b.put(INBOX, 'h\nrow1 done\nmain-inbox\n')); r = b.merge()
check("the inbox takes main's settled rows and the branch's new ones", r.returncode == 0 and b.read(INBOX) == 'h\nrow1 done\nmain-inbox\nmine-inbox\n', r.stdout + r.stderr + b.read(INBOX)); done(b)

# a real conflict or a rewritten row changes nothing
b = Box(); b.put('code.py', 'a = 3\n'); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: (b.put('code.py', 'a = 2\n'), b.add(COSTS, 'main-cost'))); head0 = b.head(); r = b.merge()
check('a code conflict changes nothing and names the file and --verify', r.returncode == 1 and 'code.py' in r.stderr and 'costs.csv' not in r.stderr and '--verify' in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)
b = Box(); b.put(COSTS, 'h\nCHANGED\n'); b.save('rewrite'); b.on_main(lambda: b.add(COSTS, 'main-cost')); head0 = b.head(); r = b.merge()
check('a rewritten history line is left to a human, never merged away', r.returncode == 1 and COSTS in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)
b = Box(); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main-cost')); b.put('code.py', 'half\n'); head0 = b.head(); r = b.merge()
check('an uncommitted change is refused at the start', r.returncode == 1 and 'uncommitted' in r.stderr and b.head() == head0, r.stdout + r.stderr); done(b)

# files lying in the folder stay untracked
b = Box(); both_sides(b); stray = ('sessions/active/other-chat.md', 'evals/tmp_probe.py', 'memory/scratch.md', 'learning/notes.txt', 'code.py.orig')
for p in stray: b.put(p, 'x\n')
r = b.merge(); left = b.g('ls-files', '-o', '--exclude-standard').split()
check("another chat's untracked files are not swept into either commit", r.returncode == 0 and all(p in left for p in stray), r.stdout + r.stderr + str(left)); done(b)

# somebody edits or commits while the merge is being built
def plain(b):
    b.put('other.py', 'o = 1\n'); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main-cost'))
b = Box(); plain(b); head0 = b.head(); r = b.merge(**b.wrap('" commit-tree "', f'echo half > {b.w}/other.py'))
check('a tracked file edited during the build: nothing changes and it is not committed', r.returncode == 1 and 'changed while' in r.stderr and b.head() == head0 and b.read('other.py') == 'half\n', r.stdout + r.stderr); done(b)
git = shutil.which('git'); commit = lambda b: f'cd {b.w} && {git} commit -q --allow-empty -m second-run'
b = Box(); plain(b); r = b.merge(**b.wrap('" commit-tree "', commit(b)))
check('a commit made during the build: nothing changes', r.returncode == 1 and 'changed while' in r.stderr and b.g('log', '-1', '--format=%s').strip() == 'second-run', r.stdout + r.stderr); done(b)
b = Box(); plain(b); r = b.merge(**b.wrap('" --ff-only "', commit(b)))
check('two runs at once: the fast-forward of the slower one is refused', r.returncode == 1 and 'could not be moved' in r.stderr and b.g('log', '-1', '--format=%s').strip() == 'second-run'
      and b.g('status', '--porcelain', '--untracked-files=no') == '', r.stdout + r.stderr); done(b)

# main moves on, and another copy fetches it, while this run works
b = Box(); plain(b)
c = b.td / 'c'; sh(b.td, git, 'clone', '-q', str(b.td / 'o.git'), str(c))
r = b.merge(**b.wrap('" commit-tree "', f'cd {c} && echo later >> {COSTS} && {git} -c user.name=t -c user.email=t@t commit -qam later && {git} push -q origin main && cd {b.w} && {git} fetch -q origin'))
check('a main that moved on meanwhile is no error', r.returncode == 0 and b.read(COSTS) == 'h\nbase\nmain-cost\nmine-cost\n', r.stdout + r.stderr)
# (round 3, N1) the merge is made with, and judged against, the main commit that was read: never origin/main as it is by now
named = b.g('log', '--merges', '-1', '--format=%P').split(); taken = b.g('rev-parse', 'refs/remotes/origin/main~1').strip(); v = b.merge('--verify') if named else None
check('the merge names the main it took, not the one that arrived meanwhile', named[1:] == [taken] and v is not None and v.returncode == 0, f'{parents} {taken} {v and v.stdout + v.stderr}'); done(b)
# (merge attack, A5) the page names no option the tool does not have
check('docs/SHIPPING.md names no --continue: the tool has no such option', '--continue' not in (ROOT / 'docs/SHIPPING.md').read_text())

# killed or failed after the branch moved: a good merge, and a re-run finishes the pages
b = Box(); both_sides(b); b.add('.git/info/exclude', 'break-generator'); b.put('break-generator', ''); r = b.merge()
check('a failing generator leaves a committed merge and says so', r.returncode == 1 and 'generator broke' in r.stderr and 'committed and good' in r.stderr and len(parents(b, 'HEAD')) == 2, r.stdout + r.stderr)
(b.w / 'break-generator').unlink(); b.add('code.py', 'x = 1'); r = b.merge()
check('a file of yours changed meanwhile is named, not committed', r.returncode == 1 and 'code.py' in r.stderr and len(parents(b, 'HEAD')) == 2, r.stdout + r.stderr)
b.g('checkout', '-q', '--', 'code.py'); r = b.merge()
check('the re-run commits the generated pages and the record pages the generators wrote', r.returncode == 0 and '2026-01-09 noted' in b.g('show', 'HEAD:memory/MEMORY.md') and 'nothing to merge' in r.stdout and b.read('content/BOARD.md') == 'base\nmine\ntheirs\n' and b.g('status', '--porcelain', '--untracked-files=no') == ''
      and b.read('learning/carried/feat-x.txt') != '', r.stdout + r.stderr); done(b)

# leftovers of a killed run are removed; a live run's and a foreign folder are not
b = Box(); plain(b); tmp = pathlib.Path(tempfile.mkdtemp(prefix='merge-main-')); keep = b.td / 'keep'; keep.mkdir(); live = pathlib.Path(tempfile.mkdtemp(prefix='merge-main-'))
b.g('worktree', 'add', '-q', '--detach', str(tmp / 'wt'))
(b.w / '.git/merge_main_scratch.999999999').write_text(str(tmp)); (b.w / '.git/merge_main_scratch.999999998').write_text(str(keep)); (b.w / f'.git/merge_main_scratch.{os.getpid()}').write_text(str(live))
r = b.merge()
check('a dead run is swept, a live one and a folder that is not ours stay', r.returncode == 0 and not tmp.exists() and keep.exists() and live.exists() and len(b.g('worktree', 'list').splitlines()) == 1, r.stdout + r.stderr); shutil.rmtree(live); done(b)

# fetch: a failure is named; --offline says what it merges; a hung remote is cut off
b = Box(); plain(b); b.g('fetch', '-q', 'origin'); head0 = b.head(); b.g('remote', 'set-url', 'origin', str(b.td / 'gone.git')); r = b.merge()
check('origin unreachable is refused and named', r.returncode == 1 and 'nothing was merged' in r.stderr and 'gone.git' in r.stderr and b.head() == head0, r.stdout + r.stderr)
sha = b.g('rev-parse', '--short', 'origin/main').strip(); r = b.merge('--offline')
check('--offline merges the main already here and says which', r.returncode == 0 and '--offline' in r.stdout and sha in r.stdout and 'main-cost' in b.read(COSTS), r.stdout + r.stderr); done(b)
b = Box(); plain(b); head0 = b.head(); e = b.wrap('" fetch "', 'sleep 30')
r = sh(b.w, sys.executable, '-c', "import sys; sys.path.insert(0, 'scripts'); import merge_main as m; m.NET_SECONDS = 2; sys.exit(m.main([]))", **e)
check('a hung fetch is cut off and nothing changes', r.returncode == 1 and 'took more than 2 s' in r.stderr and b.head() == head0, r.stdout + r.stderr); done(b)

# a clone whose fetch settings leave main out still takes the new main; a tag named origin/main steers nothing
b = Box(); plain(b); b.g('update-ref', 'refs/remotes/origin/main', 'HEAD~1'); b.g('config', 'remote.origin.fetch', '+refs/heads/feat/*:refs/remotes/origin/feat/*'); b.g('tag', 'origin/main', 'HEAD'); r = b.merge()
check('main is fetched and read by its full name', r.returncode == 0 and 'main-cost' in b.read(COSTS), r.stdout + r.stderr); done(b)

# no common commit: refused with the command that deepens
b = Box(); plain(b); b.g('switch', '-q', '--orphan', 'new'); b.put('z', 'z'); b.save('z'); b.g('push', '-qf', 'origin', 'new:main'); b.g('switch', '-q', 'feat/x'); head0 = b.head(); r = b.merge()
check('no merge base is a refusal that says how to deepen', r.returncode == 1 and 'git fetch --unshallow origin' in r.stderr and b.head() == head0, r.stdout + r.stderr); done(b)

# train: the train's lines first; a member that conflicts changes nothing
b = Box(); b.g('switch', '-q', '-c', 'train/t', 'main'); b.add(COSTS, 'first-member'); b.save('a'); b.g('switch', '-q', '-c', 'm', 'main'); b.add(COSTS, 'second-member'); b.save('b'); b.g('switch', '-q', 'train/t')
r = b.merge('--from', 'm', '--train')
check("train: later members' rows follow earlier ones, and no [skip ci]", r.returncode == 0 and b.read(COSTS) == 'h\nbase\nfirst-member\nsecond-member\n' and '[skip ci]' not in b.g('log', '--format=%B', 'main..HEAD'), r.stdout + r.stderr + b.read(COSTS))
b.g('switch', '-q', '-c', 'n', 'main'); b.put('code.py', 'a = 7\n'); b.save('n'); b.g('switch', '-q', 'train/t'); b.put('code.py', 'a = 8\n'); b.save('t'); head0 = b.head(); r = b.merge('--from', 'n', '--train')
check('train: a conflicting member is named and nothing changes', r.returncode == 1 and 'code.py' in r.stderr and b.head() == head0 and b.g('status', '--porcelain', '--untracked-files=no') == '', r.stdout + r.stderr); done(b)

# --verify: a merge made by hand
def by_hand(spoil, add_back=False):
    b = Box(); b.put(INBOX, 'h\n'); b.save('i'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
    b.add(COSTS, 'mine-cost'); b.add(INBOX, 'mine-inbox'); b.put('code.py', 'a = 3\n'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); b.g('fetch', '-q', 'origin')
    sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put('code.py', 'a = 23\n'); spoil(b); b.save('hand merge')
    return b
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.')); r = b.merge('--verify')
check("--verify names every row lost by taking main's copy, the inbox too", r.returncode == 1 and 'mine-cost' in r.stderr and 'mine-inbox' in r.stderr, r.stdout + r.stderr)
head0 = b.head(); b.add(COSTS, 'mine-cost'); b.add(INBOX, 'mine-inbox'); b.save('put back'); r = b.merge('--verify')
check('and passes once the rows are back at the tip', r.returncode == 0 and b.g('status', '--porcelain') == '', r.stdout + r.stderr); done(b)
b = by_hand(lambda b: (b.w / COSTS).unlink()); r = b.merge('--verify'); check('a line file deleted in the merge is named', r.returncode == 1 and 'mine-cost' in r.stderr and 'base' in r.stderr, r.stdout + r.stderr); done(b)
b = by_hand(lambda b: None); r = b.merge('--verify'); check('a good hand merge passes', r.returncode == 0 and 'checked 1' in r.stdout, r.stdout + r.stderr); done(b)
for name in ('code.py',):
    b = by_hand(lambda b: b.put(name, '<<<<<<< HEAD\na\n=======\nb\n>>>>>>> origin/main\n')); r = b.merge('--verify')
    check(f'conflict marks left in {name} are refused', r.returncode == 1 and name in r.stderr and 'marks' in r.stderr, r.stdout + r.stderr)
    b.put(name, 'Title\n=======\nsettled\n'); b.save('settled'); r = b.merge('--verify'); check(f'and an underlined heading is no mark ({name})', r.returncode == 0, r.stdout + r.stderr); done(b)
# inbox ids collide between branches: a renumbered row is the same row; a row whose number another row took is lost
def renumbered(keep):
    b = Box(); b.put(INBOX, 'h\n'); b.save('i'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
    b.add(INBOX, '| i001 | mine |'); b.save('mine'); b.on_main(lambda: b.add(INBOX, '| i001 | theirs |')); b.g('fetch', '-q', 'origin')
    sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put(INBOX, 'h\n| i001 | theirs |\n' + keep); b.save('hand merge'); return b
b = renumbered('| i002 | mine |\n'); r = b.merge('--verify'); check('a renumbered inbox row is still there', r.returncode == 0, r.stdout + r.stderr); done(b)
b = renumbered(''); r = b.merge('--verify'); check('an inbox row whose number another took is named as lost', r.returncode == 1 and '| i001 | mine |' in r.stderr, r.stdout + r.stderr); done(b)
# a stacked branch: no parent is on main; a row one side added must stay, a row one side removed stays removed
def stacked(resolve):
    b = Box(); b.add(COSTS, 'old-row'); b.save('s'); b.g('switch', '-q', '-c', 'lower'); b.add(COSTS, 'lower-row'); b.save('l'); b.g('switch', '-q', 'feat/x')
    b.put(COSTS, 'h\nbase\n'); b.add(ROUNDS, 'x'); b.save('removes old-row'); sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'lower'); b.put(COSTS, resolve); b.save('stacked merge'); return b
b = stacked('h\nbase\n'); r = b.merge('--verify'); check('a stacked merge may not lose the other side\'s row', r.returncode == 1 and 'lower-row' in r.stderr and 'old-row' not in r.stderr, r.stdout + r.stderr); done(b)
b = stacked('h\nbase\nlower-row\n'); r = b.merge('--verify'); check('and a row removed on purpose stays removed', r.returncode == 0, r.stdout + r.stderr); done(b)
# the range: a merge already on the remote branch or on main is not judged again, and the push hook refuses a bad one
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.')); r = b.merge('--verify', 'HEAD', 'HEAD')
check('a merge outside the pushed range is not judged', r.returncode == 0 and 'checked 0' in r.stdout, r.stdout + r.stderr)
(b.w / '.githooks').mkdir()
for f in ('pre-push', 'secret_patterns.sh', 'secret-patterns.txt', 'verify_merges.sh'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
b.g('config', 'core.hooksPath', str(b.w / '.githooks')); r = sh(b.w, 'git', 'push', 'origin', 'feat/x')
check('the push hook refuses a merge that dropped a row', r.returncode != 0 and 'merge check' in r.stdout + r.stderr and 'mine-cost' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
# before the tool is on main, a branch that does not carry it is not judged (other work copies push with this hook)
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.'))
(b.w / '.githooks').mkdir()
for f in ('pre-push', 'secret_patterns.sh', 'secret-patterns.txt', 'verify_merges.sh'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
b.g('config', 'core.hooksPath', str(b.w / '.githooks')); b.g('rm', '-qf', '--cached', 'scripts/merge_main.py'); b.g('commit', '-qm', 'no tool'); b.g('update-ref', '-d', 'refs/remotes/origin/main')
r = sh(b.w, 'git', 'push', 'origin', 'feat/x'); check('a branch without the tool, main without it: the push is not judged', 'merge check' not in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
# a shallow clone cut at the merge is not passed unread
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.')); (b.w / '.git/shallow').write_text(b.head() + '\n'); r = b.merge('--verify')
check('a merge with its parents cut off is refused, not passed', r.returncode == 1 and 'shallow' in r.stderr, r.stdout + r.stderr); done(b)

# this branch's own session page stays its own, another chat's is main's; STATE.md takes main's Now block and keeps both hand texts
OWN, OTHER, STATE = 'sessions/active/feat-x.md', 'sessions/active/other.md', 'projects/p/STATE.md'
state = lambda now, top='top', end='end': f'{top}\n<!-- NOW:BEGIN -->\n{now}\n<!-- NOW:END -->\n1\n2\n3\n4\n5\n{end}\n'
b = Box(); b.put(OWN, 'base\n'); b.put(OTHER, 'base\n'); b.put(STATE, state('base')); b.save('s'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.put(OWN, 'mine\n'); b.put(OTHER, 'mine\n'); b.put(STATE, state('mine', end='mine-end')); b.save('mine'); b.on_main(lambda: (b.put(OWN, 'theirs\n'), b.put(OTHER, 'theirs\n'), b.put(STATE, state('theirs', top='theirs-top'))))
r = b.merge(); m = 'HEAD'
check("own session page kept, the other chat's from main, STATE.md's block from main with both hand texts",
      r.returncode == 0 and b.read(OWN) == 'mine\n' and b.read(OTHER) == 'theirs\n' and b.read(STATE) == state('theirs', 'theirs-top', 'mine-end'), r.stdout + r.stderr + b.read(OWN) + b.read(OTHER) + b.read(STATE)); done(b)
# three parents, and a bad merge that is already on main
b = Box(); b.add(COSTS, 'mine'); b.save('mine')
for n in ('one', 'two'): b.g('switch', '-q', '-c', n, 'main'); b.put(n, n); b.save(n)
b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-edit', 'one', 'two'); r = b.merge('--verify')
check('a merge of three commits is refused', r.returncode == 1 and 'one branch at a time' in r.stderr, r.stdout + r.stderr); done(b)
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.')); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('fetch', '-q', 'origin'); r = b.merge('--verify')
check('a merge that is already on main is not judged again', r.returncode == 0 and 'checked 0' in r.stdout, r.stdout + r.stderr); done(b)
# refused before anything: on main, or a merge under way
b = Box(); b.g('switch', '-q', 'main'); r = b.merge(); check('refused on main', r.returncode == 1 and 'you are on main' in r.stderr, r.stderr); done(b)
b = Box(); plain(b); b.g('fetch', '-q', 'origin'); sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); r = b.merge()
check('refused while a merge is in progress', r.returncode == 1 and 'already in progress' in r.stderr, r.stdout + r.stderr); done(b)
# killed just before the branch moved: the stale note is dropped, no generator runs for it
b = Box(); (b.w / '.git/merge_main_pending.feat-x').write_text(json.dumps(dict(merge=b.g('rev-parse', 'main').strip(), carried='', untracked=[])))
b.g('switch', '-q', 'main'); b.put('z', 'z'); b.save('later'); tip = b.head(); b.g('switch', '-q', 'feat/x'); (b.w / '.git/merge_main_pending.feat-x').write_text(json.dumps(dict(merge=tip, carried='', untracked=[])))
head0 = b.head(); r = b.merge('--offline'); check('a note for a merge the branch never got is dropped', b.head() == head0 and not (b.w / '.git/merge_main_pending.feat-x').exists() and b.read('learning/QUEUE.md') in ('', 'feat/x\n'), r.stdout + r.stderr); done(b)
# the built commit is checked before the branch moves: a building step that loses a row stops there
b = Box(); plain(b); head0 = b.head()
r = sh(b.w, sys.executable, '-c', "import sys; sys.path.insert(0, 'scripts'); import merge_main as m; m.agents.union_lines = lambda first, base, other: list(first); sys.exit(m.main([]))")
check('a built merge that lost a row never reaches the branch', r.returncode == 1 and 'does not hold both sides' in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)

# a merge holds what git makes of its parents: no edit of its own, nothing thrown away
def carried(spoil):
    return by_hand(spoil)
b = by_hand(lambda b: (b.put('evil.py', 'x\n'), b.put('other.py', 'a = 666\n'))); r = b.merge('--verify')
check('a change that is on neither side is refused', r.returncode == 1 and 'evil.py' in r.stderr and 'other.py' in r.stderr and 'neither side' in r.stderr, r.stdout + r.stderr)
(b.w / 'evil.py').unlink(); (b.w / 'other.py').unlink(); b.save('take it out'); r = b.merge('--verify')
check('and a later commit that puts git\'s own result back repairs it', r.returncode == 0, r.stdout + r.stderr)
b.put('other.py', 'a = 666\n'); b.save('the edit on its own'); r = b.merge('--verify'); check('after which the edit is an ordinary commit', r.returncode == 0, r.stdout + r.stderr); done(b)
b = Box(); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: (b.put('code.py', 'a = 2\n'), b.put('theirs.py', 't\n'))); b.g('fetch', '-q', 'origin')
b.g('merge', '-q', '--no-edit', '-s', 'ours', 'origin/main'); r = b.merge('--verify')
check("a merge that throws main's code away is refused", r.returncode == 1 and 'code.py' in r.stderr and 'theirs.py' in r.stderr, r.stdout + r.stderr); done(b)
# marks a parent already had are not this merge's
PAGE = '<<<<<<< example\n1\n2\n3\n4\n5\n6\n7\n8\n'
b = Box(); b.put('docs/m.md', PAGE); b.save('a page that shows a mark'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.put('docs/m.md', 'mine\n' + PAGE); b.save('mine'); b.on_main(lambda: b.put('docs/m.md', PAGE + 'main\n')); b.g('fetch', '-q', 'origin'); b.g('merge', '-q', '--no-edit', 'origin/main'); r = b.merge('--verify')
check('a mark line a parent already held is let through', r.returncode == 0 and 'checked 1' in r.stdout, r.stdout + r.stderr); done(b)
# the judge is main's copy of the tool, read out of git
def hooked(spoil_tool):
    b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', '.'))
    (b.w / '.githooks').mkdir()
    for f in ('pre-push', 'secret_patterns.sh', 'secret-patterns.txt', 'verify_merges.sh'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
    b.g('config', 'core.hooksPath', str(b.w / '.githooks')); spoil_tool(b); return b, sh(b.w, 'git', 'push', 'origin', 'feat/x')
EXIT0 = 'import sys; sys.exit(0)\n'
for what, spoil in (('an uncommitted edit of the folder copy', lambda b: b.put('scripts/merge_main.py', EXIT0)), ('a deleted folder copy', lambda b: (b.w / 'scripts/merge_main.py').unlink()),
                    ('a tool the branch changed and committed', lambda b: (b.put('scripts/merge_main.py', EXIT0), b.g('commit', '-qam', 'own judge')))):
    b, r = hooked(spoil); check(f'main\'s tool judges, whatever {what} says', r.returncode != 0 and 'merge check' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
b, r = hooked(lambda b: (b.w / '.githooks/verify_merges.sh').unlink()); check('a hooks folder without verify_merges.sh refuses the push', r.returncode != 0 and 'verify_merges.sh is missing' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
b = by_hand(lambda b: None); b.g('update-ref', '-d', 'refs/remotes/origin/main'); r = sh(b.w, 'bash', str(ROOT / '.githooks/verify_merges.sh'), 'HEAD')
check("without main's copy the commit's own judges, and the output says so", r.returncode == 0 and 'judged by the tool of HEAD' in r.stdout, r.stdout + r.stderr); done(b)
# a failed git read stops the merge
b = Box(); plain(b); head0 = b.head(); r = b.merge(**b.wrap('" cat-file "', 'exit 128'))
check('a failed git read stops the merge and nothing changes', r.returncode == 1 and 'cat-file' in r.stderr and b.head() == head0, r.stdout + r.stderr); done(b)
# a generated page only the branch changed still comes out as main's in the merge commit
b = Box(); b.put('content/BOARD.md', 'mine only\n'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); r = b.merge()
check("the merge commit holds main's copy of a generated page main did not touch", r.returncode == 0 and b.g('show', 'HEAD~1:content/BOARD.md') == 'base\n', r.stdout + r.stderr); done(b)
# only the generators' own pages go into the second commit
b = Box(); plain(b); b.add('.git/info/exclude', 'stray-write'); b.put('stray-write', '')
b.put('scripts/rules.py', GEN['rules.py'] + "if pathlib.Path('stray-write').exists(): pathlib.Path('code.py').write_text('stray\\n')\n"); b.save('gen'); r = b.merge()
check('a file a generator should not write is named, not committed', r.returncode == 0 and 'code.py' in r.stdout and b.g('show', 'HEAD:code.py') == 'a = 1\n', r.stdout + r.stderr); done(b)
# two merge bases: refused by the tool, and no lease exemption
def crossed(b):
    b.g('switch', '-q', 'main'); b.put('theirs.py', 't\n'); b.put('t.txt', 't'); b.save('t'); b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--ff-only', 'main')
    b.put('f.txt', 'f\n'); b.save('F1'); f1 = b.head(); b.g('switch', '-q', 'main'); b.put('m.txt', 'm\n'); b.save('M1'); m1 = b.head()
    b.g('merge', '-q', '--no-ff', '--no-edit', f1); b.put('theirs.py', 't2\n'); b.save('t2'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', 'feat/x'); b.g('merge', '-q', '--no-ff', '--no-edit', m1)
b = Box(); crossed(b); head0 = b.head(); r = b.merge()
check('two merge bases are refused', r.returncode == 1 and '2 merge bases' in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)
# --no-replace-objects: a replacement ref cannot stand in for what is really there
b = by_hand(lambda b: b.g('checkout', 'MERGE_HEAD', '--', COSTS)); bad = b.g('rev-parse', 'HEAD:' + COSTS).strip()
b.put('good.tmp', 'h\nbase\nmine-cost\n'); good = b.g('hash-object', '-w', 'good.tmp').strip(); b.g('replace', bad, good); r = b.merge('--verify')
check('a replaced blob does not fool the merge check', r.returncode == 1 and 'mine-cost' in r.stderr, r.stdout + r.stderr); done(b)

# a lesson the union merge brings back is dropped before learn.py can archive it a second time
b = Box(); b.on_main(lambda: b.put('scripts/learn.py', "import pathlib\nm, a = pathlib.Path('memory/MEMORY.md'), pathlib.Path('memory/ARCHIVE.md')\nL = m.read_text().splitlines()\n"
                 "old = [l for l in L if 'old lesson' in l]\nm.write_text(''.join(l + '\\n' for l in L if l not in old)); a.write_text(a.read_text() + ''.join(l + '\\n' for l in old))\n")); b.g('rebase', '-q', 'main')
b.put('memory/MEMORY.md', '# M\n- 2026-01-01 old lesson\n- 2026-01-03 mine\n- 2026-01-02 kept\n'); b.save('mine')
b.on_main(lambda: (b.put('memory/ARCHIVE.md', '# A\n- 2026-01-01 old lesson\n'), b.put('memory/MEMORY.md', '# M\n- 2026-01-02 kept\n')))
r = b.merge()
check('no lesson is archived twice', r.returncode == 0 and b.read('memory/ARCHIVE.md').count('old lesson') == 1, r.stdout + r.stderr + b.read('memory/ARCHIVE.md'))
done(b)


# a builder (leases): the tool's merge needs none; a hand merge still passes the hook's exemption
b = Box(); both_sides(b); b.g('switch', '-q', 'main'); wt = b.td / 'wt'; b.g('worktree', 'add', '-q', str(wt), 'feat/x')
reg = sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'b1', '--role', 'builder', '--parent', 'main-x', '--worktree', str(wt), '--area', 'feature.py')
hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True); hook.write_text('#!/bin/sh\nexec python3 scripts/agents.py hook-commit\n'); hook.chmod(0o755)
b.g('config', 'core.hooksPath', str(hook.parent))
sh(b.w, sys.executable, 'scripts/agents.py', 'lease', 'b1', 'learning/QUEUE.md')
r = sh(wt, 'bash', 'scripts/merge_main.sh', AGENT_ID='b1')
check("a builder merges main with the tool", reg.returncode == 0 and r.returncode == 0, reg.stderr + r.stdout + r.stderr)
(wt / 'code.py').write_text('a = 9\n'); sh(wt, 'git', 'add', '-A'); r = sh(wt, 'git', 'commit', '-qm', 'outside', AGENT_ID='b1')
check('the lease check still refuses a file outside its lease', r.returncode != 0 and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
# committing a review log or debt row after the retro does not stale it
b = Box(); before = b.fp()
for p in (ROUNDS, 'ops/review_debt.csv', 'docs/reviews/r.md', 'sessions/costs.csv', 'content/BOARD.md'): b.add(p, 'row')
b.save('records'); check('record files (review logs, debt, costs, board) do not change the retro fingerprint', b.fp() == before, f'{before} {b.fp()}')
b.put('code.py', 'a = 5\n'); check('a code change does', b.fp() != before)
done(b)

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
b = builder_box(); old = b.g('rev-parse', 'main').strip(); b.on_main(lambda: b.put('theirs.py', 't2\n')); b.g('fetch', '-q', 'origin'); b.g('merge', '-q', '--no-edit', 'origin/main')
wt = as_builder(b); pathlib.Path(wt, sh(wt, 'git', 'rev-parse', '--git-path', 'MERGE_HEAD').stdout.strip()).write_text(old + '\n'); (wt / 'theirs.py').write_text('t\n'); sh(wt, 'git', 'add', 'theirs.py')
refused('a hand-written MERGE_HEAD naming old main reverts nothing', b, wt, 'theirs.py')
# a record page settled any other way than main's lines then ours needs its lease
b = builder_box(); b.on_main(lambda: b.put('theirs.py', 't2\n')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
(wt / 'memory/MEMORY.md').write_text('# M\nrewritten\n'); sh(wt, 'git', 'add', 'memory/MEMORY.md')
refused('a record page rewritten during a merge needs its lease', b, wt, 'memory/MEMORY.md')
# main's own change and main's own deletion still need none
b = builder_box(); b.on_main(lambda: (b.put('theirs.py', 't2\n'), (b.w / 'other.py').unlink())); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
r = sh(wt, 'git', 'commit', '-qm', 'm', AGENT_ID='b1'); check("main's change and deletion need no lease", r.returncode == 0, r.stdout + r.stderr); shutil.rmtree(b.td, ignore_errors=True)
# git failing while a line file is read inside the hook: no exemption
b = builder_box(); b.on_main(lambda: b.add('memory/ARCHIVE.md', 'main')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
(wt / 'memory/ARCHIVE.md').write_text('forged\n'); sh(wt, 'git', 'add', '-A'); d = b.td / 'bin'; d.mkdir(); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" show "*|*" cat-file "*) exit 128;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
r = sh(wt, sys.executable, 'scripts/agents.py', 'hook-commit', AGENT_ID='b1', PATH=f'{d}:' + os.environ['PATH'])
check('git failing while a line file is read earns no exemption', r.returncode != 0 and 'outside what b1 holds' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
# a CR or a blank line added to a record page is a difference
for extra in ('main\r\n', 'main\n\n'):
    b = builder_box(); b.on_main(lambda: b.add('memory/ARCHIVE.md', 'main')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
    (wt / 'memory/ARCHIVE.md').write_bytes(('# A\n' + extra).encode()); sh(wt, 'git', 'add', 'memory/ARCHIVE.md')
    refused(f'a record page with {extra!r} needs its lease', b, wt, 'memory/ARCHIVE.md')
# MERGE_HEAD must be exactly one commit, on main's first-parent line
for what in ('two commits', 'a commit off the first-parent line'):
    b = builder_box(); b.g('switch', '-q', 'main'); b.g('switch', '-q', '-c', 'side'); b.put('theirs.py', 'side\n'); b.save('side'); side = b.head()
    b.g('switch', '-q', 'main'); b.put('other.py', 'o2\n'); b.save('m'); b.g('merge', '-q', '--no-ff', '--no-edit', '-X', 'theirs', 'side'); b.g('push', '-q', 'origin', 'main'); tip = b.head(); b.g('switch', '-q', 'feat/x')
    wt = as_builder(b); mh = pathlib.Path(wt, sh(wt, 'git', 'rev-parse', '--git-path', 'MERGE_HEAD').stdout.strip())
    mh.write_text(f'{tip}\n{side}\n' if what == 'two commits' else side + '\n'); (wt / 'theirs.py').write_text('side\n'); sh(wt, 'git', 'add', 'theirs.py')
    refused(f'MERGE_HEAD naming {what} earns no exemption', b, wt, 'theirs.py')# two merge bases: no exemption
b = builder_box(); crossed(b); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
refused('two merge bases earn no exemption', b, wt, 'theirs.py')
# a replaced commit cannot make the builder's own edit look like main's
b = builder_box(); b.on_main(lambda: b.put('theirs.py', 't2\n')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
tip = sh(wt, 'git', 'rev-parse', 'refs/remotes/origin/main').stdout.strip(); (wt / 'theirs.py').write_text('evil\n'); sh(wt, 'git', 'add', 'theirs.py')
fake = sh(wt, 'git', 'commit-tree', sh(wt, 'git', 'write-tree').stdout.strip(), '-p', tip + '~1', '-m', 'fake').stdout.strip(); sh(wt, 'git', 'replace', tip, fake)
r = sh(wt, sys.executable, 'scripts/agents.py', 'hook-commit', AGENT_ID='b1'); check('a replaced commit earns no exemption', r.returncode != 0 and 'theirs.py is outside' in r.stdout + r.stderr, r.stdout + r.stderr); done(b)
# a hung git read in the lease hook is cut off and earns nothing
b = builder_box(); b.on_main(lambda: b.put('theirs.py', 't2\n')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
e = b.wrap('" ls-files "', 'exec sleep 30'); import time; t0 = time.time()
r = sh(wt, sys.executable, '-c', "import sys; sys.path.insert(0, 'scripts'); import agents; agents.HOOK_GIT_SECONDS = 2; print(sorted(agents.merge_of_main(['theirs.py'])))", **e)
check('a hung git read earns no exemption and is cut off', r.stdout.strip() == '[]' and time.time() - t0 < 20, f'{time.time() - t0:.0f}s {r.stdout} {r.stderr}'); done(b)


# --- round 4 (24 Dec 2026)
import re
IGN = '.gitleaksignore'
def ignores(spoil=None, one_side=False):
    b = Box(); b.put(IGN, 'old\n'); b.save('i'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
    b.add(IGN, 'mine-fp'); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: (None if one_side else b.add(IGN, 'main-fp'), b.add(COSTS, 'main-cost'))); b.g('fetch', '-q', 'origin')
    if spoil is not None:
        sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put(COSTS, 'h\nbase\nmain-cost\nmine-cost\n'); b.put(IGN, spoil); b.save('hand merge')
    return b
b = ignores(); r = b.merge(); r2 = b.merge('--verify')
check('both sides adding a fingerprint: the tool merges, main\'s line first', r.returncode == 0 and b.read(IGN) == 'old\nmain-fp\nmine-fp\n' and r2.returncode == 0, r.stdout + r.stderr + r2.stderr + b.read(IGN)); done(b)
b = ignores('old\nmine-fp\n'); r = b.merge('--verify'); check("a hand merge that drops main's fingerprint line is named", r.returncode == 1 and 'main-fp' in r.stderr and IGN in r.stderr, r.stdout + r.stderr); done(b)
for one in (False, True):
    good = 'old\nmine-fp\n' if one else 'old\nmain-fp\nmine-fp\n'
    b = ignores(good + 'sneaked-fp\n', one_side=one); r = b.merge('--verify'); who = 'one side' if one else 'both sides'
    check(f'a fingerprint that only the merge holds is refused ({who} changed the file)', r.returncode == 1 and 'sneaked-fp' in r.stderr and 'neither side' in r.stderr, r.stdout + r.stderr)
    b.put(IGN, good); b.save('take it out'); b.add(IGN, 'sneaked-fp'); b.save('add it in a commit of its own'); r = b.merge('--verify')
    check(f'and taking it out, then adding it in an ordinary commit, passes ({who})', r.returncode == 0, r.stdout + r.stderr); done(b)

# three shared pages the tool does NOT settle (a line union would misfile an entry or break the YAML): it stops and nothing changes
for page, text, mine, main in (('memory/CORRECTIONS.md', '# C\n## a\n- x\n## b\n', '- mine\n', '- main\n'), ('memory/APPROVALS.md', '| a |\n', '| mine |\n', '| main |\n'),
                               ('ops/asks.yaml', '- id: 1\n', '- id: 2\n  video: m\n', '- id: 3\n  video: m\n')):
    b = Box(); b.put(page, text); b.save('p'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
    b.put(page, text + mine); b.save('mine'); b.on_main(lambda: b.put(page, text + main)); head0 = b.head(); r = b.merge()
    check(f'both sides adding to {page}: stopped by name, nothing changed', r.returncode == 1 and page in r.stderr and 'Merge by hand' in r.stderr and b.untouched(head0), r.stdout + r.stderr); done(b)

# every printed recovery, followed to its end
def with_append_only(b):
    for f in ('retro.py', 'clock.py'):
        if (ROOT / 'scripts' / f).exists(): shutil.copy(ROOT / 'scripts' / f, b.w / 'scripts' / f)
    b.put('tests/test_append_only.py', (ROOT / 'tests/test_append_only.py').read_text())
def append_only_ok(b): return sh(b.w, sys.executable, '-c', "import sys; sys.path.insert(0, 'tests'); import test_append_only as t; p = t.check(); print(p); sys.exit(bool(p))")
b = Box(); with_append_only(b); b.save('t'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.add(COSTS, 'mine-cost'); b.put('code.py', 'a = 3\n'); b.save('mine'); b.on_main(lambda: (b.add(COSTS, 'main-cost'), b.put('code.py', 'a = 2\n'))); r = b.merge()
check('the stop names the order to put record pages in and the generator step', r.returncode == 1 and "put main's new lines BEFORE yours" in r.stderr and 'ship.sh --prepare' in r.stderr and '--verify' in r.stderr, r.stderr)
sh(b.w, 'git', 'merge', '--no-edit', 'origin/main'); b.put('code.py', 'a = 23\n'); b.put(COSTS, 'h\nbase\nmain-cost\nmine-cost\n'); b.save('by hand')
r = b.merge('--verify'); r2 = append_only_ok(b); check('following it ends in a merge that passes --verify and the append-only check', r.returncode == 0 and r2.returncode == 0, r.stderr + r2.stdout + r2.stderr); done(b)
b = by_hand(lambda b: (b.g('checkout', 'HEAD', '--', COSTS), with_append_only(b))); r = b.merge('--verify')
check('a lost row of main says where it goes back', r.returncode == 0 or "one of main's before your own new lines" in r.stderr, r.stderr); done(b)
b = Box(); with_append_only(b); b.save('t'); b.g('push', '-q', 'origin', 'HEAD:main'); b.g('switch', '-q', 'main'); b.g('pull', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')
b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.add(COSTS, 'main-cost')); sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); b.put(COSTS, 'h\nbase\nmine-cost\n'); b.save('drops main row')
r = b.merge('--verify'); check('a dropped row of main is named with where it goes', r.returncode == 1 and 'main-cost' in r.stderr and "one of main's before your own new lines" in r.stderr, r.stderr)
r = append_only_ok(b); check('the append-only check says to merge with the tool', r.returncode == 1 and 'bash scripts/merge_main.sh' in r.stdout, r.stdout + r.stderr)
b.put(COSTS, 'h\nbase\nmain-cost\nmine-cost\n'); b.save('put back'); r = b.merge('--verify'); r2 = append_only_ok(b)
check('and following it ends in success', r.returncode == 0 and r2.returncode == 0, r.stderr + r2.stdout); done(b)
for what, spoil in (('a file only the merge adds', lambda b: b.put('evil.py', 'x\n')), ('an edited file', lambda b: b.put('other.py', 'a = 666\n')), ('a mode change', lambda b: (b.w / 'other.py').chmod(0o755))):
    b = builder_box(); b.add(COSTS, 'mine-cost'); b.save('mine'); b.on_main(lambda: b.put('code.py', 'a = 2\n')); b.g('fetch', '-q', 'origin')
    sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'origin/main'); spoil(b); b.save('spoiled'); r = b.merge('--verify'); cmd = re.search(r'commit of its own \((git [^)]*)\)', r.stderr)
    if cmd: sh(b.w, *cmd.group(1).split()); b.g('commit', '-qam', 'as printed')
    r2 = b.merge('--verify'); check(f'the printed repair for {what} ends in success', bool(cmd) and r2.returncode == 0, r.stderr + r2.stderr); done(b)
b = Box()
for n in ('s1', 's2'): b.g('switch', '-q', '-c', n, 'main'); b.put(n + '.py', 'x\n'); b.save(n)
b.g('switch', '-q', 'feat/x'); b.put('mine.py', 'm\n'); b.save('mine'); b.g('merge', '-q', '--no-edit', 's1', 's2'); r = b.merge('--verify'); cmd = re.search(r'(git reset --keep [0-9a-f]+)', r.stderr)
if cmd: sh(b.w, *cmd.group(1).split()); b.g('merge', '-q', '--no-edit', 's1'); b.g('merge', '-q', '--no-edit', 's2')
r2 = b.merge('--verify'); check('the printed way out of a three-commit merge ends in success', bool(cmd) and r2.returncode == 0 and (b.w / 's2.py').exists(), r.stderr + r2.stderr); done(b)

# verify_merges.sh reads the moving ref once, and a git that cannot read it judges nothing
b = by_hand(lambda b: None); log = b.td / 'calls'; (b.td / 'bin').mkdir(); (b.td / 'bin/git').write_text(f'#!/bin/sh\necho "$*" >> {log}\nexec {shutil.which("git")} "$@"\n'); (b.td / 'bin/git').chmod(0o755)
r = sh(b.w, 'bash', str(ROOT / '.githooks/verify_merges.sh'), 'HEAD', PATH=f'{b.td}/bin:' + os.environ['PATH'])
reads = [l for l in log.read_text().splitlines() if l.startswith(('show ', 'ls-tree --name-only'))]
check('the tool is read from one commit id of origin/main', r.returncode == 0 and len(reads) == 3 and all(re.search(r'\b[0-9a-f]{40}\b', l) for l in reads), f'{reads} {r.stderr}'); done(b)
b = by_hand(lambda b: None); r = sh(b.w, 'bash', str(ROOT / '.githooks/verify_merges.sh'), 'HEAD', **b.wrap('"origin/main^{commit}"', 'exit 128'))
check('a git that cannot read origin/main judges nothing', r.returncode != 0 and 'git cannot read origin/main' in r.stderr, r.stdout + r.stderr); done(b)

# every command of verify_merges.sh that can fail stops it: nothing is judged, nothing passes
VM = str(ROOT / '.githooks/verify_merges.sh')
b = by_hand(lambda b: None); r = sh(b.w, 'bash', VM, 'HEAD', **b.wrap('"ls-tree --name-only"', 'exit 128'))
check('a listing of origin/main that fails judges nothing', r.returncode != 0 and 'git cannot list origin/main' in r.stderr, r.stdout + r.stderr); done(b)
b = by_hand(lambda b: None); b.g('update-ref', '-d', 'refs/remotes/origin/main'); r = sh(b.w, 'bash', VM, 'HEAD', **b.wrap('"ls-tree --name-only"', 'exit 128'))
check('and so does a listing of the tip, with no origin/main', r.returncode != 0 and 'git cannot list HEAD' in r.stderr, r.stdout + r.stderr); done(b)
b = by_hand(lambda b: None); r = sh(b.w, 'bash', VM, 'HEAD', **b.wrap('" show "', 'exit 128'))
check('a tool that cannot be read judges nothing', r.returncode != 0 and 'cannot be read, so nothing was checked' in r.stderr, r.stdout + r.stderr); done(b)
# no temporary folder: it stops there. git show is a stand-in that only leaves a mark, so a script that went on writes nowhere
b = by_hand(lambda b: None); env_ = b.wrap('" show "', f': > {b.td}/went_on; exit 1'); (b.td / 'bin/mktemp').write_text('#!/bin/sh\nexit 1\n'); (b.td / 'bin/mktemp').chmod(0o755)
r = sh(b.w, 'bash', VM, 'HEAD', **env_)
check('without a temporary folder nothing is read', r.returncode != 0 and 'no temporary folder' in r.stderr and not (b.td / 'went_on').exists(), r.stdout + r.stderr); done(b)

# a fingerprint added on both sides is visible: no lease exemption for a builder's hand merge
b = builder_box(); b.g('switch', '-q', 'main'); b.put(IGN, 'old\n'); b.save('i'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x'); b.g('rebase', '-q', 'main')
b.add(IGN, 'mine-fp'); b.save('mine'); b.on_main(lambda: b.add(IGN, 'main-fp')); wt = as_builder(b); sh(wt, 'git', 'merge', '--no-commit', '--no-ff', 'refs/remotes/origin/main')
(wt / IGN).write_text('old\nmain-fp\nmine-fp\n'); sh(wt, 'git', 'add', IGN); refused('.gitleaksignore changed on both sides needs its lease', b, wt, IGN)

# a refusal names what it refused, however much the hook or git says around it
b = Box(); both_sides(b); hook = b.w / '.git/hooks/pre-commit'; hook.parent.mkdir(exist_ok=True)
hook.write_text("#!/bin/sh\necho 'REFUSED: the/refused-file is not yours'\ni=0; while [ $i -lt 200 ]; do echo filler-filler-filler-filler-filler; i=$((i+1)); done\necho 'Take it first: the-next-step'; exit 1\n"); hook.chmod(0o755)
b.g('config', 'core.hooksPath', str(hook.parent)); r = b.merge(); out = r.stdout + r.stderr
check('a long refusal of the generated pages still names the refused file and the next step', r.returncode != 0 and 'the/refused-file' in out and 'the-next-step' in out and 'characters left out' in out, out[-3000:]); done(b)
b = builder_box(); wt = as_builder(b)
sh(b.w, sys.executable, 'scripts/agents.py', 'lease', 'b1', *[f'held{i}.py' for i in range(30)])
(wt / 'other.py').write_text('9\n'); sh(wt, 'git', 'add', '-A'); r = sh(wt, 'git', 'commit', '-qm', 'm', AGENT_ID='b1'); out = r.stdout + r.stderr
check('the lease refusal names the file and lists a few held paths, not all', r.returncode != 0 and 'other.py is outside what b1 holds' in out and ' more)' in out and 'held29.py' not in out, out); done(b)

print('\n'.join(fails) if fails else 'merge_main ok'); sys.exit(1 if fails else 0)
