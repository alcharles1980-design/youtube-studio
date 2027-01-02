#!/usr/bin/env python3
"""The BODY job files (chapter 1 to the close), in the hook's narrator, categories and raw chain. No spend: it only writes files.
Writes voice/anth2_{direction,settings,joined_lines}.json and voice/directed_A_job1..N.json (6 takes a passage). The hook's files are not touched.
directed.py prepare is NOT used: it splits the hook's first passage (handoff 77); anth1_joined_lines.json holds it as one and is copied.
  python3 content/<video>/voice/body_prepare.py [--takes 6] [--jobs 6]
  python3 pipeline/voice/directed.py launch content/<video> --version A --name anth2 --timeout 1700 --go"""
import argparse, json, pathlib, shutil, sys
V = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(V.parents[2] / 'pipeline/voice'))
import directed as d

a = argparse.ArgumentParser(); a.add_argument('--takes', type=int, default=6); a.add_argument('--jobs', type=int, default=6); o = a.parse_args()
lines = d.load(V / 'lines.json')
J = d.load(V / 'anth1_joined_lines.json')
assert [i for r in J for i in r['idx']] == list(range(len(lines)))
for i, r in enumerate(J): assert d.words(r['say']) == d.words(' '.join(lines[x]['say'] for x in r['idx'])), f'passage {i} is stale'
for n in ('direction', 'settings'): shutil.copyfile(V / f'anth1_{n}.json', V / f'anth2_{n}.json')
(V / 'anth2_joined_lines.json').write_text(json.dumps(J, indent=1, ensure_ascii=False))
st = d.load(V / 'anth2_settings.json'); D = d.Direction(V, 'anth2')
Q = d.quoted(V, 'anth2', lines)                          # a passage with someone's quoted words: a little calmer (directed.QUOTE)
body = [(k, r) for k, r in enumerate(J) if r['para'] >= D.hook]
jobs, size = [[] for _ in range(o.jobs)], [0] * o.jobs
for k, r in sorted(body, key=lambda x: -len(x[1]['say'])):
    j = size.index(min(size)); jobs[j].append(k); size[j] += len(r['say'])
for f in d.jobfiles(V, 'A'): f.unlink()
for j, ks in enumerate(jobs):
    rows = [dict(J[k], full_row=k, name='anth2', new_only=False, takes=d.takes_for(J[k], st, 'A', o.takes, bool(Q & set(J[k]['idx'])))) for k in sorted(ks)]
    d.jobfile(V, 'A', j + 1).write_text(json.dumps(rows, indent=1, ensure_ascii=False))
print(f'{len(body)} body passages x {o.takes} takes = {len(body) * o.takes} takes in {o.jobs} jobs ({min(size)}-{max(size)} characters a job); quote passages {sum(1 for k, r in body if Q & set(r["idx"]))}')
