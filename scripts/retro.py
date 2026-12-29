#!/usr/bin/env python3
"""Append a task retro: the input to the learning loop. Works for any agent or LLM.

Flags (repeatable where it makes sense):
  python scripts/retro.py --task "gamma v2 backtest" --outcome success \
      --skill gamma-levels:ok --skill pattern-scan:fail:"missed weekly bars":"add weekly step" \
      --gotcha "Alpaca options trades need start=" --procedure "rebuild ADV lists:6" \
      --correction "use the four lists, not five" --guardrail "block writes to stats DB" \
      --scope general --model claude-opus-5-5

Or the whole retro as JSON:   python scripts/retro.py --json '{"task": "...", "outcome": "success", ...}'
  An apostrophe or quote inside the text breaks a shell command line: put the JSON in a file and use   --json-file retro.json   (or --json-file - for stdin).
--outcome is exactly success, partial or fail (the sentence goes in --task or --went-well). Skill format: name:ok | name:fail:"lesson":"fix" | name:deviated:"lesson"
--correction "<ID>: <the words>" needs a flaw id in front: an id from channel/SCRIPT_FLAWS.md or channel/PILOT_LESSONS.md (F29, P26, N20 ...), PL<n> for a pilot lesson row, or NEW
when none fits ("P26: the opening is too slow"). The ids are how learn.py sees a REPEAT; a correction with no id is refused.
Only a source in content/*/status.md, memory/DECISIONS.md or sessions/active/*.md can make a correction his exact words; any other file (a prompt, a rule page, a review) is filed in our words.
--correction-from has no default: say who said it ("albert", or the other source). "albert" ALSO needs --source PATH:LINE (one per --correction, or one for all)
naming the repo file and line that quotes his words; learn.py checks the words are really there before it files them as his exact words, otherwise they are filed
as "what Albert said, in our words" or, from anyone else, "Not from Albert" (memory/CORRECTIONS.md). A retro given as JSON that sets its own id, utc, branch or model
is IMPORTED (another tool or model): its corrections are never filed as Albert's.
(setup review, 14-15 Dec 2026; reviews 02 finding 4, 06 finding 6, B R16 and R17.) Any wrong argument prints one line saying what is allowed.
--agent NAME (repeatable; 17 Dec 2026): the specialist(s) this task's lessons are about (a name in evals/levels.yaml). learn.py then files each --gotcha as an
evals/INBOX.md row for that agent (the first named; the others are listed in the row), and a correction or guardrail idea with no "<agent>:" in front of its words
goes to that agent too. Without --agent a gotcha goes to memory/MEMORY.md only, as before.
"""
import argparse, json, re, subprocess, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock

OUTCOMES = ('success', 'partial', 'fail')
H_EXACT = "Albert's exact words"      # the heading in memory/CORRECTIONS.md that holds his exact words: scripts/learn.py and tests/test_append_only.py both read THIS constant
# The ONLY places where Albert's own words are recorded (final fixes G5, 15 Dec 2026): a status page, DECISIONS.md and a session file. A prompt, a rule page or a review that
# merely contains the same words is not a record of him saying them, so a correction that names such a source is filed "in our words" or "not from Albert".
ALBERT_PLACE = re.compile(r'^(content/[^/]+/status\.md|memory/DECISIONS\.md|sessions/active/[^/]+\.md)$')
def albert_place(path): return bool(ALBERT_PLACE.match(str(path).strip().split(':')[0].strip()))
RESULTS = ('ok', 'fail', 'deviated')

def die(msg): print('retro: ' + msg, file=sys.stderr); sys.exit(2)

def branch():
    try: b = subprocess.check_output(["git", "-C", str(ROOT), "branch", "--show-current"], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: b = ""
    return b or "default"

def validate(r):
    schema = json.loads((ROOT / "learning/retro.schema.json").read_text())
    try:
        import jsonschema
        try: jsonschema.validate(r, schema)
        except jsonschema.ValidationError as e:
            where = '.'.join(str(x) for x in e.absolute_path) or 'the retro'
            die(f'{where}: {e.message[:100]}. Allowed: outcome = {"|".join(OUTCOMES)}; skill result = {"|".join(RESULTS)}.')
    except ImportError:  # minimal fallback check
        missing = [k for k in schema["required"] if k not in r]
        if missing: sys.exit(f"retro missing {missing}")
        if r["outcome"] not in ("success", "partial", "fail"): sys.exit("outcome must be success|partial|fail")

def known_flaw_ids():
    ids = set()
    for f in ("channel/SCRIPT_FLAWS.md", "channel/PILOT_LESSONS.md"):
        p = ROOT / f
        if p.exists(): ids |= set(re.findall(r"\b[A-Z]\d{1,3}\b", p.read_text()))
    pl = ROOT / "channel/PILOT_LESSONS.md"
    if pl.exists(): ids |= {"PL" + n for n in re.findall(r"^\| (\d+) \|", pl.read_text(), re.M)}
    return ids

def split_flaw(text, known):
    """'P26: the opening is too slow' -> ('P26', 'the opening is too slow'); None when there is no id in front."""
    m = re.match(r"^\s*([A-Z]{1,2}\d{1,3}|NEW)\s*:\s*(.+)$", text, re.S)
    if not m: return None
    if m.group(1) != "NEW" and m.group(1) not in known: die(f"--correction: {m.group(1)!r} is not a flaw id in channel/SCRIPT_FLAWS.md or PILOT_LESSONS.md; use NEW if none fits")
    return m.group(1), m.group(2).strip()

ANSWER = re.compile(r"(?i)\W*(yes|no|ok|okay|sure|not now|go ahead|build it now|do it|yes is the answer|yes,? you can\b(?!.*\b(?:but|not|only|instead|should|except)\b)[^.?!]*)\W*(\(recommended\)\W*)?")

def is_answer(text):
    """'Yes', 'Not now (Recommended)', 'yes, you can work on that': six such answers were filed as corrections on 23 Dec 2026 and sat in the coach's inbox with nothing to check."""
    return bool(ANSWER.fullmatch(text.strip()))

def parse_skill(s):
    parts = s.split(":", 3)
    if len(parts) > 1 and parts[1] not in RESULTS: die(f'--skill {s!r}: the result must be one of {"|".join(RESULTS)} (name:ok | name:fail:"lesson":"fix" | name:deviated:"lesson")')
    d = {"skill": parts[0], "result": parts[1] if len(parts) > 1 else "ok"}
    if len(parts) > 2: d["lesson"] = parts[2]
    if len(parts) > 3: d["fix"] = parts[3]
    return d

def main():
    ap = argparse.ArgumentParser(description="Append a task retro (the learning loop's input).", epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json"); ap.add_argument("--json-file"); ap.add_argument("--task"); ap.add_argument("--outcome", choices=OUTCOMES, metavar="success|partial|fail")
    ap.add_argument("--correction-from", default=None, help="who said the --correction text(s): 'albert' (needs --source) or another source; there is no default")
    ap.add_argument("--source", action="append", default=[], help="repo PATH:LINE where Albert's words are written down (one per --correction, or one for all)")
    ap.add_argument("--project", default=""); ap.add_argument("--model", default="unknown")
    ap.add_argument("--scope", default="project", choices=["project", "general"])
    ap.add_argument("--skill", action="append", default=[]); ap.add_argument("--gotcha", action="append", default=[])
    ap.add_argument("--procedure", action="append", default=[]); ap.add_argument("--correction", action="append", default=[])
    ap.add_argument("--guardrail", action="append", default=[])
    ap.add_argument("--agent", action="append", default=[], help="a specialist in evals/levels.yaml whose lessons these are (repeatable)")
    ap.add_argument("--time-lost", default=""); ap.add_argument("--went-well", default="")
    ap.error = lambda m: die(m + ". Allowed: --outcome success|partial|fail; see: python3 scripts/retro.py --help")
    a = ap.parse_args()

    r = {}
    if a.json_file:
        try: raw = sys.stdin.read() if a.json_file == "-" else Path(a.json_file).read_text()
        except OSError as e: die(f"--json-file {a.json_file}: cannot read it ({e.strerror})")
    else: raw = a.json
    if raw:
        try: r = json.loads(raw)
        except ValueError as e: die(f"the JSON is not valid ({str(e)[:60]}). An apostrophe or a quote inside a shell argument often breaks it: write it to a file and use --json-file FILE.")
        if not isinstance(r, dict): die("the JSON must be one object {...}")
        if any(k in r for k in ("id", "utc", "branch", "model")): r["external"] = True       # it names its own author, date or branch: an imported retro
    r.setdefault("task", a.task); r.setdefault("outcome", a.outcome)
    r.setdefault("project", a.project); r.setdefault("model", a.model); r.setdefault("scope", a.scope)
    fb = r.setdefault("skill_feedback", []) + [parse_skill(s) for s in a.skill]
    r["skill_feedback"] = fb
    r["skills_used"] = sorted(set(r.get("skills_used", []) + [f["skill"] for f in fb]))
    r["gotchas"] = r.get("gotchas", []) + a.gotcha
    r["procedures"] = r.get("procedures", []) + [
        {"name": p.split(":")[0], **({"steps": int(p.split(":")[1])} if ":" in p and p.split(":")[1].isdigit() else {})}
        for p in a.procedure]
    known = known_flaw_ids()
    flaws, srcs, refs = dict(r.get("correction_flaws") or {}), dict(r.get("correction_sources") or {}), dict(r.get("correction_refs") or {})
    if a.correction and not a.correction_from: die("--correction needs --correction-from albert (with --source PATH:LINE) or the name of the other source: there is no default")
    if a.correction_from and a.correction_from.lower() == "albert":
        if len(a.source) not in (1, len(a.correction)): die("--correction-from albert needs --source PATH:LINE, one per --correction (or one for all): the repo file and line that quotes his words")
        if any(not re.match(r"^.+:\d+$", x.strip()) for x in a.source): die("--source must look like content/<video>/status.md:98 (a repo path, a colon, a line number)")
        for x in a.source:
            if not albert_place(x): print(f"retro: note: {x.split(':')[0]} is not a place where his words are recorded (only content/*/status.md, memory/DECISIONS.md and sessions/active/*.md), so this correction will be filed in our words, not as his exact words.", file=sys.stderr)
    elif a.source: die("--source goes with --correction-from albert")
    texts = []
    for i, raw in enumerate(a.correction):
        sp = split_flaw(raw, known)
        if not sp: die(f"--correction {raw[:50]!r} has no flaw id: start it with an id from channel/SCRIPT_FLAWS.md or PILOT_LESSONS.md, or NEW:  \"P26: the opening is too slow\"")
        fid, words = sp; texts.append(words); flaws[words] = fid; srcs[words] = a.correction_from
        if a.source: refs[words] = a.source[i if len(a.source) > 1 else 0].strip()
    r["corrections"] = r.get("corrections", []) + texts
    for c in r["corrections"]:                          # a correction that came in as JSON: same rules
        if c not in flaws:
            sp = split_flaw(c, known)
            if sp: flaws[sp[1]] = sp[0]; r["corrections"][r["corrections"].index(c)] = sp[1]; srcs[sp[1]] = srcs.pop(c, srcs.get(sp[1])); c = sp[1]
        if is_answer(c): die(f"correction {c[:50]!r} is an answer to a question, not a correction: it holds no lesson. Write it in memory/DECISIONS.md with the question it answers (an approval: scripts/approve.py record)")
        if c not in flaws: die(f"correction {c[:50]!r} has no flaw id: give it as \"<ID>: words\" or in correction_flaws (an id, or NEW)")
        if c not in srcs: die(f"correction {c[:50]!r} has no source: give correction_sources (who said it)")
    r["correction_flaws"], r["correction_sources"] = flaws, srcs
    if refs: r["correction_refs"] = refs
    r["guardrail_ideas"] = r.get("guardrail_ideas", []) + a.guardrail
    agents = list(dict.fromkeys((r.get("agents") or []) + a.agent))
    if agents:
        import evals
        team = evals.specialists(); bad = [x for x in agents if x not in team]
        if bad: die(f"--agent {bad[0]!r} is not a specialist in evals/levels.yaml (" + ", ".join(sorted(team)) + ")")
        r["agents"] = agents
    if a.time_lost: r["time_lost_on"] = a.time_lost
    if a.went_well: r["went_well"] = a.went_well
    r.setdefault("id", uuid.uuid4().hex[:12])
    r.setdefault("utc", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    r.setdefault("day", clock.today().isoformat())          # Albert's day (US Eastern): a note at 22:30 on the 14th is the 14th, not the 15th
    r.setdefault("branch", branch())
    try:  # content fingerprint: lets the Stop hook know this retro covers the current work
        r["fingerprint"] = subprocess.check_output(["bash", str(ROOT / "scripts/fingerprint.sh"), str(ROOT)], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        r["fingerprint"] = ""
    if not r.get("task") or not r.get("outcome"): die("--task and --outcome are required (--outcome is success, partial or fail)")
    validate(r)

    out = ROOT / "learning/retros" / (r["branch"].replace("/", "-") + ".jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as fh: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"retro {r['id']} → {out.relative_to(ROOT)}  (run: python scripts/learn.py)")

if __name__ == "__main__":
    main()
