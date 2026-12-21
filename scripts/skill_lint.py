#!/usr/bin/env python3
"""Keeps skills healthy: run in CI and by skill-smith. Exit 1 on errors; warnings only print.

Checks every .claude/skills/<name>/SKILL.md:
  errors:   name and description front matter, name matches the folder, description under 1024 chars
  warnings: version present · last_verified within 60 days · under 200 lines · has a Gotchas section ·
            fewer than 5 unapplied lessons in LEARNINGS.md · listed in INDEX.md
"""
import re, sys
from datetime import date, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import today as _today      # Albert's date (US Eastern), not the machine's

ROOT = Path(__file__).resolve().parent.parent
SK = ROOT / ".claude/skills"
index = (SK / "INDEX.md").read_text() if (SK / "INDEX.md").exists() else ""
errors, warns = [], []
for f in sorted(SK.glob("*/SKILL.md")):
    name = f.parent.name
    text = f.read_text()
    fm = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not fm: errors.append(f"{name}: no front matter"); continue
    meta = dict(re.findall(r"^([a-z_]+):\s*(.*)$", fm.group(1), re.M))
    if meta.get("name") != name: errors.append(f"{name}: name '{meta.get('name')}' does not match the folder")
    d = meta.get("description", "")
    if not d: errors.append(f"{name}: missing description")
    elif len(d) > 1024: errors.append(f"{name}: description over 1024 chars")
    if "version" not in meta: warns.append(f"{name}: no version")
    lv = meta.get("last_verified")
    if lv:
        try:
            if (_today() - datetime.strptime(lv, "%Y-%m-%d").date()).days > 60: warns.append(f"{name}: last_verified {lv} is over 60 days old. Re-run its test cases")
        except ValueError: warns.append(f"{name}: bad last_verified '{lv}'")
    if text.count("\n") > 200: warns.append(f"{name}: {text.count(chr(10))} lines. Move detail into reference/")
    if "gotcha" not in text.lower(): warns.append(f"{name}: no Gotchas section")
    lf = f.parent / "LEARNINGS.md"
    if lf.exists():
        n = sum(1 for l in lf.read_text().splitlines() if l.startswith("- [ ]"))
        if n >= 5: warns.append(f"{name}: {n} unapplied lessons. Run skill-smith")
    if f"| {name} |" not in index: warns.append(f"{name}: not in INDEX.md")
for w in warns: print("warn ", w)
for e in errors: print("ERROR", e)
print(f"skill_lint: {len(list(SK.glob('*/SKILL.md')))} skills · {len(errors)} errors · {len(warns)} warnings")
sys.exit(1 if errors else 0)
