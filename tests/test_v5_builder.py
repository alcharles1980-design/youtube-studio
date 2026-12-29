"""The SpaceX v5 page builder (28 Dec 2026): (1) pipeline/render/engine/build.py hands a spec with BUILDER to that file; (2) a picture that is missing FAILS
the build: a placeholder reached a sample ("Picture to come" behind AUGUST 2002)."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
V5 = ROOT / 'content/2026-12-17-spacex-filings-story/visuals/v5'

def run(*a): return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)

with tempfile.TemporaryDirectory() as d:
    video = pathlib.Path(d) / 'content/v'; (video / 'visuals').mkdir(parents=True); (video / 'voice').mkdir()
    (video / 'visuals/spec.py').write_text("BUILDER = 'visuals/b.py'\nSPEC = []\n")
    (video / 'visuals/b.py').write_text("import sys, pathlib; pathlib.Path(sys.argv[2], 'mine').write_text(sys.argv[1])\n")
    r = run(ROOT / 'pipeline/render/engine/build.py', video, pathlib.Path(d) / 'work')
    assert r.returncode == 0 and (pathlib.Path(d) / 'work/mine').exists(), r.stdout + r.stderr
    if V5.exists():
        (pathlib.Path(d) / 'pipeline').symlink_to(ROOT / 'pipeline')
        import wave, yaml
        (video / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text='One line.')]))
        (video / 'voice/narration_words.json').write_text(json.dumps(dict(words=[['One', 0.0, 0.5, 0], ['line.', 0.5, 1.0, 0]])))
        for n in ('hook_mix.wav', 'body.wav'):
            with wave.open(str(video / 'voice' / n), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(16000))
        pic = dict(file='visuals/backgrounds/nowhere.jpg', from_words='One line', credit='ILLUSTRATION', text=dict(type='label', words='One', arrives_on='One', place='bottom left'))
        (video / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(dict(scenes=[dict(paragraph=0, scene='x.1', headline='One', source_line='', pictures=[pic])])))
        r = run(V5 / 'build_scenes.py', video, pathlib.Path(d) / 'w2', '--hook')
        assert r.returncode != 0 and 'V5 BUILD FAIL' in r.stderr and 'SCENES: FAIL' in r.stdout and 'nowhere' in r.stdout, r.stdout + r.stderr
if V5.exists():      # the end screen tail (Albert, 28 Dec): SCENES.yaml `end:`, default 0
    import wave, yaml
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        video = pathlib.Path(d) / 'content/v'; (video / 'visuals/backgrounds').mkdir(parents=True); (video / 'voice').mkdir(); (pathlib.Path(d) / 'pipeline').symlink_to(ROOT / 'pipeline')
        for n, mode_ in (('a', 'linear'), ('b', 'radial')):      # two pictures that are not blank and not each other
            (Image.linear_gradient('L') if mode_ == 'linear' else Image.radial_gradient('L')).resize((1920, 1080)).convert('RGB').save(video / f'visuals/backgrounds/{n}.jpg')
        (video / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text='One line.'), dict(p=1, s=0, sec='Close', text='The end.')]))
        (video / 'voice/narration_words.json').write_text(json.dumps(dict(words=[['One', 0.0, 0.5, 0], ['line.', 0.5, 1.0, 0], ['The', 4.0, 4.5, 1], ['end.', 4.5, 5.0, 1]])))
        for n, sec in (('hook_mix.wav', 4), ('body.wav', 6)):
            with wave.open(str(video / 'voice' / n), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(16000 * sec))
        def scene(p, name, t0, dur, said, word):
            pic = dict(file=f'visuals/backgrounds/{name[0]}.jpg', from_words=said, seconds=dur, credit='ILLUSTRATION', text=dict(type='key phrase', words=word, arrives_on=word, place='bottom left'))
            return dict(paragraph=p, scene=name, headline='Head', spoken=said, t0=t0, dur=dur, source_line='', pictures=[pic])
        def page(end, mode):
            doc = dict(scenes=[scene(0, 'a.1', 0, 4, 'One line.', 'line'), scene(1, 'b.1', 4, 6, 'The end.', 'end')], **({'end': end} if end else {}))
            (video / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(doc))
            work = pathlib.Path(d) / f'w_{mode}_{bool(end)}'; r = run(V5 / 'build_scenes.py', video, work, mode)
            return r, None if r.returncode else json.load(open(work / ('hook_meta.json' if mode == '--hook' else 'meta.json')))
        r, plain = page(None, '--all'); assert plain, r.stdout + r.stderr
        r, tail = page(dict(tail_s=8, line='Made with AI.'), '--all'); assert tail, r.stdout + r.stderr
        adds = lambda m: [o for b in m['beats'] for o in b['add']]
        assert plain['TOTAL'] == 10 and tail['TOTAL'] == 18, (plain['TOTAL'], tail['TOTAL'])
        assert not any(o['k'] == 'src' for o in adds(plain)), 'the ILLUSTRATION label is drawn'
        line = [o for o in adds(tail) if o.get('t') == 'Made with AI.']
        assert len(line) == 1 and line[0]['t1'] > tail['TOTAL'] and line[0]['t0'] == 11.5, line
        # SCENE-FACTS on this very page (coach2_review1 F1): the quiet end line over a made picture is no source line, so a right film is not stopped
        sys.path.insert(0, str(ROOT / 'pipeline/qa')); import scene_facts, scene_plan
        keep, scene_plan.built_pages = scene_plan.built_pages, lambda v, w=None: [(None, tail['beats'], tail)]
        try: got = scene_facts.facts_lines(video)
        finally: scene_plan.built_pages = keep
        assert not got[0] and '0 source lines' in got[2] and any(b['id'].startswith('b.1') and any(o.get('t') == 'Made with AI.' for o in b['add']) for b in tail['beats']), got
        assert all(o.get('t1', 0) <= 11.5 for o in adds(tail) if o is not line[0]), 'an overlay runs into the end screen'
        assert tail['beats'][-1]['t0'] + tail['beats'][-1]['dur'] == 18 and all(o['t0'] < 10 for o in tail['beats'][-1]['add'] if o['k'] == 'bgm'), 'the picture changes in the tail'
        # "Facts: " before the source line of a made picture (safety review of v6); a photograph keeps its line as it is
        def cited(credit):
            sc = scene(0, 'a.1', 0, 4, 'One line.', 'line'); sc['source_line'] = 'Outlet, 1 May.'; sc['pictures'][0]['credit'] = credit
            if credit.startswith('Photo'):      # a photograph lives in visuals/archive/ (scene_check)
                (video / 'visuals/archive').mkdir(exist_ok=True); shutil.copy(video / 'visuals/backgrounds/a.jpg', video / 'visuals/archive/a.jpg'); sc['pictures'][0]['file'] = 'visuals/archive/a.jpg'
            (video / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(dict(scenes=[sc, scene(1, 'b.1', 4, 6, 'The end.', 'end')])))
            work = pathlib.Path(d) / f'w_cited_{credit[:5]}'; r = run(V5 / 'build_scenes.py', video, work, '--all'); assert r.returncode == 0, r.stdout + r.stderr
            return [o['t'] for o in adds(json.load(open(work / 'meta.json'))) if o['k'] == 'src' and not o.get('cr')]
        assert cited('ILLUSTRATION') == ['Facts: Outlet, 1 May.'] and cited('PAINTED PORTRAIT') == ['Facts: Outlet, 1 May.'], (cited('ILLUSTRATION'), cited('PAINTED PORTRAIT'))
        assert cited('Photo: NASA, May 2019') == ['Outlet, 1 May.'], cited('Photo: NASA, May 2019')
        r, hook = page(dict(tail_s=8), '--hook'); assert hook and hook['TOTAL'] == 4, r.stdout + r.stderr
        r, _ = page(dict(tail_s=60), '--all'); assert r.returncode != 0 and 'end.tail_s' in r.stderr, r.stderr
if V5.exists():      # the three build stops of the draft 5d pictures review
    sys.path.insert(0, str(V5)); import stops
    assert stops.kicker('Chapter 3: The dish pays') and not any(stops.kicker(x) for x in ('Promise', 'Payoff', 'Close', 'Hook', None))
    assert stops.too_short([('a', 'gchart', 1.5, 2.5), ('b', 'gchart', 2.5, 2.5)]) == ['a gchart 1.50 s of 2.5']
    said = [['the', 1.0], ['airlines,', 1.4], ['shipping', 2.6]]
    assert stops.label_spoken('Airlines', said, 1.0, 3.0) and not stops.label_spoken('Homes', said, 1.0, 3.0)
    assert not stops.label_spoken('Shipping firms', said, 4.0, 6.0)
    assert stops.label_spoken('Starship (model)', said, 4.0, 6.0)         # the same disclosure written after the name
    assert stops.label_spoken('Model: none in 2025', said, 4.0, 6.0)      # a model disclosure, not a label of a noun
    # build-up: a full-frame graphic is never only its title
    assert stops.title_only([('a', 'chart', 0.3, 0.7), ('b', 'map', 0.1, 5.0)]) == []
    assert stops.title_only([('a', 'chart', 0.3, 5.6)]) == ['a chart first figure at 5.60 s']
    assert stops.title_only([('a', 'new kind', 0.1, 4.0)]) == ['a new kind only its title for 4.00 s']
    built = (V5 / 'build_scenes.py').read_text()
    assert 'bare = title_only(BUILDUP)' in built
    assert all(x in built for x in ('kicker(SEC[', 'short = too_short(WHOLE)', 'label_spoken(pic[', 'if UNSPOKEN', 'if short: sys.exit'))
try: from playwright.sync_api import sync_playwright
except ImportError: sync_playwright = None
if V5.exists() and sync_playwright:      # the renderers themselves: every part due at 9 s, seen at 0.6 s
    html = (V5 / 'page2.html').read_text()
    for a, b in (('__BEATS__', '[]'), ('__PARAS__', '[]'), ('__MAP__', '{"land":"","reefs":"","states":""}'), ('__FACES__', '{}'), ('__LOGO__', '""'), ('__TOTAL__', '10')): html = html.replace(a, b)
    box = dict(box=[120, 232, 1680, 700], title='T')
    cases = {'gchart': dict(items=[['2025', 5, '$5bn', 'cyan', 9], ['2026', 9, '$9bn', 'cyan', 9]]), 'gline': dict(items=[['2025', 'w', '', 9], ['2026', 'w', '', 9]]),
             'gsum': dict(items=[['$1', 'w', 'white', 9, '', None], ['$2', 'w', 'white', 9, '=', None]]), 'gshare': dict(share=.3, big='30%', sub='of it', d=9),
             'grings': dict(items=[[.3, '30%', 'x', 'cyan', 9], [.4, '40%', 'y', 'cyan', 9]]), 'glist': dict(items=[['1', 'w', 9], ['2', 'w', 9]]),
             'gwho': dict(items=[['n', '', 'cyan', 'new', 9, '', '']]), 'gmap': {'from': [0, 0, 1], 'to': [0, 0, 1], 'zoom_s': 1, 'pins': [[0, 0, 'n', '', 1, 'r', 9]]}}
    seen = '''([k, o]) => { const d = document.getElementById('fx'); d.innerHTML = O[k](o, 0.6);
      const up = e => { let v = 1; for (; e && e !== d; e = e.parentElement) v *= +getComputedStyle(e).opacity; return v; };
      const holes = [...d.querySelectorAll('[data-hole],[style*="dashed"]')].filter(e => up(e) > 0.15).length;
      return [holes, ['$5bn', '$9bn', '$1', '$2', '30%', '40%'].filter(t => [...d.querySelectorAll('*')].some(e => !e.children.length && e.textContent === t && up(e) > 0.05))]; }'''
    try:
        import os
        if pathlib.Path('/opt/pw-browsers').is_dir(): os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
        with sync_playwright() as pw, tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / 'p.html'; f.write_text(html); br = pw.chromium.launch(); pg = br.new_page(); pg.goto(f.as_uri())
            for k, o in cases.items():
                holes, early = pg.evaluate(seen, [k, {**box, **o}])
                assert holes >= 1 and not early, (k, holes, early)
            br.close()
    except Exception as e:
        if 'Executable doesn' not in str(e): raise
print('test_v5_builder: OK')
