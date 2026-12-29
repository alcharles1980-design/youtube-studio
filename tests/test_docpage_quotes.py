"""PILOT_LESSONS 106 (20 Dec 2026): tests for pipeline/qa/docpage_quotes.py. A document-page card's highlighted text must appear word for word
(whitespace, case, curly quotes ignored) in a saved file under research/sources/. Run: python3 tests/test_docpage_quotes.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import docpage_quotes as dq

SRC = "Risk Factors\nWe were founded   and incorporated as Space Exploration Technologies Corp., a Delaware corporation, on March 14, 2002.\nThe \u201cparties\u201d were unable to reach agreement on price and other terms."

def fails(quote, src=SRC):
    n = dq.norm(src)
    return [s for s in dq.segments(quote) if s not in n]

def test_verbatim_passes():
    assert not fails('We were founded and incorporated as Space Exploration Technologies Corp., a Delaware corporation, on March 14, 2002')

def test_case_and_whitespace_ignored():
    assert not fails('WE WERE FOUNDED AND\nINCORPORATED as space exploration technologies corp.')

def test_curly_quotes_ignored():
    assert not fails('The "parties" were unable to reach agreement on price and other terms')

def test_our_words_fail():
    assert fails('SpaceX filed its first notice of a private share sale with the SEC in August 2002.')

def test_ellipsis_parts_each_checked():
    assert not fails('We were founded and incorporated as Space Exploration Technologies Corp. ... were unable to reach agreement on price')
    assert fails('We were founded and incorporated as Space Exploration Technologies Corp. ... something the filing never said at all')

def test_the_check_itself_fails_the_card():
    """i227 (28 Dec 2026): with the FAIL line of check() switched off every test above still passed; they read segments() only."""
    real = dq.sources_text, dq.doc_cards
    try:
        dq.sources_text = lambda v: dq.norm(SRC)
        for quote, want in (('We were founded and incorporated as Space Exploration Technologies Corp.', 'PASS'), ('SpaceX filed its first notice of a private share sale in August 2002.', 'FAIL')):
            dq.doc_cards = lambda v: [('panel sec', 'SPACEX 424B4 PROSPECTUS', quote)]
            assert [s for s, _ in dq.check('x')] == [want], (quote, dq.check('x'))
        dq.sources_text = lambda v: ''; assert dq.check('x')[0][0] == 'FAIL'
    finally: dq.sources_text, dq.doc_cards = real

if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
