#!/usr/bin/env python3
"""ci_image.py: the prebuilt image of the Hugging Face check jobs (docs/CLOUD_CHECKS.md "The prebuilt image"). It only ever saves time: anything wrong with
the image, the lock or the registry means the job installs as before, and says so.

  python3 pipeline/ci_image.py inputs          the input hash of HEAD
  python3 pipeline/ci_image.py build [--push] [--force]  build the image of HEAD (.github/workflows/ci-image.yml, on main)
  python3 pipeline/ci_image.py lock [--tag T]  write ci/image.lock from the registry (default tag inputs-<hash of HEAD>)
  python3 pipeline/ci_image.py check           exit 1 when ci/image.lock is damaged; a stale lock is a WARN (jobs install as before)

Input hash: ci/Dockerfile, the requirements files, CI's install commands and `ci_setup` as the job runs them, RUNNER_APT and node (run_check.py)."""
import argparse, hashlib, importlib.util, json, pathlib, posixpath, re, subprocess, sys, tempfile, threading, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOST = 'ghcr.io'
NAME = 'alcharles1980-design/youtube-studio-ci'      # fixed here: the lock chooses a digest of THIS package, never another image
REGISTRY = f'https://{HOST}'
LOCK = 'ci/image.lock'
# the lock a job trusts is the one on origin's main, asked of origin itself: not a branch's, not a stale or hand-set tracking ref, and no option to point elsewhere
LABEL = 'ys.ci.inputs'
ASK = 10      # seconds for one request
PROBE = 30      # seconds for the whole question "can this image be used"
ACCEPT = 'application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'


class Unusable(Exception):
    pass


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, timeout=ASK * 3)


def read_at(sha, path):
    r = git('show', f'{sha}:{path}')
    return r.stdout if r.returncode == 0 else None


def run_check_constants():
    spec = importlib.util.spec_from_file_location('run_check_constants', ROOT / 'pipeline/cloudjobs/run_check.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return dict(RUNNER_APT=' '.join(m.RUNNER_APT), NODE_URL=m.NODE_URL, NODE_SHA=m.NODE_SHA)


def context(sha, setup=None):
    """-> ({file name: text} of the build context, build args). `setup`: cloud_checks.ci_plan(sha)[0], the install commands a job would run"""
    if setup is None:
        import cloud_checks
        setup = cloud_checks.ci_plan(sha)[0]
    if not setup: raise Unusable('the commit has no install commands')
    files = {}
    def need(path):
        text = read_at(sha, path)
        if text is None: raise Unusable(f'{path} is not in commit {sha[:12]}')
        files[path] = text
        return text
    need('ci/Dockerfile'); files['Dockerfile'] = files.pop('ci/Dockerfile')
    wanted = [f for c in setup for f in re.findall(r'(?:^|\s)(?:-r|--requirement)[ =]+([\w./-]+)', c)]
    while wanted:
        path = posixpath.normpath(wanted.pop())
        if path.startswith(('/', '..')): raise Unusable(f'requirements file outside the repo: {path}')
        if path in files: continue
        wanted += [posixpath.join(posixpath.dirname(path), f) for f in re.findall(r'(?m)^\s*(?:-r|-c|--requirement|--constraint)[ =]+([\w./-]+)', need(path))]
    for cmd in setup:      # anything else of the repo that an install step uses would change without changing the hash, and the job would skip it
        if re.search(r'\bpip3?\b[^\n;&|]*\binstall\b[^\n;&|]*\s(-e|--editable|\.|\./\S*)(\s|$)', cmd): raise Unusable('an install step installs the repo itself: not covered by the input hash')
        for word in set(re.findall(r'[\w./-]*[./][\w./-]*', cmd)):
            path = posixpath.normpath(word)
            if path not in files and not path.startswith(('/', '.')) and git('cat-file', '-t', f'{sha}:{path}').stdout.strip() == 'blob':
                raise Unusable(f'an install step uses {path}, which the input hash does not cover')
    for i, cmd in enumerate(setup, 1): files[f'setup-{i:02d}.sh'] = cmd.rstrip('\n') + '\n'
    return files, run_check_constants()


def inputs_hash(files, args):
    h = hashlib.sha256()
    for part in [json.dumps(args, sort_keys=True)] + [x for n in sorted(files) for x in (n, files[n])]: h.update(part.encode() + b'\0')
    return h.hexdigest()


def inputs_of(sha, setup=None):
    return inputs_hash(*context(sha, setup))


# ---------- the registry (anonymous: the package has to be public, or the job could not pull it either) ----------
def _get(url, headers, auth=''):
    req = urllib.request.Request(url, headers=headers)
    if auth: req.add_unredirected_header('Authorization', 'Bearer ' + auth)      # a blob redirects to a signed URL that refuses a second credential
    with urllib.request.urlopen(req, timeout=ASK) as r: return r.read(4_000_000), r.headers


def image_info(ref):
    """-> (digest, inputs label) of the image at a tag or digest; raises when it cannot be pulled without a secret"""
    token = json.loads(_get(f'{REGISTRY}/token?scope=repository:{NAME}:pull&service={HOST}', {})[0])['token']
    body, head = _get(f'{REGISTRY}/v2/{NAME}/manifests/{ref}', {'Accept': ACCEPT}, token)
    digest = 'sha256:' + hashlib.sha256(body).hexdigest()
    if ref.startswith('sha256:') and ref != digest: raise Unusable('the registry answered with another image')
    cfg = json.loads(body)['config']['digest']
    blob = _get(f'{REGISTRY}/v2/{NAME}/blobs/{cfg}', {}, token)[0]
    if 'sha256:' + hashlib.sha256(blob).hexdigest() != cfg: raise Unusable('the image config does not match its digest')
    return digest, (json.loads(blob).get('config') or {}).get('Labels', {}).get(LABEL, '')


def bounded(fn, seconds=None):
    """fn(), cut after `seconds` even when a server trickles"""
    out = []
    def run():
        try: out.append((True, fn()))
        except BaseException as e: out.append((False, e))
    t = threading.Thread(target=run, daemon=True); t.start(); t.join(PROBE if seconds is None else seconds)
    if not out: raise TimeoutError(f'no answer in {PROBE if seconds is None else seconds} s')
    if not out[0][0]: raise out[0][1]
    return out[0][1]


def parse_lock(text):
    """-> {digest, inputs}; Unusable when damaged"""
    try: d = json.loads(text)
    except ValueError: raise Unusable(f'{LOCK} is not JSON')
    if not isinstance(d, dict) or not re.fullmatch(r'sha256:[0-9a-f]{64}', str(d.get('digest'))) or not re.fullmatch(r'[0-9a-f]{64}', str(d.get('inputs'))):
        raise Unusable(f'{LOCK} needs "digest": "sha256:<64 hex>" and "inputs": "<64 hex>"')
    return d


def main_tip():
    """-> the commit origin's main is at now"""
    r = git('ls-remote', 'origin', 'refs/heads/main')
    if r.returncode or not r.stdout.strip(): raise Unusable('origin could not be asked where its main is')
    tip = r.stdout.split()[0]
    if git('cat-file', '-e', tip + '^{commit}').returncode:
        git('fetch', '-q', '--no-tags', 'origin', 'refs/heads/main')
        if git('cat-file', '-e', tip + '^{commit}').returncode: raise Unusable('origin\'s main could not be fetched')
    return tip


def choose(sha, setup, lock_ref=None):
    """-> (image by digest, input hash, line to print); (None, '', why not) when the job has to install as usual. Never raises."""
    try:
        text = read_at(lock_ref or main_tip(), LOCK)
        if text is None: raise Unusable(f'no {LOCK} on origin\'s main')
        lock = parse_lock(text)
        want = inputs_of(sha, setup)
        if lock['inputs'] != want: raise Unusable(f'the image is behind the requirements or install steps ({LOCK} on origin\'s main is for other inputs)')
        _, label = bounded(lambda: image_info(lock['digest']))
        if label != want: raise Unusable('the image at that digest was built from other inputs')
        image = f'{HOST}/{NAME}@{lock["digest"]}'
        return image, want, f'prebuilt image {image[:len(HOST) + len(NAME) + 20]}... (installs skipped)'
    except Exception as e:
        why = str(e) if isinstance(e, Unusable) else f'the registry could not give the image ({type(e).__name__}: {str(e)[:100]})'
        return None, '', f'no prebuilt image: {why}. The job installs as usual (slower, same result).'


def check(sha, setup=None, lock_ref=None):
    """-> (problems, notes) of the lock in commit `sha`. Only a damaged lock is a problem. A stale lock only makes jobs slower (they install as before), so it is a
    loud WARN and never turns main red: the image of new inputs can only be built after they have merged."""
    text = read_at(lock_ref or sha, LOCK)
    if text is None: return [], [f'WARN: no {LOCK}: every job installs as before']
    try: lock = parse_lock(text)
    except Unusable as e: return [str(e)], []
    if lock['inputs'] == inputs_of(sha, setup): return [], [f'{LOCK} matches the inputs']
    return [], [f'WARN: THE IMAGE IS BEHIND THE INSTALL INPUTS: jobs install as before (slower, same result). After main has built the new image: python3 pipeline/ci_image.py lock, and ship {LOCK}']


def write_context(folder, files, args):
    for name, text in files.items():
        p = pathlib.Path(folder) / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    (pathlib.Path(folder) / 'inputs.sha256').write_text(inputs_hash(files, args) + '\n')


def build(sha, push, tag_prefix='inputs', run=subprocess.run, force=False):
    """-> the image's tag. With push, an image of these inputs that is already there is left alone (force: build it again)."""
    files, args = context(sha); want = inputs_hash(files, args)
    tag = f'{tag_prefix}-{want[:32]}'; ref = f'{HOST}/{NAME}:{tag}'
    if push and not force:
        try:
            digest, label = bounded(lambda: image_info(tag))
            if label == want: print(f'already built: {ref} ({digest})'); return tag
        except Exception as e: print(f'no image of these inputs seen ({type(e).__name__}): building')
    with tempfile.TemporaryDirectory(prefix='ys-ci-context-') as t:
        write_context(t, files, args)
        cmd = ['docker', 'buildx', 'build', '--provenance=false', '--label', f'{LABEL}={want}', '--label', 'org.opencontainers.image.source=https://github.com/alcharles1980-design/youtube-studio',
               '--tag', ref, '--push' if push else '--load']
        for k, v in args.items(): cmd += ['--build-arg', f'{k}={v}']
        run([*cmd, t], check=True, timeout=1800)
    return tag


def write_lock(digest, want):
    p = ROOT / LOCK; p.parent.mkdir(exist_ok=True); tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(digest=digest, inputs=want), indent=1) + '\n'); tmp.replace(p)


def main(argv):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=('inputs', 'build', 'lock', 'check')); a.add_argument('--push', action='store_true'); a.add_argument('--force', action='store_true'); a.add_argument('--tag', default='')
    o = a.parse_args(argv)
    sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        sha = git('rev-parse', 'HEAD').stdout.strip()
        if o.cmd == 'inputs': print(inputs_of(sha))
        elif o.cmd == 'build': print(build(sha, o.push, force=o.force))
        elif o.cmd == 'lock':
            want = inputs_of(sha); digest, label = bounded(lambda: image_info(o.tag or f'inputs-{want[:32]}'))
            if label != want: raise Unusable('that image was built from other inputs than HEAD\'s: lock not written')
            write_lock(digest, want); print(f'wrote {LOCK}: {digest}')
        else:
            problems, notes = check(sha)
            print('\n'.join(problems + notes)); return 1 if problems else 0
    except Exception as e:
        print(f'ci_image: {type(e).__name__}: {e}', file=sys.stderr); return 2
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
