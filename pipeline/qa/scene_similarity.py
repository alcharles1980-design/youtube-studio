#!/usr/bin/env python3
"""SCENES: R19c, pictures of different scenes, not the same scene re-drawn (PILOT_LESSONS 181) (Albert, 20 Dec 2026 21:42 ET). Numbers: channel/imagery_targets.json "r19"."scene".

  python3 pipeline/qa/scene_similarity.py content/<folder> [--quiet] [--embed | --embeddings FILE.json]

Each picture the plan uses (not the plain 'paper' page) is embedded with DINOv2 small (facebook/dinov2-small, Apache-2.0, in channel/models_allowed.yaml): the CLS vector, L2-normalised.
  FAIL  two pictures shown within same_scene_window_s (30 s) of each other with cosine similarity above same_scene_max_cosine (0.85): names both and their times
  FAIL  fewer than min_types (12) scene types, or one type over max_type_share (15%) of the pictures. Types: pictures taken in time order join the first type whose centroid
        cosine is at least type_threshold (0.6), else start a new one (greedy, deterministic)
  FAIL  (strict) pictures with no embedding yet
Embeddings are cached by image sha256 in cache_dir (untracked). THE REAL MODEL RUNS ONLY FROM THIS COMMAND LINE WITH --embed (CPU is enough: about 0.1 s a picture; it can also run in the GPU batch job and
write the same cache). contract_check, precheck and the pictures pack only READ the cache, and tests inject fake vectors: nothing here downloads a model unless --embed is typed.
--embeddings FILE.json  {"<picture name>": [floats]} injects vectors (a test, or the GPU job's output).  Calibration: see "calibration" in the targets file (not yet calibrated on real pictures)."""
import hashlib, json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip
import pic_common as pc


def unit(v):
    v = np.asarray(v, dtype=np.float64); n = np.linalg.norm(v)
    return v / n if n else v


def scene_types(vecs, threshold):
    sums, counts, label = [], [], []
    for v in vecs:
        best, bs = None, -2.0
        for k, s in enumerate(sums):
            c = float(unit(s) @ v)
            if c > bs: best, bs = k, c
        if best is not None and bs >= threshold: sums[best] = sums[best] + v; counts[best] += 1; label.append(best)
        else: sums.append(v.copy()); counts.append(1); label.append(len(sums) - 1)
    return label, counts


def analyse(pics, emb, t=None):
    """pics: [{'name','t0','order'}] in time order; emb: {name: vector} (a picture missing from it has no embedding). -> (fails, warns, info)."""
    T = t or ip.targets(); c = T['r19']['scene']; fails, warns = [], []
    if not pics: return fails, ['SCENES: no pictures in the plan to judge'], 'SCENES: nothing to read'
    have = [p for p in pics if p['name'] in emb]; missing = [p['name'] for p in pics if p['name'] not in emb]
    if missing: fails.append(f'SCENES: {len(missing)} of {len(pics)} pictures have no embedding yet (e.g. {", ".join(missing[:3])}); run python3 pipeline/qa/scene_similarity.py content/<folder> --embed (CPU)')
    if not have: return fails, warns, f'SCENES: 0 of {len(pics)} pictures embedded'
    V = np.stack([unit(emb[p['name']]) for p in have]); S = V @ V.T
    timed = all(p.get('t0') is not None for p in have)
    close = []
    if timed:
        for i in range(len(have)):
            for j in range(i + 1, len(have)):
                if abs(have[i]['t0'] - have[j]['t0']) <= c['same_scene_window_s'] and S[i, j] > c['same_scene_max_cosine']: close.append((float(S[i, j]), have[i], have[j]))
    else: warns.append('SCENES: no step times, so the "same scene within 30 s" rule was not measured')
    close.sort(key=lambda x: -x[0])
    for s, a, b in close[:8]:
        fails.append(f'SCENES: {a["name"]} (shown at {ip.when(a)}) and {b["name"]} (shown at {ip.when(b)}) look like the same scene (cosine {s:.2f}; the most allowed within {c["same_scene_window_s"]:g} s is {c["same_scene_max_cosine"]:g})')
    if len(close) > 8: fails.append(f'SCENES: and {len(close) - 8} more same-scene pairs (python3 pipeline/qa/scene_similarity.py content/<folder>)')
    label, counts = scene_types(list(V), c['type_threshold']); n = len(have)
    if len(counts) < c['min_types']: fails.append(f'SCENES: {len(counts)} scene types in {n} pictures; at least {c["min_types"]} are needed (type = cosine {c["type_threshold"]:g} or more to the type centre)')
    for k, cnt in sorted(enumerate(counts), key=lambda x: -x[1]):
        if cnt / n > c['max_type_share'] + 1e-9:
            ex = [have[i]['name'] for i, l in enumerate(label) if l == k][:3]
            fails.append(f'SCENES: one scene type fills {cnt / n:.0%} of the pictures ({cnt} of {n}, e.g. {", ".join(ex)}; the most allowed is {c["max_type_share"]:.0%})')
    top = max(counts) / n
    return fails, warns, f'SCENES: {n} pictures, {len(counts)} scene types (biggest {top:.0%}), {len(close)} same-scene pair(s) within {c["same_scene_window_s"]:g} s'


# ------------------------------------------------------------ embeddings and their cache
def file_sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def cached(path, cache):
    name = f'{file_sha(path)}.npy'
    for f in (pc.cloud_file('scene_cache', name), None if pc.gating() else pathlib.Path(cache) / name):      # the cloud's embedding first; a gate on a strict video takes no other
        if f and f.exists():
            try: return np.load(f)
            except (OSError, ValueError, EOFError): pass
    return None


def store(path, vec, cache):
    cache = pathlib.Path(cache); cache.mkdir(parents=True, exist_ok=True); f = cache / f'{file_sha(path)}.npy'; t = f.with_suffix('.tmp.npy'); np.save(t, np.asarray(vec, dtype=np.float32)); t.replace(f)


REVISION = 'ed25f3a31f01632728cabb09d1542f84ab7b0056'      # facebook/dinov2-small; the cloud job fetches this one (run_check.py SCENES_REV)


def dinov2_embedder(model='facebook/dinov2-small', revision=REVISION):  # pragma: no cover - the real model; reached only by the command line (--embed)
    """-> embed(paths) -> array (n, d): DINOv2 small CLS vectors on the CPU. Imports torch and transformers here and nowhere else; downloads the model once."""
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModel
    proc = AutoImageProcessor.from_pretrained(model, revision=revision); net = AutoModel.from_pretrained(model, revision=revision).eval()
    def embed(paths, batch=16):
        out = []
        for i in range(0, len(paths), batch):
            ims = [Image.open(p).convert('RGB') for p in paths[i:i + batch]]
            with torch.no_grad(): h = net(**proc(images=ims, return_tensors='pt')).last_hidden_state[:, 0]
            out.append(h.numpy())
        return np.concatenate(out) if out else np.zeros((0, 384))
    return embed


def embeddings_for(video, pics, T, embedder=None, injected=None):
    """-> {name: vector}. Order of trust: injected vectors, the sha256 cache, then (only when an embedder is given) the model, whose results are cached."""
    cache = ip.ROOT / T['r19']['scene']['cache_dir']; emb = {}; todo = []
    for p in pics:
        if injected and p['name'] in injected: emb[p['name']] = np.asarray(injected[p['name']], dtype=np.float64); continue
        f = ip.image_path(video, p['name'])
        if not f: continue
        v = cached(f, cache)
        if v is not None: emb[p['name']] = v.astype(np.float64)
        elif embedder: todo.append((p['name'], f))
    if todo:
        vs = embedder([str(f) for _, f in todo])
        for (n, f), v in zip(todo, vs): store(f, v, cache); emb[n] = np.asarray(v, dtype=np.float64)
    return emb


def run(video, plan=None, embedder=None, embeddings=None):
    T = ip.targets(); pl = plan or ip.plan(video); pics = ip.picture_list(pl['steps'])
    emb = embeddings_for(video, pics, T, embedder, embeddings)
    f, w, i = analyse(pics, emb, T)
    return f, w + [f'SCENES: {n}' for n in pl['notes']], i


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv     # the video folder comes first
    def extra(args, v):
        kw = {}
        if '--embed' in args: kw['embedder'] = dinov2_embedder(ip.targets()['r19']['scene']['model'])
        if '--embeddings' in args: kw['embeddings'] = json.loads(pathlib.Path(args[args.index('--embeddings') + 1]).read_text())
        return kw
    return ip.run_cli('scene_similarity', run, a, rule='R19', strict_fn=ip.r19_video, extra=extra)


if __name__ == '__main__': sys.exit(main())

# Holds PILOT_LESSONS PL181 (channel/PILOT_LESSONS.md row 181; rule R19, 20 Dec 2026): this file is that lesson's check.
