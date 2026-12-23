#!/usr/bin/env python3
"""Fail first (docs/QUALITY_SYSTEM.md Q3; PILOT_LESSONS 221, 21 Dec 2026): a fix's test must FAIL without the fix and PASS with it, shown by running it.

  python3 scripts/failfirst.py --base REF     every commit REF..HEAD with a "Fixes: <finding id>" trailer (ship.sh runs this)

For each such commit: it adds or changes a test (tests/test_*.py or tests/test_*.sh). In a temporary git worktree: (1) the parent's code with that commit's test files -> at
least one must FAIL; (2) the commit itself -> all must pass; (3) HEAD -> all must pass. A hang, a signal or a worktree that cannot be made is not a "fail": it refuses."""
import fnmatch, os, pathlib, shutil, signal, subprocess, sys, tempfile, uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import tempcap  # noqa: E402
LIMIT = int(os.environ.get('FAILFIRST_TEST_LIMIT', '600'))


class Bad(Exception): pass


LOCK = None      # the heavy-lock record when this run holds it: the running test is named in it


ENV = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}


def git(*a, cwd=ROOT):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, env=ENV)
    if r.returncode: raise Bad(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout


def is_test(p): return fnmatch.fnmatch(p, 'tests/test_*.py') or fnmatch.fnmatch(p, 'tests/test_*.sh')


def heavy(sha):
    """-> the fix tests of this commit that are slow-listed (tests/slow_tests.txt): running those is heavy work."""
    f = ROOT / 'tests/slow_tests.txt'
    slow = {l.split('#')[0].strip() for l in f.read_text().splitlines()} if f.exists() else set()
    return [p for p in git('diff-tree', '--no-commit-id', '--name-only', '--no-renames', '--diff-filter=AM', '-r', sha).split('\n') if is_test(p) and p.split('/')[-1] in slow]


def run_test(tree, rel):
    """-> 'pass' | 'fail' | 'inconclusive: why'"""
    f = tree / rel
    if not f.is_file(): return 'inconclusive: the test file is not there'
    tmp = tempfile.mkdtemp(prefix='ff-'); p = None; tag = f'YS_RUN_{uuid.uuid4().hex}'
    env = {**{k: v for k, v in ENV.items() if k != 'YS_HEAVY_HELD'}, 'TMPDIR': tmp, 'PYTHONDONTWRITEBYTECODE': '1', 'YS_HEAVY_LOCK': f'{tmp}/heavy.lock', tag: '1'}
    if os.environ.get('YS_HEAVY_HELD'): env['YS_HEAVY_PARENT'] = os.environ['YS_HEAVY_HELD']      # if this run is SIGKILLed, the lock stays while the test lives
    try:
        p = subprocess.Popen(['bash' if rel.endswith('.sh') else sys.executable, str(f)], cwd=tree, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        if LOCK: heavylock.child(LOCK, p.pid)
        try: rc = p.wait(timeout=LIMIT)
        except subprocess.TimeoutExpired: rc = None
        tempcap.kill(p, tag); p.wait()
        if rc is None: return f'inconclusive: no result in {LIMIT} s'
        if rc < 0 or rc in (126, 127, 137, 139): return f'inconclusive: killed or could not run (exit {rc})'
        return 'pass' if rc == 0 else 'fail'
    finally:
        if p is not None and p.poll() is None: tempcap.kill(p, tag); p.wait()
        shutil.rmtree(tmp, ignore_errors=True)


def commit_failures(sha, fixes, tree):
    """-> list of failures for one fix commit; `tree` is the scratch worktree."""
    short = f'commit {sha[:8]} (Fixes: {", ".join(fixes)})'
    parents = git('rev-list', '--parents', '-n', '1', sha).split()[1:]
    if len(parents) != 1: return [f'{short}: a fix goes on a normal commit with one parent, not a merge or a first commit']
    files = git('diff-tree', '--no-commit-id', '--name-only', '--no-renames', '--diff-filter=AM', '-r', sha).split('\n')
    tests = [f for f in files if is_test(f)]
    if not tests: return [f'{short}: adds or changes no test (tests/test_*.py or tests/test_*.sh). Write the test that fails without the fix, in this commit']
    support = [f for f in files if f.startswith('tests/')]
    def at(rev):
        git('checkout', '-q', '--force', '--detach', rev, cwd=tree); git('clean', '-qfdx', cwd=tree)
    at(parents[0]); git('checkout', '-q', sha, '--', *support, cwd=tree)
    before = {t: run_test(tree, t) for t in tests}
    at(sha); bad = [f'{short}: {t} on the fix commit: {r}' for t in tests for r in [run_test(tree, t)] if r != 'pass']
    at(git('rev-parse', 'HEAD').strip()); bad += [f'{short}: {t} on HEAD: {r}' for t in tests for r in [run_test(tree, t)] if r != 'pass']
    if 'fail' not in before.values():
        bad.append(f'{short}: no test of the commit FAILS on the parent code, so none proves the fix (' + '; '.join(f'{t}: {r}' for t, r in before.items()) + ')')
    return bad


def check(base):
    todo = []
    for sha in git('rev-list', '--reverse', f'{base}..HEAD').split():
        fixes = [v.strip() for l in git('log', '-1', '--format=%(trailers:key=Fixes,valueonly,unfold)', sha).splitlines() for v in l.split(',') if v.strip()]
        if fixes: todo.append((sha, fixes))
    if not todo: return 0, []
    if any(heavy(sha) for sha, _ in todo):      # Q12: only then; light fix tests must not stop a ship while a render runs
        global LOCK, heavylock
        sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import heavylock; LOCK = heavylock.acquire('failfirst (a slow fix test)')
    hold = pathlib.Path(tempfile.mkdtemp(prefix='failfirst-')); tree = hold / 'tree'; bad = []
    try:
        git('worktree', 'add', '-q', '--detach', str(tree), 'HEAD')
        for sha, fixes in todo: bad += commit_failures(sha, fixes, tree)
    finally:
        subprocess.run(['git', 'worktree', 'remove', '--force', str(tree)], cwd=ROOT, capture_output=True, env=ENV)
        shutil.rmtree(hold, ignore_errors=True)
    return len(todo), bad


def stop(n, frame):
    """A kill or Ctrl-C becomes a normal exit, so the finally blocks stop the running test and remove the worktree and temp folders."""
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, signal.SIG_IGN)
    raise SystemExit(128 + n)


def main(argv):
    if len(argv) != 2 or argv[0] != '--base': print(__doc__); return 2
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, stop)
    try: n, bad = check(argv[1])
    except Bad as e: print(f'failfirst: REFUSED: {e}', file=sys.stderr); return 1
    print('\n'.join(bad) if bad else f'failfirst: ok ({n} fix commit(s) shown to fail without the fix and pass with it)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
