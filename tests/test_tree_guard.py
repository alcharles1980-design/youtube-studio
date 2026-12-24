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

def loop_of_check_repo(d, tests, slow=(), units=None, lanes=1):
    """Run check_repo.py's own test loop (cut out of the file) over made-up test files in a scratch repo -> its failures."""
    src = (ROOT / 'tests/check_repo.py').read_text()
    seg = src[src.index("TEST_LIMIT = int("):src.index('# Lint (audit row 15')]
    for n, body in tests.items(): (d / 'tests' / n).write_text(body)
    import json, re, signal
    if str(ROOT / 'scripts') not in sys.path: sys.path.insert(0, str(ROOT / 'scripts'))      # the loop imports tempcap; the scratch repo has no scripts
    ns = dict(os=os, sys=sys, subprocess=subprocess, signal=signal, time=time, pathlib=pathlib, json=json, re=re, ROOT=d, fails=[], LAPS=[], T_LAP=0,
              TEST_FILES=sorted(tests), SKIPPED=[], SLOW=set(slow), NO_TESTS=False, test_env=lambda n, lane=0: {}, SHARD='', UNITS=units, COUNTS={})
    os.environ['CHECK_REPO_LANES'] = str(lanes)      # always set here, so an outer run's value is never used
    exec(compile(seg, 'check_repo_loop', 'exec'), ns)
    assert len(ns['ROOTS']) == min(lanes, len(units or tests)) or len(units or tests) < 2, ns['ROOTS']
    loop_of_check_repo.last = ns
    return ns['fails']

def test_check_repo_fails_the_test_that_writes():
    writes = "import pathlib\n(pathlib.Path(__file__).resolve().parent.parent / 'a.txt').write_text('changed\\n')\n"
    d = repo(); fails = loop_of_check_repo(d, {'test_a_clean.py': 'pass\n', 'test_b_writes.py': writes, 'test_c_clean.py': 'pass\n'})
    assert len(fails) == 1 and 'test_b_writes.py' in fails[0] and 'a.txt' in fails[0], fails
    d = repo(); fails = loop_of_check_repo(d, {'test_s.py': writes}, slow={'test_s.py'})
    assert fails == [], 'slow tests are outside the rule, as they were when C9 ran check_repo --fast'

def test_lanes_give_each_side_by_side_test_its_own_copy_and_still_name_the_writer():
    writes = "import pathlib, time\ntime.sleep(1)\n(pathlib.Path(__file__).resolve().parent.parent / 'a.txt').write_text('changed\\n')\n"
    sees = "import pathlib, time\nr = pathlib.Path(__file__).resolve().parent.parent\ntime.sleep(2)\nassert (r / 'a.txt').read_text() == '1\\n', 'saw the other test\\'s write'\n"
    d = repo(); fails = loop_of_check_repo(d, {'test_a_writes.py': writes, 'test_b_sees.py': sees}, lanes=2)
    assert len(fails) == 1 and 'test_a_writes.py' in fails[0] and 'a.txt' in fails[0], fails
    assert len(loop_of_check_repo.last['LAPS']) == 2 and not loop_of_check_repo.last['ROOTS'][1].exists(), 'both ran; the copy is removed'
    d = repo(); fails = loop_of_check_repo(d, {'test_a.py': 'pass\n', 'test_b.py': 'raise SystemExit(1)\n'}, lanes=2)
    assert len(fails) == 1 and 'test_b.py fails' in fails[0], ('a failure in any lane is a failure of the check', fails)

def test_a_part_must_say_what_it_ran():
    says = "import os\nprint(f\"ci-part {os.environ['CI_PART']}: ran 2 of 4\")\n"
    d = repo(); fails = loop_of_check_repo(d, {'test_p.py': says}, units=['test_p.py#1of2', 'test_p.py#2of2'])
    assert fails == [] and loop_of_check_repo.last['COUNTS'] == {'test_p.py#1of2': '@2:4', 'test_p.py#2of2': '@2:4'}, (fails, loop_of_check_repo.last['COUNTS'])
    d = repo(); fails = loop_of_check_repo(d, {'test_p.py': 'pass\n'}, units=['test_p.py#1of2'])
    assert len(fails) == 1 and 'printed no "ci-part 1/2' in fails[0], fails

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
