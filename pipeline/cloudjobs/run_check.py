"""run_check.py: the program INSIDE the Hugging Face CPU job of pipeline/cloud_checks.py (docs/CLOUD_CHECKS.md). Its source is sent with the job (`python3 -c`), so the commit being
checked need not contain it. It clones the public repo at one commit, sets up what the check needs, runs it (suite and tests: CI's runner and CI's own commands, from the launch), and uploads result.json + log.txt (+ the pictures pack) to the
private dataset under checks/<commit>/<check>/. It exits 0 whenever result.json was uploaded (pass or fail is IN the file). The token is taken out of the environment before any
repo code runs; only the media fetch and the upload get it. Env: SPEC (json), HF_TOKEN (secret)."""
import json, os, pathlib, platform, random, re, shlex, signal, subprocess, sys, time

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
ROW_MIN_S = 60      # guard table: the least time an edited test gets (else three times what the unchanged run took)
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
    """the verdict lines at the head of a pictures pack's map.md ('PACE FAIL ...', 'INFO FAIL ...'), and any check that could not run (it must never pass quietly)"""
    return [l[:300] for l in text.split('\n')[:30] if re.match(r'^([A-Z][A-Z]+) (FAIL\b|.*could not run|.*\b\1: skipped\b)', l)]      # a check that crashed reads "X PASS (...): X: skipped"


def run_tests(run, repo, spec):
    for f in spec['files']: run.step(f, ['python3', f], repo, limit=TEST_LIMIT)


def bash(cmd): return ['bash', '-e', '-c', cmd]      # a GitHub `run:` step with no shell named


# ---------- the cloud gate's two kinds of job (pipeline/cloud_gate.py, docs/CLOUD_GATE.md) ----------
def run_repeat(run, repo, spec):
    """each test file spec['times'] times, one run after the other. A run past spec['limit'] seconds is stopped (rc None): the gate reads that as SLOW. A run stopped by the
    job's own end is marked `cut`, and none is started after it: the gate has no verdict for those."""
    for f in spec['files']:
        for k in range(spec['times']):
            if run.deadline - time.time() < 1: return
            run.step(f'{f} #{k + 1}', ['python3', f], repo, limit=spec['limit'])
            if run.steps[-1]['rc'] is None and run.deadline - time.time() < 5: run.steps[-1]['cut'] = True


def sweep(user):
    """kill what a test left running as `user` and collect every dead child -> how many were collected. This program is the job's first process: one that never
    waits keeps each dead orphan as a zombie, and one runaway row then fills the process limit so every later row fails at fork (24 Dec 2026: 99 rows lost)."""
    if user:
        try: subprocess.run(['pkill', '-KILL', '-u', user], capture_output=True)
        except OSError: pass
        time.sleep(0.2)
    n = 0
    while True:
        try: pid, _ = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError: break
        if pid == 0: break
        n += 1
    return n


def shell(run, cmd, cwd=None):
    """a command of the job's own housekeeping, AS the test user (root must not leave files the tests cannot write) -> (exit code, output, errors)"""
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, env=run.env, **(dict(user=run.user, group=run.user, extra_groups=[]) if run.user else {}))
    return p.returncode, p.stdout, p.stderr


class Rows:
    """Where the guard table runs a test: every run gets a clean copy of the commit's work tree with its own HOME and TMPDIR, always at the same path. The copy the job cloned is
    never edited; after each run it is checked to be as it was (git status, and no new name in .git), and what the run left in /tmp or running is removed."""
    def __init__(self, run, repo):
        self.run, self.repo = run, repo
        self.place = repo.parent / 'row'; self.home0 = repo.parent / 'home0'
        self.home = pathlib.Path(run.env['HOME']) if run.user else None
        if self.home: self.must(f'rm -rf "{self.home0}" && cp -a "{self.home}/." "{self.home0}" && rm -rf "{self.home0}/.cache/pip"')      # HOME as the job's setup left it, without pip's downloads
        self.before = self.state()

    def must(self, cmd, cwd=None):
        rc, out, err = shell(self.run, cmd, cwd)
        if rc: raise RuntimeError(f'a clean copy could not be made or checked (exit {rc}): {err[-200:]}')
        return out

    def state(self):
        return self.must('git -c safe.directory=* status --porcelain --ignored --untracked-files=all && ls -A .git', self.repo)

    def fresh(self):
        d = self.place; src = self.repo
        self.must(f'chmod -R u+w "{d}" 2>/dev/null; rm -rf "{d}" && mkdir -p "{d}/repo/.git" "{d}/tmp" "{d}/home" && '
                  f'tar -C "{src}" --exclude=./.git/objects -cf - . | tar -C "{d}/repo" -xf - && '
                  f'{{ cp -al "{src}/.git/objects" "{d}/repo/.git/objects" 2>/dev/null || {{ rm -rf "{d}/repo/.git/objects" && cp -a "{src}/.git/objects" "{d}/repo/.git/objects"; }}; }}')
        if self.home: self.must(f'cp -a "{self.home0}/." "{d}/home"')
        return d / 'repo'

    def env(self, env):
        return dict(env, HOME=str(self.place / 'home'), TMPDIR=str(self.place / 'tmp'), PYTHONDONTWRITEBYTECODE='1')

    def test(self, t, limit, row=None):
        """one run of test file t, on the commit as it is or with the one edit of `row` -> (exit code, output, seconds, cut by the job's end)"""
        copy = self.fresh(); tmp0 = set(os.listdir('/tmp')) if self.run.user else set()
        if row:
            f = copy / row['file']; raw = f.read_bytes(); f.write_bytes(raw[:row['start']] + row['text'].encode() + raw[row['end']:])
        t0 = time.time()
        try: rc, out = self.run.sh(['python3', '-B', t], cwd=copy, limit=limit, env=self.env(self.run.env), user=self.run.user); cut = self.run.deadline - time.time() < 5
        except OSError as e: rc, out, cut = 98, f'{type(e).__name__}: {e}', False
        secs = time.time() - t0
        sweep(self.run.user)
        if self.run.user:
            left = sorted(set(os.listdir('/tmp')) - tmp0)
            if left: shell(self.run, 'rm -rf ' + ' '.join(shlex.quote('/tmp/' + n) for n in left))
        now = self.state()
        if now != self.before: raise RuntimeError(f'the cloned copy is not as it was after a run of {t}: {now[-200:]}')
        return rc, out, secs, cut


def edit_broke(out, row):
    """did the edit itself break the program (not a test catching what it took out)? A name the edited statement would have bound is missing, or the edited file cannot be read."""
    lines = out.split('\n')
    for k in range(len(lines) - 1, -1, -1):
        m = re.match(r'(NameError|UnboundLocalError|SyntaxError|IndentationError|ImportError|ModuleNotFoundError)\b(.*)', lines[k])
        if not m: continue
        kind, rest = m.groups()
        if kind in ('SyntaxError', 'IndentationError'):
            at = next((l for l in reversed(lines[:k]) if l.startswith('  File "')), '')
            return row['file'] in at and ', in ' not in at      # the reader's own complaint names no function
        name = re.search(r"(?:name|variable|cannot import name) '(\w+)'", rest)
        return bool(name) and name.group(1) in [*row.get('binds', []), *(['__import__'] if '__import__' in row['text'] else [])]
    return False


def root_listing(at='/'):
    """the names in "/" (read without a fork), or None when they cannot be read: that is NOT a changed listing"""
    try: return sorted(os.listdir(at))
    except OSError: return None


def row_verdict(rc, out, cut, row=None):
    """one run of a test against an edited file -> (result, why). RED only for a test that ran and failed, or ran past its own limit, and not because the edit broke the program."""
    if rc == 0: return 'STILL GREEN', ''
    if rc == 98: return 'UNKNOWN (98)', 'the test could not be started: ' + out[:120]
    if rc is None: return ('NOT RUN', 'the job reached its own time limit during this row') if cut else ('RED', 'time limit: the test did not end')
    if row and edit_broke(out, row): return 'EDIT INVALID', 'the edit itself broke the program, a fault of the generator: ' + next((l for l in reversed(out.split('\n')) if 'Error' in l), '')[:120]
    return 'RED', ([l.strip() for l in out.split('\n') if re.match(r'\s*(FAIL|not ok)\b|.*(FAILED|AssertionError)', l)] or [f'exit {rc}'])[0][:160]


def run_guards(run, repo, spec, root='/'):
    """the guard-removal table: each row is one edit made from the diff by cloud_gate.py. Every test the rows ask for runs on the unedited commit before the first row and again
    after the last, and each row runs in its own clean copy. -> rows [{i, end, test, why, seconds}].
      RED          a test green on the unedited commit both times went red with the edit, twice
      STILL GREEN  every test of the row ran the edit and passed, and every one was green on the unedited commit both times
      NO VERDICT   otherwise: a test of the row is not green unedited (it is never left out in silence), or red once and green once with the same edit
      EDIT INVALID the edit broke the program itself. UNKNOWN (98), NOT RUN, ESCAPE: no answer, no time, something written into "/"."""
    try:
        import ctypes; ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)      # PR_SET_CHILD_SUBREAPER: orphans come to this process, which collects them (sweep)
    except Exception: pass
    where, root0, rows = Rows(run, repo), root_listing(root), []
    tests = sorted({t for m in spec['rows'] for t in m['tests']}); before, took = {}, {}
    for t in tests:
        if run.deadline - time.time() < 60: before[t] = 'no time left to run it'; continue
        rc, out, took[t], cut = where.test(t, TEST_LIMIT)
        before[t] = '' if rc == 0 else 'cut by the job' if cut else f'exit {rc}: ' + ' / '.join(tail(out)[-2:])[:100]
    after_needs = sum(took.values()) + 30      # kept for the second unedited run of every test

    def of(t, m):
        """one test against one edit -> (result, why); a RED is run again, and only two reds are a RED"""
        limit = max(ROW_MIN_S, 3 * took[t])
        rc, out, _, cut = where.test(t, limit, m); end, why = row_verdict(rc, out, cut, m)
        if end != 'RED': return end, why
        rc, out, _, cut = where.test(t, limit, m); again, _ = row_verdict(rc, out, cut, m)
        if again == 'RED': return end, why
        return (again, 'red once, then no answer') if again != 'STILL GREEN' else ('NO VERDICT', 'red once and green once with the same edit: ' + why[:80])

    for m in spec['rows']:
        if run.deadline - time.time() < after_needs + 60: break      # the rows left are NOT RUN: the gate gives no verdict for them
        t0 = time.time(); row = dict(i=m['i'], end='RUNNER ERROR', test='', why='no test was named for this row')
        path = repo / m['file']; raw = path.read_bytes()
        try:
            if raw[m['start']:m['end']].decode()[:120] != m['was']: raise ValueError('the file is not the one the edit was made from')
            compile(raw[:m['start']] + m['text'].encode() + raw[m['end']:], m['file'], 'exec')
        except (SyntaxError, ValueError) as e: row['why'] = f'the edit does not compile: {e}'[:160]
        else:
            unsure, green = None, 0
            for t in m['tests']:
                if before[t]: continue
                end, why = of(t, m)
                if end == 'RED': row.update(end=end, why=why, test=t); unsure = None; break
                if end == 'STILL GREEN': green += 1; continue
                unsure = dict(end=end, why=why, test=t)
                if end == 'NOT RUN': break
            if row['end'] != 'RED':
                red = next((t for t in m['tests'] if before[t]), None)
                if unsure: row.update(unsure)
                elif red: row.update(end='NO VERDICT', why=f'this test is not green on the unedited commit ({before[red]})', test=red)
                elif green: row.update(end='STILL GREEN', why='')
        now = root_listing(root)
        if now is None or root0 is None: row.update(end='UNKNOWN (98)', why='the listing of / could not be made: not an escape, the result of this row is unknown')
        elif now != root0: row.update(end='ESCAPE', why='the listing of / changed during this row: ' + ', '.join(sorted(set(now) ^ set(root0)))[:120])
        row['seconds'] = round(time.time() - t0, 1); rows.append(row)
        run.say(f"ROW {m['i']} {row['end']} {m['file']}:{m['line']} {m['kind']} [{row['test']}] {row['why']}"[:300])
        if row['end'] in ('ESCAPE', 'NOT RUN'): break

    after = {}
    for t in tests:
        if before[t]: continue
        if run.deadline - time.time() < 10: after[t] = 'no time left to run it'; continue
        rc, out, _, cut = where.test(t, min(TEST_LIMIT, max(ROW_MIN_S, 3 * took[t])))
        after[t] = '' if rc == 0 else 'cut by the job' if cut else f'exit {rc}'
    by = {m['i']: m['tests'] for m in spec['rows']}
    for row in rows:
        if row['end'] not in ('RED', 'STILL GREEN'): continue
        for t in [row['test']] if row['end'] == 'RED' else by[row['i']]:
            if after.get(t): row.update(end='NO VERDICT', why=f'this test was not green on the unedited commit after the rows ({after[t]})', test=t); run.say(f"ROW {row['i']} {row['end']} {row['why']}"[:300])
    run.steps.append(dict(name=f"guard rows: {len(rows)} of {len(spec['rows'])}", rc=0, ok=len(rows) == len(spec['rows']), seconds=round(sum(r['seconds'] for r in rows), 1), failing=[]))
    return rows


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
    v = dict(python=platform.python_version(), machine=platform.machine(), cpus=os.cpu_count(), kernel=platform.release())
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
                if spec['mode'] == 'repeat': run_repeat(run, repo, spec)
                elif spec['mode'] == 'guards': res['rows'] = run_guards(run, repo, spec)
                else: run_tests(run, repo, spec)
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
    for n in range(8):      # shards of one suite commit to the same dataset at about the same time: the hub refuses all but one
        try:
            HfApi(token=token).create_commit(spec['dataset'], ops, repo_type='dataset', commit_message=f"{spec['dir']}: {spec['tag']}"); return
        except Exception:
            if n == 7: raise
            time.sleep(10 + random.random() * 20)


if __name__ == '__main__': main()
