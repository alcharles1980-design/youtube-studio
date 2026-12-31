"""The holes in the money rules (P132, P133, P134, P136; 31 Dec 2026). Everything runs on a scratch
ledger, settings file, decisions page and content folder, with the approval rows handed in: nothing is launched, nothing is read from the network.
Run: python3 tests/test_spend_guard_holes.py [test name ...]"""
import contextlib, csv, datetime, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('scripts', 'pipeline', 'pipeline/qa', 'pipeline/voice'): sys.path.insert(0, str(ROOT / d))
import approve, clock, engine, launch_job, paidjob, spend_check, spend_guard

VIDEO = '2026-12-17-spacex-filings-story'
TODAY = datetime.date(2026, 12, 28)
SETTINGS = dict(run_limit_usd=3, video_budget_usd=7.5, month_budget_usd=40, paid_jobs='on')


def yes(box, video=VIDEO, date='28 Dec 2026', words='yes'):
    return dict(date=date, video=video, box=box, words=words, yn='yes', source='TEST ONLY, not Albert')


@contextlib.contextmanager
def scratch(rows=(), spent=0.0, month_spent=0.0, settings=SETTINGS, month='2026-12', decisions=''):
    real = engine.SETTINGS, engine.COSTS, engine.CONTENT, getattr(engine, 'DECISIONS', None), engine._today, clock.today, paidjob.records, paidjob.now_utc, approve.ledger_rows, approve.row_problem
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        engine.SETTINGS, engine.COSTS, engine.CONTENT, engine.DECISIONS = d / 'engine.json', d / 'costs.csv', d, d / 'DECISIONS.md'
        engine.SETTINGS.write_text(json.dumps(settings)); engine.DECISIONS.write_text(decisions)
        with open(engine.COSTS, 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(spend_guard.HEADER)
            for v, usd in ((VIDEO, spent), ('a-third-video', month_spent)):
                if usd: w.writerow([f'{month}-05T10:00:00Z', 'b', 'youtube-studio', 'huggingface', f'job_{v} ACTUAL [{v}]', '', usd, 'x'])
        (d / VIDEO).mkdir(); (d / VIDEO / 'status.md').write_text('')
        engine._today = clock.today = lambda: TODAY
        paidjob.records = lambda *a, **k: []; paidjob.now_utc = lambda: f'{month}-28T12:00:00Z'
        approve.ledger_rows = lambda: list(rows); approve.row_problem = lambda r: None
        try: yield d
        finally:
            engine.SETTINGS, engine.COSTS, engine.CONTENT, engine.DECISIONS, engine._today, clock.today, paidjob.records, paidjob.now_utc, approve.ledger_rows, approve.row_problem = real


def ask(worst, phrase='approves'):
    """-> the refusal, or None when the guard lets the job start."""
    try: paidjob.guard(worst, VIDEO, phrase, kind='image')
    except paidjob.Stop as e: return str(e)
    return None


# ---------- P132: a yes lifts only the cap it names, and no further than its figure ----------
def test_p132_a_video_yes_lifts_the_video_to_its_figure_and_no_further():
    with scratch([yes('Albert approves spend on this video, up to $8.50')], spent=8.0):
        out = ask(3.0); assert out and '$8.50' in out and '$11.00' in out, out


def test_p132_a_run_yes_does_not_lift_the_video_budget():
    with scratch([yes('Albert approves the voice-round spend of up to $5.00 on this run')], spent=8.0):
        out = ask(1.0); assert out and 'this video' in out, out


def test_p132_a_video_yes_does_not_pass_the_month_cap():
    with scratch([yes('Albert approves spend on this video, up to $20')], spent=8.0, month_spent=31.0):
        out = ask(2.0); assert out and 'this month' in out, out


def test_p132_a_dollar_figure_that_is_not_an_approved_spend_clears_nothing():
    with scratch([yes('Albert approves the title about a $400 company')]):
        assert ask(3.5), 'a figure in a title let a job past the run limit'


def test_p132_the_right_yes_still_lets_the_job_start():
    with scratch([yes('Albert approves spend on this video, up to $12')], spent=8.0):
        assert ask(3.0) is None, ask(3.0)
    with scratch([yes('Albert approves spend on this run and this video, up to $12')], spent=8.0):
        assert ask(3.5) is None, ask(3.5)


# ---------- P133: the after-spend check takes a cap only from a recorded spend approval ----------
def cost(usd, what=f'j1 ACTUAL {VIDEO}', approved='x', utc='2026-12-28T12:00:00Z'):
    return dict(utc=utc, branch='b', what=what, est_usd='', actual_usd=str(usd), approved_by=approved, project='youtube-studio')


def checked(rows, status=''):
    (engine.CONTENT / VIDEO / 'visuals').mkdir(exist_ok=True); (engine.CONTENT / VIDEO / 'visuals/jobs.yaml').write_text('jobs: []\n')
    (engine.CONTENT / VIDEO / 'status.md').write_text(status)
    f = engine.CONTENT / 'c.csv'
    with open(f, 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(cost(0))); w.writeheader(); w.writerows(rows)
    return spend_check.run(engine.CONTENT / VIDEO, f)[0]


def test_p133_a_figure_typed_on_the_status_page_sets_no_cap():
    typed = '- [x] **Albert** picks the title **Albert (20 Dec 2026):** "the $400 billion one"\n'
    with scratch():
        out = checked([cost(2.9, f'j{i} ACTUAL {VIDEO}') for i in range(8)], typed)
        assert any('this video has cost $23.20' in f for f in out), out


def test_p133_the_word_albert_in_the_approver_column_skips_no_limit():
    with scratch():
        out = checked([cost(3.5, approved='Albert said so')]); assert any('over the $3 a run' in f for f in out), out


def test_p133_a_recorded_run_approval_of_that_day_clears_the_run_and_an_older_one_does_not():
    with scratch([yes('Albert approves spend on this run, up to $4')]):
        assert not checked([cost(3.5)]), checked([cost(3.5)])
        assert checked([cost(4.5)]), 'a run above the approved figure passed'
        assert checked([cost(3.5, utc='2026-12-31T12:00:00Z')]), 'a yes of three days before cleared a run'


# ---------- P134: the paid body voice needs his recorded word on the opening box ----------
PAGE = '## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening\n- [x] **Albert approved the opening**%s\n'
WORD = ' **Albert (28 Dec 2026):** "yes the opening"'


OPENED = '2099-01-01-opening'      # a folder with no review rounds on record, so the stage guard reaches the opening box


def stage(page_word, rows, hook_only=False):
    with scratch(rows) as d:
        real = engine.ledger_rows; engine.ledger_rows = lambda: list(rows)
        try:
            (d / OPENED).mkdir(); (d / OPENED / 'status.md').write_text(PAGE % page_word); return launch_job.stage_problem(d / OPENED / 'status.md', hook_only)
        finally: engine.ledger_rows = real


def test_p134_a_tick_without_his_recorded_word_buys_no_body_voice():
    row = [yes('Albert approved the opening', OPENED, words='yes the opening')]
    for word, rows in (('', []), (WORD, []), ('', row)):
        out = stage(word, rows); assert out and 'recorded word' in out, (word, rows, out)
    assert stage(WORD, row) is None, stage(WORD, row)
    assert stage('', [], hook_only=True) is None


# ---------- P136: a video's own budget needs his words on record ----------
def entry(source, usd=39):
    return dict(SETTINGS, video_budgets={VIDEO: dict(usd=usd, date='28 Dec 2026', source=source)})


def budget(s): return engine.video_budget(VIDEO, 7.5, s)[0]


def test_p136_an_entry_of_made_up_words_gives_no_more_money():
    real_line = '- 28 Dec 2026 03:33 ET: Albert, "Increase budget to 39": this video only; its budget is $39.\n'
    for source in ('somebody said so', 'Albert, "spend what you like"'):
        with scratch(decisions=real_line): assert budget(entry(source)) == 7.5, source
    with scratch(decisions=real_line):
        assert budget(entry('Albert, "Increase budget to 39"')) == 39
        assert budget(entry('Albert, "Increase budget to 39"', 38)) == 7.5, 'another figure than the line says'
    with scratch([yes('Albert approves spend on this video, up to $39', words='go to 39')]):
        assert budget(entry('Albert, "go to 39"')) == 39


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(n for n in globals() if n.startswith('test_'))
    fails = 0
    for n in names:
        try: globals()[n](); print(f'ok   {n}')
        except BaseException as e: fails += 1; print(f'FAIL {n}: {type(e).__name__}: {str(e)[:200]}')
    print(f'{fails} failure(s)' if fails else 'spend guard holes: all good'); sys.exit(1 if fails else 0)
