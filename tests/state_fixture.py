"""Shared helper for tests/test_state_*.py (setup review, 14 Dec 2026): a scratch copy of the repo as a FRESH git repository
(every tracked and not-ignored file, committed once), so a test can break things without touching the real one and proves
the checks work in a clone, where every file has the clone's own time."""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')


def run(cmd, cwd, timeout=120, env=None, check=False):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, env=env or ENV)
    if check and r.returncode: raise SystemExit(f'fixture: {cmd} failed: {r.stdout[-300:]} {r.stderr[-300:]}')
    return r


def make_repo(branch='fix/state'):
    d = pathlib.Path(tempfile.mkdtemp(prefix='statefix_'))
    files = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-co', '--exclude-standard', '-z'], capture_output=True, text=True, timeout=60).stdout.split('\0')
    for f in files:
        src = ROOT / f
        if not f or not src.is_file() or src.stat().st_size > 3_000_000 or f.startswith('.git/'): continue
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, d / f)
    run(['git', 'init', '-q', '-b', branch], d, check=True)
    run(['git', 'config', 'core.hooksPath', '/dev/null'], d)
    run(['git', 'add', '-A'], d, check=True)
    run(['git', 'commit', '-q', '-m', 'fixture'], d, check=True)
    return d


def state(d, *args, timeout=120):
    return run([sys.executable, 'scripts/state.py', *args], d, timeout)


def commit_all(d, msg='x'):
    run(['git', 'add', '-A'], d, check=True)
    run(['git', 'commit', '-q', '-m', msg], d, check=True)


def cleanup(d):
    shutil.rmtree(d, ignore_errors=True)
