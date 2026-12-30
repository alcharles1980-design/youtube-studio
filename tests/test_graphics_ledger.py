"""The ledger graphics (29 Dec 2026): number, unit, date and source label come from a claims.yaml row id and nowhere else; a number typed into free text is refused; the v6 drawing code
draws what was built (run in node, as the runner has it); in a scene film SCENES.yaml names a design and row ids, the checks read the finished words and the builder draws them. pipeline/render/graphics/graphics.py and graphics.js. Run: python3 tests/test_graphics_ledger.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/render/graphics'))
import graphics as G


def r(i, value=None, unit=None, as_of='2026-09-30', **kw):
    return dict(dict(id=i, fact=f'fact of {i}', value=value, unit=unit, as_of=as_of, source='Acme Q3 results release, page 4', kind='primary', says=[]), **kw)


ROWS = {x['id']: x for x in [
    r('a', 2791000000, 'USD'), r('b', -1211000000, 'USD'), r('c', 3100000000, 'USD a month', as_of='2028-01-31', said_on='2026-11-18', quote='about $3.1 billion per month once delivered'),
    r('d', 0.3601, 'fraction', kind='own', source=None), r('e', 80, 'percent', screen_source='Acme prospectus'), r('f', 4, 'times'), r('g', None, None, as_of='2026-03-31', happened_on='2006-03'),
    r('h', 300, 'km', as_of='2026-03-31', happened_on='2008-09-28'), r('i', 12, None), r('j', 5, 'USD', source='x' * 140)]}


def refused(spec, word):
    try: G.build(ROWS, spec)
    except G.Refused as e: assert word in str(e), (word, str(e)); return
    raise AssertionError(f'not refused: {spec}')


def test_figure_unit_date_and_source_come_from_the_row():
    assert [G.figure(ROWS[k]) for k in 'abcdefh'] == ['$2.79bn', '-$1.21bn', '$3.1bn a month', '36%', '80%', '4x', '300 km']
    assert G.date(ROWS['g'], 'happened_on') == 'March 2006' and G.date(ROWS['h'], 'happened_on', 'day') == '28 September 2008'
    o, src = G.build(ROWS, dict(design='number', id='a', label='Operating income'))
    assert o['items'][0][0] == '$2.79bn' and src['t'] == 'Facts: Acme Q3 results release.'
    assert G.build(ROWS, dict(design='share', id='d', label='of sales'))[1]['t'] == 'Facts: our arithmetic.'
    assert G.build(ROWS, dict(design='share', id='e', label='of weight'))[1]['t'] == 'Facts: Acme prospectus.'


def test_the_seven_designs():
    o = G.build(ROWS, dict(design='compare', bars=[dict(id='a', label='Rockets'), dict(id='b', label='AI')]))[0]
    assert o['k'] == 'gchart' and [(i[1], i[2]) for i in o['items']] == [(2791000000, '$2.79bn'), (-1211000000, '-$1.21bn')]
    assert G.build(ROWS, dict(design='share', id='d', label='x'))[0]['share'] == 0.3601 and G.build(ROWS, dict(design='share', id='e', label='x'))[0]['share'] == 0.8
    o = G.build(ROWS, dict(design='timeline', points=[dict(id='g', words='failed', state='x'), dict(id='h', words='orbit', state='ok', precision='day')]))[0]
    assert o['items'] == [['March 2006', 'failed', 'x'], ['28 September 2008', 'orbit', 'ok']]
    o = G.build(ROWS, dict(design='ranked', items=[dict(id='b', label='AI'), dict(id='a', label='Group')]))[0]
    assert o['items'] == [['1', 'Group: $2.79bn'], ['2', 'AI: -$1.21bn']]
    o = G.build(ROWS, dict(design='flow', steps=[dict(id='a', label='Sales'), dict(id='a', label='Spent', sign='-')]))[0]
    assert [i[0] for i in o['items']] == ['$2.79bn', '$2.79bn'] and o['items'][1][4] == '&minus;'
    o = G.build(ROWS, dict(design='quote', id='c', by='Acme filing', words='about $3.1 billion per month'))[0]
    assert o['q'] == 'about $3.1 billion per month' and o['by'] == 'Acme filing, November 2026'


def test_what_cannot_come_from_the_ledger_is_refused():
    refused(dict(design='number', id='zz', label='x'), 'not a row')
    refused(dict(design='number', id='g', label='x'), 'no numeric value')
    refused(dict(design='number', id='i', label='x'), 'no unit')
    refused(dict(design='number', id='a', label='Up 40% in a year'), '40')
    refused(dict(design='number', id='a', title='Best in 2025', label='x'), '2025')
    refused(dict(design='number', id='j', label='x'), 'screen_source')
    refused(dict(design='compare', bars=[dict(id='a', label='x'), dict(id='e', label='y')]), 'different units')
    refused(dict(design='share', id='a', label='x'), 'not a part')
    refused(dict(design='quote', id='c', by='Acme', words='about $4 billion'), 'letter for letter')
    refused(dict(design='quote', id='a', by='Acme'), 'quote')
    refused(dict(design='timeline', points=[dict(id='h', words='x'), dict(id='g', words='y')]), 'date order')
    refused(dict(design='pie', id='a'), 'not one of')
    out, bad = G.build_all_from(ROWS, dict(ok=dict(design='number', id='a', label='x'), no=dict(design='number', id='zz', label='x'), odd=dict(design='compare', bars=['a', 'b'])))
    assert list(out) == ['ok'] and len(bad) == 2


def test_the_v6_code_draws_the_figures():
    node = shutil.which('node'); assert node, 'node is needed (the runner has it)'
    specs = [dict(design='number', id='a', label='Income'), dict(design='compare', bars=[dict(id='a', label='Rockets'), dict(id='b', label='AI')]), dict(design='share', id='d', label='of sales'),
             dict(design='timeline', points=[dict(id='g', words='failed'), dict(id='h', words='orbit')]), dict(design='ranked', items=[dict(id='a', label='Group'), dict(id='b', label='AI')]),
             dict(design='flow', steps=[dict(id='a', label='Sales'), dict(id='b', label='Spent')]), dict(design='quote', id='c', by='Acme')]
    overlays = [o for s in specs for o in G.build(ROWS, s)]
    js = (ROOT / 'pipeline/render/graphics/graphics.js').read_text() + f'\nfor(const o of {json.dumps(overlays)}) console.log(JSON.stringify(O[o.k](o,6)));'
    p = subprocess.run([node, '-'], input=js, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    drawn = [json.loads(l) for l in p.stdout.splitlines()]
    for o, h in zip(overlays, drawn): assert 'undefined' not in h and 'NaN' not in h, (o['k'], h[:400])
    text = ' '.join(drawn)
    for want in ('$2.79bn', '-$1.21bn', '36%', 'March 2006', 'Group: $2.79bn', 'Acme Q3 results release'): assert want in text, want
    assert 'rotateY' not in text and 'perspective' not in text      # no 3D depth
    assert '<script>' in G.page(overlays) and '</script><' not in json.dumps(overlays)


def scene_film(d, graphics_by_scene, source_line=''):
    """a scene film on disk: one picture a scene, each with a ledger graphic"""
    import wave, yaml
    from PIL import Image
    video = pathlib.Path(d) / 'content/v'; (video / 'visuals/backgrounds').mkdir(parents=True); (video / 'voice').mkdir()
    link = pathlib.Path(d) / 'pipeline'; link.symlink_to(ROOT / 'pipeline')
    (video / 'claims.yaml').write_text(yaml.safe_dump(dict(claims=list(ROWS.values()))))
    scenes, lines, words = [], [], []
    for n, g in enumerate(graphics_by_scene):
        im = Image.effect_mandelbrot((1920, 1080), (-2 + n * 0.2, -1.2, 0.6 + n * 0.1, 1.2), 40).convert('RGB'); im.save(video / f'visuals/backgrounds/p{n}.jpg')
        said = 'here is the figure now'
        words += [[w, n * 10 + k * 0.4, n * 10 + k * 0.4 + 0.3, n] for k, w in enumerate(said.split())]; lines.append(dict(p=n, s=0, sec='Hook', text=said))
        pic = dict(file=f'visuals/backgrounds/p{n}.jpg', from_words='here is', seconds=10, credit='ILLUSTRATION', graphic=g, text=dict(type='key phrase', words='Look', arrives_on='figure', place='bottom left'))
        scenes.append(dict(paragraph=n, scene=f's.{n}', headline=f'Head {n}', spoken=said, t0=n * 10, dur=10, source_line=source_line, pictures=[pic]))
    (video / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(dict(scenes=scenes)))
    (video / 'voice/lines.json').write_text(json.dumps(lines)); (video / 'voice/narration_words.json').write_text(json.dumps(dict(words=words)))
    for name, sec in (('hook_mix.wav', min(len(scenes), 4) * 10), ('body.wav', max(len(scenes) - 4, 1) * 10)):
        with wave.open(str(video / 'voice' / name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(16000 * sec))
    return video


SEVEN = [dict(design='number', id='a', label='Income', on='figure'), dict(design='compare', bars=[dict(id='a', label='Rockets'), dict(id='h2', label='AI', places=0)]),
         dict(design='share', id='d', label='of sales', about=True, places=0), dict(design='timeline', points=[dict(id='g', words='failed', state='x'), dict(id='h', words='orbit', state='ok')]),
         dict(design='ranked', items=[dict(id='b', label='AI'), dict(id='a', label='Group')]), dict(design='flow', steps=[dict(id='a', label='Sales'), dict(id='b', label='Spent', sign='=')]),
         dict(design='quote', id='c', by='Acme filing')]


def test_the_scene_checks_read_the_finished_words_and_the_builder_draws_all_seven():
    ROWS['h2'] = r('h2', 1234000000, 'USD')
    build = ROOT / 'content/2026-12-17-spacex-filings-story/visuals/v5/build_scenes.py'
    assert build.exists()
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import card_sources, scene_plan
    with tempfile.TemporaryDirectory() as d:
        video = scene_film(d, SEVEN)
        text = ' | '.join(t for _, t in scene_plan.screen_texts(video))
        for want in ('$2.79bn', '$1bn', 'About 36%', 'March 2006', 'Group: $2.79bn', 'per month once delivered', 'Facts: Acme Q3 results release.'): assert want in text, (want, text)
        assert not card_sources.run(video)[0], card_sources.run(video)[0]      # the fact check of the screen passes on the row's own source line
        plan = scene_plan.plan(video)['steps']; assert [s['layout'] for s in plan][-3:] == ['chart', 'chart', 'quote'] and not any('?' in s['layout'] for s in plan), plan
        p = subprocess.run([sys.executable, str(build), str(video), str(pathlib.Path(d) / 'work'), '--all'], capture_output=True, text=True, timeout=300)
        assert p.returncode == 0, p.stdout[-1500:] + p.stderr[-1500:]
        beats = json.loads((pathlib.Path(d) / 'work/meta.json').read_text())['beats']
        drawn = [[o['k'] for o in b['add'] if o['k'].startswith('g')] for b in beats]
        assert drawn == [['gsum'], ['gchart'], ['gshare'], ['gline'], ['glist'], ['gsum'], ['gquote']], drawn
        assert [i[2] for i in [o for o in beats[3]['add'] if o['k'] == 'gline'][0]['items']] == ['x', 'ok']
    with tempfile.TemporaryDirectory() as d:      # a source line typed by hand that names no document of the row: the fact check of the screen catches it
        keep, ROWS['a'] = ROWS['a'], dict(ROWS['a'], source='SpaceX 424B4, cover page')
        assert not card_sources.run(scene_film(d + '/right', SEVEN[:1]))[0]
        video = scene_film(d, SEVEN[:1], source_line='SpaceX Q3 2026 release.'); ROWS['a'] = keep
        fails, _ = card_sources.run(video)
        assert fails and '$2.79bn' in fails[0], fails


def test_a_bad_ledger_graphic_fails_the_scene_check_and_names_the_picture():
    import scene_check
    with tempfile.TemporaryDirectory() as d:
        video = scene_film(d, [dict(design='number', id='zz', label='x')])
        s, why = scene_check.load_scenes(video / 'visuals/SCENES.yaml')
        assert s is None and 's.0.0' in why and 'not a row' in why, why
        p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/scene_check.py'), 'plan', str(video / 'visuals/SCENES.yaml'), '--video', str(video)], capture_output=True, text=True)
        assert p.returncode == 1 and 'not a row' in p.stdout, p.stdout + p.stderr


def test_a_loss_is_drawn_as_a_loss_on_the_built_page():      # pictures review 1, P1
    ROWS.update(cash=r('cash', 9631000000, 'USD'), spent=r('spent', 19593000000, 'USD'), gap=r('gap', -9962000000, 'USD'), loss=r('loss', -4937000000, 'USD'))
    flows = [dict(design='flow', steps=[dict(id='cash', label='Cash'), dict(id='spent', label='Spent', sign='-'), dict(id='gap', label='for the quarter', sign='=')]),
             dict(design='flow', steps=[dict(id='cash', label='Sales'), dict(id='loss', label='Net')])]
    build = ROOT / 'content/2026-12-17-spacex-filings-story/visuals/v5/build_scenes.py'
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import scene_drawn
    with tempfile.TemporaryDirectory() as d:
        video = scene_film(d, flows); work = pathlib.Path(d) / 'work'
        p = subprocess.run([sys.executable, str(build), str(video), str(work), '--all'], capture_output=True, text=True, timeout=300)
        assert p.returncode == 0, p.stdout[-1500:] + p.stderr[-1500:]
        beats = json.loads((work / 'meta.json').read_text())['beats']
        sums = [[o for o in b['add'] if o['k'] == 'gsum'][0]['items'] for b in beats]
        assert [i[0] for i in sums[0]] == ['$9.63bn', '$19.6bn', '-$9.96bn'], sums[0]
        assert [i[0] for i in sums[1]] == ['$9.63bn', '-$4.94bn'], sums[1]
        assert not any(i[5] for s in sums for i in s), 'a bar is drawn for a sum that goes below zero'
        pages = [(None, 0.0, beats)]
        assert not scene_drawn.completeness(video, pages)[0]
        sums[0][2][0] = '$9.96bn'      # what the page drew before: the scene check reads the DRAWN words, not the plan's
        fails = scene_drawn.completeness(video, pages)[0]
        assert any('minus' in f and '$9.96bn' in f for f in fails), fails
    with tempfile.TemporaryDirectory() as d:      # a builder that strips the minus again cannot film it
        video = scene_film(d, flows[:1]); broken = pathlib.Path(d) / 'b'; shutil.copytree(build.parent, broken / 'v5')
        code = (broken / 'v5/build_scenes.py').read_text(); assert "if ops[i] in minus else" in code
        (broken / 'v5/build_scenes.py').write_text(code.replace("if ops[i] in minus else", "if ops[i] else"))
        p = subprocess.run([sys.executable, str(broken / 'v5/build_scenes.py'), str(video), str(pathlib.Path(d) / 'w'), '--all'], capture_output=True, text=True, timeout=300)
        assert p.returncode != 0 and 'does not draw what its claims.yaml rows hold' in p.stderr, p.stdout[-800:] + p.stderr[-800:]
    refused(dict(design='flow', steps=[dict(id='cash', label='x'), dict(id='loss', label='y', sign='+')]), 'minus figure')
    refused(dict(design='flow', steps=[dict(id='cash', label='x'), dict(id='loss', label='y', sign='-')]), 'minus figure')


def test_a_date_is_the_date_said_or_happened_never_as_of():      # pictures review 1, P2
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import ledger_drawn as L
    o = G.build(ROWS, dict(design='quote', id='c', by='Acme filing'))[0]
    assert o['by'] == 'Acme filing, November 2026', o['by']      # as_of is January 2028
    ROWS.update(q=r('q', None, None, quote='we will', as_of='2028-01-31'), ev=r('ev', None, None, as_of='2026-03-31'), y=r('y', None, None, happened_on='2015'))
    refused(dict(design='quote', id='q', by='Acme'), 'said_on')
    refused(dict(design='timeline', points=[dict(id='ev', words='landed'), dict(id='h', words='orbit')]), 'happened_on')
    refused(dict(design='timeline', points=[dict(id='h', words='z'), dict(id='y', words='x', precision='month')]), 'not held to the month')
    assert G.build(ROWS, dict(design='timeline', points=[dict(id='h', words='z'), dict(id='y', words='x')]))[0]['items'][1][0] == '2015'
    assert L.faults(ROWS, 'quote', ['c'], ['Acme, January 2028']) and not L.faults(ROWS, 'quote', ['c'], ['Acme, November 2026'])
    assert L.faults(ROWS, 'timeline', ['h'], ['March 2026']) and not L.faults(ROWS, 'timeline', ['h'], ['September 2008'])


def test_the_drawn_words_are_read_against_value_sign_and_unit():
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import ledger_drawn as L
    ROWS.update(mm=r('mm', 396000000, 'USD'), half=r('half', 2.175, 'USD capex per USD revenue'), grow=r('grow', 35, 'percent a year'), tiny=r('tiny', 0.0004, 'fraction'),
                edge=r('edge', 999999999, 'USD'), over=r('over', 22000, 'employees'))
    for i, good, bad in (('a', '$2.79bn', ['-$2.79bn', '$2.79m', '2.79bn', '$2.9bn', '$2.79bn a month']), ('b', '-$1.21bn', ['$1.21bn']), ('mm', '$396m', ['$396bn']),
                         ('d', '36%', ['36', '$36', '63%']), ('c', '$3.1bn a month', ['$3.1bn']), ('f', '4x', ['4%'])):
        assert not L.faults(ROWS, 'number', [i], [good]), (i, good, L.faults(ROWS, 'number', [i], [good]))
        for x in bad: assert L.faults(ROWS, 'number', [i], [x]), (i, x)
    assert G.figure(ROWS['half']) == '2.18 USD capex per USD revenue' and G.figure(ROWS['edge']) == '$1bn' and G.figure(ROWS['mm']) == '$396m'
    refused(dict(design='share', id='grow', label='x'), 'screen_unit')
    ROWS['grow']['screen_unit'] = 'a year'; assert G.figure(ROWS['grow']) == '35% a year' and not L.faults(ROWS, 'number', ['grow'], ['35% a year']) and L.faults(ROWS, 'number', ['grow'], ['35%'])
    refused(dict(design='number', id='tiny', label='x'), 'drawn as 0')
    assert G.build(ROWS, dict(design='number', id='over', label='x', about=True))[0]['items'][0][0] == 'About 22,000 employees'
    refused(dict(design='number', id='over', label='x', over=True), 'does not read')
    refused(dict(design='compare', bars=[dict(id='a', label='x', prefix='Over'), dict(id='b', label='y')]), 'does not read')


def test_a_hedge_in_the_row_that_the_screen_drops_is_warned():      # pictures review 2, Q2
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import ledger_drawn as L
    rows = dict(c=r('c', 22000, 'employees', fact='Over 22,000 employees'), d=r('d', 60, 'satellites', fact='a plan of up to 60 satellites'), e=r('e', 60, 'satellites', fact='up to 600 planned; 60 flew'))
    said = lambda i, small='staff': L.hedges(rows, dict(terms=[dict(claim=i, big=f'{rows[i]["value"]:,} x', small=small)]), 'number')
    assert 'over' in said('c')[0] and 'up to' in said('d')[0] and not said('e')
    assert not said('c', 'over this many staff')


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
