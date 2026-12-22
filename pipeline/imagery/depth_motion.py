#!/usr/bin/env python3
"""depth_motion.py: depth maps and parallax layers for still pictures (R18c nothing static; Albert, 20 Dec 2026).

  python3 pipeline/imagery/depth_motion.py depth  content/<folder> [--files visuals/archive/a.jpg ...]   depth maps for pictures that have none, as a Hugging Face job on CPU (cpu-upgrade, cents):
                                                                  Depth Anything V2 Small (Apache-2.0; Base and Large are non-commercial and denied). Pictures made by gpu_images.py already have theirs.
  python3 pipeline/imagery/depth_motion.py layers content/<folder> WORKBG ID [ID ...]                        local: cut each picture into parallax layers in WORKBG (what the engine's page uses)

Layers (`make_layers`): the depth map (1 = near) splits the picture at two depth thresholds into a far plate (the picture with the near and middle parts filled in from their surroundings, so nothing ghosts when they slide),
a middle layer and a near layer (RGBA, soft edges). The page moves the three at different speeds (page_tmpl.html, background mode `bgm`: a slow parallax camera) = the 2.5-D camera move.
Files written: <id>_far.jpg, <id>_mid.webp, <id>_near.webp beside the upscaled <id>.jpg. A picture with no depth map gets one drawn from a vertical gradient (far at the top), marked in <id>.layers.json."""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(ROOT / 'scripts'))
W = 2112


def _blur(a, s):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, s)


def make_layers(img, depth=None, t_mid=0.42, t_near=0.72, feather=5.0):
    """img: PIL RGB (any size) ; depth: PIL L or None. -> (far RGB, mid RGBA, near RGBA, info) all W px wide."""
    from PIL import Image
    im = img.convert('RGB'); k = W / im.width; im = im.resize((W, round(im.height * k)), Image.LANCZOS)
    if depth is None:
        d = np.tile(np.linspace(0, 1, im.height)[:, None], (1, W)).astype('float32'); fake = True
    else:
        d = np.asarray(depth.convert('L').resize(im.size, Image.BICUBIC), dtype='float32') / 255.0; fake = False
    d = _blur(d, 3)
    q1, q2 = np.quantile(d, 0.40), np.quantile(d, 0.75)       # thresholds relative to the picture, so every picture gets three real layers
    q1, q2 = max(q1, t_mid * 0.6), max(q2, q1 + 0.08)
    a = np.asarray(im, dtype='float32')
    def mask(th): return np.clip((_blur((d > th).astype('float32'), feather) - 0.02) / 0.96, 0, 1)
    m_mid, m_near = mask(q1), mask(q2)
    # far plate: fill the masked (non-far) area from the far area's own colours (normalised blur) so a sliding layer leaves no ghost
    keep = (1 - m_mid)[..., None]; mean = (a * keep).sum((0, 1)) / max(keep.sum(), 1)
    from scipy.ndimage import zoom
    f = 8; sm = lambda x: x[::f, ::f]                    # the fill is smooth, so it is worked out at 1/8 size (fast) and scaled back
    a8, k8 = sm(a), sm(keep[..., 0]); fill8 = np.zeros_like(a8); got = np.zeros(k8.shape, bool)
    for sg in (4, 12, 36, 100):                          # widening blurs: a big near object is filled from further out, never left black
        num = _blur(a8 * k8[..., None], (sg, sg, 0)); den = _blur(k8, sg); ok = (den > 0.03) & ~got
        fill8[ok] = num[ok] / den[ok][:, None]; got |= ok
    fill8[~got] = mean
    fill = zoom(fill8, (a.shape[0] / fill8.shape[0], a.shape[1] / fill8.shape[1], 1), order=1)[:a.shape[0], :a.shape[1]]
    far = a * keep + fill * (1 - keep)
    def rgba(m): return Image.fromarray(np.dstack([a, (m * 255)[..., None]]).astype('uint8'), 'RGBA')
    # the middle layer holds everything nearer than q1 (the near layer sits on top of it), so shifts never open a hole
    return Image.fromarray(far.clip(0, 255).astype('uint8')), rgba(m_mid), rgba(m_near), {'fake_depth': fake, 'q': [round(float(q1), 3), round(float(q2), 3)]}


def build(video, outdir, ids):
    """Write the layer files for each id into outdir. Looks for the picture in visuals/backgrounds, visuals/archive; depth in visuals/depth."""
    from PIL import Image
    video = pathlib.Path(video); outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True); done = []
    for i in ids:
        src = next((p for p in (video / 'visuals/backgrounds' / f'{i}.jpg', video / 'visuals/archive' / f'{i}.jpg') if p.exists()), None)
        if not src: continue
        stamp = outdir / f'{i}.layers.json'; dp = video / 'visuals/depth' / f'{i}.png'
        import hashlib; key = [hashlib.sha256(src.read_bytes()).hexdigest(), hashlib.sha256(dp.read_bytes()).hexdigest() if dp.exists() else '', 6]      # content, not sizes (21 Dec 2026, review 14)
        if stamp.exists() and json.loads(stamp.read_text()).get('key') == key: done.append(i); continue
        far, mid, near, info = make_layers(Image.open(src), Image.open(dp) if dp.exists() else None)
        far.save(outdir / f'{i}_far.jpg', quality=90)      # never over <id>.jpg: another use of the picture (bg, wall, split) keeps the plain upscale (review 14)
        mid.save(outdir / f'{i}_mid.webp', quality=88, method=4); near.save(outdir / f'{i}_near.webp', quality=88, method=4)
        stamp.write_text(json.dumps(dict(info, key=key))); done.append(i)
    return done


def depth_job(video, files):
    import _hfjob as hj, jobids
    from gpu_images import costs_row, jobs_yaml_add
    video = pathlib.Path(video).resolve(); tag = jobids.new_tag(video.name[11:] or video.name, 'depth')
    inputs = [(video / f, f'jobs/{tag}/in/{pathlib.Path(f).name}') for f in files]
    costs_row(f'{tag} ESTIMATE (depth maps for {len(files)} archive pictures, cpu-upgrade, Depth Anything V2 Small)', video, est=0.01)
    jid = hj.launch(tag, {'depth_files': [rp for _, rp in inputs]}, 'cpu-upgrade', 900, inputs); st = hj.wait(jid); stage, mins = hj.minutes(jid)
    usd = round((mins or 15) * hj.PRICE_PER_MIN['cpu-upgrade'], 3); costs_row(f'{tag} ACTUAL ({st}, {mins} min, job {jid})', video, actual=usd)
    jobs_yaml_add(video, dict(id=tag, kind='depth', model='Depth Anything V2 Small', hardware='cpu-upgrade', est_usd=0.01, actual_usd=usd, note=f'{len(files)} archive pictures, job {jid}'))
    if st != 'COMPLETED': raise SystemExit(f'depth job {jid} ended {st}')
    out = hj.fetch(tag, ROOT / 'WORK' / f'gpu_{tag}'); (video / 'visuals/depth').mkdir(exist_ok=True)
    import shutil
    for f in (out / 'depth').glob('*.png'): shutil.copy(f, video / 'visuals/depth' / f.name)
    return tag


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'depth':
        files = a[a.index('--files') + 1:] if '--files' in a else [str(p.relative_to(a[1])) for p in pathlib.Path(a[1], 'visuals/archive').glob('*.jpg') if not pathlib.Path(a[1], 'visuals/depth', p.stem + '.png').exists()]
        print('depth job', depth_job(a[1], files)) if files else print('nothing to do')
    elif len(a) >= 4 and a[0] == 'layers': print(build(a[1], a[2], a[3:]))
    else: sys.exit(__doc__)
