"""Paid repo test runs have their OWN budget line (Albert, 24 Dec 2026, 16:42 ET: "Make test budget 20"): spend booked under 'repo-checks' is judged against
ops/engine.json test_month_budget_usd a calendar month, not against the video budget; the run limit and the month budget still hold, and every other video keeps its budget.
The real guard (pipeline/paidjob.py guard -> pipeline/spend_guard.py) runs on a scratch ledger, scratch settings and scratch run records. Nothing is launched, nothing is spent.
Run: python3 tests/test_test_budget.py [test name ...]"""
import contextlib, datetime, json, pathlib, re, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for _d in ('pipeline', 'pipeline/qa', 'scripts'): sys.path.insert(0, str(ROOT / _d))
import approve, clock, engine, paidjob, spend_guard

TODAY = datetime.date(2026, 12, 24)
LINE = spend_guard.TEST_LINE
VIDEO = '2026-12-01-budget-fixture'
HEAD = 'utc,branch,project,service,what,est_usd,actual_usd,approved_by\n'
SETTINGS = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, test_month_budget_usd=20, paid_jobs='on')


@contextlib.contextmanager
def scratch(rows=(), records=(), settings=None):
    """rows: (video name, dollars[, 'YYYY-MM' of the row]) in this work copy's ledger; records: run records as paidjob saves them (shared by every work copy)"""
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_testbudget_')); (d / 'sessions').mkdir(); (d / 'runs').mkdir()
    (d / 'sessions/costs.csv').write_text(HEAD + ''.join(f'{(r[2] if len(r) > 2 else "2026-12")}-10T00:00:0{i % 10}Z,ops/x,youtube-studio,huggingface,earlier{i} [{r[0]}],{r[1]},,x\n' for i, r in enumerate(rows)))
    (d / 'engine.json').write_text(json.dumps(SETTINGS if settings is None else settings))
    for r in records: (d / 'runs' / f"{r['tag']}.json").write_text(json.dumps(r))
    old = (engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows)
    engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows = d / 'sessions/costs.csv', d / 'engine.json', d, (lambda: d / 'runs'), (lambda: TODAY), (lambda *a: [])
    try: yield d
    finally: engine.COSTS, engine.SETTINGS, paidjob.ROOT, paidjob.state_dir, clock.today, approve.ledger_rows = old


def rec(tag, video=LINE, worst=0.0, est=0.0, created='2026-12-20T00:00:00Z', actual=None, root='/another/work/copy'):
    return dict(tag=tag, key=tag, kind='check', video=video, items=[], worst=worst, est=est, created=created, state='open' if actual is None else 'closed', root=root,
                actual_written=actual is not None, actual_usd=actual)


def ask(worst=0.18, video=LINE):
    """-> (allowed, the guard's text): the line of numbers when allowed, the whole refusal when not"""
    try: return True, paidjob.guard(worst, video, None)
    except paidjob.Stop as e: return False, str(e)


def test_a_repo_test_run_is_judged_against_its_own_line_not_the_video_budget():
    with scratch([(LINE, 9.00)]): ok, out = ask()
    assert ok, f'$9.00 of repo test runs this month + $0.18 is under the $20 line and was refused: {out}'
    assert 'logged for repo test runs this month $9.00' in out and '$3.00 a run, $20.00 a month for repo test runs, $40.00 a month)' in out and 'a video' not in out, f'the line does not name the limits that applied: {out}'


def test_above_the_line_is_refused_and_the_refusal_names_the_test_budget():
    with scratch([(LINE, 19.90)]): ok, out = ask()
    assert not ok and out.startswith('REFUSED: $19.90 already logged for repo test runs this month plus $0.18 would pass the $20.00 test budget for the month, and there is no recorded approval ('), out
    assert 'video budget' not in out and '$20.00 a month for repo test runs' in out and out.endswith('Nothing was uploaded or launched.'), out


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
    assert not ok and 'already logged for this video plus $0.18 would pass the $7.50 video budget' in out and '$3.00 a run, $7.50 a video, $40.00 a month)' in out and 'test' not in out, out
    with scratch([(VIDEO, 7.32)]): ok, out = ask(video=VIDEO)
    assert ok and out.startswith('logged for this video $7.32, logged this month $7.32, '), out


def test_repo_test_spend_reaches_a_video_only_through_the_month_budget():
    with scratch([(VIDEO, 1.00), (LINE, 19.99)], [rec('open1', worst=0.50)]): ok, out = ask(video=VIDEO)
    assert ok and 'logged for this video $1.00' in out and 'logged this month $21.49' in out, f'a full test line must not hold a video back (and must show in the month): {out}'
    with scratch([(VIDEO, 1.00), (LINE, 19.90), ('another-video', 18.95)]): ok, out = ask(video=VIDEO)
    assert not ok and 'would pass the $40.00 month budget' in out and 'video budget' not in out and 'test budget' not in out, out


def test_the_run_limit_and_the_month_budget_still_refuse_a_repo_test_run():
    with scratch(): ok, out = ask(3.01)
    assert not ok and 'its worst case $3.01 is above the $3.00 limit' in out and 'test budget' not in out, out
    with scratch([('another-video', 39.90)]): ok, out = ask()
    assert not ok and '$39.90 already logged this month plus $0.18 would pass the $40.00 month budget' in out and 'test budget' not in out, out
    with scratch([(LINE, 19.90), ('another-video', 20.00)]): ok, out = ask()
    assert not ok and 'test budget' in out and 'month budget' in out, f'both lines are passed and both must be named: {out}'


def test_the_figure_is_written_once_and_a_missing_one_refuses():
    for bad in (None, 'twenty', 0):
        s = {k: v for k, v in SETTINGS.items() if k != 'test_month_budget_usd'}
        if bad is not None: s['test_month_budget_usd'] = bad
        with scratch(settings=s):
            try: out = paidjob.guard(0.18, LINE, None); raise AssertionError(f'test_month_budget_usd {bad!r}: the guard went ahead: {out}')
            except SystemExit as e: assert 'REFUSED' in str(e) and 'test_month_budget_usd' in str(e), e
            assert ask(video=VIDEO)[0], 'a video launch does not need the test line'
    real = json.loads((ROOT / 'ops/engine.json').read_text())
    assert real['test_month_budget_usd'] == 20 and real['run_limit_usd'] < real['test_month_budget_usd'] < real['month_budget_usd'], real
    assert 'test_month_budget_usd' not in engine.DEFAULTS, 'the figure lives in ops/engine.json only: a second copy can go stale'
    code = (ROOT / 'pipeline/spend_guard.py').read_text() + (ROOT / 'pipeline/paidjob.py').read_text() + (ROOT / 'pipeline/cloud_checks.py').read_text()
    assert not re.search(r'=\s*20(\.0+)?\s*(#|$)', code, re.M), 'a second copy of the 20 in the code'
    doc = [l for l in (ROOT / 'docs/CLOUD_CHECKS.md').read_text().splitlines() if '`repo-checks`' in l and 'test_month_budget_usd' in l]
    assert len(doc) == 1 and f"${real['test_month_budget_usd']:g} a calendar month" in doc[0] and f"${real['run_limit_usd']:g} run limit" in doc[0] and f"${real['month_budget_usd']:g} month budget" in doc[0], doc


def test_the_name_is_one_name():
    import cloud_checks
    assert cloud_checks.REPO_VIDEO is spend_guard.TEST_LINE == 'repo-checks'


if __name__ == '__main__':
    only = sys.argv[1:]; fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f) and (not only or n in only):
            try: f(); print('ok   ' + n)
            except Exception as e: fails.append(n); print(f'FAIL {n}: {type(e).__name__}: {e}')
    print('test budget: ' + (f'{len(fails)} FAILED' if fails else 'all good')); sys.exit(1 if fails else 0)
