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

# pre-push: no test suite (GitHub runs it); AGENT_TEAM_PREPUSH_FULL=1 runs the old full run; the ship's own push runs nothing again
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work = td / 'w'; (work / 'scripts').mkdir(parents=True); (work / '.githooks').mkdir(); (work / 'tests').mkdir()
    for n in ('pre-push', 'verify_merges.sh', 'secret_patterns.sh', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / n, work / '.githooks' / n)      # the hook refuses without its scanner
    (work / 'scripts/repo_ci.sh').write_text(f'echo x >> {td}/suite\n'); (work / 'tests/test_hooks.sh').write_text(f'echo x >> {td}/selftests\n')
    (work / '.agent-team.yaml').write_text('test: true\n')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_TEAM_'))}; e['GIT_CONFIG_GLOBAL'] = '/dev/null'
    g = lambda *a: subprocess.run(['git', '-C', str(work), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True, env=e).stdout.strip()
    g('init', '-q', '-b', 'feat/x'); g('config', 'core.hooksPath', '/dev/null'); g('add', '-A'); g('commit', '-qm', 'c')
    sha = g('rev-parse', 'HEAD')
    def push(switch, full='1'):
        for f in ('suite', 'selftests'): (td / f).unlink(missing_ok=True)
        return subprocess.run(['bash', '.githooks/pre-push'], cwd=work, env={**e, 'AGENT_TEAM_PREPUSH_FULL': full, **({'AGENT_TEAM_PREPUSH_TESTED': switch} if switch else {})},
                              input=f'refs/heads/feat/x {sha} refs/heads/feat/x {"0" * 40}\n', capture_output=True, text=True, timeout=60)
    r = push('', full='0')
    check('a plain push runs no test suite and no hook self-tests (GitHub runs them)', r.returncode == 0 and not (td / 'suite').exists() and not (td / 'selftests').exists() and 'pre-push: ok' in r.stderr, r.stderr)
    r = push(sha)
    check("the ship's push: no repo test and no hook self-tests again", r.returncode == 0 and not (td / 'suite').exists() and not (td / 'selftests').exists() and 'SKIPPED' in r.stderr, r.stderr)
    r = push('')
    check('AGENT_TEAM_PREPUSH_FULL=1: repo test and hook self-tests both run', r.returncode == 0 and (td / 'suite').exists() and (td / 'selftests').exists(), r.stderr)
    r = push('0' * 39 + '1')
    check('a switch naming another commit skips nothing', r.returncode == 0 and (td / 'suite').exists() and (td / 'selftests').exists(), r.stderr)

# render_fg.sh checks disk before it starts a render
src = (ROOT / 'scripts/render_fg.sh').read_text()
check('render_fg.sh runs the disk preflight before starting a render', 'diskcheck.py' in src and src.index('diskcheck.py') < src.index('python3 pipeline/render/engine/render_video.py'))
# --- round 4 (24 Dec 2026): the ship's merge check, and a command that fails is never a clean answer
GREEN = {'SHIP_FAKE_FREE_GB': '50'}
def git_that_fails(td, when, after=None):
    d = td / 'bin'; d.mkdir(exist_ok=True); cond = f'[ -e {after} ]' if after else 'true'
    (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in {when}) {cond} && exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
    return dict(GREEN, PATH=f'{d}:' + os.environ['PATH'])
def put(work, p, t): (work / p).parent.mkdir(parents=True, exist_ok=True); (work / p).write_text(t)
def merged_by_hand(td, keep):
    work, g = setup(td); g('switch', '-q', 'main')
    for f in ('.githooks/verify_merges.sh', 'scripts/merge_main.py', 'scripts/agents.py', '.gitattributes'): put(work, f, (ROOT / f).read_text())
    put(work, 'sessions/costs.csv', 'h\n'); g('add', '-A'); g('commit', '-qm', 'tool'); g('push', '-q', 'origin', 'main')
    g('switch', '-q', 'feat/x'); g('merge', '-q', '--no-edit', 'main'); put(work, 'sessions/costs.csv', 'h\nmine-cost\n'); g('add', '-A'); g('commit', '-qm', 'mine')
    g('switch', '-q', 'main'); put(work, 'sessions/costs.csv', 'h\nmain-cost\n'); g('add', '-A'); g('commit', '-qm', 'main'); g('push', '-q', 'origin', 'main'); g('switch', '-q', 'feat/x')
    g('merge', '-q', '--no-ff', '--no-edit', 'main'); put(work, 'sessions/costs.csv', keep); g('add', '-A'); g('commit', '-qm', 'hand', '--amend')
    return work, g
for what, keep, bad, gone in (('a hand merge that dropped a row', 'h\nmine-cost\n', True, False), ('a good hand merge', 'h\nmain-cost\nmine-cost\n', False, False),
                              ('the script deleted from the folder while main has it', 'h\nmain-cost\nmine-cost\n', True, True)):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, g = merged_by_hand(td, keep)
        if gone: (work / '.githooks/verify_merges.sh').unlink()
        r = ship(work, td / 'marker', GREEN, args=('--preflight-fast',))
        check(f'ship preflight, {what}: the merge check {"stops it" if bad else "lets it through"}', ('PREFLIGHT FAIL: the merge check' in r.stderr) == bad and (gone or not bad or 'main-cost' in r.stderr), r.stdout + r.stderr[-900:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td)
    r = ship(work, td / 'marker', git_that_fails(td, '*" status --porcelain "*'), args=('--preflight-fast',))
    check('ship: a git status that fails is not a clean tree', 'uncommitted changes to tracked files' in r.stderr, r.stderr[-900:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td); put(work, 'learning/retros/t.jsonl', '{"task": "x", "outcome": "success"}\n'); g('add', '-A'); g('commit', '-qm', 'r')
    mark = td / 'session-ran'
    r = ship(work, td / 'marker', dict(git_that_fails(td, '*" status --porcelain "*', after=mark), SHIP_SESSION_CMD=f'touch {mark}'), args=('--preflight',))
    check('ship: a step whose writes cannot be seen is a failure', mark.exists() and 'git status failed, so it cannot be told' in r.stderr, r.stdout + r.stderr[-900:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td)
    put(work, 'scripts/fingerprint.sh', 'exit 1\n'); put(work, '.claude/hooks/lib.sh', (ROOT / '.claude/hooks/lib.sh').read_text())
    put(work, 'learning/retros/feat-x.jsonl', '{"task": "x", "outcome": "success"}\n'); g('add', '-A'); g('commit', '-qm', 'r')
    r = ship(work, td / 'marker', GREEN, args=('--preflight-fast',))
    check('ship: a fingerprint that cannot be taken never matches a retro', 'written for different work' in r.stderr, r.stderr[-900:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td); put(work, '.github/workflows/x.yml', 'a: 1\n'); put(work, '.gitleaksignore', 'fp\n'); put(work, 'scripts/pm.py', 'x = 1\n'); put(work, 'tests/test_append_only.py', 'x = 1\n'); g('add', '-A'); g('commit', '-qm', 'w')
    r = ship(work, td / 'marker', GREEN, args=('--preflight-fast',))
    check('ship: .gitleaksignore is on the list of checks that judge the branch', 'CHANGES THE CHECKS' in r.stderr and 'ship:     .gitleaksignore' in r.stderr, r.stderr[-900:])
    for f in ('scripts/pm.py', 'tests/test_append_only.py'):
        check(f'ship: the loud line names {f}', f'ship:     {f}' in r.stderr, r.stderr[-900:])
    r = ship(work, td / 'marker', git_that_fails(td, '*" diff --name-only "*" -- .github/workflows/ "*'), args=('--preflight-fast',))
    check('ship: workflows that cannot be compared count as changed', 'could-not-be-read' in r.stderr, r.stderr[-900:])
# every program and list that judges a branch is named when the branch changes it (written out on purpose)
JUDGES = ('.githooks/secret-patterns.txt', '.githooks/secret_patterns.sh', '.githooks/secret_patterns.py', '.githooks/gen_gitleaks.py', '.gitleaks.toml', 'scripts/scan_merges.sh',
          '.githooks/verify_merges.sh', 'scripts/merge_main.py', 'scripts/merge_main.sh', 'scripts/ship_train.sh', 'scripts/review_after.py', 'scripts/adapter.py', 'ops/review_after_allow.yaml')
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td)
    for f in JUDGES: put(work, f, '# x\n')
    g('add', '-A'); g('commit', '-qm', 'judges')
    r = ship(work, td / 'marker', GREEN, args=('--preflight-fast',))
    for f in JUDGES: check(f'ship: the loud line names {f}', f'ship:     {f}\n' in r.stderr, r.stderr[-1500:])
# the generators: a real ship and --prepare never start on a tree git cannot judge, and never accept a write outside their pages
def with_state(td, body):
    work, g = setup(td); put(work, 'scripts/state.py', body); put(work, 'sessions/active/old.md', 'Status: done\n'); g('switch', '-q', 'main')
    put(work, 'sessions/active/old.md', 'Status: done\n'); g('add', 'sessions/active/old.md'); g('commit', '-qm', 'old'); g('push', '-q', 'origin', 'main'); g('switch', '-q', 'feat/x'); g('add', '-A'); g('commit', '-qm', 's'); g('merge', '-q', '--no-edit', 'main')
    return work, g
for what, fail, args in (('--prepare on a changed tree', False, ('--prepare',)), ('--prepare when git status fails', True, ('--prepare',))):
    with tempfile.TemporaryDirectory() as t:
        td = pathlib.Path(t); work, g = with_state(td, f'open({str(td / "gen")!r}, "w").write("ran")\n')
        if not fail: (work / 'a.txt').write_text('edited')
        r = ship(work, td / 'marker', git_that_fails(td, '*" status --porcelain --untracked-files=no "*') if fail else GREEN, args=args)
        check(f'ship {what}: refused, no generator ran', r.returncode == 1 and 'uncommitted changes' in r.stderr and not (td / 'gen').exists(), r.stdout + r.stderr[-600:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = with_state(td, 'open("a.txt", "w").write("stray")\n')
    r = ship(work, td / 'marker', GREEN, args=('--prepare',))
    check('ship --prepare: a generator that writes another tracked file is stopped', r.returncode == 1 and 'not generated pages' in r.stderr, r.stdout + r.stderr[-600:])
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = with_state(td, f'open({str(td / "gen")!r}, "w").write("ran")\n')
    r = ship(work, td / 'marker', git_that_fails(td, '*" status --porcelain --untracked-files=no "*'), args=('title',))
    check('a real ship on a tree git cannot judge archives nothing and runs no generator', r.returncode == 1 and (work / 'sessions/active/old.md').exists() and not (td / 'gen').exists(), r.stdout + r.stderr[-600:])
# session.sh end: the same two rules
with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); work, g = setup(td)
    for f in ('scripts/session.sh', '.claude/hooks/lib.sh'): put(work, f, (ROOT / f).read_text())
    put(work, 'scripts/fingerprint.sh', 'exit 1\n'); put(work, 'learning/retros/feat-x.jsonl', '{"task": "x"}\n'); g('add', '-A'); g('commit', '-qm', 's')
    e = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'CLAUDE_', 'AGENT_'))}; e.update(git_that_fails(td, '*" status --porcelain "*'))
    r = subprocess.run(['bash', 'scripts/session.sh', 'end'], cwd=work, env=e, capture_output=True, text=True, timeout=120)
    check('session end: a git status that fails is not "nothing uncommitted"', '✗ nothing uncommitted' in r.stdout, r.stdout + r.stderr)
    check('session end: a fingerprint that cannot be taken never matches a retro', '✗ retro written' in r.stdout, r.stdout + r.stderr)
    put(work, 'scripts/adapter.py', 'raise SystemExit(1)\n'); r = subprocess.run(['bash', 'scripts/session.sh', 'end'], cwd=work, env=e, capture_output=True, text=True, timeout=120)
    check('session end: an adapter that cannot be read fails the check, never skips the hand-off command', '✗ the adapter can be read' in r.stdout, r.stdout + r.stderr)

print('\n'.join(fails) if fails else 'ship fast steps ok'); sys.exit(1 if fails else 0)
