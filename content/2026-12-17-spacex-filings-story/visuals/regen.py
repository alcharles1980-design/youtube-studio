"""Redraw every chart and panel picture (R17: each on its scene). usage: python3 regen.py [name ...]   (from visuals/)"""
import sys, charts, panels
names = sys.argv[1:] or sorted(charts.CH)
for n in names:
    fn, k = charts.CH[n]; charts.CUR[0] = n
    for s in range(k): charts.save(f'{n}_{s}', fn(s))
print('redrawn', len(names))
