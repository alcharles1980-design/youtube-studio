"""pipeline/cloudjobs/run_check.py's two job modes of the cloud gate (repeat, guards), on scratch repos. NOTHING IS LAUNCHED AND NOTHING IS SPENT.
Run: python3 tests/test_cloud_job.py"""
import contextlib, importlib.util, json, os, pathlib, shutil, subprocess, sys, time, types
import cloud_gate_fixture as fx      # first: it puts pipeline/ on the path
from cloud_gate_fixture import ROOT, FAILS, expect, git, tmp, patched
import cloud_checks as cc


# ---------- the job side: pipeline/cloudjobs/run_check.py ----------
def runner():
    spec = importlib.util.spec_from_file_location('run_check_gate', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]      # the job's lines go to its log only: this file's own output names its own failures
    return m


MOD = 'import os\ndef limit(n):\n    if n > 10: return 10\n    return n\ndef unused(n):\n    if n: return 1\n    return 2\ndef spin(n):\n    while n: n = n and os.environ.get("NEVER")\n    return 0\n'


TEST = 'import sys; sys.path.insert(0, "pipeline"); import mod\nif mod.limit(50) != 10: print("FAIL limit: no cap"); sys.exit(1)\nmod.spin(0)\nprint("ok")\n'


def job_repo():
    d = tmp('ys_gatejob_'); r = d / 'repo'; (r / 'pipeline').mkdir(parents=True); (r / 'tests').mkdir()
    (r / 'pipeline/mod.py').write_text(MOD); (r / 'tests/test_mod.py').write_text(TEST); (r / 'tests/test_red.py').write_text('raise AssertionError("always")\n')
    (r / 'tests/test_esc.py').write_text('import os, pathlib, sys; sys.path.insert(0, "pipeline"); import mod\nif mod.unused(1) != 1: pathlib.Path(os.environ["ESC"], "dropped").write_text("x")\n')
    (r / 'tests/test_litter.py').write_text('import pathlib, subprocess, sys; sys.path.insert(0, "pipeline"); import mod\npathlib.Path("left.txt").write_text("x"); pathlib.Path("pipeline/mod.py").write_text("broken(")\n')
    (r / '.gitignore').write_text('ignored/\n'); git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
    return d, r


def edit(i, was, now, tests, src=MOD, f='pipeline/mod.py'):
    a = src.encode().index(was.encode()); return dict(i=i, file=f, line=src[:src.index(was)].count('\n') + 1, kind='if', was=was, text=now, start=a, end=a + len(was.encode()), tests=tests)


def results(got): return [(x['i'], x['end'], x['test']) for x in got]


def test_the_guards_job():
    m = runner(); d, r = job_repo(); esc = d / 'root'; esc.mkdir()
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    rows = [edit(0, 'n > 10', 'False', ['tests/test_red.py', 'tests/test_mod.py']), edit(1, 'if n: return 1', 'if False: return 1', ['tests/test_mod.py']), edit(2, 'n > 10', 'False False', ['tests/test_mod.py']),
            edit(3, 'n > 10', 'False', ['tests/test_red.py']), edit(4, 'n > 10', 'False', []), edit(5, 'if n: return 1', 'if False: return 1', ['tests/test_red.py', 'tests/test_mod.py']),
            dict(edit(6, 'n > 10', 'False', ['tests/test_mod.py']), was='n > 99')]
    got = m.run_guards(run, r, dict(rows=rows), root=str(esc))
    expect(results(got)[0] == (0, 'RED', 'tests/test_mod.py') and got[0]['why'] == 'FAIL limit: no cap', f'a removal a test catches is RED, with the test and its failing line: {got[0]}')
    expect(results(got)[1] == (1, 'STILL GREEN', '') and got[1]['why'] == '', f'a removal no test notices is STILL GREEN: {got[1]}')
    expect(got[2]['end'] == 'RUNNER ERROR' and 'does not compile' in got[2]['why'] and got[6]['end'] == 'RUNNER ERROR' and 'not the one the edit was made from' in got[6]['why'] and got[4]['end'] == 'RUNNER ERROR', f'no edit on other text, none that does not compile, no row without a test: {got}')
    for i in (3, 5): expect(got[i]['end'] == 'NO VERDICT' and got[i]['test'] == 'tests/test_red.py' and 'not green on the unedited commit (exit 1' in got[i]['why'], f'D2: a test that is red unedited is never left out in silence: {got[i]}')
    expect((r / 'pipeline/mod.py').read_text() == MOD and git(r, 'status', '--porcelain', '--ignored') == '', 'the cloned copy is never edited')
    expect(run.steps[-1]['ok'] is True and run.steps[-1]['name'] == 'guard rows: 7 of 7' and all(x['seconds'] >= 0 for x in got), f'the job says it ran every row: {run.steps[-1]}')
    log = (d / 'log.txt').read_text(); expect('ROW 0 RED pipeline/mod.py:3 if [tests/test_mod.py] FAIL limit: no cap' in log, 'each row is in the job log')


def add_test(r, name, text):
    (r / name).write_text(text); git(r, 'add', '-A'); git(r, 'commit', '-qm', name)


def test_each_run_has_a_clean_copy():
    """G4: nothing one row leaves behind reaches the next"""
    m = runner(); d, r = job_repo()
    add_test(r, 'tests/test_dirty.py', 'import os, pathlib, sys\nfor p in (".git/busy", os.environ["HOME"] + "/busy", os.environ["TMPDIR"] + "/busy", "busy", "pipeline/__pycache__"):\n'
             '    if pathlib.Path(p).exists(): print("FAIL left over:", p); sys.exit(1)\n    pathlib.Path(p).write_text("x")\nsys.path.insert(0, "pipeline"); import mod\n'
             'pathlib.Path("pipeline/mod.py").write_text("broken(")\n')
    run = m.Run(d, time.time() + 600, dict(os.environ))
    got = m.run_guards(run, r, dict(rows=[edit(i, 'n > 10', 'False', ['tests/test_dirty.py']) for i in range(2)]))
    expect(results(got) == [(0, 'STILL GREEN', ''), (1, 'STILL GREEN', '')], f'each run is in its own clean copy with its own HOME and TMPDIR: {got}')
    add_test(r, 'tests/test_reach.py', f'import pathlib\npathlib.Path({str(r)!r}, "reached").write_text("x")\n')
    try: m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_reach.py'])])); expect(False, 'a run that changed the cloned copy must stop the job')
    except RuntimeError as e: expect('not as it was after a run of tests/test_reach.py' in str(e), f'{e}')


def counter(r, name, body):
    """a test whose n-th run does `body` (n from 1), counted in a file outside every copy"""
    add_test(r, name, f'import os, pathlib, sys\nf = pathlib.Path(os.environ["MARKS"], {name[-6:-3]!r}); n = int(f.read_text()) + 1 if f.exists() else 1; f.write_text(str(n))\nsys.path.insert(0, "pipeline"); import mod\n{body}\n')


def test_red_is_real():
    """G4, D2: flaky tests decide nothing"""
    m = runner()
    for name, body, tests, end, why in (
            ('tests/test_fl1.py', 'sys.exit(1 if n == 1 else 0)', ['tests/test_fl1.py', 'tests/test_mod.py'], 'RED', ''),
            ('tests/test_fl2.py', 'sys.exit(1 if n == 1 else 0)', ['tests/test_fl2.py'], 'NO VERDICT', 'not green on the unedited commit'),
            ('tests/test_fl3.py', 'sys.exit(1 if n == 2 else 0)', ['tests/test_fl3.py'], 'NO VERDICT', 'red once and green once'),
            ('tests/test_fl4.py', 'sys.exit(1 if n > 1 else 0)', ['tests/test_fl4.py'], 'NO VERDICT', 'after the rows'),
            ('tests/test_fl5.py', 'sys.exit(1 if n == 3 else 0)', ['tests/test_fl5.py'], 'NO VERDICT', 'after the rows')):
        d, r = job_repo(); (d / 'marks').mkdir(); counter(r, name, body)
        got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ, MARKS=str(d / 'marks'))), r, dict(rows=[edit(0, 'n > 10', 'False', tests)]))
        expect(got[0]['end'] == end and why in got[0]['why'], f'{name} {body}: {end}, got {got[0]}')


def test_an_edit_that_breaks_the_program_is_not_red():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ))
    bad = dict(edit(0, 'n > 10', 'nn > 10', ['tests/test_mod.py']), binds=['nn'])
    got = m.run_guards(run, r, dict(rows=[bad, dict(bad, i=1, binds=[])]))
    expect([x['end'] for x in got] == ['EDIT INVALID', 'RED'] and 'fault of the generator' in got[0]['why'], f'a name the edited statement binds going missing is the edit\'s fault; another is a caught guard: {got}')
    B = lambda out, **row_: m.edit_broke(out, dict(dict(file='pipeline/mod.py', text='x', binds=['a']), **row_))
    expect(B("NameError: name 'a' is not defined") and B("UnboundLocalError: cannot access local variable 'a' where it is not associated with a value") is True, 'a bound name missing')
    expect(B("ImportError: cannot import name 'a' from 'mod'") and not B("ImportError: no ffmpeg here") and not B("NameError: name 'b' is not defined") and B("NameError: name '__import__' is not defined", text='__import__("x")'), 'an import of a name the edit dropped; not the program\'s own errors')
    expect(B('  File "/w/row/repo/pipeline/mod.py", line 3\n    x =\nSyntaxError: bad') and not B('  File "/w/row/repo/pipeline/mod.py", line 3, in f\nSyntaxError: bad') and not B('  File "t.py", line 1\nSyntaxError: bad'), 'the reader could not read the edited file')
    expect(m.row_verdict(1, "NameError: name 'a' is not defined", False, dict(file='f', text='x', binds=['a']))[0] == 'EDIT INVALID' and m.row_verdict(0, "NameError: name 'a' is not defined", False, dict(binds=['a'], text='x', file='f'))[0] == 'STILL GREEN', 'only a red run can be the edit\'s fault')


def fake_run(m, d, seq, deadline=600):
    """run.sh answers from `seq`: (rc, out) , an exception, or 'cut' (stopped by the job's end)"""
    run = m.Run(d, time.time() + deadline, dict(os.environ)); it = iter(seq)
    def sh(cmd, **kv):
        x = next(it)
        if x == 'cut': run.deadline = time.time() + 2; return None, ''
        if isinstance(x, Exception): raise x
        return x
    run.sh = sh; return run


def test_the_job_ends_without_an_answer():
    m = runner(); d, r = job_repo(); esc = d / 'root'; esc.mkdir()
    one = [edit(0, 'if n: return 1', 'if False: return 1', ['tests/test_esc.py']), edit(1, 'n > 10', 'False', ['tests/test_mod.py'])]
    run = m.Run(d, time.time() + 600, dict(os.environ, ESC=str(esc)))
    got = m.run_guards(run, r, dict(rows=one), root=str(esc))
    expect(len(got) == 1 and got[0]['end'] == 'ESCAPE' and 'dropped' in got[0]['why'] and run.steps[-1]['ok'] is False, f'a new name in "/" during a row is an ESCAPE, and the job stops there: {got}')
    (esc / 'dropped').unlink()
    two = [edit(i, 'n > 10', 'False', ['tests/test_mod.py']) for i in range(2)]
    got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two), root=str(d / 'nosuchdir'))
    expect([x['end'] for x in got] == ['UNKNOWN (98)'] * 2 and 'not an escape' in got[0]['why'], f'a listing of "/" that cannot be made: {got}')
    for label, seq in (('before', [None, ['a']]), ('after', [['a'], None])):
        it = iter(seq)
        with patched(m, root_listing=lambda at: next(it)): got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two[:1]))
        expect([x['end'] for x in got] == ['UNKNOWN (98)'], f'a listing that could not be made {label} the row: {got}')
    expect(m.root_listing(str(esc)) == [] and m.root_listing(str(d / 'nosuchdir')) is None and 'tmp' in m.root_listing(), 'the listing: the names, or None when it cannot be read')
    ok, red = (0, ''), (1, 'FAIL y'); gone = BlockingIOError(11, 'x')
    for label, seq, end in (('not started before the rows', [gone, ok], 'NO VERDICT'), ('cut with the edit', [ok, 'cut'], 'NOT RUN'),
                            ('not started with the edit', [ok, gone, ok], 'UNKNOWN (98)'), ('cut while a red is run again', [ok, red, 'cut'], 'NOT RUN'), ('not started when run again', [ok, red, gone, ok], 'UNKNOWN (98)'), ('red twice', [ok, red, red, ok], 'RED'),
                            ('not green after', [ok, ok, red], 'NO VERDICT'), ('cut after', [ok, ok, 'cut'], 'NO VERDICT')):
        got = m.run_guards(fake_run(m, d, seq), r, dict(rows=two[:1]))
        expect([x['end'] for x in got] == [end], f'C1: {label}: {end}, got {got}')
    expect(m.run_guards(fake_run(m, d, ['cut']), r, dict(rows=two[:1])) == [], 'cut before the rows: no row is started')
    both = [edit(0, 'n > 10', 'False', ['tests/test_a.py', 'tests/test_b.py'])]
    for label, seq, end in (('caught by the second', [ok, ok, gone, red, red, ok, ok], 'RED'), ('not known for the first, green on the second', [ok, ok, gone, ok, ok, ok], 'UNKNOWN (98)'),
                            ('the second not green after, caught by the first', [ok, ok, red, red, ok, red], 'RED'), ('cut in the first: no other is started', [ok, ok, 'cut'], 'NOT RUN')):
        got = m.run_guards(fake_run(m, d, seq), r, dict(rows=both))
        expect([x['end'] for x in got] == [end], f'{label}: {end}, got {got}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); t0 = time.time()
    with patched(m, ROW_MIN_S=1.5): got = m.run_guards(run, r, dict(rows=[edit(0, 'while n:', 'while True:', ['tests/test_mod.py'])]))
    expect(got[0]['end'] == 'RED' and 'time limit' in got[0]['why'] and time.time() - t0 < 30, f'an edit that makes the test run for ever is stopped and is RED: {got} {time.time() - t0:.0f} s')
    expect(m.ROW_MIN_S == 60, 'the floor of a row\'s time limit is a minute')
    run = m.Run(d, time.time() + 600, dict(os.environ)); limits = []; real = run.sh
    def sh(cmd, **kv): limits.append(kv['limit']); return real(cmd, **kv)
    run.sh = sh
    with patched(m, ROW_MIN_S=0.001, time=types.SimpleNamespace(time=iter(range(0, 100000, 7)).__next__)): m.run_guards(run, r, dict(rows=two[:1]))
    expect(limits == [m.TEST_LIMIT, 63, 63, 63], f'the first unedited run has a test file\'s limit; the others three times what it took: {limits}')
    run = m.Run(d, time.time() + 59, dict(os.environ))
    got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(got == [] and run.steps[-1]['ok'] is False and run.steps[-1]['name'] == 'guard rows: 0 of 1', f'with under a minute left nothing is started, and the job says rows are missing: {run.steps[-1]}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); n = []
    def slow(cmd, **kv): n.append(1); run.deadline = time.time() + 70; return 0, ''
    run.sh = slow; got = m.run_guards(run, r, dict(rows=two))
    expect(got == [], f'time for the second unedited run of every test is kept: no row is started into it: {got}')
    import ctypes
    def no_lib(*a): raise OSError('no libc here')
    with patched(ctypes, CDLL=no_lib): got = m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), r, dict(rows=two[:1]))
    expect([x['end'] for x in got] == ['RED'], f'guards: without the orphan collector the rows still run: {got}')
    V = m.row_verdict
    expect(V(0, 'FAIL x', False) == ('STILL GREEN', '') and V(1, 'a\n  FAIL t: why\nb', False) == ('RED', 'FAIL t: why') and V(2, 'x\nAssertionError: boom', False)[1] == 'AssertionError: boom' and V(3, 'nothing', False) == ('RED', 'exit 3'),
           'verdict of one run: exit 0 is green whatever it printed; red names the failing line, or the exit code')
    expect(V(1, 'not ok 3 - x', False)[1] == 'not ok 3 - x' and V(1, 'x\n1 FAILED\n', False)[1] == '1 FAILED' and V(1, 'FAILURES everywhere', False) == ('RED', 'exit 1'), 'verdict of one run: the failing line')
    expect(V(None, '', False)[0] == 'RED' and V(None, '', True)[0] == 'NOT RUN' and V(98, 'OSError: x', False)[0] == 'UNKNOWN (98)', 'verdict of one run: its own limit, the job\'s end, not started')


def test_the_job_user_owns_the_copy():
    m = runner(); d, r = job_repo(); home = d / 'h'; home.mkdir(); (home / 'cfg').write_text('c')
    asked = []; real = m.subprocess.run
    def fake(cmd, **kv):
        if kv.get('user'): asked.append((cmd, kv['user'], kv['group'])); kv = {k: v for k, v in kv.items() if k not in ('user', 'group', 'extra_groups')}
        return real(cmd, **kv) if cmd[0] != 'pkill' else types.SimpleNamespace(returncode=0)
    add_test(r, 'tests/test_home.py', 'import os, pathlib, sys\nassert pathlib.Path(os.environ["HOME"], "cfg").read_text() == "c"\npathlib.Path("/tmp", "ys_gate_left_" + str(os.getpid())).write_text("x")\n')
    before = set(os.listdir('/tmp'))
    run = m.Run(d, time.time() + 600, dict(os.environ, HOME=str(home))); run.user = 'runner'; real_sh = run.sh
    run.sh = lambda cmd, **kv: real_sh(cmd, **dict(kv, user=None))
    with patched(m.subprocess, run=fake): got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_home.py'])]))
    expect([x['end'] for x in got] == ['STILL GREEN'] and asked and {(u, g_) for _, u, g_ in asked} == {('runner', 'runner')}, f'with a test user every copy is made as that user, with its HOME as the job set it up: {got}')
    expect(not [n for n in set(os.listdir('/tmp')) - before if n.startswith('ys_gate_left_')], 'what a run left in /tmp is removed')
    try: m.run_guards(m.Run(d, time.time() + 600, dict(os.environ)), d / 'nosuch', dict(rows=[])); expect(False, 'a copy that cannot be checked must stop the job')
    except (RuntimeError, OSError): pass


def test_sweep_and_repeat():
    m = runner(); d, r = job_repo()
    alive = subprocess.Popen(['sleep', '30']); t0 = time.time()
    expect(m.sweep(None) == 0 and time.time() - t0 < 5, 'sweep: a child that is still alive is not waited for')
    alive.kill(); alive.wait()
    p = subprocess.Popen(['true']); time.sleep(0.3)
    expect(m.sweep(None) == 1 and m.sweep(None) == 0, 'sweep: every dead child is collected, and it says how many')
    killed = []
    with patched(m.subprocess, run=lambda cmd, **kv: killed.append(cmd)): m.sweep('runner'); m.sweep(None); m.sweep('')
    expect(killed == [['pkill', '-KILL', '-u', 'runner']], f'sweep: what the test user left running is killed, and only with a user: {killed}')
    def gone(cmd, **kv): raise OSError('no pkill')
    with patched(m.subprocess, run=gone): expect(m.sweep('runner') == 0, 'sweep: a machine that cannot start pkill still collects')

    run = m.Run(d, time.time() + 600, dict(os.environ))
    (r / 'tests/test_flaky.py').write_text('import pathlib, sys\nf = pathlib.Path("count"); n = int(f.read_text()) if f.exists() else 0; f.write_text(str(n + 1)); sys.exit(1 if n == 1 else 0)\n')
    (r / 'tests/test_slow.py').write_text('import time; time.sleep(30)\n')
    m.run_repeat(run, r, dict(files=['tests/test_flaky.py', 'tests/test_slow.py'], times=3, limit=1))
    got = [(s['name'], s['ok'], s['rc']) for s in run.steps]
    expect(got == [('tests/test_flaky.py #1', True, 0), ('tests/test_flaky.py #2', False, 1), ('tests/test_flaky.py #3', True, 0), ('tests/test_slow.py #1', False, None), ('tests/test_slow.py #2', False, None), ('tests/test_slow.py #3', False, None)],
           f'repeat: each file the asked number of times, numbered from 1, a run past the limit stopped: {got}')
    expect({s_['name'].rpartition(' #')[0] for s_ in run.steps} == {'tests/test_flaky.py', 'tests/test_slow.py'}, 'the step names are the file and the run')


def test_modes_reach_the_job():
    """the real main() of the job program, apt, pip and the upload stood in for"""
    m = runner(); d, src = job_repo()
    real = m.Run.must; ran = []
    def must(self, cmd, **kv): ran.append(cmd); return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append(json.loads((work / 'result.json').read_text()))
    def job(n, **part):
        spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='c', setup=['pip install setup-step'], image='i', timeout=900, work=str(d / f'w{n}'), **part)
        old = dict(os.environ)
        try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
        finally: os.environ.clear(); os.environ.update(old)
        return sent[-1]
    res = job(1, mode='guards', rows=[edit(0, 'n > 10', 'False', ['tests/test_mod.py'])])
    expect(res['ok'] is True and [(x['i'], x['end']) for x in res['rows']] == [(0, 'RED')] and ['bash', '-e', '-c', 'pip install setup-step'] in ran, f'guards mode: CI\'s installs first, the rows in result.json: {res}')
    res = job(2, mode='repeat', files=['tests/test_mod.py'], times=2, limit=60)
    expect(res['ok'] is True and [s['name'] for s in res['steps']] == ['tests/test_mod.py #1', 'tests/test_mod.py #2'] and 'rows' not in res, f'repeat mode: {res}')
    res = job(3, mode='tests', files=['tests/test_mod.py'])
    expect([s['name'] for s in res['steps']] == ['tests/test_mod.py'], f'tests mode is unchanged: {res}')
    expect(cc.TIMEOUT['guards'] == 1440 and cc.TIMEOUT['repeat'] == 3600 and cc.EXPECTED_MIN['guards'] == 11 and cc.EXPECTED_MIN['repeat'] == 8, 'the two kinds of job have their timeout and estimate in cloud_checks')


def test_c2_a_repeat_run_cut_by_the_job_is_no_run():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('import time; time.sleep(3)\n')
    run = m.Run(d, time.time() + 7.5, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/q.py'], times=10, limit=300))
    expect(run.steps[-1].get('cut') is True and len(run.steps) < 10 and not any(x.get('cut') for x in run.steps[:-1]), f'C2: {run.steps[-2:]}')
    n = len(run.steps); run.deadline = time.time() + 0.5; m.run_repeat(run, r, dict(files=['tests/q.py'], times=3, limit=300))
    expect(len(run.steps) == n, 'C2: no run is started when the job is at its end')


def test_c3_removing_a_syntaxerror_handler_is_a_caught_guard():
    out = 'Traceback (most recent call last):\n  File "t.py"\nSyntaxError: invalid syntax\n'
    expect(runner().row_verdict(1, out, False)[0] == 'RED', 'C3: a plain traceback ending in SyntaxError')


def test_the_job_keeps_and_marks_the_right_runs():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('pass\n'); (r / 'tests/z.py').write_text('import time; time.sleep(9)\n')
    run = m.Run(d, time.time() + 600, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/z.py'], times=1, limit=0.5))
    m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    run.deadline = time.time() + 4; m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    expect([(s['rc'], 'cut' in s) for s in run.steps] == [(None, False), (0, False), (0, False)], f'a run over its own limit, or ended well near the job\'s end, is not a cut one: {run.steps}')

    def counted(seq, deadline=600):
        run = fake_run(m, d, seq, deadline); n = []; sh = run.sh
        def count(*a, **k): n.append(1); return sh(*a, **k)
        run.sh = count; return run, n
    ok = (0, ''); two = [edit(i, 'n > 10', 'False', ['tests/test_a.py', 'tests/test_b.py']) for i in range(2)]
    run, n = counted([ok] * 20); m.run_guards(run, r, dict(rows=two))
    expect(len(n) == 8, f'each test runs twice on the unedited commit, however many rows use it, and once a row: {len(n)}')
    run, n = counted([ok, ok, (1, 'FAIL z'), (1, 'FAIL z'), ok, ok]); got = m.run_guards(run, r, dict(rows=two[:1]))
    expect(len(n) == 6 and got[0]['end'] == 'RED', f'after a red test no other is run for the row: {len(n)} {got}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); asked = []
    def late(*a, **k):
        asked.append(1)
        if len(asked) == 2: run.deadline = time.time() + 4
        return 0, ''
    run.sh = late; got = m.run_guards(run, r, dict(rows=[edit(0, 'n > 10', 'False', ['tests/test_a.py'])]))
    expect([x['end'] for x in got] == ['NO VERDICT'] and 'no time left' in got[0]['why'], f'a row whose test could not be run again afterwards has no verdict: {got}')


if __name__ == '__main__': fx.main(globals(), "the jobs of the gate (clean copies, red only when real, ten runs, the modes)")
