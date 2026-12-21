"""R18i ai_disclosure: passing and failing packages (pytest)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import ai_disclosure as d

LINE = 'Tick YouTube\'s "altered or synthetic content" box'


def test_not_needed_passes():
    assert d.analyse([], {}, 'x')[0] == [] and d.analyse([], {'ai_disclosure': True}, 'x')[1]


def test_needed_and_present_passes():
    assert not d.analyse(['2 AI video clip(s)'], {'ai_disclosure': True}, LINE.lower(), 'upload')[0]


def test_needed_without_flag_or_line_fails():
    f, _, _ = d.analyse(['1 realistic AI scene(s)'], {}, LINE.lower())
    assert any('no ai_disclosure: true' in x for x in f)
    f, _, _ = d.analyse(['1 realistic AI scene(s)'], {'ai_disclosure': True}, 'nothing about it')
    assert any('lacks the line' in x for x in f)


def test_package_not_written_yet_is_a_note_until_upload():
    f, w, _ = d.analyse(['a clip'], None, None, 'render')
    assert not f and w
    assert d.analyse(['a clip'], None, None, 'upload')[0]


def test_run_reads_files(tmp_path):
    v = tmp_path / 'v'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/clips.yaml').write_text('clips: [{id: c1}]\n'); (v / 'metadata.json').write_text('{}'); (v / 'UPLOAD.md').write_text('x')
    assert d.run(v)[0]
    (v / 'metadata.json').write_text('{"ai_disclosure": true}'); (v / 'UPLOAD.md').write_text(LINE)
    assert not d.run(v)[0]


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
