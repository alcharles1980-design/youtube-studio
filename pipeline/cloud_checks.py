#!/usr/bin/env python3
"""cloud_checks.py: run a heavy check of one PUSHED commit on a Hugging Face CPU job and bring the verdict back (docs/CLOUD_CHECKS.md; Albert, 22 Dec 2026: cloud first).

  python3 pipeline/cloud_checks.py suite                         python3 tests/check_repo.py (the full repo check)
  python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py   those test files
  python3 pipeline/cloud_checks.py pictures content/<folder>     media fetch, pictures pack, note / OCR / legibility checks
  options: --commit REF (default HEAD)  --wait S (poll up to S seconds, default 480)  --again (pay for it again on purpose)  --timeout S  --flavor F

Exit: 0 passed, 1 the check failed, 2 no verdict (refused, or the job broke), 3 still running: run the SAME command again (it polls that job; it never launches another).
One run record, launch-once / adopt, ESTIMATE and ACTUAL rows, the money guard and the off switch are pipeline/paidjob.py's (also: paidjob.py status | reconcile | abandon TAG).
Each job has a timeout; its worst case (price x timeout) must be under $0.50. The job's program is pipeline/cloudjobs/run_check.py."""
import argparse, glob, hashlib, json, pathlib, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
import paidjob

DATASET = 'Greattests/youtube-studio-media'
IMAGE = 'mcr.microsoft.com/playwright/python:v1.66.1-noble'
KIND = 'check'
REPO_VIDEO = 'repo-checks'      # the name the run record and cost rows use for a check that belongs to no video
PRICE_MIN = {'cpu-basic': 0.000167, 'cpu-upgrade': 0.0005, 'cpu-xl': 0.016667, 'cpu-performance': 0.031667}      # $ a minute (22 Dec 2026; used only when HfApi().list_jobs_hardware() is not reachable)
JOB_CAP_USD = 0.50
TIMEOUT = {'suite': 3600, 'tests': 900, 'pictures': 3600}
EXPECTED_MIN = {'suite': 25, 'tests': 4, 'pictures': 20}      # only for the estimate on the ESTIMATE row
POLL = 15


class NoVerdict(Exception):
    pass


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def pushed_commit(ref):
    """-> (full sha, branch name it is on at origin, repo url without credentials). Refuses a commit origin does not have: the job clones from GitHub."""
    r = git('rev-parse', '--verify', f'{ref}^{{commit}}')
    if r.returncode: raise NoVerdict(f'no commit {ref!r} here')
    sha = r.stdout.strip()
    on = [b.strip() for b in git('branch', '-r', '--contains', sha, '--format=%(refname:short)').stdout.split('\n') if b.strip().startswith('origin/') and b.strip() != 'origin/HEAD']
    if not on: raise NoVerdict(f'commit {sha[:12]} is on no origin branch: push it first (the job clones it from GitHub). Nothing was launched.')
    mine = 'origin/' + git('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
    branch = (mine if mine in on else 'origin/main' if 'origin/main' in on else on[0]).split('/', 1)[1]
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


def launch(api, o):
    """-> (record, check name, sha): the job of this exact check, adopted if there is one, launched if not"""
    sha, branch, url = pushed_commit(o.commit)
    check, video, part = plan(o.mode, o.targets, sha)
    timeout = o.timeout or TIMEOUT[o.mode]; price_h, est, _ = cost_of(api, o.mode, o.flavor, timeout)
    source = (ROOT / 'pipeline/cloudjobs/run_check.py').read_text()
    key = paidjob.key_of(KIND, sha, check, part, IMAGE, source)
    spec = dict(part, mode=o.mode, check=check, commit=sha, branch=branch, url=url, key=key, image=IMAGE, timeout=timeout, dataset=DATASET, dir=f'checks/{sha}/{check}')
    what = f'{check} of commit {sha[:12]}'
    common = dict(kind=KIND, video=video, key=key, items=[f'{sha[:12]}:{check}'], flavor=o.flavor, price_h=price_h, timeout=timeout, est=est, what=what, fetches=True,
                  approved_by='agent within the $3 run limit (Albert 19 Dec 2026)')
    with paidjob.locked():
        known = {r.get('job_id') for r in paidjob.records()}
        for job in api.list_jobs(labels={'ys_key': key}):      # a lost record (fresh clone): the job on the hub is taken over, not paid again
            if job.id not in known and not (o.again and paidjob.stage_of(job) in paidjob.TERMINAL): paidjob.adopt(api, job, **common)
        mine = [r for r in paidjob.records(KIND, video) if r['key'] == key]
        last = mine[-1] if mine else None
        if last and last['state'] == 'open': last = paidjob.resolve(api, last)
        if last and last.get('stage') != 'NEVER_LAUNCHED':
            running = last['state'] == 'open' and last['stage'] not in paidjob.TERMINAL
            if running or not o.again: return last, check, sha
        from huggingface_hub import get_token
        token = get_token()
        if not token: raise NoVerdict('no Hugging Face token on this machine')
        def create(tag, labels):
            return api.run_job(image=IMAGE, command=['python3', '-c', source], flavor=o.flavor, env={'SPEC': json.dumps(dict(spec, tag=tag))}, secrets={'HF_TOKEN': token}, timeout=timeout, labels=labels)
        def prepare(tag): api.create_repo(DATASET, repo_type='dataset', private=True, exist_ok=True)
        if o.again: shutil.rmtree(ROOT / 'WORK/cloud_checks' / spec['dir'], ignore_errors=True)      # the earlier run's outputs here
        rec = paidjob.start(api, create=create, prepare=prepare, again=o.again, block_done=True, **common)
        if not rec['adopted']: print(f"launched job {rec['job_id']} (run {rec['tag']}): {what}, {o.flavor}, timeout {timeout} s")
        return rec, check, sha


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
    return type(e).__name__ in ('EntryNotFoundError', 'RemoteEntryNotFoundError') or getattr(getattr(e, 'response', None), 'status_code', 0) == 404


def collect(api, rec, check, sha):
    """fetch result.json, log.txt (and the pack) of this run -> (result, local folder); NoVerdict when the job left none"""
    from huggingface_hub import hf_hub_download, snapshot_download
    base = ROOT / 'WORK/cloud_checks'; d = f'checks/{sha}/{check}'
    res = None; gone = False
    try:
        res = json.loads(pathlib.Path(hf_hub_download(DATASET, f'{d}/result.json', repo_type='dataset', local_dir=str(base))).read_text())
        if res.get('tag') != rec['tag']: res = None; gone = True
        else:
            hf_hub_download(DATASET, f'{d}/log.txt', repo_type='dataset', local_dir=str(base))
            shutil.rmtree(base / d / 'pack', ignore_errors=True)
            want = [glob.escape(f'{d}/{f}') for f in res.get('pack') or []]      # only this run's files, never what an earlier run left in the folder
            if want: snapshot_download(DATASET, repo_type='dataset', local_dir=str(base), allow_patterns=want)
    except Exception as e:
        if not _missing(e): raise NoVerdict(f"the results of run {rec['tag']} could not be fetched ({type(e).__name__}): run the same command again (nothing is launched)")
        gone = True
    if not gone:
        if rec['state'] == 'open': paidjob.done(rec)
        return res, base / d
    if rec['state'] == 'open' and rec['stage'] == 'COMPLETED': paidjob.done(rec, False, 'the job completed but left no result')
    try: lines = list(api.fetch_job_logs(job_id=rec['job_id']))[-30:]
    except Exception as e: lines = [f'(job log not readable: {type(e).__name__})']
    raise NoVerdict(f"run {rec['tag']} (job {rec['job_id']}, {rec['stage']}) left no result. Last job log lines:\n  " + '\n  '.join(str(l).rstrip() for l in lines) + '\nFix the cause, then add --again to launch a new one.')


def report(res, rec, folder):
    """print the verdict and the failing lines -> exit code"""
    verdict = 'PASS' if res['ok'] else 'NO VERDICT (setup failed; add --again)' if res.get('error') else 'FAIL'
    print(f"{verdict}: {res['check']} of commit {res['commit'][:12]} (job {rec['job_id']}, {res['seconds']:.0f} s in the job, ${rec.get('actual_usd') or 0:.4f})")
    if res.get('error'): print('  ' + res['error'])
    for s in res['steps']:
        print(f"  {'ok  ' if s['ok'] else 'FAIL'} {s['name']} ({s['seconds']:.0f} s)")
        for l in s['failing']: print('       ' + l)
    if res.get('missing'): print('  NOT RUN (not in this commit): ' + ', '.join(res['missing']))
    print(f'  full log: {folder / "log.txt"}')
    return 0 if res['ok'] else 2 if res.get('error') else 1


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mode', choices=('suite', 'tests', 'pictures')); a.add_argument('targets', nargs='*')
    a.add_argument('--commit', default='HEAD'); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true')
    a.add_argument('--timeout', type=int, default=0); a.add_argument('--flavor', default='cpu-upgrade')
    o = a.parse_args(argv)
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        rec, check, sha = launch(api, o)
        done = wait(api, rec, o.wait)
        if done is None:
            print(f"STILL RUNNING: job {rec['job_id']} (run {rec['tag']}). Run the same command again; it does not launch another."); return 3
        res, folder = collect(api, done, check, sha)
        return report(res, paidjob.find(tag=done['tag']) or done, folder)
    except NoVerdict as e: print(e); return 2
    except paidjob.Stop as e: print(e); return 2      # the money guard, the off switch, a launch that needs a human: no verdict, never "the check failed"
    except SystemExit: raise
    except Exception as e:
        print(f'no verdict ({type(e).__name__}: {str(e)[:200]}). Run the same command again: a job that exists is adopted, not relaunched.'); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
