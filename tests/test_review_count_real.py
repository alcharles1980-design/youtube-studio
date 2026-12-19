"""scripts/review.py count_real (19 Dec 2026): the number of REAL findings logged for a saved review. The brief asks for a line "REAL: N"; when the
report has it, that number wins (on 18-19 Dec the guess from list lines logged 4/0/2 where the reports said 3/2/0). Without it, the old reading stays."""
import importlib.util, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
sp = importlib.util.spec_from_file_location('review', ROOT / 'scripts/review.py'); rv = importlib.util.module_from_spec(sp); sp.loader.exec_module(rv)
fails = []
for text, want, why in (
    ('## Findings\n1. REAL: a number is wrong\n2. cosmetic: REAL estate on screen\n3. safe-but-noted: x\nFindings: 3\nREAL: 1\n', 1, 'the REAL: N line wins over list lines that mention REAL'),
    ('# Review\n**REAL: 0**\n1. cosmetic only\nFindings: 1\n', 0, 'REAL: 0 in bold is read as 0'),
    ('REAL: 2\n...\nREAL: 3\n', 3, 'the last REAL: N line wins (a corrected count is appended)'),
    ('## REAL (2)\n1. a\n2. b\n', 2, 'an old report with "REAL (2)" in its head is still read'),
    ('# x\n- REAL one\n- REAL two\n- cosmetic three\n', 2, 'with no count line, REAL list lines are counted as before'),
    ('1. REAL: 2024 revenue is wrong on the chart\nFindings: 1\nREAL: 1\n', 1, 'a finding that starts "REAL: 2024 ..." is not a count of 2024'),
):
    got = rv.count_real(text)
    if got != want: fails.append(f'{why}: got {got}, want {want}')
if fails: print('count_real test fails:'); [print('  ' + f) for f in fails]; sys.exit(1)
print('count_real test: all good')
