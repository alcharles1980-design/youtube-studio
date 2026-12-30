"""The map outline behind a film's map graphics: land and state lines as SVG paths, from Natural Earth (public domain). It covers only the Pacific and the
southern United States; a film that needs another part of the world keeps its own visuals/v5/worldmap.json.
usage: python worldmap.py NE_DIR  -> worldmap.json next to this file. World units: X = (lon - 140) * 20, Y = (60 - lat) * 20 (lon < 0 wraps by +360)."""
import json, pathlib, sys
NE = pathlib.Path(sys.argv[1])
def geo(n): return json.load(open(NE / f'{n}.geojson'))['features']
def rings(g):
    t, c = g['type'], g['coordinates']
    return {'Polygon': lambda: [c[0]], 'MultiPolygon': lambda: [p[0] for p in c], 'LineString': lambda: [c], 'MultiLineString': lambda: c}.get(t, lambda: [])()
def path(features, box, step, close, dp=1):
    out = []
    for f in features:
        for r in rings(f['geometry']):
            mean = sum(x for x, _ in r) / len(r); add = 360 if mean < 0 else 0
            pts = [((x + add - 140) * 20, (60 - y) * 20) for x, y in r]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if max(xs) < box[0] or min(xs) > box[2] or max(ys) < box[1] or min(ys) > box[3]: continue
            keep = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - keep[-1][0]) + abs(p[1] - keep[-1][1]) >= step: keep.append(p)
            if len(keep) > 2 or not close: out.append('M' + 'L'.join(f'{x:.{dp}f} {y:.{dp}f}' for x, y in keep) + ('Z' if close else ''))
    return ''.join(out)
world = (-400, -200, 3600, 1900)
atoll = ((165.5 - 140) * 20, (60 - 11) * 20, (170 - 140) * 20, (60 - 7) * 20)
land = path(geo('ne_50m_land'), world, 1.2, True) + path(geo('ne_10m_minor_islands'), atoll, 0.02, True, 2)
states = path([f for f in geo('ne_50m_admin_1_states_provinces_lines')], (1500, -200, 3600, 1900), 1.2, False)
(pathlib.Path(__file__).resolve().parent / 'worldmap.json').write_text(json.dumps(dict(land=land, states=states, reefs=path(geo('ne_10m_reefs'), atoll, 0.02, False, 2))))
print(len(land) // 1024, 'KB land', len(states) // 1024, 'KB states')
