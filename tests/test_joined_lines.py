"""contract_check check_joined_lines (19 Dec 2026): a joined-passage file (each passage names the voice/lines.json rows it joins, `idx`) passes the LINES
check only when it covers a whole part of the video (the hook, the body, or both) in order and each passage says exactly its rows. Built on the NVIDIA
video's files: its lines.json, joined into one passage per paragraph. A file missing the body's last passages, one that skips or repeats a row, and one
whose passage text differs from its rows all FAIL; a retake subset (every passage with full_row) is a WARN, as before."""
import json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import contract_check as cc
fails = []
def ok(c, m):
    if not c: fails.append(m)
d = pathlib.Path(tempfile.mkdtemp()) / 'x'; (d / 'voice').mkdir(parents=True); (d / 'visuals').mkdir()
for f in ('script.md', 'claims.yaml'): shutil.copy(SRC / f, d / f)
shutil.copy(SRC / 'voice/lines.json', d / 'voice/lines.json'); shutil.copy(SRC / 'visuals/spec.py', d / 'visuals/spec.py')
(d / 'research/data').mkdir(parents=True); shutil.copy(SRC / 'research/data/edgar_NVDA.csv', d / 'research/data/edgar_NVDA.csv')
full = json.load(open(d / 'voice/lines.json'))
sys.path.insert(0, str(ROOT / 'pipeline/voice')); from hookcount import hook_count
H = hook_count(d, rows=full); fb = next(i for i, r in enumerate(full) if r['p'] >= H)
def joined(lo, hi):
    out, cur = [], []
    for i in range(lo, hi + 1):
        cur.append(i)
        if i == hi or full[i + 1]['p'] != full[i]['p']:
            out.append(dict(idx=cur, text=' '.join(full[k]['text'] for k in cur), say=' '.join(full[k].get('say', full[k]['text']) for k in cur))); cur = []
    return out
spoken, _, raw = cc.read_script(d / 'script.md')
def run(rows):
    f = d / 'voice/j.json'; f.write_text(json.dumps(rows)); cc.LINES_FILE = str(f); got = []
    try: cc.check_lines(d, spoken, lambda l, m: got.append((l, m)))
    finally: cc.LINES_FILE = None
    return got
body = joined(fb, len(full) - 1)
g = run(body); ok(any(l == 'PASS' and 'the body' in m for l, m in g), f'the whole body joined must pass: {g}')
g = run(joined(0, fb - 1)); ok(any(l == 'PASS' and 'the hook' in m for l, m in g), f'the whole hook joined must pass: {g}')
g = run(body[:-3]); ok(any(l == 'FAIL' and 'not a whole part' in m for l, m in g), f'a body missing its last passages must FAIL (it would be paid for): {g}')
skip = [dict(p, idx=p['idx'][1:]) if k == 2 and len(p['idx']) > 1 else p for k, p in enumerate(body)]
if skip != body: g = run(skip); ok(any(l == 'FAIL' for l, m in g), f'a skipped row must FAIL: {g}')
wrong = [dict(p, text=p['text'] + ' extra') if k == 4 else p for k, p in enumerate(body)]
g = run(wrong); ok(any(l == 'FAIL' and 'do not say exactly' in m for l, m in g), f'a passage that does not say its rows must FAIL: {g}')
g = run([dict(p, full_row=1) for p in body[:3]]); ok(any(l == 'WARN' and 'retake subset' in m for l, m in g), f'a retake subset stays a WARN: {g}')
if fails: print('joined lines test fails:'); [print('  ' + f[:300]) for f in fails]; sys.exit(1)
print('joined lines test: all good')
