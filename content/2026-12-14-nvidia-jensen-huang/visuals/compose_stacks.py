"""Round 2: coin stacks drawn IN PROPORTION (P79, P65, P66), because the picture maker cannot hit a ratio.
Each coin = $3B: P79 nine months $293.7B = 98 coins, all of fiscal 2026 $215.9B = 72 (0.735 vs 0.735);
P65/P66 buybacks $96.6B = 98 coins, research $65.1B = 66 (0.674 vs 0.674).
usage: python compose_stacks.py   -> backgrounds/nine_months_v6.jpg (v5 was cut by the frame, 14 Dec 2026), coin_stacks_v5.jpg (bases drawn by background_prompts.py)"""
import pathlib
from PIL import Image, ImageDraw, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent / 'backgrounds'
S = 4
INK = (26, 22, 18); GOLD = (232, 176, 48); GOLD2 = (205, 149, 30); TOP = (247, 210, 94)
def stack(layer_size, cx, base, n, th, rx, ry):
    W, H = layer_size
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, base, th, rx, ry = cx * S, base * S, th * S, rx * S, ry * S
    lw = max(2, int(1.6 * S))
    # soft shadow on the ground
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.ellipse([cx - rx * 1.25, base - ry * 1.1, cx + rx * 1.45, base + ry * 1.6], fill=(60, 40, 20, 70))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * S)))
    for i in range(n):
        yb = base - i * th                       # bottom ellipse centre of coin i
        col = GOLD if i % 2 == 0 else GOLD2
        d.ellipse([cx - rx, yb - ry, cx + rx, yb + ry], fill=col, outline=INK, width=lw)
        d.rectangle([cx - rx + lw // 2, yb - th, cx + rx - lw // 2, yb], fill=col)
        d.line([cx - rx, yb - th, cx - rx, yb], fill=INK, width=lw); d.line([cx + rx, yb - th, cx + rx, yb], fill=INK, width=lw)
    yt = base - n * th + th                     # top coin's top face
    ytop = base - (n - 1) * th - th
    d.ellipse([cx - rx, ytop - ry, cx + rx, ytop + ry], fill=TOP, outline=INK, width=lw)
    d.ellipse([cx - rx * 0.72, ytop - ry * 0.62, cx + rx * 0.72, ytop + ry * 0.62], outline=GOLD2, width=lw)
    return lay.resize((W, H), Image.LANCZOS)
def compose(base_name, out, stacks):
    im = Image.open(HERE / base_name).convert('RGBA'); W, H = im.size
    for cx, base, n, th, rx, ry in stacks:
        im.alpha_composite(stack((W, H), cx, base, n, th, rx, ry))
    im.convert('RGB').save(HERE / out, quality=92)
if __name__ == '__main__':
    # P79: tall = nine months (98 coins), short = all of fiscal 2026 (72); same coin size
    compose('square_base_v2.jpg', 'nine_months_v6.jpg', [(328, 651, 98, 3.9, 60, 11), (545, 651, 72, 3.9, 60, 11)])   # sweep fix: both stacks whole inside the frame, tops below the card
    # P65/P66: buybacks 98 coins, research 66; stacks at the left, cards to the right
    compose('coin_table_base_v2.jpg', 'coin_stacks_v5.jpg', [(215, 620, 98, 4.4, 62, 12), (380, 620, 66, 4.4, 62, 12)])
