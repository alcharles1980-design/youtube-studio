#!/usr/bin/env python3
"""R18 shared helpers (Albert, 20 Dec 2026): the targets, the scope test and the video's imagery plan. Every R18 check in pipeline/qa reads these.

  targets()           channel/imagery_targets.json (the ONE place every R18 number lives)
  r18_video(v)        True when R18 is STRICT (FAIL) for this video: folder date >= scope.strict_from, or listed in scope.opt_in_videos (SpaceX after v3), or the video
                      opts in (the line 'R18: strict' in status.md, or {"r18": "strict"} in visuals/imagery.json). Everything else is advisory (WARN).
  plan(v)             {'steps': [...], 'layouts': [...], 'source': ..., 'notes': [...]} the picture plan in ONE shape:
        steps    [{'p': paragraph, 'j': step, 't0': s or None, 'dur': s or None, 'chapter': 'Chapter 1: ...', 'images': [names], 'motion': kind, 'static_ok': bool, 'real_subjects': [..]}]
        layouts  [{'p': paragraph, 't0': s or None, 'dur': s or None, 'type': a name from layout.named_types}]
    A video with visuals/SCENES.yaml is read from that file (pipeline/qa/scene_plan.py). Else read from visuals/imagery_plan.json when the video has one (the new GPU image pipeline writes it: STUB until that exists), else DERIVED from visuals/spec.py,
    visuals/scenes.py and voice/sentences.json (the SpaceX way). Nothing is imported from outside the video except the existing qa tools.
  run_cli(name, run)  the shared command line of a check: `python3 pipeline/qa/<name>.py content/<folder> [--quiet]`; prints lines, exit 1 on a FAIL when R18 is strict.
A check's `run(video, ...)` returns (fails, warns, info): lists of messages and one summary string."""
import html, json, pathlib, re, runpy, sys

HERE = pathlib.Path(__file__).resolve().parent
PARA_RANGE = None      # (first, last) script paragraph: `--paras 45-53` judges only those paragraphs (a trial chapter)
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
TARGETS_FILE = ROOT / 'channel/imagery_targets.json'


def targets(): return json.loads(TARGETS_FILE.read_text())


def load_yaml(path):
    import yaml
    p = pathlib.Path(path)
    return yaml.safe_load(p.read_text()) if p.exists() else None


def r18_video(v):
    """R18 strict, or R19 strict (R19 builds on R18, 20 Dec 2026: a video under R19 is also under R18)."""
    return _r18_own(v) or r19_video(v)


def _r18_own(v):
    v = pathlib.Path(v); t = targets()['scope']
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', v.name)
    if m and m.group(1) >= t['strict_from']: return True
    if v.name in t.get('opt_in_videos', []): return True
    st = v / 'status.md'
    if st.exists() and re.search(r'^\s*R18:\s*strict\b', st.read_text(), re.M | re.I): return True
    im = v / 'visuals/imagery.json'
    if im.exists():
        try: return str(json.loads(im.read_text()).get('r18', '')).lower() == 'strict'
        except ValueError: return False
    return False


def r19_video(v):
    """True when R19 (visibly different pictures, about twice as many; channel/RULES.md R19, Albert 20 Dec 2026 21:42 ET) is STRICT for this video: folder dated r19.scope.strict_from (2026-12-21) or later;
    a folder named in r19.scope.r19_from_version whose visuals/imagery.json "version" is that version or later (SpaceX: v5; v4 is NOT strict); or an opt-in ('R19: strict' in status.md, or {"r19": "strict"} in
    visuals/imagery.json). Every other video: WARN only."""
    v = pathlib.Path(v); t = targets().get('r19', {}).get('scope', {})
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', v.name)
    if m and t.get('strict_from') and m.group(1) >= t['strict_from']: return True
    st = v / 'status.md'
    if st.exists() and re.search(r'^\s*R19:\s*strict\b', st.read_text(), re.M | re.I): return True
    im = v / 'visuals/imagery.json'; d = {}
    if im.exists():
        try: d = json.loads(im.read_text())
        except (OSError, ValueError): d = None
        if not isinstance(d, dict):      # it cannot say the video is older than the version R19 starts at (27 Dec 2026): strict for such a video, never advisory by accident
            if v.name in (t.get('r19_from_version') or {}): return True
            d = {}
    if str(d.get('r19', '')).lower() == 'strict': return True
    need = (t.get('r19_from_version') or {}).get(v.name)
    if need:
        num = lambda x: int(re.sub(r'\D', '', str(x)) or 0)
        return num(d.get('version', 0)) >= num(need)
    return False


def lines_of(fails, warns, info):
    return [f'FAIL {m}' for m in fails] + [f'WARN {m}' for m in warns] + [info]


def run_cli(name, run, argv=None, rule='R18', strict_fn=None, extra=None):
    """extra(args, video) -> kwargs for run() (a check's own options); rule/strict_fn name the rule whose scope decides FAIL or WARN (R19 checks pass 'R19', r19_video)."""
    global PARA_RANGE
    a = sys.argv[1:] if argv is None else argv
    if '--paras' in a:
        r = a[a.index('--paras') + 1].split('-'); PARA_RANGE = (int(r[0]), int(r[-1])); a = [x for x in a if x != '--paras' and x != a[a.index('--paras') + 1]]
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) < 1: sys.exit(f'usage: python3 pipeline/qa/{name}.py content/<folder> [--quiet]')
    v = pathlib.Path(pos[0]); strict = (strict_fn or r18_video)(v)
    fails, warns, info = run(v, **(extra(a, v) if extra else {}))
    if not strict: warns = [f'(advisory, {rule} is not strict for this video) {m}' for m in fails] + warns; fails = []
    for l in lines_of(fails, warns, info):
        if '--quiet' not in a or l.startswith(('FAIL', 'WARN')): print(l)
    print(f'{name.upper()}: {"FAIL" if fails else "PASS"} ({len(fails)} FAIL, {len(warns)} WARN; {rule} {"strict" if strict else "advisory"})')
    return 1 if fails else 0


# ---------------------------------------------------------------- the plan
def tag_of(v, scene):
    return scene_tags(v).get(scene) or {}


def scene_tags(v):
    """-> {scene: tag dict} from visuals/scenes.py SCENE_TAGS, else visuals/scene_tags.json, else {}."""
    v = pathlib.Path(v); f = v / 'visuals/scenes.py'
    if f.exists():
        try:
            tags = runpy.run_path(str(f)).get('SCENE_TAGS')
            if tags: return dict(tags)
        except Exception: pass
    j = v / 'visuals/scene_tags.json'
    return json.loads(j.read_text()) if j.exists() else {}


def alias_layout(name, t=None):
    t = (t or targets())['layout']
    if name in t['named_types']: return name
    return t['aliases'].get(name) or t['aliases'].get(name.split('+')[0]) or None


def plan(v):
    pl = _plan(v)
    if PARA_RANGE:
        lo, hi = PARA_RANGE; keep = lambda r: r.get('p') is not None and lo <= r['p'] <= hi
        pl = dict(pl, steps=[x for x in pl['steps'] if keep(x)], layouts=[x for x in pl['layouts'] if keep(x)])
    return pl


def _plan(v):
    v = pathlib.Path(v)
    import scene_plan
    if scene_plan.has(v): return scene_plan.plan(v)      # the film is built from the scene file: it wins over spec.py and imagery_plan.json
    f = v / 'visuals/imagery_plan.json'
    if f.exists():
        d = json.loads(f.read_text()); steps = d.get('steps', [])
        layouts = d.get('layouts') or [{'p': s.get('p'), 't0': s.get('t0'), 'dur': s.get('dur'), 'type': s['layout']} for s in steps if s.get('layout')]
        return {'steps': steps, 'layouts': layouts, 'source': 'visuals/imagery_plan.json', 'notes': []}
    if (v / 'visuals/spec.py').exists(): return derive(v)
    return {'steps': [], 'layouts': [], 'source': None, 'notes': ['no visuals/imagery_plan.json and no visuals/spec.py']}


def derive(v):
    """The plan of a spec.py video (the SpaceX way): scenes shown by scene_events.shown, timings from voice/sentences.json, layouts from variety_check, motion from the camera tuple."""
    import variety_check, scene_events
    v = pathlib.Path(v); notes = []
    m = runpy.run_path(str(v / 'visuals/spec.py')); spec = m.get('SPEC') or m.get('S') or []; hook = m.get('HOOK_PARAGRAPHS', 0)
    scf = v / 'visuals/scenes.py'; ns = runpy.run_path(str(scf)) if scf.exists() else {}
    tags = ns.get('SCENE_TAGS') or {}
    rows = {}
    sj = v / 'voice/sentences.json'
    if sj.exists():
        for r in json.loads(sj.read_text()):
            if 't0' in r and 'dur' in r: rows[(r['p'], r['s'])] = r
    else: notes.append('no voice/sentences.json: times are unknown, so the gap and screen-time checks are skipped')
    bgd = v / 'visuals/backgrounds'
    scenes = {p.stem for p in bgd.glob('*.jpg') if not p.stem.startswith(('ch_', 'cv_'))} if bgd.exists() else set()
    kinds = variety_check.panel_kinds(v)
    try: shown = scene_events.shown(v, spec, hook, ns)
    except Exception as e: shown = []; notes.append(f'scene_events.shown failed ({type(e).__name__}: {str(e)[:80]})')
    by = {}
    for p, j, sc, how in shown: by.setdefault((p, j), []).append(sc)
    prefixes = tuple(targets()['motion']['exempt_background_prefixes'])
    steps, layouts = [], []
    cur_bg = None; carried = {}; v5 = v5_of(v)[0]
    for i, e in enumerate(spec):
        p = i + hook; sts = e.get('steps') or [[]]
        if e.get('v4'):
            # v5: a passage starts on its OWN background (the engine draws `bg` until the first bgm), not on the picture the passage before ended on
            cur_bg = v4_entry(e, p, sts, rows, tags, steps, layouts, str(e.get('bg') or '') or None if v5 else cur_bg, carried, v5); continue
        mot = variety_check.motion(e.get('cam')); bg = str(e.get('bg', ''))
        exempt = bg.startswith(prefixes) or (mot == 'static' and any(isinstance(o, dict) and o.get('k') == 'card' and re.search(r'\d', str(o.get('big', '') or o.get('t', ''))) for st in sts for o in st))
        moving_els = sum(1 for st in sts if st) >= 2
        kind = 'camera' if mot != 'static' else ('elements' if moving_els else 'static')
        for j, st in enumerate(sts):
            r = rows.get((p, j)); ims = list(dict.fromkeys(by.get((p, j), [])))
            subj = sorted({(tags.get(s) or {}).get('real_subject') for s in ims} - {None})
            steps.append({'p': p, 'j': j, 't0': r['t0'] if r else None, 'dur': r['dur'] if r else None, 'chapter': (r or rows.get((p, 0)) or {}).get('sec'), 'images': ims,
                          'motion': kind, 'static_ok': bool(exempt), 'real_subjects': subj, **number_of([o for o in st if isinstance(o, dict)], carried)})
        lay = variety_check.layout(e, kinds, scenes); first = rows.get((p, 0)); tot = sum(rows[(p, j)]['dur'] for j in range(len(sts)) if (p, j) in rows)
        layouts.append({'p': p, 't0': first['t0'] if first else None, 'dur': tot if first else None, 'type': alias_layout(lay) or f'?{lay}'})
    return {'steps': steps, 'layouts': layouts, 'source': 'derived from visuals/spec.py', 'notes': notes}


LAYOUT_OF = [('map', 'map'), ('wall', 'photo-wall'), ('split', 'split-screen'), ('docz', 'document-zoom'), ('tl', 'timeline'), ('chart2', 'chart'), ('quote', 'quote'), ('card', 'card')]


# EVERY overlay kind the engine draws (pipeline/render/engine/page_tmpl.html) and the fields it PRINTS for the viewer ('*' = each element). This is the ONE list the v5 number
# check reads; a kind that is not here fails that check by name (tests/test_v5_pictures.py holds it against the template). Source and credit lines are deliberately not
# numbers: the `src` overlay, a small `note`, quote.s (who said it), docz.src, float.src, formula.src and paper.journal. A field that only places or sizes (x, r, max) is not printed.
_RULER = ('label', 'mid', 'good', 'bad')
SHOWN = {'clear': (), 'bgm': (), 'face': (), 'src': (), 'note': ('t',), 'card': ('kick', 'big'), 'stamp': ('t',), 'kin': ('t',), 'tag': ('a', 'v'), 'quote': ('q',), 'name': ('n', 'r'),
         'chap': ('n', 't'), 'jar': ('a', 'b'), 'split2': ('a', 'b'), 'blocks': ('items',), 'formula': ('a', 'b'), 'paper': ('title', 'authors'), 'endcard': ('next',), 'scale': ('l', 'r'),
         'ruler': _RULER, 'rulerv': _RULER + ('v',), 'years': ('label',), 'timeline': ('title', 'items'), 'tl': ('title', 'items'), 'wall': ('t',), 'map': ('pins.*.l',),
         'docz': ('title', 'hl'), 'split': ('a.big', 'a.cap', 'b.big', 'b.cap'), 'pie': ('title', 'big', 'a', 'b', 'rest', 'pct'), 'bars': ('title', 'items.*.0', 'items.*.1'),
         'float': ('title', 'note', 'items.*.0', 'items.*.2'), 'chart2': ('title', 'note', 'a', 'b', 'pct', 'items.*.0', 'items.*.2')}
WHITE_CARDS = ('card', 'chap', 'split2', 'blocks', 'jar', 'formula')      # the kinds the engine draws as a white `.card` box
CARRIED = {'ruler': 'ruler', 'rulerv': 'ruler', 'years': 'years', 'timeline': 'timeline', 'float': 'float', 'formula': 'formula', 'paper': 'paper', 'endcard': 'endcard'}      # as build.py: a later step may leave the data out


def _at(x, path):
    if not path: return [x]
    head, rest = path[0], path[1:]
    if head == '*': return [v for e in (x if isinstance(x, (list, tuple)) else []) for v in _at(e, rest)]
    if isinstance(x, dict): return _at(x[head], rest) if head in x else []
    return _at(x[int(head)], rest) if isinstance(x, (list, tuple)) and head.isdigit() and int(head) < len(x) else []


def _printed(v):
    """the text a value puts on screen (markup dropped), as a list of strings"""
    if isinstance(v, str): return [html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', v))]
    if isinstance(v, (dict, list, tuple)): return [w for x in (v.values() if isinstance(v, dict) else v) for w in _printed(x)]
    return [str(v)] if isinstance(v, (int, float)) and not isinstance(v, bool) else []


def number_of(objs, last=None):
    """what the v5 checks (shot_kind.py) read from a spec step's overlays: is a number SHOWN (a digit in a printed field; numbers spelled out are not seen), in which
    number_style (the overlay names it), is there a white card, and which overlay kinds are not known. last: the data carried forward from earlier steps (kept up to date)."""
    last = {} if last is None else last; number = white = False; style = None; unknown = []
    for o in objs:
        k = o.get('k'); style = style or o.get('number_style') or None
        if k not in SHOWN: unknown.append(str(k)); continue
        if k in CARRIED:
            o = {**last.get(CARRIED[k], {}), **o}
            if k != 'rulerv': last[CARRIED[k]] = o
        white = white or k in WHITE_CARDS
        if k == 'note' and not o.get('big'): continue
        number = number or any(re.search(r'\d', w) for f in SHOWN[k] for x in _at(o, f.split('.')) for w in _printed(x))
    return {'number': bool(number or style), 'number_style': style, 'white_card': white, 'unknown_overlays': unknown}


def version_kind(text):
    """a video's visuals/imagery.json "version" -> 'v5' (v5 or later, written v5 or v5.1), 'old', or 'unknown' (it looks like 5 or later and is not written that way)."""
    s = str('' if text is None else text).strip().lower()
    m = re.fullmatch(r'v?(\d+)(\.\d+)?', s)
    if m: return 'v5' if int(m.group(1)) >= 5 else 'old'
    first = re.search(r'\d+', s)
    return 'unknown' if 'v5' in s or first and int(first.group()) >= 5 else 'old'


def v5_of(video):
    """-> (False, None) for an older video; (True, None) at v5 or later; (True, why) when the file cannot be read or its version is not in a known form: neither can say it is older."""
    f = pathlib.Path(video) / 'visuals/imagery.json'
    if not f.exists(): return False, None
    try: ver = json.loads(f.read_text()).get('version')
    except (OSError, ValueError, AttributeError, RecursionError) as e: return True, f'v5: visuals/imagery.json cannot be read ({type(e).__name__}), so nothing says which rules the pictures are under'
    kind = version_kind(ver)
    if kind == 'unknown': return True, f'v5: visuals/imagery.json version {str(ver)[:30]!r} is not a known form (write v5 or v5.1)'
    return kind == 'v5', None


def v4_entry(e, p, sts, rows, tags, steps, layouts, cur_bg, carried=None, v5=False):
    """An entry written the R18 way (visuals/trial_ch6.py style: bgm pictures and the new layout overlays). Plan steps: one per picture change (a sentence is cut at the fractions where a new
    picture lands, so the 6 s rule sees real changes); each shows its pictures (bgm, split, wall, map; the picture carried over when it has none); motion = every bgm / map is a parallax or camera move.
    Layout: one segment per sentence, named by the overlays that sentence adds (any timing), else a full-bleed photo."""
    for j, st in enumerate(sts):
        r = rows.get((p, j)); t0 = r['t0'] if r else None; dur = r['dur'] if r else None
        objs = [o for o in st if isinstance(o, dict)]
        kinds = {o.get('k') for o in objs if o.get('k') not in ('clear', 'bgm', 'src', 'note', 'kin', 'tag', 'stamp', 'chap', 'face', 'name')}
        pics = lambda o: ([o['img']] if o.get('k') in ('bgm', 'map') else [o['a']['img'], o['b']['img']] if o.get('k') == 'split' else list(o['imgs']) if o.get('k') == 'wall' else re.findall(r'bg/([\w\-]+)\.jpg', json.dumps(o)) if v5 else [])      # v5: a picture inside an overlay's markup (the end card) is shown too
        # a numeric hold (R18c): a chart, timeline, figure card or split with numbers on it stays up for the number-hold rule (pace_targets number_hold_min_s), so its window is exempt from the still-region pass
        numeric = any(o.get('k') in ('chart2', 'tl', 'card', 'split', 'tag', 'stamp') and re.search(r'\d', json.dumps({k: v for k, v in o.items() if k not in ('k', 'frac', 'x', 'y')})) for o in objs)
        cuts = sorted({round(o.get('frac') or 0.0, 3) for o in objs if pics(o)} | {0.0})
        shows = number_of(objs, carried)
        for ci, f in enumerate(cuts):
            ims = [x for o in objs if round(o.get('frac') or 0.0, 3) == f for x in pics(o)]
            for o in objs:
                if o.get('k') == 'bgm' and round(o.get('frac') or 0.0, 3) == f: cur_bg = o['img']
            if not ims and cur_bg: ims = [cur_bg]
            nxt = cuts[ci + 1] if ci + 1 < len(cuts) else 1.0
            subj = sorted({(tags.get(x) or {}).get('real_subject') for x in ims} - {None})
            steps.append({'p': p, 'j': j, 't0': None if t0 is None else round(t0 + f * dur, 3), 'dur': None if dur is None else round((nxt - f) * dur, 3), 'chapter': (r or rows.get((p, 0)) or {}).get('sec'),
                          'images': list(dict.fromkeys(ims)), 'motion': 'parallax', 'static_ok': bool(numeric), 'real_subjects': subj, **shows})
        lay = next((name for k, name in LAYOUT_OF if k in kinds), 'full-bleed photo')
        layouts.append({'p': p, 't0': t0, 'dur': dur, 'type': lay})
    return cur_bg


def narration_end(steps):
    ends = [s['t0'] + s['dur'] for s in steps if s.get('t0') is not None and s.get('dur') is not None]
    return max(ends) if ends else None


# ---------------------------------------------------------------- R19 helpers (20 Dec 2026)
IMAGE_EXT = ('.jpg', '.jpeg', '.png', '.webp')
IMAGE_DIRS = ('visuals/backgrounds', 'visuals/images', 'visuals/pictures', 'visuals/archive')


def image_path(v, name):
    """The picture file of a plan image name (visuals/backgrounds|images|pictures/<name>.jpg|png|webp), or None when it is not on this disk (media lives on Hugging Face)."""
    v = pathlib.Path(v)
    for d in IMAGE_DIRS:
        for ext in ('',) + IMAGE_EXT:
            f = v / d / (name + ext)
            if f.is_file(): return f
    return None


def picture_list(steps, exempt=None):
    """Every distinct picture of the plan once, in order of first use: [{'name', 'p', 'j', 't0', 'dur', 'chapter', 'order'}]. The plain 'paper' page (R18a exempt_images) is left out."""
    exempt = set(targets()['unique']['exempt_images'] if exempt is None else exempt); seen = {}; order = 0
    for s in sorted(steps, key=lambda s: (s['t0'] if s.get('t0') is not None else 1e9, s.get('p', 0), s.get('j', 0))):
        for im in s.get('images', []):
            if im in exempt or im in seen: continue
            seen[im] = {'name': im, 'p': s.get('p'), 'j': s.get('j'), 't0': s.get('t0'), 'dur': s.get('dur'), 'chapter': s.get('chapter'), 'order': order}; order += 1
    return list(seen.values())


def when(pic):
    return f'{pic["t0"]:.1f} s' if pic.get('t0') is not None else f'picture {pic["order"] + 1}'
