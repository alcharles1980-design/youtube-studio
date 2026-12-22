#!/usr/bin/env python3
"""gpu_images.py: unique pictures for a video, batch-made on a Hugging Face GPU (R18a, R18g; Albert, 20 Dec 2026).

  python3 pipeline/imagery/gpu_images.py plan  content/<folder> [--paras 45-53] [--jobs 2]       prompts, counts, worst and expected cost; launches nothing
  python3 pipeline/imagery/gpu_images.py run   content/<folder> [--paras 45-53] [--jobs 2] [--flavor a100-large] [--timeout 1200] [--wait 2400] [--approval "box words"] [--again]
        run again after a crash, or while a job is still running (exit 3): it adopts the jobs that are out and never sends their pictures twice.
  python3 pipeline/imagery/gpu_images.py fetch content/<folder> TAG[,TAG...]                    (when a run was interrupted)

Input: visuals/image_notes.yaml: `images: {id: {p: paragraph, note: "what the picture shows", w, h, kind?}}` = the script's picture notes, one per unique picture.
The prompt of each is the HOUSE STYLE (the same words as visuals/background_prompts.py STYLE: storybook editorial illustration, ink outlines, flat warm watercolour, no lettering) + the note.
Pictures are made with Z-Image-Turbo (Apache-2.0) on a100-large in N parallel jobs (never L4: long waits) and land in visuals/backgrounds/<id>.jpg (id = the file name = the name the spec uses),
with their depth maps (Depth Anything V2 Small, Apache-2.0) in visuals/depth/<id>.png (same job; see depth_motion.py). It appends the model, licence and cost to visuals/jobs.yaml and sessions/costs.csv
(an ESTIMATE row before each job, the ACTUAL row after). Refuses above the run limit ($3, imagery_targets.json spend.max_run_usd) by worst case.
Launch, run record, money guard and off switch: pipeline/paidjob.py."""
import hashlib, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(ROOT / 'pipeline'))
import imagery_plan as ip
import _hfjob as hj
import paidjob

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


def jobs_yaml_add(video, row):
    import yaml
    f = pathlib.Path(video) / 'visuals/jobs.yaml'; d = ip.load_yaml(f) or {}; d.setdefault('jobs', []).append(row); f.write_text(yaml.safe_dump(d, sort_keys=False))


def price_h(flavor): return hj.PRICE_PER_MIN[flavor] * 60


def take(video, tag):
    """download one job's results into the video's folders -> number of files"""
    out = hj.fetch(tag, ROOT / 'WORK' / f'gpu_{tag}'); n = 0
    (video / 'visuals/backgrounds').mkdir(parents=True, exist_ok=True); (video / 'visuals/depth').mkdir(exist_ok=True)
    for f in (out / 'img').glob('*.jpg'): shutil.copy(f, video / 'visuals/backgrounds' / f.name); n += 1
    for f in (out / 'depth').glob('*.png'): shutil.copy(f, video / 'visuals/depth' / f.name); n += 1
    shutil.rmtree(ROOT / 'WORK' / f'gpu_{tag}', ignore_errors=True); return n


def collect(video, rec, kind, model, limit):
    """wait for one job, log its ACTUAL, fetch, close. -> True done, False it failed, None still running"""
    if rec['stage'] not in paidjob.TERMINAL: hj.wait(rec['job_id'], limit=limit)
    rec = paidjob.refresh(hj.api, rec)
    if rec['stage'] not in paidjob.TERMINAL: print(f"{rec['tag']}: job {rec['job_id']} is {rec['stage']}: run the same command again (it adopts this job)"); return None
    if rec['stage'] != 'COMPLETED': print(f"{rec['tag']}: job {rec['job_id']} ended {rec['stage']}"); ok = False
    else:
        try: ok = take(video, rec['tag']) > 0
        except Exception as e: print(f"{rec['tag']}: the download failed ({type(e).__name__}): run the same command again"); return None
        paidjob.done(rec, ok, '' if ok else 'the job completed but made no file')
        print('fetched' if ok else 'NOTHING FETCHED', rec['tag'])
    jobs_yaml_add(video, dict(id=rec['tag'], kind=kind, model=model, hardware=rec['flavor'], est_usd=rec['est'], actual_usd=rec['actual_usd'], note=f"{len(rec['items'])} pictures, job {rec['job_id']}, {rec['stage']}"))
    return ok


def pending(video, kind):
    """the open runs of this video, made true (adopted, or closed with $0 when never launched). -> the records still open"""
    return [r for r in (paidjob.resolve(hj.api, r) for r in paidjob.records(kind, video.name)) if r['state'] == 'open']


def main(a):
    if len(a) < 2 or a[0] not in ('plan', 'run', 'fetch'): sys.exit(__doc__)
    flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    video = pathlib.Path(a[1]).resolve(); rng = paras(flag('--paras')); n = int(flag('--jobs', 2)); flavor = flag('--flavor', 'a100-large'); timeout = int(flag('--timeout', 1200))
    model = 'Z-Image-Turbo'
    if a[0] == 'fetch':
        for tag in filter(None, a[2].split(',')):
            rec = paidjob.find(tag=tag)
            if rec and rec['state'] == 'open': collect(video, rec, 'image', model, 0)
            else: print('fetched' if take(video, tag) else 'NOTHING FETCHED', tag)      # a run from before the run records, or a second fetch of a closed one
        return 0
    results = []; out_now = []
    if a[0] == 'run':
        for r in pending(video, 'image'):
            if r['stage'] in paidjob.TERMINAL: results.append(collect(video, r, 'image', model, 0))      # finished while nobody waited: take it before deciding what is missing
            else: out_now.append(r); print(f"adopted: run {r['tag']} is already out with {len(r['items'])} pictures (job {r['job_id']}, {r['stage']})")
    covered = {i for r in paidjob.records('image', video.name) if r['state'] == 'open' for i in r['items']}      # includes a finished run whose download failed: never sent again
    items = [it for it in todo(video, rng) if it['id'] not in covered]; cap = ip.targets()['spend']['max_run_usd']; n = max(1, min(n, len(items)))
    worst = hj.worst_cost(flavor, timeout) * n if items else 0.0; est = round(n * (6 + len(items) / n * 0.1) * hj.PRICE_PER_MIN[flavor], 2) if items else 0.0
    print(f'{len(items)} pictures to make, {n} job(s) on {flavor}: expected about ${est}, worst case ${worst} (timeout {timeout}s each; run limit ${cap:g})')
    if a[0] == 'plan':
        for it in items[:3]: print(' ', it['id'], '|', it['prompt'][:140])
        return 0
    if worst > cap: sys.exit(f'REFUSED: worst case ${worst} is over the ${cap:g} run limit; lower --jobs or --timeout')
    if not items and not out_now and not results: print('nothing to make'); return 0
    if items:
        paidjob.require_on(); paidjob.guard(worst, video.name, flag('--approval', ''))      # the whole batch, before the first job
        for k in range(n):
            ch = items[k::n]; spec = {'images': ch, 'depth': [c['id'] for c in ch if c['id'] not in ('p48map',)]}
            rec = paidjob.start(hj.api, kind='image', video=video.name, key=paidjob.key_of('image', video.name, flavor, spec), items=[c['id'] for c in ch], flavor=flavor, price_h=price_h(flavor), timeout=timeout,
                                est=est / n, what=f'image + depth batch, {len(ch)} pictures, Z-Image-Turbo + Depth Anything V2 Small', branch=paidjob.branch_of(video), approval=flag('--approval', ''), again='--again' in a,
                                approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', prepare=lambda tag: hj.upload(tag, spec), create=lambda tag, labels: hj.create(tag, labels, flavor, timeout))
            out_now.append(rec); print('job out', rec['tag'], rec['job_id'])
    results += [collect(video, r, 'image', model, int(flag('--wait', 2400))) for r in out_now]
    return 3 if None in results else 1 if False in results else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
