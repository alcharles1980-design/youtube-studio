"""voice_sound.py: the narrator's finished sound, laid on when the film is joined (Albert, 1 Jan 2027: the raw voice was "a little bit muffly"; shown three samples he chose "Voice 3 definitely").

  python3 pipeline/render/engine/voice_sound.py IN.wav OUT.wav        the same sound on any narration file
  sound(wav, work, video) -> the wav to put in the film

The narration files in voice/ stay as the engine made them: every check (words, breaths, clarity, timing, one reading) measures those. Here, and only here: less boom (220 Hz), more presence (3 kHz) and air
(5.5 kHz up), sharp s sounds held back, then ONE gain for the whole file to -16 LUFS and a limiter for single peaks. Length and timing do not change: a file that comes out longer, shorter or shifted is refused.
Films he watched with the raw voice keep it (RAW) until he says otherwise."""
import pathlib, re, subprocess, sys

TONE = 'equalizer=f=220:t=q:w=0.8:g=-4,equalizer=f=3000:t=q:w=0.8:g=5.5,treble=g=8:f=5500,deesser=i=0.35'
LUFS, PEAK = -16.0, 0.80
RAW = ('2026-12-12-buffett-real-engine', '2026-12-14-nvidia-jensen-huang', '2026-12-17-spacex-filings-story')


def _ff(*a):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *map(str, a)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError('voice_sound: ffmpeg failed: ' + r.stderr[-300:])
    return r.stderr


def lufs(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', _ff('-i', f, '-af', 'ebur128', '-f', 'null', '-'))[-1])


def samples(f):
    import numpy as np
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)


def shift(a, b):
    """samples by which b's loudness runs behind a's (from the first loud 20 s)"""
    import numpy as np
    n = min(len(a), len(b), 48000 * 20); x, y = (np.convolve(np.abs(v[:n]), np.ones(48) / 48, 'same')[::4] for v in (a, b)); x = x - x.mean(); y = y - y.mean(); m = 2 * len(x)
    c = np.fft.irfft(np.fft.rfft(y, m) * np.conj(np.fft.rfft(x, m)), m); k = int(np.argmax(c)); return 4 * (k - m if k > m // 2 else k)


def finish(src, out):
    src, out = pathlib.Path(src), pathlib.Path(out); toned = out.with_suffix('.tone.wav'); made = out.with_suffix('.part.wav'); out.parent.mkdir(parents=True, exist_ok=True)
    try:
        _ff('-i', src, '-af', f'aresample=48000,{TONE}', '-c:a', 'pcm_f32le', toned); gain = LUFS - lufs(toned)
        for _ in range(3):      # the limiter takes a little level away: at most three tries
            _ff('-i', toned, '-af', f'volume={gain:.2f}dB,alimiter=limit={PEAK}:attack=3:release=60:level=false:latency=1', '-c:a', 'pcm_s16le', made); miss = LUFS - lufs(made)
            if abs(miss) < .2: break
            gain += miss
        a, b = samples(src), samples(made)
        if abs(len(a) - len(b)) > 48 or abs(shift(a, b)) > 240: raise RuntimeError(f'voice_sound: {src.name} came out {len(b) - len(a)} samples longer and {shift(a, b)} samples late: the pictures would not match')
        made.replace(out); return out
    finally: toned.unlink(missing_ok=True); made.unlink(missing_ok=True)


def sound(wav, work, video):
    if wav is None or pathlib.Path(video).name in RAW: return wav
    out = finish(wav, pathlib.Path(work) / 'voice_sound' / (pathlib.Path(wav).stem + '.wav')); print(f'voice sound: {pathlib.Path(wav).name} finished as voice 3 (Albert, 1 Jan 2027)', flush=True); return out


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    print(finish(*sys.argv[1:]))
