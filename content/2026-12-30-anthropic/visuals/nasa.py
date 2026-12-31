#!/usr/bin/env python3
"""The real photographs (R18b): NASA stills (US government public domain) cropped to 16:9; rows in visuals/sources.yaml.
  python3 content/2026-12-30-anthropic/visuals/nasa.py
No people and no logos: the small maker's lettering on two cabinet doors is filled from the door round it. Writes visuals/archive/nasa_*.jpg."""
import io, json, pathlib, urllib.request
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
# picture: (NASA id, file size wanted, top of the crop as a share of the height, lettering boxes in the finished 1920x1080)
PICS = {
    'nasa_iss067e102153': ('iss067e102153', '~large', 100 / 1280, []),
    'nasa_gsfc_e002027': ('GSFC_20171208_Archive_e002027', '~orig', 0.36, []),
    'nasa_gsfc_e002030': ('GSFC_20171208_Archive_e002030', '~orig', 28 / 1136, [(924, 249, 946, 272), (802, 306, 818, 326)]),
    'nasa_gsfc_e002034': ('GSFC_20171208_Archive_e002034', '~orig', 150 / 1291, [(647, 372, 661, 389), (776, 363, 791, 381), (1608, 389, 1630, 406)]),
}

def get(url):
    req = urllib.request.Request(url.replace(' ', '%20').replace('http://', 'https://'), headers={'User-Agent': 'generic-archive-search/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()

for name, (nid, size, top, boxes) in PICS.items():
    links = json.loads(get(f'https://images-assets.nasa.gov/image/{nid}/collection.json'))
    url = next(u for u in links if size in u and u.lower().endswith('.jpg'))
    im = Image.open(io.BytesIO(get(url))).convert('RGB'); w, h = im.size; tall = round(w * 9 / 16); t = min(round(top * h), h - tall)
    a = np.asarray(im.crop((0, t, w, t + tall)).resize((1920, 1080), Image.LANCZOS)).astype(float)
    for x0, y0, x1, y1 in boxes:
        above, below = a[y0 - 3:y0, x0:x1].mean(0), a[y1:y1 + 3, x0:x1].mean(0)
        for k, y in enumerate(range(y0, y1)):
            f = (k + 1) / (y1 - y0 + 1); a[y, x0:x1] = above * (1 - f) + below * f
    if name == 'nasa_gsfc_e002027': a = 255 * (a / 255) ** 0.75      # a dark aisle, lifted so it reads on a phone
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(HERE / 'archive' / f'{name}.jpg', quality=92)
    print(name, url)
