"""The picture limits of a scene video (put to Albert and accepted, 28 Dec 2026 19:52 ET; pipeline/qa/scene_limits.py): every limit in both directions, on small fixtures
with a hand-written built page. No browser. One test runs pace_check on a 10 s still film (ffmpeg)."""
import json, pathlib, shutil, subprocess, sys
import numpy as np
import pytest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/render'))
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
                    add += [{'k': 'panel', 'mode': 'bars', 't0': t + d, 'items': [['a', 1, '1', 'cyan']]} for d in x['chart']]
                else: add.append({'k': 'gchart', 't0': t, 'items': [['a', 1, '1', 'cyan', d] for d in x['chart']]})
                if x['layout']: row.update(layout=x['layout'], graphic={'title': f'chart {n}', 'bars': []})
            elif x['layout']: row['layout'] = x['layout']      # a layout name with nothing to draw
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


@pytest.mark.parametrize('last,tail,ok', [(11.0, 5, True), (11.0, 0, False), (12.5, 5, False), (25.0, 20, True), (32.0, 30, False)])      # an end screen is 20 s at most (v6tools_review1 S10)
def test_the_silent_end_for_the_end_screen_does_not_count_as_a_long_picture(tmp_path, last, tail, ok):
    """Lesson 232 (28 Dec 2026): `end: tail_s` in SCENES.yaml is silence after the last word; only the picture's time before it is judged."""
    v, work = video(tmp_path, [[picture(4), picture(4), picture(last)]])
    f = v / 'visuals/SCENES.yaml'; f.write_text(json.dumps({'end': {'tail_s': tail, 'line': 'made with AI'}, **json.loads(f.read_text())}))
    fails, _, _ = unique_images.run(v, work=work)
    assert (not fails) if ok else any('scene picture p00.1.2' in x for x in fails), fails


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


@pytest.mark.parametrize('label', ['tag', 'head', 'qcard', 'gchart'])      # gchart: a second graphic frame that holds no bar
def test_a_label_or_an_empty_frame_is_not_a_new_part(tmp_path, label):
    v, work = video(tmp_path, [[picture(11.9, chart=[1.0]), picture(4), picture(4)]])
    add(work, {'k': label, 't': 'word', 't0': 6.0, 'items': []})
    f, _, _ = unique_images.run(v, work=work)
    assert any('graphic p00.1.0' in x and 'stops building' in x for x in f), f
    assert pace_probe.excused(v, work)[:1] != ['--excuse']


def add(work, *elements):
    """put more elements on the first picture of the built page."""
    page = work / 'page.html'; beats = json.loads(page.read_text().split('const BEATS=')[1].split(';</script>')[0]); beats[0]['add'] += elements
    page.write_text('<script>const BEATS=' + json.dumps(beats) + ';</script>')


@pytest.mark.parametrize('what', ['empty panel', 'unknown layout'])
def test_a_photo_with_nothing_drawn_over_it_is_a_normal_picture(tmp_path, what):
    first = picture(11.9, layout='wide' if what == 'unknown layout' else None)
    v, work = video(tmp_path, [[first, picture(4), picture(4)]])
    if what == 'empty panel': add(work, {'k': 'panel', 'mode': 'bars', 't0': 0.2, 'items': []}, {'k': 'tag', 't': 'word', 't0': 6.0})
    f, _, _ = unique_images.run(v, work=work)
    assert any('scene picture p00.1.0' in x and '11.90 s' in x for x in f), f
    assert pace_probe.excused(v, work) == ['--pictures', '11.90-15.90,15.90-19.90', '--planned', '11.90,15.90']


def test_a_payer_already_shown_is_not_a_new_part():
    import scene_limits
    el = {'k': 'gwho', 't0': 1.0, 'items': [['a', '', 'c', 'lit', 5.0], ['b', '', 'c', 'new', 7.0]]}
    assert scene_limits.parts_of(el, 10.0) == [18.0]      # the frame itself and the payer already lit are not new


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
    assert pace_probe.excused(v, work) == ['--excuse', '4.00-14.00', '--pictures', '0.00-4.00,23.00-27.00', '--planned', '4.00,14.00,23.00']
    with pytest.raises(pace_probe.NotJudged): pace_probe.excused(v, tmp_path / 'nothing')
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


def still_film(path, *parts):
    """a 5 fps film of still pictures: (PIL image, seconds)."""
    frames = b''.join(np.asarray(img.resize((320, 180))).tobytes() * int(sec * 5) for img, sec in parts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '320x180', '-r', '5', '-i', '-', '-pix_fmt', 'yuv420p', str(path)], input=frames, check=True)


def pace(film, *a):
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(film), *a], capture_output=True, text=True)
    if r.returncode == 3: pytest.skip('the heavy lock is held')
    assert r.returncode in (0, 1) and 'PACE:' in r.stdout, r.stdout + r.stderr
    return r.stdout


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='no ffmpeg')
def test_a_planned_picture_change_counts_only_when_the_frames_differ(tmp_path):
    dark, light = Image.new('RGB', (320, 180), (20, 30, 60)), Image.new('RGB', (320, 180), (90, 110, 140))
    near = Image.new('RGB', (320, 180), (24, 34, 66))      # a cut between two near-identical frames
    fifth = dark.copy(); fifth.paste((255, 255, 255), (0, 0, 64, 180))      # a fifth of the frame: under the 25% every change needs
    for name, second, counted in (('cut', light, True), ('near', near, False), ('small', fifth, False)):
        still_film(tmp_path / f'{name}.mp4', (dark, 4), (second, 4))
        out = pace(tmp_path / f'{name}.mp4', '--planned', '4.00')
        assert ('SLOW: 8.0 s' not in out) == counted, (name, out)


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='no ffmpeg')
def test_one_normal_picture_may_stay_six_seconds_but_two_may_not(tmp_path):
    still_film(tmp_path / 'a.mp4', (Image.new('RGB', (320, 180), (20, 30, 60)), 6))
    assert 'SLOW' not in (out := pace(tmp_path / 'a.mp4', '--pictures', '0.00-6.00')) and 'allowed on one normal picture' in out, out
    assert 'SLOW: 6.0 s' in pace(tmp_path / 'a.mp4'), 'without the plan the 5 s limit stays'
    assert 'SLOW: 6.0 s' in pace(tmp_path / 'a.mp4', '--pictures', '0.00-3.00,3.00-6.00')
    still_film(tmp_path / 'b.mp4', (Image.new('RGB', (320, 180), (20, 30, 60)), 8))
    assert 'SLOW: 8.0 s' in pace(tmp_path / 'b.mp4', '--pictures', '0.00-8.00')


# ---------- the cloud tail job gets what the limits need ----------
def tail_inputs(tmp, monkeypatch, **kw):
    """-> (video, work, gather()) with the chunks and films stubbed: what is sent as text, and the key."""
    import cloud_tail, chunks
    v, work = video(tmp, [[picture(4), picture(10, chart=[0.2, 4.0, 8.0]), picture(4)]], **kw)
    (v / 'visuals/v5/graphics.yaml').write_text('{}\n'); (work / 'chunks').mkdir(); (work / 'hook_v.mp4').write_bytes(b'h'); (tmp / 'n.wav').write_bytes(b'w')
    monkeypatch.setattr(chunks, 'chunk_plan', lambda *a, **k: []); monkeypatch.setattr(cloud_tail, 'pack_voice', lambda w, f: w)
    return v, work, lambda: cloud_tail.gather(v, work, tmp / 'n.wav', tmp / 'n.wav', 'HEAD')[0]


def test_the_tail_job_can_judge_pace_from_what_it_is_sent(tmp_path, monkeypatch):
    import cloud_tail
    v, work, gather = tail_inputs(tmp_path, monkeypatch)
    spec = gather(); job = tmp_path / 'job' / v.name
    cloud_tail.unpack(spec, job, tmp_path / 'job/work')
    want = pace_probe.excused(v, work)
    assert '--excuse' in want and pace_probe.excused(job, tmp_path / 'job/work') == want
    for f in (work / 'meta.json', v / 'visuals/v5/graphics.yaml', v / 'visuals/SCENES.yaml'):
        before = gather()['key']; f.write_text(f.read_text() + ' \n')
        assert gather()['key'] != before, f
    assert "'pyyaml'" in (ROOT / 'pipeline/cloudjobs/run_tail.py').read_text()      # the job reads SCENES.yaml


@pytest.mark.parametrize('gone', ['meta.json', 'visuals/v5/build_scenes.py'])
def test_a_scene_video_missing_an_input_is_never_judged_without_it(tmp_path, monkeypatch, gone):
    import cloud_tail
    v, work, gather = tail_inputs(tmp_path, monkeypatch)
    (work / gone if gone == 'meta.json' else v / gone).unlink()
    with pytest.raises(cloud_tail.NotReady, match='could not judge this scene video'): gather()
    failed, text = pace_probe.finished_pace(tmp_path / 'no.mp4', 0.0, None, v, work)
    assert failed is None and text.startswith('PACE: NOT RUN: '), text


# ---------- the gate before filming, and check copies ----------
def test_the_plan_gate_can_pass_a_sound_scene_video_with_no_built_page(tmp_path):
    v, work = video(tmp_path, [three()], built=False)
    got = dict(plan_gate.checks())
    f, w = got['VARIETY'](v)
    assert not f and w[0].startswith('VARIETY MOTION: not measured at this gate'), (f, w)
    assert not got['UNIQUE'](v)[0]
    fails, _ = variety_check.run(v)      # anywhere else an unmeasured movement is no pass
    assert any('NOT measured' in x for x in fails), fails


def test_the_plan_gate_reads_the_page_of_its_own_run(tmp_path):
    v, work = video(tmp_path, [[picture(8), picture(4), picture(4)]])
    add(work, {'k': 'bgm', 'img': 'pic1', 't0': 4, 'z': 1.6})
    got = dict(plan_gate.checks(work))
    assert any('pushes in' in x for x in got['VARIETY'](v)[0])
    assert any('8.00 s' in x for x in got['UNIQUE'](v)[0])


def test_a_check_copy_of_a_scene_video_is_still_that_scene_video(tmp_path):
    import pictures_pack
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import prefilm
    v, _ = video(tmp_path, [three()], built=False)
    (v / 'voice').mkdir(); (v / 'voice/body.wav').write_bytes(b'w'); (v / 'visuals/v5/page2.html').write_text('p'); (v / 'visuals/archive').mkdir()
    pictures_pack.make_copy(dict(video=v, copy=tmp_path / 'zz-x-pics')); prefilm.make_copy(v, tmp_path / 'zz-x-prefilm')
    for copy in (tmp_path / 'zz-x-pics', tmp_path / 'zz-x-prefilm'):
        assert scene_plan.filmed(copy), copy
        for n in ('visuals/SCENES.yaml', 'visuals/v5/page2.html', 'voice/body.wav'): assert (copy / n).is_file() and not (copy / n).is_symlink(), (copy, n)
        assert (copy / 'visuals/archive').is_symlink()


# ---------- the drawing checks (scene_drawn.py) ----------
def drawn(tmp, elements, graphic={'bars': [{}, {}]}, texts=(), measured=True, bgm=()):
    """one scene picture with a full-frame chart (elements: the page elements drawn on it) and the pack's text measurement."""
    import hashlib, scene_drawn
    v, _ = video(tmp, [[picture(8.0, chart=[0.2, 1.0])]])
    f = v / 'visuals/SCENES.yaml'; d = json.loads(f.read_text()); d['scenes'][0]['pictures'][0]['graphic'] = graphic; f.write_text(json.dumps(d))
    pack = tmp / 'WORK/pictures_t'; work = tmp / 'WORK/pictures_t_work'
    pack.mkdir(exist_ok=True); work.mkdir(exist_ok=True); (pack / 'frame_fill.txt').write_text(f'video: {v.name}\n')
    beat = {'t0': 0, 'dur': 8.0, 'id': 'p00.1.0', 'add': [{'k': 'bgm', 'img': 'pic1', 't0': 0}, *elements, *bgm]}
    (work / 'page.html').write_text('<script>const BEATS=' + json.dumps([beat]) + ';</script>'); (work / 'meta.json').write_text('{"T0": 0.0}')
    if measured:
        (pack / 'textfit.json').write_text(json.dumps({'video': v.name, 'page_sha': hashlib.sha256((work / 'page.html').read_bytes()).hexdigest()[:16],
                                                       'steps': [{'p': 0, 'j': 0, 't': 4.0, 'boxes': [{'text': t, 'box': b, 'slide': False} for t, b in texts]}]}))
    return {label: f for label, f, _, _ in scene_drawn.run(v)}, v


def chart(*delays, **kw):
    return dict(k='gchart', t0=0.3, t1=7.9, title='SALES', box=[140, 215, 1640, 700], items=[['a', 1, '1', 'cyan', d] for d in delays], **kw)


def test_a_good_graphic_passes_the_three_drawing_checks(tmp_path):
    got, _ = drawn(tmp_path, [chart(0.2, 1.0)])
    assert not any(got.values()), got


@pytest.mark.parametrize('element,why', [(chart(0.2), 'draws 1 of the 2 parts'), (chart(0.2, 7.2), 'not whole 0.3 s before'), (None, 'draws none')])
def test_a_chart_that_is_not_complete_fails(tmp_path, element, why):
    got, _ = drawn(tmp_path, [element] if element else [])
    assert any(why in x for x in got['CHART-COMPLETE']), got


@pytest.mark.parametrize('last,warned', [(4.0, False), (6.0, True)])
def test_a_number_graphic_whole_for_under_2_5_seconds_is_a_warning(tmp_path, last, warned):      # P27, INBOX i614
    import scene_drawn
    _, v = drawn(tmp_path, [chart(0.2, last)]); w = [x for label, _, warns, _ in scene_drawn.run(v) for x in warns]
    assert any('whole for only 1.05 s' in x for x in w) is warned, w


@pytest.mark.parametrize('first,ok', [(1.0, True), (1.1, False)])
def test_a_graphic_frame_shows_a_figure_within_one_second(tmp_path, first, ok):
    got, _ = drawn(tmp_path, [chart(first, 3.0), {'k': 'tag', 't': 'a label does not count', 't0': 0.2}])
    assert (not got['GRAPHIC-EMPTY']) if ok else any('shows no figure or line for 1.10 s' in x for x in got['GRAPHIC-EMPTY']), got


@pytest.mark.parametrize('extra,texts,why', [
    ([], [], None),
    ([{'k': 'panel', 'mode': 'bars', 't0': 1, 't1': 7, 'x': 1500, 'y': 200, 'w': 600, 'h': 300, 'items': []}], [], 'past the frame edge'),
    ([{'k': 'panel', 'mode': 'bars', 't0': 1, 't1': 7, 'x': 100, 'y': 800, 'w': 600, 'h': 200, 'items': []}], [], 'cross while both are on screen'),
    ([{'k': 'panel', 'mode': 'bars', 't0': 1, 't1': 7, 'x': 1200, 'y': 920, 'w': 600, 'h': 150, 'title': 'SALES', 'items': []}], [('Our reading', [1100, 940, 1400, 990])], 'crosses the panel'),
    ([{'k': 'panel', 'mode': 'bars', 't0': 1, 't1': 7, 'x': 1200, 'y': 920, 'w': 600, 'h': 150, 'title': 'SALES', 'items': []}], [('SALES', [1300, 940, 1400, 990])], None)])
def test_drawn_boxes_and_texts_do_not_cross(tmp_path, extra, texts, why):
    got, _ = drawn(tmp_path, [chart(0.2, 1.0), *extra], texts=texts)
    bad = [x for x in got['CARD-OVERLAP'] if why is None or why in x]
    assert (not bad) if why is None else bad, got


def test_text_never_measured_is_not_a_pass(tmp_path):
    got, _ = drawn(tmp_path, [chart(0.2, 1.0)], measured=False)
    assert any('never measured' in x for x in got['CARD-OVERLAP']), got


@pytest.mark.parametrize('bgm,why', [([], None), ([{'k': 'bgm', 'img': 'pic1', 't0': 4, 'z': 1.18}], None), ([{'k': 'bgm', 'img': 'pic1', 't0': 4, 'z': 1.6}], 'pushes in'),
                                     ([{'k': 'bgm', 'img': 'pic1', 't0': 4, 'depth': 'd'}], 'depth or parallax'), ([{'k': 'bgm', 'img': 'other', 't0': 0.4}], 'flashing')])
def test_scene_motion_is_gentle_with_no_3d_and_no_flashing(tmp_path, bgm, why):
    _, v = drawn(tmp_path, [chart(0.2, 1.0)], bgm=bgm)
    fails = variety_check.run(v)[0]
    assert (not fails) if why is None else any(why in x for x in fails), fails


def test_the_render_stage_runs_the_drawing_checks(tmp_path, monkeypatch):
    import contract_check
    _, v = drawn(tmp_path, [chart(2.0, 3.0)])
    out = []; contract_check.check_frame_variety(v, lambda level, m: out.append((level, m)))
    assert any(level == 'FAIL' and m.startswith('GRAPHIC-EMPTY') for level, m in out), out
    assert any(level == 'PASS' and m.startswith('CHART-COMPLETE') for level, m in out), out
    left = [m for level, m in out if m.startswith('SCENE-UNMEASURED')]
    assert len(left) == 1 and 'SCENE-EVENTS' in left[0] and 'CHART-COMPLETE' not in left[0] and not any('MOTION' in m for level, m in out if level == 'FAIL'), out


def test_the_limits_are_quoted_as_what_he_wrote_and_our_numbers_are_marked():
    files = ['pipeline/qa/scene_limits.py', 'pipeline/qa/pace_check.py', 'channel/imagery_targets.json', 'channel/RULES.md']
    for n in files:
        text = (ROOT / n).read_text().replace('\n    ', ' ')
        for never in ('he said yes to', '"a normal picture stays', "'a normal picture stays", '"a chart that is still building'): assert never not in text, (n, never)
    note = json.loads((ROOT / 'channel/imagery_targets.json').read_text())['scene_video']['note']
    assert 'Yes to the V5 picture limits, yes run one more picture review, and close 173.' in note and 'put to him and accepted' in note and 'Our numbers, not his: new_part_max_s' in note


if __name__ == '__main__': sys.exit(pytest.main([__file__, '-q']))
