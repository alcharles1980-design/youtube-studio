"""pipeline/qa/outline_check.py, and precheck --stage outline. Run: python3 tests/test_outline_check.py"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent

GOOD = '''# Story outline (c1-c2)
## Promise and question
- Package promise: how the purple cable from Credo reached Musk's racks (c1).
## Opening
| Time | Beat |
|---|---|
| 0:05 | **PLANT.** A purple copper cable lying on the floor (c1) |
## Chapters
| # | Chapter | Turn (from -> to) | Figures |
|---|---|---|---|
| 1 | **Racks** (spring 2024) · 1:45-4:46 · 470 | Brennan's light links drop -> copper reaches | 18 racks (c1) |
| 2 | **Sum** | Brennan: one buyer -> two | 85 percent (c2, OURS) |
## The person the story is told through
- Lead person (in `metadata.json` "lead"): Bill Brennan
| Turning point (chapter) | What was decided | Their quote (claims row) and its date |
|---|---|---|
| The ask (1) | A longer cable | c1: release, 10 Oct 2024, WRITTEN |
## Ending
1. Callback: the purple cable on the floor again, the racks of Musk and Credo behind it.
'''
ROWS = '''claims:
- {id: c1, kind: primary, fact: a cable, quote: the stable platform we need}
- {id: c2, kind: own, fact: OUR SUM}
'''


def run(outline, stage=False):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2026-12-30-x'; v.mkdir(); (v / 'outline.md').write_text(outline); (v / 'claims.yaml').write_text(ROWS)
        (v / 'metadata.json').write_text(json.dumps(dict(lead='Bill Brennan')))
        cmd = [str(ROOT / 'scripts/precheck.py'), str(v), '--stage', 'outline'] if stage else [str(ROOT / 'pipeline/qa/outline_check.py'), str(v)]
        r = subprocess.run([sys.executable, *cmd], capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout + r.stderr


def test_a_good_outline_passes_both_ways():
    for stage in (False, True):
        code, out = run(GOOD, stage); assert code == 0 and '0 FAIL' in out, out


def test_each_fault_is_named():
    for old, new, want in [
            ('18 racks (c1)', '18 racks', 'FIGURES'), ('18 racks (c1)', '18 racks (c9)', 'cites c9'),
            ('85 percent (c2, OURS)', '85 percent (c2)', 'OURS'), ('one buyer -> two', 'one buyer and two', 'no turn'),
            ("Brennan's light links", 'His light links', 'never names Bill Brennan'), ('purple cable on the floor again', 'end card again', 'PLANT'),
            ('**PLANT.** A', 'A', 'PLANT'), ('how the purple cable from Credo reached Musk\'s racks', 'why banks lend money to farmers', 'PROMISE'),
            ('| A longer cable |', '| |', 'empty cell'), ('c1: release, 10 Oct 2024, WRITTEN', 'c1: release', 'recording status'),
            ('c1: release, 10 Oct 2024, WRITTEN', 'a release, WRITTEN', 'no quote row'), ('c1: release, 10 Oct 2024, WRITTEN', 'c2, WRITTEN', 'no quote in the ledger'),
            ('Lead person (in `metadata.json` "lead"): Bill Brennan', 'Lead person: Someone Else', 'metadata.json'),
            ('## Ending', '- next: TBD\n## Ending', 'LEFT-IN'), ('## Ending', '- title: <title>\n## Ending', 'LEFT-IN')]:
        assert old in GOOD, old
        code, out = run(GOOD.replace(old, new)); assert code == 1 and want in out, (old, new, out)


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok  ', n)
