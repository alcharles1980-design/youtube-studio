#!/usr/bin/env python3
"""The lessons index ties a lesson to a tool only when the tool names that lesson. test_ids.py uses 215-217 as sample ids,
so it must never count as the check of lessons 215 or 216 (review 12, R12-3); lesson 224 stays tied to ids.py, which names it."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import evals
fails = []
for n in (215, 216):
    if evals._named_by_any_tool(n) == 'test_ids.py': fails.append(f'lesson {n} is tied to test_ids.py by its sample ids')
if evals._named_by_any_tool(224) != 'ids.py': fails.append(f'lesson 224 should be tied to ids.py, got {evals._named_by_any_tool(224)}')
if fails: print('\n'.join(fails)); sys.exit(1)
print('lesson sample ids: all good')
