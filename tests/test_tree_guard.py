"""A test that changes the repo fails the check, and the C9 test no longer re-runs the suite inside the suite (22 Dec 2026: PR 131, the nested
`check_repo.py --fast` in test_c9_clean_tree took 442 s of its 600 s limit here and passed the limit on GitHub). Run: python3 tests/test_tree_guard.py"""
import os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tests'))

def repo():
    d = pathlib.Path(tempfile.mkdtemp(prefix='al-'))
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; env.update(GIT_CONFIG_GLOBAL='/dev/null')
    g = lambda *a: subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, env=env)
    (d / 'tests').mkdir(); (d / 'a.txt').write_text('1\n'); (d / '.gitignore').write_text('*.log\n')
    g('init', '-q'); g('add', '-A'); g('commit', '-qm', 'base')
    return d

def test_the_guard_sees_tracked_and_new_files_but_not_ignored_ones():
    import tree_guard
    d = repo(); guard = tree_guard.Guard(d)
    assert guard.changed() == ''
    (d / 'x.log').write_text('ignored'); assert guard.changed() == ''
    (d / 'a.txt').write_text('2\n'); assert 'a.txt' in guard.changed()
    assert guard.changed() == '', 'a change is reported once, to the test that made it'
    (d / 'a.txt').write_text('3\n'); assert 'a.txt' in guard.changed(), 'a second edit of an already changed file'
    (d / 'new.txt').write_text('n'); assert 'new.txt' in guard.changed()

def loop_of_check_repo(d, tests, slow=()):
    """Run check_repo.py's own test loop (cut out of the file) over made-up test files in a scratch repo -> its failures."""
    src = (ROOT / 'tests/check_repo.py').read_text()
    seg = src[src.index("TEST_LIMIT = int("):src.index('# Lint (audit row 15')]
    for n, body in tests.items(): (d / 'tests' / n).write_text(body)
    import json, re, signal
    if str(ROOT / 'scripts') not in sys.path: sys.path.insert(0, str(ROOT / 'scripts'))      # the loop imports tempcap; the scratch repo has no scripts
    ns = dict(os=os, sys=sys, subprocess=subprocess, signal=signal, time=time, pathlib=pathlib, json=json, re=re, ROOT=d, fails=[], LAPS=[], T_LAP=0,
              TEST_FILES=sorted(tests), SKIPPED=[], SLOW=set(slow), NO_TESTS=False, test_env=lambda n: {})
    exec(compile(seg, 'check_repo_loop', 'exec'), ns)
    return ns['fails']

def test_check_repo_fails_the_test_that_writes():
    writes = "import pathlib\n(pathlib.Path(__file__).resolve().parent.parent / 'a.txt').write_text('changed\\n')\n"
    d = repo(); fails = loop_of_check_repo(d, {'test_a_clean.py': 'pass\n', 'test_b_writes.py': writes, 'test_c_clean.py': 'pass\n'})
    assert len(fails) == 1 and 'test_b_writes.py' in fails[0] and 'a.txt' in fails[0], fails
    d = repo(); fails = loop_of_check_repo(d, {'test_s.py': writes}, slow={'test_s.py'})
    assert fails == [], 'slow tests are outside the rule, as they were when C9 ran check_repo --fast'

def test_c9_does_not_nest_the_suite():
    c9 = (ROOT / 'tests/test_c9_clean_tree.py').read_text()
    assert "'tests/check_repo.py', '--no-tests'" in c9 and "'tests/check_repo.py', '--fast'" not in c9, 'C9 runs the whole fast suite inside the suite'

if __name__ == '__main__':
    bad = 0
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f(); print('ok   ' + n)
            except Exception as e: bad += 1; print(f'FAIL {n}: {str(e)[:200]}')
    sys.exit(1 if bad else 0)
