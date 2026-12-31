"""The scorecard's 'current-accepted' state (Albert, 18 Dec 2026 22:13 ET, "Yes": a passed scorecard counts after he accepts the script past the round
limit, when the fact review of the script as it is now is current and PASS). 19 Dec 2026: a fact review that is current for the script and the
ledger but whose SCREENS moved since ('stalescreen') still vouches for the script: picture work must not stop the voice. A fact review of another
script, a failing one, or no acceptance of his never makes a stale scorecard count."""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
fails = []
def ok(c, m):
    if not c: fails.append(m)

d = pathlib.Path(tempfile.mkdtemp()) / 'content' / 'x'; (d / 'audits').mkdir(parents=True)
(d / 'script.md').write_text('# Script\n\n[note] Spoken words, version two.\n'); (d / 'claims.yaml').write_text('claims: []\n')
(d / 'audits/2026-12-18_scorecard_draft1.md').write_text('Script sha: 111111111111\nSpoken sha: 222222222222\n\nScore: 87/100\nFact integrity: PASS\n')
real_rs, real_gd = versions.review_status, versions.engine.gate_decision
import his_word      # which box and when is judged on real files in test_his_word.py; here: does his yes cover the report at all
real_yes = his_word.yes_for
def run(fact_state, fact_ok, accepted=True, decided=('cold',), covers=True):
    his_word.yes_for = lambda v, box, paths: ('18 Dec 2026', 'Yes') if covers else None
    versions.engine.gate_decision = lambda folder, sec: dict(accepted=accepted, decided=list(decided), box='x', word=dict(date='18 Dec 2026', words='Yes'))
    def rs(folder, key='fact_review'):
        if key == 'fact_review': return dict(state=fact_state, verdict=fact_ok, file=pathlib.Path('2026-12-19_fact_review_draft1.md'))
        return real_rs(folder, key)
    versions.review_status = rs
    try: return real_rs(d, 'scorecard')['state']
    finally: versions.review_status, versions.engine.gate_decision, his_word.yes_for = real_rs, real_gd, real_yes
ok(run('current', True) == 'current-accepted', 'accepted + current PASS fact review: current-accepted')
ok(run('stalescreen', True) == 'current-accepted', 'accepted + a PASS fact review of the script now whose screens moved since: still current-accepted (picture work must not stop the voice)')
ok(run('stale', True) == 'stale', 'a fact review of another script never makes the scorecard count')
ok(run('staleclaims', True) == 'stale', 'a fact review of another ledger never makes the scorecard count')
ok(run('current', False) == 'stale', 'a failing fact review never makes the scorecard count')
ok(run('stalescreen', True, accepted=False) == 'stale', 'without his acceptance a stale scorecard stays stale')
ok(run('current', True, decided=()) == 'stale', 'his yes must decide the cold review (the kind at the limit)')
ok(run('current', True, covers=False) == 'stale', 'a yes that does not cover the saved scorecard (another box, or said before it) counts for nothing')
# INBOX i182 (28 Dec 2026): contract_check's voice guard reads his accept through versions.round_check: a stale scorecard passes only when he accepted past the limit, on or after it
import contract_check as cc
def guard(accepted=True, rounds=8, date='2026-12-18', state='stale'):
    real = versions.review_status, versions.round_check
    versions.review_status = lambda v, k: dict(state=state, file=pathlib.Path('2026-12-18_x_draft1.md'), stamp='1', now='2', verdict=False, verdict_note='low')
    versions.round_check = lambda v, kind: dict(ok=True, accepted=accepted, decided=accepted, rounds=rounds, limit=7, word=(date, 'Accept'))
    his_word.yes_for = lambda v, box, paths: (date, 'Accept') if date >= '2026-12-18' else None
    out = []
    try: cc.check_cold_viewer(d, lambda l, m: out.append(l), 'voice')
    finally: versions.review_status, versions.round_check, his_word.yes_for = *real, real_yes
    return set(out)
for st in ('stale', 'current'):
    ok(guard(state=st) == {'PASS'}, f'his accept past the limit passes the voice guard ({st})')
    ok(guard(state=st, accepted=False) == {'FAIL'} and guard(state=st, rounds=6) == {'FAIL'}, f'no accept, or rounds left, still fails ({st})')
ok(guard(date='2026-12-17') == {'FAIL'}, 'an accept older than the review does not count for a stale one')
if fails: print('scorecard acceptance test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('scorecard acceptance test: all good')
