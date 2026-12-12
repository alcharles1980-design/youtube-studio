"""Assemble Chatterbox sentence clips with natural pauses -> hook.wav, body.wav, sentences.json (pilot2 format)."""
import json, numpy as np, soundfile as sf, subprocess
rows = json.load(open('lines.json'))
def load(i):
    a, sr = sf.read(f'wav/{i:03d}.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    thr = 10 ** (-42 / 20); idx = np.where(np.abs(a) > thr)[0]
    if len(idx): a = a[max(0, idx[0] - int(.04 * sr)): idx[-1] + int(.06 * sr)]
    return a, sr
out = {'hook': [], 'body': []}; t = {'hook': 0.0, 'body': 0.0}; recs = []; hookd = []
for i, r in enumerate(rows):
    part = 'hook' if r['p'] <= 8 else 'body'
    a, sr = load(i)
    nxt = rows[i + 1] if i + 1 < len(rows) else None
    words = len(r['text'].split())
    pause = 0.30
    if r['text'].rstrip().endswith(('?', ':')): pause += 0.15
    if words <= 6: pause += 0.15
    if nxt is None or nxt['p'] != r['p']: pause += 0.30
    if nxt is not None and nxt['sec'] != r['sec']: pause += 0.75
    if part == 'hook': pause = 0.45 if words <= 6 else 0.28
    seg = np.concatenate([a, np.zeros(int(sr * pause), np.float32)])
    d = len(seg) / sr
    if part == 'hook': hookd.append(d)
    recs.append(dict(p=r['p'], s=r['s'], sec=r['sec'], vis=r['vis'], text=r['text'], t0=round(t[part] + (1000 if part == 'body' else 0), 3), dur=round(d, 3)))
    out[part].append(seg); t[part] += d
for part in out:
    sf.write(f'{part}_raw.wav', np.concatenate(out[part]), sr)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{part}_raw.wav', '-f', 'lavfi', '-t', str(t[part] + 2), '-i', f'anoisesrc=color=brown:amplitude=0.0012:sample_rate={sr}',
        '-filter_complex', '[0:a]highpass=f=70,equalizer=f=180:t=q:w=1:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,aecho=0.8:0.5:18:0.05[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=8[o]',
        '-map', '[o]', '-ar', '48000', f'{part}.wav'], check=True)
# body t0 offset: build.py subtracts the first body t0, so keep body times on their own clock (+1000 marker removed)
for r in recs:
    if r['p'] > 8: r['t0'] = round(r['t0'] - 1000, 3)
json.dump(recs, open('sentences.json', 'w'), indent=0)
hook_lines = [r['text'] for r in rows if r['p'] <= 8]
json.dump({'lines': hook_lines, 'durs': hookd}, open('hook_durs.json', 'w'))
print('hook', round(t['hook'], 1), 'body', round(t['body'], 1), 'sentences', len(recs))
