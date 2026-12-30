"""chapters.py VIDEO_DIR: write metadata.json "chapters" (YouTube time stamps) from the voice timings: the hook at 0:00 (its title is scene.yaml hook_title),
then the first sentence of each later section of the script (voice/sentences.json; body times start where the hook ends). Run after the voice, again if it changes."""
import json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_settings

if len(sys.argv) != 2: sys.exit('usage: python3 chapters.py VIDEO_DIR')
video = pathlib.Path(sys.argv[1]).resolve()
title = scene_settings.load(video)['hook_title']
rows = json.loads((video / 'voice/sentences.json').read_text())
hook = sum(json.loads((video / 'voice/hook_durs.json').read_text())['durs'])
out, seen = [dict(time='0:00', title=title)], {'Hook'}
for r in rows:
    if r['sec'] in seen: continue
    seen.add(r['sec']); t = int(hook + r['t0'])
    out.append(dict(time=f'{t // 60}:{t % 60:02d}', title=re.sub(r'^Chapter \d+: ', '', r['sec'])))
f = video / 'metadata.json'; m = json.loads(f.read_text()); m['chapters'] = out
tmp = f.with_name(f.name + '.tmp'); tmp.write_text(json.dumps(m, indent=2, ensure_ascii=False) + '\n'); os.replace(tmp, f)
for c in out: print(c['time'], c['title'])
