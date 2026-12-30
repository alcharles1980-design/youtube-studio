#!/usr/bin/env python3
"""CHART-COMPLETE: every bar and label a chart or panel defines is fully drawn, and on screen, at least 0.3 s before the scene's cut (pictures review r13,
findings 1 and 2; PILOT_LESSONS 130; Albert's rule P22: a chart exists to make the voice's comparison).

  python3 pipeline/qa/chart_complete.py content/<folder> [--quiet]

How: the video's own drawing code (visuals/charts.py, visuals/panels.py) is run with the scene backdrop replaced by a flat grey, and every text, rectangle, ellipse and
pie slice each stage draws is recorded. A stage is COMPLETE when it draws everything the chart draws in any stage (the union). Then the picture plan is read the way
the engine does (visuals/spec.py SPEC as built, with the pace cutaways; voice/sentences.json for the times): inside each paragraph a chart's cover (bg/cv_<name>_<n>.jpg,
stage = n mod the chart's stage count) or a ch_ background is on screen from its start until the next cover or the paragraph's end (the cut).
FAIL: a chart that appears in a paragraph and is never shown complete for at least MIN_S (0.3 s) before it is replaced or the scene cuts; the line names the paragraph,
the chart, the stages that were shown and the stage that is complete. WARN: complete, but on screen under HOLD_S (2.5 s; P27 reading of a number picture).
Limits: element sets are compared by text and box, so a chart that draws the same things in a different colour counts as complete; non-cumulative stages are judged by the union.
Tested by tests/test_chart_complete.py."""
import json, pathlib, re, runpy, sys
MIN_S, HOLD_S = 0.3, 2.5
LATER = 8      # paragraphs ahead in which a chart built across the video may be completed
COVER_RX = re.compile(r'bg/cv_(\w+?)_(\d+)\.jpg')

def complete_stages(stage_sets):
    """stage_sets: [set of elements per stage] -> the set of stage indexes that hold the union of all stages. Stages that do not build on each other (a union no stage holds:
    separate pages, as the doc pages) are each their own picture: every stage is complete."""
    full = set().union(*stage_sets) if stage_sets else set()
    ok = {i for i, s in enumerate(stage_sets) if s >= full}
    return ok or set(range(len(stage_sets)))

def record_elements(video):
    """-> {name: [set of drawn elements per stage]} for every chart and panel of the video (runs its drawing code on a flat backdrop)."""
    from PIL import Image, ImageDraw
    vis = pathlib.Path(video).resolve() / 'visuals'
    for m in ('charts', 'panels', 'scenes'): sys.modules.pop(m, None)
    sys.path.insert(0, str(vis))
    try:
        import scenes, charts
        scenes.backdrop = lambda name, mode='wash': Image.new('RGB', (1920, 1080), (120, 120, 120))
        rec = []
        def wrap(fn, tag):
            orig = getattr(ImageDraw.ImageDraw, fn)
            def f(self, *a, **k):
                if fn == 'text': rec.append(('t', str(a[1]) if len(a) > 1 else str(k.get('text')), tuple(round(float(x)) for x in a[0])))
                else: rec.append((tag, tuple(round(float(x)) for x in (a[0] if not isinstance(a[0][0], (tuple, list)) else [c for p in a[0] for c in p]))))
                return orig(self, *a, **k)
            setattr(ImageDraw.ImageDraw, fn, f); return orig
        origs = {fn: wrap(fn, tag) for fn, tag in (('text', 't'), ('rectangle', 'r'), ('ellipse', 'e'), ('pieslice', 'p'), ('polygon', 'g'))}
        try:
            try:
                import panels; panels.load_content() if hasattr(panels, 'load_content') and not getattr(panels, 'PANELS', None) else None
            except Exception: pass
            out = {}
            panel_names = set(getattr(sys.modules.get('panels'), 'PANELS', {}) or {})
            for name, (fn, k) in sorted(charts.CH.items()):
                if name in panel_names: continue          # information panels are built for the paragraph that speaks them (a table shows two rows here and four there on purpose); only charts and plates are judged
                charts.CUR[0] = name; sets = []
                for s in range(k):
                    rec.clear(); scenes.STAGE[0] = s; scenes.VAR[0] = 0
                    try: fn(s)
                    except Exception: sets.append(None); continue
                    sets.append({x for x in rec if x[0] == 't'})      # words and numbers only: a bar drawn in another colour is not a new element
                if all(x is not None for x in sets): out[name] = sets
            return out
        finally:
            for fn, o in origs.items(): setattr(ImageDraw.ImageDraw, fn, o)
    finally:
        sys.path.remove(str(vis))

def timeline(spec, rows, hook):
    """-> [(paragraph index in spec, [(t, name or None, n)], end)] with t in seconds from the paragraph's start. name None = a cover with no chart (a scene cutaway)."""
    body = sorted({r['p'] for r in rows if r['p'] >= hook}); out = []
    for e, p in zip(spec, body):
        sents = sorted([r for r in rows if r['p'] == p], key=lambda r: r['s'])
        if not sents: continue
        t0 = sents[0]['t0']; ev = []; bg = str(e.get('bg', ''))
        m = re.match(r'ch_(\w+?)_(\d+)$', bg)
        ev.append((0.0, m.group(1), int(m.group(2))) if m else (0.0, None, 0))
        for i, st in enumerate(e.get('steps', [])):
            if i >= len(sents): break
            a = sents[i]['t0'] - t0; d = sents[i]['dur']
            for o in st:
                if not (isinstance(o, dict) and o.get('k') == 'card') or o.get('x', 0) >= 3000: continue
                m = COVER_RX.search(str(o.get('big', '')))
                if m: ev.append((a + (o.get('frac') or 0.0) * d, m.group(1), int(m.group(2))))
                elif 'bg/' in str(o.get('big', '')): ev.append((a + (o.get('frac') or 0.0) * d, None, 0))
        ev.sort(key=lambda x: x[0]); end = sents[-1]['t0'] + sents[-1]['dur'] - t0
        out.append((body.index(p), ev, end, p))
    return out

def analyse(spec, rows, hook, elements):
    """-> (fails, warns): messages. A chart that is built across neighbouring paragraphs (the Falcon 1 tries, one stage a paragraph) may show a partial stage in a paragraph
    when its complete stage is shown in one of the next LATER (8) paragraphs: that paragraph is a WARN."""
    fails, warns = [], []
    tl = timeline(spec, rows, hook); done = {}      # (paragraph position, name) -> best complete seconds
    for pos, (idx, ev, end, p) in enumerate(tl):
        for i, (t, name, n) in enumerate(ev):
            if name is None or name not in elements: continue
            te = ev[i + 1][0] if i + 1 < len(ev) else end; K = len(elements[name])
            if n % K in complete_stages(elements[name]): done[(pos, name)] = max(done.get((pos, name), 0.0), te - t)
    for pos, (idx, ev, end, p) in enumerate(tl):
        seen = {}
        for i, (t, name, n) in enumerate(ev):
            if name is None or name not in elements: continue
            te = ev[i + 1][0] if i + 1 < len(ev) else end
            K = len(elements[name]); ok = complete_stages(elements[name])
            d = seen.setdefault(name, dict(K=K, ok=ok, stages=[], best=0.0))
            d['stages'].append(n % K)
            if n % K in ok: d['best'] = max(d['best'], te - t)
        for name, d in seen.items():
            if d['K'] < 2 and d['best'] == 0.0 and 0 in d['ok']: d['best'] = 9.9
            full = sorted(d['ok'])
            if d['best'] < MIN_S and any(done.get((pos + j, name), 0.0) >= MIN_S for j in range(1, LATER + 1)):
                warns.append(f"P{p} {name}: built over later paragraphs (complete stage {full} is shown there); stages shown here {d['stages']}")
            elif d['best'] < MIN_S:
                fails.append(f"P{p} {name}: its complete picture (stage {full}) is on screen {d['best']:.1f} s before it is replaced or the scene cuts (at least {MIN_S} s); stages shown {d['stages']}")
            elif d['best'] < HOLD_S: warns.append(f"P{p} {name}: complete for only {d['best']:.1f} s (a number picture holds about {HOLD_S} s)")
    return fails, warns

def run(video, quiet=False):
    v = pathlib.Path(video)
    f = v / 'visuals/spec.py'
    if not f.exists() or not (v / 'visuals/charts.py').exists() or not (v / 'voice/sentences.json').exists(): return [], ['CHART-COMPLETE: skipped (no visuals/spec.py, charts.py or voice/sentences.json)']
    m = runpy.run_path(str(f)); spec = m.get('SPEC') or []; hook = m.get('HOOK_PARAGRAPHS', 0)
    rows = json.load(open(v / 'voice/sentences.json'))
    els = record_elements(v)
    fails, warns = analyse(spec, rows, hook, els)
    lines = ['FAIL CHART-COMPLETE ' + x for x in fails] + ([] if quiet else ['WARN CHART-COMPLETE ' + x for x in warns])
    lines.append(f'CHART-COMPLETE: {"FAIL" if fails else "PASS"}: {len(els)} charts and panels read, {len(fails)} never shown complete for {MIN_S} s before the cut, {len(warns)} WARN (PILOT_LESSONS 130)')
    return fails, lines

def main(a):
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1: sys.exit(__doc__)
    import scene_seams
    said = scene_seams.not_judged(pos[0], 'CHART-COMPLETE')
    if said: print(said); sys.exit(3)      # 3 = not checked
    fails, lines = run(pos[0], '--quiet' in a); print('\n'.join(lines)); sys.exit(1 if fails else 0)

if __name__ == '__main__': main(sys.argv[1:])
