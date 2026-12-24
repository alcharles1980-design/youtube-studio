"""Append-only files (contract C4, 15 Dec 2026). Run: python3 tests/test_append_only.py  (tests/check_repo.py runs it with every other test)
Albert's words, the approvals, the reviews' log and the money log are history. Every line of them that is on origin/main must still be there,
unchanged and in the same order, in this copy; new lines go only at the end. If origin/main cannot be read it is fetched; if that fails this
FAILS with a plain message (never skips). One-time exceptions: tests/append_only_baseline.txt (`<path> <sha256 of main's copy>`): while main's
copy has exactly that hash, the file is not compared.
Files and what counts as a line:
  memory/APPROVALS.md      the table rows (lines starting with "|")
  evals/gate_log.csv       every line (header and rows)
  sessions/costs.csv       every line
  ops/review_debt.csv      every line (reviews owed after a ship, scripts/review_after.py)
  memory/CORRECTIONS.md    the lines under the heading "## Albert's exact words" (retro.H_EXACT) (his exact words), up to the next "## " heading"""
import hashlib, pathlib, subprocess, sys, tempfile
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from retro import H_EXACT      # the ONE constant for the heading of his exact words (scripts/learn.py reads the same one)
HEAD = '## ' + H_EXACT

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = {
    'memory/APPROVALS.md': ('table', None),
    'evals/gate_log.csv': ('all', None),
    'sessions/costs.csv': ('all', None),
    'memory/CORRECTIONS.md': ('section', HEAD),
    'ops/review_debt.csv': ('all', None),
}
REF = 'origin/main'


def lines_of(text, kind, arg):
    ls = text.splitlines()
    if kind == 'table': return [l for l in ls if l.startswith('|')]
    if kind == 'section':
        out, on = [], False
        for l in ls:
            if l.startswith('## '): on = l.strip() == arg; continue
            if on and l.strip(): out.append(l)
        return out
    return [l for l in ls if l.strip()]


def git(root, *a, timeout=120):
    return subprocess.run(['git', '-C', str(root), *a], capture_output=True, text=True, timeout=timeout)


def have_ref(root):
    return git(root, 'rev-parse', '-q', '--verify', f'{REF}^{{commit}}').returncode == 0


def baseline(root):
    out = {}
    p = pathlib.Path(root) / 'tests/append_only_baseline.txt'
    if p.exists():
        for l in p.read_text().splitlines():
            parts = l.split()
            if len(parts) == 2 and not l.startswith('#'): out[parts[0]] = parts[1]
    return out


def compare(main_lines, work_lines):
    """-> '' or the plain reason."""
    n = len(main_lines)
    if work_lines[:n] == main_lines: return ''
    missing = [l for l in main_lines if l not in work_lines]
    if missing: return f'{len(missing)} line(s) that are on main are gone or changed, e.g.: {missing[0][:120]}'
    if sorted(main_lines) == sorted(work_lines[:n]) or all(l in work_lines for l in main_lines): return 'the lines that are on main are in a different ORDER (or a new line was put in the middle: new lines go at the end)'
    return 'the lines that are on main differ from this copy'


def check(root=ROOT, files=FILES):
    """-> list of problems (empty = pass)."""
    root = pathlib.Path(root)
    if not have_ref(root):
        try: git(root, 'fetch', '-q', 'origin', 'main', timeout=90)
        except subprocess.TimeoutExpired: pass
    if not have_ref(root):
        return [f'append-only check: cannot read {REF} (it is not here and "git fetch origin main" did not bring it). I will not skip this check: run  git fetch origin main  and try again.']
    base = baseline(root)
    problems = []
    for path, (kind, arg) in files.items():
        if git(root, 'cat-file', '-e', f'{REF}:{path}').returncode != 0: continue          # not on main yet: a new file, nothing to protect
        blob = subprocess.run(['git', '-C', str(root), 'show', f'{REF}:{path}'], capture_output=True).stdout
        wp = root / path
        if base.get(path) == hashlib.sha256(blob).hexdigest():                               # the one-time exception ...
            # ... but only while it is NEEDED (G19, 15 Dec 2026): if no old row of the file differs from main's, the line exempts nothing and,
            # after the merge, would keep the file exempt for ever (main's copy would still match). Report it so it gets deleted.
            if wp.exists() and not compare(lines_of(blob.decode('utf-8', 'replace'), kind, arg), lines_of(wp.read_text(errors='replace'), kind, arg)):
                problems.append(f'{path}: useless exemption in tests/append_only_baseline.txt (no old row of it differs from {REF}); delete that line, or the file stays exempt for ever after the merge.')
            continue
        if not wp.exists():
            problems.append(f'{path}: is on {REF} but missing here. It is history: never delete it.'); continue
        why = compare(lines_of(blob.decode('utf-8', 'replace'), kind, arg), lines_of(wp.read_text(errors='replace'), kind, arg))
        if why: problems.append(f'{path}: {why}. Append-only: add new lines at the end, never edit old ones. If main moved ahead, merge it (bash scripts/merge_main.sh); if you merged by hand, move your own new lines below the ones from main.')
    return problems


if __name__ == '__main__':
    # ---- the rule itself, on scratch repositories ----
    fails = []
    def expect(name, got, want_fail, needle=''):
        ok = bool(got) == want_fail and (not needle or any(needle in g for g in got))
        if not ok: fails.append(f'{name}: {got}')
        print(('ok   ' if ok else 'FAIL ') + name)
    def sh(cwd, *a): subprocess.run(['git', '-C', str(cwd), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True)
    CSV = 'a,b\nr1,1\nr2,2\nr3,3\n'
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); bare, work = t / 'o.git', t / 'w'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(bare)], check=True); work.mkdir(); sh(work, 'init', '-q', '-b', 'main')
        (work / 'evals').mkdir(); (work / 'evals/gate_log.csv').write_text(CSV); (work / 'memory').mkdir()
        (work / 'memory/APPROVALS.md').write_text('# A\n| date | video |\n|---|---|\n| d1 | v1 |\n| d2 | v2 |\n')
        (work / 'memory/CORRECTIONS.md').write_text('# C\n\n' + HEAD + '\n- w1\n- w2\n\n## Unverified\n- u1\n')
        (work / 'tests').mkdir(); sh(work, 'add', '-A'); sh(work, 'commit', '-qm', 'base'); sh(work, 'remote', 'add', 'origin', str(bare)); sh(work, 'push', '-q', 'origin', 'main')
        sh(work, 'switch', '-q', '-c', 'feat')
        F = {k: v for k, v in FILES.items() if k != 'sessions/costs.csv'}
        gl = work / 'evals/gate_log.csv'
        expect('unchanged copy passes', check(work, F), False)
        real = (ROOT / 'memory/CORRECTIONS.md').read_text()          # G6: the protected section of the REAL file is not empty (the old heading matched nothing)
        expect('the real memory/CORRECTIONS.md has protected lines under the heading', [] if lines_of(real, 'section', HEAD) else ['no lines under the heading'], False)
        gl.write_text(CSV + 'r4,4\n'); expect('a new LAST row passes', check(work, F), False)
        gl.write_text('a,b\nrX,1\nr2,2\nr3,3\n'); expect('a changed old row fails', check(work, F), True, 'gate_log.csv')
        gl.write_text('a,b\nr1,1\nr3,3\n'); expect('a removed row fails', check(work, F), True, 'gone or changed')
        gl.write_text('a,b\nr2,2\nr1,1\nr3,3\n'); expect('a reordered row fails', check(work, F), True, 'ORDER')
        gl.write_text('a,b\nr1,1\nrNEW,9\nr2,2\nr3,3\n'); expect('a new row put in the MIDDLE fails', check(work, F), True, 'ORDER')
        gl.write_text(CSV); (work / 'memory/APPROVALS.md').write_text('# A\n| date | video |\n|---|---|\n| d1 | v1 |\n| d2 | v2 |\n| d3 | v3 |\n'); expect('a new approval row at the end passes', check(work, F), False)
        (work / 'memory/APPROVALS.md').write_text('# A\n| date | video |\n|---|---|\n| d1 | FORGED |\n| d2 | v2 |\n'); expect('an edited approval row fails', check(work, F), True, 'APPROVALS.md')
        (work / 'memory/APPROVALS.md').write_text('# A\n| date | video |\n|---|---|\n| d1 | v1 |\n| d2 | v2 |\n')
        (work / 'memory/CORRECTIONS.md').write_text('# C\n\n' + HEAD + '\n- w1\n- w2\n- w3\n\n## Unverified\n- uX\n'); expect("a new correction at the end passes (the Unverified section is not protected)", check(work, F), False)
        (work / 'memory/CORRECTIONS.md').write_text('# C\n\n' + HEAD + '\n- w1 tidied\n- w2\n\n## Unverified\n- u1\n'); expect("a tidied word of Albert's fails", check(work, F), True, 'CORRECTIONS.md')
        (work / 'memory/CORRECTIONS.md').write_text('# C\n\n' + HEAD + '\n- w1\n- w2\n\n## Unverified\n- u1\n')
        (work / 'memory/APPROVALS.md').unlink(); expect('a deleted file that is on main fails', check(work, F), True, 'missing here')
        sh(work, 'checkout', '--', 'memory/APPROVALS.md')
        (work / 'sessions').mkdir(); (work / 'sessions/costs.csv').write_text('x\ny\n'); expect('a file that is NEW on the branch passes', check(work, FILES), False)
        # the one-time baseline: while main's copy has that hash, a changed old row is allowed; with another hash it is not
        gl.write_text('a,b\nrX,1\nr2,2\nr3,3\n')
        h = hashlib.sha256(CSV.encode()).hexdigest()
        (work / 'tests/append_only_baseline.txt').write_text(f'# note\nevals/gate_log.csv {h}\n'); expect('baseline: main still has the pinned hash -> not compared', check(work, F), False)
        (work / 'tests/append_only_baseline.txt').write_text(f'evals/gate_log.csv {"0" * 64}\n'); expect('baseline: main no longer has that hash -> compared', check(work, F), True)
        # G19: a baseline line whose hash equals main's AND whose file has no changed old rows is a useless exemption
        gl.write_text(CSV)
        (work / 'tests/append_only_baseline.txt').write_text(f'evals/gate_log.csv {h}\n'); expect('baseline: matches main but no old row changed -> useless exemption reported', check(work, F), True, 'useless exemption')
        (work / 'tests/append_only_baseline.txt').write_text(f'evals/gate_log.csv {"0" * 64}\n'); expect('baseline: a non-matching line on an unchanged file is harmless', check(work, F), False)
        gl.write_text('a,b\nrX,1\nr2,2\nr3,3\n')      # the changed old row is back for the next cases
        # origin/main unreadable and not fetchable
        sh(work, 'update-ref', '-d', 'refs/remotes/origin/main'); sh(work, 'remote', 'set-url', 'origin', str(t / 'nowhere.git'))
        r = check(work, F); expect('origin/main missing and not fetchable fails with a plain message', r, True, 'cannot read origin/main')
        sh(work, 'remote', 'set-url', 'origin', str(bare)); expect('origin/main missing but fetchable is fetched and the check runs', check(work, F), True, 'gate_log.csv')
    # ---- the real repository ----
    real = check(ROOT)
    for p in real: print(p)
    print('\n'.join(fails) if fails else 'append-only: the rule works' + ('; this copy keeps every protected line' if not real else ''))
    sys.exit(1 if fails or real else 0)
