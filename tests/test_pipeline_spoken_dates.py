"""Dates are said the way a narrator says them (flaw V14, channel/PILOT_LESSONS.md row 76; Albert, 17 Dec 2026, NVIDIA full video v1: nine dates
heard as "twenty two", "five march" ...). Run: python3 tests/test_pipeline_spoken_dates.py
1. pipeline/voice/prep_lines.py say(): "22 January 1999" -> "the twenty-second of January nineteen ninety-nine", "January 22, 1999" -> "January the
   twenty-second, ...", no doubled "the", a month with a year only is left alone; splitter v1 (the Buffett pilot) keeps the old reading byte for byte.
2. pipeline/qa/contract_check.py DATES (stage voice): FAILs on a bare cardinal before a month in voice/lines.json `say` ("twenty-two January"), passes on
   "the twenty-second of January", is a PASS note on a splitter v1 video, and passes on every content/20*/ video that has lines.json today.
Without spoken_dates() the first block fails ("twenty-two January"); without check_dates() the second block fails (no DATES line)."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import prep_lines, contract_check
fails = []

def say(text, splitter='v2'):
    prep_lines.PRON['respell'], prep_lines.PRON['after'], prep_lines.PRON['splitter'] = {}, {}, splitter
    return prep_lines.say(text)

CASES = [
    ('On 22 January 1999, it listed.', 'On the twenty-second of January nineteen ninety-nine, it listed.'),
    ('22 January 1999', 'the twenty-second of January nineteen ninety-nine'),
    ('5 March 2000', 'the fifth of March two thousand'),
    ('31 January', 'the thirty-first of January'),
    ('January 22, 1999', 'January the twenty-second, nineteen ninety-nine'),
    ('On the 13th of September 2017 it shipped.', 'On the thirteenth of September twenty seventeen it shipped.'),
    ('In January 2012 it grew.', 'In January twenty twelve it grew.'),
    ('on 22nd January', 'on the twenty-second of January'),
]
for src, want in CASES:
    got = say(src)
    if got != want: fails.append(f'say({src!r}) = {got!r}, want {want!r}')
    if 'the the' in got.lower(): fails.append(f'doubled "the" in {got!r}')
    if contract_check.bare_dates(got): fails.append(f'the lint still finds a bare date in prep_lines output {got!r}')

# splitter v1 (the Buffett pilot): the old reading, so its saved lines.json prepares byte for byte
for src, want in [('On 22 January 1999, it listed.', 'On twenty-two January nineteen ninety-nine, it listed.'), ('In January 2012 it grew.', 'In January twenty twelve it grew.')]:
    got = say(src, 'v1')
    if got != want: fails.append(f'splitter v1 changed: say({src!r}) = {got!r}, want {want!r}')
prep_lines.PRON['splitter'] = 'v2'

# the lint on single phrases
for text, n in [('On twenty-two January nineteen ninety-nine', 1), ('on five March two thousand', 1), ('thirty-one January', 1), ('nine December', 1),
                ('the twenty-second of January', 0), ('January the twenty-second', 0), ('In two thousand and five March came', 0), ('a hundred and one January', 0),
                ('in nineteen ninety-nine March', 0), ('In January twenty twelve', 0)]:
    got = len(contract_check.bare_dates(text))
    if got != n: fails.append(f'bare_dates({text!r}) found {got}, want {n}')

def dates_lines(rows, splitter=None):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'voice').mkdir()
        (v / 'voice/lines.json').write_text(json.dumps(rows))
        if splitter: (v / 'voice/pronounce.json').write_text(json.dumps({'respell': {}, 'after': {}, 'splitter': splitter}))
        out = []; contract_check.check_dates(v, lambda lvl, msg: out.append((lvl, msg)))
        return [(l, m) for l, m in out if m.startswith('DATES')]

bad_rows = [{'text': 'On 22 January 1999 it listed.', 'say': 'On twenty-two January nineteen ninety-nine it listed.'}]
good_rows = [{'text': 'On 22 January 1999 it listed.', 'say': 'On the twenty-second of January nineteen ninety-nine it listed.'}]
r = dates_lines(bad_rows)
if not r or r[0][0] != 'FAIL' or 'twenty-two January' not in r[0][1]: fails.append(f'DATES did not FAIL on a bare date: {r}')
r = dates_lines(good_rows)
if not r or r[0][0] != 'PASS': fails.append(f'DATES did not PASS on "the twenty-second of January": {r}')
r = dates_lines(bad_rows, 'v1')
if not r or r[0][0] != 'PASS' or 'splitter v1' not in r[0][1]: fails.append(f'DATES did not leave a splitter v1 video as voiced: {r}')

# every real video with lines.json passes today (the NVIDIA video after its 17 Dec re-prepare; the pilot on splitter v1)
checked = 0
for lj in sorted((ROOT / 'content').glob('20*/voice/lines.json')):
    v = lj.parent.parent; out = []
    contract_check.check_dates(v, lambda lvl, msg: out.append((lvl, msg))); checked += 1
    if any(l == 'FAIL' for l, _ in out): fails.append(f'{v.name}: ' + '; '.join(m for l, m in out if l == 'FAIL'))

print('\n'.join(fails) if fails else f'spoken dates test: all good ({len(CASES)} prep cases, {checked} videos)'); sys.exit(1 if fails else 0)
