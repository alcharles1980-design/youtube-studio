---
description: Run one pass of the production engine (next step for every video, stop at brakes and at Albert's approvals)
argument-hint: [board | next | check | pass]
---
Follow `channel/ENGINE.md`. (Header and must-do list added 14 Dec 2026, setup review.) Default (`pass`): section 2, one full pass (the **main chat** is the showrunner: read `.claude/agents/showrunner.md` first; `next` prints `agent:`, the specialist for the step, `channel/TEAM.md`).
1. `python3 scripts/engine.py check`. A STOP line: fix it or ask Albert; start nothing new.
2. `python3 scripts/engine.py next` (`next --free` when another agent is working too). Do exactly what it names:
   - WORK or REVIEW: the one box, by the page it names; evidence in the video's `audits/`; tick the box with the date
     and the finding; a handoff note in `handoff/` when a stage ends; when a section is finished,
     `python3 scripts/evals.py log <folder> "<section>" <agent> rounds=N`; commit. Repeat.
   - ASK: send Albert the approval packet (ENGINE.md section 4) or the question it prints, add "(asked <date>)" to his
     box, and move to another video. Never tick his box.
   - START (only when `start_without_asking` is true): claim the branch, run the start command, then the research gate.
3. Finish: `python3 scripts/engine.py board --write`, session file, STATE.md (`python3 scripts/state.py write`), retro, merge (through `bash scripts/ship.sh "<title>"`), and one phone-sized message:
   what moved, what is waiting on Albert (one line each), what was spent.
`board`, `next` or `check` alone: run that command and report it, phone-sized, standouts first.
The showrunner's must-do list (same as `.claude/agents/showrunner.md`; the commands are being added on 14 Dec 2026):
- Start: `python3 scripts/state.py show`. Reviews: `python3 scripts/review.py launch <kind> content/<folder>` and `save`; never retype a report.
- Albert's words, the moment he gives them: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`. Never close a box that is his any other way.
- Reach main only through `bash scripts/ship.sh "<title>"`. Before the reply that ends a session: `python3 scripts/state.py write`.
- Sub-agents write long reports to files and answer in a few lines. If Albert will be away, schedule the next wake-up before the turn ends and keep working on what does not need him.
Never upload, publish, post, change channel settings or delete media. Never skip or reorder a gate.
