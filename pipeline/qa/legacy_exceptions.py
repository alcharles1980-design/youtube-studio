"""Declared exceptions for a video that was finished BEFORE a gate existed (review C 5, 14 Dec 2026).

The Buffett pilot (version 6) is Albert's approved benchmark and is not uploaded yet, so Albert may ask for a change and it must stay rebuildable.
Gates added on 14 Dec 2026 would stop it: the build counts sentences against picture steps, the number-hold check wants declared holds,
and the voice check allows 0.5 s. A video lists each known difference in ONE small file inside its own folder, content/<video>/legacy_exceptions.json:

  {"video": "<folder name>", "exceptions": [
     {"check": "build_step_count", "paragraph": 27, "spec_entry": 18, "sentences": 4, "steps": 3, "what": "...",
      "reason": "rendered and approved as version 6 on 13 Dec 2026", "date": "13 Dec 2026"}, ...]}

Every use is printed as a NOTE on every run. An exception matches only the exact figures it declares (the paragraph and both counts, the
difference in seconds), so a changed script is stopped again, and a NEW video has no such file, so it is stopped. tests/test_pipeline_pilot.py
pins the pilot's file to exactly its present entries: nobody can add an exception quietly. Checks that may be excepted: CHECKS below.
The file is honoured ONLY for the folder it is pinned to: its "video" must equal the name of the folder it sits in (final fixes G17, 15 Dec 2026), or the run stops.
usage: python3 pipeline/qa/legacy_exceptions.py content/<video>     (prints the entries)"""
import json, pathlib, sys

FILE = 'legacy_exceptions.json'
CHECKS = {'build_step_count': ('paragraph', 'spec_entry', 'sentences', 'steps'),
          'number_holds': (),
          'voice_length': ('part', 'allow_diff_s')}
REQUIRED = ('check', 'what', 'paragraph', 'reason', 'date')


def load(video_dir):
    """The video's declared exceptions ([] when it has no file). A malformed file stops the run: an exception must be read exactly."""
    p = pathlib.Path(video_dir) / FILE
    if not p.exists(): return []
    try: d = json.load(open(p))
    except ValueError as e: raise SystemExit(f'LEGACY: {p} is not valid JSON ({e})')
    ex = d.get('exceptions') if isinstance(d, dict) else None
    here = pathlib.Path(video_dir).resolve().name
    if isinstance(d, dict) and d.get('video') != here: raise SystemExit(f'LEGACY: {p} is pinned to the video {d.get("video")!r} but sits in the folder {here!r}: declared differences are honoured only in the folder they are pinned to (final fixes G17); a new video that copies this file is stopped')
    if not isinstance(ex, list): raise SystemExit(f'LEGACY: {p} must be {{"video": ..., "exceptions": [...]}}')
    for i, e in enumerate(ex):
        miss = [k for k in REQUIRED + CHECKS.get(e.get('check'), ('?',)) if k not in e]
        if e.get('check') not in CHECKS or miss: raise SystemExit(f'LEGACY: {p} entry {i}: check must be one of {sorted(CHECKS)} and carry {list(REQUIRED)} plus its figures (missing {miss})')
        if not all(str(e[k]).strip() for k in ('what', 'reason', 'date')): raise SystemExit(f'LEGACY: {p} entry {i}: what, reason and date must say something')
    return ex


def match(video_dir, check, **want):
    """The declared exception for `check` whose figures equal `want` exactly, or None."""
    for e in load(video_dir):
        if e['check'] == check and all(e.get(k) == v for k, v in want.items()): return e
    return None


def note(e):
    return f"NOTE legacy exception ({e['check']}{', paragraph ' + str(e['paragraph']) if e['paragraph'] is not None else ''}): {e['what']} | reason: {e['reason']} | declared {e['date']}"


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    for e in load(sys.argv[1]): print(note(e))
