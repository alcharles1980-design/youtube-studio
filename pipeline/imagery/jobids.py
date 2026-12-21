#!/usr/bin/env python3
"""jobids.py: unique job tags and an intent saved BEFORE launch, so a crash never launches a job twice or loses one (PILOT_LESSONS 203; R18k, 21 Dec 2026).

  new_tag(slug, stage)  -> "<slug>-<stage>-<UTC seconds>-<6 hex>" (minute tags collided and could not tell two launches apart)
  save_intent(path, tag, info)   write the tag and what it will run to a JSON file (atomic) BEFORE api.run_job
  intents(path)                  every saved intent
  already(api, labels)           jobs the account already has with these labels (so a restart finds what it launched)"""
import datetime, json, os, pathlib, re, secrets


_ISSUED = set()


def new_tag(slug, stage):
    while True:
        tag = _make(slug, stage)
        if tag not in _ISSUED: _ISSUED.add(tag); return tag


def _make(slug, stage):
    t = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')
    return f"{re.sub(r'[^a-z0-9]+', '', slug.lower())[:12]}-{re.sub(r'[^a-z0-9]+', '', stage.lower())[:8]}-{t}-{secrets.token_hex(3)}"


def intents(path):
    p = pathlib.Path(path)
    try: return json.loads(p.read_text()) if p.exists() else {}
    except ValueError: return {}


def save_intent(path, tag, info):
    p = pathlib.Path(path); d = intents(p); d[tag] = dict(info, saved_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    p.parent.mkdir(parents=True, exist_ok=True); tmp = p.with_name(f'.{p.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(d, indent=1)); os.replace(tmp, p); return d


def update_intent(path, tag, **kv):
    d = intents(path); d.setdefault(tag, {}).update(kv); p = pathlib.Path(path); tmp = p.with_name(f'.{p.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(d, indent=1)); os.replace(tmp, p); return d


def already(api, labels):
    """-> jobs whose labels contain every pair in `labels` (one list_jobs call; the caller filters)."""
    out = []
    for j in api.list_jobs():
        lab = getattr(j, 'labels', None) or {}
        if all(lab.get(k) == v for k, v in labels.items()): out.append(j)
    return out
