"""screen_selfcheck.py: the faults the first pictures reviews found by hand, each in both directions (2 Jan 2027). Small fixtures; no browser."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import yaml
import screen_selfcheck as sc, near_copy as nc

ROWS = [
    {'id': 'c1', 'source': 'Broadcom Inc., Q1 fiscal 2026 earnings call, 4 Mar 2026, transcript as printed by a third party', 'kind': 'secondary', 'quote': 'we are fine with optical', 'as_of': '2026-03-04', 'speaker': 'Hock Tan', 'fact': 'Broadcom on light.'},
    {'id': 'c2', 'source': 'Barclays Global Technology Conference, 11 Dec 2024, Bill Brennan, transcript', 'kind': 'secondary', 'quote': "we weren't really talking about AI", 'speaker': 'Bill Brennan', 'fact': 'AI at listing.'},
    {'id': 'c3', 'source': 'Barclays Global Technology Conference, 10 Dec 2025, Bill Brennan, transcript', 'kind': 'secondary', 'quote': 'flaps', 'fact': 'Flaps.'},
    {'id': 'c4', 'source': 'Credo investor site, list of events and list of press releases, read 31 Dec 2026', 'kind': 'primary', 'quote': '12/09/2026 Barclays', 'fact': 'No day announced.'},
    {'id': 'c5', 'source': 'Credo, Form 10-Q for the quarter to 31 Oct 2026, filed 2 Dec 2026', 'kind': 'primary', 'quote': 'Customer A 51 %', 'fact': 'Customer A was 51% in the year to 3 May 2025.'},
]


def video(scenes, name='2026-12-31-fix', rows=ROWS, notes=None):
    v = pathlib.Path(tempfile.mkdtemp()) / name
    (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': scenes}))
    (v / 'claims.yaml').write_text(yaml.safe_dump({'claims': rows}))
    if notes: (v / 'visuals/image_notes.yaml').write_text(yaml.safe_dump({'images': notes}))
    return v


def pic(n=1, layout='photo', graphic=None, rows=(), words='', **more):
    p = {'file': f'visuals/backgrounds/p{n}.jpg', 'layout': layout, 'rows': list(rows), 'text': {'words': words}, 'credit': 'ILLUSTRATION', **more}
    if graphic: p['graphic'] = graphic
    return p


def scene(pictures, line='', sid='a1', spoken=''):
    return {'scene': sid, 'paragraph': 1, 'source_line': line, 'spoken': spoken, 'headline': '', 'pictures': pictures}


def fails(found, check=None): return [m for s, c, w, m in found if s == 'FAIL' and (check is None or c == check)]


def source(line, rows): return sc.source_lines(video([scene([pic(rows=rows)], line)]), ROWS)


def test_source_line_wrong_company_date_and_missing_document():
    assert fails(source('Facts: Credo call, 4 Mar 2026 (third-party transcript).', ['c1']))
    assert fails(source('Facts: Barclays conference transcript, 10 Dec 2025.', ['c2']))      # the screen's own row is a year earlier
    assert fails(source('Facts: Credo release, 31 Dec 2026.', ['c4']))                        # a list of releases is no release


def test_source_line_right_ones_pass():
    for line, rows in (('Facts: Broadcom call, 4 Mar 2026 (third-party transcript).', ['c1']), ('Facts: Barclays conference transcript, 11 Dec 2024; our sum.', ['c2']),
                       ('Facts: Credo investor site, read 31 Dec 2026; Credo Form 10-Q, 2 Dec 2026.', ['c4', 'c5'])):
        assert not source(line, rows), (line, source(line, rows))


def doc(text): return sc.own_words(video([scene([pic(layout='chart', graphic={'lines': [{'text': text, 'claim': 'c5'}]})])]), ROWS)


def test_own_words_highlight():
    assert fails(doc('Name: none'))
    assert not doc('Customer A: 51%')


def page(*els, dur=5.0): return [(pathlib.Path('page.html'), [{'id': 'a1.0', 't0': 0.0, 'dur': dur, 'add': list(els)}], {})]


def tag(t, t0=0.0, t1=4.0): return {'k': 'tag', 't': t, 'ns': 'L', 't0': t0, 't1': t1}


def test_short_label():
    assert fails(sc.short_labels(sc.elements(page(tag('Gone', 2.0, 2.43)))))
    assert not sc.short_labels(sc.elements(page(tag('Stays', 2.0, 3.2), tag('Again', 0, 0.5), tag('Again', 0.5, 1.4))))      # carried on: one showing


def nv(label, voice): return sc.number_voice(sc.elements(page(tag(label))), [(t, u, v, step) for t, (_, u, v, step) in ((1.0, f) for f in sc.figures(voice))])


def test_number_and_voice():
    assert fails(nv('$54.3M then $32.1M', 'ended at 184 million'))
    assert not nv('$184.2M', 'ended at 184 million')
    assert not nv('6.3%', 'about 6 percent')                       # rounded by the voice
    assert not nv('$664bn and $638bn', '26 billion dollars more')  # the gap between them
    assert not nv('$1.2bn', 'nothing here')


def test_spoken_split_numbers_are_joined():
    v = video([scene([pic()])]); (v / 'voice/narration_words.json').write_text(json.dumps([['$8', 1.0, 1.2], ['.19', 1.2, 1.4], ['billion', 1.4, 1.6]]))
    assert [round(x[2] / 1e9, 2) for x in sc.spoken(v)] == [8.19]


def box(y0, y1, text, x0=100): return [{'t': 1.0, 'boxes': [{'text': text, 'box': [x0, y0, x0 + 500, y1]}]}]


def test_edge():
    els = sc.elements(page(tag('the next speed'), {'k': 'src', 't': 'Facts: a release.', 't0': 0}))
    assert fails(sc.edge(els, box(1024, 1075, 'the next speed'))) and fails(sc.edge(els, box(900, 950, 'the next speed', x0=1700)))
    assert not fails(sc.edge(els, box(850, 900, 'the next speed'))) and not sc.edge(els, box(1030, 1070, 'Facts: a release.'))
    assert [s for s, *_ in sc.edge(els, box(959, 1010, 'the next speed'))] == ['WARN']


def word(n, text): return pic(n, 'chart', {'list': [{'n': '•', 'text': text}]})


def test_card_run():
    assert fails(sc.card_runs(video([scene([word(1, 'Two things'), word(2, 'No date yet')])]), set()))
    assert not sc.card_runs(video([scene([word(1, 'Two things'), pic(2), word(3, 'No date yet')])]), set())
    split = sc.card_runs(video([scene([pic(1, 'chart', {'list': [{'text': 'No date yet'}, {'text': 'As of 30 December'}]})])]), set())
    assert [s for s, *_ in split] == ['WARN']


def test_wording_and_person_warn_only():
    v = video([scene([pic(1, words='It began here', rows=['c5']), pic(2, 'chart', {'terms': [{'big': 'May 2025', 'small': 'came in'}]}, rows=['c5'])], spoken='Bill Brennan said so.')],
              notes={'p1': {'note': 'an engineer at a bench'}, 'p2': {'note': 'an empty lab, nobody in the room'}})
    found = sc.wording(v, ROWS) + sc.person_near_name(v, ROWS, set())
    assert {(s, c, w) for s, c, w, m in found} == {('WARN', 'vague-owner', 'a1.0'), ('WARN', 'bare-month', 'a1.1'), ('WARN', 'person-near-name', 'a1.0')}, found


def shapes(seed):
    import numpy as np, cv2
    r = np.random.RandomState(seed); a = np.full((360, 640), 40, np.uint8)
    for _ in range(40):
        p = (int(r.randint(0, 600)), int(r.randint(0, 320)))
        cv2.rectangle(a, p, (p[0] + int(r.randint(10, 90)), p[1] + int(r.randint(10, 60))), int(r.randint(60, 255)), -1)
    return a


def test_mirrored_copy():
    import cv2
    d = pathlib.Path(tempfile.mkdtemp()); a = shapes(1)
    for n, im in (('a', a), ('b', a[:, ::-1]), ('c', shapes(2))): cv2.imwrite(str(d / f'{n}.png'), im)
    got = nc.flipped_pairs({n: d / f'{n}.png' for n in 'abc'})
    assert [(x, y) for x, y, _ in got] == [('a', 'b')], got


def test_reviewed_exception_needs_a_reason():
    v = video([scene([pic()])]); f = [('FAIL', 'edge', 'a1.0', 'm')]
    (v / sc.OK_FILE).write_text(yaml.safe_dump([{'check': 'edge', 'where': 'a1.0', 'reason': 'short'}])); assert sc.excused(v, f) == f
    (v / sc.OK_FILE).write_text(yaml.safe_dump([{'check': 'edge', 'where': 'a1.0', 'reason': 'read on the still, it is clear'}])); assert sc.excused(v, f)[0][0] == 'WARN'


def test_whole_run_without_a_built_page_fails_as_not_measured():
    found = sc.run(video([scene([pic(rows=['c1'])], 'Facts: Broadcom call, 4 Mar 2026.')]))
    assert {c for s, c, w, m in found if s == 'FAIL' and 'not measured' in m} == {'short-label', 'number-voice', 'edge'}, found


def test_older_and_non_scene_videos_are_left_alone():
    assert not sc.judged(video([scene([pic()])], name='2026-12-29-old'))
    assert sc.judged(video([scene([pic()])]))


def test_precheck_runs_it_at_the_pictures_stage():
    import precheck
    old, new = video([scene([pic()])], name='2026-12-29-old'), video([scene([pic()])])
    row = lambda v, stage: {r[0]: r for r in precheck.checks(v, stage)}.get('screen_selfcheck')
    assert row(new, 'script') is None and row(new, 'pictures')[2] and not row(old, 'pictures')[2]
    warns = []
    status, detail = row(new, 'pictures')[1](new, {'warns': warns})
    assert status == 'FAIL' and 'not measured' in detail, (status, detail)


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q', '-p', 'no:cacheprovider']))
