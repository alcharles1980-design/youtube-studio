"""Runs INSIDE a Hugging Face GPU job (launched by gpu_images.py / depth_motion.py). Reads /work/in/<TAG>.json:
  {"images": [{"id","prompt","w","h","seed"}...],            # Z-Image-Turbo (Apache-2.0), 9 steps, guidance 0
   "depth":  ["id", ...] and/or "depth_files": ["<repo path of an input picture>", ...]}   # Depth Anything V2 Small (Apache-2.0) depth maps
Outputs (jpg + 8-bit depth png) are tarred and uploaded to dataset REPO at jobs/<TAG>/out.tar.gz (a private dataset). The token comes in as the job secret HF_TOKEN."""
import json, os, tarfile, time
from pathlib import Path
import torch
from huggingface_hub import HfApi, hf_hub_download

REPO, TAG = os.environ['REPO'], os.environ['TAG']
SPEC = json.loads(Path(f'/work/in/{TAG}.json').read_text()); OUT = Path('/work/out'); (OUT / 'img').mkdir(parents=True, exist_ok=True); (OUT / 'depth').mkdir(exist_ok=True)
T0 = time.time(); api = HfApi()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)

if SPEC.get('images'):
    from diffusers import ZImagePipeline
    pipe = ZImagePipeline.from_pretrained('Tongyi-MAI/Z-Image-Turbo', torch_dtype=torch.bfloat16, low_cpu_mem_usage=False).to('cuda'); log('Z-Image loaded')
    for it in SPEC['images']:
        im = pipe(prompt=it['prompt'], height=it['h'], width=it['w'], num_inference_steps=9, guidance_scale=0.0, generator=torch.Generator('cuda').manual_seed(it['seed'])).images[0]
        im.save(OUT / 'img' / f"{it['id']}.jpg", quality=93); log('image', it['id'])
    del pipe; torch.cuda.empty_cache()
todo = [(i, OUT / 'img' / f'{i}.jpg') for i in SPEC.get('depth', [])]
for rp in SPEC.get('depth_files', []):
    todo.append((Path(rp).stem, Path(hf_hub_download(REPO, rp, repo_type='dataset', local_dir='/work/dl'))))
if todo:
    from transformers import pipeline
    from PIL import Image
    import numpy as np
    dp = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device=(0 if torch.cuda.is_available() else -1)); log('depth model loaded')
    for i, f in todo:
        d = np.array(dp(Image.open(f).convert('RGB'))['depth'].convert('L'), dtype='float32')
        lo, hi = np.percentile(d, 1), np.percentile(d, 99); d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)     # 1 = near
        Image.fromarray((d * 255).astype('uint8')).save(OUT / 'depth' / f'{i}.png'); log('depth', i)
tar = Path('/work/out.tar.gz')
with tarfile.open(tar, 'w:gz') as t: t.add(OUT, arcname='out')
api.upload_file(path_or_fileobj=str(tar), path_in_repo=f'jobs/{TAG}/out.tar.gz', repo_id=REPO, repo_type='dataset', commit_message=f'{TAG} outputs'); log('uploaded; done')
