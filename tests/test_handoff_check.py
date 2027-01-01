"""scripts/handoff_check.py (Albert, 17 Dec 2026 21:00 ET: every task ends ready for a new AI, user or chat). Run: python3 tests/test_handoff_check.py
Each check is shown failing on a broken fixture and passing on a good one; the wiring (session.sh end, ship.sh, C9 list) is read from the files."""
import pathlib, sys, tempfile, subprocess, importlib.util, os
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('hc', ROOT / 'scripts/handoff_check.py'); hc = importlib.util.module_from_spec(spec); spec.loader.exec_module(hc)
fails = []


def ok(c, m):
    if not c: print('FAIL:', m); fails.append(m)


def git(d, *a): return subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True, env={**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'})


def repo(td, branch='feat/x'):
    d = pathlib.Path(td); git(d, 'init', '-q', '-b', branch); (d / 'sessions/active').mkdir(parents=True)
    return d


SESSION = 'Objective: build\nCurrent task: do it\n\n## Next step\n- bash scripts/ship.sh "Title"\n\n## Videos\n\n## Notes (hand-kept; x)\nNext step: bash scripts/ship.sh "Title"\n'
with tempfile.TemporaryDirectory() as td:
    d = repo(td); sf = d / 'sessions/active/feat-x.md'
    ok(hc.check_session(d)[0] is False, 'session: no file fails')
    sf.write_text(SESSION.replace('Objective: build\n', '')); ok(hc.check_session(d)[0] is False, 'session: no Objective fails')
    sf.write_text(SESSION.replace('- bash scripts/ship.sh "Title"', '- <exact command>')); ok(hc.check_session(d)[0] is False, 'session: placeholder next step fails')
    sf.write_text(SESSION.replace('- bash scripts/ship.sh "Title"\n', '')); ok(hc.check_session(d)[0] is False, 'session: empty next step fails')
    sf.write_text(SESSION.replace('Next step: bash scripts/ship.sh "Title"', 'Next step: <the exact next command>')); ok(hc.check_session(d)[0] is False, 'session: a placeholder in the hand-kept notes Next step fails')
    GEN = SESSION.replace('- bash scripts/ship.sh "Title"', '- python3 scripts/state.py show')
    sf.write_text(GEN.replace('Next step: bash scripts/ship.sh "Title"', 'Next step: python3 scripts/state.py show')); ok(hc.check_session(d)[0] is False, 'session: the bare generic state.py show is no next step')
    sf.write_text(GEN.replace('\n## Notes (hand-kept; x)\nNext step: bash scripts/ship.sh "Title"\n', '')); ok(hc.check_session(d)[0] is False, 'session: generic generated step and no notes step fails')
    sf.write_text(GEN); ok(hc.check_session(d)[0] is True, 'session: generic generated step is fine when the notes carry a real one')
    sf.write_text(SESSION); ok(hc.check_session(d)[0] is True, 'session: good file passes')
    W = SESSION.replace('## Next step\n- bash scripts/ship.sh "Title"', 'Status: waiting\n\n## Next step\n- WAIT for Albert: the opening (ask x) When he answers, record his words in the form **Albert (D Mon YYYY):** "<his exact words>"')
    sf.write_text(W); ok(hc.check_session(d)[0] is True, 'session: a video waiting on Albert passes (the <...> is the form of his words, not a missing command)')
    sf.write_text(W.replace('Status: waiting', 'Status: building')); ok(hc.check_session(d)[0] is False, 'session: the same placeholder while building still fails')
    # learn: unprocessed retros or files learn.py would change fail; only the two git-ignored reports (dated) pass; no learn.py is n/a
    ok(hc.check_learn(d)[0] is None, 'learn: no learn.py is n/a')
    (d / 'scripts').mkdir(exist_ok=True)
    for line, want in (('learn: 2 new retro(s) | 0 urgent | DRY RUN changed: memory/MEMORY.md, learning/processed.txt', False), ('learn: 0 new retro(s) | 0 urgent | DRY RUN changed: nothing', True),
                       ('learn: 0 new retro(s) | 0 urgent | DRY RUN changed: learning/QUEUE.md, learning/REPORT.md', True), ('learn: 0 new retro(s) | 0 urgent | DRY RUN changed: memory/MEMORY.md', False)):
        (d / 'scripts/learn.py').write_text(f'print({line!r})\n'); ok(hc.check_learn(d)[0] is want, f'learn: {line[7:60]} -> {want}')
    (d / 'scripts/learn.py').write_text('import sys; sys.exit(1)\n'); ok(hc.check_learn(d)[0] is False, 'learn: a failing learn.py --dry-run fails')
    (d / 'scripts/learn.py').unlink(); (d / 'scripts').rmdir()
    # clean
    git(d, 'add', '-A'); git(d, 'commit', '-qm', 'a'); ok(hc.check_clean(d)[0] is True, 'clean: committed tree passes')
    (d / 'new.txt').write_text('x'); ok(hc.check_clean(d)[0] is False, 'clean: an untracked file fails')
    (d / 'new.txt').unlink(); sf.write_text(SESSION + 'more'); ok(hc.check_clean(d)[0] is False, 'clean: a modified file fails')
    sf.write_text(SESSION)
    # docs
    for rel in hc.DOCS:
        (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(' '.join(hc.COMMANDS))
    ok(hc.check_docs(d)[0] is True, 'docs: all commands named passes')
    (d / 'README.md').write_text(' '.join(c for c in hc.COMMANDS if c != 'pm.py report')); r = hc.check_docs(d)
    ok(r[0] is False and 'README.md lacks: pm.py report' in r[1], f'docs: a missing command is named ({r[1][:80]})')
    (d / 'AGENTS.md').unlink(); ok(hc.check_docs(d)[0] is False, 'docs: a missing page fails')
    # pushed: no remote = n/a; a remote with the branch unpushed fails; pushed passes
    ok(hc.check_pushed(d)[0] is None, 'pushed: no remote is n/a')
    bare = tempfile.mkdtemp(); subprocess.run(['git', 'init', '-q', '--bare', bare], check=True)
    git(d, 'remote', 'add', 'origin', bare); ok(hc.check_pushed(d)[0] is False, 'pushed: unpushed branch fails')
    git(d, 'push', '-q', '-u', 'origin', 'feat/x'); ok(hc.check_pushed(d)[0] is True, 'pushed: pushed branch passes')
    (d / 'k.txt').write_text('1'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'b'); ok(hc.check_pushed(d)[0] is False, 'pushed: a commit after the push fails')
    # bundle: no tool in this copy is n/a; a bundle that does not end complete fails
    ok(hc.check_bundle(d)[0] is None, 'bundle: no tool is n/a')
    (d / 'scripts').mkdir(); (d / 'scripts/handoff.sh').write_text('')
    (d / 'scripts/state.py').write_text("import sys, os\nout=sys.argv[sys.argv.index('--out')+1]\nopen(out,'w').write('text\\nEND OF BUNDLE (3 words, 1 lines). x\\n' if os.path.exists(os.path.join(os.path.dirname(__file__), 'ok')) else 'cut off here\\n')\n")
    ok(hc.check_bundle(d)[0] is False, 'bundle: a bundle with no END line fails')
    (d / 'scripts/ok').write_text(''); ok(hc.check_bundle(d)[0] is True, 'bundle: a complete bundle passes')
    (d / 'scripts/state.py').write_text('import sys; sys.exit(1)\n'); ok(hc.check_bundle(d)[0] is False, 'bundle: a failing build fails')
    # tool exit codes: engine accepts 0 and 3, refuses 1 and 2; pm / state need 0
    for code, want in ((0, True), (3, True), (1, False), (2, False)):
        (d / 'scripts/engine.py').write_text(f'import sys; sys.exit({code})\n'); ok(hc.check_engine(d)[0] is want, f'engine exit {code} -> {want}')
    (d / 'scripts/pm.py').write_text('import sys; sys.exit(1)\n'); ok(hc.check_pm(d)[0] is False, 'pm: exit 1 (a REAL finding) fails')
    (d / 'scripts/state.py').write_text('import sys; sys.exit(1)\n'); ok(hc.check_state(d)[0] is False, 'state: a stale state fails')
    # P128 (30 Dec 2026): before a push, a stale branch that is not the one shipped warns with the command; anything else still stops
    def pm(*lines, n=None):
        (d / 'scripts/pm.py').write_text(f'import sys\nprint({chr(10).join(lines)!r}); print("pm check: {len(lines) if n is None else n} REAL, 0 WARN"); sys.exit(1)\n')
    other = 'REAL branch-stale: origin/tmp/ci-image-build: not merged into main, last commit 9 days ago (merge it, or say why)'
    res = lambda before: {n: (o, m) for n, o, m in hc.run(d, skip=[x for x in hc.ALL if x != 'pm'], before_push=before)}['pm']
    pm(other); o, m = res(True)
    ok(o is True and 'WARNING stale branch origin/tmp/ci-image-build' in m and '>> ops/kept_branches.txt' in m, f'pm: an unrelated stale branch warns before a push ({o} {m[:200]})')
    ok(res(False)[0] is False, 'pm: outside a push the stale branch still fails')
    pm(other.replace('tmp/ci-image-build', 'feat/x')); ok(res(True)[0] is False, 'pm: the branch being shipped, stale, still stops')
    pm(other, 'REAL ask-answered: a1 is answered but open'); ok(res(True)[0] is False, 'pm: another REAL finding still stops')
    pm(other, n=2); ok(res(True)[0] is False, 'pm: a REAL count that does not match the lines still stops')
    # skipping and before-push
    res = dict((n, o) for n, o, _ in hc.run(d, skip=('state', 'engine', 'pm', 'rules', 'evals', 'learn', 'session', 'clean', 'bundle', 'docs'), before_push=True)); ok(res['pushed'] is None, 'before-push skips pushed')

# start only READS (cold-start review, 17 Dec 2026): the start hook never runs learn.py for real, and learn.py's dry run counts only files whose content would differ
ss = (ROOT / '.claude/hooks/session-start.sh').read_text()
ok(all('--dry-run' in l for l in ss.splitlines() if 'learn.py' in l and not l.lstrip().startswith('#') and 'echo' not in l.split('learn.py')[0]), 'session-start.sh runs learn.py only with --dry-run')
ok('read_text() == text' in (ROOT / 'scripts/learn.py').read_text(), 'learn.py write() records a change only when content differs')
ok('learn.py' not in ''.join(l for l in (ROOT / 'scripts/handoff.sh').read_text().splitlines() if 'python3' in l and not l.lstrip().startswith('#')), 'handoff.sh never runs learn.py for real')
# wiring, read from the files (each fails if the wire is cut)
se = (ROOT / 'scripts/session.sh').read_text(); ok('handoff_check.py' in se and 'HANDOFF-READY' in se, 'session.sh end runs handoff_check.py')
sh = (ROOT / 'scripts/ship.sh').read_text(); ok('SHIP_RUNNING=1 bash -c "$SESSION_CMD"' in sh, 'ship.sh tells the session check a ship is running')
ok("'handoff_check.py'" in (ROOT / 'tests/test_c9_clean_tree.py').read_text(), 'the C9 test lists handoff_check.py')
for rel in ('AGENTS.md', 'continuity/PROTOCOL.md', '.claude/agents/showrunner.md', '.claude/agents/archivist.md'):
    ok('handoff_check.py' in (ROOT / rel).read_text(), f'{rel} names the check')
ok('21:00' in (ROOT / 'AGENTS.md').read_text() and 'updated for a new user, a new AI, a new chat session' in (ROOT / 'AGENTS.md').read_text(), "AGENTS.md quotes Albert's 21:00 instruction")
ok(sum(1 for _ in open(ROOT / 'AGENTS.md')) + sum(1 for _ in open(ROOT / '.claude/CLAUDE.md')) < 200, 'AGENTS.md + .claude/CLAUDE.md stay under 200 lines')
print('handoff_check test: all good' if not fails else f'{len(fails)} failure(s)'); sys.exit(1 if fails else 0)
