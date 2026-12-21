"""R19d shot_kind: labels, framing+kind rotation, 3 framings and 3 kinds a chapter (pytest). Holds PILOT_LESSONS PL182."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))
import shot_kind as sk

FR = ['wide', 'medium', 'close']; KI = ['photo', 'illustration', 'map', 'document', 'chart']


def lab(fr, ki): return {'framing': fr, 'place': 'outside', 'angle': 'ground', 'kind': ki, 'tone': 'warm'}


def build(combos, chapter='Chapter 1'):
    pics = [{'name': f'i{k}', 't0': 3.0 * k, 'order': k, 'chapter': chapter} for k in range(len(combos))]
    return pics, {f'i{k}': lab(*c) for k, c in enumerate(combos)}


GOOD = [(FR[k % 3], KI[(k // 3 + k) % 5]) for k in range(12)]


def test_pass():
    f, _, _ = sk.analyse(*build(GOOD)); assert not f, f


def test_missing_label_fails():
    pics, labs = build(GOOD); del labs['i2']; labs['i3'] = {'framing': 'wide'}
    f, _, _ = sk.analyse(pics, labs); assert any('no valid shot labels' in x and 'i2 (missing' in x for x in f), f


def test_value_outside_list_fails():
    pics, labs = build(GOOD); labs['i0']['framing'] = 'extreme-close'
    assert any("framing='extreme-close'" in x for x in sk.analyse(pics, labs)[0])


def test_same_combo_three_in_a_row_fails_two_is_legal():
    f, _, _ = sk.analyse(*build([('medium', 'map')] * 3 + GOOD)); assert any('medium map runs 3 pictures in a row' in x for x in f), f
    f, _, _ = sk.analyse(*build([('medium', 'map')] * 2 + GOOD)); assert not any('in a row' in x for x in f), f


def test_chapter_needs_three_framings_and_three_kinds():
    f, _, _ = sk.analyse(*build([('wide', 'photo'), ('close', 'photo'), ('wide', 'map'), ('close', 'map')]))
    assert any('2 framing(s)' in x for x in f) and any('2 kind(s)' in x for x in f)


def test_run_reads_labels_from_plan_and_scope(tmp_path):
    v = tmp_path / '2099-01-01-t'; (v / 'visuals').mkdir(parents=True)
    pics, labs = build(GOOD)
    steps = [{'p': 0, 'j': k, 't0': 3.0 * k, 'dur': 3.0, 'chapter': 'Chapter 1', 'images': [f'i{k}']} for k in range(12)]
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps, 'shots': labs}))
    assert not sk.run(v)[0] and sk.main([str(v), '--quiet']) == 0
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps}))              # no labels: strict FAIL
    assert sk.main([str(v), '--quiet']) == 1
    old = tmp_path / '2026-12-14-t'; (old / 'visuals').mkdir(parents=True); (old / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps}))
    assert sk.main([str(old), '--quiet']) == 0                                              # older video: WARN only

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

