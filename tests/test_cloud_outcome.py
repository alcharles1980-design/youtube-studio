"""What a job's end means (cloud_checks.outcome) and what the suite and the ten runs do with it. NOTHING IS LAUNCHED AND NOTHING IS SPENT: the launcher is stood in for,
collecting and judging are the real code on a stand-in hub. Run: python3 tests/test_cloud_outcome.py"""
import contextlib, csv, io, itertools, json, pathlib, sys, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect, git, patched
import cloud_checks as cc, cloud_gate as g, paidjob
from test_cloud_gate import Hub, ten, steps


def red_line(tag, name='tests/test_mod.py #3', rc=1, say='AssertionError: the flake'): return f'YS-RED {tag} ' + json.dumps([name, rc, [say]])


class NotThere(Exception):
    response = types.SimpleNamespace(status_code=404)


class Real(Hub):
    """the launcher stood in for, cloud_checks' own collect, judge and suite on a stand-in hub. self.results[check]: a result dict, 'down' (the download fails for now),
    'lost' (no result file), 'running'. self.logs[check]: the job log, or an exception."""
    def __init__(self, **results):
        super().__init__(**results); self.logs = {}; self.stage = {}
        self.api = types.SimpleNamespace(list_jobs=lambda labels=None: [], fetch_job_logs=self.log)

    def log(self, job_id):
        l = self.logs.get(job_id.removeprefix('job-'), ['the container ran out of memory'])
        if isinstance(l, Exception): raise l
        return l

    def launch_job(self, api, o, sha, video, check, *a, **k):
        super().launch_job(api, o, sha, video, check, *a, **k)
        if o.again and check in self.after: self.results[check] = self.after[check]
        return dict(tag='run-' + check, job_id='job-' + check, state='closed', stage=self.stage.get(check, 'COMPLETED'))

    after = {}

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


if __name__ == '__main__': fx.main(globals(), "what a job's end means (the table, pending, red in a log, the whole ledger)")
