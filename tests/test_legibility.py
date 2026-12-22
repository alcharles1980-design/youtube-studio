"""On-screen words are big enough for a phone and stay long enough to read (pipeline/qa/legibility.py). Run: python3 tests/test_legibility.py"""
import importlib.util, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import legibility as C


def scr(t, dur, *texts, p=0, src=False): return {'p': p, 't': t + dur - .02, 'dur': dur, 'pics': [], 'texts': [{'t': x, 'px': px, 'src': src} for x, px in texts]}


def test_small_text_and_a_screen_without_a_headline(tmp):
    r = C.analyse([scr(0, 9, ('BIG NEWS', 78), ('tiny label', 30), ('Source: SpaceX 424B4', 24)), scr(9, 9, ('MIDDLE SIZE ONLY', 40))])
    assert list(r['small']) == ['tiny label'] and len(r['no_headline']) == 1, r

def test_too_many_words_for_the_time(tmp):
    words = 'one two three four five six seven eight nine ten'
    r = C.analyse([scr(0, 1.5, (words, 78)), scr(1.5, 5, ('NEXT CARD', 78))])
    assert len(r['rushed']) == 1 and r['rushed'][0]['words'] == 10 and r['rushed'][0]['need'] == 3.0, r['rushed']

def test_words_that_stay_or_grow_or_return_are_read_once(tmp):
    words = 'one two three four five six seven eight nine ten'
    r = C.analyse([scr(0, 2, (words, 78)), scr(2, 2, (words, 78)), scr(4, .5, ('CUTAWAY', 78), p=0), scr(4.5, 1, (words, 78))])
    assert not [x for x in r['rushed'] if x['words'] == 10], r['rushed']
    assert not C.analyse([scr(0, 4, ('$1,767M', 78))])['rushed']

def test_strict_from_23_dec_and_warn_before(tmp):
    d = {'screens': [scr(0, .5, ('tiny words that fly past quickly', 20))], 'unread_pictures': []}
    for date, sev in (('2026-12-23', 'FAIL'), ('2026-12-22', 'WARN')):
        v = pathlib.Path(tmp) / f'{date}-t'; v.mkdir()
        assert {s for s, _ in C.judge(v, d)[0]} == {sev}, C.judge(v, d)[0]

def test_never_measured_is_not_a_pass(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    assert [s for s, _ in C.check(v, work_dir=tmp)] == ['FAIL']

def test_a_measurement_of_other_drawing_code_does_not_count(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    out = pathlib.Path(tmp) / 'pictures_r1'; out.mkdir()
    d = {'video': v.name, 'source_sha': C.source_sha(v), 'unread_pictures': [], 'screens': [scr(0, 9, ('BIG NEWS', 78))]}
    (out / 'legibility.json').write_text(__import__('json').dumps(d))
    assert [s for s, _ in C.check(v, work_dir=tmp)] == ['PASS'], C.check(v, work_dir=tmp)
    (v / 'visuals/spec.py').write_text('SPEC = [1]\n')
    res = C.check(v, work_dir=tmp); assert [s for s, _ in res] == ['FAIL'] and 'changed since' in res[0][1], res

def test_words_inside_drawn_pictures_are_recorded(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/scenes.py').write_text('STAGE = [0]; VAR = [0]\ndef backdrop(n, mode="wash"): raise SystemExit("the real backdrop is not needed")\n')
    (v / 'visuals/charts.py').write_text(
        'from PIL import Image, ImageDraw, ImageFont\nimport scenes\nCUR = [None]\n'
        'def one(stage):\n    im = scenes.backdrop("x"); d = ImageDraw.Draw(im); f = ImageFont.load_default(size=20); x = 10\n'
        '    for c in "SMALL PRINT": d.text((x, 5), c, font=f); x += d.textlength(c, font=f) + 4\n'
        '    d.text((10, 90), "BIG $5B", font=ImageFont.load_default(size=90)); return im\n'
        'CH = {"one": (one, 1)}\n')
    words, unread = C.picture_texts(v, {'cv_one_0', 'ch_one_1', 'cv_nothing_0', 'dish'})
    assert words['cv_one_0'] == [('SMALL PRINT', 20.0), ('BIG $5B', 90.0)] and words['ch_one_1'] == words['cv_one_0'] and unread == ['cv_nothing_0'], (words, unread)

def test_a_built_page_is_measured_and_words_under_a_full_picture_do_not_count(tmp):
    if importlib.util.find_spec('playwright') is None: print('skip: playwright is not installed (CI installs no browser)'); return
    v = pathlib.Path(tmp) / '2026-12-23-t'; v.mkdir()
    page = pathlib.Path(tmp) / 'page.html'
    page.write_text('<!doctype html><body style="margin:0;width:1920px;height:1080px;overflow:hidden"><div id="s"></div><script>\n'
                    'const BEATS=[{"para":0,"t0":0,"add":[]},{"para":0,"t0":2,"add":[]}], PARAS=[{"t0":0,"t1":8}], FACE=1;\n'
                    'window.render=function(t){document.getElementById("s").innerHTML=`<div style="position:absolute;top:10px;font-size:30px">hidden under the picture</div>`'
                    '+(t>=2?`<img style="position:absolute;left:0;top:0;width:1920px;height:1080px">`:"")+`<div style="position:absolute;top:200px;font-size:80px">SHOWN AT ${t<2?"FIRST":"LAST"}</div>`}\n</script>')
    d = C.measure(v, page, pathlib.Path(tmp) / 'out')
    got = [[x['t'] for x in s['texts']] for s in d['screens']]
    assert got == [['hidden under the picture', 'SHOWN AT FIRST'], ['SHOWN AT LAST']] and d['screens'][0]['texts'][0]['px'] == 30, d['screens']


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d)
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'legibility test: all good'); sys.exit(1 if fails else 0)
