# Coach inbox: suggestions waiting to be tested (added 14 Dec 2026; on trial)

What goes in: (1) line 6 "Suggestion" of any handoff note (`channel/TEAM.md` section 4; from 15 Dec 2026), (2) corrections
from retros (`learning/QUEUE.md`, Albert's notes), (3) guardrail ideas. The showrunner adds a row when it files a handoff
or a retro; nobody else edits a row except the coach, who works the list weekly (`ops/SCHEDULES.md`) and marks each item
`seen`, then `status/decision`: `locked` (a check or golden case now exists), `pointer` (a showrunner pointer, to be locked
within 7 days of its date), `declined` (with the reason) or `needs Albert` (a new style rule: QUALITY_STANDARD section 5).
The loop: `learning/LOOP.md` section 6; the method: `evals/README.md`.

| id | date | source | agent | suggestion | flaw ID | seen | status/decision |
|---|---|---|---|---|---|---|---|
| i001 | 2026-12-14 | audits/2026-12-14_fact_review_draft5b_r2.md line 6 | fact-checker | Check "first time" claims at quarter and year level and say the unit; add to fact_review_prompt step 2 | N20 (pointer) |  | pointer |
| i002 | 2026-12-14 | audits/2026-12-14_scorecard_draft5b.md line 6 | cold-reviewer | Refuse to launch a cold review unless ai_tells.py and fact_diff.py outputs are attached with the stamp (the showrunner launched one without them, 14 Dec) | NEW (process) |  | open |
| i003 | 2026-12-14 | builder handoff (tools round) | builder | pace_check --motion: frame-difference ceiling inside a scene for P27 (the cut count cannot see in-scene animation) | P27 |  | open |
| i004 | 2026-12-14 | confirmation review | reviewer | Audit file names carry the version in a fixed form (_draftNN[a-z]); check_repo fails on others | NEW |  | open |
| i005 | 2026-12-14 | builder handoff (N2) | builder | assemble writes say from the exact job input; pre_albert compares a say hash in the job spec (the mtime rule for old files misfires after a clone) | NEW |  | open |
| i006 | 2026-12-14 | audits/2026-12-14_fact_review_draft5c.md line 6 | fact-checker | Flag spec.py text matching phrases deleted from script.md since the last reviewed draft; stamp should cover spec.py; screen 'first' cards carry attribution (N20) | N20 / NEW |  | open |
| i007 | 2026-12-14 | audits/2026-12-14_fact_review_draft5d.md line 6 | fact-checker | Add spec.py's sha to the stamp and REVIEWED-VERSION | NEW |  | open |
| i008 | 2026-12-14 | showrunner | showrunner | pre_albert FRESH uses file mtimes, so in a fresh clone or worktree every opening looks stale and git-ignored audio is missing; compare content hashes recorded at render time instead | NEW |  | open |
