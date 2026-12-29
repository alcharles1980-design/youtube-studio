"""pipeline/cloudjobs/run_check.py's repeat job (the cloud gate's part d), on scratch repos. NOTHING IS LAUNCHED AND NOTHING IS SPENT.
Run: python3 tests/test_cloud_job.py"""
import contextlib, importlib.util, io, json, os, pathlib, sys, tempfile, time, types
import cloud_gate_fixture as fx      # first: it puts pipeline/ on the path
from cloud_gate_fixture import ROOT, expect, git, tmp
import sys
sys.path.insert(0, str(ROOT / 'pipeline'))
import cloud_checks as cc, paidjob


# ---------- the job side: pipeline/cloudjobs/run_check.py ----------
def runner():
    spec = importlib.util.spec_from_file_location('run_check_gate', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]      # the job's lines go to its log only: this file's own output names its own failures
    return m


def job_repo():
    d = tmp('ys_gatejob_'); r = d / 'repo'; (r / 'tests').mkdir(parents=True)
    (r / 'tests/test_mod.py').write_text('print("ok")\n'); git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
    return d, r


def test_repeat():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ))
    (r / 'tests/test_flaky.py').write_text('import pathlib, sys\nf = pathlib.Path("count"); n = int(f.read_text()) if f.exists() else 0; f.write_text(str(n + 1)); sys.exit(1 if n == 1 else 0)\n')
    (r / 'tests/test_slow.py').write_text('import time; time.sleep(30)\n')
    m.run_repeat(run, r, dict(files=['tests/test_flaky.py', 'tests/test_slow.py'], times=3, limit=1))
    got = [(s['name'], s['ok'], s['rc']) for s in run.steps]
    expect(got == [('tests/test_flaky.py #1', True, 0), ('tests/test_flaky.py #2', False, 1), ('tests/test_flaky.py #3', True, 0), ('tests/test_slow.py #1', False, None), ('tests/test_slow.py #2', False, None), ('tests/test_slow.py #3', False, None)],
           f'repeat: each file the asked number of times, numbered from 1, a run past the limit stopped: {got}')


def test_upload_sends_the_runs_own_copy():
    """the real upload(), the hub stood in for: result and log go to runs/<tag>.*, which nothing writes over; the log and the pictures also to the check's folder"""
    m = runner(); work = pathlib.Path(tempfile.mkdtemp(prefix='ys_job_up_')); sent = []
    (work / 'result.json').write_text('{"tag": "t9"}'); (work / 'log.txt').write_text('the log'); (work / 'pack/sub').mkdir(parents=True); (work / 'pack/a.md').write_text('p')
    class Api:
        def __init__(self, token=None): self.token = token
        def create_commit(self, repo, ops, repo_type=None, commit_message=None): sent.append((repo, self.token, {o.path_in_repo: pathlib.Path(o.path_or_fileobj).read_text() for o in ops}))
    fake = types.SimpleNamespace(HfApi=Api, CommitOperationAdd=lambda path_in_repo, path_or_fileobj: types.SimpleNamespace(path_in_repo=path_in_repo, path_or_fileobj=path_or_fileobj))
    had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try: m.upload(dict(dir='checks/s/c', tag='t9', dataset='D'), work, 'tok')
    finally:
        del sys.modules['huggingface_hub']
        if had: sys.modules['huggingface_hub'] = had
    expect(len(sent) == 1 and sent[0][:2] == ('D', 'tok'), f'one commit to the dataset: {sent}')
    expect(sent and sent[0][2] == {'checks/s/c/log.txt': 'the log', 'checks/s/c/pack/a.md': 'p', 'runs/t9.json': '{"tag": "t9"}', 'runs/t9.log.txt': 'the log'},
           f'the result under the run\'s own name only: {sent and sorted(sent[0][2])}')


def test_modes_reach_the_job():
    """the real main() of the job program, apt, pip and the upload stood in for"""
    m = runner(); d, src = job_repo()
    real = m.Run.must; ran = []
    def must(self, cmd, **kv): ran.append(cmd); return real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.Run.must = must; m.versions = lambda run: {}; m.put = lambda *a: None; sent = []; m.upload = lambda spec, work, token: sent.append(json.loads((work / 'result.json').read_text()))
    def job(n, **part):
        spec = dict(tag='t', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='c', setup=['pip install setup-step'], image='i', timeout=900, work=str(d / f'w{n}'), **part)
        old = dict(os.environ)
        try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token'); m.main()
        finally: os.environ.clear(); os.environ.update(old)
        return sent[-1]
    res = job(2, mode='repeat', files=['tests/test_mod.py'], times=2, limit=60)
    expect(res['ok'] is True and [s['name'] for s in res['steps']] == ['tests/test_mod.py #1', 'tests/test_mod.py #2'] and ['bash', '-e', '-c', 'pip install setup-step'] in ran, f'repeat mode, after CI\'s installs: {res}')
    res = job(3, mode='tests', files=['tests/test_mod.py'])
    expect([s['name'] for s in res['steps']] == ['tests/test_mod.py'], f'tests mode is unchanged: {res}')
    expect(cc.TIMEOUT['repeat'] == 3600 and cc.EXPECTED_MIN['repeat'] == 8, 'the repeat job has its timeout and estimate in cloud_checks')


def test_where_the_job_works_when_the_spec_does_not_say():
    m = runner(); made = []
    class Stop(Exception): pass
    def run(work, deadline, env): made.append(str(work)); raise Stop()
    m.Run = run; old = dict(os.environ); real = m.pathlib.Path.mkdir
    m.pathlib.Path.mkdir = lambda self, **kv: None
    try:
        os.environ['SPEC'] = json.dumps(dict(timeout=900))
        with contextlib.suppress(Stop): m.main()
    finally: m.pathlib.Path.mkdir = real; os.environ.clear(); os.environ.update(old)
    expect(made == ['/w'], f'its own folder, never where it was started: {made}')


def test_a_repeat_run_cut_by_the_job_is_no_run():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('import time; time.sleep(3)\n')
    run = m.Run(d, time.time() + 7.5, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/q.py'], times=10, limit=300))
    expect(run.steps[-1].get('cut') is True and len(run.steps) < 10 and not any(x.get('cut') for x in run.steps[:-1]), f'cut run: {run.steps[-2:]}')
    n = len(run.steps); run.deadline = time.time() + 0.5; m.run_repeat(run, r, dict(files=['tests/q.py'], times=3, limit=300))
    expect(len(run.steps) == n, 'cut run: no run is started when the job is at its end')


def test_the_job_keeps_and_marks_the_right_runs():
    m = runner(); d, r = job_repo(); (r / 'tests/q.py').write_text('print(1)\n'); (r / 'tests/z.py').write_text('import time; time.sleep(9)\n')
    run = m.Run(d, time.time() + 600, dict(os.environ)); m.run_repeat(run, r, dict(files=['tests/z.py'], times=1, limit=0.5))
    m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    run.deadline = time.time() + 4; m.run_repeat(run, r, dict(files=['tests/q.py'], times=1, limit=60))
    expect([(s['rc'], 'cut' in s) for s in run.steps] == [(None, False), (0, False), (0, False)], f'a run over its own limit, or ended well near the job\'s end, is not a cut one: {run.steps}')


def shard(ci_setup=None, test='true', timeout=900):
    """the runner's shard mode on the real scripts/repo_ci.sh -> (result, the job's log)"""
    m = runner(); d, r = job_repo(); (r / 'scripts').mkdir()
    for f in ('scripts/repo_ci.sh', 'scripts/adapter.py'): (r / f).write_text((ROOT / f).read_text())
    team = (ROOT / '.agent-team.yaml').read_text(); a, b = team.index('\nci_setup:') + 1, team.index('\ntest:')
    rest = team[b:].split('\n', 2)[2]
    (r / '.agent-team.yaml').write_text(team[:a] + 'ci_setup: ' + json.dumps(ci_setup or 'true') + '\ntest: ' + json.dumps(test) + '\n' + rest)
    git(r, 'add', '-A'); git(r, 'commit', '-qm', 'y')
    real = m.Run.must; m.musts = []; m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else m.musts.append(cmd) or ''
    m.versions = lambda run: {}; m.put = lambda *a: None; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text().split('\n')))
    spec = dict(tag='job-tag-7', key='k', commit=git(r, 'rev-parse', 'HEAD'), branch='main', url=str(r), check='suite-2of2', mode='shard', run='bash scripts/repo_ci.sh', shard=1, of=1, setup=[], image='i', timeout=timeout, work=str(d / 'w'))
    old = dict(os.environ)
    try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return sent[0]


def suite_code(res):
    """what the engine makes of this one shard -> its exit code"""
    slot = dict(mode='shard', steps=['tests/check_repo.py, shard 1/1'], spec=dict(shard=1, of=1))
    result, red = cc.read_result(res, slot)
    state = cc.job_state('ended', result, 'noend', False, bool(red), 'present')
    return cc.verdict([state], bool(red))


def reds(log): return [l for l in log if l.startswith('YS-RED job-tag-7 ')]


def test_setup_that_fails_is_no_red_test():
    for label, kv in (('apt fails inside repo_ci.sh', dict(ci_setup='echo "E: Failed to fetch"; exit 100')), ('the job ends during setup', dict(ci_setup='sleep 4', timeout=181)),
                      ('the job ends during the tests', dict(test='sleep 4', timeout=181)), ('the test run is killed', dict(test='kill -9 $$'))):
        res, log = shard(**kv)
        expect(suite_code(res) == 2 and not res['ok'] and not reds(log), f'{label}: no verdict, never a red test: {res["steps"]} {reds(log)}')
    time.sleep(4.5)      # repo_ci.sh's own `timeout` puts the setup in a process group of its own, which the job's stop does not reach: let those sleeps end
    res, log = shard(test='echo "tests/test_a.py fails (exit 1)"; echo "tests run (1): test_a.py"; false')
    expect(suite_code(res) == 1 and len(reds(log)) == 1 and 'test_a.py fails' in reds(log)[0], f'a red test is red, and the log says so: {res["steps"]} {reds(log)}')
    expect(any('test_a.py fails' in line for _, _, lines in cc.log_reds(log, 'job-tag-7') for line in lines), 'the gate reads that line back from the log')


def test_which_step_gets_a_red_line():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.tag = 'TAG'; lines = []; run.say = lines.append
    setup = 'echo "repo_ci: setup"; exit 1'
    run.step('green', ['true'], r); run.step('green repo check', m.bash('echo "repo_ci: setup"'), r, repo_check=True)
    expect(not [l for l in lines if 'YS-RED' in l] and not any(s.get('none') for s in run.steps), f'a green step is neither red nor without verdict: {run.steps}')
    run.step('a test that prints it', m.bash(setup), r)
    expect('none' not in run.steps[-1] and lines[-1] == 'YS-RED TAG ' + json.dumps(['a test that prints it', 1, ['repo_ci: setup']]), f'only CI\'s repo check can end in its setup: {run.steps[-1]} {lines[-1]}')
    run.step('setup', m.bash(setup), r, repo_check=True); expect(run.steps[-1]['none'] == 'setup failed: no test ran' and 'cut' not in run.steps[-1], f'setup: {run.steps[-1]}')
    run.step('past setup', m.bash('echo "repo_ci: setup"; echo "repo_ci: FAIL x"; echo "repo_ci: python3 t"; exit 1'), r, repo_check=True)
    expect('none' not in run.steps[-1], f'the test command started: red: {run.steps[-1]}')
    run.step('refused before setup', m.bash('echo "repo_ci: FAIL .agent-team.yaml is missing"; exit 1'), r, repo_check=True); expect('none' not in run.steps[-1], f'no setup line: red: {run.steps[-1]}')
    run.step('outer limit', m.bash('echo "repo_ci: setup"; echo "repo_ci: FAIL setup ran past 900 s"; exit 1'), r, repo_check=True); expect(run.steps[-1].get('none'), f'a FAIL line is no test command: {run.steps[-1]}')
    run.step('its own limit', ['sleep', '5'], r, limit=0.3); expect('none' not in run.steps[-1] and run.steps[-1]['rc'] is None, f'a run over its own limit: {run.steps[-1]}')
    end = run.deadline; run.deadline = time.time() + 0.5; run.step('no limit of its own', ['sleep', '2'], r); run.deadline = end
    expect(run.steps[-1].get('cut') is True and run.steps[-1]['none'] == "stopped at the job's deadline", f'a step with no limit, stopped by the job\'s end: {run.steps[-1]}')
    run.step('killed', m.bash('exit 137'), r); expect(run.steps[-1]['none'].startswith('killed') and 'cut' not in run.steps[-1], f'137: {run.steps[-1]}')
    run.step('killed by the signal itself', ['sh', '-c', 'kill -9 $$'], r); expect(run.steps[-1]['rc'] == -9 and run.steps[-1].get('none', '').startswith('killed'), f'SIGKILL (out of memory) is no verdict, never a red test: {run.steps[-1]}')
    got = run.step('says', m.bash('echo hello-step'), r); bad = run.step('says no', m.bash('echo no-step; exit 3'), r)      # guard table of 9e4776ed, row 315: only a crash held it
    expect(isinstance(got, tuple) and got[0] is True and 'hello-step' in got[1] and isinstance(bad, tuple) and bad[0] is False and 'no-step' in bad[1], f'a step hands back (passed?, what it printed): {got!r} {bad!r}')


def test_a_step_runs_as_the_jobs_user_and_the_repo_check_is_marked():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.user = 'runner'; asked = []
    run.say = lambda t: None; run.sh = lambda cmd, **kv: asked.append(kv) or (0, '')
    run.step('s', ['true'], r); expect(asked[0]['user'] == 'runner' and run.steps[-1]['seconds'] < 100, f'CI runs as `runner`, not root: {asked} {run.steps}')
    got = []; run.step = lambda name, cmd, cwd, **kv: got.append(kv) or (True, ''); run.must = lambda *a, **k: ''
    m.run_shard(run, r, dict(setup=[], shard=1, of=2, run='x'), d)
    real = m.subprocess.run; m.subprocess.run = lambda *a, **k: types.SimpleNamespace(returncode=1, stdout='')
    try: m.run_suite(run, r, dict(steps=['bash scripts/repo_ci.sh', 'python3 x.py'], commit='c'), d)
    finally: m.subprocess.run = real
    expect([(k.get('failing') is m.repo_failures, k.get('repo_check', False)) for k in got[:3]] == [(True, True), (True, True), (True, False)], f'the repo check, sharded or whole, is read and judged as CI\'s repo check: {got}')


T = 'import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n'

NOT_RUN = {
    'class with a helper call, no runner': 'def load(n): return n\nCASE = load("a")\n' + T,
    'module-level helper call': 'def load(): return {}\nDATA = load()\ndef test_a(): assert 0\n',
    'helper class': 'class Fake: pass\nAPI = Fake()\ndef test_a(): assert 0\n',
    'pytest class and helper': 'def mk(): return 1\nX = mk()\nclass TestA:\n    def test_a(self): assert 0\n',
    'data only': 'import os\nX = 1\ndef test_a(): assert 0\n',
    'runner calls one of two': "def test_a(): pass\ndef test_b(): assert 0\nif __name__ == '__main__': test_a()\n",
    'imported base': 'import unittest\nfrom unittest import TestCase as TC\nclass A(TC):\n    def testX(self): assert 0\n',
    'runner under a wrong name': "def test_a(): assert 0\nif __name__ == 'main': test_a()\n",
    'under an if': 'import os\nif os:\n    def test_a(): assert 0\n',
    'async never awaited': 'async def test_a(): assert 0\ntest_a()\n',
    'same name called elsewhere': 'import types\ndef test_a(): assert 0\no = types.SimpleNamespace(test_a=lambda: 1); o.test_a()\n',
    'left early': 'import os\ndef test_a(): assert 0\nos._exit(0)\n',
    'runner skips it': 'import unittest\nclass T(unittest.TestCase):\n    @unittest.skip("x")\n    def test_a(self): assert 0\nunittest.main()\n',
    'empty': '', 'comment only': '# x\n', 'definitions only': '"""page"""\ndef helper(): pass\n',
}


RUN = {
    'plain script': 'assert 1\n', 'runner': "def test_a(): pass\nif __name__ == '__main__': test_a()\n", 'unittest.main': T + 'unittest.main()\n',
    'globals': "def test_a(): pass\nfor n, f in list(globals().items()):\n    if n.startswith('test_'): f()\n", 'in a thread': 'import threading\ndef test_a(): pass\nt = threading.Thread(target=test_a); t.start(); t.join()\n',
    'sys.exit(0) after': 'import sys\ndef test_a(): pass\ntest_a(); sys.exit(0)\n', 'decorated': 'import functools\ndef d(f): return functools.wraps(f)(lambda: f())\n@d\ndef test_a(): pass\ntest_a()\n',
    'as a script': "import os, pickle, sys\nclass C: pass\ndef test_a():\n    assert __name__ == '__main__' and sys.argv == [__file__] and sys.path[0] == os.path.dirname(__file__)\n    pickle.dumps(C())\ntest_a()\n",
}


def test_what_a_file_ran_is_counted_in_the_job():
    """a fact from the run, not a guess from the text (R7): name AND first line; a file with no test* function must run what it defines"""
    m = runner(); d = tmp('ys_gate_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.tag = 't'
    more_not = dict({'a later test of the same name hides the first': 'def test_a():\n    pass\ndef test_a():\n    pass\nif __name__ == "__main__":\n    test_a()\n' if False else 'class T:\n    def test_a(self):\n        pass\n    test_b = test_a\n    def test_a(self):\n        pass\nif __name__ == "__main__":\n    T().test_a()\n',
                     'skipped by a decorator': 'def skip(f):\n    return lambda: None\n@skip\ndef test_a():\n    pass\nif __name__ == "__main__":\n    test_a()\n',
                     'imports and constants only': 'import os\nfrom sys import path\nX = 1\nY: int = [2]\n',
                     'a check nobody calls': 'def check_a():\n    pass\ndef check_b():\n    pass\ncheck_a()\n',
                     'a main nobody calls': 'def main():\n    pass\ndef f():\n    pass\nf()\n',
                     'no function of its own entered': 'def f():\n    pass\nprint(1)\n'})
    more_run = {'a statement and no function': 'print(1)\n', 'main called': 'def main():\n    pass\nmain()\n', 'checks all called': 'def check_a():\n    pass\ncheck_a()\n',
                'a decorated test that is entered': 'def keep(f):\n    return f\n@keep\n@keep\ndef test_a():\n    pass\ntest_a()\n', 'one of its functions': 'def a():\n    pass\ndef b():\n    pass\na()\n', 'a constant call': 'X = len("a")\n'}
    more_not['a name with no value'] = 'x: int\n'; more_not['a forked child reaches the end, the test process leaves early'] = 'import os\ndef test_a():\n    pid = os.fork()\n    if pid:\n        os.waitpid(pid, 0); os._exit(0)\ntest_a()\n'
    more_not['a docstring alone'] = '"""page"""\n'
    # one indent too many: a test* at any depth that nothing calls is red (R7: every one the file defines)
    inner = 'def test_a():\n    def test_b():\n        assert 0\n'
    more_not.update({'nested in a test': inner + 'test_a()\n', 'in a class in a function': 'def test_a():\n    class T:\n        def test_b(self):\n            assert 0\ntest_a()\n',
                     'in if, try and with in a function': 'import contextlib\ndef test_a():\n    if 1:\n        try:\n            with contextlib.nullcontext():\n                def test_b():\n                    assert 0\n        finally:\n            pass\ntest_a()\n',
                     'nested async': 'def test_a():\n    async def test_b():\n        assert 0\ntest_a()\n', 'a lambda with a test name': 'def test_a():\n    test_b = lambda: 0\ntest_a()\n',
                     'a module lambda with a test name': 'def f():\n    pass\nf()\ntest_b = lambda: 0\n',
                     'the nested one of two with one name': 'def test_a():\n    pass\ndef f():\n    def test_a():\n        assert 0\ntest_a(); f()\n'})
    lam = 'class T: pass\ndef f(): pass\nf()\n'
    lam = 'class T: pass\ndef f(): pass\nf()\n'      # a lambda bound to a test name is never counted: refused, in every form it can be bound
    more_not.update({f'a lambda bound {k}': lam + v for k, v in (('plainly, and called', 'test_b = lambda: 0\ntest_b()\n'), ('with a note of its type', 'test_b: object = lambda: 0\n'), ('to an attribute', 'T.test_b = lambda self: 0\n'),
                     ('by :=', 'print((test_b := lambda: 0))\n'), ('as the second of two targets', 'a = test_b = lambda: 0\n'), ('as the second of two on a line', 'test_a = lambda: 1; test_b = lambda: 0\ntest_a()\n'),
                     ('after a call on its line', 'x = (lambda: 1)(); test_b = lambda: 0\n'), ('to a name that only begins with test', 'testB = lambda: 0\n'))})
    more_run.update({'a test name with no value': 'class C:\n    test_name: str\ndef test_a(): pass\ntest_a()\n'})
    more_run.update({'lambdas under other names': 'def test_a():\n    pass\ntest_a()\na = lambda: 0\nb: object = lambda: 0\nd = {}\nd[a] = lambda: 0\nsetattr(a, "other", lambda: 0)\n'})
    more_run.update({'a nested helper called test_ that its parent calls': 'def test_a():\n    def test_b():\n        pass\n    test_b()\ntest_a()\n',
                     'nested in a method and a lambda, all entered': 'class T:\n    def test_a(self):\n        class U:\n            def test_b(self):\n                pass\n        c = lambda: 0\n        U().test_b(); c()\nT().test_a()\n',
                     'a nested async test that is run': 'import asyncio\ndef test_a():\n    async def test_b():\n        pass\n    asyncio.run(test_b())\ntest_a()\n'})
    # testX, the usual unittest name, is a test
    more_not['a testX method nobody calls'] = 'class T:\n    def testB(self):\n        assert 0\n    def helper(self):\n        pass\nT().helper()\n'
    # a plain file is judged by all its statements, not the last one; and counted by name and first line, so a def declared global is seen
    more_run.update({'a plain file ending in a constant': 'assert 1\nX = 1\n', 'a plain file ending in a docstring': 'assert 1\n"""end"""\n',
                     'a test defined global by its parent': 'def f():\n    global test_a\n    def test_a():\n        pass\nf(); test_a()\n',
                     'a class declared global': 'def f():\n    global T\n    class T:\n        def test_b(self):\n            pass\nf(); T().test_b()\n'})
    for cases, ok in ((dict(NOT_RUN, **more_not), False), (dict(RUN, **more_run), True)):
        for name, text in cases.items():
            (d / 'tests/test_x.py').write_text(text); run.steps.clear()
            with contextlib.redirect_stdout(io.StringIO()): m.run_repeat(run, d, dict(files=['tests/test_x.py'], times=1, limit=60))
            expect([s['ok'] for s in run.steps] == [ok], f'{name}: ok={ok}: {[(s["ok"], s["failing"][-2:]) for s in run.steps]}')


def test_the_tests_parent_is_not_the_jobs_own_process():
    m = runner(); d = tmp('ys_gate_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ))
    (d / 'tests/test_x.py').write_text(f'import os\nassert os.getppid() != {os.getpid()}, "my parent is the job program"\n')
    m.run_tests(run, d, dict(files=['tests/test_x.py'])); expect(run.steps[-1]['ok'], f'{run.steps[-1]["failing"]}')


def job_of(mode='tests', files=('tests/test_mod.py',), body=None, upload=None, mark_fails=0, timeout=900, more=None, later=None, versions=None, patch=None, **extra):
    """the real main() -> (result, printed lines, what was sent to the hub with put())"""
    m = runner(); d, src = job_repo()
    if body: (src / 'tests/test_mod.py').write_text(body); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'b')
    real = m.Run.must; m.musts = []; m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else m.musts.append(cmd) or ''
    m.versions = versions or (lambda run: {}); patch and patch(m); sent = []; puts = []
    def put(spec, token, files_, message):
        puts.append([p for p, _ in files_]); expect(spec['tag'] == 'T9' and token == 'fake-secret-token' and isinstance(message, str), f'put: {token}')
        if mark_fails and files_[0][0].startswith('began/'): raise OSError('hub 503')
        for p, x in files_:
            if p.startswith('runs/') and p.endswith('.json'): sent.append(json.loads(pathlib.Path(x).read_text()))
        if upload and not files_[0][0].startswith('began/'): raise OSError('hub 503')
    m.put = put
    if mark_fails:
        def capture(spec, work, token): sent.append(json.loads((work / 'result.json').read_text()))
        m.upload = capture
    spec = dict(tag='T9', key='k', commit=git(src, 'rev-parse', 'HEAD'), branch='main', url=str(src), check='c', dir='checks/s/c', dataset='D', setup=[], image='i', timeout=timeout, work=str(d / 'w'), mode=mode, files=list(files), times=2, limit=60, **extra)
    if later: (src / 'tests/test_mod.py').write_text(later); git(src, 'add', '-A'); git(src, 'commit', '-qm', 'later')
    old = dict(os.environ); buf = io.StringIO()
    try:
        os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake-secret-token')
        with contextlib.redirect_stdout(buf):
            try: m.main()
            except OSError: pass
    finally: os.environ.clear(); os.environ.update(old)
    printed = cc.read_block(buf.getvalue().split('\n'), 'T9')[0]      # a log mode hands its result back there, not through put()
    if printed: sent.append(printed)
    return (sent[-1] if sent else None), buf.getvalue().strip().split('\n'), puts, m


def test_the_start_marker_comes_before_the_first_test():
    res, lines, puts, _ = job_of(files=['tests/test_mod.py', 'tests/test_mod.py'])
    expect(puts == [['began/T9']], f'the marker once, and no commit for the result: {puts}')
    expect(res['ok'] and (res['reds'], res['open']) == (0, 0) and lines[-1] == 'YS-END T9 reds=0 open=0', f'{res} {lines[-3:]}')
    res, lines, puts, _ = job_of(mark_fails=1)
    expect(res['ok'] is False and res['steps'] == [] and (res['reds'], res['open']) == (0, 0) and 'OSError' in res['error'] and not any(l.startswith('$ sh -c') for l in lines), f'no success answer: no test runs: {res}')


def test_the_end_line_says_reds_and_open_also_when_the_upload_fails():
    res, lines, puts, _ = job_of(body='raise SystemExit(1)\n')
    expect((res['reds'], res['open']) == (1, 0) and lines[-1] == 'YS-END T9 reds=1 open=0', f'{res} {lines[-3:]}')
    res, lines, puts, _ = job_of(body='raise SystemExit(1)\n', upload=True)
    expect(lines[-1] == 'YS-END T9 reds=1 open=0' and lines.count(lines[-1]) == 1, f'{lines[-4:]}')
    res, lines, _, _ = job_of(body='import time; time.sleep(9)\n', timeout=183)
    expect((res['reds'], res['open']) == (0, 1) and res['steps'][0]['cut'] and lines[-1] == 'YS-END T9 reds=0 open=1', f'cut at the deadline is open: {res} {lines[-3:]}')
    res, lines, _, _ = job_of(body='import os, signal; os.kill(os.getpid(), signal.SIGKILL)\n')
    expect((res['reds'], res['open']) == (0, 1) and res['steps'][0]['none'].startswith('killed'), f'killed is open: {res}')


def test_a_step_lost_in_an_exception_stays_open():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ))
    run.sh = lambda *a, **k: 1 / 0
    with contextlib.suppress(ZeroDivisionError): run.step('x', ['true'], r)
    expect(run.open == 1 and not run.steps, f'{run.open}')
    run = m.Run(d, time.time() + 600, dict(os.environ)); run.say = lambda t: None
    run.step('setup', m.bash('echo "repo_ci: setup"; exit 1'), r, repo_check=True); expect(run.open == 0, 'a setup that failed before any test is not open')


def test_the_expected_steps_are_the_ones_the_job_reports():
    """the gate's list of steps against the real run_suite and run_shard"""
    m = runner(); d, r = job_repo(); names = []
    run = m.Run(d, time.time() + 600, dict(os.environ)); run.step = lambda name, cmd, cwd, **kv: names.append(name) or (True, ''); run.must = lambda *a, **k: ''
    cmds = ['sudo apt-get install -y jq && pip install -r x', 'bash tests/test_hooks.sh', 'python3 a.py\nsecond line', 'bash scripts/repo_ci.sh', 'pip3 install y', 'python3 ' + 'z' * 200]
    m.run_suite(run, r, dict(steps=cmds, commit='c'), d)
    expect(names == cc.suite_steps(cmds), f'{names} {cc.suite_steps(cmds)}')
    names.clear(); m.run_shard(run, r, dict(setup=[], shard=2, of=7, run='x'), d)
    expect(names == ['tests/check_repo.py, shard 2/7'], f'{names}')
    with fx.patched(cc, shard_jobs=lambda s, n: [dict(check='suite-3of8', mode='shard', part=dict(shard=2, of=7), key_part={})]):
        expect(cc.shard_slots('c', 'src', 0)[0]['steps'] == names and cc.shard_slots('c', 'src', 0)[0]['timeout'] == 2700, 'the shard slot expects that step')


def test_only_9_and_137_are_killed():
    m = runner(); d, r = job_repo(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.say = lambda t: None
    for how, rc, killed in (('kill -11 $$', -11, False), ('kill -15 $$', -15, False), ('kill -9 $$', -9, True), ('exit 137', 137, True)):
        run.steps.clear(); run.step('x', m.bash(how), r); s = run.steps[0]
        expect((s['rc'], 'none' in s) == (rc, killed), f'{how}: {s}')


def test_any_error_after_the_tests_still_sends_a_result():
    def boom(run): raise ValueError('planted')
    res, lines, _, _ = job_of(versions=boom)
    expect(res and 'ValueError: planted' in res['error'] and res['ok'] is False and lines[-1] == 'YS-END T9 reds=0 open=0', f'{res} {lines[-3:]}')


def test_put_tries_until_the_hub_has_it_and_gives_up():
    m = runner(); naps = []; calls = []
    class Api:
        def __init__(self, token=None): pass
        def create_commit(self, *a, **k):
            calls.append(1)
            if len(calls) <= fails: raise OSError('busy')
    fake = types.SimpleNamespace(HfApi=Api, CommitOperationAdd=lambda **k: None)
    had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    def nap(s):      # as time.sleep: a negative number raises, and the retry would be lost
        if s < 0: raise ValueError('sleep length must be non-negative')
        naps.append(s)
    m.time = types.SimpleNamespace(sleep=nap, time=time.time); m.random = types.SimpleNamespace(random=lambda: 0.999)
    try:
        for fails, ok in ((7, True), (8, False)):
            calls.clear(); naps.clear()
            try: m.put(dict(dataset='D'), 't', [('p', b'x')], 'msg'); got = True
            except OSError: got = False
            expect(got == ok and len(calls) == 8 and len(naps) == 7, f'{fails} failures: {got} {len(calls)} {len(naps)}')
    finally:
        del sys.modules['huggingface_hub']
        if had: sys.modules['huggingface_hub'] = had


def test_a_stale_proof_file_proves_nothing_and_a_green_step_has_no_failing_lines():
    m = runner(); d = tmp('ys_gate_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ))
    (d / 'tests/test_ok.py').write_text('print(1)\n'); (d / 'tests/test_leaves.py').write_text('import os\nos._exit(0)\n')
    m.run_tests(run, d, dict(files=['tests/test_ok.py'])); expect(run.steps[-1]['ok'] and run.steps[-1]['failing'] == [] and run.open == 0 and 0 <= run.steps[-1]['seconds'] < 60, f'{run.steps[-1]} {run.open}')
    m.run_tests(run, d, dict(files=['tests/test_leaves.py'])); expect(not run.steps[-1]['ok'] and run.open == 0, f'a run that left early, after a green one: {run.steps[-1]}')


def test_the_job_checks_out_the_commit_and_says_what_it_did():
    res, lines, puts, m = job_of(later='raise SystemExit(1)\n')
    expect(res['ok'] and res['versions'] == {} and 'RESULT PRINTED PASS' in lines, f'the asked commit, not the branch tip: {res} {lines}')
    hub = [c for c in m.musts if isinstance(c, list) and c[1:4] == ['-m', 'pip', 'install']]
    expect(len(hub) == 1 and hub[0][-1] == 'huggingface_hub' and hub[0][hub[0].index('--target') + 1] in sys.path, f'the upload has its library: {hub}')
    def boom(run): raise OSError('no versions')
    res, lines, _, _ = job_of(versions=boom)
    expect(res['ok'] is False and res['steps'] and res['error'] == 'OSError: no versions' and 'RESULT PRINTED FAIL' in lines, f'an error after green steps is no pass: {res} {lines}')
    as_who = []
    job_of(patch=lambda m: setattr(m, 'as_runner', lambda run, spec, work: as_who.append(spec['commit']))); expect(len(as_who) == 1, f'the checks are set up to run as CI runs them: {as_who}')
    def pack(run): (run.work / 'pack/sub').mkdir(parents=True); (run.work / 'pack/sub/a.md').write_text('a'); return {}
    res = job_of(versions=pack)[0]; expect(res['pack'] == ['pack/sub/a.md'], f"the result names this run's files, and no folder: {res['pack']}")
    res = job_of(files=())[0]; expect(res['ok'] is False and not res['steps'] and not res['error'], f'no step is no pass: {res}')
    res, _, _, m = job_of(mode='pictures', video='content/x')
    reqs = [c for c in m.musts if isinstance(c, list) and '-q' in c and 'playwright==1.66.1' in c]
    expect(len(reqs) == 1 and '-r' not in reqs[0], f'no requirements file that is not there: {reqs} {m.musts}')


def test_a_red_picture_map_is_printed_and_a_missing_one_is_not():
    for none, printed in ((None, True), ('killed', False)):
        m = runner(); d = tmp('ys_gate_'); work = d / 'w'; (work / 'pack').mkdir(parents=True); said = []
        m.clip_setup = lambda *a: None
        class Run:
            steps, env, tag, deadline = [], {}, 't9', 2e9
            def must(self, *a, **k): return ''
            def say(self, text): said.append(text)
            def step(self, name, *a, **k):
                self.steps.append(dict(name=name, rc=0, ok=True, failing=[], **({'none': none} if none else {})))
                if name == 'pictures_pack': o = pathlib.Path(a[0][3]); o.mkdir(parents=True); (o / 'map.md').write_text('PACE FAIL too slow\n')
        run = Run(); run.steps = []; m.run_pictures(run, d, dict(video='v'), 'tok', work, [])
        expect(run.steps[0]['ok'] is False and any(l.startswith('YS-RED t9 ') and 'PACE FAIL' in l for l in said) is printed, f'{none}: {said}')


def test_a_step_keeps_the_lines_its_own_reader_chose_and_the_count_reads_names_exactly():
    m = runner(); d = tmp('ys_gate_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.tag = 't'
    run.step('s', ['false'], d, failing=lambda out: ['the chosen line'])
    expect(run.steps[-1]['failing'] == ['the chosen line'], f'{run.steps[-1]}')
    (d / 'tests/other.py').write_text('def test_a(): pass\n')
    cases = {'another file has the same name at the same line': ('def test_a(): pass\nimport other; other.test_a()\n', False),
             'a runTest nobody calls': ('import unittest\nclass T(unittest.TestCase):\n    def runTest(self): pass\nprint(1)\n', False),
             'only checks, main not called': ('def check_a(): pass\ndef main(): pass\ncheck_a()\n', False),
             'a decorator runs the test': ('def run(f): f(); return f\n@run\ndef test_a(): pass\n', True),
             'a method test and an unused helper': ('def helper(): pass\nclass T:\n    def test_a(self): pass\nT().test_a()\n', True),
             'runTest and an unused helper': ('import unittest\ndef helper(): pass\nclass T(unittest.TestCase):\n    def runTest(self): pass\nunittest.main()\n', True)}
    for name, (text, ok) in cases.items():
        (d / 'tests/test_x.py').write_text(text); run.steps.clear()
        with contextlib.redirect_stdout(io.StringIO()): m.run_repeat(run, d, dict(files=['tests/test_x.py'], times=1, limit=60))
        expect([s['ok'] for s in run.steps] == [ok], f'{name}: ok={ok}: {run.steps[0]["failing"][-3:]}')


if __name__ == '__main__': fx.main(globals(), "the repeat job of the gate (ten runs, cut runs, the mode)")
