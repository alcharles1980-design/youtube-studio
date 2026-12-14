"""Rebuild this video's thumbnail B (drawn scene for the A/B test; channel/PACKAGING.md section 2).
usage: python make_thumbnail_b.py  -> thumbnail-b.png next to this file.
Scene: visuals/backgrounds/thumb_b_scene.jpg (Cloudflare FLUX.2 klein 4B, 13 Dec 2026, style ref office_1964.jpg; prompt in
PACKAGING.md's recipe: a caricature of Warren Buffett, arms crossed, beside a brass engine pouring gold coins).
Words (13 Dec 2026: the name on both thumbnails; B pairs with title A, "How Warren Buffett Turned Insurance Into $176
Billion"): "BUFFETT'S" / "OTHER PEOPLE'S MONEY"; the Analyst face 6 (money eyes), bottom right."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'pipeline/thumbnail'))
from thumb_b import make
print(make(HERE.parent / 'visuals/backgrounds/thumb_b_scene.jpg', HERE / 'thumbnail-b.png', "BUFFETT'S", "OTHER PEOPLE'S|MONEY", 6, side='right'))
