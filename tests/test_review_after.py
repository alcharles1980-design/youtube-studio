"""Ship first, review after (Albert, 23 Dec 2026 20:28 ET: "Yes, review after"): only small low-risk changes, one debt at a time.
scripts/review_after.py + scripts/ship.sh --review-after. Run: python3 tests/test_review_after.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
from fast_merge_box import Box, sh, check, fails

SELF = 'ran the changed function by hand'
STUB = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]; path = next((a for a in args[1:] if a.startswith('repos/')), '')
ok = lambda ev: {'id': 1, 'name': 'validate-agent-team', 'event': ev, 'status': 'completed', 'conclusion': 'success'}
if '/merge' in path: print(json.dumps({'sha': 'm' * 40, 'merged': True}))
elif '/pulls?' in path: print(json.dumps([{'number': 7, 'head': {'ref': os.environ['PR_REF'], 'sha': os.environ['PR_SHA']}, 'base': {'ref': 'main'}}]) if os.environ.get('PR_SHA') else '[]')
elif path.endswith('/pulls'): print('{"number": 7}')
elif '/pulls/' in path: print('{"mergeable": true}')
elif 'branch=main' in path: print('{"workflow_runs": []}')
elif 'head_sha=' in path: print(json.dumps({'workflow_runs': [ok('pull_request'), ok('push')]}))
else: print('{}')
'''

def box():
    b = Box(('ship.sh', 'ship_state.jq', 'agents.py', 'review_after.py', 'clock.py'))
    b.g('switch', '-q', 'main'); b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\n'); b.put('tests/test_x.py', 'assert 1\n')
    b.put('pipeline/paidjob.py', 'x = 1\n'); b.put('pipeline/qa/lint.py', 'y = 1\n'); b.put('scripts/metrics.py', 'print(1)\n'); b.put('scripts/pm.py', 'print(1)\n'); b.put('tests/test_pm.py', 'assert 1\n'); b.put('ops/review_after_allow.yaml', (ROOT / 'ops/review_after_allow.yaml').read_text()); b.put('.gitignore', '__pycache__/\n'); b.save('tree'); b.g('push', '-q', 'origin', 'main')
    b.g('switch', '-q', '-C', 'feat/x')
    return b

def may(b, change):
    b.g('switch', '-q', '-C', 'feat/x', 'main'); change(b); b.save('c')
    r = sh(b.w, sys.executable, 'scripts/review_after.py', 'check', '--base', 'origin/main')
    return r.returncode == 0, r.stdout + r.stderr

b = box()
lines = lambda n: ''.join(f'a{i} = 1\n' for i in range(n))
# the rule (design rule 5, allow by list): a named read-only reporter that main already has, or a plain doc; ANY new program waits for its review
def met(b, text='print(2)\n'): b.put('scripts/metrics.py', text)
for path, text in (('docs/HOWTO.md', 'words\n'), ('scripts/metrics.py', 'print(2)\n'), ('scripts/pm.py', 'print(2)\n'), ('tests/test_pm.py', 'assert 2\n')):
    ok, out = may(b, lambda b: b.put(path, text)); check(f'on the allow list: {path}', ok, out)
ok, out = may(b, lambda b: b.put('tests/test_new.py', 'assert 1\n')); check('review first: a new test file, however harmless', not ok and 'tests/test_new.py is not on' in out, out)
def gone(b): b.g('switch', '-q', 'main'); b.g('rm', '-q', 'scripts/metrics.py'); b.g('commit', '-qm', 'no reporter'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x', 'main'); met(b)
ok, out = may(b, gone); check('review first: a listed name that main does not have yet', not ok and 'is new' in out, out)
b.g('switch', '-q', 'main'); b.g('revert', '--no-edit', 'HEAD'); b.g('push', '-q', 'origin', 'main')
ok, out = may(b, lambda b: met(b, lines(59))); check('60 changed lines: allowed', ok, out)
ok, out = may(b, lambda b: met(b, lines(60))); check('61 changed lines: refused', not ok and 'over the limit' in out, out)
ok, out = may(b, lambda b: (b.put('sessions/notes.md', 'n\n' * 500), met(b))); check('record pages do not count', ok, out)
ok, out = may(b, lambda b: (met(b), b.add('ops/review_debt.csv', 'x,y,z,0,paid,docs/reviews/a.md,abc,'))); check('review-after refuses a typed "paid" row', not ok and 'did not record' in out, out)
# every file the first review found allowed, and one that is in no list
for path in ('scripts/render_fg.sh', 'pipeline/qa/spend_check.py', 'pipeline/qa/safety_check.py', 'pipeline/qa/ai_disclosure.py', 'pipeline/qa/contract_check.py',
             'pipeline/qa/versions.py', 'scripts/adapter.py', 'AGENTS.md', 'scripts/setup_render_env.sh', 'scripts/step_done.sh', 'scripts/rules.py', 'scripts/state.py',
             'scripts/evals.py', 'scripts/skill_lint.py', 'pipeline/qa/package_check.py', 'pipeline/qa/final_check.py', 'pipeline/qa/evidence_check.py',
             'pipeline/qa/gemini_review.py', 'pipeline/audio/mix.py', 'content/v/thumbnail/make.py', 'pipeline/qa/cold_review_prompt.md', 'evals/golden/x.yaml',
             'pipeline/qa/lint.py', 'ops/asks.yaml', 'channel/CURRENT_RULES.md', '.claude/skills/x/LEARNINGS.md', 'docs/SHIPPING.md', 'code.py', 'some/new.thing',
             'memory/APPROVALS.md', 'tests/helper.py'):
    ok, out = may(b, lambda b: b.put(path, (b.w / path).read_text() + '# z\n' if (b.w / path).exists() else 'z\n'))
    check(f'review first: {path}', not ok and path in out, out)
ok, out = may(b, lambda b: met(b, 'from huggingface_hub import HfApi\n')); check('review first: a reporter that can upload', not ok and 'spend or send' in out, out)
ok, out = may(b, lambda b: b.put('tests/test_x.py', 'import sys; sys.exit(0)\nassert 1\n')); check('review first: a line ADDED to an existing test', not ok and 'tests/test_x.py is not on' in out, out)
ok, out = may(b, lambda b: b.put('pipeline/render/\u00e9.py', 'x\n')); check('a name with an accent is read as it is', not ok and '\u00e9.py is not on' in out, out)
ok, out = may(b, lambda b: (b.put('docs/HOWTO.md', 'w\n'), b.put('AGENTS.md', 'read docs/HOWTO.md\n'))); check('a doc that AGENTS.md loads is not a plain doc', not ok and 'docs/HOWTO.md is not on' in out, out)

# the list: main's copy decides, a branch cannot add itself, an unreadable line refuses
def listed(b): b.add('ops/review_after_allow.yaml', '- code.py'); b.put('code.py', 'a = 2\n')
ok, out = may(b, listed); check('review first: a branch that adds a name to the list, and the list itself', not ok and 'code.py is not on' in out and 'ops/review_after_allow.yaml is not on' in out, out)
r = sh(b.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x'); check('the list is no record: it needs a review', r.returncode != 0 and 'no fresh review' in r.stderr, r.stdout)
ok, out = may(b, lambda b: b.g('rm', '-q', 'scripts/pm.py')); check('review first: a listed file that is removed', not ok and 'is removed' in out, out)
def bad(b): b.g('switch', '-q', 'main'); b.add('ops/review_after_allow.yaml', 'scripts/*'); b.g('commit', '-qam', 'bad'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x', 'main'); met(b)
ok, out = may(b, bad); check('a line in the list that is not "- <path>" refuses', not ok and 'is not "- <path>"' in out, out)
b.g('switch', '-q', 'main'); b.g('revert', '--no-edit', 'HEAD'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/x')

# a git call that fails is a refusal, never an empty page (the same kind as the lease hook's)
met(b); b.put('docs/HOWTO.md', 'w\n'); b.save('for the failing git')
real = shutil.which('git'); d = b.td / 'bin'; d.mkdir()
def failing(cmd, call):
    (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" {cmd} "*) exit 128;; esac\nexec {real} "$@"\n'); (d / 'git').chmod(0o755)
    r = sh(b.w, sys.executable, '-c', f"import sys; sys.path.insert(0, 'scripts'); import agents, review_after\ntry: print('GOT', repr({call}))\nexcept agents.Refused as e: print('REFUSED', e)", PATH=f'{d}:' + os.environ['PATH'])
    return r.stdout + r.stderr
for cmd, call in (('cat-file', "agents.file_lines('HEAD', 'code.py')"), ('ls-tree', "agents.file_lines('HEAD', 'code.py')"), ('ls-tree', "agents.blob('HEAD', 'code.py')"),
                  ('cat-file', "agents.appended_only('HEAD~1', 'code.py')"), ('grep', "agents.plain_doc('docs/HOWTO.md', ['HEAD'])"),
                  ('cat-file', "agents.bad_debt_row('HEAD~1', 'HEAD')"), ('cat-file', "review_after.rows('HEAD')"), ('ls-tree', "review_after.rows('HEAD')"),
                  ('cat-file', "review_after.refused_file('scripts/metrics.py', 'HEAD~1', 'HEAD')")):
    out = failing(cmd, call); check(f'git {cmd} failing refuses: {call}', 'REFUSED' in out and 'GOT' not in out, out)

# records and plain docs only: no review at all (Albert, 23 Dec 2026, "records- and docs-only changes ship with no review: Yes")
def free(change):
    b.g('switch', '-q', '-C', 'feat/x', 'main'); change(b); b.save('f')
    return sh(b.w, sys.executable, 'scripts/agents.py', 'ship-review', 'feat/x')
r = free(lambda b: (b.put('sessions/notes.md', 'n\n'), b.put('docs/HOWTO.md', 'w\n' * 200), b.put('memory/MEMORY.md', 'm\n'), b.add('memory/DECISIONS.md', '- d')))
check('records and plain docs ship with no review', r.returncode == 0, r.stderr)
for path in ('AGENTS.md', '.claude/agents/x.md', '.claude/skills/x/SKILL.md', 'channel/RULES.md', 'content/_template/status.md', 'memory/APPROVALS.md', 'ops/asks.yaml',
             'sessions/run.py', 'evals/golden/x.yaml', 'learning/LOOP.md', 'docs/SHIPPING.md', 'code.py', 'memory/CORRECTIONS.md'):
    r = free(lambda b: b.put(path, 'z\n'))
    check(f'still needs a review: {path}', r.returncode != 0 and 'no fresh review' in r.stderr, r.stdout)
r = free(lambda b: b.put('memory/DECISIONS.md', '# D\n')); check('a decision removed still needs a review', r.returncode != 0, r.stdout)
r = free(lambda b: b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\nx,y,z,0,paid,docs/reviews/a.md,abc,\n'))
check('a hand-written "paid" row still needs a review', r.returncode != 0, r.stdout)
r = free(lambda b: b.put('ops/review_debt.csv', 'date,branch,commit,lines,event,report,sha256,note\nx,y,z,0,paid,docs/reviews/a.md,abc,,\n'))
check('so does one with a ninth column', r.returncode != 0, r.stdout)
for path in ('sessions/CLAUDE.md', 'memory/CLAUDE.md', 'learning/agents/AGENTS.md'):
    r = free(lambda b: b.put(path, 'z\n')); check(f'an instruction page in a records folder needs a review: {path}', r.returncode != 0, r.stdout)
for text in ('run(["hf", "jobs", "run"])', 'import hf_wan_launch', 'run(["git", "push"])', 'os.system("gh pr merge 7")'):
    ok, out = may(b, lambda b: met(b, text + '\n')); check(f'review first: a reporter with {text}', not ok and 'spend or send' in out, out)
r = free(lambda b: b.put('sessions/.claude/rules/x.md', 'z\n')); check('a rules page Claude Code loads from a records folder needs a review', r.returncode != 0, r.stdout)
# the "paid" row is an ALLOW rule: an added row ships only when it is a well-formed debt row or one review_after.py paid recorded here
HEADER = 'date,branch,commit,lines,event,report,sha256,note\n'
for what, row in (('spelt with quotes', 'x,y,z,0,"paid",docs/reviews/a.md,abc,'), ('too short', 'x,y,z,0,paid'), ('an unknown event', 'x,y,z,0,paid ,docs/reviews/a.md,abc,'),
                  ('an open quote that would swallow later rows', 'x,y,z,1,debt,,,"'), ('a debt whose lines are not a number', 'x,y,z,many,debt,,,n')):
    r = free(lambda b: b.put('ops/review_debt.csv', HEADER + row + '\n')); check(f'a hand-written row ({what}) does not ship as a record', r.returncode != 0, r.stdout)
r = free(lambda b: b.put('ops/review_debt.csv', HEADER + 'x,y,z,many,debt,,,n\n')); check('and it is named in words, not a crash', 'a whole number of lines' in r.stderr and 'Traceback' not in r.stderr, r.stderr[-600:])
for f in ('.githooks/secret-patterns.txt', '.githooks/secret_patterns.sh', '.githooks/secret_patterns.py', '.githooks/gen_gitleaks.py', '.gitleaks.toml', 'scripts/scan_merges.sh'):
    ok, out = may(b, lambda b: b.put(f, 'z\n')); check(f'review first: the secret scanner file {f}', not ok, out)
    check(f'and ship.sh names it as a check that judges the branch: {f}', f in (ROOT / 'scripts/ship.sh').read_text().split('changed_checks() {')[1].split('CHK=$(changed_checks)')[0])
for text in ('import render_video', 'run(["bash", "scripts/render_fg.sh"])'):
    ok, out = may(b, lambda b: met(b, text + '\n')); check(f'review first: a reporter with {text}', not ok and 'spend or send' in out, out)
for path in ('learning/LOOP.md', 'evals/README.md', 'evals/golden/x.md', 'projects/p/PROJECT.md', 'projects/p/RUNBOOK.md', 'sessions/CLAUDE.md', 'memory/CORRECTIONS.md', 'ops/asks.yaml'):
    b.g('switch', '-q', '-C', 'feat/x', 'main'); b.put('code.py', 'a = 5\n'); b.save('c'); b.reviewed(); b.put(path, 'z\n'); b.save('p')
    r = b.covered(); check(f'an instruction page changed after a PASS needs a new review: {path}', r.returncode != 0 and path in r.stderr, r.stdout)
b.g('switch', '-q', '-C', 'feat/x', 'main'); b.put('code.py', 'a = 5\n'); b.save('c'); b.reviewed()
b.add('ops/review_debt.csv', 'x,y,z,0,paid,docs/reviews/a.md,abc,'); b.save('forged')
r = b.covered(); check('a hand-written "paid" row added after a PASS stops the ship', r.returncode != 0 and 'did not record' in r.stderr, r.stdout + r.stderr)

# the ship: the flag, the debt on main, no second one until the review is done
def ship(b, *args):
    (b.td / 'gh.py').write_text(STUB)
    return sh(b.w, 'bash', 'scripts/ship.sh', 'title', *args, GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20',
              SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true')

def merged(b, br='feat/x'):      # what GitHub's merge does: main takes the branch
    b.g('switch', '-q', 'main'); b.g('merge', '-q', '--no-ff', '--no-edit', br); b.g('push', '-q', 'origin', 'main')

b.g('switch', '-q', '-C', 'feat/x', 'main'); met(b); b.save('small'); first = b.g('rev-parse', 'HEAD')
r = ship(b); check('without the flag it still needs a review', r.returncode == 1 and 'no fresh review' in r.stderr, r.stderr[-500:])
r = ship(b, '--review-after', 'ran it')
check('the self-check must be said in words', r.returncode == 1 and 'at least five' in r.stderr, r.stderr[-300:])
r = ship(b, '--review-after', SELF)
rows = (b.w / 'ops/review_debt.csv').read_text()
check('--review-after ships with no review and commits the debt with the change', r.returncode == 0 and 'SHIPPED' in r.stdout and f'feat/x,{first},2,debt' in rows
      and f'feat/x,{first}' in b.g('show', 'origin/feat/x:ops/review_debt.csv') and not b.g('status', '--porcelain', '--untracked-files=no'), r.stdout + r.stderr + rows)
merged(b)
b.g('switch', '-q', '-c', 'feat/y'); met(b, 'print(3)\n'); b.save('second')
r = ship(b, '--review-after', SELF)
check('a second review-after ship is refused while the first is unreviewed', r.returncode == 1 and 'still unreviewed' in r.stderr and first[:8] in r.stderr, r.stderr[-500:])
rep = b.td / 'late.md'
def paid(text, **who):
    rep.write_text(text); return sh(b.w, sys.executable, 'scripts/review_after.py', 'paid', str(rep), first, **who)
r = paid(f'{first[:8]}\nVerdict: FIX FIRST\n'); check('a review that says FIX FIRST does not close the debt', r.returncode == 1, r.stdout)
b.g('worktree', 'add', '-q', str(b.td / 'bw'), '-b', 'b/bob', 'main')
r = sh(b.w, sys.executable, 'scripts/agents.py', 'register', 'bob', '--role', 'builder', '--worktree', str(b.td / 'bw'))
assert r.returncode == 0, r.stderr
r = paid(f'{first[:8]}\nVerdict: PASS\n', AGENT_ID='bob'); check('a builder cannot pay a review debt with its own PASS', r.returncode == 1 and 'not a read-only reviewer' in r.stderr, r.stdout + r.stderr)
r = sh(b.w, sys.executable, 'scripts/agents.py', 'done', 'bob'); b.g('worktree', 'remove', '--force', str(b.td / 'bw'))
b.g('switch', '-q', '-c', 'feat/pay', 'main')
r = paid(f'{first[:8]}\nVerdict: PASS\n'); check('a PASS naming the commit closes it', r.returncode == 0, r.stderr); b.save('paid')
n = (b.w / 'ops/review_debt.csv').read_text().count(',debt,')
r = ship(b); check('a branch that only pays a debt ships with no flag', r.returncode == 0 and 'SHIPPED' in r.stdout, r.stdout + r.stderr[-600:])
r = ship(b, '--review-after', SELF)
check('and never creates a new debt of 0 lines', r.returncode == 0 and (b.w / 'ops/review_debt.csv').read_text().count(',debt,') == n, f"{n} {r.returncode} " + (b.w / 'ops/review_debt.csv').read_text())
merged(b, 'feat/pay')
b.g('switch', '-q', '-c', 'feat/z'); met(b, 'print(4)\n'); b.save('third')
r = ship(b, '--review-after', SELF); check('and the next review-after ship goes', r.returncode == 0 and 'SHIPPED' in r.stdout, r.stdout + r.stderr[-600:])
third = b.g('rev-parse', 'HEAD~1')
# a resume looks at the debts again
other = f'2099-01-01T00:00,feat/other,{"e" * 40},3,debt,,,x'
b.g('switch', '-q', 'main'); b.add('ops/review_debt.csv', other); b.save('another debt'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/z')
(b.td / 'gh.py').write_text(STUB)
r = sh(b.w, 'bash', 'scripts/ship.sh', '--resume', GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20', PR_REF='feat/z', PR_SHA=b.g('rev-parse', 'HEAD'))
check('--resume of a review-after ship refuses when another debt has appeared', r.returncode == 1 and 'still unreviewed' in r.stderr, r.stdout + r.stderr[-600:])
b.g('tag', 'origin/main', 'HEAD'); r = ship(b)
check('a ship refuses while a local ref is named origin/main', r.returncode == 1 and 'named origin/main' in r.stderr, r.stdout + r.stderr[-600:]); b.g('tag', '-d', 'origin/main')
# older than 24 hours: every ship stops, reviewed or not
b.g('switch', '-q', 'main'); b.put('ops/review_debt.csv', (b.w / 'ops/review_debt.csv').read_text().replace('2099-01-01T00:00', '2026-01-01T00:00')); b.save('old'); b.g('push', '-q', 'origin', 'main')
b.g('switch', '-q', '-c', 'feat/w'); b.put('code.py', 'a = 3\n'); b.save('reviewed work')
sha = b.g('rev-parse', 'HEAD'); (b.td / 'rw.md').write_text(f'{sha[:8]}\nVerdict: PASS\n')
r = sh(b.w, sys.executable, 'scripts/agents.py', 'reviewed', 'feat/w', str(b.td / 'rw.md'), sha); assert r.returncode == 0, r.stderr
r = ship(b); check('a debt older than 24 hours stops an ordinary reviewed ship and says how to pay it', r.returncode == 1 and 'stops every ship' in r.stderr and 'review_after.py paid' in r.stderr, r.stdout + r.stderr[-600:])
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'open', '--json')
try: d = [x for x in json.loads(r.stdout) if x['branch'] == 'feat/other']
except ValueError: d = []
check('open --json gives the age and says overdue', bool(d) and d[0]['overdue'] and d[0]['age_hours'] > 24, r.stdout + r.stderr)
# a row main already holds with a bad date or a bad number is one owed row, never a crash of every ship
b.g('switch', '-q', 'main'); b.add('ops/review_debt.csv', f'someday,feat/odd,{"d" * 40},many,debt,,,x'); b.save('odd row'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', 'feat/w')
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'open', '--json')
try: d = [x for x in json.loads(r.stdout) if x['branch'] == 'feat/odd']
except ValueError: d = []
check('a debt with an unreadable date counts as overdue', bool(d) and d[0]['overdue'], r.stdout + r.stderr)
check('a debt whose lines are not a number is listed, not a crash', bool(d) and d[0]['lines'] == 0, r.stdout + r.stderr)
b.put('docs/reviews/late.md', 'edited\n'); b.save('tamper')
r = sh(b.w, sys.executable, 'scripts/review_after.py', 'status')
check('a paid row whose saved report was changed counts as unpaid', first[:8] in r.stdout, r.stdout + r.stderr)
b.close()
# the debt cannot be seen (git status fails): nothing is pushed without it
b = box(); b.g('switch', '-q', '-C', 'feat/x', 'main'); met(b); b.save('small')
d = b.td / 'bin'; d.mkdir(); (d / 'git').write_text(f'#!/bin/sh\ncase " $* " in *" status --porcelain -- ops/review_debt.csv "*) exit 128 ;; esac\nexec {shutil.which("git")} "$@"\n'); (d / 'git').chmod(0o755)
(b.td / 'gh.py').write_text(STUB)
r = sh(b.w, 'bash', 'scripts/ship.sh', 'title', '--review-after', SELF, GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true', PATH=f'{d}:' + os.environ['PATH'])
pushed = sh(b.td / 'o.git', 'git', 'rev-parse', '-q', '--verify', 'refs/heads/feat/x').returncode == 0
check('a review debt that cannot be seen: nothing is pushed', r.returncode == 1 and 'the review debt cannot be seen' in r.stderr and not pushed, r.stdout + r.stderr[-600:]); b.close()
# --- round 4, part C (24 Dec 2026): paying a young debt does not open the 24 hour stop for an old one; a paid debt is not paid twice
def ship_on(b, *args, **e):
    (b.td / 'gh.py').write_text(STUB)
    return sh(b.w, 'bash', 'scripts/ship.sh', *args, GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='20',
              SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true', **e)
def owes(b, *debts):      # debts: (date, commit) rows on main
    b.g('switch', '-q', 'main')
    for n, (date, sha) in enumerate(debts): b.add('ops/review_debt.csv', f'{date},feat/d{n},{sha},1,debt,,,x')
    b.save('debts'); b.g('push', '-q', 'origin', 'main')
def pay(b, sha):
    rep = b.td / f'r{sha[:8]}.md'; rep.write_text(f'{sha[:8]}\nVerdict: PASS\n'); return sh(b.w, sys.executable, 'scripts/review_after.py', 'paid', str(rep), sha)
b = box(); b.g('switch', '-q', 'main'); old = b.g('rev-parse', 'HEAD~0'); b.put('o.txt', 'o\n'); b.save('o'); young = b.g('rev-parse', 'HEAD')
owes(b, ('2026-01-01T00:00', old), ('2099-01-01T00:00', young)); b.g('switch', '-q', '-C', 'feat/x', 'main')
r = pay(b, young); assert r.returncode == 0, r.stderr; b.put('sessions/n.md', 'n\n'); b.save('pays the young debt')
r = ship_on(b, 'title'); check('paying a young debt does not let a ship past an old one', r.returncode == 1 and 'stops every ship' in r.stderr, r.stdout + r.stderr[-600:])
r = pay(b, old); assert r.returncode == 0, r.stderr; b.save('pays the old debt')
r = ship_on(b, 'title'); check('and the ship that pays the old debt itself goes', r.returncode == 0 and 'SHIPPED' in r.stdout, r.stdout + r.stderr[-600:])
b.g('switch', '-q', 'main'); b.g('merge', '-q', '--no-ff', '--no-edit', 'feat/x'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/y', 'main')
r = pay(b, young); check('a debt main already shows as paid is not paid again', r.returncode != 0 and 'already paid on main' in r.stderr and not b.g('status', '--porcelain', '--untracked-files=no'), r.stdout + r.stderr); b.close()
# a --resume looks at the age of the debts again before it merges
b = box(); b.put('code.py', 'a = 9\n'); b.save('work'); b.reviewed(); sha = b.g('rev-parse', 'HEAD')
r = ship_on(b, 'title', '--no-merge'); assert r.returncode == 0, r.stdout + r.stderr
owes(b, ('2026-01-01T00:00', b.g('rev-parse', 'main'))); b.g('switch', '-q', 'feat/x')
r = ship_on(b, '--resume', PR_REF='feat/x', PR_SHA=sha); check('--resume stops on a debt older than 24 hours', r.returncode != 0 and 'not merged' in r.stderr and 'stops every ship' in r.stderr, r.stdout + r.stderr[-600:]); b.close()
# ship.sh's own limits: a fetch, a gh call, a push and the id claims that never come back are cut off
def slow(name, when, word, tool='git', ids=False, **e):
    b = box()
    if ids:
        b.g('switch', '-q', 'main'); shutil.copy(ROOT / 'scripts/ids.py', b.w / 'scripts/ids.py'); b.save('ids'); b.g('push', '-q', 'origin', 'main'); b.g('switch', '-q', '-C', 'feat/x')
    b.put('code.py', 'a = 9\n'); b.save('work'); b.reviewed()
    if ids: r = sh(b.w, sys.executable, 'scripts/ids.py', 'claim', 'PL'); assert r.returncode == 0, r.stdout + r.stderr
    d = b.td / 'bin'; d.mkdir(); hit = d / 'hit'
    (d / tool).write_text(f'#!/bin/sh\ncase " $* " in {when}) echo x >> {hit}; exec sleep 25 ;; esac\nexec {shutil.which(tool)} "$@"\n'); (d / tool).chmod(0o755)
    (b.td / 'gh.py').write_text(STUB if tool == 'git' else f'import os, time\nopen({str(hit)!r}, "a").write("x"); time.sleep(25)\n')
    t0 = time.time()
    r = sh(b.w, 'bash', 'scripts/ship.sh', 'title', GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='5', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1',
           SHIP_SESSION_CMD='true', PATH=f'{d}:' + os.environ['PATH'], **e)
    check(name, hit.exists() and time.time() - t0 < 20 and word in r.stdout + r.stderr, f'{time.time() - t0:.0f}s rc={r.returncode} {r.stderr[-600:]}'); b.close()
slow("ship: a hung fetch is cut off, and nothing is judged against the old main", '*" fetch -q origin main "*', 'cannot be judged against main', SHIP_NET_SECONDS='2')
slow("ship: a hung push is cut off", '*" push -q origin "*', 'push failed', SHIP_PUSH_SECONDS='2')
slow("ship: a hung fetch of the id claims is cut off", '*" fetch -q --no-tags origin "*', 'id claims could not be fetched', ids=True, SHIP_IDS_SECONDS='2')
slow("ship: a hung push of the id claims is cut off", '*" push -q --no-verify origin "*', 'id claims could not be pushed', ids=True, SHIP_IDS_SECONDS='2')
b = box(); b.put('code.py', 'a = 9\n'); b.save('work'); b.reviewed(); (b.td / 'gh.py').write_text('import time\ntime.sleep(25)\n'); t0 = time.time()
r = sh(b.w, 'bash', 'scripts/ship.sh', 'title', GH=f'python3 {b.td}/gh.py', SHIP_REPO='o/r', SHIP_POLL='0.1', SHIP_TIMEOUT='5', SHIP_MIN_FREE_GB='0', SHIP_NO_RETRO_CHECK='1', SHIP_SESSION_CMD='true', SHIP_NET_SECONDS='2')
check('ship: hung gh calls are cut off', r.returncode == 1 and 'not pushed: GitHub could not be read' in r.stderr and time.time() - t0 < 24, f'{time.time() - t0:.0f}s rc={r.returncode} {r.stderr[-600:]}'); b.close()

print('\n'.join(fails) if fails else 'review after ok'); sys.exit(1 if fails else 0)
