"""The fast steps of scripts/ship.sh (20 Dec 2026). Run: python3 tests/test_ship_fast.py
# Holds PILOT_LESSONS 171 (a ship stops AT ONCE under 6 GB free, naming the dry run and the biggest folders; render_fg.sh checks disk too)
# Holds PILOT_LESSONS 172 (the quick steps run FIRST, every failure is listed together, and the long repo check never starts if any fail)
Cases: low disk -> exit 1 at once, nothing else run; --preflight-fast lists ALL failing quick steps and never runs SHIP_TEST_CMD;
a real ship with a failing quick step never starts the repo check; all quick steps green -> --preflight-fast OK."""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

def setup(td):
    work, bare = td / 'work', td / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    (work / 'scripts').mkdir(parents=True)
    shutil.copy(ROOT / 'scripts/ship.sh', work / 'scripts/ship.sh'); shutil.copy(ROOT / 'scripts/ship_state.jq', work / 'scripts/ship_state.jq')
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null')
    (work / 'a.txt').write_text('1'); (work / 'learning/retros').mkdir(parents=True); (work / 'learning/retros/.gitkeep').write_text('')
    g('add', '-A'); g('commit', '-qm', 'base'); g('remote', 'add', 'origin', str(bare)); g('push', '-q', 'origin', 'main')
    g('switch', '-q', '-c', 'feat/x'); (work / 'a.txt').write_text('2'); g('add', '-A'); g('commit', '-qm', 'change')   # no retro on purpose
    return work, g

def ship(work, marker, env=None, args=('--preflight-fast',)):
    e = {**os.environ, 'SHIP_TEST_CMD': f'echo ran >> {marker}', 'SHIP_MIN_FREE_GB': '6', 'GIT_CONFIG_GLOBAL': '/dev/null', 'GH': 'false', 'SHIP_REPO': 'o/r'}
    e.update(env or {})
    return subprocess.run(['bash', 'scripts/ship.sh', *args], cwd=work, env=e, capture_output=True, text=True, timeout=120)

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td); marker = td / 'marker'
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '2.0'})
    check('under 6 GB: stops at once, names the dry run and the biggest folders', r.returncode == 1 and 'STOPPED AT ONCE' in r.stderr
          and 'media_prune.py clean' in r.stderr and 'biggest folders' in r.stderr and 'FAST CHECKS FAILED' not in r.stderr, r.stderr[-600:])
    check('under 6 GB: no repo check ran', not marker.exists())
    # two quick steps fail together: no retro on the branch, and a stub evals.py that says the cards are stale
    (work / 'scripts/evals.py').write_text('import sys; sys.exit(1)\n'); g('add', '-A'); g('commit', '-qm', 'evals stub')
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'})
    check('--preflight-fast lists every failing quick step in one run', r.returncode == 1 and 'FAST CHECKS FAILED: 3 failure' in r.stderr
          and 'no retro on this branch' in r.stderr and 'lessons index' in r.stderr and 'lesson cards' in r.stderr, r.stderr[-900:])
    check('--preflight-fast never starts the repo check', not marker.exists())
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'}, args=('title',))
    check('a real ship stops before the repo check when a quick step fails', r.returncode == 1 and 'FAST CHECKS FAILED' in r.stderr and not marker.exists(), r.stderr[-600:])
    # all green: a retro line on the branch and a passing evals stub
    (work / 'scripts/evals.py').write_text('import sys; sys.exit(0)\n'); (work / 'learning/retros/t.jsonl').write_text('{"task": "x", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'retro')
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'})
    check('all quick steps green -> FAST PREFLIGHT OK, repo check not run', r.returncode == 0 and 'FAST PREFLIGHT OK' in r.stdout and not marker.exists(), r.stderr[-600:])

# render_fg.sh checks disk before it starts a render
src = (ROOT / 'scripts/render_fg.sh').read_text()
check('render_fg.sh runs the disk preflight before starting a render', 'diskcheck.py' in src and src.index('diskcheck.py') < src.index('python3 pipeline/render/engine/render_video.py'))
print('\n'.join(fails) if fails else 'ship fast steps ok'); sys.exit(1 if fails else 0)
