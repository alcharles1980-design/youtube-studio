"""Sound effects made in code (no licences needed) and a mixer that lays them under the narration.

usage: python sfx.py EVENTS.json VOICE.wav OUT.wav
EVENTS.json = [{"t": 1.23, "k": "hit"}, ...]; k is one of: whoosh, hit, pop, clink, riser, tick.
The effects sit well under the voice (peak about -14 dB relative to it) so they add punch without competing.
The mix ends with a two-pass loudnorm to I=-16 LUFS, TP=-1.5 dBTP (process audit row 2, 14 Dec 2026: the plain sum sat at
-13.4 LUFS and the opening test went to Albert too loud). Pass 1 measures, pass 2 applies the measured values linearly.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(7)


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(f, n)
    return y / (np.abs(y).max() + 1e-9)


def whoosh(d=0.45):
    n = int(SR * d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i, (lo, hi) in enumerate([(300, 900), (900, 2500), (2500, 6000)]):
        x += bandnoise(n, lo, hi) * (0.6 - 0.15 * i)
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return x * shape * 0.8


def hit(d=0.9):
    n = int(SR * d)
    t = np.arange(n) / SR
    f = 55 + 70 * np.exp(-t * 18)                       # pitch drop: a soft cinematic thud
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.35)
    click = bandnoise(n, 1500, 7000) * env(n, 0.0005, 0.02) * 0.5
    return (body + click) * 0.95


def pop(d=0.18):
    n = int(SR * d)
    t = np.arange(n) / SR
    f = 900 - 500 * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.05) * 0.6


def clink(d=0.6):
    n = int(SR * d)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(2637, 1), (3520, .6), (4699, .4), (6272, .25)])
    return x * env(n, 0.001, 0.12) * 0.35


def riser(d=1.6):
    n = int(SR * d)
    t = np.arange(n) / SR
    f = 200 + 900 * (t / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    noise = bandnoise(n, 2000, 9000) * 0.5
    return (tone + noise) * (t / d) ** 2 * 0.7


def tick(d=0.05):
    n = int(SR * d)
    return bandnoise(n, 3000, 9000) * env(n, 0.0005, 0.008) * 0.5


KINDS = dict(whoosh=whoosh, hit=hit, pop=pop, clink=clink, riser=riser, tick=tick)


def normalise(path, target=-16.0, tp=-1.5, lra=11.0):
    """Two-pass loudnorm of the wav at `path` to `target` LUFS and `tp` dBTP, in place (48 kHz, 16-bit)."""
    f = f'loudnorm=I={target}:TP={tp}:LRA={lra}'
    p1 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', f + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr)[-1])
    f2 = f + ':' + ':'.join(f'measured_{k}={j[v]}' for k, v in (('I', 'input_i'), ('TP', 'input_tp'), ('LRA', 'input_lra'), ('thresh', 'input_thresh'))) + f":offset={j['target_offset']}:linear=true"
    tmp = str(path) + '.norm.wav'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(path), '-af', f2, '-ar', str(SR), '-c:a', 'pcm_s16le', tmp], check=True)
    os.replace(tmp, path)


def mix(events, voice_path, out_path, level_db=-14.0, norm=True):
    v, sr = sf.read(voice_path, always_2d=True)
    if sr != SR:
        raise SystemExit(f'voice must be {SR} Hz (got {sr})')
    v = v.mean(1)
    fx = np.zeros(len(v) + SR * 2)
    for e in events:
        s = KINDS[e['k']]()
        i = int(e['t'] * SR) - (len(s) if e['k'] == 'riser' else 0)   # a riser ends on its time
        i = max(i, 0)
        fx[i:i + len(s)] += s * e.get('g', 1.0)
    fx = fx[:len(v)]
    vp = np.abs(v).max() + 1e-9
    fx = fx / (np.abs(fx).max() + 1e-9) * vp * 10 ** (level_db / 20)
    out = v + fx
    out = out / max(1.0, np.abs(out).max() / 0.98)
    sf.write(out_path, np.stack([out, out], 1), SR)
    if norm: normalise(out_path)


if __name__ == '__main__':
    mix(json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3])
    print('mixed', sys.argv[3])
