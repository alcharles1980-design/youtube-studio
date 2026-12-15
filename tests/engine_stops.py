"""Reads `scripts/engine.py check` and says which STOP brakes are a FAULT in the repo (setup review, 14 Dec 2026, team-design finding 3):
the repo check stayed green while `engine.py next` said WAIT on the pilot, because it looked for an old message text.
A STOP is fine when it is waiting on Albert (his open question is listed) or carries the engine's visible legacy exception; a
budget or work-in-progress STOP (no video folder) is the state of the work, not a fault in the files. Anything else is a fault.

Input the engine should give (builder A, `engine.py check --json`; the check reads this first and falls back to the text lines):
  {"brakes": [{"level": "STOP", "code": "approval-no-word", "folder": "2026-12-12-x" or null, "message": "...",
               "waiting_on_albert": true|false, "legacy_exception": true|false}]}
Codes (not message text) are what a check may match on. Without JSON, the text lines `STOP  <folder>: <message>` are read, and a STOP on a
video counts as waiting only when `engine.py next --json` lists that video under waiting_on_albert AND the STOP is not about an approval
ticked without his word (that one is a fault whoever is waiting)."""
import json, re

FOLDER = re.compile(r'^(\d{4}-\d{2}-\d{2}-[a-z0-9-]+)')


def parse(check_json_text, check_text):
    """-> list of dicts (level, code, folder, message, waiting_on_albert (None when unknown), legacy_exception)."""
    try:
        data = json.loads(check_json_text)
        out = []
        for b in data['brakes']:
            out.append(dict(level=b['level'], code=b.get('code'), folder=b.get('folder'), message=b.get('message', ''),
                            waiting_on_albert=b.get('waiting_on_albert'), legacy_exception=bool(b.get('legacy_exception'))))
        return out
    except (ValueError, KeyError, TypeError):
        pass
    out = []
    for line in check_text.splitlines():
        m = re.match(r'^(STOP|WARN)\s+(.*)$', line)
        if not m: continue
        f = FOLDER.match(m.group(2))
        out.append(dict(level=m.group(1), code=None, folder=f.group(1) if f else None, message=m.group(2), waiting_on_albert=None, legacy_exception=False))
    return out


def faults(brakes, waiting_folders):
    """-> list of fault lines for the repo check."""
    bad = []
    for b in brakes:
        if b['level'] != 'STOP' or b['legacy_exception'] or b['folder'] is None: continue
        if b['waiting_on_albert'] is True: continue
        if b['waiting_on_albert'] is None and b['folder'] in waiting_folders and not re.search(r'approval ticked|without albert|only albert', b['message'], re.I): continue
        tag = f"[{b['code']}] " if b['code'] else ''
        bad.append(f"engine STOP is not waiting on Albert and has no legacy exception: {tag}{b['message'][:200]} (python3 scripts/engine.py check)")
    return bad


def waiting(next_json_text):
    try: return {f for f, _ in json.loads(next_json_text).get('waiting_on_albert', [])}
    except (ValueError, TypeError, AttributeError): return set()
