#!/usr/bin/env python3
"""cloud_checks.py: run a heavy check of one PUSHED commit on a Hugging Face CPU job and bring the verdict back (docs/CLOUD_CHECKS.md; Albert, 22 Dec 2026: cloud first).

  python3 pipeline/cloud_checks.py suite                         everything CI runs, split into jobs side by side as CI splits it (--shards: default CI's count + 1; 1 = one job)
  python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py   those test files
  python3 pipeline/cloud_checks.py pictures content/<folder>     media fetch, pictures pack, note / OCR / legibility checks
  --accept-lost TAG "why": a run that left no result and no end line may have been red; with this recorded word, and then --again, it is run again
  options: --commit REF (default HEAD)  --wait S (poll up to S seconds, default 480)  --again (pay for it again on purpose)  --timeout S  --flavor F

Exit: 0 passed, 1 the check failed, 2 no verdict (refused, the job broke, or its result could not be fetched), 3 still running: run the SAME command again (it polls that job;
it never launches another). What a job's end means is decided in one place, outcome(): a red test seen in the result or in the job log is FAIL; setup that failed, a job that
died or was stopped is no verdict, never a red test; a result that cannot be fetched is pending, and nothing, not even --again, pays for that job again.
One run record, launch-once / adopt, ESTIMATE and ACTUAL rows, the money guard and the off switch are pipeline/paidjob.py's (also: paidjob.py status | reconcile | abandon TAG).
Each job has a timeout; its worst case (price x timeout) must be under $0.50. The job's program is pipeline/cloudjobs/run_check.py."""
import argparse, glob, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile, time, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import paidjob, spend_guard
import ci_shards      # CI's own split and its own "every file ran in exactly one shard" verdict (one shard logic)

DATASET = 'Greattests/youtube-studio-media'
IMAGE = 'mcr.microsoft.com/playwright/python:v1.66.1-noble'      # pictures
CI_IMAGE = 'ubuntu:26.04'      # suite and tests: what validate.yml's `ubuntu-latest` is (22 Dec 2026)
CI_RUNNERS = ('ubuntu-latest', 'ubuntu-26.04')
# actions of validate.yml the job stands in for: checkout = the clone, gitleaks = the pinned release, upload-artifact = only shares files between CI jobs
CI_USES = ('actions/checkout', 'gitleaks/gitleaks-action', 'actions/upload-artifact')
# CI's cache of apt's .deb files: the job here has no GitHub cache and installs as usual. Skipped ONLY in exactly this form (any other path, or another
# command writing a step output, is refused): a cache restored elsewhere could change what the tests read
APT_CACHE_PATH = '~/.cache/ys-apt'
APT_CACHE_ID = 'echo "id=$ImageOS-$ImageVersion" >> "$GITHUB_OUTPUT"'
BOOT = 'command -v python3 >/dev/null || (apt-get update -qq && apt-get install -y -qq python3 >/dev/null) || exit 1; exec python3 -c "$0"'      # ubuntu:26.04 has no python
KIND = spend_guard.TEST_KIND      # 'check': the one kind of job the money guard lets book under REPO_VIDEO
REPO_VIDEO = spend_guard.TEST_LINE      # 'repo-checks': the name the run record and cost rows use for a check that belongs to no video; the money guard gives that name its own line
PRICE_MIN = {'cpu-basic': 0.000167, 'cpu-upgrade': 0.0005, 'cpu-xl': 0.016667, 'cpu-performance': 0.031667}      # $ a minute (22 Dec 2026; used only when HfApi().list_jobs_hardware() is not reachable)
JOB_CAP_USD = 0.50
TIMEOUT = {'suite': 5400, 'shard': 2700, 'tests': 1200, 'pictures': 3600, 'repeat': 3600}      # repeat: the cloud gate's job (pipeline/cloud_gate.py)
EXPECTED_MIN = {'suite': 60, 'shard': 18, 'tests': 4, 'pictures': 20, 'repeat': 8}      # only for the estimate on the ESTIMATE row
POLL = 15


class NoVerdict(Exception):
    pass


class Pending(NoVerdict):
    """the job ended and its answer cannot be read now: look again later, never launch or pay again"""
    def __init__(self, said, log=None): super().__init__(said); self.log = log


class Lost(NoVerdict):
    """the job ended and left no readable result: `log` is its job log, `result` None (no file) or UNREADABLE"""
    def __init__(self, said, log, result=None): super().__init__(said); self.log, self.result = log, result


UNREADABLE, UNFETCHED = 'a result file that cannot be read', 'a result that could not be downloaded'


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def origin_heads_with(sha):
    """-> branch names at origin whose tip is or contains sha, asked of origin itself: a clone's tracking refs may cover only main, or be stale"""
    r = git('ls-remote', '--heads', 'origin')
    if r.returncode: raise NoVerdict('origin could not be asked (git ls-remote): ' + r.stderr.strip()[-200:] + ' Nothing was launched.')
    heads = {ref.removeprefix('refs/heads/'): tip for tip, ref in (l.split('\t') for l in r.stdout.splitlines() if l)}
    on = [b for b, tip in heads.items() if tip == sha]
    if on: return on
    here = lambda tip: git('cat-file', '-e', tip + '^{commit}').returncode == 0
    missing = [b for b, tip in heads.items() if not here(tip)]
    if missing: git('fetch', '-q', '--no-tags', 'origin', *[f'refs/heads/{b}' for b in missing])
    return [b for b, tip in heads.items() if here(tip) and git('merge-base', '--is-ancestor', sha, tip).returncode == 0]


def ci_plan(sha):
    """-> (install commands, every command, the sharded step or None) of the CI workflow AT THE COMMIT, so the job cannot drift from CI. Anything this cannot reproduce is
    refused, never skipped. The sharded step is {cmd: CI's own command, setup: the installs before it, shards: CI's count}."""
    import yaml
    def read(path):
        r = git('show', f'{sha}:{path}')
        if r.returncode: raise NoVerdict(f'{path} is not in commit {sha[:12]}: nothing to copy CI from. Nothing was launched.')
        return yaml.safe_load(r.stdout) or {}
    wf = read('.github/workflows/validate.yml')
    def no(why): raise NoVerdict(f'REFUSED: .github/workflows/validate.yml {why}, which the cloud job does not reproduce. Teach pipeline/cloud_checks.py (ci_plan) first. Nothing was launched.')
    def env_ok(e, where):
        if set(e or {}) - {'SHARD', 'SHARDS'}: no(f'sets env {", ".join(sorted(set(e) - {"SHARD", "SHARDS"}))} on {where}')
    env_ok(wf.get('env'), 'the workflow')
    if 'defaults' in wf: no('has workflow-level defaults (shell or working directory)')
    cmds = []; sharded = None
    for name, job in wf['jobs'].items():
        steps = job.get('steps') or []
        if any(str(s.get('uses', '')).startswith('actions/download-artifact@') for s in steps):      # the gate job: it judges what the other jobs did (merge() does that here)
            more = [s['run'] for s in steps if 'run' in s and 'needs.*.result' not in str(s.get('env')) and not re.fullmatch(r'python3 scripts/ci_shards\.py verify[^\n;&|]*', s['run'].strip())]
            if more: no(f'job {name} gathers the artifacts and also runs {more[0][:60]!r}')
            continue
        if job.get('runs-on') not in CI_RUNNERS: no(f'job {name} runs on {job.get("runs-on")!r} (the job here is {CI_IMAGE})')
        extra = set(job) - {'runs-on', 'steps', 'strategy', 'permissions', 'name', 'timeout-minutes', 'env', 'needs'}
        if extra: no(f'job {name} has {", ".join(sorted(extra))}')
        env_ok(job.get('env'), f'job {name}')
        for s in steps:
            if set(s) - {'name', 'run', 'uses', 'with', 'env', 'id'}: no(f'has a step with {", ".join(sorted(set(s) - {"name", "run", "uses", "with", "env", "id"}))}')
            if 'uses' in s:
                if s['uses'].split('@')[0] == 'actions/cache' and (s.get('with') or {}).get('path') == APT_CACHE_PATH: continue
                if s['uses'].split('@')[0] not in CI_USES: no(f'uses {s["uses"]}')
                continue
            cmd = s['run'].strip()
            if cmd == APT_CACHE_ID and not s.get('env'): continue      # names the runner image for the cache key
            if re.search(CHECK_REPO_STEP, cmd) and 'CHECK_REPO_SHARD' in cmd:      # CI splits the test files over jobs; so does the suite here, with this very command
                count = (wf.get('env') or {}).get('SHARDS')
                if set(s.get('env') or {}) != {'SHARD'} or '${{' in cmd or not isinstance(count, int) or ((job.get('strategy') or {}).get('matrix') or {}).get('shard') != list(range(1, count + 1)):
                    no(f'splits the repo check in a way this does not know (job {name}: env SHARD, SHARDS and the matrix 1..SHARDS are expected)')
                sharded = dict(cmd=cmd, shards=count); cmd = 'bash scripts/repo_ci.sh'      # for the one-job suite: all shards = the whole run
            else:
                env_ok(s.get('env'), f'the step {cmd[:60]!r}')
                if re.search(r'\$\{?GITHUB_(OUTPUT|ENV|PATH)\b', cmd): no(f'has a step that hands values to later steps {cmd[:60]!r}')
                if '${{' in cmd or re.search(r'\$\{?SHARDS?\b', cmd): no(f'has an expression in the step {cmd[:60]!r}')
            if cmd not in cmds: cmds.append(cmd)
    setup = [c for c in cmds if re.search(r'\b(apt-get|pip3?)\b[^\n]*\binstall\b', c)]
    own = read('.agent-team.yaml').get('ci_setup')      # what scripts/repo_ci.sh runs before the tests (a `tests` run does not call it)
    if sharded: sharded['setup'] = setup      # without ci_setup: the sharded command (scripts/repo_ci.sh) runs that itself, as in CI
    return setup + ([own.strip()] if own else []), cmds, sharded


CHECK_REPO_STEP = r'scripts/repo_ci\.sh|tests/check_repo\.py'


def pushed_commit(ref):
    """-> (full sha, branch name it is on at origin, repo url without credentials). Refuses a commit origin does not have: the job clones from GitHub."""
    r = git('rev-parse', '--verify', f'{ref}^{{commit}}')
    if r.returncode: raise NoVerdict(f'no commit {ref!r} here')
    sha = r.stdout.strip()
    on = origin_heads_with(sha)
    if not on: raise NoVerdict(f'commit {sha[:12]} is on no origin branch: push it first (the job clones it from GitHub). Nothing was launched.')
    mine = git('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
    branch = mine if mine in on else 'main' if 'main' in on else sorted(on)[0]
    url = re.sub(r'^git@github\.com:', 'https://github.com/', git('remote', 'get-url', 'origin').stdout.strip())
    url = re.sub(r'^https://[^/@]*@', 'https://', url)      # never send a token that sits in the remote URL
    return sha, branch, url


def plan(mode, targets, sha):
    """-> (check name, run record's video, spec part for the job). Refuses a target the commit does not hold."""
    has = lambda p: git('cat-file', '-e', f'{sha}:{p}').returncode == 0
    if mode == 'suite':
        if targets: raise NoVerdict('suite takes no target')
        return 'suite', REPO_VIDEO, {}
    if mode == 'tests':
        files = sorted(set(targets))
        if not files: raise NoVerdict('name at least one tests/<file>.py')
        bad = [f for f in files if not re.fullmatch(r'tests/\w+\.py', f) or not has(f)]
        if bad: raise NoVerdict(f'not a test file of commit {sha[:12]}: {", ".join(bad)}')
        src = {f: git('show', f'{sha}:{f}').stdout for f in files}      # check_repo.py's rule: run as a script, such a file exits 0 having run nothing
        quiet = [f for f in files if re.search(r'(?m)^def test_\w+\(', src[f]) and '__main__' not in src[f]]      # spares a job; what really ran is counted in the job (run_check.py)
        if quiet: raise NoVerdict(f'REFUSED: {", ".join(quiet)} defines test_ functions but has no `if __name__ == "__main__":` runner, so none of its tests would run. Add the runner, push, and run this again. Nothing was launched.')
        return 'tests-' + hashlib.sha256('\n'.join(files).encode()).hexdigest()[:8], REPO_VIDEO, {'files': files}
    if len(targets) != 1: raise NoVerdict('pictures takes one content/<folder>')
    name = pathlib.PurePosixPath(targets[0]).name
    if not re.fullmatch(r'[\w.-]+', name) or not has(f'content/{name}/visuals/media_manifest.json'):
        raise NoVerdict(f'content/{name}/visuals/media_manifest.json is not in commit {sha[:12]}: the job could not fetch the pictures')
    return f'pictures-{name}', name, {'video': name}


def price_min(api, flavor):
    """dollars a minute: the hub's own price list, else the table above; None for a flavor neither knows"""
    try:
        for h in api.list_jobs_hardware():
            if h.name == flavor and h.unit_label == 'minute' and h.unit_cost_usd > 0: return float(h.unit_cost_usd)
    except Exception: pass
    return PRICE_MIN.get(flavor)


def cost_of(api, mode, flavor, timeout):
    """-> (price an hour, estimate, worst). Refuses an unknown flavor, a timeout outside 300 s .. 4 h, or a worst case over the cap."""
    price = price_min(api, flavor)
    if price is None: raise NoVerdict(f'no price known for flavor {flavor!r}: one of {", ".join(PRICE_MIN)}')
    if not 300 <= timeout <= 4 * 3600: raise NoVerdict(f'--timeout {timeout}: between 300 and 14400 s')
    worst = timeout / 60 * price
    if worst > JOB_CAP_USD: raise NoVerdict(f'REFUSED: worst case ${worst:.2f} ({flavor}, {timeout} s) is over the ${JOB_CAP_USD:.2f} a check job may cost. Nothing was launched.')
    return round(price * 60, 5), round(min(EXPECTED_MIN[mode] * price, worst), 4), worst


def launch_job(api, o, sha, video, check, spec_part, key_part, mode, image, source, price_h, est, timeout, branch, url, key=None, boot=None):
    """the job of this exact check: adopted if there is one, launched if not -> its record. key, boot: what a run record fixed earlier (the cloud gate), used instead of what
    this file would work out today"""
    key = key or paidjob.key_of(KIND, sha, check, key_part, image, source, BOOT)
    spec = dict(spec_part, mode=mode, check=check, commit=sha, branch=branch, url=url, key=key, image=image, timeout=timeout, dataset=DATASET, dir=f'checks/{sha}/{check}')
    what = f'{check} of commit {sha[:12]}'
    common = dict(kind=KIND, video=video, key=key, items=[f'{sha[:12]}:{check}'], flavor=o.flavor, price_h=price_h, timeout=timeout, est=est, what=what, fetches=True,
                  approved_by='agent within the $3 run limit (Albert 19 Dec 2026)')
    with paidjob.locked():
        known = {r.get('job_id') for r in paidjob.records()}
        for job in api.list_jobs(labels={'ys_key': key}):      # a lost record (fresh clone): the job on the hub is taken over, not paid again
            if job.id not in known and not (o.again and paidjob.stage_of(job) in paidjob.TERMINAL): paidjob.adopt(api, job, **common)
        mine = [r for r in paidjob.records(KIND, video) if r['key'] == key and r.get('stage') != 'NEVER_LAUNCHED']      # a refused launch made no job: it never hides the one that ran (same-second stamps)
        mine.sort(key=lambda r: (r['created'], str(r.get('job_id'))))      # the NEWEST job: by when the job was made (adopt keeps that stamp), never by the order the hub listed them
        last = mine[-1] if mine else None
        if last and last['state'] == 'open': last = paidjob.resolve(api, last)
        if last and last.get('stage') != 'NEVER_LAUNCHED':      # resolve() may just have found that no job was made
            running = last['state'] == 'open' and last['stage'] not in paidjob.TERMINAL
            if running or not o.again: return last
        from huggingface_hub import get_token
        token = get_token()
        if not token: raise NoVerdict('no Hugging Face token on this machine')
        def create(tag, labels):
            return api.run_job(image=image, command=['bash', '-c', boot or BOOT, source], flavor=o.flavor, env={'SPEC': json.dumps(dict(spec, tag=tag))}, secrets={'HF_TOKEN': token}, timeout=timeout, labels=labels)
        def prepare(tag): api.create_repo(DATASET, repo_type='dataset', private=True, exist_ok=True)
        if o.again: shutil.rmtree(ROOT / 'WORK/cloud_checks' / spec['dir'], ignore_errors=True)      # the earlier run's outputs here
        rec = paidjob.start(api, create=create, prepare=prepare, again=o.again, block_done=True, **common)
        if not rec['adopted']: print(f"launched job {rec['job_id']} (run {rec['tag']}): {what}, {o.flavor}, timeout {timeout} s")
        return rec


def job_source(): return (ROOT / 'pipeline/cloudjobs/run_check.py').read_text()


def launch(api, o):
    """-> (record, check name, sha): one job"""
    sha, branch, url = pushed_commit(o.commit)
    check, video, part = plan(o.mode, o.targets, sha)
    timeout = o.timeout or TIMEOUT[o.mode]; price_h, est, _ = cost_of(api, o.mode, o.flavor, timeout)
    image = IMAGE if o.mode == 'pictures' else CI_IMAGE
    if o.mode != 'pictures':
        setup, steps, _ = ci_plan(sha)
        part = dict(part, user='runner', setup=setup, **({'steps': steps} if o.mode == 'suite' else {}))
    return launch_job(api, o, sha, video, check, part, part, o.mode, image, job_source(), price_h, est, timeout, branch, url), check, sha


# ---------- the suite in shards ----------
def files_at(sha):
    """the test files tests/check_repo.py runs in a clean clone of the commit"""
    return sorted(f for f in git('ls-tree', '--name-only', sha, 'tests/').stdout.split('\n') if re.fullmatch(r'tests/test_[^/]*\.py', f))


def shard_jobs(sha, shards=0):
    """-> [dict(check, part, key_part, mode)]: what the suite of this commit is made of. Job 1 runs CI's other steps, then one job per CI test shard."""
    _, steps, split = ci_plan(sha)
    if not split: raise NoVerdict('REFUSED: validate.yml at this commit has no sharded repo check step to split. Use --shards 1. Nothing was launched.')
    n = shards - 1 if shards else split['shards']
    if n <= len(ci_shards.ALONE): raise NoVerdict(f"--shards {shards}: 1, or at least {len(ci_shards.ALONE) + 2} (one job for CI's other steps, one for each file that runs alone, one for the rest)")
    other = [c for c in steps if not re.search(CHECK_REPO_STEP, c)]
    out = []
    for i in range(1, n + 2):
        check = f'suite-{i}of{n + 1}'
        part = dict(user='runner', setup=split['setup'], **({'steps': other} if i == 1 else {'run': split['cmd'], 'shard': i - 1, 'of': n}))
        out.append(dict(check=check, part=part, key_part=dict(part, shard_job=check), mode='suite' if i == 1 else 'shard'))
    return out


def said(e):
    """an exception as one line of a part that may already have launched jobs: paidjob's and cloud_checks' "Nothing ... launched" is about the one job they refused"""
    return re.sub(r'Nothing was (uploaded or )?launched\.', 'That job was not launched.', str(e)).replace('\n', ' / ')


def job_there(api, flavor, j):
    """is there a job for this key already -> (its price an hour, its worst case, its estimate), or None. From its record here, else from the hub (a fresh clone). Nothing is
    refused for it: such a job is adopted and read, whatever a job costs today."""
    for r in reversed(paidjob.records(KIND, REPO_VIDEO)):
        if r.get('key') == j['key'] and (r.get('job_id') or r.get('launching')) and r.get('stage') != 'NEVER_LAUNCHED' and r.get('price_h') is not None: return r['price_h'], r.get('worst') or 0, r.get('est') or 0
    if not list(api.list_jobs(labels={'ys_key': j['key']})): return None
    price = price_min(api, flavor) or 0
    return round(price * 60, 5), round(j['timeout'] / 60 * price, 4), round(min(EXPECTED_MIN[j['mode']], j['timeout'] / 60) * price, 4)


def launch_jobs(api, flavor, jobs, start, what, pick=(), refused=None):
    """THE order of a launch, for the suite and the ten runs: every job that exists is adopted FIRST, at no price check; only then are the jobs still to be launched priced and
    held to the cap (with what the existing ones may cost). jobs: dicts(check, key, mode, timeout); start(job, price_h, est) -> record; pick: paid again on purpose; refused:
    why nothing new is launched (an earlier refusal of this run). -> ({check: record}, why some job is not launched or not read, or None, is that a refusal to remember)"""
    got, why, new, there, no = {}, [], [], 0.0, False
    for j in jobs:
        try:
            old = None if j['check'] in pick else job_there(api, flavor, j)
            if old is None: new.append(j); continue
            there += old[1]; got[j['check']] = start(j, old[0], old[2])
        except (NoVerdict, paidjob.Stop) as e: why.append(f"{j['check']}: {said(e)[:600]}")
        except Exception as e: why.append(f"{j['check']}: {type(e).__name__}: {str(e)[:160]} (run the same command again: a job that exists is adopted)")
    if new and refused: why.append(refused)
    elif new:
        at = new[0]['check']
        try:
            costs = [cost_of(api, j['mode'], flavor, j['timeout']) for j in new]      # one price for the cap and for the launches
            total = there + sum(c[2] for c in costs)
            if total > JOB_CAP_USD + 1e-9:
                rest = 'None of them was launched.' if len(new) == len(jobs) else f'{len(new)} of them were not launched; the {len(jobs) - len(new)} that exist are read.'
                raise NoVerdict(f'REFUSED: worst case ${total:.2f} for {len(jobs)} {what} is over the ${JOB_CAP_USD:.2f} a check may cost. {rest}')
            for j, (price_h, est, _) in zip(new, costs):
                at = j['check']; got[at] = start(j, price_h, est)
        except (NoVerdict, paidjob.Stop) as e: no = True; why.append(f'{at} and any job after it: {said(e)[:600]}')
        except Exception as e: why.append(f'{at} and any job after it: {type(e).__name__}: {str(e)[:160]} (it may exist; run the same command again: a job that exists is adopted)')
    return got, '; '.join(why) or None, no


def launch_shards(api, o, sha, branch, url, pick=()):
    """-> [(record, check name)]: the jobs of shard_jobs, or the ones a run record fixed earlier (o.jobs): adopted, or launched if there is none. Only the jobs named in `pick`
    are launched again (paid again). o.why says why one is missing from the answer (o.total: how many there are); with none to hand back at all, that is raised."""
    jobs = getattr(o, 'jobs', None) or shard_jobs(sha, o.shards)
    n = len(jobs) - 1
    source = getattr(o, 'source', None) or job_source()      # the cloud gate hands in the program of its first run
    full = [dict(j, timeout=o.timeout or jobs[0].get('timeout') or TIMEOUT['shard'], image=j.get('image') or CI_IMAGE,
                 key=j.get('key') or paidjob.key_of(KIND, sha, j['check'], j['key_part'], j.get('image') or CI_IMAGE, source, BOOT)) for j in jobs]
    def start(j, price_h, est):
        return launch_job(api, types.SimpleNamespace(flavor=o.flavor, again=j['check'] in pick), sha, REPO_VIDEO, j['check'], j['part'], j['key_part'], j['mode'], j['image'], source, price_h, est, j['timeout'], branch, url,
                          key=j['key'], boot=j.get('boot'))
    if not pick:
        price = price_min(api, o.flavor) or 0
        print(f'suite of {sha[:12]}: {len(files_at(sha))} test files, CI\'s other steps in 1 job and the tests in {n}, worst case ${full[0]["timeout"] / 60 * price * (n + 1):.2f}')
    got, why, no = launch_jobs(api, o.flavor, full, start, 'shards', pick, getattr(o, 'refused', None))
    o.total, o.why, o.no = len(full), why, no
    if why and not got: raise NoVerdict(why)
    return [(got[j['check']], j['check']) for j in full if j['check'] in got]


def merge(files, results, n):
    """-> fault lines: every job reported, and every test file ran in exactly one (from what each job's tests/check_repo.py says it RAN). The judge is CI's: ci_shards.verify."""
    faults = [f'no result from shard {i} of {n}' for i in range(1, n + 1) if f'suite-{i}of{n}' not in results]
    with tempfile.TemporaryDirectory() as t:
        for check, res in results.items():
            if res.get('shard'): (pathlib.Path(t) / f'shard-{check}.json').write_text(json.dumps({'shard': res['shard'], 'ran': {pathlib.PurePosixPath(f).name: s for f, s in res['durations'].items()}}))
        faults += ci_shards.verify([pathlib.PurePosixPath(f).name for f in files], n - 1, t)
    return faults


def suite_in_shards(api, o):
    """-> exit code. o.outcomes, when the caller gave a dict, is filled with each ended shard's outcome. --again is decided AFTER the shards' answers were read: o.relaunch(outcome)
    says which are paid again (default: every one whose answer could be read, never a pending one; a shard still running is never launched again)."""
    t0 = time.time()
    sha, branch, url = pushed_commit(o.commit)
    jobs = launch_shards(api, o, sha, branch, url); n = getattr(o, 'total', len(jobs)); end = time.time() + o.wait
    seen = getattr(o, 'outcomes', None); seen = {} if seen is None else seen
    lost = {}      # {check: why it could not be asked}

    def look(rec, check, seconds):
        try:
            d = wait(api, rec, seconds)
            if d is not None: seen[check] = judge(api, d, check, sha); lost.pop(check, None)
        except Exception as e:
            d, lost[check] = rec, f'{type(e).__name__}: {said(e)[:200]} (run the same command again: a job that exists is adopted)'
        return d, rec, check
    if getattr(o, 'again', False):      # decided on what had already ended before this call: a job launched just now, or still running, is never launched again
        relaunch = getattr(o, 'relaunch', None) or (lambda x: x.state not in ('PENDING', 'UNPROVEN'))
        for rec, check in jobs:
            if rec.get('adopted') is not False: look(rec, check, 0)
        pick = tuple(check for check, x in seen.items() if relaunch(x))
        if pick:
            jobs = launch_shards(api, o, sha, branch, url, pick)
            for check in pick: seen.pop(check, None)
    done = [look(rec, check, max(0, end - time.time())) for rec, check in jobs]
    running = [check for d, _, check in done if d is None]
    red = [f'{check}: {red_line(x)}' for check, x in seen.items() if x.state == 'RED']
    if running:
        for x in red: print('  RED ' + x)
        print(f'STILL RUNNING: {len(running)} of {n} shards ({", ".join(running)}). Run the same command again; it does not launch another.'); return 3
    results = {check: x.result for check, x in seen.items() if x.result is not None}
    recs = [paidjob.find(tag=d['tag']) or d for d, _, _ in done]
    broken = []
    for d, _, check in done:
        if check in lost: broken.append(f'{check}: {lost[check]}'); continue
        x = seen[check]
        if x.result is not None: report(x.result, paidjob.find(tag=d['tag']) or d, x.folder, x)
        else: broken.append(f'{check}: {x.said}')
    if getattr(o, 'why', None): broken.append(o.why)
    faults = broken + merge(files_at(sha), results, n)
    ok = not faults and all(x.state == 'PASS' for x in seen.values())      # a shard with no result is a fault
    failed = bool(red)      # a red test stays red, whatever broke after it
    cost = sum(actual_of(r) or 0 for r in recs)
    ran = {f: s for r in results.values() for f, s in (r.get('durations') or {}).items()}
    top = sorted(results.items(), key=lambda kv: -kv[1]['seconds'])[:1]
    whole = dict(commit=sha, check='suite', ok=ok, shards=n, durations=ran, faults=faults, cost_usd=round(cost, 4), slowest_job_seconds=top[0][1]['seconds'] if top else None)
    f = ROOT / 'WORK/cloud_checks/checks' / sha / 'suite/result.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(whole, indent=1))
    for x in faults: print('  ' + x)
    for x in red: print('  RED ' + x)
    pending = [check for check, x in seen.items() if x.state == 'PENDING']
    unproven = [check for check, x in seen.items() if x.state == 'UNPROVEN']
    todo = ([f'{len(unproven)} shard(s) UNPROVEN (may have been red): run again later; if it stays, --accept-lost TAG "why"'] if unproven else []) + ([f'{len(pending)} finished shard(s) cannot be read yet: run the same command again, nothing is launched'] if pending else []) + (['add --again to launch what broke'] if any(x.state == 'NONE' for x in seen.values()) else [])
    verdict = 'PASS' if ok else 'FAIL' if failed else f'NO VERDICT ({"; ".join(todo) or "a shard gave none or the files do not add up; add --again"})'
    slow = f'; slowest job {top[0][0]} {top[0][1]["seconds"] / 60:.1f} min' if top else ''
    said = f'; red: {"; ".join(red)[:300]}' if failed else ''
    print(f'SUITE {verdict}: commit {sha[:12]}, {len(ran)} of {len(files_at(sha))} test files in {n} jobs{slow}; this call took {(time.time() - t0) / 60:.1f} min; ${cost:.4f}{said}')
    return 0 if ok else 1 if failed else 2


def wait(api, rec, seconds):
    """-> the record once its job has ended, or None when it is still running after `seconds`"""
    end = time.time() + seconds
    while True:
        with paidjob.locked():
            rec = paidjob.find(tag=rec['tag'])
            if rec['state'] == 'open' or not rec.get('actual_written'): rec = paidjob.refresh(api, rec)
        if rec['state'] == 'closed' or rec['stage'] in paidjob.TERMINAL: return rec
        if time.time() >= end: return None
        time.sleep(min(POLL, max(0.1, end - time.time())))


def _missing(e):
    """the FILE is known not to be in a dataset that could be read: the hub's entry-not-found answer. NOT its LocalEntryNotFoundError, a kind of it that the library raises when
    the hub could not be asked (503, 500, 429, 403, no connection). That, a 404 for the whole dataset (gone, or a token that cannot read it) and any other error mean "cannot
    be fetched now": pending, never "the job left no result"."""
    kinds = {c.__name__ for c in type(e).__mro__}
    return 'EntryNotFoundError' in kinds and 'LocalEntryNotFoundError' not in kinds


# ---------- what a job's end means: ONE place, used by the suite, the test files and the cloud gate ----------
def reds_of(result):
    """[(step name, rc, failing lines)] of the red tests in a result: a step that did not pass and is not marked as having no verdict"""
    return [(s['name'], s.get('rc'), s.get('failing')) for s in result.get('steps') or [] if not s['ok'] and not s.get('cut') and not s.get('none')]


def log_reds(log, tag):
    """the same from a job log: the YS-RED lines of THIS run (pipeline/cloudjobs/run_check.py)"""
    out = []
    for l in log or []:
        head, mark, rest = l.partition(f'YS-RED {tag} ')
        if not mark or head or not tag: continue      # the job's own line starts it: a test's output printed around it does not
        try: name, rc, failing = json.loads(rest)
        except (ValueError, TypeError): name, rc, failing = 'a red step (its line in the log is cut)', 1, [rest[:200]]
        out.append((str(name), rc, list(failing)))
    return out


def outcome(stage, result, log, tag='', recorded=()):
    """-> .state RUNNING | PASS | RED | NONE (no verdict: a new job may be paid for) | PENDING (read again later, never pay again) |
    UNPROVEN (no result and no end line: may have been red; never replaced without accept_lost); .why; .red [(name, rc, failing)].
    stage: the hub's stage, None while the job runs. result: the result dict, None (no file), UNREADABLE or UNFETCHED. log: the job log's lines, None when it cannot be read.
    recorded: red runs written into a run record earlier. A red test seen ANYWHERE decides; then only a readable result can say PASS."""
    red = list(recorded)
    for r in (reds_of(result) if isinstance(result, dict) else []) + log_reds(log, tag):
        if r[0] not in [x[0] for x in red]: red.append(r)
    o = lambda state, why='': types.SimpleNamespace(state=state, why=why, red=red, result=result if isinstance(result, dict) else None, said='')
    if red: return o('RED', 'a red test was seen')
    if stage is None: return o('RUNNING')
    if result == UNFETCHED: return o('PENDING', 'its result could not be downloaded')
    if isinstance(result, dict):
        if result.get('error'): return o('NONE', str(result['error']))
        bad = [s for s in result.get('steps') or [] if not s['ok']]
        if bad: return o('NONE', f"{bad[0]['name']}: {bad[0].get('none') or 'stopped, no verdict'}")
        return o('PASS') if result.get('ok') else o('NONE', 'the result is not ok and names no red test')
    what = 'it left no result' if result is None else 'it left ' + UNREADABLE
    if log is None: return o('UNPROVEN', what + ' and its job log cannot be read: it may have been red')
    if f'{END} {tag}' not in log: return o('UNPROVEN', what + ' and its job log has no end line: it may have been red')
    if any(re.fullmatch(r'\((exit -?[1-9][0-9]*|STOPPED after [^)]*)\)', str(l).strip()) for l in log):
        return o('NONE', what + '; the job log is unclear: something ended badly and the log does not say it was a test')
    return o('NONE', what + '; the job log shows no red test')


def red_line(x):
    """the red tests of an outcome, in one line"""
    return '; '.join(f"{name}: {(failing or [f'exit {rc}'])[-1][:160]}" for name, rc, failing in x.red[:3]) + (f'; and {len(x.red) - 3} more' if len(x.red) > 3 else '')


END = 'YS-END'      # the job program's last line: f'{END} <run tag>' (pipeline/cloudjobs/run_check.py)


def job_log(api, rec):
    """-> the lines of the job log, or None when it cannot be read. A red line in them is a red test. That there is none says something only when the job's own end line is
    there too (outcome): the hub's log call returns what has arrived, and an absent, empty or cut log is no evidence of anything."""
    if not rec.get('job_id'): return [f"{END} {rec['tag']}"]      # the run never had a job on the hub (an abandoned launch): nothing ran
    try: return [str(l).rstrip() for l in api.fetch_job_logs(job_id=rec['job_id'])]
    except Exception as e: return [] if paidjob._is_404(e) else None


def lost_line(tag, w): return f"ACCEPTED AS LOST: run {tag} ({w['check']}), hub stage {w['stage']}, hub message {w['message']!r}; reason given {w['when']}: {w['why']}"


def accept_lost(api, sha, tag, why):
    """the explicit, recorded word that an UNPROVEN run of this commit may be run again with --again: stored in its run record, printed, shown in the gate's report"""
    rec = paidjob.find(tag=tag)
    if not why.strip(): raise NoVerdict('REFUSED: --accept-lost needs a reason')
    if not rec or rec['kind'] != KIND or not any(i.startswith(f'{sha[:12]}:') for i in rec['items']): raise NoVerdict(f'REFUSED: {tag} is no check run of commit {sha[:12]} (python3 pipeline/paidjob.py status)')
    check = rec['items'][0].partition(':')[2]; done = wait(api, rec, 0)
    x = None if done is None else judge(api, done, check, sha)
    if x is None or x.state != 'UNPROVEN': raise NoVerdict(f"REFUSED: run {tag} is not unproven ({'still running' if x is None else x.state}): nothing is accepted")
    try:
        s = api.inspect_job(job_id=rec['job_id']).status; stage, message = str(s.stage), str(getattr(s, 'message', None) or '')[:300]
    except Exception as e: stage, message = done.get('stage'), f'the hub could not be asked ({type(e).__name__})'
    word = dict(check=check, stage=stage, message=message, why=why.strip(), when=paidjob.now_utc())
    with paidjob.locked(): paidjob.save(dict(paidjob.find(tag=tag), accepted_lost=word))
    print(lost_line(tag, word))


def judge(api, rec, check, sha):
    """-> the outcome() of one ENDED job, with .result, .folder and .said (why there is no result)"""
    stage = 'COMPLETED'      # it has ended: outcome() asks only whether it has
    try:
        res, folder = collect(api, rec, check, sha); x = outcome(stage, res, None); x.folder = folder
    except Pending as e:
        x = outcome(stage, UNFETCHED, e.log, rec['tag']); x.said = str(e)
    except Lost as e: x = outcome(stage, e.result, e.log, rec['tag']); x.said = str(e)
    except NoVerdict as e: x = outcome(stage, None, [], rec['tag']); x.said = str(e)
    if x.state == 'UNPROVEN':
        if rec.get('accepted_lost'): x.state, x.why = 'NONE', f"accepted as lost: {rec['accepted_lost']['why']}"
        else: x.why += f"; run {rec['tag']}: run the same command again later; if it stays so: --accept-lost {rec['tag']} \"why\""
    return x


def booked(paths):
    """{(run tag, 'ESTIMATE' | 'ACTUAL'): (dollars, the row's text)} of the cost ledgers at `paths`, each run and kind once. A ledger that cannot be read adds nothing."""
    out = {}
    for path in dict.fromkeys(paths):
        if path is None: continue      # None would mean this work copy's own ledger to the reader
        try: rows = spend_guard.ledger(path)
        except SystemExit: continue
        for r in rows:
            m = re.match(r'(?:tooling:\s*)?(\S+) (ESTIMATE|ACTUAL)\b', r['what'])
            if not m: continue
            old = out.get((m[1], m[2]))
            if old is None or 'UNSEEN_LAUNCH' in old[1]: out[(m[1], m[2])] = (float(r['est_usd' if m[2] == 'ESTIMATE' else 'actual_usd'] or 0), r['what'])      # a launch abandoned unseen: its worst case yields to what the job, found later, cost
    return out


def actual_of(rec):
    """what a run cost, or None: its ACTUAL row wherever it is (a job adopted in a fresh clone has the row from the committed ledger and no figure in its record), else the record's"""
    row = booked([ROOT / 'sessions/costs.csv', paidjob.ledger(rec)]).get((rec.get('tag'), 'ACTUAL'))
    return row[0] if row else rec.get('actual_usd')


def own_result(get, base, d, tag):
    """result.json in the check's folder is ANOTHER run's (a later job of the same check and commit, launched with another key: another version of the job program, another
    tool, writes over it). The job also sends its result as runs/<its tag>.json, which nothing writes over -> that result (kept here as result.json) or UNREADABLE.
    Raises what the download raises: collect() reads "no such file" as no result (this run sent none) and any other failure as pending, never 'no result'."""
    path = pathlib.Path(get(DATASET, f'{d}/runs/{tag}.json', repo_type='dataset', local_dir=str(base)))      # no such file, or a download that fails: raised, and collect() judges it as it does for result.json
    try: res = json.loads(path.read_text())
    except ValueError: return UNREADABLE
    if not (isinstance(res, dict) and res.get('tag') == tag): return UNREADABLE
    shutil.copyfile(path, base / d / 'result.json')
    return res


def collect(api, rec, check, sha):
    """fetch result.json (and log.txt and the pack) of this run -> (result, local folder). Lost when the job left none; Pending when it cannot be fetched now."""
    from huggingface_hub import hf_hub_download, snapshot_download
    base = ROOT / 'WORK/cloud_checks'; d = f'checks/{sha}/{check}'
    try:
        path = pathlib.Path(hf_hub_download(DATASET, f'{d}/result.json', repo_type='dataset', local_dir=str(base)))
        try: res = json.loads(path.read_text())
        except ValueError: res = UNREADABLE
        if not (isinstance(res, dict) and 'tag' in res): res = UNREADABLE
        own = isinstance(res, dict) and res['tag'] != rec['tag']      # another run's: this run's own copy, if it sent one
        if own: res = own_result(hf_hub_download, base, d, rec['tag'])
        if isinstance(res, dict):
            try:
                got = hf_hub_download(DATASET, f"{d}/runs/{rec['tag']}.log.txt" if own else f'{d}/log.txt', repo_type='dataset', local_dir=str(base))
                if own: shutil.copyfile(got, base / d / 'log.txt')
            except Exception: pass      # the verdict is in the result: a log that does not come down changes nothing
            shutil.rmtree(base / d / 'pack', ignore_errors=True)
            want = [glob.escape(f'{d}/{f}') for f in res.get('pack') or []]      # only this run's files, never what an earlier run left in the folder
            if want: snapshot_download(DATASET, repo_type='dataset', local_dir=str(base), allow_patterns=want)
    except Exception as e:
        if not _missing(e): raise Pending(f"the results of run {rec['tag']} could not be fetched ({type(e).__name__}): run the same command again (nothing is launched)", job_log(api, rec))
        res = None
    if isinstance(res, dict):
        if rec['state'] == 'open': paidjob.done(rec)
        return res, base / d
    if rec['state'] == 'open' and rec['stage'] == 'COMPLETED': paidjob.done(rec, False, 'the job completed but left no result')
    lines = job_log(api, rec)
    if not rec.get('job_id'): raise Lost(f"run {rec['tag']} never had a job on the hub (its launch was abandoned): there is no result and no log to wait for. Add --again to launch a new one.", lines, res)
    ended = lines is not None and f"{END} {rec['tag']}" in lines
    how = 'Fix the cause, then add --again to launch a new one.' if ended else f"Nothing proves how it ended (no end line): it may have been red. Run the same command again later; if it stays so: --accept-lost {rec['tag']} \"why\", then --again."
    raise Lost(f"run {rec['tag']} (job {rec['job_id']}, {rec['stage']}) left no result. " + ('Its job log cannot be read.' if lines is None else 'Last job log lines:\n  ' + '\n  '.join(lines[-30:])) + '\n' + how, lines, res)


def report(res, rec, folder, x):
    """print the verdict and the failing lines -> exit code"""
    verdict = {'PASS': 'PASS', 'RED': 'FAIL', 'PENDING': 'NO VERDICT (result pending)'}.get(x.state, 'NO VERDICT (setup failed or the job was stopped; add --again)')
    print(f"{verdict}: {res['check']} of commit {res['commit'][:12]} (job {rec['job_id']}, {res['seconds']:.0f} s in the job, ${actual_of(rec) or 0:.4f})")
    if res.get('error'): print('  ' + res['error'])
    for s in res['steps']:
        print(f"  {'ok  ' if s['ok'] else 'NONE' if s.get('none') else 'FAIL'} {s['name']} ({s['seconds']:.0f} s)" + (f": {s['none']}" if s.get('none') else ''))
        for l in s['failing']: print('       ' + l)
    d = sorted((res.get('durations') or {}).items(), key=lambda kv: -kv[1])
    if d: print(f'  {len(d)} test files timed (all in {folder / "result.json"}); slowest: ' + '; '.join(f'{n} {s:.0f} s' for n, s in d[:3]))
    if res.get('missing'): print('  NOT RUN (not in this commit): ' + ', '.join(res['missing']))
    print(f'  full log: {folder / "log.txt"}')
    return 0 if x.state == 'PASS' else 1 if x.state == 'RED' else 2


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mode', choices=('suite', 'tests', 'pictures')); a.add_argument('targets', nargs='*')
    a.add_argument('--commit', default='HEAD'); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true')
    a.add_argument('--timeout', type=int, default=0); a.add_argument('--flavor', default='cpu-upgrade'); a.add_argument('--shards', type=int, default=0)
    a.add_argument('--accept-lost', nargs=2, metavar=('TAG', 'WHY'))
    o = a.parse_args(argv)
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        if o.accept_lost: accept_lost(api, pushed_commit(o.commit)[0], *o.accept_lost)
        if o.mode == 'suite' and o.shards != 1:
            if o.targets: raise NoVerdict('suite takes no target')
            return suite_in_shards(api, o)
        again = o.again; o.again = False      # first what is there: a job whose result is pending is never paid for again
        rec, check, sha = launch(api, o)
        if again and rec.get('adopted') is not False:      # only a job that had already ended before this call, and whose answer can be read
            done = wait(api, rec, 0)
            if done is not None and judge(api, done, check, sha).state not in ('PENDING', 'UNPROVEN'): o.again = True; rec, check, sha = launch(api, o)
        done = wait(api, rec, o.wait); x = None if done is None else judge(api, done, check, sha)
        if done is None:
            print(f"STILL RUNNING: job {rec['job_id']} (run {rec['tag']}). Run the same command again; it does not launch another."); return 3
        done = paidjob.find(tag=done['tag']) or done
        if x.result is not None: return report(x.result, done, x.folder, x)
        if x.state == 'RED': print(f'FAIL: {check} of commit {sha[:12]}, a red test in its job log: {red_line(x)}'); print(x.said); return 1
        print(x.said); return 2
    except NoVerdict as e: print(e); return 2
    except paidjob.Stop as e: print(e); return 2      # the money guard, the off switch, a launch that needs a human: no verdict, never "the check failed"
    except SystemExit: raise
    except Exception as e:
        print(f'no verdict ({type(e).__name__}: {str(e)[:200]}). Run the same command again: a job that exists is adopted, not relaunched.'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
