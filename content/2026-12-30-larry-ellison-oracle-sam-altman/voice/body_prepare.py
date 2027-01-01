#!/usr/bin/env python3
"""The BODY job files (promise to close), in the hook's narrator, categories and raw chain. No spend: it only writes files.
Writes voice/obv1_{direction,settings,joined_lines}.json, voice/directed_A_job1..N.json (6 takes a passage) and voice/obv1_names_lines.json
(the name test: 2 takes of each line of name_test_lines.json). The hook's own files (v1_*, hook_*) are not touched. Method: the Credo body's.
  python3 content/<video>/voice/body_prepare.py [--takes 6] [--jobs 6]
  python3 pipeline/voice/launch_job.py oraclenames content/<video>/voice/obv1_names_lines.json --timeout 900 --go
  python3 pipeline/voice/directed.py launch content/<video> --version A --name obv1 --timeout 1700 --go"""
import argparse, json, pathlib, sys
V = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(V.parents[2] / 'pipeline/voice'))
import directed as d

# paragraph -> category (the five tones of the hook's settings; never more than three alike in a row, v7.61)
CAT = {3: 'warm', 4: 'curious', 5: 'warm', 6: 'curious', 7: 'warm', 8: 'warm', 9: 'grave', 10: 'curious', 11: 'energy', 12: 'brisk', 13: 'energy',
       14: 'warm', 15: 'brisk', 16: 'energy', 17: 'grave', 18: 'grave', 19: 'curious', 20: 'warm', 21: 'grave', 22: 'brisk', 23: 'energy',
       24: 'brisk', 25: 'energy', 26: 'curious', 27: 'warm', 28: 'brisk', 29: 'curious', 30: 'energy', 31: 'brisk', 32: 'energy', 33: 'warm',
       34: 'curious', 35: 'warm', 36: 'grave', 37: 'brisk', 38: 'curious', 39: 'grave', 40: 'brisk', 41: 'curious', 42: 'warm', 43: 'grave',
       44: 'curious', 45: 'warm', 46: 'brisk', 47: 'grave', 48: 'curious', 49: 'warm', 50: 'energy', 51: 'brisk', 52: 'warm'}
# The take's words to the voice only (lines.json does not change).
SAY_ALL = {}
SAY_HALF = {}                                  # filled from the name test: every second take

a = argparse.ArgumentParser(); a.add_argument('--takes', type=int, default=6); a.add_argument('--jobs', type=int, default=6); o = a.parse_args()
lines = d.load(V / 'lines.json')
hook_st = d.load(V / 'v1_settings.json'); hook_dir = d.load(V / 'v1_direction.json')
hook_paras = {p['p'] for p in hook_dir['paragraphs']}
assert sorted(CAT) == sorted({r['p'] for r in lines} - hook_paras), 'paragraphs changed: redo CAT'
seq = [CAT[p] for p in sorted(CAT)]
assert not any(len(set(seq[i:i + 4])) == 1 for i in range(len(seq) - 3)), 'four paragraphs alike in a row'
J = d.passages(lines)                          # whole paragraphs, or runs of at most 3 sentences / 330 characters: one generation each

paras = list(hook_dir['paragraphs'])
for p in sorted(CAT):
    rows = [r for r in lines if r['p'] == p]; c = CAT[p]
    ss = []
    for n, r in enumerate(rows):
        q = r['text'].rstrip().endswith('?'); quote = '"' in r['text']
        tone = 'a real question' if q else 'the quote: his words, plainly' if quote else {'warm': 'tell it', 'curious': 'lean in', 'grave': 'sober',
               'energy': 'land it', 'brisk': 'keep it moving'}[c]
        ss.append(dict(s=r['s'], text=r['text'], tone=tone, pace=0.95 if c == 'grave' else 0.97, pause_after_s=0.45 if n == len(rows) - 1 else 0.4))
    paras.append(dict(p=p, section=rows[0]['sec'], sentences=ss))
(V / 'obv1_direction.json').write_text(json.dumps(dict(note='hook paragraphs as v1; body directed 1 Jan 2027', paragraphs=paras), indent=1, ensure_ascii=False))
st = dict(hook_st, note="The hook's categories and raw chain (v1_settings.json); body paragraphs added 1 Jan 2027.",
          paragraphs={**hook_st['paragraphs'], **{str(p): c for p, c in CAT.items()}})
(V / 'obv1_settings.json').write_text(json.dumps(st, indent=1))
(V / 'obv1_joined_lines.json').write_text(json.dumps(J, indent=1, ensure_ascii=False))


def respell(say, n):
    for old, new in list(SAY_ALL.items()) + (list(SAY_HALF.items()) if n % 2 else []): say = say.replace(old, new)
    return say


body = [(k, r) for k, r in enumerate(J) if r['para'] not in hook_paras]
jobs, size = [[] for _ in range(o.jobs)], [0] * o.jobs
for k, r in sorted(body, key=lambda x: -len(x[1]['say'])):
    j = size.index(min(size)); jobs[j].append(k); size[j] += len(r['say'])
for f in d.jobfiles(V, 'A'): f.unlink()
for j, ks in enumerate(jobs):
    rows = [dict(J[k], full_row=k, name='obv1', new_only=False, takes=d.takes_for(J[k], st, 'A', o.takes)) for k in sorted(ks)]
    for r in rows:
        for n, t in enumerate(r['takes']): t['say'] = respell(t['say'], n)
    d.jobfile(V, 'A', j + 1).write_text(json.dumps(rows, indent=1, ensure_ascii=False))

names = []
for n in d.load(V / 'name_test_lines.json'):
    i = next(i for i, x in enumerate(lines) if d.words(x['say']) == d.words(n['say']))      # by words: rows can move
    r = lines[i]
    one = dict(p=r['p'], say=r['say'], idx=[i], text=r['text'], sec=r['sec'], para=r['p'], full_row=i)
    ex, cfg = st['categories'][st['paragraphs'][str(r['p'])]]['A']
    one['takes'] = [dict(ver='A', exag=ex, cfg=cfg, say=respell(r['say'], k)) for k in range(2)]
    names.append(one)
(V / 'obv1_names_lines.json').write_text(json.dumps(names, indent=1, ensure_ascii=False))
print(f'{len(J)} passages, {len(body)} body passages x {o.takes} takes = {len(body) * o.takes} takes in {o.jobs} jobs ({min(size)}-{max(size)} characters a job); name test {len(names)} lines x 2')
