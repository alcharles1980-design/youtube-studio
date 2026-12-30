"""contract_check COUNTERPARTY (29 Dec 2026): a deal row says who the other party is and when its own filings were read. Run: python3 tests/test_counterparty.py"""
import datetime, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import clock, contract_check as cc

FACT = 'In May 2026 SpaceX signed Cloud Services Agreements with Anthropic PBC.'


def run(stage='upload', **row):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'claims.yaml').write_text(json.dumps(dict(claims=[dict(dict(id='c1', fact=FACT, kind='primary'), **row)])))
        out = []; cc.check_counterparty(v, lambda l, m: out.append((l, m)), stage); return out


def ago(n): return (clock.today() - datetime.timedelta(days=n)).isoformat()
def levels(out): return sorted({l for l, _ in out})


def test_a_deal_row_without_the_look_warns_then_fails_at_upload():
    assert levels(run('script')) == ['WARN'] == levels(run('render')) and levels(run()) == ['FAIL']
    assert levels(run(counterparty='Anthropic PBC')) == ['FAIL'] == levels(run(counterparty='Anthropic PBC', counterparty_checked=ago(1)))      # a date with no accession and no "none files"


def test_a_current_look_passes_and_an_old_one_does_not():
    for how in ('0001193125-26-123456', 'none files'):
        assert levels(run(counterparty='Anthropic PBC', counterparty_checked=f'{ago(1)} {how}')) == ['PASS']
    assert levels(run(counterparty='A', counterparty_checked=f'{ago(31)} none files')) == ['FAIL']
    assert levels(run(counterparty='A', counterparty_checked=f'{ago(5)} none files', stale_after=ago(2))) == ['FAIL']
    assert levels(run(counterparty='A', counterparty_checked=f'{ago(-2)} none files')) == ['FAIL']


def test_not_a_deal():
    assert run(fact='Total purchases of property, plant and equipment 2025.') == [] == run(fact='First Starlink launch 2019; service to customers from 2020.')
    assert run(counterparty='not a deal: a lock-up of our own shares') == [] and levels(run(counterparty='not a deal:')) == ['FAIL']
    assert 'check_counterparty(v, add, stage)' in (ROOT / 'pipeline/qa/contract_check.py').read_text().split('def main(')[1]


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
