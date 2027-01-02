#!/usr/bin/env python3
"""ARCHIVE: R18b, real archive pictures and footage with a licence record (Albert, 20 Dec 2026). Numbers: channel/imagery_targets.json "archive"; licences: channel/licences_allowed.yaml.

  python3 pipeline/qa/archive_sources.py content/<folder> [--stage render|upload] [--quiet]

The video's visuals/sources.yaml (schema: channel/SOURCES_YAML.md) has one row for each archive item:
  FAIL  an archive file (visuals/archive/<id>.*) with no row; a row missing url, title, author, licence, credit_line or date_fetched
  FAIL  a licence not in channel/licences_allowed.yaml (add it THERE, with a source, first)
  FAIL  a NASA logo or insignia used as a picture (kind logo / insignia, or logo / insignia / meatball / worm ... in the title), or a row that implies endorsement
  FAIL  a credit line missing from the package description (metadata.json "description"); at --stage render with no description yet this is a WARN, at upload a FAIL
  FAIL  a chapter whose scenes are tagged with a real_subject (scenes.py SCENE_TAGS 'real_subject', or the plan's real_subjects) with no archive item (row 'chapter')
  NOTE  such a chapter where a person is only named in on-screen words or a headline (the plan's named_only): nobody is shown, so a person decides (2 Jan 2027)
Strict (FAIL) for R18 videos; advisory for older ones."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip

ROOT = ip.ROOT
MEDIA = ('.jpg', '.jpeg', '.png', '.webp', '.mp4', '.mov', '.webm', '.tif', '.tiff')


def licences():
    d = ip.load_yaml(ROOT / 'channel/licences_allowed.yaml') or {}; out = {}
    for L in d.get('licences', []):
        for n in [L['id']] + list(L.get('names', [])): out[str(n).strip().lower()] = L['id']
    return out


def deny_rules():
    d = ip.load_yaml(ROOT / 'channel/licences_allowed.yaml') or {}
    return d.get('denied', []), [w.lower() for w in d.get('third_party_credit_words', [])]


def chapter_matches(item_ch, sec):
    if item_ch is None or not sec: return False
    s = str(item_ch).strip().lower(); sec = sec.strip().lower()
    return sec == s or (s.isdigit() and re.match(rf'chapter {s}\b', sec) is not None)


def analyse(items, files, plan_steps, description, stage='render', t=None, allowed=None):
    t = (t or ip.targets())['archive']; allowed = allowed if allowed is not None else licences(); fails, warns = [], []
    ids = {str(i.get('id')) for i in items}
    for f in files:
        if pathlib.Path(f).stem not in ids: fails.append(f'ARCHIVE: archive file {f} has no row in visuals/sources.yaml')
    for i in items:
        nm = i.get('id') or '(no id)'
        miss = [k for k in t['required_fields'] if not str(i.get(k) or '').strip()]
        if miss: fails.append(f'ARCHIVE: item {nm} is missing {", ".join(miss)}')
        lic = str(i.get('licence') or '').strip().lower()
        den, third = deny_rules(); blob = ' '.join(str(i.get(k) or '') for k in ('licence', 'url', 'author', 'credit_line'))
        hit = next((r for r in den if re.search(r['pattern'], blob, re.I)), None)
        if hit: fails.append(f'ARCHIVE: item {nm} is explicitly DENIED: {hit["reason"]}')
        elif lic in allowed and allowed[lic] == 'nasa-us-gov-public-domain' and (i.get('third_party') or any(w in (str(i.get('author') or '') + ' ' + str(i.get('credit_line') or '')).lower() for w in third)):
            fails.append(f'ARCHIVE: item {nm} is credited to a third party, so it is not NASA public domain; it needs its own allowed licence')
        elif lic and lic not in allowed: fails.append(f'ARCHIVE: item {nm} has the licence "{i.get("licence")}", which is not in channel/licences_allowed.yaml (add it there, with a source, first)')
        title = str(i.get('title') or '').lower()
        if str(i.get('kind', '')).lower() in t['forbidden_kinds'] or any(re.search(rf'\b{re.escape(w)}\b', title) for w in t['forbidden_title_words']):
            fails.append(f'ARCHIVE: item {nm} ("{i.get("title")}") is a logo or insignia; a NASA logo or insignia may not be used as a picture')
        if i.get('implies_endorsement') or re.search(r'endorse|approved by|sponsored by|in partnership with', str(i.get('credit_line') or ''), re.I):
            fails.append(f'ARCHIVE: item {nm} implies endorsement (nothing may imply NASA or any source endorses the video)')
        cl = str(i.get('credit_line') or '').strip()
        if cl:
            if description is None:
                (fails if stage == 'upload' else warns).append(f'ARCHIVE: no package description yet, so the credit line of {nm} was not checked in it')
            elif cl.lower() not in description.lower(): fails.append(f'ARCHIVE: the credit line of {nm} ("{cl[:60]}") is not in the package description')
    need, named = {}, {}
    for s in plan_steps:
        only = set(s.get('named_only') or []); shown = set(s.get('real_subjects') or []) - only; ch = s.get('chapter') or f'paragraph {s["p"]}'
        if shown: need.setdefault(ch, set()).update(shown)
        if only: named.setdefault(ch, set()).update(only)
    for ch, names in sorted(named.items()):
        names -= need.get(ch, set())
        if names and sum(1 for i in items if chapter_matches(i.get('chapter'), ch)) < t['min_items_per_real_subject_chapter']:
            warns.append(f'NOTE ARCHIVE: chapter "{ch}" only names {", ".join(sorted(names))} (on-screen words or headline; no picture shown or tagged as that person) and has no archive item: look that nobody is shown')
    for ch, subs in sorted(need.items()):
        n = sum(1 for i in items if chapter_matches(i.get('chapter'), ch))
        if n < t['min_items_per_real_subject_chapter']:
            fails.append(f'ARCHIVE: chapter "{ch}" shows real subjects ({", ".join(sorted(subs))}) but has {n} archive item(s); at least {t["min_items_per_real_subject_chapter"]} is needed')
    return fails, warns, f'ARCHIVE: {len(items)} archive item(s), {len(files)} file(s), {len(need)} chapter(s) with a real subject'


def run(video, stage='render', plan=None):
    v = pathlib.Path(video); sf = v / 'visuals/sources.yaml'
    d = ip.load_yaml(sf) or {}; items = d.get('items') or []
    ad = v / 'visuals/archive'; files = sorted(p.name for p in ad.iterdir() if p.suffix.lower() in MEDIA) if ad.is_dir() else []
    pl = plan or ip.plan(v); desc = None; md = v / 'metadata.json'
    if md.exists():
        try: desc = json.loads(md.read_text()).get('description') or None
        except ValueError: pass
    f, w, i = analyse(items, files, pl['steps'], desc, stage)
    if not sf.exists() and (files or any(set(s.get('real_subjects') or []) - set(s.get('named_only') or []) for s in pl['steps'])): f.insert(0, 'ARCHIVE: no visuals/sources.yaml (channel/SOURCES_YAML.md)')
    return f, w, i


if __name__ == '__main__':
    a = sys.argv[1:]; stage = a[a.index('--stage') + 1] if '--stage' in a else 'render'
    sys.exit(ip.run_cli('archive_sources', lambda v: run(v, stage), [x for x in a if x not in ('--stage', stage)]))

# Holds PILOT_LESSONS PL151 (channel/PILOT_LESSONS.md row 151; rule R18, 20 Dec 2026): this file is that lesson's check.
