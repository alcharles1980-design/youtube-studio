"""scripts/ready_for_review.py (INBOX i647): READY only for a clean, pushed commit on which the real quick checks of ship.sh pass; it never asks for the retro.
Scratch repo, local bare origin. Run: python3 tests/test_ready_for_review.py"""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {str(detail)[-700:]}')
    print(('ok   ' if cond else 'FAIL ') + name)

ENV = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'SHIP_'))}
ENV.update(GIT_CONFIG_GLOBAL='/dev/null', GH='false', SHIP_REPO='o/r', SHIP_FAKE_FREE_GB='50', PYTHONDONTWRITEBYTECODE='1')
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); w = td / 'w'; (w / 'scripts').mkdir(parents=True)
    g = lambda *a: subprocess.run(['git', '-C', str(w), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True, env=ENV).stdout.strip()
    def ready(*a):
        r = subprocess.run([sys.executable, 'scripts/ready_for_review.py', *a], cwd=w, env=ENV, capture_output=True, text=True, timeout=120); return r.returncode, r.stdout + r.stderr
    def save(m): g('add', '-A'); g('commit', '-qm', m)
    subprocess.run(['git', 'init', '-q', '--bare', str(td / 'o.git')], check=True, env=ENV)
    for n in ('ship.sh', 'ship_state.jq', 'ready_for_review.py'): shutil.copy(ROOT / 'scripts' / n, w / 'scripts' / n)
    (w / 'learning/retros').mkdir(parents=True); (w / 'learning/retros/.gitkeep').write_text('')
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null'); save('base'); g('remote', 'add', 'origin', str(td / 'o.git')); g('push', '-q', 'origin', 'main')
    rc, out = ready(); check('main is never ready', rc == 1 and 'NOT READY' in out, out)
    g('switch', '-q', '-c', 'feat/x'); (w / 'a.txt').write_text('1'); rc, out = ready(); check('an uncommitted file', rc == 1 and 'a.txt' in out, out)
    (w / 'scripts/evals.py').write_text('import sys; sys.exit(1)\n'); save('a stale page'); rc, out = ready(); check('a commit that is not pushed', rc == 1 and 'not pushed' in out, out)
    g('push', '-q', 'origin', 'feat/x'); old = g('rev-parse', 'HEAD'); rc, out = ready()
    check('a failing quick check: not ready, and it is named', rc == 1 and 'lesson cards are stale' in out and 'READY FOR REVIEW' not in out, out)
    check('nothing on record yet', ready('--was', old)[0] == 1)
    (w / 'scripts/evals.py').write_text('import sys; sys.exit(0)\n'); save('fixed'); g('push', '-q', 'origin', 'feat/x'); head = g('rev-parse', 'HEAD'); rc, out = ready()
    check('clean, pushed, quick checks pass, no retro yet: READY is the last line', rc == 0 and out.split('\nship: !!!')[0].strip().splitlines()[-1] == f'READY FOR REVIEW feat/x {head}', out)
    check('--was: this commit yes, the one before it no, an unknown one no', (ready('--was', head)[0], ready('--was', old)[0], ready('--was', 'nosuch')[0]) == (0, 1, 1))
    check('it writes nothing in the tree', g('status', '--porcelain') == '')
    (w / 'b.txt').write_text('1'); save('later'); check('a later commit is not ready by the earlier line', ready('--was', 'HEAD')[0] == 1)
print('\n'.join(fails) or 'ready_for_review: all good'); sys.exit(1 if fails else 0)
