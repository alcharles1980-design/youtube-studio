"""pipeline/cloud_gate.py (one verdict for a pushed commit: the suite, and changed tests ten times). NOTHING IS LAUNCHED AND NOTHING IS SPENT: git is real (a scratch repo
with its own origin), the hub and cloud_checks' launcher are stood in for. Run: python3 tests/test_cloud_gate.py"""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import ROOT, expect, refused, git, tmp, patched
import cloud_checks as cc, cloud_gate as g, paidjob


class Built:
    def __init__(self):
        self.d = tmp('ys_gate_'); r = self.r = self.d / 'repo'
        for n in ('pipeline', 'scripts', 'tests', 'docs'): (r / n).mkdir(parents=True)
        (r / 'pipeline/mod.py').write_text('def f(a):\n    return a\n'); (r / 'tests/helper.py').write_text('import mod\n')
        git(r, 'init', '-q', '-b', 'main'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'one'); self.first = git(r, 'rev-parse', 'HEAD')
        (r / 'docs/a.md').write_text('a\n'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'two'); self.main = git(r, 'rev-parse', 'HEAD')
        subprocess.run(['git', 'init', '-q', '--bare', str(self.d / 'origin.git')], check=True); git(r, 'remote', 'add', 'origin', str(self.d / 'origin.git')); git(r, 'push', '-q', 'origin', 'main')
        git(r, 'checkout', '-q', '-b', 'work')
        (r / 'pipeline/mod.py').write_text('def f(a):\n    return a or 1\n')
        (r / 'tests/test_new.py').write_text('print("new")\n'); (r / 'tests/test_mod.py').write_text('import mod\n'); (r / 'scripts/x.sh').write_text('exit 1\n'); (r / 'docs/b.md').write_text('b\n'); (r / 'tests/notes.py').write_text('x = 1\n')
        git(r, 'rm', '-q', 'docs/a.md')
        git(r, 'add', '-A'); git(r, 'commit', '-qm', 'work'); self.sha = git(r, 'rev-parse', 'HEAD'); git(r, 'push', '-q', 'origin', 'work')


_BUILT = []


class Scratch:
    """a repo with an origin: main, and a pushed branch that changes a module, adds two tests, a shell script and a page. Built once, then copied."""
    def __init__(self):
        if not _BUILT: _BUILT.append(Built())
        b = _BUILT[0]; self.d = tmp('ys_gate_'); r = self.r = self.d / 'repo'
        shutil.copytree(b.r, r); shutil.copytree(b.d / 'origin.git', self.d / 'origin.git')
        git(r, 'remote', 'set-url', 'origin', str(self.d / 'origin.git')); self.first, self.main, self.sha = b.first, b.main, b.sha

    def commit(self, files, msg='more'):
        for f, text in files.items(): (self.r / f).write_text(text)
        git(self.r, 'add', '-A'); git(self.r, 'commit', '-qm', msg); return git(self.r, 'rev-parse', 'HEAD')


def test_the_diff_is_read_from_the_commit():
    S = Scratch()
    with patched(cc, ROOT=S.r):
        expect(g.base_of(S.sha) == S.main, 'base: where the branch left origin\'s main')
        expect(g.base_of(S.main) == S.first, 'base: a commit already on main is compared with its first parent')
        git(S.r, 'update-ref', '-d', 'refs/remotes/origin/main')
        expect(g.base_of(S.sha) == S.main, 'base: origin is asked itself, a clone without the tracking ref still finds it')
        other = S.d / 'other'; subprocess.run(['git', 'clone', '-q', '-b', 'main', str(S.d / 'origin.git'), str(other)], check=True); (other / 'docs/z.md').write_text('z\n'); git(other, 'add', '-A'); git(other, 'commit', '-qm', 'ahead'); git(other, 'push', '-q', 'origin', 'main')
        expect(g.base_of(S.sha) == S.main, 'base: a main that moved on at origin is fetched first, and the base is still where the branch left it')
        files = g.diff_files(S.main, S.sha)
        expect(sorted(files) == ['docs/b.md', 'pipeline/mod.py', 'scripts/x.sh', 'tests/notes.py', 'tests/test_mod.py', 'tests/test_new.py'], f'changed files: added and changed, never a deleted one: {files}')
        expect('failed' in refused(g.git_out, 'rev-parse', '--verify', 'nosuchref'), 'a git command that fails is no verdict, never an empty answer')
        git(S.r, 'push', '-q', str(S.d / 'origin.git'), ':main')
        expect('no branch main' in refused(g.base_of, S.sha), 'base: an origin without main is no verdict')


def steps(f, oks, secs=None, rcs=None):
    return [dict(name=f'{f} #{k + 1}', ok=ok, rc=(rcs or [0 if o else 1 for o in oks])[k], seconds=(secs or [1.0] * len(oks))[k]) for k, ok in enumerate(oks)]


def test_ten_runs_of_a_test_are_judged():
    f = 'tests/test_a.py'; other = steps('tests/test_a.py #1 x', [False] * 10) + steps('tests/test_ab.py', [False] * 3)
    end, line = g.judge_repeat(f, other + steps(f, [True] * 10, secs=[3, 1, 2, 9, 4, 5, 6, 7, 8, 10]))
    expect(end == 'ok' and '10 runs, 1 / 6 / 10 s' in line and 'red' not in line, f'ten green runs: ok, with the fastest, median and slowest time, counting only this file\'s runs: {line}')
    end, line = g.judge_repeat(f, steps(f, [True] * 9 + [False]))
    expect(end == 'FLAKY' and '1 of 10 red' in line, f'one red run in ten is FLAKY: {line}')
    expect(g.judge_repeat(f, steps(f, [False] * 9 + [True]))[0] == 'FLAKY', 'nine red runs in ten are FLAKY too')
    expect(g.judge_repeat(f, steps(f, [False] * 10))[0] == 'FAILS', 'ten red runs: the test FAILS')
    expect(g.judge_repeat(f, steps(f, [True] * 9 + [False], rcs=[0] * 9 + [None]))[0] == 'SLOW', 'a run stopped at the limit is SLOW')
    expect(g.judge_repeat(f, steps(f, [True] * 8 + [False]))[0] == 'FLAKY' and g.judge_repeat(f, steps(f, [False] * 3))[0] == 'FAILS' and g.judge_repeat(f, steps(f, [True] * 3, rcs=[0, 0, None]))[0] == 'SLOW', 'a red run stays red: a red or stopped run is a failure however few runs there are')
    expect(g.judge_repeat(f, steps(f, [True] * 9))[0] == 'NO VERDICT' and g.judge_repeat(f, steps(f, [True] * 11))[0] == 'NO VERDICT', 'fewer or more than ten runs: no verdict')
    end, line = g.judge_repeat(f, [])
    expect(end == 'NO VERDICT' and 'no run' in line, f'no run at all: no verdict: {line}')
    P = lambda *s: [dict(state=x) for x in s]
    expect([g.verdict(P(*s)) for s in (('PASS', 'PASS'), ('PASS', 'FAIL'), ('PASS', 'NO VERDICT'), ('FAIL', 'NO VERDICT'), ('FAIL', 'RUNNING'), ('NO VERDICT', 'RUNNING'), ('PASS', 'SOMETHING NEW'))] == [0, 1, 2, 1, 3, 3, 2],
           'one verdict: still running first, then a failure, then a missing verdict; only all-PASS passes')


class Hub:
    """cloud_checks' launcher, stood in for: launch_job records what was asked, wait and collect answer from `self.results` ({check: result or 'running' or 'broken'})"""
    def __init__(self, S=None, **results):
        self.asked, self.results, self.suite, self.price, self.suite_o, self.silent, self.writes = [], results, 0, 0.0005, None, False, (0, 1)
        self.S = S or Scratch(); self.sha = self.S.sha; self.on_hub = []
        self.api = types.SimpleNamespace(list_jobs=lambda labels=None: self.on_hub)

    def launch_job(self, api, o, sha, video, check, part, key_part, mode, image, source, price_h, est, timeout, branch, url, key=None, boot=None):
        self.asked.append(dict(api=api, check=check, part=part, key_part=key_part, mode=mode, sha=sha, video=video, image=image, source=source, timeout=timeout, est=est, price_h=price_h, branch=branch, url=url, again=o.again, flavor=o.flavor, key=key, boot=boot))
        return dict(tag='run-' + check, job_id='job-' + check, state='open')

    def wait(self, api, rec, seconds):
        expect(seconds == 0, 'the gate never sits inside one job\'s wait: every part is polled')
        return None if self.results.get(rec['tag'][4:]) == 'running' else rec

    def collect(self, api, rec, check, sha):
        r = self.results.get(check)
        if r in (None, 'broken'): raise cc.NoVerdict(f"run {rec['tag']} left no result.\nLast job log lines:\n  oom")
        return dict(dict(error=None, seconds=120.0, steps=[]), **r), pathlib.Path('.')

    def suite_in_shards(self, api, o):
        self.suite_o = o
        if not self.silent: print('MONEY: line'); print(f'SUITE {g.STATE[self.suite]}: commit x')
        if self.suite in self.writes:
            f = self.S.r / 'WORK/cloud_checks/checks' / self.sha / 'suite/result.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(slowest_job_seconds=600.0)))
        return self.suite

    def records(self, kind=None, video=None):
        expect((kind, video) == ('check', 'repo-checks'), 'costs are read from the test line\'s records')
        mk = lambda item, est, act: dict(items=[item], est=est, actual_usd=act, job_id='j-' + item, stage='COMPLETED', state='closed')
        return [mk(f'{self.sha[:12]}:suite-1of8', 0.006, 0.004), mk(f'{self.sha[:12]}:suite-2of8', 0.006, 0.0), mk(f'{self.sha[:12]}:repeat-1of2', 0.004, 0.001),
                mk('0' * 12 + ':suite-1of8', 5, 5), mk(f'{self.sha[:12]}:tests-abc', 7, 7)]

    @contextlib.contextmanager
    def on(self):
        with patched(cc, ROOT=self.S.r, launch_job=self.launch_job, wait=self.wait, collect=self.collect, suite_in_shards=self.suite_in_shards, ci_plan=lambda sha: (['pip install x'], [], None), job_source=lambda: 'SOURCE',
                     price_min=lambda api, flavor: self.price, shard_jobs=lambda sha, shards=0: [dict(check='suite-1of8', part={}, key_part={}, mode='suite')]), patched(paidjob, records=self.records), patched(g, POLL=0.01): yield

    def gate(self, *a):
        buf = io.StringIO()
        with self.on(), contextlib.redirect_stdout(buf): code = g.main([self.sha, '--wait', '0', *a], api=self.api)
        return code, buf.getvalue()


def ten(f): return steps(f, [True] * 10)


def mod(n=10): return dict(steps=ten('tests/test_mod.py')[:n])


GOOD = {'repeat-1of2': mod(), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}


def test_one_command_one_verdict():
    H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and 'CLOUD GATE PASS: commit ' + H.sha[:12] + ' against ' + H.S.main[:12] in out, f'both parts green: exit 0 and one verdict line: {code} {out}')
    expect(out.count('MONEY') == 0 and 'SUITE PASS' in out and (H.S.r / 'WORK/cloud_gate' / H.sha / 'suite.txt').read_text().startswith('MONEY: line'), 'the suite\'s own lines go to a file; its verdict line is on the part\'s row')
    expect([a['check'] for a in H.asked] == ['repeat-1of2', 'repeat-2of2'] and [a['mode'] for a in H.asked] == ['repeat', 'repeat'], f"the jobs: {[a['check'] for a in H.asked]}")
    a = H.asked[0]
    expect(a['video'] == 'repo-checks' and a['image'] == cc.CI_IMAGE and a['source'] == 'SOURCE' and a['sha'] == H.sha and a['branch'] == 'work' and a['again'] is False and a['flavor'] == 'cpu-upgrade' and a['timeout'] == 3600 and a['part'] == a['key_part'] and a['boot'] == cc.BOOT and a['key'] == paidjob.key_of(cc.KIND, H.sha, a['check'], a['part'], cc.CI_IMAGE, 'SOURCE', cc.BOOT),
           f'every job goes through cloud_checks\' own launcher (kind check, the test line), on CI\'s image, keyed by all it runs: {a}')
    expect(a['part'] == dict(files=['tests/test_mod.py'], times=10, limit=300, user='runner', setup=['pip install x']) and H.asked[1]['part']['files'] == ['tests/test_new.py'], f"each changed test file ten times on its own machine, as CI's user after CI's installs: {a['part']}")
    expect(H.suite_o.commit == H.sha and H.suite_o.wait == 0 and H.suite_o.again is False and H.suite_o.shards == 0 and H.suite_o.timeout == 0 and H.suite_o.flavor == 'cpu-upgrade', 'the suite is cloud_checks\' own, asked not to wait and never to pay again')
    for want in ('a  PASS', 'd  PASS', '10.0 min', '2.0 min', 'est $0.0120  actual $0.0040   2 jobs', 'est $0.0040  actual $0.0010   1 jobs', 'cost: estimated $0.0160, actual $0.0050',
                 'b  not built in this change (guard table: change request 173)', 'c  not built: forced failures', 'e  not built', 'f  not built', 'all 2 files green 10 times', '10 times; times: '):
        expect(want in out, f'the report has {want!r}: {out}')
    expect('STILL RUNNING' not in out and 'so far' not in out and 'NOT COVERED (' not in out, 'a finished gate does not say it is still running, and names nothing not covered when there is nothing')
    saved = json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text())
    expect(saved['verdict'] == 'PASS' and saved['est_usd'] == 0.016 and saved['actual_usd'] == 0.005 and [p['part'] for p in saved['parts']] == ['a', 'd'] and saved['parts'][1]['jobs'] == 1, f'the verdict is saved with each part\'s cost: {saved}')
    first = [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked]; H.asked.clear(); H.gate()
    expect([(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked] == first, 'the same command again asks for exactly the same jobs (so they are adopted, not launched twice)')

    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'CLOUD GATE RUNNING' in out and 'd  RUNNING' in out and '1 of 2 jobs still running' in out and 'STILL RUNNING: run the same command again' in out and 'actual so far $' in out, f'a job still running: exit 3: {code} {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'running'})); H.suite = 1; code, out = H.gate()
    expect(code == 3 and 'd  RUNNING' in out and 'a  FAIL' in out, f'still running wins over a failure already known: {code}')
    H = Hub(**GOOD); H.suite = 3; code, out = H.gate()
    expect(code == 3 and 'a  RUNNING' in out and not (H.S.r / 'WORK/cloud_checks').exists(), f'a suite still running has no time yet: {out}')
    H = Hub(**GOOD); H.suite = 3; H.writes = (3,); code, out = H.gate()
    expect(code == 3 and 'a  RUNNING            -  est' in out, f'a suite still running shows no time, whatever an earlier run left on disk: {out}')
    H = Hub(**GOOD); H.silent = True; code, out = H.gate()
    expect(code == 0 and 'a  PASS' in out and 'full test suite: \n' in out, f'a suite that printed nothing still has its verdict: {out}')
    H = Hub(**GOOD); H.suite = 1; code, out = H.gate()
    expect(code == 1 and 'CLOUD GATE FAIL' in out and 'a  FAIL' in out, f'a red suite fails the gate: {code}')
    for later in (0, 2):
        H.suite = later; code, out = H.gate()
        expect(code == 1 and 'a  FAIL' in out and 'an earlier run of this commit was red, and that stands' in out, f'a red run stays red: a red suite is never replaced by a later run: {code} {out}')
    H = Hub(**GOOD); H.suite = 2; code, out = H.gate()
    expect(code == 2 and 'CLOUD GATE NO VERDICT' in out and 'a  NO VERDICT         -  est' in out and 'full test suite: SUITE NO VERDICT: commit x' in out, f'a suite without a verdict (and so without a saved result): exit 2, in its own words: {code} {out}')

    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 9 + [False]))})); code, out = H.gate()
    expect(code == 1 and 'd  FAIL' in out and 'FLAKY tests/test_mod.py' in out, f'a flaky test fails the gate: {code} {out}')
    expect('ok tests/test_new.py: 10 runs' in (H.S.r / 'WORK/cloud_gate' / H.sha / 'repeat.txt').read_text(), 'every file\'s times are saved')
    H.results.update(GOOD); code, out = H.gate()
    expect(code == 1 and 'FLAKY tests/test_mod.py' in out, f'a red run stays red: a red run stays red, whatever a later result says: {code} {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True, False]), error='RuntimeError: x')})); code, out = H.gate()
    expect(code == 1 and 'FAILS tests/test_mod.py: 1 runs' in out, f'a red run before the job broke is a red run: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': mod(4)})); code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'NO VERDICT tests/test_mod.py: 4 runs' in out and '--again launches again only what broke' in out, f'fewer than ten runs: no verdict: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken'})); code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'repeat-1of2: run run-repeat-1of2 left no result.' in out and 'oom' not in out, f'a job that left no result: no verdict, its first line shown: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=[], error='RuntimeError: apt failed')})); code, out = H.gate()
    expect(code == 2 and 'repeat-1of2: RuntimeError: apt failed' in out, f'a job whose setup failed says so: {out}')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 9 + [False])), 'repeat-2of2': 'broken'})); code, out = H.gate()
    expect(code == 1 and 'd  FAIL' in out, 'a failure in one repeat job wins over a missing result in another')


def test_refusals_and_limits():
    worst = g.MAX_JOBS * (cc.TIMEOUT['repeat'] / 60 * cc.PRICE_MIN['cpu-upgrade'])
    expect(worst <= cc.JOB_CAP_USD, f'at the listed price a full repeat part stays under the cap: ${worst:.2f}')
    expect(g.REPEAT * g.SLOW_S + 360 <= cc.TIMEOUT['repeat'], 'ten runs at the slow limit fit in a repeat job')
    full = [dict(name=f'f #{k + 1}', ok=True, rc=0, seconds=1.0) for k in range(10)]; full[-1].update(ok=False, rc=None, cut=True)
    expect(g.judge_repeat('f', full)[0] == 'NO VERDICT', 'cut run: ten steps with the last cut are nine runs, not SLOW')
    H = Hub(**GOOD); H.price = 0.006; code, out = H.gate()      # 2 x 3600 s x 0.006 a minute = $0.72 for the repeat part
    expect(code == 2 and H.asked == [] and 'd  NO VERDICT' in out and 'worst case $0.72 for 2 repeat jobs is over the $0.50' in out and 'a  PASS' in out, f'a part whose worst case is over the cap is refused before its first launch, and does not hide the others: {out}')
    H = Hub(**GOOD); H.price = 0.004
    with patched(cc, JOB_CAP_USD=2 * (3600 / 60 * 0.004)): code, out = H.gate()      # two repeat jobs: 2 x $0.24, exactly the cap
    expect(code == 0 and len(H.asked) == 2, f'a worst case exactly at the cap is allowed: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, MAX_JOBS=1): H.gate()
    expect([a['check'] for a in H.asked] == ['repeat-1of1'] and H.asked[0]['part']['files'] == ['tests/test_mod.py', 'tests/test_new.py'], 'never more machines than a part may use: the files are shared out')
    def stop(*a, **k): raise paidjob.Stop('REFUSED: the test line is used up.\nNothing was uploaded or launched.')
    H = Hub(**GOOD)
    with patched(H, launch_job=stop): code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'the test line is used up. / That job was not launched.' in out and 'Nothing was' not in out and 'a  PASS' in out, f'the money guard\'s refusal is no verdict for that part, in its own words: {out}')
    def boom(*a, **k): raise OSError('hub down')
    H = Hub(**GOOD)
    with patched(H, wait=boom): code, out = H.gate()
    expect(code == 2 and 'OSError: hub down (run the same command again' in out, f'a hub error is no verdict and says what to do: {out}')
    H = Hub(**GOOD); buf = io.StringIO()
    with H.on(), contextlib.redirect_stdout(buf): code = g.main(['nosuchcommit', '--wait', '0'], api=object())
    expect(code == 2 and 'no commit' in buf.getvalue() and H.asked == [], f'a commit that is not here: no verdict, nothing launched: {buf.getvalue()}')
    H = Hub(**GOOD); buf = io.StringIO(); mine = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=lambda: 'THE REAL HUB')
    try:
        with H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '0'])
    finally:
        del sys.modules['huggingface_hub']
        if mine: sys.modules['huggingface_hub'] = mine
    expect(code == 0 and {a['api'] for a in H.asked} == {'THE REAL HUB'}, f'run as a command (no hub handed in) the gate talks to the hub itself: {code}')
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/cloud_gate.py'), '--help'], capture_output=True, text=True)
    expect(p.returncode == 0 and 'cloud_gate.py: ONE verdict' in p.stdout and 'still running' in p.stdout, f'the file runs as a command and says what it does: {p.stdout[:200]}')
    H = Hub(**GOOD); (H.S.r / 'pipeline/cloudjobs').mkdir(); (H.S.r / 'pipeline/cloudjobs/run_check.py').write_text('edited\n'); code, out = H.gate()
    expect(code == 2 and H.asked == [] and H.suite_o is None and 'REFUSED: the gate\'s own program has edits that are not committed' in out and '?? pipeline/cloudjobs/' in out, f'an uncommitted edit of the job program would key every job anew: refused before anything is launched: {code} {out}')
    (H.S.r / 'pipeline/cloudjobs/run_check.py').unlink(); (H.S.r / 'docs/edited.md').write_text('x\n'); code, out = H.gate()
    expect(code == 0, f'an edit of any other file does not stop the gate: {code} {out}')
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'pages'); c = S.commit({'docs/c.md': 'c\n'}); git(S.r, 'push', '-q', 'origin', 'pages')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 0 and H.asked == [] and 'the diff adds or changes no test file' in out, f'a commit that changes no test: the suite decides, nothing else is launched: {code} {out}')


def test_polling_until_the_wait_is_over():
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); seen = []
    def wait(api, rec, seconds):
        seen.append(rec['tag'])
        if len(seen) > 4: H.results['repeat-2of2'] = dict(steps=ten('tests/test_new.py'))
        return None if H.results.get(rec['tag'][4:]) == 'running' else rec
    buf = io.StringIO()
    with patched(H, wait=wait), H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '30'], api=H.api)
    expect(code == 0 and len(seen) == 6, f'while a job runs and the wait is not over, every part is polled again; it stops at the first full verdict: {code} {len(seen)}')
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); t0 = time.time(); buf = io.StringIO()
    with H.on(), patched(g, POLL=0.2), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '1'], api=H.api)
    expect(code == 3 and 0.9 < time.time() - t0 < 5 and len(H.asked) == 2, f'the wait ends the polling; polling asks about the jobs it has, it never goes through the launcher again: {code} after {time.time() - t0:.1f} s, {len(H.asked)} asks')


def test_changed_shell_tests_are_named():
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'sh'); (S.r / 'tests/sub').mkdir()
    c = S.commit({'tests/test_hooks.sh': 'exit $((RANDOM % 2))\n', 'tests/sub/test_deep.py': 'x = 1\n'}); git(S.r, 'push', '-q', 'origin', 'sh')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect('NOT COVERED (changed, not repeated): tests/sub/test_deep.py, tests/test_hooks.sh' in out and 'adds or changes no test file' not in out, f'shell tests: {out}')
    S = Scratch(); c = S.commit({'tests/test_quiet.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **GOOD); H.sha = c; code, out = H.gate()
    expect(code == 1 and 'NOTHING RAN tests/test_quiet.py' in out and [x for a in H.asked for x in a['part']['files']] == ['tests/test_mod.py', 'tests/test_new.py'], f'sweep: a test file that runs nothing is not ten green runs: {out}')


def test_any_error_is_exit_2():
    H = Hub(**GOOD)
    def boom(*a, **k): raise ModuleNotFoundError('No module named x')
    with patched(g, plan_of=boom): code, out = H.gate()
    expect(code == 2 and 'CLOUD GATE NO VERDICT (ModuleNotFoundError' in out, f'any error: an error outside a part is no verdict, not a traceback: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, part=boom): code, out = H.gate()
    expect(code == 2, f'any error: in a part too: {code} {out}')
    H = Hub(**GOOD)
    with patched(g, report=boom): code, out = H.gate()
    expect(code == 2 and 'already launched stay launched' in out, f'any error: after the launches the message does not say nothing happened: {out}')


def test_the_job_program_is_fixed_once_a_run():
    reads = []
    def source(): reads.append(1); return f'SOURCE {len(reads)}'
    H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'}))
    with H.on(), patched(cc, job_source=source), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1'], api=object())
    expect({a['source'] for a in H.asked} == {'SOURCE 1'} and len(reads) == 1 and len(H.asked) == 2 and H.suite_o.source == 'SOURCE 1', f'program read once: read once, handed to every job and to the suite: {reads} {[a["source"] for a in H.asked]}')
    H.asked.clear()
    with H.on(), patched(cc, job_source=lambda: 'EDITED AND COMMITTED'), contextlib.redirect_stdout(io.StringIO()) as buf: g.main([H.sha, '--wait', '0'], api=object())
    expect({a['source'] for a in H.asked} == {'SOURCE 1'} and 'use the job program of its first run' in buf.getvalue(), f'program read once: a later run uses the recorded program and says so: {buf.getvalue()[:300]}')
    with H.on(): rec = g.record_of(H.sha)
    d = json.loads(rec.read_text()); expect(d['source'] == 'SOURCE 1' and d['source_sha256'] == __import__('hashlib').sha256(b'SOURCE 1').hexdigest() and rec.parent.name == 'ys_gate_runs' and rec.parent.parent.name == '.git' and list(rec.parent.iterdir()) == [rec], f'program read once: the run record holds the program and its hash: {rec}')
    for bad in ('{', json.dumps(dict(d, source='x')), json.dumps({k: v for k, v in d.items() if k != 'base'}), json.dumps(dict(d, commit='0' * 40)), '[1]'):
        rec.write_text(bad); H.asked.clear(); code, out = H.gate()
        expect(code == 2 and 'run record' in out and 'damaged' in out and H.asked == [], f'program read once: a damaged record stops the run: {bad[:40]} {out}')
    # the suite's own launcher takes the program it is handed
    S = Scratch(); used = []
    with patched(cc, ci_plan=lambda sha: ([], ['x'], dict(cmd='c', setup=[], shards=3)), job_source=lambda: 'ON DISK', launch_job=lambda *a, **k: used.append(a[9]) or {}, cost_of=lambda *a: (1, 0.001, 0.01), files_at=lambda sha: []), contextlib.redirect_stdout(io.StringIO()):
        cc.launch_shards(None, types.SimpleNamespace(shards=0, timeout=0, flavor='cpu-upgrade', source='HANDED'), S.sha, 'work', 'u')
        cc.launch_shards(None, types.SimpleNamespace(shards=0, timeout=0, flavor='cpu-upgrade'), S.sha, 'work', 'u')
    expect(used == ['HANDED'] * 4 + ['ON DISK'] * 4, f'program read once: {used}')


def test_a_merge_to_main_changes_nothing():
    S = Scratch(); c = S.commit({'docs/n.md': 'n\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **GOOD); H.sha = c
    code, out = H.gate(); first = [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked]
    git(S.r, 'checkout', '-q', 'main'); git(S.r, 'merge', '-q', '--no-ff', 'work', '-m', 'merge'); git(S.r, 'push', '-q', 'origin', 'main')
    H.asked.clear(); code2, out2 = H.gate()
    expect(code == code2 == 0 and [(a['check'], json.dumps(a['part'], sort_keys=True)) for a in H.asked] == first and f'against {S.main[:12]}' in out2, f'merge to main: after the merge, the same base and jobs: {out2}')


class Ledgered(Hub):
    """a hub whose launches leave records, as paidjob's do; the launch named in `refuse` is refused, `lost` loses its reply"""
    def __init__(self, *a, refuse=None, lost=None, **kv):
        super().__init__(*a, **kv); self.recs, self.refuse, self.lost = [], refuse, lost
    def launch_job(self, api, o, sha, video, check, *a, **k):
        rec = dict(tag='run-' + check, items=[f'{sha[:12]}:{check}'], est=0.01, actual_usd=None, job_id='job-' + check, stage='RUNNING', state='open')
        if check == self.refuse:
            self.asked.append(dict(check=check)); self.recs.append(dict(rec, job_id=None, stage='NEVER_LAUNCHED', state='closed', actual_usd=0))
            raise paidjob.Stop('REFUSED: the test line is used up.\nNothing was uploaded or launched.')
        if check == self.lost: self.recs.append(dict(rec, job_id=None, stage=None, launching='now')); raise ConnectionError('reply lost')
        super().launch_job(api, o, sha, video, check, *a, **k)
        self.recs = [r for r in self.recs if not (r['tag'] == rec['tag'] and r.get('launching'))]      # adopted: the lost launch's record gets its job
        if not any(r['tag'] == rec['tag'] and r['state'] == 'open' for r in self.recs): self.recs.append(rec)
        return rec
    def records(self, kind=None, video=None): return self.recs
    def wait(self, api, rec, seconds):
        done = Hub.wait(self, api, rec, seconds)
        if done: rec.update(stage='COMPLETED', state='closed', actual_usd=0.002)
        return done


def test_jobs_launched_before_a_refusal_stay_known():
    H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'd  RUNNING' in out and 'repeat-1of2' in out and 'used up' in out and 'Nothing was uploaded or launched' not in out and 'actual so far' in out, f'refusal part-way: the launched job is named, exit 3: {code} {out}')
    H.results['repeat-1of2'] = GOOD['repeat-1of2']; code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'repeat-2of2 and any job after it' in out, f'refusal part-way: once it ends: no verdict, with why: {code} {out}')
    H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'}))
    with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '1'], api=object())
    expect([a['check'] for a in H.asked].count('repeat-2of2') == 1, f'refusal part-way: a refused launch is not asked again at every poll: {[a["check"] for a in H.asked]}')
    H = Ledgered(lost='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'})); code, out = H.gate()
    expect(code == 3 and 'it may exist' in out, f'refusal part-way: a lost reply says the job may exist: {out}')
    # the suite: its own launcher refused part-way
    H = Ledgered(**GOOD); calls = []
    def suite(api, o):
        calls.append(1); H.recs.append(dict(tag='run-suite-1of8', items=[f'{H.sha[:12]}:suite-1of8'], est=0.006, actual_usd=None, job_id='job-s1', stage='RUNNING', state='open'))
        raise paidjob.Stop('REFUSED: the month is used up.\nNothing was uploaded or launched.')
    H.results['suite-1of8'] = 'running'
    with patched(H, suite_in_shards=suite), H.on(), contextlib.redirect_stdout(io.StringIO()) as buf: code = g.main([H.sha, '--wait', '1'], api=object())
    out = buf.getvalue()
    expect(code == 3 and 'a  RUNNING' in out and 'suite-1of8 (job job-s1)' in out and len(calls) == 1 and 'Nothing was uploaded' not in out, f'refusal part-way: the suite\'s launched shards too, and it is asked once: {code} {len(calls)} {out}')
    def lost(api, rec, seconds): raise OSError('hub down')
    with H.on(), patched(cc, wait=lost): names = g.live(None, H.sha, 'suite-')
    expect(names == ['suite-1of8 (job job-s1), state not known (OSError)'], f'refusal part-way: a job that cannot be asked about is not called finished: {names}')


def test_sweep_a_refused_launch_never_hides_the_job_that_ran():
    ran = dict(tag='a', key=None, state='closed', stage='COMPLETED', created='2026-12-25T10:00:00Z'); refused_ = dict(tag='b', key=None, state='closed', stage='NEVER_LAUNCHED', created='2026-12-25T10:00:00Z')
    key = paidjob.key_of(cc.KIND, 's', 'c', {}, 'i', 'src', cc.BOOT); ran['key'] = refused_['key'] = key
    api = types.SimpleNamespace(list_jobs=lambda labels=None: [])
    def started(*a, **k): raise AssertionError('a second launch')
    with patched(paidjob, records=lambda *a: [ran, refused_], locked=contextlib.nullcontext, start=started):
        got = cc.launch_job(api, types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u')
    expect(got is ran, f'sweep: the job that ran is adopted, whatever was refused beside it: {got}')


def test_only_jobs_that_exist_are_counted():
    mk = lambda item, **kv: dict(dict(items=[item], est=0.01, actual_usd=0.001, job_id='j', stage='COMPLETED'), **kv)
    sha = 'a' * 40; p = f'{sha[:12]}:repeat-1of1'
    recs = [mk(p), mk(p, job_id=None, stage='NEVER_LAUNCHED', actual_usd=0), mk(p, job_id=None, stage=None, actual_usd=None), mk(p, job_id=None, stage=None, actual_usd=None, launching='now')]
    with patched(paidjob, records=lambda *a: recs[:2]): expect(g.money(sha, 'repeat-') == (0.01, 0.001, 1, False), f'money counted: {g.money(sha, "repeat-")}')
    with patched(paidjob, records=lambda *a: recs[:2] + recs[3:]): expect(g.money(sha, 'repeat-') == (0.02, 0.001, 2, True), f'money counted: a launch whose reply was lost may exist and is counted, its cost still to come: {g.money(sha, "repeat-")}')
    gone = mk(p, job_id=None, stage='UNSEEN_LAUNCH', actual_usd=0.012)
    with patched(paidjob, records=lambda *a: [recs[0], gone]): expect(g.money(sha, 'repeat-') == (0.02, 0.013, 2, False), f'money of an abandoned launch: an abandoned launch is charged in the ledger and counted here: {g.money(sha, "repeat-")}')


def again_hub(**kv):
    """every job of a second try answers GOOD for what it was asked"""
    H = Hub(**kv); real = H.launch_job
    def launch(api, o, sha, video, check, part, *a, **k):
        if '-r' in check and check not in H.results: H.results[check] = dict(steps=[s for f in part['files'] for s in ten(f)])
        return real(api, o, sha, video, check, part, *a, **k)
    H.launch_job = launch; return H


def later(H): return [(a['check'], a['part']['files']) for a in H.asked if '-r' in a['check']]


def test_again_runs_only_what_has_no_verdict():
    for label, first in (('no result', 'broken'), ('setup failed', dict(error='RuntimeError: apt')), ('too few runs', mod(4))):
        H = again_hub(**dict(GOOD, **{'repeat-1of2': first})); code, out = H.gate()
        expect(code == 2 and len(H.asked) == 2, f'paying again {label}: without --again nothing more is paid: {[a["check"] for a in H.asked]}')
        H.asked.clear(); code, out = H.gate('--again')
        expect(code == 0 and later(H) == [('repeat-r1-1of1', ['tests/test_mod.py'])] and not any(a['again'] for a in H.asked), f'paying again {label}: one new job for what was left, no job launched again: {code} {later(H)} {out}')
        first_ = [(a['check'], a['key']) for a in H.asked]; H.asked.clear(); code, out = H.gate()
        expect(code == 0 and [(a['check'], a['key']) for a in H.asked] == first_, f'a later run without --again takes the recorded jobs, the new one too: {code} {first_}')
    for label, bad in (('a red run', {'repeat-1of2': dict(steps=steps('tests/test_mod.py', [True] * 3 + [False]))}), ('a running job', {'repeat-1of2': 'running'})):
        H = again_hub(**dict(GOOD, **bad)); code, out = H.gate('--again'); expect(not later(H) and code in (1, 3), f'a red run stays red: {label} is not run again: {code} {later(H)}')


def test_again_is_once_a_run_and_ends():
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken', 'repeat-r1-1of1': 'broken', 'repeat-2of2': 'running'}))
    with H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '2', '--again'], api=H.api)
    expect(later(H) == [], f'nothing new while a job of the part still runs: {later(H)}')
    H.results['repeat-2of2'] = GOOD['repeat-2of2']; H.asked.clear()
    with H.on(), patched(g, POLL=0.3), patched(H, suite=3), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '2', '--again'], api=H.api)
    expect([c for c, _ in later(H)] == ['repeat-r1-1of1'], f'once a run, over many polls, also when the new job broke too: {later(H)}')
    H = Hub(**dict(GOOD, **{f'repeat-{x}': 'broken' for x in ('1of2', 'r1-1of1', 'r2-1of1', 'r3-1of1', 'r4-1of1')}))
    for n in range(1, 4): H.asked.clear(); code, out = H.gate('--again'); expect(later(H)[-1][0] == f'repeat-r{n}-1of1', f'each --again is its own try: {later(H)}')
    H.asked.clear(); code, out = H.gate('--again')
    expect(code == 2 and later(H)[-1][0] == 'repeat-r3-1of1' and 'NO VERDICT after 3 more tries' in out, f'paying again ends: no endless paid tries: {later(H)} {out}')


def test_again_refused_or_unanswered():
    H = Ledgered(**dict(GOOD, **{'repeat-1of2': 'broken'})); H.gate(); H.refuse = 'repeat-r1-1of1'; code, out = H.gate('--again')
    expect(code == 2 and 'repeat-r1-1of1 and any job after it: REFUSED' in out, f'a refused second try says so: {out}')
    H.refuse = None; H.asked.clear(); H.gate()
    expect('repeat-r1-1of1' not in [a['check'] for a in H.asked], 'and leaves the record: a later run without --again does not pay for it')
    H = Ledgered(**dict(GOOD, **{'repeat-1of2': 'broken'})); H.gate(); H.lost = 'repeat-r1-1of1'; H.on_hub = [1]; code, out = H.gate('--again')
    expect(code == 3 and 'repeat-r1-1of1' in out, f'lost reply: a second try with no reply is running: exit 3: {code} {out}')
    H.lost = None; H.asked.clear(); H.results['repeat-r1-1of1'] = mod(); code, out = H.gate()
    expect('repeat-r1-1of1' in [a['check'] for a in H.asked] and code == 0, f'lost reply: the next run finds it again by its record: {code} {out}')


def test_the_record_decides_every_launch():
    """the record decides: an edit of the limits, the boot line, the image or the machine launches nothing for a judged commit"""
    H = Hub(**GOOD); H.gate(); first = [{k: a[k] for k in ('check', 'key', 'boot', 'image', 'flavor', 'timeout', 'source')} for a in H.asked]; H.asked.clear()
    with patched(cc, BOOT='other boot', CI_IMAGE='other:image'), patched(g, MAX_JOBS=1, FLAVOR='cpu-xl', REPEAT=3, SLOW_S=9):
        code, out = H.gate()
    expect(code == 0 and [{k: a[k] for k in first[0]} for a in H.asked] == first and H.suite_o.flavor == 'cpu-upgrade', f'the record decides: the same jobs: {out}')


def test_newest_job_wins_whatever_the_listing_says():
    """the newest job, in a fresh clone too: a fresh clone adopts two jobs of one key; the one made last is the one read"""
    import datetime
    key = 'k' * 16; recs = []
    job = lambda i, at: types.SimpleNamespace(id=i, labels={'ys_run': i}, created_at=datetime.datetime(2026, 12, 25, 13, at, tzinfo=datetime.timezone.utc), status=types.SimpleNamespace(stage='COMPLETED'))
    for order in ((job('new', 40), job('old', 18)), (job('old', 18), job('new', 40))):
        recs.clear()
        with patched(paidjob, save=recs.append, _row=lambda *a, **k: None, write_actual=lambda *a: None, ledger=lambda r: None):
            for j in order: paidjob.adopt(None, j, kind='check', video='repo-checks', key=key, items=['x'], flavor='f', price_h=1.0, timeout=60, est=0.001, what='w', branch='b')
        expect({r['job_id']: r['created'] for r in recs} == {'new': '2026-12-25T13:40:00Z', 'old': '2026-12-25T13:18:00Z'}, f'an adopted record keeps the job\'s own time: {recs}')
        api = types.SimpleNamespace(list_jobs=lambda labels=None: [])
        with patched(paidjob, records=lambda *a: list(recs), locked=contextlib.nullcontext, resolve=lambda api, r: r):
            got = cc.launch_job(api, types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u', key=key)
        expect(got['job_id'] == 'new', f'the newest job, in either listing order: {got["job_id"]}')


def test_a_red_shard_stays_red():
    res = lambda **kv: dict(dict(ok=False, seconds=1, steps=[dict(name='s', ok=False, failing=[], seconds=1)], shard='', durations={}), **kv)
    with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=lambda *a: [({'tag': 't'}, 'suite-1of1')], wait=lambda a, r, s: r, collect=lambda *a: (res(error='RuntimeError: later step'), pathlib.Path('.')),
                 report=lambda *a: 0, files_at=lambda s: [], ROOT=tmp('ys_gate_suite_')), patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
        code = cc.suite_in_shards(None, types.SimpleNamespace(commit='HEAD', wait=0))
    expect(code == 1, f'a shard with a red step that then broke is a failure, not "no verdict": {code}')


def test_again_of_the_suite_is_narrow_and_once():
    broke = '  run t left no result.\nSUITE NO VERDICT: x'
    def run(codes_text, *a, **other):
        H = Hub(**dict(GOOD, **other)); asked = []
        def suite(api, o): asked.append(o.again); code, text = codes_text; o.outcomes['suite-1of8'] = cc.outcome('COMPLETED', None, []); print(text); return code
        with patched(H, suite_in_shards=suite), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()) as buf: code = g.main([H.sha, *a], api=object())
        return code, asked, buf.getvalue()
    code, asked, out = run((1, broke), '--wait', '0', '--again')
    expect(asked == [False], f'a suite that FAILED is not paid again, whatever one of its shards did: {asked}')
    code, asked, out = run((2, broke), '--wait', '3', '--again', **{'repeat-2of2': 'running'})
    expect(len(asked) > 2 and asked.count(True) == 1, f'once a run, over many polls: {asked}')
    for exc in (cc.NoVerdict('the suite was refused: words'), paidjob.Stop('the month is used up')):
        H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); calls = []
        def suite(api, o): calls.append(1); raise exc
        with patched(H, suite_in_shards=suite), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()) as buf: g.main([H.sha, '--wait', '1'], api=object())
        out = buf.getvalue()
        expect(len(calls) == 1 and str(exc) in out and 'UnboundLocalError' not in out, f'a refused suite is asked once and keeps its words: {len(calls)} {out}')
        H = Hub(**GOOD)
        with patched(H, suite_in_shards=suite): code, out = H.gate()
        expect(str(exc) in out and 'UnboundLocalError' not in out, f'also when the gate ends after that one call: {out}')


def test_base_origin_is_fetched():
    S = Scratch(); seen = []; real = g.git_out
    with patched(cc, ROOT=S.r), patched(g, git_out=lambda *a: seen.append(a[0]) or real(*a)): expect(g.base_of(S.sha) == S.main and 'fetch' in seen, f'main is fetched before the base is taken: {seen}')


def test_record_is_made_once():
    H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and 'use the job program of its first run' not in out, f'a first run says nothing about an older program: {out}')
    def no(*a): raise AssertionError('planned again')
    with patched(g, base_of=no): code, out = H.gate()
    expect(code == 0, f'a later run reads the record and plans nothing: {code} {out}')
    S = Scratch(); H = Hub(S, **GOOD); real = os.link
    def beaten(a, b): real(a, b); raise FileExistsError(b)
    with patched(os, link=beaten): code, out = H.gate()
    with H.on(): rec = g.record_of(H.sha)
    expect(code == 0 and list(rec.parent.iterdir()) == [rec], f'two first runs at once: the loser takes the winner\'s record: {code} {out}')
    d = json.loads(rec.read_text())
    for bad in ('5', json.dumps(dict(d, source=7))):
        rec.write_text(bad); code, out = H.gate(); expect(code == 2 and 'damaged' in out, f'a record of the wrong shape is damaged, in words: {bad[:30]} {out}')


def test_every_program_file_and_every_record_field_is_needed():
    """the lists are written out here: a name dropped from the gate's own list fails"""
    for f in ('pipeline/cloud_gate.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py'):
        H = Hub(**GOOD); (H.S.r / f).parent.mkdir(parents=True, exist_ok=True); (H.S.r / f).write_text('edited\n'); code, out = H.gate()
        expect(code == 2 and H.asked == [] and 'edits that are not committed' in out, f'an uncommitted edit of {f} is refused before any launch: {code} {out}')
    H = Hub(**GOOD); H.gate()
    with H.on():
        rec = g.record_of(H.sha); whole = json.loads(rec.read_text())
        for k in ('commit', 'base', 'files', 'tests', 'setup', 'source', 'source_sha256', 'times', 'limit', 'flavor', 'image', 'boot', 'jobs', 'failed'):
            rec.write_text(json.dumps({a: b for a, b in whole.items() if a != k}))
            try: g.read_record(H.sha); why = ''
            except (cc.NoVerdict, KeyError) as e: why = f'{type(e).__name__} {e}'
            expect(why.startswith('NoVerdict REFUSED') and 'damaged' in why, f'a record without "{k}" is damaged: {why}')


def test_again_waits_for_a_launch_that_failed_and_names_no_end_when_nothing_is_left():
    """guard table of 9e4776ed, rows 174 and 176 (nothing held them)"""
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken'}))
    def launch(api, o, sha, video, check, *a, **k):
        if check == 'repeat-2of2': raise ConnectionError('lost')
        return Hub.launch_job(H, api, o, sha, video, check, *a, **k)
    with patched(H, launch_job=launch): code, out = H.gate('--again')
    expect(code == 2 and later(H) == [] and 'repeat-2of2 and any job after it' in out, f'--again pays for no second try while a first-try job could not be launched (it may exist): {code} {later(H)} {out}')
    H = Hub(**dict(GOOD, **{f'repeat-{x}': 'broken' for x in ('1of2', 'r1-1of1', 'r2-1of1')}))
    for n in range(3): H.gate('--again')
    real = H.collect
    def collect(api, rec, check, sha):
        if check == 'repeat-r3-1of1': raise cc.Pending('the results of run r3 could not be fetched (OSError): run the same command again (nothing is launched)', ['L'])
        return real(api, rec, check, sha)
    H.asked.clear()
    with patched(H, collect=collect): code, out = H.gate('--again')
    expect(code == 2 and later(H)[-1][0] == 'repeat-r3-1of1' and 'result pending' in out and 'NO VERDICT after' not in out, f'the last try is only pending: nothing is left to pay for, so no "after 3 more tries, fix the cause" line: {code} {later(H)} {out}')


def test_the_price_is_read_when_a_job_is_launched():
    """hf_rev2_A1: what a job costs is asked at LAUNCH, for every kind of job; a price seen at planning (the hub's list, or the fallback table while the list was down) is never
    the price of a later launch, of the cap or of the booked estimate."""
    def planned_then(price_then, price_now_, stale=None):
        H = Hub(**GOOD); H.price = price_then
        def refuse(*a, **k): raise cc.NoVerdict('REFUSED: the test line is used up. Nothing was launched.')
        with patched(H, launch_job=refuse): code, out = H.gate()
        expect(code == 2 and H.asked == [], f'planned, nothing launched: {code} {H.asked}')
        if stale is not None:      # a record written before this fix kept a price with each job
            with H.on():
                rec = g.read_record(H.sha)
                for j in rec['jobs']['d']: j.update(price_h=stale, est=stale)
                paidjob.atomic(g.record_of(H.sha), json.dumps(rec))
        H.price = price_now_; code, out = H.gate(); return H, code, out
    for why, then, now_, stale in (('planned and refused, then the price changed', 0.0005, 0.001, None), ('planned with the fallback table while the hub list was down', cc.PRICE_MIN['cpu-upgrade'], 0.002, None),
                                   ('an older record that kept a price', 0.0005, 0.001, 0.00001)):
        H, code, out = planned_then(then, now_, stale); got = {a['check']: a['price_h'] for a in H.asked if a['check'].startswith('repeat')}
        expect(code == 0 and got and all(abs(v - now_ * 60) < 1e-9 for v in got.values()), f'repeat, {why}: launched at the price of the launch ({now_ * 60} an hour): {code} {got} {out[-300:]}')
        est = {a['check']: a['est'] for a in H.asked if a['check'].startswith('repeat')}; expect(all(abs(v - round(cc.EXPECTED_MIN['repeat'] * now_, 4)) < 1e-9 for v in est.values()), f'repeat, {why}: and the estimate booked is at that price: {est}')
    H, code, out = planned_then(0.0005, 0.03)
    expect(code == 2 and not [a for a in H.asked if a['check'].startswith('repeat')] and 'REFUSED' in out and 'over the $0.50' in out, f'repeat, the price rose past the cap after planning: refused at the launch, nothing launched: {code} {[a["check"] for a in H.asked]} {out[-400:]}')
    # the suite: cloud_checks.launch_shards asks the price itself at every call, whatever the recorded jobs hold
    asked = []; jobs = [dict(check='suite-1of2', part={}, key_part={}, mode='suite', price_h=0.00001, est=0.00001, timeout=2700), dict(check='suite-2of2', part={}, key_part={}, mode='shard', price_h=0.00001, est=0.00001, timeout=2700)]
    o = types.SimpleNamespace(jobs=jobs, shards=0, timeout=0, flavor='cpu-upgrade', source='S')
    for now_, launched in ((0.001, 2), (0.002, 2), (0.03, 0)):
        asked.clear()
        with patched(cc, price_min=lambda api, flavor: now_, files_at=lambda sha: ['tests/test_a.py'], launch_job=lambda api, o, sha, video, check, part, key_part, mode, image, source, price_h, est, *a, **k: asked.append((price_h, est)) or dict(tag=check)), contextlib.redirect_stdout(io.StringIO()):
            try: cc.launch_shards(None, o, 'a' * 40, 'b', 'u')
            except cc.NoVerdict as e: expect(launched == 0 and 'REFUSED' in str(e), f'suite, price {now_}: {e}')
        expect(len(asked) == launched and all(abs(p - now_ * 60) < 1e-9 for p, _ in asked), f'suite, price now {now_} a minute: {launched} launches at that price, never the recorded one: {asked}')
    down = types.SimpleNamespace(list_jobs_hardware=lambda: (_ for _ in ()).throw(OSError('down'))); up = types.SimpleNamespace(list_jobs_hardware=lambda: [types.SimpleNamespace(name='cpu-upgrade', unit_label='minute', unit_cost_usd=0.002)])
    expect(cc.cost_of(down, 'repeat', 'cpu-upgrade', 3600)[0] == round(cc.PRICE_MIN['cpu-upgrade'] * 60, 5) and cc.cost_of(up, 'repeat', 'cpu-upgrade', 3600)[0] == 0.12, 'the fallback table is used only for the call in which the hub list is down, and kept nowhere')


def test_launch_errors_are_remembered_or_retried():
    for label, exc, times in (('a refusal', cc.NoVerdict('no token'), 1), ('a lost reply', ConnectionError('lost'), 2)):
        H = Hub(**dict(GOOD, **{'repeat-1of2': 'running'})); tries = []
        def launch(api, o, sha, video, check, *a, **k):
            if check == 'repeat-2of2': tries.append(1); raise exc
            return Hub.launch_job(H, api, o, sha, video, check, *a, **k)
        with patched(H, launch_job=launch), H.on(), patched(g, POLL=0.3), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '3'], api=H.api)
        expect((len(tries) == 1) if times == 1 else (len(tries) > 1), f'{label}: asked {len(tries)} times in one run of several polls')


def test_live_jobs_and_owed_costs():
    sha = 'b' * 40
    mk = lambda **kv: dict(dict(items=[f'{sha[:12]}:repeat-1of1'], est=0.01, actual_usd=None, job_id='j', stage='RUNNING', state='open'), **kv)
    for rec, on_hub, n in ((mk(), [], 1), (mk(state='closed', stage='NO_OUTPUT'), [], 0), (mk(job_id=None, stage=None), [], 0), (mk(stage='COMPLETED'), [], 0),
                           (mk(job_id=None, stage=None, launching='now', tag='t'), [1], 1), (mk(job_id=None, stage=None, launching='now', tag='t'), [], 0)):
        api = types.SimpleNamespace(list_jobs=lambda labels=None: on_hub)
        with patched(paidjob, records=lambda *a: [rec]), patched(cc, wait=lambda *a: None): got = g.live(api, sha, 'repeat-')
        expect(len(got) == n, f'live: {rec["state"]} {rec["stage"]} job {rec["job_id"]}, on the hub {on_hub}: {got}')
    H = Ledgered(lost='repeat-2of2', **GOOD); H.on_hub = [1]; code, out = H.gate()
    expect(code == 3 and 'repeat-2of2 (job of a launch with no reply)' in out, f'lost reply: a launch with no reply whose job the hub lists is running: {code} {out}')
    H = Ledgered(lost='repeat-2of2', **GOOD); code, out = H.gate()
    expect(code == 2 and 'actual so far $' in out, f'a job that may exist has a cost still to come, also when nothing runs: {code} {out}')


def test_the_api_handed_in_is_used():
    H = Hub(**GOOD); mine_ = object(); real = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=lambda: 'another hub')
    try:
        with H.on(), contextlib.redirect_stdout(io.StringIO()): g.main([H.sha, '--wait', '0'], api=mine_)
    finally:
        del sys.modules['huggingface_hub']
        if real: sys.modules['huggingface_hub'] = real
    expect(H.asked and all(a['api'] is mine_ for a in H.asked), f'the hub handed in is the one asked: {H.asked[:1]}')


def test_refusals_keep_their_words():
    ctx = dict(sha='c' * 40)
    for exc in (cc.NoVerdict('refused: words'), paidjob.Stop('stopped: words')):
        def fn(api, o, c, exc=exc): raise exc
        with patched(g, live=lambda *a: []):
            try: p = g.run_part('d', 'repeat-', fn, None, None, ctx)
            except BaseException as e: p = dict(state='escaped', detail=repr(e))
        expect(p['state'] == 'NO VERDICT' and p['detail'] == str(exc), f'run_part: a refusal is that part\'s NO VERDICT in its own words: {p}')
    with patched(g, live=lambda *a: ['x (job j)']):
        p = g.run_part('d', 'repeat-', lambda *a: g.part('d', 'w', 'RUNNING', 'already said'), None, None, ctx)
    expect(p['detail'] == 'already said', f'a part that already says it runs is left as it is: {p}')
    H = Hub(**GOOD); buf = io.StringIO()
    with H.on(), contextlib.redirect_stdout(buf): g.main(['nosuchcommit', '--wait', '0'], api=object())
    expect('CLOUD GATE NO VERDICT (' not in buf.getvalue(), f'a refusal is printed as it is: {buf.getvalue()}')
    def stop(*a): raise paidjob.Stop('STOPPED: a human must look')
    H = Hub(**GOOD)
    try:
        with patched(g, plan_of=stop): code, out = H.gate()
    except BaseException as e: code, out = 'escaped', repr(e)
    expect(code == 2 and out.strip() == 'STOPPED: a human must look', f'paidjob\'s stop outside a part is exit 2 in its own words: {code} {out}')


def test_a_file_that_runs_nothing_is_never_green():
    S = Scratch(); c = S.commit({'tests/test_quiet.py': 'def test_a():\n    pass\n\nif __name__ == "__main__": test_a()\n'}); git(S.r, 'push', '-q', 'origin', 'work')
    with patched(cc, ROOT=S.r): expect(g.runs_nothing(c, 'tests/test_quiet.py') is False and g.runs_nothing(c, 'tests/test_new.py') is False, 'a file with its runner, or with no test_ function, runs something')
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'q'); c = S.commit({'tests/test_only.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'q')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 1 and 'NOTHING RAN tests/test_only.py' in out and H.asked == [], f'the only changed test runs nothing: FAIL, and nothing to launch: {code} {out}')


def test_which_file_runs_no_test():
    """B1 (25 Dec): a text match let a class with no runner, or '__main__' in a comment, be green ten times over nothing"""
    cases = dict(
        nothing=['def test_a():\n    assert 0\n', '# no __main__ here\ndef test_a(): assert 0\n', 'import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        assert 0\n',
                 'class TestA:\n    def test_a(self): assert 0\n', 'async def test_a():\n    assert 0\n', 'import sys\nsys.path.insert(0, ".")\ndef test_a(): assert 0\n',
                 'def test_a(): assert 0\nX = "__main__"\n', 'def h():\n    pass\ndef test_a(): h()\n', 'import unittest\nclass T(unittest.TestCase):\n    def runTest(self): assert 0\n', '', '# only a comment\n', '"""a page"""\n'],
        something=['print("x")\n', 'import mod\n', 'assert 0\n', 'def f():\n    pass\nf()\n', 'def test_a(): pass\nif __name__ == "__main__": test_a()\n', 'def test_a(): pass\ntest_a()\n',
                   'def test_a(): pass\nfor t in (test_a,): t()\n', 'def test_a(): pass\nimport fx\nfx.main(globals(), "w")\n', 'def test_a(): pass\nimport fx\nfx.run(vars())\n',
                   'import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\nunittest.main()\n', 'def test_a(): pass\nimport pytest, sys\nsys.exit(pytest.main([__file__]))\n',
                   'def test_a(): pass\ndef main(): test_a()\nmain()\n', 'def test_a(:\n', 'class A(object):\n    pass\nx = 1\n', 'class test_helper:\n    pass\nx = 1\n',
                   'def test_a(): pass\nimport sys, fx\nfx.run(sys.modules[__name__])\n', 'def test_a(): pass\nimport fx\nfx.go(globals())\n'])
    for text in cases['nothing']: expect(cc.runs_no_test(text) is True, f'runs no test: {text!r}')
    for text in cases['something']: expect(cc.runs_no_test(text) is False, f'runs something: {text!r}')
    wrong = [f.name for f in sorted((ROOT / 'tests').glob('test_*.py')) if cc.runs_no_test(f.read_text())]
    expect(wrong == [], f'no test file of this repo is taken for one that runs nothing: {wrong}')


def test_a_copied_or_renamed_test_is_repeated_whatever_git_is_set_to():
    body = ''.join(f'x{i} = {i}\n' for i in range(40))
    for setting in ('copies', 'true', 'false'):
        S = Scratch(); git(S.r, 'checkout', '-q', 'main'); S.commit({'tests/test_a.py': body, 'tests/test_r.py': body + 'y = 0\n' * 30}); git(S.r, 'push', '-q', 'origin', 'main')
        git(S.r, 'checkout', '-q', '-b', 'q'); git(S.r, 'config', 'diff.renames', setting); git(S.r, 'mv', 'tests/test_r.py', 'tests/test_z.py'); git(S.r, 'rm', '-q', 'tests/test_mod.py') if (S.r / 'tests/test_mod.py').exists() else None
        c = S.commit({'tests/test_b.py': body + 'raise SystemExit(1)\n', 'tests/test_a.py': body + 'pass\n'})
        with patched(cc, ROOT=S.r): files = g.diff_files(g.base_of(c), c)
        expect(sorted(files) == ['tests/test_a.py', 'tests/test_b.py', 'tests/test_z.py'], f'diff.renames={setting}: a copy, a change and a rename are all listed, a deleted name is not: {files}')


def test_fewer_runs_than_recorded_is_never_a_pass():
    """B2, B4: a job that says it is fine but ran a file 4 times, or holds a step that was cut"""
    H = Hub(**{'repeat-1of2': dict(mod(4), ok=True), 'repeat-2of2': dict(steps=ten('tests/test_new.py'), ok=True)}); code, out = H.gate()
    expect(code == 2 and 'd  NO VERDICT' in out and 'NO VERDICT tests/test_mod.py: 4 runs' in out, f'4 green runs of 10, and nothing else said: no verdict, never PASS: {code} {out}')
    cut = dict(name='a', ok=False, rc=None, cut=True, none="stopped at the job's deadline")
    x = cc.outcome('COMPLETED', dict(ok=True, error=None, steps=[cut]), None)
    expect(x.state == 'NONE', f'a result that says ok and holds a step with no answer is no verdict, never PASS: {x.state}')


def test_a_job_that_exists_is_never_priced_again():
    """a price rise after the launch: the jobs that exist are read, not refused (they cost nothing more)"""
    sha = 'a' * 40; j = dict(check='repeat-1of1', key='k', mode='repeat', flavor='cpu-upgrade', timeout=3600, part={}, key_part={}, image='i', boot='b', round=0)
    have = dict(items=[f'{sha[:12]}:repeat-1of1'], key='k', job_id='j1', price_h=0.03)
    api = types.SimpleNamespace(list_jobs_hardware=lambda: [types.SimpleNamespace(name='cpu-upgrade', unit_label='minute', unit_cost_usd=0.03)])
    ctx = dict(sha=sha, recs={}, refused={}, branch='b', url='u', source='S', jobs={}, failed={}); got = []
    with patched(paidjob, records=lambda *a: [have]), patched(cc, launch_job=lambda api, o, *a, **k: got.append(a) or dict(tag='t')):
        expect(g.price_now(api, ctx, j) == (0.03, 0), 'the price of its record, and no estimate of its own')
        why = g.launch(api, ctx, 'd', [j])
        expect(why is None and len(got) == 1, f'worst case at today\'s price is $1.80, over the part cap, and the job exists: it is read: {why}')
    ctx.update(recs={}, refused={})
    with patched(paidjob, records=lambda *a: [dict(have, job_id=None)]):
        expect('over the $0.50 a part may cost' in fx.refused(g.launch, api, ctx, 'd', [j]), 'a record with no job is no job: priced and refused')
    with patched(cc, price_min=lambda api, flavor: None): expect(fx.refused(g.afford, api, 'd', [j]) == '', 'a flavor with no price is left to price_now, and no error here')


def test_each_bad_answer_fails_the_commit():
    """the sweep dropped 'SLOW' from the gate's list of failing answers and nothing noticed"""
    f = 'tests/test_mod.py'
    for word, runs in (('SLOW', steps(f, [True] * 9 + [False], rcs=[0] * 9 + [None])), ('FLAKY', steps(f, [True] * 9 + [False])), ('FAILS', steps(f, [False] * 10))):
        H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=runs)})); code, out = H.gate()
        expect(code == 1 and f'd  FAIL' in out and f'{word} {f}' in out, f'{word}: the commit fails: {code} {out}')


def test_a_second_commit_is_planned_beside_the_first():
    H = Hub(**GOOD); H.gate(); H.S.commit({'docs/next.md': 'n\n'}); git(H.S.r, 'push', '-q', 'origin', 'work'); H.sha = git(H.S.r, 'rev-parse', 'HEAD'); code, out = H.gate()
    with H.on(): kept = sorted(p.name for p in g.record_of(H.sha).parent.iterdir())
    expect(code == 0 and len(kept) == 2, f'the folder of run records is there already: {code} {kept} {out}')


def test_only_this_jobs_own_record_counts_as_existing():
    sha = 'a' * 40; j = dict(check='repeat-1of1', key='k'); ctx = dict(sha=sha)
    good = dict(items=[f'{sha[:12]}:repeat-1of1'], key='k', job_id='j1', price_h=0.03)
    for change, n in (({}, 1), (dict(items=[f'{sha[:12]}:repeat-2of2']), 0), (dict(items=['b' * 12 + ':repeat-1of1']), 0), (dict(key='other'), 0), (dict(job_id=None), 0), (dict(price_h=None), 0)):
        with patched(paidjob, records=lambda *a: [dict(good, **change)]): expect(len(g.existing(ctx, j)) == n, f'record with {change or "nothing changed"}: {n} expected')


def test_the_suite_jobs_record_part_and_key_part_in_place():
    S = Scratch(); H = Hub(S, **GOOD); part_, key_part = dict(shard=1), dict(shard=1, shard_job='suite-1of8')
    with H.on(), patched(cc, shard_jobs=lambda sha, shards=0: [dict(check='suite-1of8', part=part_, key_part=key_part, mode='suite')]), contextlib.redirect_stdout(io.StringIO()):
        g.main([H.sha, '--wait', '0'], api=H.api); j = g.read_record(H.sha)['jobs']['a'][0]
        want = paidjob.key_of(cc.KIND, H.sha, 'suite-1of8', key_part, j['image'], 'SOURCE', cc.BOOT)
    expect((j['part'], j['key_part'], j['key']) == (part_, key_part, want), f'what the job is sent, and what its key is made from: {j}')


def test_again_with_no_job_at_all_launches_nothing():
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'q'); c = S.commit({'tests/test_only.py': 'def test_a():\n    assert 0\n'}); git(S.r, 'push', '-q', 'origin', 'q')
    H = Hub(S); H.sha = c; code, out = H.gate('--again')
    expect(code == 1 and 'NOTHING RAN' in out and H.asked == [], f'{code} {out}')


def test_a_job_on_the_hub_is_running_only_under_its_own_label():
    rec = dict(tag='mine', items=['a' * 12 + ':repeat-1of1'], state='open', stage=None, job_id=None, launching='x')
    other = types.SimpleNamespace(id='o')
    for have, want in ((True, 1), (False, 0)):
        api = types.SimpleNamespace(list_jobs=lambda labels=None: [other] if labels is None or (have and labels == {'ys_run': 'mine'}) else [])
        with patched(paidjob, records=lambda *a: [rec]): got = g.live(api, 'a' * 40, 'repeat-')
        expect(len(got) == want, f'a launch with no reply, listed={have}: {got}')


def test_what_the_report_and_gate_json_hold():
    H = Hub(**dict(GOOD, **{'repeat-1of2': mod(4)})); code, out = H.gate()
    expect(code == 2 and 'cannot be read yet' not in out, f'a plain NO VERDICT says nothing about a result still to be read: {out}')
    d = json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text())
    expect(d['commit'] == H.sha and d['base'] == H.S.main and all({'est_usd', 'actual_usd', 'jobs'} <= set(p) for p in d['parts']) and [p['est_usd'] for p in d['parts']] == [0.012, 0.004] and [p['actual_usd'] for p in d['parts']] == [0.004, 0.001],
           f'gate.json names the commit, its base and each part\'s money: {d}')
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'pages'); c = S.commit({'docs/c.md': 'c\n'}); git(S.r, 'push', '-q', 'origin', 'pages'); H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 0 and '\n  d  PASS' in out, f'the line of a part with nothing to do is part d\'s: {out}')


def test_an_error_inside_a_part_is_that_parts_line():
    def boom(api, o, ctx): raise ValueError('first\nsecond')
    with patched(g, live=lambda *a: []): p = g.run_part('d', 'repeat-', boom, None, None, dict(sha='a' * 40))
    expect((p['part'], p['state']) == ('d', 'NO VERDICT') and p['detail'].startswith('ValueError: first / second') and '\n' not in p['detail'], f'{p}')
    def part_x(api, o, ctx): raise cc.NoVerdict('REFUSED: no')
    with patched(g, live=lambda *a: []): p = g.run_part('a', 'suite-', part_x, None, None, dict(sha='a' * 40))
    expect((p['part'], p['what'], p['state'], p['detail']) == ('a', 'x', 'NO VERDICT', 'REFUSED: no'), f'{p}')
    expect(p['pending'] is False and g.part('a', 'x', 'NO VERDICT', 'y')['pending'] is False, f'a part that failed by itself waits for no result: {p}')


def test_without_wait_the_gate_polls_for_480_seconds():
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'running'})); now = [1000.0]; slept = []
    def sleep(s): slept.append(s); now[0] += s
    with H.on(), patched(g, POLL=45), patched(g.time, time=lambda: now[0], sleep=sleep), contextlib.redirect_stdout(io.StringIO()): code = g.main([H.sha], api=H.api)
    expect(code == 3 and sum(slept) == 480, f'{code} {sum(slept)}')


def test_every_job_is_asked_about_on_the_hub_given_also_after_again():
    H = Hub(**dict(GOOD, **{'repeat-1of2': 'broken', 'repeat-r1-1of1': mod()})); seen = []; H.gate()
    def wait(api, rec, seconds): seen.append((api is H.api, rec['tag'])); return rec
    with patched(H, wait=wait): code, out = H.gate('--again')
    expect(code == 0 and all(a for a, _ in seen) and any('-r1-' in t for _, t in seen), f'{code} {seen} {out}')


def test_the_one_file_too_slow_to_repeat_is_named_and_no_other():
    """tests/test_cloud_states.py takes 991 s a run on the job's machine: ten runs fit no job. The suite runs it; part d says on its line that it did not repeat it."""
    expect(g.NOT_REPEATED == ('tests/test_cloud_states.py',), f'the list is written out here: a file is added to it only on purpose: {g.NOT_REPEATED}')
    S = Scratch(); git(S.r, 'checkout', '-q', 'work'); c = S.commit({'tests/test_cloud_states.py': 'print("s")\n'}); git(S.r, 'push', '-q', 'origin', 'work')
    H = Hub(S, **GOOD); H.sha = c; code, out = H.gate()
    sent = [f for a in H.asked for f in a['part']['files']]
    expect(code == 0 and sorted(sent) == ['tests/test_mod.py', 'tests/test_new.py'] and 'NOT COVERED (changed, not repeated): tests/test_cloud_states.py' in out, f'named, not repeated, the others are: {code} {sent} {out}')
    S = Scratch(); git(S.r, 'checkout', '-q', 'main'); git(S.r, 'checkout', '-q', '-b', 'q'); c = S.commit({'tests/test_cloud_states.py': 'print("s")\n'}); git(S.r, 'push', '-q', 'origin', 'q')
    H = Hub(S); H.sha = c; code, out = H.gate()
    expect(code == 0 and H.asked == [] and 'NOT COVERED (changed, not repeated): tests/test_cloud_states.py' in out, f'the only changed test: nothing to repeat, and it says so: {code} {out}')


def test_a_resolved_launch_that_never_happened_is_launched():
    key = paidjob.key_of(cc.KIND, 's', 'c', {}, 'i', 'src', cc.BOOT); rec = dict(tag='a', key=key, state='open', stage=None, created='2026-12-25T10:00:00Z')
    def resolve(api, r): return dict(r, state='closed', stage='NEVER_LAUNCHED')
    seen = []
    def start(*a, **k): seen.append(1); return dict(adopted=True)
    with patched(paidjob, records=lambda *a: [rec], locked=contextlib.nullcontext, resolve=resolve, start=start), patched(sys, modules=dict(sys.modules, huggingface_hub=types.SimpleNamespace(get_token=lambda: 't'))):
        cc.launch_job(types.SimpleNamespace(list_jobs=lambda labels=None: []), types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u')
    expect(seen == [1], 'a record that turns out to have made no job does not stand for one')


def test_the_suite_jobs_are_the_recorded_ones():
    H = Hub(**GOOD); planned = []
    with H.on(), patched(cc, shard_jobs=lambda sha, shards=0: planned.append(shards) or [dict(check='suite-1of8', part={}, key_part={}, mode='suite')]), contextlib.redirect_stdout(io.StringIO()):
        g.main([H.sha, '--wait', '0'], api=H.api); first = H.suite_o.jobs; g.main([H.sha, '--wait', '0'], api=H.api)
        rec = json.loads(g.record_of(H.sha).read_text())
    expect(planned == [10] and first == H.suite_o.jobs == rec['jobs']['a'] and first[0]['key'] and first[0]['timeout'] == 2700, f'the suite\'s jobs are planned once, 10 of them, recorded and handed to it: {planned} {first}')
    n = []; real = g.repeat_jobs
    H = Hub(**GOOD)
    with patched(g, repeat_jobs=lambda *a: n.append(1) or real(*a)): H.gate(); H.gate()
    expect(len(n) == 1, f'the repeat jobs are planned once: {len(n)}')


def test_the_launcher_uses_what_was_recorded():
    """the suite's launcher and cloud_checks.launch_job: the recorded jobs, timeout, image, key and boot line, not today's"""
    used = []; S = Scratch()
    def launch(*a, **k): used.append((a[4], a[8], a[12], k['key'], k['boot'])); return {}
    split = dict(cmd='c', setup=[], shards=3)
    o = lambda **kv: types.SimpleNamespace(shards=0, timeout=0, flavor='cpu-upgrade', source='S', **kv)
    with patched(cc, ci_plan=lambda sha: ([], ['x'], split), launch_job=launch, cost_of=lambda *a: (1, 0.001, 0.01), files_at=lambda sha: ['a', 'b']), contextlib.redirect_stdout(io.StringIO()) as buf:
        cc.launch_shards(None, o(jobs=[dict(check='one', part={}, key_part={}, mode='suite', timeout=77, image='IMG', key='K', boot='B'), dict(check='two', part={}, key_part={}, mode='shard')]), S.sha, 'work', 'u')
    expect(used == [('one', 'IMG', 77, 'K', 'B'), ('two', cc.CI_IMAGE, 77, None, None)], f'the recorded jobs: {used}')
    expect(f'suite of {S.sha[:12]}: 2 test files, CI\'s other steps in 1 job and the tests in 1' in buf.getvalue(), f'the launcher says what it is about to run: {buf.getvalue()}')
    ran = []
    def start(api, create=None, **k): create('tag', {}); return dict(adopted=True)
    api = types.SimpleNamespace(list_jobs=lambda labels=None: [], run_job=lambda **k: ran.append(k['command']))
    with patched(paidjob, records=lambda *a: [], locked=contextlib.nullcontext, start=start), patched(sys, modules=dict(sys.modules, huggingface_hub=types.SimpleNamespace(get_token=lambda: 't'))):
        for boot in ('RECORDED BOOT', None):
            cc.launch_job(api, types.SimpleNamespace(again=False, flavor='f'), 's', 'repo-checks', 'c', {}, {}, 'repeat', 'i', 'src', 1, 0, 60, 'b', 'u', key='k', boot=boot)
    expect([c[2] for c in ran] == ['RECORDED BOOT', cc.BOOT], f'the job starts with the recorded boot line: {[c[2][:20] for c in ran]}')


def test_what_is_a_failed_suite():
    def code(**kv):
        res = dict(dict(ok=False, seconds=1, steps=[], shard='', durations={}), **kv)
        with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=lambda *a: [({'tag': 't'}, 'suite-1of1')], wait=lambda a, r, s: r, collect=lambda *a: (res, pathlib.Path('.')),
                     report=lambda *a: 0, files_at=lambda s: [], ROOT=tmp('ys_gate_suite_')), patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
            return cc.suite_in_shards(None, types.SimpleNamespace(commit='HEAD', wait=0))
    ok = [dict(name='s', ok=True, failing=[], seconds=1)]
    expect(code(error='x', steps=ok) == 2, 'a shard that broke with no red step has no verdict')
    expect(code(error='x', steps=None) == 2, 'also with no step list at all')
    expect(code() == 2, 'a shard that is not ok and names no red test has no verdict')
    red = [dict(name='s', ok=False, failing=[], seconds=1)]
    expect(code(error='x', steps=red, ok=True) == 1, 'a red step is a red test, whatever else the result says')


def test_an_unreadable_record_and_the_lock():
    H = Hub(**GOOD); H.gate()
    with H.on(): rec = g.record_of(H.sha)
    rec.unlink(); rec.mkdir(); code, out = H.gate()
    expect(code == 2 and 'damaged' in out and 'launched nothing' not in out, f'a record that cannot be read at all is damaged, in words that claim nothing about launches: {code} {out}')
    inside, wrote = [], []
    @contextlib.contextmanager
    def lock():
        inside.append(1)
        try: yield
        finally: inside.pop()
    real = paidjob.atomic
    with patched(paidjob, locked=lock, atomic=lambda f, text: wrote.append(bool(inside)) or real(f, text)): H = Hub(**GOOD); code, out = H.gate()
    expect(code == 0 and wrote and all(wrote), f'the record is read and written under the paid-job lock: {wrote}')


def test_the_first_failure_is_the_one_kept():
    H = Hub(**GOOD); words = ['FIRST', 'SECOND']
    def suite(api, o): print(f'SUITE FAIL: {words.pop(0)}'); return 1
    with patched(H, suite_in_shards=suite): first = H.gate()[1]; code, out = H.gate()
    expect('SUITE FAIL: FIRST' in first and 'an earlier run' not in first and code == 1 and 'full test suite: SUITE FAIL: FIRST' in out, f'a red run stays red: the first red line stands: {out}')
    H.suite = 3; code, out = H.gate()
    expect(code == 3 and 'a  RUNNING' in out, f'a suite that is running again is running, also after a red run: {code} {out}')


def test_the_suite_is_paid_again_only_when_asked_and_broken():
    broke, pending = cc.outcome('ERROR', None, []), cc.outcome('COMPLETED', cc.UNFETCHED, None)
    for seen, flag, want in ((broke, (), [False]), (pending, ('--again',), [False]), (None, ('--again',), [False]), (broke, ('--again',), [False, True])):
        H = Hub(**GOOD); asked = []
        def suite(api, o):
            asked.append(o.again); o.outcomes.update({'suite-1of8': seen} if seen else {}); print('SUITE NO VERDICT: x'); return 2
        with patched(H, suite_in_shards=suite): H.gate(*flag)
        expect(asked == want, f'{seen and seen.state} {flag}: asked {asked}')


def test_a_refusal_keeps_its_reason_over_polls():
    H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'running'})); seen = []
    def wait(api, rec, seconds):
        seen.append(1)
        if len(seen) > 2: H.results['repeat-1of2'] = GOOD['repeat-1of2']
        return Ledgered.wait(H, api, rec, seconds)
    buf = io.StringIO()
    with patched(H, wait=wait), H.on(), contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '5'], api=object())
    expect(code == 2 and 'used up' in buf.getvalue(), f'the reason of a refusal is still said at a later poll: {code} {buf.getvalue()}')


def test_again_after_a_refusal_or_with_nothing_left():
    H = Ledgered(refuse='repeat-2of2', **dict(GOOD, **{'repeat-1of2': 'broken'})); code, out = H.gate('--again')
    expect(code == 2 and later(H) == [], f'no second try while a job of the first one is refused: {later(H)}')
    H.refuse = None; H.asked.clear(); H.gate()
    expect(later(H) == [], f'and none is written into the record for a later run to pay: {later(H)}')
    H = again_hub(**dict(GOOD, **{'repeat-1of2': 'broken', 'repeat-r1-1of1': 'broken', 'repeat-r2-1of1': 'broken'}))
    for _ in range(3): H.gate('--again')
    code, out = H.gate('--again')
    expect(code == 0 and 'NO VERDICT after' not in out, f'after the third try answered there is nothing left to say: {code} {out}')


def test_a_second_try_that_cannot_be_paid_leaves_no_job():
    H = again_hub(**dict(GOOD, **{'repeat-1of2': 'broken'})); H.gate(); H.price = 0.02; code, out = H.gate('--again')
    expect(code == 2 and 'worst case' in out and later(H) == [], f'refused: {code} {out}')
    H.price = 0.0005; H.asked.clear(); H.gate()
    expect(later(H) == [], f'and nothing of it is in the record for a later run to pay: {later(H)}')


def test_two_runs_add_the_same_second_try_once():
    H = again_hub(**dict(GOOD, **{'repeat-1of2': 'broken'})); H.gate(); real = g.afford; done = []
    def afford(api, letter, jobs):
        real(api, letter, jobs)
        if jobs and jobs[0]['round'] and not done:
            done.append(1)
            with paidjob.locked():      # another run adds the same try first
                plan = json.loads(g.record_of(H.sha).read_text()); plan['jobs']['d'].extend(jobs); g.record_of(H.sha).write_text(json.dumps(plan))
    with patched(g, afford=afford): H.gate('--again')
    with H.on(): names = [j['check'] for j in json.loads(g.record_of(H.sha).read_text())['jobs']['d']]
    expect(names == ['repeat-1of2', 'repeat-2of2', 'repeat-r1-1of1'], f'each job once in the record: {names}')


def test_a_refused_second_try_keeps_a_job_that_may_exist():
    H = Ledgered(**dict(GOOD, **{'repeat-1of2': 'broken'})); H.gate(); H.lost = 'repeat-r1-1of1'; H.gate('--again')
    def stop(api, o, sha, video, check, *a, **k):
        if check == 'repeat-r1-1of1': raise paidjob.Stop('STOPPED: a human must look')
        return Ledgered.launch_job(H, api, o, sha, video, check, *a, **k)
    with patched(H, launch_job=stop): H.gate()
    with H.on(): names = [j['check'] for j in json.loads(g.record_of(H.sha).read_text())['jobs']['d']]
    expect('repeat-r1-1of1' in names, f'lost reply: a second try with a record stays in the run record: {names}')


def test_the_answer_of_a_file_over_tries():
    job = lambda c: dict(check=c, part=dict(files=['t']))
    good = dict(steps=ten('t')); bad = dict(steps=steps('t', [True] * 9 + [False])); few = dict(steps=ten('t')[:3])
    R = lambda **res: g.file_results(['t'], [job(c) for c in res], {c: types.SimpleNamespace(result=r) for c, r in res.items()}, {}, 10)[0][0]
    expect((R(a=good, b=bad), R(a=bad, b=good), R(a=few, b=good), R(a=good, b=few), R(a=few, b={})) == ('FLAKY', 'FLAKY', 'ok', 'ok', 'NO VERDICT'),
           f'a failure in any try, else ten green in one try, else the last: {(R(a=good, b=bad), R(a=bad, b=good), R(a=few, b=good), R(a=good, b=few), R(a=few, b={}))}')


def test_small_things_the_report_says():
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(steps=None, error='RuntimeError: apt')})); code, out = H.gate()
    expect(code == 2 and 'repeat-1of2: RuntimeError: apt' in out and 'TypeError' not in out, f'a broken job with no step list says why it broke: {code} {out}')
    expect(g.POLL == 45, 'a poll is 45 s')
    expect(g.some(['a', 'b', 'c'], 2) == 'a; b; and 1 more' and g.some(['a', 'b'], 2) == 'a; b', 'a long list says how many more')
    H = Hub(**dict(GOOD, **{'repeat-1of2': dict(mod(), seconds=None)})); code, out = H.gate()
    expect(code == 0 and '2 new or changed test files x10: all 2 files' in out and 'NO VERDICT: once' not in out, f'a result with no time; the part says what it is; no hint on a PASS: {code} {out}')
    S = Scratch(); c = S.commit({'tests/test_x.sh': 'exit 0\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Hub(S, **GOOD); H.sha = c; code, out = H.gate()
    expect(code == 0 and 'x10: NOT COVERED (changed, not repeated): tests/test_x.sh' in out, f'nothing empty before the note: {out}')


def test_the_waits_between_polls():
    def run(clock, wait):
        H = Hub(**dict(GOOD, **{'repeat-2of2': 'running'})); slept = []; now = [0.0]
        def time_():
            if clock: return clock.pop(0) if len(clock) > 1 else clock[0]
            return now[0]
        def sleep(s):
            slept.append(s); now[0] += s
            if len(slept) > 20: raise RuntimeError('polls without end')
        with H.on(), patched(g, POLL=45, time=types.SimpleNamespace(time=time_, sleep=sleep)), contextlib.redirect_stdout(io.StringIO()): code = g.main([H.sha, '--wait', str(wait)], api=object())
        return code, slept
    expect(run([], 100) == (3, [45, 45, 10]), f'a poll every POLL seconds, the last one when the wait ends: {run([], 100)}')
    got = run([0.0, 99.0, 101.0, 200.0], 100)
    expect(got == (3, [0.1]), f'a wait that ran out between two readings of the clock still sleeps a moment: {got}')


if __name__ == '__main__': fx.main(globals(), 'cloud gate (ten runs, one verdict, the record, limits, --again)')
