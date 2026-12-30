"""Compare what the built page draws with SCENES.yaml, chapter by chapter, and every number in graphics.yaml with script and ledger.
usage: python3 check_words.py VIDEO_DIR WORK_DIR  (WORK_DIR/meta.json from build_scenes.py --all). Exit 1 on any difference."""
import json, pathlib, re, sys
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stops import takeaway                    # the box under a full-frame graphic is left out when it would only repeat it

video, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
sys.path.insert(0, str(video.parents[1] / 'pipeline/render/graphics')); import graphics
scenes = graphics.expand(yaml.safe_load(open(video / 'visuals/SCENES.yaml'))['scenes'], video)      # a ledger graphic, filled as the builder draws it
graph = yaml.safe_load(open(video / 'visuals/v5/graphics.yaml'))
lines = json.load(open(video / 'voice/lines.json'))
sec = {r['p']: r['sec'] for r in lines}
built = {b['id']: b['add'] for b in json.load(open(work / 'meta.json'))['beats']}
bad, per = [], {}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def strings(g, key=''):
    """Every word a graphic puts on screen (not its claim ids, arrival words, states, colours, map coordinates or view notes)."""
    if isinstance(g, dict): return [x for k, v in g.items() if k not in ('claim', 'on', 'state', 'colour', 'kind', 'view') for x in strings(v, k)]
    if isinstance(g, list): return [x for v in g for x in strings(v, key)]
    return [(key, g)] if isinstance(g, str) and g else []
def claim_ids(g):
    if isinstance(g, dict): return set(re.findall(r'c\d+', str(g.get('claim', '')))) | {c for v in g.values() for c in claim_ids(v)}
    if isinstance(g, list): return {c for v in g for c in claim_ids(v)}
    return set()
def numbers(text): return {float(m.replace(',', '')) for m in re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', text)}
have = numbers((video / 'script.md').read_text()) | numbers((video / 'claims.yaml').read_text())
ledger = set(re.findall(r'\bc\d+\b', (video / 'claims.yaml').read_text()))
for sc in scenes:
    for i, pic in enumerate(sc['pictures']):
        key = f"{sc['scene']}.{i}"; chapter = sec[sc['paragraph']]; add = built.get(key)
        per.setdefault(chapter, [0, 0]); per[chapter][0] += 1
        if add is None: bad.append(f'{key}: not built'); per[chapter][1] += 1; continue
        by = lambda k: [e for e in add if e['k'] == k]
        tx, out = pic['text'], []
        shot = by('bgm')[0]
        if shot['img'] != pathlib.Path(pic['file']).stem: out.append('picture')
        if i == 0 and [e['t'] for e in by('head')] != [esc(sc['headline'])]: out.append('headline')
        words = [e['t'] for e in by('tag') + by('qcard')]
        full = pic.get('layout', 'photo') != 'photo'
        charts = [e for e in by('panel') if e['mode'] in ('bars', 'share') and f'{key}' not in graph]
        if tx['type'] == 'small chart' and charts:
            shown = ' '.join(str(x) for e in charts for row in e.get('items', []) for x in row[:3:2]) + ' '.join(f"{e.get('big', '')} {e.get('sub', '')}" for e in charts)
            if not all(w in tx['words'] for w in re.findall(r'[\w$.]+', shown) if not w.replace('.', '').isdigit()): out.append('chart words')
        elif words != ([] if full and not takeaway(sc['headline'], pic) else [esc(tx['words'])]): out.append(f'text {words} != {tx["words"]!r}')
        srcs = [e['t'] for e in by('src')]
        want = ([] if full and pic['credit'].startswith('Photo: NASA') else [esc(pic['credit'])]) + ([esc(sc['source_line'])] if sc.get('source_line') and i == len(sc['pictures']) - 1 else [])
        if srcs != want: out.append(f'credit/source {srcs} != {want}')
        g = pic.get('graphic')
        if g and pic.get('layout', 'photo') != 'photo':
            drawn = json.dumps([e for e in add if e['k'].startswith('g')], ensure_ascii=False)
            split_ = graph.get('split', {}).get(((g.get('terms') or [{}])[0]).get('big'))
            for k_, v_ in ([] if split_ else strings(g)):
                if k_ == 'title' and norm(v_) == norm(sc['headline']): continue
                if k_ == 'big' and 'terms' in g: v_ = v_.lstrip('+-')         # in a sum the sign is drawn as its own large mark
                if esc(v_) not in drawn.replace('\\"', '"'): out.append(f'graphic word not drawn: {v_!r}')
            for n_ in numbers(' '.join(v for k_, v in strings(g))) - have: out.append(f'number {n_} not in script or ledger')
            for c_ in claim_ids(g) - ledger: out.append(f'claim {c_} not in the ledger')
        for d_ in [e for s_ in by('bgm') for e in s_.get('screen', [])]:
            for n_ in numbers(f"{d_.get('t', '')} {d_.get('s', '')}") - have: out.append(f'screen number {n_} not in script or ledger')
        if out: bad.append(f'{key}: ' + '; '.join(out)); per[chapter][1] += 1
own = []
for key, g in graph.items():
    if key in ('points', 'layout', 'views', 'screens'): continue
    text = ' '.join([str(g.get(k, '')) for k in ('title', 'big', 'sub')] + [str(x) for row in g.get('items', []) for x in (row[:2] if g['mode'] != 'bars' else [row[0], row[2]]) if not str(x).startswith('&')])
    text = re.sub(r'&#\d+;', ' ', text)
    miss = sorted(numbers(text) - have)
    if miss: own.append(f'{key}: {miss}')
for c, (n, b) in per.items(): print(f'{c}: {n} pictures, {b} differ from SCENES.yaml')
for x in bad: print('DIFF', x)
print(f'graphics: {sum(1 for k in graph if k[:1] == 'p' and '.' in k)} panels, numbers not in script or ledger: {len(own)}')
for x in own: print('NUMBER', x)
sys.exit(1 if bad or own else 0)
