"""R18b archive_sources: passing and failing sources rows (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import archive_sources as a

ALLOWED = a.licences()
OK = {'id': 'n1', 'url': 'https://images.nasa.gov/x', 'title': 'Falcon 9 launch', 'author': 'NASA', 'licence': 'NASA public domain', 'credit_line': 'Image: NASA', 'date_fetched': '2026-12-20', 'chapter': 1}
DESC = 'Credits: Image: NASA'


def run(items, files=('n1.jpg',), steps=(), desc=DESC, stage='render'): return a.analyse(items, list(files), list(steps), desc, stage, allowed=ALLOWED)


def test_pass():
    f, w, _ = run([OK], steps=[{'p': 1, 'chapter': 'Chapter 1: Paid', 'real_subjects': ['rocket']}])
    assert not f and not w, (f, w)


def test_file_without_row_and_missing_field():
    f, _, _ = run([dict(OK, author='')], files=('n1.jpg', 'n2.jpg'))
    assert any('n2.jpg has no row' in x for x in f) and any('missing author' in x for x in f)


def test_licence_not_allowed():
    f, _, _ = run([dict(OK, licence='All rights reserved')])
    assert any('not in channel/licences_allowed.yaml' in x for x in f)
    assert not run([dict(OK, licence='CC BY 4.0')])[0]


def test_logo_and_endorsement():
    assert any('logo or insignia' in x for x in run([dict(OK, title='NASA meatball logo')])[0])
    assert any('logo or insignia' in x for x in run([dict(OK, kind='insignia')])[0])
    assert any('endorsement' in x for x in run([dict(OK, credit_line='Image: NASA, endorsed by NASA')], desc='x endorsed by NASA')[0])


def test_credit_line_in_description():
    assert any('not in the package description' in x for x in run([OK], desc='nothing here')[0])
    f, w, _ = run([OK], desc=None)
    assert not f and w                                             # render stage: no description yet is a note
    assert any('no package description' in x for x in run([OK], desc=None, stage='upload')[0])


def test_real_subject_chapter_needs_an_item():
    st = [{'p': 3, 'chapter': 'Chapter 2: Orbit', 'real_subjects': ['dragon']}]
    f, _, _ = run([OK], steps=st)
    assert any('Chapter 2: Orbit' in x and '0 archive item' in x for x in f)
    assert not run([dict(OK, chapter=2)], steps=st)[0]


def test_run_reads_yaml(tmp_path):
    v = tmp_path / '2099-01-01-t'; (v / 'visuals/archive').mkdir(parents=True)
    (v / 'visuals/archive/n9.jpg').write_bytes(b'x'); (v / 'visuals/sources.yaml').write_text('items: []\n')
    assert any('n9.jpg has no row' in x for x in a.run(v)[0])


def test_nc_and_spacex_flickr_and_third_party_denied():
    for bad in (dict(OK, licence='CC BY-NC 2.0'), dict(OK, licence='CC BY-NC-SA 4.0'), dict(OK, url='https://www.flickr.com/photos/spacex/1/', licence='CC BY 2.0', credit_line='Image: SpaceX')):
        assert any('explicitly DENIED' in x for x in run([bad], desc='Image: SpaceX')[0]), bad
    f, _, _ = run([dict(OK, author='Getty Images', credit_line='Image: Getty')], desc='Image: Getty')
    assert any('third party' in x for x in f)
    assert not run([dict(OK, licence='CC BY 4.0', author='A. Person', credit_line='Image: A. Person / CC BY 4.0')], desc='Image: A. Person / CC BY 4.0')[0]


if __name__ == "__main__":
    # check_repo runs test files as scripts: run every test_ function, giving tmp_path a fresh folder (20 Dec 2026).
    import inspect, pathlib as _pl, tempfile as _tf, traceback as _tb
    _fails = 0
    for _n, _f in sorted(globals().items()):
        if _n.startswith("test_") and callable(_f):
            try:
                if "tmp_path" in inspect.signature(_f).parameters:
                    with _tf.TemporaryDirectory() as _d:
                        _f(tmp_path=_pl.Path(_d))
                else:
                    _f()
            except Exception:
                _fails += 1
                print(f"FAIL {_n}")
                _tb.print_exc()
    print(f"{__file__}: {_fails} failure(s)" if _fails else f"{__file__}: all good")
    raise SystemExit(1 if _fails else 0)
