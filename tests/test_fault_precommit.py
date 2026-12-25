"""pre-commit with one tool call failing at a time: every time the commit is refused. Run: python3 tests/test_fault_precommit.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, fails
from faultlib import Fixture, inject

KEY = 'AI' + 'za' + 'c' * 35      # built at run time, so this file holds no key-shaped string
HOST = 'https://' + 'api.alpaca' + '.markets/v2'


def fixture(name, files, refuse=True):
    b = Box(('agents.py',))
    (b.w / '.githooks').mkdir()
    for f in ('pre-commit', 'secret_patterns.sh', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / f, b.w / '.githooks' / f)
    b.put('scripts/engine.py', 'import pathlib\npathlib.Path("content/BOARD.md").write_text("board\\n")\n')
    b.put('scripts/approve.py', 'pass\n'); b.put('continuity/state.schema.json', '{"required": ["objective"]}\n'); b.save('tools')
    for p, t in (('n.sh', 'echo\n'), ('n.py', 'pass\n'), ('content/v/status.md', 's\n'), ('sessions/active/x.state.json', '{"objective": "o"}\n'), *files): b.put(p, t)
    b.g('add', '-A')
    return Fixture(name, b, ['bash', '.githooks/pre-commit'], refuse=refuse)


FIX = [fixture('a sound commit', (), refuse=False),
       fixture('a secret', (('k.txt', KEY + '\n'),)),
       fixture('the live trading host in code', (('t.py', f'u = "{HOST}"\n'),)),
       fixture('a secrets file', (('.env', 'A=1\n'),)),
       fixture('media in a media folder', (('content/v/visuals/a.png', 'x\n'),)),
       fixture('a script that does not parse', (('bad.sh', 'if\n'),))]
inject(FIX)
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'pre-commit fault injection ok'); sys.exit(1 if fails else 0)
