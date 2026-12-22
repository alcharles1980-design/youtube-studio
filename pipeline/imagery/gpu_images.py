#!/usr/bin/env python3
"""gpu_images.py: unique pictures for a video, batch-made on a Hugging Face GPU (R18a, R18g; Albert, 20 Dec 2026).

  python3 pipeline/imagery/gpu_images.py plan  content/<folder> [--paras 45-53] [--jobs 2]       prompts, counts, worst and expected cost; launches nothing
  python3 pipeline/imagery/gpu_images.py run   content/<folder> [--paras 45-53] [--jobs 2] [--flavor a100-large] [--timeout 1200]
  python3 pipeline/imagery/gpu_images.py fetch content/<folder> TAG[,TAG...]                    (when a run was interrupted)

Input: visuals/image_notes.yaml: `images: {id: {p: paragraph, note: "what the picture shows", w, h, kind?}}` = the script's picture notes, one per unique picture.
The prompt of each is the HOUSE STYLE (the same words as visuals/background_prompts.py STYLE: storybook editorial illustration, ink outlines, flat warm watercolour, no lettering) + the note.
Pictures are made with Z-Image-Turbo (Apache-2.0) on a100-large in N parallel jobs (never L4: long waits) and land in visuals/backgrounds/<id>.jpg (id = the file name = the name the spec uses),
with their depth maps (Depth Anything V2 Small, Apache-2.0) in visuals/depth/<id>.png (same job; see depth_motion.py). It appends the model, licence and cost to visuals/jobs.yaml and sessions/costs.csv
(an ESTIMATE row before each job, the ACTUAL row after). Refuses above the run limit ($3, imagery_targets.json spend.max_run_usd) by worst case."""
import csv, hashlib, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock
import imagery_plan as ip
import _hfjob as hj
import jobids
sys.path.insert(0, str(ROOT / 'pipeline/render'))
from cloud_render import branch_of

STYLE = ("Storybook editorial illustration, ink outlines with flat warm watercolour, newspaper-cartoon style, full-bleed "
         "16:9 frame. No text, no letters, no words, no signs, no logos. ")
GUARD = " No people. Nothing drawn with lettering or numbers. Rockets, if any: smooth plain cylinders, no windows, no fins unless stated."


def prompt(it): return STYLE + it['note'].strip() + GUARD


def seed(i): return int(hashlib.md5(i.encode()).hexdigest()[:6], 16)


def paras(a):
    s = a.split('-') if a else None
    return (int(s[0]), int(s[-1])) if s else (0, 10 ** 6)


def todo(video, rng):
    d = ip.load_yaml(pathlib.Path(video) / 'visuals/image_notes.yaml') or {}
    bg = pathlib.Path(video) / 'visuals/backgrounds'
    return [dict(id=i, prompt=prompt(v), w=v.get('w', 1344), h=v.get('h', 768), seed=seed(i)) for i, v in d.get('images', {}).items()
            if rng[0] <= v.get('p', 0) <= rng[1] and not (bg / f'{i}.jpg').exists()]


def costs_row(what, video, est=None, actual=None):
    """One row of sessions/costs.csv for `video`: the branch in use (cloud_render.branch_of) and the video's folder name in `what`, so spend(video=) finds it on any branch."""
    what = f'{what} [{pathlib.Path(video).resolve().name}]'; branch = branch_of(video)
    f = ROOT / 'sessions/costs.csv'
    with f.open('a', newline='') as fh: csv.writer(fh).writerow([clock.now().astimezone(__import__('datetime').timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), branch, 'youtube-studio', 'huggingface', what, est if est is not None else '', actual if actual is not None else '', 'agent within the $3 run limit (Albert 19 Dec 2026)'])


def jobs_yaml_add(video, row):
    import yaml
    f = pathlib.Path(video) / 'visuals/jobs.yaml'; d = ip.load_yaml(f) or {}; d.setdefault('jobs', []).append(row); f.write_text(yaml.safe_dump(d, sort_keys=False))


def main(a):
    if len(a) < 2 or a[0] not in ('plan', 'run', 'fetch'): sys.exit(__doc__)
    flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    video = pathlib.Path(a[1]).resolve(); rng = paras(flag('--paras')); n = int(flag('--jobs', 2)); flavor = flag('--flavor', 'a100-large'); timeout = int(flag('--timeout', 1200))
    work = hj.api and video / 'visuals'
    items = todo(video, rng); cap = ip.targets()['spend']['max_run_usd']
    worst = hj.worst_cost(flavor, timeout) * n if items else 0.0; est = round(n * (6 + len(items) / n * 0.1) * hj.PRICE_PER_MIN[flavor], 2) if items else 0.0
    print(f'{len(items)} pictures to make, {n} job(s) on {flavor}: expected about ${est}, worst case ${worst} (timeout {timeout}s each; run limit ${cap:g})')
    if a[0] == 'plan':
        for it in items[:3]: print(' ', it['id'], '|', it['prompt'][:140])
        return 0
    if a[0] == 'run':
        if worst > cap: sys.exit(f'REFUSED: worst case ${worst} is over the ${cap:g} run limit; lower --jobs or --timeout')
        if not items: print('nothing to make'); return 0
        chunks = [items[k::n] for k in range(n)]; jobs = []
        for k, ch in enumerate(chunks):
            tag = jobids.new_tag(video.name[11:] or video.name, f'img{k}'); costs_row(f'{tag} ESTIMATE (image + depth batch, {len(ch)} pictures, {flavor}, Z-Image-Turbo + Depth Anything V2 Small; worst ${hj.worst_cost(flavor, timeout)})', video, est=round(est / n, 2))
            jid = hj.launch(tag, {'images': ch, 'depth': [c['id'] for c in ch if c['id'] not in ('p48map',)]}, flavor, timeout); jobs.append((tag, jid, len(ch))); print('launched', tag, jid)
        tags = []
        for tag, jid, cnt in jobs:
            st = hj.wait(jid); stage, mins = hj.minutes(jid); print(tag, st, mins, 'min')
            usd = round((mins or timeout / 60) * hj.PRICE_PER_MIN[flavor], 2)
            costs_row(f'{tag} ACTUAL ({st}, {mins} min, job {jid})', video, actual=usd)
            jobs_yaml_add(video, dict(id=tag, kind='image', model='Z-Image-Turbo', hardware=flavor, est_usd=round(est / n, 2), actual_usd=usd, note=f'{cnt} pictures + depth (Depth Anything V2 Small), job {jid}'))
            if st == 'COMPLETED': tags.append(tag)
        a = ['fetch', a[1], ','.join(tags)]
    if a[0] == 'fetch':
        import shutil
        for tag in filter(None, a[2].split(',')):      # every job failed: nothing to fetch
            out = hj.fetch(tag, ROOT / 'WORK' / f'gpu_{tag}')
            for f in (out / 'img').glob('*.jpg'): shutil.copy(f, video / 'visuals/backgrounds' / f.name)
            (video / 'visuals/depth').mkdir(exist_ok=True)
            for f in (out / 'depth').glob('*.png'): shutil.copy(f, video / 'visuals/depth' / f.name)
            shutil.rmtree(ROOT / 'WORK' / f'gpu_{tag}', ignore_errors=True); print('fetched', tag)
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
