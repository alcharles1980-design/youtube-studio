"""A pace check the heavy lock refused is 'not run' (exit 3), never a measured WARN or FAIL (docs/QUALITY_SYSTEM.md Q12). The real pace_check, pre_albert.pace_verdict
and pace_probe run while another process holds the lock. Run: python3 tests/test_pace_not_run.py"""
import importlib.util, os, pathlib, shutil, subprocess, sys, tempfile
import textwrap
ROOT = pathlib.Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location('pre_albert', ROOT / 'scripts/pre_albert.py'); pa = importlib.util.module_from_spec(sp); sp.loader.exec_module(pa)


def test_a_refused_pace_check_is_not_run():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
    p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(120)', str(ROOT / 'pipeline/render/engine')], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert p.stdout.readline().strip() == 'held'
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(d / 'v.mp4')], env=env, capture_output=True, text=True, timeout=60); out = r.stdout + r.stderr
        assert r.returncode == 3 and 'PACE: not run' in out, f'exit {r.returncode}: {out[-300:]}'
        for opening in (True, False):
            bad, note = pa.pace_verdict(opening, r.returncode, out)
            assert bad and bad.startswith('PACE: not run (heavy lock') and 'FAIL' not in bad and note is None, (opening, bad, note)
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_probe.py'), 'finished', str(d / 'v.mp4')], env=env, capture_output=True, text=True, timeout=60)
        assert r.returncode == 3 and 'not run' in r.stdout and 'FAIL' not in r.stdout, f'pace_probe: exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}'
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_render_video_does_not_pass_a_pace_check_that_did_not_run():
    """the render's own verdict lines, run as they stand, with pace_probe answering 'not run'."""
    src = (ROOT / 'pipeline/render/engine/render_tail.py').read_text(); a = src.index('    _fail, _txt = pace_probe.finished_pace('); b = src.index('    sys.stdout.flush()', a)
    class Probe:
        def __init__(s, v): s.v = v
        def finished_pace(s, *x): return s.v, 'x'
    for answer, want in ((None, 3), (True, 1), (False, 0)):
        g = dict(pace_probe=Probe(answer), video=pathlib.Path('/v'), work=pathlib.Path('/w'), hook_s=0.0, _end=None, rc=0); exec(textwrap.dedent(src[a:b]), g)
        assert g['rc'] == want, f'finished_pace answered {answer}: render exit {g["rc"]}'


def test_a_measured_result_reads_as_before():
    assert pa.pace_verdict(True, 1, '')[0].startswith('PACE: FAIL') and pa.pace_verdict(False, 1, '')[0] is None and pa.pace_verdict(True, 0, '') == (None, None)



def test_the_last_gate_judges_a_scene_film_by_the_limits_he_accepted():
    '''28 Dec 2026: the render said PACE PASS and pre_albert measured the same film by the older limits.'''
    import json
    d = pathlib.Path(tempfile.mkdtemp()); v = d / '2026-12-30-scene'
    for x in ('voice', 'visuals/v5'): (v / x).mkdir(parents=True)
    (v / 'voice/hook_durs.json').write_text(json.dumps({'durs': [10.0, 5.0]})); (v / 'voice/sentences.json').write_text(json.dumps([dict(t0=0, dur=20.0)]))
    class Probe:
        def __init__(s, a): s.a = a
        def finished_pace(s, *x): s.got = x; return s.a, 'text'
    assert pa.scene_pace(v, d / 'film.mp4', Probe(True)) is None, 'a film with no scene file keeps the old rule'
    (v / 'visuals/SCENES.yaml').write_text('{"scenes": []}'); (v / 'visuals/spec.py').write_text("BUILDER = 'visuals/v5/build_scenes.py'\n"); (v / 'visuals/v5/build_scenes.py').write_text("open('visuals/SCENES.yaml')\n")
    ok = Probe(False); assert pa.scene_pace(v, d / 'film.mp4', ok) == (None, None) and ok.got == (d / 'film.mp4', 15.0, 20.3, v, d), ok.got
    assert pa.scene_pace(v, d / 'film.mp4', Probe(True))[0].startswith('PACE: FAIL') and pa.scene_pace(v, d / 'film.mp4', Probe(None))[0].startswith('PACE: not measured')
    shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'pace not-run test: all good'); sys.exit(1 if fails else 0)
