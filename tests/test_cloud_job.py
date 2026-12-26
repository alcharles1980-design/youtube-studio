"""pipeline/cloudjobs/run_check.py's repeat job (the cloud gate's part d), on scratch repos. NOTHING IS LAUNCHED AND NOTHING IS SPENT.
Run: python3 tests/test_cloud_job.py"""
import contextlib, importlib.util, io, json, os, pathlib, sys, tempfile, time, types
import cloud_gate_fixture as fx      # first: it puts pipeline/ on the path
from cloud_gate_fixture import ROOT, expect, git, tmp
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
    """the real upload(), the hub stood in for: result and log go to the check's folder AND to runs/<tag>.*, which no later job of the same check writes over"""
    m = runner(); work = pathlib.Path(tempfile.mkdtemp(prefix='ys_job_up_')); sent = []
    (work / 'result.json').write_text('{"tag": "t9"}'); (work / 'log.txt').write_text('the log'); (work / 'pack').mkdir(); (work / 'pack/a.md').write_text('p')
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
    expect(sent and sent[0][2] == {'checks/s/c/result.json': '{"tag": "t9"}', 'checks/s/c/log.txt': 'the log', 'checks/s/c/pack/a.md': 'p', 'checks/s/c/runs/t9.json': '{"tag": "t9"}', 'checks/s/c/runs/t9.log.txt': 'the log'},
           f'the result and the log are sent twice, once under the run\'s own name: {sent and sorted(sent[0][2])}')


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
    real = m.Run.must; m.Run.must = lambda self, cmd, **kv: real(self, cmd, **kv) if cmd[0] == 'git' else ''
    m.versions = lambda run: {}; sent = []; m.upload = lambda spec, work, token: sent.append((json.loads((work / 'result.json').read_text()), (work / 'log.txt').read_text().split('\n')))
    spec = dict(tag='job-tag-7', key='k', commit=git(r, 'rev-parse', 'HEAD'), branch='main', url=str(r), check='suite-2of2', mode='shard', run='bash scripts/repo_ci.sh', shard=1, of=1, setup=[], image='i', timeout=timeout, work=str(d / 'w'))
    old = dict(os.environ)
    try: os.environ.update(SPEC=json.dumps(spec), HF_TOKEN='fake'); m.main()
    finally: os.environ.clear(); os.environ.update(old)
    return sent[0]


def suite_code(res):
    """what cloud_checks' suite makes of this one shard -> its exit code"""
    with fx.patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=lambda *a: [({'tag': res['tag'], 'stage': 'COMPLETED', 'job_id': 'j'}, 'suite-2of2')], wait=lambda a, rec, s: rec,
                    collect=lambda *a: (res, tmp('ys_gatejob_')), files_at=lambda s: [], ROOT=tmp('ys_gatejob_')), fx.patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
        return cc.suite_in_shards(None, types.SimpleNamespace(commit='HEAD', wait=0, again=False))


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


if __name__ == '__main__': fx.main(globals(), "the repeat job of the gate (ten runs, cut runs, the mode)")
