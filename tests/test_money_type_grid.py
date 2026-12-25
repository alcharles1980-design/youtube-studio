"""The type grid (attack pass 2, the class "a raw traceback where a named refusal is owed"): every entry a launcher or a command can reach on the money paths, asked with
every value of a grid of wrong types for every argument, every setting it reads and every field of a run record it counts. The only ends allowed are a result, a named
refusal (SystemExit or paidjob.Stop that carries words) or, for the engine, a STOP brake / its named exit. Any other exception type fails the test, and so does a launch.
Nothing is launched, nothing is spent: scratch ledger, scratch settings, scratch run records, a stand-in for the hub. Run: python3 tests/test_money_type_grid.py"""
import contextlib, io, json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import test_test_budget as T
from test_test_budget import scratch, rec, SETTINGS, LINE, KIND, VIDEO, HEAD
import engine, paidjob, spend_guard, cloud_render, tooling_spend

HUGE = 10 ** 400
GRID = (('None', None), ('a word', 'word'), ('a list', [1]), ('a dict', {'a': 1}), ('True', True), ('NaN', float('nan')), ('inf', float('inf')), ('a negative', -1), ('a 400-digit integer', HUGE))
FULL = dict(SETTINGS, tooling_budget_usd=10, wip_limit=2, cloud_timeout_s=1800, cloud_jobs_max=8, cloud_workers_per_job=4, max_fix_rounds=7, formula_share_warn=0.5, channel_created=False,
            start_without_asking=False, next_topic_asked='', last_policy_check='2026-12-13', policy_check_every_days=60, last_demand_scan='2026-12-13', demand_scan_every_days=31, default_path='cloud', run_limit_basis='estimate')
COUNT = dict(cases=0, entries=set())
LAUNCHED = []


class Job:
    id = 'job0'; labels = {}; status = None; durations = None; started_at = None; finished_at = None


class Api:
    """the hub's stand-in: nothing is listed, and a job that is asked for is recorded as a launch (a failure of the grid, unless the case is a sound one)"""
    def list_jobs(self, **k): return []
    def inspect_job(self, **k): return Job()
    def cancel_job(self, **k): return None
    def list_jobs_hardware(self): return []


def said(answer):
    """spend_guard.check answers (message or None, numbers): a message is its refusal"""
    if answer[0]: raise SystemExit(answer[0])
    return answer


def end_of(entry, case, call):
    """run one case -> 'result' or 'refusal'; anything else raises AssertionError naming the entry and the case"""
    COUNT['cases'] += 1; COUNT['entries'].add(entry)
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): call()
    except SystemExit as e:      # paidjob.Stop is one
        assert isinstance(e.code, str) and len(e.code.split()) >= 3, f'{entry}, {case}: stopped without words ({e.code!r})'; return 'refusal'
    except BaseException as e: raise AssertionError(f'{entry}, {case}: ended in a raw {type(e).__name__} ({str(e)[:120]}), not in a result or a named refusal')
    return 'result'


def grid(entry, good, call, keys=None, must_refuse=(), sound='result'):
    """`call(**good)` with each key of `keys` (default: all) set in turn to each grid value. A key in must_refuse may never end in a result."""
    assert end_of(entry, 'the sound case', lambda: call(**good)) == sound, f'{entry}: the sound case does not end in a {sound}'
    for k in (keys or good):
        for name, v in GRID:
            got = end_of(entry, f'{k} = {name}', lambda: call(**dict(good, **{k: v})))
            assert not (got == 'result' and k in must_refuse), f'{entry}: {k} = {name} went ahead'


def start_args(**kw): return dict(dict(kind='image', video=VIDEO, key='k1', items=['a'], flavor='cpu-upgrade', price_h=0.03, timeout=600, est=0.01, what='a picture run'), **kw)


def test_every_argument_of_every_entry():
    with scratch([(VIDEO, 1.00), (LINE, 1.00)], settings=FULL) as d:
        grid('spend_guard.check', dict(worst=0.18, video=VIDEO, approval='', kind=None, today=None, rows=None), lambda **k: said(spend_guard.check(**k)), must_refuse=('worst',))
        grid('spend_guard.check (a repo test run)', dict(worst=0.18, video=LINE, approval=None, kind=KIND), lambda **k: said(spend_guard.check(**k)), must_refuse=('worst', 'kind'))
        grid('spend_guard.check (past the run limit, an approval named: the approval path)', dict(worst=3.5, video=VIDEO, approval='the spend', kind=None, today=None, rows=None, verify=None), lambda **k: said(spend_guard.check(**k)), sound='refusal', must_refuse=('worst', 'video', 'approval', 'kind', 'today', 'rows', 'verify'))
        grid('paidjob.guard (past the run limit, an approval named)', dict(worst=3.5, video=VIDEO, approval='the spend', skip=(), kind='image'), lambda **k: paidjob.guard(**k), sound='refusal', must_refuse=('worst', 'video', 'approval', 'kind'))
        for i, name in enumerate(('logged for the video', 'logged for the month', 'the budget', 'the month budget')):
            grid(f'spend_guard.check spent[{i}] ({name})', dict(v=(1.0, 1.0, 7.5, 40.0)[i]), lambda v: said(spend_guard.check(0.18, VIDEO, spent=tuple(v if j == i else x for j, x in enumerate((1.0, 1.0, 7.5, 40.0))))), must_refuse=('v',) if i < 2 else ())
        grid('spend_guard.check spent', dict(spent=(1.0, 1.0, 7.5, 40.0)), lambda spent: said(spend_guard.check(0.18, VIDEO, spent=spent)))      # None is the default: the ledger is read
        grid('spend_guard.limit_of', dict(zip(('s', 'key'), (dict(FULL), 'run_limit_usd'))), lambda **k: spend_guard.limit_of(**k), must_refuse=('s', 'key'))
        grid('spend_guard.worst_case', dict(flavor='t4-small', timeout=600, jobs=1), lambda **k: spend_guard.worst_case(**k), must_refuse=('flavor',))
        grid('spend_guard.ledger', dict(path=d / 'sessions/costs.csv'), lambda **k: spend_guard.ledger(**k), keys=('path',))
        grid('paidjob.guard', dict(worst=0.18, video=VIDEO, approval='', skip=(), kind='image'), lambda **k: paidjob.guard(**k), must_refuse=('worst',))      # a word is a video's name
        grid('paidjob.guard (a repo test run)', dict(worst=0.18, video=LINE, approval=None, kind=KIND), lambda **k: paidjob.guard(**k), must_refuse=('worst', 'kind'))
        grid('cloud_render.guard', dict(est=0.01, worst=0.18, jobs=1, tooling=False, spend_now=0.0, video=None), lambda **k: cloud_render.guard(**k), must_refuse=('est', 'worst'))
        grid('cloud_render.guard (tooling)', dict(est=0.01, worst=0.18, jobs=1, tooling=True, spend_now=0.0), lambda **k: cloud_render.guard(**k), must_refuse=('est', 'worst'))
        grid('cloud_render.video_guard', dict(video=pathlib.Path('content') / VIDEO, worst=0.18, spend_now=0.0), lambda **k: cloud_render.video_guard(**k))
        grid('cloud_render.whole_setting', dict(zip(('key', 'default', 'top'), ('absent', 1800, 14400))), lambda **k: cloud_render.whole_setting(**k), must_refuse=('default',), keys=('default',))      # top is a constant of the code
        grid('tooling_spend.room', dict(usd=0.01, costs=None, rows=None), lambda **k: tooling_spend.room(**k), must_refuse=('usd',))
        grid('tooling_spend.total', dict(costs=None, rows=None), lambda **k: tooling_spend.total(**k))
    for k in ('what', 'usd', 'branch', 'costs'):
        for name, v in GRID:
            with scratch(settings=FULL) as d:
                good = dict(what='a build', usd=0.01, branch='ops/x', costs=d / 'sessions/costs.csv')
                got = end_of('tooling_spend.add', f'{k} = {name}', lambda: tooling_spend.add(**dict(good, **{k: v})))
                assert (d / 'sessions/costs.csv').read_text() == HEAD or (got == 'result' and len(spend_guard.ledger()) == 1), f'tooling_spend.add, {k} = {name}: a row the guard cannot read was written'
    for k in start_args():
        for name, v in GRID:
            text = name == 'a word' and k in ('kind', 'video', 'key', 'flavor', 'what')      # a word is a sound name
            with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                del LAUNCHED[:]
                got = end_of('paidjob.start', f'{k} = {name}', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), **start_args(**{k: v})))
                if text: assert got == 'result' and len(LAUNCHED) == 1, f'paidjob.start, {k} = a word is a sound launch: {got}'
                else: assert got == 'refusal' and not LAUNCHED and not list((d / 'runs').glob('*.json')) and (d / 'sessions/costs.csv').read_text().count('\n') == 2, f'paidjob.start, {k} = {name}: {got}, launched {len(LAUNCHED)}, or a record or a row was left'
            with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                got = end_of('paidjob.adopt', f'{k} = {name}', lambda: paidjob.adopt(Api(), Job(), **start_args(**{k: v})))
                assert text or (got == 'refusal' and not list((d / 'runs').glob('*.json'))), f'paidjob.adopt, {k} = {name}: a record was made from a description that is not one'
    more = dict(branch=('ops/x', ('None', 'a word')), approved_by=('Albert 21 Dec 2026', ('None', 'a word')), sigs=({'a': 'f1'}, ('None', 'a dict')), prepare=((lambda tag: None), ('None',)), money=((lambda worst: 'ok: judged'), ('None',)), create=(None, ()))
    for k, (good, sound_names) in more.items():      # what real launchers also hand to start() and adopt(): each is checked BEFORE the launch, so no record is left that a later launch calls damaged
        for name, v in GRID:
            with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                del LAUNCHED[:]; kw = dict(create=lambda *a: LAUNCHED.append(a) or Job()); kw[k] = v
                got = end_of('paidjob.start', f'{k} = {name}', lambda: paidjob.start(Api(), **start_args(), **kw))
                if name in sound_names: assert got == 'result' and len(LAUNCHED) == 1, f'paidjob.start, {k} = {name} is a sound launch: {got}'
                else: assert got == 'refusal' and not LAUNCHED and not list((d / 'runs').glob('*.json')) and (d / 'sessions/costs.csv').read_text().count('\n') == 2, f'paidjob.start, {k} = {name}: {got}, launched {len(LAUNCHED)}, or a record or a row was left'
                end_of('paidjob.guard after it', f'{k} = {name}', lambda: paidjob.guard(0.01, VIDEO, None, kind='image')) == 'result' or (_ for _ in ()).throw(AssertionError(f'paidjob.start with {k} = {name} left something that stops the next launch'))
            if k in ('branch', 'approved_by', 'sigs'):
                with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                    got = end_of('paidjob.adopt', f'{k} = {name}', lambda: paidjob.adopt(Api(), Job(), **start_args(), **{k: v}))
                    assert name in sound_names or (got == 'refusal' and not list((d / 'runs').glob('*.json'))), f'paidjob.adopt, {k} = {name}: a record was made'
                    assert end_of('paidjob.guard after it', f'adopt {k} = {name}', lambda: paidjob.guard(0.01, VIDEO, None, kind='image')) == 'result', f'paidjob.adopt with {k} = {name} left a record the guard calls damaged'
    for k, v in (('kind', ' '), ('video', '\t'), ('flavor', ''), ('what', '  '), ('branch', ' '), ('approved_by', ''), ('timeout', 0), ('timeout', 24 * 3600 + 1), ('timeout', 0.5)):      # blank names, and a timeout outside 1 s to a day
        with scratch([(VIDEO, 1.00)], settings=FULL) as d:
            del LAUNCHED[:]; got = end_of('paidjob.start', f'{k} = {v!r}', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), **start_args(**{k: v})))
            assert got == 'refusal' and not LAUNCHED and not list((d / 'runs').glob('*.json')), f'paidjob.start with {k} = {v!r}: {got}'
    for name, answer in (('a number', 5), ('None', None), ('an empty line', ''), ('a blank line', '  '), ('a list', ['ok'])):      # another money rule that does not answer with its line of figures
        with scratch([(VIDEO, 1.00)], settings=FULL) as d:
            del LAUNCHED[:]; got = end_of('paidjob.start', f'a money rule that answers {name}', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), money=lambda w: answer, **start_args()))
            assert got == 'refusal' and not LAUNCHED and not list((d / 'runs').glob('*.json')) and (d / 'sessions/costs.csv').read_text().count('\n') == 2, (name, got)
    with scratch([(VIDEO, 1.00)], settings=FULL):
        del LAUNCHED[:]; assert end_of('paidjob.start', 'the sound case', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), **start_args())) == 'result' and len(LAUNCHED) == 1, 'the sound launch must go ahead'


def test_every_setting_every_entry_reads():
    entries = (('paidjob.guard (video)', lambda: paidjob.guard(0.18, VIDEO, None, kind='image')), ('paidjob.guard (test run)', lambda: paidjob.guard(0.18, LINE, None, kind=KIND)),
               ('paidjob.require_on', paidjob.require_on), ('paidjob.off_reason', paidjob.off_reason), ('paidjob.status', paidjob.status), ('paidjob.reconcile', lambda: paidjob.reconcile(Api())),
               ('paidjob.start', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), **start_args())),
               ('spend_guard.check', lambda: spend_guard.check(0.18, VIDEO)), ('spend_guard.LIMIT', lambda: spend_guard.LIMIT),
               ('cloud_render.guard', lambda: cloud_render.guard(0.01, 0.18, 1, video=pathlib.Path('content') / VIDEO)), ('cloud_render.guard (tooling)', lambda: cloud_render.guard(0.01, 0.18, 1, tooling=True)),
               ('cloud_render.timeouts', lambda: cloud_render.timeouts([2.0])), ('cloud_render.workers_per_job', cloud_render.workers_per_job), ('cloud_render.whole_setting(jobs)', lambda: cloud_render.whole_setting('cloud_jobs_max', 8)),
               ('tooling_spend.room', lambda: tooling_spend.room(0.01)), ('tooling_spend.cap', tooling_spend.cap), ('engine.round_limit', engine.round_limit))
    money_keys = ('run_limit_usd', 'video_budget_usd', 'month_budget_usd', 'test_month_budget_usd', 'tooling_budget_usd', 'paid_jobs', 'cloud_timeout_s', 'cloud_jobs_max', 'cloud_workers_per_job', 'max_fix_rounds')
    real = cloud_render.settings
    try:
        for key in money_keys:
            for name, v in GRID:
                s = dict(FULL, **{key: v})
                with scratch([(VIDEO, 1.00)], [rec('open1', worst=0.25, est=0.01)], settings=s) as d:
                    cloud_render.settings = lambda: engine.load_settings(d / 'ops/engine.json')      # the cloud render reads the same scratch file
                    for entry, call in entries:
                        del LAUNCHED[:]; got = end_of(entry, f'setting {key} = {name}', call)
                        if entry == 'paidjob.start' and key in ('run_limit_usd', 'video_budget_usd', 'month_budget_usd', 'paid_jobs'): assert got == 'refusal' and not LAUNCHED, f'paidjob.start with {key} = {name} launched'
        for name, v in GRID + (('an empty object', {}), ('text that is not JSON', '{'), ('a key twice', 'TWICE'), ('an empty file', '')):      # the whole FILE holding the value
            with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                (d / 'ops/engine.json').write_text('{"paid_jobs": "on", "run_limit_usd": 3, "run_limit_usd": 30}' if v == 'TWICE' else v if name in ('text that is not JSON', 'an empty file') else json.dumps(v))
                cloud_render.settings = lambda: engine.load_settings(d / 'ops/engine.json')
                for entry, call in entries:
                    del LAUNCHED[:]; got = end_of(entry, f'the settings file holding {name}', call)
                    if entry not in ('paidjob.off_reason', 'paidjob.status', 'paidjob.reconcile') and name not in ('an empty object', 'a dict') or entry in ('paidjob.start', 'paidjob.require_on'):
                        assert got == 'refusal' and not LAUNCHED, f'{entry} with the settings file holding {name}: {got}'
                assert 'paid jobs are OFF' in (paidjob.off_reason() or ''), name
    finally: cloud_render.settings = real
    with scratch(settings=FULL) as d:
        (d / 'ops/engine.json').write_text(json.dumps(FULL)[:-1] + ', "test_month_budget_usd": 200, "run_limit_usd": 30}')
        out = T.refused('a key written twice', 25, LINE, None, kind=KIND); assert out.startswith("REFUSED: ops/engine.json cannot be read (ValueError: ops/engine.json has the key 'test_month_budget_usd' twice"), f'the refusal says which key: {out}'
        try: engine.load_settings(d / 'ops/engine.json'); raise AssertionError('a key written twice was read')
        except ValueError as e: assert "has the key 'test_month_budget_usd' twice" in str(e), e


def test_every_field_of_a_run_record():
    whole = dict(rec('r1', video=VIDEO, worst=0.5, est=0.01), price_h=0.03, timeout=600, flavor='cpu-upgrade', branch='ops/x', job_id='job0', stage='RUNNING', launching=None, fetched=False, fetches=True)
    readers = (('paidjob.guard', lambda: paidjob.guard(0.18, VIDEO, None, kind='image'), True), ('paidjob.records', paidjob.records, True), ('paidjob.find', lambda: paidjob.find(tag='r1'), True),
               ('cloud_render.video_guard', lambda: cloud_render.video_guard(pathlib.Path('content') / VIDEO, 0.18), True), ('paidjob.status', paidjob.status, False), ('paidjob.reconcile', lambda: paidjob.reconcile(Api()), False),
               ('paidjob.start', lambda: paidjob.start(Api(), create=lambda *a: LAUNCHED.append(a) or Job(), **start_args(key='other', items=['b'])), True))
    for field in sorted(whole) + ['root', 'actual_written', 'actual_usd', 'minutes']:
        for name, v in GRID + (('missing', T.MISSING),):
            body = {k: x for k, x in dict(whole, **{field: v}).items() if x is not T.MISSING}
            with scratch([(VIDEO, 1.00)], settings=FULL) as d:
                (d / 'runs/r1.json').write_text(json.dumps(body))
                for entry, call, strict in readers:
                    del LAUNCHED[:]; end_of(entry, f'record field {field} = {name}', call)
    for mins, price in [(m, p) for m in (None, 'word', float('nan'), float('inf'), -1, True, HUGE, [1], 5.0) for p in (None, 'word', float('nan'), float('inf'), -1, True, HUGE, [1], T.MISSING, 0.03)]:
        with scratch(settings=FULL) as d:
            r = {k: x for k, x in dict(whole, price_h=price).items() if x is not T.MISSING}; real = paidjob.running_minutes; paidjob.running_minutes = lambda j: mins
            try: end_of('paidjob.write_actual', f'running time {mins!r}, price {price!r}', lambda: paidjob.write_actual(Api(), r, 'COMPLETED'))
            finally: paidjob.running_minutes = real
            sound = (mins, price) == (5.0, 0.03); assert r['minutes'] == (5.0 if sound else None) and (('5.0 min' in spend_guard.ledger()[0]['what']) if sound else ('None min, charged at the worst case' in spend_guard.ledger()[0]['what'])), f'write_actual with running time {mins!r}: the row and the record say what was known: {spend_guard.ledger()[0]["what"]}'
            rows = spend_guard.ledger(); assert len(rows) == 1 and float(rows[0]['actual_usd']) == (0.0025 if (mins, price) == (5.0, 0.03) else 0.5), f'write_actual with running time {mins!r} and price {price!r} wrote {rows[0]["actual_usd"] if rows else None}: a time or price that is not one is charged at the worst case'


def test_every_setting_the_engine_reads():
    """engine check / board / next / start with each setting of each wrong type: a named exit or a STOP brake, never a raw error. The videos are left out so each run is quick;
    tests/test_test_budget.py runs the same on the repo's own videos."""
    real = engine.video_dirs; engine.video_dirs = lambda: []
    try:
        for key in sorted(engine.DEFAULTS):
            for name, v in GRID:
                with scratch(settings=dict(FULL, **{key: v})):
                    for cmd in (['check'], ['check', '--json'], ['board'], ['next'], ['start', '1', '--dry-run']):
                        out = io.StringIO(); COUNT['cases'] += 1; COUNT['entries'].add('engine ' + cmd[0])
                        try:
                            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()): rc = engine.main(cmd)
                        except SystemExit as e: rc = e.code; assert isinstance(rc, (str, int)) and (not isinstance(rc, str) or rc.startswith('engine: ')), (key, name, cmd, rc)
                        except BaseException as e: raise AssertionError(f'engine {" ".join(cmd)}, setting {key} = {name}: ended in a raw {type(e).__name__} ({str(e)[:120]})')
                        if cmd == ['check'] and key in engine.BRAKE_LIMITS + ('wip_limit',) + engine.NUMBER_SETTINGS:
                            assert (rc == 1 and f'STOP  ops/engine.json {key} is ' in out.getvalue()), f'engine check, {key} = {name}: no STOP brake (exit {rc}): {out.getvalue()[:300]}'
    finally: engine.video_dirs = real



def test_abandon_and_a_check_of_an_approval_row_that_is_not_one():
    whole = dict(rec('r1', video=VIDEO, worst=0.5, est=0.01), price_h=0.03, timeout=600, job_id=None, stage=None, launching=None)
    for name, v in GRID + (('a tag no run has', 'nosuch'),):
        with scratch([(VIDEO, 1.00)], [whole], settings=FULL) as d:
            got = end_of('paidjob.abandon', f'tag = {name}', lambda: paidjob.abandon(Api(), v)); assert json.loads((d / 'runs/r1.json').read_text())['state'] == 'open', f'abandon with tag = {name} closed another run'
    with scratch([(VIDEO, 1.00)], [whole], settings=FULL) as d:
        with contextlib.redirect_stdout(io.StringIO()): rc = paidjob.abandon(Api(), 'r1')
        assert rc == 0 and json.loads((d / 'runs/r1.json').read_text())['state'] == 'closed' and len(spend_guard.ledger()) == 2, 'the sound case: a run that never launched is closed with its $0 row'
    with scratch([(VIDEO, 1.00)], settings=FULL):
        for name, v in GRID[1:]:      # None is the default: approve.py's own check
            try: spend_guard.check(0.18, VIDEO, verify=v); raise AssertionError(f'verify = {name} went ahead')
            except SystemExit as e: assert str(e).startswith('REFUSED: the check of an approval row was handed to the money guard'), (name, e)
            COUNT['cases'] += 1; COUNT['entries'].add('spend_guard.check verify')
        assert spend_guard.check(0.18, VIDEO, verify=lambda r: None)[0] is None


if __name__ == '__main__':
    only = sys.argv[1:]; fails = []; real_ledger = (ROOT / 'sessions/costs.csv').read_bytes()
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            try: f(); print('ok   ' + n)
            except BaseException as e: fails.append(n); print(f'FAIL {n}: {type(e).__name__}: {e}')
    if (ROOT / 'sessions/costs.csv').read_bytes() != real_ledger: fails.append('the real ledger'); print('FAIL the repo\'s own sessions/costs.csv was written to by a test case')
    print(f"type grid: {len(COUNT['entries'])} entries, {len(GRID)} values, {COUNT['cases']} cases; " + (f'{len(fails)} FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
