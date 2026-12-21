"""R18d layout_variety: passing and failing layout lists (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import layout_variety as lv

NAMES = ['card', 'chart', 'map', 'timeline', 'document-zoom', 'split-screen', 'photo-wall', 'quote', 'full-bleed photo', 'clip']


def lay(types, dur=5.0): return [{'p': i, 't0': i * dur, 'dur': dur, 'type': t} for i, t in enumerate(types)]


def test_pass_ten_types_rotating():
    f, w, i = lv.analyse(lay(NAMES * 2))
    assert not f, f


def test_too_few_types_and_share():
    f, _, _ = lv.analyse(lay(['card', 'chart'] * 6))
    assert any('layout types' in x for x in f) and any('card fills 50%' in x for x in f)


def test_run_of_three_fails():
    f, _, _ = lv.analyse(lay(['card', 'card', 'card'] + NAMES[1:] * 2))
    assert any('card runs 3 in a row' in x for x in f)


def test_run_of_two_is_legal():
    f, _, _ = lv.analyse(lay(['card', 'card'] + NAMES[1:] * 2 + NAMES))
    assert not any('in a row' in x for x in f), f


def test_alias_and_unknown():
    f, _, _ = lv.analyse(lay(NAMES[:5] + ['panel:doc', 'scene+quote', 'mystery-layout'] + NAMES))
    assert any('mystery-layout' in x for x in f) and not any('panel:doc' in x for x in f)


def test_screen_time_weighting():
    ls = lay(NAMES * 2); ls[0]['dur'] = 60.0
    assert any('card fills' in x for x in lv.analyse(ls)[0])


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
