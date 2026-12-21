"""PERMANENT regression tests for the cloud orchestrator: one test per bug from every review, each named with its review file and row. A bug that comes back fails here by name.
Reviews: hf_phase1_review.md (P1), review2 (P2), review3 (P3), review4 (P4), review5 (P5), review6 (P6), hf_cloud_v2_review1.md (V1). Rows that are not about the cloud orchestrator (fonts, jq, rule ids, registry, status lines,
depth plates) have their own tests elsewhere and are not repeated here; P3 rows P1/P2 and P5 row N2 are covered by tests/test_cloud_states.py. Nothing is launched for real: a fake hub, a virtual clock.
Run: python3 tests/test_cloud_regressions.py"""
import contextlib, io, json, os, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T
C, ROWS, FakeApi, Patched = T.C, T.ROWS, T.FakeApi, T.Patched


def _start(w, v, api, n=2, **k): return C.run(v, w, n, None, 'cpu-upgrade', wait=False, api=api, **k)
def _rec(w): return C.load_run(w)
def _acts(): return [r for r in ROWS if 'ACTUAL' in r['what']]


class HubApi(FakeApi):
    """a hub that can lose a reply (the job exists, the call raises), hide jobs from the list, fail the list, refuse a cancel, or not confirm one"""
    def __init__(s, stage='RUNNING'): super().__init__(stage); s.hide = False; s.lose_reply = False; s.fail_list = False; s.cancel_fails = False; s.cancel_confirms = True; s.list_calls = 0
    def run_job(s, **k):
        j = super().run_job(**k)
        if s.lose_reply: raise ConnectionError('reply lost after the job was created')
        return j
    def list_jobs(s, labels=None, **k):
        s.list_calls += 1
        if s.fail_list: raise OSError('429 too many requests')
        return [] if s.hide else super().list_jobs(labels=labels)
    def cancel_job(s, *, job_id):
        if s.cancel_fails: raise RuntimeError('503')
        s.cancelled.append(job_id)
        if s.cancel_confirms: s.canceled_ids.add(job_id)


def _half_launched(api, n=2):
    """a record a crash left half launched: nothing created, nothing marked"""
    ROWS.clear(); w, v = T.make_page(); _start(w, v, api, n=n); rec = _rec(w); rec['phase'] = 'launching'
    for j in rec['jobs']: j['job_id'] = None; j['launching'] = None; j['uploaded'] = False; j['stage'] = None
    rec['spec_up'] = False; C.save_run(w, rec); api.launched.clear(); return w, v, rec


def _cache_all(w, chunks_):
    (w / 'chunks').mkdir(exist_ok=True)
    for c in chunks_: (w / 'chunks' / f"{c['key']}.mp4").write_bytes(b'x')


# ---------- V1: hf_cloud_v2_review1.md ----------
def test_V1_row1_a_failing_download_does_not_busy_loop_and_gives_up_naming_fetch_and_abandon():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); api.list_calls = 0; T.SLEPT.clear(); t0 = T.VT[0]; rcs = []
    import huggingface_hub
    def dl(*a, **k): raise OSError('tar gone')
    buf = io.StringIO()
    with Patched((huggingface_hub, 'hf_hub_download', dl)), contextlib.redirect_stdout(buf):
        for _ in range(12):
            rcs.append(C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False))
            if rcs[-1] != 3: break
    assert rcs[-1] == 1 and len(rcs) <= C.FETCH_GIVE_UP + 1, rcs
    assert 'fetch' in buf.getvalue() and 'abandon' in buf.getvalue()
    assert T.VT[0] - t0 >= 60 and all(s >= 10 for s in T.SLEPT[-3:]), 'every answer 3 slept with a growing gap'
    assert api.list_calls <= 14, ('hub calls', api.list_calls)
    assert _rec(w)['state'] == 'open' and len(api.launched) == 1


def test_V1_row1_hub_calls_per_minute_have_a_hard_cap_in_code():
    calls = []; api = Throttled = C.throttled(FakeApi()); t0 = T.VT[0]; real = api._api.create_repo
    api._api.create_repo = lambda *a, **k: calls.append(T.VT[0])
    for _ in range(C.HUB_CALLS_PER_MIN * 3): api.create_repo()
    for i, t in enumerate(calls): assert sum(1 for u in calls[i:] if u < t + 60) <= C.HUB_CALLS_PER_MIN
    assert T.VT[0] - t0 >= 100, 'three minutes of calls took at least two minutes of waiting'


def test_V1_row2_a_half_launched_record_with_every_chunk_cached_launches_nothing_and_closes():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, [c for j in rec['jobs'] for c in j['chunks']]); nrows = len(ROWS)
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, launch=False) == 1 and not api.launched, 'launch=False never launches'
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 0 and not api.launched, 'nothing is left to film'
    r = _rec(w); assert r['state'] == 'closed' and r['closed_reason'] == 'nothing-to-film'
    assert all(a['actual'] == 0 for a in _acts()) and len(_acts()) == 2, 'the ESTIMATE rows are cancelled by $0 ACTUAL rows'


def test_V1_row2_only_the_jobs_that_still_need_filming_are_launched_and_the_budget_is_checked_again():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, rec['jobs'][1]['chunks'])
    seen = []
    with Patched((C, 'guard', lambda est, worst, n, tooling=False, spend_now=0.0: (seen.append((est, worst, n, spend_now)), (False, ['REFUSED: test']))[1])):
        assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 2 and not api.launched, 'a refusing budget stops the continue before any launch'
    assert seen and seen[0][2] == 1 and seen[0][3] == -rec['estimate'], seen      # one job left; its own ESTIMATE is taken out of the month
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False) == 3 and len(api.launched) == 1
    assert [j['stage'] for j in _rec(w)['jobs']] == ['SCHEDULING', 'NOT_NEEDED']


def test_V1_row2_a_waiting_call_with_no_record_never_starts_a_run_row8():
    w, v = T.make_page(); api = HubApi()
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, launch=False) == 2 and not api.launched and _rec(w) is None
    assert C.wait_for(api, w, seconds=0) is True, 'wait_for on a work folder with no record does not raise'


def test_V1_row3_status_and_abandon_find_a_job_the_record_does_not_know_by_its_label_and_charge_its_worst_case():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); api.lose_reply = True; api.hide = True; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = _start(w, v, api, n=1)
    assert rc == 1 and len(api.launched) == 1 and not _rec(w)['jobs'][0]['job_id'], 'the job exists, the record has no id'
    api.lose_reply = False
    with contextlib.redirect_stdout(buf): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False) == 1 and len(api.launched) == 1, 'a launch mark with no listed job stops; no second job'
    api.hide = False; out = io.StringIO()
    with contextlib.redirect_stdout(out): C.status(w, api)
    assert 'NOT IN THE RECORD but on the hub' in out.getvalue(), out.getvalue()
    tag = _rec(w)['tag']
    with contextlib.redirect_stdout(buf): C.abandon(api, w, tag)
    r = _rec(w); assert r['state'] == 'closed' and api.cancelled == ['job0000000000000000'], api.cancelled
    a = _acts(); assert len(a) == 1 and a[0]['actual'] == C._worst_of(r, r['jobs'][0]) and a[0]['actual'] > 0, a
    assert not C.failures_file(w).exists(), 'and it is not a chunk failure'


def test_V1_row3_a_launch_mark_with_no_job_anywhere_is_charged_at_the_worst_case_not_zero():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); api.lose_reply = True; api.hide = True
    with contextlib.redirect_stdout(io.StringIO()):
        _start(w, v, api, n=1); C.abandon(api, w, _rec(w)['tag'])
    r = _rec(w); a = _acts(); assert r['state'] == 'closed' and len(a) == 1 and a[0]['actual'] == C._worst_of(r, r['jobs'][0]) > 0, a
    assert not api.cancelled, 'nothing was found to cancel'


def test_V1_row4_abandon_is_not_a_chunk_failure_three_abandons_do_not_block_the_chunks():
    w, v = T.make_page(); api = HubApi()
    for _ in range(3):
        with contextlib.redirect_stdout(io.StringIO()):
            assert _start(w, v, api, n=2) == 3; C.abandon(api, w, _rec(w)['tag'])
        assert all(s == 'abandoned' for j in _rec(w)['jobs'] for s in j['chunk_status'].values()), _rec(w)['jobs'][0]['chunk_status']
    assert not C.failures_file(w).exists() or not json.loads(C.failures_file(w).read_text())
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=2) == 3, 'a fourth start still films all four chunks'
    assert sum(len(j['chunks']) for j in _rec(w)['jobs']) == 4


def test_V1_row5_a_failed_cancel_keeps_the_job_open_with_the_worst_case_charged():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.cancel_fails = True; buf = io.StringIO(); tag = _rec(w)['tag']
    with contextlib.redirect_stdout(buf): rc = C.abandon(api, w, tag)
    r = _rec(w); j = r['jobs'][0]
    assert rc == 1 and r['state'] == 'open' and not j['terminal'] and j['stage'] != 'CANCELED' and 'COULD NOT CANCEL' in buf.getvalue(), (rc, j['stage'])
    a = _acts(); assert len(a) == 1 and a[0]['actual'] == C._worst_of(r, j), a
    api.cancel_fails = False
    with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, tag)
    assert _rec(w)['state'] == 'closed' and len(_acts()) == 1, 'closed once the hub confirms; the worst case was charged once'


def test_V1_row5_a_cancel_the_hub_does_not_confirm_is_not_marked_canceled():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.cancel_confirms = False
    with contextlib.redirect_stdout(io.StringIO()): rc = C.abandon(api, w, _rec(w)['tag'])
    assert rc == 1 and _rec(w)['state'] == 'open' and _rec(w)['jobs'][0]['stage'] != 'CANCELED'


def test_V1_row6_a_job_that_was_never_launched_gets_a_zero_actual_row():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=2); rec = _rec(w); rec['jobs'][1]['job_id'] = None; rec['jobs'][1]['launching'] = None; C.save_run(w, rec); api.launched.pop()
    with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, rec['tag'])
    zero = [a for a in _acts() if a['actual'] == 0 and 'NEVER_LAUNCHED' in a['what']]; assert len(zero) == 1, _acts()


def test_V1_row7_a_crash_between_the_record_and_the_estimate_rows_is_repaired_on_continue():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); n = [0]
    def boom(*a, **k): n[0] += 1; raise OSError('disk')
    with Patched((C, 'cost_row', boom)), contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=2) == 1
    assert not ROWS and _rec(w)['phase'] == 'launching' and not api.launched
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=2) == 3
    est = [r for r in ROWS if 'ESTIMATE' in r['what']]; assert len(est) == 2 and len(api.launched) == 2, ROWS


def test_V1_row9_a_hub_error_in_the_poll_is_reported_not_a_traceback():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.fail_list = True; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
    assert rc == 1 and 'STOPPED' in buf.getvalue() and 'abandon' in buf.getvalue() and _rec(w)['state'] == 'open'


def test_V1_row10_a_busy_lock_answers_4_and_render_video_sleeps_and_asks_again():
    import fcntl
    w, v = T.make_page(2); api = HubApi(); w.mkdir(exist_ok=True)
    with open(w / 'cloud_runs.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 4
    src = (T.ROOT / 'pipeline/render/engine/render_video.py').read_text(); assert 'while _rc in (3, 4)' in src and 'sleep(20)' in src


def test_V1_row11_a_record_is_not_added_to_the_history_twice():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); rec = _rec(w); keys = [c['key'] for c in rec['jobs'][0]['chunks']]
    with T._hf(T.make_tar(rec['jobs'][0]['chunks'], bad_keys={keys[1]})), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    old = _rec(w)['tag']; C._atomic(w / C.HISTORY, json.dumps([_rec(w)]))      # the crash left the old record in the history already
    api.stage = 'RUNNING'
    with contextlib.redirect_stdout(io.StringIO()): _start(w, v, api, n=1)
    assert [h['tag'] for h in json.loads((w / C.HISTORY).read_text())].count(old) == 1


def test_V1_row13_every_test_has_its_own_temp_folder_that_is_removed_and_none_is_left_behind():
    base = pathlib.Path(T._BASE); assert base.name.startswith('ys_cloudtest_') and base.parent == pathlib.Path('/tmp') or base.name.startswith('ys_cloudtest_')
    before = len(list(pathlib.Path(tempfile.gettempdir().rsplit('/ys_cloudtest_', 1)[0]).glob('ys_cloudtest_*')))
    subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "%s"); import test_cloud_render as T; T.make_page()' % pathlib.Path(__file__).resolve().parent], check=True, capture_output=True)
    after = len(list(pathlib.Path(tempfile.gettempdir().rsplit('/ys_cloudtest_', 1)[0]).glob('ys_cloudtest_*'))); assert after == before, (before, after)


# ---------- P1: hf_phase1_review.md ----------
def test_P1_row1_a_second_call_never_launches_a_second_run_while_one_is_open():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=2); n = len(api.launched)
    for _ in range(3): C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api)
    assert len(api.launched) == n and C.start(api, v, w, 2, 'cpu-upgrade') == 2


def test_P1_row2_the_worst_case_counts_every_attempt():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); r = _rec(w)
    assert r['worst'] == round(sum(t / 60 * r['price'] for t in r['timeouts']) * C.ATTEMPTS, 4) and api.last['attempts'] == C.ATTEMPTS == 2


def test_P1_row3_the_tooling_flag_is_kept_in_the_record_and_on_every_row():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1, tooling=True); r = _rec(w); assert r['tooling'] is True
    with T._hf(T.make_tar(r['jobs'][0]['chunks'])), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api, tooling=False)
    assert ROWS and all(x['tooling'] for x in ROWS), ROWS


def test_P1_row4_a_failed_download_leaves_one_actual_row_and_no_traceback():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: (_ for _ in ()).throw(OSError('x')))), contextlib.redirect_stdout(io.StringIO()):
        assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 3 and C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 3
    assert len(_acts()) == 1


def test_P1_row17_the_month_budget_is_checked_before_launch_and_refuses_when_it_cannot_run():
    import spend as sp
    with Patched((sp, 'spend', lambda **k: 39.99)): ok, lines = C.guard(0.01, 0.5, 1)
    assert not ok and 'month budget' in ' '.join(lines)
    with Patched((sp, 'spend', lambda **k: (_ for _ in ()).throw(OSError('x')))): ok, lines = C.guard(0.01, 0.02, 1)
    assert not ok and 'could not run' in ' '.join(lines)      # P2 N9 / P3 N9: an error is a refusal, never a skip


# ---------- P2: hf_phase1_review2.md ----------
def test_P2_N3_a_completed_job_with_wrong_frames_closes_the_run_and_is_filmed_again_later():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); r = _rec(w); k = r['jobs'][0]['chunks'][1]['key']
    with T._hf(T.make_tar(r['jobs'][0]['chunks'], bad_keys={k})), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1
    assert _rec(w)['state'] == 'closed'; api.stage = 'RUNNING'
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=1) == 3
    assert [c['key'] for c in _rec(w)['jobs'][0]['chunks']] == [k]


def test_P2_N4_uploads_are_checked_again_after_a_crash_before_any_launch():
    api = HubApi(); w, v, rec = _half_launched(api, n=2)
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False) == 3
    ups = [u[0].rsplit('/', 1)[1] for u in api.uploads]; assert 'work_0.tar' in ups and 'work_1.tar' in ups and 'jobspec.json' in ups and len(api.launched) == 2


def test_P2_N6_a_job_that_ran_another_playwright_is_not_cached():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1)
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], env='1.63.0')), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1
    assert not list((w / 'chunks').glob('*.mp4'))


def test_P2_N9_an_unknown_running_time_is_charged_at_every_attempt():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('ERROR'); api.inspect_job = lambda *, job_id: (_ for _ in ()).throw(RuntimeError('500'))
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    r = _rec(w); a = _acts(); assert a and a[0]['actual'] == round(r['timeouts'][0] / 60 * C.ATTEMPTS * r['price'], 4), a


def test_P2_N11_an_unknown_or_missing_job_is_inspected_and_never_assumed_deleted():
    class A(HubApi):
        def inspect_job(self, *, job_id): raise RuntimeError('404 not found')
    w, v = T.make_page(); api = A('RUNNING'); _start(w, v, api, n=1); api.list_jobs = lambda **k: []; C.wait_for(api, w, seconds=0)
    assert _rec(w)['jobs'][0]['stage'] == 'NOT_FOUND' and _rec(w)['state'] == 'open'


# ---------- P3 / P4 / P5 ----------
def test_P4_R1_and_P5_N1_a_failed_or_wrong_job_is_never_relaunched_by_the_loop_while_a_sibling_runs():
    w, v = T.make_page(); api = HubApi('RUNNING'); _start(w, v, api, n=2); n = len(api.launched)
    api.list_jobs = lambda labels=None, **k: [T.Job('job%016d' % i, 'ERROR' if i == 0 else 'RUNNING') for i in range(2)]
    for _ in range(4):
        with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, launch=False)
    assert len(api.launched) == n and _rec(w)['state'] == 'open'


def test_P4_R2_a_job_that_ends_in_error_is_counted_as_a_failure_of_its_chunks():
    w, v = T.make_page(); api = HubApi('ERROR')
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert all(r == ['job-ERROR'] for r in json.loads(C.failures_file(w).read_text()).values()) and len(json.loads(C.failures_file(w).read_text())) == 4


def test_P4_R3_a_record_with_every_chunk_cached_is_closed_and_pays_nothing_more():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, [c for j in rec['jobs'] for c in j['chunks']])
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 0
    assert _rec(w)['state'] == 'closed' and not api.launched


def test_P4_R5_and_P5_N4_N6_one_lock_atomic_fsynced_writes_and_the_cli_takes_the_lock():
    import fcntl
    w, v = T.make_page(2); api = HubApi(); calls = []; real = os.fsync
    with Patched((os, 'fsync', lambda fd: (calls.append(fd), real(fd))[1])): _start(w, v, api, n=1)
    assert len(calls) >= 3 and not list(w.glob('.cloud_run.json.*.tmp'))
    src = pathlib.Path(C.__file__).read_text(); cli = src[src.index("elif a[0] in ('status', 'wait', 'fetch', 'abandon')"):]
    assert 'with locked(work)' in cli and cli.index('with locked(work)') < cli.index('abandon(api')


def test_P4_R6_the_refusal_message_names_the_file_to_delete_after_the_cause_is_fixed():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); r = _rec(w); k = [c['key'] for c in r['jobs'][0]['chunks']]
    for _ in range(2):
        with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], bad_keys=set(k))), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
        api.stage = 'RUNNING'
        with contextlib.redirect_stdout(io.StringIO()): _start(w, v, api, n=1)
        api.stage = 'COMPLETED'
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): C.start(api, v, w, 1, 'cpu-upgrade')
    assert 'cloud_failures.json' in buf.getvalue()


def test_P5_N5_a_launch_the_list_does_not_show_yet_is_not_launched_twice():
    w, v = T.make_page(); api = HubApi(); api.lose_reply = True; api.hide = True
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in range(3): C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False)
    assert len(api.launched) == 1


def test_P5_N7_the_month_is_read_in_utc_and_only_one_place_creates_a_job():
    src = pathlib.Path(C.__file__).read_text(); assert 'date.today()' not in src and src.count('api.run_job(') == 1


def test_P5_N3_an_inspect_error_on_a_vanished_job_does_not_raise_out_of_run():
    class A(HubApi):
        def inspect_job(self, *, job_id): raise RuntimeError('404')
    w, v = T.make_page(); api = A('RUNNING'); _start(w, v, api, n=1); api.list_jobs = lambda **k: []
    for _ in range(2):
        with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) in (1, 3)
    assert _rec(w)['state'] == 'open'


# ---------- P6: hf_phase1_review6.md ----------
def test_P6_row1_a_crash_left_record_continues_without_a_nested_launch_phase_error():
    api = HubApi(); w, v, rec = _half_launched(api)
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) in (1, 3)
    assert len(api.launched) == 2 and _rec(w)['phase'] == 'running'


def test_P6_row2_a_crash_left_record_is_not_launched_without_checking_the_cache():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, rec['jobs'][0]['chunks'])
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False)
    assert len(api.launched) == 1 and api.last['labels']['k'] == '1', (len(api.launched), [j['chunks'] and len(j['chunks']) for j in _rec(w)['jobs']], [j['stage'] for j in _rec(w)['jobs']])


def test_P6_row4_chunks_that_were_never_launched_get_no_failure_noted():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=2); rec = _rec(w); rec['jobs'][1]['job_id'] = None; rec['jobs'][1]['launching'] = None; C.save_run(w, rec); api.launched.pop()
    with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, rec['tag'])
    assert not C.failures_file(w).exists()


def test_P6_row6_a_download_that_never_works_does_not_block_the_work_folder_for_good():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: (_ for _ in ()).throw(OSError('x')))), contextlib.redirect_stdout(io.StringIO()):
        for _ in range(C.FETCH_GIVE_UP + 1): C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
        assert C.abandon(api, w, _rec(w)['tag']) in (0, 1)
    assert _rec(w)['state'] == 'closed', 'abandon ends it without hand-editing the record'


def test_P6_row9_a_list_error_is_caught_and_the_state_is_saved():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.fail_list = True
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 1
    assert _rec(w)['state'] == 'open'


def test_P6_row10_the_continue_checks_the_month_with_its_own_estimate_taken_out():
    api = HubApi(); w, v, rec = _half_launched(api); seen = []
    with Patched((C, 'guard', lambda est, worst, n, tooling=False, spend_now=0.0: (seen.append(spend_now), (True, ['ok']))[1])), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False)
    assert seen == [-rec['estimate']]


if __name__ == '__main__':
    fails = []; tests = sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f))
    for n, f in tests:
        try: f()
        except AssertionError as e: fails.append(f'{n}: {e}')
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else f'cloud regressions: all good ({len(tests)} tests)'); sys.exit(1 if fails else 0)
