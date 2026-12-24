# The learning loop: the system improves itself after EVERY task

```
 task done ──► RETRO (required) ──► learn.py (automatic) ──► QUEUE + evals/INBOX.md ──► the coach, IN SESSION ──► a check or test
    ▲            │                     │                         │            │
    │            │ gotchas ───────────►│ MEMORY.md (+ INBOX rows for retro.py --agent)
    │            │ skill feedback ────►│ skills/<s>/LEARNINGS.md │
    │            │ procedures ────────►│ BACKLOG (seen +1)       │
    │            │ Albert's corrections►│ MEMORY + QUEUE          │
    │            │ guardrail ideas ───►│ QUEUE                   │
    └────────────┴── next task starts with the updated skills, memory and guardrails ◄──┘
```

## 1. Capture: a retro after every task (enforced)
- **Claude Code:** the Stop hook refuses to finish once files have changed until a retro exists for this branch from the last 30 minutes.
- **Other LLMs or a phone chat:** `scripts/session.sh end` fails without a retro, and the agent-team-protocol skill requires one.
- Write it with `python scripts/retro.py` (flags or JSON). It checks the entry against `learning/retro.schema.json`.
- Signals collected automatically (no effort needed):
  - every Skill call is logged (which skills are used)
  - Albert's corrections ("no", "wrong", "I said…", "again") are logged, and Claude is told to record them
  - guardrail blocks are logged

## 2. Digest: learn.py (runs automatically at SessionEnd, in CI nightly, or by hand)
Each retro is processed exactly once (its id goes in `learning/processed.txt`):
| Retro field | Goes to | Trigger for action |
|---|---|---|
| gotchas | `memory/MEMORY.md` → "Learnings (auto)" (de-duplicated) | the same gotcha 2+ times → QUEUE: make it a hook rule or skill step |
| skill_feedback | `.claude/skills/<s>/LEARNINGS.md` | any `fail` → QUEUE **urgent**; 3+ unapplied lessons → QUEUE update |
| procedures | `.claude/skills/BACKLOG.md` seen-count | seen 2+ times → QUEUE promote to skill |
| corrections | MEMORY → "Corrections from Albert" | the same correction 2+ times → QUEUE urgent (a rule is missing) |
| guardrail_ideas | `learning/GUARDRAIL_IDEAS.md` and one `evals/INBOX.md` row each (the line names its row) | the row's due date; a closed row = the idea is done |
| agents (`retro.py --agent NAME`) | the owner of the retro's INBOX rows (gotchas, and corrections or ideas with no `<agent>:` in front) | as above |
| scope: general | `learning/UPSTREAM.md` | flows back to the template repo (`scripts/upstream.sh`) |

## 3. Apply: the queue is worked in session (said plainly, 17 Dec 2026)
- **Nothing works this queue unattended.** `learn.yml` runs nightly, digests retros and, because the repo has no `ANTHROPIC_API_KEY` secret, only posts the QUEUE in a
  GitHub issue; its skill-smith step never runs. The coach works the queue and `evals/INBOX.md` in a session (weekly, `ops/SCHEDULES.md`; at once when a row is OVERDUE).
- **Urgent** items (a skill failed, a repeated correction, an overdue INBOX row) are fixed in the SAME session. The Stop hook asks once (in a cloud chat no hook runs: `bash scripts/session.sh end`).
- **Batched** items wait for the coach's pass; `learn.py` prints how many there are and the oldest date (`... N batched (oldest YYYY-MM-DD)`), so an old pile is visible.
- Guardrail ideas are one ledger: each line in `learning/GUARDRAIL_IDEAS.md` names its INBOX row; a closed row (check, duplicate, dropped) means done, and the queue lists only ideas with no row.
- Every change is a version bump, a test case run, `last_verified` updated, the LEARNINGS lines marked `applied in vX`, and a changelog line.

## 4. Verify: the loop must not rot
- `scripts/skill_lint.py` (in CI): front matter, version, `last_verified` within 60 days, size, a Gotchas section, unapplied lessons under 5.
- `/metrics` shows retro coverage (% of tasks with a retro), skill usage, failures, corrections and guardrail hits.
- Target: retro coverage 100%, and repeated corrections falling over time.

## 5. Upstream: projects teach the template
Lessons marked `scope: general` collect in `learning/UPSTREAM.md`. `scripts/upstream.sh <template-repo-path>` opens a branch in the template with them. The template's skill-smith merges them, and `sync-to-projects` sends the improved skills to every repo.

## 6. The production self-improvement loop (youtube-studio; added 14 Dec 2026, on trial)
Every agent's handoff note ends with line 6, a **Suggestion** (from 15 Dec 2026; `channel/TEAM.md` section 4). The showrunner
files each one, and each retro correction, in `evals/INBOX.md`. When Albert corrects something, the showrunner may add a
same-day pointer (flaw ID + one line) to `channel/AGENT_STANDARDS.md` section 3 and the affected agent files. The coach works
the inbox weekly (a manual row in `ops/SCHEDULES.md`), and within 7 days of any pointer locks it with a check or a golden case
(`evals/README.md`); a new style rule needs Albert's yes. Nothing is changed by an agent in its own file.

## 7. Repeat lessons (added 14 Dec 2026, setup review)
A lesson seen on two videos gets an automatic check or golden case, or is dropped on purpose with the reason written in `evals/INBOX.md`. `python3 scripts/evals.py lessons` lists the ones with no check, oldest first. `learn.py` now collects Suggestion lines, corrections and guardrail ideas into `evals/INBOX.md` itself (duplicates skipped); Albert's own corrections are kept word for word in `memory/CORRECTIONS.md`, and lines from any other source are tagged unverified.


## 8. A lesson is a check that fails, or a thing dropped on purpose with a reason, by a date (round 2, 15 Dec 2026)
Albert, 14 Dec 2026: "You're making a lot of mistakes that should not have happened. We've already gone over this already in our repo." Three pilot lessons came back on video 2
because a lesson held by words stayed words. What replaces that, all by `scripts/learn.py` and `scripts/evals.py`, no one needs to remember:
- **Every correction in a retro carries a flaw id** (`retro.py --correction "P26: the opening is too slow"`; an id from `channel/SCRIPT_FLAWS.md` or `PILOT_LESSONS.md`, `PL<n>`, or `NEW`).
  The same id on two tasks, or two corrections whose content words overlap strongly (a plain word-overlap score, `evals.similar`), is a REPEAT. A repeat goes to the queue as Urgent with the
  line `repeated correction x<N>: <id>`: its check failed or does not exist. The fix is a test or a golden case that fails without it, then a line in `learning/RESOLVED.md`
  (`- <id> :: <the check> :: <date>`). A flaw corrected again AFTER its fix is Urgent at once. A gate-log note "repeat-of: ..." whose flaw id no check names is Urgent too.
- **Albert's words are filed as his only with proof.** `--correction-from` has no default; `albert` also needs `--source PATH:LINE` naming a repo file that quotes the words, and `learn.py`
  checks they are there (`--verify-corrections` re-checks them all). Anything else goes to "What Albert said, in our words" or "Not from Albert" in `memory/CORRECTIONS.md`.
- **Every `evals/INBOX.md` row has a due date (filed + 7 days) and one status:** open, check (the id of a test or golden case that fails without the fix, `evals.py inbox close`),
  duplicate, or dropped (reason and who decided). An open row past its date is OVERDUE and Urgent in the queue. `python3 scripts/evals.py inbox --count` prints `inbox: N open, M overdue, K due in 3 days`.
  A sentence in a prompt or an agent file is not a check. A lesson already a row (same flaw id, or strongly overlapping words) is not collected again.
- **The lesson cards (`learning/agents/<agent>.md`) are generated** (`python3 scripts/evals.py cards --write`; at most 12 lines; the agent's own failures first, each with the command that now
  prevents it or "no check yet"; the showrunner's own failures are in `learning/agent_failures.yaml`). `cards --check` and `lessons --check` fail when a committed file differs from a fresh build.
- **17 Dec 2026 (fresh review of the loop):** a lesson matched only by WORDING is filed anyway, marked `near iNNN` (the near row gets `seen +1`); only the same words or an OPEN row with the same flaw id stop a row, and a flaw id whose rows are all closed is filed as `recurrence of iNNN`. A flaw id counts only if it is in `channel/SCRIPT_FLAWS.md` or is a `PILOT_LESSONS.md` row (R13, H264, C6 are not ids). Cards list own failures, Albert's findings, open rows, then caught-by-check rows (checked rows are cut first); `learn.py` and `review.py save` rebuild the cards when they add a row, and a guardrail idea is ticked when its INBOX row closes.
- **The order at the end of a task (17 Dec 2026; ship failed twice that day):** `python3 scripts/retro.py ...`, then `python3 scripts/learn.py`, then `python3 scripts/state.py write`, then commit. `scripts/fingerprint.sh` leaves out every generated file (sessions/, learning/, memory/, `content/BOARD.md`, `projects/*/STATE.md`, `evals/INBOX.md`, `evals/LESSONS_INDEX.md`), so the digest and the state written after the retro no longer make the retro's fingerprint stale (`tests/test_review_1217_loop.py`).
- **Working lessons stay on the agents' reading path**: `memory/MEMORY.md` ("Learnings (auto)"). Older dated lines roll to `memory/ARCHIVE.md`, which MEMORY.md and AGENTS.md point to.

### What would make the coach run (it never ran in two days)
1. Its trigger lives in `scripts/learn.py`'s queue: an open INBOX row past its due date is Urgent there, so the Stop hook (`learn.py --check-urgent`, exit 3) and `session.sh end` stop the session until it is handled.
2. The same count appears in the state summary (`python3 scripts/state.py show` prints `inbox: N open, M overdue`) so the showrunner sees it at every session start.
3. The showrunner's one command: `python3 scripts/evals.py inbox`, then for each overdue row either close it with a real test (`inbox close iNNN --check ... --failed-without ...`) or ask the coach agent to write the golden case.
4. The coach agent is started by the showrunner when `inbox` shows an OVERDUE row (the end-of-session check names it); nothing here schedules it.
5. The coach never edits its own inbox status without an id: `inbox close` refuses an id that does not exist, so "done" cannot be said without a test.

## Problems are registered the first time (Albert, 24 Dec 2026 04:18 ET)
His words are in `memory/CORRECTIONS.md`. The policy, for every agent, chat or model (the six points are ours, written to carry out his words):
1. **First time.** The turn a problem is first seen (a delay, a refusal, a wrong instruction, a failed step, a limit hit, a review finding of a new kind), add a row to `learning/PROBLEMS.md`: what happened, what it cost, the cause, and HOW IT CAN HAPPEN AGAIN (where else the same cause exists).
2. **Fix the cause, not the case.** Prefer a tool or check that makes it impossible, then a rule, then a note. A fix by rule alone is marked RULE and stays open until a tool or check holds it.
3. **Do not break something else.** Before a fix or a new rule goes to anyone: (a) run it once for real, end to end; (b) name what else reads or depends on the thing changed, and try the ordinary flow once; (c) say how to undo it. A rule or command sent to several agents without (a) is itself a problem.
4. **Second time = urgent.** A problem that recurs after its fix is fixed before any other work goes on, and the row says why the first fix did not hold.
5. **Every wake.** Read the open rows; add new ones; count recurrences; at each ship and each hand-off ask "which row would have predicted this?". An agent that cannot write the register reports the problem in one line ("PROBLEM: what, cost, cause") to whoever directs it, the first time it sees it.
6. **Durable.** The register lives in the repo, not in a chat or in files outside it. Review findings also keep going into the findings ledger (once that change lands) and the design checklist.

How it joins the loop above: a retro still feeds `learn.py`; the register is for process problems seen during the work; review findings go to the findings ledger when that change lands.

**Sweep for siblings before you resubmit (Albert, 24 Dec 2026 04:41 ET; his words are in `memory/CORRECTIONS.md`; the steps are ours).** After any review or attack report, before the fix goes back, the builder:
names the CLASS of each finding, in words that fit other code; searches the whole change and the code it calls for the same class; fixes every sibling; attacks its own fix;
and hands in a table: finding | class | where else looked | siblings found | fixed. A resubmission without the table goes back unread. A sibling in someone else's code is reported, not left.
Said plainly: the sweep script used today, `sweep.sh`, is a working file of the main chat outside this repo; a repo tool is owed.
