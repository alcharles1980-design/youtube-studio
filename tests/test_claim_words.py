"""pipeline/qa/claim_words.py (29 Dec 2026; evals/INBOX.md i075, i110, i577, i578, i580): a spoken claim beside its row's own words. The cases are the faults the SpaceX
reviews found by hand. Run: python3 tests/test_claim_words.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import claim_words as C, contract_check as cc


def kinds(says, quote, para=None, **row): return [l.split(':')[0] for l in C.look([dict(dict(id='c1', says=[says], quote=quote), **row)], [para or f'Before it. {says}. After it.'])]


def test_a_dropped_limit():
    q = 'the first phase, a project of approximately $16.8 billion in total'
    assert kinds('a project of 16.8 billion dollars', q, value=16800000000) == ['SCOPE']
    assert kinds('a project of about 16.8 billion dollars', q, value=16800000000) == [] == kinds('a project of 16.8 billion dollars', q, value=16800000000, scope_ok='the press release gives it to the dollar')
    assert kinds('1.2 gigawatts of machines', 'approximately 1.2 gigawatts of nameplate power') == ['SCOPE', 'SCOPE']
    assert kinds("it was Starship's first paying mission", 'our first revenue-generating Starship mission') == ['SCOPE'] and not kinds('its first mission to bring in revenue', 'our first revenue-generating mission')
    assert not kinds('sales of 5 billion dollars', 'Sales were $5 billion. ' + 'Other words. ' * 12 + 'We hold approximately $9 billion.', value=5e9)      # the limit is on another figure


def test_sales_called_cash():
    assert kinds('it took in 14.6 billion dollars', 'Total $14,575', fact='Q3 2026 revenue') == ['CASH'] and not kinds('it took in 278 million dollars', 'NASA award payments', fact='cash payments received, revenue later')
    assert not kinds('its sales were 14.6 billion dollars', 'Total $14,575', fact='Q3 2026 revenue')


def test_a_sum_is_said_as_a_sum():
    s = 'its cash and the money it had lent to governments fell by 10 billion dollars'
    assert kinds(s, '', calc='c80 + c81') == ['SUM'] and not kinds('Together, ' + s, '', calc='c80 + c81') and not kinds(s, '', calc='c80 / c81')


def test_a_span_starts_where_the_source_starts_it():
    q = 'Within three years of our first satellite launch in 2019, we solved it'; s = 'Within three years, it had the largest group'
    assert kinds(s, q, f'Service was switched on in 2020. {s}.') == ['SPAN'] == kinds(s, q) and not kinds(s, q, f'The first launch was in 2019. {s}.') and not kinds('within three years of that launch, it led', q)


def test_the_script_stage_shows_them_and_never_fails_on_them():
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'script.md').write_text('## Hook\n[n] It took in 14.6 billion dollars.\n')
        (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=[dict(id='c1', says=['took in 14.6 billion dollars'], fact='revenue', quote='Total $14,575')])))
        out = []; cc.check_claim_words(v, cc.read_script(v / 'script.md')[0], lambda l, m: out.append((l, m)))
        assert len(out) == 2 and {l for l, _ in out} == {'WARN'} and 'CASH: c1' in out[1][1], out
        assert 'check_claim_words(v, spoken, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text().split('def main(')[1]


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
