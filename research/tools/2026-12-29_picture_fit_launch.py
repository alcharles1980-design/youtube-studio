"""Launch 2026-12-29_picture_fit_job.py once, through pipeline/paidjob.py (the money guard, the run record, the cost rows): python3 <this> spec.json"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'pipeline'))
import paidjob, spend_guard
from huggingface_hub import HfApi, get_token
api = HfApi(); REPO = 'Greattests/youtube-studio-media'; spec = pathlib.Path(sys.argv[1])
send = {'job.py': ROOT / 'research/tools/2026-12-29_picture_fit_job.py', 'spec.json': spec, **{n: ROOT / 'pipeline/qa' / n for n in ('pic_common.py', 'note_match.py')}}
boot = ('pip install -q --extra-index-url https://download.pytorch.org/whl/cpu torch==2.14.1+cpu torchvision==0.29.1+cpu transformers==5.12.0 onnxruntime==1.23.2 tokenizers==0.22.1 huggingface_hub pillow numpy sentencepiece protobuf pyyaml >/dev/null && '
        'python -c "import os; from huggingface_hub import hf_hub_download as g; g(os.environ[\'REPO\'], \'jobs/\'+os.environ[\'TAG\']+\'/job.py\', repo_type=\'dataset\', local_dir=\'/work/boot\')" && python /work/boot/jobs/$TAG/job.py')
def prepare(tag):
    for n, p in send.items(): api.upload_file(path_or_fileobj=str(p), path_in_repo=f'jobs/{tag}/{n}', repo_id=REPO, repo_type='dataset')
def create(tag, labels):
    return api.run_job(image='python:3.12', command=['bash', '-c', boot], flavor='cpu-upgrade', env={'REPO': REPO, 'TAG': tag}, secrets={'HF_TOKEN': get_token()}, timeout=3600, labels=labels)
rec = paidjob.start(api, kind=spend_guard.TEST_KIND, video=spend_guard.TEST_LINE, key=paidjob.key_of('picture-fit-measure', *[p.read_bytes() for p in send.values()]), items=['picture-fit-measure'],
                    flavor='cpu-upgrade', price_h=0.03, timeout=3600, est=0.02, what='picture-fit measurement (SigLIP2, CLIP, DINOv2 on SpaceX pictures)', create=create, prepare=prepare, block_done=True, fetches=False,
                    approved_by='builder within the $0.50 task limit (29 Dec 2026)')
print(rec['tag'], rec['job_id'])
