"""The push hook (and the merge check it calls) with one tool call failing at a time: a merge that lost a line never goes out.
The calls are split over this file (the even ones) and test_fault_prepush_merge_2.py (the odd ones), each under 10 minutes.
Run: python3 tests/test_fault_prepush_merge_2.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import fails
from faultlib import inject
from fault_push_box import fixture, lost_line

FIX = [fixture('a merge that dropped a line', lost_line)]
inject(FIX, ok_line='pre-push: ok (', part=(1, 2))
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'push hook fault injection (merge 2) ok'); sys.exit(1 if fails else 0)
