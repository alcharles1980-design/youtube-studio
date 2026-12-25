"""Every GitHub Actions job has its own time limit, and a hung CI setup fails on its own (23 Dec 2026).

On 23 Dec 2026 main's run 51355104380 had one test shard hang for 35 minutes in `repo_ci: setup` (apt/pip) with no
output; GitHub's default limit is 6 hours. Measured slowest successful jobs (GitHub jobs API, 13 runs): static 31 s,
hooks 6.3 min, shards 11.0 min, test 11 s; other workflows under 2 min. ship.sh waits SHIP_TIMEOUT (1800 s) for the run,
so the validate jobs must end well inside that: a hang then turns the required check red instead of running ship out of time.
"""
import glob
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = 60                       # any workflow job
VALIDATE_CAP = 25              # validate.yml: under ship.sh's wait (minutes), with room for queueing and the test job

bad = []
files = sorted(glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yml')) + glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yaml')))
assert files, 'no workflow files found'
for f in files:
    with open(f) as fh:
        jobs = (yaml.safe_load(fh) or {}).get('jobs') or {}
    cap = VALIDATE_CAP if os.path.basename(f).startswith('validate.') else CAP
    for name, job in jobs.items():
        if 'uses' in job:      # a reusable-workflow call has its own jobs and no timeout-minutes key
            continue
        t = job.get('timeout-minutes')
        if type(t) is not int or not 1 <= t <= cap:      # type(): a YAML true is a bool, which isinstance(int) would accept
            bad.append(f'{os.path.relpath(f, ROOT)}: job {name!r} has timeout-minutes {t!r} (need a whole number 1-{cap})')

# ship.sh's wait must stay above the validate limits
m = re.search(r'SHIP_TIMEOUT:-(\d+)', open(os.path.join(ROOT, 'scripts', 'ship.sh')).read())
if not m or int(m.group(1)) < (VALIDATE_CAP + 5) * 60:
    bad.append(f'scripts/ship.sh: SHIP_TIMEOUT default {m and m.group(1)} s is not above the validate job cap ({VALIDATE_CAP} min) plus 5 min')

# the apt part of ci_setup bounds itself: its wall-clock limits (each apt-get try) add up to at most SETUP_APT_MAX s, and that
# plus the slowest measured shard tests (11.0 min: run 51475772306 shard 5, 661 s, 23 Dec 2026) plus 2 min fits the shard job's limit; the workflow step sets no
# extra env (pipeline/cloud_checks.py ci_plan accepts only SHARD there; review ciapt_review2 B1)
SETUP_APT_MAX, SLOWEST_SHARD_TESTS_MIN = 600, 11.1      # 120 s for the cached packages, then 480 s to download if they did not install
setup = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'adapter.py'), 'get', 'ci_setup'], cwd=ROOT, capture_output=True, text=True).stdout
limits = [int(x) for x in re.findall(r'timeout(?:\s+--?[\w-]+(?:\s+\d+)?)*?\s+(\d+)\s+sudo (?:apt-get|dpkg -i)', setup)]
if len(limits) != setup.count('apt-get') + setup.count('dpkg -i') or not limits:
    bad.append(f'ci_setup: every apt-get must run under its own timeout (found {len(limits)} limits for the apt-get and dpkg -i calls)')
elif sum(limits) > SETUP_APT_MAX:
    bad.append(f'ci_setup: apt limits add up to {sum(limits)} s, over {SETUP_APT_MAX} s')
with open(os.path.join(ROOT, '.github', 'workflows', 'validate.yml')) as fh:
    shard = yaml.safe_load(fh)['jobs']['shard']
if SETUP_APT_MAX / 60 + SLOWEST_SHARD_TESTS_MIN + 2 > shard.get('timeout-minutes', 0):
    bad.append(f'validate.yml shard: apt setup {SETUP_APT_MAX} s + slowest tests {SLOWEST_SHARD_TESTS_MIN} min + 2 min is over the job limit')
step = next((st for st in shard['steps'] if 'repo_ci.sh' in str(st.get('run', ''))), {})
if set((step.get('env') or {})) != {'SHARD'}:
    bad.append(f'validate.yml shard step env must be exactly SHARD (pipeline/cloud_checks.py ci_plan refuses anything else), got {sorted(step.get("env") or {})}')

# behaviour: the real ci_setup line, with stub sudo/apt-get/pip: a first apt-get update that hangs is cut and retried
with tempfile.TemporaryDirectory() as d:
    stub = os.path.join(d, 'bin'); os.makedirs(stub); st = os.path.join(d, 'state')
    open(os.path.join(stub, 'sudo'), 'w').write('#!/bin/bash\nexec "$@"\n')
    open(os.path.join(stub, 'dpkg'), 'w').write('#!/bin/bash\nexit 0\n')
    open(os.path.join(stub, 'pip'), 'w').write('#!/bin/bash\necho PIP-RAN\n')
    open(os.path.join(stub, 'apt-get'), 'w').write(f'#!/bin/bash\nif [[ " $* " == *" update "* ]] && [ ! -f {st} ]; then touch {st}; sleep 30; fi\necho "apt-get $*"\n')
    for f in os.listdir(stub): os.chmod(os.path.join(stub, f), 0o755)
    fast = re.sub(r'timeout (--foreground -k \d+ )?(\d+)', lambda m: f'timeout {m.group(1) or ""}2', setup)   # 2 s limits for the test
    p = subprocess.run(['bash', '-euo', 'pipefail', '-c', fast], cwd=d, capture_output=True, text=True, timeout=60,
                       env={**{k: v for k, v in os.environ.items() if k != 'GITHUB_ACTIONS'}, 'HOME': d, 'PATH': stub + os.pathsep + os.environ['PATH']})
    if p.returncode or 'PIP-RAN' not in p.stdout or p.stdout.count('update') < 1 or not re.search(r'install -y -q .*ffmpeg jq', p.stdout):
        bad.append(f'ci_setup: a hung first apt-get update was not cut and retried (rc {p.returncode}; out {p.stdout[-300:]!r}; err {p.stderr[-200:]!r})')

# behaviour (first finding of the apt-cache review, round 1): the first install fails AND `dpkg --configure -a` fails: the second install must still run
with tempfile.TemporaryDirectory() as d:
    stub = os.path.join(d, 'bin'); os.makedirs(stub); st = os.path.join(d, 'tried')
    open(os.path.join(stub, 'sudo'), 'w').write('#!/bin/bash\nexec "$@"\n')
    open(os.path.join(stub, 'dpkg'), 'w').write('#!/bin/bash\nif [[ " $* " == *" --configure "* ]]; then exit 1; fi\nexit 0\n')
    open(os.path.join(stub, 'pip'), 'w').write('#!/bin/bash\necho PIP-RAN\n')
    open(os.path.join(stub, 'apt-get'), 'w').write(f'#!/bin/bash\nif [[ " $* " == *" install "* ]] && [ ! -f {st} ]; then touch {st}; exit 100; fi\necho "apt-get $*"\n')
    for f in os.listdir(stub): os.chmod(os.path.join(stub, f), 0o755)
    p = subprocess.run(['bash', '-euo', 'pipefail', '-c', setup], cwd=d, capture_output=True, text=True, timeout=120,
                       env={**{k: v for k, v in os.environ.items() if k != 'GITHUB_ACTIONS'}, 'HOME': d, 'PATH': stub + os.pathsep + os.environ['PATH']})
    if p.returncode or 'PIP-RAN' not in p.stdout:
        bad.append(f'ci_setup: after a failed install and a failed dpkg --configure -a the second install did not run (rc {p.returncode}; out {p.stdout[-200:]!r}; err {p.stderr[-200:]!r})')

# behaviour: the .deb cache (the real ci_setup line; the stub apt-get writes a .deb where it is told to download)
def cached_run(github, cached, broken=False):
    with tempfile.TemporaryDirectory() as d:
        stub = os.path.join(d, 'bin'); os.makedirs(stub); c = os.path.join(d, '.cache', 'ys-apt'); log = os.path.join(d, 'apt.log')
        if cached:
            os.makedirs(c); open(os.path.join(c, 'old_1.deb'), 'w').close()
        open(os.path.join(stub, 'sudo'), 'w').write('#!/bin/bash\nexec "$@"\n')
        open(os.path.join(stub, 'pip'), 'w').write('#!/bin/bash\nexit 0\n')
        # a broken cache: dpkg -i fails, and so does `dpkg --configure -a` after it (that must not end the setup)
        open(os.path.join(stub, 'dpkg'), 'w').write(f'''#!/bin/bash
case "$1" in -i) echo "dpkg $*" >> {log}; exit {int(broken)} ;; --configure) exit {int(broken)} ;; esac
exit 0
''')
        open(os.path.join(stub, 'apt-get'), 'w').write(f'''#!/bin/bash
echo "$*" >> {log}
for a in "$@"; do case "$a" in Dir::Cache::archives=*) touch "${{a#*=}}new_2.deb" ;; esac; done
exit 0
''')
        for f in os.listdir(stub):
            os.chmod(os.path.join(stub, f), 0o755)
        env = {k: v for k, v in os.environ.items() if k != 'GITHUB_ACTIONS'}
        env.update(HOME=d, PATH=stub + os.pathsep + env['PATH'], **({'GITHUB_ACTIONS': 'true'} if github else {}))
        p = subprocess.run(['bash', '-euo', 'pipefail', '-c', setup], cwd=d, capture_output=True, text=True, timeout=60, env=env)
        calls = open(log).read().splitlines() if os.path.exists(log) else []
        return p.returncode, calls, sorted(os.listdir(c)) if os.path.isdir(c) else []


rc, calls, kept = cached_run(github=True, cached=False)
if rc or kept != ['new_2.deb'] or any(x.startswith('dpkg') for x in calls):
    bad.append(f'ci_setup: a cold run on GitHub must download and keep the .deb files (rc {rc}, calls {calls}, kept {kept})')
rc, calls, kept = cached_run(github=True, cached=True)
if rc or len(calls) != 1 or not calls[0].startswith('dpkg -i ') or 'old_1.deb' not in calls[0]:
    bad.append(f'ci_setup: a warm run must install the cached files and ask the mirror for nothing (rc {rc}, calls {calls})')
rc, calls, kept = cached_run(github=True, cached=True, broken=True)
if rc or not any(x.endswith('update') for x in calls) or 'new_2.deb' not in kept:
    bad.append(f'ci_setup: cached files that do not install must fall back to the download (rc {rc}, calls {calls}, kept {kept})')
rc, calls, kept = cached_run(github=False, cached=True)
if rc or any(x.startswith('dpkg') for x in calls) or kept != ['old_1.deb']:
    bad.append(f'ci_setup: off GitHub (the cloud job) the cache is neither read nor written (rc {rc}, calls {calls}, kept {kept})')


# behaviour: a setup that hangs fails with its own message, and one stopped by its own inner limit is not reported as the outer one
# (run repo_ci.sh in a scratch repo with a stub adapter)
def repo_ci(setup_line, limit):
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'scripts'))
        open(os.path.join(d, '.agent-team.yaml'), 'w').write('stub: true\n')
        with open(os.path.join(ROOT, 'scripts', 'repo_ci.sh')) as fh:
            open(os.path.join(d, 'scripts', 'repo_ci.sh'), 'w').write(fh.read())
        open(os.path.join(d, 'scripts', 'adapter.py'), 'w').write(
            f"import sys\nif sys.argv[1]=='check': sys.exit(0)\nprint({{'ci_setup': {setup_line!r}, 'test': 'echo TESTS-RAN'}}[sys.argv[2]])\n")
        return subprocess.run(['bash', 'scripts/repo_ci.sh'], cwd=d, capture_output=True, text=True, timeout=60,
                              env={**os.environ, 'REPO_CI_SETUP_LIMIT': str(limit)})


p = repo_ci('sleep 30', 2)
if p.returncode == 0 or 'TESTS-RAN' in p.stdout or 'setup ran past 2 s' not in p.stderr:
    bad.append(f'repo_ci.sh: a hung setup did not fail on its own limit (rc {p.returncode}; out {p.stdout[-200:]!r}; err {p.stderr[-200:]!r})')
for line in ('timeout 1 sleep 30', 'exit 137'):
    p = repo_ci(line, 30)
    if p.returncode == 0 or 'TESTS-RAN' in p.stdout or 'setup ran past' in p.stderr or 'own time limits' not in p.stderr:
        bad.append(f'repo_ci.sh: {line!r} inside the outer limit must not read as "ran past" (rc {p.returncode}; err {p.stderr[-300:]!r})')
p = repo_ci('exit 3', 30)
if p.returncode != 3 or 'TESTS-RAN' in p.stdout:
    bad.append(f'repo_ci.sh: any other setup failure keeps its exit code (rc {p.returncode})')

# behaviour: check_repo's own per-file limit. Its real test loop, on stub files: a file named in tests/time_limits.txt gets its own limit, any other keeps the default
def loop_on_stubs():
    src = open(os.path.join(ROOT, 'tests', 'check_repo.py')).read()
    loop = src[src.index('\nTEST_LIMIT = ') + 1:src.index('\n# Lint (audit row 15')]
    sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'tests')]
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'tests')); subprocess.run(['git', 'init', '-q', d], check=True)
        files = ['test_c9_clean_tree.py', 'test_stub_not_named.py']
        open(os.path.join(d, 'tests', 'time_limits.txt'), 'w').write('test_c9_clean_tree.py 1200  # stub\n')
        for f in files: open(os.path.join(d, 'tests', f), 'w').write('import time\ntime.sleep(4)\n')
        g = dict(os=os, sys=sys, time=time, pathlib=pathlib, ROOT=pathlib.Path(d), NO_TESTS=False, FAST=False, TEST_FILES=files, SKIPPED=[], SLOW=set(files), fails=[], LAPS=[], test_env=lambda t: dict(os.environ))
        old = os.environ.get('CHECK_REPO_TEST_LIMIT'); os.environ['CHECK_REPO_TEST_LIMIT'] = '2'
        try: exec(compile(loop, 'check_repo test loop', 'exec'), g)
        finally: os.environ.pop('CHECK_REPO_TEST_LIMIT') if old is None else os.environ.update(CHECK_REPO_TEST_LIMIT=old)
        return g['fails']


hung = loop_on_stubs()
if len(hung) != 1 or 'test_stub_not_named.py HUNG: no result in 2 s' not in hung[0]:
    bad.append(f'check_repo: a file named in tests/time_limits.txt must get its own limit and any other the default, got {hung}')

if bad:
    print('\n'.join(bad))
    sys.exit(1)
print(f'ci timeouts: every job in {len(files)} workflow files has its own limit (validate <= {VALIDATE_CAP} min, others <= {CAP}); a hung setup fails on its own')
