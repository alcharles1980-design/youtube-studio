"""Contract C9 (integration join 5, 15 Dec 2026): nothing run by a check, by `bash scripts/session.sh end` or by scripts/ship.sh leaves a tracked file changed.
Run: python3 tests/test_c9_clean_tree.py   (about 3 minutes; it does not run the test files, tests/check_repo.py checks the tree after each of them)
Builds a scratch git repo from the tracked files of this one (as they are now), then runs, one after the other, every command those three run, and after EACH one
`git status --short` must be empty:  session.sh end, state.py check, engine.py check / board --check, evals.py run / cards --check / lessons --check,
learn.py --check-urgent --dry-run and --verify-corrections, approve.py check, skill_lint.py, adapter.py check, scripts/ship.sh (up to its push), and tests/check_repo.py --no-tests.
`learn.py` WITHOUT --dry-run writes tracked files (skill LEARNINGS.md, memory/MEMORY.md): it is run only by the session-start and session-end HOOKS, never by a check; this test fails if
session.sh or ship.sh ever call it without --dry-run / --check-urgent. A command that session.sh or ship.sh call and this test does not list FAILS the test (add it)."""
import os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []

# 1. every script that session.sh / ship.sh run is listed here (a new one cannot slip in)
LISTED = {'adapter.py', 'agents.py', 'check_feeds.py', 'evals.py', 'media_prune.py', 'ci_status.sh', 'engine.py', 'fingerprint.sh', 'handoff_check.py', 'learn.py', 'pm.py', 'rules.py', 'repo_ci.sh', 'retro.py', 'session.sh', 'ship.sh', 'state.py',
          'approve.py', 'evidence_lint.py', 'failfirst.py', 'fix_rounds.py', 'ids.py', 'tempcap.py',      # tempcap.py is only named in ship.sh (the checks list): nothing to run
          'review_after.py', 'merge_main.sh', 'merge_main.py', 'ship_train.sh', 'verify_merges.sh',      # faster shipping (23 Dec 2026): run below
          'ci_shards.py', 'step_done.sh', 'scan_merges.sh'}      # all only named in ship.sh (the checks list, a comment): nothing ship.sh runs
for f in ('scripts/session.sh', 'scripts/ship.sh'):
    for n in set(re.findall(r'scripts/([A-Za-z0-9_]+\.(?:py|sh))', (ROOT / f).read_text())):
        if n not in LISTED: fails.append(f'{f} runs scripts/{n}, which this test does not list: add it to LISTED and run it below')
    for l in (ROOT / f).read_text().splitlines():
        code = l.split('  #')[0].split('\t#')[0]                  # the command without its trailing comment
        if 'learn.py' in code and not code.lstrip().startswith('#') and 'retro.py' not in code and '--dry-run' not in code: fails.append(f'{f} runs learn.py with no --dry-run: {l.strip()[:120]}')

# 1b. merge_main writes tracked files by design (it is how a builder merges main), so ship.sh must never RUN it: it may only name it, in the
# message of an unmergeable pull request, in its list of files that are checks, and in comments. ship_train.sh runs merge_main.py only inside its
# own scratch worktree, never in the folder it was started from. review_after.py: ship.sh runs check / overdue (read only) and, for a
# --review-after ship, record, whose one line in ops/review_debt.csv ship.sh commits at once (tests/test_review_after.py holds that).
for l in (ROOT / 'scripts/ship.sh').read_text().splitlines():
    code = l.strip()
    if 'merge_main' in code and not code.startswith(('#', 'dirty_text()')) and not code.startswith('.githooks/pre-push ') and '      # ' not in code:
        fails.append(f'scripts/ship.sh may run merge_main, which writes tracked files: {code[:120]}')
    if re.search(r'review_after\.py (record|paid)', code) and not re.search(r'review_after\.py record "\$HEAD0"', code):
        fails.append(f'scripts/ship.sh runs a writing mode of review_after.py this test does not know: {code[:120]}')

# 2. the scratch repo
d = pathlib.Path(tempfile.mkdtemp())
try:
    for f in subprocess.run(['git', '-C', str(ROOT), 'ls-files'], capture_output=True, text=True).stdout.split('\n'):
        if f and (ROOT / f).is_file(): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / f, d / f)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; env.update(GIT_CONFIG_GLOBAL='/dev/null', CLAUDE_PROJECT_DIR=str(d),
               GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')      # ship.sh commits the generated pages
    g = lambda *a: subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True, env=env)
    g('init', '-q', '-b', 'c9test'); g('config', 'core.hooksPath', '/dev/null'); g('add', '-A'); g('commit', '-qm', 'base', '--no-verify')
    (d / 'learning/retros').mkdir(parents=True, exist_ok=True); (d / 'learning/retros/c9test.jsonl').write_text('{"task": "c9 scratch", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'retro', '--no-verify')
    def run(label, *cmd, extra=None):
        e = dict(env); e.update(extra or {})
        r = subprocess.run(list(cmd), cwd=d, capture_output=True, text=True, env=e, timeout=900)
        st = g('status', '--short').stdout.strip()
        ok = not st
        print(('ok   ' if ok else 'FAIL ') + f'{label} (exit {r.returncode}) leaves no tracked or new file changed')
        if not ok: fails.append(f'{label} left files changed:\n' + st[:600]); g('checkout', '-q', '--', '.'); g('clean', '-fdq')
    py = sys.executable
    run('session.sh end', 'bash', 'scripts/session.sh', 'end')
    run('state.py check', py, 'scripts/state.py', 'check')
    run('engine.py check', py, 'scripts/engine.py', 'check')
    run('engine.py board --check', py, 'scripts/engine.py', 'board', '--check')
    run('evals.py run', py, 'scripts/evals.py', 'run', '--quiet')
    run('evals.py cards --check', py, 'scripts/evals.py', 'cards', '--check')
    run('evals.py lessons --check', py, 'scripts/evals.py', 'lessons', '--check')
    run('learn.py --check-urgent --dry-run', py, 'scripts/learn.py', '--check-urgent', '--dry-run')
    run('learn.py --verify-corrections', py, 'scripts/learn.py', '--verify-corrections')
    run('approve.py check', py, 'scripts/approve.py', 'check')
    run('fix_rounds.py check', py, 'scripts/fix_rounds.py', 'check', '--base', 'HEAD~1')
    run('failfirst.py', py, 'scripts/failfirst.py', '--base', 'HEAD~1')
    run('evidence_lint.py', py, 'scripts/evidence_lint.py')
    run('ids.py check', py, 'scripts/ids.py', 'check', '--base', 'HEAD~1')
    run('pm.py check', py, 'scripts/pm.py', 'check')   # 17 Dec 2026: session.sh start runs it; it must write no tracked file
    run('handoff_check.py', py, 'scripts/handoff_check.py', '--skip', 'clean,pushed')   # 17 Dec 2026: session.sh end runs it; it must write no tracked file
    run('rules.py check', py, 'scripts/rules.py', 'check')
    run('skill_lint.py', py, 'scripts/skill_lint.py')
    run('adapter.py check', py, 'scripts/adapter.py', 'check')
    run('media_prune.py clean (dry run)', py, 'scripts/media_prune.py', 'clean')   # 20 Dec 2026: ship.sh's disk preflight prints its dry run; it must write no tracked file
    run('scripts/ship.sh (to its push)', 'bash', 'scripts/ship.sh', 'c9 scratch', '--no-review-check', 'c9 scratch copy', extra={'GH': 'true', 'SHIP_REPO': 'o/r', 'SHIP_TEST_CMD': 'true'})
    # the repo check's own steps only: its test files are each checked by tests/tree_guard.py as check_repo runs them (22 Dec 2026)
    run('tests/check_repo.py --no-tests', py, 'tests/check_repo.py', '--no-tests')
    # The faster-shipping scripts (23 Dec 2026), LAST and with an origin that holds main: they need origin/main. Given to the ship.sh run above, an
    # origin would take it through its whole preflight, and this file over its 600 s limit.
    o = d.with_name(d.name + '-origin.git'); subprocess.run(['git', 'init', '-q', '--bare', str(o)], env=env, check=True)
    g('remote', 'add', 'origin', str(o)); g('push', '-q', 'origin', 'HEAD:refs/heads/main'); g('fetch', '-q', 'origin')
    run('review_after.py check', py, 'scripts/review_after.py', 'check')
    run('review_after.py overdue', py, 'scripts/review_after.py', 'overdue')
    run('review_after.py status', py, 'scripts/review_after.py', 'status')
    run('review_after.py open --json', py, 'scripts/review_after.py', 'open', '--json')
    run('verify_merges.sh, as ship.sh runs it', 'bash', '.githooks/verify_merges.sh', 'HEAD')
    run('merge_main.sh with nothing new on main', 'bash', 'scripts/merge_main.sh')
    run('ship_train.sh --ready with nothing reviewed', 'bash', 'scripts/ship_train.sh', '--ready', extra={'GH': 'true', 'SHIP_REPO': 'o/r'})
finally: shutil.rmtree(d, ignore_errors=True); shutil.rmtree(d.with_name(d.name + '-origin.git'), ignore_errors=True)
print('\n'.join(fails) if fails else 'c9 clean-tree test: all good'); sys.exit(1 if fails else 0)
