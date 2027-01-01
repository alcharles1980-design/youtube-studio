#!/usr/bin/env python3
"""Sound check (28 Dec 2026, Albert on the v5 samples: "some kind of distant sounding voice", "like someone's taking a breath before speaking").
usage: python3 pipeline/qa/sound_check.py NARRATION.wav [...]      (the raw narration only: the film's sharper voice, voice_sound.py, measures about 1.8 dB lower on CLARITY by Albert's choice of 1 Jan 2027)
Three measures, WARN only; every limit is provisional, ours, measured on a few files, and his ear decides:
  BREATHS  quiet, unvoiced, mid-pitched noise standing alone (a breath or mouth noise), with its time. Limit: none.
  CLARITY  harmonics-to-noise of the voiced frames. Diffuse, phasey or roomy speech scores lower. Measured: Buffett v6 8.75, the engine's
           raw takes 8.7, v4 8.5; the two time-stretched samples he faulted 7.7 and 8.1. Limit: 8.3 or more.
  FADE     ms for the voice to drop 20 dB after a phrase (an echo or room lengthens it). Buffett and v4 50, raw 42. Limit: 80 or less.
           It does NOT separate the faulted samples (55-60): it would catch a clear echo only."""
import pathlib, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'voice'))
from directed import envelope, islands, is_breath

SR = 24000
MIN_CLARITY, MAX_FADE_MS = 8.3, 80


def load(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(o, '<f4').astype(np.float64)


def breaths(a, sr=SR):
    return [(round(x['i0'] / sr, 2), round(x['pk'])) for x in islands(a, sr, -45) if is_breath(x, sr)]


def clarity(a, sr=SR):
    a = sosfiltfilt(butter(4, [80, 3500], 'bandpass', fs=sr, output='sos'), a)
    n = int(.03 * sr); fr = [a[i:i + n] for i in range(0, len(a) - n, n // 3)]
    e = np.array([np.mean(x * x) for x in fr]); top = np.percentile(e, 95); v = []
    lo, hi = int(sr / 300), int(sr / 70)
    for x, q in zip(fr, e):
        if q < top * .05: continue
        x = x - x.mean(); X = np.fft.rfft(x, 2 * n); r = np.fft.irfft(X * np.conj(X))[:n]
        pk = min(float((r[lo:hi] / r[0] * n / (n - np.arange(lo, hi))).max()), .999)
        if pk > .5: v.append(10 * np.log10(pk / (1 - pk)))
    return round(float(np.median(v)), 2) if v else None


def fade(a, sr=SR):
    a = sosfiltfilt(butter(4, [300, 5000], 'bandpass', fs=sr, output='sos'), a)
    e, _ = envelope(a, sr); loud = e > -15; out = []
    for i in np.flatnonzero(loud[:-1] & ~loud[1:]):
        if loud[i + 1:i + 50].any(): continue
        j = i
        while j < min(len(e) - 1, i + 160) and e[j] > -35: j += 1
        out.append((j - i) * 5)
    return int(np.median(out)) if out else None


def check(a, sr=SR):
    b, c, f = breaths(a, sr), clarity(a, sr), fade(a, sr)
    return [('BREATHS', not b, f'{len(b)} standing alone' + ('' if not b else ': ' + ', '.join(f'{t} s ({p} dB)' for t, p in b[:20]))),
            ('CLARITY', c is not None and c >= MIN_CLARITY, f'{c} (limit {MIN_CLARITY} or more)'),
            ('FADE', f is not None and f <= MAX_FADE_MS, f'{f} ms (limit {MAX_FADE_MS} or less)')]


def main(argv):
    if not argv: sys.exit(__doc__)
    for p in argv:
        print(pathlib.Path(p).name)
        for name, ok, text in check(load(p)): print(f"  {'PASS' if ok else 'WARN'}  {name}: {text}")
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
