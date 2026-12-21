"""One slug rule for branch names with slashes and spaces (review 01: the session file of video/<slug> is video-<slug>): the Python rule
(scripts/state.py slug) equals the shell rule in .claude/hooks/lib.sh for every name below, and the file name is what session_file() finds.
Run: python3 tests/test_state_slug.py"""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import state
fails = []
names = ['main', 'video/nvidia-jensen-huang', 'process/setup-review', 'fix/state', 'a/b/c', 'with space', 'video/x y/z', 'intake/14-Dec-script', 'x', '']
for n in names:
    sh = subprocess.run(['bash', '-c', 'BRANCH="$1"; echo "${BRANCH:-default}" | tr "/ " "--"', 'x', n], capture_output=True, text=True, timeout=20).stdout.strip()
    py = state.slug(n)
    cli = subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), 'slug', n or 'default'], capture_output=True, text=True, timeout=20).stdout.strip()
    if sh != py: fails.append(f'{n!r}: shell {sh!r} != python {py!r}')
    if n and cli != py: fails.append(f'{n!r}: cli {cli!r} != python {py!r}')
for f in sorted((ROOT / 'sessions/active').glob('*.md')):
    if '/' in f.stem or ' ' in f.stem: fails.append(f'{f.name}: not a slug')
if state.slug('video/nvidia-jensen-huang') != 'video-nvidia-jensen-huang': fails.append('the video session file name rule changed')
print('\n'.join(fails) if fails else 'state slug test: all good'); sys.exit(1 if fails else 0)
