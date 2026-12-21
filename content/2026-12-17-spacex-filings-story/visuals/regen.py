"""Redraw every chart and panel picture (R17: each on its scene). usage: python3 regen.py [name ...]   (from visuals/)"""
import sys, charts, panels, scenes
names = sys.argv[1:] or sorted(charts.CH)
for n in names:
    fn, k = charts.CH[n]; charts.CUR[0] = n
    for s in range(k):
        for v in (0, 1, 2):      # v 1 and 2: the same picture on two more scenes (spec._speed swaps them in so no still runs past 4 s)
            scenes.STAGE[0] = s; scenes.VAR[0] = v; charts.save(f'{n}_{s + v * k}', fn(s))
        scenes.VAR[0] = 0
print('redrawn', len(names))
