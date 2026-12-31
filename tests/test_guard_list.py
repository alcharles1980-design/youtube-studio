"""ship.sh changed-checks list (PILOT_LESSONS 224): a branch that edits a guard is stopped until it says why, with the real ship.sh. Run: python3 tests/test_guard_list.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
GUARDS = ['scripts/ship.sh', 'scripts/fix_rounds.py', 'scripts/failfirst.py', 'scripts/evidence_lint.py', 'scripts/tempcap.py', 'pipeline/render/engine/heavylock.py', 'scripts/ids.py', 'ops/fix_areas.yaml',
          'pipeline/render/engine/diskcheck.py', 'scripts/approve.py', 'tests/temp_caps.txt', 'tests/evidence_baseline.txt', 'tests/slow_tests.txt',
          'scripts/commit_for.py', 'ops/file_owners.tsv']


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


def areas_edit(edit, new='share/worker.js', base='old: [scripts/ship.sh]\n'):
    """-> ship.sh's stderr for a branch that adds one new file and rewrites ops/fix_areas.yaml with `edit` (real ship.sh and fix_rounds.py)."""
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        def g(*a): subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, check=True)
        (d / 'scripts').mkdir(); (d / 'ops').mkdir()
        for f in ('ship.sh', 'fix_rounds.py', 'clock.py'): shutil.copy(ROOT / 'scripts' / f, d / 'scripts' / f)
        (d / 'ops/fix_areas.yaml').write_text(base); g('init', '-q', '-b', 'main'); g('add', '-A'); g('commit', '-qm', 'base'); g('switch', '-q', '-c', 'work')
        (d / new).parent.mkdir(parents=True, exist_ok=True); (d / new).write_text('x\n'); (d / 'ops/fix_areas.yaml').write_text(edit); g('add', '-A'); g('commit', '-qm', 'edit')
        r = subprocess.run(['bash', 'scripts/ship.sh', '--preflight-fast'], cwd=d, capture_output=True, text=True, timeout=120,
                           env={**os.environ, 'SHIP_MIN_FREE_GB': '0', 'SHIP_REPO': 'o/r', 'GH': 'false', 'GIT_CONFIG_GLOBAL': '/dev/null', 'PYTHONDONTWRITEBYTECODE': '1'})
        return r.stderr
    finally: shutil.rmtree(d, ignore_errors=True)


def test_a_new_area_for_new_files_is_said_not_stopped():
    e = areas_edit('old: [scripts/ship.sh]\nshare-page: [share/*]\n')
    assert 'THIS BRANCH CHANGES THE CHECKS' not in e and 'new area(s) for files new on this branch: share-page' in e, e


def test_a_new_area_over_files_already_in_an_area_stops():
    e = areas_edit('old: [share/*]\nshare-page: [share/*]\n', base='old: [share/*]\n')
    assert 'THIS BRANCH CHANGES THE CHECKS' in e, e


def test_any_other_change_of_the_areas_still_stops():
    for edit in ('old: [scripts/nothing]\nshare-page: [share/*]\n', 'share-page: [share/*]\n', 'old: [scripts/ship.sh]\nshare-page: [share/*, scripts/ship.sh]\n',
                 'old: [scripts/ship.sh]\nshare-page: [later/*]\n', 'old: [scripts/ship.sh, share/*]\n',
                 '# a comment dropped or added above the old lines\nold: [scripts/ship.sh]\nshare-page: [share/*]\n'):
        e = areas_edit(edit)
        assert 'THIS BRANCH CHANGES THE CHECKS' in e and 'ops/fix_areas.yaml' in e, (edit, e)


if __name__ == '__main__':
    fails = []
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e}')
    if fails: print('\n'.join(fails)); sys.exit(1)
    print('guard list test: all good')
