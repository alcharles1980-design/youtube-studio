#!/usr/bin/env python3
"""One-off for this video (1 Jan 2027): the same-scene check's embeddings made on a Hugging Face CPU job, because `cloud_checks.py pictures` needs the narration and this film has no voice yet.
Same model, revision and steps as pipeline/qa/scene_similarity.py dinov2_embedder; the vectors land in .cache/r19_embeddings/<sha256 of the picture>.npy, which that check reads. Pictures come from the private store (push them first).
  python3 research/tools/embed_scenes.py run      (run it again to adopt or fetch). Inside the job the file runs with no arguments."""
import json, os, pathlib, sys
MODEL, REV = 'facebook/dinov2-small', 'ed25f3a31f01632728cabb09d1542f84ab7b0056'      # Apache-2.0
PIP = 'torch==2.14.1+cpu torchvision==0.29.1+cpu transformers==5.12.0 pillow huggingface_hub --extra-index-url https://download.pytorch.org/whl/cpu'


def job():
    import hashlib, io, numpy as np, torch
    from huggingface_hub import HfApi, snapshot_download
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModel
    repo, tag, folder = os.environ['REPO'], os.environ['TAG'], os.environ['FOLDER']
    fs = sorted((pathlib.Path(snapshot_download(repo, repo_type='dataset', allow_patterns=[folder + '*.jpg'])) / folder).glob('*.jpg')); print(len(fs), 'pictures', flush=True)
    proc = AutoImageProcessor.from_pretrained(MODEL, revision=REV); net = AutoModel.from_pretrained(MODEL, revision=REV).eval(); out = {}
    for i in range(0, len(fs), 16):
        ims = [Image.open(p).convert('RGB') for p in fs[i:i + 16]]
        with torch.no_grad(): h = net(**proc(images=ims, return_tensors='pt')).last_hidden_state[:, 0].numpy()
        out |= {hashlib.sha256(p.read_bytes()).hexdigest(): v.astype('float32') for p, v in zip(fs[i:i + 16], h)}
    b = io.BytesIO(); np.savez(b, **out); HfApi().upload_file(path_or_fileobj=b.getvalue(), path_in_repo=f'jobs/{tag}/embeddings.npz', repo_id=repo, repo_type='dataset'); print('done', len(out), flush=True)


def main():
    me = pathlib.Path(__file__).resolve(); video = me.parents[2]; root = me.parents[4]
    for d in ('pipeline', 'pipeline/imagery'): sys.path.insert(0, str(root / d))
    import _hfjob as hj, paidjob, numpy as np
    from huggingface_hub import get_token
    files = [f for f in json.loads((video / 'visuals/media_manifest.json').read_text())['files'] if '/backgrounds/' in f['path']]; folder = files[0]['hf_path'].rsplit('/', 1)[0] + '/'
    def create(tag, labels):
        cmd = ['bash', '-c', f'pip install -q {PIP} && hf download "$REPO" jobs/{tag}/job.py --repo-type dataset --local-dir /work && python /work/jobs/{tag}/job.py']
        return hj.api.run_job(image='python:3.12', command=cmd, flavor='cpu-upgrade', env={'REPO': hj.REPO, 'TAG': tag, 'FOLDER': folder}, secrets={'HF_TOKEN': get_token()}, timeout=1800, labels=labels)
    with hj.launch_lock(f'embeddings {video.name}'):
        rec = paidjob.start(hj.api, kind='embed', video=video.name, key=paidjob.key_of('embed', video.name, REV, [f['sha256'] for f in files]), items=['embeddings'], flavor='cpu-upgrade', price_h=hj.PRICE_PER_MIN['cpu-upgrade'] * 60, timeout=1800, est=0.005,
                            what=f'{len(files)} picture embeddings, DINOv2 small (Apache-2.0)', branch=paidjob.branch_of(video), approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', create=create,
                            prepare=lambda tag: hj.api.upload_file(path_or_fileobj=str(me), path_in_repo=f'jobs/{tag}/job.py', repo_id=hj.REPO, repo_type='dataset'))
    print('job', rec['tag'], rec['job_id'], flush=True); hj.wait(rec['job_id'], limit=520)
    with paidjob.locked():
        rec = paidjob.refresh(hj.api, paidjob.find(tag=rec['tag'])); print(rec['stage'], rec.get('actual_usd'))
        if rec['stage'] != 'COMPLETED': return 1
        z = np.load(hj.hf_hub_download(hj.REPO, f"jobs/{rec['tag']}/embeddings.npz", repo_type='dataset')); c = root / '.cache/r19_embeddings'; c.mkdir(parents=True, exist_ok=True)
        for k in z.files: np.save(c / f'{k}.npy', z[k])
        if rec['state'] == 'open': paidjob.done(rec, True)
    print(len(z.files), 'vectors in', c); return 0


if __name__ == '__main__': sys.exit(job() if len(sys.argv) == 1 else main())
