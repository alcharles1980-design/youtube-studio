#!/usr/bin/env python3
"""Reads .agent-team.yaml: the ADAPTER that tells the template where an existing repo already keeps things.

A mature repo often has its own handover file, decisions log, session script and tests. The adapter maps the
template's continuity layers onto them, so nothing is duplicated and the repo's own checks keep running.

    python scripts/adapter.py get <key>        print one value ('' if unset), e.g. session_start
    python scripts/adapter.py show             print the whole mapping
    python scripts/adapter.py check            validate the file (exit 1 on unknown keys / bad types)

Keys (all optional):
  project          folder name under projects/
  public           true for public repos (install with --public)
  state_file       layer 3, project truth, e.g. HANDOVER.md        (default: projects/<project>/STATE.md)
  decisions_file   layer 4, decisions log, e.g. DECISIONS.md       (default: memory/DECISIONS.md)
  learnings_file   the repo's own "faster ways" notes              (default: memory/MEMORY.md)
  native_learning  one line: where this repo files its own findings (e.g. a post-review error catalogue)
  session_start    command run at session start, output shown to the agent
  session_end      command that must pass before a hand-off
  ci_setup         shell lines run in CI before `test`
  test             the repo's own test command (run in CI by scripts/repo_ci.sh)
  allow_main_push  true if this repo's workflow pushes straight to main (the pre-push hook then allows it)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / ".agent-team.yaml"
KEYS = {"project": str, "public": bool, "state_file": str, "decisions_file": str, "learnings_file": str,
        "native_learning": str, "session_start": str, "session_end": str, "ci_setup": str, "test": str,
        "allow_main_push": bool}

def load():
    if not FILE.exists():
        return {}
    try:
        import yaml
    except ImportError:
        return {}
    return yaml.safe_load(FILE.read_text()) or {}

def defaults(d):
    p = d.get("project", "")
    d.setdefault("state_file", f"projects/{p}/STATE.md" if p else "")
    d.setdefault("decisions_file", "memory/DECISIONS.md")
    d.setdefault("learnings_file", "memory/MEMORY.md")
    return d

def main(argv):
    cmd = argv[1] if len(argv) > 1 else "show"
    d = load()
    if cmd == "check":
        bad = [f"unknown key: {k}" for k in d if k not in KEYS]
        bad += [f"{k} should be {t.__name__}" for k, t in KEYS.items() if k in d and d[k] is not None and not isinstance(d[k], t)]
        for b in bad: print(b)
        print(f"adapter: {len(d)} keys · {len(bad)} problems")
        return 1 if bad else 0
    d = defaults(d)
    if cmd == "get":
        v = d.get(argv[2], "")
        print("true" if v is True else "false" if v is False else (v or ""))
        return 0
    for k in KEYS:
        if d.get(k) not in (None, ""): print(f"{k}: {d[k]}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
