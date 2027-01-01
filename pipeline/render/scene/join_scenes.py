#!/usr/bin/env python3
"""join_scenes.py: visuals/parts/*.yaml -> visuals/SCENES.yaml, image_notes.yaml, shots.json (all three GENERATED: edit the parts, then run this).
  python3 pipeline/render/scene/join_scenes.py VIDEO_DIR [--script drafts/script_draft2.md] [--check]
Times are ESTIMATES from the word count (scene.yaml words_per_second); the builder re-times from the voice. Spoken words are cut from the script, never typed."""
import json, pathlib, re, sys, yaml
CODE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(CODE.parents[1] / 'qa'), str(CODE)]; import scene_plan, scene_settings
SH = dict(framing=dict(w='wide', m='medium', c='close'), place=dict(i='inside', o='outside'), angle=dict(a='aerial', g='ground'),
          kind=dict(p='photo', i='illustration', m='map', d='document', c='chart'), tone=dict(w='warm', c='cool'))
AT = dict(TL='top left, under the headline', TR='top right', BL='bottom left', BR='bottom right', R='right third', L='left third', LB='lower band, full width')
def paragraphs(path):
    out = []
    for l in pathlib.Path(path).read_text().split('## Sources')[0].splitlines()[3:]:
        if not l.startswith('['): continue
        d = 0
        for k, ch in enumerate(l):
            d += ch == '['; d -= ch == ']'
            if d == 0: break
        out.append(l[k + 1:].strip())
    return out
def norm(s): return ' '.join(re.sub(r'[^a-z0-9$ ]', '', s.lower().replace('-', ' ')).split())
def nums(s): return {n.replace(',', '') for n in re.findall(r'\d[\d,]*(?:\.\d+)?', str(s))}
def number_styles(scenes):
    """number_style (channel/imagery_targets.json r19.v5) on every picture that shows a number, named after what is DRAWN (build_scenes passes it to page2.html's O.tag):
    a graphic keeps its own (bars B, gauge G, one big figure T); words over a picture are drawn as T big type, C rolling digits, L words on a timeline ribbon or O a small label,
    chosen so that two number pictures in a row differ."""
    steps = []
    for x in (x for sc in scenes for x in sc['pictures']):
        if not any(re.search(r'\d', str(w)) for w in scene_plan.shown_text(x, None)): continue
        g, t = x.get('graphic'), x['text']; d = (g or {}).get('design')
        if g: fixed = 'G' if 'rings' in g or d == 'share' else 'B' if 'bars' in g or d == 'compare' or len(g.get('terms', [])) > 1 else 'T'
        elif t['type'] == 'quote': fixed = 'T'
        else: fixed = None
        ways = {'date': 'LO', 'figure': 'CT', 'sum': 'CT'}.get(t['type'], 'OT') + 'TOCL'
        steps.append((x, fixed, ways))
    last = None
    for n, (x, fixed, ways) in enumerate(steps):
        nxt = steps[n + 1][1] if n + 1 < len(steps) else None
        style = fixed or next(w for w in ways if w not in (last, nxt))
        x['text']['number_style'] = last = style
def main(a):
    if not a or a[0].startswith('-'): sys.exit('usage: python3 join_scenes.py VIDEO_DIR [--script FILE] [--check]')
    VIDEO = pathlib.Path(a[0]).resolve(); HERE = VIDEO / 'visuals'; a = a[1:]
    SET = scene_settings.load(VIDEO); WPS = float(SET['words_per_second'])
    script = VIDEO / (a[a.index('--script') + 1] if '--script' in a else 'script.md'); P = paragraphs(script)
    rows = {str(r['id']): r for r in yaml.safe_load((VIDEO / 'claims.yaml').read_text())['claims']}
    fails, warns, scenes, notes, shots, outline, settings, clock = [], [], [], {}, {}, [], {}, 0.0
    combo = []; count = {}
    for f in sorted((HERE / 'parts').glob('*.yaml')):
        d = yaml.safe_load(f.read_text()); lo, hi = d['paragraphs']
        for o in d.get('outline', []):
            outline.append((d['chapter'], o))
            if len(o['sets']) != o['n']: fails.append(f'{f.name} p{o["p"]}: n {o["n"]} but {len(o["sets"])} settings')
            for s in o['sets']: settings.setdefault(s, []).append(f'p{o["p"]}')
        S = d.get('scenes', [])
        if S:
            missing = set(range(lo, hi + 1)) - {s['p'] for s in S}
            if missing: fails.append(f'{f.name}: paragraphs with no scene: {sorted(missing)}')
        for p in sorted({s['p'] for s in S}):
            text = P[p]; low = text.lower(); group = [s for s in S if s['p'] == p]
            flat = [(s, i, x) for s in group for i, x in enumerate(s['pics'])]
            pos, cur = [], 0
            for s, i, x in flat:
                k = low.find(x['f'].lower(), cur)
                if k < 0: fails.append(f'{s["id"]}.{i}: from words not in paragraph {p} after the picture before: {x["f"]!r}'); k = cur
                pos.append(k); cur = k + 1
            if pos and text[:pos[0]].strip(' "\'‘“'): fails.append(f'p{p}: the first words have no picture: {text[:pos[0]]!r}')
            pos.append(len(text)); n = 0
            for s in group:
                pics = []; spoken = []; t0 = clock; srow = []
                for i, x in enumerate(s['pics']):
                    if True in x: x['on'] = x.pop(True)      # YAML 1.1 reads a bare `on:` as True
                    span = text[pos[n]:pos[n + 1]].strip(); n += 1
                    pid = x.get('id') or f'{SET["picture_prefix"]}_p{p:02d}_{n:02d}'; secs = round(max(1.5, len(span.split()) / WPS), 2); where = f'{s["id"]}.{i} {pid}'
                    if norm(x['on']) not in norm(span): fails.append(f'{where}: "on" words {x["on"]!r} are not in what the picture covers: {span!r}')
                    g = x.get('g'); limit = 12 if g else 6
                    if secs > limit: warns.append(f'{where}: about {secs:.1f} s, over {limit}')
                    cited = [rows.get(r) for r in x.get('rows', [])]
                    if None in cited: fails.append(f'{where}: a row id is not in claims.yaml'); cited = [c for c in cited if c]
                    have = set()
                    for r in cited: have |= nums(' '.join(str(r.get(k) or '') for k in ('fact', 'quote', 'as_of', 'value')) + ' ' + ' '.join(map(str, r.get('says') or [])))
                    for r in cited:      # a row's value as the screen rounds it (26306000000 -> 26.3)
                        v = r.get('value')
                        if isinstance(v, (int, float)):
                            for size in (1, 1e6, 1e9, 1e12): have |= {f'{abs(v) / size:.{k}f}' for k in (0, 1, 2)}
                    have |= {str(n) for n, w in enumerate(('one', 'two', 'three', 'four'), 1) if re.search(rf'\b{w}\b', text, re.I)} | ({'1'} if re.search(r'every dollar|\$1\b', text) else set())
                    bad = nums(x['t']) - have - nums(text)
                    if bad: fails.append(f'{where}: numbers {sorted(bad)} are neither in its rows nor in the paragraph')
                    elif nums(x['t']) - have: warns.append(f'{where}: {sorted(nums(x["t"]) - have)} are in the script, not in the named rows')
                    sh = dict(zip(SH, (SH[k][v] for k, v in zip(SH, x['sh'].split()))))
                    settings.setdefault(x['set'], []).append(pid)
                    combo.append((pid, sh['framing'], sh['kind']))
                    arch = x.get('arch')
                    file = f'visuals/{"archive" if arch else "backgrounds"}/{pid}.jpg'
                    text_el = dict(type=x['k'], words=x['t'], arrives_on=x['on'], place=AT[x['at']],
                                   at_about_s=round(t0 + sum(q['seconds'] for q in pics) + max(0, norm(span).find(norm(x['on']))) / max(1, len(norm(span))) * secs, 2))
                    if x.get('q'): text_el.update(x['q']); text_el['design'] = 'side'
                    if x.get('small'): text_el['small'] = x['small']      # the exact quotation in small print, where the voice does not say it
                    pic = dict(file=file, from_words=x['f'], words=span, seconds=secs, text=text_el, layout='photo')
                    if x.get('rows'): pic['rows'] = x['rows']
                    if arch: pic.update(credit='Photo: (source to be filled from sources.yaml)', archive_wanted=arch)
                    else:
                        pic['credit'] = 'PAINTED PORTRAIT' if x.get('portrait') else 'ILLUSTRATION'
                        note = dict(p=p, note=x['s'] + '.', w=1920, h=1088, setting=x['set'])
                        if x.get('people'): note['people'] = True
                        if x.get('portrait'): note.update(portrait=True, hard=True, hard_why='painted likeness, must match the other portraits')
                        notes[pid] = note
                    if g:
                        pic['graphic'] = g
                        pic['layout'] = 'sum' if 'design' in g or 'terms' in g else 'chart'
                        if 'design' in g: pic['layout'] = 'photo'     # graphics.expand sets the layout from the design
                        sh['kind'] = 'chart'; combo[-1] = (pid, sh['framing'], 'chart')
                    pic['shot'] = sh; shots[pid] = dict(sh, setting=x['set']); pics.append(pic); spoken.append(span)
                dur = round(sum(q['seconds'] for q in pics), 2); clock = round(clock + dur, 2)
                sc = dict(paragraph=p, scene=s['id'], headline=s['headline'], spoken=' '.join(spoken), t0=t0, dur=dur, pictures=pics)
                if s.get('src'): sc['source_line'] = s['src']
                scenes.append(sc); count[d['chapter']] = count.get(d['chapter'], 0) + len(pics)
    ids = [c[0] for c in combo]
    for i in sorted({i for i in ids if ids.count(i) > 1}): fails.append(f'id used twice: {i}')
    for (a1, f1, k1), (b1, f2, k2), (c1, f3, k3) in zip(combo, combo[1:], combo[2:]):
        if (f1, k1) == (f2, k2) == (f3, k3): fails.append(f'{a1} to {c1}: three in a row {f1} {k1}')
    for s, w in settings.items():
        if len(w) > 1: fails.append(f'setting used {len(w)} times: {s} ({", ".join(w)})')
    offices = [s for s in settings if re.search(r'\boffice \d of|boardroom', s)]
    if len(offices) > 2: fails.append(f'more than two office/boardroom settings: {offices}')
    for w in warns: print('WARN', w)
    for x in fails: print('FAIL', x)
    out = {}
    for c, o in outline: out[c] = out.get(c, 0) + o['n']
    planned = sum(count.values()) + sum(out.values())
    number_styles(scenes)
    arch = sum(1 for s in scenes for q in s['pictures'] if q.get('archive_wanted')); gr = sum(1 for s in scenes for q in s['pictures'] if q.get('graphic'))
    print(f'written in full: {count} = {sum(count.values())} (new pictures {len(notes)}, of them graphic backdrops {gr}; archive {arch}); outlined: {out} = {sum(out.values())}; total {planned}; script {script.name}')
    if fails: return 1
    if '--check' not in a:
        gen = '# GENERATED by pipeline/render/scene/join_scenes.py from visuals/parts/*.yaml. Do not edit; times are estimates until the voice exists.\n'
        dump = lambda o: gen + yaml.safe_dump(o, sort_keys=False, allow_unicode=True, width=200)
        (HERE / 'SCENES.yaml').write_text(dump(dict(end=dict(SET['end']), scenes=scenes)))
        (HERE / 'image_notes.yaml').write_text(dump(dict(images=notes)))
        (HERE / 'shots.json').write_text(json.dumps(shots, indent=1))      # flat: shot_kind.labels_of reads {picture: labels}
        import legibility; print('\n'.join(legibility.plan_lines(VIDEO)))      # words against seconds, before the first fact review of the screens (PILOT_LESSONS 236)
    return 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
