"""scripts/chief.py (Albert, 31 Dec 2026 23:57 ET: "Build out option 2"): it decides only inside the mandate, never in his name, and everything can be taken back.
Runs in a throwaway copy. python3 tests/test_chief.py (exit 1 on a failure)."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []; ok = lambda c, m: bad.append(m) if not c else None
T = pathlib.Path(tempfile.mkdtemp()); R = T / 'r'
try:
    subprocess.run(['git', 'clone', '-q', str(ROOT), str(R)], check=True, capture_output=True)
    for f in ('scripts/chief.py', 'scripts/engine.py', 'scripts/approve.py', 'ops/mandate.yaml', 'ops/asks.yaml', 'ops/chief_backtest.json', 'memory/DECISIONS.md', 'pipeline/qa/contract_check.py', 'pipeline/qa/versions.py'): shutil.copy(ROOT / f, R / f)
    log = R / 'ops/chief_log.jsonl'; log.write_text('')
    def py(*a):
        r = subprocess.run([sys.executable, *a], cwd=R, capture_output=True, text=True, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}); return r.returncode, r.stdout + r.stderr
    chief = lambda *a: py('scripts/chief.py', *a)
    full = lambda **k: [x for a, b in {**dict(kind='pictures', about='which of the two skies goes behind the rocket', choice='the brighter sky', why='he asked for bright and vivid pictures', evidence='V5_NOTES.md: "I like bright, vibrant colors"', undo='put the old picture back from the media store'), **k}.items() if b is not None for x in ('--' + a, b)]
    def no(label, *a, **k): rc, out = chief('decide', *a, *full(**k)); ok(rc == 3 and log.read_text() == before, f'must be refused ({label}): {rc} {out[-300:]}')

    ok(chief('check')[0] == 0, 'the mandate is sound: ' + chief('check')[1])
    his = ('publish', 'over_limit', 'accounts_keys', 'legal_rights', 'rule_change', 'delete_forever', 'only_he_knows', 'final_watch')
    for k in his: ok(chief('may', k)[0] == 3, f'{k} is always his')
    ok(chief('may', 'pictures')[0] == 0 and chief('may', 'something-new')[0] == 3, 'what is not in the mandate is his')
    rc, out = chief('decide', *full()); ok(rc == 0 and 'D-001' in out, f'a good decision: {out}')
    row = json.loads(log.read_text()); ok(row['by'].startswith('chief of staff, mandate CS1') and row['sure'] == 'medium', f'signed as the chief, and shown first while the kind is hardly tested: {row}')
    before = log.read_text()
    no('no way back', undo='cannot be undone once it is done'); no('no reason', why='better'); no('no evidence', evidence='')
    no('speaks for him', why='Albert approved this look last week in the chat'); no('his form', choice='**Albert (1 Jan 2027):** "yes" on the look')
    for c in ('upload the film tonight', 'delete the old films', 'raise the limit to ten dollars', 'publish it on Friday', 'sign up for the service', 'switch off the check for this film'): no('an act of his: ' + c, choice=c)
    no('not sure', sure='low'); no('past a run', kind='spend_in_limits', usd='3.5'); no('no price', kind='spend_in_limits'); no('a price that is none', kind='spend_in_limits', usd='-1'); no('a price in words', kind='spend_in_limits', usd='cheap')
    no('a script with no video', kind='script_accept')

    # a question of ops/asks.yaml: no longer waits on him, and comes back when he says so
    opened = lambda: py('-c', "import sys; sys.path.insert(0,'scripts'); import engine; print(*sorted(a['id'] for a in engine.load_asks() if a['status']=='open'))")[1].split()
    a = 'big-file-limit'; ok(a in opened(), 'the fixture question is open'); rc, out = chief('decide', '--ask', a, *full(kind=None, about=None, choice='ten megabytes from today')); ok(rc == 0 and a not in opened(), f'answered by the chief: {out}')
    before = log.read_text(); no('twice', '--ask', a, kind=None, about=None); no('a question of his', '--ask', 'create-channel', kind=None, about=None); no('not there', '--ask', 'no-such-question', kind=None, about=None)
    ok(all((R / f).read_bytes() == (ROOT / f).read_bytes() for f in ('ops/asks.yaml', 'memory/APPROVALS.md')), 'his records are never written')
    rc, out = chief('brief'); ok(rc == 0 and 'D-002' in out and 'YOURS' in out and 'reverse D-' in out, f'the daily message: {out}')
    ok(chief('reverse', 'D-002', '--words', '', '--source', 'chat 1 Jan 2027')[0] == 3, 'a reversal needs his words')
    ok(chief('reverse', 'D-002', '--words', 'No, keep fifty', '--source', 'chat, 1 Jan 2027 09:00 ET')[0] == 0 and a in opened(), 'reversed: the question is his again')

    # two reversals of one kind: the kind goes back to him
    for i in ('D-001', 'D-003'):
        if i == 'D-003': chief('decide', *full())
        chief('reverse', i, '--words', 'no', '--source', 'chat, 1 Jan 2027 09:05 ET')
    ok(chief('may', 'pictures')[0] == 3, 'two reversals give the kind back: ' + chief('may', 'pictures')[1]); ok(chief('may', 'work_order')[0] == 0, 'other kinds stay')

    # a review round: the engine goes by it under the chief's name; his own word on the same day wins
    v = 'content/2026-12-17-spacex-filings-story'; gate = lambda: eval(py('-c', f"import sys; sys.path.insert(0,'scripts'); import engine; d=engine.gate_decision('{v}','6'); print(dict(b=d['blocked'], a=d['accepted'], al=d['allowed'], n=d['rounds'], by=(d['word'] or {{}}).get('by')))")[1])
    g = gate(); ok(g['b'] == ['pictures'], f'the fixture waits on a decision: {g}'); rounds = ('--review', 'pictures', '--video', v)
    before = log.read_text(); no('far past the limit', *rounds, '--answer', 'another-round', kind='review_round'); no('wrong kind', *rounds, '--answer', 'accept', kind='work_order')
    rc, out = chief('decide', *rounds, '--answer', 'accept', *full(kind='review_round', choice='accept the pictures as they stand')); g = gate()
    ok(rc == 0 and g['a'] and not g['b'] and 'chief of staff (D-004)' in g['by'], f'accepted under its own name: {out} {g}')
    chief('reverse', 'D-004', '--words', 'no, one more round', '--source', 'chat, 1 Jan 2027 10:00 ET'); ok(gate()['b'] == ['pictures'], 'taken back: it waits again')
    sys.path.insert(0, str(ROOT / 'scripts')); import datetime, engine
    d = datetime.date(2026, 12, 31); c = {'pictures': 9}; keep = engine.decision_words, engine.chief_words, engine.round_dates
    try:
        engine.decision_words = lambda f, s: [dict(date=d, yn='no', words='one more', counts=c)]; engine.chief_words = lambda f, s: [dict(date=d, yn='yes', words='D-9: accept', counts=c, by='the chief of staff (D-9)')]; engine.round_dates = lambda f, k: ['2026-12-30'] * 9
        ok(engine.gate_decision(v, '6')['accepted'] is False, 'his word of the same day beats the chief\'s')
    finally: engine.decision_words, engine.chief_words, engine.round_dates = keep

    # off, a mandate somebody widened, a broken log: everything is his
    chief('off', 'a test'); ok(chief('may', 'work_order')[0] == 3 and chief('queue')[1].startswith('THE CHIEF MAY DECIDE (0)'), 'off is off'); shutil.copy(ROOT / 'ops/mandate.yaml', R / 'ops/mandate.yaml')
    s = (R / 'ops/mandate.yaml').read_text(); (R / 'ops/mandate.yaml').write_text(s.replace('publish: {lane: albert', 'publish: {lane: chief')); ok(chief('may', 'publish')[0] == 3 and chief('check')[0] == 1, 'an edited mandate cannot give it publishing'); (R / 'ops/mandate.yaml').write_text(s)
    (R / 'memory/DECISIONS.md').write_text((R / 'memory/DECISIONS.md').read_text().replace('Build out option 2', '...')); ok(chief('may', 'work_order')[0] == 3, 'without his words on record there is no mandate'); shutil.copy(ROOT / 'memory/DECISIONS.md', R / 'memory/DECISIONS.md')
    log.write_text(log.read_text() + '{broken\n'); ok(chief('may', 'work_order')[0] == 3 and a in opened(), 'a broken log decides nothing')
finally: shutil.rmtree(T, ignore_errors=True)
if bad: print('chief test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('chief test: all good')
