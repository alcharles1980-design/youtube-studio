"""Render gate for R17 videos (20 Dec 2026; PILOT_LESSONS 110 and 98): contract_check turns a pictures pack's 'PACE FAIL' into a FAIL, treats no pack or no PACE line as a FAIL, and runs
overlay_overlap (a stamp over another box FAILs); a video dated before 2026-12-17 is not touched. Run: python3 tests/test_render_gate_r17.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import contract_check as cc
fails = []
def expect(c, m):
    if not c: fails.append(m)
def run(v):
    out = []; cc.check_pace_overlap(v, lambda l, m: out.append((l, m))); return out
SPEC_OK = "SPEC = [dict(bg='paper', cam=(1,1,0,0), steps=[[{'k': 'stamp', 't': 'ONE', 'c': 'ink', 'x': 130, 'y': 300, 'r': 0}]])]\n"
SPEC_BAD = "SPEC = [dict(bg='paper', cam=(1,1,0,0), steps=[[{'k': 'stamp', 't': 'ONE', 'c': 'ink', 'x': 130, 'y': 300, 'r': 0}, {'k': 'stamp', 't': 'TWO', 'c': 'ink', 'x': 150, 'y': 310, 'r': 0}]])]\n"
def mk(d, name, spec):
    v = pathlib.Path(d) / 'content' / name; (v / 'visuals').mkdir(parents=True); (v / 'visuals/spec.py').write_text(spec); return v
def pack(d, name, video, map_lines):
    p = pathlib.Path(d) / 'WORK' / name; p.mkdir(parents=True); (p / 'frame_fill.txt').write_text(f'video: {video}\n'); (p / 'map.md').write_text('\n'.join(map_lines)); (p / 'cloud_pack.json').write_text('{}'); return p
with tempfile.TemporaryDirectory() as d:
    cc.WORK_DIR = pathlib.Path(d) / 'WORK'; cc.WORK_DIR.mkdir()
    new = mk(d, '2099-01-01-t', SPEC_OK); old = mk(d, '2026-12-14-t', SPEC_BAD)
    o = run(new); expect(any(l == 'FAIL' and m.startswith('PACE: no pictures pack') for l, m in o), f'no pack must FAIL: {o}')
    pack(d, 'pictures_a', '2099-01-01-t', ['# MAP', 'PACE FAIL (body, the page as filmed, 20.0 changes a minute, longest still stretch 9.0 s): 3 stretches over 5 s', 'INFO PASS'])
    o = run(new); expect(any(l == 'FAIL' and m.startswith('PACE (pictures_a)') for l, m in o), f'PACE FAIL must block: {o}')
    p = pack(d, 'pictures_b', '2099-01-01-t', ['# MAP', 'PACE PASS (body, the page as filmed, 35.0 changes a minute, longest still stretch 4.0 s): 0 stretches over 5 s'])
    import os, time; os.utime(p / 'map.md', (time.time() + 50,) * 2); os.utime(p / 'frame_fill.txt', (time.time() + 50,) * 2)    # the newest pack wins
    o = run(new); expect(any(l == 'PASS' and m.startswith('PACE (pictures_b)') for l, m in o) and not any(l == 'FAIL' for l, _ in o), f'newest pack PASS and clean stamps: {o}')
    pack(d, 'pictures_c', '2099-01-01-t', ['# MAP', 'no pace line here']); os.utime(d + '/WORK/pictures_c/frame_fill.txt', (time.time() + 99,) * 2)
    o = run(new); expect(any(l == 'FAIL' and 'no PACE line' in m for l, m in o), f'a pack with no PACE line must FAIL: {o}')
    bad = mk(d, '2099-01-02-u', SPEC_BAD); pack(d, 'pictures_d', '2099-01-02-u', ['# MAP', 'PACE PASS (x)'])
    o = run(bad); expect(any(l == 'FAIL' and m.startswith('OVERLAP') for l, m in o), f'overlapping stamps must FAIL: {o}')
    expect(run(old) == [], f'a video before 2026-12-17 is not touched: {run(old)}')
print('\n'.join(fails) if fails else 'render gate r17 test: all good'); sys.exit(1 if fails else 0)
