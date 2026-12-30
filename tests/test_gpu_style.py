"""gpu_images.py: a video at v5 brings its own picture style (Albert, 27 Dec 2026: realistic, not cartoony); every other video's prompts stay as they were. Launches nothing."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/imagery')); sys.path.insert(0, str(ROOT / 'pipeline'))
import gpu_images as g

PHOTO, PAINT = 'Ultra realistic documentary photograph.', 'A realistic oil painting portrait.'
NOTES = 'images:\n  a: {p: 1, note: "A street."}\n  b: {p: 1, note: "A handshake.", people: true}\n  c: {p: 2, note: "A founder.", portrait: true}\n  d: {p: 2, note: "A quay.", people: "no"}\n'
OLD = lambda note: g.STYLE + note + g.GUARD


def video(tmp, imagery=None, notes=NOTES):
    v = pathlib.Path(tmp) / 'v'; (v / 'visuals').mkdir(parents=True, exist_ok=True); (v / 'visuals/image_notes.yaml').write_text(notes)
    f = v / 'visuals/imagery.json'; f.unlink(missing_ok=True)
    if imagery is not None: f.write_text(imagery if isinstance(imagery, str) else json.dumps(imagery))
    return v


def prompts(v): return {i['id']: i['prompt'] for i in g.todo(v, (0, 99), versions=1)}      # versions of a hard picture: tests/test_picture_versions.py


def refused(v):
    try: g.main(['plan', str(v)])      # the command itself: it must stop before the money lines
    except SystemExit as e: return str(e.code)
    raise AssertionError(f'went ahead: {(v / "visuals/imagery.json").read_text()[:100]}')


def test_old_videos_are_word_for_word_as_before():
    with tempfile.TemporaryDirectory() as d:
        for im in (None, {}, {'version': 'v4'}, {'r19': 'strict'}, {'version': 4, 'r18': 'strict'}):
            got = prompts(video(d, im))
            assert got == {'a': OLD('A street.'), 'b': OLD('A handshake.'), 'c': OLD('A founder.'), 'd': OLD('A quay.')}, (im, got)


def test_v5_takes_its_style_and_people_only_where_the_note_says():
    with tempfile.TemporaryDirectory() as d:
        got = prompts(video(d, {'version': 'v5', 'style': PHOTO, 'portrait_style': PAINT}))
        assert all('Storybook' not in p and 'cartoon' not in p and 'watercolour' not in p for p in got.values()), got
        assert got['a'].startswith(PHOTO + ' A street.') and got['b'].startswith(PHOTO) and got['c'].startswith(PAINT) and PHOTO not in got['c']
        assert [i for i, p in got.items() if 'No people' in p] == ['a', 'd'], got
        assert all('no words, no signs, no logos' in p and 'Nothing drawn with lettering' in p for p in got.values()), got


def test_only_a_note_that_asks_for_a_rocket_names_one():
    own = {'style': PHOTO, 'portrait_style': PAINT}      # INBOX i606: the fixed sentence put rockets in server racks and orchards
    assert 'ocket' not in g.prompt({'note': 'A row of server racks.'}, own) and g.GUARD.endswith(g.ROCKETS)
    for n in ('A rocket on its pad.', 'Two Falcon boosters landing.'): assert g.prompt({'note': n}, own).endswith(g.ROCKETS), n


def test_a_style_that_cannot_be_trusted_launches_nothing():
    bad = ['{', '[]', {'version': 'v5'}, {'version': 'v5', 'style': ''}, {'version': 'v5', 'style': 3}, {'version': 'v4', 'style': PHOTO}, {'style': PHOTO}, {'version': 'v5 draft'}, {'version': 'v5.1.2', 'style': PHOTO},
           {'version': 'v5', 'style': PHOTO, 'portrait_style': ' '}, {'version': 'v5', 'style': PHOTO}]      # the last: the notes have a portrait and no portrait_style
    with tempfile.TemporaryDirectory() as d:
        for im in bad:
            out = refused(video(d, im)); assert out.startswith('REFUSED: ') and out.endswith('Nothing was launched.'), (im, out)


def test_a_change_of_style_is_a_different_picture():
    with tempfile.TemporaryDirectory() as d:
        a = g.sigs_now(video(d, {'version': 'v5', 'style': PHOTO, 'portrait_style': PAINT}), 'image', ['a'])
        b = g.sigs_now(video(d, {'version': 'v5', 'style': PHOTO + ' Night.', 'portrait_style': PAINT}), 'image', ['a'])
        assert a != b


if __name__ == '__main__':
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except BaseException as e:
                fails += 1; print(f'FAIL {n}: {type(e).__name__}: {str(e)[:300]}')
    print(f'{__file__}: {fails} failure(s)' if fails else f'{__file__}: all good'); raise SystemExit(1 if fails else 0)
