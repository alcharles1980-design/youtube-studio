#!/usr/bin/env python3
"""G18 (15 Dec 2026): scripts/repo_ci.sh fails CLOSED. A broken or missing .agent-team.yaml, an empty test line or a missing adapter
must exit 1 with one plain line, never "nothing to run" and exit 0. Each case runs in a scratch copy of the three files it needs."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
bad = []

def scratch(yaml):
    d = Path(tempfile.mkdtemp(prefix='ci_closed_'))
    (d / 'scripts').mkdir()
    for f in ('repo_ci.sh', 'adapter.py'):
        shutil.copy(ROOT / 'scripts' / f, d / 'scripts' / f)
    if yaml is not None: (d / '.agent-team.yaml').write_text(yaml)
    return d

def run(d, *a):
    return subprocess.run(['bash', str(d / 'scripts/repo_ci.sh'), *a], capture_output=True, text=True, cwd=d)

def expect(name, r, rc, word):
    out = (r.stdout + r.stderr).strip()
    ok = r.returncode == rc and word in out and 'nothing to run' not in out
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'  (rc {r.returncode}: {out[:200]})'))
    if not ok: bad.append(name)

d = scratch('project: x\ntest: echo RAN\n'); expect('a good file runs the test', run(d, '--test'), 0, 'RAN')
d = scratch('project: x\ntest: [unclosed\n  : : bad\n'); expect('a broken yaml file fails', run(d, '--test'), 1, 'FAIL')
d = scratch(None); expect('a missing yaml file fails', run(d, '--test'), 1, 'is missing')
d = scratch('project: x\ntest:\n'); expect('an empty test line fails', run(d, '--test'), 1, "no 'test' line")
d = scratch('project: x\ntest: echo RAN\n'); (d / 'scripts/adapter.py').unlink(); expect('a missing adapter fails', run(d, '--test'), 1, 'adapter.py is missing')
d = scratch('project: x\ntest: echo RAN\n'); (d / 'scripts/adapter.py').write_text('import sys; sys.exit(7)\n'); expect('an adapter that fails fails', run(d, '--test'), 1, 'FAIL')
print('repo_ci closed test:', 'all good' if not bad else f'{len(bad)} FAILED')
sys.exit(1 if bad else 0)
