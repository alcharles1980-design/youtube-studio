"""Review 9, second row D (21 Dec 2026): a review-pass tag such as 'pass 3 + letter + digit' in a test is read by rules.py and evals.catchers as a flaw id, so the rules view named the wrong checks.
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
    ids = [a + b for a, b in (('N', '1'), ('N', '3'), ('N', '5'), ('P', '1'), ('P', '2'), ('P', '3'), ('P', '4'))]      # built at run time: this file must not name a flaw id itself (review 10, second row)
    mine = ('test_cloud', 'test_depth_motion', 'test_no_external_fonts', 'test_no_bare_review_tags', 'test_local_render_smoke', 'test_chunks_key', 'test_watchdog')
    for i in ids:
        got = [c for c in evals.catchers(i) if c.startswith(mine)]
        assert not got, f'{i} is claimed by {got}'
    me = pathlib.Path(__file__).read_text()
    assert not [i for i in ids if re.search(rf'\b{i}\b', me)], 'this file names a flaw id: the catchers would read it'

if __name__ == '__main__':
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'no bare review tags test: all good'); sys.exit(1 if fails else 0)
