#!/usr/bin/env python3
"""legibility.measure starts Chromium, so it takes the heavy lock before the browser (Q12; review 9, R9-1: it came in from main without one)."""
import ast, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
src = (ROOT / 'pipeline/qa/legibility.py').read_text()
fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == 'measure')
body = ast.get_source_segment(src, fn)
lock, browser = body.find("heavylock.acquire('legibility')"), body.find('chromium.launch(')
if lock < 0 or browser < 0 or lock > browser:
    print('FAIL: legibility.measure must take the heavy lock before chromium.launch'); sys.exit(1)
print('legibility lock: all good')
