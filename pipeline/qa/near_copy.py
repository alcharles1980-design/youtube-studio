#!/usr/bin/env python3
"""NEARCOPY: R19b, no near-copies among the video's pictures (PILOT_LESSONS 180) (Albert, 20 Dec 2026 21:42 ET). Numbers: channel/imagery_targets.json "r19"."near_copy".

  python3 pipeline/qa/near_copy.py content/<folder> [--quiet]

A perceptual hash of every picture the plan uses (the plain 'paper' page is left out): pHash (32x32 grayscale, 2-D DCT, the low 8x8 against their median) and dHash (9x8 gradient),
both 64 bits, computed with numpy and PIL (the imagehash package is not needed). Hashes are cached by file sha256 in r19.scene.cache_dir (untracked).
  FAIL  two pictures within phash_max_distance (10 of 64 bits) by pHash, or dhash_max_distance (10) by dHash: the message names both files and the times they are first shown
  FAIL  (scene films from 30 Dec 2026) two pictures shown sharp where one, flipped left to right, shows the same picture as the other (SIFT points)
  FAIL  (strict) a picture of the plan whose file is not on this disk, so it could not be fingerprinted (media is on Hugging Face: fetch it from visuals/media_manifest.json first)
A near-copy is a crop, a recolour or the same picture drawn again: Albert wants pictures that look different, not edits of one picture."""
import hashlib, json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

_DCT = {}
MIRROR_SINCE = '2026-12-30'      # folder names sort by date: older videos are not re-judged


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


def sharp_names(video):
    """pictures the film shows sharp at least once: a scene picture with no full-screen graphic over it (a blurred backdrop is not a second showing)."""
    import scene_plan
    return {pathlib.PurePosixPath(str(p.get('file'))).stem for _, _, p, _ in scene_plan.pictures(video) if p.get('layout') in (None, 'photo')}


MIRROR_INLIERS, MIRROR_SHARE = 25, 0.15      # measured 2 Jan 2027 on three films: true pairs 95 and 316 matches (0.53 of the points), every other pair 5 or fewer (0.08 or less)


def flipped_pairs(images):
    """images: {name: path} -> [(a, b, matched points)] where b flipped left to right shows the same things in the same places as a (SIFT points that agree on one shift
    and scale). A hash of the whole picture could not do this: it passed both real pairs of 2 Jan 2027 and failed two unlike pictures of upright bars."""
    import cv2, numpy as np
    sift = cv2.SIFT_create(300); match = cv2.BFMatcher()

    def points(f, flip):
        a = cv2.resize(cv2.imread(str(f), cv2.IMREAD_GRAYSCALE), (480, 270))
        kp, d = sift.detectAndCompute(a[:, ::-1].copy() if flip else a, None)
        return np.float32([k.pt for k in kp]), d
    plain = {n: points(f, False) for n, f in images.items()}; flipped = {n: points(f, True) for n, f in images.items()}
    names = sorted(images); out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            (ka, da), (kb, db) = plain[a], flipped[b]
            if min(len(ka), len(kb)) < MIRROR_INLIERS: continue
            good = [m[0] for m in match.knnMatch(da, db, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
            if len(good) < MIRROR_INLIERS: continue
            cv2.setRNGSeed(1)
            M, inl = cv2.estimateAffinePartial2D(ka[[g.queryIdx for g in good]], kb[[g.trainIdx for g in good]], ransacReprojThreshold=3)
            if M is None or not 0.75 < np.hypot(M[0, 0], M[1, 0]) < 1.33 or abs(np.degrees(np.arctan2(M[1, 0], M[0, 0]))) > 6: continue
            n = int(inl.sum())
            if n >= MIRROR_INLIERS and n >= MIRROR_SHARE * min(len(ka), len(kb)): out.append((a, b, n))
    return out


def mirrored(video):
    """(2 Jan 2027: two mirrored pairs passed this check) scene films only. Needs opencv-python-headless (requirements-tests.txt)."""
    import scene_plan
    if not scene_plan.has(video): return []
    return flipped_pairs({n: f for n in sharp_names(video) if (f := ip.image_path(video, n))})


OK_FILE = 'visuals/screen_selfcheck_ok.yaml'


def reviewed(video):
    """-> {(check, where, text)} the findings read and found fine. An entry needs the exact text and a reason of 15+ characters; none stands for "not measured"."""
    import yaml
    f = pathlib.Path(video) / OK_FILE
    ok = (yaml.safe_load(f.read_text()) or []) if f.is_file() else []
    return {(str(e.get('check')), str(e.get('where')), str(e['text'])) for e in ok if isinstance(e, dict) and e.get('text') and str(e.get('where')) != '-'
            and 'not measured' not in str(e['text']) and len(str(e.get('reason') or '').strip()) >= 15}


def opening_only(video):
    """pictures shown only in an opening Albert approved and pinned: they cannot change without a new yes."""
    import opening_pin, scene_plan
    if opening_pin.gate(video) is None: return set()
    from hookcount import hook_count
    n = hook_count(video); hook, body = set(), set()
    for sc, _, p, _ in scene_plan.pictures(video): (hook if sc['paragraph'] < n else body).add(pathlib.PurePosixPath(str(p.get('file'))).stem)
    return hook - body


def mirrored_findings(video):
    """-> [(level, first picture, message)]: FAIL, or NOTE when both are the pinned opening's, or WARN when reviewed. The one wording both checks use."""
    pairs = mirrored(video)
    if not pairs: return []
    pinned = opening_only(video); fine = reviewed(video); out = []
    for a, b, _ in pairs:
        m = f'{a} and {b} are the same picture, one of them flipped (pictures {sha256_of(ip.image_path(video, a))[:12]} and {sha256_of(ip.image_path(video, b))[:12]}): make one of them again'
        if a in pinned and b in pinned: out.append(('NOTE', a, f'(approved opening) {m}'))
        elif ('mirrored-copy', a, m) in fine: out.append(('WARN', a, f'(reviewed exception) {m}'))
        else: out.append(('FAIL', a, m))
    return out


def run(video, plan=None):
    T = ip.targets(); pl = plan or ip.plan(video); pics = ip.picture_list(pl['steps']); cache = ip.ROOT / T['r19']['scene']['cache_dir']
    hashes = {}
    for p in pics:
        f = ip.image_path(video, p['name'])
        if f:
            try: hashes[p['name']] = hashes_of(f, cache, T['r19']['near_copy']['hash_size'])
            except Exception as e: pl['notes'].append(f'{p["name"]}: could not be read ({type(e).__name__})')
    f, w, i = analyse(pics, hashes, T)
    if pathlib.Path(video).resolve().name >= MIRROR_SINCE:
        try:
            for level, _, m in mirrored_findings(video): (f if level == 'FAIL' else w).append(f'NEARCOPY: {m}' if level == 'FAIL' else f'NEARCOPY: {level} {m}')
        except ImportError: f.append('NEARCOPY: mirrored copies were not compared: pip install opencv-python-headless (requirements-tests.txt)')
    return f, w + [f'NEARCOPY: {n}' for n in pl['notes']], i


def main(argv=None):
    return ip.run_cli('near_copy', run, argv, rule='R19', strict_fn=ip.r19_video)


if __name__ == '__main__': sys.exit(main())

# Holds PILOT_LESSONS PL180 (channel/PILOT_LESSONS.md row 180; rule R19, 20 Dec 2026): this file is that lesson's check.
