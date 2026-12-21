"""Writes audits/<date>_art-director_scene_map.md: per paragraph, its first words and every scene shown (N neutral, E event). usage: python3 scene_map.py"""
import re, json, sys, pathlib
sys.path.insert(0, '.')
import spec, scenes, charts
rows = json.load(open('../voice/sentences.json'))
def sc(idn, n):
    K = charts.CH[idn][1] if idn in charts.CH else n + 1
    scenes.STAGE[0] = n % K; scenes.VAR[0] = n // K; r = scenes.scene_for(idn); scenes.STAGE[0] = 0; scenes.VAR[0] = 0; return r
rx = re.compile(r'bg/cv_(\w+?)_(\d+)\.jpg')
out = ['# Scene map (art-director): paragraph | first words | every scene shown (N = neutral, E = event scene, tagged in scenes.SCENE_TAGS)', '']
for k, e in enumerate(spec.SPEC):
    p = k + spec.HOOK_PARAGRAPHS; txt = ' '.join(r.get('say') or r.get('text', '') for r in rows if r['p'] == p)
    bg = e['bg']; m = re.match(r'ch_(\w+?)_(\d+)$', bg) if isinstance(bg, str) else None
    S = [sc(m.group(1), int(m.group(2))) if m else bg]
    for st in e['steps']:
        for o in st:
            mm = rx.search(o.get('big', '')) if isinstance(o, dict) else None
            if mm: S.append(sc(mm.group(1), int(mm.group(2))))
    seen = []; [seen.append(x) for x in S if x not in seen]
    out.append(f"P{p} | {txt[:70]} | " + ', '.join(f"{x}({'E' if scenes.SCENE_TAGS.get(x, {}).get('kind') == 'event' else 'N'})" for x in seen))
pathlib.Path('../audits/2026-12-20_art-director_scene_map.md').write_text('\n'.join(out) + '\n')
