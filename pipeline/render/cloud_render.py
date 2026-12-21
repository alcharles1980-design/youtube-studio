#!/usr/bin/env python3
"""cloud_render.py: film a video's body chunks on Hugging Face CPU Jobs, N jobs in parallel (R18h; Albert, 20 Dec 2026 plan item 6).

  python3 pipeline/render/cloud_render.py plan  content/<folder> WORK [--jobs 4] [--paras 45-53]     which chunks would go to which job (nothing launched)
  python3 pipeline/render/cloud_render.py run   content/<folder> WORK [--jobs 4] [--paras 45-53] [--flavor cpu-upgrade] [--timeout 1800]
  python3 pipeline/render/cloud_render.py smoke                                                      container smoke test (Playwright + Chromium + ffmpeg), under $0.01

WORK must hold the built page (render_video.py ... --stills or build.py makes WORK/page.html + bg/). The paragraphs still to film (chunks.py's own cache keys; a chunk already in WORK/chunks is never sent) are split
over the jobs balanced by frames. Each job (image mcr.microsoft.com/playwright/python:v1.66.1-noble, `pip install playwright==1.66.1`, `apt install ffmpeg`: smoke-tested 20 Dec 2026, job 6b286b481ba84414f2881673)
runs the engine's own shoot.py --range on its chunks and uploads them; they are fetched into WORK/chunks/<key>.mp4 (frame-counted, as chunks.film_chunk does) and the NORMAL local join (render_video.py --chunks / chunks.py render)
finds them cached. The result must equal a local render's checks (R18h): run final_check.py on the joined master and record `final_check: PASS` in visuals/jobs.yaml.
Cost: cpu-upgrade is $0.0005 a minute a job; every job and its estimate go to sessions/costs.csv and visuals/jobs.yaml (spend_check.py). Fonts come from Google Fonts inside the job (needs outbound network)."""
import json, math, pathlib, sys, tarfile, io
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE / 'engine')); sys.path.insert(0, str(ROOT / 'pipeline/imagery')); sys.path.insert(0, str(ROOT / 'scripts'))
FPS = 30
PRICE = 0.0005     # cpu-upgrade, $ per minute (HfApi().list_jobs_hardware(), 20 Dec 2026)

JOB_SH = r'''set -e
pip install -q playwright==1.66.1 pillow numpy huggingface_hub >/dev/null 2>&1
(apt-get update -qq && apt-get install -y -qq ffmpeg) >/dev/null 2>&1
hf download "$REPO" cloud/$TAG/work.tar cloud/$TAG/jobspec.json --repo-type dataset --local-dir /w >/dev/null
cd /w && tar xf cloud/$TAG/work.tar && python - <<'PY'
import json, os, subprocess, sys, pathlib, tarfile
spec = json.load(open('/w/cloud/%s/jobspec.json' % os.environ['TAG'])); k = int(os.environ['JOBK']); out = pathlib.Path('/w/out'); out.mkdir(exist_ok=True)
for c in spec['jobs'][k]:
    f = out / (c['key'] + '.mp4')
    subprocess.run([sys.executable, '/w/work/shoot.py', '/w/work/page.html', str(f), '--range', str(c['a']), str(c['z'])], check=True, cwd='/w/work')
    print('chunk', c['i'], c['n'], 'frames', flush=True)
with tarfile.open('/w/chunks.tar', 'w') as t: t.add(out, arcname='out')
from huggingface_hub import HfApi
HfApi().upload_file(path_or_fileobj='/w/chunks.tar', path_in_repo='cloud/%s/chunks_%d.tar' % (os.environ['TAG'], k), repo_id=os.environ['REPO'], repo_type='dataset')
PY
'''


def split(chunks, n):
    """Balance chunks over n jobs by frames (largest first onto the lightest job). -> list of n lists, each in paragraph order."""
    n = max(1, min(n, len(chunks) or 1)); jobs = [[] for _ in range(n)]; load = [0] * n
    for c in sorted(chunks, key=lambda c: -c['n']):
        k = load.index(min(load)); jobs[k].append(c); load[k] += c['n']
    return [sorted(j, key=lambda c: c['i']) for j in jobs]


def todo(video, work, paras=None):
    import chunks
    plan = chunks.chunk_plan(pathlib.Path(work) / 'page.html', pathlib.Path(video) / 'visuals/backgrounds')
    cache = pathlib.Path(work) / 'chunks'
    keep = [c for c in plan if not (cache / f"{c['key']}.mp4").exists()]
    if paras: keep = [c for c in keep if paras[0] <= c['i'] + HOOK(video) <= paras[1]]
    return plan, keep


def HOOK(video):
    import runpy; return runpy.run_path(str(pathlib.Path(video) / 'visuals/spec.py')).get('HOOK_PARAGRAPHS', 0)


def est_usd(chunks_per_job, fps_per_proc=4.0, setup_min=3.5):
    """A rough estimate: setup plus frames at about `fps_per_proc` frames a second on 8 vCPUs (measure and update)."""
    return round(sum((setup_min + sum(c['n'] for c in j) / fps_per_proc / 60) * PRICE for j in chunks_per_job), 3)


def bundle(work, out, keep_bg):
    work = pathlib.Path(work)
    with tarfile.open(out, 'w') as t:
        t.add(work / 'page.html', 'work/page.html'); t.add(work / 'noise.png', 'work/noise.png'); t.add(HERE / 'engine/shoot.py', 'work/shoot.py')
        for f in (work / 'bg').iterdir():
            if f.is_file() and (keep_bg is None or f.stem.split('_')[0] in keep_bg or f.name.split('.')[0] in keep_bg or f.suffix in ('.sha', '.json')): t.add(f, f'work/bg/{f.name}')
    return out


def smoke():
    import _hfjob as hj
    script = ("pip install -q playwright==1.66.1 >/dev/null 2>&1; python -c \"from playwright.sync_api import sync_playwright as s\nwith s() as p:\n b=p.chromium.launch(); pg=b.new_page(); pg.set_content('<h1>ok</h1>'); print('CHROMIUM_OK'); b.close()\"; "
              "(apt-get update -qq && apt-get install -y -qq ffmpeg) >/dev/null 2>&1; ffmpeg -version | head -1 && echo FFMPEG_OK")
    j = hj.api.run_job(image='mcr.microsoft.com/playwright/python:v1.66.1-noble', command=['bash', '-c', script], flavor='cpu-upgrade', timeout=600); return j.id


def run(video, work, n, paras, flavor, timeout):
    import _hfjob as hj, clock
    from gpu_images import costs_row, jobs_yaml_add
    video, work = pathlib.Path(video).resolve(), pathlib.Path(work).resolve()
    plan, keep = todo(video, work, paras)
    if not keep: print('nothing to film (every chunk is cached)'); return 0
    jobs = split(keep, n); est = est_usd(jobs); worst = round(len(jobs) * timeout / 60 * PRICE, 3)
    stamp = clock.now().strftime('%m%d%H%M'); tag = f'sx4cr{stamp}'
    print(f'{len(keep)} chunks over {len(jobs)} job(s): estimate ${est}, worst case ${worst}')
    used = None
    tar = work / f'{tag}_work.tar'; bundle(work, tar, used)
    api = hj.api; api.create_repo(hj.REPO, repo_type='dataset', private=True, exist_ok=True)
    api.upload_file(path_or_fileobj=str(tar), path_in_repo=f'cloud/{tag}/work.tar', repo_id=hj.REPO, repo_type='dataset'); tar.unlink()
    api.upload_file(path_or_fileobj=json.dumps({'jobs': jobs}).encode(), path_in_repo=f'cloud/{tag}/jobspec.json', repo_id=hj.REPO, repo_type='dataset')
    from huggingface_hub import get_token
    ids = []
    for k, j in enumerate(jobs):
        costs_row(f'{tag}_{k} ESTIMATE (cloud render, {len(j)} chunks, {flavor})', est=round(est / len(jobs), 3))
        job = api.run_job(image='mcr.microsoft.com/playwright/python:v1.66.1-noble', command=['bash', '-c', JOB_SH], flavor=flavor, env={'REPO': hj.REPO, 'TAG': tag, 'JOBK': str(k)}, secrets={'HF_TOKEN': get_token()}, timeout=timeout)
        ids.append(job.id); print('launched', k, job.id)
    import shutil
    from huggingface_hub import hf_hub_download
    cache = work / 'chunks'; cache.mkdir(exist_ok=True); import chunks; bad = 0
    for k, (jid, j) in enumerate(zip(ids, jobs)):
        st = hj.wait(jid, 15, timeout + 300); stage, mins = hj.minutes(jid); usd = round((mins or timeout / 60) * PRICE, 4)
        costs_row(f'{tag}_{k} ACTUAL ({st}, {mins} min, job {jid})', actual=usd)
        jobs_yaml_add(video, dict(id=f'{tag}_{k}', kind='cloud-render', model='', hardware=flavor, est_usd=round(est / len(jobs), 3), actual_usd=usd, final_check='PENDING', note=f'{len(j)} chunks, job {jid}'))
        if st != 'COMPLETED': print('job', jid, st); bad += 1; continue
        p = hf_hub_download(hj.REPO, f'cloud/{tag}/chunks_{k}.tar', repo_type='dataset', local_dir=str(work / '_cloud'))
        tmp = work / f'_cloud/x{k}'; tmp.mkdir(parents=True, exist_ok=True)
        with tarfile.open(p) as t: t.extractall(tmp, filter='data')
        for c in j:
            f = tmp / 'out' / f"{c['key']}.mp4"; have = chunks.nframes(f) if f.exists() else 0
            if have != c['n']: print(f"chunk {c['i']}: {have} frames, expected {c['n']}: not cached"); bad += 1; continue
            shutil.move(str(f), cache / f"{c['key']}.mp4")
    shutil.rmtree(work / '_cloud', ignore_errors=True)
    print(f'{len(keep) - bad} chunks fetched into {cache}; now join them the normal way (render_video.py ... --chunks), run final_check, and record final_check: PASS in visuals/jobs.yaml')
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]; flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a: sys.exit(__doc__)
    if a[0] == 'smoke': print('job', smoke())
    elif a[0] in ('plan', 'run') and len(a) >= 3:
        r = flag('--paras'); paras = (int(r.split('-')[0]), int(r.split('-')[-1])) if r else None; n = int(flag('--jobs', 4))
        if a[0] == 'plan':
            plan, keep = todo(a[1], a[2], paras); jobs = split(keep, n)
            for k, j in enumerate(jobs): print(f'job {k}: chunks {[c["i"] for c in j]} ({sum(c["n"] for c in j)} frames)')
            print(f'{len(keep)} of {len(plan)} chunks to film; estimate ${est_usd(jobs)}')
        else: sys.exit(run(a[1], a[2], n, paras, flag('--flavor', 'cpu-upgrade'), int(flag('--timeout', 1800))))
    else: sys.exit(__doc__)
