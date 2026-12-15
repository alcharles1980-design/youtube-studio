# Training the agents: how each specialist gets better, and how we know

On trial since 13 Dec 2026 (research: `research/2026-12-13_agents-and-tools.md`; it becomes standard when Albert says so,
QUALITY_STANDARD section 5). Our agents are not retrained: they improve through their instructions, skills, examples,
tools and checks. So "training" here means one loop, run by the **coach** agent, and three numbers. (Skills keep their existing route
too, `learning/LOOP.md` and the skill-smith; a change to a production skill now ends in this same loop.)

## The loop: a lesson becomes a test
1. A mistake is found (by a check, a reviewer, or Albert) and written in the retro (`scripts/retro.py`).
2. The coach writes a **golden case** that fails today: the input, what must happen, the lesson's number
   (`evals/golden/*.yaml`; a case is one YAML entry).
3. The fix, in this order of preference: **a check in code**, then **a wrong-and-right example**, then a line of
   instruction. Words are the last resort: every line added to an agent or skill makes it a little worse at the rest.
4. `python3 scripts/evals.py run` must show the new case passing and none broken. For a change to a writing rule, a
   prompt or a skill: also a blind before-and-after on a real script, and Albert's yes (QUALITY_STANDARD section 5).
5. `python3 scripts/evals.py lessons --write` shows the lesson as proven by a test (`evals/LESSONS_INDEX.md`). The index
   has three states: **test** (a golden case carries the lesson's number: proven), **tool named** (its guard names a
   tool or file: likely held, not proven) and **words only**.
A lesson still held by words only after two videos is turned into a check or an example, or dropped.

## Three kinds of grader, in order of trust
| Grader | Used for | Where |
|---|---|---|
| Code | anything a tool can decide: advice wording, a number with no source, a stale ledger, a missing picture step, a publish call | `evals/golden/`, run in `tests/check_repo.py` on every push |
| A fresh-context judge with a rubric | flow, clarity, fairness, policy | the cold review, fact review and compliance review prompts in `pipeline/qa/` |
| Albert | taste, tone, "would I watch this" | his five approvals |
**A judge's score counts only while it agrees with Albert.** The check: Albert's notes on a cut are compared with what
the judges said about the same cut. A REAL problem he raised that a judge had passed is a miss; the judge's prompt
then gets a golden case. Re-read every 10 videos. (For v5 the automatic checks missed 8 of his notes, and a
video-watching model found 0 of 4: that is why no model is the last word on a finished video.)

## The numbers (`python3 scripts/evals.py scorecard`)
- **First-pass yield:** the share of gates an agent passed on the first try, with nothing found later.
- **Escaped problems:** problems in an agent's work that a later stage or Albert found.
- **Rounds per gate.**
The showrunner logs one row each time a checklist section is finished:
`python3 scripts/evals.py log <video folder> "<section>" <agent> rounds=N` (`evals/gate_log.csv`). When a later stage or
Albert finds a problem in that section's work, one more row, with the same section name:
`python3 scripts/evals.py log <video folder> "<section>" <agent> escaped=N found_by=<who> note="..."`; the section
then no longer counts as passed first time. The pilot was not measured gate by gate; the log starts with video 2.

Targets (from the research; ours to revise once there are real numbers):
| | Pilot | Videos 2-3 | Video 5 | Video 10 |
|---|---|---|---|---|
| Versions of a video | 6 | 3 or fewer | 2 or fewer | 1 and a small patch |
| Albert's notes on a cut | 8 (v5) | 4 or fewer | 2 or fewer | 1 or fewer |
| First-pass yield per gate | not measured | 70% | 85% | 90% |
| Lines voiced again | not measured | 5% or fewer | 3% | 1% |
| Full re-renders | several | 2 or fewer | 1 | 0-1 |

## Levels (`evals/levels.yaml`): how much of an agent's work Albert sees
| Level | Meaning | Moves up when | Moves down when |
|---|---|---|---|
| L0 draft | a new or changed agent that has not finished a real video at its stage yet. Albert sees every output, as at L1 | it has finished one video at its stage, and its golden cases pass (an agent with no golden case yet stays L0: the coach writes its first cases from the lessons index) | |
| L1 supervised | Albert sees every output | 3 videos with first-pass yield of 85% or more at its gates | |
| L2 checked | its independent reviewer checks it; Albert spot-checks | 5 videos, golden cases all passing, no note from Albert at its gates | a problem of its making reaches Albert |
| L3 trusted | Albert sees a summary | it stays while the numbers hold | the same: down one level, and a new golden case |
On 13 Dec 2026 all 15 start at L0: none has made a video, and only three have golden cases so far (compliance-officer,
source-researcher, fact-checker; 15 Dec 2026: six agents now have golden cases: scriptwriter, source-researcher, fact-checker, compliance-officer, showrunner, cold-reviewer). Levels never touch Albert's five approvals: those stay his at every level. A level is changed by the coach with the
numbers shown, and by Albert's word; it is recorded in `memory/DECISIONS.md`.

## Where knowledge lives (so instructions stay short)
| Place | Holds |
|---|---|
| `.claude/agents/<agent>.md` | the job, the limits, the handoff: short and stable |
| `.claude/skills/<skill>/SKILL.md` | how to do a procedure |
| a skill's `LEARNINGS.md` | at most about 20 live lessons; older ones become checks or tests |
| `channel/SCRIPT_FLAWS.md`, `pipeline/qa/known_wrong.tsv` | wrong-and-right examples |
| `channel/PILOT_LESSONS.md` | every mistake and the guard that now stops it |
| `evals/golden/` | the proof that a guard works |
| `memory/MEMORY.md`, `memory/DECISIONS.md` | project facts and decisions only |

## Routine
- **Every video:** retro; gate log rows; a golden case for each new mistake.
- **Weekly (coach):** `evals.py run`, `evals.py lessons --write`, `evals.py scorecard`; at most one change to an agent or skill.
- **Monthly (coach, with Albert):** judges compared with Albert's notes; levels reviewed; split an agent whose tests
  cover two unrelated jobs, merge two that always hand off with no rework.

## Which model each agent runs on
Set in each agent file's `model:` line: the most capable model where a wrong judgement is expensive and hard to catch
(sources, story, script, fact check, cold review, package, compliance, coach); a faster one where tools do most of the
deciding (showrunner, scout, pictures, voice, render, checks, results). Revisit when the scorecard shows where the
rework is.

## New commands (added 14 Dec 2026, setup review)
- `python3 scripts/evals.py inbox` lists the suggestions waiting, with their age in days; a pointer older than 7 days says OVERDUE. `inbox --count` prints one line. It never fails.
- `python3 scripts/evals.py scorecard --by-video` shows the rounds each gate took per video, so a video that needed seven cold reviews shows it.
- `python3 scripts/evals.py lessons` also lists the lessons with no automatic check or golden case, oldest first. A lesson seen on two videos gets a check, or is dropped on purpose with the reason written (`learning/LOOP.md` section 7).
- `python3 scripts/evals.py cards --write` writes a short card for each agent, `learning/agents/<agent>.md` (at most 40 lines): its repeated mistakes and the checks that now catch them. Each agent reads its own card first.
- Every review saved with `scripts/review.py save` adds its own row to `gate_log.csv` (kind, draft, round, score, verdict). Earlier rows were corrected on 14 Dec night; the old and new figures are in `GATE_LOG_CORRECTIONS.md`.

## Round 2 additions (15 Dec 2026)
- **`evals/INBOX.md` rows**: a due date (filed + 7 days) and one status: `open`, `check: golden:SET/CASE | test:tests/F.py (failed without the fix: ...)`, `duplicate: iNNN` or
  `dropped: <reason>; decided by <who>`. `python3 scripts/evals.py inbox` (OVERDUE marks), `inbox --count` (`inbox: N open, M overdue`), `inbox close|dup|drop`. A row is handled ONLY
  with the id of a test or golden case that fails without the fix; a sentence in a prompt is not one.
- **`evals/gate_log.csv`** has a last column `report_sha256` (the sha256 of the saved report; empty where there is no saved file). Readers go by column name. Old rows: `evals/GATE_LOG_CORRECTIONS.md`.
- **Generated files**: `python3 scripts/evals.py cards --write|--check` (learning/agents/*.md, at most 12 lines, no clock time) and `lessons --write|--check` (`evals/LESSONS_INDEX.md`).
