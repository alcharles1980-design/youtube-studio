"""Workflow rules (setup review, 14-15 Dec 2026). Run: python3 tests/test_machinery_workflows.py
1 every workflow parses;  2 no `run:` script has text a person controls written into it with ${{ }}: github.ref_name, github.head_ref, any
github.event.* (titles, bodies, branch names, commit messages), github.actor, inputs.* (archive-session did: a branch name with a quote or $( ) ran as
shell with a write token); pass such text through env: and read it as "$VAR";  3 no workflow uses pull_request_target;  4 validate has a concurrency
group that gives every push to main its OWN group (so GitHub never cancels or replaces a queued run on main) and cancels only older runs of the
same branch;  5 the pre-push hook runs the repo test;  6 learn.yml can push only HEAD:refs/heads/learning/<name> with the name built in the
workflow from a fixed prefix and the run number, and the AI step is given no `git push`;  7 validate keeps fetch-depth: 0 (the append-only check
needs origin/main);  8 third-party actions are listed in the output (pinning to a commit id needs the network and Albert's say)."""
import pathlib, re, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
UNTRUSTED = re.compile(r'\$\{\{\s*(github\.(ref_name|head_ref|actor|event\.)|inputs\.)', re.I)
fails = []

def runs(doc):
    for job in (doc.get('jobs') or {}).values():
        for st in job.get('steps') or []:
            if 'run' in st: yield st['run']

def on_keys(doc):
    o = doc.get('on', doc.get(True))                      # YAML reads a bare `on:` as the boolean True
    return set(o) if isinstance(o, (dict, list)) else {o}

def judge(name, doc):
    """-> fault lines for one parsed workflow."""
    out = []
    if 'pull_request_target' in on_keys(doc): out.append(f'{name}: pull_request_target runs a pull request\'s code with write power; do not use it')
    for script in runs(doc):
        m = UNTRUSTED.search(script)
        if m: out.append(f'{name}: untrusted text {m.group(0)} is written into a run script; pass it with env: and read it as "$VAR"')
    return out

workflows = {f.name: f for f in sorted((ROOT / '.github/workflows').glob('*.yml'))}
docs = {}
for n, f in workflows.items():
    try: docs[n] = yaml.safe_load(f.read_text())
    except yaml.YAMLError as e: fails.append(f'{n} does not parse: {str(e)[:100]}'); continue
    fails += judge(n, docs[n])

# the rules' own checks: each bad form must be caught
for label, bad in (('github.ref_name', {'on': ['push'], 'jobs': {'j': {'steps': [{'run': 'echo ${{ github.ref_name }}'}]}}}),
                   ('github.head_ref', {'on': ['push'], 'jobs': {'j': {'steps': [{'run': 'echo "${{ github.head_ref }}"'}]}}}),
                   ('github.event.pull_request.title', {'on': ['push'], 'jobs': {'j': {'steps': [{'run': 'echo ${{ github.event.pull_request.title }}'}]}}}),
                   ('github.event.issue.number', {'on': ['push'], 'jobs': {'j': {'steps': [{'run': 'gh issue view ${{ github.event.issue.number }}'}]}}}),
                   ('pull_request_target', {'on': {'pull_request_target': {}}, 'jobs': {'j': {'steps': [{'run': 'true'}]}}})):
    if not judge('selftest', bad): fails.append(f'selftest: {label} in a workflow is not caught')
if judge('selftest', {'on': ['push'], 'jobs': {'j': {'steps': [{'run': 'echo "$B" ${{ matrix.repo }} ${{ secrets.X }} ${{ env.Y }}'}]}}}): fails.append('selftest: matrix / secrets / env text must not be flagged')

v = docs['validate.yml']
c = v.get('concurrency') or {}
g = str(c.get('group'))
if 'github.sha' not in g or "refs/heads/main" not in g or 'github.ref' not in g: fails.append("validate.yml's concurrency group must hold the commit id for main (one group per commit: a push to main is never cancelled or replaced) and the ref for other branches")
if 'refs/heads/main' not in str(c.get('cancel-in-progress')): fails.append('validate.yml must set cancel-in-progress false on main')
steps = [st for job in v['jobs'].values() for st in job['steps']]
if not any(st.get('uses', '').startswith('actions/checkout') and (st.get('with') or {}).get('fetch-depth') == 0 for st in steps): fails.append('validate.yml must keep fetch-depth: 0 on checkout (tests/test_append_only.py reads origin/main)')

# learn.yml: the only push is HEAD:refs/heads/learning/..., the name comes from a fixed prefix and the run number, and the AI is given no push
lt = workflows['learn.yml'].read_text(); ld = docs['learn.yml']
# (17 Dec 2026 review) learn.yml no longer pushes or opens pull requests (GitHub refuses PRs from Actions on this repo): it may only read the repo and
# open or update the 'learning' issue. Any push or `gh pr` comes back as a failure; contents must be read-only.
allrun = '\n'.join(runs(ld))
if re.search(r'\bgit +(push|commit)\b|\bgh +pr\b', allrun): fails.append('learn.yml: must not commit, push or open a pull request (it reports to the learning issue only)')
perms = ld.get('permissions') or {}
for job in ld['jobs'].values(): perms = {**perms, **(job.get('permissions') or {})}
if perms.get('contents') != 'read': fails.append(f"learn.yml: permissions contents must be read (found {perms.get('contents')!r})")
for st in [st for job in ld['jobs'].values() for st in job['steps']]:
    if 'claude-code-action' in st.get('uses', '') and re.search(r'git push|gh pr', str((st.get('with') or {}).get('claude_args', ''))): fails.append('learn.yml: the AI step must not be allowed git push or gh pr')

old = 'SLUG=$(echo "${{ github.event.pull_request.head.ref }}" | tr \'/ \' \'--\')'
if not UNTRUSTED.search(old): fails.append('selftest: the old archive-session line is not caught by the untrusted-text rule')

pp = (ROOT / '.githooks/pre-push').read_text()
if 'repo_ci.sh --test --fast' not in pp or 'AGENT_TEAM_PREPUSH_FULL' not in pp: fails.append('.githooks/pre-push must keep the full local run (scripts/repo_ci.sh --test --fast) behind AGENT_TEAM_PREPUSH_FULL=1')
if 'secrets_in "$local_sha"' not in pp: fails.append('.githooks/pre-push must scan everything it pushes for secrets')
if 'trap' not in pp or 'git worktree prune' not in pp: fails.append('.githooks/pre-push must remove its temporary work copy on every exit path (a trap) and prune stale ones')

# The one required check is the job "test" (docs/SHIPPING.md). GitHub takes ANY Actions job of that name, in any workflow, as that check.
def named_test(all_docs):
    return sorted(f'{n}:{j}' for n, d in all_docs.items() for j, job in (d.get('jobs') or {}).items() if 'test' in (j, str((job or {}).get('name'))))
if named_test(docs) != ['validate.yml:test']: fails.append(f'only validate.yml may define a job with the id or name `test` (found {named_test(docs)})')
for bad in ({'jobs': {'test': {}}}, {'jobs': {'j': {'name': 'test'}}}):
    if named_test({'x.yml': bad}) != ['x.yml:' + next(iter(bad['jobs']))]: fails.append('selftest: a second job called test is not caught')
# `always()` is load-bearing: with `!cancelled()`, `success()` or no `if`, `test` is SKIPPED when a needed job fails, and GitHub counts a skipped required check as passed.
if str((v['jobs'].get('test') or {}).get('if')) != 'always()': fails.append('validate.yml: job `test` must keep `if: always()`')

# actions that are not pinned to a full commit id (for Albert: pinning needs the network)
unpinned = sorted({st['uses'] for d in docs.values() for job in (d.get('jobs') or {}).values() for st in job.get('steps') or [] if 'uses' in st and not re.search(r'@[0-9a-f]{40}$', st['uses'])})
print('actions not pinned to a commit id (Albert decides; pinning needs the network): ' + ', '.join(unpinned))
print('\n'.join(fails) if fails else 'workflow checks: all good')
sys.exit(1 if fails else 0)
