"""P50 (round 4, third try): the approved reference portrait refs/huang_63.jpg as a framed portrait in front of the night-office picture. usage: python visuals/compose_p50.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFilter
H = pathlib.Path(__file__).resolve().parent
bg = Image.open(H / 'backgrounds/earnings_night_v6.jpg').convert('RGB').crop((0, 0, 790, 445)).resize((1344, 768)).filter(ImageFilter.GaussianBlur(2))
ref = Image.open(H / 'refs/huang_63.jpg').convert('RGB'); w, h = ref.size
por = ref.crop((w // 2 - 270, 40, w // 2 + 270, h - 40)).resize((430, 548))
o = bg.copy(); d = ImageDraw.Draw(o); x, y = 790, 110
d.rectangle((x + 14, y + 14, x + 430 + 14 + 24, y + 548 + 14 + 24), fill=(70, 66, 60))
d.rectangle((x - 12, y - 12, x + 430 + 12, y + 548 + 12), fill=(18, 18, 18)); o.paste(por, (x, y))
o.save(H / 'backgrounds/earnings_night_v7.jpg', quality=92); print('drew earnings_night_v7')
