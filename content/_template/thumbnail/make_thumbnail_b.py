"""Thumbnail B (the A/B test): a drawn scene with a caricature of the real person (never a photo, rule R6), 2-4 words and the
Analyst small in a corner. usage: python make_thumbnail_b.py  -> thumbnail-b.png next to this file.
1. Draw the scene (channel/PACKAGING.md section 2, prompt recipe; make three, keep the most recognisable) and save it as
   visuals/backgrounds/thumb_b_scene.jpg.
2. Edit TOP and KEY ("|" in KEY starts a second yellow line), FACE, and SIDE (the side away from the person), then run this.
Pilot example: TOP "BUFFETT'S", KEY "OTHER PEOPLE'S|MONEY", FACE 6, SIDE 'right'."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'pipeline/thumbnail'))
from thumb_b import make
TOP, KEY, FACE, SIDE = "NAME'S", "KEY|WORDS", 6, 'right'
print(make(HERE.parent / 'visuals/backgrounds/thumb_b_scene.jpg', HERE / 'thumbnail-b.png', TOP, KEY, FACE, side=SIDE))
