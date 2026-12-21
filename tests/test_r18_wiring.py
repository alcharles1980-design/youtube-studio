"""R18 scope and wiring: r18_video, contract_check.check_r18 (strict FAIL / advisory WARN), the precheck rows, the pictures pack's map.md lines (pytest)."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('pipeline/qa', 'pipeline/voice', 'pipeline/render/engine', 'scripts'): sys.path.insert(0, str(ROOT / d))
import contract_check as cc, imagery_plan as ip, precheck

PLAN = {'steps': [{'p': 0, 'j': 0, 't0': 0.0, 'dur': 9.0, 'images': ['a'], 'motion': 'static', 'layout': 'card'}, {'p': 1, 'j': 0, 't0': 9.0, 'dur': 9.0, 'images': ['a'], 'motion': 'static', 'layout': 'card'}]}


def mk(tmp, name, status=''):
    v = tmp / 'content' / name; (v / 'visuals').mkdir(parents=True); (v / 'visuals/imagery_plan.json').write_text(json.dumps(PLAN)); (v / 'status.md').write_text(status); return v


def test_scope(tmp_path):
    assert cc.r18_video(mk(tmp_path, '2026-12-21-new')) and not cc.r18_video(mk(tmp_path, '2026-12-14-old'))
    assert cc.r18_video(mk(tmp_path, '2026-12-18-opt', 'R18: strict\n'))                 # status.md opt-in
    v = mk(tmp_path, '2026-12-19-cfg'); (v / 'visuals/imagery.json').write_text('{"r18": "strict"}'); assert cc.r18_video(v)
    assert cc.r18_video(ROOT / 'content/2026-12-17-spacex-filings-story')                 # SpaceX after v3 (opt_in_videos)
    assert not cc.r18_video(ROOT / 'content/2026-12-14-nvidia-jensen-huang')


def run_r18(v, stage='render'):
    out = []; cc.check_r18(v, lambda l, m: out.append((l, m)), stage); return out


def test_strict_fails_and_advisory_warns(tmp_path):
    strict = run_r18(mk(tmp_path, '2099-01-01-new'))
    assert any(l == 'FAIL' and m.startswith('UNIQUE') for l, m in strict) and any(l == 'FAIL' and m.startswith('MOTION') for l, m in strict)
    old = run_r18(mk(tmp_path, '2026-12-14-old'))
    assert old and all(l == 'WARN' for l, _ in old) and 'advisory' in old[0][1]


def test_video_without_a_plan_is_skipped(tmp_path):
    v = tmp_path / '2099-01-01-x'; v.mkdir(); assert run_r18(v) == []


def test_precheck_has_the_r18_rows(tmp_path):
    v = mk(tmp_path, '2099-01-01-new'); (v / 'visuals/spec.py').write_text('SPEC=[]\n')
    names = [r[0] for r in precheck.checks(v, 'pictures')]
    for n in ('unique_images', 'archive_sources', 'motion_check', 'layout_variety', 'text_fit', 'clips_check', 'spend_check', 'ai_disclosure'): assert n in names, n


def test_pack_map_lines(tmp_path):
    import pictures_pack as pp
    v = mk(tmp_path, '2099-01-01-new'); out = tmp_path / 'out'; out.mkdir(); (out / 'map.md').write_text('# MAP\nPACE PASS\nINFO PASS\nFRAME PASS\nVARIETY PASS\nrest')
    pp.r18_into_map(v, tmp_path / 'work', out)
    t = (out / 'map.md').read_text().splitlines()
    assert [l.split()[0] for l in t[5:10]] == ['UNIQUE', 'ARCHIVE', 'MOTION', 'LAYOUT', 'TEXTFIT'] and t[-1] == 'rest' and t[5].startswith('UNIQUE FAIL')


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
