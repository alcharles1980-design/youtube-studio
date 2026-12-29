"""The counted pictures review's packet: map.tsv (picture id, time, spoken words, headline, on-screen text, credit, source line, graphic, file) and the still sheets.
usage: python3 review_packet.py VIDEO_DIR WORK_DIR STILLS_DIR OUT_DIR  (WORK_DIR/meta.json from build_scenes.py --all; stills named <id>.jpg)."""
import json, pathlib, sys
import yaml
from PIL import Image, ImageDraw

video, work, stills, out = (pathlib.Path(a).resolve() for a in sys.argv[1:5]); out.mkdir(parents=True, exist_ok=True)
scenes = yaml.safe_load(open(video / 'visuals/SCENES.yaml'))['scenes']; graph = yaml.safe_load(open(video / 'visuals/v5/graphics.yaml'))
W = json.load(open(video / 'voice/narration_words.json')); W = W['words'] if isinstance(W, dict) else W
beats = {b['id']: b for b in json.load(open(work / 'meta.json'))['beats']}
def mmss(t): return f'{int(t // 60)}:{t % 60:04.1f}'
rows, ids = [['id', 'from', 'to', 'spoken words', 'headline', 'text', 'credit', 'source line', 'graphic', 'file']], []
for sc in scenes:
    for i, pic in enumerate(sc['pictures']):
        key = f"{sc['scene']}.{i}"; b = beats[key]; a, z = b['t0'], b['t0'] + b['dur']; ids.append(key)
        said = ' '.join(w[0] for w in W if a + 0.25 <= w[1] < z + 0.25).replace(" .", ".").replace(" ,", ",")
        g = graph.get(key)
        words = ' / '.join([str(g.get(k, '')) for k in ('title', 'big', 'sub') if g.get(k)] + [str(x) for r in g.get('items', []) for x in r[:3 if g['mode'] == 'bars' else 2]]) if g else ''
        rows.append([key, mmss(a), mmss(z), said, sc['headline'], pic['text']['words'], pic['credit'], sc.get('source_line') or '' if i == len(sc['pictures']) - 1 else '', words, pic['file']])
(out / 'map.tsv').write_text('\n'.join('\t'.join(str(c).replace('\t', ' ').replace('\n', ' ') for c in r) for r in rows) + '\n')
for old in out.glob('sheet_*.jpg'): old.unlink()
for n in range(0, len(ids), 24):
    S = Image.new('RGB', (4 * 480, 6 * 270))
    for j, key in enumerate(ids[n:n + 24]):
        im = Image.open(stills / f'{key}.jpg').resize((480, 270)); d = ImageDraw.Draw(im); d.rectangle([0, 256, 62, 270], fill=(0, 0, 0)); d.text((4, 258), key, fill=(255, 0, 255))
        S.paste(im, (480 * (j % 4), 270 * (j // 4)))
    S.save(out / f'sheet_{n // 24:02d}.jpg', quality=82)
print(f'{len(ids)} pictures: {out}/map.tsv and {(len(ids) + 23) // 24} sheets')
