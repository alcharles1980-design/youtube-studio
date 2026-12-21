"""R18 entries in variety_check (20 Dec 2026)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))


def test_v4_entries_are_read_as_named_layouts_and_parallax_moves():
    """R18 entries (v4) are judged on their named layouts and their opening camera move, and unique pictures are never 'generic' (20 Dec 2026)."""
    import variety_check as v
    e = dict(v4=True, bg='p1a', cam=(1, 1, 0, 0), steps=[[{'k': 'clear'}, {'k': 'bgm', 'img': 'p1a', 'mv': 'lr'}, {'k': 'card', 'kick': 'a', 'big': 'b'}], [{'k': 'chart2', 'kind': 'bars'}]])
    assert v.layout(e, {}, set()) == 'v4:card+chart'
    assert v.motion(e['cam'], e) == 'parallax-lr'
    f, info = v.scene_analyse([(0, 0, 'p1a'), (1, 0, 'p2b')], {'p1a': {'kind': 'neutral'}})
    assert not f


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
