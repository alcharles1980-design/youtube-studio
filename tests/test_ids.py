"""scripts/ids.py (PILOT_LESSONS 224): runs the real script in a scratch repo with two branches and two clones. Two branches never get the same id; an unclaimed or foreign id is refused.
Mutation checks on copies. Run: python3 tests/test_ids.py"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / 'scripts/ids.py').read_text()


def scenario(src):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        def g(cwd, *a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
        def ids(cwd, *a):
            r = subprocess.run([sys.executable, str(cwd / 'scripts/ids.py'), *a], cwd=cwd, capture_output=True, text=True, timeout=60); return r.returncode, (r.stdout + r.stderr).strip()
        w = d / 'w'; w.mkdir(); g(w, 'init', '-q', '-b', 'main')
        for p, t in (('channel/PILOT_LESSONS.md', '| 214 | old |\n'), ('evals/INBOX.md', '| i416 | old |\n'), ('channel/RULES.md', '- **R20q Old** x\n'), ('scripts/ids.py', src)):
            (w / p).parent.mkdir(exist_ok=True); (w / p).write_text(t)
        g(w, 'add', '-A'); g(w, 'commit', '-qm', 'base'); base = g(w, 'rev-parse', 'HEAD')
        g(w, 'switch', '-q', '-c', 'one'); g(w, 'worktree', 'add', '-q', str(d / 'two'), '-b', 'two', base); two = d / 'two'
        a = ids(w, 'claim', 'PL', '--n', '2'); b = ids(two, 'claim', 'PL'); assert a == (0, '215 216') and b == (0, '217'), f'two branches get different ids: {a} {b}'
        assert ids(w, 'claim', 'R20') == (0, '20r') and ids(two, 'claim', 'R20') == (0, '20s') and ids(w, 'claim', 'INBOX') == (0, '417')
        add = lambda cwd, p, t: (cwd / p).write_text((cwd / p).read_text() + t)
        add(w, 'channel/PILOT_LESSONS.md', '| 215 | mine |\n'); rc, out = ids(w, 'check', '--base', base); assert rc == 0, 'my claimed id passes: ' + out
        add(two, 'channel/PILOT_LESSONS.md', '| 215 | theirs |\n'); rc, out = ids(two, 'check', '--base', base); assert rc == 1 and 'claimed by branch one' in out, 'another branch\'s id is refused: ' + out
        (two / 'channel/PILOT_LESSONS.md').write_text('| 214 | old |\n| 300 | no claim |\n'); rc, out = ids(two, 'check', '--base', base); assert rc == 1 and 'without a claim' in out, out
        rc, out = ids(two, 'adopt', '--base', base); assert rc == 0 and ids(two, 'check', '--base', base)[0] == 0, 'adopt claims a free id: ' + out
        g(two, 'commit', '-qam', 'two 300'); (w / 'channel/PILOT_LESSONS.md').write_text('| 214 | old |\n| 300 | other words |\n')
        assert ids(w, 'check', '--base', base)[0] == 1, 'an id held by another branch is refused'
        (w / 'channel/PILOT_LESSONS.md').write_text('| 214 | old |\n| 214 | again |\n'); rc, out = ids(w, 'check', '--base', base); assert rc == 1 and 'used by 2 rows' in out, 'a duplicate id is refused: ' + out
        # two clones: the second push merges, and the id that was pushed first keeps its owner
        bare = d / 'o.git'; g(d, 'init', '-q', '--bare', str(bare)); g(w, 'remote', 'add', 'origin', str(bare)); g(w, 'push', '-q', 'origin', 'main')
        c = d / 'c'; g(d, 'clone', '-q', '-b', 'main', str(bare), str(c)); g(c, 'switch', '-q', '-c', 'far')
        far = ids(c, 'claim', 'PL')[1]; assert ids(w, 'sync', '--push')[0] == 0; rc, out = ids(c, 'sync', '--push'); assert rc == 0, out
        assert ids(c, 'claim', 'PL')[1] == str(max(int(far), 300) + 1), 'after a sync the other clone\'s claims are taken'
    finally: shutil.rmtree(d, ignore_errors=True)


MUTATIONS = {
    'claims ignored': ("| {r[1] for r in rows if r[0] == fam} |", "|"),
    'foreign claim allowed': ("if rc or ids_in(fam, t).get(i) != line:", "if False:"),
    'unclaimed allowed': ("if who is None: bad.append", "if who is None: [].append"),
    'duplicates allowed': ("bad = duplicates(base, root)", "bad = []"),
}


def test_scenario(): scenario(SRC)


def test_mutations_are_caught():
    for name, (old, new) in MUTATIONS.items():
        assert SRC.count(old) == 1, f'mutation "{name}" no longer matches'
        try: scenario(SRC.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def server_scenario(src):
    """origin refuses every ref that is not a branch (this workspace's git proxy does: HTTP 403, 23 Dec 2026), so the claims travel on the branch ids-claims."""
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        def g(cwd, *a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
        def ids(cwd, *a):
            r = subprocess.run([sys.executable, str(cwd / 'scripts/ids.py'), *a], cwd=cwd, capture_output=True, text=True, timeout=60); return r.returncode, (r.stdout + r.stderr).strip()
        def refs(repo): return g(repo, 'for-each-ref', '--format=%(refname)').split()
        def rows(repo, ref): return g(repo, 'show', ref + ':claims.csv').splitlines()
        def strict(bare):
            h = bare / 'hooks' / 'pre-receive'; h.parent.mkdir(exist_ok=True)
            h.write_text('#!/bin/sh\nwhile read old new ref; do case "$ref" in refs/heads/*) ;; *) echo "403 not a branch: $ref" >&2; exit 1 ;; esac; done\n'); h.chmod(0o755)
            g(bare, 'config', 'core.hooksPath', str(h.parent))
        def clone(bare, name, br):
            c = d / name; g(d, 'clone', '-q', '-b', 'main', str(bare), str(c)); g(c, 'switch', '-q', '-c', br); return c
        w = d / 'w'; w.mkdir(); g(w, 'init', '-q', '-b', 'main')
        for p, t in (('channel/PILOT_LESSONS.md', '| 214 | old |\n'), ('evals/INBOX.md', '| i416 | old |\n'), ('channel/RULES.md', '- **R20q Old** x\n'), ('scripts/ids.py', src)):
            (w / p).parent.mkdir(exist_ok=True); (w / p).write_text(t)
        g(w, 'add', '-A'); g(w, 'commit', '-qm', 'base')
        bare = d / 'o.git'; g(d, 'init', '-q', '--bare', '-b', 'main', str(bare)); g(w, 'remote', 'add', 'origin', str(bare)); g(w, 'push', '-q', 'origin', 'main'); strict(bare)
        g(w, 'switch', '-q', '-c', 'one'); c = clone(bare, 'c', 'far')
        r = subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:refs/ids/probe'], cwd=w, capture_output=True, text=True); assert r.returncode, 'the test server must refuse a non-branch ref'
        assert ids(w, 'claim', 'PL') == (0, '215') and ids(c, 'claim', 'PL') == (0, '215')
        rc, out = ids(w, 'sync', '--push'); assert rc == 0, 'the push passes a server that takes branches only: ' + out
        assert 'refs/heads/ids-claims' in refs(bare) and 'refs/ids/claims' not in refs(bare), refs(bare)
        assert g(bare, 'ls-tree', '--name-only', 'ids-claims') == 'claims.csv' and 'ids-claims' not in g(bare, 'branch', '--merged', 'main'), 'data only, and never "merged into main"'
        # compare-and-swap between clones: the second push is not a fast-forward of a blind write; the first claim of 215 keeps its owner
        rc, out = ids(c, 'sync', '--push'); assert rc == 0, out
        assert rows(bare, 'ids-claims') == ['PL,215,one'], rows(bare, 'ids-claims')
        assert ids(c, 'claim', 'PL') == (0, '216') and ids(c, 'sync', '--push')[0] == 0 and rows(bare, 'ids-claims')[-1] == 'PL,216,far'
        # an origin that still has only the old ref: its claims are read, and the first push moves them to the branch
        old = d / 'old.git'; g(d, 'clone', '-q', '--bare', str(w), str(old))
        g(w, 'push', '-q', str(old), 'refs/ids/claims:refs/ids/claims'); strict(old); e = clone(old, 'e', 'late')
        assert ids(e, 'sync')[0] == 0 and ids(e, 'claim', 'PL') == (0, '216'), 'claims on the old ref are taken'
        rc, out = ids(e, 'sync', '--push'); assert rc == 0 and rows(old, 'ids-claims') == ['PL,215,one', 'PL,216,late'], out
        # a refusal says why
        h = old / 'hooks' / 'pre-receive'; h.write_text('#!/bin/sh\necho "nothing accepted here" >&2; exit 1\n'); ids(e, 'claim', 'PL')
        rc, out = ids(e, 'sync', '--push'); assert rc == 1 and 'nothing accepted here' in out, out
    finally: shutil.rmtree(d, ignore_errors=True)


SERVER_MUTATIONS = {
    'pushes the old ref': ("f'{REF}:{BRANCH}'", "f'{REF}:{REF}'"),
    'old ref not read': ("for src in (BRANCH, REF):", "for src in (BRANCH,):"),
}


def test_branch_only_server(): server_scenario(SRC)


def test_server_mutations_are_caught():
    for name, (old, new) in SERVER_MUTATIONS.items():
        assert SRC.count(old) == 1, f'mutation "{name}" no longer matches'
        try: server_scenario(SRC.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def test_ship_and_inbox_use_it():
    assert 'python3 scripts/ids.py sync --push' in (ROOT / 'scripts/ship.sh').read_text() and 'python3 scripts/ids.py check --base "$BASE"' in (ROOT / 'scripts/ship.sh').read_text() and 'ids.claim(' in (ROOT / 'scripts/evals.py').read_text()


def test_this_repo_has_no_new_duplicate_id():
    sys.path.insert(0, str(ROOT / 'scripts')); import ids
    base = ids.git('rev-parse', 'HEAD'); assert ids.duplicates(base) == [], ids.duplicates(base)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'ids test: all good'); sys.exit(1 if fails else 0)
