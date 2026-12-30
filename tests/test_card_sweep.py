"""pipeline/qa/card_sweep.py (the early card read, 30 Dec 2026): each rule flags its fault and leaves the sound card next to it alone.
Run: python3 tests/test_card_sweep.py"""
import pathlib, subprocess, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import card_sweep
fails = []
def expect(c, m):
    if not c: fails.append(m)

ROWS = [{'id': 'c1', 'kind': 'primary', 'quote': 'We will not, under any plan, sell the company.'},
        {'id': 'c2', 'kind': 'primary', 'quote': 'Another speaker said this.'}]

def run(words, spoken='Sales rose.', head='What it sells', seconds=4.0, **more):
    """the (level, rule) pairs one picture gives."""
    text = dict(words=words, **{k: more.pop(k) for k in ('who', 'small', 'type') if k in more})
    pic = dict(file='visuals/backgrounds/p1.jpg', words=more.pop('span', spoken), seconds=seconds, text=text, **more)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / 'visuals').mkdir()
        (d / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': [dict(scene='s1', headline=head, spoken=spoken, pictures=[pic])]}))
        (d / 'claims.yaml').write_text(yaml.safe_dump({'claims': ROWS}))
        return {(level, rule) for level, rule, _, _ in card_sweep.sweep(d)[0]}

def has(got, level, rule): return (level, rule) in got
def none(got, rule): return not any(r == rule for _, r in got)

nine = 'In the first nine months of 2026, computers cost the most.'
expect(has(run('Computers, July to September 2026', nine), 'FAIL', 'PERIOD'), 'PERIOD: another stretch of months than the sentence')
expect(none(run('Computers, January to September 2026', nine), 'PERIOD'), 'PERIOD: the same months in other words')
expect(none(run('Computers, Jan to Sep 2026', 'Computers cost the most.'), 'PERIOD'), 'PERIOD: a sentence with no months')
expect(none(run('July to September 2026', 'For the nine months to September it lost. In the three months to September it made money.',
                span='In the three months to September it made money.'), 'PERIOD'), 'PERIOD: only the sentence the card shows under')

expect(has(run('It adds up to the', 'x'), 'FAIL', 'FRAGMENT'), 'FRAGMENT: ends on "the"')
expect(has(run('Sales', head='The cost of the'), 'FAIL', 'FRAGMENT'), 'FRAGMENT: a headline')
expect(has(run('One user was ordered to'), 'WARN', 'FRAGMENT'), 'FRAGMENT: ends on "to"')
expect(none(run('Gone before a computer is paid for'), 'FRAGMENT'), 'FRAGMENT: "paid for" is whole')

expect(has(run('"we will not sell the company"', who='A', rows=['c1']), 'FAIL', 'QUOTE'), 'QUOTE: words left out of the middle')
expect(none(run('"under any plan, sell the company"', who='A', rows=['c1']), 'QUOTE'), 'QUOTE: one unbroken part')
expect(none(run('"We will not ... sell the company."', who='A', rows=['c1']), 'QUOTE'), 'QUOTE: a marked cut')
expect(has(run('"Another speaker said this"', who='A', rows=['c1']), 'WARN', 'QUOTE'), 'QUOTE: only a row it does not cite')
expect(none(run('"Another speaker said this"', who='A'), 'QUOTE'), 'QUOTE: a picture that cites no row is not held to one')
expect(has(run('"never said"', type='quote'), 'FAIL', 'QUOTE'), 'QUOTE: a quote card with no name')

for words, small in (('About $900 billion promised', '$901bn'), ('Opened at $420', 'closed at $421.50'), ('$200bn from one, $199.5bn from the other', '')):
    got = run(words, small=small)
    expect(has(got, 'WARN', 'TWOFORMS') and not has(got, 'FAIL', 'TWOFORMS'), f'TWOFORMS: one screen is a question, not sure: {words} {small}: {got}')
for words in ('The first round: Series A', 'Berkshire, Class A'):
    expect(none(run(words), 'FRAGMENT'), f'FRAGMENT: a lettered name is whole: {words}')
got = run('x', head='What a dollar of sales is made of')
expect(has(got, 'WARN', 'FRAGMENT') and not has(got, 'FAIL', 'FRAGMENT'), f'FRAGMENT: "made of" may be whole: {got}')
expect(none(run('November to January', 'In the three months to January it lost.'), 'PERIOD'), 'PERIOD: three months that wrap the year')
expect(has(run('July to September', 'In the three months to January it lost.'), 'FAIL', 'PERIOD'), 'PERIOD: other months than a wrapped stretch')
got = run('August to October 2026', 'In the fiscal third quarter it lost.')
expect(has(got, 'WARN', 'PERIOD') and not has(got, 'FAIL', 'PERIOD'), f'PERIOD: a fiscal quarter is a question: {got}')
expect(none(run('$121bn to one, $120bn to the other'), 'TWOFORMS'), 'TWOFORMS: two different figures')
expect(none(run('$900 billion', small='$900bn'), 'TWOFORMS'), 'TWOFORMS: billion and bn are one form')
two = [{'file': 'visuals/backgrounds/a.jpg', 'seconds': 3, 'text': {'words': '$901bn'}}, {'file': 'visuals/backgrounds/b.jpg', 'seconds': 3, 'text': {'words': '$900bn'}}]
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'visuals').mkdir()
    (d / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': [dict(scene='s1', headline='H', pictures=two)]})); (d / 'claims.yaml').write_text('claims: [{id: c9}]\n')
    got = card_sweep.sweep(d)[0]
    expect([(a, b) for a, b, _, _ in got] == [('WARN', 'TWOFORMS')], f'TWOFORMS across screens: {got}')

long = 'one two three four five six seven eight nine ten eleven twelve'
expect(has(run(long, seconds=1.5), 'WARN', 'WALL'), 'WALL: twelve words in 1.5 s')
expect(none(run(long, seconds=4.0), 'WALL'), 'WALL: twelve words in 4 s')
expect(none(run('one two three four five six seven eight', seconds=1.5), 'WALL'), 'WALL: eight words are not a wall')
expect(has(run('A chart', seconds=3.0, graphic={'bars': [{'label': long, 'shown': '$1m and more words here'}]}), 'WARN', 'WALL'), 'WALL: the words of a chart count')

expect(has(run('Amount not given'), 'WARN', 'ABSENT'), 'ABSENT: not given')
expect(has(run('Sales', head='Two names blacked out'), 'WARN', 'ABSENT'), 'ABSENT: in a headline')
expect(none(run('Given in the filing'), 'ABSENT'), 'ABSENT: a sound card')

# the command: exit 1 on a FAIL, 0 on WARN only, 2 when the plan cannot be read (never a pass)
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'visuals').mkdir()
    cli = lambda: subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/card_sweep.py'), str(d)], capture_output=True, text=True)
    r = cli(); expect(r.returncode == 2 and 'NOT READ' in r.stdout, f'no plan: {r.returncode} {r.stdout}')
    (d / 'claims.yaml').write_text('claims: [{id: c9}]\n')
    for words, code in (('Fine', 0), ('Ends on the', 1)):
        (d / 'visuals/SCENES.yaml').write_text(yaml.safe_dump({'scenes': [dict(scene='s1', headline='H', pictures=[dict(file='a.jpg', seconds=3, text={'words': words})])]}))
        r = cli(); expect(r.returncode == code, f'{words}: exit {r.returncode} {r.stdout}{r.stderr}')

# the kinds of sweep_review1, here too: nothing read is never a pass, "may" is a verb, a quote is matched in whole words
expect(none(run('It may to June change', 'In the three months to September it made money.'), 'PERIOD'), 'PERIOD: the verb "may" is no month')
expect(has(run('May to June', 'In the three months to September it made money.'), 'FAIL', 'PERIOD'), 'PERIOD: the month May still counts')
expect(has(run('"not, under any plan, sell the comp"', who='A', rows=['c1']), 'FAIL', 'QUOTE'), 'QUOTE: half a word is not the word')
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'visuals').mkdir()
    cli = lambda: subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/card_sweep.py'), str(d)], capture_output=True, text=True)
    scene = yaml.safe_dump({'scenes': [dict(scene='s1', headline='H', pictures=[dict(file='a.jpg', seconds=3, text={'words': 'Fine'})])]})
    for what, plan, claims in (('no scenes', 'scenes: []\n', 'claims: [{id: c1}]\n'), ('no rows', scene, 'claims: []\n'), ('no pictures', 'scenes: [{scene: s1}]\n', 'claims: [{id: c1}]\n')):
        (d / 'visuals/SCENES.yaml').write_text(plan); (d / 'claims.yaml').write_text(claims)
        r = cli(); expect(r.returncode == 2 and 'NOT READ' in r.stdout, f'{what}: exit {r.returncode} {r.stdout}{r.stderr}')
    (d / 'visuals/SCENES.yaml').write_text(scene); (d / 'claims.yaml').write_text('claims: [{id: c1}]\n')
    r = cli(); expect(r.returncode == 0 and 'read 1 picture(s) and 1 ledger row(s)' in r.stdout, f'what was read: {r.returncode} {r.stdout}')

print('\n'.join(fails) or 'test_card_sweep: all passed'); sys.exit(1 if fails else 0)
