"""Tables for what review pass 3 found (core_attack3a, 3b; 26 Dec 2026): a red is the verdict whatever else goes wrong, a job that exists is read before anything is priced, a job
with no result and no end line proves nothing, and what a test file really ran is counted in the job. NOTHING IS LAUNCHED AND NOTHING IS SPENT: the hub is stood in for.
Run: python3 tests/test_cloud_proof.py"""
import contextlib, importlib.util, io, itertools, json, os, pathlib, sys, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import ROOT, NOHUB, expect, git, patched
import cloud_checks as cc, cloud_gate as g, paidjob
from test_cloud_gate import Hub, Scratch, steps, ten

CHECKS = ('repeat-1of2', 'repeat-2of2')


def good(): return {'repeat-1of2': dict(steps=ten('tests/test_mod.py')), 'repeat-2of2': dict(steps=ten('tests/test_new.py'))}


def red(): return dict(steps=steps('tests/test_mod.py', [False] * 10))


class Recorded(Hub):
    """a hub whose launches leave REAL paid-job records (in a scratch folder), as paidjob's do; result 'silent': no result and no end line in the log"""
    def __init__(self, **results):
        super().__init__(**results); self.state = fx.tmp('ys_gate_'); self.listed = []
        self.api = types.SimpleNamespace(list_jobs=lambda labels=None: [], fetch_job_logs=lambda job_id: ['x'],
                                         inspect_job=lambda job_id: types.SimpleNamespace(status=types.SimpleNamespace(stage='ERROR', message='Job failed with exit code 137')))

    def launch_job(self, api, o, sha, video, check, *a, key=None, **k):
        have = [r for r in paidjob.records() if r['key'] == key and r['items'] == [f'{sha[:12]}:{check}']]
        if have and not o.again: return have[-1]
        price_h, est, timeout = a[5], a[6], a[7]      # part, key_part, mode, image, source come first
        super().launch_job(api, o, sha, video, check, *a, key=key, **k)
        tag = f'run-{check}' + (f'-{len(have)}' if have else '')
        rec = dict(tag=tag, key=key, kind=cc.KIND, video=video, items=[f'{sha[:12]}:{check}'], flavor=o.flavor, price_h=price_h, timeout=timeout, est=est, worst=round(timeout / 3600 * price_h, 4),
                   created='2026-12-26T00:00:00Z', state='closed', actual_written=True, actual_usd=0.001, job_id='job-' + check, stage='COMPLETED')
        paidjob.save(rec); return rec

    def wait(self, api, rec, seconds):
        check = rec['items'][0].partition(':')[2]
        return None if self.results.get(check) == 'running' else paidjob.find(tag=rec['tag'])

    def collect(self, api, rec, check, sha):
        r = self.results.get(check)
        if r == 'silent': raise cc.Lost(f"run {rec['tag']} left no result.", ['x'], None)
        return super().collect(api, rec, check, sha)

    @contextlib.contextmanager
    def on(self):
        real = paidjob.records
        with patched(paidjob, state_dir=lambda: self.state):
            with super().on(), patched(paidjob, records=real): yield


def test_a_known_red_is_the_verdict_whatever_else_goes_wrong():
    """3b-B2: {red in the record, red found in this call, none} x {what goes wrong} x {plain, --again}"""
    def boom(*a, **k): raise OSError('hub down')
    def refuse(*a, **k): raise paidjob.Stop('REFUSED: the test line is used up.')
    def suite_raises(H, seen_red):
        def suite(api, o):
            if seen_red: o.outcomes['suite-2of8'] = cc.outcome('ERROR', None, ['YS-RED t ["tests/test_a.py", 1, ["boom"]]'], 't')
            raise OSError('hub down')
        return patched(H, suite_in_shards=suite)
    wrongs = {'nothing': lambda H, r: contextlib.nullcontext(), 'part a raises': suite_raises, 'part d raises': lambda H, r: patched(g, unrepeated=boom),
              'refused': lambda H, r: patched(H, launch_job=refuse, suite_in_shards=refuse), 'hub error polling': lambda H, r: patched(H, wait=boom),
              'the plan cannot be read': lambda H, r: patched(g, plan_of=boom), 'the commit cannot be checked at origin': lambda H, r: patched(cc, pushed_commit=boom),
              'the report breaks': lambda H, r: patched(g, money=boom)}
    for (wrong, make), where, flag in itertools.product(wrongs.items(), ('record', 'call', 'none'), ((), ('--again',))):
        if where == 'call' and wrong in ('the plan cannot be read', 'the commit cannot be checked at origin', 'refused', 'hub error polling'): continue      # these calls see no result
        H = Recorded(**good()); name = f'red in {where}, {wrong}, {flag or "plain"}'
        if where == 'record':
            H.results['repeat-1of2'] = red(); H.gate(); H.results.update(good())
        in_suite = where == 'call' and wrong != 'part a raises'
        if where == 'call' and not in_suite: H.results['repeat-1of2'] = red()
        if in_suite:
            def suite(api, o): o.outcomes['suite-2of8'] = cc.outcome('ERROR', None, ['YS-RED t ["tests/test_a.py", 1, ["boom"]]'], 't'); print('SUITE FAIL: x'); return 1
            H.suite_in_shards = suite
        with make(H, where == 'call' and wrong == 'part a raises'), H.on():
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf): code = g.main([H.sha, '--wait', '0', *flag], api=H.api)
        out = buf.getvalue()
        if where == 'none': expect(code != 1 and 'CLOUD GATE FAIL' not in out and (code == 0) == (wrong == 'nothing'), f'{name}: exit {code}: {out[-500:]}')
        else: expect(code == 1 and 'CLOUD GATE FAIL' in out, f'{name}: exit {code}, not FAIL: {out[-700:]}')


def test_a_red_is_kept_when_one_job_of_the_same_part_cannot_be_asked():
    for broken in CHECKS:
        other = [c for c in CHECKS if c != broken][0]; H = Recorded(**good())
        H.results[other] = dict(steps=steps('tests/test_mod.py' if other == CHECKS[0] else 'tests/test_new.py', [False] * 10))
        real = H.wait
        def wait(api, rec, seconds):
            if rec['items'][0].endswith(broken): raise OSError('hub down')
            return real(api, rec, seconds)
        H.wait = wait; code, out = H.gate()
        expect(code == 1 and 'FAILS tests/' in out, f'{broken} cannot be asked, the other is red: {code} {out[-600:]}')


def test_jobs_that_exist_are_read_before_anything_is_priced():
    """3a-A1, A4: {all, some, none} of the jobs exist x {price as before, risen past the cap}: the existing are read at no price check; only the rest is priced and capped"""
    jobs = [dict(check=f'c{i}', key=f'k{i}', mode='repeat', timeout=3600) for i in range(7)]
    for have, price in itertools.product((7, 3, 0), (0.0005, 0.008, 0.03)):
        records = [dict(key=f'k{i}', job_id=f'j{i}', price_h=0.03, worst=0.03, est=0.004) for i in range(have)]; got = []
        api = types.SimpleNamespace(list_jobs=lambda labels=None: [], list_jobs_hardware=lambda: [types.SimpleNamespace(name='cpu-upgrade', unit_label='minute', unit_cost_usd=price)])
        with patched(paidjob, records=lambda *a: records):
            out, why, no = cc.launch_jobs(api, 'cpu-upgrade', jobs, lambda j, p, e: got.append((j['check'], p)) or j['check'], 'repeat jobs')
        new = 7 - have; over = bool(new) and have * 0.03 + new * 60 * price > 0.50
        expect([c for c, _ in got[:have]] == [f'c{i}' for i in range(have)] and all(p == 0.03 for _, p in got[:have]), f'{have} exist, price {price}: all of them are adopted first, at their own price: {got}')
        expect(len(out) == (have if over else 7) and no == over and bool(why) == over, f'{have} exist, price {price}: refused {over}: {len(out)} {why}')
        if over: expect(('None of them was launched' in why) == (have == 0) if price < 0.03 else 'was not launched' in why, f'the refusal says what was launched: {why}')
        if over and have and price < 0.03: expect(f'{new} of them were not launched; the {have} that exist are read' in why, f'the refusal says what was launched: {why}')


def test_a_price_rise_hides_no_result():
    """3a-A1 through the gate: every job exists, the price is now past the cap: PASS; a red one: FAIL"""
    for results, want in ((good(), 0), (dict(good(), **{'repeat-1of2': red()}), 1)):
        H = Recorded(**dict(results, **{'repeat-2of2': 'running'})); H.gate(); H.results.update({'repeat-2of2': good()['repeat-2of2']}); H.price = 0.03; H.asked.clear()
        code, out = H.gate()
        expect(code == want and 'REFUSED' not in out and H.asked == [], f'price rose after the launch: {code} want {want}: {out[-500:]}')


def test_the_launch_price_is_the_hubs():
    """3a-A3"""
    H = Recorded(**good()); asked = []
    api = types.SimpleNamespace(list_jobs=lambda labels=None: [], list_jobs_hardware=lambda: [types.SimpleNamespace(name='cpu-upgrade', unit_label='minute', unit_cost_usd=0.001)])
    with patched(paidjob, records=lambda *a: []):
        cc.launch_jobs(api, 'cpu-upgrade', [dict(check='c', key='k', mode='repeat', timeout=3600)], lambda j, p, e: asked.append((p, e)), 'jobs')
    expect(asked == [(0.06, round(cc.EXPECTED_MIN['repeat'] * 0.001, 4))], f'the hub\'s price, not the table\'s: {asked}')


def test_a_refused_second_try_is_never_launched_by_a_plain_run():
    """3b-B3: --again refused by the cap: the new jobs leave the record; a later plain run at a low price pays for nothing"""
    H = Recorded(**dict(good(), **{'repeat-1of2': 'broken'})); H.gate(); H.price = 0.03; H.asked.clear(); code, out = H.gate('--again')
    expect(code == 2 and H.asked == [] and 'over the $0.50' in out, f'refused: {code} {out[-500:]}')
    H.price = 0.0005; code, out = H.gate()
    expect(H.asked == [], f'a plain run pays nothing for the refused try: {[a["check"] for a in H.asked]}')


def test_of_two_first_runs_one_record_wins():
    """3b-B4: the second first run must not write over the first one's record, with the red in it"""
    S = Scratch()
    with patched(cc, ROOT=S.r, job_source=lambda: 'SOURCE', ci_plan=lambda sha: ([], [], None)):
        first = g.plan_of(S.sha); f = g.record_of(S.sha); d = json.loads(f.read_text()); d['failed'] = dict(d={'t': ['RED', 'RED t']}); f.write_text(json.dumps(d))
        real = pathlib.Path.exists
        with patched(pathlib.Path, exists=lambda p: False if p == f else real(p)):      # this run looked before the other one had written
            second = g.plan_of(S.sha)
    expect(second['failed'] == d['failed'] and first['base'] == second['base'], f'one wins: {second["failed"]}')


def test_unproven_stands_until_it_is_accepted_in_words():
    """3a-A2, A6: no result and no end line. --again alone never replaces it, however often and however late; --accept-lost records the word, then --again runs it again"""
    for log in ('cut', 'no log'):
        H = Recorded(**dict(good(), **{'repeat-1of2': 'silent'})); H.results['repeat-r1-1of1'] = dict(steps=ten('tests/test_mod.py'))
        for flag in ((), ('--again',), ('--again',)):
            code, out = H.gate(*flag)
            expect(code == 2 and 'UNPROVEN' in out and '--accept-lost run-repeat-1of2' in out, f'{log} {flag}: {code} {out[-500:]}')
        expect([a['check'] for a in H.asked if '-r' in a['check']] == [], f'{log}: nothing replaced it: {[a["check"] for a in H.asked]}')
        code, out = H.gate('--accept-lost', 'run-repeat-2of2', 'why'); expect(code == 2 and 'not unproven' in out, f'a green run cannot be accepted as lost: {out[-300:]}')
        code, out = H.gate('--accept-lost', 'run-repeat-1of2', 'the machine died')
        line = 'ACCEPTED AS LOST: run run-repeat-1of2 (repeat-1of2), hub stage ERROR, hub message \'Job failed with exit code 137\''
        expect(code == 2 and out.count(line) == 2 and 'the machine died' in out, f'printed when given and in the report: {code} {out[-800:]}')
        code, out = H.gate('--again')
        expect(code == 0 and line in out and [a['check'] for a in H.asked if '-r' in a['check']] == ['repeat-r1-1of1'], f'then --again runs it again, and the report keeps the word: {code} {out[-800:]}')
        expect(json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text())['accepted_lost'][0].startswith(line), 'and gate.json holds it')


def test_a_launch_turned_away_by_the_rate_limit_made_no_job():
    """3a-A7"""
    for code, want in ((429, True), (400, True), (402, True), (503, False), (500, False), (0, False)):
        e = OSError('x'); e.response = types.SimpleNamespace(status_code=code)
        expect(paidjob.refused(e) is want, f'HTTP {code}: refused is {want}')


def test_an_abandoned_launchs_worst_case_yields_to_the_measured_cost():
    """3a-A8"""
    worst = dict(what='r ACTUAL (UNSEEN_LAUNCH, abandoned; charged at the worst case)', est_usd='0', actual_usd='0.03')
    real = dict(what='r ACTUAL (COMPLETED, 10 min, job j)', est_usd='0', actual_usd='0.005')
    for rows, want in (([worst, real], 0.005), ([real, worst], 0.005), ([worst], 0.03), ([real, real], 0.005)):
        with patched(cc.spend_guard, ledger=lambda path: rows): got = cc.booked(['p'])[('r', 'ACTUAL')][0]
        expect(got == want, f'{[r["actual_usd"] for r in rows]}: {got}, not {want}')


def test_the_report_words():
    """3b-B6, B7: an uncovered file is not counted in the x10 figure; a refused part does not say a result cannot be read yet"""
    S = Scratch(); git(S.r, 'checkout', '-q', 'work'); c = S.commit({'tests/test_cloud_states.py': 'print(1)\n'}); git(S.r, 'push', '-q', 'origin', 'work'); H = Recorded(**good()); H.S, H.sha = S, c
    code, out = H.gate()
    expect('2 new or changed test files x10: NOT COVERED (changed, not repeated): tests/test_cloud_states.py' in out, f'two files repeated, one named: {out[-600:]}')
    H = Recorded(**good()); H.price = 0.03; code, out = H.gate()
    expect(code == 2 and 'cannot be read yet' not in out, f'a refusal is not a pending result: {out[-500:]}')


def runner():
    spec = importlib.util.spec_from_file_location('run_check', ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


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
    'plain script': 'assert 1\n', 'imports only': 'import os\n', 'runner': "def test_a(): pass\nif __name__ == '__main__': test_a()\n", 'unittest.main': T + 'unittest.main()\n',
    'globals': "def test_a(): pass\nfor n, f in list(globals().items()):\n    if n.startswith('test_'): f()\n", 'in a thread': 'import threading\ndef test_a(): pass\nt = threading.Thread(target=test_a); t.start(); t.join()\n',
    'sys.exit(0) after': 'import sys\ndef test_a(): pass\ntest_a(); sys.exit(0)\n', 'decorated': 'import functools\ndef d(f): return functools.wraps(f)(lambda: f())\n@d\ndef test_a(): pass\ntest_a()\n',
    'as a script': "import os, pickle, sys\nclass C: pass\ndef test_a():\n    assert __name__ == '__main__' and sys.argv == [__file__] and sys.path[0] == os.path.dirname(__file__)\n    pickle.dumps(C())\ntest_a()\n",
}


def test_what_a_file_ran_is_counted_in_the_job():
    """3b-B1: a fact from the run, not a guess from the text"""
    m = runner(); d = fx.tmp('ys_gate_'); (d / 'tests').mkdir(); run = m.Run(d, time.time() + 600, dict(os.environ)); run.tag = 't'
    for cases, ok in ((NOT_RUN, False), (RUN, True)):
        for name, text in cases.items():
            (d / 'tests/test_x.py').write_text(text); run.steps.clear()
            with contextlib.redirect_stdout(io.StringIO()): m.run_repeat(run, d, dict(files=['tests/test_x.py'], times=2, limit=60))
            expect([s['ok'] for s in run.steps] == [ok, ok], f'{name}: two runs, ok={ok}: {[(s["ok"], s["failing"][-2:]) for s in run.steps]}')
    (d / 'tests/test_x.py').write_text(NOT_RUN['module-level helper call']); run.steps.clear()
    with contextlib.redirect_stdout(io.StringIO()): m.run_repeat(run, d, dict(files=['tests/test_x.py'], times=10, limit=60)); m.run_tests(run, d, dict(files=['tests/test_x.py']))
    expect(not any(s['ok'] for s in run.steps) and len(run.steps) == 11, 'the tests mode counts the same way')
    end, line = g.judge_repeat('tests/test_x.py', run.steps[:10])
    expect(end == 'FAILS' and 'NOTHING RAN: never called: test_a' in line, f'the gate says why: {line}')


def test_the_end_line_is_printed_after_the_upload():
    """3a-A9: {the upload works, it fails}: the job's last line is YS-END <tag>, after the upload was tried"""
    for fails in (False, True):
        m = runner(); work = fx.tmp('ys_gate_')
        def upload(spec, w, token):
            print('UPLOADING')
            if fails: raise OSError('hub 503')
        def must(self, cmd, **k): raise RuntimeError('stop at the first setup step')
        m.upload = upload; m.Run.must = must
        os.environ['SPEC'] = json.dumps(dict(tag='T9', key='k', commit='c', check='c', image='i', mode='tests', timeout=600, work=str(work)))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try: m.main()
            except OSError: pass
        lines = buf.getvalue().strip().split('\n')
        expect(lines[-1] == 'YS-END T9' and lines.index('UPLOADING') < len(lines) - 1 and lines.count('YS-END T9') == 1, f'upload fails={fails}: {lines[-4:]}')


if __name__ == '__main__': fx.main(globals(), 'cloud gate proofs (a red stays the verdict, read before price, unproven, what ran)')
