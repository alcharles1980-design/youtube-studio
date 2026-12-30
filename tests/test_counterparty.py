"""contract_check COUNTERPARTY (29 Dec 2026): a deal row says who the other party is and when its own filings were read. Run: python3 tests/test_counterparty.py"""
import contextlib, datetime, io, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import clock, contract_check as cc

FACT = 'In May 2026 SpaceX signed Cloud Services Agreements with Anthropic PBC.'
SAID = 'the AI firm Anthropic'


def video(d, row, name='2026-12-30-x', review=None, script=f'## Hook\n[n] It rents to {SAID}.\n'):
    v = pathlib.Path(d) / name; v.mkdir(); (v / 'script.md').write_text(script)
    (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=[dict(dict(id='c1', fact=FACT, kind='primary', says=[SAID]), **row)])))
    if review: (v / 'audits').mkdir(); (v / 'audits' / f'{review}_fact_review_draft1.md').write_text('x')
    return v


def run(stage='upload', name='2026-12-30-x', review=None, **row):
    with tempfile.TemporaryDirectory() as d:
        out = []; cc.check_counterparty(video(d, row, name, review), lambda l, m: out.append((l, m)), stage); return out


def ago(n): return (clock.today() - datetime.timedelta(days=n)).isoformat()
def levels(out): return sorted({l for l, _ in out})
def look(n=1, how='0001193125-26-123456', who='Anthropic PBC', **more): return run(counterparty=who, counterparty_checked=f'{ago(n)} {how}', **more)


def test_a_deal_row_without_the_look_warns_then_fails_at_upload():
    assert levels(run('script')) == ['WARN'] == levels(run('render')) and levels(run()) == ['FAIL']
    assert levels(run(counterparty='Anthropic PBC')) == ['FAIL'] == levels(run(counterparty='Anthropic PBC', counterparty_checked=ago(1)))


def test_old_videos_warn_and_a_new_fact_review_brings_one_under_it():
    assert levels(run(name='2026-12-14-n')) == ['WARN'] == levels(run(name='2026-12-14-n', review='2026-12-14'))
    assert levels(run(name='2026-12-17-s', review='2026-12-29')) == ['FAIL'] == levels(run(name='2026-12-29-a'))


def test_only_rows_spoken_or_shown():
    assert run(says=[], used_in=['outline']) == [] and levels(run(says=[], used_in=['description'])) == ['FAIL']
    with tempfile.TemporaryDirectory() as d:
        v = video(d, dict(says=[], value=84500000000, used_in=['outline'])); (v / 'visuals').mkdir()
        (v / 'visuals/SCENES.yaml').write_text(json.dumps(dict(scenes=[dict(scene='p1', headline='Up to $84.5bn', pictures=[{}])])))
        out = []; cc.check_counterparty(v, lambda l, m: out.append(l), 'upload'); assert out == ['FAIL'], out


def test_the_thirty_days_and_the_stale_date():
    assert levels(look(30)) == ['PASS'] and levels(look(31)) == ['FAIL'] and levels(look(-2)) == ['FAIL']
    assert levels(look(5, stale_after=ago(2))) == ['FAIL'] and levels(look(1, stale_after=ago(0))) == ['FAIL'] and levels(look(0, stale_after=ago(0))) == ['PASS']


def test_none_files_needs_why_and_a_name_is_three_letters():
    assert levels(look(how='none files')) == ['FAIL']
    for why in ('private company', 'foreign, no SEC filings', 'a state body'): assert levels(look(how=f'none files: {why}')) == ['PASS', 'WARN'], why
    assert levels(look(who='A')) == ['FAIL'] == levels(look(who='X1 2'))


def test_a_finished_deal_has_no_thirty_days():
    out = run(counterparty='closed 2020-04-27'); assert levels(out) == ['WARN'] and 'closed 2020-04-27' in out[1][1], out
    assert 'FAIL' in levels(run(counterparty='closed')) and 'FAIL' in levels(run(counterparty=f'closed {ago(-3)}'))


def test_every_exception_is_printed_and_a_thin_one_refused():
    why = 'not a deal: a lock-up of our own shares'
    for stage in ('script', 'voice', 'render', 'upload'):
        out = run(stage, fact='A lease of our own shares.', counterparty=why); assert levels(out) == ['WARN'] and why in out[1][1], out
    assert 'FAIL' in levels(run(counterparty='not a deal: aaaaaaaaaaa')) and 'FAIL' in levels(run(counterparty='not a deal:'))
    assert 'FAIL' in levels(run(counterparty=why))                                                    # the fact says "Agreements"
    assert levels(run(counterparty=f'{why}, reviewed by fact-checker, {ago(0)}')) == ['WARN'] == levels(run('render', counterparty=why))
    priced = 'SpaceX bought Cursor for 60 billion dollars.'
    assert 'FAIL' in levels(run(fact=priced, counterparty=why))


def test_what_counts_as_a_deal():
    deal = lambda fact, **k: cc.deal_row(dict(fact=fact, kind=k.get('kind', 'primary')))
    for fact in ('On 10 Mar NVIDIA agreed to buy Mellanox for 125 dollars a share.', 'NVIDIA agreed with Microsoft to develop chips; Microsoft was to pay in April.',
                 'SpaceX bought Cursor (Anysphere) on 14 Aug.', 'By August a July agreement had been added: up to 84.5bn dollars in all.',
                 'It will pay Anthropic.', 'A partnership with Intel.', 'It acquired Mellanox.', 'It signed with Intel.', 'In 2025 one customer was 20.9% of revenue.'):
        assert deal(fact), fact
    assert not deal('Total purchases of property, plant and equipment 2025.') and not deal('First launch 2019; service to customers from 2020.')
    assert not deal(FACT, kind='own') and not deal(FACT, kind='example')


def test_contract_check_itself_runs_it():
    with tempfile.TemporaryDirectory() as d:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): cc.main(video(d, {}), 'upload', True)
        assert any(l == 'FAIL' and m.startswith('COUNTERPARTY: c1') for l, m in json.loads(buf.getvalue())['lines'])


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
