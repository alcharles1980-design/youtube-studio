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
    for n in ('story-editor', 'scriptwriter', 'builder', 'showrunner', 'cold-reviewer', 'planner', 'router', 'compliance-officer', 'art-director'): shutil.copy(ROOT / f'.claude/agents/{n}.md', S / '.claude/agents')
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__'), dirs_exist_ok=True)
    (S / 'ops').mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'pipeline/qa', S / 'pipeline/qa', ignore=shutil.ignore_patterns('__pycache__'))
    if (ROOT / 'ops/file_owners.tsv').is_file(): shutil.copy(ROOT / 'ops/file_owners.tsv', S / 'ops')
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
    # each agent without a shell: its own files go in, another's do not (review 1, finding-5)
    def can(who, p, text='x\n'):
        put(p, text); h = head(); r = cf(who, p, '-m', 'w'); done = r.returncode == 0 and head() != h
        if not done: run('git', 'reset', '-q', '--', p); (S / p).unlink()
        return done
    a = 'content/v/audits/2026-12-30_'
    for kind in ('scorecard', 'value_review', 'pictures_review', 'opening_review'): ok(can('cold-reviewer', f'{a}{kind}_draft1.md'), f'cold-reviewer commits its {kind}')
    for name in ('compliance_review_draft1', 'fact_review_draft1', 'compliance_review', 'qa_report', 'scorecard_notes_compliance'):
        ok(not can('cold-reviewer', f'{a}{name}.md'), f'cold-reviewer must not sign {name}')
    ok(not can('cold-reviewer', 'content/v/outline.md', 'other\n' * 2), 'cold-reviewer owns no outline')
    put(f'{a}scorecard_draft1.md', 'changed\n'); ok(cf('cold-reviewer', f'{a}scorecard_draft1.md', '-m', 'w').returncode != 0, 'an old report is not written over'); run('git', 'checkout', '-q', '--', f'{a}scorecard_draft1.md')
    branch = run('git', 'branch', '--show-current').stdout.strip()
    ok(not can('planner', 'sessions/active/another-branch.md'), "planner must not write another branch's plan")
    ok(can('planner', f'sessions/active/{branch}.md'), "planner commits this branch's plan")
    ok(not can('router', 'sessions/active/x.md') and not can('router', 'content/v/brief.md'), 'router owns nothing')
    ok(can('story-editor', 'content/v/handoff/01-story-editor-to-scriptwriter.md'), 'story-editor commits its note')
    ok(not can('story-editor', 'content/v/handoff/02-packager-to-compliance-officer.md'), "not another's note")
    put('content/v/metadata.json', '{"title": "t", "structure": {}}'); run('git', 'add', 'content/v/metadata.json'); run('git', 'commit', '-qm', 'meta', '--', 'content/v/metadata.json')
    put('content/v/metadata.json', '{"title": "mine", "structure": {"a": 1}}'); ok(cf('story-editor', 'content/v/metadata.json', '-m', 'w').returncode != 0, 'story-editor changes structure only')
    put('content/v/metadata.json', '{"title": "t", "structure": {"a": 1}}'); r = cf('story-editor', 'content/v/metadata.json', '-m', 'w'); ok(r.returncode == 0, 'structure alone goes in: ' + r.stderr)
    ok(cf('story-editor', o, '-m', 'w', '--by', 'showrunner').returncode != 0, 'who commits is not an argument')
    run('git', 'checkout', '-q', '--', o); h = head(); (S / o).unlink(); ok(cf('story-editor', o, '-m', 'w').returncode != 0 and head() == h, 'a deletion is not committed for an agent with no shell'); run('git', 'checkout', '-q', '--', o)
    # the hook: the helper's own name, and what a refusal says
    h = head(); r = run('git', 'commit', '-qm', 'tool work', '-m', 'Agent: helper', '--', 'other.txt'); ok(r.returncode == 0 and head() != h, 'Agent: helper on a file no specialist owns: ' + r.stderr)
    run('git', 'add', c)
    for who in ('helper', 'claude', 'showrunner', None):
        h = head(); r = run('git', 'commit', '-qm', 'claims', *(['-m', f'Agent: {who}'] if who else []))
        ok(r.returncode != 0 and head() == h, f'claims.yaml must be refused for {who}')
        ok('Agent: source-researcher (or Agent: fact-checker)' in r.stderr and 'Agent: helper' in r.stderr, f'the refusal ({who}) says which trailer to use: {r.stderr[-300:]}')
    put('.claude/agents/helper.md', 'x'); r = run('git', 'commit', '-qm', 'claims', '-m', 'Agent: helper'); ok(r.returncode != 0, 'a helper card would still not own claims.yaml')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('commit_for test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('commit_for test: all good')
