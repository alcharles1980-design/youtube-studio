"""Shared launcher for the imagery jobs: upload the spec (and inputs) to the private dataset, run gpu_job.py in a Hugging Face Job, fetch the tar. The token is never printed."""
import json, pathlib, sys, tarfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render/engine'))
import heavylock      # Q12: one heavy job on the machine at a time
from huggingface_hub import HfApi, get_token, hf_hub_download
REPO = 'Greattests/youtube-studio-media'
IMAGE = 'pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime'
SETUP = ('pip install -q -U "brotli>=1.2" huggingface_hub "diffusers==0.43.0" transformers accelerate sentencepiece protobuf pillow "jinja2>=3.1.6" numpy >/dev/null 2>&1')
PRICE_PER_MIN = {'a100-large': 0.041667, 'l40sx1': 0.03, 'a10g-large': 0.025, 'cpu-upgrade': 0.0005}
api = HfApi()


def worst_cost(flavor, timeout_s): return round(PRICE_PER_MIN[flavor] * timeout_s / 60, 2)


def launch(tag, spec, flavor='a100-large', timeout=1200, inputs=()):
    with heavylock.held(f'HF job launch {tag}'): return _launch(tag, spec, flavor, timeout, inputs)


def _launch(tag, spec, flavor, timeout, inputs):
    """spec: dict for gpu_job.py; inputs: [(local path, repo path)]. -> job id."""
    here = pathlib.Path(__file__).resolve().parent
    api.create_repo(REPO, repo_type='dataset', private=True, exist_ok=True)
    api.upload_file(path_or_fileobj=str(here / 'gpu_job.py'), path_in_repo=f'jobs/{tag}/gpu_job.py', repo_id=REPO, repo_type='dataset')
    api.upload_file(path_or_fileobj=json.dumps(spec).encode(), path_in_repo=f'jobs/{tag}/in/{tag}.json', repo_id=REPO, repo_type='dataset')
    for local, rp in inputs: api.upload_file(path_or_fileobj=str(local), path_in_repo=rp, repo_id=REPO, repo_type='dataset')
    cmd = ['bash', '-c', f'{SETUP}; hf download "$REPO" jobs/{tag}/gpu_job.py jobs/{tag}/in/{tag}.json --repo-type dataset --local-dir /work && mkdir -p /work/in && cp /work/jobs/{tag}/in/{tag}.json /work/in/ && cd /work && TAG={tag} python /work/jobs/{tag}/gpu_job.py']
    job = api.run_job(image=IMAGE, command=cmd, flavor=flavor, env={'REPO': REPO, 'TAG': tag}, secrets={'HF_TOKEN': get_token()}, timeout=int(timeout))
    return job.id


def wait(job_id, poll=20, limit=2400):
    t0 = time.time()
    while time.time() - t0 < limit:
        st = api.inspect_job(job_id=job_id).status.stage
        if st in ('COMPLETED', 'ERROR', 'CANCELED', 'DELETED', 'TIMEOUT'): return st
        time.sleep(poll)
    return 'WAIT-TIMEOUT'


def fetch(tag, dest):
    p = hf_hub_download(REPO, f'jobs/{tag}/out.tar.gz', repo_type='dataset', local_dir=str(pathlib.Path(dest) / '_dl'))
    with tarfile.open(p) as t: t.extractall(dest, filter='data')
    return pathlib.Path(dest) / 'out'


def minutes(job_id):
    """-> (stage, running minutes) from the job record, for the costs log."""
    j = api.inspect_job(job_id=job_id); c, e = getattr(j, 'created_at', None), getattr(j, 'finished_at', None) or getattr(j, 'updated_at', None)
    return j.status.stage, (round((e - c).total_seconds() / 60, 1) if c and e else None)
