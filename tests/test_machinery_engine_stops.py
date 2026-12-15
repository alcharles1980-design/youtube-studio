"""The repo check must fail on an engine STOP that nobody is waiting on (team-design finding 3). Run: python3 tests/test_machinery_engine_stops.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine_stops as es

fails = []
def check(name, cond):
    if not cond: fails.append(name)
    print(('ok   ' if cond else 'FAIL ') + name)

V = '2026-12-12-buffett-real-engine'
old_text = f"STOP  {V}: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** \"his words\": \"v5 opening\" (only Albert's own words tick an approval)\nWARN  something\n"
check('text: an approval ticked without his word is a fault even when the video has other questions waiting', len(es.faults(es.parse('', old_text), {V})) == 1)
check('text: reworded message with the folder not waiting is still a fault', len(es.faults(es.parse('', f'STOP  {V}: some other wording\n'), set())) == 1)
check('text: a STOP on a video that IS waiting on Albert (other cause) passes', es.faults(es.parse('', f'STOP  {V}: per-video brake reached\n'), {V}) == [])
check('text: a budget / work-in-progress STOP (no video) is the state of the work, not a fault', es.faults(es.parse('', 'STOP  3 videos in production, limit 2: finish one\n'), set()) == [])
J = lambda **kw: json.dumps({'brakes': [dict(level='STOP', code='approval-no-word', folder=V, message='reworded freely', waiting_on_albert=False, legacy_exception=False, **kw)]})
check('json: fault, found by the code, whatever the wording', len(es.faults(es.parse(J(), ''), set())) == 1)
check('json: waiting_on_albert true passes', es.faults(es.parse(J().replace('"waiting_on_albert": false', '"waiting_on_albert": true'), ''), set()) == [])
check('json: a visible legacy exception passes', es.faults(es.parse(J().replace('"legacy_exception": false', '"legacy_exception": true'), ''), set()) == [])
check('rewording the message does not change the result', len(es.faults(es.parse(J(), ''), set())) == len(es.faults(es.parse(J().replace('reworded freely', 'completely different words'), ''), set())) == 1)
check('bad json falls back to the text lines', len(es.faults(es.parse('not json', old_text), set())) == 1)
check('waiting() reads next --json', es.waiting(json.dumps({'waiting_on_albert': [[V, 'x']]})) == {V})
print('\n'.join(fails) if fails else 'engine stops: all passed'); sys.exit(1 if fails else 0)
