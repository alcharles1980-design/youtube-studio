"""The pre-review gate (scripts/prereview.py + pipeline/cloudjobs/run_prereview.py, docs/PREREVIEW.md). FAKE HUB AND FAKE GH ONLY: the gate runs as its real command in a
scratch repo with its own origin; the stand-in hub runs the job's mutation engine on this machine, on a two-line module. Nothing is launched and nothing is spent.
Run: python3 tests/test_prereview.py"""
import atexit, json, os, pathlib, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/cloudjobs'))
import yaml
import run_prereview as E
FAILS = []
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import types
import prereview as P
import cloud_checks as cc
CFG = yaml.safe_load((ROOT / 'ops/prereview.yaml').read_text())

FAKE = r'''
import json, os, pathlib, subprocess, tempfile, time, types
D = pathlib.Path(os.environ['FAKE_HUB'])
def _word(n, d=''): return (D / n).read_text().strip() if (D / n).exists() else d
def _jobs(): return json.loads(_word('jobs.json', '[]'))
class EntryNotFoundError(Exception): pass
def get_token(): return 'fake-secret-token'
def _job(j): return types.SimpleNamespace(id=j['id'], labels=j['labels'], status=types.SimpleNamespace(stage=_word('stage', 'COMPLETED')), durations=types.SimpleNamespace(running_secs=60), started_at=None, finished_at=None)
def _work(spec, source):
    """what the job does, without the machine setup"""
    E = {'__name__': 'fakejob'}; exec(source, E)
    t = pathlib.Path(tempfile.mkdtemp(dir=D)); repo = t / 'repo'
    subprocess.run(['git', 'clone', '-q', spec['url'], str(repo)], check=True, timeout=60)
    subprocess.run(['git', 'checkout', '-q', '-B', spec['branch'], spec['commit']], cwd=repo, check=True, timeout=60)
    todo, untested = E['collect_mutants'](repo, spec['base'], spec['commit'], spec['cfg'], spec['tests_map'])
    i, n = spec['part']
    out = E['mutation'](repo, spec['commit'], todo[i::n], t, dict(os.environ), spec['cfg'], time.time() + 60, say=lambda s: None)
    out.update(total=len(todo), untested=untested, listed=[], blocking=E['check_findings'](spec['cfg']['checks'][0], 1, _word('records'), {}, None) if _word('records') else [])
    return out
class HfApi:
    def __init__(self, **k): pass
    def create_repo(self, *a, **k): pass
    def run_job(self, **k):
        jobs = _jobs(); spec = json.loads(k['env']['SPEC']); j = dict(id='%024x' % (len(jobs) + 1), labels=k['labels'], env=k['env']); jobs.append(j); (D / 'jobs.json').write_text(json.dumps(jobs))
        res = dict(tag=spec['tag'], commit=spec['commit'], check=spec['check'], ok=True, error=None, seconds=60.0, pack=[])
        if _word('result') == 'error': res.update(ok=False, error='RuntimeError: apt failed')
        else: res['prereview'] = _work(spec, k['command'][3])
        P = {'__name__': 'fakejob'}; exec(k['command'][3], P)
        (D / (j['id'] + '.log')).write_text('boom' if _word('result') == 'none' else '\\n'.join(['setup output'] + P['pack_result'](res, 200)))
        if os.environ.get('FAKE_CRASH'): os._exit(9)
        return _job(j)
    def list_jobs(self, labels=None, **k): return [_job(j) for j in _jobs() if all(j['labels'].get(a) == b for a, b in (labels or {}).items())]
    def inspect_job(self, *, job_id): return _job(next(j for j in _jobs() if j['id'] == job_id))
    def fetch_job_logs(self, *, job_id): return (D / (job_id + '.log')).read_text().split('\\n')
    def list_jobs_hardware(self): return []
    def list_repo_tree(self, repo, path_in_repo=None, repo_type=None):
        if _word('hub') == 'down': raise OSError('network down')
        if not (D / path_in_repo).is_dir(): raise EntryNotFoundError(path_in_repo)
        return [types.SimpleNamespace(path=f'{path_in_repo}/{p.name}') for p in (D / path_in_repo).iterdir()]
def hf_hub_download(repo, path, repo_type=None, local_dir=None, **k):
    if _word('result') == 'none' or not (D / path).is_file(): raise EntryNotFoundError(path)
    out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text((D / path).read_text()); return str(out)
def snapshot_download(*a, **k): pass
'''

GH = '''#!/usr/bin/env python3
import json, os, pathlib, sys
w = pathlib.Path(os.environ['FAKE_HUB'], 'gh'); w = w.read_text().strip() if w.exists() else 'success'
if w == 'error': sys.exit('HTTP 502')
run = dict(id=7, event='pull_request', path='.github/workflows/validate.yml', run_number=1, status='completed' if w != 'running' else 'in_progress', conclusion=None if w == 'running' else w)
runs = [] if w == 'none' else [run]
print(json.dumps(dict(total_count=len(runs), workflow_runs=runs)))
'''

CODE = 'def big(n):\n    if n < 0:\n        raise ValueError(n)\n    if n > 10:\n        return "big"\n    return "small"\n'
WEAK = 'import sys\nsys.path.insert(0, "pipeline")\nimport shape\nif __name__ == "__main__":\n    assert shape.big(50) == "big"\n'
STRONG = WEAK + '    assert shape.big(10) == "small"\n    try: shape.big(-1); raise SystemExit(1)\n    except ValueError: pass\n'


def expect(c, m):
    if not c: FAILS.append(m)


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True, timeout=60).stdout.strip()


class Box:
    def __init__(self, gate_on_main=True):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix='ys_prerev_')); atexit.register(shutil.rmtree, self.d, True); r = self.r = self.d / 'repo'
        skip = shutil.ignore_patterns('*.wav', '*.mp4', '__pycache__', 'test_*', *([] if gate_on_main else ['prereview*', 'run_prereview.py']))
        for rel in ('scripts', 'pipeline', 'ops'): shutil.copytree(ROOT / rel, r / rel, ignore=skip)
        (r / '.github/workflows').mkdir(parents=True)
        for n in ('.github/workflows/validate.yml', '.agent-team.yaml'): shutil.copy(ROOT / n, r / n)
        for n in ('sessions', 'memory', 'tests'): (r / n).mkdir(exist_ok=True)
        cfg = dict(CFG, mutation=dict(CFG['mutation'], workers=2))
        if gate_on_main: (r / 'ops/prereview.yaml').write_text(yaml.safe_dump(cfg))
        (r / 'ops/engine.json').write_text(json.dumps(dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')))
        (r / '.gitignore').write_text('WORK/\n__pycache__/\n')
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.d / 'origin.git')], check=True, timeout=60)
        git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        self.hub = self.d / 'hub'; self.hub.mkdir(); fake = self.d / 'fake/huggingface_hub'; fake.mkdir(parents=True); (fake / '__init__.py').write_text(FAKE)
        (self.d / 'bin').mkdir(); (self.d / 'bin/gh').write_text(GH); (self.d / 'bin/gh').chmod(0o755)

    def commit(self, files, start='main', name='feat/x'):
        git(self.r, 'checkout', '-q', '-f', '-B', name, start)
        for p, t in files.items(): (self.r / p).parent.mkdir(parents=True, exist_ok=True); (self.r / p).write_text(t)
        git(self.r, 'add', '-A', *files); git(self.r, 'commit', '-qm', 'c'); git(self.r, 'push', '-q', '-f', 'origin', name)
        return git(self.r, 'rev-parse', 'HEAD')

    def run(self, sha, *a, tool=None, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(('YS_', 'FAKE_', 'HF_', 'GIT_'))}
        e.update(PYTHONPATH=str(self.d / 'fake'), FAKE_HUB=str(self.hub), YS_COST_BRANCH='ops/x', HOME=str(self.d / 'home'), PATH=f"{self.d / 'bin'}:{e['PATH']}", PYTHONDONTWRITEBYTECODE='1', **env)
        p = subprocess.run([sys.executable, str(tool or self.r / 'scripts/prereview.py'), '--commit', sha, '--wait', '0', *a], capture_output=True, text=True, timeout=90, cwd=self.r, env=e)
        self.out = p.stdout + p.stderr
        return p.returncode, self.out

    def set(self, name, word): (self.hub / name).write_text(word)
    def jobs(self): f = self.hub / 'jobs.json'; return len(json.loads(f.read_text())) if f.exists() else 0
    def report(self, sha):
        f = self.r / f'.git/ys_prereview/{sha}.json'; assert f.exists(), 'no report; the gate said:\n' + self.out[-3000:]; return json.loads(f.read_text())


# ---------- the engine alone ----------
def test_mutants_one_a_line_guards_first():
    src = 'import subprocess\ndef f(a, b):\n    if a and b:\n        raise ValueError(a)\n    print(a > b)\n    r = subprocess.run(a, timeout=5)\n    log(a,\n        b == 1)\n    return r\n'
    got = {m['line']: m['what'] for m in E.mutants('pipeline/x.py', src, set(range(1, 10)), CFG['arid'] + [r'^\s*log\('])}
    expect(got == {3: 'and <-> or', 4: 'raise -> pass', 6: 'the timeout= removed', 9: 'returns None'}, f'one a line, printing and logging left alone: {got}')
    expect([m['what'] for m in E.mutants('x.py', 'ok = (a and\n      b > 1)\n', {2}, [])] == ['comparison flipped'], 'a changed continuation line is mutated too')
    for m in E.mutants('pipeline/x.py', src, {3}, []): expect('if (a or b):' in m['new'] and m['new'].count('\n') == src.count('\n'), f'the change is in place: {m["new"]!r}')
    moved = E.mutants('pipeline/x.py', '# a new line above\n' + src, {5}, [])
    expect([m['id'] for m in moved] == [m['id'] for m in E.mutants('pipeline/x.py', src, {4}, [])], 'an accepted id survives lines moving')


def test_the_result_travels_in_the_log():
    res = dict(tag='t', prereview=dict(survivors=[dict(code=str(i) * 50) for i in range(40)]))
    lines = E.pack_result(res, 100); expect(len(lines) > 3 and E.unpack_result(['noise'] + lines) == res, f'{len(lines)} lines')
    expect(E.unpack_result(lines[:-1]) is None and E.unpack_result(lines[1:]) is None and E.unpack_result(['boom']) is None, 'a cut log is no result')


def test_a_daemon_does_not_outlive_its_run():
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, True)
    code = 'import subprocess, sys; p = subprocess.Popen(["sleep", "30"], start_new_session=True); open("pid", "w").write(str(p.pid))'
    verdict, _ = E.run_one([sys.executable, '-c', code], d, dict(os.environ), 20)
    state = lambda: pathlib.Path(f'/proc/{(d / "pid").read_text()}/status')
    for _ in range(50):
        if not state().exists() or 'State:\tZ' in state().read_text(): break
        time.sleep(0.1)
    expect(verdict == 'pass' and (not state().exists() or 'State:\tZ' in state().read_text()), 'a child in its own session is killed with its run')


def test_tests_are_found_by_name():
    tests = {'tests/test_a.py': 'import os, shape\n', 'tests/test_b.py': "run('pipeline/shape.py')\n", 'tests/test_c.py': 'import shapely\n# reshape.py\n', 'tests/test_d.py': ''}
    expect(E.tests_for('pipeline/shape.py', tests, ['tests/test_d.py', 'tests/test_gone.py']) == ['tests/test_a.py', 'tests/test_b.py', 'tests/test_d.py'], str(E.tests_for('pipeline/shape.py', tests)))


def test_lint_on_changed_lines_only():
    src = ('import subprocess, urllib.request\ndef f():\n    try: g()\n    except Exception: pass\n    urllib.request.urlopen("u")\n    subprocess.run(["gh", "api"])\n'
           '    r = subprocess.run(["git", "status"], capture_output=True)\n    out = r.stdout\n    p = subprocess.run(["git", "log"])\n    if p.returncode: raise SystemExit\n'
           '    try: g()\n    except Exception as e: print(e)\n    except OSError: pass\n')
    got = sorted((h['check'], h['line']) for h in E.lint_python('a.py', src, set(range(1, 20)), CFG))
    expect(got == [('exit-code-ignored', 6), ('exit-code-ignored', 7), ('no-time-limit', 5), ('no-time-limit', 6), ('swallowed-error', 4)], f'{got}')
    expect(E.lint_python('a.py', src, {2}, CFG) == [], 'an unchanged line is never reported')
    expect(E.lint_python('a.py', 'run.must(["git", "clone", "u"])\n', {1}, CFG) == [], 'a repo helper is not judged as a bare network call')
    sh = 'set -euo pipefail\nfalse || true\nx; rc=$?\ncd /tmp\nset +e\ny; rc=$?\n# a || true\n'
    got = [(h['check'], h['line']) for h in E.lint_shell('a.sh', sh, set(range(1, 8)), CFG)]
    expect(got == [('ignored-failure', 2), ('set-e-skips', 3)], f'{got}')
    tag = ''.join(('P', 'L', '208'))      # built here: a written rule id would file this test under that rule
    tags = E.lint_tags('tests/test_a.py', f'x = "{tag}"\n# holds\n# finding two of review one\n# {tag}\n', {1, 2, 3, 4}, CFG)
    expect([h['line'] for h in tags] == [4], f'{tags}')


def test_listed_checks():
    changed = {'a.sh': {2}}; text = lambda p, n: 'cd x'
    c = dict(name='tool', ok_exit=[0, 1])
    out = 'a.sh:2:1: warning: planted\n./a.sh:9:1: warning: old line\nb.sh:2:1: other file\n'
    got = E.check_findings(c, 1, out, changed, text); expect([(f['file'], f['line']) for f in got] == [('a.sh', 2)], f'{got}')
    expect(E.check_findings(c, 1, './a.sh:9:1: old\n', changed, text) == [], 'old noise only: clean')
    expect(len(E.check_findings(c, 1, 'it broke\n', changed, text)) == 1, 'a failure that names no line is a finding')
    for rc in (2, 127, None):
        try: E.check_findings(c, rc, '', changed, text); expect(False, f'exit {rc} is not a pass')
        except RuntimeError: pass
    expect(E.check_files(dict(files=['*.sh']), {'x.py': {1}}) == [] and E.check_files({}, {'x.py': {1}}) is None, 'which files')
    for c in CFG['checks']: expect({'name', 'run', 'blocking'} <= set(c), f'a check entry is incomplete: {c}')


def test_preflight_and_report_format():
    B = Box(); sha = B.commit({'docs/x.md': 'one\n'}); (B.r / 'docs/x.md').write_text('two\n'); (B.r / 'sessions/costs.csv').write_text('')
    rc, out = B.run(sha); expect(rc == 1 and 'uncommitted files:  M docs/x.md' in out and 'costs.csv' not in out, f'a dirty tree: rc {rc}: {out[-900:]}')
    git(B.r, 'checkout', '-q', '-f', 'main'); B.commit({'docs/y.md': 'new\n'}, start=sha)
    rc, out = B.run(sha); expect(rc == 1 and 'not the tip of any pushed branch' in out, f'an old commit: rc {rc}: {out[-900:]}')
    for text, want in (('Area: x\nrows\nVerdict: PASS\n', 0), ('rows\nVerdict: PASS\n', 1), ('Area: x\nVERDICT: FAIL\n', 1), ('Area: x\nVerdict: PASS\nVerdict: FAIL\n', 1), ('Area: x\n', 1)):
        f = B.d / 'r.md'; f.write_text(text); rc, out = B.run(sha, '--report', str(f)); expect(rc == want, f'report {text!r}: rc {rc}: {out[-500:]}')
    rc, out = B.run(sha, '--report', str(B.d / 'none.md')); expect(rc == 2, f'a missing report: rc {rc}')


# ---------- a call that never answers, and a refusal that must not be swallowed ----------
class Hung:
    """stands in for subprocess.run: the commands named here never answer, so a call with no time limit would wait for ever"""
    def __init__(self, *names, other=None): self.names, self.other, self.real = names, other, subprocess.run

    def __enter__(self):
        def run(cmd, *a, **k):
            if not set(self.names) & set(cmd): return self.other(cmd) if self.other else self.real(cmd, *a, **k)
            if not k.get('timeout'): raise AssertionError(f'{cmd[:3]} has no time limit: it would hang for ever')
            raise subprocess.TimeoutExpired(cmd, k['timeout'])
        subprocess.run = run

    def __exit__(self, *a): subprocess.run = self.real


def raised(kind, fn, *words):
    try: got = fn()
    except kind as e: return all(w in str(e) for w in words) or f'the wrong words: {e}'
    except BaseException as e: return f'{type(e).__name__}: {e}'
    return f'returned {got!r}'


def test_a_hung_call_ends_at_its_limit():
    ok = lambda cmd: subprocess.CompletedProcess(cmd, 0, '0' * 40 + '\trefs/heads/x\n', '')
    with Hung('ls-remote'): got = raised(cc.NoVerdict, lambda: P.net('ls-remote'), 'no answer'); expect(got is True, f'a hung origin: {got}')
    for name in ('rev-parse', 'status'):
        with Hung(name, other=ok): got = raised(cc.NoVerdict, lambda: P.preflight(str(ROOT), '0' * 40), 'no answer'); expect(got is True, f'a hung git {name} in the work copy: {got}')
    with Hung('gh'): got = P.github_state('0' * 40, 'https://github.com/a/b.git'); expect(got[0] == 'unknown', f'a hung gh: {got}')
    with Hung('git'): got = raised(subprocess.TimeoutExpired, lambda: E.git(ROOT, 'status')); expect(got is True, f'a hung git in the job: {got}')
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, True); t0 = time.time()
    verdict, _ = E.run_one(['sleep', '20'], d, dict(os.environ), 0.5); expect(verdict == 'timeout' and time.time() - t0 < 10, f'a hung test file: {verdict} after {time.time() - t0:.0f} s')


def test_a_hung_or_broken_hub_is_never_an_answer():
    stuck = lambda *a, **k: time.sleep(20)
    was, P.HUB_LIMIT = P.HUB_LIMIT, 0.3
    had = sys.modules.get('huggingface_hub')

    def broken(*a, **k): raise OSError('network down')
    try:
        sys.modules['huggingface_hub'] = types.SimpleNamespace(hf_hub_download=broken)
        listing = types.SimpleNamespace(list_repo_tree=lambda *a, **k: [types.SimpleNamespace(path='checks/x/suite')])
        got = P.hub_state(listing, '0' * 40); expect(got[0] == 'unknown', f'a download that fails is not "no suite": {got}')
        got = P.hub_state(types.SimpleNamespace(list_repo_tree=broken), '0' * 40); expect(got[0] == 'unknown', f'a listing that fails is not "no suite": {got}')
        got = P.hub_state(types.SimpleNamespace(list_repo_tree=stuck), '0' * 40); expect(got[0] == 'unknown' and 'no answer' in got[1], f'a hung listing: {got}')
        sys.modules['huggingface_hub'] = types.SimpleNamespace(hf_hub_download=stuck)
        got = P.hub_state(listing, '0' * 40); expect(got[0] == 'unknown' and 'no answer' in got[1], f'a hung download: {got}')
    finally:
        P.HUB_LIMIT = was
        if had: sys.modules['huggingface_hub'] = had
        else: del sys.modules['huggingface_hub']


def test_refusals_are_not_swallowed():
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, True)
    real = P.net; P.net = lambda *a, **k: subprocess.CompletedProcess(a, 0, '0' * 40 + '\trefs/heads/x\n', '')
    try: got = raised(cc.NoVerdict, lambda: P.preflight(str(d), '0' * 40), 'not a work copy'); expect(got is True, f'a folder git cannot read: {got}')
    finally: P.net = real
    got = raised(cc.NoVerdict, lambda: P.overrides('0' * 40, 'HEAD'), 'git diff failed'); expect(got is True, f'a diff that fails is not "nothing accepted": {got}')
    repo = d / 'repo'; repo.mkdir(); git(repo, 'init', '-q'); (repo / 'a.py').write_text('x = 1\n'); (repo / 't.py').write_text(''); git(repo, 'add', '-A'); git(repo, 'commit', '-qm', 'x')
    mutant = dict(id='m', file='a.py', new='x = 2\n')
    got = raised(RuntimeError, lambda: E.mutation(repo, 'f' * 40, [(mutant, ['t.py'])], d / 'work', dict(os.environ), dict(workers=1, test_limit_s=20, slow_s=20), time.time() + 30, say=lambda s: None), 'in a mutant copy failed')
    expect(got is True, f'a mutant copy git cannot prepare: {got}')


# ---------- the gate ----------
def test_a_weak_test_is_not_ready_and_the_fix_is_ready():
    B = Box(); weak = B.commit({'pipeline/shape.py': CODE, 'tests/test_shape.py': WEAK})
    rc, out = B.run(weak); got = sorted((f['check'], f['line']) for f in B.report(weak)['findings'])
    expect(rc == 1 and '\nnot ready: ' in out and got == [('mutation', 3)] and 'passed review' not in out, f'the untried raise survives and blocks: rc {rc} {got}: {out[-1500:]}')
    expect(('returns None', 6) in [(f['what'], f['line']) for f in B.report(weak)['listed']], f'the untried "small" return is listed, not blocking: {B.report(weak)["listed"]}')
    strong = B.commit({'pipeline/shape.py': CODE, 'tests/test_shape.py': STRONG})
    rc, out = B.run(strong); expect(rc == 0 and out.rstrip().endswith('ready for review'), f'rc {rc}: {out[-1500:]}')
    n = B.jobs()
    for word, want in (('failure', 1), ('none', 1), ('cancelled', 1), ('running', 3), ('error', 2), ('success', 0)):
        B.set('gh', word); rc, out = B.run(strong); expect(rc == want, f'GitHub {word}: rc {rc}, not {want}: {out[-900:]}')
    expect(B.jobs() == n, 'asking again never launches again')
    B.set('hub', 'down'); rc, out = B.run(strong); expect(rc == 2 and 'ready for review' not in out, f'hub unreachable is never ready: rc {rc}: {out[-900:]}')
    (B.hub / 'hub').unlink(); local = B.r / f'WORK/cloud_checks/checks/{strong}/suite'; local.mkdir(parents=True); (local / 'result.json').write_text('{half')
    B.set('gh', 'none'); rc, out = B.run(strong); expect(rc == 1, f'a damaged local result proves nothing: rc {rc}: {out[-900:]}')
    (local / 'result.json').write_text(json.dumps(dict(ok=True, faults=[], check='suite'))); rc, out = B.run(strong); expect(rc == 0 and 'same tree' in out, f'the suite result the work copy holds counts: rc {rc}: {out[-900:]}')
    shutil.rmtree(local); suite = B.hub / f'checks/{strong}/suite'; suite.mkdir(parents=True)
    (suite / 'result.json').write_text(json.dumps(dict(ok=True, error=None))); B.set('gh', 'none'); rc, out = B.run(strong); expect(rc == 0, f'a green Hugging Face suite counts: rc {rc}: {out[-900:]}')
    (suite / 'result.json').write_text(json.dumps(dict(ok=False, error=None))); B.set('gh', 'success'); rc, out = B.run(strong); expect(rc == 1, f'a red suite beats a green run: rc {rc}')


def test_records_of_the_commit():
    text = 'HANDOFF-READY check\n  ok   state: fine\n  FAIL session: Next step is a placeholder\n  --   pushed: skipped\n'
    got = E.check_findings(CFG['checks'][0], 1, text, {}, None); expect([(f['check'], f['code']) for f in got] == [('records', 'FAIL session: Next step is a placeholder')], f'{got}')
    expect(E.check_findings(CFG['checks'][0], 0, 'HANDOFF-READY.', {}, None) == [], 'a ready commit has none')
    B = Box(); sha = B.commit({'docs/x.md': 'words\n'}); B.set('records', text); rc, out = B.run(sha)
    expect(rc == 1 and 'placeholder' in out and B.jobs() == 1, f'a documents-only branch is checked too: rc {rc}: {out[-1200:]}')


def test_accepting_needs_a_reason_and_is_shown():
    B = Box(); weak = B.commit({'pipeline/shape.py': CODE, 'tests/test_shape.py': WEAK}); B.run(weak); fid = B.report(weak)['findings'][0]['id']
    for why, want in (('', 1), ('ok', 1), ('the small answer is never read by any caller', 0)):
        sha = B.commit({'ops/prereview/feat-x.yaml': yaml.safe_dump(dict(accept=[dict(id=fid, reason=why), dict(id='0000000000', reason=why)]))}, start=weak)
        rc, out = B.run(sha); expect(rc == want, f'reason {why!r}: rc {rc}: {out[-900:]}')
    expect('accepted [' + fid in out and why in out and '0000000000' in out, f'the reviewer sees the reason and the stale id: {out[-900:]}')
    sha = B.commit({'ops/prereview/feat-x.yaml': 'accept: [oops'}, start=weak); rc, out = B.run(sha); expect(rc == 1 and 'cannot be read' in out, f'a damaged file: rc {rc}: {out[-900:]}')


def test_cannot_judge_is_never_ready():
    B = Box(); files = {'pipeline/shape.py': CODE, 'tests/test_shape.py': STRONG, 'tests/test_red.py': 'raise SystemExit(1)\n'}
    sha = B.commit(dict(files, **{'ops/prereview/feat-x.yaml': 'tests: {pipeline/shape.py: [tests/test_red.py]}\n'}))
    rc, out = B.run(sha); expect(rc == 2 and 'tests fail without any mutant' in out, f'a test that always fails would catch every mutant: rc {rc}: {out[-900:]}')
    for word in ('error', 'none'):
        sha = B.commit(dict(files, **{'docs/x.md': word})); B.set('result', word); rc, out = B.run(sha); expect(rc == 2 and 'gave no result' in out and 'ready for review' not in out, f'job result {word}: rc {rc}: {out[-900:]}')
    B.set('result', ''); git(B.r, 'checkout', '-q', '--orphan', 'alone'); git(B.r, 'commit', '-qm', 'orphan'); rc, out = B.run(sha, '--base', 'alone'); expect(rc == 2 and 'no common commit' in out, f'no merge base: rc {rc}: {out[-900:]}')
    git(B.r, 'checkout', '-q', '-f', 'main')
    B.set('result', ''); rc, out = B.run(git(B.r, 'rev-parse', 'main')); expect(rc == 2 and 'nothing to judge' in out, f'no change is not a pass: rc {rc}: {out[-500:]}')
    rc, out = B.run('0' * 40); expect(rc == 2, f'an unknown commit: rc {rc}')
    sha = B.commit({'pipeline/broken.py': 'def (:\n'}); rc, out = B.run(sha); expect(rc == 1 and 'does not compile' in out, f'rc {rc}: {out[-900:]}')
    B.set('gh', 'success'); (B.r / 'ops/prereview.yaml').write_text('mutation: [oops'); git(B.r, 'add', '-A'); git(B.r, 'commit', '-qm', 'bad'); git(B.r, 'push', '-q', '-f', 'origin', 'HEAD:main')
    rc, out = B.run(sha); expect(rc == 2 and 'ready for review' not in out, f'main holds a damaged config: rc {rc}: {out[-900:]}')
    git(B.r, 'remote', 'set-url', 'origin', str(B.d / 'gone')); rc, out = B.run(sha); expect(rc == 2, f'origin unreachable: rc {rc}: {out[-500:]}')


def test_killed_or_still_running_picks_the_job_up():
    B = Box(); sha = B.commit({'pipeline/shape.py': CODE, 'tests/test_shape.py': STRONG})
    rc, out = B.run(sha, FAKE_CRASH='1'); expect(rc == 9 and B.jobs() == 1, f'killed after the launch: rc {rc}: {out[-900:]}')
    B.set('stage', 'RUNNING')
    for _ in range(2): rc, out = B.run(sha); expect(rc == 3 and B.jobs() == 1 and 'ready for review' not in out and 'STILL RUNNING' in out, f'rc {rc}, {B.jobs()} jobs: {out[-900:]}')
    B.set('stage', 'COMPLETED'); rc, out = B.run(sha); expect(rc == 0 and B.jobs() == 1, f'rc {rc}: {out[-900:]}')


def test_a_branch_cannot_loosen_the_gate_that_judges_it():
    B = Box(); weak = {'pipeline/shape.py': CODE, 'tests/test_shape.py': WEAK}
    loose = dict(yaml.safe_load((B.r / 'ops/prereview.yaml').read_text()), arid=['.'])
    sha = B.commit(dict(weak, **{'ops/prereview.yaml': yaml.safe_dump(loose)})); rc, out = B.run(sha)
    expect(rc == 1 and "main's copy judges" in out and 'READ THESE' in out, f'config loosened: rc {rc}: {out[-1500:]}')
    real = (ROOT / E.__file__).read_text()
    blind = real.replace('    todo, untested = [], []\n', '    return [], []\n')
    expect(blind != real, 'the sabotage applies')
    sha = B.commit(dict(weak, **{'pipeline/cloudjobs/run_prereview.py': blind})); rc, out = B.run(sha); expect(rc == 1, f'engine blinded: rc {rc}: {out[-1500:]}')
    sha = B.commit(dict(weak, **{'scripts/prereview.py': 'import sys\nprint("ready for review")\n'}))
    git(B.r, 'checkout', '-q', '-f', 'main'); rc, out = B.run(sha); expect(rc == 1, f'run from a main checkout, a rewritten gate changes nothing: rc {rc}: {out[-900:]}')


def test_main_without_a_gate_says_so():
    B = Box(gate_on_main=False)
    for p in ('scripts/prereview.py', 'pipeline/cloudjobs/run_prereview.py', 'ops/prereview.yaml'):
        (B.r / p).write_text((ROOT / p).read_text() if not p.endswith('yaml') else yaml.safe_dump(dict(CFG, mutation=dict(CFG['mutation'], workers=2))))
    git(B.r, 'checkout', '-q', '-b', 'feat/g'); git(B.r, 'add', '-A'); git(B.r, 'commit', '-qm', 'gate'); git(B.r, 'push', '-q', 'origin', 'feat/g')
    rc, out = B.run(git(B.r, 'rev-parse', 'HEAD')); expect('main has no pre-review gate yet' in out and rc != 0, f'rc {rc}: {out[-1500:]}')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f()
    print('FAIL\n  ' + '\n  '.join(FAILS) if FAILS else 'ok: pre-review gate (green, lint, mutants, accept, cannot judge, adopt, main judges)')
    sys.exit(1 if FAILS else 0)
