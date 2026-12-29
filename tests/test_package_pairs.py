"""pipeline/qa/package_check.py: each title is read together with its thumbnail (problem P104, 28 Dec 2026: "$19.6 billion" in the title beside MUSK'S AI BILL read as
a $19.6 billion AI bill; AI was $16.4 billion), and pipeline/qa/ai_tells.py lists spoken paragraphs over 120 words. Run: python3 tests/test_package_pairs.py"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent


def lines(title, thumb, **m):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'metadata.json').write_text(json.dumps(dict(dict(title=title, thumbnail_text=thumb, title_b='Who Pays for SpaceX?', thumbnail_b_text="MUSK'S AI BILL", name_in_thumbnails='MUSK'), **m)))
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/package_check.py'), d], capture_output=True, text=True, timeout=120)
        assert ' WARN' in r.stdout.splitlines()[-1], r.stdout + r.stderr      # it ran to its end
        return [l for l in r.stdout.splitlines() if 'read as one line' in l]


def test_a_money_figure_on_one_half_only_is_a_warning():
    for t, w, want in (('How SpaceX Made $19.6 Billion', "MUSK'S AI BILL", 'title'), ('Who Pays for SpaceX?', "MUSK'S / $176 BILLION", 'thumbnail'), ('How It Made $19 Billion', "MUSK'S $16 BILLION", 'title')):
        l = lines(t, w)[0]; assert l.startswith('WARN') and f'figure of the {want} is not' in l, l


def test_a_pair_with_no_figure_or_the_same_one_passes():
    for t, w in (('How SpaceX Makes Money in 2026', "MUSK'S PROFIT ENGINE"), ('How It Made $19 Billion', "MUSK'S $19 BILLION")):
        l = lines(t, w)[0]; assert l.startswith('PASS') and t in l, l


def test_the_pairs_are_the_ones_of_the_ab_test():
    ab = {'pair_1': {'title': 'title', 'thumbnail': 'thumbnail_b'}, 'pair_2': {'title': 'title_b', 'thumbnail': 'thumbnail'}}
    l = lines('How SpaceX Made $19.6 Billion', "MUSK'S PROFIT ENGINE", ab_test=ab); assert len(l) == 2 and 'AI BILL' in l[0] and l[0].startswith('WARN') and l[1].startswith('PASS'), l


def test_a_long_paragraph_is_listed():
    for n, want in ((121, 1), (120, 0)):
        with tempfile.TemporaryDirectory() as d:
            s = pathlib.Path(d) / 'script.md'; s.write_text('## Hook\n[n] ' + 'word ' * (n - 1) + 'end.\n[n] A short one here.\n')
            out = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(s)], capture_output=True, text=True, timeout=120).stdout
            assert f'spoken paragraphs over 120 words: {want} ' in out and (f'{n} words: word' in out) is bool(want), out[:1500]


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
