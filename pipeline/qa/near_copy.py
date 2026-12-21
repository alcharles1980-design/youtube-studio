#!/usr/bin/env python3
"""NEARCOPY: R19b, no near-copies among the video's pictures (PILOT_LESSONS 180) (Albert, 20 Dec 2026 21:42 ET). Numbers: channel/imagery_targets.json "r19"."near_copy".

  python3 pipeline/qa/near_copy.py content/<folder> [--quiet]

A perceptual hash of every picture the plan uses (the plain 'paper' page is left out): pHash (32x32 grayscale, 2-D DCT, the low 8x8 against their median) and dHash (9x8 gradient),
both 64 bits, computed with numpy and PIL (the imagehash package is not needed). Hashes are cached by file sha256 in r19.scene.cache_dir (untracked).
  FAIL  two pictures within phash_max_distance (10 of 64 bits) by pHash, or dhash_max_distance (10) by dHash: the message names both files and the times they are first shown
  FAIL  (strict) a picture of the plan whose file is not on this disk, so it could not be fingerprinted (media is on Hugging Face: fetch it from visuals/media_manifest.json first)
A near-copy is a crop, a recolour or the same picture drawn again: Albert wants pictures that look different, not edits of one picture."""
import hashlib, json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

_DCT = {}


def _dct_matrix(n):
    if n not in _DCT:
        k = np.arange(n)[:, None]; i = np.arange(n)[None, :]
        m = np.cos(np.pi * (2 * i + 1) * k / (2 * n)) * np.sqrt(2.0 / n); m[0] /= np.sqrt(2.0); _DCT[n] = m
    return _DCT[n]


def _bits(b):
    return int(''.join('1' if x else '0' for x in b.flatten()), 2)


def phash(img, size=8):
    """64-bit DCT perceptual hash of a PIL image."""
    from PIL import Image
    side = size * 4
    a = np.asarray(img.convert('L').resize((side, side), Image.LANCZOS), dtype=np.float64)
    d = _dct_matrix(side); f = d @ a @ d.T; low = f[:size, :size]
    return _bits(low > np.median(low))


def dhash(img, size=8):
    """64-bit gradient hash of a PIL image."""
    from PIL import Image
    a = np.asarray(img.convert('L').resize((size + 1, size), Image.LANCZOS), dtype=np.float64)
    return _bits(a[:, 1:] > a[:, :-1])


def hamming(a, b): return bin(a ^ b).count('1')


def sha256_of(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def hashes_of(path, cache=None, size=8):
    """-> (phash, dhash) of a picture file, read through the sha256 cache when there is one."""
    from PIL import Image
    sha = sha256_of(path); cf = pathlib.Path(cache) / f'{sha}.hash.json' if cache else None
    if cf and cf.exists():
        try:
            d = json.loads(cf.read_text())
            if d.get('size') == size: return d['p'], d['d']
        except ValueError: pass
    with Image.open(path) as im: im.load(); p, d = phash(im, size), dhash(im, size)
    if cf: cf.parent.mkdir(parents=True, exist_ok=True); cf.write_text(json.dumps({'size': size, 'p': p, 'd': d}))
    return p, d


def analyse(pics, hashes, t=None):
    """pics: [{'name','t0','order'}]; hashes: {name: (phash, dhash)} (a picture missing from it was not on disk). -> (fails, warns, info)."""
    T = t or ip.targets(); c = T['r19']['near_copy']; fails, warns = [], []
    have = [p for p in pics if p['name'] in hashes]; missing = [p['name'] for p in pics if p['name'] not in hashes]
    if missing: fails.append(f'NEARCOPY: {len(missing)} of {len(pics)} pictures are not on this disk so they were not fingerprinted (e.g. {", ".join(missing[:3])}); fetch them from visuals/media_manifest.json first')
    if not pics: return fails, ['NEARCOPY: no pictures in the plan to judge'], 'NEARCOPY: nothing to read'
    found = []
    for i, a in enumerate(have):
        pa, da = hashes[a['name']]
        for b in have[i + 1:]:
            pb, db = hashes[b['name']]; dp, dd = hamming(pa, pb), hamming(da, db)
            if dp <= c['phash_max_distance'] or dd <= c['dhash_max_distance']: found.append((min(dp, dd), a, b, dp, dd))
    found.sort(key=lambda x: x[0])
    for _, a, b, dp, dd in found[:8]:
        fails.append(f'NEARCOPY: {a["name"]} (shown at {ip.when(a)}) and {b["name"]} (shown at {ip.when(b)}) are near-copies (pHash distance {dp}, dHash distance {dd} of 64; the limit is {c["phash_max_distance"]} / {c["dhash_max_distance"]})')
    if len(found) > 8: fails.append(f'NEARCOPY: and {len(found) - 8} more near-copy pairs (python3 pipeline/qa/near_copy.py content/<folder>)')
    return fails, warns, f'NEARCOPY: {len(have)} pictures fingerprinted, {len(found)} near-copy pair(s) (limit {c["phash_max_distance"]} / {c["dhash_max_distance"]} of 64)'


def run(video, plan=None):
    T = ip.targets(); pl = plan or ip.plan(video); pics = ip.picture_list(pl['steps']); cache = ip.ROOT / T['r19']['scene']['cache_dir']
    hashes = {}
    for p in pics:
        f = ip.image_path(video, p['name'])
        if f:
            try: hashes[p['name']] = hashes_of(f, cache, T['r19']['near_copy']['hash_size'])
            except Exception as e: pl['notes'].append(f'{p["name"]}: could not be read ({type(e).__name__})')
    f, w, i = analyse(pics, hashes, T)
    return f, w + [f'NEARCOPY: {n}' for n in pl['notes']], i


def main(argv=None):
    return ip.run_cli('near_copy', run, argv, rule='R19', strict_fn=ip.r19_video)


if __name__ == '__main__': sys.exit(main())

# Holds PILOT_LESSONS PL180 (channel/PILOT_LESSONS.md row 180; rule R19, 20 Dec 2026): this file is that lesson's check.
