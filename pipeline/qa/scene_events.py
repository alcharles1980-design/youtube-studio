#!/usr/bin/env python3
# Also enforces PILOT_LESSONS 112 (subject scenes are events; neutral = subjectless) and PILOT_LESSONS 114 (no scene before its year; no plan shown as done).
"""SCENE-EVENTS: an event scene appears only where the words name that event (PILOT_LESSONS 111; fact review r35, 20 Dec 2026).

  python3 pipeline/qa/scene_events.py content/<folder> [--quiet]

PL111: a scene is content. In SpaceX v3 the scene-variant pool put the Falcon 1 wreck behind "both came good" and behind Starship, implying a crash no source supports.
A video declares what each scene shows, in visuals/scenes.py:
    SCENE_TAGS = {'sea_debris_dark_v2': {'kind': 'event', 'event': 'Falcon 1 wreck', 'words': ['falcon 1', 'failure', 'failed']},
                  'desk_scene': {'kind': 'neutral'}, ...}
The check walks visuals/spec.py (entry i = script paragraph i + HOOK_PARAGRAPHS). A step shows a scene through: the entry's bg (a scene name, or ch_<id>_<n>), a bg/<scene>.jpg
picture, or a cover bg/cv_<id>_<n>.jpg (chart or panel), whose scene is scenes.scene_for(id) at that picture's stage and variant (SCENE_MAP, or the neutral pool).
  FAIL  a scene tagged 'event' is shown in a paragraph whose spoken words (script.md, same paragraph) hold none of the tag's words
  WARN  a scene shown but absent from SCENE_TAGS (video has SCENE_TAGS)
  FAIL  an r17 video (contract_check.r17_video) with no SCENE_TAGS at all (the scenes it uses that look like events by name are listed)
PL114 (SpaceX v3 fact review r41): scenes also carry 'from' (first year the subject exists) and 'state' ('done'|'plan'); scenes.py holds PARA_YEARS = {paragraph_index: year}.
  FAIL  a scene with 'from' shown in a paragraph whose PARA_YEARS year is earlier (anachronism)
  FAIL  a 'done' scene shown in a paragraph whose spoken words hold a PLAN_WORDS entry (a plan shown as done)
  WARN  r17 video: an event scene with no 'from'      FAIL  r17 video with SCENE_TAGS but no PARA_YEARS
A film filmed from visuals/SCENES.yaml (run_scene, 30 Dec 2026): every picture there carries "event: none", or
    event: {name: 'Falcon 1 wreck', words: ['falcon 1', 'failed'], from: 2008, state: done}      (from, state optional; with from, the picture's scene carries "year:")
judged by the same three rules against the spoken words of the scene's paragraph in script.md. A picture with no "event" field was not measured: never a pass.
Limits: it reads names, not pixels; the tag is the art-director's judgement of the picture; words are matched as whole words, case-insensitive."""
import pathlib, re, runpy, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
EVENT_NAMES = re.compile(r'debris|wreck|crash|explo|fire|flame|launch|liftoff|lift_off|landing|landed|catch|separat|atoll|falcon|rocket|booster|starship|dragon|capsule|pad_|_pad|sea_|burn|storm|fail', re.I)
# PILOT_LESSONS 114: words that mean the spoken paragraph describes a plan, not a finished thing (whole-word match, case-insensitive).
PLAN_WORDS = ['plan', 'planned', 'will', 'target', 'targeted', 'aims', 'expects', 'intends', 'proposed', 'order', 'ordered', 'unable to reach agreement', 'has not']
BG_IMG = re.compile(r'bg/(\w+?)\.jpg')
CV_IMG = re.compile(r'^cv_(\w+?)_(\d+)$')

def _r17(v):
    try:
        import contract_check; return contract_check.r17_video(v)
    except Exception:
        m = re.match(r'(\d{4}-\d{2}-\d{2})-', pathlib.Path(v).name); return bool(m) and m.group(1) >= '2026-12-20'

def stage_counts(v):
    """-> {id: number of stages} from charts.py's CH and panels.py's add(..., stages)."""
    out = {}
    try:
        import card_sources
        for n, p in card_sources.panels(v).items():
            st = p['spec'].get('stages'); out[n] = len(st) if isinstance(st, list) and st else None
    except Exception: pass
    f = pathlib.Path(v) / 'visuals/charts.py'
    if f.exists():
        for m in re.finditer(r"(\w+)\s*=\s*\((\w+),\s*(\d+)\)", f.read_text()): out[m.group(1)] = int(m.group(3))
    return out

def scene_of(ns, ids, name, idx, K):
    """The scene a cover picture cv_<name>_<idx> sits on. ns = scenes.py namespace (or {})."""
    sf, smap = ns.get('scene_for'), ns.get('SCENE_MAP') or {}
    if sf and ns.get('STAGE') is not None and ns.get('VAR') is not None and K:
        ns['STAGE'][0], ns['VAR'][0] = idx % K, idx // K
        try: return sf(name)
        except Exception: pass
        finally: ns['STAGE'][0] = ns['VAR'][0] = 0
    return smap.get(name)

def shown(v, S, hook, ns):
    """-> [(paragraph, step, scene, how)] every scene each step shows."""
    K = stage_counts(v); out = []
    for i, e in enumerate(S):
        p = i + hook; steps = e.get('steps') or [[]]
        bgs = []
        bg = str(e.get('bg', ''))
        m = re.match(r'ch_(\w+)_(\d+)$', bg)
        if m: bgs.append((scene_of(ns, K, m.group(1), int(m.group(2)), K.get(m.group(1))), 'bg ' + bg))
        elif bg and bg != 'paper': bgs.append((bg, 'bg'))
        for j, st in enumerate(steps):
            seen = list(bgs)
            for o in st:
                if not isinstance(o, dict): continue
                for im in BG_IMG.findall(str(o.get('big', ''))):
                    c = CV_IMG.match(im)
                    if c: seen.append((scene_of(ns, K, c.group(1), int(c.group(2)), K.get(c.group(1))), im))
                    else: seen.append((im, im))
            for sc, how in seen:
                if sc: out.append((p, j, sc, how))
    return out

def run(video, quiet=False):
    """-> (fails, lines). No spec.py: ([], [])."""
    from safety_check import read_script
    v = pathlib.Path(video); sf = v / 'visuals/spec.py'
    if not sf.exists(): return [], []
    spec = runpy.run_path(str(sf)); S, hook = spec.get('SPEC', []), spec.get('HOOK_PARAGRAPHS', 0)
    scf = v / 'visuals/scenes.py'; ns = {}
    if scf.exists():
        try: ns = runpy.run_path(str(scf))
        except Exception as e: return [f'SCENE-EVENTS: visuals/scenes.py does not load ({type(e).__name__}: {str(e)[:80]})'], ['FAIL SCENE-EVENTS: scenes.py does not load']
    tags = ns.get('SCENE_TAGS'); spoken = read_script(v / 'script.md')[0]
    uses = shown(v, S, hook, ns); fails, warns = [], []
    used = sorted({u[2] for u in uses})
    if not tags:
        if _r17(v):
            fails.append(f'no SCENE_TAGS in visuals/scenes.py (PILOT_LESSONS 111): tag each of the {len(used)} scenes in use as neutral or event. Look like events by name: ' + (', '.join(s for s in used if EVENT_NAMES.search(s)) or 'none'))
        else: warns.append('no SCENE_TAGS (not an r17 video: not judged)')
    else:
        norm = lambda t: ' ' + re.sub(r'[^a-z0-9]+', ' ', t.lower()) + ' '
        untagged = sorted(s for s in used if s not in tags)
        for s in untagged: warns.append(f'scene "{s}" has no entry in SCENE_TAGS')
        for p, j, sc, how in uses:
            t = tags.get(sc) or {}
            if t.get('kind') != 'event': continue
            text = norm(spoken[p][2]) if p < len(spoken) else ''
            words = [w for w in t.get('words') or [] if norm(w).strip() and norm(w) in text]
            if not words: fails.append(f'paragraph {p} step {j}: event scene "{sc}" ({t.get("event", "?")}) shown ({how}) but the spoken words name none of {t.get("words")}: "{(spoken[p][2] if p < len(spoken) else "")[:70]}"')
    if tags:
        py = ns.get('PARA_YEARS')
        if not py and _r17(v): fails.append('SCENE_TAGS but no PARA_YEARS in visuals/scenes.py (PILOT_LESSONS 114): give every paragraph its year')
        py = py or {}
        if _r17(v):
            for s_ in used:
                t = tags.get(s_) or {}
                if t.get('kind') == 'event' and not t.get('from'): warns.append(f'subject scene "{s_}" has no "from" year (PILOT_LESSONS 114)')
        for p, j, sc, how in uses:
            t = tags.get(sc) or {}; text = norm(spoken[p][2]) if p < len(spoken) else ''
            fr, yr = t.get('from'), py.get(p)
            if fr is not None and yr is not None and yr < fr:
                fails.append(f'paragraph {p} step {j}: scene "{sc}" shown ({how}) is from {fr} but the paragraph is {yr} (anachronism, PILOT_LESSONS 114)')
            if t.get('state') == 'done':
                hit = [w for w in PLAN_WORDS if norm(w) in text]
                if hit: fails.append(f'paragraph {p} step {j}: "done" scene "{sc}" shown ({how}) but the spoken words describe a plan ({", ".join(hit)}): "{(spoken[p][2] if p < len(spoken) else "")[:70]}"')
    uniq = list(dict.fromkeys(fails))
    lines = ['FAIL SCENE-EVENTS ' + f for f in uniq] + ([] if quiet else ['WARN SCENE-EVENTS ' + w for w in sorted(set(warns))])
    lines.append(f'SCENE-EVENTS: {"FAIL" if uniq else "PASS"}: {len(used)} scenes in use, {len(uniq)} problems (PILOT_LESSONS 111, 114)')
    return uniq, lines

def run_scene(video):
    """-> (pictures not measured, pictures in all, fails, PASS line). Raises when the plan or the script cannot be read."""
    from safety_check import read_script
    import scene_plan
    v = pathlib.Path(video); spoken = read_script(v / 'script.md')[0]
    norm = lambda t: ' ' + re.sub(r'[^a-z0-9]+', ' ', str(t).lower()) + ' '
    missing = events = total = 0; fails = []
    for sc, i, pic, _ in scene_plan.pictures(v):
        total += 1; e = pic.get('event'); at = f'{sc.get("scene")} picture {i}'
        if e == 'none': continue
        if not (isinstance(e, dict) and str(e.get('name') or '').strip() and isinstance(e.get('words'), list) and e['words']): missing += 1; continue
        events += 1; p = sc.get('paragraph')
        if not (isinstance(p, int) and 0 <= p < len(spoken)): fails.append(f'{at}: its scene names no paragraph of the script'); continue
        text = norm(spoken[p][2])
        if not any(norm(w).strip() and norm(w) in text for w in e['words']):
            fails.append(f'{at} shows "{e["name"]}" but paragraph {p} names none of {e["words"]}')
        if e.get('from') is not None:
            if not (isinstance(sc.get('year'), int) and isinstance(e['from'], int)): fails.append(f'{at} has "from" but its scene has no "year" (whole numbers), so its year cannot be judged')
            elif sc['year'] < e['from']: fails.append(f'{at}: "{e["name"]}" is from {e["from"]} but the scene is {sc["year"]} (anachronism, PILOT_LESSONS 114)')
        hit = [w for w in PLAN_WORDS if norm(w) in text] if e.get('state') == 'done' else []
        if hit: fails.append(f'{at}: "{e["name"]}" is shown as done but paragraph {p} describes a plan ({", ".join(hit)})')
    if not total: raise ValueError('the plan holds no picture')
    return missing, total, fails, f'SCENE-EVENTS: {events} event picture(s) sit on words that name them, {total - events} marked as showing no event'


def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    if (pathlib.Path(pos[0]) / 'visuals/SCENES.yaml').exists():
        missing, total, fails, info = run_scene(pos[0])
        print('\n'.join(['FAIL SCENE-EVENTS ' + f for f in fails] + ([f'FAIL SCENE-EVENTS: {missing} of {total} pictures have no "event" field (not measured)'] if missing else []) + ([info] if not (fails or missing) else [])))
        sys.exit(1 if fails or missing else 0)
    fails, lines = run(pos[0], '--quiet' in a); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
