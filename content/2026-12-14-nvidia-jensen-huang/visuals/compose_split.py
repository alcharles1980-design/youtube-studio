"""P43 callback picture (round 4): P42's data hall on the left, AlexNet's two cards on the right, one divider. usage: python visuals/compose_split.py"""
import pathlib
from PIL import Image, ImageDraw
B = pathlib.Path(__file__).resolve().parent / 'backgrounds'
a, b = Image.open(B / 'datahall_nodes_v2.jpg').convert('RGB'), Image.open(B / 'graphics_cards_desk_v4.jpg').convert('RGB')
def half(im): w, h = im.size; return im.crop((w // 4, 0, w // 4 + w // 2, h)).resize((672, 768))
o = Image.new('RGB', (1344, 768)); o.paste(half(a), (0, 0)); o.paste(half(b), (672, 0))
ImageDraw.Draw(o).rectangle((668, 0, 676, 768), fill=(18, 18, 18)); o.save(B / 'split_hall_cards.jpg', quality=92); print('drew split_hall_cards')
