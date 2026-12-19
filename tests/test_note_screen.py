"""note_screen.py (19 Dec 2026, PILOT_LESSONS 83): a picture note that says "not drawn" for a figure that the plan draws must FAIL; a note that matches the
screen must PASS; a figure on screen that the note and words never give must FAIL; a note figure not on screen must WARN (not for a chart paragraph).
Run: python3 tests/test_note_screen.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import note_screen as ns

HOOK = ('Hook', 'Hook note.', 'Hook words.')


def run(note, say, steps, bg='paper'):
    spec = {'HOOK_PARAGRAPHS': 1, 'SPEC': [dict(bg=bg, steps=steps)]}
    return ns.analyse([HOOK, ('Body', note, say)], spec, 1)


def card(big, kick='X'): return {'k': 'card', 'kick': kick, 'big': big}


def lv(res): return [r[0] for r in res]


def main():
    # 1. the p46 lie: "not drawn" for a figure that is drawn
    r = run('Card CLOUD CONTRACTS. Not drawn now, kept here: $14.1B OF CLOUD (c96). Source: X.', 'It signed contracts worth 14.1 billion dollars.', [[card('CLOUD $14.1B')]])
    assert 'FAIL' in lv(r) and any('14.1' in m and 'not drawn' in m for _, _, m in r), r
    # a "not drawn" for a figure that is NOT on screen is right
    r = run('Card CLOUD CONTRACTS (the $14.1B total is not drawn). Source: X.', 'It signed 14.1 billion dollars of contracts.', [[card('CLOUD')]])
    assert 'FAIL' not in lv(r) and 'WARN' not in lv(r), r
    # 2. a matching note passes, whatever unit the figure is written in
    r = run('Card CLOUD $14.1B and a bar $1,767M. Source: X.', 'About 1.77 billion dollars came in.', [[card('CLOUD $14.1B'), {'k': 'tag', 'a': 'ROCKETS', 'v': '$1,767M'}]])
    assert lv(r) == [], r
    # 3. a figure on screen that neither note nor words give
    r = run('Card CLOUD. Source: X.', 'It signed contracts.', [[card('CLOUD $14.1B')]])
    assert lv(r) == ['FAIL'] and 'neither the note nor the spoken' in r[0][2], r
    # years, dates, source lines and single digits are left out
    r = run('Card CLOUD. Source: X.', 'It signed contracts.', [[card('SINCE 2026, 7 DEC, 3 STEPS'), {'k': 'src', 't': 'Source: 10-Q, $55B'}]])
    assert lv(r) == [], r
    # 4. a figure in the note that is not on screen is a WARN; a chart paragraph is not read for it
    r = run('Card CLOUD, tag $9.9B. Source: X.', 'Words.', [[card('CLOUD')]])
    assert lv(r) == ['WARN'], r
    r = run('Card CLOUD, tag $9.9B. Source: X.', 'Words.', [[card('CLOUD')]], bg='ch_x_0')
    assert lv(r) == [], r
    # spoken words: "2 dollars and 50 cents" covers $2.50; "eleven" covers 11
    r = run('Card. Source: X.', 'It spent 2 dollars and 50 cents, over eleven days.', [[card('$2.50 IN 11 DAYS')]])
    assert lv(r) == [], r
    # 99 is not 100
    r = run('Card 100 TONNES (the 99% aim is not drawn). Source: X.', 'Words.', [[card('100 TONNES')]])
    assert 'FAIL' not in lv(r), r
    print('test_note_screen: ok')


if __name__ == '__main__':
    main()
