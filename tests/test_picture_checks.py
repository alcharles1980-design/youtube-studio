"""The three picture checks are wired into contract_check and the pictures pack (MASTER_PLAN phase 3). Run: python3 tests/test_picture_checks.py"""
import importlib.util, pathlib, shutil, sys, tempfile
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import contract_check as cc, pictures_pack as pack, ocr_check, note_match, legibility

FIX = ROOT / 'tests/fixtures/pictures'


def video(root, date='2026-12-23'):
    v = pathlib.Path(root) / f'{date}-t'; (v / 'visuals/backgrounds').mkdir(parents=True)
    shutil.copy(FIX / 'bonik.jpg', v / 'visuals/backgrounds/a.jpg')
    (v / 'visuals/image_notes.yaml').write_text("images:\n  a: {note: 'A bank counter.'}\n"); (v / 'visuals/spec.py').write_text('SPEC = []\n')
    ocr_check.CACHE = pathlib.Path(root) / 'ocr'; note_match.CACHE = pathlib.Path(root) / 'note'
    return v


def contract(v):
    out = []; cc.check_picture_content(v, lambda l, m: out.append((l, m))); return out


def test_contract_check_reports_all_three_as_fail_from_23_dec(tmp):
    out = contract(video(tmp))
    for label in ('OCR-PICTURES', 'PICTURE-NOTE', 'LEGIBILITY'):
        assert any(l == 'FAIL' and m.startswith(label) for l, m in out), (label, out)

def test_an_older_video_only_warns_and_one_without_notes_is_left_alone(tmp):
    out = contract(video(tmp, '2026-12-22'))
    assert out and {l for l, _ in out} == {'WARN'}, out
    v = pathlib.Path(tmp) / '2026-12-25-none'; v.mkdir(); assert contract(v) == []

def test_a_check_that_crashes_is_never_a_pass(tmp):
    v = video(tmp); (v / 'visuals/image_notes.yaml').write_text('images: [not, a, mapping]\n')
    out = contract(v); assert out and all(l == 'FAIL' for l, _ in out) and any('could not run' in m for _, m in out), out

def test_the_render_stage_calls_it(tmp):
    src = (ROOT / 'pipeline/qa/contract_check.py').read_text()
    stage = next(l for l in src.splitlines() if l.strip().startswith("if stage in ('render', 'upload'): check_pictures("))
    assert 'check_picture_content(v, add)' in stage

def test_the_pack_writes_the_three_lines_into_map_md(tmp):
    if importlib.util.find_spec('playwright') is None: print('skip: playwright is not installed (CI installs no browser)'); return
    v = video(tmp); out = pathlib.Path(tmp) / 'out'; out.mkdir(); work = pathlib.Path(tmp) / 'work'; work.mkdir()
    (out / 'map.md').write_text('# map\nPACE\nINFO\nFRAME\nVARIETY\nSHOTS\nrest\n')
    (work / 'page.html').write_text('<!doctype html><div id="s"></div><script>const BEATS=[], PARAS=[{"t0":0,"t1":1}];window.render=t=>{document.getElementById("s").innerHTML=\'<div style="font-size:20px">very small words</div>\'}</script>')
    real = note_match.clip_embedders
    note_match.clip_embedders = lambda: (lambda p: np.ones((len(p), 2)), lambda s: np.ones((len(s), 2)))
    try: assert pack.picture_checks_into_map(v, work, out) is False
    finally: note_match.clip_embedders = real
    t = (out / 'map.md').read_text().split('\n')
    assert [l.split()[:2] for l in t[6:9]] == [['OCR', 'FAIL'], ['NOTEMATCH', 'WARN'], ['LEGIBILITY', 'FAIL']], t
    for f in ('ocr_report.md', 'note_match.md', 'legibility.md', 'legibility.json'): assert (out / f).exists(), f
    assert 'picture_checks_into_map(p[\'copy\'], work, out, p[\'video\'])' in (ROOT / 'pipeline/qa/pictures_pack.py').read_text()


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d)
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'picture_checks test: all good'); sys.exit(1 if fails else 0)
