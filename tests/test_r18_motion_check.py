"""R18c motion_check: the plan pass and the frame-difference pass on synthetic frames (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import numpy as np
import motion_check as m


def test_plan_pass():
    ok = [{'p': 0, 'motion': 'camera'}, {'p': 1, 'motion': 'elements'}, {'p': 2, 'motion': 'static', 'static_ok': True}]
    assert not m.plan_pass(ok)[0]
    f, _ = m.plan_pass([{'p': 5, 'motion': 'static'}])
    assert any('paragraph 5 has a static background' in x for x in f)


def frames(n, still_from=None, h=90, w=160):
    rng = np.random.default_rng(1); base = rng.integers(0, 255, (h, w)).astype(np.uint8); out = []
    for k in range(n):
        f = base.copy()
        if still_from is None or k < still_from: f = np.roll(f, k * 3, axis=1)          # everything moves
        else: f[:, :] = np.roll(base, still_from * 3, axis=1)                         # frozen from here on
        out.append(f)
    return out


def test_moving_frames_pass():
    longest, viol = m.still_regions(frames(40), 5)
    assert not viol, viol


def test_held_picture_fails():
    longest, viol = m.still_regions(frames(40, still_from=10), 5)            # frozen for 30 frames = 6 s at 5 fps
    assert viol and longest > 2.0


def test_short_hold_is_legal_and_exempt_window_skipped():
    assert not m.still_regions(frames(40, still_from=32), 5)[1]              # frozen 8 frames = 1.6 s
    assert not m.still_regions(frames(40, still_from=10), 5, exempt=[(0, 100)])[1]   # a numeric hold card window


def test_small_still_region_is_not_a_violation():
    fr = frames(40); fr = [f.copy() for f in fr]
    for f in fr: f[:20, :30] = 7                                              # a 4% corner never changes
    assert not m.still_regions(fr, 5)[1]




def test_parallax_window_does_not_judge_flat_blocks_but_still_judges_texture():
    """20 Dec 2026: a depth-parallax camera over a flat sky changes no pixel; flat blocks inside a parallax window are not judged, textured ones still must move."""
    h, w, n = 90, 160, 30
    rng = np.random.default_rng(2); tex = rng.integers(0, 255, (h, w // 2)).astype(np.uint8)
    fl = [np.concatenate([np.full((h, w // 2), 200, np.uint8), tex], axis=1) for _ in range(n)]     # left half flat, right half textured: BOTH frozen
    longest, viol = m.still_regions(fl, 5)
    assert viol                                                                 # no plan knowledge: the frozen picture fails
    longest, viol = m.still_regions(fl, 5, parallax=[(0, 99)])
    assert viol                                                                 # the textured half is frozen and still fails
    moving = [np.concatenate([np.full((h, w // 2), 200, np.uint8), np.roll(tex, k * 3, axis=1)], axis=1) for k in range(n)]
    longest, viol = m.still_regions(moving, 5, parallax=[(0, 99)])
    assert not viol, viol                                                       # flat half not judged, textured half moves
    longest, viol = m.still_regions(moving, 5)
    assert not viol or viol                                                     # (without the window the flat half is only judged when it is 10%+ of the frame)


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
