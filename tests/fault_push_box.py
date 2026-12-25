"""The repository the two push-hook fault files share (a helper, not a test)."""
import shutil, pathlib
from fast_merge_box import Box, sh
from faultlib import Fixture

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = 'AI' + 'za' + 'c' * 35      # built at run time, so this file holds no key-shaped string


def fixture(name, change=None, refuse=True, to='feat/x', record=None):
    b = Box(('agents.py', 'merge_main.py'))
    b.g('switch', '-q', 'main'); (b.w / '.githooks').mkdir()
    for f in ('pre-push', 'verify_merges.sh', 'secret_patterns.sh', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
    for p in ('scripts/fix_rounds.py', 'scripts/engine.py', 'scripts/rules.py', 'tests/test_append_only.py'): b.put(p, 'pass\n')
    b.put('ops/fix_areas.yaml', 'a: 1\n'); b.put('channel/CURRENT_RULES.md', 'r\n'); b.put('memory/MEMORY.md', '- 2026-01-01 a\n'); b.put('memory/ARCHIVE.md', '- 2025-01-01 z\n')
    b.save('tools'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x')
    b.put('n.py', 'pass\n'); b.put('n.sh', 'echo\n'); b.put('content/v/x.md', 'x\n'); b.put('channel/c.md', 'c\n'); b.save('work')
    b.on_main(lambda: b.put('other.py', 'o = 2\n')); b.g('merge', '-q', '--no-edit', 'main')
    if change: change(b)
    if record: (b.w / '.git/ship-state-feat-x').write_text(record)
    sha = b.g('rev-parse', 'HEAD')
    return Fixture(name, b, ['bash', '.githooks/pre-push'], stdin=f'refs/heads/feat/x {sha} refs/heads/{to} {"0" * 40}\n', refuse=refuse)


def put(p, t): return lambda b: (b.put(p, t), b.save('change'))


def lost_line(b):
    b.add('memory/DECISIONS.md', '- mine'); b.save('mine'); b.on_main(lambda: b.add('memory/DECISIONS.md', '- main'))
    sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'main'); b.put('memory/DECISIONS.md', '# D\n- old\n- mine\n'); b.save('hand merge that drops a line')
