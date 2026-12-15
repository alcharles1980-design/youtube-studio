"""P29 (sweep fix, 14 Dec 2026): the example photos were cut by the picture's left edge. Add a 26 px strip on the left (blue where there is background,
a white photo border where a photo is), then squeeze back to 1344 x 768. usage: python visuals/compose_p29.py -> backgrounds/neural_net_photos_v4.jpg"""
import pathlib
from PIL import Image, ImageDraw
B = pathlib.Path(__file__).resolve().parent / 'backgrounds'
im = Image.open(B / 'neural_net_photos_v3.jpg').convert('RGB'); w, h = im.size
S = 26; o = Image.new('RGB', (w + S, h)); o.paste(im, (S, 0))
for y in range(h): o.paste(im.crop((0, y, 1, y + 1)).resize((S, 1)), (0, y))
d = ImageDraw.Draw(o)
for y0, y1 in ((82, 363), (392, 659), (690, h)):
    d.rectangle((S - 2, y0, S + 1, y1), fill=(255, 255, 255)); d.rectangle((3, y0, S, y1), fill=(252, 251, 247), outline=(214, 210, 200), width=2)
o.resize((w, h), Image.LANCZOS).save(B / 'neural_net_photos_v4.jpg', quality=92); print('drew neural_net_photos_v4')
