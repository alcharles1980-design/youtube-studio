"""Thumbnail B, for title B ("Anthropic's $900 Billion Bet, Explained"): Dario Amodei painted as he looks now (pics/tn_v2_1b.png), in a data centre aisle (pics/tn_dc1.jpg). Words: AMODEI: CAN CLAUDE PAY?
True to the film: chapters 4 to 6 ask whether Claude's customers can cover what is promised, and the payoff says that is still unknown. Concept 3, as SpaceX. usage: python3 make_thumbnail_b.py"""
from make_concepts_v2 import *
pair_b('tn_v2_1b.png').save(HERE / 'thumbnail-b.png', optimize=True)
