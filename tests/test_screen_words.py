"""claim_words.py's screen pass (29 Dec 2026; evals/INBOX.md i088, i631). The cases are the SpaceX 6c r2 and 3d fact findings. Run: python3 tests/test_screen_words.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import claim_words as C


def film(d, said, headline, pics=None, note=None, **scene):
    v = pathlib.Path(d); (v / 'visuals').mkdir(exist_ok=True)
    pics = pics or [dict(file='visuals/backgrounds/a.jpg', text=dict(words='Seattle'))]
    (v / 'visuals/SCENES.yaml').write_text(json.dumps(dict(scenes=[dict(dict(scene='p1', headline=headline, spoken=said, pictures=pics), **scene)])))
    if note: (v / 'visuals/image_notes.yaml').write_text(json.dumps(dict(images=dict(a=dict(people=True, note=note)))))
    return C.check(v)


def test_a_limit_the_voice_keeps_and_the_screen_drops():
    for said, headline in (('internet satellites could "help fund a city on Mars".', 'Satellites to pay for Mars'),
                           ('some of his friends thought the real goal was small.', 'A warning from friends'),
                           ("Starlink's operating profit was about double.", 'Starlink profit: double'),
                           ('It had not yet flown a mission that brought in revenue.', 'No paid mission by 2025')):
        with tempfile.TemporaryDirectory() as d: got = film(d, said, headline); assert len(got) == 1 and got[0].startswith('SCREEN: p1'), (headline, got)


def test_kept_limits_questions_quotes_and_answers_are_quiet():
    said = 'some of the money could help fund a city on Mars.'
    for headline in ('Satellites to help fund Mars', 'Where did the money come from?', '"pay for Mars"'):
        with tempfile.TemporaryDirectory() as d: assert film(d, said, headline) == [], headline
    with tempfile.TemporaryDirectory() as d: assert film(d, said, 'Paying for Mars', scope_ok='the next scene says help out loud') == []


def test_one_made_person_beside_a_named_speaker():
    card = [dict(file='visuals/backgrounds/a.jpg', text=dict(words='"I will never give up"', who='Elon Musk'))]
    with tempfile.TemporaryDirectory() as d:
        got = film(d, 'Musk wrote to his staff.', 'His note', card, 'a man seen from behind at a desk'); assert len(got) == 1 and got[0].startswith('PEOPLE: p1'), got
    for note, more in (('an audience seen from behind in a lecture hall', {}), ('three people as silhouettes', {}), ('a man at a desk', dict(people_ok='a hand only, no face or body'))):
        with tempfile.TemporaryDirectory() as d: assert film(d, 'Musk wrote.', 'His note', card, note, **more) == [], note


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
