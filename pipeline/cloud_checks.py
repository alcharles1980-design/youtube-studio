#!/usr/bin/env python3
"""cloud_checks.py: run a heavy check of one PUSHED commit on a Hugging Face CPU job and bring the verdict back (docs/CLOUD_CHECKS.md; Albert, 22 Dec 2026: cloud first).
The engine that decides what a job's end means is here, once, for this tool and for the cloud gate (docs/redesign/cloud-gate.md: observe, job_state, slot_state, verdict, launch).

  python3 pipeline/cloud_checks.py suite                         everything CI runs, split into jobs side by side as CI splits it (--shards: default CI's count + 1; 1 = one job)
  python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py   those test files
  python3 pipeline/cloud_checks.py pictures content/<folder>     media fetch, pictures pack, note / OCR / legibility checks
  python3 pipeline/cloud_checks.py listen content/<folder>       every sound check of the finished narration (pipeline/qa/listen_all.py); reports into audits/
  --accept-lost TAG "why" (may be given several times): a run that is UNPROVEN (may have been red) is taken as lost; with --again it is then run again
  options: --commit REF (default HEAD)  --wait S (poll up to S seconds, default 480)  --again (a new job for each BROKEN one)  --timeout S  --flavor F
           --no-image (install in the job, do not use the prebuilt image; which image is used is read from ci/image.lock on origin's main)

Exit: 0 passed, 1 a red (for good: only a new commit), 2 no verdict, 3 still running: run the SAME command again (it polls; nothing is bought twice).
One run record, the ESTIMATE and ACTUAL rows, the money guard and the off switch are pipeline/paidjob.py's (also: paidjob.py status | reconcile | abandon TAG).
The jobs bought at once, with those of theirs still out, cost under $0.50 at worst. The job's program is pipeline/cloudjobs/run_check.py."""
import argparse, base64, collections, contextlib, glob, gzip, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tarfile, tempfile, time, types

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import clock, paidjob, spend_guard
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import packs      # which pictures pack the gates read
import ci_image      # the prebuilt image of the suite and tests jobs
import ci_shards      # CI's own split and its own "every file ran in exactly one shard" verdict (one shard logic)
import listen_all      # the sound checks of the `listen` mode

DATASET = 'Greattests/youtube-studio-media'
IMAGE = 'mcr.microsoft.com/playwright/python:v1.66.1-noble'      # pictures
CI_IMAGE = 'ubuntu:26.04'      # suite and tests: what validate.yml's `ubuntu-latest` is (22 Dec 2026)
CI_RUNNERS = ('ubuntu-latest', 'ubuntu-26.04')
# actions of validate.yml the job stands in for: checkout = the clone, gitleaks = the pinned release, upload-artifact = only shares files between CI jobs
CI_USES = ('actions/checkout', 'gitleaks/gitleaks-action', 'actions/upload-artifact')
# CI's cache of apt's .deb files: the job here has no GitHub cache and installs as usual. Skipped ONLY in exactly this form (any other path, or another
# command writing a step output, is refused): a cache restored elsewhere could change what the tests read
# 30 Dec 2026: CI's job "reuse" only lets MAIN's run stand on the change request's run of the same tree; a cloud run always runs everything. Accepted
# ONLY in exactly these forms: that job's one command, this `if` on a job it may leave out, and the gate job writing down the tree it judged.
REUSE_RUN = 'python3 scripts/ci_reuse.py'
REUSE_IF = "${{ !cancelled() && (github.event_name != 'push' || needs.reuse.outputs.reused != 'yes') }}"
TREE_RUN = 'git rev-parse "HEAD^{tree}" > "$RUNNER_TEMP/tested-tree" && echo "tree=$(cat "$RUNNER_TEMP/tested-tree")" >> "$GITHUB_OUTPUT"'
APT_CACHE_PATH = '~/.cache/ys-apt'
APT_CACHE_ID = 'echo "id=$ImageOS-$ImageVersion" >> "$GITHUB_OUTPUT"'
BOOT = ('command -v python3 >/dev/null || for n in 1 2 3; do echo "network step apt: python3: try $n of 3, limit 120 s"; '      # the same limit and retries as run_check.net, for the one step before it can run
        'timeout -k 10 120 sh -c "apt-get update -qq && apt-get install -y -qq python3 >/dev/null" && break; timeout -k 10 60 dpkg --configure -a; done; '
        'command -v python3 >/dev/null || { echo "setup failed: python3 could not be installed: no check ran"; exit 1; }; exec python3 -c "$0"')      # ubuntu:26.04 has no python
KIND = spend_guard.TEST_KIND      # 'check': the one kind of job the money guard lets book under REPO_VIDEO
REPO_VIDEO = spend_guard.TEST_LINE      # 'repo-checks': the name the run record and cost rows use for a check that belongs to no video; the money guard gives that name its own line
JOB_CAP_USD = 0.50
TIMEOUT = {'suite': 5400, 'shard': 2700, 'tests': 1200, 'pictures': 3600, 'listen': 3600, 'repeat': 3600}      # repeat: the cloud gate's job (pipeline/cloud_gate.py)
MAX_JOBS = 4      # jobs of one slot
EXPECTED_MIN = {'suite': 60, 'shard': 18, 'tests': 4, 'pictures': 20, 'listen': 20, 'repeat': 8}      # only for the estimate on the ESTIMATE row
POLL = 15


class NoVerdict(Exception):
    pass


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
        if name == 'reuse':
            odd = [s for s in steps if not (str(s.get('uses', '')).startswith('actions/checkout@') or str(s.get('run', '')).strip() == REUSE_RUN)]
            if odd: no(f'job reuse also does {str(odd[0].get("run") or odd[0].get("uses"))[:60]!r}')
            continue
        if any(str(s.get('uses', '')).startswith('actions/download-artifact@') for s in steps):      # the gate job: it judges what the other jobs did (merge() does that here)
            more = [s['run'] for s in steps if 'run' in s and 'needs.*.result' not in str(s.get('env')) and s['run'].strip() != TREE_RUN and not re.fullmatch(r'python3 scripts/ci_shards\.py verify[^\n;&|]*', s['run'].strip())]
            if more: no(f'job {name} gathers the artifacts and also runs {more[0][:60]!r}')
            continue
        if job.get('runs-on') not in CI_RUNNERS: no(f'job {name} runs on {job.get("runs-on")!r} (the job here is {CI_IMAGE})')
        extra = set(job) - {'runs-on', 'steps', 'strategy', 'permissions', 'name', 'timeout-minutes', 'env', 'needs'}
        if job.get('if') == REUSE_IF: extra.discard('if')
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
        bad = [f for f in files if not re.fullmatch(r'tests/test_\w+\.py', f) or not has(f)]      # any other file in tests/ holds no test: its run would be a red
        if bad: raise NoVerdict(f'not a test file of commit {sha[:12]}: {", ".join(bad)}')
        return 'tests-' + hashlib.sha256('\n'.join(files).encode()).hexdigest()[:8], REPO_VIDEO, {'files': files}
    if len(targets) != 1: raise NoVerdict(f'{mode} takes one content/<folder>')
    name = pathlib.PurePosixPath(targets[0]).name
    if mode == 'listen':
        if not re.fullmatch(r'[\w.-]+', name) or not has(f'content/{name}/media.json'):
            raise NoVerdict(f'content/{name}/media.json is not in commit {sha[:12]}: the job could not fetch the sound')
        return f'listen-{name}', name, {'video': name}
    if not re.fullmatch(r'[\w.-]+', name) or not has(f'content/{name}/visuals/media_manifest.json'):
        raise NoVerdict(f'content/{name}/visuals/media_manifest.json is not in commit {sha[:12]}: the job could not fetch the pictures')
    return f'pictures-{name}', name, dict({'video': name}, **({'scene_film': True} if scene_film(sha, name) else {}))


def scene_film(sha, name):
    """scene_plan.filmed, read at the commit: visuals/SCENES.yaml is there and spec.py's BUILDER reads it"""
    if git('cat-file', '-e', f'{sha}:content/{name}/visuals/SCENES.yaml').returncode: return False
    def show(p): r = git('show', f'{sha}:content/{name}/{p}'); return r.stdout if r.returncode == 0 else ''
    b = re.search(r"(?m)^BUILDER\s*=\s*['\"]([^'\"]+)['\"]", show('visuals/spec.py'))
    return bool(b) and 'SCENES.yaml' in show(b[1])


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


def merge(files, results, n):
    """-> fault lines: every job reported, and every test file ran in exactly one (from what each job's tests/check_repo.py says it RAN). The judge is CI's: ci_shards.verify."""
    faults = [f'no result from shard {i} of {n}' for i in range(1, n + 1) if f'suite-{i}of{n}' not in results]
    with tempfile.TemporaryDirectory() as t:
        for check, res in results.items():
            if res.get('shard'): (pathlib.Path(t) / f'shard-{check}.json').write_text(json.dumps({'shard': res['shard'], 'ran': {pathlib.PurePosixPath(f).name: s for f, s in res['durations'].items()}}))
        faults += ci_shards.verify([pathlib.PurePosixPath(f).name for f in files], n - 1, t)
    return faults


def _missing(e):
    """the FILE is known not to be in a dataset that could be read: the hub's entry-not-found answer. NOT its LocalEntryNotFoundError, a kind of it that the library raises when
    the hub could not be asked (503, 500, 429, 403, no connection). That, a 404 for the whole dataset (gone, or a token that cannot read it) and any other error mean "cannot
    be fetched now": pending, never "the job left no result"."""
    kinds = {c.__name__ for c in type(e).__mro__}
    return 'EntryNotFoundError' in kinds and 'LocalEntryNotFoundError' not in kinds


def reds_of(result):
    """[(step name, rc, failing lines)] of the red tests in a result: a step that did not pass and is not marked as having no verdict"""
    return [(s['name'], s.get('rc'), s.get('failing')) for s in result.get('steps') or [] if not s['ok'] and not s.get('none')]      # a cut step is marked `none` too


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


def booked(paths):
    """{(run tag, 'ESTIMATE' | 'ACTUAL'): (dollars, the row's text)} of the cost ledgers at `paths`, each run and kind once. A ledger that cannot be read adds nothing."""
    out = {}
    for path in dict.fromkeys(paths):
        try: rows = spend_guard.ledger(path)
        except SystemExit: continue
        for r in rows:
            m = re.match(r'(?:tooling:\s*)?(\S+) (ESTIMATE|ACTUAL)\b', r['what'])
            if not m: continue
            old = out.get((m[1], m[2]))
            if old is None or 'UNSEEN_LAUNCH' in old[1]: out[(m[1], m[2])] = (float(r['est_usd' if m[2] == 'ESTIMATE' else 'actual_usd'] or 0), r['what'])      # a launch abandoned unseen: its worst case yields to what the job, found later, cost
    return out


# ---------- the pure parts: no I/O ----------
ORDER = ('RED', 'RUNNING', 'PENDING', 'UNPROVEN', 'GREEN', 'BROKEN')      # a slot has the first of these that any of its jobs has, else ABSENT
STATE = {0: 'PASS', 1: 'FAIL', 2: 'NO VERDICT', 3: 'RUNNING'}
END = 'YS-END'      # the job program's last line: f'{END} <run tag> reds=N open=M' (pipeline/cloudjobs/run_check.py)


def job_state(hub, result, log, word, recorded, began):
    """the ONE ordered list: the first line that fits (docs/redesign/cloud-gate.md, R3).
    hub: running | ended | unknown | no-job-yet (a launch was asked, the hub lists no job)     result (under the job's own tag): green | clean (reds=0 open=0, not green) | open | red | absent | garbled | readfail
    log: red | end00 | endopen | noend | readfail     word: a recorded accept-lost or abandon     recorded: a red in a record     began (began/<tag>): present | missing | unread"""
    nothing = result in ('absent', 'garbled')
    if recorded or result == 'red' or (result != 'green' and log == 'red'): return 'RED'
    if hub == 'running': return 'RUNNING'
    if result == 'green': return 'GREEN'
    if hub == 'ended' and result == 'absent' and began == 'missing' and log != 'endopen': return 'BROKEN'      # no test began
    if hub == 'unknown' or result == 'readfail' or (nothing and log == 'readfail') or (hub == 'no-job-yet' and not word): return 'PENDING'
    if result == 'clean' or (nothing and log == 'end00') or word: return 'BROKEN'
    return 'UNPROVEN'


def slot_state(states, listed=True):
    """listed: the records and the hub could be asked which jobs there are; if not there may be one more, about which nothing is known"""
    have = set(states) | (set() if listed else {'PENDING'})
    return next((s for s in ORDER if s in have), 'ABSENT')


def verdict(states, red, faults=(), readable=True):
    """-> exit code. states: the slots' states; red: any red known; faults: of coverage; readable: the commit can be read in full"""
    if red or 'RED' in states: return 1
    if 'RUNNING' in states: return 3
    if readable and set(states) == {'GREEN'} and not faults: return 0
    return 2


def read_log(lines, tag):
    """-> (what the job log says, the reds in it)"""
    red = log_reds(lines, tag)
    ends = [(int(m[1]), int(m[2])) for l in lines if (m := re.fullmatch(re.escape(f'{END} {tag}') + r' reds=(\d+) open=(\d+)', str(l).rstrip()))]
    if not red and any(r for r, _ in ends): red = [('a red counted in the end line of the job log', 1, [])]
    if red: return 'red', red
    return ('noend' if not ends else 'endopen' if any(o for _, o in ends) else 'end00'), []


def read_block(lines, tag):
    """the result this run printed in its job log (run_check.emit) -> (result, ''), or (None, '') when the log holds none, or (None, why it cannot be read): a block that is cut,
    short of a line, or not what its checksum says is no result at all"""
    begin = f'YS-RESULT-BEGIN {tag} '
    at = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].startswith(begin)), None)
    if at is None: return None, ''
    stop = next((i for i in range(at + 1, len(lines)) if lines[i] == f'YS-RESULT-END {tag}'), None)
    if stop is None: return None, 'the result in the job log is cut (no end of its block)'
    try:
        sha, n = lines[at][len(begin):].split(); mark = f'YS-R {tag} '
        got = [l[len(mark):] for l in lines[at + 1:stop] if l.startswith(mark)]; data = ''.join(got)
        if len(got) != int(n) or hashlib.sha256(data.encode()).hexdigest() != sha: return None, f'the result in the job log is damaged ({len(got)} of {n} lines, or a wrong checksum)'
        res = json.loads(gzip.decompress(base64.b64decode(data, validate=True)))
        if res['tag'] != tag: return None, 'the result in the job log is of another run'
    except Exception as e: return None, f'the result in the job log is damaged ({type(e).__name__})'
    return res, ''


def read_result(res, slot):
    """a result dict under the job's own tag -> (green | clean | open | red, its reds)"""
    red = reds_of(res)
    if not red and res.get('reds'): red = [('a red counted by the job', 1, [])]
    if red: return 'red', red
    if res.get('reds') != 0 or res.get('open') != 0: return 'open', []
    want = slot.get('steps'); steps = res.get('steps') or []
    whole = bool(want) and res.get('ok') is True and not res.get('error') and all(s['ok'] for s in steps) and not collections.Counter(want) - collections.Counter(s['name'] for s in steps)
    if whole and slot['mode'] == 'shard': whole = res.get('shard') == f"{slot['spec']['shard']}/{slot['spec']['of']}"
    return ('green' if whole else 'clean'), []


def make_slot(sha, source, check, mode, spec, key_part, steps, label='a', timeout=0, video=REPO_VIDEO, flavor='cpu-upgrade', image=CI_IMAGE, boot=BOOT):
    timeout = timeout or TIMEOUT[mode]
    if not 300 <= timeout <= 4 * 3600: raise NoVerdict(f'--timeout {timeout}: between 300 and 14400 s')
    return dict(check=check, mode=mode, spec=spec, steps=steps, label=label, video=video, flavor=flavor, timeout=timeout, image=image, boot=boot,
                key=paidjob.key_of(KIND, sha, check, key_part, image, source, boot))


def suite_steps(cmds):
    """the step names run_check.run_suite reports for these commands: every one that is not an install, and the secret scan"""
    return [c.split('\n')[0][:100] for c in cmds if not re.search(r'\b(apt-get|pip3?)\b[^\n]*\binstall\b', c)] + ['gitleaks (secret scan)']


PICTURE_STEPS = ['pictures_pack', 'note_screen', 'ocr_check', 'note_match']


def shard_slots(sha, source, shards, timeout=0, **kv):
    out = []
    for j in shard_jobs(sha, shards):
        p = j['part']; steps = suite_steps(p['steps']) if j['mode'] == 'suite' else [f"tests/check_repo.py, shard {p['shard']}/{p['of']}"]
        out.append(make_slot(sha, source, j['check'], j['mode'], p, j['key_part'], steps, timeout=timeout or TIMEOUT['shard'], **kv))
    return out


# ---------- observe: read everything first, never raise ----------
def why_of(e): return f'{type(e).__name__}: {said(e)[:400]}'


def download(path):
    """one file of the dataset -> its local path. Raises what the library raises (_missing tells "there is no such file" from "it could not be asked")"""
    from huggingface_hub import hf_hub_download
    return pathlib.Path(hf_hub_download(DATASET, path, repo_type='dataset', local_dir=str(ROOT / 'WORK/cloud_checks')))


def add_reds(into, more):
    """add-only, by the step's name"""
    have = {r[0] for r in into}
    for r in more:
        if r[0] not in have: into.append(list(r)); have.add(r[0])
    return into


def jobs_known(api, slot):
    """-> ({run tag: (record or None, hub job or None)}, [why the list may not be whole])"""
    out, faults, recs = {}, [], []
    try: recs = paidjob.records(KIND, slot['video'])
    except (Exception, paidjob.Stop) as e: faults.append(f'the run records could not be read ({why_of(e)})')
    tags = {r['tag']: r for r in recs}
    for r in recs:      # NEVER_LAUNCHED, or nothing was ever asked of the hub: not a job
        if r['key'] == slot['key'] and r.get('stage') != 'NEVER_LAUNCHED' and (r.get('job_id') or r.get('launching') or r.get('stage') == 'UNSEEN_LAUNCH'): out[r['tag']] = (r, None)
    try:
        for job in api.list_jobs(labels={'ys_key': slot['key']}):
            tag = job.labels.get('ys_run') or job.id
            out[tag] = (out.get(tag, (tags.get(tag), None))[0], job)
    except Exception as e: faults.append(f'the hub could not be asked for its jobs ({why_of(e)})')
    return out, faults


def read_job(api, slot, tag, rec, hubjob):
    """the facts of one job, read in this order: the stage, the log, the result (the block in the log; without one, the dataset file under its own tag), then (unless green) what the
    log says, then, if it could matter, began/<tag>. Never raises."""
    j = types.SimpleNamespace(tag=tag, rec=rec, hubjob=hubjob, job_id=(rec or {}).get('job_id') or getattr(hubjob, 'id', None), res=None, reds=[], notes=[], printed=None)
    note = lambda what, e: j.notes.append(f'{what} could not be read ({why_of(e)})')
    hub, result, log, began = 'unknown', 'absent', 'noend', 'unread'
    try:
        if not j.job_id:
            have = list(api.list_jobs(labels={'ys_run': tag}))
            if have: j.hubjob, j.job_id = have[0], have[0].id
        if not j.job_id: hub = 'no-job-yet'
        else:
            stage = paidjob.inspect_stage(api, j.job_id)
            hub = 'unknown' if stage == 'UNKNOWN' else 'ended' if stage in paidjob.TERMINAL else 'running'
    except Exception as e: note('its stage', e)
    lines, unread, printed, why = None, None, None, ''
    if j.job_id:
        try: lines = [str(l).rstrip() for l in api.fetch_job_logs(job_id=j.job_id)]
        except Exception as e: unread = e
        else: printed, why = read_block(lines, tag)
    if printed is not None: j.res = printed; j.printed = lines; result, red = read_result(printed, slot); add_reds(j.reds, red)
    else:      # pictures, and jobs of the older job program, save the result to the dataset
        try:
            path = download(f'runs/{tag}.json')
            try: res = json.loads(path.read_text())
            except ValueError: res = None
            if isinstance(res, dict) and res.get('tag') == tag: j.res = res; result, red = read_result(res, slot); add_reds(j.reds, red)
            else: result = 'garbled'
        except Exception as e:
            if not _missing(e): result = 'readfail'; note('its result', e)
        if why:
            j.notes.append(why)
            if result == 'absent': result = 'garbled'
    if result != 'green' and j.job_id:
        try:
            if unread is not None: raise unread
            log, red = read_log(lines, tag); add_reds(j.reds, red)
        except Exception as e:
            if not paidjob._is_404(e): log = 'readfail'; note('its job log', e)
    if hub == 'ended' and result == 'absent':
        try: download(f'began/{tag}'); began = 'present'
        except Exception as e:
            if _missing(e): began = 'missing'
            else: note('the start marker', e)
    rec = j.rec or {}
    word = bool(rec.get('accepted_lost') or (rec.get('abandoned') and hub == 'no-job-yet'))      # an abandon is a word only for a launch with no job id
    add_reds(j.reds, rec.get('reds') or [])
    j.hub, j.result, j.log, j.began, j.word = hub, result, log, began, word
    j.state = job_state(hub, result, log, word, bool(j.reds), began)
    return j


def keep_reds(tag, reds):
    with paidjob.locked():
        r = paidjob.find(tag=tag)
        if r: paidjob.save(dict(r, reds=add_reds(list(r.get('reds') or []), reds)))


def prices(api):
    """$ a minute of each flavor, from the hub's own list, asked now. No fallback table: no price, nothing is bought."""
    return {h.name: float(h.unit_cost_usd) for h in api.list_jobs_hardware() if h.unit_label == 'minute' and h.unit_cost_usd > 0}


def common_of(slot, sha, price_h):
    """what paidjob is told of a job of this slot"""
    return dict(kind=KIND, video=slot['video'], key=slot['key'], items=[f"{sha[:12]}:{slot['check']}"], flavor=slot['flavor'], price_h=price_h, timeout=slot['timeout'],
                est=round(min(EXPECTED_MIN[slot['mode']], slot['timeout'] / 60) * price_h / 60, 4), what=f"{slot['check']} of commit {sha[:12]}", fetches=True,
                approved_by='agent within the $3 run limit (Albert 19 Dec 2026)')


def own(slot, job):
    """a job found on the hub is booked as ITSELF: its own machine, time limit, mode and branch, as the job says them, never this command's --flavor, --timeout or branch. A job that does not say is not booked."""
    spec = json.loads(job.environment['SPEC'])
    return dict(slot, flavor=str(job.flavor), timeout=int(spec['timeout']), mode=spec.get('mode', slot['mode']), branch=spec.get('branch'))


def book(api, slot, sha, j, hold=False):
    """AFTER the facts are taken: the record of a job found on the hub, the ACTUAL row, the record closed, the log and the pictures kept for people. Nothing here removes a fact."""
    try:
        paidjob.records()      # a damaged record stops the booking: adopting the job would write over the file a person must look at
        with paidjob.locked():      # the record is read again and written under one lock: another process may have made it, or put a red into it
            if j.hubjob is not None:
                had = paidjob.find(tag=j.tag)
                if not had or (not had.get('job_id') and had['state'] == 'closed'):      # also a launch abandoned unseen whose job turned up: its cost is measured
                    its = own(slot, j.hubjob)
                    had = paidjob.adopt(api, j.hubjob, branch=its['branch'], **common_of(its, sha, round(prices(api)[its['flavor']] * 60, 5)))
                j.rec = had
            if j.rec:
                r = paidjob.find(tag=j.rec['tag'])
                # hold (another job of the commit still runs): no ACTUAL row yet, so sessions/costs.csv (tracked) is not written while a run polls; the open record is counted at its worst case
                if j.job_id and not (hold and r.get('job_id')): r = paidjob.refresh(api, paidjob.resolve(api, r))      # a lost launch's job id, the stage, the ACTUAL row
                if r['state'] == 'open' and j.hub == 'ended' and not hold:      # it completed: with its cost booked the run can be closed
                    if j.res is not None: paidjob.done(r)
                    elif j.result == 'absent': paidjob.done(r, False, 'the job completed but left no result')
                j.rec = r
    except (Exception, paidjob.Stop) as e: j.notes.append(f'its cost is not booked yet ({why_of(e)})')
    try: keep_reds(j.tag, j.reds)      # again: booking a job found on the hub wrote a new record
    except (Exception, paidjob.Stop) as e: j.notes.append(f'its red could not be written into its record ({why_of(e)})')
    if j.res is not None:
        base = ROOT / 'WORK/cloud_checks'; d = f"checks/{sha}/{slot['check']}"
        try:
            (base / d).mkdir(parents=True, exist_ok=True)
            if j.printed: (base / d / 'log.txt').write_text('\n'.join(j.printed) + '\n')      # the job's log is the only copy
            else: shutil.copyfile(download(f'runs/{j.tag}.log.txt'), base / d / 'log.txt')
            want = [glob.escape(f'{d}/{f}') for f in j.res.get('pack') or []]      # only this run's files, never what an earlier run left in the folder
            shutil.rmtree(base / d / 'pack', ignore_errors=True)      # also when this job sent none: an earlier job's files must not be read under this tag (listen_review1:L4)
            if want:
                from huggingface_hub import snapshot_download
                snapshot_download(DATASET, repo_type='dataset', local_dir=str(base), allow_patterns=want)
        except Exception as e: j.notes.append(f'the log or the pictures did not come down ({why_of(e)})')


def running(seen): return any(j.hub == 'running' for o in seen.values() for j in o.jobs)


def observe(api, sha, slots, keep=lambda check, reds: None, busy=False):
    """-> {check: slot: state, jobs, faults}. keep(check, reds) is told of each red before the next job is read."""
    seen, read = {}, []
    for slot in slots:
        known, faults = jobs_known(api, slot); jobs = []
        for tag, (rec, hubjob) in sorted(known.items()):
            j = read_job(api, slot, tag, rec, hubjob); jobs.append(j)
            if j.reds:
                for save in (lambda: keep_reds(tag, j.reds), lambda: keep(slot['check'], j.reds)):
                    try: save()
                    except (Exception, paidjob.Stop) as e: j.notes.append(f'its red could not be written down ({why_of(e)})')
            read.append((slot, j))
        seen[slot['check']] = types.SimpleNamespace(state=slot_state([j.state for j in jobs], not faults), jobs=jobs, faults=faults)
    hold = busy or running(seen)
    for slot, j in read: book(api, slot, sha, j, hold)      # AFTER every job is read: the costs are written once, when none runs any more
    return seen


# ---------- the other jobs of the commit: bought by another command, or by another job program ----------
COUNTS = ('RED', 'RUNNING', 'PENDING', 'UNPROVEN')      # the states in which a job that is no slot of this command counts


def other_slot(key, **kv):
    """no steps are expected of it, so it is never green, and nothing is bought for it"""
    return dict(check=f'other-{key}', mode='shard', key=key, steps=None, label='a', video=REPO_VIDEO, flavor='cpu-upgrade', timeout=TIMEOUT['shard'], **kv)


def others(api, sha, slots):
    """-> (a slot for every check job of the commit that is none of `slots`, whoever bought it: listed by its ys_commit label, or in a run record here; [why the list may not be whole])"""
    keys, faults = set(), []
    try: keys = {j.labels.get('ys_key') or j.id for j in api.list_jobs(labels={'ys_commit': sha})}
    except Exception as e: faults.append(f"the hub could not be asked for the commit's jobs ({why_of(e)}): nothing is bought; run the same command again")
    with contextlib.suppress(Exception, paidjob.Stop):
        keys |= {r['key'] for r in paidjob.records(KIND, REPO_VIDEO, loose=True) if (r['items'] or [''])[0].startswith(f'{sha[:12]}:')}
    return [other_slot(k, other=True) for k in sorted(keys - {s['key'] for s in slots})], faults


def counted(slots, seen):
    """the states the verdict rests on: every slot's, and of another command's job only a red one, one that is not over, or one that may have been red (--accept-lost ends that)"""
    return [seen[s['check']].state for s in slots if not s.get('other') or seen[s['check']].state in COUNTS]


# ---------- the reds written down on this machine ----------
def record_of(sha):
    r = git('rev-parse', '--git-common-dir')
    if r.returncode: raise NoVerdict(f'git could not name its folder: {r.stderr[-200:]}')
    return (ROOT / r.stdout.strip()).resolve() / 'ys_gate_runs' / f'{sha}.json'      # shared by every worktree, as the paid-job records are


def write_red(sha, check, found):
    """into the commit record when the gate has made one, else into the reds file beside it: a red seen is written down whether or not its job can be booked"""
    with paidjob.locked():
        f = record_of(sha)
        try: r = json.loads(f.read_text()); into = r['reds']
        except (OSError, ValueError, KeyError, TypeError):
            f = f.with_suffix('.reds'); r = into = json.loads(f.read_text()) if f.exists() else {}
        add_reds(into.setdefault(check, []), found); f.parent.mkdir(parents=True, exist_ok=True); paidjob.atomic(f, json.dumps(r))


def gather(commit, reds):
    """THE one place a commit's written reds are read, whatever the hub lists: the commit record (either format), the reds file beside it, and EVERY paid-job record of the commit,
    of a job in this plan or not. Adds them to `reds` {check: rows} -> [(check, job key or None)] of what was found. A source that cannot be read hides nothing of the others."""
    sha = git('rev-parse', '--verify', f'{commit}^{{commit}}').stdout.strip()
    out = []
    def take(check, key, rows):
        if rows: add_reds(reds.setdefault(check, []), rows); out.append((check, key))
    with contextlib.suppress(Exception):
        r = json.loads(record_of(sha).read_text())
        for check, rows in r.get('reds', {}).items(): take(check, None, rows)
        for found in r.get('failed', {}).values():
            for v in found.values():
                line = v if isinstance(v, str) else v[1]; take('old record', None, [(line, 1, [line])])
    with contextlib.suppress(Exception):
        for check, rows in json.loads(record_of(sha).with_suffix('.reds').read_text()).items(): take(check, None, rows)
    with contextlib.suppress(Exception, paidjob.Stop):
        for r in paidjob.records(KIND, loose=True):
            of, _, check = (r['items'] or [''])[0].partition(':')
            if of == sha[:12]: take(check, r['key'], r.get('reds'))
    return out


def overlay(seen, reds):
    """a red written down for a slot stands for it, whatever its jobs say now"""
    for check, x in seen.items():
        if reds.get(check): x.state = 'RED'


# ---------- the prebuilt image (pipeline/ci_image.py): which machine a bought job starts from. Never part of a key: the registry's mood must not buy a second job ----------
_CHOSEN = {}      # one question to origin and the registry for each commit, not one a job


def prebuilt_for(sha, source, slot, obs, no_image):
    """-> (image by digest, input hash) for the job about to be bought, or None: it starts from the slot's own image and installs as usual. Never raises.
    Called BEFORE the paid-job lock is taken: every other launch on this machine waits on it."""
    try:
        if slot['image'] != CI_IMAGE or slot['boot'] != BOOT or source != job_source(): return None      # pictures; an older job program does not know the image
        if no_image or obs.state == 'BROKEN':      # a check that gave no verdict is not sent there again
            print(f"{slot['check']}: no prebuilt image ({'--no-image' if no_image else 'its last job gave no verdict'}): the job installs as usual."); return None
        if sha not in _CHOSEN:
            _CHOSEN[sha] = ci_image.choose(sha, ci_plan(sha)[0]); print(_CHOSEN[sha][2])
        image, want, _ = _CHOSEN[sha]
        return (image, want) if image else None
    except Exception as e:
        print(f'no prebuilt image ({type(e).__name__}): the job installs as usual.'); return None


# ---------- launch: the ONLY place a price to buy and a limit are asked ----------
def launch(api, sha, branch, url, source, slots, seen, again, red, gate=False, no_image=False):
    """buys a job for each ABSENT slot, and with `again` for each BROKEN one that has under MAX_JOBS; -> the lines that say why something was not bought.
    red: a red is known (then `again` buys nothing). Every check job carries the label ys_commit=<commit>; gate: ys_gate=<commit> too."""
    if again and red: return ['--again buys nothing: a red stands, the next step is a new commit']
    want = [s for s in slots if s['steps'] is not None and (seen[s['check']].state == 'ABSENT' or (again and seen[s['check']].state == 'BROKEN' and len(seen[s['check']].jobs) < MAX_JOBS))]
    if not want: return []
    try: per_min = prices(api); price = {s['check']: per_min[s['flavor']] for s in want}
    except Exception as e: return [f'nothing was bought: the hub\'s price list gave no price ({why_of(e)}); run the same command again']
    out = []
    for label in sorted({s['label'] for s in want}):
        mine = [s for s in want if s['label'] == label]
        live = [j for s in slots if s['label'] == label for j in seen[s['check']].jobs if j.hub in ('running', 'unknown') or j.state == 'PENDING']      # still out, whatever its state is called: a red one too
        if any(not j.rec for j in live): out.append(f'part {label}: nothing was bought: a job that is still out has no run record here yet (its cost cannot be counted); run the same command again'); continue
        total = sum(price[s['check']] * s['timeout'] / 60 for s in mine) + sum(j.rec['worst'] for j in live)
        if total > JOB_CAP_USD + 1e-9: out.append(f'part {label}: REFUSED, nothing was bought: worst case ${total:.2f} of {len(mine)} new and {len(live)} unfinished jobs is over the ${JOB_CAP_USD:.2f} a check may cost'); continue
        for s in mine:
            pre = prebuilt_for(sha, source, s, seen[s['check']], no_image)
            try: out += buy(api, sha, branch, url, source, s, seen[s['check']], round(price[s['check']] * 60, 5), gate, pre)
            except (Exception, paidjob.Stop) as e: out.append(f"{s['check']}: not bought: {why_of(e)[:400]}")
    return out


def buy(api, sha, branch, url, source, slot, obs, price_h, gate, prebuilt=None):
    from huggingface_hub import get_token
    token = get_token()
    if not token: raise NoVerdict('no Hugging Face token on this machine')
    spec = dict(slot['spec'], mode=slot['mode'], check=slot['check'], commit=sha, branch=branch, url=url, key=slot['key'], image=slot['image'], timeout=slot['timeout'],
                dataset=DATASET, dir=f"checks/{sha}/{slot['check']}")
    if prebuilt: spec.update(image=prebuilt[0], image_inputs=prebuilt[1])      # the job checks the image's own hash against this before it skips an install
    def create(tag, labels):
        return api.run_job(image=spec['image'], command=['bash', '-c', slot['boot'], source], flavor=slot['flavor'], env={'SPEC': json.dumps(dict(spec, tag=tag))}, secrets={'HF_TOKEN': token},
                           timeout=slot['timeout'], labels=dict(labels, **({'ys_commit': sha} if slot['mode'] not in ('pictures', 'listen') else {}), **({'ys_gate': sha} if gate else {})))
    with paidjob.locked():      # held until start() returns: of two machines' processes only one buys
        known, faults = jobs_known(api, slot)
        if faults or set(known) != {j.tag for j in obs.jobs}: return [f"{slot['check']}: not bought: {faults[0] if faults else 'its jobs changed since they were read'}"]
        rec = paidjob.start(api, create=create, prepare=lambda tag: api.create_repo(DATASET, repo_type='dataset', private=True, exist_ok=True), again=obs.state == 'BROKEN', block_done=True,
                            **common_of(slot, sha, price_h))
    if rec['adopted']: return [f"{slot['check']}: not bought: run {rec['tag']} is still open ({rec.get('stage')}): python3 pipeline/paidjob.py reconcile"]
    print(f"launched job {rec['job_id']} (run {rec['tag']}): {slot['check']} of commit {sha[:12]}, {slot['flavor']}, timeout {slot['timeout']} s")
    return []


# ---------- a collected pictures pack goes where contract_check reads packs ----------
def place_caches(tar):
    """the readings of the job's model checks into .cache/. Only the three folders and plain file names: the archive is a job's output, not trusted to name a path"""
    with tarfile.open(tar) as t:
        for m in t:
            if not (m.isfile() and re.fullmatch(r'(ocr_pictures|note_match|r19_embeddings)/[0-9a-f]+(\.v\d+(-[0-9a-f]+)?)?\.(json|npy)', m.name)): continue
            dst = ROOT / '.cache' / m.name; dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_name(f'.tmp-{dst.name}'); tmp.write_bytes(t.extractfile(m).read()); tmp.replace(dst)


def place_pack(res, folder):
    """what a pictures job sent back (folder = WORK/cloud_checks/checks/<commit>/<check>) -> the pack's folder under WORK/, or None.
    The model checks' readings go to .cache/ (each file is named by the sha of what was read, so a part of a run is as good as a whole one). The pack goes to
    WORK/pictures_cloud_<video>_<commit>/ and its built pages to ..._work/, the two names contract_check and scene_plan read, only when the pack FINISHED (timings.txt is the last
    file it writes) and every file came down. Built under other names and renamed; the marker (cloud_pack.json) is written inside before the rename. Twice changes nothing."""
    folder = pathlib.Path(folder); pack = folder / 'pack'; name = res['check'].removeprefix('pictures-')
    missing = [f for f in res.get('pack') or [] if not (folder / f).is_file()]
    if 'pack/cache.tar.gz' in (res.get('pack') or []) and 'pack/cache.tar.gz' not in missing: place_caches(pack / 'cache.tar.gz')
    if res.get('error') or missing or not (pack / 'timings.txt').is_file():
        print('  pictures pack NOT placed: the run did not finish it (' + (res.get('error') or (f'{len(missing)} file(s) missing' if missing else 'the pack stopped early')) + '); the gates keep reading what they read before'); return None
    out = ROOT / 'WORK' / f"pictures_cloud_{name}_{res['commit'][:8]}"; work = out.with_name(out.name + '_work')
    mark = dict(commit=res['commit'], tag=res.get('tag'), video=name)
    def aged():      # the files carry the COMMIT's time, never the time of collecting (packs.py), and a pack of other files than these is said at once
        when = packs.made_at(ROOT, res['commit'])
        for d in (out, work):
            for x in d.rglob('*') if d.is_dir() else []:
                if x.is_file(): os.utime(x, (when, when))
        why = packs.stale(out, ROOT / 'content' / name)
        if why: print(f'  the gates will NOT read this pack: {why}')
    try:
        if json.loads((out / 'cloud_pack.json').read_text()) == mark: aged(); print(f'  pictures pack: {out}'); return out
    except (OSError, ValueError): pass
    tmp, tmpw = out.with_name('.tmp-' + out.name), work.with_name('.tmp-' + work.name)
    for d in (tmp, tmpw): shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(pack, tmp, ignore=shutil.ignore_patterns('cache.tar.gz', 'pages'), copy_function=shutil.copy)      # shutil.copy: the files are newest now, as a pack just built
    if (pack / 'pages').is_dir(): shutil.copytree(pack / 'pages', tmpw, copy_function=shutil.copy)
    (tmp / 'cloud_pack.json').write_text(json.dumps(mark))
    for d in (out, work): shutil.rmtree(d, ignore_errors=True)
    if tmpw.is_dir(): tmpw.rename(work)      # the pages first: the pack is found by its frame_fill.txt, so it appears last
    tmp.rename(out); aged()
    print(f'  pictures pack: {out}')
    return out


def pictures_report(sha, check, seen):
    """the newest finished job's pack placed, what it did not run said, and where its minutes went. -> True only when the gates will read that pack"""
    for j in reversed(seen[check].jobs):      # the newest that reported: the one download folder holds ITS files (the last booked), never an older job's
        if not j.res: continue
        folder = ROOT / 'WORK/cloud_checks/checks' / sha / check
        for line in j.res.get('skipped') or []: print('  ' + line)
        print(f"  job {j.tag}: {j.res.get('seconds', 0):.0f} s in the job: " + ', '.join(f'{n} {s} s' for n, s in j.res.get('timings') or []))
        t = folder / 'pack/timings.txt'
        if t.is_file(): print('  pack steps: ' + '; '.join(' '.join(l.split()) for l in t.read_text().splitlines()))
        try:
            out = place_pack(j.res, folder)
            if 'pack/timings.txt' not in (j.res.get('pack') or []): return True      # the job never finished a pack (its last file): its own steps are the whole verdict
            return bool(out) and not packs.stale(out, ROOT / 'content' / j.res['check'].removeprefix('pictures-'))
        except Exception as e: print(f'  pictures pack NOT placed ({why_of(e)}); run the same command again')
        return False
    return False


# ---------- collected sound reports go where voice_check, contract_check and the voice-producer read them ----------
def place_listen(res, folder, root=None):
    """what a listen job sent back (folder = WORK/cloud_checks/checks/<commit>/<check>) -> the names of the checks with NO report placed in content/<video>/audits/ (empty =
    all there). A report is placed only when its check
    ran AND it names the sha256 this checkout's media.json records for that sound. Nothing is written over: a different report of the same name gets <date>b_, c_ ...
    (they sort after the older one, so the newest is the one read). <date>_listen_cloud.md says every check, NOT RUN ones too."""
    root = pathlib.Path(root or ROOT); folder = pathlib.Path(folder) / 'pack/listen'; video = root / 'content' / res['check'].removeprefix('listen-')
    try: rows = json.loads((folder / 'status.json').read_text())
    except (OSError, ValueError):
        print('  no sound report placed: the job sent no status.json' + (f" ({res['error']})" if res.get('error') else '')); return list(listen_all.NAMES)
    audits = video / 'audits'; audits.mkdir(exist_ok=True); date = clock.today().isoformat(); unplaced = []; lines = []

    def put(name, data):
        """-> the path: the newest file of this name when it holds the same bytes, else a new one"""
        d, rest = name[:10], name[10:]
        for tail_ in ('', 'b', 'c', 'd', 'e', 'f', 'g', 'h'):
            f = audits / f'{d}{tail_}{rest}'
            if not f.exists():
                t = f.with_name('.tmp-' + f.name); t.write_bytes(data); t.replace(f); return f
            if f.read_bytes() == data: return f
        raise NoVerdict(f'eight different reports named {name} already: move one')

    old = changed_since(root, res['commit'], video)      # cloudpics_review1:F1's kind: an older commit's reports, collected later, would be the newest by name
    for r in rows:
        state, why, got = r['state'], r['why'], None
        if old and state != 'NOT RUN': why, state = old, 'NOT RUN'
        if state != 'NOT RUN':
            src = folder / pathlib.PurePosixPath(r['report']).name
            want = listen_all.recorded(video, r['sound'])[1]
            if want != r['sha']: why, state = 'media.json here records another sound', 'NOT RUN'
            elif not src.is_file() or r['sha'] not in src.read_text(): why, state = 'its report did not come down, or does not name the sound', 'NOT RUN'
            else:
                got = put(src.name, src.read_bytes())
                extra = src.with_suffix('.json')
                if extra.is_file(): put(got.with_suffix('.json').name, extra.read_bytes()) if got.name != src.name else put(extra.name, extra.read_bytes())
        if got is None: unplaced.append(r['name'])
        lines.append(f"- {r['name']}: {state} ({r['seconds']:.0f} s): voice/{r['sound']} sha256 {r['sha']}: " + (f'{got.name}: ' if got else '') + why)
    missing = [n for n in listen_all.NAMES if n not in {r['name'] for r in rows}]
    lines += [f'- {n}: NOT RUN: the job did not report it' for n in missing]
    text = '\n'.join([f"# Sound checks in the cloud: commit {res['commit'][:12]}, run {res.get('tag')}, {res.get('seconds', 0) / 60:.1f} job minutes",
                      'DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.', '', *lines]) + '\n'
    put(f'{date}_listen_cloud.md', text.encode())
    for l in lines: print('  ' + l)
    print(f'  reports: {audits}')
    return unplaced + missing


LISTEN_CODE = ('pipeline/qa/listen_all.py', 'pipeline/qa/listen_check.py', 'pipeline/qa/quote_join_check.py', 'pipeline/qa/monotony_gate.py', 'pipeline/qa/monotony.json',
               'pipeline/voice/scrap_check.py', 'pipeline/voice/spoken_forms.py', 'pipeline/voice/known_names.txt', 'pipeline/voice/directed.py', '.claude/skills/capital-unwrapped-brand/scripts/say.py')


def changed_since(root, commit, video):
    """-> why the reports of this commit are not of this checkout, else None: the narration's files (media.json by its voice rows) or the programs that judge them differ now"""
    rel = video.relative_to(root).as_posix()
    r = packs.git(root, 'diff', '--name-only', commit, '--', f'{rel}/voice', *LISTEN_CODE)
    if r.returncode: return f'this checkout cannot compare itself with commit {commit[:12]}'
    names = r.stdout.split()
    was = packs.git(root, 'show', f'{commit}:{rel}/media.json'); mj = video / 'media.json'
    if packs.voice_rows(was.stdout if was.returncode == 0 else None) != packs.voice_rows(mj.read_text() if mj.is_file() else None): names.append(f'{rel}/media.json (its voice rows)')
    return f'commit {commit[:12]} was judged and {len(names)} file(s) differ now, e.g. {names[0]}' if names else None


def listen_report(sha, check, seen):
    """-> True only when every check's report is in audits/"""
    for j in reversed(seen[check].jobs):      # the newest that reported: the download folder holds its files
        if not j.res: continue
        try: return not place_listen(j.res, ROOT / 'WORK/cloud_checks/checks' / sha / check)
        except Exception as e: print(f'  sound reports NOT placed ({why_of(e)}); run the same command again')
        return False
    return False


# ---------- what a person sees and does next ----------
def next_step(obs):
    """-> one line for a slot that is not GREEN"""
    state = obs.state
    if state == 'RED': return 'a red stays: fix it in a new commit'
    if state == 'RUNNING': return f"run the same command again; a hung job: python3 pipeline/paidjob.py abandon {next(j.tag for j in obs.jobs if j.state == 'RUNNING')}"
    if state == 'PENDING':
        lost = [j.tag for j in obs.jobs if j.state == 'PENDING' and j.hub == 'no-job-yet']
        if lost: return f'a launch got no reply: run the same command again; if no job appears: python3 pipeline/paidjob.py abandon {lost[0]}'
        return 'something could not be read: run the same command again; if it keeps failing: a new commit'
    if state == 'UNPROVEN':
        tag = next(j.tag for j in obs.jobs if j.state == 'UNPROVEN')
        cut = any(s.get('cut') for j in obs.jobs if j.state == 'UNPROVEN' and j.res for s in j.res.get('steps') or [])
        return ('cut by the job\'s time: split the change; or ' if cut else '') + f'it may have been red: run the same command again later; if it stays so: --accept-lost {tag} "why"'
    if state == 'BROKEN':
        return 'no red in it: --again buys another job, once the cause is fixed' if len(obs.jobs) < MAX_JOBS else f'{MAX_JOBS} jobs gave no verdict: fix the cause in a new commit'
    if state == 'ABSENT': return 'no job: run the same command once the printed reason is gone'
    return ''


def slot_lines(sha, slot, obs):
    """-> the report of one slot"""
    tags = ', '.join(f'{j.tag} {j.state}' for j in obs.jobs)
    step = next_step(obs)
    if slot.get('other'):
        if obs.state not in COUNTS: step = "another command's job: it does not count here"
    elif slot.get('steps', 0) is None and obs.state not in ('RED', 'RUNNING'): step = 'not a job of this plan: a new commit'      # nothing buys for it
    out = [f"  {slot['check']}: {obs.state}" + (f' ({tags})' if tags else '') + (f'; next: {step}' if obs.state != 'GREEN' else '')]
    out += [f'      {x}' for x in obs.faults]
    for j in obs.jobs:
        out += [f'      {j.tag}: {x}' for x in j.notes]
        if j.state == 'UNPROVEN' and any(n.startswith('the start marker') for n in j.notes): out.append(f'      {j.tag}: the start marker could not be read: run again first')
        if j.state == 'GREEN': continue
        out += [f'      RED {n}: ' + str((f or [f'exit {rc}'])[-1])[:200] for n, rc, f in j.reds[:8]]
        if j.res:
            if j.res.get('error'): out.append(f"      {j.res['error']}")
            for s in j.res.get('steps') or []:
                if not s['ok']: out.append(f"      {'NONE' if s.get('none') else 'FAIL'} {s['name']}" + (f": {s['none']}" if s.get('none') else ''))
                if not s['ok']: out += [f'        {l[:300]}' for l in s.get('failing') or []][-30:]
        if str((j.res or {}).get('image', '')).startswith(ci_image.HOST): out.append(f'      {j.tag} ran on the prebuilt image; to rule the image out, run a new commit with --no-image')
        w = (j.rec or {}).get('accepted_lost')
        if w: out.append('      ' + lost_line(j.tag, w))
    return out


def cost(seen):
    """-> (estimate, actual so far, jobs, is a cost still to come) of the jobs observed, from the ledger's rows (else their records)"""
    jobs = [j for o in seen.values() for j in o.jobs]
    rows = booked([ROOT / 'sessions/costs.csv', *[paidjob.ledger(j.rec) for j in jobs if j.rec]])
    est = act = 0.0; owed = False
    for j in jobs:
        rec = j.rec or {}; e = rows.get((j.tag, 'ESTIMATE')); a = rows.get((j.tag, 'ACTUAL'))
        c = a[0] if a else rec.get('actual_usd')
        est += e[0] if e else rec.get('est') or 0; act += c or 0; owed = owed or c is None
    return round(est, 4), round(act, 4), len(jobs), owed


def cost_text(seen):
    try: est, act, n, owed = cost(seen); return f"{n} jobs; cost: estimated ${est:.4f}, actual {'so far ' if owed else ''}${act:.4f}"
    except (Exception, SystemExit) as e: return f'cost not known ({type(e).__name__})'


def red_lines(reds): return [f'RED {check}: {n}: ' + str((f or [f'exit {rc}'])[-1])[:200] for check, rows in reds.items() for n, rc, f in rows]


def lost_line(tag, w): return f"ACCEPTED AS LOST: run {tag} ({w['check']}), hub stage {w['stage']}, hub message {w['message']!r}; reason given {w['when']}: {w['why']}"


def accept_lost(api, sha, slots, pairs, keep=lambda check, reds: None):
    """the explicit, recorded word that an UNPROVEN run of this commit is taken as lost (--again may then buy another): stored in its run record, printed in every later report"""
    for tag, why in pairs:
        if not why.strip(): raise NoVerdict('REFUSED: --accept-lost needs a reason')
        rec = paidjob.find(tag=tag)
        slot = next((s for s in slots if rec and rec['key'] == s['key']), None)
        if not slot: raise NoVerdict(f'REFUSED: {tag} has no run record here that belongs to this check of commit {sha[:12]} (run the command once without --accept-lost; python3 pipeline/paidjob.py status)')
        if rec.get('accepted_lost'): continue      # the same command repeated: the word is recorded already
        j = read_job(api, slot, tag, rec, None)
        if j.reds: keep(slot['check'], j.reds)
        if j.state != 'UNPROVEN': raise NoVerdict(f'REFUSED: run {tag} is {j.state}, not UNPROVEN: nothing is accepted')
        try:
            s = api.inspect_job(job_id=rec['job_id']).status; stage, message = str(s.stage), str(getattr(s, 'message', None) or '')[:300]
        except Exception as e: stage, message = rec.get('stage'), f'the hub could not be asked ({type(e).__name__})'
        word = dict(check=slot['check'], stage=stage, message=message, why=why.strip(), when=paidjob.now_utc())
        with paidjob.locked(): paidjob.save(dict(paidjob.find(tag=tag), accepted_lost=word))
        print(lost_line(tag, word))


def poll(api, sha, slots, wait, keep=lambda check, reds: None):
    """observe until nothing runs or `wait` seconds are over; buys nothing"""
    end = time.time() + wait
    while True:
        seen = observe(api, sha, slots, keep)
        if not any(o.state == 'RUNNING' for o in seen.values()) or time.time() >= end: return seen
        time.sleep(min(POLL, max(0.1, end - time.time())))


# ---------- the command ----------
def job_source(): return (ROOT / 'pipeline/cloudjobs/run_check.py').read_text()


def slots_of(o, sha, source):
    """the slots of a standalone command, worked out from its arguments"""
    if o.mode == 'suite' and o.shards != 1:
        if o.targets: raise NoVerdict('suite takes no target')
        return shard_slots(sha, source, o.shards, timeout=o.timeout, flavor=o.flavor)
    check, video, part = plan(o.mode, o.targets, sha)
    if o.mode == 'pictures':      # a scene film owes no note_screen (the job says so): it is not expected, so it is neither passed nor missed
        steps = [s for s in PICTURE_STEPS if not (part.get('scene_film') and s == 'note_screen')]
        return [make_slot(sha, source, check, o.mode, part, part, steps, timeout=o.timeout, video=video, flavor=o.flavor, image=IMAGE)]
    if o.mode == 'listen':      # the date is the reports' name, never part of the key: a run of yesterday's commit is read, not bought again
        return [make_slot(sha, source, check, o.mode, dict(part, date=clock.today().isoformat()), part, list(listen_all.NAMES), timeout=o.timeout, video=video, flavor=o.flavor, image=IMAGE)]
    setup, cmds, _ = ci_plan(sha)
    spec = dict(part, user='runner', setup=setup, **({'steps': cmds} if o.mode == 'suite' else {}))
    return [make_slot(sha, source, check, o.mode, spec, spec, suite_steps(cmds) if o.mode == 'suite' else part['files'], timeout=o.timeout, video=video, flavor=o.flavor)]


def run(api, o, reds):
    sha, branch, url = pushed_commit(o.commit); source = job_source(); slots = slots_of(o, sha, source)
    gather(sha, reds)
    def keep(check, found): add_reds(reds.setdefault(check, []), found); write_red(sha, check, found)
    extra, lost = others(api, sha, slots) if o.mode == 'suite' else ([], [])
    every = slots + extra
    if o.accept_lost: accept_lost(api, sha, every, o.accept_lost, keep)
    seen = observe(api, sha, every, keep); overlay(seen, reds)
    notes = lost or launch(api, sha, branch, url, source, every, seen, o.again, bool(reds), no_image=o.no_image)
    seen = poll(api, sha, every, o.wait, keep)
    if o.mode == 'suite':      # asked again: a job another command bought meanwhile
        late, more = others(api, sha, every); seen.update(observe(api, sha, late, keep, running(seen))); every += late
        notes += [x for x in more if x not in notes]; lost = lost or more
    gather(sha, reds); overlay(seen, reds)
    results = {c: next(j.res for j in x.jobs if j.state == 'GREEN') for c, x in seen.items() if x.state == 'GREEN'}
    faults = merge(files_at(sha), results, len(slots)) if len(slots) > 1 and len(results) == len(slots) else []      # several slots: a suite in shards
    code = verdict(counted(every, seen) + (['PENDING'] if lost else []), bool(reds), faults)
    try:      # the report cannot change the exit code
        for s in every:
            for line in slot_lines(sha, s, seen[s['check']]): print(line)
        for line in red_lines(reds) + notes + faults: print('  ' + line)
        if o.mode in ('pictures', 'listen') and code != 3:      # listen_review1:L3: a command that placed nothing usable does not end in a pass
            placed = (pictures_report if o.mode == 'pictures' else listen_report)(sha, slots[0]['check'], seen)
            if not placed and code == 0: code = 2; print('  no usable ' + ('pictures pack' if o.mode == 'pictures' else 'set of sound reports') + ' was placed: not a pass')
        if faults: print('  the test files do not add up: fix the cause in a new commit; this commit gets no verdict')
        folder = ROOT / 'WORK/cloud_checks/checks' / sha
        print(f"{'STILL RUNNING' if code == 3 else o.mode.upper() + ' ' + STATE[code]}: commit {sha[:12]}; {cost_text(seen)}; files: {folder}")
        if code == 3: print('  Run the same command again (without --again).')
        if code in (2, 3): print(f'  For these jobs the same command again means with --commit {sha}: without it a newer commit buys new ones.')
    except Exception as e: print(f'the report could not be printed whole ({why_of(e)}); verdict: {STATE[code]}')
    return code


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mode', choices=('suite', 'tests', 'pictures', 'listen')); a.add_argument('targets', nargs='*')
    a.add_argument('--commit', default='HEAD'); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true')
    a.add_argument('--timeout', type=int, default=0); a.add_argument('--flavor', default='cpu-upgrade'); a.add_argument('--shards', type=int, default=0)
    a.add_argument('--accept-lost', nargs=2, metavar=('TAG', 'WHY'), action='append')
    a.add_argument('--no-image', action='store_true')
    o = a.parse_args(argv)
    reds = {}
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        return run(api, o, reds)
    except (Exception, paidjob.Stop) as e:      # never "the check failed" for an error; a red that was seen stays one
        now = git('rev-parse', '--verify', f'{o.commit}^{{commit}}').stdout.strip()
        print(e if isinstance(e, (NoVerdict, paidjob.Stop)) else f'no verdict ({why_of(e)}). Run the same command again: a job that exists is read, not bought again (keep --commit {now or o.commit}: a newer commit buys new jobs).')
        gather(o.commit, reds)
        for line in red_lines(reds): print('  ' + line)
        return 1 if reds else 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
