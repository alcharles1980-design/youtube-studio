"""Who signs a commit (30 Dec 2026, P124 and P127). Run: python3 tests/test_commit_for.py
scripts/commit_for.py for agents without a shell, and the helper's trailer in .githooks/commit-msg. Scratch repo, real hook."""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'AGENT_'))}
env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', PYTHONDONTWRITEBYTECODE='1')
def run(*a): return subprocess.run([str(x) for x in a], cwd=S, env=env, capture_output=True, text=True, timeout=60)
def put(p, t): (S / p).parent.mkdir(parents=True, exist_ok=True); (S / p).write_text(t)
def head(): return run('git', 'rev-parse', 'HEAD').stdout
def cf(*a): return run(sys.executable, 'scripts/commit_for.py', *a)
try:
    (S / '.githooks').mkdir(parents=True); (S / 'scripts').mkdir(); (S / '.claude/agents').mkdir(parents=True)
    shutil.copy(ROOT / '.githooks/commit-msg', S / '.githooks/commit-msg')
    if (ROOT / 'scripts/commit_for.py').is_file(): shutil.copy(ROOT / 'scripts/commit_for.py', S / 'scripts')
    for n in ('story-editor', 'scriptwriter', 'builder', 'showrunner'): shutil.copy(ROOT / f'.claude/agents/{n}.md', S / '.claude/agents')
    run('git', 'init', '-q'); run('git', 'config', 'core.hooksPath', '.githooks'); put('a.txt', 'a'); run('git', 'add', '-A'); run('git', 'commit', '-qm', 'base')
    o, c = 'content/v/outline.md', 'content/v/claims.yaml'
    put(o, 'outline\n'); put(c, 'claims\n'); put('other.txt', 'x\n'); run('git', 'add', 'other.txt')
    h = head()
    ok(cf('story-editor', c, '-m', 'claims').returncode != 0 and head() == h, 'a wrong owner must not commit claims.yaml')
    ok(cf('story-editor', o, c, '-m', 'both').returncode != 0 and head() == h, 'one file it does not own refuses the whole commit')
    ok(cf('builder', o, '-m', 'x').returncode != 0 and head() == h, 'an agent with a shell commits its own work')
    ok(cf('story-editor', o, '-m', 'x\n\nAgent: showrunner').returncode != 0 and head() == h, 'a second Agent line in the message is refused')
    ok(cf('story-editor', 'content/v/research/outline.md', '-m', 'x').returncode != 0, 'the pattern does not cross folders')
    r = cf('story-editor', o, '-m', 'Outline revision 2')
    msg = run('git', 'log', '-1', '--format=%B').stdout
    ok(r.returncode == 0 and 'Agent: story-editor\nCommitted-by: the main chat' in msg, 'commit_for commits with both trailers: ' + r.stdout + r.stderr)
    ok(run('git', 'show', '--name-only', '--format=', 'HEAD').stdout.split() == [o], 'only the named file goes in, not what else was staged')
    # the hook: the helper's own name, and what a refusal says
    h = head(); r = run('git', 'commit', '-qm', 'tool work', '-m', 'Agent: helper', '--', 'other.txt'); ok(r.returncode == 0 and head() != h, 'Agent: helper on a file no specialist owns: ' + r.stderr)
    run('git', 'add', c)
    for who in ('helper', 'claude', 'showrunner', None):
        h = head(); r = run('git', 'commit', '-qm', 'claims', *(['-m', f'Agent: {who}'] if who else []))
        ok(r.returncode != 0 and head() == h, f'claims.yaml must be refused for {who}')
        ok('Agent: source-researcher' in r.stderr and 'Agent: helper' in r.stderr, f'the refusal ({who}) says which trailer to use: {r.stderr[-300:]}')
    put('.claude/agents/helper.md', 'x'); r = run('git', 'commit', '-qm', 'claims', '-m', 'Agent: helper'); ok(r.returncode != 0, 'a helper card would still not own claims.yaml')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('commit_for test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('commit_for test: all good')
