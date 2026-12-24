"""The cloud render path is ON (Albert, 22 Dec 2026): a full render's body chunks go to the cloud by default, the paid-job switch refuses (never a local fallback), --path local still works,
and a failed cloud step stops,
names the chunks and gives the command that retries in the cloud (never a local one: Albert, 22 Dec 2026). Nothing is launched: every render_video call runs with paid jobs off or uses a fake ops/engine.json, and the cloud step runs
against a stubbed run().  Run: python3 tests/test_cloud_switch_on.py"""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_cloud_render as T
C, Patched, ROOT = T.C, T.Patched, T.ROOT
ENG = 'pipeline/render/engine'
OFF = 'cloud render refused'


NO_RENDER_PYTHON = dict(YS_RENDER_PYTHON='/nonexistent/render-python')      # GitHub's runner has no render venv; this makes any machine look like it


def render(*a, root=ROOT, off=None, extra=None):
    env = {k: v for k, v in os.environ.items() if k not in ('YS_PAID_JOBS', 'YS_CLOUD_EXPERIMENTAL')}
    if off: env['YS_PAID_JOBS'] = off
    env.update(extra or {})
    r = subprocess.run([sys.executable, str(root / ENG / 'render_video.py'), *a], capture_output=True, text=True, cwd=root, env=env, timeout=300)
    return r.returncode, r.stdout + r.stderr


def fake_root(**engine):
    """a copy of the render code with its own ops/engine.json (None = the key is left out; text = the whole file)"""
    d = pathlib.Path(tempfile.mkdtemp()) / 'repo'
    for p in ('pipeline', 'scripts'): shutil.copytree(ROOT / p, d / p, ignore=shutil.ignore_patterns('__pycache__', '*.onnx', '*.bin'))
    (d / 'ops').mkdir()
    cfg = json.loads((ROOT / 'ops/engine.json').read_text()); cfg.update(engine.get('set', {}))
    (d / 'ops/engine.json').write_text(engine.get('raw') or json.dumps({k: v for k, v in cfg.items() if v is not None}))
    return d


def work(): return str(pathlib.Path(tempfile.mkdtemp()) / 'w')


def test_engine_json_default_is_cloud():
    cfg = json.loads((ROOT / 'ops/engine.json').read_text()); assert cfg['default_path'] == 'cloud' and cfg['paid_jobs'] == 'on', cfg


def test_full_render_takes_cloud_by_default_and_the_off_switch_wins():
    w = work(); rc, out = render('content/x', w, '--chunks', off='off')
    assert rc and OFF in out and 'YS_PAID_JOBS=off' in out, out[-500:]
    want = f"python3 pipeline/render/engine/render_video.py {ROOT / 'content/x'} {w} --chunks --path cloud"
    assert want in out and '--path local' not in out and not pathlib.Path(w).exists(), ('the exact cloud command, no local one, nothing written or filmed', out[-500:])
    rc, out = render('content/x', work(), '--chunks', '--path', 'cloud', off='off'); assert rc and OFF in out, out[-500:]


def test_a_full_render_without_chunks_goes_to_the_cloud_too():
    """review 1 C1 (R20z): a full render that leaves out --chunks must not film the body here without being asked"""
    for a in ([], ['--path', 'cloud'], ['--allow-plan-holds']):
        w = work(); rc, out = render('content/x', w, *a, off='off')
        assert rc and OFF in out and '--chunks' in out and '--path cloud' in out and 'hook_page.py' not in out and not pathlib.Path(w).exists(), (a, out[-500:])


def test_a_missing_default_path_key_is_cloud_not_local():
    """review 1 C2"""
    for extra in (['--chunks'], []):
        d = fake_root(set=dict(default_path=None, paid_jobs='off')); rc, out = render('content/x', work(), *extra, root=d)
        assert rc and OFF in out and 'hook_page.py' not in out, (extra, out[-500:])


def test_the_retry_command_keeps_the_other_flags():
    rc, out = render('content/x', work(), '--chunks', '--for-albert-review', 'a look for him', '--path', 'cloud', '--allow-plan-holds', off='off')
    assert "--chunks --for-albert-review 'a look for him' --allow-plan-holds --path cloud" in out, out[-500:]


def test_engine_json_off_refuses_and_does_not_fall_back():
    for raw, cfg in ((None, dict(paid_jobs='off')), (None, dict(paid_jobs=None)), ('{not json', {})):
        d = fake_root(set=cfg, raw=raw); w = work(); rc, out = render('content/x', w, '--chunks', root=d)
        assert rc and OFF in out and '--path cloud' in out and '--path local' not in out and not pathlib.Path(w).exists(), (cfg, raw, out[-500:])
    rc, out = render('content/x', work(), '--chunks', root=fake_root(set=dict(paid_jobs='off')), off='on'); assert rc and OFF in out, 'the environment can only switch OFF'


def can_film(extra):
    """has this machine (with `extra` in the environment) the pinned render python that filming needs?"""
    r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import fingerprint; fingerprint.require_render_env()', str(ROOT / ENG)],
                       capture_output=True, text=True, env=dict(os.environ, **extra), timeout=120)
    return r.returncode == 0


def test_path_local_and_the_other_modes_never_meet_the_cloud():
    """they go past the path choice with paid jobs off and fail later: at the video that does not exist (hook_page.py), or, on a machine that cannot film, at the RENDER-ENV check before it.
    Run as this machine is and as one without the render python (GitHub run 51329715743)."""
    assert not can_film(NO_RENDER_PYTHON)
    for extra in ({}, NO_RENDER_PYTHON):
        later = 'hook_page.py' if can_film(extra) else 'RENDER-ENV:'
        def local(out, w): return OFF not in out and '--path cloud films' not in out and later in out and not (pathlib.Path(w) / 'cloud_run.json').exists()
        for a in (['--chunks', '--path', 'local'], ['--path', 'local'], ['--stills'], ['--opening'], ['--draft'], ['--chunks', '--draft'], ['--chunks', '--stills'], ['--chunks', '--opening']):
            w = work(); rc, out = render('content/x', w, *a, off='off', extra=extra)
            assert rc and local(out, w), (a, extra, out[-600:])
        d = fake_root(set=dict(default_path='local', paid_jobs='off')); w = work(); rc, out = render('content/x', w, '--chunks', root=d, extra=extra)
        assert rc and local(out, w), ('default_path local', extra, out[-600:])


def step(codes, work='w', video='v'):
    """render_step against a run() that answers these in turn (an Exception is raised) -> (exit text or None, the launch flags)"""
    calls = []
    def fake(video, work, n, paras, flavor, **k):
        calls.append(k.get('launch', True)); c = codes[min(len(calls), len(codes)) - 1]
        if isinstance(c, BaseException): raise c
        return c
    with Patched((C, 'run', fake), (C, '_sleep', lambda s: None)), contextlib.redirect_stderr(io.StringIO()):
        try: C.render_step(video, work, 'CLOUD-RETRY-CMD'); return None, calls
        except SystemExit as e: return str(e), calls


def test_cloud_step_returns_only_when_every_chunk_is_ok():
    assert step([0]) == (None, [True])
    assert step([3, 3, 0]) == (None, [True, False, False]), 'a running run is waited for, never launched again'
    assert step([4, 4, 3, 0]) == (None, [True, True, True, False]), 'until a call has had the lock it may still start'


def test_a_failed_cloud_step_stops_with_the_cloud_retry_command():
    for codes in ([1], [2], [3, 1], [4], [ConnectionError('no network')], [ImportError('no huggingface_hub')], [SystemExit('bundle missing')], [3, KeyError('x')]):
        msg, calls = step(codes)
        assert msg and 'retry in the cloud: CLOUD-RETRY-CMD' in msg and '--path local' not in msg and 'local path' not in msg, (codes, msg)
    assert len(step([4])[1]) == 61, 'a lock held for good is given up on'


def test_a_failed_cloud_step_names_the_failed_chunks():
    w, v = T.make_page(3); api = T.FakeApi('ERROR')
    with contextlib.redirect_stdout(io.StringIO()) as out:
        assert C.run(v, w, 1, None, 'cpu-upgrade', api=api) == 1      # the real orchestrator against the fake hub: the job fails, the run closes
    assert '--path local' not in out.getvalue() and 'retry in the cloud' in out.getvalue(), out.getvalue()[-600:]
    msg, _ = step([1], w, v)
    assert 'paragraph numbers' in msg and all(f'{i} [failed' in msg for i in (0, 1, 2)), msg


def test_prefilm_does_not_film_here_unless_asked():
    """review 1 C11"""
    pre = [sys.executable, str(ROOT / ENG / 'prefilm.py'), 'start', str(ROOT / 'content/x'), work()]
    r = subprocess.run(pre, capture_output=True, text=True, cwd=ROOT, timeout=60); out = r.stdout + r.stderr
    assert r.returncode and 'render_video.py' in out and 'in the cloud' in out and not pathlib.Path(pre[-1]).exists() and 'Traceback' not in out, out[-600:]
    r = subprocess.run([*pre, '--path', 'local'], capture_output=True, text=True, cwd=ROOT, timeout=60); assert 'lines.json' in r.stdout + r.stderr, ('asked for: it goes on to read the video', r.stderr[-300:])


def test_render_video_holds_no_heavy_lock_over_the_cloud_step():
    """Q12 with the cloud: the wait can last an hour, so the lock is released before render_step and taken again (waiting) before the join"""
    t = (ROOT / ENG / 'render_video.py').read_text(); i = t.index('cloud_render.render_step(')
    assert 0 < t.find('heavylock.release(_heavy)') < i < t.find('cloud_tail.render_step(') and 'acquire' not in t[i:], 'nothing heavy runs here after the chunks: the lock is not taken again'

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except Exception as e: fails.append(f'{n}: {type(e).__name__}: {str(e)[:900]}')
    print('\n'.join(fails) if fails else 'cloud switch-on test: all good'); sys.exit(1 if fails else 0)
