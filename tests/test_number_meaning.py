"""Every spoken number is followed by what it means (pipeline/qa/number_meaning.py). Run: python3 tests/test_number_meaning.py
The two scripts the owner has judged are frozen under tests/fixtures/number_meaning/ (the SpaceX one will be rewritten)."""
import json, pathlib, re, sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import number_meaning as N
import precheck, prep_lines
from safety_check import read_script

FIX = ROOT / 'tests/fixtures/number_meaning'
NEW, OLD = '2026-12-30-fixture', '2026-12-14-fixture'


def video(tmp_path, body, name=NEW, numbers=None, claims=None):
    v = tmp_path / name; v.mkdir(parents=True, exist_ok=True)
    (v / 'script.md').write_text(body if body.startswith('#') else '## Hook\n' + ''.join(f'[n] {l}\n' for l in body.split('\n') if l))
    if numbers is not None: (v / 'numbers.yaml').write_text(numbers if isinstance(numbers, str) else json.dumps(numbers))      # JSON is YAML
    if claims is not None: (v / 'claims.yaml').write_text(json.dumps(dict(claims=claims)))
    return v


def fails(v):
    """-> the FAIL lines, leaving aside "written in words with no source" (tested on its own below)."""
    return [m for m in all_fails(v) if 'is in neither' not in m]


def all_fails(v):
    return [m for l, m in N.check(v)[0] if l == 'FAIL']


def missing(v):
    """-> the figures and terms the check says are unexplained."""
    return [x for m in fails(v) for x in re.findall(r'(?:no plain meaning for|line \d+:(?= "[^"]+" is used)) "([^"]+)"', m)]


# ---------- the two real scripts ----------
def test_the_research_examples_fail_on_the_spacex_cut_he_judged(tmp_path):
    got = missing(video(tmp_path, (FIX / 'spacex_v4.md').read_text()))
    assert got == ['278 million dollars', '300 kilometres', '1.6 billion dollars', '12', '34 times', '34 percent', '100 billion dollars', '93.5 billion', '6.5 billion',
                   '1.25 billion dollars', '15 billion dollars', '705 million dollars', '19.6 billion dollars', '26', '60', 'gigawatt', '51.3 billion dollars', '16.8 billion dollars'], got


def test_the_nvidia_script_is_near_and_a_published_video_is_only_warned(tmp_path, capsys):
    v = video(tmp_path, (FIX / 'nvidia.md').read_text())
    assert missing(v) == ['200 million dollars', 'securities', '40 billion dollars', '96.6 billion dollars', '90 percent']
    old = video(tmp_path, (FIX / 'nvidia.md').read_text(), name=OLD)
    assert N.main([str(old)]) == 0 and '(published before the rule was checked)' in capsys.readouterr().out
    assert N.main([str(v)]) == 1
    assert N.main([str(video(tmp_path, (FIX / 'nvidia.md').read_text(), name='no-date'))]) == 1      # no date: strict


def test_we_read_the_lines_the_voice_reads():
    prep_lines.load_pron(ROOT / 'nowhere/pronounce.json')
    for name in ('spacex_v4', 'nvidia'):
        voiced = {}
        for r in prep_lines.prep((FIX / f'{name}.md').read_text()): voiced.setdefault(r['p'], []).append(r['text'])
        assert len(voiced) == len(read_script(FIX / f'{name}.md')[0])


# ---------- what counts and what does not ----------
@pytest.mark.parametrize('body', [
    'The sale brought in 85 billion dollars.\nThat was about 4 times what the firm sold in a year.',
    'The rockets brought in 12 billion dollars, about one dollar in every eight.',
    'For every dollar of sales, it spent 2 dollars and 18 cents.',
    'Its sales rose from 3.9 billion dollars to 11 billion.',
    'It now has 44 launch pads, up from 12.',
    'The plant draws 500 megawatts.\nA megawatt is enough to power about 800 homes, so that is about as much as a city uses.',
    'It costs 130 million dollars a flight.',
    'It lost 6 billion dollars, more than Starlink made all year.',
    'It spent 40 billion dollars.\nThat means the business cannot yet pay for itself.',
    'The price came to 93 percent of all the cash the company had.',
    'An error rate of 15 percent, against 26 percent for the next best.',
    'He said the price was 9 billion dollars.\nIn other words, three quarters of the cash it had.',
])
def test_a_marker_with_something_to_compare_passes(tmp_path, body):
    assert not fails(video(tmp_path, body))


@pytest.mark.parametrize('body, figure', [
    ('NASA signed a deal worth 278 million dollars.\nThis was meant to help the company carry cargo.', '278 million dollars'),
    ('It is a project of more than 16 billion dollars.', '16 billion dollars'),                                   # "more than" is a hedge here
    ('It pays 1 billion dollars a month.\nThat would be about 12 billion dollars a year.', '1 billion dollars'),   # the same amount again
    ('Its profit was bigger than the losses of the others, which left 705 million dollars.', '705 million dollars'),   # the comparison is about something else
    ('It has about 100 billion dollars.\nAbout 93 billion of that was cash.', '100 billion dollars'),
    ('It grew by about 34 percent a year from 2023 to 2025.', '34 percent'),                                      # years are not before-and-after figures
    ('NASA paid for twelve cargo flights.', 'twelve'),
    ('It raised a hundred billion dollars.', 'a hundred billion dollars'),
    ('It took 3 billion dollars.', '3 billion dollars'),
])
def test_a_bare_number_fails(tmp_path, body, figure):
    assert figure in missing(video(tmp_path, body))


def test_the_next_sentence_of_another_chapter_does_not_count(tmp_path):
    v = video(tmp_path, '## One\n[n] It raised 9 billion dollars.\n## Two\n[n] That was twice what it sold.\n')
    assert missing(v) == ['9 billion dollars']


@pytest.mark.parametrize('body', [
    'The company was founded on 14 March 2002, and on 18 August it signed.', 'By March 2006 and again in 2025 it had moved.', 'Then, on the 22nd, the board voted.',
    'Falcon 9 and the GeForce 256 and the H100 and the DGX-1 and its 10-K and 424B4 and Q3.', 'It flew for 30 seconds, after eleven days and twelve months.',
    'It runs three businesses and answers 3 questions.', 'About two thirds of it, one in eight, half of the rest, on the fourth try.',
])
def test_dates_names_times_and_list_counts_are_left_alone(tmp_path, body):
    found, count = N.check(video(tmp_path, body))
    assert count == 0 and not [m for l, m in found if l == 'FAIL'], found


def test_a_rare_unit_is_explained_at_first_use_even_when_the_figure_is_compared(tmp_path):
    body = 'It reported 2 gigawatts of capacity, up from 1 gigawatt a year before.\nThat power had nearly doubled.'
    assert missing(video(tmp_path, body)) == ['gigawatt']
    assert not fails(video(tmp_path, 'A gigawatt is enough to power a large city.\n' + body))
    assert missing(video(tmp_path, 'It also sold bonds.')) == ['bond']
    assert not fails(video(tmp_path, 'It also sold bonds, borrowing that it pays back later.'))
    assert not fails(video(tmp_path, 'It works for national security.'))


# ---------- the writer's answers, seen by the reviewer ----------
SENT = 'As of March, one booster had been reflown 34 times.'
NEXT = 'Most rockets are thrown away after one.'


def row(**kw):
    return dict(dict(sentence=SENT, figure='34 times'), **kw)


def test_accepted_and_declared_numbers_pass_and_are_printed(tmp_path):
    body = f'{SENT}\n{NEXT}'
    for numbers, word in ((dict(accept=[row(reason='the count is the point of the sentence itself')]), 'ACCEPTED'),
                          (dict(meanings=[row(meaning=NEXT, type='everyday')]), 'DECLARED')):
        found, _ = N.check(video(tmp_path, body, numbers=numbers))
        assert not [m for l, m in found if l == 'FAIL'], found
        assert any(l == 'JUDGE' and f'"34 times" {word} by numbers.yaml' in m and 'reviewer must judge' in m for l, m in found), found


@pytest.mark.parametrize('numbers, said', [
    (dict(accept=[row(reason='fine')]), 'written reason'),
    (dict(accept=[row()]), 'written reason'),
    (dict(meanings=[row(meaning='It is the best rocket ever.', type='ratio')]), 'whole next sentence'),
    (dict(meanings=[row(meaning='after one', type='everyday')]), 'whole next sentence'),
    (dict(meanings=[row(meaning=NEXT, type='vibes')]), 'type is one of'),
    (dict(meanings=[row(meaning=NEXT, type=['ratio'])]), 'type is one of'),
    (dict(accept=[row(sentence='one booster', reason='a fragment must not answer for any line')]), 'answers nothing'),
    (dict(accept=[dict(sentence='A line that was cut from the script.', figure='9', reason='kept from an older draft of it')]), 'stale'),
])
def test_a_bad_row_answers_nothing(tmp_path, numbers, said):
    found, _ = N.check(video(tmp_path, f'{SENT}\n{NEXT}', numbers=numbers))
    assert any(said in m for _, m in found), found
    if 'answers nothing' in said or 'stale' in said: assert [m for l, m in found if l == 'FAIL' and '"34 times"' in m]


def test_a_meaning_with_its_own_number_names_a_ledger_row(tmp_path):
    said = 'A new one costs 60 million dollars.'
    other = dict(sentence=said, figure='60 million dollars', reason='held by the sentence before it')
    def run(claims=None, **kw):
        return fails(video(tmp_path, f'{SENT}\n{said}', numbers=dict(meanings=[row(meaning=said, type='ratio', **kw)], accept=[other]), claims=claims))
    assert any('claims.yaml row' in m for m in run())
    assert any('claims.yaml row' in m for m in run(claims=[{'id': 'c1'}], claim='c9'))
    assert not run(claims=[{'id': 'c9'}], claim='c9')


# ---------- a pass is never final: every one is listed for the reviewer ----------
def listed(found, level):
    return [(int(n), f) for l, m in found if l == level for n, f in re.findall(r'line (\d+): (?:no plain meaning for )?"([^"]+)"', m)]


@pytest.mark.parametrize('name', ['spacex_v4', 'nvidia', 'hollow'])
def test_every_figure_is_either_failed_or_listed_to_be_judged(tmp_path, name):
    body = 'It raised 9 billion dollars.\nThat is more than any pizza.' if name == 'hollow' else (FIX / f'{name}.md').read_text()
    v = video(tmp_path, body)
    every = [(line, fig) for line, _, sent in N.script_rows(v / 'script.md') for _, _, fig in N.figures(sent)]
    found, count = N.check(v)
    seen = listed(found, 'JUDGE') + [(int(n), f) for l, m in found if l == 'FAIL' and 'no plain meaning' in m for n, f in re.findall(r'line (\d+): no plain meaning for "([^"]+)"', m)]
    assert count == len(every) and not [x for x in every if x not in seen], [x for x in every if x not in seen]
    assert all('reviewer must judge | ' in m for l, m in found if l == 'JUDGE')


def test_the_gate_writes_the_list_and_the_reviewer_is_told_to_judge_all_of_it(tmp_path, monkeypatch):
    monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    v = video(tmp_path, 'It raised 9 billion dollars.\nThat is more than any pizza.')
    assert gate_row(v)[0] == 'PASS'                                   # hollow: the pattern cannot tell
    f = tmp_path / 'stamps' / f'{NEW}.numbers_to_judge.txt'
    import versions
    t = f.read_text()
    assert f'Script sha: {versions.sha(v / "script.md")}' in t and 'Lines: 1' in t and '"9 billion dollars" passed on the pattern' in t and 'any pizza' in t
    (v / 'script.md').write_text('## Hook\nno picture note\n')
    assert gate_row(v)[0] == 'FAIL' and not f.exists()                 # no list of an earlier script stays behind
    p = (ROOT / 'pipeline/qa/cold_review_prompt.md').read_text()
    for word in ('numbers_to_judge.txt', 'Judge EVERY numbered line', 'Numbers judged: N of N', 'MISSING INPUTS', 'declared or accepted'): assert word in p, word


@pytest.mark.parametrize('body', [
    'It raised 9 billion dollars, and its rival is twice what it was.',
    'It raised 9 billion dollars while the other firm doubled.',
    'It has 9 billion dollars for a rocket that sits out on the pad and is bigger than the old one.',
    'It spent 9 billion dollars on a plant with a new roof over its very long main hall, bigger than the old one.',
    'It paid 9 billion dollars; the sea there is deeper than the old dock, more than the pier.',
])
def test_a_marker_about_something_else_later_in_the_sentence_does_not_count(tmp_path, body):
    assert missing(video(tmp_path, body)) == ['9 billion dollars']


@pytest.mark.parametrize('body, figure', [
    # list counts: ten or less with no money, unit or scale
    ('It runs 3 billion satellites.', '3 billion'), ('It fell 3 percent.', '3 percent'), ('It made 11 launches.', '11'), ('It charges 3 dollars.', '3 dollars'),
    # names with digits: only "the GeForce 256" shapes
    ('In Texas 500 lost the job.', '500'), ('At SpaceX 500 work there.', '500'), ('The GeForce 256 people stayed.', '256'),
    # lengths of time
    ('It was 30 million years.', '30 million years'), ('It costs 30 dollars a day.', '30 dollars'),
    # ages
    ('The stock closed at 45.', '45'), ('It was priced at 45, the bank said.', '45'),
    # years
    ('It hired 2000 people.', '2000'), ('It has 2025 satellites.', '2025'), ('It employs about 2000 workers.', '2000'),
])
def test_an_exemption_does_not_swallow_its_near_miss(body, figure):
    assert figure in [f for _, _, f in N.figures(body)], N.figures(body)


@pytest.mark.parametrize('body', [
    'Then came the GeForce 256, and its GeForce 256 again, the RIVA 128 too.', 'At 15 his first job had been washing dishes.',
    'In 2025 it sold, and since 2019, and as early as 2028". From 2023 to 2025 it grew.', 'Chapter 12 is next.',
])
def test_the_exempt_shapes_stay_exempt(tmp_path, body):
    assert N.check(video(tmp_path, body))[1] == 0, [N.figures(s) for _, _, s in N.script_rows(video(tmp_path, body) / 'script.md')]


# ---------- in neither file ----------
def test_a_figure_in_neither_claims_nor_numbers_fails(tmp_path):
    import contract_check as cc
    digits = video(tmp_path, 'It raised 9 billion dollars, twice what it sold.', claims=[])
    out = []; cc.check_claims(digits, read_script(digits / 'script.md')[0], lambda l, m: out.append((l, m)), 'script')
    assert any(l == 'FAIL' and '"9 billion" has no row' in m or l == 'FAIL' and 'claims.yaml has no rows' in m for l, m in out), out      # digits: the ledger check
    words = 'NASA paid for twelve cargo flights, twice what it had.'
    assert any('"twelve" is in neither' in m for m in all_fails(video(tmp_path, words, claims=[{'id': 'c1', 'says': ['cargo flights']}])))
    assert not all_fails(video(tmp_path, words, claims=[{'id': 'c1', 'says': ['twelve cargo flights']}]))
    assert not all_fails(video(tmp_path, words, claims=[], numbers=dict(accept=[dict(sentence=words, figure='twelve', reason='a made-up number in an analogy')])))


# ---------- it cannot run: never a pass ----------
@pytest.mark.parametrize('kw, script', [
    (dict(numbers='accept: [unclosed'), None), (dict(numbers='- a list'), None), (dict(numbers='waive: []'), None), (dict(numbers='accept: yes please'), None),
    ({}, '## Hook\nNo picture note on this line.\n'),
    ({}, '## Hook\n[n] Fine.\n## Notes on the money\n[n] It raised 9 billion dollars.\n'),      # the voice would say it; this check would not read it
])
def test_when_it_cannot_run_it_exits_2(tmp_path, kw, script, capsys):
    v = video(tmp_path, script or 'Nothing here.', **kw)
    assert N.main([str(v)]) == 2 and 'could not run' in capsys.readouterr().out


@pytest.mark.parametrize('pron', ['{broken', '{"splitter": "v9"}'])
def test_a_damaged_pronounce_file_exits_2(tmp_path, pron):
    v = video(tmp_path, 'Nothing here.'); (v / 'voice').mkdir(); (v / 'voice/pronounce.json').write_text(pron)
    assert N.main([str(v)]) == 2


def test_no_script_no_folder_and_a_damaged_ledger_exit_2(tmp_path):
    (tmp_path / 'empty').mkdir()
    assert N.main([str(tmp_path / 'empty')]) == 2 and N.main([str(tmp_path / 'nowhere')]) == 2
    v = video(tmp_path, f'{SENT}\n{NEXT}', numbers=dict(meanings=[row(meaning=NEXT, type='everyday')]))
    (v / 'claims.yaml').write_text('claims: [unclosed')
    assert N.main([str(v)]) == 2
    (v / 'script.md').write_bytes(b'\xff\xfe\x00bad')
    assert N.main([str(v)]) == 2


# ---------- the gate before any review ----------
def gate_row(v):
    name, fn, ok, why = next(r for r in precheck.checks(v, 'script') if r[0] == 'number_meaning')
    assert ok
    return fn(v, {})


def test_precheck_refuses_a_bare_number_and_a_missing_checker(tmp_path, monkeypatch):
    bad = video(tmp_path, 'It raised 9 billion dollars.')
    s, d = gate_row(bad); assert s == 'FAIL' and '9 billion dollars' in d, d
    good = video(tmp_path, 'It raised 9 billion dollars, twice what it sold.', name='2026-12-31-fixture')
    assert gate_row(good)[0] == 'PASS'
    monkeypatch.setattr(precheck, 'QA', tmp_path / 'no-tools-here')
    assert gate_row(good)[0] == 'FAIL'
    assert 'number_meaning' in [r[0] for r in precheck.checks(bad, 'pictures')]


def test_the_reviewer_is_told_to_read_the_answers():
    t = (ROOT / 'pipeline/qa/cold_review_prompt.md').read_text()
    assert 'numbers.yaml' in t and 'number_meaning.py' in t


if __name__ == '__main__':
    sys.exit(pytest.main([__file__, '-q']))
