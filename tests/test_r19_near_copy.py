"""R19b near_copy: perceptual-hash near-copies fail, different pictures pass (pytest). Tiny 64 px fixtures. Holds PILOT_LESSONS PL180."""
import pathlib, sys, json
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))
import near_copy as nc, imagery_plan as ip


def pic(seed, size=64):
    r = np.random.RandomState(seed); a = r.randint(0, 255, (8, 8)).astype(np.uint8)
    return Image.fromarray(a).resize((size, size), Image.NEAREST).convert('RGB')


def test_hash_basics():
    a = pic(1); assert nc.hamming(nc.phash(a), nc.phash(a)) == 0
    b = a.point(lambda x: min(255, x + 12))                      # a brightness edit
    assert nc.hamming(nc.phash(a), nc.phash(b)) <= 6 and nc.hamming(nc.dhash(a), nc.dhash(b)) <= 6
    assert nc.hamming(nc.phash(pic(1)), nc.phash(pic(2))) > 10


def folder(tmp, imgs, name='2099-01-01-t'):
    v = tmp / name; (v / 'visuals/backgrounds').mkdir(parents=True)
    steps = []
    for k, (n, im) in enumerate(imgs.items()):
        im.save(v / f'visuals/backgrounds/{n}.png'); steps.append({'p': 0, 'j': k, 't0': 3.0 * k, 'dur': 3.0, 'images': [n]})
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps})); return v


def test_different_pictures_pass(tmp_path):
    v = folder(tmp_path, {f'im{k}': pic(k + 10) for k in range(5)})
    f, w, i = nc.run(v)
    assert not f, f


def test_near_copy_fails_naming_both_files_and_times(tmp_path):
    base = pic(5); v = folder(tmp_path, {'a': pic(20), 'b': base, 'c': pic(21), 'd': base.point(lambda x: min(255, x + 10))})
    f, _, _ = nc.run(v)
    assert len(f) == 1 and 'b (shown at 3.0 s)' in f[0] and 'd (shown at 9.0 s)' in f[0], f


def test_exact_duplicate_under_two_names_fails(tmp_path):
    base = pic(7); f, _, _ = nc.run(folder(tmp_path, {'x': base, 'y': base.copy()}))
    assert any('distance 0' in m for m in f)


def test_missing_files_fail_in_strict_only(tmp_path):
    v = tmp_path / '2099-01-01-m'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': [{'p': 0, 'j': 0, 't0': 0, 'dur': 3, 'images': ['ghost']}]}))
    assert any('not on this disk' in m for m in nc.run(v)[0]) and nc.main([str(v), '--quiet']) == 1
    old = tmp_path / '2026-12-14-m'; (old / 'visuals').mkdir(parents=True); (old / 'visuals/imagery_plan.json').write_text((v / 'visuals/imagery_plan.json').read_text())
    assert nc.main([str(old), '--quiet']) == 0                  # older video: WARN only


def test_cache_by_sha(tmp_path):
    p = tmp_path / 'a.png'; pic(3).save(p); c = tmp_path / 'cache'
    h1 = nc.hashes_of(p, c); assert len(list(c.glob('*.hash.json'))) == 1 and nc.hashes_of(p, c) == h1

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

