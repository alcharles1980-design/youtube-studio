# The learning loop: the system improves itself after EVERY task

```
 task done ──► RETRO (required) ──► learn.py (automatic) ──► QUEUE ──► skill-smith applies ──► tested skill v+1
    ▲            │                     │                         │            │
    │            │ gotchas ───────────►│ MEMORY.md               │            └─► PR (nightly, cloud)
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
| guardrail_ideas | QUEUE | always |
| scope: general | `learning/UPSTREAM.md` | flows back to the template repo (`scripts/upstream.sh`) |

## 3. Apply: skill-smith works the QUEUE
- **Urgent** items (a skill failed, or a repeated correction) are fixed in the SAME session. The Stop hook asks once.
- Other items are batched: the nightly `learn.yml` workflow runs skill-smith in the cloud and opens a PR "learning: skill updates", or the work happens at `/learn` or in weekly maintenance.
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

