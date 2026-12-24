#!/usr/bin/env python3
"""Merge main into this branch without hand work (Albert, 23 Dec 2026: 2 to 6 hours a ship is "totally unacceptable"). Run: bash scripts/merge_main.sh

  1. git fetch origin main, then merge it (no commit yet).
  2. Line files both sides add to (ops/fix_rounds.csv, ops/review_debt.csv, sessions/costs.csv, evals/gate_log.csv, memory/ARCHIVE.md, memory/DECISIONS.md):
     main's lines first, then the lines this branch added. A branch that removed or changed an old line is left for you.
  3. Generated pages in conflict (content/BOARD.md, channel/CURRENT_RULES.md, the lessons index and cards, the Now block of STATE.md): main's copy, then
     rebuilt by their generators. learn.py runs, and memory/MEMORY.md loses the dated lines a union merge brought back or doubled.
  4. Commit. Anything else in conflict is listed and left to you: fix, git add, then  bash scripts/merge_main.sh --continue

  --from REF --train   (scripts/ship_train.sh) merge a reviewed branch into a train instead: the train's lines first, no retro or state handling.
A retro that covered the work before the merge still covers it after a merge that needed no hand work (learning/carried/<branch>.txt).
GitHub's own merge ignores merge=union, so the merge commit is made here, where there is nothing left for GitHub to resolve."""
import argparse, collections, fnmatch, json, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import agents

# the repository this is RUN in (as git itself does), so scripts/ship_train.sh can use this copy on its scratch worktree
ROOT = pathlib.Path(subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip() or '.').resolve()

LINE_FILES = agents.MERGE_LINES
GENERATED = ('content/BOARD.md', 'channel/CURRENT_RULES.md', 'evals/LESSONS_INDEX.md', 'learning/agents/*.md', 'sessions/active/*')
STATE_PAGES = 'projects/*/STATE.md'
# the only new files the generators make (this branch's own session pages are added to these in finish); any other new file is somebody else's
MADE = ('content/BOARD.md', 'channel/CURRENT_RULES.md', 'evals/LESSONS_INDEX.md', 'evals/INBOX.md', 'learning/agents/*.md', 'learning/processed.txt',
        'learning/QUEUE.md', 'learning/REPORT.md', 'learning/external-skills/*.md', '.claude/skills/BACKLOG.md', '.claude/skills/*/LEARNINGS.md', 'memory/ARCHIVE.md')
NOW = ('<!-- NOW:BEGIN', '<!-- NOW:END -->')
TRAILER = 'Co-Authored-By: Claude <noreply@anthropic.com>'


class Stop(Exception):
    pass


def run(*a, check=True, **kw):
    r = subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, **kw)
    if check and r.returncode: raise Stop(f'{" ".join(a[:4])} failed: {(r.stderr or r.stdout).strip()[-400:]}')
    return r


def git(*a, **kw): return run('git', '-c', 'core.quotepath=off', *a, **kw)
def out(*a): return git(*a).stdout.strip()
def has(ref): return git('rev-parse', '-q', '--verify', ref, check=False).returncode == 0
def text(rev, path):
    r = git('show', f'{rev}:{path}', check=False)
    return r.stdout if r.returncode == 0 else None
def unmerged(): return [f for f in out('diff', '--name-only', '--diff-filter=U').split('\n') if f]
def untracked(): return set(f for f in out('ls-files', '-o', '--exclude-standard').split('\n') if f)
def note_path(): return ROOT / out('rev-parse', '--git-path', 'merge_main_untracked')      # what was lying here before the merge
def main_first(lines, path):
    f = ROOT / path
    return f.exists() and f.read_text().splitlines()[:len(lines)] == lines


def slug():
    return (out('branch', '--show-current') or 'default').replace('/', '-').replace(' ', '-')


def settle_lines(path, base, first, other):
    """Write FIRST's lines + OTHER's added lines and stage it -> False when a side removed or changed an old line (left as git made it)."""
    b, f, o = (text(r, path) for r in (base, first, other))
    if f is None or o is None: return True      # only one side has the file: git's own result stands
    b = (b or '').splitlines()
    want = agents.union_lines(f.splitlines(), b, o.splitlines())
    if want is None or agents.union_lines(o.splitlines(), b, f.splitlines()) is None: return False
    (ROOT / path).write_text('\n'.join(want) + '\n' if want else '')
    git('add', '--', path)
    return True


def without_now(t):
    i, j = t.find(NOW[0]), t.find(NOW[1])
    return (t[:i] + '<NOW>' + t[j + len(NOW[1]):], t[i:j + len(NOW[1])]) if i >= 0 and j > i else (t, None)


def settle_state_page(path, base, first, other):
    """The hand text under STATE.md's generated Now block is merged; the block itself is rebuilt by state.py afterwards."""
    parts = [text(r, path) for r in (first, base, other)]
    if any(p is None for p in parts): return
    block = without_now(parts[0])[1]
    with tempfile.TemporaryDirectory() as d:
        names = []
        for i, p in enumerate(parts):
            n = pathlib.Path(d) / str(i); n.write_text(without_now(p)[0]); names.append(str(n))
        r = subprocess.run(['git', 'merge-file', '-p', *names], capture_output=True, text=True)
    if r.returncode == 0:
        (ROOT / path).write_text(r.stdout.replace('<NOW>', block or ''))
        git('add', '--', path)


def settle(base, first, other):
    """-> the files whose history a side rewrote (left as they are, for a human)."""
    bad = []
    mine = set(out('diff', '--name-only', '--no-renames', base, 'HEAD').split('\n'))
    theirs = set(out('diff', '--name-only', '--no-renames', base, 'MERGE_HEAD').split('\n'))
    for f in LINE_FILES:
        if f in mine and f in theirs and not settle_lines(f, base, first, other): bad.append(f)
    own = f'sessions/active/{slug()}'
    for f in unmerged():
        if any(fnmatch.fnmatch(f, p) for p in GENERATED):
            side = 'HEAD' if f.startswith(own + '.') else first      # this branch's own session page stays its own
            git('checkout', side, '--', f) if text(side, f) is not None else git('rm', '-qf', '--', f)
        elif fnmatch.fnmatch(f, STATE_PAGES): settle_state_page(f, base, first, other)
    return bad


def check_lines(first, other, dropped_ok=False):
    """Before a merge is committed by --continue: every line file both sides added to starts with main's lines. One that git left in its own order
    (the run was cut off before settling, or someone began with a plain git merge) is settled now; a rewritten one stops."""
    base = out('merge-base', 'HEAD', 'MERGE_HEAD')
    bad, gone = [], []
    for f in LINE_FILES:
        want = text(first, f)
        if want is None or text(other, f) is None or text(base, f) == text('HEAD', f) or text(base, f) == text('MERGE_HEAD', f): continue
        if not main_first(want.splitlines(), f) and not settle_lines(f, base, first, other): bad.append(f); continue
        added = collections.Counter(text(other, f).splitlines()) - collections.Counter((text(base, f) or '').splitlines())
        gone += [f'{f}: {l[:160]}' for l in added - collections.Counter((ROOT / f).read_text().splitlines())]
    if bad: raise Stop('these line files only grow and a side removed or changed an old line: ' + ', '.join(bad)
                       + f'\nWrite each as all of {first}\'s lines, then the branch\'s own; git add; then  bash scripts/merge_main.sh --continue')
    if gone and not dropped_ok: raise Stop('lines this branch added are missing from the resolved files:\n  ' + '\n  '.join(gone)
                       + '\nPut them back at the end and run --continue again; only if each one is meant to go:  --continue --dropped-ok')


def repair(ref):
    """The branch already holds REF, but a merge committed by hand or by a cut-off run may have left the lines in git's order: put them right."""
    fixed = []
    for f in LINE_FILES:
        want, have = text(ref, f), text('HEAD', f)
        if want is None or have is None: continue
        want, have = want.splitlines(), have.splitlines()
        if have[:len(want)] == want: continue
        need = collections.Counter(want)
        if need - collections.Counter(have): raise Stop(f'{f}: lines that are on main are gone or changed here; these files only grow. Put them back by hand.')
        own = []
        for l in have:
            if need[l]: need[l] -= 1
            else: own.append(l)
        (ROOT / f).write_text('\n'.join(want + own) + '\n'); git('add', '--', f); fixed.append(f)
    if fixed:
        git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', "merge_main.sh: main's lines first again", '-m', TRAILER)
        print(f'merge_main: repaired the order of {", ".join(fixed)} (main\'s lines first) and committed it')
    return fixed


def clean_memory():
    """The MEMORY guard (tests/check_repo.py): no dated line that is already in ARCHIVE.md, and none twice. -> how many were dropped."""
    mem, arch = ROOT / 'memory/MEMORY.md', ROOT / 'memory/ARCHIVE.md'
    if not mem.exists(): return 0
    gone = set(arch.read_text().splitlines()) if arch.exists() else set()
    keep, seen, n = [], set(), 0
    for l in mem.read_text().split('\n'):
        if l.startswith('- 20') and (l in gone or l in seen): n += 1; continue
        seen.add(l); keep.append(l)
    if n: mem.write_text('\n'.join(keep))
    return n


def regenerate(train):
    """The generators, in the order scripts/ship.sh's prepare runs them; learn.py first. A generator that is not in this copy is skipped."""
    cmds = [['learn.py'], ['evals.py', 'lessons', '--write'], ['evals.py', 'cards', '--write'], ['rules.py', 'build'],
            ['engine.py', 'board', '--write'] if train else ['state.py', 'write']]
    dropped = clean_memory()      # before learn.py, which would archive a brought-back line a second time
    for c in cmds:
        if (ROOT / 'scripts' / c[0]).exists():
            try: run(sys.executable, f'scripts/{c[0]}', *c[1:])
            except Stop as e: raise Stop(f'{e}\nThe merge is still open: fix it, then  bash scripts/merge_main.sh --continue')
    dropped += clean_memory()
    if dropped: print(f'merge_main: dropped {dropped} MEMORY.md line(s) that were archived or doubled')


def fingerprint():
    if not (ROOT / 'scripts/fingerprint.sh').exists(): return ''
    return run('bash', 'scripts/fingerprint.sh', str(ROOT)).stdout.strip()


def retro_covering(fp):
    """-> the newest retro's fingerprint when it covers the work FP (directly or carried over an earlier merge), else ''."""
    f = ROOT / f'learning/retros/{slug()}.jsonl'
    try: r = json.loads(f.read_text().splitlines()[-1]).get('fingerprint', '')
    except (OSError, IndexError, ValueError): return ''
    c = ROOT / f'learning/carried/{slug()}.txt'
    return r if r and (r == fp or (c.exists() and f'{r} {fp}' in c.read_text().splitlines())) else ''


def left_marks():
    """-> the files this commit touches that still hold a conflict mark neither side had (.md and .yaml too: nothing else reads those)."""
    def marks(where, f):
        r = git('grep', *(['--cached'] if not where else []), '-I', '-h', '-E', r'^(<{7}|>{7}|\|{7})( |$)', *([where] if where else []), '--', f, check=False)
        return collections.Counter(r.stdout.splitlines())
    return [f for f in out('diff', '--cached', '--name-only', '--diff-filter=d', 'HEAD').split('\n') if f and marks('', f) - (marks('HEAD', f) | marks('MERGE_HEAD', f))]


def finish(ref, train, carried):
    try: before = set(json.loads(note_path().read_text()))
    except (OSError, ValueError): before = untracked()
    regenerate(train)
    git('add', '-u')
    made = MADE + (f'sessions/active/{slug()}.md', f'sessions/active/{slug()}.state.json')
    new = sorted(untracked() - before)      # a file someone made while the conflict was open is not ours either: named, never added
    for f in new:
        if any(fnmatch.fnmatch(f, p) for p in made): git('add', '--', f)
    left = [f for f in new if not any(fnmatch.fnmatch(f, p) for p in made)]
    if left: print('merge_main: left untracked (git add it yourself if it belongs to this branch): ' + ', '.join(left))
    if carried:
        fp = fingerprint()
        if fp and fp != carried:
            c = ROOT / f'learning/carried/{slug()}.txt'; c.parent.mkdir(parents=True, exist_ok=True)
            with c.open('a') as fh: fh.write(f'{carried} {fp}\n')
            git('add', '--', str(c.relative_to(ROOT)))
    bad = left_marks()
    if bad: raise Stop('conflict marks are still in: ' + ', '.join(bad) + '\nSettle them, git add them, then  bash scripts/merge_main.sh --continue')
    msg = f'Merge {ref} into {out("branch", "--show-current")} (merge_main.sh)'
    r = git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', msg, '-m', TRAILER, check=False)
    if r.returncode: raise Stop(f'the merge could not be committed (the merge is left staged):\n{(r.stdout + r.stderr).strip()[-900:]}\nFix it, then  bash scripts/merge_main.sh --continue')
    note_path().unlink(missing_ok=True)
    print(f'merge_main: done, {out("rev-parse", "--short", "HEAD")}: {msg}')


def merge(ref, train):
    branch = out('branch', '--show-current')
    if not branch or branch in ('main', 'master'): raise Stop(f'you are on {branch or "no branch"}: switch to the branch that takes main in')
    if has('MERGE_HEAD'): raise Stop('a merge is already in progress: finish it (--continue) or  git merge --abort')
    if out('status', '--porcelain', '--untracked-files=no'): raise Stop('uncommitted changes to tracked files: commit them first (git status)')
    for shadow in ('refs/heads/origin/main', 'refs/tags/origin/main'):
        if has(shadow): raise Stop(f'a local ref named origin/main exists ({shadow}) and git would read it instead of the remote\'s main: delete it (git update-ref -d {shadow})')
    if ref == 'origin/main':      # by full name: a clone whose fetch settings leave main out would otherwise keep an old origin/main without a word
        if git('fetch', '-q', 'origin', '+refs/heads/main:refs/remotes/origin/main', check=False).returncode: raise Stop('git fetch origin main failed: nothing was merged')
        there = out('ls-remote', 'origin', 'refs/heads/main').split()
        if not there or git('merge-base', '--is-ancestor', there[0], ref, check=False).returncode: raise Stop('origin/main here is behind the remote after the fetch: nothing was merged')
    if git('merge-base', '--is-ancestor', ref, 'HEAD', check=False).returncode == 0:
        if train or not repair(ref): print(f'merge_main: {branch} already holds {ref}: nothing to do')
        return
    carried = '' if train else retro_covering(fingerprint())
    base = out('merge-base', 'HEAD', ref)
    note_path().write_text(json.dumps(sorted(untracked())))
    r = git('merge', '--no-commit', '--no-ff', ref, check=False)
    if not has('MERGE_HEAD'): raise Stop(f'git merge {ref} failed: {(r.stderr or r.stdout).strip()[-400:]}')
    first, other = ('HEAD', 'MERGE_HEAD') if train else ('MERGE_HEAD', 'HEAD')
    bad = settle(base, first, other)
    left = sorted(set(unmerged()) | set(bad))
    if left:
        raise Stop('these need you (everything else is already settled and staged):\n  ' + '\n  '.join(left)
                   + ('\n  (in ' + ', '.join(bad) + ' a side removed or changed an old line: these files only grow)' if bad else '')
                   + '\nResolve them, git add them, then  bash scripts/merge_main.sh --continue   (give up: git merge --abort)')
    finish(ref, train, carried)
    if not train: repair(ref)      # an earlier hand merge may have left a file in git's order that main did not touch this time


def main(argv=None):
    ap = argparse.ArgumentParser(description='merge main into this branch (docs/SHIPPING.md)')
    ap.add_argument('--continue', dest='go_on', action='store_true'); ap.add_argument('--from', dest='ref', default='origin/main')
    ap.add_argument('--train', action='store_true'); ap.add_argument('--dropped-ok', action='store_true')
    a = ap.parse_args(argv)
    try:
        if a.go_on:
            if not has('MERGE_HEAD'): raise Stop('no merge is in progress')
            if unmerged(): raise Stop('still in conflict: ' + ', '.join(unmerged()))
            check_lines(*(('HEAD', 'MERGE_HEAD') if a.train else ('MERGE_HEAD', 'HEAD')), a.dropped_ok)
            finish(a.ref, a.train, '')
            if not a.train: repair(a.ref)
        else: merge(a.ref, a.train)
    except Stop as e:
        print(f'merge_main: STOPPED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
