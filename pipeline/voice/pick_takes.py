"""Pick one take per line so the read FLOWS as one performance (Albert, 13 Dec 2026: "make sure it still naturally flows").

THE REFERENCE picks are the voice round's: scored inside the GPU jobs and chosen by `launch_job.py PREFIX LINES.json --collect`
(Albert, 23 Dec 2026, "Cloud picks"). Scoring takes on this machine is NOT the reference and needs a stated reason.

usage: python pick_takes.py --local "why" LINES.json OUT_DIR TAKE_DIR [TAKE_DIR ...]
(never writes over a takes.json that holds cloud picks: give another OUT_DIR)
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
Writes OUT_DIR/wav/NNN.wav and OUT_DIR/takes.json (every take's scores and the pick).

In a voice round (launch_job.py --round, 23 Dec 2026, docs/VOICE_SPEED.md) the same scoring runs inside the voice job:
  python pick_takes.py --score LINES.json SCORES.json TAKE_DIR [TAKE_DIR ...]      (env PICK_ROWS=3,7,11 = the rows this job voiced)
and `launch_job.py --collect` runs choose() over all jobs' scores, so there is one scoring code and one path search.
Scoring here does not give the same picks: Whisper's numbers depend on the CPU model (10 of 63 differed, 23 Dec 2026; docs/VOICE_SPEED.md).
Each take also carries `prosody` (sentence-level pitch, rate, loudness, pauses): MEASURED ONLY, own() and jump() never read it."""
import json, os, re, sys, glob, difflib, shutil


def take_dir_problem(d):
    """Why D is not a take folder, or None. A take folder holds wav/NNN.wav; given its wav/ subfolder (16 Dec 2026, PILOT_LESSONS 73)
    the old code found no takes and blamed the voice job."""
    if not os.path.isdir(d): return f'{d} is not a folder'
    if glob.glob(f'{d}/wav/*.wav'): return None
    if glob.glob(f'{d}/[0-9][0-9][0-9]*.wav'):
        return f'{d} is a wav folder, not a take folder: give its parent ({os.path.dirname(os.path.abspath(d))}), which holds wav/NNN.wav'
    return f'{d} has no wav/NNN.wav takes (unpack the job\'s tar with launch_job.py --fetch JOB_ID PREFIX --into DIR, then give DIR)'


_close = []
model = None
CLOSE_MODEL = os.environ.get('PICK_CLOSE_MODEL', 'medium.en')

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spoken_forms   # 17 Dec 2026: Whisper small writes "the twenty-second of January" as "22 January" and CUDA as "cootie"


def load_models():
    """librosa, soundfile and faster-whisper, loaded only when takes are really scored (never for the take-folder check or for
    choose(), which launch_job.py --collect runs on scores made in the cloud). CPU int8 here and in the voice job."""
    global librosa, sf, WhisperModel, model
    import librosa, soundfile as sf
    from faster_whisper import WhisperModel
    model = WhisperModel('small.en', device='cpu', compute_type='int8')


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
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=300, sr=16000)      # hop 512
    f = f0[~np.isnan(f0)]
    med = float(np.median(f)) if len(f) else 130.0
    live = float((12 * np.log2(f / med)).std()) if len(f) else 0.0
    end = f0[-int(0.8 * 16000 / 512):]
    end = end[~np.isnan(end)]
    endr = float(np.median(end) / med) if len(end) else 1.0
    iv = librosa.effects.split(y, top_db=35)
    tail = (len(y) - iv[-1][1]) / 16000 if len(iv) else 0.0
    try: pros = prosody(ws, y, f0, med)
    except Exception as e: pros = dict(error=f'{type(e).__name__}: {e}'[:120])       # measure only: it never stops or changes a pick
    return dict(acc=round(acc, 3), clar=round(clar, 2), lastw=round(lastw, 3), med=round(med, 1), live=round(live, 2), endr=round(endr, 2), tail=round(tail, 2), heard=heard.strip(), prosody=pros)


def prosody(words, y, f0, med, sr=16000, hop=512):
    """The monotony measures of /v5_research (contrast BETWEEN sentences) for one take. Sentences end where Whisper wrote . ! ?
    words: objects with .word .start .end; f0: pyin frames (NaN = unvoiced); med: the take's median F0. -> dict (measure only)."""
    words = list(words); sents, cur = [], []
    for w in words:
        cur.append(w)
        if w.word.strip().rstrip('"\')').endswith(('.', '!', '?')): sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    for k, sw in enumerate(sents):
        t0, t1 = float(sw[0].start), float(sw[-1].end); dur = t1 - t0
        f = f0[int(t0 * sr / hop):int(t1 * sr / hop) + 1]; f = f[~np.isnan(f)]
        seg = y[int(t0 * sr):int(t1 * sr)]
        n = len(seg) // hop
        rms = np.sqrt(np.mean(np.square(seg[:n * hop].reshape(n, hop), dtype=np.float64), axis=1)) if n else np.array([])
        rms = rms[rms > 10 ** (-35 / 20)]                                              # speech frames only
        st = 12 * np.log2(f / med) if len(f) else None
        out.append(dict(t0=round(t0, 2), dur=round(dur, 2), words=len(sw),
                        f0_hz=round(float(np.median(f)), 1) if len(f) else None,
                        range_st=round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2) if len(f) else None,
                        db=round(float(20 * np.log10(np.median(rms))), 2) if len(rms) else None,
                        wpm=round(len(sw) / dur * 60, 1) if dur > 0 else None,
                        gap_after=round(float(sents[k + 1][0].start) - t1, 2) if k + 1 < len(sents) else None))
    level = [12 * np.log2(x['f0_hz'] / med) for x in out if x['f0_hz']]
    rate = [x['wpm'] for x in out if x['wpm']]
    loud = [x['db'] for x in out if x['db'] is not None]
    gaps = [float(b.start) - float(a.end) for a, b in zip(words, words[1:])]
    pauses = [g for g in gaps if g >= 0.25]
    r = lambda v: round(float(v), 3)
    return dict(sentences=out,
                level_sd_st=r(np.std(level)) if len(level) > 1 else None,
                step_st_median=r(np.median(np.abs(np.diff(level)))) if len(level) > 1 else None,
                rate_cv=r(np.std(rate) / np.mean(rate)) if len(rate) > 1 else None,
                loud_sd_db=r(np.std(loud)) if len(loud) > 1 else None,
                pauses=len(pauses), pause_share_ge_0_7s=r(np.mean([g >= 0.7 for g in pauses])) if pauses else None)


def score_line(n, text, paths):
    """Every take of one line measured, the takes that pass kept (accuracy, then spoken forms). n = the line's number in the
    full file. Looks at this line only, so lines can be scored in different jobs."""
    cand = []
    for p in paths:
        m = measure(p, text); m['path'] = p
        cand.append(m)
    best_acc = max(c['acc'] for c in cand)
    cand = [c for c in cand if c['acc'] >= min(0.97, best_acc)]
    if spoken_forms.expected(text):          # a date or a known name: the take must be HEARD saying it (17 Dec 2026)
        # small's text never proves a date's form ("22 January"); a name it already hears in every take needs no second listen
        again = spoken_forms.dates_in(text) or any(spoken_forms.missing(text, c['heard']) for c in cand)
        for c in cand: c['heard_close'] = heard_close(c['path']) if (CLOSE_MODEL and again) else c['heard']
        cand, why = spoken_forms.prefer(cand, text, key='heard_close')
        for c in cand: c['forms_missing'] = why or []
        if why: print(f'CLOSE-LISTEN: line {n}: no take is heard saying {why}: listen to the pick, then listen_check.py --close', flush=True)
    return cand


def take_paths(dirs, n):
    out = []
    for d in dirs: out += sorted(glob.glob(f'{d}/wav/{n:03d}.wav') + glob.glob(f'{d}/wav/{n:03d}_*.wav'))
    return out


def own(text, c):
    q = text.rstrip().endswith('?')
    cost = 0.0
    if not q and c['endr'] > 1.0:
        cost += 3.0 * (c['endr'] - 1.0) + 1.0          # a statement that ends going up
    if c['tail'] < 0.08:
        cost += 0.5                                     # last word may be clipped
    cost -= 0.3 * c['live']
    cost += 4.0 * (1 - c['acc'])
    if c.get('clar', 1.0) < 0.8:
        cost += 4.0 * (0.8 - c['clar'])                 # an unclear word (V11)
    if c.get('lastw', 1.0) < 0.15 and not q:
        cost += 1.0                                     # last word squeezed (V12)
    return cost


def jump(a, b):
    return abs(12 * np.log2(b['med'] / a['med'])) * 0.6     # semitones between neighbouring lines


def choose(texts, takes):
    """Dynamic programming over the whole read -> the index of the picked take of every line. Numbers only: no audio, no model."""
    n = len(texts)
    best = [[own(texts[0], c) for c in takes[0]]]
    back = [[None] * len(takes[0])]
    for i in range(1, n):
        row, bk = [], []
        for c in takes[i]:
            opts = [best[i - 1][k] + jump(takes[i - 1][k], c) for k in range(len(takes[i - 1]))]
            k = int(np.argmin(opts)); row.append(opts[k] + own(texts[i], c)); bk.append(k)
        best.append(row); back.append(bk)
    k = int(np.argmin(best[-1])); path = [k]
    for i in range(n - 1, 0, -1):
        k = back[i][k]; path.append(k)
    return path[::-1]


def record(line, c, all_takes):
    """one row of takes.json"""
    return dict(line=line, pick=c['path'], **{x: c[x] for x in ('acc', 'clar', 'lastw', 'med', 'live', 'endr', 'tail', 'heard')}, heard_close=c.get('heard_close'), forms_missing=c.get('forms_missing', []), prosody=c.get('prosody'), all=all_takes)


def heavy():
    """one heavy job on the machine (the voice job's machine has no lock file: it is alone there)"""
    eng = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'engine')
    if os.path.exists(os.path.join(eng, 'heavylock.py')):
        sys.path.insert(0, eng); import heavylock; heavylock.acquire('take picking (Whisper)')


def holds_cloud_picks(out_dir):
    """True when any takes*.json of OUT_DIR was written by a voice round's --collect (or cannot be read: never write over the unknown)"""
    for f in glob.glob(f'{glob.escape(out_dir)}/takes*.json'):
        try:
            if any(r.get('scored') == 'cloud' for r in json.load(open(f))): return True
        except (ValueError, AttributeError, OSError): return True
    return False


def main(argv):
    scoring = argv[:1] == ['--score']
    if scoring: argv = argv[1:]
    why = ''
    if argv[:1] == ['--local']:
        if len(argv) < 2 or not argv[1].strip() or os.path.exists(argv[1]): raise SystemExit('PICK TAKES: --local needs the reason in words, before LINES.json')
        why, argv = argv[1].strip(), argv[2:]
    if len(argv) < 3: raise SystemExit(__doc__)
    lines, out_path, dirs = argv[0], argv[1], argv[2:]
    bad = [take_dir_problem(d) for d in dirs]
    if any(bad): raise SystemExit('PICK TAKES: ' + '; '.join(b for b in bad if b))
    off = int(os.environ.get('PICK_OFFSET', '0'))   # first row's index in the full lines.json, to pick a slice (e.g. two halves in parallel)
    target = f'{out_path}/takes.json' if not off else f'{out_path}/takes_{off}.json'
    if not scoring:
        if not why: raise SystemExit('PICK TAKES: refused. The reference picks are scored in the cloud: launch_job.py PREFIX LINES.json --go, then '
                                     '--collect PICK_DIR (docs/VOICE_SPEED.md). A cloud failure is fixed in the cloud.')
        if holds_cloud_picks(out_path): raise SystemExit(f'PICK TAKES: refused. {out_path} holds cloud picks, the reference: they are not written over. Give another OUT_DIR.')
        print(f'NOT THE REFERENCE: scoring on this machine ({why}); the voice round\'s cloud picks are the reference.', flush=True)
    rows = json.load(open(lines))
    want = [int(x) for x in os.environ.get('PICK_ROWS', '').split(',') if x] or [i + off for i in range(len(rows))]
    heavy(); load_models()
    takes, counts = [], []
    for n in want:
        paths = take_paths(dirs, n)
        if not paths: raise SystemExit(f'PICK TAKES: line {n} has no takes in {dirs}: fetch the voice job output for it (wav/{n:03d}.wav)')
        cand = score_line(n, rows[n - off]['text'], paths)
        takes.append(cand); counts.append(len(paths))
        print(n, [(os.path.basename(os.path.dirname(os.path.dirname(c['path']))) + '/' + os.path.basename(c['path']), c['acc'], c['med'], c['endr']) for c in cand], flush=True)
    if scoring:
        res = dict(lines=[dict(line=n, n_takes=k, takes=[dict(c, path=os.path.basename(c['path'])) for c in cand]) for n, k, cand in zip(want, counts, takes)])
        with open(out_path + '.tmp', 'w') as f: json.dump(res, f, indent=1)
        os.replace(out_path + '.tmp', out_path)
        return
    os.makedirs(f'{out_path}/wav', exist_ok=True)
    out = []
    for i, k in enumerate(choose([r['text'] for r in rows], takes)):
        c = takes[i][k]
        shutil.copy(c['path'], f'{out_path}/wav/{i + off:03d}.wav')
        out.append(dict(record(i + off, c, takes[i]), scored='here', why=why))
    json.dump(out, open(target, 'w'), indent=1)   # two halves (PICK_OFFSET) must not overwrite each other
    for o in out:
        print(o['line'], os.path.basename(o['pick']), 'F0', o['med'], 'end', o['endr'], 'acc', o['acc'])


if __name__ == '__main__':
    main(sys.argv[1:])
