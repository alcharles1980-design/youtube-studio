#!/usr/bin/env python3
"""The examples of the v7 style (channel/style_v7_examples.yaml; Albert, 31 Dec 2026: "Have we made a rag of this too for every agents work and style etc ?").

  python3 scripts/style.py find "<words>" [--k 5]     the nearest examples: what it is, why it is a model, its plan entry, its file and its place on the store
  python3 scripts/style.py kinds                      every kind of example, with its count
  python3 scripts/style.py check [<v7 video folder>]  every example has its fields and names a line of channel/STYLE_V7.md; with the folder, its file and scene exist there too

`python3 scripts/rules.py find "<words>"` prints the three nearest examples under the rules. Same word search as the rules (rules_kb.search): no model, no network."""
import collections, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rules_kb

ROOT = rules_kb.ROOT
FILE = 'channel/style_v7_examples.yaml'
NEEDS = ('id', 'kind', 'title', 'why', 'line', 'where')


def load(root=ROOT):
    """-> (header, [example]); ({}, []) where there is no example file (a test's small repo)."""
    f = pathlib.Path(root) / FILE
    if not f.is_file(): return {}, []
    import yaml
    d = yaml.safe_load(f.read_text())
    for e in d['examples']:
        if e.get('still'): e['store'] = f"{d['store']}/{e['still']}"
    return d, d['examples']


def find(query, root=ROOT, k=5, engine=None):
    ex = load(root)[1]
    doc = lambda e: (f"{e.get('kind')} {e.get('title')}", ' '.join(str(v) for n, v in e.items() if n not in ('store', 'still', 'id')))
    return [ex[i] for i in rules_kb.search([doc(e) for e in ex], query, engine)[:k]]


def line_of(e):
    out = f"{e['id']} ({e['kind']}): {e['title']}\n    why: {e['why']} ({e['line']})\n    where: {e['where']}"
    if e.get('store'): out += f"\n    still: {e['store']}"
    if e.get('plan'): out += f"\n    plan: {e['plan']}"
    return out + (f"\n    words: {e['words']}" if e.get('words') else '')


def problems(root=ROOT, video=None):
    root = pathlib.Path(root); d, ex = load(root); out = []; spec = root / 'channel/STYLE_V7.md'
    lines = set(re.findall(r'^\| (v7\.\d+) \|', spec.read_text(), re.M)) if spec.is_file() else set()
    if not ex: return [f'{FILE}: no examples']
    for i, n in collections.Counter(e.get('id') for e in ex).items():
        if n > 1: out.append(f'{i}: used {n} times')
    scenes = None
    if video:
        import yaml
        scenes = {f"{s['scene']}.{i}": p for s in yaml.safe_load((pathlib.Path(video) / 'visuals/SCENES.yaml').read_text())['scenes'] for i, p in enumerate(s['pictures'])}
    for e in ex:
        out += [f"{e.get('id')}: no {k}" for k in NEEDS if not e.get(k)]
        if e.get('line') not in lines: out.append(f"{e.get('id')}: {e.get('line')} is no line of channel/STYLE_V7.md")
        if not video: continue
        if e.get('still') and not (pathlib.Path(video) / e['still']).is_file(): out.append(f"{e['id']}: no file {e['still']} in {video}")
        key = e.get('scene')
        if key and key not in scenes: out.append(f"{e['id']}: no picture {key} in SCENES.yaml")
        elif key and e.get('still') and scenes[key]['file'] != e['still']: out.append(f"{e['id']}: {key} shows {scenes[key]['file']}, not {e['still']}")
    return out


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv); k = 5
    if '--k' in a:
        i = a.index('--k')
        if i + 1 >= len(a) or not a[i + 1].isdigit(): print(__doc__); return 2
        k = int(a[i + 1]); del a[i:i + 2]
    if a[:1] == ['find'] and len(a) > 1:
        hits = find(' '.join(a[1:]), k=k); print(f'{len(hits)} v7 examples (the film\'s folder: {load()[0].get("folder")})')
        for e in hits: print(line_of(e))
        return 0
    if a == ['kinds']:
        for n, c in collections.Counter(e['kind'] for e in load()[1]).items(): print(f'{c:3d} {n}')
        return 0
    if a[:1] == ['check'] and len(a) < 3:
        bad = problems(video=a[1] if len(a) > 1 else None)
        for b in bad: print('FAIL', b)
        print(f'style examples: {len(load()[1])} examples, {len(bad)} faults'); return 1 if bad else 0
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(main())
