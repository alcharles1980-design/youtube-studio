"""screen_selfcheck.py: the faults the first pictures reviews found by hand, each in both directions (2 Jan 2027). Small fixtures; no browser."""
import json, os, pathlib, subprocess, sys, tempfile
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


def lines(line, ledger, used):
    rows = [{'id': f'c{n}', 'source': src, 'kind': 'primary'} for n, src in enumerate(ledger)]
    return sc.source_lines(video([scene([pic(rows=[f'c{n}' for n in used])], line)]), rows)


# the true catches of the reviews, with the rows the real screen used: (the line, the ledger, the rows the screen uses)
CREDO10K = 'Credo, Form 10-K for the year to 2 May 2026, filed 15 Jun 2026'
BROADCOM = 'Broadcom Inc., Q1 fiscal 2026 earnings call, 4 Mar 2026, transcript as printed by The Motley Fool'
WRONG = [('Facts: Credo call, 4 Mar 2026 (third-party transcript); Credo Form 10-K, 15 Jun 2026.', [BROADCOM, CREDO10K], [0, 1]),
         ('Facts: Barclays conference transcript, 10 Dec 2025.', ['Barclays Global Technology Conference, 11 Dec 2024, Bill Brennan', 'Barclays Global Technology Conference, 10 Dec 2025'], [0]),
         ('Facts: Credo release, 31 Dec 2026; Credo results, 1 Dec 2026.', ['Credo, second-quarter fiscal 2027 results, 1 Dec 2026 (Form 8-K)', 'Credo investor site, list of events and list of press releases, read 30 and 31 Dec 2026',
                                                                            'Marvell Technology, Inc., press release, 8 Dec 2026'], [0, 1, 2]),
         ('Facts: Credo Form 8-K, 30 Nov 2022.', ['Credo, press release "Credo Reports Second Quarter Results", 30 Nov 2022'], [0])]


def test_source_line_contradictions_fail():
    for line, ledger, used in WRONG:
        assert fails(lines(line, ledger, used)), (line, lines(line, ledger, used))


# the nine lines of the Anthropic film that review 1 found wrongly failed, and the Nvidia call: (item, the screen's row)
SENATE = 'US Senate Judiciary subcommittee, "Oversight of A.I.", 25 Jul 2023, S. Hrg. 118-108, official transcript'
LETTER = 'Anthropic, PBC, response letter to SEC staff (DRSLTR), 10 Jul 2026'
RIGHT = [('letter to the SEC, 10 Jul 2026', [LETTER]), ('letter to the SEC, 10 Jul 2026', [LETTER]), ('letter to the SEC, 10 Jul 2026', [LETTER]),
         ('US Senate hearing record, S. Hrg. 118-108', [SENATE]), ('US Senate hearing record, S. Hrg. 118-108', [SENATE]), ('US Senate hearing record', [SENATE]),
         ('FLI Podcast, 4 Mar 2022', ['Future of Life Institute Podcast, "Daniela and Dario Amodei", 4 Mar 2022, publisher transcript']),
         ('NYT DealBook recording, 3 Dec 2025', ['New York Times DealBook Summit, 3 Dec 2025, captions of the recording']),
         ('OPB/NPR and Bloomberg Government, 16 Dec 2026', ['OPB / NPR, "States sue", 16 Dec 2026', 'Bloomberg Government, "States Sue AI Giants", 16 Dec 2026']),
         ("Anthropic prospectus, founders' letter, 18 Nov 2026", ['Founder letter signed by all seven co-founders, inside the prospectus (Form 424B4) dated 18 Nov 2026', 'Anthropic, PBC, final prospectus (Form 424B4), dated 18 Nov 2026']),
         ('Nvidia Q3 call, 19 Nov 2025', ['NVIDIA Corporation, third quarter fiscal 2026 earnings call, 19 Nov 2025'])]


def test_source_line_other_wordings_never_fail():
    for item, ledger in RIGHT:
        found = lines(f'Facts: {item}.', ledger + ['Credo, Form 10-K, 15 Jun 2026'], range(1 if 'founders' in item else len(ledger)))
        assert not fails(found), (item, found)


def test_source_line_right_ones_are_silent():
    assert not lines('Facts: Broadcom call, 4 Mar 2026; our sum.', [BROADCOM], [0])
    assert not lines('Facts: Credo Form 10-K, 15 Jun 2026.', [CREDO10K], [0])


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


def entry(v, **e):
    (v / nc.OK_FILE).write_text(yaml.safe_dump([{'check': 'edge', 'where': 'a1.0', 'text': 'label "x"', 'reason': 'read on the still, it is clear', **e}]))


def test_reviewed_exception_is_one_finding():
    v = video([scene([pic()])]); f = [('FAIL', 'edge', 'a1.0', 'label "x"')]
    entry(v); assert sc.excused(v, f)[0][0] == 'WARN'
    assert sc.excused(v, [('FAIL', 'edge', 'a1.0', 'label "new words"')])[0][0] == 'FAIL'
    for bad in ({'reason': 'short'}, {'text': ''}):
        entry(v, **bad); assert sc.excused(v, f) == f, bad
    gone = [('FAIL', 'edge', '-', 'not measured: no built page')]
    entry(v, where='-', text=gone[0][3]); assert sc.excused(v, gone) == gone


def mirror_film(partner_seed=1):
    """h0.0 and h0.1 in the hook (paragraph 0), a1.0 in the body; b is a flipped."""
    import cv2
    v = video([dict(scene([pic(1), pic(2)], sid='h0'), paragraph=0), scene([pic(3)])])
    a = shapes(1)
    for n, im in ((1, a), (2, shapes(5)), (3, shapes(6))): cv2.imwrite(str(v / f'visuals/backgrounds/p{n}.jpg'), im)
    (v / 'voice/lines.json').write_text(json.dumps([{'p': 0, 'text': 'x', 'sec': 'hook'}, {'p': 1, 'text': 'y', 'sec': 'one'}]))
    return v, a


def put(v, n, im):
    import cv2
    cv2.imwrite(str(v / f'visuals/backgrounds/p{n}.jpg'), im)


def pinned(fn):
    import opening_pin, hookcount
    old = opening_pin.gate, hookcount.hook_count
    opening_pin.gate, hookcount.hook_count = (lambda v: object()), (lambda v: 1)
    try: return fn()
    finally: opening_pin.gate, hookcount.hook_count = old


def test_mirrored_pair_in_a_pinned_opening_is_a_note():
    v, a = mirror_film(); put(v, 2, a[:, ::-1])
    assert [l for l, *_ in nc.mirrored_findings(v)] == ['FAIL']                        # not pinned
    assert [l for l, *_ in pinned(lambda: nc.mirrored_findings(v))] == ['NOTE']
    f, w, _ = pinned(lambda: nc.run(v))
    assert not [x for x in f if 'flipped' in x] and [x for x in w if 'NOTE' in x and 'flipped' in x], (f, w)
    put(v, 2, shapes(5)); put(v, 3, a[:, ::-1])                                       # one hook, one body
    assert [l for l, *_ in pinned(lambda: nc.mirrored_findings(v))] == ['FAIL']


def test_mirrored_exception_is_tied_to_both_pictures():
    v, a = mirror_film(); put(v, 3, a[:, ::-1])
    (level, where, text), = nc.mirrored_findings(v); assert level == 'FAIL'
    (v / nc.OK_FILE).write_text(yaml.safe_dump([{'check': 'mirrored-copy', 'where': where, 'text': text, 'reason': 'the two halves of one scene, meant'}]))
    assert [l for l, *_ in nc.mirrored_findings(v)] == ['WARN'] and not [x for x in nc.run(v)[0] if 'flipped' in x]
    import cv2
    put(v, 3, cv2.GaussianBlur(a[:, ::-1].copy(), (3, 3), 0))                          # another partner, same name
    assert [l for l, *_ in nc.mirrored_findings(v)] == ['FAIL']


def test_pinned_opening_turns_other_findings_into_warnings():
    v = video([dict(scene([word(1, 'Two things')], 'Facts: Barclays conference transcript, 10 Dec 2025.', sid='h0'), paragraph=0)])
    (v / 'claims.yaml').write_text(yaml.safe_dump({'claims': ROWS}))
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': [dict(scene([pic(rows=['c2'])], 'Facts: Barclays conference transcript, 10 Dec 2025.', sid='h0'), paragraph=0)]}))
    level = lambda: [s for s, c, w, m in sc.run(v) if c == 'source-line']
    assert level() == ['FAIL'] and pinned(level) == ['WARN']


def test_edge_without_a_text_measurement_is_not_measured():
    v = video([scene([pic(rows=['c1'])])])
    old = sc.scene_plan.built_pages, sc.measured
    sc.scene_plan.built_pages, sc.measured = (lambda video, work=None: page(tag('A label'))), (lambda video, work: None)
    try: found = sc.run(v)
    finally: sc.scene_plan.built_pages, sc.measured = old
    assert [m for s, c, w, m in found if c == 'edge' and s == 'FAIL' and 'not measured' in m], found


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


def command(v, stage):
    """the real command, in its own process, with PYTHONPATH unset: a test that puts pipeline/qa on the path itself cannot see a missing path (review 2, second-1)."""
    env = {k: x for k, x in os.environ.items() if k != 'PYTHONPATH'}
    return subprocess.run([sys.executable, str(ROOT / 'scripts/precheck.py'), str(v), '--stage', stage], cwd=ROOT, capture_output=True, text=True, env=env, timeout=600)


def test_the_precheck_command_runs_on_its_own_old_and_new():
    for name, skipped in (('2026-12-29-old', True), ('2026-12-31-new', False)):
        v = video([scene([pic()])], name=name); (v / 'script.md').write_text('## Hook\n')
        for stage in ('pictures', 'render'):
            r = command(v, stage)
            assert 'Traceback' not in r.stderr and f'PRECHECK {name}, stage {stage}' in r.stdout, (name, stage, r.stdout[-500:], r.stderr[-1500:])
            row = next(l for l in r.stdout.splitlines() if ' screen_selfcheck ' in l)
            assert row.split()[0] == ('SKIP' if skipped else 'FAIL'), row
            if not skipped: assert 'not measured' in r.stdout, r.stdout


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q', '-p', 'no:cacheprovider']))
