"""pipeline/qa/sound_check.py and the breath muting of directed.py, on made signals (28 Dec 2026)."""
import pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'pipeline/voice')]
import sound_check as S
import directed as X
SR = S.SR


def voice(sec):
    t = np.arange(int(sec * SR)) / SR
    return 0.2 * sum(np.sin(2 * np.pi * 130 * k * t) / k for k in range(1, 12))


def breath(sec, level=0.006):
    n = int(sec * SR); f = np.fft.rfftfreq(n, 1 / SR); X_ = np.fft.rfft(np.random.default_rng(1).standard_normal(n)); X_[(f < 800) | (f > 3000)] = 0
    y = np.fft.irfft(X_, n); return level * y / y.std() * np.hanning(n)


def take(with_breath):
    q = np.zeros(int(.15 * SR))
    return np.concatenate([voice(.8), q, breath(.2) if with_breath else np.zeros(int(.2 * SR)), q, voice(.8), q])


def main():
    fails = []
    a = take(True)
    if len(S.breaths(a)) != 1: fails.append(f'a breath between two words is not found once: {S.breaths(a)}')
    if S.breaths(take(False)): fails.append(f'clean take: breaths reported {S.breaths(take(False))}')
    y, found = X.debreath(a.astype(np.float32), SR)
    if len(found) != 1 or S.breaths(y.astype(np.float64)): fails.append(f'debreath left a breath: found {found}, left {S.breaths(y.astype(np.float64))}')
    k = int(.5 * SR)
    if abs(float(y[k]) - float(a[k])) > 1e-4: fails.append('debreath changed the voice')
    noisy = a + 0.05 * np.random.default_rng(2).standard_normal(len(a))
    if not S.clarity(noisy) < S.clarity(a): fails.append('a diffuse voice does not score lower on clarity')
    print('\n'.join(fails) if fails else 'sound check tests: all good')
    return 1 if fails else 0


def test_sound_check(): assert main() == 0


if __name__ == '__main__': test_sound_check()
