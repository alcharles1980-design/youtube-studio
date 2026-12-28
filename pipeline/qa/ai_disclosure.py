#!/usr/bin/env python3
"""DISCLOSURE: R18i, AI disclosure (20 Dec 2026). Any realistic AI scene that shows something that never happened, or alters a real event, sets `ai_disclosure: true` in the package
(metadata.json), and the upload sheet (UPLOAD.md) carries the line telling Albert to tick YouTube's "altered or synthetic content" box. Numbers/words: channel/imagery_targets.json "disclosure".

  python3 pipeline/qa/ai_disclosure.py content/<folder> [--stage render|upload] [--quiet]

A video NEEDS the disclosure when it has any AI video clip (visuals/clips.yaml), any scene tagged `realistic: true` (scenes.py SCENE_TAGS / scene_tags.json) that the plan shows,
or any job in visuals/jobs.yaml marked `realistic: true`.
  FAIL  it needs the disclosure and metadata.json has no `ai_disclosure: true`, or UPLOAD.md lacks the phrase "altered or synthetic content"
        (at --stage render with no metadata.json / UPLOAD.md yet this is a WARN, at upload a FAIL)
  WARN  ai_disclosure: true set while nothing in the video needs it (harmless; say why in the package)"""
import re, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip


def analyse(needs, meta, upload_text, stage='render', t=None):
    t = (t or ip.targets())['disclosure']; fails, warns = [], []
    if needs:
        for ok, msg in ((meta is not None and meta.get(t['flag']) is True, f'DISCLOSURE: {"; ".join(needs[:3])} but metadata.json has no {t["flag"]}: true' if meta is not None else 'DISCLOSURE: no metadata.json yet, so the ai_disclosure flag was not checked'),
                        (upload_text is not None and t['upload_phrase'] in upload_text.lower(), f'DISCLOSURE: UPLOAD.md lacks the line telling Albert to tick YouTube\'s "{t["upload_phrase"]}" box (add: {t["upload_line"]})' if upload_text is not None else 'DISCLOSURE: no UPLOAD.md yet, so its altered-content line was not checked')):
            if not ok: ((fails if stage == 'upload' or 'lacks' in msg or 'has no' in msg else warns)).append(msg)
    elif meta and meta.get(t['flag']) is True: warns.append('DISCLOSURE: ai_disclosure is set although no realistic AI scene or clip is recorded')
    return fails, warns, f'DISCLOSURE: {"needed (" + "; ".join(needs[:2]) + ")" if needs else "not needed"}'


# a line that answers No (or says not to tick) where UPLOAD.md speaks of YouTube's question
NO = re.compile(r"^[^\n]*?(?:altered or synthetic content|ai question)[^\n:?]*[:?][\s*\"']*no\b|(?:do not|don't|no need to) tick[^\n]*altered or synthetic", re.I | re.M)


def run(video, stage='render'):
    v = pathlib.Path(video); t = ip.targets()['disclosure']; needs = []
    clips = (ip.load_yaml(v / 'visuals/clips.yaml') or {}).get('clips') or []
    if clips: needs.append(f'{len(clips)} AI video clip(s)')
    import scene_plan
    scene = scene_plan.has(v)
    if scene:      # v5: realistic pictures are told apart by their credit, not by a scene tag
        made = {str(pic.get('file')) for _, _, pic, _ in scene_plan.pictures(v) if str(pic.get('credit') or '').strip().upper().startswith(('ILLUSTRATION', 'PAINTED PORTRAIT'))}
        if made: needs.append(f'{len(made)} AI-made realistic picture(s) credited ILLUSTRATION or PAINTED PORTRAIT')
    tags = ip.scene_tags(v); shown = {im for s in ip.plan(v)['steps'] for im in s.get('images', [])}
    real = sorted(x for x in shown if (tags.get(x) or {}).get(t['scene_tag']))
    if real: needs.append(f'{len(real)} realistic AI scene(s) ({", ".join(real[:3])})')
    if any(j.get('realistic') for j in (ip.load_yaml(v / 'visuals/jobs.yaml') or {}).get('jobs') or []): needs.append('a job marked realistic')
    meta = None
    if (v / t['metadata_file']).exists():
        try: meta = json.loads((v / t['metadata_file']).read_text())
        except ValueError: meta = {}
    up = (v / t['upload_sheet']).read_text().lower() if (v / t['upload_sheet']).exists() else None
    fails, warns, info = analyse(needs, meta, up, stage)
    if scene and needs and up and NO.search(up): fails.append(f'DISCLOSURE: {t["upload_sheet"]} answers No to the altered or synthetic content question, but the film shows realistic AI-made pictures: the answer is Yes')
    return fails, warns, info


if __name__ == '__main__':
    a = sys.argv[1:]; stage = a[a.index('--stage') + 1] if '--stage' in a else 'render'
    sys.exit(ip.run_cli('ai_disclosure', lambda v: run(v, stage), [x for x in a if x not in ('--stage', stage)]))

# Holds PILOT_LESSONS PL155 (channel/PILOT_LESSONS.md row 155; rule R18, 20 Dec 2026): this file is that lesson's check.
