"""Anthropic film: what is on screen, for the checks. The plan is SCENES.yaml (generated from visuals/parts/ by join_scenes.py) plus
v5/graphics.yaml; the page is built by v5/build_scenes.py. This module only hands their words to the checks that read spec.py and tells the
tools how many paragraphs are the hook; nothing is typed here."""
import json, pathlib, re
try: import yaml
except ImportError:      # the pinned render venv has no PyYAML; the same Python's user packages do
    import site, sys; sys.path.append(site.getusersitepackages()); import yaml

HERE = pathlib.Path(__file__).resolve().parent
BUILDER = 'visuals/v5/build_scenes.py'
HOOK_PARAGRAPHS = 6

def _words(g):
    if isinstance(g, dict): return [x for k, v in g.items() if k not in ('title', 'claim', 'id', 'on', 'state', 'colour', 'kind', 'design') for x in _words(v)]
    if isinstance(g, list): return [x for v in g for x in _words(v)]
    return [str(g)]

def _load():
    scenes = yaml.safe_load(open(HERE / 'SCENES.yaml'))['scenes']
    f = HERE.parent / 'voice/lines.json'
    sent = {}
    for r in json.load(open(f)) if f.exists() else []: sent.setdefault(r['p'], []).append(r['text'])
    for sc in scenes: sent.setdefault(sc['paragraph'], [sc['spoken']])      # before the voice: one step a paragraph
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
            g = pic.get('graphic')
            if g and 'design' not in g: items.append(dict(k='panel', title=g.get('title', ''), words=_words(g)))
            steps[p][si] += items
    return [dict(bg='paper', p=p, items=[x for st in steps[p] for x in st], steps=steps[p]) for p in sorted(steps) if any(steps[p])]

_ALL = _load()
P = {e['p']: e['items'] for e in _ALL}
SPEC = [e for e in _ALL if e['p'] >= HOOK_PARAGRAPHS]
HOOK = [e for e in _ALL if e['p'] < HOOK_PARAGRAPHS]
