"""The push hook's syntax checks with one tool call failing at a time. Run: python3 tests/test_fault_prepush_checks.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import fails
from faultlib import inject
from fault_push_box import fixture, put

FIX = [fixture('a script that does not parse', put('bad.sh', 'if\n')),
       fixture('python that does not parse', put('bad.py', 'def\n'))]
inject(FIX, ok_line='pre-push: ok (')
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'push hook fault injection (checks) ok'); sys.exit(1 if fails else 0)
