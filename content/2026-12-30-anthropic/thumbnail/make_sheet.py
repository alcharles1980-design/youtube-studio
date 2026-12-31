"""The four-up sheet: this pair beside the SpaceX pair, large and at 168 px. usage: python3 make_sheet.py <SpaceX thumbnail folder>"""
from thumb_common import *
import sys
sx = pathlib.Path(sys.argv[1]); fs = [sx / 'thumbnail.png', sx / 'thumbnail-b.png', HERE / 'thumbnail.png', HERE / 'thumbnail-b.png']
s = Image.new('RGB', (1640, 1080), (24, 24, 28))
for i, f in enumerate(fs):
    t = Image.open(f).convert('RGB')
    s.paste(t.resize((800, 450), Image.LANCZOS), (13 + i % 2 * 814, 13 + i // 2 * 464)); s.paste(t.resize((168, 94), Image.LANCZOS), (440 + i * 196, 957))
s.save(HERE / 'seen/four-up.jpg', quality=90)
