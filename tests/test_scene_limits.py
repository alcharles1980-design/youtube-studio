"""The picture limits of a scene video (Albert, 28 Dec 2026 19:52 ET; pipeline/qa/scene_limits.py): every limit in both directions, on small fixtures
with a hand-written built page. No browser. One test runs pace_check on a 10 s still film (ffmpeg)."""
import json, pathlib, shutil, subprocess, sys
import numpy as np
import pytest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import layout_variety, pace_probe, plan_gate, scene_plan, unique_images, variety_check

BUILDER = "BUILDER = 'visuals/v5/build_scenes.py'\nSPEC = []\n"


def picture(dur, file=None, chart=None, panel=False, layout=None, tag=False):
    """one picture: dur s on screen; chart = delays of a full-frame chart's bars; panel = the same drawn over a sharp photo."""
    return dict(dur=dur, file=file, chart=chart, panel=panel, layout=layout or ('chart' if chart is not None and not panel else None), tag=tag)


def noise(seed): return Image.fromarray(np.random.default_rng(seed).integers(0, 255, (16, 16), np.uint8)).resize((160, 90), Image.NEAREST).convert('RGB')


def video(tmp, paragraphs, spec=BUILDER, builder="open(video / 'visuals/SCENES.yaml')\n", built=True, name='2026-12-30-limits'):
    """-> (video folder, work folder holding the built page)."""
    v = tmp / name; work = tmp / 'work'
    for d in (v / 'visuals/backgrounds', v / 'visuals/v5', work, tmp / 'WORK'): d.mkdir(parents=True, exist_ok=True)
    scenes, beats, t, n = [], [], 0.0, 0
    for p, pics in enumerate(paragraphs):
        rows = []
        for i, x in enumerate(pics):
            n += 1; file = x['file'] or f'pic{n}'; f = v / f'visuals/backgrounds/{file}.jpg'
            if not f.exists(): noise(n).save(f, quality=95)
            row = {'file': f'visuals/backgrounds/{file}.jpg', 'from_words': 'word', 'credit': 'ILLUSTRATION', 'text': {'type': 'label', 'words': 'word', 'arrives_on': 'word'}}
            add = [{'k': 'bgm', 'img': file, 't0': t}]
            if x['chart'] is not None:
                if x['panel']:      # a panel's own bars land together; anything later is another element of the page
                    add.append({'k': 'panel', 'mode': 'bars', 't0': t, 'items': [['a', 1, '1', 'cyan']]}); add += [{'k': 'tag', 't': 'word', 't0': t + d} for d in x['chart']]
                else: add.append({'k': 'gchart', 't0': t, 'items': [['a', 1, '1', 'cyan', d] for d in x['chart']]})
                if x['layout']: row.update(layout=x['layout'], graphic={'title': f'chart {n}', 'bars': []})
            if x['tag']: add.append({'k': 'tag', 't': 'word', 't0': t + 3.0})
            rows.append(row); beats.append({'t0': t, 'dur': x['dur'], 'id': f'p{p:02d}.1.{i}', 'add': add}); t += x['dur']
        scenes.append({'paragraph': p, 'scene': f'p{p:02d}.1', 'headline': 'word', 'source_line': '', 'pictures': rows})
    (v / 'visuals/SCENES.yaml').write_text(json.dumps({'scenes': scenes}))      # JSON is YAML
    (v / 'visuals/spec.py').write_text(spec)
    if builder is not None: (v / 'visuals/v5/build_scenes.py').write_text(builder)
    if built:
        (work / 'page.html').write_text('<script>const BEATS=' + json.dumps(beats) + ';</script>'); (work / 'meta.json').write_text('{"T0": 0.0}')
    return v, work


def judge(tmp, paragraphs, at='film', **kw):
    v, work = video(tmp, paragraphs, **kw)
    return unique_images.run(v, at=at, work=work)


def three(dur=4.0): return [picture(dur), picture(dur), picture(dur)]


@pytest.fixture(autouse=True)
def no_packs(tmp_path, monkeypatch): monkeypatch.setattr(scene_plan, 'WORK', tmp_path / 'WORK')      # never this machine's pictures packs


def test_three_a_paragraph_on_average_passes_and_states_the_numbers(tmp_path):
    f, w, i = judge(tmp_path, [three() + [picture(4)], [picture(4), picture(4)]])      # 4 and 2: an average, not each paragraph
    assert not f, f
    assert '3.00 different pictures a paragraph' in i and '6 scene pictures' in i and 'longest scene picture 4.00 s' in i and 'built page' in i, i


def test_under_three_on_average_fails(tmp_path):
    f, _, _ = judge(tmp_path, [three(), [picture(4), picture(4)]])
    assert any('2.50 different pictures a paragraph' in x for x in f), f


@pytest.mark.parametrize('second', ['same file', 'near copy'])
def test_a_scene_picture_used_twice_fails(tmp_path, second):
    name = 'again' if second == 'same file' else 'copy'
    v, work = video(tmp_path, [[picture(4, 'again'), picture(4), picture(4)], [picture(4), picture(4, name), picture(4)]])
    if second == 'near copy':
        noise(1).point(lambda x: min(255, x + 3)).save(v / 'visuals/backgrounds/copy.jpg', quality=80)
    f, _, _ = unique_images.run(v, work=work)
    want = 'used 2 times' if second == 'same file' else 'near-copies'
    assert any(want in x and 'scene picture' in x for x in f), f


def test_a_scene_picture_that_is_not_on_disk_is_not_a_pass(tmp_path):
    v, work = video(tmp_path, [three()])
    (v / 'visuals/backgrounds/pic2.jpg').unlink()
    f, _, _ = unique_images.run(v, work=work)
    assert any('reuse was not measured' in x for x in f), f


def test_graphics_may_share_a_backdrop(tmp_path):
    f, _, _ = judge(tmp_path, [[picture(4, 'sky', chart=[0.2]), picture(4), picture(4, 'sky', chart=[0.2])]])
    assert not f, f


@pytest.mark.parametrize('dur,ok', [(6.0, True), (6.1, False)])
def test_a_normal_picture_stays_up_to_six_seconds(tmp_path, dur, ok):
    f, _, _ = judge(tmp_path, [[picture(dur), picture(4), picture(4)]])
    assert (not f) if ok else any('scene picture p00.1.0' in x and '6.10 s' in x for x in f), f


@pytest.mark.parametrize('dur,ok', [(12.0, True), (12.1, False)])
@pytest.mark.parametrize('panel', [False, True])
def test_a_building_chart_stays_up_to_twelve_seconds(tmp_path, dur, ok, panel):
    f, _, i = judge(tmp_path, [[picture(dur, chart=[0.2, 4.0, 7.0], panel=panel), picture(4), picture(4)]])
    assert (not f) if ok else any('graphic p00.1.0' in x and 'at most 12 s' in x for x in f), (f, i)


@pytest.mark.parametrize('parts,ok', [([0.2, 3.5], True), ([0.2, 1.0], False), ([7.0], False)])
def test_a_chart_over_six_seconds_must_keep_building(tmp_path, parts, ok):
    f, _, _ = judge(tmp_path, [[picture(9.0, chart=parts), picture(4), picture(4)]])
    assert (not f) if ok else any('stops building' in x for x in f), f


def test_a_text_tag_does_not_make_a_photo_a_chart(tmp_path):
    f, _, _ = judge(tmp_path, [[picture(8.0, tag=True), picture(4), picture(4)]])
    assert any('scene picture p00.1.0' in x for x in f), f


def test_a_payer_already_shown_is_not_a_new_part():
    import scene_limits
    el = {'k': 'gwho', 't0': 1.0, 'items': [['a', '', 'c', 'lit', 5.0], ['b', '', 'c', 'new', 7.0]]}
    assert scene_limits.parts_of(el, 10.0) == [11.0, 18.0]


def test_without_a_built_page_the_film_fails_and_the_plan_gate_warns(tmp_path):
    v, work = video(tmp_path, [three()], built=False)
    f, _, _ = unique_images.run(v, work=work)
    assert any('NOT measured' in x for x in f), f
    f, w, _ = unique_images.run(v, at='plan', work=work)
    assert not f and any('estimates' in x for x in w), (f, w)


def test_the_plan_gate_does_not_block_a_rebuild_on_a_long_picture_but_blocks_reuse(tmp_path):
    v, _ = video(tmp_path, [[picture(8, 'x'), picture(4), picture(4), picture(4, 'x')]], built=False)
    unique = dict(plan_gate.checks())['UNIQUE']
    f, w, _ = unique(v)
    assert len(f) == 1 and 'used 2 times' in f[0], (f, w)


def crowded():
    """one paragraph of nine full-screen pictures: far over the old layout share and run limits, three times the new minimum."""
    return [[picture(3.0) for _ in range(9)]]


def test_a_scene_video_has_no_full_screen_limit(tmp_path):
    v, work = video(tmp_path, crowded())
    assert layout_variety.run(v)[0] == []
    fails, _ = variety_check.run(v)
    assert len(fails) == 1 and fails[0].startswith('MOTION'), fails      # the motion line stays as it was
    assert not unique_images.run(v, work=work)[0]


@pytest.mark.parametrize('how', ['no BUILDER', 'builder missing', 'builder does not read the scene file', 'spec does not parse'])
def test_a_scene_file_beside_another_film_keeps_the_old_rules(tmp_path, how):
    kw = {'no BUILDER': dict(spec='SPEC = []\n'), 'builder missing': dict(builder=None),
          'builder does not read the scene file': dict(builder='print(1)\n'), 'spec does not parse': dict(spec='BUILDER = (\n')}[how]
    v, work = video(tmp_path, crowded() + [[picture(3.0)]], **kw)
    assert not scene_plan.filmed(v)
    assert any('layout types' in x for x in layout_variety.run(v)[0])
    assert any(x.startswith('RUN') for x in variety_check.run(v)[0]) and any(x.startswith('SHARE') for x in variety_check.run(v)[0])
    f, _, _ = unique_images.run(v, at='film', work=work)
    assert any(x.startswith('COUNT: paragraph 1') for x in f), f      # R19a: none under 6


def test_pace_excuses_only_building_graphics(tmp_path):
    v, work = video(tmp_path, [[picture(4), picture(10, chart=[0.2, 4.0, 8.0]), picture(9, chart=[0.2]), picture(4)]])
    assert pace_probe.excused(v, work) == ['--excuse', '4.00-14.00']
    assert pace_probe.excused(v, tmp_path / 'nothing') == []
    (v / 'visuals/spec.py').write_text('SPEC = []\n')
    assert pace_probe.excused(v, work) == []


def test_pace_still_stretch_must_lie_inside_the_graphic():
    import pace_check
    spans = [(10.0, 21.0)]
    assert pace_check.excused(10.2, 10.5, spans, 12.0)
    assert not pace_check.excused(7.0, 9.0, spans, 12.0)        # starts before the graphic
    assert not pace_check.excused(15.0, 8.0, spans, 12.0)       # runs on after it
    assert not pace_check.excused(9.8, 12.2, [(9.0, 23.0)], 12.0)


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='no ffmpeg')
def test_pace_check_on_a_still_film(tmp_path):
    film = tmp_path / 'still.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=navy:s=320x180:r=5:d=10', str(film)], check=True)
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(film), *a], capture_output=True, text=True)
    plain = run(); inside = run('--excuse', '0.00-10.00'); short = run('--excuse', '0.00-6.00')
    if plain.returncode == 3: pytest.skip('the heavy lock is held')
    assert 'SLOW: 10.0 s' in plain.stdout and 'SLOW: 10.0 s' in short.stdout, (plain.stdout, short.stdout)
    assert 'SLOW' not in inside.stdout and 'allowed inside building graphics' in inside.stdout, inside.stdout


if __name__ == '__main__': sys.exit(pytest.main([__file__, '-q']))
