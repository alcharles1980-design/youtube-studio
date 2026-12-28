"""The cloud gate's core (practice review before pass 5): the edges of the verdict, of the runs counted and of the money rules. NOTHING IS LAUNCHED AND NOTHING IS SPENT.
Run: python3 tests/test_cloud_bounds.py"""
import contextlib, datetime, importlib.util, io, json, os, pathlib, shutil, sys, tempfile, time, types
import cloud_gate_fixture as fx
from cloud_gate_fixture import expect, git, tmp

W = fx.World(); cc, cg, pj = W.cc, W.cg, W.pj
NS = types.SimpleNamespace


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()): return f(*a, **k)


# ---------- every state reaches the verdict ----------
def test_one_slot_that_is_not_green_keeps_the_commit_from_passing():
    for tool in ('gate', 'suite'):
        for state, want in (('GREEN', 0), ('ABSENT', 2), ('BROKEN', 2), ('PENDING', 2), ('UNPROVEN', 2), ('RUNNING', 3), ('RED', 1)):
            h = W.reset(); go = W.gate if tool == 'gate' else lambda: W.run(cc, 'suite')
            go(); h.finish_all()
            def poll(*a, real=cc.poll):
                seen = real(*a); seen[list(seen)[-1]].state = state; return seen
            with fx.patched(cc, poll=poll): code, out = go()
            expect(code == want, f'{tool}, one slot {state}: exit {code}: {out[-500:]}')


def test_only_a_python_test_file_is_run_again_and_again():
    odd = ['tests/test_x.pyi', 'tests/test_x.py.orig']; expect(cg.repeated(odd) == [] and cg.unrepeated(odd) == [], f'{cg.repeated(odd)} {cg.unrepeated(odd)}')


def test_a_job_with_no_key_is_not_of_the_plan():
    h = W.reset(); h.jobs.append(dict(id='b' * 24, labels=dict(ys_gate=W.sha, ys_run='old-run'), stage='RUNNING', spec=dict(tag='old-run')))
    code, out = W.gate(); expect(code != 0 and len(h.jobs) == 1 and 'not of this plan' in out, f'{code} {len(h.jobs)} {out}')


def test_every_end_line_counts():
    for lines, want in (((f'{cc.END} t reds=0 open=1', f'{cc.END} t reds=0 open=0'), 'endopen'), ((f'{cc.END} t reds=1 open=0', f'{cc.END} t reds=0 open=0'), 'red')):
        got = cc.read_log(list(lines), 't')[0]; expect(got == want, f'{lines}: {got}')


def test_what_was_bought_is_the_listing_seen_not_only_its_size():
    W.reset(); calls = []
    with fx.patched(cc, buy=lambda *a, real=cc.buy: calls.append(a) or real(*a)): W.tests()
    h = W.reset(); a = list(calls[0]); a[6] = NS(state='ABSENT', jobs=[NS(tag='run-a')])
    with fx.patched(cc, jobs_known=lambda *x: ({'run-b': (None, None)}, [])): out = quiet(cc.buy, h, *a[1:])
    expect(not h.jobs and 'its jobs changed' in str(out), f'{len(h.jobs)} {out}')


# ---------- what a job's run of a file says ----------
def runner():
    spec = importlib.util.spec_from_file_location('run_check_bounds', fx.ROOT / 'pipeline/cloudjobs/run_check.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.Run.say = lambda self, text: (self.log.write(text + '\n'), self.log.flush())[0]
    return m


def one(body, limit=60, deadline=600, extra=None):
    m = runner(); d = tmp('ys_bounds_'); (d / 'tests/sub').mkdir(parents=True); (d / 'tests/test_x.py').write_text(body)
    for f, text in (extra or {}).items(): (d / f).write_text(text)
    run = m.Run(d, time.time() + deadline, dict(os.environ)); quiet(m.run_repeat, run, d, dict(files=['tests/test_x.py'], times=1, limit=limit)); return m, run.steps[0]


def test_every_way_to_leave_with_a_word_or_a_number_is_a_red():
    for how in ('"a test failed"', '2', '124', '143'):
        _, s = one(f'import sys\ndef test_a():\n    pass\ntest_a()\nsys.exit({how})\n'); expect(not s['ok'] and not s.get('none'), f'sys.exit({how}): {s}')


def test_a_run_given_less_than_its_limit_is_cut_not_red():
    _, s = one('import time\ntime.sleep(30)\n', limit=3, deadline=2.2); expect(s.get('cut') and s.get('none'), f'{s}')


def test_a_file_of_the_same_name_elsewhere_counts_for_nothing():
    _, s = one('def test_a():\n    pass\nimport sys, os\nsys.path.insert(0, os.path.join(sys.path[0], "sub"))\nimport importlib\nother = importlib.import_module("test_x")\nother.test_a()\n',
               extra={'tests/sub/test_x.py': 'def test_a():\n    pass\n'})
    expect(not s['ok'], f'{s}')


def test_a_command_that_begins_with_setup_is_no_setup():
    m = runner(); expect(m.setup_only('repo_ci: setup') and not m.setup_only('repo_ci: setup\nrepo_ci: setup_tests.sh'), 'setup_only')


# ---------- the money rules under the launch ----------
KW = dict(kind='wan', video='2026-01-01-case', key='k' * 16, items=['a'], flavor='cpu-upgrade', price_h=1.0, timeout=3600, est=.01, what='x')


def maker(h):
    def create(tag, labels):
        h.jobs.append(dict(id=str(len(h.jobs)) * 24, labels=labels, stage='RUNNING')); return h._job(h.jobs[-1])
    return create


def refused(f, *a, **k):
    try: quiet(f, *a, **k)
    except pj.Stop as e: return str(e)
    return ''


def test_a_refusal_to_look_is_not_a_job_that_is_gone():
    class E403(Exception): response = NS(status_code=403)
    def no(*a): raise E403('forbidden')
    h = W.reset(); W.tests(); h.hook['inspect_job'] = no; W.tests(); h.hook.clear(); r = W.records()[0]
    expect(r['state'] == 'open' and r['actual_usd'] is None, f"the job may still run: {r['state']} {r['stage']} {r['actual_usd']}")


def test_a_found_job_is_paid_in_the_month_it_was_made():
    h = W.reset(); W.tests(); shutil.rmtree(W.r / '.git/ys_paid_runs'); h.finish_all()
    def job(j, real=h._job):
        o = real(j); o.created_at = datetime.datetime(2026, 12, 1, 1, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=5))); return o      # 30 November, 20:00 UTC
    h._job = job; W.tests(); expect(W.records()[0]['created'] == '2026-11-30T20:00:00Z', W.records()[0]['created'])


def test_two_jobs_that_failed_and_were_found_on_the_hub_stop_a_third():
    h = W.reset()
    for i in 'ab': h.jobs.append(dict(id=i * 24, labels=dict(ys_key=KW['key'], ys_run='run-' + i), stage='ERROR'))
    said = refused(pj.start, h, create=maker(h), **KW); expect('failed twice' in said and len(h.jobs) == 2, f'{said} {len(h.jobs)}')


def test_one_item_is_never_in_two_open_runs():
    h = W.reset(); quiet(pj.start, h, create=maker(h), **KW)
    said = refused(pj.start, h, create=maker(h), **dict(KW, key='m' * 16, items=['a', 'b'])); expect('still open for' in said and len(h.jobs) == 1, f'{said} {len(h.jobs)}')


def test_a_found_job_counts_against_the_limit_at_its_worst():
    h = W.reset(); h.price = 0.001; W.gate(); shutil.rmtree(W.r / '.git/ys_paid_runs'); W.gate(); h.finish(h.jobs[0], 'setup'); h.price = 0.0022
    n = len(h.jobs); code, out = W.gate('--again'); expect(len(h.jobs) == n and 'REFUSED' in out, f'{len(h.jobs) - n} bought: {out[-500:]}')


def test_the_months_line_is_asked_with_the_worst_case():
    f = W.r / 'ops/engine.json'; before = f.read_text(); f.write_text(json.dumps(dict(json.loads(before), test_month_budget_usd=0.005)))
    try:
        h = W.reset(); code, out = W.tests(); expect(not h.jobs, f'a worst case of $0.01 with $0.005 left: {len(h.jobs)} {out}')
    finally: f.write_text(before)


def test_a_commit_is_bought_with_the_job_program_its_record_holds():
    h = W.reset(); h.down.add('list_jobs_hardware'); W.gate(); h.down.clear(); f = W.r / 'pipeline/cloudjobs/run_check.py'; old = f.read_text(); head = git(W.r, 'rev-parse', 'HEAD')
    f.write_text('# another program\n' + old); git(W.r, 'commit', '-qam', 'program')
    try: W.gate(); expect(h.jobs and {j['command'][3] == old for j in h.jobs} == {True}, f"{len(h.jobs)} {[j['command'][3][:20] for j in h.jobs][:2]}")
    finally: git(W.r, 'reset', '-q', '--hard', head)


def actual_rows(): return [r.split(',')[-2] if r.count('"') == 0 else r.rsplit('",', 1)[1].split(',')[1] for r in W.rows() if ' ACTUAL ' in r]


def one_record():
    h = W.reset(); W.tests(); return h, W.records()[0]


def test_only_a_404_says_the_job_is_gone():
    for status in (400, 401, 403, 404, 408, 410, 429, 500, 503):
        class E(Exception): response = NS(status_code=status)
        def inspect_job(job_id): raise E('x')
        got = pj.inspect_stage(NS(inspect_job=inspect_job), 'j'); expect(got == ('DELETED' if status == 404 else 'UNKNOWN'), f'HTTP {status}: {got}')


def test_a_launch_nobody_saw_is_charged_at_the_worst_case():
    h = W.reset(); h.down.add('run_job'); W.tests(); tag = W.records()[0]['tag']; quiet(pj.abandon, h, tag); r = W.records()[0]
    expect(r['actual_usd'] == r['worst'] == 0.01 and [float(x) for x in actual_rows()] == [r['worst']], f"{r['actual_usd']} {r['worst']} {actual_rows()}")


def test_a_cancel_the_hub_does_not_confirm_books_nothing():
    h, r = one_record(); h.cancel_job = lambda job_id: None; rc = quiet(pj.abandon, h, r['tag']); r = W.records()[0]
    expect((rc, r['state'], r['actual_usd'], actual_rows()) == (1, 'open', None, []), f"{rc} {r['state']} {r['actual_usd']} {actual_rows()}")


def test_abandoning_a_launch_with_no_reply_asks_the_hub_for_its_job():
    h, r = one_record(); pj.save(dict(r, job_id=None, launching='x', stage=None)); quiet(pj.abandon, h, r['tag']); r = W.records()[0]
    expect((h.jobs[0]['stage'], r['stage'], r['job_id']) == ('CANCELED', 'CANCELED', h.jobs[0]['id']), f"{h.jobs[0]['stage']} {r['stage']} {r['job_id']}")


def test_a_job_never_asked_for_costs_nothing():
    h, r = one_record(); h.jobs.clear(); pj.save(dict(r, job_id=None, launching=None, stage=None)); quiet(pj.abandon, h, r['tag']); r = W.records()[0]
    expect((r['stage'], r['actual_usd']) == ('NEVER_LAUNCHED', 0), f"{r['stage']} {r['actual_usd']}")


def test_a_job_with_no_known_running_time_is_charged_at_the_worst_case():
    h, r = one_record()
    def job(j, real=h._job):
        o = real(j); o.durations = None; return o
    h._job = job; h.finish_all(); W.tests(); r = W.records()[0]; expect(r['actual_usd'] == r['worst'] == 0.01 and r['est'] != r['worst'], f"{r['actual_usd']} {r['worst']}")


def test_a_job_of_last_month_still_out_counts_against_the_line():
    h, r = one_record(); (W.r / 'sessions/costs.csv').write_text(W.head); f = W.r / 'ops/engine.json'; before = f.read_text()
    f.write_text(json.dumps(dict(json.loads(before), test_month_budget_usd=0.015)))
    try:
        pj.save(dict(r, created='2026-11-30T23:59:00Z')); said = refused(pj.guard, 0.01, r['video'], kind='check'); expect(said, 'open, made last month: $0.01 of it and $0.01 more is over $0.015')
        for x in (W.r / '.git/ys_paid_runs').glob('*.json'): x.unlink()
        expect(not refused(pj.guard, 0.01, r['video'], kind='check'), 'with no job out the same launch passes')
    finally: f.write_text(before)


def test_two_launches_the_hub_turned_away_are_not_two_failures():
    h = W.reset()
    def busy(): raise fx.TooManyRequests('429')
    h.hook['run_job'] = busy; W.tests(); W.tests(); h.hook.clear(); code, out = W.tests(); expect(len(h.jobs) == 1 and len(W.records()) == 3, f'{len(h.jobs)} {len(W.records())} {code} {out}')


def test_a_job_still_without_a_reply_counts_against_the_limit():
    h = W.reset(); h.price = 0.001; asked = []
    def run_job():
        asked.append(1)
        if len(asked) != 1: raise fx.Down('no reply')
    h.hook['run_job'] = run_job; W.gate(); h.hook.clear(); got = [j for j in h.jobs]
    expect(len(got) == 1, f'one job made: {len(got)}'); h.finish(got[0], 'setup'); h.price = 0.0022; code, out = W.gate('--again')
    expect(len(h.jobs) == 1 and 'REFUSED' in out, f'nine launches without a reply ($0.41) and one more ($0.10): {len(h.jobs)} {out[-700:]}')


if __name__ == '__main__': fx.main(globals(), 'the edges of the verdict, of the runs counted and of the money rules')
