"""No AI picture carries lettering nobody asked for (pipeline/qa/ocr_check.py). Run: python3 tests/test_ocr_check.py
The fixtures are small crops of SpaceX v4's own pictures: the words "BONIK", "CONRT" (tilted) and "I-LET" that reached a render."""
import pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import ocr_check as C

FIX = ROOT / 'tests/fixtures/pictures'


def video(root, pics, date='2026-12-23', notes=None, extra=''):
    v = pathlib.Path(root) / f'{date}-t'; (v / 'visuals/backgrounds').mkdir(parents=True)
    rows = []
    for i, f in pics.items():
        shutil.copy(FIX / f, v / 'visuals/backgrounds' / f'{i}.jpg')
        rows.append(f"  {i}: {{note: '{(notes or {}).get(i, 'A quiet desk.')}'}}")
    (v / 'visuals/image_notes.yaml').write_text('images:\n' + '\n'.join(rows) + '\n' + extra)
    C.CACHE = pathlib.Path(root) / 'cache'
    return v


def read(v):
    C.findings(v, read=True); return C.check(v)


def test_the_garbled_words_of_spacex_v4_are_caught(tmp):
    v = video(tmp, {'a': 'bonik.jpg', 'b': 'conrt.jpg', 'c': 'ilet.jpg'})
    f, unread = C.findings(v, read=True)
    words = {i: [x['word'].upper() for x in f.get(i, [])] for i in 'abc'}
    assert not unread and 'BONIK' in words['a'] and 'CONRT' in words['b'] and 'ILET' in words['c'], words
    assert [s for s, _ in C.check(v)] == ['FAIL'] * 3, C.check(v)

def test_a_blank_picture_passes(tmp):
    v = video(tmp, {'a': 'blank.jpg'})
    assert [s for s, _ in read(v)] == ['PASS'], C.check(v)

def test_a_word_the_note_asks_for_is_allowed(tmp):
    v = video(tmp, {'a': 'bonik.jpg'}, notes={'a': 'A bank front with the sign "BONIK" over the door.'})
    assert [s for s, _ in read(v)] == ['PASS'], C.check(v)
    assert C.allowed_words({'note': "the company's and the bank's doors"}) == set(), 'an apostrophe is not a quotation'

def test_older_video_only_warns_and_a_reviewed_word_needs_a_reason(tmp):
    v = video(tmp, {'a': 'bonik.jpg'}, date='2026-12-22')
    assert [s for s, _ in read(v)] == ['WARN'], C.check(v)
    ok = v / 'visuals/picture_checks_ok.yaml'
    ok.write_text('ocr:\n  a: {words: [BONIK], reason: short}\n'); assert [s for s, _ in C.check(v)] == ['WARN']
    ok.write_text('ocr:\n  a: {words: [BONIK], reason: the sign is wanted in this test}\n'); assert [s for s, _ in C.check(v)] == ['PASS']

def test_a_picture_never_read_or_missing_is_not_a_pass(tmp):
    v = video(tmp, {'a': 'blank.jpg'}, extra='  gone: {note: not on disk}\n')
    res = C.check(v)
    assert [s for s, _ in res] == ['FAIL', 'FAIL'] and 'not on this machine' in res[0][1] and 'never read' in res[1][1], res

def test_drawn_chart_pictures_are_not_read_and_one_sure_reading_is_not_enough(tmp):
    v = video(tmp, {'a': 'blank.jpg'}); shutil.copy(FIX / 'bonik.jpg', v / 'visuals/backgrounds/cv_x_0.jpg')
    assert list(__import__('pic_common').pictures(v)) == ['a']
    one = {'box': [0, 0, 50, 20], 'readings': [['ZORP', 'ZORP', 97, 'full1']]}
    assert C.legible(one) is None
    one['readings'].append(['ZORP', 'ZORP', 71, 'row0']); assert C.legible(one)[0] == 'ZORP'

def test_the_report_has_a_crop_for_every_finding(tmp):
    v = video(tmp, {'a': 'bonik.jpg'}); read(v); C.report(v, pathlib.Path(tmp) / 'out')
    assert (pathlib.Path(tmp) / 'out/ocr_crops/a_0.jpg').exists() and '| a | BONIK | invented |' in (pathlib.Path(tmp) / 'out/ocr_report.md').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d)
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'ocr_check test: all good'); sys.exit(1 if fails else 0)
