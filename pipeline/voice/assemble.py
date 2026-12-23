"""Assemble Chatterbox sentence clips with natural pauses.
usage: python assemble.py LINES.json WAV_DIR OUT_DIR [HOOK_PARAGRAPHS]
The hook count is read from the video's own files (visuals/spec.py HOOK_PARAGRAPHS beside voice/lines.json, and the Hook rows of
LINES.json); the optional argument must agree with them. There is no default (a wrong count builds a wrong body silently).
writes OUT_DIR/hook.wav, body.wav (mastered, -16 LUFS), sentences.json and hook_durs.json (timings for the renderer;
copy those two JSON files into the video folder's voice/)."""
import os, json, numpy as np, soundfile as sf, subprocess, sys, os
LINES, WAV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hookcount import hook_count
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'engine')); import heavylock; heavylock.acquire('voice assemble')      # Q12
rows = json.load(open(LINES))
if not rows: sys.exit('ASSEMBLE: ' + LINES + ' has no sentences: run prep_lines.py on the script first')
HOOK = hook_count(rows=rows, spec_path=os.path.join(os.path.dirname(os.path.abspath(LINES)), '..', 'visuals', 'spec.py'), override=int(sys.argv[4]) if len(sys.argv) > 4 else None)
os.makedirs(OUT, exist_ok=True)
_g = os.path.join(os.path.dirname(os.path.abspath(LINES)), 'hook_gaps.json')
HOOK_GAPS = json.load(open(_g)) if os.path.exists(_g) else None
def load(i):
    a, sr = sf.read(f'{WAV}/{i:03d}.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    thr = 10 ** (-42 / 20); idx = np.where(np.abs(a) > thr)[0]
    if len(idx): a = a[max(0, idx[0] - int(.04 * sr)): idx[-1] + int(.06 * sr)]
    return a, sr
out = {'hook': [], 'body': []}; t = {'hook': 0.0, 'body': 0.0}; recs = []; hookd = []
for i, r in enumerate(rows):
    part = 'hook' if r['p'] < HOOK else 'body'
    a, sr = load(i)
    nxt = rows[i + 1] if i + 1 < len(rows) else None
    words = len(r['text'].split())
    pause = 0.30
    if r['text'].rstrip().endswith(('?', ':')): pause += 0.15
    if words <= 6: pause += 0.15
    if nxt is None or nxt['p'] != r['p']: pause += 0.30
    if nxt is not None and nxt['sec'] != r['sec']: pause += 0.75
    if part == 'hook':   # hook gaps follow the meaning (13 Dec 2026): short when the next line continues the thought,
        # longer at a turn; voice/hook_gaps.json (list, one per line) overrides. Never one fixed gap: it sounds pasted.
        nt = (nxt['text'].lower() if nxt else '')
        cont = nt.startswith(('and ', 'in fact', 'that', 'so ', 'but ', 'what they', 'which', 'when'))
        pause = 0.18 if cont else 0.36
        if r['text'].rstrip().endswith('?'): pause += 0.15
        if HOOK_GAPS and i < len(HOOK_GAPS): pause = HOOK_GAPS[i]
    seg = np.concatenate([a, np.zeros(int(sr * pause), np.float32)])
    d = len(seg) / sr
    if part == 'hook': hookd.append(d)
    recs.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], say=r.get('say', r['text']), t0=round(t[part] + (1000 if part == 'body' else 0), 3), dur=round(d, 3)))
    out[part].append(seg); t[part] += d
for part in out:
    if not out[part]: continue
    sf.write(f'{OUT}/{part}_raw.wav', np.concatenate(out[part]), sr)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/{part}_raw.wav', '-f', 'lavfi', '-t', str(t[part] + 2), '-i', f'anoisesrc=color=brown:amplitude=0.0012:sample_rate={sr}',
        '-filter_complex', '[0:a]highpass=f=70,equalizer=f=180:t=q:w=1:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,aecho=0.8:0.5:18:0.05[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=8[o]',
        '-map', '[o]', '-ar', '48000', f'{OUT}/{part}.wav'], check=True)
# body t0 offset: build.py subtracts the first body t0, so keep body times on their own clock (+1000 marker removed)
for r in recs:
    if r['p'] >= HOOK: r['t0'] = round(r['t0'] - 1000, 3)
json.dump(recs, open(f'{OUT}/sentences.json', 'w'), indent=0)
# one file per part for listen_check.py (each on its own clock)
json.dump([r for r in recs if r['p'] < HOOK], open(f'{OUT}/hook_sentences.json', 'w'), indent=0)
json.dump([r for r in recs if r['p'] >= HOOK], open(f'{OUT}/body_sentences.json', 'w'), indent=0)
hook_lines = [r['text'] for r in rows if r['p'] < HOOK]
_pd = {}
for r, d in zip([r for r in rows if r['p'] < HOOK], hookd): _pd[r['p']] = _pd.get(r['p'], 0) + d
json.dump({'lines': hook_lines, 'durs': hookd, 'pdurs': [_pd[p] for p in sorted(_pd)]}, open(f'{OUT}/hook_durs.json', 'w'))   # durs per sentence, pdurs per paragraph
print('hook', round(t['hook'], 1), 'body', round(t['body'], 1), 'sentences', len(recs))
