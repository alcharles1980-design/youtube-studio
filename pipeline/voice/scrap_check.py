#!/usr/bin/env python3
"""Scraps of voice at the head or tail of a take, and words cut off (28 Dec 2026; rule V18).

Albert, on v5: "at the very start of the video it starts off with like sounds of text a voice being cut off or spoken word being cut off, and
then starts", and the same between sentences. The voice engine leaves a scrap of voice (or a breath) in the first 0.02 to 0.45 s of some takes,
then a silence, then the first word; takes were joined whole. A transcript counted the scrap as the word "In", so listen-back passed. Here the
words are FORCED onto the sound (the text is known; a small letter-by-letter model says where it starts and ends) and whatever sounds apart from
them is a scrap.

  python3 pipeline/voice/scrap_check.py NARRATION.wav sentences.json [--out report.md]      exit 1 when anything is found
      (sentences.json: every sentence with passage, t0, dur, say; the body's times may start again at 0, as directed.py writes them)

find() lists, trim() cuts (only what stands apart from the words; 8 ms fade at the cut; nothing else in the sound changes), check() runs find()
on every take of a finished narration. A CLIPPED word (the sound starts or stops at full level) cannot be trimmed away: take another take.
It does not judge sounds in the MIDDLE of a take (breaths between phrases, the releases of t, k and s)."""
import hashlib, json, pathlib, re, sys
import numpy as np

THR = -45          # dB under the take's loud level: below this is silence
AUDIBLE = -40      # an island that never gets above this is not heard
FULL = -18         # a take whose first or last 5 ms is this loud was cut
LATE = 0.45        # s after the last word: nothing that starts here belongs to it
MODEL = 'Xenova/wav2vec2-base-960h'      # letters every 20 ms; onnxruntime, on the CPU
MIN_SCORE = .85    # mean chance of the letters on their best frames: right words 0.96-1.00 on 168 real takes (v5, v6), other words 0.77 at most
_session = None


class WrongWords(SystemExit):
    """The sound does not say the words it was given."""


def envelope(a, sr):
    """Level every 5 ms, in dB against the loud level."""
    n = int(.005 * sr); m = len(a) // n
    e = 20 * np.log10(np.sqrt(np.mean(a[:m * n].reshape(m, n) ** 2, 1)) + 1e-9)
    return e - np.percentile(e, 95), n


def islands(e):
    """(first frame, end frame) of every audible stretch; a dip of 10 ms or less does not split one."""
    out, i, m = [], 0, len(e)
    while i < m:
        if e[i] <= THR: i += 1; continue
        j = i
        while j < m and (e[j:j + 3] > THR).any(): j += 1
        while e[j - 1] <= THR: j -= 1
        if e[i:j].max() > AUDIBLE: out.append((i, j))
        i = j
    return out


def find(a, sr, first, last):
    """first, last: where the first word starts and the last word ends (s, from the aligner). -> [{kind, t0, t1, peak}]."""
    e, _ = envelope(a, sr)
    out, I = [], islands(e)
    def add(kind, i, j): out.append(dict(kind=kind, t0=round(i * .005, 3), t1=round(j * .005, 3), peak=round(float(e[i:j].max()))))
    for n, (i, j) in enumerate(I):
        head = j * .005 <= first - .03
        if head: add('head', i, j); continue
        end = float(e[j - 1])
        detached = n > 0 and i * .005 >= last - .02
        dead = j + 1 < len(e) and end >= max(-45, e[i:j].max() - 12) and e[j + 1] < end - 18      # no decay: it stops dead at its own height
        if detached and (i * .005 >= last + LATE or ((j - i) * .005 <= .3 and (dead or end >= max(-42, e[i:j].max() - 6)))): add('tail', i, j)
        elif n == len(I) - 1 and end > FULL: add('clipped-tail', i, j)
    if len(e) > 2 and e[0] > FULL and not (out and out[0]['kind'] == 'head' and out[0]['t0'] == 0): add('clipped-head', 0, 2)
    return out


def trim(a, sr, first, last):
    """-> (audio without the scraps, samples cut at the head, samples cut at the tail). The words keep every sample from their onset."""
    found = find(a, sr, first, last)
    heads = [f for f in found if f['kind'] == 'head']; tails = [f for f in found if f['kind'] == 'tail']
    if not heads and not tails: return a, 0, 0
    e, _ = envelope(a, sr); I = islands(e)
    h, end = 0, len(a)
    if heads:
        junk = max(f['t1'] for f in heads)
        onset = min([i * .005 for i, _ in I if i * .005 >= junk - 1e-6], default=first)
        h = int(min(max(junk + .005, onset - .03), max(first - .03, 0)) * sr)      # never past the aligner's first word: a soft consonant
    if tails:
        junk = min(f['t0'] for f in tails)
        before = max([j * .005 for _, j in I if j * .005 <= junk + 1e-6], default=last)
        end = min(int(max(before + .005, junk - .03, last + .03) * sr), len(a))
    y = a[h:end].copy(); f = min(int(.008 * sr), len(y))
    ramp = np.linspace(0, 1, f, dtype=y.dtype)
    if h: y[:f] *= ramp
    if end < len(a): y[-f:] *= ramp[::-1]
    return y, h, len(a) - end


# ---------------- where the words are ----------------
def spoken(text):
    """The letters the model knows: capitals and the apostrophe; figures written out."""
    if re.search(r'\d', text):
        from num2words import num2words
        text = re.sub(r'\d+(\.\d+)?', lambda m: ' ' + num2words(float(m.group(0)) if m.group(1) else int(m.group(0))) + ' ', text.replace(',', ''))
    return re.findall(r"[A-Z']+", text.upper().replace('-', ' '))


def emissions(a, sr):
    """Log probability of every letter every 20 ms (0.1 s of silence added at both ends)."""
    global _session
    from scipy.signal import resample_poly
    if _session is None:
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        o = ort.SessionOptions(); o.intra_op_num_threads = 2
        vocab = json.load(open(hf_hub_download(MODEL, 'vocab.json')))
        _session = ort.InferenceSession(hf_hub_download(MODEL, 'onnx/model.onnx'), o, providers=['CPUExecutionProvider']), vocab
    x = np.asarray(a, np.float64)
    if sr != 16000: x = resample_poly(x, 16000, sr)
    x = np.concatenate([np.zeros(1600), x, np.zeros(1600)])
    x = ((x - x.mean()) / (x.std() + 1e-7)).astype(np.float32)
    S, vocab = _session
    L = S.run(None, {S.get_inputs()[0].name: x[None]})[0][0]
    L = L - L.max(1, keepdims=True)
    return L - np.log(np.exp(L).sum(1, keepdims=True)), vocab


def forced(L, tokens):
    """The best path of the known letters through the frames (CTC): -> (frame of the first letter, frame of the last letter, mean letter score)."""
    seq = np.zeros(2 * len(tokens) + 1, int); seq[1::2] = tokens
    T, N = len(L), len(seq)
    skip = np.zeros(N, bool); skip[2:] = (seq[2:] != 0) & (seq[2:] != seq[:-2])
    d = np.full(N, -1e18); d[0] = L[0, 0]; d[1] = L[0, seq[1]]
    back = np.zeros((T, N), np.int8); idx = np.arange(N)
    for t in range(1, T):
        c = np.stack([d, np.r_[-1e18, d[:-1]], np.where(skip, np.r_[-1e18, -1e18, d[:-2]], -1e18)])
        step = c.argmax(0); d = c[step, idx] + L[t, seq]; back[t] = step
    s = N - 1 if d[N - 1] >= d[N - 2] else N - 2
    first = last = None
    best = np.zeros(len(tokens))
    for t in range(T - 1, -1, -1):
        if s % 2:
            best[s // 2] = max(best[s // 2], np.exp(L[t, seq[s]]))
            first = t
            if last is None: last = t
        s -= int(back[t, s])
    return first, last, float(best.mean())


def align(a, sr, say):
    """-> (start of the first word, end of the last word) in s. The default aligner of find / trim / check."""
    L, vocab = emissions(a, sr)
    tokens = [vocab[c] for c in '|'.join(spoken(say))]
    if len(L) < 2 * len(tokens) // 2 + 1 or not tokens: raise SystemExit(f'SCRAP CHECK: the sound is too short for its words: {say[:60]!r}')
    i, j, score = forced(L, tokens)
    if score < MIN_SCORE: raise WrongWords(f'SCRAP CHECK: the sound does not say these words (letter score {score:.2f}, under {MIN_SCORE}): {say[:60]!r}')
    return (i - 5) * .02, (j - 4) * .02


def check(a, sr, sentences, aligner=align):
    """Every take of a finished narration: passage k runs from its first sentence's t0 to the next passage's. -> findings with film times."""
    starts, base, end = [], 0.0, 0.0
    for r in sentences:
        if base + r['t0'] < end - .05: base = end      # sentences.json: the body's times start again at 0 after the hook
        end = base + r['t0'] + r.get('dur', 0)
        if not starts or starts[-1][0] != r['passage']: starts.append([r['passage'], base + r['t0'], [r['say']]])
        else: starts[-1][2].append(r['say'])
    if not starts: raise SystemExit('SCRAP CHECK: FAIL: no sentences, so nothing was measured')
    out = []
    for n, (passage, t0, says) in enumerate(starts):
        if not spoken(' '.join(says)): raise SystemExit(f'SCRAP CHECK: FAIL: passage {passage} has no words, so its take cannot be measured')
        t1 = starts[n + 1][1] if n + 1 < len(starts) else len(a) / sr
        seg = a[int(round(t0 * sr)):int(round(t1 * sr))]
        try: first, last = aligner(seg, sr, ' '.join(says))
        except WrongWords:
            out.append(dict(kind='wrong-words', t0=0.0, t1=round(len(seg) / sr, 3), peak=0, passage=passage, film=round(t0, 2))); continue
        out += [dict(f, passage=passage, film=round(t0 + f['t0'], 2)) for f in find(seg, sr, first, last)]
    return out


def main(argv=None):
    import argparse, soundfile as sf
    p = argparse.ArgumentParser(description='scraps of voice and cut words in a narration')
    p.add_argument('audio'); p.add_argument('sentences'); p.add_argument('--out')
    a = p.parse_args(argv)
    x, sr = sf.read(a.audio, dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    S = json.load(open(a.sentences))
    found = check(x, sr, S)
    mm = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'
    lines = [f'SCRAP CHECK: {"FAIL" if found else "PASS"}: {len(found)} scraps or cut words in {len({r["passage"] for r in S})} takes of {pathlib.Path(a.audio).name}']
    lines += [f'Stamp: sound {pathlib.Path(a.audio).name} sha256 {hashlib.sha256(pathlib.Path(a.audio).read_bytes()).hexdigest()}']
    lines.append('Sentences sha: ' + hashlib.sha256(pathlib.Path(a.sentences).read_bytes()).hexdigest()[:16] + f' ({pathlib.Path(a.sentences).name})')      # contract_check SCRAPS: the report is of the timings the film plays
    lines += [f'  {mm(f["film"])}  passage {f["passage"]:03d}  {f["kind"]:12s} {f["t1"] - f["t0"]:.2f} s, peak {f["peak"]} dB' for f in found]
    print('\n'.join(lines))
    if a.out: pathlib.Path(a.out).write_text('\n'.join(lines) + '\n')
    return 1 if found else 0


if __name__ == '__main__': sys.exit(main())
