#!/usr/bin/env python3
"""VARIETY: does the picture plan repeat one layout or one camera move so often that it becomes a pattern? (R17; PILOT_LESSONS 109, 110 and 113; Albert, 20 Dec 2026)

  python3 pipeline/qa/variety_check.py content/<folder> [--quiet]

Reads visuals/spec.py (its SPEC list; one entry per script paragraph after the hook) and, to name the panel templates, visuals/panels.py (the
`add('name', 'kind', ...)` lines, read as text; nothing is imported from the video). Every ENTRY (one picture plan, one paragraph) gets
  LAYOUT  what carries the picture, first match wins:
            panel:<kind>     a cover (cv_<name>_<stage> image) that panels.py defines: cols, rows, doc, flow, table ...
            chart            any other cover (a drawn chart or plate), or a ch_ background
            scene+<o>        a drawn or photo-style background in visuals/backgrounds (not ch_/cv_) with overlays; <o> = the main overlay (card, quote, bars, tag, stamp, name, kin ...)
            scene            a background with no overlay
            paper+<o>        the plain paper page with overlays only (the bare page; R17 wants none)
  MOTION  the camera tuple: static, push-in / pull-out (slight < 0.06, medium < 0.15, big), pan-<direction> (+zoom).
FAIL: one LAYOUT runs more than 2 entries in a row (R17); one LAYOUT or one MOTION carries more than 25% of the entries (R17), counted once the plan has
at least MIN_ENTRIES (8) entries. Prints the share of each. Exit 1 on any FAIL. 
SCENES (PILOT_LESSONS 113, pictures review r12): the layout rules cannot see that 80% of the stills share one office setting. Each STEP of the body is
given the scene it shows (the last cover's scene, else the paragraph background; resolved as pipeline/qa/scene_events.py does, from visuals/scenes.py
SCENE_TAGS, NEUTRAL, STAGE/VAR). A scene's FAMILY = its SCENE_TAGS 'family' field if present, else its tag kind (neutral / event). FAIL: generic or neutral
scenes (family neutral or generic, or a scene in NEUTRAL) carry more than 25% of the steps (MAX_NEUTRAL); one scene appears in more than 3 entries (MAX_SCENE_USES);
one transition kind is more than 50% of the transitions (MAX_TRANS_SHARE; read from an entry's 'trans' / 'transition' key; spec.py of the SpaceX video encodes none,
so there the rule is skipped with a note). Needs visuals/scenes.py with SCENE_TAGS; without it the scene rules are skipped with a note.
Limits: the hook page (visuals/hook_page.py) is not read; a cover's content is
judged by its panel kind only, so two different charts both read as 'chart'."""
import pathlib, re, runpy, sys
MAX_RUN, MAX_SHARE, MIN_ENTRIES = 2, 0.25, 8
MAX_NEUTRAL, MAX_SCENE_USES, MAX_TRANS_SHARE = 0.25, 3, 0.5

def panel_kinds(video):
    f = pathlib.Path(video) / 'visuals/panels.py'
    return dict(re.findall(r"""\badd\(\s*['"](\w+)['"]\s*,\s*['"](\w+)['"]""", f.read_text())) if f.exists() else {}

def motion(cam, e=None):
    if e is not None and e.get('v4'): return v4_motion(e)
    try: z0, z1, px, py = (list(cam) + [0, 0, 0, 0])[:4]
    except TypeError: return 'static'
    dz = z1 - z0; size = 'slight' if abs(dz) < 0.06 else 'medium' if abs(dz) < 0.15 else 'big'
    if px or py:
        d = ('left' if px < 0 else 'right' if px > 0 else '') + ('up' if py < 0 else 'down' if py > 0 else '')
        return f'pan-{d}' + ('+zoom' if abs(dz) >= 0.03 else '')
    return f'push-in-{size}' if dz > 0 else f'pull-out-{size}' if dz < 0 else 'static'

V4_KINDS = [('map', 'map'), ('wall', 'wall'), ('split', 'split'), ('docz', 'docz'), ('tl', 'timeline'), ('chart2', 'chart'), ('quote', 'quote'), ('card', 'card')]
UNIQUE_RE = re.compile(r'^(p\d+[a-z]+|nasa_\w+|hk\w+)$')    # R18 unique pictures (GPU-made or archive): never "generic" (variety is judged on the plan)

def v4_layout(e):
    """An R18 entry (v4: bgm pictures and the new layout overlays): its named layouts, one per sentence, joined (e.g. 'card+chart'); a sentence with none is a photo."""
    out = []
    for st in e.get('steps', []):
        ks = {o.get('k') for o in st if isinstance(o, dict)}
        out.append(next((n for k, n in V4_KINDS if k in ks), 'photo'))
    return 'v4:' + '+'.join(sorted(set(out)))

def v4_motion(e):
    for st in e.get('steps', []):
        for o in st:
            if isinstance(o, dict) and o.get('k') == 'bgm': return 'parallax-' + str(o.get('mv'))
    return 'parallax'

def layout(e, kinds, scenes):
    if e.get('v4'): return v4_layout(e)
    bg = str(e.get('bg', ''))
    covers = [m for st in e.get('steps', []) for o in st if isinstance(o, dict) and o.get('k') == 'card'
              for m in re.findall(r'bg/cv_(\w+?)_\d+\.jpg', str(o.get('big', '')))]
    for c in covers:
        if c in kinds: return 'panel:' + kinds[c]
    if covers or bg.startswith(('ch_', 'cv_')): return 'chart'
    have = {o.get('k') for st in e.get('steps', []) for o in st if isinstance(o, dict) and not (o.get('k') == 'card' and o.get('x', 0) >= 3000)}
    ov = next((k for k in ('card', 'quote', 'bars', 'pie', 'blocks', 'split2', 'tag', 'stamp', 'name', 'kin', 'note', 'face') if k in have), '')   # the main overlay
    if bg in scenes: return 'scene+' + ov if ov else 'scene'
    return 'paper+' + ov if ov else 'paper'

def analyse(spec, kinds=None, scenes=()):
    """-> (rows, fails, shares): rows [(i, layout, motion)], fails [str], shares {'layout': {k: n}, 'motion': {k: n}}."""
    kinds = kinds or {}; rows = [(i, layout(e, kinds, scenes), motion(e.get('cam'), e)) for i, e in enumerate(spec)]
    n = len(rows); fails = []
    for what, ix in (('layout', 1), ('motion', 2)):
        i = 0
        while i < n:
            j = i
            while j + 1 < n and rows[j + 1][ix] == rows[i][ix]: j += 1
            if what == 'layout' and j - i + 1 > MAX_RUN:
                fails.append(f'RUN: {rows[i][ix]} runs {j - i + 1} entries in a row (entries {i} to {j}; the most allowed is {MAX_RUN})')
            i = j + 1
    shares = {'layout': {}, 'motion': {}}
    for r in rows:
        shares['layout'][r[1]] = shares['layout'].get(r[1], 0) + 1; shares['motion'][r[2]] = shares['motion'].get(r[2], 0) + 1
    if n >= MIN_ENTRIES:
        for what, d in shares.items():
            for k, c in sorted(d.items(), key=lambda x: -x[1]):
                if c / n > MAX_SHARE: fails.append(f'SHARE: {what} {k} carries {c / n:.0%} of the {n} entries (the most allowed is {MAX_SHARE:.0%})')
    return rows, fails, shares

def scene_analyse(step_scenes, tags, neutral=()):
    """step_scenes [(entry, step, scene)] -> (fails, info). Family = tags[scene]['family'] or its kind; generic = family neutral/generic or scene in neutral."""
    fam = lambda sc: 'unique' if UNIQUE_RE.match(str(sc)) else (tags.get(sc) or {}).get('family') or (tags.get(sc) or {}).get('kind') or 'untagged'
    gen = lambda sc: fam(sc) in ('neutral', 'generic') or sc in neutral
    n = len(step_scenes); fails = []
    if not n: return fails, {'steps': 0, 'generic': 0, 'families': {}, 'uses': {}}
    g = sum(1 for _, _, sc in step_scenes if gen(sc))
    fams = {}
    for _, _, sc in step_scenes: fams[fam(sc)] = fams.get(fam(sc), 0) + 1
    uses = {}
    for sc in {x[2] for x in step_scenes}: uses[sc] = len({x[0] for x in step_scenes if x[2] == sc})
    if n >= MIN_ENTRIES and g / n > MAX_NEUTRAL: fails.append(f'GENERIC: generic or neutral scenes carry {g / n:.0%} of the {n} steps (the most allowed is {MAX_NEUTRAL:.0%})')
    for sc, c in sorted(uses.items(), key=lambda x: -x[1]):
        if c > MAX_SCENE_USES: fails.append(f'SCENE: {sc} appears in {c} entries (the most allowed is {MAX_SCENE_USES})')
    return fails, {'steps': n, 'generic': g, 'families': fams, 'uses': uses}

def transition_analyse(spec):
    """-> (fails, kinds or None). None = the spec encodes no transitions (rule skipped)."""
    ks = [str(e.get('trans') or e.get('transition')) for e in spec if e.get('trans') or e.get('transition')]
    if not ks: return [], None
    kinds = {k: ks.count(k) for k in set(ks)}; fails = []
    for k, c in sorted(kinds.items(), key=lambda x: -x[1]):
        if len(ks) >= MIN_ENTRIES and c / len(ks) > MAX_TRANS_SHARE: fails.append(f'TRANS: transition {k} is {c / len(ks):.0%} of the {len(ks)} transitions (the most allowed is {MAX_TRANS_SHARE:.0%})')
    return fails, kinds

def spec_hook(m): return m.get('HOOK_PARAGRAPHS', 0)

def run(video, at='film', work=None):
    """-> (fails, lines). A video with no spec.py has nothing to read: no lines, no FAIL."""
    v = pathlib.Path(video); f = v / 'visuals/spec.py'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(v): return run_scenes(v, at, work)
    if not f.exists(): return [], []
    m = runpy.run_path(str(f)); spec = m.get('SPEC') or m.get('S') or []
    bgd = v / 'visuals/backgrounds'
    scenes = {p.stem for p in bgd.glob('*.jpg') if not p.stem.startswith(('ch_', 'cv_'))} if bgd.exists() else set()
    rows, fails, shares = analyse(spec, panel_kinds(v), scenes); n = len(rows)
    lines = []
    for what in ('layout', 'motion'):
        lines.append(f'VARIETY {what} share of {n} entries: ' + ', '.join(f'{k} {c / n:.0%}' for k, c in sorted(shares[what].items(), key=lambda x: -x[1])) if n else f'VARIETY {what}: no entries')
    sfails = []
    scf = v / 'visuals/scenes.py'
    try:
        import scene_events
        ns = runpy.run_path(str(scf)) if scf.exists() else {}
        tags = ns.get('SCENE_TAGS')
        if tags:
            ss = [(p - spec_hook(m), j, sc) for p, j, sc, how in scene_events.shown(v, spec, m.get('HOOK_PARAGRAPHS', 0), ns)]
            last = {}
            for p, j, sc in ss: last[(p, j)] = sc          # one scene per step: the last one shown (the front picture)
            sfails, info = scene_analyse([(p, j, sc) for (p, j), sc in sorted(last.items())], tags, set(ns.get('NEUTRAL') or []))
            lines.append(f"VARIETY scenes: {info['steps']} steps, generic/neutral {info['generic']}; families " + ', '.join(f'{k} {c}' for k, c in sorted(info['families'].items(), key=lambda x: -x[1])) + '; most used: ' + ', '.join(f'{k} x{c}' for k, c in sorted(info['uses'].items(), key=lambda x: -x[1])[:5]))
        else: lines.append('VARIETY scenes: skipped (no SCENE_TAGS in visuals/scenes.py)')
    except Exception as e: lines.append(f'VARIETY scenes: skipped ({type(e).__name__}: {str(e)[:80]})')
    tfails, kinds = transition_analyse(spec)
    lines.append('VARIETY transitions: ' + (', '.join(f'{k} {c}' for k, c in kinds.items()) if kinds else 'skipped (spec.py encodes no transitions)'))
    fails = fails + sfails + tfails
    lines += ['FAIL VARIETY ' + x for x in fails]
    lines.append(f'VARIETY: {"FAIL" if fails else "PASS"}: {len(fails)} problems in {n} entries (a layout over {MAX_RUN} in a row, or over {MAX_SHARE:.0%} of the video, fails; generic scenes over {MAX_NEUTRAL:.0%} of steps or one scene over {MAX_SCENE_USES} entries fails; R17, PILOT_LESSONS 109, 113)')
    return fails, lines

def run_scenes(v, at='film', work=None):
    """A video built from visuals/SCENES.yaml: one entry per picture; the two layout limits apply only when the film is NOT filmed from it (scene_plan.filmed). The scene file has no camera field, so the motion
    share has no equal there: it is a FAIL that says so, never a silent pass."""
    import scene_plan
    kinds = [x['type'] for x in scene_plan.plan(v)['layouts']]; n = len(kinds)
    count = {k: kinds.count(k) for k in dict.fromkeys(kinds)}; fails = []; i = 0
    pending, notes = [], []
    own = scene_plan.filmed(v)      # the limits Albert accepted on 28 Dec 2026: no limit on full-screen pictures for a video filmed from the scene file
    while i < n and not own:
        j = i
        while j + 1 < n and kinds[j + 1] == kinds[i]: j += 1
        if j - i + 1 > MAX_RUN: fails.append(f'RUN: {kinds[i]} runs {j - i + 1} pictures in a row (pictures {i + 1} to {j + 1}; the most allowed is {MAX_RUN})')
        i = j + 1
    if n >= MIN_ENTRIES and not own:
        fails += [f'SHARE: layout {k} carries {c / n:.0%} of the {n} pictures (the most allowed is {MAX_SHARE:.0%})' for k, c in count.items() if c / n > MAX_SHARE]
    if own:      # R18c as changed on 28 Dec 2026, read from the built page (scene_drawn.py): the scene file has no camera field to share out
        import scene_drawn
        # the gate before filming: without a page built by this very run (WORK/page.html) there is nothing to read yet; an older pack's page is not this film
        if at == 'plan' and not (work and (pathlib.Path(work) / 'page.html').is_file()):
            pending = ['VARIETY MOTION: not measured at this gate (no built page yet): it is measured on the built page by the pictures pack and by contract_check']
        else: moved, notes, _ = scene_drawn.motion(v, work); fails += moved
    else: fails.append('MOTION: visuals/SCENES.yaml has no camera field, so the share of one camera move was NOT measured (only Albert may drop this rule)')
    lines = ['VARIETY layout share of pictures: ' + ', '.join(f'{k} {c / n:.0%}' for k, c in sorted(count.items(), key=lambda x: -x[1]))] + ['FAIL VARIETY ' + x for x in fails]
    return fails, notes + pending + lines + [f'VARIETY: {"FAIL" if fails else "PASS"}: {len(fails)} problems in {n} pictures' + (', movement not yet measured' if pending else '')]


def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    fails, lines = run(pos[0]); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
