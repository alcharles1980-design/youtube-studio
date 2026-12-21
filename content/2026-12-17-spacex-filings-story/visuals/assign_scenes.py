"""Chooses the scene behind every picture from the story's own subjects (R17, Albert 20 Dec 2026; fact r35-r39; PILOT_LESSONS 111, 113).
usage (from visuals/): python3 assign_scenes.py   -> writes scene_plan.json, read by scenes.py (scene_for) and spec.py (entry backgrounds).
Each entry (paragraph) gets THREE distinct scenes T_k: its background and the two the pictures swap to. A scene tagged 'event' is a candidate only for a paragraph whose spoken
words hold one of its words (and is not on NOT_IN); neutral desk scenes only fill gaps. No scene is in more than MAX_USES entries; every picture (name, stage, variant) sits on
T_k[(stage + variant) % 3], so two steps in a row never share a scene. Deterministic: least used first, then a hash."""
import os, re, json, sys, hashlib, pathlib
os.environ['NOPLAN'] = '1'; os.environ['NOSPEED'] = '1'
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent.parent / 'pipeline/qa'))
import spec, scenes, charts
from safety_check import read_script
spoken = read_script(HERE.parent / 'script.md')[0]
norm = lambda t: ' ' + re.sub(r'[^a-z0-9]+', ' ', t.lower()) + ' '
TAGS, NEUTRAL = scenes.SCENE_TAGS, scenes.NEUTRAL
MAX_USES = 3
NOT_IN = {'car_factory': {53, 49}, 'tesla_factory': {53, 49}, 'nasa_signing': {7, 55, 56, 59}, 'nasa_table': {7, 55, 59}, 'station_earth': {6, 7}, 'sea_debris_dark_v2': {14, 15, 16, 17}, 'atoll_rocket_dusk_v4': set(range(10, 70)), 'falcon1_atoll': set(range(10, 70)),
          'exchange_hall': {7}, 'stock_exchange_floor': {7}, 'bell_podium': {7}, 'trading_floor_bonds': {7}}
for d_ in ('dragon_a', 'dragon_b', 'dragon_docked', 'dragon_capsule_orbit'): NOT_IN[d_] = set(range(20, 70))
def exists(c): return (HERE / 'backgrounds' / f'{c}.jpg').exists()
def cands(p):
    t = norm(spoken[p][2]); out = []
    for sc, tg in TAGS.items():
        if tg.get('kind') != 'event' or p in NOT_IN.get(sc, ()) or not exists(sc): continue
        if tg.get('from', 0) > scenes.PARA_YEARS.get(p, 2026): continue
        if tg.get('state') == 'done' and p in scenes.PARA_PLAN: continue
        if any(norm(w) in t for w in tg.get('words') or [] if norm(w).strip()): out.append(sc)
    return out
rx = re.compile(r'bg/cv_(\w+?)_(\d+)\.jpg'); rb = re.compile(r'ch_(\w+?)_(\d+)$'); rs = re.compile(r'bg/([a-z0-9_]+)\.jpg')
S, H = spec.SPEC, spec.HOOK_PARAGRAPHS
imgs = {}; fixed = {}; chbg = {}
for k, e in enumerate(S):
    b = e['bg']; m = rb.match(b) if isinstance(b, str) else None
    if m: imgs.setdefault((m.group(1), int(m.group(2))), set()).add(k); chbg[k] = (m.group(1), int(m.group(2)))
    for st in e['steps']:
        for o in st:
            if not isinstance(o, dict): continue
            big = o.get('big', '')
            for nm, ix in rx.findall(big): imgs.setdefault((nm, int(ix)), set()).add(k)
            for sc in rs.findall(big):
                if not sc.startswith(('cv_', 'ch_')): fixed.setdefault(k, set()).add(sc)
count = {}; T = {}; fail = []; over = []
def add(sc, k): count[sc] = count.get(sc, 0) + 1
# fixed cutaway scenes already in the spec
for k, f in fixed.items():
    for sc in f: add(sc, k)
def room(sc, k): return count.get(sc, 0) < MAX_USES or sc in fixed.get(k, ())
for k, e in enumerate(S):
    p = k + H; cs = [c for c in cands(p)]; chosen = list(fixed.get(k, ()))[:1]
    key = lambda c: (count.get(c, 0), hashlib.md5(f'{k}|{c}'.encode()).hexdigest())
    for grp in ([c for c in cs if not TAGS[c].get('broad')], [c for c in cs if TAGS[c].get('broad')]):
        for c in sorted(grp, key=key):
            if len(chosen) >= 3: break
            if c not in chosen and room(c, k): chosen.append(c)
    for c in sorted(NEUTRAL, key=key):
        if len(chosen) >= 3: break
        if c not in chosen and room(c, k): chosen.append(c)
    for c in sorted(cs + NEUTRAL, key=key):
        if len(chosen) >= 3: break
        if c not in chosen: chosen.append(c); over.append((k, c))
    T[k] = chosen[:3]
    for c in T[k]:
        if c not in fixed.get(k, ()): add(c, k)
    if len(T[k]) < 3: fail.append((k, p, len(cs)))
plan = {'bg': {}, 'img': {}}
for k, e in enumerate(S):
    if k not in chbg: plan['bg'][str(k)] = T[k][0] if T[k] else 'filings_desk'
for (nm, ix), ks in sorted(imgs.items()):
    K = charts.CH[nm][1] if nm in charts.CH else ix + 1; s, v = ix % K, ix // K
    ks = sorted(ks)
    if len(ks) == 1: sc = T[ks[0]][(s + v) % 3]
    else:
        ok = set(T[ks[0]]);
        for q in ks[1:]: ok &= set(T[q])
        ev = set.intersection(*[set(cands(q + H)) for q in ks]); valid = ev | set(NEUTRAL)
        pool = sorted(ok) or sorted(valid, key=lambda c: (sum(1 for q in ks if c not in T[q] and count.get(c, 0) >= MAX_USES), sum(count.get(c, 0) for q in ks if c not in T[q]), hashlib.md5(f'{nm}{ix}{c}'.encode()).hexdigest()))
        sc = pool[(s + v) % len(pool)] if ok else pool[0]
        for q in ks:
            if sc not in T[q]: add(sc, q)
    plan['img'][f'{nm}|{s}|{v}'] = sc
OVERRIDE = {'hardest|0|0': 'launch_control', 'starship|0|2': 'rocket_night_hangar', 'fromhere|0|0': 'rocket_factory_floor'}     # frame-fill fixes (20 Dec 2026): these three stills had a flat sky
plan['img'].update(OVERRIDE)
json.dump(plan, open(HERE / 'scene_plan.json', 'w'), indent=1, sort_keys=True)
neu = sum(v for k, v in count.items() if TAGS.get(k, {}).get('kind') != 'event'); tot = sum(count.values())
print('entry-scene incidences', tot, 'neutral', neu, f'({100 * neu // tot}%)', 'max uses', max(count.values()), fail)
print('over cap:', over); print(sorted(count.items(), key=lambda x: -x[1])[:8])
