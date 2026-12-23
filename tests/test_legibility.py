"""On-screen words are big enough for a phone and stay long enough to read (pipeline/qa/legibility.py). Run: python3 tests/test_legibility.py"""
import importlib.util, json, pathlib, shutil, sys, tempfile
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

def test_legibility_only_warns_whatever_the_date(tmp):
    d = {'screens': [scr(0, .5, ('tiny words that fly past quickly', 20))], 'unread_pictures': []}
    for date in ('2026-12-22', '2026-12-23', '2027-03-01'):
        v = pathlib.Path(tmp) / f'{date}-t'; v.mkdir()
        assert {s for s, _ in C.judge(v, d)[0]} == {'WARN'}, C.judge(v, d)[0]

def test_never_measured_is_not_a_pass(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    res = C.check(v, work_dir=tmp); assert [s for s, _ in res] == ['WARN'] and 'never measured' in res[0][1], res

def test_a_measurement_of_other_drawing_code_does_not_count(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    out = pathlib.Path(tmp) / 'pictures_r1'; out.mkdir()
    d = {'video': v.name, 'source_sha': C.source_sha(v), 'unread_pictures': [], 'screens': [scr(0, 9, ('BIG NEWS', 78))]}
    (out / 'legibility.json').write_text(json.dumps(d))
    assert [s for s, _ in C.check(v, work_dir=tmp)] == ['PASS'], C.check(v, work_dir=tmp)
    (v / 'visuals/spec.py').write_text('SPEC = [1]\n')
    res = C.check(v, work_dir=tmp); assert [s for s, _ in res] == ['WARN'] and 'differ from those measured' in res[0][1], res

def measured(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'visuals/spec.py').write_text('SPEC = []\n'); (v / 'visuals/scene_plan.json').write_text('{"bg": 1}'); (v / 'voice/sentences.json').write_text('[{"t0": 0, "dur": 2}]')
    out = pathlib.Path(tmp) / 'pictures_r1'; out.mkdir()
    (out / 'legibility.json').write_text(json.dumps({'video': v.name, 'source_sha': C.source_sha(v), 'unread_pictures': [], 'screens': [scr(0, 9, ('BIG NEWS', 78))]}))
    assert [s for s, _ in C.check(v, work_dir=tmp)] == ['PASS'], C.check(v, work_dir=tmp)
    return v

def stale(v, tmp): return 'differ from those measured' in C.check(v, work_dir=tmp)[0][1]

def test_new_voice_timings_or_scene_data_make_the_measurement_stale(tmp):
    for i, (f, new) in enumerate((('voice/sentences.json', '[{"t0": 0, "dur": 3}]'), ('voice/hook_durs.json', '{"durs": [1]}'), ('visuals/scene_plan.json', '{"bg": 2}'), ('visuals/weak_pairs.json', '["a"]'))):
        d = pathlib.Path(tmp) / str(i); d.mkdir(); v = measured(d)
        (v / f).write_text(new); assert stale(v, d), f

def test_reindented_json_and_the_exception_file_do_not_make_it_stale(tmp):
    v = measured(tmp)
    (v / 'voice/sentences.json').write_text('[\n{\n"dur": 2,\n"t0": 0}\n]')
    (v / 'visuals/picture_checks_ok.yaml').write_text('legibility: {}\n'); (v / 'visuals/jobs.yaml').write_text('- id: x\n')
    assert not stale(v, tmp), C.check(v, work_dir=tmp)

def test_every_finding_has_a_reviewed_exception(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True)
    d = {'screens': [scr(0, 9, ('MIDDLE SIZE ONLY', 40), ('Source: SpaceX', 24))], 'unread_pictures': ['cv_x_0']}
    res = C.judge(v, d)[0]; assert len(res) == 2 and any('no text of' in m for _, m in res) and any('cv_x_0' in m for _, m in res), res
    C.write_report(v, d, tmp); assert '| no headline: MIDDLE SIZE ONLY |' in (pathlib.Path(tmp) / 'legibility.md').read_text()
    ok = v / 'visuals/picture_checks_ok.yaml'
    ok.write_text('legibility:\n  "no headline: MIDDLE SIZE ONLY": {reason: short}\n  cv_x_0: {reason: short}\n'); assert len(C.judge(v, d)[0]) == 2
    ok.write_text('legibility:\n  "no headline: MIDDLE SIZE ONLY": {reason: a quiet screen is wanted here}\n  cv_x_0: {reason: this picture has no words in it}\n')
    assert [s for s, _ in C.judge(v, d)[0]] == ['PASS'], C.judge(v, d)[0]

def test_report_numbers_in_source_lines(tmp):
    for t in ('NASA SP-2014-617, CHAPTER 5', 'NASA SP-2014-617', 'see NASA TM-104798', 'GAO-21-330 report', 'SpaceX 424B4, 11 Jun 2026', 'NASA CR-2011-217'):
        assert C.is_source({'t': t}), t
    for t in ('NASA PAID $396M', 'SP-500 MEMBERS', 'CHAPTER 5'): assert not C.is_source({'t': t}), t
    assert not C.analyse([scr(0, 9, ('BIG', 78), ('NASA SP-2014-617, CHAPTER 5', 28))])['small']

def test_the_page_run_writes_where_the_check_reads(tmp):
    v = pathlib.Path(tmp) / '2026-12-23-t'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    real_measure, real_root = C.measure, C.pc.ROOT
    (pathlib.Path(tmp) / 'pipeline/qa').mkdir(parents=True); shutil.copy(ROOT / 'pipeline/qa/picture_targets.json', pathlib.Path(tmp) / 'pipeline/qa')
    def fake(video, page, out, source=None):
        d = {'video': v.name, 'source_sha': C.source_sha(video), 'unread_pictures': [], 'screens': [scr(0, 9, ('BIG NEWS', 78))]}
        pathlib.Path(out).mkdir(parents=True, exist_ok=True); (pathlib.Path(out) / 'legibility.json').write_text(json.dumps(d)); return d
    C.measure, C.pc.ROOT = fake, pathlib.Path(tmp)
    try:
        assert C.main([str(v), '--page', 'page.html']) == 0
        assert [s for s, _ in C.check(v)] == ['PASS'], C.check(v)
    finally: C.measure, C.pc.ROOT = real_measure, real_root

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
