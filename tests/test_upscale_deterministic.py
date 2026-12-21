"""Two builds of the same pictures give identical WORK/bg bytes (PILOT_LESSONS 204): a content key is only worth anything if the upscale is deterministic, archive pictures included."""
import hashlib, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
from paths import prep_backgrounds

def test_two_builds_identical():
    from PIL import Image
    import numpy as np
    v = pathlib.Path(tempfile.mkdtemp()); (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'visuals/archive').mkdir(); rng = np.random.default_rng(1)
    Image.fromarray((rng.random((600, 1000, 3)) * 255).astype('uint8')).save(v / 'visuals/backgrounds/a.jpg')
    Image.fromarray((rng.random((700, 1000, 3)) * 255).astype('uint8')).save(v / 'visuals/archive/b.jpg')
    h = []
    for _ in range(2):
        w = pathlib.Path(tempfile.mkdtemp()); prep_backgrounds(v, w)
        h.append({f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in w.rglob('*') if f.is_file() and not f.name.endswith('.sha')})
    assert h[0] == h[1] and {'a.jpg', 'b.jpg', 'noise.png'} <= set(h[0]), 'the upscale is not deterministic: fix it before any cache or cloud step'

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'upscale deterministic test: all good'); sys.exit(1 if fails else 0)
