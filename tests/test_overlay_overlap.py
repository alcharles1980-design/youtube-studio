"""Tests for pipeline/qa/overlay_overlap.py (19 Dec 2026; chart title/subtitle rule 20 Dec 2026, PILOT_LESSONS 113): a stamp over the source line, over another stamp, off the 3 vh edge, on the Analyst, or in
the top band on a panel is a FAIL; a clean plan passes. Plain asserts; run: python3 tests/test_overlay_overlap.py"""
import pathlib, sys, tempfile, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import overlay_overlap as oo


def make(spec_body):
    d = pathlib.Path(tempfile.mkdtemp()); v = d / 'visuals'; (v / 'backgrounds').mkdir(parents=True)
    (v / 'spec.py').write_text(textwrap.dedent('''
        def stamp(t, x, y): return {'k': 'stamp', 't': t, 'x': x, 'y': y}
        def src(t): return {'k': 'src', 't': t}
        def face(): return {'k': 'face', 'f': 'calm'}
        ''') + textwrap.dedent(spec_body))
    return d


def fails(spec_body):
    return [m for s, w, m in oo.check(make(spec_body), panel_names={'tbl'}) if s == 'FAIL']


def test_clean():
    assert not fails("SPEC = [dict(bg='x', steps=[[stamp('OUR ARITHMETIC', 130, 700), src('Source: a')]])]")


def test_two_stamps_overlap():
    assert fails("SPEC = [dict(bg='x', steps=[[stamp('ONE STAMP HERE', 130, 700), stamp('TWO STAMP HERE', 200, 720)]])]")


def test_source_line():
    assert fails("SPEC = [dict(bg='x', steps=[[stamp('A LONG STAMP LINE OF WORDS', 900, 930), src('Source: SpaceX 424B4 (11 Jun 2026), Business; the contract terms')]])]")


def test_edge():
    assert fails("SPEC = [dict(bg='x', steps=[[stamp('TOO FAR RIGHT STAMP LINE', 1500, 700)]])]")
    assert fails("SPEC = [dict(bg='x', steps=[[stamp('TOO HIGH', 130, 10)]])]")


def test_face():
    assert fails("SPEC = [dict(bg='x', steps=[[face(), stamp('AT THE FACE', 1500, 700)]])]")


def test_panel_top_band():
    body = "SPEC = [dict(bg='x', steps=[[{'k': 'card', 'kick': '', 'x': 1, 'y': 1, 'big': '<img src=\"bg/cv_tbl_0.jpg\">'}, stamp('MEANS: X', 130, 32)]])]"
    assert any('panel' in m for m in fails(body))


def test_stamp_leaves_after_two():
    # only the last two stamps are up together: the first of three no longer counts against the third
    assert not fails("SPEC = [dict(bg='x', steps=[[stamp('ONE STAMP HERE', 130, 700)], [stamp('TWO STAMP HERE', 130, 500)], [stamp('THREE STAMP HERE', 130, 700)]])]")


def make_chart(spec_body):
    d = make(spec_body); (d / 'visuals/charts.py').write_text("def demo(stage):\n    im, d = screen(); title(d, 'A CHART TITLE'); sub(d, 'its subtitle line')\nCH = dict(demo=(demo, 2))\n")
    return d


def test_stamp_over_chart_subtitle():
    body = "SPEC = [dict(bg='ch_demo_0', steps=[[stamp('MEANS: SOMETHING', 200, 205)]])]"
    assert any('title or subtitle' in m for s, w, m in oo.check(make_chart(body), panel_names=set()))


def test_stamp_clear_of_chart_subtitle():
    body = "SPEC = [dict(bg='ch_demo_0', steps=[[stamp('MEANS: SOMETHING', 200, 700)]])]"
    assert not any('title or subtitle' in m for s, w, m in oo.check(make_chart(body), panel_names=set()))


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
