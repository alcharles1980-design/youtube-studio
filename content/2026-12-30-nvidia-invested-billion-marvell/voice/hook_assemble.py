#!/usr/bin/env python3
"""The HOOK alone from its takes (opening, gate 9), with directed.py's own functions: the same pick and the same raw join as the film.
From the Credo video's file (1 Jan 2027), for four reads and three joins.
  python3 content/2026-12-30-nvidia-invested-billion-marvell/voice/hook_assemble.py TAKES_DIR [--force passage=take,...] [--joins s,s,s]
TAKES_DIR/j*/{rows.json (with full_row), words.json, wav/PPP_TT.wav} = the hook-only job (hook_joined_lines.json).
Writes hook.wav, hook_mix.wav (the same raw take: no punches or effects yet), hook_sentences.json, hook_durs.json, hook_gaps.json
(silence measured after each sentence) and hook_takes.json and hook_words.json
([word as heard, start s, end s, passage], for the scene builder) into this folder."""
import json, pathlib, shutil, sys

V = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(V.parents[2] / 'pipeline/voice'))
import directed as d
import numpy as np, soundfile as sf

td = pathlib.Path(sys.argv[1])
force = dict(x.split('=') for x in sys.argv[sys.argv.index('--force') + 1].split(',')) if '--force' in sys.argv else {}
class HookDirection(d.Direction):      # the body is not directed yet: only the hook's lines are read
    def __init__(self, v, name):
        whole = d.load
        d.load = lambda p: [r for r in whole(p) if r['sec'] == 'Hook'] if pathlib.Path(p).name == 'lines.json' else whole(p)
        try: super().__init__(v, name)
        finally: d.load = whole


sys.path.insert(0, str(V.parents[2] / 'pipeline/render/engine')); import heavylock; heavylock.acquire('marvell hook assemble')
D = HookDirection(V, 'v1')
J = d.load(V / 'hook_joined_lines.json')[:4]      # four long reads, one a paragraph (the hook is about 960 characters, one generation holds 330)
def to_pauses(jd):
    """The job's word times run late (about 0.3 s) at a sentence break, so a sentence was measured from the wrong moment
    Each break moves to the real pause (0.1 s or more, within 0.5 s) before anything is measured."""
    f = jd / 'words.json'; keep = jd / 'words_as_heard.json'
    if not keep.exists(): shutil.copyfile(f, keep)
    W = d.load(keep); rows = d.load(jd / 'rows.json')
    for stem, w in W.items():
        idx = rows[int(stem.split('_')[0])]['idx']
        if len(idx) < 2: continue
        a, sr = sf.read(jd / 'wav' / f'{stem}.wav', dtype='float32'); e, _ = d.envelope(a, sr); q = e < -35; runs, i = [], 0
        while i < len(q):
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 20: runs.append((i * .005, j * .005))
            i = j + 1
        for k in range(len(w) - 1):
            if not w[k][0].rstrip().endswith('.'): continue
            near = [r for r in runs if min(abs(r[0] - w[k][2]), abs(r[1] - w[k + 1][1])) <= .5 and r[0] > w[k][1]]
            if near:
                r = min(near, key=lambda r: abs(r[1] - w[k + 1][1])); print(f'{stem}: break {w[k][2]:.2f} -> {r[0]:.2f}-{r[1]:.2f}')
                w[k][2] = round(r[0] + .05, 3); w[k + 1][1] = round(r[1], 3)
    f.write_text(json.dumps(W))


for jd in sorted(td.glob('j*')): to_pauses(jd); (jd / 'analysis.json').unlink(missing_ok=True)
res = d.by_words(d.analyse(td, J, D.lines), J)
chosen = d.pick(res, J, D, 'A', {int(k): t for k, t in force.items()})
cut_off = []
W = []
audio, sr, rows = d.join_raw(chosen, J, D, words=W, cut=cut_off)
WANT = [float(x) for x in sys.argv[sys.argv.index('--joins') + 1].split(',')] if '--joins' in sys.argv else [.32, .40, .45]      # s: the pause at each of the three joins between reads


def tighten(audio, sr, rows, W, n, want):
    """The silence where read n and read n+1 meet, set to `want` s: excess cut out of its middle, or silence of the same room put in. No voice is touched."""
    q = next(b for a, b in zip(rows, rows[1:]) if a['passage'] == n and b['passage'] != n); e, _ = d.envelope(audio, sr)
    c = int(q['t0'] * 200); near = [i for i in range(max(0, c - 120), min(len(e), c + 120)) if e[i] < -38]
    if not near: raise SystemExit(f'HOOK: no silence at join {n}')
    runs = []
    for i in near:
        if runs and i == runs[-1][1] + 1: runs[-1][1] = i
        else: runs.append([i, i])
    lo, hi = max(runs, key=lambda r: r[1] - r[0])
    extra = (hi - lo + 1) * .005 - want
    m = (lo + hi + 1) * .0025; f = int(.008 * sr); r = np.linspace(0, 1, f, dtype='float32')
    print(f'join {n}: silence {(hi - lo + 1) * .005:.3f} s at {m:.2f} s -> {want} s')
    if abs(extra) < .02: return audio, rows
    if extra > 0:
        a0, a1 = int((m - extra / 2) * sr), int((m + extra / 2) * sr)
        left, right = audio[:a0 + f].copy(), audio[a1:].copy(); left[-f:] = left[-f:] * (1 - r) + right[:f] * r
        out = np.concatenate([left, right[f:]])
    else:
        add = int(-extra * sr); mid = int(m * sr); half = int((hi - lo) * .0025 * sr)
        tile = audio[mid - half: mid + half]; fill = np.tile(tile, add // len(tile) + 1)[:add]
        out = np.concatenate([audio[:mid], fill, audio[mid:]])
    cut = (len(audio) - len(out)) / sr; seen = False; prev = None
    for x in rows:
        if x is q: seen = True; end = x['t0'] + x['dur']; x['t0'] = round(m - extra / 2 + .02, 3); x['dur'] = round(end - cut - x['t0'], 3); prev['dur'] = round(x['t0'] - prev['t0'], 3)
        elif seen: x['t0'] = round(x['t0'] - cut, 3)
        prev = x
    for w in W:
        if w[3] > n: w[1], w[2] = round(w[1] - cut, 3), round(w[2] - cut, 3)
    quiet0, quiet1 = m - extra / 2 - want / 2, m - extra / 2 + want / 2
    for w in W:      # the job's word times run late: no word lies in the silence
        if w[3] == n and w[2] > quiet0: w[2] = round(quiet0, 3)
        elif w[3] == n + 1 and w[1] < quiet1: w[1] = round(quiet1, 3)
    return out, rows


for n, want in enumerate(WANT): audio, rows = tighten(audio, sr, rows, W, n, want)
# (1 Jan 2027, voice-producer) Pauses INSIDE a read that the ear would catch: sentence row -> seconds of quiet before it. Only quiet is cut or added; no voice is touched.
PAUSES = {4: .30}


def set_pause(audio, sr, rows, W, k, want):
    """The quiet before sentence row k set to `want` s: excess cut from its middle, or the engine's own quiet (d.room) put in there."""
    q = rows[k]; e, _ = d.envelope(audio, sr); c = int(q['t0'] * 200); quiet = e < -38; runs, i = [], max(0, c - 120)
    while i < min(len(e), c + 120):
        j = i
        while j < len(e) and quiet[j]: j += 1
        if j - i >= 10: runs.append((i, j))
        i = j + 1
    if not runs: raise SystemExit(f'HOOK: no silence before row {k}')
    lo, hi = min(runs, key=lambda r: max(0, r[0] - c, c - r[1]))
    extra = (hi - lo) * .005 - want; m = (lo + hi) * .0025; f = int(.008 * sr); r = np.linspace(0, 1, f, dtype='float32')
    print(f'row {k}: silence {(hi - lo) * .005:.3f} s at {m:.2f} s -> {want} s')
    if extra > 0:
        a0, a1 = int((m - extra / 2) * sr), int((m + extra / 2) * sr)
        left, right = audio[:a0 + f].copy(), audio[a1:]; left[-f:] = left[-f:] * (1 - r) + right[:f] * r
        out = np.concatenate([left, right[f:]])
    else:
        mid = int(m * sr); out = np.concatenate([audio[:mid], d.room([audio], sr, -extra), audio[mid:]])
    delta = (len(out) - len(audio)) / sr; end = q['t0'] + q['dur'] + delta; centre = (lo * .005) + want / 2
    q['t0'] = round(centre + .02, 3); q['dur'] = round(end - q['t0'], 3); rows[k - 1]['dur'] = round(q['t0'] - rows[k - 1]['t0'], 3)
    for x in rows[k + 1:]: x['t0'] = round(x['t0'] + delta, 3)
    for w in W:
        if w[1] >= m: w[1], w[2] = round(w[1] + delta, 3), round(w[2] + delta, 3)
        elif w[2] > lo * .005: w[2] = round(lo * .005, 3)
    for w in W:      # no word lies in the pause
        if lo * .005 <= w[1] < lo * .005 + want: w[2], w[1] = round(max(w[2], lo * .005 + want + .05), 3), round(lo * .005 + want, 3)
    return out, rows


for k, want in PAUSES.items(): audio, rows = set_pause(audio, sr, rows, W, k, want)
(V / 'hook_words.json').write_text(json.dumps({'words': W}, ensure_ascii=False))
g, over = d.one_gain(audio, sr, V / 'hook.wav')
if abs(-16 - d.lufs(V / 'hook.wav')) > .2:      # the limiter takes a little off: the same one gain, raised by the difference
    g, over = d.one_gain(audio, sr, V / 'hook.wav', g - 16 - d.lufs(V / 'hook.wav'))
shutil.copyfile(V / 'hook.wav', V / 'hook_mix.wav')
# the job's word times can be late: a sentence boundary that is not in a pause moves to a pause of 0.12 s or more within 0.45 s of it (the sound is not touched)
a, sr2 = sf.read(V / 'hook.wav', dtype='float32')
e, _ = d.envelope(a, sr2)
quiet, runs, i = e < -38, [], 0
while i < len(e):
    j = i
    while j < len(e) and quiet[j]: j += 1
    if j - i >= 24: runs.append((i * .005, j * .005))
    i = j + 1
for p, q in zip(rows, rows[1:]):
    t = q['t0']
    if any(x <= t <= y for x, y in runs): continue
    near = [(x + y) / 2 for x, y in runs if abs((x + y) / 2 - t) <= .45]
    if not near: continue
    m = round(min(near, key=lambda c: abs(c - t)), 3); end = q['t0'] + q['dur']
    print(f'boundary {t} -> {m} (a pause)'); p['dur'] = round(m - p['t0'], 3); q['t0'], q['dur'] = m, round(end - m, 3)
(V / 'hook_sentences.json').write_text(json.dumps(rows, indent=0, ensure_ascii=False))
pd = {}
for r in rows: pd[r['p']] = pd.get(r['p'], 0) + r['dur']
(V / 'hook_durs.json').write_text(json.dumps({'lines': [r['text'] for r in rows], 'durs': [r['dur'] for r in rows], 'pdurs': [pd[p] for p in sorted(pd)]}))
gaps = []
for r in rows:     # quiet run around the sentence's end
    mid = min(len(e) - 1, int((r['t0'] + r['dur']) * 200))
    quiet = e < -38
    near = [i for i in range(max(0, mid - 100), min(len(e), mid + 100)) if quiet[i]]
    if not near: gaps.append(0.0); continue
    i = min(near, key=lambda k: abs(k - mid)); lo = hi = i
    while lo > 0 and quiet[lo - 1]: lo -= 1
    while hi + 1 < len(e) and quiet[hi + 1]: hi += 1
    gaps.append(round((hi - lo + 1) * .005, 2))
(V / 'hook_gaps.json').write_text(json.dumps(gaps))
(V / 'hook_takes.json').write_text(json.dumps([dict(passage=t['row'], take=k, acc=t['acc'], clarity=t['clarity'], breaths=t['loud_breaths'], level=t['level'],
                                                   scraps=t.get('scraps', [])) for k, t in chosen], indent=1))
print(f'{len(rows)} sentences, {len(audio) / sr:.1f} s, gain {g:+.2f} dB, limiter {over:.5%}, -> {d.lufs(V / "hook.wav")} LUFS')
print('gaps', gaps)
print('scraps cut', cut_off)
for k, t in chosen: print(t['row'], k, t['acc'], t['minp'], t['clarity'], t.get('scraps'))
