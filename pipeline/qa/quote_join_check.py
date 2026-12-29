#!/usr/bin/env python3
"""Every quote and every join of a finished directed narration, heard again (29 Dec 2026: the v6 round did this with a hand-written script that had to be told the sample rate
and the new passages; here the rate comes from the file and every join is heard). Whisper medium.en on the CPU, no prompt.
  quotes: each sentence whose tone in the direction file starts 'the quote'.   joins: the last sentence of each passage with the first of the next.
A line under 1.00 is a 'listen to this', not an automatic fail.
usage: python3 pipeline/qa/quote_join_check.py NARRATION.wav sentences.json DIRECTION.json --out report.md"""
import argparse, difflib, hashlib, json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'voice'))
MODEL = 'medium.en'
SAME = .985      # at or above this the words are the script's: only the score is printed


def placed(sentences):
    """rows with a, b = their place in the narration (sentences.json: the body's times start again at 0 after the hook)"""
    base = end = 0.0; out = []
    for r in sentences:
        if base + r['t0'] < end - .05: base = end
        end = base + r['t0'] + r['dur']; out.append(dict(r, a=base + r['t0'], b=end))
    return out


def targets(sentences, direction):
    """-> (quotes, joins): [(time, label, start s, end s, script words)]"""
    rows = placed(sentences); quotes, joins = [], []
    for r in rows:
        if direction['paragraphs'][r['p']]['sentences'][r['s']]['tone'].startswith('the quote'):
            quotes.append((r['a'], '', r['a'] - .15, r['b'], r['say']))
    for prev, nxt in zip(rows, rows[1:]):
        if prev['passage'] != nxt['passage']: joins.append((nxt['a'], f"{prev['passage']} -> {nxt['passage']}", prev['a'], nxt['b'], prev['say'] + ' ' + nxt['say']))
    return quotes, joins


def report(sentences, direction, hear, toks):
    """hear(start s, end s) -> the words heard. -> the report's lines (after the stamp)"""
    quotes, joins = targets(sentences, direction)
    if not joins: raise SystemExit('QUOTE/JOIN CHECK: no join found, so nothing was measured')
    out = []
    for title, rows in (('quotes', quotes), ('joins', joins)):
        lines, low = [], 0
        for t, label, a, b, script in rows:
            h = hear(a, b); acc = difflib.SequenceMatcher(None, toks(script), toks(h), autojunk=False).ratio()
            line = f"{int(t // 60)}:{t % 60:04.1f} {label}{' ' if label else ''}{acc:.2f}"
            if title == 'quotes' or acc <= SAME: line += f'\n  script: {script}\n  heard:  {h}'
            low += acc <= SAME; lines.append(line)
        out += [f'## {title}: {low} of {len(rows)} under 1.00', *lines]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('audio'); ap.add_argument('sentences'); ap.add_argument('direction'); ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly
    from faster_whisper import WhisperModel
    import directed
    x, sr = sf.read(a.audio, dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    x = resample_poly(x, 16000, sr).astype(np.float32)
    m = WhisperModel(MODEL, device='cpu', compute_type='int8')
    def hear(t0, t1):
        s, _ = m.transcribe(x[int(max(0, t0) * 16000):int(t1 * 16000)], language='en', beam_size=5, condition_on_previous_text=False)
        return ''.join(q.text for q in s).strip()
    lines = report(json.load(open(a.sentences)), json.load(open(a.direction)), hear, directed.toks)
    stamp = f"Stamp: sound {os.path.basename(a.audio)} sha256 {hashlib.sha256(open(a.audio, 'rb').read()).hexdigest()}; model {MODEL}"
    text = '\n'.join([f'# Quotes and joins ({MODEL})', stamp, *lines])
    print(text); pathlib.Path(a.out).write_text(text + '\n')
    return 0


if __name__ == '__main__': sys.exit(main())
