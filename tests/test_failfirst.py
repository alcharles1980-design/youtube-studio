"""scripts/failfirst.py (rule Q3, PILOT_LESSONS 221): runs the real script in a scratch repo. A fix whose test passes without the fix, or has no test, is refused.
Mutation check: each guard removed from a copy must make the scenario fail. Run: python3 tests/test_failfirst.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / 'scripts/failfirst.py').read_text()
GOOD = 'import pathlib,sys\nsys.exit(0 if "fixed" in (pathlib.Path(__file__).parent.parent/"code.txt").read_text() else 1)\n'


def lock_scenario(script_text):
    d = pathlib.Path(tempfile.mkdtemp()); p = None
    try:
        for f in ('pipeline/render/engine/heavylock.py', 'pipeline/render/engine/diskcheck.py'): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, d / f)
        (d / 'scripts').mkdir(); (d / 'tests').mkdir(); (d / 'scripts/failfirst.py').write_text(script_text); (d / 'code.txt').write_text('broken'); (d / 'tests/slow_tests.txt').write_text('test_slow.py  # big\n')
        (d / '.gitignore').write_text('__pycache__/\n/lock*\n')
        def g(*a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()
        g('init', '-q', '-b', 'main'); g('add', '-A'); g('commit', '-qm', 'base'); base = g('rev-parse', 'HEAD')
        env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock'), 'PYTHONDONTWRITEBYTECODE': '1'}
        p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(120)', str(d / 'pipeline/render/engine')], env=env, stdout=subprocess.PIPE, text=True)
        assert p.stdout.readline().strip() == 'held'
        ff = lambda: subprocess.run([sys.executable, str(d / 'scripts/failfirst.py'), '--base', base], cwd=d, capture_output=True, text=True, timeout=120, env=env)
        (d / 'code.txt').write_text('fixed'); (d / 'tests/test_light.py').write_text(GOOD); g('add', '-A'); g('commit', '-qm', 'fix\n\nFixes: F1')
        r = ff(); assert r.returncode == 0, 'a light fix test runs while a render holds the lock: ' + r.stdout + r.stderr
        g('reset', '-q', '--hard', base); (d / 'code.txt').write_text('fixed'); (d / 'tests/test_slow.py').write_text(GOOD); g('add', '-A'); g('commit', '-qm', 'fix\n\nFixes: F1')
        r = ff(); assert r.returncode != 0 and 'another heavy job' in r.stdout + r.stderr, 'a slow fix test waits for the render: ' + r.stdout + r.stderr
    finally:
        if p: p.kill(); p.wait()
        shutil.rmtree(d, ignore_errors=True)


def scenario(script_text):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        (d / 'scripts').mkdir(); (d / 'tests').mkdir(); (d / 'scripts/failfirst.py').write_text(script_text); (d / 'code.txt').write_text('broken'); (d / 'tests/keep.txt').write_text('x')
        def g(*a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()
        def ff(base):
            r = subprocess.run([sys.executable, str(d / 'scripts/failfirst.py'), '--base', base], cwd=d, capture_output=True, text=True, timeout=120); return r.returncode, r.stdout + r.stderr
        def commit(msg, **files):
            for k, v in files.items():
                p = d / k.replace('__', '/').replace('_py', '.py').replace('_txt', '.txt'); p.write_text(v)
            g('add', '-A'); g('commit', '-qm', msg)
        g('init', '-q', '-b', 'main'); g('add', '-A'); g('commit', '-qm', 'base'); base = g('rev-parse', 'HEAD')
        def fresh(): g('checkout', '-q', '--force', '-B', 'work', base); g('clean', '-qfd')
        fresh(); commit('fix\n\nFixes: F1', code_txt='fixed', tests__test_a_py=GOOD); rc, out = ff(base); assert rc == 0, 'a real fail-first fix passes: ' + out
        fresh(); commit('fix\n\nFixes: F1', code_txt='fixed'); rc, out = ff(base); assert rc == 1 and 'adds or changes no test' in out, 'a fix with no test is refused: ' + out
        fresh(); commit('fix\n\nFixes: F1', code_txt='fixed', tests__test_a_py='pass\n'); rc, out = ff(base); assert rc == 1 and 'FAILS on the parent' in out, 'a test that passes without the fix is refused: ' + out
        fresh(); commit('fix\n\nFixes: F1', code_txt='still', tests__test_a_py=GOOD); rc, out = ff(base); assert rc == 1 and 'on the fix commit' in out, 'a test that fails with the fix is refused: ' + out
        fresh(); commit('fix\n\nFixes: F1', code_txt='fixed', tests__test_a_py=GOOD); commit('later break', code_txt='broken again'); rc, out = ff(base); assert rc == 1 and 'on HEAD' in out, 'a fix undone later is refused: ' + out
        fresh(); commit('no trailer', code_txt='fixed'); rc, out = ff(base); assert rc == 0, 'commits not marked as fixes are left alone: ' + out
        dies = 'import os, pathlib, signal, sys\nif "fixed" not in (pathlib.Path(__file__).parent.parent/"code.txt").read_text(): os.kill(os.getpid(), signal.SIGKILL)\n'
        fresh(); commit('fix\n\nFixes: F1', code_txt='fixed', tests__test_a_py=dies); rc, out = ff(base); assert rc == 1 and 'inconclusive: killed' in out, 'a test killed on the parent proves nothing: ' + out
        assert g('worktree', 'list').count('\n') == 0, 'the temporary worktree is removed'
    finally: shutil.rmtree(d, ignore_errors=True)


MUTATIONS = {
    'a signal counts as a failing test': ('if rc < 0 or rc in (126, 127, 137, 139):', 'if False:'),
    'slow fix tests unlocked': ("if any(heavy(sha) for sha, _ in todo):", "if False:"),
    'test not required': ("if not tests: return", "if False: return"),
    'parent failure not required': ("if 'fail' not in before.values():", "if False:"),
    'HEAD not run': ("bad += [f'{short}: {t} on HEAD", "bad += [] and [f'{short}: {t} on HEAD"),
    'fix commit result ignored': ("for r in [run_test(tree, t)] if r != 'pass']\n    at(git(", "for r in [run_test(tree, t)] if False]\n    at(git("),
}


def test_scenario(): scenario(SCRIPT)


def test_mutations_are_caught():
    for name, (old, new) in MUTATIONS.items():
        assert SCRIPT.count(old) == 1, f'mutation "{name}" no longer matches the script'
        try: scenario(SCRIPT.replace(old, new)); lock_scenario(SCRIPT.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def test_only_a_slow_fix_test_needs_the_heavy_lock(): lock_scenario(SCRIPT)


def test_ship_calls_it(): assert 'scripts/failfirst.py --base "$BASE"' in (ROOT / 'scripts/ship.sh').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'fail first test: all good'); sys.exit(1 if fails else 0)
