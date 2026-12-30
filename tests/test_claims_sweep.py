"""pipeline/qa/claims_sweep.py (the writer's work list before the first review, 30 Dec 2026): each rule flags its fault and leaves the sound line alone.
Run: python3 tests/test_claims_sweep.py"""
import pathlib, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import claims_sweep as cs
fails = []
def expect(c, m):
    if not c: fails.append(m)

def kinds(sentence, quote, **more):
    """the kinds one spoken sentence gets beside one row."""
    return {k for k, _ in cs.look(sentence, [dict(id='c1', quote=quote, says=[sentence], **more)])}

nine = 'our top five customers represented 25% of revenue for the nine months ended September 30, 2026'
expect('PERIOD' in kinds('The five biggest customers bring in about a quarter of all sales.', nine), 'PERIOD: "a quarter" is a share, not a time')
expect('PERIOD' not in kinds('They brought in a quarter of sales in the first nine months of 2026.', nine), 'PERIOD: the months are said')
expect('PERIOD' not in kinds('Those customers matter a great deal.', nine), 'PERIOD: no figure')

sold = 'shares were sold to Google LLC and Micron Technology'
expect('LABEL' in kinds('It came from seven of its own suppliers and partners.', sold, fact='Seven suppliers and partners bought.'), 'LABEL: our own "fact" never holds a label')
expect('LABEL' in kinds('They sold again, to outside buyers.', 'a syndicate of stockholders commenced a tender offer'), 'LABEL: outside buyers')
expect('LABEL' not in kinds('Its two suppliers bought little.', 'purchased compute from two suppliers'), 'LABEL: the quote has the word')
expect('LABEL' not in kinds('Nearly as much as its investors had paid in.', 'Existing stockholders paid 137'), 'LABEL: a stockholder is an investor')

expect('COMPARE' in kinds('By February he was blunter.', 'that can be ruinous'), 'COMPARE: blunter')
expect('COMPARE' in kinds("Anthropic's first full-year results are coming.", 'annual results for 2026'), 'COMPARE: first')
expect('COMPARE' not in kinds('Its first rocket failed.', 'the rocket failed'), 'COMPARE: "its first" is a plain ordinal')
expect('COMPARE' not in kinds('He said "we were the first".', 'we were the first'), 'COMPARE: a speaker\'s own word')

expect('ABSENT' in kinds('Anthropic doesn\'t say.', 'x'), "ABSENT: doesn't say")
expect('ABSENT' not in kinds('Anthropic says so.', 'x'), 'ABSENT: a sound line')

circle = 'They are essentially passing the same money back and forth to help mask the state of their finances.'
expect('CUT' in kinds('He says they "are essentially passing the same money back and forth".', circle), 'CUT: the harder half')
expect('CUT' not in kinds('He says "passing the same money back and forth to help mask the state of their finances".', circle), 'CUT: whole')
expect('CUT' not in kinds('It "may see losses".', 'We may see losses or disruptions from all of these events.'), 'CUT: a list going on turns nothing')

rows = [dict(id='c1', quote='at an offering price of $135.00 per share', says=['x']), dict(id='c2', quote='debts', value=900e9, unit='USD', says=['y'])]
got = cs.card_figures('CARD SCHERER, AT LEAST $582 BILLION HE COUNTS; $135 A SHARE; TOTAL $900.9 BILLION; never say $7 billion', rows)
expect([f for f, _ in got] == ['$582 BILLION'], f'CARDFIG: only the figure no row holds, got {got}')

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / 'script.md').write_text('## Hook\n[CARD: ABOUT $582 BILLION] Anthropic doesn\'t say. The shop is open.\n## Sources\n- x\n')
    (d / 'claims.yaml').write_text(yaml.safe_dump({'claims': [dict(id='c9', quote='we do not name them', says=["Anthropic doesn't say."])]}))
    out = cs.report(d)
    expect('p1 [Hook] Anthropic doesn\'t say.' in out and 'row c9: we do not name them' in out, 'report: the sentence with its row\'s own words')
    expect('The shop is open' not in out and 'The shop is open' in cs.report(d, True), 'report: --all prints every sentence')
    expect('CARDFIG' in out and '1 of 2 spoken sentences and 1 other' in out, 'report: the card line and the count')

# sweep_review1:finding-2: any company's possessive, and no company named in the code
expect('LABEL' in kinds("It came from Acme's suppliers.", sold), "LABEL: any company's possessive")
expect('LABEL' not in kinds("It's mostly suppliers who gain.", sold), "LABEL: it's is no possessive")
import ast, re
for name in ('claims_sweep.py', 'card_sweep.py'):
    tree = ast.parse((ROOT / 'pipeline/qa' / name).read_text())
    for node in ast.walk(tree):      # the docstrings may tell the history; the code may not name a company
        body = getattr(node, 'body', None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant): body[0].value.value = ''
    found = re.findall(r'(?i)anthropic|spacex|openai|google|amazon|microsoft|nvidia|broadcom|tesla|berkshire|starlink', ast.unparse(tree))
    expect(not found, f'{name}: a company word in the code: {sorted(set(found))}')

# sweep_review1:finding-3: the verbs "may" and "march" are no months
for verb in ('Five customers may bring in 25 percent of sales.', 'Five customers bring in 25 percent of sales as they march on.'):
    expect('PERIOD' in kinds(verb, nine), f'PERIOD: a verb is not a month: {verb}')
expect('PERIOD' not in kinds('Five customers brought in 25 percent of sales up to May.', nine), 'PERIOD: the month May')

# sweep_review1:finding-4: money with its unit, from a quote, a fact or a dollar value; never "says"
def unheld(card, **row):
    return [f for f, _ in cs.card_figures(card, [dict(id='c1', **row)])]
expect(unheld('CARD: $19 BILLION RAISED', quote='began trading on November 19, 2026'), 'CARDFIG: a day of the month is not money')
expect(unheld('CARD: $582 BILLION', quote='debts', says=['582 billion']), 'CARDFIG: "says" is our own words, not proof')
expect(unheld('CARD: $19 BILLION', quote='raised $19 million'), 'CARDFIG: another unit')
expect(unheld('CARD: $19 BILLION', quote='x', value=20.1e9, unit='USD'), 'CARDFIG: 20.1 is not 19')
expect(unheld('CARD: $19 BILLION', quote='x', value=19, unit='percent'), 'CARDFIG: a percent is not money')
for card, row in (('CARD: $8.1 BILLION', dict(quote='a net loss of $8,060 million')), ('CARD: $17B', dict(quote='x', value=16956000000, unit='USD')),
                  ('CARD: $26B', dict(quote='x', fact='bought 26.0 billion dollars of shares')), ('CARD: $135 A SHARE', dict(quote='price of $135.00'))):
    expect(not unheld(card, **row), f'CARDFIG: held, rounded: {card} {row}')

# sweep_review1:finding-1: reading nothing is never a clean list
import subprocess
def cli(script, claims):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        if script is not None: (d / 'script.md').write_text(script)
        if claims is not None: (d / 'claims.yaml').write_text(claims)
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/claims_sweep.py'), str(d)], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
ok_script = '## Hook\n[a note] The shop is open.\n'
ok_claims = yaml.safe_dump({'claims': [dict(id='c1', quote='open', says=['The shop is open.'])]})
for what, script, claims, word in (('no script', None, ok_claims, 'script.md'), ('empty script', '', ok_claims, 'spoken'),
                                   ('a table script', '# Script\n| 0 | a shot | The shop is open. |\n', ok_claims, 'spoken'),
                                   ('no ledger', ok_script, None, 'claims.yaml'), ('a bare list', ok_script, '- id: c1\n', 'claims.yaml'),
                                   ('no rows', ok_script, 'claims: []\n', 'claims.yaml'), ('broken yaml', ok_script, 'claims: [', 'claims.yaml'),
                                   ('no row matches', ok_script, yaml.safe_dump({'claims': [dict(id='c1', says=['Gone.'])]}), 'says')):
    code, out = cli(script, claims)
    expect(code == 2 and 'NOT READ' in out and word in out and 'Traceback' not in out, f'{what}: exit {code} {out[:200]}')
code, out = cli(ok_script + 'A line with no note.\n', ok_claims)
expect(code == 0 and 'read 1 spoken sentence(s) and 1 ledger row(s)' in out and '1 line(s) with no [picture note]' in out, f'what was read: {code} {out}')

# the rest of the same kinds: a number or a word is matched whole
expect(not cs.rows_for('Sales were 50 billion.', [dict(id='c1', says=['Sales were 5'])]), 'rows: "5" is not "50"')
for say, sentence in (('Sales rose', 'Sales rose.'), ('about 26.0 billion', 'It raised about 26.0 billion, then stopped.'), ('The company grew. Then it stopped', 'The company grew.')):
    expect(cs.rows_for(sentence, [dict(id='c1', says=[say])]), f'rows: a full stop does not part a row from its sentence: {say} / {sentence}')
expect(not cs.card_figures('CARD: 103C FOR EACH $1 OF SALES; AT MOST 1 DOLLAR IN 4', []), 'CARDFIG: "each $1" is a unit, not a figure')
expect('LABEL' in kinds('It has two authors.', 'the authority said'), 'LABEL: authority is not author')

print('\n'.join(fails) or 'claims_sweep: all good'); sys.exit(1 if fails else 0)
