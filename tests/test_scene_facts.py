"""pipeline/qa/scene_facts.py (29 Dec 2026; INBOX i594, i633, i634, i636, i626; PROBLEMS P109): figures and sums of a scene film against the ledger, "Facts:" before the source
line of a made picture, and the picture plan against a new voice before anything is built. Run: python3 tests/test_scene_facts.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import plan_gate, scene_facts as F, scene_plan
ROWS = [dict(id='c1', value=5211000000, quote='Connectivity 2,367 5,211 3,147'), dict(id='c2', value=-3295000000, quote='SI 431 (3,295)'), dict(id='c3', value=0.3601, fact='ours'),
        dict(id='c4', value=35, quote='launches', note='the table: "Total launches 35 38 44"')]


def pic(name, words, on, **kw): return dict(dict(file=f'visuals/backgrounds/{name}.jpg', from_words=words, credit='ILLUSTRATION', layout='photo', text=dict(type='label', words='A label', arrives_on=on)), **kw)


def video(d, pics, said='Alpha rockets fly high today and then they land again on the same pad by the sea', gap=0.7, name='2026-12-30-x'):
    v = pathlib.Path(d) / name
    for x in ('visuals', 'voice'): (v / x).mkdir(parents=True, exist_ok=True)
    (v / 'visuals/SCENES.yaml').write_text(json.dumps(dict(scenes=[dict(paragraph=0, scene='p00.1', headline='H', source_line='10-Q.', pictures=pics)])))
    (v / 'claims.yaml').write_text(json.dumps(dict(claims=ROWS))); (v / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text=said)]))
    (v / 'voice/narration_words.json').write_text(json.dumps(dict(words=[[w, i * gap, i * gap + 0.4, 0] for i, w in enumerate(said.split())])))
    return v


def values(**g):
    with tempfile.TemporaryDirectory() as d: return F.values(video(d, [pic('a', 'Alpha', 'fly', layout='sum' if 'terms' in g else 'chart', graphic=g)]))[0]


def terms(*t): return dict(terms=[dict(big=x) for x in t])


def test_a_drawn_figure_is_its_rows_figure():
    bar = lambda shown, claim: values(bars=[dict(label='x', shown=shown, claim=claim)])
    assert not bar('+$5.2bn', 'c1') and not bar('-$3.3bn', 'c2') and not bar('36%', 'c3') and not bar('44', 'c4') and not bar('$2.4bn', 'c1') and not bar('About $1.9bn', 'c1, c2')
    for shown, claim in (('-$3.3bn', 'c1'), ('$5.3bn', 'c1'), ('37%', 'c3'), ('43', 'c4'), ('$5.2m', 'c1')): assert len(bar(shown, claim)) == 1 and shown in bar(shown, claim)[0], (shown, bar(shown, claim))
    assert not bar('5 years', 'c1') and not bar('June 2026', 'c1') and not bar('$9.9bn', '') and not bar('$9.9bn', 'c77')


def test_a_sum_on_screen_works_out():
    for good in (('+$5.2bn', '-$4.5bn', '$705m'), ('$19.6bn', '$9.6bn', 'About $10bn'), ('$1.25bn', '&#215; 12', '= $15bn'), ('$2.6bn', 'Interest, tax', 'About $4.9bn'), ('12', '23', '35 launches')): assert not values(**terms(*good)), good
    for bad in (('+$5.2bn', '-$4.5bn', '$905m'), ('$19.6bn', '$9.6bn', '$11bn'), ('$1.25bn', '&#215; 12', '= $18bn'), ('12', '23', '36 launches')): assert 'does not work out' in values(**terms(*bad))[0], bad


def test_a_source_line_over_a_made_picture_starts_with_facts():
    beat = lambda t, i=0: dict(id=f'p00.1.{i}', t0=0, dur=3, add=[dict(k='src', t=t, t0=0), dict(k='src', cr=1, t='ILLUSTRATION', t0=0)])
    with tempfile.TemporaryDirectory() as d:
        v = video(d, [pic('a', 'Alpha', 'fly'), pic('b', 'and then', 'land', credit='Photo: NASA, 2019')]); keep = scene_plan.built_pages
        try:
            got = lambda *b: (setattr(scene_plan, 'built_pages', lambda *a, **k: [(None, list(b), {})]), F.facts_lines(v)[0])[1]
            assert not got(beat('Facts: Outlet, 1 May.'), beat('NASA, 1 May.', 1)) and len(got(beat('Outlet, 1 May.'))) == 1
        finally: scene_plan.built_pages = keep


def test_the_plan_is_held_against_the_voice_as_it_is_now():
    plan = [pic('a', 'Alpha rockets', 'fly high'), pic('b', 'and then', 'land'), pic('c', 'same pad', 'sea')]
    with tempfile.TemporaryDirectory() as d:
        assert F.voice(video(d, plan))[:2] == ([], [])
        f, w, _ = F.voice(video(d, plan, said='Alpha rockets fly high now and then they rest again on the same pad by the sea')); assert f == ['p00.1.1: arrives_on "land" is not spoken in paragraph 0'], f
        f, w, _ = F.voice(video(d, plan + [pic('d', 'pad by', 'sea'), pic('e', 'by the', 'sea')], gap=0.5)); assert not f and any('after its words' in x or 'before its words' in x for x in w), w      # a faster voice: no room for them
        f, w, _ = F.voice(video(d, plan, gap=2.0)); assert any('p00.1.1 stays' in x for x in w), w      # a slower one: a picture past its limit
        got = F.run_voice(video(d, plan, said='Other words now')); assert got[0] and got[0][0].startswith('SCENE-VOICE: ')
        assert any(label == 'VOICE' for label, _ in plan_gate.checks()) and F.run_voice(d)[0] == []


def test_contract_check_says_all_three_and_an_older_video_only_warns():
    with tempfile.TemporaryDirectory() as d:
        for name, lvl in (('2026-12-30-x', 'FAIL'), ('2026-12-17-x', 'WARN')):
            out = []; F.check(video(d, [pic('a', 'Alpha', 'nothing', layout='chart', graphic=dict(bars=[dict(shown='$9bn', claim='c1')]))], name=name), lambda l, m: out.append((l, m.split(':')[0])))
            assert (lvl, 'SCENE-VALUES') in out and (lvl, 'SCENE-VOICE') in out, out
    assert 'scene_facts.check(v, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text()


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
