"""Rebuild this video's thumbnail (1280x720). usage: python make_thumbnail.py  -> thumbnail.png next to this file.
Thumbnail A (layout 6). Wording since 13 Dec 2026 (Albert: the name on both thumbnails; A pairs with title B, "The Real
Engine Behind Warren Buffett's Fortune", so its words don't repeat that title): "BUFFETT'S SECRET" / "$176 BILLION", arrow
to the coin mountain, Analyst face 7 (thinking), logo top right. Was (12 Dec): "IT WASN'T LUCK..." / "THIS WAS THE REAL
ENGINE" with a $176B tag; it repeated the title and had 8 words. Change the words in LEAD / KEY below."""
import sys, asyncio, base64, io, pathlib
HERE = pathlib.Path(__file__).resolve().parent; VIDEO = HERE.parent; REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / '.claude/skills/capital-unwrapped-brand/scripts'))
import brand
from PIL import Image
LEAD, KEY, TAG, FACE = "BUFFETT'S SECRET", "$176 BILLION", "", 7
src = Image.open(VIDEO / 'visuals/backgrounds/coins_klein4.jpg').convert('RGB'); w, h = src.size
crop = src.crop((0, int(h * .08), int(w * .6), h)); b = io.BytesIO(); crop.save(b, 'JPEG', quality=90)
b64 = base64.b64encode(b.getvalue()).decode(); INK, YEL, RED = '#121212', '#FFD23F', '#C8322A'
body = f'''<div style="width:1280px;height:720px;position:relative;overflow:hidden;background:#fff">
<p style="position:absolute;left:56px;top:36px;margin:0;font-family:Anton;font-size:84px;line-height:1;color:{INK}">{LEAD}</p>
<p style="position:absolute;left:56px;top:136px;margin:0;font-family:Anton;font-size:104px;line-height:1.1;color:{INK}"><span style="background:{YEL};padding:0 18px">{KEY}</span></p>
<div style="position:absolute;left:56px;top:290px;width:640px;height:400px;border:8px solid {INK};background:url(data:image/jpeg;base64,{b64}) center/cover"></div>
{f'<div style="position:absolute;left:90px;top:560px;font-family:Anton;font-size:84px;color:#fff;background:{RED};border:6px solid {INK};padding:0 20px;transform:rotate(-5deg)">{TAG}</div>' if TAG else ''}
<svg style="position:absolute;left:0;top:0" width="1280" height="720"><path d="M760 250 C 800 330, 760 400, 712 430" fill="none" stroke="{RED}" stroke-width="16" stroke-linecap="round"/><polygon points="690,402 742,436 694,462" fill="{RED}"/></svg>
<div style="position:absolute;right:-10px;bottom:-24px">{brand.face(FACE, 520)}</div>
<div style="position:absolute;right:30px;top:40px">{brand.logo(0.42)}</div></div>'''
asyncio.run(brand.render([(body, 1280, 720, HERE / 'thumbnail.png', False)])); print(HERE / 'thumbnail.png')
