#!/usr/bin/env python3
"""The learning loop's digest step. Turns retros into memory, skill lessons, backlog counts and a work QUEUE.

    python scripts/learn.py                 process new retros, rebuild learning/QUEUE.md + REPORT.md
    python scripts/learn.py --check-urgent  as above; exit 3 if there are urgent items (used by the Stop hook)
    python scripts/learn.py --dry-run       show what would change, write nothing
    python scripts/learn.py --verify-corrections   check every line under "Albert's exact words" against its source file (exit 1 on a problem); writes nothing
    python scripts/learn.py --help          this text, and nothing else (a flag it does not know is refused: it used to run and rewrite files)

Setup review, 14-15 Dec 2026 (reviews 03, 02, B; post-mortem N18; round 2):
  - collects into evals/INBOX.md, one row per lesson (a suggestion whose flaw id, or whose words, already match a row is not added again), the "Suggestion"
    line of every content/*/handoff/*.md and of every saved review in content/*/audits/, every NEW retro correction and every guardrail idea; each row has
    a due date (filed + 7 days); an open row past its date goes to the queue as Urgent;
  - every correction in a retro carries a flaw id (an existing one, or NEW). A REPEAT is the same id on two tasks (exact), or two corrections whose content
    words overlap strongly (a plain word-overlap score, no outside service). The queue line is "repeated correction x<N>: <id>" (Urgent): the check for that
    flaw failed or does not exist. Add the check, then a line to learning/RESOLVED.md;
  - memory/CORRECTIONS.md has three parts: "Albert's exact words" (only a correction given with --correction-from albert AND a --source that names a repo
    path and line that really quotes the words), "What Albert said, in our words (his exact words were not saved)", and "Not from Albert" (an outside AI,
    another model, an imported retro, or no source). `--verify-corrections` re-checks every exact-words line against its source file;
  - keeps memory/MEMORY.md under its 150-line limit by moving the oldest DATED automatic lines to memory/ARCHIVE.md (MEMORY.md points there in its first lines).

It is idempotent: each retro id is processed once (learning/processed.txt, union-merged across branches).
Human or LLM work (rewriting a skill) is NOT done here; it goes to the QUEUE for skill-smith.
"""
import sys
if any(a in ("-h", "--help") for a in sys.argv[1:]): print(__doc__); sys.exit(0)
_known = {"--check-urgent", "--dry-run", "--verify-corrections"}
_bad = [a for a in sys.argv[1:] if a not in _known]
if _bad: print(f"learn: unknown option {_bad[0]!r}. Options: --check-urgent, --dry-run, --verify-corrections, --help", file=sys.stderr); sys.exit(2)
import json, re
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import clock, evals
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
    # a file counts as changed only when its content would differ (--dry-run then answers "would anything change?" truthfully; handoff_check.py reads that answer)
    if path.exists() and path.read_text() == text: return
    changes.append(str(path.relative_to(ROOT)))
    if not DRY:
        path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)

near_dups = []        # (file, lesson, the line already there) skipped by the word-overlap check; printed at the end, never dropped silently

def append_under(path, heading, lines, keys=None, fuzzy=False):
    """Append lines under a '## heading' section (created if missing). A line is skipped when its key
    (default: the whole line) already appears in the file or earlier in this batch. fuzzy=True (memory/MEMORY.md, 17 Dec 2026: the same
    gotcha had been filed five times in other words) also skips a line whose words strongly overlap a line already there (evals.similar)."""
    text = path.read_text() if path.exists() else ""
    have = {norm(line_key(l)) for l in text.splitlines()}
    have_lines = [line_key(l) for l in text.splitlines() if l.startswith("- ")]
    keys = keys or [line_key(l) for l in lines]
    new, seen, seen_keys = [], set(), []
    for l, k in zip(lines, keys):
        nk = norm(k)
        if not nk or nk in seen or nk in have: continue
        if fuzzy:
            twin = next((h for h in have_lines + seen_keys if evals.similar(h, k)), None)
            if twin: near_dups.append((str(path.relative_to(ROOT)), k, twin)); continue
        seen.add(nk); seen_keys.append(k); new.append(l)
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
    """The real flaw ids in a text, in the order they are first mentioned (17 Dec 2026: was alphabetical, and any capital + digits counted)."""
    return evals.flaw_list(text)

def correction_flaw(r, text):
    """The flaw id the retro gives this correction (an existing id or NEW). An older retro gives none: the first id named in the words, else NEW."""
    f = (r.get("correction_flaws") or {}).get(text)
    if f: return f
    return (flaw_ids(text)[:1] or ["NEW"])[0]

# ---------- where a correction is filed (memory/CORRECTIONS.md has three parts) ----------
import retro as retro_mod      # H_EXACT and ALBERT_PLACE live there: one constant, read by the append-only test too
H_EXACT = retro_mod.H_EXACT
H_OURS = "What Albert said, in our words (his exact words were not saved)"
H_NOT = "Not from Albert"
BARRED = ("learning/", "memory/CORRECTIONS.md", "memory/MEMORY.md", "memory/ARCHIVE.md")      # a retro cannot be its own witness

def verify_words(words, ref):
    """Are these words really in the repo file the retro names? ref = 'path:LINE' (or 'path line LINE'). -> (ok, why, line where they begin).
    Whitespace is normalised (a quote wrapped over three lines is one quote); every character and every word must otherwise match. A line number that has
    moved is only a note: the words being found is the test. The file must be a real file inside the repo and not one of learn.py's own outputs."""
    words = words.strip().strip('"').strip()
    m = re.match(r"^(.+?)(?::| line )\s*(\d+)(?:-\d+)?\s*$", (ref or "").strip())
    if not m: return False, "no source: give --source PATH:LINE naming where the words are written down", None
    rel, line_no = m.group(1).strip(), int(m.group(2))
    f = (ROOT / rel).resolve()
    if rel.startswith("/") or ".." in Path(rel).parts or ROOT not in f.parents or not f.is_file(): return False, f"source {rel!r} is not a file in this repo", None
    if rel.startswith(BARRED): return False, f"source {rel!r} cannot witness itself (a retro, MEMORY or CORRECTIONS)", None
    want = " ".join(words.split())
    if not want: return False, "empty words", None
    flat, line_of = [], []                                   # the file as one string, whitespace collapsed, each character knowing its line
    for n, ln in enumerate(f.read_text(errors="ignore").splitlines(), 1):
        for ch in ln + " ":
            if ch.isspace():
                if flat and flat[-1] == " ": continue
                ch = " "
            flat.append(ch); line_of.append(n)
    text = "".join(flat); i = text.find(want)
    while i != -1:
        before = text[i - 1] if i else " "; after = text[i + len(want)] if i + len(want) < len(text) else " "
        if not before.isalnum() and not after.isalnum(): return True, "", line_of[i]
        i = text.find(want, i + 1)
    return False, f"these words are not in {rel} (checked word for word; whitespace aside)", None

def exact_lines():
    """Every line under "Albert's exact words": -> [(line text, words, 'path line N' or '')]."""
    out, on = [], False
    for ln in (CORRECTIONS.read_text().splitlines() if CORRECTIONS.exists() else []):
        if ln.startswith("## "): on = ln[3:].strip() == H_EXACT; continue
        if on and ln.startswith("- "):
            left, _, right = ln.partition(" · source: ")
            q1, q2 = left.find('"'), left.rfind('"')
            out.append((ln, left[q1 + 1:q2] if q1 != -1 and q2 > q1 else "", re.sub(r"\s*_\(.*\)_\s*$", "", right).strip()))
    return out

def verify_corrections():
    """-> list of problems with the lines under "Albert's exact words": a line must carry its words in double quotes and a source, and the source must hold them."""
    bad = []
    for ln, words, src in exact_lines():
        if not words: bad.append(f"no quoted words: {ln[:80]}"); continue
        ok, why, at = verify_words(words, src)
        if not ok: bad.append(f"{why}: {ln[:90]}")
    return bad

if "--verify-corrections" in sys.argv:
    bad = verify_corrections(); n = len(exact_lines())
    print(f"learn: {n} exact-words line(s) checked, {len(bad)} problem(s)" + "".join("\n  " + b for b in bad))
    sys.exit(1 if bad else 0)

def route_correction(r, text):
    """-> (part heading, note). Exact words only for a retro written here that names Albert AND a source that really holds the words."""
    who = (r.get("correction_sources") or {}).get(text)
    if r.get("external"): return H_NOT, f"from an imported retro (model {r.get('model','?')}, branch {r.get('branch','?')})"
    if not who: return H_NOT, "from a retro that gives no source"
    if who != "albert": return H_NOT, f"from {who}"
    ref = (r.get("correction_refs") or {}).get(text, "")
    if ref and not retro_mod.albert_place(ref):
        return H_OURS, f"retro says Albert; not filed as his exact words: {ref.split(':')[0].strip()} is not a place where his words are recorded (only content/*/status.md, memory/DECISIONS.md and sessions/active/*.md)"
    ok, why, at = verify_words(text, ref)
    if ok: return H_EXACT, f"{ref.split(':')[0].strip()} line {at}"
    return H_OURS, f"retro says Albert; not filed as his exact words: {why}"

def keys_unused(): pass

def _items():
    """Every correction of every retro: (task=(branch, day), text, flaw id, retro id)."""
    return [((r.get("branch"), day_of(r)), c, correction_flaw(r, c), r["id"]) for r in retros for c in r.get("corrections", []) if norm(c)]

def correction_clusters():
    """Corrections that are one lesson: the SAME flaw id (exact, not NEW), or strongly overlapping content words (evals.similar). Union-find over all pairs.
    -> [(tasks set, [texts], ids set, by_wording_only bool, [retro ids])]; a task counts once per (branch, day) however often it was recorded."""
    items = _items(); parent = list(range(len(items)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(items)):
        for j in range(i):
            same_id = items[i][2] != "NEW" and items[i][2] == items[j][2]
            if same_id or (items[i][0] != items[j][0] and evals.similar(items[i][1], items[j][1])): parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i in range(len(items)): groups[find(i)].append(items[i])
    out = []
    for grp in groups.values():
        ids = {g[2] for g in grp} - {"NEW"}
        by_id = any(sum(1 for g in grp if g[2] == i and g[2] != "NEW") and len({g[0] for g in grp if g[2] == i}) >= 2 for i in ids)
        out.append(({g[0] for g in grp}, [g[1] for g in grp], ids, not by_id, [g[3] for g in grp]))
    return out

def once_per_task(field, key=lambda x: x):
    """Count each item once per (branch, day), so re-recording within one task doesn't inflate repeats."""
    c = Counter()
    for k in {(r.get("branch"), day_of(r), norm(key(x))) for r in retros for x in r.get(field, [])}:
        c[k[2]] += 1
    return c

# ---------- route NEW retros ----------
mem_lines, mem_keys, corr_lines, upstream, ideas, inbox_new = [], [], [], [], [], []
skill_lessons = defaultdict(list)
proc_counts = Counter(); seen_proc = set()
for r in new:
    tag = f"_({r.get('branch','?')}, {r.get('model','?')})_"
    owners = [a for a in (r.get("agents") or []) if a in evals.specialists()]       # retro.py --agent NAME (17 Dec 2026)
    own = owners[0] if owners else "-"
    for g in r.get("gotchas", []):
        mem_lines.append(f"- {day_of(r)} · {g} {tag}"); mem_keys.append(g)
        if r.get("scope") == "general": upstream.append(f"- gotcha: {g}")
        if owners: inbox_new.append(dict(source=f"retro {r['id']} (gotcha)", agent=evals.agent_of_text(g, own),
                                         suggestion=g.strip()[:400] + (f" (also: {', '.join(owners[1:])})" if len(owners) > 1 else ""), flaw=(flaw_ids(g)[:1] or ["NEW"])[0]))
    for c in r.get("corrections", []):
        part, note = route_correction(r, c); fl = correction_flaw(r, c); words = c.strip().strip('"').strip()
        tail = f" _(retro {r['id']}, {r.get('branch','?')})_"
        line = (f'- {day_of(r)} · flaw {fl} · "{words}" · source: {note}' if part == H_EXACT else f"- {day_of(r)} · flaw {fl} · {words} _({note})_") + tail
        corr_lines.append((part, line, words))
        inbox_new.append(dict(source=f"retro {r['id']} (correction)", agent=evals.agent_of_text(words, own), suggestion=("" if part == H_EXACT else f"[{part.split(' (')[0]}] ") + words[:400], flaw=fl))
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
        inbox_new.append(dict(source=f"retro {r['id']} (guardrail idea)", agent=evals.agent_of_text(gi, own), suggestion=gi.strip()[:400], flaw=(flaw_ids(gi)[:1] or ["NEW"])[0]))

# (17 Dec 2026, one record per rule) a learning line must not restate a record: one that rules.py lint would flag (an id cited in a
# long line) keeps its lesson but loses the id citations, so an automatic MEMORY line can never break `rules.py lint` / handoff_check.
def _one_record_safe(lines):
    try:
        import rules as _r
        rec = _r.records(ROOT); cache = {i: _r._words(t) for i, t in rec.items()}
    except Exception: return lines
    out = []
    for ln in lines:
        if _r.copies_in(ln, rec, cache):
            ln = re.sub(r'\s*\(?\b(?:PILOT_LESSONS \d+|PL\d+|[A-Z]\d{1,3})\b\)?,?', '', ln)
        out.append(ln)
    return out
mem_lines = _one_record_safe(mem_lines)
if mem_lines: append_under(MEMORY, "Learnings (auto)", mem_lines, mem_keys, fuzzy=True)
for part in (H_EXACT, H_OURS, H_NOT):
    got = [(l, w) for p_, l, w in corr_lines if p_ == part]
    filed = {norm(l) for l in CORRECTIONS.read_text().splitlines()} if CORRECTIONS.exists() else set()      # a retro digested twice files its line once (i505)
    got = [(l, w) for l, w in got if norm(l) not in filed]
    if got: append_under(CORRECTIONS, part, [l for l, _ in got], [w for _, w in got])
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
        hit = names.get(norm(name))
        if hit is None: hit = next((i for k, i in names.items() if evals.similar(k, name)), None)      # the same procedure in other words (17 Dec 2026)
        if hit is not None:
            i = hit; cells = [c.strip() for c in rows[i].strip("|").split("|")]
            m = re.match(r"(\d+)×", cells[1]); seen = (int(m.group(1)) if m else 1) + n
            cells[1] = f"{seen}× (last {TODAY})"
            rows[i] = "| " + " | ".join(cells) + " |"
        else:
            row = f"| {name} | {n}× (last {TODAY}) | ? | from retro | candidate |"
            done_at = next((j for j, r in enumerate(rows) if r.startswith("## Done")), len(rows))
            insert = done_at - 1 if done_at < len(rows) else len(rows)
            while insert > 0 and not rows[insert - 1].startswith("|"): insert -= 1
            rows.insert(insert, row)
            names = {k: (v + 1 if v >= insert else v) for k, v in names.items()}; names[norm(name)] = insert      # rows below the insert moved down one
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
    added = 0; idea_ids = {}
    for it in inbox_new:
        if DRY:
            # the same test inbox_add uses (18 Dec 2026: the dry run counted a row the real run skips by flaw id, so handoff_check never passed)
            if evals.match_existing(it["suggestion"], it["flaw"])[1] not in ("words", "flaw"): added += 1
            continue
        rid = evals.inbox_add(**it)
        if rid: added += 1
        if "(guardrail idea)" in it["source"]: idea_ids[it["suggestion"]] = rid or (evals.find_existing(it["suggestion"], it["flaw"]) or {}).get("id")
    if added:
        changes.append("evals/INBOX.md")
        if evals.refresh_cards(): changes.append("learning/agents/")      # a new row shows on its agent's card now, so `cards --check` stays green (17 Dec 2026)
    gi_ = L / "GUARDRAIL_IDEAS.md"
    if idea_ids and gi_.exists():                   # one ledger: each idea line names the INBOX row that tracks it
        out_ = []
        for l in gi_.read_text().splitlines():
            if l.startswith("- [ ]") and not re.search(r"\bINBOX(?:\.md)? i\d+", l):
                for sg, rid in idea_ids.items():
                    if rid and sg[:120] in l: l = re.sub(r"(\s*_\([^)]*\)_\s*)$", f" -> evals/INBOX.md {rid}\\1", l) if re.search(r"_\([^)]*\)_\s*$", l) else l + f" -> evals/INBOX.md {rid}"; break
            out_.append(l)
        txt_ = "\n".join(out_) + "\n"
        if txt_ != gi_.read_text(): write(gi_, txt_)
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
    write(ARCHIVE, (ARCHIVE.read_text().rstrip("\n") + "\n" if ARCHIVE.exists() else "# Archive: automatic memory lines moved out of MEMORY.md (oldest first; `scripts/learn.py`)\n\nRead this with `memory/MEMORY.md`. A line is moved here only to keep MEMORY.md under its 150-line limit; it is still a working lesson.\n---\n") + "\n".join(moved) + "\n")
    write(MEMORY, "\n".join(keep))
    return len(moved)
_rolled = roll_memory()

# ---------- build QUEUE from ALL state ----------
urgent, normal = [], []
normal_dates = []          # the date each batched item was raised, where known: learn.py prints the oldest (17 Dec 2026)
for lf in list(SKILLS.glob("*/LEARNINGS.md")) + list((L / "external-skills").glob("*.md")):
    skill = lf.parent.name if lf.name == "LEARNINGS.md" else lf.stem
    open_lines = [l for l in lf.read_text().splitlines() if l.startswith("- [ ]")]
    fails = [l for l in open_lines if "**fail**" in l]
    where = "account-level skill (update via a .skill package)" if lf.parent.name == "external-skills" else f".claude/skills/{skill}"
    if fails: urgent.append(f"**fix skill `{skill}`**: {len(fails)} failure(s) not yet applied · {where}")
    elif len(open_lines) >= 3: normal.append(f"update skill `{skill}`: {len(open_lines)} lessons waiting · {where}")

clusters = correction_clusters()
def resolved_on(i):
    """The date learning/RESOLVED.md gives for a flaw id ('- P26 :: <where> :: <date>'), else None. A flaw fixed again has a later line:
    the LATEST date counts (17 Dec 2026: only the first line was read, so a second fix of PL69 was never seen)."""
    dates = []
    for l in (resolved_file.read_text().splitlines() if resolved_file.exists() else []):
        parts = [x.strip() for x in l[2:].split("::")] if l.startswith("- ") else []
        if len(parts) >= 2 and parts[0].upper() == i.upper(): dates.append(parts[2] if len(parts) > 2 and re.match(r"\d{4}-\d\d-\d\d", parts[2]) else "0000-00-00")
    return max(dates) if dates else None
for tasks, texts, ids, by_words, rids in sorted(clusters, key=lambda c: -len(c[0])):
    # 18 Dec 2026: a NEW-only cluster (no flaw id) could never be resolved; a RESOLVED line '- NEW:<retro id> :: <where> :: <date>' naming any of its retros now counts
    fixed = [resolved_on(i) for i in list(ids) + [f"NEW:{r}" for r in rids] if resolved_on(i)]
    since = max(fixed) if fixed else None                       # a lesson with a recorded fix counts only what happened AFTER the fix
    n_tasks = len({t for t in tasks if since is None or t[1] > since})
    if n_tasks >= (1 if since else 2):
        label = "/".join(sorted(ids)) or "NEW"
        why = (" (the same flaw again after its fix of " + since + ")") if since else (" (similar wording, no shared flaw id)" if by_words else "")
        urgent.append(f"repeated correction x{n_tasks}: {label}{why}: \"{texts[0][:140]}\". Its check failed or does not exist: add a check (a test or golden case that fails without it), then `- {label if label != 'NEW' else '<its flaw id once filed>'} :: <where> :: <date>` in learning/RESOLVED.md")
try:
    _open, _over, _bad = evals.inbox_state()
    for r_ in _over: urgent.append(f"inbox row {r_['id']} is OVERDUE (due {r_['due']}): {r_['suggestion'][:110]}. Give it a check (`python3 scripts/evals.py inbox close {r_['id']} --check ... --failed-without ...`), mark it a duplicate, or drop it with the reason and who decided")
    for b_ in _bad: urgent.append(f"inbox: {b_}")
except Exception as e:
    normal.append(f"the inbox could not be read ({type(e).__name__}: {str(e)[:60]})")
for b_ in verify_corrections(): urgent.append(f"memory/CORRECTIONS.md, Albert's exact words: {b_}")
# a repeat the gate log already records ("repeat-of: PL 24" on a note Albert gave): its flaw id counts as a second time, and it is Urgent while no check or golden case names it
_have = " ".join(u for u in urgent)
try:
    for gr in evals._rows():
        if gr["found_by"] != "Albert" or "repeat-of" not in gr["note"].lower(): continue
        ids_ = sorted(evals.flaw_set(re.split("repeat-of", gr["note"], flags=re.I)[0]))
        # the ids a note gives (a flaw id and its lesson row, e.g. "V13" with its PILOT_LESSONS row) name ONE lesson: it is held when a check names any of them
        if not ids_ or any(evals.catchers(i) for i in ids_): continue
        fid = "/".join(ids_)
        if f"repeated correction x2: {fid}" not in _have and f"x2: {fid}" not in _have:
            urgent.append(f"repeated correction x2: {fid} (evals/gate_log.csv {gr['date']}: \"{gr['note'][:90]}\"): no check or golden case names it yet. Add one, then `- {ids_[0]} :: <where> :: <date>` in learning/RESOLVED.md")
except Exception as e:
    normal.append(f"the gate log could not be read for repeats ({type(e).__name__}: {str(e)[:60]})")
all_got = once_per_task("gotchas")
for g, n in all_got.items():
    if n >= 2 and g not in resolved: normal.append(f"gotcha hit ×{n}: \"{g}\". Turn it into a guardrail or a skill step")
BACKLOG_STALE_DAYS = 7
if BACKLOG.exists():
    for row in BACKLOG.read_text().split("## Done")[0].splitlines():
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) >= 5 and cells[-1] == "candidate":
            m = re.match(r"(\d+)×", cells[1])
            if m and int(m.group(1)) >= 2:
                last = re.search(r"last (\d{4}-\d\d-\d\d)", cells[1]); age = (date.fromisoformat(TODAY) - date.fromisoformat(last.group(1))).days if last else None
                stale = f"; STALE: last seen {last.group(1)}, {age} days ago: promote it now or move the row under ## Done with the reason" if age is not None and age > BACKLOG_STALE_DAYS else ""
                normal.append(f"promote `{cells[0]}` to a skill (seen {m.group(1)}×{stale})")
                if last: normal_dates.append(last.group(1))
mem_n = MEMORY.read_text().count("\n") if MEMORY.exists() else 0
if mem_n > MEMORY_LIMIT - 5: normal.append(f"condense memory/MEMORY.md ({mem_n} lines; budget 150): merge duplicates, move resolved items to RESOLVED.md")
# Guardrail ideas: ONE ledger (17 Dec 2026). An idea is tracked in evals/INBOX.md (its twin: the row id written on the line, the same words, or a strong
# word overlap). A twin that is closed (check, duplicate, dropped) = done; an open twin is worked there, with its due date; only an idea with no twin is listed here.
gi = L / "GUARDRAIL_IDEAS.md"
def idea_twin(text, rows):
    """The INBOX row of a guardrail idea: the id written on the line ('-> evals/INBOX.md i046', added when it is filed), else the same words. No fuzzy match here:
    a word-overlap score paired short ideas with unrelated rows (17 Dec 2026: 'CI: run shellcheck' with the order-of-edits row)."""
    m = re.search(r"\bINBOX(?:\.md)? (i\d+)\b", text)
    if m: return next((r for r in rows if r["id"] == m.group(1)), None)
    body = re.sub(r"_\([^)]*\)_\s*$", "", text).strip()
    body = body.split(" · ", 1)[1] if re.match(r"\d{4}-\d\d-\d\d · ", body) else body
    return next((r for r in rows if evals._norm(r["suggestion"]) == evals._norm(body)), None)
ideas_done = ideas_tracked = 0; ideas_oldest = None
if gi.exists():
    try: _ib = evals._inbox_rows()
    except Exception: _ib = []
    _gi_out = []
    for l in gi.read_text().splitlines():
        _gi_out.append(l)
        if not l.startswith("- [ ]"): continue
        d_ = (re.match(r"- \[ \] (\d{4}-\d\d-\d\d)", l) or [None, None])[1]
        tw = idea_twin(l[6:], _ib)
        if tw and evals.status_kind(tw["status"]) != "open":       # its INBOX row is closed: the idea is ticked, with what closed it (17 Dec 2026)
            ideas_done += 1; _gi_out[-1] = "- [x]" + l[5:] + f" (done: {tw['id']} {evals.status_kind(tw['status'])})"; continue
        if tw:
            ideas_tracked += 1
            if d_: ideas_oldest = min(ideas_oldest or d_, d_)
            continue
        normal.append("guardrail idea not yet in evals/INBOX.md (file it with an owner and a due date): " + l[6:])
        if d_: normal_dates.append(d_)
    _gi_txt = "\n".join(_gi_out) + "\n"
    if _gi_txt != gi.read_text(): write(gi, _gi_txt)
    if ideas_tracked:
        normal.append(f"guardrail ideas: {ideas_tracked} open in evals/INBOX.md (oldest {ideas_oldest or '?'}): the coach works them there (`python3 scripts/evals.py inbox`)")
        if ideas_oldest: normal_dates.append(ideas_oldest)
try:
    for r_, i_, d_ in evals.duplicate_candidates():
        normal.append(f"inbox row {r_['id']} may already be handled: {i_} has a fix in learning/RESOLVED.md dated {d_}, on or after the row ({r_['date']}). Close it with that check, mark it a duplicate, or say in the row why the fix does not cover it")
        normal_dates.append(r_["date"])
except Exception as e:
    normal.append(f"the inbox could not be read for duplicate candidates ({type(e).__name__}: {str(e)[:60]})")

q = ["# Learning QUEUE (generated by scripts/learn.py; do not edit by hand)", f"Built {TODAY}. Owner: skill-smith.", "",
     "## Urgent (fix in the same session)"] + ([f"- {u}" for u in urgent] or ["- none"]) + \
    ["", "## Batched (worked IN SESSION: the coach at its weekly inbox pass, or /learn; nothing works this queue unattended, see learning/LOOP.md section 3)"] + ([f"- {n}" for n in normal] or ["- none"])
write(L / "QUEUE.md", "\n".join(q) + "\n")

with_retro = len({r["branch"] for r in retros})
rep = [f"# Learning report ({TODAY})",
       f"- retros: {len(retros)} total, {len(new)} new this run · branches with retros: {with_retro}",
       f"- outcomes: " + ", ".join(f"{k} {v}" for k, v in Counter(r['outcome'] for r in retros).items()),
       f"- skills used: " + ", ".join(f"{k} {v}" for k, v in Counter(s for r in retros for s in r.get('skills_used', [])).most_common(10)),
       f"- corrections: {sum(len(c[1]) for c in clusters)} recorded, {len(clusters)} different ({sum(1 for c in clusters if len(c[0]) >= 2)} repeated across tasks, by flaw ID or meaning)",
       f"- evals/INBOX.md: " + (_inbox_line if "_inbox_line" in globals() else "not read"),
       f"- queue: {len(urgent)} urgent, {len(normal)} batched" + (f" (oldest {min(normal_dates)})" if normal_dates else "") + (f"; guardrail ideas done (INBOX twin closed): {ideas_done}" if ideas_done else "")]
write(L / "REPORT.md", "\n".join(rep) + "\n")

print(f"learn: {len(new)} new retro(s) · {len(urgent)} urgent · {len(normal)} batched" + (f" (oldest {min(normal_dates)})" if normal_dates else "") + f" · {'DRY RUN ' if DRY else ''}changed: {', '.join(sorted(set(changes))) or 'nothing'}")
for f_, k_, t_ in near_dups: print(f"learn: not added to {f_} (near-duplicate of a line already there): \"{k_[:90]}\" ~ \"{t_[:90]}\"")
if "--check-urgent" in sys.argv and urgent:
    sys.exit(3)
