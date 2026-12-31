"""Albert's yes on the rounds box counts from the round limit on, not only past it (30 Dec 2026: the Anthropic script had exactly 7 of 7 viewer rounds,
he accepted it, and the voice guard still asked for a viewer test that review.py rightly refused to launch). Without his yes, or below the limit, nothing changes."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import contract_check as cc, engine, his_word, versions
KEEP = versions.round_check, versions.review_status, versions.tool_saved, his_word.yes_for
NAME = pathlib.Path('2026-12-29_value_review_draft9.md')

def run(rounds, accepted, day='2026-12-30', state='stale', verdict=True, decided=True):
    versions.round_check = lambda v, kind, **k: {'rounds': rounds, 'limit': 7, 'ok': accepted or rounds < 7, 'accepted': accepted, 'word': (day, '1. Yes') if accepted else None, 'decided': decided}
    versions.review_status = lambda v, key='fact_review': {'file': NAME, 'state': state, 'stamp': 'aa', 'now': 'bb', 'verdict': verdict, 'verdict_note': 'test', 'note': ''}
    versions.tool_saved = lambda *a: (True, '')
    # which box and when is judged on real files in test_his_word.py; here: a word older than the report covers nothing
    his_word.yes_for = lambda v, box, paths: (day, '1. Yes') if accepted and day >= NAME.name[:10] else None
    out = []
    try: cc.check_cold_viewer(pathlib.Path('.'), lambda l, m: out.append((l, m)), 'voice')
    finally: versions.round_check, versions.review_status, versions.tool_saved, his_word.yes_for = KEEP
    return [l for l, m in out if m.startswith('VALUE_REVIEW')]

def test_his_yes_counts_at_exactly_the_limit():
    assert run(7, True) == ['PASS'], 'stale viewer test, 7 of 7 rounds, his yes'
    assert run(7, True, state='current', verdict=False) == ['PASS'], 'a viewer test that is not a pass, 7 of 7 rounds, his yes'

def test_past_the_limit_as_before():
    assert run(8, True) == ['PASS']

def test_nothing_else_opens():
    assert run(7, False) == ['FAIL'], 'no word of his'
    assert run(6, True) == ['FAIL'], 'below the limit another round is free: run it'
    assert run(7, True, day='2026-12-28') == ['FAIL'], 'his yes is older than the review'
    assert run(7, True, decided=False) == ['FAIL'], 'his yes decided the other review on that box'

if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
