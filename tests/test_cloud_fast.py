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


def move_later_paragraphs(w, by=1.0):
    """paragraph 0 gets `by` seconds longer: every later paragraph keeps its chunk key and starts later"""
    f = w / 'page.html'; t = f.read_text()
    paras = json.loads(re.search(r'PARAS=(\[.*?\]), FACE', t).group(1)); beats = json.loads(re.search(r'BEATS=(\[.*?\]), PARAS', t).group(1))
    for p in paras[1:]: p['t0'] += by
    for b in beats: b['t0'] += by
    total = float(re.search(r'TOTAL=([\d.]+)', t).group(1))
    f.write_text('x const BEATS=%s, PARAS=%s, FACE={}, LOGO=""; window.TOTAL=%s; z function scene(pi,t){}' % (json.dumps(beats), json.dumps(paras), total + by))


def half_launched(w, v, api, **kw):
    """a run whose bundle upload failed (the hub answered 'too many requests'): a record, no job"""
    def refused(*a, **k): raise KeyboardInterrupt
    with Patched((C, 'ensure_uploaded', refused)):
        try: quiet(lambda: T._start(w, v, api, **kw))
        except KeyboardInterrupt: pass


def sent_jobs(api):
    spec = json.loads([b for p, b in api.uploads if p.endswith('jobspec.json')][-1]); return [c for j in spec['jobs'] for c in j]


def test_a_continued_launch_films_the_frames_the_page_has_now():
    """a paragraph before them grew: the kept chunks have the same keys and other frame numbers"""
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); half_launched(w, v, api, n=1)
    move_later_paragraphs(w); now = {c['key']: (c['i'], c['a'], c['z'], c['n']) for c in C.todo(v, w)[1]}
    assert {c['key'] for j in T._rec(w)['jobs'] for c in j['chunks']} & set(now), 'some keys did not change'
    quiet(lambda: T._start(w, v, api, n=1))
    for what, rows in (('the jobspec that was sent', sent_jobs(api)), ('the run record', [c for j in T._rec(w)['jobs'] for c in j['chunks']])):
        assert rows and all((c['i'], c['a'], c['z'], c['n']) == now[c['key']] for c in rows), (what, rows, now)


def test_a_bundle_sent_before_the_page_changed_is_sent_again_with_the_new_frames():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); real = api.run_job
    def dies(**k): raise KeyboardInterrupt
    api.run_job = dies
    try: quiet(lambda: T._start(w, v, api, n=2))
    except KeyboardInterrupt: pass
    api.run_job = real; assert T._rec(w)['jobs'][1]['uploaded'] and not T._rec(w)['jobs'][1]['launching']
    move_later_paragraphs(w); before = len(api.uploads); job1 = [c['key'] for c in T._rec(w)['jobs'][1]['chunks']]
    try: quiet(lambda: T._start(w, v, api, n=2))
    except C.LaunchPending: pass
    now = {c['key']: (c['a'], c['z']) for c in C.todo(v, w)[1]}; kept = T._rec(w)['jobs'][1]['chunks']; assert kept and all((c['a'], c['z']) == now[c['key']] for c in kept), (kept, job1)
    sent = [p.rsplit('/', 1)[1] for p, b in api.uploads[before:]]; assert sent == ['jobspec.json', 'work_1.tar'], sent


def test_a_continued_parity_run_keeps_its_sample_chunk_at_the_paragraph_s_place_now():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); plan = C.todo(v, w)[0]; sample = 'parity%dx%ds%d' % (2, 10, 3)      # the name parity() gives its sample chunk
    c = dict(plan[2], key=sample, a=plan[2]['a'] + 3, z=plan[2]['a'] + 13, n=10); half_launched(w, v, api, n=1, keep=[c])
    move_later_paragraphs(w); quiet(lambda: T._start(w, v, api, n=1)); a = C.todo(v, w)[0][2]['a']
    assert [(x['key'], x['a'], x['z'], x['n']) for x in sent_jobs(api)] == [(sample, a + 3, a + 13, 10)]


def test_a_timeout_saved_under_an_older_rule_is_raised_when_the_launch_is_continued():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); half_launched(w, v, api, n=1)
    rec = T._rec(w); rec['timeouts'] = [600]; C.save_run(w, rec); quiet(lambda: T._start(w, v, api, n=1))
    assert T._rec(w)['timeouts'] == [1800] and api.launched[-1]['timeout'] == 1800


def test_a_render_that_launched_never_asks_to_launch_again_when_the_lock_was_busy():
    ROWS.clear(); w, v = T.make_page(); api = FakeApi('RUNNING'); real = C.run; calls = []
    def run(*a, **k):
        calls.append(k.get('launch', True))
        if len(calls) == 1:      # another terminal's `fetch` holds the lock; before it lets go it has closed the run with every chunk failed
            api.stage = 'ERROR'
            with Patched((C, 'fetch_job', lambda *x: (0, [], []))): C.wait_for(api, w, sleep=lambda s: None); C.fetch(api, w)
            assert T._rec(w)['state'] == 'closed'
            return 4
        return real(*a, **k)
    with Patched((C, '_api', lambda: api), (C, '_sleep', lambda s: None)):
        assert quiet(lambda: C.launch_step(v, w, 'RETRY'))[0] is True; n = len(api.launched)
        with Patched((C, 'run', run)):
            try: quiet(lambda: C.render_step(v, w, 'RETRY', launched=True)); raise AssertionError('failed chunks passed')
            except SystemExit as e: assert 'RETRY' in str(e)
    assert len(api.launched) == n and not any(calls), (len(api.launched), n, calls)


def test_chunks_still_missing_after_the_second_run_stop_instead_of_a_third():
    calls = []
    def run(*a, **k):
        calls.append(1); assert len(calls) < 6, 'runs are launched again and again'; return 0
    with Patched((C, 'run', run), (C, 'load_run', lambda w: dict(jobs=[])), (C, 'todo', lambda *a: ([], [dict(i=3, key='k')])), (C, 'failed_chunks', lambda *a: '3')):
        try: quiet(lambda: C.render_step('v', 'w', 'RETRY', launched=True)); raise AssertionError('missing chunks passed')
        except SystemExit as e: assert 'still missing after a second run' in str(e)
    assert len(calls) == 2, calls


def test_a_job_whose_films_fail_does_not_report_them_as_filmed():
    j = H.Job([H.chunk(0), H.chunk(1)], workers=2); assert j.run(FAIL_AT='0,100') != 0, j.out
    last = [l for l in j.out.splitlines() if l.startswith('progress ')][-1]; assert '0/2 chunks, 0/12 frames; 2 FAILED' in last, j.out
    failed = [l for l in j.out.splitlines() if l.startswith('chunk ') and 'FAILED' in l]
    assert len(failed) == 2 and all('exit status 9' in l and 'runpy' not in l for l in failed) and any('frames 0 to 6' in l for l in failed), failed


def test_a_hook_film_that_fails_after_the_launch_says_that_jobs_are_out():
    w, v = T.make_page(); api = FakeApi('RUNNING'); quiet(lambda: T._start(w, v, api, n=1))
    for launched in (True, False):
        try:
            with contextlib.redirect_stderr(io.StringIO()), C.jobs_out(w, launched, 'RETRY-CMD'): raise subprocess.CalledProcessError(1, 'shoot.py')
        except SystemExit as e: assert launched and T._rec(w)['tag'] in str(e) and 'are OUT' in str(e) and 'RETRY-CMD' in str(e) and 'adopts' in str(e), e
        except subprocess.CalledProcessError: assert not launched
        else: raise AssertionError('the failure was swallowed')
    src = (T.ROOT / 'pipeline/render/engine/render_video.py').read_text()
    assert re.search(r"with cloud_render\.jobs_out\(work, _launched, CLOUD_CMD\) if _path == 'cloud'.*\n\s+run\(film_py, HERE / 'shoot\.py', work / 'hook\.html'", src), 'the hook film is not inside it'


if __name__ == '__main__':
    fails = []
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f):
            C._CALLS.clear()      # the hub's calls-a-minute count is per process: one test's calls must not make the next one wait
            try: f(); print('ok', n)
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:900]}')
    print('\n'.join(fails) if fails else 'cloud fast test: all good'); sys.exit(1 if fails else 0)
