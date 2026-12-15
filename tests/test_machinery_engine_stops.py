"""The repo check must fail on an engine STOP that nobody is waiting on, and on an engine that fails or prints something else
(contract C1; team-design finding 3). The engine of builder A2 may not have landed, so every case here is a JSON fixture written to the
contract, not a run of the live engine. Run: python3 tests/test_machinery_engine_stops.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import engine_stops as es

fails = []
def check(name, cond):
    if not cond: fails.append(name)
    print(('ok   ' if cond else 'FAIL ') + name)

V = '2026-12-12-fixture-video'
def item(level='STOP', listed=False, **kw):
    d = dict(level=level, code='approval-no-word', video=V, box='- [x] opening approved', message='plain words', listed=listed, ask='pilot-opening-words' if listed else '')
    d.update(kw); return d
def doc(items, exit_code=None, **kw):
    stops = [i for i in items if i['level'] == 'STOP']
    ec = exit_code if exit_code is not None else (0 if not stops else 3 if all(i['listed'] for i in stops) else 1)
    d = dict(exit_code=ec, stop=len(stops), warn=len(items) - len(stops), items=items); d.update(kw); return json.dumps(d), ec

out, ec = doc([item('WARN', code='slow', video='')])
check('a clean run (exit 0, only a WARN) passes', es.faults(ec, out) == [] and ec == 0)
out, ec = doc([item(listed=True)])
check('one STOP that is listed (exit 3) passes', es.faults(ec, out) == [] and ec == 3)
out, ec = doc([item(listed=False)])
f = es.faults(ec, out)
check('one STOP that is NOT listed (exit 1) fails and names its code and video', ec == 1 and len(f) == 2 and 'approval-no-word' in f[0] and V in f[0])
out, ec = doc([item(listed=True), item(listed=False, video='2026-12-13-other')])
check('a listed STOP does not hide an unlisted one on another video', len(es.faults(ec, out)) == 2 and '2026-12-13-other' in es.faults(ec, out)[0])
check('the engine exiting 2 fails with its stderr reason', 'file it could not read' in es.faults(2, '', 'file it could not read')[0])
check('the engine exiting 2 fails even with valid-looking JSON', es.faults(2, doc([])[0], 'boom') != [])
check('text lines (the old format) fail: no fallback to message text', es.faults(1, 'STOP  2026-12-12-x: approval ticked\n', '') != [] and 'not the JSON' in es.faults(1, 'STOP  x\n')[0])
check('empty output fails', es.faults(0, '', '') != [])
check('a Python traceback on stdout fails', es.faults(0, 'Traceback (most recent call last):', '') != [])
check('JSON missing the items list fails', es.faults(0, json.dumps({'exit_code': 0, 'stop': 0, 'warn': 0}), '') != [])
check('an item missing a field (listed) fails', es.faults(0, json.dumps({'exit_code': 0, 'stop': 0, 'warn': 1, 'items': [{k: v for k, v in item('WARN').items() if k != 'listed'}]}), '') != [])
check('the old field names (brakes / folder / waiting_on_albert) fail', es.faults(0, json.dumps({'brakes': []}), '') != [])
out, ec = doc([item(listed=True)])
check('exit code and JSON exit_code that disagree fail', es.faults(0, out) != [])
out, ec = doc([item(listed=False)], exit_code=3)
check('exit 3 with an unlisted STOP in the JSON fails', es.faults(3, out) != [])
out, ec = doc([item(listed=True)], exit_code=0)
check('exit 0 with a STOP in the JSON fails', es.faults(0, out) != [])
check('an exit code outside the contract fails', es.faults(4, json.dumps({'exit_code': 4, 'stop': 0, 'warn': 0, 'items': []})) != [])
out, ec = doc([item(listed=False, message='completely different words')])
check('rewording the message changes nothing', len(es.faults(ec, out)) == len(es.faults(ec, doc([item(listed=False)])[0])) == 2)

# the repo check really calls it this way and nothing else
src = (pathlib.Path(__file__).resolve().parent / 'check_repo.py').read_text()
check('check_repo.py runs `engine.py check --json` and passes the exit code to engine_stops', "'check', '--json'" in src and 'engine_stops.faults(' in src)
check('check_repo.py never calls `engine.py next --json`', "'next'" not in src.split('engine_stops')[1].split('# The publish guard')[0])

print('\n'.join(fails) if fails else 'engine stops: all passed'); sys.exit(1 if fails else 0)
