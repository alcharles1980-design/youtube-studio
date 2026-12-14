"""Build the BODY page (everything after the hook) for a video folder.
usage: python build.py VIDEO_DIR WORK_DIR
reads  VIDEO_DIR/visuals/spec.py (one entry per script paragraph after the hook)
       VIDEO_DIR/voice/sentences.json (timings from pipeline/voice/assemble.py)
writes WORK_DIR/page.html (+ bg/ and noise.png) and WORK_DIR/meta.json"""
import json, sys, pathlib, runpy
from paths import prep_backgrounds, BRAND
from analyst import analyst, LOCKED
import brand

video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); work.mkdir(parents=True, exist_ok=True)
SPEC = runpy.run_path(str(video / 'visuals/spec.py'))['SPEC']
HOOK_P = runpy.run_path(str(video / 'visuals/spec.py')).get('HOOK_PARAGRAPHS', 9)
rows = json.load(open(video / 'voice/sentences.json'))
body = sorted(set(r['p'] for r in rows if r['p'] >= HOOK_P))
assert len(body) == len(SPEC), f'spec has {len(SPEC)} entries but the script has {len(body)} paragraphs after the hook'
T0 = min(r['t0'] for r in rows if r['p'] == HOOK_P)
# Scene kinds that draw words or numbers must get them from the spec (13 Dec 2026: they used to carry the pilot's Buffett
# text inside page_tmpl.html). A later step of the same kind in the video may leave the data out: it is carried forward.
NEEDS = {'ruler': ['label', 'lo', 'hi', 'mid', 'good', 'bad'], 'years': ['label', 'n', 'good'], 'timeline': ['title', 'items'],
         'float': ['title', 'src', 'max', 'items'], 'formula': ['src', 'a', 'b'], 'paper': ['journal', 'title', 'authors'],
         'endcard': ['next']}
OPTIONAL = {'float': ['note'], 'endcard': ['f']}   # carried forward too, but not required
CARRY = {'rulerv': 'ruler'}
last, problems = {}, []
for k_, spec in enumerate(SPEC):
    for i_, step in enumerate(spec['steps']):
        for o in step:
            kind = CARRY.get(o.get('k'), o.get('k'))
            if kind not in NEEDS: continue
            for f in NEEDS[kind] + OPTIONAL.get(kind, []):
                if f not in o and f in last.get(kind, {}): o[f] = last[kind][f]
            miss = [f for f in NEEDS[kind] if f not in o and not (o.get('k') == 'rulerv')]
            if miss: problems.append(f'spec entry {k_} step {i_}: "{o["k"]}" needs {miss}')
            if o.get('k') != 'rulerv': last[kind] = o
assert not problems, 'spec is missing scene data (see pipeline/render/engine/README.md):\n' + '\n'.join(problems)
beats = []
for k, (spec, p) in enumerate(zip(SPEC, body)):
    sents = [r for r in rows if r['p'] == p]
    for i, r in enumerate(sents):
        step = spec['steps'][i] if i < len(spec['steps']) else []
        t0 = r['t0'] - T0
        # An overlay with 'frac' (0-1) appears that far into its sentence (second reveal inside long sentences, rule R1).
        # A float-chart step with 'at' (fractions) gets its bar delays in seconds ('atsec').
        now = []
        later = {}
        for o in step:
            if o.get('k') == 'float' and 'at' in o:
                o = dict(o, atsec=[round(f * r['dur'], 2) for f in o['at']])
            if o.get('frac'):
                later.setdefault(o['frac'], []).append(o)
            else:
                now.append(o)
        beats.append(dict(t0=round(t0, 3), dur=r['dur'], para=k, add=now, sec=r['sec'], text=r['text']))
        for f, objs in sorted(later.items()):
            beats.append(dict(t0=round(t0 + f * r['dur'], 3), dur=r['dur'] * (1 - f), para=k, add=objs))
        if r['dur'] > 4.6 and not later:      # rule R1: a second change inside long sentences
            beats[-1]['dur'] = r['dur'] / 2
            beats.append(dict(t0=round(t0 + r['dur'] / 2, 3), dur=r['dur'] / 2, para=k, add=[], pulse=True))
paras = []
for spec, p in zip(SPEC, body):
    sents = [r for r in rows if r['p'] == p]
    paras.append(dict(bg=spec['bg'], cam=spec.get('cam', (1.0, 1.08, 0, 0)), rain=spec.get('rain', False), drip=spec.get('drip', False),
                      chapter=spec.get('chapter'), t0=round(sents[0]['t0'] - T0, 3), t1=round(sents[-1]['t0'] + sents[-1]['dur'] - T0 + 0.12, 3)))
for a, b in zip(paras, paras[1:]): a['t1'] = b['t0']
TOTAL = paras[-1]['t1'] + 4.0; paras[-1]['t1'] = TOTAL
missing = sorted({p['bg'] for p in paras if p['bg'] != 'paper'} - {f.stem for f in (video / 'visuals/backgrounds').glob('*.jpg')})
assert not missing, f'backgrounds missing: {missing}'
prep_backgrounds(video, work)
faces = {k: analyst(k, s=400, **LOCKED) for k in ['money', 'thinking', 'sad', 'angry', 'confused', 'shocked', 'skeptical', 'smug', 'worried', 'calm']}
html = (open(pathlib.Path(__file__).parent / 'page_tmpl.html').read()
        .replace('__BEATS__', json.dumps(beats)).replace('__PARAS__', json.dumps(paras))
        .replace('__FACES__', json.dumps(faces)).replace('__LOGO__', json.dumps(brand.logo(0.6))).replace('__TOTAL__', str(TOTAL)))
(work / 'page.html').write_text(html)
json.dump(dict(T0=T0, TOTAL=TOTAL, beats=len(beats)), open(work / 'meta.json', 'w'))
print('body page:', len(beats), 'beats,', len(paras), 'paragraphs,', round(TOTAL, 1), 's,', round(len(beats) / TOTAL * 60, 1), 'beats a minute')
