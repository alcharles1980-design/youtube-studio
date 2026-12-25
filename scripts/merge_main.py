#!/usr/bin/env python3
"""Merge main into this branch without hand work (Albert, 23 Dec 2026: 2 to 6 hours a ship is "totally unacceptable"). Run: bash scripts/merge_main.sh

  1. git fetch origin main (--offline: merge the origin/main this clone already has, and say which). Every id is fixed once, here.
  2. The merge is BUILT in a scratch worktree; your tree is not touched. Every line file the branch changed (ops/fix_rounds.csv, ops/review_debt.csv,
     sessions/costs.csv, evals/gate_log.csv, evals/INBOX.md, memory/ARCHIVE.md, memory/DECISIONS.md) is written as main's lines, then the lines
     the branch added. Every generated page (GENERATED below) is main's copy. MEMORY.md loses the dated lines a union merge brought back or doubled.
  3. The built commit is checked, then ONE step moves the branch: git merge --ff-only. Then the generators run here and their pages are a second commit.
     Killed in between: the branch holds a good merge with old pages; run it again.
  A conflict in anything else, or an old line rewritten by the branch in a line file that main also changed: nothing is changed; merge by hand with git, then
  run --verify.

  --verify [BASE] [TIP]  check the merges of a push against their two parents (also run by .githooks/pre-push). It writes nothing.
  --from REF --train     (scripts/ship_train.sh) merge a reviewed branch into a train: the train's lines first, so later members' lines follow earlier ones.

The merge commit is made with git commit-tree, so no commit hook (and no lease check) runs on it: the check of step 3 takes its place; the push hook
reads it for secrets and runs --verify. GitHub's own merge ignores merge=union, so main is merged here."""
import argparse, collections, fnmatch, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import agents

MAIN = 'refs/remotes/origin/main'      # always in full: a local branch or tag of the short name would be read first
# A line added to .gitleaksignore switches a secret finding off, so it is NOT in agents.MERGE_LINES (both sides changing it needs a new review and a
# builder's lease) and a merge may not hold a line of it that neither side has (NO_NEW_LINES).
NO_NEW_LINES = ('.gitleaksignore',)
LINE_FILES = agents.MERGE_LINES + ('evals/INBOX.md',) + NO_NEW_LINES
# THE list of generated pages: the merge commit carries main's copy (projects/*/STATE.md: main's Now block, the hand text under it merged)
GENERATED = ('content/BOARD.md', 'channel/CURRENT_RULES.md', 'evals/LESSONS_INDEX.md', 'learning/agents/*.md', 'learning/QUEUE.md',
             'learning/REPORT.md', 'sessions/active/*', 'projects/*/STATE.md')
# record pages the generators also write; with GENERATED, all that the second commit may carry
APPENDED = ('evals/INBOX.md', 'learning/processed.txt', 'learning/external-skills/*.md', '.claude/skills/BACKLOG.md', '.claude/skills/*/LEARNINGS.md',
            'memory/MEMORY.md', 'memory/ARCHIVE.md', 'learning/carried/*.txt')
STATE_PAGES = 'projects/*/STATE.md'
NOW = (b'<!-- NOW:BEGIN', b'<!-- NOW:END -->')
MARK = re.compile(rb'^(<{7}|>{7}|\|{7})( |\r?$)')
TRAILER = 'Co-Authored-By: Claude <noreply@anthropic.com>'
ME = ('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com')
GIT_SECONDS, NET_SECONDS, GEN_SECONDS = 120, 60, 600


class Stop(Exception):
    pass


def matches(f, pats): return any(fnmatch.fnmatch(f, p) for p in pats)


def said(x, keep=2000):
    """What a failed program printed, short enough to read. Both ENDS are kept: the start names the file or ref at fault, the end names what to do
    (a tail alone cut off the refused file's name, 24 Dec 2026)."""
    x = (x.decode(errors='replace') if isinstance(x, bytes) else x).strip()
    return x if len(x) <= keep else f'{x[:keep // 2]}\n[... {len(x) - keep} characters left out ...]\n{x[-(keep // 2):]}'


def raw(cwd, *a, check=True, seconds=GIT_SECONDS):
    """git in CWD -> CompletedProcess of bytes. A timeout, and with CHECK a non-zero exit, is a Stop: nothing is read from a failed call."""
    try: r = subprocess.run(['git', '--no-replace-objects', '-c', 'core.quotepath=off', *a], cwd=cwd, capture_output=True, timeout=seconds)
    except subprocess.TimeoutExpired: raise Stop(f'git {" ".join(a[:3])} took more than {seconds} s')
    if check and r.returncode: raise Stop(f'git {" ".join(a[:4])} failed: {said(r.stderr or r.stdout)}')
    return r


def out(cwd, *a, **kw): return raw(cwd, *a, **kw).stdout.decode('utf-8', 'surrogateescape').strip()
def names(cwd, *a): return [f for f in out(cwd, *a, '-z').split('\0') if f]
def changed(cwd, a, b): return set(names(cwd, 'diff', '--name-only', '--no-renames', '--ignore-submodules=none', a, b))
def dirty(cwd): return sorted(set(names(cwd, 'diff', '--name-only', '--no-renames', 'HEAD')))
def untracked(cwd): return set(names(cwd, 'ls-files', '-o', '--exclude-standard'))
def unmerged(cwd): return names(cwd, 'diff', '--name-only', '--diff-filter=U')
def ancestor(cwd, a, b):
    r = raw(cwd, 'merge-base', '--is-ancestor', a, b, check=False)
    if r.returncode not in (0, 1): raise Stop(f'git merge-base failed: {said(r.stderr)}')
    return r.returncode == 0


def blob(cwd, rev, path):
    """-> the bytes of PATH at REV, or None when REV does not have it. A failed git call is a Stop, never an empty page."""
    e = out(cwd, 'ls-tree', '-z', '--full-tree', rev, '--', path)
    if not e: return None
    return raw(cwd, 'cat-file', 'blob', e.split('\t', 1)[0].split()[2]).stdout


def split(data):
    """The lines as bytes; a last line with no newline is a line like any other."""
    l = (data or b'').split(b'\n')
    if l[-1] == b'': l.pop()
    return l


def bases_of(cwd, a, b):
    r = raw(cwd, 'merge-base', '--all', a, b, check=False)
    found = r.stdout.decode().split()
    if r.returncode or not found:
        raise Stop(f'git finds no common commit of {a[:8]} and {b[:8]} (this clone may be shallow): run  git fetch --unshallow origin  (or --deepen=500), then again')
    return found


# ---- checking a finished merge ----
def check_merge(cwd, m, parents, tip):
    """-> what merge M lost and TIP does not have back: lines of a parent in a line file, and conflict marks. Parents only, no branch names."""
    if len(parents) != 2: return [f'{m[:8]} merges {len(parents)} commits: merge one branch at a time (take this one back first, while it is not pushed and is your newest commit: git reset --keep {parents[0][:12]})']
    bases, bad = bases_of(cwd, *parents), []
    for f in LINE_FILES:
        shown = {}
        def count(rev):      # an inbox row is the same row under another number (two branches take the same ids and one renumbers)
            seen = collections.Counter()
            for l in split(blob(cwd, rev, f)):
                k = re.sub(rb'^\| i\d+ \|', b'| i# |', l) if f == 'evals/INBOX.md' else l
                seen[k] += 1; shown.setdefault(k, l)
            return seen
        have, a, c, now = (count(r) for r in (m, *parents, tip))
        if f in NO_NEW_LINES:
            new = have - (a | c)      # gone again in a later commit up to the tip repairs it; adding it there is then an ordinary, reviewed commit
            if new and all(new & (count(x) - (a | c)) for x in [tip, *out(cwd, 'rev-list', f'{m}..{tip}', '--', f).split()]):
                bad.append(f'{f}: merge {m[:8]} adds a line that neither side has. Take it out in a commit of its own, then add it in the next one if it is meant: {shown[next(iter(new))][:150].decode(errors="replace")}')
        base = collections.Counter()
        for b in bases: base |= count(b)
        for l in set(a) | set(c):
            # a line a side added must stay (the more often of the two); a line a side removed on purpose stays removed
            need = max(a[l], c[l]) if min(a[l], c[l]) >= base[l] else min(a[l], c[l])
            if have[l] < need and now[l] < need: bad.append(f'{f}: merge {m[:8]} dropped this line of one of its sides: {shown[l][:150].decode(errors="replace")}')
    # everything else: the merge is what git itself makes of its two parents. A file git could not merge is the hand's to settle (the review's job)
    r = raw(cwd, 'merge-tree', '--write-tree', '--name-only', '-z', '--no-messages', *parents, check=False)
    if r.returncode not in (0, 1): raise Stop(f'git merge-tree failed on {m[:8]}: {said(r.stderr)}')
    auto, *stuck = [x for x in r.stdout.decode('utf-8', 'surrogateescape').split('\0') if x]
    mode = lambda rev, f: out(cwd, 'ls-tree', '--full-tree', rev, '--', f).split(' ')[0]
    for f in sorted(changed(cwd, auto, m) - set(stuck)):
        if matches(f, LINE_FILES + GENERATED + APPENDED):      # their text may differ from git's own result; their mode and type may not
            if mode(m, f) not in ('', '100644', *(mode(p, f) for p in parents)) and mode(tip, f) == mode(m, f):      # a plain new page is fine
                bad.append(f'{f}: merge {m[:8]} gives it a mode or type that neither side has')
            continue
        entry = lambda rev: out(cwd, 'ls-tree', '--full-tree', rev, '--', f).split('\t')[0]
        want = entry(auto)      # repaired: some later commit up to the tip holds git's own result of that file again
        if any(entry(c) == want for c in [tip, *out(cwd, 'rev-list', f'{m}..{tip}', '--', f).split()]): continue
        back = f'git checkout {auto[:12]} -- {f}' if want else f'git rm {f}'
        bad.append(f"{f}: merge {m[:8]} holds a change that is on neither side, or drops one side's change. Put git's own result back in a commit of its own ({back}) and then make your edit in the next one. That command overwrites the file, later and uncommitted edits of it included: save those first")
    def marks(rev, f):
        data = blob(cwd, rev, f) or b''
        return collections.Counter() if b'\0' in data else collections.Counter(x for x in split(data) if MARK.match(x))
    for f in sorted(changed(cwd, parents[0], m) & changed(cwd, parents[1], m)):
        if marks(tip, f) - (marks(parents[0], f) | marks(parents[1], f)): bad.append(f'{f}: conflict marks left in it (merge {m[:8]})')
    return bad


def verify(cwd, base, tip):
    """Every merge commit in BASE..TIP that is not on main ('' as BASE: all of TIP that is not on main) -> (how many, the problems)."""
    tip = out(cwd, 'rev-parse', '--verify', tip + '^{commit}')
    has = raw(cwd, 'rev-parse', '-q', '--verify', MAIN + '^{commit}', check=False).returncode      # 1 = there is no origin/main; anything else failed
    if has not in (0, 1): raise Stop(f'git cannot read {MAIN}, so nothing was checked')
    skip = ([base] if base else []) + ([MAIN] if has == 0 else [])
    f = pathlib.Path(cwd) / out(cwd, 'rev-parse', '--git-path', 'shallow')
    if f.is_file():
        cut = set(f.read_text().split()) & set(out(cwd, 'rev-list', tip, '--not', *skip).split())
        if cut: raise Stop(f'this clone is shallow and {sorted(cut)[0][:8]} has its parents cut off, so its merge cannot be read: run  git fetch --unshallow origin')
    found = [l.split() for l in out(cwd, 'rev-list', '--parents', '--min-parents=2', tip, '--not', *skip).split('\n') if l]
    return len(found), [p for row in found for p in check_merge(cwd, row[0], row[1:], tip)]


# ---- building the merge ----
def without_now(t):
    i, j = t.find(NOW[0]), t.find(NOW[1])
    return (t[:i] + b'<NOW>' + t[j + len(NOW[1]):], t[i:j + len(NOW[1])]) if i >= 0 and j > i else (t, None)


def write(wt, f, data):
    p = wt / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
    raw(wt, 'add', '-f', '--', f)


def settle_state_page(wt, f, base, first, other):
    """The hand text under STATE.md's generated Now block is merged; the block is FIRST's and is rebuilt afterwards."""
    parts = [blob(wt, r, f) for r in (first, base, other)]
    if any(p is None for p in parts): return
    block = without_now(parts[0])[1]
    with tempfile.TemporaryDirectory() as d:
        files = []
        for i, p in enumerate(parts):
            n = pathlib.Path(d) / str(i); n.write_bytes(without_now(p)[0]); files.append(str(n))
        r = raw(wt, 'merge-file', '-p', *files, check=False)
    if r.returncode == 0: write(wt, f, r.stdout.replace(b'<NOW>', block or b''))


def clean_memory(tree):
    """The MEMORY guard (tests/check_repo.py): no dated line that is already in ARCHIVE.md, and none twice. -> how many were dropped."""
    mem, arch = tree / 'memory/MEMORY.md', tree / 'memory/ARCHIVE.md'
    if not mem.exists(): return 0
    gone = set(split(arch.read_bytes())) if arch.exists() else set()
    keep, seen, n = [], set(), 0
    for l in mem.read_bytes().split(b'\n'):
        if l.startswith(b'- 20') and (l in gone or l in seen): n += 1; continue
        seen.add(l); keep.append(l)
    if n: mem.write_bytes(b'\n'.join(keep))
    return n


def build(wt, p, t, base, branch, train):
    """Resolve the merge of T into the scratch worktree WT (at P) -> the files left for a human."""
    first, other = (p, t) if train else (t, p)      # FIRST's lines come first and its generated pages are taken
    theirs, bad = changed(wt, base, other), []
    for f in LINE_FILES:
        if f not in theirs: continue
        b, x, y = (blob(wt, r, f) for r in (base, first, other))
        if x is None or y is None or x == b: continue      # one side only: git's own result stands
        for v in (b, x, y):
            if v and b'\r' in v: raise Stop(f'{f} has CR line endings: nothing was merged; save it with plain line endings and commit that first')
        want = agents.union_lines(split(x), split(b), split(y))
        if want is None: bad.append(f); continue
        write(wt, f, b''.join(l + b'\n' for l in want))
    slug = branch.replace('/', '-').replace(' ', '-')
    stuck = set(unmerged(wt))
    pages = stuck if train else stuck | set(names(wt, 'diff', '--cached', '--name-only', '--no-renames', first))
    for f in sorted(pages):
        if fnmatch.fnmatch(f, STATE_PAGES): settle_state_page(wt, f, base, first, other)
        elif matches(f, GENERATED):
            side = p if f.startswith(f'sessions/active/{slug}.') else first      # this branch's own session page stays its own
            data = blob(wt, side, f)
            if data is not None: write(wt, f, data)
            elif f in stuck: raw(wt, 'rm', '-qf', '--', f)
    left = sorted(set(unmerged(wt)) | set(bad))
    if not left and not train and clean_memory(wt): raw(wt, 'add', '--', 'memory/MEMORY.md')
    return left


# ---- the scratch worktree ----
def records(root): return pathlib.Path(root) / out(root, 'rev-parse', '--git-path', 'merge_main_scratch')


def drop_scratch(root, record):
    """Remove the one scratch worktree RECORD names (only one of ours), and the record."""
    try: d = pathlib.Path(record.read_text())
    except OSError: return
    if d.name.startswith('merge-main-'):
        raw(root, 'worktree', 'remove', '--force', str(d / 'wt'), check=False)
        shutil.rmtree(d, ignore_errors=True)
    record.unlink(missing_ok=True)


def sweep_scratch(root):
    """Leftovers of runs that were killed: a record whose process is gone."""
    here = records(root)
    for r in here.parent.glob(here.name + '.*'):
        pid = r.name.rsplit('.', 1)[1]
        if pid.isdigit() and not agents.pid_start(int(pid)): drop_scratch(root, r)


# ---- after the branch has moved: the generators ----
def fingerprint(root):
    if not (root / 'scripts/fingerprint.sh').exists(): return ''
    r = subprocess.run(['bash', 'scripts/fingerprint.sh', str(root)], cwd=root, capture_output=True, text=True, timeout=GEN_SECONDS)
    if r.returncode: raise Stop(f'scripts/fingerprint.sh failed: {said(r.stderr)}')
    return r.stdout.strip()


def retro_covering(root, branch, fp):
    """-> the newest retro's fingerprint when it covers the work FP (directly or carried over an earlier merge), else ''."""
    slug = branch.replace('/', '-').replace(' ', '-')
    try: r = json.loads((root / f'learning/retros/{slug}.jsonl').read_text().splitlines()[-1]).get('fingerprint', '')
    except (OSError, IndexError, ValueError, AttributeError): return ''
    c = root / f'learning/carried/{slug}.txt'
    return r if r and (r == fp or (c.exists() and f'{r} {fp}' in c.read_text().splitlines())) else ''


def pending_path(root):
    """One note per branch: a run on another branch of this folder leaves it alone."""
    slug = out(root, 'branch', '--show-current').replace('/', '-').replace(' ', '-')
    return pathlib.Path(root) / out(root, 'rev-parse', '--git-path', f'merge_main_pending.{slug}')


def finish(root, train):
    """Run the generators in this tree (they read the branch name, so never in the scratch one) and commit what they wrote."""
    mark = pending_path(root)
    try: note = json.loads(mark.read_text())
    except (OSError, ValueError): return
    if not ancestor(root, note['merge'], 'HEAD'): mark.unlink(); return      # the branch never moved (killed just before)
    again = 'The merge itself is committed and good; its generated pages are old. Put this right, then run  bash scripts/merge_main.sh  again'
    foreign = [f for f in dirty(root) if not matches(f, GENERATED + (APPENDED if note.get('began') else ()))]      # began: they are the generators' own
    if foreign: raise Stop(f'changed since the merge, and not a generated page, so it is yours: {", ".join(foreign)}. Commit it or put it back.\n{again}')
    cmds = [['learn.py'], ['evals.py', 'lessons', '--write'], ['evals.py', 'cards', '--write'], ['rules.py', 'build'],
            ['engine.py', 'board', '--write'] if train else ['state.py', 'write']]
    note['began'] = True; mark.write_text(json.dumps(note))
    for c in cmds:      # the order of scripts/ship.sh's prepare; a generator this copy does not have is skipped
        if not (root / 'scripts' / c[0]).exists(): continue
        try: r = subprocess.run([sys.executable, f'scripts/{c[0]}', *c[1:]], cwd=root, capture_output=True, text=True, timeout=GEN_SECONDS)
        except subprocess.TimeoutExpired: raise Stop(f'scripts/{c[0]} took more than {GEN_SECONDS} s.\n{again}')
        if r.returncode: raise Stop(f'scripts/{c[0]} failed: {said(r.stderr or r.stdout)}\n{again}')
    clean_memory(root)
    if note.get('carried'):
        fp = fingerprint(root)
        if fp and fp != note['carried']:
            slug = out(root, 'branch', '--show-current').replace('/', '-').replace(' ', '-')
            c = root / f'learning/carried/{slug}.txt'; c.parent.mkdir(parents=True, exist_ok=True)
            line = f'{note["carried"]} {fp}'
            if not c.exists() or line not in c.read_text().splitlines():
                with c.open('a') as fh: fh.write(line + '\n')
    wrote = sorted(set(dirty(root)) | (untracked(root) - set(note['untracked'])))
    add = [f for f in wrote if matches(f, GENERATED + APPENDED)]
    left = [f for f in wrote if f not in add]
    if left: print('merge_main: not committed (not a page the generators write; yours to look at): ' + ', '.join(left))
    if add:
        raw(root, 'add', '-A', '--', *add)
        r = raw(root, *ME, 'commit', '-q', '-m', 'merge_main.sh: generated pages after the merge' + ('' if train else ' [skip ci]'), '-m', TRAILER, '--', *add, check=False)
        if r.returncode: raise Stop(f'the generated pages could not be committed: {said(r.stdout + r.stderr)}\n{again}')
        print(f'merge_main: generated pages committed, {out(root, "rev-parse", "--short", "HEAD")}: {", ".join(add)}')
    mark.unlink(missing_ok=True)


def merge(root, ref, train, offline):
    branch = out(root, 'branch', '--show-current')
    if not branch or branch in ('main', 'master'): raise Stop(f'you are on {branch or "no branch"}: switch to the branch that takes main in')
    if raw(root, 'rev-parse', '-q', '--verify', 'MERGE_HEAD', check=False).returncode == 0:
        raise Stop('a merge is already in progress: finish it by hand (then  bash scripts/merge_main.sh --verify) or  git merge --abort')
    sweep_scratch(root)
    finish(root, train)      # an earlier run that stopped after the branch moved
    if dirty(root): raise Stop('uncommitted changes to tracked files: commit them first (git status)')
    if ref == 'origin/main':
        ref_full = MAIN
        if offline:
            print(f'merge_main: --offline: merging the main this clone has, {out(root, "log", "-1", "--format=%h of %ci", MAIN)}; GitHub may be ahead')
        else:      # by full name: a clone whose fetch settings leave main out would otherwise keep an old origin/main without a word
            r = raw(root, 'fetch', '-q', 'origin', f'+refs/heads/main:{MAIN}', check=False, seconds=NET_SECONDS)
            if r.returncode: raise Stop(f'git fetch origin main failed, nothing was merged: {said(r.stderr)}\n(--offline merges the main already here)')
    else: ref_full = ref
    p, t = out(root, 'rev-parse', '--verify', 'HEAD^{commit}'), out(root, 'rev-parse', '--verify', ref_full + '^{commit}')
    if ancestor(root, t, p): print(f'merge_main: {branch} already holds {ref}: nothing to merge'); return
    bases = bases_of(root, p, t)
    if len(bases) != 1: raise Stop(f'{branch} and {ref} have {len(bases)} merge bases: merge by hand with git, then  bash scripts/merge_main.sh --verify')
    carried = '' if train else retro_covering(root, branch, fingerprint(root))
    record = records(root).with_name(f'merge_main_scratch.{os.getpid()}')
    d = pathlib.Path(tempfile.mkdtemp(prefix='merge-main-'))
    try:
        record.write_text(str(d))
        wt, quiet = d / 'wt', ('-c', 'core.hooksPath=/dev/null')
        raw(root, *quiet, 'worktree', 'add', '-q', '--detach', str(wt), p, seconds=GEN_SECONDS)
        r = raw(wt, *quiet, *ME, 'merge', '-q', '--no-commit', '--no-ff', t, check=False)
        if raw(wt, 'rev-parse', '-q', '--verify', 'MERGE_HEAD', check=False).returncode: raise Stop(f'git merge {ref} failed: {said(r.stderr or r.stdout)}')
        left = build(wt, p, t, bases[0], branch, train)
        if left:
            raise Stop('nothing was changed. These need a human:\n  ' + '\n  '.join(left)
                       + f'\n(a line file named here: the branch removed or changed a line main also has a newer copy of)\nMerge by hand:  git merge {ref}  , resolve;'
                       + ' wherever both sides added lines to a record page or log (those git joins by itself too, the cost log first of all) put main\'s new lines BEFORE yours'
                       + ' (git puts yours first and the push check refuses that); take main\'s copy of each generated page; commit;  bash scripts/merge_main.sh --verify ;'
                       + ' then  bash scripts/ship.sh --prepare  (rebuilds and commits the generated pages)')
        msg = f'Merge {ref} into {branch} (merge_main.sh)' + ('' if train else ' [skip ci]')
        m = out(wt, *ME, 'commit-tree', out(wt, 'write-tree'), '-p', p, '-p', t, '-m', msg, '-m', TRAILER)
        lost = check_merge(wt, m, [p, t], m)
        if lost: raise Stop('nothing was changed: the merge built here does not hold both sides:\n  ' + '\n  '.join(lost[:12]))
    finally:
        if record.exists(): drop_scratch(root, record)
        else: shutil.rmtree(d, ignore_errors=True)
    # the one step that changes the branch
    if out(root, 'branch', '--show-current') != branch or out(root, 'rev-parse', 'HEAD') != p or dirty(root):
        raise Stop('this folder changed while the merge was being built (another run, a commit, a switch or an edit): nothing was changed here; run it again')
    pending_path(root).write_text(json.dumps(dict(merge=m, carried=carried, untracked=sorted(untracked(root)))))
    r = raw(root, 'merge', '-q', '--ff-only', m, check=False)
    if r.returncode: raise Stop(f'the branch could not be moved onto the merge, nothing was changed: {said(r.stderr or r.stdout)}')
    print(f'merge_main: done, {m[:8]}: {msg}')
    finish(root, train)


def main(argv=None):
    ap = argparse.ArgumentParser(description='merge main into this branch (docs/SHIPPING.md)')
    ap.add_argument('--from', dest='ref', default='origin/main'); ap.add_argument('--train', action='store_true'); ap.add_argument('--offline', action='store_true')
    ap.add_argument('--verify', nargs='*', metavar='COMMIT', help='[BASE] [TIP]')
    a = ap.parse_args(argv)
    try:
        # the repository this is RUN in (as git itself does), so scripts/ship_train.sh can use this copy on its scratch worktree
        root = pathlib.Path(out(None, 'rev-parse', '--show-toplevel')).resolve()
        if a.verify is None: merge(root, a.ref, a.train, a.offline); return 0
        if len(a.verify) > 2: raise Stop('--verify takes [BASE] [TIP]')
        base, tip = (['', 'HEAD'] if not a.verify else ['', a.verify[0]] if len(a.verify) == 1 else a.verify)
        n, bad = verify(root, base, tip)
        if bad: raise Stop(f'{len(bad)} problem(s) in the merges of this range:\n  ' + '\n  '.join(bad[:20])
                           + '\nA lost line goes back into its file (one of main\'s before your own new lines, one of yours at the end); marks are settled; commit and check again.')
        print(f'merge_main: checked {n} merge commit(s): line files hold both sides, no conflict marks, no other change than git\'s own merge')
    except (Stop, OSError) as e:
        print(f'merge_main: STOPPED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
