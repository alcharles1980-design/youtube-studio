"""scene_check.py (learning/PROBLEMS.md: old checks rewarded motion; a placeholder picture reached a sample). Every FAIL is shown to fire on a broken copy of a good plan."""
import contextlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile
import yaml
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import scene_check as sc
os.environ.setdefault('YS_HEAVY_WAIT', '600')      # film takes the one heavy-job lock: wait for it, do not fail


def picture(path, seed, flat=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new('RGB', (320, 180), (seed * 20, 90, 120))
    if not flat:
        d = ImageDraw.Draw(im); d.rectangle([20 + seed, 20, 150, 150], fill=(250, 240, 200)); d.ellipse([180, 30 + seed, 300, 140], fill=(10, 20, 30))
    im.save(path)


def good(video):
    pics = []
    for k, f in enumerate(('visuals/archive/a.jpg', 'visuals/backgrounds/b.jpg', 'visuals/backgrounds/c.jpg', 'visuals/backgrounds/d.jpg'), 1):
        picture(video / f, k)
    scene = lambda n, t0, a, b, spoken, on: dict(scene=f's{n}', headline='Head', spoken=spoken, t0=t0, dur=4.0, pictures=[
        dict(file=a, seconds=2.0, credit='Photo: NASA, May 2010' if 'archive' in a else 'ILLUSTRATION', text=dict(words='Text', arrives_on=on[0], at_about_s=t0 + 0.0)),
        dict(file=b, seconds=2.0, credit='PAINTED PORTRAIT', text=dict(words='More', arrives_on=on[1], at_about_s=t0 + 2.0))])
    return [scene(1, 0.0, 'visuals/archive/a.jpg', 'visuals/backgrounds/b.jpg', 'On 14 March the data centres opened.', ('14 March', 'data centres')),
            scene(2, 4.0, 'visuals/backgrounds/c.jpg', 'visuals/backgrounds/d.jpg', 'Sales grew about 34 percent that year.', ('Sales grew', '34 percent'))]


WORDS = [['On', 0.0], ['the', .1], ['14th', .2], ['of', .4], ['March', .5], ['the', 1.5], ['data', 2.0], ['centers', 2.3], ['opened.', 3.0], ['Sales', 4.0], ['grew', 4.4], ['about', 5.0], ['34', 6.0], ['%', 6.3], ['that', 7.0], ['year.', 7.5]]


def run(change=None, words=None, extra=(), tail=8):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2099-01-01-t'; scenes = good(v)
        if change: change(scenes, v)
        f = v / 'visuals/SCENES.yaml'; f.write_text(yaml.safe_dump({'scenes': scenes, **({'end': {'tail_s': tail}} if tail is not None else {})}))
        a = ['plan', str(f), '--video', str(v)]
        if words is not None:
            w = v / 'words.json'; w.write_text(words if isinstance(words, str) else json.dumps({'words': [[x, t, t + 0.1, 0] for x, t in words]})); a += ['--words', str(w)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = sc.main(a)
        return code, out.getvalue()


def test_a_good_plan_passes_and_the_times_agree():
    code, out = run(words=WORDS)
    assert code == 0 and '0 FAIL, 0 WARN' in out and '4 texts timed' in out and 'offset 0.00' in out, out


def test_a_film_with_no_room_for_the_end_screen_is_said():
    """INBOX i621, lesson 232"""
    for tail, warned in ((None, True), (0, True), (4.5, True), (5, False), (8, False)):
        code, out = run(tail=tail); assert code == 0 and ("YouTube's end screen" in out) is warned, (tail, out)


def pic(s, i=0, j=0): return s[i]['pictures'][j]


BROKEN = {
    'picture file is missing': lambda s, v: (v / 'visuals/backgrounds/b.jpg').unlink(),
    'used 2 times': lambda s, v: pic(s, 1, 0).update(file='visuals/backgrounds/b.jpg'),
    'same picture under 2 names': lambda s, v: shutil.copy(v / 'visuals/backgrounds/b.jpg', v / 'visuals/backgrounds/c.jpg'),
    'is a placeholder': None,
    'a placeholder or not-yet-cleared': lambda s, v: (picture(v / 'visuals/archive_pending/x.jpg', 7), pic(s).update(file='visuals/archive_pending/x.jpg')),
    'is a blank card': lambda s, v: picture(v / 'visuals/backgrounds/b.jpg', 2, flat=True),
    'cannot be read as a picture': lambda s, v: (v / 'visuals/backgrounds/b.jpg').write_text('no'),
    'no headline': lambda s, v: s[0].update(headline=' '),
    'the headline is a placeholder': lambda s, v: s[0].update(headline='TBD'),
    'no text': lambda s, v: pic(s).pop('text'),
    'no credit': lambda s, v: pic(s).pop('credit'),
    'is not in what the scene says': lambda s, v: pic(s)['text'].update(arrives_on='rockets'),
    'picture seconds add up to 3.50': lambda s, v: pic(s).update(seconds=1.5),
    'a picture has no seconds': lambda s, v: pic(s).pop('seconds'),
    'gap: 1.00 s': lambda s, v: s[1].update(t0=5.0),
    'overlap: starts at 3 s': lambda s, v: s[1].update(t0=3.0),
    'out of order': lambda s, v: (s[0].update(t0=4.0), s[1].update(t0=0.0)),
    'no pictures': lambda s, v: s[0].update(pictures=[]),
    'an archive picture credited': lambda s, v: pic(s).update(credit='ILLUSTRATION'),
    'a made picture credited': lambda s, v: pic(s, 0, 1).update(credit='Photo: NASA'),
}
BROKEN['is a placeholder'] = lambda s, v: pic(s)['text'].update(words='PICTURE TO COME')


def test_every_fail_fires_on_a_broken_copy():
    for want, change in BROKEN.items():
        code, out = run(change)
        assert code == 1 and want in out and 'SCENES: FAIL' in out, (want, code, out)


def test_late_text_and_unread_words_warn_and_do_not_fail():
    code, out = run(lambda s, v: pic(s, 1, 1)['text'].update(at_about_s=8.0), words=WORDS)
    assert code == 0 and 'is spoken at 6.0 s, at_about_s says 8 (+2.0 s)' in out, out
    code, out = run(words=WORDS[:9])
    assert code == 0 and 'not found' in out, out
    code, out = run(words='{')
    assert code == 0 and 'NO time was checked' in out, out
    assert 'no time was checked' in run()[1]


def test_nothing_passes_on_nothing_and_a_video_without_a_plan_is_left_alone():
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'visuals').mkdir()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert sc.main(['plan', str(v / 'visuals/SCENES.yaml'), '--video', str(v)]) == 0
            for text in ('{', 'scenes: []', '[]'):
                (v / 'visuals/SCENES.yaml').write_text(text); assert sc.main(['plan', str(v / 'visuals/SCENES.yaml'), '--video', str(v)]) == 1, text
            assert sc.main(['plan', str(v / 'typo.yaml'), '--video', str(v)]) == 1 and sc.main(['film', str(v / 'no.mp4')]) == 1
        assert 'has no scene plan' in out.getvalue()


def clip(d, name, source):
    f = pathlib.Path(d) / name
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', source, '-pix_fmt', 'yuv420p', str(f)], check=True)
    return f


def test_film_counts_cuts_and_flashes():
    with tempfile.TemporaryDirectory() as d:
        still = sc.measure(clip(d, 'a.mp4', 'color=c=gray:s=320x180:r=10:d=6'))
        assert still[1] == [] and still[2] == [] and not any('WARN' in l for l in sc.film_report(*still))
        cuts = sc.measure(clip(d, 'b.mp4', "color=c=black:s=320x180:r=10:d=6,geq=lum='if(mod(floor(T),2),200,40)':cb=128:cr=128"))
        assert len(cuts[1]) == 5 and any(l.startswith('WARN: hard cuts') for l in sc.film_report(*cuts)), cuts
        flash = sc.measure(clip(d, 'c.mp4', "color=c=black:s=320x180:r=10:d=6,geq=lum='if(eq(N,20)+eq(N,40),235,40)':cb=128:cr=128"))
        assert [round(t, 1) for t in flash[2]] == [2.0, 4.0] and any(l.startswith('WARN: flashes') for l in sc.film_report(*flash)), flash
    assert any('in minute 1' in l for l in sc.film_report(600.0, [float(i) for i in range(20)], [])), 'a busy first minute in a long film'


def test_the_seconds_a_bar_waits_are_not_text_on_the_screen():
    """28 Dec 2026: the bars of p33.1.0 come one by one; their delay (1.18 s) was read as a figure drawn on the screen, and the words that time them as words the page leaves out"""
    import scene_plan as sp
    el = {'k': 'panel', 'mode': 'bars', 'title': 'SALES', 'items': [['2023', 10.4, '$10.4bn', 'cyan', 0.0], ['2024', 14.0, '$14.0bn', 'cyan', 1.18], ['2025', 18.7, '$99bn', 'yellow', 2.0]]}
    got = sp.drawn_texts(el); assert '1.18' not in got and '2.0' not in got and '$99bn' in got, got
    said = sp.shown_text({'layout': 'photo', 'text': {}}, {'mode': 'bars', 'title': 'SALES', 'items': [['2023', 10.4, '$10.4bn', 'cyan']], 'on': 'by our', 'ons': ['grew']})
    assert 'grew' not in said and '$10.4bn' in said, said


if __name__ == '__main__':
    bad = 0
    for k, f in sorted(globals().items()):
        if k.startswith('test_') and callable(f):
            try: f()
            except BaseException as e:
                bad += 1; print(f'FAIL {k}: {type(e).__name__}: {str(e)[:400]}')
    print(f'{__file__}: {bad} failure(s)' if bad else f'{__file__}: all good'); raise SystemExit(1 if bad else 0)
