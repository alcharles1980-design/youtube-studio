"""pipeline/qa/scene_facts.py (29 Dec 2026; INBOX i594, i633, i634, i636, i626; PROBLEMS P109): figures and sums of a scene film against the ledger, "Facts:" before the source
line of a made picture, and the picture plan against a new voice before anything is built. Run: python3 tests/test_scene_facts.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import plan_gate, scene_facts as F, scene_plan
import subprocess
ROWS = [dict(id='c1', value=5211000000, quote='Connectivity 2,367 5,211 3,147'), dict(id='c2', value=-3295000000, quote='SI 431 (3,295)'), dict(id='c3', value=0.3601, fact='ours'),
        dict(id='c4', value=35, quote='launches', note='the table: "Total launches 35 38 44"'), dict(id='c5', value=4937000000, fact='the net loss of 2025, as a plain number'),
        dict(id='c6', value=-657000000, quote='Space $(657) 754'), dict(id='c7', value=1600000000, quote='worth $1.6 billion'), dict(id='c8', value=90.9, fact='ours, cents'), dict(id='c9', quote='sales of 14,575 million'), dict(id='c10', quote='a crew of 7')]


def pic(name, words, on, **kw): return dict(dict(file=f'visuals/backgrounds/{name}.jpg', from_words=words, credit='ILLUSTRATION', layout='photo', text=dict(type='label', words='A label', arrives_on=on)), **kw)


def video(d, pics, said='Alpha rockets fly high today and then they land again on the same pad by the sea', gap=0.7, name='2026-12-30-x'):
    v = pathlib.Path(d) / name
    for x in ('visuals', 'voice'): (v / x).mkdir(parents=True, exist_ok=True)
    (v / 'visuals/SCENES.yaml').write_text(json.dumps(dict(scenes=[dict(paragraph=0, scene='p00.1', headline='H', source_line='10-Q.', pictures=pics)])))
    (v / 'claims.yaml').write_text(json.dumps(dict(claims=ROWS))); (v / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text=said)]))
    (v / 'voice/narration_words.json').write_text(json.dumps(dict(words=[[w, i * gap, i * gap + 0.4, 0] for i, w in enumerate(said.split())])))
    return v


def judged(graphics='', words='A label', headline='H', **g):
    """-> (fails, warns) of one full-frame graphic, or of the panel in a graphics.yaml text."""
    with tempfile.TemporaryDirectory() as d:
        full = dict(layout='sum' if 'terms' in g else 'chart', graphic=g) if g else {}
        v = video(d, [pic('a', 'Alpha', 'fly', **full)]); f = v / 'visuals/SCENES.yaml'; f.write_text(f.read_text().replace('A label', words).replace('"headline": "H"', f'"headline": "{headline}"'))
        if graphics: (v / 'visuals/v5').mkdir(); (v / 'visuals/v5/graphics.yaml').write_text(graphics)
        return F.values(v)[:2]


def values(*a, **g): return judged(*a, **g)[0]


def terms(*t, claims='c1 c2 c3 c4 c5 c6 c7'): return dict(terms=[dict(big=x) if isinstance(x, str) else dict(big=x[0], claim=x[1], small=x[2] if len(x) > 2 else '') for x in t])


def sums(*t, ops=None, last=''):      # only what the sum itself says: the rows are another test's
    g = terms(*t); g['terms'][-1]['small'] = last
    return [x for x in values(**dict(g, **({'ops': ops} if ops else {}))) if 'names no ledger row' not in x]


def test_a_drawn_figure_is_its_rows_figure():
    bar = lambda shown, claim, label='x': values(bars=[dict(label=label, shown=shown, claim=claim)])
    for shown, claim in (('+$5.2bn', 'c1'), ('-$3.3bn', 'c2'), ('36%', 'c3'), ('44', 'c4'), ('$2.4bn', 'c1'), ('About $1.9bn', 'c1, c2'), ('nearly $5,000m', 'c5'), ('$1.6bn', 'c7'), ('91\u00a2', 'c8'), ('$14.6bn', 'c9'), ('5 years', 'c1'), ('June 2026', 'c1')):
        assert not bar(shown, claim), (shown, bar(shown, claim))
    for shown, claim in (('-$3.3bn', 'c1'), ('$5.3bn', 'c1'), ('37%', 'c3'), ('43', 'c4'), ('$5.2m', 'c1'), ('About $4.8bn', 'c5'), ('80\u00a2', 'c8'), ('$14.6m', 'c7'), ('$15.6bn', 'c9'), ('$9.9bn', 'c77'), ('$9.9bn', '')): assert len(bar(shown, claim)) == 1 and shown in bar(shown, claim)[0] or claim == 'c77' and 'c77' in bar(shown, claim)[0], (shown, bar(shown, claim))


def test_a_loss_is_not_drawn_as_a_profit():      # review F2
    bar = lambda shown, claim, label='x', **k: values(bars=[dict(label=label, shown=shown, claim=claim)], **k)
    for shown, claim, label in (('+$3.3bn', 'c2', 'AI'), ('$3.3bn', 'c2', 'AI'), ('$3.3bn', 'c2', 'AI profit'), ('-$5.2bn', 'c1', 'Starlink'), ('+$657m', 'c6', 'Rockets')): assert len(bar(shown, claim, label)) == 1, (shown, bar(shown, claim, label))
    for shown, claim, label in (('$3.3bn', 'c2', 'AI loss'), ('-$4.9bn', 'c5', 'Net loss'), ('$4.9bn', 'c5', 'Net loss')): assert not bar(shown, claim, label), (shown, bar(shown, claim, label))
    assert not judged(bars=[dict(label='AI', shown='$3.3bn', claim='c2')], headline='AI lost money')[0]


def test_a_sum_on_screen_works_out():
    for good in (('+$5.2bn', '-$4.5bn', '$705m'), ('$19.6bn', '$9.6bn', 'About $10bn'), ('$1.25bn', '&#215; 12', '= $15bn'), ('$2.6bn', 'Interest, tax', 'About $4.9bn'), ('12', '23', '35 launches'), ('$5bn', '&minus; $2bn', '= $3bn'), ('$5bn', '+ $2bn', '= $7bn')): assert not sums(*good), (good, sums(*good))
    for bad in (('+$5.2bn', '-$4.5bn', '$905m'), ('$19.6bn', '$9.6bn', '$11bn'), ('$1.25bn', '&#215; 12', '= $18bn'), ('12', '23', '36'), ('+$5.2bn', '+$4.5bn', '$705m'), ('$10bn', '-$4bn', '= $14bn'), ('$5bn', '+ $2bn', '= $3bn')): assert any('does not work out' in x for x in sums(*bad)), bad


def test_a_sum_is_worked_out_with_the_signs_the_page_draws():      # review F2: the builder draws `ops`, not the sign in the term
    minus = ['', '&minus;', '=']; plus = ['', '+', '=']
    assert not sums('+$5.2bn', '-$4.5bn', '$705m', ops=minus) and not sums('$19.6bn', '$9.6bn', 'About $10bn', ops=minus) and not sums('$2.6bn', 'Interest', '$4.9bn', ops=plus) and not sums('$9.6bn', '$8bn', ops=['', '&gt;'])
    assert not sums('$3bn', '$5bn', '$2bn', ops=minus, last='short') and not sums('NASA', '$1.6bn', ops=['', '=']) and not sums('$51.3bn', 'rented', '$9bn', ops=['', '&rarr;', ' '])
    for bad in ((('+$5.2bn', '-$4.5bn', '$705m'), plus), (('$19.6bn', '$9.6bn', 'About $10bn'), plus), (('$19.6bn', '$9.6bn', '$29.2bn'), minus), (('$3bn', '$5bn', '$2bn'), minus), (('$8bn', '$9.6bn'), ['', '&gt;']), (('+$5.2bn', '+$4.5bn', '$705m'), minus)): assert sums(*bad[0], ops=bad[1]), bad


def test_bars_and_rings_are_drawn_to_the_scale_of_their_labels():      # review F3, his P22
    def faults(*b, kind='bars', at='value'): return [x for x in values(**{kind: [dict({'shown': s, 'label': 'x', 'claim': 'c1', at: v}) for s, v in b]}) if 'scale' in x or 'drawn' in x]
    for good in ((('$19.6bn', 19.6), ('$14.6bn', 14.6)), (('+$4.4bn', 4.4), ('-$657m', -0.657)), (('about $100bn', 100.0), ('about $90bn', 89.9)), (('44', 44), ('35', 35)), (('$2.18', 2.18), ('91\u00a2', 0.91)), (('over $50bn', 52),), (('0.6 GW', 0.6), ('1.7 GW', 1.7))): assert not [x for x in faults(*good) if 'scale' in x], (good, faults(*good))
    for bad in ((('$19.6bn', 19.6), ('$14.6bn', 5)), (('$19.6bn', 19.6), ('$14.6m', 14.6)), (('+$4.4bn', 4.4), ('-$657m', 0.657)), (('+$4.4bn', -4.4), ('$2bn', 2)), (('44', 44), ('35', 25))): assert len([x for x in faults(*bad) if 'not to scale' in x]) == 1, (bad, faults(*bad))
    ring = lambda s, v: [x for x in faults((s, v), kind='rings', at='share') if 'drawn' in x and 'minus' not in x]
    assert not ring('36%', 0.36) and not ring('52%', 0.519) and not ring('1 in 8', 0.121) and not ring('2/3', 0.667) and not ring('80%+', 0.8) and ring('36%', 0.63) and ring('1 in 8', 0.21) and ring('36%', 36)


def test_panels_split_bars_and_words_are_read_too():
    panel = lambda t: values(f'p00.1.0: {t}\n')
    assert not panel('{mode: bars, title: T, items: [["Starlink", 5.2, "+$5.2bn", lime], ["Rockets", -0.657, "-$657m", red]]}') and not panel('{mode: sum, items: [["$1.6bn", "a"], ["&#8594;", ""]]}') and not panel('{mode: share, share: 0.36, big: "36%", sub: x}')
    for t in ('{mode: bars, items: [["Starlink", 5.2, "+$5.2bn", lime], ["Rockets", 0.657, "+$657m", red]]}', '{mode: sum, items: [["$1.7bn", "a"]]}', '{mode: sum, items: [["$7m", "a"]]}', '{mode: share, share: 0.36, big: "39%", sub: x}'): assert panel(t), t
    split = lambda parts, total='$14.6bn': values(f'split:\n  "Some": {{total: "{total}", total_label: x, parts: {parts}}}\n', **terms(('Some', 'c1', 'a'), ('Some', 'c5', 'b')))
    assert not [x for x in split('[0.36, 0.34]') if 'gives' in x] and any('gives' in x for x in split('[0.7, 0.3]')) and any('add up' in x for x in split('[0.36, 0.34]')) and any('no ledger row' in x for x in split('[0.36, 0.64]', '$16.9bn'))
    assert not judged(words='Worth $1.6 billion', headline='AI lost $3.3bn')[1] and len(judged(words='Worth $1.6 million', headline='AI made $3.3bn')[1]) == 2


def test_another_figure_of_the_rows_words_is_listed():      # review N1: it may be the right one, so it is a warning
    f, w = judged(bars=[dict(label='x', shown='$2.4bn', claim='c1')]); assert not f and len(w) == 1 and 'another figure' in w[0], (f, w)
    assert judged(bars=[dict(label='x', shown='$5.2bn', claim='c1')]) == ([], [])


def test_a_source_line_over_a_made_picture_starts_with_facts():
    beat = lambda t, i=0: dict(id=f'p00.1.{i}', t0=0, dur=3, add=[dict(k='src', t=t, t0=0), dict(k='src', cr=1, t='ILLUSTRATION', t0=0)])
    with tempfile.TemporaryDirectory() as d:
        v = video(d, [pic('a', 'Alpha', 'fly'), pic('b', 'and then', 'land', credit='Photo: NASA, 2019')]); keep = scene_plan.built_pages
        try:
            got = lambda *b: (setattr(scene_plan, 'built_pages', lambda *a, **k: [(None, list(b), {})]), F.facts_lines(v)[0])[1]
            assert not got(beat('Facts: Outlet, 1 May.'), beat('NASA, 1 May.', 1)) and len(got(beat('Outlet, 1 May.'))) == 1
            f = v / 'visuals/SCENES.yaml'; f.write_text(json.dumps(dict(json.loads(f.read_text()), end=dict(line="Most of it's made with AI."))))      # review F1: P32's quiet line is no source line
            assert not got(dict(beat('Facts: Outlet.'), add=[dict(k='src', t='Most of it&#x27;s made with AI.', t0=0)])) and len(got(beat('Outlet, 1 May.'))) == 1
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


def test_by_hand_on_a_video_with_no_scene_file():      # review N3
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/scene_facts.py'), d], capture_output=True, text=True, timeout=60); assert r.returncode == 0 and 'nothing to check' in r.stdout and not r.stderr, r.stderr
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/scene_facts.py'), str(video(d, [pic('a', 'Alpha', 'nothing')]))], capture_output=True, text=True, timeout=60); assert r.returncode == 1 and 'arrives_on "nothing"' in r.stdout, r.stdout + r.stderr


def test_contract_check_says_all_three_and_an_older_video_only_warns():
    with tempfile.TemporaryDirectory() as d:
        for name, lvl in (('2026-12-30-x', 'FAIL'), ('2026-12-17-x', 'WARN')):
            out = []; F.check(video(d, [pic('a', 'Alpha', 'nothing', layout='chart', graphic=dict(bars=[dict(shown='$9bn', claim='c1')]))], name=name), lambda l, m: out.append((l, m.split(':')[0])))
            assert (lvl, 'SCENE-VALUES') in out and (lvl, 'SCENE-VOICE') in out, out
    assert 'scene_facts.check(v, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text()


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
