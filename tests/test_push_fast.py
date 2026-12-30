#!/usr/bin/env python3
"""A push runs the static checks only, and nothing it stopped running is lost before a merge (Albert, 25 Dec 2026: speed up what every later change waits for).
The real .githooks/pre-push and the real scripts/repo_ci.sh and adapter in a scratch repo whose test command records how it was called.
The table (the review of this change): the hook FAILS CLOSED. Each step of it is broken in each way; every row must refuse the push."""
import os, pathlib, shutil, subprocess, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails.append(name); print('     ' + str(detail)[-600:])

ZERO = '0' * 40
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work = td / 'w'; (work / 'tests').mkdir(parents=True)
    for d in ('.githooks', 'scripts'): shutil.copytree(ROOT / d, work / d, ignore=shutil.ignore_patterns('__pycache__'))
    # the stand-in for tests/check_repo.py: it notes its arguments, and refuses when the commit holds bad.txt
    (work / 'tests/check.py').write_text(f"import os, pathlib, sys\nopen({str(td / 'calls')!r}, 'a').write(' '.join(sys.argv[1:]) + (' GIT_DIR-inherited' if 'GIT_DIR' in os.environ else '') + '\\n')\nsys.exit(3 if pathlib.Path('bad.txt').exists() else 0)\n")
    (work / 'tests/test_hooks.sh').write_text(f"echo x >> '{td}/selftests'\n")
    yml = lambda test: f"project: x\ntest: {test}\nci_setup: touch '{td}/setup'\n"
    (work / '.agent-team.yaml').write_text(yml('python3 -B tests/check.py'))
    (work / 'big.bin').write_bytes(b'x' * 300_000)      # for the row where writing the clean copy really fails (a file size limit)
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_', 'CHECK_REPO'))}; e['GIT_CONFIG_GLOBAL'] = '/dev/null'
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], check=True, capture_output=True, text=True, env=e).stdout.strip()
    g('init', '-q', '-b', 'feat/x'); g('add', '-A'); g('commit', '-qm', 'good'); good = g('rev-parse', 'HEAD')
    (work / 'bad.txt').write_text('x'); g('add', '-A'); g('commit', '-qm', 'bad'); bad = g('rev-parse', 'HEAD')
    def variant(name, change):
        """A commit on top of `good` with one thing changed; the folder is left clean at `good`."""
        g('checkout', '-qf', good); g('checkout', '-qb', name); change(); g('add', '-A'); g('commit', '-qm', name); sha = g('rev-parse', 'HEAD'); g('checkout', '-qf', 'feat/x'); g('reset', '-q', '--hard', good); return sha
    g('reset', '-q', '--hard', good)
    def test_line(name, line): return variant(name, lambda: (work / '.agent-team.yaml').write_text(yml(line)))
    broken = {
        'the check is killed (kill -9)': test_line('k9', "'kill -9 $$ #'"),
        'the check is terminated (TERM)': test_line('term', "'kill -TERM $$ #'"),
        'the check crashes': test_line('crash', """'python3 -c "raise RuntimeError(1)" #'"""),
        'a tool the check needs is missing': test_line('notool', "'no-such-tool-xyz #'"),
        'the check times out': test_line('slow', "'timeout 1 sleep 9 #'"),
        'the pushed commit has no test line': variant('noline', lambda: (work / '.agent-team.yaml').write_text('project: x\n')),
        'the pushed commit has no .agent-team.yaml': variant('noyaml', lambda: (work / '.agent-team.yaml').unlink()),
        'the pushed commit has no scripts/repo_ci.sh': variant('noci', lambda: (work / 'scripts/repo_ci.sh').unlink()),
    }
    shims = td / 'shims'
    def shim(tool, pattern, do):
        """A stand-in for `tool` that does `do` when its arguments hold `pattern`, else runs the real one."""
        shutil.rmtree(shims, ignore_errors=True); shims.mkdir()
        p = shims / tool; p.write_text(f'#!/usr/bin/env bash\ncase " $* " in *"{pattern}"*) {do} ;; esac\nexec {shutil.which(tool)} "$@"\n'); p.chmod(0o755)
        return {'PATH': f'{shims}:{e["PATH"]}'}
    def push(sha, env=None, limit_kb=None, raw=None, remote_sha=ZERO):
        for f in ('calls', 'selftests', 'setup'): (td / f).unlink(missing_ok=True)
        cmd = ['bash', '.githooks/pre-push'] if limit_kb is None else ['bash', '-c', f'ulimit -f {limit_kb}; exec bash .githooks/pre-push']
        return subprocess.run(cmd, cwd=work, env={**e, **(env or {})}, input=raw if raw is not None else f'refs/heads/feat/x {sha} refs/heads/feat/x {remote_sha}\n',
                              capture_output=True, text=True, timeout=90)
    calls = lambda: (td / 'calls').read_text() if (td / 'calls').exists() else ''
    # each row names the words of the refusal it is about: a later step failing too must not stand in for a guard that is gone
    def refused(name, r, why): check(f'refused: {name}', r.returncode != 0 and why in r.stdout + r.stderr, (r.returncode, calls(), r.stdout, r.stderr))
    r = push(good, {'GIT_DIR': str(work / '.git')})
    check("the check does not inherit the hook's GIT_DIR", r.returncode == 0 and calls() == '--no-tests\n', (calls(), r.stderr))

    r = push(good)      # a first push of a branch that adds hooks and scripts: the case that used to run the self-tests too
    check('a push runs the repo test once, static checks only (--no-tests)', r.returncode == 0 and calls() == '--no-tests\n', (r.returncode, calls(), r.stderr))
    check('a push runs no hook self-tests and no CI setup', not (td / 'selftests').exists() and not (td / 'setup').exists(), r.stderr)
    r = push(bad)      # this folder does not hold bad.txt: only a clean copy of the commit can see it
    check('a failing static check of the pushed commit refuses the push and names the command', r.returncode != 0 and 'scripts/repo_ci.sh --test --static' in r.stdout, r.stdout + r.stderr)

    # the table: every row pushes while THIS folder is clean and green, so a fallback onto the folder would pass
    refused('the commit cannot be read (an id this clone does not hold)', push('1' * 40), 'is not a commit this clone can read')
    refused('a ref line with fields missing', push('', raw='refs/heads/feat/x\n'), 'a line of the refs to push could not be read')
    refused('the clean copy cannot be written (a real write error part way through the checkout)', push(bad, limit_kb=100), 'could not be checked out')
    refused('git worktree add fails', push(bad, shim('git', ' worktree add ', 'echo "fatal: No space left on device" >&2; exit 128')), 'could not be checked out into a clean copy (disk full')
    refused('git cat-file fails', push(bad, shim('git', ' cat-file ', 'exit 128')), 'is not a commit this clone can read')
    refused('git cannot name its common directory', push(good, shim('git', ' --git-common-dir ', 'exit 128')), 'common directory')
    refused('git cannot list the variables to clear', push(good, shim('git', ' --local-env-vars ', 'exit 128')), 'variables a check must not inherit')
    refused('mktemp fails', push(bad, shim('mktemp', '', 'exit 1')), 'no temporary file could be made')
    refused('mktemp -d fails', push(bad, shim('mktemp', ' -d ', 'exit 1')), 'no temporary folder could be made')
    refused('mktemp -d prints nothing', push(bad, shim('mktemp', ' -d ', 'exit 0')), 'no temporary folder could be made')
    refused('TMPDIR is a folder that does not exist', push(bad, {'TMPDIR': str(td / 'no-such-folder')}), 'no temporary file could be made')
    refused('df fails', push(good, shim('df', '', 'exit 1')), 'could not be read (df)')
    refused('df prints no number', push(good, shim('df', '', 'echo nonsense; exit 0')), 'could not be read (df)')
    r = push(good, shim('df', '', r'printf "h\nfs 900000 1 61440 1%% /tmp\n"; exit 0'))
    check('refused: under the disk floor, in plain words with the two figures', r.returncode != 0 and '60 MB free' in r.stderr and '500 MB' in r.stderr and calls() == '', (r.returncode, r.stderr))
    refused('python3 is missing', push(good, shim('python3', '', 'exit 127')), 'the secret scan of the commits being sent could not run')
    for name, sha in broken.items(): refused(name, push(sha), 'the repo test (on a clean copy')
    (work / '.agent-team.yaml').unlink(); r = push(bad); g('checkout', '-q', '.agent-team.yaml')
    refused('a red commit pushed from a folder that has lost its .agent-team.yaml', r, 'the repo test (on a clean copy')
    g('config', 'core.sparseCheckout', 'true'); (work / '.git/info').mkdir(exist_ok=True); (work / '.git/info/sparse-checkout').write_text('/*\n!/bad.txt\n')
    r = push(bad); g('config', '--unset', 'core.sparseCheckout'); (work / '.git/info/sparse-checkout').unlink()
    refused('a sparse checkout would leave the red file out of the clean copy', r, 'the repo test (on a clean copy')
    rec = work / '.git/ship-state-feat-x'
    rec.write_text('PR=1\nAUTO=1\n'); r = push(good); check('refused: auto-merge is on', r.returncode != 0 and 'auto-merge is on' in r.stderr, r.stderr)
    refused('the auto-merge record cannot be searched (sed fails)', push(good, shim('sed', 'AUTO', 'exit 2')), 'the ship record')
    rec.unlink(); rec.mkdir(); refused('the auto-merge record cannot be read (not a file)', push(good), 'the ship record'); rec.rmdir()
    low = r'printf "h\nfs 900000 1 61440 1%% x\n"; exit 0'
    refused('the disk of TMPDIR is low, /tmp is not', push(good, {**shim('df', f' {td} ', low), 'TMPDIR': str(td)}), f'60 MB free on the disk of {td}')
    refused('the disk of /tmp is low, TMPDIR is not', push(good, {**shim('df', ' /tmp ', low), 'TMPDIR': str(td)}), '60 MB free on the disk of /tmp')
    refused('a direct push to main', push('', raw=f'refs/heads/feat/x {good} refs/heads/main {ZERO}\n'), 'direct push to main is blocked')
    r = push(ZERO, shim('df', '', 'exit 1'), remote_sha=good)
    check('a branch delete needs no check and passes', r.returncode == 0 and calls() == '', (r.returncode, r.stderr))
    check('no clean copy is left behind after any of these', len(g('worktree', 'list').splitlines()) == 1, g('worktree', 'list'))

    def ci(*a):
        (td / 'calls').unlink(missing_ok=True)
        return subprocess.run(['bash', 'scripts/repo_ci.sh', *a], cwd=work, env=e, capture_output=True, text=True, timeout=60)
    r = ci(); check('repo_ci.sh with no option (what GitHub runs) passes no flag that skips tests', r.returncode == 0 and calls() == '\n' and (td / 'setup').exists(), (calls(), r.stderr))
    r = ci('--test', '--statik'); check('repo_ci.sh refuses an unknown option and runs nothing', r.returncode == 2 and calls() == '', (r.returncode, calls()))

    # the lints themselves: the list of files the secret scan reads comes from git; no list must be a failure, never an empty scan
    # both lists (the tracked files, and tracked plus new): each failing on its own stops the check where it is, by name
    for what, pattern, other in (('the tracked files', ' ls-files -z ', True), ('the tracked and new files', ' --cached ', False)):
        env_ = shim('git', pattern, 'case " $* " in *" --cached "*) ;; *) exit 128 ;; esac' if other else 'exit 128')
        r = subprocess.run([sys.executable, str(ROOT / 'tests/check_repo.py'), '--no-tests'], cwd=ROOT, env={**e, **env_}, capture_output=True, text=True, timeout=600)
        check(f'refused: check_repo cannot list {what} (git ls-files fails)', r.returncode != 0 and 'CalledProcessError' in r.stderr and 'ls-files' in r.stderr
              and ('--cached' in r.stderr) != other, r.stdout[-300:] + r.stderr[-300:])

# what left the push still stands between a change and main: the required check "test" needs every job that runs it
w = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text()); jobs = w['jobs']
runs = lambda j: '\n'.join(str(s.get('run', '')) for s in jobs[j]['steps'])
check('the required job "test" needs the hook self-tests and every test shard', {'hooks', 'shard'} <= set(jobs['test']['needs']), jobs['test'].get('needs'))
check('the job "hooks" runs tests/test_hooks.sh', 'bash tests/test_hooks.sh' in runs('hooks'), runs('hooks'))
line = [l for l in runs('shard').splitlines() if 'scripts/repo_ci.sh' in l]
check('the shards run the repo test in full (no --static, --fast or --no-tests)', len(line) == 1 and line[0].rstrip().endswith('bash scripts/repo_ci.sh'), line)
check('the workflow runs on every pull request', 'pull_request' in w[True], w[True])
print('\n'.join(fails) if fails else 'push fast ok'); sys.exit(1 if fails else 0)
