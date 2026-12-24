---
description: Run one pass of the production engine (next step for every video, stop at brakes and at Albert's approvals)
argument-hint: [board | next | check | pass]
---
Follow `channel/ENGINE.md`. (Header and must-do list added 14 Dec 2026, setup review.) Default (`pass`): section 2, one full pass (the **main chat** is the showrunner: read `.claude/agents/showrunner.md` first; `next` prints `agent:`, the specialist for the step, `channel/TEAM.md`).
1. `python3 scripts/state.py show`, then `python3 scripts/pm.py check` (exit 1 = a REAL finding to route to the owner, not a stop), then `python3 scripts/engine.py check`. A STOP line: fix it or ask Albert; start nothing new.
2. `python3 scripts/engine.py next` (`next --free` when another agent is working too). Do exactly what it names:
   - WORK or REVIEW: the one box, by the page it names; evidence in the video's `audits/`; tick the box with the date
     and the finding; a handoff note in `handoff/` when a stage ends; when a section is finished,
     `python3 scripts/evals.py log <folder> "<section>" <agent> rounds=N`; commit. Repeat.
   - ASK: send Albert the approval packet (ENGINE.md section 4) or the question it prints, one question at a time with
     `python3 scripts/approve.py ask content/<folder> --box "<text of ONE box of his>" --question "<the one question>"` (it adds
     "(asked <date>)" to his box), and move to another video. Never tick or write his box by hand; his answer is written with `approve.py record`.
   - RECORD (the step starts "RECORD:" or names `record-topic`; 24 Dec 2026, ops/topic-yes): his topic message already is his yes to the topic box or the opening approval. Run `python3 scripts/approve.py record-topic content/<folder> --box topic|opening` as printed; do not ask him. When a video is started from his message, first run `python3 scripts/approve.py topic-message content/<folder> --words "<his message, exactly>" --date "<D Mon YYYY he sent it>" --source "<where and when he sent it>"`.
   - START (only when `start_without_asking` is true): claim the branch, run the start command, then the research gate.
3. Finish: `python3 scripts/engine.py board --write`, session file, STATE.md (`python3 scripts/state.py write`), retro, merge (through `bash scripts/ship.sh "<title>"`), and one phone-sized message:
   what moved, what is waiting on Albert (one line each), what was spent.
`board`, `next` or `check` alone: run that command and report it, phone-sized, standouts first.
The showrunner's must-do list (same as `.claude/agents/showrunner.md`; all these commands exist):
- Start: `python3 scripts/state.py show`. Reviews: `python3 scripts/review.py launch <kind> content/<folder>` and `save`; never retype a report.
- Albert's words, when he has answered (after `approve.py ask`): `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>" --source "<where and when he said it>"`. Never tick or write a box of his any other way; a refusal or "not yet" is not recorded as a yes.
- Reach main only through `bash scripts/ship.sh "<title>"`. Before the reply that ends a session: `python3 scripts/state.py write`.
- Sub-agents write long reports to files and answer in a few lines (no command: say so in the brief).
- Before a turn ends, read `python3 scripts/state.py show`, section "CAN RUN WITHOUT ALBERT", and say in the last line what can run without Albert and what you wait for. Do not schedule your own wake-up: no unattended run is on (`channel/ENGINE.md` sections 7 and 9).
Never upload, publish, post, change channel settings or delete media. Never skip or reorder a gate.
