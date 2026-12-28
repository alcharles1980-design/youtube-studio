#!/usr/bin/env python3
"""Merge main into this branch without hand work. Run: bash scripts/merge_main.sh

git fetches origin/main and merges it (never committing by itself), then: every line file BOTH sides changed gets main's lines first, then the
branch's (git's own union puts the branch's first, which the append-only check refuses); a generated page both sides changed takes main's copy (this
branch's own session page stays its own; STATE.md's hand text is merged under main's Now block). Then one ordinary `git commit`, so every hook runs.
A conflict in anything else, a line the branch removed or rewrote in a line file main also changed, or a refusing hook: `git merge --abort`, nothing
is changed, and it says what needs a person. The generated pages are rebuilt by the next ship (or: bash scripts/ship.sh --prepare)."""
import fnmatch, os, pathlib, signal, subprocess, sys, tempfile, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import agents

MAIN = 'refs/remotes/origin/main'      # in full: a local branch or tag of the short name would be read first
LINE_FILES = agents.MERGE_LINES + ('evals/INBOX.md', 'memory/APPROVALS.md')
GENERATED = ('content/BOARD.md', 'channel/CURRENT_RULES.md', 'evals/LESSONS_INDEX.md', 'learning/agents/*.md', 'learning/QUEUE.md',
             'learning/REPORT.md', 'sessions/active/*', 'projects/*/STATE.md')
NOW = (b'<!-- NOW:BEGIN', b'<!-- NOW:END -->')


class Stop(Exception):
    pass


def run(*a, timeout=120):
    try: return subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Stop(f'git {a[0]} took more than {timeout} s')


def git(*a):
    r = run(*a)
    if r.returncode: raise Stop(f'git {" ".join(a[:3])} failed: {(r.stderr or r.stdout).decode(errors="replace").strip()[:1500]}')
    return r.stdout.decode(errors='surrogateescape').strip()


def names(*a): return {f for f in git(*a, '-z').split('\0') if f}
def blob(rev, f): return run('cat-file', 'blob', f'{rev}:{f}').stdout if git('ls-tree', rev, '--', f) else None


def rows(data):
    out = (data or b'').split(b'\n')
    return out[:-1] if out[-1] == b'' else out


def write(f, data):
    pathlib.Path(f).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(f).write_bytes(data); git('add', '-f', '--', f)


def state_page(f, base, main):
    """The hand text of STATE.md is merged; the generated Now block is main's (the next ship rebuilds it). Left to git when the hand text conflicts."""
    texts, blocks = [], []
    for data in (blob(main, f), blob(base, f), blob('HEAD', f)):
        i, j = (data or b'').find(NOW[0]), (data or b'').find(NOW[1])
        if data is None or i < 0 or j < i: return
        texts.append(data[:i] + b'<NOW>' + data[j:]); blocks.append(data[i:j])
    with tempfile.TemporaryDirectory() as d:
        files = [pathlib.Path(d) / str(n) for n in range(3)]
        for p, t in zip(files, (texts[2], texts[1], texts[0])): p.write_bytes(t)
        r = run('merge-file', '-p', *map(str, files))
    if r.returncode == 0: write(f, r.stdout.replace(b'<NOW>', blocks[0]))


def clean_memory():
    """The merge=union of MEMORY.md brings back dated lines main moved to ARCHIVE.md (tests/check_repo.py refuses them): drop those, and doubles."""
    mem, arch = pathlib.Path('memory/MEMORY.md'), pathlib.Path('memory/ARCHIVE.md')
    gone = set(rows(arch.read_bytes())) if arch.exists() else set()
    keep, seen, lines = [], set(), mem.read_bytes().split(b'\n')
    for l in lines:
        if l.startswith(b'- 20') and (l in gone or l in seen): continue
        seen.add(l); keep.append(l)
    if keep != lines: write(str(mem), b'\n'.join(keep))


def resolve(base, main, branch):
    """-> the files a person has to settle."""
    both = names('diff', '--name-only', '--no-renames', base, 'HEAD') & names('diff', '--name-only', '--no-renames', base, main)
    bad = set()
    for f in sorted(both):
        if fnmatch.fnmatch(f, 'projects/*/STATE.md'): state_page(f, base, main)
        elif any(fnmatch.fnmatch(f, p) for p in GENERATED):
            data = blob('HEAD' if f.startswith(f'sessions/active/{branch.replace("/", "-")}.') else main, f)
            if data is None: git('rm', '-qf', '--ignore-unmatch', '--', f)
            else: write(f, data)
        elif f in LINE_FILES:
            ours, was, theirs = blob('HEAD', f), blob(base, f), blob(main, f)
            if ours is None or theirs is None: bad.add(f); continue
            want = agents.union_lines(rows(theirs), rows(was), rows(ours))
            if want is None: bad.add(f)
            else: write(f, b''.join(l + b'\n' for l in want))
    left = bad | names('diff', '--name-only', '--diff-filter=U')
    if not left and 'memory/MEMORY.md' in both and pathlib.Path('memory/MEMORY.md').exists(): clean_memory()
    return sorted(left)


def merge():
    os.chdir(git('rev-parse', '--show-toplevel'))
    branch = git('branch', '--show-current')
    if branch in ('', 'main', 'master'): raise Stop(f'you are on {branch or "no branch"}: switch to the branch that takes main in')
    if run('rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode == 0:
        raise Stop('a merge is already in progress (a run that was killed, or your own). Finish it, or  git merge --abort  and run this again')
    if git('status', '--porcelain', '--untracked-files=no'): raise Stop('uncommitted changes to tracked files: commit them first (git status)')
    fetch = ('fetch', '-q', 'origin', f'+refs/heads/main:{MAIN}')
    if run(*fetch).returncode:
        time.sleep(3)
        r = run(*fetch)
        if r.returncode: raise Stop(f'git fetch origin main failed twice, nothing was merged: {r.stderr.decode(errors="replace").strip()[:600]}')
    main = git('rev-parse', '--verify', MAIN + '^{commit}')
    if run('merge-base', '--is-ancestor', main, 'HEAD').returncode == 0: return print(f'merge_main: {branch} already holds origin/main: nothing to merge')
    bases = git('merge-base', '--all', 'HEAD', main).split()
    if len(bases) != 1: raise Stop(f'{branch} and origin/main have {len(bases)} merge bases: merge by hand, main\'s rows before yours in every log')
    r = run('merge', '-q', '--no-commit', '--no-ff', main)
    if run('rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode: raise Stop(f'git merge did not start: {(r.stderr or r.stdout).decode(errors="replace").strip()[:1500]}')
    done = False
    try:
        left = resolve(bases[0], main, branch)
        if left: raise Stop('nothing was changed. These need a person:\n  ' + '\n  '.join(left) + '\nMerge by hand (git merge origin/main), keep main\'s rows BEFORE yours in every log, commit.')
        c = run('commit', '-q', '-m', f'Merge origin/main into {branch} (merge_main.sh)', '-m', 'Co-Authored-By: Claude <noreply@anthropic.com>')
        if c.returncode:
            raise Stop('nothing was changed: the commit hooks refused the merge:\n' + (c.stdout + c.stderr).decode(errors='replace').strip()[-2000:]
                       + '\n(an agent missing a lease takes it with  python3 scripts/agents.py lease <id> <path>  and runs this again)')
        done = True
    finally:
        if not done: run('merge', '--abort')
    print(f'merge_main: done, {git("rev-parse", "--short", "HEAD")}. Next: bash scripts/ship.sh --prepare  (rebuilds the generated pages)')


if __name__ == '__main__':
    for s in (signal.SIGTERM, signal.SIGHUP): signal.signal(s, lambda n, frame: sys.exit(128 + n))      # so the merge is aborted on the way out
    try:
        if sys.argv[1:]: raise Stop('it takes no arguments: bash scripts/merge_main.sh')
        merge()
    except (Stop, OSError) as e:
        print(f'merge_main: STOPPED: {e}', file=sys.stderr); sys.exit(1)
