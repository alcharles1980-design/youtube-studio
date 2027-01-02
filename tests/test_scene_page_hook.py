#!/usr/bin/env python3
"""Two checkers that blocked finished films (2 Jan 2027). SCENE-PAGE looked for a scene's source line on its last picture only, while the opening builder
draws it on the first picture and leaves it up to the scene's end. ARCHIVE counted a person who is only named in on-screen words as a real thing shown.
No media, no network, nothing heavy."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import archive_sources, contract_check as cc, imagery_plan as ip, scene_plan

bad = []
def check(name, ok, got=''):
    print(('ok   ' if ok else 'BAD  ') + name + ('' if ok else f'   -> {str(got)[:400]}'))
    if not ok: bad.append(name)


def video(tmp, name, scenes, end=None):
    """scenes: [(headline, source_line, [(picture name, words, credit)])]"""
    import yaml
    v = pathlib.Path(tmp) / name
    (v / 'visuals/v5').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'visuals/spec.py').write_text("BUILDER = 'visuals/v5/build_scenes.py'\n")
    doc = dict(scenes=[dict(paragraph=p, scene=f'p{p:02d}.1', headline=h, source_line=s,
                            pictures=[dict(file=f'visuals/backgrounds/{n}.jpg', from_words=w, credit=c, text=dict(type='label', words=w, arrives_on=w, place='bottom left'))
                                      for n, w, c in pics]) for p, (h, s, pics) in enumerate(scenes)])
    if end: doc['end'] = end
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(doc, sort_keys=False))
    (v / 'voice/lines.json').write_text(json.dumps([{'p': p, 's': 0, 'sec': 'Hook' if p == 0 else 'Chapter 1: Dishes', 'text': ' '.join(w for _, w, _ in pics)} for p, (_, _, pics) in enumerate(scenes)]))
    return v


def build(v, source, pics_end=3.0):
    """the builder's page, one 3 s beat a picture; source(scene, i, n pictures, scene start, scene end) -> [(text, until)] drawn on that picture"""
    scene_plan.WORK = v.parent / 'WORK'
    pack = scene_plan.WORK / f'pictures_{v.name}'; work = pack.parent / (pack.name + '_work'); pack.mkdir(parents=True, exist_ok=True); work.mkdir(exist_ok=True)
    (pack / 'frame_fill.txt').write_text(f'video: {v.name}\n'); beats = []; n = 0
    count = {}
    for sc, i, p, _ in scene_plan.pictures(v): count[sc['scene']] = count.get(sc['scene'], 0) + 1
    start = 0.0
    for sc, i, p, extra in scene_plan.pictures(v):
        if i == 0: start = n * pics_end
        stop = start + count[sc['scene']] * pics_end
        add = [{'k': 'bgm', 'img': pathlib.Path(p['file']).stem}, {'k': 'head', 't': sc['headline']}, {'k': 'src', 'cr': 1, 't': p['credit']}]
        add += [{'k': 'tag', 't': w} for w in scene_plan.shown_text(p, extra)]
        add += [{'k': 'src', 't': t, 't0': n * pics_end, 't1': until} for t, until in source(sc, i, count[sc['scene']], start, stop)]
        beats.append({'id': f'{sc["scene"]}.{i}', 't0': n * pics_end, 'dur': pics_end, 'add': add}); n += 1
    (work / 'page.html').write_text('<script>const BEATS=' + json.dumps(beats) + ', PARAS=[];</script>'); (work / 'meta.json').write_text(json.dumps({'T0': 0.0}))


def faults(v): return scene_plan.page_faults(v)[0]


PH = 'Photo: Ann Lee'
TWO = [('Rockets', 'Form 10-Q, Mar 2026.', [('one', 'Alpha rockets', PH), ('two', 'high today', PH), ('three', 'over town', PH)]),
       ('Dishes', 'Keynote video, Jun 2026.', [('four', 'Beta dishes', PH), ('five', 'sell well', PH)])]

with tempfile.TemporaryDirectory() as tmp:
    m = video(tmp, '2026-12-30-facts', [('Rockets', 'Facts: Form 10-Q.', [('one', 'Alpha rockets', PH), ('two', 'high today', PH)])])
    build(m, lambda sc, i, n, a, b: [(sc['source_line'], b - 0.02)] if i == 0 else [])
    check('a "Facts: " line on the first picture passes', not faults(m), faults(m))
    v = video(tmp, '2026-12-30-src', TWO)
    def run(source): build(v, source); return faults(v)
    got = run(lambda sc, i, n, a, b: [(sc['source_line'], b - 0.02)] if i == 0 else [])
    check('a source line drawn on the first picture and left up to the scene end passes (the opening builder)', not got, got)
    got = run(lambda sc, i, n, a, b: [(sc['source_line'], b - 0.02)] if i == n - 1 else [])
    check('a source line on the last picture still passes (the shared builder)', not got, got)
    got = run(lambda sc, i, n, a, b: [])
    check('a source line drawn nowhere fails, for each scene, on its last picture', len(got) == 2 and got[0].startswith('p00.1.2:') and 'form' in got[0] and got[1].startswith('p01.1.1:'), got)
    got = run(lambda sc, i, n, a, b: [(sc['source_line'], a + 2.98)] if i == 0 else [])
    check('a source line that leaves with the first picture fails', len(got) == 2, got)
    got = run(lambda sc, i, n, a, b: [(sc['source_line'], b - 3.02)] if i == 0 else [])
    check('a source line that leaves as the last picture comes fails', len(got) == 2, got)
    got = run(lambda sc, i, n, a, b: [(sc['source_line'].replace('2026', ''), b - 0.02)] if i == 0 else [])
    check('a word missing from the line on the first picture fails', len(got) == 2 and all('2026' in x for x in got), got)
    got = run(lambda sc, i, n, a, b: [('Form 10-Q, Mar 2026. Keynote video, Jun 2026.', 999.0)] if sc['scene'] == 'p00.1' and i == 0 else [])
    check('another scene\'s source element does not count for this one', len(got) == 1 and got[0].startswith('p01.1.1:'), got)

    # a long end: every overlay leaves 1.5 s after the last word while the last picture stands on
    e = video(tmp, '2026-12-30-end', TWO, end={'tail_s': 8})
    build(e, lambda sc, i, n, a, b: [(sc['source_line'], b - 0.02 if sc['scene'] == 'p00.1' else b - 6.5)] if i == 0 else [])
    check('in the film\'s tail the line may leave with the other words', not faults(e), faults(e))
    build(e, lambda sc, i, n, a, b: [(sc['source_line'], b - 6.5)] if i == 0 else [])
    check('that allowance is for the last scene only', any(x.startswith('p00.1.2:') for x in faults(e)), faults(e))


# one quotation card held over two pictures (the builders' same_quote): drawn once, on the first
SAID = 'We are the Switzerland of chips'
def quoted(tmp, name, second=SAID, who=('Ann Lee', 'Ann Lee')):
    import yaml
    v = video(tmp, name, [('Chips', '', [('one', SAID, PH), ('two', second, PH)])])
    doc = yaml.safe_load((v / 'visuals/SCENES.yaml').read_text())
    for pic, w in zip(doc['scenes'][0]['pictures'], who): pic['text'].update(type='quote', **({'who': w} if w else {}))
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(doc, sort_keys=False))
    return v


def held(v, until, on=0, words=SAID):
    build(v, lambda *a: [])
    page = scene_plan.WORK.joinpath(f'pictures_{v.name}_work', 'page.html'); beats = json.loads(page.read_text().split('const BEATS=')[1].split(', PARAS=')[0])
    for b in beats: b['add'] = [o for o in b['add'] if o['k'] != 'tag']
    if until is not None: beats[on]['add'].append({'k': 'say', 'who': 'Ann Lee', 'words': [[w, 0.1] for w in words.split()], 't0': 0.2, 't1': until})
    page.write_text('<script>const BEATS=' + json.dumps(beats) + ', PARAS=[];</script>')
    return faults(v)


with tempfile.TemporaryDirectory() as tmp:
    v = quoted(tmp, '2026-12-30-q')
    check('a quotation card drawn once and held over the next picture passes', not held(v, 5.98), held(v, 5.98))
    check('a card that leaves before the second picture ends fails', [x[:8] for x in held(v, 3.0)] == ['p00.1.1:'], held(v, 3.0))
    check('no card at all fails on both pictures', len(held(v, None)) == 2, held(v, None))
    check('a word missing from the held card fails', len(held(v, 5.98, words=SAID.replace('Switzerland', ''))) == 2, held(v, 5.98, words=SAID.replace('Switzerland', '')))
    for what, kw in (('other words', dict(second='We are the Switzerland of chips today')), ('another speaker', dict(who=('Ann Lee', 'Bo Ray'))), ('no speaker', dict(who=(None, None)))):
        v = quoted(tmp, f'2026-12-30-q-{what[:3].strip()}{len(what)}', **kw)
        got = held(v, 5.98)
        check(f'a second picture with {what} is not covered by the first card', any(x.startswith('p00.1.1:') for x in got), got)


# ARCHIVE (R18b): a name alone is a note; anything shown or tagged still fails
NAMED = [('Rockets', 'A.', [('one', 'Alpha rockets', PH)]), ('Dishes', 'B.', [('dish', 'Musk, founder', 'ILLUSTRATION'), ('pan', 'sell well', 'ILLUSTRATION')])]
ITEM = {'id': 'x', 'chapter': 'Hook', 'url': 'u', 'title': 't', 'author': 'a', 'licence': 'CC0', 'credit_line': 'c', 'date_fetched': 'd'}


def archive(v):
    plan = ip.plan(v)
    return archive_sources.analyse([ITEM], [], plan['steps'], None, allowed={'cc0': 'cc0'})


def gate(fails, warns): return [x for x in fails if 'real subjects' in x], [x for x in warns if x.startswith('NOTE ARCHIVE') and 'Musk' in x]


with tempfile.TemporaryDirectory() as tmp:
    n = [0]
    def case(edit=lambda v: None, scenes=NAMED):
        n[0] += 1; v = video(tmp, f'2026-12-30-arch{n[0]}', scenes); edit(v); f, w, i = archive(v); return v, gate(f, w)
    def change(old, new): return lambda v: (v / 'visuals/SCENES.yaml').write_text((v / 'visuals/SCENES.yaml').read_text().replace(old, new))
    def write(path, text):
        def f(v):
            (v / path).parent.mkdir(parents=True, exist_ok=True); (v / path).write_text(text)
        return f

    v, (f, notes) = case()
    check('a person only named in the words is a NOTE, not a FAIL', not f and len(notes) == 1 and 'Chapter 1: Dishes' in notes[0], (f, notes))
    check('no sources.yaml is not asked for because of a name', not any('no visuals/sources.yaml' in x for x in archive_sources.run(v)[0]), archive_sources.run(v)[0])
    got = []; cc.check_r18(v, lambda l, m: got.append((l, m)))
    check('the gate prints the note on a strict film', any(l == 'WARN' and m.startswith('NOTE ARCHIVE') and 'Musk' in m for l, m in got) and not any(l == 'FAIL' and m.startswith('ARCHIVE') for l, m in got), [x for x in got if 'ARCHIVE' in x[1]])
    v, (f, notes) = case(change('words: Musk, founder', 'words: A founder'))
    check('no name, no note', not f and not notes, (f, notes))
    v, (f, notes) = case(change("headline: Dishes", "headline: What Musk did"), )
    check('a name in the headline alone is a note too', not f and notes, (f, notes))
    for what, edit in (('a painted portrait', change('credit: ILLUSTRATION', 'credit: PAINTED PORTRAIT')),
                       ('a real_subjects entry on the picture', change('from_words: sell well', 'real_subjects: [Musk]\n    from_words: sell well')),
                       ('the picture note names him', write('visuals/image_notes.yaml', 'images:\n  dish: {note: "Elon Musk at a desk, seen from behind."}\n')),
                       ('the picture note is a portrait', write('visuals/image_notes.yaml', 'images:\n  dish: {portrait: true, note: "a man at a desk."}\n')),
                       ('the note carries the words of his portrait sheet', lambda v: (write('visuals/refs/elon_musk.yaml', 'name: Elon Musk\ndescription: a tall man with short brown hair\n')(v),
                                                                               write('visuals/image_notes.yaml', 'images:\n  pan: {note: "A tall man with short brown hair, at a desk."}\n')(v))),
                       ('the file is named for him', lambda v: change('backgrounds/dish.jpg', 'backgrounds/cr_musk_desk.jpg')(v)),
                       ('its sources.yaml row shows him', write('visuals/sources.yaml', 'items:\n- {id: dish, title: "Elon Musk at a hearing"}\n')),
                       ('the picture notes cannot be read', write('visuals/image_notes.yaml', 'images: [\n'))):
        v, (f, notes) = case(edit)
        check(f'{what}: FAIL', len(f) == 1 and 'Chapter 1: Dishes' in f[0], (f, notes))
    v, (f, notes) = case(write('visuals/image_notes.yaml', 'images:\n  pan: {note: "Musk at a desk."}\n'))
    check('shown by another picture of the chapter, named by this one: FAIL', len(f) == 1, (f, notes))
    v, (f, notes) = case(write('visuals/image_notes.yaml', 'images:\n  one: {note: "Musk at a desk."}\n'))
    check('shown in another chapter only: this chapter keeps the note', not f and notes, (f, notes))
    v, (f, notes) = case(write('visuals/image_notes.yaml', 'images:\n  dish: {note: "a plate of food, no people."}\n'))
    check('a note about something else leaves the name a note', not f and notes, (f, notes))
    v, (f, notes) = case(write('visuals/image_notes.yaml', 'images:\n  dish: just words\n'))
    check('picture notes of another shape: FAIL, no crash', len(f) == 1, (f, notes))
    v, (f, notes) = case(write('visuals/image_notes.yaml', ''))
    check('an empty notes file says nothing', not f and notes, (f, notes))
    v, (f, notes) = case(lambda v: (write('visuals/v5/graphics.yaml', 'payer_pictures:\n  Founder: [visuals/backgrounds/musk_head.jpg, the founder]\n')(v),
                                    change('from_words: sell well', 'graphic: {payers: [{name: Founder, state: new}]}\n    from_words: sell well')(v)))
    check('a small payer picture of him on a graphic: FAIL', len(f) == 1, (f, notes))
    tagged = [{'p': 1, 'chapter': 'Chapter 1: Dishes', 'real_subjects': ['Musk', 'rocket'], 'named_only': ['Musk']}]
    f, w, _ = archive_sources.analyse([ITEM], [], tagged, None, allowed={'cc0': 'cc0'})
    check('a tagged rocket beside a name still fails, and the name is still listed', any('real subjects (rocket)' in x for x in f) and any('Musk' in x for x in w if x.startswith('NOTE')), (f, w))
    v = video(tmp, '2026-12-30-wide', NAMED)
    check('people() keeps the wide list', [s['real_subjects'] for s in ip.plan(v)['steps']][1] == ['Musk'], ip.plan(v)['steps'])

sys.exit(f'{len(bad)} BAD' if bad else print('all good'))
