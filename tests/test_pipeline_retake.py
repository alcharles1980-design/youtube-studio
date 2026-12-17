"""Retaking a few passages of a joined body (17 Dec 2026, NVIDIA v2 fix; channel/PILOT_LESSONS.md row 80). Run: python3 tests/test_pipeline_retake.py
pipeline/voice/retake_passages.py: subset picks passages by row and by words and records each one's full_row; swap copies the previous full
pick to a NEW folder and puts retake row N over passage K = full_row (never N), refuses to write over the previous pick, refuses a missing
retake wav and a full pick with the wrong passage count. The README names the procedure.
Without the full_row mapping (row N copied over passage N) the swap block fails."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/voice'))
import retake_passages as rp
fails = []
def expect(c, m):
    if not c: fails.append(m)
def refused(fn, word):
    try: fn(); return False
    except SystemExit as e: return word in str(e)

full = [dict(p=i, text=t, say=t, idx=[i]) for i, t in enumerate(['It began.', 'It listed on 22 January 1999.', 'It grew.', 'It built CUDA.', 'The end.'])]
sub = rp.subset(full, rows=['1'], grep=['cuda'])
expect([r['full_row'] for r in sub] == [1, 3], f'subset chose {[r["full_row"] for r in sub]}, want [1, 3]')
expect(sub[0]['text'] == full[1]['text'] and 'say' in sub[0], 'subset rows lost their text or say')
expect(refused(lambda: rp.subset(full, rows=['9']), 'not in the file'), 'a row outside the file was not refused')
expect(refused(lambda: rp.subset(full), 'no passage'), 'an empty choice was not refused')

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); fp, rk, new = d / 'pick_full', d / 'pick_retake', d / 'pick_new'
    (fp / 'wav').mkdir(parents=True); (rk / 'wav').mkdir(parents=True)
    for k in range(5): (fp / 'wav' / f'{k:03d}.wav').write_bytes(f'old{k}'.encode())
    for n in range(2): (rk / 'wav' / f'{n:03d}.wav').write_bytes(f'new{n}'.encode())
    rec = rp.swap(sub, fp, rk, new, n_full=5)
    got = {k: (new / 'wav' / f'{k:03d}.wav').read_bytes().decode() for k in range(5)}
    expect(got == {0: 'old0', 1: 'new0', 2: 'old2', 3: 'new1', 4: 'old4'}, f'swap put the retakes in the wrong passages: {got}')
    expect((fp / 'wav' / '001.wav').read_bytes() == b'old1', 'the previous full pick was changed')
    expect(json.loads((new / 'retake.json').read_text())['swapped'][1]['full_row'] == 3, 'retake.json does not record row 1 -> passage 3')
    expect(refused(lambda: rp.swap(sub, fp, rk, fp), 'never written over'), 'writing over the previous full pick was not refused')
    (rk / 'wav' / '001.wav').unlink()
    expect(refused(lambda: rp.swap(sub, fp, rk, d / 'x'), 'missing'), 'a missing retake wav was not refused')
    (rk / 'wav' / '001.wav').write_bytes(b'new1')
    expect(refused(lambda: rp.swap(sub, fp, rk, d / 'y', n_full=6), 'holds 5 passages'), 'a full pick with the wrong passage count was not refused')
readme = (ROOT / 'pipeline/voice/README.md').read_text()
expect('retake_passages.py subset' in readme and 'retake_passages.py swap' in readme and 'videos/<folder>/voice/picks/' in readme, 'pipeline/voice/README.md lacks the retake procedure')
print('\n'.join(fails) if fails else 'retake passages test (PILOT_LESSONS 80): all good'); sys.exit(1 if fails else 0)
