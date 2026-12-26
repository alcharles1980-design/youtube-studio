"""What a job's end means (cloud_checks.outcome) and what the suite and the ten runs do with it. NOTHING IS LAUNCHED AND NOTHING IS SPENT: the launcher is stood in for,
collecting and judging are the real code on a stand-in hub. Run: python3 tests/test_cloud_outcome.py"""
import contextlib, csv, io, itertools, json, pathlib, sys, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect, git, patched
import cloud_checks as cc, cloud_gate as g, paidjob
from test_cloud_gate import Hub, Scratch, ten, steps


def red_line(tag, name='tests/test_mod.py #3', rc=1, say='AssertionError: the flake'): return f'YS-RED {tag} ' + json.dumps([name, rc, [say]])


class EntryNotFoundError(Exception): pass      # the hub's own name for "no such file in a dataset that was read"


class NotThere(EntryNotFoundError):
    response = types.SimpleNamespace(status_code=404)


class Real(Hub):
    """the launcher stood in for, cloud_checks' own collect, judge and suite on a stand-in hub. self.results[check]: a result dict, 'down' (the download fails for now),
    'lost' (no result file), 'running'. self.logs[check]: the job log, or an exception."""
    def __init__(self, **results):
        super().__init__(**results); self.logs = {}; self.stage = {}
        self.api = types.SimpleNamespace(list_jobs=lambda labels=None: [], fetch_job_logs=self.log)

    def log(self, job_id):
        check = job_id.removeprefix('job-'); l = self.logs.get(check, ['the upload of the result was refused', f'YS-END run-{check}'])      # by default the job reached its end line: its log is whole
        if isinstance(l, Exception): raise l
        return l

    def launch_job(self, api, o, sha, video, check, *a, **k):
        super().launch_job(api, o, sha, video, check, *a, **k)
        if o.again and check in self.after: self.results[check] = self.after[check]
        return dict(tag='run-' + check, job_id=None if check in self.no_job else 'job-' + check, state='closed', stage=self.stage.get(check, 'COMPLETED'))

    after = {}; no_job = ()

    def download(self, repo, path, repo_type=None, local_dir=None):
        _, sha, check, name = path.split('/'); r = self.results.get(check)
        if r == 'down': raise OSError('hub 503')
        if r in (None, 'lost'): raise NotThere(path)
        out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True)
        shard = dict(shard='1/1', durations={'tests/test_a.py': 1.0}) if check == 'suite-2of2' else dict(shard='', durations={})
        res = dict(dict(tag='run-' + check, commit=sha, check=check, error=None, seconds=60.0, steps=[dict(name='s', ok=True, rc=0, seconds=1.0, failing=[])], **shard), **r)
        res.setdefault('ok', not res['error'] and all(s['ok'] for s in res['steps']))
        out.write_text(json.dumps(res) if name == 'result.json' else 'log'); return str(out)

    @contextlib.contextmanager
    def on(self):
        fake = types.SimpleNamespace(hf_hub_download=self.download, snapshot_download=lambda *a, **k: None)
        jobs = [dict(check=f'suite-{i}of2', part={}, key_part={}, mode=m) for i, m in ((1, 'suite'), (2, 'shard'))]
        real = cc.collect, cc.suite_in_shards
        had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
        try:
            with super().on(), patched(cc, collect=real[0], suite_in_shards=real[1], files_at=lambda sha: ['tests/test_a.py'], shard_jobs=lambda sha, shards=0: jobs), \
                    patched(paidjob, find=lambda **k: None, done=lambda *a, **k: None): yield
        finally:
            del sys.modules['huggingface_hub']
            if had: sys.modules['huggingface_hub'] = had


def mod(): return dict(steps=ten('tests/test_mod.py'))


def good(): return {'repeat-1of2': mod(), 'repeat-2of2': dict(steps=ten('tests/test_new.py')), 'suite-1of2': {}, 'suite-2of2': {}}


def real(**bad): return Real(**dict(good(), **bad))


def again(H): return [a['check'] for a in H.asked if a['again'] or '-r' in a['check']]


def test_the_table():
    """every combination of hub stage, result, job log and run record"""
    step = lambda **kv: dict(dict(name='t', ok=True, rc=0, failing=[]), **kv)
    red, cut, killed = step(ok=False, rc=1), step(ok=False, rc=None, cut=True, none='stopped'), step(ok=False, rc=137, none='killed')
    res = lambda s, **kv: dict(dict(ok=all(x['ok'] for x in s), error=None, steps=s), **kv)
    # the result -> what it says by itself when the log shows no red test; None: there is no readable result, the log is asked
    results = {'none': (None, None), 'unreadable': (cc.UNREADABLE, None), 'unfetched': (cc.UNFETCHED, 'PENDING'), 'green': (res([step()]), 'PASS'), 'red': (res([red]), 'RED'),
               'setup failed': (res([], error='RuntimeError: apt'), 'NONE'), 'red then broke': (res([red], error='x'), 'RED'), 'cut': (res([cut]), 'NONE'), 'killed': (res([step(), killed]), 'NONE'),
               'no step, not ok': (res([], ok=False), 'NONE')}
    logs = {'unreadable': (None, 'PENDING'), 'empty': ([], 'NONE'), 'red': (['x', red_line('T')], 'RED'), 'another run\'s red': ([red_line('U')], 'NONE'),
            'an indented red line (a test\'s output)': (['  ' + red_line('T')], 'NONE'), 'ended badly': (['$ apt-get', '(exit 100)'], 'NONE'), 'stopped': (['(STOPPED after 9 s)'], 'NONE')}
    n = 0
    for stage, (rk, (r, says)), (lk, (log, by_log)), rec in itertools.product((None, 'COMPLETED', 'ERROR', 'CANCELED', 'DELETED'), results.items(), logs.items(), ((), (('t', 1, []),))):
        want = 'RED' if rec or says == 'RED' or lk == 'red' else 'RUNNING' if stage is None else says or by_log
        x = cc.outcome(stage, r, log, 'T', rec); n += 1
        expect(x.state == want, f'table: stage {stage}, result {rk}, log {lk}, record {bool(rec)}: {x.state}, not {want}')
        if lk in ('ended badly', 'stopped') and r in (None, cc.UNREADABLE) and x.state == 'NONE': expect('unclear' in x.why, f'table: a log that cannot tell says so: {x.why}')
    expect(n == 5 * 10 * 7 * 2, f'table: {n} combinations')


def test_a_result_that_cannot_be_fetched_is_never_paid_again():
    for bad in ({'repeat-1of2': 'down'}, {'suite-2of2': 'down'}, {'repeat-1of2': 'down', 'repeat-2of2': 'down', 'suite-1of2': 'down', 'suite-2of2': 'down'}):
        H = real(**bad); code, out = H.gate(); H.asked.clear(); code2, out2 = H.gate('--again')
        expect(code == code2 == 2 and again(H) == [], f'pending {sorted(bad)}: --again pays nothing: {code} {code2} {again(H)} {out2}')
        expect('without --again' in out and 'nothing is launched' in out, f'pending: the message says what to do: {out}')
        H.results.update(good()); H.asked.clear(); code, out = H.gate()
        expect(code == 0 and again(H) == [], f'pending: the next call reads it, nothing is paid: {code} {out}')
    # one broke, one cannot be fetched: only the broken one is paid
    H = real(**{'repeat-1of2': 'lost', 'repeat-2of2': 'down'}); H.gate(); H.asked.clear(); H.gate('--again')
    expect(again(H) == ['repeat-r1-1of1'], f'pending beside broken: {again(H)}')
    H = real(**{'suite-1of2': 'lost', 'suite-2of2': 'down'}); H.gate(); H.asked.clear(); H.gate('--again')
    expect(again(H) == ['suite-1of2'], f'the suite, pending beside broken: only the broken shard: {again(H)}')
    H = real(**{'suite-2of2': 'lost'}); H.logs['suite-2of2'] = OSError('log 503'); H.gate(); H.asked.clear(); code, out = H.gate('--again')
    expect(code == 2 and again(H) == [] and 'cannot be read' in out, f'no result and no log: looked at again, not paid: {again(H)} {out}')


def test_again_of_the_suite_launches_only_the_broken_shard():
    H = real(**{'suite-2of2': 'lost'}); H.after = {'suite-2of2': {}}; code, out = H.gate(); expect(code == 2, f'broken shard: {code} {out}')
    H.asked.clear(); code, out = H.gate('--again')
    expect(code == 0 and again(H) == ['suite-2of2'], f'only the broken shard is launched again, and it replaces the no-verdict: {code} {again(H)} {out}')


def test_a_red_run_seen_in_a_job_log_stays():
    """the job went red, then lost its result (upload refused, out of memory, cancelled)"""
    for check, name, say in (('repeat-1of2', 'tests/test_mod.py #3', 'AssertionError: the flake'), ('suite-2of2', 'tests/check_repo.py, shard 1/1', 'tests/test_x3.py fails (exit 1)')):
        H = real(**{check: 'lost'}); H.stage[check] = 'ERROR'; H.logs[check] = ['noise'] * 40 + [red_line('run-' + check, name, 1, say)] + ['noise'] * 40
        H.after = {check: good()[check]}
        code, out = H.gate()
        expect(code == 1 and say in out, f'{check}: a red run in the log fails the gate and is named: {code} {out}')
        for flag in (('--again',), ()):
            H.results[check] = good()[check]; H.asked.clear(); code, out = H.gate(*flag)
            expect(code == 1 and say in out and again(H) == [], f'{check}: and no {flag} or later green result takes it away: {code} {again(H)} {out}')
    H = real(**{'repeat-1of2': 'down'}); H.logs['repeat-1of2'] = [red_line('run-repeat-1of2')]; code, out = H.gate()
    H.results.update(good()); code2, out2 = H.gate()
    expect(code == code2 == 1 and 'the flake' in out2, f'red in the log of a pending job: recorded at once: {code} {code2} {out2}')
    H = real(**{'suite-1of2': 'running', 'suite-2of2': dict(steps=steps('tests/test_a.py', [False]))}); code, out = H.gate()
    expect(code == 3, f'still running: {out}')
    H.results.update(good()); code, out = H.gate()
    expect(code == 1 and 'tests/test_a.py' in out, f'a red shard seen while another ran is recorded: {code} {out}')


def test_a_log_counts_only_when_it_is_whole():
    """pass 2, C2: the hub's log call returns what has arrived and raises nothing when the stream pauses. A log with no end line is not known to be whole: its red lines count,
    the absence of one does not, and nothing is paid for until a later read agrees (or the end line arrives)."""
    base = fx.tmp('ys_gate_'); now = [1000.0]; reads = []
    api = types.SimpleNamespace(fetch_job_logs=lambda job_id: reads[-1])
    rec = dict(tag='T', job_id='j', stage='ERROR', state='closed')
    with patched(cc, ROOT=base), patched(cc.time, time=lambda: now[0]):
        table = ((['a', 'YS-END T'], 0, list, 'the end line: whole at once'), (['a'], 0, cc.Cut, 'no end line, first read: not known whole'), (['a'], 29, cc.Cut, 'the same lines too soon after'),
                 (['a'], 1, list, 'the same lines half a minute (30 s) after the first read: whole'), (['a', 'b'], 40, cc.Cut, 'more lines than before: the earlier read was cut, start again'),
                 (['a', 'b'], 80, list, 'and the same again later: whole'), (['a', 'YS-END OTHER'], 0, cc.Cut, 'another run\'s end line is none'), (['a', '  YS-END T'], 0, cc.Cut, 'an end line inside a test\'s output is none'))
        for lines, later, kind, why in table:
            now[0] += later; reads.append(lines); got = cc.job_log(api, rec); expect(type(got) is kind and list(got) == lines, f'whole log: {why}: {type(got).__name__} {got}')
        def boom(job_id): raise OSError('503 for /jobs/x404y, request id 404404')
        expect(cc.job_log(types.SimpleNamespace(fetch_job_logs=boom), rec) is None, 'a log that cannot be read now, whatever its message holds: None (pending)')
        def gone(job_id): raise NotThere('gone')
        expect(cc.job_log(types.SimpleNamespace(fetch_job_logs=gone), rec) == [] and type(cc.job_log(types.SimpleNamespace(fetch_job_logs=gone), rec)) is list, 'the hub answers 404 for the job: nothing to read, for good: an empty whole log')
        expect(cc.job_log(types.SimpleNamespace(), dict(tag='N', job_id=None, stage='UNSEEN_LAUNCH', state='closed')) == [], 'a run that never had a job: nothing to read, for good, and the hub is not asked')
    red = red_line('T')
    for log, want in ((cc.Cut(['x']), 'PENDING'), (cc.Cut([]), 'PENDING'), (cc.Cut(['x', red]), 'RED'), (['x'], 'NONE'), (['x', red], 'RED')):
        for result in (None, cc.UNREADABLE):
            x = cc.outcome('ERROR', result, log, 'T'); expect(x.state == want, f'outcome of a {type(log).__name__} log {log} with result {result}: {x.state}, not {want}')
    # the gate: a red repeat job that lost its result, read while the stream pauses: pending, never "broke"; --again pays nothing; the whole log then says red, for good
    check = 'repeat-1of2'; whole = ['noise', red_line('run-' + check, 'tests/test_mod.py #3', 1, 'AssertionError: the flake'), 'YS-END run-' + check]
    H = real(**{check: 'lost'}); H.stage[check] = 'ERROR'; H.logs[check] = whole[:1]; H.after = {check: good()[check]}
    code, out = H.gate(); H.asked.clear(); code2, out2 = H.gate('--again')
    expect(code == code2 == 2 and again(H) == [] and 'not known to be whole' in out and 'without --again' in out2, f'a cut log: pending, and --again launches nothing: {code} {code2} {again(H)} {out2}')
    H.logs[check] = whole; code, out = H.gate(); H.asked.clear(); H.results[check] = good()[check]; code2, out2 = H.gate('--again')
    expect(code == code2 == 1 and 'the flake' in out and again(H) == [], f'the whole log shows the red run: FAIL, and it stays: {code} {code2} {again(H)} {out2}')


def test_every_state_of_a_run_has_one_answer():
    """pass 2, C1: record state x (plain, --again) -> exactly one of wait / collect / relaunch allowed (only with --again) / final. Nothing stays 'pending' for good."""
    ok = good()['repeat-1of2']; end = lambda c: ['x', 'YS-END run-' + c]
    #        name                              result      stage            job id  log                       plain -> (exit, launched again)   --again -> (exit, launched again)
    rows = (('still running',                  'running',  'RUNNING',       True,   None,                     (3, False),                        (3, False)),
            ('ended, a green result',          ok,         'COMPLETED',     True,   None,                     (0, False),                        (0, False)),
            ('ended, a red result',            dict(steps=steps('tests/test_mod.py', [True, False])), 'COMPLETED', True, None, (1, False),       (1, False)),
            ('ended, result not fetchable',    'down',     'COMPLETED',     True,   None,                     (2, False),                        (2, False)),
            ('ended, no result, whole log',    'lost',     'ERROR',         True,   'end',                    (2, False),                        (0, True)),
            ('ended, no result, cut log',      'lost',     'ERROR',         True,   ['x'],                    (2, False),                        (2, False)),
            ('ended, no result, log unreadable', 'lost',   'ERROR',         True,   OSError('503'),           (2, False),                        (2, False)),
            ('gone from the hub (404)',        'lost',     'DELETED',       True,   NotThere('gone'),         (2, False),                        (0, True)),
            ('abandoned before a job was seen', 'lost',    'UNSEEN_LAUNCH', False,  OSError('never asked'),   (2, False),                        (0, True)))
    for name, result, stage, has_job, log, plain, again_ in rows:
        for flag, (want, relaunch) in (((), plain), (('--again',), again_)):
            H = real(**{'repeat-1of2': result}); H.stage['repeat-1of2'] = stage; H.no_job = set() if has_job else {'repeat-1of2'}; H.results['repeat-r1-1of1'] = ok
            if log is not None: H.logs['repeat-1of2'] = end('repeat-1of2') if log == 'end' else log
            H.gate(); H.asked.clear(); code, out = H.gate(*flag)
            expect(code == want and bool(again(H)) == relaunch, f'state "{name}" {flag or "plain"}: exit {code} (want {want}), launched again {again(H)} (want {relaunch}): {out[-400:]}')
            if want == 2 and not again_[1]: expect('nothing is launched' in out or 'without --again' in out, f'state "{name}": a pending answer says to run the same command again: {out[-300:]}')
            if want == 2 and again_[1] and not flag: expect('--again' in out and 'result pending' not in out, f'state "{name}": no verdict for good says --again, never pending: {out[-400:]}')


def test_again_never_pays_twice_in_one_call():
    """`cloud_checks suite --again` / `tests --again` on a commit with no job yet, or with one still running: the job of this call is not paid a second time"""
    for ran in ({'adopted': False}, {}):
        asked = []; polls = []
        def wait(api, rec, seconds):
            polls.append(seconds); return None if ran == {} and seconds == 0 else rec
        def launch_shards(api, o, sha, branch, url, pick=()):
            asked.append(pick); return [(dict(tag='t', job_id='j', stage='COMPLETED', **ran), 'suite-1of1')]
        x = cc.outcome('COMPLETED', dict(ok=True, error=None, seconds=1, steps=[], check='c', commit='s', durations={}), None); x.folder = pathlib.Path('.')
        with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=launch_shards, wait=wait, judge=lambda *a: x, files_at=lambda s: [], ROOT=fx.tmp('ys_gate_')), \
                patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
            cc.suite_in_shards(None, types.SimpleNamespace(commit='HEAD', wait=5, again=True))
        expect(asked == [()], f'one launch a call ({ran}): {asked}')


def test_a_red_line_too_cut_to_name_its_test_counts():
    H = real(**{'repeat-1of2': 'lost'}); H.logs['repeat-1of2'] = ['YS-RED run-repeat-1of2 ["tests/te']; code, out = H.gate()
    H.results.update(good()); H.asked.clear(); code2, out2 = H.gate('--again')
    expect(code == code2 == 1 and again(H) == [], f'cut red line: recorded: {code} {code2} {out2}')


def test_the_cost_is_read_from_the_whole_ledger():
    """a fresh clone: the records are adopted and hold no figure, the rows are the committed ones; an earlier try has rows and no record"""
    H = Hub(); sha = H.sha; head = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'
    def row(tag, kind, text, usd): return ['2026-12-25T10:00:00Z', 'work', 'youtube-studio', 'huggingface', f'{tag} {kind} ({text}) [repo-checks]', usd if kind == 'ESTIMATE' else '', usd if kind == 'ACTUAL' else '', 'x']
    (H.S.r / 'sessions').mkdir(); f = H.S.r / 'sessions/costs.csv'
    with f.open('w', newline='') as fh:
        fh.write(head); w = csv.writer(fh, lineterminator='\n')
        for tag, check, est, act in (('a', 'suite-1of2', 0.009, 0.007), ('b', 'suite-2of2', 0.009, 0.008), ('earlier', 'suite-2of2', 0.009, 0.005), ('c', 'repeat-1of1', 0.004, 0.002)):
            w.writerow(row(tag, 'ESTIMATE', f'{check} of commit {sha[:12]}; cpu', est)); w.writerow(row(tag, 'ACTUAL', 'COMPLETED, 9 min, job j', act))
        w.writerow(row('no', 'ESTIMATE', f'suite-1of2 of commit {sha[:12]}; cpu', 0.009)); w.writerow(row('no', 'ACTUAL', 'NEVER_LAUNCHED, $0: refused', 0))
        w.writerow(row('other', 'ESTIMATE', f'suite-1of2 of commit {"0" * 12}; cpu', 5)); w.writerow(row('other', 'ACTUAL', 'COMPLETED', 5))
    rec = lambda tag, check: dict(tag=tag, items=[f'{sha[:12]}:{check}'], est=0.009, actual_usd=None, actual_written=True, job_id='j', stage='COMPLETED', state='closed')
    with patched(cc, ROOT=H.S.r), patched(paidjob, records=lambda *a: [rec('a', 'suite-1of2'), rec('b', 'suite-2of2')]):
        expect(g.money(sha, 'suite-') == (0.027, 0.02, 3, False), f'cost: every ACTUAL row of this commit, adopted or not: {g.money(sha, "suite-")}')
        expect(g.money(sha, 'repeat-') == (0.004, 0.002, 1, False), f'cost: of rows alone: {g.money(sha, "repeat-")}')
        expect(cc.actual_of(rec('a', 'suite-1of2')) == 0.007, 'cost: the suite line reads the row too')


def test_the_limits_are_the_stated_ones():
    """each of these decides what a job may cost or how long it may run: a change is a decision, made here too"""
    expect(cc.TIMEOUT == dict(suite=5400, shard=2700, tests=1200, pictures=3600, repeat=3600), f'job timeouts: {cc.TIMEOUT}')
    expect(cc.EXPECTED_MIN == dict(suite=60, shard=18, tests=4, pictures=20, repeat=8), f'expected minutes: {cc.EXPECTED_MIN}')
    expect(cc.PRICE_MIN == {'cpu-basic': 0.000167, 'cpu-upgrade': 0.0005, 'cpu-xl': 0.016667, 'cpu-performance': 0.031667} and cc.JOB_CAP_USD == 0.50 and cc.AGREE_S == 30, 'prices, cap, log wait')
    expect((g.SUITE_JOBS, g.REPEAT, g.SLOW_S, g.MAX_JOBS, g.AGAIN_MAX, g.FLAVOR, g.POLL) == (10, 10, 300, 16, 3, 'cpu-upgrade', 45), 'the gate\'s limits')


def test_the_suite_launch_passes_every_value_in_its_place():
    split = dict(cmd='run', setup=['s'], shards=9); asked = []
    def launch_job(api, o, *a, key=None, boot=None): asked.append((api, o.flavor, o.again, *a)); return dict(tag='t')
    with patched(cc, ci_plan=lambda sha: ([], ['x'], split)):
        jobs = cc.shard_jobs('s')
    expect(len(jobs) == 10 and [j['key_part']['shard_job'] for j in jobs] == [j['check'] for j in jobs] and jobs[0]['check'] == 'suite-1of10', f'CI\'s own count of shards when none is asked for: {[j["check"] for j in jobs]}')
    o = types.SimpleNamespace(flavor='cpu-upgrade', jobs=jobs, timeout=600, source='SRC')
    for price, refused_ in ((0.005, False), (0.00505, True)):      # 10 jobs of 10 minutes: exactly the cap, then a little over it
        asked.clear()
        with patched(cc, price_min=lambda api, flavor: price, launch_job=launch_job, files_at=lambda s: []), contextlib.redirect_stdout(io.StringIO()):
            why = fx.refused(cc.launch_shards, 'API', o, 'SHA', 'BRANCH', 'URL', ('suite-2of10',))
        expect(bool(why) == refused_ and len(asked) == (0 if refused_ else 10), f'the cap for all the jobs together, at ${price} a minute: {why!r} {len(asked)}')
        if refused_: expect('for 10 shards' in why, why)
        else:
            j = jobs[1]
            expect(asked[1] == ('API', 'cpu-upgrade', True, 'SHA', cc.REPO_VIDEO, j['check'], j['part'], j['key_part'], j['mode'], cc.CI_IMAGE, 'SRC', 0.3, 0.05, 600, 'BRANCH', 'URL') and asked[0][2] is False, f'what a launch is handed: {asked[1]}')


def test_the_suite_again_hands_the_same_values_to_the_second_launch():
    got = []; waits = []
    def launch_shards(api, o, sha, branch, url, pick=()):
        got.append((sha, branch, url, pick)); return [(dict(tag='t', job_id='j', stage='ERROR'), 'suite-1of1')]
    x = cc.outcome('ERROR', None, ['YS-END t'], 't')
    for again_ in (True, None):
        got.clear()
        o = types.SimpleNamespace(commit='HEAD', wait=0)
        if again_: o.again = True
        with patched(cc, pushed_commit=lambda c: ('SHA', 'BRANCH', 'URL'), launch_shards=launch_shards, wait=lambda api, rec, s: None if len(got) == 2 else rec, judge=lambda *a: x, files_at=lambda s: [], ROOT=fx.tmp('ys_gate_')), \
                patched(paidjob, find=lambda **k: None), contextlib.redirect_stdout(io.StringIO()):
            cc.suite_in_shards(None, o)
        want = [('SHA', 'BRANCH', 'URL', ())] + ([('SHA', 'BRANCH', 'URL', ('suite-1of1',))] if again_ else [])
        expect(got == want, f'a broken shard is launched again only when asked, with the same commit, branch and url: {got}')


def test_the_tests_mode_waits_and_reads_its_own_record():
    waits = []; found = []
    rec = dict(tag='mine', job_id='j9', stage='COMPLETED', adopted=True)
    x = cc.outcome('COMPLETED', dict(ok=True, error=None, steps=[]), None); x.folder = pathlib.Path('.'); x.result.update(check='c', commit='s' * 40, seconds=1.0)
    def wait(api, r, seconds): waits.append(seconds); return r
    with patched(cc, launch=lambda api, o: (rec, 'c', 's' * 40), wait=wait, judge=lambda *a: x, actual_of=lambda r: 0.001), patched(paidjob, find=lambda tag=None, job_id=None: found.append(tag) or dict(rec, job_id='J-' + str(tag))):
        code, out = said(cc.main, ['tests', 'tests/a.py', '--again', '--wait', '7'], api=object())
    expect(code == 0 and waits == [0, 7] and found == ['mine'] and 'job J-mine' in out, f'--again looks without waiting, then waits as long as asked, and reports its own run\'s record: {code} {waits} {found} {out}')


def test_what_judge_and_the_log_reader_say_at_the_edges():
    rec = dict(tag='T', job_id='j', stage='ERROR', state='closed')
    def raising(e):
        def collect(*a): raise e
        return collect
    for log, why, want_state, want in ((['YS-END T'], 'a reason', 'PENDING', 'a reason'), (None, None, 'PENDING', 'could not be downloaded'), ([red_line('T')], 'a reason', 'RED', 'a red test was seen')):
        with patched(cc, collect=raising(cc.Pending('m', log, why))): x = cc.judge(None, rec, 'c', 's')
        expect(x.state == want_state and want in x.why, f'judge of a pending run, why={why}: {x.state} {x.why}')
    with patched(cc, collect=raising(cc.NoVerdict('refused'))): x = cc.judge(None, rec, 'c', 's')
    expect(x.state == 'NONE' and 'it is empty' in x.why and x.said == 'refused', f'a run that gave only a refusal has no verdict: {x.state} {x.why}')
    expect(cc.log_reds(['YS-RED T ["' + 'n' * 900], 'T')[0][2] == ['["' + 'n' * 198], 'a cut red line is kept to 200 characters')
    three = cc.outcome('ERROR', None, [red_line('T', f'tests/t{i}.py #1') for i in range(3)], 'T'); four = cc.outcome('ERROR', None, [red_line('T', f'tests/t{i}.py #1') for i in range(4)], 'T')
    expect('more' not in cc.red_line(three) and cc.red_line(four).endswith('; and 1 more'), f'three red tests are all named; a fourth is counted: {cc.red_line(three)} | {cc.red_line(four)}')
    base = fx.tmp('ys_gate_'); api = types.SimpleNamespace(fetch_job_logs=lambda job_id: ['a'])
    with patched(cc, ROOT=base):
        cc.job_log(api, rec); f = base / 'WORK/cloud_checks/log_seen/T.json'; d = json.loads(f.read_text()); d.pop('at'); f.write_text(json.dumps(d))
        expect(type(cc.job_log(api, rec)) is cc.Cut, 'an earlier read with no time on it proves nothing: not known whole, and no error')
    def down(*a, **k): raise OSError('503')
    fake = types.SimpleNamespace(hf_hub_download=down, snapshot_download=None); had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    class Gone(Exception): pass
    def missing(repo, path, **k): raise NotThere(path)
    try:
        with patched(cc, ROOT=base, job_log=lambda api, r: None):
            fake.hf_hub_download = missing
            try: cc.collect(None, rec, 'c', 's'); e = None
            except cc.NoVerdict as x: e = x
            expect(isinstance(e, cc.Pending) and e.log is None and 'cannot be read now' in str(e) and e.why == 'it left no result and its job log cannot be read now', f'no result, no log: pending, said so: {e!r} {getattr(e, "why", None)}')
        with patched(cc, ROOT=base, job_log=lambda api, r: []):
            try: cc.collect(None, dict(rec, job_id=None), 'c', 's'); e = None
            except cc.NoVerdict as x: e = x
            expect(isinstance(e, cc.Lost) and e.log == [] and str(e).startswith('run T never had a job on the hub') and '--again' in str(e), f'an abandoned launch: says so and what to do: {e!r}')
    finally:
        del sys.modules['huggingface_hub']
        if had: sys.modules['huggingface_hub'] = had


def test_a_lost_run_shows_the_end_of_its_log():
    expect(cc.log_reds(['YS-RED T ["cut'], 'T')[0][1] == 1, 'a cut red line is a failed test (rc 1), never a stopped one')
    rec = dict(tag='T', job_id='j', stage='ERROR', state='closed'); lines = [f'line {i:02d}' for i in range(40)]
    fake = types.SimpleNamespace(hf_hub_download=lambda *a, **k: (_ for _ in ()).throw(NotThere('x')), snapshot_download=None); had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try:
        with patched(cc, ROOT=fx.tmp('ys_gate_'), job_log=lambda api, r: lines):
            try: cc.collect(None, rec, 'c', 's'); said_ = ''
            except cc.NoVerdict as e: said_ = str(e)
            expect('line 10' in said_ and 'line 39' in said_ and 'line 09' not in said_, f'the last 30 lines of the log, no more: {said_}')
    finally:
        del sys.modules['huggingface_hub']
        if had: sys.modules['huggingface_hub'] = had


def test_an_adopted_job_keeps_its_timeout_and_is_booked_at_the_worst_case():
    S = Scratch(); (S.r / 'sessions').mkdir(); (S.r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n')
    job = types.SimpleNamespace(id='j1', labels={'ys_run': 'repochecks-check-20261226T000000-abcdef'}, status=types.SimpleNamespace(stage='CANCELED'), created_at=None)
    api = types.SimpleNamespace(inspect_job=lambda job_id: job)
    with patched(paidjob, ROOT=S.r), contextlib.redirect_stdout(io.StringIO()):
        rec = paidjob.adopt(api, job, kind='check', video='repo-checks', key='k', items=['x'], flavor='cpu-upgrade', price_h=0.6, timeout=1800, est=0.01, what='t', branch='work')
    expect((rec['timeout'], rec['worst'], rec['actual_usd']) == (1800, 0.3, 0.3), f'half an hour at $0.60 an hour is $0.30, the worst case, booked when the running time is unknown: {rec}')


def test_the_render_poll_calls_a_job_gone_only_on_404():
    sys.path.insert(0, str(fx.ROOT / 'pipeline/render')); import cloud_render as cr
    class Down(Exception): response = types.SimpleNamespace(status_code=503)
    for err, want in ((NotThere('x'), 'NOT_FOUND'), (Down('503 for /jobs/404'), 'UNKNOWN'), (OSError('404 in words'), 'UNKNOWN')):
        def inspect_job(job_id): raise err
        rec = dict(tag='t', jobs=[dict(job_id='j', terminal=False)])
        cr._poll_once(types.SimpleNamespace(list_jobs=lambda labels=None: [], inspect_job=inspect_job), rec)
        expect(rec['jobs'][0]['stage'] == want, f'{err!r}: {rec["jobs"][0]["stage"]}, want {want}')


def said(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): code = fn(*a, **k)
    return code, buf.getvalue()


def step_(**kv): return dict(dict(name='t', ok=True, rc=0, seconds=2.0, failing=[]), **kv)


def of(**kv):
    """the outcome of a result with these fields"""
    s = kv.pop('steps', [step_()]); res = dict(dict(ok=all(x['ok'] for x in s), error=None, steps=s, check='c', commit='c' * 40, seconds=60.0, durations={}, shard=''), **kv)
    x = cc.outcome('COMPLETED', res, None); x.folder = pathlib.Path('f'); return x


RED = lambda: of(steps=[step_(ok=False, rc=1, failing=['boom'])])
NONE = lambda: of(steps=[], error='apt', ok=False)


def lost(state_log, why='why'):
    x = cc.outcome('COMPLETED', None, state_log); x.said = why; return x


def test_what_the_suite_prints():
    """every word of the suite's answer: the header once, a RED line, what to do, the last line, the exit code"""
    def run(xs, files=('tests/test_a.py',), shards=True, running=()):
        checks = [f'suite-{i + 1}of{len(xs) + 1}' for i in range(len(xs))]; first = of(shard='', steps=[step_()])
        names = ['suite-1of%d' % (len(xs) + 1)] + checks
        all_ = [('suite-1of%d' % (len(xs) + 1), first)]
        xs_ = [(f'suite-{i + 2}of{len(xs) + 1}', x) for i, x in enumerate(xs)]; got = dict(all_ + xs_)
        for i, (c, x) in enumerate(xs_):
            if x.result is not None and shards: x.result.update(shard=f'{i + 1}/{len(xs)}', durations={'tests/test_a.py': 1.0} if i == 0 else {}, check=c)
        first.result['check'] = list(got)[0]
        with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=lambda *a: [(dict(tag=c, job_id='j-' + c, stage='COMPLETED'), c) for c in got],
                     wait=lambda a, r, s: None if r['tag'] in running else r, judge=lambda a, d, c, s: got[c], files_at=lambda s: list(files), ROOT=fx.tmp('ys_gate_')), \
                patched(paidjob, find=lambda **k: None):
            return said(cc.suite_in_shards, None, types.SimpleNamespace(commit='HEAD', wait=0))
    code, out = run([of(), of()])
    expect(code == 0 and 'SUITE PASS: commit ssssssssssss, 1 of 1 test files in 3 jobs; slowest job suite-1of3 1.0 min' in out and out.rstrip().endswith('$0.0000') and 'RED' not in out and 'NO VERDICT' not in out, f'suite says pass: {out}')
    expect(out.count('PASS: suite-') == 3 and '(job j-suite-2of3, 60 s in the job' in out, f'suite: each shard is reported: {out}')
    code, out = run([RED(), of()])
    expect(code == 1 and out.count('  RED suite-2of3: t: boom') == 1 and 'SUITE FAIL: ' in out and out.rstrip().endswith('; red: suite-2of3: t: boom') and 'NO VERDICT' not in out, f'suite says red: {out}')
    code, out = run([lost(None), of()])
    expect(code == 2 and 'SUITE NO VERDICT (1 finished shard(s) cannot be read yet: run the same command again, nothing is launched): ' in out and 'suite-2of3: why' in out and 'add --again' not in out and '; red:' not in out, f'suite says pending: {out}')
    code, out = run([lost([]), of()])
    expect(code == 2 and 'SUITE NO VERDICT (add --again to launch what broke): ' in out and 'cannot be read yet' not in out, f'suite says broken: {out}')
    code, out = run([lost([]), lost(None)])
    expect('nothing is launched; add --again to launch what broke): ' in out, f'suite says both: {out}')
    code, out = run([of(), of()], files=('tests/test_a.py', 'tests/test_b.py'))
    expect(code == 2 and 'SUITE NO VERDICT (a shard gave none or the files do not add up; add --again): ' in out, f'suite says files do not add up: {out}')
    code, out = run([RED(), of()], running=('suite-3of3',))
    expect(code == 3 and '  RED suite-2of3: t: boom' in out and 'STILL RUNNING: 1 of 3 shards (suite-3of3)' in out, f'suite running names the red already seen: {out}')
    # merge alone: every shard green and reported, one never read: not a pass
    x, y = of(), of(); x.state = 'NONE'
    code, out = run([x, y]); expect(code == 2, f'suite: a shard that is not PASS is never a pass: {code} {out}')


def test_the_small_parts_of_an_outcome():
    expect(str(cc.Pending('words')) == 'words' and cc.Pending('w').log is None and str(cc.Lost('words', [])) == 'words' and cc.Lost('w', []).result is None and cc.Lost('w', ['l'], 'r').log == ['l'], 'the two exceptions carry their words, log and result')
    two = dict(ok=False, error=None, steps=[step_(name='a', ok=False, rc=1, failing=None)])
    x = cc.outcome('COMPLETED', two, ['YS-RED T ["a", 1, []]', 'YS-RED T ["b", 1, ["x"]]'], 'T')
    expect([r[0] for r in x.red] == ['a', 'b'] and x.why == 'a red test was seen', f'one red per name: {x.red}')
    expect(cc.outcome('COMPLETED', dict(ok=True, error=None, steps=None), None).state == 'PASS' and cc.outcome('COMPLETED', dict(ok=True, error=None), None).state == 'PASS', 'a result with no step list')
    x = cc.outcome('COMPLETED', dict(ok=False, error=None, steps=[step_(name='s', ok=False, cut=True)]), None)
    expect(x.why == 's: stopped, no verdict', f'why of a cut step: {x.why}')
    x = cc.outcome('COMPLETED', dict(ok=False, error=None, steps=[step_(name='s', ok=False, none='killed')]), None)
    expect(x.why == 's: killed', f'why of a step with its own words: {x.why}')
    expect(cc.outcome('ERROR', None, ['x']).why == 'it left no result; the job log shows no red test' and cc.outcome('ERROR', cc.UNREADABLE, ['x']).why.startswith('it left a result file that cannot be read;'), 'why says which of the two')
    expect(cc.outcome('ERROR', None, []).why == 'it left no result; the job log is unclear: it is empty', 'why of an empty log')
    expect('unclear' in cc.outcome('ERROR', None, ['  (exit 2)  ']).why and 'unclear' not in cc.outcome('ERROR', None, ['(exit 0)']).why, 'a command that ended badly makes the log unclear, one that ended well does not')
    expect(cc.log_reds(['YS-RED T 5'], 'T')[0][0].startswith('a red step') and cc.log_reds(['YS-RED  ["a", 1, []]'], '') == [] and cc.log_reds(['x'], 'T') == [] and cc.log_reds(None, 'T') == [], 'red lines: a cut one counts; no tag and no mark give nothing')
    expect(cc.red_line(types.SimpleNamespace(red=[('a', 1, []), ('b', 2, ['why'])])) == 'a: exit 1; b: why', 'a red line without failing lines says the exit code')
    four = cc.red_line(types.SimpleNamespace(red=[(n, 1, []) for n in 'abcd'])); expect(four.endswith('c: exit 1; and 1 more'), f'a long list says how many more: {four}')
    api = types.SimpleNamespace(fetch_job_logs=lambda job_id: ['a  \n', 'YS-END t\n'])
    def down(job_id): raise OSError('x')
    expect(cc.job_log(api, dict(job_id='j', tag='t')) == ['a', 'YS-END t'] and cc.job_log(types.SimpleNamespace(fetch_job_logs=down), dict(job_id='j')) is None, 'the job log: lines, or None when it cannot be read')
    with patched(cc, collect=lambda *a: (dict(ok=True, error=None, steps=[]), pathlib.Path('f'))):
        expect(cc.judge(None, dict(tag='t'), 'c', 's').state == 'PASS' and cc.judge(None, dict(tag='t', stage=None), 'c', 's').state == 'PASS', 'a job handed to judge has ended, whatever its record says')


def test_the_ledger_is_read_with_care():
    d = fx.tmp('ys_gate_'); head = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'; line = lambda what, e, a: f'2026-12-25T10:00:00Z,b,youtube-studio,huggingface,{what},{e},{a},x\n'
    (d / 'a.csv').write_text(head + line('t ESTIMATE (x)', '0.5', '') + line('t ACTUAL (x)', '', '0.25') + line('u ACTUAL (x)', '0.1', '') + line('', '1', '')); (d / 'bad.csv').write_text('not a ledger\n')
    got = cc.booked([None, d / 'gone.csv', d / 'bad.csv', d / 'a.csv'])
    expect({k: v[0] for k, v in got.items()} == {('t', 'ESTIMATE'): 0.5, ('t', 'ACTUAL'): 0.25, ('u', 'ACTUAL'): 0.0}, f'ledgers: the readable rows, a path that is none, gone or damaged adds nothing: {got}')


def test_how_a_result_is_collected():
    """cloud_checks.collect on a stand-in hub: what is a result, what is another run's, what is asked again later"""
    base = fx.tmp('ys_gate_'); files = {}; asked = []; snaps = []
    def download(repo, path, repo_type=None, local_dir=None):
        expect((repo, repo_type) == (cc.DATASET, 'dataset'), f'every file is asked of the dataset, as a dataset: {repo} {repo_type}')
        name = path.rsplit('/', 1)[1]; asked.append(name); v = files.get(name, NotThere(path))
        if isinstance(v, Exception): raise v
        out = pathlib.Path(local_dir) / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(v); return str(out)
    fake = types.SimpleNamespace(hf_hub_download=download, snapshot_download=lambda *a, **k: snaps.append(k['allow_patterns']))
    api = types.SimpleNamespace(fetch_job_logs=lambda job_id: ['L', 'YS-END T'])      # a whole log: the job's end line is in it
    rec = dict(tag='T', job_id='j', stage='ERROR', state='closed')
    def get(result, log='log', own=None):
        files.clear(); asked.clear()
        if result is not None: files['result.json'] = result
        files['log.txt'] = log
        if own is not None: files['T.json'] = own; files['T.log.txt'] = 'own log'
        try: return cc.collect(api, rec, 'c', 's')[0]
        except cc.NoVerdict as e: return e
    import huggingface_hub.errors as hub_errors      # the real error classes, held before the stand-in takes the library's name
    had = sys.modules.get('huggingface_hub'); sys.modules['huggingface_hub'] = fake
    try:
        with patched(cc, ROOT=base):
            ok = json.dumps(dict(tag='T', pack=['pack/a[1].md']))
            expect(get(ok)['tag'] == 'T' and asked == ['result.json', 'log.txt'] and snaps == [['checks/s/c/pack/a[[]1].md']], f'a result, its log and its pack: {asked} {snaps}')
            expect(get(ok, OSError('log 503'))['tag'] == 'T', 'a log that does not come down changes nothing')
            for bad, why in (('{', 'cut json'), ('[1]', 'not a dict'), ('{"x": 1}', 'no tag'), ('5', 'a number'), ('"tag"', 'a word')):
                e = get(bad); expect(isinstance(e, cc.Lost) and e.result == cc.UNREADABLE and e.log == ['L', 'YS-END T'], f'unreadable ({why}): {e!r}')
                expect('log.txt' not in asked, f'no log file is asked for an unreadable result: {asked}')
            e = get(json.dumps(dict(tag='OTHER'))); expect(isinstance(e, cc.Lost) and e.result is None and 'log.txt' not in asked, f'another run\'s result is no result: {e!r}')
            e = get(None); expect(isinstance(e, cc.Lost) and e.result is None and 'left no result' in str(e), f'no result file: {e!r}')
            # a later job of the same check and commit, launched with another key, wrote over result.json: this run's own copy (runs/<tag>.json) is its result
            other = json.dumps(dict(tag='OTHER', ok=False, steps=[dict(name='x', ok=False, rc=1, seconds=1.0, failing=['theirs'])]))
            mine_ = json.dumps(dict(tag='T', ok=True, error=None, steps=[dict(name='x', ok=True, rc=0, seconds=1.0, failing=[])]))
            r = get(other, own=mine_); here = base / 'WORK/cloud_checks/checks/s/c'
            expect(isinstance(r, dict) and r['tag'] == 'T' and asked[:2] == ['result.json', 'T.json'], f'written over by another run: this run\'s own copy is read: {r!r} {asked}')
            expect(json.loads((here / 'result.json').read_text())['tag'] == 'T' and (here / 'log.txt').read_text() == 'own log', 'the files kept here are this run\'s own, not the other run\'s')
            files['result.json'] = other; files['T.json'] = mine_; x = cc.judge(api, rec, 'c', 's'); expect(x.state == 'PASS' and x.result['tag'] == 'T', f'a run that passed and was written over is PASS, never "left no result" (nothing to pay again): {x.state} {x.said}')
            files.pop('T.json'); x = cc.judge(api, rec, 'c', 's'); expect(x.state == 'NONE', f'written over and no own copy (a job from before the copies): no verdict: {x.state}')
            e = get(other, own=OSError('503')); expect(isinstance(e, cc.Pending) and 'nothing is launched' in str(e), f'the own copy cannot be fetched now: pending, never "no result": {e!r}')
            for bad in ('{', '[1]', json.dumps(dict(tag='OTHER')), '{"x": 1}'):
                e = get(other, own=bad); expect(isinstance(e, cc.Lost) and e.result == cc.UNREADABLE, f'an own copy that cannot be read, or is not this run\'s ({bad}): unreadable: {e!r}')
            r = get(mine_, own=other); expect(isinstance(r, dict) and r['tag'] == 'T' and 'T.json' not in asked, f'result.json is this run\'s: the own copy is not asked for: {asked}')
            class RepositoryNotFoundError(Exception): response = types.SimpleNamespace(status_code=404)      # pass 2, A4: the whole dataset answers 404 (gone, or a token that cannot read it)
            for err, why in ((RepositoryNotFoundError('404 repo'), 'the dataset itself is not found'), (type('HfHubHTTPError', (Exception,), dict(response=types.SimpleNamespace(status_code=404)))('404'), 'a bare 404'), (KeyError('EntryNotFoundError in words only'), 'the words of an error')):
                e = get(err); expect(isinstance(e, cc.Pending) and 'nothing is launched' in str(e), f'{why}: cannot be fetched now = pending, never "left no result": {e!r}')
            answered = types.SimpleNamespace(status_code=404, headers={}, request=None)
            expect(cc._missing(NotThere('x')) and cc._missing(hub_errors.EntryNotFoundError('x')) and cc._missing(hub_errors.RemoteEntryNotFoundError('x', response=answered)), 'only the hub\'s entry-not-found answer says the file is missing')
            # the real library raises LocalEntryNotFoundError, a KIND of EntryNotFoundError, for every outage: 503, 500, 429, 403, no connection (checked against huggingface_hub 2.8.0 on a local server)
            for err in (hub_errors.LocalEntryNotFoundError('the hub could not be asked'), type('Later', (hub_errors.LocalEntryNotFoundError,), {})('x'), hub_errors.RepositoryNotFoundError('404', response=answered), ConnectionError('x'), FileNotFoundError('x')):
                expect(not cc._missing(err), f'{type(err).__name__} does not say the file is missing')
                e = get(err); expect(isinstance(e, cc.Pending) and 'nothing is launched' in str(e), f'{type(err).__name__}: pending, never "left no result": {e!r}')
                e = get(other, own=err); expect(isinstance(e, cc.Pending), f'{type(err).__name__} for the run\'s own copy: pending: {e!r}')
            e = get(OSError('503')); expect(isinstance(e, cc.Pending) and e.log == ['L', 'YS-END T'] and 'nothing is launched' in str(e), f'a failed download is pending, with the log: {e!r}')
    finally:
        del sys.modules['huggingface_hub']
        if had: sys.modules['huggingface_hub'] = had


def test_what_a_report_prints():
    rec = dict(tag='t', job_id='J', stage='COMPLETED', root=None)
    x = of(steps=[step_(name='one'), step_(name='two', ok=False, rc=None, cut=True, none='cut here', failing=['l1']), step_(name='three', ok=False, rc=1, failing=['l2'])], error='oops', ok=False, missing=['m'], durations={'a': 1.0, 'b': 3.0})
    with patched(cc, actual_of=lambda r: None):
        code, out = said(cc.report, x.result, rec, x.folder, x)
    expect(code == 1 and out.startswith('FAIL: c of commit cccccccccccc (job J, 60 s in the job, $0.0000)') and '\n  oops\n' in out and '  ok   one (2 s)\n' in out and '  NONE two (2 s): cut here\n       l1\n' in out and '  FAIL three (2 s)\n       l2\n' in out and 'slowest: b 3 s; a 1 s' in out and 'NOT RUN (not in this commit): m' in out, f'the report of a red run: {code} {out}')
    for x, word, want in ((of(), 'PASS: ', 0), (NONE(), 'NO VERDICT (setup failed or the job was stopped; add --again): ', 2), (cc.outcome('COMPLETED', cc.UNFETCHED, None), 'NO VERDICT (result pending): ', 2)):
        res = x.result or of().result
        with patched(cc, actual_of=lambda r: 0.5): code, out = said(cc.report, res, rec, pathlib.Path('f'), x)
        expect(code == want and out.startswith(word) and '$0.5000' in out, f'report: {word} {code} {out}')


def test_tests_mode_again_and_its_answers():
    """cloud_checks tests --again: what is launched again and what the command says at the end"""
    def run(x, again=True, first=None, later='x', found=None):
        launched = []
        def launch(api, o):
            launched.append(o.again); return dict(tag='t', job_id='j', stage='COMPLETED', **(first or {})), 'tests-1', 's' * 40
        def wait(api, rec, seconds): return None if (later is None and seconds) or (later == 'running' ) else rec
        with patched(cc, launch=launch, wait=wait, judge=lambda *a: x, report=lambda res, rec, folder, xx: 7 if rec.get('found') else 6, actual_of=lambda r: 0), patched(paidjob, find=lambda **k: found):
            code, out = said(cc.main, ['tests', 'a', *(['--again'] if again else [])], api=object())
        return code, out, launched
    code, out, launched = run(of()); expect(code == 6 and launched == [False, True], f'tests --again of an ended job: first looked at, then launched again: {code} {launched}')
    code, out, launched = run(of(), again=False); expect(launched == [False], f'without --again one launch: {launched}')
    code, out, launched = run(of(), first=dict(adopted=False)); expect(launched == [False], f'a job just launched is not launched again: {launched}')
    code, out, launched = run(lost(None)); expect(code == 2 and launched == [False] and out.strip() == 'why', f'pending: not paid, its words printed: {code} {launched} {out}')
    code, out, launched = run(of(), later='running'); expect(code == 3 and launched == [False] and 'STILL RUNNING: job j (run t)' in out, f'still running: not launched again: {code} {launched} {out}')
    code, out, launched = run(lost(['YS-RED  x']), again=False); expect(code == 2 and out.strip() == 'why', f'no red, no result: {code} {out}')
    x = lost([red_line('T')]); x2 = cc.outcome('ERROR', None, [red_line('T')], 'T'); x2.said = 'why'
    code, out, _ = run(x2, again=False)
    expect(code == 1 and 'FAIL: tests-1 of commit ssssssssssss, a red test in its job log: tests/test_mod.py #3: AssertionError: the flake' in out and out.rstrip().endswith('why'), f'red only in the log: FAIL: {code} {out}')
    code, out, _ = run(of(), again=False, found=dict(tag='t', found=True)); expect(code == 7, f'the report reads the record as it is now: {code}')


def test_what_the_gate_says_of_a_job():
    """the lines of part d for each kind of job, and what goes into the run record"""
    sha = 'c' * 40; job = lambda c, *f, mode='repeat': dict(check=c, mode=mode, part=dict(files=list(f)))
    def run(jobs, judged):
        kept = []
        with patched(cc, wait=lambda a, r, s: r, judge=lambda a, d, c, s: judged[c]), patched(g, remember=lambda ctx, letter, found: kept.append((letter, found))):
            got = g.gather(None, sha, dict(recs={j['check']: {} for j in jobs}, times=10), jobs)
        return got, kept
    one, two = [job('r1', 'tests/a.py', 'tests/b.py')], None
    def log(*reds_): x = cc.outcome('ERROR', None, [red_line('T', n, rc, s) if s else f'YS-RED T {json.dumps([n, rc, []])}' for n, rc, s in reds_], 'T'); x.said = 'first line\nsecond'; return x
    (_, _, broken), kept = run(one, {'r1': log(('tests/a.py #1', 1, 'bad'))})
    expect(kept == [('d', {'tests/a.py': ['RED', 'RED tests/a.py: seen in the job log of r1, which gave no result: tests/a.py #1: bad']})], f'a red of one file is kept for that file only: {kept}')
    expect(broken == ['r1: first line'], f'a job with no result: its first line: {broken}')
    _, kept = run(one, {'r1': log(('tests/b.py #2', None, None))})
    expect(kept == [('d', {'tests/b.py': ['SLOW', 'SLOW tests/b.py: seen in the job log of r1, which gave no result: tests/b.py #2: None']})], f'a run stopped at its limit is SLOW, and says its exit code when it has no line: {kept}')
    x = lost(None, ''); (_, _, broken), kept = run(one, {'r1': x})
    expect(broken == [f'r1: result pending, {x.why}: run the same command again (nothing is launched)'] and kept == [('d', {})], f'pending: said as such, nothing kept: {broken} {kept}')
    x = lost(['(exit 3)'], ''); (_, _, broken), _ = run(one, {'r1': x}); expect(broken == [f'r1: {x.why}; the job log is unclear'], f'no words of its own: the why, and unclear is said: {broken}')
    x = lost(['fine'], 'w'); (_, _, broken), _ = run(one, {'r1': x}); expect(broken == ['r1: w'], f'a clear log is not called unclear: {broken}')
    x = of(steps=[step_(name='tests/a.py #1', ok=False, rc=None, none='cut here', cut=True)]); (_, _, broken), kept = run(one, {'r1': x})
    expect(broken == ['r1: tests/a.py #1: cut here'] and kept == [('d', {})], f'a result with no verdict says why: {broken} {kept}')
    (_, _, broken), _ = run(one, {'r1': of()}); expect(broken == [], f'a good job has nothing to say: {broken}')
    x = of(steps=[step_(name='tests/a.py #1', ok=False, rc=1)]); (_, _, broken), kept = run(one, {'r1': x})
    expect(list(kept[0][1]) == ['tests/a.py'] and broken == [], f'of a result with a red run only the files that are bad are kept: {kept}')
    x = of(steps=None) if False else cc.outcome('COMPLETED', dict(ok=False, error='apt', steps=None), None)
    (judged, _, broken), _ = run(one, {'r1': x}); expect(broken == ['r1: apt'] and judged['r1'].result['steps'] == [], f'a broken job with no step list: {broken}')


def test_more_of_the_cost_and_the_record():
    H = Hub(); sha = H.sha
    mk = lambda **kv: dict(dict(tag='a', items=[f'{sha[:12]}:suite-1'], est=None, actual_usd=None, job_id='j', stage='COMPLETED', state='closed'), **kv)
    with patched(cc, ROOT=H.S.r), patched(paidjob, records=lambda *a: [mk()]):
        expect(g.money(sha, 'suite-') == (0, 0, 1, True), f'a record with no estimate and no cost: {g.money(sha, "suite-")}')
    other = fx.tmp('ys_gate_'); (other / 'sessions').mkdir()
    (other / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\n2026-12-25T10:00:00Z,b,youtube-studio,huggingface,a ACTUAL (x),,0.25,x\n')
    with patched(cc, ROOT=H.S.r), patched(paidjob, records=lambda *a: [mk(root=str(other), est=0.5)]):
        expect(g.money(sha, 'suite-') == (0.5, 0.25, 1, False), f'the row in the launching work copy is read: {g.money(sha, "suite-")}')
    with patched(cc, ROOT=H.S.r), patched(paidjob, records=lambda *a: [mk(actual_usd=None, est=0.5), mk(tag='b', actual_usd=0.1, est=0.5)]):
        expect(g.money(sha, 'suite-') == (1.0, 0.1, 2, True), f'one cost still to come among others: {g.money(sha, "suite-")}')
    H = real(**{'repeat-1of2': 'down'}); code, out = H.gate(); expect('(without --again); nothing is launched for it' in out, f'hint when pending: {out}')
    H = real(**{'repeat-1of2': 'lost'}); code, out = H.gate(); expect('(without --again); nothing is launched for it' not in out and '--again launches again only what broke' in out, f'no pending hint when nothing is pending: {out}')
    saved = json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text()); expect([p['pending'] for p in saved['parts']] == [False, False], f'the saved parts say whether a result is pending: {saved}')
    H = real(**{'suite-2of2': 'down'}); H.gate(); saved = json.loads((H.S.r / 'WORK/cloud_gate' / H.sha / 'gate.json').read_text()); expect([p['pending'] for p in saved['parts']] == [True, False], f'the suite part too: {saved}')


def test_the_gate_names_what_it_saw_red():
    red_shard = dict(steps=[step_(name='tests/test_a.py #1', ok=False, rc=1)])
    H = real(**{'suite-2of2': red_shard, 'suite-1of2': 'running'}); code, out = H.gate()
    expect(code == 3 and '; already red: suite-2of2: tests/test_a.py #1: ' in out, f'running, with a red already seen: {out}')
    H = real(**{'suite-1of2': 'running'}); code, out = H.gate(); expect(code == 3 and 'already red' not in out, f'running with nothing red says none: {out}')
    H = real(**{'suite-2of2': red_shard}); code, out = H.gate(); H.results.update(good()); code2, out2 = H.gate()
    row = next(l for l in out.split('\n') if l.startswith('  a  ')); expect(row.count('suite-2of2: tests/test_a.py #1') == 1, f'the red is named once: {row}')
    row = next(l for l in out2.split('\n') if l.startswith('  a  ')); expect('an earlier run of this commit was red, and that stands: SUITE FAIL' in row and row.count('suite-2of2: tests/test_a.py #1') >= 1, f'and again later: {row}')
    with H.on(): kept = json.loads(g.record_of(H.sha).read_text())['failed']['a']
    expect(sorted(kept) == ['suite', 'suite-2of2'], f'the record keeps the line and each red shard: {kept}')


def test_again_of_a_suite_by_hand():
    """`cloud_checks.py suite --again`: what is launched again, what is forgotten of the old run, how long it waits, which record the figures come from"""
    old = {'suite-1of2': RED(), 'suite-2of2': of()}; asked = []; waits = []; launched = []
    def launch_shards(api, o, sha, branch, url, pick=()):
        asked.append(pick); launched[:] = pick
        return [(dict(tag=c, job_id='j-' + c, stage='COMPLETED'), c) for c in old]
    def wait(api, rec, seconds):
        waits.append((rec['tag'], seconds)); return None if rec['tag'] == 'suite-1of2' and launched and seconds >= 0 and len(asked) > 1 else rec
    with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=launch_shards, wait=wait, judge=lambda a, d, c, s: old[c], files_at=lambda s: [], ROOT=fx.tmp('ys_gate_')), patched(paidjob, find=lambda **k: None):
        code, out = said(cc.suite_in_shards, None, types.SimpleNamespace(commit='HEAD', wait=30, again=True))
    expect(asked == [(), ('suite-1of2', 'suite-2of2')], f'by hand, every shard whose answer can be read is launched again: {asked}')
    expect(code == 3 and 'RED' not in out, f'the answer of a run that was launched again is forgotten: {code} {out}')
    expect(max(s for _, s in waits) > 20, f'it waits what it was told to wait: {waits}')
    one, two = of(), of(); one.result.update(check='suite-1of2'); two.result.update(check='suite-2of2', shard='1/1', durations={'tests/test_a.py': 1.0})
    old.update({'suite-1of2': one, 'suite-2of2': two}); asked.clear(); launched.clear()
    with patched(cc, pushed_commit=lambda c: ('s' * 40, 'b', 'u'), launch_shards=launch_shards, wait=lambda a, r, s: r, judge=lambda a, d, c, s: old[c], files_at=lambda s: ['tests/test_a.py'], ROOT=fx.tmp('ys_gate_')), \
            patched(paidjob, find=lambda tag: dict(tag=tag, job_id='now-' + tag, stage='COMPLETED', actual_usd=0.25)):
        code, out = said(cc.suite_in_shards, None, types.SimpleNamespace(commit='HEAD', wait=0, again=False))
    expect(code == 0 and out.rstrip().endswith('$0.5000') and 'job now-suite-1of2,' in out and '$0.2500' in out, f'the figures are those of the record as it is now: {out}')


def test_the_suite_is_announced_once():
    o = types.SimpleNamespace(shards=None, jobs=[dict(check='suite-ci', part={}, key_part={}, mode='shard', timeout=900)], timeout=None, flavor='cpu-basic', source='x')
    with patched(cc, cost_of=lambda *a: (1.0, 0.01, 0.02), launch_job=lambda *a, **k: {}, files_at=lambda s: []):
        first = said(cc.launch_shards, None, o, 's' * 40, 'b', 'u')[1]
        again = said(cc.launch_shards, None, o, 's' * 40, 'b', 'u', pick=('suite-ci',))[1]
    expect(first.startswith('suite of ssssssssssss') and again == '', f'the size and worst case are printed for the suite, not again for a relaunch: {first!r} {again!r}')


def test_more_edges():
    expect(str(cc.Pending('words', ['l'])) == 'words' and str(cc.Lost('words', ['l'])) == 'words', 'an exception says its words, not its parts')
    expect(cc.log_reds(['', 'x', 'y YS-RED T ["a", 1, []]'], 'T') == [], 'no line without the mark at its start is a red line')
    x = cc.outcome('COMPLETED', dict(ok=False, error=None, steps=[dict(name='a', ok=False, rc=1)]), None)
    expect(cc.red_line(x) == 'a: exit 1', f'a red step with no failing lines: {cc.red_line(x)}')
    full = [step_(name=f'f #{k + 1}') for k in range(10)]; full[-1].update(ok=False, rc=137, none='killed')
    expect(g.judge_repeat('f', full)[0] == 'NO VERDICT', 'a killed run is no run')
    x = cc.outcome('COMPLETED', dict(ok=False, error=None, steps=None), None)
    with patched(cc, wait=lambda a, r, s: r, judge=lambda *a: x), patched(g, remember=lambda *a: None):
        judged, _, broken = g.gather(None, 's', dict(recs={'r': {}}, times=10), [dict(check='r', mode='repeat', part=dict(files=['t']))])
    expect(broken == ['r: the result is not ok and names no red test'], f'a result with no step list and no error: {broken}')
    job = types.SimpleNamespace(id='j1', labels={'ys_run': 'r1'}, status=types.SimpleNamespace(stage='COMPLETED'))
    for extra in ({}, dict(created_at=None)):
        recs = []
        with patched(paidjob, save=recs.append, _row=lambda *a, **k: None, write_actual=lambda *a: None, ledger=lambda r: None):
            paidjob.adopt(None, types.SimpleNamespace(**vars(job), **extra), kind='check', video='repo-checks', key='k', items=['x'], flavor='f', price_h=1.0, timeout=60, est=0.001, what='w', branch='b')
        expect(recs[-1]['created'].startswith('20') and recs[-1]['created'].endswith('Z'), f'a job with no time of its own is stamped now: {recs[-1]["created"]}')


if __name__ == '__main__': fx.main(globals(), "what a job's end means (the table, pending, red in a log, the whole ledger)")
