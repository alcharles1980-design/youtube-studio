#!/usr/bin/env python3
"""depth_motion.py: depth maps and parallax layers for still pictures (R18c nothing static; Albert, 20 Dec 2026).

  python3 pipeline/imagery/depth_motion.py depth  content/<folder> [--wait 2400] [--again] [--approval "box words"] [--files visuals/archive/a.jpg ...]   depth maps for pictures that have none, as a Hugging Face job on CPU (cpu-upgrade, cents):
                                                                  Depth Anything V2 Small (Apache-2.0; Base and Large are non-commercial and denied). Pictures made by gpu_images.py already have theirs.
  python3 pipeline/imagery/depth_motion.py layers content/<folder> WORKBG ID [ID ...]                        local: cut each picture into parallax layers in WORKBG (what the engine's page uses)

Layers (`make_layers`): the depth map (1 = near) splits the picture at two depth thresholds into a far plate (the picture with the near and middle parts filled in from their surroundings, so nothing ghosts when they slide),
a middle layer and a near layer (RGBA, soft edges). The page moves the three at different speeds (page_tmpl.html, background mode `bgm`: a slow parallax camera) = the 2.5-D camera move.
Files written: <id>_far.jpg, <id>_mid.webp, <id>_near.webp beside the upscaled <id>.jpg. A picture with no depth map gets one drawn from a vertical gradient (far at the top), marked in <id>.layers.json."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline'))
W = 2112


def _blur(a, s):
    import numpy as np      # lazy: the launch, guard and off switch must work without numpy (CI has none)
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, s)


def make_layers(img, depth=None, t_mid=0.42, t_near=0.72, feather=5.0):
    import numpy as np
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
        key = [hashlib.sha256(src.read_bytes()).hexdigest(), hashlib.sha256(dp.read_bytes()).hexdigest() if dp.exists() else '', 6]      # content, not sizes (21 Dec 2026, review 14)
        if stamp.exists() and json.loads(stamp.read_text()).get('key') == key: done.append(i); continue
        far, mid, near, info = make_layers(Image.open(src), Image.open(dp) if dp.exists() else None)
        far.save(outdir / f'{i}_far.jpg', quality=90)      # never over <id>.jpg: another use of the picture (bg, wall, split) keeps the plain upscale (review 14)
        mid.save(outdir / f'{i}_mid.webp', quality=88, method=4); near.save(outdir / f'{i}_near.webp', quality=88, method=4)
        stamp.write_text(json.dumps(dict(info, key=key))); done.append(i)
    return done


def depth_job(video, files, wait=2400, again=False, approval=''):
    """-> (tag, exit code): 0 done, 1 failed, 3 still running (call again: the job is adopted). Launch, record, money guard and off switch: pipeline/paidjob.py."""
    import _hfjob as hj, paidjob, gpu_images as gi
    video = pathlib.Path(video).resolve(); kind = 'depth'; model = 'Depth Anything V2 Small'
    results = []; out_now = []; taken = []; names = {pathlib.Path(f).name: f for f in files}; price = hj.PRICE_PER_MIN['cpu-upgrade'] * 60
    def same(on_hub, f):
        """the picture the job was given is, byte for byte, the one here"""
        p = hj.hf_hub_download(hj.REPO, on_hub, repo_type='dataset', local_dir=str(ROOT / 'WORK/depth_in'))
        eq = pathlib.Path(p).read_bytes() == (video / f).read_bytes(); pathlib.Path(p).unlink(missing_ok=True); return eq

    with paidjob.locked():      # from "what is already out" to the launch: no other process moves a run in between
        runs = gi.pending(video, kind, again)
        if not again:
            wanted = {n: f for n, f in names.items() if not any(f in gi.usable(video, kind, r) for r in runs)}
            if wanted: runs += gi.adopt_unrecorded(video, kind, lambda spec: [wanted[pathlib.Path(p).name] for p in spec.get('depth_files', []) if pathlib.Path(p).name in wanted and same(p, wanted[pathlib.Path(p).name])], 'cpu-upgrade', price, 900, 0.01)
        for r in runs:
            if r['state'] != 'open' or r['stage'] in paidjob.TERMINAL: results.append(gi.collect(video, r, kind, model, 0)); taken.append(r)
            else: out_now.append(r)
        covered = {i for r in out_now for i in r['items']} | {i for r in taken for i in gi.usable(video, kind, r)}      # an old map of a changed picture covers nothing
        files = [f for f in files if f not in covered]
        if files:
            spec_of = lambda tag: {'depth_files': [f'jobs/{tag}/in/{pathlib.Path(f).name}' for f in files]}
            sums = [(f, hashlib.sha256((video / f).read_bytes()).hexdigest()) for f in files]
            with hj.launch_lock(f'depth maps {video.name}'):      # Q12: taken before any record or money row
                rec = paidjob.start(hj.api, kind=kind, video=video.name, key=paidjob.key_of(kind, video.name, sums), items=files, flavor='cpu-upgrade', price_h=price, timeout=900, est=0.01,
                                    what=f'depth maps for {len(files)} archive pictures, {model}', branch=paidjob.branch_of(video), again=again, approval=approval, approved_by='agent within the $3 run limit (Albert 19 Dec 2026)',
                                    prepare=lambda tag: hj.upload(tag, spec_of(tag), [(video / f, rp) for f, rp in zip(files, spec_of(tag)['depth_files'])]), create=lambda tag, labels: hj.create(tag, labels, 'cpu-upgrade', 900), sigs=dict(sums))
            out_now.append(rec)
    results += [gi.collect(video, r, kind, model, wait) for r in out_now]
    tags = [r['tag'] for r in taken + out_now]
    return (tags[-1] if tags else None), 3 if None in results else 1 if False in results else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'depth':
        rest = a[:a.index('--files')] if '--files' in a else a
        files = a[a.index('--files') + 1:] if '--files' in a else [str(p.relative_to(a[1])) for p in pathlib.Path(a[1], 'visuals/archive').glob('*.jpg') if not pathlib.Path(a[1], 'visuals/depth', p.stem + '.png').exists()]
        flag = lambda k, d: rest[rest.index(k) + 1] if k in rest else d
        import paidjob
        open_runs = paidjob.records('depth', pathlib.Path(a[1]).resolve().name)
        if not files and not any(r['state'] == 'open' or r.get('fetched_in') not in (None, str(paidjob.ROOT)) for r in open_runs): print('nothing to do'); sys.exit(0)
        tag, rc = depth_job(a[1], sorted(files), int(flag('--wait', 2400)), '--again' in rest, flag('--approval', '')); print('depth job', tag); sys.exit(rc)
    elif len(a) >= 4 and a[0] == 'layers': print(build(a[1], a[2], a[3:]))
    else: sys.exit(__doc__)
