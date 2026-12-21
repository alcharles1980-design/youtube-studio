#!/usr/bin/env python3
"""Join check for flaw V13 (a sentence-by-sentence read sounds pasted): measure every sentence join inside the hook.
Added 15 Dec 2026 (coach, first run), from the V13 row's own check column in channel/SCRIPT_FLAWS.md ("measure the pitch jump and
gap at every join"), which until now was done once by hand (content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_voice_trial_joined.md).

  python3 pipeline/qa/join_check.py content/<folder>                     (reads voice/hook.wav and voice/hook_sentences.json)
  python3 pipeline/qa/join_check.py NARRATION.wav SENTENCES.json [--json]

SENTENCES.json is the file the voice step writes (pipeline/voice/assemble.py and assemble_joined.py): a list of rows with t0 and dur in
seconds, dur including the pause after the sentence, so join i is at the next row's t0. Use the narration WITHOUT effects (hook.wav, not
hook_mix.wav): a whoosh or a hit in the pause is not the voice.

At every join it measures (a) the silent gap in seconds (frames 35 dB under the loud part of the file, around the join) and (b) the
pitch step in semitones: the median pitch of the last 0.3 s of voiced sound before the gap against the first 0.3 s after it (plain
autocorrelation on 40 ms frames, numpy only). It also prints the step between the median pitch of the two whole sentences (the level).
Verdict: WARN only, never a FAIL, until Albert sets a standard for V13 (the joined read is on trial). The numbers are printed beside
the two reference reads in join_refs.json and the file is called "pasted-like" or "joined-like" by which it is closer to.
Pitch is a proxy, not a listen: a narrator who stresses the first word of a sentence jumps there inside one generation too."""
import json, pathlib, sys, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REFS = HERE / 'join_refs.json'
FS = 16000                    # analysis rate
FRAME, HOP = 0.040, 0.010     # pitch frames
EDGE = 0.30                   # seconds of voiced sound each side of a join
LOOK = 1.00                   # how far from the gap to look for that voiced sound
FMIN, FMAX = 60.0, 400.0


def read_wav(path):
    """-> (mono float32 at FS). 16-bit or 32-bit PCM WAV through the standard library; soundfile when present for anything else."""
    try:
        with wave.open(str(path)) as w:
            n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
            raw = w.readframes(n)
        if sw == 2: a = np.frombuffer(raw, '<i2').astype(np.float32) / 32768
        elif sw == 4: a = np.frombuffer(raw, '<i4').astype(np.float32) / 2147483648
        else: raise wave.Error(f'{sw * 8}-bit')
        a = a.reshape(-1, ch).mean(1)
    except wave.Error:
        import soundfile as sf
        a, sr = sf.read(str(path), dtype='float32'); a = a.mean(1) if a.ndim > 1 else a
    if sr != FS:                                  # linear-interpolation resample (pitch below 400 Hz survives it)
        t = np.arange(int(len(a) * FS / sr)) / FS
        a = np.interp(t, np.arange(len(a)) / sr, a).astype(np.float32)
    return a


def frame_db(a):
    h = int(HOP * FS); n = len(a) // h
    return 20 * np.log10(np.sqrt(np.mean(a[:n * h].reshape(n, h) ** 2, 1)) + 1e-9)


def pitch_track(a):
    """-> f0 per HOP frame (Hz, nan where unvoiced). Autocorrelation; the shortest lag whose peak is within 15% of the best (no octave-down errors)."""
    fl, h = int(FRAME * FS), int(HOP * FS); n = max(0, (len(a) - fl) // h + 1)
    if not n: return np.array([])
    idx = np.arange(fl)[None, :] + h * np.arange(n)[:, None]
    fr = a[idx] * np.hanning(fl)[None, :]
    fr = fr - fr.mean(1, keepdims=True)
    spec = np.fft.rfft(fr, 2 * fl, axis=1)
    ac = np.fft.irfft(np.abs(spec) ** 2, axis=1)[:, :fl]
    win_ac = np.correlate(np.hanning(fl), np.hanning(fl), 'full')[fl - 1:]          # undo the window's taper
    ac = ac / np.maximum(win_ac[None, :], 1e-3 * win_ac[0])
    r0 = ac[:, :1]; r = ac / np.maximum(r0, 1e-12)
    lo, hi = int(FS / FMAX), int(FS / FMIN)
    seg = r[:, lo:hi]
    best = seg.max(1)
    f0 = np.full(n, np.nan)
    db = 20 * np.log10(np.sqrt(np.maximum(r0[:, 0], 0) / fl) + 1e-9)
    loud = db > (np.percentile(db, 95) - 30)
    for i in np.where((best > 0.45) & loud)[0]:
        s = seg[i]
        pk = [k for k in range(1, len(s) - 1) if s[k] >= s[k - 1] and s[k] >= s[k + 1] and s[k] >= 0.85 * best[i]]
        k = pk[0] if pk else int(np.argmax(s))
        if 0 < k < len(s) - 1:                                   # parabolic refinement
            y0, y1, y2 = s[k - 1], s[k], s[k + 1]; d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) if (y0 - 2 * y1 + y2) else 0
        else: d = 0
        f0[i] = FS / (lo + k + d)
    return f0


def gap_at(db, b, expect, rel_db=35):
    """-> (gap_start, gap_end) s: the longest quiet run near boundary b (the next sentence's t0). Quiet = rel_db under the file's loud frames."""
    thr = np.percentile(db, 95) - rel_db
    i0, i1 = max(0, int((b - max(expect, 0) - 0.6) / HOP)), min(len(db), int((b + 0.3) / HOP))
    runs, run = [], None
    for i in range(i0, i1):
        if db[i] < thr: run = (run[0], i) if run else (i, i)
        elif run: runs.append(run); run = None
    if run: runs.append(run)
    runs = [r for r in runs if (r[1] + 1) * HOP >= b - max(expect, 0) - 0.3 and r[0] * HOP <= b + 0.2]   # the pause that belongs to this join
    if not runs: return b, b
    r = max(runs, key=lambda r: r[1] - r[0])
    return r[0] * HOP, (r[1] + 1) * HOP


def edge_pitch(f0, t_from, t_to, side):
    """Median f0 of the EDGE seconds of voiced frames nearest the gap, looking LOOK seconds away from it. side 'before' or 'after'."""
    i0, i1 = max(0, int(t_from / HOP)), min(len(f0), int(t_to / HOP))
    v = [x for x in f0[i0:i1] if not np.isnan(x)]
    need = int(round(EDGE / HOP))
    v = v[-need:] if side == 'before' else v[:need]
    return (float(np.median(v)), len(v)) if len(v) >= 5 else (None, len(v))


def st(a, b): return None if not a or not b else 12 * np.log2(b / a)


def measure(wav, rows):
    """-> list of join dicts. rows = the sentence rows (t0, dur) in order, on the wav's own clock."""
    a = read_wav(wav); db = frame_db(a); f0 = pitch_track(a)
    out = []
    for i in range(len(rows) - 1):
        r, n = rows[i], rows[i + 1]
        b = float(n['t0'])                    # the pause sits just before the next sentence's t0 (dur includes it)
        g0, g1 = gap_at(db, b, 0.6)
        p_before, nb = edge_pitch(f0, g0 - LOOK, g0, 'before')
        p_after, na = edge_pitch(f0, g1, g1 + LOOK, 'after')
        lv0 = f0[int(float(r['t0']) / HOP): int(g0 / HOP)]; lv1 = f0[int(g1 / HOP): int((float(n['t0']) + float(n['dur'])) / HOP)]
        lv0, lv1 = lv0[~np.isnan(lv0)], lv1[~np.isnan(lv1)]
        level = st(float(np.median(lv0)) if len(lv0) else None, float(np.median(lv1)) if len(lv1) else None)
        step = st(p_before, p_after)
        out.append(dict(join=i + 1, at_s=round(b, 3), gap_s=round(g1 - g0, 3),
                        pitch_before_hz=None if p_before is None else round(p_before, 1), pitch_after_hz=None if p_after is None else round(p_after, 1),
                        step_st=None if step is None else round(float(step), 2), level_step_st=None if level is None else round(float(level), 2),
                        voiced_frames=(nb, na)))
    return out


def summary(joins):
    g = [j['gap_s'] for j in joins]; s = [abs(j['step_st']) for j in joins if j['step_st'] is not None]
    l = [abs(j['level_step_st']) for j in joins if j['level_step_st'] is not None]
    m = lambda x: round(float(np.mean(x)), 2) if x else None
    return dict(joins=len(joins), mean_gap_s=m(g), mean_abs_step_st=m(s), max_abs_step_st=round(max(s), 2) if s else None, mean_abs_level_step_st=m(l))


# A measure is used for the verdict only where the two references separate on it (pasted above joined). On the first two files
# (15 Dec 2026) the edge step did NOT separate them (a sentence end falls and the next start rises in one generation too), so the
# verdict there rests on the gap and the whole-sentence level step, the two that did; the edge step is still printed at every join.
MEASURES = (('mean_gap_s', 'gap'), ('mean_abs_step_st', 'edge pitch step'), ('mean_abs_level_step_st', 'sentence level step'))


def verdict(summ, refs=None):
    """-> (label, lines). label 'pasted-like', 'joined-like' or 'cannot say'. Always a WARN: Albert has not set a standard for V13."""
    refs = refs or json.loads(REFS.read_text())
    P, J = refs['pasted']['summary'], refs['joined']['summary']
    pos, lines, used = [], [], []
    for key, name in MEASURES:
        x, p, j = summ.get(key), P.get(key), J.get(key)
        if x is None or p is None or j is None: lines.append(f'  {name}: not measured'); continue
        if p - j <= 0.02:
            lines.append(f'  {name}: this file {x}; the references do not separate on it (pasted {p}, joined {j}): not used'); continue
        q = (x - j) / (p - j); pos.append(q); used.append(key)
        lines.append(f'  {name}: this file {x}; pasted reference {p}, joined reference {j} -> {"nearer pasted" if q > 0.5 else "nearer joined"}')
    if not any(k != 'mean_gap_s' for k in used):          # a pause alone is a choice in hook_gaps.json, not a sign of one generation
        lines.append('  no pitch measure could be compared: the gap alone cannot tell a joined read from a pasted one'); return 'cannot say', lines
    return ('pasted-like' if np.mean(pos) > 0.5 else 'joined-like'), lines


def report(wav, sent, as_json=False):
    rows = json.loads(pathlib.Path(sent).read_text())
    joins = measure(wav, rows); summ = summary(joins); label, why = verdict(summ)
    refs = json.loads(REFS.read_text())
    if as_json: return label, json.dumps(dict(file=str(wav), joins=joins, summary=summ, verdict=label), indent=1)
    L = [f'join_check: {wav} ({len(rows)} sentences, {len(joins)} joins)']
    for j in joins:
        L.append(f"  join {j['join']} at {j['at_s']:.2f} s: gap {j['gap_s']:.2f} s, pitch {j['pitch_before_hz']} -> {j['pitch_after_hz']} Hz, "
                 f"step {j['step_st'] if j['step_st'] is not None else 'n/a'} st (edge {EDGE} s voiced, {j['voiced_frames'][0]}/{j['voiced_frames'][1]} frames), "
                 f"level step {j['level_step_st']} st")
    L.append(f"  summary: mean gap {summ['mean_gap_s']} s, mean |step| {summ['mean_abs_step_st']} st, max |step| {summ['max_abs_step_st']} st, "
             f"mean |level step| {summ['mean_abs_level_step_st']} st")
    for k in ('pasted', 'joined'):
        s = refs[k]['summary']
        L.append(f"  reference {k}: mean gap {s['mean_gap_s']} s, mean |step| {s['mean_abs_step_st']} st, max |step| {s['max_abs_step_st']} st, "
                 f"mean |level step| {s['mean_abs_level_step_st']} st ({refs[k]['what']})")
    L += why
    tail = ' (flaw V13: a sentence-by-sentence read; voice whole passages in one generation, pipeline/voice/assemble_joined.py)' if label == 'pasted-like' else ''
    L.append(f'WARN join_check: {label}{tail}. A warning only: Albert has not set a standard for V13; {refs["basis"]}')
    return label, '\n'.join(L)


def for_folder(folder):
    """(label, text) for a video folder's hook, or (None, reason) when the narration or its timings are not here."""
    v = pathlib.Path(folder) / 'voice'
    if not (v / 'hook.wav').exists() or not (v / 'hook_sentences.json').exists():
        return None, f'join_check: no voice/hook.wav with voice/hook_sentences.json in {folder}: joins not measured (V13)'
    return report(v / 'hook.wav', v / 'hook_sentences.json')


def main(argv):
    as_json = '--json' in argv; argv = [x for x in argv if x != '--json']
    if len(argv) == 1 and pathlib.Path(argv[0]).is_dir(): label, text = for_folder(argv[0])
    elif len(argv) == 2: label, text = report(argv[0], argv[1], as_json)
    else: sys.exit(__doc__)
    print(text)
    return 0                     # WARN only, never a failure, until Albert sets the V13 standard


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
