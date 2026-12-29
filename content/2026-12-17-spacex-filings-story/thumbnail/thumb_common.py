"""Shared pieces for the two v5 thumbnails (28 Dec 2026). Photo-real pictures and the approved painted Musk portraits, no cartoon, no logo, no
letters made by a picture model (Albert, V5_NOTES.md 21 and 27 Dec 2026). All local, $0. Pictures: PICS below, or the folder in the environment
variable SPACEX_V5_PICS (the pictures are not in git; media: visuals/media_manifest.json)."""
import os, pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
PICS = pathlib.Path(os.environ.get('SPACEX_V5_PICS', HERE.parent / 'visuals/backgrounds'))
W, H = 1280, 720
YEL, WHITE, INK = (255, 214, 40), (255, 255, 255), (12, 12, 18)


def font_path():
    return str(HERE.parents[2] / 'env/fonts/Anton-Regular.ttf')      # the bundled font (PL205)


def pic(name, box=None, size=None):
    im = Image.open(PICS / name).convert('RGB')
    if box: im = im.crop(box)
    return im.resize(size, Image.LANCZOS) if size else im


def vivid(im, sat=1.2, con=1.08, gain=1.0):
    hsv = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255)
    hsv[..., 2] = np.clip(((hsv[..., 2] - 128) * con + 128) * gain, 0, 255)
    return Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB))


def brush_edge(x, slant=70, rough=16, seed=5):
    """A mask, white left of a slanted edge near x, broken up like dry brush, so the portrait reads as a painted canvas."""
    r = np.random.default_rng(seed)
    n = sum(cv2.resize(r.normal(size=(H // sy, W // sx)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * k
            for sx, sy, k in ((160, 40, 1.0), (60, 6, .7), (30, 3, .45)))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = x + slant * (.5 - yy / H) - xx + n * rough
    return Image.fromarray(np.clip(d * 90 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))


def word(im, text, xy, size, fill, max_w=None, stroke=9, anchor='la'):
    while True:
        f = ImageFont.truetype(font_path(), size)
        if not max_w or f.getlength(text) + 2 * stroke <= max_w: break
        size -= 2
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((xy[0] + 7, xy[1] + 9), text, font=f, fill=215, anchor=anchor, stroke_width=stroke)
    im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)
    return im


def save(im, name):
    out = HERE / name; im.save(out, compress_level=6)
    im.resize((320, 180), Image.LANCZOS).save(f'/tmp/{out.stem}_320.png'); print(out, out.stat().st_size // 1024, 'KB')
