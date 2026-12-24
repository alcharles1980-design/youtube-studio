"""A sound push with one tool call failing at a time: it is refused every time, never passed unread. Run: python3 tests/test_fault_prepush_sound.py"""
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import fails
from faultlib import inject
from fault_push_box import fixture

FIX = [fixture('a sound push', refuse=False)]
inject(FIX, ok_line='pre-push: ok (', allowed=(('git', 'worktree prune', 'clean-up of old work copies only'), ('git', 'worktree remove', 'clean-up after the checks have run')))
for f in FIX: shutil.rmtree(f.box.td, ignore_errors=True)
print('\n'.join(fails) if fails else 'push hook fault injection (sound) ok'); sys.exit(1 if fails else 0)
