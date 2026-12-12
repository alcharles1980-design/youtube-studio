"""Build the pilot page: beats from sentences.json + spec.py -> page.html (render(t) for t from the promise on)."""
import json, sys
sys.path.insert(0, '/home/claude/youtube-studio/.claude/skills/capital-unwrapped-brand/scripts')
sys.path.insert(0, '/home/claude/pilot2')
from analyst import analyst, LOCKED
import brand
from spec import SPEC

rows = json.load(open('/home/claude/pilot2/sentences.json'))
paras = sorted(set(r['p'] for r in rows))
HOOK_P = 9                      # paragraphs 0-8 are the hook (rendered separately)
body = [p for p in paras if p >= HOOK_P]
assert len(body) == len(SPEC), (len(body), len(SPEC))
T0 = min(r['t0'] for r in rows if r['p'] == HOOK_P)

beats = []
for spec, p in zip(SPEC, body):
    sents = [r for r in rows if r['p'] == p]
    pstart = sents[0]['t0'] - T0
    pend = sents[-1]['t0'] + sents[-1]['dur'] - T0
    for i, r in enumerate(sents):
        step = spec['steps'][i] if i < len(spec['steps']) else []
        t0 = r['t0'] - T0
        beats.append(dict(t0=round(t0, 3), dur=r['dur'], para=len(beats) and None, add=step,
                          sec=r['sec'], text=r['text']))
        beats[-1]['para'] = body.index(p)
        if r['dur'] > 4.6:        # R1: a second change inside long sentences
            beats.append(dict(t0=round(t0 + r['dur'] / 2, 3), dur=r['dur'] / 2, para=body.index(p), add=[], pulse=True))
            beats[-2]['dur'] = r['dur'] / 2
paraInfo = []
for spec, p in zip(SPEC, body):
    sents = [r for r in rows if r['p'] == p]
    paraInfo.append(dict(bg=spec['bg'], cam=spec.get('cam', (1.0, 1.08, 0, 0)), rain=spec.get('rain', False),
                         drip=spec.get('drip', False), chapter=spec.get('chapter'),
                         t0=round(sents[0]['t0'] - T0, 3), t1=round(sents[-1]['t0'] + sents[-1]['dur'] - T0 + 0.12, 3)))
# extend each paragraph to the next one's start (section gaps)
for a, b in zip(paraInfo, paraInfo[1:]):
    a['t1'] = b['t0']
TOTAL = paraInfo[-1]['t1'] + 4.0
paraInfo[-1]['t1'] = TOTAL
faces = {k: analyst(k, s=400, **LOCKED) for k in ['money', 'thinking', 'sad', 'angry', 'confused', 'shocked', 'skeptical', 'smug', 'worried', 'calm']}
LOGO = brand.logo(0.6)
json.dump(dict(T0=T0, TOTAL=TOTAL, beats=len(beats)), open('/home/claude/pilot2/meta.json', 'w'))

html = open('/home/claude/pilot2/page_tmpl.html').read()
html = (html.replace('__BEATS__', json.dumps(beats)).replace('__PARAS__', json.dumps(paraInfo))
            .replace('__FACES__', json.dumps(faces)).replace('__LOGO__', json.dumps(LOGO)).replace('__TOTAL__', str(TOTAL)))
open('/home/claude/pilot2/page.html', 'w').write(html)
print('beats', len(beats), 'paras', len(paraInfo), 'total s', round(TOTAL, 1), 'beats/min', round(len(beats) / TOTAL * 60, 1))
