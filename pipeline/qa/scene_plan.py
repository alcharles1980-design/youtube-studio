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
WORK = pathlib.Path(__file__).resolve().parents[2] / 'WORK'      # pictures packs and their built pages (a test points it elsewhere)
PANEL = {'bars': ('chart', 'B'), 'share': ('chart', 'B'), 'line': ('timeline', 'L'), 'sum': (None, None)}


def has(video): return (pathlib.Path(video) / FILE).exists()


def scenes(video):
    """-> the list of scenes. Raises ValueError when the file holds none: a plan nobody can read is never an empty pass."""
    import scene_check
    s, why = scene_check.load_scenes(pathlib.Path(video) / FILE)
    if s is None: raise ValueError(why)
    return s


# the plan's picture "layout" -> (the named layout it is, the number style it draws)
FULL = {'chart': ('chart', 'B'), 'sum': ('chart', None), 'timeline': ('timeline', 'L'), 'map': ('map', 'M'), 'document': ('document-zoom', None), 'quote': ('quote', None)}
NOT_DRAWN = ('mode', 'on', 'ons', 'col', 'colour', 'w', 'h', 'x', 'y', 'share', 'value', 'max', 'claim', 'claims', 'state', 'lat', 'lon', 'kind', 'view', 'box', 'rot', 'bg', 'key', 'mask')


def screens(video):
    """-> {picture name: [words drawn on a screen inside the picture]} (visuals/v5/graphics.yaml "screens")."""
    import yaml
    f = pathlib.Path(video) / 'visuals/v5/graphics.yaml'
    d = yaml.safe_load(f.read_text()) if f.exists() else None
    return (d or {}).get('screens') or {}


def graphics(video):
    """-> {'<scene>.<picture index>': panel} of visuals/v5/graphics.yaml (the panels drawn over pictures), else {}."""
    import yaml
    f = pathlib.Path(video) / 'visuals/v5/graphics.yaml'
    d = yaml.safe_load(f.read_text()) if f.exists() else None
    return {k: g for k, g in (d or {}).items() if isinstance(g, dict) and g.get('mode')}


def pictures(video):
    """-> [(scene, index in scene, picture, panel or None)] in file order."""
    g = graphics(video)
    on = screens(video); out = []
    for sc in scenes(video):
        for i, p in enumerate(sc.get('pictures') or []):
            full = p.get('layout') not in (None, 'photo')
            panel = None if full else g.get(f'{sc.get("scene")}.{i}')      # a full-frame graphic replaces the panel
            inside = None if full else on.get(pathlib.PurePosixPath(str(p.get('file'))).stem)
            extra = {k: v for k, v in (('panel', panel), ('screens', inside)) if v}
            out.append((sc, i, p, extra or None))
    return out


def lines(video):
    f = pathlib.Path(video) / 'voice/lines.json'
    return json.loads(f.read_text()) if f.exists() else []


def times(video, arrivals=None, asked=None):
    """-> ([start s of each picture], end s, [notes]); arrivals (a list) is filled with the second each picture's text lands. Starts are None when the narration words or lines are missing.
    asked (a list): judge the plan against the voice, never a built page, and fill it with the second each picture's own words ask for, before short pictures push the next ones on."""
    v = pathlib.Path(video); pics = pictures(v); wf = v / 'voice/narration_words.json'; rows = lines(v)
    built = built_beats(v) if asked is None else None
    if built:      # the film as built is the truth about its own times
        got = [built[f'{sc.get("scene")}.{i}'] for sc, i, _, _ in pics]
        if arrivals is not None: arrivals.extend([None] * len(pics))
        return [g[0] for g in got], max(g[2] for g in got), []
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
        if asked is not None: asked.extend(starts)
        starts[0] = 0.0
        for n in range(1, len(starts)): starts[n] = max(starts[n], starts[n - 1] + MIN_SHOT_S)
        for n in range(len(starts) - 1, 0, -1): starts[n] = min(starts[n], (starts[n + 1] if n + 1 < len(starts) else end) - MIN_SHOT_S)
    if starts: notes.append('no built page holds these pictures, so their times are ESTIMATED from the narration words (the builder may set them differently)')
    return starts, end, notes


def filmed(video):
    """True when the film is really filmed from the scene file: visuals/spec.py names a BUILDER that exists in the video and reads SCENES.yaml.
    Only then do the scene video's picture limits apply (scene_limits.py); a SCENES.yaml beside another film keeps the old ones."""
    if not has(video): return False
    try:
        b = builder(video)
        return bool(b) and 'SCENES.yaml' in (pathlib.Path(video) / b).read_text()
    except (OSError, SyntaxError, ValueError): return False


# (Albert, 29 Dec 2026 19:03 ET: "Ok") still areas (motion_check.py), bare background (frame_fill.py) and shot rotation (shot_kind.py) advise and never block on a film
# really filmed from its scene file. This is the one place that decides it; the scene versions in scene_drawn.py and every other check keep their force.
ADVISORY = ('MOTION', 'FRAME', 'SHOTS')
ADVISORY_WHY = 'not binding for scene films, Albert 29 Dec 2026'


def advisory(video, label):
    """True when this check only advises for this video. A check copy (zz-<folder>-pics / -prefilm) is judged as the video beside it that it copies."""
    v = pathlib.Path(video).resolve(); m = re.fullmatch(r'zz-(.+)-(?:pics|prefilm)', v.name)
    if m and (v.parent / m[1]).is_dir(): v = v.parent / m[1]
    return label in ADVISORY and filmed(v)


def advisory_text(count=None, first=''):
    """what every advisory line says after its label: the count (None: not measured), why it does not bind, and the first finding or the reason."""
    return (f'{count} finding(s)' if count is not None else 'not measured') + f', {ADVISORY_WHY}' + (f': {first}' if first else '')


def copy_film(video, copy):
    """what a check copy of a scene video needs beside its text files, so that it is still a scene video and its page can be built: the data files of
    visuals/, the builder's own folder and the recorded narration the builder times by (copies: nothing written to the copy reaches the video)."""
    import shutil
    video, copy = pathlib.Path(video), pathlib.Path(copy)
    try: named = has(video) and builder(video)
    except (OSError, SyntaxError, ValueError): return
    if not named: return
    for f in (video / 'visuals').iterdir():
        if f.is_file() and f.suffix.lower() in ('.py', '.json', '.yaml', '.yml', '.txt', '.csv'): shutil.copy(f, copy / 'visuals' / f.name)
    folder = pathlib.PurePosixPath(named).parent
    if str(folder) != 'visuals' and (video / folder).is_dir(): shutil.copytree(video / folder, copy / folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    for f in (video / 'voice').glob('*.wav'): shutil.copy(f, copy / 'voice' / f.name)
    if (video / 'visuals/archive').exists() and not (copy / 'visuals/archive').exists(): (copy / 'visuals/archive').symlink_to(video / 'visuals/archive')


def built_pages(video, work=None):
    """-> [(page file, its beats, meta or {})] of the newest pictures pack of this video (WORK/pictures_*_work/page.html and hook.html), else []. work: read this folder instead."""
    name = pathlib.Path(video).resolve().name
    import packs
    f = packs.newest(WORK, 'frame_fill.txt', video, lambda f: f.read_text().split('\n', 1)[0] == f'video: {name}')
    pack = f.parent if f else None; out = []
    if work: folder = pathlib.Path(work)
    elif pack is None: return out
    else: folder = pack.parent / (pack.name + '_work')
    import opening_pin
    pin = opening_pin.gate(video)      # a pinned opening: the page he watched is judged, whatever was built since
    for page, meta in (('hook.html', 'hook_meta.json'), ('page.html', 'meta.json')):
        f = pin.page if pin and page == 'hook.html' else folder / page
        if not f.is_file(): continue
        s = f.read_text(); i = s.find('const BEATS=')
        try: beats = json.JSONDecoder().raw_decode(s[i + len('const BEATS='):])[0] if i >= 0 else []
        except ValueError: beats = []
        m = f.parent / meta
        out.append((f, beats, json.loads(m.read_text()) if m.is_file() else {}))
    return out


def _tokens(x):
    out = set()
    def walk(x):
        if isinstance(x, str):
            if not x.startswith('data:'): out.update(re.findall(r'[a-z0-9]+', re.sub(r'</?[a-zA-Z][^>]*>', ' ', html.unescape(x)).lower()))      # an embedded picture is not words
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ('mask', 'img', 'k'): walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x: walk(v)
        elif isinstance(x, (int, float)) and not isinstance(x, bool): out.update(re.findall(r'[a-z0-9]+', str(x)))
    walk(x)
    return out


def builder(video):
    """-> the BUILDER path spec.py names (the engine builds the film from it), else None. Read with ast, never run."""
    import ast
    f = pathlib.Path(video) / 'visuals/spec.py'
    if not f.is_file(): return None
    for n in ast.parse(f.read_text()).body:
        if isinstance(n, ast.Assign) and any(getattr(t, 'id', None) == 'BUILDER' for t in n.targets) and isinstance(n.value, ast.Constant): return n.value.value
    return None


# What a page element holds that is not words (visuals/v5/page2.html's renderers). Everything else is taken as drawn, so a new key is read, not skipped.
NOT_TEXT = ('k', 'c', 'col', 'img', 'mask', 'bg', 'tr', 'mode', 'kind', 'split', 'colour')      # strings: kinds, colours, file names
GEOMETRY = ('x', 'y', 'w', 'h', 'r', 'box', 't0', 't1', 'size', 'vsize', 'lsize', 'msize', 'tsize', 'ty', 'd', 'max', 'share', 'from', 'to', 'zoom_s',
            'cr', 'px', 'py', 'rot', 'rows', 'tight', 'z', 'fx', 'fy', 'ox', 'oy', 'pad', 'cw', 'dim', 'bright', 'soft', 'run')      # numbers only
# the places in a row of items/parts/pins/lines that are a number to scale, a delay, a colour or a state: (element kind or panel mode, list) -> indexes
ROW_DATA = {('gchart', 'items'): (1, 3, 4), ('gline', 'items'): (2, 3), ('gsum', 'items'): (2, 3, 5), ('gsplit', 'parts'): (0, 2, 3),
            ('grings', 'items'): (0, 3, 4), ('gwho', 'items'): (2, 3, 4, 5), ('glist', 'items'): (2,), ('gmap', 'pins'): (0, 1, 4, 5, 6), ('gdoc', 'lines'): (1,),
            ('say', 'words'): (1,),      # a founder's quote drawn word by word: [word, start in seconds]
            ('bars', 'items'): (1, 3, 4), ('line', 'items'): (2,), ('sum', 'items'): (2,)}


def drawn_texts(el):
    """-> every text one element of a built page draws, as the screen shows it (for a picture: the screens drawn inside it)."""
    kind = el.get('mode') if el.get('k') == 'panel' else el.get('k'); out = []

    def walk(x, key):
        if isinstance(x, str):
            if key not in NOT_TEXT and not x.startswith('data:'): out.append(html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', x)))
        elif isinstance(x, dict):
            for k, v in x.items():
                if (kind, k) in ROW_DATA and isinstance(v, list):
                    for row in v:
                        if not isinstance(row, list): walk(row, k); continue
                        for n, cell in enumerate(row):
                            if n not in ROW_DATA[(kind, k)]: walk(cell, None)
                else: walk(v, k)
        elif isinstance(x, list):
            for v in x: walk(v, key)
        elif isinstance(x, (int, float)) and not isinstance(x, bool) and key not in GEOMETRY: out.append(str(x))
    walk(el.get('screen') if el.get('k') == 'bgm' else el, None)
    return [t for t in out if t]


def page_texts(video):
    """-> [(where, text, the text's own record)] of everything the built pages draw, then what graphics.yaml holds for drawings that are not tied to one
    picture (split bar, payer captions), so an edit there is read even before the page is rebuilt. The record is non-empty only for the plan's on-screen
    credit of a picture that has a row in visuals/sources.yaml: the year in "Photo: NASA, June 2011" is that row's date, not a claim of the script."""
    rows = _source_rows(video)
    record = {f'{sc.get("scene")}.{i}': (str(p.get('credit') or ''), rows.get(pathlib.PurePosixPath(str(p.get('file'))).stem) or {}) for sc, i, p, _ in pictures(video)}
    out = []
    for _, beats, _ in built_pages(video):
        for b in beats:
            credit, row = record.get(str(b.get('id')), ('', {}))
            for el in b.get('add', []):
                for t in drawn_texts(el):
                    own = f'{row.get("date_created") or ""} {row.get("title") or ""}' if el.get('k') == 'src' and el.get('cr') and t == html.unescape(credit) else ''
                    out.append((str(b.get('id')), t, own))
    g = _graphics_file(video)
    for sp in (g.get('split') or {}).values():
        for k, v in sp.items():
            if k not in ('colours', 'parts'): out += [('graphics.yaml split', html.unescape(str(x)), '') for x in (v if isinstance(v, list) else [v])]
    out += [('graphics.yaml payer_pictures', str(row[1]), '') for row in (g.get('payer_pictures') or {}).values()]
    return out


def _graphics_file(video):
    import yaml
    f = pathlib.Path(video) / 'visuals/v5/graphics.yaml'
    return (yaml.safe_load(f.read_text()) if f.exists() else None) or {}


def _takeaway(video):
    """The builder's own rule for leaving out the takeaway line under a full-frame graphic (stops.py beside the BUILDER), else None."""
    f = (pathlib.Path(video) / str(builder(video))).parent / 'stops.py'
    if not f.is_file() and (pathlib.Path(video) / 'visuals/scene.yaml').is_file(): f = pathlib.Path(__file__).resolve().parents[1] / 'render/scene/stops.py'      # the shared builder's own
    if not f.is_file(): return None
    ns = {'__name__': 'v5_stops'}; exec(compile(f.read_text(), str(f), 'exec'), ns)
    return ns.get('takeaway')


def _source_rows(video):
    """-> {picture name: its row} of visuals/sources.yaml."""
    import yaml
    f = pathlib.Path(video) / 'visuals/sources.yaml'
    d = (yaml.safe_load(f.read_text()) if f.exists() else None) or {}
    return {str(r.get('id')): r for r in d.get('items') or []}


def standing_source(beats, keys, end_by):
    """-> the words of the source lines drawn on earlier pictures of a scene (keys) that are still on screen at end_by (page seconds): the opening builder
    draws a scene's source line on its first picture and leaves it up to the scene's end (graphics `source_all`). A credit is not a source line."""
    return _tokens([drawn_texts(o) for k in keys for o in beats.get(k, {}).get('add', [])
                    if o.get('k') == 'src' and not o.get('cr') and float(o.get('t1', -1e9)) >= end_by])


def held_card(beats, items, n, end_by):
    """-> the words of a quotation card put up on an earlier picture and held over picture n: the builder writes one card for neighbouring pictures of a
    scene with the same speaker and words (its same_quote) and draws no second one."""
    said = lambda pic: ((pic.get('text') or {}).get('who'), (pic.get('text') or {}).get('words'))
    first = n
    while first and said(items[n][2])[0] and said(items[first - 1][2]) == said(items[n][2]): first -= 1
    return _tokens([drawn_texts(o) for k, _, _, _ in items[first:n] for o in beats.get(k, {}).get('add', []) if o.get('k') == 'say' and float(o.get('t1', -1e9)) >= end_by])


def page_faults(video, notes=None):
    """Is the built film the scene file's? -> (fails, how many pictures matched). Every picture of the plan is on a built page with its own file, its words,
    credit, headline and source line; no page picture is missing from the plan; the page draws no word that no plan file holds.
    Two omissions are the film's design and nothing else is: the takeaway line under a full-frame graphic when the builder's own takeaway() says it only
    repeats; and the on-screen "Photo: NASA" credit on a full-frame graphic (the photo is a blurred background), if the picture's credit line is in
    visuals/sources.yaml. notes (a list) is filled with what was left out.
    A scene's source line and a quotation card may be put up on an earlier picture of the scene, if they are still there when the picture ends."""
    if not builder(video): return ['visuals/spec.py names no BUILDER, so the film is built from spec.py and not from visuals/SCENES.yaml: the scene checks judged a film that is not made'], 0
    pages = built_pages(video)
    if not pages: return ['no built page to compare with visuals/SCENES.yaml (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round> builds it)'], 0
    beats = {str(b.get('id')): b for _, bs, _ in pages for b in bs}
    takeaway, rows = _takeaway(video), _source_rows(video); no_line, no_credit, split_bars, unlabelled = [], [], [], []
    splits = _graphics_file(video).get('split') or {}
    import yaml
    ending = (yaml.safe_load((pathlib.Path(video) / FILE).read_text()) or {}).get('end') or {}
    end = str(ending.get('line') or '')      # the line on the last picture
    tail = float(ending.get('tail_s') or 0); last_key = next((f'{sc.get("scene")}.{i}' for sc, i, _, _ in reversed(pictures(video))), None)
    # the plan's files: the scene file, the builder's graphics file, and the section names of the narration (the chapter kicker)
    held = _tokens(scenes(video)) | _tokens(end) | _tokens(_graphics_file(video)) | _tokens([r.get('sec') for r in lines(video)])
    per = {}
    for sc, i, pic, extra in pictures(video): per.setdefault(str(sc.get('scene')), []).append((f'{sc.get("scene")}.{i}', sc, pic, extra))
    fails, missing, ids = [], [], set()
    for sid, items in per.items():
        whole = set().union(*[_tokens(beats.get(k, {}).get('add')) for k, _, _, _ in items])
        for n, (key, sc, pic, extra) in enumerate(items):
            ids.add(key); b = beats.get(key)
            if b is None: missing.append(key); continue
            stem = pathlib.PurePosixPath(str(pic.get('file'))).stem
            shown = [str(o.get('img')) for o in b.get('add', []) if o.get('k') == 'bgm']
            if stem not in shown: fails.append(f'{key}: the built page shows {", ".join(dict.fromkeys(shown)) or "no picture"}, the plan says {stem}'); continue
            here = _tokens(b.get('add'))
            full = pic.get('layout') not in (None, 'photo'); text = (pic.get('text') or {}).get('words')
            want = _tokens(shown_text(pic, extra))
            if full and text and takeaway and not takeaway(str(sc.get('headline') or ''), pic):
                rest = _tokens(shown_text(dict(pic, text=None), extra))
                if (want - rest) - here: no_line.append(key)
                want = rest
            graphic = pic.get('graphic') if full else None
            terms = graphic.get('terms') if isinstance(graphic, dict) else None
            sp = splits.get(terms[0].get('big')) if terms else None
            if sp and any(o.get('k') == 'gsplit' for o in b.get('add', [])):
                # the builder draws this sum as one bar that splits (graphics.yaml "split"): the bar's total and part labels stand for the terms' "big"
                left = _tokens(shown_text(dict(pic, text=None, graphic=dict(graphic, terms=[dict(t, big='') for t in terms])), extra))
                gone = _tokens([t.get('big') for t in terms]) - left
                want = (want - gone) | _tokens([sp.get('total'), sp.get('total_label'), sp.get('parts')]); split_bars.append(key)
            credit = str(pic.get('credit') or ''); absent = _tokens(credit) - here
            if full and absent and credit.startswith('Photo: NASA'):
                if 'NASA' in str((rows.get(stem) or {}).get('credit_line') or ''): no_credit.append(key)
                else: fails.append(f'{key}: no on-screen credit on this full-frame graphic (blurred photo), so {stem} needs its NASA credit_line in visuals/sources.yaml for the description, and has none')
            elif credit == 'ILLUSTRATION' and absent: unlabelled.append(key)      # P32 (Albert, 28 Dec 2026): not on each picture; one line at the end says it for all
            else: want |= _tokens(credit)
            end_by = float(b.get('t0') or 0) + float(b.get('dur') or 0) - 0.1      # what was put up earlier counts only while it is still there when this picture ends
            lost = want - here - _tokens(str(sc.get('headline') or '')) - held_card(beats, items, n, end_by)
            if n == 0: lost |= _tokens(str(sc.get('headline') or '')) - whole
            if n == len(items) - 1:
                # on this picture, or put up earlier and still there when this one ends (in the film's tail every line leaves after the last word)
                stood = standing_source(beats, [k for k, _, _, _ in items[:-1]], end_by - (tail if key == last_key else 0))
                lost |= _tokens(str(sc.get('source_line') or '')) - here - stood
            if lost: fails.append(f'{key}: words of the plan that the built page does not show: {", ".join(sorted(lost)[:6])}')
    if unlabelled:
        last = max((b for _, bs, m in pages if m.get('mode') != 'hook' for b in bs), key=lambda b: float(b.get('t0') or 0), default={})
        if 'illustration' not in _tokens(end) | {t.rstrip('s') for t in _tokens(end)} or _tokens(end) - _tokens(last.get('add')):
            fails.append(f'{len(unlabelled)} made pictures carry no ILLUSTRATION credit and the last picture draws no line that says so (SCENES.yaml `end: line`; P32)')
        elif notes is not None: notes.append(f'{len(unlabelled)} made pictures without a label: the line at the end says it for all (P32)')
    if missing: fails.insert(0, f'{len(missing)} of {len(ids)} pictures of the plan are on no built page, e.g. {", ".join(missing[:5])}')
    for key, b in beats.items():
        alien = _tokens([drawn_texts(el) for el in b.get('add', [])]) - held
        if alien: fails.append(f'{key}: the built page draws words that no plan file holds: {", ".join(sorted(alien)[:6])}')
    if notes is not None:
        if no_line: notes.append(f"{len(no_line)} takeaway lines left out by the builder's takeaway() rule")
        if split_bars: notes.append(f'{len(split_bars)} sums drawn as one split bar (graphics.yaml split)')
        if no_credit: notes.append(f'{len(no_credit)} full-frame graphics with no on-screen NASA credit (blurred photo): their credit lines are in visuals/sources.yaml and belong in the package description')
    extra_ids = sorted(set(beats) - ids)
    if extra_ids: fails.append(f'{len(extra_ids)} pictures on the built page are not in the plan, e.g. {", ".join(extra_ids[:5])}')
    return fails, len(ids) - len(missing)


def built_beats(video, work=None):
    """-> {'scene.i': (start s on the video clock, [seconds its elements land], end s)} when the built pages hold every picture of the plan with its file, else None."""
    out = {}
    for _, beats, meta in built_pages(video, work):
        t0 = float(meta.get('T0', 0.0))
        for b in beats:
            a = t0 + float(b['t0'])
            out[str(b.get('id'))] = (a, [t0 + float(o['t0']) for o in b.get('add', []) if o.get('k') != 'src' and 't0' in o], a + float(b['dur']),
                                     [o.get('img') for o in b.get('add', []) if o.get('k') == 'bgm'])
    want = {f'{sc.get("scene")}.{i}': pathlib.PurePosixPath(str(p.get('file'))).stem for sc, i, p, _ in pictures(video)}
    return out if out and all(k in out and want[k] in out[k][3] for k in want) else None


def shown_text(pic, panel):
    """every word this picture puts over itself: the text tag and the panel's strings and figures."""
    out = [str((pic.get('text') or {}).get('words') or '')]
    full = pic.get('layout') not in (None, 'photo')

    def walk(x):
        if isinstance(x, str): out.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in NOT_DRAWN: walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x: walk(v)
    if panel: walk(panel)
    if full: walk(pic.get('graphic'))
    # as the screen shows it: character codes turned into their characters (&#215; is a times sign, not the number 215), markup dropped
    return [html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', s)) for s in out if s]


def events(video):
    """-> ([seconds at which something new is on screen], {chapter-opening seconds}, end): a new picture, or its text landing on a later word."""
    pics = pictures(video); arr = []; starts, end, _ = times(video, arr)
    if not starts or starts[0] is None: return [], set(), None
    sec = {r['p']: r.get('sec') for r in lines(video)}; ev, chap, last = set(), set(), None
    built = built_beats(video)
    if built: ev.update(round(t, 3) for b in built.values() for t in b[1])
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


def people(scene, pic):
    """The real people a picture shows or names: a painted portrait is of a real person; a name in the picture's words or its scene's headline that
    channel/imagery_targets.json "archive" "real_people" lists; and whatever the scene file itself says (picture "real_subjects")."""
    import imagery_plan as ip
    out = {str(x) for x in pic.get('real_subjects') or []}
    if str(pic.get('credit') or '').strip().upper().startswith('PAINTED PORTRAIT'): out.add('a real person (painted portrait)')
    words = f'{(pic.get("text") or {}).get("words") or ""} {scene.get("headline") or ""}'
    out |= {n for n in ip.targets()['archive'].get('real_people', []) if re.search(rf'\b{re.escape(n)}\b', words, re.I)}
    return out


def _yaml_of(path):
    """-> the file's mapping, {} when there is no file, None when it cannot be read."""
    import yaml
    if not path.is_file(): return {}
    try: d = yaml.safe_load(path.read_text())
    except (OSError, ValueError, yaml.YAMLError): return None
    return (d or {}) if isinstance(d, dict) or d is None else None      # an empty file says nothing; another shape cannot be read


def shown_records(video):
    """-> what the video's own files say about its pictures, read once for shown_names(): the picture notes, the sources rows, the portrait sheets and the
    small payer pictures. None when one of them cannot be read: then no name can be said to be only a name."""
    v = pathlib.Path(video) / 'visuals'
    notes, rows = _yaml_of(v / 'image_notes.yaml'), _yaml_of(v / 'sources.yaml')
    graphs = [_yaml_of(f) for f in sorted(v.glob('v5/*graphics.yaml'))]
    sheets = {f.stem: _yaml_of(f) for f in sorted(v.glob('refs/*.yaml'))}
    if any(d is None for d in [notes, rows, *graphs, *sheets.values()]): return None
    try:
        payers = {}
        for g in graphs: payers.update(g.get('payer_pictures') or {})
        pics = dict(notes.get('images') or {})
        if not all(isinstance(n, dict) for n in pics.values()): return None
        return dict(notes=pics, rows={str(r.get('id')): r for r in rows.get('items') or []}, sheets=sheets, payers=payers)
    except (AttributeError, TypeError, ValueError): return None


def shown_names(pic, records, names):
    """-> which of these people this picture SHOWS: a painted portrait (its credit or its note), or its note, file name, sources row, portrait sheet words or
    small payer picture is that person, or the scene file's own real_subjects says so. Every name when the video's files cannot be read."""
    if records is None or str(pic.get('credit') or '').strip().upper().startswith('PAINTED PORTRAIT'): return set(names)
    stem = pathlib.PurePosixPath(str(pic.get('file'))).stem
    note = records['notes'].get(stem) or {}; row = records['rows'].get(stem) or {}
    if note.get('portrait'): return set(names)
    flat = lambda t: ' '.join(str(t or '').split()).lower()
    said = flat(' '.join(str(x or '') for x in (note.get('note'), note.get('setting'), row.get('title'), row.get('looked'), stem)))
    graphic = pic.get('graphic') if isinstance(pic.get('graphic'), dict) else {}
    said += ' ' + flat(' '.join(str(records['payers'].get(p.get('name')) or '') for p in graphic.get('payers') or [] if p.get('state') != 'empty'))
    tagged = {str(x) for x in pic.get('real_subjects') or []}

    def shown(name):
        has = lambda text: re.search(rf'(?<![a-z]){re.escape(name.lower())}(?![a-z])', text)
        if name in tagged or has(said): return True
        return any((has(flat(s.get('name'))) or has(who.replace('_', ' ').lower())) and flat((s or {}).get('description')) and flat(s['description']) in said
                   for who, s in records['sheets'].items() if s)
    return {n for n in names if shown(n)}


def page_t0(video):
    """The second of the video where the body page's clock starts (the hook is its own page): from the built page's meta, else the hook sound's length."""
    for f, _, meta in built_pages(video):
        if f.name == 'page.html' and 'T0' in meta: return float(meta['T0'])
    wav = pathlib.Path(video) / 'voice/hook_mix.wav'
    if not wav.is_file(): return 0.0
    import wave
    with wave.open(str(wav)) as w: return w.getnframes() / w.getframerate()


def plan(video):
    import imagery_plan as ip
    v = pathlib.Path(video); pics = pictures(v); starts, end, notes = times(v); tags = ip.scene_tags(v)
    sec = {r['p']: r.get('sec') for r in lines(v)}; steps, layouts, j_of = [], [], {}
    records = shown_records(v); listed = set(ip.targets()['archive'].get('real_people', [])); shown = {}      # chapter -> the people some picture of it shows
    for sc, i, pic, _ in pics: shown.setdefault(sec.get(sc.get('paragraph')) or sc.get('paragraph'), set()).update(shown_names(pic, records, listed))
    for n, (sc, i, pic, panel) in enumerate(pics):
        p = sc.get('paragraph'); j = j_of.get(p, 0); j_of[p] = j + 1
        t0 = starts[n]; dur = None if t0 is None else round((starts[n + 1] if n + 1 < len(pics) else end) - t0, 3)
        t0 = None if t0 is None else round(t0, 3)
        name = pathlib.PurePosixPath(str(pic.get('file'))).stem; text = pic.get('text') or {}
        lay, style = PANEL.get(((panel or {}).get('panel') or {}).get('mode'), (None, None))
        if pic.get('layout') not in (None, 'photo'): lay, style = FULL.get('chart' if pic.get('ledger') == 'ranked' else pic.get('layout'), (f'?{pic.get("layout")}', None))
        if not lay: lay = 'quote' if text.get('type') == 'quote' else 'chart' if text.get('type') == 'small chart' and ' / ' in str(text.get('words')) else 'full-bleed photo'
        number = any(re.search(r'\d', s) for s in shown_text(pic, panel))
        steps.append({'p': p, 'j': j, 't0': t0, 'dur': dur, 'chapter': sec.get(p), 'images': [name], 'motion': 'camera', 'static_ok': False,
                      'real_subjects': sorted(({(tags.get(name) or {}).get('real_subject')} - {None}) | people(sc, pic)),
                      'named_only': sorted((people(sc, pic) & listed) - shown[sec.get(p) or p] - {(tags.get(name) or {}).get('real_subject')}), 'layout': lay, 'number': number,
                      'number_style': (text.get('number_style') or pic.get('number_style') or style) if number else None, 'white_card': False, 'unknown_overlays': []})
        layouts.append({'p': p, 't0': t0, 'dur': dur, 'type': lay})
    return {'steps': steps, 'layouts': layouts, 'source': FILE, 'notes': notes, 'page_t0': page_t0(v)}
