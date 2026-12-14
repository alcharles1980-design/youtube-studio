"""Place the hook's punches and effects on WORDS, not fixed seconds, so they survive a re-voice.
usage: python pipeline/audio/anchor_punches.py HOOK.wav voice/hook_words.json OUT_DIR
hook_words.json: [{"word": "billion", "n": 1, "off": 0.2, "punch": {"hit": true}, "sfx": {"k": "hit"}}, ...]
  word  the spoken word (case and punctuation ignored); n = which occurrence (default 1); off = seconds added to the
        word's start (default 0; use "end" in "at" to anchor to the word's end instead)
  punch {} = a zoom punch; {"txt": "...", "hold": 1.5} = a slammed phrase; {"hit": true} = a shake
  sfx   {"k": "hit|pop|clink|whoosh|riser|tick", "g": 0.6}
Writes OUT_DIR/hook_punch.json (read by visuals/hook_page.py) and OUT_DIR/hook_sfx.json (for pipeline/audio/sfx.py).
Fails loudly if a word is not heard, so a changed line can't silently lose its punch.
Example word list: pipeline/audio/hook_words.example.json (an early list for the pilot; the pilot's approved timings in its
voice/hook_punch.json were tuned by hand afterwards, so the two differ by up to 1.7 s). Needs faster-whisper, librosa, soundfile.
Tested 13 Dec 2026 on the pilot's final hook.wav: all 14 words heard, 10 punches and 8 effects written in 27 s."""
import json, re, sys
import soundfile as sf, librosa
from faster_whisper import WhisperModel
wav, spec, out = sys.argv[1:4]
a, sr = sf.read(wav); a = a.mean(1) if a.ndim > 1 else a
a = librosa.resample(a.astype('float32'), orig_sr=sr, target_sr=16000)
segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, word_timestamps=True)
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
W = [(w.start, w.end, norm(w.word)) for s in segs for w in s.words]
punch, sfx, missing = [], [], []
for e in json.load(open(spec)):
    hits = [w for w in W if w[2] == norm(e['word'])]
    if len(hits) < e.get('n', 1): missing.append(e['word']); continue
    w = hits[e.get('n', 1) - 1]
    t = round((w[1] if e.get('at') == 'end' else w[0]) + e.get('off', 0), 2)
    if 'punch' in e: punch.append({'t': t, **e['punch']})
    if 'sfx' in e: sfx.append({'t': t, **e['sfx']})
if missing: sys.exit(f'NOT HEARD: {missing} (fix the word list or re-voice the line)')
json.dump(sorted(punch, key=lambda x: x['t']), open(f'{out}/hook_punch.json', 'w'))
json.dump(sorted(sfx, key=lambda x: x['t']), open(f'{out}/hook_sfx.json', 'w'))
print(len(punch), 'punches,', len(sfx), 'effects ->', out)
