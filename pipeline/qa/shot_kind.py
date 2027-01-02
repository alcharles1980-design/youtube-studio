#!/usr/bin/env python3
"""SHOTS: R19d, shot-kind rotation (PILOT_LESSONS 182) (Albert, 20 Dec 2026 21:42 ET). Numbers: channel/imagery_targets.json "r19"."shot".

  python3 pipeline/qa/shot_kind.py content/<folder> [--quiet]

Every picture carries labels written by the art-director in the picture plan (channel/SOURCES_YAML.md, "shots"):
  framing wide|medium|close   place inside|outside   angle aerial|ground   kind photo|illustration|map|document|chart   tone warm|cool
  FAIL  (strict) a picture with no label, or a label outside its list
  FAIL  the same framing+kind combination more than max_same_combo_run (2) pictures in a row (pictures in the order they are first shown)
  FAIL  a chapter that uses fewer than 3 framings or fewer than 3 kinds
From v5 (visuals/imagery.json "version"; numbers: "r19"."v5"; Albert, 27 Dec 2026: every image and setting different), also:
  FAIL  a picture whose label has no "setting"; a setting used in two passages (paragraphs); more than max_office_passages office or boardroom passages
  FAIL  two neighbouring passages whose pictures at the cut have the same framing AND the same tone (light)
  FAIL  a plan step that does not say whether it shows a number ("number": true|false, or "number_style"); a number step with no number_style from the list; two neighbouring
        number steps in one style; fewer than min_number_styles styles in the video; a white central card
Labels are read from the plan's "shots" map ({"<picture>": {...}}) in visuals/imagery_plan.json, else visuals/shots.json; a step may also carry "shots". Advisory (WARN) for videos not under R19."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

FIELDS = ('framing', 'place', 'angle', 'kind', 'tone')


class P28(str):
    """a finding of the v5 rules (P28, Albert 27 Dec 2026: no setting or style comes back). It blocks on every film: the 29 Dec 2026 advice covers only
    rotation, variety per chapter and missing labels (scene_plan.advisory)."""
    blocks = True
    paras = None      # the paragraphs the finding is about; None = the whole film

    def __new__(cls, text, paras=None):
        o = super().__new__(cls, text); o.paras = None if paras is None else set(paras); return o


def split(fails):
    """-> (the findings that block even where SHOTS advises, the rest)"""
    return [f for f in fails if getattr(f, 'blocks', False)], [f for f in fails if not getattr(f, 'blocks', False)]


NOT_JUDGED = ('SHOTS: not judged', 'SHOTS: nothing to read')


def analyse(pics, labels, t=None):
    """pics: [{'name','chapter',...}] in the order shown; labels: {name: {framing, place, angle, kind, tone}}. -> (fails, warns, info)."""
    T = t or ip.targets(); c = T['r19']['shot']; fails, warns = [], []
    if not pics: return fails, ['SHOTS: no pictures in the plan to judge'], 'SHOTS: nothing to read'
    bad = []; ok = []
    for p in pics:
        lab = labels.get(p['name']) or {}; miss = [f for f in FIELDS if f not in lab]; wrong = [f'{f}={lab[f]!r}' for f in FIELDS if f in lab and lab[f] not in c[f]]
        if miss: bad.append(f'{p["name"]} (missing {", ".join(miss)})')
        elif wrong: bad.append(f'{p["name"]} ({", ".join(wrong)}; allowed: ' + '; '.join(f'{f} {"|".join(c[f])}' for f in FIELDS if f'{f}=' in ' '.join(wrong)) + ')')
        else: ok.append(p)
    if bad:
        fails.append(f'SHOTS: {len(bad)} of {len(pics)} pictures have no valid shot labels (e.g. {"; ".join(bad[:3])}); the art-director writes them in the picture plan (channel/SOURCES_YAML.md, "shots")')
    combo = [(p, (labels[p['name']]['framing'], labels[p['name']]['kind'])) for p in ok]
    i = 0
    while i < len(combo):
        j = i
        while j + 1 < len(combo) and combo[j + 1][1] == combo[i][1]: j += 1
        if j - i + 1 > c['max_same_combo_run']:
            fails.append(f'SHOTS: {combo[i][1][0]} {combo[i][1][1]} runs {j - i + 1} pictures in a row ({combo[i][0]["name"]} at {ip.when(combo[i][0])} to {combo[j][0]["name"]} at {ip.when(combo[j][0])}; the most allowed is {c["max_same_combo_run"]})')
        i = j + 1
    chapters = {}
    for p in ok: chapters.setdefault(p.get('chapter') or '(no chapter)', []).append(p)
    for ch, ps in chapters.items():
        fr = {labels[p['name']]['framing'] for p in ps}; ki = {labels[p['name']]['kind'] for p in ps}
        if len(fr) < c['min_framings_per_chapter']: fails.append(f'SHOTS: {ch} uses {len(fr)} framing(s) ({", ".join(sorted(fr))}); at least {c["min_framings_per_chapter"]} are needed')
        if len(ki) < c['min_kinds_per_chapter']: fails.append(f'SHOTS: {ch} uses {len(ki)} kind(s) ({", ".join(sorted(ki))}); at least {c["min_kinds_per_chapter"]} are needed')
    return fails, warns, f'SHOTS: {len(ok)} of {len(pics)} pictures labelled, {len(chapters)} chapter(s), {len({k for _, k in combo})} framing+kind combinations'


v5_of = ip.v5_of


def v5_checks(steps, labels, T, whole=True, layouts=()):
    """the v5 rules over the plan's steps (whole=False, a --paras trial: the video-wide minimum of styles is not asked). -> fails"""
    c = T['r19']['v5']; exempt = set(T['unique']['exempt_images']); fails = []
    some = lambda xs: f'{len(xs)}, e.g. ' + '; '.join(xs[:4])
    order = sorted(steps, key=lambda s: (s['t0'] if s.get('t0') is not None else 1e9, s.get('p') or 0, s.get('j') or 0))
    passages = {}      # p -> the picture lists of its steps, in order
    for s in order:
        ims = [i for i in s.get('images', []) if i not in exempt]
        passages.setdefault(s.get('p'), [])
        if ims: passages[s.get('p')].append(ims)
    if None in passages: fails.append('v5: a plan step names no paragraph ("p"), so its passage cannot be judged'); passages.pop(None)
    seq = sorted(passages)
    bare = [f'P{p}' for p in seq if not passages[p]]
    if bare or not seq: fails.append(P28(f'v5: passages with no picture in the plan ({some(bare) if bare else "the plan has none at all"})', [p for p in seq if not passages[p]] or None))
    lab = lambda i, k: ' '.join(str((labels.get(i) or {}).get(k) or '').lower().replace('-', ' ').replace('_', ' ').split())
    settings, nolabel, office, unlabelled = {}, [], set(), set()
    for p in seq:
        for i in dict.fromkeys(i for ims in passages[p] for i in ims):
            st = lab(i, 'setting')
            if not st: nolabel.append(f'{i} (P{p})'); unlabelled.add(p); continue
            settings.setdefault(st, set()).add(p)
            if any(re.search(rf'\b{w}s?\b', st) for w in c['office_words']): office.add(p)
    if nolabel: fails.append(P28(f'v5: pictures with no "setting" label ({some(nolabel)})', unlabelled))
    again = [f'"{st}" in P{", P".join(str(p) for p in sorted(ps))}' for st, ps in settings.items() if len(ps) > 1]
    if again: fails.append(P28(f'v5: a setting belongs to one passage and never returns; used again: {some(again)}', {p for ps in settings.values() if len(ps) > 1 for p in ps}))
    if len(office) > c['max_office_passages']: fails.append(P28(f'v5: {len(office)} office or boardroom passages (P{", P".join(str(p) for p in sorted(office))}); at most {c["max_office_passages"]}', office))
    shown = [p for p in seq if passages[p]]; alike, cuts = [], set()
    for a, b in zip(shown, shown[1:]):
        for x, y in ((x, y) for x in passages[a][-1] for y in passages[b][0]):
            if all(lab(x, k) and lab(x, k) == lab(y, k) for k in ('framing', 'tone')): alike.append(f'P{a} to P{b} ({x}, {y}: {lab(x, "framing")}, {lab(x, "tone")})'); cuts |= {a, b}; break
    if alike: fails.append(P28(f'v5: neighbouring passages must differ in framing or light at the cut: {some(alike)}', cuts))
    nums = {}      # (p, j) -> (is a number step, style, white card, said)
    for s in order:
        k = (s.get('p'), s.get('j')); was = nums.get(k, (False, None, False, False)); style = s.get('number_style')
        nums[k] = (was[0] or s.get('number') is True or style is not None, was[1] or style, was[2] or bool(s.get('white_card')) or s.get('layout') == 'card', was[3] or isinstance(s.get('number'), bool) or style is not None)
    at = lambda k: f'P{k[0]} step {k[1]}'
    unsaid = [at(k) for k, v in nums.items() if not v[3]]
    if unsaid: fails.append(P28(f'v5: steps that do not say whether they show a number ("number": true or false): {some(unsaid)}', {k[0] for k, v in nums.items() if not v[3]}))
    strange = sorted({f'"{k}" (P{s.get("p")})' for s in order for k in s.get('unknown_overlays') or []})
    if strange: fails.append(P28(f'v5: overlay kinds the number check does not know, so what they show was not read (add each to imagery_plan.SHOWN): {some(strange)}', {s.get('p') for s in order if s.get('unknown_overlays')}))
    cards = [at(k) for k, v in nums.items() if v[2]] + [f'P{l.get("p")} (layout)' for l in layouts if ip.alias_layout(str(l.get('type'))) == 'card' and not any(v[2] and k[0] == l.get('p') for k, v in nums.items())]
    if cards: fails.append(P28(f'v5: a white central card: {some(cards)}', {k[0] for k, v in nums.items() if v[2]} | {l.get('p') for l in layouts if ip.alias_layout(str(l.get('type'))) == 'card'}))
    number = [(k, v[1]) for k, v in nums.items() if v[0]]
    bad = [f'{at(k)} ({st!r})' for k, st in number if st not in c['number_styles']]
    if bad: fails.append(P28(f'v5: number steps with no number_style of {"|".join(c["number_styles"])}: {some(bad)}', {k[0] for k, st in number if st not in c['number_styles']}))
    twice = [f'{at(a)} and {at(b)} ({x})' for (a, x), (b, y) in zip(number, number[1:]) if x is not None and x == y]
    if twice: fails.append(P28(f'v5: two neighbouring number steps in one style: {some(twice)}', {k[0] for (a, x), (b, y) in zip(number, number[1:]) if x is not None and x == y for k in (a, b)}))
    used = {st for _, st in number if st in c['number_styles']}
    if whole and len(used) < c['min_number_styles']: fails.append(f'v5: {len(used)} number style(s) used; at least {c["min_number_styles"]} are needed')
    return fails


def labels_of(video, plan_steps=None):
    video = pathlib.Path(video); lab = {}
    f = video / 'visuals/imagery_plan.json'
    if f.exists():
        try: lab.update(json.loads(f.read_text()).get('shots') or {})
        except ValueError: pass
    s = video / 'visuals/shots.json'
    if s.exists():
        try: lab.update(json.loads(s.read_text()))
        except ValueError: pass
    for st in plan_steps or []:
        for k, v in (st.get('shots') or {}).items(): lab.setdefault(k, v)
    return lab


def run(video, plan=None):
    v5, why = v5_of(video)
    try:
        pl = plan or ip.plan(video); pics = ip.picture_list(pl['steps']); labels = labels_of(video, pl['steps']); f, w, i = analyse(pics, labels)
        if v5: f = f + [P28(x, getattr(x, 'paras', None)) for x in ([why] if why else v5_checks(pl['steps'], labels, ip.targets(), whole=not ip.PARA_RANGE, layouts=pl['layouts']))]
    except Exception as e:
        if not v5: raise
        return [P28(why or f'v5: the picture checks could not run ({type(e).__name__}: {str(e)[:100]})')], [], 'SHOTS: not judged'      # a FAIL, never an exception: contract_check turns that into a warning
    import scene_plan, opening_pin
    ok = opening_pin.gate(video) if v5 and scene_plan.filmed(video) else None
    if ok:      # a finding whose every paragraph is in the approved opening; one that names a body paragraph, or none, stays
        hook = [x for x in f if getattr(x, 'paras', None) and all(isinstance(p, int) and p < ok.paras for p in x.paras)]
        f = [x for x in f if x not in hook]; w = w + [ok.note(f'SHOTS: {x}') for x in hook]
    first = min((s['p'] for s in pl['steps'] if isinstance(s.get('p'), int)), default=0)
    if v5 and first and pl.get('source') == 'derived from visuals/spec.py':      # said, never silent: the hook is drawn by its own page, not by spec.py
        w = w + [f'v5: paragraphs 0-{first - 1} (the hook) are not in the plan read from spec.py: their pictures, settings and numbers were NOT checked; look at them by hand']
    return f, w + [f'SHOTS: {n}' for n in pl['notes']], i


def main(argv=None):
    return ip.run_cli('shot_kind', run, argv, rule='R19', strict_fn=lambda v: ip.r19_video(v) or v5_of(v)[0])


if __name__ == '__main__': sys.exit(main())

# Holds PILOT_LESSONS PL182 (channel/PILOT_LESSONS.md row 182; rule R19, 20 Dec 2026): this file is that lesson's check.
