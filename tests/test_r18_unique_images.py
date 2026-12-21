"""R18a unique_images: a passing and a failing plan (pytest). Tiny fixtures, no render."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import unique_images as u, imagery_plan as ip


def steps(spec):  # [(p, t0, dur, [images])]
    return [{'p': p, 'j': i, 't0': t0, 'dur': d, 'images': ims} for i, (p, t0, d, ims) in enumerate(spec)]


GOOD = steps([(pp, 24 * pp + 3 * k, 3, [f'i{pp}_{k}']) for pp in (0, 1) for k in range(8)])        # 8 different images a paragraph (R19a raised the target from 4 to 8, 20 Dec 2026)


def test_pass():
    f, w, i = u.analyse(GOOD)
    assert not f and not w, (f, w)


def test_image_used_twice_fails():
    bad = steps([(0, 0, 3, ['a']), (0, 3, 3, ['b']), (0, 6, 3, ['c']), (1, 9, 3, ['a']), (1, 12, 3, ['d']), (1, 15, 3, ['e'])])
    f, _, _ = u.analyse(bad)
    assert any('image a is used in 2 paragraphs' in x for x in f)


def test_paper_is_exempt():
    s = steps([(0, 0, 3, ['paper', 'a']), (1, 3, 3, ['paper', 'b']), (2, 6, 3, ['paper', 'c'])]); s += steps([(0, 9, 3, ['d', 'e'])])
    f, _, _ = u.analyse(s)
    assert not any('paper' in x for x in f)


def test_long_stretch_without_new_background_fails():
    s = steps([(0, 0, 4, ['a', 'b', 'c']), (0, 4, 4, ['c']), (0, 8, 4, ['c'])])
    f, _, _ = u.analyse(s)
    assert any('no new background from' in x for x in f)


def test_few_images_per_paragraph_fail_and_warn():
    two = steps([(0, 0, 3, ['a', 'b']), (1, 3, 3, ['c', 'd'])])
    assert any('distinct images a paragraph' in x for x in u.analyse(two)[0])
    three = steps([(0, 0, 3, ['a', 'b', 'c']), (1, 3, 3, ['d', 'e', 'f'])])
    f, w, _ = u.analyse(three)
    assert not f and any('WARN under' in x for x in w)


def test_cli_strict_and_advisory(tmp_path):
    d = tmp_path / '2099-01-01-t'; (d / 'visuals').mkdir(parents=True)
    (d / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps([(0, 0, 9, ['a']), (1, 9, 9, ['a'])])}))
    assert u.run(d)[0] and ip.run_cli('unique_images', u.run, [str(d), '--quiet']) == 1       # strict (dated after 2026-12-21)
    old = tmp_path / '2026-12-14-old'; (old / 'visuals').mkdir(parents=True); (old / 'visuals/imagery_plan.json').write_text((d / 'visuals/imagery_plan.json').read_text())
    assert ip.run_cli('unique_images', u.run, [str(old), '--quiet']) == 0                     # older videos: WARN only


if __name__ == "__main__":
    # check_repo runs test files as scripts: run every test_ function, giving tmp_path a fresh folder (20 Dec 2026).
    import inspect, pathlib as _pl, tempfile as _tf, traceback as _tb
    _fails = 0
    for _n, _f in sorted(globals().items()):
        if _n.startswith("test_") and callable(_f):
            try:
                if "tmp_path" in inspect.signature(_f).parameters:
                    with _tf.TemporaryDirectory() as _d:
                        _f(tmp_path=_pl.Path(_d))
                else:
                    _f()
            except Exception:
                _fails += 1
                print(f"FAIL {_n}")
                _tb.print_exc()
    print(f"{__file__}: {_fails} failure(s)" if _fails else f"{__file__}: all good")
    raise SystemExit(1 if _fails else 0)
