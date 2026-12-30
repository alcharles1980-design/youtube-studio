"""The cloud film on more machines (Albert, 29 Dec 2026: rollouts that speed up production): eight jobs by default, fewer when the guard refuses the bigger worst case, the hub's
commit limit shared out, finished jobs fetched while the others still film, and one job's chunks downloaded side by side. pipeline/render/cloud_render.py. Fake hub only.
Run: python3 tests/test_film_fanout.py"""
import contextlib, io, json, pathlib, sys, tempfile, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as base
from test_cloud_render import C, FakeApi, Job, Patched, ROWS, make_page, make_tar, _hf, shutil


def quiet(fn):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): out = fn()
    return out, buf.getvalue()


def rec_of(w): return C.load_run(w)


def test_a_render_uses_eight_jobs_and_books_them_truthfully():
    import os
    was = os.environ.pop('YS_CLOUD_JOBS', None)
    try: assert C._jobs_wanted() == 8 == C.JOBS_DEFAULT <= C.whole_setting('cloud_jobs_max', 8)
    finally:
        if was is not None: os.environ['YS_CLOUD_JOBS'] = was
    ROWS.clear(); w, v = make_page(10); api = FakeApi('RUNNING')
    rc, said = quiet(lambda: C.run(v, w, C.JOBS_DEFAULT, None, 'cpu-upgrade', api=api, wait=False))
    r = rec_of(w); assert rc == 3 and len(api.launched) == 8 == len(r['jobs']) == len(ROWS), (rc, len(api.launched), said)
    assert r['worst'] == round(sum(r['timeouts']) / 60 * r['price'] * C.ATTEMPTS, 4) and abs(sum(x['est'] for x in ROWS) - r['estimate']) < 0.001, (r['worst'], r['estimate'], ROWS)
    assert all(k['env']['YS_COMMIT_GAP'] == '90' for k in api.launched), 'twice the jobs commit half as often: the hub limits commits an hour'


def test_a_worst_case_past_a_limit_means_fewer_jobs_not_a_refusal():
    ROWS.clear(); w, v = make_page(10); api = FakeApi('RUNNING'); asked = []
    def guard(est, worst, jobs, *a, **k):
        asked.append((jobs, worst)); return jobs <= 4, [f'{"ok" if jobs <= 4 else "REFUSED"}: {jobs} job(s), worst ${worst}']
    with Patched((C, 'guard', guard)): rc, said = quiet(lambda: C.run(v, w, 8, None, 'cpu-upgrade', api=api, wait=False))
    assert rc == 3 and len(api.launched) == 4 == len(ROWS) and [j for j, _ in asked] == [8, 4] and asked[1][1] < asked[0][1] and rec_of(w)['worst'] == asked[1][1], (rc, asked, said)
    ROWS.clear(); w, v = make_page(10); api = FakeApi('RUNNING'); asked.clear()
    with Patched((C, 'guard', lambda est, worst, jobs, *a, **k: (asked.append(jobs) or (False, ['REFUSED: the month is full'])))): rc, said = quiet(lambda: C.run(v, w, 8, None, 'cpu-upgrade', api=api, wait=False))
    assert rc == 2 and not api.launched and not ROWS and asked == [8, 4, 2, 1] and rec_of(w) is None, (rc, asked, said)


def test_a_finished_job_is_fetched_while_the_others_still_film():
    w, v = make_page(4); api = FakeApi('RUNNING'); quiet(lambda: C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False))
    first = rec_of(w)['jobs'][0]; out = make_tar(first['chunks']); seen = []
    def listed(labels=None, **k):
        jobs = FakeApi.list_jobs(api, labels)
        for j in jobs:
            if j.labels['k'] == '0': j.status.stage = 'COMPLETED'
        return jobs
    api.list_jobs = listed; C._CALLS.clear(); slept = len(base.SLEPT)
    with _hf(out): rc, said = quiet(lambda: C.run(v, w, 2, None, 'cpu-upgrade', api=api))
    r = rec_of(w)
    assert rc == 3 and r['jobs'][0]['fetched'] and r['jobs'][0]['chunk_status'] and not r['jobs'][1]['fetched'] and len(base.SLEPT) == slept, (rc, r['jobs'][0], base.SLEPT[slept:], said)
    C._CALLS.clear()
    with _hf(out): rc, said = quiet(lambda: C.run(v, w, 2, None, 'cpu-upgrade', api=api))      # nothing new ended: the call waits as before, never a hot loop
    assert rc == 3 and len(base.SLEPT) > slept, (rc, said)


def test_a_job_that_had_ended_before_the_wait_does_not_cut_it_short():
    """a finished job whose download failed stays unfetched: without the guard every wait would come straight back and ask the hub in a hot loop"""
    w, v = make_page(4); api = FakeApi('RUNNING'); quiet(lambda: C.run(v, w, 2, None, 'cpu-upgrade', api=api, wait=False))
    r = rec_of(w); r['jobs'][0].update(terminal=True, stage='COMPLETED'); C.save_run(w, r); C._CALLS.clear(); slept = len(base.SLEPT)
    quiet(lambda: C.wait_for(api, w, seconds=30, early=True))
    assert len(base.SLEPT) > slept, 'it came back without waiting'


def test_the_estimate_rows_add_up_to_the_estimate():
    for n, est in ((8, 0.0212), (8, 0.0004), (3, 0.01), (7, 0.0173)):
        ROWS.clear(); rec = dict(tag='t', video='v', flavor='cpu-upgrade', branch='b', estimate=est, price=0.0005, timeouts=[1800] * n, jobs=[dict(k=k, chunks=[]) for k in range(n)])
        C._write_estimates(tempfile.mkdtemp(), rec)
        assert len(ROWS) == n and abs(sum(x['est'] for x in ROWS) - est) < 1e-9 and min(x['est'] for x in ROWS) >= 0, (n, est, [x['est'] for x in ROWS])


def test_the_chunks_of_a_job_are_downloaded_side_by_side():
    import huggingface_hub
    w, v = make_page(6); api = FakeApi('COMPLETED'); quiet(lambda: C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False))
    chunks_ = rec_of(w)['jobs'][0]['chunks']; assert len(chunks_) >= 4; out = make_tar(chunks_); now = [0, 0]; lock = threading.Lock()
    with _hf(out) as dl:
        def slow(*a, **k):
            with lock: now[0] += 1; now[1] = max(now[1], now[0])
            time.sleep(0.3); got = dl(*a, **k)
            with lock: now[0] -= 1
            return got
        with Patched((huggingface_hub, 'hf_hub_download', slow)): rc, said = quiet(lambda: C.run(v, w, 1, None, 'cpu-upgrade', api=api))
    assert rc == 0 and now[1] >= 3, (rc, now, said)


def test_a_download_that_fails_leaves_the_job_for_the_next_fetch():
    import huggingface_hub
    w, v = make_page(6); api = FakeApi('COMPLETED'); quiet(lambda: C.run(v, w, 1, None, 'cpu-upgrade', api=api, wait=False))
    C.wait_for(api, w, seconds=0); chunks_ = rec_of(w)['jobs'][0]['chunks']; out = make_tar(chunks_); bad = chunks_[2]['key'] + '.mp4'
    with _hf(out) as dl:
        def broken(repo, path, **k):
            if path.endswith(bad): raise OSError('network down')
            return dl(repo, path, **k)
        with Patched((huggingface_hub, 'hf_hub_download', broken)): quiet(lambda: C.fetch(api, w))
        r = rec_of(w); assert r['state'] == 'open' and not r['jobs'][0]['fetched'] and r['jobs'][0]['fetch_fails'] == 1, r['jobs'][0]
        quiet(lambda: C.fetch(api, w))
    assert rec_of(w)['state'] == 'closed' and all((w / 'chunks' / f"{c['key']}.mp4").exists() for c in chunks_)


def test_the_hub_cap_holds_with_downloads_in_threads():
    C._CALLS.clear(); ran = []
    ts = [threading.Thread(target=lambda: (C._throttle(), ran.append(C._clock()))) for _ in range(3 * C.HUB_CALLS_PER_MIN)]
    [t.start() for t in ts]; [t.join(timeout=30) for t in ts]
    assert len(ran) == 3 * C.HUB_CALLS_PER_MIN and all(sum(1 for u in ran if t <= u < t + 60) <= C.HUB_CALLS_PER_MIN for t in ran), len(ran)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {e}')
    print('\n'.join(fails) if fails else 'film fan-out test: all good'); sys.exit(1 if fails else 0)
