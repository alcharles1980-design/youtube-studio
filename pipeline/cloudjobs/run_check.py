"""run_check.py: the program INSIDE the Hugging Face CPU job of pipeline/cloud_checks.py (docs/CLOUD_CHECKS.md). Its source is sent with the job (`python3 -c`), so the commit being
checked need not contain it. It clones the public repo at one commit, sets up what the check needs, runs it (suite and tests: CI's runner and CI's own commands, from the launch), and uploads result.json + log.txt (+ the pictures pack) to the
private dataset under checks/<commit>/<check>/. It exits 0 whenever result.json was uploaded (pass or fail is IN the file). The token is taken out of the environment before any
repo code runs; only the media fetch and the upload get it. Env: SPEC (json), HF_TOKEN (secret)."""
import hashlib, json, os, pathlib, platform, random, re, shutil, signal, subprocess, sys, time

# suite and tests copy the GitHub runner (ubuntu-latest = ubuntu-26.04, image 20261214.36): what it has preinstalled, and nothing that validate.yml installs for itself.
RUNNER_APT = ['git', 'curl', 'wget', 'ca-certificates', 'sudo', 'python3-venv', 'python3-pip', 'gh', 'unzip', 'zip', 'xz-utils', 'file', 'rsync', 'procps', 'psmisc', 'tzdata', 'openssh-client', 'fontconfig', 'fonts-dejavu-core']
NODE_VERSION = '24.24.0'      # the runner's node (tests/test_page_tmpl_blank_note.py runs the page template in it)
NODE_URL = f'https://nodejs.org/dist/v{NODE_VERSION}/node-v{NODE_VERSION}-linux-x64.tar.xz'
NODE_SHA = 'e18f625c59096773a08eabc889e41a9b44a265478ca3ad36441b66f8216dde17'
CHECK_REPO_STEP = r'scripts/repo_ci\.sh|tests/check_repo\.py'
# pictures (not a CI step): the Playwright image
APT = ['git', 'jq', 'ffmpeg', 'tesseract-ocr', 'wamerican']
PIP = ['playwright==1.66.1', 'huggingface_hub']      # the image's browsers are built for this playwright (pipeline/render/engine/render_env.json)
TEST_LIMIT = 1800      # one test file (also check_repo's own limit in this job), and the secret scan. CI keeps 600 s: this machine is 2 to 3 times slower than GitHub's (23 Dec 2026)
CI_STEP_LIMIT = 1500      # a CI step other than the repo check: CI sets none; this only stops a hang from eating the time of the steps after it (test_hooks.sh: 265 s on GitHub, over 600 s here)
# gitleaks, as CI's secret scan: a pinned release, checked against its sha256 before it is unpacked
GITLEAKS_URL = 'https://github.com/gitleaks/gitleaks/releases/download/v8.24.3/gitleaks_8.24.3_linux_x64.tar.gz'
GITLEAKS_SHA = '9991e0b2903da4c8f6122b5c3186448b927a5da4deef1fe45271c3793f4ee29c'
FETCH = '''import hashlib, sys, tarfile, urllib.request
url, sha, where, name = sys.argv[1:]
data = urllib.request.urlopen(url, timeout=120).read()
assert hashlib.sha256(data).hexdigest() == sha, url + ': wrong sha256'
open(where + '/' + name, 'wb').write(data)
with tarfile.open(where + '/' + name) as t:
    if name.startswith('gitleaks'): t.extract('gitleaks', where, filter='data')
    else: t.extractall(where, filter='tar')'''
# The picture-against-note model (pipeline/qa/note_match.py, from the picture-checks work). Albert approved it on 22 Dec 2026 ("Yes - can we build it into cloud?"): MIT, scores
# pictures, never makes them. Pinned; fetched while the job is set up, so the checks run with the hub offline.
CLIP_REPO, CLIP_REV = 'Xenova/clip-vit-base-patch32', '6b7c523703ae26e39be4b03774966f8571c7f523'
CLIP_FILES = ['onnx/vision_model_quantized.onnx', 'onnx/text_model_quantized.onnx', 'tokenizer.json']
CLIP_PIP = ['onnxruntime==1.23.2', 'tokenizers==0.22.1']      # = requirements-picture-checks.txt, what local runs use
# The same-scene check (pipeline/qa/scene_similarity.py, R19c): without embeddings it looks at nothing. DINOv2 small is in channel/models_allowed.yaml (Apache-2.0).
SCENES_REPO, SCENES_REV = 'facebook/dinov2-small', 'ed25f3a31f01632728cabb09d1542f84ab7b0056'
SCENES_FILES = ['config.json', 'preprocessor_config.json', 'model.safetensors']
# installed in ONE pip command with CLIP_PIP, so these cannot move the note-match runtime (transformers 5.18 pulled tokenizers 0.23 over the pin); 5.12 takes 0.22.1 and needs torchvision
SCENES_PIP = ['torch==2.14.1+cpu', 'torchvision==0.29.1+cpu', 'transformers==5.12.0', '--extra-index-url', 'https://download.pytorch.org/whl/cpu']
# every verdict line a pictures pack owes map.md's header: one that is absent did not run
PACK_LINES = ('PACE', 'INFO', 'FRAME', 'VARIETY', 'UNIQUE', 'ARCHIVE', 'MOTION', 'LAYOUT', 'TEXTFIT', 'COUNT', 'NEARCOPY', 'SCENES', 'SHOTS', 'OCR', 'NOTEMATCH', 'LEGIBILITY')
PRELOAD = 'import sys; from huggingface_hub import hf_hub_download as get; [get(sys.argv[1], f, revision=sys.argv[2]) for f in sys.argv[3:]]'


class Run:
    def __init__(self, work, deadline, env):
        self.log = open(work / 'log.txt', 'a', errors='replace'); self.deadline = deadline; self.env = env; self.steps = []; self.user = None

    def say(self, text):
        print(text, flush=True); self.log.write(text + '\n'); self.log.flush()

    def sh(self, cmd, cwd=None, limit=None, env=None, user=None):
        """-> (returncode, output). Own process group; killed at the step limit or the job's deadline (returncode None)."""
        shown = cmd if isinstance(cmd, str) else ' '.join(cmd)
        self.say(f'$ {shown}')
        left = max(1, self.deadline - time.time()); limit = min(limit or left, left)
        out = self.log.name + '.step'
        with open(out, 'w') as fh:
            p = subprocess.Popen(cmd, shell=isinstance(cmd, str), cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env or self.env, start_new_session=True,
                                 **(dict(user=user, group=user, extra_groups=[]) if user else {}))
            start = time.time()
            try:
                while True:      # a long step says it is alive every minute, with its newest line (a silent job reads as stalled)
                    try: rc = p.wait(timeout=min(60, max(0.1, start + limit - time.time()))); break
                    except subprocess.TimeoutExpired:
                        if time.time() - start >= limit: raise
                        last = pathlib.Path(out).read_text(errors='replace').rstrip().split('\n')[-1][-200:]
                        print(f'... {time.time() - start:.0f} s: {last}', flush=True)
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
        t0 = time.time(); rc, out = self.sh(cmd, cwd=cwd, limit=limit, env=env, user=self.user); ok = rc == 0
        why = [] if ok else (failing or tail)(out)
        if rc is None: why = why + [f'STOPPED: no result inside the time limit ({time.time() - t0:.0f} s)']
        self.steps.append(dict(name=name, rc=rc, ok=ok, seconds=round(time.time() - t0, 1), failing=why[:80])); return ok, out


def tail(out): return [l for l in out.rstrip().split('\n') if l.strip()][-30:]


def repo_failures(out):
    """tests/check_repo.py prints the 'dur' lines, every failure, then 'tests run (...)': the failures are between them. The installs' output above is not one."""
    lines = out.split('\n'); at = next((i for i, l in enumerate(lines) if l.startswith('tests run (')), None)
    if not at: return tail(out)
    start = max((i + 1 for i, l in enumerate(lines[:at]) if l.startswith('dur tests/')), default=max(0, at - 80))      # no test ran: the lines just above
    return [l for l in lines[start:at] if l.strip()][:80]


def map_failures(text):
    """the verdict lines at the head of a pictures pack's map.md ('PACE FAIL ...', 'INFO NOT RUN ...'), and any check that could not run (it must never pass quietly)"""
    return [l[:300] for l in text.split('\n')[:40] if re.match(r'^([A-Z][A-Z]+) (FAIL\b|NOT RUN\b|.*could not run|.*\b\1: skipped\b)', l)]      # a check that crashed reads "X PASS (...): X: skipped"


def absent_lines(text):
    """-> a NOT RUN line for every pack check map.md says nothing about (a pack that stopped early, or a check that returned without a word)"""
    return [f'{n} NOT RUN (map.md has no verdict line for it)' for n in PACK_LINES if not re.search(rf'(?m)^{n} (PASS|WARN|FAIL|NOT RUN|N/A)\b', text)]


def cpus():
    """the CPUs this job may use: os.cpu_count() is the host's (64 on a cpu-upgrade with 8)"""
    n = len(os.sched_getaffinity(0))
    try:
        quota, period = pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().split()
        if quota != 'max': n = min(n, -(-int(quota) // int(period)))
    except (OSError, ValueError): pass
    return max(1, n)


def picture_shas(repo, video):
    return {hashlib.sha256(f.read_bytes()).hexdigest() for d in ('backgrounds', 'images', 'pictures') for f in (repo / video / 'visuals' / d).glob('*') if f.is_file()}


def ocr_prefix(repo):
    """the dataset folder of the OCR readings, by the reader's version and tesseract's (either changes what is read); None when the commit's reader has no version"""
    f = repo / 'pipeline/qa/ocr_check.py'; v = re.search(r'(?m)^VERSION = (\d+)', f.read_text()) if f.exists() else None
    if not v or not shutil.which('tesseract'): return None
    out = subprocess.run(['tesseract', '--version'], capture_output=True, text=True); t = re.match(r'tesseract (\S+)', out.stdout or out.stderr)
    return f'cache/ocr_pictures/v{v.group(1)}-tesseract-{t.group(1)}' if t else None


def ocr_cache_fetch(run, repo, spec, token, work):
    """readings of earlier jobs (by picture sha) into the repo's .cache/, so only new or changed pictures are read. A cache: any trouble here just means reading again. -> the names fetched"""
    prefix = ocr_prefix(repo)
    if not prefix or not spec.get('dataset'): return set()
    cache = repo / '.cache/ocr_pictures'; cache.mkdir(parents=True, exist_ok=True)
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(spec['dataset'], repo_type='dataset', local_dir=str(work / 'hubcache'), allow_patterns=[prefix + '/*'], token=token)
        for f in (work / 'hubcache' / prefix).glob('*.json'): shutil.copy(f, cache / f.name)
    except Exception as e: run.say(f'OCR cache not fetched ({type(e).__name__}): every picture is read again')
    got = {f.name for f in cache.glob('*.json')}; run.say(f'OCR cache: {len(got)} readings fetched from {prefix}')
    return got


def ocr_cache_keep(run, repo, spec, work, video, had):
    """this video's readings go back with the pack (contract_check reads them there), and the new ones into the dataset's cache (upload)"""
    prefix = ocr_prefix(repo); mine = picture_shas(repo, video)
    files = [f for f in (repo / '.cache/ocr_pictures').glob('*.json') if f.name.split('.')[0] in mine]
    if not files: return
    for d, some in ((work / 'pack/ocr_cache', files), (work / 'cache_new', [f for f in files if f.name not in had])):
        d.mkdir(parents=True, exist_ok=True)
        for f in some: shutil.copy(f, d / f.name)
    if prefix: (work / 'cache_prefix.txt').write_text(prefix)
    run.say(f'OCR cache: {len(files)} readings of this video, {sum(f.name not in had for f in files)} new')


def scores_keep(run, repo, work):
    """the note-match scores and scene embeddings go back with the pack: the gates on the workstation read them there (the clone is new, so they are this video's)"""
    for src, dst, pat in (('note_match', 'note_cache', '*.json'), ('r19_embeddings', 'scene_cache', '*.npy')):
        files = [f for f in (repo / '.cache' / src).glob(pat) if not f.stem.endswith('.tmp')]
        if files: (work / 'pack' / dst).mkdir(parents=True, exist_ok=True)
        for f in files: shutil.copy(f, work / 'pack' / dst / f.name)
        run.say(f'{dst}: {len(files)} result(s) sent back')


def scenes_setup(run, repo, video, env):
    """embeddings for the same-scene check, only for a commit that pins the model this job fetches. A failed install or fetch: no verdict (setup); a failed embed: SCENES reads NOT RUN"""
    f = repo / 'pipeline/qa/scene_similarity.py'
    if not f.exists() or SCENES_REV not in f.read_text(): return
    run.must([sys.executable, '-m', 'pip', 'install', '-q', *SCENES_PIP, *CLIP_PIP])
    run.must([sys.executable, '-c', PRELOAD, SCENES_REPO, SCENES_REV, *SCENES_FILES])
    run.sh(['python3', 'pipeline/qa/scene_similarity.py', video, '--embed', '--quiet'], cwd=repo, limit=900, env=dict(env, OMP_NUM_THREADS=str(cpus())))


def warm_caches(run, repo, video, env):
    """the picture reading (OCR) and the note match side by side before the pack, which then reads their caches. No verdict here: the pack and the steps after it judge"""
    t0 = time.time(); procs = []
    for t in ('ocr_check', 'note_match'):
        if (repo / f'pipeline/qa/{t}.py').exists(): procs.append((t, subprocess.Popen(['python3', f'pipeline/qa/{t}.py', video], cwd=repo, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True)))
    for t, p in procs:
        try: p.wait(timeout=max(1, min(1200, run.deadline - time.time())))
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); run.say(f'{t} warm-up stopped')
    if procs: run.say(f'OCR and note match side by side: {time.time() - t0:.0f} s')


def run_tests(run, repo, spec):
    for f in spec['files']: run.step(f, ['python3', f], repo, limit=TEST_LIMIT)


def bash(cmd): return ['bash', '-e', '-c', cmd]      # a GitHub `run:` step with no shell named


def ci_setup(run, spec, work, token_free_env):
    """this job made into the GitHub runner: its preinstalled programs, node at the runner's version, a venv for the pip installs, a non-root user with sudo"""
    run.must('apt-get update -qq && apt-get install -y -qq ' + ' '.join(RUNNER_APT) + ' >/dev/null')
    run.must([sys.executable, '-c', FETCH, NODE_URL, NODE_SHA, str(work), 'node.tar.xz'])
    venv = work / 'venv'
    run.must([sys.executable, '-m', 'venv', str(venv)])
    (work / 'runner_temp').mkdir(exist_ok=True)
    run.env = dict(token_free_env, PATH=f"{venv}/bin:{work}/node-v{NODE_VERSION}-linux-x64/bin:{token_free_env.get('PATH', '')}", CI='true', LANG='C.UTF-8', RUNNER_TEMP=str(work / 'runner_temp'), CHECK_REPO_TEST_LIMIT=str(TEST_LIMIT))


def as_runner(run, spec, work):
    """CI runs as the user `runner` (passwordless sudo), not root: file permissions behave differently for root"""
    user = spec.get('user')
    if not user: return
    run.must(f'id {user} >/dev/null 2>&1 || useradd -m -s /bin/bash {user}')
    run.must(f"echo '{user} ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/{user} && chown -R {user}:{user} {work}")
    run.user = user; run.env = dict(run.env, HOME=f'/home/{user}', USER=user, LOGNAME=user)


def run_suite(run, repo, spec, work):
    """every `run:` step of .github/workflows/validate.yml at the commit, in its order (the launch read them: spec['steps']), and its secret scan; on the commit itself, not the pull request's merge commit"""
    run.must([sys.executable, '-c', FETCH, GITLEAKS_URL, GITLEAKS_SHA, str(work), 'gitleaks.tar.gz'])
    for cmd in spec['steps']:
        if re.search(r'\b(apt-get|pip3?)\b[^\n]*\binstall\b', cmd): run.must(bash(cmd), cwd=repo, user=run.user)      # CI's installs: a failure is no verdict
        else:
            check = re.search(CHECK_REPO_STEP, cmd)      # the repo check says what it ran and how long each file took
            env = dict(run.env, CHECK_REPO_SHARD_OUT=str(work / 'runner_temp/shard-all.json')) if check else None
            run.step(cmd.split('\n')[0][:100], bash(cmd), repo, limit=None if check else CI_STEP_LIMIT, env=env, failing=repo_failures)
    # the commits the branch adds to main (a commit already on main: what it brought in)
    p = subprocess.run(['git', '-c', 'safe.directory=*', 'merge-base', 'origin/main', spec['commit']], cwd=repo, capture_output=True, text=True)
    base = p.stdout.strip() if p.returncode == 0 else ''
    if base in ('', spec['commit']): base = spec['commit'] + '~1' if subprocess.run(['git', '-c', 'safe.directory=*', 'rev-parse', '-q', '--verify', spec['commit'] + '~1'], cwd=repo, capture_output=True).returncode == 0 else ''
    rng = f"{base}..{spec['commit']}" if base else spec['commit']
    run.step('gitleaks (secret scan)', [str(work / 'gitleaks'), 'git', '--no-banner', '--redact', '-v', f'--log-opts={rng}', '.'], repo, limit=TEST_LIMIT)


def run_shard(run, repo, spec, work):
    """this job's share of the tests: CI's installs, then CI's own sharded step (spec['run'], from validate.yml at the commit) with the matrix number CI would give it"""
    for cmd in spec['setup']: run.must(bash(cmd), cwd=repo, user=run.user)
    env = dict(run.env, SHARD=str(spec['shard']), SHARDS=str(spec['of']))
    run.step(f"tests/check_repo.py, shard {spec['shard']}/{spec['of']}", bash(spec['run']), repo, env=env, failing=repo_failures)


def report_of(work, spec):
    """-> (shard, {test file: seconds}) from the report tests/check_repo.py wrote (CHECK_REPO_SHARD_OUT); ('', {}) when it wrote none"""
    f = work / f"runner_temp/shard-{spec.get('shard', 'all')}.json"
    if not f.exists(): return '', {}
    d = json.loads(f.read_text())
    return d['shard'], {f'tests/{n}': s for n, s in d['ran'].items()}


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
    had = ocr_cache_fetch(run, repo, spec, token, work)
    # YS_RENDER_PYTHON: the job installs playwright into its own python; without this the engine looks for ~/.venvs/render and films nothing
    offline = dict(run.env, HF_HUB_OFFLINE='1', YS_CLOUD_JOB='1', YS_RENDER_PYTHON=sys.executable, YS_OCR_WORKERS=str(cpus()))      # everything the checks need is here now
    offline['YS_FILM_WORKERS'] = str(max(1, min(4, cpus() // 2)))      # the probe film: a browser and an encoder each
    scenes_setup(run, repo, video, offline)
    warm_caches(run, repo, video, offline)
    out = work / 'pack'
    run.step('pictures_pack', ['python3', 'pipeline/qa/pictures_pack.py', video, str(out), '--work', str(work / 'pack_work')], repo, env=offline)
    m = out / 'map.md'; text = m.read_text() if m.exists() else ''
    bad = absent_lines(text) + map_failures(text); pack_step = run.steps[-1]
    if bad: pack_step.update(ok=False, failing=pack_step['failing'] + bad)
    for tool in ('note_screen', 'ocr_check', 'note_match'):
        if not (repo / f'pipeline/qa/{tool}.py').exists(): missing.append(f'pipeline/qa/{tool}.py'); continue
        extra = [] if tool == 'note_screen' else ['--out', str(out)]
        run.step(tool, ['python3', f'pipeline/qa/{tool}.py', video, *extra], repo, limit=1200, env=offline)
    if not (repo / 'pipeline/qa/legibility.py').exists(): missing.append('pipeline/qa/legibility.py')      # it needs the built page, so it runs inside the pack (map.md)
    if missing: pack_step.update(ok=False, failing=pack_step['failing'] + [f'{n} NOT RUN (not in this commit)' for n in missing])
    ocr_cache_keep(run, repo, spec, work, video, had)
    scores_keep(run, repo, work)


def versions(run):
    v = dict(python=platform.python_version(), machine=platform.machine(), cpus=os.cpu_count(), cpus_usable=cpus(), kernel=platform.release())
    for name, cmd in (('ffmpeg', 'ffmpeg -version | head -1'), ('node', 'node --version'), ('apt', 'dpkg-query -W ' + ' '.join(sorted({*APT, *RUNNER_APT}))), ('pip', 'python3 -m pip freeze')):
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=run.env); v[name] = p.stdout.strip().split('\n') if name in ('apt', 'pip') else p.stdout.strip()
    return v


def main():
    t0 = time.time(); token = os.environ.pop('HF_TOKEN', '')
    spec = json.loads(os.environ['SPEC']); work = pathlib.Path(spec.get('work', '/w')); work.mkdir(parents=True, exist_ok=True); repo = work / 'repo'
    run = Run(work, t0 + spec['timeout'] - 180, dict(os.environ))      # 3 minutes are kept for the upload: a slow check still reports
    res = dict(tag=spec['tag'], key=spec['key'], commit=spec['commit'], check=spec['check'], image=spec['image'], error=None, missing=[])
    try:
        if spec['mode'] == 'pictures':
            run.must('apt-get update -qq && apt-get install -y -qq ' + ' '.join(APT) + ' >/dev/null')
        else:
            hub = str(work / 'hub'); ci_setup(run, spec, work, run.env)
            run.must([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', '--target', hub, 'huggingface_hub'])      # for the upload only: not in the venv the checks use
            sys.path.append(hub)
        run.must(['git', 'clone', '-q', spec['url'], str(repo)])
        run.must(['git', 'checkout', '-q', '-B', spec['branch'], spec['commit']], cwd=repo)
        if spec['mode'] == 'pictures':
            reqs = [a for f in ('requirements-tests.txt', 'requirements-render.txt') if (repo / f).exists() for a in ('-r', f)]
            run.must([sys.executable, '-m', 'pip', 'install', '-q', *reqs, *PIP], cwd=repo)
            run_pictures(run, repo, spec, token, work, res['missing'])
        else:
            as_runner(run, spec, work)
            if spec['mode'] == 'suite': run_suite(run, repo, spec, work)
            elif spec['mode'] == 'shard': run_shard(run, repo, spec, work)
            else:
                for cmd in spec['setup']: run.must(bash(cmd), cwd=repo, user=run.user)
                run_tests(run, repo, spec)
        res['versions'] = versions(run)
    except Exception as e:
        res['error'] = f'{type(e).__name__}: {e}'[:500]; run.say(res['error'])
    res['shard'], res['durations'] = report_of(work, spec)
    res['pack'] = sorted(p.relative_to(work).as_posix() for p in (work / 'pack').rglob('*') if p.is_file())      # this run's files: the dataset folder may also hold an earlier run's
    res.update(steps=run.steps, ok=not res['error'] and bool(run.steps) and all(s['ok'] for s in run.steps), seconds=round(time.time() - t0, 1))
    run.log.close(); (work / 'result.json').write_text(json.dumps(res, indent=1))
    upload(spec, work, token)
    print('RESULT UPLOADED', 'PASS' if res['ok'] else 'FAIL', flush=True)


def upload(spec, work, token):
    from huggingface_hub import CommitOperationAdd, HfApi
    files = [work / 'result.json', work / 'log.txt'] + sorted(p for p in (work / 'pack').rglob('*') if p.is_file())
    ops = [CommitOperationAdd(path_in_repo=f"{spec['dir']}/{p.relative_to(work).as_posix()}", path_or_fileobj=str(p)) for p in files]
    cached = work / 'cache_prefix.txt'
    if cached.exists(): ops += [CommitOperationAdd(path_in_repo=f'{cached.read_text()}/{p.name}', path_or_fileobj=str(p)) for p in sorted((work / 'cache_new').glob('*.json'))]
    for n in range(8):      # shards of one suite commit to the same dataset at about the same time: the hub refuses all but one
        try:
            HfApi(token=token).create_commit(spec['dataset'], ops, repo_type='dataset', commit_message=f"{spec['dir']}: {spec['tag']}"); return
        except Exception:
            if n == 7: raise
            time.sleep(10 + random.random() * 20)


if __name__ == '__main__': main()
