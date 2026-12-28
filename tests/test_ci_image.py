"""The prebuilt image of the Hugging Face check jobs: pipeline/ci_image.py, its part of pipeline/cloud_checks.py and pipeline/cloudjobs/run_check.py, ci/Dockerfile,
ci/image.lock and .github/workflows/ci-image.yml. FAKE HUB and a FAKE REGISTRY on 127.0.0.1. Nothing is spent. A stale lock never fails here (a WARN).
Run: python3 tests/test_ci_image.py"""
import hashlib, http.server, importlib.util, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, urllib.error
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'pipeline'), str(ROOT / 'scripts')]
import yaml
import cloud_checks, ci_image
import test_cloud_checks as box      # its scratch repo with its own origin and a fake hub
from test_cloud_checks import expect, git, FAILS

HEAD = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


class Registry:
    """anonymous pull of one image: token, manifest by tag or digest, config blob. `how` breaks it one way."""
    def __init__(self, inputs, how='ok'):
        self.how = how; self.asked = 0
        self.blob = json.dumps({'config': {'Labels': {ci_image.LABEL: inputs}}}).encode()
        self.man = json.dumps({'config': {'digest': 'sha256:' + hashlib.sha256(self.blob).hexdigest()}}).encode()
        self.digest = 'sha256:' + hashlib.sha256(self.man).hexdigest()
        reg = self
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                reg.asked += 1
                if reg.how.isdigit(): self.send_response(int(reg.how)); self.end_headers(); return
                if reg.how == 'hang': time.sleep(3)
                if self.path.startswith('/token'): body = b'{"token": "t"}'
                elif '/manifests/' in self.path: body = reg.man + (b' ' if reg.how == 'swapped' else b'')
                else: body = reg.blob + (b' ' if reg.how == 'badblob' else b'')
                self.send_response(200); self.end_headers(); self.wfile.write(body)
        self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); self.srv.daemon_threads = True
        self.url = f'http://127.0.0.1:{self.srv.server_address[1]}'
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()


def with_registry(reg, fn):
    old = ci_image.REGISTRY, ci_image.PROBE; ci_image.REGISTRY = reg.url; ci_image.PROBE = 1
    os.environ['no_proxy'] = os.environ['NO_PROXY'] = '127.0.0.1'
    try: return fn()
    finally: ci_image.REGISTRY, ci_image.PROBE = old


def test_context_is_ci_s_own_lines_and_the_dockerfile_has_no_list():
    setup = cloud_checks.ci_plan(HEAD)[0]; files, args = ci_image.context(HEAD, setup)
    own = yaml.safe_load((ROOT / '.agent-team.yaml').read_text())['ci_setup'].strip()
    scripts = [files[n].strip() for n in sorted(files) if n.startswith('setup-')]
    expect(scripts == [c.strip() for c in setup] and own in scripts, f'the image runs exactly the commands a job runs, ci_setup among them: {len(scripts)}')
    expect({'requirements-tests.txt', 'requirements-agent-team.txt', 'Dockerfile'} <= set(files), f'the requirements files (also one named inside another) are in the context: {sorted(files)}')
    docker = '\n'.join(l for l in (ROOT / 'ci/Dockerfile').read_text().split('\n') if not l.startswith('#'))
    packages = re.search(r'P="([^"]+)"', own).group(1).split()
    expect(packages and not [p for p in packages if re.search(rf'(?<![\w-]){re.escape(p)}(?![\w-])', docker)], 'no ci_setup package is written into the Dockerfile: one source')
    expect(re.findall(r'apt-get install ([^&|>\n]*)', docker) == ['-y -qq python3 $RUNNER_APT '], f'the only apt list is the runner\'s: {re.findall(r"apt-get install ([^&|>]*)", docker)}')
    expect(len(re.findall(r'pip3? install', docker)) == 1 and 'huggingface_hub' in docker, 'the only pip line of its own is the upload library')
    expect(re.search(r'(?m)^FROM ubuntu:26\.04@sha256:[0-9a-f]{64}$', docker) and cloud_checks.CI_IMAGE == 'ubuntu:26.04', 'the base is the image the jobs use now, pinned')


def test_hash_follows_every_input_and_nothing_else():
    setup = cloud_checks.ci_plan(HEAD)[0]; base = ci_image.context(HEAD, setup); h = ci_image.inputs_hash(*base)
    for name in base[0]:
        files = dict(base[0]); files[name] += '\n# x'
        expect(ci_image.inputs_hash(files, base[1]) != h, f'a change in {name} changes the hash')
    for key in base[1]: expect(ci_image.inputs_hash(base[0], dict(base[1], **{key: base[1][key] + 'x'})) != h, f'a change in {key} changes the hash')
    expect(ci_image.inputs_of(HEAD, setup + ['apt-get install -y zip']) != h, 'another install step changes the hash')
    expect(ci_image.inputs_of(HEAD, setup) == h, 'the same inputs give the same hash')


def lock_reader(text):
    """read_at with ci/image.lock replaced: text None = no lock"""
    real = ci_image.read_at
    return lambda sha, path: text if path == ci_image.LOCK else real(sha, path)


def chosen(text, reg):
    setup = cloud_checks.ci_plan(HEAD)[0]; real = ci_image.read_at; ci_image.read_at = lock_reader(text)
    try: return with_registry(reg, lambda: ci_image.choose(HEAD, setup, 'somewhere'))
    finally: ci_image.read_at = real


def test_choose_every_way_it_cannot_use_the_image():
    want = ci_image.inputs_of(HEAD, cloud_checks.ci_plan(HEAD)[0]); ok = Registry(want)
    lock = json.dumps({'digest': ok.digest, 'inputs': want})
    img, h, line = chosen(lock, ok); expect(img == f'ghcr.io/{ci_image.NAME}@{ok.digest}' and h == want and 'prebuilt image' in line, f'a good lock: {img} {line}')
    n0 = ci_image.inputs_of(HEAD)
    _, _, line = chosen(json.dumps({'digest': ok.digest, 'inputs': '0' * 64}), ok); expect('behind the requirements' in line and 'installs as usual' in line, f'the job says why: {line} {n0[:8]}')
    cases = [('no lock', None, ok), ('damaged lock', '{', ok), ('not a digest', json.dumps({'digest': 'latest', 'inputs': want}), ok),
             ('a digest with another image written after it', json.dumps({'digest': ok.digest + ' evil/img', 'inputs': want}), ok),
             ('other inputs', json.dumps({'digest': ok.digest, 'inputs': '0' * 64}), ok),
             ('the digest is gone', lock, Registry(want, '404')), ('the package is private', lock, Registry(want, '401')), ('the registry is broken', lock, Registry(want, '503')),
             ('the registry hangs', lock, Registry(want, 'hang')), ('another manifest comes back', lock, Registry(want, 'swapped')), ('a config that is not the manifest\'s', lock, Registry(want, 'badblob'))]
    other = Registry('1' * 64); cases.append(('the image was built from other inputs', json.dumps({'digest': other.digest, 'inputs': want}), other))
    for why, text, reg in cases:
        t0 = time.time(); img, h, line = chosen(text, reg)
        expect(img is None and h == '' and 'installs as usual' in line, f'{why}: must install as usual, got {img} {line}')
        expect(time.time() - t0 < 10, f'{why}: the answer is bounded ({time.time() - t0:.0f} s)')
    expect(ci_image.choose('0' * 40, [], 'somewhere')[0] is None, 'a commit nothing can be read from never raises')
    real = ci_image.git; ci_image.git = lambda *a: subprocess.CompletedProcess(a, 128, '', 'down') if a[0] == 'ls-remote' else real(*a)
    try: img, h, line = ci_image.choose(HEAD, []); expect(img is None and 'origin could not be asked' in line, f'origin not answering: install as usual: {line}')
    finally: ci_image.git = real


def test_check_of_the_lock():
    setup = cloud_checks.ci_plan(HEAD)[0]; want = ci_image.inputs_of(HEAD, setup)
    def judged(text):
        real = ci_image.read_at; ci_image.read_at = lock_reader(text)
        try: return ci_image.check(HEAD, setup)
        finally: ci_image.read_at = real
    lock = lambda h: json.dumps({'digest': 'sha256:' + 'a' * 64, 'inputs': h})
    expect(judged(lock(want)) == ([], ['ci/image.lock matches the inputs']), 'a matching lock is fine')
    p, n = judged(lock('0' * 64)); expect(not p and 'WARN' in n[0] and 'BEHIND' in n[0] and 'ci_image.py lock' in n[0], f'a stale lock warns loudly and never fails main: {p} {n}')
    p, n = judged(None); expect(not p and 'WARN' in n[0], f'no lock: a WARN: {p} {n}')
    expect(judged('{')[0], 'a damaged lock is a problem')


def test_an_install_step_the_hash_cannot_see():
    setup = cloud_checks.ci_plan(HEAD)[0]
    for step in ('bash scripts/session.sh && sudo apt-get install -y zip', 'pip install -e .', 'pip install .', 'pip3 install -q ./scripts', 'python3 scripts/adapter.py check; pip install -q pyyaml'):
        try: ci_image.context(HEAD, setup + [step]); expect(False, f'{step!r}: a change there would not change the hash, so no image may be used')
        except ci_image.Unusable: pass
    expect(ci_image.context(HEAD, setup), 'the real steps are covered')


def test_the_lock_in_this_tree():
    problems, notes = ci_image.check(HEAD)
    print('\n'.join(notes), flush=True)
    expect(not problems, '; '.join(problems))


def scratch():
    """box.Repo plus ci/, a lock on origin/main that matches, and the copy's ci_image pointed at a fake registry"""
    R = box.Repo(); shutil.copytree(ROOT / 'ci', R.r / 'ci', ignore=shutil.ignore_patterns('image.lock'))
    for f in ROOT.glob('requirements*.txt'): shutil.copy(f, R.r / f.name)
    git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'ci')
    sha = git(R.r, 'rev-parse', 'HEAD')
    out = subprocess.run([sys.executable, str(R.r / 'pipeline/ci_image.py'), 'inputs'], cwd=R.r, capture_output=True, text=True)
    R.want = out.stdout.strip(); expect(re.fullmatch('[0-9a-f]{64}', R.want), f'inputs of the scratch repo: {out.stderr[-500:]}')
    R.reg = Registry(R.want)
    p = R.r / 'pipeline/ci_image.py'; p.write_text(p.read_text().replace("REGISTRY = f'https://{HOST}'", f"REGISTRY = '{R.reg.url}'").replace('PROBE = 30 ', 'PROBE = 2 '))
    (R.r / 'ci/image.lock').write_text(json.dumps({'digest': R.reg.digest, 'inputs': R.want}))
    git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'lock'); git(R.r, 'push', '-q', 'origin', 'main'); git(R.r, 'fetch', '-q', 'origin')
    return R


def another(R, *push):
    """a new pushed commit: a green or a red is for good, so each new case needs one"""
    (R.r / 'note.txt').write_text(str(time.time_ns())); git(R.r, 'add', '-A'); git(R.r, 'commit', '-qm', 'next'); git(R.r, 'push', '-q', 'origin', *(push or ['main']))


def test_the_launch():
    R = scratch(); env = dict(no_proxy='127.0.0.1', NO_PROXY='127.0.0.1'); built = f'ghcr.io/{ci_image.NAME}@{R.reg.digest}'
    fake = R.d / 'fake/huggingface_hub/__init__.py'; text = fake.read_text(); began = "if top == 'began' and jobs:"
    expect(began in text, 'the stand-in hub still has its start marker line')
    fake.write_text(text.replace(began, "if top == 'began' and jobs and _word('began', 'yes') == 'yes':"))
    one = lambda *a: R.run('tests', 'tests/test_a.py', *a, **env)
    last = lambda: (R.jobs()[-1]['image'], json.loads(R.jobs()[-1]['env']['SPEC']))
    R.set('stage', 'RUNNING'); rc, out = one(); image, spec = last()
    expect(rc == 3 and image == built and spec['image'] == built and spec['image_inputs'] == R.want, f'the job runs the image by digest: rc {rc} {out[-700:]}')
    R.reg.how = '503'; rc, out = one()
    expect(rc == 3 and len(R.jobs()) == 1, f'the registry going down between two calls must not buy a second job: {len(R.jobs())} {out[-500:]}')
    R.reg.how = 'ok'; R.set('stage', 'ERROR'); R.set('result', 'none'); R.set('began', 'no'); rc, out = one('--again'); image, spec = last()
    expect(len(R.jobs()) == 2 and image == 'ubuntu:26.04' and 'image_inputs' not in spec and 'gave no verdict' in out, f'a check whose job died on the image is run again without it: {image} {out[-700:]}')
    R.set('stage', 'COMPLETED'); R.set('result', 'pass'); R.set('began', 'yes')
    another(R); rc, out = one(); expect(rc == 0 and last()[0] == built, f'a new commit uses the image again: rc {rc} {out[-700:]}')
    another(R); rc, out = one('--no-image'); expect(rc == 0 and last()[0] == 'ubuntu:26.04' and '--no-image' in out, f'--no-image: rc {rc} {out[-500:]}')
    another(R); R.reg.how = '401'; rc, out = one()
    expect(rc == 0 and last()[0] == 'ubuntu:26.04' and 'installs as usual' in out, f'a private package: a slower run, not a failure: rc {rc} {out[-500:]}')
    R.reg.how = 'ok'; another(R); n = len(R.jobs()); rc, out = R.run('suite', **env)
    expect(len(R.jobs()) > n + 2 and all(j['image'] == built for j in R.jobs()[n:]), f'every job of a suite runs the image: {[j["image"][:20] for j in R.jobs()[n:]]} {out[-500:]}')
    R.run('pictures', f'content/{box.NAME}', **env); expect(last()[0] == cloud_checks.IMAGE, 'pictures keep their own image')
    # the author tries to choose the judge: a lock on the branch only, pointing at an image of his own
    git(R.r, 'checkout', '-q', '-b', 'mine'); (R.r / 'ci/image.lock').write_text(json.dumps({'digest': 'sha256:' + 'a' * 64, 'inputs': R.want}))
    another(R, 'mine'); rc, out = one(); expect(last()[0] == built, f"the lock is main's, not the branch's: {last()[0]} {out[-500:]}")
    # nor by moving the local tracking ref, and there is no option that names another place
    another(R, 'mine'); git(R.r, 'update-ref', 'refs/remotes/origin/main', 'HEAD'); rc, out = one()
    expect(last()[0] == built, f"origin itself is asked, not the local ref: {last()[0]} {out[-500:]}")
    n = len(R.jobs()); rc, out = one('--image-lock', 'HEAD'); expect(rc == 2 and len(R.jobs()) == n, f'no option points the lock elsewhere: rc {rc} {out[-300:]}')
    # a work copy whose tracking ref is old (or gone) still reads today's lock
    another(R, 'mine'); git(R.r, 'update-ref', '-d', 'refs/remotes/origin/main'); rc, out = one(); expect(last()[0] == built, f'a stale work copy: {out[-500:]}')


def test_the_registry_is_never_asked_under_the_paid_job_lock():
    """every other launch on the machine waits on that lock"""
    import contextlib, types, huggingface_hub
    C, P = cloud_checks, cloud_checks.paidjob
    held, asked, ran = [], [], []
    @contextlib.contextmanager
    def locked():
        held.append(1)
        try: yield
        finally: held.pop()
    def start(api, create=None, **kw): create('t', {}); return dict(adopted=False, job_id='j', tag='t')
    slots = [C.make_slot('a' * 40, C.job_source(), n, 'tests', {}, {}, ['tests/test_a.py']) for n in ('one', 'two')]
    seen = {s['check']: types.SimpleNamespace(state='ABSENT', jobs=[]) for s in slots}
    api = types.SimpleNamespace(run_job=lambda **k: ran.append(k), create_repo=lambda *a, **k: None)
    old = P.locked, P.start, C.jobs_known, C.prices, C.ci_image.choose, C.ci_plan, huggingface_hub.__dict__.get('get_token')
    P.locked, P.start, C.jobs_known, C.prices = locked, start, lambda *a: ({}, []), lambda api: {'cpu-upgrade': 0.0005}
    C.ci_image.choose = lambda *a: asked.append(bool(held)) or ('img@sha256:x', 'h', 'line')
    C.ci_plan = lambda sha: ([], [], None); C._CHOSEN.clear(); huggingface_hub.get_token = lambda: 'x'
    try: notes = C.launch(api, 'a' * 40, 'b', 'u', C.job_source(), slots, seen, False, False)
    finally:
        P.locked, P.start, C.jobs_known, C.prices, C.ci_image.choose, C.ci_plan, huggingface_hub.get_token = old; C._CHOSEN.clear()
    expect(not notes and asked == [False], f'asked once for both jobs, outside the lock: {asked} {notes}')
    expect([k['image'] for k in ran] == ['img@sha256:x'] * 2 and all(json.loads(k['env']['SPEC'])['image_inputs'] == 'h' for k in ran), f'both jobs get the image: {[k["image"] for k in ran]}')
    expect([s['image'] for s in slots] == [C.CI_IMAGE] * 2, 'the slot, and so its key, never names the prebuilt image')


# ---------- inside the job ----------
def in_job(mode, matching):
    """run_check.main() with every command recorded instead of run -> (commands, spec, result)"""
    m = load(ROOT / 'pipeline/cloudjobs/run_check.py', f'rc_{mode}_{matching}')
    d = pathlib.Path(tempfile.mkdtemp(prefix='ys_ciimg_job_')); built = d / 'built'; built.mkdir(); (built / 'inputs.sha256').write_text('a' * 64 + '\n')
    (d / 'w/repo').mkdir(parents=True)
    m.BUILT = str(built); cmds = []
    def sh(self, cmd, **kw): cmds.append(cmd if isinstance(cmd, str) else ' '.join(cmd)); self.env_seen = kw.get('env') or self.env; return 0, ''
    m.Run.sh = sh; m.upload = lambda *a: None; m.put = lambda *a: None; m.versions = lambda run: {}
    spec = dict(tag='t', key='k', commit='c' * 40, check='x', image='i', mode=mode, user='runner', url='u', branch='b', timeout=600, work=str(d / 'w'), image_inputs='a' * 64 if matching else 'b' * 64,
                setup=['sudo apt-get install -y jq && pip install -r requirements-agent-team.txt', 'sudo apt-get install -y ffmpeg'], files=['tests/test_a.py'], times=1, limit=300, shard=1, of=2,
                run='CHECK_REPO_SHARD="$SHARD/$SHARDS" bash scripts/repo_ci.sh', steps=['sudo apt-get install -y jq', 'python scripts/adapter.py check', 'bash scripts/repo_ci.sh'])
    old = os.environ.get('SPEC'); os.environ['SPEC'] = json.dumps(spec); path = list(sys.path)
    try: m.main()
    finally:
        sys.path[:] = path
        if old is None: os.environ.pop('SPEC', None)
        else: os.environ['SPEC'] = old
    res = json.loads((d / 'w/result.json').read_text()); shutil.rmtree(d, True)
    return cmds, str(built), res


def test_the_job():
    for mode in ('tests', 'repeat', 'shard', 'suite'):
        cmds, built, res = in_job(mode, True); text = '\n'.join(cmds)
        installs = [c for c in cmds if re.search(r'apt-get|pip[^\n]*install|node\.tar|-m venv', c)]
        expect(not res['error'] and not installs, f'{mode} on the matching image installs nothing: {installs} {res["error"]}')
        if mode in ('shard', 'suite'): expect('bash scripts/repo_ci.sh --test' in text, f'{mode}: repo_ci.sh must not set up again: {text[-600:]}')
        else: expect('tests/test_a.py' in text, f'{mode}: the test runs: {text}')
        if mode == 'suite': names = [s['name'] for s in res['steps']]; expect(names == cloud_checks.suite_steps(['sudo apt-get install -y jq', 'python scripts/adapter.py check', 'bash scripts/repo_ci.sh']), f'on the image each step keeps the name the plan expects, or a green run reads as no verdict: {names}')
        cmds, built, res = in_job(mode, False); text = '\n'.join(cmds)
        expect('apt-get update' in text and '-m venv' in text and '--target' in text and ('apt-get install -y jq' if mode == 'suite' else 'requirements-agent-team.txt') in text, f'{mode} on an image of other inputs installs as before: {text[:600]}')
        expect('--test' not in text, f'{mode}: with installs, repo_ci.sh sets up as before')
    m = load(ROOT / 'pipeline/cloudjobs/run_check.py', 'rc_names')
    expect(m.no_tests_setup('bash scripts/repo_ci.sh --test --fast') == 'bash scripts/repo_ci.sh --test --fast', 'never --test twice')
    expect(not m.prebuilt({'image_inputs': ''}) and not m.prebuilt({}), 'no hash asked, or none on the machine: not prebuilt')
    expect(re.search(r'/opt/ys-ci/', (ROOT / 'ci/Dockerfile').read_text()) and m.BUILT == '/opt/ys-ci' and f'{m.BUILT}/venv' in (ROOT / 'ci/Dockerfile').read_text(), 'the job looks where the image puts things')


def test_build():
    """the builder: an image that is there is left alone, unless forced or the registry cannot say"""
    want = ci_image.inputs_of(HEAD)
    def built(reg, **kw):
        ran = []; with_registry(reg, lambda: ci_image.build(HEAD, True, run=lambda cmd, **k: ran.append(cmd), **kw)); return ran
    expect(built(Registry(want)) == [], 'an image of these inputs exists: nothing is built')
    for why, reg, kw in (('forced', Registry(want), dict(force=True)), ('none there', Registry(want, '404'), {}), ('the registry is down', Registry(want, '503'), {}), ('the tag holds other inputs', Registry('1' * 64), {})):
        ran = built(reg, **kw)
        expect(len(ran) == 1 and '--push' in ran[0] and f'{ci_image.LABEL}={want}' in ran[0], f'{why}: built, labelled with the inputs: {ran}')
    def fail(cmd, **k): raise subprocess.CalledProcessError(1, cmd)
    try: with_registry(Registry(want, '404'), lambda: ci_image.build(HEAD, True, run=fail)); expect(False, 'a failed docker build must raise, so the workflow goes red')
    except subprocess.CalledProcessError: pass


def test_only_main_publishes():
    flows = {p.name: yaml.safe_load(p.read_text()) for p in (ROOT / '.github/workflows').glob('*.yml')}
    w = flows['ci-image.yml']; on = w.get('on', w.get(True))
    expect(set(on) == {'push', 'workflow_dispatch'} and on['push']['branches'] == ['main'], f'only a push to main or a run by hand: {on}')
    expect(all(j.get('if') == "github.ref == 'refs/heads/main'" for j in w['jobs'].values()), 'every job refuses another branch')
    writers = [n for n, d in flows.items() for p in [d.get('permissions')] + [j.get('permissions') for j in d['jobs'].values()] if p == 'write-all' or (isinstance(p, dict) and p.get('packages') == 'write')]
    expect(writers == ['ci-image.yml'], f'no other workflow may write packages: {writers}')
    expect('secrets.' not in (ROOT / '.github/workflows/ci-image.yml').read_text(), 'no secret but the run\'s own token')
    for f in ('ci/Dockerfile', 'requirements*.txt', '.agent-team.yaml', 'pipeline/cloudjobs/run_check.py', '.github/workflows/validate.yml'):
        expect(f in on['push']['paths'], f'a change of {f} on main must start the build')


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_') and callable(fn): fn()
    print('\n'.join(FAILS) if FAILS else 'ci image checks: all good')
    sys.exit(1 if FAILS else 0)
