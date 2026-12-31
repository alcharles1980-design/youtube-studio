"""Paid repo test runs have their OWN budget line (Albert, 24 Dec 2026, 16:42 ET: "Make test budget 20"): spend booked under 'repo-checks' is judged against
ops/engine.json test_month_budget_usd a calendar month, not against the video budget; the run limit and the month budget still hold, and every other video keeps its budget.
The line belongs to the kind of job (the check launcher's), not to the name: every other launcher that gives the name is refused.
A month is the UTC month of the clock that stamps rows and records (attack pass 1); a limit, a settings file or a ledger the guard cannot read refuses by name.
The real guard (pipeline/paidjob.py guard -> pipeline/spend_guard.py) runs on a scratch ledger, scratch settings and scratch run records. Nothing is launched, nothing is spent.
Run: python3 tests/test_test_budget.py [test name ...]"""
import contextlib, datetime, importlib, json, pathlib, re, subprocess, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('pipeline', 'pipeline/qa', 'pipeline/render', 'pipeline/voice', 'scripts'): sys.path.insert(0, str(ROOT / _d))
try: from huggingface_hub import HfApi as _HfApi      # noqa: F401  (a package a sandbox user cannot read imports as an empty one: ask for the name itself)
except ImportError:      # a stand-in at the boundary: nothing here calls the hub, but pipeline/imagery/_hfjob.py imports three names from it when it is imported (a sandbox user cannot read the installed package)
    sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=lambda *a, **k: None, get_token=lambda *a, **k: None, hf_hub_download=None, CommitOperationAdd=None)
import approve, clock, engine, paidjob, spend_guard

TODAY = datetime.date(2026, 12, 24)      # the US Eastern day: it dates approvals only
NOW = '2026-12-24T17:00:00Z'             # paidjob.now_utc(): its month is the guard's month
LINE, KIND = spend_guard.TEST_LINE, spend_guard.TEST_KIND
NAMED = 'repo-checks is the test line: only repo test runs book against it'
VIDEO = '2026-12-01-budget-fixture'
HEAD = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'
SETTINGS = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, test_month_budget_usd=20, paid_jobs='on')


@contextlib.contextmanager
def scratch(rows=(), records=(), settings=None, now=NOW, today=TODAY, ledger=None):
    """rows: (video name, dollars[, 'YYYY-MM' of the row or its whole UTC stamp]) in this work copy's ledger; records: run records as paidjob saves them (shared by every
    work copy); now / today: the two clocks; ledger: the ledger file's whole text in place of rows (False: no file)"""
    stamp = lambda i, r: (r[2] if len(r) > 2 and len(r[2]) > 7 else f'{(r[2] if len(r) > 2 else "2026-12")}-10T00:00:0{i % 10}Z')
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_testbudget_')); (d / 'sessions').mkdir(); (d / 'runs').mkdir(); (d / 'ops').mkdir()
    if ledger is None: ledger = HEAD + ''.join(f'{stamp(i, r)},ops/x,youtube-studio,huggingface,earlier{i} [{r[0]}],{r[1]},,x\n' for i, r in enumerate(rows))
    if ledger is not False: (d / 'sessions/costs.csv').write_bytes(ledger if isinstance(ledger, bytes) else ledger.encode())
    (d / 'ops/engine.json').write_text(json.dumps(SETTINGS if settings is None else settings))
    for r in records: (d / 'runs' / f"{r['tag']}.json").write_text(json.dumps(r))
    old = (engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows, paidjob.now_utc)
    engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows, paidjob.now_utc = d / 'sessions/costs.csv', d / 'ops/engine.json', d, (lambda: d / 'runs'), (lambda: today), (lambda *a: []), (lambda: now)
    try: yield d
    finally: engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows, paidjob.now_utc = old


def rec(tag, video=LINE, worst=0.0, est=0.0, created='2026-12-20T00:00:00Z', actual=None, root='/another/work/copy'):
    return dict(tag=tag, key=tag, kind='check', video=video, items=[], worst=worst, est=est, created=created, state='open' if actual is None else 'closed', root=root,
                actual_written=actual is not None, actual_usd=actual)


def ask(worst=0.18, video=LINE, kind=KIND, approval=None):
    """-> (allowed, the guard's text): the line of numbers when allowed, the whole refusal when not. A video's launch states its own kind of job, as paidjob.start does."""
    try: return True, paidjob.guard(worst, video, approval, kind=kind if video == LINE else 'image')
    except paidjob.Stop as e: return False, str(e)


def test_a_repo_test_run_is_judged_against_its_own_line_not_the_video_budget():
    with scratch([(LINE, 9.00)]):
        ok, out = ask(); msg, nums = spend_guard.check(0.18, LINE, kind=KIND)
        assert msg is None and nums == out, f'check() asked directly about a repo test run reads the same line as the guard: {msg} / {nums} / {out}'
    assert ok, f'$9.00 of repo test runs this month + $0.18 is under the $20 line and was refused: {out}'
    assert 'logged for repo test runs this month $9.00' in out and '$3.00 a run, $20.00 a month for repo test runs, $40.00 a month)' in out and 'a video' not in out, f'the line does not name the limits that applied: {out}'


def test_above_the_line_is_refused_and_the_refusal_names_the_test_budget():
    with scratch([(LINE, 19.90)]): ok, out = ask()
    assert not ok and out.startswith('REFUSED: $19.90 already logged for repo test runs this month plus $0.18 would pass the $20.00 test budget for the month, and there is no recorded approval ('), out
    assert 'video budget' not in out and '$20.00 a month for repo test runs' in out and out.endswith('Nothing was uploaded or launched.'), out
    assert 'cloud_checks.py takes no --approval' in out and 'next UTC month' in out and 'test_month_budget_usd' in out, f'the refusal must say what can really be done about it: {out}'


def test_exactly_twenty_dollars_is_allowed_and_a_cent_more_is_not():
    with scratch([(LINE, 19.82)]): ok, out = ask()
    assert ok, f'$19.82 + $0.18 is exactly $20.00, at the line, and was refused: {out}'
    with scratch([(LINE, 19.83)]): ok, out = ask()
    assert not ok and 'test budget' in out, f'$19.83 + $0.18 is $20.01 and went ahead: {out}'


def test_last_months_repo_test_runs_do_not_count():
    with scratch([(LINE, 19.95, '2026-11'), (LINE, 1.00)], [rec('old', actual=19.95, created='2026-11-30T23:00:00Z')]): ok, out = ask()
    assert ok and 'logged for repo test runs this month $1.00' in out, f"November's rows and November's job of another work copy were counted in December: {out}"


def test_an_open_job_is_counted_at_its_worst_case():
    with scratch([(LINE, 19.00)], [rec('open1', worst=0.80, est=0.01)]): ok, out = ask()
    assert ok and 'repo test runs this month $19.80' in out, f'$19.00 + an open job at its worst case $0.80 + $0.18 is $19.98: {out}'
    with scratch([(LINE, 19.00)], [rec('open1', worst=0.90, est=0.01)]): ok, out = ask()
    assert not ok and 'test budget' in out, f'$19.00 + an open job at its worst case $0.90 + $0.18 is past $20 and went ahead: {out}'
    with scratch([(LINE, 19.00)], [rec('open1', worst=0.90, est=0.01, created='2026-11-30T23:59:00Z')]): ok, out = ask()
    assert not ok and 'test budget' in out, f'an open job launched last month is still money that may be owed, and it was not counted: {out}'


def test_a_finished_job_of_another_work_copy_is_counted():
    with scratch([(LINE, 19.00)], [rec('there', actual=0.95)]): ok, out = ask()
    assert not ok and '$19.95 already logged for repo test runs this month' in out, f"another work copy's finished job ($0.95, not in this ledger) was not counted: {out}"
    with scratch([(LINE, 19.00)], [rec('there', actual=0.80)]): ok, out = ask()
    assert ok, out


def test_an_ordinary_video_is_still_held_to_its_own_budget():
    with scratch([(VIDEO, 7.40)]): ok, out = ask(video=VIDEO)
    assert not ok and 'already logged for this video plus $0.18 would pass the $7.50 video budget' in out and '$3.00 a run, $7.50 a video, $40.00 a month)' in out and 'test' not in out and '--approval' not in out, out
    with scratch([(VIDEO, 7.32)]): ok, out = ask(video=VIDEO)
    assert ok and out.startswith('logged for this video $7.32, logged this month $7.32, '), out


def test_repo_test_spend_reaches_a_video_only_through_the_month_budget():
    with scratch([(VIDEO, 1.00), (LINE, 19.99)], [rec('open1', worst=0.50)]): ok, out = ask(video=VIDEO)
    assert ok and 'logged for this video $1.00' in out and 'logged this month $21.49' in out, f'a full test line must not hold a video back (and must show in the month): {out}'
    with scratch([(VIDEO, 1.00)], [rec('old', actual=30.00, created='2026-11-30T23:00:00Z'), rec('oldv', video='another-video', actual=30.00, created='2026-11-30T23:00:00Z')]): ok, out = ask(video=VIDEO)
    assert ok and 'logged this month $1.00' in out, f"last month's finished jobs of another work copy were counted in this month's $40: {out}"
    with scratch([(VIDEO, 1.00), (LINE, 19.90), ('another-video', 18.95)]): ok, out = ask(video=VIDEO)
    assert not ok and 'would pass the $40.00 month budget' in out and 'video budget' not in out and 'test budget' not in out, out


def test_the_run_limit_and_the_month_budget_still_refuse_a_repo_test_run():
    with scratch(): ok, out = ask(3.01)
    assert not ok and 'its worst case $3.01 is above the $3.00 limit' in out and 'test budget' not in out, out
    with scratch([('another-video', 39.90)]): ok, out = ask()
    assert not ok and '$39.90 already logged this month plus $0.18 would pass the $40.00 month budget' in out and 'test budget' not in out, out
    with scratch([(LINE, 19.90), ('another-video', 20.00)]): ok, out = ask()
    assert not ok and 'test budget' in out and 'month budget' in out, f'both lines are passed and both must be named: {out}'


def refused(why, *a, **k):
    """the guard must stop with its own named refusal (paidjob.Stop), never go ahead and never end in a raw error -> the refusal's text"""
    try: out = paidjob.guard(*a, **k)
    except paidjob.Stop as e: return str(e)
    except BaseException as e: raise AssertionError(f'{why}: ended in {type(e).__name__} ({e}), not in a named refusal')
    raise AssertionError(f'{why}: the guard went ahead: {out}')


MISSING = object()
BAD_LIMITS = (float('nan'), 'nan', float('inf'), 'inf', '-inf', -1, 0, None, [], {}, 'twenty', '$20', 1e9, 1000.01, '')


def test_every_limit_must_be_a_finite_number_above_zero_and_under_the_ceiling():
    """one reader (spend_guard.limit_of) for the run limit, the video budget, the test line and the month budget: a NaN made every comparison false"""
    for key in ('run_limit_usd', 'video_budget_usd', 'month_budget_usd', 'test_month_budget_usd'):
        for bad in BAD_LIMITS + ((MISSING,) if key == 'test_month_budget_usd' else ()):      # the other three have a built-in figure in scripts/engine.py when the key is missing
            s = {k: v for k, v in SETTINGS.items() if k != key}
            if bad is not MISSING: s[key] = bad
            with scratch([(LINE, 19.95), (VIDEO, 7.45)], settings=s):
                if key != 'video_budget_usd': out = refused(f'{key} = {bad!r}, a repo test run', 0.18, LINE, None, kind=KIND); assert out.startswith(f'REFUSED: ops/engine.json {key} is ') and out.endswith('Nothing was uploaded or launched.'), out
                if key != 'test_month_budget_usd': out = refused(f'{key} = {bad!r}, a video', 0.18, VIDEO, None, kind='image'); assert out.startswith(f'REFUSED: ops/engine.json {key} is '), out
                else: assert not ask(video=VIDEO)[0] and 'video budget' in ask(video=VIDEO)[1], 'a video launch does not read the test line: it is judged (and here refused at $7.45) on its own budget'
        for good in (1000, '20', 20.0, ' 20 ', 0.01):
            with scratch(settings=dict(SETTINGS, **{key: good})): assert ask(worst=0.005)[0] and ask(worst=0.005, video=VIDEO)[0], (key, good)
    import cloud_render
    real = cloud_render.settings
    try:
        for key in ('run_limit_usd', 'month_budget_usd'):      # the cloud render's own guard reads these two itself: the same reader
            for bad in BAD_LIMITS:
                cloud_render.settings = lambda: dict(real(), **{key: bad})
                with scratch():
                    try: got = cloud_render.guard(0.01, 0.18, 1); raise AssertionError(f'cloud render, {key} = {bad!r}: went ahead: {got}')
                    except SystemExit as e: assert str(e).startswith(f'REFUSED: ops/engine.json {key} is '), (key, bad, e)
    finally: cloud_render.settings = real
    with scratch(settings=SETTINGS) as d:
        (d / 'ops/engine.json').write_text('{"run_limit_usd": 3,')
        out = refused('a settings file cut short', 0.18, LINE, None, kind=KIND); assert out.startswith('REFUSED: ops/engine.json cannot be read'), out
        out = refused('a settings file cut short, a video', 0.18, VIDEO, None, kind='image'); assert out.startswith('REFUSED: ops/engine.json cannot be read'), out


def test_nothing_is_read_at_import():
    """a broken settings file must not stop an import of the guard or of the check launcher (its --help, a collect of a paid job, cloud_tail's import)"""
    import cloud_checks
    with scratch() as d:
        (d / 'ops/engine.json').write_text('{"run_limit_usd": "three"}')
        importlib.reload(spend_guard); importlib.reload(cloud_checks)
        assert 'LIMIT' not in vars(spend_guard), 'the run limit is a module constant again: it is read at import'
        try: spend_guard.LIMIT; raise AssertionError('a run limit that is a word was read as a number')
        except SystemExit as e: assert 'run_limit_usd' in str(e), e
        refused('a run limit that is a word', 0.18, LINE, None, kind=KIND)
    with scratch(): assert spend_guard.LIMIT == 3 and ask()[0]


def test_the_month_is_the_utc_month_of_the_clock_that_stamps_rows_and_records():
    """attack pass 1, first row: with the US Eastern day as the month, everything finished in the last Eastern hours of a month was stamped next month and was in no total"""
    eve = dict(now='2027-01-01T01:00:00Z', today=datetime.date(2026, 12, 31))      # 20:00 ET on 31 Dec: the last Eastern evening of the month and of the year, the first UTC hour of January
    with scratch([(LINE, 19.50, '2026-12'), (LINE, 19.50, '2027-01-01T00:10:00Z')], **eve):
        ok, out = ask(); assert ok and 'repo test runs this month $19.50' in out and 'logged this month $19.50' in out, f"January's rows are the line's; December's are not: {out}"
        ok, out = ask(0.60); assert not ok and '$19.50 already logged for repo test runs this month' in out, f'runs finished after UTC midnight were in no total: {out}'
    with scratch([(LINE, 19.50, '2027-01-01T00:10:00Z')], [rec('there', actual=0.45, created='2027-01-01T00:30:00Z')], **eve):
        ok, out = ask(); assert not ok and '$19.95 already logged for repo test runs this month' in out, f"another work copy's job finished after UTC midnight was in no total: {out}"
    with scratch([(LINE, 19.50, '2027-01-01T00:10:00Z')], [rec('dec', actual=0.45, created='2026-12-31T23:50:00Z')], **eve):
        ok, out = ask(); assert ok and '$19.50' in out, f"December's finished job of another work copy is not January's: {out}"
    with scratch([('another-video', 39.50, '2027-01-01T00:10:00Z'), (VIDEO, 0.10, '2026-12')], [rec('there', video='another-video', actual=0.45, created='2027-01-01T00:30:00Z')], **eve):
        ok, out = ask(video=VIDEO); assert not ok and '$39.95 already logged this month plus $0.18 would pass the $40.00 month budget' in out, f'the same hours on the $40 month budget: {out}'
    last = dict(now='2026-12-31T23:30:00Z', today=datetime.date(2026, 12, 31))      # the last UTC hour of the year: still December everywhere
    with scratch([(LINE, 19.90, '2026-12-31T23:00:00Z'), (LINE, 5.00, '2027-01-01T00:00:00Z')], **last):
        ok, out = ask(); assert not ok and '$19.90 already logged for repo test runs this month' in out, out
    first = dict(now='2026-12-01T00:30:00Z', today=datetime.date(2026, 11, 30))      # the first UTC hour of a month, the Eastern day still in the month before
    with scratch([(LINE, 19.95, '2026-11-30T23:59:59Z'), (LINE, 1.00, '2026-12-01T00:00:00Z')], [rec('nov', actual=5.00, created='2026-11-30T23:59:59Z'), rec('open', worst=0.50, created='2026-11-30T23:59:00Z')], **first):
        ok, out = ask(); assert ok and 'repo test runs this month $1.50' in out and 'logged this month $1.50' in out, f"a full November line must not hold December's first run; an open job still counts: {out}"
    with scratch([(LINE, 19.95, '2026-11-30T23:59:59Z')], **first):
        with approved(date='30 Nov 2026'): ok, out = ask(worst=3.01, approval='repo test runs'); assert ok, f'an approval is dated by the US Eastern day, as before: {out}'
    import cloud_render
    with scratch([('another-video', 39.90, '2027-01-01T00:10:00Z')], **eve): ok, lines = cloud_render.guard(0.01, 0.18, 1); assert not ok and 'month budget' in ' '.join(lines), ('the cloud render reads the same month', lines)
    assert spend_guard.month_now.__code__.co_names[-1] == 'now_utc' or 'now_utc' in spend_guard.month_now.__code__.co_names, 'the month comes from the clock that stamps rows and records'


LEDGERS = (('missing', False, 'is missing'), ('empty', '', 'does not start with its header line'), ('its header line lost', '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [repo-checks],19.95,,x\n', 'does not start with its header line'),
           ('another header', 'utc,branch,project,what,usd\n', 'does not start with its header line'), ('not text', b'\xff\xfe\x00\x81binary', 'cannot be read as the ledger'), ('a folder', 'folder', 'cannot be read as the ledger'))


def test_a_ledger_that_cannot_be_read_as_the_ledger_refuses_by_name():
    """attack pass 1, third row: a missing, empty or headerless ledger read as $0.00 and allowed the launch"""
    import cloud_render
    for name, text, why in LEDGERS:
        with scratch(ledger=False if text == 'folder' else text) as d:
            if text == 'folder': (d / 'sessions/costs.csv').mkdir()
            for video, kind in ((LINE, KIND), (VIDEO, 'image')):
                out = refused(f'the ledger {name}, {video}', 0.18, video, None, kind=kind); assert out.startswith('REFUSED: sessions/costs.csv ' + why) and out.endswith('Nothing was uploaded or launched.'), (name, out)
            for call in (lambda: spend_guard.check(0.18, VIDEO), lambda: spend_guard.check(0.18, LINE, kind=KIND), lambda: cloud_render.guard(0.01, 0.18, 1), lambda: cloud_render.guard(0.01, 0.18, 1, video=pathlib.Path('content') / VIDEO)):
                try: got = call(); raise AssertionError(f'the ledger {name}: a direct caller of the guard went ahead: {got}')
                except SystemExit as e: assert str(e).startswith('REFUSED: sessions/costs.csv ' + why), (name, e)
    assert len(spend_guard.ledger()) > 500 and paidjob.guard(0.0001, VIDEO, None, kind='image'), "the repo's own ledger must pass"


ROW = '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [repo-checks],{est},{act},x\n'
BAD_CELLS = ('$19.95', '"19,95"', '19.95 USD', 'nan', 'NaN', 'inf', '-inf', '-19.95', '-0.006', '1e999', 'x', '1_9.95', '+19.95', '1\u0669.95', '\uff11\uff19.95', '0x13', '19.95.1', '1e', '--1', 'Infinity')
BAD_ROWS = (('2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [repo-checks]\n', 'row 3 has 5 cells, not 8'), ('2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [repo-checks],19.95,,x,more\n', 'row 3 has 9 cells, not 8'),
            ('2026-12-10T00:00:00Z,ops/x,,huggingface,earlier [repo-checks],19.95,,x\n', 'row 3 names no project'), ('10 Dec 2026,ops/x,youtube-studio,huggingface,earlier [repo-checks],19.95,,x\n', 'row 3 has no UTC stamp'),
            (',ops/x,youtube-studio,huggingface,earlier [repo-checks],19.95,,x\n', 'row 3 has no UTC stamp'))


def test_a_ledger_row_with_an_amount_that_is_not_an_amount_refuses_and_names_the_row():
    """attack pass 1, fourth row: a currency mark, a decimal comma or a unit counted as $0.00, "nan" made the total nan (every later launch allowed), a negative row lowered the line"""
    good = ROW.format(est='0.10', act='')
    for cell in BAD_CELLS:
        for col in ('est', 'act'):
            with scratch(ledger=HEAD + good + ROW.format(**{'est': '', 'act': '', col: cell})):
                col = {'act': 'actual'}.get(col, col)
                for video, kind in ((LINE, KIND), (VIDEO, 'image')):
                    out = refused(f'{col} cell {cell}, {video}', 0.18, video, None, kind=kind); assert out.startswith(f'REFUSED: sessions/costs.csv row 3: {col}_usd is ') and 'Nothing was uploaded or launched.' in out, (cell, out)
    for row, why in BAD_ROWS:
        with scratch(ledger=HEAD + good + row): out = refused(why, 0.18, LINE, None, kind=KIND); assert out.startswith('REFUSED: sessions/costs.csv ' + why), (why, out)
    for cell, total in (('-0.0003', '0.10'), ('-0.005', '0.10'), (' 5 ', '5.10'), ('0', '0.10'), ('5e0', '5.10'), ('.5', '0.60'), ('5.', '5.10'), ('05.00', '5.10'), ('5E-1', '0.60')):      # rounding dust down to minus half a cent passes: the real ledger has an estimate of -0.0003
        with scratch(ledger=HEAD + good + ROW.format(est=cell, act='') + '\n'): ok, out = ask(); assert ok and f'repo test runs this month ${total}' in out, (cell, out)
    with scratch(ledger=HEAD + good + '2026-12-10T00:00:00Z,ops/x,another-project,huggingface,theirs [repo-checks],19.95,,x\n'): ok, out = ask(); assert ok and '$0.10' in out, f"another project's row is not ours: {out}"
    assert spend_guard.DUST == 0.005
    page = (ROOT / 'docs/CLOUD_CHECKS.md').read_text(); assert f'at most ${spend_guard.LIMIT_CEILING:,.0f} (the ceiling' in page and 'minus half a cent' in page and 'UTC month of the clock' in page, 'the page states the ceiling, the dust bound and the month'


def test_the_figure_is_written_once():
    real = json.loads((ROOT / 'ops/engine.json').read_text())
    assert real['test_month_budget_usd'] == 30 and real['run_limit_usd'] < real['test_month_budget_usd'] < real['month_budget_usd'], real
    assert 'test_month_budget_usd' not in engine.DEFAULTS, 'the figure lives in ops/engine.json only: a second copy can go stale'
    code = (ROOT / 'pipeline/spend_guard.py').read_text() + (ROOT / 'pipeline/paidjob.py').read_text() + (ROOT / 'pipeline/cloud_checks.py').read_text()
    assert not re.search(rf"=\s*{real['test_month_budget_usd']:g}(\.0+)?\s*(#|$)", code, re.M), 'a second copy of the figure in the code'
    doc = [l for l in (ROOT / 'docs/CLOUD_CHECKS.md').read_text().splitlines() if l.startswith('- ') and '`repo-checks`' in l and 'test_month_budget_usd' in l]
    assert len(doc) == 1 and f"${real['test_month_budget_usd']:g} a UTC month" in doc[0] and f"${real['run_limit_usd']:g} run limit" in doc[0] and f"${real['month_budget_usd']:g} month budget" in doc[0], doc


def test_the_name_is_one_name():
    import cloud_checks
    assert cloud_checks.REPO_VIDEO == spend_guard.TEST_LINE == 'repo-checks' and cloud_checks.KIND == spend_guard.TEST_KIND == 'check'
    src = (ROOT / 'pipeline/cloud_checks.py').read_text(); assert 'REPO_VIDEO = spend_guard.TEST_LINE ' in src and 'KIND = spend_guard.TEST_KIND ' in src, 'the check launcher must take the name and the kind from the guard, not hold copies'


APPROVAL = dict(date='24 Dec 2026', video=LINE, box='Albert approves spend on repo test runs, up to $25 this run and this month', words='yes', yn='yes', source='chat')


@contextlib.contextmanager
def approved(**kw):
    old = approve.ledger_rows, approve.row_problem; approve.ledger_rows, approve.row_problem = (lambda *a: [dict(APPROVAL, **kw)]), (lambda r: None)
    try: yield
    finally: approve.ledger_rows, approve.row_problem = old


def test_the_name_alone_is_refused_wherever_a_launch_can_give_it():
    """the line belongs to what the job is: every way a launch that is not a repo test run can name the test line, with an empty ledger (nothing else could refuse)"""
    import hf_wan_launch
    sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/render')); import launch_job, cloud_render
    with scratch():
        for kind in (None, '', 'wan', 'image', 'voice', 'tail', 'Check', 'check '):
            ok, out = ask(kind=kind); assert not ok and out.startswith('REFUSED: ' + NAMED) and out.endswith('Nothing was uploaded or launched.'), (kind, out)
            msg, nums = spend_guard.check(0.18, LINE, kind=kind); assert msg and msg.startswith('REFUSED: ' + NAMED) and 'nothing was counted' in nums, (kind, msg, nums)
        try: paidjob.guard(0.18, LINE, None); raise AssertionError('paidjob.guard with no kind (as pipeline/imagery/gpu_images.py calls it) went ahead under the test line')
        except paidjob.Stop as e: assert NAMED in str(e), e
        msg, nums = spend_guard.check(0.18, LINE, spent=(0.0, 0.0, 20.0, 40.0)); assert msg and NAMED in msg, 'figures handed in by the caller must not get round the name'
        msg, nums = hf_wan_launch.guard(600, LINE); assert msg and NAMED in msg, ('the video clip launcher', msg)
        msg = launch_job.check_money(dict(est_min=1, worst_round=0.18, jobs=1), '', 1800, LINE); assert msg and NAMED in msg, ('the voice launcher', msg)
        good, line = cloud_render.video_guard(pathlib.Path('content') / LINE, 0.18); assert not good and NAMED in line, ('the cloud render', line)
        ok, lines = cloud_render.guard(0.01, 0.18, 1, video=pathlib.Path('content') / LINE); assert not ok and NAMED in ' '.join(lines), ('the cloud render', lines)
        with approved():
            ok, out = ask(kind='wan', approval='repo test runs'); assert not ok and NAMED in out, f'no approval lifts the refusal by name: {out}'
            msg, nums = spend_guard.check(0.18, LINE, 'repo test runs'); assert msg and NAMED in msg, msg
    p = subprocess.run([sys.executable, '-B', str(ROOT / 'pipeline/spend_guard.py'), 't4-small', '600', '--video', LINE], capture_output=True, text=True, timeout=60)
    assert p.returncode == 1 and NAMED in p.stdout, ('the command line', p.returncode, p.stdout[-300:], p.stderr[-300:])


def test_start_refuses_the_name_before_any_other_money_rule_and_before_anything_is_written():
    class Api:
        def list_jobs(self, **k): return []
    seen = []
    for kind, money in (('tail', lambda w: seen.append(w) or 'another money rule said yes'), ('wan', None)):
        with scratch() as d:
            try:
                paidjob.start(Api(), kind=kind, video=LINE, key='k', items=['i'], flavor='cpu-upgrade', price_h=0.03, timeout=600, est=0.01, what='x', create=lambda *a: seen.append('launched'), money=money)
                raise AssertionError(f'kind {kind}: a launch that is not a repo test run was started under the test line')
            except paidjob.Stop as e: assert NAMED in str(e), e
            assert not seen and not list((d / 'runs').glob('*.json')) and (d / 'sessions/costs.csv').read_text() == HEAD, (kind, seen, list((d / 'runs').iterdir()))


def test_a_recorded_approval_lifts_the_test_line_as_it_lifts_any_budget():
    """what the unchanged approval path does today: a row of memory/APPROVALS.md for the video repo-checks, answered yes, dated today, naming enough dollars and holding up under approve.py"""
    with scratch([(LINE, 19.90)]):
        ok, out = ask(approval='repo test runs'); assert not ok and 'test budget' in out and 'no row of memory/APPROVALS.md for repo-checks' in out, out
        with approved():
            ok, out = ask(approval='repo test runs'); assert ok and 'repo test runs this month $19.90' in out, out
            ok, out = ask(); assert not ok and 'no approval named' in out, f'the row must be named by the launch: {out}'
            ok, out = ask(worst=3.01, approval='repo test runs'); assert ok, f'$25 approved covers a $3.01 worst case: {out}'
        with approved(date='22 Dec 2026'):
            ok, out = ask(approval='repo test runs'); assert not ok and 'today and yesterday only' in out, out


# ---------- the siblings of attack pass 1 (the tooling cap, run records, figures handed to check(), the engine's brakes, the cloud render's own reads) ----------
def named(why, call, starts, exc=SystemExit):
    """the call must stop with a named refusal (SystemExit, or the class given) that starts with `starts`; never go ahead, never a raw error -> the refusal's text"""
    try: got = call()
    except exc as e:
        assert str(e).startswith(starts), f'{why}: refused, but not by the expected name: {e}'; return str(e)
    except BaseException as e: raise AssertionError(f'{why}: ended in {type(e).__name__} ({e}), not in a named refusal')
    raise AssertionError(f'{why}: went ahead: {got!r}')


TOOL = dict(SETTINGS, tooling_budget_usd=10)
TROW = '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,tooling: build ACTUAL,,{usd},x\n'


def test_the_tooling_cap_is_read_by_the_one_reader_and_never_at_import():
    """scripts/tooling_spend.py took NaN, inf, 0, a negative and a huge figure as the cap, and read a settings file it could not read (or one without the key) as $10"""
    import tooling_spend, cloud_render
    assert 'CAP' not in vars(tooling_spend) and '_cap' not in vars(tooling_spend), 'the cap is read when asked for, through spend_guard.limit_of, never at import'
    for bad in BAD_LIMITS + (MISSING,):
        s = dict(SETTINGS) if bad is MISSING else dict(TOOL, tooling_budget_usd=bad)
        with scratch(settings=s):
            for what, call in (('room', lambda: tooling_spend.room(0.01)), ('cap', tooling_spend.cap), ('CAP', lambda: tooling_spend.CAP), ('the cloud render', lambda: cloud_render.guard(0.01, 0.02, 1, tooling=True))):
                named(f'tooling_budget_usd = {bad!r}, {what}', call, 'REFUSED: ops/engine.json tooling_budget_usd is ')
    for text in ('{', '', '[1, 2]', '"ten"'):
        with scratch(settings=TOOL) as d:
            (d / 'ops/engine.json').write_text(text)
            for call in (lambda: tooling_spend.room(0.01), tooling_spend.cap, lambda: cloud_render.guard(0.01, 0.02, 1, tooling=True), lambda: cloud_render.guard(0.01, 0.02, 1)):
                named(f'ops/engine.json holding {text!r}', call, 'REFUSED: ops/engine.json cannot be read (')
    with scratch(settings=TOOL, ledger=HEAD + TROW.format(usd='9.90')):
        assert tooling_spend.cap() == tooling_spend.CAP == 10.0 and tooling_spend.total() == 9.90
        assert tooling_spend.room(0.10) and not tooling_spend.room(0.11), 'exactly at the cap fits, a cent more does not'
        ok, lines = cloud_render.guard(0.01, 0.11, 1, tooling=True); assert not ok and 'past the $10 cap' in ' '.join(lines), lines
        ok, lines = cloud_render.guard(0.01, 0.10, 1, tooling=True); assert ok and 'tooling so far $9.90 of $10' in ' '.join(lines), lines
        ok, lines = cloud_render.guard(0.01, 0.02, 1, tooling=True, spend_now=-0.05); assert ok, f'a run whose counted estimate is above what is left to launch asks the cap for $0, not for a negative amount: {lines}'
    for good, cap in (('10', 10.0), (12.5, 12.5), (1000, 1000.0)):
        with scratch(settings=dict(TOOL, tooling_budget_usd=good)): assert tooling_spend.cap() == cap
    assert tooling_spend.cap() == json.loads((ROOT / 'ops/engine.json').read_text())['tooling_budget_usd'] and tooling_spend.room(0.0001), "the repo's own cap and ledger must pass"


def test_the_tooling_sum_refuses_a_ledger_or_an_amount_it_cannot_read():
    """its sum over a missing, empty or headerless ledger read as $0.00 spent, so the cap never refused; `room nan` and `room -5` were taken"""
    import tooling_spend
    for name, text, why in LEDGERS:
        with scratch(settings=TOOL, ledger=False if text == 'folder' else text) as d:
            if text == 'folder': (d / 'sessions/costs.csv').mkdir()
            for what, call in (('room', lambda: tooling_spend.room(0.01)), ('total', tooling_spend.total)): named(f'the ledger {name}, {what}', call, 'REFUSED: sessions/costs.csv ' + why)
            other = d / 'sessions/costs.csv'; named(f'the ledger {name} given as costs=', lambda: tooling_spend.room(0.01, costs=other), f'REFUSED: {other} {why}')
            if text is False:
                named('a row added to a missing ledger', lambda: tooling_spend.add('x', 0.01, branch='b', costs=other), f'REFUSED: {other} is missing'); assert not other.exists(), 'a ledger with no header line was made'
    for cell in BAD_CELLS:
        with scratch(settings=TOOL, ledger=HEAD + TROW.format(usd=cell)): named(f'a tooling row of {cell}', lambda: tooling_spend.room(0.01), 'REFUSED: sessions/costs.csv row 2: actual_usd is ')
    with scratch(settings=TOOL) as d:
        f = d / 'sessions/costs.csv'
        for bad in (float('nan'), 'nan', float('inf'), '-inf', -5, '-0.01', 'x', '', None, [], '$1'):
            named(f'room({bad!r})', lambda: tooling_spend.room(bad), 'REFUSED: the amount asked of the tooling cap is ')
            named(f'add({bad!r})', lambda: tooling_spend.add('x', bad, branch='b', costs=f), 'REFUSED: the amount of a tooling row is '); assert f.read_text() == HEAD, f'add({bad!r}) wrote a row'
        tooling_spend.add('one', '0.25', branch='b', costs=f); tooling_spend.add('tooling: two', 0.5, branch='b', costs=f)
        assert f.read_text().count('\n') == 3 and '\r' not in f.read_text() and tooling_spend.total() == tooling_spend.total(costs=f) == 0.75 and len(spend_guard.ledger()) == 2, f.read_text()
        assert tooling_spend.room(9.25) and not tooling_spend.room(9.26)
        other = d / 'other.csv'; other.write_text(HEAD + TROW.format(usd='1.00')); assert tooling_spend.total(costs=other) == 1.00 and tooling_spend.total() == 0.75, 'costs= names the ledger that is read'
        other.write_text(TROW.format(usd='1.00')); named('costs= without its header', lambda: tooling_spend.total(costs=other), f'REFUSED: {other} does not start with its header line')


BAD_RECORDS = (('no created', dict(created=MISSING), '`created`'), ('created null', dict(created=None), '`created`'), ('created a number', dict(created=20261220), '`created`'), ('created not a stamp', dict(created='yesterday'), '`created`'),
               ('created a list', dict(created=['2026-12-20T00:00:00Z']), '`created`'), ('created cut short', dict(created='2026-12-20T00:00'), '`created`'), ('created in month 13', dict(created='2026-13-01T00:00:00Z'), '`created`'),
               ('created with an offset', dict(created='2026-12-31T19:30:00-05:00'), '`created`'), ('no worst', dict(worst=MISSING), '`worst`'), ('worst NaN', dict(worst=float('nan')), '`worst`'), ('worst inf', dict(worst=float('inf')), '`worst`'),
               ('worst a word', dict(worst='0.50'), '`worst`'), ('worst negative', dict(worst=-0.5), '`worst`'), ('worst null', dict(worst=None), '`worst`'), ('worst true', dict(worst=True), '`worst`'),
               ('no est', dict(est=MISSING), '`est`'), ('est NaN', dict(est=float('nan')), '`est`'), ('est a word', dict(est='x'), '`est`'), ('actual NaN', dict(actual_usd=float('nan'), actual_written=True, state='closed'), '`actual_usd`'),
               ('actual a word', dict(actual_usd='0.45', actual_written=True, state='closed'), '`actual_usd`'),
               ('timeout a word', dict(timeout='600'), '`timeout`'), ('timeout NaN', dict(timeout=float('nan')), '`timeout`'), ('timeout negative', dict(timeout=-5), '`timeout`'), ('timeout a list', dict(timeout=[600]), '`timeout`'),
               ('price a word', dict(price_h='0.03'), '`price_h`'), ('price NaN', dict(price_h=float('nan')), '`price_h`'), ('price negative', dict(price_h=-0.03), '`price_h`'), ('price true', dict(price_h=True), '`price_h`'),
               ('created in full-width digits', dict(created='\uff12\uff10\uff12\uff16-12-20T00:00:00Z'), '`created`'), ('created in Arabic digits', dict(created='2026-1\u0662-20T00:00:00Z'), '`created`'),
               ('job id a number', dict(job_id=5), '`job_id`'), ('branch a number', dict(branch=5), '`branch`'), ('root a list', dict(root=['/x']), '`root`'), ('items of numbers', dict(items=[1, 2]), '`items`'), ('not booked or booked unknown', dict(actual_written=None), '`actual_written`'), ('actual negative', dict(actual_usd=-1, actual_written=True, state='closed'), '`actual_usd`'),
               ('no video', dict(video=MISSING), '`video`'), ('an empty tag', dict(tag=''), '`tag`'), ('an empty kind', dict(kind=''), '`kind`'), ('an empty video', dict(video=''), '`video`'), ('video null', dict(video=None), '`video`'), ('no tag', dict(tag=MISSING), '`tag`'), ('no kind', dict(kind=MISSING), '`kind`'), ('no key', dict(key=MISSING), '`key`'),
               ('no state', dict(state=MISSING), '`state`'), ('state a word', dict(state='done'), '`state`'), ('items null', dict(items=None), '`items`'))


def test_a_run_record_without_its_fields_is_a_named_refusal_that_names_the_file():
    """a record with no `created` ended the money guard in a raw KeyError; a NaN worst case went into its sum (every launch then allowed)"""
    import cloud_render, io
    shapes = [(n, {k: v for k, v in dict(rec('bad', worst=0.5, est=0.01), **ch).items() if v is not MISSING}, field) for n, ch, field in BAD_RECORDS]
    shapes += [('a list', [1, 2], 'not a record'), ('a word', 'open', 'not a record'), ('null', None, 'not a record')]
    for name, body, field in shapes:
        with scratch([(LINE, 1.00)], [rec('good', worst=0.25, est=0.01)]) as d:
            f = d / 'runs/bad.json'; text = json.dumps(body); f.write_text(text)
            for video, kind in ((LINE, KIND), (VIDEO, 'image')):
                out = refused(f'a record with {name}, {video}', 0.18, video, None, kind=kind)
                assert out.startswith(f'REFUSED: the run record {f} is damaged (') and field in out and out.endswith('Nothing was uploaded or launched.'), (name, out)
            named(f'a record with {name}, the cloud render', lambda: cloud_render.video_guard(pathlib.Path('content') / VIDEO, 0.18), f'REFUSED: the run record {f} is damaged (', paidjob.Stop)
            named(f'a record with {name}, records()', paidjob.records, f'REFUSED: the run record {f} is damaged (', paidjob.Stop)
            named(f'a record with {name}, find()', lambda: paidjob.find(tag='good'), f'REFUSED: the run record {f} is damaged (', paidjob.Stop)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf): paidjob.status(); paidjob.reconcile(None)      # the list and the booking of the OTHER records still work, and say so loudly
            out = buf.getvalue(); assert out.count(f'DAMAGED RECORD, LEFT OUT: the run record {f} is damaged (') == 2 and field in out and '\ngood  check  ' in '\n' + out, (name, out)
            with contextlib.redirect_stdout(io.StringIO()): assert [r['tag'] for r in paidjob.records(loose=True)] == ['good'] and f.read_text() == text, 'a damaged record is never rewritten or deleted by a reader'
    with scratch([(LINE, 1.00)], [rec('good', worst=0.25, est=0.01)]) as d:
        (d / 'runs/half.json').write_text('{"tag": "half", ')
        out = refused('a record cut short', 0.18, LINE, None, kind=KIND); assert out.startswith(f"REFUSED: the run record {d / 'runs/half.json'} is damaged (it cannot be read"), out
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): paidjob.status()
        assert 'DAMAGED RECORD, LEFT OUT' in buf.getvalue() and 'good  check  ' in buf.getvalue(), buf.getvalue()
    with scratch([(LINE, 1.00)], [dict(rec('good', worst=0.25, est=0.01), timeout=600, price_h=0.03, job_id='j', branch='ops/x'), dict(rec('done', actual=0.45), timeout=600.0, price_h=0, job_id=None, branch=None), dict(rec('nokey', worst=0.1), key='')]): ok, out = ask(); assert ok and 'repo test runs this month $1.80' in out, f'whole records are counted as before: {out}'
    adopted = dict(rec('adopted', worst=0.30, est=0.01), state='closed', actual_written=True, actual_usd=None)      # closed in another work copy with no amount on the record (paidjob.adopt, the ACTUAL row already in its ledger)
    with scratch([(LINE, 19.60)], [adopted]): ok, out = ask(); assert not ok and '$19.90 already logged for repo test runs this month' in out, f'a closed job of another work copy with no amount counts at its worst case, never $0: {out}'
    with scratch(ledger=HEAD + ROW.format(est='19.60', act='') + '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,adopted ACTUAL (COMPLETED) [repo-checks],,0.30,x\n', records=[adopted]) as d:
        (d / 'runs/adopted.json').write_text(json.dumps(dict(adopted, root=str(d)))); ok, out = ask(worst=0.05); assert ok and 'repo test runs this month $19.90' in out, f"this work copy's own closed job, its ACTUAL row in its own ledger, is counted once: {out}"

BAD_AMOUNTS = (float('nan'), 'nan', float('inf'), '-inf', -1, -0.006, 'x', None, [], '$1')


def test_figures_handed_to_check_are_held_to_the_rules_of_the_ones_it_reads():
    """check(spent=...) took the caller's budgets and sums as they came: a NaN budget refused nothing, a negative sum made room"""
    import launch_job
    with scratch():
        for bad in BAD_LIMITS:
            named(f'a video budget of {bad!r} in spent', lambda: spend_guard.check(0.18, VIDEO, spent=(0.0, 0.0, bad, 40.0)), 'REFUSED: the video budget handed to the money guard is ')
            named(f'a test line of {bad!r} in spent', lambda: spend_guard.check(0.18, LINE, spent=(0.0, 0.0, bad, 40.0), kind=KIND), 'REFUSED: the test budget for the month handed to the money guard is ')
            named(f'a month budget of {bad!r} in spent', lambda: spend_guard.check(0.18, VIDEO, spent=(0.0, 0.0, 7.5, bad)), 'REFUSED: the month budget handed to the money guard is ')
            named(f'the voice launcher, a month budget of {bad!r}', lambda: launch_job.check_money(launch_job.costs(139, 1, 5400, 4), '', 5400, VIDEO, rows=[], spent=(0.0, 0.0, 5.0, bad)), 'REFUSED: the month budget handed to the money guard is ')
        for bad in BAD_AMOUNTS:
            named(f'{bad!r} logged for the video in spent', lambda: spend_guard.check(0.18, VIDEO, spent=(bad, 0.0, 7.5, 40.0)), 'REFUSED: the spend already logged for the video (handed to the money guard) is ')
            named(f'{bad!r} logged for repo test runs in spent', lambda: spend_guard.check(0.18, LINE, spent=(bad, 0.0, 20.0, 40.0), kind=KIND), 'REFUSED: the spend already logged for repo test runs (handed to the money guard) is ')
            named(f'{bad!r} logged for the month in spent', lambda: spend_guard.check(0.18, VIDEO, spent=(0.0, bad, 7.5, 40.0)), 'REFUSED: the spend already logged for the month (handed to the money guard) is ')
            named(f'a worst case of {bad!r}', lambda: spend_guard.check(bad, VIDEO, spent=(0.0, 0.0, 7.5, 40.0)), "REFUSED: this launch's worst case is ")
            named(f'a worst case of {bad!r}, the ledger read here', lambda: spend_guard.check(bad, VIDEO), "REFUSED: this launch's worst case is ")
            out = refused(f'a worst case of {bad!r} through the guard', bad, VIDEO, None, kind='image'); assert out.startswith("REFUSED: this launch's worst case is ") and out.endswith('Nothing was uploaded or launched.'), out
        for bad in ((1.0, 2.0, 3.0), (), 5, 'abc', (1, 2, 3, 4, 5)):
            named(f'spent = {bad!r}', lambda: spend_guard.check(0.18, VIDEO, spent=bad), 'REFUSED: the spend handed to the money guard is not its four figures')
        assert spend_guard.check(0.18, VIDEO, spent=(0.0, 0.0, 5.0, 40.0))[0] is None and spend_guard.check(0.18, VIDEO, spent=(-0.004, '1.5', 7.5, 1000))[0] is None and spend_guard.check(0, VIDEO, spent=(0, 0, 0.01, 0.01))[0] is None
        msg, nums = spend_guard.check(0.18, VIDEO, spent=(7.40, 0.0, 7.5, 40.0)); assert msg and 'would pass the $7.50 video budget' in msg, msg
        assert spend_guard.limit_value('20', 'x') == 20.0 and spend_guard.amount_value(' 5 ', 'x') == 5.0


def snap_of(**settings):
    s = {k: v for k, v in dict(dict(engine.DEFAULTS, video_budget_usd=7.5), **settings).items() if v is not MISSING}
    return dict(settings=s, wip=1, ready_to_upload=[], videos=[dict(folder=VIDEO, spent=1.0, open=2)], formula=dict(of=0, eli5=0), queue_albert=[])


def stops(snap, code): return [i for i in engine.brake_items(snap, TODAY)[0] if i['level'] == 'STOP' and i['code'] == code]


def test_a_brake_limit_the_engine_cannot_read_is_a_stop_brake_never_no_brake():
    """scripts/engine.py compared the spend with the settings as they came: a NaN month budget is above every spend (no brake), a word ended the engine in a raw TypeError"""
    import io
    codes = lambda snap: sorted({i['code'] for i in engine.brake_items(snap, TODAY)[0] if i['level'] == 'STOP'})
    with scratch([(VIDEO, 1.00)]):
        assert codes(snap_of()) == [], codes(snap_of())
        for key in engine.BRAKE_LIMITS:
            for bad in BAD_LIMITS + (MISSING,):
                got = stops(snap_of(**{key: bad}), 'bad-setting'); assert len(got) == 1 and got[0]['message'].startswith(f'ops/engine.json {key} is ') and 'nothing new starts' in got[0]['message'] and not got[0]['video'], (key, bad, got)
            for good in (1000, '40', 40.0, 0.01): assert not stops(snap_of(**{key: good}), 'bad-setting'), (key, good)
        for bad in (float('nan'), float('inf'), 'two', '2', None, -1, [], {}, True, MISSING):
            got = stops(snap_of(wip_limit=bad), 'bad-setting'); assert len(got) == 1 and got[0]['message'].startswith('ops/engine.json wip_limit is '), (bad, got)
        for good in (0, 1, 2, 2.0): assert not stops(snap_of(wip_limit=good), 'bad-setting'), good
        assert len(stops(snap_of(wip_limit='x', month_budget_usd=float('nan'), video_budget_usd=None, run_limit_usd=0), 'bad-setting')) == 4
        for key in ('wip_limit', 'video_budget_usd', 'month_budget_usd'): assert codes(snap_of(**{key: float('nan')})) == ['bad-setting'], f'{key}: the brake on a figure that cannot be read is the one named line, not also a comparison with the 0 that stands in for it: {codes(snap_of(**{key: float("nan")}))}'
        s, bad = engine.checked_limits(dict(engine.DEFAULTS, month_budget_usd='40', video_budget_usd=float('nan'))); assert s['month_budget_usd'] == 40.0 and s['video_budget_usd'] == 0 and [k for k, _ in bad] == ['video_budget_usd']
        assert codes(dict(snap_of(wip_limit=0), wip=1)) == ['wip-limit'] and codes(dict(snap_of(), wip=3)) == ['wip-limit']
    with scratch([(VIDEO, 40.00)]): assert codes(dict(snap_of(), videos=[])) == ['month-budget'], 'the brakes on good settings are the brakes as before'
    padded = HEAD + f'2026-12-10T00:00:00Z, ops/x, youtube-studio , huggingface, earlier [{VIDEO}], 40.00, , x\n'      # typed by hand with spaces: the money guard counts it, so the engine's own brakes must too
    with scratch(ledger=padded):
        assert len(engine.cost_rows()) == 1 and engine.month_spend('2026-12') == ('2026-12', 40.0) and engine.video_spend(VIDEO) == 40.0, (engine.cost_rows(), engine.month_spend('2026-12'))
        assert codes(dict(snap_of(), videos=[])) == ['month-budget'] and spend_guard.logged(VIDEO)[:2] == (40.0, 40.0), "a padded row is in the engine's month brake as it is in the guard's figure"
    with scratch(ledger=HEAD + '2026-12-10T00:00:00Z,ops/x,another-project,huggingface,theirs,40.00,,x\n'): assert engine.cost_rows() == [] and codes(dict(snap_of(), videos=[])) == []
    with scratch([(VIDEO, 1.00)]): assert codes(dict(snap_of(), videos=[dict(folder=VIDEO, spent=7.5, open=1)])) == ['video-budget']
    for cell in ('nan', 'inf'):      # the board's adder reads a cell as it comes: a NaN total is at or above no brake
        with scratch(ledger=HEAD + ROW.format(est=cell, act='')):
            got = stops(snap_of(), 'bad-ledger'); assert len(got) == 1 and 'not an amount' in got[0]['message'] and not got[0]['video'], (cell, got)
    with scratch([(VIDEO, 1.00)]):
        for bad in (float('nan'), float('inf'), -1.0, None, 'x'):
            got = stops(dict(snap_of(), videos=[dict(folder=VIDEO, spent=bad, open=1)]), 'bad-ledger'); assert len(got) == 1 and got[0]['video'] == VIDEO, (bad, got)
    for text in ('{', '[1, 2]', '"x"', '', '[' * 100000, '{"a": ' * 100000):
        with scratch() as d:
            (d / 'ops/engine.json').write_text(text); err = io.StringIO()
            named(f'the money guard with a settings file of {len(text)} characters', lambda: spend_guard.check(0.18, VIDEO), 'REFUSED: ops/engine.json cannot be read (')
            assert 'paid jobs are OFF (ops/engine.json cannot be read' in paidjob.off_reason()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()): rc = engine.main(['check'])
            assert rc == 2 and 'engine: could not read the repo' in err.getvalue(), (text, rc, err.getvalue())
            named(f'start with ops/engine.json holding {text!r}', lambda: engine.main(['start', '1', '--dry-run']), 'engine: could not read the repo')
    with scratch(settings=dict(SETTINGS, wip_limit='two', month_budget_usd=float('nan'))):      # the whole engine on the repo's own videos: the figures are checked where the settings are loaded
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()): rc = engine.main(['check'])
        assert rc in (1, 3) and 'STOP  ops/engine.json wip_limit is ' in out.getvalue() and 'STOP  ops/engine.json month_budget_usd is nan' in out.getvalue(), (rc, out.getvalue()[-600:])


class Hard:
    def __init__(self, name, cost, label='minute'): self.name, self.unit_cost_usd, self.unit_label = name, cost, label


class Hub:
    def __init__(self, *h): self.h = h
    def list_jobs_hardware(self): return list(self.h)


def test_the_cloud_render_refuses_a_figure_or_a_setting_that_is_not_one():
    """its guard compared an estimate and a worst case as they came (a NaN is over no limit), took a hub price of 0, and read a word in a sizing setting as a raw ValueError"""
    import cloud_render as C
    with scratch():
        for bad in BAD_AMOUNTS:
            named(f'an estimate of {bad!r}', lambda: C.guard(bad, 0.18, 1), "REFUSED: the cloud render's estimate is ")
            named(f'a worst case of {bad!r}', lambda: C.guard(0.01, bad, 1), "REFUSED: the cloud render's worst case is ")
        for bad in (float('nan'), float('inf'), float('-inf')): named(f'spend_now = {bad!r}', lambda: C.guard(0.01, 0.18, 1, spend_now=bad), 'REFUSED: the spend already counted for this run is ')
        ok, lines = C.guard(0.01, 0.18, 1, spend_now=-0.01); assert ok, lines
    real = C.settings
    try:
        for key, call in (('cloud_timeout_s', lambda: C.timeouts([2.0])), ('cloud_workers_per_job', C.workers_per_job), ('cloud_jobs_max', lambda: C.whole_setting('cloud_jobs_max', 8))):
            for bad in (float('nan'), float('inf'), 'x', '600', None, -5, 0, 1.5, True, [], 4 * 3600 + 1):
                C.settings = lambda: {key: bad}; named(f'{key} = {bad!r}', call, f'REFUSED: ops/engine.json {key} is ')
        C.settings = lambda: dict(cloud_timeout_s=600.0, cloud_workers_per_job=2, cloud_jobs_max=3); assert C.timeouts([2.0]) == [600] and C.workers_per_job() == 2 and C.whole_setting('cloud_jobs_max', 8) == 3
        C.settings = lambda: {}; assert C.timeouts([2.0]) == [C.TIMEOUT_FLOOR] and C.workers_per_job() == 1 and C.whole_setting('cloud_jobs_max', 8) == 8
    finally: C.settings = real
    assert "whole_setting('cloud_jobs_max', 8)" in (ROOT / 'pipeline/render/cloud_render.py').read_text(), 'the number of jobs of a run is read through the same reader'
    with scratch() as d:      # the cloud render's own settings() reads through the one reader: a file that is not one object, or has a key twice, is no settings at all
        root = C.ROOT; C.ROOT = d
        try:
            for text in ('[1, 2]', 'null', '"on"', '{"cloud_jobs_max": 2, "cloud_jobs_max": 8}', '{'):
                (d / 'ops/engine.json').write_text(text); assert C.settings() == {}, (text, C.settings())
                named(f'a sizing figure with the settings file holding {text}', lambda: C.whole_setting('cloud_jobs_max', 8), 'REFUSED: ops/engine.json cannot be read')
            (d / 'ops/engine.json').write_text('{"cloud_jobs_max": 2}'); assert C.settings() == {'cloud_jobs_max': 2} and C.whole_setting('cloud_jobs_max', 8) == 2
        finally: C.ROOT = root
    table = C.PRICE['cpu-upgrade']
    for bad in (0, 0.0, -0.001, float('nan'), float('inf'), None): assert C.price_of('cpu-upgrade', Hub(Hard('cpu-upgrade', bad))) == table, f'a hub price of {bad!r} was taken as the price'
    assert C.price_of('cpu-upgrade', Hub(Hard('cpu-upgrade', 0.002))) == 0.002 and C.price_of('cpu-upgrade', Hub(Hard('cpu-upgrade', 0.12, 'hour'))) == 0.002 and C.price_of('cpu-upgrade', Hub(Hard('other', 9))) == table


# ---------- attack pass 2 (the arithmetic and records angle): blank cells, a miswritten project, dust without a bound, a job counted at its estimate, guards no test held ----------
JROW = '2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,{tag} {kind} (a check; cpu) [{video}],{est},{act},x\n'


def test_a_blank_cell_is_an_empty_cell_and_a_row_without_an_amount_refuses():
    """a cell of one space passed the guard's check as empty and was then read by the adder as the amount: a true $19.95 read $0.00 and the launch went ahead"""
    import spend, tooling_spend
    for blank in (' ', '\t', '\xa0', '  \t '):
        for video, kind, word in ((LINE, KIND, 'test budget'), (VIDEO, 'image', 'video budget')):
            row = f'2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [{video}],19.95,{blank},x\n'
            with scratch(ledger=HEAD + row, settings=dict(SETTINGS, video_budget_usd=20)): ok, out = ask(video=video); assert not ok and '$19.95 already logged' in out and word in out, f'an actual cell of {blank!r} hid the $19.95 estimate: {out}'
        assert spend.spend(rows=[dict(project='youtube-studio', utc='2026-12-10T00:00:00Z', branch='b', what='x', est_usd='19.95', actual_usd=blank)]) == 19.95, 'the adder itself reads a blank cell as empty'
        assert spend.spend(month='2026-12', rows=[dict(project='youtube-studio', utc=' 2026-12-10T00:00:00Z', branch='b', what='x', est_usd=blank, actual_usd=' 2.5 ')]) == 2.5
        with scratch(settings=TOOL, ledger=HEAD + f'2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,tooling: build ESTIMATE,9.90,{blank},x\n'):
            assert tooling_spend.total() == 9.90 and not tooling_spend.room(0.5), 'the tooling cap reads the same row the same way'
        for cells in (',', f'{blank},', f',{blank}', f'{blank},{blank}'):
            with scratch(ledger=HEAD + ROW.format(est='0.10', act='') + f'2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [repo-checks],{cells},x\n') as d:
                out = refused(f'amount cells {cells!r}', 0.18, LINE, None, kind=KIND); assert out.startswith('REFUSED: sessions/costs.csv row 3 has no amount'), out
                named('the tooling sum over a row with no amount', tooling_spend.total, 'REFUSED: sessions/costs.csv row 3 has no amount')
    padded = HEAD + '2026-12-10T00:00:00Z , ops/x, youtube-studio , huggingface, earlier [repo-checks], 19.95,  , x\n'      # typed by hand with a space after every comma
    with scratch(ledger=padded): ok, out = ask(); assert not ok and '$19.95 already logged for repo test runs this month' in out, f'a row padded with spaces is the same row: {out}'
    with scratch(ledger=padded): assert [r['project'] for r in spend_guard.ledger()] == ['youtube-studio'] and spend_guard.ledger()[0]['utc'] == '2026-12-10T00:00:00Z' and spend_guard.ledger()[0]['actual_usd'] == '', 'every cell is stripped once and the stripped row is what the adders get'


def test_a_project_cell_written_another_way_refuses_and_is_never_left_out_in_silence():
    """a project cell in another case or with a space inside was dropped from every total with no refusal: $19.95 on the line and $39.95 in the month read $0.00"""
    for cell in ('Youtube-Studio', 'YOUTUBE-STUDIO', 'youtube- studio', 'youtube-studio\u00a0x'[:14].upper(), 'youtube -studio'):
        for video, kind in ((LINE, KIND), (VIDEO, 'image')):
            with scratch(ledger=HEAD + ROW.format(est='0.10', act='') + f'2026-12-10T00:00:00Z,ops/x,{cell},huggingface,earlier [{video}],19.95,,x\n'):
                out = refused(f'project {cell!r}, {video}', 0.18, video, None, kind=kind); assert out.startswith('REFUSED: sessions/costs.csv row 3: its project is written '), (cell, out)
    for cell in (' youtube-studio', 'youtube-studio ', '\tyoutube-studio  '):
        with scratch(ledger=HEAD + f'2026-12-10T00:00:00Z,ops/x,{cell},huggingface,earlier [repo-checks],19.95,,x\n'): ok, out = ask(); assert not ok and '$19.95 already logged' in out, f'a project cell with spaces round it is ours and is counted: {out}'
    with scratch(ledger=HEAD + ROW.format(est='0.10', act='') + '2026-12-10T00:00:00Z,ops/x,quant-research-lab,huggingface,theirs [repo-checks],19.95,,x\n'): ok, out = ask(); assert ok and '$0.10' in out and len(spend_guard.ledger()) == 1, f"another project's row is still not ours, and is not handed on: {out}"
    assert spend_guard.PROJECT == 'youtube-studio'


def test_a_stamp_that_is_not_the_writers_stamp_refuses():
    for stamp in ('\uff12\uff10\uff12\uff16-12-10T00:00:00Z', '2026-1\u0662-10T00:00:00Z', '2026-12-10T00:00:0\u0660Z', '2026-12-32T00:00:00Z', '2026-13-01T00:00:00Z', '2026-12-31T19:30:00-05:00', '2026-12-10T00:00:00', '2026-12-10T00:00Z', '2026-12-10Tnoon', '2026-12-10 00:00:00Z', '2026-00-10T00:00:00Z'):
        with scratch(ledger=HEAD + ROW.format(est='0.10', act='') + f'{stamp},ops/x,youtube-studio,huggingface,earlier [repo-checks],19.95,,x\n'):
            out = refused(f'a stamp of {stamp}', 0.18, LINE, None, kind=KIND); assert out.startswith('REFUSED: sessions/costs.csv row 3 has no UTC stamp'), (stamp, out)
    assert paidjob.now_utc.__module__ and spend_guard.STAMP.fullmatch(__import__('datetime').datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')), "the writer's own stamp passes"


def test_dust_is_counted_as_nothing_and_cannot_add_up():
    """dust was allowed per row with no bound on the rows: 400 rows of -0.005 lowered a $19.95 line to $17.95; a lone -0.005 came out of the adder as -0.01"""
    big = ROW.format(est='19.95', act='')
    with scratch(ledger=HEAD + big + ROW.format(est='-0.005', act='') * 400): out = refused('400 rows of dust', 0.18, LINE, None, kind=KIND); assert out.startswith('REFUSED: sessions/costs.csv row 4: est_usd is ') and 'more than rounding dust' in out, out
    with scratch(ledger=HEAD + big + ROW.format(est='-0.003', act='') + ROW.format(est='', act='-0.003')): out = refused('two rows of dust past the line together', 0.18, LINE, None, kind=KIND); assert 'row 4: actual_usd' in out and 'add up to -0.0060' in out, out
    for dust in ('-0.005', '-0.0003', '-0.0'):
        with scratch(ledger=HEAD + big + ROW.format(est=dust, act='')): ok, out = ask(); assert not ok and '$19.95 already logged for repo test runs this month' in out, f'dust of {dust} is counted as nothing, it lowers nothing: {out}'
        with scratch(ledger=HEAD + ROW.format(est=dust, act='')): ok, out = ask(); assert ok and 'repo test runs this month $0.00,' in out and '$-' not in out, f'a lone dust row reads $0.00, never a figure below 0: {out}'
    with scratch(ledger=HEAD + ROW.format(est='-0.002', act='') + ROW.format(est='-0.003', act='')): assert [r['est_usd'] for r in spend_guard.ledger()] == ['0', '0'], 'exactly at the dust line passes'


def test_a_finished_job_counts_at_its_cost_until_its_actual_row_is_in_this_ledger():
    """a finished job of another work copy whose ESTIMATE row had been merged here, and whose ACTUAL row had not, was counted at the estimate: $19.50 + a $0.45 job read $19.53"""
    base = HEAD + ROW.format(est='19.50', act='')
    est = JROW.format(tag='there', kind='ESTIMATE', video=LINE, est='0.03', act='')
    act = JROW.format(tag='there', kind='ACTUAL', video=LINE, est='', act='0.45')
    done = dict(rec('there', actual=0.45, est=0.03, worst=0.50))
    for name, text, figure in (('no row here', base, '19.95'), ('its ESTIMATE row here', base + est, '19.95'), ('both rows here', base + est + act, '19.95'), ('its ACTUAL row alone here', base + act, '19.95')):
        with scratch(ledger=text, records=[done]): ok, out = ask(); assert not ok and f'${figure} already logged for repo test runs this month' in out, f'{name}: {out}'
    with scratch(ledger=base + est, records=[dict(done, actual_usd=None)]): ok, out = ask(); assert not ok and '$20.00 already logged' in out, f'no amount on the record: its worst case, the estimate row counted once: {out}'
    with scratch(ledger=base + est, records=[rec('there', est=0.03, worst=0.50)]): ok, out = ask(); assert not ok and '$20.00 already logged' in out, f'still open: its worst case, once: {out}'
    with scratch(ledger=base + est.replace(',there ', ',tooling: there ')[:0] + base[:0] + est.replace('there ESTIMATE', 'xthere ESTIMATE') + JROW.format(tag='there1', kind='ACTUAL', video=LINE, est='', act='0.01'), records=[done]):
        ok, out = ask(); assert not ok and '$19.99 already logged' in out, f"another run's rows (xthere, there1) are not this run's: $19.50 + $0.03 + $0.01 + the whole $0.45: {out}"
    with scratch(ledger=base, records=[done]) as d:      # a job of THIS work copy whose rows have left its ledger (the file checked out again): still its cost, never $0
        (d / 'runs/there.json').write_text(json.dumps(dict(done, root=str(d)))); ok, out = ask(); assert not ok and '$19.95 already logged' in out, out
    with scratch(ledger=base + est + act, records=[done]) as d:
        (d / 'runs/there.json').write_text(json.dumps(dict(done, root=str(d)))); ok, out = ask(worst=0.05); assert ok and 'repo test runs this month $19.95' in out, f'its own rows are here: counted once: {out}'
    import cloud_render
    vrow = f'2026-12-10T00:00:00Z,ops/x,youtube-studio,huggingface,earlier [{VIDEO}],7.00,,x\n'
    with scratch(ledger=HEAD + vrow + JROW.format(tag='xopen1', kind='ESTIMATE', video=VIDEO, est='0.40', act=''), records=[rec('open1', video=VIDEO, worst=0.45, est=0.40)]):
        good, line = cloud_render.video_guard(pathlib.Path('content') / VIDEO, 0.10); assert not good and '$7.85 already logged' in line, f"the cloud render: another run's estimate row is not this run's: {line}"
    with scratch(ledger=HEAD + vrow, records=[rec('done1', video=VIDEO, actual=0.45, est=0.03), rec('other', video='another-video', actual=5.0)]):
        good, line = cloud_render.video_guard(pathlib.Path('content') / VIDEO, 0.10); assert not good and '$7.45 already logged' in line, f"the cloud render: a finished job of another work copy, its rows not here, counts for the video at its cost: {line}"
    with scratch(ledger=HEAD + vrow + JROW.format(tag='done1', kind='ACTUAL', video=VIDEO, est='', act='0.45'), records=[rec('done1', video=VIDEO, actual=0.45, est=0.03)]):
        good, line = cloud_render.video_guard(pathlib.Path('content') / VIDEO, 0.05); assert good and '$7.45 of $7.50' in line, f'its ACTUAL row here: counted once: {line}'
    W = lambda *whats: [dict(what=w) for w in whats]
    assert paidjob.row_here(W('tooling: t1 ACTUAL (x)'), 't1', 'ACTUAL') and paidjob.row_here(W('other', 't1 ESTIMATE (x'), 't1', 'ESTIMATE') and not paidjob.row_here(W('t1 ESTIMATE (x'), 't1', 'ACTUAL') and not paidjob.row_here(W('t10 ACTUAL (x'), 't1', 'ACTUAL') and not paidjob.row_here(W('at1 ACTUAL (x', 'see t1 ACTUAL'), 't1', 'ACTUAL') and not paidjob.row_here(W('t1 ACTUALLY'), 't1', 'ACTUAL') and not paidjob.row_here([{}, dict(what=None)], 't1', 'ACTUAL')
    # the record side reads the SAME rows the adder counts: a hand-typed row with spaces after its commas is found (it was counted twice: $0.90 for a $0.45 job), and a row the adder leaves out (another project's) does not hide the job
    typed = '2026-12-10T00:00:00Z , ops/x , youtube-studio , huggingface ,  there ACTUAL (a check; cpu) [repo-checks] , , 0.45 , x\n'
    for text in (base + typed, base + typed.replace('\n', '\r\n'), base + typed.replace(',  there', ',\tthere')):
        with scratch(ledger=text, records=[done]): ok, out = ask(); assert not ok and '$19.95 already logged for repo test runs this month' in out, f'a hand-typed ACTUAL row is found by the record side as the adder counts it, once: {out}'
    with scratch(ledger=base + act.replace(',youtube-studio,', ',another-project,'), records=[done]): ok, out = ask(); assert not ok and '$19.95 already logged' in out, f"the job's ACTUAL row under another project is not counted by the adder, so the record still counts: {out}"


class OneJob:
    id = 'job0'; labels = {}; status = None


class NoJobs:
    def list_jobs(self, **k): return []


def test_a_launch_states_its_own_kind_to_the_guard():
    """paidjob.start hands its kind to the guard: a repo test run is judged on the test line, and a launch that left the kind out would be refused by the name"""
    import io
    for video, kind, words in ((LINE, KIND, 'logged for repo test runs this month $1.00'), (VIDEO, 'image', 'logged for this video $0.00')):
        with scratch([(LINE, 1.00)]) as d:
            made, out = [], io.StringIO()
            with contextlib.redirect_stdout(out): r = paidjob.start(NoJobs(), kind=kind, video=video, key='k', items=['i'], flavor='cpu-upgrade', price_h=0.03, timeout=600, est=0.01, what='x', create=lambda *a: made.append(a) or OneJob())
            assert len(made) == 1 and r['job_id'] == 'job0' and 'MONEY: ' + words in out.getvalue(), (video, made, out.getvalue())
            assert f' ESTIMATE (x; cpu-upgrade, timeout 600 s, worst $0.01) [{video}]' in (d / 'sessions/costs.csv').read_text()
    with scratch([(LINE, 19.99)]) as d:
        made = []
        try: paidjob.start(NoJobs(), kind=KIND, video=LINE, key='k', items=['i'], flavor='cpu-upgrade', price_h=0.6, timeout=600, est=0.01, what='x', create=lambda *a: made.append(a)); raise AssertionError('a repo test run past its line was launched')
        except paidjob.Stop as e: assert 'test budget for the month' in str(e) and not made and not list((d / 'runs').glob('*.json')), e


def test_a_videos_budget_counts_every_month_and_the_month_filter_is_the_test_lines_alone():
    """the condition that keeps a real video's budget as it was (`not test or` in paidjob.guard) was held by no test"""
    with scratch([(VIDEO, 7.00)], [rec('nov', video=VIDEO, actual=0.45, created='2026-11-30T23:00:00Z')]): ok, out = ask(video=VIDEO); assert not ok and '$7.45 already logged for this video' in out and 'logged this month $7.00' in out, f"a video's budget is for all time: last month's finished job of another work copy counts for the video, not for the month: {out}"
    with scratch([(VIDEO, 7.00, '2026-11')], [rec('nov', video=VIDEO, actual=0.30, created='2026-11-30T23:00:00Z')]): ok, out = ask(video=VIDEO); assert ok and out.startswith('logged for this video $7.30, logged this month $0.00,'), out
    with scratch([(LINE, 19.60)], [rec('nov', actual=0.45, created='2026-11-30T23:00:00Z')]): ok, out = ask(); assert ok and 'repo test runs this month $19.60' in out, f"the test line is for the month: {out}"
    with scratch([(VIDEO, 1.00)], [rec('skipme', video=VIDEO, worst=7.0)]):
        assert not ask(video=VIDEO)[0] and 'this video $1.00' in paidjob.guard(0.18, VIDEO, None, skip=('skipme',), kind='image'), 'a record named in skip is the launch itself and is not counted twice'


def test_check_asked_directly_reads_the_utc_month_too():
    """the UTC month on spend_guard.check asked directly (the voice launcher, the Wan launcher, the command line) came from two defaults no test held"""
    eve = dict(now='2027-01-01T01:00:00Z', today=datetime.date(2026, 12, 31))
    with scratch([('another-video', 39.90, '2027-01-01T00:10:00Z'), (LINE, 19.90, '2027-01-01T00:20:00Z'), ('a-third-video', 500.00, '2026-12')], **eve):      # December's $500 is in no January figure
        msg, nums = spend_guard.check(0.18, VIDEO); assert msg and 'would pass the $40.00 month budget' in msg and 'logged this month $59.80' in nums, (msg, nums)
        msg, nums = spend_guard.check(0.18, LINE, kind=KIND); assert msg and '$19.90 already logged for repo test runs this month' in msg, (msg, nums)
        assert spend_guard.logged(VIDEO)[1] == 59.80 and spend_guard.logged('another-video')[0] == 39.90 and spend_guard.logged(VIDEO, datetime.date(2026, 12, 31))[1] == 59.80 and spend_guard.logged_test()[:2] == (19.90, 59.80) and spend_guard.logged(VIDEO, None, '2026-12')[1] == 500.0 and spend_guard.logged_test('2026-12')[:2] == (0.0, 500.0)
    with scratch([(LINE, 19.90, '2026-12')], **eve): assert spend_guard.check(0.18, LINE, kind=KIND)[0] is None, "December's rows are not January's"
    named('a worst case that is not a number, with the test line named by another kind', lambda: spend_guard.check('x', LINE), "REFUSED: this launch's worst case is not a number")
    named('the same, NaN', lambda: spend_guard.check(float('nan'), LINE, kind='image'), "REFUSED: this launch's worst case is ")



def test_a_name_that_only_looks_like_the_test_lines_is_judged_as_a_video():
    """`Repo-Checks`, `repo_checks` and the like, whatever kind the launch states: the tighter video budget, the run limit and the month budget; never the $20 line and never no line"""
    for name in ('Repo-Checks', 'REPO-CHECKS', 'repo_checks', 'repo-checks-2', 'repochecks'):
        for kind in (KIND, 'image', None):
            with scratch([(name.strip(), 7.40), (LINE, 1.00)]):
                out = refused(f'{name!r} of kind {kind!r} past the video budget', 0.18, name, None, kind=kind); assert 'would pass the $7.50 video budget' in out and 'test budget' not in out and NAMED not in out, (name, kind, out)
                out = refused(f'{name!r} of kind {kind!r} past the run limit', 3.01, name, None, kind=kind); assert 'is above the $3.00 limit' in out, (name, kind, out)
            with scratch([(name.strip(), 1.00), (LINE, 19.99)]):
                line = paidjob.guard(0.18, name, None, kind=kind); assert '$3.00 a run, $7.50 a video, $40.00 a month)' in line and 'repo test runs' not in line, f'{name!r} of kind {kind!r} is on the video line, with every limit named: {line}'
            with scratch([(name.strip(), 1.00), ('another-video', 38.90)]):
                out = refused(f'{name!r} of kind {kind!r} past the month budget', 0.18, name, None, kind=kind); assert 'would pass the $40.00 month budget' in out, (name, kind, out)
    for name in ('repo-checks ', ' repo-checks', '\trepo-checks', VIDEO + ' ', ' ' + VIDEO):      # padded: its ledger rows would not be found, so its budget would read $0.00
        for kind in (KIND, 'image', None):
            with scratch([(name.strip(), 7.40)]):
                out = refused(f'{name!r} of kind {kind!r}', 0.18, name, None, kind=kind); assert out.startswith('REFUSED: the video name ') and 'has a space before or after it' in out, (name, kind, out)
                named(f'{name!r} asked of check directly', lambda: spend_guard.check(0.18, name, kind=kind), 'REFUSED: the video name ')
    page = (ROOT / 'docs/CLOUD_CHECKS.md').read_text(); assert 'A name with a space before or after it' in page and 'A name that only looks like the test line' in page and 'it is judged as a video, on the tighter $7.50 video budget' in page, 'the page says which line such a name lands on'


def test_the_settings_file_has_one_reader_and_the_pictures_limit_goes_through_the_rule():
    """every read of ops/engine.json in pipeline/ and scripts/ goes through engine.load_settings (one object, no key twice); the render's `default_path` read was a raw
    AttributeError on a list. The pictures launcher's own run limit is a limit like the others."""
    own = []
    for f in sorted(list((ROOT / 'pipeline').rglob('*.py')) + list((ROOT / 'scripts').rglob('*.py'))):
        for n, line in enumerate(f.read_text(errors='replace').splitlines(), 1):
            if re.search(r'json\.loads?\(', line) and re.search(r"engine\.json|\bSETTINGS\b", line): own.append(f'{f.relative_to(ROOT)}:{n}')
    allowed = [x for x in own if x.startswith('scripts/engine.py:') or x.startswith('pipeline/qa/versions.py:')]      # the reader itself; and the fix-round count's fallback for when scripts/engine.py cannot be imported (not money: it reads 3 on any error)
    assert own == allowed and len(allowed) == 2, f'a read of the settings file that does not go through engine.load_settings: {sorted(set(own) - set(allowed))} (all: {own})'
    src = (ROOT / 'pipeline/render/engine/render_video.py').read_text(); assert "_engine.load_settings(HERE.parents[2] / 'ops/engine.json').get('default_path', 'cloud')" in src
    assert 'except (OSError, ValueError, TypeError, AttributeError): return 3' in (ROOT / 'pipeline/qa/versions.py').read_text()
    sys.path.insert(0, str(ROOT / 'pipeline/imagery')); import gpu_images, imagery_plan
    real = imagery_plan.targets
    try:
        for bad in BAD_LIMITS + (True, 10 ** 400):
            imagery_plan.targets = lambda: dict(spend=dict(max_run_usd=bad)); named(f'max_run_usd = {str(bad)[:20]!r}', gpu_images.run_cap, 'REFUSED: channel/imagery_targets.json spend.max_run_usd is ')
        for shape in ({}, dict(spend={}), dict(spend=None), dict(spend=[3]), [], None):
            imagery_plan.targets = lambda: shape; named(f'targets = {shape!r}', gpu_images.run_cap, 'REFUSED: channel/imagery_targets.json spend.max_run_usd is not a number')
        imagery_plan.targets = lambda: dict(spend=dict(max_run_usd='2.5')); assert gpu_images.run_cap() == 2.5
    finally: imagery_plan.targets = real
    assert imagery_plan.TARGETS_FILE == ROOT / 'channel/imagery_targets.json' and imagery_plan.TARGETS_FILE.is_file(), 'the file the refusal names is the file that is read, and it is there'
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_targets_')); was = imagery_plan.TARGETS_FILE
    try:
        for text in ('{', '', 'not json', '[' * 100000, None):      # a targets file that is not JSON, or is not there
            imagery_plan.TARGETS_FILE = d / 'targets.json'
            if text is not None: imagery_plan.TARGETS_FILE.write_text(text)
            else: imagery_plan.TARGETS_FILE.unlink()
            named(f'a targets file holding {str(text)[:10]!r}', gpu_images.run_cap, f"REFUSED: {d / 'targets.json'} cannot be read (")
        imagery_plan.TARGETS_FILE.write_text('{"spend": {"max_run_usd": 2}}'); assert gpu_images.run_cap() == 2.0
        imagery_plan.TARGETS_FILE.write_text('{"spend": {"max_run_usd": 0}}'); named('a limit of 0 in another file', gpu_images.run_cap, f"REFUSED: {d / 'targets.json'} spend.max_run_usd is 0.0")
    finally: imagery_plan.TARGETS_FILE = was
    assert gpu_images.run_cap() == real()['spend']['max_run_usd'] == 3 and 'cap = run_cap(); n = max(1' in (ROOT / 'pipeline/imagery/gpu_images.py').read_text()



def test_the_conditions_the_generated_guard_table_found_held_by_no_test():
    """each case here is one condition of the change that could be taken out with every test still green (the guard table generated from the diff, 25 Dec 2026)"""
    import io, spend, tooling_spend, cloud_render as C
    # the money guard's small readers
    assert spend_guard.limit_of({}, 'x', 3) == 3.0 and spend_guard.limit_of({'x': 5}, 'x', 3) == 5.0 and spend_guard.limit_of({'x': '2'}, 'x') == 2.0, 'a default is used only when the key is missing'
    named('a missing key with no default', lambda: spend_guard.limit_of({}, 'x'), 'REFUSED: ops/engine.json x is not a number')
    named('settings that are not an object', lambda: spend_guard.limit_of([1], 'x'), 'REFUSED: ops/engine.json x is not a number (AttributeError)')
    for mod in (spend_guard, tooling_spend):
        try: mod.no_such_name; raise AssertionError(f'{mod.__name__} answers for a name it does not have')
        except AttributeError: pass
        assert not hasattr(mod, 'no_such_name')
    named('a timeout over four hours', lambda: spend_guard.worst_case('t4-small', 4 * 3600 + 1), 'REFUSED: --timeout'); named('a timeout under a minute', lambda: spend_guard.worst_case('t4-small', 59), 'REFUSED: --timeout')
    named('no jobs', lambda: spend_guard.worst_case('t4-small', 600, 0), 'REFUSED: a round of 0 job(s)'); assert abs(spend_guard.worst_case('t4-small', 3600, 2) - 0.80) < 1e-9 and spend_guard.worst_case('t4-small', 4 * 3600) > 0
    with scratch():
        assert spend_guard.check(0.18, '', spent=(8.0, 0.0, 7.5, 40.0))[0] is None, 'a launch that names no video is not judged on a video budget'
        msg, _ = spend_guard.check(0.18, VIDEO, spent=(8.0, 0.0, 7.5, 40.0)); assert msg and 'video budget' in msg
        assert paidjob.guard(0.18, VIDEO, None, skip=None, kind='image') and paidjob.guard(0.18, VIDEO, None, skip=[], kind='image'), 'no runs to leave out, said as None or as an empty list'
    # the adder read on its own (a status line, or rows handed in): the same cells read the same way
    rows = lambda **kw: [dict(dict(project='youtube-studio', utc='2026-12-10T00:00:00Z', branch='b', what='x', est_usd='', actual_usd=''), **kw)]
    assert spend.spend(rows=rows(est_usd=' 19.95 ', actual_usd=' ')) == 19.95 and spend.spend(rows=rows(est_usd='2', actual_usd=None)) == 2.0 and spend.spend(rows=rows(est_usd=None, actual_usd=' 3 ')) == 3.0 and spend.spend(rows=rows(est_usd=None, actual_usd=None)) == 0.0
    assert spend.spend(rows=rows(project=' youtube-studio ', est_usd='4')) == 4.0 and spend.spend(rows=rows(project='another-project', est_usd='4')) == 0.0 and spend.spend(rows=rows(project=None, est_usd='4')) == 0.0, 'the project filter of rows handed in'
    r = rows(est_usd='4'); del r[0]['project']; assert spend.spend(rows=r) == 4.0, 'a row handed in with no project cell at all is taken as ours (tests and older callers hand such rows)'
    with scratch(ledger=HEAD + '2026-12-10T00:00:00Z,b, youtube-studio ,huggingface,x,5,,x\n2026-12-10T00:00:01Z,b,another-project,huggingface,y,7,,x\n') as d:
        assert spend.spend(costs=d / 'sessions/costs.csv') == 5.0 and len(spend.read(d / 'sessions/costs.csv')) == 1, "the adder's own read of a file: a padded project is ours, another project's row is not"
    # the engine's brakes
    with scratch([(VIDEO, 1.00)]):
        codes = lambda snap: sorted({i['code'] for i in engine.brake_items(snap, TODAY)[0] if i['level'] == 'STOP'})
        assert codes(dict(snap_of(), videos=[dict(folder=VIDEO, open=2)])) == [], 'a video with no spend figure is at $0: no brake'
        assert codes(dict(snap_of(), videos=[dict(folder=VIDEO, spent=9.0, open=0)])) == [] and codes(dict(snap_of(), videos=[dict(folder=VIDEO, spent=9.0)])) == [], 'a video past its budget with nothing open is finished: no brake'
        assert codes(dict(snap_of(), videos=[dict(folder=VIDEO, spent=9.0, open=1)])) == ['video-budget']
        assert engine.checked_limits(dict(engine.DEFAULTS, video_budget_usd='7.5'))[0]['video_budget_usd'] == 7.5
    # the tooling cap's writer and its command's exit code
    with scratch(settings=TOOL) as d:
        f, other = d / 'sessions/costs.csv', d / 'other.csv'; other.write_text(HEAD)
        tooling_spend.add('x', 0.5, branch='b', costs=other); assert f.read_text() == HEAD and len(spend_guard.ledger(other)) == 1, 'a row goes to the ledger that was named'
        tooling_spend.add('y', 0.25, branch='b'); assert len(spend_guard.ledger()) == 1 and tooling_spend.total() == 0.25, 'with none named: the ledger the guard reads'
        for blank in ('', ' ', '\t'): named(f'a tooling row for {blank!r}', lambda: tooling_spend.add(blank, 0.1, branch='b', costs=f), 'REFUSED: a tooling row needs what it was for')
    # the cloud render's own reads
    real = C.settings
    try:
        C.settings = lambda: dict(cloud_workers_per_job=4); assert C.workers_per_job('a-flavor-not-in-the-table') == 2 and C.workers_per_job('cpu-upgrade') == min(4, C.VCPUS['cpu-upgrade'])
    finally: C.settings = real
    with scratch():
        named('spend_now = True', lambda: C.guard(0.01, 0.18, 1, spend_now=True), 'REFUSED: the spend already counted for this run is '); named('spend_now = True, the video check', lambda: C.video_guard(pathlib.Path('content') / VIDEO, 0.18, True), 'REFUSED: the spend already counted for this run is ')
    # a job whose ACTUAL row is in the ledger is counted once, also while its record still says open (a stop between the row and the record's save)
    with scratch(ledger=HEAD + ROW.format(est='19.00', act='') + JROW.format(tag='half', kind='ESTIMATE', video=LINE, est='0.03', act='') + JROW.format(tag='half', kind='ACTUAL', video=LINE, est='', act='0.45'), records=[rec('half', worst=0.50, est=0.03)]):
        ok, out = ask(); assert ok and 'repo test runs this month $19.45' in out, f'an open record whose ACTUAL row is already here: the row is the cost, once: {out}'


def test_the_repo_settings_allow_a_fifth_video_in_production_and_refuse_a_sixth():
    """Albert, 30 Dec 2026 03:24 ET: "Raise the limit to 5". The real ops/engine.json, read by the engine's own start() and brakes"""
    import contextlib, io, unittest.mock as mock
    real = engine.load_settings(ROOT / 'ops/engine.json')
    class Allowed(Exception): pass
    def held(n): return dict(snap_of(**real), wip=n, started=[])
    def start(n):
        with mock.patch.object(engine, 'snapshot', lambda: held(n)), mock.patch.object(engine, 'topics', lambda: {999: dict(Title='A topic for the limit test')}), \
                mock.patch.object(engine, 'pillars', lambda: {}), mock.patch.object(engine.shutil, 'copytree', mock.Mock(side_effect=Allowed)), contextlib.redirect_stdout(io.StringIO()):
            try: engine.start(999, date='2026-12-31')
            except Allowed: return 'started'
            except SystemExit as e: return str(e.code)
    with scratch([(VIDEO, 1.00)], settings=real):
        assert start(4) == 'started', ('a fifth video', start(4))
        assert '5 videos already in production (limit 5)' in start(5), ('a sixth video', start(5))
        assert not stops(held(5), 'wip-limit') and stops(held(6), 'wip-limit'), (stops(held(5), 'wip-limit'), stops(held(6), 'wip-limit'))


if __name__ == '__main__':
    only = sys.argv[1:]; fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            try: f(); print('ok   ' + n)
            except BaseException as e: fails.append(n); print(f'FAIL {n}: {type(e).__name__}: {e}')
    print('test budget: ' + (f'{len(fails)} FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
