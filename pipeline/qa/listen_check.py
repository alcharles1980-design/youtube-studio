"""Listen-back check: transcribe the voice-over with Whisper and flag sentences that don't come back as written.
Catches mispronounced names, wrong years, swallowed words. Free (faster-whisper, CPU).
usage: python listen_check.py audio.wav sentences.json [out.md]
sentences.json = [{"text":..., "t0":..., "dur":...}, ...] (from voice_all.py)."""
import json, re, sys, difflib
sys.path.insert(0, '/home/claude/youtube-studio/.claude/skills/capital-unwrapped-brand/scripts')
from say import normalize
from faster_whisper import WhisperModel

def words(s):
    """Canonical words: years spoken, other numbers -> '#', no dollar words, so formatting differences don't count."""
    s = normalize(s.replace('$', ' ')).lower().replace('-', ' ')
    s = re.sub(r"\d[\d,]*(?:\s*\.\s*\d+)?", " # ", s)
    w = [x for x in re.findall(r"[a-z#']+", s) if x not in ('dollar', 'dollars', 'percent', '%')]
    out = []
    for x in w:
        if x == '#' and out and out[-1] == '#': continue
        out.append(x)
    return out

def main(wav, sj, out=None):
    rows = json.load(open(sj))
    m = WhisperModel('small.en', device='cpu', compute_type='int8')
    import subprocess, numpy as np
    pcm = subprocess.run(['ffmpeg','-loglevel','error','-i',wav,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5, language='en')
    W = [(w.start, w.end, w.word) for s in segs for w in s.words]
    rep = []
    for r in rows:
        a, b = r['t0'] - 0.15, r['t0'] + r['dur'] + 0.15
        heard = ' '.join(w for s, e, w in W if r['t0'] - 0.25 <= (s + e) / 2 < r['t0'] + r['dur'] - 0.05)
        exp, got = words(r['text']), words(heard)
        sim = difflib.SequenceMatcher(None, exp, got).ratio()
        if sim < 0.85:
            rep.append((sim, r['text'], heard.strip(), r['t0']))
    lines = [f"# Listen-back check: {len(rep)} of {len(rows)} sentences differ\n"]
    for sim, t, h, t0 in sorted(rep):
        lines.append(f"- {int(t0//60)}:{t0%60:04.1f} ({sim:.2f})\n  - script: {t}\n  - heard:  {h}")
    txt = '\n'.join(lines); print(txt)
    if out: open(out, 'w').write(txt)

if __name__ == '__main__':
    main(*sys.argv[1:])
