"""Thumbnail A, for title A ("Where Does Anthropic's $17 Billion Go?"): Dario Amodei painted as he looks now (pics/tn_v2_1a.png), in the film's data centre aisle (an_p14_07). Words: AMODEI: WHO KEEPS IT?
True to the film: its question is "who ends up with it?" and its answer is the companies that own the computers. Concept 3, as SpaceX (Albert, 30 Dec 2026). usage: python3 make_thumbnail.py"""
from make_concepts_v2 import *
pair_a('tn_v2_1a.png').save(HERE / 'thumbnail.png', optimize=True)
