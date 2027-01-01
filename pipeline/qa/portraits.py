#!/usr/bin/env python3
"""Painted portraits that look like the person, with nobody's approval (Albert, 31 Dec 2026 23:14 ET; the method: docs/PORTRAITS.md).

  python3 pipeline/qa/portraits.py new   content/<folder> <person-id> "<Full Name>"      an empty sheet: visuals/refs/<person-id>.yaml
  python3 pipeline/qa/portraits.py look  content/<folder> <person-id> <image id> --round N hair=match hairline=match face=match ...
        the comparison of one painting with the photo pages, feature by feature (match, near, miss, unseen); prints PASS, REPAINT or NO FACE
  python3 pipeline/qa/portraits.py check content/<folder>        every picture with `portrait: true` has a sheet, two captioned pages, the sheet's words and a PASS

PASS = every MUST feature matches, at most one other is only near, none is a miss, at least three others were seen. Three rounds without a PASS: no face (an object, a place, the
person from behind). The photos are looked at in the browser only: a sheet holds web addresses and words, never a file. Exit 0 = all pass, 1 = FAIL."""
import hashlib, pathlib, re, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'scripts'))
from clock import today

MUST = ('hair', 'hairline', 'face', 'glasses', 'facial_hair', 'age')
MORE = ('brows', 'eyes', 'nose', 'mouth', 'ears', 'build')
SAYS = ('match', 'near', 'miss', 'unseen')
ROUNDS = 3
STRICT = '2026-12-30'      # every video in production on 31 Dec 2026 and later; an earlier one fails only for the people who have a sheet, the rest is a NOTE
VAGUE = re.compile(r'\b(?:ordinary|typical|generic|average[- ]looking)\b', re.I)


def die(m): print('portraits: ' + m, file=sys.stderr); sys.exit(2)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def sheet_path(v, who): return v / 'visuals/refs' / f'{who}.yaml'


def verdict(f):
    """{feature: match|near|miss|unseen} -> (PASS or not, why)"""
    bad = [k for k in MUST if f.get(k) != 'match']
    if bad: return False, 'must match: ' + ', '.join(f'{k} {f.get(k, "not judged")}' for k in bad)
    more = {k: f.get(k, 'unseen') for k in MORE}; miss = [k for k in MORE if more[k] == 'miss']; near = [k for k in MORE if more[k] == 'near']
    if miss: return False, 'missed: ' + ', '.join(miss)
    if len(near) > 1: return False, 'only near: ' + ', '.join(near)
    if sum(more[k] != 'unseen' for k in MORE) < 3: return False, 'fewer than three of ' + ', '.join(MORE) + ' were seen'
    return True, f'all of {", ".join(MUST)}' + (f'; near: {", ".join(near)}' if near else '')


def sheet_faults(s, name):
    out = []; seen = s.get('seen') or []; last = re.split(r'[\s-]+', re.sub(r'(?i)[,\s]+(?:jr|sr|ii|iii|iv)\.?$', '', str(s.get('name') or '').strip()))[-1].lower()
    good = [x for x in seen if isinstance(x, dict) and re.match(r'https://', str(x.get('url', ''))) and last and last in str(x.get('caption', '')).lower() and x.get('looked')]
    if len({re.sub(r'[#?].*', '', x['url']) for x in good}) < 2: out.append(f'{name}: {len(good)} page(s) whose own caption names {s.get("name") or "the person"}; two are needed (url, caption, looked)')
    if any(re.search(r'\.(?:jpe?g|png|webp)$|^/|file:', str(x.get('file') or x.get('saved') or '')) for x in seen if isinstance(x, dict)) or s.get('photo'): out.append(f'{name}: a photo file is named: photos are looked at, never kept')
    d = ' '.join(str(s.get('description') or '').split())
    if len(d.split()) < 30: out.append(f'{name}: the description has {len(d.split())} words; 30 or more, from the features seen')
    elif VAGUE.search(d): out.append(f'{name}: "{VAGUE.search(d).group(0)}" describes nobody')
    return out


def sheets(v):
    out = {}
    for f in sorted((v / 'visuals/refs').glob('*.yaml')):
        try: s = yaml.safe_load(f.read_text())
        except yaml.YAMLError as e: s = None
        out[f.stem] = s if isinstance(s, dict) else {}
    return out


def check(v):
    """-> (fails, notes, number of portraits that pass)"""
    f = v / 'visuals/image_notes.yaml'
    try: notes = (yaml.safe_load(f.read_text()) or {}) if f.is_file() else {}
    except yaml.YAMLError as e: return [f'{f.name} cannot be read ({type(e).__name__})'], [], 0
    notes = notes.get('images') or {} if isinstance(notes, dict) else None
    if not isinstance(notes, dict): return [f'{f.name}: it must hold "images:" with one entry for each picture'], [], 0
    faces = {i: n for i, n in notes.items() if isinstance(n, dict) and n.get('portrait') is True}
    S = sheets(v); fails, tips, good = [], [], 0; used = set(); strict = v.name[:10] >= STRICT
    flat = lambda t: ' '.join(str(t or '').split())
    for w, s in S.items():      # one face given to two people is the fault Albert saw on 31 Dec 2026
        twin = next((o for o in S if o < w and flat(s.get('description')) and flat(S[o].get('description')) == flat(s.get('description'))), None)
        if twin: fails.append(f'{w} and {twin}: the same description for two people')
        if s.get('looks') is not None and not (isinstance(s['looks'], dict) and all(isinstance(x, dict) for x in s['looks'].values())): fails.append(f'{w}: "looks" is not in the form `portraits.py look` writes'); s['looks'] = {}
    pics = {}
    for i, n in faces.items():
        who = next((w for w, s in S.items() if flat(s.get('description')) and flat(s['description']) in flat(n.get('note'))), None)
        if who is None:
            known = next((w for w, s in S.items() if s.get('name') and str(s['name']).lower() in flat(n.get('note')).lower()), None)
            (fails if strict or known else tips).append(f'{i}: ' + (f'the note does not carry the words of visuals/refs/{known}.yaml letter for letter' if known else 'no sheet in visuals/refs/ describes this person: never compared with a photo')); continue
        used.add(who)
        for x in [v / 'visuals/backgrounds' / f'{i}.jpg']:
            if x.is_file():
                h = sha(x)
                if pics.get(h, who) != who: fails.append(f'{i}: the very same picture stands for {S[who]["name"]} and {S[pics[h]]["name"]}')
                pics.setdefault(h, who)
        look = (S[who].get('looks') or {}).get(i) or {}; img = v / 'visuals/backgrounds' / f'{i}.jpg'
        if not look: fails.append(f'{i}: painted or planned, not compared with the photo pages of {S[who]["name"]}')
        elif not img.is_file() and (not look.get('sha256') or list(img.parent.glob(f'{i}.*'))): fails.append(f'{i}: no picture {i}.jpg to compare')
        elif img.is_file() and sha(img) != look.get('sha256'): fails.append(f'{i}: repainted since it was compared: compare it again')
        else:
            ok, why = verdict(look.get('features') or {})
            if ok: good += 1
            else: fails.append(f'{i}: does not look like {S[who]["name"]} ({why})')
    for w in used: fails += sheet_faults(S[w], w)
    return fails, tips, good


def look(v, who, img, rnd, feats):
    p = sheet_path(v, who)
    if not p.is_file(): die(f'no sheet {p.name}: portraits.py new first')
    bad = [k for k in feats if k not in MUST + MORE] + [x for x in feats.values() if x not in SAYS]
    if bad: die(f'not known: {", ".join(bad)}. Features: {" ".join(MUST + MORE)}; each match, near, miss or unseen')
    f = v / 'visuals/backgrounds' / f'{img}.jpg'
    if not f.is_file(): die(f'no picture {f.name}')
    s = yaml.safe_load(p.read_text()) or {}; ok, why = verdict(feats)
    s.setdefault('looks', {})[img] = dict(round=rnd, features=feats, sha256=sha(f), result='PASS' if ok else 'REPAINT')
    p.write_text(yaml.safe_dump(s, sort_keys=False, allow_unicode=True, width=150))
    print(f'{img}: ' + (f'PASS ({why})' if ok else (f'REPAINT, round {rnd} of {ROUNDS} ({why}): change the words of those features, for every picture of this person' if rnd < ROUNDS else f'NO FACE after {rnd} rounds ({why}): use an object, a place or the person from behind, with the name on screen')))
    return 0 if ok else 1


def main(a):
    if len(a) < 2 or a[0] in ('-h', '--help'): print(__doc__); return 0 if a[:1] in (['-h'], ['--help']) else 2
    cmd, v = a[0], pathlib.Path(a[1]).resolve()
    if not v.is_dir(): die(f'no folder {a[1]}')
    if cmd == 'check':
        fails, tips, good = check(v)
        for x in fails: print('FAIL ' + x)
        for x in tips: print('NOTE ' + x)
        print(f'PORTRAITS: {"FAIL" if fails else "PASS"}: {good} checked against photos, {len(fails)} FAIL, {len(tips)} NOTE'); return 1 if fails else 0
    if cmd == 'new' and len(a) == 4:
        p = sheet_path(v, a[2])
        if p.exists(): die(f'{p.name} is there already')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f'# Written from photos looked at in the browser; no photo is kept (docs/PORTRAITS.md).\nname: {a[3]}\nseen:      # two or more pages that name the person beside the photo\n- {{url: "", caption: "", photo_date: "", looked: "{today().isoformat()}"}}\nfeatures: {{{", ".join(k + ": " + chr(34) * 2 for k in MUST + MORE)}}}\ndescription: ""      # one paragraph from the features, letter for letter in every note of this person\nlooks: {{}}\n'); print(p); return 0
    if cmd == 'look' and len(a) > 6 and a[4] == '--round' and a[5].isdigit():
        pairs = [x.split('=', 1) for x in a[6:]]
        if any(len(x) != 2 for x in pairs): die('write each feature as name=match')
        return look(v, a[2], a[3], int(a[5]), dict(pairs))
    die('see: python3 pipeline/qa/portraits.py --help')


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
