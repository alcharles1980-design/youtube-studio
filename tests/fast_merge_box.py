"""Scratch repo for tests/test_fast_merge.py, test_review_after.py and test_ship_train.py (a helper, not a test)."""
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

def sh(cwd, *a, **x): return subprocess.run(list(a), cwd=cwd, env=env(**x), capture_output=True, text=True, timeout=120)


class Box:
    def __init__(self, scripts=('agents.py',)):
        self.td = pathlib.Path(tempfile.mkdtemp(prefix='fm-')).resolve(); self.w = self.td / 'w'; (self.w / 'scripts').mkdir(parents=True)
        sh(self.td, 'git', 'init', '-q', '--bare', '-b', 'main', 'o.git')
        self.g('init', '-q', '-b', 'main'); self.g('config', 'core.hooksPath', '/dev/null')
        for f in scripts: shutil.copy(ROOT / 'scripts' / f, self.w / 'scripts' / f)
        for p, t in (('code.py', 'a = 1\n'), ('both.py', '1\n2\n3\n4\n5\n6\n7\n8\n'), ('other.py', 'o = 1\n'), ('memory/DECISIONS.md', '# D\n- old\n'), ('ops/fix_rounds.csv', 'h\nr0\n')): self.put(p, t)
        self.save('base'); self.g('remote', 'add', 'origin', str(self.td / 'o.git')); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', '-c', 'feat/x')

    def g(self, *a):
        r = sh(self.w, 'git', *a); assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout.strip()
    def put(self, p, t): (self.w / p).parent.mkdir(parents=True, exist_ok=True); (self.w / p).write_text(t)
    def add(self, p, line): self.put(p, (self.w / p).read_text() + line + '\n')
    def save(self, m): self.g('add', '-A'); self.g('commit', '-qm', m)
    def on_main(self, fn):
        self.g('switch', '-q', 'main'); fn(); self.save('main moves'); self.g('push', '-q', 'origin', 'main'); self.g('switch', '-q', 'feat/x')
    def reviewed(self):
        sha = self.g('rev-parse', 'HEAD'); rep = self.td / 'r.md'; rep.write_text(f'Review of {sha[:8]}\nVerdict: PASS\n')
        r = sh(self.w, sys.executable, 'scripts/agents.py', 'reviewed', 'feat/x', str(rep), sha); assert r.returncode == 0, r.stderr
    def merge(self):
        r = sh(self.w, 'git', 'merge', '--no-edit', '-q', 'origin/main')
        return r
    def covered(self): return sh(self.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x')
    def close(self): shutil.rmtree(self.td, ignore_errors=True)
