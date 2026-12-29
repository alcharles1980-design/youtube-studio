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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'voice')); from hookcount import hook_count
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'qa')); import legacy_exceptions
_spec = runpy.run_path(str(video / 'visuals/spec.py')); SPEC = _spec['SPEC']
if _spec.get('BUILDER'):      # a video with its own page (spec.py BUILDER, a path inside the video folder) builds its body there
    import subprocess; sys.exit(subprocess.call([sys.executable, str(video / _spec['BUILDER']), str(video), str(work)]))
rows = json.load(open(video / 'voice/sentences.json'))
# The hook count comes from the video's own files and must agree everywhere (review 05 #1): never a default of the pilot's 9.
HOOK_P = hook_count(video, rows=rows)
if 'HOOK_PARAGRAPHS' not in _spec: sys.exit('BUILD: visuals/spec.py has no HOOK_PARAGRAPHS: add it (the number of script paragraphs that are the hook)')
body = sorted(set(r['p'] for r in rows if r['p'] >= HOOK_P))
_prev = None
for r in rows:      # body times run on their own clock from 0 and never go down; a body paragraph carrying hook-clock times means the hook count is wrong
    if r['p'] < HOOK_P: continue
    if _prev is not None and r['t0'] < _prev - 1e-6: sys.exit(f"BUILD: body times go backwards at paragraph {r['p']} ({r['t0']} after {_prev}): voice/sentences.json was made with another hook count; run assemble.py again")
    _prev = r['t0']
_first = min((r['t0'] for r in rows if r['p'] >= HOOK_P), default=0)
if _first > 5: sys.exit(f'BUILD: the first body sentence starts at {_first} s on the body clock (should be about 0): voice/sentences.json was made with another hook count; run assemble.py again')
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
    steps = list(spec['steps'])
    if len(sents) != len(steps):
        ex = legacy_exceptions.match(video, 'build_step_count', paragraph=p, spec_entry=k, sentences=len(sents), steps=len(steps))
        if not ex: sys.exit(f"BUILD: script paragraph {p} (spec entry {k}) has {len(sents)} sentences but the spec gives {len(steps)} picture steps: make the counts equal (a step may be [] for a sentence with no new picture)")
        print(legacy_exceptions.note(ex)); steps += [[] for _ in range(len(sents) - len(steps))]      # the approved render's behaviour: a sentence with no step gets no new picture
    for i, r in enumerate(sents):
        step = steps[i]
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
if (video / 'visuals/media_manifest.json').exists():      # new pictures live on Hugging Face, not in git (20 Dec 2026): fetch what is missing first
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'imagery')); import media_sync; media_sync.fetch(video)
have = {f.stem for d in ('backgrounds', 'archive') for f in (video / 'visuals' / d).glob('*.jpg')}
missing = sorted({p['bg'] for p in paras if p['bg'] != 'paper'} - have)
assert not missing, f'backgrounds missing: {missing}'
# R18 (20 Dec 2026): pictures named by the beats (bgm, split, wall, map overlays; covers) must exist too; only the pictures the page uses are prepared; a bgm picture with a depth map gets parallax layers
import re as _re
_blob = json.dumps(beats)
used = {p['bg'] for p in paras if p['bg'] != 'paper'} | set(_re.findall(r'bg/(\w+)\.jpg', _blob))
named = set()      # pictures the new overlays name: bgm / map (img), wall (imgs), split (a.img, b.img)
for o in (o for b in beats for o in b['add']):
    if o.get('img'): named.add(o['img'])
    named.update(o.get('imgs', [])); named.update(x['img'] for x in (o.get('a'), o.get('b')) if isinstance(x, dict) and x.get('img'))
used |= named
bgm_ids = {o['img'] for b in beats for o in b['add'] if o.get('k') == 'bgm'}
nope = sorted(named - have)
assert not nope, f'pictures missing (visuals/backgrounds or visuals/archive): {nope}'
import media_cache; mirror = media_cache.mirror_for(video)      # upscales and layers are made once and shared between work folders (docs/MEDIA_CACHE.md)
media_cache.backgrounds(video, work / 'bg', used, mirror)
prep_backgrounds(video, work, only=used)
import fonts; fonts.install(work)      # the bundled fonts (OFL) beside the page: no page loads a font from the network (PILOT_LESSONS 205)
if bgm_ids:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'imagery')); import depth_motion
    media_cache.layers(video, work / 'bg', bgm_ids, mirror)
    made = set(depth_motion.build(video, work / 'bg', sorted(bgm_ids)))
    for b in beats:
        for o in b['add']:
            if o.get('k') == 'bgm': o['L'] = 1 if o['img'] in made else 0
faces = {k: analyst(k, s=400, **LOCKED) for k in ['money', 'thinking', 'sad', 'angry', 'confused', 'shocked', 'skeptical', 'smug', 'worried', 'calm']}
html = (open(pathlib.Path(__file__).parent / 'page_tmpl.html').read()
        .replace('__BEATS__', json.dumps(beats)).replace('__PARAS__', json.dumps(paras))
        .replace('__FACES__', json.dumps(faces)).replace('__LOGO__', json.dumps(brand.logo(0.6))).replace('__TOTAL__', str(TOTAL)))
(work / 'page.html').write_text(html)
import glyphs; glyphs.check_file(work / 'page.html')      # R20f: every glyph of the built page (script text included) is in a bundled font
json.dump(dict(T0=T0, TOTAL=TOTAL, beats=len(beats)), open(work / 'meta.json', 'w'))
print('body page:', len(beats), 'beats,', len(paras), 'paragraphs,', round(TOTAL, 1), 's,', round(len(beats) / TOTAL * 60, 1), 'beats a minute')
