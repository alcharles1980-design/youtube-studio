#!/usr/bin/env python3
"""One-off for this video (1 Jan 2027): ocr_check.py and note_match.py on a Hugging Face CPU job, without the pictures pack, because the pack needs the narration and this film has no voice yet.
Runs the repo's own checks at the pushed HEAD. Reports land in WORK/read_pictures/, the readings in .cache/ (what contract_check reads).   python3 research/tools/read_pictures.py   (again = adopt or fetch)"""
import pathlib, subprocess, sys, tarfile
me = pathlib.Path(__file__).resolve(); video = me.parents[2]; root = me.parents[4]
for d in ('pipeline', 'pipeline/imagery'): sys.path.insert(0, str(root / d))
import _hfjob as hj, paidjob
from huggingface_hub import get_token
sha = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, capture_output=True, text=True, check=True).stdout.strip(); v = f'content/{video.name}'
RUN = f'''set -e
apt-get update -qq && apt-get install -y -qq git tesseract-ocr wamerican >/dev/null
git init -q /r && cd /r && git remote add origin https://github.com/alcharles1980-design/youtube-studio && git fetch -q --depth 1 origin {sha} && git checkout -q FETCH_HEAD
pip install -q -r requirements-tests.txt huggingface_hub onnxruntime==1.23.2 tokenizers==0.22.1
python3 pipeline/imagery/media_sync.py fetch {v} >/dev/null 2>&1; mkdir -p /o
set +e; export YS_OCR_WORKERS=8 OMP_THREAD_LIMIT=1
T=$HF_TOKEN; unset HF_TOKEN
python3 pipeline/qa/note_match.py {v} --out /o > /o/note_match.txt 2>&1; tail -5 /o/note_match.txt
python3 pipeline/qa/ocr_check.py {v} --out /o > /o/ocr_check.txt 2>&1; tail -5 /o/ocr_check.txt
tar czf /o.tgz -C / o -C /r .cache/note_match .cache/ocr_pictures
HF_TOKEN=$T hf upload "$REPO" /o.tgz jobs/$TAG/out.tgz --repo-type dataset >/dev/null && echo uploaded
'''


def create(tag, labels):
    return hj.api.run_job(image='python:3.12', command=['bash', '-c', RUN], flavor='cpu-upgrade', env={'REPO': hj.REPO, 'TAG': tag}, secrets={'HF_TOKEN': get_token()}, timeout=3000, labels=labels)


with hj.launch_lock(f'picture readings {video.name}'):
    rec = paidjob.start(hj.api, kind='read', video=video.name, key=paidjob.key_of('read', video.name, sha), items=['readings'], flavor='cpu-upgrade', price_h=hj.PRICE_PER_MIN['cpu-upgrade'] * 60, timeout=3000, est=0.01,
                        what='OCR and note match of the pictures (Tesseract, CLIP ViT-B/32)', branch=paidjob.branch_of(video), approved_by='agent within the $3 run limit (Albert 19 Dec 2026)', create=create)
print('job', rec['tag'], rec['job_id'], flush=True); hj.wait(rec['job_id'], limit=540)
with paidjob.locked():
    rec = paidjob.refresh(hj.api, paidjob.find(tag=rec['tag'])); print(rec['stage'], rec.get('actual_usd'))
    if rec['stage'] != 'COMPLETED': sys.exit(1 if rec['stage'] in paidjob.TERMINAL else 3)
    out = root / 'WORK/read_pictures'; out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(hj.hf_hub_download(hj.REPO, f"jobs/{rec['tag']}/out.tgz", repo_type='dataset')) as t:
        t.extractall(out, filter='data')
    subprocess.run(['cp', '-r', str(out / '.cache') + '/.', str(root / '.cache')], check=True)
    if rec['state'] == 'open': paidjob.done(rec, True)
print('fetched into', out)
