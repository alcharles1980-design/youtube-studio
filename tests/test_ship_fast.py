"""The fast steps of scripts/ship.sh (20 Dec 2026). Run: python3 tests/test_ship_fast.py
# Holds PILOT_LESSONS 171 (a ship stops AT ONCE under 6 GB free, naming the dry run and the biggest folders; render_fg.sh checks disk too)
# Holds PILOT_LESSONS 172 (the quick steps run FIRST, every failure is listed together, and the long repo check never starts if any fail)
Cases: low disk -> exit 1 at once, nothing else run; --preflight-fast lists ALL failing quick steps and never runs SHIP_TEST_CMD;
a real ship with a failing quick step never starts the repo check; all quick steps green -> --preflight-fast OK.
(22 Dec 2026) A ship runs no local test suite; its push runs neither the repo test nor the hook self-tests again, and any other push runs both."""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

def setup(td):
    work, bare = td / 'work', td / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    (work / 'scripts').mkdir(parents=True)
    shutil.copy(ROOT / 'scripts/ship.sh', work / 'scripts/ship.sh'); shutil.copy(ROOT / 'scripts/ship_state.jq', work / 'scripts/ship_state.jq')
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); g('config', 'core.hooksPath', '/dev/null')
    (work / 'a.txt').write_text('1'); (work / 'learning/retros').mkdir(parents=True); (work / 'learning/retros/.gitkeep').write_text('')
    g('add', '-A'); g('commit', '-qm', 'base'); g('remote', 'add', 'origin', str(bare)); g('push', '-q', 'origin', 'main')
    g('switch', '-q', '-c', 'feat/x'); (work / 'a.txt').write_text('2'); g('add', '-A'); g('commit', '-qm', 'change')   # no retro on purpose
    return work, g

def ship(work, marker, env=None, args=('--preflight-fast',)):
    e = {**os.environ, 'SHIP_TEST_CMD': f'echo ran >> {marker}', 'SHIP_MIN_FREE_GB': '6', 'GIT_CONFIG_GLOBAL': '/dev/null', 'GH': 'false', 'SHIP_REPO': 'o/r'}
    e.update(env or {})
    return subprocess.run(['bash', 'scripts/ship.sh', *args], cwd=work, env=e, capture_output=True, text=True, timeout=120)

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td); marker = td / 'marker'
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '2.0'})
    check('under 6 GB: stops at once, names the dry run and the biggest folders', r.returncode == 1 and 'STOPPED AT ONCE' in r.stderr
          and 'media_prune.py clean' in r.stderr and 'biggest folders' in r.stderr and 'FAST CHECKS FAILED' not in r.stderr, r.stderr[-600:])
    check('under 6 GB: no repo check ran', not marker.exists())
    # two quick steps fail together: no retro on the branch, and a stub evals.py that says the cards are stale
    (work / 'scripts/evals.py').write_text('import sys; sys.exit(1)\n'); g('add', '-A'); g('commit', '-qm', 'evals stub')
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'})
    check('--preflight-fast lists every failing quick step in one run', r.returncode == 1 and 'FAST CHECKS FAILED: 3 failure' in r.stderr
          and 'no retro on this branch' in r.stderr and 'lessons index' in r.stderr and 'lesson cards' in r.stderr, r.stderr[-900:])
    check('--preflight-fast never starts the repo check', not marker.exists())
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'}, args=('title',))
    check('a real ship stops before the repo check when a quick step fails', r.returncode == 1 and 'FAST CHECKS FAILED' in r.stderr and not marker.exists(), r.stderr[-600:])
    # all green: a retro line on the branch and a passing evals stub
    (work / 'scripts/evals.py').write_text('import sys; sys.exit(0)\n'); (work / 'learning/retros/t.jsonl').write_text('{"task": "x", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'retro')
    r = ship(work, marker, {'SHIP_FAKE_FREE_GB': '50'})
    check('all quick steps green -> FAST PREFLIGHT OK, repo check not run', r.returncode == 0 and 'FAST PREFLIGHT OK' in r.stdout and not marker.exists(), r.stderr[-600:])

# no local suite: a preflight with no SHIP_TEST_CMD must not run scripts/repo_ci.sh
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td); ran = td / 'suite_ran'
    (work / 'scripts/repo_ci.sh').write_text(f'echo x >> {ran}\n'); (work / 'learning/retros/t.jsonl').write_text('{"task": "x", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'stub suite and retro')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'SHIP_', 'AGENT_'))}
    e.update(GIT_CONFIG_GLOBAL='/dev/null', GH='false', SHIP_REPO='o/r', SHIP_FAKE_FREE_GB='50')
    r = subprocess.run(['bash', 'scripts/ship.sh', '--preflight', '--checks-changed', 'TEST stub suite'], cwd=work, env=e, capture_output=True, text=True, timeout=120)
    check('a full preflight runs no local test suite and says GitHub runs it', r.returncode == 0 and not ran.exists() and 'no local test suite' in r.stdout, r.stdout + r.stderr)

# pre-push: the ship's own push runs nothing again; anyone else's push runs the static checks; no push runs the hook self-tests (GitHub does)
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work = td / 'w'; (work / 'scripts').mkdir(parents=True); (work / '.githooks').mkdir(); (work / 'tests').mkdir()
    for n in ('pre-push', 'scan_push.py', 'secret_patterns.py', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / n, work / '.githooks' / n)   # the hook scans the commits it sends (P45)
    (work / 'scripts/repo_ci.sh').write_text(f'echo "$@" >> {td}/suite\n'); (work / 'tests/test_hooks.sh').write_text(f'echo x >> {td}/selftests\n')
    (work / '.agent-team.yaml').write_text('test: true\n')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_TEAM_'))}; e['GIT_CONFIG_GLOBAL'] = '/dev/null'
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True, env=e).stdout.strip()
    g('init', '-q', '-b', 'feat/x'); g('config', 'core.hooksPath', '/dev/null'); g('add', '-A'); g('commit', '-qm', 'c')
    sha = g('rev-parse', 'HEAD')
    def push(switch):
        for f in ('suite', 'selftests'): (td / f).unlink(missing_ok=True)
        return subprocess.run(['bash', '.githooks/pre-push'], cwd=work, env={**e, **({'AGENT_TEAM_PREPUSH_TESTED': switch} if switch else {})},
                              input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True, timeout=60)
    r = push(sha)
    check("the ship's push: no repo test and no hook self-tests again", r.returncode == 0 and not (td / 'suite').exists() and not (td / 'selftests').exists() and 'SKIPPED' in r.stderr, r.stderr)
    r = push('')
    check('any other push: the static checks run, no test suite and no hook self-tests', r.returncode == 0 and (td / 'suite').read_text() == '--test --static\n' and not (td / 'selftests').exists(), r.stderr)
    r = push('0' * 39 + '1')
    check('a switch naming another commit skips nothing', r.returncode == 0 and (td / 'suite').read_text() == '--test --static\n', r.stderr)

# INBOX i277: the quick steps run the repo's lints (check_repo.py --no-tests), so a dead doc path is found in a minute and not at the end of the long run
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); work, g = setup(td); (work / 'tests').mkdir(); (work / 'tests/check_repo.py').write_text("import sys; print('dead doc path docs/none.md'); sys.exit('--no-tests' in sys.argv)\n")
    r = ship(work, td / 'ran'); check('the quick steps run the repo lints', r.returncode != 0 and 'the repo lints failed' in r.stdout + r.stderr and 'docs/none.md' in r.stdout + r.stderr, (r.stdout + r.stderr)[-400:])

# P107: a change under channel/ or evals/ runs the fast page tests in the quick steps; any other change does not
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); work, g = setup(td); (work / 'tests').mkdir(); (work / 'channel').mkdir()
    (work / 'tests/test_lessons_inbox.py').write_text("import sys; print('lesson 999 has no inbox row'); sys.exit(1)\n"); (work / 'learning/retros/t.jsonl').write_text('{"task": "x", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'stub page test'); r = ship(work, td / 'ran')
    check('no channel/ or evals/ change: the page tests are not run', r.returncode == 0, r.stderr[-400:])
    for d in ('channel', 'evals'):
        (work / d).mkdir(exist_ok=True); (work / d / 'p.md').write_text('x'); g('add', '-A'); g('commit', '-qm', d); r = ship(work, td / 'ran')
        check(f'a {d}/ change runs the page tests and reports the failure', r.returncode == 1 and 'tests/test_lessons_inbox.py' in r.stderr and 'lesson 999' in r.stderr, r.stdout[-300:] + r.stderr[-400:])
        g('rm', '-q', f'{d}/p.md'); g('commit', '-qm', 'back')

# skip_review1: a change to learning/PROBLEMS.md alone runs the test that reads it
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); work, g = setup(td); (work / 'tests').mkdir()
    (work / 'tests/test_problem_register.py').write_text("import sys; print('row P999 is broken'); sys.exit(1)\n"); (work / 'learning/retros/t.jsonl').write_text('{"task": "x", "outcome": "success"}\n')
    (work / 'learning/PROBLEMS.md').write_text('| P999 |\n'); g('add', '-A'); g('commit', '-qm', 'register row'); r = ship(work, td / 'ran')
    check('a change of learning/PROBLEMS.md alone runs its test', r.returncode == 1 and 'row P999 is broken' in r.stderr, r.stdout[-300:] + r.stderr[-400:])

# INBOX i442: --help prints the help and ships nothing (the script stops there, before any step runs)
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); work, g = setup(td); marker = td / 'ran'; before = g('ls-remote', 'origin').stdout
    r = ship(work, marker, args=('--help',))
    check('--help prints the help, runs nothing and pushes nothing', r.returncode == 0 and '--preflight-fast' in r.stdout and 'preflight' not in r.stderr.lower() and not marker.exists() and g('ls-remote', 'origin').stdout == before, r.stdout[-200:] + r.stderr[-200:])

# render_fg.sh checks disk before it starts a render
src = (ROOT / 'scripts/render_fg.sh').read_text()
check('render_fg.sh runs the disk preflight before starting a render', 'diskcheck.py' in src and src.index('diskcheck.py') < src.index('python3 pipeline/render/engine/render_video.py'))
print('\n'.join(fails) if fails else 'ship fast steps ok'); sys.exit(1 if fails else 0)
