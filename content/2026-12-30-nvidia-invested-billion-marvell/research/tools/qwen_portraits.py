#!/usr/bin/env python3
"""One-off for this video (31 Dec 2026): paints portrait candidates with Qwen-Image-2512 (Apache-2.0), a full 50-step text-to-image model, because Z-Image-Turbo averaged the faces.
Words in, painting out: no photo goes in, no adapter, no tuning on a person. Money, launch-once and run record: pipeline/paidjob.py. Prompts: visuals/image_notes.yaml through gpu_images.prompt().
  python3 research/tools/qwen_portraits.py run --seeds 6 --timeout 1800 mv_p26_07 mv_p16_04 ...    candidates land in WORK/qwen_portraits/<id>__sN.jpg (never in the film's folders)
  add --plan to see the numbers only. Run the same command again to adopt or fetch a job that is out. Inside the job the same file is run with no arguments."""
import json, os, pathlib, sys, time
MODEL, REV = 'Qwen/Qwen-Image-2512', '25468b98e3276ca6700de15c6628e51b7de54a26'
STEPS, CFG, W, H = 50, 4.0, 1664, 928      # the model card's own settings for 16:9
NEG = '低分辨率，低画质，肢体畸形，手指畸形，画面过饱和，蜡像感，人脸无细节，过度光滑，画面具有AI感。构图混乱。文字模糊，扭曲。 text, lettering, signature, watermark'


def job():
    import tarfile, torch
    from diffusers import DiffusionPipeline
    from huggingface_hub import HfApi
    repo, tag = os.environ['REPO'], os.environ['TAG']; spec = json.loads(pathlib.Path(f'/work/in/{tag}.json').read_text()); t0 = time.time()
    out = pathlib.Path('/work/out/img'); out.mkdir(parents=True)
    pipe = DiffusionPipeline.from_pretrained(MODEL, revision=REV, torch_dtype=torch.bfloat16).to('cuda'); print('loaded', round(time.time() - t0), 's', flush=True)
    last = 0
    for it in spec['images']:
        if time.time() - t0 + last * 1.2 + 150 > spec['stop_after']: print('out of time before', it['id'], flush=True); break
        t = time.time()
        pipe(prompt=it['prompt'], negative_prompt=NEG, width=W, height=H, num_inference_steps=STEPS, true_cfg_scale=CFG, generator=torch.Generator('cuda').manual_seed(it['seed'])).images[0].save(out / f"{it['id']}.jpg", quality=94)
        last = time.time() - t; print(it['id'], round(last), 's', flush=True)
    with tarfile.open('/work/out.tar.gz', 'w:gz') as f: f.add('/work/out', arcname='out')
    HfApi().upload_file(path_or_fileobj='/work/out.tar.gz', path_in_repo=f'jobs/{tag}/out.tar.gz', repo_id=repo, repo_type='dataset', commit_message=f'{tag} outputs')


def main(a):
    me = pathlib.Path(__file__).resolve(); video = me.parents[2]; root = me.parents[4]
    for d in ('pipeline', 'pipeline/imagery', 'scripts'): sys.path.insert(0, str(root / d))
    import _hfjob as hj, gpu_images as gi, imagery_plan as ip, paidjob, shutil
    flag = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    seeds, timeout, flavor = flag('--seeds', 6), flag('--timeout', 1800), 'a100-large'; ids = [x for x in a if x.startswith('mv_p')]
    notes = ip.load_yaml(video / 'visuals/image_notes.yaml')['images']; style = gi.style_of(video)
    items = [dict(id=f'{i}__s{k}', prompt=gi.prompt(notes[i], style), seed=gi.seed(f'qwen {i} {k}')) for k in range(1, seeds + 1) for i in ids]
    spec = dict(images=items, stop_after=timeout - 120); est = round((5 + 0.85 * len(items)) * hj.PRICE_PER_MIN[flavor], 2)
    print(f'{len(items)} candidates, about ${est}, worst case ${hj.worst_cost(flavor, timeout)}'); print(items[0]['prompt'])
    if '--plan' in a: return 0
    def upload(tag):
        for data, rp in ((me.read_bytes(), f'jobs/{tag}/gpu_job.py'), (json.dumps(spec).encode(), f'jobs/{tag}/in/{tag}.json')): hj.api.upload_file(path_or_fileobj=data, path_in_repo=rp, repo_id=hj.REPO, repo_type='dataset')
    with hj.launch_lock(f'portraits {video.name}'):
        rec = paidjob.start(hj.api, kind='portrait', video=video.name, key=paidjob.key_of('portrait', video.name, flavor, spec, MODEL, REV), items=[i['id'] for i in items], flavor=flavor, price_h=gi.price_h(flavor), timeout=timeout, est=est,
                            what=f'{len(items)} portrait candidates, Qwen-Image-2512 (Apache-2.0)', branch=paidjob.branch_of(video), approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', prepare=upload, create=lambda tag, labels: hj.create(tag, labels, flavor, timeout))
    print('job', rec['tag'], rec['job_id'], flush=True); hj.wait(rec['job_id'], limit=2400)
    with paidjob.locked():
        rec = paidjob.refresh(hj.api, paidjob.find(tag=rec['tag']))
        if rec['stage'] not in paidjob.TERMINAL: print('still running: run the same command again'); return 3
        ok = rec['stage'] == 'COMPLETED'
        if ok:
            out = hj.fetch(rec['tag'], root / 'WORK' / f"gpu_{rec['tag']}"); dest = root / 'WORK/qwen_portraits'; dest.mkdir(parents=True, exist_ok=True)
            for f in (out / 'img').glob('*.jpg'): shutil.copy(f, dest / f.name)
            if rec['state'] == 'open': paidjob.done(rec, True)
        gi.jobs_yaml_add(video, dict(id=rec['tag'], kind='image', model='Qwen-Image-2512', licence='Apache-2.0', revision=REV, hardware=flavor, est_usd=rec['est'], actual_usd=rec['actual_usd'], note=f"{len(items)} portrait candidates, 50 steps, guidance 4, job {rec['job_id']}, {rec['stage']}"))
    print(rec['stage'], rec.get('minutes'), 'min, $', rec['actual_usd']); return 0 if ok else 1


if __name__ == '__main__': sys.exit(job() if len(sys.argv) == 1 else main(sys.argv[1:]))
