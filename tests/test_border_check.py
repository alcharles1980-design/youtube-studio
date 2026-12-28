"""border_check.py (19 Dec 2026, PILOT_LESSONS 29): a drawn frame (cream paper margin + ink line) at the edge of a background must fail at the
body camera's start zoom and pass once the zoom hides it; a dark sky with no frame must pass at 1.0.
Run: python3 tests/test_border_check.py"""
import pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import border_check as bc


def framed():
    rng = np.random.default_rng(3)
    a = np.zeros((768, 1344, 3), float); a[:] = (95, 140, 165)
    a += rng.normal(0, 14, a.shape)
    a[:46] = (238, 231, 214); a[722:] = (238, 231, 214); a[:, :40] = (238, 231, 214); a[:, 1304:] = (238, 231, 214)   # paper margin
    a[46:58, 40:1304] = (28, 26, 24); a[714:722, 40:1304] = (28, 26, 24)                                             # ink line (rows 46-57, 714-721)
    a[46:722, 40:52] = (28, 26, 24); a[46:722, 1292:1304] = (28, 26, 24)
    return bc.Pic(np.clip(a, 0, 255).astype(np.uint8))


def dark_sky():
    rng = np.random.default_rng(4)
    y = np.linspace(8, 70, 768)[:, None, None]
    a = np.broadcast_to(y, (768, 1344, 3)).copy() + np.array([0, 4, 14]) + rng.normal(0, 5, (768, 1344, 3))
    return bc.Pic(np.clip(a, 0, 255).astype(np.uint8))


def from_strips(name):
    """A 1344 x 768 picture rebuilt from the real top 100 and bottom 100 rows of a drawn background (tests/fixtures/border/); the middle repeats the inner rows."""
    from PIL import Image
    st = np.asarray(Image.open(ROOT / f'tests/fixtures/border/{name}_strips.jpg').convert('RGB'))
    a = np.zeros((768, 1344, 3), np.uint8); a[:100] = st[:100]; a[668:] = st[100:]
    a[100:384] = st[99]; a[384:668] = st[100]
    return bc.Pic(a)


def main():
    pic = framed()
    f0, need, zlow = bc.check_paragraph(pic, (1.0, 1.08, 0, 0))
    assert f0, 'a drawn frame must fail at z0 1.0'
    assert any(e in ('top', 'bottom') for e, _ in f0), f0
    assert need is not None and 1.03 < need <= 1.1, f'the smallest hiding zoom should be about 1.08, got {need}'
    f1, _, _ = bc.check_paragraph(pic, (1.08, 1.15, 0, 0))
    assert not f1, f'the frame must be hidden at z0 1.08: {f1}'
    f2, _, _ = bc.check_paragraph(pic, (1.15, 1.04, 0, 0))     # a camera that pulls out reaches its lowest zoom 1.04: the check uses it
    assert f2, 'a move that ends at 1.04 shows the frame'
    f3, _, _ = bc.check_paragraph(dark_sky(), (1.0, 1.08, 0, 0))
    assert not f3, f'a dark sky is content, not a border: {f3}'
    # real pictures (19 Dec 2026): the coordinator filmed the chunks of the SpaceX spec: dark sky, no paper at z 1.09, so a frame line that cannot be told
    # from the dark sky inside it must not fail; nasa_table's paper band is real at 1.0
    for n in ('sky_satellites', 'rocket_high_sky'):
        pic_ = from_strips(n)
        assert not bc.check_paragraph(pic_, (1.09, 1.15, 0, 0))[0], f'{n}: dark sky inside the frame line is content at z0 1.09'
        assert bc.check_paragraph(pic_, (1.0, 1.08, 0, 0))[0], f'{n}: its paper margin shows at z0 1.0'
    nt = from_strips('nasa_table')
    assert bc.check_paragraph(nt, (1.0, 1.08, 0, 0))[0], 'nasa_table: paper band shows at z0 1.0'
    assert not bc.check_paragraph(nt, (1.09, 1.15, 0, 0))[0], 'nasa_table: hidden at z0 1.09'
    w = bc.window(1.0)
    assert abs(w[2] - 40) < 1.5 and abs(w[3] - 727) < 1.5 and abs(w[0] - 61) < 1.5 and abs(w[1] - 1283) < 1.5, w     # the engine's z 1.0 window
    # INBOX i181: contract_check --stage render runs it and a finding is a FAIL
    import contract_check as cc, tempfile
    v = pathlib.Path(tempfile.mkdtemp()) / '2099-01-01-x'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    real, out = bc.run, []; bc.run = lambda *a, **k: ([dict(para=1, bg='x', zlow=1.0, need=1.08, cam=(1, 1, 0, 0), kind='paper margin', edge='top')], [], 1)
    try: cc.check_borders(v, lambda l, m: out.append((l, m)))
    finally: bc.run = real; import shutil; shutil.rmtree(v.parent)
    assert any(l == 'FAIL' and 'BORDER' in m for l, m in out), out
    assert 'check_borders(v, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text().split('def main(')[1], 'contract_check main() runs check_borders'
    print('test_border_check: PASS')


if __name__ == '__main__':
    main()
