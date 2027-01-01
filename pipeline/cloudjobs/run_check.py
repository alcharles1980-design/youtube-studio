"""run_check.py: the program INSIDE the Hugging Face CPU job of pipeline/cloud_checks.py (docs/CLOUD_CHECKS.md). Its source is sent with the job (`python3 -c`), so the commit being
checked need not contain it. It clones the public repo at one commit, sets up what the check needs, runs it (suite and tests: CI's runner and CI's own commands, from the launch) and hands the result back. Suite, tests and repeat jobs PRINT it in their own log (emit) and
commit nothing for it (the hub takes 128 commits an hour); pictures upload result.json + log.txt as runs/<tag>.* (+ a log.txt and the pack under checks/<commit>/<check>/) to the
private dataset. Before its first test step every job uploads began/<tag>. Its last line: YS-END <tag> reds=N open=M.
It exits 0 whenever the result was handed back (pass or fail is IN it). The token is taken out of the environment before any
repo code runs; only the media fetch and the upload get it. Every network step of the setup has a time limit and 3 tries (net); after the last one the job ends with no verdict.
Env: SPEC (json), HF_TOKEN (secret)."""
import concurrent.futures, threading
import base64, gzip, hashlib, json, os, pathlib, platform, random, re, shutil, signal, subprocess, sys, tarfile, time

# suite and tests copy the GitHub runner (ubuntu-latest = ubuntu-26.04, image 20261214.36): what it has preinstalled, and nothing that validate.yml installs for itself.
RUNNER_APT = ['git', 'curl', 'wget', 'ca-certificates', 'sudo', 'python3-venv', 'python3-pip', 'gh', 'unzip', 'zip', 'xz-utils', 'file', 'rsync', 'procps', 'psmisc', 'tzdata', 'openssh-client', 'fontconfig', 'fonts-dejavu-core']
NODE_VERSION = '24.24.0'      # the runner's node (tests/test_page_tmpl_blank_note.py runs the page template in it)
NODE_URL = f'https://nodejs.org/dist/v{NODE_VERSION}/node-v{NODE_VERSION}-linux-x64.tar.xz'
NODE_SHA = 'e18f625c59096773a08eabc889e41a9b44a265478ca3ad36441b66f8216dde17'
CHECK_REPO_STEP = r'scripts/repo_ci\.sh|tests/check_repo\.py'
INSTALL_STEP = r'\b(apt-get|pip3?)\b[^\n]*\binstall\b'
BUILT = '/opt/ys-ci'      # what the prebuilt image holds (ci/Dockerfile): node, the venv, huggingface_hub, and inputs.sha256 = what it was built from
# pictures (not a CI step): the Playwright image
APT = ['git', 'jq', 'ffmpeg', 'tesseract-ocr', 'wamerican']
PIP = ['playwright==1.66.1', 'huggingface_hub']      # the image's browsers are built for this playwright (pipeline/render/engine/render_env.json)
# seconds one try of a network step of the setup may take (28 Dec 2026: a `git clone` hung a job for 38 minutes while 15 others cloned at once). `install` is a CI install command, which has its own shorter limits inside
NET_LIMIT = dict(clone=120, apt=400, fetch=180, pip=300, install=600, media=900)
NET_TRIES = 3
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
CLIP_PIP = ['onnxruntime==1.23.2', 'tokenizers==0.22.1']
# The same-scene check (pipeline/qa/scene_similarity.py, R19c): without embeddings it looks at nothing. DINOv2 small is in channel/models_allowed.yaml (Apache-2.0).
SCENES_REPO, SCENES_REV = 'facebook/dinov2-small', 'ed25f3a31f01632728cabb09d1542f84ab7b0056'
SCENES_FILES = ['config.json', 'preprocessor_config.json', 'model.safetensors']
# installed in ONE pip command with CLIP_PIP, so these cannot move the note-match runtime (transformers 5.18 pulled tokenizers 0.23 over the pin); 5.12 takes 0.22.1 and needs torchvision
SCENES_PIP = ['torch==2.14.1+cpu', 'torchvision==0.29.1+cpu', 'transformers==5.12.0', '--extra-index-url', 'https://download.pytorch.org/whl/cpu']
# every verdict line a pictures pack owes map.md's header: one that is absent did not run
# the sound checks (mode listen): the versions the workstation heard v6 with
LISTEN_PIP = ['faster-whisper==1.2.1', 'ctranslate2==4.9.5', 'librosa==0.11.0', 'onnxruntime==1.23.2', 'huggingface_hub']
LISTEN_PRELOAD = ('import librosa; from faster_whisper.utils import download_model; [download_model(m) for m in ("small.en", "medium.en")]; '
                  'from huggingface_hub import hf_hub_download as g; [g("Xenova/wav2vec2-base-960h", f) for f in ("vocab.json", "onnx/model.onnx")]')
LISTEN_SIDE = 3      # checks running side by side on the 8 cores
# the pack writes '<NAME> NOTE (...)' only where scene_plan.advisory says these three advise (Albert, 29 Dec 2026): never a red, whatever the line goes on to say
ADVISES = r'^(MOTION|FRAME|SHOTS) NOTE\b'
PACK_LINES = ('PACE', 'INFO', 'FRAME', 'VARIETY', 'UNIQUE', 'ARCHIVE', 'MOTION', 'LAYOUT', 'TEXTFIT', 'COUNT', 'NEARCOPY', 'SCENES', 'SHOTS', 'OCR', 'NOTEMATCH', 'LEGIBILITY')
NOTE_SCREEN_SKIP = 'note_screen NOT RUN: a scene film is built from visuals/SCENES.yaml, and this check reads the picture notes against visuals/spec.py, which is not that film'
# the caches of the model checks go back with the pack: the gates on the workstation read them there (each file is named by the sha of what was read)
CACHES = (('ocr_pictures', '*.json'), ('note_match', '*.json'), ('r19_embeddings', '*.npy'))
LOG_MODES = ('suite', 'shard', 'tests', 'repeat')      # their result comes back in the job log, not through the dataset
LOG_LINE = 980      # characters of the result on one log line
PRELOAD = 'import sys; from huggingface_hub import hf_hub_download as get; [get(sys.argv[1], f, revision=sys.argv[2]) for f in sys.argv[3:]]'


# what a test file really RAN, counted while it runs as a script: every function or method it defines AT ANY DEPTH whose name starts with "test" (or runTest)
# must have been entered (a `def`; docs/CLOUD_GATE.md says which forms are not counted), and it
# must hold some statement to run. Else the run is red. The proof file is written only by this program's own end: a run that leaves early (os._exit) has proved nothing.
RAN = r'''import ast, os, sys, types

def main():
    path, proof = os.path.abspath(sys.argv[1]), sys.argv[2]
    with open(path, 'rb') as f: source = f.read()
    tree = ast.parse(source, path); want, checks, seen, me = set(), set(), set(), os.getpid()
    defs = (ast.FunctionDef, ast.AsyncFunctionDef)
    first = lambda n: min([n.lineno, *[d.lineno for d in n.decorator_list]])      # as the compiled code says it
    refused = []
    def bound(n):      # a courtesy, not a guarantee (docs/CLOUD_GATE.md): a lambda bound straight to a test-like name or attribute
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and isinstance(n.value, ast.Lambda) and any(getattr(x, 'id', getattr(x, 'attr', '')).startswith('test') for x in getattr(n, 'targets', None) or [n.target]): refused.append(n.lineno)
    def walk(node, head):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, ast.ClassDef): walk(n, head + n.name + '.')
            elif isinstance(n, defs):
                if n.name.startswith('test') or n.name == 'runTest': want.add((head + n.name, first(n)))
                elif n.name.startswith('check'): checks.add((head + n.name, first(n)))
                walk(n, head + n.name + '.<locals>.')      # one indent too many must not hide a test
            else:
                bound(n)
                walk(n, head)
    walk(tree, '')
    if refused: print(f'NOTHING RAN: a lambda is bound to a test name (line {min(refused)}): it cannot be counted, write it as def'); sys.exit(1)
    def constant(n):
        if not isinstance(n, (ast.Assign, ast.AnnAssign)): return False
        if n.value is None: return True
        try: ast.literal_eval(n.value); return True
        except ValueError: return False
    idle = not want and all(isinstance(n, (*defs, ast.ClassDef, ast.Pass, ast.Import, ast.ImportFrom)) or constant(n) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) for n in tree.body)
    top = {(n.name, first(n)) for n in tree.body if isinstance(n, defs)}
    if not want: want = checks
    mon = sys.monitoring
    def start(code, at):
        if code.co_filename == path: seen.add((code.co_name, code.co_firstlineno))      # name and first line: a `global` def has another qualified name than the file shows
        return mon.DISABLE
    mon.use_tool_id(4, 'ys-ran'); mon.register_callback(4, mon.events.PY_START, start); mon.set_events(4, mon.events.PY_START)
    sys.argv = [path]; sys.path[0] = os.path.dirname(path)
    module = sys.modules['__main__'] = types.ModuleType('__main__'); module.__file__ = path      # the file is __main__, as when python runs it
    try: exec(compile(source, path, 'exec'), module.__dict__)
    except SystemExit as e:
        if e.code not in (None, 0): raise
    missing = sorted(n for n, line in want if (n.rpartition('.')[2], line) not in seen)
    if not any('test' == n[:4] or n == 'runTest' for n in (w[0].rpartition('.')[2] for w in want)) and top:      # no test* function: its own functions must be what ran
        if not top & seen: missing.append('every top-level function')
        missing += sorted(n for n, line in top - seen if n == 'main')
    if idle or missing:
        print('NOTHING RAN: ' + (('never called: ' + ', '.join(missing[:5])) if missing else 'the file holds nothing to run')); sys.exit(1)
    if os.getpid() == me:
        with open(proof, 'w') as f: f.write('ran')

main()
'''


class Run:
    def __init__(self, work, deadline, env):
        self.work = work; self.log = open(work / 'log.txt', 'a', errors='replace'); self.deadline = deadline; self.env = env; self.steps = []; self.user = None; self.tag = ''; self.open = 0; self.mark = None      # open: test steps that began and did not reach their own end

    def say(self, text):
        # the hub's log client splits lines at these three and then cannot read ANY of the log: the finished result in it would be lost for good
        text = re.sub('[\x85\u2028\u2029]', ' ', text)
        print(text, flush=True); self.log.write(text + '\n'); self.log.flush()

    def sh(self, cmd, cwd=None, limit=None, env=None, user=None):
        """-> (returncode, output). Own process group; killed at the step limit or the job's deadline (returncode None)."""
        shown = cmd if isinstance(cmd, str) else ' '.join(cmd)
        self.say(f'$ {shown}')
        left = max(1, self.deadline - time.time()); limit = min(limit or left, left)
        out = f'{self.log.name}.{threading.get_ident()}.step'      # steps may run side by side (listen)
        with open(out, 'w') as fh:
            p = subprocess.Popen(cmd, shell=isinstance(cmd, str), cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env or self.env, start_new_session=True,
                                 **(dict(user=user, group=user, extra_groups=[]) if user else {}))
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

    def step(self, name, cmd, cwd, limit=None, env=None, failing=None, repo_check=False, proof=None):
        """one check: recorded with its verdict and the lines that say why. A step that did not end by the check's own answer is marked `none` (no verdict, never a red test):
        stopped by the job's own end (also `cut`), killed (out of memory), or, for CI's repo check, ended in repo_ci.sh's setup before any test. A red one is also printed as
        a YS-RED line with this run's tag, so the gate still reads it from the job log when no result arrives."""
        if self.mark: self.mark(); self.mark = None      # began/<tag>, before the FIRST test step: if it raises, no test runs
        self.open += 1
        t0 = time.time(); left = self.deadline - t0; rc, out = self.sh(cmd, cwd=cwd, limit=limit, env=env, user=self.user); ok = rc == 0
        if ok and proof and not proof.exists(): ok, rc, out = False, 1, out + '\nNOTHING RAN: the run ended before its tests could be counted'
        why = [] if ok else (failing or tail)(out)
        if rc is None: why = why + [f'STOPPED: no result inside the time limit ({time.time() - t0:.0f} s)']
        none = None
        if rc is None and (limit is None or left <= limit): none = "stopped at the job's deadline"
        elif rc in (-9, 137): none = 'killed before it ended (out of memory?)'
        elif not ok and repo_check and setup_only(out): none = 'setup failed: no test ran'
        step = dict(name=name, rc=rc, ok=ok, seconds=round(time.time() - t0, 1), failing=why[:80])
        if none:
            step['none'] = none
            if rc is None: step['cut'] = True
        self.steps.append(step)
        if not none or none.startswith('setup'): self.open -= 1      # it reached its own end, or never got to a test
        if not ok and not none: self.say(f'YS-RED {self.tag} ' + json.dumps([name, rc, [l[:200] for l in why[-5:]]]))
        return ok, out


def net(run, what, cmd, kind, clean=None, **kv):
    """a network step of the setup: NET_TRIES tries of NET_LIMIT[kind] seconds, `clean` after each failure. After the last one the job ends: a setup failure, so no verdict, never a red"""
    limit = NET_LIMIT[kind]
    for n in range(1, NET_TRIES + 1):
        run.say(f'network step "{what}": try {n} of {NET_TRIES}, limit {limit} s')
        try: return run.must(cmd, limit=limit, **kv)
        except RuntimeError as e:
            run.say(f'network step "{what}": try {n} of {NET_TRIES} failed or gave no answer in {limit} s ({str(e)[:120]})')
            if clean: clean()
    raise RuntimeError(f'network step "{what}" failed {NET_TRIES} times (limit {limit} s a try): no check ran')

def setup_only(out):
    """did scripts/repo_ci.sh end inside its own setup? It says "repo_ci: setup" before it and names the test command after it"""
    lines = out.split('\n')
    return 'repo_ci: setup' in lines and not any(re.match(r'repo_ci: (?!setup$|FAIL )', l) for l in lines)


def tail(out): return [l for l in out.rstrip().split('\n') if l.strip()][-30:]


def repo_failures(out):
    """tests/check_repo.py prints the 'dur' lines, every failure, then 'tests run (...)': the failures are between them. The installs' output above is not one."""
    lines = out.split('\n'); at = next((i for i, l in enumerate(lines) if l.startswith('tests run (')), None)
    if not at: return tail(out)
    start = max((i + 1 for i, l in enumerate(lines[:at]) if l.startswith('dur tests/')), default=max(0, at - 80))      # no test ran: the lines just above
    return [l for l in lines[start:at] if l.strip()][:80]


def map_failures(text):
    """the verdict lines at the head of a pictures pack's map.md ('PACE FAIL ...', 'INFO NOT RUN ...'), and any check that could not run (it must never pass quietly)"""
    return [l[:300] for l in text.split('\n')[:30] if re.match(r'^([A-Z][A-Z]+) (FAIL\b|NOT RUN\b|.*could not run|.*\b\1: skipped\b)', l)      # a check that crashed reads "X PASS (...): X: skipped"
            and not re.match(ADVISES, l)]


def absent_lines(text):
    """-> a NOT RUN line for every pack check map.md says nothing about (a pack that stopped early, or a check that returned without a word)"""
    return [f'{n} NOT RUN (map.md has no verdict line for it)' for n in PACK_LINES if not re.search(rf'(?m)^{n} (PASS|WARN|NOTE|FAIL|NOT RUN|N/A)\b', text)]


def cpus():
    """the CPUs this job may use: os.cpu_count() is the host's (64 on a cpu-upgrade with 8)"""
    n = len(os.sched_getaffinity(0))
    try:
        quota, period = pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().split()
        if quota != 'max': n = min(n, -(-int(quota) // int(period)))
    except (OSError, ValueError): pass
    return max(1, n)


def scenes_setup(run, repo, video, env):
    """embeddings for the same-scene check, only for a commit that pins the model this job fetches. A failed install, fetch or embed is a setup failure: no verdict, never a red"""
    f = repo / 'pipeline/qa/scene_similarity.py'
    if not f.exists() or SCENES_REV not in f.read_text(): return
    net(run, 'pip: same-scene model libraries', [sys.executable, '-m', 'pip', 'install', '-q', *SCENES_PIP, *CLIP_PIP], 'pip')
    net(run, 'same-scene model download', [sys.executable, '-c', PRELOAD, SCENES_REPO, SCENES_REV, *SCENES_FILES], 'fetch')
    rc, out = run.sh(['python3', 'pipeline/qa/scene_similarity.py', video, '--embed', '--quiet'], cwd=repo, limit=900, env=dict(env, OMP_NUM_THREADS=str(cpus())))
    if rc not in (0, 1) or 'Traceback (most recent call last)' in out: raise RuntimeError('setup step failed: the pictures could not be embedded for the same-scene check')      # 1 is its own FAIL verdict, which the pack states


def ocr_prefix(repo):
    """the dataset folder of the OCR readings, by the reader's version and tesseract's (either changes what is read); None when it cannot be told"""
    f = repo / 'pipeline/qa/ocr_check.py'; v = re.search(r'(?m)^VERSION = (\d+)', f.read_text()) if f.exists() else None
    if not v or not shutil.which('tesseract'): return None
    out = subprocess.run(['tesseract', '--version'], capture_output=True, text=True); t = re.match(r'tesseract (\S+)', out.stdout or out.stderr)
    return f'cache/ocr_pictures/v{v.group(1)}-tesseract-{t.group(1)}' if t else None


def ocr_cache_fetch(run, repo, spec, token, work):
    """the readings of earlier jobs (each named by its picture's sha) into .cache/, so only new or changed pictures are read (all of SpaceX: 8 minutes on 8 CPUs).
    A cache: any trouble here just means reading again. -> the names fetched"""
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


def ocr_cache_keep(repo, work, had):
    """the new readings, set aside for the upload to add to the dataset's folder"""
    prefix = ocr_prefix(repo); new = [f for f in (repo / '.cache/ocr_pictures').glob('*.json') if f.name not in had]
    if not prefix or not new: return
    (work / 'cache_new').mkdir(exist_ok=True)
    for f in new: shutil.copy(f, work / 'cache_new' / f.name)
    (work / 'cache_prefix.txt').write_text(prefix)


def warm_caches(run, repo, video, env):
    """the picture reading (OCR) and the note match side by side before the pack, which then reads their caches. No verdict here: the pack and the steps after it judge"""
    procs = []
    for t in ('ocr_check', 'note_match'):
        if (repo / f'pipeline/qa/{t}.py').exists(): procs.append((t, subprocess.Popen(['python3', f'pipeline/qa/{t}.py', video], cwd=repo, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True)))
    for t, p in procs:
        try: p.wait(timeout=max(1, min(1200, run.deadline - time.time())))
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); run.say(f'{t} warm-up stopped')


def pack_back(repo, packdir, work):
    """the pack goes to work/pack (what is uploaded), with the built pages and the probe film the gates read (pack/pages/) and the model checks' caches (pack/cache.tar.gz: one file, not thousands)"""
    out = work / 'pack'
    if packdir.is_dir(): shutil.copytree(packdir, out, dirs_exist_ok=True)
    for n in ('page.html', 'hook.html', 'meta.json', 'hook_meta.json', 'probe_5fps.mp4', 'probe_5fps.page_sha'):
        f = packdir.with_name(packdir.name + '_work') / n
        if f.is_file(): (out / 'pages').mkdir(parents=True, exist_ok=True); shutil.copy(f, out / 'pages' / n)
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out / 'cache.tar.gz', 'w:gz') as tar:
        for name, pattern in CACHES:
            for f in sorted((repo / '.cache' / name).glob(pattern)):
                if not f.name.endswith(('.tmp', '.tmp.npy')): tar.add(f, f'{name}/{f.name}')


def run_file(run, repo, name, f, limit):
    """one run of one test file, under RAN: green only when what it defines was really run"""
    program, proof = run.work / 'ran.py', run.work / 'ran'
    program.write_text(RAN); proof.unlink(missing_ok=True)
    run.step(name, ['sh', '-c', '"$@"; exit $?', 'sh', 'python3', str(program), f, str(proof)], repo, limit=limit, proof=proof)      # the test's parent is that shell, never the job's pid 1


def run_tests(run, repo, spec):
    for f in spec['files']: run_file(run, repo, f, f, TEST_LIMIT)


def bash(cmd): return ['bash', '-e', '-c', cmd]      # a GitHub `run:` step with no shell named


def prebuilt(spec):
    """True only when this machine is the prebuilt image AND it was built from the inputs of the commit being checked (the launch computed them)"""
    f = pathlib.Path(BUILT) / 'inputs.sha256'; want = spec.get('image_inputs')
    return bool(want) and f.is_file() and f.read_text().strip() == want


def no_tests_setup(cmd):
    """CI's sharded step without the installs it runs first: scripts/repo_ci.sh --test"""
    return re.sub(r'(scripts/repo_ci\.sh)(?=\s|$)(?!\s+--test)', r'\1 --test', cmd)


# ---------- the cloud gate's repeat job (pipeline/cloud_gate.py, docs/CLOUD_GATE.md) ----------
def run_repeat(run, repo, spec):
    """each test file spec['times'] times, one run after the other. A run past spec['limit'] seconds is stopped (rc None): the gate reads that as SLOW. A run stopped by the
    job's own end is marked `cut` (Run.step), and none is started after it: the gate has no verdict for those."""
    for f in spec['files']:
        for k in range(spec['times']):
            if run.deadline - time.time() < 1: return
            run_file(run, repo, f'{f} #{k + 1}', f, spec['limit'])


def ci_setup(run, spec, work, token_free_env):
    """this job made into the GitHub runner: its preinstalled programs, node at the runner's version, a venv for the pip installs, a non-root user with sudo.
    On the prebuilt image all of that is there already."""
    base = pathlib.Path(BUILT) if spec.get('prebuilt') else work
    if not spec.get('prebuilt'):
        net(run, 'apt: runner programs', 'apt-get update -qq && apt-get install -y -qq ' + ' '.join(RUNNER_APT) + ' >/dev/null', 'apt', clean=lambda: run.sh('dpkg --configure -a', limit=120))
        net(run, 'node download', [sys.executable, '-c', FETCH, NODE_URL, NODE_SHA, str(work), 'node.tar.xz'], 'fetch')
        run.must([sys.executable, '-m', 'venv', str(work / 'venv')])
    venv = base / 'venv'
    (work / 'runner_temp').mkdir(exist_ok=True)
    run.env = dict(token_free_env, PATH=f"{venv}/bin:{base}/node-v{NODE_VERSION}-linux-x64/bin:{token_free_env.get('PATH', '')}", CI='true', LANG='C.UTF-8', RUNNER_TEMP=str(work / 'runner_temp'), CHECK_REPO_TEST_LIMIT=str(TEST_LIMIT))


def as_runner(run, spec, work):
    """CI runs as the user `runner` (passwordless sudo), not root: file permissions behave differently for root"""
    user = spec.get('user')
    if not user: return
    run.must(f'id {user} >/dev/null 2>&1 || useradd -m -s /bin/bash {user}')
    run.must(f"echo '{user} ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/{user} && chown -R {user}:{user} {work}")
    run.user = user; run.env = dict(run.env, HOME=f'/home/{user}', USER=user, LOGNAME=user)


def installs(run, spec, repo):
    if not spec.get('prebuilt'):
        for cmd in spec['setup']: net(run, 'CI install', bash(cmd), 'install', cwd=repo, user=run.user)


def run_suite(run, repo, spec, work):
    """every `run:` step of .github/workflows/validate.yml at the commit, in its order (the launch read them: spec['steps']), and its secret scan; on the commit itself, not the pull request's merge commit"""
    net(run, 'gitleaks download', [sys.executable, '-c', FETCH, GITLEAKS_URL, GITLEAKS_SHA, str(work), 'gitleaks.tar.gz'], 'fetch')
    for cmd in spec['steps']:
        if re.search(INSTALL_STEP, cmd):      # CI's installs: a failure is no verdict
            if not spec.get('prebuilt'): net(run, 'CI install', bash(cmd), 'install', cwd=repo, user=run.user)
        else:
            check = re.search(CHECK_REPO_STEP, cmd)      # the repo check says what it ran and how long each file took
            env = dict(run.env, CHECK_REPO_SHARD_OUT=str(work / 'runner_temp/shard-all.json')) if check else None
            step = cmd.split('\n')[0][:100]      # the step's name is CI's command: the plan expects it (cloud_checks.suite_steps), with or without the image
            if check and spec.get('prebuilt'): cmd = no_tests_setup(cmd)
            run.step(step, bash(cmd), repo, limit=None if check else CI_STEP_LIMIT, env=env, failing=repo_failures, repo_check=bool(check))
    # the commits the branch adds to main (a commit already on main: what it brought in)
    p = subprocess.run(['git', '-c', 'safe.directory=*', 'merge-base', 'origin/main', spec['commit']], cwd=repo, capture_output=True, text=True)
    base = p.stdout.strip() if p.returncode == 0 else ''
    if base in ('', spec['commit']): base = spec['commit'] + '~1' if subprocess.run(['git', '-c', 'safe.directory=*', 'rev-parse', '-q', '--verify', spec['commit'] + '~1'], cwd=repo, capture_output=True).returncode == 0 else ''
    rng = f"{base}..{spec['commit']}" if base else spec['commit']
    run.step('gitleaks (secret scan)', [str(work / 'gitleaks'), 'git', '--no-banner', '--redact', '-v', f'--log-opts={rng}', '.'], repo, limit=TEST_LIMIT)


def run_shard(run, repo, spec, work):
    """this job's share of the tests: CI's installs, then CI's own sharded step (spec['run'], from validate.yml at the commit) with the matrix number CI would give it"""
    installs(run, spec, repo)
    env = dict(run.env, SHARD=str(spec['shard']), SHARDS=str(spec['of']))
    cmd = no_tests_setup(spec['run']) if spec.get('prebuilt') else spec['run']
    run.step(f"tests/check_repo.py, shard {spec['shard']}/{spec['of']}", bash(cmd), repo, env=env, failing=repo_failures, repo_check=True)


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
    net(run, 'pip: model libraries', [sys.executable, '-m', 'pip', 'install', '-q', *CLIP_PIP], 'pip')
    net(run, 'model download', [sys.executable, '-c', PRELOAD, CLIP_REPO, CLIP_REV, *CLIP_FILES], 'fetch')


def no_body_voice(video):
    """True only when media.json lists files and none of them is a body narration. Anything unreadable is False: the fetch then says what is wrong."""
    try: files = json.loads((video / 'media.json').read_text())['files']
    except (OSError, ValueError, KeyError, TypeError): return False
    return bool(files) and not any(re.fullmatch(r'voice/(v\d+/(final/)?)?body\.wav', k) for k in files)


def run_pictures(run, repo, spec, token, work, missing, res=None):
    res = {} if res is None else res; res.setdefault('skipped', []); res.setdefault('timings', [])
    video = f"content/{spec['video']}"; scene = bool(spec.get('scene_film'))
    t = [time.time()]
    def lap(name): res['timings'].append([name, round(time.time() - t[0])]); run.say(f'--- {name}: {res["timings"][-1][1]} s'); t[0] = time.time()
    clip_setup(run, repo)
    net(run, 'media fetch', ['python3', 'pipeline/imagery/media_sync.py', 'fetch', video], 'media', cwd=repo, env=dict(run.env, HF_TOKEN=token))
    # a scene film's page is built from the narration itself (word times, lengths): without it the pack has no page
    hook_only = scene and no_body_voice(repo / video)      # the opening stage: no body narration yet, so no page and no pack; the picture readers still run
    if scene and not hook_only: net(run, 'narration fetch', ['python3', 'pipeline/imagery/media_sync.py', 'narration', video], 'media', cwd=repo, env=dict(run.env, HF_TOKEN=token))
    lap('media fetch')
    # YS_RENDER_PYTHON: the job installs playwright into its own python; without this the engine looks for ~/.venvs/render and films nothing
    offline = dict(run.env, HF_HUB_OFFLINE='1', YS_RENDER_PYTHON=sys.executable, YS_OCR_WORKERS=str(cpus()), OMP_THREAD_LIMIT='1',      # everything the checks need is here now
                   YS_FILM_WORKERS=str(max(1, min(4, cpus() // 2))))      # the probe film: a browser and an encoder each
    scenes_setup(run, repo, video, dict(offline, OMP_THREAD_LIMIT=str(cpus()))); lap('same-scene embeddings')
    had = ocr_cache_fetch(run, repo, spec, token, work)
    warm_caches(run, repo, video, offline); lap('OCR and note match, side by side')
    # inside WORK/ under the gates' own name pattern, so the pack's checks find their built page as they do on the workstation (near copies, same scene, shot kinds)
    packdir = repo / 'WORK' / f"pictures_cloud_{spec['video']}"
    if hook_only:
        why = 'pictures_pack NOT RUN: media.json records no body narration (opening stage), so there is no page to build'
        run.say(why); run.steps.append(dict(name='pictures_pack', rc=1, ok=False, seconds=0, failing=[], none=why))
    else:
        run.step('pictures_pack', ['python3', 'pipeline/qa/pictures_pack.py', video, str(packdir), '--work', str(packdir) + '_work'], repo, env=offline); lap('pictures pack')
        m = packdir / 'map.md'; text = m.read_text() if m.exists() else ''
        bad = absent_lines(text) + map_failures(text); s = run.steps[-1]
        if bad:
            s.update(ok=False, failing=s['failing'] + bad)
            if not s.get('none'): run.say(f'YS-RED {run.tag} ' + json.dumps([s['name'], s['rc'], bad[-5:]]))
    def absent(tool):      # a named check that is missing: a step that did not pass, and no red
        missing.append(f'pipeline/qa/{tool}.py')
        run.steps.append(dict(name=tool, rc=1, ok=False, seconds=0, failing=[], none=f'pipeline/qa/{tool}.py is not in this commit'))
    for tool in ('note_screen', 'ocr_check', 'note_match'):
        if tool == 'note_screen' and scene: res['skipped'].append(NOTE_SCREEN_SKIP); run.say(NOTE_SCREEN_SKIP); continue
        if not (repo / f'pipeline/qa/{tool}.py').exists(): absent(tool); continue
        extra = [] if tool == 'note_screen' else ['--out', str(work / 'pack')]
        run.step(tool, ['python3', f'pipeline/qa/{tool}.py', video, *extra], repo, limit=1200, env=offline)
    if not (repo / 'pipeline/qa/legibility.py').exists(): absent('legibility')      # it needs the built page, so it runs inside the pack (map.md)
    ocr_cache_keep(repo, work, had)
    pack_back(repo, packdir, work); lap('the other checks and the results')


def run_listen(run, repo, spec, token, work, res=None):
    """every sound check of the narration (pipeline/qa/listen_all.py), side by side. A step is ok only when its report names the sound; a check that did not run is `none`
    (no verdict, never a red, never a pass); only scrap_check's own FAIL is a red. The reports and status.json go back in pack/listen/."""
    res = {} if res is None else res; res.setdefault('skipped', []); res.setdefault('timings', [])
    t = [time.time()]
    def lap(name): res['timings'].append([name, round(time.time() - t[0])]); run.say(f'--- {name}: {res["timings"][-1][1]} s'); t[0] = time.time()
    video = f"content/{spec['video']}"; out = work / 'pack/listen'; out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(repo / 'pipeline/qa'))
    import listen_all
    todo = listen_all.plan(str(repo / video), str(out), spec.get('date'))
    net(run, 'listen models', [sys.executable, '-c', LISTEN_PRELOAD], 'media', env=dict(run.env, HF_TOKEN=token)); lap('models')
    refused = {}      # listen_review1:L1: a refused sound may already be on the disk with the right sha256; its checks still do not run
    for sound in sorted({c['sound'] for c in todo if c['sha']}):
        try: net(run, f'sound: {sound}', ['python3', 'pipeline/imagery/media_sync.py', 'narration', video, sound], 'media', cwd=repo, env=dict(run.env, HF_TOKEN=token))
        except RuntimeError as e: refused[sound] = f'voice/{sound} could not be fetched, or was refused: {e}'[:300]; run.say(refused[sound])
    lap('sound fetch')
    if run.mark: run.mark(); run.mark = None
    env = dict(run.env, HF_HUB_OFFLINE='1', OMP_NUM_THREADS=str(max(2, cpus() // LISTEN_SIDE)))
    def one(c):
        t0 = time.time(); rc, text, heard = None, '', None
        f = repo / video / 'voice' / c['sound']
        if c['why_not']: state, why = 'NOT RUN', c['why_not']
        elif c['sound'] in refused: state, why = 'NOT RUN', refused[c['sound']]
        else:
            if f.is_file(): heard = hashlib.sha256(f.read_bytes()).hexdigest()
            if heard == c['sha']: rc, text = run.sh(c['cmd'], cwd=repo, env=env, limit=1500)
            state, why = listen_all.judge(c, rc, heard)
        step = dict(name=c['name'], rc=rc, ok=state == 'DONE', seconds=round(time.time() - t0, 1), failing=[] if state == 'DONE' else (tail(text)[-8:] if text else []) + [f'{state}: {why}'])
        if state == 'NOT RUN': step['none'] = 'NOT RUN: ' + why; res['skipped'].append(f"{c['name']} NOT RUN: {why}")
        if state == 'FOUND': run.say(f'YS-RED {run.tag} ' + json.dumps([c['name'], rc, [why]]))
        report = pathlib.Path(c['report']).name
        return step, dict(name=c['name'], state=state, why=why, sound=c['sound'], key=c['key'], sha=c['sha'], report=report if state != 'NOT RUN' else None, seconds=step['seconds'])
    with concurrent.futures.ThreadPoolExecutor(LISTEN_SIDE) as pool: done = list(pool.map(one, todo))
    run.steps += [s for s, _ in done]
    (out / 'status.json').write_text(json.dumps([r for _, r in done], indent=1)); lap('the checks, side by side')


def versions(run):
    v = dict(python=platform.python_version(), machine=platform.machine(), cpus=os.cpu_count(), kernel=platform.release())
    for name, cmd in (('ffmpeg', 'ffmpeg -version | head -1'), ('node', 'node --version'), ('apt', 'dpkg-query -W ' + ' '.join(sorted({*APT, *RUNNER_APT}))), ('pip', 'python3 -m pip freeze')):
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=run.env); v[name] = p.stdout.strip().split('\n') if name in ('apt', 'pip') else p.stdout.strip()
    return v


def main():
    t0 = time.time(); token = os.environ.pop('HF_TOKEN', '')
    spec = json.loads(os.environ.pop('SPEC')); work = pathlib.Path(spec.get('work', '/w')); work.mkdir(parents=True, exist_ok=True); repo = work / 'repo'
    run = Run(work, t0 + spec['timeout'] - 180, dict(os.environ))      # 3 minutes are kept for the upload: a slow check still reports
    run.tag = spec['tag']
    res = dict(tag=spec['tag'], key=spec['key'], commit=spec['commit'], check=spec['check'], image=spec['image'], error=None, missing=[], skipped=[], timings=[])
    run.mark = lambda: put(spec, token, [(f"began/{spec['tag']}", b'began')], f"{spec['tag']} begins")
    try:
        if spec['mode'] == 'pictures':
            net(run, 'apt: picture programs', 'apt-get update -qq && apt-get install -y -qq ' + ' '.join(APT) + ' >/dev/null', 'apt', clean=lambda: run.sh('dpkg --configure -a', limit=120))
        elif spec['mode'] == 'listen':
            net(run, 'apt: sound programs', 'apt-get update -qq && apt-get install -y -qq git ffmpeg >/dev/null', 'apt', clean=lambda: run.sh('dpkg --configure -a', limit=120))
        else:
            spec['prebuilt'] = prebuilt(spec)
            if spec.get('image_inputs'): run.say("prebuilt image: nothing to install" if spec['prebuilt'] else "NOTE: this image was not built from this commit's inputs: installing as usual")
            ci_setup(run, spec, work, run.env)
            hub = str(pathlib.Path(BUILT if spec['prebuilt'] else work) / 'hub')
            if not spec['prebuilt']: net(run, 'pip: upload library', [sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', '--target', hub, 'huggingface_hub'], 'pip')      # for the upload only: not in the venv the checks use
            sys.path.append(hub)
        net(run, 'git clone', ['git', 'clone', '-q', spec['url'], str(repo)], 'clone', clean=lambda: shutil.rmtree(repo, ignore_errors=True))      # a half-made folder would fail the next try
        run.must(['git', 'checkout', '-q', '-B', spec['branch'], spec['commit']], cwd=repo)
        if spec['mode'] == 'pictures':
            reqs = [a for f in ('requirements-tests.txt', 'requirements-render.txt') if (repo / f).exists() for a in ('-r', f)]
            net(run, 'pip: requirements', [sys.executable, '-m', 'pip', 'install', '-q', *reqs, *PIP], 'pip', cwd=repo)
            run_pictures(run, repo, spec, token, work, res['missing'], res)
        elif spec['mode'] == 'listen':
            net(run, 'pip: requirements', [sys.executable, '-m', 'pip', 'install', '-q', '-r', 'requirements-tests.txt', *LISTEN_PIP], 'pip', cwd=repo)
            run_listen(run, repo, spec, token, work, res)
        else:
            as_runner(run, spec, work)
            if spec['mode'] == 'suite': run_suite(run, repo, spec, work)
            elif spec['mode'] == 'shard': run_shard(run, repo, spec, work)
            else:
                installs(run, spec, repo)
                if spec['mode'] == 'repeat': run_repeat(run, repo, spec)
                else: run_tests(run, repo, spec)
        res['versions'] = versions(run)
    except Exception as e:
        res['error'] = f'{type(e).__name__}: {e}'[:500]; run.say(res['error'])
    res['shard'], res['durations'] = report_of(work, spec)
    res['pack'] = sorted(p.relative_to(work).as_posix() for p in (work / 'pack').rglob('*') if p.is_file())      # this run's files: the dataset folder may also hold an earlier run's
    reds = sum(not s['ok'] and not s.get('none') for s in run.steps)
    res.update(reds=reds, open=run.open, steps=run.steps, ok=not res['error'] and bool(run.steps) and all(s['ok'] for s in run.steps), seconds=round(time.time() - t0, 1))
    run.log.close(); (work / 'result.json').write_text(json.dumps(res, indent=1))
    try:
        if spec['mode'] in LOG_MODES: emit(spec, res, token)
        upload(spec, work, token)
        print('RESULT PRINTED' if spec['mode'] in LOG_MODES else 'RESULT UPLOADED', 'PASS' if res['ok'] else 'FAIL', flush=True)
    finally: print(f"YS-END {spec['tag']} reds={reds} open={run.open}", flush=True)      # the log's end line, result sent or not: without it the log proves nothing (cloud_checks.read_log)


def put(spec, token, files, message):
    """[(path in the dataset, bytes or local path)] in one commit; tried until the hub says it has it, 8 times"""
    from huggingface_hub import CommitOperationAdd, HfApi
    ops = [CommitOperationAdd(path_in_repo=p, path_or_fileobj=x) for p, x in files]
    for n in range(8):      # shards of one suite commit to the same dataset at about the same time: the hub refuses all but one
        try:
            HfApi(token=token).create_commit(spec['dataset'], ops, repo_type='dataset', commit_message=message); return
        except Exception:
            if n == 7: raise
            time.sleep(10 + random.random() * 20)


def emit(spec, res, token):
    """the result, printed in the job's own log: cloud_checks.read_block is the reader. The steps' full output is above it already; only the lines that say why are repeated,
    each cut to 1000 characters, and never the token (taken out before the cut, so no piece of it stays)"""
    hide = lambda l: l.replace(token, '***') if token else l
    res = dict(res, steps=[dict(s, failing=[hide(l)[:1000] for l in s['failing']]) for s in res['steps']])
    text = json.dumps(res)
    if token: text = text.replace(token, '***')
    data = base64.b64encode(gzip.compress(text.encode())).decode(); tag = spec['tag']
    lines = [data[i:i + LOG_LINE] for i in range(0, len(data), LOG_LINE)]
    block = [f'YS-RESULT-BEGIN {tag} {hashlib.sha256(data.encode()).hexdigest()} {len(lines)}', *[f'YS-R {tag} {l}' for l in lines], f'YS-RESULT-END {tag}']
    print('\n' + '\n'.join(block), flush=True)      # the leading newline: a test's last output may not end its line


def upload(spec, work, token):
    """pictures only (a log mode has printed its result): the result and the log under the run's OWN tag, which nothing writes over; log.txt and the pictures also in the check's folder, for people"""
    if spec.get('mode') in LOG_MODES: return
    files = [(f"runs/{spec['tag']}.json", str(work / 'result.json')), (f"runs/{spec['tag']}.log.txt", str(work / 'log.txt')), (f"{spec['dir']}/log.txt", str(work / 'log.txt'))]
    files += [(f"{spec['dir']}/{p.relative_to(work).as_posix()}", str(p)) for p in sorted((work / 'pack').rglob('*')) if p.is_file()]
    kept = work / 'cache_prefix.txt'
    if kept.exists(): files += [(f'{kept.read_text()}/{f.name}', str(f)) for f in sorted((work / 'cache_new').glob('*.json'))]
    put(spec, token, files, f"{spec['dir']}: {spec['tag']}")


if __name__ == '__main__': main()
