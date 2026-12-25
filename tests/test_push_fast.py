#!/usr/bin/env python3
"""A push runs the static checks only, and nothing it stopped running is lost before a merge (Albert, 25 Dec 2026: speed up what every later change waits for).
The real .githooks/pre-push and the real scripts/repo_ci.sh and adapter in a scratch repo whose test command records how it was called."""
import os, pathlib, shutil, subprocess, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails.append(name); print('     ' + str(detail)[-600:])

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work = td / 'w'; (work / 'tests').mkdir(parents=True)
    for d in ('.githooks', 'scripts'): shutil.copytree(ROOT / d, work / d, ignore=shutil.ignore_patterns('__pycache__'))
    # the stand-in for tests/check_repo.py: it notes its arguments, and refuses when the commit holds bad.txt
    (work / 'tests/check.py').write_text(f"import pathlib, sys\nopen({str(td / 'calls')!r}, 'a').write(' '.join(sys.argv[1:]) + '\\n')\nsys.exit(3 if pathlib.Path('bad.txt').exists() else 0)\n")
    (work / 'tests/test_hooks.sh').write_text(f'echo x >> {td}/selftests\n')
    (work / '.agent-team.yaml').write_text(f'project: x\ntest: python3 -B tests/check.py\nci_setup: touch {td}/setup\n')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'CHECK_REPO'))}; e['GIT_CONFIG_GLOBAL'] = '/dev/null'
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], check=True, capture_output=True, text=True, env=e).stdout.strip()
    g('init', '-q', '-b', 'feat/x'); g('add', '-A'); g('commit', '-qm', 'good'); good = g('rev-parse', 'HEAD')
    (work / 'bad.txt').write_text('x'); g('add', '-A'); g('commit', '-qm', 'bad'); bad = g('rev-parse', 'HEAD'); (work / 'bad.txt').unlink()
    def push(sha):
        for f in ('calls', 'selftests', 'setup'): (td / f).unlink(missing_ok=True)
        return subprocess.run(['bash', '.githooks/pre-push'], cwd=work, env=e, input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True, timeout=90)
    calls = lambda: (td / 'calls').read_text() if (td / 'calls').exists() else ''
    r = push(good)      # a first push of a branch that adds hooks and scripts: the case that used to run the self-tests too
    check('a push runs the repo test once, static checks only (--no-tests)', r.returncode == 0 and calls() == '--no-tests\n', (r.returncode, calls(), r.stderr))
    check('a push runs no hook self-tests and no CI setup', not (td / 'selftests').exists() and not (td / 'setup').exists(), r.stderr)
    r = push(bad)      # this folder no longer holds bad.txt: only a clean copy of the commit can see it
    check('a failing static check of the pushed commit refuses the push and names the command', r.returncode != 0 and 'scripts/repo_ci.sh --test --static' in r.stdout, r.stdout + r.stderr)
    r = push('1' * 40)      # a commit this clone cannot check out: the fallback runs on this folder, and runs the same static checks
    check('the fallback without a clean copy runs the static checks only too', r.returncode == 0 and calls() == '--no-tests\n', (r.returncode, calls(), r.stderr))
    def ci(*a):
        (td / 'calls').unlink(missing_ok=True)
        return subprocess.run(['bash', 'scripts/repo_ci.sh', *a], cwd=work, env=e, capture_output=True, text=True, timeout=60)
    r = ci(); check('repo_ci.sh with no option (what GitHub runs) passes no flag that skips tests', r.returncode == 0 and calls() == '\n' and (td / 'setup').exists(), (calls(), r.stderr))
    r = ci('--test', '--statik'); check('repo_ci.sh refuses an unknown option and runs nothing', r.returncode == 2 and calls() == '', (r.returncode, calls()))

# what left the push still stands between a change and main: the required check "test" needs every job that runs it
w = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text()); jobs = w['jobs']
runs = lambda j: '\n'.join(str(s.get('run', '')) for s in jobs[j]['steps'])
check('the required job "test" needs the hook self-tests and every test shard', {'hooks', 'shard'} <= set(jobs['test']['needs']), jobs['test'].get('needs'))
check('the job "hooks" runs tests/test_hooks.sh', 'bash tests/test_hooks.sh' in runs('hooks'), runs('hooks'))
line = [l for l in runs('shard').splitlines() if 'scripts/repo_ci.sh' in l]
check('the shards run the repo test in full (no --static, --fast or --no-tests)', len(line) == 1 and line[0].rstrip().endswith('bash scripts/repo_ci.sh'), line)
check('the workflow runs on every pull request', 'pull_request' in w[True], w[True])
print('\n'.join(fails) if fails else 'push fast ok'); sys.exit(1 if fails else 0)
