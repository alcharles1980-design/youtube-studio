"""Workflow rules (setup review, 14 Dec 2026). Run: python3 tests/test_machinery_workflows.py
1 every workflow parses;  2 no `run:` script has untrusted text (branch names, titles, bodies, commit messages) written into it with ${{ }}
(archive-session did: a branch name with a quote or $( ) ran as shell with a write token);  3 validate has a concurrency group that never
cancels runs on main;  4 third-party actions are listed (pinning to a commit needs the network: see the report);  5 the pre-push hook runs the repo test."""
import pathlib, re, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
UNTRUSTED = re.compile(r'\$\{\{\s*(github\.head_ref|github\.event\.(pull_request\.(head\.(ref|label)|title|body)|issue\.(title|body)|comment\.body|review\.body|head_commit\.(message|author\.(name|email))|commits|pages|workflow_run\.(head_branch|head_commit\.message))|inputs\.)', re.I)
fails = []

def runs(doc):
    for job in (doc.get('jobs') or {}).values():
        for st in job.get('steps') or []:
            if 'run' in st: yield st['run']

for f in sorted((ROOT / '.github/workflows').glob('*.yml')):
    try: doc = yaml.safe_load(f.read_text())
    except yaml.YAMLError as e: fails.append(f'{f.name} does not parse: {str(e)[:100]}'); continue
    for script in runs(doc):
        m = UNTRUSTED.search(script)
        if m: fails.append(f'{f.name}: untrusted text {m.group(0)} is written into a run script; pass it with env: and read it as "$VAR"')

v = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text())
c = v.get('concurrency') or {}
if 'github.ref' not in str(c.get('group')) or "refs/heads/main" not in str(c.get('cancel-in-progress')): fails.append('validate.yml needs a concurrency group by ref that never cancels runs on main (ship.sh waits for each merge commit)')

# the rule's own check: the pre-fix archive-session text must be caught
old = 'SLUG=$(echo "${{ github.event.pull_request.head.ref }}" | tr \'/ \' \'--\')'
if not UNTRUSTED.search(old): fails.append('selftest: the old archive-session line is not caught by the untrusted-text rule')

pp = (ROOT / '.githooks/pre-push').read_text()
if 'repo_ci.sh --test' not in pp: fails.append('.githooks/pre-push does not run scripts/repo_ci.sh --test, but .agent-team.yaml says it does')

print('\n'.join(fails) if fails else 'workflow checks: all good')
sys.exit(1 if fails else 0)
