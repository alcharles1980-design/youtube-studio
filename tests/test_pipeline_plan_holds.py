"""Plan holds before the render (PILOT_LESSONS 71, P20; 16 Dec 2026): a picture held 8 s+ into a chapter break must FAIL from the
plan and the voice timings alone (no browser, no render); 5 s+ into a break WARNs; a `frac` reveal on the last line clears it;
a source line and a card re-drawn in place with the same words are not changes; contract_check --stage render prints HOLDS.
Video 2's 7:37 hold (9.4 s into Chapter 4) was found only after a 40-minute render. Run: python3 tests/test_pipeline_plan_holds.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import plan_holds
fails = []
def expect(c, m):
    if not c: fails.append(m)

CARD = {'k': 'card', 'big': 'A', 'x': 100, 'y': 100}
def fixture(last_steps, last_dur=10.0):
    """Chapter 1: a 3 s sentence with a card, then a sentence of last_dur with last_steps; Chapter 2 starts right after and runs
    another 60 s with a change every 3 s (so the end-card skip never hides the break)."""
    rows = [dict(p=0, s=0, t0=0.0, dur=5.0, text='hook')]                       # the hook paragraph (body clock starts at the next)
    rows += [dict(p=1, s=0, t0=10.0, dur=3.0, text='a'), dict(p=1, s=1, t0=13.0, dur=last_dur, text='b')]
    t = 13.0 + last_dur; rows += [dict(p=2, s=k, t0=t + 3 * k, dur=3.0, text=f'c{k}') for k in range(20)]
    spec = [dict(bg='x', chapter=(1, 'ONE'), steps=[[CARD], [{'k': 'stamp', 't': 'B', 'x': 9, 'y': 9}] + last_steps]),
            dict(bg='y', chapter=(2, 'TWO'), steps=[[{'k': 'stamp', 't': f'S{k}', 'x': 10 * k, 'y': 5}] for k in range(20)])]
    return spec, rows

def levels(spec, rows): return [(h['level'], h['span'], h['into_chapter']) for h in plan_holds.holds(spec, rows, 1)]

hs = levels(*fixture([]))
expect(('FAIL', 10.0, True) in hs, f'a 10 s picture into a chapter break did not FAIL: {hs}')
hs = levels(*fixture([], last_dur=5.5))
expect(('FAIL', 5.5, True) in hs, f'a 5.5 s hold into a break should FAIL (final_check marks HIGH at 5.0 s; the plan runs ~0.4 s off; 17 Dec 2026): {hs}')
hs = levels(*fixture([], last_dur=4.0))
expect(('WARN', 4.0, True) in hs and not any(l == 'FAIL' for l, _, _ in hs), f'a 4.0 s hold into a break should WARN, not FAIL: {hs}')
hs = levels(*fixture([{'k': 'stamp', 't': 'LAST WORDS', 'x': 500, 'y': 500, 'frac': 0.8}]))
expect(not any(i for _, _, i in hs), f'a frac 0.8 stamp on the last line should clear the break: {hs}')
hs = levels(*fixture([{'k': 'src', 't': 'Source: x', 'frac': 0.6}]))
expect(('FAIL', 10.0, True) in hs, f'a source line is not a new picture, the hold should still FAIL: {hs}')
hs = levels(*fixture([dict(CARD, kick='NEW KICKER', frac=0.5)]))
expect(('FAIL', 10.0, True) in hs, f'a card re-drawn in place with the same words is not a change (video 2, 7:37): {hs}')
hs = levels(*fixture([dict(CARD, big='B', frac=0.6)]))
expect(not any(l == 'FAIL' for l, _, _ in hs) and ('WARN', 4.0, True) in hs, f'a card with new words in the same place is a change (10 s cut to 4 s): {hs}')
# inside a chapter: 9 s and 6 s WARN (the body still limit is 5 s since 20 Dec 2026, Albert 04:46 ET)
spec, rows = fixture([{'k': 'stamp', 't': 'END', 'x': 1, 'y': 1, 'frac': 0.9}], last_dur=10.0)
hs = levels(spec, rows)
expect(('WARN', 9.0, False) in hs, f'a 9 s hold inside a chapter should WARN: {hs}')
spec, rows = fixture([{'k': 'stamp', 't': 'END', 'x': 1, 'y': 1, 'frac': 0.6}], last_dur=10.0)
hs = levels(spec, rows)
expect(('WARN', 6.0, False) in hs, f'a 6 s hold inside a chapter should WARN (limit 5 s): {hs}')

# through the folder and contract_check's render stage
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d); (v / 'visuals').mkdir(); (v / 'voice').mkdir()
    spec, rows = fixture([])
    (v / 'visuals/spec.py').write_text(f'HOOK_PARAGRAPHS = 1\nSPEC = {spec!r}\n')
    (v / 'voice/sentences.json').write_text(json.dumps(rows)); (v / 'voice/hook_durs.json').write_text(json.dumps(dict(durs=[20.0])))
    hs, note = plan_holds.from_folder(v)
    expect(note is None and hs and hs[0]['level'] == 'FAIL' and hs[0]['t0'] == 23.0 and hs[0]['span'] == 10.0, f'from_folder: hook time not added or no FAIL: {hs} {note}')
    import contract_check, inspect
    expect('check_plan_holds(v, add)' in inspect.getsource(contract_check.main), 'contract_check main() does not run check_plan_holds at the render stage')
    out = []; contract_check.check_plan_holds(v, lambda l, m: out.append((l, m)))
    expect(any(l == 'FAIL' and m.startswith('HOLDS:') and 'into the chapter break' in m for l, m in out), f'contract_check HOLDS did not FAIL: {out}')
    import subprocess
    p = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/plan_holds.py'), str(v)], capture_output=True, text=True, timeout=60)
    expect(p.returncode == 1 and 'FAIL' in p.stdout, f'plan_holds.py CLI should exit 1 on a FAIL:\n{p.stdout}{p.stderr}')
    (v / 'visuals/spec.py').unlink()
    out = []; contract_check.check_plan_holds(v, lambda l, m: out.append((l, m)))
    expect(out and out[0][0] == 'WARN' and 'no visuals/spec.py' in out[0][1], f'no plan yet should be a WARN note: {out}')
print('\n'.join(fails) if fails else 'plan holds test: all good'); sys.exit(1 if fails else 0)
