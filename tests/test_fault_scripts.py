"""The merge check, the review-after rules and the review tiers with one git (or python) call failing at a time: what must be refused stays refused,
and what passes untouched is never passed on a guess. Run: python3 tests/test_fault_scripts.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails
from faultlib import Fixture, inject

HEAD = 'date,branch,commit,lines,event,report,sha256,note\n'


def readable(b):
    for p in (b.td, *b.td.rglob('*')): p.chmod(p.stat().st_mode | (0o755 if p.is_dir() else 0o444))


def merged(name, lose):
    b = Box(('agents.py', 'merge_main.py'))
    b.add('memory/DECISIONS.md', '- mine'); b.save('mine'); b.on_main(lambda: b.add('memory/DECISIONS.md', '- main'))
    sh(b.w, 'git', 'merge', '--no-commit', '--no-ff', 'main'); b.put('memory/DECISIONS.md', '# D\n- old\n' + ('' if lose else '- main\n') + '- mine\n'); b.save('merge'); readable(b)
    return Fixture(name, b, ['python3', 'scripts/merge_main.py', '--verify'], refuse=lose)


def after(name, cmd, change=None, debt=None, refuse=True):
    b = Box(('agents.py', 'review_after.py', 'clock.py'))
    b.g('switch', '-q', 'main'); b.put('scripts/metrics.py', 'print(1)\n'); b.put('ops/review_debt.csv', HEAD + (f'2020-01-01,feat/old,{b.g("rev-parse", "HEAD")},3,debt,,,\n' if debt else ''))
    b.put('ops/review_after_allow.yaml', (ROOT / 'ops/review_after_allow.yaml').read_text()); b.save('tools'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x')
    if change: b.put(*change); b.save('change')
    readable(b)
    return Fixture(name, b, ['python3', 'scripts/review_after.py', *cmd], refuse=refuse)


def tier(name, reviewed, refuse):
    b = Box(('agents.py',)); b.put('code.py', 'a = 2\n'); b.save('code')
    if reviewed: b.reviewed()
    readable(b)
    return Fixture(name, b, ['python3', 'scripts/agents.py', 'ship-review', 'feat/x'], refuse=refuse)


FIX = [merged('a sound merge', False), merged('a merge that lost a line', True),
       after('review-after of a new program', ['check'], change=('scripts/new.py', 'x = 1\n')),
       after('review-after of a listed reporter', ['check'], change=('scripts/metrics.py', 'print(2)\n'), refuse=False),
       after('a debt older than a day', ['overdue'], debt=True), after('no debt owed', ['overdue'], refuse=False),
       tier('code with no review', False, True), tier('code with its review', True, False)]
inject(FIX)
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'scripts fault injection ok'); sys.exit(1 if fails else 0)
