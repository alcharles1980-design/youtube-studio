"""R18f clips_check: passing and failing clip lists (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import clips_check as c

TAGS = {'liftoff': {'key_moment': True}, 'desk': {}}
OK = {'id': 'c1', 'scene': 'liftoff', 'model': 'Wan 2.2', 'licence': 'Apache-2.0', 'cost_usd': 0.3}


def test_pass():
    assert not c.analyse([OK], TAGS)[0]


def test_more_than_ten():
    f, _, _ = c.analyse([dict(OK, id=f'c{i}') for i in range(11)], TAGS)
    assert any('11 clips' in x for x in f)


def test_scene_not_key_moment():
    assert any('not tagged key_moment' in x for x in c.analyse([dict(OK, scene='desk')], TAGS)[0])


def test_model_licence_cost():
    assert any('not in channel/models_allowed.yaml' in x for x in c.analyse([dict(OK, model='SomeClosedModel')], TAGS)[0])
    assert any('missing cost_usd' in x for x in c.analyse([{k: v for k, v in OK.items() if k != 'cost_usd'}], TAGS)[0])
    assert any('records licence' in x for x in c.analyse([dict(OK, licence='MIT')], TAGS)[0])


def test_no_clips_file_passes(tmp_path):
    (tmp_path / 'visuals').mkdir(); assert c.run(tmp_path)[0] == []


def test_denied_models_named_with_reason():
    for m in ('Depth Anything V2 Large', 'FLUX.2 klein 9B', 'HunyuanVideo', 'LTX', 'SD3.5', 'Depth Pro'):
        f, _, _ = c.analyse([dict(OK, model=m)], TAGS)
        assert any('explicitly DENIED' in x for x in f), m
    assert not c.analyse([dict(OK, model='Wan 2.2 5B')], TAGS)[0] and not c.analyse([dict(OK, model='FLUX.2 klein 4B', licence='Apache-2.0')], TAGS)[0]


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
