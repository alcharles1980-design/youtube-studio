"""Launch the voice HF Job (Chatterbox voice D, rule R13) for one video.
usage: python pipeline/voice/launch_job.py PREFIX LINES.json [--seeds 2000,3000,4000] [--only N] [--timeout 5400] [--go]
Without --go it only prints what it would do and the worst-case cost (dry run). With --go it uploads LINES.json,
job_full.py and fenrir_ref.wav to the private dataset Greattests/cu-tts-test under PREFIX/ and starts a t4-small job.
R13 = four takes a line: FOUR jobs, one take each, each on its own prefix (a 3-seed job on ~170 lines takes ~2.5 h and
hits the timeout): PREFIX (no --seeds), PREFIXs2000 --seeds 2000, PREFIXs3000 --seeds 3000, PREFIXs4000 --seeds 4000.
Each is ~50 min and ~$0.35 on a T4 for ~170 lines; they run in parallel. Cost rule: up to $1 a run may go ahead; above that ask Albert first.
Watch: HfApi().inspect_job(job_id=...); fetch_job_logs; download PREFIX/wav*.tar with hf_hub_download (repo_type='dataset')."""
import os, sys, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = 'Greattests/cu-tts-test'; IMAGE = 'pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime'; FLAVOR = 't4-small'; PRICE_H = 0.40
a = argparse.ArgumentParser(); a.add_argument('prefix'); a.add_argument('lines'); a.add_argument('--seeds', default='')
a.add_argument('--only', type=int, default=0); a.add_argument('--timeout', type=int, default=5400); a.add_argument('--go', action='store_true')
a.add_argument('--exag', default='0.65'); a.add_argument('--cfg', default='0.35')
o = a.parse_args()
n = len(json.load(open(o.lines))); n = min(n, o.only) if o.only else n
takes = len([x for x in o.seeds.split(',') if x]) or 1
est_min = 5 + n * takes * 17 / 60         # measured 13 Dec 2026: ~17 s a take on a T4, plus install and model load
print(f'{n} lines x {takes} take(s): about {est_min:.0f} min, about ${est_min / 60 * PRICE_H:.2f}; worst case (timeout {o.timeout // 60} min) ${o.timeout / 3600 * PRICE_H:.2f}')
if o.timeout / 3600 * PRICE_H > 1: print('WORST CASE ABOVE $1: get Albert\'s yes first, or lower --timeout.')
if est_min * 1.2 > o.timeout / 60: print('WILL NOT FINISH before the timeout: use one seed per job, each on its own prefix.'); sys.exit(1)
if not o.go: print('dry run: add --go to upload and launch'); sys.exit(0)
from huggingface_hub import HfApi, get_token, hf_hub_download
api = HfApi()
REF = os.path.join(HERE, 'fenrir_ref.wav')   # the channel voice's reference clip (in git since 13 Dec 2026; copies on Hugging Face)
if not os.path.exists(REF):                  # an old clone without it: fetch the copy the jobs use
    import shutil; shutil.copyfile(hf_hub_download(REPO, 'fenrir_ref.wav', repo_type='dataset'), REF)
for src, dst in [(o.lines, f'{o.prefix}/lines.json'), (os.path.join(HERE, 'job_full.py'), f'{o.prefix}/job_full.py'), (os.path.join(HERE, 'fenrir_ref.wav'), 'fenrir_ref.wav')]:
    api.upload_file(path_or_fileobj=src, path_in_repo=dst, repo_id=REPO, repo_type='dataset', commit_message=f'{o.prefix} voice job input')
env = {'VOICE_REPO': REPO, 'VOICE_PREFIX': o.prefix, 'EXAG': o.exag, 'CFG': o.cfg}
if o.seeds: env['SEEDS'] = o.seeds
if o.only: env['ONLY'] = str(o.only)
cmd = ['bash', '-c', f'pip install -q huggingface_hub && hf download {REPO} {o.prefix}/job_full.py --repo-type dataset --local-dir /work && cd /work && python {o.prefix}/job_full.py']
job = api.run_job(image=IMAGE, command=cmd, flavor=FLAVOR, env=env, secrets={'HF_TOKEN': get_token()}, timeout=o.timeout)
print('job', job.id, '(log the cost in sessions/costs.csv when it finishes)')
