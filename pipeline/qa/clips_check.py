#!/usr/bin/env python3
"""CLIPS: R18f, AI video clips (Albert, 20 Dec 2026). Numbers: channel/imagery_targets.json "clips"; models: channel/models_allowed.yaml.

  python3 pipeline/qa/clips_check.py content/<folder> [--quiet]

The video's visuals/clips.yaml (a list under `clips:`; each: id, scene, model, licence, cost_usd):
  FAIL  more than max_per_video (10) clips
  FAIL  a clip on a scene not tagged key_moment (SCENE_TAGS 'key_moment': True in visuals/scenes.py, or visuals/scene_tags.json)
  FAIL  a clip missing its model, licence or cost; a model not in channel/models_allowed.yaml; a licence that differs from the model's own licence there
No visuals/clips.yaml means no clips, which passes."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip


def models():
    d = ip.load_yaml(ip.ROOT / 'channel/models_allowed.yaml') or {}; out = {}
    for m in d.get('models', []):
        for n in [m['id']] + list(m.get('names', [])): out[str(n).strip().lower()] = m
    return out


def denied():
    d = ip.load_yaml(ip.ROOT / 'channel/models_allowed.yaml') or {}; out = {}
    for m in d.get('denied', []):
        for n in [m['id']] + list(m.get('names', [])): out[str(n).strip().lower()] = m.get('reason', '')
    return out


def denied_reason(model, den=None):
    return (den if den is not None else denied()).get(str(model or '').strip().lower())


def analyse(clips, tags, t=None, allowed=None):
    t = (t or ip.targets())['clips']; allowed = allowed if allowed is not None else models(); fails = []
    if len(clips) > t['max_per_video']: fails.append(f'CLIPS: {len(clips)} clips; at most {t["max_per_video"]} a video')
    for c in clips:
        nm = c.get('id') or '(no id)'
        miss = [k for k in t['required_fields'] if c.get(k) in (None, '')]
        if miss: fails.append(f'CLIPS: clip {nm} is missing {", ".join(miss)}')
        if not (tags.get(c.get('scene')) or {}).get(t['scene_tag']): fails.append(f'CLIPS: clip {nm} is on scene "{c.get("scene")}", which is not tagged {t["scene_tag"]} (clips only on key moments)')
        m = allowed.get(str(c.get('model') or '').strip().lower())
        if denied_reason(c.get('model')): fails.append(f'CLIPS: clip {nm} uses model "{c.get("model")}", which is explicitly DENIED ({denied_reason(c.get("model"))})')
        elif c.get('model') and not m: fails.append(f'CLIPS: clip {nm} uses model "{c.get("model")}", which is not in channel/models_allowed.yaml')
        elif m and c.get('licence') and str(c['licence']).lower() != str(m.get('licence', '')).lower(): fails.append(f'CLIPS: clip {nm} records licence "{c["licence"]}" but the allowed list has {m.get("licence")} for {m["id"]}')
    return fails, [], f'CLIPS: {len(clips)} clip(s) (the most allowed is {t["max_per_video"]})'


def run(video):
    d = ip.load_yaml(pathlib.Path(video) / 'visuals/clips.yaml') or {}
    return analyse(d.get('clips') or [], ip.scene_tags(video))


if __name__ == '__main__': sys.exit(ip.run_cli('clips_check', run))

# Holds PILOT_LESSONS PL154 (channel/PILOT_LESSONS.md row 154; rule R18, 20 Dec 2026): this file is that lesson's check.
