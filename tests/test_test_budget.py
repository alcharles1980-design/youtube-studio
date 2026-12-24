"""Paid repo test runs have their OWN budget line (Albert, 24 Dec 2026, 16:42 ET: "Make test budget 20"): spend booked under 'repo-checks' is judged against
ops/engine.json test_month_budget_usd a calendar month, not against the video budget; the run limit and the month budget still hold, and every other video keeps its budget.
The line belongs to the kind of job (the check launcher's), not to the name: every other launcher that gives the name is refused.
A month is the UTC month of the clock that stamps rows and records (attack pass 1); a limit, a settings file or a ledger the guard cannot read refuses by name.
The real guard (pipeline/paidjob.py guard -> pipeline/spend_guard.py) runs on a scratch ledger, scratch settings and scratch run records. Nothing is launched, nothing is spent.
Run: python3 tests/test_test_budget.py [test name ...]"""
import contextlib, datetime, importlib, json, pathlib, re, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('pipeline', 'pipeline/qa', 'pipeline/render', 'pipeline/voice', 'scripts'): sys.path.insert(0, str(ROOT / _d))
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
BAD_CELLS = ('$19.95', '"19,95"', '19.95 USD', 'nan', 'NaN', 'inf', '-inf', '-19.95', '-0.006', '1e999', 'x')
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
    for cell, total in (('-0.0003', '0.10'), ('-0.005', ''), ('', '0.10'), (' 5 ', '5.10'), ('0', '0.10'), ('5e0', '5.10')):      # rounding dust down to minus half a cent passes: the real ledger has an estimate of -0.0003
        with scratch(ledger=HEAD + good + ROW.format(est=cell, act='') + '\n'): ok, out = ask(); assert ok and f'repo test runs this month ${total}' in out, (cell, out)
    with scratch(ledger=HEAD + good + '2026-12-10T00:00:00Z,ops/x,another-project,huggingface,theirs [repo-checks],19.95,,x\n'): ok, out = ask(); assert ok and '$0.10' in out, f"another project's row is not ours: {out}"
    assert spend_guard.DUST == 0.005
    page = (ROOT / 'docs/CLOUD_CHECKS.md').read_text(); assert f'at most ${spend_guard.LIMIT_CEILING:,.0f} (the ceiling' in page and 'minus half a cent' in page and 'UTC month of the clock' in page, 'the page states the ceiling, the dust bound and the month'


def test_the_figure_is_written_once():
    real = json.loads((ROOT / 'ops/engine.json').read_text())
    assert real['test_month_budget_usd'] == 20 and real['run_limit_usd'] < real['test_month_budget_usd'] < real['month_budget_usd'], real
    assert 'test_month_budget_usd' not in engine.DEFAULTS, 'the figure lives in ops/engine.json only: a second copy can go stale'
    code = (ROOT / 'pipeline/spend_guard.py').read_text() + (ROOT / 'pipeline/paidjob.py').read_text() + (ROOT / 'pipeline/cloud_checks.py').read_text()
    assert not re.search(r'=\s*20(\.0+)?\s*(#|$)', code, re.M), 'a second copy of the 20 in the code'
    doc = [l for l in (ROOT / 'docs/CLOUD_CHECKS.md').read_text().splitlines() if l.startswith('- ') and '`repo-checks`' in l and 'test_month_budget_usd' in l]
    assert len(doc) == 1 and f"${real['test_month_budget_usd']:g} a UTC month" in doc[0] and f"${real['run_limit_usd']:g} run limit" in doc[0] and f"${real['month_budget_usd']:g} month budget" in doc[0], doc


def test_the_name_is_one_name():
    import cloud_checks
    assert cloud_checks.REPO_VIDEO == spend_guard.TEST_LINE == 'repo-checks' and cloud_checks.KIND == spend_guard.TEST_KIND == 'check'
    src = (ROOT / 'pipeline/cloud_checks.py').read_text(); assert 'REPO_VIDEO = spend_guard.TEST_LINE ' in src and 'KIND = spend_guard.TEST_KIND ' in src, 'the check launcher must take the name and the kind from the guard, not hold copies'


APPROVAL = dict(date='24 Dec 2026', video=LINE, box='Albert approves repo test runs past the test budget, up to $25 this month', words='yes', yn='yes', source='chat')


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


if __name__ == '__main__':
    only = sys.argv[1:]; fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            try: f(); print('ok   ' + n)
            except BaseException as e: fails.append(n); print(f'FAIL {n}: {type(e).__name__}: {e}')
    print('test budget: ' + (f'{len(fails)} FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
