"""Thumbnail B, the drawn-scene style of the A/B test (channel/PACKAGING.md section 2; CONTENT_GUIDE.md section 4).
A full-bleed drawn scene (the real founder or victim as a caricature, drawn in our ink style: RULES.md R6, never a photo),
2-4 words in Anton including the person's name (Albert, 13 Dec 2026; one line on an ink bar, the key words on the
yellow highlighter, shrunk to fit), the Analyst small in a corner
reacting, and the small label logo. 1280x720 PNG, well under YouTube's 2 MB limit.
usage: python pipeline/thumbnail/thumb_b.py SCENE.jpg OUT.png "TOP LINE" "KEY WORDS" FACE   ("|" in KEY WORDS starts a second yellow line) [--side left|right] [--analyst left|right]
  SCENE  a drawn scene, ideally 1344x768, with the hero on one side and open space on the other for the words
         (make it with pipeline/cf_image.py klein4 and a style reference from visuals/backgrounds; prompt recipe in PACKAGING.md)
  FACE   the Analyst's face number 1-15 (6 money eyes, 13 shocked and 7 thinking work best small)
  --side the side the words go on (the side away from the hero); --analyst the corner for the Analyst (default: under the words)"""
import sys, io, base64, asyncio, pathlib, html
from PIL import Image
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / '.claude/skills/capital-unwrapped-brand/scripts'))
import brand

def make(scene, out, top, key, face, side='right', analyst=None):
    analyst = analyst or side
    im = Image.open(scene).convert('RGB')
    w, h = im.size; r = max(1280 / w, 720 / h); im = im.resize((round(w * r), round(h * r)))
    x0, y0 = (im.width - 1280) // 2, (im.height - 720) // 2; im = im.crop((x0, y0, x0 + 1280, y0 + 720))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92); bg = base64.b64encode(b.getvalue()).decode()
    INK, YEL = '#121212', '#FFD23F'
    pos = 'right:48px;text-align:right;align-items:flex-end' if side == 'right' else 'left:48px;text-align:left;align-items:flex-start'
    apos = 'right:-10px' if analyst == 'right' else 'left:-10px'
    lpos = 'left:40px' if analyst == 'right' else 'right:40px'
    body = (f'<div style="width:1280px;height:720px;position:relative;overflow:hidden;background:url(data:image/jpeg;base64,{bg}) center/cover">'
            f'<div style="position:absolute;top:44px;{pos};display:flex;flex-direction:column;gap:10px;max-width:700px">'
            f'<span style="font-family:Anton;font-size:78px;line-height:1.05;color:#fff;background:{INK};padding:2px 20px">{html.escape(top.upper())}</span>'
            + ''.join(f'<span class="k" style="font-family:Anton;font-size:124px;line-height:1.02;color:{INK};background:{YEL};padding:0 22px;border:6px solid {INK};white-space:nowrap">{html.escape(k.strip().upper())}</span>' for k in key.split('|'))
            + '</div>'
            f'<div style="position:absolute;{apos};bottom:-30px">{brand.face(face, 300)}</div>'
            f'<div style="position:absolute;{lpos};bottom:34px">{brand.logo(0.36)}</div></div>'
            '<script>(function(){document.querySelectorAll(".k").forEach(function(k){var f=124;while(k.offsetWidth>760&&f>60){f-=4;k.style.fontSize=f+"px";}});})();</script>')
    asyncio.run(brand.render([(body, 1280, 720, pathlib.Path(out), False)]))
    return out

if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i - 1].startswith('--'))]
    print(make(pos[0], pos[1], pos[2], pos[3], int(pos[4]), opt('--side', 'right'), opt('--analyst', None)))
