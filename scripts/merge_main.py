#!/usr/bin/env python3
"""Merge main into this branch without hand work. Run: bash scripts/merge_main.sh

git fetches origin/main and merges it (never committing by itself), then: every line file BOTH sides changed gets main's lines first, then the
branch's (git's own union puts the branch's first, which the append-only check refuses); a generated page both sides changed takes main's copy (this
branch's own session page stays its own; STATE.md's hand text is merged under main's Now block). Then one ordinary `git commit`, so every hook runs.
A conflict in anything else, a line the branch removed or rewrote in a line file main also changed, a refusing hook or a stop signal: `git merge
--abort`, and the folder is then LOOKED at: if it is not as it was, it says so (NOT UNDONE) with the commands that put it back. A signal never
kills a running git (it would leave index.lock): the child is waited for, then the merge is undone. After a SIGKILL the next run says so. The generated pages are rebuilt by the next ship (or: bash scripts/ship.sh --prepare)."""
import fnmatch, json, os, pathlib, shlex, signal, subprocess, sys, tempfile, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import agents

MAIN = 'refs/remotes/origin/main'      # in full: a local branch or tag of the short name would be read first
LINE_FILES = agents.MERGE_LINES + ('evals/INBOX.md', 'memory/APPROVALS.md')
GENERATED = ('content/BOARD.md', 'channel/CURRENT_RULES.md', 'evals/LESSONS_INDEX.md', 'learning/agents/*.md', 'learning/QUEUE.md',
             'learning/REPORT.md', 'sessions/active/*', 'projects/*/STATE.md')
NOW = (b'<!-- NOW:BEGIN', b'<!-- NOW:END -->')


class Stop(Exception):
    pass


SIGNALLED, SETTLING = [], []      # a signal is only noted; once SETTLING (undoing, or the commit is made) it no longer stops anything


def run(*a, timeout=120, finish=False):
    """git, never cut in the middle by our own stop: a signal is acted on after the child ends; a child over its time is asked to end (git then
    removes its lock) before it is killed."""
    p = subprocess.Popen(['git', '-c', 'core.quotepath=off', *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try: out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.terminate()
        try: p.communicate(timeout=30)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
        raise Stop(f'git {a[0]} took more than {timeout} s')
    if SIGNALLED and not SETTLING and not finish: raise Stop(f'stopped by signal {SIGNALLED[0]}')
    return subprocess.CompletedProcess(a, p.returncode, out, err)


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


def untracked(): return names('ls-files', '-o', '--exclude-standard')


def left_over(before):
    """What is not as it was before the merge -> (a merge is open, changed tracked files, files of main's lying there untracked)."""
    new = untracked() - set(before)
    if new: new &= names('ls-tree', '-r', '--name-only', MAIN)
    return run('rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode == 0, names('diff', '--name-only', '--no-renames', 'HEAD'), sorted(new)


def way_back(new):
    lock = pathlib.Path(git('rev-parse', '--git-path', 'index.lock')).resolve()
    cmds = [f'cd {shlex.quote(os.getcwd())}'] + ([f'rm -f {shlex.quote(str(lock))}'] if lock.exists() else []) + ['git reset --hard HEAD']
    if new: cmds.append('rm -f -- ' + ' '.join(map(shlex.quote, new)))
    return ('Do NOT commit what is there (half of main). First see that no other git is running in this folder. Nothing was uncommitted when the merge\n'
            'began, so these lose nothing of yours (if you have edited files since, save those first):\n' + ''.join(f'    {c}\n' for c in cmds))


def undo(before):
    """Undo the merge, then look. -> '' when the folder is as it was, else what to run."""
    SETTLING.append(True)
    for wait in (0, 2):      # a lock another git holds for a moment: once more
        time.sleep(wait)
        run('merge', '--abort')      # its answer is not enough: it also "fails" when no merge ever started
        merging, dirty, new = left_over(before)
        if not (merging or dirty or new): return ''
    return 'THE MERGE IS NOT UNDONE: git could not put the folder back. ' + way_back(new)


def interrupted(mark):
    """A run that was killed outright left its note: say what the folder holds, not "commit your changes"."""
    try: note = json.loads(mark.read_text())
    except (OSError, ValueError): return
    if note['head'] == git('rev-parse', 'HEAD'):
        merging, dirty, new = left_over(note['untracked'])
        # changes outside what a merge of main touches are a person's later work, and are not called half a merge
        if (merging or dirty or new) and dirty <= names('diff', '--name-only', '--no-renames', 'HEAD', MAIN):
            raise Stop('an earlier run of this command was interrupted and left half a merge of main. ' + way_back(new))
    mark.unlink()


def merge():
    os.chdir(git('rev-parse', '--show-toplevel'))
    branch = git('branch', '--show-current')
    if branch in ('', 'main', 'master'): raise Stop(f'you are on {branch or "no branch"}: switch to the branch that takes main in')
    mark = pathlib.Path(git('rev-parse', '--git-path', 'merge_main_running')).resolve()
    if mark.exists(): interrupted(mark)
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
    before = sorted(untracked())
    mark.write_text(json.dumps(dict(head=git('rev-parse', 'HEAD'), untracked=before)))
    done, why, bad = False, '', ''
    try:
        r = run('merge', '-q', '--no-commit', '--no-ff', main)
        if run('rev-parse', '-q', '--verify', 'MERGE_HEAD').returncode: raise Stop(f'git merge did not start: {(r.stderr or r.stdout).decode(errors="replace").strip()[:1500]}')
        left = resolve(bases[0], main, branch)
        if left: raise Stop('these need a person:\n  ' + '\n  '.join(left) + '\nMerge by hand (git merge origin/main), keep main\'s rows BEFORE yours in every log, commit.')
        c = run('commit', '-q', '-m', f'Merge origin/main into {branch} (merge_main.sh)', '-m', 'Co-Authored-By: Claude <noreply@anthropic.com>', finish=True)
        if c.returncode:
            raise Stop('the commit hooks refused the merge:\n' + (c.stdout + c.stderr).decode(errors='replace').strip()[-2000:]
                       + '\n(an agent missing a lease takes it with  python3 scripts/agents.py lease <id> <path>  and runs this again)')
        done = True; SETTLING.append(True)
    except (Stop, OSError) as e: why = str(e)
    finally:
        if not done:
            bad = undo(before)
            if not bad: mark.unlink(missing_ok=True)
            if not why: print(bad, file=sys.stderr)      # an error nobody expected goes on up, after this
    if not done: raise Stop(why + '\n' + (bad or 'The merge was undone: nothing is changed.'))
    mark.unlink(missing_ok=True)
    print(f'merge_main: done, {git("rev-parse", "--short", "HEAD")}. Next: bash scripts/ship.sh --prepare  (rebuilds the generated pages)')


if __name__ == '__main__':
    for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT): signal.signal(s, lambda n, frame: SIGNALLED.append(n))      # run() acts on it, between two gits
    try:
        if sys.argv[1:]: raise Stop('it takes no arguments: bash scripts/merge_main.sh')
        merge()
    except (Stop, OSError) as e:
        print(f'merge_main: STOPPED: {e}', file=sys.stderr); sys.exit(1)
