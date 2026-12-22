"""ship.sh changed-checks list (PILOT_LESSONS 224): a branch that edits a guard is stopped until it says why, with the real ship.sh. Run: python3 tests/test_guard_list.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
GUARDS = ['scripts/ship.sh', 'scripts/fix_rounds.py', 'scripts/failfirst.py', 'scripts/evidence_lint.py', 'scripts/tempcap.py', 'pipeline/render/engine/heavylock.py', 'scripts/ids.py', 'ops/fix_areas.yaml',
          'pipeline/render/engine/diskcheck.py', 'scripts/approve.py', 'tests/temp_caps.txt', 'tests/evidence_baseline.txt', 'tests/slow_tests.txt']


def listed(ship_text):
    """-> the guards ship.sh names as changed when each one has been edited on a branch."""
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        def g(*a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()
        (d / 'scripts').mkdir(); (d / 'scripts/ship.sh').write_text(ship_text); g('init', '-q', '-b', 'main')
        for f in GUARDS[1:]: (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text('')      # empty stand-ins: each step of ship.sh that runs one does nothing
        g('add', '-A'); g('commit', '-qm', 'base'); g('switch', '-q', '-c', 'work')
        for f in GUARDS: (d / f).write_text((d / f).read_text() + '\n# edited\n')
        g('commit', '-qam', 'edit')
        r = subprocess.run(['bash', 'scripts/ship.sh', '--preflight-fast'], cwd=d, capture_output=True, text=True, timeout=120,
                           env={**os.environ, 'SHIP_MIN_FREE_GB': '0', 'SHIP_REPO': 'o/r', 'GH': 'false', 'GIT_CONFIG_GLOBAL': '/dev/null'})
        assert 'THIS BRANCH CHANGES THE CHECKS' in r.stderr and r.returncode == 1, r.stdout + r.stderr
        return {l.split()[-1] for l in r.stderr.splitlines() if l.startswith('ship:     ')}
    finally: shutil.rmtree(d, ignore_errors=True)


def test_every_guard_is_listed():
    got = listed((ROOT / 'scripts/ship.sh').read_text()); assert set(GUARDS) <= got, f'not listed: {sorted(set(GUARDS) - got)}'


if __name__ == '__main__':
    try: test_every_guard_is_listed()
    except AssertionError as e: print(f'test_every_guard_is_listed: {e}'); sys.exit(1)
    print('guard list test: all good')
