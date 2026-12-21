"""Review 9 D2 (21 Dec 2026): a review-pass tag such as 'pass 3 + letter + digit' in a test is read by rules.py and evals.catchers as a flaw id, so the rules view named the wrong checks.
No tests/ file may carry one outside the hf_rev<N>_<id> form."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
BARE = re.compile(r'\bpass\s+\d+(?:\s+|,\s*)(?:pass\s+\d+\s+)?[A-Z]\d+\b')

def test_no_bare_flaw_like_review_tags():
    bad = []
    for f in sorted((ROOT / 'tests').glob('*.py')):
        for n, l in enumerate(f.read_text().splitlines(), 1):
            if BARE.search(l): bad.append(f'{f.name}:{n}: {l.strip()[:90]}')
    assert not bad, 'rename to hf_rev<N>_<id>: ' + '; '.join(bad)

def test_review_tags_do_not_fool_the_catchers():
    sys.path.insert(0, str(ROOT / 'scripts')); import evals
    for i in ('N1', 'P1', 'P2', 'P3', 'P4', 'N3', 'N5'):
        got = [c for c in evals.catchers(i) if c.startswith('test_cloud') or c in ('test_depth_motion.py', 'test_no_external_fonts.py')]
        assert not got, f'{i} is claimed by {got}'

if __name__ == '__main__':
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'no bare review tags test: all good'); sys.exit(1 if fails else 0)
