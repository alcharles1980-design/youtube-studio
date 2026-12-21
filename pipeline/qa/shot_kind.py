#!/usr/bin/env python3
"""SHOTS: R19d, shot-kind rotation (PILOT_LESSONS 182) (Albert, 20 Dec 2026 21:42 ET). Numbers: channel/imagery_targets.json "r19"."shot".

  python3 pipeline/qa/shot_kind.py content/<folder> [--quiet]

Every picture carries labels written by the art-director in the picture plan (channel/SOURCES_YAML.md, "shots"):
  framing wide|medium|close   place inside|outside   angle aerial|ground   kind photo|illustration|map|document|chart   tone warm|cool
  FAIL  (strict) a picture with no label, or a label outside its list
  FAIL  the same framing+kind combination more than max_same_combo_run (2) pictures in a row (pictures in the order they are first shown)
  FAIL  a chapter that uses fewer than 3 framings or fewer than 3 kinds
Labels are read from the plan's "shots" map ({"<picture>": {...}}) in visuals/imagery_plan.json, else visuals/shots.json; a step may also carry "shots". Advisory (WARN) for videos not under R19."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

FIELDS = ('framing', 'place', 'angle', 'kind', 'tone')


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
    pl = plan or ip.plan(video); pics = ip.picture_list(pl['steps']); f, w, i = analyse(pics, labels_of(video, pl['steps']))
    return f, w + [f'SHOTS: {n}' for n in pl['notes']], i


def main(argv=None):
    return ip.run_cli('shot_kind', run, argv, rule='R19', strict_fn=ip.r19_video)


if __name__ == '__main__': sys.exit(main())

# Holds PILOT_LESSONS PL182 (channel/PILOT_LESSONS.md row 182; rule R19, 20 Dec 2026): this file is that lesson's check.
