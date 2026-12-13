"""Listen-back check: transcribe the voice-over with Whisper and flag sentences that don't come back as written.
Catches mispronounced names, wrong years, swallowed words, and (13 Dec 2026) unclear words, rushed last words and
statements that don't fall at the end. Free (faster-whisper, CPU). Every flag is a 'listen to this', not an automatic fail.
usage: python listen_check.py audio.wav sentences.json [out.md]   (also writes out.json for qa_report.py)
sentences.json = [{"text":..., "t0":..., "dur":...}, ...] (from pipeline/voice/assemble.py: hook_sentences.json or body_sentences.json)."""
import json, re, sys, difflib
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.claude', 'skills', 'capital-unwrapped-brand', 'scripts'))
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

def nums(s):
    """Every number as digits (13 Dec 2026: a take said "$76 billion" for "$176 billion" and the word check, which
    treats all numbers as '#', missed it). Spoken-out numbers in Whisper's text are rare; it writes digits."""
    s = re.sub(r'(\d)\s*,\s*(?=\d{3}\b)', r'\1', s)   # Whisper writes "$10 ,000"
    s = re.sub(r'(\d)\s+\.(\d)', r'\1.\2', s)                 # Whisper writes "$11 .50"
    s = re.sub(r'\b(?:a|one)\s+hundred\b', '100', s, flags=re.I)   # "a hundred dollars" for the script's "100 dollars"
    s = re.sub(r'(?<![\d.])\.(\d)', r'0.\1', s)               # ".79" for "0.79"
    s = re.sub(r'(\d+) dollars? and (\d{1,2}) cents?', lambda m: f'{m.group(1)}.{int(m.group(2)):02d}', s)   # "$11.50"
    s = s.replace(',', '')
    s = re.sub(r'(\d)\s*\.\s*(\d)', r'\1.\2', s)
    return sorted(re.findall(r'\d+(?:\.\d+)?', s))

UNSURE = 0.60   # Whisper word probability below this = listen to it (content words only: short function words are often unsure)
SMALL = set('a an and the of to in on at it its is was were be by for or as so if but that this with from than then who which what how you he she they we his her their our'.split())

def end_fall(audio, t_end, sr=16000):
    """Pitch change over a statement's last ~0.25 s against the 0.4 s before it (negative = falls, as a statement should)."""
    import numpy as np, librosa
    a = audio[max(0, int((t_end - 0.9) * sr)):int(t_end * sr)]
    if len(a) < sr * 0.5: return None
    f0, _, _ = librosa.pyin(a, fmin=60, fmax=300, sr=sr)
    f0 = f0[~np.isnan(f0)]
    if len(f0) < 12: return None
    k = max(4, len(f0) // 3)
    return float(np.median(f0[-k:]) / np.median(f0[:-k]) - 1)

def main(wav, sj, out=None):
    rows = json.load(open(sj))
    m = WhisperModel('small.en', device='cpu', compute_type='int8')
    import subprocess, numpy as np
    pcm = subprocess.run(['ffmpeg','-loglevel','error','-i',wav,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5, language='en')
    W = [(w.start, w.end, w.word, w.probability) for s in segs for w in s.words]
    rep = []
    for r in rows:
        a, b = r['t0'] - 0.15, r['t0'] + r['dur'] + 0.15
        heard = ' '.join(w for s, e, w, p in W if r['t0'] - 0.25 <= (s + e) / 2 < r['t0'] + r['dur'] - 0.05)
        exp, got = words(r['text']), words(heard)
        sim = difflib.SequenceMatcher(None, exp, got).ratio()
        # every number in the script must be heard (13 Dec 2026: spelled-out words the script keeps as words, "a hundred",
        # come back as digits, so extra heard numbers are not a fault; a missing or changed one is)
        hn = nums(heard); hn += [x.split('.')[0] for x in hn if '.' in x]   # "11 dollars and three eighths" heard as "$11.38"
        bad_num = bool(hn) and any(nums(r['text']).count(x) > hn.count(x) for x in set(nums(r['text'])))
        flags = []
        if bad_num: flags.append('NUMBER?')
        # 13 Dec 2026 (Albert's v5 watch-through): a slurred "Risks" came back as the right word, so the text check passed.
        # Whisper's confidence in it was 0.64 against 0.92-0.94 in the other takes. Flag unsure words that aren't names.
        ws = [(s, e, w, p) for s, e, w, p in W if r['t0'] - 0.25 <= (s + e) / 2 < r['t0'] + r['dur'] - 0.05]
        names = {x.lower().strip(".,'") for x in re.findall(r"(?<!^)(?<![.?!] )\b[A-Z][a-zA-Z']+", r['text'])}
        unsure = [w.strip() for s, e, w, p in ws[1:] if p < UNSURE and len(w.strip(".,!?'\" ")) > 3
                  and w.strip(".,!?'\" ").lower() not in names | SMALL]
        if unsure: flags.append('UNCLEAR? ' + ', '.join(unsure))
        # the railway line: last word squeezed into ~0.14 s a syllable and the pitch did not fall at the full stop
        if ws and r['text'].rstrip().endswith('.'):
            s, e, w, p = ws[-1]
            ww = re.sub(r'e$', '', w.lower().strip(".,!?-'\" "))            # silent final e
            syl = max(1, len(re.findall(r'[aeiouy]+', ww)))
            if (e - s) / syl < 0.135: flags.append(f'RUSHED END? "{w.strip()}" {e - s:.2f}s')
            fall = end_fall(audio, r['t0'] + r['dur'])
            last_in_para = r is rows[-1] or rows[rows.index(r) + 1].get('p') != r.get('p')
            if fall is not None and fall > 0.03: flags.append(f'ENDS RISING? pitch {fall:+.0%}')
            elif fall is not None and fall > -0.01 and last_in_para: flags.append(f'ENDS FLAT? pitch {fall:+.0%}')
        if sim < 0.85 or flags:
            rep.append((0.0 if bad_num else sim, ' '.join(f'{f}' for f in flags) + (' | ' if flags else '') + r['text'], heard.strip(), r['t0']))
    lines = [f"# Listen-back check: {len(rep)} of {len(rows)} sentences to listen to (worst first)\n"]
    def rank(x):   # wrong words and numbers first, then rising statements and unclear words, then the rest
        sim, t, h, t0 = x
        return (sim, 0 if 'RISING' in t else 1, 0 if 'UNCLEAR' in t else 1, t0)
    for sim, t, h, t0 in sorted(rep, key=rank):
        lines.append(f"- {int(t0//60)}:{t0%60:04.1f} ({sim:.2f})\n  - script: {t}\n  - heard:  {h}")
    txt = '\n'.join(lines); print(txt)
    if out:
        open(out, 'w').write(txt)
        json.dump([dict(t0=round(t0, 2), sim=round(sim, 3), flags=t.split(' | ')[0] if ' | ' in t else '', text=t.split(' | ')[-1], heard=h)
                   for sim, t, h, t0 in sorted(rep, key=rank)], open(re.sub(r'\.md$', '', out) + '.json', 'w'), indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:])
