"""R19c scene_similarity: fake embeddings only (no model is downloaded here); same-scene pairs, scene-type count and cap (pytest). Holds PILOT_LESSONS PL181."""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))
import scene_similarity as ss, imagery_plan as ip

D = 16


def axis(k, tilt=0.0):
    v = np.zeros(D); v[k % D] = 1.0; v[(k + 1) % D] += tilt; return v


def pics(n, gap=4.0): return [{'name': f'i{k}', 't0': gap * k, 'dur': gap, 'order': k, 'p': 0, 'chapter': 'c'} for k in range(n)]


def emb_types(n, types=14):
    """n pictures spread evenly over 'types' scene types (orthogonal axes plus a tiny per-picture wobble)."""
    r = np.random.RandomState(0); return {f'i{k}': axis(k % types) + 0.02 * r.randn(D) for k in range(n)}


def test_pass_many_distinct_types():
    f, w, i = ss.analyse(pics(28), emb_types(28, 14))
    assert not f, f


def test_same_scene_within_30s_fails():
    e = emb_types(28, 14); e['i1'] = e['i0'] + 0.01                    # i0 and i1: 4 s apart, near-identical
    f, _, _ = ss.analyse(pics(28), e)
    assert any('i0 (shown at 0.0 s) and i1 (shown at 4.0 s)' in x and 'same scene' in x for x in f), f


def test_same_scene_far_apart_is_legal():
    e = emb_types(28, 14); e['i27'] = e['i0'] + 0.01                   # 108 s apart
    f, _, _ = ss.analyse(pics(28), e)
    assert not any('same scene' in x for x in f), f


def test_too_few_types_fails():
    f, _, _ = ss.analyse(pics(28), emb_types(28, 6))
    assert any('scene types in 28 pictures; at least 12' in x for x in f)


def test_one_type_over_15_percent_fails():
    e = emb_types(28, 14)
    for k in range(0, 28, 2): e[f'i{k}'] = axis(0) + 0.02 * np.random.RandomState(k).randn(D)       # half the pictures one type
    f, _, _ = ss.analyse(pics(28, gap=40.0), e)                          # 40 s apart: the 30 s rule is not what fails
    assert any('one scene type fills' in x for x in f), f


def test_missing_embeddings_fail():
    e = emb_types(28, 14); del e['i3']
    assert any('no embedding yet' in x for x in ss.analyse(pics(28), e)[0])


def test_run_with_injected_vectors_never_loads_the_model(tmp_path):
    v = tmp_path / '2099-01-01-t'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': [{'p': 0, 'j': k, 't0': 4.0 * k, 'dur': 4.0, 'images': [f'i{k}']} for k in range(28)]}))
    inj = {k: list(map(float, x)) for k, x in emb_types(28, 14).items()}
    f, w, i = ss.run(v, embeddings=inj)
    assert not f, f
    (tmp_path / 'e.json').write_text(json.dumps(inj)); assert ss.main([str(v), '--quiet', '--embeddings', str(tmp_path / 'e.json')]) == 0
    assert ss.main([str(v), '--quiet']) == 1                             # no vectors and no pictures on disk: strict FAIL, and still no model


def test_cache_by_sha256(tmp_path):
    from PIL import Image
    p = tmp_path / 'a.png'; Image.new('RGB', (8, 8), (1, 2, 3)).save(p); c = tmp_path / 'cache'
    assert ss.cached(p, c) is None; ss.store(p, [1.0, 2.0], c); assert list(ss.cached(p, c)) == [1.0, 2.0]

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

