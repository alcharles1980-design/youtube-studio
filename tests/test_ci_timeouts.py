"""Every GitHub Actions job has its own time limit (23 Dec 2026).

On 23 Dec 2026 main's run 51355104380 had one test shard hang for 35 minutes with no output; GitHub's
default limit is 6 hours, so a hang would have held the ship queue (and burned runner minutes) all that time.
Each job now carries `timeout-minutes`, well above its measured time (validate shards 5-8 min, the others
under 2 min). This test fails if a job is added or edited without one, or with one above 60 minutes.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = 60

bad = []
files = sorted(glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yml')))
assert files, 'no workflow files found'
for f in files:
    with open(f) as fh:
        jobs = (yaml.safe_load(fh) or {}).get('jobs') or {}
    for name, job in jobs.items():
        if 'uses' in job:      # a reusable-workflow call has its own jobs and no timeout-minutes key
            continue
        t = job.get('timeout-minutes')
        if not isinstance(t, int) or not 1 <= t <= CAP:
            bad.append(f'{os.path.relpath(f, ROOT)}: job {name!r} has timeout-minutes {t!r} (need a whole number 1-{CAP})')

if bad:
    print('\n'.join(bad))
    sys.exit(1)
print(f'ci timeouts: every job in {len(files)} workflow files has its own limit (<= {CAP} min)')
