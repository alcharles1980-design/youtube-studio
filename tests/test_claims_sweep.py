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

rows = [dict(id='c1', quote='at an offering price of $135.00 per share', says=['x']), dict(id='c2', quote='debts', value=900e9, says=['y'])]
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

print('\n'.join(fails) or 'claims_sweep: all good'); sys.exit(1 if fails else 0)
