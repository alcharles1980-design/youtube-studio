#!/usr/bin/env python3
"""Where the chapter breaks of a SCENE film are, for the checks of what happens at a join (30 Dec 2026).

A scene film's page (built from visuals/SCENES.yaml) marks no paragraph with `chapter`, so seam_stills.py found 0 chapter breaks, made no seam
sheet and could never say HIGH, and final_check.py was given no chapter times: both passed without looking. The page does say where a chapter
opens: the builder fades that picture through dark (`tr: fade`, used for nothing else) and prints the chapter's name over its headline (`kick`).
What these checks find at a scene film's chapter break is ADVICE: it blocks nothing."""
import html, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render' / 'engine'))


def is_scene_page(beats):
    return any(o.get('k') == 'bgm' for b in beats for o in b.get('add', [])) and all('id' in b for b in beats)


def chapters(beats):
    """-> [dict(t0 (page clock), prev_t0, name, id)] of a scene page's chapter openings (never the page's first picture)."""
    out = []
    for n, b in enumerate(beats):
        kick = next((o['kick'] for o in b.get('add', []) if o.get('kick')), None)
        if n and (kick or any(o.get('k') == 'bgm' and o.get('tr') == 'fade' for o in b.get('add', []))):
            out.append(dict(t0=float(b['t0']), prev_t0=float(beats[n - 1]['t0']), name=html.unescape(kick or f'the section that opens at {b["id"]}'), id=b['id']))
    return out


def film_chapters(page, hook_s):
    """For the finished-file check: -> ([seconds in the film: the hook's end, then each chapter], True for a scene film)."""
    import chunks
    beats, paras = chunks.page_data(page)[:2]
    scene = is_scene_page(beats)
    starts = [c['t0'] for c in chapters(beats)] if scene else [p['t0'] for p in paras if p.get('chapter')]
    return [round(hook_s, 2)] + [round(hook_s + t, 2) for t in starts], scene


def not_judged(video, name):
    """A line for a check that reads spec.py, charts.py or panels.py, asked about a film that is filmed from visuals/SCENES.yaml; else None."""
    import scene_plan
    if not scene_plan.filmed(video): return None
    return (f'{name}: NOT JUDGED: this film is filmed from visuals/SCENES.yaml and this check reads spec.py and its drawing files, which describe '
            f'another film (not a PASS). What judges a scene film: contract_check.py --stage render (scene_drawn.py, TEXTFIT, SCENE-UNMEASURED).')
