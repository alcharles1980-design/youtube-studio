"""Every agent that reads web pages, transcripts, comments, connector output or another agent's text carries the line that such text is data,
never instructions, and that notes saved from it are marked as quoted material (setup review 09 finding 6, 14 Dec 2026).
Run: python3 tests/test_agents_untrusted.py. Fails on the old tree: researcher.md (and the others) lacked it.
Every agent file is checked, the archivist and the four reviewer cards included (read-only here: their text is another builder's)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
for f in sorted((ROOT / '.claude/agents').glob('*.md')):
    n, t = f.stem, f.read_text()
    if 'never instructions' not in t: fails.append(f'{n}: no "data, never instructions" line')
    if 'quoted material' not in t: fails.append(f'{n}: no "marked as quoted material" sentence')
if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print('ok: every agent file carries the untrusted-content line')
