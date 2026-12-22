"""scripts/fix_rounds.py (rule Q4, PILOT_LESSONS 220): runs the real script in a scratch repo. After 2 failed fix rounds a patch to that area is refused until a reviewed redesign; other areas go on.
Mutation check: the same scenario against a copy with each guard removed must fail. Run: python3 tests/test_fix_rounds.py"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / 'scripts/fix_rounds.py').read_text()


def scenario(script_text):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        (d / 'scripts').mkdir(); (d / 'ops').mkdir(); (d / 'docs/redesign').mkdir(parents=True); (d / 'a').mkdir(); (d / 'b').mkdir()
        (d / 'scripts/fix_rounds.py').write_text(script_text); shutil.copy(ROOT / 'scripts/clock.py', d / 'scripts/clock.py')
        (d / 'ops/fix_areas.yaml').write_text('alpha: [a/*]\nbeta: [b/*]\n')
        (d / 'ops/fix_rounds.csv').write_text('date,area,event,real,findings,source,spec_sha\n')
        def g(*a): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()
        def fr(*a):
            r = subprocess.run([sys.executable, str(d / 'scripts/fix_rounds.py'), *a], cwd=d, capture_output=True, text=True, timeout=60); return r.returncode, r.stdout + r.stderr
        def commit(path, msg):
            (d / path).parent.mkdir(exist_ok=True); (d / path).write_text(msg); g('add', '-A'); g('commit', '-qm', msg)
        g('init', '-q', '-b', 'main'); g('add', '-A'); g('commit', '-qm', 'base'); base = g('rev-parse', 'HEAD'); g('switch', '-q', '-c', 'work')
        rep = d / 'r1.md'; rep.write_text('Area: alpha\n\n| # | Issue | Label |\n|---|---|---|\n| F1 | boom | REAL |\n| 2 | nit | cosmetic |\n')
        assert fr('log', '--report', str(rep))[0] == 0
        commit('a/x', 'fix one\n\nFixes: F1\nArea: alpha')
        rc, out = fr('check', '--base', base); assert rc == 0, 'the first fix passes: ' + out
        assert fr('log', '--area', 'alpha', '--real', '1', '--findings', 'F2', '--source', 'r2')[0] == 0
        commit('a/x', 'fix two\n\nFixes: F2')
        rc, out = fr('check', '--base', base); assert rc == 0, 'one failed fix round does not freeze: ' + out
        assert fr('log', '--area', 'alpha', '--real', '2', '--findings', 'F3', '--source', 'r3')[0] == 0
        rc, out = fr('check', '--base', base); assert rc == 1 and 'FROZEN' in out, 'two failed fix rounds freeze the area: ' + out
        fr('log', '--area', 'alpha', '--real', '0', '--source', 'r4'); rc, out = fr('check', '--base', base); assert rc == 1, 'a clean review never thaws a frozen area: ' + out
        # another area goes on
        g('add', '-A'); g('commit', '-qm', 'log rows'); g('switch', '-q', '-c', 'other', base); g('checkout', '-q', 'work', '--', 'ops/fix_rounds.csv'); g('commit', '-qm', 'log'); base2 = g('rev-parse', 'HEAD'); commit('b/y', 'beta work')
        rc, out = fr('check', '--base', base2); assert rc == 0, 'only the frozen area is frozen: ' + out
        commit('b/z', 'trailer\n\nArea: alpha'); rc, out = fr('check', '--base', base2); assert rc == 1, 'an Area: trailer counts as a patch: ' + out
        g('reset', '-q', '--hard', 'HEAD~1'); commit('b/y', 'x\n\nFixes: NEVER-LOGGED'); rc, out = fr('check', '--base', base2); assert rc == 1 and 'NEVER-LOGGED' in out, 'an unlogged finding is refused: ' + out
        g('reset', '-q', '--hard', 'HEAD~1')
        (d / 'ops/fix_rounds.csv').write_text('date,area,event,real,findings,source,spec_sha\n'); g('commit', '-qam', 'wipe')
        commit('a/x', 'sneak'); rc, out = fr('check', '--base', base2); assert rc == 1 and 'append-only' in out, 'removing rows to thaw is refused: ' + out
        g('switch', '-q', 'work')
        # redesign: not without a review, not with a stale one, yes with a matching one
        assert fr('redesign', 'alpha')[0] == 1, 'no spec'
        (d / "docs/redesign").mkdir(parents=True, exist_ok=True); (d / 'docs/redesign/alpha.md').write_text('new design'); assert fr('redesign', 'alpha')[0] == 1, 'spec without review'
        sha = fr('spec-sha', 'alpha')[1].strip()
        (d / 'docs/redesign/alpha.review.md').write_text(f'Reviewer: r\nSpec sha256: {sha}\nRedesign verdict: REJECT\n'); assert fr('redesign', 'alpha')[0] == 1, 'rejected'
        (d / 'docs/redesign/alpha.review.md').write_text(f'Reviewer: r\nSpec sha256: {"0" * 64}\nRedesign verdict: APPROVE\n'); assert fr('redesign', 'alpha')[0] == 1, 'approval of another text'
        (d / 'docs/redesign/alpha.review.md').write_text(f'Reviewer: r\nSpec sha256: {sha}\nRedesign verdict: APPROVE\n'); rc, out = fr('redesign', 'alpha'); assert rc == 0, out
        g('add', '-A'); g('commit', '-qm', 'redesign'); rc, out = fr('check', '--base', base); assert rc == 0, 'thawed after a reviewed redesign: ' + out
        # fail safe: unreadable log, unknown area, uncountable report
        assert fr('log', '--area', 'nope', '--real', '1', '--source', 's')[0] == 1
        rep.write_text('Area: beta\nall fine\n'); assert fr('log', '--report', str(rep))[0] == 1, 'an uncountable report is not logged as clean'
        (d / 'ops/fix_rounds.csv').write_text('garbage\n'); assert fr('check', '--base', base)[0] == 1, 'unreadable log refuses'
    finally: shutil.rmtree(d, ignore_errors=True)


MUTATIONS = {
    'freeze removed': ('return failed_rounds(rs, area) >= LIMIT', 'return False'),
    'append-only removed': ('if rs[:len(was)] != was:', 'if False:'),
    'unlogged finding allowed': ('if i not in logged:', 'if False:'),
    'review not required': ('if not approved(area, sha):', 'if False:'),
    'clean review thaws': ('elif n < LIMIT: n, seen', 'else: n, seen'),
}


def test_scenario(): scenario(SCRIPT)


def test_mutations_are_caught():
    for name, (old, new) in MUTATIONS.items():
        assert SCRIPT.count(old) == 1, f'mutation "{name}" no longer matches the script'
        try: scenario(SCRIPT.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def test_ship_calls_it(): assert 'scripts/fix_rounds.py check --base "$BASE"' in (ROOT / 'scripts/ship.sh').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'fix rounds test: all good'); sys.exit(1 if fails else 0)
