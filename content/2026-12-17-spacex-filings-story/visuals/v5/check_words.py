"""Compare what the built page draws with SCENES.yaml, chapter by chapter, and every number in graphics.yaml with script and ledger.
usage: python3 check_words.py VIDEO_DIR WORK_DIR  (WORK_DIR/meta.json from build_scenes.py --all). Exit 1 on any difference."""
import json, pathlib, re, sys
import yaml

video, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
scenes = yaml.safe_load(open(video / 'visuals/SCENES.yaml'))['scenes']
graph = yaml.safe_load(open(video / 'visuals/v5/graphics.yaml'))
lines = json.load(open(video / 'voice/lines.json'))
sec = {r['p']: r['sec'] for r in lines}
built = {b['id']: b['add'] for b in json.load(open(work / 'meta.json'))['beats']}
bad, per = [], {}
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
        charts = [e for e in by('panel') if e['mode'] in ('bars', 'share') and f'{key}' not in graph]
        if tx['type'] == 'small chart' and charts:
            shown = ' '.join(str(x) for e in charts for row in e.get('items', []) for x in row[:3:2]) + ' '.join(f"{e.get('big', '')} {e.get('sub', '')}" for e in charts)
            if not all(w in tx['words'] for w in re.findall(r'[\w$.]+', shown) if not w.replace('.', '').isdigit()): out.append('chart words')
        elif words != [esc(tx['words'])]: out.append(f'text {words} != {tx["words"]!r}')
        srcs = [e['t'] for e in by('src')]
        want = [esc(pic['credit'])] + ([esc(sc['source_line'])] if sc.get('source_line') and i == len(sc['pictures']) - 1 else [])
        if srcs != want: out.append(f'credit/source {srcs} != {want}')
        if out: bad.append(f'{key}: ' + '; '.join(out)); per[chapter][1] += 1
def numbers(text): return {float(m.replace(',', '')) for m in re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', text)}
have = numbers((video / 'script.md').read_text()) | numbers((video / 'claims.yaml').read_text())
own = []
for key, g in graph.items():
    if key in ('points', 'layout'): continue
    text = ' '.join([str(g.get(k, '')) for k in ('title', 'big', 'sub')] + [str(x) for row in g.get('items', []) for x in (row[:2] if g['mode'] != 'bars' else [row[0], row[2]]) if not str(x).startswith('&')])
    text = re.sub(r'&#\d+;', ' ', text)
    miss = sorted(numbers(text) - have)
    if miss: own.append(f'{key}: {miss}')
for c, (n, b) in per.items(): print(f'{c}: {n} pictures, {b} differ from SCENES.yaml')
for x in bad: print('DIFF', x)
print(f'graphics: {len(graph) - 2} panels, numbers not in script or ledger: {len(own)}')
for x in own: print('NUMBER', x)
sys.exit(1 if bad or own else 0)
