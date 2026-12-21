"""depth_motion.build writes all three layers beside the untouched upscale (PILOT_LESSONS 204; review pass 2 N1). Run: python3 tests/test_depth_motion.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
import depth_motion

def test_build_writes_far_mid_near_and_leaves_the_plain_picture():
    from PIL import Image
    import numpy as np
    v = pathlib.Path(tempfile.mkdtemp()); (v / 'visuals/archive').mkdir(parents=True); Image.fromarray((np.random.default_rng(2).random((200, 300, 3)) * 255).astype('uint8')).save(v / 'visuals/archive/pic.jpg')
    out = pathlib.Path(tempfile.mkdtemp()); (out / 'pic.jpg').write_bytes(b'the plain upscale'); done = depth_motion.build(v, out, ['pic'])
    assert done == ['pic'] and all((out / n).exists() and (out / n).stat().st_size > 0 for n in ('pic_far.jpg', 'pic_mid.webp', 'pic_near.webp')), sorted(p.name for p in out.iterdir())
    assert (out / 'pic.jpg').read_bytes() == b'the plain upscale', 'the far plate must never overwrite <id>.jpg'
    import json; assert json.loads((out / 'pic.layers.json').read_text())['key'][2] == 6

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'depth motion test: all good'); sys.exit(1 if fails else 0)
