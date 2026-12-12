"""Narrator voice: Kokoro v1.0 (free, open source), voice am_fenrir at speed 0.9 (Capital Unwrapped, locked 12 Dec 2026).

python scripts/voice.py script.txt out.mp3 [--voice am_fenrir] [--speed 0.9]
Needs: pip install --break-system-packages kokoro-onnx soundfile ; ffmpeg.
(The plain `kokoro` package fails to build on Python 3.13 because of spacy; kokoro-onnx works.)
Model files (~350 MB) download once from the kokoro-onnx GitHub release into ~/.cache/kokoro-onnx/.
About 0.7 s of compute per second of audio on 2 CPUs (a 20-minute video ~15 minutes). No cost.
"""
import argparse, pathlib, subprocess, sys, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))

REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
CACHE = pathlib.Path.home() / ".cache" / "kokoro-onnx"
VOICE, SPEED = "am_fenrir", 0.9

def models():
    CACHE.mkdir(parents=True, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = CACHE / f
        if not p.exists() or p.stat().st_size < 1_000_000:
            print("downloading", f, file=sys.stderr)
            urllib.request.urlretrieve(REL + f, p)
    return CACHE / "kokoro-v1.0.onnx", CACHE / "voices-v1.0.bin"

def speak(text, out, voice=VOICE, speed=SPEED):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    m, v = models()
    k = Kokoro(str(m), str(v))
    lang = "en-gb" if voice.startswith("b") else "en-us"
    from say import normalize          # years, decades, names: say it like a narrator (say.py)
    samples, sr = k.create(normalize(text), voice=voice, speed=speed, lang=lang)
    out = pathlib.Path(out)
    wav = out.with_suffix(".wav")
    sf.write(wav, samples, sr)
    if out.suffix.lower() == ".mp3":
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-b:a", "128k", str(out)], check=True)
        wav.unlink()
    return out, len(samples) / sr

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--voice", default=VOICE); ap.add_argument("--speed", type=float, default=SPEED)
    a = ap.parse_args()
    out, secs = speak(pathlib.Path(a.script).read_text().strip(), a.out, a.voice, a.speed)
    print(out, round(secs, 1), "seconds")
