#!/usr/bin/env python3
"""A video built from visuals/SCENES.yaml (28 Dec 2026): the picture checks and the upload sheet read the scene file, not spec.py or the old
imagery_plan.json beside it. No media, no network, nothing heavy."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
for d in ('pipeline/qa', 'pipeline/publish'): sys.path.insert(0, str(ROOT / d))
import ai_disclosure, card_sources, contract_check as cc, imagery_plan as ip, media_listed, plan_holds, publish_prep, variety_check

bad = []
def check(name, ok, got=''):
    print(('ok   ' if ok else 'BAD  ') + name + ('' if ok else f'   -> {str(got)[:300]}'))
    if not ok: bad.append(name)


def safe(fn):
    try: return fn()
    except BaseException as e: return f'{type(e).__name__}: {e}'


def scene_words(el):
    import scene_plan
    return scene_plan.drawn_texts(el)


def pic(name, words, credit, on, text, typ='label'):
    return f'  - file: visuals/backgrounds/{name}.jpg\n    from_words: "{words}"\n    seconds: 2.0\n    credit: "{credit}"\n    text: {{type: {typ}, words: "{text}", arrives_on: "{on}", at_about_s: 1.0, place: bottom left}}\n'


def video(tmp, name='2026-12-30-scene-test', scenes=True, figure='$9bn', source='10-Q, Q3 2026.'):
    v = pathlib.Path(tmp) / name
    for d in ('visuals/backgrounds', 'visuals/v5', 'voice'): (v / d).mkdir(parents=True, exist_ok=True)
    said = ['Alpha rockets fly high today.', 'Beta dishes sell very well indeed.']
    # a panel's character code, as the real graphics file writes a times sign
    (v / 'visuals/v5/graphics.yaml').write_text('p01.1.0: {mode: sum, title: "DISHES", items: [["&#215; 12", "", cyan]]}\n')
    (v / 'voice/lines.json').write_text(json.dumps([{'p': p, 's': 0, 'sec': 'Hook' if p == 0 else 'Chapter 1: Dishes', 'text': t} for p, t in enumerate(said)]))
    words, t = [], 0.0
    for p, line in enumerate(said):
        for w in line.split(): words.append([w, round(t, 2), round(t + 1.0, 2), p]); t += 1.0
        t += 2.0
    (v / 'voice/narration_words.json').write_text(json.dumps({'words': words}))
    (v / 'claims.yaml').write_text('claims:\n- id: c1\n  value: 9000000000\n  source: 10-Q Q3 2026\n  fact: sales 9bn\n  quote: sales of 9bn\n')
    if scenes:
        (v / 'visuals/SCENES.yaml').write_text(
            f'scenes:\n- paragraph: 0\n  scene: p00.1\n  headline: "Rockets"\n  source_line: "10-Q, Q3 2026."\n  pictures:\n' + pic('one', 'Alpha rockets', 'ILLUSTRATION', 'high', 'Rockets fly')
            + pic('two', 'high today', 'Photo: NASA, May 2020', 'today', 'Today') + f'- paragraph: 1\n  scene: p01.1\n  headline: "Dishes"\n  source_line: "{source}"\n  pictures:\n'
            + pic('three', 'Beta dishes', 'PAINTED PORTRAIT', 'sell', figure, 'figure'))
    (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': [{'p': 0, 'j': 0, 't0': 0, 'dur': 2, 'images': ['old_card']}]}))
    (v / 'visuals/spec.py').write_text('SPEC = [{"bg": "paper", "steps": [[{"k": "card", "big": "77"}]]}]\nHOOK_PARAGRAPHS = 1\n')
    return v


with tempfile.TemporaryDirectory() as tmp:
    v = video(tmp)
    pl = ip.plan(v)
    check('v5: the plan is the scene file, not the old plan beside it', [s['images'] for s in pl['steps']] == [['one'], ['two'], ['three']], pl['steps'])
    t = [s['t0'] for s in pl['steps']]
    check('v5: a picture starts with its from_words in the narration, not at an estimate', len(t) == 3 and t[0] == 0.0 and t[1] == 2.75 and abs(t[2] - 5.55) < 0.01, t)

    rels = safe(lambda: media_listed.used(v))
    check('v5: the media list is the pictures of the scene file', rels == [f'visuals/backgrounds/{n}.jpg' for n in ('one', 'three', 'two')], rels)

    up = v / 'UPLOAD.md'; up.write_text('Tick the altered or synthetic content box: **Yes**\n'); (v / 'metadata.json').write_text(json.dumps({'ai_disclosure': True}))
    f, w, i = ai_disclosure.run(v)
    check('v5: a picture credited ILLUSTRATION or PAINTED PORTRAIT counts as realistic AI-made', 'needed' in i and '2 AI-made' in i and not f, (f, i))
    for n, line in enumerate(('**Altered or synthetic content label (YouTube Studio):** **No**.', "- YouTube's AI question: no, nothing realistic (altered or synthetic content).",
                              'Do not tick the altered or synthetic content box.')):
        up.write_text(line + '\n'); f, w, i = ai_disclosure.run(v)
        check(f'v5: "No" to the altered-content question fails ({n})', any('answers No' in x for x in f), f)
    (v / 'metadata.json').write_text('{}'); f, w, i = ai_disclosure.run(v)
    check('v5: realistic pictures with no flag in metadata.json fail', any('ai_disclosure' in x for x in f), f)

    facts = safe(lambda: publish_prep.ai_facts(publish_prep.scene_pictures(v), False))
    check('v5: the upload sheet answers Yes and counts what the film shows', '**Yes**' in facts and '1 realistic AI-made' in facts and '1 AI-made painted portraits of real people' in facts and '1 real photographs' in facts, facts)
    check('v5: it never says drawn, non-realistic or copies no real person', not any(x in facts for x in ('drawn', 'non-realistic', 'copies no real person')), facts)
    check('v5: the sheet\'s own Yes line passes the No test', not ai_disclosure.NO.search(facts.lower()) if hasattr(ai_disclosure, 'NO') else False)

    said = safe(lambda: scene_words({'k': 'say', 'words': [['the', 0.0], ['4.4', 0.017], ['billion', 1.337]], 't0': 3.0}))
    check('v6: a quote drawn word by word gives its words and no start time', said == ['the', '4.4', 'billion'], said)
    flagged = {'contains_synthetic_media': True}
    check('v5: the synthetic-media flag alone never says AI video clips are used', safe(lambda: publish_prep.clips_shown(v, flagged, [{'file': 'a.jpg'}])) is False)
    check('v5: a clip among the scene pictures is said', safe(lambda: publish_prep.clips_shown(v, {}, [{'file': 'a.mp4'}])) is True)
    check('v5: an older video keeps the flag', safe(lambda: publish_prep.clips_shown(v, flagged, None)) is True)
    check('v5: a scene film ends with its last word, with no 4 s tail', safe(lambda: publish_prep.film_length([(0, 936.4, '', 1)], [])) == 936.52 and safe(lambda: publish_prep.film_length([(0, 936.4, '', 1)], None)) == 940.52)

    check('v6: no quiet ending in the scene file, none said', safe(lambda: publish_prep.ending(v)) == (0.0, ''), safe(lambda: publish_prep.ending(v)))
    q = video(tmp, '2026-12-30-quiet-end'); sf = q / 'visuals/SCENES.yaml'; sf.write_text('end:\n  tail_s: 8\n  line: Most pictures are made with AI.\n' + sf.read_text())
    check('v6: the quiet ending is read, counted in the length and given as room for the end screen', safe(lambda: publish_prep.ending(q)) == (8.0, 'Most pictures are made with AI.')
          and safe(lambda: publish_prep.film_length([(0, 936.4, '', 1)], [], 8.0)) == 944.52 and safe(lambda: publish_prep.end_card_seconds(q)) == 8.0, safe(lambda: publish_prep.ending(q)))
    g = q / 'visuals/v5/graphics.yaml'; g.write_text(g.read_text() + 'payer_pictures:\n  A: [visuals/backgrounds/face.jpg, "PAINTED PORTRAIT"]\n  B: [visuals/backgrounds/one.jpg, ""]\n  C: [visuals/backgrounds/new.jpg, ""]\n')
    extra = safe(lambda: publish_prep.small_pictures(q, publish_prep.scene_pictures(q)))
    check('v6: a small picture inside a chart is counted once, and only when the scene file does not list it', [x['credit'] for x in extra] == ['PAINTED PORTRAIT', 'ILLUSTRATION'], extra)
    lined = safe(lambda: publish_prep.ai_facts(publish_prep.scene_pictures(q), False, 'Most pictures are made with AI.'))
    check('v6: a film with one line at the end is not said to label its pictures', 'credited ILLUSTRATION' not in lined and 'one line at the end' in lined and '**Yes**' in lined, lined)

    out = []; add = lambda l, m: out.append((l, m))
    cc.check_pictures(v, [('', '', 'Alpha rockets fly high today.'), ('', '', 'Beta dishes sell very well indeed.')], '$9bn 10-Q Q3 2026 12', add)
    check('v5: the numbers on screen are read from the scene file (spec.py\'s 77 is another film\'s; &#215; is not 215)', ('PASS' in [l for l, m in out if m.startswith('NUMBERS')]) and not any('77' in m or '215' in m for l, m in out), out)
    out.clear(); v2 = video(tmp, '2026-12-30-wrong-number', figure='$41bn')
    cc.check_pictures(v2, [('', '', 'Alpha rockets fly high today.'), ('', '', 'Beta dishes sell very well indeed.')], '$9bn 10-Q Q3 2026', add)
    check('v5: a number on screen that nothing holds fails', any(l == 'FAIL' and m.startswith('NUMBERS: 41') for l, m in out), out)

    f, lines = safe(lambda: card_sources.run(v)) or ([], [])
    check('v5: a scene figure with its row and source line passes', not f and any('1 figure(s)' in x for x in lines), (f, lines))
    f, lines = card_sources.run(video(tmp, '2026-12-30-wrong-source', source='FAA launch report.'))
    check('v5: a source line that names another document fails', any('names none of them' in x for x in f), (f, lines))
    f, lines = card_sources.run(video(tmp, '2026-12-30-no-row', figure='$41bn'))
    check('v5: a figure with no claims row fails', any('no claims.yaml row' in x for x in f), (f, lines))

    f, lines = variety_check.run(v)
    check('v5: the layout run is measured on the scene pictures', any(x.startswith('RUN: full-bleed photo runs 3') for x in f), f)
    check('v5: the camera share has no equal in the scene file and stays failing', any(x.startswith('MOTION') and 'NOT measured' in x for x in f), f)

    ev = safe(lambda: plan_holds.from_folder(v))
    check('v5: holds are measured on the scene pictures', ev[1] is None, ev)

    out.clear(); safe(lambda: cc.check_frame_variety(v, add))
    check('v5: checks that only read spec.py say they measured nothing, and fail', any(l == 'FAIL' and m.startswith('SCENE-UNMEASURED') for l, m in out), out)
    check('v5: none of them passes on the old film', not any(l == 'PASS' and m.startswith(('CHART-COMPLETE', 'CARD-OVERLAP', 'SCENE-EVENTS')) for l, m in out), out)

    (v / 'visuals/imagery_plan.json').unlink(); (v / 'visuals/spec.py').unlink()
    out.clear(); cc.check_r18(v, add); cc.check_r19(v, add)
    check('v5: the imagery checks run for a video whose only plan is the scene file', any(m.startswith('UNIQUE') or m.startswith('COUNT') for l, m in out) and any(m.startswith('SHOTS') for l, m in out), out)
    (v / 'visuals/SCENES.yaml').write_text('scenes: [\n')
    out.clear(); cc.check_r18(v, add)
    check('v5: an unreadable scene file fails, never a warning', any(l == 'FAIL' and 'could not run' in m for l, m in out), out)

    old = video(tmp, '2026-12-30-old-format', scenes=False)
    check('a video without the file reads its own plan as before', ip.plan(old)['source'] == 'visuals/imagery_plan.json', ip.plan(old)['source'])
    (old / 'UPLOAD.md').write_text('altered or synthetic content: No\n')
    f, w, i = ai_disclosure.run(old)
    check('a video without the file is judged for disclosure as before', not f and i == 'DISCLOSURE: not needed', (f, i))

    sys.path.insert(0, str(ROOT / 'scripts')); import precheck
    v3 = video(tmp, '2026-12-30-precheck')
    rows = {n: (ok, why) for n, _, ok, why in precheck.checks(v3, 'render')}
    check('v5: precheck runs the moved checks and skips, with the reason, those that only read spec.py',
          all(rows[n][0] for n in ('unique_images', 'card_sources', 'variety_check', 'plan_holds', 'media_listed', 'contract render'))
          and not any(rows[n][0] for n in ('scene_events', 'overlay_overlap', 'info_check')) and 'SCENES.yaml' in rows['scene_events'][1], rows)
    check('v5: the end card of the old spec.py is not reported for this film', publish_prep.end_card_seconds(v3) is None)

    import versions, voice_check, fact_diff, quote_ground
    r = video(tmp, '2026-12-30-review'); (r / 'script.md').write_text('## Hook\n[x] Alpha rockets fly high today.\n'); (r / 'audits').mkdir()
    (r / 'visuals/v5/page2.html').write_text('<html>')
    (r / 'audits/2026-12-30_fact_review_draft1.md').write_text(f'Script sha: {versions.sha(r / "script.md")}\nClaims sha: {versions.sha(r / "claims.yaml")}\nScreen sha: {versions.screen_sha(r)}\nFact integrity: PASS\n')
    check('v5: a review of the screens as they are is current', versions.review_status(r)['state'] == 'current', versions.review_status(r))
    for rel in ('visuals/SCENES.yaml', 'visuals/v5/graphics.yaml', 'visuals/v5/page2.html'):
        was = (r / rel).read_text(); (r / rel).write_text(was + '# 41\n')
        check(f'v5: words changed in {rel} make the passed review stale', versions.review_status(r)['state'] == 'stalescreen', versions.review_status(r)['state'])
        (r / rel).write_text(was)
    rec = voice_check.input_record(r, 'render')
    check('v5: the film\'s input record holds the scene file and the graphics file', {'visuals/SCENES.yaml', 'visuals/v5/graphics.yaml'} <= set(rec), sorted(rec))
    left = safe(lambda: fact_diff.screen_leftovers('## A\n[x] Sales were 417 billion on the green atoll.\n', '## A\n[x] Sales were high.\n', video(tmp, '2026-12-30-left', figure='417 billion sold')))
    check('v5: a figure the script dropped and the scene file still shows is listed', '417' in str(left), left)
    q = video(tmp, '2026-12-30-quote', figure='\u201cwe never said this at all\u201d')
    got = safe(lambda: quote_ground.screen_quotes(q))
    check('v5: a quotation on screen in the scene file is read for grounding', 'we never said this at all' in str(got), got)

    # ---- review 1: real people, the built page, a broken file, and a planted fault for each check that reads the scene plan
    import contextlib, io, scene_plan, archive_sources, unique_images, layout_variety, shot_kind, near_copy, text_fit, motion_check
    items = [{'id': 'x', 'chapter': 'Hook'}]
    q = video(tmp, '2026-12-30-people')
    f = archive_sources.analyse(items, [], ip.plan(q)['steps'], None)[0]
    check('v5: a chapter showing a painted portrait needs an archive picture', any('Chapter 1: Dishes' in x and 'real subjects' in x for x in f), f)
    (q / 'visuals/SCENES.yaml').write_text((q / 'visuals/SCENES.yaml').read_text().replace('PAINTED PORTRAIT', 'ILLUSTRATION').replace('words: "$9bn"', 'words: "Musk, founder"'))
    check('v5: a named real person counts too', ip.plan(q)['steps'][2]['real_subjects'] == ['Musk'], ip.plan(q)['steps'][2])

    scene_plan.WORK = pathlib.Path(tmp) / 'WORK'
    def build(v, edit=lambda beats: None, t0=3.0):
        """a pictures pack of v with the page its builder would make: one beat a picture, page clock 0 = video t0"""
        pack = scene_plan.WORK / f'pictures_{v.name}'; work = pack.parent / (pack.name + '_work'); pack.mkdir(parents=True, exist_ok=True); work.mkdir(exist_ok=True)
        (pack / 'frame_fill.txt').write_text(f'video: {v.name}\n'); beats = []
        for n, (sc, i, p, extra) in enumerate(scene_plan.pictures(v)):
            add = [{'k': 'bgm', 'img': pathlib.Path(p['file']).stem}, {'k': 'head', 't': sc['headline']}, {'k': 'src', 't': sc['source_line']}, {'k': 'src', 'cr': 1, 't': p['credit']}]
            add += [{'k': 'tag', 't': w, 't0': n * 3.0 + 1} for w in scene_plan.shown_text(p, extra)]
            beats.append({'id': f'{sc["scene"]}.{i}', 't0': n * 3.0, 'dur': 3.0, 'add': add})
        edit(beats)
        (work / 'page.html').write_text('<script>const BEATS=' + json.dumps(beats) + ', PARAS=[];</script>'); (work / 'meta.json').write_text(json.dumps({'T0': t0}))
    b = video(tmp, '2026-12-30-built'); (b / 'visuals/spec.py').write_text("BUILDER = 'visuals/v5/build_scenes.py'\n")
    def film(v):
        out = []; cc.check_scene_film(v, lambda l, m: out.append((l, m))); return out
    check('v5: no built page fails', any(l == 'FAIL' and 'no built page' in m for l, m in film(b)), film(b))
    build(b); got = film(b)
    check('v5: a page that shows the plan passes', any(l == 'PASS' and m.startswith('SCENE-PAGE') for l, m in got), got)
    pl = ip.plan(b)
    check('v5: the times are the built page\'s', [x['t0'] for x in pl['steps']] == [3.0, 6.0, 9.0] and pl['page_t0'] == 3.0, pl)
    for what, edit in (('another picture', lambda B: B[2]['add'][0].update(img='other')), ('other words', lambda B: B[2]['add'].pop()),
                       ('a picture missing', lambda B: B.pop()), ('a picture too many', lambda B: B.append(dict(B[0], id='p09.9.0'))), ('no credit', lambda B: B[0]['add'].pop(3))):
        build(b, edit); got = film(b)
        check(f'v5: a built page with {what} fails', any(l == 'FAIL' and m.startswith('SCENE-PAGE') for l, m in got), got)
    plain = (b / 'visuals/SCENES.yaml').read_text()      # P32 (Albert, 28 Dec 2026): no ILLUSTRATION label on each picture, one line on the last one
    def unlabel(B):
        for x in B: x['add'] = [o for o in x['add'] if o.get('t') != 'ILLUSTRATION']
    def with_line(B): unlabel(B); B[-1]['add'].append({'k': 'src', 't': 'Most pictures are illustrations made with AI.'})
    build(b, unlabel); got = film(b)
    check('v6: no label on the pictures and no line at the end fails', any(l == 'FAIL' and 'no line that says so' in m for l, m in got), got)
    (b / 'visuals/SCENES.yaml').write_text('end: {tail_s: 8, line: "Most pictures are illustrations made with AI."}\n' + plain)
    build(b, unlabel); got = film(b)
    check('v6: a line in the plan that the last picture does not draw fails', any(l == 'FAIL' and 'no line that says so' in m for l, m in got), got)
    build(b, with_line); got = film(b)
    check('v6: no label on the pictures and the line drawn at the end passes', not any(l == 'FAIL' and m.startswith('SCENE-PAGE') for l, m in got), got)
    (b / 'visuals/SCENES.yaml').write_text(plain)
    def facts(want):      # "Facts: " before the source line is the builder's own word, on a made picture only
        def edit(B):
            for x in B:
                if (x['id'], True) in want:
                    for o in x['add']:
                        if o.get('k') == 'src' and not o.get('cr') and o.get('t') == '10-Q, Q3 2026.': o['t'] = 'Facts: ' + o['t']
        return edit
    import yaml
    ids = [f'{s["scene"]}.{i}' for s in yaml.safe_load(plain)['scenes'] for i in range(len(s['pictures']))]
    made = {f'{sc["scene"]}.{i}' for sc, i, p, _ in scene_plan.pictures(b) if p['credit'].startswith(('ILLUSTRATION', 'PAINTED PORTRAIT'))}
    build(b, facts({(i, True) for i in made})); got = film(b)
    check('v7: "Facts: " before the source line of a made picture passes', not any(l == 'FAIL' and m.startswith('SCENE-PAGE') for l, m in got), got)
    (b / 'visuals/SCENES.yaml').write_text(plain.replace('ILLUSTRATION', 'Photo: NASA, 2019').replace('PAINTED PORTRAIT', 'Photo: NASA, 2019'))
    build(b, facts({(i, True) for i in ids})); got = film(b)
    check('v7: "Facts: " before the source line of a photograph fails', any(l == 'FAIL' and 'facts' in m for l, m in got), got)
    (b / 'visuals/SCENES.yaml').write_text(plain)
    build(b); (b / 'visuals/spec.py').write_text('SPEC = []\n'); got = film(b)
    check('v5: a stub scene file beside a film built from spec.py fails', any(l == 'FAIL' and 'names no BUILDER' in m for l, m in got), got)
    (b / 'visuals/SCENES.yaml').write_text((b / 'visuals/SCENES.yaml').read_text().replace('words: "Today"', 'words: "TBD"'))
    check('v5: the render gate runs the scene check', any(l == 'FAIL' and m.startswith('SCENES:') for l, m in film(b)), film(b))

    # v5: what the builder leaves out on purpose, and what the page draws that the plan's text lists do not name
    g = video(tmp, '2026-12-30-full'); (g / 'visuals/spec.py').write_text("BUILDER = 'visuals/v5/build_scenes.py'\n"); sf = g / 'visuals/SCENES.yaml'
    sf.write_text(sf.read_text().replace('  - file: visuals/backgrounds/two.jpg', '  - file: visuals/backgrounds/two.jpg\n    layout: sum\n    graphic: {title: "MONEY", terms: [{big: "Alpha", small: "from trade"}]}').replace('words: "Today"', 'words: "Say again"'))
    stops, srcs = g / 'visuals/v5/stops.py', g / 'visuals/sources.yaml'
    stops.write_text("def takeaway(headline, pic):\n    return pic['text']['words'] != 'Say again'\n")
    srcs.write_text('items:\n- {id: two, credit_line: "Image: NASA / JSC", date_created: "1987-05-01"}\n')
    def page(*edits):
        def all_(B):
            for e in edits: e(B[1]['add'])
        build(g, all_); return film(g)
    def drop(words): return lambda add: add.__delitem__(next(n for n, o in enumerate(add) if o.get('t') == words))
    def scene_page(got): return [m for l, m in got if l == 'FAIL' and m.startswith('SCENE-PAGE')]
    no_take, no_credit = drop('Say again'), drop('Photo: NASA, May 2020')
    got = page(no_take)
    check('v5: a takeaway line the builder\'s takeaway() leaves out passes', not scene_page(got) and any('takeaway lines left out' in m for l, m in got), got)
    check('v5: the graphic\'s own words may not be lost with it', scene_page(page(no_take, drop('from trade'))), page(no_take, drop('from trade')))
    got = page(no_credit)
    check('v5: a NASA credit off a full-frame graphic passes when sources.yaml holds its line', not scene_page(got) and any('package description' in m for l, m in got), got)
    srcs.write_text('items:\n- {id: two, date_created: "1987-05-01"}\n'); got = page(no_credit)
    check('v5: and fails when it does not', any('credit_line' in m for m in scene_page(got)), got)
    srcs.write_text('items:\n- {id: two, credit_line: "Image: NASA / JSC", date_created: "1987-05-01"}\n')
    stops.write_text("def takeaway(headline, pic):\n    return True\n"); got = page(no_take)
    check('v5: a takeaway line the builder\'s rule keeps may not be missing', scene_page(got), got)
    stops.unlink(); got = page(no_take)
    check('v5: with no builder rule nothing may be left out', scene_page(got), got)
    bar = lambda add: (drop('Alpha')(add), add.append({'k': 'gsplit', 'total': '$9bn', 'total_label': 'trade', 'parts': [[0.5, 'from trade', 'cyan', 0.2]]}))
    split = 'p01.1.0: {mode: sum, title: "DISHES", items: [["&#215; 12", "", cyan]]}\nsplit: {Alpha: {total: "$9bn", total_label: "trade", parts: [from], suffix: [""], colours: [cyan]}}\n'
    (g / 'visuals/v5/graphics.yaml').write_text(split)
    check('v5: a term the split bar replaces is not a lost word', not scene_page(page(bar)), page(bar))
    check('v5: without the bar on the page it is', scene_page(page(drop('Alpha'))), page(drop('Alpha')))
    held = lambda o: lambda add: add.append(o)
    got = page(held({'k': 'tag', 't': 'Bankrupt'}))
    check('v5: a page word that no plan file holds fails', any('no plan file holds: bankrupt' in m for m in scene_page(got)), got)
    def numbers(*edits):
        page(*edits); out = []
        cc.check_scene_pictures(g, [('', '', 'a'), ('', '', 'b')], '$9bn 10-Q Q3 2026 12', lambda l, m: out.append((l, m)))
        return [m for l, m in out if m.startswith('NUMBERS')]
    got = numbers()
    check('v5: a credit year that is not its picture\'s own record fails', any(m.startswith('NUMBERS: 2020') for m in got), got)
    srcs.write_text(srcs.read_text().replace('1987', '2020')); got = numbers()
    check('v5: the credit\'s year is its picture\'s own record, not a claim of the script', got and all('every number' in m for m in got), got)
    for what, el in (('a split total', {'k': 'gsplit', 'total': '$777bn', 'total_label': '', 'parts': []}), ('a payer caption', {'k': 'gwho', 'items': [['a', 'b', 'cyan', 'new', 0.1, '', 'held 777']]}),
                     ('a new key', {'k': 'gsum', 'banner': 777}), ('a new kind of drawing', {'k': 'ticker', 'rows': [], 'lines': ['$777bn']})):
        got = numbers(held(el))
        check(f'v5: a number in {what} on the page is read', any(m.startswith('NUMBERS: 777') for m in got), got)
    got = numbers(held({'k': 'gchart', 'box': [777, 1, 2, 3], 'items': [['a', 777, '$9bn', 'cyan', 777]]}))
    check('v5: sizes, bar heights and delays are not numbers on screen', got and all('every number' in m for m in got), got)
    (g / 'visuals/v5/graphics.yaml').write_text(split.replace('total: "$9bn"', 'total: "$91.6bn"')); got = numbers()
    check('v5: an edited split total is read before the page is rebuilt', any(m.startswith('NUMBERS: 91.6') for m in got), got)
    (g / 'visuals/v5/graphics.yaml').write_text(split)
    hidden = held({'k': 'gwho', 'items': [['', '', 'cyan', 'new', 0.1, 'data:image/jpeg;base64,+fly+', '']]})
    build(g, lambda B: (B[0]['add'].__delitem__(next(n for n, o in enumerate(B[0]['add']) if o.get('t') == 'Rockets fly')), B[0]['add'].__delitem__(1), hidden(B[0]['add'])))
    got = scene_page(film(g))
    check('v5: letters inside an embedded picture are not words on screen', any('fly' in m for m in got), got)

    for n, broken in enumerate(('scenes: [\n', '')):
        k = video(tmp, f'2026-12-30-broken{n}'); (k / 'visuals/SCENES.yaml').write_text(broken); (k / 'script.md').write_text('## Hook\n[x] Alpha rockets fly high today.\n')
        buf = io.StringIO()
        def run_all():
            with contextlib.redirect_stdout(buf): return cc.main(str(k), 'render')
        got = safe(run_all)
        check(f'v5: a broken scene file gives FAIL lines, not a traceback ({n})', isinstance(got, int) and got and 'FAIL  SCENES:' in buf.getvalue(), str(got) + buf.getvalue()[-300:])

    d = video(tmp, '2026-12-30-planted')
    def plant(old, new): (d / 'visuals/SCENES.yaml').write_text((d / 'visuals/SCENES.yaml').read_text().replace(old, new))
    plant('backgrounds/three.jpg', 'backgrounds/one.jpg')
    check('v5: planted, a picture used in two paragraphs is caught', any('image one is used' in x for x in unique_images.run(d)[0]), unique_images.run(d)[0])
    check('v5: planted, too few pictures a paragraph is caught', any(x.startswith('COUNT') for x in unique_images.run(d)[0]))
    check('v5: planted, one layout all through is caught', layout_variety.run(d)[0])
    check('v5: planted, pictures with no shot labels are caught', any('no valid shot labels' in x for x in shot_kind.run(d)[0]))
    plant('words: "Today"', 'words: ""')
    out = []; cc.check_info(d, lambda l, m: out.append((l, m)))
    check('v5: planted, a screen with nothing to read is caught', out and out[0][0] == 'FAIL', out)
    plant('  - file: visuals/backgrounds/two.jpg', '  - file: visuals/backgrounds/two.jpg\n    layout: document\n    graphic: {title: "Filing", lines: [{text: "we will sell the moon for 77"}]}')
    (d / 'research/sources').mkdir(parents=True); (d / 'research/sources/a.txt').write_text('sales of 9bn')
    out = []; cc.check_scene_pictures(d, [('', '', 'Alpha rockets fly high today.'), ('', '', 'Beta dishes sell very well indeed.')], '$9bn 10-Q Q3 2026 12', lambda l, m: out.append((l, m)))
    check('v5: planted, a number inside a full-frame graphic is caught', any(m.startswith('NUMBERS: 77') for l, m in out), out)
    check('v5: planted, a document line that is in no source is caught', any(l == 'FAIL' and m.startswith('DOCPAGE') for l, m in out), out)
    check('v5: a document page is its own layout', 'document-zoom' in [x['type'] for x in ip.plan(d)['layouts']], ip.plan(d)['layouts'])
    plant('words: "Rockets fly"', 'words: \'"We never said it"\'')
    out = []; cc.check_scene_pictures(d, [('', '', 'Alpha rockets fly high today.'), ('', '', 'Beta dishes sell very well indeed.')], '', lambda l, m: out.append((l, m)))
    check('v5: planted, an invented quotation is caught', any(m.startswith('QUOTES') for l, m in out), out)
    check('v5: planted, a paragraph with no picture is caught', any(l == 'FAIL' and m.startswith('PICTURES') for l, m in (lambda o: (cc.check_scene_pictures(d, [('', '', 'a')] * 3, '', lambda l, m: o.append((l, m))), o)[1])([])))
    long = video(tmp, '2026-12-30-long'); w = json.loads((long / 'voice/narration_words.json').read_text())
    for row in w['words'][3:]: row[1] += 30; row[2] += 30
    w['words'].append(['end', 100.0, 101.0, 1])      # the hold check skips the last 30 s
    (long / 'voice/narration_words.json').write_text(json.dumps(w))
    check('v5: planted, a picture held 30 s is caught', any(x.startswith('UNIQUE: no new background') for x in unique_images.run(long)[0]) and any(h['span'] > 8 for h in plan_holds.from_folder(long)[0]), plan_holds.from_folder(long))
    from PIL import Image
    n2 = video(tmp, '2026-12-30-twins')
    for name in ('one', 'two', 'three'): Image.linear_gradient('L').save(n2 / f'visuals/backgrounds/{name}.jpg')
    check('v5: planted, three copies of one picture are caught', any('near-copies' in x for x in near_copy.run(n2)[0]), near_copy.run(n2)[0])
    check('v5: a film whose text was never measured fails', text_fit.run(n2, work_dir=pathlib.Path(tmp) / 'none')[0])
    seen = []
    real_still, real_read = motion_check.still_regions, motion_check.read_probe
    motion_check.still_regions = lambda frames, fps, exempt=(), parallax=(), masks=(): (seen.append(parallax or exempt), (0.0, []))[1]; motion_check.read_probe = lambda *a, **k: []
    build(n2); motion_check.run(n2, probe='x.mp4')
    motion_check.still_regions, motion_check.read_probe = real_still, real_read
    check('v5: the pixel pass reads the probe film on the body page\'s clock', seen == [[(9.0, 1e9)]], seen)

sys.exit(f'{len(bad)} BAD' if bad else print('all good'))
