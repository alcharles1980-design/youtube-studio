"""Still areas (MOTION), bare background (FRAME) and shot rotation (SHOTS) only advise on a film really filmed from visuals/SCENES.yaml (Albert, 29 Dec 2026 19:03 ET: "Ok").
Every other video, every other check and the drawing checks (no 3D, no flashing) block as before. No browser, no film."""
import json, pathlib, shutil, subprocess, sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
for p in ('pipeline/qa', 'pipeline/render', 'pipeline/cloudjobs', 'scripts', 'tests'): sys.path.insert(0, str(ROOT / p))
import contract_check, frame_fill, motion_check, pictures_pack, precheck, run_check, scene_plan, shot_kind
from test_scene_limits import chart, drawn, three, video

THREE = ('MOTION', 'FRAME', 'SHOTS')
BAD_STILLS = ['FAIL FRAME-FILL body/3.0s: bare 64%, cards 0 ; 64% of the frame is bare', 'FAIL FRAME-FILL body/9.0s: bare 59%, cards 0 ; bare', 'FRAME-FILL: FAIL: 4 stills, 2 FAIL, 0 WARN']


@pytest.fixture(autouse=True)
def here(tmp_path, monkeypatch):
    monkeypatch.setattr(scene_plan, 'WORK', tmp_path / 'WORK'); monkeypatch.setattr(contract_check, 'WORK_DIR', tmp_path / 'WORK')


def film(tmp, scene=True):
    """a strict video: filmed from its scene file, or (scene=False) with a SCENES.yaml beside a film that is not built from it."""
    v, _ = video(tmp, [three()], builder="open(video / 'visuals/SCENES.yaml')\n" if scene else 'nothing = 1\n')
    (v / 'visuals/panels.py').write_text('')
    return v


def findings(monkeypatch):
    monkeypatch.setattr(motion_check, 'run', lambda *a, **k: (['MOTION: still 2.2 s at 2.2 s', 'MOTION: still 4.2 s at 9 s'], [], 'MOTION: 1'))
    monkeypatch.setattr(shot_kind, 'run', lambda *a, **k: (['SHOTS: wide photo runs 3 pictures in a row'], [], 'SHOTS: 3'))
    monkeypatch.setattr(frame_fill, 'run', lambda *a, **k: (2, 0, 4, list(BAD_STILLS)))
    monkeypatch.setattr(contract_check, 'R18_CHECKS', [('MOTION', 'motion_check')]); monkeypatch.setattr(contract_check, 'R19_CHECKS', [('SHOTS', 'shot_kind')])


def gates(v):
    out = []; add = lambda l, m: out.append((l, m))
    contract_check.check_r18(v, add); contract_check.check_r19(v, add); contract_check.check_frame_variety(v, add)
    return out


def pack(tmp, v, lines):
    d = tmp / 'WORK/pictures_t'; d.mkdir(parents=True, exist_ok=True); (d / 'frame_fill.txt').write_text(f'video: {v.name}\n' + ''.join(x + '\n' for x in lines))


def about(out, label): return [(l, m) for l, m in out if m.startswith((label, f'NOTE {label}', f'PASS {label}'))]


def test_findings_only_advise_on_a_scene_film(tmp_path, monkeypatch):
    findings(monkeypatch); v = film(tmp_path); pack(tmp_path, v, BAD_STILLS); out = gates(v)
    for label, n in (('MOTION', 2), ('FRAME', 2), ('SHOTS', 1)):
        got = about(out, label)
        assert len(got) == 1 and got[0][0] == 'WARN' and got[0][1].startswith(f'NOTE {label}: {n} finding(s), not binding for scene films, Albert 29 Dec 2026'), (label, got)


def test_the_same_findings_fail_a_film_not_built_from_its_scene_file(tmp_path, monkeypatch):
    findings(monkeypatch); v = film(tmp_path, scene=False); pack(tmp_path, v, BAD_STILLS); out = gates(v)
    for label in THREE: assert any(l == 'FAIL' and m.startswith(label) for l, m in out), (label, out)
    assert not any('NOTE ' in m for _, m in out), out
    assert not any(scene_plan.advisory(v, x) for x in THREE)


def test_not_measured_only_advises_and_is_never_a_pass(tmp_path, monkeypatch):
    def boom(*a, **k): raise RuntimeError('no')
    findings(monkeypatch); monkeypatch.setattr(motion_check, 'run', boom); monkeypatch.setattr(shot_kind, 'run', boom)
    v = film(tmp_path); out = gates(v)      # no pack at all
    for label in THREE:
        got = about(out, label)
        assert len(got) == 1 and got[0][0] == 'WARN' and 'not measured' in got[0][1], (label, got)
    pack(tmp_path, v, [])      # a pack file with no measurement in it
    assert 'not measured' in about(gates(v), 'FRAME')[0][1]


def test_only_these_three_ever_advise(tmp_path):
    v = film(tmp_path)
    assert all(scene_plan.advisory(v, x) for x in THREE)
    assert not any(scene_plan.advisory(v, x) for x in ('UNIQUE', 'NEARCOPY', 'SCENES', 'ARCHIVE', 'TEXTFIT', 'PACE', 'INFO', 'VARIETY', 'CHART-COMPLETE', 'GRAPHIC-EMPTY', 'LAYOUT'))


@pytest.mark.parametrize('scene', [True, False])
def test_a_test_copy_is_judged_as_its_real_video(tmp_path, scene):
    v = film(tmp_path, scene); copy = v.parent / f'zz-{v.name}-pics'; shutil.copytree(v, copy)
    (copy / 'visuals/v5/build_scenes.py').write_text('nothing = 1\n' if scene else "open('SCENES.yaml')\n")      # the copy alone would say the opposite
    assert scene_plan.advisory(copy, 'FRAME') is scene


@pytest.mark.parametrize('bgm,why', [([{'k': 'bgm', 'img': 'pic1', 't0': 4, 'depth': 'd'}], 'depth or parallax'), ([{'k': 'bgm', 'img': 'other', 't0': 0.4}], 'flashing')])
def test_a_scene_film_with_3d_or_flashing_still_fails(tmp_path, bgm, why):
    _, v = drawn(tmp_path, [chart(0.2, 1.0)], bgm=bgm); (v / 'visuals/panels.py').write_text('')
    out = []; contract_check.check_frame_variety(v, lambda l, m: out.append((l, m)))
    assert scene_plan.advisory(v, 'MOTION') and any(l == 'FAIL' and why in m for l, m in out), out


def pack_map(tmp, v, monkeypatch):
    """the pictures pack's own three writers on a check copy of v -> (map.md text, their verdicts)."""
    copy = v.parent / f'zz-{v.name}-pics'; shutil.copytree(v, copy)
    work, out = tmp / 'packwork', tmp / 'packout'; work.mkdir(); out.mkdir(); (out / 'map.md').write_text('# map\n\n\n\n\n\n')
    ok = [pictures_pack.frame_into_map(copy, work, out), pictures_pack.r18_into_map(copy, work, out, v), pictures_pack.r19_into_map(copy, out, v)]
    return (out / 'map.md').read_text(), ok, out


def test_the_pictures_pack_notes_them_and_the_cloud_job_stays_green(tmp_path, monkeypatch):
    findings(monkeypatch)
    v = film(tmp_path); text, _, out = pack_map(tmp_path, v, monkeypatch)
    for label in THREE: assert f'\n{label} NOTE (' in text and f'\n{label} FAIL' not in text and f'\n{label} PASS' not in text, (label, text)
    assert 'MOTION NOTE (not measured' in text      # no probe film
    assert not [l for l in run_check.map_failures(text) if l.startswith(THREE)], run_check.map_failures(text)
    assert not [l for l in run_check.absent_lines(text) if l.startswith(THREE)], run_check.absent_lines(text)
    assert (out / 'frame_fill.txt').read_text().startswith(f'video: {v.name}\n')
    gone = '\n'.join(l for l in text.split('\n') if not l.startswith('FRAME '))
    assert any(l.startswith('FRAME NOT RUN') for l in run_check.absent_lines(gone))
    assert run_check.map_failures('FRAME NOTE (could not run)\nPACE FAIL x\nFRAME FAIL y\nTEXTFIT NOT RUN (z)') == ['PACE FAIL x', 'FRAME FAIL y', 'TEXTFIT NOT RUN (z)']


def test_a_pack_with_no_stills_or_a_crash_notes_frame_on_a_scene_film(tmp_path, monkeypatch):
    findings(monkeypatch); monkeypatch.setattr(frame_fill, 'run', lambda *a, **k: (1, 0, 0, ['FAIL FRAME-FILL: no stills found']))
    v = film(tmp_path); text, ok, out = pack_map(tmp_path, v, monkeypatch)
    assert 'FRAME NOTE (not measured' in text and ok[0] is True, text
    assert not (out / 'frame_fill.txt').exists()      # a pack that measured nothing is not the newest pack


def test_the_pictures_pack_still_fails_another_film(tmp_path, monkeypatch):
    findings(monkeypatch); v = film(tmp_path, scene=False); text, _, _ = pack_map(tmp_path, v, monkeypatch)
    assert '\nFRAME FAIL' in text and '\nSHOTS FAIL' in text and ' NOTE (' not in text, text
    assert any(l.startswith('FRAME FAIL') for l in run_check.map_failures(text))


@pytest.mark.parametrize('scene,code', [(True, 0), (False, 1)])
def test_precheck_is_green_when_nothing_else_fails(tmp_path, monkeypatch, scene, code):
    out = {'near_copy.py': 'FAIL NEARCOPY: a and b', 'motion_check.py': 'FAIL MOTION: still 2.2 s\nMOTION_CHECK: FAIL (1 FAIL, 0 WARN; R18 strict)', 'frame_fill.py': '\n'.join(BAD_STILLS),
           'shot_kind.py': 'FAIL SHOTS: wide runs 3\nSHOT_KIND: FAIL (1 FAIL, 0 WARN; R19 strict)'}
    def sh(cmd, env=None, timeout=300):
        name = pathlib.Path(str(cmd[1])).name
        text = '{"lines": []}' if name == 'contract_check.py' else out.get(name, 'SELFCHECK: PASS: 0 FAIL, 0 WARN' if name == 'screen_selfcheck.py' else 'ok')
        return subprocess.CompletedProcess(cmd, 1 if name in out else 0, text, ''), ''
    monkeypatch.setattr(shot_kind, 'run', lambda *a, **k: (['SHOTS: wide runs 3'], [], 'SHOTS: 3'))
    monkeypatch.setattr(precheck, 'sh', sh); monkeypatch.setattr(contract_check, 'newest_pack', lambda v: tmp_path)
    monkeypatch.setattr(precheck, 'ai_tells_ok', lambda o: True); monkeypatch.setattr(precheck, 'video_hash', lambda f: '')
    v = film(tmp_path, scene); (v / 'script.md').write_text('## Hook\n')
    assert precheck.main([str(v), '--stage', 'render']) == 1      # near_copy is not one of the three
    assert {n: s for n, s, *_ in precheck.run(v, 'render')}['near_copy'] == 'FAIL'
    del out['near_copy.py']
    if not scene: out['shot_kind.py'] = 'FAIL SHOTS: wide runs 3'
    assert precheck.main([str(v), '--stage', 'render']) == code
    rows = {n: s for n, s, *_ in precheck.run(v, 'render')}
    assert [rows[n] for n in ('motion_check', 'frame_fill', 'shot_kind')] == (['NOTE'] * 3 if scene else ['FAIL'] * 3), rows


P28 = 'v5: a setting belongs to one passage and never returns; used again: 1'


def v5_film(tmp, monkeypatch, scene=True):
    """a v5 film whose plan has both a P28 finding and a rotation finding (the real shot_kind.run)."""
    v = film(tmp, scene)
    monkeypatch.setattr(shot_kind, 'v5_of', lambda video: (True, None))
    monkeypatch.setattr(shot_kind, 'analyse', lambda *a, **k: (['SHOTS: wide photo runs 3 pictures in a row'], [], 'SHOTS: 3'))
    monkeypatch.setattr(shot_kind, 'v5_checks', lambda *a, **k: [P28])
    monkeypatch.setattr(contract_check, 'R19_CHECKS', [('SHOTS', 'shot_kind')])
    return v


def test_p28_still_blocks_and_is_said_first(tmp_path, monkeypatch):
    v = v5_film(tmp_path, monkeypatch); out = []
    contract_check.check_r19(v, lambda l, m: out.append((l, m)))
    assert out[0] == ('FAIL', f'SHOTS: {P28}'), out
    assert out[1][0] == 'WARN' and out[1][1].startswith('NOTE SHOTS: 1 finding(s)'), out
    s, d = precheck.shots(v); assert s == 'FAIL' and d.startswith(P28) and '1 NOTE' in d, (s, d)
    copy = v.parent / f'zz-{v.name}-pics'; shutil.copytree(v, copy); m = tmp_path / 'po'; m.mkdir(); (m / 'map.md').write_text('# map\n\n\n\n\n\n')
    pictures_pack.r19_into_map(copy, m, v); text = (m / 'map.md').read_text()
    line = next(l for l in text.split('\n') if l.startswith('SHOTS '))
    assert line.startswith('SHOTS FAIL (1 finding(s) that block, P28): v5:') and 'Also NOTE: 1' in line, line
    assert any(l.startswith('SHOTS FAIL') for l in run_check.map_failures(text))


def test_v5_checks_that_cannot_run_still_block(tmp_path, monkeypatch):
    v = v5_film(tmp_path, monkeypatch); monkeypatch.setattr(shot_kind, 'v5_checks', lambda *a, **k: 1 / 0)
    out = []; contract_check.check_r19(v, lambda l, m: out.append((l, m)))
    assert any(l == 'FAIL' and 'could not run' in m for l, m in out), out


@pytest.mark.parametrize('label,result', [('MOTION', (['MOTION: could not read the probe'], [], 'x')), ('MOTION', ([], [], 'MOTION: plan only')),
                                          ('SHOTS', ([], ['SHOTS: no pictures in the plan to judge'], 'SHOTS: nothing to read'))])
def test_could_not_read_nothing_judged_and_no_pack_are_notes_not_passes(tmp_path, monkeypatch, label, result):
    findings(monkeypatch); monkeypatch.setattr(motion_check if label == 'MOTION' else shot_kind, 'run', lambda *a, **k: result)
    got = about(gates(film(tmp_path)), label)
    assert len(got) == 1 and got[0][0] == 'WARN' and got[0][1].startswith(f'NOTE {label}: not measured'), got


def test_precheck_says_note_not_pass_when_motion_had_no_probe(tmp_path, monkeypatch):
    fn = precheck.tool('motion_check', 'motion_check.py', lambda v, c: [v])
    monkeypatch.setattr(precheck, 'sh', lambda *a, **k: (subprocess.CompletedProcess([], 0, 'WARN MOTION: no probe film given, so only the plan was read\nMOTION_CHECK: PASS', ''), ''))
    assert precheck.advises('MOTION', fn)(film(tmp_path), {})[0] == 'NOTE'


def test_the_pack_advises_on_the_three_only(tmp_path, monkeypatch):
    import unique_images
    findings(monkeypatch); monkeypatch.setattr(unique_images, 'run', lambda *a, **k: (['UNIQUE: a picture twice'], [], 'UNIQUE'))
    text, _, _ = pack_map(tmp_path, film(tmp_path), monkeypatch)
    assert '\nUNIQUE FAIL' in text and '\nUNIQUE NOTE' not in text, text
    assert not scene_plan.advisory(film(tmp_path / 'b'), 'ANYTHING')


if __name__ == '__main__': sys.exit(pytest.main([__file__, '-q']))
