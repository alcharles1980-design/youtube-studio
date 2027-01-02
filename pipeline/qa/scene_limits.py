"""The picture limits of a scene video (one filmed from visuals/SCENES.yaml; numbers: channel/imagery_targets.json "scene_video").

Albert, 28 Dec 2026 19:52 ET, all he wrote: "Yes to the V5 picture limits, yes run one more picture review, and close 173." The limits are the
text put to him and accepted, for scene videos only: at least 3 different pictures a paragraph on average, and no scene picture used twice;
a normal picture stays up to 6 seconds, and a chart that is still building up to 12; no limit on the number of full-screen pictures.
It stands in for the card-engine UNIQUE / COUNT / LAYOUT / layout run and share findings (unique_images.run calls it); every other video never
reaches this module. A GRAPHIC is a full-frame chart, map, timeline, sum, list or document, or a chart drawn over a picture: it may stay up to 12 s
when a new part is drawn at least every 6 s (our number). Only drawn content is a new part (a figure, bar, line, row, pin, term of a sum or list): never a
title, headline, label, panel or caption. Everything else, and any page with nothing drawn on it, is a scene picture: 6 s.
Times are those of the built page (the film as filmed). Without one they are estimated from the narration, which proves nothing about build-up:
at="plan" (the gate before filming) then WARNs on every timed finding, at="film" FAILs as not measured."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip, scene_plan, near_copy, opening_pin

EPS = 0.001
# where each graphic element of a built page keeps its parts: element -> (list, index of the part's delay, (index, value) a row needs to be new, else None)
ROWS = {'gchart': ('items', 4, None), 'gline': ('items', 3, None), 'gsum': ('items', 3, None), 'gsplit': ('parts', 3, None), 'grings': ('items', 4, None),
        'gwho': ('items', 4, (3, 'new')), 'glist': ('items', 2, None), 'gdoc': ('lines', 1, None), 'gmap': ('pins', 6, (4, 1))}
PANEL_STEP = {'bars': 0.18, 'line': 0.3, 'sum': 0.3}      # a panel's parts arrive one after another (build_scenes.py panel_anim)
DRAWN = tuple(ROWS) + ('gshare', 'gquote', 'panel')


def limits(t=None): return (t or ip.targets())['scene_video']


def parts_of(el, t0):
    """-> the seconds at which something new is DRAWN by this element (t0: the second the element's page starts on the video clock): a figure, bar, line,
    row, pin, or term of a sum or list. A title, headline, label, tag, caption or source line, and a frame or panel with nothing in it, give none."""
    k = el.get('k')
    if k not in DRAWN or 't0' not in el: return []
    a = t0 + float(el['t0'])
    if k == 'gquote': return [a]
    if k == 'gshare': return [a] + ([a + float(el['d'])] if el.get('d') is not None else [])
    if k == 'panel':
        if el.get('mode') == 'share': return [a] if el.get('share') is not None or el.get('big') else []
        return [a + n * PANEL_STEP.get(el.get('mode'), 0) for n in range(len(el.get('items') or []))]
    name, at, need = ROWS[k]
    return [a + float(r[at]) for r in el.get(name) or [] if len(r) > at and (need is None or r[need[0]] == need[1])]


def measure(video, work=None, pages=True):
    """-> (items in film order, 'built' | 'estimated' | 'none'). work: read the built page from this folder instead of the newest pictures pack; pages=False: read none."""
    v = pathlib.Path(video); pics = scene_plan.pictures(v); built = scene_plan.built_beats(v, work) if pages else None
    beats = {}
    if built:
        for f, bs, meta in scene_plan.built_pages(v, work):
            if f.name == 'page.html' and 'T0' not in meta: built = None; break      # the body page's clock is unknown: its times would be wrong
            for b in bs: beats[str(b.get('id'))] = (float(meta.get('T0', 0.0)), b)
    steps = None if built else scene_plan.plan(v)['steps']
    how = 'built' if built else 'estimated' if steps and steps[0]['t0'] is not None else 'none'
    items = []
    for n, (sc, i, pic, panel) in enumerate(pics):
        key = f'{sc.get("scene")}.{i}'; full = pic.get('layout') not in (None, 'photo'); g = pic.get('graphic') or {}
        it = {'id': key, 'p': sc.get('paragraph'), 'file': str(pic.get('file')), 'full': full, 'graphic': (full and bool(g)) or bool((panel or {}).get('panel')), 'parts': [], 't0': None, 'end': None}
        it['ident'] = ('graphic', pic.get('layout'), g.get('title') or key) if full else ('picture', it['file'])
        if built:
            T0, b = beats[key]; it['t0'] = T0 + float(b['t0']); it['end'] = it['t0'] + float(b['dur'])
            it['parts'] = [t for el in b.get('add', []) for t in parts_of(el, T0)]
            # what is on the page decides, not the layout's name: with nothing drawn it is a normal picture (and counted for reuse as one)
            it['graphic'] = bool(it['parts']); it['full'] = full and it['graphic']
            if full and not it['graphic']: it['ident'] = ('picture', it['file'])
        elif how == 'estimated':
            it['t0'] = steps[n]['t0']; it['end'] = it['t0'] + steps[n]['dur']
        items.append(it)
    for a, b in zip(items, items[1:]):      # a picture is on screen until the next one starts
        if a['t0'] is not None: a['end'] = b['t0']
    if built and items: items[-1]['end'] = max(items[-1]['t0'], items[-1]['end'] - silent_end(v))
    return items, how


def silent_end(video):
    """Seconds the last picture holds after the last word for YouTube's end screen (SCENES.yaml `end: tail_s`; lesson 232): not judged as a long picture."""
    import yaml
    d = yaml.safe_load((pathlib.Path(video) / scene_plan.FILE).read_text())
    return min(float(((d.get('end') if isinstance(d, dict) else None) or {}).get('tail_s') or 0), 20.0)      # YouTube's end screen lasts at most 20 s (build_scenes refuses more)


def stretches(items):
    """Consecutive entries that show the same picture (or the same graphic, built further) are one stay on screen."""
    out = []
    for it in items:
        if out and out[-1]['ident'] == it['ident']:
            s = out[-1]; s['end'] = it['end']; s['graphic'] |= it['graphic']; s['parts'] += it['parts']; s['ids'].append(it['id'])
        else: out.append(dict(it, parts=list(it['parts']), ids=[it['id']]))
    for s in out:
        s['dur'] = None if s['t0'] is None else s['end'] - s['t0']
        if s['dur'] is not None:
            edges = [s['t0']] + sorted(t for t in s['parts'] if s['t0'] < t < s['end']) + [s['end']]
            s['wait'] = max(b - a for a, b in zip(edges, edges[1:]))
    return out


def building(video, work=None):
    """-> [(start, end)] on the video clock of the graphics that pass the building rule, read from the built page. PACE allows a still stretch of up to 12 s inside them and nowhere else."""
    if not scene_plan.filmed(video): return []
    items, how = measure(video, work)
    if how != 'built': return []
    c = limits()
    return [(s['t0'], s['end']) for s in stretches(items) if s['graphic'] and s['dur'] <= c['graphic_max_s'] + EPS and s['wait'] <= c['new_part_max_s'] + EPS]


def pace_spans(video, work=None):
    """-> (building graphics, normal scene pictures within their limit, seconds at which the plan changes picture), all on the video clock and all from the
    built page, else three empty lists. PACE reads them (pace_probe.excused): a still stretch may be as long as the accepted limit on the picture."""
    if not scene_plan.filmed(video): return [], [], []
    items, how = measure(video, work)
    if how != 'built': return [], [], []
    c = limits()
    normal = [(s['t0'], s['end']) for s in stretches(items) if not s['graphic'] and s['dur'] <= c['picture_max_s'] + EPS]
    return building(video, work), normal, [it['t0'] for it in items[1:]]


def near_pairs(video, files):
    """-> (near-copy pairs of scene picture files, files that could not be fingerprinted), with near_copy.py's fingerprints and limits."""
    T = ip.targets(); c = T['r19']['near_copy']; cache = ip.ROOT / T['r19']['scene']['cache_dir']; hashes, missing = {}, []
    for f in files:
        try: hashes[f] = near_copy.hashes_of(pathlib.Path(video) / f, cache, c['hash_size'])
        except Exception: missing.append(f)
    names = list(hashes); found = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if near_copy.hamming(hashes[a][0], hashes[b][0]) <= c['phash_max_distance'] or near_copy.hamming(hashes[a][1], hashes[b][1]) <= c['dhash_max_distance']: found.append((a, b))
    return found, missing


def analyse(items, how, near=((), ()), at='film', min_front_s=None, t=None, ok=None):
    """-> (fails, warns, info). ok (opening_pin.gate): a finding about hook pictures alone, inside the hook, is a NOTE in warns."""
    c = limits(t); fails, warns = [], []

    def found(into, said, ids, end=None):
        if ok and ok.hook(ids) and (end is None or end <= ok.end + 0.05): warns.append(ok.note(said))      # a stay that runs into the body is not the opening's alone
        else: into.append(said)
    if not items: return ['UNIQUE: the scene file holds no picture'], [], 'UNIQUE: nothing to read'
    per = {}
    for it in items: per.setdefault(it['p'], set()).add(it['ident'])
    avg = sum(len(x) for x in per.values()) / len(per)
    if avg < c['per_paragraph_avg_min'] - 1e-9: fails.append(f'UNIQUE: {avg:.2f} different pictures a paragraph on average over {len(per)} paragraphs (at least {c["per_paragraph_avg_min"]:g})')
    uses = {}
    for it in items:
        if not it['full']: uses.setdefault(it['file'], []).append(it['id'])
    stem = lambda f: pathlib.PurePosixPath(f).stem
    for f, ids in uses.items():
        if len(ids) > 1: found(fails, f'UNIQUE: scene picture {stem(f)} is used {len(ids)} times ({", ".join(ids)}); a scene picture is used once', ids)
    pairs, missing = near
    for a, b in pairs: found(fails, f'UNIQUE: scene pictures {stem(a)} ({uses[a][0]}) and {stem(b)} ({uses[b][0]}) are near-copies: one picture used twice', uses[a] + uses[b])
    if missing: fails.append(f'UNIQUE: {len(missing)} scene picture(s) are not on this disk, so reuse was not measured (e.g. {", ".join(stem(f) for f in missing[:3])})')
    timed = []      # findings that need the film's own times
    st = stretches(items) if how != 'none' else []
    for s in st:
        who = f'{s["ids"][0]}' + (f' to {s["ids"][-1]}' if len(s['ids']) > 1 else ''); when = f'from {s["t0"]:.1f} s'
        stay = lambda said: found(timed, said, s['ids'], s['end'] if how == 'built' else float('inf'))      # estimated times excuse nothing
        if not s['graphic']:
            if s['dur'] > c['picture_max_s'] + EPS: stay(f'UNIQUE: scene picture {who} ({stem(s["file"])}) stays {s["dur"]:.2f} s {when} (at most {c["picture_max_s"]:g} s)')
        elif s['dur'] > c['graphic_max_s'] + EPS: stay(f'UNIQUE: graphic {who} stays {s["dur"]:.2f} s {when} (at most {c["graphic_max_s"]:g} s)')
        elif s['dur'] > c['picture_max_s'] + EPS:
            if how != 'built': warns.append(f'UNIQUE: graphic {who} stays about {s["dur"]:.1f} s; whether it keeps building is measured on the built page')
            elif s['wait'] > c['new_part_max_s'] + EPS: stay(f'UNIQUE: graphic {who} stays {s["dur"]:.2f} s {when} and stops building: nothing new for {s["wait"]:.2f} s (at most {c["new_part_max_s"]:g} s)')
    if min_front_s:
        for a, b in zip(st, st[1:]):
            if a['dur'] < min_front_s - EPS: found(timed, f'UNIQUE: {a["ids"][-1]} is replaced after {a["dur"]:.2f} s (at least {min_front_s:g} s a picture)', a['ids'], a['end'] if how == 'built' else float('inf'))
    if how == 'built': fails += timed
    elif at == 'plan': warns += [f'{x} [estimated time]' for x in timed] + ['UNIQUE: no built page yet: times are estimates; contract_check judges the built film']
    else: fails += timed + ['UNIQUE: how long pictures stay was NOT measured on a built page (build it: python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)']
    longest = lambda g: max((s['dur'] for s in st if s['graphic'] == g), default=0.0)
    info = (f'UNIQUE: {avg:.2f} different pictures a paragraph, {len(uses)} scene pictures; longest scene picture {longest(False):.2f} s, longest graphic {longest(True):.2f} s; '
            + {'built': 'timed on the built page', 'estimated': 'times ESTIMATED', 'none': 'NOT timed'}[how])
    return fails, warns, info


def run(video, at='film', work=None):
    # the gate before filming reads only a page built by its own run: an older pack's page is another film's timing
    items, how = measure(video, work, pages=at != 'plan' or bool(work))
    files = list(dict.fromkeys(it['file'] for it in items if not it['full']))
    return analyse(items, how, near_pairs(video, files), at, ip.targets()['r19']['count']['min_front_hold_s'] if ip.r19_video(video) else None, ok=opening_pin.gate(video))
