#!/usr/bin/env python3
"""One allocator for rule, PILOT_LESSONS and INBOX ids, so two branches never mint the same id (PILOT_LESSONS 224; 21 Dec 2026).

  python3 scripts/ids.py claim PL|INBOX|R21 [--n N]    reserve the next free id(s) for this branch and print them
  python3 scripts/ids.py adopt [--base REF]            claim the ids this branch already added, if no other branch holds them with other words (else renumber)
  python3 scripts/ids.py check [--base REF]            (ship.sh) exit 1 on a duplicate id, or an id added here that another branch claimed or nobody claimed
  python3 scripts/ids.py sync [--push]                 merge the claims with origin's (compare-and-swap); --push sends them (ship.sh)

WHY a claims ref and not provisional ids renumbered at merge: the record pages are append-only and ids are cited in code, tests and reviews, so renumbering later means rewriting records.
The claims are one small file (claims.csv) on the local ref refs/ids/claims: every worktree of this clone shares it, `git update-ref <new> <old>` is the compare-and-swap (no network needed), and
between clones a push that is not a fast-forward is refused, merged and retried. On origin it is the branch ids-claims (23 Dec 2026: this workspace's git proxy refuses, HTTP 403, a push of any
ref that is not a branch). That branch holds data only and shares no history with main: never merge or delete it. It carries no workflow files, and the branch cleaner deletes merged branches only."""
import collections, csv, io, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = 'refs/ids/claims'          # this clone
BRANCH = 'refs/heads/ids-claims'  # origin
FILES = {'PL': 'channel/PILOT_LESSONS.md', 'INBOX': 'evals/INBOX.md', 'R': 'channel/RULES.md'}
ROW = {'PL': r'^\| (\d+) \|', 'INBOX': r'^\| i(\d+) \|', 'R': r'^- \*\*R(\d+[a-z]{1,2})[ *]'}


class Bad(Exception): pass


def git(*a, root=None, data=None, ok=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_AUTHOR_NAME='ids', GIT_AUTHOR_EMAIL='ids@localhost', GIT_COMMITTER_NAME='ids', GIT_COMMITTER_EMAIL='ids@localhost')
    r = subprocess.run(['git', *a], cwd=root or ROOT, capture_output=True, text=True, input=data, env=env)
    if ok and r.returncode: raise Bad(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout.strip() if ok else (r.returncode, r.stdout.strip())


def branch(root=None): return git('branch', '--show-current', root=root) or 'detached'


def family(f):
    m = re.fullmatch(r'PL|INBOX|R(\d+)', f)
    if not m: raise Bad(f'unknown family {f!r}: PL, INBOX or R<rule number>')
    return 'R' if f[0] == 'R' else f


def ids_in(fam, text):
    """-> {id: line} of one record page ('PL' numbers, 'INBOX' numbers, 'R' like 21a)."""
    return {m.group(1).lstrip('0') if fam != 'R' else m.group(1): l for l in text.splitlines() if (m := re.match(ROW[fam], l))}


def read_claims(ref, root=None):
    rc, t = git('show', f'{ref}:claims.csv', root=root, ok=False)
    return list(csv.reader(io.StringIO(t))) if rc == 0 else []


def tip(ref, root=None):
    rc, t = git('rev-parse', '-q', '--verify', ref, root=root, ok=False)
    return t if rc == 0 else ''


def commit_claims(rows, parents, root=None):
    buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows)
    blob = git('hash-object', '-w', '--stdin', root=root, data=buf.getvalue())
    tree = git('mktree', root=root, data=f'100644 blob {blob}\tclaims.csv\n')
    return git('commit-tree', tree, *[x for p in parents if p for x in ('-p', p)], '-m', 'ids', root=root)


def cas(new, old, root=None): return git('update-ref', REF, new, old or '0' * 40, root=root, ok=False)[0] == 0


def seen_everywhere(fam, root=None):
    """the ids already written on any local or remote branch, and in this folder"""
    out = set()
    refs = git('for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes', root=root).split()
    if refs:
        rc, t = git('grep', '-h', '-E', ROW[fam].replace(r'\d', '[0-9]'), *refs, '--', FILES[fam], root=root, ok=False)
        out |= set(ids_in(fam, t))
    f = pathlib.Path(root or ROOT) / FILES[fam]
    if f.is_file(): out |= set(ids_in(fam, f.read_text()))
    return out


def letters(s): return (len(s), s)


def next_ids(fam_name, taken, n):
    fam = family(fam_name)
    if fam != 'R':
        top = max([int(x) for x in taken] + [0])
        return [str(top + k) for k in range(1, n + 1)]
    num = fam_name[1:]
    used = [x[len(num):] for x in taken if re.fullmatch(num + r'[a-z]{1,2}', x)]
    cur = max(used, key=letters, default=''); out = []
    for _ in range(n):
        if not cur: cur = 'a'
        else:
            v = 0
            for c in cur: v = v * 26 + ord(c) - 96
            v += 1; cur = ''
            while v: v, r = divmod(v - 1, 26); cur = chr(97 + r) + cur
        out.append(num + cur)
    return out


def claim(fam_name, n=1, root=None, floor=()):
    """-> the ids now reserved for this branch. Retries while another claimer wins the compare-and-swap."""
    fam = family(fam_name); me = branch(root)
    for _ in range(50):
        old = tip(REF, root); rows = read_claims(old, root) if old else []
        taken = seen_everywhere(fam, root) | {r[1] for r in rows if r[0] == fam} | {str(x) for x in floor}
        got = next_ids(fam_name, taken, n)
        if cas(commit_claims(rows + [[fam, i, me] for i in got], [old], root), old, root): return got
    raise Bad('could not claim an id: the claims ref kept changing')


def added(base, root=None):
    """-> [(family, id, line)] rows this folder has that BASE does not."""
    out = []
    for fam, path in FILES.items():
        f = pathlib.Path(root or ROOT) / path
        rc, was = git('show', f'{base}:{path}', root=root, ok=False)
        old = ids_in(fam, was) if rc == 0 else {}
        out += [(fam, i, l) for i, l in ids_in(fam, f.read_text() if f.is_file() else '').items() if i not in old]
    return out


def duplicates(base, root=None):
    bad = []
    for fam, path in FILES.items():
        f = pathlib.Path(root or ROOT) / path
        def count(t):
            ms = [re.match(ROW[fam], l) for l in t.splitlines()]
            return {i: n for i, n in collections.Counter(m.group(1) for m in ms if m).items() if n > 1}
        rc, was = git('show', f'{base}:{path}', root=root, ok=False) if base else (1, '')
        before = count(was) if rc == 0 else {}
        bad += [f'{path}: id {i} is used by {n} rows' for i, n in count(f.read_text() if f.is_file() else '').items() if n > before.get(i, 1)]
    return bad


def elsewhere(fam, i, line, me, root=None):
    """-> the other branches that hold this id with OTHER words."""
    hits = []
    for r in git('for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/remotes', root=root).split():
        if r in (f'refs/heads/{me}', f'refs/remotes/origin/{me}'): continue
        rc, t = git('show', f'{r}:{FILES[fam]}', root=root, ok=False)
        got = ids_in(fam, t).get(i) if rc == 0 else None
        if got is not None and got != line: hits.append(r.split('/', 2)[2])
    return hits


def check(base, root=None):
    me = branch(root); old = tip(REF, root); owner = {(r[0], r[1]): r[2] for r in (read_claims(old, root) if old else [])}
    bad = duplicates(base, root)
    for fam, i, line in added(base, root):
        who = owner.get((fam, i)); name = f'{fam} {i}'
        if who == me: continue
        if who is None: bad.append(f'{name} was added on this branch without a claim: python3 scripts/ids.py adopt (or renumber with: ids.py claim)')
        else:
            rc, t = git('show', f'refs/heads/{who}:{FILES[fam]}', root=root, ok=False)
            if rc or ids_in(fam, t).get(i) != line: bad.append(f'{name} is claimed by branch {who}: renumber yours (python3 scripts/ids.py claim {fam if fam != "R" else "R" + re.match(r"[0-9]+", i).group()})')
    return bad


def adopt(base, root=None):
    me = branch(root); bad = []
    for _ in range(50):
        old = tip(REF, root); rows = read_claims(old, root) if old else []; owner = {(r[0], r[1]): r[2] for r in rows}; new = []; bad = []
        for fam, i, line in added(base, root):
            if (fam, i) in owner:
                if owner[(fam, i)] != me: bad.append(f'{fam} {i} is claimed by {owner[(fam, i)]}')
            elif (hit := elsewhere(fam, i, line, me, root)): bad.append(f'{fam} {i} is already used with other words on {", ".join(hit[:3])}: renumber')
            else: new.append([fam, i, me])
        if not new or cas(commit_claims(rows + new, [old], root), old, root): return [f'{f} {i}' for f, i, _ in new], bad
    raise Bad('could not claim: the claims ref kept changing')


def merge(ours, theirs):
    """union of two claim lists; where both claimed one id, the one already pushed (theirs) keeps it."""
    have = {(r[0], r[1]) for r in theirs}
    return theirs + [r for r in ours if (r[0], r[1]) not in have]


def sync(push=False, root=None):
    if git('remote', 'get-url', 'origin', root=root, ok=False)[0]: return 'no origin: claims are local only'
    why = ''
    for _ in range(5):
        for src in (BRANCH, REF):      # REF on origin: claims pushed before the branch existed, read until the branch is there
            if git('fetch', '-q', '--no-tags', 'origin', f'+{src}:refs/ids/remote', root=root, ok=False)[0] == 0: break
        theirs, mine = tip('refs/ids/remote', root), tip(REF, root)
        if theirs and theirs != mine:
            rows = merge(read_claims(mine, root) if mine else [], read_claims(theirs, root))
            if not cas(commit_claims(rows, [theirs, mine], root), mine, root): continue
        if not push or not tip(REF, root): return 'claims merged with origin'
        # --no-verify: a data-only ref (ids and branch names); the pre-push hook checks a pushed commit with that commit's own scripts/repo_ci.sh, and refuses one that holds no repo
        try: git('push', '-q', '--no-verify', 'origin', f'{REF}:{BRANCH}', root=root); return 'claims pushed'
        except Bad as e: why = str(e)
    raise Bad(f'could not push the claims: origin kept changing or refused ({why})')


def main(a):
    opt = lambda n, d: a[a.index(n) + 1] if n in a and a.index(n) + 1 < len(a) else d
    cmd = a[0] if a else ''
    try:
        base = opt('--base', '') or (git('merge-base', 'HEAD', 'origin/main', ok=False)[1] if cmd in ('check', 'adopt') else '')
        if cmd == 'claim' and len(a) > 1: print(' '.join(claim(a[1], int(opt('--n', '1')))))
        elif cmd == 'check':
            bad = check(base); print('\n'.join(bad) if bad else 'ids: ok'); return 1 if bad else 0
        elif cmd == 'adopt':
            got, bad = adopt(base); print(f'claimed: {", ".join(got) or "nothing new"}'); print('\n'.join(bad)) if bad else None; return 1 if bad else 0
        elif cmd == 'sync': print(sync('--push' in a))
        else: print(__doc__); return 2
    except Bad as e: print(f'ids: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
