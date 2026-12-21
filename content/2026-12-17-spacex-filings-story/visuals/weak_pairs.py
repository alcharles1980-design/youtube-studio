"""Writes weak_pairs.json: consecutive covers (in the authored plan) whose frames differ in under 25% of the pixels (pace_check's 25% rule), so
spec._speed does not count them as a pace change. usage (from visuals/): python3 weak_pairs.py [IMAGE_DIR]   (default ../../../WORK/pictures_v3_work/bg)"""
import os, sys, json, re, pathlib
os.environ['NOSPEED'] = '1'
import numpy as np
from PIL import Image
import spec
HERE = pathlib.Path(__file__).resolve().parent
D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent.parent.parent / 'WORK/pictures_v3_work/bg'
rows = json.load(open(HERE.parent / 'voice/sentences.json')); rx = re.compile(r'bg/(cv_\w+?_\d+)\.jpg'); cache = {}
def im(n):
    if n not in cache:
        f = D / f'{n}.jpg'; f = f if f.exists() else HERE / 'backgrounds' / f'{n}.jpg'
        cache[n] = np.asarray(Image.open(f).convert('RGB').resize((160, 90))).astype(int)
    return cache[n]
weak = set()
for e, p in zip(spec.SPEC, sorted({r['p'] for r in rows if r['p'] >= spec.HOOK_PARAGRAPHS})):
    sents = [r for r in rows if r['p'] == p]; seq = []
    for i, st in enumerate(e['steps']):
        if i >= len(sents): break
        for o in st:
            if isinstance(o, dict):
                for n in rx.findall(o.get('big', '')): seq.append((sents[i]['t0'] + (o.get('frac') or 0) * sents[i]['dur'], n))
    seq.sort(); last = None
    for t, n in seq:
        if last and last != n and float((np.abs(im(last) - im(n)).max(axis=2) > 30).mean()) < 0.25: weak.add(f'{last}>{n}')
        last = n
json.dump(sorted(weak), open(HERE / 'weak_pairs.json', 'w'), indent=0); print(len(weak), 'weak pairs')
