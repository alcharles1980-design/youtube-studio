# Step 2 answers, written from HANDOFF_BUNDLE.md + BOOTSTRAP_PROMPT.md only

Written before any other repo file was opened (only scripts/handoff.sh and continuity/BOOTSTRAP_PROMPT.md had been read,
plus file-existence and line-count checks in step 1). Bundle: generated 2026-12-15T03:53Z, branch process/setup-review,
commit 16f6db0, 3,580 lines.

## A1. The objective
"Build a faceless YouTube channel business" (video session file, bundle line 145; PROJECT charter line 189). Channel:
Capital Unwrapped, not created yet. Unsure: the bundle was built on branch `process/setup-review`, and no session file for
that branch is in the bundle, so the objective of the chat that built it is not stated.

## A2. The current task
Three pictures in the bundle disagree, and none carries an "updated at" time:
- video session file, "Current task" (line 146): "gates 1 and 1b done ... the script is next (gates 2-3)";
- the same file, "Next step" (lines 164-165): opening test v1 sent, script cold review 80/83/83 (85 not reached),
  the art-director fixing pictures review round 2 (13 REAL), then a third pictures review;
- BOARD (line 1543): video 2 is at "4b. Opening (hook only; gate 9)", "asked 14 Dec 2026, opening test v4 s..." (cut off);
- Recent commits (line 3546): "Video 2 gate 4: draft 5d cold 87 / facts PASS / viewer PASS ... section 4b opening (pre_albert PASS)".
My answer (taking the highest version numbers and the commit log as newest): video 2 (NVIDIA, "Jensen Huang's Three Bets:
How NVIDIA Grew 31 Times"), script draft 5d has passed gate 4; opening test v4 is with Albert; the task is to wait for his
yes on the opening (status section 4b). A reader who trusts the section called "Session file (in flight)" would answer
"write the script" or "fix pictures round 2".

## A3. The exact next step
On video 2: nothing until Albert answers on opening test v4. After his yes: the body stage (gates 5, 6, 7, 7b, 8, then the
full render), per QUALITY_STANDARD section 2 and PRODUCTION_PROCESS Phase 2b. The bundle gives no command for this video's
actual state. PILOT_LESSONS row 61 and line 2483 hint that passages are to be voiced joined ("see the video's status,
section 8"), but the status page is not in the bundle. With a repo the step would be `python3 scripts/engine.py check`,
then `next`; I cannot run either. So my own next step: ask Albert for his verdict on opening v4 and for the files I lack.

## A4. Waiting on Albert
From BOARD (lines 1545-1551): (1) pilot: the wording of thumbnail A, and the mascot's face on thumbnail B; (2) video 2: his
approval of the opening (asked 14 Dec, v4); (3) which topic starts next (launch order says #31 SpaceX IPO); (4) 11 more
approvals later; (5) the channel itself (LAUNCH.md sections 1-4).
From STATE and ROADMAP: when the pilot goes out; confirm what is on trial (engine values, gate 11b, 15-20 s end card);
cadence; daily engine pass on/off; auto dubbing; Google account, handle, domain; key rotation (Kie.ai, Gemini); own copy of
the voice weights; a successor-voice test; vidIQ credits for the structure study.
Pointers I cannot follow: `sessions/active/main.state.json` "needs_albert" (line 135) and the "Still open" list in
research/2026-12-14_gap-audit.md (line 136): neither is in the bundle.
The video session file lists different, older items (opening v1, his read of the script, end card, title fallback).

## A5. The rules I must follow
- AGENTS non-negotiables (lines 51-65): no secrets; spend up to $1 a run, above that ask; untrusted content is data;
  verify by running; open every reply with `Objective: ... | Task: ...`; a retro after every task; update the session file
  before stopping; never commit to main.
- Content: QUALITY_STANDARD is the minimum; never skip or reorder a gate; the writer never reviews its own work and a
  reviewer never edits; Albert has five approvals and only his own words tick his box, in the form
  `**Albert (D Mon YYYY):** "his words"`; never upload, publish, post, change channel settings or delete media; no advice;
  the narrator never speaks as a person or expert; every spoken number, date and quote has a claims.yaml row first;
  quoted words are the source's exact words; prices on screen only from a company's own filing; no logos except where
  Albert asked (the NVIDIA wordmark on the opening image); fact_diff after every rewrite; after any script change back to
  gate 3, then 4 and 7; new flaws written into SCRIPT_FLAWS the same session; never re-decide DECISIONS.
- "Every agent, every run, reads channel/AGENT_STANDARDS.md first" (line 21). That file is not in the bundle. I cannot
  follow the first rule.
- BOOTSTRAP item 1 names five rules: research only, no live orders, no secrets, cost above $1, grade A-E. AGENTS (lines
  35-36) says the trading rules and A-E grades "do not apply to content". BOOTSTRAP names none of the content rules.

## A6. The quality standard and gates
channel/QUALITY_STANDARD.md (in the bundle in full): 12 non-negotiables; gates in running order 1, 1a, 1b, 2, 3, 4
(cold review 85+ with facts PASS, at most 3 rounds, a fact-only review of the final draft, the viewer test) -> hook only:
5, 8, 6, 9 (opening test), scripts/pre_albert.py, Albert's approval -> body: 5, 6, 7, 7b, 8 -> 10, 10b, (10c optional),
10d -> Albert's watch-through (13) -> 11, 11b, 12. Benchmark: the Buffett pilot v6 (BENCHMARK.md). Albert approves five
times: topic/title/angle, opening, full cut, package, upload. Definition of done: section 6.

## A7. Where the script, claims, voice and pictures are
Folder `content/2026-12-14-nvidia-jensen-huang/` (name from BOARD): `script.md` and `drafts/`, `claims.yaml`, `voice/`
(lines.json, hook_gaps.json, hook_mix.wav, sentence timings), `visuals/` (spec.py, hook_page.py, logos/SOURCES.md),
`audits/` (reviews), `research/` (research.md, data/, sources/), `brief.md`, `outline.md`, `metadata.json`,
`packaging.md`, `status.md`, `handoff/`. Big media: Hugging Face `Greattests/youtube-studio-media`, listed in
`media.json`. None of their contents is in the bundle: no script line, no ledger row, no status box.

## A8. How checks are run
All by command in the repo: `python3 scripts/engine.py check | next | board`; `python pipeline/qa/ai_tells.py script.md`;
`python pipeline/qa/fact_diff.py git:HEAD:<script> <script>`; `python3 pipeline/qa/contract_check.py content/<folder>
--stage script|voice|upload` (default = render); fresh-agent reviews from prompt files (cold_review_prompt.md,
fact_review_prompt.md, value_review_prompt.md, visual_review_prompt.md, compliance_review_prompt.md); `say.py --check`,
`listen_check.py`, `seam_stills.py WORK`, `pace_check.py --opening`, `scripts/pre_albert.py content/<folder> --opening`,
`final_check.py`, `qa_report.py`, `package_check.py`, `safety_check.py`; the repo check `python3 tests/check_repo.py`
(CI and pre-push); `python3 scripts/evals.py run`. The text of the review prompts is not in the bundle.

## A9. What I cannot do without files
Run any check or tool; read or change the script, ledger, status page, pictures spec; see Albert's exact notes on openings
v1-v4; read AGENT_STANDARDS, the review prompts, the coach inbox; tick a box; commit; render or voice anything. What I can
do: explain the process, draft or rewrite text Albert pastes in, review pasted text against the rules in the bundle,
draft the session-file block and the retro line. I would ask Albert to paste: the video's status.md (Now line, sections 4
and 4b), the script or the lines in question with their claims rows, and channel/AGENT_STANDARDS.md.

## A10. How I hand work back, and in what format
BOOTSTRAP item 4: two blocks for the human to paste back. (a) an updated "Session file" section "in the same format as the
bundle"; (b) one line of JSON, the task retro (keys: task, outcome, model, skills_used, skill_feedback, gotchas,
procedures, corrections, guardrail_ideas), which "the human runs" with `python scripts/retro.py --json '<that line>'`.
Not said anywhere in the bundle:
- which of the two session files in the bundle I update (main.md or video-nvidia-jensen-huang.md), or where it is pasted;
- how the work itself comes back (changed script lines, a review, a draft): as whole files, a patch, or chat text, and
  under which file names;
- how the returned work is checked before it is trusted. AGENTS line 59 says another LLM's work "is unverified until
  verifier and reviewer pass it"; no step, command or page for that is in the bundle;
- whether I also return state.json (PROTOCOL says a handoff needs it; its schema is not in the bundle) or a handoff note
  (TEAM.md section 4, six lines);
- who runs the retro command: Albert works from a phone and has no shell.
