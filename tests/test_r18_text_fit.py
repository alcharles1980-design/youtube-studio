"""R18e text_fit: pure analysis, plus a real browser pass on a tiny page (pytest)."""
import pathlib, sys, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))

import text_fit as t

CARD = [100, 100, 500, 300]


def step(boxes, p=3, j=1): return {'p': p, 'j': j, 'boxes': boxes}


def test_pass():
    f, _, _ = t.analyse([step([{'text': 'A', 'box': [110, 110, 300, 150], 'container': CARD}, {'text': 'B', 'box': [110, 160, 300, 200], 'container': CARD}])])
    assert not f


def test_text_outside_container_fails_naming_paragraph_and_step():
    f, _, _ = t.analyse([step([{'text': 'TOO LONG TEXT', 'box': [110, 110, 620, 150], 'container': CARD}])])
    assert f and 'paragraph 3, step 1' in f[0] and 'TOO LONG TEXT' in f[0]


def test_two_texts_overlapping_names_both():
    f, _, _ = t.analyse([step([{'text': 'ONE', 'box': [110, 110, 300, 150], 'container': CARD}, {'text': 'TWO', 'box': [200, 120, 400, 160], 'container': CARD}])])
    assert any('"ONE" overlaps "TWO"' in x and 'paragraph 3, step 1' in x for x in f)


def test_off_page_fails():
    f, _, _ = t.analyse([step([{'text': 'EDGE', 'box': [1800, 1000, 1990, 1060], 'container': [0, 0, 1920, 1080]}])])
    assert any('off the page' in x for x in f)


PAGE = '''<html><body style="margin:0;width:1920px;height:1080px"><div id="r"></div><script>
function render(t){document.getElementById("r").innerHTML = t < 1
 ? '<div class="card" style="position:absolute;left:100px;top:100px;width:300px;height:100px;font:30px Arial"><div>HELLO</div><div>WORLD</div></div>'
 : '<div class="card" style="position:absolute;left:100px;top:100px;width:200px;height:60px;font:40px Arial"><span style="white-space:nowrap">THIS TEXT IS FAR TOO WIDE FOR IT</span></div>'
   + '<div style="position:absolute;left:150px;top:110px;font:40px Arial">OVER IT</div>';}
</script></body></html>'''


def test_browser_pass_finds_overflow_and_overlap(tmp_path):
    import importlib.util
    if importlib.util.find_spec('playwright') is None: print('skip: playwright is not installed (CI installs no browser)'); return
    page = tmp_path / 'page.html'; page.write_text(PAGE)
    v = tmp_path / '2099-01-01-t'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': [{'p': 0, 'j': 0, 't0': 0.0, 'dur': 0.5, 'images': ['a']}, {'p': 0, 'j': 1, 't0': 1.0, 'dur': 1.0, 'images': ['b']}]}))
    steps = t.measure(v, page, tmp_path / 'm.json')
    f, _, _ = t.analyse(steps)
    assert all('step 1' in x for x in f) and any('not inside its container' in x for x in f) and any('overlaps' in x for x in f), f
    assert not t.analyse([s for s in steps if s['j'] == 0])[0]


def test_run_without_measurement_fails(tmp_path):
    (tmp_path / 'WORK').mkdir(); v = tmp_path / 'content/2099-01-01-t'; v.mkdir(parents=True)
    f, _, _ = t.run(v, tmp_path / 'WORK')
    assert f and 'never measured' in f[0]
    p = tmp_path / 'WORK/pictures_a'; p.mkdir(); (p / 'textfit.json').write_text(json.dumps({'video': '2099-01-01-t', 'steps': []}))
    assert t.run(v, tmp_path / 'WORK')[0] == []




def test_sliding_band_partly_off_page_is_not_a_fault_but_still_checked_for_overlap():
    """20 Dec 2026 (SpaceX R18 body): the chapter band slides in from below the page; a sample taken mid-slide must not fail 'runs off the page'."""
    band = {'text': 'CHAPTER 4', 'slide': True, 'box': [110, 1017, 347, 1108], 'container': [0, 0, 1920, 1080]}
    f, _, _ = t.analyse([step([band])])
    assert not f
    other = {'text': 'SRC', 'box': [200, 1030, 500, 1070], 'container': [0, 0, 1920, 1080]}
    f, _, _ = t.analyse([step([band, other])])
    assert f and 'overlaps' in f[0]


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
