"""Contract C9 (integration join 5, 15 Dec 2026): nothing run by a check, by `bash scripts/session.sh end` or by scripts/ship.sh leaves a tracked file changed.
Run: python3 tests/test_c9_clean_tree.py   (about 3 to 4 minutes on 2 processors; it does not run the test files, tests/check_repo.py checks the tree after each of them)
Builds a scratch git repo from the tracked files of this one (as they are now), then runs every command those three run, and after EACH one
`git status --short` must be empty. The commands run side by side (30 Dec 2026: one after the other they passed the 900 s limit on GitHub), one copy of
the scratch repo per worker, put back to the base commit before each job; ship.sh and then check_repo.py stay one job, so the lints see what ship committed. A command also
fails if it leaves an ignored file or a file under .git that scripts/c9_traces.py does not list, so no command can depend on an earlier one unseen:  session.sh end, state.py check, engine.py check / board --check, evals.py run / cards --check / lessons --check,
learn.py --check-urgent --dry-run and --verify-corrections, approve.py check, skill_lint.py, adapter.py check, scripts/ship.sh (up to its push), and tests/check_repo.py --no-tests.
`learn.py` WITHOUT --dry-run writes tracked files (skill LEARNINGS.md, memory/MEMORY.md): it is run only by the session-start and session-end HOOKS, never by a check; this test fails if
session.sh or ship.sh ever call it without --dry-run / --check-urgent. A command that session.sh or ship.sh call and this test does not list FAILS the test (add it)."""
import concurrent.futures, os, pathlib, queue, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import c9_traces
fails = []

# 1. every script that session.sh / ship.sh run is listed here (a new one cannot slip in)
LISTED = {'adapter.py', 'agents.py', 'check_feeds.py', 'evals.py', 'media_prune.py', 'ci_status.sh', 'engine.py', 'fingerprint.sh', 'handoff_check.py', 'learn.py', 'pm.py', 'rules.py', 'repo_ci.sh', 'retro.py', 'session.sh', 'ship.sh', 'state.py',
          'approve.py', 'evidence_lint.py', 'failfirst.py', 'fix_rounds.py', 'ids.py', 'tempcap.py',      # tempcap.py is only named in ship.sh (the checks list): nothing to run
          'ci_shards.py', 'ci_reuse.py', 'step_done.sh',      # all only named in ship.sh (the checks list, a comment): nothing ship.sh runs
          'merge_main.sh',                     # only named in ship.sh's refusal messages, as the command for a person to run
          'commit_for.py'}                     # only named in ship.sh (the checks list): ship.sh never runs it; its refusal path is run below
for f in ('scripts/session.sh', 'scripts/ship.sh'):
    for n in set(re.findall(r'scripts/([A-Za-z0-9_]+\.(?:py|sh))', (ROOT / f).read_text())):
        if n not in LISTED: fails.append(f'{f} runs scripts/{n}, which this test does not list: add it to LISTED and run it below')
    for l in (ROOT / f).read_text().splitlines():
        code = l.split('  #')[0].split('\t#')[0]                  # the command without its trailing comment
        if 'learn.py' in code and not code.lstrip().startswith('#') and 'retro.py' not in code and '--dry-run' not in code: fails.append(f'{f} runs learn.py with no --dry-run: {l.strip()[:120]}')

# 2. the scratch repo
d = pathlib.Path(tempfile.mkdtemp()); copies = []
try:
    for f in subprocess.run(['git', '-C', str(ROOT), 'ls-files'], capture_output=True, text=True).stdout.split('\n'):
        if f and (ROOT / f).is_file(): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / f, d / f)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; env.update(GIT_CONFIG_GLOBAL='/dev/null', CLAUDE_PROJECT_DIR=str(d),
               GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')      # ship.sh commits the generated pages
    g = lambda *a, repo=None: subprocess.run(['git', '-C', str(repo or d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True, env=env)
    g('init', '-q', '-b', 'c9test'); g('config', 'core.hooksPath', '/dev/null'); g('add', '-A'); g('commit', '-qm', 'base', '--no-verify')
    (d / 'learning/retros').mkdir(parents=True, exist_ok=True); (d / 'learning/retros/c9test.jsonl').write_text('{"task": "c9 scratch", "outcome": "success"}\n')
    g('add', '-A'); g('commit', '-qm', 'retro', '--no-verify')
    base = g('rev-parse', 'HEAD').stdout.strip(); assert base, 'the scratch repo has no commit'
    tracked = lambda repo: set(g('ls-files', '-z', repo=repo).stdout.split('\0')) - {''}      # as of now: ship.sh commits pages
    def run(repo, label, *cmd, extra=None):
        e = dict(env, CLAUDE_PROJECT_DIR=str(repo)); e.update(extra or {})
        before = c9_traces.snapshot(repo, tracked(repo))
        r = subprocess.run(list(cmd), cwd=repo, capture_output=True, text=True, env=e, timeout=900)
        st = g('status', '--short', repo=repo)
        assert st.returncode == 0, f'git status failed after {label}: {st.stderr}'
        st = st.stdout.strip()
        print(('ok   ' if not st else 'FAIL ') + f'{label} (exit {r.returncode}) leaves no tracked or new file changed', flush=True)
        if st: fails.append(f'{label} left files changed:\n' + st[:600]); g('checkout', '-q', '--', '.', repo=repo); g('clean', '-fdq', repo=repo)
        # a command that leaves anything the next one could read makes the answer depend on the order, which is not fixed here
        left = c9_traces.new_traces(label, before, c9_traces.snapshot(repo, tracked(repo)))
        if left: print(f'FAIL {label} leaves a trace the next command could read'); fails.append(f'{label} left an unlisted trace (scripts/c9_traces.py): ' + ', '.join(left[:8]))
    py = sys.executable
    jobs = []      # each job is a list of commands run in order in one copy
    def job(*cmd, **kw): jobs.append([(cmd, kw)])
    job('session.sh end', 'bash', 'scripts/session.sh', 'end')
    job('state.py check', py, 'scripts/state.py', 'check')
    job('engine.py check', py, 'scripts/engine.py', 'check')
    job('engine.py board --check', py, 'scripts/engine.py', 'board', '--check')
    job('evals.py run', py, 'scripts/evals.py', 'run', '--quiet')
    job('evals.py cards --check', py, 'scripts/evals.py', 'cards', '--check')
    job('evals.py lessons --check', py, 'scripts/evals.py', 'lessons', '--check')
    job('learn.py --check-urgent --dry-run', py, 'scripts/learn.py', '--check-urgent', '--dry-run')
    job('learn.py --verify-corrections', py, 'scripts/learn.py', '--verify-corrections')
    job('approve.py check', py, 'scripts/approve.py', 'check')
    job('fix_rounds.py check', py, 'scripts/fix_rounds.py', 'check', '--base', 'HEAD~1')
    job('fix_rounds.py new-areas', py, '-B', 'scripts/fix_rounds.py', 'new-areas', 'HEAD~1')   # ship.sh runs it when ops/fix_areas.yaml differs
    job('commit_for.py (refused)', py, 'scripts/commit_for.py', 'story-editor', 'content/2026-12-12-buffett-real-engine/metadata.json', '-m', 'c9')   # no change: nothing is committed
    job('failfirst.py', py, 'scripts/failfirst.py', '--base', 'HEAD~1')
    job('evidence_lint.py', py, 'scripts/evidence_lint.py')
    job('ids.py check', py, 'scripts/ids.py', 'check', '--base', 'HEAD~1')
    job('pm.py check', py, 'scripts/pm.py', 'check')   # 17 Dec 2026: session.sh start runs it; it must write no tracked file
    job('handoff_check.py', py, 'scripts/handoff_check.py', '--skip', 'clean,pushed')   # 17 Dec 2026: session.sh end runs it; it must write no tracked file
    job('rules.py check', py, 'scripts/rules.py', 'check')
    job('skill_lint.py', py, 'scripts/skill_lint.py')
    job('adapter.py check', py, 'scripts/adapter.py', 'check')
    job('media_prune.py clean (dry run)', py, 'scripts/media_prune.py', 'clean')   # 20 Dec 2026: ship.sh's disk preflight prints its dry run; it must write no tracked file
    jobs.append([(('scripts/ship.sh (to its push)', 'bash', 'scripts/ship.sh', 'c9 scratch', '--no-review-check', 'c9 scratch copy'), {'extra': {'GH': 'true', 'SHIP_REPO': 'o/r', 'SHIP_TEST_CMD': 'true'}})])
    # the repo check's own steps only: its test files are each checked by tests/tree_guard.py as check_repo runs them (22 Dec 2026)
    jobs[-1].append((('tests/check_repo.py --no-tests', py, 'tests/check_repo.py', '--no-tests'), {}))
    workers = max(2, min(4, os.cpu_count() or 2))
    free = queue.Queue()
    for n in range(workers):
        copy = d.with_name(f'{d.name}-{n}'); copies.append(copy)
        shutil.copytree(d, copy, symlinks=True); free.put(copy)
    def work(steps):
        repo = free.get()
        try:
            assert g('reset', '-q', '--hard', base, repo=repo).returncode == 0 and g('clean', '-fdq', repo=repo).returncode == 0, 'a scratch copy could not be put back'
            for cmd, kw in steps: run(repo, *cmd, **kw)
        finally: free.put(repo)
    jobs.sort(key=lambda j: j[0][0][0] not in ('session.sh end', 'scripts/ship.sh (to its push)', 'handoff_check.py'))      # the long ones first
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for f in [pool.submit(work, j) for j in jobs]: f.result()      # an error in a job fails the test
finally:
    for c in [d, *copies]: shutil.rmtree(c, ignore_errors=True)
print('\n'.join(fails) if fails else 'c9 clean-tree test: all good'); sys.exit(1 if fails else 0)
