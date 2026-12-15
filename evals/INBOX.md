# Coach inbox: suggestions waiting to be tested (added 14 Dec 2026; rebuilt 15 Dec 2026, round 2)

What goes in: (1) line 6 "Suggestion" of any handoff note (`channel/TEAM.md` section 4; from 15 Dec 2026) and of every saved review, (2) corrections
from retros (`learning/QUEUE.md`, Albert's notes), (3) guardrail ideas. `python3 scripts/learn.py` collects them by itself, one row per lesson: a
suggestion whose flaw id, or whose words (a plain word-overlap score), already match a row is not added again.

**Every row has a due date (the day it was filed + 7 days) and exactly one status:**
- `open`: nothing catches it yet. Past its due date it is OVERDUE (`python3 scripts/evals.py inbox`), and `learn.py` puts it in the queue as Urgent.
- `check: golden:SET/CASE` or `check: test:tests/FILE.py (failed without the fix: <how it was shown>)`: handled ONLY with the id of a test or golden case
  that fails without the fix. Use `python3 scripts/evals.py inbox close iNNN --check ... --failed-without "..."`; it refuses an id that does not exist.
  A sentence in a prompt or an agent file is not a check.
- `duplicate: iNNN`: the same lesson as an earlier row (`inbox dup iNNN --of iMMM`).
- `dropped: <reason>; decided by <who>`: dropped on purpose (`inbox drop iNNN --reason "..." --by WHO`). A new style rule needs Albert's yes
  (QUALITY_STANDARD section 5).

The coach works the list weekly (`ops/SCHEDULES.md`). The state summary prints `inbox: N open, M overdue` (`python3 scripts/evals.py inbox --count`).
The loop: `learning/LOOP.md` sections 6 and 7; the method: `evals/README.md`.

| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |
|---|---|---|---|---|---|---|---|---|
| i001 | 2026-12-14 | audits/2026-12-14_fact_review_draft5b_r2.md line 6 | fact-checker | Check "first time" claims at quarter and year level and say the unit; add to fact_review_prompt step 2 | N20 | seen | open | 2026-12-21 |
| i002 | 2026-12-14 | audits/2026-12-14_scorecard_draft5b.md line 6 | cold-reviewer | Refuse to launch a cold review unless ai_tells.py and fact_diff.py outputs are attached with the stamp (the showrunner launched one without them, 14 Dec) | NEW | seen | open | 2026-12-21 |
| i003 | 2026-12-14 | builder handoff (tools round) | builder | pace_check --motion: frame-difference ceiling inside a scene for P27 (the cut count cannot see in-scene animation) | P27 |  | open | 2026-12-21 |
| i004 | 2026-12-14 | confirmation review | reviewer | Audit file names carry the version in a fixed form (_draftNN[a-z]); check_repo fails on others | NEW |  | open | 2026-12-21 |
| i005 | 2026-12-14 | builder handoff (N2) | builder | assemble writes say from the exact job input; pre_albert compares a say hash in the job spec (the mtime rule for old files misfires after a clone) | NEW |  | open | 2026-12-21 |
| i006 | 2026-12-14 | audits/2026-12-14_fact_review_draft5c.md line 6 | fact-checker | Flag spec.py text matching phrases deleted from script.md since the last reviewed draft; stamp should cover spec.py; screen 'first' cards carry attribution (N20) | N20 / NEW | seen | open | 2026-12-21 |
| i007 | 2026-12-14 | audits/2026-12-14_fact_review_draft5d.md line 6 | fact-checker | Add spec.py's sha to the stamp and REVIEWED-VERSION | NEW | seen | open | 2026-12-21 |
| i008 | 2026-12-14 | showrunner | showrunner | pre_albert FRESH uses file mtimes, so in a fresh clone or worktree every opening looks stale and git-ignored audio is missing; compare content hashes recorded at render time instead | NEW |  | open | 2026-12-21 |
| i009 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/handoff/12-scriptwriter-to-reviewers.md line 22 | scriptwriter | have contract_check name the value-less row that can carry a spoken year when a line's year has no row (NEW; evidence: "In 2023" in the Payoff failed until c221 took the says, found only by running the check). | NEW |  | open | 2026-12-21 |
| i010 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_fact_review_draft5b_r2.md line 85 | fact-checker | NEW flaw: a "first time" claim checked at only one level of detail (annual) while another (quarters) contradicts it. Add to SCRIPT_FLAWS section C and step 2 of fact_review_prompt.md: "for any 'first'/'first time', check both quarterly and annual figures and say the unit in the script". | NEW |  | duplicate: i001 | 2026-12-21 |
| i011 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_fact_review_draft5c.md line 64 | fact-checker | NEW. When a spoken line is cut for a fact reason, grep spec.py for the cut words (draft 5c removed "before the buyer arrived" and "data-centre customers finally came" from the voice, but both stayed on screen). Add a check that flags spec.py text matching phrases deleted from script.md since the last reviewed draft; add "screen cards repeat every spoken 'first' with its attribution" to N20. | N20 |  | duplicate: i006 | 2026-12-21 |
| i012 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_fact_review_draft5d.md line 58 | fact-checker | NEW. Add spec.py's sha to `versions.py stamp` and to REVIEWED-VERSION so a screen-card edit after a fact review shows up like a script edit. | NEW |  | duplicate: i007 | 2026-12-21 |
| i013 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_scorecard_draft5b.md line 97 | cold-reviewer | make the launch step refuse to start a reviewer unless ai_tells.py and fact_diff.py outputs are attached with the stamp (NEW; evidence: this brief had neither). | NEW |  | duplicate: i002 | 2026-12-21 |
| i014 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_scorecard_draft5c.md line 51 | cold-reviewer | ai_tells.py should skip everything above the first "## " heading and the Sources and Changes sections (the header note distorted the rhythm and opener numbers). | NEW |  | open | 2026-12-21 |
| i015 | 2026-12-14 | content/2026-12-14-nvidia-jensen-huang/audits/2026-12-14_scorecard_draft5d.md line 52 | cold-reviewer | fact_diff.py checks each quoted fragment in a Sources line against script.md and flags any that no longer appear (the same N6 slip came back two rounds running). | N6 |  | open | 2026-12-21 |
| i016 | 2026-12-15 | research/process/2026-12-14_setup_review (fix2_F.md, "Proposed coach items" 1) | reviewer | reviewer.md line 10: the first builder routed a video's gate 4 to cold-reviewer and fact-checker ("not this card"), so the repo reviewer could not run a gate-4 review with no stamp. It was restored to the 5aeb541 wording. Coach decides whether the line goes back. | NEW |  | open | 2026-12-22 |
| i017 | 2026-12-15 | research/process/2026-12-14_setup_review (fix2_F.md, "Proposed coach items" 2) | scout | scout.md says "the paid vidIQ reading tools only when Albert asks" (Albert, 14 Dec: own tools first); .claude/skills/yt-video-research/SKILL.md line 20 says "Ask Albert before more than a handful of calls". The two disagree: coach picks one and makes both say it. | NEW |  | open | 2026-12-22 |
