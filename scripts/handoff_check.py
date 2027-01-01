#!/usr/bin/env python3
"""HANDOFF-READY check (Albert, 17 Dec 2026 21:00 ET): after every task, everything is updated for a new AI, a new Claude user or a new chat.

  python3 scripts/handoff_check.py [--root DIR] [--skip NAME[,NAME]] [--before-push] [--json]

Exit 0 = ready; 1 = at least one check failed (each failure names the file or command to fix). It WRITES NO TRACKED FILE (contract C9):
the bundle is built in a temp folder; every other step only reads. session.sh end runs it (so ship.sh does too); with --before-push
(ship.sh sets SHIP_RUNNING=1) the "pushed" check is skipped because ship pushes right after.

Checks (names for --skip): state, engine, pm, rules, kb (stale rule records, rule search), evals, learn, session, clean, pushed, bundle, docs.
It calls the repo's own tools instead of re-implementing them, and the one record of "what ready means" is this file."""
import sys, os, re, subprocess, tempfile, json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ['README.md', 'AGENTS.md', 'continuity/BOOTSTRAP_PROMPT.md']
# what a newcomer needs, as the text each page must contain (state, engine, project manager, rules, ship, session, this check)
COMMANDS = ['state.py show', 'session.sh start', 'session.sh end', 'engine.py next', 'pm.py report', 'ship.sh', 'rules.py stage', 'handoff_check.py']
ALL = ['state', 'engine', 'pm', 'rules', 'kb', 'evals', 'learn', 'lessons', 'session', 'clean', 'pushed', 'bundle', 'docs']


def sh(root, *cmd, timeout=300):
    try:
        r = subprocess.run(list(cmd), cwd=root, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or '') + (r.stderr or '')
    except subprocess.TimeoutExpired:
        return 124, f'timed out after {timeout}s'
    except OSError as e:
        return 127, str(e)


def tail(out, n=3): return ' | '.join(l.strip() for l in out.strip().splitlines()[-n:])[:300]


def have(root, rel): return (root / rel).is_file()


def branch_of(root):
    rc, out = sh(root, 'git', 'branch', '--show-current')
    return out.strip() if rc == 0 else ''


def c_tool(root, rel, args, okcodes, label, fix):
    if not have(root, rel): return None, f'{rel} is not in this copy (n/a)'
    rc, out = sh(root, sys.executable, str(root / rel), *args)
    return rc in okcodes, (f'{label}: ok' if rc in okcodes else f'{label} failed (exit {rc}): {tail(out)}. Fix: {fix}')


def check_state(root): return c_tool(root, 'scripts/state.py', ['check'], (0,), 'generated state is current', 'python3 scripts/state.py write, then commit')


def check_engine(root):      # exit 3 = every STOP is listed by an open ask: fine; 1 = an UNLISTED STOP; 2 = the engine failed
    return c_tool(root, 'scripts/engine.py', ['check'], (0, 3), 'no unlisted STOP', 'python3 scripts/engine.py check, then list it in ops/asks.yaml (approve.py raise) or fix it')


def check_pm(root, before_push=False):
    """Before a push (ship.sh, after_pass), a stale branch on origin that is NOT the one being shipped is said as a warning with the command that
    records why it waits, not a stop (30 Dec 2026, P128). Every other REAL finding stops, and pm.py check itself still counts it REAL."""
    ok, msg = c_tool(root, 'scripts/pm.py', ['check'], (0,), 'pm.py check has 0 REAL', 'python3 scripts/pm.py check, then route each REAL finding (python3 scripts/pm.py report)')
    if ok is not False or not before_push: return ok, msg
    rc, out = sh(root, sys.executable, str(root / 'scripts/pm.py'), 'check')
    real = re.findall(r'(?m)^REAL ([\w-]+): (.*)$', out); total = re.search(r'(?m)^pm check: (\d+) REAL', out)
    own = f'origin/{branch_of(root)}'
    stale = [re.match(r'(origin/[A-Za-z0-9._/-]+): ', text) for code, text in real if code == 'branch-stale']
    if rc != 1 or not total or int(total.group(1)) != len(real) or not real or len(stale) != len(real) or not all(stale) or own == 'origin/' or any(m.group(1) == own for m in stale): return ok, msg
    lines = []
    for m in stale:
        name = m.group(1); tip = sh(root, 'git', 'rev-parse', '--short=8', name)[1].strip()
        lines.append(f'WARNING stale branch {name}, not the one being shipped (no stop). To keep it on purpose:  echo "{name} {tip} $(TZ=America/New_York date +%F) <why it waits>" >> ops/kept_branches.txt   (or merge or delete it)')
    return True, f'pm.py check: {len(lines)} stale unrelated branch(es)\n' + '\n'.join(lines)


def check_rules(root):
    a = c_tool(root, 'scripts/rules.py', ['check'], (0,), 'CURRENT_RULES.md current', 'python3 scripts/rules.py build')
    if a[0] is not True: return a
    b = c_tool(root, 'scripts/rules.py', ['lint'], (0,), 'rules lint clean (one record per rule)', 'python3 scripts/rules.py lint, then replace the copy with a pointer line (channel/ONE_RECORD.md)')
    return b


def check_kb(root):
    """Rules knowledge base (23 Dec 2026, docs/RULES_KB.md). FAILS on a stale, orphaned or contradicting record and on a retrieval
    test set under its pass mark; rules without an enforcing check are only counted."""
    if not have(root, 'scripts/rules_kb.py'): return None, 'scripts/rules_kb.py is not in this copy (n/a)'
    a = c_tool(root, 'scripts/rules.py', ['meta-check'], (0,), 'rule records match their pages', 'python3 scripts/rules.py meta-check, then confirm or delete each record')
    if a[0] is not True: return a
    if have(root, 'rules/retrieval_eval.json'):
        b = c_tool(root, 'scripts/rules.py', ['eval'], (0,), 'rule search passes its builder-read sets (not proof for new questions: rules.py eval)', 'python3 scripts/rules.py eval')
        if b[0] is not True: return b
    rc, out = sh(root, sys.executable, str(root / 'scripts/rules.py'), 'coverage', '--json')
    try:
        c = json.loads(out)
        return True, f"rule records and search ok; {c['manual']} of {c['rules']} rules have no enforcing check (python3 scripts/rules.py coverage)"
    except (ValueError, KeyError):
        return False, f'rules coverage did not run (exit {rc}): {tail(out)}'


def check_evals(root):
    for args, what, fix in ((['cards', '--check'], 'lesson cards current', 'python3 scripts/evals.py cards --write'), (['lessons', '--check'], 'lessons index current', 'python3 scripts/evals.py lessons --write')):
        r = c_tool(root, 'scripts/evals.py', args, (0,), what, fix)
        if r[0] is not True: return r
    return True, 'lesson cards and lessons index are current'


def session_file(root):
    b = branch_of(root) or 'default'
    return root / 'sessions' / 'active' / (re.sub(r'[/ ]', '-', b) + '.md')


def check_session(root):
    sf = session_file(root)
    if not sf.is_file(): return False, f'no session file {sf.relative_to(root)}. Fix: python3 scripts/state.py write'
    t = sf.read_text()
    obj = re.search(r'(?m)^Objective:\s*(\S.*)$', t); task = re.search(r'(?m)^Current task:\s*(\S.*)$', t)
    if not obj or not task or '<' in obj.group(1)[:1] or '<' in task.group(1)[:1]:
        return False, f'{sf.relative_to(root)} lacks an "Objective:" or "Current task:" line. Fix: python3 scripts/state.py objective "<objective>" --task "<task>"'
    m = re.search(r'(?ms)^## Next step\s*\n(.*?)(?=^## |\Z)', t)
    body = '\n'.join(l for l in (m.group(1).splitlines() if m else []) if re.search(r'[A-Za-z]', l)).strip()
    fix = 'python3 scripts/state.py next "<the exact command>" (or objective ... --next), e.g. bash scripts/ship.sh "<title>"'
    # the hand-kept notes carry their own "Next step:" line; a <placeholder> in either place fails (17 Dec 2026, cold-start review: the generated part alone is always "state.py show")
    nm = re.search(r'(?m)^Next step:[ \t]*(.*)$', t.split('## Notes (hand-kept', 1)[1] if '## Notes (hand-kept' in t else '')
    notes_next = nm.group(1).strip() if nm else None
    ph = re.compile(r'<[^>\n]+>')
    # (19 Dec 2026) a video waiting on Albert: the generated step is "WAIT for Albert: <the ask> ... record his words with approve.py (the form ...)";
    # the angle brackets there are the form his words will take, not a missing command, and waiting for his answer IS the exact next step
    waiting = re.search(r'(?m)^Status:\s*waiting\b', t) and re.match(r'-?\s*WAIT\b', body)
    if len(body) < 8 or (ph.search(body) and not waiting): return False, f'{sf.relative_to(root)} has no exact "## Next step" (now: {body[:60]!r}). Fix: {fix}'
    if notes_next is not None and (not notes_next or ph.search(notes_next)): return False, f'{sf.relative_to(root)}: the notes "Next step:" line is a placeholder or empty ({notes_next[:50]!r}). Fix: {fix}'
    steps = [re.sub(r'^[-*]\s*', '', l.strip()) for l in body.splitlines()]
    if all(re.fullmatch(r'(python3? )?scripts/state\.py show', s) for s in steps) and not (notes_next and not re.fullmatch(r'(python3? )?scripts/state\.py show', notes_next)):
        return False, f'{sf.relative_to(root)}: the only next step is the generic "python3 scripts/state.py show", which tells a newcomer nothing about THIS work. Fix: {fix}'
    return True, f'session file has an objective, a task and a next step ({(notes_next or body.splitlines()[0])[:60]})'


def check_learn(root):
    """No unprocessed retro and no file learn.py would change (cold-start review, 17 Dec 2026): a ship must not leave lessons unfiled. Reads only (learn.py --dry-run)."""
    if not have(root, 'scripts/learn.py'): return None, 'scripts/learn.py is not in this copy (n/a)'
    rc, out = sh(root, sys.executable, str(root / 'scripts/learn.py'), '--dry-run')
    m = re.search(r'learn: (\d+) new retro\(s\).*changed: (.*)$', out, re.M)
    if rc not in (0, 3) or not m: return False, f'learn.py --dry-run failed (exit {rc}): {tail(out)}. Fix: python3 scripts/learn.py'
    n = int(m.group(1)); changed = [c.strip() for c in m.group(2).split(',') if c.strip() and c.strip() != 'nothing']
    real = [c for c in changed if c not in ('learning/QUEUE.md', 'learning/REPORT.md')]      # the two git-ignored reports carry the day's date: they alone are not unfiled lessons
    if n or real: return False, f'learn.py has unprocessed work: {n} new retro(s), would change {", ".join(real) or "the learning reports"}. Fix: python3 scripts/learn.py, then commit learning/processed.txt and memory/MEMORY.md'
    return True, 'every retro is processed; learn.py would change no tracked file'


def check_lessons(root):
    """Every lesson filed on this branch is held by a check, a test or a page, or is called a one-off with the reason (scripts/kb.py; Albert, 31 Dec 2026: "as we go along")."""
    if not have(root, 'scripts/kb.py'): return None, 'scripts/kb.py is not in this copy (n/a)'
    rc, out = sh(root, sys.executable, str(root / 'scripts/kb.py'), 'open', '--here')
    if rc == 0: return True, 'no lesson of this branch is open'
    if rc != 1: return False, f'kb.py open failed (exit {rc}): {tail(out)}'
    return False, f'lessons nothing holds yet: {tail(out, 4)}. For each: python3 scripts/kb.py lock <id> --by "<check, test or page>", or --once "<why it cannot come back>"'


def check_clean(root):
    rc, out = sh(root, 'git', 'status', '--porcelain', '--', '.', ':!sessions/ledger', ':!sessions/logs')
    if rc != 0: return False, f'git status failed: {tail(out)}'
    if out.strip(): return False, 'uncommitted work: ' + ' '.join(l.strip() for l in out.strip().splitlines()[:6]) + '. Fix: commit it (bash scripts/ship.sh "<title>")'
    return True, 'nothing uncommitted'


def check_pushed(root):
    rc, out = sh(root, 'git', 'remote')
    if rc != 0 or not out.strip(): return None, 'no git remote in this copy (n/a)'
    b = branch_of(root)
    if not b: return False, 'detached HEAD: check out a branch, then push it'
    rc, up = sh(root, 'git', 'rev-parse', '--verify', '-q', f'{b}@{{u}}')
    head = sh(root, 'git', 'rev-parse', 'HEAD')[1].strip()
    if rc == 0 and up.strip() == head: return True, f'branch {b} is pushed (HEAD equals its upstream)'
    # (18 Dec 2026) a branch pushed without an upstream (a worktree, or `git push origin <b>`) is still pushed: ask the remote itself
    rc2, ls = sh(root, 'git', 'ls-remote', 'origin', f'refs/heads/{b}')      # the exact ref (a bare name would also match refs/heads/x/<b>)
    if rc2 == 0 and any(l.split()[:2] == [head, f'refs/heads/{b}'] for l in ls.splitlines() if l.strip()): return True, f'branch {b} is pushed (origin has HEAD; no upstream set)'
    for ref in ('origin/main', 'origin/master'):
        if sh(root, 'git', 'rev-parse', '--verify', '-q', ref)[0] == 0 and sh(root, 'git', 'merge-base', '--is-ancestor', 'HEAD', ref)[0] == 0:
            return True, f'HEAD is already in {ref} (merged)'
    return False, f'branch {b} is not pushed and not merged. Fix: bash scripts/ship.sh "<title>" (or git push -u origin {b})'


def check_bundle(root):
    if not have(root, 'scripts/state.py') or not have(root, 'scripts/handoff.sh'): return None, 'no bundle tool in this copy (n/a)'
    d = tempfile.mkdtemp(prefix='handoff_check_')
    try:
        out = pathlib.Path(d) / 'B.md'
        rc, msg = sh(root, sys.executable, str(root / 'scripts/state.py'), 'bundle', '--out', str(out))
        if rc != 0 or not out.is_file(): return False, f'the handoff bundle did not build (exit {rc}): {tail(msg)}. Fix: bash scripts/handoff.sh (it names the source file holding a key-shaped string)'
        last = out.read_text().rstrip().splitlines()[-1]
        m = re.match(r'END OF BUNDLE \((\d+) words', last)
        if not m: return False, f'the bundle does not end with "END OF BUNDLE (N words": {last[:80]!r}'
        return True, f'bundle builds and ends complete ({m.group(1)} words)'
    finally: shutil.rmtree(d, ignore_errors=True)


def check_docs(root):
    missing = []
    for rel in DOCS:
        p = root / rel
        if not p.is_file(): missing.append(f'{rel} (file missing)'); continue
        t = p.read_text()
        miss = [c for c in COMMANDS if c not in t]
        if miss: missing.append(f'{rel} lacks: ' + ', '.join(miss))
    if missing: return False, 'newcomer pages do not name every command: ' + '; '.join(missing) + '. Fix: add the command to each page (README quick start, AGENTS.md, continuity/BOOTSTRAP_PROMPT.md)'
    return True, f'README.md, AGENTS.md and BOOTSTRAP_PROMPT.md name all {len(COMMANDS)} commands a newcomer needs'


FUNCS = dict(state=check_state, engine=check_engine, pm=check_pm, rules=check_rules, kb=check_kb, evals=check_evals, learn=check_learn, lessons=check_lessons, session=check_session,
             clean=check_clean, pushed=check_pushed, bundle=check_bundle, docs=check_docs)


def run(root, skip=(), before_push=False):
    res = []
    for name in ALL:
        if name in skip or (name == 'pushed' and before_push):
            res.append((name, None, 'skipped' + (' (ship.sh pushes next)' if name == 'pushed' and before_push else ''))); continue
        ok, msg = check_pm(root, before_push) if name == 'pm' else FUNCS[name](root); res.append((name, ok, msg))
    return res


def main(argv):
    root = ROOT; skip = []; before = os.environ.get('SHIP_RUNNING') == '1'
    a = list(argv)
    while a:
        x = a.pop(0)
        if x == '--root': root = pathlib.Path(a.pop(0)).resolve()
        elif x == '--skip': skip += a.pop(0).split(',')
        elif x == '--before-push': before = True
        elif x == '--json': pass
        else: print(__doc__); return 2
    res = run(root, skip, before)
    if '--json' in argv: print(json.dumps([dict(check=n, ok=o, message=m) for n, o, m in res]))
    else:
        print('HANDOFF-READY check (every task ends ready for a new AI, user or chat):')
        for n, o, m in res: print(f"  {'ok  ' if o else ('--  ' if o is None else 'FAIL')} {n}: {m}")
    bad = [n for n, o, _ in res if o is False]
    if not bad:
        if '--json' not in argv: print('HANDOFF-READY.')
        return 0
    if '--json' not in argv: print(f'NOT handoff-ready: {len(bad)} failing ({", ".join(bad)}).', file=sys.stderr)
    return 1


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
