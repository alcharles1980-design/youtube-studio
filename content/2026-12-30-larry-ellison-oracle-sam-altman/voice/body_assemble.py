#!/usr/bin/env python3
"""The BODY from its takes, picked and joined with directed.py's own functions (raw chain). The hook files stay as filmed: the hook's last take is
only the passage the first body passage is matched to (pitch, level, tone). Method and code from the Credo body's body_assemble.py (1 Jan 2027).
  python3 content/<video>/voice/body_assemble.py TAKES_DIR [--force passage=take,...]
Run once with --pauses-only BEFORE body_cloud.py analyse (moving the word times throws away any measure made before).
TAKES_DIR/j1..j6 = `directed.py fetch --name obv1` (later retake jobs j7.. too), measured by body_cloud.py; TAKES_DIR/j0 = the hook's last passage take
(rows.json, words.json, wav/000_01.wav = voice/v1/takes hook_takes.tar j1/wav/001_01.wav). Passage numbers are those of obv1_joined_lines.json (3 = the
first body passage). Writes body.wav, body_sentences.json, sentences.json (hook rows + body rows, body times from 0), narration.wav (hook + body),
narration_words.json (video time), body_passages.json, body_joins.json, body_takes.json."""
import json, pathlib, shutil, subprocess, sys

V = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(V.parents[2] / 'pipeline/voice'))
sys.path.insert(0, str(V.parents[2] / 'pipeline/render/engine'))
import directed as d
import numpy as np, soundfile as sf
import re
from num2words import num2words
_t = d.toks          # a year of the 1900s is heard as "nineteen ninety-one", not as a count
d.toks = lambda s: _t(re.sub(r'\b19\d\d\b', lambda m: num2words(int(m.group(0)), to='year'), s.replace('1,200', 'twelve hundred')))

td = pathlib.Path(sys.argv[1])
force = dict(x.split('=') for x in sys.argv[sys.argv.index('--force') + 1].split(',')) if '--force' in sys.argv else {}
if '--force-file' in sys.argv: force = {**d.load(sys.argv[sys.argv.index('--force-file') + 1]), **force}
import heavylock; heavylock.acquire('oracle body assemble')


def to_pauses(jd):
    """The job's word times run late at a sentence break: each break moves to the real pause (0.1 s or more, within 0.5 s) before anything is measured.
    Done once: the corrected words.json is kept beside words_as_heard.json."""
    f = jd / 'words.json'; keep = jd / 'words_as_heard.json'
    if keep.exists() or not f.exists(): return
    shutil.copyfile(f, keep); (jd / 'analysis.json').unlink(missing_ok=True)
    W = d.load(keep); rows = d.load(jd / 'rows.json')
    for stem, w in W.items():
        if len(rows[int(stem.split('_')[0])]['idx']) < 2: continue
        a, sr = sf.read(jd / 'wav' / f'{stem}.wav', dtype='float32'); e, _ = d.envelope(a, sr); q = e < -35; runs, i = [], 0
        while i < len(q):
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 20: runs.append((i * .005, j * .005))
            i = j + 1
        for k in range(len(w) - 1):
            if not w[k][0].rstrip().endswith(('.', '?')): continue
            near = [r for r in runs if min(abs(r[0] - w[k][2]), abs(r[1] - w[k + 1][1])) <= .5 and r[0] > w[k][1]]
            if near:
                r = min(near, key=lambda r: abs(r[1] - w[k + 1][1])); w[k][2] = round(r[0] + .05, 3); w[k + 1][1] = round(r[1], 3)
    f.write_text(json.dumps(W))


for jd in sorted(td.glob('j*')): to_pauses(jd)
if '--pauses-only' in sys.argv: raise SystemExit('word times moved to the real pauses: now measure (body_cloud.py analyse)')
D = d.Direction(V, 'obv1')
ALL = d.load(V / 'obv1_joined_lines.json')
J = d.load(td / 'j0/rows.json') + ALL[3:]     # the hook's last passage (rows 2-4, one generation) first, then every body passage
assert J[0]['idx'] == [2, 3, 4] and J[1]['idx'][0] == 5
res = d.by_words(d.analyse(td, J, D.lines), J)
fix = {int(k) - 2: t for k, t in force.items()}
fix[0] = next(k for k, t in res.items() if t['row'] == 0)
chosen = d.pick(res, J, D, 'A', fix)[1:]
cut_off, W = [], []
audio, sr, rows = d.join_raw(chosen, J, D, words=W, cut=cut_off)

# (1 Jan 2027) the story's turns get a breath of 0.8 s, from the FIRST pass (Credo's first pass had too few long pauses). Numbers are lines.json rows
# (body row = lines.json row - 5): each chapter's start and the sentences where the thought changes. Only quiet is added; no voice is touched.
TURNS = [11, 22, 34, 40, 43, 49, 59, 67, 74, 91, 104, 110, 113, 123, 143, 156, 160, 171]      # (2 Jan 2027) rows after 100 moved up by one: paragraph 35 has four sentences
BREATHE = [t - 5 for t in TURNS]
for k in BREATHE:
    q = rows[k]; assert k > 0
    e, _ = d.envelope(audio, sr); c = int(q['t0'] * 200); quiet = e < -38; runs, i = [], max(0, c - 120)
    while i < min(len(e), c + 120):
        j = i
        while j < len(e) and quiet[j]: j += 1
        if j - i >= 10: runs.append((i, j))
        i = j + 1
    lo, hi = min(runs, key=lambda r: (max(0, r[0] - c, c - r[1]), r[0] - r[1]))
    add = .8 - (hi - lo) * .005
    if add <= 0: continue
    m = (lo + hi) * .0025; mid = int(m * sr); gap = d.room([audio], sr, add); audio = np.concatenate([audio[:mid], gap, audio[mid:]]); add = len(gap) / sr
    end = q['t0'] + q['dur'] + add; q['t0'] = round(m + add / 2, 3); q['dur'] = round(end - q['t0'], 3)
    rows[k - 1]['dur'] = round(q['t0'] - rows[k - 1]['t0'], 3)
    for x in rows[k + 1:]: x['t0'] = round(x['t0'] + add, 3)
    for w in W:
        if w[1] >= m: w[1], w[2] = round(w[1] + add, 3), round(w[2] + add, 3)
        elif w[2] > lo * .005: w[2] = round(max(w[1], lo * .005), 3)

# a sentence break inside one read with under 0.2 s of quiet is widened to 0.3 s with the engine's own quiet (v7.63); no voice is touched
widened = []
for k in range(1, len(rows)):
    if rows[k]['passage'] != rows[k - 1]['passage']: continue
    q = rows[k]; e, _ = d.envelope(audio, sr); c = int(q['t0'] * 200); quiet = e < -38; runs, i = [], max(0, c - 120)
    while i < min(len(e), c + 120):
        j = i
        while j < len(e) and quiet[j]: j += 1
        if j - i >= 10: runs.append((i, j))
        i = j + 1
    if not runs: widened.append((k, None)); continue
    lo, hi = min(runs, key=lambda r: (max(0, r[0] - c, c - r[1]), r[0] - r[1]))
    have = (hi - lo) * .005
    if have >= .2: continue
    add = .3 - have; m = (lo + hi) * .0025; mid = int(m * sr)
    gap = d.room([audio], sr, add); audio = np.concatenate([audio[:mid], gap, audio[mid:]]); add = len(gap) / sr
    end = q['t0'] + q['dur'] + add; q['t0'] = round(m + add / 2, 3); q['dur'] = round(end - q['t0'], 3)
    rows[k - 1]['dur'] = round(q['t0'] - rows[k - 1]['t0'], 3)
    for x in rows[k + 1:]: x['t0'] = round(x['t0'] + add, 3)
    for w in W:
        if w[1] >= m: w[1], w[2] = round(w[1] + add, 3), round(w[2] + add, 3)
        elif w[2] > lo * .005: w[2] = round(max(w[1], lo * .005), 3)
    widened.append((k, round(have, 2)))

# the pause from the hook into the body: 0.76 s between chapters, counting the quiet already at the hook's end and the first take's lead
hook, hsr = sf.read(V / 'hook.wav', dtype='float32'); assert hsr == 48000
he, _ = d.envelope(hook, hsr); tail = float(np.argmax(he[::-1] > -42) * .005)
ae, _ = d.envelope(audio, sr); lead = float(np.argmax(ae > -42) * .005)
pre = round(max(0.0, .76 - tail - lead), 3)
if pre:
    gap = d.room([audio], sr, pre); audio = np.concatenate([gap, audio]); pre = len(gap) / sr
    rows[0]['dur'] = round(rows[0]['dur'] + pre, 3)
    for x in rows[1:]: x['t0'] = round(x['t0'] + pre, 3)
    for w in W: w[1], w[2] = round(w[1] + pre, 3), round(w[2] + pre, 3)

# one constant gain, to the hook's own loudness
target = d.lufs(V / 'hook.wav')
g, over = d.one_gain(audio, sr, V / 'body.wav')
if abs(target - d.lufs(V / 'body.wav')) > .15: g, over = d.one_gain(audio, sr, V / 'body.wav', g + target - d.lufs(V / 'body.wav'))

# sentence boundaries that are not in a pause move to one of 0.12 s or more within 0.45 s (the sound is not touched)
a, sr2 = sf.read(V / 'body.wav', dtype='float32'); e, _ = d.envelope(a, sr2)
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
    p['dur'] = round(m - p['t0'], 3); q['t0'], q['dur'] = m, round(end - m, 3)
rows[-1]['dur'] = round(len(a) / sr2 - rows[-1]['t0'], 3)
for r in rows: r['passage'] += 2             # back to obv1_joined_lines numbering

H = len(hook) / hsr
hook_rows = d.load(V / 'hook_sentences.json')
hw = d.load(V / 'hook_words.json')['words']
(V / 'body_sentences.json').write_text(json.dumps(rows, indent=0, ensure_ascii=False))
(V / 'sentences.json').write_text(json.dumps(hook_rows + rows, indent=0, ensure_ascii=False))
(V / 'narration_words.json').write_text(json.dumps({'note': 'video time (hook first); [word as heard, start s, end s, passage]',
    'words': hw + [[w[0], round(w[1] + H, 3), round(w[2] + H, 3), w[3] + 2] for w in W]}, ensure_ascii=False))
body, bsr = sf.read(V / 'body.wav', dtype='float32')
sf.write(V / 'narration.wav', np.concatenate([hook, body]), 48000, subtype='PCM_16')
(V / 'body_passages.json').write_text(json.dumps({'passages': [dict(passage=k, idx=j['idx'], say=j['say']) for k, j in enumerate(ALL) if k >= 3]}, indent=0))
(V / 'body_joins.json').write_text(json.dumps([dict(sentence=n + 1, boundary_t=round(r['t0'] + r['dur'], 3), how='raw takes joined') for n, r in enumerate(rows)], indent=1))
(V / 'body_takes.json').write_text(json.dumps([dict(passage=t['row'] + 2, take=k, acc=t['acc'], minp=t['minp'], clarity=t['clarity'], breaths=t['loud_breaths'],
    level=t['level'], scraps=t.get('scraps', [])) for k, t in chosen], indent=1))
print(f'{len(rows)} body sentences, {len(a) / sr2:.1f} s, hook {H:.1f} s, gain {g:+.2f} dB, {d.lufs(V / "body.wav")} LUFS (hook {target}), limiter {over:.5%}')
print('lead-in quiet added', pre, '| widened', widened, '| scraps cut', cut_off)
bad = [(t['row'] + 2, k, t['acc'], t['minp']) for k, t in chosen if t['acc'] < .99]
print('picked takes under 0.99 heard:', bad)
