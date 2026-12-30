"""What a command may leave behind for tests/test_c9_clean_tree.py, which runs the commands side by side in copies of one scratch repo (30 Dec 2026,
join2_review2 D1). An ignored file or a file under .git is how one command could change what a later one does, and the order is no longer fixed, so
any new, changed or removed one fails the command that did it, unless it is listed here with its reason. Not watched: files outside the repo."""
import os, re

# (the only command it is allowed for, or None for any; a pattern for the whole path; why it is harmless)
KNOWN = (
    (None, r'(.*/)?__pycache__(/[^/]+\.pyc)?', "Python's own cache of compiled code"),
    (None, r'\.git/index', 'git status refreshes the index file'),
    ('session.sh end', r'sessions(/ledger(/c9test\.csv)?)?', 'its untracked work log; no check reads it'),
    # ship.sh commits the generated pages in the scratch copy. check_repo.py runs next in the same job and is meant to see that; every job starts at the base commit again
    ('scripts/ship.sh (to its push)', r'\.git/(COMMIT_EDITMSG|FETCH_HEAD|agents(/lock)?|objects/.*|logs(/.*)?|refs/heads/c9test)', "ship.sh's own commit, fetch and lock"),
)


def snapshot(repo, tracked):
    """-> {path: what it is} for everything in the folder that git does not track, .git included."""
    repo, out = str(repo), {}
    holds = {f.rsplit('/', n)[0] for f in tracked for n in range(1, f.count('/') + 1)}      # folders that hold tracked files
    for top, dirs, files in os.walk(repo):
        for name in dirs + files:
            path = os.path.join(top, name); rel = os.path.relpath(path, repo)
            if rel in tracked: continue
            if name in dirs and not os.path.islink(path):
                if rel not in holds: out[rel] = 'folder'
                continue
            try: st = os.lstat(path)
            except OSError: continue
            out[rel] = (st.st_size, st.st_mtime_ns)
    return out


def new_traces(label, before, after):
    changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    return [p for p in changed if not any(who in (None, label) and re.fullmatch(pat, p) for who, pat, _ in KNOWN)]
