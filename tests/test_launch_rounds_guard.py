"""pipeline/voice/launch_job.py stage_problem: a gate-4 review kind at its round limit without Albert's decision refuses a body voice job,
even with every gate-4 box ticked (19 Dec 2026, the SpaceX viewer test's 7th round). Run: python3 tests/test_launch_rounds_guard.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/voice'), str(ROOT / 'scripts')]
import engine, launch_job
fails = []
def expect(c, m):
    if not c: fails.append(m)
page = """# status
## 4. Script cold review (gate 4)
- [x] Fresh agent cold review done
## 4b. Opening
- [x] Albert approved the opening **Albert (18 Dec 2026):** "yes"
"""
# Albert, 18 Dec 2026 20:12 ET: "Change the rule you can do 7 rounds without my go ahead automatically" (channel/RULES.md; INBOX i116, before it 5: i091). Only a later word of his moves it.
expect(engine.round_limit() == 7, f'the scored review rounds that run without asking him are {engine.round_limit()}, not the 7 he set')
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / '2099-01-01-test'; v.mkdir(); sp = v / 'status.md'; sp.write_text(page)
    real = engine.gate_decision
    try:
        engine.gate_decision = lambda folder, sec, new_round=False: dict(blocked=['viewer'])
        r = launch_job.stage_problem(sp, hook_only=False)
        expect(r and 'round limit' in r and 'viewer' in r, f'a blocked rounds rule did not refuse: {r!r}')
        engine.gate_decision = lambda folder, sec, new_round=False: dict(blocked=[])
        r = launch_job.stage_problem(sp, hook_only=False)
        expect(r is None or 'opening' in r, f'an unblocked rounds rule refused: {r!r}')
        def boom(folder, sec, new_round=False): raise ValueError('broken log')
        engine.gate_decision = boom
        r = launch_job.stage_problem(sp, hook_only=False)
        expect(r and 'could not be read' in r, f'an unreadable rounds rule did not refuse: {r!r}')
    finally:
        engine.gate_decision = real
print('\n'.join(fails) if fails else 'launch rounds guard test: all good'); sys.exit(1 if fails else 0)
