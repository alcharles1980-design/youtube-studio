#!/usr/bin/env python3
"""Starts the Wan video test on an a100-large Hugging Face job (about $2.50 an hour). Guarded (final fixes G16, 15 Dec 2026) by the ONE money guard, pipeline/spend_guard.py:
worst case = price x timeout; above the per-run limit (ops/engine.json run_limit_usd, $3 from 19 Dec 2026), or past a budget in ops/engine.json, it needs a recorded approval (memory/APPROVALS.md row for the video named by --video,
default youtube-studio, that scripts/approve.py's own check holds for); no --timeout means refused. Without --go it only prints the numbers and starts nothing.
Launch once, run record, off switch, ESTIMATE row before the launch: pipeline/paidjob.py; after the job: python3 pipeline/paidjob.py reconcile (the ACTUAL row).
usage: python3 pipeline/hf_wan_launch.py --timeout 2700 [--video youtube-studio] [--approval "box words"] [--again] [--go]"""
import argparse, hashlib, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paidjob
import spend_guard
FLAVOR = 'a100-large'


def guard(timeout, video='youtube-studio', approval='', **kw):
    """-> (refusal text or None, the three numbers). Raises SystemExit for a missing or silly timeout. Starts nothing."""
    worst = spend_guard.worst_case(FLAVOR, timeout)
    msg, nums = spend_guard.check(worst, video, approval, **kw)
    return msg, nums


def main(argv):
    a = argparse.ArgumentParser(description='Wan video test job (guarded)'); a.add_argument('--timeout', type=int, default=0); a.add_argument('--video', default='youtube-studio')
    a.add_argument('--approval', default=''); a.add_argument('--go', action='store_true'); a.add_argument('--again', action='store_true')
    o = a.parse_args(argv)
    msg, nums = guard(o.timeout, o.video, o.approval)
    print('MONEY: ' + nums)
    if msg: sys.exit(msg + '\nRecord his yes first: python3 scripts/approve.py ask content/<folder> ..., then approve.py record ... --source ..., then run this again with --approval "<box words>".')
    if not o.go: print('dry run: add --go to start the job'); return
    sys.path.insert(0, str(HERE / 'render/engine')); import heavylock; heavylock.acquire('HF wan job')      # Q12
    from huggingface_hub import HfApi, get_token
    api = HfApi(); REPO = 'Greattests/qrl-exp0070-job'; TAG = 'recipe_wan_test1'; SCRIPT = pathlib.Path('/home/claude/wan/gen.py')
    cmd = ['bash', '-c', f'pip install -q -U "diffusers>=0.35" transformers accelerate ftfy imageio imageio-ffmpeg sentencepiece huggingface_hub && hf download "$REPO" {TAG}/gen.py --repo-type dataset --local-dir /work && python /work/{TAG}/gen.py']
    key = paidjob.key_of('wan', o.video, REPO, TAG, hashlib.sha256(SCRIPT.read_bytes()).hexdigest() if SCRIPT.exists() else '')
    rec = paidjob.start(api, kind='wan', video=o.video, key=key, items=[TAG], flavor=FLAVOR, price_h=spend_guard.price_of(FLAVOR), timeout=o.timeout, est=spend_guard.worst_case(FLAVOR, o.timeout),
                        what=f'Wan 2.2 video clips {TAG}', approval=o.approval, again=o.again, block_done=True, fetches=False, approved_by=('recorded approval: ' + o.approval) if o.approval else 'agent within the run limit',
                        prepare=lambda tag: api.upload_file(path_or_fileobj=str(SCRIPT), path_in_repo=f'{TAG}/gen.py', repo_id=REPO, repo_type='dataset', commit_message=f'{TAG} script'),
                        create=lambda tag, labels: api.run_job(image='pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime', command=cmd, flavor=FLAVOR, env={'REPO': REPO, 'TAG': TAG}, secrets={'HF_TOKEN': get_token()}, timeout=o.timeout, labels=labels))
    print('job', rec['job_id'], '; when it has ended: python3 pipeline/paidjob.py reconcile')


if __name__ == '__main__':
    main(sys.argv[1:])
