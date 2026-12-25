"""The push hook with one tool call failing at a time, what it must never let out: a key, a push to main, a push past auto-merge. Run: python3 tests/test_fault_prepush_scan.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import fails
from faultlib import inject
from fault_push_box import KEY, fixture, put

FIX = [fixture('a key in what is pushed', put('k.txt', KEY + '\n')),
       fixture('a push to main', to='main'),
       fixture('a push while auto-merge is on', record='PR=7\nAUTO=1\n')]
inject(FIX, ok_line='pre-push: ok (')
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'push hook fault injection (scan) ok'); sys.exit(1 if fails else 0)
