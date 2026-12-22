"""Contract C9 inside tests/check_repo.py: a test must not leave a tracked or new file changed. Used after every test file it runs (22 Dec 2026;
until then test_c9_clean_tree ran the whole fast suite a second time to find this out, and no longer fitted its own time limit)."""
import subprocess


class Guard:
    def __init__(self, root):
        self.root = root
        self.last = self.snapshot()

    def snapshot(self):
        g = lambda *a: subprocess.run(['git', '-C', str(self.root), *a], capture_output=True, text=True, errors='replace').stdout
        return g('status', '--porcelain', '--untracked-files=all'), g('diff', 'HEAD')

    def changed(self):
        """-> '' or what changed since the last call (the status lines; an already-changed file edited again is named too)."""
        now = self.snapshot()
        was, self.last = self.last, now
        if now == was: return ''
        lines = sorted(set(now[0].splitlines()) ^ set(was[0].splitlines())) or now[0].splitlines()
        return '\n'.join(lines)[:600]
