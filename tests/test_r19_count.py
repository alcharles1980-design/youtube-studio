"""R19a count (unique_images.py, r19 mode): 8 different images a paragraph on average, none under 6, target 16, no faster cutting; scope (pytest). Holds PILOT_LESSONS PL180 and PL183."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))
import unique_images as u, imagery_plan as ip


def plan(per, hold=3.0):
    """per = images in each paragraph; one image a step, hold seconds each."""
    out, t = [], 0.0
    for pp, n in enumerate(per):
        for k in range(n): out.append({'p': pp, 'j': k, 't0': t, 'dur': hold, 'images': [f'p{pp}_{k}']}); t += hold
    return out


def test_sixteen_a_paragraph_passes_clean():
    f, w, _ = u.analyse(plan([16, 16, 16]), r19=True)
    assert not f and not w, (f, w)


def test_eight_passes_but_warns_under_target():
    f, w, _ = u.analyse(plan([8, 8, 8]), r19=True)
    assert not f and any('COUNT' in x and 'target 16' in x for x in w), (f, w)


def test_average_under_8_fails():
    f, _, _ = u.analyse(plan([7, 7, 7]), r19=True)
    assert any('COUNT' in x and 'average' in x for x in f)


def test_one_paragraph_under_6_fails_even_with_a_good_average():
    f, _, _ = u.analyse(plan([14, 5, 14]), r19=True)
    assert any('paragraph 1 has 5' in x for x in f) and not any('on average' in x and 'COUNT' in x for x in f)


def test_cutting_faster_fails():
    f, _, _ = u.analyse(plan([16, 16], hold=1.5), r19=True)
    assert any('changed too fast' in x for x in f)


def test_multi_image_step_is_legal():
    # 16 images shown as 4 steps of a 4-picture wall, each held 4 s: no fast cutting
    st = [{'p': 0, 'j': k, 't0': 4.0 * k, 'dur': 4.0, 'images': [f'w{k}_{m}' for m in range(4)]} for k in range(4)]
    f, w, _ = u.analyse(st, r19=True)
    assert not f, f


def test_old_mode_does_not_apply_r19():
    f, w, _ = u.analyse(plan([5, 5, 5]), r19=False)
    assert not any('COUNT' in x for x in f + w) and any('WARN under 8' in x for x in w)


def test_scope_dates_and_spacex_version(tmp_path):
    mk = lambda n: (tmp_path / n).mkdir(parents=True, exist_ok=True) or (tmp_path / n)
    assert ip.r19_video(mk('2026-12-21-new')) and not ip.r19_video(mk('2026-12-14-old'))
    sp = mk('2026-12-17-spacex-filings-story'); assert not ip.r19_video(sp)                       # v4 (no version): not strict
    (sp / 'visuals').mkdir(); (sp / 'visuals/imagery.json').write_text(json.dumps({'version': 'v4'})); assert not ip.r19_video(sp)
    (sp / 'visuals/imagery.json').write_text(json.dumps({'version': 'v5'})); assert ip.r19_video(sp) and ip.r18_video(sp)
    o = mk('2026-12-18-optin'); (o / 'status.md').write_text('R19: strict\n'); assert ip.r19_video(o)
    assert ip.r19_video(ROOT / 'content/2026-12-17-spacex-filings-story')                       # the SpaceX content in this repo records version v5: strict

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

