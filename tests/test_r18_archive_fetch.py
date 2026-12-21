"""scripts/archive_fetch.py (a stub): candidates and draft licence rows from a canned API answer; no network, nothing downloaded (pytest)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import archive_fetch as af, archive_sources

CANNED = {'collection': {'items': [
    {'data': [{'nasa_id': 'KSC-123', 'title': 'Falcon 9 launch', 'photographer': 'NASA/Joel Kowsky', 'media_type': 'image', 'date_created': '2020-05-30T00:00:00Z'}], 'links': [{'rel': 'preview', 'href': 'https://x/thumb.jpg'}]},
    {'data': [{'nasa_id': 'HQ-9', 'title': 'NASA meatball logo', 'media_type': 'image'}], 'links': []},
    {'data': [{'title': 'no id'}]}]}}


def test_search_uses_injected_fetch_only():
    urls = []
    items = af.search('falcon 9', 'image', 5, fetch=lambda u: urls.append(u) or CANNED)
    assert len(items) == 3 and urls[0].startswith('https://images-api.nasa.gov/search?') and 'q=falcon+9' in urls[0]


def test_candidates_carry_a_licence_row_and_logos_are_rejected():
    rows = af.candidates(CANNED['collection']['items'], '2026-12-20')
    assert len(rows) == 2 and rows[0]['id'] == 'nasa_ksc_123' and rows[0]['status'] == 'candidate' and rows[1]['status'].startswith('rejected')
    ok = {k: v for k, v in rows[0].items() if k not in ('status', 'verify', 'preview', 'date_created', 'kind')}
    f, _, _ = archive_sources.analyse([ok], ['nasa_ksc_123.jpg'], [], 'Image: NASA / NASA/Joel Kowsky')
    assert not f, f                                              # the draft row passes the archive check once it is in the description
    assert any('logo or insignia' in x for x in archive_sources.analyse([{k: v for k, v in rows[1].items() if k != 'status'}], [], [], None)[0])


def test_no_download_function_exists():
    assert not any('download' in n for n in dir(af) if callable(getattr(af, n)))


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
