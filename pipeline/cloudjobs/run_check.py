"""run_check.py: the program INSIDE the Hugging Face CPU job of pipeline/cloud_checks.py (docs/CLOUD_CHECKS.md). Its source is sent with the job (`python3 -c`), so the commit being
checked need not contain it. It clones the public repo at one commit, installs what CI installs, runs the check, and uploads result.json + log.txt (+ the pictures pack) to the
private dataset under checks/<commit>/<check>/. It exits 0 whenever result.json was uploaded (pass or fail is IN the file). The token is taken out of the environment before any
repo code runs; only the media fetch and the upload get it. Env: SPEC (json), HF_TOKEN (secret)."""
import json, os, pathlib, platform, re, signal, subprocess, sys, time

APT = ['git', 'jq', 'ffmpeg', 'tesseract-ocr', 'wamerican']
PIP = ['playwright==1.66.1', 'huggingface_hub']      # the image's browsers are built for this playwright (pipeline/render/engine/render_env.json)
TEST_LIMIT = 600
# gitleaks, as CI's secret scan: a pinned release, checked against its sha256 before it is unpacked
GITLEAKS_URL = 'https://github.com/gitleaks/gitleaks/releases/download/v8.24.3/gitleaks_8.24.3_linux_x64.tar.gz'
GITLEAKS_SHA = '9991e0b2903da4c8f6122b5c3186448b927a5da4deef1fe45271c3793f4ee29c'
FETCH = '''import hashlib, sys, tarfile, urllib.request
url, sha, where = sys.argv[1:]
data = urllib.request.urlopen(url, timeout=120).read()
assert hashlib.sha256(data).hexdigest() == sha, 'gitleaks download has the wrong sha256'
open(where + '/gitleaks.tar.gz', 'wb').write(data)
with tarfile.open(where + '/gitleaks.tar.gz') as t: t.extract('gitleaks', where, filter='data')'''
# The picture-against-note model (pipeline/qa/note_match.py, from the picture-checks work). Albert approved it on 22 Dec 2026 ("Yes - can we build it into cloud?"): MIT, scores
# pictures, never makes them. Pinned; fetched while the job is set up, so the checks run with the hub offline.
CLIP_REPO, CLIP_REV = 'Xenova/clip-vit-base-patch32', '6b7c523703ae26e39be4b03774966f8571c7f523'
CLIP_FILES = ['onnx/vision_model_quantized.onnx', 'onnx/text_model_quantized.onnx', 'tokenizer.json']
CLIP_PIP = ['onnxruntime==1.23.2', 'tokenizers==0.22.1']
PRELOAD = 'import sys; from huggingface_hub import hf_hub_download as get; [get(sys.argv[1], f, revision=sys.argv[2]) for f in sys.argv[3:]]'


class Run:
    def __init__(self, work, deadline, env):
        self.log = open(work / 'log.txt', 'a', errors='replace'); self.deadline = deadline; self.env = env; self.steps = []

    def say(self, text):
        print(text, flush=True); self.log.write(text + '\n'); self.log.flush()

    def sh(self, cmd, cwd=None, limit=None, env=None):
        """-> (returncode, output). Own process group; killed at the step limit or the job's deadline (returncode None)."""
        shown = cmd if isinstance(cmd, str) else ' '.join(cmd)
        self.say(f'$ {shown}')
        left = max(1, self.deadline - time.time()); limit = min(limit or left, left)
        out = self.log.name + '.step'
        with open(out, 'w') as fh:
            p = subprocess.Popen(cmd, shell=isinstance(cmd, str), cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env or self.env, start_new_session=True)
            try: rc = p.wait(timeout=limit)
            except subprocess.TimeoutExpired:
                rc = None
                try: os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait()
        text = pathlib.Path(out).read_text(errors='replace'); os.unlink(out)
        self.say(text.rstrip()); self.say(f'(exit {rc})' if rc is not None else f'(STOPPED after {limit:.0f} s)')
        return rc, text

    def must(self, cmd, **kv):
        rc, out = self.sh(cmd, **kv)
        if rc != 0: raise RuntimeError(f'setup step failed (exit {rc}): {cmd if isinstance(cmd, str) else " ".join(cmd)}'[:300])
        return out

    def step(self, name, cmd, cwd, limit=None, env=None, failing=None):
        """one check: recorded with its verdict and the lines that say why"""
        t0 = time.time(); rc, out = self.sh(cmd, cwd=cwd, limit=limit, env=env); ok = rc == 0
        why = [] if ok else (failing or tail)(out)
        if rc is None: why = why + [f'STOPPED: no result inside the time limit ({time.time() - t0:.0f} s)']
        self.steps.append(dict(name=name, rc=rc, ok=ok, seconds=round(time.time() - t0, 1), failing=why[:80])); return ok, out


def tail(out): return [l for l in out.rstrip().split('\n') if l.strip()][-30:]


def repo_failures(out):
    """tests/check_repo.py prints every failure, then 'tests run (...)': the failures are what is above that line"""
    lines = out.split('\n'); at = next((i for i, l in enumerate(lines) if l.startswith('tests run (')), None)
    return [l for l in lines[:at] if l.strip()][:80] if at else tail(out)


def map_failures(text):
    """the verdict lines at the head of a pictures pack's map.md ('PACE FAIL ...', 'INFO FAIL ...'), and any check that could not run (it must never pass quietly)"""
    return [l[:300] for l in text.split('\n')[:30] if re.match(r'^([A-Z][A-Z]+) (FAIL\b|.*could not run|.*\b\1: skipped\b)', l)]      # a check that crashed reads "X PASS (...): X: skipped"


def run_tests(run, repo, spec):
    for f in spec['files']: run.step(f, ['python3', f], repo, limit=TEST_LIMIT)


def run_suite(run, repo, spec, work):
    """every step of .github/workflows/validate.yml, in its order; on the commit itself, not the pull request's merge commit"""
    run.must([sys.executable, '-c', FETCH, GITLEAKS_URL, GITLEAKS_SHA, str(work)])
    run.step('bash tests/test_hooks.sh', ['bash', 'tests/test_hooks.sh'], repo, limit=TEST_LIMIT)
    run.step('python3 scripts/adapter.py check', ['python3', 'scripts/adapter.py', 'check'], repo, limit=TEST_LIMIT)
    run.step('python3 tests/check_repo.py', ['python3', 'tests/check_repo.py'], repo, failing=repo_failures)
    run.step('python3 scripts/skill_lint.py', ['python3', 'scripts/skill_lint.py'], repo, limit=TEST_LIMIT)
    # the commits the branch adds to main (a commit already on main: what it brought in)
    p = subprocess.run(['git', 'merge-base', 'origin/main', spec['commit']], cwd=repo, capture_output=True, text=True)
    base = p.stdout.strip() if p.returncode == 0 else ''
    if base in ('', spec['commit']): base = spec['commit'] + '~1' if subprocess.run(['git', 'rev-parse', '-q', '--verify', spec['commit'] + '~1'], cwd=repo, capture_output=True).returncode == 0 else ''
    rng = f"{base}..{spec['commit']}" if base else spec['commit']
    run.step('gitleaks (secret scan)', [str(work / 'gitleaks'), 'git', '--no-banner', '--redact', '-v', f'--log-opts={rng}', '.'], repo, limit=TEST_LIMIT)


def clip_setup(run, repo):
    """the pinned model into the job's cache, only for a commit that has the check that reads it"""
    f = repo / 'pipeline/qa/note_match.py'
    if not f.exists(): return
    if CLIP_REV[:8] not in f.read_text(): raise RuntimeError(f'note_match.py at this commit does not pin the approved CLIP revision {CLIP_REV[:8]}: nothing was downloaded')
    run.must([sys.executable, '-m', 'pip', 'install', '-q', *CLIP_PIP])
    run.must([sys.executable, '-c', PRELOAD, CLIP_REPO, CLIP_REV, *CLIP_FILES])


def run_pictures(run, repo, spec, token, work, missing):
    video = f"content/{spec['video']}"
    clip_setup(run, repo)
    run.must(['python3', 'pipeline/imagery/media_sync.py', 'fetch', video], cwd=repo, env=dict(run.env, HF_TOKEN=token))
    offline = dict(run.env, HF_HUB_OFFLINE='1')      # everything the checks need is here now
    out = work / 'pack'
    run.step('pictures_pack', ['python3', 'pipeline/qa/pictures_pack.py', video, str(out), '--work', str(work / 'pack_work')], repo, env=offline)
    m = out / 'map.md'; bad = map_failures(m.read_text()) if m.exists() else []
    if bad: run.steps[-1].update(ok=False, failing=run.steps[-1]['failing'] + bad)
    for tool in ('note_screen', 'ocr_check', 'note_match'):
        if not (repo / f'pipeline/qa/{tool}.py').exists(): missing.append(f'pipeline/qa/{tool}.py'); continue
        extra = [] if tool == 'note_screen' else ['--out', str(out)]
        run.step(tool, ['python3', f'pipeline/qa/{tool}.py', video, *extra], repo, limit=1200, env=offline)
    if not (repo / 'pipeline/qa/legibility.py').exists(): missing.append('pipeline/qa/legibility.py')      # it needs the built page, so it runs inside the pack (map.md)


def versions(run):
    v = dict(python=platform.python_version(), machine=platform.machine(), cpus=os.cpu_count())
    for name, cmd in (('ffmpeg', 'ffmpeg -version | head -1'), ('apt', 'dpkg-query -W ' + ' '.join(APT)), ('pip', 'python3 -m pip freeze')):
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=run.env); v[name] = p.stdout.strip().split('\n') if name in ('apt', 'pip') else p.stdout.strip()
    return v


def main():
    t0 = time.time(); token = os.environ.pop('HF_TOKEN', '')
    spec = json.loads(os.environ['SPEC']); work = pathlib.Path(spec.get('work', '/w')); work.mkdir(parents=True, exist_ok=True); repo = work / 'repo'
    run = Run(work, t0 + spec['timeout'] - 180, dict(os.environ))      # 3 minutes are kept for the upload: a slow check still reports
    res = dict(tag=spec['tag'], key=spec['key'], commit=spec['commit'], check=spec['check'], image=spec['image'], error=None, missing=[])
    try:
        run.must('apt-get update -qq && apt-get install -y -qq ' + ' '.join(APT) + ' >/dev/null')
        run.must(['git', 'clone', '-q', spec['url'], str(repo)])
        run.must(['git', 'checkout', '-q', '-B', spec['branch'], spec['commit']], cwd=repo)
        reqs = [a for f in ('requirements-tests.txt', 'requirements-render.txt') if (repo / f).exists() for a in ('-r', f)]
        run.must([sys.executable, '-m', 'pip', 'install', '-q', *reqs, *PIP], cwd=repo)
        res['versions'] = versions(run)
        if spec['mode'] == 'suite': run_suite(run, repo, spec, work)
        elif spec['mode'] == 'tests': run_tests(run, repo, spec)
        else: run_pictures(run, repo, spec, token, work, res['missing'])
    except Exception as e:
        res['error'] = f'{type(e).__name__}: {e}'[:500]; run.say(res['error'])
    res['pack'] = sorted(p.relative_to(work).as_posix() for p in (work / 'pack').rglob('*') if p.is_file())      # this run's files: the dataset folder may also hold an earlier run's
    res.update(steps=run.steps, ok=not res['error'] and bool(run.steps) and all(s['ok'] for s in run.steps), seconds=round(time.time() - t0, 1))
    run.log.close(); (work / 'result.json').write_text(json.dumps(res, indent=1))
    upload(spec, work, token)
    print('RESULT UPLOADED', 'PASS' if res['ok'] else 'FAIL', flush=True)


def upload(spec, work, token):
    from huggingface_hub import CommitOperationAdd, HfApi
    files = [work / 'result.json', work / 'log.txt'] + sorted(p for p in (work / 'pack').rglob('*') if p.is_file())
    ops = [CommitOperationAdd(path_in_repo=f"{spec['dir']}/{p.relative_to(work).as_posix()}", path_or_fileobj=str(p)) for p in files]
    for n in range(3):
        try:
            HfApi(token=token).create_commit(spec['dataset'], ops, repo_type='dataset', commit_message=f"{spec['dir']}: {spec['tag']}"); return
        except Exception:
            if n == 2: raise
            time.sleep(20)


if __name__ == '__main__': main()
