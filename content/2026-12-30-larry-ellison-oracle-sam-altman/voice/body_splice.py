#!/usr/bin/env python3
"""Keep every other passage of an assembled body byte-identical when ONE passage was remade (2 Jan 2027, passage 46).
Run after body_assemble.py with the OLD assembled voice files in OLD_DIR. The fresh assembly gives the remade passage; from the start of the next take on,
the old body.wav samples are put back, so the pause grid of a re-assembly cannot move any later sound by a few milliseconds.
  python3 content/<video>/voice/body_splice.py OLD_DIR [--passage 46]      rewrites body.wav, narration.wav, the sentence, word and join files."""
import json, pathlib, sys
import numpy as np, soundfile as sf
V = pathlib.Path(__file__).resolve().parent; B = pathlib.Path(sys.argv[1]); K = int(sys.argv[sys.argv.index('--passage') + 1]) if '--passage' in sys.argv else 46
load = lambda p: json.loads(p.read_text())
old, sr = sf.read(B / 'body.wav', dtype='int16'); new, _ = sf.read(V / 'body.wav', dtype='int16')
ro, rn = load(B / 'body_sentences.json'), load(V / 'body_sentences.json')
nxt = next(r for r in ro if r['passage'] > K)['t0']
# the lag of the next take in the fresh file against the old one
s, n = int((nxt + 1.0) * sr), sr; x = old[s:s + n].astype(float); guess = len(new) - len(old); w = int(.1 * sr)
y = new[s + guess - w:s + guess + w + n].astype(float)
size = 1 << int(np.ceil(np.log2(len(y) + n)))
c = np.fft.irfft(np.fft.rfft(y, size) * np.conj(np.fft.rfft(x, size)), size)[:2 * w + 1]
e = np.convolve(y * y, np.ones(n), 'valid')[:2 * w + 1]
score = c / np.sqrt(e * np.dot(x, x) + 1e-9); k = int(np.argmax(score)); lag = guess - w + k
assert score[k] > .999, f'the next take was not found again ({score[k]:.4f})'
# cut in the quietest 20 ms of the pause before it
h = int(.02 * sr); spots = range(int((nxt - .4) * sr), int((nxt + .05) * sr), h // 4)
cut = min(spots, key=lambda i: float(np.mean(old[i:i + h].astype(float) ** 2))) + h // 2
body = np.concatenate([new[:cut + lag], old[cut:]]); d = lag / sr
sf.write(V / 'body.wav', body, sr, subtype='PCM_16')
rows = [r for r in rn if r['passage'] <= K] + [dict(r, t0=round(r['t0'] + d, 3)) for r in ro if r['passage'] > K]
i = next(i for i, r in enumerate(rows) if r['passage'] > K); rows[i - 1]['dur'] = round(rows[i]['t0'] - rows[i - 1]['t0'], 3)
hook, _ = sf.read(V / 'hook.wav', dtype='int16'); H = len(hook) / sr
sf.write(V / 'narration.wav', np.concatenate([hook, body]), sr, subtype='PCM_16')
(V / 'body_sentences.json').write_text(json.dumps(rows, indent=0, ensure_ascii=False))
(V / 'sentences.json').write_text(json.dumps(load(V / 'hook_sentences.json') + rows, indent=0, ensure_ascii=False))
W, Wo = load(V / 'narration_words.json'), load(B / 'narration_words.json')
W['words'] = [w for w in W['words'] if w[3] <= K] + [[w[0], round(w[1] + d, 3), round(w[2] + d, 3), w[3]] for w in Wo['words'] if w[3] > K]
(V / 'narration_words.json').write_text(json.dumps(W, ensure_ascii=False))
(V / 'body_joins.json').write_text(json.dumps([dict(sentence=n + 1, boundary_t=round(r['t0'] + r['dur'], 3), how='raw takes joined') for n, r in enumerate(rows)], indent=1))
m = min(cut, int(next(r for r in ro if r['passage'] == K)['t0'] * sr))
print(f'spliced: {len(old) / sr:.3f} -> {len(body) / sr:.3f} s, later times {d:+.3f} s; identical before {m / sr:.3f} s: {np.array_equal(old[:m], body[:m])}; '
      f'identical after old {cut / sr:.3f} s: {np.array_equal(old[cut:], body[cut + lag:])}; take match {score[k]:.5f}')
