"""Shared pieces for the two thumbnails (30 Dec 2026, remade after Albert, 20:43 ET: "No need thumbnail to match video images and style (same as spcx video style)").
The look of the SpaceX lead (MUSK'S PROFIT ENGINE): one loose bright two-colour oil ground with the painted founder on it, one real object from the film cut out at the
lower right, two lines of Anton. The portraits are in pics/ (made for these thumbnails with the film's picture tool and portrait style); the objects are pictures of the film.
No logo, no photo of a person, no letters made by a picture model. Film pictures: visuals/backgrounds of this video, or the folder in PICS_DIR."""
import os, pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
PICS = pathlib.Path(os.environ.get('PICS_DIR', HERE.parent / 'visuals/backgrounds'))
OWN = HERE / 'pics'
W, H = 1280, 720
YEL, WHITE, INK = (255, 214, 40), (255, 255, 255), (12, 12, 18)


def font_path():
    return str(HERE.parents[2] / 'env/fonts/Anton-Regular.ttf')      # the bundled font (PL205)


def pic(name, box=None, size=None, folder=PICS):
    im = Image.open(folder / name).convert('RGB')
    if box: im = im.crop(box)
    return im.resize(size, Image.LANCZOS) if size else im


def vivid(im, sat=1.2, con=1.08, gain=1.0):
    hsv = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255)
    hsv[..., 2] = np.clip(((hsv[..., 2] - 128) * con + 128) * gain, 0, 255)
    return Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB))


def place(im, src, mask, width, pos, shade=(20, 12, 40)):
    """one object cut out of a film picture (mask: white = the object), with a soft shadow, pasted at pos; what runs past the frame is cut off by it"""
    box = mask.point(lambda v: 255 if v > 20 else 0).getbbox(); size = (width, round((box[3] - box[1]) * width / (box[2] - box[0])))
    ob, om = src.crop(box).resize(size, Image.LANCZOS), mask.crop(box).resize(size, Image.LANCZOS)
    sh = Image.new('L', (W, H), 0); sh.paste(om.point(lambda v: v * .6), (pos[0] + 14, pos[1] + 16))
    im.paste(Image.new('RGB', (W, H), shade), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    im.paste(ob, pos, om)
    return im


def outline_mask(size, points):
    """a mask from the object's own straight edges, drawn at double size so the edge is smooth"""
    m = Image.new('L', (size[0] * 2, size[1] * 2), 0); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in points], fill=255)
    return m.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))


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
    print(out, out.stat().st_size // 1024, 'KB')
