"""Pick one take per line so the read FLOWS as one performance (Albert, 13 Dec 2026: "make sure it still naturally flows").

usage: python pick_takes.py LINES.json OUT_DIR TAKE_DIR [TAKE_DIR ...]
(env PICK_OFFSET=N when LINES.json is a slice starting at row N of the full file; output keeps full-file numbering)
Each TAKE_DIR holds wav/NNN.wav or wav/NNN_SEED.wav takes. For every line, each take is scored for:
  - accuracy: Whisper must hear every word and number as written (takes below 0.97 are dropped when any take passes);
  - flow: the pitch level must stay close to the line before (no sudden jump between lines);
  - shape: statements must end falling (a rising end sounds like a question);
  - a clean tail (a clipped last word sounds cut);
  - liveliness (pitch movement), as a small bonus.
  - (added 17 Dec 2026, PILOT_LESSONS 78) spoken forms: on a line with a date or a known name, the takes are heard again by Whisper
    medium.en (env PICK_CLOSE_MODEL, '' to switch off) and only takes heard saying "the 22nd of January" / "CUDA" are kept
    (pipeline/voice/spoken_forms.py prefer); when none is, every take stays, the line is printed CLOSE-LISTEN and takes.json marks it.
The best path over all lines is chosen together (dynamic programming), not line by line, so neighbouring takes match.
Writes OUT_DIR/wav/NNN.wav and OUT_DIR/takes.json (every take's scores and the pick)."""
import json, os, re, sys, glob, difflib, shutil


def take_dir_problem(d):
    """Why D is not a take folder, or None. A take folder holds wav/NNN.wav; given its wav/ subfolder (16 Dec 2026, PILOT_LESSONS 73)
    the old code found no takes and blamed the voice job."""
    if not os.path.isdir(d): return f'{d} is not a folder'
    if glob.glob(f'{d}/wav/*.wav'): return None
    if glob.glob(f'{d}/[0-9][0-9][0-9]*.wav'):
        return f'{d} is a wav folder, not a take folder: give its parent ({os.path.dirname(os.path.abspath(d))}), which holds wav/NNN.wav'
    return f'{d} has no wav/NNN.wav takes (unpack the job\'s tar with launch_job.py --fetch JOB_ID PREFIX --into DIR, then give DIR)'


if __name__ == '__main__' and len(sys.argv) >= 4:
    _bad = [take_dir_problem(d) for d in sys.argv[3:]]
    if any(_bad): raise SystemExit('PICK TAKES: ' + '; '.join(b for b in _bad if b))
elif __name__ == '__main__': raise SystemExit(__doc__)

import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spoken_forms   # 17 Dec 2026: Whisper small writes "the twenty-second of January" as "22 January" and CUDA as "cootie"


def _speech_libs():
    """librosa and faster-whisper, loaded only when takes are really scored (after the take-folder check above, which a test reaches)."""
    global librosa, WhisperModel
    import librosa
    from faster_whisper import WhisperModel


_speech_libs()

LINES, OUT, DIRS = sys.argv[1], sys.argv[2], sys.argv[3:]
OFF = int(os.environ.get('PICK_OFFSET', '0'))   # first row's index in the full lines.json, to pick a slice (e.g. two halves in parallel)
rows = json.load(open(LINES))
os.makedirs(f'{OUT}/wav', exist_ok=True)
model = WhisperModel('small.en', device='cpu', compute_type='int8')
CLOSE_MODEL = os.environ.get('PICK_CLOSE_MODEL', 'medium.en')
_close = []


def heard_close(path):
    """The take heard by the close model (medium.en, no prompt), for lines with a date or a known name only (spoken_forms)."""
    if not _close: _close.append(WhisperModel(CLOSE_MODEL, device='cpu', compute_type='int8'))
    a, sr = sf.read(path, dtype='float32')
    a = a.mean(1) if a.ndim > 1 else a
    segs, _ = _close[0].transcribe(librosa.resample(a, orig_sr=sr, target_sr=16000), language='en', beam_size=5)
    return ' '.join(s_.text for s_ in segs).strip()


def norm(s):
    s = s.lower().replace('$', ' ').replace(',', '')
    s = re.sub(r'\bdollars?\b', ' ', s)
    s = re.sub(r'(\d)\s*\.\s*(\d)', r'\1.\2', s)
    return re.findall(r"[a-z0-9.']+", s)


def measure(path, text):
    a, sr = sf.read(path, dtype='float32')
    a = a.mean(1) if a.ndim > 1 else a
    y = librosa.resample(a, orig_sr=sr, target_sr=16000)
    segs, _ = model.transcribe(y, language='en', word_timestamps=True)
    segs = list(segs)
    heard = ' '.join(s.text for s in segs)
    ws = [w for s_ in segs for w in s_.words]
    # 13 Dec 2026 (Albert's v5 notes): a slurred "Risks" (confidence 0.64) and a squeezed "railway" passed the text check
    content = [w.probability for w in ws[1:] if len(w.word.strip(".,!?'\" ")) > 3]
    clar = min(content) if content else 1.0
    lastw = 1.0
    if ws:
        w = ws[-1]; ww = re.sub(r'e$', '', w.word.lower().strip(".,!?-'\" "))
        lastw = (w.end - w.start) / max(1, len(re.findall(r'[aeiouy]+', ww)))
    acc = difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio()
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=300, sr=16000)
    f = f0[~np.isnan(f0)]
    med = float(np.median(f)) if len(f) else 130.0
    live = float((12 * np.log2(f / med)).std()) if len(f) else 0.0
    end = f0[-int(0.8 * 16000 / 512):]
    end = end[~np.isnan(end)]
    endr = float(np.median(end) / med) if len(end) else 1.0
    iv = librosa.effects.split(y, top_db=35)
    tail = (len(y) - iv[-1][1]) / 16000 if len(iv) else 0.0
    return dict(acc=round(acc, 3), clar=round(clar, 2), lastw=round(lastw, 3), med=round(med, 1), live=round(live, 2), endr=round(endr, 2), tail=round(tail, 2), heard=heard.strip())


takes = []
for i, r in enumerate(rows):
    cand = []
    for d in DIRS:
        for p in sorted(glob.glob(f'{d}/wav/{i + OFF:03d}.wav') + glob.glob(f'{d}/wav/{i + OFF:03d}_*.wav')):
            m = measure(p, r['text']); m['path'] = p
            cand.append(m)
    if not cand: raise SystemExit(f'PICK TAKES: line {i + OFF} has no takes in {DIRS}: fetch the voice job output for it (wav/{i + OFF:03d}.wav)')
    best_acc = max(c['acc'] for c in cand)
    cand = [c for c in cand if c['acc'] >= min(0.97, best_acc)]
    if spoken_forms.expected(r['text']):          # a date or a known name: the take must be HEARD saying it (17 Dec 2026)
        # small's text never proves a date's form ("22 January"); a name it already hears in every take needs no second listen
        again = spoken_forms.dates_in(r['text']) or any(spoken_forms.missing(r['text'], c['heard']) for c in cand)
        for c in cand: c['heard_close'] = heard_close(c['path']) if (CLOSE_MODEL and again) else c['heard']
        cand, why = spoken_forms.prefer(cand, r['text'], key='heard_close')
        for c in cand: c['forms_missing'] = why or []
        if why: print(f'CLOSE-LISTEN: line {i + OFF}: no take is heard saying {why}: listen to the pick, then listen_check.py --close', flush=True)
    takes.append(cand)
    print(i, [(os.path.basename(os.path.dirname(os.path.dirname(c['path']))) + '/' + os.path.basename(c['path']), c['acc'], c['med'], c['endr']) for c in cand], flush=True)


def own(i, c):
    q = rows[i]['text'].rstrip().endswith('?')
    cost = 0.0
    if not q and c['endr'] > 1.0:
        cost += 3.0 * (c['endr'] - 1.0) + 1.0          # a statement that ends going up
    if c['tail'] < 0.08:
        cost += 0.5                                     # last word may be clipped
    cost -= 0.3 * c['live']
    cost += 4.0 * (1 - c['acc'])
    if c.get('clar', 1.0) < 0.8:
        cost += 4.0 * (0.8 - c['clar'])                 # an unclear word (V11)
    if c.get('lastw', 1.0) < 0.15 and not rows[i]['text'].rstrip().endswith('?'):
        cost += 1.0                                     # last word squeezed (V12)
    return cost


def jump(a, b):
    return abs(12 * np.log2(b['med'] / a['med'])) * 0.6     # semitones between neighbouring lines


# dynamic programming over the whole read
n = len(rows)
best = [[own(0, c) for c in takes[0]]]
back = [[None] * len(takes[0])]
for i in range(1, n):
    row, bk = [], []
    for c in takes[i]:
        opts = [best[i - 1][k] + jump(takes[i - 1][k], c) for k in range(len(takes[i - 1]))]
        k = int(np.argmin(opts)); row.append(opts[k] + own(i, c)); bk.append(k)
    best.append(row); back.append(bk)
k = int(np.argmin(best[-1])); path = [k]
for i in range(n - 1, 0, -1):
    k = back[i][k]; path.append(k)
path = path[::-1]
out = []
for i, k in enumerate(path):
    c = takes[i][k]
    shutil.copy(c['path'], f'{OUT}/wav/{i + OFF:03d}.wav')
    out.append(dict(line=i + OFF, pick=c['path'], **{x: c[x] for x in ('acc', 'clar', 'lastw', 'med', 'live', 'endr', 'tail', 'heard')}, heard_close=c.get('heard_close'), forms_missing=c.get('forms_missing', []), all=takes[i]))
json.dump(out, open(f'{OUT}/takes.json' if not OFF else f'{OUT}/takes_{OFF}.json', 'w'), indent=1)   # two halves (PICK_OFFSET) must not overwrite each other
for o in out:
    print(o['line'], os.path.basename(o['pick']), 'F0', o['med'], 'end', o['endr'], 'acc', o['acc'])
