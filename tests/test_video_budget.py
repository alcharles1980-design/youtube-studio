"""One video may have its own money figure (Albert, 27 Dec 2026 23:41 ET: SpaceX to $11, that video only): every guard asks scripts/engine.py video_budget(), and whatever
cannot be read gives no video more money. Everything here runs on a scratch ledger, settings file and content folder; nothing is launched."""
import contextlib, csv, datetime, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('scripts', 'pipeline', 'pipeline/qa', 'pipeline/render'): sys.path.insert(0, str(ROOT / d))
import engine, spend_guard, paidjob, cloud_render, spend_check, pm, clock

OWN, OTHER = '2026-12-17-spacex-filings-story', '2026-12-18-another-story'
ENTRY = dict(usd=11, date='27 Dec 2026', source="Albert, 'Yes for both'")
SETTINGS = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, test_month_budget_usd=30, paid_jobs='on', video_budgets={OWN: ENTRY})
TICK = '- [x] **Albert** approves spend above $7.50 on this video, up to $%s **Albert (27 Dec 2026):** "yes"\n'


@contextlib.contextmanager
def scratch(spent=9.0, settings=SETTINGS, status=None, month_spent=0.0):
    real = engine.SETTINGS, engine.COSTS, engine.CONTENT, paidjob.records, clock.today
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp); engine.SETTINGS, engine.COSTS, engine.CONTENT = d / 'engine.json', d / 'costs.csv', d
        engine.SETTINGS.write_text(json.dumps(settings))
        stamp = paidjob.now_utc()
        with open(engine.COSTS, 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(spend_guard.HEADER)
            for v, usd in ((OWN, spent), (OTHER, spent), ('a-third-video', month_spent)):
                if usd: w.writerow([stamp, 'b', 'youtube-studio', 'huggingface', f'job_{v} ACTUAL [{v}]', '', usd, 'x'])
        for v in (OWN, OTHER):
            (d / v).mkdir(); (d / v / 'status.md').write_text(status or '')
        paidjob.records = lambda *a, **k: []; clock.today = lambda: datetime.date(2026, 12, 28)
        real_today = engine._today; engine._today = clock.today
        try: yield d
        finally:
            engine.SETTINGS, engine.COSTS, engine.CONTENT, paidjob.records, clock.today = real; engine._today = real_today


def launch(video, worst=1.0):
    try: return True, paidjob.guard(worst, video, None, kind='image')
    except paidjob.Stop as e: return False, str(e)


def brakes():
    s = engine.checked_limits(engine.settings())[0]
    snap = dict(settings=s, setting_problems=[], wip=0, videos=[dict(folder=v, spent=engine.video_spend(v), open=1) for v in (OWN, OTHER)], ready_to_upload=[], formula=dict(of=0, eli5=0))
    return engine.brake_items(snap, today=datetime.date(2026, 12, 28))[0]


def stopped(): return sorted(i['video'] for i in brakes() if i['code'] == 'video-budget')


def test_money_guard_gives_the_one_video_its_figure_and_no_other():
    with scratch():
        ok, out = launch(OWN); assert ok and '$11.00 a video' in out, out
        ok, out = launch(OTHER); assert not ok and '$7.50 video budget' in out, out
        ok, out = launch(OWN, 2.5); assert not ok and '$11.00 video budget' in out, out


def test_run_limit_and_month_cap_stay_above_it():
    with scratch(spent=1.0): ok, out = launch(OWN, 3.01); assert not ok and 'above the $3.00 limit' in out, out
    with scratch(spent=1.0, month_spent=37.5): ok, out = launch(OWN, 1.0); assert not ok and '$40.00 month budget' in out and 'video budget' not in out, out


def test_cloud_render_engine_board_and_pm_agree():
    with scratch() as d:
        ok, line = cloud_render.video_guard(d / OWN, 1.0); assert ok and 'of $11.00' in line and 'video_budgets' in line, line
        ok, line = cloud_render.video_guard(d / OTHER, 1.0); assert not ok and '$7.50' in line, line
        assert stopped() == [OTHER]
    with scratch(spent=11.0): assert stopped() == sorted([OWN, OTHER])
    assert engine.video_budget(OWN, 7.5, SETTINGS)[:2][0] == 11


BAD = ('11', True, -1, 0, float('nan'), float('inf'), None, [], 40.01, 1e9)


def test_a_bad_entry_gives_the_general_limit_and_is_said_out_loud():
    entries = [dict(ENTRY, usd=v) for v in BAD] + [11, {}, None, [], 'x', dict(ENTRY, date='tomorrow'), dict(ENTRY, date='16 Dec 2026'), dict(ENTRY, date='29 Dec 2026'),
               dict(ENTRY, date='31 Feb 2027'), dict(ENTRY, source=' '), dict(ENTRY, source=3), dict(ENTRY, extra=1), {'usd': 11, 'date': '27 Dec 2026'}]
    maps = [{OWN: e} for e in entries] + [[], 'all', 11, [OWN]]
    for m in maps:
        with scratch(settings=dict(SETTINGS, video_budgets=m)):
            ok, out = launch(OWN); assert not ok and '$7.50 video budget' in out, (m, out)
            assert stopped() == sorted([OWN, OTHER]), m
            assert any(i['code'] == 'bad-video-budget' for i in brakes()), m
    for m in ({'spacex': ENTRY}, {'2026-12-17-spacex': ENTRY}, {OWN + ' ': ENTRY}, {}):
        with scratch(settings=dict(SETTINGS, video_budgets=m)):
            assert not launch(OWN)[0], m
            assert bool([i for i in brakes() if i['code'] == 'bad-video-budget']) == bool(m), m


def test_an_entry_never_saves_a_general_limit_or_a_month_budget_that_cannot_be_read():
    for key in ('video_budget_usd', 'month_budget_usd'):
        with scratch(spent=1.0, settings=dict(SETTINGS, **{key: 'lots'})): ok, out = launch(OWN); assert not ok and key in out, out


def test_a_ticked_box_counts_in_every_guard_and_only_with_its_approval_row():
    import approve
    real = approve.ledger_rows, approve.row_problem
    row = dict(video=OTHER, yn='yes', date='27 Dec 2026', words='yes', box='approves spend above $7.50 on this video, up to $12')
    try:
        approve.row_problem = lambda r: None
        for rows, good in (([row], True), ([], False), ([dict(row, yn='no')], False), ([dict(row, video=OWN)], False)):
            approve.ledger_rows = lambda rows=rows: rows
            with scratch(status=TICK % '12') as d:
                assert launch(OTHER)[0] is good, rows
                assert cloud_render.video_guard(d / OTHER, 1.0)[0] is good, rows
                assert (OTHER not in stopped()) is good, rows
        approve.ledger_rows = lambda: [row]; approve.row_problem = lambda r: 1 / 0      # the check of the row cannot run
        with scratch(status=TICK % '12'): assert not launch(OTHER)[0] and launch(OWN)[0]
    finally: approve.ledger_rows, approve.row_problem = real


def test_the_picture_spend_check_allows_the_figure_but_not_a_big_run():
    job = lambda *usd: [dict(utc=f'2026-12-27T0{i}:00:00Z', what=f'j{i} ACTUAL {OWN}', actual_usd=str(u), est_usd='', approved_by='x', branch='b', project='youtube-studio') for i, u in enumerate(usd)]
    with scratch() as d:
        cap, _, own = engine.video_budget(d / OWN, 5)
        assert (cap, own) == (11, True) and engine.video_budget(d / OTHER, 5)[2] is False
    assert not spend_check.analyse([], job(3, 3, 3, 1.5), own=11)[0]
    assert any('over $11' in f or 'over the $11' in f for f in spend_check.analyse([], job(3, 3, 3, 2.5), own=11)[0])
    assert any('over the $3 a run' in f for f in spend_check.analyse([], job(3.5), own=11)[0])
    with scratch() as d:
        (d / OWN / 'visuals').mkdir(); (d / OWN / 'visuals/jobs.yaml').write_text('jobs: []\n')
        with open(d / 'c.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, list(job(1)[0])); w.writeheader(); w.writerows(job(3, 3, 3, 1.5))
        assert not spend_check.run(d / OWN, d / 'c.csv')[0]


def test_this_repo_gives_spacex_sixteen_dollars_and_no_other_video_more():      # Albert, 28 Dec 2026 03:33 ET: "Increase budget to 16", this video only
    s = engine.settings()
    assert engine.video_budget(OWN, s['video_budget_usd'], s)[0] == 16
    assert all(engine.video_budget(v.name, s['video_budget_usd'], s)[0] == s['video_budget_usd'] for v in engine.video_dirs() if v.name not in s['video_budgets'])
    assert f'a video, $16 for {OWN}' in engine.render_board(engine.snapshot()), 'the board names the one figure that differs'
    page = pm.render_report(pm.gather())
    assert any(OWN[11:] in line and 'of $16' in line for line in page.splitlines()), [l for l in page.splitlines() if OWN[11:] in l]


if __name__ == '__main__':
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except BaseException as e:
                fails += 1; print(f'FAIL {n}: {type(e).__name__}: {str(e)[:300]}')
    print(f'{__file__}: {fails} failure(s)' if fails else f'{__file__}: all good'); raise SystemExit(1 if fails else 0)
