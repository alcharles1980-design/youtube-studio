"""run_tail.py: the program INSIDE the Hugging Face CPU job of pipeline/render/cloud_tail.py. Its source is sent with the job (`python -c`). It only sets the machine up (the pinned ffmpeg, the
repo at the PUSHED commit) and then runs that commit's `cloud_tail.py job`, so the join, the encodes and the checks are the code of the commit being rendered. It uploads tail.log, then
result.json last (a result on the hub means the run is complete). The token is a job secret and is never printed. Env: REPO, KEY, COMMIT, URL, HF_TOKEN."""
import json, os, pathlib, random, subprocess, sys, threading, time

REPO, KEY, COMMIT, URL = (os.environ[k] for k in ('REPO', 'KEY', 'COMMIT', 'URL'))
os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'      # here and in the steps below: moving bars bury the check lines that come back to the render
W = pathlib.Path(os.environ.get('YS_JOB_DIR', '/w')); W.mkdir(exist_ok=True)


def retry(what, fn, tries=6):
    gap = 5
    for a in range(tries):
        try: return fn()
        except Exception as e:
            if a == tries - 1: raise
            print('retry', what, a + 1, type(e).__name__, str(e)[:200], flush=True); time.sleep(gap + random.random() * gap); gap = min(120, gap * 2)


SILENT_S = float(os.environ.get('YS_TAIL_SILENT') or 28)
last = [time.time(), 'setting up (pip)']


def say(line):
    last[0] = time.time(); print(line, end='', flush=True)


def watch_silence():      # P2: the setup steps (pip, apt, git) and the log upload are silent by themselves
    while True:
        time.sleep(min(2, SILENT_S / 4))
        if time.time() - last[0] >= SILENT_S: say(f'run_tail: still {last[1]}\n')


threading.Thread(target=watch_silence, daemon=True).start()


def put(files):
    """[(file, name)] in ONE commit (the dataset allows 128 an hour); a 429 is waited out"""
    from huggingface_hub import CommitOperationAdd
    for a in range(3):      # two waits: the job's own six are inside cloud_tail's LIMIT_ROOM_S with these
        try: return retry(files[-1][1], lambda: api.create_commit(repo_id=REPO, repo_type='dataset', commit_message=f'tail {KEY}: log and result', operations=[CommitOperationAdd(path_in_repo=f'tail/{KEY}/{n}', path_or_fileobj=str(f)) for f, n in files]), tries=3)
        except Exception as e:
            status = getattr(getattr(e, 'response', None), 'status_code', None)
            if a == 2 or not (status == 429 if status is not None else 'Too Many Requests' in str(e)): raise
            say('run_tail: the hub refuses commits for now (429); waiting 4 min\n'); time.sleep(240)


subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'numpy', 'pillow', 'huggingface_hub'], check=True, stdout=subprocess.DEVNULL)
from huggingface_hub import HfApi, hf_hub_download
api = HfApi()
spec = json.load(open(retry('spec', lambda: hf_hub_download(REPO, f'tail/{KEY}/spec.json', repo_type='dataset', local_dir=str(W / 'dl')))))
(W / 'spec.json').write_text(json.dumps(spec))
log = W / 'tail.log'
with open(log, 'w') as out:
    out.write(f"TAIL: run {os.environ.get('RUN')}\n"); out.flush()      # one tail.log path for every job of a key: a reader takes these lines only for this run
    def sh(cmd, **k):
        """one step, its output in the job's log and in tail.log -> the exit code"""
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **k)
        for line in p.stdout: say(line); out.write(line); out.flush()
        return p.wait()
    pathlib.Path(os.environ.get('YS_APT_DIR', '/etc/apt/preferences.d')).joinpath('ys-ffmpeg').write_text(spec['apt_preferences'])
    rc = 1
    last[1] = 'installing the pinned ffmpeg'
    for a in range(3):      # a mirror fault usually passes
        rc = sh(['bash', '-c', f"apt-get update -qq && apt-get install -y -qq --allow-downgrades git ffmpeg={spec['pins']['apt']} >/tmp/apt.log 2>&1 || {{ tail -5 /tmp/apt.log; exit 1; }}"])
        if not rc: break
        time.sleep(15 * (a + 1))
    repo = W / 'repo'
    last[1] = 'fetching the code'
    if not rc: rc = sh(['bash', '-c', f'git init -q "{repo}" && cd "{repo}" && git remote add origin "{URL}" && for i in 1 2 3; do git fetch -q --depth 1 origin {COMMIT} && break; sleep 10; done && git checkout -q {COMMIT}'])
    last[1] = 'in the tail step'
    if not rc: rc = sh([sys.executable, '-u', str(repo / 'pipeline/render/cloud_tail.py'), 'job', str(W)])
    out.write(f'(job step exit {rc})\n')
last[1] = 'uploading the log and the result'
if rc:
    put([(log, 'tail.log')]); sys.exit(rc)
put([(log, 'tail.log'), (W / 'result.json', 'result.json')])      # one commit: a result on the hub always has its log
print('UPLOADED', flush=True)
