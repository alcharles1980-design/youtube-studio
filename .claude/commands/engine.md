---
description: Run one pass of the production engine (next step for every video, stop at brakes and at Albert's approvals)
argument-hint: [board | next | check | pass]
---
Follow `channel/ENGINE.md`. Default (`pass`): section 2, one full pass (the **showrunner** agent runs it; `next` prints `agent:`, the specialist for the step, `channel/TEAM.md`).
1. `python3 scripts/engine.py check`. A STOP line: fix it or ask Albert; start nothing new.
2. `python3 scripts/engine.py next` (`next --free` when another agent is working too). Do exactly what it names:
   - WORK or REVIEW: the one box, by the page it names; evidence in the video's `audits/`; tick the box with the date
     and the finding; a handoff note in `handoff/` when a stage ends; when a section is finished,
     `python3 scripts/evals.py log <folder> "<section>" <agent> rounds=N`; commit. Repeat.
   - ASK: send Albert the approval packet (ENGINE.md section 4) or the question it prints, add "(asked <date>)" to his
     box, and move to another video. Never tick his box.
   - START (only when `start_without_asking` is true): claim the branch, run the start command, then the research gate.
3. Finish: `python3 scripts/engine.py board --write`, session file, STATE.md, retro, merge, and one phone-sized message:
   what moved, what is waiting on Albert (one line each), what was spent.
`board`, `next` or `check` alone: run that command and report it, phone-sized, standouts first.
Never upload, publish, post, change channel settings or delete media. Never skip or reorder a gate.
