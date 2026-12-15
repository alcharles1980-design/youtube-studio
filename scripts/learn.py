#!/usr/bin/env python3
"""The learning loop's digest step. Turns retros into memory, skill lessons, backlog counts and a work QUEUE.

    python scripts/learn.py                 process new retros, rebuild learning/QUEUE.md + REPORT.md
    python scripts/learn.py --check-urgent  as above; exit 3 if there are urgent items (used by the Stop hook)
    python scripts/learn.py --dry-run       show what would change, write nothing
    python scripts/learn.py --help          this text, and nothing else (a flag it does not know is refused: it used to run and rewrite files)

Setup review, 14 Dec 2026 (review 03, 02, post-mortem N18): it also
  - collects into evals/INBOX.md, one deduplicated row each, the "Suggestion" line (line 6) of every content/*/handoff/*.md and of every saved review in
    content/*/audits/, every NEW retro correction and every guardrail idea;
  - sees a REPEATED correction by flaw ID (P26, F29 ...) and by meaning ("too slow" said two ways), not by identical wording;
  - files Albert's corrections VERBATIM in memory/CORRECTIONS.md (no line limit), each with its source; a line that did not come from Albert in this repo's
    session (an imported retro, or a retro that gives no source) is filed there as "unverified, from <source>", never as his;
  - keeps memory/MEMORY.md under its 150-line limit by moving the oldest automatic lines to memory/ARCHIVE.md.

It is idempotent: each retro id is processed once (learning/processed.txt, union-merged across branches).
Human or LLM work (rewriting a skill) is NOT done here; it goes to the QUEUE for skill-smith.
"""
import sys
if any(a in ("-h", "--help") for a in sys.argv[1:]): print(__doc__); sys.exit(0)
_known = {"--check-urgent", "--dry-run"}
_bad = [a for a in sys.argv[1:] if a not in _known]
if _bad: print(f"learn: unknown option {_bad[0]!r}. Options: --check-urgent, --dry-run, --help", file=sys.stderr); sys.exit(2)
import json, re
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import clock
L = ROOT / "learning"
SKILLS = ROOT / ".claude/skills"
MEMORY = ROOT / "memory/MEMORY.md"
BACKLOG = SKILLS / "BACKLOG.md"
DRY = "--dry-run" in sys.argv
TODAY = clock.today().isoformat()          # Albert's day (US Eastern), not the machine's or UTC
changes = []

MEMORY_LIMIT = 150           # tests/check_repo.py fails above this; learn.py keeps the file at MEMORY_KEEP or fewer
MEMORY_KEEP = 140
CORRECTIONS = ROOT / "memory/CORRECTIONS.md"
ARCHIVE = ROOT / "memory/ARCHIVE.md"

def day_of(r):
    """Albert's day for a retro: its `day` field, else its UTC time converted to US Eastern."""
    if r.get("day"): return r["day"]
    try: return datetime.fromisoformat(r["utc"]).astimezone(clock.TZ).date().isoformat()
    except (ValueError, KeyError): return r.get("utc", "")[:10]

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

def flaw_ids(text):
    return [m for m in re.findall(r"\b([A-Z]\d{1,2})\b", text) if m not in ("A1", "A2", "A3")]

def correction_source(r, text):
    """Who said it. 'albert' only for a retro written in this repo's session (not an imported one) that names Albert as the source; anything else is
    'unverified, from <source>' and is never filed as Albert's (review 02 finding 4: a line pasted from an outside AI's retro landed under "Corrections from Albert")."""
    src = (r.get("correction_sources") or {}).get(text)
    if r.get("external"): return f"unverified, from an imported retro (model {r.get('model','?')}, branch {r.get('branch','?')})"
    if not src: return "unverified, from a retro that gives no source"
    return "albert" if src == "albert" else f"unverified, from {src}"

# Meaning-level keys (setup review, 14 Dec 2026; review 03 finding 3): "too slow" said two ways is one correction.
CONCEPTS = [("pace-slow", r"\b(too slow|slow(er|ly)?|sluggish|drags?|dragging|not fast enough|too less|too little)\b"),
            ("pace-fast", r"\b(too fast|too quick|rushed|hurried|doesn.?t let|does not let)\b"),
            ("not-captivating", r"(captivat|not interesting|boring|dull|engagement)"),
            ("not-joined", r"(not joined|joined up|choppy|pasted|sentence by sentence|sentences being spoken|one sentence at a time|stitched)"),
            ("repeats", r"\b(repeats?|repeated|twice|said again|same (date|fact|word))\b"),
            ("off-screen", r"(to scale|off the screen|runs? off|out of (the )?frame|cut off|off the edge)"),
            ("logo", r"\blogos?\b"),
            ("rules-ignored", r"(already (gone over|done|said|told)|gone over (this )?already|should not have happened|i (already )?said)"),
            ("stale", r"\b(stale|old version|outdated|not updated|out of date)\b")]

def keys_of(text):
    ks = {"id:" + i.lower() for i in flaw_ids(text)}
    ks |= {"concept:" + n for n, pat in CONCEPTS if re.search(pat, text, re.I)}
    ks.add("text:" + norm(text))
    return ks

def correction_clusters():
    """All corrections of all retros, grouped by shared key (flaw ID, concept or identical wording). -> [(tasks set, [texts], keys)] ; each task counted once
    per (branch, day) however many times it was recorded."""
    items = []
    for r in retros:
        for c in r.get("corrections", []):
            if norm(c): items.append(((r.get("branch"), day_of(r)), c, keys_of(c), correction_source(r, c)))
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    first = {}
    for i, it in enumerate(items):
        for k in it[2]:
            if k in first: parent[find(i)] = find(first[k])
            else: first[k] = i
    groups = defaultdict(list)
    for i in range(len(items)): groups[find(i)].append(items[i])
    return [({g[0] for g in grp}, [g[1] for g in grp], set().union(*[g[2] for g in grp]), [g[3] for g in grp]) for grp in groups.values()]

def once_per_task(field, key=lambda x: x):
    """Count each item once per (branch, day), so re-recording within one task doesn't inflate repeats."""
    c = Counter()
    for k in {(r.get("branch"), day_of(r), norm(key(x))) for r in retros for x in r.get(field, [])}:
        c[k[2]] += 1
    return c

# ---------- route NEW retros ----------
mem_lines, mem_keys, corr_lines, corr_keys, upstream, ideas, inbox_new = [], [], [], [], [], [], []
skill_lessons = defaultdict(list)
proc_counts = Counter(); seen_proc = set()
for r in new:
    tag = f"_({r.get('branch','?')}, {r.get('model','?')})_"
    for g in r.get("gotchas", []):
        mem_lines.append(f"- {day_of(r)} · {g} {tag}"); mem_keys.append(g)
        if r.get("scope") == "general": upstream.append(f"- gotcha: {g}")
    for c in r.get("corrections", []):
        src = correction_source(r, c)
        corr_lines.append(f"- {day_of(r)} · {c}" + ("" if src == "albert" else f" _({src})_") + f" _(retro {r['id']}, {r.get('branch','?')})_"); corr_keys.append(c)
        inbox_new.append(dict(source=f"retro {r['id']} (correction)", agent="-", suggestion=("" if src == "albert" else f"[{src}] ") + c.strip()[:400], flaw=(flaw_ids(c)[:1] or ["NEW"])[0]))
    for fb in r.get("skill_feedback", []):
        if fb["result"] == "ok" and not fb.get("lesson"): continue
        line = f"- [ ] {day_of(r)} · **{fb['result']}** · {fb.get('lesson','')}" + (f" → fix: {fb['fix']}" if fb.get("fix") else "") + f" {tag}"
        skill_lessons[fb["skill"]].append(line)
        if r.get("scope") == "general": upstream.append(f"- skill {fb['skill']}: {fb.get('lesson','')} → {fb.get('fix','')}")
    for p in r.get("procedures", []):
        key = (r.get("branch"), day_of(r), norm(p["name"]))
        earlier = any((o.get("branch"), day_of(o)) == key[:2] and o["id"] != r["id"] and o["id"] in processed
                      and any(norm(q["name"]) == key[2] for q in o.get("procedures", [])) for o in retros)
        if not earlier and key not in seen_proc:
            proc_counts[p["name"]] += 1
        seen_proc.add(key)
    for gi in r.get("guardrail_ideas", []):
        ideas.append(f"- [ ] {day_of(r)} · {gi} {tag}")
        inbox_new.append(dict(source=f"retro {r['id']} (guardrail idea)", agent="-", suggestion=gi.strip()[:400], flaw=(flaw_ids(gi)[:1] or ["NEW"])[0]))

if mem_lines: append_under(MEMORY, "Learnings (auto)", mem_lines, mem_keys)
if corr_lines:
    mine = [l for l in corr_lines if "unverified" not in l]; other = [l for l in corr_lines if "unverified" in l]
    if mine: append_under(CORRECTIONS, "Corrections from Albert", mine, [k for k, l in zip(corr_keys, corr_lines) if "unverified" not in l])
    if other: append_under(CORRECTIONS, "Unverified: not shown to come from Albert", other, [k for k, l in zip(corr_keys, corr_lines) if "unverified" in l])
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

# ---------- the coach inbox (evals/INBOX.md): suggestions arrive by themselves, one deduplicated row each ----------
def suggestion_of(line):
    m = re.match(r"^\W*(?:6\.\s*)?\W*Suggestion:?\W*\s*(.+?)\s*$", line, re.I)
    if not m: return None
    t = m.group(1).strip().strip("*").strip()
    if not t or t.startswith("<") or re.match(r"^(none|n/a|-)\.?\b", t, re.I) or "(from 15 Dec 2026)" in t: return None
    return t[:400]

def agent_of_file(name):
    m = re.match(r"\d+-([a-z-]+?)-to-", name)
    if m: return m.group(1)
    for k, a in (("scorecard", "cold-reviewer"), ("fact_review", "fact-checker"), ("value_review", "cold-reviewer"), ("pictures_review", "cold-reviewer"), ("compliance", "compliance-officer")):
        if k in name: return a
    return "-"

_inbox_line = "unchanged"
try:
    import evals
    for f in sorted(ROOT.glob("content/*/handoff/*.md")) + sorted(ROOT.glob("content/*/audits/*.md")):
        if "/_rejected/" in str(f) or "/_template" in str(f) or f.name.startswith("_"): continue
        for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            sg = suggestion_of(line)
            if sg: inbox_new.append(dict(source=f"{f.relative_to(ROOT)} line {n}", agent=agent_of_file(f.name), suggestion=sg, flaw=(flaw_ids(sg)[:1] or ["NEW"])[0]))
    added = 0
    for it in inbox_new:
        if DRY:
            if not any(evals._norm(r["suggestion"]) == evals._norm(it["suggestion"]) for r in evals._inbox_rows()): added += 1
        elif evals.inbox_add(**it): added += 1
    if added: changes.append("evals/INBOX.md")
    _inbox_line = f"{added} new row(s) from handoff notes, saved reviews, corrections and guardrail ideas"
except Exception as e:           # a broken inbox must not stop the digest
    _inbox_line = f"not updated ({type(e).__name__}: {str(e)[:60]})"

# ---------- keep memory/MEMORY.md under its limit: the oldest automatic lines move to memory/ARCHIVE.md ----------
def roll_memory():
    if not MEMORY.exists(): return 0
    lines = MEMORY.read_text().split("\n")
    if len(lines) <= MEMORY_LIMIT - 5: return 0
    auto_heads = [i for i, l in enumerate(lines) if l.startswith("## ") and "(auto)" in l]
    cand = []
    for h in auto_heads:
        j = h + 1
        while j < len(lines) and not lines[j].startswith("## "):
            if re.match(r"- \d{4}-\d\d-\d\d · ", lines[j]): cand.append(j)
            j += 1
    cand.sort(key=lambda i: re.match(r"- (\d{4}-\d\d-\d\d)", lines[i]).group(1))
    move = cand[:max(0, len(lines) - MEMORY_KEEP)]
    if not move: return 0
    moved = [lines[i] for i in move]
    keep = [l for i, l in enumerate(lines) if i not in set(move)]
    write(ARCHIVE, (ARCHIVE.read_text().rstrip("\n") + "\n" if ARCHIVE.exists() else "# Archive: automatic memory lines moved out of MEMORY.md (oldest first; learn.py)\n\n") + "\n".join(moved) + "\n")
    write(MEMORY, "\n".join(keep))
    return len(moved)
_rolled = roll_memory()

# ---------- build QUEUE from ALL state ----------
urgent, normal = [], []
for lf in list(SKILLS.glob("*/LEARNINGS.md")) + list((L / "external-skills").glob("*.md")):
    skill = lf.parent.name if lf.name == "LEARNINGS.md" else lf.stem
    open_lines = [l for l in lf.read_text().splitlines() if l.startswith("- [ ]")]
    fails = [l for l in open_lines if "**fail**" in l]
    where = "account-level skill (update via a .skill package)" if lf.parent.name == "external-skills" else f".claude/skills/{skill}"
    if fails: urgent.append(f"**fix skill `{skill}`**: {len(fails)} failure(s) not yet applied · {where}")
    elif len(open_lines) >= 3: normal.append(f"update skill `{skill}`: {len(open_lines)} lessons waiting · {where}")

clusters = correction_clusters()
resolved_ids = {norm(k) for k in resolved}
def is_resolved(keys, texts):
    return any(norm(t) in resolved for t in texts) or any(norm(k.split(":", 1)[1]) in resolved_ids for k in keys if not k.startswith("text:"))
all_corr = Counter({norm(t[0]): len(tasks) for tasks, t, _, _ in clusters})
for tasks, texts, keys, srcs in sorted(clusters, key=lambda c: -len(c[0])):
    if len(tasks) >= 2 and not is_resolved(keys, texts):
        why = ", ".join(sorted(k.split(":", 1)[1] for k in keys if not k.startswith("text:"))) or "same words"
        urgent.append(f"**repeated correction ×{len(tasks)}** ({why}): \"{texts[0][:160]}\". Add a rule (AGENTS.md / hook / skill step / a check), then add `- <the text or its flaw ID> :: <where> :: <date>` to learning/RESOLVED.md")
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
if mem_n > MEMORY_KEEP: normal.append(f"condense memory/MEMORY.md ({mem_n} lines; budget 150): merge duplicates, move resolved items to RESOLVED.md")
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
       f"- corrections: {sum(len(c[1]) for c in clusters)} recorded, {len(clusters)} different ({sum(1 for c in clusters if len(c[0]) >= 2)} repeated across tasks, by flaw ID or meaning)",
       f"- evals/INBOX.md: " + (_inbox_line if "_inbox_line" in globals() else "not read"),
       f"- queue: {len(urgent)} urgent, {len(normal)} batched"]
write(L / "REPORT.md", "\n".join(rep) + "\n")

print(f"learn: {len(new)} new retro(s) · {len(urgent)} urgent · {len(normal)} batched · {'DRY RUN ' if DRY else ''}changed: {', '.join(sorted(set(changes))) or 'nothing'}")
if "--check-urgent" in sys.argv and urgent:
    sys.exit(3)
