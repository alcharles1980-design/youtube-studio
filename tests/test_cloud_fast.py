"""The faster, safer cloud film (23 Dec 2026): a job's timeout survives the slowest measured rate; the job and the waiting client keep printing; the bundles go up in one
commit; the cloud film is launched before the hook is filmed here. A fake hub, nothing is launched.  Run: python3 tests/test_cloud_fast.py"""
import contextlib, hashlib, io, json, math, os, pathlib, re, subprocess, sys, tempfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_harden as H
T = H.T
C, ROWS, FakeApi, Patched = T.C, T.ROWS, T.FakeApi, T.Patched


def quiet(fn):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): r = fn()
    return r, buf.getvalue()


def test_a_2057_frame_paragraph_gets_twice_its_measured_filming_time():
    job = [dict(i=45, n=2057)]; mins = C.estimate([job], workers=4)[1]
    assert C.timeouts(mins, [job], 4)[0] >= max(2 * 743, 1800)
    with Patched((C, 'settings', lambda: dict(cloud_timeout_s=600))):      # the slowest rate holds on its own, without the floor
        assert C.timeouts(mins, [job], 4)[0] >= 2 * 743
    with Patched((C, 'settings', lambda: dict(cloud_timeout_s=4000))): assert C.timeouts(mins, [job], 4) == [4000], 'cloud_timeout_s of ops/engine.json is read'
    big = [dict(i=1, n=6000), dict(i=2, n=6000)]
    assert C.timeouts([10], [big], 4)[0] >= 6000 / C.SLOWEST_FPS, 'past the floor the slowest rate decides'


def test_the_job_spec_and_the_estimate_row_carry_the_timeout_and_worst_case():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); quiet(lambda: T._start(w, v, api, n=2))
    assert [k['timeout'] for k in api.launched] == [1800, 1800]
    est = [r['what'] for r in ROWS if 'ESTIMATE' in r['what']]; assert len(est) == 2 and all('timeout 1800 s, worst $0.030' in w_ for w_ in est), est


def test_one_commit_holds_the_spec_and_every_bundle_byte_for_byte():
    w, v = T.make_page(); api = FakeApi('RUNNING'); commits = []; real = api.create_commit; order = []; run_job = api.run_job
    def create_commit(**k): commits.append([o.path_in_repo.rsplit('/', 1)[1] for o in k['operations']]); order.append('commit'); return real(**k)
    api.create_commit = create_commit; api.run_job = lambda **k: (order.append('run'), run_job(**k))[1]
    quiet(lambda: T._start(w, v, api, n=3))
    assert commits == [['jobspec.json', 'work_0.tar', 'work_1.tar', 'work_2.tar']] and order == ['commit', 'run', 'run', 'run'], (commits, order)
    sent = {p.rsplit('/', 1)[1]: hashlib.sha256(b).hexdigest() for p, b in api.uploads}
    for k, job in enumerate(T._rec(w)['jobs']):      # the same tar the one-at-a-time route built
        alone = C.bundle(w, job['chunks'], pathlib.Path(tempfile.mkdtemp()) / 'a.tar'); assert hashlib.sha256(alone.read_bytes()).hexdigest() == sent[f'work_{k}.tar']


def test_the_job_prints_progress_while_it_films():
    j = H.Job([H.chunk(0), H.chunk(1)], workers=2); assert j.run(FAKE_SECONDS=1.5, YS_PROGRESS_S=0.2) == 0, j.out
    lines = [l for l in j.out.splitlines() if l.startswith('progress ')]
    assert sum('filming 2 chunks, 2 at once' in l and 'chunk 0 0/6' in l and 'chunk 1 0/6' in l for l in lines) >= 4, j.out
    assert any('installing ffmpeg' in l for l in lines) and any('2/2 chunks, 12/12 frames' in l for l in lines), j.out


def test_the_counting_wrapper_counts_screenshots_and_leaves_the_film_script_alone():
    counting = C.JOB_PY.split('COUNTING = """', 1)[1].split('\n"""\n', 1)[0]
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'playwright').mkdir(); (d / 'playwright/__init__.py').write_text('')
    (d / 'playwright/async_api.py').write_text('class Page:\n    async def screenshot(self, **k): return b"jpg-%d" % k["quality"]\n')
    (d / 'film.py').write_text('import asyncio, sys\nfrom playwright.async_api import Page\nasync def main():\n    got = [await Page().screenshot(quality=92) for _ in range(25)]\n'
                               '    print(__name__, sys.argv[1:], set(got))\nasyncio.run(main())\n')
    r = subprocess.run([sys.executable, '-c', counting, str(d / 'n'), str(d / 'film.py'), 'page.html', 'out.mp4', '--range', '0', '25'], cwd=d, capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(d)))
    assert r.returncode == 0 and "__main__ ['page.html', 'out.mp4', '--range', '0', '25'] {b'jpg-92'}" in r.stdout, r.stdout + r.stderr
    assert (d / 'n').read_text() == '20'


def test_the_waiting_client_prints_at_least_once_a_minute():
    w, v = T.make_page(); api = FakeApi('RUNNING'); quiet(lambda: T._start(w, v, api, n=2)); t = [0.0]; at = []
    class Out(io.StringIO):
        def write(s, x):
            if x.startswith('cloud film '): at.append(t[0])
            return super().write(x)
    out = Out()
    with contextlib.redirect_stdout(out): C.wait_for(api, w, seconds=540, sleep=lambda s: t.__setitem__(0, t[0] + s), clock=lambda: t[0])
    assert len(at) >= 10 and at[0] == 0 and max(b - a for a, b in zip(at, at[1:])) <= 60 and t[0] - at[-1] <= 60, at
    assert 'job 0 RUNNING' in out.getvalue() and 'job 1 RUNNING' in out.getvalue()


def test_launch_step_returns_without_waiting_and_render_step_never_launches_again():
    w, v = T.make_page(); api = FakeApi('RUNNING'); waits = []
    with Patched((C, '_api', lambda: api), (C, 'wait_for', lambda *a, **k: waits.append(1))):
        out, _ = quiet(lambda: C.launch_step(v, w, 'RETRY'))
        assert out is True and api.launched and not waits, (out, waits)
        n = len(api.launched); api.stage = 'COMPLETED'
    rec = T._rec(w); tar = {j['k']: T.make_tar(j['chunks']) for j in rec['jobs']}
    with T._hf(tar[0]), Patched((C, '_api', lambda: api), (C, 'fetch_job', lambda *a: (0, [], []))):
        try: quiet(lambda: C.render_step(v, w, 'RETRY', launched=True)); raise AssertionError('chunks that are not there passed')
        except SystemExit as e: assert 'RETRY' in str(e)
    assert len(api.launched) == n, 'the run that failed is reported, not launched again'


def test_a_second_launch_step_on_an_open_run_creates_no_job():
    w, v = T.make_page(); api = FakeApi('RUNNING')
    with Patched((C, '_api', lambda: api)):
        assert quiet(lambda: C.launch_step(v, w, 'RETRY'))[0] is True; n = len(api.launched)
        assert quiet(lambda: C.launch_step(v, w, 'RETRY'))[0] is True
    assert len(api.launched) == n, 'the render killed after the launch and run again pays nothing twice'


def test_the_wait_for_the_heavy_lock_is_not_silent_and_still_gives_up():
    p = T._lock_holder()
    try:
        was = getattr(C, 'SAY_EVERY', None); C.SAY_EVERY = 1      # set even where the name is missing, so that code fails on the line it does not print
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try: C.acquire_waiting('a launch', 3, release_at_exit=False); raise AssertionError('took a held lock')
                except SystemExit as e: assert 'another heavy job' in str(e)
        finally:
            if was is not None: C.SAY_EVERY = was
    finally: p.kill(); p.wait()
    assert buf.getvalue().count('a launch: still waiting for another heavy job') >= 1, buf.getvalue()


def test_a_frame_count_that_cannot_be_written_does_not_fail_the_film():
    counting = C.JOB_PY.split('COUNTING = """', 1)[1].split('\n"""\n', 1)[0]
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'playwright').mkdir(); (d / 'playwright/__init__.py').write_text('')
    (d / 'playwright/async_api.py').write_text('class Page:\n    async def screenshot(self, **k): return b"x"\n')
    (d / 'film.py').write_text('import asyncio\nfrom playwright.async_api import Page\nasync def main():\n    for _ in range(25): await Page().screenshot()\n    print("filmed")\nasyncio.run(main())\n')
    r = subprocess.run([sys.executable, '-c', counting, str(d / 'no/such/folder/n'), str(d / 'film.py')], cwd=d, capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(d)))
    assert r.returncode == 0 and 'filmed' in r.stdout, r.stderr


def change_page(w):
    """paragraph 0 gets another camera move: its chunk key (and the next one's, which cross-fades from it) changes"""
    f = w / 'page.html'; t = f.read_text(); assert '"cam": [1, 1.1, 0, 0]' in t; f.write_text(t.replace('"cam": [1, 1.1, 0, 0]', '"cam": [1, 1.3, 0, 0]', 1))


def filming_hub(api):
    """every job the fake hub is asked for films its chunks when it is fetched"""
    def fetch_job(a, tag, k, work, jobs):
        (pathlib.Path(work) / 'chunks').mkdir(exist_ok=True)
        for c in jobs[k]: (pathlib.Path(work) / 'chunks' / f"{c['key']}.mp4").write_bytes(b'film')
        return len(jobs[k]), [], []
    return fetch_job


def test_an_open_run_of_an_older_page_is_fetched_and_only_the_new_chunks_are_launched():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING')
    with Patched((C, '_api', lambda: api)):
        quiet(lambda: C.launch_step(v, w, 'RETRY')); old = T._rec(w); old_keys = {c['key'] for j in old['jobs'] for c in j['chunks']}; n = len(api.launched)
        change_page(w); now = {c['key'] for c in C.todo(v, w)[1]}; new_keys = now - old_keys; assert new_keys and now & old_keys, 'the change re-films some chunks, not all'
        assert quiet(lambda: C.launch_step(v, w, 'RETRY'))[0] is True and len(api.launched) == n, 'while the old run is out nothing more is launched'
        api.stage = 'COMPLETED'
        with Patched((C, 'fetch_job', filming_hub(api))):
            _, out = quiet(lambda: C.render_step(v, w, 'RETRY', launched=True))
    second = T._rec(w); assert second['tag'] != old['tag'] and {c['key'] for j in second['jobs'] for c in j['chunks']} == new_keys, 'only what the old run did not hold'
    assert not C.todo(v, w)[1], 'every chunk of the current page is filmed when render_step returns'
    for rec in (old, second):
        for j in rec['jobs']:
            rows = [r['what'] for r in ROWS if f"{rec['tag']}_{j['k']} " in r['what']]; assert sum('ESTIMATE' in r for r in rows) == 1 and sum('ACTUAL' in r for r in rows) == 1, rows


def test_a_half_launched_run_of_an_older_page_does_not_pay_for_chunks_that_left_it():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING')
    def crash(*a, **k): raise KeyboardInterrupt
    with Patched((C, 'ensure_uploaded', crash)):
        try: quiet(lambda: T._start(w, v, api, n=1))
        except KeyboardInterrupt: pass
    old = {c['key'] for j in T._rec(w)['jobs'] for c in j['chunks']}; change_page(w); now = {c['key'] for c in C.todo(v, w)[1]}
    quiet(lambda: T._start(w, v, api, n=1))
    sent = {c['key'] for j in T._rec(w)['jobs'] for c in j['chunks']}; assert api.launched and sent == old & now, (sorted(sent), sorted(old - now))


def test_a_hub_call_that_hangs_is_not_silent():
    class Slow:
        def create_commit(self, **k): time.sleep(2.5); return 'done'
    was = getattr(C, 'SAY_EVERY', None); C.SAY_EVERY = 1
    try: r, out = quiet(lambda: C.throttled(Slow()).create_commit())
    finally:
        if was is not None: C.SAY_EVERY = was
    assert r == 'done' and out.count('still waiting: the hub call create_commit') >= 2, out


def test_the_worst_cost_of_a_hung_job_is_on_its_row_and_inside_both_limits():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); quiet(lambda: T._start(w, v, api, n=2)); rec = T._rec(w); s = C.settings()
    for j, row in zip(rec['jobs'], [r['what'] for r in ROWS if 'ESTIMATE' in r['what']]):
        worst = rec['timeouts'][j['k']] / 60 * rec['price'] * C.ATTEMPTS
        assert f"timeout {rec['timeouts'][j['k']]} s, worst ${worst:.3f}" in row, row
    film = [dict(i=0, n=60000)]      # twice the longest cut so far, all in one job
    worst = C.timeouts([10], [film], 4)[0] / 60 * C.PRICE['cpu-upgrade'] * C.ATTEMPTS
    assert worst < float(s['run_limit_usd']) and worst < float(s['video_budget_usd']), worst


def test_a_refused_launch_stops_before_anything_else():
    w, v = T.make_page(); api = FakeApi('RUNNING')
    with Patched((C, '_api', lambda: api), (C.paidjob, 'off_reason', lambda: 'paid jobs are OFF (test)')):
        try: quiet(lambda: C.launch_step(v, w, 'RETRY')); raise AssertionError('a refusal went on')
        except SystemExit as e: assert 'RETRY' in str(e)
    assert not api.launched


if __name__ == '__main__':
    fails = []
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f(); print('ok', n)
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:900]}')
    print('\n'.join(fails) if fails else 'cloud fast test: all good'); sys.exit(1 if fails else 0)
