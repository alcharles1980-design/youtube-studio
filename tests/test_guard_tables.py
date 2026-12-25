"""One case for every entry of the lists that decide what may ship unread. Run: python3 tests/test_guard_tables.py
A list entry is a guard: taken out, a file passes that must not. The entries are written out here on purpose (a test that read the list would pass with it empty)."""
import os, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import agents, review_after

fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

# never free of review, although the folder or ending is a record's
for f in ('memory/APPROVALS.md', 'memory/CORRECTIONS.md', 'learning/LOOP.md', 'evals/README.md', 'evals/golden/a.md', 'sessions/a.schema.json',
          'sessions/CLAUDE.md', 'sessions/CLAUDE.local.md', 'sessions/AGENTS.md', 'sessions/GEMINI.md', 'sessions/.claude/a.md'):
    check(f'needs a review: {f}', not agents.review_free(f, 'HEAD', 'HEAD'))
for f in ('sessions/a.md', 'memory/MEMORY.md', 'learning/a.md', 'evals/a.md'):
    check(f'control, free of review: {f}', agents.review_free(f, 'HEAD', 'HEAD'))
# never a record that may change after a PASS
for f in ('memory/DECISIONS.md', 'memory/APPROVALS.md', 'memory/CORRECTIONS.md', 'sessions/a.schema.json', 'content/a/audits/status.md', 'learning/LOOP.md',
          'evals/README.md', 'evals/golden/a.md', 'projects/p/PROJECT.md', 'projects/p/RUNBOOK.md', 'sessions/CLAUDE.md', 'ops/asks.yaml'):
    check(f'a change after a PASS needs a new one: {f}', not agents.is_record(f))
for f in ('sessions/a.md', 'memory/MEMORY.md', 'content/a/audits/b.md'):
    check(f'control, a record: {f}', agents.is_record(f))
# line files a merge may rewrite without a new review; a line of .gitleaksignore switches a finding off
check('.gitleaksignore is not a line file of the review check', '.gitleaksignore' not in agents.MERGE_LINES)

# a plain doc: not an instruction page, and named by no page or program that loads instructions
with tempfile.TemporaryDirectory() as t:
    w = pathlib.Path(t)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; env['GIT_CONFIG_GLOBAL'] = '/dev/null'
    os.environ.clear(); os.environ.update(env)
    g = lambda *a: subprocess.run(['git', '-C', t, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, env=env)
    loaders = ('AGENTS.md', '.claude', 'channel', 'continuity', '.agent-team.yaml', 'pipeline', 'scripts', '.github', '.githooks')
    for i, l in enumerate(loaders):
        p = w / l if l.endswith(('.md', '.yaml')) else w / l / 'a.txt'
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(f'read docs/named{i}.md\n')
    g('init', '-q', '-b', 'main'); g('add', '-A'); g('commit', '-qm', 'c'); os.chdir(t)
    check('control: a doc nothing names is plain', agents.plain_doc('docs/nobody.md', ('HEAD', 'HEAD')))
    for i, l in enumerate(loaders):
        check(f'a doc named in {l} is not plain', not agents.plain_doc(f'docs/named{i}.md', ('HEAD', 'HEAD')))
    for f in ('docs/SHIPPING.md', 'docs/CLOUD_CHECKS.md', 'docs/AGENTS_PARALLEL.md', 'docs/redesign/a.md'):
        check(f'instruction page, never plain: {f}', not agents.plain_doc(f, ('HEAD', 'HEAD')))
    os.chdir(ROOT)

# a record whose old lines the branch rewrote has no expected text: not covered, and no traceback
saved = agents.union_lines, agents.file_lines
agents.union_lines, agents.file_lines = lambda *a: None, lambda *a: []
try: got = agents.merged_lines_ok('o', 'b', 'm', 'ops/fix_rounds.csv')
except Exception as e: got = repr(e)
agents.union_lines, agents.file_lines = saved
check('a rewritten line file is not covered by the old review', got is False, str(got))

# code that can spend or send is never "review after"
for s in ('upload_file(', 'upload_folder(', 'upload_large_folder(', 'HfApi()', 'run_job(', 'run_uv_job(', 'create_commit(', 'paidjob', 'videos()', 'thumbnails()',
          'requests.post(', 'requests.put(', 'requests.patch(', 'requests.delete(', 'urlopen(', 'netlify', 'kie.ai', 'curl -X POST', 'curl --data x', 'curl -d x', 'curl -F x',
          'git push', 'hf jobs', 'hf upload', 'gh pr', 'gh api', 'gh run', 'gh workflow', 'gpu_launch', 'launch_job', 'cloud_render', 'render_video', 'render_fg'):
    check(f'spends or sends: {s}', bool(review_after.SENDS.search(s)))
check('control: plain code does not', not review_after.SENDS.search('x = 1\nprint(x)\n'))

print(f'\n{len(fails)} failed' if fails else '\nall good')
sys.exit(1 if fails else 0)
