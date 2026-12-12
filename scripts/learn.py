#!/usr/bin/env python3
"""The learning loop's digest step. Turns retros into memory, skill lessons, backlog counts and a work QUEUE.

    python scripts/learn.py                 process new retros, rebuild learning/QUEUE.md + REPORT.md
    python scripts/learn.py --check-urgent  as above; exit 3 if there are urgent items (used by the Stop hook)
    python scripts/learn.py --dry-run       show what would change, write nothing

It is idempotent: each retro id is processed once (learning/processed.txt, union-merged across branches).
Human or LLM work (rewriting a skill) is NOT done here; it goes to the QUEUE for skill-smith.
"""
import json, re, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
L = ROOT / "learning"
SKILLS = ROOT / ".claude/skills"
MEMORY = ROOT / "memory/MEMORY.md"
BACKLOG = SKILLS / "BACKLOG.md"
DRY = "--dry-run" in sys.argv
TODAY = date.today().isoformat()
changes = []

def norm(s): return re.sub(r"[^a-z0-9 ]+", "", s.lower()).strip()

def line_key(line):
    """The lesson text of a generated line: drop '- [ ] ', the date '… · ', and the trailing '_(branch, model)_'."""
    l = re.sub(r"^- (\[[ x]\] )?", "", line.strip())
    l = re.sub(r"_\([^)]*\)_\s*$", "", l)
    l = re.sub(r"\s+applied in v[\d.]+.*$", "", l)
    return l.split(" · ", 1)[1] if re.match(r"\d{4}-\d{2}-\d{2} · ", l) else l

def write(path, text):
    changes.append(str(path.relative_to(ROOT)))
    if not DRY:
        path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)

def append_under(path, heading, lines, keys=None):
    """Append lines under a '## heading' section (created if missing). A line is skipped when its key
    (default: the whole line) already appears in the file or earlier in this batch."""
    text = path.read_text() if path.exists() else ""
    have = {norm(line_key(l)) for l in text.splitlines()}
    keys = keys or [line_key(l) for l in lines]
    new, seen = [], set()
    for l, k in zip(lines, keys):
        nk = norm(k)
        if not nk or nk in seen or nk in have: continue
        seen.add(nk); new.append(l)
    if not new: return 0
    if f"## {heading}" not in text:
        text = text.rstrip() + f"\n\n## {heading}\n"
    idx = text.index(f"## {heading}") + len(f"## {heading}\n")
    nxt = text.find("\n## ", idx)
    insert_at = len(text) if nxt == -1 else nxt
    block = "".join(l + "\n" for l in new)
    text = text[:insert_at].rstrip("\n") + "\n" + block + text[insert_at:]
    write(path, text)
    return len(new)

# ---------- load ----------
retros = []
for f in sorted((L / "retros").glob("*.jsonl")):
    for line in f.read_text().splitlines():
        if line.strip():
            try: retros.append(json.loads(line))
            except json.JSONDecodeError: print(f"skip bad line in {f.name}")
processed_file = L / "processed.txt"
processed = set(processed_file.read_text().split()) if processed_file.exists() else set()
new = [r for r in retros if r["id"] not in processed]
# Corrections / gotchas already turned into a rule: skill-smith records them in RESOLVED.md as "- <text> :: <where> :: <date>"
resolved_file = L / "RESOLVED.md"
resolved = {norm(l[2:].split("::")[0]) for l in (resolved_file.read_text().splitlines() if resolved_file.exists() else []) if l.startswith("- ")}

def once_per_task(field, key=lambda x: x):
    """Count each item once per (branch, day), so re-recording within one task doesn't inflate repeats."""
    c = Counter()
    for k in {(r.get("branch"), r["utc"][:10], norm(key(x))) for r in retros for x in r.get(field, [])}:
        c[k[2]] += 1
    return c

# ---------- route NEW retros ----------
mem_lines, mem_keys, corr_lines, corr_keys, upstream, ideas = [], [], [], [], [], []
skill_lessons = defaultdict(list)
proc_counts = Counter(); seen_proc = set()
for r in new:
    tag = f"_({r.get('branch','?')}, {r.get('model','?')})_"
    for g in r.get("gotchas", []):
        mem_lines.append(f"- {r['utc'][:10]} · {g} {tag}"); mem_keys.append(g)
        if r.get("scope") == "general": upstream.append(f"- gotcha: {g}")
    for c in r.get("corrections", []):
        corr_lines.append(f"- {r['utc'][:10]} · {c} {tag}"); corr_keys.append(c)
    for fb in r.get("skill_feedback", []):
        if fb["result"] == "ok" and not fb.get("lesson"): continue
        line = f"- [ ] {r['utc'][:10]} · **{fb['result']}** · {fb.get('lesson','')}" + (f" → fix: {fb['fix']}" if fb.get("fix") else "") + f" {tag}"
        skill_lessons[fb["skill"]].append(line)
        if r.get("scope") == "general": upstream.append(f"- skill {fb['skill']}: {fb.get('lesson','')} → {fb.get('fix','')}")
    for p in r.get("procedures", []):
        key = (r.get("branch"), r["utc"][:10], norm(p["name"]))
        earlier = any((o.get("branch"), o["utc"][:10]) == key[:2] and o["id"] != r["id"] and o["id"] in processed
                      and any(norm(q["name"]) == key[2] for q in o.get("procedures", [])) for o in retros)
        if not earlier and key not in seen_proc:
            proc_counts[p["name"]] += 1
        seen_proc.add(key)
    for gi in r.get("guardrail_ideas", []):
        ideas.append(f"- [ ] {r['utc'][:10]} · {gi} {tag}")

if mem_lines: append_under(MEMORY, "Learnings (auto)", mem_lines, mem_keys)
if corr_lines: append_under(MEMORY, "Corrections from Albert (auto)", corr_lines, corr_keys)
for skill, lines in skill_lessons.items():
    target = SKILLS / skill / "LEARNINGS.md" if (SKILLS / skill / "SKILL.md").exists() else L / "external-skills" / f"{skill}.md"
    if not target.exists():
        write(target, f"# {skill}: lessons from use\nskill-smith folds unticked lines into the skill, then ticks them: `- [x] … applied in vX`.\n")
    append_under(target, "Lessons", lines)
if ideas: append_under(L / "GUARDRAIL_IDEAS.md", "Ideas", ideas)
if upstream: append_under(L / "UPSTREAM.md", "General lessons for the template", upstream)

# Backlog seen-counts: the Seen column starts with "N×"
if proc_counts and BACKLOG.exists():
    rows = BACKLOG.read_text().splitlines()
    names = {}
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.strip("|").split("|")]
        if row.startswith("|") and len(cells) >= 5 and cells[0] not in ("Candidate", "---") and not cells[0].startswith("-"):
            names[norm(cells[0])] = i
    for name, n in proc_counts.items():
        if norm(name) in names:
            i = names[norm(name)]; cells = [c.strip() for c in rows[i].strip("|").split("|")]
            m = re.match(r"(\d+)×", cells[1]); seen = (int(m.group(1)) if m else 1) + n
            cells[1] = f"{seen}× (last {TODAY})"
            rows[i] = "| " + " | ".join(cells) + " |"
        else:
            row = f"| {name} | {n}× (last {TODAY}) | ? | from retro | candidate |"
            done_at = next((j for j, r in enumerate(rows) if r.startswith("## Done")), len(rows))
            insert = done_at - 1 if done_at < len(rows) else len(rows)
            while insert > 0 and not rows[insert - 1].startswith("|"): insert -= 1
            rows.insert(insert, row); names = {**names, norm(name): insert}
    write(BACKLOG, "\n".join(rows) + "\n")

if new and not DRY:
    with processed_file.open("a") as fh: fh.write("".join(r["id"] + "\n" for r in new))

# ---------- build QUEUE from ALL state ----------
urgent, normal = [], []
for lf in list(SKILLS.glob("*/LEARNINGS.md")) + list((L / "external-skills").glob("*.md")):
    skill = lf.parent.name if lf.name == "LEARNINGS.md" else lf.stem
    open_lines = [l for l in lf.read_text().splitlines() if l.startswith("- [ ]")]
    fails = [l for l in open_lines if "**fail**" in l]
    where = "account-level skill (update via a .skill package)" if lf.parent.name == "external-skills" else f".claude/skills/{skill}"
    if fails: urgent.append(f"**fix skill `{skill}`**: {len(fails)} failure(s) not yet applied · {where}")
    elif len(open_lines) >= 3: normal.append(f"update skill `{skill}`: {len(open_lines)} lessons waiting · {where}")

all_corr = once_per_task("corrections")
for c, n in all_corr.items():
    if n >= 2 and c not in resolved: urgent.append(f"**repeated correction ×{n}**: \"{c}\". Add a rule (AGENTS.md / hook / skill step), then add `- {c} :: <where> :: <date>` to learning/RESOLVED.md")
all_got = once_per_task("gotchas")
for g, n in all_got.items():
    if n >= 2 and g not in resolved: normal.append(f"gotcha hit ×{n}: \"{g}\". Turn it into a guardrail or a skill step")
if BACKLOG.exists():
    for row in BACKLOG.read_text().split("## Done")[0].splitlines():
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) >= 5 and cells[-1] == "candidate":
            m = re.match(r"(\d+)×", cells[1])
            if m and int(m.group(1)) >= 2: normal.append(f"promote `{cells[0]}` to a skill (seen {m.group(1)}×)")
mem_n = MEMORY.read_text().count("\n") if MEMORY.exists() else 0
if mem_n > 130: normal.append(f"condense memory/MEMORY.md ({mem_n} lines; budget 150): merge duplicates, move resolved items to RESOLVED.md")
gi = L / "GUARDRAIL_IDEAS.md"
if gi.exists():
    for l in gi.read_text().splitlines():
        if l.startswith("- [ ]"): normal.append("guardrail idea: " + l[6:])

q = ["# Learning QUEUE (generated by scripts/learn.py; do not edit by hand)", f"Built {TODAY}. Owner: skill-smith.", "",
     "## Urgent (fix in the same session)"] + ([f"- {u}" for u in urgent] or ["- none"]) + \
    ["", "## Batched (nightly learn.yml, /learn, or weekly maintenance)"] + ([f"- {n}" for n in normal] or ["- none"])
write(L / "QUEUE.md", "\n".join(q) + "\n")

with_retro = len({r["branch"] for r in retros})
rep = [f"# Learning report ({TODAY})",
       f"- retros: {len(retros)} total, {len(new)} new this run · branches with retros: {with_retro}",
       f"- outcomes: " + ", ".join(f"{k} {v}" for k, v in Counter(r['outcome'] for r in retros).items()),
       f"- skills used: " + ", ".join(f"{k} {v}" for k, v in Counter(s for r in retros for s in r.get('skills_used', [])).most_common(10)),
       f"- corrections from Albert: {sum(all_corr.values())} ({sum(1 for n in all_corr.values() if n >= 2)} repeated)",
       f"- queue: {len(urgent)} urgent, {len(normal)} batched"]
write(L / "REPORT.md", "\n".join(rep) + "\n")

print(f"learn: {len(new)} new retro(s) · {len(urgent)} urgent · {len(normal)} batched · {'DRY RUN ' if DRY else ''}changed: {', '.join(sorted(set(changes))) or 'nothing'}")
if "--check-urgent" in sys.argv and urgent:
    sys.exit(3)
