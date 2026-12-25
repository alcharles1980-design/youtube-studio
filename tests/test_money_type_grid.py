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
        out = T.refused('a key written twice', 25, LINE, None, kind=KIND); assert "has the key 'test_month_budget_usd' twice" in out or 'cannot be read (ValueError)' in out, out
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
                        if cmd == ['check'] and key in engine.BRAKE_LIMITS + ('wip_limit',) + engine.NUMBER_SETTINGS and not (key == 'wip_limit' and False):
                            sound = key in engine.NUMBER_SETTINGS + ('wip_limit',) and name == 'True' and False
                            assert sound or (rc == 1 and f'STOP  ops/engine.json {key} is ' in out.getvalue()), f'engine check, {key} = {name}: no STOP brake (exit {rc}): {out.getvalue()[:300]}'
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


CLI_FILES = ('scripts/tooling_spend.py', 'scripts/engine.py', 'scripts/clock.py', 'scripts/approve.py', 'pipeline/spend_guard.py', 'pipeline/paidjob.py', 'pipeline/qa/spend.py')
WORDS = (('empty', ''), ('a word', 'word'), ('nan', 'nan'), ('inf', 'inf'), ('-1', '-1'), ('a 400-digit number', '9' * 400))


def test_the_command_lines_end_in_an_exit_code_and_a_named_line():
    """pipeline/spend_guard.py and scripts/tooling_spend.py as commands, in a scratch copy of the repo's money files: every argument position with every wrong word, an
    argument missing, one too many. Exit 0, 1 or 2, a line that says why when it is not 0, never a traceback, and the ledger is only ever given a row the guard can read."""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_cli_grid_'))
    try:
        for f in CLI_FILES: (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, d / f)
        for sub in ('ops', 'sessions', 'memory'): (d / sub).mkdir()
        (d / 'ops/engine.json').write_text(json.dumps(FULL)); ledger = d / 'sessions/costs.csv'; ledger.write_text(HEAD)

        def run(entry, case, *argv, want=None):
            COUNT['cases'] += 1; COUNT['entries'].add(entry)
            r = subprocess.run([sys.executable, '-B', *argv], cwd=d, capture_output=True, text=True, timeout=60); out = r.stdout + r.stderr
            assert 'Traceback' not in out and r.returncode in (0, 1, 2), f'{entry}, {case}: exit {r.returncode}: {out[-300:]}'
            assert r.returncode == 0 or any(w in out for w in ('REFUSED', 'error:', 'usage:')), f'{entry}, {case}: exit {r.returncode} with no line that says why: {out[-300:]}'
            assert want is None or r.returncode == want, f'{entry}, {case}: exit {r.returncode}, not {want}: {out[-300:]}'
            assert spend_guard.ledger(ledger) is not None      # whatever was written, the guard can read it
            return r.returncode, out
        sg, ts = 'pipeline/spend_guard.py', 'scripts/tooling_spend.py'
        assert run(sg, 'the sound case', sg, 't4-small', '600', '--jobs', '1', '--video', VIDEO, want=0)[1].count('ok: within the limits') == 1
        good = ['t4-small', '600', '--jobs', '1', '--video', VIDEO, '--approval', 'the spend']
        for pos, what in ((0, 'the flavor'), (1, 'the timeout'), (3, '--jobs'), (5, '--video'), (7, '--approval')):
            for name, w in WORDS:
                argv = list(good); argv[pos] = w
                rc, out = run(sg, f'{what} = {name}', sg, *argv); assert rc != 0 or pos in (5, 7), f'{sg}: {what} = {name} was accepted: {out[-200:]}'
        run(sg, 'no arguments', sg, want=2); run(sg, 'the timeout missing', sg, 't4-small', want=2); run(sg, 'an argument too many', sg, 't4-small', '600', 'more', want=2)
        run(sg, '--jobs with no value', sg, 't4-small', '600', '--jobs', want=2); run(sg, 'a flag it does not know', sg, 't4-small', '600', '--kind', 'check', want=2)
        rc, out = run(sg, 'the test line named on the command line', sg, 't4-small', '600', '--video', LINE, want=1); assert 'repo-checks is the test line' in out, out
        assert run(ts, 'the sound case', ts, want=0)[1].startswith('tooling $0.00 of $10.00')
        for name, w in WORDS:
            rc, out = run(ts, f'room {name}', ts, 'room', w); assert rc == 1 and 'REFUSED' in out, (name, rc, out[-200:])
            rc, out = run(ts, f'add x {name}', ts, 'add', 'x', w); assert rc == 1 and 'REFUSED' in out and ledger.read_text() == HEAD, (name, rc, out[-200:])
            rc, out = run(ts, f'add {name} 0.01', ts, 'add', w, '0.01'); assert (rc == 1 and ledger.read_text() == HEAD) or (name != 'empty' and rc == 0), (name, rc, out[-200:])
            ledger.write_text(HEAD)
            rc, out = run(ts, f'a first word of {name}', ts, w); assert rc == 1 and 'REFUSED: tooling_spend.py takes' in out, (name, rc, out[-200:])
        for case, argv in (('room with no amount', ['room']), ('add with no amount', ['add', 'x']), ('add with nothing', ['add']), ('room with a word too many', ['room', '0.01', 'more']), ('add with a word too many', ['add', 'x', '0.01', 'more'])):
            rc, out = run(ts, case, ts, *argv); assert rc == 1 and 'REFUSED: tooling_spend.py takes' in out and ledger.read_text() == HEAD, (case, rc, out[-200:])
        assert run(ts, 'room 0.01', ts, 'room', '0.01', want=0) and run(ts, 'room 10.01', ts, 'room', '10.01', want=1)[1].count('past the $10 cap') == 1
        assert run(ts, 'add x 0.25', ts, 'add', 'x', '0.25', want=0) and len(spend_guard.ledger(ledger)) == 1 and run(ts, 'the total after it', ts, want=0)[1].startswith('tooling $0.25 of $10.00')
        for text in ('[1, 2]', 'null', '{', '{"run_limit_usd": 3, "run_limit_usd": 30}'):
            (d / 'ops/engine.json').write_text(text)
            for entry, argv in ((sg, [sg, 't4-small', '600']), (ts, [ts]), (ts, [ts, 'room', '0.01'])):
                rc, out = run(entry, f'the settings file holding {text}', *argv); assert rc == 1 and 'REFUSED: ops/engine.json cannot be read' in out, (text, argv, rc, out[-200:])
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    only = sys.argv[1:]; fails = []; real_ledger = (ROOT / 'sessions/costs.csv').read_bytes()
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            try: f(); print('ok   ' + n)
            except BaseException as e: fails.append(n); print(f'FAIL {n}: {type(e).__name__}: {e}')
    if (ROOT / 'sessions/costs.csv').read_bytes() != real_ledger: fails.append('the real ledger'); print('FAIL the repo\'s own sessions/costs.csv was written to by a test case')
    print(f"type grid: {len(COUNT['entries'])} entries, {len(GRID)} values, {COUNT['cases']} cases; " + (f'{len(fails)} FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
