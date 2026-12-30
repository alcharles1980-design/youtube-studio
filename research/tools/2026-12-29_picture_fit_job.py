"""The one measurement behind pipeline/qa/picture_fit.py (docs/PICTURE_FIT.md), run INSIDE a Hugging Face CPU job: python job.py, env REPO, TAG, HF_TOKEN.
Reads jobs/<TAG>/{spec.json, pic_common.py, note_match.py} of the private dataset; writes jobs/<TAG>/result.json. Launch: 2026-12-29_picture_fit_launch.py.
(The run of 29 Dec kept the three functions below in a module pipeline/qa/picture_fit.py; the words check did not separate good from bad, so the module was dropped and they live here.)"""
import json, os, pathlib, sys, time
from huggingface_hub import HfApi, hf_hub_download
REPO, TAG = os.environ['REPO'], os.environ['TAG']; T0 = time.time()
def log(*a): print(f'[{time.time() - T0:7.1f}s]', *a, flush=True)
here = pathlib.Path('/work/pipeline/qa'); here.mkdir(parents=True, exist_ok=True)
for n in ('spec.json', 'pic_common.py', 'note_match.py'):
    (here / n).write_bytes(pathlib.Path(hf_hub_download(REPO, f'jobs/{TAG}/{n}', repo_type='dataset', local_dir='/work/dl')).read_bytes())
sys.path.insert(0, str(here))
import numpy as np, torch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import note_match as nm
TEXT_REPO, TEXT_REV = 'google/siglip2-so400m-patch14-384', 'e8e487298228002f3d8a82e0cd5c8ea9c567f57f'      # Apache-2.0


def shares(sim, own):
    """sim: (pictures x texts) scores; own[i] = the column of picture i's own text -> per picture the share of the OTHER texts that fit better (0 = best)"""
    return [sum(1 for j, v in enumerate(sim[i]) if j != k and v > sim[i][k]) / (len(sim[i]) - 1) for i, k in enumerate(own)]


def fit_scores(V, txt, rows, passages):
    """the words said over a picture against the words of every OTHER passage -> {name: {share, cosine}}"""
    keys = sorted(passages, key=str); said = sorted({r['words'] for r in rows}); vt = np.asarray(txt([passages[k] for k in keys] + said)); P, W = vt[:len(keys)], vt[len(keys):]
    out = {}
    for i, r in enumerate(rows):
        if r['para'] not in keys: continue
        k = keys.index(r['para']); own = float(V[i] @ W[said.index(r['words'])]); col = [float(V[i] @ p) for n, p in enumerate(P) if n != k]
        out[r['name']] = dict(share=round(sum(c > own for c in col) / len(col), 3), cosine=round(own, 4))
    return out


def siglip_embedders():
    from transformers import AutoModel, AutoProcessor
    model = AutoModel.from_pretrained(TEXT_REPO, revision=TEXT_REV, torch_dtype=torch.float32).eval(); proc = AutoProcessor.from_pretrained(TEXT_REPO, revision=TEXT_REV)
    unit = lambda x: (x / x.norm(dim=-1, keepdim=True)).numpy(); tensor = lambda o: o if hasattr(o, 'norm') else o.pooler_output
    def images(paths):
        out = []
        for i in range(0, len(paths), 8):
            with torch.inference_mode(): out.append(unit(tensor(model.get_image_features(**proc(images=[Image.open(p).convert('RGB') for p in paths[i:i + 8]], return_tensors='pt')))))
        return np.concatenate(out)
    def texts(strings):
        out = []
        for i in range(0, len(strings), 32):
            x = proc(text=[s.lower() for s in strings[i:i + 32]], padding='max_length', max_length=64, truncation=True, return_tensors='pt')
            with torch.inference_mode(): out.append(unit(tensor(model.get_text_features(**x))))
        return np.concatenate(out)
    return images, texts


spec = json.loads((here / 'spec.json').read_text()); items = spec['items']
with ThreadPoolExecutor(8) as ex: files = list(ex.map(lambda x: hf_hub_download(REPO, x['hf'], repo_type='dataset', local_dir='/work/img'), items))
log('pictures', len(files))
passages = {p['para']: p['text'] for p in spec['passages']}; keys = sorted(passages)
notes = [x['note'] or x['id'] for x in items]
out = {x['id']: {} for x in items}
rows = [dict(name=x['id'], file=f, words=x['words'] or passages.get(x['para'], ''), para=x['para']) for x, f in zip(items, files)]
for name, make in (('siglip', siglip_embedders), ('clip', nm.clip_embedders)):
    img, txt = make(); V = np.asarray(img(files)); log(name, 'pictures embedded')
    fit = fit_scores(V, txt, rows, passages)
    N = np.asarray(txt(notes)); sim = V @ N.T; ns = shares(sim.tolist(), list(range(len(items))))
    for n, x in enumerate(items):
        o = out[x['id']]; o[name + '_note_share'] = round(ns[n], 3); o[name + '_note_cos'] = round(float(sim[n, n]), 4)
        if x['id'] in fit: o[name + '_words_share'] = fit[x['id']]['share']; o[name + '_words_cos'] = fit[x['id']]['cosine']
    log(name, 'scored'); del img, txt
from transformers import AutoImageProcessor, AutoModel
M, R = 'facebook/dinov2-small', 'ed25f3a31f01632728cabb09d1542f84ab7b0056'
proc = AutoImageProcessor.from_pretrained(M, revision=R); net = AutoModel.from_pretrained(M, revision=R).eval(); D = []
for i in range(0, len(files), 16):
    with torch.inference_mode(): D.append(net(**proc(images=[Image.open(f).convert('RGB') for f in files[i:i + 16]], return_tensors='pt')).last_hidden_state[:, 0].numpy())
D = np.concatenate(D); D /= np.linalg.norm(D, axis=1, keepdims=True); log('dino done')
(pathlib.Path('/work/result.json')).write_text(json.dumps(dict(scores=out, dino={x['id']: [round(float(v), 4) for v in D[n]] for n, x in enumerate(items)})))
HfApi().upload_file(path_or_fileobj='/work/result.json', path_in_repo=f'jobs/{TAG}/result.json', repo_id=REPO, repo_type='dataset'); log('uploaded; done')
