#!/usr/bin/env python3
"""cloud_checks.py: run a heavy check of one PUSHED commit on a Hugging Face CPU job and bring the verdict back (docs/CLOUD_CHECKS.md; Albert, 22 Dec 2026: cloud first).

  python3 pipeline/cloud_checks.py suite                         everything CI runs, split into jobs side by side as CI splits it (--shards: default CI's count + 1; 1 = one job)
  python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py   those test files
  python3 pipeline/cloud_checks.py pictures content/<folder>     media fetch, pictures pack, note / OCR / legibility checks
  options: --commit REF (default HEAD)  --wait S (poll up to S seconds, default 480)  --again (pay for it again on purpose)  --timeout S  --flavor F

Exit: 0 passed, 1 the check failed, 2 no verdict (refused, or the job broke), 3 still running: run the SAME command again, without --again (it polls that job; it never launches another).
One run record, launch-once / adopt, ESTIMATE and ACTUAL rows, the money guard and the off switch are pipeline/paidjob.py's (also: paidjob.py status | reconcile | abandon TAG).
A suite or tests job prints its result in its own log (no dataset commit: the hub allows 128 an hour); this reads it there. Pictures, and a job without the nonce label, save it to the dataset (a run of the older program: docs/CLOUD_CHECKS.md).
Each job has a timeout; its worst case (price x timeout) must be under $0.50. The job's program is pipeline/cloudjobs/run_check.py."""
import argparse, base64, contextlib, gzip, hashlib, json, os, pathlib, re, secrets, shutil, signal, subprocess, sys, tempfile, threading, time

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
TIMEOUT = {'suite': 5400, 'shard': 2700, 'tests': 1200, 'pictures': 3600}
EXPECTED_MIN = {'suite': 60, 'shard': 12, 'tests': 4, 'pictures': 20}      # only for the estimate on the ESTIMATE row
POLL = 15
NONCE_LABEL = 'ys_nonce'      # on the job: its result is in its log, between markers that carry this value
CALL_LABEL = 'ys_call'      # on every job: which call of this command started it
HUB_LIMIT = 90      # seconds ONE call to the hub (the job, its log, the launch) may take: the hub's client has no time limit of its own (httpx timeout=None)
GIT_LIMIT = 120      # seconds one git command may take (ls-remote and fetch ask GitHub)
PACK_TIMES = 20 / 3      # a pictures pack, all its files together: PACK_TIMES x HUB_LIMIT seconds = 600; with WAIT_S it ends before the stall monitor's limit (ops/stall_limits.yaml)
WAIT_S = 480      # --wait: seconds one call polls a running job
LOG_TRIES = ((0, None), (2, None), (6, 3000))      # (seconds to wait first, last N lines or all): a fetch can stop early, and a job's last lines can lag its end


class NoVerdict(Exception):
    pass


def git(*a):
    try: return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, timeout=GIT_LIMIT)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a, 124, '', f'git {a[0]} did not answer in {GIT_LIMIT} s')      # a failed command: every caller already refuses one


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
        quiet = [f for f in files if re.search(r'(?m)^def test_\w+\(', src[f]) and '__main__' not in src[f]]
        if quiet: raise NoVerdict(f'REFUSED: {", ".join(quiet)} defines test_ functions but has no `if __name__ == "__main__":` runner, so none of its tests would run. Add the runner, push, and run this again. Nothing was launched.')
        return 'tests-' + hashlib.sha256('\n'.join(files).encode()).hexdigest()[:8], REPO_VIDEO, {'files': files}
    if len(targets) != 1: raise NoVerdict('pictures takes one content/<folder>')
    name = pathlib.PurePosixPath(targets[0]).name
    if not re.fullmatch(r'[\w.-]+', name) or not has(f'content/{name}/visuals/media_manifest.json'):
        raise NoVerdict(f'content/{name}/visuals/media_manifest.json is not in commit {sha[:12]}: the job could not fetch the pictures')
    return f'pictures-{name}', name, {'video': name}


def price_min(api, flavor):
    """dollars a minute: the hub's own price list, else the table above; None for a flavor neither knows"""
    # catches a cut: never inside another time_limit (docs/CLOUD_CHECKS.md, Not covered)
    try:
        with time_limit('the price list'): hardware = list(api.list_jobs_hardware())
        for h in hardware:
            if h.name == flavor and h.unit_label == 'minute' and h.unit_cost_usd > 0: return float(h.unit_cost_usd)
    except (Exception, HubSilent): pass
    return PRICE_MIN.get(flavor)


def cost_of(api, mode, flavor, timeout):
    """-> (price an hour, estimate, worst). Refuses an unknown flavor, a timeout outside 300 s .. 4 h, or a worst case over the cap."""
    price = price_min(api, flavor)
    if price is None: raise NoVerdict(f'no price known for flavor {flavor!r}: one of {", ".join(PRICE_MIN)}')
    if not 300 <= timeout <= 4 * 3600: raise NoVerdict(f'--timeout {timeout}: between 300 and 14400 s')
    worst = timeout / 60 * price
    if worst > JOB_CAP_USD: raise NoVerdict(f'REFUSED: worst case ${worst:.2f} ({flavor}, {timeout} s) is over the ${JOB_CAP_USD:.2f} a check job may cost. Nothing was launched.')
    return round(price * 60, 5), round(min(EXPECTED_MIN[mode] * price, worst), 4), worst


def launch_job(api, o, sha, video, check, spec_part, key_part, mode, image, source, price_h, est, timeout, branch, url, look=False):
    """the job of this exact check: adopted if there is one, launched if not -> its record. look: only say which run stands for this check now (or None); nothing is launched"""
    key = paidjob.key_of(KIND, sha, check, key_part, image, source, BOOT)
    spec = dict(spec_part, mode=mode, check=check, commit=sha, branch=branch, url=url, key=key, image=image, timeout=timeout, dataset=DATASET, dir=f'checks/{sha}/{check}')
    what = f'{check} of commit {sha[:12]}'
    common = dict(kind=KIND, video=video, key=key, items=[f'{sha[:12]}:{check}'], flavor=o.flavor, price_h=price_h, timeout=timeout, est=est, what=what, fetches=True,
                  approved_by='agent within the $3 run limit (Albert 19 Dec 2026)')
    with paidjob.locked():
        known = {r.get('job_id') for r in paidjob.records()}
        with time_limit('the list of jobs'): jobs = list(api.list_jobs(labels={'ys_key': key}))
        for job in jobs:      # a lost record (fresh clone): the job on the hub is taken over, not paid again
            if job.id not in known and not (o.again and not look and paidjob.stage_of(job) in paidjob.TERMINAL):      # look: every job counts, an ended one too, to see which call each shard's newest run is of
                with time_limit(f'the job {job.id}'): paidjob.adopt(api, job, **common)
        launched = lambda r: (re.search(r'-(\d{8}T\d{6})-[0-9a-f]+$', r['tag']) or [None, ''])[1]      # the launch time the tag carries (an adopted job keeps its run's tag), not when THIS clone made the record
        while True:
            mine = [r for r in paidjob.records(KIND, video) if r['key'] == key and (r.get('job_id') or r['state'] == 'open')]      # a closed record that never had a job (refused at creation, an abandoned launch) is not a run: it must not stand in front of one
            cut = [r for r in mine if launched(r) == max(map(launched, mine)) and r['state'] == 'open' and not r.get('job_id')]
            if not cut: break
            for r in cut:      # settled before the pick: its job is adopted, or it is closed as never launched (then it is no run), or paidjob stops here
                with time_limit(f"the job of run {r['tag']}", 2): paidjob.resolve(api, r)
        last = max(mine, key=launched) if mine else None
        tied = [r for r in mine if launched(r) == launched(last)] if last else []
        if len(tied) > 1: last = only_run(api, tied, o.again, what)
        if last and last['state'] == 'open':
            with time_limit(f"the job of run {last['tag']}", 2): last = paidjob.resolve(api, last)
        if look:
            if last and last.get('call') is None and last.get('job_id'):      # the record does not say which call launched it (a killed call, a record taken over from the hub, an older record): the job's own label does
                try:
                    with time_limit(f"the job of run {last['tag']}"): labels = getattr(api.inspect_job(job_id=last['job_id']), 'labels', None)
                    if (labels or {}).get('ys_run') != last['tag']: raise NoVerdict('an answer without the labels of this run')
                    last['call'] = labels.get(CALL_LABEL, ''); paidjob.save(last)
                except Exception as e:
                    if getattr(getattr(e, 'response', None), 'status_code', 0) == 404 and last['state'] != 'open': last['call'] = ''      # a job the hub no longer has is of no recent call; one 404 says that of no open run
                    else: raise NoVerdict(f"no verdict: the hub did not say which call started job {last['job_id']} ({type(e).__name__}), so --again cannot tell which shards already have a new run. Nothing was launched: run the same command again.")
            return last
        if last:
            close_superseded(api, [r for r in mine if launched(r) < launched(last)], last)
            running = last['state'] == 'open' and last['stage'] not in paidjob.TERMINAL
            if not o.again: note_later_launch(key, launched, last)
            if running or not o.again: return last
        from huggingface_hub import get_token
        token = get_token()
        if not token: raise NoVerdict('no Hugging Face token on this machine')
        nonce = None if mode == 'pictures' else secrets.token_hex(8)      # not in the key: the same check is the same job
        if nonce: spec['nonce'] = nonce
        def create(tag, labels):
            o.sent = True      # from here a job may exist: no message of this call may then ask for --again once more
            labels = dict(labels, **{CALL_LABEL: o.call}); o.started.append(check)      # the label is what a suite verdict reads to see whether its shards come from one launch
            if nonce: labels = dict(labels, **{NONCE_LABEL: nonce})      # the label is what collect reads: it survives a lost record
            with time_limit('the launch'):      # cut off here = a lost reply: paidjob keeps the launch mark, adopts the job if one was made, never launches again by itself
                return api.run_job(image=image, command=['bash', '-c', BOOT, source], flavor=o.flavor, env={'SPEC': json.dumps(dict(spec, tag=tag))}, secrets={} if nonce else {'HF_TOKEN': token}, timeout=timeout, labels=labels)      # a job that prints its result uses no token: it is given none
        def prepare(tag):
            if not nonce:      # a log result needs no dataset
                with time_limit('the dataset'): api.create_repo(DATASET, repo_type='dataset', private=True, exist_ok=True)
        if o.again: shutil.rmtree(ROOT / 'WORK/cloud_checks' / spec['dir'], ignore_errors=True)      # the earlier run's outputs here
        with time_limit('the launch', 4): rec = paidjob.start(api, create=create, prepare=prepare, again=o.again, block_done=True, **common)      # its own job list and reads too
        if not rec['adopted']:
            r = paidjob.find(tag=rec['tag'])
            if r: r['call'] = o.call; paidjob.save(r)      # start's own save wrote the record anew
        if not rec['adopted']: print(f"launched job {rec['job_id']} (run {rec['tag']}): {what}, {o.flavor}, timeout {timeout} s")
        return rec


def only_run(api, tied, again, what):
    """runs of this key whose tags carry the same, newest, launch second (each with a job): which is newer cannot be told, and no order of records or of the hub's list may decide it.
    -> with --again, None once all have ended (a new launch is then newer than all of them); else NoVerdict"""
    real = []
    for r in tied:
        if r['state'] == 'open':
            with time_limit(f"the job of run {r['tag']}", 2): r = paidjob.resolve(api, r)
        real.append(r)
    running = any(r['state'] == 'open' and r['stage'] not in paidjob.TERMINAL for r in real)
    if again and not running: return None
    named = ' and '.join(f"run {r['tag']} (job {r.get('job_id')})" for r in sorted(real, key=lambda r: r['tag']))
    raise NoVerdict(f"no verdict: {named} of {what} were launched in the same second, so which is newer cannot be told. " + ('Wait for them to end, then add --again' if running else 'Add --again') + ' to launch a new run, which decides.')


def close_superseded(api, older, last):
    """an older run of this check that ended well and was never fetched is never read again: left open, a later text of the job program was refused with "fetch it". It is closed here.
    Tidying only: a hub that does not answer about an older run never holds back the verdict of the run that stands."""
    for r in older:
        if r['state'] != 'open' or not r.get('job_id'): continue      # no job: paidjob.resolve would STOP on a cut launch; that record is left to `abandon`
        # catches a cut: never inside another time_limit (docs/CLOUD_CHECKS.md, Not covered)
        try:
            with time_limit(f"the job of run {r['tag']}", 2): r = paidjob.resolve(api, r)
        except (Exception, HubSilent): continue
        if r['state'] == 'open' and r['stage'] == 'COMPLETED': paidjob._close(r, 'COMPLETED', reason=f"superseded by run {last['tag']}")


def note_later_launch(key, launched, last):
    """the plain command shows the newest run that has a job: a launch made after it that has none is said, so the earlier result is not taken for the new run's"""
    for r in paidjob.records(KIND):
        if r['key'] != key or r.get('job_id') or r['state'] == 'open' or launched(r) <= launched(last): continue
        if r['stage'] == 'NEVER_LAUNCHED': print(f"NOTE: the run you asked for with --again never started (run {r['tag']}): this is the earlier run's result; add --again to start it.")
        else: print(f"NOTE: run {r['tag']}, launched after this one, was abandoned and the hub never listed its job: this is the earlier run's result.")


def missing_note(rec):
    """'' or what to say of a run whose job the hub answers 404 for, while that is not yet taken as gone"""
    r = paidjob.find(tag=rec['tag']) or rec
    if r['state'] != 'open' or r.get('missing_since') is None: return ''
    return (f"no verdict: the hub answers HTTP 404 for job {r['job_id']} (run {r['tag']}), first {(time.time() - r['missing_since']) / 60:.0f} min ago. One 404 proves nothing, so the run stays open; "
            f"it is taken as gone if the hub still answers 404 {paidjob.GONE_AFTER_S // 60} min after the first. Run the same command again then (nothing is launched before that).")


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


def launch_shards(api, o, sha, branch, url):
    """-> [(record, check name)]: job 1 runs CI's other steps, then one job per CI test shard. The whole suite's worst case is checked before the first launch."""
    _, steps, split = ci_plan(sha)
    if not split: raise NoVerdict('REFUSED: validate.yml at this commit has no sharded repo check step to split. Use --shards 1. Nothing was launched.')
    n = o.shards - 1 if o.shards else split['shards']
    if n <= len(ci_shards.ALONE): raise NoVerdict(f"--shards {o.shards}: 1, or at least {len(ci_shards.ALONE) + 2} (one job for CI's other steps, one for each file that runs alone, one for the rest)")
    other = [c for c in steps if not re.search(CHECK_REPO_STEP, c)]
    timeout = o.timeout or TIMEOUT['shard']; price_h, est, worst = cost_of(api, 'shard', o.flavor, timeout)
    if worst * (n + 1) > JOB_CAP_USD: raise NoVerdict(f'REFUSED: worst case ${worst * (n + 1):.2f} for {n + 1} shards is over the ${JOB_CAP_USD:.2f} a check may cost. Nothing was launched.')
    print(f'suite of {sha[:12]}: {len(files_at(sha))} test files, CI\'s other steps in 1 job and the tests in {n}, worst case ${worst * (n + 1):.2f}')
    source = job_source(); out = []
    def shard(i, **kw):
        check = f'suite-{i}of{n + 1}'
        part = dict(user='runner', setup=split['setup'], **({'steps': other} if i == 1 else {'run': split['cmd'], 'shard': i - 1, 'of': n}))
        return launch_job(api, o, sha, REPO_VIDEO, check, part, dict(part, shard_job=check), 'suite' if i == 1 else 'shard', CI_IMAGE, source, price_h, est, timeout, branch, url, **kw), check
    ahead = []
    if o.again:      # an earlier --again that stopped part of the way (cut off, killed, refused) left some shards with its run: this call launches only the others, as part of that same launch
        stands = [shard(i, look=True) for i in range(1, n + 2)]      # before anything is launched; a launch that needs a human stops here
        calls = {check: (rec or {}).get('call') or '' for rec, check in stands}; newest = max(calls.values())
        ahead = [c for c in calls if calls[c] == newest] if newest and len(set(calls.values())) > 1 else []
        if ahead:
            o.call = newest; o.completing = ahead
            print(f"NOTE: completing the launch {newest} that stopped part of the way: {', '.join(ahead)} already have its run and are not launched; only {', '.join(c for c in calls if c not in ahead)} are.")
    try:
        for i in range(1, n + 2):
            if f'suite-{i}of{n + 1}' in ahead:
                o.again = False      # this shard is read, never launched
                try: out.append(shard(i))
                finally: o.again = True
            else: out.append(shard(i))
    except BaseException:      # a launch after the first failed: a part of the suite has a new run, the rest does not
        if o.again and 0 < len(o.started) + len(ahead) < n + 1: print(f"NOTE: this --again call started, or may have started, a new run for {', '.join(o.started)} only, of {n + 1} shards. The others have none from it: what is shown for them is from another launch.")
        raise
    return out


def say(o, text):
    """print a message of this command. With --again, "the same command" would launch (and pay for) a new job once the run has ended: every such advice says to leave it off"""
    text = str(text)
    if o.again and 'the same command again' in text:
        text = text.replace('the same command again', 'the same command again without --again')
        if not o.sent: text += '\nNo new run was started by this call: once that has shown where things stand, add --again for one.'
    print(text)


def kept_note(o, checks):
    """--again launches nothing for a run that is still out. When that run has ended by the time this call reads it, its verdict is printed: said, so it is not taken for a new run's"""
    kept = [c for c in checks if c not in o.started and c not in o.completing]
    if o.again and kept: print(f"NOTE: this --again call started no new run for {', '.join(kept)}: the run already out had not ended when it asked, and what is shown is that run's result. Add --again for a new one.")


def merge(files, results, n):
    """-> fault lines: every job reported, and every test file ran in exactly one (from what each job's tests/check_repo.py says it RAN). The judge is CI's: ci_shards.verify."""
    faults = [f'no result from shard {i} of {n}' for i in range(1, n + 1) if f'suite-{i}of{n}' not in results]
    with tempfile.TemporaryDirectory() as t:
        for check, res in results.items():
            if res.get('shard'): (pathlib.Path(t) / f'shard-{check}.json').write_text(json.dumps({'shard': res['shard'], 'ran': {pathlib.PurePosixPath(f).name: s for f, s in res['durations'].items()}}))
        faults += ci_shards.verify([pathlib.PurePosixPath(f).name for f in files], n - 1, t)
    return faults


def suite_in_shards(api, o):
    """-> exit code"""
    t0 = time.time()
    sha, branch, url = pushed_commit(o.commit)
    jobs = launch_shards(api, o, sha, branch, url); n = len(jobs); end = time.time() + o.wait
    done = [(wait(api, rec, max(0, end - time.time())), rec, check) for rec, check in jobs]
    running = [check for d, _, check in done if d is None]
    if running:
        for d, rec, _ in done:
            if d is None and missing_note(rec): say(o, missing_note(rec))
        say(o, f'STILL RUNNING: {len(running)} of {n} shards ({", ".join(running)}). Run the same command again; it does not launch another.'); return 3
    results, folders, recs, broken = {}, {}, [], []
    for d, _, check in done:
        try: results[check], folders[check] = collect(api, d, check, sha)
        except NoVerdict as e: broken.append(f'{check}: {e}')
        recs.append(paidjob.find(tag=d['tag']) or d)
    for d, _, check in done:
        if check in results: report(results[check], paidjob.find(tag=d['tag']) or d, folders[check])
    faults = broken + merge(files_at(sha), results, n)
    calls = {check: d.get('call', '') for d, _, check in done if check in results}
    if len(set(calls.values())) > 1:      # shards of different launches in one verdict: said, never silent
        newest = max(calls.values()); ran_now = [c for c in calls if calls[c] == newest]
        print(f"NOTE: this verdict is not from one launch: only {', '.join(ran_now)} were run by the newest call that launched one; {', '.join(c for c in calls if c not in ran_now)} are from an earlier one. For one verdict from one launch, add --again: it launches only {', '.join(c for c in calls if c not in ran_now)} ({', '.join(ran_now)} keep their run).")
    kept_note(o, [check for _, _, check in done if check in results])
    ok = not faults and len(results) == n and all(r['ok'] for r in results.values())
    failed = any(not r['ok'] and not r.get('error') for r in results.values())
    cost = sum(r.get('actual_usd') or 0 for r in recs)
    ran = {f: s for r in results.values() for f, s in (r.get('durations') or {}).items()}
    top = sorted(results.items(), key=lambda kv: -kv[1]['seconds'])[:1]
    whole = dict(commit=sha, check='suite', ok=ok, shards=n, durations=ran, faults=faults, cost_usd=round(cost, 4), slowest_job_seconds=top[0][1]['seconds'] if top else None)
    f = ROOT / 'WORK/cloud_checks/checks' / sha / 'suite/result.json'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(whole, indent=1))
    for x in faults: say(o, '  ' + x)
    verdict = 'PASS' if ok else 'FAIL' if failed else 'NO VERDICT (a shard gave none or the files do not add up; run the same command again first, it costs nothing; --again only if it stays so)'
    earlier = sum(1 for r in recs if r.get('actual_usd') is None and r.get('actual_written'))
    slow = f'; slowest job {top[0][0]} {top[0][1]["seconds"] / 60:.1f} min' if top else ''
    say(o, f'SUITE {verdict}: commit {sha[:12]}, {len(ran)} of {len(files_at(sha))} test files in {n} jobs{slow}; this call took {(time.time() - t0) / 60:.1f} min; ${cost:.4f}' + (f' plus {earlier} jobs booked earlier, in sessions/costs.csv' if earlier else ''))
    return 0 if ok else 1 if failed else 2


def wait(api, rec, seconds):
    """-> the record once its job has ended, or None when it is still running after `seconds`"""
    end = time.time() + seconds
    while True:
        with paidjob.locked():
            rec = paidjob.find(tag=rec['tag'])
            if rec['state'] == 'open' or not rec.get('actual_written'):
                with time_limit(f"the stage of job {rec.get('job_id')}", 2): rec = paidjob.refresh(api, rec)
        if rec['state'] == 'closed' or rec['stage'] in paidjob.TERMINAL: return rec
        if time.time() >= end: return None
        time.sleep(min(POLL, max(0.1, end - time.time())))


def _missing(e):
    """the hub says THIS FILE is not there. Any other 404 (a repository or revision 'not found' is also what a bad token gets) is "could not tell"""
    return type(e).__name__ in ('EntryNotFoundError', 'RemoteEntryNotFoundError')


class HubSilent(BaseException):      # not an Exception: a broad `except Exception` (paidjob.inspect_stage, write_actual; the hub library) must not swallow a cut
    pass


@contextlib.contextmanager
def time_limit(what, times=1, words='no answer'):
    """one call to the hub ends in HUB_LIMIT seconds (YS_HUB_LIMIT) or raises HubSilent. Main thread on a system with SIGALRM; elsewhere it runs unlimited, as before.
    Limits nest: an inner one never outlasts the outer one, and puts the outer one's remaining time back when it ends."""
    seconds = times * max(1, int(os.environ.get('YS_HUB_LIMIT') or HUB_LIMIT))
    if not hasattr(signal, 'SIGALRM') or threading.current_thread() is not threading.main_thread():
        yield; return
    def stop(*_): raise HubSilent(f'{what}: {words} in {seconds:.0f} s')
    old = signal.signal(signal.SIGALRM, stop); t0 = time.monotonic()      # setitimer, not alarm: whole seconds, put back after each short inner call, cut a total early or never
    outer = signal.setitimer(signal.ITIMER_REAL, seconds)[0]
    if outer and outer <= seconds: signal.signal(signal.SIGALRM, old); signal.setitimer(signal.ITIMER_REAL, outer)      # the outer limit ends first: its alarm and its words stand
    late = False
    try: yield
    except GeneratorExit: late = True; raise      # a cut landed between the block and this code, so it is closed later by the collector: the blocks around it have put things back already
    finally:
        if not late: signal.setitimer(signal.ITIMER_REAL, 0); signal.signal(signal.SIGALRM, old)
        if not late and outer and not (sys.exc_info()[0] and time.monotonic() - t0 >= outer): signal.setitimer(signal.ITIMER_REAL, max(0.001, outer - (time.monotonic() - t0)))      # the outer limit goes on, unless its cut is already on its way


def nonce_of(api, rec):
    """-> (the nonce label of the run's job, or None for a job that saves to the dataset: pictures, the older program; the stage the hub gives the job NOW).
    (None, None): the hub no longer has the job (HTTP 404). An answer without this run's own label is not an answer about this job: no verdict, never "a job without a nonce"."""
    # catches a cut: never inside another time_limit (docs/CLOUD_CHECKS.md, Not covered)
    try:
        with time_limit(f"the job of run {rec['tag']}"): job = api.inspect_job(job_id=rec['job_id'])
    except (Exception, HubSilent) as e:
        if getattr(getattr(e, 'response', None), 'status_code', 0) == 404: return None, None      # not by the text: a job id may hold "404"
        raise NoVerdict(f"the job of run {rec['tag']} could not be read ({type(e).__name__}): run the same command again (nothing is launched)")
    labels = getattr(job, 'labels', None) or {}      # an empty answer is not this job's either
    if labels.get('ys_run') != rec['tag']: raise NoVerdict(f"the hub's answer about job {rec['job_id']} does not carry the labels of run {rec['tag']}: run the same command again (nothing is launched)")
    paidjob.seen(rec); rec['call'] = labels.get(CALL_LABEL, '')
    return labels.get(NONCE_LABEL), paidjob.stage_of(job)


def read_block(lines, tag, nonce):
    """the LAST result block of this run in a job's log -> (result, None, its first line) or (None, why it cannot be read, None). Anything not marked with tag AND nonce is test output."""
    begin, end = f'YS-RESULT-BEGIN {tag} {nonce} ', f'YS-RESULT-END {tag} {nonce}'
    at = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].startswith(begin)), None)
    if at is None: return None, 'the job log holds no result', None
    stop = next((i for i in range(at + 1, len(lines)) if lines[i] == end), None)
    if stop is None: return None, 'the result in the job log is cut (no end line)', None
    try:
        sha, n = lines[at][len(begin):].split()
        got = [l[len(nonce) + 1:] for l in lines[at + 1:stop] if l.startswith(nonce + ' ')]
        data = ''.join(got)
        if len(got) != int(n) or hashlib.sha256(data.encode()).hexdigest() != sha: return None, f'the result in the job log is damaged ({len(got)} of {n} lines, or a wrong checksum)', None
        res = json.loads(gzip.decompress(base64.b64decode(data)))
        if res['tag'] != tag: return None, 'the result in the job log is of another run', None
    except Exception as e: return None, f'the result in the job log is damaged ({type(e).__name__})', None
    return res, None, at


# record keys holding when the hub first said "not there": '<file>:not_there_since' (forget clears it) and 'no_job_since' (paidjob.seen clears it)
GONE_MIN = paidjob.GONE_AFTER_S // 60
FIRST = f'Run the same command again (nothing is launched). If it says the same {GONE_MIN} min after the first time, add --again to launch a new run.'


def lasted(rec, what):
    """True once the hub has said "not there" for as long as it takes to call a job gone (paidjob.GONE_AFTER_S): one such answer closes nothing and is no reason to pay again. The first is noted on the record"""
    with paidjob.locked():
        r = paidjob.find(tag=rec['tag']) or rec
        first = (what == 'no_job_since' and r.get('missing_since')) or time.time()      # a job already taken as gone has had its wait: one count, not two
        if r.get(what) is None or r[what] > time.time(): r[what] = min(first, time.time()); paidjob.save(r)
        return time.time() - r[what] >= paidjob.GONE_AFTER_S


def forget(rec, key):
    """what the hub said was not there is there: its next "not there" counts from new"""
    if key not in rec: return
    with paidjob.locked():
        r = paidjob.find(tag=rec['tag']) or rec
        if r.pop(key, None) is not None: paidjob.save(r)
    rec.pop(key, None)


def settle(rec, stage):
    """the result of this run has been read: close its record; one closed earlier on a wrong answer (NO_OUTPUT: holding none; DELETED: one 404, and the hub shows the job) says so no longer"""
    with paidjob.locked():
        r = paidjob.find(tag=rec['tag']) or rec
        if r['state'] == 'open': paidjob.done(r)
        elif r.get('stage') == 'NO_OUTPUT' or (r.get('stage') == 'DELETED' and stage == 'COMPLETED') or (r.get('stage') == 'COMPLETED' and not r.get('fetched')): r.update(stage=stage or 'COMPLETED', fetched=True, reason=''); paidjob.save(r)


def unbound(res, rec, check, sha, stage):
    """why this result may not stand for this run ('' when it may): it names the commit, check and key it judged, and only a job the hub says ended COMPLETED can PASS.
    stage is the hub's answer of this read, not the record's: a record closed on a wrong answer (NO_OUTPUT, DELETED) must not refuse a good result for ever"""
    wrong = [n for n, v in (('commit', sha), ('check', check), ('key', rec['key'])) if res.get(n) != v]
    if wrong: return f"the result in the job log names another {', '.join(wrong)}"
    if res.get('ok') and stage != 'COMPLETED': return f"the job log says PASS but the job ended {stage}"      # a test that kills the job could leave a block it printed
    return ''


def collect_log(api, rec, nonce, check, sha, folder, stage):
    """the result of a job that printed it -> (result, folder). Reads only; a run is never closed as empty from here, because a short read looks the same."""
    lines = []; why = ''; refused = False      # refused: a whole result was read and may not stand, so reading again gives the same
    for pause, last in LOG_TRIES:
        time.sleep(pause * float(os.environ.get('YS_LOG_PAUSE', '1')))
        # catches a cut: never inside another time_limit (docs/CLOUD_CHECKS.md, Not covered)
        try:
            with time_limit(f"the log of job {rec['job_id']}"): lines = [str(l).rstrip() for l in api.fetch_job_logs(job_id=rec['job_id'], **({'tail': last} if last else {}))]
        except (Exception, HubSilent) as e: why = f'the job log could not be fetched ({type(e).__name__})'; refused = False; continue
        res, why, at = read_block(lines, rec['tag'], nonce); refused = False
        if res and (why := unbound(res, rec, check, sha, stage)): res = None; refused = stage in paidjob.TERMINAL
        if res:
            folder.mkdir(parents=True, exist_ok=True)
            paidjob.atomic(folder / 'log.txt', '\n'.join(lines[:at]) + '\n')
            paidjob.atomic(folder / 'result.json', json.dumps(res, indent=1))
            settle(rec, stage)
            return res, folder
    tail = '\n  '.join(l[:300] for l in lines[-30:] if not l.startswith((nonce, 'YS-RESULT-')))      # the marker lines carry the nonce: not repeated in a message people paste
    head = f"run {rec['tag']} (job {rec['job_id']}, {stage}): {why}. "      # the stage the hub gives now: the record may hold an old answer
    if refused or (rec.get('abandoned') and stage != 'COMPLETED'): raise NoVerdict(head + ('' if refused else 'This run was abandoned. ') + f"Reading it again gives the same: fix the cause, then add --again to launch a new one. Last job log lines:\n  {tail}")
    raise NoVerdict(head + f"Run the same command again: reading the log costs nothing and launches nothing. Last job log lines:\n  {tail}\nIf the job itself broke (the lines say why), fix the cause and add --again to launch a new one.")


def collect(api, rec, check, sha):
    """the result of this run (from the job's log, or result.json, log.txt and the pack from the dataset) -> (result, local folder); NoVerdict when there is none"""
    base = ROOT / 'WORK/cloud_checks'; d = f'checks/{sha}/{check}'
    nonce, stage = nonce_of(api, rec)
    if nonce: return collect_log(api, rec, nonce, check, sha, base / d, stage)
    from huggingface_hub import hf_hub_download
    res = None; gone = False; asked = []      # asked: the files asked for, the last one is what was not there
    try:
        def get(name):      # one file, limited, and always asked of the hub: a copy already here is never the answer
            asked.append(name)
            with time_limit(f'the download of {name}'): return hf_hub_download(DATASET, f'{d}/{name}', repo_type='dataset', local_dir=str(base), force_download=True)
        res = json.loads(pathlib.Path(get('result.json')).read_text())
        if res.get('tag') != rec['tag']: res = None; gone = True
        else:
            forget(rec, 'result.json:not_there_since'); get('log.txt'); forget(rec, 'log.txt:not_there_since')
    except Exception as e:
        if not _missing(e): raise NoVerdict(f"the results of run {rec['tag']} could not be fetched ({type(e).__name__}): run the same command again (nothing is launched)")
        gone = True
    if not gone:
        shutil.rmtree(base / d / 'pack', ignore_errors=True)
        names = res.get('pack') or []
        print(f"pictures pack of run {rec['tag']}: fetching {len(names)} files one at a time", flush=True)
        with time_limit(f"the pictures pack, all its files together (a pack that needs longer: YS_HUB_LIMIT above {int(os.environ.get('YS_HUB_LIMIT') or HUB_LIMIT)} gives it more)", PACK_TIMES, 'not finished'):
            for name in names:      # only this run's files, one by one: snapshot_download answers an unreachable hub with the folder as it is
                try: get(name); forget(rec, f'{name}:not_there_since')
                except Exception as e:
                    if _missing(e): raise NoVerdict(f"the result of run {rec['tag']} lists {name} and the dataset does not hold it. " + (f'It has not for {GONE_MIN} min, so asking again will not bring it: add --again to launch a new run.' if lasted(rec, f'{name}:not_there_since') else FIRST))
                    raise NoVerdict(f"the pictures of run {rec['tag']} could not all be fetched ({name}: {type(e).__name__}): run the same command again (nothing is launched)")
        settle(rec, stage)
        return res, base / d
    gone_long = lasted(rec, 'no_job_since' if stage is None else f'{asked[-1]}:not_there_since') if stage is None or stage in paidjob.TERMINAL else False
    if gone_long and rec['state'] == 'open' and rec['stage'] == 'COMPLETED' and stage == 'COMPLETED': paidjob.done(paidjob.find(tag=rec['tag']) or rec, False, 'the job completed but left no result')      # only when the hub itself showed the job, without a nonce label
    if stage is None:
        ended = (paidjob.find(tag=rec['tag']) or rec)['state'] != 'open'      # one 404 closes nothing: an open record stays open, and only a closed run may be launched anew
        raise NoVerdict(f"run {rec['tag']}: the hub does not know job {rec['job_id']} (HTTP 404) and the dataset holds no result of it. " + (('The run is closed: add --again to launch a new one.' if gone_long else 'The run is closed. ' + FIRST) if ended else 'The run stays as it is: run the same command again (nothing is launched).'))
    if stage not in paidjob.TERMINAL: raise NoVerdict(f"run {rec['tag']} (job {rec['job_id']}, {stage}) has saved no result yet: run the same command again (nothing is launched)")
    # catches a cut: never inside another time_limit (docs/CLOUD_CHECKS.md, Not covered)
    try:
        with time_limit(f"the log of job {rec['job_id']}"): lines = list(api.fetch_job_logs(job_id=rec['job_id']))[-30:]
    except (Exception, HubSilent) as e: lines = [f'(job log not readable: {type(e).__name__})']
    raise NoVerdict(f"run {rec['tag']} (job {rec['job_id']}, {stage}) left no result. Last job log lines:\n  " + '\n  '.join(str(l).rstrip() for l in lines) + '\n' + ('Fix the cause, then add --again to launch a new one.' if gone_long else 'If the job itself broke (the lines say why), fix the cause first. ' + FIRST))


def booked(rec):
    """the money of this run for a verdict line. A record taken over after its ACTUAL row was written holds no amount: that is not $0"""
    if rec.get('actual_usd') is None and rec.get('actual_written'): return 'cost booked earlier, in sessions/costs.csv'
    return f"${rec.get('actual_usd') or 0:.4f}"


def report(res, rec, folder):
    """print the verdict and the failing lines -> exit code"""
    verdict = 'PASS' if res['ok'] else 'NO VERDICT (setup failed; add --again)' if res.get('error') else 'FAIL'
    print(f"{verdict}: {res['check']} of commit {res['commit'][:12]} (job {rec['job_id']}, {res['seconds']:.0f} s in the job, {booked(rec)})")
    if res.get('error'): print('  ' + res['error'])
    for s in res['steps']:
        print(f"  {'ok  ' if s['ok'] else 'FAIL'} {s['name']} ({s['seconds']:.0f} s)")
        for l in s['failing']: print('       ' + l)
    d = sorted((res.get('durations') or {}).items(), key=lambda kv: -kv[1])
    if d: print(f'  {len(d)} test files timed (all in {folder / "result.json"}); slowest: ' + '; '.join(f'{n} {s:.0f} s' for n, s in d[:3]))
    if res.get('missing'): print('  NOT RUN (not in this commit): ' + ', '.join(res['missing']))
    print(f'  full log: {folder / "log.txt"}')
    return 0 if res['ok'] else 2 if res.get('error') else 1


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mode', choices=('suite', 'tests', 'pictures')); a.add_argument('targets', nargs='*')
    a.add_argument('--commit', default='HEAD'); a.add_argument('--wait', type=int, default=WAIT_S); a.add_argument('--again', action='store_true')
    a.add_argument('--timeout', type=int, default=0); a.add_argument('--flavor', default='cpu-upgrade'); a.add_argument('--shards', type=int, default=0)
    o = a.parse_args(argv); o.sent = False; o.started = []; o.completing = []      # sent: this call has asked the hub for a job; started: for which checks
    o.call = f'{time.strftime("%Y%m%dT%H%M%S", time.gmtime())}-{secrets.token_hex(3)}'      # sorts by time
    limit = os.environ.get('YS_HUB_LIMIT')
    if limit and not (re.fullmatch(r'[0-9]{1,5}', limit) and int(limit) > 0): print(f'no verdict: YS_HUB_LIMIT={limit!r} must be a whole number of seconds, 1 to 99999'); return 2
    try:
        if api is None:
            os.environ['HF_HUB_DISABLE_XET'] = '1'      # before huggingface_hub is first imported, and only in this command (a cloud render imports this file): xet downloads are native code; plain HTTP is what the limits were tried on
            from huggingface_hub import HfApi
            api = HfApi()
        if o.mode == 'suite' and o.shards != 1:
            if o.targets: raise NoVerdict('suite takes no target')
            return suite_in_shards(api, o)
        rec, check, sha = launch(api, o)
        done = wait(api, rec, o.wait)
        if done is None:
            say(o, missing_note(rec) or f"STILL RUNNING: job {rec['job_id']} (run {rec['tag']}). Run the same command again; it does not launch another."); return 3
        res, folder = collect(api, done, check, sha)
        rc = report(res, paidjob.find(tag=done['tag']) or done, folder); kept_note(o, [check]); return rc
    except NoVerdict as e: say(o, e); return 2
    except paidjob.Stop as e: say(o, e); return 2      # the money guard, the off switch, a launch that needs a human: no verdict, never "the check failed"
    except SystemExit: raise
    except HubSilent as e: say(o, f'no verdict (the hub is silent: {e}). Run the same command again: a job that exists is adopted, not relaunched; nothing is launched twice.'); return 2
    except Exception as e:
        say(o, f'no verdict ({type(e).__name__}: {str(e)[:200]}). Run the same command again: a job that exists is adopted, not relaunched.'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
