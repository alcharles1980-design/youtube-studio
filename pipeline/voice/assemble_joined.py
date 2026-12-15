"""TRIAL (14 Dec 2026, video 2): assemble the HOOK from JOINED passages instead of one clip a sentence.
Standard only on Albert's word (flaw V13); until then pipeline/voice/assemble.py is the standard. See README.md "Joined passages".

usage: python assemble_joined.py LINES.json GAPS.json OUT_DIR --passage WAV:N[:end,end,...] [--passage WAV:N ...]
  LINES.json  the video's voice/lines.json (the hook rows come first; the hook count is read from it and from visuals/spec.py)
  GAPS.json   voice/hook_gaps.json: one gap (s) after each hook sentence; the gap after the LAST sentence of a passage, and after the
              final sentence, is used as written (the passage join "gap by meaning")
  --passage   one voiced passage: its wav, the number N of hook sentences it holds, and optionally the words that END each sentence
              but the last as the transcript writes them ('billion,before'). Default: the last word of the sentence's spoken form.
              Passages are taken in order and must add up to the hook's sentences.
Splits each passage into sentences at the quietest point between sentences (Whisper word times), keeps the voice's own pause when it is
between MIN_GAP and MAX_GAP seconds (so the pitch carries across), pads or trims otherwise, joins passages with the gap by meaning,
then the same room tone / EQ / compression / -16 LUFS chain as assemble.py.
Writes OUT_DIR/hook.wav, hook_sentences.json (with 'say', the spoken form that was voiced), hook_durs.json (sentence durations 'durs'
and paragraph durations 'pdurs') and joins.json (the cut points)."""
import sys, os, json, re, subprocess, pathlib, numpy as np, soundfile as sf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hookcount import hook_count

MIN_GAP_AFTER, MAX_GAP = 0.15, 0.50     # the least own pause kept after the first hook sentence (0.30 after the others), the most
LATER_MIN = 0.30
norm = lambda w: re.sub(r"[^a-z0-9]", '', w.lower())


def load(p):
    a, sr = sf.read(p, dtype='float32'); a = a.mean(1) if a.ndim > 1 else a
    idx = np.where(np.abs(a) > 10 ** (-42 / 20))[0]
    if not len(idx): raise SystemExit(f'ASSEMBLE JOINED: {p} is silent')
    return a[max(0, idx[0] - int(.04 * sr)): idx[-1] + int(.06 * sr)], sr


def quiet(a, sr, t0, t1, rel_db=-35):
    """(start, end) of the longest quiet run inside [t0,t1]; if none, the quietest 10 ms point (zero-length)"""
    h = int(.005 * sr); n = len(a) // h
    db = 20 * np.log10(np.sqrt(np.mean(a[:n * h].reshape(n, h) ** 2, 1)) + 1e-9); thr = np.percentile(db, 95) + rel_db
    i0, i1 = max(0, int(t0 / .005)), min(n, int(t1 / .005)); best = None; run = None
    for i in range(i0, i1):
        if db[i] < thr: run = (run[0], i) if run else (i, i)
        elif run:
            if not best or run[1] - run[0] > best[1] - best[0]: best = run
            run = None
    if run and (not best or run[1] - run[0] > best[1] - best[0]): best = run
    if best: return best[0] * .005, (best[1] + 1) * .005
    i = i0 + int(np.argmin(db[i0:i1])); return i * .005, i * .005


def cut_points(a, sr, ws, ends):
    """ws = [(word, start, end)] from Whisper; ends = the word that closes each sentence but the last. -> [(quiet_start, quiet_end)]"""
    cuts, pos = [], 0
    for e in ends:
        i = next((i for i in range(pos, len(ws) - 1) if norm(ws[i][0]) == norm(e)), None)
        if i is None: raise SystemExit(f'ASSEMBLE JOINED: the word {e!r} that should end a sentence was not heard in order in the passage (heard: {" ".join(w[0] for w in ws)[:200]}): give the transcript\'s word in --passage WAV:N:end,end')
        cuts.append(quiet(a, sr, ws[i][2] - 0.12, ws[i + 1][1] + 0.04)); pos = i + 1
    return cuts


def whisper_words(a, sr):
    try:
        import librosa
        from faster_whisper import WhisperModel
    except ImportError as e: raise SystemExit(f'ASSEMBLE JOINED: needs librosa and faster-whisper to find where sentences end ({e}); pip install librosa faster-whisper')
    y = librosa.resample(a, orig_sr=sr, target_sr=16000)
    segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(y, language='en', word_timestamps=True)
    return [(w.word, w.start, w.end) for s in segs for w in s.words]


def shape_gap(orig, target_min, target_max, sr):
    d = len(orig) / sr
    if d < target_min: return np.concatenate([orig, np.zeros(int((target_min - d) * sr), np.float32)])
    if d > target_max:
        k = int(target_max / 2 * sr); return np.concatenate([orig[:k], orig[-k:]])
    return orig


def assemble(rows, gaps, passages, out, words_fn=whisper_words, master=True):
    """rows = the hook rows (p, s, sec, vis, text, say); passages = [(wav, n, ends|None)]. Returns (recs, hookd, info)."""
    if sum(n for _, n, _ in passages) != len(rows): raise SystemExit(f'ASSEMBLE JOINED: the passages hold {sum(n for _, n, _ in passages)} sentences but the hook has {len(rows)}')
    if len(gaps) < len(rows): raise SystemExit(f'ASSEMBLE JOINED: hook_gaps.json has {len(gaps)} gaps for {len(rows)} hook sentences')
    chunks, nat, own, ptype, first_of, k0 = [], [], [], [], [], 0
    sr0 = None
    for wav, n, ends in passages:
        a, sr = load(wav); sr0 = sr0 or sr
        if sr != sr0: raise SystemExit('ASSEMBLE JOINED: the passages have different sample rates')
        want = ends or [norm(re.sub(r'[^\w\s]', '', rows[k0 + j]['say']).split()[-1]) for j in range(n - 1)]
        cuts = cut_points(a, sr, words_fn(a, sr), want) if n > 1 else []
        pts = [0] + [x for c in cuts for x in c] + [len(a) / sr]
        for j in range(n):
            chunks.append(a[int(pts[2 * j] * sr): int(pts[2 * j + 1] * sr)])
            if j < n - 1: own.append(a[int(cuts[j][0] * sr): int(cuts[j][1] * sr)]); nat.append(round(cuts[j][1] - cuts[j][0], 3))
            else: own.append(None); nat.append(None)
            ptype.append('join' if j == n - 1 else 'own')
        k0 += n
    segs, recs, hookd, info, t, sr = [], [], [], [], 0.0, sr0
    for i, c in enumerate(chunks):
        c = c.copy(); f = int(.01 * sr); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f)
        if ptype[i] == 'join':
            g = np.zeros(int(gaps[i] * sr), np.float32); how = 'end' if i == len(chunks) - 1 else f'passages joined, gap by meaning {gaps[i]}'
        else:
            g = shape_gap(own[i], MIN_GAP_AFTER if i == 0 else LATER_MIN, MAX_GAP, sr); how = f'own pause {nat[i]} s -> {len(g) / sr:.3f} s'
        seg = np.concatenate([c, g.astype(np.float32)]); d = len(seg) / sr; r = rows[i]
        recs.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], say=r.get('say', r['text']), t0=round(t, 3), dur=round(d, 3)))
        hookd.append(d); segs.append(seg); t += d
        info.append(dict(sentence=i + 1, speech_s=round(len(c) / sr, 3), gap_after=round(len(g) / sr, 3), how=how, boundary_t=round(t - len(g) / sr, 3)))
    os.makedirs(out, exist_ok=True)
    sf.write(f'{out}/hook_raw.wav', np.concatenate(segs), sr)
    if master:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{out}/hook_raw.wav', '-f', 'lavfi', '-t', str(t + 2), '-i', f'anoisesrc=color=brown:amplitude=0.0012:sample_rate={sr}',
            '-filter_complex', '[0:a]highpass=f=70,equalizer=f=180:t=q:w=1:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,aecho=0.8:0.5:18:0.05[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=8[o]',
            '-map', '[o]', '-ar', '48000', f'{out}/hook.wav'], check=True, timeout=600)
    pd = {}
    for r, d in zip(rows, hookd): pd[r['p']] = pd.get(r['p'], 0) + d
    json.dump(recs, open(f'{out}/hook_sentences.json', 'w'), indent=0)
    json.dump({'lines': [r['text'] for r in rows], 'durs': hookd, 'pdurs': [pd[p] for p in sorted(pd)]}, open(f'{out}/hook_durs.json', 'w'))
    json.dump(info, open(f'{out}/joins.json', 'w'), indent=1)
    return recs, hookd, info


def main(argv):
    if len(argv) < 5 or '--passage' not in argv: sys.exit(__doc__)
    lines, gaps, out = argv[:3]
    passages = []
    for i, x in enumerate(argv):
        if x == '--passage':
            parts = argv[i + 1].split(':')
            passages.append((parts[0], int(parts[1]), parts[2].split(',') if len(parts) > 2 and parts[2] else None))
    rows_all = json.load(open(lines)); H = hook_count(rows=rows_all, spec_path=pathlib.Path(lines).resolve().parent.parent / 'visuals/spec.py')
    rows = [r for r in rows_all if r['p'] < H]
    recs, hookd, info = assemble(rows, json.load(open(gaps)), passages, out)
    print('hook', round(sum(hookd), 2)); [print(x) for x in info]


if __name__ == '__main__':
    main(sys.argv[1:])
