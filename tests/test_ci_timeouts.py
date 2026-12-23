"""Every GitHub Actions job has its own time limit, and a hung CI setup fails on its own (23 Dec 2026).

On 23 Dec 2026 main's run 51355104380 had one test shard hang for 35 minutes in `repo_ci: setup` (apt/pip) with no
output; GitHub's default limit is 6 hours. Measured slowest successful jobs (GitHub jobs API, 13 runs): static 31 s,
hooks 6.3 min, shards 9.5 min, test 11 s; other workflows under 2 min. ship.sh waits SHIP_TIMEOUT (1800 s) for the run,
so the validate jobs must end well inside that: a hang then turns the required check red instead of running ship out of time.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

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

# behaviour: a setup that hangs fails with its own message (run repo_ci.sh in a scratch repo with a stub adapter)
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, 'scripts'))
    open(os.path.join(d, '.agent-team.yaml'), 'w').write('stub: true\n')
    with open(os.path.join(ROOT, 'scripts', 'repo_ci.sh')) as fh:
        open(os.path.join(d, 'scripts', 'repo_ci.sh'), 'w').write(fh.read())
    open(os.path.join(d, 'scripts', 'adapter.py'), 'w').write(
        "import sys\nif sys.argv[1]=='check': sys.exit(0)\nprint({'ci_setup':'sleep 30','test':'echo TESTS-RAN'}[sys.argv[2]])\n")
    p = subprocess.run(['bash', 'scripts/repo_ci.sh'], cwd=d, capture_output=True, text=True, timeout=60,
                       env={**os.environ, 'REPO_CI_SETUP_LIMIT': '2'})
    if p.returncode == 0 or 'TESTS-RAN' in p.stdout or 'setup ran past 2 s' not in p.stderr:
        bad.append(f'repo_ci.sh: a hung setup did not fail on its own limit (rc {p.returncode}; out {p.stdout[-200:]!r}; err {p.stderr[-200:]!r})')

if bad:
    print('\n'.join(bad))
    sys.exit(1)
print(f'ci timeouts: every job in {len(files)} workflow files has its own limit (validate <= {VALIDATE_CAP} min, others <= {CAP}); a hung setup fails on its own')
