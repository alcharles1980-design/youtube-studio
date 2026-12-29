"""plan_gate.py: a repeated picture fails in seconds and nothing is filmed; the pack copy links archive pictures (PILOT_LESSONS 207). Run: python3 tests/test_plan_gate.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import plan_gate, imagery_plan, unique_images

def test_repeated_picture_fails_strict_scope_in_seconds():
    steps = [dict(p=1, images=['a', 'b']), dict(p=2, images=['a', 'c'])]
    f, w, i = unique_images.analyse(steps)
    assert any('image a is used in 2 paragraphs' in x for x in f), f
    old = imagery_plan.r18_video; imagery_plan.r18_video = lambda v: True
    try:
        t = time.time(); ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('UNIQUE', lambda v: unique_images.analyse(steps))]); took = time.time() - t
    finally: imagery_plan.r18_video = old
    assert not ok and lines[0].startswith('UNIQUE') and 'FAIL' in lines[0] and 'PLAN GATE: FAIL' in lines[-1] and took < 5, lines

def test_advisory_scope_warns_but_passes():
    old = imagery_plan.r18_video, imagery_plan.r19_video; imagery_plan.r18_video = imagery_plan.r19_video = lambda v: False
    try: ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('X', lambda v: (['X: bad'], [], 'x'))])
    finally: imagery_plan.r18_video, imagery_plan.r19_video = old
    assert ok and lines[0].startswith('X') and 'WARN' in lines[0]

def test_a_check_that_cannot_run_is_a_warn_not_a_pass():
    def boom(v): raise RuntimeError('no embeddings')
    ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('SCENES', boom)]); assert 'WARN' in lines[0] and 'could not run' in lines[0], lines

def test_copy_is_judged_in_the_real_folders_scope():
    steps = [dict(p=1, images=['a']), dict(p=2, images=['a'])]; chk = [('UNIQUE', lambda v: unique_images.analyse(steps))]
    ok, lines = plan_gate.gate('content/zz-2026-12-22-test-video-pics', run_checks=chk, real='content/2026-12-22-test-video')
    assert not ok and 'FAIL' in lines[0], lines          # the real folder is dated 2026-12-22: strict
    ok, lines = plan_gate.gate('content/zz-2026-12-22-test-video-pics', run_checks=chk)
    assert ok, 'without the real folder the copy name is not dated: advisory (the bug the pack had)'

def test_strict_check_that_crashes_fails():
    def boom(v): raise RuntimeError('x')
    ok, lines = plan_gate.gate('content/2026-12-22-test-video', run_checks=[('SCENES', boom)]); assert not ok and 'FAIL' in lines[0], lines

def test_two_tuple_checks_are_read():
    ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('V', lambda v: ([], ['w']))]); assert 'WARN' in lines[0]

def test_r19_checks_use_the_r19_scope_not_r18():
    """SpaceX v4: R18 strict, R19 not strict. A NEARCOPY / SCENES / COUNT finding must WARN; a UNIQUE (R18) finding must still FAIL; a strict R19 video still FAILs on R19 checks."""
    old = imagery_plan.r18_video, imagery_plan.r19_video; imagery_plan.r18_video = lambda v: True; imagery_plan.r19_video = lambda v: False
    try:
        bad = lambda v: (['x: bad'], [], 'x')
        ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('NEARCOPY', bad), ('SCENES', bad), ('COUNT', bad)]); assert ok and all('WARN' in l for l in lines[:3]), lines
        ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('UNIQUE', bad)]); assert not ok and 'FAIL' in lines[0], lines
        imagery_plan.r19_video = lambda v: True
        ok, lines = plan_gate.gate('content/zz-fixture', run_checks=[('NEARCOPY', bad)]); assert not ok and 'FAIL' in lines[0], lines
    finally: imagery_plan.r18_video, imagery_plan.r19_video = old
    # the SpaceX folder: R19 is not strict for version 4 and strict from version 5 on (channel/RULES.md R19); read from a copy, so the film's own version does not decide this test
    for version, strict in (('v4', False), ('v5', True)):
        d = pathlib.Path(tempfile.mkdtemp()) / '2026-12-17-spacex-filings-story'; (d / 'visuals').mkdir(parents=True); (d / 'visuals/imagery.json').write_text(f'{{"version": "{version}"}}')
        assert imagery_plan.r19_video(d) is strict, version

def test_image_path_finds_archive_pictures():
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'visuals/archive').mkdir(parents=True); (d / 'visuals/archive/nasa1.jpg').write_bytes(b'x')
    assert imagery_plan.image_path(d, 'nasa1') == d / 'visuals/archive/nasa1.jpg'

def test_pack_copy_links_archive():
    assert plan_gate.archive_link_problem() is None
    d = pathlib.Path(tempfile.mkdtemp()) / 'p.py'; d.write_text("def make_copy(p):\n    (copy / 'visuals/backgrounds').symlink_to(x)\n\ndef run(args):\n    pass\n")
    assert plan_gate.archive_link_problem(d), 'a pack that does not link archive must be reported'

def test_wired_into_pack_and_render():
    assert "plan_gate.gate(p['copy'], real=p['video'])" in (ROOT / 'pipeline/qa/pictures_pack.py').read_text() and 'plan_gate.gate' in (ROOT / 'pipeline/render/engine/render_video.py').read_text()

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'plan gate test: all good'); sys.exit(1 if fails else 0)
