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

sys.exit(f'{len(bad)} BAD' if bad else print('all good'))
