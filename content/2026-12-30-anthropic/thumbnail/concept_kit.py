"""Shared pieces of the three thumbnail concepts (30 Dec 2026; Albert, 20:58 ET: "redesign them to match the video level of illustration quality ... more real and modern").
A real scene of the film fills the frame; the founder is a finely finished painting (pics/tn_*.png, cut out), never a photo; clean heavy type with a soft shadow and no outline."""
import os, pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
PICS = pathlib.Path(os.environ.get('PICS_DIR', HERE.parent / 'visuals/backgrounds'))
W, H = 1280, 720
YEL, WHITE, INK = (255, 217, 26), (255, 255, 255), (8, 10, 16)
FONT = str(HERE.parents[2] / 'env/fonts/Anton-Regular.ttf')


def grade(im, sat=1.0, con=1.0, gain=1.0):
    hsv = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255); hsv[..., 2] = np.clip(((hsv[..., 2] - 128) * con + 128) * gain, 0, 255)
    return Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB))


def scene(name, w=W, h=H, zoom=1.0, cx=.5, cy=.5, blur=0, flip=False, **g):
    """a film picture cropped to w x h; cx, cy = the middle of the crop in the picture"""
    im = Image.open(PICS / name).convert('RGB')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = max(w / im.width, h / im.height) * zoom; cw, ch = w / s, h / s
    x = min(max(im.width * cx - cw / 2, 0), im.width - cw); y = min(max(im.height * cy - ch / 2, 0), im.height - ch)
    im = im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((w, h), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return grade(im, **g)


def shade(im, colour, side='right', strength=.7, start=.35, end=.75):
    """a smooth darkening towards one side, where the words go"""
    t = np.linspace(0, 1, W if side in ('left', 'right') else H); a = np.clip((t - start) / (end - start), 0, 1); a = a * a * (3 - 2 * a) * strength
    if side in ('left', 'top'): a = a[::-1]
    a = np.tile(a, (H, 1)) if side in ('left', 'right') else np.tile(a[:, None], (1, W))
    im.paste(Image.new('RGB', im.size, colour), (0, 0), Image.fromarray((a * 255).astype(np.uint8))); return im


def person(im, name, height, x, y, rim=None, rim_dir=(-9, 3), rim_k=1.0, drop=.75, shadow=(0, 0, 0), flip=False, **g):
    """the painted founder: `height` = the picture's height on our frame, x, y = its top left corner. rim = the colour of the scene's light on the edge that faces it"""
    p = Image.open(HERE / 'pics' / name)
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    p = p.resize((round(p.width * height / p.height), height), Image.LANCZOS)
    a = Image.new('L', (W, H), 0); a.paste(p.getchannel('A'), (x, y)); c = Image.new('RGB', (W, H)); c.paste(grade(p.convert('RGB'), **g), (x, y))
    if rim:
        m = np.asarray(a).astype(np.float32) / 255; sh = np.roll(m, rim_dir, axis=(1, 0)); e = cv2.GaussianBlur(np.clip(m - sh, 0, 1), (0, 0), 3.5) * m * rim_k      # light that wraps the edge
        f = np.asarray(c).astype(np.float32) / 255; e = np.clip(e, 0, 1)[..., None]; f = 1 - (1 - f) * (1 - e * np.array(rim) / 255); c = Image.fromarray((f.clip(0, 1) * 255).astype(np.uint8))
    s = Image.new('L', (W, H), 0); s.paste(a.point(lambda v: v * drop), (16, 6)); im.paste(Image.new('RGB', (W, H), shadow), (0, 0), s.filter(ImageFilter.GaussianBlur(26)))
    im.paste(c, (0, 0), a); return im


def glow(im, xy, r, colour, k=.6):
    """light added to the scene behind the person"""
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(1 - np.hypot(xx - xy[0], yy - xy[1]) / r, 0, 1) ** 2 * k
    f = np.asarray(im).astype(np.float32) / 255; f = 1 - (1 - f) * (1 - d[..., None] * np.array(colour) / 255); return Image.fromarray((f * 255).astype(np.uint8))


def words(im, text, xy, size, fill=WHITE, max_w=None, anchor='ls', dark=.85):
    """heavy clean type: no outline, one soft close shadow and one wide one"""
    f = ImageFont.truetype(FONT, size)
    while max_w and f.getlength(text) > max_w: size -= 1; f = ImageFont.truetype(FONT, size)
    for off, blur, k in ((3, 4, dark), (6, 22, dark * .9)):
        s = Image.new('L', im.size, 0); ImageDraw.Draw(s).text((xy[0] + off, xy[1] + off), text, font=f, fill=round(255 * k), anchor=anchor); im.paste(Image.new('RGB', im.size, INK), (0, 0), s.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, text, font=f, fill=fill, anchor=anchor); return size


def bar(im, text, xy, size, fill=INK, ground=YEL, pad=(22, 16), anchor='l'):
    """words on a solid block; xy = its left (or right) bottom corner"""
    f = ImageFont.truetype(FONT, size); b = f.getbbox(text, anchor='ls'); w, h = b[2] - b[0] + 2 * pad[0], -b[1] + b[3] + 2 * pad[1]; x = xy[0] - (w if anchor == 'r' else 0); y = xy[1] - h
    s = Image.new('L', im.size, 0); ImageDraw.Draw(s).rectangle((x + 4, y + 8, x + w + 4, y + h + 8), fill=170); im.paste(Image.new('RGB', im.size, INK), (0, 0), s.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rectangle((x, y, x + w, y + h), fill=ground); d.text((x + pad[0] - b[0], y + pad[1] - b[1]), text, font=f, fill=fill, anchor='ls'); return x, y, w, h


def seam(left, right, top, bottom, line=WHITE, width=10):
    """two pictures joined on a clean slant: the seam runs from x=top to x=bottom"""
    m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).polygon([(0, 0), (top * 2, 0), (bottom * 2, H * 2), (0, H * 2)], fill=255); im = right.copy(); im.paste(left, (0, 0), m.resize((W, H), Image.LANCZOS))
    if line:
        l = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(l).line([(top * 2, -4), (bottom * 2, H * 2 + 4)], fill=255, width=width * 2); im.paste(Image.new('RGB', (W, H), line), (0, 0), l.resize((W, H), Image.LANCZOS))
    return im


def right_half(name, x0=560, **k):
    """a film picture placed whole in the right part of the frame, so the object is not hidden by the person"""
    im = Image.new('RGB', (W, H)); im.paste(scene(name, w=W - x0, **k), (x0, 0)); return im


def panel(colour, dark, at=(330, 300)):
    """a flat studio ground with a soft light behind the head"""
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(xx - at[0], yy - at[1]) / 760, 0, 1)[..., None]
    return Image.fromarray((np.array(colour) * (1 - d) + np.array(dark) * d).astype(np.uint8))


def save(im, name):
    out = HERE / 'seen' / name; im.save(out, optimize=True); print(name, im.size, out.stat().st_size // 1024, 'KB'); return im


def overview(rows, out='concepts.jpg'):
    """one sheet: three concepts side by side, numbered; row 1 = A, row 2 = B, row 3 = both at phone size (168 px high)"""
    tw, th, g, top = 800, 450, 24, 84; f = ImageFont.truetype(FONT, 54); n = len(rows); S = Image.new('RGB', (n * tw + (n + 1) * g, top + 2 * (th + g) + 168 + g), (236, 238, 242)); d = ImageDraw.Draw(S)
    for i in range(n):
        x = g + i * (tw + g); d.text((x, 10), str(i + 1), font=f, fill=INK)
        for k, s in enumerate('ab'):
            im = Image.open(HERE / 'seen' / f'concept{i + 1}-{s}.png'); S.paste(im.resize((tw, th), Image.LANCZOS), (x, top + k * (th + g))); S.paste(im.resize((299, 168), Image.LANCZOS), (x + k * (299 + g), top + 2 * (th + g)))
    S.save(HERE / 'seen' / out, quality=90); print(out, S.size)
