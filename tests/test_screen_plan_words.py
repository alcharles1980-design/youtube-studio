"""The words of a scene plan, judged before anything is drawn (31 Dec 2026). Run: python3 tests/test_screen_plan_words.py
PILOT_LESSONS 235: a label that drops the noun its figure measures ("Partly bought: Cavium, $487.1m" was Cavium's sales and read as its price) fails card_sources.py.
PILOT_LESSONS 236: words against seconds on the plan, opening and body (legibility.py --plan, printed by join_scenes.py and precheck).
PILOT_LESSONS 234: one fact in two wordings on near screens; the time left after the last word of the opening. PILOT_LESSONS 233: the audit of all screens."""
import json, pathlib, sys, tempfile, types
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import card_sources as cs, legibility as lg, opening_check as oc, precheck, yaml

ROWS = [dict(id='c1', kind='primary', value=487100000, source='Marvell 10-K', fact='Cavium brought 487.1 million dollars of sales.', quote='Cavium contributed $487.1 million of the consolidated net revenue'),
        dict(id='c2', kind='primary', value=2000000000, source='Marvell 8-K', fact='Nvidia paid 2 billion dollars in cash for preferred shares.'),
        dict(id='c3', kind='primary', value=121000000000, source='Google 8-K', fact='Google: a commitment of at least 121 billion dollars.')]


def pic(name, words, seconds=4.0, rows=('c1',), **more):
    return dict(file=f'visuals/backgrounds/{name}.jpg', from_words='x', words='x', seconds=seconds, text=dict(type='label', words=words, arrives_on='x', at_about_s=0.1), layout='photo', rows=list(rows), **more)


def video(tmp, *pics, name='2026-12-31-plan', headline='Sales up, then a profit'):
    v = pathlib.Path(tmp) / name; (v / 'visuals').mkdir(parents=True); (v / 'audits').mkdir()
    (v / 'claims.yaml').write_text(yaml.safe_dump(dict(claims=ROWS)))
    (v / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(dict(scenes=[dict(paragraph=0, scene='h1', headline=headline, spoken='x', t0=0, dur=9, source_line='Facts: 10-K, 8-K', pictures=list(pics))])))
    return v


def noun(tmp, words, n, rows=('c1',)): return [f for f in cs.run(video(tmp, pic('a', words, rows=rows), name=f'2026-12-31-n{n}'))[0] if 'PILOT_LESSONS 235' in f]


def test_a_label_that_turns_sales_into_a_price(tmp):
    for n, words in enumerate(('Partly bought: Cavium, $487.1m by Feb 2019', 'Partly bought: Cavium brought $487.1m', 'Cavium: $487.1m')):
        got = noun(tmp, words, f'bad{n}'); assert len(got) == 1 and 'sales' in got[0] and 'c1' in got[0], (words, got)      # the headline says "Sales up": it does not repair the label


def test_labels_that_are_right_stay_quiet(tmp):
    for n, (words, rows) in enumerate((('Partly bought: Cavium added $487.1m of sales by Feb 2019', ('c1',)), ('$2bn bought preferred shares', ('c2',)), ('Google: $121bn', ('c3',)), ('By February 2019, $487.1m', ('c1',)))):
        assert not noun(tmp, words, f'ok{n}', rows), words


def test_reading_time_on_the_plan(tmp):
    long = 'one two three four five six seven eight nine ten eleven twelve'      # 12 words need 3.6 s
    v = video(tmp, pic('a', long, 2.0), pic('b', 'two words', 1.5), pic('c', 'word ' * 3 + 'again and more', 4.0), headline='A head'); a, h, n, real = lg.plan_rushed(v)
    assert [r['where'] for r in a] == ['h1.0'] and a[0]['words'] == 12 and abs(a[0]['need'] - 3.6) < .01 and n == 3 and not real, a
    text = '\n'.join(lg.plan_lines(v)); assert 'WARN READING TIME h1.0' in text and '1 of 3 pictures' in text, text
    v = video(tmp, pic('a', long, 4.0), name='2026-12-31-fits', headline='A head of five more words'); a, h, n, _ = lg.plan_rushed(v)
    assert not a and [r['where'] for r in h] == ['h1.0'], (a, h)
    assert lg.main([str(pathlib.Path(tmp)), '--plan']) == 2      # no scene plan: said, never a pass


def test_join_scenes_prints_it():
    assert 'legibility.plan_lines(VIDEO)' in (ROOT / 'pipeline/render/scene/join_scenes.py').read_text()


def test_one_fact_in_two_wordings(tmp):
    v = video(tmp, pic('a', 'A promise to spend'), pic('b', 'PROMISED TO SPEND'), pic('c', 'Who pays for it')); got = lg.reworded(v)
    assert [(a, b) for _, a, _, b in got] == [('A promise to spend', 'PROMISED TO SPEND')], got
    v = video(tmp, pic('a', 'After the share sale'), pic('b', 'Votes after the share sale'), name='2026-12-31-label'); assert not lg.reworded(v)


def test_the_time_after_the_last_word(tmp):
    v = video(tmp, pic('a', 'x y')); assert 'NOT MEASURED' in oc.tail_line('f.mp4', v)
    (v / 'voice').mkdir(); (v / 'voice/hook_words.json').write_text(json.dumps(dict(words=[['a', 0, 1, 0], ['lot.', 69.1, 69.455, 6]]))); real = oc.subprocess.run
    try:
        for length, want in (('69.77', 'WARN'), ('70.5', 'PASS')):
            oc.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout=length); assert want in oc.tail_line('f.mp4', v), length
    finally: oc.subprocess.run = real


def test_the_audit_of_all_screens(tmp):
    for name, want in (('2027-01-02-new', 'FAIL'), ('2026-12-30-old', 'NOTE')):
        v = video(tmp, *[pic(f'p_{i:02d}', 'x y') for i in range(10)], name=name); assert precheck.screen_audit(v, {})[0] == want
        f = v / 'audits/2027-01-02_screen_audit_draft1.md'; f.write_text('- p_00 PASS\n- p_01 PASS\n'); assert precheck.screen_audit(v, {})[0] == want      # a part of the screens is not all of them
        f.write_text('\n'.join(f'- p_{i:02d} PASS' for i in range(10))); assert precheck.screen_audit(v, {})[0] == 'PASS'
        assert {'screen_audit', 'reading_time'} <= {r[0] for r in precheck.checks(v, 'script') if r[2]}


if __name__ == '__main__':
    bad = 0
    for k, fn in list(globals().items()):
        if k.startswith('test_') and callable(fn):
            with tempfile.TemporaryDirectory() as tmp:
                try: fn(tmp) if fn.__code__.co_argcount else fn(); print('ok  ', k)
                except Exception as e: bad += 1; print('FAIL', k, type(e).__name__, str(e)[:300])
    sys.exit(1 if bad else 0)
