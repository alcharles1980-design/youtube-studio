"""PERMANENT regression tests for the cloud orchestrator: one test per bug from every review, each named with its review file and row. A bug that comes back fails here by name.
Reviews: hf_phase1_review.md (H1), review2 (H2), review3 (H3), review4 (H4), review5 (H5), review6 (H6), hf_cloud_v2_review1.md (hf_rev1_V1). Rows that are not about the cloud orchestrator (fonts, jq, rule ids, registry, status lines,
depth plates) have their own tests elsewhere and are not repeated here; H3 rows H1/H2 and H5 row n2 are covered by tests/test_cloud_states.py. Nothing is launched for real: a fake hub, a virtual clock.
Run: python3 tests/test_cloud_regressions.py"""
import contextlib, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile, types
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T
C, ROWS, FakeApi, Patched = T.C, T.ROWS, T.FakeApi, T.Patched


class Http404(Exception):      # what the hub raises for a job it no longer has: decided by the status code, never by the words
    response = types.SimpleNamespace(status_code=404)


def _start(w, v, api, n=2, **k): return C.run(v, w, n, None, 'cpu-upgrade', wait=False, api=api, **k)
def _rec(w): return C.load_run(w)
def _acts(): return [r for r in ROWS if 'ACTUAL' in r['what']]


class HubApi(FakeApi):
    """a hub that can lose a reply (the job exists, the call raises), hide jobs from the list, fail the list, refuse a cancel, or not confirm one"""
    def __init__(s, stage='RUNNING'): super().__init__(stage); s.hide = False; s.lose_reply = False; s.fail_list = False; s.cancel_fails = False; s.cancel_confirms = True; s.list_calls = 0; s.vanished = set()      # ids the hub has lost: list omits them, inspect and cancel answer 404
    def run_job(s, **k):
        j = super().run_job(**k)
        if s.lose_reply: raise ConnectionError('reply lost after the job was created')
        return j
    def list_jobs(s, labels=None, **k):
        s.list_calls += 1
        if s.fail_list: raise OSError('429 too many requests')
        return [] if s.hide else [j for j in super().list_jobs(labels=labels) if j.id not in s.vanished]
    def inspect_job(s, *, job_id):
        if job_id in s.vanished: raise Http404('404 Client Error: job not found')
        return super().inspect_job(job_id=job_id)
    def cancel_job(s, *, job_id):
        if job_id in s.vanished: raise Http404('404 Client Error: job not found')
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


# ---------- hf_rev1_V1: hf_cloud_v2_review1.md ----------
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


class CountingApi(HubApi):
    """every call that reaches the hub is logged with the virtual time"""
    LOG = []
    def __init__(s, stage='RUNNING'):
        super().__init__(stage)
        for n in ('create_repo', 'create_commit', 'run_job', 'list_jobs', 'inspect_job', 'cancel_job', 'list_jobs_hardware'):
            f = getattr(s, n); setattr(s, n, (lambda f, n: lambda *a, **k: (CountingApi.LOG.append(T.VT[0]), f(*a, **k))[1])(f, n))


def _burst(mutation=None):
    """8 jobs started and fetched through run() on a RAW api, every call (downloads too) logged at the hub. -> the most calls in any 60 s of the virtual clock, and the hub calls in all"""
    import huggingface_hub
    ROWS.clear(); CountingApi.LOG.clear(); w, v = T.make_page(8); api = CountingApi('COMPLETED'); pre = []
    made = {}
    def out(path):      # cloud/<tag>/out_<k>[/name] -> what job k uploaded
        k = int(path.split('/')[2].split('_')[1]); made.setdefault(k, made.get(k) or T.make_tar(_rec(w)['jobs'][k]['chunks'])); return pathlib.Path(made[k])
    def tree(repo, path_in_repo=None, repo_type=None):
        CountingApi.LOG.append(T.VT[0]); return [types.SimpleNamespace(path=f'{path_in_repo}/{f.name}') for f in out(path_in_repo).iterdir()]
    api.list_repo_tree = tree
    def dl(repo, path, repo_type=None, local_dir=None):
        CountingApi.LOG.append(T.VT[0]); f = pathlib.Path(local_dir) / path; f.parent.mkdir(parents=True, exist_ok=True); shutil.copy(out(path) / path.rsplit('/', 1)[1], f); return str(f)
    pairs = [(huggingface_hub, 'hf_hub_download', dl)]
    if mutation == 'no_wrap': pairs.append((C, 'throttled', lambda a: a))
    if mutation == 'cap89': pairs.append((C, 'HUB_CALLS_PER_MIN', 89))
    if mutation == 'download_unwrapped': pairs.append((C.Throttled, 'hf_hub_download', lambda self, *a, **k: C._hf_download(*a, **k)))
    with Patched(*pairs), contextlib.redirect_stdout(io.StringIO()):
        for _ in range(4):
            if C.run(v, w, 8, None, 'cpu-upgrade', api=api) != 3: break
    ts = CountingApi.LOG; return max(sum(1 for u in ts[i:] if u < t + 60) for i, t in enumerate(ts)), len(ts)


def test_V2_row3_the_hub_call_cap_holds_through_run_on_a_raw_api_downloads_included():
    assert C.HUB_CALLS_PER_MIN <= 30, 'the cap is a literal number here, not the constant it is checked against'
    top, total = _burst(); assert total > 40, ('the burst must be big enough to need the cap', total)
    assert top <= 30, ('hub calls in one minute', top)


def test_V2_row3_mutations_of_the_cap_must_fail_the_burst_check():
    for m in ('no_wrap', 'cap89', 'download_unwrapped'):
        top, total = _burst(m); assert top > 30, ('mutation %s was not caught: only %d calls in a minute' % (m, top))


def test_V1_row2_a_half_launched_record_with_every_chunk_cached_launches_nothing_and_closes():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, [c for j in rec['jobs'] for c in j['chunks']]); nrows = len(ROWS)
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, launch=False) == 1 and not api.launched, 'launch=False never launches'
    assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 0 and not api.launched, 'nothing is left to film'
    r = _rec(w); assert r['state'] == 'closed' and r['closed_reason'] == 'nothing-to-film'
    assert all(a['actual'] == 0 for a in _acts()) and len(_acts()) == 2, 'the ESTIMATE rows are cancelled by $0 ACTUAL rows'


def test_V1_row2_only_the_jobs_that_still_need_filming_are_launched_and_the_budget_is_checked_again():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, rec['jobs'][1]['chunks'])
    seen = []
    with Patched((C, 'guard', lambda est, worst, n, tooling=False, spend_now=0.0, video=None: (seen.append((est, worst, n, spend_now)), (False, ['REFUSED: test']))[1])):
        assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 2 and not api.launched, 'a refusing budget stops the continue before any launch'
    assert seen and seen[0][2] == 1 and abs(seen[0][3] + rec['estimate'] / 2) < 1e-9, seen      # one job left; its own ESTIMATE is taken out of the month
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
    a = _acts(); r = _rec(w)
    assert r['state'] == 'closed' and len(a) == 2 and a[0]['actual'] == C._worst_of(r, r['jobs'][0]) and a[-1]['actual'] < a[0]['actual'], 'closed once the hub confirms; the provisional worst case is replaced by the real cost (the last ACTUAL of a job is the one spend counts)'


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
    src = pathlib.Path(C.__file__).read_text(); assert 'while rc in (3, 4)' in src and '_sleep(20)' in src and 'cloud_render.render_step(' in (T.ROOT / 'pipeline/render/engine/render_video.py').read_text()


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


# ---------- H1: hf_phase1_review.md ----------
def test_H1_row1_a_second_call_never_launches_a_second_run_while_one_is_open():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=2); n = len(api.launched)
    for _ in range(3): C.run(v, w, 2, None, 'cpu-upgrade', wait=False, api=api)
    assert len(api.launched) == n and C.start(api, v, w, 2, 'cpu-upgrade') == 2


def test_H1_row2_the_worst_case_counts_every_attempt():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); r = _rec(w)
    assert r['worst'] == round(sum(t / 60 * r['price'] for t in r['timeouts']) * C.ATTEMPTS, 4) and api.last['attempts'] == C.ATTEMPTS == 2


def test_H1_row3_the_tooling_flag_is_kept_in_the_record_and_on_every_row():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1, tooling=True); r = _rec(w); assert r['tooling'] is True
    with T._hf(T.make_tar(r['jobs'][0]['chunks'])), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api, tooling=False)
    assert ROWS and all(x['tooling'] for x in ROWS), ROWS


def test_H1_row4_a_failed_download_leaves_one_actual_row_and_no_traceback():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: (_ for _ in ()).throw(OSError('x')))), contextlib.redirect_stdout(io.StringIO()):
        assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 3 and C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 3
    assert len(_acts()) == 1


def test_H1_row17_the_month_budget_is_checked_before_launch_and_refuses_when_it_cannot_run():
    import spend as sp
    with Patched((sp, 'spend', lambda **k: 39.99)): ok, lines = C.guard(0.01, 0.5, 1)
    assert not ok and 'month budget' in ' '.join(lines)
    with Patched((sp, 'spend', lambda **k: (_ for _ in ()).throw(OSError('x')))): ok, lines = C.guard(0.01, 0.02, 1)
    assert not ok and 'could not run' in ' '.join(lines)      # H2 n9 / H3 n9: an error is a refusal, never a skip


# ---------- H2: hf_phase1_review2.md ----------
def test_H2_n3_a_completed_job_with_wrong_frames_closes_the_run_and_is_filmed_again_later():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); r = _rec(w); k = r['jobs'][0]['chunks'][1]['key']
    with T._hf(T.make_tar(r['jobs'][0]['chunks'], bad_keys={k})), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1
    assert _rec(w)['state'] == 'closed'; api.stage = 'RUNNING'
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=1) == 3
    assert [c['key'] for c in _rec(w)['jobs'][0]['chunks']] == [k]


def test_H2_n4_uploads_are_checked_again_after_a_crash_before_any_launch():
    api = HubApi(); w, v, rec = _half_launched(api, n=2)
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False) == 3
    ups = [u[0].rsplit('/', 1)[1] for u in api.uploads]; assert 'work_0.tar' in ups and 'work_1.tar' in ups and 'jobspec.json' in ups and len(api.launched) == 2


def test_H2_n6_a_job_that_ran_another_playwright_is_not_cached():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1)
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], env='1.63.0')), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1
    assert not list((w / 'chunks').glob('*.mp4'))


def test_H2_n9_an_unknown_running_time_is_charged_at_every_attempt():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('ERROR'); api.inspect_job = lambda *, job_id: (_ for _ in ()).throw(RuntimeError('500'))
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    r = _rec(w); a = _acts(); assert a and a[0]['actual'] == round(r['timeouts'][0] / 60 * C.ATTEMPTS * r['price'], 4), a


def test_H2_N11_an_unknown_or_missing_job_is_inspected_and_never_assumed_deleted():
    class A(HubApi):
        def inspect_job(self, *, job_id): raise Http404('404 not found')
    w, v = T.make_page(); api = A('RUNNING'); _start(w, v, api, n=1); api.list_jobs = lambda **k: []; C.wait_for(api, w, seconds=0)
    assert _rec(w)['jobs'][0]['stage'] == 'NOT_FOUND' and _rec(w)['state'] == 'open'


# ---------- H3 / H4 / H5 ----------
def test_H4_R1_and_H5_n1_a_failed_or_wrong_job_is_never_relaunched_by_the_loop_while_a_sibling_runs():
    w, v = T.make_page(); api = HubApi('RUNNING'); _start(w, v, api, n=2); n = len(api.launched)
    api.list_jobs = lambda labels=None, **k: [T.Job('job%016d' % i, 'ERROR' if i == 0 else 'RUNNING') for i in range(2)]
    for _ in range(4):
        with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, launch=False)
    assert len(api.launched) == n and _rec(w)['state'] == 'open'


def test_H4_R2_a_job_that_ends_in_error_is_counted_as_a_failure_of_its_chunks():
    w, v = T.make_page(); api = HubApi('ERROR')
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert all(r == ['job-ERROR'] for r in json.loads(C.failures_file(w).read_text()).values()) and len(json.loads(C.failures_file(w).read_text())) == 4


def test_H4_R3_a_record_with_every_chunk_cached_is_closed_and_pays_nothing_more():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, [c for j in rec['jobs'] for c in j['chunks']])
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) == 0
    assert _rec(w)['state'] == 'closed' and not api.launched


def test_H4_R5_and_H5_n4_n6_one_lock_atomic_fsynced_writes_and_the_cli_takes_the_lock():
    import fcntl
    w, v = T.make_page(2); api = HubApi(); calls = []; real = os.fsync
    with Patched((os, 'fsync', lambda fd: (calls.append(fd), real(fd))[1])): _start(w, v, api, n=1)
    assert len(calls) >= 3 and not list(w.glob('.cloud_run.json.*.tmp'))
    src = pathlib.Path(C.__file__).read_text(); cli = src[src.index("elif a[0] in ('status', 'wait', 'fetch', 'abandon')"):]
    assert 'with locked(work)' in cli and cli.index('with locked(work)') < cli.index('abandon(api')


def test_H4_R6_the_refusal_message_names_the_file_to_delete_after_the_cause_is_fixed():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); r = _rec(w); k = [c['key'] for c in r['jobs'][0]['chunks']]
    for _ in range(2):
        with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], bad_keys=set(k))), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
        api.stage = 'RUNNING'
        with contextlib.redirect_stdout(io.StringIO()): _start(w, v, api, n=1)
        api.stage = 'COMPLETED'
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): C.start(api, v, w, 1, 'cpu-upgrade')
    assert 'cloud_failures.json' in buf.getvalue()


def test_H5_n5_a_launch_the_list_does_not_show_yet_is_not_launched_twice():
    w, v = T.make_page(); api = HubApi(); api.lose_reply = True; api.hide = True
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in range(3): C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False)
    assert len(api.launched) == 1


def test_H5_n7_the_month_is_read_in_utc_and_only_one_place_creates_a_job():
    src = pathlib.Path(C.__file__).read_text(); assert ('date.' + 'today()') not in src and src.count('api.run_job(') == 1


def test_H5_n3_an_inspect_error_on_a_vanished_job_does_not_raise_out_of_run():
    class A(HubApi):
        def inspect_job(self, *, job_id): raise Http404('404')
    w, v = T.make_page(); api = A('RUNNING'); _start(w, v, api, n=1); api.list_jobs = lambda **k: []
    for _ in range(2):
        with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) in (1, 3)
    assert _rec(w)['state'] == 'open'


# ---------- H6: hf_phase1_review6.md ----------
def test_H6_row1_a_crash_left_record_continues_without_a_nested_launch_phase_error():
    api = HubApi(); w, v, rec = _half_launched(api)
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 2, None, 'cpu-upgrade', api=api) in (1, 3)
    assert len(api.launched) == 2 and _rec(w)['phase'] == 'running'


def test_H6_row2_a_crash_left_record_is_not_launched_without_checking_the_cache():
    api = HubApi(); w, v, rec = _half_launched(api); _cache_all(w, rec['jobs'][0]['chunks'])
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False)
    assert len(api.launched) == 1 and api.last['labels']['k'] == '1', (len(api.launched), [j['chunks'] and len(j['chunks']) for j in _rec(w)['jobs']], [j['stage'] for j in _rec(w)['jobs']])


def test_H6_row4_chunks_that_were_never_launched_get_no_failure_noted():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=2); rec = _rec(w); rec['jobs'][1]['job_id'] = None; rec['jobs'][1]['launching'] = None; C.save_run(w, rec); api.launched.pop()
    with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, rec['tag'])
    assert not C.failures_file(w).exists()


def test_H6_row6_a_download_that_never_works_does_not_block_the_work_folder_for_good():
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); import huggingface_hub
    with Patched((huggingface_hub, 'hf_hub_download', lambda *a, **k: (_ for _ in ()).throw(OSError('x')))), contextlib.redirect_stdout(io.StringIO()):
        for _ in range(C.FETCH_GIVE_UP + 1): C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
        assert C.abandon(api, w, _rec(w)['tag']) in (0, 1)
    assert _rec(w)['state'] == 'closed', 'abandon ends it without hand-editing the record'


def test_H6_row9_a_list_error_is_caught_and_the_state_is_saved():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.fail_list = True
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 1
    assert _rec(w)['state'] == 'open'


def test_H6_row10_and_V2_row4_the_continue_takes_out_only_the_estimate_of_the_jobs_it_launches():
    api = HubApi(); w, v, rec = _half_launched(api, n=3); share = rec['estimate'] / 3; seen = []
    rec = _rec(w); rec['jobs'][0]['job_id'] = 'job-already'; rec['jobs'][0]['stage'] = 'RUNNING'; C.save_run(w, rec)      # job 0 exists: its ESTIMATE stays in the month
    _cache_all(w, rec['jobs'][1]['chunks'])      # job 1 is not needed: its ESTIMATE was replaced by a $0 ACTUAL, so it must not be taken off again
    with Patched((C, 'guard', lambda est, worst, n, tooling=False, spend_now=0.0, video=None: (seen.append((n, spend_now)), (True, ['ok']))[1])), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 3, None, 'cpu-upgrade', api=api, wait=False)
    assert len(seen) == 1 and seen[0][0] == 1 and abs(seen[0][1] + share) < 1e-9, (seen, share)


def test_V2_row1_and_2_abandon_closes_a_job_the_hub_has_lost_and_charges_its_worst_case():
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.vanished.add('job0000000000000000')
    with contextlib.redirect_stdout(io.StringIO()):
        C.wait_for(api, w, seconds=0); assert _rec(w)['jobs'][0]['stage'] == 'NOT_FOUND'
        C.abandon(api, w, _rec(w)['tag'])
    r = _rec(w); a = _acts()
    assert r['state'] == 'closed' and r['closed_reason'] == 'abandoned', r['state']
    assert len(a) == 1 and a[0]['actual'] == C._worst_of(r, r['jobs'][0]) > 0, a
    assert not C.failures_file(w).exists()


def test_V2_row2_abandon_of_a_job_the_hub_shows_finished_does_not_cancel_or_charge_the_worst_case():
    ROWS.clear(); w, v = T.make_page(); api = HubApi('RUNNING'); _start(w, v, api, n=1); api.stage = 'COMPLETED'; api.cancel_fails = True      # the record still says RUNNING
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'])), contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, _rec(w)['tag'])
    r = _rec(w); assert r['state'] == 'closed' and len(_acts()) == 1 and _acts()[0]['actual'] < C._worst_of(r, r['jobs'][0]) and not api.cancelled
    assert all(s == 'ok' for s in r['jobs'][0]['chunk_status'].values())


def test_V2_row6_render_video_keeps_launch_true_until_a_call_has_had_the_lock_and_the_cli_answers_4():
    src = pathlib.Path(C.__file__).read_text(); assert 'launch=not held' in src and 'held = rc != 4' in src; assert 'sys.exit(4)' in src and 'sys.exit(2)      #' not in src.split("elif a[0] in ('status'")[1].split('with locked')[1][:80]


def test_V2_row8_a_failed_upload_leaves_no_temp_folder_and_a_download_leaves_no_tar():
    w, v = T.make_page(); api = HubApi(); base = pathlib.Path(tempfile.gettempdir()); before = sorted(p.name for p in base.iterdir())
    real = api.upload_file
    def up(**k):
        if k['path_in_repo'].endswith('.tar'): raise OSError('upload failed')
        return real(**k)
    api.upload_file = up
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=1) == 1
    assert sorted(p.name for p in base.iterdir()) == before, 'no empty folder and no bundle tar left in the temp folder'
    api.upload_file = real; api.stage = 'COMPLETED'; api.launched.clear()
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False)
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'])), contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert not list((w / '_cloud').rglob('*.mp4')), 'no downloaded copy of a chunk is left behind'


class LateApi(HubApi):
    """a hub that cancels asynchronously: inspect shows the job stopped only after `late` more inspects"""
    def __init__(s, late=2): super().__init__('RUNNING'); s.late = late; s.pending = {}
    def cancel_job(s, *, job_id): s.cancelled.append(job_id); s.pending[job_id] = s.late
    def inspect_job(s, *, job_id):
        if job_id in s.pending:
            if s.pending[job_id] <= 0: s.canceled_ids.add(job_id); s.pending.pop(job_id)
            else: s.pending[job_id] -= 1
        return super().inspect_job(job_id=job_id)


class ConnectError(Exception): pass
ConnectError.__module__ = 'httpx2'      # the transport errors of huggingface_hub 2.7 are not OSError


def test_V3_row1_a_network_error_is_backed_off_retried_and_stops_cleanly():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); calls = [0]; real = api.list_jobs; T.SLEPT.clear()
    def flaky(**k): calls[0] += 1; raise ConnectError('connection refused')
    api.list_jobs = flaky; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
    assert rc == 1 and 'STOPPED' in buf.getvalue() and calls[0] == C.HUB_TRIES and T.SLEPT[:2] == [10, 20], (rc, calls, T.SLEPT)
    n = [0]
    def once(**k):
        n[0] += 1
        if n[0] == 1: raise ConnectError('timeout')
        return real(**k)
    api.list_jobs = once
    with contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False) == 3, 'one blip is retried inside the same call'
    assert _rec(w)['state'] == 'open'


def test_V3_row2_a_slow_cancel_is_not_a_failure_and_a_provisional_worst_case_is_replaced_by_the_real_cost():
    ROWS.clear(); w, v = T.make_page(); api = LateApi(late=2); _start(w, v, api, n=1)
    with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, _rec(w)['tag'])
    r = _rec(w); a = _acts(); assert r['state'] == 'closed' and len(a) == 1 and a[0]['actual'] < C._worst_of(r, r['jobs'][0]), 'confirmed on the third look: no worst case'
    ROWS.clear(); w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); api.cancel_confirms = False; tag = _rec(w)['tag']
    with contextlib.redirect_stdout(io.StringIO()): assert C.abandon(api, w, tag) == 1
    r = _rec(w); assert r['state'] == 'open' and r['jobs'][0]['provisional'] and _acts()[-1]['actual'] == C._worst_of(r, r['jobs'][0])
    api.canceled_ids.add(r['jobs'][0]['job_id'])      # the cancel lands; the next sight of the job (a poll in run / status) finds it terminal
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 1, None, 'cpu-upgrade', api=api, launch=False)
    r = _rec(w); a = _acts()
    assert r['state'] == 'closed' and len(a) == 2 and a[-1]['actual'] < a[0]['actual'] and not r['jobs'][0]['provisional'], a
    assert not C.failures_file(w).exists(), 'our own cancel landing late is not a chunk failure'


def test_V3_row3_an_error_that_abandon_sees_first_counts_as_a_chunk_failure_and_the_second_one_blocks_the_chunks():
    w, v = T.make_page(); api = HubApi()
    for _ in range(2):
        api.stage = 'RUNNING'
        with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=1) == 3
        api.stage = 'ERROR'
        with contextlib.redirect_stdout(io.StringIO()): C.abandon(api, w, _rec(w)['tag'])
    f = json.loads(C.failures_file(w).read_text()); assert f and all(r == ['job-ERROR', 'job-ERROR'] for r in f.values()), f
    api.stage = 'RUNNING'; n = len(api.launched)
    with contextlib.redirect_stdout(io.StringIO()): assert C.start(api, v, w, 1, 'cpu-upgrade') == 1 and len(api.launched) == n


def _dl_burst(mutation=None):
    """8 jobs completed; fetch is called 6 times and every download fails: 48 download attempts. -> the most DOWNLOADS in any 60 s of the virtual clock"""
    import huggingface_hub
    ROWS.clear(); w, v = T.make_page(8); api = HubApi(); dls = []
    with contextlib.redirect_stdout(io.StringIO()): _start(w, v, api, n=8)
    T._vsleep(120); api.stage = 'COMPLETED'
    pins = json.loads((T.ROOT / 'pipeline/render/engine/render_env.json').read_text())
    keys = [f"{c['key']}.mp4" for j in _rec(w)['jobs'] for c in j['chunks']]
    api.list_repo_tree = lambda repo, path_in_repo=None, repo_type=None: [types.SimpleNamespace(path=f'{path_in_repo}/{n}') for n in ['env.json', *keys]]
    def dl(repo, path, repo_type=None, local_dir=None):      # the env record arrives, every chunk download fails
        dls.append(T.VT[0])
        if not path.endswith('env.json'): raise OSError('x')
        f = pathlib.Path(local_dir) / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(playwright=pins['playwright'], ffmpeg=pins['ffmpeg_version'], x264=pins['x264']))); return str(f)
    pairs = [(huggingface_hub, 'hf_hub_download', dl)]
    if mutation == 'download_unwrapped': pairs.append((C.Throttled, 'hf_hub_download', lambda self, *a, **k: C._hf_download(*a, **k)))
    with Patched(*pairs), contextlib.redirect_stdout(io.StringIO()):
        C.wait_for(api, w, seconds=0)
        for _ in range(6): C.fetch(api, w)
    assert len(dls) >= 48, len(dls)
    return max(sum(1 for u in dls[i:] if u < t + 60) for i, t in enumerate(dls))


def test_V3_row4_downloads_alone_are_held_to_the_cap_and_the_unwrapped_mutation_fails_by_a_wide_margin():
    assert _dl_burst() <= 30
    top = _dl_burst('download_unwrapped'); assert top >= 45, ('the unwrapped download is not caught by a clear margin', top)


def test_V4_smoke_the_hub_rejects_the_label_key_label_so_the_job_carries_chunks_instead():
    w, v = T.make_page(); api = HubApi(); _start(w, v, api, n=1); lab = api.last['labels']
    assert set(lab) == {'ys_run', 'video', 'stage', 'k', 'chunks'}, lab      # real hub, 21 Dec 2026: "Invalid key in record at labels.label"; these five keys are accepted
    assert set(api.last['env']) == {'REPO', 'TAG', 'JOBK', 'HF_HUB_DISABLE_PROGRESS_BARS'}      # no key or token in plain env: the token is a secret


class BadRequestError(Exception):
    """what huggingface_hub raises for an HTTP 400"""
    def __init__(s, m): super().__init__(m); s.response = type('R', (), {'status_code': 400})()


def test_V4_row7_a_400_refusal_at_run_job_makes_no_job_writes_a_zero_row_and_closes():
    ROWS.clear(); w, v = T.make_page(); api = HubApi()
    def refuse(**k): raise BadRequestError('Invalid key in record at labels.label')
    api.run_job = refuse; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = _start(w, v, api, n=1)
    r = _rec(w); j = r['jobs'][0]
    assert rc == 1 and 'refused' in buf.getvalue() and not api.launched and r['state'] == 'closed' and r['closed_reason'] == 'refused', (rc, r['state'])
    assert j['stage'] == 'NEVER_LAUNCHED' and not j['launching'] and not j['job_id'] and j['terminal'] and j['fetched']
    a = _acts(); assert len(a) == 1 and a[0]['actual'] == 0 and 'NEVER_LAUNCHED' in a[0]['what'], a
    assert not C.failures_file(w).exists(), 'a refusal is not a chunk failure'
    api = HubApi()
    with contextlib.redirect_stdout(io.StringIO()): assert _start(w, v, api, n=1) == 3, 'the next start is not blocked by a LaunchPending'


def test_V4_row7_a_lost_reply_is_still_not_a_refusal():
    w, v = T.make_page(); api = HubApi(); api.lose_reply = True; api.hide = True
    with contextlib.redirect_stdout(io.StringIO()): _start(w, v, api, n=1)
    r = _rec(w); assert r['state'] == 'open' and r['jobs'][0]['launching'] and r['jobs'][0]['stage'] != 'NEVER_LAUNCHED'


def test_V4_row9_the_chunks_label_follows_the_chunks_when_a_job_shrinks():
    api = HubApi(); w, v, rec = _half_launched(api); old = rec['jobs'][0]['label']; _cache_all(w, rec['jobs'][0]['chunks'][:1])
    with contextlib.redirect_stdout(io.StringIO()): C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False)
    j = _rec(w)['jobs'][0]; import hashlib
    assert j['label'] != old and j['label'] == hashlib.sha1((_rec(w)['video'] + ''.join(c['key'] for c in j['chunks'])).encode()).hexdigest()[:12]
    assert api.launched[0]['labels']['chunks'] == j['label']


def test_V4_row10_compare_leaves_no_stats_file_and_parity_leaves_no_chunk_in_the_cache():
    import glob
    ffm = subprocess.run(['which', 'ffmpeg'], capture_output=True).returncode == 0
    if not ffm: return
    d = pathlib.Path(tempfile.mkdtemp()); a = d / 'a.mp4'; T.mp4(a, 10); before = set(glob.glob(tempfile.gettempdir() + '/*.log'))
    psnr, ssim = C.compare(a, a); assert ssim > 0.99 and set(glob.glob(tempfile.gettempdir() + '/*.log')) == before, 'the ffmpeg stats files are removed'
    src = pathlib.Path(C.__file__).read_text(); assert 'mktemp(' not in src.replace('mkdtemp(', '').replace('mkstemp(', '') and 'cl.unlink(missing_ok=True); loc.unlink(missing_ok=True)' in src


def test_V5_the_encoder_is_pinned_threads_partitions_lookahead_stitchable_and_movflags_are_named_in_the_command():
    t = (T.ROOT / 'pipeline/render/engine/shoot.py').read_text()
    assert re.search(r'^X264_THREADS = \d+', t, re.M) and "X264_PARTITIONS = 'p8x8,b8x8,i8x8,i4x4'" in t
    pin = t[t.index('X264_PIN = '):].split('\n')[0]
    for part in ("'-partitions', X264_PARTITIONS", "'-threads', str(X264_THREADS)", "f'threads={X264_THREADS}:lookahead-threads=1:stitchable=1:mbtree=0'", "'-movflags', '-faststart'"): assert part in pin, part
    assert "+ ([] if draft else X264_PIN) +" in t, 'an ultrafast draft keeps its speed: the pin is not applied to it (review 5 row 5)'


def test_V5_row6_a_job_that_ran_another_ffmpeg_or_x264_is_not_cached_and_is_noted_as_env():
    pins = json.loads((T.ROOT / 'pipeline/render/engine/render_env.json').read_text()); assert pins['ffmpeg_version'] and pins['x264']
    for kw in (dict(ffmpeg='ffmpeg version 7.0 Copyright'), dict(x264='core 165 r3200')):
        w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); buf = io.StringIO()
        with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], **kw)), contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
        assert rc == 1 and not list((w / 'chunks').glob('*.mp4')) and 'render_env.json pins' in buf.getvalue(), (kw, buf.getvalue()[-200:])
        assert all(r == ['env'] for r in json.loads(C.failures_file(w).read_text()).values())
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1)
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'])), contextlib.redirect_stdout(io.StringIO()): assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 0, 'the pinned versions are accepted'
    assert 'x264=' in C.JOB_PY and "'x264 - core" in C.JOB_PY.replace('rb\'', '\'')


def test_V5_parity_needs_identical_frames_the_old_bar_is_only_a_warning():
    assert C.parity_verdict(True, float('inf'), 1.0)[0] == 0
    rc, text = C.parity_verdict(False, 45.0, 0.99); assert rc == 1 and 'NOT bit-identical' in text and 'WARNING only' in text and 'is above the fallback bar' in text
    rc, text = C.parity_verdict(False, 30.0, 0.9); assert rc == 1 and 'is not above' in text


def test_V5_frame_hashes_tell_identical_films_from_different_ones():
    d = pathlib.Path(tempfile.mkdtemp()); a, b, c = d / 'a.mp4', d / 'b.mp4', d / 'c.mp4'; T.mp4(a, 10); T.mp4(b, 10); T.mp4(c, 12)
    assert C.frame_hashes(a) == C.frame_hashes(b) and len(C.frame_hashes(a)) == 10 and C.frame_hashes(a) != C.frame_hashes(c)


def test_V6_row1_the_ffmpeg_version_is_compared_exactly_not_by_prefix():
    import fingerprint as F
    assert F.ffmpeg_token('ffmpeg version 6.1.1-3ubuntu5.1 Copyright (c) 2000-2023') == '6.1.1-3ubuntu5.1' != F.ffmpeg_token('ffmpeg version 6.1.1-3ubuntu5')
    w, v = T.make_page(); api = HubApi('COMPLETED'); _start(w, v, api, n=1); buf = io.StringIO()
    with T._hf(T.make_tar(_rec(w)['jobs'][0]['chunks'], ffmpeg='ffmpeg version 6.1.1-3ubuntu5.1 Copyright (c) 2000-2023 the FFmpeg developers')), contextlib.redirect_stdout(buf): rc = C.run(v, w, 1, None, 'cpu-upgrade', api=api)
    assert rc == 1 and not list((w / 'chunks').glob('*.mp4')) and 'render_env.json pins' in buf.getvalue(), buf.getvalue()[-200:]


def test_V6_row2_the_local_ffmpeg_and_x264_are_checked_against_the_pin_and_key_the_chunks():
    import fingerprint as F, contextlib as cl
    w, v = T.make_page()
    ok, _ = F.encoder_state(); assert ok and F.encoder_key() == 'pinned', 'the stubbed pins (test_cloud_render) count as the pinned encoder'
    pinned_key = F.inputs_digest(w); old_ff, old_x, old_w = list(F._FF), list(F._X264), list(F._WARNED)
    try:
        F._X264[:] = ['core 165 r3200']; F._WARNED.clear(); err = io.StringIO()
        with cl.redirect_stderr(err): ok, msg = F.encoder_state(); k1 = F.inputs_digest(w)
        assert not ok and 'x264 core 165 r3200, render_env.json pins core 164 r3108' in msg and 'WARNING' in err.getvalue(), (msg, err.getvalue())
        F._X264[:] = ['core 166 r3300']; k2 = F.inputs_digest(w)
        assert len({pinned_key, k1, k2}) == 3, 'every local build keys differently from the pinned (cloud) key and from each other'
        F._X264[:] = old_x; F._FF[:] = ['ffmpeg version 6.1.1-3ubuntu5.1 Copyright (c) 2000-2023']
        with cl.redirect_stderr(io.StringIO()): assert not F.encoder_state()[0] and F.inputs_digest(w) not in (pinned_key, k1, k2)
        api = HubApi()      # and the cloud path refuses to start while local is not the pinned encoder: its chunks would be cached under a key that does not describe them
        with cl.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()) as out: rc = _start(w, v, api, n=1)
        assert rc == 2 and not api.launched and _rec(w) is None
    finally: F._FF[:] = old_ff; F._X264[:] = old_x; F._WARNED[:] = old_w
    assert F.inputs_digest(w) == pinned_key and F.encoder_key() == 'pinned'


def test_V6_row2_stand_in_an_ffmpeg_of_another_build_on_PATH_is_read_and_the_cloud_path_refuses_to_start():
    """no stub here: the caches are emptied and the version is read from a real `ffmpeg` found on PATH, a stand-in that reports another build and hands everything else to the real one"""
    import fingerprint as F, contextlib as cl, shutil, shlex
    real = shutil.which('ffmpeg'); assert real, 'ffmpeg is needed to film the test clips'
    d = pathlib.Path(tempfile.mkdtemp()); shim = d / 'ffmpeg'
    shim.write_text('#!/bin/sh\nif [ "$1" = "-version" ]; then echo "ffmpeg version 6.1.1-3ubuntu5.1 stand-in"; exit 0; fi\nexec %s "$@"\n' % shlex.quote(real)); shim.chmod(0o755)
    w, v = T.make_page(); api = HubApi(); old_ff, old_x, old_w, old_path = list(F._FF), list(F._X264), list(F._WARNED), os.environ['PATH']
    try:
        os.environ['PATH'] = str(d) + os.pathsep + old_path; F._FF.clear(); F._X264.clear(); F._WARNED.clear()
        with cl.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()) as out: rc = _start(w, v, api, n=1)
        assert F._FF == ['ffmpeg version 6.1.1-3ubuntu5.1 stand-in'], F._FF
        assert rc == 2 and 'REFUSED' in out.getvalue() and '6.1.1-3ubuntu5.1' in out.getvalue() and not api.launched and not api.uploads and _rec(w) is None, (rc, out.getvalue()[-300:])
    finally: os.environ['PATH'] = old_path; F._FF[:] = old_ff; F._X264[:] = old_x; F._WARNED[:] = old_w


if __name__ == '__main__':
    fails = []; tests = sorted((n, f) for n, f in globals().items() if n.startswith('test_') and callable(f))
    for n, f in tests:
        try: f()
        except AssertionError as e: fails.append(f'{n}: {e}')
        except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else f'cloud regressions: all good ({len(tests)} tests)'); sys.exit(1 if fails else 0)
