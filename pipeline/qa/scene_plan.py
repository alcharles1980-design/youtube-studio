#!/usr/bin/env python3
"""The picture plan of a video built from visuals/SCENES.yaml (scene format, 28 Dec 2026), in the shape imagery_plan.plan() gives every picture check.

A video with visuals/SCENES.yaml is filmed from that file, so spec.py and any imagery_plan.json beside it describe a film that is not made: the
checks read this instead. Videos without the file never reach this module.

Times: each picture starts 0.25 s before its from_words are spoken (voice/narration_words.json), a chapter opens in the pause, and no picture is
left under 2.6 s where its neighbours can give the time. This is the rule of the v5 builder (content/<folder>/visuals/v5/build_scenes.py); the
t0, seconds and at_about_s written in SCENES.yaml are estimates and are not used. No narration words: the times are None and the timed checks say so.
Layout of one picture: what is drawn over it (a quote card, a bars or share panel = chart, a line panel = timeline), else the full picture.
number_style is taken only from the scene file (picture or text "number_style") or from a drawn panel; a plain text tag has none, and shot_kind says so."""
import difflib, html, json, pathlib, re

FILE = 'visuals/SCENES.yaml'
LEAD_S, MIN_SHOT_S, CHAPTER_PAUSE_S = 0.25, 2.6, 0.55
PANEL = {'bars': ('chart', 'B'), 'share': ('chart', 'B'), 'line': ('timeline', 'L'), 'sum': (None, None)}


def has(video): return (pathlib.Path(video) / FILE).exists()


def scenes(video):
    """-> the list of scenes. Raises ValueError when the file holds none: a plan nobody can read is never an empty pass."""
    import scene_check
    s, why = scene_check.load_scenes(pathlib.Path(video) / FILE)
    if s is None: raise ValueError(why)
    return s


def graphics(video):
    """-> {'<scene>.<picture index>': panel} of visuals/v5/graphics.yaml (the panels drawn over pictures), else {}."""
    import yaml
    f = pathlib.Path(video) / 'visuals/v5/graphics.yaml'
    d = yaml.safe_load(f.read_text()) if f.exists() else None
    return {k: g for k, g in (d or {}).items() if isinstance(g, dict) and g.get('mode')}


def pictures(video):
    """-> [(scene, index in scene, picture, panel or None)] in file order."""
    g = graphics(video)
    return [(sc, i, p, g.get(f'{sc.get("scene")}.{i}')) for sc in scenes(video) for i, p in enumerate(sc.get('pictures') or [])]


def lines(video):
    f = pathlib.Path(video) / 'voice/lines.json'
    return json.loads(f.read_text()) if f.exists() else []


def times(video, arrivals=None):
    """-> ([start s of each picture], end s, [notes]); arrivals (a list) is filled with the second each picture's text lands. Starts are None when the narration words or lines are missing."""
    v = pathlib.Path(video); pics = pictures(v); wf = v / 'voice/narration_words.json'; rows = lines(v)
    if not wf.exists() or not rows: return [None] * len(pics), None, ['no voice/narration_words.json or voice/lines.json: picture times are unknown']
    W = json.loads(wf.read_text()); W = W['words'] if isinstance(W, dict) else W
    import wave
    def secs(name):
        with wave.open(str(v / 'voice' / name)) as w: return w.getnframes() / w.getframerate()
    norm = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower())
    mine = [(r['p'], norm(m)) for r in rows for m in r['text'].split()]; tm = {}; idx = {}
    for a, b, n in difflib.SequenceMatcher(a=[m[1] for m in mine], b=[norm(w[0]) for w in W], autojunk=False).get_matching_blocks():
        for i in range(n): tm[a + i] = (float(W[b + i][1]), float(W[b + i][2]))
    for i, (p, _) in enumerate(mine): idx.setdefault(p, []).append(i)
    sec = {r['p']: r.get('sec') for r in rows}; first = {p for p in sec if p and sec[p] != sec.get(p - 1)}
    notes = []

    def find(p, phrase, start):
        ix = idx.get(p, []); words = [w for w in map(norm, str(phrase).split()) if w]
        for n in range(len(words), 0, -1):
            for s0 in (start, 0):
                for k in range(s0, len(ix) - n + 1):
                    if all(mine[ix[k + j]][1] == words[j] for j in range(n)):
                        t = next((tm[i][0] for i in ix[k:] if i in tm), None)
                        if t is not None: return t, k
            if n < 2: break
        return None, start

    starts, fixed, cur, last_p, seen_scene = [], {0}, 0, None, None
    for n, (sc, i, pic, _) in enumerate(pics):
        p = sc.get('paragraph'); first_of_p = p != last_p
        if i == 0: cur = 0
        last_p = p
        t, k = find(p, pic.get('from_words'), cur)
        if t is None: notes.append(f'{sc.get("scene")}: from_words {pic.get("from_words")!r} are not in the narration; its time is taken as 3 s after the picture before'); t = (starts[-1] + 3.0) if starts else 0.0
        cur = k; t -= LEAD_S
        if arrivals is not None:
            at, _ = find(p, (pic.get('text') or {}).get('arrives_on'), max(0, k - 3)); arrivals.append(None if at is None else at - 0.05)
        if first_of_p and p in first:
            before = [tm[j][1] for j in idx.get(p - 1, []) if j in tm]
            if before: t = min(t, max(before) + CHAPTER_PAUSE_S)
        starts.append(t)
    end = max(float(w[2]) for w in W)
    if (v / 'voice/hook_mix.wav').exists() and (v / 'voice/body.wav').exists(): end = secs('hook_mix.wav') + secs('body.wav')
    if starts:
        starts[0] = 0.0
        for n in range(1, len(starts)): starts[n] = max(starts[n], starts[n - 1] + MIN_SHOT_S)
        for n in range(len(starts) - 1, 0, -1): starts[n] = min(starts[n], (starts[n + 1] if n + 1 < len(starts) else end) - MIN_SHOT_S)
    return starts, end, notes


def shown_text(pic, panel):
    """every word this picture puts over itself: the text tag and the panel's strings and figures."""
    out = [str((pic.get('text') or {}).get('words') or '')]

    def walk(x):
        if isinstance(x, str): out.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ('mode', 'on', 'col', 'w', 'h', 'x', 'y', 'share'): walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x: walk(v)
    if panel: walk(panel)
    # as the screen shows it: character codes turned into their characters (&#215; is a times sign, not the number 215), markup dropped
    return [html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', s)) for s in out if s]


def events(video):
    """-> ([seconds at which something new is on screen], {chapter-opening seconds}, end): a new picture, or its text landing on a later word."""
    pics = pictures(video); arr = []; starts, end, _ = times(video, arr)
    if not starts or starts[0] is None: return [], set(), None
    sec = {r['p']: r.get('sec') for r in lines(video)}; ev, chap, last = set(), set(), None
    for n, (sc, i, pic, _) in enumerate(pics):
        t = round(starts[n], 3); ev.add(t); p = sc.get('paragraph')
        if p != last and p and sec.get(p) != sec.get(p - 1): chap.add(t)
        last = p; nxt = starts[n + 1] if n + 1 < len(pics) else end
        if arr[n] is not None and starts[n] + 0.3 < arr[n] < nxt: ev.add(round(arr[n], 3))
    return sorted(ev), chap, end


def screen_texts(video):
    """-> [(where, text)]: every headline, source line and word put over a picture, the one list of what the film writes."""
    out = []
    for s in scenes(video): out += [(str(s.get('scene')), str(s.get(k) or '')) for k in ('headline', 'source_line') if s.get(k)]
    for sc, i, pic, panel in pictures(video): out += [(f'{sc.get("scene")}.{i}', t) for t in shown_text(pic, panel)]
    return out


def review_events(video):
    """-> [(second, 'newlook' | 'person' | 'number', note)] for the review pack's choice of clips."""
    pics = pictures(video); starts, _, _ = times(video); out = []; last = None
    for n, (sc, i, pic, panel) in enumerate(pics):
        t = starts[n]; text = pic.get('text') or {}
        if t is None: continue
        if sc.get('scene') != last: out.append((round(t, 3), 'newlook', str(sc.get('scene'))))
        last = sc.get('scene'); words = ' '.join(shown_text(pic, panel))
        if text.get('type') in ('name', 'quote') or str(pic.get('credit', '')).startswith('PAINTED'): out.append((round(t, 3), 'person', words[:60]))
        elif re.search(r'\d', words): out.append((round(t, 3), 'number', words[:60]))
    return out


def plan(video):
    import imagery_plan as ip
    v = pathlib.Path(video); pics = pictures(v); starts, end, notes = times(v); tags = ip.scene_tags(v)
    sec = {r['p']: r.get('sec') for r in lines(v)}; steps, layouts, j_of = [], [], {}
    for n, (sc, i, pic, panel) in enumerate(pics):
        p = sc.get('paragraph'); j = j_of.get(p, 0); j_of[p] = j + 1
        t0 = starts[n]; dur = None if t0 is None else round((starts[n + 1] if n + 1 < len(pics) else end) - t0, 3)
        t0 = None if t0 is None else round(t0, 3)
        name = pathlib.PurePosixPath(str(pic.get('file'))).stem; text = pic.get('text') or {}
        lay, style = PANEL.get((panel or {}).get('mode'), (None, None))
        if not lay: lay = 'quote' if text.get('type') == 'quote' else 'chart' if text.get('type') == 'small chart' and ' / ' in str(text.get('words')) else 'full-bleed photo'
        number = any(re.search(r'\d', s) for s in shown_text(pic, panel))
        steps.append({'p': p, 'j': j, 't0': t0, 'dur': dur, 'chapter': sec.get(p), 'images': [name], 'motion': 'camera', 'static_ok': False,
                      'real_subjects': sorted({(tags.get(name) or {}).get('real_subject')} - {None}), 'layout': lay, 'number': number,
                      'number_style': (text.get('number_style') or pic.get('number_style') or style) if number else None, 'white_card': False, 'unknown_overlays': []})
        layouts.append({'p': p, 't0': t0, 'dur': dur, 'type': lay})
    return {'steps': steps, 'layouts': layouts, 'source': FILE, 'notes': notes}
