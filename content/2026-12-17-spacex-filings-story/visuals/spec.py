"""SpaceX v5: what is on screen, for the checks. The plan is SCENES.yaml (art-director) plus v5/graphics.yaml; the page is built by
v5/build_scenes.py. This module only hands their words to contract_check and the fact checks, one step per sentence; nothing is typed here.
Photo credits are left out: they are dates of pictures (visuals/sources.yaml), not figures of the story."""
import json, pathlib, re
try: import yaml
except ImportError:      # the pinned render venv has no PyYAML; the same Python's user packages do
    import site, sys; sys.path.append(site.getusersitepackages()); import yaml

HERE = pathlib.Path(__file__).resolve().parent
BUILDER = 'visuals/v5/build_scenes.py'
HOOK_PARAGRAPHS = 4

def _words(g):
    if isinstance(g, dict): return [x for k, v in g.items() if k not in ('title', 'claim', 'on', 'state', 'colour', 'kind', 'view', 'lat', 'lon') for x in _words(v)]
    if isinstance(g, list): return [x for v in g for x in _words(v)]
    return [str(g)]

def _load():
    scenes = yaml.safe_load(open(HERE / 'SCENES.yaml'))['scenes']
    graph = yaml.safe_load(open(HERE / 'v5/graphics.yaml'))
    sent = {}
    for r in json.load(open(HERE.parent / 'voice/lines.json')): sent.setdefault(r['p'], []).append(r['text'])
    norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower())
    steps = {p: [[] for _ in s] for p, s in sent.items()}
    for sc in scenes:
        p, si = sc['paragraph'], 0
        for i, pic in enumerate(sc['pictures']):
            first = ' '.join(norm(pic['from_words']).split()[:3])
            si = next((n for n in range(si, len(sent[p])) if first in ' '.join(norm(sent[p][n]).split())), si)
            items = [dict(k='bgm', img=pathlib.Path(pic['file']).stem)]
            if i == 0: items.append(dict(k='head', t=sc['headline']))
            tx = pic['text']
            items.append(dict(k='quote', q=tx['words']) if tx['type'] == 'quote' else dict(k='label', t=tx['words']))
            if sc.get('source_line') and i == len(sc['pictures']) - 1: items.append(dict(k='src', t=sc['source_line']))
            if pic.get('graphic') and pic.get('layout', 'photo') != 'photo':
                items.append(dict(k='panel', title=pic['graphic'].get('title', ''), words=_words(pic['graphic'])))
            for d in graph.get('screens', {}).get(pathlib.Path(pic['file']).stem, []):
                items.append(dict(k='label', t=' '.join(str(d.get(x, '')) for x in ('t', 's')).strip()))
            g = graph.get(f"{sc['scene']}.{i}")
            if g: items.append(dict(k='panel', title=g.get('title', ''), words=[str(x) for row in g.get('items', []) for x in row[:3]] + [str(g.get('big', '')), str(g.get('sub', ''))]))
            steps[p][si] += items
    return [dict(bg='paper', p=p, items=[x for st in steps[p] for x in st], steps=steps[p]) for p in sorted(steps)]

_ALL = _load()
P = {e['p']: e['items'] for e in _ALL}
SPEC = [e for e in _ALL if e['p'] >= HOOK_PARAGRAPHS]
HOOK = [e for e in _ALL if e['p'] < HOOK_PARAGRAPHS]
